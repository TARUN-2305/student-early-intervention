"""Served-model tests: artifact round-trip, tiers, SHAP additivity, what-if safety."""

import numpy as np
import pandas as pd
import pytest

from src.academic.tiers import assign_tier
from src.academic.whatif import InvalidScenario, apply_scenario, lever_bounds
from src.data.oulad_pipeline import compute_derived_features
from src.models.oulad_manifests import MANIFEST_EXP_D, MANIFEST_EXP_E, PROTECTED_ATTRIBUTES
from src.utils.config import config


# ---------------------------------------------------------------- no saved models needed
def test_tier_boundaries():
    assert assign_tier(0.10, threshold=0.30) == "no_flag"
    assert assign_tier(0.30, threshold=0.30) == "checkin_suggested"
    assert assign_tier(0.69, threshold=0.30) == "checkin_suggested"
    assert assign_tier(0.70, threshold=0.30) == "priority_checkin"
    # priority boundary never sits below the model's own threshold
    assert assign_tier(0.75, threshold=0.80) == "no_flag"
    assert assign_tier(0.85, threshold=0.80) == "priority_checkin"


def test_exp_e_has_no_protected_attributes():
    assert not set(MANIFEST_EXP_E) & PROTECTED_ATTRIBUTES
    assert set(MANIFEST_EXP_E) == set(MANIFEST_EXP_D) - PROTECTED_ATTRIBUTES


@pytest.mark.parametrize("checkpoint", config.CHECKPOINT_NAMES)
def test_derived_features_match_stored_checkpoint(checkpoint):
    path = config.DATA_PROCESSED_DIR / "oulad" / f"oulad_checkpoint_{checkpoint}.parquet"
    if not path.exists():
        pytest.skip("processed checkpoint missing")
    df = pd.read_parquet(path)
    cols = ["has_submitted_assessment", "assessment_submission_rate", "clicks_per_active_day", "activity_trend_ratio"]
    stored = df[cols].astype(float).to_numpy()
    recomputed = compute_derived_features(df.copy())[cols].astype(float).to_numpy()
    np.testing.assert_allclose(recomputed, stored, rtol=0, atol=1e-12)


# ---------------------------------------------------------------- saved models
@pytest.fixture(scope="module")
def service():
    if not (config.ACADEMIC_MODELS_DIR / "week_12" / "model.joblib").exists():
        pytest.skip("served models not trained; run scripts/train_serving_models.py")
    from src.academic.serving import AcademicService
    return AcademicService()


def _sample(service, checkpoint, n=5):
    m = service.models[checkpoint]
    return m, m.cohort.sort_values("probability").iloc[np.linspace(0, len(m.cohort) - 1, n).astype(int)]


@pytest.mark.parametrize("checkpoint", config.CHECKPOINT_NAMES)
def test_artifact_round_trip_reproduces_stored_scores(service, checkpoint):
    m, rows = _sample(service, checkpoint)
    scored = m.score(rows)
    np.testing.assert_allclose([s["probability"] for s in scored], rows.probability.to_numpy(), atol=1e-4)
    assert not set(m.artifact["feature_cols"]) & PROTECTED_ATTRIBUTES or m.card["uses_protected_attributes"]


@pytest.mark.parametrize("checkpoint", config.CHECKPOINT_NAMES)
def test_shap_contributions_add_up_to_model_output(service, checkpoint):
    m, rows = _sample(service, checkpoint, n=4)
    contrib, base = m.explainer.contributions(rows)
    Xp = m.artifact["preprocessor"].transform(rows[m.artifact["feature_cols"]])
    model = m.artifact["base_model"]
    if m.explainer.units == "probability":
        target = model.predict_proba(Xp)[:, 1]
    elif m.artifact["model_name"] == "logistic_regression":
        target = model.decision_function(Xp)
    else:
        target = model.predict(Xp, output_margin=True) if hasattr(model, "get_booster") else model.predict(Xp, raw_score=True)
    np.testing.assert_allclose(contrib.sum(axis=1) + base, target, atol=1e-3)


@pytest.mark.parametrize("checkpoint", config.CHECKPOINT_NAMES)
def test_unchanged_whatif_keeps_probability(service, checkpoint):
    m, rows = _sample(service, checkpoint, n=3)
    for key in rows.key:
        res = service.whatif(checkpoint, key, {})
        assert res["delta"] == 0
        assert res["changed_features"] == {}


def test_whatif_rejects_non_student_controllable_edits(service):
    m, rows = _sample(service, "week_8", n=1)
    with pytest.raises(InvalidScenario):
        service.whatif("week_8", rows.key.iloc[0], {"imd_band": "90-100%"})
    with pytest.raises(InvalidScenario):
        service.whatif("week_8", rows.key.iloc[0], {"studied_credits": 30})


def test_whatif_submission_keeps_features_consistent(service):
    m = service.models["week_8"]
    row = m.cohort[(m.cohort.assessments_due_count >= 2) & (m.cohort.assessments_submitted_count == 0)].iloc[0]
    new = apply_scenario(row, {"assessments_submitted_count": 2, "mean_assessment_score": 70}, m.cutoff_day,
                         m.artifact["typical_assignment_weight"])
    assert new.assessments_submitted_count == 2
    assert new.has_submitted_assessment == 1
    assert new.assessment_submission_rate == pytest.approx(min(1.0, 2 / row.assessments_due_count))
    assert new.mean_assessment_score == 70
    assert new.weighted_score_accumulated > 0
    # clamped to what was actually due
    capped = apply_scenario(row, {"assessments_submitted_count": 99}, m.cutoff_day, 10.0)
    assert capped.assessments_submitted_count == lever_bounds(row, m.cutoff_day)["assessments_submitted_count"]["max"]


def test_whatif_more_engagement_does_not_raise_risk_for_inactive_student(service):
    m = service.models["week_8"]
    inactive = m.cohort[(m.cohort.total_clicks == 0) & (m.cohort.assessments_due_count >= 1)].iloc[0]
    res = service.whatif("week_8", inactive.key, {
        "assessments_submitted_count": inactive.assessments_due_count, "mean_assessment_score": 75,
        "total_clicks": 600, "active_days": 30, "days_since_last_activity": 1,
    })
    assert res["after"]["probability"] < res["before"]["probability"]

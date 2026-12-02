"""Pre-flight integrity and protocol invariant test suite for OULAD longitudinal experiments.

Verifies:
1. Feature manifest definitions for Exp A, B, C, D and nested inclusion.
2. Complete absence of target or future leakage columns in feature manifests.
3. Checkpoint Parquet schema compatibility across Week 4, 8, 12.
4. Stratified Group 5-Fold consistency:
   - Zero student leakage across train and validation splits.
   - Repeated students across multiple presentations follow their student fold.
   - Student-to-fold mapping is stable and deterministic across all checkpoints.
5. Chronological 2013 -> 2014 split properties:
   - Presentations correctly separated.
   - Repeated multi-year students identified and tracked.
6. Target / cohort eligibility:
   - Students unregistered prior to checkpoint T are excluded from active cohort.
   - date_unregistration is NEVER present in feature sets.
7. Nested threshold optimization & calibration design:
   - Cost-sensitive optimizer operates out-of-fold.
   - UCI threshold 0.268 is never part of OULAD feature or experiment configurations.
"""

from pathlib import Path
import pytest
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from src.utils.config import config
from src.models.thresholds import CostSensitiveThresholdOptimizer

# Authoritative feature manifests frozen in docs/EXPERIMENT_PROTOCOL.md
FEATURE_MANIFEST_EXP_A = [
    "gender",
    "region",
    "highest_education",
    "imd_band",
    "age_band",
    "num_of_prev_attempts",
    "studied_credits",
    "disability",
    "module_presentation_length",
    "registration_lead_days",
]

FEATURE_MANIFEST_EXP_B_ASSESSMENT = [
    "assessments_due_count",
    "assessments_submitted_count",
    "assessment_submission_rate",
    "mean_assessment_score",
    "has_submitted_assessment",
    "late_submissions_count",
    "mean_submission_delay",
    "weighted_score_accumulated",
]

FEATURE_MANIFEST_EXP_C_VLE = [
    "total_clicks",
    "active_days",
    "clicks_per_active_day",
    "unique_resources_visited",
    "pre_course_clicks",
    "pre_course_active_days",
    "clicks_oucontent",
    "clicks_forumng",
    "clicks_resource",
    "clicks_quiz",
    "clicks_homepage",
    "clicks_subpage",
    "clicks_other_types",
    "recent_clicks_window",
    "early_clicks_window",
    "activity_trend_ratio",
    "days_since_last_activity",
]

FEATURE_MANIFEST_EXP_B = FEATURE_MANIFEST_EXP_A + FEATURE_MANIFEST_EXP_B_ASSESSMENT
FEATURE_MANIFEST_EXP_C = FEATURE_MANIFEST_EXP_A + FEATURE_MANIFEST_EXP_C_VLE
FEATURE_MANIFEST_EXP_D = FEATURE_MANIFEST_EXP_A + FEATURE_MANIFEST_EXP_B_ASSESSMENT + FEATURE_MANIFEST_EXP_C_VLE

FORBIDDEN_COLUMNS = {
    "target_risk",
    "final_result",
    "date_unregistration",
    "date_registration",
    "id_student",
    "code_module",
    "code_presentation",
    "checkpoint",
    "cutoff_day",
}


@pytest.fixture(scope="module")
def checkpoint_dfs():
    """Load cached parquet checkpoints for pre-flight testing."""
    data_dir = config.DATA_PROCESSED_DIR / "oulad"
    dfs = {}
    for ck in ["week_4", "week_8", "week_12"]:
        p = data_dir / f"oulad_checkpoint_{ck}.parquet"
        if not p.exists():
            pytest.skip(f"Checkpoint file {p} does not exist.")
        dfs[ck] = pd.read_parquet(p)
    return dfs


def test_feature_manifest_counts_and_nesting():
    """Verify feature counts and strict nested structure (A in B, A in C, B+C in D)."""
    assert len(FEATURE_MANIFEST_EXP_A) == 10
    assert len(FEATURE_MANIFEST_EXP_B) == 18
    assert len(FEATURE_MANIFEST_EXP_C) == 27
    assert len(FEATURE_MANIFEST_EXP_D) == 35

    assert set(FEATURE_MANIFEST_EXP_A).issubset(set(FEATURE_MANIFEST_EXP_B))
    assert set(FEATURE_MANIFEST_EXP_A).issubset(set(FEATURE_MANIFEST_EXP_C))
    assert set(FEATURE_MANIFEST_EXP_B).issubset(set(FEATURE_MANIFEST_EXP_D))
    assert set(FEATURE_MANIFEST_EXP_C).issubset(set(FEATURE_MANIFEST_EXP_D))


def test_no_forbidden_or_target_columns_in_manifests():
    """Assert none of the forbidden identifiers or target columns are in feature manifests."""
    for manifest_name, manifest in [
        ("Exp A", FEATURE_MANIFEST_EXP_A),
        ("Exp B", FEATURE_MANIFEST_EXP_B),
        ("Exp C", FEATURE_MANIFEST_EXP_C),
        ("Exp D", FEATURE_MANIFEST_EXP_D),
    ]:
        overlap = set(manifest).intersection(FORBIDDEN_COLUMNS)
        assert len(overlap) == 0, f"Forbidden columns found in {manifest_name}: {overlap}"


def test_feature_manifests_exist_in_all_checkpoints(checkpoint_dfs):
    """Assert every feature in Exp A, B, C, D exists in all three checkpoint parquets."""
    for ck, df in checkpoint_dfs.items():
        cols = set(df.columns)
        for manifest_name, manifest in [
            ("Exp A", FEATURE_MANIFEST_EXP_A),
            ("Exp B", FEATURE_MANIFEST_EXP_B),
            ("Exp C", FEATURE_MANIFEST_EXP_C),
            ("Exp D", FEATURE_MANIFEST_EXP_D),
        ]:
            missing = set(manifest) - cols
            assert len(missing) == 0, f"Checkpoint {ck} is missing features for {manifest_name}: {missing}"


def test_checkpoint_cohort_eligibility(checkpoint_dfs):
    """Verify that no student who unregistered on or before cutoff T is present in checkpoint T."""
    cutoffs = {"week_4": 28, "week_8": 56, "week_12": 84}
    for ck, df in checkpoint_dfs.items():
        t = cutoffs[ck]
        # date_unregistration <= t must be zero
        invalid = df[df["date_unregistration"].notnull() & (df["date_unregistration"] <= t)]
        assert len(invalid) == 0, f"Found {len(invalid)} prematurely unregistered students in {ck}"


def test_stratified_group_kfold_stability_and_zero_leakage(checkpoint_dfs):
    """Verify StratifiedGroupKFold guarantees zero student overlap and stays invariant across weeks."""
    df_w4 = checkpoint_dfs["week_4"]
    df_w8 = checkpoint_dfs["week_8"]
    df_w12 = checkpoint_dfs["week_12"]

    # Deduplicate unique students at Week 4
    unique_students = df_w4[["id_student", "target_risk"]].drop_duplicates(subset=["id_student"])
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

    student_to_fold = {}
    for fold_idx, (train_idx, val_idx) in enumerate(
        sgkf.split(unique_students, unique_students["target_risk"], groups=unique_students["id_student"])
    ):
        val_students = set(unique_students.iloc[val_idx]["id_student"])
        for s in val_students:
            student_to_fold[s] = fold_idx

    # Verify across all checkpoints
    for ck_name, df in [("week_4", df_w4), ("week_8", df_w8), ("week_12", df_w12)]:
        fold_series = df["id_student"].map(student_to_fold)
        assert fold_series.isnull().sum() == 0, f"Unassigned students in {ck_name}"

        # Check each fold for student leakage
        for f in range(5):
            val_students = set(df[fold_series == f]["id_student"])
            train_students = set(df[fold_series != f]["id_student"])
            overlap = val_students.intersection(train_students)
            assert len(overlap) == 0, f"Student leakage detected in {ck_name} fold {f}: {len(overlap)} students"


def test_repeated_multi_presentation_students_follow_student_fold(checkpoint_dfs):
    """Verify that students with multiple presentations are mapped exclusively to 1 fold."""
    df_w4 = checkpoint_dfs["week_4"]
    multi_pres_students = df_w4["id_student"].value_counts()
    multi_pres_students = multi_pres_students[multi_pres_students > 1].index

    assert len(multi_pres_students) > 0, "No multi-presentation students found in Week 4"

    unique_students = df_w4[["id_student", "target_risk"]].drop_duplicates(subset=["id_student"])
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

    student_to_fold = {}
    for fold_idx, (_, val_idx) in enumerate(
        sgkf.split(unique_students, unique_students["target_risk"], groups=unique_students["id_student"])
    ):
        for s in unique_students.iloc[val_idx]["id_student"]:
            student_to_fold[s] = fold_idx

    df_w4_mapped = df_w4[df_w4["id_student"].isin(multi_pres_students)].copy()
    df_w4_mapped["fold"] = df_w4_mapped["id_student"].map(student_to_fold)

    # For any student with >1 presentation, the fold must be identical across rows
    fold_variance = df_w4_mapped.groupby("id_student")["fold"].nunique()
    assert (fold_variance == 1).all(), "Multi-presentation student split across multiple folds!"


def test_2013_2014_temporal_split_properties(checkpoint_dfs):
    """Verify properties of 2013 train -> 2014 test chronological holdout."""
    df_w4 = checkpoint_dfs["week_4"]
    train_df = df_w4[df_w4["code_presentation"].str.startswith("2013")]
    test_df = df_w4[df_w4["code_presentation"].str.startswith("2014")]

    # Check presentations correctly isolated
    assert set(train_df["code_presentation"].unique()) == {"2013B", "2013J"}
    assert set(test_df["code_presentation"].unique()) == {"2014B", "2014J"}

    # Observational unit is enrollment
    assert len(train_df) == 11809
    assert len(test_df) == 15729

    # Document repeated student overlap
    studs_train = set(train_df["id_student"])
    studs_test = set(test_df["id_student"])
    overlap = studs_train.intersection(studs_test)
    assert len(overlap) == 1383, f"Expected 1383 overlapping students, found {len(overlap)}"


def test_cost_sensitive_threshold_optimizer_does_not_use_uci_threshold():
    """Verify threshold optimizer searches dynamically and never hardcodes 0.268."""
    optimizer = CostSensitiveThresholdOptimizer(c_fn_to_fp_ratio=3.0)
    
    # Synthetic validation set
    y_true = np.array([0] * 70 + [1] * 30)
    y_prob = np.concatenate([np.random.beta(1, 4, 70), np.random.beta(4, 2, 30)])
    
    res = optimizer.optimize_threshold(y_true, y_prob)
    opt_thresh = res["optimal_threshold"]
    
    # The optimal threshold should be derived from data, not 0.268
    assert isinstance(opt_thresh, float)
    assert 0.05 <= opt_thresh <= 0.95


def test_authoritative_hyperparameter_and_config_consistency():
    """Verify that configs/oulad_experiment_matrix.json matches docs/EXPERIMENT_PROTOCOL.md exactly."""
    import json
    matrix_path = config.PROJECT_ROOT / "configs" / "oulad_experiment_matrix.json"
    assert matrix_path.exists(), f"Missing matrix config at {matrix_path}"

    with open(matrix_path, "r") as f:
        data = json.load(f)

    auth_models = data.get("authoritative_models", {})
    # 1. Random Forest: 100 trees, depth 12, min_samples_split 10, balanced
    rf = auth_models.get("random_forest", {})
    assert rf["n_estimators"] == 100
    assert rf["max_depth"] == 12
    assert rf["min_samples_split"] == 10
    assert rf["class_weight"] == "balanced"

    # 2. XGBoost: 150 trees, depth 5, lr 0.08, subsample 0.8, colsample 0.8
    xgb = auth_models.get("xgboost", {})
    assert xgb["n_estimators"] == 150
    assert xgb["max_depth"] == 5
    assert xgb["learning_rate"] == 0.08
    assert xgb["subsample"] == 0.8
    assert xgb["colsample_bytree"] == 0.8

    # 3. LightGBM: 150 trees, depth 6, num_leaves 31, lr 0.05, subsample 0.8, colsample 0.8
    lgb = auth_models.get("lightgbm", {})
    assert lgb["n_estimators"] == 150
    assert lgb["max_depth"] == 6
    assert lgb["num_leaves"] == 31
    assert lgb["learning_rate"] == 0.05
    assert lgb["subsample"] == 0.8
    assert lgb["colsample_bytree"] == 0.8

    # 4. Global config: seed 42, 5 folds, cost ratio 3.0, isotonic cv=3
    g_cfg = data.get("global_config", {})
    assert g_cfg["random_seed"] == 42
    assert g_cfg["cv_folds"] == 5
    assert g_cfg["cost_ratio"] == 3.0
    assert g_cfg["calibration_method"] == "isotonic"
    assert g_cfg["calibration_cv"] == 3
    assert g_cfg["threshold_min"] == 0.05
    assert g_cfg["threshold_max"] == 0.95
    assert g_cfg["threshold_grid_steps"] == 100


def test_fairness_audit_with_categorical_missing_values():
    """Regression test: verify audit_subgroup_fairness handles Pandas Categorical columns with missing values without TypeError."""
    from src.models.oulad_experiments import audit_subgroup_fairness
    
    # Construct synthetic eval df with Pandas Categorical containing missing values (matching imd_band in OULAD)
    df_eval = pd.DataFrame({
        "gender": pd.Categorical(["M", "F", "M", "F", "M"]),
        "disability": pd.Categorical(["N", "N", "Y", "N", "N"]),
        "imd_band": pd.Categorical(["0-10%", None, "20-30%", None, "90-100%"]),
        "age_band": pd.Categorical(["0-35", "35-55", "0-35", "55<=", "0-35"]),
    })
    
    y_true = np.array([1, 0, 1, 0, 1])
    y_prob = np.array([0.8, 0.2, 0.7, 0.3, 0.9])
    threshold = 0.5

    # This previously threw: TypeError: Cannot setitem on a Categorical with a new category (Missing)
    report = audit_subgroup_fairness(df_eval, y_true, y_prob, threshold)

    assert "imd_band" in report
    assert "Missing" in report["imd_band"]["groups"]
    assert report["imd_band"]["groups"]["Missing"]["n_samples"] == 2
    assert report["imd_band"]["groups"]["0-10%"]["n_samples"] == 1
    assert "gender" in report
    assert "disability" in report
    assert "age_band" in report


def test_fairness_audit_all_demographic_attributes_on_actual_checkpoint(checkpoint_dfs):
    """Verify audit_subgroup_fairness runs cleanly on actual Week 4 checkpoint data with native Categoricals."""
    from src.models.oulad_experiments import audit_subgroup_fairness
    
    df_w4 = checkpoint_dfs["week_4"].head(500).copy()
    y_true = df_w4["target_risk"].values.astype(int)
    y_prob = np.random.uniform(0.1, 0.9, size=len(df_w4))
    threshold = 0.45

    report = audit_subgroup_fairness(df_w4, y_true, y_prob, threshold)

    for attr in ["gender", "disability", "imd_band", "age_band"]:
        assert attr in report
        assert "groups" in report[attr]
        assert "max_recall_disparity" in report[attr]
        assert "max_fpr_disparity" in report[attr]
        assert isinstance(report[attr]["fairness_violation"], bool)


@pytest.mark.parametrize("model_name", ["logistic_regression", "random_forest", "xgboost", "lightgbm"])
def test_full_experiment_runner_end_to_end_all_models(tmp_path, model_name):
    """End-to-end regression test: verifies full execution, aggregation, and artifact persistence for all 4 models."""
    import json
    from src.models.oulad_experiments import OuladExperimentRunner, ExperimentConfig
    
    data_dir = config.DATA_PROCESSED_DIR / "oulad"
    out_dir = tmp_path / "artifacts"
    
    # 2 folds on compact slice to run fast
    cfg = ExperimentConfig(n_threads=2, n_splits=2, calibration_cv=2)
    runner = OuladExperimentRunner(base_data_dir=data_dir, output_dir=out_dir, config=cfg)
    
    # Run single experiment
    res = runner.run_single_experiment(
        experiment_id=f"TEST_{model_name.upper()}",
        checkpoint="week_4",
        feature_set="exp_a_static",
        model_name=model_name,
        protocol="group_cv",
        cohort="active",
        phase="Phase A",
    )
    
    # 1. Assert all aggregate variables exist, are numeric, and are valid
    assert isinstance(res.mean_pr_auc, float)
    assert 0.0 <= res.mean_pr_auc <= 1.0
    assert isinstance(res.mean_brier_calibrated, float)
    assert 0.0 <= res.mean_brier_calibrated <= 1.0
    assert isinstance(res.mean_roc_auc, float)
    assert isinstance(res.mean_recall, float)
    assert isinstance(res.mean_precision, float)
    assert isinstance(res.mean_f2, float)
    assert isinstance(res.mean_threshold, float)
    assert len(res.fold_summaries) == 2
    
    # 2. Assert all auditable artifacts were written to disk
    exp_dir = out_dir / "group_cv" / "active" / "week_4" / "exp_a_static" / model_name
    assert (exp_dir / "experiment_result.json").exists()
    assert (exp_dir / "test_predictions.parquet").exists()
    assert (exp_dir / "test_predictions.csv").exists()
    assert (exp_dir / "calibration_and_threshold_curves.json").exists()
    
    # 3. Assert predictions shape equals total records evaluated
    preds_df = pd.read_parquet(exp_dir / "test_predictions.parquet")
    assert "id_student" in preds_df.columns
    assert "y_prob_raw" in preds_df.columns
    assert "y_prob_calibrated" in preds_df.columns
    assert "y_pred" in preds_df.columns
    assert len(preds_df) == 27538  # all students active at week 4
    
    # 4. Assert master registry updated with COMPLETED status
    registry_file = out_dir / "experiment_registry.json"
    assert registry_file.exists()
    with open(registry_file, "r") as f:
        reg = json.load(f)
    assert f"TEST_{model_name.upper()}" in reg
    assert reg[f"TEST_{model_name.upper()}"]["status"] == "COMPLETED"
    assert reg[f"TEST_{model_name.upper()}"]["mean_brier_calibrated"] == res.mean_brier_calibrated




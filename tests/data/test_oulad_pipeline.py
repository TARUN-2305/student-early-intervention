"""Automated test suite for OULAD longitudinal data pipeline and temporal integrity invariants.

Enforces Invariant 1 (Strict Temporal Integrity):
Features computed at checkpoint T must be completely invariant to events at t > T.
"""

from pathlib import Path
import pytest
import pandas as pd
import numpy as np

from src.data.oulad_pipeline import (
    CHECKPOINTS,
    OuladDataLoader,
    OuladTargetBuilder,
    OuladAssessmentAggregator,
    OuladVleAggregator,
    OuladTemporalFeaturePipeline,
)
from src.utils.exceptions import DataLeakageError
from src.utils.config import config


@pytest.fixture
def oulad_raw_dir():
    """Verify raw OULAD directory exists."""
    raw_dir = config.DATA_RAW_DIR / "oulad"
    if not raw_dir.exists():
        pytest.skip(f"OULAD raw directory not found at {raw_dir}")
    return raw_dir


@pytest.fixture
def sample_assessments():
    """Synthetic assessments catalog."""
    return pd.DataFrame({
        "id_assessment": [101, 102, 103],
        "code_module": ["AAA", "AAA", "AAA"],
        "code_presentation": ["2013J", "2013J", "2013J"],
        "assessment_type": ["TMA", "TMA", "TMA"],
        "date": [20.0, 50.0, 80.0],
        "weight": [20.0, 30.0, 50.0],
    })


@pytest.fixture
def sample_student_assessments():
    """Synthetic student submissions with varied submission dates."""
    return pd.DataFrame({
        "id_assessment": [101, 102, 103],
        "id_student": [99901, 99901, 99901],
        "date_submitted": [18, 52, 85],  # submitted in Week 3, Week 8, and Week 13
        "is_banked": [0, 0, 0],
        "score": [75.0, 80.0, 90.0],
    })


def test_oulad_all_seven_tables_exist(oulad_raw_dir):
    """Assert all 7 official relational tables are present on disk."""
    expected_files = [
        "courses.csv",
        "assessments.csv",
        "vle.csv",
        "studentInfo.csv",
        "studentRegistration.csv",
        "studentAssessment.csv",
        "studentVle.csv",
    ]
    for fname in expected_files:
        fpath = oulad_raw_dir / fname
        assert fpath.exists(), f"Missing required OULAD table: {fname}"
        assert fpath.stat().st_size > 0, f"Empty OULAD table: {fname}"


def test_assessment_aggregation_temporal_cutoff(sample_student_assessments, sample_assessments):
    """Assert that assessment submissions after cutoff day are strictly excluded."""
    # Week 4 cutoff: Day 28. Only submission at day 18 should be included.
    agg_w4 = OuladAssessmentAggregator.aggregate(
        student_assessments_df=sample_student_assessments,
        assessments_df=sample_assessments,
        cutoff_day=28,
    )
    assert len(agg_w4) == 1
    assert agg_w4.iloc[0]["assessments_submitted_count"] == 1
    assert agg_w4.iloc[0]["mean_assessment_score"] == 75.0

    # Week 8 cutoff: Day 56. Submissions at day 18 and day 52 should be included (not day 85).
    agg_w8 = OuladAssessmentAggregator.aggregate(
        student_assessments_df=sample_student_assessments,
        assessments_df=sample_assessments,
        cutoff_day=56,
    )
    assert len(agg_w8) == 1
    assert agg_w8.iloc[0]["assessments_submitted_count"] == 2
    assert agg_w8.iloc[0]["mean_assessment_score"] == pytest.approx((75.0 + 80.0) / 2.0)


def test_cohort_builder_filters_early_withdrawals():
    """Assert that students who withdrew on or before cutoff day are excluded in active mode."""
    info_df = pd.DataFrame({
        "code_module": ["AAA", "AAA", "AAA"],
        "code_presentation": ["2013J", "2013J", "2013J"],
        "id_student": [1, 2, 3],
        "gender": ["M", "F", "M"],
        "region": ["Reg1", "Reg2", "Reg3"],
        "highest_education": ["A Level", "HE", "A Level"],
        "imd_band": ["10-20", "20-30", "30-40"],
        "age_band": ["0-35", "0-35", "35-55"],
        "num_of_prev_attempts": [0, 0, 1],
        "studied_credits": [60, 60, 120],
        "disability": ["N", "N", "Y"],
        "final_result": ["Withdrawn", "Withdrawn", "Pass"],
    })
    reg_df = pd.DataFrame({
        "code_module": ["AAA", "AAA", "AAA"],
        "code_presentation": ["2013J", "2013J", "2013J"],
        "id_student": [1, 2, 3],
        "date_registration": [-30.0, -25.0, -40.0],
        "date_unregistration": [15.0, 50.0, np.nan],  # Student 1 withdrew day 15; Student 2 day 50; Student 3 completed
    })
    courses_df = pd.DataFrame({
        "code_module": ["AAA"],
        "code_presentation": ["2013J"],
        "module_presentation_length": [268],
    })

    # Week 4 cutoff (Day 28): Student 1 withdrew on day 15 <= 28, must be excluded!
    # Student 2 withdrew on day 50 > 28, must be included and marked as target_risk=1!
    # Student 3 passed, must be included and marked as target_risk=0!
    cohort_w4 = OuladTargetBuilder.build_cohort(
        info_df=info_df,
        reg_df=reg_df,
        courses_df=courses_df,
        cutoff_day=28,
        filter_already_withdrawn=True,
    )

    student_ids = cohort_w4["id_student"].tolist()
    assert 1 not in student_ids, "Violation: Student 1 (withdrawn Day 15) present in Week 4 active cohort"
    assert 2 in student_ids, "Violation: Student 2 (withdrawn Day 50) missing from Week 4 active cohort"
    assert 3 in student_ids, "Violation: Student 3 (Pass) missing from Week 4 active cohort"

    s2_row = cohort_w4[cohort_w4["id_student"] == 2].iloc[0]
    assert s2_row["target_risk"] == 1, "Future withdrawal must be labeled positive risk (1)"

    s3_row = cohort_w4[cohort_w4["id_student"] == 3].iloc[0]
    assert s3_row["target_risk"] == 0, "Passing student must be labeled safe (0)"


def test_processed_checkpoint_uniqueness_and_keys():
    """Assert processed checkpoint datasets have 100% unique student enrollment keys."""
    p_dir = config.DATA_PROCESSED_DIR / "oulad"
    w4_path = p_dir / "oulad_checkpoint_week_4.parquet"
    if not w4_path.exists():
        pytest.skip(f"Processed dataset not found at {w4_path}")

    df = pd.read_parquet(w4_path)
    keys = ["code_module", "code_presentation", "id_student"]
    assert not df.duplicated(subset=keys).any(), "Duplicate student enrollment detected in Week 4 parquet"
    assert len(df) == 27538, f"Expected 27,538 active students at Week 4, got {len(df)}"
    assert "target_risk" in df.columns
    assert set(df["target_risk"].unique()).issubset({0, 1})


def test_cross_checkpoint_cumulative_monotonicity():
    """Assert cumulative clicks and assessments are strictly non-decreasing across checkpoints."""
    p_dir = config.DATA_PROCESSED_DIR / "oulad"
    w4_path = p_dir / "oulad_checkpoint_week_4.parquet"
    w8_path = p_dir / "oulad_checkpoint_week_8.parquet"
    if not w4_path.exists() or not w8_path.exists():
        pytest.skip("Processed datasets not found")

    w4 = pd.read_parquet(w4_path)
    w8 = pd.read_parquet(w8_path)
    keys = ["code_module", "code_presentation", "id_student"]

    merged = w4.merge(w8, on=keys, suffixes=("_w4", "_w8"))

    # Cumulative total clicks must be non-decreasing
    click_violations = (merged["total_clicks_w4"] > merged["total_clicks_w8"]).sum()
    assert click_violations == 0, f"Found {click_violations} students where clicks decreased between W4 and W8"

    # Cumulative assessment submissions must be non-decreasing
    submission_violations = (
        merged["assessments_submitted_count_w4"] > merged["assessments_submitted_count_w8"]
    ).sum()
    assert submission_violations == 0, f"Found {submission_violations} students where submissions decreased between W4 and W8"


def test_leakage_assertion_utility_detects_mutation():
    """Assert that assert_no_future_leakage detects data changes in early features."""
    df_early = pd.DataFrame({
        "code_module": ["AAA"],
        "code_presentation": ["2013J"],
        "id_student": [101],
        "total_clicks": [250],
        "active_days": [12],
        "assessments_submitted_count": [1],
        "mean_assessment_score": [82.0],
    })
    df_mutated = pd.DataFrame({
        "code_module": ["AAA"],
        "code_presentation": ["2013J"],
        "id_student": [101],
        "total_clicks": [260],  # Mutated value
        "active_days": [12],
        "assessments_submitted_count": [1],
        "mean_assessment_score": [82.0],
    })

    with pytest.raises(DataLeakageError):
        OuladTemporalFeaturePipeline.assert_no_future_leakage(df_early, df_mutated)

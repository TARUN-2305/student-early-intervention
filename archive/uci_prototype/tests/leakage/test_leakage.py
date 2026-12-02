"""Mandatory automated test suite for Temporal Integrity and Data Leakage prevention.

Enforces Invariant 1:
At prediction checkpoint T, feature values must be completely invariant to the presence
or absence of future records (t > T).
"""

from pathlib import Path
import pytest
import pandas as pd
import numpy as np

from src.data.temporal_pipeline import TemporalFeaturePipeline
from src.utils.exceptions import DataLeakageError
from src.utils.config import config


@pytest.fixture
def uci_student_perf_data():
    """Load sample UCI Student Performance data."""
    csv_path = config.DATA_RAW_DIR / "uci_student_performance" / "student_mat.csv"
    if not csv_path.exists():
        pytest.skip(f"Dataset not found at {csv_path}")
    return pd.read_csv(csv_path)


@pytest.fixture
def uci_dropout_data():
    """Load sample UCI Dropout data."""
    csv_path = config.DATA_RAW_DIR / "uci_dropout" / "student_dropout.csv"
    if not csv_path.exists():
        pytest.skip(f"Dataset not found at {csv_path}")
    return pd.read_csv(csv_path)


def test_student_performance_leakage_exclusion(uci_student_perf_data):
    """Assert that leakage-free slice strictly omits G1 and G2 interim marks."""
    X_clean, y_clean = TemporalFeaturePipeline.slice_uci_student_performance(
        uci_student_perf_data, include_interim_grades=False
    )
    assert "G1" not in X_clean.columns, "Violation: G1 interim grade leaked into features"
    assert "G2" not in X_clean.columns, "Violation: G2 interim grade leaked into features"
    assert "G3" not in X_clean.columns, "Violation: Target G3 present in feature matrix"
    assert len(X_clean) == len(uci_student_perf_data)


def test_student_performance_leaky_inclusion(uci_student_perf_data):
    """Verify that leaky slice intentionally includes G1 and G2 for comparative benchmark."""
    X_leaky, y_leaky = TemporalFeaturePipeline.slice_uci_student_performance(
        uci_student_perf_data, include_interim_grades=True
    )
    assert "G1" in X_leaky.columns
    assert "G2" in X_leaky.columns
    assert "G3" not in X_leaky.columns


def test_uci_dropout_semester_1_temporal_boundary(uci_dropout_data):
    """Assert that semester_1 slice strictly omits 2nd semester academic features."""
    X_sem1, y_sem1 = TemporalFeaturePipeline.slice_uci_dropout(
        uci_dropout_data, checkpoint="semester_1"
    )
    sem2_leaks = [col for col in X_sem1.columns if "2nd sem" in col]
    assert len(sem2_leaks) == 0, f"Violation: 2nd semester features present at Sem 1 checkpoint: {sem2_leaks}"
    assert "Target" not in X_sem1.columns


def test_uci_dropout_enrollment_temporal_boundary(uci_dropout_data):
    """Assert that enrollment checkpoint omits both 1st and 2nd semester grades."""
    X_enroll, y_enroll = TemporalFeaturePipeline.slice_uci_dropout(
        uci_dropout_data, checkpoint="enrollment"
    )
    academic_leaks = [col for col in X_enroll.columns if ("1st sem" in col or "2nd sem" in col)]
    assert len(academic_leaks) == 0, f"Violation: Semester performance features present at enrollment: {academic_leaks}"


def test_leakage_assertion_utility_catches_mutation():
    """Verify that assert_no_future_leakage raises DataLeakageError when feature data differs."""
    df_early = pd.DataFrame({"student_id": [1, 2], "attendance_w4": [0.85, 0.90]})
    df_mutated = pd.DataFrame({"student_id": [1, 2], "attendance_w4": [0.85, 0.95]})  # mutated value

    with pytest.raises(DataLeakageError):
        TemporalFeaturePipeline.assert_no_future_leakage(df_early, df_mutated)

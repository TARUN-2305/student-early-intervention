"""Fit, evaluate and persist the served model for one checkpoint.

Mirrors OuladExperimentRunner._train_and_evaluate_fold step for step (same preprocessor,
same frozen hyperparameters, same seed, isotonic CalibratedClassifierCV with cv=3, same
cost-sensitive threshold on training data) so the saved model reproduces the recorded
2013 -> 2014 holdout result instead of being a new, unaudited model.
"""

from __future__ import annotations

import platform
import time
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
import sklearn
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    precision_score,
    recall_score,
    roc_auc_score,
)

from src.models.oulad_experiments import build_model_instance, build_preprocessor
from src.models.thresholds import CostSensitiveThresholdOptimizer
from src.utils.config import config

ARTIFACT_VERSION = 1


def fit_serving_artifact(
    df_train: pd.DataFrame,
    feature_cols: list[str],
    model_name: str,
    checkpoint: str,
    feature_set: str,
    cutoff_day: int,
    n_threads: int = 4,
) -> dict[str, Any]:
    """Train preprocessor + base model + isotonic calibrator and pick the threshold on training data."""
    start = time.perf_counter()
    X = df_train[feature_cols]
    y = df_train["target_risk"].to_numpy().astype(int)

    preprocessor = build_preprocessor(feature_cols)
    Xp = preprocessor.fit_transform(X)

    base_model = build_model_instance(model_name, config.RANDOM_SEED, n_threads)
    base_model.fit(Xp, y)

    calibrator = CalibratedClassifierCV(estimator=base_model, method="isotonic", cv=3)
    calibrator.fit(Xp, y)
    train_cal = calibrator.predict_proba(Xp)[:, 1]
    threshold = float(
        CostSensitiveThresholdOptimizer(c_fn_to_fp_ratio=config.DEFAULT_COST_RATIO)
        .optimize_threshold(y, train_cal)["optimal_threshold"]
    )

    rng = np.random.default_rng(config.RANDOM_SEED)
    background = Xp[rng.choice(len(Xp), size=min(200, len(Xp)), replace=False)]

    # Typical marks per assignment, used by the what-if tool when a student "adds" a submission.
    with np.errstate(divide="ignore", invalid="ignore"):
        per_assignment_weight = (
            df_train["weighted_score_accumulated"]
            / (df_train["assessments_submitted_count"] * df_train["mean_assessment_score"] / 100.0)
        )
    per_assignment_weight = per_assignment_weight[np.isfinite(per_assignment_weight) & (per_assignment_weight > 0)]

    return {
        "artifact_version": ARTIFACT_VERSION,
        "checkpoint": checkpoint,
        "cutoff_day": cutoff_day,
        "feature_set": feature_set,
        "feature_cols": list(feature_cols),
        "model_name": model_name,
        "preprocessor": preprocessor,
        "feature_names_out": list(preprocessor.get_feature_names_out()),
        "base_model": base_model,
        "calibrator": calibrator,
        "threshold": threshold,
        "priority_prob": config.PRIORITY_CHECKIN_PROB,
        "background": background,
        "typical_assignment_weight": float(np.median(per_assignment_weight)) if len(per_assignment_weight) else 10.0,
        "train_presentations": sorted(df_train["code_presentation"].astype(str).unique().tolist()),
        "train_rows": int(len(df_train)),
        "train_base_rate": float(y.mean()),
        "train_seconds": round(time.perf_counter() - start, 2),
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "versions": {
            "python": platform.python_version(),
            "sklearn": sklearn.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
        },
    }


def predict_proba(artifact: dict[str, Any], X: pd.DataFrame) -> np.ndarray:
    """Calibrated probability of not completing (Fail or Withdrawn)."""
    Xp = artifact["preprocessor"].transform(X[artifact["feature_cols"]])
    return artifact["calibrator"].predict_proba(Xp)[:, 1]


def evaluate(artifact: dict[str, Any], df_test: pd.DataFrame) -> dict[str, Any]:
    """Out-of-time metrics on rows the model never saw."""
    y = df_test["target_risk"].to_numpy().astype(int)
    Xp = artifact["preprocessor"].transform(df_test[artifact["feature_cols"]])
    raw = artifact["base_model"].predict_proba(Xp)[:, 1]
    cal = artifact["calibrator"].predict_proba(Xp)[:, 1]
    pred = (cal >= artifact["threshold"]).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    prob_true, prob_pred = calibration_curve(y, cal, n_bins=10)
    return {
        "test_rows": int(len(df_test)),
        "test_presentations": sorted(df_test["code_presentation"].astype(str).unique().tolist()),
        "base_rate": round(float(y.mean()), 4),
        "pr_auc": round(float(average_precision_score(y, cal)), 4),
        "roc_auc": round(float(roc_auc_score(y, cal)), 4),
        "brier_raw": round(float(brier_score_loss(y, raw)), 4),
        "brier_calibrated": round(float(brier_score_loss(y, cal)), 4),
        "threshold": round(artifact["threshold"], 4),
        "recall": round(float(recall_score(y, pred, zero_division=0)), 4),
        "precision": round(float(precision_score(y, pred, zero_division=0)), 4),
        "flag_rate": round(float(pred.mean()), 4),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "calibration_curve": {"predicted": [round(float(v), 4) for v in prob_pred],
                              "observed": [round(float(v), 4) for v in prob_true]},
    }

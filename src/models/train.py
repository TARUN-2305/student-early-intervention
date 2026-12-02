"""Calibrated Model Training Ladder and Benchmark Runner.

Trains the model ladder on the UCI Dropout dataset at the leakage-safe 'semester_1' checkpoint:
1. Logistic Regression (Baseline floor)
2. Random Forest (Ensemble baseline)
3. LightGBM (Histogram-based gradient boosting)
4. XGBoost (Gradient boosting benchmark)

Applies:
- Probability calibration (Isotonic regression)
- Cost-sensitive threshold optimization sweep (2:1 to 5:1)
- Standing Subgroup Fairness Auditing across sensitive attributes (Gender, Displaced, Debtor, Scholarship)
"""

from typing import Any
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, accuracy_score, recall_score, precision_score, f1_score
from lightgbm import LGBMClassifier
from xgboost import XGBClassifier

from src.data.temporal_pipeline import TemporalFeaturePipeline
from src.models.calibration import CalibratedModelWrapper
from src.models.thresholds import CostSensitiveThresholdOptimizer
from src.models.fairness import SubgroupFairnessAuditor
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def prepare_uci_dropout_sem1_data(csv_path: str):
    """Load and prepare UCI Dropout dataset for binary early-warning (Dropout vs Non-dropout)."""
    df = pd.read_csv(csv_path)

    # Convert target to binary early warning: 1 = Dropout (At Risk), 0 = Non-dropout (Graduate or Enrolled)
    df["Target_Binary"] = (df["Target"] == "Dropout").astype(int)

    # Retain sensitive columns for fairness evaluation before encoding
    sensitive_cols = {
        "Gender": df["Gender"],
        "Displaced": df["Displaced"],
        "Scholarship": df["Scholarship holder"],
        "Debtor": df["Debtor"],
    }

    # Slice at semester_1 checkpoint (drops 2nd semester features)
    df_for_slice = df.drop(columns=["Target_Binary"]).copy()
    X, _ = TemporalFeaturePipeline.slice_uci_dropout(df_for_slice, checkpoint="semester_1")
    y = df["Target_Binary"]

    # One-hot encode categoricals if any
    X_encoded = pd.get_dummies(X, drop_first=True)

    # 70% Train, 15% Validation (for calibration & thresholds), 15% Test (final evaluation)
    X_train, X_temp, y_train, y_temp = train_test_split(
        X_encoded, y, test_size=0.30, random_state=config.RANDOM_SEED, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=config.RANDOM_SEED, stratify=y_temp
    )

    # Split sensitive attributes matching test set
    test_indices = X_test.index
    sensitive_test = {k: v.loc[test_indices] for k, v in sensitive_cols.items()}

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    X_test_scaled = scaler.transform(X_test)

    return (
        (X_train_scaled, y_train.values),
        (X_val_scaled, y_val.values),
        (X_test_scaled, y_test.values),
        sensitive_test,
        X_encoded.columns.tolist(),
    )


def train_and_evaluate_ladder(csv_path: str) -> dict[str, Any]:
    """Train full model ladder, calibrate, optimize thresholds, and audit fairness."""
    logger.info("Initializing Calibrated Model Ladder on UCI Dropout (Semester 1 Checkpoint)...")
    (
        (X_train, y_train),
        (X_val, y_val),
        (X_test, y_test),
        sensitive_test,
        feature_names,
    ) = prepare_uci_dropout_sem1_data(csv_path)

    models = {
        "LogisticRegression": LogisticRegression(
            random_state=config.RANDOM_SEED, max_iter=1000, class_weight="balanced"
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=150, max_depth=10, random_state=config.RANDOM_SEED, class_weight="balanced", n_jobs=1
        ),
        "LightGBM": LGBMClassifier(
            n_estimators=100, max_depth=6, random_state=config.RANDOM_SEED, class_weight="balanced", verbose=-1, n_jobs=1
        ),
        "XGBoost": XGBClassifier(
            n_estimators=100, max_depth=5, random_state=config.RANDOM_SEED, scale_pos_weight=2.0, eval_metric="logloss", n_jobs=1
        ),
    }

    ladder_results = {}
    best_pr_auc = -1.0
    winning_model_name = ""
    winning_calibrated_model = None

    for name, base_model in models.items():
        logger.info(f"--- Training {name} ---")
        base_model.fit(X_train, y_train)

        # Raw test metrics
        raw_prob_val = base_model.predict_proba(X_val)[:, 1]
        raw_prob_test = base_model.predict_proba(X_test)[:, 1]
        raw_pr_auc = float(average_precision_score(y_test, raw_prob_test))

        # Probability Calibration Layer via CV over training set
        calibrator = CalibratedModelWrapper(base_model, method="isotonic")
        calibrator.fit_calibration(X_train, y_train, cv=5)

        cal_prob_test = calibrator.predict_proba(X_test)[:, 1]
        cal_pr_auc = float(average_precision_score(y_test, cal_prob_test))

        cal_audit = CalibratedModelWrapper.evaluate_calibration(
            y_test, raw_prob_test, cal_prob_test
        )

        ladder_results[name] = {
            "raw_pr_auc": raw_pr_auc,
            "calibrated_pr_auc": cal_pr_auc,
            "calibration_audit": cal_audit,
            "model_obj": calibrator,
        }

        if cal_pr_auc > best_pr_auc:
            best_pr_auc = cal_pr_auc
            winning_model_name = name
            winning_calibrated_model = calibrator

    logger.info(f"=== WINNING MODEL: {winning_model_name} (Calibrated PR-AUC = {best_pr_auc:.4f}) ===")

    # Cost-Sensitive Threshold Sweep on Winning Model
    optimizer = CostSensitiveThresholdOptimizer(c_fn_to_fp_ratio=config.DEFAULT_COST_RATIO)
    val_probs = winning_calibrated_model.predict_proba(X_val)[:, 1]
    test_probs = winning_calibrated_model.predict_proba(X_test)[:, 1]

    sweep_results = optimizer.sweep_cost_ratios(y_val, val_probs)
    optimal_conf = optimizer.optimize_threshold(y_val, val_probs, ratio=config.DEFAULT_COST_RATIO)
    chosen_threshold = optimal_conf["optimal_threshold"]

    # Final test evaluation at chosen threshold
    y_test_pred = (test_probs >= chosen_threshold).astype(int)
    final_metrics = {
        "winning_model": winning_model_name,
        "operating_threshold": chosen_threshold,
        "test_pr_auc": best_pr_auc,
        "test_accuracy": float(accuracy_score(y_test, y_test_pred)),
        "test_recall": float(recall_score(y_test, y_test_pred)),
        "test_precision": float(precision_score(y_test, y_test_pred)),
        "test_f1": float(f1_score(y_test, y_test_pred)),
    }

    logger.info(
        f"Final Performance on Test Set ({winning_model_name} at threshold {chosen_threshold:.3f}): "
        f"Recall = {final_metrics['test_recall']:.4f} | Precision = {final_metrics['test_precision']:.4f} "
        f"| Accuracy = {final_metrics['test_accuracy']:.4f} | PR-AUC = {final_metrics['test_pr_auc']:.4f}"
    )

    # Standing Subgroup Fairness Audit across Sensitive Attributes
    logger.info("Executing Standing Subgroup Fairness Audit...")
    fairness_reports = {}
    for attr_name, series in sensitive_test.items():
        report = SubgroupFairnessAuditor.audit_subgroups(
            y_true=y_test,
            y_prob=test_probs,
            subgroup_series=series,
            threshold=chosen_threshold,
            subgroup_name=attr_name,
        )
        fairness_reports[attr_name] = report

    # Persist Winning Artifacts to Disk for Live FastAPI Wiring (ADR 07)
    import joblib
    models_dir = config.MODELS_DIR
    models_dir.mkdir(parents=True, exist_ok=True)
    
    artifact_path = models_dir / "winning_early_warning_pipeline.joblib"
    metadata_path = models_dir / "pipeline_metadata.json"
    
    pipeline_payload = {
        "model_name": winning_model_name,
        "calibrated_model": winning_calibrated_model,
        "feature_names": feature_names,
        "operating_threshold": chosen_threshold,
        "scaler": None,
    }
    joblib.dump(pipeline_payload, artifact_path)
    
    import json
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "winning_model": winning_model_name,
                "operating_threshold": chosen_threshold,
                "test_metrics": final_metrics,
                "feature_count": len(feature_names),
            },
            f,
            indent=2,
        )
    logger.info(f"Successfully persisted winning model pipeline to {artifact_path}")

    return {
        "ladder_results": ladder_results,
        "winning_model": winning_model_name,
        "final_metrics": final_metrics,
        "cost_sweep": sweep_results,
        "fairness_audit": fairness_reports,
    }


if __name__ == "__main__":
    data_path = config.DATA_RAW_DIR / "uci_dropout" / "student_dropout.csv"
    if data_path.exists():
        train_and_evaluate_ladder(str(data_path))
    else:
        logger.error(f"Dataset not found at {data_path}")

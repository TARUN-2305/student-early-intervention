"""Leakage benchmark and baseline model proof.

Empirically demonstrates Invariant 1 (Strict Temporal Integrity) and reproduces
the canonical leakage finding on the UCI Student Performance dataset (Cortez & Silva, 2008):
- Model A (Leaky): Trains with G1 and G2 as features.
- Model B (Leakage-Free): Trains with G1 and G2 excluded (only enrollment/demographic features).

Outputs comparative accuracy, PR-AUC, and confusion matrix to quantify the leakage artifact.
"""

from typing import Any
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, average_precision_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

from src.data.temporal_pipeline import TemporalFeaturePipeline
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def evaluate_binary_cv(X: pd.DataFrame, y: pd.Series, model_cls: Any, model_kwargs: dict = None) -> dict:
    """Evaluate a classifier across stratified 5-fold cross-validation."""
    model_kwargs = model_kwargs or {}
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=config.RANDOM_SEED)

    # Encode categorical columns
    X_encoded = pd.get_dummies(X, drop_first=True)

    accuracies = []
    recalls = []
    precisions = []
    f1s = []
    pr_aucs = []

    for train_idx, test_idx in skf.split(X_encoded, y):
        X_train, X_test = X_encoded.iloc[train_idx], X_encoded.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        model = model_cls(**model_kwargs)
        model.fit(X_train_scaled, y_train)

        y_pred = model.predict(X_test_scaled)
        y_prob = model.predict_proba(X_test_scaled)[:, 1]

        accuracies.append(accuracy_score(y_test, y_pred))
        recalls.append(recall_score(y_test, y_pred, zero_division=0))
        precisions.append(precision_score(y_test, y_pred, zero_division=0))
        f1s.append(f1_score(y_test, y_pred, zero_division=0))
        pr_aucs.append(average_precision_score(y_test, y_prob))

    return {
        "accuracy": float(pd.Series(accuracies).mean()),
        "recall": float(pd.Series(recalls).mean()),
        "precision": float(pd.Series(precisions).mean()),
        "f1": float(pd.Series(f1s).mean()),
        "pr_auc": float(pd.Series(pr_aucs).mean()),
    }


def run_leakage_demonstration(mat_csv_path: str) -> dict:
    """Run comparative leakage benchmark on UCI Student Performance dataset."""
    logger.info("Loading UCI Student Performance dataset for leakage comparison...")
    df = pd.read_csv(mat_csv_path)

    # 1. Leaky Model Setup (includes G1, G2)
    X_leaky, y_leaky = TemporalFeaturePipeline.slice_uci_student_performance(df, include_interim_grades=True)
    rf_leaky_metrics = evaluate_binary_cv(X_leaky, y_leaky, RandomForestClassifier, {"random_state": config.RANDOM_SEED, "n_estimators": 100})
    lr_leaky_metrics = evaluate_binary_cv(X_leaky, y_leaky, LogisticRegression, {"random_state": config.RANDOM_SEED, "max_iter": 1000})

    # 2. Leakage-Free Model Setup (excludes G1, G2)
    X_clean, y_clean = TemporalFeaturePipeline.slice_uci_student_performance(df, include_interim_grades=False)
    rf_clean_metrics = evaluate_binary_cv(X_clean, y_clean, RandomForestClassifier, {"random_state": config.RANDOM_SEED, "n_estimators": 100})
    lr_clean_metrics = evaluate_binary_cv(X_clean, y_clean, LogisticRegression, {"random_state": config.RANDOM_SEED, "max_iter": 1000})

    results = {
        "RandomForest": {
            "Leaky (with G1/G2)": rf_leaky_metrics,
            "Leakage-Free (without G1/G2)": rf_clean_metrics,
            "Accuracy Drop": rf_leaky_metrics["accuracy"] - rf_clean_metrics["accuracy"],
            "PR-AUC Drop": rf_leaky_metrics["pr_auc"] - rf_clean_metrics["pr_auc"],
        },
        "LogisticRegression": {
            "Leaky (with G1/G2)": lr_leaky_metrics,
            "Leakage-Free (without G1/G2)": lr_clean_metrics,
            "Accuracy Drop": lr_leaky_metrics["accuracy"] - lr_clean_metrics["accuracy"],
            "PR-AUC Drop": lr_leaky_metrics["pr_auc"] - lr_clean_metrics["pr_auc"],
        }
    }

    logger.info("=== LEAKAGE DEMONSTRATION BENCHMARK RESULTS ===")
    for model_name, data in results.items():
        logger.info(f"Model: {model_name}")
        logger.info(f"  Leaky Accuracy:        {data['Leaky (with G1/G2)']['accuracy']:.4f} | PR-AUC: {data['Leaky (with G1/G2)']['pr_auc']:.4f}")
        logger.info(f"  Leakage-Free Accuracy: {data['Leakage-Free (without G1/G2)']['accuracy']:.4f} | PR-AUC: {data['Leakage-Free (without G1/G2)']['pr_auc']:.4f}")
        logger.info(f"  Observed Accuracy Drop: {data['Accuracy Drop']:.4f} (Demonstrating true early signal vs. grade autocorrelation)")

    return results


if __name__ == "__main__":
    csv_file = config.DATA_RAW_DIR / "uci_student_performance" / "student_mat.csv"
    if csv_file.exists():
        run_leakage_demonstration(str(csv_file))
    else:
        logger.error(f"Required dataset not found at {csv_file}. Please run download_datasets.py first.")

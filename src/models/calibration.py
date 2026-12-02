"""Probability calibration layer for early-warning models.

Enforces Invariant 2 (Probabilistic Calibration):
Raw classifier outputs must never be presented as true risk probabilities to users without
explicit post-hoc calibration (isotonic regression or Platt scaling) verified via Brier
score and reliability curves.
"""

from typing import Any, Tuple
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import brier_score_loss

from src.utils.exceptions import CalibrationError
from src.utils.logging import get_logger

logger = get_logger(__name__)


class CalibratedModelWrapper:
    """Wraps a trained classifier with post-hoc probability calibration."""

    def __init__(self, base_estimator: Any, method: str = "isotonic"):
        """Initialize wrapper.

        Args:
            base_estimator: Trained scikit-learn compatible classifier.
            method: 'isotonic' (non-parametric) or 'sigmoid' (Platt scaling).
        """
        self.base_estimator = base_estimator
        self.method = method
        self.calibrator = None
        self.is_fitted = False

    def fit_calibration(self, X_train: np.ndarray, y_train: np.ndarray, cv: int = 5) -> "CalibratedModelWrapper":
        """Fit post-hoc calibration curve using cross-validation over the training folds."""
        logger.info(f"Fitting {self.method} calibration with cv={cv} on {len(X_train)} samples...")
        self.calibrator = CalibratedClassifierCV(
            estimator=self.base_estimator,
            method=self.method,
            cv=cv,
        )
        self.calibrator.fit(X_train, y_train)
        self.is_fitted = True
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict calibrated probabilities."""
        if not self.is_fitted:
            raise CalibrationError("Calibrator is not fitted. Call fit_calibration first.")
        return self.calibrator.predict_proba(X)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        """Predict binary classes using calibrated risk score and specific threshold."""
        prob_positive = self.predict_proba(X)[:, 1]
        return (prob_positive >= threshold).astype(int)

    @staticmethod
    def evaluate_calibration(
        y_true: np.ndarray,
        raw_prob: np.ndarray,
        calibrated_prob: np.ndarray,
        n_bins: int = 10,
    ) -> dict[str, Any]:
        """Compute Brier score and reliability curves before and after calibration."""
        raw_brier = float(brier_score_loss(y_true, raw_prob))
        cal_brier = float(brier_score_loss(y_true, calibrated_prob))

        prob_true_raw, prob_pred_raw = calibration_curve(y_true, raw_prob, n_bins=n_bins, strategy="uniform")
        prob_true_cal, prob_pred_cal = calibration_curve(y_true, calibrated_prob, n_bins=n_bins, strategy="uniform")

        brier_improvement = raw_brier - cal_brier

        logger.info(
            f"Calibration Audit: Raw Brier = {raw_brier:.4f} | Calibrated Brier = {cal_brier:.4f} "
            f"| Improvement = {brier_improvement:+.4f}"
        )

        return {
            "raw_brier_score": raw_brier,
            "calibrated_brier_score": cal_brier,
            "brier_improvement": brier_improvement,
            "reliability_raw": {
                "prob_true": prob_true_raw.tolist(),
                "prob_pred": prob_pred_raw.tolist(),
            },
            "reliability_calibrated": {
                "prob_true": prob_true_cal.tolist(),
                "prob_pred": prob_pred_cal.tolist(),
            },
        }

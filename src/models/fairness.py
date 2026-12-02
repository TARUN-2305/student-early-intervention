"""Standing Subgroup Fairness Audit Suite.

Enforces ADR 08 (Standing Subgroup Fairness Evaluation):
Evaluates model performance and calibration disparities across sensitive attributes
(Gender, Displaced status, Scholarship holder, Debtor status) immediately upon training.
"""

from typing import Any
import numpy as np
import pandas as pd
from sklearn.metrics import recall_score, precision_score, brier_score_loss, confusion_matrix

from src.utils.logging import get_logger

logger = get_logger(__name__)


class SubgroupFairnessAuditor:
    """Computes fairness metrics across protected and sensitive student demographic groups."""

    @staticmethod
    def audit_subgroups(
        y_true: np.ndarray,
        y_prob: np.ndarray,
        subgroup_series: pd.Series,
        threshold: float = 0.5,
        subgroup_name: str = "Attribute",
    ) -> dict[str, Any]:
        """Audit recall, precision, false positive rate, and Brier score across subgroups.

        Args:
            y_true: Ground truth binary targets.
            y_prob: Predicted calibrated risk probabilities.
            subgroup_series: Categorical/binary series containing student group assignments.
            threshold: Operating decision threshold.
            subgroup_name: Name of the sensitive attribute.

        Returns:
            Dictionary containing per-group metrics and disparity analysis.
        """
        y_pred = (y_prob >= threshold).astype(int)
        unique_groups = subgroup_series.unique()

        group_metrics = {}
        for group in unique_groups:
            mask = (subgroup_series == group).values
            n_samples = int(np.sum(mask))
            if n_samples == 0:
                continue

            y_t_grp = y_true[mask]
            y_p_grp = y_prob[mask]
            y_pred_grp = y_pred[mask]

            rec = float(recall_score(y_t_grp, y_pred_grp, zero_division=0))
            prec = float(precision_score(y_t_grp, y_pred_grp, zero_division=0))
            brier = float(brier_score_loss(y_t_grp, y_p_grp))

            tn, fp, fn, tp = confusion_matrix(y_t_grp, y_pred_grp, labels=[0, 1]).ravel()
            fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0

            group_metrics[str(group)] = {
                "n_samples": n_samples,
                "base_rate": float(np.mean(y_t_grp)),
                "recall": rec,
                "precision": prec,
                "fpr": fpr,
                "brier_score": brier,
            }

        # Calculate maximum disparities
        recalls = [m["recall"] for m in group_metrics.values()]
        max_recall_gap = float(max(recalls) - min(recalls)) if recalls else 0.0

        briers = [m["brier_score"] for m in group_metrics.values()]
        max_brier_gap = float(max(briers) - min(briers)) if briers else 0.0

        logger.info(
            f"Fairness Audit [{subgroup_name}]: Evaluated {len(unique_groups)} groups. "
            f"Max Recall Gap = {max_recall_gap:.3f} | Max Brier Gap = {max_brier_gap:.3f}"
        )

        return {
            "attribute": subgroup_name,
            "groups": group_metrics,
            "max_recall_disparity": max_recall_gap,
            "max_brier_disparity": max_brier_gap,
            "fairness_flag": max_recall_gap > 0.15,  # Flag if recall disparity exceeds 15%
        }

"""Cost-sensitive threshold optimizer.

Replaces arbitrary 0.5 default with explicit cost-weighted optimization:
Cost = C_FN * False_Negatives + C_FP * False_Positives.
Sweeps cost ratio (e.g., 2:1 to 5:1) to map the precision/recall Pareto frontier.
"""

from typing import Any
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, confusion_matrix

from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


class CostSensitiveThresholdOptimizer:
    """Optimizes decision boundaries across a configurable cost ratio sweep."""

    def __init__(self, c_fn_to_fp_ratio: float = 3.0):
        """Initialize optimizer.

        Args:
            c_fn_to_fp_ratio: Cost of missing an at-risk student (False Negative)
                              relative to cost of an extra advisory check-in (False Positive).
        """
        self.c_fn_to_fp_ratio = c_fn_to_fp_ratio
        self.optimal_threshold = 0.5

    def optimize_threshold(
        self, y_true: np.ndarray, y_prob: np.ndarray, ratio: float = None
    ) -> dict[str, Any]:
        """Find the threshold minimizing expected cost for a specific cost ratio."""
        cost_ratio = ratio if ratio is not None else self.c_fn_to_fp_ratio
        thresholds = np.linspace(0.05, 0.95, 100)

        best_cost = float("inf")
        best_threshold = 0.5
        best_cm = None
        best_precision = 0.0
        best_recall = 0.0

        for thresh in thresholds:
            y_pred = (y_prob >= thresh).astype(int)
            tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()

            # Cost calculation: C_FP = 1, C_FN = cost_ratio
            total_cost = (cost_ratio * fn) + (1.0 * fp)

            if total_cost < best_cost:
                best_cost = total_cost
                best_threshold = thresh
                best_cm = (tn, fp, fn, tp)
                best_precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
                best_recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0

        self.optimal_threshold = best_threshold
        tn, fp, fn, tp = best_cm

        return {
            "cost_ratio": cost_ratio,
            "optimal_threshold": float(best_threshold),
            "expected_cost": float(best_cost),
            "confusion_matrix": {"TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp)},
            "recall": float(best_recall),
            "precision": float(best_precision),
        }

    def sweep_cost_ratios(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
        ratios: list[float] = None,
    ) -> list[dict[str, Any]]:
        """Sweep across multiple cost ratios to present the decision frontier for mentor review."""
        if ratios is None:
            ratios = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]

        logger.info(f"Sweeping cost ratios across: {ratios}")
        sweep_results = []
        for r in ratios:
            res = self.optimize_threshold(y_true, y_prob, ratio=r)
            sweep_results.append(res)
            logger.info(
                f"Ratio {r:.1f}:1 -> Threshold = {res['optimal_threshold']:.3f} "
                f"| Recall = {res['recall']:.3f} | Precision = {res['precision']:.3f} "
                f"| FNs = {res['confusion_matrix']['FN']} | FPs = {res['confusion_matrix']['FP']}"
            )

        return sweep_results

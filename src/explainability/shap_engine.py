"""TreeSHAP Explainability Core.

Enforces:
1. Global Feature Rankings (Cohort-level drivers)
2. Local Attribution (Per-student feature contributions)
3. Plain-Language Translation (Technical features -> Advisor-friendly labels)
"""

from typing import Any, Optional
import numpy as np
import pandas as pd
import shap

from src.utils.logging import get_logger

logger = get_logger(__name__)

# Feature translation dictionary mapping technical columns to plain language
FEATURE_NAME_MAP = {
    "Curricular units 1st sem (approved)": "Units Approved in 1st Semester",
    "Curricular units 1st sem (grade)": "Average Grade in 1st Semester",
    "Curricular units 1st sem (evaluations)": "Number of Evaluations Attended (1st Sem)",
    "Curricular units 1st sem (enrolled)": "Units Enrolled (1st Sem)",
    "Admission grade": "College Admission Grade",
    "Previous qualification (grade)": "Prior Schooling / Entrance Grade",
    "Tuition fees up to date": "Tuition Fee Payment Status",
    "Scholarship holder": "Scholarship Beneficiary",
    "Debtor": "Outstanding Institutional Dues",
    "Age at enrollment": "Age at Enrollment",
    "Gender": "Gender",
    "Displaced": "Out-of-Town / Displaced Student Status",
    "Application mode": "Admission Category / Route",
    "Course": "Degree Program / Major",
}


class TreeSHAPExplainer:
    """Computes exact TreeSHAP values and human-readable attributions for tree models."""

    def __init__(self, model: Any, feature_names: list[str]):
        """Initialize TreeSHAP explainer with a fitted tree model and feature names."""
        self.model = model
        self.feature_names = feature_names
        logger.info("Initializing TreeExplainer for tree ensemble...")
        self.explainer = shap.TreeExplainer(model)

    def explain_instance(
        self, x_instance: np.ndarray, top_k: int = 4
    ) -> list[dict[str, Any]]:
        """Explain an individual student's prediction with local SHAP values."""
        if x_instance.ndim == 1:
            x_2d = x_instance.reshape(1, -1)
        else:
            x_2d = x_instance

        shap_values = self.explainer.shap_values(x_2d)

        # Handle binary classification output formats (single array vs list of 2)
        if isinstance(shap_values, list) and len(shap_values) == 2:
            vals = shap_values[1][0]
        elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
            vals = shap_values[0, :, 1]
        else:
            vals = shap_values[0]

        abs_vals = np.abs(vals)
        top_indices = np.argsort(abs_vals)[::-1][:top_k]
        total_abs_top = sum(abs_vals[idx] for idx in top_indices) or 1.0

        factors = []
        for idx in top_indices:
            feat_name = self.feature_names[idx]
            sv = float(vals[idx])
            plain_label = FEATURE_NAME_MAP.get(feat_name, feat_name)
            direction = "elevated_risk" if sv > 0 else "protective"
            pct = round(float((abs_vals[idx] / total_abs_top) * 100), 1)

            factors.append({
                "technical_feature": feat_name,
                "factor_name": plain_label,
                "direction": direction,
                "shap_value": sv,
                "importance_pct": pct,
            })

        return factors

    def explain_global(self, X_sample: np.ndarray, top_k: int = 10) -> list[dict[str, Any]]:
        """Compute mean absolute SHAP values across a cohort sample for global ranking."""
        shap_values = self.explainer.shap_values(X_sample)
        if isinstance(shap_values, list) and len(shap_values) == 2:
            vals = shap_values[1]
        elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
            vals = shap_values[:, :, 1]
        else:
            vals = shap_values

        mean_abs_shap = np.mean(np.abs(vals), axis=0)
        top_indices = np.argsort(mean_abs_shap)[::-1][:top_k]

        global_factors = []
        for idx in top_indices:
            feat_name = self.feature_names[idx]
            global_factors.append({
                "feature": feat_name,
                "label": FEATURE_NAME_MAP.get(feat_name, feat_name),
                "mean_abs_shap": float(mean_abs_shap[idx]),
            })

        return global_factors

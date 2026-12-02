"""SHAP explanations folded back to the original (human-readable) features.

SHAP explains the base model before calibration. Tree ensembles from sklearn (random
forest) are explained in probability units; boosted trees and logistic regression in
log-odds. Either way the sign and relative size are what the UI shows ("raises" or
"lowers" the estimate, and share of the explanation), not raw units.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import shap

from src.academic.features import label
from src.models.oulad_manifests import CATEGORICAL_FEATURES


def _original_feature(processed_name: str, feature_cols: list[str]) -> str:
    """Map 'num__total_clicks' / 'cat__gender_F' back to 'total_clicks' / 'gender'."""
    kind, _, rest = processed_name.partition("__")
    if kind == "num":
        return rest
    matches = [c for c in feature_cols if c in CATEGORICAL_FEATURES and rest.startswith(c + "_")]
    return max(matches, key=len) if matches else rest


class ModelExplainer:
    def __init__(self, artifact: dict[str, Any]):
        self.artifact = artifact
        model = artifact["base_model"]
        if artifact["model_name"] == "logistic_regression":
            self._explainer = shap.LinearExplainer(model, artifact["background"])
            self.units = "log-odds"
        else:
            self._explainer = shap.TreeExplainer(model)
            self.units = "probability" if artifact["model_name"] == "random_forest" else "log-odds"

        cols = artifact["feature_cols"]
        originals = [_original_feature(n, cols) for n in artifact["feature_names_out"]]
        self.original_features = list(dict.fromkeys(originals))
        index = {f: i for i, f in enumerate(self.original_features)}
        # (n_processed, n_original) 0/1 matrix that sums one-hot columns into their feature
        self._fold = np.zeros((len(originals), len(self.original_features)))
        for j, f in enumerate(originals):
            self._fold[j, index[f]] = 1.0

    def _raw_shap(self, X: pd.DataFrame) -> tuple[np.ndarray, float]:
        Xp = self.artifact["preprocessor"].transform(X[self.artifact["feature_cols"]])
        values = self._explainer.shap_values(Xp)
        base = self._explainer.expected_value
        if isinstance(values, list):  # older shap: one array per class
            values, base = values[1], np.atleast_1d(base)[1]
        values = np.asarray(values)
        if values.ndim == 3:  # (n, features, classes)
            values = values[:, :, 1]
            base = np.atleast_1d(base)[1]
        return values, float(np.atleast_1d(base)[-1])

    def contributions(self, X: pd.DataFrame) -> tuple[np.ndarray, float]:
        """(n_rows, n_original_features) signed contributions and the explainer's base value."""
        raw, base = self._raw_shap(X)
        return raw @ self._fold, base

    def drivers(self, X: pd.DataFrame, top_k: int | None = 5) -> list[list[dict[str, Any]]]:
        """Per row: features sorted by absolute contribution, with direction and share."""
        contrib, _ = self.contributions(X)
        out = []
        for i in range(len(X)):
            row = contrib[i]
            total = float(np.abs(row).sum()) or 1.0
            order = np.argsort(-np.abs(row))
            if top_k is not None:
                order = order[:top_k]
            items = []
            for j in order:
                feat = self.original_features[j]
                value = X.iloc[i][feat]
                items.append({
                    "feature": feat,
                    "label": label(feat),
                    "value": None if pd.isna(value) else (value.item() if hasattr(value, "item") else value),
                    "contribution": round(float(row[j]), 5),
                    "share": round(float(abs(row[j]) / total), 4),
                    "direction": "raises" if row[j] > 0 else "lowers",
                })
            out.append(items)
        return out

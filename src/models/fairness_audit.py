"""Subgroup fairness audit on pooled out-of-fold predictions.

The original runner reported fairness from fold 0 only and let tiny or unknown groups
(e.g. the ~220-student "Missing" IMD band) set the maximum gap. This module measures
gaps on all out-of-fold predictions at once, restricts the headline gap to groups that
are known and large enough, reports recall AND false-positive-rate gaps, and attaches
bootstrap 95% confidence intervals so a gap near the 0.15 guide line is not over-read.
"""

from __future__ import annotations

from typing import Any, Iterable

import numpy as np
import pandas as pd

AUDIT_ATTRIBUTES: tuple[str, ...] = ("gender", "disability", "age_band", "imd_band")
MIN_GROUP_SIZE = 250
GAP_LIMIT = 0.15
MISSING_LABEL = "Missing"


def _rates(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, float]:
    pos = y_true == 1
    neg = ~pos
    recall = float((y_pred[pos] == 1).mean()) if pos.any() else float("nan")
    fpr = float((y_pred[neg] == 1).mean()) if neg.any() else float("nan")
    return recall, fpr


def _group_gaps(codes: np.ndarray, y_true: np.ndarray, y_pred: np.ndarray, n_groups: int) -> tuple[float, float]:
    """Max-min recall and FPR across eligible groups (codes >= 0), vectorised for bootstrapping."""
    keep = codes >= 0
    c, t, p = codes[keep], y_true[keep], y_pred[keep]
    pos_n = np.bincount(c[t == 1], minlength=n_groups)
    tp_n = np.bincount(c[(t == 1) & (p == 1)], minlength=n_groups)
    neg_n = np.bincount(c[t == 0], minlength=n_groups)
    fp_n = np.bincount(c[(t == 0) & (p == 1)], minlength=n_groups)
    with np.errstate(invalid="ignore", divide="ignore"):
        recall = np.where(pos_n > 0, tp_n / pos_n, np.nan)
        fpr = np.where(neg_n > 0, fp_n / neg_n, np.nan)
    rec_gap = float(np.nanmax(recall) - np.nanmin(recall)) if np.isfinite(recall).sum() >= 2 else 0.0
    fpr_gap = float(np.nanmax(fpr) - np.nanmin(fpr)) if np.isfinite(fpr).sum() >= 2 else 0.0
    return rec_gap, fpr_gap


def audit_attribute(
    df: pd.DataFrame,
    attribute: str,
    min_group: int = MIN_GROUP_SIZE,
    n_boot: int = 500,
    seed: int = 42,
) -> dict[str, Any]:
    """Audit one attribute. `df` needs columns y_true, y_prob, y_pred and `attribute`."""
    labels = df[attribute].astype(object).fillna(MISSING_LABEL).astype(str).to_numpy()
    y_true = df["y_true"].to_numpy().astype(int)
    y_pred = df["y_pred"].to_numpy().astype(int)
    y_prob = df["y_prob"].to_numpy().astype(float)

    groups: dict[str, dict[str, Any]] = {}
    eligible: list[str] = []
    for g in sorted(np.unique(labels)):
        m = labels == g
        rec, fpr = _rates(y_true[m], y_pred[m])
        n, n_pos = int(m.sum()), int(y_true[m].sum())
        is_eligible = g != MISSING_LABEL and n >= min_group and 0 < n_pos < n
        groups[g] = {
            "n": n,
            "n_positive": n_pos,
            "recall": round(rec, 4),
            "fpr": round(fpr, 4),
            "brier": round(float(np.mean((y_prob[m] - y_true[m]) ** 2)), 4),
            "in_headline_gap": is_eligible,
            "reason_excluded": None if is_eligible else (
                "unknown value" if g == MISSING_LABEL else f"n<{min_group} or single-class"
            ),
        }
        if is_eligible:
            eligible.append(g)

    code_of = {g: i for i, g in enumerate(eligible)}
    codes = np.array([code_of.get(g, -1) for g in labels])
    rec_gap, fpr_gap = _group_gaps(codes, y_true, y_pred, len(eligible))

    rng = np.random.default_rng(seed)
    n = len(labels)
    boot = np.empty((n_boot, 2))
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        boot[b] = _group_gaps(codes[idx], y_true[idx], y_pred[idx], len(eligible))
    rec_ci = np.percentile(boot[:, 0], [2.5, 97.5])
    fpr_ci = np.percentile(boot[:, 1], [2.5, 97.5])

    all_rec = [s["recall"] for s in groups.values() if not np.isnan(s["recall"])]
    return {
        "groups": groups,
        "recall_gap": round(rec_gap, 4),
        "recall_gap_ci95": [round(float(rec_ci[0]), 4), round(float(rec_ci[1]), 4)],
        "fpr_gap": round(fpr_gap, 4),
        "fpr_gap_ci95": [round(float(fpr_ci[0]), 4), round(float(fpr_ci[1]), 4)],
        "recall_gap_all_groups": round(max(all_rec) - min(all_rec), 4) if len(all_rec) >= 2 else 0.0,
        "flagged": bool(rec_gap > GAP_LIMIT or fpr_gap > GAP_LIMIT),
        "flag_robust": bool(rec_ci[0] > GAP_LIMIT or fpr_ci[0] > GAP_LIMIT),
    }


def audit_pooled(
    df: pd.DataFrame,
    attributes: Iterable[str] = AUDIT_ATTRIBUTES,
    min_group: int = MIN_GROUP_SIZE,
    n_boot: int = 500,
    seed: int = 42,
) -> dict[str, Any]:
    """Audit every available attribute on pooled out-of-fold predictions."""
    return {
        attr: audit_attribute(df, attr, min_group=min_group, n_boot=n_boot, seed=seed)
        for attr in attributes
        if attr in df.columns
    }

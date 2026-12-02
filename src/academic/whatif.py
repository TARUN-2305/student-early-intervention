"""What-if scenarios over inputs a student controls.

A scenario edits a few base quantities (assignments submitted, average score, late
submissions, days active, online activity, days since last activity), keeps the other
aggregates consistent with them, and recomputes ratios with the pipeline's own
`compute_derived_features`. It shows how the MODEL responds; it is not a causal promise.
Demographic and profile features can never be edited.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.academic.features import LEVER_KEYS, LEVERS
from src.data.oulad_pipeline import compute_derived_features

CLICK_TYPE_COLS = (
    "clicks_oucontent", "clicks_forumng", "clicks_resource", "clicks_quiz",
    "clicks_homepage", "clicks_subpage", "clicks_other_types",
)


class InvalidScenario(ValueError):
    """Raised when a scenario edits something that is not a student-controllable lever."""


def lever_bounds(row: pd.Series, cutoff_day: int) -> dict[str, dict[str, Any]]:
    """Allowed range and current value for each lever, for this student at this checkpoint."""
    due = int(row["assessments_due_count"])
    submitted = int(row["assessments_submitted_count"])
    clicks = float(row["total_clicks"])
    max_days = int(cutoff_day + max(0, int(row.get("pre_course_active_days", 0))))
    bounds = {
        "assessments_submitted_count": (0, max(due, submitted)),
        "mean_assessment_score": (0, 100),
        "late_submissions_count": (0, submitted),
        "active_days": (0, max_days),
        "total_clicks": (0, float(max(2000.0, 5 * clicks))),
        "days_since_last_activity": (0, cutoff_day),
    }
    notes = {
        "assessments_submitted_count": None if due > 0 else "No assignment was due yet at this checkpoint.",
        "mean_assessment_score": None if submitted > 0 else "Applies once at least one assignment is submitted.",
    }
    out = {}
    for lv in LEVERS:
        lo, hi = bounds[lv.key]
        value = row[lv.key]
        out[lv.key] = {
            "label": lv.label, "unit": lv.unit, "step": lv.step,
            "min": lo, "max": hi,
            "value": float(value) if not pd.isna(value) else 0.0,
            "note": notes.get(lv.key),
        }
    return out


def apply_scenario(
    row: pd.Series, edits: dict[str, float], cutoff_day: int, typical_assignment_weight: float
) -> pd.Series:
    """Return a new feature row with `edits` applied and every dependent feature kept consistent."""
    unknown = set(edits) - LEVER_KEYS
    if unknown:
        raise InvalidScenario(f"Not student-controllable: {sorted(unknown)}")

    bounds = lever_bounds(row, cutoff_day)
    e = {k: float(np.clip(v, bounds[k]["min"], bounds[k]["max"])) for k, v in edits.items()}
    new = row.copy()

    # --- Assignments -------------------------------------------------------------------
    old_n = int(row["assessments_submitted_count"])
    old_mean = float(row["mean_assessment_score"] or 0.0)
    old_late = int(row["late_submissions_count"])
    new_n = int(round(e.get("assessments_submitted_count", old_n)))
    new_mean = e.get("mean_assessment_score", old_mean)
    if new_n == 0:
        new_mean = 0.0  # the pipeline imputes 0 when nothing has been submitted
    elif old_n == 0 and "mean_assessment_score" not in e:
        new_mean = 60.0  # a first submission needs some score; 60 is a modest pass-level default
    new_late = int(round(min(e.get("late_submissions_count", old_late), new_n)))

    if (new_n, new_mean, new_late) != (old_n, old_mean, old_late):
        old_marks = float(row["weighted_score_accumulated"])
        if old_n > 0 and old_mean > 0 and old_marks > 0:
            per_assignment = old_marks / (old_n * old_mean / 100.0)
        else:
            per_assignment = typical_assignment_weight
        new["weighted_score_accumulated"] = per_assignment * new_n * new_mean / 100.0
        old_delay = float(row["mean_submission_delay"])
        if new_n == 0:
            new["mean_submission_delay"] = 0.0
        elif new_late == 0:
            new["mean_submission_delay"] = min(0.0, old_delay)
        elif old_late > 0:
            new["mean_submission_delay"] = old_delay * (new_late / old_late) * (old_n / new_n if new_n else 1)
        else:
            new["mean_submission_delay"] = max(old_delay, 1.0) * new_late / new_n
        new["assessments_submitted_count"] = new_n
        new["mean_assessment_score"] = new_mean
        new["late_submissions_count"] = new_late

    # --- Online activity ---------------------------------------------------------------
    if "total_clicks" in e:
        old_clicks = float(row["total_clicks"])
        target = e["total_clicks"]
        if old_clicks > 0:
            r = target / old_clicks
            for col in CLICK_TYPE_COLS + ("recent_clicks_window", "early_clicks_window", "pre_course_clicks"):
                new[col] = float(row[col]) * r
        else:  # no history: treat new activity as course content spread evenly over the period
            share_recent = min(14, cutoff_day) / max(1, cutoff_day)
            share_early = min(14, cutoff_day) / max(1, cutoff_day)
            new["clicks_oucontent"] = target
            new["recent_clicks_window"] = target * share_recent
            new["early_clicks_window"] = target * share_early
        new["total_clicks"] = target
        if target > 0 and float(new["active_days"]) == 0 and "active_days" not in e:
            new["active_days"] = 1

    if "active_days" in e:
        new["active_days"] = int(round(e["active_days"]))
    if float(new["total_clicks"]) == 0:
        new["active_days"] = 0
    if "days_since_last_activity" in e:
        new["days_since_last_activity"] = e["days_since_last_activity"]
    if int(new["active_days"]) == 0:
        new["days_since_last_activity"] = cutoff_day

    frame = compute_derived_features(new.to_frame().T.infer_objects())
    return frame.iloc[0]

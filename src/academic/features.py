"""Human-readable feature labels and the what-if levers a student can actually change."""

from __future__ import annotations

from dataclasses import dataclass

FEATURE_LABELS: dict[str, str] = {
    # Profile (demographics are only in feature sets A-D, never in E)
    "gender": "Gender",
    "region": "Region",
    "highest_education": "Prior education level",
    "imd_band": "Area deprivation band",
    "age_band": "Age band",
    "num_of_prev_attempts": "Previous attempts at this module",
    "studied_credits": "Credits being studied",
    "disability": "Declared disability",
    "module_presentation_length": "Course length (days)",
    "registration_lead_days": "Days registered before start",
    # Assessments
    "assessments_due_count": "Assignments due so far",
    "assessments_submitted_count": "Assignments submitted",
    "assessment_submission_rate": "Share of due assignments submitted",
    "mean_assessment_score": "Average assignment score",
    "has_submitted_assessment": "Submitted at least one assignment",
    "late_submissions_count": "Late submissions",
    "mean_submission_delay": "Average days late",
    "weighted_score_accumulated": "Course marks earned so far",
    # Online learning platform (VLE)
    "total_clicks": "Online activity (clicks)",
    "active_days": "Days active online",
    "clicks_per_active_day": "Activity per active day",
    "unique_resources_visited": "Different resources opened",
    "pre_course_clicks": "Activity before the course started",
    "pre_course_active_days": "Days active before the course",
    "clicks_oucontent": "Course content views",
    "clicks_forumng": "Forum activity",
    "clicks_resource": "Resource downloads",
    "clicks_quiz": "Quiz activity",
    "clicks_homepage": "Course homepage visits",
    "clicks_subpage": "Course sub-page visits",
    "clicks_other_types": "Other online activity",
    "recent_clicks_window": "Activity in the last 14 days",
    "early_clicks_window": "Activity in the first 14 days",
    "activity_trend_ratio": "Recent vs early activity",
    "days_since_last_activity": "Days since last online activity",
}


def label(feature: str) -> str:
    return FEATURE_LABELS.get(feature, feature.replace("_", " ").capitalize())


@dataclass(frozen=True)
class Lever:
    """A what-if input a student controls. Bounds are resolved per student in whatif.py."""

    key: str
    label: str
    unit: str
    step: float


LEVERS: tuple[Lever, ...] = (
    Lever("assessments_submitted_count", "Assignments submitted", "assignments", 1),
    Lever("mean_assessment_score", "Average assignment score", "out of 100", 1),
    Lever("late_submissions_count", "Late submissions", "assignments", 1),
    Lever("active_days", "Days active online", "days", 1),
    Lever("total_clicks", "Online activity", "clicks", 10),
    Lever("days_since_last_activity", "Days since last online activity", "days", 1),
)
LEVER_KEYS = frozenset(lv.key for lv in LEVERS)


def _n(value: object) -> int:
    try:
        return int(round(float(value)))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0


def _s(n: int, one: str, many: str) -> str:
    return one if n == 1 else many


def chart_reasons(f: dict, drivers: list[dict], limit: int = 2) -> list[str]:
    """Short reasons for the mentor's chart, each carrying the real value behind a driver that raised the estimate.

    The student page explains the model in full; the chart needs a scannable line such as
    "2 of 2 assignments not submitted · last active 42 days ago" rather than bare feature names.
    """
    out: list[str] = []
    seen: set[str] = set()

    def add(tag: str, text: str) -> None:
        if tag not in seen and len(out) < limit:
            seen.add(tag)
            out.append(text)

    due, sub = _n(f.get("assessments_due_count")), _n(f.get("assessments_submitted_count"))
    for d in sorted(drivers, key=lambda x: -float(x.get("share", 0) or 0)):
        if d.get("direction") != "raises":
            continue
        feat = d.get("feature", "")
        if feat in ("assessments_submitted_count", "assessment_submission_rate", "has_submitted_assessment",
                    "weighted_score_accumulated", "mean_assessment_score") and due > sub:
            add("submissions", f"{due - sub} of {due} {_s(due, 'assignment', 'assignments')} not submitted")
        elif feat in ("mean_assessment_score", "weighted_score_accumulated") and sub > 0:
            add("scores", f"average score {_n(f.get('mean_assessment_score'))}/100")
        elif feat in ("late_submissions_count", "mean_submission_delay") and _n(f.get("late_submissions_count")) > 0:
            late = _n(f.get("late_submissions_count"))
            add("late", f"{late} late {_s(late, 'submission', 'submissions')}")
        elif feat == "days_since_last_activity":
            days = _n(f.get("days_since_last_activity"))
            add("recency", f"last active {days} {_s(days, 'day', 'days')} ago")
        elif feat in ("recent_clicks_window", "activity_trend_ratio"):
            clicks = _n(f.get("recent_clicks_window"))
            add("recent", f"{clicks} {_s(clicks, 'click', 'clicks')} online in the last 14 days")
        elif feat in ("total_clicks", "active_days", "clicks_per_active_day", "unique_resources_visited") or feat.startswith("clicks_"):
            days = _n(f.get("active_days"))
            add("activity", f"{days} active {_s(days, 'day', 'days')} online so far")
        elif feat == "num_of_prev_attempts" and _n(f.get("num_of_prev_attempts")) > 0:
            add("attempts", f"attempt {_n(f.get('num_of_prev_attempts')) + 1} at this module")
        elif feat == "studied_credits":
            add("credits", f"studying {_n(f.get('studied_credits'))} credits")
        elif feat in ("pre_course_clicks", "pre_course_active_days"):
            days = _n(f.get("pre_course_active_days"))
            add("pre", f"{days} active {_s(days, 'day', 'days')} before the course")
        elif feat == "registration_lead_days":
            lead = _n(f.get("registration_lead_days"))
            add("registration", f"registered {lead} {_s(lead, 'day', 'days')} before the start")
    return out

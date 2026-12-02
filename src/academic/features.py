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

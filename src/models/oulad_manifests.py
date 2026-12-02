"""Authoritative feature manifests for OULAD longitudinal early-warning experiments.

Frozen in docs/EXPERIMENT_PROTOCOL.md.
Eliminates implicit or diverging feature definitions across runners.
"""

from typing import Dict, List, Literal

FeatureFamily = Literal["demographic_static", "formative_assessment", "vle_clickstream"]

# 1. Experiment A: Static Baseline (10 features)
# Reflects admissions and demographic attributes known prior to or at enrollment day 0.
MANIFEST_EXP_A: List[str] = [
    "gender",
    "region",
    "highest_education",
    "imd_band",
    "age_band",
    "num_of_prev_attempts",
    "studied_credits",
    "disability",
    "module_presentation_length",
    "registration_lead_days",
]

# 2. Formative Assessment Delta (8 features)
# Course submission event metrics and conditionally safe scores (date_submitted <= T).
MANIFEST_ASSESSMENT_DELTA: List[str] = [
    "assessments_due_count",
    "assessments_submitted_count",
    "assessment_submission_rate",
    "mean_assessment_score",
    "has_submitted_assessment",
    "late_submissions_count",
    "mean_submission_delay",
    "weighted_score_accumulated",
]

# 3. VLE Behavioral Clickstream Delta (17 features)
# LMS click events, recency velocity, and category breakdowns up to day T.
# 100% free of grading delay assumptions.
MANIFEST_VLE_DELTA: List[str] = [
    "total_clicks",
    "active_days",
    "clicks_per_active_day",
    "unique_resources_visited",
    "pre_course_clicks",
    "pre_course_active_days",
    "clicks_oucontent",
    "clicks_forumng",
    "clicks_resource",
    "clicks_quiz",
    "clicks_homepage",
    "clicks_subpage",
    "clicks_other_types",
    "recent_clicks_window",
    "early_clicks_window",
    "activity_trend_ratio",
    "days_since_last_activity",
]

# Nested Ladders:
MANIFEST_EXP_B: List[str] = MANIFEST_EXP_A + MANIFEST_ASSESSMENT_DELTA
MANIFEST_EXP_C: List[str] = MANIFEST_EXP_A + MANIFEST_VLE_DELTA
MANIFEST_EXP_D: List[str] = MANIFEST_EXP_A + MANIFEST_ASSESSMENT_DELTA + MANIFEST_VLE_DELTA

# 4. Experiment E: everything in D except protected / sensitive demographics.
# Profile-only features (Exp A) score barely above the base rate, so this tests whether the
# served model can drop attributes a student cannot change and that drive subgroup gaps.
PROTECTED_ATTRIBUTES: frozenset[str] = frozenset({"gender", "region", "imd_band", "age_band", "disability"})
MANIFEST_EXP_E: List[str] = [f for f in MANIFEST_EXP_D if f not in PROTECTED_ATTRIBUTES]

FEATURE_MANIFESTS: Dict[str, List[str]] = {
    "exp_a_static": MANIFEST_EXP_A,
    "exp_b_static_assessment": MANIFEST_EXP_B,
    "exp_c_static_vle": MANIFEST_EXP_C,
    "exp_d_full": MANIFEST_EXP_D,
    "exp_e_no_demographics": MANIFEST_EXP_E,
}

# Categorical columns requiring encoding / imputation
CATEGORICAL_FEATURES: List[str] = [
    "gender",
    "region",
    "highest_education",
    "imd_band",
    "age_band",
    "disability",
]

# Identifier, cohort filtering, and target columns strictly prohibited from entering X
FORBIDDEN_COLUMNS: set[str] = {
    "id_student",
    "code_module",
    "code_presentation",
    "final_result",
    "target_risk",
    "date_registration",
    "date_unregistration",
    "checkpoint",
    "cutoff_day",
}

# Features that contain assessment scoring info (subject to grading delay methodological limitation)
ASSESSMENT_SCORE_FEATURES: set[str] = {
    "mean_assessment_score",
    "weighted_score_accumulated",
}

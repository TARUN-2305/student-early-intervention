"""Data schemas for early-warning assistant API.

Defines Pydantic models for cohort risk summaries, student risk indicators,
counterfactual intervention targets, and curated study recommendations.
"""

from typing import Optional
from pydantic import BaseModel, Field


class StudentRiskFactor(BaseModel):
    """Individual contributing factor derived from TreeSHAP attribution."""
    factor_name: str = Field(..., description="Human-readable contributing factor label")
    technical_feature: str = Field(..., description="Internal pipeline feature name")
    direction: str = Field(..., description="'elevated_risk' or 'protective'")
    importance_pct: float = Field(..., description="Relative contribution percentage (0-100)")


class CounterfactualPlan(BaseModel):
    """Actionable improvement targets derived from constrained counterfactual search."""
    target_metric: str = Field(..., description="Actionable feature name (e.g., Attendance)")
    current_value: float = Field(..., description="Current observed value")
    recommended_target: float = Field(..., description="Target value required to drop risk tier")
    unit: str = Field(..., description="Unit of measurement (e.g. '%', 'assignments')")
    guidance_text: str = Field(..., description="Empathetic advice for the student")


class StudyResource(BaseModel):
    """Learning resource retrieved from curated OER / NPTEL knowledge base."""
    resource_id: str
    course_id: str
    topic: str
    title: str
    resource_type: str  # nptel_video, lecture_notes, practice_set
    url: str
    difficulty: str  # foundational, intermediate, advanced


class StudentRiskProfile(BaseModel):
    """Complete academic risk assessment profile for a student."""
    student_id: str
    cohort_year: str
    department: str
    checkpoint: str  # 'Week 4', 'Week 8', 'Post-IA1'
    calibrated_risk_score: float = Field(..., ge=0.0, le=1.0)
    risk_tier: str  # 'Low', 'Moderate', 'High'
    top_factors: list[StudentRiskFactor]
    counterfactuals: list[CounterfactualPlan]
    recommended_resources: list[StudyResource]


class CohortSummary(BaseModel):
    """Aggregate cohort statistics for faculty advisors."""
    total_students: int
    low_risk_count: int
    moderate_risk_count: int
    high_risk_count: int
    checkpoint: str
    top_cohort_factors: list[str]
    students: list[StudentRiskProfile]

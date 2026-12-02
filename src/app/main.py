"""FastAPI application for Academic Early-Warning Assistant.

Exposes REST API endpoints and serves dual role dashboards:
1. Faculty Advisor Cohort Dashboard: overview, risk-tier filters, student roster, SHAP drivers.
2. Student Advisory View: personal risk indicators, counterfactual goals, curated learning resources.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

from src.app.schemas import (
    CohortSummary,
    StudentRiskProfile,
    StudentRiskFactor,
    CounterfactualPlan,
    StudyResource,
)
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="Intelligent Academic Assistant for Student Early-Warning Analytics",
    description="Leakage-safe, checkpoint-based early-warning system with calibrated risk, TreeSHAP, and counterfactuals.",
    version="1.0.0",
)

templates_dir = Path(__file__).parent / "templates"
templates_dir.mkdir(parents=True, exist_ok=True)
templates = Jinja2Templates(directory=str(templates_dir))


# Mock in-memory fixtures for early scaffolding (ADR 07)
MOCK_STUDENTS: list[StudentRiskProfile] = [
    StudentRiskProfile(
        student_id="STD-4401",
        cohort_year="2024-2028",
        department="AIML",
        checkpoint="Week 4 (Post-IA1)",
        calibrated_risk_score=0.74,
        risk_tier="High",
        top_factors=[
            StudentRiskFactor(
                factor_name="Internal Assessment 1 Below Median",
                technical_feature="academic_ia1_score",
                direction="elevated_risk",
                importance_pct=42.0,
            ),
            StudentRiskFactor(
                factor_name="Attendance Below 75% Requirement",
                technical_feature="attendance_percentage",
                direction="elevated_risk",
                importance_pct=31.0,
            ),
            StudentRiskFactor(
                factor_name="High Prior Semester Performance",
                technical_feature="previous_semester_sgpa",
                direction="protective",
                importance_pct=15.0,
            ),
        ],
        counterfactuals=[
            CounterfactualPlan(
                target_metric="Attendance Rate",
                current_value=68.0,
                recommended_target=80.0,
                unit="%",
                guidance_text="Attending the next 6 consecutive lecture sessions brings you above the 75% threshold and drops predicted risk to Moderate.",
            ),
            CounterfactualPlan(
                target_metric="Assignment 2 Submission",
                current_value=0.0,
                recommended_target=1.0,
                unit="submissions",
                guidance_text="Submitting Assignment 2 before the deadline provides +5 marks buffer before IA2.",
            ),
        ],
        recommended_resources=[
            StudyResource(
                resource_id="NPTEL-CS201-M03",
                course_id="CS201",
                topic="Linked Lists & Pointers",
                title="NPTEL: Data Structures Week 3 - Singly & Doubly Linked Lists",
                resource_type="nptel_video",
                url="https://nptel.ac.in/courses/106102064",
                difficulty="foundational",
            ),
            StudyResource(
                resource_id="NOTES-CS201-U2",
                course_id="CS201",
                topic="Dynamic Memory Allocation",
                title="Department Lecture Notes: Memory Management in C/C++",
                resource_type="lecture_notes",
                url="#",
                difficulty="intermediate",
            ),
        ],
    ),
    StudentRiskProfile(
        student_id="STD-4402",
        cohort_year="2024-2028",
        department="AIML",
        checkpoint="Week 4 (Post-IA1)",
        calibrated_risk_score=0.48,
        risk_tier="Moderate",
        top_factors=[
            StudentRiskFactor(
                factor_name="Attendance Dip in Week 3",
                technical_feature="attendance_percentage",
                direction="elevated_risk",
                importance_pct=35.0,
            ),
            StudentRiskFactor(
                factor_name="Consistent Lab Evaluation Scores",
                technical_feature="lab_continuous_eval",
                direction="protective",
                importance_pct=28.0,
            ),
        ],
        counterfactuals=[
            CounterfactualPlan(
                target_metric="Attendance Rate",
                current_value=73.0,
                recommended_target=78.0,
                unit="%",
                guidance_text="Maintain attendance above 78% to stay in the Low Risk safety category.",
            )
        ],
        recommended_resources=[
            StudyResource(
                resource_id="NPTEL-CS201-M04",
                course_id="CS201",
                topic="Stack & Queue Implementations",
                title="NPTEL: Data Structures Week 4 - Stacks and Applications",
                resource_type="nptel_video",
                url="https://nptel.ac.in/courses/106102064",
                difficulty="intermediate",
            )
        ],
    ),
    StudentRiskProfile(
        student_id="STD-4403",
        cohort_year="2024-2028",
        department="AIML",
        checkpoint="Week 4 (Post-IA1)",
        calibrated_risk_score=0.18,
        risk_tier="Low",
        top_factors=[
            StudentRiskFactor(
                factor_name="Strong IA1 Score (Top Quartile)",
                technical_feature="academic_ia1_score",
                direction="protective",
                importance_pct=52.0,
            ),
            StudentRiskFactor(
                factor_name="Excellent Attendance (92%)",
                technical_feature="attendance_percentage",
                direction="protective",
                importance_pct=38.0,
            ),
        ],
        counterfactuals=[],
        recommended_resources=[
            StudyResource(
                resource_id="OER-CS201-ADV",
                course_id="CS201",
                topic="Advanced Trees & Graphs",
                title="MIT OCW: Advanced Data Structures - Self Balancing Trees",
                resource_type="practice_set",
                url="https://ocw.mit.edu",
                difficulty="advanced",
            )
        ],
    ),
]


@app.get("/api/cohort/summary", response_model=CohortSummary)
def get_cohort_summary():
    """Return cohort overview statistics and student records for faculty advisors."""
    try:
        from src.app.service import inference_service
        students = inference_service.get_cohort_students()
        if not students:
            students = MOCK_STUDENTS
    except Exception as e:
        logger.warning(f"Using mock cohort due to inference service exception: {e}")
        students = MOCK_STUDENTS

    low = sum(1 for s in students if s.risk_tier == "Low")
    mod = sum(1 for s in students if s.risk_tier == "Moderate")
    high = sum(1 for s in students if s.risk_tier == "High")

    return CohortSummary(
        total_students=len(students),
        low_risk_count=low,
        moderate_risk_count=mod,
        high_risk_count=high,
        checkpoint="Semester 1 (Mid-Term Checkpoint)",
        top_cohort_factors=[
            "Units Approved Below Course Average",
            "1st Semester Evaluations Attended",
            "College Admission Grade",
        ],
        students=students,
    )


@app.get("/api/student/{student_id}/risk", response_model=StudentRiskProfile)
def get_student_risk(student_id: str):
    """Return individual student risk profile, contributing factors, and counterfactuals."""
    try:
        from src.app.service import inference_service
        profile = inference_service.get_student_profile(student_id)
        if profile:
            return profile
    except Exception as e:
        logger.warning(f"Error retrieving live profile: {e}")

    for s in MOCK_STUDENTS:
        if s.student_id == student_id:
            return s
    raise HTTPException(status_code=404, detail=f"Student {student_id} not found")


@app.get("/", response_class=HTMLResponse)
def faculty_dashboard(request: Request):
    """Render Faculty Advisor dashboard view."""
    summary = get_cohort_summary()
    return templates.TemplateResponse(
        request=request,
        name="faculty_dashboard.html",
        context={"summary": summary},
    )


@app.get("/student/{student_id}", response_class=HTMLResponse)
def student_dashboard(request: Request, student_id: str):
    """Render Student Advisory dashboard view."""
    profile = get_student_risk(student_id)
    return templates.TemplateResponse(
        request=request,
        name="student_dashboard.html",
        context={"student": profile},
    )

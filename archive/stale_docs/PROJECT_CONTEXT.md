# Project Context: AI-Based Intelligent Academic Assistant

**System Name:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Context:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Undergraduate Internship, Team 44)  
**Faculty Mentor:** Dr. K. Viswavardhan Reddy, Associate Professor, Dept. of AIML, RVCE  
**Document Purpose:** Living technical context and system onboarding reference for developers and researchers.

---

## 1. Project Purpose & Problem Space

Higher educational institutions routinely identify struggling students reactively—often after end-of-semester examination results or late internal assessments when little remediating runway remains. Existing educational data mining (EDM) systems in the published literature typically suffer from four fatal shortcomings:
1. **Pervasive Data Leakage:** Models predict final performance (e.g., G3 in the UCI dataset) using end-of-semester or near-final indicators (G1/G2), inflating accuracy (95%+) while offering zero real lead time.
2. **Uncalibrated Output:** Raw classifier scores are output directly; a "70% risk" prediction rarely corresponds to a 70% actual failure rate.
3. **Superficial Explainability:** Explanations rarely exceed static global feature importance charts; they lack local, student-actionable guidance.
4. **Generic Recommendations:** Systems fall back to naive if/else rules (e.g., "low attendance $\to$ attend more classes") rather than curriculum-grounded learning interventions.

This project delivers a **leakage-safe, checkpoint-based early-warning platform** that predicts academic risk early in the semester, provides calibrated probabilities, explains predictions with TreeSHAP and constrained counterfactuals, and maps weaknesses to curated, verified learning resources via a retrieval-augmented generation (RAG) framework.

---

## 2. Current State of Repository

- **Knowledge Base:** Comprehensive reverse-engineering knowledge base consisting of 26 structured analytical documents (`00_PROJECT_BRIEF.md` through `25_RESEARCH_QUALITY_SELF_REVIEW.md`).
- **Source Code Status:** Baseline engineering phase complete. Implemented:
  - Temporal feature extraction and checkpoint slicing (`src/data/temporal_pipeline.py`).
  - Baseline leakage benchmark demonstrating interim grade autocorrelation (`src/models/baseline.py`).
  - Calibrated model ladder training and threshold optimization (`src/models/train.py`, `calibration.py`, `thresholds.py`, `fairness.py`).
  - TreeSHAP and constrained counterfactual search (`src/explainability/`).
  - Curated educational KB and retrieval engine (`src/recommendations/`, `data/curated_kb.json`).
  - FastAPI serving layer and interactive web dashboards (`src/app/`).
- **Model Serving Distinction:**
  - *Research / Benchmark Model:* LightGBM champion trained on 3,096 UCI Dropout samples in Colab (PR-AUC 0.8759, Recall 0.8451 @ threshold 0.268). Metadata stored in `models/pipeline_metadata.json`.
  - *Current Local Runtime Model:* Calibrated Random Forest fallback (30 estimators, depth 6, fitted on 1,500 samples at startup) in `src/app/service.py`.
  - *Future Production Path:* Direct loading of serialized pipeline artifacts from disk without runtime refitting.
- **Data Status:** UCI Dropout and UCI Student Performance ingested in `data/raw/`. OULAD ingestion is pending the next implementation phase.
- **Testing Coverage:** Automated leakage test suite (`tests/leakage/test_leakage.py`) passing 5/5. Automated test suites for XAI, recommendations, fairness, and API endpoints are pending.

---

## 3. High-Level Architecture & Pipeline

```
Raw Checkpoint Data (OULAD / UCI / Institutional)
           │
           ▼
[1. Temporal Ingestion & Checkpoint Slicing] (Strict cutoff at t <= T)
           │
           ▼
[2. Classical ML Inference Engine] (Random Forest / XGBoost / LightGBM)
           │
           ▼
[3. Isotonic / Platt Probability Calibration] (Brier score evaluated)
           │
           ▼
[4. Explainability Core] (Local TreeSHAP + Actionable Counterfactuals)
           │
           ▼
[5. Recommendation Retrieval] (Content-based match to Curated OER / NPTEL KB)
           │
           ▼
[6. Narration Layer (Optional)] (Strict RAG-grounded plain-language translation)
           │
           ▼
[7. Web Presentation Layer] (FastAPI Backend + Faculty & Student Views)
```

---

## 4. Technology Stack & Justification

| Component | Technology | Technical Justification |
|---|---|---|
| **Programming Language** | Python 3.10+ | Standard across modern EDM, ML, and data processing ecosystems. |
| **Data Processing** | `pandas`, `numpy`, `scipy` | Fast vectorized manipulation of tabular and time-series clickstream data. |
| **Tabular ML Core** | `scikit-learn`, `xgboost`, `lightgbm` | Tree-based models dominate tabular data up to 10K–30K rows (Grinsztajn et al., 2022); deep tabular architectures add overhead without performance gains. |
| **Explainability** | `shap` (TreeExplainer), Custom Counterfactuals | Exact, polynomial-time Shapley values for tree ensembles; custom constrained search ensures non-actionable features are protected. |
| **Backend API** | FastAPI, Pydantic v2, Uvicorn | High performance, native async support, strict data typing, automated OpenAPI documentation. |
| **Database** | SQLite, SQLAlchemy | Lightweight, zero-deployment overhead for prototype/demo; easily migrated to PostgreSQL if required. |
| **GenAI / RAG** | Google Gemini API (or local Ollama) | Confined strictly to explanation narration and study plan phrasing grounded in retrieved resources. |
| **Testing** | `pytest`, `pytest-cov` | Automated unit, leakage, and fairness assertion suites. |

---

## 5. Major System Components

1. **`src/data/` (ETL & Temporal Pipeline):** Slices longitudinal interactions (e.g., OULAD daily clickstream, assessment submissions) strictly by checkpoint cutoff week $T$.
2. **`src/models/` (Model Ladder & Calibration):** Encapsulates Logistic Regression, Random Forest, XGBoost, and LightGBM models wrapped in `CalibratedClassifierCV`.
3. **`src/explainability/` (XAI Core):** Computes per-student Shapley values and performs local gradient-free search to find minimal adjustments in mutable features (e.g., $+15\%$ attendance, $+1$ assignment) to transition risk from High $\to$ Low.
4. **`src/recommendations/` (Resource KB & RAG):** Matches identified weakness tags to a curated repository of NPTEL video modules, lecture notes, and textbook chapters.
5. **`src/app/` (Web Application):** Exposes REST endpoints and serves dual role-based dashboards:
   - **Faculty Advisor View:** Sorted risk table, aggregate cohort trends, key contributors.
   - **Student View:** Private indicators, actionable counterfactual targets, specific learning material links.

---

## 6. Data Model & Entities

- **Student:** `student_id` (UUID pseudonym), `cohort_year`, `department`, `sensitive_attributes` (demographics for fairness audits only).
- **Course:** `course_id`, `course_name`, `credits`, `semester`.
- **Checkpoint Snapshot:** `checkpoint_id`, `student_id`, `course_id`, `week_number`, `attendance_pct`, `ia1_score`, `ia2_score`, `lms_engagement_score`.
- **Prediction Record:** `prediction_id`, `checkpoint_id`, `calibrated_risk_score`, `risk_tier` (Low/Mod/High), `top_shap_features`, `counterfactual_plan`.
- **Curated Resource:** `resource_id`, `course_id`, `topic_tags`, `title`, `source_url`, `difficulty_level`, `resource_type`.

---

## 7. Development Setup

```bash
# Clone and enter workspace
cd files

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows PowerShell: .venv\Scripts\Activate.ps1

# Install project dependencies
pip install -r requirements.txt

# Run full test suite including leakage assertions
pytest tests/
```

---

## 8. Known Limitations & Technical Debt

- **Model Serialization & Serving Separation:** The winning LightGBM pipeline (.joblib) remains in the external Colab environment. The local web service currently uses a fast calibrated Random Forest fallback. Direct artifact deserialization is an outstanding technical requirement.
- **Leakage Scope Distinction:** Current empirical evidence demonstrates interim-grade autocorrelation ($G_1/G_2 \to G_3$) on UCI Student Performance; longitudinal clickstream early-warning dynamics remain to be demonstrated on OULAD.
- **Threshold Optimization Nature:** Operating threshold (0.268) is an empirical optimum obtained from a discrete 100-step grid search on validation data, not a continuous mathematical invariant.
- **Subgroup Fairness Violation:** Subgroup fairness audits reveal a 0.332 recall disparity on Scholarship status (exceeding the 0.15 threshold), driven by baseline dropout rate imbalances ($\sim 10\%$ vs $\sim 37\%$). Mitigation is required before production deployment.
- **Counterfactual Actionability Ambiguity:** Tuition payment status is categorized as actionable in prototype code; institutional review is needed to decide whether fee arrears constitute student-actionable study behavior.
- **Test Coverage Depth:** Automated test coverage is currently focused on temporal leakage assertions (5/5). Test suites for explainability, recommendations, and API integration are pending.
- **Public Data Domain Shift:** The primary public datasets (OULAD - UK distance learning; UCI Dropout - Portuguese polytechnic) do not mirror RVCE's exact 2-Internal-Assessment / end-semester engineering schedule.
- **Static vs. Temporal Trade-off:** Enrollment-time static features may dominate temporal activity features in early checkpoints. This must be verified empirically via ablation studies on OULAD.
- **Resource KB Manual Curation:** Curating high-quality NPTEL and departmental course resources requires manual domain effort for each new course pilot.

---

## 9. Regulatory & Ethical Posture (India DPDPA 2023 / 2025)

- **Section 9 Compliance:** Strict checks ensure minor students ($<18$) are not subjected to automated behavioral profiling without verifiable parental consent.
- **Data Minimization:** Names, roll numbers, family income, and home addresses are never ingested.
- **Supportive Tone:** All UI phrasing promotes growth and early support rather than stigmatizing labels.

---

## 10. Mentor Alignment & Novelty Sign-Off Gate

- **Proposal Alignment Prerequisite:** Foundation and baseline engineering (environment, dataset fetching, leakage demonstration, and early web scaffolding) proceed immediately on public data.
- **Novelty Sign-Off Gate:** Specific novelty claims (formal checkpoint-based reformulation, pilot course selection for resource curation, and cost ratio setting) must be confirmed in parallel with mentor Dr. K. Viswavardhan Reddy via the structured questions in `22_MENTOR_QUESTIONS.md` before advanced model promotion and final claims are finalized.

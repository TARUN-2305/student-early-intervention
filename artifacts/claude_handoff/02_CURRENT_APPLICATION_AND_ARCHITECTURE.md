# 02. Current Application and Architecture

**Document Classification:** Claude Review Handoff Package (File 2 of 5)  
**Date:** October 15, 2026  
**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Repository State:** Prototype Web Application Scaffolding (Pre-OULAD Portuguese Dataset Fallback)  

---

## 1. High-Level Architecture Overview

The deployed application is a lightweight FastAPI web service with server-rendered Jinja2 templates, styled using Tailwind CSS (via CDN). 

Despite extensive research on the Open University Learning Analytics Dataset (OULAD), **the web application is entirely decoupled from OULAD**. It runs a local fallback pipeline that trains a small Random Forest model on an offline Portuguese university dataset (`student_dropout.csv`) every time the server boots.

```
                              Client Web Browser
                                      │
                   ┌──────────────────┴──────────────────┐
                   ▼                                     ▼
     Faculty Cohort View (/)                Student Advisory View (/student/{id})
     [src/app/templates/faculty_dashboard.html]  [src/app/templates/student_dashboard.html]
                   │                                     │
                   └──────────────────┬──────────────────┘
                                      │ HTTP GET
                                      ▼
                      FastAPI Router (src/app/main.py)
                                      │
                                      ▼
               EarlyWarningInferenceService (src/app/service.py)
               ┌──────────────────────┴──────────────────────┐
               ▼                                             ▼
  Runtime Random Forest Model                  Explainability & Grounding
  - Fitted at server startup (1,500 rows)      - TreeSHAPExplainer (shap_engine.py)
  - Trained on UCI Dropout (Portuguese data)   - ConstrainedCounterfactualSearch (counterfactual.py)
  - Calibrated via Isotonic Regression         - GroundedRecommendationEngine (recommender.py)
               │                                             │
               ▼                                             ▼
  Offline CSV: data/raw/uci_dropout/            Curated Knowledge Base:
  student_dropout.csv (4,424 rows)              data/curated_kb.json (6 entries)
```

---

## 2. Component Inspection

### 2.1 Frontend & User Interface
- **Technology Stack:** Server-rendered HTML with Jinja2 templates (`fastapi.templating.Jinja2Templates`), styled with Tailwind CSS via CDN (`https://cdn.tailwindcss.com`) and Inter typography via Google Fonts. No JavaScript frameworks (React, Vue, Svelte) are used.
- **Implemented Views:**
  1. `src/app/templates/faculty_dashboard.html` (117 lines):
     - Displays four summary statistic cards: Total Cohort Size, Elevated Risk Count, Moderate Watchlist Count, and On Track Count.
     - Displays a sortable tabular roster showing: `Student ID`, `Risk Tier` (High/Moderate/Low badge), `Calibrated Risk %`, `Primary Contributing Factors (TreeSHAP)`, and an action button `Advisory View →`.
     - Links directly to individual student advisory pages: `/student/{student_id}`.
  2. `src/app/templates/student_dashboard.html` (105 lines):
     - Displays a supportive header with a status pill: "Priority Focus Recommended" (High), "Active Monitoring" (Moderate), or "On Good Trajectory" (Low).
     - Displays an advisory note reminding students to consult with faculty mentors before Internal Assessment 2 (IA2).
     - Displays an "Actionable Goal Recommendations" grid showing counterfactual target adjustments (e.g., `Attendance Rate: 68.0% → 80.0%`).
     - Displays a "Recommended Learning Material" list showing retrieved course links, resource titles, formats, and an external link button `Open Resource →`.
     - Has a back-link `← Cohort Roster` returning to `/`.

### 2.2 Backend & API Architecture
Implemented in `src/app/main.py` (249 lines):
- **FastAPI Application:** Instantiated as `app = FastAPI(title="Intelligent Academic Assistant...", version="1.0.0")`.
- **Exposed Endpoints (4 Total):**
  1. `GET /` (`faculty_dashboard`): Returns HTML page rendering `faculty_dashboard.html`.
  2. `GET /student/{student_id}` (`student_dashboard`): Returns HTML page rendering `student_dashboard.html`.
  3. `GET /api/cohort/summary` (Response Model: `CohortSummary`): Returns JSON payload containing total student count, risk tier distributions, and the list of student profile objects.
  4. `GET /api/student/{student_id}/risk` (Response Model: `StudentRiskProfile`): Returns JSON payload containing an individual student's calibrated risk score, top risk factors, counterfactual plans, and study recommendations.
- **Missing Endpoints:**
  - **No POST / PUT / PATCH endpoints:** There is zero ability to submit new data, create students, or update grades.
  - **No dynamic prediction endpoint:** The API cannot accept feature vectors to generate on-the-fly predictions.
  - **No auth / login endpoints:** There are no sessions, tokens, user roles, or permissions.

### 2.3 Database & Data Persistence
- **Relational / Document Database:** **NONE.** There is no PostgreSQL, MySQL, SQLite, or MongoDB instance.
- **ORM / Migrations:** No SQLAlchemy, Tortoise, Prisma, or Alembic models exist.
- **Data Models:** Strictly defined as Pydantic v2 schemas in `src/app/schemas.py`:
  - `StudentRiskFactor`: `factor_name`, `technical_feature`, `direction`, `importance_pct`.
  - `CounterfactualPlan`: `target_metric`, `current_value`, `recommended_target`, `unit`, `guidance_text`.
  - `StudyResource`: `resource_id`, `course_id`, `topic`, `title`, `resource_type`, `url`, `difficulty`.
  - `StudentRiskProfile`: `student_id`, `cohort_year`, `department`, `checkpoint`, `calibrated_risk_score`, `risk_tier`, `top_factors`, `counterfactuals`, `recommended_resources`.
  - `CohortSummary`: `total_students`, `low_risk_count`, `moderate_risk_count`, `high_risk_count`, `checkpoint`, `top_cohort_factors`, `students`.
- **Runtime Data Storage:** In-memory Python list (`self.sample_profiles` in `EarlyWarningInferenceService`).

### 2.4 Authentication & Security
- **Authentication:** **Completely absent.** Anyone accessing the server can view all student records and advisor views.
- **Access Control / RBAC:** None. The student view and faculty view are differentiated only by URL path (`/` vs `/student/{id}`).
- **Privacy Controls:** No tenant isolation, no pseudonymization at runtime, no audit logging.

### 2.5 Model Loading & Inference Mechanism
Implemented in `src/app/service.py` (`EarlyWarningInferenceService`):
- **Model Ingestion Reality:** The service **does not load any pre-trained model file** from disk.
- **Startup Training:** When the Python module is imported, `__init__()` calls `_initialize_pipeline()`:
  1. Checks if `data/raw/uci_dropout/student_dropout.csv` exists.
  2. Binarizes the Portuguese `Target` column (`Dropout` $\to 1$, others $\to 0$).
  3. Slices the dataset to the `semester_1` checkpoint (30 features) via `TemporalFeaturePipeline.slice_uci_dropout()`.
  4. Fits a `StandardScaler()` on the features.
  5. Instantiates and trains a `RandomForestClassifier(n_estimators=30, max_depth=6, random_state=42, class_weight='balanced')` **on the first 1,500 samples**.
  6. Fits an isotonic calibrator via `CalibratedModelWrapper(self.model, method="isotonic")` on the same 1,500 samples with 3-fold CV.
  7. Instantiates `ConstrainedCounterfactualSearch()` and `GroundedRecommendationEngine()`.
  8. Pre-computes exactly **20 student profiles** (`_cache_sample_profiles(n_samples=20)`):
     - Takes rows 0 through 19 from `student_dropout.csv`.
     - Synthesizes student IDs: `STD-1000` to `STD-1019`.
     - Assigns hardcoded strings: `cohort_year="2024-2028"`, `department="AIML"`, `checkpoint="Semester 1 (Mid-Term)"`.
     - Runs TreeSHAP attribution and counterfactual search on each row.
     - Saves the 20 objects into `self.sample_profiles`.
- **Inference Lookup:** When `get_student_profile(student_id)` is called, it iterates through `self.sample_profiles` to find a matching ID.
- **Hardcoded Mock Fallback:** If `service.py` throws an unhandled exception or returns empty results, `main.py` falls back to `MOCK_STUDENTS`: three static hardcoded objects (`STD-4401`, `STD-4402`, `STD-4403`) with fictional Indian engineering context (e.g., "Internal Assessment 1 Below Median", "NPTEL Data Structures").

### 2.6 Explainability Logic (`src/explainability/`)
1. **TreeSHAP Engine (`shap_engine.py`):**
   - Uses `shap.TreeExplainer(self.model)`.
   - Maps technical feature names to human-readable strings using a hardcoded dictionary (`FEATURE_NAME_MAP`).
   - Notice: `FEATURE_NAME_MAP` translates columns specific to the Portuguese UCI Dropout dataset (e.g., `Curricular units 1st sem (approved)` $\to$ `"Units Approved in 1st Semester"`). It contains **zero OULAD features**.
2. **Constrained Counterfactual Search (`counterfactual.py`):**
   - Partitions features into mutable vs immutable via keyword matching (`ACTIONABLE_KEYWORDS` vs `IMMUTABLE_KEYWORDS`).
   - Actionable keywords: `evaluations`, `approved`, `grade`, `attendance`, `assignment`, `submission`, `tuition`.
   - Immutable keywords: `gender`, `sex`, `age`, `nationality`, `mother`, `father`, `displaced`, `marital`.
   - Iteratively perturbs actionable features in positive steps of $+0.25$ standard deviations (up to 20 steps) until calibrated probability falls below `safe_threshold = 0.25`.
   - Caveat (ADR 10): `tuition` is classified as actionable, meaning the engine can recommend a struggling student "clear tuition dues" to reduce academic failure risk.

### 2.7 Recommendation Logic (`src/recommendations/recommender.py`)
- **Knowledge Base:** Reads `data/curated_kb.json`.
- **Knowledge Base Size:** Contains exactly **6 curated learning resources** (primarily CS201 Data Structures video lectures from NPTEL and RVCE lecture notes).
- **Matching Mechanism:** 
  1. Tokenizes TreeSHAP features flagged with `direction == "elevated_risk"`.
  2. Computes set intersection between feature name tokens and resource `topic_tags`.
  3. Adds $+2$ points for matching course ID and $+3$ points per matching keyword.
  4. Returns the top 2 highest-scoring resources.
  5. If no tags match, falls back to `GEN-MENTOR-CONSULT` ("Academic Advisor Office Hours").
- **Generative AI / LLMs:** **NONE.** No OpenAI, Anthropic, Gemini, or local LLM API calls exist in the application code.

### 2.8 Configuration & Deployment
- **Configuration:** Managed via `src/utils/config.py` using `pydantic-settings` or simple dataclass paths (`DATA_RAW_DIR`, `DATA_PROCESSED_DIR`, etc.).
- **Deployment Artifacts:** **None.** No Dockerfile, `docker-compose.yml`, Kubernetes manifests, Helm charts, or systemd service configurations exist.
- **Execution Method:** Manually launched via `uvicorn src.app.main:app --reload`.

---

## 3. Concrete Feature Behavior Map

| Feature | What it does | Input required | Input source | Output produced | Current status |
|---|---|---|---|---|---|
| **Cohort Roster Overview** | Displays aggregate counts of low, moderate, and high risk students in the cohort. | Array of student risk profiles. | **Loaded from offline dataset** (computed at boot from rows 0-19 of `student_dropout.csv`) OR **Simulated/hardcoded** (`MOCK_STUDENTS`). | 4 metric cards on `/` and JSON summary at `/api/cohort/summary`. | VERIFIED IMPLEMENTATION (Hardcoded 20-student cache) |
| **Student Risk Table** | Lists 20 students sorted by risk score with badges and top TreeSHAP factor tags. | Pre-computed student risk records. | **Loaded from offline dataset** (`student_dropout.csv` rows 0-19). | Interactive HTML table on `/`. | VERIFIED IMPLEMENTATION (Static rows only) |
| **Student Risk Profile View** | Renders personal risk tier, score, and advisory notes for one student. | Student ID in URL path (`/student/{id}`). | **Loaded from offline dataset** (looked up from 20-sample memory cache). | HTML page on `/student/{student_id}` or JSON at `/api/student/{id}/risk`. | VERIFIED IMPLEMENTATION (Limited to IDs `STD-1000` to `STD-1019`) |
| **TreeSHAP Factor Explanation** | Displays top 3 features driving elevated risk or protective status. | Instance feature vector (30 scaled numerical values). | **Loaded from offline dataset** (`student_dropout.csv` row corresponding to student index). | List of `StudentRiskFactor` with plain-language labels and % contribution. | VERIFIED IMPLEMENTATION (Fitted on Portuguese features) |
| **Actionable Counterfactual Goals** | Displays target metric adjustments required to lower risk below 25%. | Calibrated model predict_proba function and student feature vector. | **Loaded from offline dataset** (`student_dropout.csv`). | List of `CounterfactualPlan` with current value, target value, and advice text. | VERIFIED IMPLEMENTATION (Iterative greedy search) |
| **Curated Resource Recommendations** | Recommends 2 NPTEL or lecture note links matching student weaknesses. | List of weak TreeSHAP feature names. | **Simulated / Offline KB** (`data/curated_kb.json` containing 6 hardcoded entries). | List of `StudyResource` cards with external URLs. | VERIFIED IMPLEMENTATION (Keyword overlap search) |
| **Dynamic Student Scoring** | Accepts an arbitrary student's marks/attendance and predicts risk in real time. | Real-time academic metrics. | **Not available** (No POST endpoint, no input form, no feature ingestion pipeline). | None. | **NOT IMPLEMENTED** |
| **OULAD Checkpoint Scoring** | Displays Week 4, 8, or 12 risk predictions using OULAD models and clickstream data. | OULAD temporal features. | **Not connected** (OULAD parquets and models are not referenced in `service.py`). | None. | **NOT IMPLEMENTED (Research disconnected from app)** |
| **Student Authentication / Login** | Enables a student to log in and see only their own data. | Username / password / SSO. | **Not available** (No auth tables, routes, or sessions). | None. | **NOT IMPLEMENTED** |
| **LMS / ERP Data Synchronization** | Automatically pulls attendance and internal assessment marks from university systems. | Campus ERP credentials / API tokens. | **Not available** (No university integrations exist). | None. | **NOT IMPLEMENTED** |

---

## 4. Implemented vs Planned Functionality

| Capability | Documented / Intended Status | Actual Implementation Reality |
|---|---|---|
| **Early Warning Checkpoints** | Multi-checkpoint system (Week 4, Week 8, Week 12). | **Single static slice:** The app hardcodes `checkpoint="Semester 1 (Mid-Term)"` or `"Week 4 (Post-IA1)"`. No checkpoint switching exists in the UI or service. |
| **ML Serving** | Champion LightGBM pipeline loaded from disk. | **Runtime Random Forest fallback:** 30 trees, depth 6, fitted on 1,500 Portuguese records at startup. Champion `.joblib` is never loaded. |
| **Dataset Serving** | OULAD longitudinal behavioral clickstreams. | **Portuguese UCI Dropout:** 20 precomputed records with synthetic "AIML" labels. OULAD is entirely unused in the web app. |
| **Explainability** | Full TreeSHAP attribution. | **Implemented:** Runs exact TreeSHAP, but feature names correspond to Portuguese polytechnic curriculum, not Indian engineering courses. |
| **Recommendations** | Dynamic RAG narrating curated OER/NPTEL library. | **Static dictionary match:** Keyword overlap against 6 JSON entries. No LLM generation or dynamic retrieval. |
| **Student Interaction** | Private student advisory dashboard with goal tracking. | **Read-only static view:** A student can only view a pre-calculated card linked from the faculty roster. Cannot track progress or input updates. |
| **Security & Privacy** | DPDPA Section 9 compliant child privacy and RBAC. | **Zero security:** No authentication, no role separation, unencrypted plaintext HTTP. |

# 05. Current State and Open Problems

**Document Classification:** Claude Review Handoff Package (File 5 of 5)  
**Date:** October 15, 2026  
**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Context:** Critical State Assessment, Technical Debt Register, and Strategic Decision Space  

---

## 1. Honest System Assessment: What Actually Works vs What Does Not

```
┌────────────────────────────────────────────────┬────────────────────────────────────────────────┐
│               WHAT ACTUALLY WORKS              │            WHAT IS BROKEN OR MISSING           │
├────────────────────────────────────────────────┼────────────────────────────────────────────────┤
│ 1. OULAD Streaming ETL (src/data/oulad_pipeline)│ 1. OULAD Model Integration in App (ZERO links) │
│    - Chunked processing of 10.65M clicks       │ 2. Live Student Input & Dynamic Scoring (NONE) │
│    - Strict temporal event masking             │ 3. Database & User Persistence (NONE)          │
│ 2. 144 Audited Offline Research Experiments    │ 4. Authentication & Role-Based Access (NONE)   │
│    - Group 5-Fold CV, Persistent, Temporal     │ 5. Campus ERP / LMS Integrations (NONE)        │
│    - 10 authoritative synthesis tables         │ 6. Real-World Student Utility (Passive labels) │
│ 3. Automated Test Suite (tests/)               │ 7. Pre-trained Model Loading (Fitted at boot)  │
│    - 26/26 tests passing in 42.4s              │ 8. Knowledge Base Scale (Only 6 entries)       │
│ 4. TreeSHAP & Constrained Counterfactuals     │ 9. Socioeconomic Fairness in Boosting (IMD)    │
│ 5. FastAPI Scaffolding (Local prototype)       │ 10. Meaningful Student Value Proposition (NONE)│
└────────────────────────────────────────────────┴────────────────────────────────────────────────┘
```

### 1.1 What Works (Verified Engineering & Science)
- **Streaming Big-Data Processing:** `src/data/oulad_pipeline.py` reliably streams 453 MB of raw clickstream logs in 1M-row chunks, aggregates behavioral statistics, and caches leakage-safe Parquets in seconds without memory blowouts.
- **Leakage-Safe Methodological Rigor:** The repository has proven that temporal leakage can be systematically prevented. `tests/data/test_oulad_pipeline.py` (6 tests), `tests/leakage/test_leakage.py` (5 tests), and `tests/models/test_oulad_preflight.py` (15 tests) guarantee zero target leakage, zero post-checkpoint event contamination, and strictly grouped cross-validation.
- **Scientific Findings on OULAD:** The three-phase experimental synthesis definitively resolved the survivor-bias hypothesis (Phase B) and established temporal domain degradation bounds (Phase C).

### 1.2 What Is Broken or Disconnected
- **The Great Model Disconnect:** The 144 OULAD experiments produced zero runtime model binaries. The serving app in `src/app/service.py` trains a 30-tree Random Forest on 1,500 rows of Portuguese dropout data at startup. The research and the application are two completely separate software universes.
- **The Static Display Trap:** The web dashboard (`localhost:8000`) is a static gallery. It displays 20 precomputed rows. A user cannot enter data, upload a transcript, or query a prediction for anyone else.
- **Missing Integration Layer:** There is no integration with Moodle, Google Classroom, Canvas, or campus ERPs. The app expects data that it cannot acquire.

---

## 2. Engineering Maturity Audit

| Component | Implemented? | Tested? | Integrated with App? | Production-Ready? | Technical Notes / Evidence |
|---|:---:|:---:|:---:|:---:|---|
| **OULAD Streaming ETL Pipeline** | **YES** | **YES** (6/6 tests) | **NO** | **NO** | `src/data/oulad_pipeline.py`. Solid offline data pipeline; produces Parquets. |
| **OULAD Feature Manifests & Matrix** | **YES** | **YES** (15/15 tests) | **NO** | **NO** | `src/models/oulad_manifests.py`, `configs/oulad_experiment_matrix.json`. Fully verified offline. |
| **OULAD Experiment Runner** | **YES** | **YES** (Local & Colab) | **NO** | **NO** | `src/models/oulad_experiments.py`. Executed 144 runs; not designed for online serving. |
| **Probability Calibration Wrapper** | **YES** | **YES** (Implicit in runs) | **YES** (In fallback) | **NO** | `src/models/calibration.py`. Fits Isotonic regression via `CalibratedClassifierCV`. |
| **Cost-Sensitive Threshold Optimizer** | **YES** | **YES** (Matrix runs) | **PARTIAL** (Hardcoded 0.268) | **NO** | `src/models/thresholds.py`. Grid sweep works offline; hardcoded in service. |
| **TreeSHAP Explainer Engine** | **YES** | **NO** (No unit test) | **YES** | **NO** | `src/explainability/shap_engine.py`. Generates local SHAP on Portuguese data. |
| **Constrained Counterfactual Search** | **YES** | **NO** (No unit test) | **YES** | **NO** | `src/explainability/counterfactual.py`. Greedy step search; contains tuition flaw (ADR 10). |
| **Grounded Recommendation Engine** | **YES** | **NO** (No unit test) | **YES** | **NO** | `src/recommendations/recommender.py`. Keyword set intersection against 6 JSON entries. |
| **FastAPI Backend Endpoints** | **YES** (4 GET routes) | **NO** (No API tests) | **N/A** | **NO** | `src/app/main.py`. Server runs, but lacks POST, auth, database, and validation. |
| **Jinja2 Frontend Dashboards** | **YES** (2 templates) | **NO** (Manual visual) | **YES** | **NO** | `src/app/templates/`. Tailored for demo viewing; zero interactive student inputs. |
| **Database & User Persistence** | **NO** | **NO** | **NO** | **NO** | Zero database infrastructure exists. |
| **Authentication & Authorization** | **NO** | **NO** | **NO** | **NO** | Zero auth exists. |

---

## 3. Detailed Technical Debt & Architectural Conflicts

### 3.1 Technical Debt Item 1: Model Serving Decoupling (ADR 09)
- **Problem:** The champion models (LightGBM on UCI Dropout and Random Forest on OULAD) were evaluated in remote execution environments (Google Colab). Their serialized pipeline binaries (`.joblib`) were never integrated into `service.py`.
- **Current Workaround:** `EarlyWarningInferenceService` fits a miniature Random Forest on 1,500 Portuguese records at boot time.
- **Architectural Debt:** Startup latency is high, memory is wasted re-fitting an unvalidated model on every process restart, and the model being served has no relation to the research paper.

### 3.2 Technical Debt Item 2: The Tuition Mutability Flaw (ADR 10)
- **Problem:** In `src/explainability/counterfactual.py`, `"tuition"` is listed in `ACTIONABLE_KEYWORDS`.
- **Consequence:** The engine can generate a counterfactual telling an economically struggling student that paying their tuition fees will reduce their academic failure risk.
- **Root Cause:** In the Portuguese dataset, `Tuition fees up to date` is highly predictive of graduation. But tuition payment is a financial liquidity constraint, not an actionable academic study habit. Recommending it is insensitive and ethically unacceptable.

### 3.3 Technical Debt Item 3: Curated Knowledge Base Stub
- **Problem:** Previous documentation claimed the presence of an extensive repository of 30 curated educational assets.
- **Code Reality:** Inspection of `data/curated_kb.json` reveals **exactly 6 entries** (four CS201 Data Structures links, one lecture note, and one generic advisor office hours entry). The recommendation engine cannot generalize beyond this single course module.

### 3.4 Technical Debt Item 4: Socioeconomic Subgroup Fairness Disparities
- **Problem:** In OULAD Phase A and Phase B, the Index of Multiple Deprivation (IMD) recall disparity exceeded the $0.15$ threshold in all models (up to $0.321$). In Phase C, XGBoost ($0.158$), LightGBM ($0.141$), and Logistic Regression ($0.226$) failed fairness audits.
- **Implication:** If deployed in an institutional setting, students from disadvantaged socioeconomic backgrounds would receive significantly lower recall (more missed at-risk students) unless algorithmic fairness corrections (equalized odds thresholding) are applied.

---

## 4. The Core Product Dilemma: Why the Current Concept Fails as a Student Product

If we honestly evaluate the current project against a real student's daily life, three critical failures emerge:

### Failure 1: The Prediction Target Mismatch
- The models predict **binary terminal course failure / dropout** ($y \in \{0, 1\}$).
- In a real collegiate setting (such as RVCE), students rarely drop out in the middle of a semester. Their actual pain points are:
  - *"I have an Internal Assessment in 48 hours and I don't understand Dynamic Programming."*
  - *"I have a 30-page research paper or lab record to write and I don't know where to start."*
  - *"I am overwhelmed by coursework and cannot prioritize my assignments this week."*
- Predicting a student's probability of dropping out does **nothing** to solve any of these acute problems.

### Failure 2: Risk Scores Are Demoralizing and Passive
- Showing a struggling student a red badge saying *"Your failure probability is 74%"* induces anxiety, fatalism, and stigma.
- It provides no agency, no immediate relief, and no active workspace.

### Failure 3: The Data Input Trap
- To compute this unhelpful risk score, the system demands that the student manually input grades and attendance records that are hidden behind institutional walls.
- The exchange rate is disastrous: **High friction in $\to$ Demoralizing label out.**

---

## 5. Strategic Decision Space for Claude's Review

This section defines the open architectural choices for Claude's upcoming review, without predetermining the outcome:

```
                                    Strategic Decision Space
                                               │
             ┌─────────────────────────────────┼─────────────────────────────────┐
             ▼                                 ▼                                 ▼
         OPTION A                          OPTION B                          OPTION C
     Double Down on                     Clean Separation:                 Radical Pivot:
  Institutional Triage                 Research Monograph                Student-Centric AI
- Abandon student-facing framing     - Freeze OULAD as an academic      - Discard tabular dropout
- Sell/build for college admins       paper / benchmark                  prediction & OULAD
- Integrate with campus ERPs         - Build a completely independent   - Build an active, high-value
- Heavy institutional sales cycle     student product from scratch       student learning tool
```

### Components That Can Be Preserved in Any Future Direction:
1. **Engineering Discipline:** The clean-room structure, rigorous test suites (`pytest`), and leak-free data management.
2. **Grounded Educational Retrieval:** The concept of connecting student needs to verified syllabus and curriculum assets without hallucination.
3. **Actionable Explanations:** The philosophical commitment to giving users actionable guidance rather than opaque black-box outputs.

### Components That Should Likely Be Deprecated or Abandoned:
1. **The Tabular Dropout Prediction Core:** Predicting dropout probabilities via tree models has near-zero utility for self-directed student use.
2. **OULAD Dataset Dependencies:** OULAD clickstream assumptions are irrelevant to real collegiate student applications.
3. **The Static Portuguese Demo App:** The startup-fitted Random Forest on `student_dropout.csv` is technical debt and should be retired.
4. **Manual Data Entry Workflows:** Any concept requiring students to manually log attendance or test scores.

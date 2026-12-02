# Build Plan: Phased Implementation Roadmap

This document outlines the structured, dependency-aware implementation plan for developing the early-warning assistant.

---

## 1. Overview & Phasing Strategy

The build plan follows an incremental architecture: each phase produces an independently runnable, verifiable milestone.

```
Phase 1: Environment & Project Scaffolding
   │
Phase 2: Data Acquisition & Leakage-Safe Feature Engine
   │
Phase 3: Baseline Pipeline & Leakage Proof + Early Web App Scaffolding (Mocked API & Dual Dashboards)
   │
Phase 4: Advanced Model Ladder, Calibration, Cost Sweep & Standing Subgroup Fairness
   │
Phase 5: Explainability Engine (TreeSHAP & Actionable Counterfactuals)
   │
Phase 6: Recommendation Engine & Curated Knowledge Base
   │
Phase 7: Full Web Application Live Integration (Wiring Backend Models to Early Scaffolding)
   │
Phase 8: GenAI Grounded Narration Layer (Architecture D Extension)
   │
Phase 9: Experimental Verification, Ablations & Hardening
```

---

## 2. Phase-by-Phase Execution Details

### Phase 1: Environment & Project Scaffolding
- **Objective:** Establish the development environment, package manifests, and base repository skeleton.
- **Tasks:**
  - Create `requirements.txt` with verified compatible library versions (`pandas`, `scikit-learn`, `xgboost`, `lightgbm`, `shap`, `fastapi`, `uvicorn`, `pydantic`, `pytest`).
  - Create directory layout: `src/data/`, `src/models/`, `src/explainability/`, `src/recommendations/`, `src/app/`, `tests/`.
  - Set up logging, configuration manager, and base exception classes in `src/utils/`.
- **Validation Criteria:** Virtual environment installs cleanly; baseline test runner passes empty smoke test.

### Phase 2: Data Acquisition & Leakage-Safe Feature Engine
- **Objective:** Automate acquisition and checkpoint-aware transformation of Tier-A datasets.
- **Tasks:**
  - Build automated fetchers for UCI Dropout (id 697) and UCI Student Performance (id 320) using `ucimlrepo`.
  - Build downloader and relational loader for OULAD's 7 tables.
  - Implement `TemporalFeaturePipeline` that ingests raw tables and generates feature sets partitioned strictly by checkpoint cutoff week $T \in \{4, 8, 12\}$.
- **Validation Criteria:** Automated assertions confirm no features computed at Week 4 contain data dated $> \text{Week } 4$.

### Phase 3: Baseline Pipeline, Leakage Proof (Architecture A) & Early Web Scaffolding
- **Objective:** Construct an end-to-end working baseline, empirically demonstrate the classic data leakage flaw, and scaffold the web application against mock/stub schemas early to eliminate late integration surprises.
- **Tasks:**
  - Implement Logistic Regression and Random Forest baseline models.
  - Create comparative leakage benchmark on UCI Student Performance: Model A (with G1/G2) vs. Model B (without G1/G2).
  - Verify and document the drop in apparent accuracy ($\sim 7\%$), establishing empirical justification for checkpoint modeling. Note: This proves interim-grade autocorrelation ($G_1/G_2 \to G_3$); longitudinal clickstream early warning requires the OULAD pipeline.
  - **Early Web App Scaffolding:** Scaffold FastAPI backend with mock Pydantic models for `/api/cohort/summary` and `/api/student/{id}/risk`, and implement initial skeleton UI templates for Faculty and Student dashboards.
- **Validation Criteria:** Leakage demonstration script runs and outputs comparative metrics; FastAPI server runs locally serving initial mockup dashboards with stub data.

### Phase 4: Advanced Model Ladder, Calibration & Cost Optimization
- **Objective:** Train gradient boosting models, apply probability calibration, and tune decision thresholds.
- **Tasks:**
  - Implement model ladder: XGBoost, LightGBM, and Random Forest with stratified grouped cross-validation (`GroupKFold`). (Colab benchmark champion: LightGBM, PR-AUC 0.8759).
  - Apply `CalibratedClassifierCV` (isotonic regression and Platt scaling); plot reliability diagrams and compute Brier scores ($0.1089 \to 0.0980$).
  - Implement cost-sensitive threshold selection using configurable cost ratios ($C_{\text{FN}} : C_{\text{FP}}$, sweeping $2:1$ to $5:1$) on a discrete validation grid (resulting in operating threshold 0.268).
  - Integrate standing subgroup fairness evaluation (recall, FPR, Brier score by sensitive attributes). Identified finding: Gender (0.074) and Displaced (0.053) pass criterion $\le 0.15$; Scholarship status shows a 0.332 recall gap, flagged as an active fairness violation requiring remediation before production deployment.
- **Validation Criteria:** Calibrated models achieve lower Brier scores than uncalibrated variants; decision thresholds optimized on validation fold across cost sweep; standing subgroup fairness disparities logged.

### Phase 5: Explainability Engine (TreeSHAP & Actionable Counterfactuals)
- **Objective:** Provide interpretable, actionable insight into model flags.
- **Tasks:**
  - Implement `TreeSHAP` wrapper to extract global feature rankings and student-specific local attribution vectors.
  - Implement plain-language translation mapping technical feature names (e.g., `attendance_pct_delta`) to advisor-friendly labels.
  - Implement constrained counterfactual search: iteratively explore perturbations over actionable features while freezing protected demographic attributes.
- **Validation Criteria:** Counterfactuals successfully identify minimal actionable improvements without altering immutable characteristics.

### Phase 6: Recommendation Engine & Curated Knowledge Base
- **Objective:** Map model-identified weaknesses to verified learning resources.
- **Tasks:**
  - Populate `data/curated_kb.json` with 30–50 verified learning resources (NPTEL modules, syllabus notes, practice problem sets) for 1–2 pilot courses.
  - Implement content-based retrieval matching weak feature tags to resource entries.
  - Implement rule-based fallback when confidence or topic matches are ambiguous.
- **Validation Criteria:** Querying the engine with a sample student weakness returns valid, verified resource links with difficulty ratings.

### Phase 7: Web Application Live Integration (Architecture B Target)
- **Objective:** Wire trained models, calibration outputs, XAI, and recommendation services into the early scaffolded FastAPI endpoints and UI.
- **Tasks:**
  - Connect live model inference, TreeSHAP explainer, and counterfactual engine to API endpoints.
  - Wire live recommendation retrieval into student advisory dashboard views.
  - Test end-to-end user workflows: filtering cohort by risk, viewing contributing factors, and reviewing counterfactual study plans.
- **Current Runtime Status:** The current local web service is wired and functional using a fast calibrated Random Forest fallback fitted on 1,500 samples in `src/app/service.py`. Deserializing the Colab-trained LightGBM artifact from disk represents the production artifact milestone.
- **Validation Criteria:** Web application updates in real-time using live model and XAI predictions; full UI workflow test passes without mock dependencies.

### Phase 8: GenAI Grounded Narration Layer (Architecture D Extension)
- **Objective:** Add conversational, empathetic explanation narration using strict RAG constraints.
- **Tasks:**
  - Integrate Gemini API / local LLM wrapper in `src/recommendations/narration.py`.
  - Design strict zero-hallucination prompt template consuming only retrieved resource records and local SHAP explanations.
  - Implement automated faithfulness validation checks.
- **Validation Criteria:** Generated text accurately reflects provided JSON inputs without inventing external links or facts.

### Phase 9: Experimental Verification, Ablations & Hardening
- **Objective:** Execute the staged experiment sequence, compute ablation tables, and audit subgroup fairness.
- **Tasks:**
  - Execute 8-stage experiment matrix (`14_EXPERIMENT_DESIGN.md`).
  - Run core ablation studies (`15_ABLATION_STUDIES.md`): static vs. temporal, behavioral contribution, calibration impact.
  - Audit fairness metrics across gender, age bands, and disability flags.
  - Compile final experimental summary reports and figures.
- **Validation Criteria:** Complete test suite passes; experimental logs and plots generated.

# Operating Model & Repository Instructions: Academic Early-Warning Assistant

Welcome to the AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics codebase (RVCE–Boston Centre of Excellence in AI Research and Business Solutions, Team 44).

This file defines the high-level operating model, project boundaries, and engineering principles for agents working in this repository.

---

## 1. Project Mission & Identity

- **Problem:** Conventional student analytics flag academic failure reactively after semester exams or predict final grades using end-of-term features (causing severe temporal data leakage). They lack actionable explanations and offer generic, ungrounded recommendations.
- **Core System Goal:** Build a **leakage-safe, checkpoint-based early-warning assistant** that predicts academic risk at defined semester checkpoints (e.g., Week 4, Week 8, post-IA1) using only data available at or before that checkpoint, provides calibrated probabilities, explains predictions using TreeSHAP and counterfactuals, and delivers retrieval-grounded (RAG) actionable study plans.
- **Audience:** Faculty advisors/mentors (work list sorted by risk and key factors) and students (supportive, private, actionable indicators with concrete learning recommendations).

---

## 2. Mandatory Architectural Constraints

1. **Deterministic ML Core & Serving Hierarchy:**
   - Predictions MUST be produced by tabular ML models (Logistic Regression baseline, Random Forest, XGBoost, LightGBM) calibrated via isotonic regression or Platt scaling (`CalibratedClassifierCV`).
   - LLMs MUST NEVER be used as the risk predictor or risk classifier.
   - **Model Serving Hierarchy:** Distinguish strictly between:
     a) *Research / Benchmark Model:* The experimentally validated champion (LightGBM on 3,096 samples, PR-AUC 0.8759).
     b) *Current Local Runtime Model:* The calibrated Random Forest fallback instantiated in `EarlyWarningInferenceService` for local serving.
     c) *Future Production Artifact Path:* Direct deserialization of pre-trained model artifacts from disk without runtime refitting.
2. **Leakage Elimination & Scope:**
   - At prediction checkpoint $T$, NEVER use any feature timestamped or knowable after $T$ (e.g., final grades, end-of-term attendance, later exam scores).
   - The UCI Student Performance benchmark demonstrates interim-grade leakage ($G_1/G_2 \to G_3$ autocorrelation); it does NOT prove longitudinal early-warning or clickstream dynamics (which requires OULAD).
   - Data splits MUST be grouped by student (`GroupKFold` or presentation/time-based splits) to prevent cross-contamination.
3. **Actionable XAI & Guardrails:**
   - Explainability combines global/local TreeSHAP with counterfactual search.
   - Counterfactual perturbations MUST strictly target mutable, student-controllable features. NEVER perturb immutable, demographic, or protected attributes (gender, nationality, displaced status).
   - Note: Tuition payment status is currently flagged actionable in prototype code, but represents an unresolved institutional policy decision pending review.
4. **Grounded Recommendations:**
   - Recommendations MUST be retrieved from a curated educational resource knowledge base (NPTEL, course notes, curated OER).
   - Any LLM text generation layer MUST operate in a strict RAG framework and never invent nonexistent URLs, topics, or resources.
5. **Ethics, Fairness & Legal (DPDPA 2023 / 2025 Rules):**
   - Under India's DPDPA Section 9, any student under 18 is classified as a child; automated profiling or behavioural monitoring without verifiable parental consent is prohibited.
   - Subgroup fairness audits must be conducted across sensitive attributes. As demonstrated in initial benchmarks, disparities exceeding criteria (e.g. scholarship status recall gap of 0.332 vs 0.15 limit) must be flagged as fairness violations requiring remediation before production deployment.
   - System outputs MUST be framed supportively ("elevated academic risk indicators"), NEVER pejoratively ("bad student").
   - System is human-in-the-loop: it assists mentor outreach; it NEVER executes automated academic probation or punitive decisions.

---

## 3. Directory Layout Standards

```
.
├── .agents/
│   └── rules/                  # Active Antigravity rules (project-core, architecture, etc.)
├── docs/                       # Architectural context, requirements, decisions, plans
├── data/
│   ├── raw/                    # Untouched source datasets (OULAD, UCI dropout, etc.)
│   └── processed/              # Leakage-safe checkpoint-sliced datasets
├── notebooks/                  # EDA, baseline proofs, leakage demonstration
├── src/
│   ├── data/                   # ETL and temporal feature pipelines
│   ├── models/                 # Model ladder, calibration, training, evaluation
│   ├── explainability/         # TreeSHAP and constrained counterfactual search
│   ├── recommendations/        # Curated KB retrieval and RAG narration
│   └── app/                    # Web backend (FastAPI) and dashboard UI
├── tests/                      # Unit, integration, leakage, and fairness tests
└── AGENTS.md                   # This instruction file
```

---

## 4. Rule Index in `.agents/rules/`

When implementing or modifying code, consult and strictly obey the corresponding rule files:
- `project-core.md`: Core invariants, dependencies, leakage rules, and non-negotiables.
- `architecture.md`: Pipeline boundaries, component contracts, and interface definitions.
- `coding-conventions.md`: Python standards, type annotations, pipeline schemas, and error handling.
- `testing.md`: Testing requirements, leakage assertion suites, and fairness evaluation metrics.
- `security.md`: DPDPA compliance, PII minimization, credential safety, and student privacy.
- `project-domain.md`: Educational Data Mining (EDM) domain standards, metric bundles, and risk definitions.

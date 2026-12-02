# Core Project Invariants & Principles

This rule defines non-negotiable core invariants for the Academic Early-Warning Assistant codebase.

---

## 1. Non-Negotiable Invariants

- **Invariant 1 (Strict Temporal Integrity & Benchmark Scope):**
  A feature calculated at checkpoint $T$ must NEVER contain information from any event timestamped $> T$. Violating this is a catastrophic leakage defect. The current UCI benchmark demonstrates interim-grade autocorrelation ($G_1/G_2$); genuinely longitudinal clickstream early warning requires the pending OULAD pipeline.
- **Invariant 2 (Probabilistic Calibration & Threshold Optimization):**
  Raw classifier outputs must never be presented as true risk probabilities to users without explicit post-hoc calibration (isotonic regression or Platt scaling) verified via Brier score and reliability curves. Operating thresholds (e.g. 0.268) are derived via discrete grid sweeps on validation splits and must be reported as grid search results, not continuous invariants.
- **Invariant 3 (Counterfactual Actionability & Unresolved Attributes):**
  Counterfactual recommendations must ONLY modify actionable features (attendance rate, assignment submission, study hours). Changing demographic, social, or protected attributes (gender, age, nationality, displaced status) is strictly forbidden. Tuition status (`tuition`) is currently flagged actionable in prototype code, but represents an unresolved domain decision requiring institutional policy clarification.
- **Invariant 4 (Deterministic Prediction Authority & Serving Hierarchy):**
  All risk tier classifications are determined exclusively by classical ML models (LLM has zero classification authority). Maintain a strict distinction between:
  - *Research/Benchmark Model:* Evaluated champion (LightGBM, PR-AUC 0.8759 in Colab).
  - *Current Local Runtime Model:* Calibrated Random Forest fallback instantiated in `EarlyWarningInferenceService`.
  - *Future Production Artifact Path:* Deserialization of pre-trained model artifacts from disk.
- **Invariant 5 (Factually Grounded Recommendations):**
  Recommendation resources must originate from the validated curated knowledge base. Generative models must not hallucinate external URLs, textbooks, or course codes.
- **Invariant 6 (Subgroup Fairness Audit & Violation Reporting):**
  Models must undergo standing subgroup fairness audits across sensitive attributes. Disparities exceeding the 0.15 criterion (such as the observed scholarship recall disparity of 0.332) must be treated as active fairness violations requiring mitigation prior to production deployment.

---

## 2. Permitted Technology Stack

- **Core Runtime:** Python 3.10+
- **Data & Numerical:** `pandas`, `numpy`, `scipy`
- **Machine Learning:** `scikit-learn`, `xgboost`, `lightgbm`
- **Explainability:** `shap` (specifically `TreeExplainer`), custom constrained counterfactual search
- **Web API & Dashboard:** `fastapi`, `uvicorn`, `pydantic` (backend); `jinja2`/HTML5/Tailwind/Plotly or lightweight modern JS (frontend)
- **Database:** `sqlite3` / SQLAlchemy (embedded relational storage for prototype)
- **Generative AI / RAG (Optional Narration Layer):** Google Gemini API or local Ollama; simple in-memory / SQLite vector or tag retrieval (avoid heavy unneeded vector DBs).

---

## 3. Scope Boundaries & Anti-Patterns

- **DO NOT** build microservices, distributed message brokers (Kafka/RabbitMQ), or heavyweight container orchestration.
- **DO NOT** use deep neural networks as the primary tabular models (trees outperform DL on these datasets per Grinsztajn et al., 2022).
- **DO NOT** deploy ungrounded open-ended student chatbots that could give inaccurate academic advice or handle sensitive mental health crises without human referral.
- **DO NOT** create punitive or academic probation workflows. The system is strictly a supportive early-warning advisory tool.

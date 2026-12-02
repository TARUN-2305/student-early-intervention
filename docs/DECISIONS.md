# Architectural Decision Records (ADRs)

This document formalizes the architectural decisions governing the design and implementation of the AI-Based Intelligent Academic Assistant.

---

## ADR 01: Formulation as Checkpoint-Based Early Warning vs. Final-Grade Prediction

- **Status:** **Accepted**
- **Context:** The literature is dominated by models predicting final grades (e.g., G3 in Cortez & Silva 2008) using predictors available only at or near semester conclusion (G1/G2). This induces severe temporal data leakage and arrives too late for preventative intervention.
- **Alternatives Considered:**
  1. *End-of-Semester Continuous Grade Regression:* Predicting exact marks at semester end.
  2. *Single Snapshot Classification:* Predicting binary pass/fail at an unspecified mid-point.
  3. *Checkpoint-Based Longitudinal Classification:* Predicting multi-tier risk at fixed intervals ($T \in \{\text{Week 4}, \text{Week 8}, \text{Week 12}\}$) using strictly retrospective data.
- **Chosen Approach:** Alternative 3 (Checkpoint-Based Longitudinal Classification).
- **Reason:** Provides actionable lead time for faculty mentors and students while eliminating temporal data leakage.
- **Consequences:** Requires custom temporal ETL to strictly filter data by timestamp $\le T$. Apparent accuracy on paper may be lower than leaky published models, but real-world utility is vastly superior.

---

## ADR 02: Model Architecture Selection (Tree Ensembles over Deep Tabular Architectures)

- **Status:** **Accepted**
- **Context:** Tabular datasets available in EDM range from hundreds to ~32,000 records. Deep learning architectures (TabNet, FT-Transformer) are often proposed for modern novelty.
- **Alternatives Considered:**
  1. *Deep Tabular Architectures (TabNet / FT-Transformer).*
  2. *Recurrent Neural Networks (LSTM/GRU) on raw clickstreams.*
  3. *Gradient Boosted Decision Trees (XGBoost / LightGBM) & Random Forest.*
- **Chosen Approach:** Alternative 3 (Gradient Boosted Trees & Random Forest).
- **Reason:** Rigorous empirical benchmarks (Grinsztajn et al., 2022) prove that tree ensembles consistently outperform deep tabular models on medium-sized tabular data ($\le 10\text{K}$ samples). Tree ensembles also provide fast, exact TreeSHAP computation.
- **Consequences:** Dramatically reduces training time and compute footprint; avoids unnecessary GPU dependencies while achieving state-of-the-art predictive performance.

---

## ADR 03: Mandatory Probability Calibration Layer

- **Status:** **Accepted**
- **Context:** Raw classifier scores (e.g., boosting margins or uncalibrated tree probabilities) do not represent true empirical probabilities. Showing "80% risk" when only 40% of such students fail misleads faculty advisors.
- **Alternatives Considered:**
  1. *Raw Classifier Probabilities:* Using raw `predict_proba()` output directly.
  2. *Heuristic Tier Discretization:* Arbitrarily setting cutoffs (e.g., score $> 0.5 \implies \text{High Risk}$).
  3. *Post-Hoc Probability Calibration:* Applying isotonic regression or Platt scaling via `CalibratedClassifierCV` on held-out validation sets.
- **Chosen Approach:** Alternative 3 (Post-Hoc Probability Calibration).
- **Reason:** Guarantees that a predicted probability corresponds to the true empirical frequency of academic distress, evaluated via Brier score and reliability curves.
- **Consequences:** Requires a dedicated calibration split separate from training and final test evaluation.

---

## ADR 04: Actionable Counterfactual Search Constrained by Feature Mutability

- **Status:** **Accepted**
- **Context:** Feature attribution methods (SHAP) inform students *what* drove their score, but not *what minimal changes* would flip their risk tier. Unconstrained counterfactual algorithms can propose modifying protected or immutable attributes (e.g., gender, nationality, prior academic history).
- **Alternatives Considered:**
  1. *SHAP Global/Local Bar Charts Only:* Standard attribution without counterfactuals.
  2. *Unconstrained Optimization (e.g., standard DiCE / genetic search).*
  3. *Domain-Constrained Local Search:* Perturbing strictly actionable features (attendance rate, assignment completion) while hard-freezing immutable attributes.
- **Chosen Approach:** Alternative 3 (Domain-Constrained Local Search).
- **Reason:** Ensures generated advice is practical, ethical, and legally compliant with DPDPA non-discrimination expectations.
- **Consequences:** Search space must be explicitly partitioned into mutable vs. immutable feature masks.

---

## ADR 05: Recommendation Architecture (Curated KB Retrieval vs. Open-Web RAG)

- **Status:** **Accepted**
- **Context:** The system must recommend concrete learning resources to address identified weaknesses. Naive rules are static and generic; ungrounded open-web searching causes hallucinated links and unreliable educational content.
- **Alternatives Considered:**
  1. *Static Lookup Table:* Hardcoded if/else rules (e.g., "if low attendance $\to$ attend classes").
  2. *Open-Web Search RAG:* Scraping live internet/YouTube queries on demand.
  3. *Curated Educational Resource KB:* Content-based matching against a pre-verified repository of NPTEL modules, syllabus notes, and practice sets.
- **Chosen Approach:** Alternative 3 (Curated Resource KB).
- **Reason:** Pre-verified resources eliminate broken links, copyright violations, and pedagogical inaccuracies.
- **Consequences:** Requires upfront human effort to curate 30–50 high-quality learning assets for the pilot course.

---

## ADR 06: Confining LLMs Strictly to Explanation Narration (Zero-Decision Authority)

- **Status:** **Accepted**
- **Context:** Integrating Generative AI is desirable for Boston CoE demonstration, but LLMs are nondeterministic, prone to hallucinations, and lack formal calibration.
- **Alternatives Considered:**
  1. *LLM as Risk Classifier:* Prompting an LLM with student data to output risk levels.
  2. *No LLM (Deterministic Template Output Only).*
  3. *Strictly Grounded Narration Layer:* Using an LLM solely to convert deterministic model outputs and retrieved resources into empathetic natural language.
- **Chosen Approach:** Alternative 3 (Strictly Grounded Narration Layer).
- **Reason:** Retains deterministic auditability, statistical calibration, and fairness of the ML core while improving student accessibility and communication quality.
- **Consequences:** System functions completely even if LLM API is unavailable or disabled.

---

## ADR 07: Early Web Application Scaffolding vs. Late Sequential Delivery

- **Status:** **Accepted**
- **Context:** Delivering the user interface in the final phase risks severe integration bottlenecks, schema mismatches, and last-minute crunch.
- **Alternatives Considered:**
  1. *Sequential Delivery:* Building the UI only after all ML, calibration, and recommendation components are complete.
  2. *Early Scaffolding:* Implementing mock Pydantic API endpoints and skeleton UI templates in Phase 3 alongside baseline modeling, then wiring live components progressively.
- **Chosen Approach:** Alternative 2 (Early Scaffolding).
- **Reason:** Surface integration issues, API contract discrepancies, and UI layout flaws early in development while backend models mature.
- **Consequences:** Requires maintaining mock fixtures during early phases until live model inference is connected.

---

## ADR 08: Standing Subgroup Fairness Evaluation vs. Post-Hoc Audit

- **Status:** **Accepted**
- **Context:** Subgroup disparities (by gender, age band, disability status) can easily be obscured by aggregate metrics if auditing is treated as a one-time final check.
- **Alternatives Considered:**
  1. *Final Post-Hoc Audit:* Auditing fairness only once in the final hardening phase.
  2. *Standing Metric Integration:* Evaluating subgroup recall, FPR, and Brier score alongside calibration immediately from the model ladder phase onward.
- **Chosen Approach:** Alternative 2 (Standing Metric Integration).
- **Reason:** Informs model selection and thresholding decisions continuously rather than discovering unfixable disparities at project completion.
- **Consequences:** Requires protected attributes to be maintained across validation folds. Initial audit identified a scholarship disparity violation (0.332 gap vs. 0.15 threshold) requiring explicit remediation before deployment.

---

## ADR 09: Model Serving Hierarchy & Runtime Artifact Decoupling

- **Status:** **Accepted**
- **Context:** The benchmark champion (LightGBM) was trained in a dedicated Colab compute environment. Its artifact (`winning_early_warning_pipeline.joblib`) was not transferred to local storage, but metadata was recorded. Local development requires immediate serving capability without blocking on artifact transfer.
- **Alternatives Considered:**
  1. *Block Application Scaffolding:* Refuse to run local API until Colab `.joblib` is downloaded.
  2. *Fabricate Local Artifact:* Re-run light training and pretend it is the Colab champion.
  3. *Explicit 3-Tier Serving Separation:* Distinguish between:
     - Research / Benchmark Model (Colab LightGBM, PR-AUC 0.8759).
     - Local Runtime Model (Calibrated Random Forest fitted on 1,500 samples in `src/app/service.py`).
     - Future Production Artifact Path (Deserializing serialized pre-trained `.joblib`).
- **Chosen Approach:** Alternative 3 (Explicit 3-Tier Serving Separation).
- **Reason:** Preserves architectural momentum while maintaining strict scientific and engineering honesty.
- **Consequences:** Documentation and logs must clearly state that the local web dashboard runs the calibrated Random Forest fallback, not the Colab LightGBM model.

---

## ADR 10: Counterfactual Actionability of Financial & Administrative Attributes

- **Status:** **Under Review (Unresolved Domain Decision)**
- **Context:** `src/explainability/counterfactual.py` partitions features into mutable and immutable. The UCI Dropout dataset includes `Tuition fees up to date` (binary).
- **Current Prototype State:** Classified under `ACTIONABLE_KEYWORDS` (mutable).
- **Problem:** While paying tuition is technically student/family action, it reflects socioeconomic/financial liquidity rather than an academic study habit (e.g. attendance or assignment submissions). Recommending that a struggling student "pay tuition" may be insensitive and ungrounded.
- **Decision:** Documented as an active unresolved domain decision requiring institutional mentor consultation (Dr. Reddy) before finalizing the feature mutability whitelist.

---

## ADR 11: Scope & Claims of the Interim-Grade Leakage Benchmark

- **Status:** **Accepted**
- **Context:** `src/models/baseline.py` demonstrates that removing $G_1/G_2$ drops model accuracy on UCI Student Performance from $88.44\% \to 79.97\%$ (RF).
- **Scope Delimitation:**
  - *Demonstrated:* High autocorrelation between interim assessment grades and final grades ($G_3$); naive models relying on interim grades exhibit severe performance degradation when restricted to pre-course data.
  - *Not Demonstrated:* Longitudinal progression over semester weeks, behavioral engagement, or clickstream early-warning dynamics.
- **Consequence:** Claims regarding longitudinal early-warning capability are reserved strictly for the OULAD multi-checkpoint dataset.

# Requirements & Gap Analysis

This document provides a rigorous gap analysis separating what exists in the repository, what partially exists, and what must be engineered to deliver the full early-warning assistant.

---

## 1. Classification Categories

- **EXISTS:** Documented, validated, and directly usable without further exploratory research.
- **PARTIALLY EXISTS:** Framework, design, or schema exists, but implementation code or artifact is pending.
- **MISSING:** Essential component required for system execution that has not yet been built.
- **UNCLEAR:** Ambiguity requiring mentor clarification or empirical resolution.
- **CONFLICTING:** Discrepancies between theoretical literature and real-world system constraints.

---

## 2. Requirements Matrix

| Requirement / Component | Classification | Description & Current State | Dependency | Implementation Plan / Action |
|---|---|---|---|---|
| **Research Knowledge Base** | **EXISTS** | 26 research documents (`00_` through `25_`) covering literature, models, leakage, ethics, and architectures. | None | Retain as reference library. |
| **Dataset Acquisition Scripts** | **PARTIALLY EXISTS** | Automated download for UCI Dropout and UCI Student Performance in `src/data/download_datasets.py`. OULAD ETL pending. | Internet access | Ingest OULAD relational tables in next phase. |
| **Temporal Feature Slicing Engine** | **EXISTS** | Checkpoint-aware feature builder enforcing $t \le T$ cutoff in `src/data/temporal_pipeline.py`. | Raw dataset download | Expand to OULAD weekly clickstream intervals. |
| **Leakage Proof & Baseline Demo** | **EXISTS** | Empirical benchmark demonstrating interim-grade autocorrelation in `src/models/baseline.py` and `tests/leakage/test_leakage.py` (5/5 passing). | Raw UCI dataset | Note: Proves interim mark autocorrelation; longitudinal clickstream proof requires OULAD. |
| **Tabular ML Model Ladder** | **EXISTS (BENCHMARK)** | Model ladder trained in Colab (LightGBM champion, PR-AUC 0.8759). Pipeline metadata saved in `models/pipeline_metadata.json`. | Processed feature matrix | Physical `.joblib` artifact transfer pending. |
| **Probability Calibration Layer** | **EXISTS** | Post-hoc isotonic regression implemented in `src/models/calibration.py` (Brier score improved $0.1089 \to 0.0980$). | Trained models | Retain active calibration wrapper. |
| **Cost-Sensitive Threshold Optimizer** | **EXISTS** | Threshold sweep implemented in `src/models/thresholds.py`. Empirical grid-search optimum at 0.268. | Calibrated model validation outputs | Retain sweep engine; report as discrete grid result. |
| **Explainability Core (SHAP)** | **EXISTS** | TreeSHAP explainer implemented in `src/explainability/shap_engine.py`. | Trained tree models | Add automated unit tests in testing phase. |
| **Actionable Counterfactual Engine** | **EXISTS** | Constrained local search in `src/explainability/counterfactual.py` protecting demographic attributes. | Calibrated model + feature schema | Resolve domain decision on `tuition` mutability. |
| **Curated Resource Knowledge Base** | **EXISTS** | 30 verified learning resources (NPTEL, Khan Academy, MIT OCW) curated in `data/curated_kb.json`. | Syllabus / NPTEL topic mapping | Expand per pilot course requirements. |
| **Recommendation Engine** | **EXISTS** | Content-based tag-matching engine in `src/recommendations/recommender.py`. | Curated KB + XAI output | Add automated unit tests. |
| **Web Application & Dashboards** | **EXISTS (LOCAL RUNTIME)** | FastAPI app with dual dashboards in `src/app/`. Running locally using calibrated Random Forest fallback. | End-to-end pipeline components | Connect serialized LightGBM artifact when transferred. |
| **Subgroup Fairness Audit** | **EXISTS (EVALUATED)** | Audit engine in `src/models/fairness.py`. Finding: Gender (0.074) & Displaced (0.053) pass; Scholarship (0.332) violates 0.15 threshold. | Validation predictions + demographics | Implement fairness mitigation before production. |
| **Model Artifact Serialization** | **MISSING** | Production `.joblib` model file for Colab LightGBM is missing locally. | Colab download / transfer | Transfer artifact in dedicated pipeline task. |
| **Comprehensive Test Coverage** | **PARTIALLY EXISTS** | Temporal leakage tests passing (5/5). Test suites for XAI, recommendations, and API integration are missing. | Pytest suite | Implement missing test suites in testing phase. |
| **OULAD Longitudinal Pipeline** | **MISSING** | Multi-checkpoint weekly clickstream pipeline not yet implemented. | Raw OULAD download | Scheduled as next major implementation phase. |
| **Grounded LLM Narration Layer** | **MISSING** | Strict RAG prompt template translating structured outputs to plain text. | Gemini API key / Ollama | Optional architecture extension. |
| **Institutional RVCE Dataset** | **UNCLEAR** | Availability of real, anonymized department data extract. | Mentor / Institutional approval | Plan as non-blocking stretch goal. |
| **Static vs. Temporal Feature Power** | **CONFLICTING** | Static features vs. weekly clickstream power at early checkpoints. | Checkpoint pipeline on OULAD | Execute explicit ablation study on OULAD. |

---

## 3. Critical Gaps & Risk Analysis

1. **Temporal ETL Complexity on OULAD:**
   - *Gap:* OULAD contains 7 relational tables with 10M+ clickstream rows. Slicing daily interactions by arbitrary checkpoint weeks requires memory-efficient rolling aggregation.
   - *Risk:* Pipeline performance bottlenecks during feature engineering.
   - *Mitigation:* Implement pre-aggregated weekly click summaries cached in Parquet format.
2. **Actionable Counterfactual Convergence:**
   - *Gap:* Standard counterfactual optimization packages (e.g., DiCE) are complex and can propose unrealistic changes.
   - *Risk:* Proposing non-actionable or extreme perturbations (e.g., demanding 150% attendance).
   - *Mitigation:* Implement a domain-specific, bounded grid/beam search strictly restricted to realistic ranges (e.g., $\Delta \text{attendance} \le +20\%$).
3. **LLM Hallucination Risk:**
   - *Gap:* Generative models can invent fake learning resources if prompted freely.
   - *Mitigation:* The prompt must only synthesize descriptions of retrieved JSON resource records; open generation is strictly prohibited.

# Current Technical State Baseline

**Snapshot Date:** October 7, 2026  
**Document Status:** Authoritative Repository Baseline (Post-Audit Reconciliation)  
**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  

---

## 1. Verified Architecture

The implemented system adheres strictly to the six core architectural invariants established in [AGENTS.md](file:///c:/Users/tarun/Downloads/files/AGENTS.md) and `.agents/rules/`:

1. **Deterministic ML Authority:** Tabular classification models exclusively dictate academic risk tiers. No LLM has decision-making or risk-scoring authority.
2. **Strict Temporal Integrity:** Feature representation at prediction checkpoint $T$ strictly masks all post-$T$ events ($t > T$).
3. **Probability Calibration:** Risk probabilities undergo Isotonic Regression calibration before consumption by explainability, thresholding, or UI layers.
4. **Constrained Counterfactual Search:** Local search perturbs only student-actionable, academic features while hard-locking immutable protected demographic attributes.
5. **Grounded Educational Retrieval:** Curated knowledge base retrieval matches identified weaknesses to verified external educational assets (NPTEL, Khan Academy, MIT OCW) with zero generative hallucination.
6. **Child Privacy & Supportive Framing (DPDPA 2023 Section 9):** No individual profiling under 18 without verifiable parental consent; all outputs are framed as supportive early indicators for human mentors.

```
Raw Checkpoint Data (UCI Dropout / UCI Student Performance)
             │
             ▼
[src.data.temporal_pipeline]  ───────── Checkpoint slicing (Semester 1 / Enrollment)
             │
             ▼
[src.models.calibration]      ───────── Isotonic probability calibration
             │
             ▼
[src.explainability]          ───────── Local TreeSHAP attribution + Actionable Counterfactuals
             │
             ▼
[src.recommendations]        ───────── Content-based matching to data/curated_kb.json
             │
             ▼
[src.app (FastAPI)]          ───────── Dual views: Faculty Cohort View & Student Advisory View
```

---

## 2. Verified Datasets

The repository contains raw, validated data files under `data/raw/`:

| Dataset | File Location | Shape | Checkpoints Implemented | Status |
| :--- | :--- | :--- | :--- | :--- |
| **UCI Student Dropout** | `data/raw/uci_dropout/student_dropout.csv` | 4,424 rows × 37 columns | `semester_1` (30 features), `enrollment` (22 features) | Ingested & Verified |
| **UCI Student Performance (Math)** | `data/raw/uci_student_performance/student_mat.csv` | 395 rows × 33 columns | Leakage proof slice (G1/G2 included vs. excluded) | Ingested & Verified |
| **UCI Student Performance (Por)** | `data/raw/uci_student_performance/student_por.csv` | 649 rows × 33 columns | Leakage proof slice (G1/G2 included vs. excluded) | Ingested & Verified |
| **OULAD (Open University)** | `data/raw/oulad/*.csv` (7 tables) | 7 tables; 10,655,280 VLE rows; 32,593 enrollments | `week_4` (27,538 rows), `week_8` (26,522 rows), `week_12` (25,724 rows) in Parquet & CSV | Ingested, Processed & Verified |

---

## 3. Verified Model Experiments & Benchmark Results

### 3.1 Research / Benchmark Model Ladder (Colab Experiment)
Evaluated across Stratified 5-Fold Cross-Validation on UCI Dropout ($N = 3,096$ train, $N = 1,328$ test; binary target: Dropout vs. Graduate/Enrolled):

| Model Architecture | Test PR-AUC | Test Accuracy | Test Recall (@ 0.268) | Test Precision (@ 0.268) | Calibrated Brier Score | Raw Brier Score | Brier Improvement |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **LightGBM (Champion)** | **0.8759** | **0.8298** | **0.8451** | **0.6923** | **0.0980** | **0.1089** | **+0.0109** |
| **Random Forest** | 0.8672 | 0.8291 | 0.8498 | 0.6897 | 0.1028 | 0.1102 | +0.0074 |
| **XGBoost** | 0.8624 | 0.8261 | 0.8427 | 0.6865 | 0.1042 | 0.1121 | +0.0079 |
| **Logistic Regression** | 0.8491 | 0.8208 | 0.8404 | 0.6784 | 0.1049 | 0.1173 | +0.0124 |

*Note:* Brier score improvement indicates a numerical drop in squared calibration error (lower is better).

### 3.2 Interim-Grade Leakage Proof (UCI Student Performance)
Evaluated via Stratified 5-Fold Cross-Validation using `src/models/baseline.py`:
- **Model A (Leaky, with G1 & G2):** Accuracy = 88.44%, PR-AUC = 0.9026
- **Model B (Leakage-Free, enrollment features only):** Accuracy = 79.97%, PR-AUC = 0.7241
- **Empirical Drop:** Accuracy drops by 8.47%, PR-AUC drops by 17.85%.
- **Scope Delimitation:** Proves high autocorrelation between interim grades and final performance; demonstrates why publishing models trained on $G_1/G_2$ inflates performance without giving early intervention lead time. Does *not* prove longitudinal behavioral clickstream early warning.

### 3.3 Operating Decision Threshold Selection
- **Method:** Cost-sensitive sweep minimizing Expected Cost $= C_{\text{FN}} \cdot \text{FN} + C_{\text{FP}} \cdot \text{FP}$ across cost ratios $r \in [2.0, 5.0]$ on a 100-point discrete grid: `np.linspace(0.05, 0.95, 100)`.
- **Selected Optimum:** $\theta^* = 0.268$ (grid index 24).
- **Classification:** Discrete grid-search optimum on the validation set, not a continuous mathematical invariant.

---

## 4. Model Serving Distinction

To ensure strict engineering clarity, the repository enforces a three-tier distinction:

| Tier | Designation | Implementation Reality |
| :--- | :--- | :--- |
| **Tier 1: Research Champion** | Benchmark Model | LightGBM pipeline evaluated in Colab ($PR\text{-}AUC = 0.8759$). Metadata saved in `models/pipeline_metadata.json`. Serialized `.joblib` binary file was not downloaded locally. |
| **Tier 2: Current Local Runtime** | Local Serving Fallback | Calibrated `RandomForestClassifier(n_estimators=30, max_depth=6)` instantiated in `src/app/service.py`, fitted on 1,500 samples of UCI Dropout at server startup. Powers current local FastAPI dashboards. |
| **Tier 3: Future Production Path** | Deserialized Artifact Loading | Target architecture where `winning_early_warning_pipeline.joblib` is loaded directly by `service.py` without runtime model fitting. |

---

## 5. Standing Subgroup Fairness Audit Findings

Evaluated on held-out test fold ($N = 1,328$) under decision threshold $\theta = 0.268$ against the maximum recall disparity limit of $\le 0.15$:

| Sensitive Attribute | Groups Evaluated | Group Recalls | Max Recall Disparity | Status | Fairness Flag |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gender** | Female ($N=862$), Male ($N=466$) | 0.812 vs. 0.886 | 0.074 | **Pass** ($\le 0.15$) | `False` |
| **Displaced Status** | Non-displaced ($N=604$), Displaced ($N=724$) | 0.827 vs. 0.880 | 0.053 | **Pass** ($\le 0.15$) | `False` |
| **Scholarship Holder** | Non-scholarship ($N=1009$), Scholarship ($N=319$) | 0.915 vs. 0.583 | **0.332** | **VIOLATION** ($> 0.15$) | `True` |

### Scholarship Violation Context:
- **Disparity:** 0.332 recall gap. The model identifies 91.5% of at-risk students without scholarships, but only 58.3% of at-risk scholarship recipients.
- **Root Cause Area:** Severe base-rate imbalance (dropout rate is $\approx 10.3\%$ among scholarship holders vs. $\approx 37.5\%$ among non-holders; positive support $N_{\text{pos}} = 33$ vs. $378$).
- **Deployment Implication:** Requires algorithmic fairness mitigation (e.g., group-calibrated thresholds or class-reweighted training) before high-stakes deployment.

---

## 6. Automated Test Coverage Status

- **Configured Test Runner:** `pytest.ini` configured with `pythonpath = .` and `testpaths = tests`.
- **Verification Invocations:** Both `pytest` and `python -m pytest` execute successfully (11/11 passing in 0.88s).
- **Implemented Test Suites:**
  - `tests/data/test_oulad_pipeline.py` (6 tests): All 7 tables present, temporal assessment cutoff, active cohort unregistration filtering, checkpoint key uniqueness, cross-checkpoint cumulative monotonicity, and synthetic mutation detection. All 6 pass.
  - `tests/leakage/test_leakage.py` (5 tests): UCI Student Performance leakage exclusion, leaky inclusion, UCI Dropout semester 1 boundary, enrollment boundary, and dynamic data mutation detection. All 5 pass.
- **Pending Test Suites:**
  - `tests/unit/test_explainability.py` (TreeSHAP output schema and counterfactual bounds): Not yet written.
  - `tests/unit/test_recommendations.py` (KB query matching and fallbacks): Not yet written.
  - `tests/unit/test_fairness.py` (Subgroup disparity metrics and threshold flags): Not yet written.
  - `tests/integration/test_api.py` (FastAPI route status codes and payload schemas): Not yet written.

---

## 7. Outstanding Artifacts & Unresolved Decisions

### Outstanding Artifacts
1. **Serialized LightGBM Binary (`winning_early_warning_pipeline.joblib`):** Needs to be exported from Colab or re-generated in a dedicated training pass to replace the local runtime Random Forest fallback.
2. **Generated OULAD Datasets:** Saved locally in `data/processed/oulad/` as `oulad_checkpoint_week_4.parquet`, `oulad_checkpoint_week_8.parquet`, and `oulad_checkpoint_week_12.parquet` (and corresponding CSVs).

### Unresolved Domain Decisions
1. **Tuition Mutability Classification:**
   - Feature `Tuition fees up to date` in UCI Dropout is currently included in `ACTIONABLE_KEYWORDS` in `src/explainability/counterfactual.py`.
   - Domain issue: Tuition payment reflects financial liquidity rather than an academic study habit. Recommending students "clear tuition" may be insensitive.
   - Status: Pending institutional advisor review (Dr. Reddy) before modifying feature categorization.

---

## 8. Next Intended Implementation Phase

- **Next Phase:** OULAD Longitudinal Model Ladder & Ablation Experiment Sequence (Stages 1–4).
- **Tasks Awaiting Authorization:**
  1. Evaluate model ladder (Logistic Regression, Random Forest, XGBoost, LightGBM) across Checkpoints Week 4, Week 8, and Week 12.
  2. Measure performance evolution (PR-AUC, Recall @ 0.268, Brier score) as behavioral signals accumulate.
  3. Execute core research ablations: static-only vs. temporal features, behavioral clickstream contribution (testing Amrieh et al. 2016 vs. Dec 2025 arXiv static dominance finding).


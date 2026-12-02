# Project Risk Register & Mitigation Strategy

This document identifies, analyzes, and ranks the technical, architectural, legal, and operational risks associated with building the academic early-warning assistant.

---

## 1. Risk Matrix Overview

| Risk ID | Category | Risk Description | Severity | Likelihood | Mitigation Strategy |
|---|---|---|---|---|---|
| **R-01** | **Methodological** | **Temporal Data Leakage:** Inadvertently including post-checkpoint features or near-target grades during feature engineering. | **Critical** | Medium | Automated unit tests asserting feature invariance when future records are omitted; strict cutoff pipelines (`t <= T`). |
| **R-02** | **Legal / Ethics** | **DPDPA Section 9 Non-Compliance:** Unconsented automated profiling or behavioral monitoring of minor undergraduate students (< 18 years). | **High** | Medium | De-identification/pseudonymization of all records; age gating in pilot data; non-punitive, purely advisory human-in-the-loop framing. |
| **R-03** | **Engineering** | **OULAD Clickstream Processing Bottleneck:** 10M+ raw clickstream rows causing out-of-memory errors. | **High** | Low (Resolved) | Vectorized chunk streaming (1M chunks) + immediate temporal filtering + Snappy Parquet caching; 10.65M rows processed in ~7s. |
| **R-04** | **Data / Domain** | **Institutional RVCE Data Delay:** Pending administrative approvals preventing timely delivery of live institutional extracts. | **High** | High | Design pipeline to be 100% functional on CC BY 4.0 public benchmark datasets (OULAD + UCI); treat RVCE data as non-blocking extension. |
| **R-05** | **AI / Product** | **Generative Hallucination:** LLM inventing nonexistent URLs, textbook titles, or academic policies when generating study plans. | **High** | Low | Constrain LLM strictly to RAG summarization of retrieved JSON records; ban open-ended generation; low temperature ($\le 0.2$). |
| **R-06** | **Scientific** | **Static Feature Dominance:** Weekly temporal features failing to outperform static demographic baseline at early checkpoints. | **Medium** | Medium | Treat as an empirical research finding (aligns with Dec 2025 arXiv study); document as a legitimate ablation result rather than failure. |
| **R-07** | **Algorithm** | **Counterfactual Non-Convergence:** Local search failing to find valid perturbations or recommending extreme, unrealistic effort spikes. | **Medium** | Low | Impose hard clipping bounds on feature adjustments ($\Delta \text{attendance} \le +20\%$); provide rule-based fallback advice. |
| **R-08** | **UX / Adoption** | **Faculty Alert Fatigue:** Excessive false alarms causing mentors to ignore high-risk flags. | **High** | Medium | Optimize decision thresholds using a 3:1 cost ratio on validation folds; enforce a strict precision floor ($\ge 0.70$) for High Risk flags. |
| **R-09** | **Fairness / Ethics** | **Subgroup Fairness Violation (Scholarship Status):** 0.332 recall disparity between scholarship holders (0.583) and non-holders (0.915) exceeding the 0.15 threshold. | **High** | High | Investigate base-rate disparity ($\approx 10\%$ vs $\approx 37\%$); implement group-specific thresholding or sample reweighting before production. |
| **R-10** | **Engineering / Ops** | **Serving Artifact Decoupling:** Winning Colab LightGBM model not stored locally; local service running on Random Forest fallback. | **Medium** | High | Explicitly document serving hierarchy; establish automated pipeline artifact transfer to local `models/` directory. |
| **R-11** | **Methodology** | **Longitudinal Cohort Attrition:** Active cohort shrinks across checkpoints (27,538 $\to$ 26,522 $\to$ 25,724) as students drop out, risking population-shift confounding. | **Medium** | Medium | Report checkpoint performance both on the active cohort at checkpoint $T$ and on the persistent common cohort ($N=25,724$). |

---

## 2. In-Depth Risk Analysis & Contingency Plans

### R-01: Temporal Data Leakage (Methodological Failure)
- **Impact:** Compromises the scientific validity of the entire project. High reported accuracy (95%+) will be dismissed by rigorous evaluators as autocorrelation artifacts.
- **Action Plan:** Establish a dedicated test suite (`tests/leakage/test_leakage.py`). Every feature extraction function must be run against dual test fixtures: one truncated at Week 4, and one truncated at Week 16. Assert byte-for-byte identity of the resulting Week 4 feature vector. Note: UCI Student Performance proves interim grade autocorrelation ($G_1/G_2$); longitudinal early-warning assertions will be tested on OULAD.

### R-02: DPDPA 2023 Child Data Restrictions (Legal Invalidation)
- **Impact:** Processing personal data of minors under 18 without verifiable parental consent violates Section 9 of the DPDPA 2023, exposing institutional pilots to regulatory liability.
- **Action Plan:** Never ingest student names, dates of birth, or contact information. In any institutional extract, query only student age in years; if age $< 18$, omit the student record from automated profiling or ensure documented parental consent is obtained through college administration.

### R-03: OULAD ETL Scalability (Engineering Block)
- **Impact:** Training loops or web servers crashing due to memory exhaustion when joining the `studentVle` interaction table.
- **Action Plan:** Do not join raw `studentVle` rows during model training or inference. Execute an offline ETL script that computes weekly rollups: `weekly_clicks = sum(clicks)` per student, module, and week. Persist aggregated rollups to compressed Parquet.

### R-04: Institutional Data Delay (Dependency Block)
- **Impact:** Team becomes paralyzed waiting for administrative sign-offs for departmental marks sheets.
- **Action Plan:** Decouple all engineering from institutional data. The system is fully developed, validated, and demonstrated on OULAD and UCI datasets. If RVCE data arrives, it is loaded into the existing schema seamlessly as a domain-transfer demonstration.

### R-09: Subgroup Fairness Disparity on Scholarship Status
- **Observed Disparity:** Maximum recall disparity of 0.332 (0.915 for non-scholarship vs. 0.583 for scholarship recipients).
- **Criterion & Status:** Exceeds the 0.15 threshold. Flagged as an active fairness violation (`fairness_flag = True`).
- **Likely Investigation Areas:** Base-rate discrepancy ($\approx 10.3\%$ dropout among scholarship holders vs $\approx 37.5\%$ among non-holders). Denominator for positive class in scholarship group is small ($N_{\text{pos}} = 33$ out of $N = 319$ in test fold). Lower predictive sensitivity on the rare positive class.
- **Mitigation Candidates:** Group-specific classification thresholding, sample re-weighting / class-balanced loss functions, separate subgroup calibration.
- **Deployment Implication:** Prohibits uncalibrated/unmitigated production deployment of scholarship-sensitive risk scoring without human mentor review.

---

## 3. High-Risk Uncertainty Watchlist

1. *Does RVCE LMS capture daily clickstream activity or only attendance percentages?*
   - *Impact on Architecture:* If only attendance is captured, complex sequence models are irrelevant; classical gradient boosting on tabular marks/attendance is confirmed as the definitive architecture.
2. *Will mentors prefer individual student notifications or batch reports?*
   - *Impact on UI:* Faculty dashboard must default to a sortable tabular view with batch export capability.
3. *Should Tuition Payment status be deemed mutable in counterfactual generation?*
   - *Impact on Policy:* If institutional advisors deem fee payment a financial constraint rather than student study behavior, `tuition` must be moved to `IMMUTABLE_KEYWORDS`.

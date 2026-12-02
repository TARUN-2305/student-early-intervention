# 01. Project History and Overview

**Document Classification:** Claude Review Handoff Package (File 1 of 5)  
**Date:** October 15, 2026  
**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Institutional Mentors:** Dr. Reddy, Faculty Advisors, RVCE  
**Repository State:** Offline Research Complete (144 Experiments Verified); Application in Prototype Scaffolding  

---

## 1. Original Problem Statement

In conventional higher-education analytics, student failure or dropout is identified **reactively** after final semester examinations conclude, or predicted using machine learning models that incorporate interim assessment marks (e.g., period grades $G_1, G_2$ in secondary schooling or mid-term test scores in collegiate courses).

The original project identified two fundamental flaws in this paradigm:
1. **Lateness of Intervention:** End-of-semester predictive models arrive too late for mentors, advisors, or students to undertake preventative academic intervention.
2. **Temporal Data Leakage:** Literature models that report high predictive accuracy (PR-AUC $> 0.90$) typically suffer from severe temporal leakage by including interim assessment scores that are mathematically autocorrelated with final course achievement. When models are restricted to information genuinely available before or during early instruction, predictive performance degrades sharply.

**Primary Mission Statement:** Build a leakage-safe, checkpoint-based early-warning assistant that predicts student academic risk at fixed semester milestones (Week 4, Week 8, Week 12) using strictly retrospective data, provides calibrated risk probabilities, explains risk drivers via TreeSHAP and actionable counterfactuals, and connects students to curated educational resources.

---

## 2. Intended Stakeholders: The Dual-Stakeholder Mismatch

From its inception, the project defined two target audiences (`docs/PROJECT_CONTEXT.md`):
1. **Faculty Advisors / Mentors:** Required a triage dashboard to identify struggling students from large cohorts, rank them by calibrated risk probability, understand primary failure drivers, and prioritize proactive outreach.
2. **Students:** Envisioned to receive private, supportive academic risk indicators, understand what controllable behaviors drove their score, and access recommended study materials.

**Structural Reality Identified:** Despite nominal dual-stakeholder framing, the underlying predictive formulation, data requirements, and risk labels were structurally designed around **institutional oversight and triage**, not self-directed student agency.

---

## 3. Pre-OULAD Work: The UCI Experiments

### 3.1 The UCI Student Performance Benchmark & Interim-Grade Leakage Proof
To empirically demonstrate temporal leakage, the team initially ingested the UCI Student Performance datasets (`data/raw/uci_student_performance/student_mat.csv`, $N=395$; `student_por.csv`, $N=649$) representing secondary education math and Portuguese language courses (Cortez & Silva, 2008).

Using `src/models/baseline.py`, the team evaluated two modeling configurations under Stratified 5-Fold Cross-Validation:
- **Model A (Leaky Benchmark):** Features included interim grades $G_1$ (Period 1) and $G_2$ (Period 2) alongside student demographics to predict final grade $G_3$.
  - Accuracy: $88.44\%$
  - PR-AUC: $0.9026$
- **Model B (Leakage-Free Early Warning):** Features strictly excluded $G_1$ and $G_2$, using only pre-course background attributes (parental education, travel time, study time, prior failures, school support).
  - Accuracy: $79.97\%$ ($-8.47\%$ drop)
  - PR-AUC: $0.7241$ ($-17.85\%$ drop)

**Key Discovery & Boundary (ADR 11):** This confirmed that reported academic predictive performance is heavily inflated by interim-grade leakage. However, UCI Student Performance was a static cross-sectional dataset ($N=1,044$) without timestamps, semester progression, LMS interactions, or clickstream logs. It could prove interim leakage, but could not model longitudinal early warning.

### 3.2 The UCI Student Dropout Benchmark
The team then analyzed the UCI Student Dropout dataset (`data/raw/uci_dropout/student_dropout.csv`, 4,424 rows $\times$ 37 columns) from a Portuguese polytechnic institute.
- A model ladder (`src/models/train.py`) evaluated Logistic Regression, Random Forest, XGBoost, and LightGBM across Stratified 5-Fold CV ($N=3,096$ train, $N=1,328$ test).
- **LightGBM Champion:** PR-AUC $0.8759$, Accuracy $82.98\%$, Calibrated Brier Score $0.0980$.
- **Standing Subgroup Fairness Audit (ADR 08):** At optimal decision threshold $\theta^* = 0.268$, gender ($0.074$) and displaced status ($0.053$) passed fairness criteria ($\le 0.15$), but **scholarship status exhibited a 0.332 recall disparity violation** (0.915 recall for non-scholarship vs 0.583 for scholarship recipients), caused by severe base-rate class imbalance.

---

## 4. The Architectural Pivot to OULAD

While UCI Dropout provided higher-education data, its features were coarse institutional summaries (e.g., "Curricular units 1st sem (approved)", "Admission grade"). It lacked timestamped event sequences, granular behavioral signals, or longitudinal checkpoints.

To evaluate genuine early warning as a semester unfolds, the project executed an architectural pivot to the **Open University Learning Analytics Dataset (OULAD)** (Kuzilek et al., 2017; Scientific Data, Nature):
- **Scale:** 32,593 student enrollments across 7 undergraduate modules and 4 presentations (`2013B`, `2013J`, `2014B`, `2014J`).
- **Clickstream Logs:** 10,655,280 daily VLE interaction rows across 6,364 activities (`studentVle.csv`, 453.8 MB).
- **Relational Tables:** 7 tables (`courses.csv`, `studentInfo.csv`, `studentRegistration.csv`, `assessments.csv`, `studentAssessment.csv`, `vle.csv`, `studentVle.csv`).

### What Was Engineered Around OULAD:
1. **Big-Data Streaming ETL Pipeline (`src/data/oulad_pipeline.py`):** Chunked processing of 10.65M clicks in 1,000,000-row windows, enforcing temporal cutoffs at Day 28 (Week 4), Day 56 (Week 8), and Day 84 (Week 12).
2. **Leakage-Safe Filtering:** Pre-course withdrawals (`date_unregistration <= 0`) and events after checkpoint $T$ were strictly excluded.
3. **Dual Parquet & CSV Caching:** Stored in `data/processed/oulad/` for Week 4 ($N=27,538$), Week 8 ($N=26,522$), and Week 12 ($N=25,724$).
4. **4 Feature Modality Subsets:** Exp A (Static Demographics, 10 feats), Exp B (+Assessment, 18 feats), Exp C (+VLE Clickstream, 27 feats), Exp D (Full Multimodal, 35 feats).
5. **Pre-Flight Test Suite:** 11 assertions in `tests/models/test_oulad_preflight.py` and 6 pipeline assertions in `tests/data/test_oulad_pipeline.py` verifying zero post-checkpoint leakage, student grouping, and cumulative monotonicity.

---

## 5. Evolution into the Three-Phase Research Experiment

To address methodological validity, the OULAD research was structured into three distinct phases across 144 fully audited experiments:
- **Phase A: Dynamic Active Cohort Group CV (48 Experiments):** Modeled operational advising on active populations ($N_4=27,538 \to N_8=26,522 \to N_{12}=25,724$). Multimodal PR-AUC rose $0.748 \to 0.798 \to 0.823$, but static demographics decayed $0.580 \to 0.542$.
- **Phase B: Persistent Cohort Sensitivity Analysis (48 Experiments):** Conditioned strictly on the fixed cohort of $N=25,724$ students active at Week 12. Static demographics remained perfectly flat across 12 weeks ($\Delta = 0.0000$, PR-AUC $0.5428$), while multimodal PR-AUC surged $+0.1114$ points ($0.714 \to 0.825$). This formally disproved the survivor bias hypothesis.
- **Phase C: Chronological Presentation Holdout (48 Experiments):** Trained strictly on Academic Year 2013 ($N=11,809$) and evaluated on unseen 2014 ($N=15,729$). Random Forest achieved the lowest domain degradation ($-0.0326$, W12 PR-AUC $0.7879$) and passed 100% of Phase C fairness audits. Evaluating strictly on $14,264$ novel 2014 learners yielded PR-AUC $0.7782$.

---

## 6. Current State of the Application

While the offline research on OULAD was exhaustive and successful, **the application itself was never migrated to OULAD**.

The current application reality is:
- **FastAPI Backend:** Exists in `src/app/main.py`.
- **Runtime Inference Model:** At server startup, `src/app/service.py` fits a temporary fallback `RandomForestClassifier(n_estimators=30, max_depth=6)` on the first 1,500 rows of the Portuguese `student_dropout.csv` dataset (ADR 09).
- **Precomputed Profiles:** The service iterates over 20 arbitrary rows from `student_dropout.csv`, synthesizes fake IDs (`STD-1000` to `STD-1019`), labels them as "AIML Department", and caches them in memory.
- **Mock Fallback:** If `service.py` fails, `main.py` falls back to 3 hardcoded mock student records (`STD-4401`, `STD-4402`, `STD-4403`).
- **Zero OULAD Integration:** Not a single OULAD feature, model, or parquet file is consumed by the serving application.
- **No Dynamic Prediction:** There is no endpoint or user interface enabling a user or student to input their own data and receive a real-time risk score.

---

## 7. Chronological Milestone Summary

| Stage | Date / Timestamp | Milestone Description | Evidence / Code Reference | Status |
|---|---|---|---|---|
| **STG-01** | Oct 6, 2026 (Inception) | Core mission, invariants, and ethical rules established | `AGENTS.md`, `docs/PROJECT_CONTEXT.md` | VERIFIED |
| **STG-02** | Oct 6, 2026 ~22:45 | UCI Student Performance interim-grade leakage proof | `src/models/baseline.py`, ADR 11 | VERIFIED |
| **STG-03** | Oct 6, 2026 ~23:15 | UCI Dropout model ladder & standing fairness audit | `src/models/train.py`, ADR 08 | VERIFIED |
| **STG-04** | Oct 6, 2026 ~23:45 | FastAPI app scaffolding & 3-tier serving separation | `src/app/service.py`, ADR 07, ADR 09 | VERIFIED |
| **STG-05** | Oct 7, 2026 ~00:15 | TreeSHAP explainer & counterfactual search | `src/explainability/`, ADR 04, ADR 10 | VERIFIED |
| **STG-06** | Oct 7, 2026 ~00:30 | Grounded recommender & DPDPA governance | `src/recommendations/`, `data/curated_kb.json` | VERIFIED |
| **STG-07** | Oct 7, 2026 ~00:45 | Architectural pivot to OULAD scale | `docs/OULAD_PIPELINE_DESIGN.md` | VERIFIED |
| **STG-08** | Oct 7, 2026 ~01:00 | Streaming chunked ETL for 10.65M clicks | `src/data/oulad_pipeline.py`, 6 tests | VERIFIED |
| **STG-09** | Oct 7, 2026 ~01:30 | Frozen 48-cell experiment matrix & pre-flight tests | `docs/EXPERIMENT_PROTOCOL.md`, 11 tests | VERIFIED |
| **STG-10** | Oct 7, 2026 ~01:45 | Colab packaging & configuration drift reconciliation | `colab/oulad_experiments/run_job.py` | VERIFIED |
| **STG-11** | Oct 7, 2026 ~02:00 | Runtime fixes: categorical missing & brier scope | Patched `src/models/oulad_experiments.py` | VERIFIED |
| **STG-12** | Oct 7, 2026 ~02:30 | Phase A Primary Group CV executed (48 exps) | `artifacts/experiments/phase_a_master_results.csv` | VERIFIED |
| **STG-13** | Oct 7, 2026 ~09:50 | Phase B Persistent Cohort executed (48 exps) | `artifacts/experiments/phase_b_master_results.csv` | VERIFIED |
| **STG-14** | Oct 7, 2026 ~10:00 | Phase A vs Phase B sensitivity reconciliation | `artifacts/experiments/PHASE_A_B_SENSITIVITY_REPORT.md` | VERIFIED |
| **STG-15** | Oct 7, 2026 ~10:45 | Phase C Temporal Holdout executed (48 exps) | `artifacts/experiments/phase_c_master_results.csv` | VERIFIED |
| **STG-16** | Oct 7, 2026 ~11:00 | 144-experiment master synthesis & Champion-by-Role | `artifacts/experiments/FINAL_OULAD_RESEARCH_SYNTHESIS.md` | VERIFIED |
| **STG-17** | Oct 7, 2026 ~11:15 | Master monograph & artifact inventories compiled | `artifacts/reports/MASTER_PROJECT_PROGRESS_REPORT.md` | VERIFIED |

---

## 8. Verification Gaps & Non-Recoverable History

- **Git Version Control:** Working directory `c:\Users\tarun\Downloads\files` is not a Git repository (`fatal: not a git repository`). Commits, branches, and author metadata cannot be recovered from Git logs. Historical stages were reconstructed from file creation timestamps, ADR logs, and experiment result records.
- **Team Composition:** Authors are recorded generically as "Team 44" under the RVCE–Boston Centre of Excellence; individual student developer names are not recorded in the repository.
- **Institutional Advisor:** Dr. Reddy is cited in `docs/` and ADR 10 as the faculty mentor.

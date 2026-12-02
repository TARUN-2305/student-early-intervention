# OULAD Longitudinal Dataset Validation Report

**Snapshot Date:** October 7, 2026  
**Document Status:** Empirical Verification & Quality Assurance Audit  
**Component:** `src.data.oulad_pipeline`  
**Dataset Artifacts:** `data/processed/oulad/oulad_checkpoint_week_{4,8,12}.parquet`  

---

## 1. Validation Summary & Invariant Checklist

| Validation Dimension | Requirement & Rule | Result | Status |
| :--- | :--- | :--- | :--- |
| **Strict Temporal Boundary** | $\forall e \in \mathcal{E}(T), \text{timestamp}(e) \le T$. All post-$T$ events masked. | Verified via chunk iterator filter and test suite. | **PASS** |
| **Key Uniqueness** | Exactly 1 record per `(code_module, code_presentation, id_student)`. Zero duplicate rows. | 100% unique across all 3 checkpoints. | **PASS** |
| **Row Multiplicative Integrity** | No Cartesian explosions during 7-table relational fusion. | Row counts match active cohort size exactly. | **PASS** |
| **Cumulative Monotonicity** | Total clicks and assessment submissions must be monotonically non-decreasing ($W4 \le W8 \le W12$). | **0 violations** across all $N=25,724$ common students. | **PASS** |
| **Target Isolation** | No target labels or post-checkpoint withdrawal dates present in predictor columns. | Predictor columns strictly isolated from target. | **PASS** |
| **Missing Value Cleanliness** | All engineered numerical predictors must be complete ($0$ NaNs). | All click, latency, and assessment predictors: **0 NaNs**. | **PASS** |

---

## 2. Checkpoint Population & Target Dynamics

The pipeline was executed in **Active Cohort Mode** (`filter_already_withdrawn=True`). Students who withdrew prior to or on cutoff day $T$ are excluded from prediction at checkpoint $T$ to avoid trivial, retrospective prediction of already-established past events.

| Metric | Week 4 ($T=28$) | Week 8 ($T=56$) | Week 12 ($T=84$) | Population Interpretation |
| :--- | :--- | :--- | :--- | :--- |
| **Active Cohort Size ($N$)** | **27,538** | **26,522** | **25,724** | Drops by $1,016$ between W4–W8, and $798$ between W8–W12 due to interim withdrawals. |
| **At-Risk Students ($y=1$)** | **12,153** | **11,137** | **10,339** | Sum of subsequent withdrawals ($t_{\text{unreg}} > T$) and course failures. |
| **Safe Students ($y=0$)** | **15,385** | **15,385** | **15,385** | All successful students (Pass + Distinction) remain enrolled throughout. |
| **Base Rate (% At-Risk)** | **44.13%** | **41.99%** | **40.19%** | Gradually decreases as early-withdrawing students leave the cohort. |

---

## 3. Longitudinal Progression Across Checkpoints

Mean feature trajectories demonstrate the accumulation of behavioral and academic signals:

| Feature Family | Feature Name | Week 4 ($T=28$) | Week 8 ($T=56$) | Week 12 ($T=84$) | Expected Physical Dynamic |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Volume** | `total_clicks` | 356.74 | 559.04 | 687.81 | Monotonically accumulating engagement |
| **Persistence** | `active_days` | 14.65 | 24.36 | 31.25 | Steady increase in active study days |
| **Core Text** | `clicks_oucontent` | 74.32 | 131.02 | 169.77 | Cumulative interaction with course units |
| **Peer Social** | `clicks_forumng` | 93.63 | 144.51 | 169.54 | Sustained peer communication volume |
| **Submissions** | `assessments_submitted_count`| 0.91 | 1.89 | 2.50 | Accumulation of submitted TMAs/CMAs |
| **Mastery** | `mean_assessment_score` | 54.16 | 65.83 | 70.13 | Average score increases as non-submitting students are scored |

---

## 4. Monotonicity Verification on Common Cohort ($N = 25,724$)

For the subset of students continuously active across all three checkpoints ($N = 25,724$), we tested:
1. $\text{total\_clicks}_{W4} \le \text{total\_clicks}_{W8} \le \text{total\_clicks}_{W12}$
   - **Violations Detected:** **0** (100% strictly non-decreasing).
2. $\text{assessments\_submitted\_count}_{W4} \le \text{assessments\_submitted\_count}_{W8} \le \text{assessments\_submitted\_count}_{W12}$
   - **Violations Detected:** **0** (100% strictly non-decreasing).

---

## 5. Missingness & Data Quality Profiling

- **Demographic Columns:**
  - `imd_band`: 1,028 missing in raw `studentInfo` (~3.7% of cohort). Mapped to missing category decile for tree models.
  - `gender`, `region`, `highest_education`, `age_band`, `disability`: 0 missing.
- **Registration Columns:**
  - `date_registration`: 7 missing in raw `studentRegistration`. Imputed with $0.0$.
  - `date_unregistration`: 22,521 missing (expected: completed students never unregister). Used exclusively for cohort filtering; never exposed to feature predictors.
- **Behavioral & Assessment Predictors:**
  - All 28 click, latency, delay, and score columns have **0 missing values**.

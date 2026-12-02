# OULAD Longitudinal Experiment Protocol & Research Methodology Freeze

**Document Status:** Authoritative Pre-Experiment Protocol Freeze  
**Milestone:** OULAD Week-4 / Week-8 / Week-12 Longitudinal Evaluation  
**Date of Freeze:** October 7, 2026  
**Governing Policy:** No model training or hyperparameter search may commence until this protocol is frozen.

---

## 1. Central Research Question

This experimental protocol investigates the foundational question of early-warning learning analytics:
> **How does predictive early-warning performance evolve as behavioral engagement and academic assessment signals accumulate from Week 4 ($T=28$) to Week 8 ($T=56$) to Week 12 ($T=84$)?**

Specifically, the experiment tests two competing hypotheses:
- **Hypothesis 1 (Longitudinal Value of Engagement):** Vectorized LMS behavioral clickstream and submission latency features provide statistically significant gains over static demographic baselines, increasing in predictive power as the semester unfolds.
- **Hypothesis 2 (Static Feature Dominance; Dec 2025 arXiv):** Static admissions and demographic features establish a dominant performance ceiling at early checkpoints ($T \le 28$), with temporal clickstream features offering diminishing returns until late assessments arrive.

---

## 2. Target Formulation & Academic Distress Semantics

### 2.1 Formal Target Definition
The target variable is binary academic distress derived from `studentInfo.final_result`:
$$y = \begin{cases} 1 & \text{if } \text{final\_result} \in \{\text{"Withdrawn"}, \text{"Fail"}\} \quad (\text{Academic Distress / Positive Class}) \\ 0 & \text{if } \text{final\_result} \in \{\text{"Pass"}, \text{"Distinction"}\} \quad (\text{Academic Success / Negative Class}) \end{cases}$$

### 2.2 Operational Target Meaning
The target represents the **probability of eventual academic distress among students actively enrolled at checkpoint $T$**.
- It is NOT a generic retrospective "dropout classifier."
- Students who withdrew *prior to or at* checkpoint $T$ ($t_{\text{unreg}} \le T$) are excluded from the active prediction cohort at checkpoint $T$.
- Students who subsequently withdraw *after* $T$ ($t_{\text{unreg}} > T$) or who remain enrolled but fail end-of-semester assessments are assigned $y=1$.
- Students who achieve Pass or Distinction are assigned $y=0$.

### 2.3 Predictor Isolation Invariant
- `final_result` is strictly isolated as ground-truth metadata; it NEVER enters feature matrix $\mathbf{X}$.
- `date_unregistration` is strictly isolated for cohort eligibility; it NEVER enters feature matrix $\mathbf{X}$.

---

## 3. Observational Unit & Statistical Independence

- **Observational Unit Grain:** Exactly one record per student-presentation enrollment: `(code_module, code_presentation, id_student)`.
- **Cohort Scale:**
  - $32,593$ total initial enrollments across 22 presentations of 7 modules.
  - $28,785$ unique individual students (`id_student`).
- **Repeated Measures Implication:**
  - Approximately $13.5\%$ of students in 2013 also enrolled in a presentation in 2014.
  - Multiple enrollments by the same student across different courses or semesters are **not statistically independent**.
  - A random shuffle split would permit the same student's behavioral habits to contaminate both train and test partitions.
  - **Mandatory Splitting Constraint:** All cross-validation splits MUST be grouped by `id_student` (`GroupKFold` or `StratifiedGroupKFold`).

---

## 4. Checkpoint Definitions & Temporal Boundaries

Time index $t$ represents integer days relative to course presentation start ($t=0$).
One semester week equals 7 consecutive days.

| Checkpoint | Day Cutoff ($T$) | Event Window Included | Key Educational Milestones |
| :--- | :--- | :--- | :--- |
| **Week 4** | $T = 28$ | $t \le 28$ (Includes pre-course $t \le 0$) | Initial 4 weeks of LMS navigation; Tutor-Marked Assessment 1 (TMA 1). |
| **Week 8** | $T = 56$ | $t \le 56$ (Includes pre-course $t \le 0$) | Mid-term engagement; TMA 2 and Computer-Marked Assessment 1 (CMA 1). |
| **Week 12** | $T = 84$ | $t \le 84$ (Includes pre-course $t \le 0$) | Pre-exam remedial window; multiple cumulative assessment submissions. |

**Strict Temporal Invariant:**
$$\forall e \in \mathcal{E}_{\text{features}}(T), \quad \text{timestamp}(e) \le T$$

---

## 5. Checkpoint Cohort Strategy

To resolve whether performance gains reflect true behavioral accumulation or survivor bias, two cohort evaluation protocols are established:

### Protocol A: Dynamic Active Cohort (PRIMARY PROTOCOL)
- **Definition:** At checkpoint $T$, evaluate the cohort of students actively enrolled on day $T$ ($\text{date\_unregistration} > T$ or $\text{NaN}$).
- **Sample Sizes:**
  - Week 4: $N_4 = 27,538$ (At-Risk: $12,153$ [44.13%], Safe: $15,385$)
  - Week 8: $N_8 = 26,522$ (At-Risk: $11,137$ [41.99%], Safe: $15,385$)
  - Week 12: $N_{12} = 25,724$ (At-Risk: $10,339$ [40.19%], Safe: $15,385$)
- **Scientific Justification:** Reflects operational deployment reality. A faculty advisor at Week 4 must score all students actively enrolled at Week 4, without prescience of who will drop out in Week 6.

### Protocol B: Persistent Cohort (SECONDARY / SENSITIVITY ANALYSIS)
- **Definition:** Evaluate only the fixed cohort of students who remain enrolled through Week 12 ($N = 25,724$) across all three checkpoints (W4, W8, W12).
- **Sample Sizes:** $N = 25,724$ fixed at all checkpoints.
- **Scientific Justification:** Eliminates cohort attrition as a confounding variable. Demonstrates whether feature accumulation improves prediction on the exact same learners holding the population constant.

---

## 6. Train/Test Splitting Strategy

### Protocol 1: Stratified Group 5-Fold Cross-Validation (PRIMARY)
- **Grouping Attribute:** `id_student`. All presentations taken by a student are confined to a single fold.
- **Stratification:** Stratified by binary `target_risk` across folds.
- **Folds:** $K = 5$ folds ($80\%$ train, $20\%$ validation/test per fold).
- **Split Freezing:** Student-to-fold assignments are computed once on the persistent cohort and mapped consistently across Week 4, Week 8, and Week 12, ensuring that fold boundaries are structurally aligned across checkpoints.

### Protocol 2: Presentation / Chronological Holdout (SECONDARY ROBUSTNESS)
- **Training Cohort:** Academic Year 2013 presentations (`2013B` and `2013J`, $N \approx 13,529$).
- **Testing Cohort:** Academic Year 2014 presentations (`2014B` and `2014J`, $N \approx 19,064$).
- **Scientific Justification:** Rigorous chronological generalizability benchmark evaluating whether historical models transfer to future cohorts.

---

## 7. Point-in-Time Availability Audit of Features

| Feature Name | Source Table & Field | Ingestion Predicate | Availability Status | Leakage Risk & Handling |
| :--- | :--- | :--- | :--- | :--- |
| `gender`, `region`, `highest_education`, `imd_band`, `age_band`, `num_of_prev_attempts`, `studied_credits`, `disability` | `studentInfo` | Fixed at registration | **SAFE** | Zero leakage. Static attributes. |
| `module_presentation_length` | `courses` | Course syllabus catalog | **SAFE** | Zero leakage. |
| `registration_lead_days` | `studentRegistration.date_registration` | Recorded at enrollment ($t \le 0$) | **SAFE** | Zero leakage. |
| `total_clicks`, `active_days`, `clicks_per_active_day`, `unique_resources_visited` | `studentVle.sum_click`, `date` | Filtered $\text{date} \le T$ | **SAFE** | Zero leakage. Server logs recorded instantaneously. |
| `pre_course_clicks`, `pre_course_active_days` | `studentVle` | Filtered $\text{date} \le 0$ | **SAFE** | Zero leakage. Known by Day 0. |
| `clicks_oucontent`, `clicks_forumng`, `clicks_resource`, `clicks_quiz`, `clicks_homepage`, `clicks_subpage`, `clicks_other_types` | `studentVle` $\bowtie$ `vle.activity_type` | Filtered $\text{date} \le T$ | **SAFE** | Zero leakage. Tagged web clicks. |
| `recent_clicks_window` | `studentVle` | Filtered $T-14 < \text{date} \le T$ | **SAFE** | Zero leakage. |
| `early_clicks_window` | `studentVle` | Filtered $1 \le \text{date} \le 14$ | **SAFE** | Zero leakage. Completed by Day 14 ($< T$). |
| `activity_trend_ratio` | Derived from recent & early clicks | Function of $t \le T$ features | **SAFE** | Zero leakage. |
| `days_since_last_activity` | $T - \max(\text{date} \le T)$ | Derived at checkpoint $T$ | **SAFE** | Zero leakage. Inactivity latency. |
| `assessments_due_count` | `assessments.date` | Scheduled deadline $\le T$ | **SAFE** | Zero leakage. Derived from course syllabus. |
| `assessments_submitted_count` | `studentAssessment.date_submitted` | Filtered $\text{date\_submitted} \le T$ | **SAFE** | Zero leakage. Submission event logged instantly. |
| `has_submitted_assessment` | Derived indicator | Filtered $\text{date\_submitted} \le T$ | **SAFE** | Zero leakage. |
| `late_submissions_count` | `date_submitted` vs. `assessments.date` | Filtered $\text{date\_submitted} \le T$ | **SAFE** | Zero leakage. Deadline status known at submission. |
| `mean_submission_delay` | `date_submitted` vs. `assessments.date` | Filtered $\text{date\_submitted} \le T$ | **SAFE** | Zero leakage. Latency known at submission. |
| `assessment_submission_rate` | Submitted count / due count | Filtered $t \le T$ | **SAFE** | Zero leakage. |
| `mean_assessment_score` | `studentAssessment.score` | Filtered $\text{date\_submitted} \le T$ | **CONDITIONALLY SAFE** | **Methodological Limitation:** OULAD does NOT record score release dates. CMA scores are instant, but TMA scores require grading time. Using `date_submitted <= T` assumes zero grading delay. Isolated cleanly via Experiment C. |
| `weighted_score_accumulated` | `score` $\times$ `weight` | Filtered $\text{date\_submitted} \le T$ | **CONDITIONALLY SAFE** | Same grading delay limitation as above. |

---

## 8. Frozen Feature Sets for Staged Ablations

| Experiment Name | Feature Family | Exact Column Manifest | Feature Count | Purpose & Research Question |
| :--- | :--- | :--- | :--- | :--- |
| **Exp A: Static Only** | Admissions & Demographics | `['gender', 'region', 'highest_education', 'imd_band', 'age_band', 'num_of_prev_attempts', 'studied_credits', 'disability', 'module_presentation_length', 'registration_lead_days']` | **10** | Baseline floor performance: How accurately can risk be predicted before behavioral data starts? |
| **Exp B: Static + Assessment** | Demographics + Course Submissions | Exp A (10) + `['assessments_due_count', 'assessments_submitted_count', 'assessment_submission_rate', 'mean_assessment_score', 'has_submitted_assessment', 'late_submissions_count', 'mean_submission_delay', 'weighted_score_accumulated']` | **18** | Academic submission power: What is the predictive gain of assignment performance without clickstreams? |
| **Exp C: Static + VLE** | Demographics + Clickstream Activity | Exp A (10) + `['total_clicks', 'active_days', 'clicks_per_active_day', 'unique_resources_visited', 'pre_course_clicks', 'pre_course_active_days', 'clicks_oucontent', 'clicks_forumng', 'clicks_resource', 'clicks_quiz', 'clicks_homepage', 'clicks_subpage', 'clicks_other_types', 'recent_clicks_window', 'early_clicks_window', 'activity_trend_ratio', 'days_since_last_activity']` | **27** | Pure behavioral engagement: What is the value of LMS clicks, completely free of grading delay assumptions? |
| **Exp D: Full Multimodal** | All Features Combined | Exp A (10) + Exp B Assessment (8) + Exp C VLE (17) | **35** | Maximum information ceiling combining demographics, submissions, and clickstreams. |

---

## 9. Metric Bundle Specification

In imbalanced academic risk prediction, accuracy is secondary and misleading. The experiment freezes the following metric bundle:

1. **PR-AUC (Precision-Recall Area Under Curve, PRIMARY RANKING METRIC):**
   - Measures ranking quality specifically for the minority/positive at-risk class across all operational thresholds.
   - Independent of arbitrary cutoff choices.
2. **Brier Score (PRIMARY CALIBRATION METRIC):**
   - Mean squared difference between predicted risk probabilities and binary outcomes: $\frac{1}{N}\sum (p_i - y_i)^2$.
   - Lower is better. Compares raw vs. calibrated probability quality.
3. **Recall @ Operating Threshold:**
   - Proportion of struggling students correctly identified for faculty outreach: $\frac{\text{TP}}{\text{TP} + \text{FN}}$.
4. **Precision @ Operating Threshold:**
   - Proportion of flagged students who are genuinely in distress: $\frac{\text{TP}}{\text{TP} + \text{FP}}$.
5. **F1-Score & Confusion Matrix Counts (TP, FP, FN, TN):**
   - Reported for comprehensive accounting of false alarms and missed students.

---

## 10. Cost-Sensitive Threshold Policy

- **No Arbitrary Threshold Transfer:** The UCI threshold ($0.268$) will NOT be reused.
- **Optimization Objective:** Minimize expected institutional cost:
  $$\text{Cost} = C_{\text{FN}} \cdot \text{False Negatives} + C_{\text{FP}} \cdot \text{False Positives}$$
- **Default Operational Ratio:** $C_{\text{FN}} : C_{\text{FP}} = 3.0 : 1.0$ (missing an at-risk student is 3x costlier than a routine check-in).
- **Search Grid:** Discrete 100-step grid: $\theta \in \text{linspace}(0.05, 0.95, 100)$.
- **Isolation Rule:** In cross-validation, threshold optimization MUST occur on the training/validation fold only. The resulting optimal threshold $\theta^*$ is applied out-of-fold to the test partition to eliminate threshold selection leakage.

---

## 11. Probability Calibration Policy

- **Algorithm:** Post-hoc Isotonic Regression (`CalibratedClassifierCV(method='isotonic', cv=3)`).
- **Boundary Invariant:** Calibration mapping is fitted strictly inside the training fold. Test fold records are evaluated with the fitted calibrator without refitting.
- **Evaluation:** Reliability diagrams and Brier score deltas ($\Delta \text{Brier} = \text{Brier}_{\text{raw}} - \text{Brier}_{\text{cal}}$) reported for every model.

---

## 12. Model Ladder

All models are trained with `class_weight='balanced'` / `scale_pos_weight` and evaluate on identical feature sets and cross-validation folds:

1. **Logistic Regression (Linear Baseline):**
   - L2 regularization, standard scaled features, `max_iter=1000`.
2. **Random Forest (Ensemble Bagging Baseline):**
   - $100$ trees, `max_depth=12`, `min_samples_split=10`, `random_state=42`.
3. **XGBoost (Gradient Boosting Ladder 1):**
   - `n_estimators=150`, `max_depth=5`, `learning_rate=0.08`, `subsample=0.8`, `colsample_bytree=0.8`.
4. **LightGBM (Gradient Boosting Ladder 2, Benchmark Champion):**
   - `n_estimators=150`, `max_depth=6`, `learning_rate=0.05`, `num_leaves=31`, `subsample=0.8`, `colsample_bytree=0.8`.

---

## 13. Subgroup Fairness Evaluation Protocol

Fairness audits are conducted across four sensitive demographic attributes available in OULAD:
1. **Gender:** Male vs. Female.
2. **Disability Status:** Disabled (`Y`, ~9%) vs. Non-Disabled (`N`, ~91%).
3. **IMD Band (Socioeconomic Deprivation):** Deprivation deciles (0–20% most deprived vs. 80–100% least deprived).
4. **Age Band:** $<35$ (70%) vs. $35–55$ (28%) vs. $>55$ (2%).

**Audit Metrics per Group:**
- Group sample size ($N_{\text{group}}$) and positive at-risk count ($N_{\text{pos}}$).
- Group Recall, Precision, False Positive Rate (FPR), and Group Brier Score.
- **Fairness Violation Threshold:** Maximum recall disparity $> 0.15$ triggers an active fairness violation flag requiring investigation and institutional reporting.

---

## 14. Reproducibility Configuration

Deterministic runtime constants:
- `RANDOM_SEED = 42`
- `CV_FOLDS = 5`
- `COST_RATIO = 3.0`
- `THRESHOLD_GRID_STEPS = 100`
- `CHECKPOINTS = ['week_4', 'week_8', 'week_12']`
- `ABLATION_SETS = ['exp_a_static', 'exp_b_static_assessment', 'exp_c_static_vle', 'exp_d_full']`

---

## 15. Master Decision Table

| Decision Area | Primary Choice | Secondary / Sensitivity Analysis | Scientific Rationale |
| :--- | :--- | :--- | :--- |
| **Checkpoint Cohort** | **Protocol A (Dynamic Active Cohort)** | **Protocol B (Persistent Cohort, $N=25,724$)** | Real-world advisory deployment requires evaluating students active at checkpoint $T$; persistent cohort isolates feature accumulation from survivor bias. |
| **Train/Test Split** | **Stratified GroupKFold ($K=5$) on `id_student`** | **Presentation Holdout (2013 Train $\to$ 2014 Test)** | GroupKFold guarantees zero student contamination; presentation holdout tests year-over-year chronological generalization. |
| **Feature Sets** | **Experiment D (Full Multimodal, 35 feats)** | **Ablations: Exp A (Static), Exp B (+Assess), Exp C (+VLE)** | Systematically tests Dec 2025 static dominance hypothesis vs. behavioral clickstream contribution. |
| **Grading Delay Assumption** | **`date_submitted <= T` with explicit documented limitation** | **Exp C (Static + VLE) as 100% delay-free comparator** | OULAD lacks `date_graded`. Exp C serves as uncompromised zero-delay benchmark. |
| **Primary Metric** | **PR-AUC (Precision-Recall Area Under Curve)** | **Brier Score (Calibration) & Recall @ Cost Threshold** | PR-AUC evaluates ranking of minority at-risk class without depending on arbitrary decision thresholds. |
| **Threshold Selection** | **Cost-sensitive sweep ($3:1$ ratio) on validation folds** | **Pareto sweep across ratios $2.0:1$ to $5.0:1$** | Eliminates threshold leakage; reflects institutional cost trade-off where missing struggling students is costly. |
| **Calibration Method** | **Isotonic Regression (`method='isotonic'`)** | **Platt Scaling (`method='sigmoid'`)** | Non-parametric calibration fits empirical tree ensemble probabilities with minimal distortion. |
| **Target Binarization** | **Withdrawn + Fail ($y=1$) vs. Pass + Distinction ($y=0$)** | **Tertiary: Withdrawn vs. Fail vs. Pass** | Aligns with standard literature target definition and active cohort intervention goals. |

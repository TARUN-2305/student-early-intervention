# OULAD Longitudinal Early-Warning Pipeline Design

**Document Status:** Implementation Design Specification  
**Component:** `src.data.oulad_pipeline`  
**Dataset:** Open University Learning Analytics Dataset (OULAD; Kuzilek et al., 2017)  
**Research Mission:** Build a leakage-safe point-in-time longitudinal dataset tracking how academic risk prediction evolves as behavioral activity and assessment signals accumulate at Checkpoint Week 4 ($T=28$), Week 8 ($T=56$), and Week 12 ($T=84$).

---

## 1. Research Objectives & Context

Conventional educational data mining models predict final course outcomes using full-semester aggregate metrics (total clicks across 270 days, final exam marks, or post-IA2 attendance). This causes catastrophic temporal data leakage:
- Predictions made late in the semester lack intervention runway.
- High reported accuracy ($90\%+$) reflects retrospective grade correlation or full-course click totals rather than early prognostic power.

The OULAD longitudinal pipeline operationalizes **Invariant 1 (Strict Temporal Integrity)** on rich clickstream and multi-assessment data by enforcing:
$$\text{Feature}(T) = f(\{e \mid \text{event } e \text{ occurred at time } t(e) \le T\})$$

We define three standardized semester checkpoints matching typical higher-education intervention milestones:
- **Checkpoint 1 (Week 4, $T=28$ days):** Early engagement floor, pre-course preparation, initial weeks of LMS navigation, first tutor-marked assessment (TMA 1).
- **Checkpoint 2 (Week 8, $T=56$ days):** Mid-term engagement, cumulative clickstream volume, multiple TMA submissions, activity trends (accelerating vs. decelerating).
- **Checkpoint 3 (Week 12, $T=84$ days):** High-confidence remedial window before final examinations, cumulative assignment mastery, late-submission patterns.

---

## 2. Dataset Schema & Relational Structure

OULAD contains seven relational tables released under CC BY 4.0:

```
                  ┌────────────────────────┐
                  │      courses.csv       │
                  │ (code_module, pres)    │
                  └───────────┬────────────┘
                              │ 1:N
┌─────────────────────────────┼─────────────────────────────┐
│                             │                             │
│ 1:N                         │ 1:N                         │ 1:N
▼                             ▼                             ▼
┌────────────────────────┐    ┌────────────────────────┐    ┌────────────────────────┐
│    studentInfo.csv     │    │studentRegistration.csv │    │    assessments.csv     │
│ (module, pres, student)│    │(module, pres, student) │    │ (id_assessment, mod,..)│
└───────────┬────────────┘    └────────────────────────┘    └───────────┬────────────┘
            │                                                           │
            │ 1:N                                                       │ 1:N
            ├─────────────────────────────────────────────┐             │
            │                                             │             │
            ▼                                             ▼             ▼
┌────────────────────────┐    ┌────────────────────────┐ ┌────────────────────────┐
│    studentVle.csv      │    │        vle.csv         │ │ studentAssessment.csv  │
│ (mod, pres, stud, site)│◄───┤ (id_site, mod, pres,   │ │ (id_assessment, stud,  │
│ 10,655,280 click rows  │ N:1│  activity_type)        │ │  date_submitted, score)│
└────────────────────────┘    └────────────────────────┘ └────────────────────────┘
```

### Table Definitions & Primary Keys:
1. **`courses.csv` (22 rows):**
   - Primary Key: `(code_module, code_presentation)`.
   - Attributes: `module_presentation_length` (course duration in days, 234–269 days).
2. **`studentInfo.csv` (32,593 rows):**
   - Primary Key: `(code_module, code_presentation, id_student)`.
   - Demographics & Admissions: `gender`, `region`, `highest_education`, `imd_band`, `age_band`, `num_of_prev_attempts`, `studied_credits`, `disability`.
   - Outcome Label: `final_result` (`Pass`, `Fail`, `Withdrawn`, `Distinction`).
3. **`studentRegistration.csv` (32,593 rows):**
   - Primary Key: `(code_module, code_presentation, id_student)`.
   - Timeline: `date_registration` (days relative to start; negative if registered before day 0), `date_unregistration` (day student officially withdrew; NaN if completed course).
4. **`assessments.csv` (206 rows):**
   - Primary Key: `id_assessment`.
   - Foreign Keys: `(code_module, code_presentation)`.
   - Attributes: `assessment_type` (`TMA`, `CMA`, `Exam`), `date` (scheduled submission deadline in days), `weight` (percentage contribution, 0–100).
5. **`studentAssessment.csv` (173,912 rows):**
   - Primary Key: `(id_assessment, id_student)`.
   - Attributes: `date_submitted` (day student submitted work), `is_banked` (flag for credit transferred from prior attempt), `score` (0–100 scale; 173 missing).
6. **`vle.csv` (6,364 rows):**
   - Primary Key: `id_site`.
   - Foreign Keys: `(code_module, code_presentation)`.
   - Attributes: `activity_type` (`oucontent`, `forumng`, `resource`, `subpage`, `url`, `quiz`, etc.), `week_from`, `week_to`.
7. **`studentVle.csv` (10,655,280 rows):**
   - Composite Key: `(code_module, code_presentation, id_student, id_site, date)`.
   - Attributes: `date` (day of activity, range $[-25, 269]$), `sum_click` (total clicks on that site on that day).

---

## 3. Date Semantics & Checkpoint Boundaries

### 3.1 Time Index Definition
In OULAD, all temporal values are integers representing the offset in days relative to the presentation start date ($\text{day} = 0$).
- $\text{date} < 0$: Pre-course period (up to 25 days before official start).
- $\text{date} = 0$: Official presentation start day.
- $\text{date} > 0$: Course active period.
- 1 Semester Week = 7 consecutive days.

### 3.2 Checkpoint Cutoff Envelopes
| Checkpoint | Label | Day Cutoff ($T$) | Event Ingestion Window | Pre-Course Ingestion |
| :--- | :--- | :--- | :--- | :--- |
| **Checkpoint 1** | Week 4 | $T = 28$ | $\text{date} \le 28$ | Yes ($\text{date} \le 0$) |
| **Checkpoint 2** | Week 8 | $T = 56$ | $\text{date} \le 56$ | Yes ($\text{date} \le 0$) |
| **Checkpoint 3** | Week 12 | $T = 84$ | $\text{date} \le 84$ | Yes ($\text{date} \le 0$) |

**Temporal Invariant Assertion:**
$$\forall e \in \mathcal{E}_{\text{used}}(T), \quad t(e) \le T$$
Any VLE interaction with $\text{date} > T$ or assessment submission with $\text{date\_submitted} > T$ is strictly dropped during checkpoint generation.

---

## 4. Target Construction & Population Semantics

### 4.1 Binary Target Formulation
In `studentInfo.csv`, `final_result` contains four categorical outcomes:
- `Distinction`: 3,024 students (9.3%)
- `Pass`: 12,361 students (37.9%)
- `Fail`: 7,052 students (21.6%)
- `Withdrawn`: 10,156 students (31.2%)

We map this to binary academic risk:
$$y = \begin{cases} 1 & \text{if } \text{final\_result} \in \{\text{"Withdrawn"}, \text{"Fail"}\} \quad (\text{At-Risk / Academic Distress}) \\ 0 & \text{if } \text{final\_result} \in \{\text{"Pass"}, \text{"Distinction"}\} \quad (\text{Safe / Academic Success}) \end{cases}$$

### 4.2 Handling Withdrawals & Population Filtering
A critical methodological finding in OULAD is the timing of withdrawals:
1. **Pre-Course Drops ($t_{\text{unreg}} \le 0$):**
   - Exactly **3,097 students** unregistered before or on Day 0.
   - These students never started the presentation. They have zero participation and an already-determined outcome prior to Week 1.
   - **Exclusion Rule:** Pre-course withdrawals are permanently excluded from all checkpoint modeling. Course-starter population = $32,593 - 3,097 = 29,496$.
2. **Withdrawals Occurring Before Checkpoint $T$ ($0 < t_{\text{unreg}} \le T$):**
   - At Week 4 ($T=28$): 1,958 students withdrew during Weeks 1–4.
   - At Week 8 ($T=56$): 2,974 cumulative students withdrew by Week 8.
   - At Week 12 ($T=84$): 3,772 cumulative students withdrew by Week 12.
   - **Methodological Distinction:**
     - *Active Cohort Mode (`filter_already_withdrawn=True`, Default):* Evaluates students who are currently enrolled at checkpoint $T$ ($\text{date\_unregistration} > T$ or $\text{NaN}$). Predicting whether an already-withdrawn student will withdraw is trivial and artificially inflates accuracy.
     - *Full Starter Cohort Mode (`filter_already_withdrawn=False`):* Retains all 29,496 students who started at Day 0, provided for literature baseline reproduction.

### 4.3 Target Counts Across Checkpoints (Active Cohort)
| Checkpoint | Active Students | Negative Class ($y=0$) | Positive Class ($y=1$) | Class Balance (% Positive) |
| :--- | :--- | :--- | :--- | :--- |
| **Week 4** | 27,538 | 15,385 (Pass/Dist) | 12,153 (Fail + Post-W4 Withdrawn) | 44.13% |
| **Week 8** | 26,522 | 15,385 (Pass/Dist) | 11,137 (Fail + Post-W8 Withdrawn) | 41.99% |
| **Week 12** | 25,724 | 15,385 (Pass/Dist) | 10,339 (Fail + Post-W12 Withdrawn) | 40.19% |

---

## 5. Relational Join Architecture & Grain Transitions

To prevent memory exhaustion and Cartesian inflation:

1. **Step 1: Base Demographic Grain**  
   - Table: `studentInfo` $\bowtie$ `studentRegistration` $\bowtie$ `courses`.
   - Grain: Exactly 1 row per `(code_module, code_presentation, id_student)`.
   - Count: 29,496 (starter cohort) or active subset at $T$.

2. **Step 2: Assessment Aggregation Grain**  
   - Join: `studentAssessment` $\bowtie$ `assessments` on `id_assessment`.
   - Filter: $\text{date\_submitted} \le T$.
   - Group by: `(code_module, code_presentation, id_student)`.
   - Output: 1 row per student enrollment with aggregate scores, submission count, late penalties, and delay statistics.

3. **Step 3: VLE Clickstream Aggregation Grain**  
   - Join: `studentVle` (chunked) $\bowtie$ `vle` on `id_site`.
   - Filter: $\text{date} \le T$.
   - Group by: `(code_module, code_presentation, id_student)`.
   - Output: 1 row per student enrollment with cumulative clicks, active days, activity by type (`oucontent`, `forumng`, etc.), recent vs. early activity trends, and inactivity latency.

4. **Step 4: Checkpoint Matrix Fusion**  
   - Left join Demographic Grain $\longleftarrow$ Assessment Aggregates $\longleftarrow$ VLE Clickstream Aggregates.
   - Fill missing activity with domain-true defaults (0 clicks, 0 submissions, imputed score indicators).
   - Cardinality Assertion: Final row count matches input active cohort exactly (zero duplicate rows).

---

## 6. Memory & Scale Strategy

`studentVle.csv` contains 10,655,280 rows (~454 MB uncompressed CSV). Blindly loading this into pandas consumes $>1.5\text{ GB}$ resident memory and risks swapping.

### Pipeline Optimizations:
1. **Typed Column Ingestion:**
   ```python
   DTYPES = {
       "code_module": "category",
       "code_presentation": "category",
       "id_student": "int32",
       "id_site": "int32",
       "date": "int16",
       "sum_click": "int16",
   }
   ```
2. **Chunked Stream Processing:**
   Read `studentVle.csv` in chunks of 1,000,000 rows. Within each chunk, apply the temporal predicate $\text{date} \le T$ immediately, discarding $70\%–80\%$ of future rows before aggregation.
3. **Optimized Intermediate Aggregation:**
   Perform group aggregation within each chunk and reduce across chunks using vectorized dictionary/hash accumulator tables.
4. **Parquet Serialization:**
   Write finalized checkpoint feature matrices to Snappy-compressed Parquet (`data/processed/oulad/oulad_checkpoint_w{4,8,12}.parquet`). Parquet preserves native schema types and enables sub-second reloading.

---

## 7. Verification & Assertion Matrix

| Invariant | Validation Rule | Implementation Verification |
| :--- | :--- | :--- |
| **Temporal Integrity** | $\max(\text{date}) \le T$ in clickstream; $\max(\text{date\_submitted}) \le T$ in assessments. | Unit test injects synthetic future records ($t > T$) and asserts zero leakage into feature vector. |
| **Uniqueness** | $\text{len}(X_T) == \text{n\_active\_students}$. No Cartesian multiplication. | Uniqueness assertion on `(code_module, code_presentation, id_student)`. |
| **Monotonicity** | Total cumulative clicks at $W4 \le W8 \le W12$ for every student. | Monotonicity cross-checkpoint test suite. |
| **Target Isolation** | Predictor feature matrix $X_T$ strictly excludes `final_result`, `date_unregistration`, and target flags. | Automated column whitelist check. |
| **Data Completeness** | Zero NaN values in final model-ready matrix (systematic imputation with indicators). | Explicit missingness assertion suite. |

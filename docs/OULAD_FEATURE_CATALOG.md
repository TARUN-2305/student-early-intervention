# OULAD Longitudinal Feature Catalog

**Document Status:** Point-in-Time Feature Specification  
**Component:** `src.data.oulad_pipeline`  
**Dataset:** Open University Learning Analytics Dataset (OULAD)  
**Standard Checkpoints:** Week 4 ($T=28$), Week 8 ($T=56$), Week 12 ($T=84$)  

---

## 1. Overview & Mathematical Formulation

Every feature in this catalog is parameterized by the checkpoint cutoff day $T \in \{28, 56, 84\}$.
All events occurring at timestamp $t > T$ are strictly masked.

Let:
- $\mathcal{E}_V(s, p, T) = \{e \in \text{studentVle} \mid \text{student}=s, \text{presentation}=p, \text{date}(e) \le T\}$ be the set of VLE interaction records for student $s$ in presentation $p$ on or before day $T$.
- $\mathcal{E}_A(s, p, T) = \{a \in \text{studentAssessment} \mid \text{student}=s, \text{presentation}=p, \text{date\_submitted}(a) \le T\}$ be the set of completed assessment submissions on or before day $T$.
- $\mathcal{D}_A(p, T) = \{a \in \text{assessments} \mid \text{presentation}=p, \text{date}(a) \le T\}$ be the set of scheduled assessment deadlines up to day $T$.

---

## 2. Feature Specification Matrix

### 2.1 Demographic & Static Admissions Features (Category 1)

These features reflect student attributes established prior to course inception ($T \le 0$).

| Feature Name | Mathematical Definition | Source Columns | Ingestion Window | Interpretation | Leakage Risk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gender` | $\mathbb{I}(\text{gender} = \text{"M"})$ | `studentInfo.gender` | Fixed at enrollment | Student reported biological sex | None (Protected attribute; frozen in counterfactuals) |
| `highest_education` | Ordinal scale: 0 (No formal), 1 (Lower than A), 2 (A level), 3 (HE qual), 4 (Postgrad) | `studentInfo.highest_education` | Fixed at enrollment | Highest formal academic credential at entry | None |
| `imd_band` | Ordinal deprivation decile $k \in [0, 9]$ (imputed median for missing) | `studentInfo.imd_band` | Fixed at enrollment | Index of Multiple Deprivation socioeconomic proxy | None |
| `age_band` | Ordinal: 0 ($<35$), 1 ($35–55$), 2 ($>55$) | `studentInfo.age_band` | Fixed at enrollment | Student age category | None |
| `num_of_prev_attempts` | $k \in \{0, 1, 2, \dots\}$ | `studentInfo.num_of_prev_attempts` | Fixed at enrollment | Number of times student previously attempted this module | None |
| `studied_credits` | Continuous credits integer | `studentInfo.studied_credits` | Fixed at enrollment | Total academic credits currently studied concurrently | None |
| `disability` | $\mathbb{I}(\text{disability} = \text{"Y"})$ | `studentInfo.disability` | Fixed at enrollment | Self-reported disability status | None |
| `module_presentation_length` | Total presentation duration in days | `courses.module_presentation_length` | Course catalog | Official planned semester length (234–269 days) | None |
| `registration_lead_days` | $\max(0, -\text{date\_registration})$ | `studentRegistration.date_registration` | Enrollment date | How many days before Day 0 student registered (e.g. 150 days) | None |

---

### 2.2 VLE Clickstream Engagement Features (Category 2)

Cumulative activity metrics aggregating student LMS actions from pre-course through day $T$.

| Feature Name | Mathematical Definition | Source Columns | Ingestion Window | Interpretation | Leakage Risk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `total_clicks` | $\sum_{e \in \mathcal{E}_V} \text{sum\_click}(e)$ | `studentVle.sum_click` | $t \le T$ | Cumulative interaction volume across all resources | Zero if $t \le T$ enforced; fatal leakage if $t > T$ included |
| `active_days` | $|\{d \le T \mid \exists e \in \mathcal{E}_V, \text{date}(e)=d\}|$ | `studentVle.date` | $t \le T$ | Number of distinct calendar days with $\ge 1$ LMS interaction | Zero |
| `clicks_per_active_day` | $\frac{\text{total\_clicks}}{\max(1, \text{active\_days})}$ | Derived from clicks & days | $t \le T$ | Daily interaction intensity / focus per active session | Zero |
| `pre_course_clicks` | $\sum_{e \in \mathcal{E}_V, \text{date}(e) \le 0} \text{sum\_click}(e)$ | `studentVle.sum_click` | $t \le 0$ | Engagement before official course start date | Zero |
| `pre_course_active_days` | $|\{d \le 0 \mid \exists e \in \mathcal{E}_V, \text{date}(e)=d\}|$ | `studentVle.date` | $t \le 0$ | Preparation persistence prior to Day 0 | Zero |
| `unique_resources_visited` | $|\{\text{id\_site}(e) \mid e \in \mathcal{E}_V\}|$ | `studentVle.id_site` | $t \le T$ | Breadth of distinct VLE learning objects accessed | Zero |
| `clicks_oucontent` | $\sum_{e \in \mathcal{E}_V, \text{type}=\text{"oucontent"}} \text{sum\_click}(e)$ | `studentVle` $\bowtie$ `vle.activity_type` | $t \le T$ | Direct interaction with structured core study text | Zero |
| `clicks_forumng` | $\sum_{e \in \mathcal{E}_V, \text{type}=\text{"forumng"}} \text{sum\_click}(e)$ | `studentVle` $\bowtie$ `vle.activity_type` | $t \le T$ | Social and peer forum communication | Zero |
| `clicks_resource` | $\sum_{e \in \mathcal{E}_V, \text{type}=\text{"resource"}} \text{sum\_click}(e)$ | `studentVle` $\bowtie$ `vle.activity_type` | $t \le T$ | Supplementary PDF and reading document access | Zero |
| `clicks_quiz` | $\sum_{e \in \mathcal{E}_V, \text{type} \in \{\text{"quiz"}, \text{"extquiz"}\}} \text{sum\_click}(e)$ | `studentVle` $\bowtie$ `vle.activity_type` | $t \le T$ | Formative self-assessment and practice quiz engagement | Zero |
| `clicks_homepage` | $\sum_{e \in \mathcal{E}_V, \text{type}=\text{"homepage"}} \text{sum\_click}(e)$ | `studentVle` $\bowtie$ `vle.activity_type` | $t \le T$ | Course landing page navigation views | Zero |
| `clicks_other_types` | $\sum_{e \in \mathcal{E}_V, \text{type} \notin \text{core}} \text{sum\_click}(e)$ | `studentVle` $\bowtie$ `vle.activity_type` | $t \le T$ | Auxiliary tools (wikis, collaborative rooms, questionnaires) | Zero |

---

### 2.3 Temporal Dynamics, Trend & Latency Features (Category 3)

These features capture engagement trajectory (accelerating, stalling, or abandoning) up to day $T$.

| Feature Name | Mathematical Definition | Source Columns | Ingestion Window | Interpretation | Leakage Risk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `recent_clicks_window` | $\sum_{e \in \mathcal{E}_V, T-14 < \text{date}(e) \le T} \text{sum\_click}(e)$ | `studentVle.sum_click` | $(T-14, T]$ | Interaction volume during the 2 weeks immediately prior to $T$ | Zero |
| `early_clicks_window` | $\sum_{e \in \mathcal{E}_V, 1 \le \text{date}(e) \le 14} \text{sum\_click}(e)$ | `studentVle.sum_click` | $[1, 14]$ | Interaction volume during the first 2 weeks of the semester | Zero |
| `activity_trend_ratio` | $\frac{\text{recent\_clicks\_window} + 1.0}{\text{early\_clicks\_window} + 1.0}$ | Derived from recent & early | $t \le T$ | Ratio $> 1$: accelerating; $< 1$: disengaging | Zero |
| `days_since_last_activity` | $T - \max(\{d \le T \mid \exists e \in \mathcal{E}_V, \text{date}(e)=d\} \cup \{0\})$ | `studentVle.date` | $t \le T$ | Inactivity latency: days elapsed since student last clicked | Zero |

---

### 2.4 Assessment Submissions & Academic Mastery (Category 4)

Performance on tutor-marked (TMA) and computer-marked (CMA) assignments submitted on or before day $T$.

| Feature Name | Mathematical Definition | Source Columns | Ingestion Window | Interpretation | Leakage Risk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `assessments_due_count` | $|\mathcal{D}_A(p, T)|$ | `assessments.date` | Scheduled $\le T$ | Number of assessments expected to be completed by day $T$ | Zero |
| `assessments_submitted_count`| $|\mathcal{E}_A(s, p, T)|$ | `studentAssessment.date_submitted` | Submitted $\le T$ | Number of assignments actually submitted by student | Zero (Requires filtering by `date_submitted <= T`) |
| `assessment_submission_rate` | $\frac{\text{assessments\_submitted\_count}}{\max(1, \text{assessments\_due\_count})}$ | Derived | Submitted $\le T$ | Assignment compliance percentage (capped at 1.0) | Zero |
| `mean_assessment_score` | $\frac{1}{|\mathcal{E}_A|} \sum_{a \in \mathcal{E}_A} \text{score}(a)$ | `studentAssessment.score` | Submitted $\le T$ | Average percentage mark across completed assessments | High if future exams included; strictly masked if $t > T$ |
| `has_submitted_assessment` | $\mathbb{I}(|\mathcal{E}_A| > 0)$ | Derived | Submitted $\le T$ | Binary indicator: has the student submitted $\ge 1$ assessment? | Zero |
| `late_submissions_count` | $|\{a \in \mathcal{E}_A \mid \text{date\_submitted}(a) > \text{date}(a)\}|$ | `date_submitted` vs. `assessments.date` | Submitted $\le T$ | Count of assignments turned in after the scheduled deadline | Zero |
| `mean_submission_delay` | $\frac{1}{|\mathcal{E}_A|} \sum_{a \in \mathcal{E}_A} (\text{date\_submitted}(a) - \text{date}(a))$ | `date_submitted` vs. `assessments.date` | Submitted $\le T$ | Average latency relative to deadline ($<0$: early; $>0$: late) | Zero |
| `weighted_score_accumulated` | $\sum_{a \in \mathcal{E}_A} \left(\frac{\text{weight}(a)}{100} \cdot \text{score}(a)\right)$ | `score` $\times$ `weight` | Submitted $\le T$ | Cumulative weighted grade earned toward course completion | Zero |

---

## 3. Total Feature Dimensionality

- Demographic / Static Admissions Features: **9**
- VLE Clickstream Engagement Features: **12**
- Temporal Trend & Inactivity Latency Features: **4**
- Assessment Submissions & Grades: **8**
- **Total Point-in-Time Features per Checkpoint:** **33** (plus cohort identifiers and target label).

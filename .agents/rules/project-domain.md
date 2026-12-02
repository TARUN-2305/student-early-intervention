# Educational Data Mining (EDM) Domain Rules

This rule defines educational data mining conventions, metric bundles, and risk categorization standards.

---

## 1. Domain Metric Bundle Standard

In imbalanced student risk prediction (typically 10%–25% at-risk positive class), accuracy is misleading and unacceptable as a primary metric. All experiment stages MUST report the full EDM Metric Bundle:

1. **PR-AUC (Precision-Recall Area Under Curve):** Primary ranking quality for the minority at-risk class.
2. **Recall at Target Precision Floor (e.g., Recall @ Precision $\ge 0.70$):** Measures the proportion of struggling students captured without overwhelming faculty with false alerts.
3. **Brier Score & Calibration Curves:** Measures numerical reliability of predicted probabilities ($p=0.70 \iff 70\%$ actual risk).
4. **Cost-Weighted Utility ($C_{\text{FN}} : C_{\text{FP}}$ ratio) & Threshold Sweeps:** Configurable cost parameter (swept $2:1$ to $5:1$). The resulting operating threshold (e.g. 0.268) is a discrete grid-search optimum, not a continuous mathematical invariant.
5. **Confusion Matrix Counts:** Raw True Positives, False Positives, False Negatives, True Negatives at chosen decision threshold.
6. **Subgroup Fairness Audit Metrics:** Maximum recall disparity, false positive rate disparity, and Brier score disparity across sensitive attributes (Gender, Displaced, Scholarship). A disparity $> 0.15$ constitutes an active fairness violation (e.g., observed scholarship disparity 0.332).

---

## 2. Checkpoint Timelines & Feature Sets

For semester-based institutions (e.g., 16-week cycle with 2 Internal Assessments):

- **Checkpoint 0 (Enrollment / Week 0):**
  - Features: Previous semester SGPA, backlog count, admission category, department credits.
  - Role: Baseline floor prediction.
- **Checkpoint 1 (Week 4 / Mid-Term 1):**
  - Features: Checkpoint 0 + cumulative attendance Weeks 1–4, assignment 1 submission rate, LMS login frequency.
  - Role: First critical early-warning window where intervention is highly effective.
- **Checkpoint 2 (Week 8 / Post-IA1):**
  - Features: Checkpoint 1 + Internal Assessment 1 score, attendance Weeks 1–8, revised assignment scores.
  - Role: High-confidence flag for mentor intervention before IA2.
- **Checkpoint 3 (Week 12 / Post-IA2):**
  - Features: Checkpoint 2 + IA2 score, attendance Weeks 1–12.
  - Role: Remedial preparation checkpoint before end-semester examinations.

---

## 3. Grounded Learning Recommendations

- **Mapping Chain:**
  $$\text{Model Flag} \longrightarrow \text{SHAP Weak Feature} \longrightarrow \text{Course / Topic Tag} \longrightarrow \text{Curated Resource Match}$$
- **Resource Repository Schema:**
  Every recommendation candidate must have:
  - `course_id`: Matching target course (e.g., `CS201`).
  - `topic_tags`: Target concepts (e.g., `["recursion", "linked_lists"]`).
  - `resource_type`: `nptel_lecture`, `course_notes`, `practice_problem_set`.
  - `difficulty`: `foundational`, `intermediate`, `advanced`.
  - `verified`: Boolean indicating human review.
- **Prohibition:**
  Generic recommendations ("study more", "improve attendance") are strictly banned.

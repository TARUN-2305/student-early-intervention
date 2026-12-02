# 12 — Data Leakage & Evaluation Design

## 1. Why this file exists as its own document

Data leakage is, by a wide margin, the most common and most easily reproduced methodological error in the student-performance-prediction literature — and it is *documented in the source data itself*. The UCI Student Performance dataset's own official page states plainly: <cite index="14-1">"the target attribute G3 has a strong correlation with attributes G2 and G1. This occurs because G3 is the final year grade (issued at the 3rd period), while G1 and G2 correspond to the 1st and 2nd period grades."</cite> Any paper (and there are many — see `04`) reporting 90%+ accuracy on this dataset while including G1/G2 as predictors of G3 is, to a meaningful extent, demonstrating that grades correlate with earlier grades — a true but not very useful finding for an *early*-warning system. Getting this right is not a nice-to-have; it's the difference between a real early-warning system and a late diagnosis with a confident-looking accuracy number.

## 2. Leakage patterns specific to this problem, catalogued

| Pattern | Concrete example in our data | Why it's leakage |
|---|---|---|
| **Using near-final marks to predict final marks** | Including G1, G2 to predict G3; including semester-2 approved-units to predict a semester-2 outcome | The "prediction" is really just noticing that grades are autocorrelated — not something a checkpoint-based system could actually know in time to act |
| **Using features only available after the prediction point** | Using end-of-course VLE total-clicks to predict a Week-4 flag on OULAD | The system is being evaluated on information it wouldn't have had at deployment time |
| **Using future attendance** | Computing "attendance_percentage" as a full-semester average when predicting a Week-6 checkpoint | Silent but common — always check whether an aggregate feature's date range respects the checkpoint |
| **Using post-intervention data** | If a mentor conversation happens *because* of a flag, and later attendance data (post-conversation) is used to retrain/re-evaluate that same flag | Creates circular, inflated apparent performance |
| **Random (non-temporal) train/test split when a temporal split is required** | Randomly splitting OULAD's daily rows into train/test, rather than splitting by time or by student | Lets information from "the future" (relative to a given row) leak into training via other rows from the same student or the same later time window |
| **Student-level leakage** | The same student appearing in both train and test sets (e.g., across two course presentations on OULAD, or if you ever construct multiple checkpoint-rows per student without care) | The model can partly "memorize" a specific student's other rows rather than generalizing |
| **Course-level leakage** | Splitting rows randomly rather than by course/module when a course-specific pattern exists | A model can learn course-specific quirks that appear in both train and test simply because the same course appears in both, inflating apparent generalization |

## 3. Correct experimental setup

**Rule: at prediction time T, only features whose values are knowable at or before T may be used.** Concretely:

```
Prediction at Week 4:
  Allowed: enrollment-time demographics, IA marks/assessments dated ≤ Week 4,
           attendance computed only over Weeks 1–4, VLE activity dated ≤ Week 4
  Forbidden: IA2, end-of-semester grade, any attendance/activity dated > Week 4

Prediction at Week 8:
  Allowed: everything above, plus any additional checkpoint data now available
           (e.g., IA1 result, attendance through Week 8)
  Forbidden: end-of-semester grade, final exam score, anything dated > Week 8
```

**Splitting strategy:**
- **Temporal split where the dataset supports it** (OULAD, dropout dataset's 2-checkpoint structure): train on an earlier cohort/presentation, test on a later one, rather than randomly shuffling all rows together — this is the only split that honestly tests "would this have worked on students we hadn't seen yet."
- **Student-level (grouped) split as a minimum bar everywhere else**: even without a strong temporal dimension (e.g., the UCI Student Performance or xAPI datasets, which are closer to single-snapshot), ensure no student appears in both train and test — use `GroupKFold` or equivalent rather than a plain random split, since even single-snapshot data can have near-duplicate students (siblings, or repeated survey structure) that a plain shuffle wouldn't catch.
- **Cross-validation:** stratified (to preserve class balance across folds, given the documented imbalance in every Tier-A dataset) and grouped (by student, and where relevant by time) simultaneously.

## 4. Is a temporal early-warning formulation actually more meaningful than final-grade prediction? Yes — argued fully in `11`, candidate #1

Briefly restated here because it's the direct output of taking leakage seriously: once you exclude features that wouldn't be known at the checkpoint, you are, by construction, no longer doing final-grade prediction — you're doing the early-warning task the brief actually asked for. This isn't an optional stylistic choice layered on top of the "real" project; correctly handling leakage *is* what turns the mentor's suggested baseline into an early-warning system rather than a grade classifier with a misleading name.

## 5. Metrics — recap and pointer

Full treatment (and the reasoning for why accuracy alone is insufficient) is in `07_EARLY_WARNING_SYSTEMS.md`, Section 2. The short version for this file's purposes: **report PR-AUC, calibration (Brier score / reliability diagram), and recall at your chosen operating threshold, at every checkpoint separately** — a single end-of-project accuracy number is not an adequate evaluation for a system whose entire premise is "useful before the end."

## 6. A concrete before/after demonstration worth including in your report

Because the leakage effect is so cleanly documented in the UCI Student Performance dataset specifically, it's worth deliberately reproducing it as a *teaching exhibit* in your own report, not just avoiding it silently:

1. Train a classifier including G1 and G2 as features to predict a binarized G3 — reproduce something close to the high accuracy numbers common in the literature.
2. Train the same classifier excluding G1 and G2 (demographic/social/school features only).
3. Report the accuracy gap explicitly, framed as: *"this gap is the size of the leakage effect present in a large fraction of published results on this exact benchmark — our system is built to avoid it."*

This single, cheap experiment does real work for your proposal: it demonstrates methodological sophistication to the mentor and any evaluator, and it directly justifies why your team's numbers might look more modest than some papers you'll cite — a strength, not a weakness, once explained this way.

---
*Next: `13_FAIRNESS_PRIVACY_ETHICS.md` for the other major cross-cutting evaluation concern.*

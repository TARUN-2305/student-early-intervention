# Domain Facts & Evaluation Standards

## Dataset: OULAD (Kuzilek, Hlosta & Zdrahal, 2017)

- 7 anonymised modules (AAA–GGG), 4 presentations (2013B, 2013J, 2014B, 2014J).
- 32,593 registrations, 28,785 unique students, 10,655,280 VLE interaction rows.
- These are UK Open University distance learners, about 70% aged 0–35. The demographics include UK-specific fields (`imd_band`, `region`) that do not exist for Indian colleges.
- Assessments are TMA (tutor-marked), CMA (computer-marked) and Exam. The submission date is known; the marking date is not. Features therefore assume a score is known at submission, which slightly favours assessment features. Say so wherever assessment results are reported.

## Target and cohorts

- `target_risk = 1` if `final_result` is Fail or Withdrawn.
- The base rate is **0.441 / 0.420 / 0.402** at week 4 / 8 / 12 in the active cohort. At-risk students are not a small minority.
- **Active cohort:** registered and not withdrawn on or before the cutoff. **Persistent cohort:** still registered at day 84.

## Checkpoints

| Checkpoint | Cutoff day | Share of course | Notes |
|---|---|---|---|
| week_4 | 28 | ≈11% | 18% of students have no assessment due yet (modules EEE, GGG) |
| week_8 | 56 | ≈22% | |
| week_12 | 84 | ≈33% | |

These are not weeks of a 16-week semester. Always describe them as a share of the course.

## Feature sets (`src/models/oulad_manifests.py`)

| Set | Contents |
|---|---|
| A | Static profile (10) |
| B | A + assessments (18) |
| C | A + VLE (27) |
| D | All (35) |
| E | D without protected demographics (gender, region, imd_band, age_band, disability) |

## Metric bundle (always report all of it, never accuracy alone)

1. PR-AUC (primary), compared against the base rate.
2. ROC-AUC.
3. Brier score (raw and calibrated) and reliability curve / ECE.
4. Recall, precision and F2 at the cost-optimal threshold.
5. Confusion-matrix counts.
6. Subgroup fairness on **pooled out-of-fold predictions**:
   - max recall gap and max FPR gap per attribute (gender, disability, age_band, imd_band), with bootstrap 95% CIs;
   - "Missing" and n<250 groups reported separately;
   - a gap above 0.15 is a flagged violation.

## Check-in domains

The check-in covers six domains: study routine; workload & deadlines; understanding of material; motivation; wellbeing & stress (self-report only); support & help-seeking. Top SHAP drivers decide which domains come first. Examples:
- low submission rate → workload & deadlines;
- falling activity → routine and motivation;
- low scores → understanding of material.

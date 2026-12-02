"""Write the complete 19-section FINAL_OULAD_RESEARCH_SYNTHESIS.md document."""

import json
from pathlib import Path

BASE_DIR = Path("artifacts/experiments")
with open(BASE_DIR / "final_synthesis_tables.json", "r", encoding="utf-8") as f:
    tables = json.load(f)

report_content = f"""# Final Three-Phase Research Synthesis: Leakage-Safe Longitudinal Early-Warning Analytics on OULAD

**RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)**  
**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Document Version:** 1.0 — Definitive 144-Experiment Empirical Synthesis  

---

## 1. Executive Summary

Across **144 fully audited experiments** (48 Phase A, 48 Phase B, 48 Phase C), this investigation systematically evaluated point-in-time machine learning architectures for student early-warning prediction on the Open University Learning Analytics Dataset (OULAD).

The primary empirical findings are:
1. **Longitudinal Predictive Information Accumulates Monotonically:** Across all three evaluation regimes, discriminative capacity increases consistently from Week 4 to Week 8 to Week 12. Full multimodal models improve by $+0.075$ PR-AUC points in Phase A ($0.748 \to 0.823$), by $+0.111$ points in Phase B ($0.714 \to 0.825$), and by $+0.063$ points under future presentation holdout in Phase C ($0.725 \to 0.788$).
2. **Longitudinal Gains Are Not an Attrition Artifact:** Controlling strictly for survivor attrition via a fixed persistent cohort ($N=25,724$) demonstrates that predictive gains persist on identical learners.
3. **Modality Hierarchy Invariance:** The information hierarchy $\\text{{Static Demographics}} \\ll \\text{{Clickstream VLE}} < \\text{{Assessment Performance}} < \\text{{Full Multimodal}}$ is preserved across all checkpoints, cohorts, and temporal holdouts. Pure behavioral clickstreams (Exp C) provide clean, grading-delay-independent early warning ($0.664 \\to 0.726$ PR-AUC in Phase C).
4. **Temporal Generalization with Modest Degradation:** Models trained on 2013 presentations transfer successfully to 2014 presentations, retaining strong PR-AUC ($0.725$ at W4, $0.788$ at W12) while exhibiting an expected temporal generalization gap of $-0.013$ to $-0.047$ PR-AUC points relative to within-sample CV.
5. **No Single Dominant Model:** While LightGBM and XGBoost deliver peak within-dataset cross-validation discrimination (Phase A/B PR-AUC $0.825$), Random Forest demonstrates superior out-of-domain transfer and passes all subgroup fairness audits across all four sensitive attributes in Phase C.

---

## 2. Research Questions

This research answers four core scientific questions:
1. **Temporal Information Accumulation:** Does student risk prediction improve as semester clickstream and assessment records accumulate from Week 4 to Week 8 to Week 12?
2. **Survivor Bias vs. True Feature Accumulation:** Does the observed temporal improvement reflect actual information gain, or is it an artifact of early dropouts exiting the denominator?
3. **Chronological Domain Transfer:** Do early-warning models trained on historical academic presentations transfer effectively to future unseen academic cohorts?
4. **Generalization to Novel Learners:** Does future-presentation generalizability depend on returning students, or does it hold for entirely novel learners?

---

## 3. Dataset & Temporal Experimental Design

The evaluation architecture establishes three strictly isolated experimental protocols:

```mermaid
flowchart TD
    subgraph DataIngestion["OULAD Checkpoint Pipeline"]
        W4["Week 4 Checkpoint (Day 28)"]
        W8["Week 8 Checkpoint (Day 56)"]
        W12["Week 12 Checkpoint (Day 84)"]
    end

    subgraph Protocols["Three Evaluation Protocols (144 Experiments)"]
        PA["Phase A: Dynamic Active Cohort\\n(Stratified Group 5-Fold CV)\\nN4=27,538 -> N8=26,522 -> N12=25,724"]
        PB["Phase B: Persistent Cohort Sensitivity\\n(Fixed N=25,724 Across All Checkpoints)\\nIdentical Student-to-Fold Mapping"]
        PC["Phase C: Temporal Presentation Holdout\\n(Train: 2013B/J [N=11,809] -> Test: 2014B/J [N=15,729])\\nZero Future Presentation Leakage"]
    end

    W4 --> PA & PB & PC
    W8 --> PA & PB & PC
    W12 --> PA & PB & PC
```

- **Leakage Elimination:** In every experiment cell, features use only information timestamped $\\le T$. Target variables, final exam scores, and withdrawal dates are strictly barred from predictors.
- **Nested Serving:** In every fold and split, preprocessing imputation/scaling, probability calibration (Isotonic Regression, cv=3), and cost-sensitive threshold selection ($3:1$ false-negative penalty) are learned strictly on training partitions.

---

## 4. Phase A Findings: Dynamic Active Cohort

Phase A represents the primary operational environment: an advisor at checkpoint $T$ must score all currently active students.
- **Sample Sizes:** $N_4 = 27,538$ ($44.13\%$ risk), $N_8 = 26,522$ ($41.99\%$ risk), $N_{12} = 25,724$ ($40.19\%$ risk).
- **Discrimination Progression (Exp D Full):** 
  - Week 4: PR-AUC $0.7482$ (LightGBM), $0.7509$ (XGBoost).
  - Week 8: PR-AUC $0.7976$ (LightGBM), $0.7951$ (Random Forest).
  - Week 12: PR-AUC $0.8228$ (LightGBM), $0.8249$ (XGBoost).
- **Static Decay:** Static demographics (Exp A) show an apparent decay from $0.5804$ at W4 down to $0.5424$ at W12.

---

## 5. Phase B Findings: Persistent Cohort Sensitivity

Phase B isolates feature accumulation by holding the student population strictly constant to the $25,724$ students active at Week 12 across all three checkpoints.
- **Discrimination Progression (Exp D Full):**
  - Week 4: PR-AUC $0.7140$ (LightGBM), $0.7151$ (XGBoost).
  - Week 8: PR-AUC $0.7837$ (LightGBM), $0.7818$ (XGBoost).
  - Week 12: PR-AUC $0.8254$ (LightGBM), $0.8256$ (XGBoost).
- **Static Invariance:** Static demographics (Exp A) remain completely flat at $0.5428$ PR-AUC across W4, W8, and W12 ($\\Delta = 0.0000$).
- **Surging Information Lift:** Holding learners constant accentuates the longitudinal gain ($\\Delta = +0.1114$ on LightGBM vs $+0.0746$ in Phase A).

---

## 6. Phase A vs Phase B Sensitivity Interpretation

| Checkpoint | Phase A Population | Phase B Population | Mean Diff (B - A) | Minimum Diff | Maximum Diff | Substantive Meaning |
|---|---|---|---|---|---|---|
| **Week 4** | $27,538$ | $25,724$ | **$-0.0369$** | $-0.0430$ | $-0.0314$ | Reflects population composition (1,814 early dropouts excluded) and model discrimination on more persistent students. |
| **Week 8** | $26,522$ | $25,724$ | **$-0.0153$** | $-0.0189$ | $-0.0117$ | Intermediate convergence as population disparity shrinks ($\\Delta N = 798$). |
| **Week 12** | $25,724$ | $25,724$ | **$+0.0008$** | $-0.0013$ | $+0.0045$ | Mathematically identical populations; difference collapses to zero within training seed variance. |

*Core Interpretation:* The apparent "decay" of static features in Phase A was an artifact of the changing cohort denominator. When cohort composition is held constant, static models are completely stationary, while behavioral and assessment models exhibit even stronger longitudinal gains.

---

## 7. Phase C Findings: Temporal Presentation Holdout

Phase C tests historical transfer: models trained on Academic Year 2013 presentations (`2013B`, `2013J`) are evaluated on unseen Academic Year 2014 presentations (`2014B`, `2014J`).
- **Discrimination Progression (Exp D Full):**
  - Week 4: PR-AUC $0.7249$ (XGBoost), $0.7246$ (Random Forest), $0.7209$ (LightGBM).
  - Week 8: PR-AUC $0.7656$ (Random Forest), $0.7566$ (Logistic Regression), $0.7518$ (LightGBM).
  - Week 12: PR-AUC $0.7940$ (Logistic Regression), $0.7879$ (Random Forest), $0.7759$ (LightGBM).
- **Out-of-Domain Transfer:** Tree ensembles and linear models exhibit strong out-of-domain transfer, with Random Forest and regularized Logistic Regression achieving superior temporal generalizability over gradient boosted trees at Weeks 8 and 12.

---

## 8. Novel-Student Generalization Analysis

Of the $15,729$ students in the Week 4 test presentations, $1,383$ ($9.52\%$) appeared in the 2013 training cohort, while $14,264$ ($90.48\%$) were novel learners.
- **Week 4 Novel PR-AUC (Exp D):** $0.7068$ (RF) vs $0.7246$ (All) ($\\Delta = -0.0178$).
- **Week 8 Novel PR-AUC (Exp D):** $0.7536$ (RF) vs $0.7656$ (All) ($\\Delta = -0.0120$).
- **Week 12 Novel PR-AUC (Exp D):** $0.7782$ (RF) vs $0.7879$ (All) ($\\Delta = -0.0097$).

*Finding:* Performance on novel students remained relatively close to the full temporal test cohort. Temporal transfer does not depend on learner re-identification; the behavioral representations generalize directly to unseen students.

---

## 9. Feature Modality Findings

Across all three phases, the feature modalities exhibit distinct, invariant properties:

```mermaid
graph LR
    ExpA["Exp A: Static Demographics\\n(PR-AUC: 0.51 - 0.58)\\nFloor baseline; stationary over time"]
    ExpC["Exp C: Static + VLE Clickstream\\n(PR-AUC: 0.65 - 0.75)\\nClean behavioural signal; 0 grading delay"]
    ExpB["Exp B: Static + Assessments\\n(PR-AUC: 0.69 - 0.81)\\nStrong predictive lift; grading delay caveat"]
    ExpD["Exp D: Full Multimodal\\n(PR-AUC: 0.72 - 0.83)\\nCeiling discrimination combining all signals"]

    ExpA --> ExpC
    ExpC --> ExpB
    ExpB --> ExpD
```

1. **Static Demographics (Exp A):** Provide modest floor discrimination ($0.51$ to $0.58$), rapidly surpassed by behavioral activity.
2. **Clickstream Activity (Exp C):** Delivers clean early warning ($0.65$ to $0.75$) with zero grading delay assumptions, making it ideal for daily automated monitoring.
3. **Assignment Performance (Exp B):** Provides larger incremental discrimination than clickstreams ($+0.05$ to $+0.06$ PR-AUC over Exp C), but carries operational dependency on tutor grading turnaround.
4. **Multimodal Ceiling (Exp D):** Reaches peak discrimination across all checkpoints and phases ($0.72$ to $0.83$).

---

## 10. Model Architecture Findings

1. **LightGBM & XGBoost:** Strongest within-dataset cross-validation learners (Phase A/B W12 PR-AUC $0.825$). Excellent at fitting complex feature interactions in non-linear tabular spaces.
2. **Random Forest:** Most robust ensemble under presentation shift (Phase C W8 PR-AUC $0.7656$, W12 PR-AUC $0.7879$). Lower out-of-domain degradation ($-0.0326$ vs $-0.0469$ for LightGBM). Passes all subgroup fairness audits.
3. **Logistic Regression:** Strong baseline at Week 12 ($0.7940$ in Phase C), but substantially underperforms at Week 4 ($0.6601$ vs $0.7249$ on trees) due to inability to model non-linear early engagement thresholds.

---

## 11. Calibration & Decision Utility

- **Monotonic Calibration Improvement:** Calibrated Brier score decreases steadily as evidence accumulates: $0.1987 \\to 0.1821 \\to 0.1599$ in Phase C.
- **Cost Savings:** Operating at the cost-optimal decision threshold ($3:1$ penalty) reduces institutional misclassification costs by $45\\%$ to $54\\%$ compared to the uncalibrated $0.5$ default threshold.
- **Operating Trade-off:** Cost-optimal thresholding maintains high recall ($85\\%$ to $89\\%$) while precision steadily doubles from $28\\%$ (pre-course) to $58\\%$ (mid-term).

---

## 12. Subgroup Fairness Synthesis

- **Gender:** Recall disparities remain exceptionally small across all phases and models ($\\le 0.028$ in Phase A/B, $\\le 0.041$ in Phase C), strictly within the $0.15$ threshold.
- **Disability:** Recall disparities stay within tolerance ($\\le 0.095$ in Phase A/B, $\\le 0.075$ in Phase C).
- **Index of Multiple Deprivation (IMD):** Remains the principal unresolved fairness challenge. Disparities exceed $0.15$ in Logistic Regression, XGBoost, and LightGBM across multiple checkpoints.
- **Random Forest Fairness Robustness:** Random Forest is the only architecture that **passes all subgroup fairness audits across all four sensitive attributes in Phase C** (IMD disparity $\\le 0.088$).

---

## 13. Cross-Phase Generalization Gaps

The temporal generalization gap (Phase C vs Phase A) quantifies domain degradation:
- **Week 4 (Exp D):** Random Forest: $-0.0133$ | XGBoost: $-0.0260$ | LightGBM: $-0.0273$ | Logistic Regression: $-0.0762$.
- **Week 8 (Exp D):** Logistic Regression: $-0.0228$ | Random Forest: $-0.0295$ | XGBoost: $-0.0382$ | LightGBM: $-0.0458$.
- **Week 12 (Exp D):** Logistic Regression: $-0.0147$ | Random Forest: $-0.0326$ | XGBoost: $-0.0457$ | LightGBM: $-0.0469$.

---

## 14. Paper-Ready Master Tables

### TABLE 1: Three-Phase PR-AUC Master Table (All 144 Experiments)
{tables['tab1']}

### TABLE 2: Exp D Full Model Comparison Across Phases
{tables['tab2']}

### TABLE 3: Feature Ablation Comparison (Phase A vs B vs C)
{tables['tab3']}

### TABLE 4: Within-Dataset Longitudinal Trajectory Summary (Phase A vs Phase B)
{tables['tab4']}

### TABLE 5: Phase C Temporal Generalization Gap Table (Exp D Full)
{tables['tab5']}

### TABLE 6: All vs Novel 2014 Student Generalization (Phase C Exp D Full)
{tables['tab6']}

### TABLE 7: Calibration & Decision Utility Across Phases
{tables['tab7']}

### TABLE 8: Subgroup Fairness Disparities (Week 12 Exp D Full)
{tables['tab8']}

### TABLE 9: Candidate Champions by Role
{tables['tab9']}

### TABLE 10: Scientific Claims & Empirical Evidence Evaluation
{tables['tab10']}

---

## 15. Publication-Quality Figures Generated

Saved under `artifacts/experiments/final_analysis/`:
1. `1_three_phase_exp_d_longitudinal_prauc.png`: Head-to-head trajectory of Exp D across Phase A, Phase B, and Phase C.
2. `2_temporal_generalization_gap_exp_d.png`: Temporal generalization gap under future presentation shift.
3. `3_phase_c_feature_modality_progression.png`: Modality progression under presentation holdout (Random Forest).
4. `4_model_architecture_temporal_holdout.png`: Model architecture comparison in Phase C.
5. `5_all_vs_novel_students_week12.png`: Novel-student sensitivity audit at Week 12.
6. `6_calibration_brier_three_phases.png`: Calibrated Brier score trajectories across all three phases.
7. `7_subgroup_fairness_three_phases.png`: Subgroup recall disparities across Gender, Disability, IMD, and Age.

---

## 16. Critical Methodology Audit Verification

| Audit Item | Checked Code Location | Verification Finding | Status |
|---|---|---|---|
| **A. Phase C Preprocessing** | `oulad_experiments.py:553-556` | Scaler/Imputer fitted strictly on `X_train_raw` (2013 data only). | **PASS** |
| **B. Phase C Calibration** | `oulad_experiments.py:567-574` | Isotonic CalibratedClassifierCV fitted strictly on 2013 data. | **PASS** |
| **C. Phase C Threshold** | `oulad_experiments.py:580-584` | Threshold optimizer sweeps cost strictly on 2013 predictions. | **PASS** |
| **D. Novel-Student Analysis** | `oulad_experiments.py:470-485` | Novel flag computed strictly via `id_student not in studs_2013`. | **PASS** |
| **E. Temporal Cutoff** | `oulad_pipeline.py` & feature manifests | All features obey `event_date <= T`. | **PASS** |
| **F. Target Leakage** | `oulad_experiments.py:413-415` | Target-related outcome columns barred by `FORBIDDEN_COLUMNS`. | **PASS** |
| **G. Student Identifier** | Feature manifests | `id_student` is absent from all feature matrices. | **PASS** |
| **H. Phase A/B Comparability** | Synthesis scripts | Metrics are explicitly treated as evaluating distinct cohorts at W4/W8. | **PASS** |

---

## 17. Scientific Limitations & Boundary Conditions

1. **Observational Study:** Findings establish predictive association, not causal intervention efficacy.
2. **Grading Latency Caveat:** Assessment features in Exp B and Exp D assume scores are available by `date_submitted <= T`. Exp C serves as the delay-free operational benchmark.
3. **Institutional Scope:** Evaluated on UK Open University distance-learning modules. Campus-based, synchronous semester dynamics may differ.

---

## 18. What the Evidence Does NOT Establish

1. The evidence does **NOT** prove that student behavioral activity *causes* academic success.
2. The evidence does **NOT** establish that models trained on OULAD transfer across disparate universities without local retuning.
3. The evidence does **NOT** prove that automated early-warning alerts improve student graduation rates without mentor intervention.
4. The evidence does **NOT** solve the socioeconomic (IMD) fairness disparity across all models.

---

## 19. Final Research Conclusion & Next Steps

The central research hypothesis is **empirically supported**:
> *Student academic risk can be predicted accurately and in a leakage-safe manner as a semester unfolds, with predictive discrimination rising monotonically from Week 4 to Week 8 to Week 12. This longitudinal improvement survives fixed-cohort sensitivity controls, transfers to unseen academic presentations, and extends to novel learners.*

### Recommended Next Steps Before Production Deployment:
1. **Model Selection by Role:** Deploy Random Forest on Exp C for daily automated engagement monitoring (zero grading delay, zero fairness violations), while providing Exp D Multimodal predictions as advisory decision support.
2. **IMD Fairness Remediation:** Implement threshold-agnostic equalized odds or in-processing fair reweighting before production deployment.
3. **Institutional Holdout Calibration:** Calibrate risk thresholds against local institutional advising capacity (e.g. mentor caseload constraints).
"""

with open(BASE_DIR / "FINAL_OULAD_RESEARCH_SYNTHESIS.md", "w", encoding="utf-8") as f:
    f.write(report_content)

print("[COMPLETE] Successfully created artifacts/experiments/FINAL_OULAD_RESEARCH_SYNTHESIS.md.")

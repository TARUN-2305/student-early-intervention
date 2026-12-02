# OULAD Experiment Visualisation Assets for Presentation

**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Package Directory:** `OULAD_Slide_Assets/`  
**Archive:** `OULAD_Training_Visuals_For_PPT.zip`  
**Contact Sheet:** [`OULAD_Visuals_Contact_Sheet.png`](file:///c:/Users/tarun/Downloads/files/OULAD_Slide_Assets/OULAD_Visuals_Contact_Sheet.png)  

---

## 1. Directory Structure & Summary of Assets

This package contains **21 high-resolution research figures and system screenshots** organized into presentation-ready categories:

```text
OULAD_Slide_Assets/
├── 01_Dataset_Exploration/       (Documented: original data distributions maintained as verified tables)
├── 02_Temporal_Analysis/         (8 figures: longitudinal PR-AUC, gains, and modality progressions)
├── 03_Model_Evaluation/          (7 figures: model comparisons, calibration Brier, and reliability curves)
├── 04_SHAP_Explainability/       (Documented: SHAP feature rankings maintained as structured attributions)
├── 05_Fairness_Analysis/         (3 figures: subgroup recall disparities across Gender, Disability, IMD, Age)
├── 06_Pipeline_and_Dashboard/    (3 assets: live Faculty Dashboard, Student Advisory View, and RVCE logo)
├── OULAD_Visuals_Contact_Sheet.png (Visual thumbnail gallery of all 21 packaged assets)
└── README.md                     (This slide-by-slide asset guide)
```

---

## 2. Visualisation Catalog & Slide Recommendations

### Category 02: Temporal Analysis (8 Figures)

| Image Filename | Original Source Path | What It Represents | Checkpoint / Scope | Key Metric / Finding | Recommended Presentation Slide |
|---|---|---|---|---|---|
| `temporal_three_phase_exp_d_longitudinal_prauc.png` | `artifacts/experiments/final_analysis/1_three_phase_exp_d_longitudinal_prauc.png` | Longitudinal PR-AUC progression of Multimodal Exp D across Phase A, B, and C side-by-side. | W4, W8, W12 | Monotonic increase in all 3 evaluation regimes ($0.748 \to 0.823$ in A; $0.714 \to 0.825$ in B; $0.725 \to 0.788$ in C). | **Core Findings Slide:** "Predictive Information Accumulates Monotonically Across Time" |
| `temporal_generalization_gap_exp_d.png` | `artifacts/experiments/final_analysis/2_temporal_generalization_gap_exp_d.png` | Temporal generalization degradation ($\Delta = \text{Phase C} - \text{Phase A}$) across LR, RF, XGB, LGBM. | W4, W8, W12 | Random Forest exhibits lowest temporal degradation at Week 12 ($-0.0326$) vs LightGBM ($-0.0469$). | **Temporal Generalization Slide:** "Out-of-Domain Transfer Gap to Future Academic Years" |
| `temporal_phase_c_feature_modality_progression.png` | `artifacts/experiments/final_analysis/3_phase_c_feature_modality_progression.png` | Feature modality hierarchy under presentation holdout (Random Forest on 2014 cohorts). | W4, W8, W12 | Demonstrates $\text{Static} (0.51-0.55) \ll \text{VLE} (0.66-0.73) < \text{Assess} (0.69-0.77) < \text{Full} (0.72-0.79)$. Pure VLE is free of grading delay. | **Feature Engineering Slide:** "Behavioral VLE Telemetry vs. Graded Assessments" |
| `temporal_dynamic_vs_persistent_exp_d_prauc.png` | `artifacts/experiments/phase_ab_analysis/1_exp_d_longitudinal_prauc.png` | Side-by-side PR-AUC comparison between Dynamic Active ($27.5\text{K} \to 25.7\text{K}$) and Persistent ($25.7\text{K}$) cohorts. | W4, W8, W12 | Proves predictive lift is even larger on persistent students ($+0.1114$ gain). | **Sensitivity Analysis Slide:** "Controlling for Survivor Attrition Bias" |
| `temporal_feature_sets_trajectories_lgbm.png` | `artifacts/experiments/phase_ab_analysis/2_feature_sets_longitudinal_prauc.png` | 4-panel modality trajectories comparing Phase A vs Phase B on LightGBM. | W4, W8, W12 | Static demographics are completely flat in Phase B ($\Delta = 0.0000$, PR-AUC $0.5428$), proving static decay in Phase A was an artifact. | **Methodological Breakthrough Slide:** "The Static Invariance Proof" |
| `temporal_longitudinal_gain_delta_w12_w4.png` | `artifacts/experiments/phase_ab_analysis/3_longitudinal_gain_delta_w12_w4.png` | Bar chart of net longitudinal gains $\Delta(\text{W12}-\text{W4})$ across all 16 configurations. | $\Delta(\text{W12}-\text{W4})$ | Gains are positive for all models with behavioral/assessment data ($+0.07$ to $+0.12$ PR-AUC). | **Comparative Gains Slide:** "Quantifying Semester-Long Information Accumulation" |
| `temporal_phase_a_prauc_evolution_by_modality.png` | `artifacts/experiments/phase_a_analysis/1_prauc_vs_checkpoint_feature_sets.png` | Primary operational PR-AUC evolution by modality averaged across models. | W4, W8, W12 | Rapid separation of behavioral signals from static background by Day 28 (Week 4). | **Phase A Results Overview:** "Primary Longitudinal Group CV Trajectory" |
| `temporal_phase_a_feature_ablation_bars.png` | `artifacts/experiments/phase_a_analysis/3_feature_ablation_incremental_bars.png` | Clustered bar chart of mean PR-AUC across checkpoints for Exp A, B, C, D with values. | W4, W8, W12 | Week 4: $0.579 \to 0.743$; Week 12: $0.542 \to 0.819$ (multimodal ceiling). | **Ablation Study Slide:** "Incremental Value of Feature Modalities" |

---

### Category 03: Model Evaluation (7 Figures)

| Image Filename | Original Source Path | What It Represents | Checkpoint / Scope | Key Metric / Finding | Recommended Presentation Slide |
|---|---|---|---|---|---|
| `model_eval_temporal_holdout_architectures.png` | `artifacts/experiments/final_analysis/4_model_architecture_temporal_holdout.png` | Model architecture comparison under future presentation holdout (Phase C Exp D). | W4, W8, W12 | Random Forest achieves superior generalizability at W8 ($0.7656$) and W12 ($0.7879$) over boosted trees. | **Model Selection Slide:** "Why Random Forest Outperformed Boosted Trees on Domain Shift" |
| `model_eval_novel_vs_all_students_week12.png` | `artifacts/experiments/final_analysis/5_all_vs_novel_students_week12.png` | Sensitivity bar chart comparing all 2014 students ($N=14,590$) vs novel 2014 learners ($N=13,412$). | Week 12 | Novel learner PR-AUC drops by $< 0.01$ points ($0.7782$ on RF), proving representations generalize to unseen learners. | **Generalization Proof Slide:** "Performance on Completely Novel Learners" |
| `model_eval_calibration_brier_three_phases.png` | `artifacts/experiments/final_analysis/6_calibration_brier_three_phases.png` | Calibrated Brier score trajectory across Phase A, B, and C for all 4 models. | W4, W8, W12 | Brier error decreases monotonically from $\approx 0.20$ (W4) to $\approx 0.15-0.16$ (W12). Lower is better. | **Probability Calibration Slide:** "Calibration Quality & Probability Reliability" |
| `model_eval_phase_ab_brier_trajectory.png` | `artifacts/experiments/phase_ab_analysis/4_calibration_brier_trajectory.png` | Calibrated Brier score comparison between Dynamic Active and Persistent cohorts. | W4, W8, W12 | Persistent cohort demonstrates lower Brier score across all checkpoints. | **Sensitivity Calibration Slide:** "Probability Calibration Under Fixed Cohort" |
| `model_eval_phase_a_model_ladder_trajectory.png` | `artifacts/experiments/phase_a_analysis/2_model_ladder_longitudinal_trajectory.png` | Model ladder comparison across checkpoints for Exp D Full in Phase A. | W4, W8, W12 | Tree ensembles consistently outperform linear models by $+0.02$ to $+0.03$ PR-AUC points. | **Model Ladder Slide:** "Linear vs. Ensemble Performance Ladder" |
| `model_eval_phase_a_calibrated_brier_trajectory.png` | `artifacts/experiments/phase_a_analysis/4_calibrated_brier_trajectory.png` | Calibrated Brier score trajectory by feature set in Phase A. | W4, W8, W12 | Exp D achieves lowest Brier error ($0.154$ at Week 12). | **Risk Calibration Slide:** "Minimizing Squared Probability Error" |
| `model_eval_phase_a_reliability_curves_xgboost.png` | `artifacts/experiments/phase_a_analysis/5_calibration_reliability_curves.png` | Calibration reliability curves for Multimodal XGBoost across W4, W8, W12 against diagonal. | W4, W8, W12 | Points adhere tightly to diagonal, confirming predicted risk matches empirical failure frequency. | **Reliability Curves Slide:** "Empirical Verification of Probability Calibration" |

---

### Category 05: Fairness Analysis (3 Figures)

| Image Filename | Original Source Path | What It Represents | Checkpoint / Scope | Key Metric / Finding | Recommended Presentation Slide |
|---|---|---|---|---|---|
| `fairness_three_phases_subgroup_disparities.png` | `artifacts/experiments/final_analysis/7_subgroup_fairness_three_phases.png` | Subgroup recall disparities for Gender, Disability, IMD Band, and Age across Phases A, B, C (LGBM vs RF). | Week 12 | Gender & Disability meet criteria ($<0.05$). Random Forest passes IMD in Phase C ($0.081$), while LightGBM exceeds $0.15$. | **Fairness & Ethics Slide:** "Subgroup Parity & Socioeconomic Fairness Audits" |
| `fairness_phase_ab_disparities_comparison.png` | `artifacts/experiments/phase_ab_analysis/5_fairness_disparities_comparison.png` | Subgroup recall disparities at Week 4 and Week 12 comparing Phase A vs Phase B on LightGBM. | W4 & W12 | IMD disparities narrow as the semester progresses from W4 ($0.32$) to W12 ($0.27$). | **Longitudinal Fairness Slide:** "Fairness Trajectory as Evidence Accumulates" |
| `fairness_phase_a_subgroup_recall_disparities.png` | `artifacts/experiments/phase_a_analysis/6_fairness_subgroup_recall_disparities.png` | Bar chart of recall disparities for Gender, Disability, IMD Band, and Age across checkpoints in Phase A. | W4, W8, W12 | Gender parity is consistently preserved ($<0.02$); IMD is the principal ethical challenge. | **Standing Audit Slide:** "Standing Fairness Evaluation Protocol" |

---

### Category 06: Pipeline and Dashboard (3 Assets)

| Image Filename | Original Source Path | What It Represents | Recommended Presentation Slide |
|---|---|---|---|
| `dashboard_faculty_advisor_cohort_roster.png` | `../127.0.0.1_8000_.png` | Full-page live screenshot of the **Faculty Advisor Dashboard** (`localhost:8000`), displaying summary triage cards and student risk roster with TreeSHAP tags. | **System Architecture / Live Demo Slide:** "Faculty Advisor Cohort Triage Portal" |
| `dashboard_student_advisory_profile.png` | `../127.0.0.1_8000_student_STD-1000.png` | Full-page live screenshot of the **Student Advisory Profile** (`localhost:8000/student/STD-1000`), displaying calibrated risk tier, actionable counterfactual goals, and NPTEL course modules. | **Student Experience / XAI Slide:** "Supportive Student Diagnostic & Actionable Goals" |
| `institutional_rvce_college_logo.png` | `../rv logo.png` | High-resolution official emblem of RV College of Engineering (RVCE). | **Title & Closing Slides:** Institutional affiliation and CoE branding |

---

## 3. Categories with Expected Plots Maintained as Structured Data

In accordance with academic integrity guidelines, no figures were fabricated. The following visualisations were maintained in structured data formats rather than pre-rendered standalone PNGs:
- **`01_Dataset_Exploration/`:** Raw OULAD distributions (outcome breakdown: $44.1\%$ risk at W4; 10.65M click frequency across 7 modules) were tracked and verified in tabular format (`docs/OULAD_VALIDATION.md` and `docs/OULAD_FEATURE_CATALOG.md`).
- **`04_SHAP_Explainability/`:** Feature attribution rankings and local SHAP factor values were generated dynamically at runtime (`src/explainability/shap_engine.py`) and recorded in experiment JSON results rather than static matplotlib waterfall exports.

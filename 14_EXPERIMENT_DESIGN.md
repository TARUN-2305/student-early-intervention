# 14 — Experiment Design

## 1. Overall experimental framework

**Dataset split** (per `12`): grouped by student (never the same student in both train and test), and temporal where the dataset supports it (OULAD: split by course presentation/time period; dropout dataset: respect the semester-1/semester-2 checkpoint structure). Recommended default split ratio: 70% train / 15% validation / 15% test, with validation used for threshold selection and calibration fitting, and the test set touched only for final reported numbers.

**Cross-validation:** Stratified (preserve class balance) + grouped (by student) K-fold, K=5 as a reasonable default given dataset sizes here. Use CV for hyperparameter tuning and model comparison; reserve the held-out test set for the final, one-time reported numbers per experiment stage.

**Hyperparameter tuning:** Grid or randomized search over a modest, clearly-documented space per model (don't over-invest tuning time on models you've already decided are secondary per `06`); tune inside the CV loop, never on the test set.

**Feature selection:** Start with the full justified schema (`03`); use permutation importance and SHAP global importance (`08`) as the primary feature-selection signal, cross-checked against each other; drop features only with a stated reason (near-zero importance across multiple models, or a leakage concern per `12`), not by blind automated selection.

**Imbalance handling:** Given every Tier-A dataset has documented class imbalance (`03`), apply class weighting (`class_weight='balanced'` / `scale_pos_weight`) as the default first approach — simpler and more defensible than synthetic oversampling (e.g., SMOTE) for a dataset this size and this sensitive (synthetic student records are a stranger thing to explain to a non-ML reviewer than a re-weighted loss function); consider SMOTE only as a documented, explicitly-flagged secondary comparison, not the default.

**Calibration:** Applied post-hoc on the validation set only (never test), per `12` novelty candidate #2 — Platt scaling or isotonic regression, evaluated via reliability diagrams and Brier score.

## 2. Models per stage (recap of the ladder in `06`)

**Baseline:** Logistic Regression, Decision Tree.
**Advanced/strong classical:** Random Forest, XGBoost, LightGBM (+ SVM on the smaller UCI datasets).
**Optional experimental:** TabNet on OULAD (one clean comparison run); LSTM/GRU or conformal prediction if the corresponding novelty candidate (`11`) is pursued.

## 3. Primary metrics (recap of `07`)

PR-AUC, Brier score/reliability curve, recall at the chosen cost-sensitive operating threshold — reported per checkpoint, not just once at the end. Accuracy and ROC-AUC reported as secondary context.

## 4. The staged experiment sequence

Adapted from the brief's suggested 8-experiment structure, made dataset-honest (not every dataset has "attendance" as a distinct field — the stages below use the general feature-category language from the schema in `03`, mapped to whichever fields your chosen dataset actually has):

| # | Stage | What's added | What it's meant to show |
|---|---|---|---|
| **1** | Basic/enrollment features only | Demographics, prior qualification, enrollment-time academic path | Floor performance — how much can be predicted before the semester even starts (useful context, not the headline result) |
| **2** | + first-checkpoint academic performance | IA1-equivalent marks / semester-1 approved units | The first genuinely "early" useful signal |
| **3** | + behavioral/engagement features | VLE activity (OULAD) or `raisedhands`/`VisITedResources`-style behavioral features (xAPI) | Tests the field's own documented finding (Amrieh et al., 2016 — up to 29% accuracy gain from behavioral features, `04`) on your own setup |
| **4** | + temporal/trend features | Rolling averages, week-over-week deltas (OULAD only) | Directly tests novelty candidate #1 (`11`) and the counter-finding it should be checked against (row 17 in `04`) |
| **5** | + ensemble comparison | Random Forest vs. XGBoost vs. LightGBM head-to-head on the Stage 4 feature set | The model-comparison table the brief explicitly asked for |
| **6** | + calibration | Isotonic/Platt calibration applied to the Stage 5 winner | Novelty candidate #2 — report reliability diagrams before/after |
| **7** | + XAI layer | SHAP (global + local) + counterfactual generation on the calibrated Stage 6 model | Novelty candidate #3; no new predictive numbers, but faithfulness/coverage checks (`08`) |
| **8** | + recommendation system | RAG-grounded recommendation module wired to Stage 7's output | Novelty candidate #4; evaluated via the faithfulness audit in `10` |

**Which of these actually provide useful conclusions?** Stages 1–2 are necessary scaffolding, not headline results — report them briefly as context. Stages 3, 4, and 6 are where the genuinely useful, citable conclusions live (behavioral-feature value, temporal-vs-static finding, calibration improvement) and deserve the most space in your technical report. Stage 5 is expected/table-stakes (a model comparison is required by the brief, but "XGBoost beat Logistic Regression" alone is not a novel finding — treat it as necessary due diligence, not a headline). Stages 7–8 are where the XAI/recommendation novelty claims get demonstrated, and should be evaluated qualitatively/via the faithfulness metrics rather than expecting a predictive-accuracy number to move.

## 5. Subgroup fairness reporting (cross-cutting, not a separate stage)

At Stages 5–6 specifically (once you have a chosen, calibrated model), add the subgroup breakdown from `13`/`11` candidate #5 — recall and calibration by gender/displaced-status/age-band (whichever sensitive attributes your chosen dataset documents) — as a standing part of the reporting template for every subsequent stage, not a one-off afterthought.

## 6. What NOT to do

- Don't tune hyperparameters on the test set, ever, even "just to check."
- Don't report only the metric that makes your best model look best — report the full bundle (`07`) at every stage, consistently, so stages are genuinely comparable to each other.
- Don't skip Stage 1–2 "because they're boring" — the incremental-value story (how much does each added feature category actually buy you) is a bigger part of your research contribution than the final number, and it only works if every stage is reported on the same held-out set with the same metrics.

---
*Next: `15_ABLATION_STUDIES.md` — the specific ablations that sharpen Stages 3–4 above into clean, individually-defensible claims.*

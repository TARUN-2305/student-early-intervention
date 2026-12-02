import pandas as pd

df = pd.read_csv("artifacts/experiments/phase_a_master_results.csv")

with open("artifacts/experiments/phase_a_master_results.md", "w", encoding="utf-8") as f:
    f.write("# OULAD Phase A Primary Results: Master Tables (5-Fold Stratified Group CV)\n\n")
    f.write("**Evaluation Protocol:** Dynamic Active Cohort, Stratified GroupKFold (K=5) grouped by `id_student`.\n\n")
    f.write("**Decision Policy:** Cost-sensitive ratio C_FN:C_FP = 3.0:1.0, threshold optimized out-of-fold.\n\n")
    f.write("**Calibration:** Post-hoc Isotonic Regression (CalibratedClassifierCV with cv=3 on inner training folds).\n\n")
    f.write("---\n\n")

    for ck in ["week_4", "week_8", "week_12"]:
        t_days = 28 if ck == "week_4" else (56 if ck == "week_8" else 84)
        f.write(f"## Checkpoint: {ck.upper()} (T = {t_days} days)\n\n")
        sub = df[df["checkpoint"] == ck].copy()

        cols = [
            "feature_set",
            "model_name",
            "mean_pr_auc",
            "std_pr_auc",
            "mean_roc_auc",
            "mean_brier_calibrated",
            "ece_calibrated",
            "mean_recall",
            "mean_precision",
            "mean_f2",
            "mean_threshold",
            "cost_reduction_pct",
            "any_fairness_violation",
        ]
        sub_view = sub[cols].copy()
        sub_view.columns = [
            "Feature Set",
            "Model",
            "PR-AUC",
            "Std PR",
            "ROC-AUC",
            "Cal Brier",
            "ECE",
            "Recall",
            "Precision",
            "F2",
            "Threshold",
            "Cost Red %",
            "Fairness Viol",
        ]

        f.write(sub_view.to_markdown(index=False))
        f.write("\n\n---\n\n")

print("Generated artifacts/experiments/phase_a_master_results.md successfully.")

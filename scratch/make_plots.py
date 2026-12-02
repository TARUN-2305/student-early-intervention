import os
import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

out_dir = Path("artifacts/experiments/phase_a_analysis")
out_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv("artifacts/experiments/phase_a_master_results.csv")

# Set style
sns.set_theme(style="whitegrid", font_scale=1.1)

# Plot 1: PR-AUC vs Checkpoint for each Feature Set (mean across models)
plt.figure(figsize=(9, 6))
fs_names = {
    "exp_a_static": "Exp A: Static Demographics (10 feats)",
    "exp_b_static_assessment": "Exp B: Static + Assessment (18 feats)",
    "exp_c_static_vle": "Exp C: Static + VLE (27 feats)",
    "exp_d_full": "Exp D: Full Multimodal (35 feats)",
}
colors = {
    "exp_a_static": "#7f7f7f",
    "exp_b_static_assessment": "#2ca02c",
    "exp_c_static_vle": "#1f77b4",
    "exp_d_full": "#d62728",
}
markers = {"exp_a_static": "o", "exp_b_static_assessment": "s", "exp_c_static_vle": "^", "exp_d_full": "D"}

ck_map = {"week_4": 4, "week_8": 8, "week_12": 12}

for fs, label in fs_names.items():
    sub = df[df["feature_set"] == fs].groupby("checkpoint", as_index=False)["mean_pr_auc"].mean()
    sub["week_num"] = sub["checkpoint"].map(ck_map)
    sub = sub.sort_values("week_num")
    plt.plot(sub["week_num"], sub["mean_pr_auc"], marker=markers[fs], color=colors[fs], linewidth=2.5, markersize=8, label=label)

plt.title("Predictive Performance Evolution by Feature Modality (Phase A Group CV)", fontsize=13, fontweight="bold", pad=12)
plt.xlabel("Semester Checkpoint (Weeks elapsed)", fontsize=12)
plt.ylabel("Mean PR-AUC (5-Fold Out-of-Fold)", fontsize=12)
plt.xticks([4, 8, 12], ["Week 4 (T=28)", "Week 8 (T=56)", "Week 12 (T=84)"])
plt.ylim(0.50, 0.85)
plt.legend(frameon=True, loc="lower right")
plt.tight_layout()
p1 = out_dir / "1_prauc_vs_checkpoint_feature_sets.png"
plt.savefig(p1, dpi=300)
plt.close()
print("Saved:", p1)

# Plot 2: PR-AUC vs Checkpoint for the Strongest Models (Exp D: Full)
plt.figure(figsize=(9, 6))
sub_d = df[df["feature_set"] == "exp_d_full"].copy()
sub_d["week_num"] = sub_d["checkpoint"].map(ck_map)
m_colors = {"logistic_regression": "#ff7f0e", "random_forest": "#2ca02c", "xgboost": "#9467bd", "lightgbm": "#d62728"}
m_labels = {"logistic_regression": "Logistic Regression", "random_forest": "Random Forest", "xgboost": "XGBoost", "lightgbm": "LightGBM"}

for m in ["logistic_regression", "random_forest", "xgboost", "lightgbm"]:
    m_sub = sub_d[sub_d["model_name"] == m].sort_values("week_num")
    plt.plot(m_sub["week_num"], m_sub["mean_pr_auc"], marker="o", linewidth=2.2, markersize=8, color=m_colors[m], label=m_labels[m])

plt.title("Model Ladder Comparison across Checkpoints (Exp D: Full Multimodal)", fontsize=13, fontweight="bold", pad=12)
plt.xlabel("Semester Checkpoint (Weeks elapsed)", fontsize=12)
plt.ylabel("Mean PR-AUC", fontsize=12)
plt.xticks([4, 8, 12], ["Week 4 (T=28)", "Week 8 (T=56)", "Week 12 (T=84)"])
plt.ylim(0.70, 0.85)
plt.legend(frameon=True, loc="lower right")
plt.tight_layout()
p2 = out_dir / "2_model_ladder_longitudinal_trajectory.png"
plt.savefig(p2, dpi=300)
plt.close()
print("Saved:", p2)

# Plot 3: Feature Ablation Incremental Contribution Bar Chart
piv_mean = df.groupby(["checkpoint", "feature_set"])["mean_pr_auc"].mean().unstack()[["exp_a_static", "exp_b_static_assessment", "exp_c_static_vle", "exp_d_full"]]
piv_mean = piv_mean.loc[["week_4", "week_8", "week_12"]]
piv_mean.index = ["Week 4", "Week 8", "Week 12"]
piv_mean.columns = ["Exp A: Static", "Exp B: +Assess", "Exp C: +VLE", "Exp D: Full"]

ax = piv_mean.plot(kind="bar", figsize=(10, 6), width=0.75, colormap="Blues_r", edgecolor="black", alpha=0.9)
plt.title("Incremental Feature Ablation by Checkpoint (Mean PR-AUC across Models)", fontsize=13, fontweight="bold", pad=12)
plt.ylabel("Mean PR-AUC", fontsize=12)
plt.xlabel("Semester Checkpoint", fontsize=12)
plt.ylim(0.45, 0.88)
plt.xticks(rotation=0)
plt.legend(title="Feature Set", frameon=True, loc="upper left")
for p in ax.patches:
    ax.annotate(f"{p.get_height():.3f}", (p.get_x() + p.get_width() / 2., p.get_height()),
                ha="center", va="center", xytext=(0, 7), textcoords="offset points", fontsize=9)
plt.tight_layout()
p3 = out_dir / "3_feature_ablation_incremental_bars.png"
plt.savefig(p3, dpi=300)
plt.close()
print("Saved:", p3)

# Plot 4: Calibrated Brier Score Comparison (Lower is Better)
plt.figure(figsize=(9, 6))
for fs, label in fs_names.items():
    sub = df[df["feature_set"] == fs].groupby("checkpoint", as_index=False)["mean_brier_calibrated"].mean()
    sub["week_num"] = sub["checkpoint"].map(ck_map)
    sub = sub.sort_values("week_num")
    plt.plot(sub["week_num"], sub["mean_brier_calibrated"], marker=markers[fs], color=colors[fs], linewidth=2.5, markersize=8, label=label)

plt.title("Probability Calibration Quality across Checkpoints (Calibrated Brier Score)", fontsize=13, fontweight="bold", pad=12)
plt.xlabel("Semester Checkpoint", fontsize=12)
plt.ylabel("Calibrated Brier Score (Lower is Better)", fontsize=12)
plt.xticks([4, 8, 12], ["Week 4 (T=28)", "Week 8 (T=56)", "Week 12 (T=84)"])
plt.ylim(0.14, 0.25)
plt.legend(frameon=True, loc="upper right")
plt.tight_layout()
p4 = out_dir / "4_calibrated_brier_trajectory.png"
plt.savefig(p4, dpi=300)
plt.close()
print("Saved:", p4)

# Plot 5: Calibration Reliability Curves for Week 4, 8, 12 Champion (Exp D XGBoost)
plt.figure(figsize=(8, 7))
plt.plot([0, 1], [0, 1], "k--", label="Perfect Calibration")

for ck, c_col in [("week_4", "#1f77b4"), ("week_8", "#2ca02c"), ("week_12", "#d62728")]:
    curves_file = Path(f"artifacts/experiments/group_cv/active/{ck}/exp_d_full/xgboost/calibration_and_threshold_curves.json")
    if curves_file.exists():
        with open(curves_file, "r") as f:
            cd = json.load(f)
        all_pred = [f["calibration_curve"]["prob_pred"] for f in cd["folds"]]
        all_true = [f["calibration_curve"]["prob_true"] for f in cd["folds"]]
        m_pred = np.mean(all_pred, axis=0)
        m_true = np.mean(all_true, axis=0)
        lbl = "Exp D XGBoost (" + ck.replace("_", " ").title() + ")"
        plt.plot(m_pred, m_true, marker="s", linewidth=2.2, color=c_col, label=lbl)

plt.title("Reliability Diagrams for Multimodal XGBoost across Checkpoints", fontsize=13, fontweight="bold", pad=12)
plt.xlabel("Mean Predicted Calibrated Risk Probability", fontsize=12)
plt.ylabel("Observed Fraction of Positives (At-Risk)", fontsize=12)
plt.xlim(0.0, 1.0)
plt.ylim(0.0, 1.0)
plt.legend(frameon=True, loc="upper left")
plt.tight_layout()
p5 = out_dir / "5_calibration_reliability_curves.png"
plt.savefig(p5, dpi=300)
plt.close()
print("Saved:", p5)

# Plot 6: Subgroup Recall Disparities (Fairness Audit)
plt.figure(figsize=(10, 6))
fair_df = df[df["feature_set"] == "exp_d_full"].groupby("checkpoint")[["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]].mean()
fair_df = fair_df.loc[["week_4", "week_8", "week_12"]]
fair_df.index = ["Week 4", "Week 8", "Week 12"]
fair_df.columns = ["Gender", "Disability", "IMD Band (Deprivation)", "Age Band"]

ax = fair_df.plot(kind="bar", figsize=(10, 6), width=0.7, colormap="Set2", edgecolor="black", alpha=0.9)
plt.axhline(0.15, color="red", linestyle="--", linewidth=2, label="Fairness Violation Threshold (0.15)")
plt.title("Subgroup Recall Disparity Audit (Exp D Full Multimodal across Checkpoints)", fontsize=13, fontweight="bold", pad=12)
plt.ylabel("Max Recall Disparity (Max - Min Recall across Groups)", fontsize=12)
plt.xlabel("Semester Checkpoint", fontsize=12)
plt.ylim(0.0, 0.45)
plt.xticks(rotation=0)
plt.legend(frameon=True, loc="upper right")
plt.tight_layout()
p6 = out_dir / "6_fairness_subgroup_recall_disparities.png"
plt.savefig(p6, dpi=300)
plt.close()
print("Saved:", p6)

print("All 6 publication-grade figures successfully generated!")

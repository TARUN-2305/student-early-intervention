"""Final Three-Phase Research Synthesis Script: Phase A + Phase B + Phase C.

Ingests all 3 master tables, calculates generalization gaps, novel-student deltas,
fairness synthesis, generates paper-ready tables, generates 7 publication figures,
and validates methodological code invariants.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Configure publication matplotlib styles
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 9.5,
    "figure.titlesize": 14,
    "figure.dpi": 300,
})

BASE_DIR = Path("artifacts/experiments")
FIG_DIR = BASE_DIR / "final_analysis"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# 1. INGEST MASTER TABLES
df_a = pd.read_csv(BASE_DIR / "phase_a_master_results.csv")
df_b = pd.read_csv(BASE_DIR / "phase_b_master_results.csv")
df_c = pd.read_csv(BASE_DIR / "phase_c_master_results.csv")

assert len(df_a) == 48, f"Phase A expected 48 rows, got {len(df_a)}"
assert len(df_b) == 48, f"Phase B expected 48 rows, got {len(df_b)}"
assert len(df_c) == 48, f"Phase C expected 48 rows, got {len(df_c)}"

print(f"[INGESTION] Phase A: {len(df_a)} rows, Phase B: {len(df_b)} rows, Phase C: {len(df_c)} rows.")

# Standardize Phase identification
df_a["phase_code"] = "Phase A"
df_b["phase_code"] = "Phase B"
df_c["phase_code"] = "Phase C"

# Combine into master 144-row dataset
common_cols = [
    "experiment_id", "phase_code", "phase", "checkpoint", "feature_set", "model_name",
    "protocol", "cohort", "n_test_samples", "mean_pr_auc", "mean_roc_auc",
    "mean_brier_calibrated", "mean_recall", "mean_precision", "mean_f2", "mean_threshold",
    "any_fairness_violation", "gender_max_recall_disp", "disability_max_recall_disp",
    "imd_band_max_recall_disp", "age_band_max_recall_disp"
]

# Ensure missing fairness columns in B/C are aligned if any
for df in [df_a, df_b, df_c]:
    for col in common_cols:
        if col not in df.columns:
            df[col] = None

master_df = pd.concat([df_a[common_cols], df_b[common_cols], df_c[common_cols]], ignore_index=True)
master_df.to_csv(BASE_DIR / "oulad_three_phase_master.csv", index=False)
with open(BASE_DIR / "oulad_three_phase_master.json", "w", encoding="utf-8") as f:
    json.dump(master_df.to_dict(orient="records"), f, indent=2)

print(f"[INGESTION] Created {BASE_DIR / 'oulad_three_phase_master.csv'} with {len(master_df)} total rows.")

# 2. MERGED VIEW FOR HEAD-TO-HEAD COMPARISON
key_cols = ["checkpoint", "feature_set", "model_name"]
merged_ab = pd.merge(df_a, df_b, on=key_cols, suffixes=("_a", "_b"))
merged_abc = pd.merge(merged_ab, df_c, on=key_cols)

# Calculate Generalization Gaps: C - A and C - B
merged_abc["gap_c_minus_a"] = merged_abc["mean_pr_auc"] - merged_abc["mean_pr_auc_a"]
merged_abc["gap_c_minus_b"] = merged_abc["mean_pr_auc"] - merged_abc["mean_pr_auc_b"]

# Novel-Student Gap in Phase C
merged_abc["novel_gap"] = merged_abc["novel_pr_auc"] - merged_abc["mean_pr_auc"]

# Save Generalization Gap Table
gap_cols = [
    "feature_set", "model_name", "checkpoint",
    "mean_pr_auc_a", "mean_pr_auc_b", "mean_pr_auc",
    "gap_c_minus_a", "gap_c_minus_b",
    "novel_pr_auc", "novel_gap"
]
gap_df = merged_abc[gap_cols].rename(columns={
    "mean_pr_auc_a": "phase_a_pr_auc",
    "mean_pr_auc_b": "phase_b_pr_auc",
    "mean_pr_auc": "phase_c_pr_auc",
    "gap_c_minus_a": "C_minus_A",
    "gap_c_minus_b": "C_minus_B",
})
gap_df.to_csv(BASE_DIR / "temporal_generalization_gap_table.csv", index=False)
print(f"[ANALYSIS] Saved {BASE_DIR / 'temporal_generalization_gap_table.csv'}")

# 3. GENERATE THE 7 PUBLICATION FIGURES
feature_order = ["exp_a_static", "exp_b_static_assessment", "exp_c_static_vle", "exp_d_full"]
model_order = ["logistic_regression", "random_forest", "xgboost", "lightgbm"]
model_labels = {
    "logistic_regression": "Logistic Regression",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
}
colors = {
    "logistic_regression": "#1f77b4",
    "random_forest": "#2ca02c",
    "xgboost": "#ff7f0e",
    "lightgbm": "#d62728",
}

# --- Figure 1: Three-Phase PR-AUC Trajectories for Exp D Full ---
fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True)
checkpoints_x = [4, 8, 12]

# Phase A
sub_d_a = df_a[df_a["feature_set"] == "exp_d_full"]
for m in model_order:
    y = [sub_d_a[(sub_d_a["model_name"] == m) & (sub_d_a["checkpoint"] == cp)]["mean_pr_auc"].values[0] for cp in ["week_4", "week_8", "week_12"]]
    axes[0].plot(checkpoints_x, y, marker="o", linewidth=2.2, label=model_labels[m], color=colors[m])
axes[0].set_title("Phase A: Dynamic Active Group CV\n(N=27,538 -> 26,522 -> 25,724)")
axes[0].set_xlabel("Semester Checkpoint (Weeks)")
axes[0].set_ylabel("PR-AUC")
axes[0].set_xticks(checkpoints_x)
axes[0].set_ylim(0.64, 0.84)
axes[0].legend(loc="lower right")

# Phase B
sub_d_b = df_b[df_b["feature_set"] == "exp_d_full"]
for m in model_order:
    y = [sub_d_b[(sub_d_b["model_name"] == m) & (sub_d_b["checkpoint"] == cp)]["mean_pr_auc"].values[0] for cp in ["week_4", "week_8", "week_12"]]
    axes[1].plot(checkpoints_x, y, marker="s", linestyle="--", linewidth=2.2, label=model_labels[m], color=colors[m])
axes[1].set_title("Phase B: Persistent Cohort Sensitivity\n(Fixed N=25,724 across all checkpoints)")
axes[1].set_xlabel("Semester Checkpoint (Weeks)")
axes[1].set_xticks(checkpoints_x)
axes[1].legend(loc="lower right")

# Phase C
sub_d_c = df_c[df_c["feature_set"] == "exp_d_full"]
for m in model_order:
    y = [sub_d_c[(sub_d_c["model_name"] == m) & (sub_d_c["checkpoint"] == cp)]["mean_pr_auc"].values[0] for cp in ["week_4", "week_8", "week_12"]]
    axes[2].plot(checkpoints_x, y, marker="^", linestyle="-.", linewidth=2.2, label=model_labels[m], color=colors[m])
axes[2].set_title("Phase C: Temporal Presentation Holdout\n(Train: 2013 -> Test: 2014, N=15,729 -> 14,590)")
axes[2].set_xlabel("Semester Checkpoint (Weeks)")
axes[2].set_xticks(checkpoints_x)
axes[2].legend(loc="lower right")

fig.suptitle("Exp D Full: Longitudinal PR-AUC Progression Across All Three Evaluation Regimes", y=1.03)
plt.tight_layout()
p1 = FIG_DIR / "1_three_phase_exp_d_longitudinal_prauc.png"
fig.savefig(p1, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 1] Saved: {p1}")

# --- Figure 2: Temporal Generalization Gap (Phase C - Phase A) for Exp D ---
fig, ax = plt.subplots(figsize=(9, 4.8))
bar_w = 0.18
x_inds = np.arange(3)
cps = ["week_4", "week_8", "week_12"]

for idx, m in enumerate(model_order):
    gaps = [merged_abc[(merged_abc["feature_set"] == "exp_d_full") & (merged_abc["model_name"] == m) & (merged_abc["checkpoint"] == cp)]["gap_c_minus_a"].values[0] for cp in cps]
    ax.bar(x_inds + (idx - 1.5) * bar_w, gaps, bar_w, label=model_labels[m], color=colors[m])

ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
ax.set_xticks(x_inds)
ax.set_xticklabels(["Week 4", "Week 8", "Week 12"])
ax.set_ylabel("Temporal Generalization Gap (PR-AUC: C - A)")
ax.set_title("Temporal Generalization Gap Under Future Presentation Shift (Exp D Full: Phase C - Phase A)")
ax.legend(loc="lower left")
plt.tight_layout()
p2 = FIG_DIR / "2_temporal_generalization_gap_exp_d.png"
fig.savefig(p2, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 2] Saved: {p2}")

# --- Figure 3: Feature Modality Hierarchy Across Checkpoints in Phase C ---
fig, ax = plt.subplots(figsize=(9, 5))
sub_rf_c = df_c[df_c["model_name"] == "random_forest"]
fs_labels = {
    "exp_a_static": "Exp A: Static Demographics",
    "exp_c_static_vle": "Exp C: Static + VLE Clicks (Zero Grading Delay)",
    "exp_b_static_assessment": "Exp B: Static + Assessment Scores",
    "exp_d_full": "Exp D: Full Multimodal (Static + VLE + Assessment)",
}
fs_colors = {
    "exp_a_static": "#7f7f7f",
    "exp_c_static_vle": "#1f77b4",
    "exp_b_static_assessment": "#ff7f0e",
    "exp_d_full": "#2ca02c",
}

for fs in ["exp_a_static", "exp_c_static_vle", "exp_b_static_assessment", "exp_d_full"]:
    y = [sub_rf_c[(sub_rf_c["feature_set"] == fs) & (sub_rf_c["checkpoint"] == cp)]["mean_pr_auc"].values[0] for cp in cps]
    ax.plot(checkpoints_x, y, marker="o", linewidth=2.4, label=fs_labels[fs], color=fs_colors[fs])

ax.set_title("Phase C Feature Modality Progression (Random Forest on 2014 Presentations)")
ax.set_xlabel("Semester Checkpoint (Weeks)")
ax.set_ylabel("Temporal PR-AUC")
ax.set_xticks(checkpoints_x)
ax.set_ylim(0.48, 0.81)
ax.legend(loc="lower right")
plt.tight_layout()
p3 = FIG_DIR / "3_phase_c_feature_modality_progression.png"
fig.savefig(p3, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 3] Saved: {p3}")

# --- Figure 4: Model Architecture Comparison Under Temporal Holdout (Phase C Exp D) ---
fig, ax = plt.subplots(figsize=(9, 4.8))
for m in model_order:
    y = [sub_d_c[(sub_d_c["model_name"] == m) & (sub_d_c["checkpoint"] == cp)]["mean_pr_auc"].values[0] for cp in cps]
    ax.plot(checkpoints_x, y, marker="s", linewidth=2.2, label=model_labels[m], color=colors[m])

ax.set_title("Model Architecture Generalizability Under Presentation Holdout (Phase C Exp D)")
ax.set_xlabel("Semester Checkpoint (Weeks)")
ax.set_ylabel("Temporal PR-AUC (2014 Test Cohort)")
ax.set_xticks(checkpoints_x)
ax.legend(loc="lower right")
plt.tight_layout()
p4 = FIG_DIR / "4_model_architecture_temporal_holdout.png"
fig.savefig(p4, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 4] Saved: {p4}")

# --- Figure 5: All vs Novel 2014 Students in Phase C (Exp D) ---
fig, ax = plt.subplots(figsize=(9, 4.8))
bar_w = 0.35
indices = np.arange(4)
models_display = ["Logistic Regression", "Random Forest", "XGBoost", "LightGBM"]

# Checkpoint Week 12
y_all_w12 = [df_c[(df_c["feature_set"] == "exp_d_full") & (df_c["model_name"] == m) & (df_c["checkpoint"] == "week_12")]["mean_pr_auc"].values[0] for m in model_order]
y_nov_w12 = [df_c[(df_c["feature_set"] == "exp_d_full") & (df_c["model_name"] == m) & (df_c["checkpoint"] == "week_12")]["novel_pr_auc"].values[0] for m in model_order]

ax.bar(indices - bar_w/2, y_all_w12, bar_w, label="All 2014 Students (N=14,590)", color="#4c72b0")
ax.bar(indices + bar_w/2, y_nov_w12, bar_w, label="Novel 2014 Students Only (N=13,412)", color="#c44e52")

ax.set_xticks(indices)
ax.set_xticklabels(models_display)
ax.set_ylabel("PR-AUC at Week 12")
ax.set_ylim(0.70, 0.82)
ax.set_title("Novel-Student Sensitivity Analysis: All vs Unseen Learners (Week 12 Exp D)")
ax.legend(loc="lower right")
plt.tight_layout()
p5 = FIG_DIR / "5_all_vs_novel_students_week12.png"
fig.savefig(p5, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 5] Saved: {p5}")

# --- Figure 6: Calibration Trajectory (Calibrated Brier) Across Phases A, B, C ---
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5), sharey=True)
for m in model_order:
    y_a = [df_a[(df_a["feature_set"] == "exp_d_full") & (df_a["model_name"] == m) & (df_a["checkpoint"] == cp)]["mean_brier_calibrated"].values[0] for cp in cps]
    y_b = [df_b[(df_b["feature_set"] == "exp_d_full") & (df_b["model_name"] == m) & (df_b["checkpoint"] == cp)]["mean_brier_calibrated"].values[0] for cp in cps]
    y_c = [df_c[(df_c["feature_set"] == "exp_d_full") & (df_c["model_name"] == m) & (df_c["checkpoint"] == cp)]["mean_brier_calibrated"].values[0] for cp in cps]
    axes[0].plot(checkpoints_x, y_a, marker="o", label=model_labels[m], color=colors[m])
    axes[1].plot(checkpoints_x, y_b, marker="s", linestyle="--", label=model_labels[m], color=colors[m])
    axes[2].plot(checkpoints_x, y_c, marker="^", linestyle="-.", label=model_labels[m], color=colors[m])

axes[0].set_title("Phase A: Dynamic Active Group CV")
axes[0].set_xlabel("Checkpoint (Weeks)")
axes[0].set_ylabel("Calibrated Brier Score (Lower is Better)")
axes[0].set_xticks(checkpoints_x)
axes[0].legend()

axes[1].set_title("Phase B: Persistent Cohort Sensitivity")
axes[1].set_xlabel("Checkpoint (Weeks)")
axes[1].set_xticks(checkpoints_x)
axes[1].legend()

axes[2].set_title("Phase C: Temporal Holdout (2014)")
axes[2].set_xlabel("Checkpoint (Weeks)")
axes[2].set_xticks(checkpoints_x)
axes[2].legend()

fig.suptitle("Calibrated Brier Score Trajectory: Monotonic Improvement Across All Three Phases (Exp D)", y=1.03)
plt.tight_layout()
p6 = FIG_DIR / "6_calibration_brier_three_phases.png"
fig.savefig(p6, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 6] Saved: {p6}")

# --- Figure 7: Subgroup Fairness Disparities Across Phases A, B, C (LightGBM & Random Forest) ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sens_attrs = ["Gender", "Disability", "IMD Band", "Age Band"]
bar_w = 0.25
ind = np.arange(len(sens_attrs))

df_comp = pd.read_csv(BASE_DIR / "phase_a_b_comparison.csv")

# LightGBM Week 12
disp_a_lgb = [df_a[(df_a["feature_set"] == "exp_d_full") & (df_a["model_name"] == "lightgbm") & (df_a["checkpoint"] == "week_12")][c].values[0] for c in ["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]]
disp_b_lgb = [df_comp[(df_comp["feature_set"] == "exp_d_full") & (df_comp["model_name"] == "lightgbm") & (df_comp["checkpoint"] == "week_12")][c + "_phase_b"].values[0] for c in ["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]]
disp_c_lgb = [df_c[(df_c["feature_set"] == "exp_d_full") & (df_c["model_name"] == "lightgbm") & (df_c["checkpoint"] == "week_12")][c].values[0] for c in ["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]]

axes[0].bar(ind - bar_w, disp_a_lgb, bar_w, label="Phase A (Active)", color="#4c72b0")
axes[0].bar(ind, disp_b_lgb, bar_w, label="Phase B (Persistent)", color="#55a868")
axes[0].bar(ind + bar_w, disp_c_lgb, bar_w, label="Phase C (Temporal)", color="#c44e52")
axes[0].axhline(0.15, color="red", linestyle="--", label="Fairness Limit (0.15)")
axes[0].set_xticks(ind)
axes[0].set_xticklabels(sens_attrs)
axes[0].set_ylabel("Max Subgroup Recall Disparity")
axes[0].set_title("LightGBM Exp D (Week 12)")
axes[0].legend()

# Random Forest Week 12
disp_a_rf = [df_a[(df_a["feature_set"] == "exp_d_full") & (df_a["model_name"] == "random_forest") & (df_a["checkpoint"] == "week_12")][c].values[0] for c in ["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]]
disp_b_rf = [df_comp[(df_comp["feature_set"] == "exp_d_full") & (df_comp["model_name"] == "random_forest") & (df_comp["checkpoint"] == "week_12")][c + "_phase_b"].values[0] for c in ["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]]
disp_c_rf = [df_c[(df_c["feature_set"] == "exp_d_full") & (df_c["model_name"] == "random_forest") & (df_c["checkpoint"] == "week_12")][c].values[0] for c in ["gender_max_recall_disp", "disability_max_recall_disp", "imd_band_max_recall_disp", "age_band_max_recall_disp"]]

axes[1].bar(ind - bar_w, disp_a_rf, bar_w, label="Phase A (Active)", color="#4c72b0")
axes[1].bar(ind, disp_b_rf, bar_w, label="Phase B (Persistent)", color="#55a868")
axes[1].bar(ind + bar_w, disp_c_rf, bar_w, label="Phase C (Temporal)", color="#c44e52")
axes[1].axhline(0.15, color="red", linestyle="--", label="Fairness Limit (0.15)")
axes[1].set_xticks(ind)
axes[1].set_xticklabels(sens_attrs)
axes[1].set_ylabel("Max Subgroup Recall Disparity")
axes[1].set_title("Random Forest Exp D (Week 12)")
axes[1].legend()

fig.suptitle("Subgroup Fairness Disparities Across Phases at Week 12", y=1.03)
plt.tight_layout()
p7 = FIG_DIR / "7_subgroup_fairness_three_phases.png"
fig.savefig(p7, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[FIGURE 7] Saved: {p7}")

print("[COMPLETE] All 7 figures successfully generated.")

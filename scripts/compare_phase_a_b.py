import pandas as pd
import numpy as np

df_a = pd.read_csv("artifacts/experiments/phase_a_master_results.csv")
df_b = pd.read_csv("artifacts/experiments/phase_b_master_results.csv")

merged = pd.merge(df_a, df_b, on=["checkpoint", "feature_set", "model_name"], suffixes=("_a", "_b"))

print("==========================================================================================")
print("PHASE A (DYNAMIC ACTIVE COHORT) vs PHASE B (PERSISTENT COHORT SENSITIVITY) COMPARISON")
print("==========================================================================================")

for cp in ["week_4", "week_8", "week_12"]:
    print(f"\n>>> CHECKPOINT: {cp.upper()} <<<")
    sub = merged[merged["checkpoint"] == cp]
    for idx, r in sub.iterrows():
        diff = r["mean_pr_auc_b"] - r["mean_pr_auc_a"]
        fs = r["feature_set"].replace("exp_", "").upper()
        m = r["model_name"]
        print(f"{fs:<26} | {m:<20} | PR-AUC: A={r['mean_pr_auc_a']:.4f} B={r['mean_pr_auc_b']:.4f} (diff {diff:+.4f}) | Brier: A={r['mean_brier_calibrated_a']:.4f} B={r['mean_brier_calibrated_b']:.4f}")

# Progression of Champion (LightGBM on Exp D Full)
print("\n==========================================================================================")
print("CHAMPION TRAJECTORY COMPARISON (Exp D Full - LightGBM):")
print("==========================================================================================")
champ_a = df_a[(df_a["feature_set"] == "exp_d_full") & (df_a["model_name"] == "lightgbm")].sort_values("checkpoint")
champ_b = df_b[(df_b["feature_set"] == "exp_d_full") & (df_b["model_name"] == "lightgbm")].sort_values("checkpoint")

print("Checkpoint | Phase A (Active) PR-AUC | Phase B (Persistent) PR-AUC | Diff (B - A)")
for cp in ["week_4", "week_8", "week_12"]:
    row_a = champ_a[champ_a["checkpoint"] == cp].iloc[0]
    row_b = champ_b[champ_b["checkpoint"] == cp].iloc[0]
    diff = row_b["mean_pr_auc"] - row_a["mean_pr_auc"]
    print(f"{cp:<10} | {row_a['mean_pr_auc']:.4f} (N={row_a['n_test_samples']})           | {row_b['mean_pr_auc']:.4f} (N={row_b['n_test_samples']})               | {diff:+.4f}")

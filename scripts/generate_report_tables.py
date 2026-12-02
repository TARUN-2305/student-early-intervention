"""Generate markdown report tables for Phase A vs Phase B Reconciliation."""

import json
from pathlib import Path
import pandas as pd

BASE_DIR = Path("artifacts/experiments")
df_a = pd.read_csv(BASE_DIR / "phase_a_master_results.csv")
df_b = pd.read_csv(BASE_DIR / "phase_b_master_results.csv")
merged = pd.read_csv(BASE_DIR / "phase_a_b_comparison.csv")

feature_order = ["exp_a_static", "exp_b_static_assessment", "exp_c_static_vle", "exp_d_full"]
model_order = ["logistic_regression", "random_forest", "xgboost", "lightgbm"]

# TABLE A
rows_a = []
for fs in feature_order:
    for m in model_order:
        sub = df_a[(df_a["feature_set"] == fs) & (df_a["model_name"] == m)].set_index("checkpoint")
        w4 = sub.loc["week_4", "mean_pr_auc"]
        w8 = sub.loc["week_8", "mean_pr_auc"]
        w12 = sub.loc["week_12", "mean_pr_auc"]
        rows_a.append({
            "Feature Set": fs.replace("exp_", "").upper(),
            "Model": m,
            "W4 PR-AUC": f"{w4:.4f}",
            "W8 PR-AUC": f"{w8:.4f}",
            "W12 PR-AUC": f"{w12:.4f}",
            "Delta (W8-W4)": f"{w8-w4:+.4f}",
            "Delta (W12-W8)": f"{w12-w8:+.4f}",
            "Delta (W12-W4)": f"{w12-w4:+.4f}",
        })
tab_a = pd.DataFrame(rows_a).to_markdown(index=False)

# TABLE B
rows_b = []
for fs in feature_order:
    for m in model_order:
        sub = df_b[(df_b["feature_set"] == fs) & (df_b["model_name"] == m)].set_index("checkpoint")
        w4 = sub.loc["week_4", "mean_pr_auc"]
        w8 = sub.loc["week_8", "mean_pr_auc"]
        w12 = sub.loc["week_12", "mean_pr_auc"]
        rows_b.append({
            "Feature Set": fs.replace("exp_", "").upper(),
            "Model": m,
            "W4 PR-AUC": f"{w4:.4f}",
            "W8 PR-AUC": f"{w8:.4f}",
            "W12 PR-AUC": f"{w12:.4f}",
            "Delta (W8-W4)": f"{w8-w4:+.4f}",
            "Delta (W12-W8)": f"{w12-w8:+.4f}",
            "Delta (W12-W4)": f"{w12-w4:+.4f}",
        })
tab_b = pd.DataFrame(rows_b).to_markdown(index=False)

# TABLE C
rows_c = []
for fs in feature_order:
    for m in model_order:
        sub_a = df_a[(df_a["feature_set"] == fs) & (df_a["model_name"] == m)].set_index("checkpoint")
        sub_b = df_b[(df_b["feature_set"] == fs) & (df_b["model_name"] == m)].set_index("checkpoint")
        d_a = sub_a.loc["week_12", "mean_pr_auc"] - sub_a.loc["week_4", "mean_pr_auc"]
        d_b = sub_b.loc["week_12", "mean_pr_auc"] - sub_b.loc["week_4", "mean_pr_auc"]
        rows_c.append({
            "Feature Set": fs.replace("exp_", "").upper(),
            "Model": m,
            "Phase A Delta (W12-W4)": f"{d_a:+.4f}",
            "Phase B Delta (W12-W4)": f"{d_b:+.4f}",
            "Delta Trajectory (B - A)": f"{d_b - d_a:+.4f}",
        })
tab_c = pd.DataFrame(rows_c).to_markdown(index=False)

# TABLE D: W4 A vs B
rows_d = []
for fs in feature_order:
    for m in model_order:
        sub_a = df_a[(df_a["checkpoint"] == "week_4") & (df_a["feature_set"] == fs) & (df_a["model_name"] == m)].iloc[0]
        sub_b = df_b[(df_b["checkpoint"] == "week_4") & (df_b["feature_set"] == fs) & (df_b["model_name"] == m)].iloc[0]
        diff = sub_b["mean_pr_auc"] - sub_a["mean_pr_auc"]
        rows_d.append({
            "Feature Set": fs.replace("exp_", "").upper(),
            "Model": m,
            "Phase A PR-AUC (N=27,538)": f"{sub_a['mean_pr_auc']:.4f}",
            "Phase B PR-AUC (N=25,724)": f"{sub_b['mean_pr_auc']:.4f}",
            "Diff (B - A)": f"{diff:+.4f}",
            "Phase A Brier": f"{sub_a['mean_brier_calibrated']:.4f}",
            "Phase B Brier": f"{sub_b['mean_brier_calibrated']:.4f}",
        })
tab_d = pd.DataFrame(rows_d).to_markdown(index=False)

# TABLE E: W8 A vs B
rows_e = []
for fs in feature_order:
    for m in model_order:
        sub_a = df_a[(df_a["checkpoint"] == "week_8") & (df_a["feature_set"] == fs) & (df_a["model_name"] == m)].iloc[0]
        sub_b = df_b[(df_b["checkpoint"] == "week_8") & (df_b["feature_set"] == fs) & (df_b["model_name"] == m)].iloc[0]
        diff = sub_b["mean_pr_auc"] - sub_a["mean_pr_auc"]
        rows_e.append({
            "Feature Set": fs.replace("exp_", "").upper(),
            "Model": m,
            "Phase A PR-AUC (N=26,522)": f"{sub_a['mean_pr_auc']:.4f}",
            "Phase B PR-AUC (N=25,724)": f"{sub_b['mean_pr_auc']:.4f}",
            "Diff (B - A)": f"{diff:+.4f}",
            "Phase A Brier": f"{sub_a['mean_brier_calibrated']:.4f}",
            "Phase B Brier": f"{sub_b['mean_brier_calibrated']:.4f}",
        })
tab_e = pd.DataFrame(rows_e).to_markdown(index=False)

# TABLE F: W12 A vs B
rows_f = []
for fs in feature_order:
    for m in model_order:
        sub_a = df_a[(df_a["checkpoint"] == "week_12") & (df_a["feature_set"] == fs) & (df_a["model_name"] == m)].iloc[0]
        sub_b = df_b[(df_b["checkpoint"] == "week_12") & (df_b["feature_set"] == fs) & (df_b["model_name"] == m)].iloc[0]
        diff = sub_b["mean_pr_auc"] - sub_a["mean_pr_auc"]
        rows_f.append({
            "Feature Set": fs.replace("exp_", "").upper(),
            "Model": m,
            "Phase A PR-AUC (N=25,724)": f"{sub_a['mean_pr_auc']:.4f}",
            "Phase B PR-AUC (N=25,724)": f"{sub_b['mean_pr_auc']:.4f}",
            "Diff (B - A)": f"{diff:+.4f}",
            "Phase A Brier": f"{sub_a['mean_brier_calibrated']:.4f}",
            "Phase B Brier": f"{sub_b['mean_brier_calibrated']:.4f}",
        })
tab_f = pd.DataFrame(rows_f).to_markdown(index=False)

# TABLE G: Fairness comparison (Exp D Full across all 3 checkpoints)
rows_g = []
for cp in ["week_4", "week_8", "week_12"]:
    for m in model_order:
        sub = merged[(merged["checkpoint"] == cp) & (merged["feature_set"] == "exp_d_full") & (merged["model_name"] == m)].iloc[0]
        rows_g.append({
            "Checkpoint": cp,
            "Model": m,
            "Gender Disp (A / B)": f"{sub['gender_max_recall_disp_phase_a']:.3f} / {sub['gender_max_recall_disp_phase_b']:.3f}",
            "Disability Disp (A / B)": f"{sub['disability_max_recall_disp_phase_a']:.3f} / {sub['disability_max_recall_disp_phase_b']:.3f}",
            "IMD Disp (A / B)": f"{sub['imd_band_max_recall_disp_phase_a']:.3f} / {sub['imd_band_max_recall_disp_phase_b']:.3f}",
            "Age Disp (A / B)": f"{sub['age_band_max_recall_disp_phase_a']:.3f} / {sub['age_band_max_recall_disp_phase_b']:.3f}",
            "Violations (A / B)": f"{'YES' if sub['any_fairness_violation_phase_a'] else 'NO'} / {'YES' if sub['any_fairness_violation_phase_b'] else 'NO'}",
        })
tab_g = pd.DataFrame(rows_g).to_markdown(index=False)

with open(BASE_DIR / "generated_tables.json", "w", encoding="utf-8") as f:
    json.dump({
        "table_a": tab_a,
        "table_b": tab_b,
        "table_c": tab_c,
        "table_d": tab_d,
        "table_e": tab_e,
        "table_f": tab_f,
        "table_g": tab_g,
    }, f, indent=2)

print("Tables written successfully to artifacts/experiments/generated_tables.json")

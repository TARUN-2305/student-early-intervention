"""Consolidate Phase C Temporal Holdout Results, create archive and checksum."""

import json
import zipfile
import hashlib
import shutil
from pathlib import Path
import pandas as pd

base_dir = Path("artifacts/experiments")
holdout_dir = base_dir / "presentation_holdout" / "active"

checkpoints = ["week_4", "week_8", "week_12"]
feature_sets = ["exp_a_static", "exp_b_static_assessment", "exp_c_static_vle", "exp_d_full"]
models = ["logistic_regression", "random_forest", "xgboost", "lightgbm"]

results = []
pred_counts = {}

for cp in checkpoints:
    for fs in feature_sets:
        for m in models:
            d = holdout_dir / cp / fs / m
            res_file = d / "experiment_result.json"
            pq_file = d / "test_predictions.parquet"
            
            assert res_file.exists(), f"Missing {res_file}"
            assert pq_file.exists(), f"Missing {pq_file}"
            
            with open(res_file, "r") as f:
                data = json.load(f)
                
            df_pred = pd.read_parquet(pq_file)
            n_test = len(df_pred)
            pred_counts[cp] = n_test
            
            novel_metrics = data.get("novel_2014_metrics") or {}
            fairness = data.get("fairness_aggregate") or {}
            
            results.append({
                "experiment_id": data["experiment_id"],
                "phase": data.get("phase", "Phase C"),
                "checkpoint": cp,
                "feature_set": fs,
                "model_name": m,
                "protocol": "presentation_holdout",
                "cohort": "active",
                "n_test_samples": n_test,
                "mean_pr_auc": data["mean_pr_auc"],
                "mean_roc_auc": data["mean_roc_auc"],
                "mean_brier_raw": data["mean_brier_raw"],
                "mean_brier_calibrated": data["mean_brier_calibrated"],
                "mean_recall": data["mean_recall"],
                "mean_precision": data["mean_precision"],
                "mean_f2": data["mean_f2"],
                "mean_threshold": data["mean_threshold"],
                "novel_n": novel_metrics.get("novel_n"),
                "novel_pr_auc": novel_metrics.get("novel_pr_auc"),
                "novel_brier": novel_metrics.get("novel_brier"),
                "any_fairness_violation": any(f.get("fairness_violation", False) for f in fairness.values()),
                "gender_max_recall_disp": fairness.get("gender", {}).get("max_recall_disparity", 0.0),
                "disability_max_recall_disp": fairness.get("disability", {}).get("max_recall_disparity", 0.0),
                "imd_band_max_recall_disp": fairness.get("imd_band", {}).get("max_recall_disparity", 0.0),
                "age_band_max_recall_disp": fairness.get("age_band", {}).get("max_recall_disparity", 0.0),
            })

df_res = pd.DataFrame(results)
print(f"Total Phase C experiments verified: {len(df_res)}")
print(f"Test prediction counts by checkpoint: {pred_counts}")
print(f"Experiment ID range: {df_res['experiment_id'].min()} to {df_res['experiment_id'].max()}")

df_res.to_csv(base_dir / "phase_c_master_results.csv", index=False)
with open(base_dir / "phase_c_master_results.json", "w") as f:
    json.dump(results, f, indent=2)

print("Saved phase_c_master_results.csv and json.")

# Create Zip Archive
zip_path = base_dir / "oulad_phase_c_results.zip"
if zip_path.exists():
    zip_path.unlink()

file_count = 0
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f in holdout_dir.rglob("*"):
        if f.is_file():
            arcname = f.relative_to(base_dir)
            zf.write(f, arcname=str(arcname))
            file_count += 1
    zf.write(base_dir / "phase_c_master_results.csv", arcname="phase_c_master_results.csv")
    zf.write(base_dir / "phase_c_master_results.json", arcname="phase_c_master_results.json")
    zf.write(base_dir / "experiment_registry.json", arcname="experiment_registry.json")
    file_count += 3

sha256 = hashlib.sha256()
with open(zip_path, "rb") as f:
    for chunk in iter(lambda: f.read(65536), b""):
        sha256.update(chunk)
hash_str = sha256.hexdigest()
size_mb = zip_path.stat().st_size / (1024 * 1024)

print(f"Archive created: {zip_path} ({file_count} files, {size_mb:.2f} MB)")
print(f"SHA256: {hash_str}")

with open(base_dir / "oulad_phase_c_results.sha256", "w") as f:
    f.write(f"{hash_str}  oulad_phase_c_results.zip\n")

shutil.copy2(zip_path, "oulad_phase_c_results.zip")
shutil.copy2(base_dir / "oulad_phase_c_results.sha256", "oulad_phase_c_results.sha256")
print("Copied archive and checksum to root directory.")

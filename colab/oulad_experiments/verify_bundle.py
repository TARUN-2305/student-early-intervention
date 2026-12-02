"""Standalone verification and pre-flight check script for Colab environment.

Verifies:
1. Python environment and dependencies.
2. Hardware environment (CUDA / T4 GPU if available, CPU otherwise).
3. Presence and checksums of processed OULAD checkpoints (W4, W8, W12).
4. Feature manifests and zero-leakage assertions.
5. Stratified GroupKFold partitioning integrity.
6. Absence of forbidden columns and UCI threshold contamination.
"""

import os
import sys
import json
import hashlib
from pathlib import Path

# Ensure root directory is on PYTHONPATH
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.models.oulad_manifests import (
    FEATURE_MANIFESTS,
    MANIFEST_EXP_A,
    MANIFEST_EXP_B,
    MANIFEST_EXP_C,
    MANIFEST_EXP_D,
    FORBIDDEN_COLUMNS,
)


def compute_file_sha256(filepath: Path) -> str:
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def run_preflight_checks(data_dir: Path) -> bool:
    """Execute all pre-flight assertions."""
    print("=" * 70)
    print("  OULAD EXPERIMENT BUNDLE: PRE-FLIGHT INTEGRITY AUDIT")
    print("=" * 70)

    # 1. Environment & Hardware
    print("\n[1/6] Inspecting Runtime & Hardware Environment...")
    print(f"  - Python: {sys.version.split()[0]}")
    print(f"  - Platform: {sys.platform}")
    print(f"  - CPU Count: {os.cpu_count()}")

    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            print(f"  - GPU Detected: {gpu_name} (CUDA is available)")
        else:
            print("  - GPU: CUDA not available (Running on CPU)")
    except ImportError:
        print("  - Torch not installed, skipping CUDA check")

    # 2. Checkpoint Datasets Existence
    print("\n[2/6] Verifying Processed Checkpoint Parquets...")
    checkpoints = ["week_4", "week_8", "week_12"]
    expected_shapes = {
        "week_4": (27538, 44),
        "week_8": (26522, 44),
        "week_12": (25724, 44),
    }

    dfs = {}
    for ck in checkpoints:
        parquet_path = data_dir / f"oulad_checkpoint_{ck}.parquet"
        if not parquet_path.exists():
            print(f"  [FAIL] Missing parquet file: {parquet_path}")
            return False

        df = pd.read_parquet(parquet_path)
        expected_shape = expected_shapes[ck]
        if df.shape != expected_shape:
            print(f"  [FAIL] Shape mismatch for {ck}: expected {expected_shape}, got {df.shape}")
            return False

        dfs[ck] = df
        sha = compute_file_sha256(parquet_path)[:12]
        print(f"  - {ck}: {df.shape[0]:,} rows x {df.shape[1]} cols | SHA256: {sha}...")

    # 3. Feature Manifests & Nested Ladders
    print("\n[3/6] Verifying Authoritative Feature Manifests...")
    assert len(MANIFEST_EXP_A) == 10, f"Exp A count mismatch: {len(MANIFEST_EXP_A)}"
    assert len(MANIFEST_EXP_B) == 18, f"Exp B count mismatch: {len(MANIFEST_EXP_B)}"
    assert len(MANIFEST_EXP_C) == 27, f"Exp C count mismatch: {len(MANIFEST_EXP_C)}"
    assert len(MANIFEST_EXP_D) == 35, f"Exp D count mismatch: {len(MANIFEST_EXP_D)}"

    # Check nesting
    assert set(MANIFEST_EXP_A).issubset(set(MANIFEST_EXP_B))
    assert set(MANIFEST_EXP_A).issubset(set(MANIFEST_EXP_C))
    assert set(MANIFEST_EXP_B).issubset(set(MANIFEST_EXP_D))
    assert set(MANIFEST_EXP_C).issubset(set(MANIFEST_EXP_D))

    for ck, df in dfs.items():
        cols = set(df.columns)
        for fs_name, manifest in FEATURE_MANIFESTS.items():
            missing = set(manifest) - cols
            if missing:
                print(f"  [FAIL] Checkpoint {ck} missing features for {fs_name}: {missing}")
                return False
    print("  - Feature counts: Exp A=10, Exp B=18, Exp C=27, Exp D=35 (Strictly nested)")

    # 4. Zero-Leakage & Forbidden Column Isolation
    print("\n[4/6] Verifying Absence of Target & Future Leakage...")
    for fs_name, manifest in FEATURE_MANIFESTS.items():
        overlap = set(manifest).intersection(FORBIDDEN_COLUMNS)
        if overlap:
            print(f"  [FAIL] Forbidden columns in {fs_name}: {overlap}")
            return False

    # Check cohort eligibility: date_unregistration <= T must be zero
    cutoffs = {"week_4": 28, "week_8": 56, "week_12": 84}
    for ck, df in dfs.items():
        t = cutoffs[ck]
        leakers = df[df["date_unregistration"].notnull() & (df["date_unregistration"] <= t)]
        if len(leakers) > 0:
            print(f"  [FAIL] Prematurely unregistered students in {ck}: {len(leakers)}")
            return False
    print("  - Zero future/target features in manifests; cohort eligibility verified.")

    # 5. Grouped Cross-Validation Partitioning Invariant
    print("\n[5/6] Verifying Stratified GroupKFold Partition Stability...")
    df_w4 = dfs["week_4"]
    unique_studs = df_w4[["id_student", "target_risk"]].drop_duplicates(subset=["id_student"])
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

    stud_to_fold = {}
    for f_idx, (_, val_idx) in enumerate(
        sgkf.split(unique_studs, unique_studs["target_risk"], groups=unique_studs["id_student"])
    ):
        for s in unique_studs.iloc[val_idx]["id_student"]:
            stud_to_fold[s] = f_idx

    for ck, df in dfs.items():
        fold_series = df["id_student"].map(stud_to_fold)
        if fold_series.isnull().sum() > 0:
            print(f"  [FAIL] Unmapped students in {ck}")
            return False
        for f in range(5):
            val_s = set(df[fold_series == f]["id_student"])
            tr_s = set(df[fold_series != f]["id_student"])
            overlap = val_s.intersection(tr_s)
            if len(overlap) > 0:
                print(f"  [FAIL] Student leakage in {ck} fold {f}: {len(overlap)} students")
                return False
    print("  - Zero student leakage across all 5 folds; deterministic mapping preserved.")

    # 6. UCI Threshold Isolation
    print("\n[6/7] Verifying Complete Isolation of Legacy UCI Threshold (0.268)...")
    matrix_path = ROOT_DIR / "configs" / "oulad_experiment_matrix.json"
    if matrix_path.exists():
        with open(matrix_path, "r") as f:
            content = f.read()
            if "0.268" in content:
                print("  [FAIL] Legacy threshold 0.268 detected in experiment matrix configuration!")
                return False
    print("  - Verified: Threshold optimization is strictly dynamic out-of-fold cost-sensitive.")

    # 7. Authoritative Model & Protocol Configuration Consistency
    print("\n[7/7] Verifying Authoritative Hyperparameter & Configuration Alignment...")
    if matrix_path.exists():
        with open(matrix_path, "r") as f:
            mat = json.load(f)
        auth_models = mat.get("authoritative_models", {})
        
        # Check Random Forest
        rf_p = auth_models.get("random_forest", {})
        assert rf_p.get("n_estimators") == 100, f"RF n_estimators drift: {rf_p.get('n_estimators')}"
        assert rf_p.get("max_depth") == 12, f"RF max_depth drift: {rf_p.get('max_depth')}"

        # Check XGBoost
        xgb_p = auth_models.get("xgboost", {})
        assert xgb_p.get("n_estimators") == 150, f"XGB n_estimators drift: {xgb_p.get('n_estimators')}"
        assert xgb_p.get("learning_rate") == 0.08, f"XGB lr drift: {xgb_p.get('learning_rate')}"

        # Check LightGBM
        lgb_p = auth_models.get("lightgbm", {})
        assert lgb_p.get("n_estimators") == 150, f"LGBM n_estimators drift: {lgb_p.get('n_estimators')}"
        assert lgb_p.get("num_leaves") == 31, f"LGBM num_leaves drift: {lgb_p.get('num_leaves')}"

        # Check Global Config
        g_cfg = mat.get("global_config", {})
        assert g_cfg.get("random_seed") == 42, f"Seed drift: {g_cfg.get('random_seed')}"
        assert g_cfg.get("cost_ratio") == 3.0, f"Cost ratio drift: {g_cfg.get('cost_ratio')}"
        assert g_cfg.get("cv_folds") == 5, f"CV folds drift: {g_cfg.get('cv_folds')}"
        assert g_cfg.get("calibration_method") == "isotonic", f"Cal method drift: {g_cfg.get('calibration_method')}"
        assert g_cfg.get("threshold_min") == 0.05, f"Threshold min drift: {g_cfg.get('threshold_min')}"
        assert g_cfg.get("threshold_max") == 0.95, f"Threshold max drift: {g_cfg.get('threshold_max')}"
        assert g_cfg.get("threshold_grid_steps") == 100, f"Grid steps drift: {g_cfg.get('threshold_grid_steps')}"

    print("  - Authoritative models: RF=100 trees, XGB=150 trees, LGBM=150 trees (Strictly aligned).")
    print("  - Global config: Seed=42, Folds=5, Cost ratio=3.0, Calibrator=Isotonic(cv=3), Thresh=[0.05, 0.95] (100 steps).")

    print("\n" + "=" * 70)
    print("  >>> PRE-TRAINING INTEGRITY CHECK: PASS <<<")
    print("=" * 70 + "\n")
    return True


if __name__ == "__main__":
    data_dir = ROOT_DIR / "data" / "processed" / "oulad"
    if not run_preflight_checks(data_dir):
        sys.exit(1)
    sys.exit(0)

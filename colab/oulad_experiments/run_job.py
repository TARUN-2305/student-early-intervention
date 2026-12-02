"""Command-line job runner for OULAD longitudinal early-warning experiments in Colab.

Supports flexible sharding, resuming completed experiments, and atomic persistence:
- Filter by checkpoint: week_4, week_8, week_12, or 'all'
- Filter by feature set: exp_a_static, exp_b_static_assessment, exp_c_static_vle, exp_d_full, or 'all'
- Filter by model: logistic_regression, random_forest, xgboost, lightgbm, or 'all'
- Filter by protocol: group_cv, presentation_holdout, or 'all'
- Filter by cohort: active, persistent, or 'all'
- Automatic skip of already completed experiments (idempotent resumability)
"""

import os
import sys
import json
import argparse
import time
from pathlib import Path

# Ensure root directory is on PYTHONPATH
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.models.oulad_experiments import OuladExperimentRunner, ExperimentConfig
from colab.oulad_experiments.verify_bundle import run_preflight_checks


def parse_args():
    parser = argparse.ArgumentParser(description="Run OULAD early-warning experiments in Colab.")
    parser.add_argument(
        "--checkpoint",
        choices=["week_4", "week_8", "week_12", "all"],
        default="all",
        help="Checkpoint to run (default: all)",
    )
    parser.add_argument(
        "--feature-set",
        choices=["exp_a_static", "exp_b_static_assessment", "exp_c_static_vle", "exp_d_full", "exp_e_no_demographics", "all"],
        default="all",
        help="Feature set ablation to run (default: all)",
    )
    parser.add_argument(
        "--model",
        choices=["logistic_regression", "random_forest", "xgboost", "lightgbm", "all"],
        default="all",
        help="Model to run (default: all)",
    )
    parser.add_argument(
        "--protocol",
        choices=["group_cv", "presentation_holdout", "all"],
        default="group_cv",
        help="Evaluation protocol (default: group_cv)",
    )
    parser.add_argument(
        "--cohort",
        choices=["active", "persistent", "all"],
        default="active",
        help="Cohort type (default: active)",
    )
    parser.add_argument(
        "--phase",
        choices=["Phase A", "Phase B", "Phase C", "Phase D", "all"],
        default="Phase A",
        help="Experiment Phase (default: Phase A)",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=str(ROOT_DIR / "data" / "processed" / "oulad"),
        help="Path to processed checkpoint Parquets",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(ROOT_DIR / "artifacts" / "experiments"),
        help="Output directory for results",
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="CPU thread limit per library (default: 4)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-run even if already completed",
    )
    return parser.parse_args()


def load_master_matrix() -> list:
    """Load the machine-readable experiment matrix."""
    matrix_path = ROOT_DIR / "configs" / "oulad_experiment_matrix.json"
    if not matrix_path.exists():
        raise FileNotFoundError(f"Matrix config not found at {matrix_path}")
    with open(matrix_path, "r") as f:
        data = json.load(f)
    return data["experiments"]


def is_experiment_completed(output_dir: Path, exp: dict) -> bool:
    """Check if experiment output directory exists with experiment_result.json."""
    result_path = (
        output_dir
        / exp["protocol"]
        / exp["cohort"]
        / exp["checkpoint"]
        / exp["feature_set"]
        / exp["model_name"]
        / "experiment_result.json"
    )
    return result_path.exists()


def main():
    args = parse_args()
    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 70)
    print("  OULAD EARLY-WARNING EXPERIMENT SHARD RUNNER")
    print("=" * 70)
    print(f"Target Filters:")
    print(f"  - Checkpoint:  {args.checkpoint}")
    print(f"  - Feature Set: {args.feature_set}")
    print(f"  - Model:       {args.model}")
    print(f"  - Protocol:    {args.protocol}")
    print(f"  - Cohort:      {args.cohort}")
    print(f"  - Phase:       {args.phase}")
    print(f"  - Output Dir:  {output_dir}")
    print("=" * 70)

    # 1. Run Pre-flight sanity checks
    if not run_preflight_checks(data_dir):
        print("\n[CRITICAL ERROR] Pre-flight checks failed! Aborting execution.")
        sys.exit(1)

    # 2. Filter experiments from master matrix
    all_experiments = load_master_matrix()
    selected_experiments = []

    for exp in all_experiments:
        if args.phase != "all" and not exp["phase"].startswith(args.phase):
            continue
        if args.checkpoint != "all" and exp["checkpoint"] != args.checkpoint:
            continue
        if args.feature_set != "all" and exp["feature_set"] != args.feature_set:
            continue
        if args.model != "all" and exp["model_name"] != args.model:
            continue
        if args.protocol != "all" and exp["protocol"] != args.protocol:
            continue
        if args.cohort != "all" and exp["cohort"] != args.cohort:
            continue
        selected_experiments.append(exp)

    print(f"\nFound {len(selected_experiments)} matching experiment(s) for this shard.")

    if not selected_experiments:
        print("No matching experiments found for the provided filters. Exiting.")
        return

    # 3. Instantiate Runner
    config = ExperimentConfig(n_threads=args.threads)
    runner = OuladExperimentRunner(base_data_dir=data_dir, output_dir=output_dir, config=config)

    # 4. Execute Shard
    completed_count = 0
    skipped_count = 0
    start_all = time.time()

    for idx, exp in enumerate(selected_experiments, 1):
        exp_id = exp["experiment_id"]
        if not args.force and is_experiment_completed(output_dir, exp):
            print(f"[{idx}/{len(selected_experiments)}] Skipping {exp_id} ({exp['checkpoint']}/{exp['feature_set']}/{exp['model_name']}) - ALREADY COMPLETED.")
            skipped_count += 1
            continue

        print(f"\n>>> Running [{idx}/{len(selected_experiments)}] {exp_id}: {exp['checkpoint']} | {exp['feature_set']} | {exp['model_name']} | {exp['protocol']}")
        try:
            res = runner.run_single_experiment(
                experiment_id=exp_id,
                checkpoint=exp["checkpoint"],
                feature_set=exp["feature_set"],
                model_name=exp["model_name"],
                protocol=exp["protocol"],
                cohort=exp["cohort"],
                phase=exp["phase"],
            )
            completed_count += 1
            print(f"    --> PR-AUC: {res.mean_pr_auc:.4f} +/- {res.std_pr_auc:.4f} | Calibrated Brier: {res.mean_brier_calibrated:.4f}")
        except Exception as e:
            print(f"    [ERROR] Experiment {exp_id} failed with error: {e}")
            import traceback
            traceback.print_exc()

    total_time = time.time() - start_all
    print("\n" + "=" * 70)
    print(f"  SHARD SUMMARY: {completed_count} ran, {skipped_count} skipped, in {total_time:.1f}s.")
    print(f"  Registry location: {output_dir / 'experiment_registry.json'}")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()

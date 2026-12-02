"""OULAD Longitudinal Experiment Runner & Model Ladder Execution Engine.

Executes the frozen experimental protocol defined in docs/EXPERIMENT_PROTOCOL.md.
Implements:
- Stratified Group 5-Fold CV on unique students (Protocol 1)
- 2013 -> 2014 chronological presentation holdout (Protocol 2)
- Dynamic Active vs. Persistent Cohort evaluation
- Staged ablations: Exp A (Static), Exp B (+Assess), Exp C (+VLE), Exp D (Full)
- Nested probability calibration (Isotonic regression)
- Nested cost-sensitive threshold optimization (C_FN:C_FP = 3:1)
- Comprehensive fairness auditing across sensitive demographics
- Full prediction & calibration artifact preservation for independent auditing
- Safe CPU thread management and T4 GPU auto-detection
"""

import os
import sys
import json
import time
import hashlib
import platform
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import (
    precision_recall_curve,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    fbeta_score,
    recall_score,
    precision_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV, calibration_curve

# Import tree boosting libraries if available
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False

from src.models.oulad_manifests import (
    FEATURE_MANIFESTS,
    CATEGORICAL_FEATURES,
    FORBIDDEN_COLUMNS,
    ASSESSMENT_SCORE_FEATURES,
)
from src.models.thresholds import CostSensitiveThresholdOptimizer
from src.models.fairness import SubgroupFairnessAuditor
from src.models.fairness_audit import AUDIT_ATTRIBUTES, audit_pooled
from src.utils.logging import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Thread & Resource Governor
# ---------------------------------------------------------------------------
def configure_thread_limits(n_threads: int = 4) -> None:
    """Prevent CPU thread oversubscription across OpenMP, MKL, NumExpr, and BLAS."""
    t_str = str(n_threads)
    os.environ["OMP_NUM_THREADS"] = t_str
    os.environ["MKL_NUM_THREADS"] = t_str
    os.environ["OPENBLAS_NUM_THREADS"] = t_str
    os.environ["VECLIB_MAXIMUM_THREADS"] = t_str
    os.environ["NUMEXPR_NUM_THREADS"] = t_str


def detect_hardware_environment() -> Dict[str, Any]:
    """Inspect CPU, RAM, CUDA GPU, and OS environment."""
    env_info = {
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "has_cuda": False,
        "gpu_name": None,
        "gpu_count": 0,
    }
    try:
        import torch
        if torch.cuda.is_available():
            env_info["has_cuda"] = True
            env_info["gpu_count"] = torch.cuda.device_count()
            env_info["gpu_name"] = torch.cuda.get_device_name(0)
    except ImportError:
        pass
    return env_info


# ---------------------------------------------------------------------------
# Experiment Configuration & Data Structures
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ExperimentConfig:
    random_seed: int = 42
    n_splits: int = 5
    cost_ratio: float = 3.0
    calibration_method: str = "isotonic"
    calibration_cv: int = 3
    threshold_grid_steps: int = 100
    n_threads: int = 4


@dataclass
class FoldArtifacts:
    fold_idx: int
    pr_auc: float
    roc_auc: float
    brier_raw: float
    brier_calibrated: float
    optimal_threshold: float
    recall: float
    precision: float
    f2_score: float
    confusion_matrix: Dict[str, int]
    threshold_sweep_data: Dict[str, Any]
    calibration_curve_data: Dict[str, Any]
    fairness_audit: Dict[str, Any]
    test_predictions: pd.DataFrame


@dataclass
class ExperimentResult:
    experiment_id: str
    phase: str
    checkpoint: str
    feature_set: str
    model_name: str
    protocol: str
    cohort: str
    has_assessment_scores: bool
    config: Dict[str, Any]
    hardware_env: Dict[str, Any]
    model_params: Dict[str, Any]
    mean_pr_auc: float
    std_pr_auc: float
    mean_roc_auc: float
    mean_brier_raw: float
    mean_brier_calibrated: float
    mean_recall: float
    mean_precision: float
    mean_f2: float
    mean_threshold: float
    fold_summaries: List[Dict[str, Any]]
    fairness_aggregate: Dict[str, Any]
    novel_2014_metrics: Optional[Dict[str, Any]] = None
    fairness_method: str = "pooled_out_of_fold_v2"


# ---------------------------------------------------------------------------
# Preprocessing Pipeline Builder
# ---------------------------------------------------------------------------
def build_preprocessor(feature_cols: List[str]) -> ColumnTransformer:
    """Build leakage-safe preprocessing pipeline for numeric and categorical features."""
    cat_cols = [c for c in feature_cols if c in CATEGORICAL_FEATURES]
    num_cols = [c for c in feature_cols if c not in CATEGORICAL_FEATURES]

    transformers = []
    if num_cols:
        num_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("num", num_pipeline, num_cols))

    if cat_cols:
        cat_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="constant", fill_value="Missing")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ])
        transformers.append(("cat", cat_pipeline, cat_cols))

    return ColumnTransformer(transformers=transformers, remainder="drop")


# ---------------------------------------------------------------------------
# Frozen Model Factory
# ---------------------------------------------------------------------------
def build_model_instance(model_name: str, random_seed: int, n_threads: int, use_gpu: bool = False):
    """Instantiate the frozen model with authoritative hyperparameters."""
    if model_name == "logistic_regression":
        return LogisticRegression(
            penalty="l2",
            C=1.0,
            max_iter=1000,
            class_weight="balanced",
            random_state=random_seed,
            n_jobs=n_threads,
        )

    elif model_name == "random_forest":
        return RandomForestClassifier(
            n_estimators=100,
            max_depth=12,
            min_samples_split=10,
            class_weight="balanced",
            random_state=random_seed,
            n_jobs=n_threads,
        )

    elif model_name == "xgboost":
        if not HAS_XGBOOST:
            raise ImportError("xgboost package is required for XGBoost experiments.")
        tree_method = "hist"
        device = "cuda" if use_gpu else "cpu"
        return xgb.XGBClassifier(
            n_estimators=150,
            max_depth=5,
            learning_rate=0.08,
            subsample=0.8,
            colsample_bytree=0.8,
            tree_method=tree_method,
            device=device,
            random_state=random_seed,
            n_jobs=n_threads,
            eval_metric="logloss",
        )

    elif model_name == "lightgbm":
        if not HAS_LIGHTGBM:
            raise ImportError("lightgbm package is required for LightGBM experiments.")
        # Standard LightGBM wheels on PyPI/Colab require OpenCL to support device='gpu'.
        # To ensure 100% stable execution across all environments without altering hyperparameters,
        # LightGBM uses high-performance OpenMP CPU parallelism unless device is explicitly configured.
        return lgb.LGBMClassifier(
            n_estimators=150,
            max_depth=6,
            num_leaves=31,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            class_weight="balanced",
            random_state=random_seed,
            n_jobs=n_threads,
            verbose=-1,
        )

    else:
        raise ValueError(f"Unknown model_name: {model_name}")


# ---------------------------------------------------------------------------
# Comprehensive Subgroup Fairness Evaluator
# ---------------------------------------------------------------------------
def audit_subgroup_fairness(
    df_eval: pd.DataFrame,
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float,
) -> Dict[str, Any]:
    """Conduct fairness audit across Gender, Disability, IMD Band, and Age Band."""
    y_pred = (y_prob >= threshold).astype(int)
    attributes = ["gender", "disability", "imd_band", "age_band"]
    fairness_report = {}

    for attr in attributes:
        if attr not in df_eval.columns:
            continue
        # Convert Categorical series to object/str safely before fillna to prevent TypeError:
        # 'Cannot setitem on a Categorical with a new category (Missing), set the categories first'
        series = df_eval[attr].astype(object).fillna("Missing").astype(str)
        groups = series.unique()
        group_stats = {}
        recalls = []
        fprs = []

        for grp in groups:
            mask = (series == grp).values
            n_grp = int(np.sum(mask))
            if n_grp == 0:
                continue

            y_t_grp = y_true[mask]
            y_p_grp = y_prob[mask]
            y_pred_grp = y_pred[mask]
            n_pos = int(np.sum(y_t_grp == 1))

            rec = float(recall_score(y_t_grp, y_pred_grp, zero_division=0)) if n_pos > 0 else 0.0
            prec = float(precision_score(y_t_grp, y_pred_grp, zero_division=0)) if np.sum(y_pred_grp == 1) > 0 else 0.0
            
            # Confusion matrix
            tn, fp, fn, tp = confusion_matrix(y_t_grp, y_pred_grp, labels=[0, 1]).ravel()
            fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
            brier = float(brier_score_loss(y_t_grp, y_p_grp))

            recalls.append(rec)
            fprs.append(fpr)

            group_stats[grp] = {
                "n_samples": n_grp,
                "n_positive": n_pos,
                "recall": round(rec, 4),
                "precision": round(prec, 4),
                "fpr": round(fpr, 4),
                "brier": round(brier, 4),
                "small_sample_warning": n_grp < 250,
            }

        max_rec_disp = float(max(recalls) - min(recalls)) if recalls else 0.0
        max_fpr_disp = float(max(fprs) - min(fprs)) if fprs else 0.0
        violation = max_rec_disp > 0.15

        fairness_report[attr] = {
            "groups": group_stats,
            "max_recall_disparity": round(max_rec_disp, 4),
            "max_fpr_disparity": round(max_fpr_disp, 4),
            "fairness_violation": violation,
        }

    return fairness_report


# ---------------------------------------------------------------------------
# Core Experiment Runner Class
# ---------------------------------------------------------------------------
class OuladExperimentRunner:
    """Coordinates single-cell execution of the frozen OULAD experiment matrix."""

    def __init__(self, base_data_dir: Path, output_dir: Path, config: ExperimentConfig = ExperimentConfig()):
        self.base_data_dir = Path(base_data_dir)
        self.output_dir = Path(output_dir)
        self.config = config
        self.hardware_env = detect_hardware_environment()
        configure_thread_limits(self.config.n_threads)

        # Cache loaded checkpoint DataFrames to avoid redundant I/O
        self._checkpoint_cache: Dict[str, pd.DataFrame] = {}
        self._student_fold_cache: Optional[Dict[int, int]] = None

    def load_checkpoint_data(self, checkpoint: str, cohort: str) -> pd.DataFrame:
        """Load parquet checkpoint and apply cohort filtering."""
        cache_key = f"{checkpoint}_{cohort}"
        if cache_key in self._checkpoint_cache:
            return self._checkpoint_cache[cache_key].copy()

        p = self.base_data_dir / f"oulad_checkpoint_{checkpoint}.parquet"
        if not p.exists():
            # Fallback to csv if parquet not present
            p_csv = self.base_data_dir / f"oulad_checkpoint_{checkpoint}.csv"
            if not p_csv.exists():
                raise FileNotFoundError(f"Checkpoint file not found: {p} or {p_csv}")
            df = pd.read_csv(p_csv)
        else:
            df = pd.read_parquet(p)

        # Apply cohort filtering
        if cohort == "persistent":
            # Cohort active at Week 12 (cutoff=84): date_unregistration > 84 or null
            df = df[df["date_unregistration"].isnull() | (df["date_unregistration"] > 84)].copy()

        self._checkpoint_cache[cache_key] = df
        return df.copy()

    def get_or_compute_student_folds(self) -> Dict[int, int]:
        """Compute StratifiedGroupKFold on unique students once and freeze mapping."""
        if self._student_fold_cache is not None:
            return self._student_fold_cache

        df_w4 = self.load_checkpoint_data("week_4", "active")
        unique_students = df_w4[["id_student", "target_risk"]].drop_duplicates(subset=["id_student"])
        sgkf = StratifiedGroupKFold(
            n_splits=self.config.n_splits,
            shuffle=True,
            random_state=self.config.random_seed,
        )

        mapping = {}
        for fold_idx, (_, val_idx) in enumerate(
            sgkf.split(unique_students, unique_students["target_risk"], groups=unique_students["id_student"])
        ):
            val_studs = unique_students.iloc[val_idx]["id_student"].values
            for s in val_studs:
                mapping[s] = fold_idx

        self._student_fold_cache = mapping
        return mapping

    def run_single_experiment(
        self,
        experiment_id: str,
        checkpoint: str,
        feature_set: str,
        model_name: str,
        protocol: str = "group_cv",
        cohort: str = "active",
        phase: str = "Phase A",
    ) -> ExperimentResult:
        """Executes a single experiment cell with nested calibration and thresholding."""
        logger.info(f"=== Starting {experiment_id} | {checkpoint} | {feature_set} | {model_name} | {protocol} ===")
        start_time = time.time()

        # 1. Load data
        df = self.load_checkpoint_data(checkpoint, cohort)
        feature_cols = FEATURE_MANIFESTS[feature_set]

        # Invariant checks
        overlap = set(feature_cols).intersection(FORBIDDEN_COLUMNS)
        if overlap:
            raise ValueError(f"Forbidden columns present in feature set: {overlap}")

        has_scores = feature_set in ["exp_b_static_assessment", "exp_d_full"]
        model_instance_sample = build_model_instance(model_name, self.config.random_seed, self.config.n_threads)
        model_params = model_instance_sample.get_params()

        fold_results: List[FoldArtifacts] = []

        if protocol == "group_cv":
            # Map student folds
            student_to_fold = self.get_or_compute_student_folds()
            df["fold"] = df["id_student"].map(student_to_fold)

            for f_idx in range(self.config.n_splits):
                logger.info(f"[{experiment_id}] Processing fold {f_idx + 1}/{self.config.n_splits}...")
                train_mask = (df["fold"] != f_idx).values
                test_mask = (df["fold"] == f_idx).values

                df_train = df[train_mask]
                df_test = df[test_mask]

                fold_art = self._train_and_evaluate_fold(
                    fold_idx=f_idx,
                    df_train=df_train,
                    df_test=df_test,
                    feature_cols=feature_cols,
                    model_name=model_name,
                )
                fold_results.append(fold_art)

        elif protocol == "presentation_holdout":
            # 2013 train -> 2014 test
            df_train = df[df["code_presentation"].str.startswith("2013")].copy()
            df_test = df[df["code_presentation"].str.startswith("2014")].copy()

            fold_art = self._train_and_evaluate_fold(
                fold_idx=0,
                df_train=df_train,
                df_test=df_test,
                feature_cols=feature_cols,
                model_name=model_name,
            )
            fold_results.append(fold_art)

        # 2. Aggregate metrics across folds
        mean_pr_auc = float(np.mean([f.pr_auc for f in fold_results]))
        std_pr_auc = float(np.std([f.pr_auc for f in fold_results]))
        mean_roc_auc = float(np.mean([f.roc_auc for f in fold_results]))
        mean_brier_raw = float(np.mean([f.brier_raw for f in fold_results]))
        mean_brier_calibrated = float(np.mean([f.brier_calibrated for f in fold_results]))
        mean_recall = float(np.mean([f.recall for f in fold_results]))
        mean_precision = float(np.mean([f.precision for f in fold_results]))
        mean_f2 = float(np.mean([f.f2_score for f in fold_results]))
        mean_threshold = float(np.mean([f.optimal_threshold for f in fold_results]))

        # Novel 2014 students metric if chronological holdout
        novel_metrics = None
        if protocol == "presentation_holdout":
            studs_2013 = set(df_train["id_student"])
            test_preds = fold_results[0].test_predictions
            novel_mask = ~test_preds["id_student"].isin(studs_2013)
            novel_df = test_preds[novel_mask]
            if len(novel_df) > 0:
                y_t = novel_df["y_true"].values
                y_p = novel_df["y_prob_calibrated"].values
                novel_metrics = {
                    "novel_n": int(len(novel_df)),
                    "novel_pr_auc": round(float(average_precision_score(y_t, y_p)), 4),
                    "novel_brier": round(float(brier_score_loss(y_t, y_p)), 4),
                }

        # Subgroup fairness summary (Fold 0 or average)
        # Fairness on ALL out-of-fold predictions (not fold 0), excluding unknown/small groups
        # from the headline gap. Legacy keys are kept so the consolidation scripts still work.
        fairness_summary = self._pooled_fairness(df, fold_results)

        fold_summaries = []
        for f in fold_results:
            fold_summaries.append({
                "fold_idx": f.fold_idx,
                "pr_auc": round(f.pr_auc, 4),
                "roc_auc": round(f.roc_auc, 4),
                "brier_raw": round(f.brier_raw, 4),
                "brier_calibrated": round(f.brier_calibrated, 4),
                "optimal_threshold": round(f.optimal_threshold, 4),
                "recall": round(f.recall, 4),
                "precision": round(f.precision, 4),
                "f2_score": round(f.f2_score, 4),
                "confusion_matrix": f.confusion_matrix,
            })

        exp_result = ExperimentResult(
            experiment_id=experiment_id,
            phase=phase,
            checkpoint=checkpoint,
            feature_set=feature_set,
            model_name=model_name,
            protocol=protocol,
            cohort=cohort,
            has_assessment_scores=has_scores,
            config=asdict(self.config),
            hardware_env=self.hardware_env,
            model_params=model_params,
            mean_pr_auc=round(mean_pr_auc, 4),
            std_pr_auc=round(std_pr_auc, 4),
            mean_roc_auc=round(mean_roc_auc, 4),
            mean_brier_raw=round(mean_brier_raw, 4),
            mean_brier_calibrated=round(mean_brier_calibrated, 4),
            mean_recall=round(mean_recall, 4),
            mean_precision=round(mean_precision, 4),
            mean_f2=round(mean_f2, 4),
            mean_threshold=round(mean_threshold, 4),
            fold_summaries=fold_summaries,
            fairness_aggregate=fairness_summary,
            novel_2014_metrics=novel_metrics,
        )

        # 3. Persist Auditable Artifacts
        self._persist_artifacts(exp_result, fold_results)

        duration = time.time() - start_time
        logger.info(f"[{experiment_id}] Completed in {duration:.1f}s | Mean PR-AUC: {mean_pr_auc:.4f} | Calibrated Brier: {mean_brier_calibrated:.4f}")
        return exp_result

    @staticmethod
    def _pooled_fairness(df: pd.DataFrame, fold_results: List[FoldArtifacts]) -> Dict[str, Any]:
        keys = ["id_student", "code_module", "code_presentation"]
        attrs = [a for a in AUDIT_ATTRIBUTES if a in df.columns]
        pooled = pd.concat([f.test_predictions for f in fold_results], ignore_index=True)
        pooled = pooled.astype({"code_module": str, "code_presentation": str})
        demo = df[keys + attrs].astype({"code_module": str, "code_presentation": str})
        pooled = pooled.merge(demo, on=keys, how="left").rename(columns={"y_prob_calibrated": "y_prob"})
        report = audit_pooled(pooled, attributes=attrs)
        for res in report.values():
            res["max_recall_disparity"] = res["recall_gap"]
            res["max_fpr_disparity"] = res["fpr_gap"]
            res["fairness_violation"] = res["flagged"]
        return report

    def _train_and_evaluate_fold(
        self,
        fold_idx: int,
        df_train: pd.DataFrame,
        df_test: pd.DataFrame,
        feature_cols: List[str],
        model_name: str,
    ) -> FoldArtifacts:
        """Executes the strict outer/inner evaluation pipeline for a single fold."""
        # 1. Extract X and y
        X_train_raw = df_train[feature_cols]
        y_train = df_train["target_risk"].values.astype(int)

        X_test_raw = df_test[feature_cols]
        y_test = df_test["target_risk"].values.astype(int)

        # 2. Fit preprocessing strictly on train
        preprocessor = build_preprocessor(feature_cols)
        X_train_proc = preprocessor.fit_transform(X_train_raw)
        X_test_proc = preprocessor.transform(X_test_raw)

        # 3. Fit base model
        use_gpu = self.hardware_env.get("has_cuda", False)
        base_model = build_model_instance(model_name, self.config.random_seed + fold_idx, self.config.n_threads, use_gpu)
        base_model.fit(X_train_proc, y_train)

        # Raw probabilities
        y_train_raw_prob = base_model.predict_proba(X_train_proc)[:, 1]
        y_test_raw_prob = base_model.predict_proba(X_test_proc)[:, 1]

        # 4. Fit calibration strictly on train via CalibratedClassifierCV
        # Using cv=3 inner CV splits over X_train_proc
        calibrator = CalibratedClassifierCV(
            estimator=base_model,
            method=self.config.calibration_method,
            cv=self.config.calibration_cv,
        )
        calibrator.fit(X_train_proc, y_train)

        # Calibrated probabilities
        y_train_cal_prob = calibrator.predict_proba(X_train_proc)[:, 1]
        y_test_cal_prob = calibrator.predict_proba(X_test_proc)[:, 1]

        # 5. Threshold optimization strictly on inner validation (X_train_proc)
        threshold_optimizer = CostSensitiveThresholdOptimizer(c_fn_to_fp_ratio=self.config.cost_ratio)
        thresh_res = threshold_optimizer.optimize_threshold(y_train, y_train_cal_prob)
        opt_threshold = thresh_res["optimal_threshold"]

        # 6. Evaluate strictly on untouched test partition
        y_test_pred = (y_test_cal_prob >= opt_threshold).astype(int)

        pr_auc = float(average_precision_score(y_test, y_test_cal_prob))
        roc_auc = float(roc_auc_score(y_test, y_test_cal_prob))
        brier_raw = float(brier_score_loss(y_test, y_test_raw_prob))
        brier_cal = float(brier_score_loss(y_test, y_test_cal_prob))

        rec = float(recall_score(y_test, y_test_pred, zero_division=0))
        prec = float(precision_score(y_test, y_test_pred, zero_division=0))
        f2 = float(fbeta_score(y_test, y_test_pred, beta=2.0, zero_division=0))

        tn, fp, fn, tp = confusion_matrix(y_test, y_test_pred, labels=[0, 1]).ravel()
        cm_dict = {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}

        # Calibration curve data (10 bins)
        prob_true, prob_pred = calibration_curve(y_test, y_test_cal_prob, n_bins=10)
        cal_curve_data = {
            "prob_true": prob_true.tolist(),
            "prob_pred": prob_pred.tolist(),
        }

        # Subgroup fairness audit on test fold
        fairness_audit = audit_subgroup_fairness(df_test, y_test, y_test_cal_prob, opt_threshold)

        # Test predictions dataframe for independent auditing
        test_preds = pd.DataFrame({
            "id_student": df_test["id_student"].values,
            "code_module": df_test["code_module"].values,
            "code_presentation": df_test["code_presentation"].values,
            "y_true": y_test,
            "y_prob_raw": np.round(y_test_raw_prob, 5),
            "y_prob_calibrated": np.round(y_test_cal_prob, 5),
            "y_pred": y_test_pred,
            "fold": fold_idx,
        })

        return FoldArtifacts(
            fold_idx=fold_idx,
            pr_auc=pr_auc,
            roc_auc=roc_auc,
            brier_raw=brier_raw,
            brier_calibrated=brier_cal,
            optimal_threshold=opt_threshold,
            recall=rec,
            precision=prec,
            f2_score=f2,
            confusion_matrix=cm_dict,
            threshold_sweep_data=thresh_res,
            calibration_curve_data=cal_curve_data,
            fairness_audit=fairness_audit,
            test_predictions=test_preds,
        )

    def _persist_artifacts(self, result: ExperimentResult, fold_artifacts: List[FoldArtifacts]) -> None:
        """Persist structured JSON metrics, calibration curves, threshold sweeps, and predictions."""
        # Folder hierarchy: artifacts/experiments/<protocol>/<cohort>/<checkpoint>/<feature_set>/<model_name>/
        exp_dir = (
            self.output_dir
            / result.protocol
            / result.cohort
            / result.checkpoint
            / result.feature_set
            / result.model_name
        )
        exp_dir.mkdir(parents=True, exist_ok=True)

        # 1. Summary metadata JSON
        meta_path = exp_dir / "experiment_result.json"
        with open(meta_path, "w") as f:
            json.dump(asdict(result), f, indent=2)

        # 2. Concatenated outer test predictions
        all_preds = pd.concat([f.test_predictions for f in fold_artifacts], ignore_index=True)
        preds_path = exp_dir / "test_predictions.parquet"
        all_preds.to_parquet(preds_path, index=False)

        # Also save CSV for lightweight inspectability
        preds_csv_path = exp_dir / "test_predictions.csv"
        all_preds.to_csv(preds_csv_path, index=False)

        # 3. Calibration & Threshold curve data
        curves_data = {
            "experiment_id": result.experiment_id,
            "folds": [
                {
                    "fold_idx": f.fold_idx,
                    "optimal_threshold": f.optimal_threshold,
                    "threshold_sweep": f.threshold_sweep_data,
                    "calibration_curve": f.calibration_curve_data,
                }
                for f in fold_artifacts
            ],
        }
        curves_path = exp_dir / "calibration_and_threshold_curves.json"
        with open(curves_path, "w") as f:
            json.dump(curves_data, f, indent=2)

        # 4. Update master registry
        self._update_master_registry(result, exp_dir)

    def _update_master_registry(self, result: ExperimentResult, exp_dir: Path) -> None:
        """Atomically append result entry to master experiment_registry.json."""
        registry_path = self.output_dir / "experiment_registry.json"
        registry = {}
        if registry_path.exists():
            try:
                with open(registry_path, "r") as f:
                    registry = json.load(f)
            except Exception:
                registry = {}

        registry[result.experiment_id] = {
            "experiment_id": result.experiment_id,
            "phase": result.phase,
            "checkpoint": result.checkpoint,
            "feature_set": result.feature_set,
            "model_name": result.model_name,
            "protocol": result.protocol,
            "cohort": result.cohort,
            "has_assessment_scores": result.has_assessment_scores,
            "mean_pr_auc": result.mean_pr_auc,
            "std_pr_auc": result.std_pr_auc,
            "mean_roc_auc": result.mean_roc_auc,
            "mean_brier_calibrated": result.mean_brier_calibrated,
            "mean_recall": result.mean_recall,
            "mean_precision": result.mean_precision,
            "mean_f2": result.mean_f2,
            "mean_threshold": result.mean_threshold,
            "fairness_violation": any(
                f.get("fairness_violation", False) for f in result.fairness_aggregate.values()
            ),
            "artifact_dir": str(exp_dir.as_posix()),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
            "status": "COMPLETED",
        }

        # Write atomically
        temp_path = registry_path.with_suffix(".tmp")
        with open(temp_path, "w") as f:
            json.dump(registry, f, indent=2)
        temp_path.replace(registry_path)

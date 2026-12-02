"""Choose, train, verify and save the served model for each checkpoint.

Selection rule (written into each model card):
  1. Candidates are feature sets D (all) and E (no protected demographics) x the four
     model families, scored on the 2013 -> 2014 out-of-time holdout already on disk.
  2. Keep candidates within 0.01 PR-AUC of the best.
  3. Among those, pick the smallest pooled area-deprivation (IMD) false-positive-rate gap;
     gaps within 0.02 count as a tie, broken toward set E, then the simpler model.

The chosen configuration is retrained on the 2013 presentations with the exact runner
recipe and must reproduce the recorded holdout PR-AUC within 0.005 (else the script
stops). Outputs per checkpoint in models/academic/<checkpoint>/:
  model.joblib, model_card.json, cohort.parquet (2014 students, scored and explained).

Run from the repo root:  .venv\\Scripts\\python.exe scripts/train_serving_models.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.academic.explain import ModelExplainer  # noqa: E402
from src.academic.tiers import assign_tier  # noqa: E402
from src.academic.training import evaluate, fit_serving_artifact, predict_proba  # noqa: E402
from src.data.oulad_pipeline import CHECKPOINTS  # noqa: E402
from src.models.fairness_audit import audit_pooled  # noqa: E402
from src.models.oulad_manifests import FEATURE_MANIFESTS, PROTECTED_ATTRIBUTES  # noqa: E402
from src.utils.config import config  # noqa: E402

FEATURE_SETS = ["exp_d_full", "exp_e_no_demographics"]
MODELS = ["logistic_regression", "random_forest", "xgboost", "lightgbm"]
SIMPLICITY = {m: i for i, m in enumerate(MODELS)}  # LR simplest
PR_AUC_MARGIN = 0.01
FAIRNESS_TIE = 0.02
REPRO_TOLERANCE = 0.005
KEYS = ["id_student", "code_module", "code_presentation"]

LIMITATIONS = [
    "Trained on UK Open University distance learners (OULAD, 2013); it is not trained on, or valid for, RVCE students.",
    "Predicts non-completion (Fail or Withdrawn), not marks or grades.",
    "Assessment scores are assumed known on the submission day; real marking delays would make early estimates less informed.",
    "Calibrated probabilities reflect the OULAD base rate (about 40%); they do not transfer to a population with a different base rate.",
    "False-alarm rates differ between groups even though demographics are not inputs. On the 2014 holdout the largest gap is by gender (female students get about 15 points more false alarms); students from more deprived areas also get more. See the fairness section. Every flag is a prompt for a supportive human check-in, never an automated decision.",
    "SHAP explains the model's reasoning, not the causes of a student's situation; the what-if tool shows model responses, not guaranteed outcomes.",
]


def load_checkpoint(cp: str) -> pd.DataFrame:
    df = pd.read_parquet(config.DATA_PROCESSED_DIR / "oulad" / f"oulad_checkpoint_{cp}.parquet")
    return df.astype({"code_module": str, "code_presentation": str})


def candidate_table(cp: str, df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    demo = df[KEYS + ["gender", "disability", "age_band", "imd_band"]]
    for fs in FEATURE_SETS:
        for m in MODELS:
            d = config.EXPERIMENTS_DIR / "presentation_holdout" / "active" / cp / fs / m
            res = json.loads((d / "experiment_result.json").read_text(encoding="utf-8"))
            preds = pd.read_parquet(d / "test_predictions.parquet").astype({"code_module": str, "code_presentation": str})
            merged = preds.merge(demo, on=KEYS, how="left").rename(columns={"y_prob_calibrated": "y_prob"})
            imd = audit_pooled(merged, attributes=["imd_band"], n_boot=200)["imd_band"]
            rows.append({"feature_set": fs, "model_name": m, "holdout_pr_auc": res["mean_pr_auc"],
                         "imd_fpr_gap": imd["fpr_gap"], "imd_recall_gap": imd["recall_gap"]})
    return pd.DataFrame(rows)


def choose(table: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    best = table.holdout_pr_auc.max()
    t = table.assign(within_margin=table.holdout_pr_auc >= best - PR_AUC_MARGIN)
    pool = t[t.within_margin].copy()
    fair_best = pool.imd_fpr_gap.min()
    pool = pool[pool.imd_fpr_gap <= fair_best + FAIRNESS_TIE].copy()
    pool["prefers_e"] = (pool.feature_set != "exp_e_no_demographics").astype(int)
    pool["simplicity"] = pool.model_name.map(SIMPLICITY)
    chosen = pool.sort_values(["prefers_e", "imd_fpr_gap", "simplicity"]).iloc[0]
    return chosen, t


def main() -> None:
    out_root = config.ACADEMIC_MODELS_DIR
    summary = []
    for cp in config.CHECKPOINT_NAMES:
        spec = CHECKPOINTS[cp]
        t0 = time.perf_counter()
        df = load_checkpoint(cp)
        table = candidate_table(cp, df)
        chosen, table = choose(table)
        fs, model_name = chosen.feature_set, chosen.model_name
        print(f"\n[{cp}] candidates:\n{table.round(4).to_string(index=False)}\n -> chosen: {fs} / {model_name}")

        train = df[df.code_presentation.str.startswith(config.SERVING_TRAIN_PREFIX)]
        test = df[df.code_presentation.str.startswith(config.DEMO_PRESENTATION_PREFIX)].copy()
        artifact = fit_serving_artifact(train, FEATURE_MANIFESTS[fs], model_name, cp, fs, spec.cutoff_day)
        metrics = evaluate(artifact, test)
        diff = abs(metrics["pr_auc"] - float(chosen.holdout_pr_auc))
        print(f"[{cp}] retrained holdout PR-AUC {metrics['pr_auc']} vs recorded {chosen.holdout_pr_auc} (diff {diff:.4f})")
        if diff > REPRO_TOLERANCE:
            raise SystemExit(f"[{cp}] reproduction failed: diff {diff:.4f} > {REPRO_TOLERANCE}")

        # Score and explain the 2014 cohort once, offline
        t_score = time.perf_counter()
        probs = predict_proba(artifact, test)
        test["probability"] = np.round(probs, 4)
        test["tier"] = [assign_tier(float(p), artifact["threshold"]) for p in probs]
        explainer = ModelExplainer(artifact)
        test["top_drivers"] = [json.dumps(d) for d in explainer.drivers(test, top_k=3)]
        score_seconds = time.perf_counter() - t_score

        preds = test[KEYS + ["gender", "disability", "age_band", "imd_band"]].copy()
        preds["y_true"] = test.target_risk.astype(int).to_numpy()
        preds["y_prob"] = probs
        preds["y_pred"] = (probs >= artifact["threshold"]).astype(int)
        fairness = audit_pooled(preds)

        folder = out_root / cp
        folder.mkdir(parents=True, exist_ok=True)
        joblib.dump(artifact, folder / "model.joblib", compress=3)
        keep = KEYS + list(dict.fromkeys(FEATURE_MANIFESTS["exp_d_full"] + artifact["feature_cols"])) + [
            "assessments_due_count", "pre_course_active_days", "module_presentation_length",
            "final_result", "target_risk", "probability", "tier", "top_drivers"]
        test[list(dict.fromkeys(keep))].to_parquet(folder / "cohort.parquet", index=False)

        median_len = float(df.module_presentation_length.median())
        card = {
            "checkpoint": cp,
            "cutoff_day": spec.cutoff_day,
            "share_of_course": round(spec.cutoff_day / median_len, 3),
            "target": "Not completing the course: OULAD final_result is Fail or Withdrawn",
            "model_name": model_name,
            "feature_set": fs,
            "uses_protected_attributes": bool(set(artifact["feature_cols"]) & PROTECTED_ATTRIBUTES),
            "features": artifact["feature_cols"],
            "selection": {
                "rule": ("Among feature sets D and E x 4 model families on the 2013->2014 holdout, keep those within "
                         f"{PR_AUC_MARGIN} PR-AUC of the best; pick the smallest pooled IMD false-positive-rate gap "
                         f"(within {FAIRNESS_TIE} is a tie, broken toward set E, then the simpler model)."),
                "candidates": table.round(4).to_dict(orient="records"),
            },
            "training": {k: artifact[k] for k in ("train_presentations", "train_rows", "train_base_rate",
                                                  "train_seconds", "trained_at", "versions")},
            "threshold": round(artifact["threshold"], 4),
            "priority_prob": artifact["priority_prob"],
            "holdout_2014": {**metrics, "recorded_experiment_pr_auc": float(chosen.holdout_pr_auc),
                             "reproduction_diff": round(diff, 4)},
            "fairness_holdout_2014": fairness,
            "artifact_bytes": (folder / "model.joblib").stat().st_size,
            "cohort_scoring_seconds": round(score_seconds, 2),
            "limitations": LIMITATIONS,
            "intended_use": "Prompting supportive mentor check-ins in a demonstration on public OULAD data. Not for decisions about real students.",
        }
        (folder / "model_card.json").write_text(json.dumps(card, indent=2, default=str), encoding="utf-8")
        summary.append({"checkpoint": cp, "model": model_name, "feature_set": fs, "pr_auc": metrics["pr_auc"],
                        "brier": metrics["brier_calibrated"], "threshold": round(artifact["threshold"], 3),
                        "flag_rate": metrics["flag_rate"], "imd_fpr_gap": fairness["imd_band"]["fpr_gap"],
                        "train_s": artifact["train_seconds"], "score_explain_s": round(score_seconds, 1),
                        "total_s": round(time.perf_counter() - t0, 1),
                        "artifact_kb": round(card["artifact_bytes"] / 1024, 1)})

    print("\n" + pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()

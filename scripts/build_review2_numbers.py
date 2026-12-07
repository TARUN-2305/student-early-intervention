"""Collect every number used in the Review 2 report and slides into artifacts/review2/numbers.json.

Sources (all produced by code in this repo):
  data/processed/oulad/oulad_checkpoint_<cp>.parquet       dataset sizes and base rates
  artifacts/experiments/phase_{a,b,c}_master_results.csv   the 144 research runs (Colab)
  artifacts/experiments/presentation_holdout|group_cv/**/exp_e_no_demographics  the 24 local Exp E runs
  artifacts/review2/fairness_pooled.csv                    pooled fairness re-audit
  models/academic/<cp>/model_card.json                     the served models
  artifacts/review2/eval/summary.json                      simulated-student evaluation
  artifacts/review2/resources/resources.json               time, memory and estimated energy

    .venv\\Scripts\\python.exe scripts/build_review2_numbers.py

If a source is missing, its section says so instead of inventing a value.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.utils.config import config  # noqa: E402

OUT = ROOT / "artifacts" / "review2"
EXP = ROOT / "artifacts" / "experiments"
CPS = ["week_4", "week_8", "week_12"]
MODELS = ["logistic_regression", "random_forest", "xgboost", "lightgbm"]


def r4(x: Any) -> Any:
    return round(float(x), 4) if x is not None and pd.notna(x) else None


def dataset() -> dict[str, Any]:
    out: dict[str, Any] = {"source": "OULAD (Kuzilek et al., 2017), processed by src/data/oulad_pipeline.py"}
    for cp in CPS:
        df = pd.read_parquet(config.DATA_PROCESSED_DIR / "oulad" / f"oulad_checkpoint_{cp}.parquet",
                             columns=["code_presentation", "target_risk"])
        tr = df[df.code_presentation.str.startswith("2013")]
        te = df[df.code_presentation.str.startswith("2014")]
        out[cp] = {"rows": int(len(df)), "base_rate": r4(df.target_risk.mean()),
                   "rows_2013": int(len(tr)), "rows_2014": int(len(te)),
                   "base_rate_2013": r4(tr.target_risk.mean()), "base_rate_2014": r4(te.target_risk.mean())}
    raw = ROOT / "data" / "raw" / "oulad" / "studentVle.csv"
    if raw.exists():
        out["click_log_bytes"] = raw.stat().st_size
    return out


def research() -> dict[str, Any]:
    phases = {"a": "Phase A: grouped 5-fold CV, active cohort",
              "b": "Phase B: grouped 5-fold CV, persistent cohort (sensitivity)",
              "c": "Phase C: 2013 -> 2014 presentation holdout"}
    out: dict[str, Any] = {"runs_colab": 0, "phases": {}}
    for key, label in phases.items():
        d = pd.read_csv(EXP / f"phase_{key}_master_results.csv")
        out["runs_colab"] += len(d)
        ph: dict[str, Any] = {"label": label, "runs": int(len(d)), "by_checkpoint": {}}
        for cp in CPS:
            dc = d[d.checkpoint == cp]
            full = dc[dc.feature_set == "exp_d_full"]
            static = dc[dc.feature_set == "exp_a_static"]
            best = full.loc[full.mean_pr_auc.idxmax()]
            ph["by_checkpoint"][cp] = {
                "full_features_best_model": best.model_name,
                "full_features_best_pr_auc": r4(best.mean_pr_auc),
                "full_features_pr_auc_spread_across_models": r4(full.mean_pr_auc.max() - full.mean_pr_auc.min()),
                "full_features_pr_auc_by_model": {m: r4(full[full.model_name == m].mean_pr_auc.iloc[0]) for m in MODELS},
                "profile_only_pr_auc_range": [r4(static.mean_pr_auc.min()), r4(static.mean_pr_auc.max())],
            }
        ph["ablation_mean_pr_auc_over_models"] = {
            cp: {fs: r4(d[(d.checkpoint == cp) & (d.feature_set == fs)].mean_pr_auc.mean())
                 for fs in ("exp_a_static", "exp_b_static_assessment", "exp_c_static_vle", "exp_d_full")} for cp in CPS}
        ph["mean_brier_calibrated_full"] = {cp: r4(d[(d.checkpoint == cp) & (d.feature_set == "exp_d_full")]
                                                 .mean_brier_calibrated.mean()) for cp in CPS}
        out["phases"][key] = ph
    # the 24 local no-demographics runs (Exp E)
    rows = []
    for f in EXP.glob("*/active/*/exp_e_no_demographics/*/experiment_result.json"):
        j = json.loads(f.read_text(encoding="utf-8"))
        parts = f.relative_to(EXP).parts
        rows.append({"protocol": parts[0], "checkpoint": parts[2], "model": parts[4],
                     "pr_auc": r4(j.get("mean_pr_auc")), "std_pr_auc": r4(j.get("std_pr_auc"))})
    out["exp_e_local_runs"] = len(rows)
    out["exp_e_pr_auc"] = rows
    return out


def served() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for cp in CPS:
        c = json.loads((config.ACADEMIC_MODELS_DIR / cp / "model_card.json").read_text(encoding="utf-8"))
        h = c["holdout_2014"]
        fair = {}
        for attr, a in (c.get("fairness_holdout_2014") or {}).items():
            groups = {g: v for g, v in a["groups"].items() if not v.get("reason_excluded")}
            hi = max(groups.items(), key=lambda kv: kv[1]["fpr"]) if groups else None
            lo = min(groups.items(), key=lambda kv: kv[1]["fpr"]) if groups else None
            fair[attr] = {"fpr_gap": a["fpr_gap"], "fpr_gap_ci95": a["fpr_gap_ci95"], "recall_gap": a["recall_gap"],
                          "over_limit": a["fpr_gap"] > 0.15,
                          "highest_fpr_group": [hi[0], hi[1]["fpr"]] if hi else None,
                          "lowest_fpr_group": [lo[0], lo[1]["fpr"]] if lo else None}
        out[cp] = {
            "cutoff_day": c["cutoff_day"], "share_of_course": c["share_of_course"],
            "model": c["model_name"], "feature_set": c["feature_set"],
            "uses_protected_attributes": c["uses_protected_attributes"],
            "train_rows": c["training"]["train_rows"], "train_seconds": c["training"]["train_seconds"],
            "threshold": c["threshold"], "priority_prob": c["priority_prob"],
            **{k: h[k] for k in ("test_rows", "base_rate", "pr_auc", "roc_auc", "brier_raw", "brier_calibrated",
                                 "recall", "precision", "flag_rate")},
            "confusion": h["confusion"], "reproduction_diff": h.get("reproduction_diff"),
            "fairness": fair,
        }
    return out


def fairness_research() -> dict[str, Any]:
    f = OUT / "fairness_pooled.csv"
    if not f.exists():
        return {"missing": str(f)}
    d = pd.read_csv(f)
    flagged = d[d.flagged]
    return {
        "rows": int(len(d)),
        "flagged_rows": int(len(flagged)),
        "flagged_by_attribute": flagged.attribute.value_counts().to_dict(),
        "robust_flags_by_attribute": d[d.flag_robust].attribute.value_counts().to_dict(),
        "holdout_week12_full_features": d[(d.protocol == "presentation_holdout") & (d.checkpoint == "week_12")
                                          & (d.feature_set == "exp_d_full")][
            ["model_name", "attribute", "fpr_gap", "recall_gap", "flagged"]].to_dict("records"),
    }


def evaluation() -> dict[str, Any]:
    f = OUT / "eval" / "summary.json"
    if not f.exists():
        return {"missing": "run eval/run_eval.py then eval/summarize.py"}
    s = json.loads(f.read_text(encoding="utf-8"))
    personas = json.loads((ROOT / "eval" / "personas.json").read_text(encoding="utf-8"))["personas"]
    return {"personas": len(personas), "crisis_personas": sum(p["crisis"] for p in personas),
            "simulator": "openai/gpt-oss-120b on Groq (synthetic personas only)",
            "chance_top2": round(2 / 6, 3), "groups": s["groups"],
            "crisis_recheck_after_rule_fix": s.get("crisis_recheck_after_rule_fix", []),
            "rule_fix_note": "The main qwen2.5:1.5b run used the safety rules from before the 6 Dec 2026 fix; "
                             "its crisis personas were re-run with the fixed rules. qwen3:4b used the fixed rules."}


def resources() -> dict[str, Any]:
    f = OUT / "resources" / "resources.json"
    if not f.exists():
        return {"missing": "run scripts/measure_resources.py"}
    r = json.loads(f.read_text(encoding="utf-8"))
    tasks = {t["task"]: t for t in r["tasks"]}
    # The 144 Colab runs' durations were never recorded. Estimate them from local fit times:
    # one fit per fold (5) for grouped CV, one fit for the holdout, per model family.
    est = None
    fits = {m: tasks.get(f"train_{m}_week8", {}).get("seconds") for m in MODELS}
    if all(fits.values()):
        per_model_run = {m: {"group_cv": 5 * s, "presentation_holdout": s} for m, s in fits.items()}
        # each phase: 3 checkpoints x 4 feature sets per model; A and B are grouped CV, C is the holdout
        total = sum(3 * 4 * (2 * v["group_cv"] + v["presentation_holdout"]) for v in per_model_run.values())
        est = {"method": "local week_8 fit time (with calibration) x folds x 12 configurations per model per phase; "
                         "ignores differences between feature sets and checkpoints",
               "estimated_cpu_minutes_on_this_laptop": round(total / 60, 1)}
    return {"machine": r["machine"], "tasks": r["tasks"], "colab_runs_estimate": est,
            "colab_note": "Durations of the 144 Colab runs were not logged at the time; this is an estimate."}


def tests() -> dict[str, Any]:
    p = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=ROOT, capture_output=True, text=True)
    last = [l for l in p.stdout.splitlines() if "collected" in l or "tests" in l]
    return {"collected": last[-1] if last else p.stdout[-200:]}


def code_size() -> dict[str, int]:
    areas = {"src/academic": "*.py", "src/checkin": "*.py", "src/speech": "*.py", "src/api": "*.py",
             "src/storage": "*.py", "src/data": "*.py", "src/models": "*.py", "frontend/src": "*.ts*",
             "eval": "*.py", "tests": "*.py", "scripts": "*.py"}
    return {a: sum(len(f.read_text(encoding="utf-8", errors="ignore").splitlines())
                   for f in (ROOT / a).rglob(g) if "node_modules" not in f.parts) for a, g in areas.items()}


def main() -> None:
    numbers = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset": dataset(),
        "research": research(),
        "served_models": served(),
        "fairness_research_pooled": fairness_research(),
        "checkin_evaluation": evaluation(),
        "resources": resources(),
        "tests": tests(),
        "lines_of_code": code_size(),
    }
    (OUT / "numbers.json").write_text(json.dumps(numbers, indent=2, default=str), encoding="utf-8")
    print(f"wrote {OUT / 'numbers.json'}")


if __name__ == "__main__":
    main()

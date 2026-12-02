"""Re-measure subgroup fairness for every saved experiment from its out-of-fold predictions.

Why: the original runner reported fairness from fold 0 only and let the small "Missing"
IMD group set the headline gap. This recomputes every experiment on pooled predictions
with the method in src/models/fairness_audit.py. No model is retrained.

Run from the repo root:  .venv\\Scripts\\python.exe scripts/reaudit_fairness.py
Output: artifacts/review2/fairness_pooled.csv (one row per experiment x attribute)
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.models.fairness_audit import AUDIT_ATTRIBUTES, audit_pooled  # noqa: E402
from src.utils.config import config  # noqa: E402

EXP_DIR = ROOT / "artifacts" / "experiments"
OUT_DIR = ROOT / "artifacts" / "review2"
KEYS = ["id_student", "code_module", "code_presentation"]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    demo_cache: dict[str, pd.DataFrame] = {}
    rows = []
    start = time.time()

    pred_files = sorted(EXP_DIR.glob("*/*/*/*/*/test_predictions.parquet"))
    print(f"Found {len(pred_files)} experiments with saved predictions")
    for path in pred_files:
        protocol, cohort, checkpoint, feature_set, model = path.parts[-6:-1]
        if checkpoint not in demo_cache:
            cp = pd.read_parquet(config.DATA_PROCESSED_DIR / "oulad" / f"oulad_checkpoint_{checkpoint}.parquet")
            demo_cache[checkpoint] = cp[KEYS + list(AUDIT_ATTRIBUTES)].astype({"code_module": str, "code_presentation": str})

        preds = pd.read_parquet(path).astype({"code_module": str, "code_presentation": str})
        merged = preds.merge(demo_cache[checkpoint], on=KEYS, how="left", validate="one_to_one")
        merged = merged.rename(columns={"y_prob_calibrated": "y_prob"})
        report = audit_pooled(merged)

        for attr, res in report.items():
            rows.append({
                "protocol": protocol, "cohort": cohort, "checkpoint": checkpoint,
                "feature_set": feature_set, "model_name": model, "attribute": attr,
                "n_pooled": len(merged),
                "recall_gap": res["recall_gap"],
                "recall_gap_ci_low": res["recall_gap_ci95"][0], "recall_gap_ci_high": res["recall_gap_ci95"][1],
                "fpr_gap": res["fpr_gap"],
                "fpr_gap_ci_low": res["fpr_gap_ci95"][0], "fpr_gap_ci_high": res["fpr_gap_ci95"][1],
                "recall_gap_all_groups": res["recall_gap_all_groups"],
                "flagged": res["flagged"], "flag_robust": res["flag_robust"],
                "excluded_groups": ";".join(
                    f"{g}(n={s['n']})" for g, s in res["groups"].items() if not s["in_headline_gap"]
                ),
            })

    out = pd.DataFrame(rows)
    out.to_csv(OUT_DIR / "fairness_pooled.csv", index=False)
    print(f"Wrote {len(out)} rows to {OUT_DIR / 'fairness_pooled.csv'} in {time.time() - start:.0f}s")

    summary = (
        out.groupby(["protocol", "cohort", "attribute"])
        .agg(experiments=("flagged", "size"), flagged=("flagged", "sum"), robust=("flag_robust", "sum"),
             max_recall_gap=("recall_gap", "max"), max_fpr_gap=("fpr_gap", "max"),
             max_recall_gap_all_groups=("recall_gap_all_groups", "max"))
    )
    print(summary.to_string())


if __name__ == "__main__":
    main()

"""Load the saved checkpoint models and answer cohort, student and what-if questions.

Nothing is trained here. Each checkpoint folder holds `model.joblib` (preprocessor,
base model, isotonic calibrator, threshold), `model_card.json`, and `cohort.parquet`:
the 2014 (out-of-time) students with probability, tier and top drivers precomputed by
scripts/train_serving_models.py, so listing a cohort costs nothing at request time.
"""

from __future__ import annotations

import json
from functools import cached_property
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.academic.explain import ModelExplainer
from src.academic.features import chart_reasons
from src.academic.tiers import TIER_LABELS, assign_tier
from src.academic.training import predict_proba
from src.academic.whatif import apply_scenario, lever_bounds
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)

KEY_COLS = ["code_module", "code_presentation", "id_student"]


def student_key(module: str, presentation: str, id_student: int | str) -> str:
    return f"{module}-{presentation}-{id_student}"


class StudentNotFound(KeyError):
    pass


class CheckpointModel:
    def __init__(self, folder: Path):
        self.folder = folder
        self.artifact: dict[str, Any] = joblib.load(folder / "model.joblib")
        self.card: dict[str, Any] = json.loads((folder / "model_card.json").read_text(encoding="utf-8"))
        cohort = pd.read_parquet(folder / "cohort.parquet")
        cohort["key"] = [student_key(m, p, s) for m, p, s in zip(cohort.code_module, cohort.code_presentation, cohort.id_student)]
        self.cohort = cohort.set_index("key", drop=False)
        self.checkpoint = self.artifact["checkpoint"]
        self.cutoff_day = int(self.artifact["cutoff_day"])

    @cached_property
    def explainer(self) -> ModelExplainer:
        return ModelExplainer(self.artifact)

    def row(self, key: str) -> pd.Series:
        if key not in self.cohort.index:
            raise StudentNotFound(key)
        return self.cohort.loc[key]

    def score(self, rows: pd.DataFrame) -> list[dict[str, Any]]:
        probs = predict_proba(self.artifact, rows)
        thr = self.artifact["threshold"]
        return [{"probability": round(float(p), 4), "tier": assign_tier(float(p), thr)} for p in probs]


class AcademicService:
    """Serves every checkpoint model found under models/academic/."""

    def __init__(self, models_dir: Path = config.ACADEMIC_MODELS_DIR):
        self.models: dict[str, CheckpointModel] = {}
        for name in config.CHECKPOINT_NAMES:
            folder = models_dir / name
            if (folder / "model.joblib").exists():
                self.models[name] = CheckpointModel(folder)
        if not self.models:
            logger.warning(f"No saved models under {models_dir}; run scripts/train_serving_models.py")

    def _model(self, checkpoint: str) -> CheckpointModel:
        if checkpoint not in self.models:
            raise KeyError(f"No model for checkpoint '{checkpoint}'. Available: {sorted(self.models)}")
        return self.models[checkpoint]

    def checkpoints(self) -> list[dict[str, Any]]:
        out = []
        for name, m in self.models.items():
            out.append({
                "checkpoint": name,
                "cutoff_day": m.cutoff_day,
                "model_name": m.artifact["model_name"],
                "feature_set": m.artifact["feature_set"],
                "threshold": round(m.artifact["threshold"], 4),
                "students": int(len(m.cohort)),
                "presentations": sorted(m.cohort.code_presentation.unique().tolist()),
                "modules": sorted(m.cohort.code_module.unique().tolist()),
            })
        return out

    def model_card(self, checkpoint: str) -> dict[str, Any]:
        return self._model(checkpoint).card

    def cohort(
        self,
        checkpoint: str,
        module: str | None = None,
        presentation: str | None = None,
        tier: str | None = None,
        limit: int = 50,
        offset: int = 0,
        keys: set[str] | None = None,
        exclude_keys: set[str] | None = None,
    ) -> dict[str, Any]:
        """Students sorted by estimate. `keys` / `exclude_keys` narrow the list (the API uses them for the
        check-in status filter); tier counts are taken before that narrowing."""
        m = self._model(checkpoint)
        df = m.cohort
        if module:
            df = df[df.code_module == module]
        if presentation:
            df = df[df.code_presentation == presentation]
        counts = {t: int((df.tier == t).sum()) for t in TIER_LABELS}
        if tier:
            df = df[df.tier == tier]
        if keys is not None:
            df = df[df.key.isin(keys)]
        if exclude_keys:
            df = df[~df.key.isin(exclude_keys)]
        df = df.sort_values("probability", ascending=False)
        page = df.iloc[offset: offset + limit]
        items = []
        for r in page.to_dict("records"):
            drivers = json.loads(r["top_drivers"])
            items.append({
                "key": r["key"],
                "id_student": int(r["id_student"]),
                "module": r["code_module"],
                "presentation": r["code_presentation"],
                "probability": round(float(r["probability"]), 4),
                "tier": r["tier"],
                "top_drivers": drivers,
                "reasons": chart_reasons(r, drivers),
            })
        return {"checkpoint": checkpoint, "total": int(len(df)), "tier_counts": counts,
                "offset": offset, "limit": limit, "items": items}

    def cohort_keys(self, checkpoint: str, module: str | None = None, presentation: str | None = None,
                    tier: str | None = None) -> set[str]:
        df = self._model(checkpoint).cohort
        if module:
            df = df[df.code_module == module]
        if presentation:
            df = df[df.code_presentation == presentation]
        if tier:
            df = df[df.tier == tier]
        return set(df.key)

    def student(self, checkpoint: str, key: str) -> dict[str, Any]:
        m = self._model(checkpoint)
        row = m.row(key)
        frame = row.to_frame().T.infer_objects()
        drivers = m.explainer.drivers(frame, top_k=None)[0]
        scored = m.score(frame)[0]
        return {
            "key": key,
            "id_student": int(row.id_student),
            "module": row.code_module,
            "presentation": row.code_presentation,
            "checkpoint": checkpoint,
            "cutoff_day": m.cutoff_day,
            "course_length_days": int(row.module_presentation_length),
            "probability": scored["probability"],
            "tier": scored["tier"],
            "threshold": round(m.artifact["threshold"], 4),
            "drivers": drivers,
            "levers": lever_bounds(row, m.cutoff_day),
            "explanation_units": m.explainer.units,
        }

    def whatif(self, checkpoint: str, key: str, edits: dict[str, float]) -> dict[str, Any]:
        m = self._model(checkpoint)
        row = m.row(key)
        base_frame = row.to_frame().T.infer_objects()
        new_row = apply_scenario(row, edits, m.cutoff_day, m.artifact["typical_assignment_weight"])
        new_frame = new_row.to_frame().T.infer_objects()
        before, after = m.score(base_frame)[0], m.score(new_frame)[0]
        changed = {
            f: {"before": float(row[f]), "after": float(new_row[f])}
            for f in m.artifact["feature_cols"]
            if pd.api.types.is_number(row[f]) and abs(float(row[f]) - float(new_row[f])) > 1e-9
        }
        return {
            "key": key,
            "checkpoint": checkpoint,
            "before": before,
            "after": after,
            "delta": round(after["probability"] - before["probability"], 4),
            "changed_features": changed,
            "drivers": m.explainer.drivers(new_frame, top_k=None)[0],
            "note": "A model scenario: how the estimate responds to these inputs, not a guarantee of outcome.",
        }

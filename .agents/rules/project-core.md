# Core Project Invariants

## Invariants

1. **Temporal integrity.** A feature at checkpoint T (cutoff day 28, 56 or 84) must not depend on any event with a date after T. The leakage tests assert that features don't change when post-T records are mutated, and every new feature must keep that property.
2. **Grouped evaluation.** Folds are grouped by `id_student` (StratifiedGroupKFold). The out-of-time protocol trains on the 2013 presentations and tests on 2014.
3. **Calibration.** Probabilities shown to users come from `CalibratedClassifierCV(method="isotonic")` fitted on training data only. Thresholds come from `CostSensitiveThresholdOptimizer` (C_FN:C_FP = 3:1) on training data only.
4. **Model authority.** Only the saved tabular model assigns risk tiers. An LLM never scores, ranks or labels risk.
5. **Separation of wellbeing.** Check-in answers (self-reported wellbeing, habits, barriers) never become model features and never change a risk score.
6. **Grounding.** Report statements must quote the transcript verbatim. `src/checkin/grounding.py` enforces this in code.
7. **Fairness reporting.** See `project-domain.md`. A flagged gap is reported openly, never hidden or rounded away.

## Model choice

All four model families (LR, RF, XGBoost, LightGBM) perform within about 0.01–0.03 PR-AUC of each other on OULAD. Do not claim a "champion". The served model per checkpoint is the simplest one within 0.01 PR-AUC of the best on the 2013→2014 holdout. Prefer the variant without protected demographics when it is within 0.01. The rule and the result are written into each `models/academic/<checkpoint>/model_card.json`.

## Permitted stack

- **Python 3.13 (.venv):** pandas, numpy, scikit-learn, xgboost, lightgbm, shap, FastAPI, uvicorn, pydantic v2, pytest. SQLite via stdlib `sqlite3`.
- **LLM:** Ollama, local (default; qwen2.5:1.5b / qwen3:4b). Groq is opt-in through a provider flag.
- **Speech-to-text:** faster-whisper, local (default). Sarvam or Groq are opt-in.
- **Frontend:** React + Vite + TypeScript with minimal dependencies (hand-built SVG charts), built to the Impeccable design rules (`.claude/skills/impeccable/`).

## Anti-patterns

- Re-fitting models at API startup. Load saved artifacts only.
- Deep tabular networks, microservices, message brokers, PostgreSQL, or LangGraph-style frameworks where a plain state machine is enough.
- Fine-tuning (LoRA/QLoRA) on synthetic interviews. It is circular; it is future work that needs real consented transcripts.
- Open-ended chatbots, diagnosis, or any punitive workflow.

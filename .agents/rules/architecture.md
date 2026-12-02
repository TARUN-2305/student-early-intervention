# Architecture & Component Contracts

```
OULAD raw CSVs ──► [1 src/data] point-in-time features (cutoff T)
                          │
                          ▼
                   [2 src/models] experiments → artifacts/experiments (research)
                          │ scripts/train_serving_models.py
                          ▼
              models/academic/<checkpoint>/model.joblib + model_card.json
                          │
                          ▼
   [3 src/academic] score → tier → SHAP drivers → what-if
                          │ top drivers seed
                          ▼
   [4 src/checkin] consent → adaptive interview (text / [5 src/speech] voice → text)
                   → safety check every turn → grounded report
                          │
                          ▼
   [6 src/api] FastAPI JSON + serves frontend/dist ──► [7 frontend] React UI
```

## Contracts

1. **`src/data`**: in raw tables, out one row per `(code_module, code_presentation, id_student)` using only events with date ≤ T. Derived-feature formulas live in one shared helper, which the pipeline and the what-if tool both use.
2. **`src/models`**: research only. Experiments write to `artifacts/experiments/<protocol>/<cohort>/<checkpoint>/<feature_set>/<model>/`.
3. **`src/academic`**:
   - Loads saved artifacts and never fits at startup.
   - `predict(features) → {probability, tier, threshold}`.
   - `explain(features) → signed drivers`, with one-hot columns folded back into the original features.
   - `whatif(features, edits) → new prediction + delta`. Edits are limited to actionable inputs.
4. **`src/checkin`**:
   - The session is a plain state machine: plan → ask → probe (≤2 per domain) → assess → close, with a hard turn limit.
   - LLM access goes through a provider interface (Ollama default, Groq opt-in, Fake for tests), and the session falls back to template questions if the LLM is down.
   - The safety check runs on every student turn.
   - The report is validated by `grounding.py`.
5. **`src/speech`**: `transcribe(audio_bytes) → text`. faster-whisper is the local default; cloud providers are opt-in. Only the text is used.
6. **`src/api`**: thin routes and no business logic. The Pydantic schemas are the only contract with the frontend.
7. **`frontend`**: talks only to `/api/*` and holds no model logic.

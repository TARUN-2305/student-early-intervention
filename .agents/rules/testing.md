# Testing Requirements

Run: `.venv\Scripts\python.exe -m pytest` (`pytest.ini` sets `pythonpath = .`, `testpaths = tests`).

| Folder | Must cover |
|---|---|
| `tests/data/` | All 7 OULAD tables present; assessment cutoff respected; early withdrawals filtered; unique keys; cumulative monotonicity across checkpoints; mutation of post-T events does not change features |
| `tests/models/` | Manifests contain no forbidden/target columns; Exp E contains no protected attributes; student-grouped folds never overlap; 2013→2014 split properties; threshold optimizer; fairness audit handles missing categories; end-to-end runner on a sample |
| `tests/academic/` | Saved artifact round-trip gives identical probabilities; tier boundaries; SHAP values sum to model output (additivity); an unchanged what-if gives the same probability; the what-if rejects non-actionable edits |
| `tests/checkin/` | Using `FakeProvider`: the session ends within the turn limit; domain seeding follows drivers; the safety trigger stops the session and flags the report; grounding drops invented quotes; template fallback when the LLM is unavailable |
| `tests/api/` | FastAPI TestClient: status codes and response schemas for every route; a full check-in through the API with `FakeProvider` |

Tests must not call external services (Ollama, Groq, Sarvam). Live-LLM checks belong in `eval/`, not in `tests/`.

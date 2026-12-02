# Coding Conventions

## Python

- Target Python 3.13 (`.venv`).
- Type hints on public functions; Pydantic v2 for API payloads and settings.
- Short docstrings that explain *why*, not *what*.
- `snake_case` files and functions, `PascalCase` classes, `UPPER_SNAKE` constants.
- Feature columns keep their OULAD pipeline names. Human-readable labels live in one mapping in `src/academic/explain.py`.
- Every random process uses `random_state=42` (`config.RANDOM_SEED`).
- `data/raw/` is read-only.
- Use `get_logger` from `src/utils/logging.py`; no `print` in library or API code.
- Domain exceptions derive from `src/utils/exceptions.py`.
- Secrets load from `.env` through pydantic-settings. Never log, print or commit them.
- Scripts are run from the repo root (`python scripts/x.py`) and use paths from `config`.

## TypeScript / React

- Use strict TypeScript, functional components, and `fetch` through one typed `api.ts` client.
- Keep dependencies minimal and build charts as SVG components.
- Use design tokens from `frontend/DESIGN.md` (Impeccable).
- Copy is supportive and plain; no em-dash-heavy marketing language.

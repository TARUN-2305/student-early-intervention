# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> **Ignore `../CLAUDE.md`.** The CLAUDE.md in the parent `Downloads/` folder is for an unrelated project (an IKS motion-graphics documentary). It gets loaded here only because this folder sits inside `Downloads/`. Nothing in it applies to this repository.

## What this is

This is an academic project for the RVCE–Boston CoE, Team 44: a "leakage-safe, checkpoint-based academic early-warning assistant". It predicts student risk at semester checkpoints (week 4/8/12) using only data available up to that checkpoint. It then explains each prediction with TreeSHAP and counterfactuals and recommends study resources from a curated knowledge base.

The repository is **not a git repository**. There is no version history, so back up a file before making large rewrites or deletions.

## Commands

Use the existing venv (Python 3.13). There is no linter or formatter configured.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt      # setup (venv already exists)
.venv\Scripts\python.exe -m pytest                                # full suite: 26 tests, ~45 s
.venv\Scripts\python.exe -m pytest tests/leakage/test_leakage.py::test_uci_dropout_semester_1_temporal_boundary
.venv\Scripts\python.exe -m pytest -k "not end_to_end"            # skip the slow full-runner test
.venv\Scripts\python.exe -m uvicorn src.app.main:app --reload     # demo app → http://127.0.0.1:8000/
```

`pytest.ini` sets `pythonpath = .`, so imports are always `from src.x import ...`. Run everything from the repo root, because `scripts/*.py` use relative paths such as `artifacts/experiments/`.

Research pipeline entry points:

```powershell
# Rebuild processed OULAD checkpoint matrices (streams the ~10.6M-row studentVle.csv in chunks)
.venv\Scripts\python.exe -c "from src.data.oulad_pipeline import OuladTemporalFeaturePipeline as P; p=P(); [p.generate_checkpoint_dataset(c) for c in ('week_4','week_8','week_12')]"

# Run experiments from configs/oulad_experiment_matrix.json (idempotent: skips finished runs unless --force)
.venv\Scripts\python.exe colab/oulad_experiments/run_job.py --checkpoint week_4 --phase "Phase A" --protocol group_cv --cohort active

.venv\Scripts\python.exe -m src.models.baseline         # UCI Student Performance G1/G2 leakage demonstration
.venv\Scripts\python.exe -m src.models.train            # UCI Dropout model ladder + cost sweep + fairness audit
.venv\Scripts\python.exe -m src.data.download_datasets  # re-download UCI data (network, via ucimlrepo)
```

## Architecture: two halves that are not connected

The most important thing to understand is that **the research and the app share utility modules but no model or data.**

**1. OULAD research pipeline (offline, where the real work is)**
- `src/data/oulad_pipeline.py`: `CHECKPOINTS` maps `week_4`/`week_8`/`week_12` to cutoff days 28/56/84. The loader, target builder, assessment aggregator and VLE aggregator build one row per `(code_module, code_presentation, id_student)`, using only events at or before the cutoff. The output goes to `data/processed/oulad/oulad_checkpoint_<cp>.parquet` (plus a CSV copy).
- `src/models/oulad_manifests.py`: this is the **single source of truth for feature sets**. The four sets are nested ablations: `exp_a_static` ⊂ `exp_b_static_assessment` / `exp_c_static_vle` ⊂ `exp_d_full`. `FORBIDDEN_COLUMNS` lists the target and future columns that must never appear in a manifest.
- `src/models/oulad_experiments.py`: `OuladExperimentRunner` builds the preprocessor and the models (LR, RF, XGBoost, LightGBM), then runs calibration, cost-sensitive thresholding and the subgroup fairness audit. `colab/oulad_experiments/run_job.py` is its CLI, designed for sharding across Colab sessions.
- Outputs go to `artifacts/experiments/<protocol>/<cohort>/<checkpoint>/<feature_set>/<model>/`, where each folder holds `experiment_result.json` and its predictions.
- The phases are:
  - **A:** `group_cv` on the `active` cohort.
  - **B:** `group_cv` on the `persistent` cohort, as a survivor-bias check.
  - **C:** `presentation_holdout`, training on 2013 and testing on 2014.
- `scripts/` consolidate the phase results into `phase_*_master_results.csv`, `oulad_three_phase_master.csv` and `FINAL_OULAD_RESEARCH_SYNTHESIS.md`, which is the authoritative research write-up.
- Several root-level `*.zip` files with `.sha256` siblings are frozen Colab bundles and result archives. Leave them as they are.

**2. FastAPI demo app (UCI Dropout data, not OULAD)**
- `src/app/service.py` creates the `inference_service` singleton **when the module is imported**. On import it does the following:
  - Fits a 30-tree RandomForest on the first 1,500 rows of `data/raw/uci_dropout/student_dropout.csv`, using `TemporalFeaturePipeline.slice_uci_dropout(..., "semester_1")`.
  - Wraps that model in isotonic calibration (`CalibratedModelWrapper`).
  - Builds the TreeSHAP explainer, the counterfactual search and `GroundedRecommendationEngine`.
  - Caches 20 profiles.
- Importing the module takes about 15 s, so the first request to the server is slow.
- `src/app/main.py` has four GET routes: `/`, `/student/{id}`, `/api/cohort/summary` and `/api/student/{id}/risk`.
  - It imports the service lazily.
  - If the service raises **any** exception, it silently falls back to the hard-coded `MOCK_STUDENTS`. Check the logs before trusting what the dashboard shows.
- Known inconsistencies in the app:
  - The threshold `0.268` is hard-coded in the service.
  - Tier cutoffs in `service.py` (≥0.268 Moderate, ≥0.50 High) do not match `config.LOW_RISK_MAX_PROB` / `MODERATE_RISK_MAX_PROB` (0.30/0.65).
  - `data/curated_kb.json` has only 6 entries, all for CS201.
  - `models/` contains only metadata. No trained model was ever saved.

**Shared code:** `src/utils/config.py` provides the `config` singleton (paths, `RANDOM_SEED=42`, checkpoints, cost ratios). `src/utils/exceptions.py` defines `DataLeakageError`, `CalibrationError` and the other domain exceptions. `src/utils/logging.py` provides `get_logger` (use it instead of `print`).

## Project invariants

These come from `AGENTS.md` and `.agents/rules/*.md`. Read those files before making substantive changes.
- **Temporal integrity:** a feature at checkpoint T must never use events with t > T. The leakage tests check that features don't change when post-T rows are mutated. Keep that property true for any new feature.
- **Grouped splits:** split by student (`id_student`), never by row. A student who appears in several presentations must stay within one fold.
- **Metrics:** report PR-AUC, recall at a precision floor, Brier score and calibration, cost-weighted threshold sweeps, and subgroup recall/FPR disparity, with a >0.15 gap flagged. Never use accuracy as the headline metric. Show users calibrated probabilities only.
- **Counterfactuals** may change only student-actionable features, never demographic or protected ones. Known flaw (ADR 10): `"tuition"` is in `ACTIONABLE_KEYWORDS` in `src/explainability/counterfactual.py`.
- **LLMs** may only narrate. They never assign risk, and their recommendations must come from the curated KB, with no invented URLs.
- **Language and data handling:** use supportive, non-stigmatising wording in student-facing text. Treat `data/raw/` as read-only. Set `random_state=42` everywhere.

## Which docs to trust

- **The committed product vision is `RVCE_Student_Analytics_Review1_Oct16_Final.pptx`**, the Review 1 deck the panel saw. It calls for "two engines, one student view":
  - an OULAD academic ML engine, where a teacher enters marks and gets a risk prediction, a SHAP explanation and a what-if simulator;
  - an adaptive text-then-voice AI interview about study habits and wellbeing, which produces a summary and a detailed evidence-linked report.
  - Slide 20 lists what was promised for Phase 2.
- **Review 2 is on 10 Dec 2026.** Its rubric and templates are in `wanted!!!/`.
- `artifacts/claude_handoff/` (Oct 15, 2026) is the most candid account of the state of the code and what is broken. Start with `05_CURRENT_STATE_AND_OPEN_PROBLEMS.md`. Its pivot ideas were superseded by the Review 1 deck the next day.
- `docs/CURRENT_STATE.md` and `docs/PROJECT_CONTEXT.md` (Oct 7) are **stale**. They report 11 tests and predate the OULAD results.
- Other docs:
  - `docs/DECISIONS.md` contains ADRs 01–11.
  - `docs/EXPERIMENT_PROTOCOL.md` is the frozen experiment protocol.
  - The root files `00_…`–`25_…md` are early research and planning notes, not specifications.
- Folders that are not code:
  - `wanted!!!/` contains the college's internship Phase-2 review materials: the report format, the rubric and the review slides.
  - `OULAD_Slide_Assets/` contains presentation figures.
  - `.env` holds LLM API keys. No current code reads them, so don't print or copy them.

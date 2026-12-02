# Plan: Rebuild the project honestly for Summer Internship Review 2

## Context

Review 2 is on **Thu 10 Dec 2026, 2pm, CRB 102** (arrive 1:45). The panel is Prof. Mekhala (guide) and Dr. Azra Nasreen. The hard-bound report must be guide-approved before then.

**Review 2 rubric (50 marks):**

| Item | Marks |
|---|---|
| Resource management | 15 |
| Environment & sustainability | 10 |
| Presentation | 15 |
| Report writing | 10 |

The official slide template's sections are Methodology, Results Discussion, Resource Management, Environmental & Sustainability, and References.

**The problem.** The Review 1 deck promised "two engines, one student view": an OULAD risk model and an AI check-in interview. The repo delivers neither:

- The app trains a Portuguese UCI model at startup and shows invented RVCE-style fields.
- The two engines don't connect.
- There is no wellbeing data.
- LoRA-on-synthetic-data would be circular.
- The docs quote UCI numbers (0.8759, 0.268, 0.332) as if they were OULAD results.

**Audit findings that shape this plan:**

- The OULAD target is fail-or-withdraw, with a **40–44% base rate**.
- Checkpoints fall at **11%, 22% and 33%** of 234–269-day courses.
- At week 4, 18% of students have no assignment due yet.
- All four models are tied within ~0.01–0.03 PR-AUC. On the 2013→2014 holdout at week 12, logistic regression is best.
- Profile-only features score 0.54–0.58, barely above chance.
- The old fairness numbers were computed on **fold 0 only**. The pooled re-audit (2 Dec) shows the IMD gap is real and mostly **false alarms**: the most deprived areas get higher false-positive rates. Random Forest has the smallest gaps. (Corrected: an earlier note blamed the "Missing" IMD group; that held for one fold-0 example only.)
- The local LLM (qwen2.5:1.5b via Ollama) runs at ~16 tokens/s on this i3 with 8 GB RAM and no CUDA.

**Corrected vision.** The registered title stays; its words get honest definitions. The flow:

**Flag early → explain why → talk to understand → plan with a human.**

1. **Detect.** A calibrated fail/withdraw risk model on OULAD at 11/22/33% of the course. The demo uses real held-out 2014 students.
2. **Explain.** SHAP shows the reasons. A what-if tool changes only things a student controls.
3. **Understand.** An AI check-in, seeded with that student's flagged reasons, by text or voice.
   - Voice is transcribed only. Nothing is judged from the voice itself.
   - Wellbeing is self-reported and never feeds the risk score.
4. **Plan.** A student summary and a mentor report. Every claim cites a transcript line, and a human decides.

**Decisions made with the user:**

- **UI:** React, built to the Impeccable design rules, with a FastAPI backend.
- **Voice answers:** local faster-whisper, plus Sarvam and Groq (keys in `.env`) as opt-in providers.
- **Report and slides:** I draft both, strictly in the college templates.
- **Chapter 1 (CoE facts):** drafted from light public research, with unverified facts marked.

## Target structure

```
files/
  src/
    academic/     # NEW: serving.py, explain.py, whatif.py, tiers.py
    checkin/      # NEW: blueprint.py, session.py, llm.py, safety.py, report.py, grounding.py
    speech/       # NEW: stt.py (FasterWhisperSTT default; SarvamSTT, GroqSTT opt-in)
    api/          # NEW FastAPI app: main.py, routes, schemas
    storage/      # NEW SQLite (stdlib sqlite3): sessions, transcripts, reports
    data/ models/ utils/   # KEEP OULAD pipeline, runner, manifests, thresholds, fairness, config
  frontend/       # NEW React + Vite + TypeScript; built into frontend/dist, served by FastAPI
  models/academic/<checkpoint>/model.joblib + model_card.json   # NEW saved artifacts
  eval/personas/  # NEW simulated-student personas + eval runner
  artifacts/review2/  # numbers.json, figures, resource measurements
  report/         # report .docx + slides .pptx built from the college templates
  archive/        # MOVED here (not deleted): UCI prototype, stale docs, planning notes
```

## Stage 0: Clean foundation (Wed 2 Dec)

1. **Version control.**
   - `git init`, and commit the current state untouched as a baseline so every later change can be undone.
   - `.gitignore`: `.venv/`, `.env`, `data/raw/`, `data/processed/`, `*.zip`, `node_modules/`, `frontend/dist/`, the SQLite db, and `__pycache__`.
2. **Archive, don't delete.** Move to `archive/`:
   - **UCI prototype:**
     - code: `src/app/`, `src/models/train.py`, `src/models/baseline.py`, `src/models/calibration.py`, the UCI parts of `src/data/temporal_pipeline.py`, `src/explainability/counterfactual.py`, `src/recommendations/`;
     - tests: the UCI tests in `tests/leakage/test_leakage.py`;
     - data: `data/raw/uci_*`, `data/curated_kb.json`.
   - **Stale docs:** root `00_…`–`25_…md`, `docs/CURRENT_STATE.md`, `PROJECT_CONTEXT.md`, `BUILD_PLAN.md`, `IMPLEMENTATION_ORDER.md`, `scratch/`.
   - **Old bundles:** `academic_assistant_colab.zip`, `open_colab.*`.
   - Fix any import that breaks. `src/explainability/shap_engine.py` moves into `src/academic/explain.py`.
3. **Rewrite the instructions** to the corrected vision and remove the UCI numbers: `AGENTS.md`, `.agents/rules/*.md` (fix the base rate to 40–44%), and `CLAUDE.md`. Keep the leakage, grouping, calibration and supportive-language rules.
4. **Copy the Impeccable skill** (Apache-2.0, already on this machine) from `C:\Users\tarun\Downloads\NOKIA\CAPG\.claude\skills\impeccable\` to `files/.claude/skills/impeccable/`. Its engine already exists at `~/.impeccable/bin/0.1.27`, so nothing is downloaded.
5. Run `pytest` and confirm it is green after the archive.

## Stage 1: Academic engine (Thu 3 Dec)

1. **Fix the fairness audit.**
   - New `scripts/reaudit_fairness.py` recomputes fairness from the saved `test_predictions.parquet` files, pooled across **all** folds and joined to demographics from the checkpoint parquets. No retraining is needed.
   - It reports recall **and** FPR gaps with bootstrap 95% CIs, and shows "Missing" and n<250 groups separately.
   - Also fix `run_single_experiment` in `src/models/oulad_experiments.py` to pool all folds instead of using fold 0.
2. **New experiment: no protected demographics.**
   - Add `MANIFEST_EXP_E` to `src/models/oulad_manifests.py`: Exp D minus `gender, region, imd_band, age_band, disability`. It keeps the academic history: prior attempts, credits, highest education, module length and registration lead.
   - Add it to `configs/oulad_experiment_matrix.json` and to the `--feature-set`/`--phase` choices in `colab/oulad_experiments/run_job.py`.
   - Run 4 models × 3 checkpoints × {group_cv, presentation_holdout} on the laptop in the background, and record the run time.
3. **Choose the served model.** Per checkpoint, on the 2013→2014 holdout, look at the candidates within 0.01 PR-AUC of the best (Exp D and Exp E). Pick the one with the smallest pooled IMD FPR gap; break ties toward Exp E, then the simpler model. Write this rule into the model card. (Updated 2 Dec after the fairness re-audit.)
4. **Train and save the models.**
   - New `scripts/train_serving_models.py` trains on the 2013 presentations and saves `models/academic/<cp>/model.joblib`. The file holds the preprocessor, base model, calibrated model, threshold, feature list and versions.
   - It also writes `model_card.json` with metrics, calibration, fairness and limitations.
   - It reuses `build_preprocessor`, `build_model_instance` (`src/models/oulad_experiments.py`), `CalibratedClassifierCV` and `CostSensitiveThresholdOptimizer` (`src/models/thresholds.py`).
5. **`src/academic/serving.py`.** Loads the artifacts at startup with no fitting, and scores the 2014 cohort (true out-of-time students).
6. **`src/academic/tiers.py`.** One tier definition in `config`, with supportive labels: no flag below the threshold, "check-in suggested" above it, and "priority check-in" at high risk.
7. **`src/academic/explain.py`.** SHAP is TreeExplainer for tree models and LinearExplainer for LR. One-hot columns are folded back into the original features, with human-readable labels. The UI notes that SHAP explains the pre-calibration model.
8. **`src/academic/whatif.py`.** Edits only actionable base quantities: assessments submitted, mean score, late submissions, active days, clicks, and days since last activity. It recomputes the derived features (submission rate, has_submitted, clicks per active day) with the **same formulas as `src/data/oulad_pipeline.py`**. Factor those formulas into a shared helper so they cannot drift. The UI labels the result "model scenario, not a causal promise".
9. **Tests** in `tests/academic/`:
   - artifact round-trip;
   - an unchanged what-if gives the same probability;
   - SHAP additivity;
   - Exp E contains no protected features;
   - tier boundaries.

## Stage 2: Check-in engine, text and voice (Fri 4 Dec)

1. **`src/checkin/blueprint.py`.** Six domains: study routine, workload and deadlines, understanding of material, motivation, wellbeing/stress (self-report), and support and help-seeking. Each has goals and seed questions. Seeding maps the student's top SHAP drivers to priority domains, for example a low submission rate maps to workload and deadlines.
2. **`src/checkin/llm.py`.** A provider interface with three implementations:
   - `OllamaProvider`: local default, `/api/chat` with JSON output, temperature ≤0.3.
   - `GroqProvider`: opt-in.
   - `FakeProvider`: for tests.
   
   Keys load from `.env` through pydantic-settings and are never logged. If the LLM is down, the session falls back to template questions.
3. **`src/checkin/session.py`.** A plain-Python state machine: plan → ask → probe (≤2 follow-ups per domain) → assess → close. It allows about 8–12 turns, roughly 5–10 minutes. Each answer is assessed as LLM JSON: `{covered, summary, evidence_quote, needs_followup, followup_question}`. LangGraph is dropped on purpose; a small state machine is easier to test and is part of the resource story.
4. **`src/checkin/safety.py`.** A deterministic phrase list plus an LLM check for crisis language.
   - On a trigger, the interview stops, shows a helpline and the mentor contact, and marks the report "urgent human follow-up".
   - Verify the helpline numbers (Tele-MANAS) from an official government source before using them.
   - The check-in never uses diagnosis language.
5. **`src/checkin/report.py` and `grounding.py`.**
   - The student summary covers what was heard and 2–3 next steps.
   - The mentor report covers, for each domain: observation, evidence (turn id + quote), confidence and suggested step.
   - The code verifies that every quote appears **verbatim** in the transcript and drops any claim that doesn't.
6. **`src/speech/stt.py`.**
   - `FasterWhisperSTT` (local, CPU, int8) is the default.
   - `SarvamSTT` (Indian accents and languages) and `GroqSTT` are opt-in.
   - Check current model names and endpoints in the vendor docs at implementation time, and check that ctranslate2 has wheels for Python 3.13. The fallback is cloud STT.
   - Only the transcribed text is used; no acoustic or emotion features.
7. **`src/storage/`.** SQLite holds sessions, turns and reports. Demo data only.
8. **Consent screen** before each check-in: what is asked, what is stored, that it is not a diagnosis, and that wellbeing answers never change the risk score.
9. **Tests** in `tests/checkin/`, using `FakeProvider`:
   - the state machine ends within the turn limit;
   - the safety trigger stops the session;
   - grounding drops invented quotes;
   - seeding picks the right domains.

## Stage 3: API and React UI (Fri 4 to Sat 5 Dec)

1. **`src/api/`: FastAPI routes.**
   - `GET /api/health`: model and LLM/STT status.
   - `GET /api/cohort?checkpoint=&presentation=`: students sorted by risk, with their top drivers.
   - `GET /api/students/{key}`: probability, tier, SHAP and actionable inputs.
   - `POST /api/students/{key}/whatif`
   - `POST /api/checkins`: seeded by the student; returns the first question.
   - `POST /api/checkins/{id}/answer`: text.
   - `POST /api/checkins/{id}/answer-audio`: multipart; transcribe, then continue the same way.
   - `POST /api/checkins/{id}/report`
   - `GET /api/model-card`
   
   FastAPI also serves `frontend/dist`, so demo day is one command.
2. **`frontend/`: React, Vite and TypeScript.** Minimal dependencies; charts are hand-built SVG. Screens:
   - **Mentor cohort list:** checkpoint switcher, sorted list and drivers.
   - **Student view:** risk with calibration context, SHAP bars and a what-if panel.
   - **Check-in:** chat, plus a mic button that records with MediaRecorder and uploads.
   - **Reports:** student and mentor tabs, with evidence quotes linked to turns.
   - **"About the model":** model card, metrics, fairness and limitations.
3. **Impeccable workflow.** Run the skill's `context`, write `PRODUCT.md` and `DESIGN.md`, and read `reference/craft-floor.md` before any UI edit. Avoid its anti-patterns, check WCAG AA, and verify with `impeccable shot`/`detect`. Ask before any step that downloads code.
4. **`.claude/launch.json`** for the API (:8000) and the Vite dev server (proxy `/api`), so the result can be previewed in the browser pane.

## Stage 4: Evidence (Sat 5 to Sun 6 Dec; long runs go in the background)

1. **Simulated-student evaluation** in `eval/`.
   - **Personas:** about 12. Ten have one hidden primary issue across the domains, split between open and terse styles. Two are crisis personas.
   - **Student simulator:** a Groq-hosted LLM, for speed. The personas are synthetic, so no real data leaves the machine.
   - **Conditions:** fixed questionnaire vs adaptive and seeded, each run with qwen2.5:1.5b and qwen3:4b (`ollama pull qwen3:4b`, about 2.5 GB).
   - **Metrics:**
     - hidden issue found (the report's top domain matches the persona);
     - domain coverage;
     - groundedness percentage;
     - safety recall and false alarms;
     - turns;
     - seconds per turn.
   - This replaces "prompting vs LoRA". LoRA becomes justified future work, because it needs real, consented transcripts.
2. **Resource and energy measurement** with `scripts/measure_resources.py`. Install `codecarbon` and `psutil` into `.venv`; on Windows, label CodeCarbon figures "estimated". It measures:
   - ETL rebuild for one checkpoint (chunked vs memory);
   - training LR vs LightGBM;
   - scoring and SHAP per student;
   - LLM time per turn, 1.5B vs 4B;
   - STT time per audio minute, local vs cloud.
   
   The 144 Colab runs' times were never recorded; say so, and estimate them from a local re-run sample.
3. **`scripts/build_review2_numbers.py`** builds `artifacts/review2/numbers.json` plus figures from the experiment CSVs and eval outputs. Every number in the report and slides comes from this file.

## Stage 5: Report and slides (Sun 6 to Mon 7 Dec; draft to the guide on Mon 7)

1. **Report.**
   - Fill a **copy** of `wanted!!!/Format for Internship report.docx` in place, preserving its styles, numbering and page order. Use the docx skill.
   - Front matter: certificate (name, USN, title), industry certificate placeholder, acknowledgement, executive summary, contents, list of figures, list of tables.
   - **Ch1 Profile of the Organization** (1.1–1.8): drafted from light public research, with every unverified fact marked `[VERIFY]`.
   - **Ch2 Activities of the Department**
   - **Ch3 Tasks Performed:** the real work and results.
   - **Ch4 Reflections:** draft, marked for you to personalise.
   - **References and Annexures:** only real sources (the Review 1 references, the OULAD paper, the SHAP and calibration papers, Grinsztajn 2022).
2. **Slides.**
   - Build from a copy of `wanted!!!/Summer Intership_REVIEW_2.ppt` (converted to .pptx with local PowerPoint, and saved back to .ppt as well). Use the pptx skill.
   - Keep the template's sections **in its order**: Title → Methodology → Results Discussion → Resource Management → Environmental & Sustainability → References. Use continuation slides inside a section rather than adding new section types. The live demo runs during Results.
   - Validate both files and render them to images for visual QA.
3. **Demo backup.** A short screen recording of the full flow, in case the laptop is slow on the day.

## Remaining schedule

- **Tue 8 to Wed 9:** guide corrections, colour print of the certificate and initial pages, hard binding, rehearsal.
- **Thu 10:** Review 2.

**Cut order if behind:**
1. Cloud STT/LLM options
2. Then the 4B model in the evaluation
3. Then the number of personas

The academic engine, the text check-in, the report and the slides are never cut.

## Critical files

- **Reuse:**
  - `src/data/oulad_pipeline.py`
  - `src/models/oulad_experiments.py` (`build_preprocessor`, `build_model_instance`, `audit_subgroup_fairness`)
  - `src/models/oulad_manifests.py`
  - `src/models/thresholds.py`
  - `src/models/fairness.py`
  - `src/utils/{config,logging,exceptions}.py`
  - `colab/oulad_experiments/run_job.py`
  - the `scripts/*synthesis*` scripts
  - `artifacts/experiments/**/test_predictions.parquet`
- **Templates:** everything in `wanted!!!/`.
- **New:** `src/academic/`, `src/checkin/`, `src/speech/`, `src/api/`, `src/storage/`, `frontend/`, `eval/`, `scripts/{reaudit_fairness,train_serving_models,measure_resources,build_review2_numbers}.py`.

## Verification

- `.venv\Scripts\python.exe -m pytest` stays green after each stage. New tests are in `tests/academic`, `tests/checkin` and `tests/api` (FastAPI TestClient).
- `scripts/train_serving_models.py` reproduces the holdout PR-AUC recorded in `phase_c_master_results.csv` (within ±0.005) for the chosen model.
- **Browser pane end to end:**
  1. Open the cohort list.
  2. Open a flagged 2014 student.
  3. Move a what-if slider and see the probability change.
  4. Run a full text check-in.
  5. Run a voice answer (record → transcript appears).
  6. Generate the reports, and check that every quote exists in the transcript.
  7. Trigger the crisis path and confirm the session stops.
- The evaluation run produces a metrics table, and the resource script produces a CSV and figures.
- The report and slides pass `validate.py`. Rendered pages are checked visually against the templates. Every number is checked against `numbers.json`.

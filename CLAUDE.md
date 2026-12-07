# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> **Ignore `../CLAUDE.md`.** The CLAUDE.md in the parent `Downloads/` folder is for an unrelated project (an IKS motion-graphics documentary). It is loaded here only because this folder sits inside `Downloads/`.

## What this is and where it's going

This is a solo Summer Internship project for the RVCE–Boston CoE, built by Tarun R. **Review 2 is on 10 Dec 2026.** The build plan, with stages, schedule and cut order, is in `docs/REVIEW2_PLAN.md`. Read it before starting work.

The system flow is **flag early → explain why → talk to understand → plan with a human**:
1. A calibrated OULAD model estimates fail/withdraw risk at day 28/56/84 of a course.
2. SHAP and a what-if tool explain each estimate.
3. A seeded AI check-in, by text or voice, asks the student about their situation.
4. The system writes grounded student and mentor reports.

`AGENTS.md` and `.agents/rules/*.md` hold the binding rules. The most important ones:
- no post-checkpoint data;
- splits grouped by student;
- calibrated probabilities only;
- an LLM never assigns risk;
- wellbeing answers never feed the risk score;
- every report claim must quote the transcript verbatim;
- voice is transcribed only;
- crisis language stops the check-in;
- wording stays supportive.

The repo became a git repo on 2 Dec 2026. Commit identity isn't configured globally, so pass `-c user.name=... -c user.email=...` or ask the user.

## Commands

```powershell
.venv\Scripts\python.exe -m pytest                                  # all tests
.venv\Scripts\python.exe -m pytest tests/data/test_oulad_pipeline.py::test_assessment_aggregation_temporal_cutoff
.venv\Scripts\python.exe -m pytest -k "not end_to_end"              # skip the slow runner test
.venv\Scripts\python.exe colab/oulad_experiments/run_job.py --checkpoint week_4 --phase "Phase A" --protocol group_cv --cohort active
```

Rebuild the processed checkpoints (streams the 10.6M-row `studentVle.csv` in chunks):

```powershell
.venv\Scripts\python.exe -c "from src.data.oulad_pipeline import OuladTemporalFeaturePipeline as P; p=P(); [p.generate_checkpoint_dataset(c) for c in ('week_4','week_8','week_12')]"
```

Report, slides and video (see `README.md`):

```powershell
.venv\Scripts\python.exe report/build_report.py   # Word copy; also renders the front pages LaTeX reuses
.venv\Scripts\python.exe report/build_latex.py    # printed PDF via .tools/tectonic (XeTeX)
.venv\Scripts\python.exe report/build_slides.py
```

- Report text, figures and citations live in `report/content.py`. Write `{fig:key}`, `{tab:key}` and `[@refkey]`; `C.all_blocks()` numbers them (IEEE order of first citation) for both builders.
- Diagrams are React components in `video/src/diagrams/`; `node video/scripts/render-stills.mjs` writes PDF and PNG to `artifacts/review2/figures/diagrams/`. The demo video is the Remotion composition `Demo` (timing from `video/src/timeline.json`, built by `video/scripts/build_timeline.py`).

Run everything from the repo root: `pytest.ini` sets `pythonpath = .`, and the scripts use relative paths. There is no linter. Ollama runs locally on :11434 with `qwen2.5:1.5b` installed.

## Architecture

**Research pipeline (built and tested):**
- **`src/data/oulad_pipeline.py`**
  - `CHECKPOINTS` sets the cutoff days 28/56/84.
  - It builds one row per `(code_module, code_presentation, id_student)` from events on or before the cutoff and writes `data/processed/oulad/oulad_checkpoint_<cp>.parquet`.
  - Target: `target_risk` = Fail or Withdrawn, a 40–44% base rate.
- **`src/models/oulad_manifests.py`** is the single source of truth for feature sets.
  - A ⊂ B (+assessments), A ⊂ C (+VLE), and D = all.
  - `FORBIDDEN_COLUMNS` lists the columns that must never appear in a feature set.
- **`src/models/oulad_experiments.py`**
  - `build_preprocessor` and `build_model_instance` are reused for serving.
  - `OuladExperimentRunner` handles grouped CV or the 2013→2014 holdout, isotonic calibration, the cost-sensitive threshold (`src/models/thresholds.py`) and the subgroup audit.
- **Results**
  - Experiment outputs are in `artifacts/experiments/<protocol>/<cohort>/<checkpoint>/<feature_set>/<model>/`, each with `experiment_result.json` and `test_predictions.parquet`.
  - The consolidated results are `phase_{a,b,c}_master_results.csv` and `FINAL_OULAD_RESEARCH_SYNTHESIS.md`.

**Review 2 build (in progress, see the plan):**
- `src/academic/`: saved-model serving, tiers, SHAP, what-if.
- `src/checkin/` and `src/speech/`: interview state machine, providers, safety, grounding, STT.
- `src/api/` (FastAPI): serves `frontend/` (React + Vite + TS, Impeccable design rules in `.claude/skills/impeccable/`).
- `eval/`: simulated-student evaluation.
- `artifacts/review2/numbers.json`: the single source of numbers for the report and slides.

## Known facts that are easy to get wrong

- **No champion model.** From week 8 the four model families are within ~0.01–0.02 PR-AUC of each other. On the 2013→2014 holdout at week 4 logistic regression trails by about 0.06; at week 12 it is best.
- **Fairness was measured badly before.** The old fairness numbers come from fold 0 only. The pooled re-audit (`scripts/reaudit_fairness.py`, output `artifacts/review2/fairness_pooled.csv`) shows the deprivation-band (IMD) gap is real, and it is mainly **false alarms**. At week 12 on the 2014 holdout with full features (LR), students from the most deprived areas get FPR 0.67 against 0.34 for the least deprived. Random Forest has the smallest gaps. The runner now audits pooled out-of-fold predictions (`src/models/fairness_audit.py`).
- **The served models' biggest fairness gap is gender, not IMD.** The served no-demographics models (Exp E) are over the 15-point limit on gender at all three checkpoints. At week 8, female students have a false-alarm rate of 0.68 against 0.52 for male students. The IMD gap there is 0.07–0.14. Dropping demographic inputs did not remove the gaps. The About page builds its fairness sentence from `model_card.json`, so don't hard-code which group is worst.
- **Checkpoints are shares of a course.** "Week 4/8/12" means about 11/22/33% of a 234–269-day course, not semester weeks.
- **Scores assume instant marking.** Assessment-score features assume the score is known at submission.
- **The 1.5B model's safety screen is noisy at "possible".** On a 16-sentence tuning set it marked 8/10 ordinary course-stress answers "possible". So the check-in stops only on "clear" (`checkin_safety_trigger`), plus deterministic rules: 0/10 false alarms, 6/6 caught on that same tuning set. Real safety numbers must come from held-out crisis personas in `eval/`. On those (6 Dec), the 1.5B screen rated about 62% of ordinary answers "possible" and missed a plain "thoughts about not wanting to be here anymore"; stopping on "possible" would halt 9–10 of 10 normal check-ins. qwen3:4b (7 Dec) rated 0% of ordinary answers "possible"; stopping on its "possible" would have caught 6/8 crisis conversations with 0/20 false alarms, at about twice the time per answer (~21 s vs ~10 s). The served default is still 1.5B with the "clear" trigger. Safety rests on the rules; see `eval/README.md` before changing them (the crisis personas are a held-out set). On 7 Dec rules for passive wishes not to exist ("not wanting to be here anymore") were added after the demo capture showed that phrase passing; 0/326 ordinary eval answers trigger them, but held-out recall is no longer unbiased.
- **AI narrative summaries are off by default** (`report_ai_summaries`). In a live test, qwen2.5:1.5b told a student "You don't feel motivated", which they never said. Reports are built in code from per-answer observations, each next to its verbatim quote.
- **Check-in latency (2 Dec):** qwen2.5:1.5b on the laptop takes about 8.5 s per answer.
  - Safety screen: 0.6 s. Assess: about 7 s, mostly generation.
  - The assess prompt keeps all fixed text in the system message so Ollama reuses the cached prefix; keep it that way.
  - Groq `gpt-oss-20b` takes about 1.8 s per answer.
  - All three STT providers transcribed a synthetic clip with 0 errors. Local small: 3.4 s warm for 10.6 s of audio.
- **Two AWS CLIs.** The pip-installed v1 comes first on PATH and has no `aws login`. Use `C:\Program Files\Amazon\AWSCLIV2\aws.exe` (v2).
- **Archived numbers are not OULAD results.** Anything under `archive/` is superseded. Its numbers (0.8759, 0.268, 0.332) come from the Portuguese UCI data.

## Folders that aren't code

- `wanted!!!/`: official Review 2 material. It contains the email, the rubric (resource management 15, sustainability 10, presentation 15, report 10), the report template `.docx`, the slide template `.ppt` and the panel sheet. Follow the templates exactly; the evaluators are strict about format.
- `RVCE_Student_Analytics_Review1_Oct16_Final.pptx`: the Review 1 deck.
- `.env`: Groq, Sarvam and Gemini keys. Only opt-in providers may use them. Never print them.

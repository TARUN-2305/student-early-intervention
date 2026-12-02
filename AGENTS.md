# AGENTS.md: Academic Early-Warning & Check-in Assistant

RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44). This is the Summer Internship project "AI-based student performance prediction and early intervention using academic and wellbeing student data".

This file defines the project's scope and the rules every agent must follow. Detailed rules are in `.agents/rules/`. The build plan for Review 2 (10 Dec 2026) is `docs/REVIEW2_PLAN.md`.

## 1. What the system does

**Flag early → explain why → talk to understand → plan with a human.**

1. **Detect.** A calibrated tabular model estimates each student's risk of **not completing a course** (OULAD `final_result` ∈ {Fail, Withdrawn}). It runs at three checkpoints: day 28, 56 and 84 of a 234–269-day course, roughly 11%, 22% and 33% of the way through.
2. **Explain.** SHAP shows which signals drive the estimate. A what-if tool changes only inputs a student controls, such as submissions, scores and online activity.
3. **Understand.** A short adaptive AI check-in, by text or voice, is seeded with that student's flagged drivers. It asks about study routine, workload, understanding, motivation, wellbeing and support.
4. **Plan.** It produces a student summary and a mentor report. Every claim cites the transcript line it came from, and a human mentor decides what happens next.

**What the terms mean, honestly:**
- "Performance prediction" means non-completion risk. It does not predict marks.
- "Academic data" means OULAD (UK Open University, 2013–2014): assessments and online learning-platform (VLE) activity.
- "Wellbeing data" means only what a student says in the check-in.

## 2. Non-negotiable rules

1. **No future data.** A feature at checkpoint T uses only events at or before T. Splits are grouped by `id_student`.
2. **Calibrated probabilities only.** Users see probabilities only after isotonic calibration. Thresholds come from training/validation data, never from test data.
3. **The model decides risk, never an LLM.** LLMs only ask questions and summarise.
4. **Wellbeing answers never change the risk score.** They are self-reported and go only into the support plan.
5. **Grounded reports.** Every report claim carries a verbatim transcript quote. Code checks this, and claims that fail are dropped.
6. **Voice is transcribed only.** No emotion or acoustic analysis, and no decisions from how someone sounds.
7. **Safety first.** Crisis language stops the check-in, shows a helpline and the mentor contact, and flags the report for urgent human follow-up. The check-in never uses diagnosis language.
8. **Supportive wording.** Use "check-in suggested", never "high-risk student" or "failing". The system never triggers punitive actions.
9. **Fairness is measured properly.** Gaps are computed on pooled out-of-fold predictions, for both recall and FPR. "Missing" and small groups (n<250) are reported separately. A gap above 0.15 is flagged.
10. **Honest numbers.** Every number in the report, slides or UI comes from experiment outputs or `artifacts/review2/numbers.json`. Never copy numbers from archived documents.
11. **OULAD is not RVCE data.** Never present OULAD results as if they were from RVCE students. What transfers to RVCE is the pipeline, after retraining on consented local data.

## 3. Directory layout

```
src/data/        OULAD point-in-time feature pipeline (chunked VLE streaming)
src/models/      Feature manifests, experiment runner, thresholds, fairness
src/academic/    Serving: saved-model loading, tiers, SHAP, what-if          (Review 2 build)
src/checkin/     Check-in state machine, LLM providers, safety, grounding     (Review 2 build)
src/speech/      Speech-to-text providers (local faster-whisper default)      (Review 2 build)
src/api/         FastAPI backend; serves the built React app                  (Review 2 build)
frontend/        React + Vite + TypeScript UI                                 (Review 2 build)
configs/         Experiment matrix
colab/           Sharded, resumable experiment runner for Colab
scripts/         Result consolidation and report/figure generation
artifacts/       Experiment outputs, figures, Review 2 numbers
eval/            Simulated-student evaluation of the check-in                 (Review 2 build)
archive/         Superseded UCI prototype and stale docs. Do not use.
```

## 4. Rule index (`.agents/rules/`)

- `project-core.md`: invariants, stack, anti-patterns.
- `architecture.md`: components and their contracts.
- `coding-conventions.md`: Python and TypeScript standards.
- `testing.md`: required tests.
- `security.md`: privacy, consent, secrets, external APIs.
- `project-domain.md`: dataset facts, metrics, checkpoint definitions.

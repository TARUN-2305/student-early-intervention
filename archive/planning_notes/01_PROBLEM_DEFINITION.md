# 01 — Problem Definition

## 1. The mentor's problem statement, restated precisely

The mentor's brief is broad by design ("AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics"). Before choosing datasets or models, it's worth pinning down exactly what decision the system is meant to improve — because that choice cascades into everything downstream (what counts as leakage, which metric is primary, what the recommendation module should say).

**Loose version (what was given):** predict student performance/risk, explain the prediction, recommend improvements, show it on a dashboard.

**Tightened version (what we propose to build):** *At a defined checkpoint in the semester (e.g., after Internal Assessment 1, or at a fixed week number), using only information available up to that point, flag students whose trajectory suggests elevated risk of a poor outcome (backlog / low CGPA impact / possible dropout-adjacent disengagement), explain the flag in terms a faculty mentor and the student can both act on, and suggest a concrete next step.*

The tightened version matters because it forces three decisions the loose version leaves dangerously implicit:

1. **A checkpoint, not "the end of semester."** If you only ever predict from data available at the end of the course, the "warning" arrives too late to be a warning — it's just a final grade classifier wearing an early-warning costume. This is elaborated in `12_DATA_LEAKAGE_AND_EVALUATION.md`.
2. **"Risk," not "performance."** Predicting a continuous grade to two decimal places is a harder, less useful, and more leakage-prone task than flagging a small number of risk tiers that a mentor can act on. Multi-class or ordinal risk levels (e.g., Low / Moderate / High) are what the early-warning literature actually uses (see `07`).
3. **A recipient and an action.** A prediction with no recipient and no action is a science-fair project, not a product. The Boston CoE framing (`24_INDUSTRY_AND_PRODUCT_STRATEGY.md`) asks precisely this: who receives the flag, and what can they *do* with it that they couldn't already do by scanning a spreadsheet?

## 2. Stakeholders and what each one needs

| Stakeholder | Question they're actually asking | What the system should give them |
|---|---|---|
| Class mentor / faculty advisor | "Which of my ~60 students need a conversation this week, and about what?" | A short, sorted list with 1–3 named contributing factors per student, not a raw probability |
| HOD / department | "Is a whole cohort or course drifting, and where?" | Aggregate risk distribution by course/section, trend over checkpoints |
| Student | "Am I okay, and if not, what specifically should I do differently?" | A private, non-judgmental view of their own indicators + a concrete, resourced next step |
| Mentor (Dr. Reddy) / evaluators | "Is this more than a Kaggle notebook wrapped in Flask?" | Evidence of correct methodology (no leakage), real experiments, honest limitations |

A system that only serves the last row (impressing evaluators) without serving the first three is exactly the "artificial novelty" the brief warns against. Conversely, a system that nails rows 1–3 largely earns row 4 for free.

## 3. What counts as "at risk" — and why this needs a decision, not an assumption

The literature does not agree on a single definition of "at risk," and neither should you without discussing it explicitly with the mentor (see the question list in `22_MENTOR_QUESTIONS.md`). Common operational definitions, each with different implications:

- **Outcome-based (retrospective label):** failed a course / did not clear an internal / backlog generated. Easy to construct from institutional data, but only observable after the fact — useful for training, not by itself for real-time flagging.
- **Threshold-based (rule discretization of a continuous predicted score):** e.g., predicted probability of failing > 0.3. Requires calibration to be meaningful (`08`, `12`).
- **Trajectory-based (change over time):** a student whose attendance or IA score is *declining* relative to their own baseline, even if their absolute level isn't yet alarming. This is arguably more actionable and less stigmatizing than an absolute cutoff, and is closer to what the dataset used by Realinho et al. (2021) implicitly supports, since it captures performance at both semester-end checkpoints rather than a single snapshot.
- **Multi-tier (Low/Moderate/High):** most early-warning systems in practice (Purdue's Course Signals used a red/yellow/green traffic-light system — Arnold & Pistilli, 2012) use 3 tiers rather than a binary flag, because a binary flag either over-triggers (too many "false alarms" that mentors learn to ignore) or under-triggers.

**Recommendation:** adopt a 3-tier trajectory-aware definition (Low / Moderate / High risk) recomputed at each checkpoint, with the underlying continuous, calibrated probability retained for the XAI and evaluation layers. Full reasoning in `07_EARLY_WARNING_SYSTEMS.md`.

## 4. Explicit scope boundaries (what this project will *not* attempt)

Being explicit about what's out of scope is itself part of a strong proposal — it shows the team understands the difference between "hard and worth doing" and "hard and not worth doing" for an internship timeline (see `19_IMPLEMENTATION_ROADMAP.md` and the MUST/SHOULD/NICE/AVOID triage in each relevant file).

- **Not** a system that makes automated decisions about students (e.g., auto-flagging for academic probation). It surfaces information for a human (mentor/advisor) to act on. This is a load-bearing design choice for the fairness/ethics positioning in `13`.
- **Not** a general-purpose LMS or attendance system — it consumes data that such systems already produce.
- **Not**, initially, a system trained on live RVCE student data — see the dataset strategy discussion in `03`, which recommends starting on public data and treating institutional data as a stretch goal contingent on mentor/institutional approval.
- **Not** attempting deep learning at a scale where it would actually outperform gradient boosting — the datasets realistically available (hundreds to low tens of thousands of rows) are exactly the regime where trees still win (Grinsztajn et al., 2022 — see `06`), so a defensible novelty claim should not rest on "we used a neural network."

## 5. Success criteria (how "meaningfully better than baseline" will actually be judged)

Borrowed and adapted from `14_EXPERIMENT_DESIGN.md` and `15_ABLATION_STUDIES.md`, stated here so the problem definition and the evaluation plan agree from day one:

1. A leakage-safe, checkpoint-based (not end-of-course) prediction setup, demonstrated by comparing against a deliberately leaky baseline and showing the accuracy drop (this drop is itself a result worth reporting, not an embarrassment).
2. Calibration quality (Brier score / reliability curve), not just accuracy — a model whose "80% risk" students fail 80% of the time is more useful than one that is merely well-ranked.
3. At least one local explanation type beyond a SHAP bar chart (counterfactual or similar), user-tested informally with at least one real mentor/student for comprehensibility.
4. A recommendation module whose suggestions are traceable to specific contributing factors, not a static if/else table.
5. A working, demoable web app — faculty and student views — connected to the above, not just notebooks.

---
*Related reading in this order: `12_DATA_LEAKAGE_AND_EVALUATION.md` → `07_EARLY_WARNING_SYSTEMS.md` → `11_RESEARCH_GAPS_AND_NOVELTY.md`.*

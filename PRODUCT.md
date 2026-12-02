# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

- **Frontend:** React, Vite and TypeScript in `frontend/`. Charts are hand-built SVG, with no chart library.
- **Backend:** FastAPI in `src/api/`. It serves the built `frontend/dist`, so the demo starts with one command.
- **Device:** a Windows laptop (i3, 8 GB RAM, no GPU) running everything locally: Ollama `qwen2.5:1.5b` for the interviewer and faster-whisper for speech.
- **Cloud providers:** Groq and Sarvam are opt-in only and get synthetic or demo text.

## Users

**Mentor (primary).** A faculty mentor or tutor responsible for students in a course.
- They open the tool at a course checkpoint (day 28, 56 or 84, about 11/22/33% of the course).
- Their job: see who may need support and why, invite those students to a check-in, read what the student said, and decide the next step.
- They are busy and scanning a list, not studying a dashboard.

**Student.** Arrives from a mentor's invite.
- Their job: understand what the check-in is, decide whether to take part, answer by text or voice, read their own summary, and choose whether to share it with their mentor.
- They may be stressed or behind, and must never feel judged or scored.

**Evaluators (secondary).** The Review 2 panel (guide and member) reads the "About the model" page to judge method, honesty and fairness.

## Product Purpose

**Flag early → explain why → talk to understand → plan with a human.**

1. A calibrated model estimates a student's risk of failing or withdrawing at a checkpoint.
2. SHAP explains which activity patterns drive the estimate, and a what-if tool shows model scenarios for things the student controls.
3. An AI check-in, seeded with those reasons, asks the student about their situation.
4. The system writes a student summary and a mentor report. Every observation sits next to the student's own words.

Success is a mentor who reaches the right students sooner with a better first conversation, and a student who feels heard rather than labelled. The academic estimate and the check-in findings appear side by side in one student view. Check-in answers never change the risk score, and there is no "psychological score".

## Positioning

Most early-warning tools stop at a risk flag. This one connects the flag to a conversation:
- The check-in is seeded with that student's actual reasons.
- Reports quote the transcript verbatim, and the code verifies that every quote really appears in it.
- The student, not the system, decides whether the mentor sees the summary. A crisis stop is the one exception: it always alerts the mentor.

## Operating Context

**Data.** Public, anonymised OULAD data (Open University Learning Analytics Dataset).
- The models are trained on the 2013 presentations and served on the held-out 2014 students, so the demo shows real out-of-time students, identified by OULAD IDs. No RVCE student data is used.
- "Week 4/8/12" means checkpoints at day 28/56/84, which are shares of a 234–269-day course.

**Flow.**
1. The mentor picks a checkpoint and module, scans students by priority, opens one, and invites them.
2. The student opens the invite, gives consent, and completes a check-in of about 6–12 questions by text or voice.
3. The student reads their summary and shares it, or doesn't.
4. The mentor reads the mentor report and records a follow-up.

**Demo.** No real authentication: a role switcher (Mentor / Student) on demo data. Real SSO and role-based access are future work.

**Review 2.** A live demo on 10 Dec 2026 on the laptop, presented on a projector.

## Capabilities and Constraints

**Mentor sees:**
- probability with calibration context;
- a supportive tier: no flag, "check-in suggested" or "priority check-in";
- top reasons in plain words;
- what-if scenarios, labelled "model scenario, not a causal promise";
- check-in status;
- shared reports;
- urgent safety alerts.

**Student sees** plain activity facts only, such as "1 of 2 assignments due so far not submitted" or "last activity 18 days ago". No risk percentage, no tier, no model language. *(Confirmed with the user, 2 Dec 2026.)*

**Check-in flow:**
- A consent screen comes first. It states what is asked, what is stored, that this is not a diagnosis, that answers never change any score, that any question can be skipped, and that the student decides on sharing.
- **The mentor invites.** Students do not self-start. *(Confirmed.)*
- **The student reviews, then shares.** The mentor sees a report only after the student presses Share. *(Confirmed.)*
- **A crisis stop** pauses the check-in, shows Tele-MANAS 14416 / 1-800-891-4416 and 112, and always flags the mentor urgently, regardless of sharing.
- **Voice** is transcribed only. Audio is never stored, and nothing is inferred from the voice itself.

**Latency.** The local interviewer takes about 8.5 s per answer, so the UI must make that wait calm and legible.

**Undecided:** how mentors are assigned to students (the demo shows a whole module presentation); notifications; persistence beyond the local SQLite demo store.

## Brand Commitments

- **Project:** Summer Internship, RVCE–Boston CoE. Team 180, Tarun R (1RV23CS271).
- **Voice:** supportive, plain and non-judgemental. Never "at-risk student", "failing", "diagnosis" or "disorder". Use "may need support", "check-in suggested" and "priority check-in".
- **Brand:** no logo or visual identity is committed yet.

## Evidence on Hand

- Served models and model cards in `models/academic/<checkpoint>/`.
- Experiment results in `artifacts/experiments/`.
- Pooled fairness re-audit in `artifacts/review2/fairness_pooled.csv`. The deprivation-band false-alarm gap is real and must be shown, not hidden.
- Evaluation numbers will live in `artifacts/review2/numbers.json`, which doesn't exist yet. Do not invent metrics in the UI.
- No testimonials, users, institutional deployments or outcome claims exist. Do not fabricate any.

## Product Principles

1. **A flag starts a conversation, never a verdict.** Every risk surface leads to a human action, and nothing is automatic.
2. **Show the evidence.** Reasons come from SHAP, observations come with verbatim quotes, and limitations are stated where the number is shown.
3. **The student owns their words.** Consent before, and a choice to share after. Safety is the only override.
4. **Honest numbers only.** Calibrated probabilities with context, the fairness gaps shown, and nothing that isn't in the data files.
5. **Calm under load.** Slow local AI, a projector and a stressed student all call for clarity over flourish.

## Accessibility & Inclusion

- Target WCAG 2.2 AA.
- It must read clearly on a projector at the review, and work by keyboard.
- Voice is optional, never required. Text always works.
- Students are Indian university students, often with English as a second language: plain wording and short sentences.

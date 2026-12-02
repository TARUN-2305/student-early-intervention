# 11 — Research Gaps & Novelty Candidates

**This is the core deliverable of the whole knowledge base.** Every candidate below is grounded in a specific weakness documented in `04`–`09`, not invented. Each follows the structure requested: existing approach, problem, our proposed improvement, why it matters, how to implement, dataset required, experiment required, baseline, expected measurable improvement, difficulty, risk. Levels follow the brief's own scale (1=engineering, 2=methodological, 3=experimental contribution, 4=potential research contribution).

## Ranked summary

| Rank | Candidate | Level | Difficulty | Recommended? |
|---|---|---|---|---|
| 1 | Temporal, checkpoint-based early-warning formulation | 2–3 | Medium | **Core — build this** |
| 2 | Calibrated risk probabilities | 2 | Low | **Core — build this** |
| 3 | Counterfactual explanations layered on SHAP | 2–3 | Medium | **Core — build this** |
| 4 | RAG-grounded, traceable recommendation module | 2–3 | Medium | **Core — build this** |
| 5 | Subgroup fairness audit | 3 | Medium | **Core — build this** |
| 6 | Cost-sensitive threshold selection | 2 | Low | **Core — build this** |
| 7 | Grounded LLM explanation-narration layer | 2 | Low–Medium | Strongly recommended addition |
| 8 | Cross-dataset domain-shift generalization test | 3–4 | Medium–High | Strong stretch goal |
| 9 | Uncertainty estimation on risk scores (conformal prediction) | 3 | Medium | Good stretch goal |
| 10 | Knowledge-tracing-inspired coarse topic mapping | 3 | High | Optional, single-course pilot only |
| 11 | Survival-analysis framing of dropout | 3–4 | High | Optional, if team has an ML-strong member with bandwidth |
| 12 | Calibrated stacking/ensemble | 1–2 | Low | Nice-to-have, low research value on its own |

---

### 1. Temporal, checkpoint-based early-warning formulation

- **Existing approach:** Most published student-performance papers (including the field's own most-used benchmark, Cortez & Silva 2008) predict a final grade using features available at or near the end of the course — see `04` row 1 and `12`.
- **Problem:** This is not actually early warning; it's late diagnosis with good accuracy numbers. The dataset's own documentation confirms the leakage (G3 correlates strongly with G1/G2).
- **Our proposed improvement:** Reformulate as a checkpoint-based prediction task — train and evaluate separate models (or one model with a `checkpoint_week` feature) using only information available at Week 4, Week 8, etc., strictly excluding any feature that wouldn't yet be known.
- **Why it matters:** This is the single change that converts the project from "a grade classifier" into "an actual early-warning system," which is literally what the brief asked for in its own section title.
- **How to implement:** For OULAD (has genuine daily granularity), construct features using only `studentVle`/`studentAssessment` rows dated before the checkpoint. For the dropout dataset (two real checkpoints — end of semester 1 and semester 2), train separately on semester-1-only features vs. semester-1+2 features and compare.
- **Dataset required:** OULAD (primary, for genuine multi-checkpoint granularity); UCI dropout dataset (secondary, two-checkpoint version).
- **Experiment required:** Accuracy/PR-AUC/calibration at each checkpoint, plotted as a curve (performance should rise as more checkpoints become available — the shape of that curve is itself a result).
- **Baseline:** A naive "use all available features regardless of timing" model (deliberately leaky), to *quantify* the accuracy this formulation gives up in exchange for actually being early — an honest, reportable trade-off rather than a hidden one.
- **Expected measurable improvement:** Not necessarily higher accuracy (a leaky baseline will likely look better on paper) — the actual improvement is a valid, actionable prediction *earlier* in the semester, quantified by the gap between checkpoint-based and leaky performance, and by how early useful (above-chance, reasonably calibrated) predictions become available.
- **Difficulty:** Medium — mainly careful feature-engineering discipline, not new algorithms.
- **Risk:** A recent (Dec. 2025) arXiv paper doing almost this exact experiment on OULAD found that **static (enrollment-time) features can dominate temporal (activity) features** at early checkpoints (`04` row 17) — a real, citable finding that means your team's version of this experiment might show temporal features add less than expected. This is not a reason to avoid the experiment; a well-designed ablation that empirically checks this (rather than assuming either answer) is good science either way, and the finding itself is a legitimate result to report.

### 2. Calibrated risk probabilities

- **Existing approach:** Most baseline pipelines report a raw classifier probability or score without checking whether it's calibrated (i.e., whether "70% predicted risk" corresponds to roughly 70% of such students actually being at risk).
- **Problem:** An uncalibrated score can rank students correctly while being numerically meaningless — actively misleading if shown to a mentor as "this student has an 85% risk."
- **Our proposed improvement:** Apply explicit post-hoc calibration (Platt scaling or isotonic regression, e.g., scikit-learn's `CalibratedClassifierCV`) to the chosen model, and report a reliability diagram + Brier score, not just accuracy.
- **Why it matters:** Directly determines whether the risk tiers in `07` mean what they claim to mean — arguably the highest value-per-effort item on this entire list.
- **How to implement:** Standard library functionality; the work is in evaluating and reporting it correctly (train/calibration/test split kept separate — calibrating on your test set would itself be a leakage error).
- **Dataset required:** Any of the four.
- **Experiment required:** Before/after reliability diagrams and Brier scores for at least your best classical model.
- **Baseline:** The same model's raw (uncalibrated) output.
- **Expected measurable improvement:** Lower Brier score / visibly straighter reliability curve; accuracy/AUC should be roughly unchanged (calibration reshapes probabilities, it doesn't change ranking) — that similarity is itself worth stating, since it shows calibration is "free" in ranking-performance terms.
- **Difficulty:** Low.
- **Risk:** Minimal — this is close to strictly beneficial and low-cost, which is exactly why it belongs in the "core" tier regardless of which other novelty directions you pick.

### 3. Counterfactual explanations layered on SHAP

- **Existing approach:** Most EDM papers with an XAI component stop at a global or local SHAP bar chart (`04` row 9, `08`).
- **Problem:** A SHAP value tells you *that* a feature mattered, not *how much it would need to change* to help — the gap Rosé et al. (2019) and Wachter et al. (2017) both name from different angles.
- **Our proposed improvement:** A constrained counterfactual search over actionable (mutable) features only, producing statements like "if attendance had been 10 points higher, predicted risk tier would likely drop from High to Moderate."
- **Why it matters:** Converts an explanation into something closer to a recommendation, and is the one explanation type genuinely absent from every existing system reviewed in `05`.
- **How to implement:** See the practical approach sketched in `08` — a bounded local search over actionable features re-scored through the calibrated model, not a from-scratch optimization framework.
- **Dataset required:** Any, but most meaningful on the dropout dataset or OULAD, which have clearer "actionable" (mutable) vs. "fixed" (demographic) feature splits.
- **Experiment required:** Coverage check (what fraction of high-risk students get a valid, realistic counterfactual) + a small informal usability check with a real mentor/student.
- **Baseline:** SHAP-only local explanation, presented side-by-side.
- **Expected measurable improvement:** Not a numeric model-performance improvement — the improvement is in explanation actionability/usability, which should be evaluated qualitatively (the informal check above) since there's no single accepted quantitative metric for "how actionable is this explanation."
- **Difficulty:** Medium.
- **Risk:** Must be restricted to mutable features (see `08`) or it produces nonsensical/inappropriate suggestions (e.g., "if you were male, risk would decrease") — a hard constraint, not a nice-to-have.

### 4. RAG-grounded, traceable recommendation module

- **Existing approach:** Rule-based lookup tables (the anti-pattern the mentor explicitly named) or, at the other extreme, an ungrounded LLM prone to inventing resources.
- **Problem:** Neither is personalized *and* trustworthy at once.
- **Our proposed improvement:** The hybrid pipeline in `09` — content-based retrieval from a small curated resource KB, optionally narrated by an LLM constrained to only reference retrieved content.
- **Why it matters:** Satisfies the brief's explicit demand for something beyond the rule-based anti-pattern, with a documented hallucination-mitigation mechanism (`10`) rather than an unaddressed risk.
- **How to implement:** Build the curated KB first (`18`), then the tag-matching retrieval, then (optionally) the LLM narration layer.
- **Dataset required:** Any of the four for the trigger side; a separately hand-curated resource KB for the retrieval side (this KB construction is itself real, reportable work).
- **Experiment required:** Faithfulness audit (`10`, Section 4) on a sample of generated recommendations.
- **Baseline:** The static rule-based table, built deliberately as a comparison point ("here's what the naive version would have said, here's what ours says instead").
- **Expected measurable improvement:** Faithfulness rate (near 100% by construction, since retrieval is constrained) + qualitatively richer, more specific recommendations than the rule-based baseline, illustrated with side-by-side examples in the report.
- **Difficulty:** Medium.
- **Risk:** Resource-KB curation is real work that's easy to underestimate — scope it to one or two pilot courses rather than the whole curriculum (see `18`, `19`).

### 5. Subgroup fairness audit

- **Existing approach:** Most EDM papers report a single aggregate accuracy/F1 and stop — Baker & Hawn (2021) document this as a field-wide pattern, not an isolated gap.
- **Problem:** A model can look good in aggregate while performing meaningfully worse for a specific subgroup (their review documents this happening in both directions across different studies — sometimes disadvantaging one gender, sometimes the other, with no universal pattern).
- **Our proposed improvement:** Explicitly report performance (recall, calibration) broken out by the sensitive attributes present in your chosen dataset (e.g., gender, displaced status, or age band on OULAD).
- **Why it matters:** Directly answers a question any serious reviewer will ask ("does this work equally well for everyone"), and is a real, field-recognized open problem, not manufactured novelty.
- **How to implement:** Standard grouped-metric computation (e.g., `sklearn`'s metrics computed per subgroup, or a fairness-specific library) — no new modeling technique required, just deliberate reporting.
- **Dataset required:** UCI dropout dataset or OULAD (both have documented sensitive attributes — see `03`).
- **Experiment required:** Per-subgroup recall/calibration table, flagged if any gap exceeds a reasonable threshold.
- **Baseline:** Aggregate-only reporting (i.e., what most papers do), shown side-by-side to make the point.
- **Expected measurable improvement:** Not necessarily a "better" number — the contribution is *visibility* into gaps that would otherwise be hidden, which is itself the point.
- **Difficulty:** Medium (conceptually simple, but requires care in interpretation — see `13` for how to avoid overclaiming from small subgroup sample sizes).
- **Risk:** Small subgroup sizes can make per-group metrics noisy — report confidence appropriately and don't overclaim a "bias" finding from a handful of students.

### 6. Cost-sensitive threshold selection

- **Existing approach:** Default 0.5 threshold, rarely justified.
- **Problem:** Implicitly treats a missed at-risk student and an unnecessary check-in as equally costly, which is very unlikely to be true (see `07`).
- **Our proposed improvement:** An explicit, stated cost ratio (agreed with the mentor) driving threshold selection, with the resulting precision/recall trade-off shown transparently.
- **Why it matters:** Turns a hidden default into a documented, defensible design decision — cheap to do, meaningfully more rigorous.
- **How to implement:** Threshold sweep over the validation set's PR curve, selecting the point matching the stated cost ratio.
- **Dataset required:** Any.
- **Experiment required:** PR curve with the chosen operating point marked and justified.
- **Baseline:** Default 0.5 threshold.
- **Expected measurable improvement:** Recall at the high-risk tier should improve relative to the default threshold, at a stated, deliberate precision cost.
- **Difficulty:** Low.
- **Risk:** Minimal.

### 7. Grounded LLM explanation-narration layer

- Full treatment in `10`. Summary: narrate already-computed SHAP/counterfactual output in plain language; never let the LLM decide the prediction or invent facts. Low-medium difficulty, low risk if scoped exactly this narrowly, high demo value for the "Boston CoE, GenAI-aware" framing (`24`).

### 8. Cross-dataset domain-shift generalization test

- **Existing approach:** Papers in this space almost universally train and test on one dataset from one institution.
- **Problem:** Says nothing about whether a model (or, more realistically, a *feature-importance pattern*) transfers to a different institution — directly relevant given none of our public datasets are Indian.
- **Our proposed improvement:** Train on one Tier-A dataset, evaluate feature-importance stability and (where features can be reasonably aligned, e.g., "attendance/engagement," "prior performance," "socio-economic proxy") coarse predictive transfer on another.
- **Why it matters:** This is precisely the "generalizability" challenge Romero & Ventura's survey flags as a named, open, field-recognized problem (`04`) — and it directly foreshadows the real question of whether *this* project's findings would hold if institutional RVCE data becomes available later.
- **How to implement:** Align feature categories (not exact columns) across two datasets, train on one, and report how much calibration/ranking quality degrades on the other using only the shared feature categories.
- **Dataset required:** Two of the four Tier-A datasets.
- **Experiment required:** Performance-degradation table + qualitative discussion of which factors transferred and which didn't.
- **Baseline:** Same-dataset train/test performance, as the "no domain shift" reference point.
- **Expected measurable improvement:** A quantified, honest transfer-degradation number — a legitimate result whether the degradation is small (good news, evidence of generalizable patterns) or large (also a legitimate, reportable finding about domain specificity).
- **Difficulty:** Medium-high (feature alignment across differently-structured datasets is genuinely fiddly).
- **Risk:** Feature categories may not align cleanly enough to be meaningful — scope this as a Level 3–4 stretch goal, not a core deliverable, and be prepared to report a partial/qualified version.

### 9. Uncertainty estimation on risk scores (conformal prediction)

- **Existing approach:** A single point-probability output, with no stated confidence interval.
- **Problem:** Two students both flagged "65% risk" might have very different underlying certainty (e.g., one based on rich multi-checkpoint data, one based on sparse early-semester data) — a single number hides this.
- **Our proposed improvement:** Apply split conformal prediction to produce a prediction *set* or interval with a formal coverage guarantee, particularly valuable for early checkpoints where data is sparse.
- **Why it matters:** A relatively under-explored technique in the EDM literature specifically (most XAI attention goes to SHAP/LIME, not calibrated uncertainty), giving genuine methodological novelty at moderate implementation cost.
- **How to implement:** Standard conformal-prediction wrappers exist for scikit-learn-style classifiers; the work is in interpretation and presentation.
- **Dataset required:** OULAD (to show interval width shrinking as more checkpoints accumulate — a compelling, visualizable result).
- **Experiment required:** Interval-width-over-time plot; empirical coverage check against the theoretical guarantee.
- **Baseline:** Point-probability-only output.
- **Expected measurable improvement:** A demonstrable, valid coverage guarantee plus a visually compelling "our confidence grows as the semester progresses" narrative.
- **Difficulty:** Medium.
- **Risk:** Conceptually unfamiliar to most undergraduate curricula — budget time for the team to actually understand it before presenting it, not just call a library function.

### 10. Knowledge-tracing-inspired coarse topic mapping

- Full treatment in `09`, Section 4. Level 3, high difficulty (real curation burden), scope strictly to one pilot course if attempted at all.

### 11. Survival-analysis framing of dropout

- **Existing approach:** Dropout treated as a static classification label.
- **Problem:** Ignores *when* a student is likely to drop out, and mishandles students still enrolled at data-collection time (right-censored, not "negative") — the exact "Enrolled" class ambiguity flagged in `03`.
- **Our proposed improvement:** A discrete-time survival model (e.g., a sequence of checkpoint-wise binary hazard models) treating "Enrolled" as censored rather than as its own class.
- **Why it matters:** More statistically correct treatment of exactly the ambiguity the dataset already contains; a genuinely under-used framing in this specific literature.
- **How to implement:** Discrete-time survival analysis is implementable via a sequence of logistic-regression-style hazard models per checkpoint — doesn't require specialized survival-analysis libraries if scoped this way.
- **Dataset required:** UCI dropout dataset.
- **Experiment required:** Compare against the naive 3-class classification baseline, specifically on how each handles the "Enrolled" cases.
- **Baseline:** Standard 3-class classifier treating Enrolled as its own class.
- **Expected measurable improvement:** A more defensible handling of censored cases; concordance index (survival analysis's analogue to AUC) reported alongside standard classification metrics.
- **Difficulty:** High relative to the team's likely prior exposure.
- **Risk:** Real risk of the team spending disproportionate time on unfamiliar statistical machinery — only take this on if one team member has a strong stats background and bandwidth (see `20`).

### 12. Calibrated stacking/ensemble

- Level 1–2, low difficulty, low independent research value (Grinsztajn et al.'s finding suggests gains over a single well-tuned gradient-boosted model are often marginal at this data scale) — include only if time remains after the core list above, framed honestly as an engineering addition rather than a novelty claim.

## Why this combination, not a single "big" novelty claim

The brief warns against "artificial novelty." The strongest, most honest answer to "what's new here" is not one dramatic technique but a **coherent bundle of methodologically correct choices that the surveyed literature shows are individually common to skip** — leakage-safe temporal formulation, calibration, subgroup fairness reporting, and actionable (counterfactual, grounded) explanation. None of these is exotic; the contribution is doing all of them together, correctly, on a problem where most published work does at most one or two. That is a genuinely defensible, "substantially better than basic Random Forest + SHAP + web" claim without overreaching into unsupported futurism.

---
*Next: `12_DATA_LEAKAGE_AND_EVALUATION.md` for the technical detail behind novelty candidate #1 and #6.*

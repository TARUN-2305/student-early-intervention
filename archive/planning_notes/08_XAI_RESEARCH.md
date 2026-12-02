# 08 — Explainable AI Research

## 1. Why this section matters more than it might seem

The mentor's brief singles out XAI as important on its own terms — "the system should not simply provide a prediction; it should also explain the prediction" — and the literature agrees this isn't optional polish. Rosé, McLaughlin, Liu & Koedinger's 2019 position paper title says it directly: *"Explanatory learner models: Why machine learning (alone) is not the answer."* Romero & Ventura's field survey (`04`) lists "interpretable and explanatory learner models" as an active, named topic of interest, and "interpretability" is explicitly one of the six open Baker Learning Analytics Prize challenges. This is a place where doing the standard thing well (rather than reaching for something exotic) is itself aligned with what the field considers a real, unsolved problem.

## 2. Method-by-method overview

**SHAP (SHapley Additive exPlanations)** — Lundberg & Lee, 2017, NeurIPS ("A Unified Approach to Interpreting Model Predictions"). Assigns each feature a signed contribution to a specific prediction, grounded in Shapley values from cooperative game theory, with a proven-unique solution satisfying a specific set of desirable properties (local accuracy, consistency). For tree ensembles specifically, **TreeSHAP** (Lundberg et al., 2020, *Nature Machine Intelligence*, "From Local Explanations to Global Understanding with Explainable AI for Trees") computes exact SHAP values efficiently rather than approximating them — a meaningful practical advantage given your model ladder in `06` is tree-heavy.
- *Use for:* both local (per-student) and global (aggregate, "what drives risk generally") explanation.
- *Cost:* Fast and exact for tree models (`TreeExplainer`); slower (`KernelExplainer`) for SVM or neural models — another point in favor of the tree-heavy model ladder.

**LIME (Local Interpretable Model-agnostic Explanations)** — Ribeiro, Singh & Guestrin, 2016, KDD ("Why Should I Trust You?"). Explains an individual prediction by fitting a simple, interpretable local surrogate model in the neighborhood of that one prediction.
- *Use for:* a fast, model-agnostic sanity check, or as a second opinion alongside SHAP for local explanations (Lundberg & Lee's own paper positions SHAP as unifying LIME and five other methods within one theoretical framework, so treat LIME as a lighter, complementary tool rather than a competing primary method).
- *Trade-off vs. SHAP:* faster per-explanation, but its local-neighborhood sampling can produce less stable explanations run-to-run — a real, documented limitation, not a subjective preference.

**Permutation importance / Partial Dependence Plots (PDP) / Individual Conditional Expectation (ICE)** — standard, well-established scikit-learn-native techniques.
- *Permutation importance:* model-agnostic global importance, computed by measuring performance drop when a feature is shuffled — a good cheap cross-check against SHAP's global summary, since agreement between the two builds confidence and disagreement is itself worth investigating.
- *PDP/ICE:* show how the predicted risk changes as one feature (e.g., attendance percentage) varies, holding others fixed (PDP: averaged across students; ICE: one line per student, revealing whether the relationship is consistent or varies by subgroup — directly useful for the fairness check in `13`).

**Counterfactual explanations** — Wachter, Mittelstadt & Russell, 2017/2018, *Harvard Journal of Law & Technology* ("Counterfactual Explanations Without Opening the Black Box: Automated Decisions and the GDPR"). Rather than attributing importance to features, a counterfactual explanation states the smallest realistic change to the input that would flip the prediction to a better outcome — "if attendance had been 75% instead of 58%, the model would classify this student as moderate risk instead of high risk."

## 3. Global vs. local vs. counterfactual — three different questions, three different audiences

| Explanation type | Question answered | Best audience |
|---|---|---|
| **Global** (SHAP summary plot, permutation importance) | "What factors generally drive risk across the whole cohort/course?" | HOD, department-level review, your technical report |
| **Local** (per-student SHAP/LIME) | "Why was *this* student classified as at risk?" | Faculty mentor, in a one-on-one advising context |
| **Counterfactual** | "What would need to change for this student's predicted risk to decrease?" | The student directly — this is the one that's actually actionable in first person, and the one most existing systems (`05`) skip entirely |

## 4. Is a counterfactual layer worth the extra implementation effort over "just SHAP"?

Yes, and the reasoning is worth stating precisely rather than asserted: a SHAP bar chart tells a student *that* low attendance contributed −0.14 to their risk score — it does not tell them *how much* attendance would need to improve to matter, nor whether that's even the most efficient lever compared to, say, IA2 preparation. A counterfactual answers exactly that question, in the same units the student already thinks in ("attend 6 more classes" rather than "SHAP value −0.14"). This is also the one explanation type explicitly grounded in a legal-and-ethical framing (Wachter et al. connect it to a GDPR "right to explanation" that supports action, not just understanding) — a citable, principled reason to include it beyond "it's a nice feature," and a natural bridge into the recommendation module in `09` (a counterfactual is, almost directly, a recommendation).

**Practical implementation note (kept general, not a script):** a simple, defensible counterfactual approach for a tree-ensemble model does not require a dedicated counterfactual-generation library — a constrained local search over a small set of "actionable" features (attendance, assignment completion — explicitly excluding immutable features like demographics) that re-scores through your calibrated model until the predicted tier changes is sufficient for the scope of this project, and is easier to justify to evaluators than an opaque third-party library's internals.

## 5. Proposed practical XAI design for this project

1. **Global layer:** SHAP summary plot per model, cross-checked against permutation importance, reported once per experiment stage in `14`.
2. **Local layer (faculty view):** top-3 SHAP contributing factors per flagged student, shown in the mentor dashboard (`17`) with plain-language labels, not raw feature names (e.g., "Attendance below your usual pattern" rather than `attendance_pct_delta`).
3. **Counterfactual layer (student view):** one or two concrete "if X changed by Y, your risk tier would likely improve" statements, restricted to actionable (mutable, in-student-control) features only — never demographic or fixed features, which would be both useless and ethically inappropriate to present as something a student should "fix."
4. **Consistency check:** before shipping any explanation to a real user, verify SHAP and permutation importance broadly agree at the global level, and that counterfactual suggestions never recommend changing an immutable feature — a basic but essential sanity test.

## 6. What to avoid

- Don't present a raw SHAP value or a feature name like `Curricular_units_2nd_sem_approved` to a student — translate to plain language before it reaches the UI (`17`).
- Don't treat LIME and SHAP as redundant work — pick SHAP as primary (stronger theoretical grounding, faster on tree models) and mention LIME only if there's a specific reason to cross-check, rather than implementing both exhaustively "because the brief listed both."
- Don't generate counterfactuals over immutable or sensitive attributes (sex, nationality, family structure) — beyond being useless advice, this risks exactly the kind of harmful framing addressed in `13`.

---
*Next: `09_RECOMMENDATION_SYSTEMS.md` — turning an explanation into an actual next step.*

# 20 — Team Work Division

## 1. Reconciling with the mentor's suggested split

The mentor suggested 4 members (Data/EDA; ML models/evaluation; XAI/interpretation; Recommendation/dashboard) plus shared integration work. That split is sound and this file keeps it, but sharpens each role's *research* contribution (not just its engineering task) so each member can speak to a specific piece of this knowledge base in the final presentation — genuinely independent workstreams, not just independent file folders in the same repo.

## 2. Workstream A — Data & EDA (maps to Member 1)

- **Responsibilities:** Acquire and clean Tier-A datasets (`02`, `03`); build the checkpoint-aware, leakage-safe feature pipeline (`12`); lead EDA, including the imbalance and missingness analysis the brief requires; lead the institutional-data conversation logistics if pursued.
- **Deliverables:** Cleaned, documented datasets with a clear "what's known at which checkpoint" schema; EDA notebook/report; the leakage-demonstration exhibit from `12` (with/without G1-G2 comparison).
- **Skills required:** pandas/data-wrangling, statistics for EDA, enough domain judgment to spot leakage traps.
- **Dependencies:** None to start (Phase 1 can begin immediately per `19`).
- **Potential research contribution:** Owns and can present the leakage analysis (`12`) and the dataset-comparison/data-strategy discussion (`03`) — a genuinely citable methodological contribution, not just "I cleaned the CSV."

## 3. Workstream B — ML Models & Experiments (maps to Member 2)

- **Responsibilities:** Implement and tune the model ladder (`06`); run the staged experiment sequence and ablations (`14`, `15`); implement calibration (`11` candidate #2) and the cost-sensitive threshold selection (`11` candidate #6); own the metrics reporting bundle (`07`).
- **Deliverables:** Trained, calibrated models per checkpoint; the model-comparison table; calibration reliability diagrams; ablation results.
- **Skills required:** scikit-learn/XGBoost/LightGBM, hyperparameter tuning, evaluation-metric literacy (PR-AUC, Brier score — not just accuracy).
- **Dependencies:** Workstream A's cleaned, checkpoint-labeled data.
- **Potential research contribution:** Owns the calibration + temporal-vs-static ablation results (`11` candidates #1–2) — the most quantitatively "novel" results in the whole project.

## 4. Workstream C — XAI & Fairness (maps to Member 3)

- **Responsibilities:** SHAP (global + local) integration (`08`); counterfactual-generation implementation (`11` candidate #3); subgroup fairness audit (`13`, `11` candidate #5); own the plain-language translation layer for explanations shown in the UI.
- **Deliverables:** SHAP visualizations; a working counterfactual generator with a documented actionable-feature constraint; a subgroup performance/calibration table; a short write-up connecting results to Baker & Hawn's (2021) findings.
- **Skills required:** SHAP/interpretability tooling, enough statistics to interpret subgroup results responsibly (and not overclaim from small samples), careful, precise writing (explanations shown to real students need to be gotten right).
- **Dependencies:** Workstream B's trained, calibrated model.
- **Potential research contribution:** Owns the entire XAI section of the final report and is best positioned to lead the informal mentor/student usability check (`15`) — a genuinely distinctive piece of the project relative to most published baselines (`04`).

## 5. Workstream D — Recommendation & Application (maps to Member 4, absorbing "dashboard" from the mentor's split)

- **Responsibilities:** Curate the resource KB (`18`); build the content-based retrieval + rule-based fallback (`09`); if time allows, the RAG/LLM narration layer (`10`); build the web application backend + faculty/student dashboards (`16`, `17`).
- **Deliverables:** Curated KB (20–40 entries per pilot course); working recommendation pipeline; deployed/runnable web app with both dashboard views.
- **Skills required:** Web backend (whatever framework the team picks, `16`), basic frontend, enough judgment to curate educational resources responsibly (`18`).
- **Dependencies:** Workstream C's SHAP/counterfactual output as the recommendation trigger (but KB curation and app scaffolding can start immediately, in parallel, per `19` Section 2).
- **Potential research contribution:** Owns the "beyond the rule-based anti-pattern" comparison (`11` candidate #4, `15`) — the side-by-side rule-based-vs-RAG example set is genuinely presentable evidence, not just a working feature.

## 6. Workstream E — Integration, Testing, Documentation, Presentation (all members, shared)

- **Responsibilities:** Wiring the four workstreams into one working system (`16`); the technical report (drawing on files `04`, `12`–`15`); the GitHub repository structure; the final presentation and live demo (`19` Phase 9).
- **Deliverables:** A working, demoable end-to-end system; a well-organized GitHub repo; the technical report; the presentation deck.
- **Note:** This is genuinely a shared responsibility, not a fifth person's job — every member should be able to explain the *whole* pipeline end-to-end for the final demo/viva, not just their own piece, since that's precisely what distinguishes a coherent team project from four independent mini-projects stapled together.

## 7. Cross-cutting note on the Boston CoE / industry framing (`24`)

Whoever on the team is most interested in the product/business angle should take informal ownership of drafting the MVP/differentiation/deployment-blocker discussion in `24` — it doesn't map cleanly onto any single ML workstream above, and is exactly the kind of section a CoE evaluator will specifically look for.

---
*Next: `21_PROJECT_PROPOSAL_MATERIAL.md` — turning all of the above into the actual 1–2 page proposal the mentor asked for.*

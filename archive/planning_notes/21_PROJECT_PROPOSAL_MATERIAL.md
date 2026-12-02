# 21 — Project Proposal Material

Raw material for the mentor-required 1–2 page proposal — **not the proposal itself**. Pick, trim, and assemble from here; don't just paste this whole file.

## 1. Three strongest title options

1. **"Explainable, Temporal Early-Warning Analytics for Student Academic Risk with Grounded Recommendations"** — precise, signals the three real contributions (temporal, explainable, grounded), slightly long for a slide title.
2. **"Beyond Prediction: A Calibrated, Explainable Early-Warning System for Academic Risk and Intervention"** — leads with the "beyond prediction" framing that directly answers the mentor's own emphasis on explainability, punchier.
3. **"From Risk Score to Recommendation: An Explainable, Checkpoint-Based Academic Early-Warning Platform"** — emphasizes the full pipeline (prediction → explanation → recommendation) in one phrase, good for the "product" framing (`24`).

*Recommendation: Option 2 for a slide/report title, Option 1 as the fuller formal title for the written proposal.*

## 2. Problem statement — two lengths

**Short (for a title slide/abstract):** Most student-performance-prediction systems flag risk only after it's too late to act on, explain little beyond a feature-importance chart, and recommend generically. This project builds a checkpoint-based early-warning system that predicts *early enough to matter*, explains *specifically enough to act on*, and recommends *concretely enough to follow*, on Indian-context-aware, privacy-conscious terms.

**Full (for the proposal body):** Academic institutions routinely observe declining student performance only after grades are finalized, at which point intervention options are limited. Existing predictive approaches in the literature typically train on end-of-term data (creating leakage that inflates apparent accuracy while providing no real lead time), report only aggregate accuracy without calibration or subgroup fairness, and pair prediction with either no explanation or a static, generic recommendation. This project addresses all three gaps: a temporally-honest, checkpoint-based prediction formulation; calibrated, explainable (SHAP + counterfactual) risk assessment; and a retrieval-grounded, non-generic recommendation module — evaluated on real public benchmark datasets with an explicit data-leakage and fairness audit, and designed from the outset to be extensible to anonymized RVCE data.

## 3. Objectives (numbered, proposal-ready)

1. Conduct a systematic review of student-performance-prediction datasets, models, and evaluation practice (complete — this knowledge base).
2. Build a leakage-safe, checkpoint-based early-warning prediction pipeline on public benchmark data (OULAD; UCI dropout dataset).
3. Compare a model ladder (Logistic Regression → Random Forest/XGBoost/LightGBM) with explicit calibration and cost-sensitive threshold selection.
4. Implement an explainability layer combining global/local SHAP with counterfactual explanations restricted to actionable features.
5. Build a retrieval-grounded (RAG-capable) recommendation module mapping identified weak areas to curated learning resources.
6. Audit subgroup fairness and document DPDPA-aware privacy considerations throughout.
7. Deploy the full pipeline behind a faculty- and student-facing web dashboard.
8. Evaluate the system via a staged experiment/ablation plan and, where feasible, informal usability feedback from a real mentor and student.

## 4. Proposed methodology (condensed)

Data acquisition and leakage-safe preprocessing on public datasets (`02`, `03`, `12`) → staged model development with the recommended ladder and calibration (`06`, `14`) → XAI layer with counterfactual explanations (`08`) → RAG-grounded recommendation module (`09`, `18`) → web application integration (`16`, `17`) → structured experiments and ablations with fairness reporting (`14`, `15`, `13`) → documentation and demonstration.

## 5. Dataset strategy (one paragraph)

Hybrid, sequenced: begin immediately on public Tier-A datasets (OULAD for genuine temporal modeling; UCI dropout dataset for a two-checkpoint structure closest to an institutional risk system) — no approval delay, fully reproducible, comparable to published baselines. In parallel, pursue a small, anonymized RVCE data extract (schema in `03`) as a non-blocking stretch extension, contingent on mentor/institutional approval and explicit DPDPA-aware handling (`13`), including a specific check for whether any pilot-cohort students are under 18.

## 6. Technology stack (one line)

Python, pandas/NumPy/scikit-learn, XGBoost/LightGBM, SHAP; a lightweight web backend (FastAPI or equivalent) with SQLite; optional RAG/LLM layer over a curated resource knowledge base.

## 7. Expected outcomes (bullet list)

- A working, deployed web application with faculty and student dashboards.
- A leakage-safe, checkpoint-based prediction pipeline with documented calibration.
- An explainability layer combining SHAP and counterfactual explanations.
- A retrieval-grounded recommendation module, evaluated against a rule-based baseline.
- A documented subgroup fairness audit.
- A technical report suitable as the basis for a CoE-level or regional-conference submission.

## 8. Potential novelty (one paragraph, pulling from `11`)

Rather than a single dramatic technique, the novelty is a coherent bundle of methodologically rigorous choices the surveyed literature shows are individually and commonly skipped: a genuinely temporal (not end-of-term) prediction formulation with an explicit leakage audit; calibrated rather than raw probabilities; counterfactual explanations layered on SHAP; a retrieval-grounded (not rule-based, not ungrounded-LLM) recommendation module; and an explicit subgroup fairness audit. Full ranked candidate list and reasoning in `11_RESEARCH_GAPS_AND_NOVELTY.md`.

## 9. Team division (condensed table)

| Member | Focus | Full detail |
|---|---|---|
| 1 | Data, EDA, leakage-safe preprocessing | `20`, Workstream A |
| 2 | ML models, calibration, experiments | `20`, Workstream B |
| 3 | XAI, counterfactuals, fairness audit | `20`, Workstream C |
| 4 | Recommendation module, web application | `20`, Workstream D |
| All | Integration, documentation, presentation | `20`, Workstream E |

## 10. Tentative timeline (condensed)

Weeks 1–2: proposal approval, environment setup. Weeks 3–4: baseline system. Weeks 5–7: advanced models + leakage-safe design. Weeks 6–9: XAI, recommendation, and experiments in parallel. Weeks 8–10: application integration. Weeks 10–11: documentation. Final week: rehearsal and buffer. Full detail with dependencies in `19`.

## 11. Risks (condensed, for a proposal risk line)

Institutional data may not arrive in time (mitigated: public-data-only path is complete on its own); OULAD's multi-table preprocessing is non-trivial (mitigated: budgeted explicitly in the timeline); optional stretch components (conformal prediction, survival analysis, LLM/RAG layer) are explicitly sequenced last and non-blocking. Full register in `19`.

---
*Next: `22_MENTOR_QUESTIONS.md` — what to ask before finalizing and sending this.*

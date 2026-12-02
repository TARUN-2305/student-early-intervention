# 19 — Implementation Roadmap

## 1. Phased plan with explicit dependencies

| Phase | Content | Depends on | Can start in parallel with |
|---|---|---|---|
| **0 — Research** | This knowledge base + mentor sign-off on the proposal (`21`, `22`) | Nothing | — |
| **1 — Dataset** | Acquire and clean Tier-A public datasets (`02`, `03`); begin the institutional-data conversation with the mentor (result may not arrive until much later, or not at all — plan as non-blocking) | Phase 0 | Phase 2 setup (environment, repo scaffolding) |
| **2 — Baseline** | Architecture A (`16`): LR + Random Forest on one dataset, global SHAP, static rule recommendation, minimal notebook output | Phase 1 (at least one clean dataset) | — |
| **3 — Advanced models** | Full model ladder (`06`): XGBoost/LightGBM/SVM, checkpoint-based leakage-safe feature construction (`12`), imbalance handling, hyperparameter tuning | Phase 2 (baseline working, team understands the data) | Phase 4 design work (XAI method selection doesn't need the final model to start planning) |
| **4 — XAI** | SHAP (global + local), counterfactual generation, faithfulness checks (`08`) | Phase 3 (need a trained, reasonably final model to explain) | Phase 5 KB curation |
| **5 — Recommendation** | Curated resource KB (`18`) + tag-matching retrieval + rule-based fallback (`09`) | Phase 4 (recommendation triggers off SHAP-identified factors) for the *full* pipeline, but KB curation itself can start as early as Phase 1 | Phase 6 backend scaffolding |
| **6 — Application** | Web app (`16`, `17`): backend API wrapping the trained model + XAI + recommendation pipeline, faculty + student dashboards | Phases 3–5 producing stable output the app can call | Phase 7 experiment write-ups for already-completed stages |
| **7 — Experiments** | The staged experiment sequence + ablations (`14`, `15`); calibration, subgroup fairness reporting | Phase 3 (models exist to experiment on) — can run throughout Phases 3–6 rather than as a strict "after" step | Everything except Phase 9 |
| **8 — Documentation** | Technical report, literature review write-up, architecture diagrams | Ongoing from Phase 0, finalized after Phase 7 | Phase 9 prep |
| **9 — Final demo** | Rehearsed walkthrough: prediction → explanation → recommendation → dashboard, on a held-out example | Phases 6–8 complete | — |

## 2. A realistic sequencing note (don't treat this as strictly linear)

Phases 4, 5, and 7 in particular should run **concurrently**, not sequentially, once Phase 3 produces a stable model — this is exactly why `20_TEAM_WORK_DIVISION.md` splits the team into parallel workstreams rather than a single pipeline everyone waits on. The single biggest schedule risk is treating this as one linear chain where the app (Phase 6) can't start until XAI and recommendation (Phases 4–5) are "done" — instead, the app should be scaffolded early against a mock/stub prediction+explanation+recommendation interface, so integration is incremental rather than a last-week scramble.

## 3. Suggested internship-timeline mapping (adjust to your actual internship length)

- **Weeks 1–2:** Phase 0 (this knowledge base, already done) → proposal sent and approved (`21`, `22`) → Phase 1 starts.
- **Weeks 3–4:** Phase 1 complete, Phase 2 (baseline) complete — this is your first "something works end-to-end" milestone, worth demoing to the mentor even informally.
- **Weeks 5–7:** Phase 3 (advanced models + leakage-safe checkpoint design) — the technically hardest phase; don't compress this to save time elsewhere.
- **Weeks 6–9 (overlapping):** Phases 4, 5, 7 run in parallel across the team's workstreams.
- **Weeks 8–10:** Phase 6 (app) integrates the outputs of 4/5; Phase 7 experiments continue filling in ablation results.
- **Weeks 10–11:** Phase 8 (documentation) intensifies; Phase 9 rehearsal.
- **Final week:** Buffer — reserve genuine slack here rather than scheduling right up to the deadline; integration work reliably takes longer than each individual piece suggests.

## 4. Risk register (what's most likely to slip, and the mitigation)

| Risk | Mitigation |
|---|---|
| Institutional data never arrives | Already designed as non-blocking (`03`) — public-data-only is a complete, defensible project on its own |
| OULAD's multi-table ETL takes longer than expected | Budget real time for it in Phase 1; the `ouladFormat` R package (Howard, 2024/2025, `03`) documents this is a known, non-trivial preprocessing burden even for experienced researchers, not a sign the team is doing something wrong |
| Counterfactual/conformal-prediction implementation is unfamiliar territory | Scope these as the first things cut if time runs short (`11` marks them as stretch, not core) — the core bundle (temporal formulation, calibration, SHAP, RAG recommendation, subgroup reporting) stands on its own without them |
| LLM/RAG layer (Architecture D) eats time meant for the core system | Sequenced last, explicitly optional, non-blocking (`10`, `16`) |
| Web app integration becomes a last-week crunch | Scaffold the app early against stub outputs (Section 2 above), not after every model/XAI/recommendation piece is "finished" |

---
*Next: `20_TEAM_WORK_DIVISION.md` for how to actually staff the phases above.*

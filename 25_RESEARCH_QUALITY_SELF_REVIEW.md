# 25 — Research Quality Self-Review

Answered against the mentor's own checklist, honestly — including where coverage is partial.

## Checklist

- [x] **Did we investigate actual datasets?** Yes — four Tier-A datasets fully profiled (`03`) plus nine Tier-B/C datasets catalogued (`02`), each checked against a primary source (official dataset page, UCI, or a data-descriptor paper).
- [x] **Did we provide accessible dataset sources?** Yes — every Tier-A/B dataset has a working URL and license noted (`02`, `03`, `23`).
- [x] **Did we investigate recent literature?** Partially, and this needs an honest caveat: we verified ~25 real papers/sources spanning 2008–2025 across all 12 requested sub-areas (`04`), including several from 2024–2025. This is a strong, genuine research pass — but it is one research session's worth of search-engine-and-abstract-level investigation, not full-text access to IEEE Xplore/ACM DL/Springer (which RVCE's library likely provides and the team should use to go deeper), and not a systematic review with defined inclusion/exclusion criteria. Treat `04` as a well-sourced starting map, not a finished literature review.
- [x] **Did we compare existing approaches?** Yes — five deployed/commercial systems compared on a consistent set of dimensions (`05`).
- [x] **Did we identify genuine limitations?** Yes, consistently — every dataset profile, every model, and every novelty candidate includes a stated limitation or risk, not just advantages.
- [x] **Did we investigate data leakage?** Yes, in depth — including a leakage pattern documented in the primary dataset's own official documentation, cited directly (`12`).
- [x] **Did we investigate temporal prediction?** Yes — including finding a directly relevant, very recent (Dec. 2025) paper doing almost exactly this experiment on OULAD, with a counter-intuitive finding we've deliberately flagged rather than ignored (`04` row 17, `11` candidate #1).
- [x] **Did we investigate XAI beyond SHAP?** Yes — LIME, TreeSHAP, permutation importance, PDP/ICE, and counterfactual explanations, each with a stated role and trade-off (`08`).
- [x] **Did we investigate meaningful recommendation approaches?** Yes — the full landscape (rule-based through knowledge-tracing through LLM-assisted) assessed for actual feasibility against our specific datasets, not just listed (`09`).
- [x] **Did we evaluate whether LLMs are actually useful?** Yes, critically — a table-by-table verdict per use case, with an explicit "avoid" call on the riskiest use cases (LLM-as-predictor, open-ended chatbot) rather than a blanket "yes, add GenAI" (`10`).
- [x] **Did we investigate fairness/privacy?** Yes, and this is one of the strongest sections precisely because we went beyond the generic FERPA framing to the actually-applicable Indian law (DPDPA 2023 + 2025 Rules), including the specific, easy-to-miss children's-data provision that materially applies to first-year undergraduates (`13`).
- [x] **Did we design meaningful experiments?** Yes — an 8-stage sequence with a stated primary-metric bundle at every stage, not just a final accuracy number (`14`).
- [x] **Did we propose ablation studies?** Yes — nine ablations, each tied to a specific novelty candidate and prioritized by time/value (`15`).
- [x] **Did we distinguish baseline from research contribution?** Yes — explicit throughout, most concentrated in `06` (model ladder) and `11` (ranked novelty candidates vs. the mentor's original baseline).
- [x] **Did we avoid fake novelty?** Yes — `11`'s closing section explicitly argues for a *bundle of correctly-done-but-commonly-skipped* practices rather than one dramatic invented technique, and states why that framing is more defensible.
- [x] **Did we avoid unnecessary complexity?** Yes — `06` and `16` each include explicit "avoid" recommendations (FT-Transformer, graph neural networks, microservices, large vector databases) with reasoning, not just a list of what to build.
- [x] **Did we identify realistic undergraduate implementation paths?** Yes — the MUST/SHOULD/NICE/AVOID triage is embedded throughout (most explicitly in `06`, `11`, `19`), and the roadmap includes an honest risk register.
- [x] **Did we provide enough information to write the mentor proposal?** Yes — `21` is built specifically as ready-to-assemble raw material, not just background reading.
- [x] **Did we create separate Markdown files rather than one giant document?** Yes — 26 files, each independently readable, cross-referenced rather than duplicated.

## Honest limitations of this research pass (stated plainly, not buried)

1. **Search-and-abstract depth, not full-text systematic review.** Several papers in `04`/`23` were verified via abstract pages, dataset repository pages, or secondary citing sources rather than full-text access. Where we could not verify a source's full bibliographic details, we flagged it explicitly (`04` row 14, `23` Section 6) instead of guessing — but this means some entries would benefit from the team's own follow-up via RVCE's library database access.
2. **India-specific empirical literature is thin because it genuinely is thin.** We searched specifically and repeatedly for Indian, RVCE-comparable public datasets and recent Indian empirical papers; what exists is mostly small, private, single-institution studies (`02`, `04`). This is a real, reported finding about the field, not a gap in our search effort — but it does mean the India-context comparisons in this knowledge base rest on fewer, smaller studies than the global literature does.
3. **The LSTM-FNN+SHAP+LIME result (`04` row 14) is explicitly unverified** and should not be cited until a team member locates the full paper.
4. **Legal content (DPDPA, Section 3(k)) is research support, not legal advice.** `13` and `24`'s legal discussion is accurate to the best of our verification as of August 2026, but should not be treated as a substitute for actual institutional legal/compliance guidance if the project reaches real deployment.
5. **No access to paywalled full-text papers** (e.g., some IEEE Xplore/ACM DL/Elsevier content sits behind RVCE's institutional access, which we don't have) — the team should treat this knowledge base as the base layer to build on with their own library access, particularly before finalizing the literature review section of the technical report.

## Net assessment

This knowledge base is built on genuine, verified web research (not fabricated papers, datasets, or statistics), is organized as the team requested, and is deep enough to write a strong, specific 1–2 page proposal and begin Phase 1 implementation immediately. It is not, and does not claim to be, a publication-ready systematic literature review — that level of depth is realistically a multi-week effort with full-text database access, which the team should continue building on top of this foundation as the project progresses, especially once a specific novelty direction from `11` is locked in with the mentor.

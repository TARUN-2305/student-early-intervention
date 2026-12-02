# 15 — Ablation Studies

Ablations answer a narrower, cleaner question than the staged experiments in `14`: *"holding everything else fixed, what does this one specific thing contribute?"* Each ablation below is designed to isolate one variable, paired with the specific claim it's meant to support or challenge.

## 1. Ablation table

| Ablation | What's removed/varied | What it demonstrates | Connects to |
|---|---|---|---|
| **Remove prior-performance features** | Previous semester GPA / prior qualification grade | Whether the model works at all before any academic history exists (relevant for a true Week-0/enrollment-time prediction) | Stage 1 vs. 2 in `14` |
| **Remove behavioral/engagement features** | VLE activity (OULAD) or behavioral features (xAPI) | Directly reproduces and tests Amrieh et al.'s (2016) reported ~29% accuracy contribution from behavioral features (`04`) on your own pipeline — a clean, citable, falsifiable comparison | Stage 3 in `14` |
| **Remove temporal/trend features, keep only static snapshot** | Rolling averages, week-over-week deltas | The direct test of novelty candidate #1 (`11`) — and the one to check against the counter-finding in `04` row 17, where static features reportedly dominated temporal ones on OULAD at early checkpoints | Stage 4 in `14` |
| **Static vs. temporal prediction (head-to-head)** | Compare a single end-of-course-features model against the checkpoint-based series of models | Quantifies exactly how much "earliness" costs in accuracy/PR-AUC — the leakage-vs-timeliness trade-off named in `12` | Novelty candidate #1 |
| **Single model vs. calibrated stacking/ensemble** | Best single gradient-boosted model vs. a stacked/voting ensemble of Stage-5 models | Tests whether ensembling earns its added complexity on data this size — informed by Grinsztajn et al.'s general finding that gains from added model complexity are often marginal on medium-sized tabular data (`06`) | Novelty candidate #12 |
| **Calibrated vs. uncalibrated model** | Platt/isotonic calibration on vs. off | Reliability-diagram and Brier-score comparison — the direct evidence for novelty candidate #2 | Stage 6 in `14` |
| **Rule-based vs. ML/RAG-based recommendation** | Static if/else lookup vs. the full retrieval-grounded pipeline (`09`) | The concrete, side-by-side evidence that the recommendation module improves on the exact anti-pattern the mentor named — show real example outputs from both, not just a metric | Novelty candidate #4 |
| **With vs. without subgroup-aware reporting** | Aggregate-only metrics vs. subgroup-broken-out metrics | Not a model change — a reporting ablation, demonstrating what an aggregate-only evaluation (the field-wide default per Baker & Hawn, `13`) would have hidden | Novelty candidate #5 |
| **SHAP-only vs. SHAP + counterfactual explanation** | Local explanation with vs. without the counterfactual layer | Qualitative usability comparison (informal mentor/student read-through), not a numeric ablation — document a few side-by-side examples | Novelty candidate #3 |

## 2. Which ablations are worth the compute/time budget

Given the team's internship timeline (`19`), not every ablation above needs to be run on every dataset. Prioritize:

**Must run** (core to the recommended novelty bundle in `11`): behavioral-feature ablation, temporal-feature ablation, static-vs-temporal head-to-head, calibrated-vs-uncalibrated, rule-based-vs-RAG-recommendation. These directly evidence the five "core" novelty candidates.

**Should run if time allows:** single-model-vs-ensemble, subgroup-reporting ablation (this one is cheap — it's a reporting change on models you've already trained, not a new training run).

**Nice to have:** SHAP-vs-counterfactual qualitative comparison (valuable for the report's narrative, low compute cost, but depends on getting even a small amount of real mentor/student feedback, which needs to be scheduled early — see `19`).

## 3. How to present ablation results so they read as research, not just a spreadsheet

For each ablation, report: (a) the specific metric that moved and by how much, (b) a one-sentence interpretation connecting it back to the relevant novelty candidate or literature finding, and (c) — where relevant — an honest note if the result *didn't* confirm what you expected (the temporal-features ablation is the most likely candidate for this, given the field's own recent, conflicting finding on OULAD). A result that complicates the simple story is more credible to an evaluator than a suspiciously clean set of results that all confirm the hypothesis — say so plainly if that's what you find.

---
*Next: `16_SYSTEM_ARCHITECTURE.md` — turning the modeling plan into an actual buildable system.*

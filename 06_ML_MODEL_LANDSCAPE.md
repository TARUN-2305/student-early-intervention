# 06 — ML Model Landscape

## 1. Guiding finding, stated up front

Grinsztajn, Oyallon & Varoquaux (2022, NeurIPS Datasets & Benchmarks — see `04`) benchmarked tree-based models against modern tabular deep learning across 45 datasets and found that **tree-based models remain state-of-the-art on medium-sized tabular data (~10K samples), even ignoring their speed advantage.** Every dataset in `02`/`03` — 480 to ~32,600 rows — sits at or below that regime. This doesn't rule deep learning out, but it means the burden of proof is on deep learning to justify itself with a *specific* structural reason (e.g., genuine sequential clickstream data), not the default choice. This single finding is why the model ladder below leans classical, with deep learning positioned as an optional, narrowly-scoped experiment rather than the headline model.

## 2. Model-by-model assessment

### Baseline tier

**Logistic Regression**
- *Why it could work:* Linear, well-calibrated by default (with regularization), trivially interpretable via coefficients.
- *Data needs:* Numeric/encoded categorical features; benefits from scaling.
- *Advantages:* Fast, a strong sanity-check baseline, coefficients double as a crude global explanation, produces well-behaved probabilities (a real advantage for the calibration work in `08`/`12`).
- *Disadvantages:* Misses non-linear interactions (e.g., "low attendance *and* low IA1" being worse than either alone) unless engineered manually.
- *Interpretability:* High (native).
- *Compute:* Trivial.
- *Verdict:* **Must have** — always report as the floor baseline.

**Decision Tree**
- *Why it could work:* Captures non-linear thresholds and interactions natively; fully transparent as a single tree.
- *Disadvantages:* High variance — small data changes can produce a very different tree; single trees underperform ensembles almost always.
- *Interpretability:* High (native, if kept shallow).
- *Verdict:* **Must have** as a baseline and as a teaching/EDA tool (e.g., visualize one shallow tree for the report even if the deployed model is an ensemble), not as the final model.

### Strong classical tier

**Random Forest**
- *Why it could work:* Bagged trees reduce the single-tree variance problem, handle non-linearity and mixed feature types well, robust to outliers and irrelevant features.
- *Advantages:* Strong default performance with minimal tuning, native feature-importance, works with SHAP's fast `TreeExplainer` (`08`).
- *Disadvantages:* Individually-uninterpretable at the ensemble level (needs SHAP/permutation importance layered on top); can be memory-heavy at high tree counts.
- *Compute:* Moderate; trivially parallelizable.
- *Verdict:* **Must have** — the mentor's suggested baseline is well-chosen here.

**XGBoost** (Chen & Guestrin, 2016, KDD)
- *Why it could work:* Gradient boosting typically edges out bagging (Random Forest) on structured/tabular prediction tasks in practice, with strong native handling of missing values and imbalance (via `scale_pos_weight`).
- *Advantages:* Consistently near the top of tabular ML leaderboards; mature, well-documented; TreeSHAP support is fast and exact.
- *Disadvantages:* More hyperparameters to tune than RF; slightly more prone to overfitting on small data without care.
- *Compute:* Moderate.
- *Verdict:* **Must have.**

**LightGBM** (Ke et al., 2017, NeurIPS)
- *Why it could work:* Histogram-based gradient boosting, typically faster than XGBoost at comparable accuracy, handles categorical features more natively.
- *Advantages:* Speed advantage matters if you end up doing a large hyperparameter search or many ablations (`15`) under a laptop/Colab time budget.
- *Disadvantages:* Can overfit more easily on small datasets (leaf-wise growth) without careful `min_data_in_leaf`/`num_leaves` tuning — a real risk on the 480-row xAPI or even the 4,424-row dropout dataset.
- *Verdict:* **Should have** — a strong second gradient-boosting option, useful for the "does the winning model choice even matter" comparison in your model-comparison table.

**CatBoost**
- *Why it could work:* Handles categorical features (of which the dropout/OULAD datasets have several: course, application mode, nationality-coded fields) without manual one-hot encoding, and its ordered-boosting scheme reduces a specific form of target leakage during training.
- *Disadvantages:* Less commonly taught/used than XGBoost/LightGBM, slightly steeper learning curve for a student team, marginal gains not guaranteed on your specific data.
- *Verdict:* **Nice to have** — include if time permits as a third boosting variant, skip without guilt if the team is time-constrained; the marginal research value over having XGBoost+LightGBM is low.

**SVM (with calibrated probability output, e.g., Platt scaling)**
- *Why it could work:* Effective on smaller, well-scaled feature sets (a good fit for the 395/649-row UCI Student Performance dataset specifically).
- *Disadvantages:* Poor native probability calibration (requires explicit Platt scaling — directly relevant to `12`); doesn't scale well to OULAD-sized data; less naturally interpretable, and SHAP support for kernel SVMs is the slower `KernelExplainer`, not `TreeExplainer`.
- *Verdict:* **Should have**, primarily on the smaller UCI datasets, both because the mentor explicitly asked for it and because it's a useful point of contrast on calibration behavior.

**Calibrated classifiers / stacking / voting ensembles**
- *Why it could work:* Combines the previous models' complementary error patterns; explicit calibration (isotonic regression or Platt scaling on top of any of the above) directly improves the "80% risk means 80% actually fail" property that raw classifier scores usually lack.
- *Verdict:* **Must have** for calibration specifically (this is cheap and high-value — a `CalibratedClassifierCV` wrapper, not a new model); stacking/voting itself is **nice to have**, since gains over a single well-tuned gradient-boosted model are often marginal on data this size and the interpretability cost (whose SHAP values do you even show for a stacked ensemble?) is real.

### Advanced tier (deep tabular / sequence models)

**TabNet** (Arik & Pfister, 2019/2021, AAAI)
- *Why it could work:* Uses sequential attention to select which features to reason from at each decision step, giving native (not post-hoc) interpretability alongside deep-learning-style representation learning; explicitly designed for tabular data rather than adapted from vision/NLP architectures.
- *Data needs:* Benefits from larger N (thousands+) — OULAD is the only dataset here with enough rows to be a fair test.
- *Disadvantages:* More engineering overhead (GPU-friendly training loop, more hyperparameters) for a benefit that Grinsztajn et al.'s benchmark suggests is not guaranteed on data this size.
- *Interpretability:* Moderate-to-good (native attention masks), but less battle-tested and less trusted by non-ML audiences (faculty, mentor) than SHAP-on-trees.
- *Verdict:* **Nice to have / optional experimental** — worth one clean comparison run on OULAD as a "did deep tabular learning actually help here" experiment (a legitimate, citable result either way — see `04` row 12), not worth making it your primary model.

**FT-Transformer** (Gorishniy et al., 2021, "Revisiting Deep Learning Models for Tabular Data," NeurIPS)
- *Why it could work:* A Transformer-style architecture adapted for tabular feature tokens; part of the same benchmark family Grinsztajn et al. later used to show trees still generally win.
- *Verdict:* **Avoid** as a primary model for this project — same reasoning as TabNet but with even less native interpretability and a larger implementation burden for the team's time budget; mention it in the report as "considered and deprioritized, with cited justification" rather than implementing it.

**LSTM/GRU (sequence models)**
- *Why it could work:* OULAD's daily clickstream is genuine sequential data — the one place in your dataset landscape where an RNN/GRU is using the data as it's structured, not forcing a sequence model onto snapshot data.
- *Disadvantages:* Needs careful aggregation (raw per-click sequences are noisy and long; weekly-aggregated sequences are more tractable), harder to explain to a non-ML audience, and per Grinsztajn et al.'s general finding, not guaranteed to beat a well-engineered gradient-boosted model with "features derived from the sequence" (e.g., rolling 2-week click average, trend slope) as plain tabular inputs.
- *Verdict:* **Nice to have / optional experimental**, specifically as part of the temporal early-warning novelty direction on OULAD (`11` candidate #1) — but budget it as a stretch goal, and always keep a "sequence-derived tabular features + gradient boosting" version as the safer, likely-competitive alternative.

**Survival analysis (time-to-event modeling, e.g., Cox proportional hazards, or discrete-time survival via a sequence of binary checkpoints)**
- *Why it could work:* Dropout is naturally a "time until an event" problem, and survival analysis explicitly and correctly handles the "still enrolled, outcome not yet known" (censored) cases that a plain classifier awkwardly has to either drop or mislabel — directly solving the "Enrolled" class ambiguity flagged in `03`.
- *Disadvantages:* Less familiar to an undergraduate ML curriculum, weaker off-the-shelf library support for calibration and SHAP-style explanation than plain classifiers, and correct implementation requires care.
- *Verdict:* **Nice to have / optional experimental** (Level 3–4 novelty in `11`) — genuinely elegant and defensible if the team has bandwidth, otherwise safely deferred without weakening the core project.

**Graph-based approaches (student–course relationship graphs, GNNs)**
- *Why it could work:* Course co-enrollment / prerequisite structure is naturally graph-shaped.
- *Disadvantages:* None of the Tier-A datasets provide a rich enough course-relationship structure to make this worthwhile; this is a solution looking for data you don't have.
- *Verdict:* **Avoid** for this internship cycle — flag as future work only.

## 3. The recommended model ladder

| Tier | Models | Purpose |
|---|---|---|
| **Baseline** | Logistic Regression, Decision Tree | Floor performance + a fully transparent reference point |
| **Strong classical** | Random Forest, XGBoost, LightGBM (+ SVM on the smaller UCI sets) | The models you actually compare head-to-head and likely deploy |
| **Calibration layer** | Isotonic/Platt calibration applied to the best strong-classical model | Not a separate model — a required post-processing step, see `12` |
| **Advanced (optional, one clean experiment)** | TabNet on OULAD, framed explicitly as "does deep tabular learning help here" | A legitimate, citable comparison either way — this *is* a research contribution regardless of which way it comes out |
| **Optional experimental (stretch)** | LSTM/GRU on OULAD weekly-aggregated sequences; discrete-time survival model for dropout | Only if the temporal-EWS or dropout-as-survival novelty direction is chosen and time allows |

## 4. What NOT to do

- Don't implement 8 models "because the brief listed them" without a comparison story — a model-comparison table only has research value if it's read alongside calibration and fairness results, not just accuracy/F1.
- Don't lead with a deep learning model as your headline result on a 480–4,424-row dataset; the literature (Grinsztajn et al.) predicts this is unlikely to win, and an unexplained underperforming deep model looks like a missed lesson, not innovation.
- Don't skip hyperparameter tuning on the "boring" baseline models and then claim the advanced model "won" — an under-tuned Logistic Regression compared against a tuned XGBoost isn't a fair or useful comparison, and evaluators will notice.

---
*Next: `07_EARLY_WARNING_SYSTEMS.md` for how these models translate into risk tiers and thresholds.*

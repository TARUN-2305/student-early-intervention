# 07 — Early Warning Systems

## 1. How "at risk" gets defined in the literature (and why accuracy alone is the wrong headline metric)

Reviewed against Arnold & Pistilli (2012), Cano & Leonard (2019), and the Realinho et al. (2021) dropout framing (`04`), three recurring design choices show up:

- **Binary vs. multi-class risk.** Purdue's Course Signals used a 3-tier (red/yellow/green) signal, not a binary flag — this remains the dominant convention because a binary flag either over-triggers (mentors start ignoring alerts) or under-triggers (misses moderate cases worth a light-touch nudge). The UCI dropout dataset's native 3-class target (Dropout/Enrolled/Graduate) and OULAD's 4-class outcome (Withdrawn/Fail/Pass/Distinction, commonly binarized to at-risk vs. not) show both conventions are used in practice, sometimes collapsed for a headline binary metric alongside a richer multi-class report.
- **Prediction horizon.** "Predicting who will fail the course" and "predicting who needs a conversation this week" are different tasks with different acceptable false-positive rates. The horizon must be stated as a specific checkpoint (Week 4, Week 8, post-IA1, post-IA2), not left as "sometime during the semester" — this connects directly to the leakage discussion in `12`.
- **Intervention timing.** A prediction generated after the window for useful action has closed (e.g., flagging "at risk of failing" the week before the end-semester exam) is not actually an early-warning system, however accurate it is.

## 2. Why accuracy alone is insufficient — and what should replace it

A classifier that always predicts "not at risk" on an imbalanced dataset (e.g., ~85% pass rate) scores 85% accuracy while being completely useless — a textbook trap that is easy to fall into on every Tier-A dataset here, since all four have documented class imbalance (`03`). The relevant metrics, and when each one is actually the one that matters:

| Metric | What it measures | When it's the one that matters here |
|---|---|---|
| **Precision** | Of students flagged "at risk," how many really are | High false-positive cost = mentor time wasted, and repeated false alarms erode trust in the system (the same "alert fatigue" risk noted in EAB Navigate/Starfish critiques, `05`) |
| **Recall (sensitivity)** | Of students who really are at risk, how many did we catch | Missing a genuinely at-risk student (false negative) is the more serious failure mode for an early-warning system's actual purpose — arguably should be weighted above precision, but that's a judgment call to make explicitly, not silently |
| **F1 / F-beta** | Harmonic balance of precision/recall, with beta letting you weight recall higher | Reasonable single-number summary once you've decided the precision/recall trade-off matters more than raw accuracy |
| **ROC-AUC** | Ranking quality across all thresholds, threshold-independent | Good for comparing models during development; less meaningful to a faculty end-user, who needs an actual threshold applied |
| **PR-AUC** | Ranking quality, but focused on the positive (minority, at-risk) class | **More informative than ROC-AUC under class imbalance** — should be reported alongside or instead of ROC-AUC as the primary ranking metric, given every dataset here is imbalanced |
| **Specificity** | Of students who are fine, how many we correctly leave alone | Complements recall; low specificity means a lot of unnecessary faculty outreach |
| **Calibration (reliability curve) / Brier score** | Whether a predicted "70% risk" corresponds to roughly 70% of such students actually being at risk | **Arguably the most important and most-overlooked metric for this specific application** — a mentor reading a probability needs it to mean something numerically, not just rank students correctly. Full discussion in `12`. |
| **Confusion matrix (per checkpoint)** | Raw counts of each error type | The most honest, least-spinnable way to present results to the mentor — include it, don't hide behind a single summary number |
| **Cost-sensitive evaluation** | Weighting false negatives vs. false positives by their real institutional cost | The right framing for a final "which threshold should we actually deploy" decision — see below |

**Recommendation: primary metrics = PR-AUC + Brier score/calibration curve + recall at a fixed, deliberately-chosen precision floor**, with accuracy and ROC-AUC reported as secondary/contextual numbers, not headline results. This combination directly answers "does this system rank the right students as risky, are its probabilities trustworthy, and does it catch enough of them" — the three questions a mentor or evaluator will actually ask.

## 3. Cost-sensitive framing (making the precision/recall trade-off explicit rather than accidental)

Rather than picking a classification threshold at the default 0.5 and reporting whatever precision/recall falls out, a defensible early-warning system states its cost assumption explicitly, e.g.: *"we treat a missed at-risk student (false negative) as roughly 3x costlier than an unnecessary check-in (false positive), because the downside of missing a student who needed help outweighs the downside of one extra five-minute conversation."* This ratio then drives an explicit threshold choice (via cost-weighted threshold optimization, or `class_weight`/`scale_pos_weight` during training), which should be stated in the report as a design decision made *with the mentor*, not a hidden default. This is a cheap, high-credibility addition — it turns "we used 0.5 because that's the default" into a documented, defensible modeling choice.

## 4. Practical risk-tiering scheme (recommended)

Rather than inventing thresholds arbitrarily, tie tiers to calibrated probability bands, recomputed at each checkpoint:

- **Low risk:** calibrated risk probability below a data-derived low threshold (e.g., bottom ~60–70% of the distribution, or below a fixed absolute probability agreed with the mentor)
- **Moderate risk:** middle band — visible to the mentor as a "watch" list, not an urgent alert
- **High risk:** top band — the list a mentor should act on this week

Thresholds should be **tuned on a validation set using the cost-sensitive framing above**, not picked by eye, and re-validated at each checkpoint separately (Week 4 thresholds and Week 8 thresholds are not guaranteed to be the same, since the underlying score distribution shifts as more information becomes available).

## 5. What this means for your experiment design

Every experiment in `14_EXPERIMENT_DESIGN.md` should report the metric bundle from Section 2 above, not just accuracy — and the ablation studies in `15` should specifically check whether an intervention (e.g., adding behavioral features) improves *recall on the high-risk tier* and *calibration*, not just aggregate accuracy, since aggregate accuracy can improve while the metric that actually matters for an early-warning use case gets worse (e.g., by getting better at confidently predicting the majority "fine" class while barely moving recall on the minority at-risk class).

---
*Next: `08_XAI_RESEARCH.md` — once you know what tier a student is in, how do you explain why.*

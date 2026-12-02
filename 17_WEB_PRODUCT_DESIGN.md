# 17 — Web Product Design

## 1. Design principle: every element must answer "so what do I do now"

The comparison in `05` showed that mature commercial products (Civitas Learning, EAB Navigate) succeed by closing the loop from insight to action, not by maximizing the amount of information shown. Every dashboard element proposed below is filtered against one question: *does this help the viewer decide what to do next, or is it decoration?*

## 2. Faculty / mentor dashboard

| Feature | Genuinely useful? | Why |
|---|---|---|
| Class/section overview (risk-tier counts) | **Yes — core** | The single most important "should I even look further today" glance |
| Sortable at-risk student list (name/ID, tier, top factor) | **Yes — core** | This is the actual work list; sortable by tier/course/factor |
| Per-student contributing factors (local SHAP, plain language) | **Yes — core** | Turns a flag into something a mentor can open a conversation with, per `08` |
| Course-wise risk trends over checkpoints | **Yes — core** | Answers "is this course/cohort drifting," the department-level question from `01` |
| Intervention priority ranking (cost-sensitive, per `07`) | **Yes — core** | Directly operationalizes the threshold work from `14` |
| Aggregate SHAP summary ("what generally drives risk in this cohort") | **Yes, secondary** | Useful for course-level planning, less urgent than the per-student list |
| Subgroup fairness panel (recall/calibration by subgroup) | **Yes, but scoped to evaluator/mentor view, not routine faculty use** | Important for the research story (`13`) and for the mentor evaluating the *system*, not something a class mentor needs to see weekly |
| Raw feature table / full data export | **Marginal — nice to have**, not core | Useful for the mentor's own due diligence, low priority to build first |
| Gamified leaderboards, badges, animated widgets | **No — avoid** | Decorative; actively risks trivializing what should be a supportive, non-stigmatizing tool (`13`) |
| Real-time/live-updating counters | **No — avoid** | The data updates at checkpoint granularity (post-IA, weekly at most on OULAD-style data); a live counter implies a false sense of real-time monitoring that isn't actually happening and could read as surveillance |

## 3. Student dashboard

| Feature | Genuinely useful? | Why |
|---|---|---|
| Current risk tier, framed supportively (`13` positioning language) | **Yes — core**, but see framing note below | Must never read as a bare, judgmental score |
| Contributing factors, plain language | **Yes — core** | Same local-explanation content as the faculty view, worded for the student directly |
| Counterfactual "what would help most" statement | **Yes — core** | The most actionable single element on this whole dashboard — see `08`/`11` candidate #3 |
| Specific recommended resource(s), with reasoning | **Yes — core** | The recommendation module's actual output (`09`) |
| Progress-over-time view (own trend, not compared to others) | **Yes, secondary** | Motivating and non-comparative if done as "your trend" rather than "your rank" |
| Peer comparison / ranking within class | **No — avoid** | Directly risks the labeling/stigma harm named in `13`; also not something any dataset here supports doing responsibly |
| Raw probability number with no context | **No — avoid alone** | Per `13`, never show a bare score without the accompanying explanation and recommendation |
| Chat/open-ended assistant | **No — avoid**, per `10` | Out of scope; a narrow, grounded explanation+recommendation view is safer and still demonstrates the GenAI capability if Architecture D is built |

## 4. A design note on the risk-tier display itself

Given the framing requirement in `13`, the tier label shown to a student should lean descriptive-and-supportive rather than alarmist — e.g., "Your recent indicators suggest extra support could help" rather than "HIGH RISK" in red, all-caps. This is a genuinely important UX decision, not a cosmetic one: the same underlying calibrated probability can be presented in a way that motivates action or in a way that discourages and stigmatizes, and the literature's own framing guidance (`13`) exists precisely because badly-worded early-warning systems have caused real harm in deployed settings elsewhere. Color and tone choices belong in the team's design discussion, not left to whatever a UI library defaults to.

## 5. Minimum viable version vs. full version

**MVP (build first):** faculty overview + at-risk list + per-student local explanation + counterfactual statement + one recommended resource; student view showing their own tier + explanation + recommendation.
**Full version (if time allows):** course-wise trend charts, aggregate SHAP panel, subgroup fairness panel (evaluator-facing), progress-over-time student view, resource-tracking/feedback loop.

This MVP-first sequencing matters for the roadmap in `19` — it ensures a working, demoable app exists well before the deadline, with the richer features layered on only once the core loop is proven.

---
*Next: `18_RESOURCE_RECOMMENDATION.md` for what actually populates the recommendation module's resource list.*

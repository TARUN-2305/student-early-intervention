# 05 — Existing Systems

Before proposing anything as "novel," it's worth knowing what already ships as a real product. This file covers deployed early-warning/student-success platforms — what they do, what they get right, and where they leave room.

## 1. Purdue Course Signals (historical, foundational)

The original real-world deployment of student-risk analytics at scale (Arnold & Pistilli, 2012 — see `04`). Combined SIS data, LMS data, and effort/demographic factors into a weighted score shown to students as a red/yellow/green traffic light, with faculty-triggered interventions (emails, referrals). Its citation count (500+) and the traffic-light convention it popularized still shape how the field frames "early warning" today.

**What it got right:** simple, interpretable output format; direct-to-student visibility (not just faculty-facing); tight integration with an actual intervention workflow rather than a standalone dashboard.
**What it doesn't address, by today's standards:** the underlying scoring wasn't a modern, calibrated ML classifier; no formal explainability layer beyond the score itself; later independent evaluations in the LA field have debated how much of its reported retention effect was causal versus correlated with which students opted into using it — a reminder that **effectiveness evaluation** (does the intervention actually help, not just does the prediction rank students correctly) is its own hard problem, one your project should be honest about not fully solving (see `14`).

## 2. Civitas Learning — Student Impact Platform

A commercial platform explicitly built around this exact problem space. Per its own product materials: an "AI-powered, institution-specific" predictive layer that surfaces <cite index="83-1">risk factors early, prioritizes outreach, and equips advisors and other teams with holistic student profiles</cite>, alongside efficacy analysis to <cite index="83-1">measure which initiatives actually drive outcomes for different student groups</cite>.

**Positioning takeaway:** Civitas explicitly sells the *loop* — prediction → outreach → efficacy measurement → refinement — not just prediction. This is a useful design reference for `17_WEB_PRODUCT_DESIGN.md`: a dashboard that only shows a risk score without a way to record and later evaluate the intervention taken is missing the part of the loop that actually matters.

## 3. EAB Navigate (built on the Starfish platform)

EAB's Navigate/Starfish product is one of the most widely deployed student-success platforms in US higher ed, used by institutions including MIT and Syracuse. It centers on an **early-alert workflow**: <cite index="86-1">it aggregates data from across campus systems — attendance, grades, library usage, advising notes — to create a holistic view of student progress and flag concerns in real time</cite>, then <cite index="86-1">brings together academic advisors, instructors, counselors, and financial-aid staff on a unified platform to coordinate interventions</cite>.

Two independently-sourced critiques are directly relevant to how we should differentiate a CoE prototype:

- **Bias risk, acknowledged even in vendor-adjacent reviews:** <cite index="86-1">"predictive models may reflect historical biases in campus data, potentially disadvantaging certain student populations"</cite> — the exact concern our fairness work in `13` addresses head-on rather than as an afterthought.
- **Limited generative-AI capability and cost:** a 2025/2026 comparison notes Navigate <cite index="82-1">"lacks modern generative AI capabilities like AI tutoring, content generation, or LLM-powered agents"</cite> and that its <cite index="82-1">comprehensive packages can be expensive, especially for smaller institutions</cite>, with some institutions also citing <cite index="82-1">discomfort with EAB's model of aggregating institutional data for cross-institution research</cite>.

**Positioning takeaway:** a prototype that (a) includes a well-scoped, grounded (RAG) LLM explanation/recommendation layer, and (b) is designed to run affordably on an institution's own infrastructure without sending data to a third party, is a genuine, defensible point of difference from the dominant US commercial products — not a marketing claim, but a specific, citable gap. Elaborated in `24_INDUSTRY_AND_PRODUCT_STRATEGY.md`.

## 4. LMS-native analytics (Moodle Inspire, D2L/Brightspace Performance+, Blackboard Predict)

Several LMS vendors ship built-in analytics rather than requiring a separate platform:

- **Moodle Inspire** — a descriptive-and-predictive analytics engine built into Moodle itself (documented in Romero & Ventura's survey table of EDM/LA tools, `04`), implementing ML backends directly inside the LMS teachers already use.
- **D2L Brightspace "Performance+"** — packaged analytics for administrators/educators/learners, positioned similarly to Civitas/EAB but tied to the D2L LMS ecosystem.
- **Blackboard Predict** — a similar predictive-retention add-on for Blackboard-based institutions.

**Positioning takeaway:** LMS-native tools are convenient but locked to a specific LMS vendor and rarely expose their model internals or explanation layer to the institution. A build tailored to RVCE's actual mix of tools (whatever LMS/ERP is in use — see `24`) sidesteps vendor lock-in, at the cost of needing your own integration work.

## 5. Comparison table

| System | Prediction | Explainability | Recommendation/action loop | Cost model | Where a CoE prototype can differentiate |
|---|---|---|---|---|---|
| Course Signals (historical) | Weighted score, 3-tier | Minimal | Faculty-triggered outreach | Institutional (Purdue-built) | Modern calibrated ML + real XAI |
| Civitas Learning | Institution-specific predictive models | Some (factor surfacing) | Strong (efficacy tracking loop) | Enterprise SaaS | Cheaper, open, India-context-aware |
| EAB Navigate/Starfish | Aggregated multi-source risk flags | Limited; bias risk explicitly acknowledged | Strong (cross-role coordination) | Enterprise SaaS, costly for small institutions | Affordable, transparent, local deployment |
| Moodle Inspire / D2L / Blackboard Predict | LMS-native predictive analytics | Vendor-dependent, often opaque | Varies | Bundled with LMS license | Vendor-neutral; works with whatever LMS RVCE actually uses |
| **Our prototype (proposed)** | Calibrated, temporal, checkpoint-based | SHAP + counterfactual, both faculty- and student-facing | RAG-grounded recommendation tied to specific factors | Free/open, self-hostable | Purpose-built for Indian semester/IA structure and DPDPA-aware by design |

## 6. What this means for the proposal

None of the deployed systems above is unbeatable on any single axis — they're mature *products*, not necessarily technically superior in modeling terms. A CoE prototype does not need to out-engineer Civitas Learning's infrastructure; it needs to demonstrate that the *same category of value* (early, explained, actionable risk signal) can be built transparently, cheaply, and tailored to an Indian institutional context none of these products target. That reframing — "why does this need to exist" — is exactly what `24_INDUSTRY_AND_PRODUCT_STRATEGY.md` develops further.

---
*Next: `06_ML_MODEL_LANDSCAPE.md` for the modeling choices underneath all of this.*

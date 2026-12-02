# 24 — Industry & Product Strategy (Boston CoE Orientation)

This file addresses the additional Boston CoE requirement directly: evaluate the project from both a research and a product/industry perspective, and identify where — and only where — the research prototype could plausibly become something deployable.

## 1. Research perspective vs. product perspective, side by side

| | Research perspective | Product perspective |
|---|---|---|
| **Success looks like** | A leakage-safe, calibrated, explainable, fair, well-evaluated system with a defensible novelty claim (`11`) | A tool a mentor actually opens every week because it saves them time |
| **The hard part** | Getting the methodology right (`12`, `13`, `14`) | Getting real institutional buy-in, data pipelines, and trust |
| **What "done" means** | A technical report and demo that stand up to scrutiny | Something that keeps running after the internship ends |

These are not in tension for this project — the methodological rigor the research angle demands (calibration, fairness auditing, honest framing) is *also* exactly what a real institution would need before trusting the tool, which is a genuinely fortunate alignment worth stating explicitly in your proposal (`21`).

## 2. Who would actually use it

- **Class/section mentors and faculty advisors** (like Dr. Reddy's own role) — the primary user. Their actual current alternative is manually scanning attendance registers and IA mark sheets, which doesn't scale past a handful of struggling students they happen to notice.
- **HODs / department academic committees** — a secondary, aggregate-view user, for spotting course- or cohort-level drift rather than individual students.
- **Students themselves** — a direct, but more sensitive, user (see `13` on framing).
- **NOT parents, and NOT disciplinary/administrative bodies** — deliberately excluded from the user list; including them would push the system toward the surveillance/punitive framing the ethics section (`13`) explicitly warns against, and isn't supported by anything in the mentor's brief.

## 3. What problem it solves, and what decision it improves

**Problem:** Faculty currently notice academic difficulty reactively — usually around or after IA2, when there's little runway left to help before end-semester exams — because reviewing every student's trajectory by hand doesn't scale, especially for a mentor handling 60+ advisees.

**Decision improved:** Specifically, *who gets a proactive check-in conversation this week, and what should that conversation be about* — a decision currently made ad hoc (whoever a mentor happens to notice, or whoever fails a test badly enough to be obvious) rather than systematically.

## 4. What data a real deployment would require

Beyond the research-scope schema in `03`, a genuine deployment needs:

- A **live, recurring feed** (not a one-time export) of attendance and IA marks — ideally an automated pull from whatever ERP/attendance system RVCE uses, rather than manual CSV handoffs each cycle.
- A **defined data-owner and consent process** — someone institutionally responsible for authorizing the feed, distinct from the mentor supervising the internship, since ongoing data access is a different commitment than a one-time anonymized research extract.
- **Verified age data** for any first-year cohort, given the DPDPA child-data provisions in `13` — a real, concrete deployment requirement, not a research nicety.

## 5. What the MVP would actually look like

Deliberately smaller than the full internship-scope system in `16`: **one department, one semester, attendance + IA1/IA2 marks + previous-semester SGPA only** (no LMS clickstream, no wearables, no multi-course integration) → a risk flag + top 2–3 contributing factors + one recommended action, refreshed once per IA cycle, reviewed by one or two willing mentors as a pilot. This mirrors how Berens et al. (2019, `04`) showed administrative-only data (no clickstream) is sufficient for a *useful* early signal — the MVP doesn't need to wait for a sophisticated data pipeline to prove value.

## 6. What would distinguish it from existing products

Grounded specifically in the gaps found in `05`, not generic claims:

- **Explicit, auditable explainability** — EAB Navigate/Starfish's own documented limitation is a lack of transparency into *why* a student is flagged, alongside acknowledged bias risk from historical data patterns; our SHAP + counterfactual layer (`08`) is architecturally central, not bolted on.
- **India/RVCE-native structure** — built around a semester + 2-internal-assessment academic calendar and DPDPA-aware data handling from the start, rather than adapted from a US FERPA-context product.
- **Affordable and self-hostable** — EAB's own comprehensive packages are documented as expensive, a real barrier for institutions outside well-funded US universities; a CoE-built, open system with a lightweight stack (`16`) sidesteps this by design.
- **Grounded (RAG), not absent, GenAI capability** — EAB Navigate is documented as lacking modern generative-AI features; a narrowly-scoped, hallucination-mitigated RAG layer (`10`) is a genuine, current-generation capability gap to fill, done carefully rather than as a bolted-on chatbot.

## 7. What would prevent deployment (named honestly, not glossed over)

- **ERP/LMS integration is the single biggest practical blocker.** Indian institutions frequently run custom or vendor-specific ERPs without open APIs — a real, structural obstacle, not a solvable-in-one-sprint engineering task. The realistic MVP path is CSV/Excel import with manual or semi-automated refresh, not deep API integration, at least initially.
- **Sustained data-quality dependency.** Manually-entered attendance is error-prone; a system trained on noisy input inherits that noise, and no amount of good modeling fixes bad upstream data collection.
- **Faculty trust and adoption**, independent of technical quality — a system mentors don't habitually check provides zero value regardless of how good the model is; this is a change-management problem, not an ML problem, and worth naming as such.
- **Institutional risk-aversion around any system that "labels" students**, however carefully framed (`13`) — a real, legitimate governance concern an institution is right to be cautious about, not just friction to route around.
- **DPDPA compliance overhead** as the Act's remaining provisions phase in through 2027 (`13`) — manageable for a research pilot, a genuine ongoing obligation for a real deployment.

## 8. Privacy/security, scalability, integration — condensed (full detail in `13`, `16`)

- **Privacy/security:** DPDPA-aware data minimization and pseudonymization from the start; access control scoped to a student's own mentor, not institution-wide visibility by default; no third-party LLM API calls carrying identifiable student data (`10`, `13`).
- **Scalability:** the modeling approach (calibrated gradient boosting, not a heavy deep-learning pipeline — `06`) scales cheaply; the actual scaling bottleneck is data-pipeline integration per additional department/institution, not compute.
- **Integration:** design for CSV/Excel import as the universal-compatibility baseline, with optional connectors as a stretch goal — never assume a specific ERP's API will be available, since it usually won't be.

## 9. Potential business/use cases (only where the research actually supports them)

- **B2B institutional licensing** to colleges that can't afford Civitas/EAB-scale pricing — directly evidenced by the cost-barrier finding in `05`, not speculative.
- **A NAAC/NBA accreditation-adjacent angle**: Indian accreditation frameworks value documented "student support and progression" mechanisms; a working early-warning-with-intervention-tracking system is *relevant evidence* for such institutional reporting — worth a line in the proposal, but should not be oversold as the project's purpose.
- **What we explicitly do NOT recommend forcing:** a consumer-facing app, a parent-facing product, or any framing involving automated grading/admission decisions — none of these are supported by what this research actually built or evaluated, and reaching for them would be exactly the "artificial novelty" / forced-startup-angle the brief and this file's own instructions warn against.

## 10. Patent / research / publication opportunities — realistically assessed

- **Patent:** genuinely limited. Section 3(k) of the Indian Patents Act, 1970 excludes "a mathematical or business method or a computer programme *per se* or algorithms" from patentability; software claims are only entertained where tied to a demonstrated technical effect or novel hardware integration, per the Patent Office's Computer-Related Inventions guidelines and evolving case law. A pure ML-methodology patent (e.g., "a method for predicting student risk") is unlikely to be grantable on its own in India. **Publication is the realistic and recommended IP path**, not patenting.
- **Publication:** genuinely realistic at the right scope. The novelty bundle in `11` — leakage-safe temporal formulation + calibration + counterfactual XAI + fairness audit, evaluated across two public benchmark datasets — is a legitimate short-paper or workshop-paper scope for a regional AI-in-education venue, an institutional CoE technical report series, or a student-track submission to a learning-analytics-adjacent conference. This is a realistic, not inflated, claim given the specific, citable methodological gaps this bundle addresses (`04`, `11`).
- **Advice:** don't let the patent question distract from the publication path, which is both more achievable and more aligned with what a CoE internship is actually positioned to produce.

---
*Next: `25_RESEARCH_QUALITY_SELF_REVIEW.md` — an honest audit of this knowledge base against the mentor's own checklist.*

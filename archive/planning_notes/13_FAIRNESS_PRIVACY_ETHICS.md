# 13 — Fairness, Privacy & Ethics

## 1. The legal backdrop: India's DPDPA, not FERPA, is the operative framework

Most educational-analytics privacy literature (including a lot of what you'll find searching in English) is written against the US FERPA framework or EU GDPR. Neither is the controlling law for a system built and deployed at an Indian institution. The relevant law is the **Digital Personal Data Protection Act, 2023 (DPDPA)**, and it is now materially "live," not theoretical:

- The DPDPA was passed by Parliament in August 2023 and received presidential assent on 11 August 2023.
- Its implementing **Digital Personal Data Protection Rules, 2025** were notified by the Ministry of Electronics and Information Technology (MeitY) on **13 November 2025**, alongside the formal establishment of the Data Protection Board of India.
- Implementation is **phased**: Phase 1 provisions (procedural — definitions, the Board's establishment) took effect 14 November 2025; consent-manager provisions take effect 13 November 2026; the **remaining substantive provisions become fully effective by 13 May 2027**.
- Penalties for non-compliance can reach **₹250 crore** in severe cases, enforced by the Data Protection Board of India.

**Practical takeaway for your proposal:** you should state explicitly that the system is being designed *DPDPA-aware from day one*, even though full enforcement is still phasing in — this is a forward-looking, correct engineering posture to name in your proposal (see `21`), not an urgent blocker for an internship-scale prototype using public or minimally-scoped anonymized data.

## 2. The provision that matters most for this specific project: children's data (Section 9)

This is the single most important, most concrete legal fact for this project, and it is easy to miss if you only think in FERPA terms:

- The DPDPA defines a **"child" as anyone under 18 years of age** — a materially stricter threshold than GDPR (13–16) or COPPA (13).
- Section 9 requires **verifiable parental consent** before processing a child's personal data, and **explicitly prohibits tracking, behavioural monitoring, and profiling of children** where it could have a detrimental effect on their wellbeing.
- A first-year undergraduate admitted at 17 (a common occurrence in the Indian 10+2+4 system, especially for students with an early birth-year cutoff) is, for DPDPA purposes, **a child** — and an early-warning system that computes attendance/engagement-based risk profiling is, in plain terms, exactly the kind of "profiling" and "behavioural monitoring" the Act names.

**What this means concretely for your design, not just your paperwork:**
- If institutional data collection is ever pursued (`03`), the age distribution of the pilot cohort should be checked — if any first-year students are under 18 at the time of data collection, either exclude them from the pilot, or explicitly design a parental-consent flow before including them, rather than assuming institutional/college-level consent is sufficient (multiple current legal analyses we reviewed are explicit that "school-level permissions" and "self-declared age" are unlikely to meet the Act's "verifiable consent" bar).
- This is a genuine, citable, forward-thinking point to raise with your mentor (see `22`) — flagging it *before* being asked shows exactly the kind of "CoE-level" thinking the internship is meant to develop, and costs nothing to state even if the pilot cohort turns out to be entirely 18+.

## 3. General DPDPA obligations relevant regardless of age

- **Purpose limitation & data minimization:** collect only what the modeling task needs (see the schema in `03`, which already deliberately excludes name, roll number, category/religion fields, and exact date of birth).
- **Consent & notice:** any real data collection beyond the public benchmark datasets needs clear notice of what's collected and why — a short, plain-language notice should accompany any real pilot, not just a clause buried in an institutional policy.
- **Storage/retention limits:** don't retain identifiable student data longer than the project needs it; pseudonymize (`student_id`, not name) in every working file, as already reflected in the proposed schema.
- **Security:** access to any real student data should be restricted to the team members actually working with it, with basic access controls — worth a sentence in your technical report even if the actual infrastructure is simple.

## 4. Fairness — what the literature actually found (not what you'd assume)

Baker & Hawn's 2021/2022 review (`04`) is the field's most-cited synthesis, and its central finding should shape how you *talk about* fairness in your proposal: bias in educational algorithms is real and documented across race/ethnicity, gender, nationality, socioeconomic status, disability, and (in some studies) military-connected status — but the **direction** of bias is not consistent. Their review found <cite index="43-1">gender effects were highly inconsistent, with significant biases against females in some cases and significant biases against males in other cases</cite>, and documented at least one case of <cite index="43-1">a system for predicting course outcomes having systematic inaccuracies for learners with self-declared disabilities</cite>.

**What this means for your project:** don't assume you know in advance which subgroup (if any) your model will underperform for — the correct response is to *empirically test*, per `11` candidate #5, not to assume a particular direction of bias exists or doesn't. It also means a claim like "our model is fair" without a specific, tested subgroup breakdown is not a defensible claim — replace it with a specific, honest statement of what you tested and what you found (including if you found nothing concerning, which is itself worth reporting, with the appropriate caveat about small-subgroup sample-size noise).

## 5. Fairness metrics, briefly

Common formalizations worth knowing (and worth naming, even briefly, in your report, since "fairness" without a specific metric is not an evaluable claim):
- **Demographic parity:** equal positive-prediction rate across groups.
- **Equalized odds:** equal true-positive and false-positive rates across groups.
- **Baker & Hawn (and the broader fairness-ML literature, e.g. Corbett-Davies et al.) note these can be mutually incompatible** — pursuing demographic parity can worsen equalized odds and vice versa, so pick the one that matches your actual concern (for an early-warning system, equalized *recall* — i.e., not missing at-risk students unevenly across groups — is arguably the more relevant target than equal flagging rates, since flagging rates could legitimately differ if true risk genuinely differs by group for reasons outside the model's control) and state why.

## 6. Misuse risk and positioning language

The brief's own instruction on this is exactly right and worth repeating as a hard design rule:

> **NOT:** "This student is a bad student."
> **INSTEAD:** "This student currently shows indicators associated with elevated academic risk."

This isn't just wording — it should shape UI copy (`17`), the recommendation module's tone (`09`), and how results are framed to the mentor. Concretely:
- **Predictions support intervention, not punishment.** The system should never be positioned (in the UI or in any policy discussion) as a tool for academic-probation decisions, scholarship revocation, or disciplinary action — its only legitimate use is triggering supportive outreach.
- **No student-facing "score" without context.** Showing a bare number ("Risk: 82%") without the accompanying explanation and recommendation is close to the "labeling" harm the brief warns against — always pair a risk indicator with the "why" and "what next" (`08`, `09`).
- **Faculty training/framing matters as much as the UI.** A technically well-designed system can still be misused by a mentor who reads "High risk" as "problem student" — worth a sentence in your report acknowledging this as a deployment consideration outside pure engineering scope (elaborated in `24`).
- **Human-in-the-loop by design**, not as an afterthought: the system surfaces information; a human decides what to do with it. This should be stated as an explicit architectural principle in `16`, not just an ethics-section footnote.

---
*Next: `14_EXPERIMENT_DESIGN.md` — turning all of the above into an actual staged experimental plan.*

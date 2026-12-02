# 09 — Recommendation Systems

## 1. The mentor's explicit instruction, taken seriously

The brief is unusually specific here: *"Do NOT simply say: 'If attendance is low → recommend improving attendance.'"* This section takes that seriously — a static if/else table is not a recommendation system, it's a lookup table, and it earns none of the "recommendation module" credit the deliverables list asks for. What follows is the real landscape, filtered for what's actually achievable with the data in `03`.

## 2. The landscape, and what each approach actually requires

| Approach | How it works | Data it needs | Realistic for us? |
|---|---|---|---|
| **Rule-based** | Hand-authored if/else logic | None beyond the prediction itself | The failure mode the mentor explicitly warned against — avoid as the *whole* system, but a thin rule layer is fine as a fallback/safety net (see Section 5) |
| **Content-based filtering** | Recommend resources whose tags/topics match the student's identified weak areas | A tagged resource library (topic, difficulty, format) + a way to map weak areas to tags | **Realistic and recommended** — this is the core mechanism, detailed below |
| **Collaborative filtering** | Recommend what "similar students" found helpful | Historical data on *which resource helped which student*, at scale | **Not realistic** — none of our datasets contain resource-usage-outcome data, and collecting it would take longer than the internship; a real gap to name rather than paper over |
| **Knowledge tracing** (Piech et al., 2015 — DKT; `04`) | Model per-skill mastery over time from item-level correct/incorrect sequences | Fine-grained, skill-tagged item-level interaction logs (e.g., ASSISTments-style) | **Not realistic as a full implementation** — none of our Tier-A datasets have item-level, skill-tagged interactions; course-level marks are too coarse. Usable only as a *conceptual* framing (see Section 4) |
| **Mastery learning / prerequisite graphs** | Represent a curriculum as a graph of prerequisite skills/courses; recommend the earliest unmastered prerequisite | A curriculum-structured prerequisite graph (which does exist for an engineering syllabus, unlike item-level KT data!) | **Realistic at a coarse, course-level granularity** — RVCE's own syllabus structure (which subjects are prerequisites for which) is exactly this graph, and building even a small hand-curated version for one department is tractable |
| **Skill/resource-based recommendation** | Map identified weak *subject/topic* → curated resource for that subject/topic | A small curated knowledge base (see `18`) | **Realistic and recommended** |
| **Hybrid recommenders** | Combine two or more of the above | Whatever the combined approaches need | **This is the actual target design** — content-based + coarse prerequisite-graph + LLM-generated framing, detailed in Section 5 |
| **LLM-assisted recommendation** | Use an LLM to turn structured signals into personalized, readable text | A curated resource base to ground the LLM against (RAG) — see `10`, `18` | **Realistic, narrowly scoped** — as a *text-generation* layer over already-computed structured recommendations, not as the decision-maker itself |

## 3. The realistic pipeline: prediction → weak area → topic → resource → intervention

This is the mapping the brief explicitly asks for. Concretely, for a course-level (not item-level) dataset:

1. **Risk prediction** (`06`) produces a calibrated risk tier per student per checkpoint.
2. **SHAP/counterfactual output** (`08`) identifies which *course or feature category* is contributing most to that student's risk — e.g., "Course: Data Structures, factor: IA1 score well below cohort median" or, on OULAD, "Module: TMA-style assessment scores in Weeks 3–5 trending down."
3. **Weak-area mapping**: the contributing course/feature is mapped to a small set of topic tags — this is coarse-grained (course-level, not sub-topic-level, since course-level is what the data actually supports) unless the team hand-curates a topic breakdown for one pilot course, which is a legitimate, scoped stretch goal (`19`).
4. **Resource lookup**: the topic tag retrieves matching entries from a curated resource knowledge base (`18`) — official course material, OER, a specific textbook chapter, a practice problem set.
5. **Intervention framing**: an LLM (optional, `10`) turns the retrieved resource + the specific contributing factor into one readable paragraph of personalized text, *never inventing a resource that wasn't retrieved* (this constraint is what makes it RAG rather than free generation, and is the core hallucination-mitigation mechanism — see `10`).
6. **Tracking (stretch goal):** log which recommendation was shown, and whether the student's indicators improved at the next checkpoint — this closes the loop the way Civitas Learning's "efficacy tracking" does (`05`), and is exactly the kind of longitudinal evidence that would make a follow-up publication possible (`24`).

## 4. Being honest about the knowledge-tracing gap

Full Deep Knowledge Tracing (Piech et al., 2015) needs data this project will not have: individual item-level responses tagged to specific skills, ideally thousands of interactions per student. What we *can* borrow from that lineage is the **concept**, not the model: mastery is not just "pass/fail this course" but "which specific sub-components of this course are and aren't mastered." Where feasible, a lightweight, hand-curated version of this — e.g., a course broken into 4–6 named topic blocks, with IA question-to-topic mapping done manually by the team for one pilot course — gives you a defensible, small-scale analogue without pretending to have done full knowledge tracing. This should be scoped honestly as "knowledge-tracing-*inspired*, coarse-grained, single-course pilot," not oversold as a KT implementation, if included at all (see novelty candidate #8 in `11` for the full cost/benefit reasoning).

## 5. Recommended hybrid design (concrete)

- **Core mechanism:** content-based, tag-matched retrieval from a curated resource KB (`18`), driven by the top contributing factor(s) from the XAI layer (`08`) — this is the load-bearing part and should be built first.
- **Structure layer:** a small, hand-built prerequisite/topic map for the pilot course(s), giving the content-based layer somewhere sensible to point (e.g., "your Week-6 dip aligns with Topic 3, which builds on Topic 1 — here's Topic 1's resource first").
- **Fallback rule layer:** yes, actually — but positioned correctly, as a **safety net for when no specific weak-topic signal is confident enough**, not as the primary logic. If confidence is low, a generic-but-honest "your overall indicators suggest a check-in with your mentor would help" is better than a wrong specific claim, and is standard practice in real recommender systems (a fallback tier, not a design flaw).
- **Text layer (optional):** LLM-written framing over the above, strictly grounded (RAG) in the retrieved resource, never the source of the recommendation decision itself.

## 6. What this earns you over the mentor's originally-flagged anti-pattern

"If attendance is low → recommend improving attendance" is a single hardcoded rule with no personalization, no explanation of *why*, and no connection to actual course content. The design above is personalized (tied to *this* student's specific SHAP-identified factor), explained (traceable back to `08`'s counterfactual/local explanation), and grounded in real course structure and real resources rather than a generic platitude — which is precisely the gap the brief is pointing at.

---
*Next: `10_LLM_GENAI_OPTIONS.md` for exactly where and how far the LLM layer above should go.*

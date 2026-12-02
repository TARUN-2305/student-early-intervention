# 18 — Resource Recommendation (Sourcing)

## 1. Realistic sources, assessed

| Source | Realistic to use? | Notes |
|---|---|---|
| **RVCE's own course materials** (syllabus, notes, slides shared by faculty) | **Yes — best option where available**, with instructor permission | Directly matched to what the student is actually being taught; the mentor is well-placed to help source these for a pilot course |
| **Open Educational Resources (OER)** (e.g., NPTEL for Indian engineering syllabi, MIT OpenCourseWare, OpenStax) | **Yes — strong default** | NPTEL in particular is directly aligned to Indian engineering curricula and widely used/trusted by Indian faculty, making it a natural, credible first choice for a curated KB |
| **Standard textbooks (chapter/section references, not full text)** | **Yes, as a citation, not as reproduced content** | Recommend "Chapter 4 of [prescribed textbook]" rather than embedding textbook content directly — avoids both a scope blow-up and any copyright concern |
| **MOOCs** (Coursera, edX, NPTEL/SWAYAM) | **Yes, selectively** | Useful for supplementary depth; curate a small, specific set rather than linking generically to "search Coursera" |
| **Institutional question banks / previous-year papers** | **Yes, if available and permitted** | High practical value for exam-adjacent recommendations, but availability depends entirely on what the department is willing to share — treat as a stretch, not a guarantee |
| **YouTube/educational channels** | **Selectively yes**, only specific, pre-vetted channels/videos, not an open search | Quality varies enormously; an unvetted recommendation here is a real trust risk — curate a short, checked list rather than searching live |
| **Open-web search / scraping the entire internet at request time** | **No — explicitly avoid** | This is precisely the failure mode RAG is meant to prevent (`10`); an open web search at recommendation time reintroduces the hallucination/unreliability risk the whole design is built to avoid, and raises new problems (broken links, inappropriate content, no quality control) |

## 2. Curated knowledge base vs. open-web RAG — the recommendation, with reasoning

**A small, curated resource knowledge base is clearly the right choice over open-web retrieval, for reasons specific to this project, not RAG in general:**

1. **Trust and verification cost.** A curated KB of, say, 30–60 entries for one or two pilot courses can be manually checked by the team once — verified accurate, appropriately levelled, actually accessible. An open-web RAG system would need this verification done live, at scale, for content the team has never seen, which is not feasible for an internship team and directly increases the "hallucination on hallucination" risk documented in the RAG literature (`10`) when retrieval itself surfaces low-quality or irrelevant material.
2. **Scope match.** The recommendation module (`09`) only needs to cover the specific course(s) used in your pilot — a handful of topics per course, not the entire engineering curriculum. A curated KB sized to the actual pilot scope is achievable in the timeframe; a general-purpose educational retrieval system is not, and would be solving a bigger problem than the one you have.
3. **Legal/attribution simplicity.** Curated OER and instructor-provided material come with clear, known licensing; scraped web content's copyright status is often unclear — a real, avoidable risk for a project that will be presented and potentially published.
4. **It's still a legitimate RAG system.** "Small and curated" doesn't mean "not real RAG" — it means the retrieval corpus is scoped appropriately to the task, which is good system design, not a shortcut. The systematic RAG-in-education survey reviewed in `10` covers exactly this pattern (retrieval from instructor-curated or institutional material) as a standard, well-evidenced approach, not a lesser one.

## 3. Mapping resources to weaknesses (the schema)

Each curated KB entry should carry:

```
resource_id
course_id                 -- which course this belongs to
topic_tags                -- e.g., ["arrays", "recursion"] for a DSA course
resource_type              -- lecture_notes | textbook_chapter | video | practice_set | nptel_module
title, source, url_or_location
difficulty_level            -- foundational | intermediate | advanced
```

The recommendation pipeline (`09`) matches a student's SHAP/counterfactual-identified weak factor to `course_id` + inferred `topic_tags` (coarse, course-level at minimum; sub-topic-level only if the team builds the small hand-curated topic breakdown described in `09` Section 4), and retrieves matching entries, sorted by `difficulty_level` appropriate to where the student currently stands (foundational resources for a student struggling broadly, more targeted intermediate resources for a student close to passing but weak in one specific area).

## 4. Build plan (scoped, not aspirational)

1. **Pick one or two pilot courses** — ideally one the mentor teaches or can get materials for easily (a real efficiency, not just convenience).
2. **Build a 20–40 entry KB for those courses**, drawing primarily from NPTEL modules mapped to the course's syllabus, plus any instructor-shared material.
3. **Manually verify every entry** — working link, correct topic tag, appropriate level.
4. **Expand only if time allows** — a working, well-curated 2-course KB is a stronger deliverable than a thin, unverified 10-course KB.

---
*Next: `19_IMPLEMENTATION_ROADMAP.md` for how all of this fits into an actual internship timeline.*

# 00 — Project Brief & Knowledge Base Index

**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics
**Context:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions, Undergraduate Internship, Team 44
**Mentor:** Dr. K. Viswavardhan Reddy, Associate Professor, Dept. of AIML, RVCE
**Document role:** This is the entry point to a 26-file research knowledge base. Read this file first, then follow the links below in roughly the order given — later files assume you've absorbed the dataset and literature picture built in files 02–06.

---

## 1. Why this knowledge base exists

The mentor's brief is deliberately open — a solid but generic ML pipeline (Logistic Regression → Random Forest → XGBoost → SHAP → dashboard) that would satisfy the letter of the assignment. The mentor also explicitly invites something better ("if you have a novel idea, feel free to mail it"), and the Boston CoE framing raises the bar further: this should look like a CoE project, not a course project.

This knowledge base exists to answer, with evidence rather than opinion, three questions before any code is written:

1. **What already exists?** (datasets, papers, commercial products)
2. **Where are the real, defensible gaps** — not invented novelty, but places where the standard pipeline is known to be weak?
3. **What can four undergraduates actually build, measure, and defend in one internship cycle?**

## 2. How to use this knowledge base

Each file is self-contained but cross-referenced. Files are numbered in the order the mentor's brief raised the topics. Every dataset, paper, or tool claim carries a source and URL; where something is our own reasoning rather than a cited fact, it's labeled as such. Nothing here is fabricated — where we could not verify a claim, we say so explicitly rather than guessing (see `25_RESEARCH_QUALITY_SELF_REVIEW.md` for an honest accounting of coverage limits).

**A note on scope.** "Do extensive web research" was taken seriously — this knowledge base is grounded in ~40 verified primary sources (dataset repositories, peer-reviewed papers, and official documentation), not blog posts. But a single research pass, however thorough, is not a substitute for a full systematic literature review. Treat the literature matrix in `04_LITERATURE_REVIEW.md` as a strong, honest starting point — enough to write a defensible proposal and get started — and keep pulling threads (Google Scholar, IEEE Xplore, ACM DL, which RVCE should provide access to) as the project matures, especially once you've picked a specific novelty direction from file 11.

## 3. File index

| # | File | What it covers |
|---|---|---|
| 00 | `00_PROJECT_BRIEF.md` | This file |
| 01 | `01_PROBLEM_DEFINITION.md` | Sharper problem statement, stakeholders, what "at risk" should mean, scope boundaries |
| 02 | `02_DATASET_LANDSCAPE.md` | Every realistic public dataset, tiered A/B/C, at a glance |
| 03 | `03_DATASET_DEEP_DIVE.md` | Full structured profiles per dataset + data strategy (public/institutional/hybrid) + proposed schema |
| 04 | `04_LITERATURE_REVIEW.md` | Literature matrix across all 12 requested sub-areas, with what to reproduce/improve |
| 05 | `05_EXISTING_SYSTEMS.md` | Course Signals, Civitas Learning, EAB Navigate/Starfish, Moodle/D2L analytics — strengths, weaknesses, positioning |
| 06 | `06_ML_MODEL_LANDSCAPE.md` | Full model ladder from Logistic Regression to FT-Transformer, with a reasoned recommendation |
| 07 | `07_EARLY_WARNING_SYSTEMS.md` | What "early warning" means in the literature, risk categorization, thresholds |
| 08 | `08_XAI_RESEARCH.md` | SHAP/LIME/TreeSHAP/counterfactuals, global vs. local vs. counterfactual explanation design |
| 09 | `09_RECOMMENDATION_SYSTEMS.md` | Beyond "low attendance → improve attendance": rule-based to knowledge-tracing to LLM-assisted |
| 10 | `10_LLM_GENAI_OPTIONS.md` | Critical evaluation of where an LLM genuinely helps vs. where it's decoration |
| 11 | `11_RESEARCH_GAPS_AND_NOVELTY.md` | **The core deliverable** — 11 ranked, evidence-backed novelty candidates |
| 12 | `12_DATA_LEAKAGE_AND_EVALUATION.md` | Leakage patterns specific to this problem, correct temporal experimental design |
| 13 | `13_FAIRNESS_PRIVACY_ETHICS.md` | DPDPA 2023/2025 (India), fairness metrics, positioning language, misuse risks |
| 14 | `14_EXPERIMENT_DESIGN.md` | Full experimental framework — splits, CV, tuning, the 8 staged experiments |
| 15 | `15_ABLATION_STUDIES.md` | What each ablation proves and why it's worth the compute |
| 16 | `16_SYSTEM_ARCHITECTURE.md` | Four architectures (baseline → research-grade → GenAI-enhanced), with tech choices justified |
| 17 | `17_WEB_PRODUCT_DESIGN.md` | Faculty vs. student dashboard — what's useful vs. decorative |
| 18 | `18_RESOURCE_RECOMMENDATION.md` | Realistic OER sources, curated KB vs. open-web RAG |
| 19 | `19_IMPLEMENTATION_ROADMAP.md` | Phase 0–9 roadmap with explicit dependencies |
| 20 | `20_TEAM_WORK_DIVISION.md` | 5 workstreams mapped to the mentor's suggested 4-member split |
| 21 | `21_PROJECT_PROPOSAL_MATERIAL.md` | Title options, problem statement drafts, objectives — raw material for the 1–2 page proposal |
| 22 | `22_MENTOR_QUESTIONS.md` | Specific questions to ask before implementation starts |
| 23 | `23_REFERENCE_LIBRARY.md` | Every source used across this knowledge base, organized and deduplicated |
| 24 | `24_INDUSTRY_AND_PRODUCT_STRATEGY.md` | Boston CoE angle — MVP, differentiation, deployment blockers, IP path |
| 25 | `25_RESEARCH_QUALITY_SELF_REVIEW.md` | Honest self-audit against the mentor's own checklist |

## 4. The five-minute summary, if you only read this file

1. **The baseline (LR/DT/RF/XGBoost/SVM + SHAP + dashboard) is a real, common EDM pipeline** — dozens of papers do exactly this on the same public datasets you'd use. It is not wrong, but it is not distinctive. See `06` and `04`.
2. **The most realistic public datasets are OULAD, the UCI Student Performance dataset, the UCI dropout dataset, and the xAPI/Kalboard360 dataset** — all free, all documented, all small enough for a laptop. None of them is Indian or looks exactly like RVCE's semester/IA structure. See `02` and `03`.
3. **The single most reproducible, well-documented mistake in this literature is data leakage** — the UCI Student Performance dataset's own documentation warns that its target (G3) is trivially predictable from G1/G2. A huge fraction of published "95% accuracy" results in this space are, on inspection, predicting a grade from an earlier grade. Avoiding this — and building a genuinely temporal, week-by-week early-warning formulation instead — is the single highest-leverage improvement available to you. See `12` and novelty candidate #1 in `11`.
4. **Explainability in this literature usually stops at global SHAP bar charts.** Counterfactual explanations ("what would need to change") and calibrated probabilities are well-established techniques that are rarely applied together in student-risk papers. See `08` and `11`.
5. **India-specific context matters and is under-addressed in the global literature**: the Digital Personal Data Protection Act, 2023 (DPDPA) and its 2025 Rules are now partially in force (from 14 November 2025, full effect by 13 May 2027), and its child-data provisions (Section 9: anyone under 18 is a "child," requiring verifiable parental consent, with tracking/behavioural-monitoring/profiling restrictions) are directly relevant to any system that profiles first-year undergraduates. This is a genuine, citable design constraint your proposal should name explicitly — see `13`.
6. **An LLM component is worth including only in a narrow, low-risk role**: turning already-computed SHAP output into a natural-language sentence, or generating study-plan text grounded in a small retrieved set of curated resources (RAG) — never as the risk predictor itself. See `10`.
7. **Recommended overall direction** (argued in full in `11`): keep the classical-ML core (Random Forest / XGBoost / LightGBM, calibrated), reformulate the problem as **temporal early warning** rather than final-grade prediction, add **counterfactual + calibrated SHAP explanations**, and layer a **grounded (RAG), LLM-written recommendation** on top. This is achievable by 4 undergraduates in one internship, is measurably different from the baseline, and is defensible as more than "artificial novelty."

## 5. What this knowledge base is *not*

It is not a literature review suitable for direct submission to a journal, not a legal opinion on DPDPA compliance, and not a substitute for your mentor's sign-off. It is the research your mentor asked you to do *before* writing the 1–2 page proposal he asked for — use `21_PROJECT_PROPOSAL_MATERIAL.md` to actually draft that proposal, and `22_MENTOR_QUESTIONS.md` before you send it.

# 02 — Dataset Landscape (Overview)

Full structured profiles (the format the brief requested: source, URL, size, features, target, etc.) are in `03_DATASET_DEEP_DIVE.md`. This file is the at-a-glance map — what exists, how it's tiered, and why.

## 1. Tiering logic

- **Tier A — highly useful:** free, documented, directly usable for a risk/dropout/performance classification task, realistic feature set, no access barrier.
- **Tier B — useful:** free and usable, but narrower in scope (single-domain, older, or missing a feature category you'll want, like attendance).
- **Tier C — supplementary:** useful for a specific sub-task (knowledge tracing, ablation, a secondary experiment) rather than as your primary training set.

## 2. Tier A — Primary candidates

| Dataset | Students / rows | Features | Target | Why it's Tier A |
|---|---|---|---|---|
| **UCI: Predict Students' Dropout and Academic Success** (Realinho et al., 2021) | 4,424 | 36, no missing values | 3-class: Dropout / Enrolled / Graduate | Closest publicly available analogue to an actual institutional risk system: built explicitly to flag at-risk students for a tutoring team. Clean, no missing data, CC BY 4.0. |
| **Open University Learning Analytics Dataset (OULAD)** (Kuzilek, Hlosta & Zdrahal, 2017) | 32,593 students, 22 course presentations, 7 modules | Demographics + assessment scores + day-by-day VLE clickstream (10M+ interaction records) | Final result: Pass / Fail / Withdraw / Distinction | The only dataset here with genuine **daily time-series** behavioural data — the one that actually supports a real temporal/weekly early-warning formulation (see novelty candidate #1 in `11`). CC-BY 4.0. |
| **UCI: Student Performance** (Cortez & Silva, 2008) | 395 (Math) + 649 (Portuguese) | 30–33 features: demographic, social, school-related | G3 final grade (0–20), regression or discretized classification | The most-used benchmark in this literature — good for comparability with prior work, and its own documentation is the cleanest real-world illustration of data leakage (G3 correlates strongly with G1/G2) available anywhere. CC BY 4.0. |
| **xAPI-Edu-Data / "Students' Academic Performance Dataset"** (Amrieh, Hamtini & Aljarah, 2015/2016) | 480 | 16: demographic, academic, and — notably — **behavioral** (raised-hands, resources-visited, discussion participation, absence days) | 3-class: Low / Medium / High | Smallest and simplest, but its "behavioral features" category is conceptually the closest public analogue to LMS-engagement signals you might get from RVCE's own systems. Good for a fast first pipeline / EDA warm-up. |

## 3. Tier B — Useful, narrower scope

| Dataset | What it offers | Limitation |
|---|---|---|
| **ASSISTments** (various releases, e.g. via the ASSISTments datamining site) | Fine-grained problem-level correctness logs, widely used for knowledge tracing | Built for math-tutoring-system knowledge tracing, not general course performance; heavier preprocessing |
| **KDD Cup 2010 (Educational Data Mining Challenge)**, hosted by PSLC DataShop | Large-scale ITS interaction logs | Framed as a competition dataset for step-level correctness prediction, not course-level risk |
| **Educational Process Mining (EPM) dataset**, UCI | Session logs from a digital-electronics simulation environment | Single course, simulation-specific, small population |
| **HarvardX–MITx / Canvas Network MOOC datasets** (Harvard Dataverse) | De-identified MOOC engagement + outcome data at scale | MOOC context (self-paced, open enrollment) differs structurally from a credit-bearing engineering degree — usable for methodology transfer, not a great fit as primary data |
| **Higher-education dropout studies using private institutional data** (e.g., Berens et al., 2019, German universities) | Methodology and feature-engineering ideas | Data itself is not public — useful only as a literature reference (see `04`) |

## 4. Tier C — Supplementary / ablation-only

| Dataset | Use case |
|---|---|
| **NAEP Data Mining Competition dataset** | Secondary benchmark if you want a robustness check outside your primary datasets |
| **Learn Moodle / GISMO-style LMS logs** (research.moodle.net) | If RVCE later moves to Moodle-based delivery, useful as a schema reference |
| **India-specific single-institution studies** (see below) | Feature-list inspiration only — not downloadable, reusable data |

## 5. The India gap (read this before assuming you can find an "Indian OULAD")

We searched specifically for public, RVCE-comparable Indian datasets and did not find one. What exists instead is a large number of single-institution studies that *collect their own* small, private datasets and do not release them — e.g., a Tamil Nadu engineering-college study with ~500 students (Vellingiri & prior work cited in that paper's literature review), a South Indian technical-institution study built from a 98-attribute Google Form survey of 85 students, and similar. This is a genuine, citable finding, not an absence of effort: **Indian institutional data for this problem is almost never public**, which is exactly why the "hybrid" strategy in `03_DATASET_DEEP_DIVE.md` (public dataset for methodology + a request for a small anonymized RVCE extract) is the realistic path, rather than hoping to find an off-the-shelf Indian equivalent of OULAD.

## 6. What none of the Tier A datasets give you (and why that matters for your novelty claim)

- **None of them are Indian**, none use the semester + 2 internal-assessments + end-sem structure RVCE actually uses, and none map to AICTE/VTU-style credit and CGPA rules. This is a legitimate domain-shift point (see `03`, `11` candidate #6).
- **Only OULAD has genuine day-level temporal granularity.** The other three are essentially single-snapshot tables (some with two checkpoints, in the dropout dataset's case). If your novelty direction depends on true week-by-week modeling, OULAD is close to mandatory as your primary dataset, with the others used for cross-dataset generalization checks.
- **None of them include free-text data** (no essays, no forum posts), which rules out NLP-heavy approaches unless you build a synthetic text layer yourself — a reason to be skeptical of any "sentiment analysis of student forum posts" feature suggestion you might see in older papers; it doesn't map cleanly to what you can get.

---
*Next: `03_DATASET_DEEP_DIVE.md` for full structured profiles and the recommended data schema.*

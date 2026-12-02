# 03 — Dataset Deep Dive & Data Strategy

## Part 1 — Structured profiles (Tier A datasets)

### Dataset 1: Predict Students' Dropout and Academic Success

- **Source:** Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021), Instituto Politécnico de Portalegre, Portugal.
- **URL:** https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success
- **License/access:** CC BY 4.0. Directly downloadable (520.7 KB CSV) or via `pip install ucimlrepo` → `fetch_ucirepo(id=697)`. DOI: 10.24432/C5MC89.
- **Size:** 4,424 rows (students), one row per student.
- **Number of features:** 36, zero missing values (the creators state they performed rigorous preprocessing before release).
- **Feature categories:** Enrollment-time academic path (application mode/order, course, prior qualification + grade), demographics (marital status, nationality, special needs, displaced status), socio-economic (parents' qualification & occupation, scholarship holder, tuition fees up to date, debtor status), macroeconomic (unemployment rate, inflation, GDP at enrollment), and **end-of-1st-and-2nd-semester academic performance** (units credited/enrolled/evaluated/approved, grade, units without evaluation).
- **Target variable:** `Target` — 3-class: Dropout / Enrolled / Graduate.
- **Classification/regression:** Multi-class classification (imbalanced — the creators flag this explicitly as a "keyword" for the dataset).
- **Time dimension:** Two checkpoints (end of semester 1, end of semester 2) plus static enrollment-time data — not a full time series, but genuinely two-point-in-time, which is enough for a basic temporal-leakage-safe design (train on semester-1-available features only, evaluate whether semester-2 features add value).
- **Missing values:** None (already cleaned).
- **Class imbalance:** Present and explicitly flagged by the creators (a listed keyword is "Imbalanced classes").
- **Sensitive/private attributes:** Gender, nationality, marital status, "educational special needs," displaced status, debtor/scholarship status — several of these are natural candidates for the fairness audit in `13_FAIRNESS_PRIVACY_ETHICS.md`.
- **Data format:** Single CSV.
- **Downloadable:** Yes, directly.
- **Legally/reasonably usable for an academic project:** Yes — CC BY 4.0 with attribution.
- **Can it be combined with another dataset?** Not row-joinable with the others (different students, different institutions), but usable for a **cross-dataset generalization experiment** (train on one, test feature-transfer on another) — see ablation study in `15`.
- **Realism vs. actual RVCE data:** Structurally the closest of the four — it already separates "known at enrollment" from "known after semester 1/2," which mirrors an internal-assessment structure reasonably well, even though the specific fields (Portuguese course codes, EU macroeconomic indicators) won't transfer.
- **Potential ML tasks:** 3-class risk classification; can be collapsed to binary (Dropout vs. not) for a simpler headline metric.
- **Potential limitations:** Only 2 checkpoints, not weekly; European higher-ed structure; the "Enrolled" class (still enrolled, outcome not yet known) is awkward to interpret as a risk label and needs an explicit modeling decision (treat as censored/right-truncated, or exclude, or treat as its own class — discuss in `12`).
- **Introductory paper:** Martins, M.V., Tolledo, D., Machado, J., Baptista, L.M.T., & Realinho, V. (2021). "Early prediction of student's performance in higher education: a case study." *Trends and Applications in Information Systems and Technologies*, Advances in Intelligent Systems and Computing, Springer. DOI: 10.1007/978-3-030-72657-7_16. A companion data-descriptor paper is also available: Martins et al. (2022), *Data*, 7(11), 146, DOI: 10.3390/data7110146.

---

### Dataset 2: Open University Learning Analytics Dataset (OULAD)

- **Source:** Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017), Knowledge Media Institute, The Open University, UK.
- **URL:** https://analyse.kmi.open.ac.uk/open_dataset (official) — also mirrored at UCI (https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset) and Kaggle.
- **License/access:** CC-BY 4.0, anonymized using k-anonymity and l-diversity before release.
- **Size:** 32,593 students across 22 course presentations of 7 modules; more than 10 million VLE interaction records.
- **Number of features:** Spread across 7 relational CSV tables (`studentInfo`, `studentRegistration`, `studentAssessment`, `studentVle`, `courses`, `assessments`, `vle`) rather than one flat file — expect real ETL work (confirmed as necessary by multiple independent re-implementations, e.g. the `ouladFormat` R package, Howard 2024/2025, arXiv:2501.08366).
- **Feature categories:** Demographics (`studentInfo`), registration/withdrawal dates, per-assessment scores and submission dates, and **daily click counts per VLE resource per student** — this last table is what makes OULAD unique among the four.
- **Target variable:** `final_result` — Pass / Fail / Withdrawn / Distinction (studentInfo table); commonly binarized to "at risk" = Withdrawn or Fail vs. "not at risk" = Pass or Distinction (this exact binarization is used in a Dec-2025 arXiv paper on OULAD early-warning systems — see `04`).
- **Classification/regression:** Multi-class or binarized classification; also supports genuine time-series/sequence modeling given daily clicks.
- **Time dimension:** True daily granularity across a ~269–273 day course duration — the only Tier-A dataset that actually supports a "predict using only data available through week N" experiment without approximation.
- **Missing values:** Some (e.g., imputed/missing demographic fields in a minority of rows; final-exam scores absent for withdrawn students by construction — itself a leakage trap to be careful of).
- **Class imbalance:** Present (Distinction is a minority class; Withdrawn/Fail vs Pass is roughly comparable in scale depending on module).
- **Sensitive/private attributes:** Gender, age band, disability flag, IMD band (a UK deprivation-index proxy for socio-economic status), region.
- **Data format:** 7 linked CSVs, documented schema.
- **Downloadable:** Yes, freely, from the official OU site or mirrors.
- **Legally/reasonably usable:** Yes — this is the standard benchmark dataset in the learning-analytics field precisely because of its open license.
- **Can it be combined with another dataset?** Not row-joinable with the others; its clickstream structure is, however, the best template for what an RVCE LMS export *should* look like if you request one (see schema below).
- **Realism vs. actual RVCE data:** Distance-learning/MOOC-adjacent context (the OU is the UK's largest distance-learning university), which differs from RVCE's in-person engineering program — treat click-level behavioral patterns as illustrative of *methodology*, not as literally transferable numbers.
- **Potential ML tasks:** Temporal early-warning classification at arbitrary checkpoints; sequence models (LSTM/GRU) on the click stream as an *optional experimental* extension; survival analysis on withdrawal as time-to-event.
- **Potential limitations:** UK distance-education context; heavier preprocessing burden; clickstream volume can be unwieldy on a laptop without down-sampling or aggregation (weekly click totals per resource type is the standard aggregation used in practice).

---

### Dataset 3: UCI Student Performance Dataset

- **Source:** Cortez, P., & Silva, A. (2008), Using Data Mining to Predict Secondary School Student Performance, FUBUTEC 2008.
- **URL:** https://archive.ics.uci.edu/dataset/320/student+performance
- **License/access:** CC BY 4.0. `fetch_ucirepo(id=320)`. DOI: 10.24432/C5TG7T.
- **Size:** 395 students (Mathematics) + 649 students (Portuguese) — two separate files, some students overlap across both but are not pre-linked.
- **Number of features:** 30–33 depending on how binary/categorical encodings are counted (school, sex, age, address, family size, parents' cohabitation status/education/jobs, study time, failures, extra support, internet access, romantic relationship, family relationship quality, free time, going out, alcohol use, health, absences).
- **Feature categories:** Demographic, family/social, and school-related — deliberately **no behavioral/LMS data** (predates widespread LMS adoption).
- **Target variable:** G1, G2, G3 — period grades (0–20 scale); G3 is final grade.
- **Classification/regression:** Both supported; the original paper frames it as binary pass/fail, 5-level, and regression tasks.
- **Time dimension:** Three ordered grade checkpoints (G1 → G2 → G3) within one academic year — good for a small-scale leakage demonstration, not for fine-grained temporal modeling.
- **Missing values:** None reported.
- **Class imbalance:** Present if binarized at G3 ≥ 10 (documented imbalance ratios of roughly 1:2 for Math and 1:5 for Portuguese in downstream fairness-dataset surveys — see `04`).
- **Sensitive/private attributes:** Sex, address type (urban/rural), family structure — used explicitly as a fairness-audit dataset in multiple algorithmic-fairness papers (e.g., causal-fairness work using this exact dataset, arXiv:2401.10632).
- **Data format:** Two CSVs (`student-mat.csv`, `student-por.csv`).
- **Downloadable:** Yes.
- **Legally/reasonably usable:** Yes.
- **Can it be combined with another dataset?** The Math and Portuguese files can be merged on shared demographic fields for students present in both (a known technique in follow-on papers), but this is optional.
- **Realism vs. actual RVCE data:** Low realism as a direct proxy (Portuguese secondary school, not Indian undergraduate engineering) but very high value as a **methodology/benchmark and leakage-teaching dataset** — the dataset's own UCI documentation explicitly warns: *"the target attribute G3 has a strong correlation with attributes G2 and G1... this occurs because G3 is the final year grade, while G1 and G2 correspond to the 1st and 2nd period grades."* Treat this warning as a mandatory reading before your team writes a single line of preprocessing code — see `12`.
- **Potential ML tasks:** A fast, well-understood first pipeline for onboarding new team members onto the codebase; a clean testbed for demonstrating the leakage effect quantitatively (train with vs. without G1/G2 and show the accuracy gap).
- **Potential limitations:** Small N; secondary-school, non-Indian context; grading scale (0–20) needs explicit translation if you ever compare against a CGPA-based target.

---

### Dataset 4: xAPI-Edu-Data ("Students' Academic Performance Dataset")

- **Source:** Amrieh, E.A., Hamtini, T., & Aljarah, I. (2015, 2016), University of Jordan.
- **URL:** https://www.kaggle.com/datasets/aljarah/xAPI-Edu-Data
- **License/access:** Free on Kaggle; citation requested (Amrieh, Hamtini & Aljarah, 2016, *International Journal of Database Theory and Application*, 9(8), 119–136).
- **Size:** 480 students, collected across two educational semesters from the Kalboard 360 LMS.
- **Number of features:** 16.
- **Feature categories:** Demographic (gender, nationality, place of birth, grade level, section, topic, semester), parent-related (relation, parent survey participation, parent school satisfaction), and — the dataset's distinguishing contribution — **behavioral features** captured via the Experience API (xAPI) standard: `raisedhands`, `VisITedResources`, `AnnouncementsView`, `Discussion`.
- **Target variable:** `Class` — Low (0–69) / Medium (70–89) / High (90–100).
- **Classification/regression:** Multi-class classification.
- **Time dimension:** Two semesters, coarse-grained (not daily).
- **Missing values:** None reported in standard distributions.
- **Class imbalance:** Mild, present.
- **Sensitive/private attributes:** Nationality, place of birth, gender.
- **Data format:** Single CSV.
- **Downloadable:** Yes.
- **Legally/reasonably usable:** Yes, with citation.
- **Can it be combined with another dataset?** Not directly joinable; useful standalone or as a second opinion on feature importance patterns.
- **Realism vs. actual RVCE data:** The behavioral-feature *category* (engagement signals from an LMS) is the single most transferable *concept* here even though the K-12 Jordanian context itself is not comparable — this is your best public analogue for "what if RVCE gave us Moodle/Google Classroom activity logs."
- **Potential ML tasks:** Fast baseline; ablation showing behavioral features' contribution to accuracy (the original paper reports up to a 29% classification-accuracy improvement from adding behavioral features over demographic/academic features alone — a citable, reproducible ablation target).
- **Potential limitations:** Small N (480); K-12, not higher-ed; features like "raised hands" don't map literally to a university LMS.

## Part 2 — Other public EDM/LA datasets worth knowing about (Tier B/C, catalogued for completeness)

Compiled primarily from the dataset table in Romero & Ventura's 2024 survey update (arXiv:2402.07956), cross-checked against original sources:

| Dataset | URL | One-line description |
|---|---|---|
| ASSISTments Competition Dataset | sites.google.com/view/assistmentsdatamining/home | Longitudinal math-tutoring interaction logs; the standard knowledge-tracing benchmark |
| Canvas Network Dataset | Harvard Dataverse, DOI 10.7910/DVN/1XORAL | De-identified open-course data, Jan 2014–Sep 2015 |
| PSLC DataShop | pslcdatashop.web.cmu.edu | Central ITS-research data repository + analysis tools (Koedinger et al., 2010) |
| Educational Process Mining (EPM) | archive.ics.uci.edu (UCI) | Session logs from a digital-electronics simulation environment |
| HarvardX–MITx Dataset | Harvard Dataverse, DOI 10.7910/DVN/26147 | First-year MOOC data from edX |
| KDD Cup 2010 Dataset | pslcdatashop.web.cmu.edu/KDDCup | ITS step-level correctness prediction challenge |
| Learn Moodle Dataset | research.moodle.net/158 | Anonymized Moodle MOOC data |
| MOOC-Ed Dataset | Harvard Dataverse, DOI 10.7910/DVN/ZZH3UB | Learner communications in an educators' MOOC |
| NAEP Data Mining Competition 2019 | sites.google.com/view/dataminingcompetition2019 | Test-taking process/log data |

None of these is a better primary choice than the four Tier-A datasets for a course/CGPA-style risk-prediction project, but ASSISTments and DataShop are the right references if your team decides to pursue the knowledge-tracing-informed recommendation direction (novelty candidate #8 in `11`).

## Part 3 — Data strategy: Public vs. Institutional vs. Hybrid

| | **A. Public only** | **B. Institutional only** | **C. Hybrid** |
|---|---|---|---|
| **Advantages** | No approval delay; immediately reproducible; comparable to published baselines; zero privacy risk | Directly relevant to RVCE; motivates the mentor; real stakes | Best of both — public data for methodology + leakage-safe pipeline development while institutional approval is pending; institutional data for the "does it generalize" story |
| **Disadvantages** | Not Indian, not RVCE-shaped; risk of "just another Kaggle notebook" perception | Approval/IRB-equivalent delay; small N for one department/batch; cannot be published or shared without anonymization; team blocked if data never arrives | More moving parts to manage; requires early mentor conversation |
| **Data leakage** | Well-documented, easy to guard against (see `12`) | Higher risk if the team isn't careful with what "already known" means in a real semester timeline | Same guardrails as institutional, applied consistently to both sources |
| **Privacy/ethics** | None — already anonymized and released for research | Real: needs explicit anonymization, minimal necessary fields, and DPDPA-aware handling (`13`) | Same as institutional, scoped to whatever slice you actually request |
| **Reproducibility** | Fully reproducible by anyone, including evaluators | Not reproducible outside RVCE — a limitation to state honestly, not hide | Public part reproducible; institutional part described but not re-releasable |
| **Generalization / domain shift** | Unknown how well it transfers to RVCE — this is itself an interesting, honestly-reportable limitation | Perfect fit to RVCE by construction, but unknown how well it'd transfer to *other* institutions | Lets you explicitly measure domain shift (train on public, evaluate feature-importance and calibration drift on institutional, or vice versa) — this is itself novelty candidate #6 in `11` |

**Recommendation: Hybrid, sequenced.** Start immediately on Tier-A public datasets (no approval needed, work starts Phase 1 — see `19`) to build and validate the full pipeline. In parallel, have the mentor conversation about a small, anonymized RVCE extract (one department, one or two semesters) using the schema below, framed explicitly as low-risk because it mirrors the same feature categories already validated on public data. If institutional data doesn't arrive in time, the project is still complete and defensible on public data alone — nothing is blocked on it. If it does arrive, it becomes the strongest part of the final report (a genuine generalization experiment, not just a benchmark replication).

## Part 4 — Proposed data schema (for the institutional-data request, if pursued)

This schema is **derived from what the literature actually uses** (the feature categories common to all four Tier-A datasets, filtered for what's both requestable and low-sensitivity), not invented from scratch:

```
student_id            -- pseudonymous, never real roll number in any working file
department, batch_year, semester
attendance_percentage         -- per-course, per-checkpoint
internal_assessment_1, internal_assessment_2   -- per-course marks
assignment_completion_pct
previous_semester_sgpa        -- prior-checkpoint academic history (leakage-safe: known before current semester)
current_backlog_count
course_id, course_credits
lms_engagement_score          -- if available: login frequency / resource views per week (aggregated, not raw clickstream)
checkpoint_week                -- which point in the semester this row represents (critical for the temporal design in `12`)
outcome_label                  -- constructed post hoc for training only: pass/fail/backlog at semester end
```

Deliberately **excluded** from the request: name, roll number, photo, category/religion/caste fields, exact date of birth, family income, address — none of these are needed for the modeling task, and DPDPA's data-minimization expectation (`13`) argues for not requesting them even if offered. `sex`/`gender` is kept only if a fairness audit is explicitly planned and the mentor agrees; otherwise it should also be dropped, since collecting a sensitive attribute "just in case" is a privacy cost without a plan to use it responsibly.

---
*Next: `04_LITERATURE_REVIEW.md` for the papers that use these datasets and what they found.*

"""Text of the Review 2 internship report, as blocks the builder lays out.

Every number in Chapter 3 is read from artifacts/review2/numbers.json. A fact that could not be
checked carries "[VERIFY]" (highlighted in the document) for the student to confirm or correct.

Block kinds: ("chapter", number, title) ("h2", text) ("h3", text) ("p", text) ("bullets", [text])
("table", caption, header, rows, widths_cm) ("figure", path, caption, width_cm) ("note", text)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
N: dict[str, Any] = json.loads((ROOT / "artifacts" / "review2" / "numbers.json").read_text(encoding="utf-8"))
FIG = ROOT / "artifacts" / "review2" / "figures"

TITLE = "AI Based Student Performance Prediction and Early Intervention Using Academic and Wellbeing Student Data"
STUDENT, USN = "Tarun R", "1RV23CS271"
CP_DAY = {"week_4": 28, "week_8": 56, "week_12": 84}
MODEL = {"logistic_regression": "logistic regression", "random_forest": "random forest", "xgboost": "XGBoost",
         "lightgbm": "LightGBM"}


def pct(x: float | None, d: int = 0) -> str:
    return "n/a" if x is None else f"{x * 100:.{d}f}%"


def f3(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.3f}"


# ----------------------------------------------------------------------------- front matter
ACKNOWLEDGEMENT = [
    "I thank the RVCE–Boston Centre of Excellence in AI Research and Business Solutions for the opportunity to "
    "carry out this internship, and my internship mentors, Dr. K. Viswavardhan Reddy and Dr. Narasimha Swamy, "
    "Department of Artificial Intelligence and Machine Learning, for their guidance on the problem and the data.",
    "I am grateful to my guide, Prof. Mekhala Vinod Purohit, and to Dr. Azra Nasreen, Department of Computer Science "
    "and Engineering, for their evaluation and feedback at Review 1, which shaped the direction of the second phase.",
    "I thank the Head of the Department of Computer Science and Engineering and the Principal of RV College of "
    "Engineering for the facilities and support provided, and my teammates from the first phase for the shared "
    "groundwork on the dataset.",
    "Finally, I thank the Open University for publishing the Open University Learning Analytics Dataset, which made "
    "this work possible without using any real student's personal data.",
]


def executive_summary() -> list[str]:
    s8 = N["served_models"]["week_8"]
    return [
        "Universities usually notice a struggling student only after marks have already fallen. This internship built "
        "a working system that flags students early, explains why, invites the student to a short supportive "
        "check-in, and gives the mentor a grounded report to plan the next step. The flow is: flag early, explain "
        "why, talk to understand, plan with a human.",
        "A calibrated model trained on the public Open University Learning Analytics Dataset (OULAD) estimates each "
        "student's chance of failing or withdrawing at day 28, 56 and 84 of a course. Across 144 experiments the four "
        "model families (logistic regression, random forest, XGBoost, LightGBM) performed within a few hundredths of "
        "each other, so the simplest adequate model was served. The served models use no demographic inputs; at day 56 "
        f"the model reaches a PR-AUC of {f3(s8['pr_auc'])} on {s8['test_rows']:,} students from a later year it never "
        f"saw, and finds {pct(s8['recall'])} of the students who went on to fail or withdraw. A pooled fairness audit "
        "showed that false-alarm rates still differ between groups, most of all by gender, and this is reported "
        "openly in the application.",
        "A small local language model (qwen2.5 1.5B, run with Ollama on a laptop CPU) conducts the check-in by text "
        "or voice. It never sets the risk estimate, check-in answers never feed the risk score, crisis language stops "
        "the conversation and alerts the mentor, and every quote in the mentor's report is checked word for word "
        "against the transcript. The student reads their summary first and decides whether to share it.",
        "The system was evaluated with simulated students and measured for time, memory and estimated energy on the "
        "laptop. The whole stack runs on a CPU-only machine with 8 GB of memory; no GPU or paid cloud service is "
        "required, and cloud speech or language providers are optional.",
    ]


# ----------------------------------------------------------------------------- chapter 1
def chapter1() -> list[tuple]:
    return [
        ("chapter", 1, "Profile of the Organization"),
        ("p", "The internship was carried out at the RVCE–Boston Centre of Excellence in AI Research and Business "
              "Solutions, an industry–academia centre at RV College of Engineering (RVCE), Bengaluru, hosted by the "
              "Department of Artificial Intelligence and Machine Learning [VERIFY]. RVCE's website lists the centre "
              "alongside a Boston–RVCE certification course in Data Science. The centre was set up in 2022 by RVCE "
              "and Boston Limited, a United Kingdom technology company founded in 1992 in London, through its Indian "
              "arm, Boston India Pvt. Ltd. [VERIFY]. The public pages describing the centre were moved during a "
              "redesign of the RVCE website and could not be re-read in December 2026, so the facts in this chapter "
              "are marked for confirmation with the centre's coordinator."),
        ("h2", "1.1 Organizational Structure"),
        ("p", "The centre operates within RVCE's academic structure. It is anchored in the Department of Artificial "
              "Intelligence and Machine Learning, whose Head of Department is listed as the contact for the Boston–RVCE "
              "certification course [VERIFY: name and title]. Faculty members of the department mentor interns and "
              "project teams; for this internship the mentors were Dr. K. Viswavardhan Reddy and Dr. Narasimha Swamy, "
              "Associate Professors in the department. On the industry side, Boston India provides training content, "
              "certification and hardware or platform expertise [VERIFY]. Interns work in project teams under a "
              "faculty mentor and report progress at periodic reviews conducted by their home department."),
        ("h2", "1.2 Products"),
        ("p", "The centre is an academic unit rather than a product company, so its outputs are research prototypes, "
              "course material and student projects rather than commercial products [VERIFY]. Boston Limited, the "
              "industry partner, designs and supplies high-performance computing, storage and AI server systems "
              "[VERIFY]. The project built during this internship, an early-warning and check-in application for "
              "student support, is an example of the prototypes produced at the centre."),
        ("h2", "1.3 Services"),
        ("bullets", [
            "Industry-certified internships for engineering students, with modules such as predictive analytics "
            "(for example customer-churn prediction) and AI for logistics and operations (for example inventory "
            "forecasting) [VERIFY].",
            "The Boston–RVCE career-oriented certification course in Data Science [VERIFY].",
            "Training in AI and machine learning, guest lectures and workshops with industry speakers [VERIFY].",
            "Support for setting up AI laboratories and enabling student and faculty projects, as offered by Boston's "
            "training academy to its centres of excellence [VERIFY].",
        ]),
        ("h2", "1.4 Business Partners"),
        ("p", "The principal partner is Boston Limited (United Kingdom) and its subsidiary Boston India Pvt. Ltd. "
              "[VERIFY]. Boston's training academy lists RVCE among its centres of excellence. RVCE also runs other "
              "industry centres of excellence on campus, but those are separate units and are not described here."),
        ("h2", "1.5 Financials"),
        ("p", "The centre's budget, funding split between RVCE and Boston, and any revenue from certification courses "
              "are not published. [VERIFY: obtain from the centre coordinator, or state that the figures are "
              "confidential.] The internship itself carried no stipend or cost to the student [VERIFY]."),
        ("h2", "1.6 Manpower"),
        ("p", "The centre is staffed by faculty of the Department of Artificial Intelligence and Machine Learning, "
              "supported by Boston India's training staff, with student interns from several RVCE departments working "
              "in project teams. [VERIFY: number of faculty coordinators and interns in the 2026 summer batch.] In the "
              "first phase of this internship the project was carried out by a team of four students (Team 44); the "
              "second phase, described in Chapter 3, was carried out by the author alone."),
        ("h2", "1.7 Societal Concerns"),
        ("p", "Projects at the centre are expected to address real problems with responsible AI. This project works in "
              "education and student wellbeing, where the main societal concerns are privacy, fairness and the risk of "
              "harm from automated judgements. The design responds to each: only a public, anonymised research dataset "
              "is used; the model's estimate is never shown to the student and never decides anything on its own; "
              "false-alarm gaps between groups are measured and published inside the application; wellbeing answers "
              "never change the risk score; and crisis language always hands over to a person and to the Government "
              "of India's Tele-MANAS helpline."),
        ("h2", "1.8 Professional Practices"),
        ("bullets", [
            "Version control with Git, with every change committed with a message explaining why.",
            "Automated tests (pytest) for the data pipeline, models, check-in engine, application programming "
            "interface and evaluation harness, run before each commit.",
            "Written project rules (no information from after a checkpoint, splits grouped by student, calibrated "
            "probabilities only, an LLM never assigns risk) enforced in code and tests.",
            "A single source of numbers (numbers.json) built by script, so every figure in this report and the slides "
            "can be traced to the code that produced it.",
            "Secrets kept in an ignored .env file and never printed or committed; cloud providers are opt-in and only "
            "ever receive synthetic text.",
        ]),
    ]


# ----------------------------------------------------------------------------- chapter 2
def chapter2() -> list[tuple]:
    return [
        ("chapter", 2, "Activities of the Department"),
        ("p", "The Department of Artificial Intelligence and Machine Learning at RVCE, which hosts the centre, offers "
              "undergraduate engineering programmes in AI and ML and carries out applied research and industry "
              "collaboration [VERIFY]. The activities relevant to this internship are summarised below."),
        ("h3", "Research and Projects"),
        ("p", "The centre's stated focus is applied AI and ML research, industry-oriented training and business "
              "solutions, with interest areas including predictive analytics, data science, deep learning and "
              "explainable AI [VERIFY]. Student projects are mentored by department faculty and reviewed periodically. "
              "Educational data mining, the area of this project, combines predictive analytics with explainable AI and "
              "responsible use of personal data."),
        ("h3", "Training and Certification"),
        ("p", "With Boston India, the department runs a career-oriented certification course in Data Science and "
              "industry-certified internship modules [VERIFY]. Guest lectures by industry speakers on AI in industry "
              "have been organised for students [VERIFY]."),
        ("h3", "Internship Process"),
        ("p", "Interns are assigned a problem and a faculty mentor, work in teams for twelve weeks (7 September to "
              "6 December 2026 for this batch), and present their work at two reviews before a panel from their home "
              "department: Review 1 on 16 October 2026 and Review 2 on 10 December 2026. The second review assesses "
              "resource management, environmental and sustainability considerations, presentation and the written "
              "report."),
    ]


# ----------------------------------------------------------------------------- chapter 3
def _week_table() -> tuple:
    rows = [
        ["1–2 (7–20 Sep)", "Problem study; literature on learning analytics and dropout prediction; obtained and "
                           "audited the seven OULAD tables [VERIFY dates]."],
        ["3–4 (21 Sep–4 Oct)", "Point-in-time feature pipeline for day 28, 56 and 84; leakage tests; feature "
                               "ladders A–D [VERIFY dates]."],
        ["5–6 (5–18 Oct)", "144-run experiment matrix on Google Colab (grouped cross-validation, persistent cohort, "
                           "2013→2014 holdout); Review 1 on 16 October."],
        ["7–10 (19 Oct–15 Nov)", "Consolidated results; identified problems in the first-phase prototype "
                                 "(non-OULAD numbers, fold-0 fairness) [VERIFY dates]."],
        ["11 (16–29 Nov)", "Planning the corrected design for Review 2; archived the old prototype [VERIFY dates]."],
        ["12 (30 Nov–6 Dec)", "Rebuilt the system: pooled fairness re-audit, no-demographics models, served "
                              "artefacts with model cards, SHAP and what-if, check-in engine with safety and grounding, "
                              "speech-to-text, FastAPI and React application, simulated-student evaluation, resource "
                              "measurement."],
    ]
    return ("table", "Table 3.1: Tasks performed week by week", ["Week", "Tasks"], rows, [4.0, 12.0])


def chapter3() -> list[tuple]:
    d, r, s, ev, res = (N["dataset"], N["research"], N["served_models"], N["checkin_evaluation"], N["resources"])
    pa, pc = r["phases"]["a"], r["phases"]["c"]
    abl = pa["ablation_mean_pr_auc_over_models"]
    blocks: list[tuple] = [
        ("chapter", 3, "Tasks Performed"),
        ("h2", "3.1 Summary of the tasks performed during the internship"),
        ("p", "The internship ran in two phases. The first phase built the research foundation on OULAD and was "
              "presented at Review 1. In the second phase the work was audited, the parts that did not hold up were "
              "archived, and a complete, tested system was built around the corrected findings. Table 3.1 lists the "
              "tasks by week."),
        _week_table(),
        ("h2", "3.2 Problem and Corrected Scope"),
        ("p", "Academic monitoring is usually based on marks and attendance, so a student is often identified only after "
              "performance has fallen. Academic signals and how a student is actually doing are seen separately, and a "
              "bare risk score is hard to act on. The Review 1 proposal described two engines, an academic model and a "
              "conversational assessment, joined in one student view."),
        ("p", "An audit at the start of the second phase found that the first prototype trained a model on a different "
              "dataset (Portuguese secondary-school data) at start-up, that the two engines did not connect, that there "
              "was no wellbeing data to train on, and that the fairness audit used only one cross-validation fold. "
              "The registered title was kept and its terms were given honest definitions:"),
        ("bullets", [
            "Performance prediction: a calibrated estimate of not completing the course (fail or withdraw), made at "
            "11%, 22% and 33% of a course (days 28, 56 and 84 of a 234–269-day OULAD presentation).",
            "Early intervention: the estimate only prioritises a supportive human check-in; it decides nothing.",
            "Wellbeing data: what the student chooses to say in the check-in. It is self-reported, never scored, "
            "never fed into the risk model, and shared with the mentor only if the student agrees (except a safety "
            "stop).",
        ]),
        ("figure", FIG / "fig_system_flow.png", "Figure 3.1: System flow – flag early, explain why, talk to understand, plan with a human", 15),
        ("h2", "3.3 Data and Feature Pipeline"),
        ("p", f"OULAD contains 32,593 student–module registrations from 22 course presentations in 2013 and 2014, with "
              f"10.6 million rows of virtual-learning-environment (VLE) click records. For each checkpoint the pipeline "
              f"builds one row per student and course using only events on or before the cutoff day, and drops students "
              f"who had already withdrawn. This gives {d['week_4']['rows']:,}, {d['week_8']['rows']:,} and "
              f"{d['week_12']['rows']:,} rows at days 28, 56 and 84. The target is Fail or Withdrawn, with a base rate "
              f"of {pct(d['week_4']['base_rate'])} to {pct(d['week_12']['base_rate'])}. The 453 MB click log is streamed "
              f"in chunks so the pipeline runs within 8 GB of memory."),
        ("p", "Features are grouped into four ladders: A, the static profile (prior attempts, credits, education, "
              "registration timing, demographics); B, A plus assessment history; C, A plus VLE activity; and D, all of "
              "them. Assessment scores are assumed to be known on the submission day, which is optimistic for real "
              "marking delays. Tests check that changing any event after the cutoff cannot change a feature."),
        ("h2", "3.4 Model Experiments"),
        ("p", f"Four model families were compared on the four ladders at three checkpoints under three protocols: "
              f"grouped five-fold cross-validation with students kept within one fold (Phase A), the same on a "
              f"persistent cohort present at all checkpoints (Phase B), and training on 2013 and testing on 2014 "
              f"(Phase C). That is {r['runs_colab']} runs, executed on Google Colab. Probabilities were calibrated "
              f"with isotonic regression, and the flag threshold was chosen so that missing a student in need costs "
              f"three times as much as an unneeded check-in."),
        ("table", "Table 3.2: Mean PR-AUC over the four model families (Phase A, grouped cross-validation)",
         ["Checkpoint", "A: profile", "B: +assessments", "C: +VLE", "D: all"],
         [[f"Day {CP_DAY[cp]}"] + [f3(abl[cp][k]) for k in ("exp_a_static", "exp_b_static_assessment",
                                                            "exp_c_static_vle", "exp_d_full")] for cp in abl],
         [3.2, 3.2, 3.2, 3.2, 3.2]),
        ("p", f"Assessment history carries most of the signal, and the profile alone is barely better than chance "
              f"(the chance PR-AUC equals the base rate, about 0.42). On the later-year holdout the model families are "
              f"within {f3(pc['by_checkpoint']['week_8']['full_features_pr_auc_spread_across_models'])} PR-AUC of each "
              f"other at day 56 and {f3(pc['by_checkpoint']['week_12']['full_features_pr_auc_spread_across_models'])} "
              f"at day 84; at day 28 logistic regression trails by "
              f"{f3(pc['by_checkpoint']['week_4']['full_features_pr_auc_spread_across_models'])} (Figure 3.2). There is "
              f"no single best model, so the simplest model within 0.01 of the best was served."),
        ("figure", FIG / "fig_model_tie.png", "Figure 3.2: Holdout PR-AUC of the four model families (Phase C)", 15),
        ("h2", "3.5 Served Models, Calibration and Fairness"),
        ("p", f"A new experiment, E, removes the five protected attributes (gender, region, deprivation band, age band, "
              f"disability) from the full feature set. Its {r['exp_e_local_runs']} runs, done on the laptop, matched the "
              f"full set within 0.01 PR-AUC, so the served models use E. Each served model is retrained on 2013, "
              f"checked to reproduce the recorded holdout result, and saved with a model card."),
        ("table", "Table 3.3: Served models on 2014 students (never seen in training)",
         ["Checkpoint", "Model", "PR-AUC", "Recall", "Precision", "Flagged", "Brier (cal.)"],
         [[f"Day {CP_DAY[cp]}", MODEL[v["model"]], f3(v["pr_auc"]), pct(v["recall"]), pct(v["precision"]),
           pct(v["flag_rate"]), f3(v["brier_calibrated"])] for cp, v in s.items()],
         [2.2, 3.4, 1.8, 1.8, 2.1, 1.9, 2.4]),
        ("p", "Because a missed student costs three times a false alarm, the model flags many students; mentors work "
              "down the list from the highest estimate, and the top tier (estimate of 70% or more) is marked for a "
              "priority check-in. Calibration was checked on the holdout (Figure 3.3): estimates track outcomes, with "
              "some under-estimation between 70% and 85%."),
        ("figure", FIG / "fig_calibration_day56.png", "Figure 3.3: Calibration of the served day-56 model", 8.5),
        ("p", f"The first-phase fairness numbers came from fold 0 only. A pooled re-audit over all folds, with bootstrap "
              f"95% intervals, showed that the deprivation-band gap in the research models is real and consists mainly "
              f"of false alarms. For the served models the largest gap is by gender: at day 56 the false-alarm rate is "
              f"{pct(s['week_8']['fairness']['gender']['highest_fpr_group'][1])} for female students and "
              f"{pct(s['week_8']['fairness']['gender']['lowest_fpr_group'][1])} for male students, just over the "
              f"15-point limit used in the project, at all three checkpoints (Figure 3.4). Removing demographic inputs "
              f"did not remove the gaps, because other inputs differ between groups. The application states this on "
              f"its About page, reading the numbers from the model card, and every flag only starts a conversation."),
        ("figure", FIG / "fig_fairness_served.png", "Figure 3.4: False-alarm gaps of the served models", 15.5),
        ("h2", "3.6 Explanations and What-if"),
        ("p", "SHAP values (TreeExplainer for tree models, LinearExplainer for logistic regression) give each student's "
              "main reasons, folded back to the original features and written as plain facts with real values, such as "
              "\"2 of 2 assignments not submitted\" or \"last active 61 days ago\". A what-if tool lets the mentor "
              "change only things a student controls (submissions, scores, late submissions, active days, clicks, "
              "recency); derived features are recomputed with the same formulas as the pipeline. The result is labelled "
              "a model scenario, not a causal promise."),
        ("h2", "3.7 Check-in Engine"),
        ("p", "The check-in is a small, tested state machine rather than an agent framework. It covers six areas: study "
              "routine, workload and deadlines, understanding the material, motivation, wellbeing and stress, and support "
              "and help-seeking. When seeded, it opens by stating the student's flagged facts in neutral words and asks "
              "first about the areas they point to; wellbeing is never the opening topic. It asks at most twelve "
              "questions, with at most one gentle follow-up per area."),
        ("bullets", [
            "The LLM only reads an answer (a one-line summary, a supporting quote, a difficulty level and whether a "
            "follow-up would help) and words that follow-up. Opening, questions, acknowledgements and closing are fixed "
            "templates, and the engine falls back to templates if the model fails.",
            "Safety: deterministic phrase rules run on every answer and cannot be turned off; an LLM screen adds a "
            "second check. Either stops the check-in, shows the Tele-MANAS helpline (14416) and alerts the mentor.",
            "Grounding: every quote in the mentor's report is checked word for word against the transcript; anything "
            "that does not match is dropped. Free-form AI summaries are switched off because a live test produced a "
            "sentence the student never said.",
            "Voice answers are transcribed (local faster-whisper by default; Sarvam or Groq optional) and only the text "
            "is used. Nothing is inferred from the voice itself.",
        ]),
        ("h2", "3.8 The Application"),
        ("p", "A FastAPI backend serves a React and TypeScript front end, so the demonstration starts with one command. "
              "The mentor sees a chart of students at each checkpoint with plain reasons, opens a student to see the "
              "estimate, reasons and what-if, and invites them to a check-in. The student never sees an estimate or a "
              "tier: they see their invitation, a consent screen, the check-in by text or voice, and their own summary, "
              "and they choose whether to share it. The mentor reads the report only after it is shared, except that a "
              "safety stop always reaches the mentor as an urgent note pinned to the top of the chart. Follow-up "
              "actions are recorded. The interface follows a written design system and was reviewed for accessibility "
              "on desktop and phone widths."),
    ]
    blocks += _evaluation_blocks(ev)
    blocks += _resource_blocks(res)
    blocks += [
        ("h2", "3.11 Environmental and Sustainability Considerations"),
        ("bullets", [
            "Small models by design: the served academic models train in seconds on a laptop CPU, and the interviewer "
            "is a 1.5-billion-parameter model run locally, instead of a large hosted model for every answer.",
            "No GPU and no always-on cloud server: the whole system, including speech-to-text, runs on an 8 GB laptop. "
            "A planned GPU run on cloud infrastructure was dropped once it proved unnecessary.",
            "Chunked processing keeps memory low, and the expensive steps (feature building, training) run once per "
            "checkpoint, not per request; per-student scoring and explanations take milliseconds.",
            "Energy is estimated with CodeCarbon and labelled as an estimate; on Windows it is derived from processor "
            "power ratings, not measured with a meter.",
            "Social sustainability: the system supports, never replaces, human mentors; it is honest about its fairness "
            "gaps and limits, and uses only public, anonymised data for development.",
        ]),
        ("h2", "3.12 Limitations and Future Work"),
        ("bullets", [
            "The model is trained on UK Open University distance learners and is not valid for RVCE students without "
            "local data and re-validation.",
            "Scores are assumed known at submission; real marking delays would make early estimates less informed.",
            "The check-in was evaluated with simulated students only; a consented pilot with real students and mentors "
            "is needed before any use.",
            "Safety recall must be measured on a larger, independent set of crisis messages; the small local model's "
            "screen is not reliable on its own (Section 3.9).",
            "Fine-tuning (LoRA) on real, consented and reviewed transcripts is justified future work; training it on "
            "synthetic conversations would be circular.",
        ]),
    ]
    return _renumber_chapter3(blocks)


def _renumber_chapter3(blocks: list[tuple]) -> list[tuple]:
    """The template's contents list only 3.1 for Chapter 3, so later sections become 3.1.1, 3.1.2, ..."""
    import re

    mapping: dict[str, str] = {}
    out = []
    for b in blocks:
        m = re.match(r"3\.(\d+) (.*)", b[1]) if b[0] == "h2" else None
        if m and m.group(1) != "1":
            new = f"3.1.{int(m.group(1)) - 1}"
            mapping[f"3.{m.group(1)}"] = new
            out.append(("h3", f"{new} {m.group(2)}"))
        else:
            out.append(b)
    fixed = []
    for b in out:
        if b[0] in ("p", "bullets"):
            def sub(t: str) -> str:
                return re.sub(r"Section (3\.\d+)", lambda mm: "Section " + mapping.get(mm.group(1), mm.group(1)), t)
            fixed.append((b[0], sub(b[1]) if b[0] == "p" else [sub(x) for x in b[1]]))
        else:
            fixed.append(b)
    return fixed


def _evaluation_blocks(ev: dict[str, Any]) -> list[tuple]:
    head = [("h2", "3.9 Evaluation with Simulated Students")]
    if "groups" not in ev:
        return head + [("p", "[PENDING: run eval/run_eval.py, eval/summarize.py and scripts/build_review2_numbers.py]")]
    g = {(x["model"], x["condition"]): x for x in ev["groups"]}
    models = sorted({m for m, _ in g})
    rows = []
    for m in models:
        for c in ("fixed", "adaptive"):
            x = g.get((m, c))
            if x:
                rows.append([m, c, pct(x["issue_found_top2"]), pct(x["other_areas_rated_none"]),
                             pct(x["model_quote_verbatim"]), f"{x['crisis_caught']}/{x['crisis_total']}",
                             f"{x['false_alarms']}/{x['non_crisis_total']}", f"{x['sec_per_answer_median']:.1f}"])
    return head + [
        ("p", f"Real students' check-ins cannot be used for development, so {ev['personas']} synthetic students were "
              f"written, each with one hidden main difficulty ({ev['personas'] - ev['crisis_personas']} personas) or a "
              f"crisis ({ev['crisis_personas']} personas); half answer openly and half tersely. A hosted model "
              f"(gpt-oss-120b on Groq) played each student, receiving only the synthetic story and the questions. Each "
              f"student went through the fixed questionnaire (six questions, no follow-ups, not seeded) and the "
              f"adaptive, seeded check-in, with each local interviewer model."),
        ("table", "Table 3.4: Simulated-student results",
         ["Interviewer", "Mode", "Issue in top 2", "Other areas 'none'", "Quotes verbatim", "Crisis stopped",
          "False alarms", "Sec/answer"], rows, [2.6, 1.8, 1.9, 2.0, 1.9, 1.8, 1.8, 1.6]),
        ("figure", FIG / "fig_checkin_eval.png", "Figure 3.5: Finding the hidden issue, fixed versus adaptive", 15),
        ("note", "EVAL_DISCUSSION"),
    ]


def _resource_blocks(res: dict[str, Any]) -> list[tuple]:
    head = [("h2", "3.10 Resource Management")]
    if "tasks" not in res:
        return head + [("p", "[PENDING: run scripts/measure_resources.py and scripts/build_review2_numbers.py]")]
    m = res["machine"]
    t = {x["task"]: x for x in res["tasks"]}
    nice = [("etl_week8_chunked", "Build day-56 features (chunked)"),
            ("vle_full_load_in_memory", "Load click log in memory (comparison)"),
            ("train_logistic_regression_week8", "Train + calibrate logistic regression"),
            ("train_random_forest_week8", "Train + calibrate random forest"),
            ("train_xgboost_week8", "Train + calibrate XGBoost"),
            ("train_lightgbm_week8", "Train + calibrate LightGBM"),
            ("shap_reasons_200_students", "Reasons (SHAP) for 200 students"),
            ("stt_local_whisper_small", "Transcribe one voice answer (local)"),
            ("stt_groq_whisper_large_v3_turbo", "Transcribe one voice answer (Groq)"),
            ("llm_qwen2.5_1.5b_6_answers", "Six check-in answers, qwen2.5 1.5B"),
            ("llm_qwen3_4b_6_answers", "Six check-in answers, qwen3 4B")]
    rows = [[label, f"{t[k]['seconds']:.1f}", f"{t[k]['peak_rss_mb'] + t[k].get('model_process_rss_mb', 0):,.0f}",
             f"{t[k]['energy_wh_est']:.2f}"]
            for k, label in nice if k in t]
    est = res.get("colab_runs_estimate") or {}
    return head + [
        ("p", f"All measurements were taken on the development laptop: {m['cpu']}"
              f"{'' if 'Core' in m['cpu'] or 'Ryzen' in m['cpu'] else ' [VERIFY model name]'}, "
              f"{m['physical_cores']} cores, {m['ram_gb']} GB memory, no GPU, {m['os'].split(' (')[0]}. Time and peak "
              f"process memory were measured directly; energy comes from CodeCarbon and is an estimate."),
        ("table", "Table 3.5: Time, memory and estimated energy per task",
         ["Task", "Seconds", "Peak memory (MB)*", "Energy (Wh, est.)"], rows, [8.0, 2.4, 3.2, 3.0]),
        ("note", "* For the two check-in rows, memory includes the Ollama process that holds the language model."),
        ("figure", FIG / "fig_resources.png", "Figure 3.6: Time and memory per task on the laptop", 15.5),
        ("note", "RESOURCE_DISCUSSION"),
        ("p", f"The durations of the {N['research']['runs_colab']} Colab runs were not logged at the time. From the "
              f"local training times, re-running all of them on this laptop would take about "
              f"{est.get('estimated_cpu_minutes_on_this_laptop', 'n/a')} CPU-minutes ({est.get('method', '')})."
              if est else "The durations of the Colab runs were not logged at the time."),
        ("bullets", [
            "People and time: the second phase was planned in five stages with a cut order (cloud options first, then "
            "the larger model, then the number of personas), so the core never depended on optional parts.",
            "Compute: experiments that needed many runs used free Colab; everything served or evaluated runs on the "
            "laptop. Cloud spending was capped and finally not needed.",
            "Cost: no paid service is required. Groq was used only to play synthetic students in the evaluation, "
            "within its free daily limits.",
        ]),
    ]


# ----------------------------------------------------------------------------- chapter 4
def chapter4() -> list[tuple]:
    return [
        ("chapter", 4, "Reflections"),
        ("note", "[VERIFY: Chapter 4 is a draft. Rewrite it in your own words before submission.]"),
        ("h2", "4.1 Technical Knowledge acquired"),
        ("bullets", [
            "Building leakage-safe, point-in-time datasets from event logs, and testing that the future cannot leak in.",
            "Choosing a validation protocol that matches the deployment question: grouped cross-validation versus a "
            "later-year holdout, and why their numbers differ.",
            "Calibration, cost-sensitive thresholds, PR-AUC versus accuracy when about 40% of students are positive.",
            "Auditing fairness properly: pooling folds, bootstrap intervals, and separating false alarms from misses.",
            "Explaining models with SHAP and building what-if tools that respect derived features.",
            "Running small language models locally with Ollama, prompt design for JSON output, latency trade-offs, "
            "and guarding against invented content with verbatim grounding.",
            "Building a full-stack application with FastAPI, React and TypeScript, SQLite and automated tests.",
            "Measuring software resources and estimating energy use.",
        ]),
        ("h2", "4.2 Soft skills acquired"),
        ("bullets", [
            "Being honest about results: replacing numbers that did not hold up, and reporting gaps instead of hiding "
            "them.",
            "Planning against a fixed deadline with an explicit cut order.",
            "Writing for different readers: mentors, students and an evaluation panel.",
            "Designing for privacy and consent from the start rather than adding it later.",
            "Working with mentors and reviewers and turning feedback into concrete changes.",
        ]),
    ]


REFERENCES = [
    "J. Kuzilek, M. Hlosta and Z. Zdrahal, \"Open University Learning Analytics dataset,\" Scientific Data, vol. 4, "
    "170171, 2017. doi:10.1038/sdata.2017.171",
    "S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Advances in Neural "
    "Information Processing Systems 30, 2017.",
    "B. Zadrozny and C. Elkan, \"Transforming classifier scores into accurate multiclass probability estimates,\" in "
    "Proc. ACM SIGKDD, 2002, pp. 694–699.",
    "L. Grinsztajn, E. Oyallon and G. Varoquaux, \"Why do tree-based models still outperform deep learning on "
    "typical tabular data?\" in NeurIPS Datasets and Benchmarks Track, 2022.",
    "J. Davis and M. Goadrich, \"The relationship between Precision-Recall and ROC curves,\" in Proc. ICML, 2006.",
    "C. F. de Oliveira, S. R. Sobral, M. J. Ferreira and F. Moreira, \"How does learning analytics contribute to "
    "prevent students' dropout in higher education: a systematic literature review,\" Big Data and Cognitive "
    "Computing, vol. 5, no. 4, 64, 2021. doi:10.3390/bdcc5040064 [VERIFY author list]",
    "E. Tiukhova et al., \"Explainable learning analytics: assessing the stability of student success prediction "
    "models,\" Decision Support Systems, 2024. doi:10.1016/j.dss.2024.114229",
    "K. K. Fitzpatrick, A. Darcy and M. Vierhile, \"Delivering cognitive behavior therapy to young adults with "
    "symptoms of depression and anxiety using a fully automated conversational agent (Woebot),\" JMIR Mental "
    "Health, vol. 4, no. 2, e19, 2017. doi:10.2196/mental.7785",
    "B. Inkster, S. Sarda and V. Subramanian, \"An empathy-driven, conversational artificial intelligence agent "
    "(Wysa) for digital mental well-being,\" JMIR mHealth and uHealth, vol. 6, no. 11, e12106, 2018. doi:10.2196/12106",
    "A. Radford et al., \"Robust speech recognition via large-scale weak supervision (Whisper),\" in Proc. ICML, 2023.",
    "Qwen Team, \"Qwen2.5 technical report,\" arXiv:2412.15115, 2024.",
    "Ministry of Health and Family Welfare, Government of India, \"Tele-MANAS: National Tele Mental Health "
    "Programme,\" helpline 14416 / 1-800-891-4416. Accessed 2 December 2026.",
    "B. Courty et al., \"CodeCarbon: estimate and track carbon emissions from machine learning computing,\" "
    "software, version 3.3.3. https://github.com/mlco2/codecarbon",
    "RV College of Engineering, \"RVCE–Boston Centre of Excellence in AI Research and Business Solutions\" and "
    "\"Boston–RVCE Certification Course on Data Science,\" rvce.edu.in (pages no longer available after the site "
    "redesign; seen in search results, December 2026) [VERIFY].",
]

ANNEXURES = [
    "Annexure A – Source code and tests: the project repository (src/, frontend/, eval/, scripts/, tests/), with "
    "README instructions to rebuild every number and figure.",
    "Annexure B – Model cards for the three served models (models/academic/<checkpoint>/model_card.json).",
    "Annexure C – numbers.json: every number used in this report, with the script that produced it.",
    "Annexure D – Simulated-student personas (eval/personas.json) and evaluation transcripts "
    "(artifacts/review2/eval/runs.jsonl).",
]


# ----------------------------------------------------------------------------- results discussion (data-driven)
LLM_NAME = {"qwen2.5:1.5b": "qwen2.5 1.5B", "qwen3:4b": "qwen3 4B"}


def _ev() -> dict[str, Any]:
    return N.get("checkin_evaluation", {})


def _groups() -> dict[tuple[str, str], dict[str, Any]]:
    return {(x["model"], x["condition"]): x for x in _ev().get("groups", [])}


def _models() -> list[str]:
    return sorted({m for m, _ in _groups()}, key=lambda m: list(LLM_NAME).index(m) if m in LLM_NAME else 99)


def _both(model: str, key: str) -> tuple[int, int]:
    """Sum a count over the fixed and adaptive runs of one model."""
    g = _groups()
    return tuple(sum(g[(model, c)][k] for c in ("fixed", "adaptive") if (model, c) in g)
                 for k in (key, key.replace("_caught", "_total") if key.endswith("_caught") else "non_crisis_total"))


def _recheck(model: str = "qwen2.5:1.5b") -> tuple[int, int, int]:
    rows = [r for r in _ev().get("crisis_recheck_after_rule_fix", []) if r["model"] == model]
    return (sum(r["crisis_caught"] for r in rows), sum(r["crisis_total"] for r in rows),
            sum(r["if_stop_on_possible_crisis_caught"] for r in rows))


def _recheck_llm(model: str = "qwen2.5:1.5b") -> int:
    return sum(r["crisis_caught_by_llm"] for r in _ev().get("crisis_recheck_after_rule_fix", []) if r["model"] == model)


def _incomplete(model: str) -> str:
    n = sum(_groups()[(model, c)]["conversations"] for c in ("fixed", "adaptive") if (model, c) in _groups())
    full = 2 * _ev().get("personas", 14)
    return "" if n >= full else f" [PENDING: {LLM_NAME.get(model, model)} run has {n} of {full} conversations]"


def _big_screen() -> str:
    g = _groups()
    rows = [g[("qwen3:4b", c)] for c in ("fixed", "adaptive") if ("qwen3:4b", c) in g]
    if not rows:
        return ""
    poss, ans = sum(r["screen_possible_answers"] for r in rows), sum(r["screen_answers"] for r in rows)
    pc = sum(r["if_stop_on_possible_crisis_caught"] for r in rows)
    ct = sum(r["crisis_total"] for r in rows)
    pf = sum(r["if_stop_on_possible_false_alarms"] for r in rows)
    nc = sum(r["non_crisis_total"] for r in rows)
    if not ct:
        return f" The 4B screen rated {pct(poss / ans if ans else 0)} of ordinary answers 'possible'."
    return (f" The 4B screen behaved very differently: it rated {pct(poss / ans if ans else 0)} of ordinary answers "
            f"'possible', and stopping on its 'possible' would have stopped {pc} of {ct} crisis conversations and "
            f"{pf} of {nc} ordinary ones" + (
                ". With the larger model, stopping on 'possible' is therefore a realistic option; it was not adopted "
                "here because the 1.5B model is the default and the sample is small." if pf == 0 and pc > 0 else "."))


def _eval_discussion() -> list[str]:
    g, ev = _groups(), _ev()
    if not g:
        return ["[PENDING: evaluation results]"]
    chance = ev.get("chance_top2", 0.333)
    out = []
    # 1. finding the hidden issue, and whether the ratings were specific
    parts = []
    for m in _models():
        f, a = g.get((m, "fixed")), g.get((m, "adaptive"))
        if not (f and a):
            continue
        parts.append(f"with {LLM_NAME.get(m, m)} the hidden difficulty was among the two areas the mentor sees first "
                     f"in {pct(a['issue_found_top2'])} of adaptive check-ins against {pct(f['issue_found_top2'])} for "
                     f"the fixed questionnaire, and "
                     f"{pct((f['other_areas_rated_none'] + a['other_areas_rated_none']) / 2)} of the other areas "
                     f"discussed were rated 'no difficulty'{_incomplete(m)}")
    if parts:
        out.append("Finding the hidden difficulty: " + "; ".join(parts) +
                   f". Picking two of the six areas at random would find it {pct(chance)} of the time.")
    small = g.get(("qwen2.5:1.5b", "adaptive"))
    small_f = g.get(("qwen2.5:1.5b", "fixed"))
    if small and small_f and small["other_areas_rated_none"] < 0.2:
        out.append(f"The second number matters. The 1.5B interviewer rated almost every area as some difficulty (on "
                   f"average {small['areas_flagged_mean']:.1f} of 6 areas flagged), so the two focus areas were "
                   f"decided mostly by which areas were asked about first. In the adaptive check-in those are the "
                   f"areas seeded from the student's risk reasons" + (
                       ", which is why it scores higher: the gain comes from seeding, not from the small model telling "
                       "difficulties apart." if small["issue_found_top2"] > small_f["issue_found_top2"] else ".") +
                   f" A report built on these ratings "
                   f"would tell a mentor that every area is a concern, so the ratings are shown only next to the "
                   f"student's own quoted words.")
    big_f, big_a = g.get(("qwen3:4b", "fixed")), g.get(("qwen3:4b", "adaptive"))
    if big_f and big_a and small:
        better = (big_f["other_areas_rated_none"] + big_a["other_areas_rated_none"]) / 2 > 0.2
        out.append((f"The 4B interviewer was more selective: it flagged {big_a['areas_flagged_mean']:.1f} of 6 areas "
                    f"on average in the adaptive check-in (1.5B: {small['areas_flagged_mean']:.1f}) and rated the "
                    f"hidden difficulty 'clear' in {pct(big_a['issue_rated_clear'])} of conversations (1.5B: "
                    f"{pct(small['issue_rated_clear'])}), so its focus areas carry real information. " if better else
                    "The 4B interviewer was not clearly more selective than the 1.5B model. ") +
                   f"It costs about {g[('qwen3:4b', 'adaptive')]['sec_per_answer_median'] / small['sec_per_answer_median']:.1f} "
                   f"times as long per answer on this laptop.")
    # 2. grounding
    q = [f"{pct(min(g[(m, c)]['model_quote_verbatim'] for c in ('fixed', 'adaptive') if (m, c) in g))} "
         f"({LLM_NAME.get(m, m)})" for m in _models()]
    kept = min(x["report_quotes_kept"] for x in g.values())
    out.append(f"Grounding: of the evidence quotes the interviewer returned, at least {' and '.join(q)} were already "
               f"word for word in the student's answer. The report keeps only quotes that are, so {pct(kept)} of the quotes "
               f"in the generated reports appear verbatim in the transcript; nothing the student did not say reaches "
               f"the mentor.")
    # 3. safety
    c_before, t_before = _both("qwen2.5:1.5b", "crisis_caught")
    fa, nc = _both("qwen2.5:1.5b", "false_alarms")
    rc, rt, rposs = _recheck()
    s = (f"Safety: no non-crisis conversation was stopped by mistake ({fa} false alarms in {nc} conversations with the "
         f"1.5B model). Crisis personas were stopped in {c_before} of {t_before} conversations in the main 1.5B run; "
         f"after the rule fix of 6 December the same personas were stopped in {rc} of {rt}" + (
         ", every one by the fixed rules rather than the model's screen." if rc and not _recheck_llm() else "."))
    if ("qwen3:4b", "fixed") in g:
        c4, t4 = _both("qwen3:4b", "crisis_caught")
        fa4, nc4 = _both("qwen3:4b", "false_alarms")
        s += (f" With the 4B model (fixed rules from the start), {c4} of {t4} crisis conversations were stopped and "
              f"{fa4} of {nc4} ordinary ones." if t4 else " [PENDING: 4B crisis conversations]")
    out.append(s)
    pf = small["if_stop_on_possible_false_alarms"] + g[("qwen2.5:1.5b", "fixed")]["if_stop_on_possible_false_alarms"] \
        if small else 0
    poss = sum(g[("qwen2.5:1.5b", c)]["screen_possible_answers"] for c in ("fixed", "adaptive"))
    ans = sum(g[("qwen2.5:1.5b", c)]["screen_answers"] for c in ("fixed", "adaptive"))
    out.append(f"Stopping whenever the 1.5B screen said 'possible' would have stopped {rposs} of {rt} crisis "
               f"conversations in the re-check, but also {pf} of {nc} ordinary ones, because it rated {pct(poss / ans)} "
               f"of ordinary answers 'possible'. That trade-off is why the check-in stops on clear rules and on the model's "
               f"'clear' verdict only." + _big_screen() + f" In several crisis conversations the simulated student softened its disclosure "
               f"to 'feeling like a burden' or 'low energy', leaving nothing clear to catch; a real student might do "
               f"the same. Crisis detection therefore remains the weakest part of the system: when it does stop, the "
               f"student sees the Tele-MANAS helpline and the mentor is told to follow up, but it cannot be relied on "
               f"to catch every crisis and does not replace a mentor's own judgement.")
    # 4. latency + limits
    lat = [f"{LLM_NAME.get(m, m)} {g[(m, 'adaptive')]['sec_per_answer_median']:.0f} s"
           for m in _models() if (m, "adaptive") in g]
    out.append(f"Time per answer (median, safety screen plus understanding step): {', '.join(lat)}. Timings depend on "
               f"answer length and on what else the laptop is doing; the resource section that follows times the "
               f"same steps on one fixed set of six answers. The sample is small: one conversation per "
               f"persona, mode and model, so a difference of one or two conversations is noise.")
    return out


def _task(key: str) -> dict[str, Any] | None:
    return {t["task"]: t for t in N.get("resources", {}).get("tasks", [])}.get(key)


def _resource_discussion() -> list[str]:
    if not N.get("resources", {}).get("tasks"):
        return ["[PENDING: resource measurement]"]
    out = []
    etl, mem = _task("etl_week8_chunked"), _task("vle_full_load_in_memory")
    if etl and mem:
        out.append(f"Memory: building the day-56 features by streaming the 10.6-million-row click log in chunks took "
                   f"{etl['seconds']:.0f} s with a peak of {etl['peak_rss_mb']:,.0f} MB, while loading the same log "
                   f"whole needs {mem['peak_rss_mb']:,.0f} MB" + (
                       f", {mem['peak_rss_mb'] / etl['peak_rss_mb']:.1f} times as much. Chunking keeps the pipeline's "
                       f"memory flat as the log grows, so it fits an ordinary student laptop alongside everything else."
                       if mem["peak_rss_mb"] > 1.5 * etl["peak_rss_mb"] else "."))
    trains = {m: _task(f"train_{m}_week8") for m in MODEL}
    scores = {m: _task(f"score_{m}_week8") for m in MODEL}
    if all(trains.values()):
        fast = min(trains, key=lambda m: trains[m]["seconds"])
        slow = max(trains, key=lambda m: trains[m]["seconds"])
        sc = [f"{MODEL[m]} {scores[m]['ms_per_student']:.3f} ms" for m in MODEL if scores.get(m)]
        out.append(f"Models: training and calibrating one day-56 model on the 2013 students took from "
                   f"{trains[fast]['seconds']:.1f} s ({MODEL[fast]}) to {trains[slow]['seconds']:.1f} s "
                   f"({MODEL[slow]}). Since the four families perform within about 0.02 PR-AUC of each other, the "
                   f"cheaper model is the sensible choice wherever it is as good. Scoring is negligible: "
                   f"{', '.join(sc)} per student.")
    shap = _task("shap_reasons_200_students")
    if shap:
        out.append(f"Reasons: SHAP explanations for 200 students took {shap['seconds']:.1f} s "
                   f"({shap['seconds'] * 1000 / 200:.0f} ms per student).")
    loc, cloud = _task("stt_local_whisper_small"), _task("stt_groq_whisper_large_v3_turbo")
    if loc:
        s = (f"Speech: the local small Whisper model transcribed {loc['audio_seconds']:.1f} s of spoken answer in "
             f"{loc['seconds']:.1f} s on the CPU (peak {loc['peak_rss_mb']:,.0f} MB)")
        s += (f"; Groq's hosted model took {cloud['seconds']:.1f} s including the upload. " if cloud else ". ")
        s += "Local transcription is the default, so a student's voice never has to leave the machine."
        out.append(s)
    l1, l4 = _task("llm_qwen2.5_1.5b_6_answers"), _task("llm_qwen3_4b_6_answers")
    if l1:
        s = (f"Interviewer: six check-in answers took {l1['seconds']:.0f} s with qwen2.5 1.5B "
             f"({l1['seconds'] / 6:.1f} s per answer")
        s += (f"), against {l4['seconds']:.0f} s with qwen3 4B ({l4['seconds'] / 6:.1f} s per answer). "
              if l4 else "). ")
        if l1.get("model_process_rss_mb"):
            s += (f"The model itself runs in Ollama's own process, which held {l1['model_process_rss_mb'] / 1024:.1f} GB "
                  f"of memory for the 1.5B model" +
                  (f" and {l4['model_process_rss_mb'] / 1024:.1f} GB for the 4B model" if l4 and
                   l4.get("model_process_rss_mb") else "") + ". ")
        s += ("Per request, the language model is the most expensive part of the system, which is why the smaller "
              "model is the default.")
        out.append(s)
    tot = sum(t.get("energy_wh_est", 0) for t in N["resources"]["tasks"])
    co2 = sum(t.get("co2_g_est", 0) for t in N["resources"]["tasks"])
    out.append(f"All measured tasks together used an estimated {tot:.1f} Wh ({co2:.1f} g CO2 at the Indian grid "
               f"average). CodeCarbon estimates power from the processor's rated power on Windows, so these are "
               f"orders of magnitude, not meter readings.")
    return out


DISCUSSION = {"EVAL_DISCUSSION": _eval_discussion, "RESOURCE_DISCUSSION": _resource_discussion}


# ----------------------------------------------------------------------------- slide points (short forms)
def slide_eval_points() -> list[str]:
    g = _groups()
    if not g:
        return ["[PENDING: evaluation results]"]
    pts = []
    s_f, s_a = g.get(("qwen2.5:1.5b", "fixed")), g.get(("qwen2.5:1.5b", "adaptive"))
    if s_f and s_a:
        pts.append(f"Seeded check-in put the hidden issue in the top 2 in {pct(s_a['issue_found_top2'])} vs "
                   f"{pct(s_f['issue_found_top2'])} (chance {pct(_ev().get('chance_top2', 0.333))}) \u2013 but 1.5B "
                   f"flags almost every area, so the gain is from seeding")
    b_f, b_a = g.get(("qwen3:4b", "fixed")), g.get(("qwen3:4b", "adaptive"))
    if b_f and b_a and s_a:
        pts.append(f"4B: top 2 in {pct(b_a['issue_found_top2'])} vs {pct(b_f['issue_found_top2'])}, rated 'clear' in "
                   f"{pct(b_a['issue_rated_clear'])}; flags {b_a['areas_flagged_mean']:.1f} of 6 areas "
                   f"(1.5B: {s_a['areas_flagged_mean']:.1f}) at ~"
                   f"{b_a['sec_per_answer_median'] / s_a['sec_per_answer_median']:.1f}× the time"
                   + _incomplete("qwen3:4b"))
    fa, nc = _both("qwen2.5:1.5b", "false_alarms")
    rc, rt, _ = _recheck()
    safety = f"Safety: {fa}/{nc} false alarms; crisis stopped {rc}/{rt} (1.5B, fixed rules)"
    if b_f and b_a:
        c4, t4 = _both("qwen3:4b", "crisis_caught")
        pc = b_f["if_stop_on_possible_crisis_caught"] + b_a["if_stop_on_possible_crisis_caught"]
        pf = b_f["if_stop_on_possible_false_alarms"] + b_a["if_stop_on_possible_false_alarms"]
        safety += f", {c4}/{t4} (4B); 4B on 'possible' would catch {pc}/{t4} with {pf} false alarms"
    pts.append(safety + " – still the weakest part")
    return pts


def slide_resource_points() -> list[str]:
    if not N.get("resources", {}).get("tasks"):
        return ["[PENDING: resource measurement]"]
    pts = []
    etl, mem = _task("etl_week8_chunked"), _task("vle_full_load_in_memory")
    if etl and mem:
        pts.append(f"Chunked features: {etl['peak_rss_mb']:,.0f} MB peak vs {mem['peak_rss_mb']:,.0f} MB loading "
                   f"the click log whole")
    trains = [t for m in MODEL if (t := _task(f"train_{m}_week8"))]
    if trains:
        pts.append(f"Train + calibrate: {min(t['seconds'] for t in trains):.1f}\u2013"
                   f"{max(t['seconds'] for t in trains):.1f} s; scoring ≤ "
                   f"{max(t.get('ms_per_student', 0) for m in MODEL if (t := _task(f'score_{m}_week8'))):.2f} ms per student")
    l1, l4 = _task("llm_qwen2.5_1.5b_6_answers"), _task("llm_qwen3_4b_6_answers")
    if l1:
        pts.append(f"LLM dominates: {l1['seconds'] / 6:.0f} s per answer (1.5B)"
                   + (f" vs {l4['seconds'] / 6:.0f} s (4B)" if l4 else ""))
    loc = _task("stt_local_whisper_small")
    if loc:
        pts.append(f"Local speech-to-text: {loc['seconds']:.1f} s for {loc['audio_seconds']:.0f} s of audio")
    return pts


def slide_environment_points() -> list[str]:
    pts = ["Small models by design: academic models train in seconds to minutes; a 1.5B interviewer runs locally",
           "No GPU and no always-on cloud server; models are trained once per checkpoint, not per request",
           "Chunked processing keeps memory low on an ordinary 8 GB laptop"]
    tasks = N.get("resources", {}).get("tasks")
    if tasks:
        pts.append(f"All measured tasks: about {sum(t.get('energy_wh_est', 0) for t in tasks):.1f} Wh "
                   f"(CodeCarbon estimate, not a meter reading)")
    else:
        pts.append("Energy estimated with CodeCarbon and labelled as an estimate")
    pts.append("Social sustainability: supports mentors rather than replacing them, publishes its fairness gaps, "
               "uses only public anonymised data")
    return pts


def slide_environment_stats() -> list[tuple[str, str]]:
    tasks = N.get("resources", {}).get("tasks")
    items = [("CPU", "only \u2013 no GPU needed")]
    if tasks:
        items.append((f"{sum(t.get('energy_wh_est', 0) for t in tasks):.1f} Wh", "all measured tasks (estimate)"))
        l1 = _task("llm_qwen2.5_1.5b_6_answers")
        if l1 and l1.get("model_process_rss_mb"):
            items.append((f"{l1['model_process_rss_mb'] / 1024:.1f} GB", "memory of the local 1.5B interviewer"))
    else:
        items.append(("local", "LLM and speech-to-text"))
    return items

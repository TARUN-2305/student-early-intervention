"""Text of the Review 2 internship report, as blocks the builder lays out.

Every number in Chapter 3 is read from artifacts/review2/numbers.json. A fact that could not be
checked carries "[VERIFY]" (highlighted in the document) for the student to confirm or correct.

Block kinds: ("chapter", number, title) ("h2", text) ("h3", text) ("p", text) ("bullets", [text])
("table", caption, header, rows, widths_cm) ("figure", path, caption, width_cm) ("note", text)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
N: dict[str, Any] = json.loads((ROOT / "artifacts" / "review2" / "numbers.json").read_text(encoding="utf-8"))
FIG = ROOT / "artifacts" / "review2" / "figures"
DIAG = FIG / "diagrams"
SHOTS = FIG / "app"

TITLE = "AI Based Student Performance Prediction and Early Intervention Using Academic and Wellbeing Student Data"
STUDENT, USN = "Tarun R", "1RV23CS271"
# signatories on the college certificate (page 2 of the template)
HOD = "Dr. Shanta Rangaswamy"
DEAN = "Dr. Ramakanth Kumar P"
DEMO_URL = "https://youtu.be/DH58ttS9GfQ"
DEMO_LENGTH = "8 min 26 s"
CP_DAY = {"week_4": 28, "week_8": 56, "week_12": 84}
MODEL = {"logistic_regression": "logistic regression", "random_forest": "random forest", "xgboost": "XGBoost",
         "lightgbm": "LightGBM"}


def pct(x: float | None, d: int = 0) -> str:
    return "n/a" if x is None else f"{x * 100:.{d}f}%"


def f3(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.3f}"


# ----------------------------------------------------------------------------- front matter
ACKNOWLEDGEMENT = [
    "I thank the BOSTON-RVCE Centre of Excellence in AI Research and Business Solutions and Boston Training Academy "
    "for the opportunity to carry out this internship. I am grateful to Dr. Somesh Nandi, Internship Co-ordinator, "
    "and Dr. Deepamala N, Program Co-ordinator (CS-AIML), and to my internship mentors, Dr. K. Viswavardhan Reddy "
    "and Dr. Narasimha Swamy, Department of Artificial Intelligence and Machine Learning, for their guidance on the "
    "problem and the data.",
    "I am grateful to my guide, Prof. Mekhala Vinod Purohit, and to Dr. Azra Nasreen, Department of Computer Science "
    "and Engineering, for their evaluation and feedback at Review 1, which shaped the direction of the second phase.",
    "I thank the Principal, Dr. K. N. Subramanya, Dr. Shanta Rangaswamy, Professor and Head of the Department of "
    "Computer Science and Engineering, and Dr. Ramakanth Kumar P, Dean of the CSE Cluster, for the facilities and "
    "support provided, and my teammates from the first phase for the shared groundwork on the dataset.",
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
        ("p", "The internship was carried out at the BOSTON-RVCE Centre of Excellence in AI Research and Business "
              "Solutions, an industry-partnered centre at RV College of Engineering (RVCE), Bengaluru. The centre runs "
              "under a memorandum of understanding between RVCE and Boston IT Solutions (India) Pvt. Ltd. (Boston "
              "India), the Indian company of the United Kingdom server and storage maker Boston Limited [@boston; "
              "@bostonindia]. It gives students industry mentorship and certified internships, and helps turn their "
              "project ideas into working prototypes and business solutions. This internship ran for twelve weeks, from "
              "20 August to 21 November 2026, and was certified by Boston Training Academy (page (i))."),
        ("p", "RVCE was established in 1963 and is managed by the Rashtreeya Sikshana Samithi Trust (RSST). It is an "
              "autonomous institution affiliated to Visvesvaraya Technological University, Belagavi, and runs several "
              "centres of excellence jointly with industry [@rvce]. {tab:glance} summarises the internship and its "
              "setting."),
        ("table", "The internship at a glance", ["Item", "Details"], [
            ["Host centre", "BOSTON-RVCE Centre of Excellence in AI Research and Business Solutions, RVCE, Bengaluru"],
            ["Industry partner", "Boston IT Solutions (India) Pvt. Ltd., the Indian company of Boston Limited, UK (founded 1992)"],
            ["Certification", "Boston Training Academy, Certificate of Internship"],
            ["Internship period", "20 August to 21 November 2026 (twelve weeks)"],
            ["Associated department", "Artificial Intelligence and Machine Learning; interns from several departments"],
            ["Internship Co-ordinator", "Dr. Somesh Nandi, Department of AI and ML"],
            ["Program Co-ordinator", "Dr. Deepamala N, CS-AIML"],
            ["Faculty mentors", "Dr. K. Viswavardhan Reddy and Dr. Narasimha Swamy, Department of AI and ML"],
            ["Home department and course", "Computer Science and Engineering; Summer Internship, CS376SI"],
            ["Guide and panel", "Prof. Mekhala Vinod Purohit (guide) and Dr. Azra Nasreen, Department of CSE"],
         ], [4.6, 11.4], "glance"),
        ("h2", "1.1 Organizational Structure"),
        ("p", "The RSST governs the college, and the Principal, Dr. K. N. Subramanya, leads its academic and "
              "administrative work with the deans and the heads of department. The centre is attached to the Department "
              "of Artificial Intelligence and Machine Learning and takes interns from other departments as well, "
              "including Computer Science and Engineering. {fig:org} shows where the centre sits and who was involved in "
              "this internship. The roles that shape an internship are:"),
        ("bullets", [
            "Internship Co-ordinator (Dr. Somesh Nandi): runs the internship programme and its reviews, and signs the "
            "certificate.",
            "Program Co-ordinator, CS-AIML (Dr. Deepamala N): owns the academic programme linked to the centre and "
            "co-signs the certificate.",
            "Faculty mentors (Dr. K. Viswavardhan Reddy and Dr. Narasimha Swamy for this project): guide the problem, "
            "the data and the approach from week to week.",
            "Boston India and Boston Training Academy: bring the industry perspective, training content and "
            "certification.",
            "The home department's guide and review panel: evaluate the work at Review 1 and Review 2 against a "
            "published rubric.",
        ]),
        ("figure", DIAG / "fig-org.png", "Where the centre sits, and the people involved in this internship", 15.5, "org"),
        ("h2", "1.2 Products"),
        ("p", "Boston Limited, founded in 1992 in Hertford, United Kingdom, designs and builds high-performance servers, "
              "storage systems, workstations and clusters for computing-intensive and AI workloads, with Supermicro as a "
              "long-standing technology partner [@boston]. Its Indian company began operating in 2009 and opened a "
              "server assembly facility in Bengaluru in 2015 [@bostonindia]. The centre's own products are of another "
              "kind: research prototypes, proof-of-concept systems for business problems and trained models built by "
              "students and faculty, for example analytics for customer churn and pricing. The early-warning and "
              "check-in application described in this report is one such prototype."),
        ("h2", "1.3 Services"),
        ("bullets", [
            "Industry-certified internships: students work on industry-relevant AI problems under faculty mentors and "
            "receive a certificate from Boston Training Academy.",
            "Certification courses, such as the BOSTON-RVCE certification course in data science [@rvce].",
            "Industry mentorship that helps student teams turn promising ideas into products and business services.",
            "Research support for AI projects, drawing on the partner's experience with computing infrastructure for "
            "AI workloads.",
            "Business-solution development that applies analytics and machine learning to problems brought by industry.",
        ]),
        ("p", "Boston India, in turn, offers its own customers solution design, system integration and support for "
              "server, storage and AI infrastructure."),
        ("h2", "1.4 Business Partners"),
        ("p", "The centre is itself a partnership: RVCE contributes faculty, students, space and the academic framework, "
              "and Boston India contributes industry practice, training and certification. In June 2023 Boston Limited "
              "was acquired by SourceCode, a computing-infrastructure company, with Boston's founders continuing in the "
              "combined business [@sourcecode]. For this project the relevant partners were the providers of the open "
              "data and software it builds on: the Open University, which publishes OULAD [@kuzilek2017], and the "
              "open-source communities behind scikit-learn, SHAP, FastAPI, React, Ollama and Whisper."),
        ("h2", "1.5 Financials"),
        ("p", "Boston is a privately held company and does not publish detailed accounts, and the centre does not "
              "publish a separate budget. The centre's financial model is set by its memorandum of understanding: RVCE "
              "provides infrastructure, faculty time and the academic framework, and the partner provides training "
              "content, mentorship and certification, which keeps the cost of industry exposure low for students. At "
              "project level the work needed no licences or paid cloud services: all software is open source, the "
              "dataset is public (CC BY 4.0), the many-run experiments used the free tier of Google Colab, and "
              "everything else ran on the author's laptop (Section 3.1.11)."),
        ("h2", "1.6 Manpower"),
        ("p", "The people in the centre's internship programme fall into four groups: RVCE faculty as co-ordinators and "
              "mentors (named in Section 1.1); trainers and engineers from Boston India and Boston Training Academy, who "
              "provide industry sessions and certification; review panels of faculty from the home departments, who "
              "evaluate each team at the reviews; and student interns from several departments. In the first phase of "
              "this internship the project was carried out by a team of four students (Team 44); the second phase, "
              "described in Chapter 3, was carried out by the author alone."),
        ("h2", "1.7 Societal Concerns"),
        ("p", "Projects at the centre are expected to address real problems with responsible AI. This project works in "
              "education and student wellbeing, where the main societal concerns are privacy, fairness and the risk of "
              "harm from automated judgements. The design responds to each: only a public, anonymised research dataset "
              "is used; the model's estimate is never shown to the student and never decides anything on its own; "
              "false-alarm gaps between groups are measured and published inside the application; wellbeing answers "
              "never change the risk score; and crisis language always hands over to a person and to the Government "
              "of India's Tele-MANAS helpline. The literature on learning-analytics ethics stresses consent, privacy and "
              "the risk of labelling students [@slade2013], and any real deployment in India must also follow the Digital "
              "Personal Data Protection Act, 2023 [@dpdp2023]."),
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
        ("p", "The BOSTON-RVCE centre combines training, applied research and solution development, working with the "
              "Department of Artificial Intelligence and Machine Learning that hosts it. This chapter describes those "
              "activities, how the internship programme is run, and the industry setting of this project."),
        ("h3", "Research and Projects"),
        ("p", "Student and faculty projects at the centre build prototypes and studies in applied AI: predictive "
              "analytics, computer vision, trustworthy and explainable AI, and analytics for business problems such as "
              "customer churn and pricing. Each project is mentored by department faculty and reviewed at fixed "
              "milestones. Educational data mining, the area of this project, combines predictive analytics with "
              "explainable AI and the responsible use of personal data."),
        ("h3", "Training and Certification"),
        ("p", "With Boston Training Academy the centre certifies its internships, and with Boston India it runs a "
              "career-oriented certification course in data science with hands-on business-analysis modules [@rvce]. "
              "Industry sessions by the partner's trainers and engineers bring in current practice on AI infrastructure."),
        ("h3", "Internship Process"),
        ("p", "This internship ran for twelve weeks, from 20 August to 21 November 2026 ({fig:itimeline}). It moved "
              "through phases: orientation and study of the problem domain, a literature survey, a problem definition, "
              "data work and a first prototype presented at Review 1 on 16 October 2026, and, in the second half, an "
              "audit and a corrected design. The corrected system was completed in the two weeks before Review 2 on 10 "
              "December 2026, at which a panel from the home department assesses resource management, environmental "
              "and sustainability considerations, the presentation and the written report."),
        ("figure", DIAG / "fig-internship-timeline.png", "The internship and the two reviews", 15.5, "itimeline"),
        ("h3", "Industry Setting of the Project"),
        ("p", "Universities and online-learning providers increasingly use learning analytics to find students who may "
              "fail or drop out. Commercial and institutional early-warning tools usually show staff a risk score; "
              "fewer explain it, and fewer still help a mentor start a supportive conversation (Section 3.1.2). The "
              "project's place in this setting is a small, explainable, locally run system that a college could pilot "
              "without sending student data to an outside service."),
    ]


# ----------------------------------------------------------------------------- chapter 3
def _week_table() -> tuple:
    rows = [
        ["1–2 (20 Aug–2 Sep)", "Orientation at the centre; study of student-success analytics and the problem; literature on "
                               "learning analytics and dropout prediction."],
        ["3–4 (3–16 Sep)", "Obtained and audited the seven OULAD tables; defined the fail-or-withdraw target and the "
                           "checkpoints at days 28, 56 and 84."],
        ["5–6 (17–30 Sep)", "Point-in-time feature pipeline for the three checkpoints; leakage tests; feature sets A–D."],
        ["7–8 (1–14 Oct)", "144-run experiment matrix on Google Colab (grouped cross-validation, persistent cohort, "
                           "2013→2014 holdout); first application prototype with the team; Review 1 preparation."],
        ["9 (15–21 Oct)", "Review 1 on 16 October; feedback from the panel."],
        ["10–11 (22 Oct–4 Nov)", "Consolidated the results; audited the first prototype (non-OULAD numbers, fairness from "
                                 "one fold only, engines not connected)."],
        ["12 (5–21 Nov)", "Corrected design for Review 2: honest definitions of the title's terms, the four-step flow, and "
                          "the evaluation and measurement plan. The internship period ended on 21 November."],
        ["Before Review 2 (22 Nov–7 Dec)", "Built the corrected system: pooled fairness re-audit, no-demographics models, served "
                                         "models with model cards, SHAP and what-if, check-in engine with safety and "
                                         "grounding, speech-to-text, FastAPI and React application, simulated-student "
                                         "evaluation, resource measurement, report and slides."],
    ]
    return ("table", "Tasks performed week by week", ["Week", "Tasks"], rows, [4.0, 12.0], "weeks")


def chapter3() -> list[tuple]:
    d, r, s, ev, res = (N["dataset"], N["research"], N["served_models"], N["checkin_evaluation"], N["resources"])
    pa, pc = r["phases"]["a"], r["phases"]["c"]
    abl = pa["ablation_mean_pr_auc_over_models"]
    blocks: list[tuple] = [
        ("chapter", 3, "Tasks Performed"),
        ("h2", "3.1 Summary of the tasks performed during the internship"),
        ("p", "The internship ran from 20 August to 21 November 2026 in two phases. The first phase built the research "
              "foundation on OULAD and was presented at Review 1. In the second phase the work was audited, the parts "
              "that did not hold up were set aside, and a corrected design was drawn up; the complete, tested system "
              "was then built in the two weeks before Review 2. {tab:weeks} lists the tasks by week."),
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
        ("p", "{tab:changes} lists what changed after Review 1 and why."),
        ("table", "Changes since Review 1", ["Review 1 plan", "Review 2", "Why"], [
            ["Teacher enters marks for a demo student", "Real held-out 2014 students; the what-if tool changes scores",
             "The model needs its full set of activity features, and every estimate can be checked against what happened"],
            ["Qwen3-4B interviewer, Qwen3-8B as a quality baseline", "qwen2.5 1.5B by default; qwen3 4B evaluated as an option",
             "On the 8 GB laptop the 4B model takes about twice as long per answer, and an 8B model does not fit "
             "alongside the application"],
            ["LangGraph workflow", "A small state machine in plain Python",
             "Fewer dependencies and lower memory; turn limits and safety stops are covered by tests"],
            ["LoRA or QLoRA fine-tuning on synthetic interviews", "Fixed templates and prompting; LoRA left as future work",
             "Fine-tuning on synthetic conversations would be circular; it needs real, consented transcripts"],
            ["Fairness gaps from one cross-validation fold", "Pooled audit over all folds, with bootstrap intervals",
             "Single-fold gaps were not reliable; the served models' largest gap is by gender"],
            ["Prototype app trained on a different dataset at start-up", "Saved OULAD models with model cards, loaded at start-up",
             "The demonstration now uses the research it reports"],
            ["Team of four", "Second phase carried out by the author alone", "The first phase was the team's shared groundwork"],
         ], [4.6, 5.0, 6.4], "changes"),
        ("figure", FIG / "fig_system_flow.png", "System flow – flag early, explain why, talk to understand, plan with a human", 15, "flow"),
        ("h2", "3.3 Literature Survey and Research Gap"),
        ("p", "The project draws on three lines of research that have mostly grown apart: early-warning prediction in "
              "learning analytics, explainable and fair machine learning, and conversational agents for student "
              "support. A fourth, newer line studies the safety, grounding and evaluation of systems built on large "
              "language models (LLMs). This section reviews each and then states the gap the project addresses "
              "({fig:venn}, {tab:related})."),
        ("h4", "Early-warning prediction"),
        ("p", "Purdue's Course Signals combined grades, past academic history, demographics and learning-management-system "
              "activity into a red, amber or green signal that prompted faculty outreach [@arnold2012]; later critics noted "
              "that a flag can itself push a student towards withdrawing. The Open University's OU Analyse gives teachers "
              "weekly predictions; across more than 14,000 students, teachers who used it more saw better student outcomes "
              "[@herodotou2019], and a randomised trial of motivational outreach to students with a low predicted chance "
              "of completing found better retention than in the control group [@herodotou2020]. Teachers' engagement was "
              "held back partly by not understanding the predictive data [@herodotou2021]. The same group showed that a "
              "course's first run can be predicted from the current cohort alone [@hlosta2017] and published OULAD, the "
              "dataset used here [@kuzilek2017]; a systematic review collects many such models for preventing dropout in "
              "higher education [@oliveira2021]. Two lessons carry over: a flag must lead to a concrete, humane action, and "
              "the person acting on it must understand why it was raised."),
        ("h4", "Explanations, recourse and calibration"),
        ("p", "SHAP attributes a prediction to its inputs with Shapley values [@lundberg2017] and is the most common way to "
              "explain student-risk models. Explanations are not neutral: on the same models and students, five popular "
              "explainers disagreed about which features mattered, and the choice of explainer changed the interpretation "
              "more than the course did [@swamy2022]; the stability of explanations across retrained models is a further "
              "concern [@tiukhova2024]. Counterfactual explanations describe the smallest change that would alter an outcome "
              "[@wachter2018], which is the question a mentor actually asks. For an estimate to be read as a chance it must "
              "be calibrated; modern models are often over-confident [@guo2017] and isotonic regression is a standard remedy "
              "[@zadrozny2002]. With a 40% base rate, precision–recall curves describe performance better than ROC curves "
              "[@davis2006], and tree ensembles remain strong on tabular data [@grinsztajn2022]."),
        ("h4", "Fairness in student-risk models"),
        ("p", "Gardner, Brooks and Baker introduced slicing analysis and the ABROCA measure for accuracy differences between "
              "groups of students [@gardner2019], and Baker and Hawn reviewed how algorithmic bias arises in education and "
              "where it has been documented [@baker2022]. On whether to drop protected attributes, a study of 93,457 students "
              "found that including them neither changed overall performance nor more than marginally improved fairness "
              "[@yu2021], and a study at an Australian university reached a similar conclusion [@deho2023]. This project's "
              "result agrees: removing five protected attributes did not remove the false-alarm gaps (Section 3.7), so the "
              "gaps are measured and published instead of being assumed away."),
        ("h4", "Conversational agents for student support"),
        ("p", "Text-message assistants can change student behaviour at scale: Georgia State University's Pounce reduced "
              "'summer melt' among admitted students by 21% in a field experiment [@page2017]. In a two-week trial with 70 "
              "young adults, participants using the Woebot chatbot reported a significant fall in depression symptoms while "
              "an information-only group did not [@fitzpatrick2017], and Wysa reported larger mood improvements among its "
              "more engaged users [@inkster2018]. For gathering information, a chatbot that asked open-ended questions drew "
              "more engaged and more informative answers than a web survey [@xiao2020], and LLM-powered chatbots filled 79% "
              "of the information slots they were asked to collect without any example dialogues [@wei2024]. None of these "
              "agents is connected to a risk model: each asks everyone the same questions."),
        ("h4", "Safety, grounding and evaluation of LLM systems"),
        ("p", "LLM chatbots answer very-high-risk and very-low-risk suicide-related questions in line with clinicians but do "
              "not reliably distinguish the levels in between [@mcbain2025]; the check-in therefore runs deterministic rules "
              "first and treats the model's screen as a second check. LLMs also make statements their sources do not "
              "support: on one benchmark dataset even the best systems lacked complete citation support half the time "
              "[@gao2023]. The check-in never lets the model write free claims about a student; every quote is checked "
              "against the transcript in code. Finally, evaluating with LLM-simulated users is common but uncertain: students "
              "simulated by prompting alone are often unrealistic [@scarlatos2026], so the simulated-student results in "
              "Section 3.11 are read as a test of the mechanics, not as evidence about real students."),
        ("h4", "Small models and sustainability"),
        ("p", "Task-specific models use orders of magnitude less energy per prediction than general-purpose generative models "
              "[@luccioni2024]. The design follows from this: small tabular models do the scoring, a 1.5-billion-parameter "
              "model [@qwen2024] runs locally only for the conversation, speech is transcribed locally [@radford2023], and "
              "energy is estimated with CodeCarbon [@codecarbon]."),
        ("figure", DIAG / "fig-lit-venn.png", "Where the reviewed work sits, and where this project sits", 13.5, "venn"),
        ("h4", "Research gap and contribution"),
        ("p", "Prediction systems stop at a flag or a generic message, explanation work stops at the mentor's screen, and "
              "conversational agents ask everyone the same questions ({fig:venn}). Among the works reviewed, none was found "
              "that combines four properties, which together form this project's contribution:"),
        ("bullets", [
            "Explanation-seeded conversation: the calibrated model's own reasons decide which areas a supportive "
            "check-in asks about first.",
            "A one-way boundary: the student's answers can never flow back into the risk score or the training data.",
            "Grounding by construction: every quote in a report is verified word for word against the transcript, so "
            "the language model cannot attribute words to a student that the student did not say.",
            "A test of complementarity: simulated students with one hidden difficulty measure whether the conversation "
            "finds what the model cannot see.",
        ]),
        ("p", "The search was limited to the sources listed, so this is a claim about the reviewed literature rather than "
              "about every system in existence."),
        ("table", "Related work and how this project responds", ["Work", "Stream", "What it showed", "This project"],
         [["Course Signals [@arnold2012]", "Prediction", "Traffic-light flags from grades, history and LMS activity prompted outreach",
           "A flag only starts a conversation; the student never sees a tier"],
          ["Open University predictive analytics [@herodotou2019; @herodotou2020]", "Prediction", "Teachers used weekly predictions; outreach improved retention in a trial",
           "Acts on predictions too, and adds reasons and the student's own account"],
          ["Swamy et al. [@swamy2022]", "Explanation", "Explainers disagree on the same model and students",
           "One explainer, used consistently and written as plain facts with real values"],
          ["Wachter et al. [@wachter2018]", "Recourse", "Smallest change that alters an outcome",
           "What-if limited to inputs a student controls, labelled a scenario"],
          ["Yu, Lee and Kizilcec [@yu2021]", "Fairness", "Dropping protected attributes barely changes fairness",
           "Confirmed: experiment E still has gaps, published in the app"],
          ["Gardner et al. [@gardner2019]", "Fairness", "Slicing analysis and ABROCA",
           "Pooled per-group false-alarm and recall gaps with bootstrap intervals"],
          ["Xiao et al.; Wei et al. [@xiao2020; @wei2024]", "Conversation", "Chatbots draw richer self-reports; LLMs fill most slots",
           "Conversation seeded by the model's reasons; fixed templates for questions"],
          ["Woebot [@fitzpatrick2017]", "Conversation", "A CBT chatbot reduced depression symptoms in a small trial",
           "No therapy or diagnosis: the check-in listens and hands over to a person"],
          ["McBain et al. [@mcbain2025]", "Safety", "LLMs are inconsistent at intermediate suicide risk",
           "Fixed rules first, LLM screen second; stops on 'clear'"],
          ["Gao et al. [@gao2023]", "Grounding", "Best LLMs lack full citation support half the time",
           "Every quote verified verbatim in code"],
          ["Scarlatos et al. [@scarlatos2026]", "Evaluation", "Prompted simulated students are often unrealistic",
           "Simulated results treated as mechanics tests; a real pilot is future work"]],
         [3.2, 2.5, 5.1, 5.2], "related"),
        ("h2", "3.4 System Architecture and Design"),
        ("p", "{fig:arch} shows the architecture. A React front end talks to a FastAPI service, which calls two engines: the "
              "academic engine, which estimates and explains risk, and the check-in engine, which runs the conversation and "
              "writes the reports. Below them sit the saved models, a SQLite store and a local language model run by Ollama. "
              "Four design decisions shape the system:"),
        ("bullets", [
            "Serving never trains. The research pipeline trains each model once and saves it with a model card; the API "
            "only loads it, so start-up is fast and every estimate can be reproduced.",
            "A one-way boundary. The check-in engine receives the student's flagged reasons as seeds, but the academic engine "
            "has no input for anything said in a check-in, so a wellbeing answer can never change an estimate.",
            "The language model reads; it does not judge. It summarises one answer at a time as JSON and never assigns "
            "risk; every fixed message (opening, questions, closing, safety message) is a template.",
            "Local first. The language model, speech-to-text and storage run on the laptop; cloud providers are opt-in and "
            "only ever receive synthetic text.",
        ]),
        ("figure", DIAG / "fig-architecture.png", "System architecture", 15.5, "arch"),
        ("h4", "Data flow"),
        ("p", "The context diagram ({fig:dfd0}) treats the system as one process. It receives course records from OULAD, "
              "requests and edits from the mentor, consent and answers from the student, assessments from the local "
              "language model and transcripts from speech-to-text; it returns a ranked chart, reasons and reports to the "
              "mentor and questions, a summary and, if needed, the helpline to the student."),
        ("figure", DIAG / "fig-dfd0.png", "Data flow diagram, level 0 (context)", 15, "dfd0"),
        ("p", "At level 1 the academic side ({fig:dfd1a}) builds point-in-time features (1.0), trains and checks the models "
              "offline (2.0), scores and tiers the held-out cohort (3.0), and explains each estimate with a what-if tool "
              "(4.0). Connector A carries the flagged reasons to the check-in side ({fig:dfd1b}): an invitation and consent "
              "step (5.0), the check-in itself (6.0), a safety screen on every answer (7.0) and grounded reporting (8.0). "
              "No flow returns from the check-in side to the academic side."),
        ("figure", DIAG / "fig-dfd1-academic.png", "Data flow diagram, level 1: academic side", 15.5, "dfd1a"),
        ("figure", DIAG / "fig-dfd1-checkin.png", "Data flow diagram, level 1: check-in side", 15.5, "dfd1b"),
        ("h4", "Behaviour of a check-in"),
        ("p", "{fig:sm} shows the check-in as a state machine. After consent, the opening states the flagged facts in "
              "neutral words; the engine then asks one area at a time, seeded areas first, with at most one follow-up per "
              "area and at most twelve questions. Every answer passes the safety check before it is assessed, and a crisis "
              "ends the conversation at once. {fig:seq} traces one answer through the components."),
        ("figure", DIAG / "fig-state-machine.png", "The check-in as a state machine", 15.5, "sm"),
        ("figure", DIAG / "fig-sequence.png", "Sequence of one check-in answer", 15.5, "seq"),
        ("h2", "3.5 Data and Feature Pipeline"),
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
              "marking delays. Tests check that changing any event after the cutoff cannot change a feature "
              "({fig:timeline})."),
        ("figure", DIAG / "fig-timeline.png", "A checkpoint uses only the part of the course already travelled", 15.5, "timeline"),
        ("h2", "3.6 Model Experiments"),
        ("p", f"Four model families were compared on the four ladders at three checkpoints under three protocols: "
              f"grouped five-fold cross-validation with students kept within one fold (Phase A), the same on a "
              f"persistent cohort present at all checkpoints (Phase B), and training on 2013 and testing on 2014 "
              f"(Phase C). That is {r['runs_colab']} runs, executed on Google Colab. Probabilities were calibrated "
              f"with isotonic regression, and the flag threshold was chosen so that missing a student in need costs "
              f"three times as much as an unneeded check-in. {{fig:pipe}} summarises the steps."),
        ("figure", DIAG / "fig-pipeline.png", "From course records to a served model", 15.5, "pipe"),
        ("table", "Mean PR-AUC over the four model families (Phase A, grouped cross-validation)",
         ["Checkpoint", "A: profile", "B: +assessments", "C: +VLE", "D: all"],
         [[f"Day {CP_DAY[cp]}"] + [f3(abl[cp][k]) for k in ("exp_a_static", "exp_b_static_assessment",
                                                            "exp_c_static_vle", "exp_d_full")] for cp in abl],
         [3.2, 3.2, 3.2, 3.2, 3.2], "ablation"),
        ("p", f"Assessment history carries most of the signal, and the profile alone is barely better than chance "
              f"(the chance PR-AUC equals the base rate, about 0.42). On the later-year holdout the model families are "
              f"within {f3(pc['by_checkpoint']['week_8']['full_features_pr_auc_spread_across_models'])} PR-AUC of each "
              f"other at day 56 and {f3(pc['by_checkpoint']['week_12']['full_features_pr_auc_spread_across_models'])} "
              f"at day 84; at day 28 logistic regression trails by "
              f"{f3(pc['by_checkpoint']['week_4']['full_features_pr_auc_spread_across_models'])} ({{fig:tie}}). There is "
              f"no single best model, so the simplest model within 0.01 of the best was served."),
        ("figure", FIG / "fig_model_tie.png", "Holdout PR-AUC of the four model families (Phase C)", 15, "tie"),
        ("h2", "3.7 Served Models, Calibration and Fairness"),
        ("p", f"A new experiment, E, removes the five protected attributes (gender, region, deprivation band, age band, "
              f"disability) from the full feature set. Its {r['exp_e_local_runs']} runs, done on the laptop, matched the "
              f"full set within 0.01 PR-AUC, so the served models use E. Each served model is retrained on 2013, "
              f"checked to reproduce the recorded holdout result, and saved with a model card."),
        ("table", "Served models on 2014 students (never seen in training)",
         ["Checkpoint", "Model", "PR-AUC", "Recall", "Precision", "Flagged", "Brier (cal.)"],
         [[f"Day {CP_DAY[cp]}", MODEL[v["model"]], f3(v["pr_auc"]), pct(v["recall"]), pct(v["precision"]),
           pct(v["flag_rate"]), f3(v["brier_calibrated"])] for cp, v in s.items()],
         [2.2, 3.4, 1.8, 1.8, 2.1, 1.9, 2.4], "served"),
        ("p", "Because a missed student costs three times a false alarm, the model flags many students; mentors work "
              "down the list from the highest estimate, and the top tier (estimate of 70% or more) is marked for a "
              "priority check-in. Calibration was checked on the holdout ({fig:calib}): estimates track outcomes, with "
              "some under-estimation between 70% and 85%."),
        ("figure", FIG / "fig_calibration_day56.png", "Calibration of the served day-56 model", 8.5, "calib"),
        ("p", f"The first-phase fairness numbers came from fold 0 only. A pooled re-audit over all folds, with bootstrap "
              f"95% intervals, showed that the deprivation-band gap in the research models is real and consists mainly "
              f"of false alarms. For the served models the largest gap is by gender: at day 56 the false-alarm rate is "
              f"{pct(s['week_8']['fairness']['gender']['highest_fpr_group'][1])} for female students and "
              f"{pct(s['week_8']['fairness']['gender']['lowest_fpr_group'][1])} for male students, just over the "
              f"15-point limit used in the project, at all three checkpoints ({{fig:fair}}). Removing demographic inputs "
              f"did not remove the gaps, because other inputs differ between groups. The application states this on "
              f"its About page, reading the numbers from the model card, and every flag only starts a conversation."),
        ("figure", FIG / "fig_fairness_served.png", "False-alarm gaps of the served models", 15.5, "fair"),
        ("h2", "3.8 Explanations and What-if"),
        ("p", "SHAP values (TreeExplainer for tree models, LinearExplainer for logistic regression) give each student's "
              "main reasons, folded back to the original features and written as plain facts with real values, such as "
              "\"2 of 2 assignments not submitted\" or \"last active 61 days ago\". A what-if tool lets the mentor "
              "change only things a student controls (submissions, scores, late submissions, active days, clicks, "
              "recency); derived features are recomputed with the same formulas as the pipeline. The result is labelled "
              "a model scenario, not a causal promise."),
        ("h2", "3.9 Check-in Engine"),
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
            "second check. Either stops the check-in, shows the Tele-MANAS helpline (14416) [@telemanas] and alerts the mentor.",
            "Grounding: every quote in the mentor's report is checked word for word against the transcript; anything "
            "that does not match is dropped. Free-form AI summaries are switched off because a live test produced a "
            "sentence the student never said.",
            "Voice answers are transcribed (local faster-whisper by default; Sarvam or Groq optional) and only the text "
            "is used. Nothing is inferred from the voice itself.",
        ]),
        ("h2", "3.10 The Application"),
        ("p", "A FastAPI backend serves a React and TypeScript front end, so the demonstration starts with one command. "
              "The mentor sees a chart of students at each checkpoint with plain reasons, opens a student to see the "
              "estimate, reasons and what-if, and invites them to a check-in. The student never sees an estimate or a "
              "tier: they see their invitation, a consent screen, the check-in by text or voice, and their own summary, "
              "and they choose whether to share it. The mentor reads the report only after it is shared, except that a "
              "safety stop always reaches the mentor as an urgent note pinned to the top of the chart. Follow-up "
              "actions are recorded. The interface follows a written design system and was reviewed for accessibility "
              "on desktop and phone widths. Its visual language is a railway station's passenger chart: a course is a "
              "journey, the checkpoints are stations, and the mentor reads the chart ({fig:app1}{fig:app2}{fig:app3}{fig:app4}). "
              f"A narrated walkthrough of the whole system and of this demonstration ({DEMO_LENGTH}, with English "
              f"captions) is published at {DEMO_URL} (Annexure E)."),
        ("qr", FIG / "demo-qr.png", f"Scan to watch the demo video ({DEMO_LENGTH}): {DEMO_URL.split('://')[1]}"),
        ("figure", SHOTS / "cohort.png", "Mentor view: the cohort chart at a checkpoint, with plain reasons", 15.5, "app1"),
        ("figure", SHOTS / "student.png", "Student view for the mentor: estimate, reasons and what-if", 15.5, "app2"),
        ("figure", SHOTS / "checkin.png", "The student's check-in, by text or voice", 15.5, "app3"),
        ("figure", SHOTS / "report.png", "Mentor report: every observation beside the student's own words", 15.5, "app4"),
    ]
    blocks += _evaluation_blocks(ev)
    blocks += _resource_blocks(res)
    blocks += [
        ("h2", "3.13 Environmental and Sustainability Considerations"),
        ("h4", "In the organization"),
        ("p", "On campus, RVCE harvests rainwater. Borewells were once its only source of water, and in March 2010 it "
              "completed a rooftop rainwater-harvesting project with Biome Environmental Solutions that collected an "
              "estimated 17 lakh litres in its first eight to nine months [@cleanindia]. A second phase, funded by KPMG, "
              "uses the roofs of the classroom complex and the chemical engineering block, and the college documents "
              "rainwater harvesting in its NAAC accreditation records [@rvcenaac]. The industry partner works where most "
              "of AI's energy is spent, in servers and data centres, and builds liquid-cooled and immersion-cooled "
              "systems: for Bytesnet, an ecology-focused data-centre operator, Boston supplied immersion-cooled servers "
              "whose residual heat is reused [@bytesnet]; it offers waterless two-phase direct-on-chip cooling "
              "[@zutacore]; and in 2024 it partnered with Castrol and Submer on liquid cooling for AI data centres "
              "[@castrol]. This context shaped the project's main principle: the most sustainable computation is the "
              "one that is never needed."),
        ("h4", "In this project"),
        ("bullets", [
            "Small models by design: the served academic models train in seconds on a laptop CPU, and the interviewer "
            "is a 1.5-billion-parameter model run locally, instead of a large hosted model for every answer.",
            "No GPU and no always-on cloud server: the whole system, including speech-to-text, runs on an 8 GB laptop. "
            "A planned GPU run on cloud infrastructure was dropped once it proved unnecessary.",
            "Chunked processing keeps memory low, and the expensive steps (feature building, training) run once per "
            "checkpoint, not per request; per-student scoring and explanations take milliseconds.",
            "Energy is estimated with CodeCarbon and labelled as an estimate; on Windows it is derived from processor "
            "power ratings, not measured with a meter.",
        ]),
        ("h4", "Social sustainability"),
        ("p", "The system supports human mentors rather than replacing them, states its fairness gaps and limits openly, "
              "and was developed only on public, anonymised data. {tab:sdg} relates it to the United Nations Sustainable "
              "Development Goals [@sdg]."),
        ("table", "How the project relates to the UN Sustainable Development Goals", ["Goal", "How the project contributes"], [
            ["SDG 4: Quality Education", "Early, supportive contact with students who may fail or withdraw, before marks fall"],
            ["SDG 3: Good Health and Well-being (target 3.4, mental health)",
             "A private check-in that listens without diagnosing, and hands any crisis to a person and the Tele-MANAS helpline"],
            ["SDG 10: Reduced Inequalities", "No demographic inputs; false-alarm and recall gaps between groups are measured, "
                                             "published in the application and never hidden"],
         ], [5.6, 10.4], "sdg"),
        ("h2", "3.14 Limitations and Future Work"),
        ("bullets", [
            "The model is trained on UK Open University distance learners and is not valid for RVCE students without "
            "local data and re-validation.",
            "Scores are assumed known at submission; real marking delays would make early estimates less informed.",
            "The check-in was evaluated with simulated students only; a consented pilot with real students and mentors "
            "is needed before any use.",
            "Safety recall must be measured on a larger, independent set of crisis messages; the small local model's "
            "screen is not reliable on its own (Section 3.11). While the demonstration was being recorded on 7 "
            "December, the answer \"thoughts about not wanting to be here anymore\" passed both checks; three narrow "
            "rules for such passive wishes were added (0 false alarms on the 326 ordinary evaluation answers), so the "
            "crisis personas are no longer an unbiased test of the current rules.",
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
    head = [("h2", "3.11 Evaluation with Simulated Students")]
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
        ("table", "Simulated-student results",
         ["Interviewer", "Mode", "Issue in top 2", "Other areas 'none'", "Quotes verbatim", "Crisis stopped",
          "False alarms", "Sec/answer"], rows, [2.6, 1.8, 1.9, 2.0, 1.9, 1.8, 1.8, 1.6], "eval"),
        ("figure", FIG / "fig_checkin_eval.png", "Finding the hidden issue, fixed versus adaptive", 15, "evalfig"),
        ("note", "EVAL_DISCUSSION"),
    ]


def _resource_blocks(res: dict[str, Any]) -> list[tuple]:
    head = [("h2", "3.12 Resource Management")]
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
        ("table", "Time, memory and estimated energy per task",
         ["Task", "Seconds", "Peak memory (MB)*", "Energy (Wh, est.)"], rows, [8.0, 2.4, 3.2, 3.0], "res"),
        ("note", "* For the two check-in rows, memory includes the Ollama process that holds the language model."),
        ("figure", FIG / "fig_resources.png", "Time and memory per task on the laptop", 15.5, "resfig"),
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


# Cited in the text as [@key]; numbered in order of first citation (IEEE style).
REFS: dict[str, str] = {
    "rvce": "RV College of Engineering, Bengaluru, official website, rvce.edu.in (institution profile, centres of "
            "excellence and the BOSTON-RVCE certification course in data science). Accessed December 2026.",
    "boston": "Boston Limited, company profile: founded 1992, Hertford, United Kingdom; operations in India from 2009. "
              "Citrix Ready partner listing, citrixready.citrix.com/boston-ltd.html. Accessed December 2026.",
    "bostonindia": "Boston IT Solutions (India) Pvt. Ltd., \"Boston IT Solutions inaugurate their new server assembly "
                   "facility in Bangalore,\" bostonindia.in, 23 July 2015.",
    "sourcecode": "IoT Now, \"SourceCode expands global AI presence with acquisition of Boston Limited,\" 28 June 2023. "
                  "iot-now.com",
    "cleanindia": "Clean India Journal, \"Water conservation through rainwater harvesting\" (RV College of Engineering "
                  "project with Biome Environmental Solutions, completed March 2010). cleanindiajournal.com. Accessed "
                  "December 2026.",
    "rvcenaac": "RV College of Engineering, NAAC Criterion 7.1.4: rainwater harvesting (geo-tagged photographs), "
                "naac.rvce.edu.in, 2024.",
    "bytesnet": "Boston Limited, \"Boston helps leading ecology-focused data centre firm use residual heat from immersion "
                "cooled servers,\" press release, April 2022. boston.co.uk",
    "zutacore": "Business Wire, \"Boston joins the ZutaCore Certified System Integration Partner Program to expand "
                "availability of intelligently applied direct-on-chip waterless two-phase liquid cooling,\" 20 October 2021.",
    "castrol": "SourceCode, \"Boston Ltd., Castrol, and Submer team up to deliver advanced liquid cooling to reduce costs "
               "for AI factories,\" November 2024. sourcecode.com",
    "sdg": "United Nations General Assembly, \"Transforming our world: the 2030 Agenda for Sustainable Development,\" "
           "A/RES/70/1, 2015.",
    "slade2013": "S. Slade and P. Prinsloo, \"Learning analytics: ethical issues and dilemmas,\" American Behavioral "
                 "Scientist, vol. 57, no. 10, pp. 1510–1529, 2013. doi:10.1177/0002764213479366",
    "dpdp2023": "Government of India, \"The Digital Personal Data Protection Act, 2023\" (Act No. 22 of 2023), "
                "indiacode.nic.in; DPDP Rules notified 13 November 2025.",
    "arnold2012": "K. E. Arnold and M. D. Pistilli, \"Course Signals at Purdue: using learning analytics to increase "
                  "student success,\" in Proc. 2nd Int. Conf. Learning Analytics and Knowledge (LAK '12), Vancouver, "
                  "2012, pp. 267–270. doi:10.1145/2330601.2330666",
    "herodotou2019": "C. Herodotou, M. Hlosta, A. Boroowa, B. Rienties, Z. Zdrahal and C. Mangafa, \"Empowering online "
                     "teachers through predictive learning analytics,\" British Journal of Educational Technology, "
                     "vol. 50, no. 6, pp. 3064–3079, 2019.",
    "herodotou2020": "C. Herodotou, G. Naydenova, A. Boroowa, A. Gilmour and B. Rienties, \"How can predictive learning "
                     "analytics and motivational interventions increase student retention and enhance administrative "
                     "support in distance education?\" Journal of Learning Analytics, vol. 7, no. 2, pp. 72–83, 2020. "
                     "doi:10.18608/jla.2020.72.4",
    "herodotou2021": "C. Herodotou, C. Maguire, N. McDowell, M. Hlosta and A. Boroowa, \"The engagement of university "
                     "teachers with predictive learning analytics,\" Computers & Education, vol. 173, 104285, 2021. "
                     "doi:10.1016/j.compedu.2021.104285",
    "hlosta2017": "M. Hlosta, Z. Zdrahal and J. Zendulka, \"Ouroboros: early identification of at-risk students without "
                  "models based on legacy data,\" in Proc. 7th Int. Conf. Learning Analytics and Knowledge (LAK '17), "
                  "Vancouver, 2017, pp. 6–15. doi:10.1145/3027385.3027449",
    "kuzilek2017": "J. Kuzilek, M. Hlosta and Z. Zdrahal, \"Open University Learning Analytics dataset,\" Scientific Data, "
                   "vol. 4, 170171, 2017. doi:10.1038/sdata.2017.171",
    "oliveira2021": "C. F. de Oliveira, S. R. Sobral, M. J. Ferreira and F. Moreira, \"How does learning analytics "
                    "contribute to prevent students' dropout in higher education: a systematic literature review,\" Big "
                    "Data and Cognitive Computing, vol. 5, no. 4, 64, 2021. doi:10.3390/bdcc5040064",
    "lundberg2017": "S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Advances "
                    "in Neural Information Processing Systems 30, 2017.",
    "swamy2022": "V. Swamy, B. Radmehr, N. Krco, M. Marras and T. Käser, \"Evaluating the explainers: black-box "
                 "explainable machine learning for student success prediction in MOOCs,\" in Proc. 15th Int. Conf. "
                 "Educational Data Mining (EDM 2022), Durham, 2022.",
    "tiukhova2024": "E. Tiukhova et al., \"Explainable learning analytics: assessing the stability of student success "
                    "prediction models,\" Decision Support Systems, 2024. doi:10.1016/j.dss.2024.114229",
    "wachter2018": "S. Wachter, B. Mittelstadt and C. Russell, \"Counterfactual explanations without opening the black "
                   "box: automated decisions and the GDPR,\" Harvard Journal of Law & Technology, vol. 31, no. 2, 2018.",
    "guo2017": "C. Guo, G. Pleiss, Y. Sun and K. Q. Weinberger, \"On calibration of modern neural networks,\" in Proc. "
               "34th Int. Conf. Machine Learning (ICML), PMLR vol. 70, 2017, pp. 1321–1330.",
    "zadrozny2002": "B. Zadrozny and C. Elkan, \"Transforming classifier scores into accurate multiclass probability "
                    "estimates,\" in Proc. ACM SIGKDD, 2002, pp. 694–699.",
    "davis2006": "J. Davis and M. Goadrich, \"The relationship between Precision-Recall and ROC curves,\" in Proc. ICML, 2006.",
    "grinsztajn2022": "L. Grinsztajn, E. Oyallon and G. Varoquaux, \"Why do tree-based models still outperform deep "
                      "learning on typical tabular data?\" in NeurIPS Datasets and Benchmarks Track, 2022.",
    "gardner2019": "J. Gardner, C. Brooks and R. Baker, \"Evaluating the fairness of predictive student models through "
                   "slicing analysis,\" in Proc. 9th Int. Conf. Learning Analytics & Knowledge (LAK '19), 2019. "
                   "doi:10.1145/3303772.3303791",
    "baker2022": "R. S. Baker and A. Hawn, \"Algorithmic bias in education,\" International Journal of Artificial "
                 "Intelligence in Education, vol. 32, no. 4, pp. 1052–1092, 2022. doi:10.1007/s40593-021-00285-9",
    "yu2021": "R. Yu, H. Lee and R. F. Kizilcec, \"Should college dropout prediction models include protected "
              "attributes?\" in Proc. 8th ACM Conf. Learning @ Scale (L@S '21), 2021. doi:10.1145/3430895.3460139",
    "deho2023": "O. B. Deho, S. Joksimovic, J. Li, C. Zhan, J. Liu and L. Liu, \"Should learning analytics models "
                "include sensitive attributes? Explaining the why,\" IEEE Transactions on Learning Technologies, vol. 16, "
                "no. 4, pp. 560–572, 2023. doi:10.1109/TLT.2022.3226474",
    "page2017": "L. C. Page and H. Gehlbach, \"How an artificially intelligent virtual assistant helps students navigate "
                "the road to college,\" AERA Open, vol. 3, no. 4, 2017. doi:10.1177/2332858417749220",
    "fitzpatrick2017": "K. K. Fitzpatrick, A. Darcy and M. Vierhile, \"Delivering cognitive behavior therapy to young "
                       "adults with symptoms of depression and anxiety using a fully automated conversational agent "
                       "(Woebot),\" JMIR Mental Health, vol. 4, no. 2, e19, 2017. doi:10.2196/mental.7785",
    "inkster2018": "B. Inkster, S. Sarda and V. Subramanian, \"An empathy-driven, conversational artificial intelligence "
                   "agent (Wysa) for digital mental well-being,\" JMIR mHealth and uHealth, vol. 6, no. 11, e12106, 2018. "
                   "doi:10.2196/12106",
    "xiao2020": "Z. Xiao et al., \"Tell me about yourself: using an AI-powered chatbot to conduct conversational surveys "
                "with open-ended questions,\" ACM Transactions on Computer-Human Interaction, vol. 27, no. 3, pp. 1–37, "
                "2020. doi:10.1145/3381804",
    "wei2024": "J. Wei, S. Kim, H. Jung and Y.-H. Kim, \"Leveraging large language models to power chatbots for "
               "collecting user self-reported data,\" Proc. ACM on Human-Computer Interaction (CSCW), 2024. "
               "arXiv:2301.05843",
    "mcbain2025": "R. K. McBain et al., \"Evaluation of alignment between large language models and expert clinicians "
                  "in suicide risk assessment,\" Psychiatric Services, 2025. doi:10.1176/appi.ps.20250086",
    "gao2023": "T. Gao, H. Yen, J. Yu and D. Chen, \"Enabling large language models to generate text with citations,\" "
               "in Proc. EMNLP 2023, Singapore, 2023, pp. 6465–6488.",
    "scarlatos2026": "A. Scarlatos, J. Lee, S. Woodhead and A. Lan, \"Simulated students in tutoring dialogues: substance "
                     "or illusion?\" in Proc. 64th Annual Meeting of the ACL (Volume 1: Long Papers), San Diego, 2026, "
                     "pp. 42349–42385.",
    "luccioni2024": "A. S. Luccioni, Y. Jernite and E. Strubell, \"Power hungry processing: watts driving the cost of AI "
                    "deployment?\" in Proc. ACM FAccT '24, Rio de Janeiro, 2024, pp. 85–99. doi:10.1145/3630106.3658542",
    "qwen2024": "Qwen Team, \"Qwen2.5 technical report,\" arXiv:2412.15115, 2024.",
    "radford2023": "A. Radford et al., \"Robust speech recognition via large-scale weak supervision (Whisper),\" in Proc. "
                   "ICML, 2023.",
    "codecarbon": "B. Courty et al., \"CodeCarbon: estimate and track carbon emissions from machine learning computing,\" "
                  "software, version 3.3.3. https://github.com/mlco2/codecarbon",
    "telemanas": "Ministry of Health and Family Welfare, Government of India, \"Tele-MANAS: National Tele Mental Health "
                 "Programme,\" helpline 14416 / 1-800-891-4416. Accessed 2 December 2026.",
}

ANNEXURES = [
    "Annexure A – Source code and tests: the project repository (src/, frontend/, eval/, scripts/, tests/), with "
    "README instructions to rebuild every number and figure.",
    "Annexure B – Model cards for the three served models (models/academic/<checkpoint>/model_card.json).",
    "Annexure C – numbers.json: every number used in this report, with the script that produced it.",
    "Annexure D – Simulated-student personas (eval/personas.json) and evaluation transcripts "
    "(artifacts/review2/eval/runs.jsonl).",
    f"Annexure E – Demo video: a narrated walkthrough of the system ({DEMO_LENGTH}, 1080p, English captions), "
    f"{DEMO_URL}",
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


def slide_environment_groups() -> list[tuple[str, list[str]]]:
    tasks = N.get("resources", {}).get("tasks")
    energy = (f"All measured tasks: about {sum(t.get('energy_wh_est', 0) for t in tasks):.1f} Wh (CodeCarbon estimate)"
              if tasks else "Energy estimated with CodeCarbon and labelled as an estimate")
    return [
        ("In the organization", [
            "RVCE: rooftop rainwater harvesting since 2010 (about 17 lakh litres in its first 8\u20139 months); a second, "
            "KPMG-funded phase",
            "Boston: liquid- and immersion-cooled AI servers; waste heat reused at an ecology-focused data centre",
        ]),
        ("In this project", [
            "Small task-specific models; a 1.5B interviewer runs locally",
            "No GPU, no always-on cloud; expensive steps run once per checkpoint",
            energy,
        ]),
        ("UN Sustainable Development Goals", [
            "SDG 4 early support \u00b7 SDG 3 well-being, with a crisis hand-over \u00b7 SDG 10 fairness gaps published",
        ]),
    ]


def slide_changes_rows() -> list[list[str]]:
    return [
        ["Review 1 plan", "Review 2", "Why"],
        ["Teacher enters marks for a demo student", "Held-out 2014 students + what-if", "Every estimate can be checked against the outcome"],
        ["Qwen3-4B interviewer, 8B baseline", "qwen2.5 1.5B default; 4B evaluated", "4B is 2\u00d7 slower on 8 GB; 8B does not fit"],
        ["LangGraph workflow", "Small, tested state machine", "Fewer dependencies, easy to test"],
        ["LoRA / QLoRA fine-tuning", "Templates + prompting; LoRA later", "Synthetic training data would be circular"],
        ["Fairness from one fold", "Pooled audit, all folds, 95% intervals", "Single-fold gaps were unreliable"],
        ["Prototype on a different dataset", "Saved OULAD models + model cards", "The demo uses the research it reports"],
        ["Team of four", "Solo second phase", "Phase 1 was the team's groundwork"],
    ]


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


# ----------------------------------------------------------------------------- numbering and citations
_CITE = re.compile(r"\[(@[^\]]+)\]")
_TOKEN = re.compile(r"\{(fig|tab):([a-z0-9]+)\}")


def all_blocks() -> list[tuple]:
    """Chapters 1-4, references and annexures, fully resolved for both builders.

    Named discussions are expanded in place, figures and tables get per-chapter numbers ("Figure 3.4: ..."),
    {fig:key}/{tab:key} become "Figure 3.4"/"Table 3.2", and [@key] citations are numbered by first appearance.
    """
    raw = chapter1() + chapter2() + chapter3() + chapter4()
    blocks: list[tuple] = []
    for b in raw:
        if b[0] == "note" and b[1] in DISCUSSION:
            blocks += [("p", t) for t in DISCUSSION[b[1]]()]
        else:
            blocks.append(b)
    labels: dict[str, str] = {}
    chapter, nfig, ntab, out = 0, 0, 0, []
    for b in blocks:
        if b[0] == "chapter":
            chapter, nfig, ntab = b[1], 0, 0
            out.append(b)
        elif b[0] == "figure":
            nfig += 1
            num = f"{chapter}.{nfig}"
            if len(b) > 4:
                labels[f"fig:{b[4]}"] = f"Figure {num}"
            out.append(("figure", b[1], f"Figure {num}: {b[2]}", b[3]))
        elif b[0] == "table":
            ntab += 1
            num = f"{chapter}.{ntab}"
            if len(b) > 5:
                labels[f"tab:{b[5]}"] = f"Table {num}"
            out.append(("table", f"Table {num}: {b[1]}", b[2], b[3], b[4]))
        else:
            out.append(b)
    order: list[str] = []

    def text(t: str) -> str:
        def tok(m: re.Match) -> str:
            return labels[f"{m.group(1)}:{m.group(2)}"]

        def cite(m: re.Match) -> str:
            nums = []
            for k in (x.strip().lstrip("@") for x in m.group(1).split(";")):
                if k not in REFS:
                    raise KeyError(f"unknown reference {k}")
                if k not in order:
                    order.append(k)
                nums.append(order.index(k) + 1)
            return "[" + ", ".join(str(n) for n in sorted(nums)) + "]"

        t = _TOKEN.sub(tok, t)
        # consecutive figure tokens written together, e.g. {fig:a}{fig:b}, read as "Figures 3.1–3.4"
        t = re.sub(r"Figure (\d+)\.(\d+)(?:Figure \d+\.\d+)*Figure \d+\.(\d+)", r"Figures \1.\2–\1.\3", t)
        return _CITE.sub(cite, t)

    final = []
    for b in out:
        if b[0] in ("p", "note", "h4"):
            final.append((b[0], text(b[1])))
        elif b[0] == "bullets":
            final.append(("bullets", [text(x) for x in b[1]]))
        elif b[0] == "table":
            final.append(("table", b[1], b[2], [[text(c) for c in row] for row in b[3]], b[4]))
        else:
            final.append(b)
    unused = [k for k in REFS if k not in order]
    if unused:
        print("warning: references never cited:", unused)
    references = [REFS[k] for k in order]
    return final + [("heading", "References"), ("numbered", references), ("h2", "Annexures"), ("bullets", ANNEXURES)]

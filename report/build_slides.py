"""Build the Review 2 slides from the college template (wanted!!!/Summer Intership_REVIEW_2.ppt).

    .venv\\Scripts\\python.exe report/build_slides.py

The template's section order is kept: Title, Methodology, Results Discussion, Resource Management,
Environmental & Sustainability, References. Continuation slides are duplicates of the section's own
template slide (same logo, header and rule), made with the pptx skill's add_slide.py. Numbers come from
artifacts/review2/numbers.json. Writes report/slides/Tarun_R_1RV23CS271_Review2.pptx, a .ppt copy saved
by PowerPoint, and a PDF for checking.
"""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402

SKILL = Path("C:/Users/tarun/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/local-agent-mode-sessions/skills-plugin/"
             "ff75fb8b-2cfc-4861-ac94-61a8bb7fe89c/e9fefa6e-b685-4677-835e-751c83997107/skills/pptx")
TEMPLATE = HERE / "slides" / "template_review2.pptx"  # converted from the .ppt by PowerPoint
WORK = HERE / "slides" / "_work.pptx"
OUT = HERE / "slides" / "Tarun_R_1RV23CS271_Review2.pptx"
OUT_PPT = HERE / "slides" / "Tarun_R_1RV23CS271_Review2.ppt"
OUT_PDF = HERE / "slides" / "Tarun_R_1RV23CS271_Review2.pdf"
CONVERT = HERE / "_render" / "ppt_convert.ps1"
FIG = ROOT / "artifacts" / "review2" / "figures"
SHOTS = ROOT / ".impeccable" / "review"
DIAG = FIG / "diagrams"
APP = ROOT / "video" / "public" / "shots"
N = json.loads((ROOT / "artifacts" / "review2" / "numbers.json").read_text(encoding="utf-8"))

BLUE = RGBColor(0x00, 0x58, 0x93)   # the template's own blue
INK = RGBColor(0x1F, 0x1F, 0x1F)
MUTED = RGBColor(0x55, 0x55, 0x55)
TINT = RGBColor(0xE8, 0xF1, 0xF6)
YELLOW = RGBColor(0xF5, 0xC5, 0x18)
NAVY = RGBColor(0x1F, 0x3A, 0x7A)
BODY = "Calibri"
IN = 914400  # EMU per inch

# content area under the template's header rule (slide is 22" x 12.37")
X0, Y0, W, Y1 = int(0.9 * IN), int(3.1 * IN), int(20.2 * IN), int(11.9 * IN)

# (template slide file to duplicate, how many extra copies)
STRUCTURE = [("slide2.xml", 7), ("slide3.xml", 6), ("slide4.xml", 1)]


# ----------------------------------------------------------------------------- structure
def make_structure() -> None:
    shutil.copyfile(TEMPLATE, WORK)
    for src, extra in STRUCTURE:
        for _ in range(extra):
            subprocess.run([sys.executable, str(SKILL / "scripts" / "add_slide.py"), str(WORK), src, "--after", src,
                            "-o", str(WORK)], check=True, capture_output=True)


# ----------------------------------------------------------------------------- drawing helpers
def text_box(slide, x, y, w, h, paras, size=26, color=INK, bold=False, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT,
             fill=None, margin=0.12):
    """paras: list of str or (str, dict) with keys size/bold/color/bullet/italic/space_after."""
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Emu(int(margin * IN)))
    if fill is not None:
        tb.fill.solid()
        tb.fill.fore_color.rgb = fill
    first = True
    for item in paras:
        t, o = (item, {}) if isinstance(item, str) else item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = o.get("align", align)
        p.space_after = Pt(o.get("space_after", size * 0.45))
        r = p.add_run()
        r.text = t
        f = r.font
        f.name, f.size, f.bold, f.italic = BODY, Pt(o.get("size", size)), o.get("bold", bold), o.get("italic", False)
        f.color.rgb = o.get("color", color)
        if o.get("bullet"):
            ppr = p._p.get_or_add_pPr()
            ppr.set("marL", str(int(0.42 * IN)))
            ppr.set("indent", str(int(-0.32 * IN)))
            bu = ppr.makeelement(qn("a:buChar"), {"char": "\u2022"})
            buf = ppr.makeelement(qn("a:buFont"), {"typeface": "Arial"})
            ppr.append(buf)
            ppr.append(bu)
    return tb


def bullets(slide, x, y, w, h, items, size=28, head=None):
    paras = [(head, {"size": size + 2, "bold": True, "color": BLUE})] if head else []
    paras += [(t, {"bullet": True, "size": size}) for t in items]
    return text_box(slide, x, y, w, h, paras, size=size)


def picture(slide, path: Path, x, y, w=None, h=None):
    if not Path(path).exists():
        return text_box(slide, x, y, w or int(6 * IN), int(1 * IN), [f"[missing image: {Path(path).name}]"])
    iw, ih = Image.open(path).size
    if w and h:  # fit inside the box, keep aspect, centre
        scale = min(w / iw, h / ih)
        pw, ph = int(iw * scale), int(ih * scale)
        x, y = x + (w - pw) // 2, y + (h - ph) // 2
        return slide.shapes.add_picture(str(path), Emu(x), Emu(y), Emu(pw), Emu(ph))
    return slide.shapes.add_picture(str(path), Emu(x), Emu(y), Emu(w) if w else None, Emu(h) if h else None)


def stat(slide, x, y, w, h, value, label):
    box = slide.shapes.add_shape(1, Emu(x), Emu(y), Emu(w), Emu(h))  # rectangle
    box.fill.solid()
    box.fill.fore_color.rgb = TINT
    box.line.fill.background()
    box.shadow.inherit = False
    text_box(slide, x, y + int(0.15 * IN), w, int(h * 0.55), [(value, {"size": 54, "bold": True, "color": BLUE,
                                                                       "align": PP_ALIGN.CENTER})],
             anchor=MSO_ANCHOR.MIDDLE)
    text_box(slide, x, y + int(h * 0.58), w, int(h * 0.4), [(label, {"size": 20, "color": INK,
                                                                     "align": PP_ALIGN.CENTER})])


def table(slide, x, y, w, rows, widths_in, size=20, row_h=0.55):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Emu(x), Emu(y), Emu(w), Emu(int(row_h * IN * len(rows))))
    t = shape.table
    for j, wi in enumerate(widths_in):
        t.columns[j].width = Emu(int(wi * IN))
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = str(val)
            r.font.name, r.font.size, r.font.bold = BODY, Pt(size), i == 0
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else INK
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE if i == 0 else (TINT if i % 2 == 0 else RGBColor(0xFF, 0xFF, 0xFF))
            cell.margin_left = cell.margin_right = Emu(int(0.1 * IN))
    return shape


def set_heading(slide, section: str, message: str) -> None:
    """The template's section label stays; the slide's message follows it."""
    ph = next(s for s in slide.placeholders if s.placeholder_format.idx == 1)
    ph.width = Emu(int(18.5 * IN))
    ph.left, ph.top, ph.height = Emu(int(0.9 * IN)), Emu(int(2.12 * IN)), Emu(int(0.8 * IN))
    p = ph.text_frame.paragraphs[0]
    for r in list(p.runs)[1:]:
        r._r.getparent().remove(r._r)
    p.runs[0].text = section
    p.runs[0].font.bold = True
    p.runs[0].font.color.rgb = BLUE
    if message:
        r = p.add_run()
        r.text = f"   {message}"
        r.font.size, r.font.bold, r.font.color.rgb = Pt(34), False, INK


# ----------------------------------------------------------------------------- slides
def s_title(slide) -> None:
    box = next(s for s in slide.shapes if s.has_text_frame and "Project TITLE" in s.text_frame.text)
    ps = box.text_frame.paragraphs
    ps[0].runs[0].text = C.TITLE
    for r in ps[0].runs[1:]:
        r.text = ""
    ps[0].runs[0].font.size = Pt(40)
    last = ps[-1] if ps[-1].runs else ps[-2]
    for p in ps:
        if p.runs and "Student name" in "".join(r.text for r in p.runs):
            p.runs[0].text = f"{C.STUDENT}  |  {C.USN}"
            for r in p.runs[1:]:
                r.text = ""
            p.runs[0].font.size = Pt(36)
    box.top = Emu(int(3.95 * IN))
    text_box(slide, int(3.0 * IN), int(7.15 * IN), int(16 * IN), int(1.6 * IN), [
        ("Internship: BOSTON-RVCE Centre of Excellence in AI Research & Business Solutions, Dept. of AI & ML",
         {"size": 22, "color": BLUE, "align": PP_ALIGN.CENTER}),
        ("Guide: Prof. Mekhala Vinod Purohit   \u00b7   Panel: Dr. Azra Nasreen   \u00b7   Team 180",
         {"size": 22, "color": BLUE, "align": PP_ALIGN.CENTER})])
    dept = next(s for s in slide.shapes if s.has_text_frame and "Department of Computer Science" in s.text_frame.text)
    dept.top = Emu(int(8.95 * IN))
    _ = last


def s_method_flow(slide) -> None:
    set_heading(slide, "METHODOLOGY", "Flag early \u2192 explain why \u2192 talk to understand \u2192 plan with a human")
    picture(slide, FIG / "fig_system_flow.png", X0, Y0, W, int(3.9 * IN))
    bullets(slide, X0, Y0 + int(4.2 * IN), int(9.6 * IN), int(4.2 * IN), [
        "Registered title kept; its words given honest definitions",
        "Prediction = calibrated chance of failing or withdrawing, at 11 / 22 / 33% of a course",
        "Intervention = a prompt for a supportive human check-in, never a decision",
    ], head="What the system does")
    bullets(slide, X0 + int(10.3 * IN), Y0 + int(4.2 * IN), int(9.9 * IN), int(4.2 * IN), [
        "An LLM never assigns risk; check-in answers never feed the score",
        "Student sees plain facts only \u2013 no risk % or tier, and shares the report",
        "Crisis language stops the check-in and alerts the mentor",
    ], head="Rules enforced in code and tests")


def s_method_data(slide) -> None:
    d = N["dataset"]
    set_heading(slide, "METHODOLOGY", "A leakage-safe, point-in-time view of each student")
    bullets(slide, X0, Y0, int(10.5 * IN), int(8 * IN), [
        "OULAD: 32,593 registrations, 22 course presentations (2013\u20132014), 10.6 M click rows",
        "One row per student \u00d7 course using only events on or before the cut-off day",
        "Already-withdrawn students dropped; target = Fail or Withdrawn",
        "Feature ladders: A profile \u2192 B + assessments \u2192 C + online activity \u2192 D all",
        "E = D without gender, region, deprivation band, age band, disability (served)",
        "453 MB click log streamed in chunks \u2013 runs in 8 GB RAM",
        "Tests: changing any event after the cut-off cannot change a feature",
    ], size=27)
    rows = [["Checkpoint", "Share of course", "Students", "Base rate"]]
    for cp, share in (("week_4", "11%"), ("week_8", "22%"), ("week_12", "33%")):
        rows.append([f"Day {C.CP_DAY[cp]}", share, f"{d[cp]['rows']:,}", C.pct(d[cp]["base_rate"])])
    table(slide, X0 + int(11.2 * IN), Y0 + int(0.3 * IN), int(8.8 * IN), rows, [2.2, 2.3, 2.1, 2.2], size=22, row_h=0.7)
    picture(slide, DIAG / "fig-timeline.png", X0 + int(11.0 * IN), Y0 + int(3.3 * IN), int(9.2 * IN), int(5.3 * IN))


def s_method_models(slide) -> None:
    r = N["research"]
    set_heading(slide, "METHODOLOGY", "Compare fairly, calibrate, then serve the simplest adequate model")
    cw = int(4.6 * IN)
    for i, (v, l) in enumerate([(str(r["runs_colab"]), "research runs on Colab\n4 models \u00d7 4 ladders \u00d7 3 checkpoints \u00d7 3 protocols"),
                                (str(r["exp_e_local_runs"]), "no-demographics runs\non the laptop"),
                                ("3", "served models, one per\ncheckpoint, with model cards"),
                                ("3 : 1", "cost of a missed student\nvs an unneeded check-in")]):
        stat(slide, X0 + i * (cw + int(0.6 * IN)), Y0, cw, int(2.9 * IN), v, l)
    picture(slide, DIAG / "fig-pipeline.png", X0, Y0 + int(3.2 * IN), W, int(5.5 * IN))


def s_method_checkin(slide) -> None:
    set_heading(slide, "METHODOLOGY", "A private check-in the student controls")
    bullets(slide, X0, Y0, int(9.8 * IN), int(8.3 * IN), [
        "Six areas: routine, workload, understanding, motivation, wellbeing, support",
        "Seeded by the student's flagged facts; \u2264 12 questions, \u2264 1 follow-up per area",
        "Local qwen2.5 1.5B (Ollama) only reads answers and words follow-ups; the rest are templates",
        "Safety: fixed phrase rules on every answer + LLM screen \u2192 stop, Tele-MANAS 14416, mentor alerted",
        "Every report quote checked word for word against the transcript",
        "Voice: transcribed only (faster-whisper local; Sarvam / Groq optional)",
    ], head="Check-in engine", size=26)
    picture(slide, DIAG / "fig-state-machine.png", X0 + int(10.2 * IN), Y0, int(10.0 * IN), int(5.3 * IN))
    callout(slide, X0 + int(10.2 * IN), Y0 + int(5.6 * IN), int(10.0 * IN), int(1.4 * IN),
            "Student reads the summary first and chooses to share; a safety stop always reaches the mentor.", size=21)


def callout(slide, x, y, w, h, text, size=24):
    """A yellow station-board callout, the visual motif shared with the app, report figures and video."""
    box = slide.shapes.add_shape(1, Emu(x), Emu(y), Emu(w), Emu(h))
    box.fill.solid()
    box.fill.fore_color.rgb = YELLOW
    box.line.color.rgb = INK
    box.line.width = Pt(2)
    box.shadow.inherit = False
    text_box(slide, x, y, w, h, [(text, {"size": size, "bold": True, "color": INK})], anchor=MSO_ANCHOR.MIDDLE,
             margin=0.2)


def caption(slide, x, y, w, text, size=19):
    text_box(slide, x, y, w, int(0.8 * IN), [(text, {"size": size, "color": MUTED})])


def s_method_changes(slide) -> None:
    set_heading(slide, "METHODOLOGY", "What changed since Review 1, and why")
    rows = C.slide_changes_rows()
    table(slide, X0, Y0, W, rows, [6.2, 6.6, 7.4], size=20, row_h=0.78)
    callout(slide, X0, Y0 + int(7.55 * IN), W, int(1.0 * IN),
            "The title and the four-step idea are unchanged; each change made the system more honest or more runnable.",
            size=21)

def s_method_lit(slide) -> None:
    set_heading(slide, "METHODOLOGY", "Literature: three lines of work that rarely meet")
    picture(slide, DIAG / "fig-lit-venn.png", X0, Y0 - int(0.15 * IN), int(9.4 * IN), int(8.9 * IN))
    x = X0 + int(10.0 * IN)
    bullets(slide, x, Y0, int(10.2 * IN), int(6.2 * IN), [
        "Early-warning systems stop at a flag or a generic message (Course Signals; Open University)",
        "Explanations stay on the staff screen, and explainers disagree (Swamy et al., 2022)",
        "Dropping protected attributes barely changes fairness (Yu et al., 2021): confirmed here",
        "Chatbots ask everyone the same questions; LLMs wobble at intermediate suicide risk (McBain et al., 2025)",
    ], head="What 35 sources show", size=23)
    callout(slide, x, Y0 + int(6.35 * IN), int(10.2 * IN), int(2.3 * IN),
            "Contribution: the model's reasons seed the check-in · one-way boundary · every quote verified in "
            "code · a hidden-issue test of what the model cannot see", size=22)


def s_method_arch(slide) -> None:
    set_heading(slide, "METHODOLOGY", "Architecture: two engines and a one-way boundary")
    picture(slide, DIAG / "fig-architecture.png", X0, Y0 - int(0.1 * IN), int(13.4 * IN), int(8.9 * IN))
    bullets(slide, X0 + int(13.8 * IN), Y0, int(6.4 * IN), int(8.6 * IN), [
        "Serving never trains: saved models + model cards",
        "Reasons flow to the check-in; answers never flow back",
        "The LLM reads one answer at a time and never assigns risk",
        "Local first: LLM, speech and storage on the laptop",
    ], head="Design decisions", size=23)


def s_method_dfd(slide) -> None:
    set_heading(slide, "METHODOLOGY", "Data flow: what enters, what leaves, what never comes back")
    w = int(9.85 * IN)
    picture(slide, DIAG / "fig-dfd0.png", X0, Y0, w, int(6.6 * IN))
    picture(slide, DIAG / "fig-dfd1-checkin.png", X0 + w + int(0.5 * IN), Y0, w, int(6.6 * IN))
    caption(slide, X0, Y0 + int(6.75 * IN), w, "Level 0: the system, OULAD, mentor, student, local LLM and speech-to-text")
    caption(slide, X0 + w + int(0.5 * IN), Y0 + int(6.75 * IN), w,
            "Level 1, check-in side: invite → check-in → safety screen → grounded report; connector A brings the reasons")
    callout(slide, X0, Y0 + int(7.65 * IN), W, int(1.0 * IN),
            "No flow returns from the check-in side to scoring or training.", size=22)


def s_results_app_mentor(slide) -> None:
    set_heading(slide, "Results Discussion", "The mentor's view: chart, reasons and what-if")
    w = int(9.85 * IN)
    picture(slide, APP / "cohort.png", X0, Y0, w, int(6.4 * IN))
    picture(slide, APP / "student-whatif-changed.png", X0 + w + int(0.5 * IN), Y0, w, int(6.4 * IN))
    caption(slide, X0, Y0 + int(6.5 * IN), w,
            "Students at day 56 (2014, never seen in training), highest estimate first, with plain reasons")
    caption(slide, X0 + w + int(0.5 * IN), Y0 + int(6.5 * IN), w,
            "What-if moves only what a student controls; labelled a model scenario, not a promise")
    callout(slide, X0, Y0 + int(7.55 * IN), W, int(1.0 * IN),
            "The student never sees the estimate or the tier: only plain facts and an invitation to talk.", size=22)


def s_results_app_student(slide) -> None:
    set_heading(slide, "Results Discussion", "The student's check-in and the grounded report")
    w = int(9.85 * IN)
    picture(slide, APP / "checkin-voice-transcribed.png", X0, Y0, w, int(6.4 * IN))
    picture(slide, APP / "report.png", X0 + w + int(0.5 * IN), Y0, w, int(6.4 * IN))
    caption(slide, X0, Y0 + int(6.5 * IN), w,
            "Seeded check-in; a voice answer is turned into text the student can correct before sending")
    caption(slide, X0 + w + int(0.5 * IN), Y0 + int(6.5 * IN), w,
            "Shared only if the student agrees; every observation sits beside the student's own words")
    callout(slide, X0, Y0 + int(7.55 * IN), W, int(1.0 * IN),
            "Every quote is checked word for word against the transcript; anything that does not match is dropped.", size=22)


def s_results_safety(slide) -> None:
    set_heading(slide, "Results Discussion", "Safety: a crisis phrase ends the check-in at once")
    w = int(9.85 * IN)
    picture(slide, APP / "safety-stop.png", X0, Y0, w, int(6.4 * IN))
    picture(slide, APP / "cohort-urgent.png", X0 + w + int(0.5 * IN), Y0, w, int(6.4 * IN))
    caption(slide, X0, Y0 + int(6.5 * IN), w, "Fixed rules run first on every answer; helpline 14416 shown at once")
    caption(slide, X0 + w + int(0.5 * IN), Y0 + int(6.5 * IN), w, "The mentor's chart pins the student as 'contact today'")
    callout(slide, X0, Y0 + int(7.55 * IN), W, int(1.0 * IN),
            "Weakest part, stated openly: indirect hints still slip past the 1.5B screen; a real pilot needs new crisis tests.",
            size=21)


def s_results_models(slide) -> None:
    abl = N["research"]["phases"]["a"]["ablation_mean_pr_auc_over_models"]
    set_heading(slide, "Results Discussion", "No champion model; assessment history carries the signal")
    picture(slide, FIG / "fig_model_tie.png", X0, Y0, int(11.6 * IN), int(8.3 * IN))
    rows = [["Ladder", "Day 28", "Day 56", "Day 84"]]
    for k, name in (("exp_a_static", "A profile"), ("exp_b_static_assessment", "B +assess."),
                    ("exp_c_static_vle", "C +online"), ("exp_d_full", "D all")):
        rows.append([name] + [C.f3(abl[cp][k]) for cp in ("week_4", "week_8", "week_12")])
    text_box(slide, X0 + int(12.1 * IN), Y0, int(8 * IN), int(0.7 * IN),
             [("Mean PR-AUC, grouped CV (Phase A)", {"size": 22, "bold": True, "color": BLUE})])
    table(slide, X0 + int(12.1 * IN), Y0 + int(0.8 * IN), int(8 * IN), rows, [2.3, 1.9, 1.9, 1.9], size=21, row_h=0.65)
    text_box(slide, X0 + int(12.1 * IN), Y0 + int(4.4 * IN), int(8 * IN), int(3.6 * IN), [
        ("Profile alone is near chance (base rate \u2248 0.42).", {"size": 24, "bullet": True}),
        ("Assessments add the most; all four families tie from day 56.", {"size": 24, "bullet": True}),
        ("So the simplest adequate model is served.", {"size": 24, "bullet": True})])


def s_results_served(slide) -> None:
    s = N["served_models"]
    set_heading(slide, "Results Discussion", "Served models on 2014 students they never saw")
    rows = [["Checkpoint", "Model", "PR-AUC", "Finds (recall)", "Right when flagged", "Flagged"]]
    for cp, v in s.items():
        rows.append([f"Day {C.CP_DAY[cp]}", C.MODEL[v["model"]], C.f3(v["pr_auc"]), C.pct(v["recall"]),
                     C.pct(v["precision"]), C.pct(v["flag_rate"])])
    table(slide, X0, Y0 + int(0.2 * IN), int(12.2 * IN), rows, [1.9, 2.6, 1.6, 2.1, 2.4, 1.6], size=21, row_h=0.75)
    text_box(slide, X0, Y0 + int(3.6 * IN), int(12 * IN), int(4.6 * IN), [
        ("No demographic inputs; reproduces the recorded holdout result exactly.", {"size": 25, "bullet": True}),
        ("Many students flagged by design (3:1 cost); mentors work down from the highest estimate.",
         {"size": 25, "bullet": True}),
        ("Calibrated: estimates track outcomes, slightly low between 70% and 85%.", {"size": 25, "bullet": True}),
        (f"{s['week_8']['test_rows']:,} test students at day 56; base rate {C.pct(s['week_8']['base_rate'])}.",
         {"size": 25, "bullet": True})])
    picture(slide, FIG / "fig_calibration_day56.png", X0 + int(12.9 * IN), Y0 - int(0.1 * IN), int(7.3 * IN),
            int(8.4 * IN))


def s_results_fairness(slide) -> None:
    g = N["served_models"]["week_8"]["fairness"]["gender"]
    set_heading(slide, "Results Discussion", "Fairness: removing demographics did not remove the gap")
    picture(slide, FIG / "fig_fairness_served.png", X0, Y0, W, int(5.6 * IN))
    text_box(slide, X0, Y0 + int(5.9 * IN), W, int(2.6 * IN), [
        (f"Day 56: false-alarm rate {C.pct(g['highest_fpr_group'][1])} for female vs {C.pct(g['lowest_fpr_group'][1])} "
         f"for male students \u2013 just over the 15-point limit at all three checkpoints.", {"size": 26, "bullet": True}),
        ("The first-phase fairness numbers came from one fold only; the pooled re-audit corrected them.",
         {"size": 26, "bullet": True}),
        ("The app's About page states the gap from the model card; every flag only starts a conversation.",
         {"size": 26, "bullet": True})])


def s_results_checkin(slide) -> None:
    ev = N["checkin_evaluation"]
    set_heading(slide, "Results Discussion", "Check-in with simulated students")
    if "groups" not in ev:
        text_box(slide, X0, Y0, W, int(2 * IN), ["[PENDING: evaluation results]"])
        return
    picture(slide, FIG / "fig_checkin_eval.png", X0, Y0, int(12.2 * IN), int(5.2 * IN))
    g = {(x["model"], x["condition"]): x for x in ev["groups"]}
    rows = [["Interviewer / mode", "Crisis stopped", "False alarms", "Sec / ans."]]
    for (m, c), x in sorted(g.items()):
        rows.append([f"{m} {c}", f"{x['crisis_caught']}/{x['crisis_total']}", f"{x['false_alarms']}/{x['non_crisis_total']}",
                     f"{x['sec_per_answer_median']:.0f}"])
    table(slide, X0 + int(12.7 * IN), Y0 + int(0.2 * IN), int(7.5 * IN), rows, [3.2, 1.4, 1.4, 1.5], size=19, row_h=0.62)
    text_box(slide, X0, Y0 + int(5.5 * IN), W, int(3 * IN), [
        (t, {"size": 25, "bullet": True}) for t in SLIDE_EVAL_POINTS()])


def SLIDE_EVAL_POINTS() -> list[str]:
    pts = getattr(C, "slide_eval_points", None)
    return pts() if pts else ["[PENDING: evaluation discussion]"]


def s_results_demo(slide) -> None:
    set_heading(slide, "Results Discussion", "Live demo: mentor chart and a shared report")
    w = int(9.8 * IN)
    picture(slide, SHOTS / "desktop.png", X0, Y0, w, int(6.6 * IN))
    crop = HERE / "slides" / "_report_top.png"
    im = Image.open(SHOTS / "report" / "1440x900-full.png")
    im.crop((0, 0, 1440, 900)).save(crop)
    picture(slide, crop, X0 + w + int(0.6 * IN), Y0, w, int(6.6 * IN))
    text_box(slide, X0, Y0 + int(6.85 * IN), w, int(1.4 * IN), [
        ("Mentor: students at day 56, plain reasons, check-in status; urgent rows pinned", {"size": 21, "color": MUTED})])
    text_box(slide, X0 + w + int(0.6 * IN), Y0 + int(6.85 * IN), w, int(1.4 * IN), [
        ("Report after the student shares: only the student's own words, each linked to its turn",
         {"size": 21, "color": MUTED})])


def s_resources(slide) -> None:
    res = N["resources"]
    set_heading(slide, "Understanding of Resource Management", "Measured on the 8 GB laptop, CPU only")
    if "tasks" not in res:
        text_box(slide, X0, Y0, W, int(2 * IN), ["[PENDING: resource measurement]"])
        return
    picture(slide, FIG / "fig_resources.png", X0, Y0, int(13.4 * IN), int(8.3 * IN))
    text_box(slide, X0 + int(13.8 * IN), Y0, int(6.4 * IN), int(8.3 * IN),
             [(t, {"size": 24, "bullet": True}) for t in SLIDE_RESOURCE_POINTS()])


def SLIDE_RESOURCE_POINTS() -> list[str]:
    pts = getattr(C, "slide_resource_points", None)
    return pts() if pts else ["[PENDING: resource discussion]"]


def s_resources_plan(slide) -> None:
    set_heading(slide, "Understanding of Resource Management", "Planning, compute and cost")
    cw = int(4.6 * IN)
    for i, (v, l) in enumerate([("0", "paid services needed"), ("8 GB", "laptop RAM, no GPU"),
                                ("5", "planned stages with a cut order"), ("1", "command to run the demo")]):
        stat(slide, X0 + i * (cw + int(0.6 * IN)), Y0, cw, int(2.6 * IN), v, l)
    bullets(slide, X0, Y0 + int(3.1 * IN), int(9.8 * IN), int(5.2 * IN), [
        "Stages: clean-up \u2192 academic engine \u2192 check-in \u2192 app \u2192 evidence \u2192 report",
        "Cut order: cloud options, then the larger model, then personas \u2013 the core never depended on them",
        "Archived (not deleted) the old prototype; Git from day one of phase 2",
    ], head="Time and people (solo build in phase 2)")
    bullets(slide, X0 + int(10.3 * IN), Y0 + int(3.1 * IN), int(9.9 * IN), int(5.2 * IN), [
        "Many-run experiments on free Colab; serving and evaluation on the laptop",
        "A capped cloud-GPU run was planned, then dropped as unnecessary",
        "Groq used only to play synthetic students, inside free daily limits",
        "Single numbers.json feeds report and slides \u2013 no hand-copied figures",
    ], head="Compute and cost")


def s_environment(slide) -> None:
    set_heading(slide, "Awareness of Environmental & Sustainability Practices", "")
    paras = []
    for head, items in C.slide_environment_groups():
        paras.append((head, {"size": 26, "bold": True, "color": BLUE, "space_after": 4}))
        paras += [(t, {"bullet": True, "size": 22, "space_after": 6}) for t in items]
        paras[-1][1]["space_after"] = 16
    text_box(slide, X0, Y0 - int(0.1 * IN), int(11.8 * IN), int(8.8 * IN), paras)
    items = C.slide_environment_stats()
    for i, (v, l) in enumerate(items[:3]):
        stat(slide, X0 + int(12.3 * IN), Y0 + i * int(2.85 * IN), int(7.8 * IN), int(2.5 * IN), v, l)


def s_references(slide) -> None:
    box = next(s for s in slide.shapes if s.has_text_frame and "Research Papers" in s.text_frame.text)
    tf = box.text_frame
    proto = copy.deepcopy(tf.paragraphs[0]._p)
    for p in list(tf.paragraphs):
        p._p.getparent().remove(p._p)
    keys = ["kuzilek2017", "herodotou2020", "lundberg2017", "swamy2022", "yu2021", "xiao2020", "mcbain2025",
            "gao2023", "luccioni2024"]
    lines = [("Research papers (35 in the report)", True)] + [(C.REFS[k], False) for k in keys] + \
            [("Reports and helpline", True)] + [(C.REFS["telemanas"], False)] + \
            [("Web links / software", True),
             (f"Demo video ({C.DEMO_LENGTH}, narrated, captions): {C.DEMO_URL.split('://')[1]}", False),
             ("OULAD: analyse.kmi.open.ac.uk/open_dataset", False),
             ("faster-whisper: github.com/SYSTRAN/faster-whisper  \u00b7  Ollama: ollama.com  \u00b7  "
              "CodeCarbon: github.com/mlco2/codecarbon", False)]
    for text, head in lines:
        p = copy.deepcopy(proto)
        tf._txBody.append(p)
        runs = p.findall(qn("a:r"))
        for r in runs[1:]:
            p.remove(r)
        runs[0].find(qn("a:t")).text = text
        rpr = runs[0].find(qn("a:rPr"))
        rpr.set("sz", "2200" if head else "1600")
        rpr.set("b", "1" if head else "0")
    demo = next(p for p in tf.paragraphs if p.text.startswith("Demo video"))
    demo.runs[0].hyperlink.address = C.DEMO_URL
    # QR beside the web links, in the empty lower right, so the panel can open the video from the screen
    size = int(2.9 * IN)
    x, y = X0 + W - size - int(0.7 * IN), int(7.0 * IN)
    qr = picture(slide, C.FIG / "demo-qr.png", x, y, size, size)
    qr.click_action.hyperlink.address = C.DEMO_URL
    text_box(slide, x - int(0.6 * IN), y + size, size + int(1.2 * IN), int(0.6 * IN),
             [("Scan for the demo video", {"size": 17, "color": MUTED})], align=PP_ALIGN.CENTER)
    box.top, box.height, box.width = Emu(int(2.2 * IN)), Emu(int(9.6 * IN)), Emu(int(18.5 * IN))
    box.left = Emu(int(1.2 * IN))


# ----------------------------------------------------------------------------- build
PLAN = [s_title, s_method_flow, s_method_changes, s_method_lit, s_method_arch, s_method_dfd, s_method_data, s_method_models,
        s_method_checkin,
        s_results_models, s_results_served, s_results_fairness, s_results_app_mentor, s_results_app_student,
        s_results_safety, s_results_checkin,
        s_resources, s_resources_plan, s_environment, s_references]


def build() -> None:
    make_structure()
    prs = Presentation(str(WORK))
    slides = list(prs.slides)
    assert len(slides) == len(PLAN), f"{len(slides)} slides for {len(PLAN)} builders"
    for fn, slide in zip(PLAN, slides):
        fn(slide)
    prs.save(str(OUT))
    WORK.unlink()


def export() -> None:
    for out, fmt in ((OUT_PDF, 32), (OUT_PPT, 1)):
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(CONVERT),
                        "-In", str(OUT), "-Out", str(out), "-Format", str(fmt)], check=True)


if __name__ == "__main__":
    build()
    export()
    print(f"wrote {OUT}, {OUT_PPT} and {OUT_PDF}")

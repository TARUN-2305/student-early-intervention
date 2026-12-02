"""Report builder tests: grounding, focus ranking, safety-stop report, LLM summary checks."""

from src.checkin.grounding import quote_in
from src.checkin.llm import FakeProvider
from src.checkin.report import MENTOR_STEPS, build_report
from src.checkin.session import CheckinEngine

DRIVERS = [{"feature": "assessment_submission_rate", "label": "Share of due assignments submitted",
            "direction": "raises", "share": 0.4},
           {"feature": "days_since_last_activity", "label": "Days since last activity",
            "direction": "raises", "share": 0.2}]
FEATURES = {"assessments_due_count": 2, "assessments_submitted_count": 1, "days_since_last_activity": 18}
CONTEXT = {"probability": 0.81, "tier": "priority_checkin", "threshold": 0.29, "model": "rf",
           "feature_set": "exp_e_no_demographics", "drivers": DRIVERS}

ANSWERS = {
    "workload": "I work night shifts at a warehouse so deadlines keep slipping past me. I missed the last one.",
    "routine": "I study on Sunday mornings mostly, around three hours when I can.",
}
DEFAULT_ANSWER = "Things are fine there, nothing much to add really."


def responder(purpose, system, user):
    if purpose == "safety":
        return {"risk": "none", "reason": ""}
    if purpose == "report":
        return {"student_summary": "Thank you for talking with me. You said night shifts make deadlines hard.",
                "mentor_summary": "The student works night shifts and says they are missing deadlines."}
    if "Workload and deadlines" in user:
        return {"covered": True, "summary": "Night shifts make deadlines slip.",
                "evidence_quote": "deadlines keep slipping past me", "concern": "clear",
                "needs_followup": False, "followup_question": ""}
    return {"covered": True, "summary": "The student described this area.", "evidence_quote": "not in the answer",
            "concern": "none", "needs_followup": False, "followup_question": ""}


def _session(llm, answers=ANSWERS, adaptive=False):
    engine = CheckinEngine(llm, max_questions=12)
    state = engine.start(student_key="BBB-2014J-1", checkpoint="week_8", drivers=DRIVERS, features=FEATURES,
                         model_context=CONTEXT, adaptive=adaptive)
    while state.status == "active":
        engine.answer(state, answers.get(state.current_domain, DEFAULT_ANSWER))
    return state


def test_report_ranks_described_difficulty_first_and_quotes_are_verbatim():
    llm = FakeProvider(responder)
    state = _session(llm)
    report = build_report(state, llm, ai_summaries=True)
    mentor = report["mentor"]
    assert mentor["focus_domains"] == ["workload"]
    turns = state.student_turns()
    for dom in mentor["domains"]:
        for ev in dom["evidence"]:
            assert quote_in(ev["quote"], turns[ev["turn"]])
    workload = next(d for d in mentor["domains"] if d["domain"] == "workload")
    assert workload["suggested_step"] == MENTOR_STEPS["workload"] and workload["concern"] == "clear"
    assert report["grounding"]["model_quotes_verbatim"] == 1  # the other model quotes were invented
    assert report["grounding"]["model_quotes"] == len(state.plan)
    assert report["header"]["top_drivers"][0] == "Share of due assignments submitted"
    assert report["student"]["summary_source"] == "llm" and report["mentor"]["ai_summary"]


def test_student_summary_mentioning_scores_is_dropped():
    def leaky(purpose, system, user):
        if purpose == "report":
            return {"student_summary": "Your risk score is 81%, so please try harder.",
                    "mentor_summary": "The student has a clinical depression."}
        return responder(purpose, system, user)

    report = build_report(_session(FakeProvider(leaky)), FakeProvider(leaky), ai_summaries=True)
    assert report["student"]["summary_source"] == "template"
    assert report["mentor"]["ai_summary"] is None  # diagnostic language is never passed through


def test_summaries_in_the_wrong_voice_are_dropped():
    def swapped(purpose, system, user):  # what qwen2.5:1.5b actually produced once
        if purpose == "report":
            return {"student_summary": "I'm feeling behind because I work night shifts.",
                    "mentor_summary": "It seems your workload is challenging, especially with your night shifts."}
        return responder(purpose, system, user)

    report = build_report(_session(FakeProvider(swapped)), FakeProvider(swapped), ai_summaries=True)
    assert report["student"]["summary_source"] == "template" and report["mentor"]["ai_summary"] is None


def test_invented_evidence_is_dropped_before_reporting():
    state = _session(FakeProvider(responder))
    state.assessments[0].quote = "something the student never said at all"
    report = build_report(state)
    assert report["grounding"]["evidence_dropped"] == 1


def test_safety_stop_produces_urgent_report():
    llm = FakeProvider(responder)
    engine = CheckinEngine(llm)
    state = engine.start(student_key="k", checkpoint="week_8", drivers=DRIVERS, features=FEATURES)
    engine.answer(state, "I study a bit on weekends.")
    engine.answer(state, "Honestly I don't want to live anymore.")
    report = build_report(state, llm, ai_summaries=True)
    assert report["urgent"] and "today" in report["urgent_followup"]["action"]
    assert report["urgent_followup"]["student_words"] == "Honestly I don't want to live anymore."
    assert "14416" in report["student"]["summary"] and report["mentor"]["summary"].startswith("URGENT")
    assert not any(c["purpose"] == "report" for c in report["llm_calls"])


def test_template_only_report_and_declined_area():
    answers = {**ANSWERS, "motivation": "I'd rather not say."}
    report = build_report(_session(None, answers))
    by_id = {d["domain"]: d for d in report["mentor"]["domains"]}
    assert by_id["motivation"]["status"] == "declined"
    assert by_id["workload"]["concern"] == "some"  # keyword fallback picked up "missed"/"slipping"
    assert report["student"]["summary_source"] == "template" and report["student"]["next_steps"]
    assert "preferred not to discuss: motivation" in report["mentor"]["summary"]


def test_ai_summaries_are_off_by_default():
    llm = FakeProvider(responder)
    report = build_report(_session(llm), llm)
    assert report["student"]["summary_source"] == "template" and report["mentor"]["ai_summary"] is None
    assert "workload and deadlines" in report["student"]["summary"] and not report["llm_calls"]

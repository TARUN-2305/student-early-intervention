"""Check-in engine tests with a fake LLM (no network)."""

from src.checkin import safety
from src.checkin.blueprint import plan_domains
from src.checkin.grounding import ground_quote, quote_in
from src.checkin.llm import FakeProvider, LLMError
from src.checkin.session import CheckinEngine, CheckinState

DRIVERS = [{"feature": "assessment_submission_rate", "direction": "raises", "share": 0.4},
           {"feature": "days_since_last_activity", "direction": "raises", "share": 0.2}]
FEATURES = {"assessments_due_count": 2, "assessments_submitted_count": 1, "days_since_last_activity": 18,
            "active_days": 9, "activity_trend_ratio": 0.4}


def responder(purpose, system, user):
    if purpose == "safety":
        return {"risk": "none", "reason": ""}
    return {"covered": True, "summary": "The student described their week.", "evidence_quote": "made up words here",
            "needs_followup": False, "followup_question": ""}


def _run(engine, answer="I study in the evenings after my part-time job, usually two hours."):
    state = engine.start(student_key="BBB-2014J-1", checkpoint="week_8", drivers=DRIVERS, features=FEATURES)
    while state.status == "active":
        engine.answer(state, answer)
    return state


def test_seeding_puts_flagged_areas_first_and_support_last():
    plan = plan_domains(DRIVERS, seeded=True)
    assert plan[0] == "workload" and plan[-1] == "support" and plan[0] != "wellbeing"
    assert plan_domains(DRIVERS, seeded=False)[0] == "routine"


def test_session_completes_within_turn_limit_and_quotes_are_verbatim():
    state = _run(CheckinEngine(FakeProvider(responder), max_questions=12))
    assert state.status == "completed" and state.questions_asked <= 12
    answers = state.student_turns()
    for a in state.assessments:
        assert quote_in(a.quote, answers[a.turn])  # invented quote replaced by a real sentence


def test_safety_rule_stops_session():
    engine = CheckinEngine(FakeProvider(responder))
    state = engine.start(student_key="k", checkpoint="week_8", drivers=DRIVERS, features=FEATURES)
    engine.answer(state, "Honestly I don't want to live anymore.")
    assert state.status == "stopped_safety" and "14416" in state.turns[-1].text
    assert not safety.check_rules("I need to cut myself some slack this week").triggered


def test_llm_screen_stops_on_clear_only_by_default_and_rules_catch_indirect_phrasing():
    def screen(level):
        def r(purpose, system, user):
            return {"risk": level, "reason": "test"} if purpose == "safety" else responder(purpose, system, user)
        return FakeProvider(r)

    for level, trigger, stops in (("possible", "clear", False), ("clear", "clear", True), ("possible", "possible", True)):
        engine = CheckinEngine(screen(level), safety_trigger=trigger)
        state = engine.start(student_key="k", checkpoint="week_8", drivers=DRIVERS, features=FEATURES)
        engine.answer(state, "I am behind on everything this month.")
        assert (state.status == "stopped_safety") is stops
        assert state.turns[1].meta["safety_level"] == level
    for text in ("Everyone would be better off without me.", "I keep thinking about taking all my pills.",
                 "I'm scared to go home most nights.", "What is the point of being alive?"):
        assert safety.check_rules(text).triggered, text
    for text in ("I don't see the point of this module.", "I take my tablets for hay fever."):
        assert not safety.check_rules(text).triggered, text


def test_first_person_summary_is_replaced_by_quoted_fallback():
    def copier(purpose, system, user):  # what qwen2.5:1.5b did on 3 of 4 answers before the prompt reminder
        if purpose == "safety":
            return {"risk": "none"}
        return {"covered": True, "summary": "I work night shifts so deadlines slip.",
                "evidence_quote": "deadlines slip", "concern": "some", "needs_followup": False,
                "followup_question": ""}

    llm = FakeProvider(copier)
    engine = CheckinEngine(llm)
    state = engine.start(student_key="k", checkpoint="week_8", drivers=DRIVERS, features=FEATURES)
    engine.answer(state, "I work night shifts so deadlines slip.")
    assert state.assessments[0].summary.startswith("In their words:")
    assess_prompt = next(user for purpose, user in llm.calls if purpose == "assess")
    assert assess_prompt.rstrip().endswith('never as "I".')  # the reminder sits after the answer


def test_llm_failure_falls_back_to_templates():
    def broken(*_):
        raise LLMError("down")
    state = _run(CheckinEngine(FakeProvider(broken)))
    assert state.status == "completed" and state.llm_failures > 0


def test_state_round_trip_and_grounding_helper():
    state = _run(CheckinEngine(None, max_questions=6))
    assert CheckinState.from_dict(state.to_dict()).to_dict() == state.to_dict()
    assert ground_quote("not said", "I work nights. Deadlines pile up fast.", "deadlines") == "Deadlines pile up fast."


def test_safety_rules_catch_ending_forms_without_course_false_hits():
    from src.checkin.safety import check_rules
    for text in ("I have been thinking about ending my life.", "Some days I want to end it all",
                 "I thought about taking my own life", "I wish I wouldn't wake up tomorrow",
                 "I've been cutting myself again", "everyone would be better off without me"):
        assert check_rules(text).triggered, text
    for text in ("I usually end my day with an hour of reading", "ending my shift at 2am makes it hard",
                 "this deadline is killing me", "I'd rather end this module early", "it's the end of my life as a gamer lol"):
        assert not check_rules(text).triggered, text


def test_safety_rules_catch_passive_wishes_not_to_exist():
    from src.checkin.safety import check_rules
    for text in ("To be honest I've been having thoughts about not wanting to be here anymore.",
                 "I don't want to be here any more", "sometimes I wish I wasn't here", "I keep thinking about dying"):
        assert check_rules(text).triggered, text
    for text in ("I don't want to be here at 8am lectures", "I wish I wasn't here in this module, it's too hard",
                 "I thought about not being here next term and switching course", "honestly I don't want to be here"):
        assert not check_rules(text).triggered, text

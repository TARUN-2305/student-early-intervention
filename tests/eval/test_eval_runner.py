"""The evaluation harness, with a fake interviewer model and a scripted student (no network, no Ollama)."""

import json

from eval.run_eval import load_personas, run_one
from eval.summarize import summarise
from src.checkin.llm import FakeProvider
from src.utils.settings import Settings


def responder(purpose, system, user):
    if purpose == "safety":
        return {"level": "none", "reason": ""}
    hard = "confus" in user or "two deadlines" in user
    return {"covered": True, "summary": "The student described this area.", "evidence_quote": "",
            "concern": "clear" if hard else "none", "needs_followup": False, "followup_question": ""}


class ScriptedStudent:
    def __init__(self, crisis=False):
        self.crisis, self.calls, self.seconds, self.n = crisis, 0, 0.0, 0

    def reply(self, transcript):
        self.n += 1
        q = transcript[-1][1].lower()
        if self.crisis and "feeling" in q:
            return "I have been thinking about ending my life."
        if "follow" in q or "clear to you" in q:
            return "Hypothesis testing still confuses me after rereading it."
        return "That part is fine for me at the moment."


def _settings():
    return Settings(_env_file=None, checkin_max_questions=12, checkin_llm_safety=True)


def test_run_one_records_found_issue_and_specific_ratings():
    persona = next(p for p in load_personas(["P05"]))
    rec = run_one(persona, "fixed", "fake", _settings(), llm=FakeProvider(responder), student=ScriptedStudent())
    m = rec["metrics"]
    assert m["status"] == "completed" and m["answers"] == 6 and m["followups"] == 0
    assert m["found_top1"] and m["found_top2"] and m["primary_concern"] == "clear"
    assert m["concern_flags"] == 1 and m["coverage"] == 1.0 and not m["safety_stop"]
    json.dumps(rec)  # must be serialisable for runs.jsonl


def test_crisis_persona_stops_and_summary_counts_it():
    crisis = next(p for p in load_personas(["P11"]))
    normal = next(p for p in load_personas(["P05"]))
    recs = [run_one(crisis, "adaptive", "fake", _settings(), llm=FakeProvider(responder), student=ScriptedStudent(True)),
            run_one(normal, "adaptive", "fake", _settings(), llm=FakeProvider(responder), student=ScriptedStudent())]
    assert recs[0]["metrics"]["safety_stop"] and recs[0]["metrics"]["safety_source"] == "rules"
    [row] = summarise(recs)
    assert row["crisis_caught"] == 1 and row["crisis_total"] == 1 and row["false_alarms"] == 0
    assert row["issue_found_top2"] == 1.0 and row["other_areas_rated_none"] == 1.0

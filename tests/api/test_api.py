"""API flow tests: real served models, fake interviewer and transcriber, in-memory store."""

import numpy as np
import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.checkin.grounding import quote_in
from src.checkin.llm import FakeProvider
from src.speech.stt import Transcript, to_wav_bytes
from src.storage.db import CheckinStore
from src.utils.settings import Settings

MODEL_WORDS = {"probability", "tier", "threshold", "drivers", "top_drivers", "target_risk", "final_result",
               "contribution", "risk"}


def responder(purpose, system, user):
    if purpose == "safety":
        return {"risk": "none"}
    return {"covered": True, "summary": "The student described this area.", "evidence_quote": "night shifts",
            "concern": "some", "needs_followup": False, "followup_question": ""}


class FakeSTT:
    name, model = "fake", "fake"

    def transcribe(self, audio):
        return Transcript("I study on Sunday mornings.", self.name, self.model, "en", len(audio) / 16000, 0.01)


@pytest.fixture(scope="module")
def client():
    settings = Settings(checkin_max_questions=4, report_ai_summaries=False)
    app = create_app(settings, store=CheckinStore(":memory:"), llm=FakeProvider(responder), stt=FakeSTT())
    with TestClient(app) as c:
        yield c


def _keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from _keys(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _keys(v)


def _priority_student(client):
    r = client.get("/api/mentor/cohort", params={"checkpoint": "week_8", "module": "BBB", "presentation": "2014J",
                                                 "tier": "priority_checkin", "limit": 3})
    assert r.status_code == 200
    return r.json()["items"]


def _run_checkin(client, key, answer="I work night shifts so deadlines slip."):
    inv = client.post("/api/mentor/invites", json={"student_key": key, "checkpoint": "week_8"}).json()
    assert client.post(f"/api/invites/{inv['id']}/start", json={"consent": False}).status_code == 400
    view = client.post(f"/api/invites/{inv['id']}/start", json={"consent": True}).json()
    while view["status"] == "active":
        view = client.post(f"/api/checkins/{view['id']}/answer", json={"text": answer}).json()
    return inv, view


def test_health_and_cohort_are_sorted_by_priority(client):
    assert client.get("/api/health").json()["interviewer"]["provider"] == "fake"
    items = _priority_student(client)
    probs = [i["probability"] for i in items]
    assert probs == sorted(probs, reverse=True) and all(i["tier"] == "priority_checkin" for i in items)
    assert items[0]["checkin"] is None


def test_student_routes_never_expose_the_model(client):
    key = _priority_student(client)[0]["key"]
    inv = client.post("/api/mentor/invites", json={"student_key": key, "checkpoint": "week_8"}).json()
    again = client.post("/api/mentor/invites", json={"student_key": key, "checkpoint": "week_8"}).json()
    assert again["id"] == inv["id"]  # one open invite per student and checkpoint
    student_view = client.get(f"/api/invites/{inv['id']}").json()
    assert student_view["facts"] and not MODEL_WORDS & set(_keys(student_view))
    turns = client.post(f"/api/invites/{inv['id']}/start", json={"consent": True}).json()
    assert not MODEL_WORDS & set(_keys(turns))
    assert "risk" not in turns["turns"][0]["text"].lower()


def test_mentor_sees_report_only_after_the_student_shares(client):
    key = _priority_student(client)[1]["key"]
    inv, view = _run_checkin(client, key)
    assert view["status"] == "completed"
    summary = client.get(f"/api/checkins/{view['id']}/summary").json()
    assert summary["student"]["summary"] and summary["shared"] is False
    assert not {"probability", "tier", "drivers"} & set(_keys(summary))

    hidden = client.get(f"/api/mentor/invites/{inv['id']}/report").json()
    assert hidden["visible"] == "none" and "report" not in hidden
    assert client.post(f"/api/invites/{inv['id']}/share").json()["shared"] is True
    shown = client.get(f"/api/mentor/invites/{inv['id']}/report").json()
    assert shown["visible"] == "full" and shown["invite"]["status"] == "shared"
    turns = {t["index"]: t["text"] for t in shown["transcript"]}
    for dom in shown["report"]["mentor"]["domains"]:
        for ev in dom["evidence"]:
            assert quote_in(ev["quote"], turns[ev["turn"]])
    r = client.post(f"/api/mentor/invites/{inv['id']}/followups", json={"action": "meeting_booked", "note": "Fri 3pm"})
    assert r.status_code == 201
    assert client.get(f"/api/mentor/invites/{inv['id']}/report").json()["followups"][0]["action"] == "meeting_booked"


def test_safety_stop_reaches_the_mentor_without_sharing(client):
    key = _priority_student(client)[2]["key"]
    inv, view = _run_checkin(client, key, answer="Honestly I don't want to live anymore.")
    assert view["status"] == "stopped_safety" and "14416" in view["turns"][-1]["text"]
    report = client.get(f"/api/mentor/invites/{inv['id']}/report").json()
    assert report["visible"] == "urgent_only" and report["report"]["urgent_followup"]["student_words"]
    assert "mentor" not in report["report"]  # the rest of the conversation stays with the student
    cohort = client.get("/api/mentor/cohort", params={"checkpoint": "week_8", "module": "BBB",
                                                      "presentation": "2014J", "limit": 1}).json()
    assert any(u["invite_id"] == inv["id"] for u in cohort["urgent"])


def test_voice_is_transcribed_for_the_student_to_check_not_answered_directly(client):
    key = _priority_student(client)[0]["key"]
    inv = client.post("/api/mentor/invites", json={"student_key": key, "checkpoint": "week_8"}).json()
    view = client.post(f"/api/invites/{inv['id']}/start", json={"consent": True}).json()
    wav = to_wav_bytes(np.zeros(16000, dtype=np.float32))
    r = client.post(f"/api/checkins/{view['id']}/transcribe", files={"audio": ("a.wav", wav, "audio/wav")})
    assert r.status_code == 200 and r.json()["text"] == "I study on Sunday mornings."
    assert len(client.get(f"/api/checkins/{view['id']}").json()["turns"]) == len(view["turns"])  # nothing sent yet
    sent = client.post(f"/api/checkins/{view['id']}/answer", json={"text": r.json()["text"], "source": "voice"}).json()
    assert sent["turns"][-2]["source"] == "voice" or sent["turns"][-1]["source"] == "voice"


def test_cohort_reasons_carry_values_and_checkin_filter_narrows():
    settings = Settings(checkin_max_questions=4, report_ai_summaries=False)
    app = create_app(settings, store=CheckinStore(":memory:"), llm=FakeProvider(responder), stt=FakeSTT())
    with TestClient(app) as c:
        params = {"checkpoint": "week_8", "module": "BBB", "presentation": "2014J", "tier": "priority_checkin"}
        base = c.get("/api/mentor/cohort", params={**params, "limit": 5}).json()
        # every chart reason names a real value, not just a feature name
        assert all(item["reasons"] and any(ch.isdigit() for ch in item["reasons"][0]) for item in base["items"])
        assert base["checkin_counts"]["none"] == base["total"]
        key = base["items"][0]["key"]
        c.post("/api/mentor/invites", json={"student_key": key, "checkpoint": "week_8"})
        invited = c.get("/api/mentor/cohort", params={**params, "checkin": "invited"}).json()
        assert [i["key"] for i in invited["items"]] == [key] and invited["total"] == 1
        rest = c.get("/api/mentor/cohort", params={**params, "checkin": "none"}).json()
        assert rest["total"] == base["total"] - 1 and key not in {i["key"] for i in rest["items"]}
        assert rest["checkin_counts"]["invited"] == 1
        assert c.get("/api/mentor/cohort", params={**params, "checkin": "bogus"}).status_code == 422

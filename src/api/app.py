"""HTTP API for the mentor and student screens.

Two audiences, two kinds of route:
- `/api/mentor/...` and `/api/students/...` show model estimates, reasons and reports. A mentor
  sees a check-in report only after the student shares it; a safety stop is the one exception,
  and even then only the urgent block, not the rest of the conversation.
- `/api/invites/...` and `/api/checkins/...` are what a student sees. They never return a
  probability, tier, driver or anything else from the model; only plain activity facts.

There is no authentication: this is a demo over public, anonymised OULAD students, and the
invite id stands in for the link a student would receive. Real deployments need SSO and
role-based access (see PRODUCT.md).
"""

from __future__ import annotations

import math
import uuid
from contextlib import asynccontextmanager
from typing import Any, Literal

import numpy as np
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.academic.serving import AcademicService, StudentNotFound
from src.checkin.blueprint import DOMAIN_BY_ID, context_points
from src.checkin.llm import LLMError, LLMProvider, build_provider
from src.checkin.report import build_report
from src.checkin.session import CheckinEngine, CheckinState
from src.speech.stt import MAX_ANSWER_SECONDS, STTError, STTProvider, build_stt, transcribe_bytes
from src.storage.db import INVITE_STATUSES, CheckinStore
from src.utils.settings import ROOT, Settings, get_settings

FRONTEND_DIST = ROOT / "frontend" / "dist"
MAX_AUDIO_BYTES = 8 * 1024 * 1024


# ----------------------------------------------------------------------------- request bodies
class WhatIfBody(BaseModel):
    checkpoint: str
    edits: dict[str, float] = Field(default_factory=dict)


class InviteBody(BaseModel):
    student_key: str
    checkpoint: str


class StartBody(BaseModel):
    consent: bool


class AnswerBody(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    source: Literal["text", "voice"] = "text"


class FollowupBody(BaseModel):
    action: Literal["contacted", "meeting_booked", "referred", "no_action_needed", "note"]
    note: str = Field(default="", max_length=2000)


# ----------------------------------------------------------------------------- helpers
def _plain(value: Any) -> Any:
    """numpy/pandas scalars -> JSON-safe Python values."""
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    return value


def _student_turns_view(state: CheckinState) -> dict[str, Any]:
    """What the student's screen shows: the conversation only, no model or safety metadata."""
    return {
        "id": state.id,
        "status": state.status,
        "questions_asked": state.questions_asked,
        "max_questions": state.max_questions,
        "turns": [{"index": t.index, "role": t.role, "text": t.text, "kind": t.kind, "source": t.source,
                   "area": DOMAIN_BY_ID[t.domain].title if t.domain in DOMAIN_BY_ID else None}
                  for t in state.turns],
    }


def _course_position(academic: AcademicService, checkpoint: str, key: str) -> dict[str, Any]:
    st = academic.student(checkpoint, key)
    length = st["course_length_days"]
    return {"cutoff_day": st["cutoff_day"], "course_length_days": length,
            "share_of_course": round(st["cutoff_day"] / length, 3) if length else None}


# ----------------------------------------------------------------------------- app factory
def create_app(settings: Settings | None = None, *, academic: AcademicService | None = None,
               store: CheckinStore | None = None, llm: LLMProvider | None | Literal["auto"] = "auto",
               stt: STTProvider | None | Literal["auto"] = "auto") -> FastAPI:
    settings = settings or get_settings()
    academic = academic or AcademicService()
    store = store or CheckinStore(settings.db_path)
    if llm == "auto":
        try:
            llm = build_provider(settings)
        except LLMError:
            llm = None  # template mode: the check-in still runs with fixed questions
    engine = CheckinEngine(llm, max_questions=settings.checkin_max_questions,
                           max_probes=settings.checkin_max_probes_per_domain,
                           use_llm_safety=settings.checkin_llm_safety, safety_trigger=settings.checkin_safety_trigger)
    stt_cache: dict[str, STTProvider | None] = {}

    def get_stt() -> STTProvider:
        if stt != "auto":
            if stt is None:
                raise HTTPException(503, "Voice answers are not available; please type your answer.")
            return stt
        if "p" not in stt_cache:
            try:
                stt_cache["p"] = build_stt(settings)
            except STTError:
                stt_cache["p"] = None
        if stt_cache["p"] is None:
            raise HTTPException(503, "Voice answers are not available; please type your answer.")
        return stt_cache["p"]  # type: ignore[return-value]

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield
        store.close()

    app = FastAPI(title="Early Support", version="0.1.0", lifespan=lifespan)
    app.state.store, app.state.academic, app.state.engine = store, academic, engine

    def _student_or_404(checkpoint: str, key: str) -> dict[str, Any]:
        try:
            return academic.student(checkpoint, key)
        except StudentNotFound:
            raise HTTPException(404, "No such student at this checkpoint.") from None
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from None

    def _invite_or_404(invite_id: str) -> dict[str, Any]:
        inv = store.get_invite(invite_id)
        if inv is None:
            raise HTTPException(404, "This invite link is not valid.")
        return inv

    def _checkin_or_404(checkin_id: str) -> CheckinState:
        state = store.get_state(checkin_id)
        if state is None:
            raise HTTPException(404, "No such check-in.")
        return state

    def _finish_if_done(state: CheckinState) -> None:
        if state.status != "active" and store.get_report(state.id) is None:
            store.save_report(state.id, build_report(state, llm, ai_summaries=settings.report_ai_summaries))

    # ------------------------------------------------------------------ shared
    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "checkpoints": [c["checkpoint"] for c in academic.checkpoints()],
            "interviewer": {"provider": llm.name if llm else "template", "model": llm.model if llm else None,
                            "available": bool(llm and llm.is_available())},
            "voice": {"provider": settings.stt_provider,
                      "model": settings.whisper_model if settings.stt_provider == "local" else None},
            "ai_summaries": settings.report_ai_summaries,
        }

    @app.get("/api/checkpoints")
    def checkpoints() -> list[dict[str, Any]]:
        return academic.checkpoints()

    @app.get("/api/model-card")
    def model_card(checkpoint: str = "week_8") -> dict[str, Any]:
        try:
            return academic.model_card(checkpoint)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from None

    @app.get("/api/model-summary")
    def model_summary() -> list[dict[str, Any]]:
        """Per checkpoint: held-out 2014 metrics and what each tier meant for those students (aggregates only)."""
        out = []
        for name, m in academic.models.items():
            card, h = m.card, m.card["holdout_2014"]
            outcomes = {}
            if "target_risk" in m.cohort:
                for tier, g in m.cohort.groupby("tier"):
                    outcomes[str(tier)] = {"students": int(len(g)), "did_not_complete": int(g.target_risk.sum())}
            out.append({
                "checkpoint": name, "cutoff_day": m.cutoff_day, "share_of_course": card.get("share_of_course"),
                "model_name": card["model_name"], "feature_set": card["feature_set"],
                "threshold": round(float(card["threshold"]), 4), "priority_prob": card.get("priority_prob"),
                "holdout": {k: h[k] for k in ("pr_auc", "roc_auc", "brier_calibrated", "recall", "precision", "flag_rate",
                                              "base_rate", "test_rows", "calibration_curve")},
                "tier_outcomes": outcomes,
            })
        return out

    # ------------------------------------------------------------------ mentor
    @app.get("/api/mentor/cohort")
    def cohort(checkpoint: str = "week_8", module: str | None = None, presentation: str | None = None,
               tier: str | None = None,
               checkin: str | None = Query(None, pattern="^(none|invited|in_progress|completed|shared|urgent)$"),
               limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)):
        prefix = f"{module}-{presentation}-" if module and presentation else (f"{module}-" if module else None)
        latest = store.latest_invites(checkpoint, key_prefix=prefix)
        try:
            in_view = academic.cohort_keys(checkpoint, module, presentation, tier)
            keys = exclude = None
            if checkin == "none":
                exclude = set(latest)
            elif checkin:
                keys = {k for k, inv in latest.items() if inv["status"] == checkin}
            data = academic.cohort(checkpoint, module, presentation, tier, limit, offset, keys=keys, exclude_keys=exclude)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from None
        # Check-in counts for the rail filter, within the module, presentation and tier on screen.
        counts = {"none": 0, **{s: 0 for s in INVITE_STATUSES}}
        for key in in_view:
            counts[latest[key]["status"] if key in latest else "none"] += 1
        data["checkin_counts"] = counts
        for item in data["items"]:
            inv = latest.get(item["key"])
            item["checkin"] = ({"invite_id": inv["id"], "status": inv["status"], "followups": inv["followups"]}
                               if inv else None)
        # Urgent stops are pinned for the mentor whatever page or filter they are on.
        data["urgent"] = [{"invite_id": inv["id"], "student_key": key, "created_at": inv["created_at"],
                           "followups": inv["followups"]}
                          for key, inv in latest.items() if inv["status"] == "urgent"]
        return data

    @app.get("/api/students/{key}")
    def student(key: str, checkpoint: str = "week_8") -> dict[str, Any]:
        st = _student_or_404(checkpoint, key)
        row = academic.models[checkpoint].row(key)
        st["facts"] = context_points(row.to_dict(), st["drivers"])
        st["invites"] = store.list_invites(checkpoint=checkpoint, student_key=key)
        return st

    @app.post("/api/students/{key}/whatif")
    def whatif(key: str, body: WhatIfBody) -> dict[str, Any]:
        _student_or_404(body.checkpoint, key)
        try:
            return academic.whatif(body.checkpoint, key, body.edits)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None

    @app.post("/api/mentor/invites", status_code=201)
    def create_invite(body: InviteBody) -> dict[str, Any]:
        _student_or_404(body.checkpoint, body.student_key)
        for inv in store.list_invites(checkpoint=body.checkpoint, student_key=body.student_key):
            if inv["status"] in ("invited", "in_progress"):
                return inv  # one open invite per student and checkpoint
        return store.create_invite(uuid.uuid4().hex[:10], body.student_key, body.checkpoint)

    @app.get("/api/mentor/invites")
    def list_invites(checkpoint: str | None = None, module: str | None = None) -> list[dict[str, Any]]:
        return store.list_invites(checkpoint=checkpoint, key_prefix=f"{module}-" if module else None)

    @app.get("/api/mentor/invites/{invite_id}/report")
    def mentor_report(invite_id: str) -> dict[str, Any]:
        inv = _invite_or_404(invite_id)
        report = store.get_report(inv["checkin_id"]) if inv["checkin_id"] else None
        base = {"invite": inv, "followups": store.list_followups(invite_id)}
        if report is None:
            return {**base, "visible": "none", "reason": "The student has not finished the check-in yet."}
        if inv["shared_at"]:
            state = store.get_state(inv["checkin_id"])
            transcript = [{"index": t.index, "role": t.role, "text": t.text, "source": t.source}
                          for t in state.turns] if state else []
            return {**base, "visible": "full", "report": {k: report[k] for k in
                                                          ("header", "mentor", "urgent", "urgent_followup", "grounding")
                                                          if k in report}, "transcript": transcript}
        if report.get("urgent"):
            # Safety overrides sharing, but only for what the mentor needs to act today.
            return {**base, "visible": "urgent_only", "report": {"urgent": True, "urgent_followup": report["urgent_followup"],
                                                                 "header": report["header"]}}
        return {**base, "visible": "none", "reason": "The student has not chosen to share this check-in."}

    @app.post("/api/mentor/invites/{invite_id}/followups", status_code=201)
    def add_followup(invite_id: str, body: FollowupBody) -> dict[str, Any]:
        _invite_or_404(invite_id)
        return store.add_followup(invite_id, body.action, body.note.strip())

    # ------------------------------------------------------------------ student
    @app.get("/api/invites")
    def demo_invites() -> list[dict[str, Any]]:
        """Demo convenience for the role switcher: open invites, as a student would get them by link."""
        return [{"id": i["id"], "student_key": i["student_key"], "checkpoint": i["checkpoint"], "status": i["status"],
                 "created_at": i["created_at"]} for i in store.list_invites(limit=50)]

    @app.get("/api/invites/{invite_id}")
    def invite(invite_id: str) -> dict[str, Any]:
        inv = _invite_or_404(invite_id)
        row = academic.models[inv["checkpoint"]].row(inv["student_key"])
        drivers = academic.student(inv["checkpoint"], inv["student_key"])["drivers"]
        return {
            "id": inv["id"], "status": inv["status"], "checkin_id": inv["checkin_id"],
            "shared": bool(inv["shared_at"]), "module": str(row.code_module),
            "presentation": str(row.code_presentation),
            **_course_position(academic, inv["checkpoint"], inv["student_key"]),
            "facts": context_points(row.to_dict(), drivers),  # plain activity facts only, no estimate
            "voice": {"provider": settings.stt_provider, "max_seconds": MAX_ANSWER_SECONDS},
        }

    @app.post("/api/invites/{invite_id}/start", status_code=201)
    def start(invite_id: str, body: StartBody) -> dict[str, Any]:
        inv = _invite_or_404(invite_id)
        if not body.consent:
            raise HTTPException(400, "The check-in starts only after you agree. You can close this page instead.")
        if inv["checkin_id"]:
            return _student_turns_view(_checkin_or_404(inv["checkin_id"]))
        st = academic.student(inv["checkpoint"], inv["student_key"])
        row = academic.models[inv["checkpoint"]].row(inv["student_key"])
        features = {k: _plain(v) for k, v in row.to_dict().items()}
        context = {"probability": st["probability"], "tier": st["tier"], "threshold": st["threshold"],
                   "model": academic.models[inv["checkpoint"]].artifact["model_name"],
                   "feature_set": academic.models[inv["checkpoint"]].artifact["feature_set"],
                   "drivers": st["drivers"][:5]}
        state = engine.start(student_key=inv["student_key"], checkpoint=inv["checkpoint"], drivers=st["drivers"],
                             features=features, model_context=context)
        store.save_state(state)
        store.attach_checkin(invite_id, state.id)
        return _student_turns_view(state)

    @app.get("/api/checkins/{checkin_id}")
    def checkin(checkin_id: str) -> dict[str, Any]:
        return _student_turns_view(_checkin_or_404(checkin_id))

    @app.post("/api/checkins/{checkin_id}/answer")
    def answer(checkin_id: str, body: AnswerBody) -> dict[str, Any]:
        state = _checkin_or_404(checkin_id)
        if state.status != "active":
            raise HTTPException(409, "This check-in has already finished.")
        try:
            engine.answer(state, body.text, source=body.source)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        store.save_state(state)
        _finish_if_done(state)
        return _student_turns_view(state)

    @app.post("/api/checkins/{checkin_id}/transcribe")
    async def transcribe(checkin_id: str, audio: UploadFile = File(...)) -> dict[str, Any]:
        """Speech to text only. The student checks and edits the text before sending it as an answer."""
        state = _checkin_or_404(checkin_id)
        if state.status != "active":
            raise HTTPException(409, "This check-in has already finished.")
        data = await audio.read(MAX_AUDIO_BYTES + 1)
        if len(data) > MAX_AUDIO_BYTES:
            raise HTTPException(413, "That recording is too long. Please keep answers under two minutes.")
        provider = get_stt()
        try:
            t = transcribe_bytes(data, provider)
        except STTError as exc:
            raise HTTPException(422, f"Could not understand the recording: {exc}") from None
        finally:
            del data  # audio is never stored
        return {"text": t.text, "provider": t.provider, "model": t.model, "audio_seconds": t.audio_seconds,
                "seconds": t.seconds}

    @app.get("/api/checkins/{checkin_id}/summary")
    def student_summary(checkin_id: str) -> dict[str, Any]:
        state = _checkin_or_404(checkin_id)
        report = store.get_report(checkin_id)
        if report is None:
            raise HTTPException(409, "The summary is ready once the check-in finishes.")
        inv = store.invite_for_checkin(checkin_id)
        return {"status": state.status, "urgent": report["urgent"], "student": report["student"],
                "shared": bool(inv and inv["shared_at"]), "invite_id": inv["id"] if inv else None}

    @app.post("/api/invites/{invite_id}/share")
    def share(invite_id: str) -> dict[str, Any]:
        inv = _invite_or_404(invite_id)
        if not inv["checkin_id"] or store.get_report(inv["checkin_id"]) is None:
            raise HTTPException(409, "There is nothing to share until the check-in finishes.")
        store.mark_shared(invite_id)
        return {"shared": True}

    # ------------------------------------------------------------------ frontend
    if FRONTEND_DIST.exists():
        app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

        @app.get("/{path:path}", include_in_schema=False)
        def spa(path: str):
            if path.startswith("api/"):
                raise HTTPException(404)
            target = FRONTEND_DIST / path
            if path and target.is_file() and FRONTEND_DIST in target.resolve().parents:
                return FileResponse(target)
            return FileResponse(FRONTEND_DIST / "index.html")

    return app


def main() -> None:  # pragma: no cover - manual entry point
    import uvicorn
    uvicorn.run("src.api.app:create_app", factory=True, host="127.0.0.1", port=8000)


if __name__ == "__main__":  # pragma: no cover
    main()

"""Student summary and mentor report from a finished (or safety-stopped) check-in.

The substance of both reports is assembled in code from the per-answer assessments:
which areas were discussed, how much each seems to be making study harder, and the
student's own words as evidence (re-checked verbatim against the transcript here).
Suggested steps come from a fixed, reviewed table, so the system never invents advice.

Optionally (`ai_summaries=True`, off by default) an LLM adds one short narrative paragraph
to each report. It is length-, language- and point-of-view-checked and labelled as
AI-written, but a free-form paragraph cannot be checked against the transcript: in a
live test qwen2.5:1.5b told a student "You don't feel motivated", which they never
said. That breaks the grounding rule, so it stays off except for evaluation.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from src.checkin import safety
from src.checkin.blueprint import DOMAIN_BY_ID
from src.checkin.grounding import validate_evidence
from src.checkin.llm import LLMError, LLMProvider
from src.checkin.session import Assessment, CheckinState

REPORT_VERSION = 1
_CONCERN_RANK = {"clear": 3, "some": 2, "none": 1, "unknown": 0}

# What a mentor could do next, per area, when the student described difficulty there.
MENTOR_STEPS: dict[str, str] = {
    "routine": "Talk through their weekly timetable together and agree two realistic study slots.",
    "workload": "Go through the next deadlines with them. If other commitments are the problem, discuss the "
                "extension and workload options the university offers.",
    "understanding": "Point them to tutor sessions, the module forum or a study group for the topics they named.",
    "motivation": "Talk about what they want from the course and whether this module still fits their plans.",
    "wellbeing": "Offer a personal conversation, and share counselling options if they would like them.",
    "support": "Make sure they know how to reach you, their tutor and student services, and agree a follow-up date.",
}
MENTOR_STEP_NO_CONCERN = "Nothing specific raised. A routine follow-up is enough."

# Small, concrete steps the student can take, per area.
STUDENT_STEPS: dict[str, str] = {
    "routine": "Pick two fixed study slots for next week and put them in your calendar.",
    "workload": "List your next two deadlines and spend 30 minutes starting the nearest one.",
    "understanding": "Take one topic you got stuck on to your tutor or the module forum this week.",
    "motivation": "Write down one reason this course matters to you and keep it where you study.",
    "wellbeing": "Make some time for rest and something you enjoy this week, and tell your mentor if things feel heavy.",
    "support": "Send your mentor a message to set up a short follow-up chat.",
}
STUDENT_STEPS_DEFAULT = (
    "Keep the routine that is working for you going.",
    "Check in with your mentor again in a couple of weeks.",
)

SUPPORT_FOOTER = (f"Your mentor is there to help with any of this. If things ever feel like too much, "
                  f"{safety.HELPLINE_NAME.split(' (')[0]} is free and open 24x7: call {safety.HELPLINE_NUMBERS[0]}.")

URGENT_ACTION = (f"Contact the student today, in person or by phone. Share {safety.HELPLINE_NAME}: "
                 f"{safety.HELPLINE_NUMBERS[0]} or {safety.HELPLINE_NUMBERS[1]}. If anyone may be in immediate "
                 f"danger, call {safety.EMERGENCY_NUMBER}. Follow the university's safeguarding procedure.")

NOTES = (
    "This check-in does not change the risk estimate. The model never sees these answers.",
    "Observations are the student's own account, not an assessment of their health.",
    "Every quote in this report was checked word for word against the transcript.",
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _domain_entry(domain_id: str, items: list[Assessment]) -> dict[str, Any]:
    dom = DOMAIN_BY_ID[domain_id]
    covered = [a for a in items if a.covered and not a.declined]
    if not items:
        status = "not_reached"
    elif covered:
        status = "discussed"
    elif any(a.declined for a in items):
        status = "declined"
    else:
        status = "brief"

    concern = max((a.concern for a in items if not a.declined), key=lambda c: _CONCERN_RANK.get(c, 0),
                  default="unknown")
    evidence = [{"turn": a.turn, "quote": a.quote} for a in items if a.quote and not a.declined]
    if status == "discussed" and len(covered) >= 2 and evidence:
        confidence = "high"
    elif status == "discussed" and evidence:
        confidence = "medium"
    else:
        confidence = "low"

    if status == "declined":
        observation = "The student preferred not to discuss this."
    elif status == "not_reached":
        observation = "Not reached in this check-in."
    else:
        observation = " ".join(dict.fromkeys(a.summary for a in items if a.summary and not a.declined))

    if status in ("discussed", "brief") and concern in ("some", "clear"):
        step = MENTOR_STEPS[domain_id]
    elif status == "declined":
        step = "Respect the choice not to discuss this; leave the door open."
    else:
        step = MENTOR_STEP_NO_CONCERN
    return {"domain": domain_id, "title": dom.title, "status": status, "concern": concern,
            "confidence": confidence, "observation": observation, "evidence": evidence, "suggested_step": step}


def focus_domains(domains: list[dict[str, Any]], limit: int = 2) -> list[str]:
    """Areas the student described as making study harder: clear before some, then conversation order."""
    ranked = [d for d in domains if d["status"] in ("discussed", "brief") and d["concern"] in ("some", "clear")]
    ranked.sort(key=lambda d: -_CONCERN_RANK[d["concern"]])  # stable: keeps plan order within a level
    return [d["domain"] for d in ranked[:limit]]


def _header(state: CheckinState) -> dict[str, Any]:
    mc = state.model_context or {}
    drivers = [d.get("label") or d.get("feature") for d in mc.get("drivers", [])
               if d.get("direction") == "raises"][:3]
    return {
        "probability": mc.get("probability"),
        "tier": mc.get("tier"),
        "threshold": mc.get("threshold"),
        "model": mc.get("model"),
        "feature_set": mc.get("feature_set"),
        "top_drivers": drivers,
        "questions_asked": state.questions_asked,
        "answers": len(state.student_turns()),
        "voice_answers": sum(1 for t in state.turns if t.role == "student" and t.source == "voice"),
        "interviewer": state.provider,
        "conversation": "adaptive" if state.adaptive else "fixed",
        "seeded": state.seeded,
        "notes": list(NOTES),
    }


def _grounding_stats(state: CheckinState, validated: dict[str, int]) -> dict[str, Any]:
    model_quotes = [a for a in state.assessments if a.quote_source in ("model", "substituted")]
    verbatim = sum(1 for a in model_quotes if a.quote_source == "model")
    return {**validated, "model_quotes": len(model_quotes), "model_quotes_verbatim": verbatim,
            "model_quote_rate": round(verbatim / len(model_quotes), 3) if model_quotes else None}


_SUMMARY_SYSTEM = (
    "You write short, warm, factual summaries of an academic check-in with a university student. You only restate "
    "what is in the notes. You never diagnose, never mention risk scores or probabilities, never judge, and never "
    "give medical advice. Reply only with a JSON object."
)

_SUMMARY_TEMPLATE = """Notes from the check-in (area: what the student said):
{notes}

Return JSON with exactly these keys:
- "student_summary": 2 or 3 sentences written TO the student, using "you". Thank them and reflect back what they shared. Max 60 words.
- "mentor_summary": 2 or 3 sentences written ABOUT the student for their mentor, using "the student" and "they". Say what seems to be making the course harder, in the student's terms. Max 60 words.

Format example (different student):
{{"student_summary": "Thank you for talking with me. You said evening lectures clash with your job, and that you study best at weekends.", "mentor_summary": "The student says evening lectures clash with their job. They study mostly at weekends and feel behind on reading."}}
"""

_STUDENT_FORBIDDEN = re.compile(r"\b(risk|probabilit\w*|score\w*|model|algorithm|predict\w*|flag\w*)\b|%|\d",
                                re.IGNORECASE)
_FIRST_PERSON = re.compile(r"(^|[.!?]\s+)I\b|\bI'm\b|\bI am\b|\bI've\b|\bmy\b|\bme\b", re.IGNORECASE)
_SECOND_PERSON = re.compile(r"\byou(r|'re|'ve|rs)?\b", re.IGNORECASE)
_THIRD_PERSON = re.compile(r"\b(the student|they|their|them)\b", re.IGNORECASE)


def _clean_summary(text: Any, audience: str) -> str | None:
    """Keep an AI-written summary only if it passes length, language and point-of-view checks."""
    text = " ".join(str(text or "").split())
    if not text or len(text.split()) > 80 or safety.has_diagnostic_language(text):
        return None
    if audience == "student":
        if _STUDENT_FORBIDDEN.search(text) or not _SECOND_PERSON.search(text):
            return None
        # "me"/"my" may appear as the interviewer ("talking with me"), but not as the student speaking.
        if re.search(r"(^|[.!?]\s+)I\b|\bI'm\b|\bI am\b|\bI've\b", text):
            return None
    elif _SECOND_PERSON.search(text) or _FIRST_PERSON.search(text) or not _THIRD_PERSON.search(text):
        return None
    return text


def _llm_summaries(state: CheckinState, domains: list[dict[str, Any]],
                   llm: LLMProvider) -> tuple[dict[str, str | None], list[dict[str, Any]]]:
    lines = [f"- {d['title']} ({d['concern']} difficulty): {d['observation']}"
             for d in domains if d["status"] in ("discussed", "brief")]
    if not lines:
        return {"student": None, "mentor": None}, []
    try:
        data, call = llm.chat_json(_SUMMARY_SYSTEM, _SUMMARY_TEMPLATE.format(notes="\n".join(lines)),
                                   purpose="report", temperature=0.3, max_tokens=260)
    except LLMError:
        return {"student": None, "mentor": None}, []
    return ({"student": _clean_summary(data.get("student_summary"), "student"),
             "mentor": _clean_summary(data.get("mentor_summary"), "mentor")}, [call.to_dict()])


def _mentor_summary(domains: list[dict[str, Any]], focus: list[str]) -> str:
    discussed = [d for d in domains if d["status"] == "discussed"]
    declined = [d["title"].lower() for d in domains if d["status"] == "declined"]
    parts = [f"The student talked about {len(discussed)} of {len(domains)} areas."]
    if focus:
        named = [f"{DOMAIN_BY_ID[f].title.lower()} ({next(d['concern'] for d in domains if d['domain'] == f)})"
                 for f in focus]
        parts.append(f"Areas they described as making the course harder: {', '.join(named)}.")
    else:
        parts.append("They did not describe any area as making the course harder.")
    if declined:
        parts.append(f"They preferred not to discuss: {', '.join(declined)}.")
    return " ".join(parts)


def _student_section(domains: list[dict[str, Any]], focus: list[str], ai_text: str | None) -> dict[str, Any]:
    heard = []
    order = focus + [d["domain"] for d in domains if d["domain"] not in focus]
    by_id = {d["domain"]: d for d in domains}
    for dom_id in order:
        d = by_id[dom_id]
        if d["status"] == "discussed" and d["evidence"]:
            heard.append({"domain": dom_id, "title": d["title"], "turn": d["evidence"][0]["turn"],
                          "quote": d["evidence"][0]["quote"]})
        if len(heard) == 3:
            break
    steps = [STUDENT_STEPS[f] for f in focus]
    if "support" not in focus and focus:
        steps.append(STUDENT_STEPS["support"])
    if not steps:
        steps = list(STUDENT_STEPS_DEFAULT)
    if focus:
        areas = " and ".join(DOMAIN_BY_ID[f].title.lower() for f in focus)
        template = (f"Thank you for talking this through. You spoke most about {areas}. Here is what we heard, in "
                    "your own words, and a few small steps you could try. None of this changes any score.")
    else:
        template = ("Thank you for talking this through. It sounds like things are mostly manageable right now. "
                    "Here is what we heard, in your own words. None of this changes any score.")
    return {
        "summary": ai_text or template,
        "summary_source": "llm" if ai_text else "template",
        "heard": heard,
        "next_steps": steps[:3],
        "support": SUPPORT_FOOTER,
    }


def build_report(state: CheckinState, llm: LLMProvider | None = None, ai_summaries: bool = False) -> dict[str, Any]:
    """Build the student and mentor reports. Needs no LLM; `ai_summaries` adds the optional narrative."""
    if state.status == "active":
        raise ValueError("check-in is still active")
    student_turns = state.student_turns()

    domains = [_domain_entry(dom_id, [a for a in state.assessments if a.domain == dom_id]) for dom_id in state.plan]
    validated = validate_evidence(domains, student_turns)  # drops anything not verbatim in its cited turn
    focus = focus_domains(domains)

    calls: list[dict[str, Any]] = []
    ai = {"student": None, "mentor": None}
    urgent = state.status == "stopped_safety"
    if ai_summaries and llm is not None and not urgent:
        ai, calls = _llm_summaries(state, domains, llm)

    report: dict[str, Any] = {
        "version": REPORT_VERSION,
        "checkin_id": state.id,
        "student_key": state.student_key,
        "checkpoint": state.checkpoint,
        "generated_at": _now(),
        "status": state.status,
        "urgent": urgent,
        "header": _header(state),
        "urgent_followup": None,
        "mentor": {
            "summary": _mentor_summary(domains, focus),
            "ai_summary": ai["mentor"],
            "focus_domains": focus,
            "domains": domains,
        },
        "student": _student_section(domains, focus, ai["student"]),
        "grounding": _grounding_stats(state, validated),
        "llm_calls": calls,
    }

    if urgent:
        info = state.safety or {}
        turn = info.get("turn")
        report["urgent_followup"] = {
            "reason": info.get("reason"),
            "detected_by": info.get("source"),
            "turn": turn,
            "student_words": student_turns.get(turn) if turn is not None else None,
            "action": URGENT_ACTION,
        }
        report["mentor"]["summary"] = ("URGENT: the check-in was paused because the student said something that "
                                       "needs a person to follow up today. " + report["mentor"]["summary"])
        report["student"] = {
            "summary": safety.SAFETY_MESSAGE,
            "summary_source": "template",
            "heard": [],
            "next_steps": [],
            "support": SUPPORT_FOOTER,
        }
    return report

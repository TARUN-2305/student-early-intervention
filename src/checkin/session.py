"""The check-in conversation as a small, testable state machine.

    start -> [ask domain question -> student answers -> safety -> assess -> (probe?)]* -> close

The LLM is used for two things only: understanding an answer (summary, a verbatim quote,
whether a gentle follow-up would help) and wording that follow-up. Opening context,
domain questions, acknowledgements and the closing are fixed templates. If the LLM fails
or says something off-limits, the engine falls back to templates and keeps going.
"""

from __future__ import annotations

import re
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

from src.checkin import safety
from src.checkin.blueprint import (
    ACKNOWLEDGEMENTS,
    CLOSING_MESSAGE,
    DOMAIN_BY_ID,
    context_points,
    opening_message,
    plan_domains,
)
from src.checkin.grounding import ground_quote
from src.checkin.llm import LLMError, LLMProvider

_DECLINE_RE = re.compile(
    r"\b(skip|pass|rather not|prefer not|don'?t want to (talk|say|answer|discuss)|no comment|next question)\b",
    re.IGNORECASE,
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Turn:
    index: int
    role: str          # "interviewer" | "student"
    text: str
    kind: str          # opening | question | followup | answer | closing | safety
    domain: str | None = None
    source: str = "text"  # text | voice
    at: str = field(default_factory=_now)
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Assessment:
    domain: str
    turn: int          # index of the student turn this assesses
    covered: bool
    declined: bool
    summary: str
    quote: str
    concern: str = "unknown"        # none | some | clear | unknown (how much this area seems to make study harder)
    concern_source: str = "none"    # llm | keywords | none
    quote_source: str = "none"      # model (verbatim) | substituted (model quote was not verbatim) | sentence | none


@dataclass
class CheckinState:
    id: str
    student_key: str
    checkpoint: str
    adaptive: bool
    seeded: bool
    plan: list[str]
    context: list[str]
    model_context: dict[str, Any]
    max_questions: int
    max_probes: int
    domain_pos: int = 0
    probes_in_domain: int = 0
    questions_asked: int = 0
    status: str = "active"   # active | completed | stopped_safety
    safety: dict[str, Any] | None = None
    turns: list[Turn] = field(default_factory=list)
    assessments: list[Assessment] = field(default_factory=list)
    llm_calls: list[dict[str, Any]] = field(default_factory=list)
    llm_failures: int = 0
    provider: str = "template"
    created_at: str = field(default_factory=_now)

    @property
    def current_domain(self) -> str | None:
        return self.plan[self.domain_pos] if self.domain_pos < len(self.plan) else None

    def last_question(self) -> Turn | None:
        return next((t for t in reversed(self.turns) if t.role == "interviewer"), None)

    def student_turns(self) -> dict[int, str]:
        return {t.index: t.text for t in self.turns if t.role == "student"}

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "CheckinState":
        d = dict(d)
        d["turns"] = [Turn(**t) for t in d.get("turns", [])]
        d["assessments"] = [Assessment(**a) for a in d.get("assessments", [])]
        return cls(**d)


# Everything fixed lives in the system prompt and only the answer-specific lines go in the user
# message, so Ollama reuses the cached prefix instead of re-reading ~250 tokens on every answer.
_ASSESS_SYSTEM = (
    "You help run a short, supportive academic check-in with a university student. You never diagnose, never "
    "give medical advice, never judge or blame, and never speculate beyond what the student said.\n"
    "You are given one area of the check-in, the question asked and the student's answer. "
    "Reply only with a JSON object with exactly these keys:\n"
    '- "covered": true if the answer tells us something about this area, else false\n'
    '- "summary": one sentence (max 25 words), third person, only what the student actually said\n'
    '- "evidence_quote": copy 3 to 25 consecutive words EXACTLY from the student\'s answer that support the summary\n'
    '- "concern": how much this area seems to be making the course harder for the student, judged only from what '
    'they said: "none", "some" or "clear"\n'
    '- "needs_followup": true only if one gentle follow-up would clearly help understand the student\'s situation\n'
    '- "followup_question": if needs_followup, ONE short, open, kind question (no "why did you", no advice), else ""'
)

_ASSESS_TEMPLATE = """Area: {title} (we want to understand {goal}).
Question asked: "{question}"
Student's answer: "{answer}"

Return the JSON object. Write "summary" about the student in the third person ("The student ..."), never as "I"."""

# qwen2.5:1.5b often copied the answer as the summary ("I work night shifts ..."); 3 of 4 on a
# 2 Dec 2026 A/B before the reminder above, 0 of 4 after. The mentor report reads these summaries,
# so a first-person one is replaced by the quoted fallback rather than shown as an observation.
_FIRST_PERSON_RE = re.compile(r"\b(I|I'm|I've|I'd|I'll|me|my|mine|myself)\b", re.IGNORECASE)

_CONCERNS = ("none", "some", "clear")

# Template-mode fallback only: a crude word list, used when no LLM answer is available.
_DIFFICULTY_RE = re.compile(
    r"\b(hard|harder|difficult|struggl\w*|behind|stress\w*|overwhelm\w*|anxious|worr\w*|tired|exhaust\w*|"
    r"confus\w*|lost|stuck|can'?t|cannot|no time|too (much|many)|late|miss(ed|ing)|fail\w*|alone|lonely|"
    r"unmotivated|bored|pointless|sick|ill|pressure)\b",
    re.IGNORECASE,
)


class CheckinEngine:
    def __init__(self, llm: LLMProvider | None, max_questions: int = 12, max_probes: int = 1,
                 use_llm_safety: bool = True, safety_trigger: str = "clear"):
        if safety_trigger not in safety.TRIGGER_LEVELS:
            raise ValueError(f"safety_trigger must be one of {sorted(safety.TRIGGER_LEVELS)}")
        self.llm = llm
        self.max_questions = max_questions
        self.max_probes = max_probes
        self.use_llm_safety = use_llm_safety
        self.safety_trigger = safety_trigger

    # ------------------------------------------------------------------ public API
    def start(self, *, student_key: str, checkpoint: str, drivers: list[dict[str, Any]],
              features: dict[str, Any], model_context: dict[str, Any] | None = None,
              adaptive: bool = True, seeded: bool = True) -> CheckinState:
        plan = plan_domains(drivers, seeded=seeded)
        points = context_points(features, drivers) if seeded else []
        state = CheckinState(
            id=uuid.uuid4().hex[:12], student_key=student_key, checkpoint=checkpoint,
            adaptive=adaptive, seeded=seeded, plan=plan, context=points,
            model_context=model_context or {}, max_questions=self.max_questions, max_probes=self.max_probes,
            provider=f"{self.llm.name}:{self.llm.model}" if self.llm else "template",
        )
        first = DOMAIN_BY_ID[plan[0]]
        self._add(state, "interviewer", opening_message(points, first.question), "opening", first.id)
        state.questions_asked = 1
        return state

    def answer(self, state: CheckinState, text: str, source: str = "text",
               meta: dict[str, Any] | None = None) -> CheckinState:
        if state.status != "active":
            raise ValueError(f"check-in is {state.status}")
        text = (text or "").strip()
        if not text:
            raise ValueError("empty answer")
        domain_id = state.current_domain
        student_turn = self._add(state, "student", text, "answer", domain_id, source=source, meta=meta or {})

        result, calls = safety.check(text, self.llm, use_llm=self.use_llm_safety, trigger=self.safety_trigger)
        self._record_calls(state, calls)
        if result.level is not None:
            student_turn.meta["safety_level"] = result.level  # kept for evaluation, never shown to the student
        if result.triggered:
            state.status = "stopped_safety"
            state.safety = {**result.to_dict(), "turn": student_turn.index}
            self._add(state, "interviewer", safety.SAFETY_MESSAGE, "safety", domain_id)
            return state

        question = state.last_question().text if state.last_question() else ""
        assessment, followup = self._assess(state, domain_id, question, text, student_turn.index)
        state.assessments.append(assessment)

        can_probe = (state.adaptive and not assessment.declined
                     and state.probes_in_domain < state.max_probes
                     and state.questions_asked < state.max_questions)
        if can_probe and followup:
            state.probes_in_domain += 1
            state.questions_asked += 1
            self._add(state, "interviewer", followup, "followup", domain_id)
            return state

        self._advance(state, declined=assessment.declined)
        return state

    # ------------------------------------------------------------------ internals
    def _add(self, state: CheckinState, role: str, text: str, kind: str, domain: str | None,
             source: str = "text", meta: dict[str, Any] | None = None) -> Turn:
        turn = Turn(index=len(state.turns), role=role, text=text, kind=kind, domain=domain,
                    source=source, meta=meta or {})
        state.turns.append(turn)
        return turn

    def _record_calls(self, state: CheckinState, calls: list[Any]) -> None:
        state.llm_calls.extend(c.to_dict() for c in calls)

    def _advance(self, state: CheckinState, declined: bool = False) -> None:
        state.domain_pos += 1
        state.probes_in_domain = 0
        nxt = state.current_domain
        if nxt is None or state.questions_asked >= state.max_questions:
            state.status = "completed"
            self._add(state, "interviewer", CLOSING_MESSAGE, "closing", None)
            return
        ack = "No problem, we can skip that." if declined else ACKNOWLEDGEMENTS[state.domain_pos % len(ACKNOWLEDGEMENTS)]
        state.questions_asked += 1
        self._add(state, "interviewer", f"{ack} {DOMAIN_BY_ID[nxt].question}", "question", nxt)

    def _template_probe(self, state: CheckinState, domain_id: str) -> str:
        probes = DOMAIN_BY_ID[domain_id].probes
        return probes[state.probes_in_domain % len(probes)]

    def _assess(self, state: CheckinState, domain_id: str, question: str, answer: str,
                turn_index: int) -> tuple[Assessment, str | None]:
        domain = DOMAIN_BY_ID[domain_id]
        declined = bool(_DECLINE_RE.search(answer)) and len(answer.split()) <= 12
        if declined:
            return Assessment(domain_id, turn_index, False, True, "The student preferred not to discuss this.", "",
                              concern="unknown", concern_source="none", quote_source="none"), None

        short = len(answer.split()) < 5
        data: dict[str, Any] = {}
        if self.llm is not None:
            prompt = _ASSESS_TEMPLATE.format(title=domain.title, goal=domain.goal, question=question,
                                             answer=answer.replace('"', "'"))
            try:
                start = time.perf_counter()
                data, call = self.llm.chat_json(_ASSESS_SYSTEM, prompt, purpose="assess", temperature=0.2,
                                                max_tokens=220)
                self._record_calls(state, [call])
                data["_seconds"] = time.perf_counter() - start
            except LLMError:
                state.llm_failures += 1
                data = {}

        summary = str(data.get("summary") or "").strip()
        if (not summary or safety.has_diagnostic_language(summary) or len(summary.split()) > 40
                or _FIRST_PERSON_RE.search(summary)):
            summary = f"In their words: \"{' '.join(answer.split()[:25])}{'...' if len(answer.split()) > 25 else ''}\""
        model_quote = str(data.get("evidence_quote") or "").strip()
        quote = ground_quote(model_quote, answer, hint=summary)
        if model_quote:
            quote_source = "model" if quote == model_quote else "substituted"
        else:
            quote_source = "sentence"
        covered = bool(data.get("covered", not short)) if data else not short

        concern = str(data.get("concern") or "").strip().lower()
        if concern in _CONCERNS:
            concern_source = "llm"
        else:
            concern = "some" if _DIFFICULTY_RE.search(answer) else "none"
            concern_source = "keywords"

        followup: str | None = None
        if state.adaptive:
            wants = bool(data.get("needs_followup")) if data else short
            if wants or short:
                candidate = str(data.get("followup_question") or "").strip()
                if self._acceptable_question(candidate):
                    followup = candidate
                else:
                    followup = self._template_probe(state, domain_id)
        return Assessment(domain_id, turn_index, covered, False, summary, quote, concern=concern,
                          concern_source=concern_source, quote_source=quote_source), followup

    @staticmethod
    def _acceptable_question(q: str) -> bool:
        return (bool(q) and q.endswith("?") and 15 <= len(q) <= 220 and q.count("?") <= 2
                and not safety.has_diagnostic_language(q)
                and not re.search(r"\bwhy (did|didn'?t|haven'?t|aren'?t|don'?t) you\b", q, re.IGNORECASE))

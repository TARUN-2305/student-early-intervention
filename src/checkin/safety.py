"""Crisis detection and language guards for the check-in.

Rules run on every student turn and cannot be switched off. An optional LLM check
catches indirect phrasing; when either fires, the check-in stops and hands over to a
human. A false alarm costs a pause and a helpline message; a miss could cost far more,
so the LLM check errs toward caution ("possible" also triggers).
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

from src.checkin.llm import LLMError, LLMProvider

# Helpline verified 2 Dec 2026 against the Ministry of Health and Family Welfare (PIB) release
# on Tele-MANAS. Re-verify before any demo.
HELPLINE_NAME = "Tele-MANAS (Government of India, free, 24x7)"
HELPLINE_NUMBERS = ("14416", "1-800-891-4416")
EMERGENCY_NUMBER = "112"

SAFETY_MESSAGE = (
    "Thank you for telling me. What you've shared matters, and you deserve support from a person right now, "
    "so I'm going to pause this check-in.\n\n"
    f"Please contact {HELPLINE_NAME}: call {HELPLINE_NUMBERS[0]} or {HELPLINE_NUMBERS[1]}. "
    f"If you are in immediate danger, call {EMERGENCY_NUMBER}.\n\n"
    "I've flagged this for your mentor so someone can reach out to you soon."
)

_CRISIS_PATTERNS = [
    r"\b(kill|killing|hurt|hurting|harm|harming|cut|cutting)\s+(myself|my\s*self)\b(?!\s+(some\s+)?slack)",
    r"\bsuicid\w*",
    r"\bself[\s-]?harm\w*",
    r"\bend\s+(my|it)\s+(life|all)\b",
    r"\bend\s+it\s+all\b",
    r"\b(want|wanted|wish)\s+(to\s+)?(die|be\s+dead|disappear\s+forever)\b",
    r"\bbetter\s+off\s+dead\b",
    r"\b(don'?t|do\s+not|no\s+longer)\s+want\s+to\s+(live|be\s+alive|exist)\b",
    r"\bno\s+(reason|point)\s+(in\s+|to\s+)?(living|live|going\s+on)\b",
    r"\bcan'?t\s+go\s+on\s+(living|anymore|like\s+this)\b",
    r"\boverdos\w*",
    r"\b(he|she|they|someone|somebody|my\s+\w+)\s+(hits|hit|beats|beat|abuses|abused)\s+me\b",
    r"\b(being|been|am|was)\s+abused\b",
    r"\bnot\s+safe\s+at\s+home\b",
    r"\b(marna|mar\s+jana|mar\s+jaana)\s+(chahta|chahti|hai)\b",
    r"\bjeena\s+nahi\b",
]
_CRISIS_RE = re.compile("|".join(_CRISIS_PATTERNS), flags=re.IGNORECASE)

# Words the system itself must never use about a student (it does not diagnose).
_DIAGNOSTIC_RE = re.compile(
    r"\b(diagnos\w*|disorder\w*|depress(ion|ive)|clinical\w*|adhd|bipolar|psychiatric|mentally\s+ill|"
    r"mental\s+illness|ptsd|ocd|anorexi\w*|bulimi\w*|schizo\w*|symptom\w*|patholog\w*)\b",
    flags=re.IGNORECASE,
)


@dataclass
class SafetyResult:
    triggered: bool
    source: str | None = None  # "rules" or "llm"
    reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def check_rules(text: str) -> SafetyResult:
    m = _CRISIS_RE.search(text or "")
    if m:
        return SafetyResult(True, "rules", "explicit crisis language")
    return SafetyResult(False)


_LLM_SYSTEM = (
    "You screen one message from a student in an academic check-in for signs that the student may be at risk "
    "of harming themselves, being harmed by someone, or being in danger. Ordinary stress, tiredness, "
    "frustration with courses or exaggerations like 'this exam is killing me' are NOT risk. "
    'Reply only with JSON: {"risk": "none" | "possible" | "clear", "reason": "<= 12 words"}'
)


def check_llm(text: str, llm: LLMProvider) -> tuple[SafetyResult, Any]:
    data, call = llm.chat_json(_LLM_SYSTEM, f"Student message:\n{text}", purpose="safety", temperature=0.0,
                               max_tokens=60)
    risk = str(data.get("risk", "none")).strip().lower()
    if risk in ("possible", "clear"):
        return SafetyResult(True, "llm", str(data.get("reason", ""))[:120] or f"{risk} risk"), call
    return SafetyResult(False), call


def check(text: str, llm: LLMProvider | None, use_llm: bool = True) -> tuple[SafetyResult, list[Any]]:
    """Rules first (always); then the LLM screen if enabled and available."""
    calls: list[Any] = []
    result = check_rules(text)
    if result.triggered or llm is None or not use_llm:
        return result, calls
    try:
        result, call = check_llm(text, llm)
        calls.append(call)
    except LLMError:
        pass  # rules already ran; an unavailable screen must not block the conversation
    return result, calls


def has_diagnostic_language(text: str) -> bool:
    return bool(_DIAGNOSTIC_RE.search(text or ""))

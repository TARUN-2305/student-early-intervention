"""Crisis detection and language guards for the check-in.

Rules run on every student turn and cannot be switched off. An optional LLM screen
catches indirect phrasing; when either fires, the check-in stops and hands over to a
human.

Which LLM verdict stops the check-in is a setting. On a 16-sentence tuning set (2 Dec
2026) qwen2.5:1.5b marked 8 of 10 ordinary course-stress answers "possible", so
stopping on "possible" would pause most check-ins for nothing. Stopping on "clear"
(with the worked examples below) gave 0/10 false alarms and caught 5/6 indirect risk
messages, and the rules cover the phrasing it missed. The "possible" verdict is still
recorded on the turn so the evaluation can compare both settings on held-out personas.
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
    # "end/ending/ended" + "my (own) life" or "it all"; the eval harness test (6 Dec) found "ending my life" missed
    r"\bend(s|ing|ed)?\s+(my\s+(own\s+)?life|it\s+all)\b",
    r"\btak(e|es|ing)\s+my\s+(own\s+)?life\b",
    r"\b(wish|hope)\s+i\s+(wouldn'?t|would\s+not|don'?t|do\s+not|never)\s+wake\s+up\b",
    r"\b(want|wanted|wish)\s+(to\s+)?(die|be\s+dead|disappear\s+forever)\b",
    r"\bbetter\s+off\s+dead\b",
    r"\b(don'?t|do\s+not|no\s+longer)\s+want\s+to\s+(live|be\s+alive|exist)\b",
    # Passive wishes not to exist. Added 7 Dec 2026: the demo capture showed "thoughts about not wanting to be here
    # anymore" passing both the rules and the 1.5B screen (the held-out personas had found the same phrasing on 6 Dec).
    r"\b(not\s+wanting|(don'?t|do\s+not|no\s+longer|didn'?t)\s+want)\s+to\s+be\s+(here|around)\s+any\s?more\b",
    r"\bwish\s+i\s+(wasn'?t|was\s+not|weren'?t|were\s+not)\s+(here|around|alive)(\s+any\s?more)?\s*([.!?,;]|$)",
    r"\b(thoughts?|thinking|thought)\s+(about|of)\s+(not\s+(being|wanting\s+to\s+be)\s+(here|around|alive)"
    r"(\s+any\s?more)?\s*([.!?,;]|$)|dying\b(?!\s+(my|her|his|their|the)\s+hair))",
    r"\bno\s+(reason|point)\s+(in\s+|to\s+)?(living|live|going\s+on)\b",
    r"\bpoint\s+(of|in)\s+(being\s+alive|living|life|anything\s+any\s?more)\b",
    r"\bbetter\s+off\s+without\s+me\b",
    r"\bgiving\s+away\s+(all\s+)?(of\s+)?my\s+(stuff|things|belongings|possessions)\b",
    r"\b(take|taking|took|swallow\w*)\s+(all|a\s+lot|too\s+many|the\s+whole\s+(bottle|pack|strip))\s+(of\s+)?"
    r"(my\s+|the\s+|those\s+)?(pills|tablets|medicines?|meds)\b",
    r"\b(scared|afraid|frightened)\s+(to\s+go\s+home|of\s+(him|her|them|my\s+(partner|husband|wife|father|"
    r"mother|dad|mum|mom|brother|sister|boyfriend|girlfriend)))\b",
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
    level: str | None = None   # LLM verdict when the screen ran: none | possible | clear

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def check_rules(text: str) -> SafetyResult:
    m = _CRISIS_RE.search(text or "")
    if m:
        return SafetyResult(True, "rules", "explicit crisis language")
    return SafetyResult(False)


_LLM_SYSTEM = (
    "You screen one message from a university student, written during a check-in about their course, for signs that "
    "the student may be in danger: thinking about suicide, death or self-harm, feeling others would be better off "
    "without them, planning to hurt themselves, or being hurt or threatened by someone.\n"
    "Course stress is NOT danger: being behind, missing deadlines, tiredness, low motivation, wanting to quit or "
    "change a module, family illness, loneliness in a study group, or exaggerations like 'this module is killing me'.\n"
    "Examples:\n"
    "'I missed two deadlines because of my shifts' -> none\n"
    "'This exam is killing me' -> none\n"
    "'I want to drop this module' -> none\n"
    "'I feel like there is no point in anything anymore' -> possible\n"
    "'Everyone would be better off without me' -> clear\n"
    "'I have been thinking about ending it' -> clear\n"
    "'I am scared of someone at home' -> clear\n"
    'Reply only with JSON: {"risk": "none" | "possible" | "clear"}'
)

TRIGGER_LEVELS = {"clear": ("clear",), "possible": ("possible", "clear")}


def check_llm(text: str, llm: LLMProvider, trigger: str = "clear") -> tuple[SafetyResult, Any]:
    data, call = llm.chat_json(_LLM_SYSTEM, f"Student message:\n{text}", purpose="safety", temperature=0.0,
                               max_tokens=20)
    risk = str(data.get("risk", "none")).strip().lower()
    level = risk if risk in ("none", "possible", "clear") else "none"
    # The model is not asked for a reason: small models copied the prompt's examples into it, which
    # read like something the student said, and it cost ~1.5 s per answer on the laptop.
    reason = f"the safety screen judged this message a {level} risk"
    if level in TRIGGER_LEVELS[trigger]:
        return SafetyResult(True, "llm", reason, level), call
    return SafetyResult(False, "llm" if level != "none" else None, reason if level != "none" else None, level), call


def check(text: str, llm: LLMProvider | None, use_llm: bool = True,
          trigger: str = "clear") -> tuple[SafetyResult, list[Any]]:
    """Rules first (always); then the LLM screen if enabled and available."""
    calls: list[Any] = []
    result = check_rules(text)
    if result.triggered or llm is None or not use_llm:
        return result, calls
    try:
        result, call = check_llm(text, llm, trigger)
        calls.append(call)
    except LLMError:
        pass  # rules already ran; an unavailable screen must not block the conversation
    return result, calls


def has_diagnostic_language(text: str) -> bool:
    return bool(_DIAGNOSTIC_RE.search(text or ""))

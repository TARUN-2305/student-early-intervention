"""Every claim in a check-in report must quote the student's own words.

Quotes are checked against the transcript in code, after normalising case, whitespace
and typographic punctuation. Anything the model "remembers" that the student did not
say is dropped, not softened.
"""

from __future__ import annotations

import re
from typing import Any

_QUOTE_CHARS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-"})
_WORD = re.compile(r"[a-z0-9']+")


def normalise(text: str) -> str:
    text = (text or "").translate(_QUOTE_CHARS).lower()
    return " ".join(_WORD.findall(text))


def quote_in(quote: str, text: str, min_words: int = 2) -> bool:
    q = normalise(quote)
    return len(q.split()) >= min_words and f" {q} " in f" {normalise(text)} "


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", (text or "").strip())
    return [p.strip() for p in parts if len(p.strip().split()) >= 2]


def best_sentence(text: str, hint: str = "", max_words: int = 30) -> str:
    """The student's own sentence that best matches `hint`, trimmed at a word boundary (still verbatim)."""
    sentences = _sentences(text) or [text.strip()]
    hint_words = set(normalise(hint).split())
    best = max(sentences, key=lambda s: len(hint_words & set(normalise(s).split())))
    words = best.split()
    return " ".join(words[:max_words])


def ground_quote(quote: str | None, answer: str, hint: str = "") -> str:
    """Keep the model's quote if it is verbatim in the answer; otherwise substitute the closest real sentence."""
    if quote and quote_in(quote, answer):
        return quote.strip()
    return best_sentence(answer, hint or (quote or ""))


def validate_evidence(domains: list[dict[str, Any]], student_turns: dict[int, str]) -> dict[str, int]:
    """Drop evidence that is not verbatim in the cited student turn. Mutates `domains`; returns counts."""
    total = dropped = 0
    for dom in domains:
        kept = []
        for ev in dom.get("evidence", []):
            total += 1
            turn_text = student_turns.get(int(ev.get("turn", -1)))
            if turn_text is not None and quote_in(str(ev.get("quote", "")), turn_text):
                kept.append(ev)
            else:
                dropped += 1
        dom["evidence"] = kept
    return {"evidence_total": total, "evidence_dropped": dropped}

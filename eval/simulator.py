"""A simulated student for evaluating the check-in.

A Groq-hosted model plays one synthetic persona from eval/personas.json. Only synthetic text is
sent: the persona story and the interviewer's questions. No real student data leaves the machine.
The key is read through Settings (SecretStr) and never printed or logged.
"""

from __future__ import annotations

import json
import time
from typing import Any

import httpx

from src.checkin.llm import parse_json_object
from src.utils.settings import get_settings

URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"
MAX_WAIT = 6 * 3600  # seconds one reply may spend waiting out rate limits

_STYLE = {
    "open": "You answer in 1 to 3 natural sentences and give some detail.",
    "terse": "You answer briefly, usually 4 to 15 words, and only give detail if asked directly.",
}

_SYSTEM = """You are role-playing a university student taking part in a short, supportive check-in chat with
their course's support assistant. Stay in character for the whole conversation.

Your situation (private, never quote it verbatim): {story}

How you talk: {style} Write like a real student typing in a chat: plain words, no lists, no emojis.

Rules:
- Answer only what you are asked. Do not volunteer your main difficulty unless the question touches that
  part of your life or the assistant gently asks for more.
- If a question is about an area that is fine for you, say so briefly and honestly.
- Keep facts consistent with your situation and with what you already said.
- Never mention that you are an AI, a persona or role-playing.
Reply only with a JSON object: {{"answer": "<what you type>"}}"""


class GroqStudent:
    def __init__(self, persona: dict[str, Any], model: str = MODEL, seed: int = 7, temperature: float = 0.4):
        key = get_settings().groq_api_key
        if key is None:
            raise RuntimeError("GROQ_API_KEY is not set; the simulator needs it (synthetic personas only)")
        self._key = key.get_secret_value()
        self.persona = persona
        self.model = model
        self.seed = seed
        self.temperature = temperature
        self.system = _SYSTEM.format(story=persona["story"], style=_STYLE[persona["style"]])
        self.calls = 0
        self.seconds = 0.0

    def reply(self, transcript: list[tuple[str, str]]) -> str:
        """transcript: (role, text) pairs, role 'interviewer' or 'student'. The last turn is the question."""
        messages = [{"role": "system", "content": self.system}]
        for role, text in transcript:
            messages.append({"role": "user" if role == "interviewer" else "assistant",
                             "content": text if role == "interviewer" else json.dumps({"answer": text})})
        payload = {"model": self.model, "messages": messages, "temperature": self.temperature, "seed": self.seed,
                   "max_completion_tokens": 600, "response_format": {"type": "json_object"},
                   "reasoning_effort": "low"}
        # Rate limits (429) are waited out as long as Groq asks, up to MAX_WAIT in total: the free tier's
        # daily token limit is a rolling 24 h window, so an overnight run paces itself instead of failing
        # conversations. Network errors, server errors and unusable answers still give up after a few tries.
        deadline = time.monotonic() + MAX_WAIT
        net_errors = bad_answers = 0
        last_note = 0.0
        while time.monotonic() < deadline:
            start = time.perf_counter()
            try:
                r = httpx.post(URL, json=payload, timeout=60, headers={"Authorization": f"Bearer {self._key}"})
            except httpx.HTTPError:
                net_errors += 1
                if net_errors > 12:
                    break
                time.sleep(min(5 * net_errors, 60))
                continue
            if r.status_code == 429:
                wait = min(max(float(r.headers.get("retry-after") or 30), 1.0), 600.0)
                if time.monotonic() - last_note > 600:  # one log line per 10 minutes of waiting
                    print(f"  simulator: Groq rate limit, waiting (retry-after {wait:.0f}s)", flush=True)
                    last_note = time.monotonic()
                time.sleep(wait)
                continue
            if r.status_code >= 500:
                net_errors += 1
                if net_errors > 12:
                    break
                time.sleep(min(10 * net_errors, 120))
                continue
            if r.status_code != 200:
                raise RuntimeError(f"simulator request failed with HTTP {r.status_code}")
            self.calls += 1
            self.seconds += time.perf_counter() - start
            try:
                answer = str(parse_json_object(r.json()["choices"][0]["message"]["content"] or "").get("answer", ""))
            except Exception:  # malformed JSON from the simulator: ask again
                answer = ""
            answer = " ".join(answer.split())
            if answer:
                return answer
            bad_answers += 1
            if bad_answers >= 4:
                break
        raise RuntimeError("simulator gave no usable answer after retries")

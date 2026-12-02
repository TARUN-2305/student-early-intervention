"""LLM providers for the check-in. They only ever return JSON; they never score risk.

Ollama (local) is the default. Groq is opt-in and must only see synthetic or demo text.
FakeProvider makes the engine testable without any model.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import asdict, dataclass
from typing import Any, Callable, Protocol

import httpx

from src.utils.settings import Settings


class LLMError(RuntimeError):
    """Any provider failure. The engine catches it and falls back to template behaviour."""


@dataclass
class LLMCall:
    provider: str
    model: str
    purpose: str
    seconds: float
    prompt_tokens: int
    completion_tokens: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class LLMProvider(Protocol):
    name: str
    model: str

    def chat_json(self, system: str, user: str, *, purpose: str, temperature: float = 0.2,
                  max_tokens: int = 300) -> tuple[dict[str, Any], LLMCall]: ...

    def is_available(self) -> bool: ...


def parse_json_object(text: str) -> dict[str, Any]:
    """Parse a JSON object, tolerating code fences or text around it."""
    text = text.strip()
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise LLMError("model did not return JSON") from None
        try:
            value = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise LLMError("model returned malformed JSON") from exc
    if not isinstance(value, dict):
        raise LLMError("model returned JSON that is not an object")
    return value


class OllamaProvider:
    name = "ollama"

    def __init__(self, url: str, model: str, timeout: float = 90.0, keep_alive: str = "30m"):
        self.url = url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.keep_alive = keep_alive  # Ollama unloads after 5 min by default; a reload costs ~3 s

    def chat_json(self, system: str, user: str, *, purpose: str, temperature: float = 0.2,
                  max_tokens: int = 300) -> tuple[dict[str, Any], LLMCall]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "format": "json",
            "stream": False,
            "keep_alive": self.keep_alive,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        if self.model.startswith("qwen3"):
            payload["think"] = False  # answer directly; thinking tokens only cost time here
        start = time.perf_counter()
        try:
            r = httpx.post(f"{self.url}/api/chat", json=payload, timeout=self.timeout)
            r.raise_for_status()
            data = r.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise LLMError(f"ollama request failed: {type(exc).__name__}") from exc
        call = LLMCall(self.name, self.model, purpose, round(time.perf_counter() - start, 3),
                       int(data.get("prompt_eval_count") or 0), int(data.get("eval_count") or 0))
        return parse_json_object(data.get("message", {}).get("content", "")), call

    def is_available(self) -> bool:
        try:
            r = httpx.get(f"{self.url}/api/tags", timeout=3)
            names = {m.get("name") for m in r.json().get("models", [])}
            return r.status_code == 200 and (self.model in names or f"{self.model}:latest" in names)
        except (httpx.HTTPError, ValueError):
            return False


class GroqProvider:
    name = "groq"
    URL = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(self, api_key: str, model: str, timeout: float = 60.0):
        self._key = api_key
        self.model = model
        self.timeout = timeout

    def chat_json(self, system: str, user: str, *, purpose: str, temperature: float = 0.2,
                  max_tokens: int = 300) -> tuple[dict[str, Any], LLMCall]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": temperature,
            "max_completion_tokens": max(max_tokens * 4, 1024),
            "response_format": {"type": "json_object"},
        }
        if self.model.startswith("openai/gpt-oss"):
            payload["reasoning_effort"] = "low"
        start = time.perf_counter()
        try:
            r = httpx.post(self.URL, json=payload, timeout=self.timeout,
                           headers={"Authorization": f"Bearer {self._key}"})
            r.raise_for_status()
            data = r.json()
        except (httpx.HTTPError, ValueError) as exc:
            # never include the response body or headers: they could echo request details
            raise LLMError(f"groq request failed: {type(exc).__name__}") from exc
        usage = data.get("usage", {})
        call = LLMCall(self.name, self.model, purpose, round(time.perf_counter() - start, 3),
                       int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0))
        return parse_json_object(data["choices"][0]["message"]["content"] or ""), call

    def is_available(self) -> bool:
        return bool(self._key)


class FakeProvider:
    """Deterministic provider for tests: `responder(purpose, system, user) -> dict` or raises."""

    name = "fake"
    model = "fake"

    def __init__(self, responder: Callable[[str, str, str], dict[str, Any]]):
        self.responder = responder
        self.calls: list[tuple[str, str]] = []

    def chat_json(self, system: str, user: str, *, purpose: str, temperature: float = 0.2,
                  max_tokens: int = 300) -> tuple[dict[str, Any], LLMCall]:
        self.calls.append((purpose, user))
        return self.responder(purpose, system, user), LLMCall(self.name, self.model, purpose, 0.0, 0, 0)

    def is_available(self) -> bool:
        return True


def build_provider(settings: Settings, kind: str | None = None, model: str | None = None) -> LLMProvider | None:
    """Return the configured provider, or None for template-only mode."""
    kind = kind or settings.llm_provider
    if kind == "ollama":
        return OllamaProvider(settings.ollama_url, model or settings.ollama_model, settings.llm_timeout_s,
                              settings.ollama_keep_alive)
    if kind == "groq":
        if settings.groq_api_key is None:
            raise LLMError("GROQ_API_KEY is not set")
        return GroqProvider(settings.groq_api_key.get_secret_value(), model or settings.groq_model)
    return None

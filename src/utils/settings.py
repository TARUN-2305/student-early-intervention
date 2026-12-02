"""Runtime settings for the check-in, speech and API layers, read from `.env`.

API keys are SecretStr so they never appear in logs, reprs or error messages. Cloud
providers are opt-in: the defaults run everything locally (Ollama + faster-whisper).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    # Interviewer LLM
    llm_provider: Literal["ollama", "groq", "template"] = "ollama"
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:1.5b"
    ollama_keep_alive: str = "30m"  # keep the model loaded between answers
    groq_api_key: SecretStr | None = None
    groq_model: str = "openai/gpt-oss-20b"
    llm_timeout_s: float = 90.0

    # Speech-to-text (answers only; no acoustic analysis)
    stt_provider: Literal["local", "sarvam", "groq"] = "local"
    whisper_model: str = "small"
    whisper_language: str | None = "en"
    sarvam_api_key: SecretStr | None = None
    sarvam_stt_model: str = "saaras:v4"
    groq_stt_model: str = "whisper-large-v3-turbo"

    # Check-in
    checkin_max_questions: int = 12
    checkin_max_probes_per_domain: int = 1
    checkin_llm_safety: bool = True
    checkin_safety_trigger: Literal["clear", "possible"] = "clear"  # LLM verdict that stops a check-in
    report_ai_summaries: bool = False  # free-form AI narrative cannot be grounded; evaluation only

    # Storage
    db_path: Path = ROOT / "data" / "checkins.db"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

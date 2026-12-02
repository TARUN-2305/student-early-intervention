"""Speech-to-text for spoken check-in answers. Only the words are used.

No tone, pitch, emotion or other acoustic signal is extracted, stored or scored. Audio
is decoded in memory, transcribed, and discarded; only the transcript text is kept.

Providers:
  local   faster-whisper on CPU (int8). Default; audio never leaves the machine.
  sarvam  Sarvam AI speech-to-text (Indian English and Indian languages). Opt-in; clips under 30 s.
  groq    Groq-hosted Whisper. Opt-in.
"""

from __future__ import annotations

import io
import threading
import time
import wave
from dataclasses import asdict, dataclass
from typing import Any, Protocol

import httpx
import numpy as np

from src.utils.settings import Settings

SAMPLE_RATE = 16_000
MAX_ANSWER_SECONDS = 120.0


class STTError(RuntimeError):
    """Decoding or transcription failed. Messages never include keys or response bodies."""


@dataclass
class Transcript:
    text: str
    provider: str
    model: str
    language: str | None
    audio_seconds: float
    seconds: float  # processing time

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class STTProvider(Protocol):
    name: str
    model: str

    def transcribe(self, audio: np.ndarray) -> Transcript: ...


def decode_to_16k(data: bytes) -> np.ndarray:
    """Decode any browser recording (webm/opus, ogg, wav, mp3, m4a) to 16 kHz mono float32."""
    if not data:
        raise STTError("empty audio")
    # PyAV directly: faster_whisper.audio.decode_audio (1.2.1) passes an argument PyAV 19 removed.
    import av

    resampler = av.AudioResampler(format="s16", layout="mono", rate=SAMPLE_RATE)
    chunks: list[np.ndarray] = []
    try:
        with av.open(io.BytesIO(data), mode="r") as container:
            if not container.streams.audio:
                raise STTError("no audio stream in upload")
            for frame in container.decode(audio=0):
                for out in resampler.resample(frame):
                    chunks.append(out.to_ndarray().reshape(-1))
            for out in resampler.resample(None):  # flush
                chunks.append(out.to_ndarray().reshape(-1))
    except STTError:
        raise
    except Exception as exc:  # PyAV raises several error types for unreadable input
        raise STTError(f"could not decode audio: {type(exc).__name__}") from exc
    audio = (np.concatenate(chunks).astype(np.float32) / 32768.0) if chunks else np.zeros(0, np.float32)
    if audio.size == 0:
        raise STTError("audio contains no samples")
    if audio.size / SAMPLE_RATE > MAX_ANSWER_SECONDS:
        raise STTError(f"answer is longer than {int(MAX_ANSWER_SECONDS)} seconds")
    return audio.astype(np.float32, copy=False)


def to_wav_bytes(audio: np.ndarray) -> bytes:
    """16-bit PCM mono WAV at 16 kHz, the format the cloud providers accept everywhere."""
    pcm = (np.clip(audio, -1.0, 1.0) * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm)
    return buf.getvalue()


def _duration(audio: np.ndarray) -> float:
    return round(audio.size / SAMPLE_RATE, 2)


class LocalWhisperSTT:
    """faster-whisper on CPU. The model loads once, on first use, and is shared across requests."""

    name = "local"
    _models: dict[tuple[str, str], Any] = {}
    _lock = threading.Lock()

    def __init__(self, model: str = "small", language: str | None = "en", compute_type: str = "int8",
                 cpu_threads: int = 4):
        self.model = model
        self.language = language
        self.compute_type = compute_type
        self.cpu_threads = cpu_threads

    def _load(self) -> Any:
        key = (self.model, self.compute_type)
        with self._lock:
            if key not in self._models:
                from faster_whisper import WhisperModel

                self._models[key] = WhisperModel(self.model, device="cpu", compute_type=self.compute_type,
                                                 cpu_threads=self.cpu_threads)
            return self._models[key]

    def is_loaded(self) -> bool:
        return (self.model, self.compute_type) in self._models

    def transcribe(self, audio: np.ndarray) -> Transcript:
        start = time.perf_counter()
        try:
            segments, info = self._load().transcribe(audio, language=self.language, beam_size=1,
                                                     vad_filter=True, condition_on_previous_text=False)
            text = " ".join(s.text.strip() for s in segments).strip()
        except Exception as exc:
            raise STTError(f"local transcription failed: {type(exc).__name__}") from exc
        return Transcript(text, self.name, self.model, getattr(info, "language", self.language),
                          _duration(audio), round(time.perf_counter() - start, 3))


class SarvamSTT:
    """Sarvam AI speech-to-text REST API (synchronous endpoint, clips under 30 seconds)."""

    name = "sarvam"
    URL = "https://api.sarvam.ai/speech-to-text"
    MAX_SECONDS = 30.0

    def __init__(self, api_key: str, model: str = "saaras:v4", language_code: str = "en-IN",
                 timeout: float = 60.0, client: httpx.Client | None = None):
        self._key = api_key
        self.model = model
        self.language_code = language_code
        self.timeout = timeout
        self._client = client

    def transcribe(self, audio: np.ndarray) -> Transcript:
        if _duration(audio) >= self.MAX_SECONDS:
            raise STTError("Sarvam's synchronous API takes clips under 30 seconds; use the local model")
        files = {"file": ("answer.wav", to_wav_bytes(audio), "audio/wav")}
        data = {"model": self.model, "language_code": self.language_code}
        if self.model.startswith("saaras:v3") or self.model.startswith("saaras:v4"):
            data["mode"] = "transcribe"  # plain transcription in the spoken language, not translation
        start = time.perf_counter()
        try:
            client = self._client or httpx
            r = client.post(self.URL, files=files, data=data, timeout=self.timeout,
                            headers={"api-subscription-key": self._key})
            r.raise_for_status()
            body = r.json()
        except (httpx.HTTPError, ValueError) as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            raise STTError(f"sarvam request failed: {type(exc).__name__}{f' ({status})' if status else ''}") from exc
        text = str(body.get("transcript") or "").strip()
        return Transcript(text, self.name, self.model, body.get("language_code") or self.language_code,
                          _duration(audio), round(time.perf_counter() - start, 3))


class GroqSTT:
    """Groq's OpenAI-compatible transcription endpoint (hosted Whisper)."""

    name = "groq"
    URL = "https://api.groq.com/openai/v1/audio/transcriptions"

    def __init__(self, api_key: str, model: str = "whisper-large-v3-turbo", language: str | None = "en",
                 timeout: float = 60.0, client: httpx.Client | None = None):
        self._key = api_key
        self.model = model
        self.language = language
        self.timeout = timeout
        self._client = client

    def transcribe(self, audio: np.ndarray) -> Transcript:
        files = {"file": ("answer.wav", to_wav_bytes(audio), "audio/wav")}
        data = {"model": self.model, "response_format": "json", "temperature": "0"}
        if self.language:
            data["language"] = self.language
        start = time.perf_counter()
        try:
            client = self._client or httpx
            r = client.post(self.URL, files=files, data=data, timeout=self.timeout,
                            headers={"Authorization": f"Bearer {self._key}"})
            r.raise_for_status()
            body = r.json()
        except (httpx.HTTPError, ValueError) as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            raise STTError(f"groq request failed: {type(exc).__name__}{f' ({status})' if status else ''}") from exc
        return Transcript(str(body.get("text") or "").strip(), self.name, self.model, self.language,
                          _duration(audio), round(time.perf_counter() - start, 3))


def build_stt(settings: Settings, kind: str | None = None) -> STTProvider:
    kind = kind or settings.stt_provider
    if kind == "local":
        return LocalWhisperSTT(settings.whisper_model, settings.whisper_language)
    if kind == "sarvam":
        if settings.sarvam_api_key is None:
            raise STTError("SARVAM_API_KEY is not set")
        lang = "en-IN" if (settings.whisper_language or "en") == "en" else "unknown"
        return SarvamSTT(settings.sarvam_api_key.get_secret_value(), settings.sarvam_stt_model, lang)
    if kind == "groq":
        if settings.groq_api_key is None:
            raise STTError("GROQ_API_KEY is not set")
        return GroqSTT(settings.groq_api_key.get_secret_value(), settings.groq_stt_model, settings.whisper_language)
    raise STTError(f"unknown speech provider: {kind}")


def transcribe_bytes(data: bytes, provider: STTProvider) -> Transcript:
    """Decode then transcribe. The audio array goes out of scope here; nothing is written to disk."""
    return provider.transcribe(decode_to_16k(data))

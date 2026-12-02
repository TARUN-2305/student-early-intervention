"""Speech-to-text tests with synthetic audio and mocked HTTP (no model download, no network)."""

import io
import wave

import httpx
import numpy as np
import pytest

from src.speech.stt import SAMPLE_RATE, GroqSTT, SarvamSTT, STTError, decode_to_16k, to_wav_bytes

FAKE_KEY = "test-key-not-real-123"


def _tone(seconds: float, rate: int = SAMPLE_RATE) -> np.ndarray:
    t = np.arange(int(seconds * rate)) / rate
    return (0.3 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)


def _wav(audio: np.ndarray, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((audio * 32767).astype("<i2").tobytes())
    return buf.getvalue()


def test_decode_resamples_to_16k_mono():
    audio = decode_to_16k(_wav(_tone(2.0, 8000), 8000))
    assert audio.dtype == np.float32 and abs(audio.size / SAMPLE_RATE - 2.0) < 0.05


def test_decode_rejects_empty_and_garbage():
    with pytest.raises(STTError):
        decode_to_16k(b"")
    with pytest.raises(STTError):
        decode_to_16k(b"definitely not audio" * 50)


def test_sarvam_request_shape_and_parsing():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["key"] = request.headers.get("api-subscription-key")
        seen["body"] = request.content
        return httpx.Response(200, json={"transcript": "I work nights.", "language_code": "en-IN"})

    stt = SarvamSTT(FAKE_KEY, client=httpx.Client(transport=httpx.MockTransport(handler)))
    out = stt.transcribe(_tone(3.0))
    assert out.text == "I work nights." and out.provider == "sarvam" and out.language == "en-IN"
    assert seen["key"] == FAKE_KEY
    body = seen["body"]
    assert b'name="model"' in body and b"saaras:v4" in body and b"transcribe" in body and b"RIFF" in body


def test_sarvam_refuses_long_clips_and_hides_key_on_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": f"bad key {FAKE_KEY}"})

    stt = SarvamSTT(FAKE_KEY, client=httpx.Client(transport=httpx.MockTransport(handler)))
    with pytest.raises(STTError):
        stt.transcribe(_tone(31.0))
    with pytest.raises(STTError) as err:
        stt.transcribe(_tone(2.0))
    assert FAKE_KEY not in str(err.value) and "401" in str(err.value)


def test_groq_request_shape_and_parsing():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers.get("authorization")
        seen["body"] = request.content
        return httpx.Response(200, json={"text": " Deadlines pile up. "})

    out = GroqSTT(FAKE_KEY, client=httpx.Client(transport=httpx.MockTransport(handler))).transcribe(_tone(1.0))
    assert out.text == "Deadlines pile up." and seen["auth"] == f"Bearer {FAKE_KEY}"
    assert b"whisper-large-v3-turbo" in seen["body"]


def test_wav_round_trip_keeps_length():
    audio = _tone(1.5)
    with wave.open(io.BytesIO(to_wav_bytes(audio))) as w:
        assert w.getframerate() == SAMPLE_RATE and w.getnframes() == audio.size

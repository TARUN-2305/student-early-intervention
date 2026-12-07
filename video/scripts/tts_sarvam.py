"""Narrate video/narration.json with Sarvam text-to-speech (opt-in cloud provider).

Only the narration script is sent; no student data. The key is read through the project's Settings
(SecretStr) and never printed. Writes video/public/audio/<scene>.wav and video/src/audio-manifest.json
with each clip's duration, which sets the scene lengths in the video.

    .venv\\Scripts\\python.exe video/scripts/tts_sarvam.py [--only scene_id]
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import sys
import time
import wave
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.utils.settings import get_settings  # noqa: E402

VIDEO = ROOT / "video"
OUT = VIDEO / "public" / "audio"
URL = "https://api.sarvam.ai/text-to-speech"


def synth(key: str, text: str, model: str, speaker: str, voice: dict) -> bytes:
    payload = {"text": text, "language_code": voice["language_code"], "model": model, "speaker": speaker,
               "pace": voice.get("pace", 1.0), "speech_sample_rate": 44100, "output_audio_codec": "wav",
               "enable_preprocessing": True}
    for attempt in range(5):
        r = httpx.post(URL, json=payload, headers={"api-subscription-key": key}, timeout=120)
        if r.status_code == 429:
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code != 200:
            msg = r.json().get("error", {}).get("message", "") if r.headers.get("content-type", "").startswith("application/json") else ""
            raise RuntimeError(f"HTTP {r.status_code}: {msg[:200]}")
        return b"".join(base64.b64decode(a) for a in r.json()["audios"])
    raise RuntimeError("rate limited")


def duration(wav_bytes: bytes) -> float:
    with wave.open(io.BytesIO(wav_bytes)) as w:
        return w.getnframes() / w.getframerate()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    args = ap.parse_args()
    key = get_settings().sarvam_api_key
    if key is None:
        raise SystemExit("SARVAM_API_KEY is not set")
    key = key.get_secret_value()
    spec = json.loads((VIDEO / "narration.json").read_text(encoding="utf-8"))
    voice = spec["voice"]
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = VIDEO / "src" / "audio-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for sc in spec["scenes"]:
        if args.only and sc["id"] != args.only:
            continue
        try:
            audio = synth(key, sc["text"], voice["model"], voice["speaker"], voice)
            used = f"{voice['model']}/{voice['speaker']}"
        except RuntimeError as e:
            print(f"  {sc['id']}: {voice['model']} failed ({e}); trying {voice['fallback_model']}")
            audio = synth(key, sc["text"], voice["fallback_model"], voice["fallback_speaker"], voice)
            used = f"{voice['fallback_model']}/{voice['fallback_speaker']}"
        (OUT / f"{sc['id']}.wav").write_bytes(audio)
        manifest[sc["id"]] = {"seconds": round(duration(audio), 3), "voice": used}
        print(f"{sc['id']}: {manifest[sc['id']]['seconds']:.1f}s ({used})")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("total", round(sum(v["seconds"] for v in manifest.values()), 1), "s")


if __name__ == "__main__":
    main()

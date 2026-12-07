"""Single source of timing for the demo video and its captions.

Reads video/narration.json and video/src/audio-manifest.json (written by tts_sarvam.py) and writes
  video/src/timeline.json   scene start/length in frames and caption cues (used by the Remotion composition)
  captions/demo.srt          the same cues as SubRip captions

    .venv\\Scripts\\python.exe video/scripts/build_timeline.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

VIDEO = Path(__file__).resolve().parents[1]
FPS = 30
LEAD = {"title": 1.4}          # seconds of picture before the narration starts
TAIL = {"close": 4.0}          # seconds of picture after it ends
DEFAULT_LEAD, DEFAULT_TAIL = 0.6, 1.0
MAX_CUE = 92                   # characters per caption, two short lines at most


def cues_for(text: str) -> list[str]:
    out: list[str] = []
    for sent in re.split(r"(?<=[.?!])\s+", text.strip()):
        while len(sent) > MAX_CUE:
            cut = max(sent.rfind(m, 0, MAX_CUE) for m in (", ", ": ", "; ", " and ", " but "))
            if cut < 30:
                cut = sent.rfind(" ", 0, MAX_CUE)
            head, sent = sent[:cut + (1 if sent[cut] in ",:;" else 0)].strip(), sent[cut + 1:].strip()
            out.append(head)
        if sent:
            out.append(sent)
    return out


def srt_time(frames: int) -> str:
    ms = round(frames * 1000 / FPS)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    spec = json.loads((VIDEO / "narration.json").read_text(encoding="utf-8"))
    audio = json.loads((VIDEO / "src" / "audio-manifest.json").read_text(encoding="utf-8"))
    scenes, start, srt, n = [], 0, [], 0
    for sc in spec["scenes"]:
        secs = audio[sc["id"]]["seconds"]
        lead, tail = LEAD.get(sc["id"], DEFAULT_LEAD), TAIL.get(sc["id"], DEFAULT_TAIL)
        dur = round((lead + secs + tail) * FPS)
        a0, a1 = round(lead * FPS), round((lead + secs) * FPS)
        parts = cues_for(sc["text"])
        weights = [len(p) + 12 for p in parts]
        total, acc, cues = sum(weights), 0, []
        for p, w in zip(parts, weights):
            f0 = a0 + round((a1 - a0) * acc / total)
            acc += w
            f1 = a0 + round((a1 - a0) * acc / total)
            cues.append({"text": p, "from": f0, "to": f1})
            n += 1
            srt.append(f"{n}\n{srt_time(start + f0)} --> {srt_time(start + f1)}\n{p}\n")
        scenes.append({"id": sc["id"], "section": sc["section"], "from": start, "dur": dur, "audioFrom": a0,
                       "audioSeconds": secs, "cues": cues})
        start += dur
    timeline = {"fps": FPS, "total": start, "scenes": scenes}
    (VIDEO / "src" / "timeline.json").write_text(json.dumps(timeline, indent=1), encoding="utf-8")
    cap = VIDEO.parent / "captions"
    cap.mkdir(exist_ok=True)
    (cap / "demo.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"{len(scenes)} scenes, {start} frames = {start / FPS / 60:.2f} min, {n} caption cues")


if __name__ == "__main__":
    main()

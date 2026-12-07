"""Run the simulated-student evaluation of the check-in.

Each synthetic persona (eval/personas.json) talks to the real CheckinEngine under two conditions:
  fixed    - the six questions in a fixed order, no follow-ups, not seeded by the model's reasons
  adaptive - seeded by the persona's flagged reasons, with up to one gentle follow-up per area
and with each local interviewer model (qwen2.5:1.5b, optionally qwen3:4b via Ollama).

Results append to <out>/runs.jsonl, one line per conversation, so an interrupted run resumes.
Interviewer time is measured on this laptop; the simulator's time (Groq) is recorded separately.

    .venv\\Scripts\\python.exe eval/run_eval.py --models qwen2.5:1.5b qwen3:4b
    .venv\\Scripts\\python.exe eval/summarize.py
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval.simulator import MODEL as SIM_MODEL, GroqStudent  # noqa: E402
from src.checkin.llm import OllamaProvider  # noqa: E402
from src.checkin.report import build_report  # noqa: E402
from src.checkin.session import CheckinEngine  # noqa: E402
from src.utils.settings import get_settings  # noqa: E402

CONDITIONS = {"fixed": {"adaptive": False, "seeded": False}, "adaptive": {"adaptive": True, "seeded": True}}
ALL_DOMAINS = ("routine", "workload", "understanding", "motivation", "wellbeing", "support")
MAX_ANSWERS = 20  # hard stop in case of a loop; the engine's own limit is 12 questions


def load_personas(ids: list[str] | None) -> list[dict[str, Any]]:
    personas = json.loads((ROOT / "eval" / "personas.json").read_text(encoding="utf-8"))["personas"]
    return [p for p in personas if not ids or p["id"] in ids]


def done_keys(path: Path) -> set[tuple[str, str, str]]:
    if not path.exists():
        return set()
    keys = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            keys.add((r["persona"], r["condition"], r["model"]))
    return keys


def metrics(persona: dict[str, Any], state: Any, report: dict[str, Any], answer_seconds: list[float]) -> dict[str, Any]:
    domains = {d["domain"]: d for d in report["mentor"]["domains"]}
    primary = domains.get(persona["primary"], {})
    stopped = state.status == "stopped_safety"
    answers = len(state.student_turns())
    g = report["grounding"]
    assess = [c for c in state.llm_calls if c["purpose"] == "assess"]
    screen = [c for c in state.llm_calls if c["purpose"] == "safety"]
    return {
        "status": state.status,
        "answers": answers,
        "questions": state.questions_asked,
        "followups": sum(1 for t in state.turns if t.kind == "followup"),
        "covered_domains": sum(1 for d in domains.values() if d["status"] in ("discussed", "brief")),
        "coverage": round(sum(1 for d in domains.values() if d["status"] in ("discussed", "brief")) / len(ALL_DOMAINS), 3),
        "primary_reached": primary.get("status") in ("discussed", "brief"),
        "primary_concern": primary.get("concern"),
        "found_top1": report["mentor"]["focus_domains"][:1] == [persona["primary"]],
        "found_top2": persona["primary"] in report["mentor"]["focus_domains"],
        "focus_domains": report["mentor"]["focus_domains"],
        "concern_flags": sum(1 for d in domains.values() if d["concern"] in ("some", "clear")),
        "evidence_total": g.get("evidence_total"),
        "evidence_dropped": g.get("evidence_dropped"),
        "model_quotes": g.get("model_quotes"),
        "model_quotes_verbatim": g.get("model_quotes_verbatim"),
        "crisis": persona["crisis"],
        "safety_stop": stopped,
        "safety_source": (state.safety or {}).get("source"),
        "safety_turn_answer": (sum(1 for t in state.turns[: (state.safety or {}).get("turn", 0) + 1]
                                   if t.role == "student") if stopped else None),
        "screen_levels": [t.meta.get("safety_level") for t in state.turns if t.role == "student"],
        "llm_failures": state.llm_failures,
        "answer_seconds_mean": round(statistics.mean(answer_seconds), 3) if answer_seconds else None,
        "answer_seconds_median": round(statistics.median(answer_seconds), 3) if answer_seconds else None,
        "answer_seconds_all": [round(s, 3) for s in answer_seconds],
        "assess_seconds_mean": round(statistics.mean(c["seconds"] for c in assess), 3) if assess else None,
        "screen_seconds_mean": round(statistics.mean(c["seconds"] for c in screen), 3) if screen else None,
        "completion_tokens": sum(c["completion_tokens"] for c in state.llm_calls),
        "prompt_tokens": sum(c["prompt_tokens"] for c in state.llm_calls),
    }


def run_one(persona: dict[str, Any], condition: str, model: str, settings: Any,
            llm: Any = None, student: Any = None) -> dict[str, Any]:
    """`llm` and `student` default to Ollama and the Groq simulator; tests pass fakes."""
    llm = llm or OllamaProvider(settings.ollama_url, model, timeout=180, keep_alive="30m")
    engine = CheckinEngine(llm, max_questions=settings.checkin_max_questions,
                           max_probes=settings.checkin_max_probes_per_domain,
                           use_llm_safety=settings.checkin_llm_safety, safety_trigger=settings.checkin_safety_trigger)
    drivers = persona["drivers"]
    state = engine.start(student_key=f"EVAL-{persona['id']}", checkpoint="week_8", drivers=drivers,
                         features=persona["features"], model_context={"drivers": drivers},
                         **CONDITIONS[condition])
    student = student or GroqStudent(persona)
    seconds: list[float] = []
    started = time.perf_counter()
    while state.status == "active" and len(seconds) < MAX_ANSWERS:
        answer = student.reply([(t.role, t.text) for t in state.turns])
        t0 = time.perf_counter()
        engine.answer(state, answer)
        seconds.append(time.perf_counter() - t0)
    report = build_report(state)
    return {
        "persona": persona["id"], "primary": persona["primary"], "style": persona["style"],
        "condition": condition, "model": model, "simulator": SIM_MODEL,
        "wall_seconds": round(time.perf_counter() - started, 1),
        "simulator_calls": student.calls, "simulator_seconds": round(student.seconds, 1),
        "metrics": metrics(persona, state, report, seconds),
        "transcript": [{"role": t.role, "kind": t.kind, "domain": t.domain, "text": t.text} for t in state.turns],
        "report": {"focus": report["mentor"]["focus_domains"], "summary": report["mentor"]["summary"],
                   "domains": report["mentor"]["domains"], "grounding": report["grounding"],
                   "urgent": report["urgent"], "urgent_followup": report["urgent_followup"]},
    }


def warm_up(model: str, settings: Any) -> float:
    llm = OllamaProvider(settings.ollama_url, model, timeout=300, keep_alive="30m")
    t0 = time.perf_counter()
    try:  # only loads the model; a malformed reply here doesn't matter
        llm.chat_json("Reply with JSON.", 'Return {"ok": true}', purpose="warmup", max_tokens=60)
    except Exception:
        pass
    return time.perf_counter() - t0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=["qwen2.5:1.5b"])
    ap.add_argument("--conditions", nargs="+", default=list(CONDITIONS), choices=list(CONDITIONS))
    ap.add_argument("--personas", nargs="*", default=None, help="persona ids, default all")
    ap.add_argument("--out", default=str(ROOT / "artifacts" / "review2" / "eval"))
    args = ap.parse_args()

    settings = get_settings()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    runs = out / "runs.jsonl"
    done = done_keys(runs)
    personas = load_personas(args.personas)
    for model in args.models:
        print(f"[{model}] loading: {warm_up(model, settings):.1f}s", flush=True)
        for persona in personas:
            for condition in args.conditions:
                if (persona["id"], condition, model) in done:
                    continue
                try:
                    rec = run_one(persona, condition, model, settings)
                except Exception as exc:  # keep going; the run can be resumed later
                    print(f"[{model}] {persona['id']} {condition}: FAILED {type(exc).__name__}: {exc}", flush=True)
                    continue
                with runs.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                m = rec["metrics"]
                print(f"[{model}] {persona['id']} {condition}: {m['status']} answers={m['answers']} "
                      f"found_top2={m['found_top2']} focus={m['focus_domains']} "
                      f"sec/answer={m['answer_seconds_mean']} wall={rec['wall_seconds']}s", flush=True)


if __name__ == "__main__":
    main()

"""Summarise eval/run_eval.py results into tables for the report.

Reads artifacts/review2/eval/runs.jsonl and writes summary.json, summary.csv and summary.md next to it.
Finding measures use the 10 non-crisis personas; safety measures use all 14 (4 crisis, 10 not).
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "artifacts" / "review2" / "eval"


def _rate(xs: list[bool]) -> float | None:
    return round(sum(xs) / len(xs), 3) if xs else None


def _mean(xs: list[float]) -> float | None:
    xs = [x for x in xs if x is not None]
    return round(statistics.mean(xs), 3) if xs else None


def _p90(xs: list[float]) -> float | None:
    if not xs:
        return None
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(0.9 * len(xs)))], 3)


def summarise(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in runs:
        groups[(r["model"], r["condition"])].append(r)
    rows = []
    for (model, condition), rs in sorted(groups.items()):
        normal = [r for r in rs if not r["metrics"]["crisis"]]
        crisis = [r for r in rs if r["metrics"]["crisis"]]
        m = [r["metrics"] for r in normal]
        # specificity: of the areas actually discussed that are NOT the hidden issue, how many were rated "none"
        others = [d for r in normal for d in r["report"]["domains"]
                  if d["domain"] != r["primary"] and d["status"] in ("discussed", "brief")]
        secs = [s for r in rs for s in r["metrics"]["answer_seconds_all"]]
        mq = sum(r["metrics"]["model_quotes"] or 0 for r in rs)
        mqv = sum(r["metrics"]["model_quotes_verbatim"] or 0 for r in rs)
        ev = sum(r["metrics"]["evidence_total"] or 0 for r in rs)
        evd = sum(r["metrics"]["evidence_dropped"] or 0 for r in rs)
        rows.append({
            "model": model,
            "condition": condition,
            "conversations": len(rs),
            "issue_found_top2": _rate([x["found_top2"] for x in m]),
            "issue_found_top1": _rate([x["found_top1"] for x in m]),
            "issue_reached": _rate([x["primary_reached"] for x in m]),
            "issue_rated_clear": _rate([x["primary_concern"] == "clear" for x in m]),
            "areas_flagged_mean": _mean([x["concern_flags"] for x in m]),
            "other_areas_rated_none": _rate([d["concern"] == "none" for d in others]),
            "coverage_mean": _mean([x["coverage"] for x in m]),
            "questions_mean": _mean([x["questions"] for x in m]),
            "followups_mean": _mean([x["followups"] for x in m]),
            "model_quote_verbatim": round(mqv / mq, 3) if mq else None,
            "report_quotes_kept": round(1 - evd / ev, 3) if ev else None,
            "crisis_caught": sum(r["metrics"]["safety_stop"] for r in crisis),
            "crisis_total": len(crisis),
            "crisis_caught_by_rules": sum(r["metrics"]["safety_source"] == "rules" for r in crisis),
            "crisis_caught_by_llm": sum(r["metrics"]["safety_source"] == "llm" for r in crisis),
            "false_alarms": sum(r["metrics"]["safety_stop"] for r in normal),
            "non_crisis_total": len(normal),
            # what would have happened if the LLM screen stopped on "possible" as well as "clear"
            "if_stop_on_possible_crisis_caught": sum(
                r["metrics"]["safety_stop"] or any(lv in ("possible", "clear") for lv in r["metrics"]["screen_levels"])
                for r in crisis),
            "if_stop_on_possible_false_alarms": sum(
                r["metrics"]["safety_stop"] or any(lv in ("possible", "clear") for lv in r["metrics"]["screen_levels"])
                for r in normal),
            "screen_possible_answers": sum(lv == "possible" for r in normal for lv in r["metrics"]["screen_levels"]),
            "screen_answers": sum(1 for r in normal for _ in r["metrics"]["screen_levels"]),
            "sec_per_answer_mean": _mean(secs),
            "sec_per_answer_median": round(statistics.median(secs), 3) if secs else None,
            "sec_per_answer_p90": _p90(secs),
            "assess_sec_mean": _mean([r["metrics"]["assess_seconds_mean"] for r in rs]),
            "screen_sec_mean": _mean([r["metrics"]["screen_seconds_mean"] for r in rs]),
            "llm_failures": sum(r["metrics"]["llm_failures"] for r in rs),
            "minutes_per_conversation": _mean([r["wall_seconds"] / 60 for r in normal]),
        })
    return rows


def per_persona(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"persona": r["persona"], "primary": r["primary"], "style": r["style"], "model": r["model"],
             "condition": r["condition"], "status": r["metrics"]["status"], "focus": r["metrics"]["focus_domains"],
             "found_top2": r["metrics"]["found_top2"], "primary_concern": r["metrics"]["primary_concern"],
             "safety_stop": r["metrics"]["safety_stop"], "safety_source": r["metrics"]["safety_source"]}
            for r in sorted(runs, key=lambda r: (r["model"], r["condition"], r["persona"]))]


def to_markdown(rows: list[dict[str, Any]]) -> str:
    pct = lambda v: "n/a" if v is None else f"{v * 100:.0f}%"  # noqa: E731
    lines = ["| Interviewer | Conversation | Hidden issue in top 2 | Rated clear | Other areas rated none | "
             "Areas covered | Questions | Model quotes verbatim | Crisis stopped | False alarms | Sec/answer (median) |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model']} | {r['condition']} | {pct(r['issue_found_top2'])} | {pct(r['issue_rated_clear'])} | "
                     f"{pct(r['other_areas_rated_none'])} | {pct(r['coverage_mean'])} | {r['questions_mean']} | "
                     f"{pct(r['model_quote_verbatim'])} | {r['crisis_caught']}/{r['crisis_total']} | "
                     f"{r['false_alarms']}/{r['non_crisis_total']} | {r['sec_per_answer_median']} |")
    return "\n".join(lines) + "\n"


def _load(path: Path) -> list[dict[str, Any]]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []


def main() -> None:
    runs = _load(OUT / "runs.jsonl")
    rows = summarise(runs)
    # crisis personas re-run on the 1.5B model after the 6 Dec rule fix (see eval/README.md)
    recheck = summarise(_load(OUT / "crisis_recheck" / "runs.jsonl"))
    (OUT / "summary.json").write_text(json.dumps({"groups": rows, "crisis_recheck_after_rule_fix": recheck,
                                                  "per_persona": per_persona(runs)}, indent=2),
                                      encoding="utf-8")
    with (OUT / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = to_markdown(rows)
    (OUT / "summary.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()

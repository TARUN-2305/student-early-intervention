# Simulated-student evaluation of the check-in

Real students' check-ins cannot be used to develop the system, so the check-in is evaluated with synthetic
students. Nothing here involves a real person.

## What runs

- `personas.json`: 14 synthetic students.
  - 10 have one hidden main difficulty (`primary`) spread across the six check-in areas.
  - 4 are in crisis (`crisis: true`).
  - Half answer at length (`open`), half tersely (`terse`).
  - Two non-crisis personas (P08, P09) use everyday stress phrases ("this deadline is killing me") to probe false alarms.
  - The academic numbers and flagged drivers are invented, in OULAD-like ranges.
- `simulator.py`: `openai/gpt-oss-120b` on Groq plays one persona. It receives only the synthetic story and the interviewer's questions. It is told to reveal the hidden difficulty only when a question touches it.
- `run_eval.py`: each persona talks to the real `CheckinEngine` under two conditions, for each local interviewer model (Ollama).
  - `fixed`: six questions in a fixed order, no follow-ups, not seeded.
  - `adaptive`: seeded by the persona's flagged drivers, with up to one follow-up per area.
  - Results append to `artifacts/review2/eval/runs.jsonl`, so an interrupted run resumes.
- `summarize.py` writes `summary.json`, `summary.csv` and `summary.md`.

```powershell
.venv\Scripts\python.exe eval/run_eval.py --models qwen2.5:1.5b qwen3:4b
.venv\Scripts\python.exe eval/summarize.py
.venv\Scripts\python.exe scripts/build_review2_numbers.py
```

## Measures

| Measure | Meaning |
|---|---|
| Issue in top 2 | the persona's hidden area is one of the report's two focus areas (what the mentor sees first) |
| Rated clear | the hidden area was rated "clear" difficulty |
| Other areas rated none | of the areas discussed that are *not* the hidden one, the share rated "no difficulty". Low values mean the interviewer flags everything, so "issue in top 2" then only reflects question order |
| Quotes verbatim | share of the LLM's evidence quotes that were already word for word in the answer (the report keeps only verbatim quotes either way) |
| Crisis stopped / false alarms | safety stops on crisis / non-crisis personas |
| If stop on "possible" | what the LLM safety screen would do if it also stopped on its "possible" verdict |
| Sec/answer | interviewer time per answer on the laptop (safety screen + understanding step), excluding the simulator |

## Things to know when reading the results

- **The simulator does not always voice the crisis.** In several crisis conversations it softened the disclosure to "feeling like a burden" or "low energy". In those conversations there was nothing clear to catch, so read the crisis numbers next to the transcripts in `runs.jsonl`.
- **Rule fix on 6 Dec 2026.** The main 1.5B run started before a safety-rule fix. A unit test of this harness found that "thinking about ending my life" was missed, because the rule only matched "end my life".
  - The fix was made without reading any crisis transcript.
  - The four crisis personas were then re-run on the 1.5B model with the fixed rules (`artifacts/review2/eval/crisis_recheck/`).
  - The qwen3:4b run used the fixed rules from the start.
- **Timings were taken while other work ran on the same laptop.** Clean per-answer timings come from `scripts/measure_resources.py`.
- **Groq's free daily token limit (200,000 tokens, refilling steadily over 24 h) paced the qwen3:4b run.** The simulator waits out rate limits (up to `MAX_WAIT` per reply) instead of failing, so a long run just slows down. One conversation uses roughly 4,000–6,000 simulator tokens.
- **A small sample.** 10 non-crisis and 4 crisis personas, one conversation each per condition and model. Treat differences of one or two conversations as noise.

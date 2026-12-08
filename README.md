# Early-warning and check-in for student support

Summer internship project (RVCE–Boston Centre of Excellence), Review 2, December 2026.

**Flag early → explain why → talk to understand → plan with a human.**

1. A calibrated model trained on the public Open University Learning Analytics Dataset (OULAD) estimates each
   student's chance of failing or withdrawing at day 28, 56 and 84 of a course.
2. SHAP reasons and a what-if tool explain each estimate in plain words.
3. A short, private check-in, by text or voice, runs on a small local language model (Ollama). It is seeded by
   the student's flagged reasons, screened for crisis language on every answer, and never feeds the risk score.
4. The student reads their own summary first and chooses whether to share it; the mentor's report quotes the
   student verbatim, and a person decides the next step.

The binding project rules are in `AGENTS.md` and `.agents/rules/`.

## Run the app

Requirements: Python 3.13 with `.venv` (see `requirements.txt`), Node 22+, and Ollama with `qwen2.5:1.5b`.

```powershell
npm --prefix frontend install
npm --prefix frontend run build
.venv\Scripts\python.exe -m uvicorn src.api.app:create_app --factory --port 8000
```

Then open http://localhost:8000. Check-ins are stored in `data/checkins.db` (demo data only).

## Tests

```powershell
.venv\Scripts\python.exe -m pytest -k "not end_to_end"
```

## Evidence

| What | Command | Output |
|---|---|---|
| Simulated-student evaluation | `eval/run_eval.py`, then `eval/summarize.py` (see `eval/README.md`) | `artifacts/review2/eval/` |
| Time, memory, energy | `scripts/measure_resources.py` | `artifacts/review2/resources/` |
| Every number in the report | `scripts/build_review2_numbers.py` | `artifacts/review2/numbers.json` |
| Charts | `scripts/build_review2_figures.py` | `artifacts/review2/figures/` |

## Report, slides and demo video

**Demo video:** [youtu.be/DH58ttS9GfQ](https://youtu.be/DH58ttS9GfQ), a narrated walkthrough of the whole system (8 min 26 s, English captions).

The text of the report lives in `report/content.py` (figures, tables and `[@key]` citations are numbered
automatically). One content source builds three outputs:

```powershell
.venv\Scripts\python.exe scripts/make_demo_qr.py   # QR for the demo video link (pip install segno)
.venv\Scripts\python.exe report/build_report.py    # Word copy from the college template (for the guide's markup)
.venv\Scripts\python.exe report/build_latex.py     # printed PDF, LaTeX via Tectonic (.tools/tectonic)
.venv\Scripts\python.exe report/build_slides.py    # slides from the college template (.pptx, .ppt, .pdf)
```

Diagrams (architecture, data flow, state machine, sequence, literature map, timeline, pipeline) are React
components in `video/src/diagrams/`. The same code renders them as vector PDFs and PNGs for the report and slides,
and animates them in the demo video (Remotion):

```powershell
cd video; npm install
node scripts/render-stills.mjs                     # diagrams -> artifacts/review2/figures/diagrams/
node scripts/capture-app.mjs                       # screenshots of the running app (API on :8000 and Ollama needed)
..\.venv\Scripts\python.exe scripts/tts_sarvam.py  # narration (Sarvam, opt-in; only the script text is sent)
..\.venv\Scripts\python.exe scripts/build_timeline.py   # scene timing + captions/demo.srt
npx remotion render src/index.ts Demo out/Tarun_R_1RV23CS271_Demo.mp4
```

## Data and licences

OULAD is published by the Open University under CC BY 4.0 (Kuzilek et al., 2017). Fonts in the video are Anek
Latin and IBM Plex Mono (SIL Open Font License). The Impeccable design skill in `.claude/skills/` is Apache-2.0.

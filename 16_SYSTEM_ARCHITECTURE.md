# 16 — System Architecture

Four architectures, increasing in ambition. Each is a coherent, demoable system on its own — B is the recommended target, with C and D as staged extensions if time allows, not a strict requirement.

## Common pipeline shape (all architectures)

```
Data layer → Preprocessing → Feature engineering → ML model(s) →
Calibrated risk prediction → XAI layer → Recommendation layer → Dashboard (web app)
```

## Architecture A — Simple baseline (fallback / Week-1 scaffold)

- **Data layer:** One Tier-A public dataset (start with the UCI dropout dataset — cleanest, no missing values).
- **Preprocessing:** Standard cleaning, encoding, scaling.
- **Feature engineering:** Use fields as-is, minimal derived features.
- **ML model:** Logistic Regression + Random Forest.
- **Risk prediction:** Single end-of-available-data prediction (not yet checkpoint-based).
- **XAI:** Global SHAP summary only.
- **Recommendation:** Static rule table (explicitly built as the "naive baseline to beat," per `15`, not the final deliverable).
- **Dashboard:** A single static page or notebook-rendered table.
- **Stack:** Python, pandas, scikit-learn, matplotlib. Runs entirely offline, no deployment needed.
- **Purpose:** Gets the whole team working end-to-end in Week 1–2 (`19`), and is the honest fallback if later stages run out of time — this alone satisfies the mentor's literal deliverable list, even if it doesn't yet satisfy the "beyond a basic model" bar.

## Architecture B — Strong internship-level system (**recommended target**)

- **Data layer:** UCI dropout dataset + OULAD (for the temporal formulation), with the schema from `03`.
- **Preprocessing:** Checkpoint-aware feature construction respecting the leakage rules in `12`.
- **Feature engineering:** Enrollment-time + checkpoint-time academic + behavioral features; rolling/trend features on OULAD.
- **ML model:** Full model ladder from `06` — Logistic Regression/Decision Tree baseline, Random Forest/XGBoost/LightGBM strong classical tier, with imbalance handling and hyperparameter tuning per `14`.
- **Risk prediction:** Checkpoint-based, 3-tier (Low/Moderate/High), calibrated (`07`, `12` candidate #2).
- **XAI:** Global + local SHAP (TreeSHAP), plus counterfactual explanations restricted to actionable features (`08`).
- **Recommendation:** Content-based retrieval from a curated resource KB, tag-matched to SHAP-identified weak areas, with a rule-based fallback (`09`).
- **Dashboard:** A real web app with faculty and student views (`17`).
- **Stack:** Python, pandas, NumPy, scikit-learn, XGBoost/LightGBM, SHAP; a lightweight web framework (see stack discussion below) for the app; SQLite for the demo (no need for a heavier database at this scale).
- **Purpose:** This is the system that satisfies every item in the mentor's deliverables list *and* demonstrates the core novelty bundle from `11` (temporal formulation, calibration, counterfactuals, grounded recommendation, subgroup fairness reporting).

## Architecture C — Research-oriented extension

- **Adds to B:** the cross-dataset domain-shift experiment (`11` candidate #8), uncertainty estimation/conformal prediction (`11` candidate #9), and — if a team member has bandwidth — the survival-analysis framing of dropout (`11` candidate #11).
- **Dashboard:** Adds a research/experiments view showing the ablation results (`15`) and calibration curves, aimed at the mentor/evaluator audience rather than end-users.
- **Purpose:** This is where the "potentially publishable if executed well" bar from the brief becomes realistic — a short paper or workshop submission summarizing the leakage-safe temporal formulation + calibration + fairness bundle, evaluated across two public datasets, is a genuinely defensible scope for a regional AI-in-education venue or a CoE technical report, without needing Architecture D's GenAI layer.

## Architecture D — Optional GenAI-enhanced extension

- **Adds to B (or C):** the grounded LLM narration layer for explanations and recommendations (`10`), wired through RAG over the curated resource KB (`18`).
- **Stack addition:** an LLM API (self-hosted or hosted, per the privacy discussion in `10`/`13`) + a lightweight retrieval mechanism (a small vector index or even simple keyword/tag matching over a KB this size — a full vector database is likely overkill for a curated KB of the size scoped in `18`).
- **Purpose:** Directly demonstrates GenAI competency for the Boston CoE audience (`24`), while remaining strictly optional and non-load-bearing — Architecture B works completely without it.

## Technology stack (justified, not maximal)

| Layer | Recommended | Why not something heavier |
|---|---|---|
| Language | Python | Team is already ML-focused; consistent across every layer |
| Data/ML | pandas, NumPy, scikit-learn, XGBoost, LightGBM, SHAP | Exactly what `06`/`08` justify — no unused libraries |
| Web backend | FastAPI (if a REST API is needed) or a simpler server-rendered approach if the team is more comfortable with something like Flask/Django | The brief only requires "a real web application," not a specific framework — pick whatever the team already knows well enough to build *and* debug under deadline pressure; FastAPI is a reasonable default given it pairs naturally with a Python ML backend and has minimal boilerplate |
| Frontend | Plotly/Dash or a simple HTML+JS dashboard consuming the backend API — whichever the team has faster ramp-up on | Avoid committing to a heavy separate frontend framework unless someone on the team already knows one well; the dashboard's job is clarity, not visual sophistication (see `17`) |
| Database | SQLite for the prototype/demo | A single-file database is more than sufficient at this data scale and avoids deployment complexity that adds no research value |
| LLM/RAG (Architecture D only) | Any accessible LLM API + simple tag/keyword retrieval over the curated KB | A full vector database and embedding pipeline is unnecessary complexity for a KB scoped to one or two pilot courses (`18`) — don't introduce infrastructure the data doesn't justify |

**Explicitly not recommended, and why:** a microservices architecture, Kubernetes, a production-grade message queue, or a large general-purpose vector database. None of these are justified by the data volume or team size here, and each is exactly the kind of "unnecessary overengineering" the brief warns against in its own implementation-feasibility section (`19`).

---
*Next: `17_WEB_PRODUCT_DESIGN.md` for what the dashboard in Architecture B should actually contain.*

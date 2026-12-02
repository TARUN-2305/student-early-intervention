# Implementation Order & Critical Path

This document outlines the strict execution order, dependencies, critical path, and milestone gates for developing the academic early-warning assistant.

---

## 1. Critical Path Analysis

The critical path determines the sequence of dependent tasks that dictate the minimum timeline to a functional prototype:

```
[Phase 1: Project Scaffolding]
             │
             ▼
[Phase 2: Dataset Acquisition & Checkpoint Feature Pipeline]
             │
             ▼
[Phase 3: Baseline Pipeline & Leakage Proof]
             │
             ▼
[Phase 4: Calibrated Model Ladder (XGBoost / LightGBM)]
             │
             ▼
[Phase 5: Explainability Engine (SHAP + Counterfactuals)]
             │
             ▼
[Phase 6: Recommendation Engine & Curated KB]
             │
             ▼
[Phase 7: Full Web Application (Dual Dashboards)]
```

### Parallel Development Tracks:
Once Phase 4 is reached, the following workstreams can execute concurrently:
- **Track 1:** XAI & Counterfactual Engine (Phase 5) $\longrightarrow$ Recommendation Engine (Phase 6).
- **Track 2:** Curated Resource Knowledge Base data curation (`data/curated_kb.json`) can begin immediately in Phase 2.
- **Track 3:** FastAPI mock scaffolding and dashboard UI layout can start in Phase 3 using mock JSON payloads.
- **Track 4:** GenAI Narration Layer (Phase 8) is an optional extension that does NOT block Phase 7 web delivery.

---

## 2. Recommended Implementation Sequence

| Step | Component / Task | File / Directory | Prerequisites | Blocking For |
|---|---|---|---|---|
| **1** | Environment Manifest & Core Utils | `requirements.txt`, `src/utils/` | None | All tasks |
| **2** | Dataset Acquisition Pipeline | `src/data/download_datasets.py` | Step 1 | Feature engineering |
| **3** | Temporal Feature Pipeline | `src/data/temporal_pipeline.py` | Step 2 | Model training |
| **4** | Baseline & Leakage Demonstration | `src/models/baseline.py`, `tests/leakage/` | Step 3 | Advanced models |
| **5** | **Early Web App Scaffolding (Mock API & UI)** | `src/app/main.py`, `src/app/templates/` | Step 1 | Integration validation |
| **6** | Calibrated Model Training Ladder | `src/models/train.py`, `src/models/calibration.py` | Step 4 | XAI & Fairness |
| **7** | **Standing Subgroup Fairness Audit Suite** | `src/models/fairness.py`, `tests/fairness/` | Step 6 | Model promotion |
| **8** | Cost-Sensitive Threshold Optimization (Sweepable) | `src/models/thresholds.py` | Step 6 | Risk tier assignments |
| **9** | TreeSHAP Explainability Core | `src/explainability/shap_engine.py` | Step 6 | Recommendations & UI |
| **10** | Actionable Counterfactual Search | `src/explainability/counterfactual.py` | Step 8, 9 | Student dashboard |
| **11** | Curated Resource Knowledge Base | `data/curated_kb.json` | None (can start early) | Recommender engine |
| **12** | Content-Based Recommendation Engine | `src/recommendations/recommender.py` | Step 9, 11 | Web app wiring |
| **13** | **Live Web Application Integration** | `src/app/api/`, `src/app/templates/` | Step 8, 10, 12 | End-to-end demo |
| **14** | RAG Explanation Narration (Optional) | `src/recommendations/narration.py` | Step 12 | Enhanced UI |
| **15** | Staged Experiments & Ablation Run | `src/experiments/`, `docs/EXPERIMENTS.md` | Step 6, 10, 12 | Final technical report |

---

## 3. High-Risk Items vs. Quick Wins

### Quick Wins (Low Effort, High Credibility):
- **Isotonic Calibration:** Adding `CalibratedClassifierCV` takes minimal code and directly solves probability distortion.
- **UCI Leakage Comparison:** Running the Cortez & Silva model with vs. without G1/G2 empirically proves the leakage thesis in minutes.
- **Cost-Weighted Threshold Sweep:** Visualizing the PR curve at a $3:1$ cost ratio elevates simple thresholding into rigorous systems engineering.

### High Technical Uncertainty (Prototype Early):
- **OULAD Multi-Table Temporal ETL:** Handling 10M+ daily clickstream records can cause memory errors if not aggregated into weekly parquet blocks.
- **Constrained Counterfactual Convergence:** Ensuring that local search finds valid, actionable perturbations without infinite loops or invalid feature combinations requires tight bounding tests.

---

## 4. Measurable Milestone Gates

- **Milestone M0 — System Understood & Rules Active:** Architectural blueprint and Antigravity rules established.
- **Milestone M1 — Leakage-Safe Data Ingestion:** Automated scripts download UCI datasets and assert $t \le T$ temporal bounds (OULAD pending).
- **Milestone M2 — Calibrated ML Core Evaluated:** Models trained on UCI Dropout, evaluated with PR-AUC and Brier scores in Colab (LightGBM champion); threshold grid-swept (0.268); standing subgroup fairness audited (Gender & Displaced pass, Scholarship violates with 0.332 gap).
- **Milestone M3 — Actionable XAI & Recommendation Engine:** System generates per-student TreeSHAP attributions, counterfactual targets, and verified resource links.
- **Milestone M4 — Web Application Operational:** Faculty and student dashboards run locally via FastAPI and render real prediction/explanation payloads using calibrated Random Forest runtime fallback (production LightGBM artifact deserialization pending).
- **Milestone M5 — Production-Ready & Audited:** OULAD longitudinal ETL, fairness violation remediation, comprehensive test suites, ablations, and final demo.

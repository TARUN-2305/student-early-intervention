# Claude Product & Architecture Review Handoff Package

**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Preparation Date:** October 15, 2026  
**Audience:** Independent AI Architect / Product Strategist (Claude)  
**Package Directory:** `artifacts/claude_handoff/`  
**Archive:** `artifacts/claude_handoff/CLAUDE_HANDOFF_BUNDLE.zip`  

---

## 1. Executive Purpose of This Package

This handoff package provides an honest, technically unvarnished, and quantitatively verifiable account of the current state of this project.

The user is preparing for an independent product and architectural review with Claude to decide whether to preserve, fundamentally restructure, or completely break away from the current system in order to build a **genuinely useful, student-centric AI product**.

**Core Mandate:** Do not defend the architecture. Do not rationalize past effort. Give the unvarnished technical reality of what exists today, what works, what fails, and what is missing.

---

## 2. Directory Index & Document Guide

This package contains five focused, internally consistent monographs:

| Document | Filename | Primary Scope & Contents |
|:---:|---|---|
| **01** | [`01_PROJECT_HISTORY_AND_OVERVIEW.md`](file:///c:/Users/tarun/Downloads/files/artifacts/claude_handoff/01_PROJECT_HISTORY_AND_OVERVIEW.md) | Chronological evolution from project inception through the UCI Student Performance leakage discovery, initial model ladder, scaffolding, OULAD pivot, and 144-experiment synthesis. |
| **02** | [`02_CURRENT_APPLICATION_AND_ARCHITECTURE.md`](file:///c:/Users/tarun/Downloads/files/artifacts/claude_handoff/02_CURRENT_APPLICATION_AND_ARCHITECTURE.md) | Concrete technical map of the actual running application: FastAPI endpoints, Jinja2 frontend, runtime model fitting at boot, TreeSHAP explainer, counterfactual search, curated KB, and the feature behavior map. |
| **03** | [`03_OULAD_RESEARCH_AND_EVIDENCE.md`](file:///c:/Users/tarun/Downloads/files/artifacts/claude_handoff/03_OULAD_RESEARCH_AND_EVIDENCE.md) | Quantitative summary of the OULAD research across Phase A, Phase B, and Phase C (144 audited experiments), master PR-AUC tables, survivor bias refutation, role-based champions, and epistemic boundaries. |
| **04** | [`04_DATA_ACCESS_AND_PRODUCT_FEASIBILITY.md`](file:///c:/Users/tarun/Downloads/files/artifacts/claude_handoff/04_DATA_ACCESS_AND_PRODUCT_FEASIBILITY.md) | Critical assessment of real-world academic data dependencies (IA marks, attendance, LMS clickstreams), practical friction, why OULAD assumptions do not hold in real colleges, and product review constraints. |
| **05** | [`05_CURRENT_STATE_AND_OPEN_PROBLEMS.md`](file:///c:/Users/tarun/Downloads/files/artifacts/claude_handoff/05_CURRENT_STATE_AND_OPEN_PROBLEMS.md) | Critical gap analysis, component maturity table, technical debt register (serving decoupling, tuition flaw, KB size), why dropout prediction fails as a student product, and the strategic decision space. |

---

## 3. Evidence & Repository Baseline Inspected

- **Repository Root:** `c:\Users\tarun\Downloads\files`
- **Git Version Control Status:** Not a Git repository (`fatal: not a git repository`). The filesystem is an unversioned working snapshot. All timestamps and chronologies were reconstructed from filesystem metadata, ADR logs, and experiment result timestamps.
- **Python Runtime Environment:** Windows Python 3.13.13 virtual environment (`.venv`).
- **Test Suite Status:** 26 automated unit/regression tests passing in 42.4s (`tests/data/`, `tests/leakage/`, `tests/models/`).
- **Primary Source Code Files Inspected:**
  - `src/app/main.py` (FastAPI router & mock fallback)
  - `src/app/service.py` (Runtime inference service & startup model fitting)
  - `src/app/schemas.py` (Pydantic schemas)
  - `src/app/templates/faculty_dashboard.html` & `student_dashboard.html` (Jinja2 templates)
  - `src/explainability/shap_engine.py` & `counterfactual.py` (TreeSHAP & counterfactuals)
  - `src/recommendations/recommender.py` & `data/curated_kb.json` (Curated KB recommender)
  - `src/data/oulad_pipeline.py` (Big-data streaming chunked ETL)
  - `src/models/oulad_experiments.py` & `oulad_manifests.py` (Experiment matrix runner)
- **Primary Research Artifacts Inspected:**
  - `artifacts/experiments/oulad_three_phase_master.csv` (144-experiment master dataset)
  - `artifacts/experiments/FINAL_OULAD_RESEARCH_SYNTHESIS.md` (Authoritative empirical synthesis)
  - `docs/DECISIONS.md` (ADRs 01 through 11)
  - `docs/CURRENT_STATE.md` & `docs/EXPERIMENT_PROTOCOL.md` (System specifications)

---

## 4. Key Discrepancies & Contradictions Identified

1. **Research Champion vs Serving Model:** Previous project documentation frequently claimed LightGBM as the champion model. In the actual application (`src/app/service.py`), LightGBM is not loaded. The app fits a temporary Random Forest on 1,500 Portuguese records at startup.
2. **OULAD Research vs Application Data:** While 144 experiments were conducted on OULAD (UK Open University), the application serves **zero OULAD features**. It serves 20 synthetic rows derived from the Portuguese UCI Dropout dataset.
3. **Curated Knowledge Base Size:** Previous reports claimed 30 curated educational assets. Inspection of `data/curated_kb.json` confirms **exactly 6 entries**.
4. **Counterfactual Mutability:** `Tuition fees up to date` is whitelisted as an actionable feature in prototype code (`counterfactual.py`), creating the risk of insensitively advising economically distressed students to pay fees to lower academic risk.

---

## 5. Review Constraints Provided by the User

For Claude's independent product review, the user has established the following non-negotiable boundaries:
1. **Primary Stakeholder:** The student must be the sole primary user.
2. **Specific Acute Pain Point:** Must solve a real, frequent student challenge, not generate passive risk percentages.
3. **No Inaccessible Institutional Data:** Must not depend on campus ERPs, LMS administrative backends, or official API integrations.
4. **No Manual Self-Reporting:** Must not require students to manually log attendance, grades, or study hours.
5. **No New Data Collection:** No surveys, interviews, or spreadsheet maintenance exercises.
6. **Modern AI Engineering:** Must explore high-value modern AI capabilities rather than basic tabular models.
7. **Zero Sunk-Cost Attachment:** Open to breaking away completely from the current architecture.

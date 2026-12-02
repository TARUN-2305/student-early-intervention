# Coding Conventions & Engineering Standards

This rule defines engineering standards, typing rules, naming schemas, and error-handling conventions for the project.

---

## 1. Code Style & Typing

- **Python Version:** Target Python 3.10+.
- **Type Annotations:** All functions and class methods must include comprehensive PEP 484 type hints (e.g., `pd.DataFrame`, `np.ndarray`, `Dict[str, Any]`, `Optional[float]`).
- **Data Validation:** Use Pydantic v2 schemas for all external inputs, API request/response payloads, and configuration files.
- **Docstrings:** Use Google-style docstrings for all modules, classes, and public functions, including `Args:`, `Returns:`, and `Raises:` sections.

---

## 2. Naming Conventions

- **Directories & Files:** Lower snake_case (e.g., `temporal_pipeline.py`, `counterfactual_search.py`).
- **Classes:** PascalCase (e.g., `CalibratedEarlyWarningModel`, `ResourceKnowledgeBase`).
- **Functions & Methods:** snake_case (e.g., `compute_tree_shap`, `evaluate_calibration_curve`).
- **Constants:** UPPER_SNAKE_CASE (e.g., `DEFAULT_HIGH_RISK_THRESHOLD`, `ACTIONABLE_FEATURE_SET`).
- **Feature Columns:** Standard snake_case, prefixed by category where possible:
  - `academic_ia1_score`
  - `behavioral_vle_clicks_w1_4`
  - `enrollment_prior_gpa`

---

## 3. Pipeline & Data Conventions

- **Immutability of Source Data:** Raw data under `data/raw/` is strictly read-only. Never mutate or overwrite raw source files.
- **Explicit Random Seeds:** Every randomized process (e.g., train/test splits, model initialization, cross-validation folds) MUST set an explicit `random_state=42` (or configurable seed).
- **Graceful Failures:** Use custom domain exceptions derived from a base `EarlyWarningException`:
  - `DataLeakageError` (raised if future timestamps are detected in checkpoint features)
  - `CalibrationError` (raised if probabilities fall outside valid unit interval or fail Brier criteria)
  - `ResourceNotFoundError` (raised if recommendation lookup fails)
- **Logging over Printing:** Use standard Python `logging` with structured formatting. Never leave raw `print()` statements in production service code.

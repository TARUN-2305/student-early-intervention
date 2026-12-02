# Testing & Verification Requirements

This rule defines testing protocols, data leakage assertion suites, and fairness evaluation standards.

---

## 1. Test Architecture

The test suite in `tests/` must cover four mandatory categories:

1. **Unit Tests (`tests/unit/`):**
   - Individual feature transformations, model wrappers, calibration scaling, counterfactual search logic, and RAG retrieval matching.
2. **Leakage & Temporal Integrity Tests (`tests/leakage/`):**
   - Mandatory automated assertions verifying that feature values for checkpoint $T$ do not change when subsequent records ($t > T$) are dropped or injected.
   - Assert that no student ID present in test folds exists in training folds (`GroupKFold` integrity).
3. **Integration Tests (`tests/integration/`):**
   - End-to-end execution: Raw checkpoint record $\to$ feature vector $\to$ calibrated prediction $\to$ SHAP explanation $\to$ counterfactual recommendation $\to$ API response.
4. **Fairness & Calibration Audits (`tests/fairness/`):**
   - Subgroup metrics (Recall, FPR, Brier score) calculated across available protected attributes (gender, age group, disability flag).
   - Assert that model disparity does not exceed acceptable variance bounds without triggering an explicit audit warning.

---

## 2. Mandatory Verification Rules

- **Strict Temporal Leakage Assertion:**
  ```python
  def test_no_future_leakage_at_checkpoint_t():
      df_early = extract_features(data_up_to_week_4, checkpoint=4)
      df_with_future = extract_features(data_up_to_week_16, checkpoint=4)
      pd.testing.assert_frame_equal(df_early, df_with_future)
  ```
- **Actionable Counterfactual Invariant Check:**
  ```python
  def test_counterfactual_preserves_immutable_attributes():
      for student in test_sample:
          cf = generate_counterfactual(student)
          for attr in IMMUTABLE_ATTRIBUTES:
              assert cf[attr] == student[attr], f"Violation: {attr} altered in counterfactual"
  ```
- **Calibration Verification:**
  - Brier score of calibrated model must be strictly lower than or equal to uncalibrated baseline on the validation fold.

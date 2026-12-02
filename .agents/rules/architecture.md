# System Architecture & Component Contracts

This rule defines the architectural boundaries and component contracts across the end-to-end early-warning pipeline.

---

## 1. End-to-End Pipeline Data Flow

The system executes as a strictly decoupled sequence:

```
Raw Checkpoint Data
      │
      ▼
[1. Temporal Feature Pipeline]  ─── Enforces t <= T cutoff
      │
      ▼
[2. Model Inference & Calibration] ─── Scored by calibrated LightGBM/XGBoost/RF
      │
      ▼
[3. XAI Generation] ─── Computes TreeSHAP feature contributions & actionable counterfactuals
      │
      ▼
[4. Recommendation Engine] ─── Matches weak areas to curated resource KB
      │
      ▼
[5. Narration Layer (Optional)] ─── Formats explanations into supportive student/faculty text
      │
      ▼
[6. Dashboard Delivery API] ─── Serves Faculty Advisor & Student Views
```

---

## 2. Component Boundaries & Interfaces

### Component 1: Temporal Feature Pipeline (`src.data`)
- **Input:** Raw dataset tables with timestamp/checkpoint metadata.
- **Output:** Clean feature vector DataFrame $\mathbf{x}_T$ strictly containing features observable at or before checkpoint $T$.
- **Contract:** If an event has timestamp $t > T$, it must be masked or excluded before feature aggregation.

### Component 2: Model Inference & Calibration (`src.models`)
- **Input:** Feature DataFrame $\mathbf{x}_T$.
- **Output:** Calibrated probability $p(\text{risk} \mid \mathbf{x}_T) \in [0, 1]$ and assigned risk tier: `LOW`, `MODERATE`, `HIGH`.
- **Contract:** Thresholds must be selected using cost-sensitive optimization on validation folds (grid-search derived).
- **Serving Hierarchy:**
  - *Research Champion:* LightGBM (Colab experiment, PR-AUC 0.8759).
  - *Current Local Runtime:* Calibrated Random Forest fallback (fitted on 1,500 samples in `src.app.service`).
  - *Future Production Path:* Direct loading of serialized pipeline artifacts from disk.

### Component 3: Explainability Engine (`src.explainability`)
- **Input:** Model object, feature vector $\mathbf{x}_T$, background reference distribution.
- **Output:**
  1. Local SHAP importance: Top $k$ contributing features with signed directional impact.
  2. Actionable Counterfactual: Smallest achievable perturbation $\Delta \mathbf{x}_{\text{actionable}}$ such that $p(\text{risk} \mid \mathbf{x}_T + \Delta \mathbf{x}_{\text{actionable}}) < \theta_{\text{safe}}$.
- **Contract:** Demographics and fixed attributes must have perturbation delta forced to 0. Note: Tuition fee status is currently mutable in prototype code, an unresolved domain classification awaiting institutional policy review.

### Component 4: Recommendation Engine (`src.recommendations`)
- **Input:** Weak feature flags, topic tags, course syllabus metadata.
- **Output:** Structured recommendation object: `{course_id, topic, resource_title, url, resource_type, difficulty}`.
- **Contract:** Must fall back to general faculty-advisor consultation if no specific topic match exists.

### Component 5: Narration Layer (`src.recommendations.narration`)
- **Input:** Structured SHAP summary, counterfactual delta, retrieved resource object.
- **Output:** Sanitized, empathetic natural language paragraph.
- **Contract:** Prompt must contain retrieved resource text in context. Temperature must be low ($\le 0.2$). Fallback to template-based formatting if API fails.

### Component 6: Application API & UI (`src.app`)
- **Input:** Mentor / Student session tokens.
- **Output:** Role-separated dashboard payloads.
- **Contract:** Faculty view presents sorted cohort risk tables with filters; Student view presents personal indicators, counterfactual guidance, and recommended study resources.

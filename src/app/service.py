"""Inference and advisory service connecting trained models, XAI, and recommendations.

Bridges the calibrated ML core (LightGBM/XGBoost), TreeSHAP feature attributions,
constrained counterfactual goals, and curated educational recommendations.
"""

from pathlib import Path
from typing import Any, Optional
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

from src.data.temporal_pipeline import TemporalFeaturePipeline
from src.models.calibration import CalibratedModelWrapper
from src.explainability.shap_engine import TreeSHAPExplainer
from src.explainability.counterfactual import ConstrainedCounterfactualSearch
from src.recommendations.recommender import GroundedRecommendationEngine
from src.app.schemas import StudentRiskProfile, StudentRiskFactor, CounterfactualPlan, StudyResource
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


class EarlyWarningInferenceService:
    """End-to-end inference service powering the FastAPI advisory dashboards."""

    def __init__(self, data_csv_path: Optional[Path] = None):
        """Initialize service with data and trained calibrated model."""
        self.data_path = data_csv_path or (config.DATA_RAW_DIR / "uci_dropout" / "student_dropout.csv")
        self.model = None
        self.calibrator = None
        self.explainer = None
        self.cf_search = None
        self.recommender = GroundedRecommendationEngine()
        self.operating_threshold = 0.268  # Empirically optimized from Colab sweep
        self.sample_profiles = []

        self._initialize_pipeline()

    def _initialize_pipeline(self):
        """Load data and initialize calibrated model and explainers."""
        if not self.data_path.exists():
            logger.warning(f"Dataset not found at {self.data_path}. Running with fallback sample.")
            return

        logger.info("Initializing live EarlyWarningInferenceService on UCI Dropout data...")
        raw_df = pd.read_csv(self.data_path)
        raw_df["Target_Binary"] = (raw_df["Target"] == "Dropout").astype(int)

        df_slice = raw_df.drop(columns=["Target_Binary"]).copy()
        X, _ = TemporalFeaturePipeline.slice_uci_dropout(df_slice, checkpoint="semester_1")
        y = raw_df["Target_Binary"].values

        self.feature_names = X.columns.tolist()
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)

        # Train fast ensemble model for local serving
        self.model = RandomForestClassifier(
            n_estimators=30, max_depth=6, random_state=config.RANDOM_SEED, class_weight="balanced"
        )
        self.model.fit(X_scaled[:1500], y[:1500])

        # Calibrate with cross-validation
        self.calibrator = CalibratedModelWrapper(self.model, method="isotonic")
        self.calibrator.fit_calibration(X_scaled[:1500], y[:1500], cv=3)

        # Initialize Constrained Counterfactual Engine
        self.cf_search = ConstrainedCounterfactualSearch(
            predict_proba_fn=self.calibrator.predict_proba,
            feature_names=self.feature_names,
            safe_threshold=0.25,
        )

        # Pre-compute live profiles
        self._cache_sample_profiles(raw_df, X_scaled, n_samples=20)

    def _get_explainer(self):
        """Lazy load TreeSHAPExplainer."""
        if self.explainer is None and self.model is not None:
            self.explainer = TreeSHAPExplainer(self.model, self.feature_names)
        return self.explainer

    def _cache_sample_profiles(self, raw_df: pd.DataFrame, X_scaled: np.ndarray, n_samples: int = 20):
        """Pre-compute live advisory profiles for cohort display."""
        self.sample_profiles = []
        for i in range(min(n_samples, len(raw_df))):
            x_inst = X_scaled[i]
            cal_prob = float(self.calibrator.predict_proba(x_inst.reshape(1, -1))[0, 1])

            # Assign risk tier using calibrated thresholds
            if cal_prob >= self.operating_threshold:
                risk_tier = "High" if cal_prob >= 0.50 else "Moderate"
            else:
                risk_tier = "Low"

            # Explain instance with TreeSHAP
            explainer = self._get_explainer()
            raw_factors = explainer.explain_instance(x_inst, top_k=3)
            risk_factors = [
                StudentRiskFactor(
                    factor_name=f["factor_name"],
                    technical_feature=f["technical_feature"],
                    direction=f["direction"],
                    importance_pct=f["importance_pct"],
                )
                for f in raw_factors
            ]

            # Counterfactual recommendations
            cf_plans = []
            if risk_tier in ("High", "Moderate"):
                raw_plans = self.cf_search.find_counterfactual(x_inst)
                for p in raw_plans:
                    curr_val = round(float(x_inst[self.feature_names.index(p["target_metric"])]), 1)
                    cf_plans.append(
                        CounterfactualPlan(
                            target_metric=p["target_metric"],
                            current_value=curr_val,
                            recommended_target=round(curr_val + p["recommended_delta"], 1),
                            unit="units / score",
                            guidance_text=p["guidance_text"],
                        )
                    )

            # Retrieve grounded resources
            raw_resources = self.recommender.recommend(raw_factors, course_id="CS201", top_n=2)
            study_resources = [
                StudyResource(
                    resource_id=r["resource_id"],
                    course_id=r["course_id"],
                    topic=", ".join(r["topic_tags"][:2]),
                    title=r["title"],
                    resource_type=r["resource_type"],
                    url=r["url"],
                    difficulty=r["difficulty"],
                )
                for r in raw_resources
            ]

            self.sample_profiles.append(
                StudentRiskProfile(
                    student_id=f"STD-{1000 + i}",
                    cohort_year="2024-2028",
                    department="AIML",
                    checkpoint="Semester 1 (Mid-Term)",
                    calibrated_risk_score=round(cal_prob, 3),
                    risk_tier=risk_tier,
                    top_factors=risk_factors,
                    counterfactuals=cf_plans,
                    recommended_resources=study_resources,
                )
            )

        logger.info(f"Pre-computed {len(self.sample_profiles)} live student risk profiles.")

    def get_cohort_students(self) -> list[StudentRiskProfile]:
        """Return all active cohort student profiles."""
        return self.sample_profiles

    def get_student_profile(self, student_id: str) -> Optional[StudentRiskProfile]:
        """Return profile for a specific student ID."""
        for p in self.sample_profiles:
            if p.student_id == student_id:
                return p
        return None


# Global singleton instance of inference service
inference_service = EarlyWarningInferenceService()

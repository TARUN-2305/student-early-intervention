"""Constrained Actionable Counterfactual Search.

Enforces Invariant 3 (Counterfactual Actionability):
Counterfactual recommendations must ONLY perturb student-controllable, actionable features
(e.g., assignment completion, course evaluation attendance, academic effort).
Changing demographic, social, institutional, or protected attributes (Gender, Nationality,
Displaced, Socioeconomic status) is strictly prohibited.
"""

from typing import Any, Callable, Optional
import numpy as np
import pandas as pd

from src.utils.exceptions import CounterfactualSearchError
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Explicit list of actionable (mutable) feature keywords
ACTIONABLE_KEYWORDS = [
    "evaluations",
    "approved",
    "grade",
    "attendance",
    "assignment",
    "submission",
    "tuition",
]

# Explicit list of immutable/protected feature keywords
IMMUTABLE_KEYWORDS = [
    "gender",
    "sex",
    "age",
    "nacionality",
    "nationality",
    "mother",
    "father",
    "displaced",
    "admission",
    "previous qualification",
    "marital",
]


class ConstrainedCounterfactualSearch:
    """Finds minimal actionable feature changes that flip risk predictions to safe thresholds."""

    def __init__(
        self,
        predict_proba_fn: Callable[[np.ndarray], np.ndarray],
        feature_names: list[str],
        safe_threshold: float = 0.30,
    ):
        """Initialize counterfactual search.

        Args:
            predict_proba_fn: Function mapping (N, d) array to (N, 2) calibrated risk probabilities.
            feature_names: Names of all features in vector order.
            safe_threshold: Maximum risk probability required to consider the profile 'safe' / Low Risk.
        """
        self.predict_proba_fn = predict_proba_fn
        self.feature_names = feature_names
        self.safe_threshold = safe_threshold

        # Identify mutable feature indices
        self.actionable_indices = []
        for i, name in enumerate(feature_names):
            lname = name.lower()
            is_immutable = any(imm in lname for imm in IMMUTABLE_KEYWORDS)
            is_actionable = any(act in lname for act in ACTIONABLE_KEYWORDS)
            if is_actionable and not is_immutable:
                self.actionable_indices.append(i)

        logger.info(
            f"Initialized Counterfactual Engine: {len(self.actionable_indices)} actionable features identified "
            f"out of {len(feature_names)} total."
        )

    def find_counterfactual(
        self,
        x_instance: np.ndarray,
        scaler: Optional[Any] = None,
        max_steps: int = 20,
    ) -> list[dict[str, Any]]:
        """Search for minimal actionable perturbations that reduce risk below safe_threshold."""
        current_prob = float(self.predict_proba_fn(x_instance.reshape(1, -1))[0, 1])

        if current_prob <= self.safe_threshold:
            # Already low risk, no intervention needed
            return []

        x_perturbed = x_instance.copy()
        plans = []

        # Target actionable features iteratively (prioritizing evaluations and approved units)
        for idx in self.actionable_indices:
            feat_name = self.feature_names[idx]
            
            # Step in positive direction for academic effort/evaluations
            for step in range(1, max_steps + 1):
                x_test = x_perturbed.copy()
                # Modest perturbation in normalized scale (~0.2 std dev per step)
                x_test[idx] += 0.25 * step
                
                new_prob = float(self.predict_proba_fn(x_test.reshape(1, -1))[0, 1])
                
                if new_prob < current_prob:
                    # Positive effect on risk reduction
                    if new_prob <= self.safe_threshold:
                        x_perturbed = x_test
                        plans.append({
                            "target_metric": feat_name,
                            "recommended_delta": round(0.25 * step, 2),
                            "final_risk_score": round(new_prob, 3),
                            "guidance_text": f"Increasing active participation and cleared assessments in {feat_name} brings risk down to {new_prob:.1%}.",
                        })
                        return plans
                    elif step == max_steps and len(plans) < 2:
                        plans.append({
                            "target_metric": feat_name,
                            "recommended_delta": round(0.25 * step, 2),
                            "final_risk_score": round(new_prob, 3),
                            "guidance_text": f"Consistent focus on {feat_name} reduces risk probability by {(current_prob - new_prob):.1%}.",
                        })
                        x_perturbed = x_test
                        current_prob = new_prob

        return plans

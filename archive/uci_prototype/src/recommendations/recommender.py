"""Content-based Recommendation Engine.

Enforces Invariant 5 (Factually Grounded Recommendations):
Matches TreeSHAP weak features and counterfactual improvement targets to verified
educational resources from the curated knowledge base (NPTEL, departmental notes, practice sets).
Provides robust rule-based fallback if topic matches are ambiguous.
"""

import json
from pathlib import Path
from typing import Any, Optional

from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


class GroundedRecommendationEngine:
    """Matches identified student weakness tags to curated learning resources."""

    def __init__(self, kb_path: Optional[Path] = None):
        """Initialize recommendation engine with curated KB JSON."""
        self.kb_path = kb_path or config.CURATED_KB_PATH
        self.resources = []
        self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Load curated educational resources from disk."""
        if not self.kb_path.exists():
            logger.warning(f"Curated KB not found at {self.kb_path}. Using empty catalog.")
            return

        with open(self.kb_path, "r", encoding="utf-8") as f:
            self.resources = json.load(f)
        logger.info(f"Loaded {len(self.resources)} verified learning resources from {self.kb_path.name}.")

    def recommend(
        self,
        weak_features: list[dict[str, Any]],
        course_id: str = "CS201",
        top_n: int = 3,
    ) -> list[dict[str, Any]]:
        """Retrieve top matching learning resources based on weak feature attributions.

        Args:
            weak_features: Output of TreeSHAP attribution with 'technical_feature' and 'direction'.
            course_id: Target course code.
            top_n: Maximum number of resources to recommend.

        Returns:
            Ranked list of curated learning resources.
        """
        # Extract query tags from features flagged as 'elevated_risk'
        query_tags = set()
        for wf in weak_features:
            if wf.get("direction") == "elevated_risk":
                feat_lower = wf.get("technical_feature", "").lower()
                for token in feat_lower.replace("(", " ").replace(")", " ").split():
                    if len(token) > 3:
                        query_tags.add(token)

        scored_resources = []
        for res in self.resources:
            score = 0
            # Course affinity
            if res.get("course_id") == course_id:
                score += 2
            elif res.get("course_id") == "ALL":
                score += 1

            # Tag overlap
            overlap = query_tags.intersection(set(res.get("topic_tags", [])))
            score += len(overlap) * 3

            if score > 0:
                scored_resources.append((score, res))

        # Sort by match score descending
        scored_resources.sort(key=lambda x: x[0], reverse=True)
        recommendations = [r[1] for r in scored_resources[:top_n]]

        # Fallback to general advisor consultation if no specific topic matches found
        if not recommendations:
            fallback = next(
                (r for r in self.resources if r.get("resource_id") == "GEN-MENTOR-CONSULT"),
                None,
            )
            if fallback:
                recommendations.append(fallback)

        return recommendations

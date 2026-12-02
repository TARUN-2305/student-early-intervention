"""One tier definition for the whole system, worded for supportive human follow-up."""

from __future__ import annotations

from typing import Literal

from src.utils.config import config

Tier = Literal["no_flag", "checkin_suggested", "priority_checkin"]

TIER_LABELS: dict[str, str] = {
    "no_flag": "No flag",
    "checkin_suggested": "Check-in suggested",
    "priority_checkin": "Priority check-in",
}


def assign_tier(probability: float, threshold: float, priority_prob: float = config.PRIORITY_CHECKIN_PROB) -> Tier:
    """Map a calibrated probability to a tier.

    `threshold` is the cost-optimal threshold chosen on training data for this checkpoint's
    model. The priority boundary never drops below the threshold.
    """
    if probability >= max(priority_prob, threshold):
        return "priority_checkin"
    if probability >= threshold:
        return "checkin_suggested"
    return "no_flag"

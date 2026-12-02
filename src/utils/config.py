"""Application configuration and hyperparameter settings."""

import os
from pathlib import Path
from pydantic import BaseModel, Field


class SystemConfig(BaseModel):
    """Central configuration for datasets, checkpoints, models, and cost parameters."""

    # Base Paths
    PROJECT_ROOT: Path = Field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent)
    DATA_RAW_DIR: Path = Field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent / "data" / "raw")
    DATA_PROCESSED_DIR: Path = Field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent / "data" / "processed")
    MODELS_DIR: Path = Field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent / "models")
    CURATED_KB_PATH: Path = Field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent / "data" / "curated_kb.json")

    # Reproducibility
    RANDOM_SEED: int = 42

    # Checkpoint settings (Semester week numbers)
    CHECKPOINTS: list[int] = [4, 8, 12]

    # Cost-Sensitive Thresholding (Sweep range: False Negative vs False Positive cost)
    DEFAULT_COST_RATIO: float = 3.0  # C_FN / C_FP default, sweepable from 2.0 to 5.0
    COST_RATIO_SWEEP_MIN: float = 2.0
    COST_RATIO_SWEEP_MAX: float = 5.0
    COST_RATIO_SWEEP_STEPS: int = 7

    # Risk Tier Definitions (Calibrated probability boundaries)
    LOW_RISK_MAX_PROB: float = 0.30
    MODERATE_RISK_MAX_PROB: float = 0.65

    # Web Server
    HOST: str = "127.0.0.1"
    PORT: int = 8000


# Singleton global config instance
config = SystemConfig()

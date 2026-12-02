"""Central configuration: paths, seeds, checkpoints, cost ratio and tier boundaries."""

from pathlib import Path

from pydantic import BaseModel, Field

_ROOT = Path(__file__).resolve().parent.parent.parent


class SystemConfig(BaseModel):
    """Single source of project-wide constants."""

    # Paths
    PROJECT_ROOT: Path = Field(default=_ROOT)
    DATA_RAW_DIR: Path = Field(default=_ROOT / "data" / "raw")
    DATA_PROCESSED_DIR: Path = Field(default=_ROOT / "data" / "processed")
    MODELS_DIR: Path = Field(default=_ROOT / "models")
    ACADEMIC_MODELS_DIR: Path = Field(default=_ROOT / "models" / "academic")
    EXPERIMENTS_DIR: Path = Field(default=_ROOT / "artifacts" / "experiments")
    REVIEW2_DIR: Path = Field(default=_ROOT / "artifacts" / "review2")

    # Reproducibility
    RANDOM_SEED: int = 42

    # Checkpoints (OULAD cutoff days; ~11% / 22% / 33% of a 234-269 day course)
    CHECKPOINTS: list[int] = [4, 8, 12]
    CHECKPOINT_NAMES: list[str] = ["week_4", "week_8", "week_12"]

    # Cost-sensitive threshold: a missed at-risk student costs 3x an unneeded check-in
    DEFAULT_COST_RATIO: float = 3.0
    COST_RATIO_SWEEP_MIN: float = 2.0
    COST_RATIO_SWEEP_MAX: float = 5.0
    COST_RATIO_SWEEP_STEPS: int = 7

    # Serving: train on earlier presentations, demo on later (true out-of-time) students
    SERVING_TRAIN_PREFIX: str = "2013"
    DEMO_PRESENTATION_PREFIX: str = "2014"

    # Tiers. Below the cost-optimal threshold: no flag. At or above it: check-in suggested.
    # At or above this calibrated probability: priority check-in (>= 7 in 10 similar
    # students did not complete).
    PRIORITY_CHECKIN_PROB: float = 0.70

    # Web server
    HOST: str = "127.0.0.1"
    PORT: int = 8000


config = SystemConfig()

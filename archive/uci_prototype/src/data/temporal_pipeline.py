"""Temporal Feature Slicing Engine.

Enforces Invariant 1 (Strict Temporal Integrity):
At prediction checkpoint T (e.g. Week 4, Week 8, Semester 1), features must strictly 
contain only information available at or before T.
"""

from typing import Optional
import numpy as np
import pandas as pd

from src.utils.exceptions import DataLeakageError
from src.utils.logging import get_logger

logger = get_logger(__name__)


class TemporalFeaturePipeline:
    """Extracts leakage-safe feature representations from multi-checkpoint datasets."""

    @staticmethod
    def slice_uci_dropout(df: pd.DataFrame, checkpoint: str = "semester_1") -> tuple[pd.DataFrame, pd.Series]:
        """Slice the UCI Dropout dataset strictly by academic checkpoint.

        Checkpoints:
        - 'enrollment': Static admission/demographic/macroeconomic features only.
        - 'semester_1': Enrollment features + 1st semester performance features.
        - 'full_leaky': All features including 2nd semester (used for leakage ablation).

        Args:
            df: Raw UCI dropout DataFrame.
            checkpoint: Checkpoint boundary ('enrollment', 'semester_1', 'full_leaky').

        Returns:
            Tuple of (X feature matrix, y target vector).
        """
        target_col = "Target"
        if target_col not in df.columns:
            raise KeyError(f"Target column '{target_col}' not found in DataFrame.")

        # Identify feature categories
        sem2_features = [col for col in df.columns if "2nd sem" in col]
        sem1_features = [col for col in df.columns if "1st sem" in col]
        
        y = df[target_col].copy()
        X_all = df.drop(columns=[target_col])

        if checkpoint == "enrollment":
            # Exclude both semester 1 and semester 2
            drop_cols = sem1_features + sem2_features
            X = X_all.drop(columns=drop_cols)
            logger.info(f"Sliced UCI Dropout at 'enrollment' checkpoint: {X.shape[1]} features.")
        elif checkpoint == "semester_1":
            # Exclude semester 2 features (strict temporal boundary)
            X = X_all.drop(columns=sem2_features)
            logger.info(f"Sliced UCI Dropout at 'semester_1' checkpoint: {X.shape[1]} features (Semester 2 excluded).")
        elif checkpoint == "full_leaky":
            # Retain all features
            X = X_all
            logger.warning(f"UCI Dropout sliced at 'full_leaky': Contains all {X.shape[1]} features.")
        else:
            raise ValueError(f"Unknown checkpoint '{checkpoint}'. Choose from 'enrollment', 'semester_1', 'full_leaky'.")

        return X, y

    @staticmethod
    def slice_uci_student_performance(df: pd.DataFrame, include_interim_grades: bool = False) -> tuple[pd.DataFrame, pd.Series]:
        """Slice UCI Student Performance dataset with or without G1/G2 interim grades.

        Args:
            df: Raw DataFrame containing student marks.
            include_interim_grades: If False (leakage-safe), excludes G1 and G2.
                                    If True (leaky), includes G1 and G2.

        Returns:
            Tuple of (X features, y binary target G3 >= 10).
        """
        target_col = "G3"
        if target_col not in df.columns:
            raise KeyError(f"Target column '{target_col}' not found in DataFrame.")

        # Binarize G3: Pass (>= 10) vs Fail/Risk (< 10)
        y = (df[target_col] >= 10).astype(int)

        interim_grades = ["G1", "G2"]
        cols_to_drop = [target_col]
        
        if not include_interim_grades:
            cols_to_drop.extend([col for col in interim_grades if col in df.columns])
            logger.info("Sliced Student Performance LEAKAGE-FREE (G1, G2 excluded).")
        else:
            logger.warning("Sliced Student Performance WITH LEAKAGE (G1, G2 included).")

        X = df.drop(columns=cols_to_drop)
        return X, y

    @staticmethod
    def load_oulad_checkpoint(
        checkpoint: str = "week_4", filter_already_withdrawn: bool = True
    ) -> tuple[pd.DataFrame, pd.Series]:
        """Load or generate a leakage-safe point-in-time OULAD feature matrix and risk target.

        Args:
            checkpoint: Observation milestone ('week_4', 'week_8', 'week_12').
            filter_already_withdrawn: If True, excludes students who unregistered on/before checkpoint.

        Returns:
            Tuple of (X feature matrix without target/identifiers, y binary risk target).
        """
        from src.data.oulad_pipeline import OuladTemporalFeaturePipeline
        pipe = OuladTemporalFeaturePipeline()
        parquet_path = pipe.processed_dir / f"oulad_checkpoint_{checkpoint}.parquet"

        if parquet_path.exists():
            df = pd.read_parquet(parquet_path)
        else:
            df = pipe.generate_checkpoint_dataset(checkpoint, filter_already_withdrawn=filter_already_withdrawn)

        target_col = "target_risk"
        non_feature_cols = [
            target_col, "final_result", "date_unregistration", "code_module",
            "code_presentation", "id_student", "checkpoint"
        ]
        feature_cols = [c for c in df.columns if c not in non_feature_cols]

        X = df[feature_cols].copy()
        y = df[target_col].copy()
        logger.info(f"Loaded OULAD '{checkpoint}' checkpoint: {len(X):,} rows, {len(feature_cols)} features.")
        return X, y

    @staticmethod
    def assert_no_future_leakage(df_early: pd.DataFrame, df_with_future: pd.DataFrame) -> None:
        """Assert that early checkpoint features are identical regardless of whether future rows exist.

        Raises:
            DataLeakageError: If feature values differ, proving future information leaked.
        """
        try:
            pd.testing.assert_frame_equal(df_early, df_with_future)
        except AssertionError as e:
            raise DataLeakageError(f"Temporal Data Leakage Detected: {str(e)}") from e


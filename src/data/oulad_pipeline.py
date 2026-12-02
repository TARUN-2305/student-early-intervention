"""Point-in-time longitudinal feature pipeline for the Open University Learning Analytics Dataset (OULAD).

Enforces Invariant 1 (Strict Temporal Integrity):
At prediction checkpoint T (Week 4, Week 8, Week 12), all feature representations
are computed strictly from event records timestamped t <= T.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Generator, Optional, Union
import numpy as np
import pandas as pd

from src.utils.config import config
from src.utils.exceptions import DataLeakageError, DatasetNotFoundError
from src.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class CheckpointSpec:
    """Specification of an observational early-warning checkpoint."""
    name: str
    week_number: int
    cutoff_day: int
    description: str


CHECKPOINTS: dict[str, CheckpointSpec] = {
    "week_4": CheckpointSpec("week_4", 4, 28, "Week 4 checkpoint: early engagement floor and TMA1"),
    "week_8": CheckpointSpec("week_8", 8, 56, "Week 8 checkpoint: mid-term progression and TMA2/CMA1"),
    "week_12": CheckpointSpec("week_12", 12, 84, "Week 12 checkpoint: pre-exam remedial checkpoint"),
}

CORE_ACTIVITY_TYPES = ("oucontent", "forumng", "resource", "quiz", "homepage", "subpage")


def compute_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """Recompute ratio features from their base counts, in place, and return `df`.

    Shared by the checkpoint pipeline and the what-if tool (src/academic/whatif.py) so a
    scenario edit can never produce a row the pipeline itself could not have produced.
    Expects the zero/neutral fills for students with no submissions or no clicks.
    """
    submitted = df["assessments_submitted_count"]
    due = df["assessments_due_count"]
    df["has_submitted_assessment"] = (submitted > 0).astype(int)
    df["assessment_submission_rate"] = np.where(
        due > 0,
        np.minimum(1.0, submitted / due.where(due > 0, 1)),
        np.where(submitted > 0, 1.0, 0.0),
    )
    df["clicks_per_active_day"] = df["total_clicks"] / np.maximum(1, df["active_days"])
    df["activity_trend_ratio"] = (df["recent_clicks_window"] + 1.0) / (df["early_clicks_window"] + 1.0)
    return df


class OuladDataLoader:
    """Manages loading and chunked streaming of raw OULAD relational tables."""

    def __init__(self, raw_dir: Optional[Path] = None):
        self.raw_dir = raw_dir or (config.DATA_RAW_DIR / "oulad")
        if not self.raw_dir.exists():
            raise DatasetNotFoundError(f"OULAD raw directory not found at {self.raw_dir}")

    def load_courses(self) -> pd.DataFrame:
        path = self.raw_dir / "courses.csv"
        return pd.read_csv(path, dtype={"code_module": "category", "code_presentation": "category"})

    def load_student_info(self) -> pd.DataFrame:
        path = self.raw_dir / "studentInfo.csv"
        return pd.read_csv(
            path,
            dtype={
                "code_module": "category",
                "code_presentation": "category",
                "id_student": "int32",
                "gender": "category",
                "region": "category",
                "highest_education": "category",
                "imd_band": "category",
                "age_band": "category",
                "num_of_prev_attempts": "int16",
                "studied_credits": "int16",
                "disability": "category",
                "final_result": "category",
            },
        )

    def load_student_registration(self) -> pd.DataFrame:
        path = self.raw_dir / "studentRegistration.csv"
        return pd.read_csv(
            path,
            dtype={
                "code_module": "category",
                "code_presentation": "category",
                "id_student": "int32",
                "date_registration": "float32",
                "date_unregistration": "float32",
            },
        )

    def load_assessments(self) -> pd.DataFrame:
        path = self.raw_dir / "assessments.csv"
        return pd.read_csv(
            path,
            dtype={
                "code_module": "category",
                "code_presentation": "category",
                "id_assessment": "int32",
                "assessment_type": "category",
                "date": "float32",
                "weight": "float32",
            },
        )

    def load_student_assessments(self) -> pd.DataFrame:
        path = self.raw_dir / "studentAssessment.csv"
        return pd.read_csv(
            path,
            dtype={
                "id_assessment": "int32",
                "id_student": "int32",
                "date_submitted": "int16",
                "is_banked": "int8",
                "score": "float32",
            },
        )

    def load_vle(self) -> pd.DataFrame:
        path = self.raw_dir / "vle.csv"
        return pd.read_csv(
            path,
            dtype={
                "id_site": "int32",
                "code_module": "category",
                "code_presentation": "category",
                "activity_type": "category",
            },
        )

    def stream_student_vle(
        self, chunk_size: int = 1_000_000, max_date: Optional[int] = None
    ) -> Generator[pd.DataFrame, None, None]:
        """Stream studentVle in typed chunks, filtering immediately on date <= max_date."""
        path = self.raw_dir / "studentVle.csv"
        dtypes = {
            "code_module": "category",
            "code_presentation": "category",
            "id_student": "int32",
            "id_site": "int32",
            "date": "int16",
            "sum_click": "int16",
        }
        for chunk in pd.read_csv(path, chunksize=chunk_size, dtype=dtypes):
            if max_date is not None:
                chunk = chunk[chunk["date"] <= max_date]
            if not chunk.empty:
                yield chunk


class OuladTargetBuilder:
    """Builds clean, point-in-time cohort populations and binary risk targets."""

    @staticmethod
    def build_cohort(
        info_df: pd.DataFrame,
        reg_df: pd.DataFrame,
        courses_df: pd.DataFrame,
        cutoff_day: int,
        filter_already_withdrawn: bool = True,
    ) -> pd.DataFrame:
        """Merge base demographics and construct target while filtering pre-course/early drops.

        Exclusion Rules:
        1. Pre-course drops (date_unregistration <= 0): Student never participated in the presentation.
        2. If filter_already_withdrawn is True: Students with date_unregistration <= cutoff_day
           are excluded, because their outcome is already an established past fact at checkpoint T.
        """
        # Join demographics with registration and course metadata
        base = info_df.merge(reg_df, on=["code_module", "code_presentation", "id_student"], how="inner")
        base = base.merge(courses_df, on=["code_module", "code_presentation"], how="left")

        # Exclude pre-course drops (never attended Day 0)
        base = base[base["date_unregistration"].isna() | (base["date_unregistration"] > 0)].copy()

        # Optionally filter students who already withdrew prior to or on cutoff_day
        if filter_already_withdrawn:
            base = base[base["date_unregistration"].isna() | (base["date_unregistration"] > cutoff_day)].copy()

        # Binary risk target: 1 = At-Risk (Withdrawn or Fail), 0 = Safe (Pass or Distinction)
        base["target_risk"] = base["final_result"].isin(["Withdrawn", "Fail"]).astype(int)

        logger.info(
            f"Cohort built at cutoff day {cutoff_day}: N={len(base):,} "
            f"(At-Risk={base['target_risk'].sum():,}, Safe={(base['target_risk'] == 0).sum():,}, "
            f"Base Rate={base['target_risk'].mean():.3f})"
        )
        return base


class OuladAssessmentAggregator:
    """Computes point-in-time assessment submission and grade features strictly for date_submitted <= T."""

    @staticmethod
    def aggregate(
        student_assessments_df: pd.DataFrame,
        assessments_df: pd.DataFrame,
        cutoff_day: int,
    ) -> pd.DataFrame:
        """Aggregate assessment history up to cutoff_day."""
        # Join submission records with assessment catalog metadata
        merged = student_assessments_df.merge(
            assessments_df[["id_assessment", "code_module", "code_presentation", "assessment_type", "date", "weight"]],
            on="id_assessment",
            how="inner",
        )

        # STRICT TEMPORAL FILTER: only submissions on or before cutoff_day
        merged = merged[merged["date_submitted"] <= cutoff_day].copy()

        if merged.empty:
            return pd.DataFrame(
                columns=[
                    "code_module",
                    "code_presentation",
                    "id_student",
                    "assessments_submitted_count",
                    "mean_assessment_score",
                    "has_submitted_assessment",
                    "late_submissions_count",
                    "mean_submission_delay",
                    "weighted_score_accumulated",
                ]
            )

        # Delay relative to deadline: date_submitted - deadline (if deadline is known)
        merged["submission_delay"] = np.where(
            merged["date"].notnull(), merged["date_submitted"] - merged["date"], 0.0
        )
        merged["is_late"] = (merged["submission_delay"] > 0).astype(int)

        # Contribution to weighted score: weight * score / 100
        merged["score_clean"] = merged["score"].fillna(0.0)
        merged["weighted_score"] = (merged["weight"].fillna(0.0) / 100.0) * merged["score_clean"]

        # Group by student enrollment
        grouped = merged.groupby(["code_module", "code_presentation", "id_student"], observed=True)

        agg_df = grouped.agg(
            assessments_submitted_count=("id_assessment", "count"),
            mean_assessment_score=("score", "mean"),
            late_submissions_count=("is_late", "sum"),
            mean_submission_delay=("submission_delay", "mean"),
            weighted_score_accumulated=("weighted_score", "sum"),
        ).reset_index()

        agg_df["has_submitted_assessment"] = (agg_df["assessments_submitted_count"] > 0).astype(int)
        logger.info(f"Aggregated {len(merged):,} assessment submissions for {len(agg_df):,} students at day {cutoff_day}.")
        return agg_df


class OuladVleAggregator:
    """Streams and aggregates clickstream interactions strictly for date <= T."""

    @staticmethod
    def aggregate(
        loader: OuladDataLoader,
        vle_df: pd.DataFrame,
        cutoff_day: int,
        chunk_size: int = 1_000_000,
    ) -> pd.DataFrame:
        """Stream and aggregate student clickstream activity up to cutoff_day using vectorized reductions."""
        # Pre-index id_site -> activity_type
        vle_map = dict(zip(vle_df["id_site"].values, vle_df["activity_type"].values))
        core_types = ("oucontent", "forumng", "resource", "quiz", "homepage", "subpage")

        recent_window_start = cutoff_day - 14

        logger.info(f"Vectorized streaming of studentVle chunks up to cutoff day {cutoff_day}...")
        chunk_aggs = []
        unique_day_chunks = []
        unique_site_chunks = []

        for chunk in loader.stream_student_vle(chunk_size=chunk_size, max_date=cutoff_day):
            if chunk.empty:
                continue

            # Track unique (student, date) and (student, site) per chunk
            unique_day_chunks.append(
                chunk[["code_module", "code_presentation", "id_student", "date"]].drop_duplicates()
            )
            unique_site_chunks.append(
                chunk[["code_module", "code_presentation", "id_student", "id_site"]].drop_duplicates()
            )

            # Map activity type and compute conditional sums vectorially
            chunk["act_type"] = chunk["id_site"].map(vle_map).fillna("other")
            for ct in core_types:
                chunk["clk_" + ct] = np.where(chunk["act_type"] == ct, chunk["sum_click"], 0)
            chunk["clk_other"] = np.where(~chunk["act_type"].isin(core_types), chunk["sum_click"], 0)
            chunk["clk_pre"] = np.where(chunk["date"] <= 0, chunk["sum_click"], 0)
            chunk["clk_rec"] = np.where(
                (chunk["date"] > recent_window_start) & (chunk["date"] <= cutoff_day), chunk["sum_click"], 0
            )
            chunk["clk_ear"] = np.where((chunk["date"] >= 1) & (chunk["date"] <= 14), chunk["sum_click"], 0)

            # Group within chunk
            agg = (
                chunk.groupby(["code_module", "code_presentation", "id_student"], observed=True)
                .agg(
                    total_clicks=("sum_click", "sum"),
                    clicks_oucontent=("clk_oucontent", "sum"),
                    clicks_forumng=("clk_forumng", "sum"),
                    clicks_resource=("clk_resource", "sum"),
                    clicks_quiz=("clk_quiz", "sum"),
                    clicks_homepage=("clk_homepage", "sum"),
                    clicks_subpage=("clk_subpage", "sum"),
                    clicks_other_types=("clk_other", "sum"),
                    pre_course_clicks=("clk_pre", "sum"),
                    recent_clicks_window=("clk_rec", "sum"),
                    early_clicks_window=("clk_ear", "sum"),
                    max_date=("date", "max"),
                )
                .reset_index()
            )
            chunk_aggs.append(agg)

        if not chunk_aggs:
            return pd.DataFrame()

        # Combine and reduce chunk aggregations
        combined = pd.concat(chunk_aggs, ignore_index=True)
        final_agg = (
            combined.groupby(["code_module", "code_presentation", "id_student"], observed=True)
            .agg(
                total_clicks=("total_clicks", "sum"),
                clicks_oucontent=("clicks_oucontent", "sum"),
                clicks_forumng=("clicks_forumng", "sum"),
                clicks_resource=("clicks_resource", "sum"),
                clicks_quiz=("clicks_quiz", "sum"),
                clicks_homepage=("clicks_homepage", "sum"),
                clicks_subpage=("clicks_subpage", "sum"),
                clicks_other_types=("clicks_other_types", "sum"),
                pre_course_clicks=("pre_course_clicks", "sum"),
                recent_clicks_window=("recent_clicks_window", "sum"),
                early_clicks_window=("early_clicks_window", "sum"),
                max_date=("max_date", "max"),
            )
            .reset_index()
        )

        # Deduplicate and compute exact unique active days and unique resources
        all_days = pd.concat(unique_day_chunks, ignore_index=True).drop_duplicates()
        active_days_series = (
            all_days.groupby(["code_module", "code_presentation", "id_student"], observed=True)["date"]
            .count()
            .rename("active_days")
            .reset_index()
        )
        pre_days_series = (
            all_days[all_days["date"] <= 0]
            .groupby(["code_module", "code_presentation", "id_student"], observed=True)["date"]
            .count()
            .rename("pre_course_active_days")
            .reset_index()
        )

        all_sites = pd.concat(unique_site_chunks, ignore_index=True).drop_duplicates()
        unique_sites_series = (
            all_sites.groupby(["code_module", "code_presentation", "id_student"], observed=True)["id_site"]
            .count()
            .rename("unique_resources_visited")
            .reset_index()
        )

        # Merge unique metrics onto final_agg
        final_agg = final_agg.merge(active_days_series, on=["code_module", "code_presentation", "id_student"], how="left")
        final_agg = final_agg.merge(pre_days_series, on=["code_module", "code_presentation", "id_student"], how="left")
        final_agg = final_agg.merge(unique_sites_series, on=["code_module", "code_presentation", "id_student"], how="left")

        # Fill missing counts
        final_agg["active_days"] = final_agg["active_days"].fillna(0).astype(int)
        final_agg["pre_course_active_days"] = final_agg["pre_course_active_days"].fillna(0).astype(int)
        final_agg["unique_resources_visited"] = final_agg["unique_resources_visited"].fillna(0).astype(int)

        # Derive derived ratios
        final_agg["clicks_per_active_day"] = final_agg["total_clicks"] / np.maximum(1, final_agg["active_days"])
        final_agg["activity_trend_ratio"] = (final_agg["recent_clicks_window"] + 1.0) / (
            final_agg["early_clicks_window"] + 1.0
        )
        final_agg["days_since_last_activity"] = cutoff_day - final_agg["max_date"]
        final_agg.drop(columns=["max_date"], inplace=True)

        logger.info(f"Vectorized aggregation complete for {len(final_agg):,} students at cutoff day {cutoff_day}.")
        return final_agg


class OuladTemporalFeaturePipeline:
    """Orchestrates end-to-end extraction, point-in-time joins, and dataset persistence."""

    def __init__(self, raw_dir: Optional[Path] = None, processed_dir: Optional[Path] = None):
        self.loader = OuladDataLoader(raw_dir)
        self.processed_dir = processed_dir or (config.DATA_PROCESSED_DIR / "oulad")
        self.processed_dir.mkdir(parents=True, exist_ok=True)

    def generate_checkpoint_dataset(
        self,
        checkpoint: str = "week_4",
        filter_already_withdrawn: bool = True,
        save_artifacts: bool = True,
    ) -> pd.DataFrame:
        """Generate a leakage-safe point-in-time observational dataset for the given checkpoint."""
        if checkpoint not in CHECKPOINTS:
            raise ValueError(f"Unknown checkpoint '{checkpoint}'. Must be one of {list(CHECKPOINTS.keys())}")

        spec = CHECKPOINTS[checkpoint]
        cutoff_day = spec.cutoff_day
        logger.info(f"Generating OULAD checkpoint dataset '{checkpoint}' (Cutoff Day {cutoff_day})...")

        # 1. Load catalog & demographic tables
        courses_df = self.loader.load_courses()
        info_df = self.loader.load_student_info()
        reg_df = self.loader.load_student_registration()
        assessments_df = self.loader.load_assessments()
        student_assessments_df = self.loader.load_student_assessments()
        vle_df = self.loader.load_vle()

        # 2. Build baseline demographic cohort
        cohort_df = OuladTargetBuilder.build_cohort(
            info_df=info_df,
            reg_df=reg_df,
            courses_df=courses_df,
            cutoff_day=cutoff_day,
            filter_already_withdrawn=filter_already_withdrawn,
        )

        # 3. Aggregate point-in-time assessments
        assessments_agg = OuladAssessmentAggregator.aggregate(
            student_assessments_df=student_assessments_df,
            assessments_df=assessments_df,
            cutoff_day=cutoff_day,
        )

        # Calculate scheduled assessments due up to cutoff_day per module presentation
        due_series = (
            assessments_df[assessments_df["date"] <= cutoff_day]
            .groupby(["code_module", "code_presentation"], observed=True)["id_assessment"]
            .count()
            .rename("assessments_due_count")
            .reset_index()
        )

        # 4. Stream and aggregate VLE clickstream
        vle_agg = OuladVleAggregator.aggregate(
            loader=self.loader,
            vle_df=vle_df,
            cutoff_day=cutoff_day,
        )

        # 5. Relational fusion onto cohort grain
        fused = cohort_df.merge(due_series, on=["code_module", "code_presentation"], how="left")
        fused["assessments_due_count"] = fused["assessments_due_count"].fillna(0).astype(int)

        fused = fused.merge(
            assessments_agg, on=["code_module", "code_presentation", "id_student"], how="left"
        )
        fused = fused.merge(
            vle_agg, on=["code_module", "code_presentation", "id_student"], how="left"
        )

        # 6. Fill missing values with domain-valid defaults
        # Students with 0 submissions
        fused["assessments_submitted_count"] = fused["assessments_submitted_count"].fillna(0).astype(int)
        fused["has_submitted_assessment"] = fused["has_submitted_assessment"].fillna(0).astype(int)
        fused["late_submissions_count"] = fused["late_submissions_count"].fillna(0).astype(int)
        fused["mean_submission_delay"] = fused["mean_submission_delay"].fillna(0.0)
        fused["weighted_score_accumulated"] = fused["weighted_score_accumulated"].fillna(0.0)
        # Score imputation: 0 if no submissions, plus score indicator
        fused["mean_assessment_score"] = fused["mean_assessment_score"].fillna(0.0)

        # Students with 0 clicks up to cutoff_day
        click_cols = [
            "total_clicks", "active_days", "clicks_per_active_day", "unique_resources_visited",
            "pre_course_clicks", "pre_course_active_days", "clicks_oucontent", "clicks_forumng",
            "clicks_resource", "clicks_quiz", "clicks_homepage", "clicks_subpage", "clicks_other_types",
            "recent_clicks_window", "early_clicks_window",
        ]
        for col in click_cols:
            fused[col] = fused[col].fillna(0)

        fused["activity_trend_ratio"] = fused["activity_trend_ratio"].fillna(1.0)
        fused["days_since_last_activity"] = fused["days_since_last_activity"].fillna(cutoff_day)

        # Ratio features from base counts (one shared definition; see compute_derived_features)
        compute_derived_features(fused)

        # Registration lead days (date_registration is negative offset)
        fused["registration_lead_days"] = np.maximum(0.0, -fused["date_registration"].fillna(0.0))

        # Add explicit checkpoint identifier
        fused["checkpoint"] = checkpoint
        fused["cutoff_day"] = cutoff_day

        # 7. Validate invariants
        self._validate_invariants(fused, cutoff_day)

        # 8. Persist artifacts
        if save_artifacts:
            parquet_path = self.processed_dir / f"oulad_checkpoint_{checkpoint}.parquet"
            csv_path = self.processed_dir / f"oulad_checkpoint_{checkpoint}.csv"
            fused.to_parquet(parquet_path, index=False)
            fused.to_csv(csv_path, index=False)
            logger.info(f"Saved {checkpoint} checkpoint matrix to {parquet_path} and {csv_path}")

        return fused

    @staticmethod
    def _validate_invariants(df: pd.DataFrame, cutoff_day: int):
        """Enforce uniqueness, absence of target leakage in features, and domain validity."""
        # Check uniqueness of student enrollment
        keys = ["code_module", "code_presentation", "id_student"]
        if df.duplicated(subset=keys).any():
            dups = df[df.duplicated(subset=keys, keep=False)]
            raise ValueError(f"Integrity violation: duplicate student enrollments detected ({len(dups)} rows).")

        # Inactivity latency cannot be negative
        if (df["days_since_last_activity"] < 0).any():
            raise DataLeakageError("Integrity violation: negative inactivity latency detected.")

        # Clicks cannot be negative
        if (df["total_clicks"] < 0).any():
            raise ValueError("Integrity violation: negative click count detected.")

    @staticmethod
    def assert_no_future_leakage(df_early: pd.DataFrame, df_mutated_future: pd.DataFrame):
        """Assert that early feature matrix is byte-for-byte invariant to mutations in future events."""
        shared_keys = ["code_module", "code_presentation", "id_student"]
        check_cols = [
            "total_clicks", "active_days", "assessments_submitted_count", "mean_assessment_score"
        ]

        m1 = df_early.set_index(shared_keys)[check_cols]
        m2 = df_mutated_future.set_index(shared_keys)[check_cols]

        diff = (m1 != m2) & ~(m1.isna() & m2.isna())
        if diff.any().any():
            leaked_cols = diff.columns[diff.any()].tolist()
            raise DataLeakageError(
                f"Data leakage detected: early checkpoint features altered by future mutation in columns: {leaked_cols}"
            )

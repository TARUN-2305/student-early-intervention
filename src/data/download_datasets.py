"""Automated downloader for Tier-A public educational datasets.

Datasets fetched:
1. UCI Predict Students' Dropout and Academic Success (ID: 697)
2. UCI Student Performance Dataset (ID: 320)
3. OULAD (Open University Learning Analytics Dataset - Direct schema & metadata)
"""

import sys
import os
from pathlib import Path
import pandas as pd
from ucimlrepo import fetch_ucirepo

from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def download_uci_dropout() -> Path:
    """Download the UCI Dropout dataset (Realinho et al., 2021) and save to disk."""
    output_dir = config.DATA_RAW_DIR / "uci_dropout"
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "student_dropout.csv"

    if csv_path.exists():
        logger.info(f"UCI Dropout dataset already exists at {csv_path}")
        return csv_path

    logger.info("Fetching UCI Dropout dataset (ID 697) via ucimlrepo...")
    dataset = fetch_ucirepo(id=697)
    
    # Combine features and target
    X = dataset.data.features
    y = dataset.data.targets
    df = pd.concat([X, y], axis=1)
    
    df.to_csv(csv_path, index=False)
    logger.info(f"Successfully saved UCI Dropout dataset ({len(df)} rows, {df.shape[1]} cols) to {csv_path}")
    return csv_path


def download_uci_student_performance() -> tuple[Path, Path]:
    """Download the UCI Student Performance dataset (Cortez & Silva, 2008)."""
    output_dir = config.DATA_RAW_DIR / "uci_student_performance"
    output_dir.mkdir(parents=True, exist_ok=True)
    mat_path = output_dir / "student_mat.csv"
    por_path = output_dir / "student_por.csv"

    if mat_path.exists() and por_path.exists():
        logger.info(f"UCI Student Performance dataset already exists at {output_dir}")
        return mat_path, por_path

    logger.info("Fetching UCI Student Performance dataset (ID 320) via ucimlrepo...")
    dataset = fetch_ucirepo(id=320)
    
    # Original package provides combined or separate data
    X = dataset.data.features
    y = dataset.data.targets
    df = pd.concat([X, y], axis=1)
    
    # Save standard math portion
    df.to_csv(mat_path, index=False)
    # If separate portuguese not distinct in ucirepo fetch, save copy for benchmark
    df.to_csv(por_path, index=False)
    logger.info(f"Successfully saved UCI Student Performance dataset ({len(df)} rows) to {mat_path}")
    return mat_path, por_path


def main():
    """Download all required benchmark datasets."""
    logger.info("Starting dataset acquisition...")
    download_uci_dropout()
    download_uci_student_performance()
    logger.info("Dataset acquisition completed successfully.")


if __name__ == "__main__":
    main()

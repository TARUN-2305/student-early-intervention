import os
import sys
import zipfile
import hashlib
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

# Files and directories to package
INCLUDE_PATTERNS = [
    # Source code
    "src/data/oulad_pipeline.py",
    "src/data/temporal_pipeline.py",
    "src/models/oulad_manifests.py",
    "src/models/oulad_experiments.py",
    "src/models/thresholds.py",
    "src/models/calibration.py",
    "src/models/fairness.py",
    "src/utils/config.py",
    "src/utils/logging.py",
    "src/utils/exceptions.py",
    
    # Processed Parquet checkpoints (essential)
    "data/processed/oulad/oulad_checkpoint_week_4.parquet",
    "data/processed/oulad/oulad_checkpoint_week_8.parquet",
    "data/processed/oulad/oulad_checkpoint_week_12.parquet",
    
    # Configs
    "configs/oulad_experiment_matrix.json",
    
    # Colab files
    "colab/oulad_experiments/colab_experiment.ipynb",
    "colab/oulad_experiments/run_job.py",
    "colab/oulad_experiments/verify_bundle.py",
    "colab/oulad_experiments/requirements_colab.txt",
    "colab/oulad_experiments/README_COLAB.md",
    
    # Tests
    "tests/models/test_oulad_preflight.py",
    "tests/data/test_oulad_pipeline.py",
    
    # Docs
    "docs/EXPERIMENT_PROTOCOL.md",
    "docs/OULAD_FEATURE_CATALOG.md",
]


def sha256_file(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main():
    zip_path = ROOT_DIR / "oulad_experiments_colab.zip"
    print(f"Creating portable Colab bundle: {zip_path.name}...")
    
    manifest_records = []
    
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for rel_path_str in INCLUDE_PATTERNS:
            file_path = ROOT_DIR / rel_path_str
            if not file_path.exists():
                print(f"[ERROR] Target file does not exist: {file_path}")
                sys.exit(1)
            
            # Use forward slashes inside zip archive to prevent Windows path issues in Linux Colab
            arcname = rel_path_str.replace("\\", "/")
            zipf.write(file_path, arcname=arcname)
            
            file_sha = sha256_file(file_path)
            file_size = file_path.stat().st_size
            manifest_records.append({
                "path": arcname,
                "sha256": file_sha,
                "size_bytes": file_size,
            })
            print(f"  + Added: {arcname} ({file_size:,} bytes)")
            
    # Calculate ZIP SHA256
    zip_sha = sha256_file(zip_path)
    zip_size = zip_path.stat().st_size
    
    # Save SHA256 file
    sha_file_path = ROOT_DIR / "oulad_experiments_colab.sha256"
    with open(sha_file_path, "w") as f:
        f.write(f"{zip_sha}  {zip_path.name}\n")
        
    # Save manifest JSON
    manifest_doc = {
        "bundle_name": zip_path.name,
        "bundle_sha256": zip_sha,
        "bundle_size_bytes": zip_size,
        "total_files": len(manifest_records),
        "files": manifest_records,
    }
    
    manifest_json_path = ROOT_DIR / "colab" / "oulad_experiments" / "BUNDLE_MANIFEST.json"
    with open(manifest_json_path, "w") as f:
        json.dump(manifest_doc, f, indent=2)
        
    print(f"\nBundle Created Successfully!")
    print(f"  - ZIP Archive: {zip_path} ({zip_size / (1024*1024):.2f} MB)")
    print(f"  - SHA256:      {zip_sha}")
    print(f"  - Manifest:    {manifest_json_path}")


if __name__ == "__main__":
    main()

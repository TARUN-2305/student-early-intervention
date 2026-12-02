import json

notebook = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# OULAD Longitudinal Early-Warning Experiment Runner (Google Colab T4)\n",
                "\n",
                "**Team 44 — RVCE-Boston Centre of Excellence in AI Research and Business Solutions**  \n",
                "**Protocol Reference:** `docs/EXPERIMENT_PROTOCOL.md` (Frozen October 7, 2026)\n",
                "\n",
                "This notebook is a **thin orchestration wrapper** around the reproducible, leak-free longitudinal experiment runner.  \n",
                "It conducts staged ablations (Exp A, B, C, D) across Week 4 ($T=28$), Week 8 ($T=56$), and Week 12 ($T=84$) using calibrated tabular models (Logistic Regression, Random Forest, XGBoost, LightGBM)."
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 1. Runtime & GPU Environment Inspection"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Check GPU availability and specifications\n",
                "!nvidia-smi\n",
                "\n",
                "import torch\n",
                "cuda_avail = torch.cuda.is_available()\n",
                "print('PyTorch CUDA available:', cuda_avail)\n",
                "if cuda_avail:\n",
                "    print('Device Name:', torch.cuda.get_device_name(0))\n",
                "    print('Device Count:', torch.cuda.device_count())\n",
                "else:\n",
                "    print('WARNING: Running on CPU. For faster gradient boosting, switch runtime to T4 GPU.')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Unzip Bundle & Install Dependencies"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import os\n",
                "from pathlib import Path\n",
                "\n",
                "# Unzip experiment bundle if uploaded as zip\n",
                "if os.path.exists('oulad_experiments_colab.zip'):\n",
                "    print('Unzipping oulad_experiments_colab.zip...')\n",
                "    !unzip -q -o oulad_experiments_colab.zip\n",
                "    print('Extraction complete.')\n",
                "else:\n",
                "    print('oulad_experiments_colab.zip not found in current directory. Assuming files already extracted.')\n",
                "\n",
                "# Install required packages\n",
                "!pip install -q pyarrow xgboost lightgbm\n",
                "print('Dependencies installed.')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 3. Pre-Flight Integrity Verification\n",
                "Strictly verifies absence of future leakage, data integrity, group-splitting stability, and absence of legacy UCI thresholds."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Execute the pre-flight verification script\n",
                "!python colab/oulad_experiments/verify_bundle.py"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 4. Run Experiment Shards\n",
                "\n",
                "You can run the full primary matrix (Phase A: 48 experiments) or execute individual checkpoint shards across multiple Colab T4 tabs."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# OPTION A: Run Primary Core Experiment for Week 4 (Exp A, B, C, D across all 4 models)\n",
                '!python colab/oulad_experiments/run_job.py --checkpoint week_4 --phase "Phase A" --protocol group_cv --cohort active'
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# OPTION B: Run Primary Core Experiment for Week 8\n",
                '!python colab/oulad_experiments/run_job.py --checkpoint week_8 --phase "Phase A" --protocol group_cv --cohort active'
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# OPTION C: Run Primary Core Experiment for Week 12\n",
                '!python colab/oulad_experiments/run_job.py --checkpoint week_12 --phase "Phase A" --protocol group_cv --cohort active'
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 5. Inspect Experiment Results & Summary Table"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import json\n",
                "import pandas as pd\n",
                "\n",
                'registry_path = Path("artifacts/experiments/experiment_registry.json")\n',
                "if registry_path.exists():\n",
                '    with open(registry_path, "r") as f:\n',
                "        data = json.load(f)\n",
                "    df_res = pd.DataFrame(list(data.values()))\n",
                '    print(f"Total Completed Experiments: {len(df_res)}")\n',
                "    cols_to_show = [\n",
                '        "checkpoint", "feature_set", "model_name",\n',
                '        "mean_pr_auc", "std_pr_auc", "mean_roc_auc",\n',
                '        "mean_brier_calibrated", "mean_recall", "mean_precision", "mean_threshold"\n',
                "    ]\n",
                '    display(df_res[cols_to_show].sort_values(by=["checkpoint", "mean_pr_auc"], ascending=[True, False]))\n',
                "else:\n",
                '    print("No experiment results found yet.")'
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 6. Package & Download Artifacts"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Create a downloadable zip archive of the results\n",
                "!zip -r -q oulad_experiment_results.zip artifacts/experiments/\n",
                'print("Created oulad_experiment_results.zip. Downloading to local machine...")\n',
                "\n",
                "from google.colab import files\n",
                'files.download("oulad_experiment_results.zip")'
            ]
        }
    ],
    "metadata": {
        "accelerator": "GPU",
        "colab": {
            "provenance": []
        },
        "kernelspec": {
            "display_name": "Python 3",
            "name": "python3"
        },
        "language_info": {
            "name": "python"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 0
}

with open("colab/oulad_experiments/colab_experiment.ipynb", "w") as f:
    json.dump(notebook, f, indent=2)

print("colab/oulad_experiments/colab_experiment.ipynb written successfully.")

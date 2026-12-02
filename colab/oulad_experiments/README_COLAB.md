# Google Colab T4 Execution Guide: OULAD Longitudinal Early-Warning Experiments

**Author:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Governing Research Document:** `docs/EXPERIMENT_PROTOCOL.md` (Frozen October 7, 2026)  
**Execution Target:** Google Colab with T4 GPU runtime (or local CPU fallback)

---

## 1. Quick Start Workflow

1. Open [Google Colab](https://colab.research.google.com/).
2. Select **File -> Open Notebook -> Upload** and select `colab/oulad_experiments/colab_experiment.ipynb`.
3. In the top-right menu, select **Change Runtime Type** -> Choose **T4 GPU** -> Click **Save**.
4. In the Colab file browser (left folder icon), upload `oulad_experiments_colab.zip`.
5. Run the notebook cells sequentially!

---

## 2. Command-Line Job Runner & Sharding Syntax

The experiments are driven by `colab/oulad_experiments/run_job.py`. You can run the whole suite or shard across multiple parallel Colab instances.

### Option A: Checkpoint Sharding (Recommended for 3 parallel T4 sessions)

**Colab Session 1 (Week 4 Focus):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint week_4 --phase "Phase A" --protocol group_cv --cohort active
```

**Colab Session 2 (Week 8 Focus):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint week_8 --phase "Phase A" --protocol group_cv --cohort active
```

**Colab Session 3 (Week 12 Focus):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint week_12 --phase "Phase A" --protocol group_cv --cohort active
```

### Option B: Model-Specific Sharding

**Fast Baseline Shard (Logistic Regression & Random Forest):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint all --model logistic_regression --protocol group_cv --cohort active
python colab/oulad_experiments/run_job.py --checkpoint all --model random_forest --protocol group_cv --cohort active
```

**Gradient Boosting Shard (XGBoost & LightGBM on GPU):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint all --model xgboost --protocol group_cv --cohort active
python colab/oulad_experiments/run_job.py --checkpoint all --model lightgbm --protocol group_cv --cohort active
```

### Option C: Sensitivity & Generalization Benchmarks

**Phase B (Persistent Cohort Sensitivity, N=25,724):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint all --phase "Phase B" --protocol group_cv --cohort persistent
```

**Phase C (Presentation Holdout: 2013 Train -> 2014 Test):**
```bash
python colab/oulad_experiments/run_job.py --checkpoint all --phase "Phase C" --protocol presentation_holdout --cohort active
```

---

## 3. Resumability & Disconnect Protection

Colab runtimes may disconnect due to inactivity or timeout limits:
- The runner writes completed experiment artifacts atomically.
- Before executing any experiment, it checks `artifacts/experiments/.../experiment_result.json`.
- If an experiment has already finished, it **skips training automatically** and moves to the next.
- To re-run a corrupted or failed cell, pass `--force`.

---

## 4. Auditable Artifact Outputs

Every completed experiment produces auditable data saved in:
`artifacts/experiments/<protocol>/<cohort>/<checkpoint>/<feature_set>/<model_name>/`

Files produced:
1. `experiment_result.json`: Complete configuration, hardware specs, aggregate metrics, and subgroup fairness summary.
2. `test_predictions.parquet` & `test_predictions.csv`: Out-of-fold outer test predictions with student ID, true label, raw probability, and calibrated probability.
3. `calibration_and_threshold_curves.json`: Numerical binned calibration curve and cost-sensitive threshold grid search points.
4. `artifacts/experiments/experiment_registry.json`: Master append-only experiment log.

---

## 5. Merging Results from Multiple Colab Sessions

If you run Week 4 on one machine, Week 8 on another, and Week 12 on a third:
1. Download `oulad_experiment_results.zip` from each Colab session.
2. Unzip all archives into your local `artifacts/experiments/` directory.
3. The folder hierarchy is non-conflicting; files will merge seamlessly into a single unified directory.
4. The master `experiment_registry.json` will combine all completed runs.

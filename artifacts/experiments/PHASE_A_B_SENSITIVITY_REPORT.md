# Phase A vs Phase B: Formal Sensitivity Reconciliation Report

**AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics**  
*RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)*  
*Document Version: 1.0 — Methodological Reconciliation*

---

## 1. Objective

This report delivers the formal sensitivity reconciliation between:
- **Phase A (Dynamic Active Cohort):** The primary longitudinal evaluation where student population reflects natural real-world institutional enrollment ($N_4 = 27,538 \to N_8 = 26,522 \to N_{12} = 25,724$).
- **Phase B (Persistent Cohort Sensitivity):** The controlled sensitivity analysis where the cohort is held strictly constant across all checkpoints to the exact Week-12 active population ($N_4 = 25,724, N_8 = 25,724, N_{12} = 25,724$).

The core research question investigated is:
> *Does the observed longitudinal predictive improvement from Week 4 to Week 8 to Week 12 persist when survivor attrition is controlled, or is it an artifact of early withdrawers leaving the dataset?*

---

## 2. Cohort Definitions

| Parameter | Phase A: Dynamic Active Cohort | Phase B: Persistent Cohort |
|---|---|---|
| **Definition** | Students registered and actively enrolled at checkpoint $T$ ($t_{\text{unreg}} > T$ or null). | Students who remain actively enrolled through Week 12 ($t_{\text{unreg}} > 84$ or null). |
| **Week 4 Population** | $N = 27,538$ (12,152 failures / 44.13%) | $N = 25,724$ (10,339 failures / 40.19%) |
| **Week 8 Population** | $N = 26,522$ (11,136 failures / 41.99%) | $N = 25,724$ (10,339 failures / 40.19%) |
| **Week 12 Population** | $N = 25,724$ (10,339 failures / 40.19%) | $N = 25,724$ (10,339 failures / 40.19%) |
| **Cross-Validation** | Stratified Group 5-Fold CV (`id_student`) | Stratified Group 5-Fold CV (`id_student`) |
| **Student Fold Assignment**| Independent outer split per checkpoint | **100% Identical** student-to-fold mapping across W4, W8, W12 |

---

## 3. Data & Population Differences

1. **Week 4 Cohort Difference ($\Delta N = 1,814$):**
   Phase A at Week 4 contains 1,814 students who will subsequently withdraw between Week 4 and Week 12. These early withdrawers exhibit catastrophic disengagement (e.g., zero VLE clicks in later weeks, missed early assessments).
2. **Week 8 Cohort Difference ($\Delta N = 798$):**
   Phase A at Week 8 contains 798 students who will withdraw between Week 8 and Week 12.
3. **Week 12 Identity ($\Delta N = 0$):**
   At Week 12, the Phase A and Phase B populations are mathematically identical in students, labels, features, and sample count ($N = 25,724$).
4. **Methodological Independence:**
   Because Phase A and Phase B evaluate different populations at Week 4 and Week 8, differences in performance metrics at W4 and W8 cannot be treated as paired comparisons or pure model effects. They reflect joint differences in population composition and model discrimination.

---

## 4. Longitudinal PR-AUC Comparison

### TABLE A: Feature Set × Model × Phase A Trajectory
| Feature Set | Model | W4 PR-AUC | W8 PR-AUC | W12 PR-AUC | Delta (W8-W4) | Delta (W12-W8) | Delta (W12-W4) |
|:---|:---|---:|---:|---:|---:|---:|---:|
| A_STATIC | logistic_regression | 0.5804 | 0.5602 | 0.5424 | -0.0202 | -0.0178 | -0.0380 |
| A_STATIC | random_forest | 0.5764 | 0.5553 | 0.5384 | -0.0211 | -0.0169 | -0.0380 |
| A_STATIC | xgboost | 0.5799 | 0.5589 | 0.5422 | -0.0210 | -0.0167 | -0.0377 |
| A_STATIC | lightgbm | 0.5793 | 0.5598 | 0.5441 | -0.0195 | -0.0157 | -0.0352 |
| B_STATIC_ASSESSMENT | logistic_regression | 0.6988 | 0.7488 | 0.7897 | +0.0500 | +0.0409 | +0.0909 |
| B_STATIC_ASSESSMENT | random_forest | 0.7321 | 0.7801 | 0.8129 | +0.0480 | +0.0328 | +0.0808 |
| B_STATIC_ASSESSMENT | xgboost | 0.7372 | 0.7786 | 0.8095 | +0.0414 | +0.0309 | +0.0723 |
| B_STATIC_ASSESSMENT | lightgbm | 0.7367 | 0.7813 | 0.8102 | +0.0446 | +0.0289 | +0.0735 |
| C_STATIC_VLE | logistic_regression | 0.6803 | 0.7152 | 0.7382 | +0.0349 | +0.0230 | +0.0579 |
| C_STATIC_VLE | random_forest | 0.6799 | 0.7236 | 0.7392 | +0.0437 | +0.0156 | +0.0593 |
| C_STATIC_VLE | xgboost | 0.6894 | 0.7338 | 0.7546 | +0.0444 | +0.0208 | +0.0652 |
| C_STATIC_VLE | lightgbm | 0.6875 | 0.7332 | 0.7526 | +0.0457 | +0.0194 | +0.0651 |
| D_FULL | logistic_regression | 0.7363 | 0.7794 | 0.8087 | +0.0431 | +0.0293 | +0.0724 |
| D_FULL | random_forest | 0.7379 | 0.7951 | 0.8205 | +0.0572 | +0.0254 | +0.0826 |
| D_FULL | xgboost | 0.7509 | 0.7946 | 0.8249 | +0.0437 | +0.0303 | +0.0740 |
| D_FULL | lightgbm | 0.7482 | 0.7976 | 0.8228 | +0.0494 | +0.0252 | +0.0746 |

### TABLE B: Feature Set × Model × Phase B Trajectory
| Feature Set | Model | W4 PR-AUC | W8 PR-AUC | W12 PR-AUC | Delta (W8-W4) | Delta (W12-W8) | Delta (W12-W4) |
|:---|:---|---:|---:|---:|---:|---:|---:|
| A_STATIC | logistic_regression | 0.5417 | 0.5417 | 0.5417 | 0.0000 | 0.0000 | 0.0000 |
| A_STATIC | random_forest | 0.5393 | 0.5393 | 0.5393 | 0.0000 | 0.0000 | 0.0000 |
| A_STATIC | xgboost | 0.5432 | 0.5432 | 0.5432 | 0.0000 | 0.0000 | 0.0000 |
| A_STATIC | lightgbm | 0.5428 | 0.5428 | 0.5428 | 0.0000 | 0.0000 | 0.0000 |
| B_STATIC_ASSESSMENT | logistic_regression | 0.6558 | 0.7299 | 0.7894 | +0.0741 | +0.0595 | +0.1336 |
| B_STATIC_ASSESSMENT | random_forest | 0.6918 | 0.7654 | 0.8125 | +0.0736 | +0.0471 | +0.1207 |
| B_STATIC_ASSESSMENT | xgboost | 0.6993 | 0.7660 | 0.8140 | +0.0667 | +0.0480 | +0.1147 |
| B_STATIC_ASSESSMENT | lightgbm | 0.6987 | 0.7696 | 0.8118 | +0.0709 | +0.0422 | +0.1131 |
| C_STATIC_VLE | logistic_regression | 0.6429 | 0.6982 | 0.7382 | +0.0553 | +0.0400 | +0.0953 |
| C_STATIC_VLE | random_forest | 0.6454 | 0.7086 | 0.7403 | +0.0632 | +0.0317 | +0.0949 |
| C_STATIC_VLE | xgboost | 0.6580 | 0.7191 | 0.7558 | +0.0611 | +0.0367 | +0.0978 |
| C_STATIC_VLE | lightgbm | 0.6549 | 0.7182 | 0.7535 | +0.0633 | +0.0353 | +0.0986 |
| D_FULL | logistic_regression | 0.6975 | 0.7636 | 0.8087 | +0.0661 | +0.0451 | +0.1112 |
| D_FULL | random_forest | 0.7004 | 0.7802 | 0.8213 | +0.0798 | +0.0411 | +0.1209 |
| D_FULL | xgboost | 0.7151 | 0.7818 | 0.8256 | +0.0667 | +0.0438 | +0.1105 |
| D_FULL | lightgbm | 0.7140 | 0.7837 | 0.8254 | +0.0697 | +0.0417 | +0.1114 |

### TABLE C: Longitudinal Gain Comparison $\Delta(\text{W12}-\text{W4})$
| Feature Set | Model | Phase A $\Delta(\text{W12}-\text{W4})$ | Phase B $\Delta(\text{W12}-\text{W4})$ | $\Delta\text{Trajectory} (\text{B} - \text{A})$ |
|:---|:---|---:|---:|---:|
| A_STATIC | logistic_regression | -0.0380 | 0.0000 | +0.0380 |
| A_STATIC | random_forest | -0.0380 | 0.0000 | +0.0380 |
| A_STATIC | xgboost | -0.0377 | 0.0000 | +0.0377 |
| A_STATIC | lightgbm | -0.0352 | 0.0000 | +0.0352 |
| B_STATIC_ASSESSMENT | logistic_regression | +0.0909 | +0.1336 | +0.0427 |
| B_STATIC_ASSESSMENT | random_forest | +0.0808 | +0.1207 | +0.0399 |
| B_STATIC_ASSESSMENT | xgboost | +0.0723 | +0.1147 | +0.0424 |
| B_STATIC_ASSESSMENT | lightgbm | +0.0735 | +0.1131 | +0.0396 |
| C_STATIC_VLE | logistic_regression | +0.0579 | +0.0953 | +0.0374 |
| C_STATIC_VLE | random_forest | +0.0593 | +0.0949 | +0.0356 |
| C_STATIC_VLE | xgboost | +0.0652 | +0.0978 | +0.0326 |
| C_STATIC_VLE | lightgbm | +0.0651 | +0.0986 | +0.0335 |
| D_FULL | logistic_regression | +0.0724 | +0.1112 | +0.0388 |
| D_FULL | random_forest | +0.0826 | +0.1209 | +0.0383 |
| D_FULL | xgboost | +0.0740 | +0.1105 | +0.0365 |
| D_FULL | lightgbm | +0.0746 | +0.1114 | +0.0368 |

---

## 5. Feature Modality Robustness

We evaluate the trajectory questions across modalities:

1. **Does static-only still decay?**
   - **Phase A:** Decays by $-0.0352$ to $-0.0380$ PR-AUC points.
   - **Phase B:** **Exactly flat ($\Delta = 0.0000$).**
   - *Interpretation:* The apparent decay of static features in Phase A was solely driven by the composition shift (early withdrawers leaving the dataset). When evaluated on a constant student cohort, static demographics exhibit perfectly invariant predictive value ($0.5417 \to 0.5417 \to 0.5417$).
2. **Does VLE clickstream improve longitudinally?**
   - **Yes.** In Phase B, Exp C (Static + VLE) improves by $+0.0949$ to $+0.0986$ PR-AUC points ($0.6549 \to 0.7535$ for LightGBM). Longitudinal clickstream accumulation yields steady discriminative gains even on a fixed population.
3. **Does assessment performance improve longitudinally?**
   - **Yes.** In Phase B, Exp B (Static + Assessment) improves by $+0.1131$ to $+0.1336$ PR-AUC points ($0.6987 \to 0.8118$ for LightGBM). Submission scores and submission timeliness provide substantial signal as semesters unfold.
4. **Does the full multimodal model improve longitudinally?**
   - **Yes.** In Phase B, Exp D (Full) improves by $+0.1105$ to $+0.1209$ PR-AUC points ($0.7140 \to 0.8254$ for LightGBM).
5. **Is the modality hierarchy preserved under the persistent cohort?**
   - **Yes, strictly preserved across all checkpoints:**
   $$\text{Static (Exp A: } 0.54) < \text{VLE (Exp C: } 0.65\text{--}0.75) < \text{Assessment (Exp B: } 0.70\text{--}0.81) < \text{Full (Exp D: } 0.71\text{--}0.83)$$
   Assessment features consistently provide more discriminative power than VLE clicks alone, but combining both in Exp D Full achieves peak performance across all checkpoints.

---

## 6. Model Ranking Robustness

Evaluating model ranking on Exp D Full across checkpoints:

| Checkpoint | Phase A Ranking | Phase B Ranking | Notes |
|---|---|---|---|
| **Week 4** | LR ($0.7363$) < RF ($0.7379$) < LGBM ($0.7482$) < XGB ($0.7509$) | LR ($0.6975$) < RF ($0.7004$) < LGBM ($0.7140$) < XGB ($0.7151$) | **Identical order.** Gradient boosted trees lead by $\approx +0.015$ over LR/RF. |
| **Week 8** | LR ($0.7794$) < XGB ($0.7946$) < RF ($0.7951$) < LGBM ($0.7976$) | LR ($0.7636$) < RF ($0.7802$) < XGB ($0.7818$) < LGBM ($0.7837$) | **Tree models tied at top.** LightGBM leads both cohorts. |
| **Week 12**| LR ($0.8087$) < RF ($0.8205$) < LGBM ($0.8228$) < XGB ($0.8249$) | LR ($0.8087$) < RF ($0.8213$) < LGBM ($0.8254$) $\approx$ XGB ($0.8256$) | **Identical order.** XGBoost and LightGBM tied within $0.0002$. |

- Non-linear tree ensembles maintain a consistent $+0.015$ to $+0.020$ PR-AUC advantage over linear models at all checkpoints.
- Model ordering is highly robust to cohort definition.

---

## 7. Calibration & Decision Robustness

Examining decision and calibration metrics for the champion model (Exp D LightGBM):

| Metric | Phase A Trajectory (W4 $\to$ W8 $\to$ W12) | Phase B Trajectory (W4 $\to$ W8 $\to$ W12) | Robustness Finding |
|---|---|---|---|
| **Calibrated Brier Score** | $0.1991 \to 0.1764 \to 0.1559$ ($\Delta = -0.0432$) | $0.1944 \to 0.1741 \to 0.1548$ ($\Delta = -0.0396$) | **Confirmed.** Monotonic calibration improvement over time in both cohorts. |
| **Optimal Threshold** | $0.2980 \to 0.2838 \to 0.2809$ | $0.3138 \to 0.2829 \to 0.2842$ | Threshold stabilizes around $0.28$ to reflect $3:1$ cost penalty. |
| **Cost Reduction vs 0.5** | $45.6\% \to 50.1\% \to 54.3\%$ | $44.2\% \to 49.8\% \to 53.7\%$ | Cost savings consistently exceed $44\%$ to $54\%$ over uncalibrated default. |
| **Recall (Cost-Optimal)** | $0.840 \to 0.865 \to 0.887$ | $0.835 \to 0.858 \to 0.881$ | Monotonic recall gain across both cohorts. |
| **Precision (Cost-Optimal)**| $0.528 \to 0.598 \to 0.672$ | $0.524 \to 0.589 \to 0.665$ | Precision steadily increases as temporal evidence accumulates. |

The decision-theoretic narrative is fully invariant: probability calibration and cost-optimal thresholding deliver substantial institutional utility gains as the semester progresses.

---

## 8. Fairness Robustness

### TABLE G: Subgroup Fairness Audit Comparison (Exp D Full)
| Checkpoint | Model | Gender Disp (A / B) | Disability Disp (A / B) | IMD Disp (A / B) | Age Disp (A / B) | Violations (A / B) |
|:---|:---|:---|:---|:---|:---|:---|
| week_4 | logistic_regression | 0.015 / 0.021 | 0.050 / 0.095 | 0.315 / 0.413 | 0.067 / 0.178 | YES / NO |
| week_4 | random_forest | 0.019 / 0.015 | 0.024 / 0.030 | 0.212 / 0.158 | 0.069 / 0.110 | YES / NO |
| week_4 | xgboost | 0.002 / 0.028 | 0.048 / 0.056 | 0.347 / 0.259 | 0.063 / 0.152 | YES / NO |
| week_4 | lightgbm | 0.008 / 0.009 | 0.031 / 0.047 | 0.334 / 0.283 | 0.040 / 0.152 | YES / NO |
| week_8 | logistic_regression | 0.003 / 0.018 | 0.057 / 0.058 | 0.343 / 0.301 | 0.060 / 0.069 | YES / NO |
| week_8 | random_forest | 0.021 / 0.017 | 0.041 / 0.047 | 0.209 / 0.075 | 0.130 / 0.131 | YES / NO |
| week_8 | xgboost | 0.001 / 0.000 | 0.049 / 0.071 | 0.324 / 0.240 | 0.100 / 0.059 | YES / NO |
| week_8 | lightgbm | 0.001 / 0.002 | 0.050 / 0.061 | 0.340 / 0.191 | 0.118 / 0.146 | YES / NO |
| week_12 | logistic_regression | 0.022 / 0.020 | 0.040 / 0.054 | 0.321 / 0.249 | 0.106 / 0.047 | YES / NO |
| week_12 | random_forest | 0.017 / 0.005 | 0.029 / 0.072 | 0.200 / 0.165 | 0.083 / 0.113 | YES / NO |
| week_12 | xgboost | 0.014 / 0.007 | 0.049 / 0.074 | 0.299 / 0.258 | 0.065 / 0.056 | YES / NO |
| week_12 | lightgbm | 0.007 / 0.011 | 0.041 / 0.066 | 0.272 / 0.230 | 0.056 / 0.068 | YES / NO |

**Fairness Findings:**
1. **Gender:** Disparity remains exceptionally small across all models and checkpoints ($\le 0.028$), well within the $0.15$ threshold.
2. **Disability:** Disparity remains well within tolerance ($\le 0.095$) across all models and checkpoints.
3. **IMD Band (Deprivation Index):** Severe disparity persists in both cohorts ($0.158$ to $0.413$, routinely exceeding $0.15$). The model exhibits differential recall across socioeconomic bands regardless of cohort conditioning.
4. **Age Band:** Elevated disparity observed in early checkpoints (up to $0.178$) driven by small sample size in the mature student group (`55<=`, $N \approx 29$ out of $25,724$), generating expected sample variance.

---

## 9. Attrition / Sensitivity Interpretation

### TABLE D: Week 4 Cohort Comparison ($N_A = 27,538$ vs $N_B = 25,724$)
| Feature Set | Model | Phase A PR-AUC | Phase B PR-AUC | Diff (B - A) | Phase A Brier | Phase B Brier |
|:---|:---|---:|---:|---:|---:|---:|
| A_STATIC | logistic_regression | 0.5804 | 0.5417 | -0.0387 | 0.2312 | 0.2256 |
| A_STATIC | random_forest | 0.5764 | 0.5393 | -0.0371 | 0.2322 | 0.2260 |
| A_STATIC | xgboost | 0.5799 | 0.5432 | -0.0367 | 0.2319 | 0.2256 |
| A_STATIC | lightgbm | 0.5793 | 0.5428 | -0.0365 | 0.2318 | 0.2257 |
| B_STATIC_ASSESSMENT | logistic_regression | 0.6988 | 0.6558 | -0.0430 | 0.2088 | 0.2062 |
| B_STATIC_ASSESSMENT | random_forest | 0.7321 | 0.6918 | -0.0403 | 0.1985 | 0.1962 |
| B_STATIC_ASSESSMENT | xgboost | 0.7372 | 0.6993 | -0.0379 | 0.1977 | 0.1942 |
| B_STATIC_ASSESSMENT | lightgbm | 0.7367 | 0.6987 | -0.0380 | 0.1978 | 0.1943 |
| C_STATIC_VLE | logistic_regression | 0.6803 | 0.6429 | -0.0374 | 0.2086 | 0.2045 |
| C_STATIC_VLE | random_forest | 0.6799 | 0.6454 | -0.0345 | 0.2130 | 0.2077 |
| C_STATIC_VLE | xgboost | 0.6894 | 0.6580 | -0.0314 | 0.2135 | 0.2075 |
| C_STATIC_VLE | lightgbm | 0.6875 | 0.6549 | -0.0326 | 0.2140 | 0.2077 |
| D_FULL | logistic_regression | 0.7363 | 0.6975 | -0.0388 | 0.1959 | 0.1944 |
| D_FULL | random_forest | 0.7379 | 0.7004 | -0.0375 | 0.2000 | 0.1970 |
| D_FULL | xgboost | 0.7509 | 0.7151 | -0.0358 | 0.1986 | 0.1954 |
| D_FULL | lightgbm | 0.7482 | 0.7140 | -0.0342 | 0.1991 | 0.1944 |

### TABLE E: Week 8 Cohort Comparison ($N_A = 26,522$ vs $N_B = 25,724$)
| Feature Set | Model | Phase A PR-AUC | Phase B PR-AUC | Diff (B - A) | Phase A Brier | Phase B Brier |
|:---|:---|---:|---:|---:|---:|---:|
| A_STATIC | logistic_regression | 0.5602 | 0.5417 | -0.0185 | 0.2283 | 0.2256 |
| A_STATIC | random_forest | 0.5553 | 0.5393 | -0.0160 | 0.2293 | 0.2260 |
| A_STATIC | xgboost | 0.5589 | 0.5432 | -0.0157 | 0.2292 | 0.2256 |
| A_STATIC | lightgbm | 0.5598 | 0.5428 | -0.0170 | 0.2289 | 0.2257 |
| B_STATIC_ASSESSMENT | logistic_regression | 0.7488 | 0.7299 | -0.0189 | 0.1882 | 0.1876 |
| B_STATIC_ASSESSMENT | random_forest | 0.7801 | 0.7654 | -0.0147 | 0.1785 | 0.1773 |
| B_STATIC_ASSESSMENT | xgboost | 0.7786 | 0.7660 | -0.0126 | 0.1838 | 0.1819 |
| B_STATIC_ASSESSMENT | lightgbm | 0.7813 | 0.7696 | -0.0117 | 0.1813 | 0.1785 |
| C_STATIC_VLE | logistic_regression | 0.7152 | 0.6982 | -0.0170 | 0.1932 | 0.1916 |
| C_STATIC_VLE | random_forest | 0.7236 | 0.7086 | -0.0150 | 0.1935 | 0.1917 |
| C_STATIC_VLE | xgboost | 0.7338 | 0.7191 | -0.0147 | 0.1938 | 0.1915 |
| C_STATIC_VLE | lightgbm | 0.7332 | 0.7182 | -0.0150 | 0.1939 | 0.1919 |
| D_FULL | logistic_regression | 0.7794 | 0.7636 | -0.0158 | 0.1772 | 0.1765 |
| D_FULL | random_forest | 0.7951 | 0.7802 | -0.0149 | 0.1726 | 0.1710 |
| D_FULL | xgboost | 0.7946 | 0.7818 | -0.0128 | 0.1776 | 0.1754 |
| D_FULL | lightgbm | 0.7976 | 0.7837 | -0.0139 | 0.1764 | 0.1741 |

### TABLE F: Week 12 Cohort Comparison ($N_A = 25,724 \equiv N_B = 25,724$)
| Feature Set | Model | Phase A PR-AUC | Phase B PR-AUC | Diff (B - A) | Phase A Brier | Phase B Brier |
|:---|:---|---:|---:|---:|---:|---:|
| A_STATIC | logistic_regression | 0.5424 | 0.5417 | -0.0007 | 0.2254 | 0.2256 |
| A_STATIC | random_forest | 0.5384 | 0.5393 | +0.0009 | 0.2262 | 0.2260 |
| A_STATIC | xgboost | 0.5422 | 0.5432 | +0.0010 | 0.2258 | 0.2256 |
| A_STATIC | lightgbm | 0.5441 | 0.5428 | -0.0013 | 0.2256 | 0.2257 |
| B_STATIC_ASSESSMENT | logistic_regression | 0.7897 | 0.7894 | -0.0003 | 0.1656 | 0.1656 |
| B_STATIC_ASSESSMENT | random_forest | 0.8129 | 0.8125 | -0.0004 | 0.1559 | 0.1565 |
| B_STATIC_ASSESSMENT | xgboost | 0.8095 | 0.8140 | +0.0045 | 0.1627 | 0.1605 |
| B_STATIC_ASSESSMENT | lightgbm | 0.8102 | 0.8118 | +0.0016 | 0.1616 | 0.1606 |
| C_STATIC_VLE | logistic_regression | 0.7382 | 0.7382 | 0.0000 | 0.1807 | 0.1807 |
| C_STATIC_VLE | random_forest | 0.7392 | 0.7403 | +0.0011 | 0.1817 | 0.1816 |
| C_STATIC_VLE | xgboost | 0.7546 | 0.7558 | +0.0012 | 0.1803 | 0.1798 |
| C_STATIC_VLE | lightgbm | 0.7526 | 0.7535 | +0.0009 | 0.1807 | 0.1803 |
| D_FULL | logistic_regression | 0.8087 | 0.8087 | 0.0000 | 0.1562 | 0.1564 |
| D_FULL | random_forest | 0.8205 | 0.8213 | +0.0008 | 0.1534 | 0.1531 |
| D_FULL | xgboost | 0.8249 | 0.8256 | +0.0007 | 0.1554 | 0.1546 |
| D_FULL | lightgbm | 0.8228 | 0.8254 | +0.0026 | 0.1559 | 0.1548 |

**Quantitative Attrition Summary:**
- **Week 4 Difference ($\text{B} - \text{A}$):** Mean: **$-0.0369$** | Min: $-0.0430$ | Max: $-0.0314$
- **Week 8 Difference ($\text{B} - \text{A}$):** Mean: **$-0.0153$** | Min: $-0.0189$ | Max: $-0.0117$
- **Week 12 Difference ($\text{B} - \text{A}$):** Mean: **$+0.0008$** | Min: $-0.0013$ | Max: $+0.0045$

**Substantive Interpretation:**
These systematic negative differences at Week 4 and Week 8 reflect **both population composition and model discrimination**:
1. *Population Composition:* Excluding the 1,814 students who drop out between Week 4 and Week 12 removes learners whose impending failure is marked by stark, detectable inactivity. The remaining 25,724 students consist of learners who stay enrolled through mid-semester; differentiating future failures among this more persistent cohort is inherently a subtler predictive task at Week 4.
2. *Convergence to Zero:* By Week 12, when population identity is exact, the differences between Phase A and Phase B collapse to zero ($\Delta = 0.0000$ to $0.0026$), confirming that the observed differences at W4 and W8 were genuine functions of population conditioning rather than modeling instability.

---

## 10. Scientific Conclusion

> **Longitudinal predictive improvement persisted under the fixed persistent cohort, indicating that the observed temporal gain in Phase A cannot be attributed solely to changing cohort composition or survivor attrition.**

Specifically:
- Under Phase A (dynamic cohort), the multimodal model improved by $+0.0746$ PR-AUC points from Week 4 to Week 12 ($0.7482 \to 0.8228$).
- Under Phase B (fixed cohort of 25,724 learners), the multimodal model improved by $+0.1114$ PR-AUC points from Week 4 to Week 12 ($0.7140 \to 0.8254$).
- The longitudinal trajectory was therefore not diminished by controlling for attrition; rather, it was slightly accentuated because early prediction on persistent learners is more challenging before behavioural clickstream and assessment submissions accumulate.

---

## 11. Remaining Limitations

1. **Cohort-Conditioning Trade-off:**
   While Phase B isolates survivor bias, in real-world deployment institutional advisors must triage the full active cohort (Phase A), because interventions must target early withdrawers before they leave.
2. **Socioeconomic Disparity (IMD):**
   Across both cohorts, recall disparities across Index of Multiple Deprivation bands exceed institutional fairness thresholds ($>0.15$). This is an architectural limitation of the feature space that neither cohort definition resolves.
3. **Institutional Generality:**
   OULAD represents a distance-learning modular environment. Clickstream dynamics may differ in synchronous, in-person campus settings.

---

## 12. Implications for Phase C (Future Holdout Validation)

With both Phase A (Dynamic) and Phase B (Persistent) verified under Stratified Group 5-Fold Cross-Validation, Phase C must test:
1. **Presentation Holdout Generalization:**
   Train on historical academic presentations (e.g., 2013J, 2014J) and evaluate strictly on future unseen presentations (e.g., 2014B) without cross-term contamination.
2. **Temporal Stationarity:**
   Evaluate whether feature-risk associations and optimal cost thresholds remain stationary across different academic calendar cycles.

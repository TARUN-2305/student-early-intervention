# OULAD Phase A Primary Results: Master Tables (5-Fold Stratified Group CV)

**Evaluation Protocol:** Dynamic Active Cohort, Stratified GroupKFold (K=5) grouped by `id_student`.

**Decision Policy:** Cost-sensitive ratio C_FN:C_FP = 3.0:1.0, threshold optimized out-of-fold.

**Calibration:** Post-hoc Isotonic Regression (CalibratedClassifierCV with cv=3 on inner training folds).

---

## Checkpoint: WEEK_4 (T = 28 days)

| Feature Set             | Model               |   PR-AUC |   Std PR |   ROC-AUC |   Cal Brier |    ECE |   Recall |   Precision |     F2 |   Threshold |   Cost Red % | Fairness Viol   |
|:------------------------|:--------------------|---------:|---------:|----------:|------------:|-------:|---------:|------------:|-------:|------------:|-------------:|:----------------|
| exp_a_static            | logistic_regression |   0.5804 |   0.0157 |    0.6442 |      0.2312 | 0.0094 |   0.9818 |      0.4486 | 0.7932 |      0.2445 |        38.39 | True            |
| exp_a_static            | random_forest       |   0.5764 |   0.0155 |    0.6403 |      0.2322 | 0.0183 |   0.8832 |      0.4765 | 0.7544 |      0.3391 |        39.04 | True            |
| exp_a_static            | xgboost             |   0.5799 |   0.0143 |    0.6446 |      0.2319 | 0.0265 |   0.9012 |      0.4732 | 0.7631 |      0.3409 |        41    | True            |
| exp_a_static            | lightgbm            |   0.5793 |   0.0146 |    0.6449 |      0.2318 | 0.0237 |   0.9086 |      0.4726 | 0.767  |      0.3373 |        40.8  | True            |
| exp_b_static_assessment | logistic_regression |   0.6988 |   0.0051 |    0.7324 |      0.2088 | 0.0443 |   0.9031 |      0.5017 | 0.7782 |      0.29   |        32.71 | True            |
| exp_b_static_assessment | random_forest       |   0.7321 |   0.004  |    0.7537 |      0.1985 | 0.0386 |   0.878  |      0.5281 | 0.7751 |      0.2955 |        39.01 | True            |
| exp_b_static_assessment | xgboost             |   0.7372 |   0.0036 |    0.7586 |      0.1977 | 0.0483 |   0.8527 |      0.5462 | 0.7665 |      0.3355 |        35.47 | True            |
| exp_b_static_assessment | lightgbm            |   0.7367 |   0.0038 |    0.7571 |      0.1978 | 0.0493 |   0.8925 |      0.5233 | 0.7821 |      0.3173 |        37.03 | True            |
| exp_c_static_vle        | logistic_regression |   0.6803 |   0.0087 |    0.7264 |      0.2086 | 0.0189 |   0.9304 |      0.4925 | 0.7899 |      0.2555 |        31.84 | True            |
| exp_c_static_vle        | random_forest       |   0.6799 |   0.007  |    0.7241 |      0.213  | 0.0549 |   0.8275 |      0.5454 | 0.7498 |      0.3627 |        38.51 | True            |
| exp_c_static_vle        | xgboost             |   0.6894 |   0.005  |    0.7343 |      0.2135 | 0.0723 |   0.848  |      0.5414 | 0.7614 |      0.3591 |        40.72 | True            |
| exp_c_static_vle        | lightgbm            |   0.6875 |   0.0051 |    0.7317 |      0.214  | 0.0708 |   0.8669 |      0.5282 | 0.768  |      0.3518 |        41.23 | True            |
| exp_d_full              | logistic_regression |   0.7363 |   0.0065 |    0.7644 |      0.1959 | 0.0402 |   0.9021 |      0.526  | 0.7891 |      0.29   |        30.26 | True            |
| exp_d_full              | random_forest       |   0.7379 |   0.0081 |    0.7678 |      0.2    | 0.0626 |   0.8144 |      0.5841 | 0.7548 |      0.3555 |        33.44 | True            |
| exp_d_full              | xgboost             |   0.7509 |   0.0072 |    0.7773 |      0.1986 | 0.0741 |   0.8405 |      0.575  | 0.7693 |      0.3573 |        34.49 | True            |
| exp_d_full              | lightgbm            |   0.7482 |   0.0076 |    0.7759 |      0.1991 | 0.0748 |   0.8556 |      0.5667 | 0.7762 |      0.35   |        34.62 | True            |

---

## Checkpoint: WEEK_8 (T = 56 days)

| Feature Set             | Model               |   PR-AUC |   Std PR |   ROC-AUC |   Cal Brier |    ECE |   Recall |   Precision |     F2 |   Threshold |   Cost Red % | Fairness Viol   |
|:------------------------|:--------------------|---------:|---------:|----------:|------------:|-------:|---------:|------------:|-------:|------------:|-------------:|:----------------|
| exp_a_static            | logistic_regression |   0.5602 |   0.0177 |    0.645  |      0.2283 | 0.0074 |   0.9651 |      0.433  | 0.7746 |      0.2555 |        37.78 | True            |
| exp_a_static            | random_forest       |   0.5553 |   0.0162 |    0.6418 |      0.2293 | 0.0177 |   0.8672 |      0.4609 | 0.737  |      0.3245 |        39.25 | True            |
| exp_a_static            | xgboost             |   0.5589 |   0.0147 |    0.6443 |      0.2292 | 0.0238 |   0.8974 |      0.4526 | 0.7496 |      0.3209 |        40.82 | True            |
| exp_a_static            | lightgbm            |   0.5598 |   0.0173 |    0.6451 |      0.2289 | 0.0233 |   0.893  |      0.4527 | 0.7474 |      0.3191 |        40.2  | True            |
| exp_b_static_assessment | logistic_regression |   0.7488 |   0.0075 |    0.786  |      0.1882 | 0.0657 |   0.8639 |      0.5458 | 0.7737 |      0.2845 |        37.85 | True            |
| exp_b_static_assessment | random_forest       |   0.7801 |   0.0072 |    0.8081 |      0.1785 | 0.0536 |   0.8246 |      0.5959 | 0.7657 |      0.2864 |        39.33 | True            |
| exp_b_static_assessment | xgboost             |   0.7786 |   0.0064 |    0.8092 |      0.1838 | 0.0813 |   0.8394 |      0.593  | 0.7749 |      0.3136 |        45.06 | True            |
| exp_b_static_assessment | lightgbm            |   0.7813 |   0.0071 |    0.8108 |      0.1813 | 0.0747 |   0.8395 |      0.5904 | 0.774  |      0.3027 |        38.32 | True            |
| exp_c_static_vle        | logistic_regression |   0.7152 |   0.0093 |    0.7593 |      0.1932 | 0.0177 |   0.8915 |      0.5093 | 0.7751 |      0.2664 |        31.54 | True            |
| exp_c_static_vle        | random_forest       |   0.7236 |   0.0034 |    0.761  |      0.1935 | 0.0329 |   0.8193 |      0.5494 | 0.7458 |      0.33   |        34.6  | True            |
| exp_c_static_vle        | xgboost             |   0.7338 |   0.0046 |    0.7698 |      0.1938 | 0.062  |   0.8328 |      0.5511 | 0.7555 |      0.3355 |        38.96 | True            |
| exp_c_static_vle        | lightgbm            |   0.7332 |   0.0058 |    0.7689 |      0.1939 | 0.0606 |   0.8314 |      0.5516 | 0.7547 |      0.3391 |        38.34 | True            |
| exp_d_full              | logistic_regression |   0.7794 |   0.0083 |    0.8083 |      0.1772 | 0.0525 |   0.8884 |      0.5444 | 0.7886 |      0.2664 |        31.75 | True            |
| exp_d_full              | random_forest       |   0.7951 |   0.0063 |    0.8181 |      0.1726 | 0.0543 |   0.8283 |      0.6042 | 0.7709 |      0.3173 |        34.08 | True            |
| exp_d_full              | xgboost             |   0.7946 |   0.0075 |    0.8199 |      0.1776 | 0.0828 |   0.8477 |      0.5923 | 0.7801 |      0.33   |        40.6  | True            |
| exp_d_full              | lightgbm            |   0.7976 |   0.0076 |    0.8204 |      0.1764 | 0.0784 |   0.8498 |      0.5877 | 0.7801 |      0.3264 |        37.15 | True            |

---

## Checkpoint: WEEK_12 (T = 84 days)

| Feature Set             | Model               |   PR-AUC |   Std PR |   ROC-AUC |   Cal Brier |    ECE |   Recall |   Precision |     F2 |   Threshold |   Cost Red % | Fairness Viol   |
|:------------------------|:--------------------|---------:|---------:|----------:|------------:|-------:|---------:|------------:|-------:|------------:|-------------:|:----------------|
| exp_a_static            | logistic_regression |   0.5424 |   0.0191 |    0.6457 |      0.2254 | 0.0078 |   0.9471 |      0.4204 | 0.7572 |      0.2555 |        37.33 | True            |
| exp_a_static            | random_forest       |   0.5384 |   0.0184 |    0.6427 |      0.2262 | 0.0128 |   0.8392 |      0.4486 | 0.7146 |      0.3136 |        37.8  | True            |
| exp_a_static            | xgboost             |   0.5422 |   0.0178 |    0.6467 |      0.2258 | 0.0234 |   0.8615 |      0.4447 | 0.7255 |      0.3136 |        39.63 | True            |
| exp_a_static            | lightgbm            |   0.5441 |   0.0173 |    0.647  |      0.2256 | 0.0214 |   0.866  |      0.4437 | 0.7274 |      0.31   |        38.82 | True            |
| exp_b_static_assessment | logistic_regression |   0.7897 |   0.0028 |    0.8191 |      0.1656 | 0.0392 |   0.8575 |      0.5579 | 0.7743 |      0.2409 |        32.64 | True            |
| exp_b_static_assessment | random_forest       |   0.8129 |   0.0032 |    0.8386 |      0.1559 | 0.0311 |   0.8166 |      0.6195 | 0.7677 |      0.2591 |        28.49 | True            |
| exp_b_static_assessment | xgboost             |   0.8095 |   0.0049 |    0.8356 |      0.1627 | 0.0637 |   0.8417 |      0.5948 | 0.7768 |      0.2791 |        40.82 | True            |
| exp_b_static_assessment | lightgbm            |   0.8102 |   0.005  |    0.8363 |      0.1616 | 0.0606 |   0.8464 |      0.5943 | 0.7797 |      0.2718 |        39.55 | True            |
| exp_c_static_vle        | logistic_regression |   0.7382 |   0.0058 |    0.7799 |      0.1807 | 0.0124 |   0.8774 |      0.5103 | 0.767  |      0.2482 |        30.45 | True            |
| exp_c_static_vle        | random_forest       |   0.7392 |   0.0022 |    0.7812 |      0.1817 | 0.0269 |   0.7789 |      0.5719 | 0.7262 |      0.3245 |        33.17 | True            |
| exp_c_static_vle        | xgboost             |   0.7546 |   0.0057 |    0.7921 |      0.1803 | 0.0512 |   0.8269 |      0.5553 | 0.7531 |      0.3045 |        39.64 | True            |
| exp_c_static_vle        | lightgbm            |   0.7526 |   0.0054 |    0.7901 |      0.1807 | 0.0489 |   0.8317 |      0.5514 | 0.7549 |      0.3064 |        40.13 | True            |
| exp_d_full              | logistic_regression |   0.8087 |   0.004  |    0.8367 |      0.1562 | 0.0217 |   0.8806 |      0.5683 | 0.7933 |      0.2464 |        28.89 | True            |
| exp_d_full              | random_forest       |   0.8205 |   0.002  |    0.8446 |      0.1534 | 0.0311 |   0.8125 |      0.6353 | 0.7695 |      0.2973 |        28.57 | True            |
| exp_d_full              | xgboost             |   0.8249 |   0.0061 |    0.8482 |      0.1554 | 0.0554 |   0.8354 |      0.6216 | 0.7815 |      0.2973 |        39.21 | True            |
| exp_d_full              | lightgbm            |   0.8228 |   0.0059 |    0.8468 |      0.1559 | 0.0544 |   0.8371 |      0.6193 | 0.782  |      0.2991 |        39.11 | True            |

---


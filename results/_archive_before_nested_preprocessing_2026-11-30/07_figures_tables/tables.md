## table_sample

| Section | Item | Value |
|---|---|---|
| Students | n | 421 |
| Sex | Girls | 211 (50.1%) |
| Sex | Boys | 210 (49.9%) |
| Ethnic group | Akha | 118 (28.0%) |
| Ethnic group | Yunnanese Chinese | 97 (23.0%) |
| Ethnic group | Lahu | 95 (22.6%) |
| Ethnic group | Tai Yai | 65 (15.4%) |
| Ethnic group | Other | 46 (10.9%) |
| School size | Large | 217 (51.5%) |
| School size | Medium | 178 (42.3%) |
| School size | Small | 26 (6.2%) |
| Post-test | Total score | 55.7 (10.2) |
| Post-test | Remembering | 58.5 (12.8) |
| Post-test | Understanding | 59.8 (12.4) |
| Post-test | Applying | 57.3 (13.0) |
| Post-test | Analyzing | 54.5 (11.8) |
| Post-test | Evaluating | 48.4 (9.8) |
| Pre-test | Total score | 32.4 (3.8) |
| Pre-test | Remembering | 41.0 (8.0) |
| Pre-test | Understanding | 33.1 (7.3) |
| Pre-test | Applying | 31.6 (7.9) |
| Pre-test | Analyzing | 29.6 (6.9) |
| Pre-test | Evaluating | 26.9 (5.8) |
| Correlation of post-test chapter totals | Chapter 1 - chapter 2 | 0.96 |
| Correlation of post-test chapter totals | Chapter 1 - chapter 3 | 0.91 |
| Correlation of post-test chapter totals | Chapter 1 - chapter 4 | 0.31 |
| Correlation of post-test chapter totals | Chapter 2 - chapter 3 | 0.93 |
| Correlation of post-test chapter totals | Chapter 2 - chapter 4 | 0.28 |
| Correlation of post-test chapter totals | Chapter 3 - chapter 4 | 0.25 |
| Teachers | Responses (of 160 teachers in the 11 schools) | 133 |
| Teachers | Excluded: research team or had seen results | 5 |
| Teachers | Excluded: unsure whether they had seen results | 12 |
| Teachers | Grade 6 mathematics teachers: eligible / complete section 2 | 19 / 12 |
| Teachers | Grade 6 mathematics teachers, incomplete: totals 90–110 / outside 90–110 at one level | 5 / 2 |
| Teachers | Other teachers: eligible / complete section 2 | 97 / 75 |

## table_teacher_weights

| Level | Prior achievement | Sex | Household SES | Housing and travel | Family structure | Ethnicity and language | School |
|---|---|---|---|---|---|---|---|
| Remembering | 33.7 [28.3, 39.2] | 9.2 [6.7, 12.1] | 8.3 [5.8, 10.0] | 7.1 [4.2, 9.2] | 8.3 [5.0, 11.7] | 22.9 [19.2, 27.5] | 10.4 [7.5, 13.3] |
| Understanding | 40.0 [34.2, 45.8] | 6.7 [3.3, 10.8] | 5.8 [3.3, 8.3] | 2.5 [0.0, 5.0] | 9.2 [5.0, 13.3] | 26.7 [22.5, 30.8] | 9.2 [5.8, 11.7] |
| Applying | 43.8 [36.2, 50.8] | 8.3 [5.0, 11.7] | 4.6 [2.1, 7.5] | 2.9 [0.8, 5.4] | 4.2 [0.8, 8.3] | 23.8 [16.7, 30.8] | 12.5 [8.3, 16.7] |
| Analyzing | 37.5 [28.3, 45.0] | 7.1 [3.8, 10.8] | 9.2 [3.3, 17.5] | 2.5 [0.0, 5.0] | 5.0 [1.7, 9.2] | 25.8 [20.8, 30.0] | 12.9 [9.6, 16.2] |
| Evaluating | 43.3 [37.5, 49.2] | 5.4 [2.1, 9.2] | 3.3 [0.8, 5.8] | 2.5 [0.0, 5.0] | 5.8 [1.7, 10.8] | 25.0 [18.3, 30.8] | 14.6 [10.4, 18.8] |
| Total score (mean of levels) | 39.7 [34.6, 44.1] | 7.3 [4.8, 10.4] | 6.2 [3.8, 8.7] | 3.5 [1.3, 5.7] | 6.5 [3.0, 10.2] | 24.8 [20.0, 29.2] | 11.9 [9.2, 14.5] |

## table_model_performance

| Model | RMSE Total score | RMSE Remembering | RMSE Understanding | RMSE Applying | RMSE Analyzing | RMSE Evaluating | MAE total | R2 total | Bias total |
|---|---|---|---|---|---|---|---|---|---|
| B0 training mean | 10.18 (0.63) | 12.78 (0.85) | 12.39 (0.67) | 13.00 (0.74) | 11.79 (0.79) | 9.79 (0.49) | 8.37 | -0.01 | 0.00 |
| B1 prior achievement, EN | 7.10 (0.65) | 9.95 (0.65) | 9.92 (0.69) | 10.07 (0.69) | 9.41 (0.71) | 8.12 (0.50) | 5.57 | 0.50 | 0.00 |
| M1 all factors, EN | 6.02 (0.53) | 9.07 (0.69) | 9.36 (0.72) | 9.56 (0.74) | 8.73 (0.59) | 7.61 (0.48) | 4.64 | 0.64 | 0.01 |
| M2-U kNN, reweighted, equal | 7.30 (0.66) | 9.93 (0.86) | 10.41 (0.67) | 10.52 (0.90) | 9.79 (0.60) | 8.23 (0.67) | 5.67 | 0.48 | 0.64 |
| M2-T kNN, reweighted, teacher | 6.20 (0.50) | 8.99 (0.67) | 9.59 (0.52) | 9.55 (0.59) | 8.93 (0.66) | 7.61 (0.52) | 4.88 | 0.62 | 0.61 |
| M2-G1 kNN, prior achievement only | 7.06 (0.72) | 9.75 (0.77) | 10.42 (0.87) | 10.10 (0.78) | 9.47 (0.77) | 8.09 (0.58) | 5.47 | 0.51 | -0.05 |
| M2-S kNN, elastic-net shares | 6.11 (0.42) | 8.86 (0.71) | 9.65 (0.68) | 9.56 (0.62) | 8.85 (0.67) | 7.62 (0.54) | 4.73 | 0.63 | 0.55 |
| M2-L kNN, weights learned from data | 6.13 (0.46) | 8.88 (0.67) | 9.61 (0.51) | 9.78 (0.67) | 9.01 (0.60) | 7.66 (0.55) | 4.78 | 0.63 | 0.57 |
| M5-U EN, reweighted, equal | 5.96 (0.53) | 9.05 (0.66) | 9.23 (0.66) | 9.43 (0.71) | 8.66 (0.60) | 7.56 (0.50) | 4.59 | 0.65 | 0.01 |
| M5-T EN, reweighted, teacher | 5.94 (0.49) | 8.92 (0.64) | 9.13 (0.62) | 9.34 (0.64) | 8.61 (0.61) | 7.53 (0.49) | 4.58 | 0.65 | -0.02 |
| M3-U EN, augmented, equal | 6.02 (0.53) | 9.08 (0.68) | 9.36 (0.71) | 9.56 (0.74) | 8.73 (0.59) | 7.61 (0.48) | 4.64 | 0.64 | 0.01 |
| M3-T EN, augmented, teacher | 6.01 (0.53) | 9.07 (0.68) | 9.34 (0.71) | 9.54 (0.74) | 8.71 (0.60) | 7.60 (0.48) | 4.63 | 0.64 | 0.02 |
| M4-U EN, rescaled output, equal | 8.89 (0.83) | 11.22 (0.83) | 11.51 (0.68) | 12.03 (1.25) | 11.15 (0.61) | 8.85 (0.46) | 7.02 | 0.23 | 0.00 |
| M4-T EN, rescaled output, teacher | 6.43 (0.54) | 9.38 (0.68) | 9.58 (0.75) | 9.65 (0.81) | 9.07 (0.55) | 7.63 (0.51) | 4.96 | 0.59 | 0.04 |

## table_contrasts

| Contrast (positive = second model better) | Delta RMSE total | % of first model | 95% CI (students) | 95% CI (corrected t) | p (corrected t) | Delta RMSE, five levels | Holm p, five levels |
|---|---|---|---|---|---|---|---|
| M2-U minus M2-T (teacher weights in similarity) | 1.098 | 15.0 | [0.746, 1.472] | [0.624, 1.573] | < .001 | 0.626 to 0.964 | .004 to .012 |
| M2-G1 minus M2-T (prior achievement only versus teachers) | 0.860 | 12.2 | [0.402, 1.353] | [0.203, 1.517] | .012 | 0.480 to 0.826 | .145 to .226 |
| M2-S minus M2-T (elastic-net shares versus teachers) | -0.095 | -1.6 | [-0.293, 0.097] | [-0.346, 0.156] | .444 | -0.124 to 0.062 | 1.000 to 1.000 |
| M2-L minus M2-T (learned weights versus teachers) | -0.076 | -1.2 | [-0.193, 0.047] | [-0.312, 0.161] | .516 | -0.111 to 0.221 | 1.000 to 1.000 |
| M1 minus M5-T (reweighted columns, teacher) | 0.084 | 1.4 | [0.002, 0.168] | [-0.015, 0.183] | .094 | 0.082 to 0.228 | .134 to .350 |
| M5-U minus M5-T (teacher weights in reweighted EN) | 0.021 | 0.4 | [-0.043, 0.089] | [-0.071, 0.114] | .638 | 0.033 to 0.130 | .408 to .760 |
| M1 minus M3-T (synthetic records, teacher) | 0.011 | 0.2 | [0.003, 0.022] | [-0.002, 0.025] | .101 | 0.001 to 0.019 | .759 to .970 |
| M3-U minus M3-T | 0.010 | 0.2 | [0.004, 0.016] | [-0.003, 0.024] | .134 | 0.007 to 0.016 | .572 to .688 |
| M3-T minus M5-T (reweighting versus augmentation, EN) | 0.073 | 1.2 | [-0.006, 0.151] | [-0.028, 0.173] | .150 | 0.067 to 0.214 | .210 to .392 |
| M4-T minus M3-T | 0.419 | 6.5 | [0.215, 0.623] | [0.132, 0.705] | .006 | 0.037 to 0.359 | .072 to .732 |
| M4-U minus M4-T | 2.454 | 27.6 | [2.005, 2.891] | [1.896, 3.012] | < .001 | 1.221 to 2.372 | < .001 to < .001 |
| B1 minus M1 (non-academic groups) | 1.077 | 15.2 | [0.780, 1.388] | [0.690, 1.465] | < .001 | 0.508 to 0.881 | .003 to .013 |
| B0 minus M1 | 4.154 | 40.8 | [3.518, 4.755] | [3.546, 4.762] | < .001 | 2.181 to 3.711 | < .001 to < .001 |

## table_sensitivity

| Scenario | M1 | M2-U | M2-T | M5-T | M3-T | M2-U minus M2-T | M1 minus M5-T | M1 minus M3-T |
|---|---|---|---|---|---|---|---|---|
| Main analysis | 6.02 | 7.30 | 6.20 | 5.94 | 6.01 | 1.10 (p < .001) | 0.084 (p = .094) | 0.011 (p = .101) |
| Weights of other teachers (n = 75) | 6.02 | 7.30 | 6.29 | 5.94 | 6.02 | 1.01 (p < .001) | 0.082 (p = .085) | 0.009 (p = .201) |
| Weights of all teachers (n = 87) | 6.02 | 7.30 | 6.28 | 5.94 | 6.02 | 1.02 (p < .001) | 0.082 (p = .085) | 0.009 (p = .230) |
| Core weights, sums 90-110 rescaled (n = 17) | 6.02 | 7.30 | 6.22 | 5.94 | 6.01 | 1.08 (p < .001) | 0.085 (p = .096) | 0.012 (p = .092) |
| Synthetic record weight 0.25 | 6.02 | 7.30 | 6.20 | 5.94 | 6.02 | 1.10 (p < .001) | 0.084 (p = .094) | 0.008 (p = .081) |
| Synthetic record weight 1.0 | 6.02 | 7.30 | 6.20 | 5.94 | 6.01 | 1.10 (p < .001) | 0.084 (p = .094) | 0.013 (p = .242) |
| XGBoost as downstream learner | 5.55 | 7.30 | 6.20 | – | 5.53 | 1.10 (p < .001) | – | 0.014 (p = .626) |
| Without ethnicity and language | 7.04 | 7.97 | 7.01 | 6.97 | 7.04 | 0.96 (p < .001) | 0.073 (p = .308) | -0.003 (p = .729) |
| 75% of each training fold | 6.15 | 7.43 | 6.31 | 6.00 | 6.14 | 1.12 (p = .001) | 0.148 (p = .319) | 0.010 (p = .329) |
| 50% of each training fold | 6.41 | 7.91 | 6.46 | 6.10 | 6.39 | 1.45 (p < .001) | 0.313 (p = .201) | 0.027 (p = .443) |
| Leave one core teacher out (12 runs, range) | 6.02 | 7.30 | 6.19 to 6.23 | 5.93 to 5.94 | 6.01 to 6.01 | 1.07 to 1.11 | 0.082 to 0.095 | 0.011 to 0.012 |

## table_agreement

| Outcome | Per teacher: median Spearman [range] | Permutation p | Kendall's W (ties) | Core consensus: Spearman / tau-b | Other teachers' consensus: Spearman / tau-b |
|---|---|---|---|---|---|
| Total score | 0.54 [0.38, 0.80] | < .001 | 0.69 | 0.39 / 0.24 | 0.39 / 0.24 |
| Remembering | 0.74 [0.43, 0.95] | < .001 | 0.74 | 0.63 / 0.49 | 0.57 / 0.43 |
| Understanding | 0.39 [0.22, 0.86] | .005 | 0.72 | 0.34 / 0.20 | 0.43 / 0.33 |
| Applying | 0.61 [0.06, 0.90] | < .001 | 0.63 | 0.71 / 0.62 | 0.71 / 0.62 |
| Analyzing | 0.64 [0.08, 0.80] | < .001 | 0.66 | 0.61 / 0.52 | 0.43 / 0.33 |
| Evaluating | 0.52 [0.28, 0.80] | < .001 | 0.67 | 0.43 / 0.33 | 0.39 / 0.24 |

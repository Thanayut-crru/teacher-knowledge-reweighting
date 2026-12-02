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
| M1 all factors, EN | 6.02 (0.53) | 9.07 (0.69) | 9.36 (0.71) | 9.56 (0.74) | 8.73 (0.59) | 7.61 (0.48) | 4.64 | 0.64 | 0.01 |
| M2-U kNN, reweighted, equal | 7.30 (0.66) | 9.93 (0.86) | 10.39 (0.70) | 10.52 (0.90) | 9.73 (0.61) | 8.23 (0.68) | 5.68 | 0.48 | 0.65 |
| M2-T kNN, reweighted, teacher | 6.21 (0.51) | 8.99 (0.67) | 9.59 (0.52) | 9.55 (0.59) | 8.93 (0.68) | 7.61 (0.52) | 4.89 | 0.62 | 0.63 |
| M2-G1 kNN, prior achievement only | 7.07 (0.72) | 9.76 (0.77) | 10.42 (0.87) | 10.09 (0.79) | 9.47 (0.77) | 8.09 (0.58) | 5.47 | 0.51 | -0.04 |
| M2-S kNN, elastic-net shares | 6.11 (0.42) | 8.87 (0.70) | 9.66 (0.69) | 9.56 (0.62) | 8.87 (0.67) | 7.62 (0.54) | 4.74 | 0.63 | 0.54 |
| M2-L kNN, weights learned from data | 6.14 (0.48) | 8.88 (0.66) | 9.59 (0.53) | 9.78 (0.61) | 9.04 (0.62) | 7.65 (0.55) | 4.78 | 0.63 | 0.59 |
| M5-U EN, reweighted, equal | 5.96 (0.53) | 9.06 (0.66) | 9.23 (0.65) | 9.43 (0.71) | 8.65 (0.60) | 7.56 (0.50) | 4.59 | 0.65 | 0.01 |
| M5-T EN, reweighted, teacher | 5.94 (0.49) | 8.93 (0.64) | 9.13 (0.62) | 9.34 (0.64) | 8.61 (0.62) | 7.53 (0.48) | 4.58 | 0.65 | -0.02 |
| M3-U EN, augmented, equal | 6.02 (0.54) | 9.08 (0.68) | 9.36 (0.71) | 9.55 (0.74) | 8.73 (0.59) | 7.61 (0.48) | 4.64 | 0.64 | 0.02 |
| M3-T EN, augmented, teacher | 6.01 (0.54) | 9.07 (0.68) | 9.34 (0.71) | 9.54 (0.74) | 8.71 (0.60) | 7.60 (0.48) | 4.63 | 0.64 | 0.02 |
| M4-U EN, rescaled output, equal | 8.87 (0.82) | 11.23 (0.83) | 11.52 (0.68) | 12.02 (1.25) | 11.15 (0.60) | 8.85 (0.46) | 7.00 | 0.23 | -0.01 |
| M4-T EN, rescaled output, teacher | 6.43 (0.54) | 9.38 (0.68) | 9.58 (0.75) | 9.65 (0.81) | 9.08 (0.55) | 7.63 (0.51) | 4.96 | 0.59 | 0.04 |

## table_contrasts

| Contrast (positive = second model better) | Delta RMSE total | % of first model | 95% CI (students) | 95% CI (corrected t) | p (corrected t) | Delta RMSE, five levels | Holm p, five levels |
|---|---|---|---|---|---|---|---|
| M2-U minus M2-T (teacher weights in similarity) | 1.096 | 15.0 | [0.756, 1.471] | [0.602, 1.589] | < .001 | 0.614 to 0.963 | .004 to .015 |
| M2-G1 minus M2-T (prior achievement only versus teachers) | 0.860 | 12.2 | [0.396, 1.359] | [0.221, 1.498] | .010 | 0.474 to 0.826 | .145 to .214 |
| M2-S minus M2-T (elastic-net shares versus teachers) | -0.093 | -1.5 | [-0.291, 0.106] | [-0.360, 0.174] | .480 | -0.122 to 0.070 | 1.000 to 1.000 |
| M2-L minus M2-T (learned weights versus teachers) | -0.066 | -1.1 | [-0.198, 0.060] | [-0.312, 0.179] | .582 | -0.108 to 0.220 | .775 to 1.000 |
| M1 minus M5-T (reweighted columns, teacher) | 0.082 | 1.4 | [-0.001, 0.165] | [-0.021, 0.185] | .114 | 0.085 to 0.230 | .117 to .360 |
| M5-U minus M5-T (teacher weights in reweighted EN) | 0.020 | 0.3 | [-0.045, 0.087] | [-0.070, 0.109] | .656 | 0.036 to 0.128 | .448 to .747 |
| M1 minus M3-T (synthetic records, teacher) | 0.011 | 0.2 | [0.003, 0.023] | [-0.002, 0.025] | .088 | 0.001 to 0.016 | .864 to 1.000 |
| M3-U minus M3-T | 0.010 | 0.2 | [0.004, 0.016] | [-0.004, 0.024] | .139 | 0.007 to 0.017 | .593 to .731 |
| M3-T minus M5-T (reweighting versus augmentation, EN) | 0.070 | 1.2 | [-0.009, 0.148] | [-0.033, 0.173] | .172 | 0.071 to 0.215 | .171 to .387 |
| M4-T minus M3-T | 0.423 | 6.6 | [0.216, 0.632] | [0.137, 0.710] | .006 | 0.037 to 0.365 | .070 to .733 |
| M4-U minus M4-T | 2.439 | 27.5 | [1.981, 2.876] | [1.906, 2.972] | < .001 | 1.221 to 2.372 | < .001 to < .001 |
| B1 minus M1 (non-academic groups) | 1.080 | 15.2 | [0.781, 1.392] | [0.685, 1.475] | < .001 | 0.507 to 0.877 | .003 to .013 |
| B0 minus M1 | 4.156 | 40.8 | [3.521, 4.757] | [3.543, 4.769] | < .001 | 2.181 to 3.710 | < .001 to < .001 |

## table_sensitivity

| Scenario | M1 | M2-U | M2-T | M5-T | M3-T | M2-U minus M2-T | M1 minus M5-T | M1 minus M3-T |
|---|---|---|---|---|---|---|---|---|
| Main analysis | 6.02 | 7.30 | 6.21 | 5.94 | 6.01 | 1.10 (p < .001) | 0.082 (p = .114) | 0.011 (p = .088) |
| Weights of other teachers (n = 75) | 6.02 | 7.30 | 6.30 | 5.95 | 6.01 | 1.00 (p < .001) | 0.074 (p = .135) | 0.010 (p = .182) |
| Weights of all teachers (n = 87) | 6.02 | 7.30 | 6.28 | 5.95 | 6.01 | 1.02 (p < .001) | 0.075 (p = .140) | 0.009 (p = .220) |
| Core weights, sums 90-110 rescaled (n = 17) | 6.02 | 7.30 | 6.21 | 5.94 | 6.01 | 1.10 (p < .001) | 0.082 (p = .139) | 0.012 (p = .083) |
| Synthetic record weight 0.25 | 6.02 | 7.30 | 6.21 | 5.94 | 6.01 | 1.10 (p < .001) | 0.082 (p = .114) | 0.008 (p = .070) |
| Synthetic record weight 1.0 | 6.02 | 7.30 | 6.21 | 5.94 | 6.01 | 1.10 (p < .001) | 0.082 (p = .114) | 0.014 (p = .231) |
| XGBoost as downstream learner | 5.54 | 7.30 | 6.21 | – | 5.53 | 1.10 (p < .001) | – | 0.013 (p = .648) |
| Without ethnicity and language | 7.04 | 7.96 | 7.03 | 6.97 | 7.05 | 0.93 (p = .001) | 0.073 (p = .269) | -0.002 (p = .772) |
| 75% of each training fold | 6.15 | 7.43 | 6.30 | 6.01 | 6.14 | 1.13 (p = .002) | 0.143 (p = .337) | 0.014 (p = .279) |
| 50% of each training fold | 6.41 | 7.90 | 6.47 | 6.09 | 6.39 | 1.43 (p < .001) | 0.320 (p = .183) | 0.027 (p = .428) |
| Leave one core teacher out (12 runs, range) | 6.02 | 7.30 | 6.17 to 6.22 | 5.93 to 5.94 | 6.01 to 6.01 | 1.08 to 1.14 | 0.078 to 0.092 | 0.011 to 0.013 |

## table_agreement

| Outcome | Per teacher: median Spearman [range] | Permutation p | Kendall's W (ties) | Core consensus: Spearman / tau-b | Other teachers' consensus: Spearman / tau-b |
|---|---|---|---|---|---|
| Total score | 0.54 [0.38, 0.80] | < .001 | 0.69 | 0.39 / 0.24 | 0.39 / 0.24 |
| Remembering | 0.74 [0.43, 0.95] | < .001 | 0.74 | 0.63 / 0.49 | 0.57 / 0.43 |
| Understanding | 0.39 [0.22, 0.86] | .005 | 0.72 | 0.34 / 0.20 | 0.43 / 0.33 |
| Applying | 0.61 [0.06, 0.90] | < .001 | 0.63 | 0.71 / 0.62 | 0.71 / 0.62 |
| Analyzing | 0.64 [0.08, 0.80] | < .001 | 0.66 | 0.61 / 0.52 | 0.43 / 0.33 |
| Evaluating | 0.52 [0.28, 0.80] | < .001 | 0.67 | 0.43 / 0.33 | 0.39 / 0.24 |

# Reweighting or Augmenting? Code, analysis plan, and aggregated results

This repository accompanies the article "Reweighting or Augmenting? Two Routes for Bringing Teacher Knowledge into Data for Predicting Mathematics Achievement" (submitted to *Data*, MDPI). It contains the analysis scripts, the analysis plan with its dated amendments, the aggregated results with run logs and figures, and the teacher survey instrument. The manuscript is not included.

## Contents

| Path | Contents |
|---|---|
| `analysis/` | Analysis scripts, run in numbered order with `python -I`; the usage line at the top of each script gives its inputs and outputs |
| `results/` | Aggregated outputs, one folder per script, and the log of each run (`results/<script>_run.log`) |
| `ANALYSIS_PLAN.md` | Analysis plan and its amendments, with dates and reasons (in Thai) |
| `survey/` | Teacher survey: `Questionnaire_S1.docx` (Thai original with English translation), `survey_form.json` (structure of the Google Form, without responses), and the scripts that extracted the form and built the questionnaire |
| `requirements.txt` | Package versions used for the reported results (Python 3.12.10) |

## Scripts

| Script | Purpose |
|---|---|
| `01_check_item_files.py` | Checks the item-level score sheets against the score workbook; test reliability and agreement between tests |
| `02_build_dataset.py` | Builds the analysis dataset (421 students) and applies the exclusions |
| `03_teacher_weights.py` | Computes the factor-group weights from the teacher survey, with bootstrap and leave-one-out intervals |
| `04_models.py` | Main comparison: 5 × 5 repeated nested cross-validation of all models (B0, B1, M1, M2, M3, M4, M5) |
| `05_sensitivity.py` | Sensitivity analyses (other teacher weight sets, leaving out each teacher, training-set size, and other scenarios) with corrected resampled t-tests |
| `06_explain.py` | Grouped SHAP and permutation importance; agreement between teachers' and model-derived importance |
| `07_figures_tables.py` | Figures and tables |
| `08_weight_null.py` | Teachers' weights compared with random weight vectors |
| `09_label_permutation.py` | Exact permutation test over the 5,040 assignments of the weights to the groups |
| `10_unit_outcomes.py` | The main comparison repeated with the fourth unit test and the first three as separate outcomes |
| `11_route_increment.py` | Increment attributable to the teachers' weights within each route, and the column multipliers of the reweighted elastic net |

## Data not included

Individual-level data are not in this repository. The student data (test scores and background factors) are existing records of 11 schools, used with the written permission of the school directors; they include ethnic origin, which is sensitive personal data under Thailand's Personal Data Protection Act. The teachers' individual survey responses are not public. Files with one row per student or per teacher are listed in `.gitignore`. The scripts read these files, so they cannot be re-run from this repository alone; the aggregated outputs and run logs show what each run produced. The outputs replaced by the corrections recorded in `ANALYSIS_PLAN.md` (the `results/_archive_*` folders named there) are kept by the authors and are not included.

## Licence and citation

Code: MIT (`LICENSE`). Documentation, survey instrument, figures, and aggregated results: CC BY 4.0. Please cite the article; citation metadata are in `CITATION.cff`.

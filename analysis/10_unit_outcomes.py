"""Main model comparison repeated with two outcomes that separate the fourth unit from the first three.

usage: python -I 10_unit_outcomes.py <analysis_data.csv> <weights.csv> <out_dir> [n_jobs]

Added 27 Nov 2026 (amendment 4 to ANALYSIS_PLAN.md), after a pre-submission review. Check 01 found that
the score records of post-tests 1-3 show patterns that independent answers would not produce (answers to different items
agree on 85-89% of positions, KR-20 within Bloom parts is negative), whereas post-test 4 does not show these
patterns, and the totals of units 1-3 correlate 0.91-0.96 with one another but 0.25-0.31 with unit 4.
The total score mixes the two. This script repeats the pipeline of 04_models.py, unchanged, with:
  Unit4      percentage correct on the 25 post-test items of unit 4, the only test without those anomalies
             (which does not show that its records are correct)
  Units1to3  percentage correct on the 75 post-test items of units 1-3
Both use the teachers' weights for the total score (the survey asked about Grade 6 mathematics
achievement by Bloom level, not by unit). Same folds, seeds, models, and contrasts as 04_models.py.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("models04", HERE / "04_models.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    df, X, Y, weights, n_t = M.load(sys.argv[1], sys.argv[2])
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    n_jobs = int(sys.argv[4]) if len(sys.argv) > 4 else -1
    unit = {u: df[[f"Pos{b}{u}" for b in M.BLOOM]].sum(axis=1).to_numpy(float) for u in range(1, 5)}
    if np.abs(sum(unit.values()) - Y["Total"]).max() > 1e-9:
        raise SystemExit("unit totals do not add up to the total score")
    Yu = {"Unit4": unit[4] / 25 * 100, "Units1to3": (unit[1] + unit[2] + unit[3]) / 75 * 100}
    wu = {o: weights["Total"] for o in Yu}
    print(f"students {len(df)} | outcomes {list(Yu)} | teacher weights for the total score, n = {n_t}")
    for o, y in Yu.items():
        print(f"  {o}: mean {y.mean():.1f}, SD {y.std(ddof=1):.1f}, r with total {np.corrcoef(y, Y['Total'])[0, 1]:.2f}")
    print(f"  r(Unit4, Units1to3) = {np.corrcoef(Yu['Unit4'], Yu['Units1to3'])[0, 1]:.2f}")

    R, C, oof, _, _ = M.run(X, Yu, wu, n_jobs=n_jobs)
    R.to_csv(out / "fold_metrics.csv", index=False, encoding="utf-8-sig")
    C.to_csv(out / "m3_choices.csv", index=False, encoding="utf-8-sig")
    summ = R.groupby(["Outcome", "Model"])[["RMSE", "MAE", "R2", "Bias"]].agg(["mean", "std"])
    summ.columns = [f"{a}_{b}" for a, b in summ.columns]
    summ = summ.reset_index()
    summ.to_csv(out / "summary.csv", index=False, encoding="utf-8-sig")
    desc = pd.DataFrame([[o, y.mean(), y.std(ddof=1), np.corrcoef(y, Y["Total"])[0, 1]] for o, y in Yu.items()],
                        columns=["Outcome", "Mean", "SD", "r_with_total"])
    desc.to_csv(out / "outcomes.csv", index=False, encoding="utf-8-sig")
    for o in Yu:
        s = summ[summ.Outcome == o].set_index("Model")
        print(f"\n[{o}] mean over 25 outer folds")
        print(s.loc[M.MODELS, ["RMSE_mean", "RMSE_std", "MAE_mean", "R2_mean", "Bias_mean"]].round(3).to_string())
    Cm = M.contrast_table(R, oof, Yu, np.random.default_rng(M.SEED))
    Cm.to_csv(out / "contrasts.csv", index=False, encoding="utf-8-sig")
    print("\ncontrasts (positive = B has lower RMSE), corrected resampled t over 25 folds")
    print(Cm[["Outcome", "Contrast", "RMSE_A_minus_B", "Pct_of_A", "p", "CI_t_lo", "CI_t_hi"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()

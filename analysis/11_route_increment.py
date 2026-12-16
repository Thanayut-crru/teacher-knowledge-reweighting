"""Teacher increment within each route, and the column multipliers of the reweighted elastic net M5.

usage: python -I 11_route_increment.py <analysis_data.csv> <weights.csv> <results_dir> <out_dir>

Added 27 Nov 2026 (amendment 4 to ANALYSIS_PLAN.md), after a pre-submission review. No model is refitted;
everything is computed from the per-fold RMSE written by 04_models.py, 05_sensitivity.py and
10_unit_outcomes.py.
1. Teacher increment. Each route has its own equal-weight control, so the part of a route's effect that
   is due to the teachers' weights is control minus teacher: M5-U - M5-T for reweighting the elastic net
   and M3-U - M3-T for augmenting it. Per outer fold, the difference of the two increments
   (M5-U - M5-T) - (M3-U - M3-T) is tested with the corrected resampled t statistic (n_test / n_train =
   1/4, or 1/(4 x frac) when only part of each training fold is used), with the matching 95% interval.
   Sources: the main analysis (all six outcomes), the frac_0.5 and frac_0.75 scenarios, and the two unit
   outcomes.
2. Column multipliers of M5. Each encoded column of M1 is multiplied by w_g / p_g, where p_g counts the
   factors (variables) of group g as listed in 04_models.GROUPS, not the encoded columns, so every one-hot
   column of a nominal variable receives the full w_g / p_g. Numeric and binary variables are standardized
   in the training fold before the multiplication; one-hot columns are 0/1. The table lists, for each
   variable, the number of encoded columns (from the full data; a fold can have fewer if a category is
   absent from its training part) and the multiplier with the teachers' weights for the total score and
   with equal weights, and, for each group, the sum of multipliers over its columns.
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


def increments(F, source, ratio):
    rows = []
    for o in F.Outcome.unique():
        r = {m: F[(F.Outcome == o) & (F.Model == m)].sort_values("Fold").RMSE.to_numpy()
             for m in ("M1", "M3-U", "M3-T", "M5-U", "M5-T")}
        inc_rw, inc_aug = r["M5-U"] - r["M5-T"], r["M3-U"] - r["M3-T"]
        d = inc_rw - inc_aug
        t, p = M.corrected_t(d, ratio=ratio)
        lo, hi = M.corrected_ci(d, ratio=ratio)
        rows.append([source, o, inc_rw.mean(), inc_aug.mean(), d.mean(), t, p, lo, hi, ratio,
                     0.05 * r["M1"].mean()])
    return rows


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 220)
    data, wcsv, res, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    df, X, Y, weights, n_t = M.load(data, wcsv)

    base = 1 / (M.N_SPLITS - 1)
    rows = increments(pd.read_csv(res / "04_models" / "fold_metrics.csv", encoding="utf-8-sig"), "main", base)
    sf = pd.read_csv(res / "05_sensitivity" / "scenario_fold_rmse.csv", encoding="utf-8-sig")
    for name, frac in (("frac_0.75", 0.75), ("frac_0.5", 0.5)):
        rows += increments(sf[sf.Scenario == name], name, base / frac)
    rows += increments(pd.read_csv(res / "10_unit_outcomes" / "fold_metrics.csv", encoding="utf-8-sig"), "units", base)
    T = pd.DataFrame(rows, columns=["Source", "Outcome", "Teacher_increment_reweighting", "Teacher_increment_augmentation",
                                    "Difference", "t_corrected", "p", "CI_t_lo", "CI_t_hi", "Ratio_test_train",
                                    "Five_pct_of_M1"])
    T.to_csv(out / "teacher_increment.csv", index=False, encoding="utf-8-sig")
    print("teacher increment, reweighting (M5-U - M5-T) and augmentation (M3-U - M3-T), RMSE points")
    print(T.round(4).to_string(index=False))

    ct = M.transformer(M.FACTORS).fit(X[M.FACTORS])
    names = [n.split("__", 1)[1] for n in ct.get_feature_names_out()]
    var = [n if n in M.FACTORS else n.rsplit("_", 1)[0] for n in names]
    wT = weights["Total"]
    crow = []
    for gi, (g, vs) in enumerate(M.GROUPS.items()):
        for v in vs:
            k = var.count(v)
            kind = "nominal, one-hot (0/1)" if v in M.NOMINAL else (
                "binary, standardized" if v in M.BINARY else "numeric or ordinal, standardized")
            crow.append([g, v, kind, len(vs), k, wT[gi] / len(vs), (1 / len(M.G)) / len(vs)])
    Cw = pd.DataFrame(crow, columns=["Group", "Variable", "Encoding", "p_g", "Columns", "Multiplier_teacher",
                                     "Multiplier_equal"])
    Cw.to_csv(out / "column_multipliers.csv", index=False, encoding="utf-8-sig")
    G = Cw.assign(Sum_teacher=Cw.Columns * Cw.Multiplier_teacher, Sum_equal=Cw.Columns * Cw.Multiplier_equal) \
          .groupby("Group").agg(p_g=("p_g", "first"), Columns=("Columns", "sum"), Weight_teacher=("Multiplier_teacher", "first"),
                                Sum_teacher=("Sum_teacher", "sum"), Sum_equal=("Sum_equal", "sum"))
    G["Weight_teacher"] = G.Weight_teacher * G.p_g
    G.reset_index().to_csv(out / "column_multipliers_by_group.csv", index=False, encoding="utf-8-sig")
    print("\ncolumn multipliers of M5 (teachers' weights for the total score; equal weights)")
    print(Cw.round(4).to_string(index=False))
    print(G.round(4).to_string())
    print("written:", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()

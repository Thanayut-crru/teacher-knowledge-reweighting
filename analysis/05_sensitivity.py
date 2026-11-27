"""Sensitivity analyses of ANALYSIS_PLAN.md section 7, using the pipeline of 04_models.py.

usage: python -I 05_sensitivity.py <analysis_data.csv> <03_teacher_weights_dir> <out_dir> [n_jobs]

Scenarios (total score unless stated; everything else as in the main analysis):
  base                      main analysis, recomputed
  weights_wider / _combined / _core_near   other teacher weight sets (all six outcomes)
  loo_Rnnn                  core weights with one teacher left out (12 runs)
  synweight_0.25 / _1.0     weight of synthetic records
  xgboost                   XGBoost instead of Elastic Net in M1 and M3 (M4 and M5 need a linear model, so none)
  no_G6                     ethnicity and language removed from every model and from the weights
  frac_0.5 / _0.75          only this share of each training fold used (test folds unchanged)

Corrected resampled t (27 Nov 2026): the variance correction uses n_test / n_train of the scenario,
1 / (4 x frac), i.e. 1/4 with the full training folds, 1/3 with 75% and 1/2 with 50%. Until then every
scenario used 1/4, which made the p values of the frac_ scenarios too small. The per-fold RMSE of every
scenario is now written to scenario_fold_rmse.csv, so contrasts can be recomputed without refitting.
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

KEY = [("Delta_data", "M1", "M3-T"), ("Delta_teacher", "M3-U", "M3-T"),
       ("M2U_minus_M2T", "M2-U", "M2-T"), ("M4T_minus_M3T", "M4-T", "M3-T"), ("M1_minus_M2T", "M2-T", "M1"),
       ("M5U_minus_M5T", "M5-U", "M5-T"), ("M1_minus_M5T", "M1", "M5-T"), ("M3T_minus_M5T", "M3-T", "M5-T"),
       ("M2G1_minus_M2T", "M2-G1", "M2-T"), ("M2S_minus_M2T", "M2-S", "M2-T"), ("M2L_minus_M2T", "M2-L", "M2-T")]


def summarise(name, R, C, rows, crows, frac=1.0):
    ratio = 1 / ((M.N_SPLITS - 1) * frac)  # n_test / n_train of this scenario
    for o in R.Outcome.unique():
        s = R[R.Outcome == o].groupby("Model").RMSE.mean()
        for m in M.MODELS:
            if m in s:
                rows.append([name, o, m, s[m], R[(R.Outcome == o) & (R.Model == m)].R2.mean()])
        for cname, a, b in KEY:
            if a in s and b in s:
                ra = R[(R.Outcome == o) & (R.Model == a)].sort_values("Fold").RMSE.to_numpy()
                rb = R[(R.Outcome == o) & (R.Model == b)].sort_values("Fold").RMSE.to_numpy()
                t, p = M.corrected_t(ra - rb, ratio=ratio)
                lo, hi = M.corrected_ci(ra - rb, ratio=ratio)
                crows.append([name, o, cname, (ra - rb).mean(), (ra - rb).mean() / ra.mean() * 100, p, lo, hi, ratio])
        ct = C[(C.Outcome == o) & (C.Variant == "T")]
        if len(ct):
            crows.append([name, o, "M3-T share choosing r>0", np.mean(ct.Chosen_r > 0), np.nan, np.nan, np.nan,
                          np.nan, np.nan])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    data, wdir, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    n_jobs = int(sys.argv[4]) if len(sys.argv) > 4 else -1
    out.mkdir(parents=True, exist_ok=True)
    df, X, Y, w_core, _ = M.load(data, wdir / "weights.csv", "core")
    total = {"Total": Y["Total"]}
    rows, crows, folds = [], [], []

    def go(name, Yd, weights, cfg=None):
        R, C, oof, *_ = M.run(X, Yd, weights, cfg, n_jobs)
        summarise(name, R, C, rows, crows, (cfg or {}).get("frac", 1.0))
        folds.append(R[R.Model.isin(M.MODELS)][["Outcome", "Fold", "Model", "RMSE"]].assign(Scenario=name))
        print(f"done {name}", flush=True)
        return R

    go("base", total, w_core)
    for src in ("wider", "combined", "core_near"):
        _, _, _, w, n = M.load(data, wdir / "weights.csv", src)
        go(f"weights_{src} (n={n})", Y, w)
    loo = pd.read_csv(wdir / "core_leave_one_out.csv", encoding="utf-8-sig")
    for t in loo.Left_out.unique():
        w = {"Total": loo[(loo.Left_out == t) & (loo.Level == "Total")][M.G].to_numpy(float)[0]}
        go(f"loo_{t}", total, w)
    for sw in (0.25, 1.0):
        go(f"synweight_{sw}", total, w_core, {"syn_weight": sw})
    no6 = {g: v for g, v in M.GROUPS.items() if g != "G6"}
    w6 = {"Total": np.delete(w_core["Total"], M.G.index("G6"))}
    w6["Total"] = w6["Total"] / w6["Total"].sum()
    go("no_G6", total, w6, {"groups": no6})
    for fr in (0.5, 0.75):
        go(f"frac_{fr}", total, w_core, {"frac": fr})
    go("xgboost", total, w_core, {"downstream": "xgb"})

    S = pd.DataFrame(rows, columns=["Scenario", "Outcome", "Model", "RMSE", "R2"])
    K = pd.DataFrame(crows, columns=["Scenario", "Outcome", "Quantity", "Value", "Pct_of_A", "p", "CI_t_lo", "CI_t_hi",
                                     "Ratio_test_train"])
    S.to_csv(out / "scenario_rmse.csv", index=False, encoding="utf-8-sig")
    K.to_csv(out / "scenario_contrasts.csv", index=False, encoding="utf-8-sig")
    F = pd.concat(folds)[["Scenario", "Outcome", "Fold", "Model", "RMSE"]]
    F.to_csv(out / "scenario_fold_rmse.csv", index=False, encoding="utf-8-sig")

    print("\nRMSE by scenario, total score")
    st = S[(S.Outcome == "Total") & ~S.Scenario.str.startswith("loo_")]
    print(st.pivot(index="Scenario", columns="Model", values="RMSE")[[m for m in M.MODELS if m in st.Model.unique()]]
          .round(3).to_string())
    print("\nkey contrasts, total score (Value = RMSE of A minus B; positive = B better)")
    kt = K[(K.Outcome == "Total") & ~K.Scenario.str.startswith("loo_")]
    print(kt.pivot(index="Scenario", columns="Quantity", values="Value").round(4).to_string())
    print(kt.pivot(index="Scenario", columns="Quantity", values="p").round(4).to_string())
    print("\nleave-one-teacher-out (total score): range over 12 runs")
    lt = S[S.Scenario.str.startswith("loo_") & S.Model.isin(["M2-T", "M3-T", "M4-T", "M5-T"])]
    print(lt.groupby("Model").RMSE.agg(["min", "max"]).round(3).to_string())
    lk = K[K.Scenario.str.startswith("loo_")]
    print(lk.groupby("Quantity").agg(min=("Value", "min"), max=("Value", "max"), p_max=("p", "max")).round(4).to_string())
    print("\nother weight sets, all outcomes: M2-U minus M2-T and Delta_teacher")
    kw = K[K.Scenario.str.startswith("weights_") & K.Quantity.isin(["M2U_minus_M2T", "Delta_teacher", "Delta_data"])]
    print(kw.pivot_table(index=["Scenario", "Outcome"], columns="Quantity", values="Value").round(4).to_string())


if __name__ == "__main__":
    main()

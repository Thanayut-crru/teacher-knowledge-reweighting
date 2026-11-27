"""Label-permutation test of the teachers' weights in the nearest-neighbour model M2-T.

usage: python -I 09_label_permutation.py <analysis_data.csv> <weights.csv> <results_dir> <out_dir> [n_jobs]

Added 27 Nov 2026 (amendment 4 to ANALYSIS_PLAN.md), after a pre-submission review. Total score only.
The seven teacher weights for the total score are assigned to the seven factor groups in every one of
the 7! = 5,040 possible orders, and each permuted vector is used exactly as the teachers' weights are
used in M2 (04_models.py): the same 25 outer folds, the same group-averaged Gower distances, k chosen by
the same inner CV, RMSE averaged over the folds. The permutations keep the teachers' set of values (how
unequal the weights are) and change only which group receives which value, so the test asks whether the
teachers' assignment of importance to groups matters, given the values they used.
Reported, for all 5,040 orders and for the 720 orders that keep prior achievement (G1) at its teacher
weight: the number of orders with RMSE at or below the teachers' (the identity order included), the
exact permutation p value (that number divided by the number of orders), and quantiles. The identity
order must reproduce M2-T in <results_dir>/04_models/summary.csv.
"""
import importlib.util
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.model_selection import RepeatedKFold

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("models04", HERE / "04_models.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
spec8 = importlib.util.spec_from_file_location("null08", HERE / "08_weight_null.py")
N8 = importlib.util.module_from_spec(spec8)
spec8.loader.exec_module(N8)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data, wcsv, res, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    n_jobs = int(sys.argv[5]) if len(sys.argv) > 5 else -1
    out.mkdir(parents=True, exist_ok=True)
    df, X, Y, weights, n_t = M.load(data, wcsv)
    y, wT = Y["Total"], weights["Total"]
    if len(set(np.round(wT, 12))) != len(wT):
        raise SystemExit("teacher weights have ties; permutations would repeat")
    perms = np.array(list(itertools.permutations(range(len(wT)))))  # identity first
    W = wT[perms]                                                   # row i: group g gets wT[perms[i, g]]
    folds = list(RepeatedKFold(n_splits=M.N_SPLITS, n_repeats=M.N_REPEATS, random_state=M.SEED).split(X))
    per_fold = Parallel(n_jobs=n_jobs)(delayed(N8.fold_rmse)(f, tr, te, X, y, W) for f, (tr, te) in enumerate(folds))
    rmse = np.mean(per_fold, axis=0)

    summ = pd.read_csv(res / "04_models" / "summary.csv", encoding="utf-8-sig")
    s = summ[summ.Outcome == "Total"].set_index("Model").RMSE_mean
    if abs(rmse[0] - s["M2-T"]) > 1e-9:
        raise SystemExit(f"M2-T not reproduced: {rmse[0]} vs {s['M2-T']}")
    print(f"teacher weights (n = {n_t}), identity order: RMSE {rmse[0]:.4f} reproduces 04_models M2-T")

    g1_fixed = perms[:, 0] == 0
    rows = []
    for name, m in (("all_orders", np.ones(len(perms), bool)), ("G1_fixed", g1_fixed)):
        r = rmse[m]
        cnt = int((r <= rmse[0]).sum())
        rows.append([name, int(m.sum()), rmse[0], cnt, cnt / m.sum(), r.min(), *np.percentile(r, [5, 50, 95]),
                     s["M2-U"], int((r <= s["M2-U"]).sum())])
    S = pd.DataFrame(rows, columns=["Set", "n_orders", "RMSE_teacher", "n_at_or_below_teacher", "p_exact", "RMSE_min",
                                    "RMSE_p05", "RMSE_median", "RMSE_p95", "RMSE_equal_weights", "n_at_or_below_equal"])
    D = pd.DataFrame(W, columns=M.G).assign(Order=range(len(W)), G1_fixed=g1_fixed, RMSE=rmse)
    D.to_csv(out / "permutation_draws.csv", index=False, encoding="utf-8-sig")
    S.to_csv(out / "permutation_summary.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 220)
    print(S.round(4).to_string(index=False))
    print("\nbest five orders:\n", D.nsmallest(5, "RMSE").round(3).to_string(index=False))
    print("written:", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()

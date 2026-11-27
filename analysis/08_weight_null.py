"""Random-weight reference distributions for the teacher-weighted nearest-neighbour model M2-T.

usage: python -I 08_weight_null.py <analysis_data.csv> <weights.csv> <results_dir> <out_dir> [n_draws] [n_jobs]

Added 11 Nov 2026 (amendment 2 to ANALYSIS_PLAN.md). Total score only. Each random weight vector is
used exactly as the teachers' weights are used in M2 (04_models.py): the same 25 outer folds, the
same group-averaged Gower distances, k chosen by the same inner CV, RMSE averaged over the folds.
Two reference distributions, n_draws each (default 1000):
  uniform    w ~ Dirichlet(1, ..., 1): any allocation of importance over the seven groups
  fixed_G1   w_G1 fixed at the teachers' value and the rest (1 - w_G1) x Dirichlet(1, ..., 1) over the
             other six groups: does the teachers' allocation beyond prior achievement matter?
Reported for each: the teachers' RMSE, the share of draws with RMSE at or below it, the empirical
p value (1 + that count) / (n + 1), and quantiles of the draws. The teachers' and equal-weight RMSEs
are recomputed and must equal M2-T and M2-U in <results_dir>/04_models/summary.csv.
Figure fig_weight_null.png: the two distributions with M2-U, M2-T, M2-S and M2-L marked.
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.model_selection import RepeatedKFold

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("models04", HERE / "04_models.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
C_DATA, C_U, C_T, C_RW = "#555555", "#E69F00", "#0072B2", "#CC79A7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


def fold_rmse(f, tr, te, X, y, W):
    """RMSE of M2 on outer fold f for every weight vector in W (rows)."""
    groups = M.GROUPS
    Xtr, Xte = X.iloc[tr][M.FACTORS].reset_index(drop=True), X.iloc[te][M.FACTORS].reset_index(drop=True)
    ranges = {v: max(Xtr[v].max() - Xtr[v].min(), 1e-9) for v in M.FACTORS if v in M.NUMERIC}
    Dtt = M.group_dist(Xtr, Xtr, ranges, groups)
    Dte = M.group_dist(Xte, Xtr, ranges, groups)
    ytr, yte = y[tr], y[te]
    out = np.empty(len(W))
    for i, w in enumerate(W):
        k = M.choose_k(Dtt, ytr, w, M.SEED + f)
        out[i] = np.sqrt(np.mean((yte - M.knn_predict(Dte, ytr, w, k)) ** 2))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data, wcsv, res, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
    n_jobs = int(sys.argv[6]) if len(sys.argv) > 6 else -1
    out.mkdir(parents=True, exist_ok=True)
    df, X, Y, weights, n_t = M.load(data, wcsv)
    y, wT = Y["Total"], weights["Total"]
    G = len(M.G)
    rng = np.random.default_rng([M.SEED, 8])
    uni = rng.dirichlet(np.ones(G), n)
    rest = rng.dirichlet(np.ones(G - 1), n) * (1 - wT[0])
    fix = np.column_stack([np.full(n, wT[0]), rest])
    W = np.vstack([wT, np.full(G, 1 / G), uni, fix])
    folds = list(RepeatedKFold(n_splits=M.N_SPLITS, n_repeats=M.N_REPEATS, random_state=M.SEED).split(X))
    per_fold = Parallel(n_jobs=n_jobs)(delayed(fold_rmse)(f, tr, te, X, y, W) for f, (tr, te) in enumerate(folds))
    rmse = np.mean(per_fold, axis=0)

    summ = pd.read_csv(res / "04_models" / "summary.csv", encoding="utf-8-sig")
    s = summ[summ.Outcome == "Total"].set_index("Model").RMSE_mean
    for name, i in (("M2-T", 0), ("M2-U", 1)):
        if abs(rmse[i] - s[name]) > 1e-9:
            raise SystemExit(f"{name} not reproduced: {rmse[i]} vs {s[name]}")
    print(f"teacher weights (n = {n_t}) RMSE {rmse[0]:.4f} and equal weights {rmse[1]:.4f} reproduce 04_models")

    rows, summ_rows = [], []
    for null, lo in (("uniform", 2), ("fixed_G1", 2 + n)):
        r = rmse[lo:lo + n]
        for j in range(n):
            rows.append([null, j, *W[lo + j], r[j]])
        cnt = int((r <= rmse[0]).sum())
        summ_rows.append([null, n, rmse[0], cnt, cnt / n, (1 + cnt) / (n + 1), r.min(), *np.percentile(r, [5, 50, 95]),
                          int((r <= s["M2-S"]).sum()), int((r <= s["M2-L"]).sum())])
    D = pd.DataFrame(rows, columns=["Null", "Draw", *M.G, "RMSE"])
    S = pd.DataFrame(summ_rows, columns=["Null", "n_draws", "RMSE_teacher", "n_at_or_below_teacher",
                                         "share_at_or_below_teacher", "p_empirical", "RMSE_min", "RMSE_p05",
                                         "RMSE_median", "RMSE_p95", "n_at_or_below_M2S", "n_at_or_below_M2L"])
    D.to_csv(out / "null_draws.csv", index=False, encoding="utf-8-sig")
    S.to_csv(out / "null_summary.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 220)
    print(S.round(4).to_string(index=False))
    best = D.loc[D.groupby("Null").RMSE.idxmin()]
    print("\nbest draw of each distribution:\n", best.round(3).to_string(index=False))

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    titles = {"uniform": "a  Random weights over all seven groups",
              "fixed_G1": "b  Prior achievement fixed at the teachers' weight"}
    bins = np.linspace(min(D.RMSE.min(), s["M2-S"]) - 0.05, D.RMSE.max() + 0.05, 45)
    for ax, null in zip(axes, ("uniform", "fixed_G1")):
        ax.hist(D[D.Null == null].RMSE, bins=bins, color=GRID, edgecolor=MUTED, linewidth=0.4)
        for m, col, ls in (("M2-U", C_U, "-"), ("M2-T", C_T, "-"), ("M2-S", C_DATA, (0, (3, 2))), ("M2-L", C_RW, (0, (1, 1.5)))):
            ax.axvline(s[m], color=col, linestyle=ls, linewidth=1.6)
        ax.set_title(titles[null], loc="left", fontsize=9, color=INK)
        ax.set_xlabel("RMSE of nearest-neighbour prediction, total score")
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel(f"Number of weight vectors (of {n})")
    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], color=c, linestyle=ls, linewidth=1.6) for c, ls in
                ((C_U, "-"), (C_T, "-"), (C_DATA, (0, (3, 2))), (C_RW, (0, (1, 1.5))))],
               ["Equal weights (M2-U)", "Teachers' weights (M2-T)", "Elastic-net shares (M2-S)", "Learned from data (M2-L)"],
               loc="upper center", ncol=4, fontsize=7.5, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out / "fig_weight_null.png", dpi=300)
    plt.close(fig)
    print("written:", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()

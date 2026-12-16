"""Explanations of M1 and comparison with teachers' weights (ANALYSIS_PLAN.md section 8).

usage: python -I 06_explain.py <analysis_data.csv> <03_teacher_weights_dir> <out_dir>

M1 (Elastic Net, all seven groups) is refitted in each of the 25 outer training folds of 04.
On each test fold: grouped SHAP, which for a linear model is exact, c_g(x) = sum_j beta_j
(z_j - training mean), summarised as each group's share of mean |c_g|; and grouped permutation
importance, the rise in RMSE when the group's columns are permuted together (10 permutations),
as a share of the summed positive rises. Shares are averaged over folds.
Comparison with teachers (core group, section 2 weights; the total score uses the mean over
levels): consensus vs model by Spearman and Kendall's tau-b; each teacher vs model by Spearman,
with a permutation test of the median against random orderings; Kendall's W among teachers with
the tie correction; the section 3 rule-A ranking vs the model for the total score.
"""
import importlib.util
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, rankdata, spearmanr
from sklearn.model_selection import RepeatedKFold

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("models04", HERE / "04_models.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
N_PERM_IMP, N_PERM_TEST = 10, 5000


def kendall_w_ties(R):
    """R: raters x items (scores). Kendall's W with the correction for ties."""
    m, n = R.shape
    ranks = np.vstack([rankdata(r) for r in R])
    s = ((ranks.sum(0) - m * (n + 1) / 2) ** 2).sum()
    t = sum(((c ** 3) - c).sum() for c in (np.unique(r, return_counts=True)[1] for r in R))
    return 12 * s / (m ** 2 * (n ** 3 - n) - m * t)


def main():
    warnings.filterwarnings("ignore")
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    data, wdir, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    df, X, Y, w_core, n_core = M.load(data, wdir / "weights.csv", "core")
    _, _, _, w_wide, n_wide = M.load(data, wdir / "weights.csv", "wider")
    per = pd.read_csv(wdir / "core_teacher_shares.csv", encoding="utf-8-sig")
    s3 = pd.read_csv(wdir / "section3_rule_a.csv", encoding="utf-8-sig").set_index("Group")
    folds = list(RepeatedKFold(n_splits=M.N_SPLITS, n_repeats=M.N_REPEATS, random_state=M.SEED).split(X))
    rng = np.random.default_rng(M.SEED)

    rows, m1_rmse = [], []
    for f, (tr, te) in enumerate(folds):
        Xtr, Xte = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True)
        ct = M.transformer(M.FACTORS).fit(Xtr)
        member = M.feature_groups(ct, M.GROUPS)
        Ztr, Zte = ct.transform(Xtr), ct.transform(Xte)
        for o, y in Y.items():
            m1, *_ = M.fit_cv(Xtr, y[tr], M.FACTORS, M.SEED + f, "en")  # M1 exactly as in 04_models.py
            mu = Ztr.mean(0)
            shap = np.array([np.abs((Zte - mu)[:, m] @ m1.coef_[m]).mean() for m in member])
            base = np.sqrt(np.mean((y[te] - m1.predict(Zte)) ** 2))
            m1_rmse.append([o, base])
            imp = []
            for g in M.G:
                rise = []
                for _ in range(N_PERM_IMP):
                    Xp = Xte.copy()
                    perm = rng.permutation(len(Xp))
                    Xp[M.GROUPS[g]] = Xp[M.GROUPS[g]].to_numpy()[perm]
                    rise.append(np.sqrt(np.mean((y[te] - m1.predict(ct.transform(Xp))) ** 2)) - base)
                imp.append(np.mean(rise))
            imp = np.array(imp)
            rows.append([o, f, *shap / shap.sum(), *np.clip(imp, 0, None) / max(np.clip(imp, 0, None).sum(), 1e-12),
                         *imp])
    cols = [f"SHAP_{g}" for g in M.G] + [f"PERM_{g}" for g in M.G] + [f"PermRise_{g}" for g in M.G]
    F = pd.DataFrame(rows, columns=["Outcome", "Fold", *cols])
    s4 = pd.read_csv(out.parent / "04_models" / "summary.csv", encoding="utf-8-sig").set_index(["Outcome", "Model"])
    for o, r in pd.DataFrame(m1_rmse, columns=["Outcome", "RMSE"]).groupby("Outcome").RMSE.mean().items():
        if abs(r - s4.loc[(o, "M1"), "RMSE_mean"]) > 1e-9:
            raise SystemExit(f"M1 of 04_models not reproduced for {o}: {r} vs {s4.loc[(o, 'M1'), 'RMSE_mean']}")
    print("M1 refitted here reproduces the RMSE of 04_models for all six outcomes")
    F.to_csv(out / "fold_importance.csv", index=False, encoding="utf-8-sig")
    mean = F.groupby("Outcome")[cols].mean().reindex(list(M.OUTCOMES))
    sd = F.groupby("Outcome")[cols].std().reindex(list(M.OUTCOMES))
    mean.to_csv(out / "importance_mean.csv", encoding="utf-8-sig")
    print("M1 grouped SHAP share (%), mean over 25 test folds")
    print((mean[[f"SHAP_{g}" for g in M.G]] * 100).round(1).to_string())
    print("\nM1 grouped permutation share (%), mean over 25 test folds")
    print((mean[[f"PERM_{g}" for g in M.G]] * 100).round(1).to_string())

    # teacher weights vs model
    rows, trows = [], []
    for o in M.OUTCOMES:
        shap = mean.loc[o, [f"SHAP_{g}" for g in M.G]].to_numpy(float)
        perm = mean.loc[o, [f"PERM_{g}" for g in M.G]].to_numpy(float)
        for gi, g in enumerate(M.G):
            trows.append([o, g, w_core[o][gi] * 100, w_wide[o][gi] * 100, shap[gi] * 100,
                          sd.loc[o, f"SHAP_{g}"] * 100, perm[gi] * 100])
        for src, w in (("core consensus", w_core[o]), ("wider consensus", w_wide[o])):
            for mname, ms in (("SHAP", shap), ("permutation", perm)):
                rows.append([o, src, mname, spearmanr(w, ms)[0], kendalltau(w, ms, variant="b")[0],
                             np.nan, np.nan, np.nan, np.nan])
        Tm = per[per.Level == o][M.G].to_numpy(float)
        rho = np.array([spearmanr(t, shap)[0] for t in Tm])
        keep = ~np.isnan(rho)
        null = np.array([np.nanmedian([spearmanr(rng.permutation(t), shap)[0] for t in Tm[keep]])
                         for _ in range(N_PERM_TEST)])
        p = (np.sum(null >= np.median(rho[keep])) + 1) / (N_PERM_TEST + 1)
        rows.append([o, f"core per teacher (n={keep.sum()})", "SHAP", np.median(rho[keep]), np.nan,
                     rho[keep].min(), rho[keep].max(), p, kendall_w_ties(Tm)])
        if o == "Total":
            sc = s3.loc["core", [f"Score_{g}" for g in M.G]].to_numpy(float)
            rows.append([o, "core section 3 rule A", "SHAP", spearmanr(sc, shap)[0],
                         kendalltau(sc, shap, variant="b")[0], np.nan, np.nan, np.nan, np.nan])
            sc = s3.loc["wider", [f"Score_{g}" for g in M.G]].to_numpy(float)
            rows.append([o, "wider section 3 rule A", "SHAP", spearmanr(sc, shap)[0],
                         kendalltau(sc, shap, variant="b")[0], np.nan, np.nan, np.nan, np.nan])
    A = pd.DataFrame(rows, columns=["Outcome", "Teachers", "Model_importance", "Spearman", "Kendall_tau_b",
                                    "rho_min", "rho_max", "p_perm_median", "Kendall_W_ties"])
    A.to_csv(out / "agreement.csv", index=False, encoding="utf-8-sig")
    T = pd.DataFrame(trows, columns=["Outcome", "Group", "Core_teacher_pct", "Wider_teacher_pct", "SHAP_pct",
                                     "SHAP_pct_sd_folds", "Permutation_pct"])
    T.to_csv(out / "teacher_vs_model.csv", index=False, encoding="utf-8-sig")
    print("\nteachers vs M1, total score (%)")
    print(T[T.Outcome == "Total"].round(1).to_string(index=False))
    print("\nagreement between teacher weights and M1 importance")
    print(A.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

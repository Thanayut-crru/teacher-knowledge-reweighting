"""Main model comparison of ANALYSIS_PLAN.md section 4-6: B0, B1, M1, M2-U/T, M3-U/T, M4-U/T.

usage: python -I 04_models.py <analysis_data.csv> <weights.csv> <out_dir> [n_jobs]

Outcomes: post-test total (primary) and the five Bloom levels, on a 0-100 scale. Outer CV: 5 folds
x 5 repeats (seed 20261106), the same splits for every model; inner CV: 3 folds. Teacher weights:
the "core" rows of weights.csv (level-specific; "Total" for the total score).
M2: kNN with a Gower distance averaged within each factor group, D = sum_g w_g d_g, prediction =
mean of the k nearest training scores weighted by 1/(D + 0.001), k chosen from {5, 10, 20, 40}.
M3: the downstream learner (Elastic Net) with the hyperparameters M1 chose on the same real training
data, trained on real records (weight 1) plus synthetic records (weight 0.5) whose scores come from
M2-U or M2-T fitted on the real training data. Synthetic predictors: prototype drawn from the
training data, partner drawn from its 5 nearest neighbours (equal-weight distance), numeric values
interpolated with one u ~ U(0, 1) per record and rounded to possible values, categorical, binary
and school variables copied from the prototype. The predictors do not depend on the outcome or on
U/T, so U and T share them. r in {0, 0.1, 0.2, 0.3} is chosen by inner CV scored on real records
only (3 synthetic seeds averaged); the outer fit is then repeated with 10 seeds and the fold RMSE
is the mean over seeds.
M4: the M1 prediction split into group contributions c_g, rescaled by w_g / s_g (s_g = the
group's share of mean |c_g| in the training data), with one scale factor fitted on the training data.
M5 (added 11 Nov 2026, not in the original plan): the Elastic Net of M1, tuned the same way, on the
encoded columns of M1 each multiplied by w_g / p_g (p_g = number of factors in the column's group),
the per-variable weight of the M2 distance. The reweighted representation of M2 is thus given to the
Elastic Net; it amounts to a weaker penalty on columns of groups with larger weight. M5-U uses equal
group weights, M5-T the teacher weights. Linear downstream learner only (trees ignore column scale).
Comparators for M2-T (added 11 Nov 2026, not in the original plan), all with k chosen as in M2:
  M2-G1  all weight on prior achievement (w_G1 = 1)
  M2-S   weights = the groups' shares of mean |c_g| of M1 in the training fold (data-derived
         importance in the same form as the teachers' weights; linear downstream learner only)
         (since 2 Dec 2026, k is chosen with shares that each inner fold estimates from an M1 refitted
         on its own training part)
  M2-L   weights learned from the outcome: N_CAND draws from Dirichlet(1, ..., 1) plus equal weights,
         the (weights, k) pair with the lowest inner-CV RMSE chosen
Contrast tables also give a 95% interval from the corrected resampled t statistic (CI_t_lo, CI_t_hi),
which agrees with the corrected p value by construction.
Every preprocessing step, neighbour search and synthetic record is built inside the training data. Since
27 Nov 2026 (amendment 5) this also holds inside the inner CV: the scaling and one-hot encoding (and M5's
column multipliers) are refitted on each inner training part before the elastic net or XGBoost is scored,
and the Gower ranges used to choose k and the M2-L weights come from each inner training part.
run() takes a configuration so that 05_sensitivity.py can vary the weights, the factor groups, the
synthetic-record weight, the downstream learner (Elastic Net or XGBoost) and the share of the
training data used; the defaults are the main analysis.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import Parallel, delayed
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import ElasticNet, enet_path
from sklearn.model_selection import GridSearchCV, KFold, RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED, N_SPLITS, N_REPEATS, N_INNER = 20261106, 5, 5, 3
N_SEEDS_OUTER, N_SEEDS_INNER = 10, 3
RATIOS = [0.0, 0.1, 0.2, 0.3]
KS = [5, 10, 20, 40]
L1_RATIOS = [0.1, 0.5, 0.9, 1.0]
N_BOOT = 1000
BLOOM = ["Re", "Un", "Ap", "An", "Ev"]
OUTCOMES = {"Total": "PosP_Total", **{b: f"PosP_{b}" for b in BLOOM}}
GROUPS = {"G1": ["X2", "X3", "X4", "X5", "X6"], "G2": ["X1"],
          "G3": ["X7", "X8", "X11", "X15.1", "X15.2", "X15.3", "X15.4", "X15.5"],
          "G4": ["X13", "X14", "X16"], "G5": ["X9", "X10"], "G6": ["X17", "X18"], "G7": ["X19", "X20"]}
G = list(GROUPS)
FACTORS = [f for g in GROUPS.values() for f in g]
NOMINAL = ["X9", "X10", "X14", "X16", "X17"]
BINARY = ["X1", "X15.1", "X15.2", "X15.3", "X15.4", "X15.5", "X18"]
SCHOOL = ["X19", "X20"]
NUMERIC = [f for f in FACTORS if f not in NOMINAL + BINARY]
ROUND_HALF, ROUND_INT = ["X3", "X4"], ["X5", "X6", "X7", "X11", "X13"]
MODELS = ["B0", "B1", "M1", "M2-U", "M2-T", "M2-G1", "M2-S", "M2-L", "M3-U", "M3-T", "M4-U", "M4-T", "M5-U", "M5-T"]
N_CAND = 300
DEFAULT = {"groups": GROUPS, "syn_weight": 0.5, "downstream": "en", "frac": 1.0}
XGB_FIXED = dict(learning_rate=0.03, subsample=0.8, colsample_bytree=0.8, min_child_weight=5, n_jobs=1)


def prepare(df):
    X = df[FACTORS].copy().astype(float)
    X["X17"] = X["X17"].replace({3: 8, 4: 8, 5: 8})
    X["X8"] = np.log(X["X8"])
    return X


def transformer(cols):
    num = [c for c in cols if c not in NOMINAL]
    nom = [c for c in cols if c in NOMINAL]
    return ColumnTransformer([("num", StandardScaler(), num),
                              ("nom", OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False), nom)])


def feature_groups(ct, groups):
    factors = [f for v in groups.values() for f in v]
    names = [n.split("__", 1)[1] for n in ct.get_feature_names_out()]
    var = [n if n in factors else n.rsplit("_", 1)[0] for n in names]
    return np.array([[v in groups[g] for v in var] for g in groups])  # groups x features


def multipliers(ct, groups, w):
    """Column multipliers w_g / p_g for the columns of a fitted transformer (1 when w is None)."""
    if w is None:
        return 1.0
    gsize = np.array([len(v) for v in groups.values()], float)
    return feature_groups(ct, groups).T.astype(float) @ (w / gsize)


def alpha_grid(Z, y, l1, n=100, eps=1e-3):
    """The alpha path of ElasticNetCV (n values from alpha_max down to eps x alpha_max)."""
    amax = np.abs((Z - Z.mean(0)).T @ (y - y.mean())).max() / (len(y) * l1)
    return np.geomspace(max(amax, 1e-12), max(amax, 1e-12) * eps, n)


def fit_cv(X, y, cols, seed, kind, groups=None, w=None):
    """Downstream learner on the columns cols of the data frame X, tuned by inner 3-fold CV in which the
    encoding (scaling, one-hot) and the column multipliers of M5 are refitted on each inner training part
    (27 Nov 2026: before, they were fitted once on the whole outer training fold). Elastic net: l1_ratio
    from L1_RATIOS and the alpha path of ElasticNetCV (computed on the whole outer training fold, as
    ElasticNetCV does), lowest mean inner MSE; XGBoost: grid over max_depth and n_estimators.
    Returns (model fitted on all of X, hyperparameters, transformer fitted on all of X, multipliers)."""
    inner = list(KFold(N_INNER, shuffle=True, random_state=seed).split(X))
    if kind != "en":
        pipe = Pipeline([("ct", transformer(cols)), ("xgb", xgb.XGBRegressor(**XGB_FIXED, random_state=seed))])
        gs = GridSearchCV(pipe, {"xgb__max_depth": [2, 3, 4], "xgb__n_estimators": [200, 500]}, cv=inner,
                          scoring="neg_mean_squared_error", n_jobs=1).fit(X[cols], y)
        best = gs.best_estimator_
        return best.named_steps["xgb"], {k.split("__")[1]: v for k, v in gs.best_params_.items()}, \
            best.named_steps["ct"], 1.0
    ct = transformer(cols).fit(X[cols])
    c = multipliers(ct, groups, w)
    Z = ct.transform(X[cols]) * c
    parts = []
    for itr, iva in inner:
        cti = transformer(cols).fit(X.iloc[itr][cols])
        ci = multipliers(cti, groups, w)
        Zi, Zv = cti.transform(X.iloc[itr][cols]) * ci, cti.transform(X.iloc[iva][cols]) * ci
        parts.append((Zi - Zi.mean(0), y[itr] - y[itr].mean(), Zv - Zi.mean(0), y[iva] - y[itr].mean()))
    best = (np.inf, None, None)
    for l1 in L1_RATIOS:
        alphas = alpha_grid(Z, y, l1)
        mse = np.zeros(len(alphas))
        for Zi, yi, Zv, yv in parts:
            _, coefs, _ = enet_path(Zi, yi, l1_ratio=l1, alphas=alphas, max_iter=50000)
            mse += ((yv[:, None] - Zv @ coefs) ** 2).mean(0) / len(parts)
        i = int(np.argmin(mse))
        if mse[i] < best[0]:
            best = (mse[i], alphas[i], l1)
    params = {"alpha": best[1], "l1_ratio": best[2]}
    return ElasticNet(**params, max_iter=50000).fit(Z, y), params, ct, c


def fit_fixed(Z, y, sw, params, kind, seed):
    if kind == "en":
        return ElasticNet(**params, max_iter=50000).fit(Z, y, sample_weight=sw)
    return xgb.XGBRegressor(**XGB_FIXED, **params, random_state=seed).fit(Z, y, sample_weight=sw)


def group_dist(XA, XB, ranges, groups):
    """Gower distance averaged within each group: (na, nb, n_groups)."""
    out = np.zeros((len(XA), len(XB), len(groups)))
    for gi, vs in enumerate(groups.values()):
        acc = np.zeros((len(XA), len(XB)))
        for v in vs:
            a, b = XA[v].to_numpy()[:, None], XB[v].to_numpy()[None, :]
            if v in NUMERIC:
                acc += np.minimum(np.abs(a - b) / ranges[v], 1.0)
            else:
                acc += a != b
        out[:, :, gi] = acc / len(vs)
    return out


def knn_predict(Dq, y, w, k):
    D = Dq @ w
    idx = np.argpartition(D, k - 1, axis=1)[:, :k]
    d = np.take_along_axis(D, idx, 1)
    h = 1.0 / (d + 0.001)
    return (h * y[idx]).sum(1) / h.sum(1)


def ranges_of(X, factors):
    return {v: max(X[v].max() - X[v].min(), 1e-9) for v in factors if v in NUMERIC}


def inner_dists(X, groups, seed):
    """Inner 3-fold splits of X with validation x training group distances, each computed with the
    variable ranges of its own inner training part (27 Nov 2026: before, the ranges of the whole outer
    training fold were used)."""
    factors = [v for vs in groups.values() for v in vs]
    out = []
    for tr, va in KFold(N_INNER, shuffle=True, random_state=seed).split(X):
        Xi = X.iloc[tr]
        out.append((tr, va, group_dist(X.iloc[va], Xi, ranges_of(Xi, factors), groups)))
    return out


def choose_k(inner, y, w):
    """k from KS with the lowest inner-CV RMSE; inner from inner_dists. w is one weight vector, or a list
    with one vector per inner fold (M2-S, whose weights are estimated on each inner training part)."""
    ws = w if isinstance(w, list) else [w] * len(inner)
    err = {k: [] for k in KS}
    for (tr, va, Dq), w in zip(inner, ws):
        for k in KS:
            p = knn_predict(Dq, y[tr], w, min(k, len(tr)))
            err[k].append(np.sqrt(np.mean((y[va] - p) ** 2)))
    return min(KS, key=lambda k: (np.mean(err[k]), k))


def learn_weights(inner, y, cands):
    """M2-L: the (weights, k) pair with the lowest inner-CV RMSE over candidate weight vectors."""
    best = (np.inf, None, None)
    for w in cands:
        for k in KS:
            e = np.mean([np.sqrt(np.mean((y[va] - knn_predict(Dq, y[tr], w, min(k, len(tr)))) ** 2))
                         for tr, va, Dq in inner])
            if e < best[0]:
                best = (e, w, k)
    return best[1], best[2]


def group_shares(beta, Ztr, member):
    """Each group's share of the mean absolute contribution c_g of a linear model in the training data."""
    mu = Ztr.mean(0)
    s = np.array([np.abs((Ztr - mu)[:, m] @ beta[m]).mean() for m in member])
    return s / s.sum() if s.sum() > 0 else np.full(len(member), 1 / len(member))


def make_synthetic(Xtr, Dtt, n, rng):
    """Synthetic predictors from training rows; returns frame and provenance (prototype, partner, u)."""
    deq = Dtt.mean(2).copy()
    np.fill_diagonal(deq, np.inf)
    nn = np.argsort(deq, axis=1)[:, :5]
    p = rng.integers(0, len(Xtr), n)
    q = nn[p, rng.integers(0, 5, n)]
    u = rng.random(n)
    base = Xtr.iloc[p].reset_index(drop=True).copy()
    part = Xtr.iloc[q].reset_index(drop=True)
    for v in [c for c in Xtr.columns if c in NUMERIC and c not in SCHOOL]:
        base[v] = base[v] + u * (part[v] - base[v])
    half = [c for c in ROUND_HALF if c in Xtr.columns]
    ints = [c for c in ROUND_INT if c in Xtr.columns]
    base[half] = (base[half] * 2).round() / 2
    base[ints] = base[ints].round()
    return base, np.column_stack([p, q, u])


def m4_predict(beta, Ztr, Zte, ytr, member, w):
    mu = Ztr.mean(0)
    Ctr = np.stack([(Ztr - mu)[:, m] @ beta[m] for m in member], 1)
    Cte = np.stack([(Zte - mu)[:, m] @ beta[m] for m in member], 1)
    s = np.abs(Ctr).mean(0)
    if s.sum() == 0:
        return np.full(len(Zte), ytr.mean())
    s = s / s.sum()
    ratio = np.where(s > 0, w / np.where(s > 0, s, 1), 0.0)
    u_tr, u_te = Ctr @ ratio, Cte @ ratio
    yc = ytr - ytr.mean()
    lam = (yc @ u_tr) / (u_tr @ u_tr) if (u_tr @ u_tr) > 0 else 0.0
    return ytr.mean() + lam * u_te


def m3_fit_predict(ct, params, Xtr, ytr, Xsyn, ysyn, Xte, cfg, seed):
    Ztr, Zte = ct.transform(Xtr), ct.transform(Xte)
    if len(Xsyn):
        Z = np.vstack([Ztr, ct.transform(Xsyn)])
        y = np.concatenate([ytr, ysyn])
        sw = np.concatenate([np.ones(len(ytr)), np.full(len(ysyn), cfg["syn_weight"])])
    else:
        Z, y, sw = Ztr, ytr, None
    return fit_fixed(Z, y, sw, params, cfg["downstream"], seed).predict(Zte)


def run_fold(f, tr, te, X, Y, weights, cfg):
    warnings.filterwarnings("ignore")
    groups, kind = cfg["groups"], cfg["downstream"]
    factors = [v for vs in groups.values() for v in vs]
    if cfg["frac"] < 1:
        tr = np.sort(np.random.default_rng([SEED, f, 7]).choice(tr, int(round(cfg["frac"] * len(tr))), replace=False))
    Xtr, Xte = X.iloc[tr][factors].reset_index(drop=True), X.iloc[te][factors].reset_index(drop=True)
    ranges = ranges_of(Xtr, factors)
    Dtt = group_dist(Xtr, Xtr, ranges, groups)  # synthetic records' neighbours (training data only)
    Dte = group_dist(Xte, Xtr, ranges, groups)
    inner_knn = inner_dists(Xtr, groups, SEED + f)  # choice of k and of M2-L weights
    ct = transformer(factors).fit(Xtr)
    member = feature_groups(ct, groups)
    Ztr, Zte = ct.transform(Xtr), ct.transform(Xte)
    eq = np.full(len(groups), 1 / len(groups))
    w_g1 = np.array([g == "G1" for g in groups], float)
    cands = np.vstack([eq, np.random.default_rng([SEED, f, 3000]).dirichlet(np.ones(len(groups)), N_CAND)])
    wlog = []

    # synthetic predictors for the outer fit: nested sets (smaller r = first rows), shared by all outcomes
    n_max = int(round(max(RATIOS) * len(tr)))
    syn_outer = []
    for s in range(N_SEEDS_OUTER):
        xs, prov = make_synthetic(Xtr, Dtt, n_max, np.random.default_rng([SEED, f, 1000 + s]))
        syn_outer.append((xs, prov, group_dist(xs, Xtr, ranges, groups)))
    inner = list(KFold(N_INNER, shuffle=True, random_state=SEED + f).split(tr))
    inner_data = []
    for i, (itr, iva) in enumerate(inner):
        Xi = Xtr.iloc[itr].reset_index(drop=True)
        rng_i = ranges_of(Xi, factors)
        Dii = group_dist(Xi, Xi, rng_i, groups)
        cti = transformer(factors).fit(Xi)
        n_i = int(round(max(RATIOS) * len(itr)))
        syn_i = []
        for s in range(N_SEEDS_INNER):
            xs, _ = make_synthetic(Xi, Dii, n_i, np.random.default_rng([SEED, f, 100 + 10 * i + s]))
            syn_i.append((xs, group_dist(xs, Xi, rng_i, groups)))
        inner_data.append((itr, iva, Xi, inner_dists(Xi, groups, SEED + f), cti, syn_i))
    if not all(np.array_equal(a[0], b[0]) for a, b in zip(inner_data, inner_knn)):
        raise RuntimeError("inner folds of M3 and of the nearest-neighbour models differ")

    res, preds, choice = [], {}, []
    for o, y in Y.items():
        ytr, yte = y[tr], y[te]
        wT = weights[o]
        P = {"B0": np.full(len(te), ytr.mean())}
        b1, _, ct1, _ = fit_cv(Xtr, ytr, GROUPS["G1"], SEED + f, "en")
        P["B1"] = b1.predict(ct1.transform(Xte[GROUPS["G1"]]))
        m1, params, _, _ = fit_cv(Xtr, ytr, factors, SEED + f, kind)  # its transformer equals ct
        P["M1"] = m1.predict(Zte)
        ks = {}
        for tag, w in (("U", eq), ("T", wT)):
            ks[tag] = choose_k(inner_knn, ytr, w)
            P[f"M2-{tag}"] = knn_predict(Dte, ytr, w, ks[tag])
            if kind == "en":
                P[f"M4-{tag}"] = m4_predict(m1.coef_, Ztr, Zte, ytr, member, w)
                m5, _, ct5, c5 = fit_cv(Xtr, ytr, factors, SEED + f, "en", groups, w)
                P[f"M5-{tag}"] = m5.predict(ct5.transform(Xte) * c5)
        P["M2-G1"] = knn_predict(Dte, ytr, w_g1, choose_k(inner_knn, ytr, w_g1))
        w_l, k_l = learn_weights(inner_knn, ytr, cands)
        P["M2-L"] = knn_predict(Dte, ytr, w_l, k_l)
        wlog.append([o, f, "M2-L", k_l, *w_l])

        inner_err = {(tag, r): [] for tag in ("U", "T") for r in RATIOS}
        w_s_inner = []  # M2-S weights from M1 refitted on each inner training part (2 Dec 2026)
        for itr, iva, Xi, inner_i, cti, syn_i in inner_data:
            yi, yv = ytr[itr], ytr[iva]
            m1_i, pi, _, _ = fit_cv(Xi, yi, factors, SEED + f, kind)
            if kind == "en":
                w_s_inner.append(group_shares(m1_i.coef_, cti.transform(Xi), feature_groups(cti, groups)))
            for tag, w in (("U", eq), ("T", wT)):
                k_i = choose_k(inner_i, yi, w)
                for r in RATIOS:
                    n_r = int(round(r * len(itr)))
                    errs = []
                    for xs, Dsi in syn_i:
                        ys = knn_predict(Dsi[:n_r], yi, w, k_i) if n_r else np.empty(0)
                        p = m3_fit_predict(cti, pi, Xi, yi, xs.iloc[:n_r], ys, Xtr.iloc[iva], cfg, SEED + f)
                        errs.append(np.sqrt(np.mean((yv - p) ** 2)))
                    inner_err[(tag, r)].append(np.mean(errs))
        if kind == "en":
            # M2-S: k chosen with weights that each inner fold estimates from its own training part, so no
            # inner validation record informs the weights it is scored with; the final weights come from M1
            w_s = group_shares(m1.coef_, Ztr, member)
            k_s = choose_k(inner_knn, ytr, w_s_inner)
            P["M2-S"] = knn_predict(Dte, ytr, w_s, k_s)
            wlog.append([o, f, "M2-S", k_s, *w_s])
        fixed, best = {}, {}
        for tag, w in (("U", eq), ("T", wT)):
            best[tag] = min(RATIOS, key=lambda r: (np.mean(inner_err[(tag, r)]), r))
            for r in RATIOS:
                n_r = int(round(r * len(tr)))
                ps = []
                for xs, prov, Dst in syn_outer:
                    ys = knn_predict(Dst[:n_r], ytr, w, ks[tag]) if n_r else np.empty(0)
                    ps.append(m3_fit_predict(ct, params, Xtr, ytr, xs.iloc[:n_r], ys, Xte, cfg, SEED + f))
                fixed[(tag, r)] = np.array(ps)
                rr = np.sqrt(((fixed[(tag, r)] - yte) ** 2).mean(1)).mean()
                res.append([o, f, f"M3-{tag} fixed r={r}", rr, np.nan, np.nan, np.nan])
            ps = fixed[(tag, best[tag])]
            P[f"M3-{tag}"] = ps.mean(0)
            seed_rmse = np.sqrt(((ps - yte) ** 2).mean(1))
            choice.append([o, f, tag, best[tag], ks[tag], seed_rmse.mean(), seed_rmse.std()])
        for m, p in P.items():
            if m.startswith("M3"):
                rmse = np.sqrt(((fixed[(m[-1], best[m[-1]])] - yte) ** 2).mean(1)).mean()  # mean over seeds
            else:
                rmse = np.sqrt(np.mean((yte - p) ** 2))
            r2 = 1 - np.sum((yte - p) ** 2) / np.sum((yte - yte.mean()) ** 2)
            res.append([o, f, m, rmse, np.mean(np.abs(yte - p)), r2, np.mean(p - yte)])
            preds[(o, m)] = p
    prov = np.vstack([np.column_stack([np.full(len(pv), f), np.full(len(pv), s), tr[pv[:, 0].astype(int)],
                                       tr[pv[:, 1].astype(int)], pv[:, 2]])
                      for s, (_, pv, _) in enumerate(syn_outer)])
    return f, te, res, preds, choice, prov, wlog


def run(X, Y, weights, cfg=None, n_jobs=-1):
    """Returns fold metrics R, M3 choices C, out-of-fold predictions, synthetic provenance, and the
    weights used by M2-L and M2-S in each fold (W)."""
    cfg = {**DEFAULT, **(cfg or {})}
    folds = list(RepeatedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=SEED).split(X))
    outs = Parallel(n_jobs=n_jobs, verbose=0)(
        delayed(run_fold)(f, tr, te, X, Y, weights, cfg) for f, (tr, te) in enumerate(folds))
    res, choice, prov, wrows = [], [], [], []
    oof = {}
    for f, te, r, p, c, pv, wl in outs:
        res += r
        choice += c
        prov.append(pv)
        wrows += wl
        for key, v in p.items():
            oof.setdefault(key, np.full((N_REPEATS, len(X)), np.nan))[f // N_SPLITS, te] = v
    R = pd.DataFrame(res, columns=["Outcome", "Fold", "Model", "RMSE", "MAE", "R2", "Bias"])
    C = pd.DataFrame(choice, columns=["Outcome", "Fold", "Variant", "Chosen_r", "Chosen_k", "RMSE_mean_seeds",
                                      "RMSE_sd_seeds"])
    W = pd.DataFrame(wrows, columns=["Outcome", "Fold", "Model", "k", *list(cfg["groups"])])
    return R, C, oof, np.vstack(prov), W


def corrected_t(d, k=N_SPLITS * N_REPEATS, ratio=1 / (N_SPLITS - 1)):
    sd = np.std(d, ddof=1)
    if sd == 0:
        return np.nan, np.nan
    t = d.mean() / (sd * np.sqrt(1 / k + ratio))
    return t, 2 * stats.t.sf(abs(t), k - 1)


def corrected_ci(d, k=N_SPLITS * N_REPEATS, ratio=1 / (N_SPLITS - 1), level=0.95):
    """Interval matching corrected_t: mean +/- t_(k-1) x sd x sqrt(1/k + n_test/n_train)."""
    half = stats.t.ppf(0.5 + level / 2, k - 1) * np.std(d, ddof=1) * np.sqrt(1 / k + ratio)
    return d.mean() - half, d.mean() + half


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(running, 1.0)
    return adj


CONTRASTS = [("Delta_data", "M1", "M3-T"), ("Delta_teacher", "M3-U", "M3-T"),
             ("M4T_minus_M3T", "M4-T", "M3-T"), ("M2U_minus_M2T", "M2-U", "M2-T"),
             ("M4U_minus_M4T", "M4-U", "M4-T"), ("M1_minus_B1", "B1", "M1"), ("B0_minus_M1", "B0", "M1"),
             ("M5U_minus_M5T", "M5-U", "M5-T"), ("M1_minus_M5T", "M1", "M5-T"), ("M3T_minus_M5T", "M3-T", "M5-T"),
             ("M2G1_minus_M2T", "M2-G1", "M2-T"), ("M2S_minus_M2T", "M2-S", "M2-T"), ("M2L_minus_M2T", "M2-L", "M2-T")]


def contrast_table(R, oof, Y, rng):
    rows = []
    for o in Y:
        y = Y[o]
        boot_idx = rng.integers(0, len(y), (N_BOOT, len(y)))
        for name, a, b in CONTRASTS:
            if (o, a) not in oof or (o, b) not in oof:
                continue
            ra = R[(R.Outcome == o) & (R.Model == a)].sort_values("Fold").RMSE.to_numpy()
            rb = R[(R.Outcome == o) & (R.Model == b)].sort_values("Fold").RMSE.to_numpy()
            d = ra - rb
            t, p = corrected_t(d)
            mse_a = np.nanmean((oof[(o, a)] - y) ** 2, 0)
            mse_b = np.nanmean((oof[(o, b)] - y) ** 2, 0)
            bd = np.sqrt(mse_a[boot_idx].mean(1)) - np.sqrt(mse_b[boot_idx].mean(1))
            rows.append([o, name, a, b, d.mean(), d.mean() / ra.mean() * 100, t, p, *np.percentile(bd, [2.5, 97.5]),
                         *corrected_ci(d)])
    Cm = pd.DataFrame(rows, columns=["Outcome", "Contrast", "A", "B", "RMSE_A_minus_B", "Pct_of_A", "t_corrected",
                                     "p", "Boot_lo", "Boot_hi", "CI_t_lo", "CI_t_hi"])
    Cm["p_holm_bloom"] = np.nan
    for name in Cm.Contrast.unique():
        m = (Cm.Contrast == name) & Cm.Outcome.isin(BLOOM)
        if m.any():
            Cm.loc[m, "p_holm_bloom"] = holm(Cm.loc[m, "p"])
    return Cm


def load(data_csv, weights_csv, source="core"):
    df = pd.read_csv(data_csv, encoding="utf-8-sig")
    W = pd.read_csv(weights_csv, encoding="utf-8-sig")
    X = prepare(df)
    Y = {o: df[c].to_numpy(float) * 100 for o, c in OUTCOMES.items()}
    w = W[W.Source == source].set_index("Level")
    weights = {o: w.loc[o, G].to_numpy(float) for o in OUTCOMES}
    return df, X, Y, weights, int(w.n_teachers.iloc[0])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    df, X, Y, weights, n_t = load(sys.argv[1], sys.argv[2])
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    n_jobs = int(sys.argv[4]) if len(sys.argv) > 4 else -1
    print(f"students {len(df)} | outer folds {N_SPLITS * N_REPEATS} | outcomes {list(OUTCOMES)} | core weights n = {n_t}")
    R, C, oof, prov, W = run(X, Y, weights, n_jobs=n_jobs)
    R.to_csv(out / "fold_metrics.csv", index=False, encoding="utf-8-sig")
    W.to_csv(out / "m2_data_weights.csv", index=False, encoding="utf-8-sig")
    C.to_csv(out / "m3_choices.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(prov, columns=["Fold", "Seed", "Prototype_row", "Partner_row", "u"]).astype(
        {"Fold": int, "Seed": int, "Prototype_row": int, "Partner_row": int}).to_csv(
        out / "synthetic_provenance.csv", index=False, encoding="utf-8-sig")
    np.savez_compressed(out / "oof_predictions.npz", **{f"{o}|{m}": v for (o, m), v in oof.items()},
                        student_id=df.Student_ID.to_numpy(str))

    summ = R.groupby(["Outcome", "Model"])[["RMSE", "MAE", "R2", "Bias"]].agg(["mean", "std"])
    summ.columns = [f"{a}_{b}" for a, b in summ.columns]
    summ = summ.reset_index()
    summ.to_csv(out / "summary.csv", index=False, encoding="utf-8-sig")
    print("\nmean over 25 outer folds (RMSE on a 0-100 scale)")
    for o in OUTCOMES:
        s = summ[summ.Outcome == o].set_index("Model")
        print(f"\n[{o}]")
        print(s.loc[MODELS + [m for m in s.index if "fixed" in m],
                    ["RMSE_mean", "RMSE_std", "MAE_mean", "R2_mean", "Bias_mean"]].round(3).to_string())
    Cm = contrast_table(R, oof, Y, np.random.default_rng(SEED))
    Cm.to_csv(out / "contrasts.csv", index=False, encoding="utf-8-sig")
    print("\ncontrasts (positive = B has lower RMSE); bootstrap CI over students, conditional on fitted models")
    print(Cm.round(4).to_string(index=False))
    print("\nM3: share of outer folds choosing each r (Total), and chosen k for M2")
    ct = C[C.Outcome == "Total"]
    print(pd.crosstab(ct.Variant, ct.Chosen_r, normalize="index").round(2).to_string())
    print(pd.crosstab(ct.Variant, ct.Chosen_k).to_string())
    print("\nM3 spread over the 10 synthetic seeds (Total): mean SD of RMSE",
          ct.groupby("Variant").RMSE_sd_seeds.mean().round(4).to_dict())


if __name__ == "__main__":
    main()

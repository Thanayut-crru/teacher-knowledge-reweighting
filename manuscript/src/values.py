"""Values, tables and claim checks for manuscript.md, read from D:\\Arkamath\\results.

Every number in the text written as <<key>> comes from V. TABLES holds the result tables built from
results\\07_figures_tables. CLAIMS lists statements made in the prose with a check that they still
hold; build_docx.py prints any that fail.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RES = Path(__file__).resolve().parents[2] / "results"
BLOOM = ["Re", "Un", "Ap", "An", "Ev"]
G = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]


def _csv(p):
    return pd.read_csv(RES / p, encoding="utf-8-sig")


def f2(x):
    return f"{x:.2f}"


def p_txt(p):
    return "*p* < .001" if p < 0.001 else f"*p* = {p:.3f}".replace("0.", ".", 1)


def p_num(p):
    return "< .001" if p < 0.001 else f"{p:.3f}".replace("0.", ".", 1)


V, CLAIMS = {}, []
summ = _csv("04_models/summary.csv").set_index(["Outcome", "Model"])
con = _csv("04_models/contrasts.csv").set_index(["Outcome", "Contrast"])
cho = _csv("04_models/m3_choices.csv")
data = _csv("02_dataset/analysis_data.csv")
sr = _csv("05_sensitivity/scenario_rmse.csv")
sk = _csv("05_sensitivity/scenario_contrasts.csv")
wts = _csv("03_teacher_weights/weights.csv")
wu = _csv("03_teacher_weights/weights_uncertainty.csv")
tv = _csv("06_explain/teacher_vs_model.csv")
ag = _csv("06_explain/agreement.csv")

# sample
V["n.students"] = str(len(data))
V["n.excluded"] = "11"
V["girls.pct"] = f"{(data.X1 == 2).mean() * 100:.1f}%"
eth = data.X17.map({1: "Akha", 2: "Lahu", 6: "Chinese Haw", 7: "Tai Yai"}).fillna("Other").value_counts()
for k in ("Akha", "Lahu", "Chinese Haw", "Tai Yai", "Other"):
    V[f"eth.{k}"] = f"{eth[k] / len(data) * 100:.1f}%"
V["post.total.mean"] = f"{data.PosP_Total.mean() * 100:.1f}"
V["post.total.sd"] = f"{data.PosP_Total.std() * 100:.1f}"
V["pre.total.mean"] = f"{data.PreP_Total.mean() * 100:.1f}"
V["pre.total.sd"] = f"{data.PreP_Total.std() * 100:.1f}"
tot = pd.DataFrame({c: data[[f"Pos{b}{c}" for b in BLOOM]].sum(axis=1) for c in range(1, 5)}).corr()
r123 = [tot.loc[1, 2], tot.loc[1, 3], tot.loc[2, 3]]
r4 = [tot.loc[1, 4], tot.loc[2, 4], tot.loc[3, 4]]
V["r.ch123"] = f"{min(r123):.2f} to {max(r123):.2f}"
V["r.ch4"] = f"{min(r4):.2f} to {max(r4):.2f}"
V["n.core.weights"] = str(int(wts[wts.Source == "core"].n_teachers.iloc[0]))
V["n.wider.weights"] = str(int(wts[wts.Source == "wider"].n_teachers.iloc[0]))
V["n.combined.weights"] = str(int(wts[wts.Source == "combined"].n_teachers.iloc[0]))
V["n.near.weights"] = str(int(wts[wts.Source == "core_near"].n_teachers.iloc[0]))

# quality of the school score records (check 01, item-level sheets of all 432 students)
tq = _csv("01_item_files/test_quality.csv").set_index("Test")
bv = _csv("01_item_files/block_variance.csv").set_index("Test")
tp = _csv("01_item_files/test_pairs.csv").set_index(["Test_a", "Test_b"])


def neg(x, d=2):
    return f"{x:.{d}f}".replace("-", "−")


kr_post = [tq.loc[f"Pos{u}", "KR20_total"] for u in range(1, 5)]
V["kr20.post"] = ", ".join(f"{x:.2f}" for x in kr_post[:3]) + f", and {kr_post[3]:.2f}"
lev = [f"KR20_{b}" for b in BLOOM]
kr_lev123 = tq.loc[["Pos1", "Pos2", "Pos3"], lev].to_numpy()
kr_lev4 = tq.loc["Pos4", lev].to_numpy(dtype=float)
V["kr20.lev.neg"] = f"{neg(kr_lev123.min())} to {neg(kr_lev123.max())}"
V["kr20.lev.u4"] = f"{neg(kr_lev4.min())} to {neg(kr_lev4.max())}"
bv123 = bv.loc[["Pos1", "Pos2", "Pos3"], "Ratio"]
V["blockvar.123"] = f"{bv123.min() * 100:.0f}% to {bv123.max() * 100:.0f}%"
pairs = tp.loc[[("Pos1", "Pos2"), ("Pos1", "Pos3"), ("Pos2", "Pos3")]]
V["agree.123"] = f"{pairs.Identical_items.min() * 100:.0f}% to {pairs.Identical_items.max() * 100:.0f}%"
V["agree.123.exp"] = f"{pairs.Expected_if_independent.min() * 100:.0f}% to {pairs.Expected_if_independent.max() * 100:.0f}%"
CLAIMS += [("KR-20 within every Bloom part of post-tests 1-3 is negative", (kr_lev123 < 0).all()),
           ("KR-20 of every post-test is below .70", all(x < 0.70 for x in kr_post)),
           ("variance of Bloom parts of post-tests 1-3 below that of independent items", (bv123 < 1).all()),
           ("post-test 4 parts behave as expected (block variance ratio >= 1)", bv.loc["Pos4", "Ratio"] >= 1),
           ("answers to post-tests 1-3 agree at least 25 points above independence",
            ((pairs.Identical_items - pairs.Expected_if_independent) > 0.25).all())]

# teacher weights for the total score
w = wu[(wu.Source == "core") & (wu.Level == "Total")].set_index("Group")
for g in G:
    V[f"w.{g}"] = f"{w.loc[g, 'Weight'] * 100:.1f}%"
    V[f"w.{g}.ci"] = f"{w.loc[g, 'Boot_lo'] * 100:.1f}–{w.loc[g, 'Boot_hi'] * 100:.1f}%"
ww = wu[(wu.Source == "wider") & (wu.Level == "Total")].set_index("Group")
for g in G:
    V[f"ww.{g}"] = f"{ww.loc[g, 'Weight'] * 100:.1f}%"
lv = wu[(wu.Source == "core") & wu.Level.isin(BLOOM)]
V["w.G1.levels"] = f"{lv[lv.Group == 'G1'].Weight.min() * 100:.1f}% to {lv[lv.Group == 'G1'].Weight.max() * 100:.1f}%"

# model performance
lab = {"M2-U": "M2U", "M2-T": "M2T", "M3-U": "M3U", "M3-T": "M3T", "M4-U": "M4U", "M4-T": "M4T",
       "M5-U": "M5U", "M5-T": "M5T", "M2-G1": "M2G1", "M2-S": "M2S", "M2-L": "M2L"}
for m in ["B0", "B1", "M1", "M2-U", "M2-T", "M2-G1", "M2-S", "M2-L", "M3-U", "M3-T", "M4-U", "M4-T", "M5-U", "M5-T"]:
    k = lab.get(m, m)
    V[f"rmse.{k}"] = f2(summ.loc[("Total", m), "RMSE_mean"])
    V[f"r2.{k}"] = f2(summ.loc[("Total", m), "R2_mean"])
    V[f"mae.{k}"] = f2(summ.loc[("Total", m), "MAE_mean"])
r1 = [summ.loc[(b, "M1"), "R2_mean"] for b in BLOOM]
V["r2.M1.levels"] = f"{min(r1):.2f} to {max(r1):.2f}"
best_lv = [b for b in BLOOM if summ.loc[(b, "M2-T"), "RMSE_mean"] <= summ.loc[(b, "M1"), "RMSE_mean"]]
names = {"Re": "Remembering", "Un": "Understanding", "Ap": "Applying", "An": "Analyzing", "Ev": "Evaluating"}
V["m2t.beats.m1.levels"] = ", ".join(names[b] for b in best_lv[:-1]) + (" and " if len(best_lv) > 1 else "") + names[best_lv[-1]]
CLAIMS.append(("M2-T matches or beats M1 at exactly three levels", len(best_lv) == 3))


def contrast(o, name, key):
    c = con.loc[(o, name)]
    V[f"{key}"] = f"{c.RMSE_A_minus_B:.3f}" if abs(c.RMSE_A_minus_B) < 0.1 else f2(c.RMSE_A_minus_B)
    V[f"{key}.pct"] = f"{c.Pct_of_A:.1f}%"
    d = 3 if abs(c.RMSE_A_minus_B) < 0.1 else 2  # interval from the corrected t statistic (amendment 3)
    V[f"{key}.ci"] = f"{neg(c.CI_t_lo, d)} to {neg(c.CI_t_hi, d)}"
    V[f"{key}.p"] = p_txt(c.p)
    return c


cd = contrast("Total", "Delta_data", "d.data")
ct = contrast("Total", "Delta_teacher", "d.teacher")
cm2 = contrast("Total", "M2U_minus_M2T", "d.m2")
cm4 = contrast("Total", "M4T_minus_M3T", "d.m4")
cb1 = contrast("Total", "M1_minus_B1", "d.b1")
contrast("Total", "M4U_minus_M4T", "d.m4ut")
cm5 = contrast("Total", "M1_minus_M5T", "d.m5")
cm5ut = contrast("Total", "M5U_minus_M5T", "d.m5ut")
croute = contrast("Total", "M3T_minus_M5T", "d.route")
V["d.m1.m5u"] = f2(summ.loc[("Total", "M1"), "RMSE_mean"] - summ.loc[("Total", "M5-U"), "RMSE_mean"])
fm = _csv("04_models/fold_metrics.csv")


def wins(a, b, o="Total"):
    ra = fm[(fm.Outcome == o) & (fm.Model == a)].sort_values("Fold").RMSE.to_numpy()
    rb = fm[(fm.Outcome == o) & (fm.Model == b)].sort_values("Fold").RMSE.to_numpy()
    return int((rb < ra).sum())


V["wins.m5"] = str(wins("M1", "M5-T"))

# comparators of M2-T (amendment 2) and random-weight reference distributions (script 08)
cg1 = contrast("Total", "M2G1_minus_M2T", "d.m2g1")
cs_ = contrast("Total", "M2S_minus_M2T", "d.m2s")
cl_ = contrast("Total", "M2L_minus_M2T", "d.m2l")
V["d.m2s.abs"], V["d.m2l.abs"] = f"{abs(cs_.RMSE_A_minus_B):.2f}", f"{abs(cl_.RMSE_A_minus_B):.2f}"
rm = {m: summ.loc[("Total", m), "RMSE_mean"] for m in ("M2-U", "M2-T", "M2-S", "M2-L")}
V["capture.S"] = f"{(rm['M2-U'] - rm['M2-T']) / (rm['M2-U'] - rm['M2-S']) * 100:.0f}%"
V["capture.L"] = f"{(rm['M2-U'] - rm['M2-T']) / (rm['M2-U'] - rm['M2-L']) * 100:.0f}%"
dw = _csv("04_models/m2_data_weights.csv")
dwt = dw[dw.Outcome == "Total"].groupby("Model")[G].mean()
V["wS.G1"], V["wS.G6"] = f"{dwt.loc['M2-S', 'G1'] * 100:.1f}%", f"{dwt.loc['M2-S', 'G6'] * 100:.1f}%"
V["wL.G1"], V["wL.G6"] = f"{dwt.loc['M2-L', 'G1'] * 100:.1f}%", f"{dwt.loc['M2-L', 'G6'] * 100:.1f}%"
ns = _csv("08_weight_null/null_summary.csv").set_index("Null")
for key, null in (("uni", "uniform"), ("fix", "fixed_G1")):
    V[f"null.{key}.n"] = str(int(ns.loc[null, "n_at_or_below_teacher"]))
    V[f"null.{key}.share"] = f"{(1 - ns.loc[null, 'share_at_or_below_teacher']) * 100:.1f}%"
    V[f"null.{key}.p"] = f"{ns.loc[null, 'p_empirical']:.3f}".replace("0.", ".", 1)
    V[f"null.{key}.median"] = f2(ns.loc[null, "RMSE_median"])
V["null.n"] = f"{int(ns.loc['uniform', 'n_draws']):,}"
CLAIMS += [("teacher weights beat prior-achievement-only kNN (p < .05)", cg1.RMSE_A_minus_B > 0 and cg1.p < 0.05),
           ("data-derived kNN weights not reliably better than teachers'", cs_.p > 0.05 and cl_.p > 0.05),
           ("data-derived kNN weights slightly better than teachers' (total)", cs_.RMSE_A_minus_B < 0 and cl_.RMSE_A_minus_B < 0),
           ("teachers beat at least 99% of uniform random weightings", ns.loc["uniform", "share_at_or_below_teacher"] <= 0.01),
           ("teachers beat at least 95% of fixed-G1 random weightings", ns.loc["fixed_G1", "share_at_or_below_teacher"] <= 0.05),
           ("teacher weights reproduce M2-T in script 08", abs(ns.loc["uniform", "RMSE_teacher"] - rm["M2-T"]) < 1e-9)]
lvm5 = con.loc[[(b, "M1_minus_M5T") for b in BLOOM]]
V["d.m5.levels"] = f"{lvm5.RMSE_A_minus_B.min():.2f} to {lvm5.RMSE_A_minus_B.max():.2f}"
V["d.m5.levels.holm"] = p_num(lvm5.p_holm_bloom.min())
CLAIMS += [("M5-T is the most accurate linear model for the total score",
            summ.loc[("Total", "M5-T"), "RMSE_mean"] == min(summ.loc[("Total", m), "RMSE_mean"]
                                                            for m in ("B1", "M1", "M3-U", "M3-T", "M4-U", "M4-T", "M5-U", "M5-T"))),
           ("reweighting EN gains less than 5% and is not significant", cm5.Pct_of_A < 5 and cm5.p > 0.05),
           ("teacher vs equal weights in reweighted EN not significant", cm5ut.p > 0.05),
           ("reweighting beats augmentation on EN, not significantly", croute.RMSE_A_minus_B > 0 and croute.p > 0.05),
           ("most of the M5 gain comes from group balancing (M1 - M5-U > M5-U - M5-T)",
            summ.loc[("Total", "M1"), "RMSE_mean"] - summ.loc[("Total", "M5-U"), "RMSE_mean"] > cm5ut.RMSE_A_minus_B),
           ("no Bloom-level M1 - M5-T significant after Holm", (lvm5.p_holm_bloom > 0.05).all())]
lvm2 = con.loc[[(b, "M2U_minus_M2T") for b in BLOOM]]
V["d.m2.levels"] = f"{lvm2.RMSE_A_minus_B.min():.2f} to {lvm2.RMSE_A_minus_B.max():.2f}"
V["d.m2.levels.pct"] = f"{lvm2.Pct_of_A.min():.1f}% to {lvm2.Pct_of_A.max():.1f}%"
V["d.m2.levels.holm"] = p_num(lvm2.p_holm_bloom.max())
lvd = con.loc[[(b, "Delta_data") for b in BLOOM]]
V["d.data.levels"] = f"{lvd.RMSE_A_minus_B.min():.3f} to {lvd.RMSE_A_minus_B.max():.3f}"
V["d.data.levels.holm"] = p_num(lvd.p_holm_bloom.min())
lvt = con.loc[[(b, "Delta_teacher") for b in BLOOM]]
V["d.teacher.levels.holm"] = p_num(lvt.p_holm_bloom.min())
lvm4 = con.loc[[(b, "M4T_minus_M3T") for b in BLOOM]]
V["d.m4.levels"] = f"{lvm4.RMSE_A_minus_B.min():.2f} to {lvm4.RMSE_A_minus_B.max():.2f}"
CLAIMS += [("synthetic records reduce M1 RMSE by less than 1%", cd.Pct_of_A < 1),
           ("Delta_data not significant", cd.p > 0.05),
           ("Delta_teacher not significant", ct.p > 0.05),
           ("teacher weights improve kNN for the total score (p < .001)", cm2.RMSE_A_minus_B > 0 and cm2.p < 0.001),
           ("teacher weights improve kNN at every level after Holm (p < .05)",
            (lvm2.RMSE_A_minus_B > 0).all() and (lvm2.p_holm_bloom < 0.05).all()),
           ("M4-T worse than M3-T for the total score", cm4.RMSE_A_minus_B > 0 and cm4.p < 0.05),
           ("non-academic groups add to prior achievement", cb1.RMSE_A_minus_B > 0 and cb1.p < 0.001),
           ("no Bloom-level Delta_data significant after Holm", (lvd.p_holm_bloom > 0.05).all())]
V["m2t.vs.m1"] = f2(summ.loc[("Total", "M2-T"), "RMSE_mean"] - summ.loc[("Total", "M1"), "RMSE_mean"])
ct_tot = cho[cho.Outcome == "Total"]
V["r.pos.T"] = f"{(ct_tot[ct_tot.Variant == 'T'].Chosen_r > 0).mean() * 100:.0f}%"
V["r.03.T"] = f"{(ct_tot[ct_tot.Variant == 'T'].Chosen_r == 0.3).mean() * 100:.0f}%"
V["r.zero.U"] = f"{(ct_tot[ct_tot.Variant == 'U'].Chosen_r == 0).mean() * 100:.0f}%"
V["seed.sd"] = f"{ct_tot.RMSE_sd_seeds.mean():.3f}"
fx = summ.loc["Total"]
fixedT = [fx.loc[f"M3-T fixed r={r}", "RMSE_mean"] for r in (0.1, 0.2, 0.3)]
V["fixed.T.range"] = f"{min(fixedT):.3f} to {max(fixedT):.3f}"
V["k.T"] = str(int(ct_tot[ct_tot.Variant == "T"].Chosen_k.mode().iloc[0]))
V["k.U"] = str(int(ct_tot[ct_tot.Variant == "U"].Chosen_k.mode().iloc[0]))

# sensitivity
srt, skt = sr[sr.Outcome == "Total"], sk[sk.Outcome == "Total"]


def srv(s, m):
    return srt[(srt.Scenario == s) & (srt.Model == m)].RMSE.item()


def skv(s, q, col="Value"):
    return skt[(skt.Scenario == s) & (skt.Quantity == q)][col].item()


V["frac50.M1"], V["frac50.M2T"], V["frac50.M2U"], V["frac50.M3T"] = (f2(srv("frac_0.5", m)) for m in ("M1", "M2-T", "M2-U", "M3-T"))
V["frac50.d.data"] = f"{skv('frac_0.5', 'Delta_data'):.3f}"
V["frac50.d.data.pct"] = f"{skv('frac_0.5', 'Delta_data') / srv('frac_0.5', 'M1') * 100:.1f}%"
V["frac50.d.m2"] = f2(skv("frac_0.5", "M2U_minus_M2T"))
V["xgb.M1"], V["xgb.M3T"] = f2(srv("xgboost", "M1")), f2(srv("xgboost", "M3-T"))
V["xgb.d.data"] = f"{skv('xgboost', 'Delta_data'):.3f}"
V["xgb.d.data.p"] = p_txt(skv("xgboost", "Delta_data", "p"))
V["frac50.M5T"], V["frac50.M5U"] = f2(srv("frac_0.5", "M5-T")), f2(srv("frac_0.5", "M5-U"))
V["frac75.M5T"], V["frac75.M1"] = f2(srv("frac_0.75", "M5-T")), f2(srv("frac_0.75", "M1"))
for fr, tag in (("frac_0.5", "frac50"), ("frac_0.75", "frac75")):
    V[f"{tag}.d.m5"] = f2(skv(fr, "M1_minus_M5T"))
    V[f"{tag}.d.m5.pct"] = f"{skv(fr, 'M1_minus_M5T') / srv(fr, 'M1') * 100:.1f}%"
    V[f"{tag}.d.m5.p"] = p_txt(skv(fr, "M1_minus_M5T", "p"))
    V[f"{tag}.d.m5ut"] = f2(skv(fr, "M5U_minus_M5T"))
V["frac50.d.route"] = f2(skv("frac_0.5", "M3T_minus_M5T"))
V["frac50.M2S"], V["frac50.M2L"] = f2(srv("frac_0.5", "M2-S")), f2(srv("frac_0.5", "M2-L"))
CLAIMS += [("at 50% data, teacher kNN weights match M2-S within 0.05 and beat M2-L",
            abs(srv("frac_0.5", "M2-S") - srv("frac_0.5", "M2-T")) < 0.05 and srv("frac_0.5", "M2-L") > srv("frac_0.5", "M2-T"))]
V["noG6.M1"] = f2(srv("no_G6", "M1"))
V["noG6.d.m2"] = f2(skv("no_G6", "M2U_minus_M2T"))
loo_k = skt[skt.Scenario.str.startswith("loo_")]
loo_r = srt[srt.Scenario.str.startswith("loo_")]
V["loo.M2T"] = f"{loo_r[loo_r.Model == 'M2-T'].RMSE.min():.2f} to {loo_r[loo_r.Model == 'M2-T'].RMSE.max():.2f}"
V["loo.d.m2"] = f"{loo_k[loo_k.Quantity == 'M2U_minus_M2T'].Value.min():.2f} to {loo_k[loo_k.Quantity == 'M2U_minus_M2T'].Value.max():.2f}"
V["wider.M2T"] = f2(srv("weights_wider (n=75)", "M2-T"))
V["combined.M2T"] = f2(srv("weights_combined (n=87)", "M2-T"))
allm2 = skt[skt.Quantity == "M2U_minus_M2T"]
alld = skt[skt.Quantity == "Delta_data"]
V["sens.d.m2.range"] = f"{allm2.Value.min():.2f} to {allm2.Value.max():.2f}"
V["sens.d.data.max"] = f"{alld.Value.max():.3f}"
allm5 = skt[skt.Quantity == "M1_minus_M5T"]
V["sens.d.m5.range"] = f"{allm5.Value.min():.2f} to {allm5.Value.max():.2f}"
V["sens.d.m5.pmin"] = p_num(allm5.p.min())
CLAIMS += [("reweighting EN improves on M1 in every scenario but never significantly",
            (allm5.Value > 0).all() and (allm5.p > 0.05).all()),
           ("reweighting EN gains grow as training data shrink (100% < 75% < 50%)",
            skv("base", "M1_minus_M5T") < skv("frac_0.75", "M1_minus_M5T") < skv("frac_0.5", "M1_minus_M5T")),
           ("teacher-specific EN gain grows as data shrink",
            skv("base", "M5U_minus_M5T") < skv("frac_0.75", "M5U_minus_M5T") < skv("frac_0.5", "M5U_minus_M5T")),
           ("at 50% data M5-T is the most accurate model shown",
            srv("frac_0.5", "M5-T") < min(srv("frac_0.5", m) for m in ("M1", "M2-T", "M3-T", "M5-U"))),
           ("augmentation gain at most 0.5% of M1 in every scenario",
            all(skv(s, "Delta_data") / srv(s, "M1") < 0.005 for s in skt.Scenario.unique() if not s.startswith("loo_")))]
CLAIMS += [("teacher weights improve kNN in every sensitivity scenario (p <= .001)",
            (allm2.Value > 0).all() and (allm2.p <= 0.001).all()),
           ("synthetic records never significant in any scenario", (alld.p > 0.05).all()),
           ("XGBoost M1 is the most accurate model", srv("xgboost", "M1") < summ.loc[("Total", "M1"), "RMSE_mean"]),
           ("M2-T within 0.05 of M1 at 50% training data", srv("frac_0.5", "M2-T") - srv("frac_0.5", "M1") < 0.05),
           ("core teachers' weights give a better M2-T than the wider group's",
            summ.loc[("Total", "M2-T"), "RMSE_mean"] < srv("weights_wider (n=75)", "M2-T"))]
s3r = _csv("03_teacher_weights/section3_rule_a.csv").set_index("Group")
CLAIMS.append(("section 3 ranks prior achievement first and ethnicity second in both groups",
               all(list(s3r.loc[g, [f"Score_{x}" for x in G]].sort_values(ascending=False).index[:2])
                   == ["Score_G1", "Score_G6"] for g in ("core", "wider"))))
CLAIMS.append(("ethnic groups merged into other each have fewer than 20 students",
               all((data.X17 == c).sum() < 20 for c in (3, 4, 5))))

# explanations and agreement
t = tv[tv.Outcome == "Total"].set_index("Group")
for g in G:
    V[f"shap.{g}"] = f"{t.loc[g, 'SHAP_pct']:.1f}%"
    V[f"perm.{g}"] = f"{t.loc[g, 'Permutation_pct']:.1f}%"
per = ag[ag.Teachers.str.startswith("core per teacher")].set_index("Outcome")
V["rho.teacher.total"] = f2(per.loc["Total", "Spearman"])
V["rho.teacher.levels"] = f"{per.loc[BLOOM, 'Spearman'].min():.2f} to {per.loc[BLOOM, 'Spearman'].max():.2f}"
V["rho.teacher.pmax"] = p_num(per.p_perm_median.max())
V["kendallW.range"] = f"{per.Kendall_W_ties.min():.2f} to {per.Kendall_W_ties.max():.2f}"
cons = ag[(ag.Teachers == "core consensus") & (ag.Model_importance == "SHAP")].set_index("Outcome")
V["rho.consensus.total"] = f2(cons.loc["Total", "Spearman"])
s3 = ag[ag.Teachers == "core section 3 rule A"].iloc[0]
V["rho.s3"] = f2(s3.Spearman)
CLAIMS += [("teachers give prior achievement less weight than the model (total)", t.loc["G1", "Core_teacher_pct"] < t.loc["G1", "SHAP_pct"]),
           ("teachers give school, sex, family more weight than the model",
            all(t.loc[g, "Core_teacher_pct"] > t.loc[g, "SHAP_pct"] for g in ("G7", "G2", "G5"))),
           ("each of the five smaller groups has a SHAP share below 6%",
            all(t.loc[g, "SHAP_pct"] < 6 for g in ("G2", "G3", "G4", "G5", "G7"))),
           ("teacher and model shares for ethnicity and language within 3 points",
            abs(t.loc["G6", "Core_teacher_pct"] - t.loc["G6", "SHAP_pct"]) < 3),
           ("prior achievement is the top group for teachers and for the model",
            t.Core_teacher_pct.idxmax() == "G1" and t.SHAP_pct.idxmax() == "G1"),
           ("ethnicity and language is second for teachers and for the model",
            t.Core_teacher_pct.sort_values().index[-2] == "G6" and t.SHAP_pct.sort_values().index[-2] == "G6")]


# tables from results/07
def _t(name):
    return _csv(f"07_figures_tables/{name}.csv")


def table_rows(df):
    return [[str(x) for x in r] for r in df.itertuples(index=False)]


TABLES = {}
smp = _t("table_sample")
TABLES["TABLE1"] = {"caption": "Students, test scores, and teacher respondents.", "widths": [5.4, 7.0, 3.6],
                    "header": ["Section", "Item", "Value"], "rows": table_rows(smp), "size": 9,
                    "note": "Scores are percentages correct on a 0–100 scale, mean (SD). The total score has 100 items "
                            "(four tests of 25); each Bloom level has 20 items (five per test). Teacher counts follow the "
                            "eligibility rules in Section 3.4."}
tw = _t("table_teacher_weights")
TABLES["TABLE4"] = {"caption": "Weights given by the Grade 6 mathematics teachers to the seven factor groups (percent, "
                               "mean over teachers with 95% bootstrap interval).",
                    "widths": [2.6, 2.0, 1.9, 1.9, 1.9, 1.9, 2.0, 1.8], "header": list(tw.columns),
                    "rows": table_rows(tw), "size": 8,
                    "note": f"n = {V['n.core.weights']} teachers whose allocations summed to exactly 100 at all five "
                            "levels. Intervals from 2,000 bootstrap resamples of teachers."}
mp = _t("table_model_performance")
TABLES["TABLE5"] = {"caption": "Cross-validated accuracy of the fourteen models.",
                    "widths": [3.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.4, 1.4],
                    "header": ["Model", "Total", "Rem.", "Und.", "App.", "Ana.", "Eval.", "MAE total", "R² total"],
                    "rows": table_rows(mp), "size": 8,
                    "note": "RMSE on a 0–100 scale, mean (SD) over 25 outer folds (5 folds × 5 repeats). Rem. = "
                            "Remembering; Und. = Understanding; App. = Applying; Ana. = Analyzing; Eval. = Evaluating; "
                            "EN = elastic net."}
def minus(rows):
    """Typographic minus in every cell except the first (the contrast label)."""
    return [[r[0], *[c.replace("-", "−") for c in r[1:]]] for r in rows]


# contrast table: corrected-t intervals in the main text, student-resampling intervals in Appendix A
ct_all = _t("table_contrasts")
cs = ct_all.drop(columns="95% CI (students)").rename(columns={"95% CI (corrected t)": "95% CI"})
TABLES["TABLE6"] = {"caption": "Differences in RMSE between models.",
                    "widths": [4.4, 1.6, 1.5, 2.2, 1.6, 2.4, 2.3], "header": list(cs.columns),
                    "rows": minus(table_rows(cs)), "size": 8,
                    "note": "Positive values mean that the second model of the pair has the lower RMSE. The interval and "
                            "the p value come from the corrected resampled t statistic over the 25 outer folds (Nadeau & "
                            "Bengio, 2003), so the interval excludes zero exactly when p < .05; intervals from resampling "
                            "students are given in Table A1. Holm's correction is applied across the five Bloom levels. "
                            "Contrasts involving M5, M2-G1, M2-S, and M2-L were added after the main results were known "
                            "(Section 3.6)."}
ca = ct_all[["Contrast (positive = second model better)", "Delta RMSE total", "95% CI (students)",
             "95% CI (corrected t)", "p (corrected t)"]]
TABLES["TABLEA1"] = {"caption": "Intervals for the differences in RMSE of the total score from resampling students and "
                                "from the corrected resampled t statistic.",
                     "widths": [6.0, 2.0, 3.0, 3.0, 2.0],
                     "header": ["Contrast (positive = second model better)", "Delta RMSE", "95% CI, resampling students",
                                "95% CI, corrected t", "p (corrected t)"],
                     "rows": minus(table_rows(ca)), "size": 8,
                     "note": "Resampling students: 1,000 bootstrap samples of students from the out-of-fold errors "
                             "averaged over repeats, with the fitted models held fixed, as specified in the analysis plan. "
                             "Corrected t: mean difference over the 25 outer folds ± t(0.975, 24) × SD × √(1/25 + 1/4)."}
# agreement between the two kinds of interval, all outcomes and contrasts
ci_boot_excl = (con.Boot_lo > 0) | (con.Boot_hi < 0)
ci_t_excl = (con.CI_t_lo > 0) | (con.CI_t_hi < 0)
V["n.contrasts"] = str(len(con))
V["n.ci.conflict"] = str(int((ci_boot_excl != (con.p < 0.05)).sum()))
V["ci.width.ratio"] = f"{((con.CI_t_hi - con.CI_t_lo) / (con.Boot_hi - con.Boot_lo)).median():.1f}"
CLAIMS += [("corrected-t interval excludes zero exactly when p < .05, for every contrast",
            bool((ci_t_excl == (con.p < 0.05)).all())),
           ("student-resampling intervals disagree with p for some contrasts", int(V["n.ci.conflict"]) > 0),
           ("every disagreement is an interval excluding zero with p >= .05",
            bool(((ci_boot_excl != (con.p < 0.05)) <= (ci_boot_excl & (con.p >= 0.05))).all())),
           ("corrected-t intervals are wider than student-resampling intervals (median)", float(V["ci.width.ratio"]) > 1)]
se = _t("table_sensitivity")
TABLES["TABLE7"] = {"caption": "Sensitivity analyses, total score (RMSE).",
                    "widths": [3.6, 1.1, 1.1, 1.6, 1.6, 1.6, 1.9, 1.9, 1.9], "header": list(se.columns),
                    "rows": table_rows(se), "size": 8,
                    "note": "Each row changes one element of the main analysis. Differences are RMSE of the first model "
                            "minus RMSE of the second, with p from the corrected resampled t-test. M4 is omitted, and M5 is "
                            "not defined with XGBoost, because trees do not depend on the scale of the columns."}
ae = _t("table_agreement")
TABLES["TABLE8"] = {"caption": "Agreement between teachers' weights and the importance of factor groups in M1.",
                    "widths": [2.3, 3.0, 1.8, 1.8, 3.4, 3.7], "header": list(ae.columns),
                    "rows": table_rows(ae), "size": 8,
                    "note": "Model importance is the grouped SHAP share of M1 averaged over the 25 test folds. Per-teacher "
                            f"rows use the {V['n.core.weights']} Grade 6 mathematics teachers; the permutation test compares "
                            "the median correlation with random orderings of each teacher's weights; Kendall's W is "
                            "corrected for ties."}

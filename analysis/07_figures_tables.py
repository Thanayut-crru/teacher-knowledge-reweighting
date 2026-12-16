"""Main figures and tables for the manuscript, built only from the outputs of scripts 02-06.

usage: python -I 07_figures_tables.py <results_dir> <teacher_survey.xlsx> <out_dir>

Figures (PNG, 600 dpi since 27 Nov 2026; 300 dpi before): fig_teacher_vs_model (teacher weights with 95% bootstrap CI and M1 grouped
SHAP share, six outcomes), fig_model_rmse (total score, mean and SD over 25 outer folds, eleven
models including M5 added on 11 Nov 2026), fig_synthetic_and_size (RMSE by synthetic ratio and by
share of training data).
Tables (CSV, plus tables.md for reading): sample, teacher weights, model performance, contrasts,
sensitivity, agreement. Colours: Okabe-Ito hues, with marker shape as a second cue.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLOOM = ["Re", "Un", "Ap", "An", "Ev"]
OUT_LAB = {"Total": "Total score", "Re": "Remembering", "Un": "Understanding", "Ap": "Applying",
           "An": "Analyzing", "Ev": "Evaluating"}
G = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
G_LAB = {"G1": "Prior achievement", "G2": "Sex", "G3": "Household SES", "G4": "Housing and travel",
         "G5": "Family structure", "G6": "Ethnicity and language", "G7": "School"}
MODELS = ["B0", "B1", "M1", "M2-U", "M2-T", "M5-U", "M5-T", "M3-U", "M3-T", "M4-U", "M4-T"]
TABLE_MODELS = MODELS[:5] + ["M2-G1", "M2-S", "M2-L"] + MODELS[5:]  # kNN comparators added 11 Nov 2026
M_LAB = {"B0": "B0 training mean", "B1": "B1 prior achievement, EN", "M1": "M1 all factors, EN",
         "M2-U": "M2-U kNN, reweighted, equal", "M2-T": "M2-T kNN, reweighted, teacher",
         "M2-G1": "M2-G1 kNN, prior achievement only", "M2-S": "M2-S kNN, elastic-net shares",
         "M2-L": "M2-L kNN, weights learned from data",
         "M5-U": "M5-U EN, reweighted, equal", "M5-T": "M5-T EN, reweighted, teacher",
         "M3-U": "M3-U EN, augmented, equal", "M3-T": "M3-T EN, augmented, teacher",
         "M4-U": "M4-U EN, rescaled output, equal", "M4-T": "M4-T EN, rescaled output, teacher"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
C_DATA, C_U, C_T, C_ALT, C_RW = "#555555", "#E69F00", "#0072B2", "#009E73", "#CC79A7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


def fmt_ci(m, lo, hi, d=1):
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def pfmt(p):
    return "< .001" if p < 0.001 else f"{p:.3f}".replace("0.", ".")


def fig_teacher_vs_model(res, out):
    wu = pd.read_csv(res / "03_teacher_weights" / "weights_uncertainty.csv", encoding="utf-8-sig")
    tv = pd.read_csv(res / "06_explain" / "teacher_vs_model.csv", encoding="utf-8-sig")
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 5.0), sharex=True, sharey=True)
    y = np.arange(len(G))[::-1]
    for ax, o in zip(axes.ravel(), ["Total"] + BLOOM):
        for src, col, mk, off, lab in (("core", C_T, "o", 0.22, "Grade 6 mathematics teachers (n = 12)"),
                                       ("wider", C_U, "s", 0.0, "Other teachers (n = 75)")):
            d = wu[(wu.Source == src) & (wu.Level == o)].set_index("Group").loc[G]
            ax.errorbar(d.Weight * 100, y + off, xerr=[(d.Weight - d.Boot_lo) * 100, (d.Boot_hi - d.Weight) * 100],
                        fmt=mk, ms=4.5, color=col, ecolor=col, elinewidth=1.2, capsize=0, label=lab,
                        markeredgecolor="white", markeredgewidth=0.6)
        m = tv[tv.Outcome == o].set_index("Group").loc[G]
        ax.plot(m.SHAP_pct, y - 0.22, "D", ms=4.5, color=INK, markeredgecolor="white", markeredgewidth=0.6,
                label="Model M1, grouped SHAP share")
        ax.set_title(OUT_LAB[o], fontsize=9, color=INK, loc="left")
        ax.set_yticks(y)
        ax.set_yticklabels([G_LAB[g] for g in G])
        ax.set_xlim(0, 65)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    for ax in axes[1]:
        ax.set_xlabel("Share of importance (%)")
    h, lab = axes[0, 0].get_legend_handles_labels()
    order = [1, 2, 0]  # teachers first, then the model
    fig.legend([h[i] for i in order], [lab[i] for i in order], loc="upper center", ncol=3, fontsize=7.5,
               bbox_to_anchor=(0.5, 1.0), handletextpad=0.3, columnspacing=1.2)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "fig_teacher_vs_model.png", dpi=600)
    plt.close(fig)


def fig_model_rmse(res, out):
    s = pd.read_csv(res / "04_models" / "summary.csv", encoding="utf-8-sig")
    s = s[(s.Outcome == "Total") & s.Model.isin(MODELS)].set_index("Model").loc[MODELS]
    col = {m: C_DATA if m in ("B0", "B1", "M1") else (C_U if m.endswith("U") else C_T) for m in MODELS}
    mk = {m: "o" if m in ("B0", "B1", "M1") else ("s" if m.endswith("U") else "^") for m in MODELS}
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    y = np.arange(len(MODELS))[::-1]
    for yi, m in zip(y, MODELS):
        ax.errorbar(s.loc[m, "RMSE_mean"], yi, xerr=s.loc[m, "RMSE_std"], fmt=mk[m], ms=6, color=col[m],
                    elinewidth=1.4, capsize=0, markeredgecolor="white", markeredgewidth=0.6)
        ax.text(s.loc[m, "RMSE_mean"] + s.loc[m, "RMSE_std"] + 0.08, yi, f"{s.loc[m, 'RMSE_mean']:.2f}",
                va="center", fontsize=7.5, color=INK)
    ax.axvline(s.loc["M1", "RMSE_mean"], color=MUTED, linewidth=0.8, linestyle=(0, (3, 3)))
    ax.set_yticks(y)
    ax.set_yticklabels([M_LAB[m] for m in MODELS])
    ax.set_xlabel("RMSE, total score on a 0-100 scale (mean and SD over 25 outer folds)")
    ax.set_xlim(5, 11.5)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], marker=k, color=c, linestyle="", ms=6) for k, c in (("o", C_DATA), ("s", C_U), ("^", C_T))],
               ["Data only", "Equal group weights", "Teacher weights"], loc="upper center", ncol=3, fontsize=7.5,
               bbox_to_anchor=(0.6, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out / "fig_model_rmse.png", dpi=600)
    plt.close(fig)


def fig_synthetic_and_size(res, out):
    s = pd.read_csv(res / "04_models" / "summary.csv", encoding="utf-8-sig")
    s = s[s.Outcome == "Total"].set_index("Model")
    sc = pd.read_csv(res / "05_sensitivity" / "scenario_rmse.csv", encoding="utf-8-sig")
    sc = sc[sc.Outcome == "Total"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0))
    r = [0, 10, 20, 30]
    for tag, col, mk, lab in (("U", C_U, "s", "M3-U, equal weights"), ("T", C_T, "^", "M3-T, teacher weights")):
        v = [s.loc[f"M3-{tag} fixed r={x / 100}", "RMSE_mean"] for x in r]
        a.plot(r, v, marker=mk, color=col, linewidth=2, ms=6, label=lab, markeredgecolor="white")
    a.axhline(s.loc["M1", "RMSE_mean"], color=C_DATA, linewidth=1, linestyle=(0, (3, 3)), label="M1, no synthetic records")
    a.set_xticks(r)
    a.set_xticklabels([f"{x}%" for x in r])
    a.set_xlabel("Synthetic records added (share of the training data)")
    a.set_ylabel("RMSE, total score")
    a.set_ylim(5.5, 6.5)
    a.set_title("a  Synthetic records", loc="left", fontsize=9, color=INK)
    a.legend(fontsize=7.5, loc="upper right")
    lines = [s.loc[f"M3-{t} fixed r={x / 100}", "RMSE_mean"] for t in "UT" for x in r] + [s.loc["M1", "RMSE_mean"]]
    spread = max(lines) - min(lines)
    if spread >= 0.02:
        raise SystemExit(f"the note in Figure 3a no longer holds: spread {spread:.4f}")
    a.text(0, 5.62, "All three lines lie within 0.02 RMSE points of each other", fontsize=7, color=MUTED)
    fr = {"frac_0.5": 50, "frac_0.75": 75, "base": 100}
    for m, col, mk in (("M1", C_DATA, "o"), ("M2-U", C_U, "s"), ("M2-T", C_T, "^"), ("M5-T", C_RW, "v"),
                       ("M3-T", C_ALT, "D")):
        v = [sc[(sc.Scenario == k) & (sc.Model == m)].RMSE.item() for k in fr]
        b.plot(list(fr.values()), v, marker=mk, color=col, linewidth=2, ms=6, label=M_LAB[m], markeredgecolor="white")
    b.set_xticks([50, 75, 100])
    b.set_xticklabels(["50%", "75%", "100%"])
    b.set_xlabel("Share of each training fold used")
    b.set_ylabel("RMSE, total score")
    b.set_title("b  Amount of real training data", loc="left", fontsize=9, color=INK)
    b.legend(fontsize=7, loc="center left", bbox_to_anchor=(0.02, 0.45))
    for ax in (a, b):
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out / "fig_synthetic_and_size.png", dpi=600)
    plt.close(fig)


def tables(res, survey, out):
    T = {}
    d = pd.read_csv(res / "02_dataset" / "analysis_data.csv", encoding="utf-8-sig")
    rows = [["Students", "n", str(len(d))]]
    for var, labs, name in (("X1", {1: "Boys", 2: "Girls"}, "Sex"),
                            ("X17", {1: "Akha", 2: "Lahu", 6: "Yunnanese Chinese", 7: "Tai Yai", 3: "Other", 4: "Other",
                                     5: "Other", 8: "Other"}, "Ethnic group"),
                            ("X19", {1: "Small", 2: "Medium", 3: "Large"}, "School size")):
        c = d[var].map(labs).value_counts()
        for k, v in c.items():
            rows.append([name, k, f"{v} ({v / len(d) * 100:.1f}%)"])
    for ph, tag in (("Post-test", "PosP"), ("Pre-test", "PreP")):
        for o in ["Total"] + BLOOM:
            x = d[f"{tag}_{o}"] * 100
            rows.append([ph, OUT_LAB[o], f"{x.mean():.1f} ({x.std():.1f})"])
    tot = pd.DataFrame({c: d[[f"Pos{b}{c}" for b in BLOOM]].sum(axis=1) for c in range(1, 5)}).corr()
    for i in range(1, 5):
        for j in range(i + 1, 5):
            rows.append(["Correlation of post-test chapter totals", f"Chapter {i} - chapter {j}", f"{tot.loc[i, j]:.2f}"])
    sv = pd.read_excel(survey, sheet_name=0)
    c = list(sv.columns)
    A = sv[c[10:45]].apply(pd.to_numeric, errors="coerce").to_numpy().reshape(len(sv), 5, 7)
    in_range = ((A >= 0) & (A <= 100)).all((1, 2))
    exact = in_range & (A.sum(2) == 100).all(1)
    near = in_range & ((A.sum(2) >= 90) & (A.sum(2) <= 110)).all(1)
    excl = sv[c[8]].eq("เคย") | sv[c[9]].eq("ใช่") | ~sv[c[1]].eq("ยินยอม")
    uns = sv[c[8]].eq("ไม่แน่ใจ") & ~excl
    core = sv[c[2]].eq("ใช่") & ~excl & ~uns
    wider = ~sv[c[2]].eq("ใช่") & ~excl & ~uns
    rows += [["Teachers", "Responses (of 160 teachers in the 11 schools)", str(len(sv))],
             ["Teachers", "Excluded: research team or had seen results", str(int(excl.sum()))],
             ["Teachers", "Excluded: unsure whether they had seen results", str(int(uns.sum()))],
             ["Teachers", "Grade 6 mathematics teachers: eligible / complete section 2",
              f"{int(core.sum())} / {int((core & exact).sum())}"],
             ["Teachers", "Grade 6 mathematics teachers, incomplete: totals 90–110 / outside 90–110 at one level",
              f"{int((core & near & ~exact).sum())} / {int((core & ~near).sum())}"],
             ["Teachers", "Other teachers: eligible / complete section 2", f"{int(wider.sum())} / {int((wider & exact).sum())}"]]
    T["table_sample"] = pd.DataFrame(rows, columns=["Section", "Item", "Value"])

    wu = pd.read_csv(res / "03_teacher_weights" / "weights_uncertainty.csv", encoding="utf-8-sig")
    w = wu[wu.Source == "core"].copy()
    w["cell"] = [fmt_ci(a * 100, b * 100, c_ * 100) for a, b, c_ in zip(w.Weight, w.Boot_lo, w.Boot_hi)]
    tw = w.pivot(index="Level", columns="Group", values="cell").reindex(BLOOM + ["Total"])[G]
    tw.index = [OUT_LAB[i] if i != "Total" else "Total score (mean of levels)" for i in tw.index]
    tw.columns = [G_LAB[g] for g in G]
    T["table_teacher_weights"] = tw.reset_index(names="Level")

    s = pd.read_csv(res / "04_models" / "summary.csv", encoding="utf-8-sig")
    s = s[s.Model.isin(TABLE_MODELS)]
    rows = []
    for m in TABLE_MODELS:
        r = [M_LAB[m]]
        for o in ["Total"] + BLOOM:
            x = s[(s.Outcome == o) & (s.Model == m)].iloc[0]
            r.append(f"{x.RMSE_mean:.2f} ({x.RMSE_std:.2f})")
        x = s[(s.Outcome == "Total") & (s.Model == m)].iloc[0]
        r += [f"{x.MAE_mean:.2f}", f"{x.R2_mean:.2f}", f"{x.Bias_mean:.2f}".replace("-0.00", "0.00")]
        rows.append(r)
    T["table_model_performance"] = pd.DataFrame(rows, columns=["Model", *[f"RMSE {OUT_LAB[o]}" for o in ["Total"] + BLOOM],
                                                              "MAE total", "R2 total", "Bias total"])

    cm = pd.read_csv(res / "04_models" / "contrasts.csv", encoding="utf-8-sig")
    lab = {"Delta_data": "M1 minus M3-T (synthetic records, teacher)", "Delta_teacher": "M3-U minus M3-T",
           "M4T_minus_M3T": "M4-T minus M3-T", "M2U_minus_M2T": "M2-U minus M2-T (teacher weights in similarity)",
           "M4U_minus_M4T": "M4-U minus M4-T", "M1_minus_B1": "B1 minus M1 (non-academic groups)",
           "B0_minus_M1": "B0 minus M1", "M1_minus_M5T": "M1 minus M5-T (reweighted columns, teacher)",
           "M5U_minus_M5T": "M5-U minus M5-T (teacher weights in reweighted EN)",
           "M3T_minus_M5T": "M3-T minus M5-T (reweighting versus augmentation, EN)",
           "M2G1_minus_M2T": "M2-G1 minus M2-T (prior achievement only versus teachers)",
           "M2S_minus_M2T": "M2-S minus M2-T (elastic-net shares versus teachers)",
           "M2L_minus_M2T": "M2-L minus M2-T (learned weights versus teachers)"}
    order = ["M2U_minus_M2T", "M2G1_minus_M2T", "M2S_minus_M2T", "M2L_minus_M2T", "M1_minus_M5T", "M5U_minus_M5T", "Delta_data", "Delta_teacher", "M3T_minus_M5T",
             "M4T_minus_M3T", "M4U_minus_M4T", "M1_minus_B1", "B0_minus_M1"]
    lab = {k: lab[k] for k in order}
    rows = []
    for k, v in lab.items():
        x = cm[(cm.Outcome == "Total") & (cm.Contrast == k)].iloc[0]
        lv = cm[(cm.Outcome.isin(BLOOM)) & (cm.Contrast == k)]
        rows.append([v, f"{x.RMSE_A_minus_B:.3f}", f"{x.Pct_of_A:.1f}", f"[{x.Boot_lo:.3f}, {x.Boot_hi:.3f}]",
                     f"[{x.CI_t_lo:.3f}, {x.CI_t_hi:.3f}]", pfmt(x.p),
                     f"{lv.RMSE_A_minus_B.min():.3f} to {lv.RMSE_A_minus_B.max():.3f}",
                     f"{pfmt(lv.p_holm_bloom.min())} to {pfmt(lv.p_holm_bloom.max())}"])
    T["table_contrasts"] = pd.DataFrame(rows, columns=["Contrast (positive = second model better)", "Delta RMSE total",
                                                       "% of first model", "95% CI (students)", "95% CI (corrected t)",
                                                       "p (corrected t)",
                                                       "Delta RMSE, five levels", "Holm p, five levels"])

    sr = pd.read_csv(res / "05_sensitivity" / "scenario_rmse.csv", encoding="utf-8-sig")
    sk = pd.read_csv(res / "05_sensitivity" / "scenario_contrasts.csv", encoding="utf-8-sig")
    sr, sk = sr[sr.Outcome == "Total"], sk[sk.Outcome == "Total"]
    names = {"base": "Main analysis", "weights_wider (n=75)": "Weights of other teachers (n = 75)",
             "weights_combined (n=87)": "Weights of all teachers (n = 87)",
             "weights_core_near (n=17)": "Core weights, sums 90-110 rescaled (n = 17)",
             "synweight_0.25": "Synthetic record weight 0.25", "synweight_1.0": "Synthetic record weight 1.0",
             "xgboost": "XGBoost as downstream learner", "no_G6": "Without ethnicity and language",
             "frac_0.75": "75% of each training fold", "frac_0.5": "50% of each training fold"}
    def qv(q, name, d):
        if name not in q.index:
            return "–"
        p = q.loc[name, 'p']
        return f"{q.loc[name, 'Value']:.{d}f} (p {'<' if p < 0.001 else '='} {pfmt(p).replace('< ', '')})"

    def rng(frame, col, d):
        return f"{frame[col].min():.{d}f} to {frame[col].max():.{d}f}"

    rows = []
    for k, v in names.items():
        g = sr[sr.Scenario == k].set_index("Model").RMSE
        q = sk[sk.Scenario == k].set_index("Quantity")
        rows.append([v, *[f"{g[m]:.2f}" if m in g else "–" for m in ("M1", "M2-U", "M2-T", "M5-T", "M3-T")],
                     qv(q, "M2U_minus_M2T", 2), qv(q, "M1_minus_M5T", 3), qv(q, "Delta_data", 3)])
    loo = sk[sk.Scenario.str.startswith("loo_")]
    lr = sr[sr.Scenario.str.startswith("loo_")]
    rows.append(["Leave one core teacher out (12 runs, range)", f"{lr[lr.Model == 'M1'].RMSE.min():.2f}",
                 f"{lr[lr.Model == 'M2-U'].RMSE.min():.2f}", rng(lr[lr.Model == "M2-T"], "RMSE", 2),
                 rng(lr[lr.Model == "M5-T"], "RMSE", 2), rng(lr[lr.Model == "M3-T"], "RMSE", 2),
                 rng(loo[loo.Quantity == "M2U_minus_M2T"], "Value", 2), rng(loo[loo.Quantity == "M1_minus_M5T"], "Value", 3),
                 rng(loo[loo.Quantity == "Delta_data"], "Value", 3)])
    T["table_sensitivity"] = pd.DataFrame(rows, columns=["Scenario", "M1", "M2-U", "M2-T", "M5-T", "M3-T",
                                                         "M2-U minus M2-T", "M1 minus M5-T", "M1 minus M3-T"])

    ag = pd.read_csv(res / "06_explain" / "agreement.csv", encoding="utf-8-sig")
    rows = []
    for o in ["Total"] + BLOOM:
        a = ag[ag.Outcome == o]
        per = a[a.Teachers.str.startswith("core per teacher")].iloc[0]
        cons = a[(a.Teachers == "core consensus") & (a.Model_importance == "SHAP")].iloc[0]
        wid = a[(a.Teachers == "wider consensus") & (a.Model_importance == "SHAP")].iloc[0]
        rows.append([OUT_LAB[o], f"{per.Spearman:.2f} [{per.rho_min:.2f}, {per.rho_max:.2f}]", pfmt(per.p_perm_median),
                     f"{per.Kendall_W_ties:.2f}", f"{cons.Spearman:.2f} / {cons.Kendall_tau_b:.2f}",
                     f"{wid.Spearman:.2f} / {wid.Kendall_tau_b:.2f}"])
    T["table_agreement"] = pd.DataFrame(rows, columns=["Outcome", "Per teacher: median Spearman [range]",
                                                       "Permutation p", "Kendall's W (ties)",
                                                       "Core consensus: Spearman / tau-b",
                                                       "Other teachers' consensus: Spearman / tau-b"])
    md = []
    for k, t in T.items():
        t.to_csv(out / f"{k}.csv", index=False, encoding="utf-8-sig")
        lines = ["| " + " | ".join(map(str, t.columns)) + " |", "|" + "---|" * len(t.columns)]
        lines += ["| " + " | ".join(map(str, r)) + " |" for r in t.itertuples(index=False)]
        md.append(f"## {k}\n\n" + "\n".join(lines) + "\n")
    (out / "tables.md").write_text("\n".join(md), encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    res, survey, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    fig_teacher_vs_model(res, out)
    fig_model_rmse(res, out)
    fig_synthetic_and_size(res, out)
    tables(res, survey, out)
    print("written:", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()

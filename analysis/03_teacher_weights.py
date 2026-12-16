"""Teacher weights for the models (ANALYSIS_PLAN.md section 3).

usage: python -I 03_teacher_weights.py <teacher_survey.xlsx> <out_dir>

Google Forms export, 90 columns: timestamp, consent, 1.1-1.8, section 2 as five blocks of seven
short-answer fields (2.1 Re, 2.2 Un, 2.3 Ap, 2.4 An, 2.5 Ev; fixed group order), section 3 as 21
two-row grids, three open questions (not read). Groups: core = 1.1 yes; wider = everyone else;
excluded = researcher (1.8) or has seen results (1.7 yes); 1.7 unsure is kept out of every weight
set. Valid section 2 = every field a number from 0 to 100 and each of the five blocks summing to
exactly 100 ("exact"); sensitivity rule = each block summing to 90-110, rescaled to 100 ("near").
w_gb = mean over teachers of a_tgb / 100; the weight for the total score is the mean over the five
levels. Uncertainty: 2,000 bootstrap resamples of teachers and leave-one-teacher-out.
Section 3 (rule A, for ranking only): wins + 0.5 ties over the six pairs of each group.
The survey was collected before ethics approval; every output is pilot until the committee rules.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEED, N_BOOT = 20261106, 2000
BLOOM = ["Re", "Un", "Ap", "An", "Ev"]
LEVELS = BLOOM + ["Total"]
G = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
NAME = {"ผลการเรียนเดิม": "G1", "ลักษณะบุคคล": "G2", "ฐานะครัวเรือน": "G3", "ที่อยู่อาศัยและการเดินทาง": "G4",
        "โครงสร้างครอบครัว": "G5", "ชาติพันธุ์และภาษา": "G6", "โรงเรียน": "G7"}


def level_weights(P):
    """P: teachers x 5 levels x 7 groups (shares summing to 1 per level) -> 6 levels x 7."""
    w = P.mean(0)
    return np.vstack([w, w.mean(0)])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    df = pd.read_excel(sys.argv[1], sheet_name=0)
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    cols = list(df.columns)
    if len(cols) != 90:
        raise SystemExit(f"expected 90 columns, found {len(cols)}")
    n = len(df)
    consent = df[cols[1]].eq("ยินยอม").to_numpy()
    q11, q17, q18 = df[cols[2]], df[cols[8]], df[cols[9]]
    group = np.where(q11.eq("ใช่"), "core", "wider").astype(object)
    group[(q17 == "ไม่แน่ใจ").to_numpy()] = "seen_unsure"
    group[((q17 == "เคย") | (q18 == "ใช่") | ~pd.Series(consent)).to_numpy()] = "excluded"

    alloc = cols[10:45]
    order = [G.index(NAME[c.split(" ")[0]]) for c in alloc[:7]]
    if [NAME[c.split(" ")[0]] for c in alloc] != [G[i] for i in order] * 5:
        raise SystemExit("section 2 is not five blocks in the same group order")
    A = df[alloc].apply(pd.to_numeric, errors="coerce").to_numpy().reshape(n, 5, 7)[:, :, np.argsort(order)]
    in_range = ((A >= 0) & (A <= 100)).all((1, 2))
    sums = A.sum(2)
    exact = in_range & (sums == 100).all(1)
    near = in_range & ((sums >= 90) & (sums <= 110)).all(1)
    P = A / sums[:, :, None]

    sets = {"core": (group == "core") & exact, "wider": (group == "wider") & exact,
            "combined": np.isin(group, ["core", "wider"]) & exact,
            "core_near": (group == "core") & near}
    print("respondents:", n, "| groups:", pd.Series(group).value_counts().to_dict())
    print("teachers per weight set:", {k: int(v.sum()) for k, v in sets.items()})

    rng = np.random.default_rng(SEED)
    rows, ci_rows, loo_rows = [], [], []
    for name, m in sets.items():
        idx = np.flatnonzero(m)
        w = level_weights(P[idx])
        boot = np.stack([level_weights(P[rng.choice(idx, len(idx))]) for _ in range(N_BOOT)])
        lo, hi = np.percentile(boot, [2.5, 97.5], 0)
        loo = np.stack([level_weights(P[np.delete(idx, i)]) for i in range(len(idx))])
        for li, lev in enumerate(LEVELS):
            rows.append([name, lev, len(idx), *w[li]])
            for gi, g in enumerate(G):
                ci_rows.append([name, lev, g, w[li, gi], lo[li, gi], hi[li, gi],
                                loo[:, li, gi].min(), loo[:, li, gi].max()])
        if name == "core":
            for i, t in enumerate(idx):
                for li, lev in enumerate(LEVELS):
                    loo_rows.append([f"R{t + 1:03d}", lev, *loo[i, li]])
    W = pd.DataFrame(rows, columns=["Source", "Level", "n_teachers", *G])
    W.to_csv(out / "weights.csv", index=False, encoding="utf-8-sig")
    CI = pd.DataFrame(ci_rows, columns=["Source", "Level", "Group", "Weight", "Boot_lo", "Boot_hi", "LOO_min", "LOO_max"])
    CI.to_csv(out / "weights_uncertainty.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(loo_rows, columns=["Left_out", "Level", *G]).to_csv(
        out / "core_leave_one_out.csv", index=False, encoding="utf-8-sig")
    # per-teacher shares of the core set, for per-teacher runs later
    idx = np.flatnonzero(sets["core"])
    per = [[f"R{t + 1:03d}", lev, *(P[t, li] if li < 5 else P[t].mean(0))]
           for t in idx for li, lev in enumerate(LEVELS)]
    pd.DataFrame(per, columns=["Respondent", "Level", *G]).to_csv(
        out / "core_teacher_shares.csv", index=False, encoding="utf-8-sig")

    print("\ncore weights (%, mean over teachers) with bootstrap 95% CI")
    c = CI[CI.Source == "core"]
    print(c.assign(cell=(c.Weight * 100).round(1).astype(str) + " [" + (c.Boot_lo * 100).round(1).astype(str)
                   + ", " + (c.Boot_hi * 100).round(1).astype(str) + "]")
          .pivot(index="Level", columns="Group", values="cell").reindex(LEVELS).to_string())
    print("\nweights for the total score by source (%)")
    print((W[W.Level == "Total"].set_index("Source")[G] * 100).round(1).to_string())

    # section 3, rule A: wins + 0.5 ties, ranking only
    ahp = cols[45:87]
    side = [G.index(NAME[re.search(r"\[(.+)\]", c).group(1).strip()]) for c in ahp]
    V = df[ahp].astype(str).replace("=", "1").apply(pd.to_numeric).to_numpy()
    score = np.zeros((n, 7))
    ties = np.zeros((n, 7))
    for k in range(21):
        i, j = side[2 * k], side[2 * k + 1]
        a, b = V[:, 2 * k], V[:, 2 * k + 1]
        score[:, i] += (a > b) + 0.5 * (a == b)
        score[:, j] += (b > a) + 0.5 * (a == b)
        ties[:, i] += a == b
        ties[:, j] += a == b
    s3 = []
    for name, grp in (("core", "core"), ("wider", "wider")):
        m = group == grp
        s3.append([name, int(m.sum()), *score[m].mean(0), *ties[m].mean(0)])
    S3 = pd.DataFrame(s3, columns=["Group", "n", *[f"Score_{g}" for g in G], *[f"Ties_{g}" for g in G]])
    S3.to_csv(out / "section3_rule_a.csv", index=False, encoding="utf-8-sig")
    print("\nsection 3, rule A: mean score out of 6 per group (ranking only)")
    print(S3[["Group", "n", *[f"Score_{g}" for g in G]]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()

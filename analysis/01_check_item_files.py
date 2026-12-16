"""Check the item-level score sheets (pre and post, chapters 1-4) and compare them with the
432-student workbook and with data2.csv.

usage: python -I 01_check_item_files.py <pre.xlsx> <post.xlsx> <workbook.xlsx> <data2.csv> <out_dir>

Item sheets: one sheet per chapter, rows 4-435 = student number 1-432, columns B-Z = items 1-25
(1 = correct, blank = 0 as confirmed by the researcher), AA-AE = cached Bloom totals whose formulas
sum items 1-5, 6-10, 11-15, 16-20, 21-25 (levels Re, Un, Ap, An, Ev in that order). RAW_DATA is read
only. Reports: cell values other than 1 or blank; whether the cached totals match the items; item
difficulty, KR-20 per test and per Bloom level; how similar each pair of tests is for the same
student (share of identical item answers, correlation of totals), also after shifting rows, which
reveals copied or misaligned blocks; agreement with the workbook (Student_ID STD-nnn = student
number nnn) and with data2.csv (matched to the workbook on the 24 factor values).
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

BLOOM = ["Re", "Un", "Ap", "An", "Ev"]
SHIFTS = range(-40, 41)


def read_sheets(path, phase):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    tests, odd = {}, []
    for c, ws in enumerate(wb.worksheets, start=1):
        rows = list(ws.iter_rows(min_row=4, max_row=435, values_only=True))
        nums = [r[0] for r in rows]
        if nums != list(range(1, 433)):
            raise SystemExit(f"{phase} sheet {ws.title}: student numbers are not 1-432 in order")
        items = np.zeros((432, 25), int)
        for i, r in enumerate(rows):
            for j, v in enumerate(r[1:26]):
                if v in (None, ""):
                    continue
                if v == 1:
                    items[i, j] = 1
                else:
                    odd.append((phase, c, i + 1, j + 1, repr(v)))
        cached = np.array([[np.nan if v is None else v for v in r[26:31]] for r in rows], float)
        tests[f"{phase}{c}"] = (items, cached)
    return tests, odd


def kr20(x):
    k, p = x.shape[1], x.mean(0)
    v = x.sum(1).var(ddof=0)
    return np.nan if v == 0 else k / (k - 1) * (1 - (p * (1 - p)).sum() / v)


def best_shift(a, b):
    """Share of identical item answers between a and b when b is shifted by s rows; best three."""
    out = []
    for s in SHIFTS:
        if s >= 0:
            x, y = a[s:], b[:len(b) - s]
        else:
            x, y = a[:s], b[-s:]
        out.append(((x == y).mean(), s))
    return sorted(out, reverse=True)[:3]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    pre, odd_pre = read_sheets(sys.argv[1], "Pre")
    post, odd_post = read_sheets(sys.argv[2], "Pos")
    out = Path(sys.argv[5])
    out.mkdir(parents=True, exist_ok=True)
    tests = pre | post
    odd = odd_pre + odd_post
    print("cells other than 1 or blank:", len(odd))
    for o in odd[:20]:
        print("   ", o)
    pd.DataFrame(odd, columns=["Phase", "Chapter", "Student", "Item", "Value"]).to_csv(
        out / "odd_cells.csv", index=False, encoding="utf-8-sig")

    # long item table, one row per student x test x item
    long = pd.concat([pd.DataFrame({"Student": np.repeat(np.arange(1, 433), 25), "Test": t,
                                    "Item": np.tile(np.arange(1, 26), 432),
                                    "Bloom": np.tile(np.repeat(BLOOM, 5), 432),
                                    "Correct": it.ravel()}) for t, (it, _) in tests.items()])
    long.to_csv(out / "items_long.csv", index=False, encoding="utf-8-sig")

    print("\nper test: cached Bloom totals equal item sums (share of cells), mean p, KR-20 total, KR-20 per level")
    rows = []
    for t, (it, cached) in tests.items():
        sums = it.reshape(432, 5, 5).sum(2)
        match = np.mean(sums == cached)
        lv = [kr20(it[:, 5 * b:5 * b + 5]) for b in range(5)]
        rows.append([t, match, it.mean(), kr20(it), *lv, *it.mean(0)])
    qual = pd.DataFrame(rows, columns=["Test", "Cached_totals_match", "Mean_p", "KR20_total",
                                       *[f"KR20_{b}" for b in BLOOM], *[f"p_item{j}" for j in range(1, 26)]])
    qual.to_csv(out / "test_quality.csv", index=False, encoding="utf-8-sig")
    print(qual.iloc[:, :9].round(3).to_string(index=False))
    allpost = np.hstack([post[f"Pos{c}"][0] for c in range(1, 5)])
    allpre = np.hstack([pre[f"Pre{c}"][0] for c in range(1, 5)])
    print(f"KR-20 over all 100 items: post {kr20(allpost):.3f}, pre {kr20(allpre):.3f}")
    for name, a in (("post", allpost), ("pre", allpre)):
        lv = [kr20(a[:, [25 * c + 5 * b + j for c in range(4) for j in range(5)]]) for b in range(5)]
        print(f"  {name} KR-20 per Bloom level over 20 items:", dict(zip(BLOOM, np.round(lv, 3))))

    print("\nsame student, two tests: share of identical item answers at the same row, correlation of totals,"
          " and the three best row shifts")
    rows = []
    for a, b in combinations(tests, 2):
        A, B = tests[a][0], tests[b][0]
        same = (A == B).mean()
        pa, pb = A.mean(0), B.mean(0)
        expected = np.mean(pa * pb + (1 - pa) * (1 - pb))  # if answers were independent between the tests
        r = np.corrcoef(A.sum(1), B.sum(1))[0, 1]
        bs = best_shift(A, B)
        rows.append([a, b, same, expected, r, *[f"{s:+d}:{v:.3f}" for v, s in bs]])
    pairs = pd.DataFrame(rows, columns=["Test_a", "Test_b", "Identical_items", "Expected_if_independent",
                                        "r_totals", "Shift1", "Shift2", "Shift3"])
    pairs.to_csv(out / "test_pairs.csv", index=False, encoding="utf-8-sig")
    print(pairs.round(3).to_string(index=False))

    # within a 5-item block: does the spread of block totals look like real answers or like totals fixed first?
    print("\nwithin-block check: variance of 5-item Bloom totals, observed vs expected if items were independent")
    rows = []
    for t, (it, _) in tests.items():
        blk = it.reshape(432, 5, 5)
        obs = blk.sum(2).var(0).mean()
        exp = (blk.mean(0) * (1 - blk.mean(0))).sum(1).mean()  # sum of item variances = variance if independent
        rows.append([t, obs, exp, obs / exp])
    vr = pd.DataFrame(rows, columns=["Test", "Var_block_total", "Var_if_independent_items", "Ratio"])
    vr.to_csv(out / "block_variance.csv", index=False, encoding="utf-8-sig")
    print(vr.round(3).to_string(index=False))
    print("  (ratio < 1 means answers within a block are negatively related, which is why KR-20 is negative)")

    # workbook
    wbk = pd.read_excel(sys.argv[3], sheet_name=1)
    wbk["Student"] = wbk.Student_ID.str.extract(r"(\d+)").astype(int)
    wbk = wbk.set_index("Student").loc[range(1, 433)]
    print("\nworkbook vs item sheets (same student number): share of equal Bloom totals, r of test totals")
    rows = []
    for t, (it, _) in tests.items():
        ph, c = t[:3], int(t[3])
        cols = [f"{ph}{b}{c}" for b in BLOOM]
        if not all(col in wbk.columns for col in cols):
            continue
        w = wbk[cols].apply(pd.to_numeric, errors="coerce").to_numpy()
        sums = it.reshape(432, 5, 5).sum(2)
        best = max(((np.mean(np.roll(sums, s, 0)[max(s, 0):432 + min(s, 0)] == w[max(s, 0):432 + min(s, 0)]), s)
                    for s in SHIFTS))
        rows.append([t, np.mean(sums == w), np.corrcoef(sums.sum(1), w.sum(1))[0, 1], best[1], best[0]])
    wcmp = pd.DataFrame(rows, columns=["Test", "Equal_Bloom_totals", "r_totals", "Best_shift", "Equal_at_best_shift"])
    wcmp.to_csv(out / "workbook_vs_items.csv", index=False, encoding="utf-8-sig")
    print(wcmp.round(3).to_string(index=False))

    # data2: match to the workbook on the factor values, then to student numbers
    d2 = pd.read_csv(sys.argv[4], encoding="utf-8-sig")
    xs = [c for c in d2.columns if c.startswith("X") and c in wbk.columns]
    wx = wbk[xs].apply(pd.to_numeric, errors="coerce")
    wx[[c for c in xs if c.startswith("X15")]] = wx[[c for c in xs if c.startswith("X15")]].fillna(0)  # blank = has not
    a = d2[xs].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    b = wx.to_numpy(float)
    same = (np.abs(a[:, None, :] - b[None, :, :]) < 1e-9) | (np.isnan(a[:, None, :]) & np.isnan(b[None, :, :]))
    same = same.all(2)
    ok = same.sum(1) == 1
    student = np.where(ok, wbk.index.to_numpy()[same.argmax(1)], -1)
    print(f"\ndata2 rows matched to one workbook student on {len(xs)} factor values: {ok.sum()} of {len(d2)}")
    rows = []
    for t, (it, _) in tests.items():
        ph, c = t[:3], int(t[3])
        cols = [f"{ph}{bl}{c}" for bl in BLOOM]
        if not all(col in d2.columns for col in cols):
            continue
        prop = it.reshape(432, 5, 5).mean(2)[student[ok] - 1]
        dv = d2.loc[ok, cols].to_numpy(float)
        rows.append([t, np.mean(prop), np.nanmean(dv), np.corrcoef(prop.sum(1), dv.sum(1))[0, 1],
                     np.nanmean([np.corrcoef(prop[:, k], dv[:, k])[0, 1] for k in range(5)])])
    dcmp = pd.DataFrame(rows, columns=["Test", "Mean_items", "Mean_data2", "r_totals", "r_mean_over_levels"])
    dcmp.to_csv(out / "data2_vs_items.csv", index=False, encoding="utf-8-sig")
    print("data2 vs item sheets (same student): means and correlations")
    print(dcmp.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

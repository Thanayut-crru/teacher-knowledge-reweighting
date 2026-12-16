"""Build the analysis dataset from the 432-student workbook chosen by the researcher (6 Nov 2026).

usage: python -I 02_build_dataset.py <workbook.xlsx> <post_item_sheets.xlsx> <out_dir>

Source of scores: sheet 2 of the workbook (cached values; counts correct out of 5 items per Bloom
level per test). One correction: in the workbook, post-test chapter 1 is linked 30 rows off (check
01 found the workbook value of student n + 30 equal to the item-sheet value of student n in every
cell), so post-test chapter 1 is taken from the item sheet "บทที่1", which holds the same values
in the right rows. Every other score is the workbook value unchanged.
Students: the 11 with invalid factor values are excluded (reasons in excluded_students.csv); X15.x
blanks mean "does not have" and become 0, as confirmed by the researcher.
Outcomes: proportion correct per Bloom level over the four post-tests (20 items) and over all 100
items, and the same for the pre-tests.
Known limits recorded by check 01: post-tests 1-3 share 85-89% of item answers per student and most
tests show restricted within-level variation; outputs built from these scores must say so.
"""
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

BLOOM = ["Re", "Un", "Ap", "An", "Ev"]
FACTORS = ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "X9", "X10", "X11", "X12", "X13", "X14",
           "X15.1", "X15.2", "X15.3", "X15.4", "X15.5", "X16", "X17", "X18", "X19", "X20"]
EXCLUDED = {
    "STD-028": "X8 = 1 baht", "STD-323": "X8 = 1 baht", "STD-034": "X8 = '15,00' (unreadable)",
    "STD-059": "X15.5 = 5", "STD-267": "X10 = 7, X12 = 3, X14 blank", "STD-315": "X12 = 7",
    "STD-317": "X14 = 6", "STD-088": "X18 = 7", "STD-363": "X16 blank",
    "STD-248": "X3 = 3.6", "STD-263": "X3 = 3.6",
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_excel(sys.argv[1], sheet_name=1)
    assert len(df) == 432 and df.Student_ID.is_unique
    df["Student"] = df.Student_ID.str.extract(r"(\d+)").astype(int)
    df = df.set_index("Student").loc[range(1, 433)]

    # post-test chapter 1 from the item sheet (cached Bloom totals in columns AA-AE)
    ws = openpyxl.load_workbook(sys.argv[2], read_only=True, data_only=True)["บทที่1"]
    rows = list(ws.iter_rows(min_row=4, max_row=435, values_only=True))
    assert [r[0] for r in rows] == list(range(1, 433))
    ch1 = pd.DataFrame([r[26:31] for r in rows], index=range(1, 433), columns=[f"Pos{b}1" for b in BLOOM])
    moved = int((df[ch1.columns].to_numpy() != ch1.to_numpy()).any(1).sum())
    shifted_ok = np.array_equal(df[ch1.columns].to_numpy()[30:], ch1.to_numpy()[:-30])
    print(f"post-test chapter 1: workbook rows that differ from the item sheet {moved} of 432; "
          f"workbook row n+30 equals item-sheet row n for all n: {shifted_ok}")
    df[ch1.columns] = ch1

    keep = ~df.Student_ID.isin(EXCLUDED)
    df = df[keep]
    X = df[FACTORS].apply(pd.to_numeric, errors="raise")
    for k in range(1, 6):
        X[f"X15.{k}"] = X[f"X15.{k}"].fillna(0).astype(int)
    assert not X.isna().any().any(), "unexpected blanks after exclusion"

    pre = [f"Pre{b}{c}" for c in range(1, 5) for b in BLOOM]
    post = [f"Pos{b}{c}" for c in range(1, 5) for b in BLOOM]
    S = df[pre + post].apply(pd.to_numeric, errors="raise").astype(int)
    assert S.min().min() >= 0 and S.max().max() <= 5

    data = pd.concat([df[["Student_ID"]], X, S], axis=1).reset_index(drop=True)
    for ph, tag in (("Pre", "PreP"), ("Pos", "PosP")):
        for b in BLOOM:
            data[f"{tag}_{b}"] = data[[f"{ph}{b}{c}" for c in range(1, 5)]].sum(axis=1) / 20
        data[f"{tag}_Total"] = data[[f"{ph}{b}{c}" for c in range(1, 5) for b in BLOOM]].sum(axis=1) / 100
    data.to_csv(out / "analysis_data.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(sorted(EXCLUDED.items()), columns=["Student_ID", "Reason"]).to_csv(
        out / "excluded_students.csv", index=False, encoding="utf-8-sig")
    print("students:", len(data), "| excluded:", len(EXCLUDED), "| post chapters used: 1-4")
    cols = [c for c in data.columns if c.startswith(("PreP_", "PosP_"))]
    print(data[cols].describe().round(3).T[["mean", "std", "min", "max"]].to_string())
    print("\ncorrelation of post-test chapter totals (same student):")
    tot = pd.DataFrame({f"Pos{c}": data[[f"Pos{b}{c}" for b in BLOOM]].sum(axis=1) for c in range(1, 5)})
    print(tot.corr().round(2).to_string())


if __name__ == "__main__":
    main()

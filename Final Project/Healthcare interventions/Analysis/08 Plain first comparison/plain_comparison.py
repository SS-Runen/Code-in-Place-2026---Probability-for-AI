"""Plain first comparison of the twelve outcomes on the training copies (ordered by the student, 2026-11-19).

Plain means: Oregon drawn against not drawn with all household sizes together; no survey weights; only rows that
have a value. Reads data through health_data only. No test copy is read.
For each outcome: rows and average (or share) per group, the difference (lever group minus comparison group),
the category the difference falls in under the student's bands, and the chance the student's first guess gave it.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import pandas as pd

import health_data as hd

BAND_BP, BAND_POINTS, BAND_ILLINOIS_MONEY, BAND_OREGON_MONEY = 5.0, 5.0, 58.22, 61.32   # record entries 68 to 72
# row -> (lower, same, higher) in percent; record entries 66 and 68
GUESS = {1: (70, 25, 5), 2: (50, 40, 10), 3: (80, 20, 0), 4: (50, 50, 0), 5: (50, 0, 50), 6: (9, 90, 1),
         7: (70, 25, 5), 8: (50, 40, 10), 9: (90, 9, 1), 10: (90, 9, 1), 11: (0, 50, 50), 12: (0, 50, 50)}
GUESSED_SIZE = {1: -20.0, 3: -300.0, 7: -20.0, 9: -300.0}


def category(difference: float, band: float) -> str:
    """lower, same or higher, by the band. Pure."""
    return "same" if abs(difference) <= band else ("lower" if difference < 0 else "higher")


def compare(values: pd.Series, lever: pd.Series, yes_no: bool) -> dict:
    """Rows and average per group and their difference, over rows where the value is present. Pure."""
    keep = values.notna() & lever.notna()
    v, g = values[keep].astype("float64"), lever[keep]
    if yes_no and set(v.unique()) <= {0.0, 100.0}:
        v = v / 100.0   # two Illinois columns store yes as 100 and no as 0 (found 2026-11-19)
    if yes_no and not set(v.unique()) <= {0.0, 1.0}:
        raise SystemExit(f"STOP: a yes-or-no outcome holds values other than 0 and 1 (or 0 and 100): {sorted(set(v.unique()))[:6]}")
    scale = 100.0 if yes_no else 1.0
    a, b = v[g == 1], v[g == 0]
    return {"n_lever": len(a), "n_comparison": len(b), "lever": scale * a.mean(), "comparison": scale * b.mean(), "difference": scale * (a.mean() - b.mean())}


def illinois(name: str, column: str) -> tuple[pd.Series, pd.Series]:
    d = hd.load_training("illinois_wellness", name)
    return d[column], d["treat"]


desc = hd.load_training("oregon_health_insurance", "oregonhie_descriptive_vars.csv")[["person_id", "treatment"]]
inp = hd.load_training("oregon_health_insurance", "oregonhie_inperson_vars.csv")
inp = inp.merge(desc, on="person_id", how="left", validate="one_to_one")
both_bp = inp.bp_sar_inp.notna() & inp.bp_dar_inp.notna()
oregon_high_bp = ((inp.bp_sar_inp >= 130) | (inp.bp_dar_inp >= 80)).astype("float64").where(both_bp)

ROWS = [  # (row, dataset, outcome, unit, yes_no, band, values, lever)
    (1, "Illinois", "Systolic blood pressure", "mm Hg", False, BAND_BP, *illinois("biometrics.csv", "systolic_2017")),
    (2, "Illinois", "High blood pressure (130/80+)", "percent", True, BAND_POINTS, *illinois("biometrics.csv", "high_bp_2017")),
    (3, "Illinois", "Average monthly spending", "dollars a month", False, BAND_ILLINOIS_MONEY, *illinois("claims.csv", "spend_0816_0717")),
    (4, "Illinois", "Any medical spending", "percent", True, BAND_POINTS, *illinois("claims.csv", "nonzero_spend_0816_0717")),
    (5, "Illinois", "Any primary-care visit", "percent", True, BAND_POINTS, *illinois("claims.csv", "pcp_any_visits_0816_0717")),
    (6, "Illinois", "Current smoker", "percent", True, BAND_POINTS, *illinois("online_surveys.csv", "cursmk_0717")),
    (7, "Oregon", "Systolic blood pressure", "mm Hg", False, BAND_BP, inp.bp_sar_inp, inp.treatment),
    (8, "Oregon", "High blood pressure (130/80+)", "percent", True, BAND_POINTS, oregon_high_bp, inp.treatment),
    (9, "Oregon", "Out-of-pocket spending", "dollars a year", False, BAND_OREGON_MONEY, inp.tot_med_spend_other_inp, inp.treatment),
    (10, "Oregon", "Any out-of-pocket spending", "percent", True, BAND_POINTS, inp.any_oop_spending_inp, inp.treatment),
    (11, "Oregon", "Got all needed medical care", "percent", True, BAND_POINTS, inp.needmet_med_inp, inp.treatment),
    (12, "Oregon", "Cholesterol checked", "percent", True, BAND_POINTS, inp.chl_chk_inp, inp.treatment),
]

lines = ["# Plain first comparison on the training copies", "",
         "Made by `plain_comparison.py`. Lever group: Illinois, eligible for the wellness programme; Oregon, drawn in the lottery. Difference = lever group minus comparison group.",
         "Plain: Oregon household sizes together, no survey weights, only rows with a value. No test copy was read.", "",
         "| # | Dataset | Outcome | Unit | Lever group (rows) | Comparison group (rows) | Difference | Band | Falls in | Chance the first guess gave it | Guessed size |", "|---|---|---|---|---|---|---|---|---|---|---|"]
print("row | dataset | outcome | unit | n lever | lever | n comparison | comparison | difference | relative change percent | band | category | guess chance percent | guessed size")
for row, dataset, outcome, unit, yes_no, band, values, lever in ROWS:
    r = compare(values, lever, yes_no)
    cat = category(r["difference"], band)
    chance = GUESS[row][("lower", "same", "higher").index(cat)]
    size = GUESSED_SIZE.get(row)
    rel = 100 * r["difference"] / r["comparison"]
    print(row, "|", dataset, "|", outcome, "|", unit, "|", r["n_lever"], "|", round(r["lever"], 2), "|", r["n_comparison"], "|", round(r["comparison"], 2), "|", round(r["difference"], 2),
          "|", round(rel, 1), "|", band, "|", cat, "|", chance, "|", size if size is not None else "none")
    diff_unit = "points" if yes_no else unit
    lines.append(f"| {row} | {dataset} | {outcome} | {unit} | {r['lever']:.2f} ({r['n_lever']:,}) | {r['comparison']:.2f} ({r['n_comparison']:,}) | {r['difference']:+.2f} {diff_unit} | {band:g} | {cat} | {chance}% | {'none' if size is None else f'{size:+g}'} |")
(HERE / "Plain first comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

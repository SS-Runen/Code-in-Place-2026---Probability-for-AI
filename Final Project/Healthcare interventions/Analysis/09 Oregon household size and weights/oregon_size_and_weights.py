"""Oregon: the six comparisons again, within household size on the lottery list and with the survey weights.

Ordered by the student on 2026-11-19 after the plain comparison. Training copies only, through health_data.
Four versions of the difference (drawn minus not drawn) per outcome:
    plain              all household sizes together, no weights (as in folder 08)
    within size        the difference inside each household size, combined with each size counted by its share of rows
    weighted           all sizes together, each person counted by weight_total_inp
    weighted, within   both: inside each size with weights, combined by each size's share of the summed weights
How the sizes are combined is a choice made by the AI to fill a gap; the per-size numbers are printed so that
another combination can be made from them.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import pandas as pd

import health_data as hd

BANDS = {7: 5.0, 8: 5.0, 9: 61.32, 10: 5.0, 11: 5.0, 12: 5.0}


def wmean(v: pd.Series, w: pd.Series) -> float:
    """Weighted average. Pure."""
    return float((v * w).sum() / w.sum())


def difference(d: pd.DataFrame, weighted: bool) -> float:
    """Drawn minus not drawn of column 'v' in one table. Pure."""
    a, b = d[d.treatment == 1], d[d.treatment == 0]
    return (wmean(a.v, a.w) - wmean(b.v, b.w)) if weighted else float(a.v.mean() - b.v.mean())


def within_size(d: pd.DataFrame, weighted: bool) -> tuple[float, list]:
    """The differences inside each household size, combined by each size's share (of rows, or of summed weights). Pure."""
    parts = []
    for size, g in d.groupby("numhh_list"):
        if (g.treatment == 1).any() and (g.treatment == 0).any():
            parts.append((int(size), int((g.treatment == 1).sum()), int((g.treatment == 0).sum()), difference(g, weighted), float(g.w.sum()) if weighted else float(len(g))))
    total = sum(p[4] for p in parts)
    return sum(p[3] * p[4] for p in parts) / total, parts


def category(x: float, band: float) -> str:
    return "same" if abs(x) <= band else ("lower" if x < 0 else "higher")


desc = hd.load_training("oregon_health_insurance", "oregonhie_descriptive_vars.csv")[["person_id", "treatment", "numhh_list"]]
inp = hd.load_training("oregon_health_insurance", "oregonhie_inperson_vars.csv").merge(desc, on="person_id", how="left", validate="one_to_one")
both = inp.bp_sar_inp.notna() & inp.bp_dar_inp.notna()
inp["high_bp"] = ((inp.bp_sar_inp >= 130) | (inp.bp_dar_inp >= 80)).astype("float64").where(both)
OUTCOMES = [(7, "Systolic blood pressure, mm Hg", "bp_sar_inp", 1.0), (8, "High blood pressure, percent", "high_bp", 100.0), (9, "Out-of-pocket spending, dollars a year", "tot_med_spend_other_inp", 1.0),
            (10, "Any out-of-pocket spending, percent", "any_oop_spending_inp", 100.0), (11, "Got all needed care, percent", "needmet_med_inp", 100.0), (12, "Cholesterol checked, percent", "chl_chk_inp", 100.0)]

print("weights: rows with a value", int(inp.weight_total_inp.notna().sum()), "| smallest", round(float(inp.weight_total_inp.min()), 3), "| largest", round(float(inp.weight_total_inp.max()), 3))
lines = ["# Oregon: household size and survey weights", "", "Made by `oregon_size_and_weights.py` on the training copies. Difference = drawn minus not drawn. No test copy was read.", "",
         "| # | Outcome | Plain | Within household size | Weighted | Weighted, within size | Band | Category in each version |", "|---|---|---|---|---|---|---|---|"]
print("row | outcome | plain | within size | weighted | weighted within size | categories")
detail = []
for row, label, col, scale in OUTCOMES:
    d = pd.DataFrame({"v": inp[col].astype("float64") * scale, "w": inp.weight_total_inp.astype("float64"), "treatment": inp.treatment, "numhh_list": inp.numhh_list})
    d = d[d.v.notna() & d.w.notna()]
    plain, weighted = difference(d, False), difference(d, True)
    ws, parts = within_size(d, False)
    wws, wparts = within_size(d, True)
    cats = [category(x, BANDS[row]) for x in (plain, ws, weighted, wws)]
    print(row, "|", label, "|", round(plain, 2), "|", round(ws, 2), "|", round(weighted, 2), "|", round(wws, 2), "|", cats)
    lines.append(f"| {row} | {label} | {plain:+.2f} | {ws:+.2f} | {weighted:+.2f} | {wws:+.2f} | {BANDS[row]:g} | {', '.join(cats)} |")
    for (size, n1, n0, diff, _), (_, _, _, wdiff, _) in zip(parts, wparts):
        detail.append((row, size, n1, n0, diff, wdiff))
print("row | household size | rows drawn | rows not drawn | difference | weighted difference")
lines += ["", "## Inside each household size", "", "| # | Household size on the list | Rows drawn | Rows not drawn | Difference | Weighted difference |", "|---|---|---|---|---|---|"]
for row, size, n1, n0, diff, wdiff in detail:
    print(row, "|", size, "|", n1, "|", n0, "|", round(diff, 2), "|", round(wdiff, 2))
    lines.append(f"| {row} | {size} | {n1:,} | {n0:,} | {diff:+.2f} | {wdiff:+.2f} |")
(HERE / "Oregon household size and weights.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

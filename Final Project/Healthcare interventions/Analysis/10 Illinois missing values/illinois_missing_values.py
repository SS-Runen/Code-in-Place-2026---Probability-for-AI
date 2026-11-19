"""Illinois: who has a value for each of the six outcomes, and does that differ between the two groups?

Ordered by the student on 2026-11-19. Training copies only, through health_data. Three parts:
    1. Share of each group with a value for the outcome.
    2. Among rows with a value: the starting characteristics of the two groups (they should be alike if having a
       value does not depend on the group).
    3. Where the same file holds the measure from before the programme: its difference between the groups among
       rows with a follow-up value, and the difference of the change from before to after among rows with both.
    4. Monthly spending weighted by the share of months with coverage, as in the data provider's example.
Which checks to run was not ordered; the AI chose these to fill the gap.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import pandas as pd

import health_data as hd

OUTCOMES = [  # (row, label, file, outcome, value before the programme or None, scale for yes-or-no columns stored as 0 and 1)
    (1, "Systolic blood pressure, mm Hg", "biometrics.csv", "systolic_2017", "systolic_2016", 1.0),
    (2, "High blood pressure, percent", "biometrics.csv", "high_bp_2017", "high_bp_2016", 1.0),
    (3, "Monthly spending, dollars", "claims.csv", "spend_0816_0717", "spend_0715_0716", 1.0),
    (4, "Any spending, percent", "claims.csv", "nonzero_spend_0816_0717", "nonzero_spend_0715_0716", 100.0),
    (5, "Any primary-care visit, percent", "claims.csv", "pcp_any_visits_0816_0717", "pcp_any_visits_1015_0716", 1.0),
    (6, "Current smoker, percent", "online_surveys.csv", "cursmk_0717", "cursmk_0716", 100.0),
]
START = ["male", "age50", "age37_49", "white"]


def gap(d: pd.DataFrame, col: str, scale: float = 1.0) -> tuple[float, float, float, int, int]:
    """Eligible average, control average, difference, and rows, over rows where col has a value. Pure."""
    k = d[d[col].notna()]
    a, b = k.loc[k.treat == 1, col].astype("float64") * scale, k.loc[k.treat == 0, col].astype("float64") * scale
    return float(a.mean()), float(b.mean()), float(a.mean() - b.mean()), len(a), len(b)


tables = {f: hd.load_training("illinois_wellness", f) for f in {o[2] for o in OUTCOMES}}
L = ["# Illinois: missing values", "", "Made by `illinois_missing_values.py` on the training copies. Difference = eligible minus control. No test copy was read.", ""]

print("=== 1 share of each group with a value")
L += ["## 1. Share of each group with a value", "", "| # | Outcome | Eligible: rows with a value of all rows | Control: rows with a value of all rows | Difference, points |", "|---|---|---|---|---|"]
for row, label, f, col, before, scale in OUTCOMES:
    d = tables[f]
    e, c = d[d.treat == 1], d[d.treat == 0]
    pe, pc = 100 * e[col].notna().mean(), 100 * c[col].notna().mean()
    print(row, "|", label, "|", int(e[col].notna().sum()), len(e), round(pe, 1), "|", int(c[col].notna().sum()), len(c), round(pc, 1), "|", round(pe - pc, 1))
    L.append(f"| {row} | {label} | {int(e[col].notna().sum()):,} of {len(e):,} ({pe:.1f}%) | {int(c[col].notna().sum()):,} of {len(c):,} ({pc:.1f}%) | {pe - pc:+.1f} |")

print("=== 2 starting characteristics among rows with a value, percent: eligible | control | difference")
L += ["", "## 2. Starting characteristics among rows with a value (percent)", "", "| File and outcome | Characteristic | Eligible | Control | Difference, points |", "|---|---|---|---|---|"]
for f, col in (("biometrics.csv", "systolic_2017"), ("claims.csv", "spend_0816_0717"), ("online_surveys.csv", "cursmk_0717")):
    k = tables[f][tables[f][col].notna()]
    for s in START:
        a, b, diff, _, _ = gap(k, s, 100.0)
        print(f, col, "|", s, "|", round(a, 1), "|", round(b, 1), "|", round(diff, 1))
        L.append(f"| `{f}`, `{col}` | `{s}` | {a:.1f} | {b:.1f} | {diff:+.1f} |")

print("=== 3 the measure before the programme")
L += ["", "## 3. The same measure before the programme", "", "| # | Outcome | Rows with a before value: eligible, control | Before, among rows with a follow-up value: difference (rows) | Change from before to after, among rows with both: difference (rows) |", "|---|---|---|---|---|"]
for row, label, f, col, before, scale in OUTCOMES:
    d = tables[f]
    ne, nc = int(d.loc[d.treat == 1, before].notna().sum()), int(d.loc[d.treat == 0, before].notna().sum())
    k = d[d[col].notna() & d[before].notna()].copy()
    if (k.treat == 1).any() and (k.treat == 0).any():
        _, _, bdiff, n1, n0 = gap(k, before, scale)
        k["change"] = k[col].astype("float64") - k[before].astype("float64")
        _, _, cdiff, _, _ = gap(k, "change", scale)
        text_b, text_c = f"{bdiff:+.2f} ({n1:,} and {n0:,})", f"{cdiff:+.2f} ({n1:,} and {n0:,})"
    else:
        text_b = text_c = "cannot be calculated: one group has no row with both values"
    print(row, "|", label, "| before present", ne, nc, "|", text_b, "|", text_c)
    L.append(f"| {row} | {label} | {ne:,}, {nc:,} | {text_b} | {text_c} |")

print("=== 4 monthly spending weighted by the share of months with coverage")
d = tables["claims.csv"]; k = d[d.spend_0816_0717.notna() & d.covg_0816_0717.notna()]
e, c = k[k.treat == 1], k[k.treat == 0]
we = float((e.spend_0816_0717 * e.covg_0816_0717).sum() / e.covg_0816_0717.sum()); wc = float((c.spend_0816_0717 * c.covg_0816_0717).sum() / c.covg_0816_0717.sum())
print("eligible", round(we, 2), "| control", round(wc, 2), "| difference", round(we - wc, 2), "| rows", len(e), len(c), "| unweighted difference", round(float(e.spend_0816_0717.mean() - c.spend_0816_0717.mean()), 2))
L += ["", "## 4. Monthly spending weighted by the share of months with coverage", "", f"Eligible ${we:.2f}, control ${wc:.2f}, difference {we - wc:+.2f} dollars a month ({len(e):,} and {len(c):,} rows). Unweighted difference: {float(e.spend_0816_0717.mean() - c.spend_0816_0717.mean()):+.2f}."]
(HERE / "Illinois missing values.md").write_text("\n".join(L) + "\n", encoding="utf-8")

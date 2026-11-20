"""Revisions of the Illinois analysis prompted by the study's paper (Jones, Molitor and Reif, 2019), 2026-11-19.

Training copies only, through health_data; no test copy is read. (Since 2026-11-20 adjusted_jobs takes the function that
loads a copy as a parameter, with health_data.load_training as its default; see the note in chance_check.py.)
    1. Counts the paper states for the whole sample, recounted on the training copies (not expected to be equal,
       because the training copies hold four fifths of the people).
    2. The paper's comparisons can include the value of the outcome from before the programme as a control.
       For the four outcomes whose file holds that earlier value (rows 3 to 6), the difference between the groups
       is calculated twice on the same rows: plain, and adjusted for the earlier value
           adjusted = (average after, eligible - control) - slope x (average before, eligible - control)
       where the slope is fitted inside the groups. Standard errors by 2,000 seeded redraws of rows within groups.
       Row 3 (dollars) is weighted by the share of months with coverage, as the student decided.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
import numpy as np

import chance_check as cc
import health_data as hd

REDRAWS, BATCH = 2000, 100


def sums(y: np.ndarray, x: np.ndarray, w: np.ndarray, idx: np.ndarray | None) -> tuple:
    """Weighted sums needed for averages and for the slope; idx has shape (redraws, rows) or is None. Pure."""
    if idx is not None:
        y, x, w = y[idx], x[idx], w[idx]
    ax = None if idx is None else 1
    return w.sum(axis=ax), (w * x).sum(axis=ax), (w * y).sum(axis=ax), (w * x * x).sum(axis=ax), (w * x * y).sum(axis=ax)


def differences(groups: dict, idx: dict | None) -> tuple:
    """(plain difference, adjusted difference) of eligible minus control. Pure."""
    s = {g: sums(*groups[g], None if idx is None else idx[g]) for g in (1, 0)}
    mean_y = {g: s[g][2] / s[g][0] for g in s}
    mean_x = {g: s[g][1] / s[g][0] for g in s}
    sxy = sum(s[g][4] - s[g][1] * s[g][2] / s[g][0] for g in s)
    sxx = sum(s[g][3] - s[g][1] ** 2 / s[g][0] for g in s)
    plain = mean_y[1] - mean_y[0]
    return plain, plain - (sxy / sxx) * (mean_x[1] - mean_x[0])


def adjusted_jobs(load=hd.load_training) -> list:
    """Rows 3 to 6: (row, label, {group: (values after, values before, weights)}), on rows that have both values. load(dataset, name) gives a copy; default: the training copies."""
    claims = load("illinois_wellness", "claims.csv")
    surv = load("illinois_wellness", "online_surveys.csv")
    jobs = [(3, "Monthly spending, dollars, weighted", claims, "spend_0816_0717", "spend_0715_0716", "covg_0816_0717", False),
            (4, "Any spending, points", claims, "nonzero_spend_0816_0717", "nonzero_spend_0715_0716", None, True),
            (5, "Any primary-care visit, points", claims, "pcp_any_visits_0816_0717", "pcp_any_visits_1015_0716", None, True),
            (6, "Current smoker, points", surv, "cursmk_0717", "cursmk_0716", None, True)]
    out = []
    for row, label, table, ycol, xcol, wcol, yn in jobs:
        y = cc.yes_no(table[ycol]) if yn else table[ycol].astype("float64")
        x = cc.yes_no(table[xcol]) if yn else table[xcol].astype("float64")
        w = table[wcol].astype("float64") if wcol else y * 0 + 1.0
        keep = y.notna() & x.notna() & w.notna()
        out.append((row, label, {g: (y[keep & (table.treat == g)].to_numpy(), x[keep & (table.treat == g)].to_numpy(), w[keep & (table.treat == g)].to_numpy()) for g in (1, 0)}))
    return out


def redraw_both(groups: dict, row: int, purpose: str | None = None) -> tuple[np.ndarray, np.ndarray]:
    """REDRAWS redrawn (plain, adjusted) differences; rows are redrawn inside each group. Fixed by the purpose text.

    Without a purpose the row's own purpose text is used, which gives the project's reference numbers. Another purpose
    gives other random numbers (used by `22 Replication check/redraw_tolerance.py`, added 2026-11-19).
    """
    rng = hd.analysis_rng(purpose or f"illinois revisions 2026-11-19, row {row}")
    rp, ra = [], []
    for _ in range(REDRAWS // BATCH):
        idx = {g: rng.integers(0, len(groups[g][0]), size=(BATCH, len(groups[g][0]))) for g in (1, 0)}
        a, b = differences(groups, idx)
        rp.append(a); ra.append(b)
    return np.concatenate(rp), np.concatenate(ra)


def main() -> None:
    print("=== 1 design counts, training copies")
    part = hd.load_training("illinois_wellness", "participation.csv")
    e = part[part.treat == 1]
    for label, col in (("completed the first-year health risk assessment (it follows the screening)", "hra_c_yr1"), ("completed a fall activity, first year", "activity_f_c_yr1"),
                       ("completed a spring activity, first year", "activity_s_c_yr1")):
        print("eligible |", label, "| percent", round(100 * float(e[col].mean()), 1), "| rows", len(e))
    claims = hd.load_training("illinois_wellness", "claims.csv")
    print("rows with a spending value, share of all rows, percent", round(100 * float(claims.spend_0816_0717.notna().mean()), 1))
    surv = hd.load_training("illinois_wellness", "online_surveys.csv")
    for g, name in ((1, "eligible"), (0, "control")):
        print("answered the 2017 follow-up survey (smoking question) |", name, "| percent", round(100 * float(surv.loc[surv.treat == g, "cursmk_0717"].notna().mean()), 1))

    print("=== 2 rows 3 to 6: plain difference and difference adjusted for the value before the programme, on the same rows")
    print("row | outcome | rows eligible, control | plain difference | its standard error | in standard errors | adjusted difference | its standard error | in standard errors | adjusted standard error as percent of plain")
    L = ["# Illinois: differences adjusted for the value before the programme", "",
         "Made by `illinois_revisions.py` on the training copies. Difference = eligible minus control, on rows that have both the earlier and the later value. No test copy was read.", "",
         "| # | Outcome | Rows: eligible, control | Plain difference | Standard error | Adjusted difference | Standard error |", "|---|---|---|---|---|---|---|"]
    for row, label, groups in adjusted_jobs():
        plain, adjusted = differences(groups, None)
        rp, ra = redraw_both(groups, row)
        se_p, se_a = float(rp.std(ddof=1)), float(ra.std(ddof=1))
        n1, n0 = len(groups[1][0]), len(groups[0][0])
        print(row, "|", label, "|", n1, n0, "|", round(float(plain), 2), "|", round(se_p, 3), "|", round(float(plain) / se_p, 2), "|", round(float(adjusted), 2), "|", round(se_a, 3), "|", round(float(adjusted) / se_a, 2), "|", round(100 * se_a / se_p))
        L.append(f"| {row} | {label} | {n1:,}, {n0:,} | {plain:+.2f} | {se_p:.2f} | {adjusted:+.2f} | {se_a:.2f} |")
    (HERE / "Illinois adjusted differences.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

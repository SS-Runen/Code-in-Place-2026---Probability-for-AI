"""The numbers behind the adjusted differences and their standard errors, laid open (student's questions, 2026-11-19).

Training copies only, through health_data; no test copy is read.
    1. For rows 3 to 6: the straight line that was fitted, with all its numbers, calculated two ways
       (the closed form used in illinois_revisions.py, and a general least-squares solver).
    2. The standard error two ways: from the 2,000 redraws, and from a textbook formula for a fitted line that
       allows each person their own amount of noise.
    3. The settings of the redraws: sizes, purposes and seeds, and how exact 2,000 redraws are.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
sys.path.insert(0, str(HERE.parent / "18 Illinois revisions from the paper"))
import numpy as np

import chance_check as cc
import health_data as hd
import illinois_revisions as ir


def slope_inside(y: np.ndarray, x: np.ndarray, w: np.ndarray) -> float:
    """Weighted least-squares slope of y on x inside one set of rows. Pure."""
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.sum(w * (x - mx) * (y - my)) / np.sum(w * (x - mx) ** 2))


def line_by_solver(groups: dict) -> tuple[np.ndarray, float]:
    """(intercept, change for the eligible, slope) by a general weighted least-squares solver, and the
    standard error of the change from the formula that allows each person their own amount of noise. Pure."""
    y = np.concatenate([groups[1][0], groups[0][0]])
    x = np.concatenate([groups[1][1], groups[0][1]])
    w = np.concatenate([groups[1][2], groups[0][2]])
    t = np.concatenate([np.ones(len(groups[1][0])), np.zeros(len(groups[0][0]))])
    X = np.column_stack([np.ones(len(y)), t, x])
    root = np.sqrt(w)
    coef, *_ = np.linalg.lstsq(X * root[:, None], y * root, rcond=None)
    resid = y - X @ coef
    bread = np.linalg.inv(X.T @ (X * w[:, None]))
    meat = (X * (w * resid)[:, None]).T @ (X * (w * resid)[:, None])
    cov = bread @ meat @ bread * len(y) / (len(y) - X.shape[1])
    return coef, float(math.sqrt(cov[1, 1]))


print("=== 1 the fitted line for each adjusted outcome:  later value = start + change x eligible + slope x earlier value")
print("row | outcome | rows eligible, control | earlier average eligible, control | later average eligible, control | plain difference | slope (closed form) | slope (solver) | start | change = adjusted difference (closed form) | (solver) | slope inside eligible only | inside control only | link between earlier and later value (correlation)")
jobs = ir.adjusted_jobs()
formula_se = {}
for row, label, groups in jobs:
    (y1, x1, w1), (y0, x0, w0) = groups[1], groups[0]
    mx1, mx0 = np.average(x1, weights=w1), np.average(x0, weights=w0)
    my1, my0 = np.average(y1, weights=w1), np.average(y0, weights=w0)
    sxy = np.sum(w1 * (x1 - mx1) * (y1 - my1)) + np.sum(w0 * (x0 - mx0) * (y0 - my0))
    sxx = np.sum(w1 * (x1 - mx1) ** 2) + np.sum(w0 * (x0 - mx0) ** 2)
    slope = float(sxy / sxx)
    plain, adjusted = ir.differences(groups, None)
    coef, formula_se[row] = line_by_solver(groups)
    yy, xx, ww = np.concatenate([y1 - my1, y0 - my0]), np.concatenate([x1 - mx1, x0 - mx0]), np.concatenate([w1, w0])
    corr = float(np.sum(ww * xx * yy) / math.sqrt(np.sum(ww * xx ** 2) * np.sum(ww * yy ** 2)))
    print(row, "|", label, "|", len(y1), len(y0), "|", round(float(mx1), 3), round(float(mx0), 3), "|", round(float(my1), 3), round(float(my0), 3), "|", round(float(plain), 3), "|", round(slope, 4), "|", round(float(coef[2]), 4),
          "|", round(float(coef[0]), 3), "|", round(float(adjusted), 3), "|", round(float(coef[1]), 3), "|", round(slope_inside(y1, x1, w1), 4), "|", round(slope_inside(y0, x0, w0), 4), "|", round(corr, 3))
    print("    check: plain difference - slope x (difference of the earlier averages) =", round(float(plain), 3), "-", round(slope, 4), "x", round(float(mx1 - mx0), 3), "=", round(float(plain) - slope * float(mx1 - mx0), 3))

print("=== 2 standard error of the adjusted difference, two ways")
print("row | from the 2,000 redraws | from the formula for a fitted line | average of the redrawn differences | the difference itself")
for row, label, groups in jobs:
    r = ir.redraw_both(groups, row)[1]
    print(row, "|", round(float(r.std(ddof=1)), 3), "|", round(formula_se[row], 3), "|", round(float(r.mean()), 3), "|", round(float(ir.differences(groups, None)[1]), 3))

print("=== 3 settings of the redraws")
print("redraws per outcome", ir.REDRAWS, "| made in batches of", ir.BATCH, "| the same numbers in chance_check.py:", cc.REDRAWS, cc.BATCH)
print("how exact a spread from 2,000 redraws is: about plus or minus", round(100 / math.sqrt(2 * (ir.REDRAWS - 1)), 1), "percent of the standard error")
print("seed text of the project:", hd.ANALYSIS_SEED_TEXT)
for row in (1, 2):
    purpose = f"chance check 2026-11-19, row {row}, plain"
    print("row", row, "| purpose:", purpose, "| seed number", hd.analysis_seed(purpose))
for row, _, _ in jobs:
    purpose = f"illinois revisions 2026-11-19, row {row}"
    print("row", row, "| purpose:", purpose, "| seed number", hd.analysis_seed(purpose))
for row in range(7, 13):
    purpose = f"chance check 2026-11-19, row {row}, weighted, within household size"
    print("row", row, "| purpose:", purpose, "| seed number", hd.analysis_seed(purpose))
print("units redrawn (lever group, control group; Oregon: households, summed over household sizes)")
for row, label, version, cells, _, _ in cc.build_jobs():
    if (row in (1, 2) and version == "plain") or (row >= 7 and version == "weighted, within household size"):
        print("row", row, "|", sum(len(c[0]) for c in cells), sum(len(c[2]) for c in cells), "| cells", len(cells), "|", [(len(c[0]), len(c[2])) for c in cells])
for row, _, groups in jobs:
    print("row", row, "|", len(groups[1][0]), len(groups[0][0]), "| cells 1")

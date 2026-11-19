"""Numbers behind three answers about the draft story (student's questions, 2026-11-19).

Training copies only, through health_data; no test copy is read. Example outcome: Illinois systolic blood
pressure one year later (row 1), because it needs no weights.
    1. Which average serves as the reference when the standard error is calculated?
    2. A spread across people against a spread across repetitions of the study.
    3. Where the square root of five comes from, and that it is not the 95 percent number.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
import numpy as np
from scipy.stats import norm

import chance_check as cc
import health_data as hd

t = hd.load_training("illinois_wellness", "biometrics.csv")[["treat", "systolic_2017"]].dropna()
e, c = t.loc[t.treat == 1, "systolic_2017"].to_numpy(dtype="float64"), t.loc[t.treat == 0, "systolic_2017"].to_numpy(dtype="float64")
d = float(e.mean() - c.mean())

print("=== 1 the standard error of the difference: each group is measured around its own average")
se_e, se_c = float(e.std(ddof=1) / math.sqrt(len(e))), float(c.std(ddof=1) / math.sqrt(len(c)))
print("eligible | rows", len(e), "| average", round(float(e.mean()), 3), "| spread around its own average", round(float(e.std(ddof=1)), 3), "| standard error of its average", round(se_e, 3))
print("control  | rows", len(c), "| average", round(float(c.mean()), 3), "| spread around its own average", round(float(c.std(ddof=1)), 3), "| standard error of its average", round(se_c, 3))
print("difference", round(d, 3), "| standard error of the difference by formula, root of the two squared", round(math.sqrt(se_e ** 2 + se_c ** 2), 3))
pooled = math.sqrt((np.sum((e - e.mean()) ** 2) + np.sum((c - c.mean()) ** 2)) / (len(e) + len(c) - 2))
print("the same with one shared spread for both groups (what 'no difference' would allow)", round(pooled * math.sqrt(1 / len(e) + 1 / len(c)), 3))
job = [j for j in cc.build_jobs() if j[0] == 1][0]
r = cc.redraw(job[3], "chance check 2026-11-19, row 1, plain")
print("by redrawing: spread of the 2,000 redrawn differences", round(float(r.std(ddof=1)), 3), "| their average", round(float(r.mean()), 3), "| the observed difference", round(d, 3))
print("if the control average were taken as a known population average: standard error", round(se_e, 3), "| difference in such standard errors", round(d / se_e, 2),
      "| with the noise of both groups", round(d / math.sqrt(se_e ** 2 + se_c ** 2), 2))

print("=== 2 two different spreads")
print("across people (how much one person differs from another), mm Hg", round(float(pooled), 2), "| across repetitions (how much the difference of averages would move), mm Hg", round(float(r.std(ddof=1)), 2))

print("=== 3 the square root of five")
print("square root of 5", round(math.sqrt(5), 4), "| number of standard deviations that hold 95 percent of a normal curve", round(float(norm.ppf(0.975)), 4))
print("share of a normal curve within the square root of 5 standard deviations, percent", round(100 * (2 * norm.cdf(math.sqrt(5)) - 1), 2))
print("variance of the training difference, in squared standard errors", 1, "| variance of a test set a quarter of the size", 4, "| sum", 5, "| its root", round(math.sqrt(5), 3))
print("half-width of the predicted 95 percent range, in training standard errors: 1.96 x root 5 =", round(float(norm.ppf(0.975)) * math.sqrt(5), 2))
print("rows of test copy over rows of training copy | Illinois", round(967 / 3867, 4), "| Oregon in-person file", round(4279 / 16466, 4),
      "| factor for the test standard error: Illinois", round(math.sqrt(3867 / 967), 3), "| Oregon", round(math.sqrt(16466 / 4279), 3))
print("the 80-to-20 check of folder 15, restated in standard errors of the larger part (rule: root 5 = 2.236): observed", round(2.41 * math.sqrt(0.8), 2), "to", round(2.70 * math.sqrt(0.8), 2))

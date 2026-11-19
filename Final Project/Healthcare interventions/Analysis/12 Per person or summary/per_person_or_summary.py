"""Does fitting per person give other parameters than fitting to summary statistics? (student's question, 2026-11-19)

Demonstrations on the training copies, with the simplest stories and with the control group as the reference:
    yes-or-no outcome   chance of yes = sigmoid(a + b * lever)            (logistic regression with one input)
    amount              normal curve with mean m + d * lever and one spread s
"lever" is 1 for the group that got the lever and 0 for the control group, so a and m describe the control group
and b and d are the change against it. These are demonstrations for one design question. They are not the
project's model, which the student has not chosen yet. No test copy is read.

    1. Yes-or-no (Illinois, current smoker): parameters from a per-person search against parameters from two shares.
    2. Amount (Illinois, systolic blood pressure): parameters from a per-person search against parameters from
       group averages and the spread.
    3. The control group as a reference is itself measured with noise.
    4. On the rows a story was fitted to, the story with an effect never scores below the story without one.
    5. Where an average and a spread are not enough: Oregon out-of-pocket spending.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

import health_data as hd

LN10 = math.log(10)


def bernoulli_score(y: np.ndarray, x: np.ndarray, a: float, b: float) -> float:
    """Sum over people of log10 of the chance the story gives to what each person answered. Pure."""
    p = 1 / (1 + np.exp(-(a + b * x)))
    return float(np.sum(np.where(y == 1, np.log(p), np.log(1 - p))) / LN10)


def normal_score(v: np.ndarray, x: np.ndarray, m: float, d: float, s: float) -> float:
    """Sum over people of log10 of the height of the normal curve at each person's value. Pure."""
    return float(np.sum(norm.logpdf(v, loc=m + d * x, scale=s)) / LN10)


def logit(p: float) -> float:
    return math.log(p / (1 - p))


# ------------------------------------------------------------------ 1 yes-or-no
t = hd.load_training("illinois_wellness", "online_surveys.csv")[["treat", "cursmk_0717"]].dropna()
y, x = t.cursmk_0717.to_numpy(dtype="float64"), t.treat.to_numpy(dtype="float64")
fit = minimize(lambda q: -bernoulli_score(y, x, q[0], q[1]), x0=[0.0, 0.0], method="BFGS")
p0, p1 = float(y[x == 0].mean()), float(y[x == 1].mean())
print("=== 1 yes-or-no outcome: Illinois, current smoker one year later")
print("rows", len(y), "| control", int((x == 0).sum()), "| eligible", int((x == 1).sum()))
print("per-person search   | a", round(fit.x[0], 4), "| b", round(fit.x[1], 4), "| score", round(-fit.fun, 3))
print("from the two shares | a", round(logit(p0), 4), "| b", round(logit(p1) - logit(p0), 4), "| score", round(bernoulli_score(y, x, logit(p0), logit(p1) - logit(p0)), 3))
k0, n0, k1, n1 = int(y[x == 0].sum()), int((x == 0).sum()), int(y[x == 1].sum()), int((x == 1).sum())
from_counts = (k0 * math.log10(p0) + (n0 - k0) * math.log10(1 - p0) + k1 * math.log10(p1) + (n1 - k1) * math.log10(1 - p1))
print("score from four counts only", round(from_counts, 3))
print("the same change on three scales | points", round(100 * (p1 - p0), 2), "| relative to control, percent", round(100 * (p1 / p0 - 1), 1), "| odds ratio", round(math.exp(logit(p1) - logit(p0)), 3))

# ------------------------------------------------------------------ 2 amount
t = hd.load_training("illinois_wellness", "biometrics.csv")[["treat", "systolic_2017"]].dropna()
v, g = t.systolic_2017.to_numpy(dtype="float64"), t.treat.to_numpy(dtype="float64")
fit = minimize(lambda q: -normal_score(v, g, q[0], q[1], math.exp(q[2])), x0=[float(v.mean()), 0.0, math.log(float(v.std()))], method="BFGS")
m0, m1 = float(v[g == 0].mean()), float(v[g == 1].mean())
s_ml = math.sqrt(float(np.sum((v - np.where(g == 1, m1, m0)) ** 2) / len(v)))
print("=== 2 amount: Illinois, systolic blood pressure one year later, mm Hg")
print("rows", len(v), "| control", int((g == 0).sum()), "| eligible", int((g == 1).sum()))
print("per-person search         | m", round(fit.x[0], 3), "| d", round(fit.x[1], 3), "| s", round(math.exp(fit.x[2]), 3), "| score", round(-fit.fun, 3))
print("from averages and spread  | m", round(m0, 3), "| d", round(m1 - m0, 3), "| s", round(s_ml, 3), "| score", round(normal_score(v, g, m0, m1 - m0, s_ml), 3))
print("score from the row count and the spread only", round(-len(v) / 2 * (math.log10(2 * math.pi * s_ml ** 2) + 1 / LN10), 3))

# ------------------------------------------------------------------ 3 the reference has noise too
s1, s0 = float(v[g == 1].std(ddof=1)), float(v[g == 0].std(ddof=1))
both = 2 * math.sqrt(s1 ** 2 / (g == 1).sum() + s0 ** 2 / (g == 0).sum())
fixed = 2 * math.sqrt(s1 ** 2 / (g == 1).sum())
print("=== 3 twice the standard error of the blood pressure difference, mm Hg")
print("counting the noise of both groups", round(both, 2), "| treating the control average as a fixed number", round(fixed, 2), "| the second as a share of the first, percent", round(100 * fixed / both))

# ------------------------------------------------------------------ 4 fitted rows always favour the story with an effect
print("=== 4 score on the rows the story was fitted to: with an effect minus without")
pa = float(y.mean())
print("current smoker | with", round(from_counts, 3), "| without", round(bernoulli_score(y, x, logit(pa), 0.0), 3), "| difference", round(from_counts - bernoulli_score(y, x, logit(pa), 0.0), 3))
s_all = math.sqrt(float(np.sum((v - v.mean()) ** 2) / len(v)))
with_e, without_e = normal_score(v, g, m0, m1 - m0, s_ml), normal_score(v, g, float(v.mean()), 0.0, s_all)
print("blood pressure | with", round(with_e, 3), "| without", round(without_e, 3), "| difference", round(with_e - without_e, 3))

# ------------------------------------------------------------------ 5 where an average and a spread are not enough
o = hd.load_training("oregon_health_insurance", "oregonhie_inperson_vars.csv")
s = o.loc[o.sample_resp_inp == 1, "tot_med_spend_other_inp"].dropna().to_numpy(dtype="float64")
mean, spread = float(s.mean()), float(s.std(ddof=1))
print("=== 5 Oregon out-of-pocket spending, all groups together, dollars a year")
print("rows", len(s), "| average", round(mean, 2), "| spread", round(spread, 2))
print("a normal curve with that average and spread puts this share below zero, percent", round(100 * norm.cdf(0, mean, spread), 1), "| share of people actually below zero, percent", round(100 * float((s < 0).mean()), 1),
      "| share actually at exactly zero, percent", round(100 * float((s == 0).mean()), 1))

"""Numbers behind two answers to the student (2026-11-19). Training copies only, through health_data.

Part 1. Who was actually rewarded in Illinois? Being eligible is not the same as earning a reward, so the share
        of each group that completed the rewarded steps is counted.
Part 2. Two ways of judging a per-person normal story for blood pressure (Illinois, systolic, one year later):
        (a) the likelihood score: the sum over people of log10 of the height of the curve at the observed value;
        (b) drawing a value for each person from the story and adding up the errors against the observed values.
        The values drawn in (b) are SIMULATED. They are random numbers from the fitted curve, not data, and they
        are not saved. The random source is seeded by a named purpose, so a rerun gives the same numbers.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import numpy as np
from scipy.stats import norm

import health_data as hd

LN10 = math.log(10)


def share(s) -> float:
    """Percent of yes in a column stored as 0 and 1 or as 0 and 100, over rows with a value. Pure."""
    v = s.dropna().astype("float64")
    return float(v.mean()) * (1.0 if v.max() > 1 else 100.0)


print("=== 1 Illinois: share of each group that completed a rewarded step (training copies)")
part = hd.load_training("illinois_wellness", "participation.csv")
for col in ("screening2016_c", "hra_c_yr1", "activity_f_c_yr1", "activity_s_c_yr1", "hra_c_yr2", "activity_f_c_yr2", "activity_s_c_yr2"):
    e, c = part.loc[part.treat == 1, col], part.loc[part.treat == 0, col]
    print("participation.csv |", col, "| eligible: rows with a value", int(e.notna().sum()), "of", len(e), "| percent yes", round(share(e), 1), "| control: rows with a value", int(c.notna().sum()), "of", len(c))
claims = hd.load_training("illinois_wellness", "claims.csv")
for col in ("completed_screening_nomiss_2016", "hra_c_yr1"):
    e, c = claims.loc[claims.treat == 1, col], claims.loc[claims.treat == 0, col]
    print("claims.csv |", col, "| eligible: rows with a value", int(e.notna().sum()), "| percent yes", round(share(e), 1), "| control: rows with a value", int(c.notna().sum()), "| percent yes", round(share(c), 1) if c.notna().any() else "no value")

print("=== 2 Illinois systolic blood pressure: two ways of judging a per-person normal story")
t = hd.load_training("illinois_wellness", "biometrics.csv")[["treat", "systolic_2017"]].dropna()
v, g = t.systolic_2017.to_numpy(dtype="float64"), t.treat.to_numpy(dtype="float64")
m0, m1 = float(v[g == 0].mean()), float(v[g == 1].mean())
centre = np.where(g == 1, m1, m0)
s_fit = math.sqrt(float(np.sum((v - centre) ** 2) / len(v)))
print("fitted story | control average", round(m0, 3), "| change for the eligible", round(m1 - m0, 3), "| spread", round(s_fit, 3), "| rows", len(v))


def likelihood_score(spread: float) -> float:
    return float(np.sum(norm.logpdf(v, loc=centre, scale=spread)) / LN10)


def sampled_error(spread: float, purpose: str) -> float:
    """Root of the average squared gap between SIMULATED draws from the story and the observed values."""
    drawn = hd.analysis_rng(purpose).normal(loc=centre, scale=spread)
    return float(np.sqrt(np.mean((drawn - v) ** 2)))


print("spread used in the story | likelihood score (a) | sampled error (b), first set of draws | second set of draws | what the theory gives for (b)")
for label, spread in (("the fitted spread", s_fit), ("half the fitted spread", s_fit / 2), ("a spread of almost zero", 0.01), ("twice the fitted spread", 2 * s_fit)):
    print(label, "|", round(spread, 3), "|", round(likelihood_score(spread), 1), "|", round(sampled_error(spread, f"sampled error demo 2026-11-19, {label}, set 1"), 2),
          "|", round(sampled_error(spread, f"sampled error demo 2026-11-19, {label}, set 2"), 2), "|", round(math.sqrt(s_fit ** 2 + spread ** 2), 2))
print("error of predicting each person's group average, with no drawing", round(float(np.sqrt(np.mean((centre - v) ** 2))), 3))

# The averages that minimise the summed squared error are the same as the ones that maximise the likelihood.
grid = np.linspace(m0 - 3, m0 + 3, 601)
best = grid[np.argmin([np.sum((v[g == 0] - x) ** 2) for x in grid])]
print("control average that minimises the squared error, searched on a grid of 0.01", round(float(best), 2), "| control average from the likelihood", round(m0, 2))

print("=== reading results off the story")
print("change in mm Hg: it is the fitted parameter itself", round(m1 - m0, 3))
for label, mean, grp in (("control", m0, 0), ("eligible", m1, 1)):
    model = 100 * (1 - norm.cdf(130, mean, s_fit))
    seen = 100 * float((v[g == grp] >= 130).mean())
    print(label, "| chance of systolic at or above 130 from the story, percent", round(model, 1), "| share observed, percent", round(seen, 1))

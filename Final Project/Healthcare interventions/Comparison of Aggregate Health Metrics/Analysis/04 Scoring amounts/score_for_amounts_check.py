"""Arithmetic checks behind the answer on modelling amounts (dollars, mm Hg). No data file is read.

Every number below comes from made-up round parameters chosen for illustration (a mean of 125, a spread of 17,
and so on). They are not data, not simulated data and not estimates of anything in the project.

Checks
    1. A score built from a density (the height of the curve at the observed value) changes when the unit changes.
    2. A score built from the probability of the recorded interval (value +/- half a recording step) does not.
       This is the form used in the student's week 3 notes, where a count k gets the area from k - 0.5 to k + 0.5.
    3. The difference in score between two stories for the same value is the same under both, in any unit.
    4. Turning an amount into yes or no hides part of a change: a shift of the whole curve moves the share
       above a cut-off by less than one might expect.
    5. With several outcomes, the chance that at least one shows a false alarm grows.
"""
from __future__ import annotations

import math

from scipy.stats import norm

MEAN_A, MEAN_B, SPREAD, VALUE, STEP = 120.0, 125.0, 15.0, 130.0, 1.0   # made-up: two stories, one recorded value, recording step of 1 mm Hg
UNIT = 10.0                                                            # 10 mm Hg = 1 cm Hg


def density_score(value: float, mean: float, spread: float) -> float:
    """log10 of the height of the normal curve at the value. Pure."""
    return math.log10(norm.pdf(value, loc=mean, scale=spread))


def interval_score(value: float, mean: float, spread: float, step: float) -> float:
    """log10 of the probability that a normal variable falls within half a recording step of the value. Pure."""
    p = norm.cdf(value + step / 2, loc=mean, scale=spread) - norm.cdf(value - step / 2, loc=mean, scale=spread)
    return math.log10(p)


print("=== 1 density score of one value, story A, in two units")
d_mm = density_score(VALUE, MEAN_A, SPREAD)
d_cm = density_score(VALUE / UNIT, MEAN_A / UNIT, SPREAD / UNIT)
print("mm Hg", round(d_mm, 6), "| cm Hg", round(d_cm, 6), "| difference", round(d_cm - d_mm, 6), "| log10 of the unit ratio", round(math.log10(UNIT), 6))

print("=== 2 interval score of the same value, story A, in two units")
i_mm = interval_score(VALUE, MEAN_A, SPREAD, STEP)
i_cm = interval_score(VALUE / UNIT, MEAN_A / UNIT, SPREAD / UNIT, STEP / UNIT)
print("mm Hg", round(i_mm, 6), "| cm Hg", round(i_cm, 6), "| difference", round(i_cm - i_mm, 9), "| probability", round(10 ** i_mm, 6))

print("=== 3 story B minus story A for the same value")
print("density score, mm Hg", round(density_score(VALUE, MEAN_B, SPREAD) - d_mm, 6),
      "| density score, cm Hg", round(density_score(VALUE / UNIT, MEAN_B / UNIT, SPREAD / UNIT) - d_cm, 6),
      "| interval score, mm Hg", round(interval_score(VALUE, MEAN_B, SPREAD, STEP) - i_mm, 6))

print("=== 4 share above a cut-off when the whole curve shifts")
mean, spread, cut = 125.0, 17.0, 140.0                                  # made-up
for shift in (0.0, -2.0, -5.0):
    share = 1 - norm.cdf(cut, loc=mean + shift, scale=spread)
    print("shift of the mean", shift, "| share above the cut-off, percent", round(100 * share, 2))

print("=== 5 chance of at least one false alarm among k independent outcomes, each with a 1 in 20 chance")
for k in (1, 4, 8, 12):
    print("outcomes", k, "| percent", round(100 * (1 - 0.95 ** k), 1))

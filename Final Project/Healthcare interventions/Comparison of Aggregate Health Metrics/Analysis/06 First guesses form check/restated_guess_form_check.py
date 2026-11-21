"""Arithmetic behind the AI's check of the form of the restated first guesses (2026-11-19).

No data file is read and no outcome is compared between study groups. Inputs: the student's numbers; the sizes of
the study groups in the training copies (design counts); the codebook's whole-sample average of the Oregon spending
column; and, where a spread is needed, made-up values that are named as such.
"""
from __future__ import annotations

import math

from scipy.stats import norm

GUESSES = {  # row -> (lower, same, higher), in percent, as typed by the student
    1: (70, 15, 5), 2: (50, 40, 10), 3: (80, 20, 0), 4: (50, 50, 0), 5: (50, 0, 50), 6: (9, 90, 1),
    7: (70, 15, 5), 8: (50, 40, 10), 9: (90, 9, 1), 10: (90, 9, 1), 11: (0, 50, 50), 12: (0, 50, 50),
}
OREGON_DRAWN, OREGON_NOT = 5049, 4683          # in-person responders, training copy
ILLINOIS_ELIGIBLE, ILLINOIS_CONTROL = 2638, 1229   # rows of the claims file, training copy (not all have a spending value)
CODEBOOK_AVERAGE_SPENDING = 613.2              # Oregon, dollars per year, whole sample


def scaled_to_100(chances: tuple[int, int, int]) -> tuple[float, float, float]:
    """The three chances multiplied by one factor so that they add to 100. Pure."""
    total = sum(chances)
    return tuple(round(100 * c / total, 1) for c in chances)


def chance_beyond_band(n1: int, n2: int, share: float, band_points: float) -> tuple[float, float]:
    """If the two groups truly do not differ, the chance that the observed difference of two shares still falls
    beyond the band on one given side, and on either side, in percent. Uses the normal curve. Pure."""
    se = 100 * math.sqrt(share * (1 - share) * (1 / n1 + 1 / n2))
    one_side = 100 * norm.cdf(-band_points / se)
    return round(one_side, 1), round(2 * one_side, 1)


print("=== A do the three chances add to 100")
for row, c in GUESSES.items():
    print("row", row, "| sum", sum(c), "| chances of exactly 0:", [name for name, v in zip(("lower", "same", "higher"), c) if v == 0] or "none",
          "" if sum(c) == 100 else f"| scaled to 100: {scaled_to_100(c)}")

print("=== B score of a guess when the thing it gave 0 percent happens")
print("log10 of 0 has no finite value: the score falls without limit as the chance goes to 0")
for q in (0.10, 0.01, 0.001):
    print("chance given", q, "| score", round(math.log10(q), 1))

print("=== C row 9, Oregon: a gap of 300 dollars a year between the averages")
w_not = OREGON_NOT / (OREGON_DRAWN + OREGON_NOT)
drawn = CODEBOOK_AVERAGE_SPENDING - w_not * 300
print("implied average, drawn", round(drawn), "| not drawn", round(drawn + 300), "| largest gap the overall average allows", round(CODEBOOK_AVERAGE_SPENDING / w_not))

print("=== D row 3, Illinois: a gap of 300 dollars a month between the averages (the overall average is not known to the AI)")
w_control = ILLINOIS_CONTROL / (ILLINOIS_ELIGIBLE + ILLINOIS_CONTROL)
print("share of rows in the control group, percent", round(100 * w_control, 1))
print("the eligible group's average would be the overall average minus", round(w_control * 300, 1), "| the control group's would be the overall average plus", round((1 - w_control) * 300, 1))
print("the guess is possible only if the overall average is at least", round(w_control * 300, 1), "dollars a month")

print("=== E if two groups truly do not differ: chance that the observed difference of a yes-or-no outcome still falls beyond a band")
for label, n1, n2 in (("Oregon in-person responders", OREGON_DRAWN, OREGON_NOT), ("Illinois claims file, if every row had a value", ILLINOIS_ELIGIBLE, ILLINOIS_CONTROL)):
    for share in (0.5, 0.85):
        for band in (2.0, 3.0):
            one, both = chance_beyond_band(n1, n2, share, band)
            print(label, "| share", share, "| band, points", band, "| beyond the band on one given side, percent", one, "| on either side, percent", both)

print("=== F the same for blood pressure with a band of 2 mm Hg, using a made-up spread of 18 mm Hg")
for label, n1, n2 in (("Oregon in-person responders", OREGON_DRAWN, OREGON_NOT), ("Illinois, 1,608 measured rows split like the two groups", 1100, 508)):
    se = 18 * math.sqrt(1 / n1 + 1 / n2)
    print(label, "| chance on either side, percent", round(200 * norm.cdf(-2 / se), 1))

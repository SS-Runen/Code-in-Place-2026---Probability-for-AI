"""Arithmetic behind the AI's review of the form of the student's first guesses (2026-11-19).

No data file is read and no outcome is compared between study groups. Inputs are the student's own numbers
and five figures that were already known:
    - group sizes of the Oregon in-person responders in the training copy (a design count, record entry 42);
    - the share of those responders with exactly $0 of out-of-pocket spending, all groups together
      (shown to the student at their request, record entry 61);
    - the whole-sample average of that spending column printed in the data provider's codebook
      (documentation; it covers training and test rows together, and is unweighted);
    - the share of responders who said they had a high blood pressure diagnosis before the lottery
      (a starting characteristic, record entry 42);
    - the average effect of blood pressure medicines from Law et al. (2003), BMJ 326:1427, PMID 12829555.
Blood pressure curves use made-up means and spreads, chosen only to show how two kinds of guess relate.
"""
from __future__ import annotations

import math

from scipy.stats import norm

DRAWN, NOT_DRAWN = 5049, 4683          # Oregon in-person responders in the training copy
SHARE_ZERO_SPENDING = 0.428            # all groups together
CODEBOOK_AVERAGE_SPENDING = 613.2      # dollars per year, whole sample, from the codebook
DIAGNOSED_BEFORE = 0.18                # share with a high blood pressure diagnosis before the lottery
ONE_DRUG, THREE_DRUGS = 9.1, 20.0      # mm Hg systolic, Law et al. (2003)
CUT = 130.0                            # the systolic part of the 130/80 threshold

w_drawn = DRAWN / (DRAWN + NOT_DRAWN)
w_not = 1 - w_drawn


def relative_to_points(base_share: float, relative_change: float) -> float:
    """Percentage points that a relative change means at a given starting share. Pure."""
    return 100 * base_share * relative_change


print("=== A percent against percentage points: the same relative change at different starting shares")
for base in (0.10, 0.40, 0.80):
    print("starting share, percent", round(100 * base), "| 50 percent lower is", round(relative_to_points(base, -0.5), 1), "points | 20 percent higher is", round(relative_to_points(base, 0.2), 1), "points")

print("=== B highest starting share at which a relative increase is still possible (the result cannot pass 100 percent)")
for guess, rel in (("guess 5, 30 percent more", 0.30), ("guess 11, 20 percent more", 0.20), ("guess 12, 50 percent more", 0.50)):
    print(guess, "| starting share must be at most, percent", round(100 / (1 + rel), 1))

print("=== C guess 10 turned into shares: drawn group half as likely as the not-drawn group to have any spending")
pooled_any = 1 - SHARE_ZERO_SPENDING
p_not = pooled_any / (w_not + 0.5 * w_drawn)
p_drawn = 0.5 * p_not
print("share of responders drawn, percent", round(100 * w_drawn, 1), "| any spending, all together, percent", round(100 * pooled_any, 1))
print("implied share not drawn, percent", round(100 * p_not, 1), "| implied share drawn, percent", round(100 * p_drawn, 1), "| difference, points", round(100 * (p_drawn - p_not), 1))

print("=== D guess 9: a gap of 1200 dollars a year between group averages")
gap = 1200.0
m_drawn = CODEBOOK_AVERAGE_SPENDING - w_not * gap
print("largest gap the overall average allows (drawn group spends nothing), dollars", round(CODEBOOK_AVERAGE_SPENDING / w_not))
print("implied average of the drawn group, dollars", round(m_drawn), "| implied average of the not-drawn group, dollars", round(m_drawn + gap),
      "| guessed gap as percent of the largest possible", round(100 * gap / (CODEBOOK_AVERAGE_SPENDING / w_not)))

print("=== E guesses 1 and 7: an average fall of 20 mm Hg, if only part of the group changes")
for label, share in (("everyone", 1.0), ("half", 0.5), ("three in ten", 0.3), ("those diagnosed before the lottery, Oregon", DIAGNOSED_BEFORE)):
    print(label, "| share", share, "| fall needed in each of them, mm Hg", round(20 / share, 1), "| in units of one drug at standard dose", round(20 / share / ONE_DRUG, 1))
print("three drugs at half dose, estimated fall, mm Hg", THREE_DRUGS)

print("=== F how a fall of the average relates to the share above 130 (made-up bell curves)")
for mean in (120.0, 125.0, 130.0):
    for spread in (15.0, 20.0):
        before = 1 - norm.cdf(CUT, mean, spread)
        after20 = 1 - norm.cdf(CUT, mean - 20, spread)
        shift_for_half = mean - (CUT - spread * norm.ppf(1 - before / 2))
        shift_for_70 = mean - (CUT - spread * norm.ppf(1 - 0.3 * before))
        print("mean", mean, "spread", spread, "| share above 130, percent", round(100 * before, 1), "| relative fall after 20 mm Hg, percent", round(100 * (1 - after20 / before)),
              "| fall of the mean that halves the share, mm Hg", round(shift_for_half, 1), "| fall that cuts it by 70 percent, mm Hg", round(shift_for_70, 1))

print("=== G score of a direction guess (log10 of the chance given to what happened)")
for q in (0.30, 0.50, 0.75, 0.80, 0.90):
    print("stated chance", q, "| if right", round(math.log10(q), 3), "| if wrong", round(math.log10(1 - q), 3))

print("=== H three directions (lower, about the same, higher) must add up to 100 percent")
print("if one direction has 30 percent, the other two share", 70, "percent, so at least one of them has at least", 35, "percent")

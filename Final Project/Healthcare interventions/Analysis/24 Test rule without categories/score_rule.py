"""The rule for scoring a story or a guess on a locked test set by the test difference itself (2026-11-20).

Written by the AI as a draft after the student's decision of entry 126 of the decision record (no categories). The
student accepted the rule on 2026-11-20 (entry 130), in the state after their decisions of entry 128: the gaps of
the twelve outcomes are not combined, and no line for a clear result was set at that time. The student set lines at
5 percent in entry 134; their formulas are in "27 Lines at 5 percent/threshold_rule.py". This file is a module with the
formulas only. It reads no data, and running it prints nothing. test_score_rule.py in this folder tests every
function.

joint_gap is not used by the rule; it stays here, with its tests, as the record of the AI's offer of entry 127.

Notation for one outcome: d = the difference found on the training copy, s = its standard error, D = the
difference found later on the test copy by the same calculation.
    story "no effect":  D follows a normal curve around 0 with spread TEST_FACTOR x s
    story "effect":     D follows a normal curve around d with spread EFFECT_FACTOR x s
TEST_FACTOR is 2 because the test copy holds a quarter as many units as the training copy. EFFECT_FACTOR is the
square root of 1 + 4: the training difference's own uncertainty (1, in squared standard errors) plus the test
copy's (4).
    score of a curve = log10 of the height of the curve at D                        (higher is better)
    gap              = score of "effect" minus score of "no effect"
The height of a curve depends on the unit of the outcome, so a score alone says nothing. A gap between two curves
for the same outcome is free of the unit. A gap of +1 says that the test difference is 10 times as likely under
"effect" as under "no effect"; a gap of -1 says the reverse.
"""
from __future__ import annotations

import math

import numpy as np

TEST_FACTOR = 2.0
EFFECT_FACTOR = math.sqrt(5.0)
LN10 = math.log(10.0)
STORIES = ("no effect", "effect")


def log10_height(x: float, centre: float, spread: float) -> float:
    """log10 of the height at x of the normal curve with the given centre and spread. Pure."""
    if not spread > 0:
        raise ValueError("the spread must be above zero")
    z = (x - centre) / spread
    return -math.log10(spread * math.sqrt(2.0 * math.pi)) - z * z / (2.0 * LN10)


def stories(d: float, s: float) -> dict[str, tuple[float, float]]:
    """(centre, spread) of each story's curve for the test difference. Pure."""
    if not s > 0:
        raise ValueError("the standard error must be above zero")
    return {"no effect": (0.0, TEST_FACTOR * s), "effect": (d, EFFECT_FACTOR * s)}


def gap(test_difference: float, d: float, s: float) -> float:
    """Score of "effect" minus score of "no effect" for one outcome. Pure."""
    st = stories(d, s)
    return log10_height(test_difference, *st["effect"]) - log10_height(test_difference, *st["no effect"])


def guess_score_gap(test_difference: float, centre: float, spread: float, d: float, s: float, against: str) -> float:
    """Score of a guess (a normal curve with the guesser's centre and spread) minus the score of the named story. Pure."""
    return log10_height(test_difference, centre, spread) - log10_height(test_difference, *stories(d, s)[against])


def joint_gap(test_differences, d, s, corr) -> float:
    """The gap for several outcomes that are measured on the same people, taken together. Pure.

    corr says how the outcomes' differences move together (1 on the diagonal, correlations beside it). With no
    correlation the result equals the sum of the single gaps. With x = test differences / s, delta = d / s,
    k outcomes and Q(v) = v' corr^-1 v:
        gap = (k / 2) log10(TEST_FACTOR^2 / EFFECT_FACTOR^2) + [Q(x) / TEST_FACTOR^2 - Q(x - delta) / EFFECT_FACTOR^2] / (2 ln 10)
    """
    se = np.asarray(s, dtype="float64")
    x = np.asarray(test_differences, dtype="float64") / se
    delta = np.asarray(d, dtype="float64") / se
    r = np.asarray(corr, dtype="float64")
    k = len(x)
    if r.shape != (k, k) or len(delta) != k:
        raise ValueError("one standard error, one training difference and one row and column of corr per outcome")
    if not (se > 0).all():
        raise ValueError("every standard error must be above zero")

    def q(v: np.ndarray) -> float:
        return float(v @ np.linalg.solve(r, v))

    return (k / 2.0) * math.log10(TEST_FACTOR ** 2 / EFFECT_FACTOR ** 2) + (q(x) / TEST_FACTOR ** 2 - q(x - delta) / EFFECT_FACTOR ** 2) / (2.0 * LN10)


def expected_gap(d: float, s: float, truth: str) -> float:
    """The average of the gap for one outcome if the named story is true. Pure.

    With delta = d / s, T = TEST_FACTOR and E = EFFECT_FACTOR:
        "no effect" true:  log10(T / E) + [1/2 - (T^2 + delta^2) / (2 E^2)] / ln 10
        "effect" true:     log10(T / E) + [(E^2 + delta^2) / (2 T^2) - 1/2] / ln 10
    """
    delta, t2, e2 = d / s, TEST_FACTOR ** 2, EFFECT_FACTOR ** 2
    base = math.log10(TEST_FACTOR / EFFECT_FACTOR)
    if truth == "no effect":
        return base + (0.5 - (t2 + delta * delta) / (2.0 * e2)) / LN10
    if truth == "effect":
        return base + ((e2 + delta * delta) / (2.0 * t2) - 0.5) / LN10
    raise ValueError("truth is 'no effect' or 'effect'")


def chance_gap_above_zero(d: float, s: float, truth: str) -> float:
    """The chance that the gap for one outcome is above zero if the named story is true. Pure.

    In x = D / s the gap times ln 10 is a x^2 + b x + c with a = 1/(2 T^2) - 1/(2 E^2) > 0, b = delta / E^2 and
    c = ln(T / E) - delta^2 / (2 E^2). It is above zero outside the two roots. x follows a normal curve around 0
    with spread T if "no effect" is true, and around delta with spread E if "effect" is true.
    """
    delta, t2, e2 = d / s, TEST_FACTOR ** 2, EFFECT_FACTOR ** 2
    a, b, c = 1.0 / (2.0 * t2) - 1.0 / (2.0 * e2), delta / e2, math.log(TEST_FACTOR / EFFECT_FACTOR) - delta * delta / (2.0 * e2)
    root = math.sqrt(b * b - 4.0 * a * c)
    low, high = (-b - root) / (2.0 * a), (-b + root) / (2.0 * a)
    if truth == "no effect":
        centre, spread = 0.0, TEST_FACTOR
    elif truth == "effect":
        centre, spread = delta, EFFECT_FACTOR
    else:
        raise ValueError("truth is 'no effect' or 'effect'")

    def below(v: float) -> float:
        return 0.5 * (1.0 + math.erf((v - centre) / (spread * math.sqrt(2.0))))

    return below(low) + 1.0 - below(high)

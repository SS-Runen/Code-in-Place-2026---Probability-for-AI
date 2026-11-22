"""Formulas for baselines and guesses of the second round (2026-11-21). A module: it reads no data and prints nothing.

Written by the AI at the student's order (decision record, entry 152). The weighted guess was offered by the AI in
entry 151; the student has not adopted it. Every function is pure.

Notation for one outcome: d = the difference found on the training copy, s = its standard error, D = the difference
that the same calculation will find on the test copy. A guess, a baseline or a story is a normal curve for D: a
centre and a spread. Its score is log10 of the height of the curve at D (score_rule.log10_height of the pipeline).

The two stories of the accepted rule, which are also the baselines 1 and 2 (score_rule.stories):
    "no effect"   centre 0, spread 2 s
    "effect"      centre d, spread sqrt(5) s

The weighted guess. Before the training data are seen, the true difference is believed to lie around a start value m,
with spread tau (how unsure the start value is). The training difference d is the data; its chance error has spread s.
By Bayes' theorem with normal curves, the belief afterwards is a normal curve with
    centre m + w (d - m)   and squared spread w s^2,      where w = tau^2 / (tau^2 + s^2).
The test difference adds its own chance error, with squared spread (2 s)^2, so the guess for D is
    centre = m + w (d - m),      spread = s sqrt(4 + w).
With m = 0: w = 0 gives the story "no effect" and w = 1 gives the story "effect".

Baseline 3, a start value used alone (the training difference is not used): centre m, spread sqrt(tau^2 + (2 s)^2).

Average score. If D follows a normal curve (centre mu, spread sigma), the average score of a curve (centre c, spread g) is
    -log10(g sqrt(2 pi)) - (sigma^2 + (mu - c)^2) / (2 g^2 ln 10).
"""
from __future__ import annotations

import math

import pipeline_access  # noqa: F401  (puts the pipeline's folders on the import path)
import score_rule as sr

Z95 = 1.959963984540054   # the point of the standard normal curve with 2.5 percent above it


def weighted_guess(m: float, w: float, d: float, s: float) -> tuple[float, float]:
    """(centre, spread) of the weighted guess for the test difference. Pure."""
    if not 0.0 <= w <= 1.0:
        raise ValueError("the weight lies between 0 and 1")
    if not s > 0:
        raise ValueError("the standard error must be above zero")
    return m + w * (d - m), s * math.sqrt(sr.TEST_FACTOR ** 2 + w)


def weight_from_tau(tau: float, s: float) -> float:
    """The weight of the training difference when the start value is unsure by tau: tau^2 / (tau^2 + s^2). Pure."""
    if tau < 0 or not s > 0:
        raise ValueError("tau must not be below zero and the standard error must be above zero")
    return tau * tau / (tau * tau + s * s)


def tau_in_standard_errors(w: float) -> float:
    """How unsure the start value is, in training standard errors, for a given weight: sqrt(w / (1 - w)); infinite for w = 1. Pure."""
    if not 0.0 <= w <= 1.0:
        raise ValueError("the weight lies between 0 and 1")
    return math.inf if w == 1.0 else math.sqrt(w / (1.0 - w))


def start_value_alone(m: float, tau: float, s: float) -> tuple[float, float]:
    """(centre, spread) of a curve for the test difference that uses the start value only: m, sqrt(tau^2 + (2 s)^2). Pure."""
    if tau < 0 or not s > 0:
        raise ValueError("tau must not be below zero and the standard error must be above zero")
    return m, math.sqrt(tau * tau + (sr.TEST_FACTOR * s) ** 2)


def expected_score(curve: tuple[float, float], truth: tuple[float, float]) -> float:
    """The average of log10 of the height of `curve` at D, when D follows the normal curve `truth`. Both are (centre, spread). Pure."""
    (c, g), (mu, sigma) = curve, truth
    if not g > 0 or not sigma > 0:
        raise ValueError("every spread must be above zero")
    return -math.log10(g * math.sqrt(2.0 * math.pi)) - (sigma * sigma + (mu - c) ** 2) / (2.0 * g * g * sr.LN10)


def expected_gap(curve: tuple[float, float], other: tuple[float, float], truth: tuple[float, float]) -> float:
    """The average of (score of `curve` minus score of `other`) when D follows `truth`. Pure."""
    return expected_score(curve, truth) - expected_score(other, truth)


def rule_weight_one_outcome(d: float, s: float) -> float:
    """A rule of thumb, not a derived optimum: w = 1 - (s / d)^2, not below 0 (tau^2 estimated by d^2 - s^2 from one outcome). Pure."""
    if not s > 0:
        raise ValueError("the standard error must be above zero")
    return 0.0 if d == 0 else max(0.0, 1.0 - (s / d) ** 2)


def rule_weight_study(z: list[float]) -> float:
    """A rule of thumb, not a derived optimum: w = 1 - 1 / (mean of z^2), not below 0, for the differences in standard errors z of one study. Pure.

    It assumes one tau, counted in standard errors, for all outcomes of the study (then the mean of z^2 estimates
    tau^2 + 1), and it treats the outcomes as separate pieces of evidence although they are measured on the same people.
    """
    if not z:
        raise ValueError("at least one outcome")
    mean_square = sum(v * v for v in z) / len(z)
    return 0.0 if mean_square <= 1.0 else 1.0 - 1.0 / mean_square


def se_from_interval(low: float, high: float) -> float:
    """The standard error behind a published 95 percent range, if the range is estimate +/- 1.96 standard errors: (high - low) / (2 x 1.96). Pure."""
    if not high > low:
        raise ValueError("the upper end must lie above the lower end")
    return (high - low) / (2.0 * Z95)

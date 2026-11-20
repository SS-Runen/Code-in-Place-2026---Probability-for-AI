"""Lines at 5 percent for the accepted test rule: the formulas (2026-11-20).

Ordered by the student (decision record, entry 134): thresholds at which the difference found between the two study
groups, and the difference between the two stories' scores (the gap), would occur by chance in fewer than 5 percent
of cases. "By chance" is read as: if the story "no effect" of the accepted rule is true. This file is a module with
the formulas only. It reads no data, and running it prints nothing. test_threshold_rule.py in this folder tests
every function.

Notation for one outcome, as in "24 Test rule without categories/score_rule.py": d = the difference found on the
training copy, s = its standard error, D = the difference found later on the test copy by the same calculation.
    story "no effect":  D follows a normal curve around 0 with spread T x s      (T = score_rule.TEST_FACTOR = 2)
    story "effect":     D follows a normal curve around d with spread E x s      (E = score_rule.EFFECT_FACTOR = root 5)
    gap(D) = log10 of the height of the curve of "effect" at D  -  log10 of the height of the curve of "no effect" at D

The line for a difference. If "no effect" is true, D lies further from zero than
    difference line = z x T x s          (z = 1.959964 for 5 percent, both sides together)
in LEVEL of cases. For the training copy's own difference the same line is z x s.

The line for the gap. The gap is a parabola in D that opens upward:
    gap(D) = lowest + a x (D - vertex)^2 / ln 10      with a = [1/T^2 - 1/E^2] / (2 s^2) and vertex = - d T^2 / (E^2 - T^2) = -4 d
so "the gap is at least g" means "D is at or below low, or at or above high", with low and high at equal distance
from the vertex. The gap line is the g for which that happens in LEVEL of cases if "no effect" is true. It is found
by halving the distance until the chance equals LEVEL (no closed formula exists unless d = 0).
A gap line is therefore also a pair of lines for the difference itself, but not the pair of the difference line: it
leans toward the side of the training difference. With d = 0 the two pairs are equal.

The two lines together (decided by the student in entry 136): a result counts as clear only when both lines are
crossed. clear_region gives the test differences for which that is so.

Not on the course's list of taught tools: a test against a line at 5 percent. The normal curve is.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from statistics import NormalDist

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "24 Test rule without categories"))
import score_rule as sr

LEVEL = 0.05
TRUTHS = ("no effect", "effect", "true difference equals the training difference")
HALVINGS = 200   # halving steps when a line is searched; each step halves the remaining error


def z_two_sided(level: float = LEVEL) -> float:
    """The number of spreads from its centre beyond which a normal curve holds the share level, both sides together. Pure."""
    if not 0.0 < level < 1.0:
        raise ValueError("the level must lie between 0 and 1")
    return NormalDist().inv_cdf(1.0 - level / 2.0)


def below(v: float, centre: float, spread: float) -> float:
    """Share of the normal curve with this centre and spread that lies at or below v. Pure."""
    return 0.5 * math.erfc(-(v - centre) / (spread * math.sqrt(2.0)))


def above(v: float, centre: float, spread: float) -> float:
    """Share of the normal curve with this centre and spread that lies at or above v. Pure."""
    return 0.5 * math.erfc((v - centre) / (spread * math.sqrt(2.0)))


def curve(truth: str, d: float, s: float) -> tuple[float, float]:
    """(centre, spread) of the curve the test difference follows if the named thing is true. Pure.

    "no effect" and "effect" are the two stories of the accepted rule. "true difference equals the training
    difference" is a third case for comparison: the centre of "effect" with the spread of the test copy alone.
    """
    if not s > 0:
        raise ValueError("the standard error must be above zero")
    if truth == "no effect":
        return 0.0, sr.TEST_FACTOR * s
    if truth == "effect":
        return d, sr.EFFECT_FACTOR * s
    if truth == "true difference equals the training difference":
        return d, sr.TEST_FACTOR * s
    raise ValueError("truth is one of: " + "; ".join(TRUTHS))


def difference_line(s: float, level: float = LEVEL, factor: float = sr.TEST_FACTOR) -> float:
    """The distance from zero that a difference passes in the share level of cases if "no effect" is true. Pure.

    factor is the spread of the difference in training standard errors: TEST_FACTOR for a test copy, 1 for the
    training copy's own difference.
    """
    if not s > 0 or not factor > 0:
        raise ValueError("the standard error and the factor must be above zero")
    return z_two_sided(level) * factor * s


def chance_difference(difference: float, s: float, factor: float = sr.TEST_FACTOR) -> float:
    """The chance, if "no effect" is true, of a difference at least as far from zero as the given one, on either side. Pure."""
    if not s > 0 or not factor > 0:
        raise ValueError("the standard error and the factor must be above zero")
    return math.erfc(abs(difference) / (factor * s) / math.sqrt(2.0))


def gap_parabola(d: float, s: float) -> tuple[float, float, float]:
    """(a, vertex, lowest): gap(D) = lowest + a x (D - vertex)^2 / ln 10. lowest is the smallest gap any D can give. Pure."""
    if not s > 0:
        raise ValueError("the standard error must be above zero")
    t2, e2 = (sr.TEST_FACTOR * s) ** 2, (sr.EFFECT_FACTOR * s) ** 2
    a = 0.5 / t2 - 0.5 / e2
    vertex = -d * t2 / (e2 - t2)
    return a, vertex, sr.gap(vertex, d, s)


def gap_region(g: float, d: float, s: float) -> tuple[float, float] | None:
    """(low, high): the gap is at least g exactly where D <= low or D >= high. None if every D gives a gap of at least g. Pure."""
    a, vertex, lowest = gap_parabola(d, s)
    if g <= lowest:
        return None
    half = math.sqrt((g - lowest) * sr.LN10 / a)
    return vertex - half, vertex + half


def chance_gap_at_least(g: float, d: float, s: float, truth: str = "no effect") -> float:
    """The chance that the gap is at least g if the named thing is true. Pure."""
    centre, spread = curve(truth, d, s)
    region = gap_region(g, d, s)
    if region is None:
        return 1.0
    return below(region[0], centre, spread) + above(region[1], centre, spread)


def _half_width(chance_outside, level: float, start: float) -> float:
    """The distance h from the vertex at which chance_outside(h) equals level; chance_outside falls from 1 to 0 as h grows. Pure."""
    low, high = 0.0, start
    while chance_outside(high) > level:
        high *= 2.0
    for _ in range(HALVINGS):
        mid = 0.5 * (low + high)
        if chance_outside(mid) > level:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def gap_line(d: float, s: float, level: float = LEVEL) -> float:
    """The gap that is reached or passed in the share level of cases if "no effect" is true. Pure."""
    if not 0.0 < level < 1.0:
        raise ValueError("the level must lie between 0 and 1")
    a, vertex, lowest = gap_parabola(d, s)
    centre, spread = curve("no effect", d, s)
    half = _half_width(lambda h: below(vertex - h, centre, spread) + above(vertex + h, centre, spread), level, spread)
    return lowest + a * half * half / sr.LN10


def gap_line_against_effect(d: float, s: float, level: float = LEVEL) -> float:
    """The gap that is reached or undercut in the share level of cases if "effect" is true. Pure.

    Not one of the lines the student ordered; calculated for comparison. It cannot lie below the lowest possible gap.
    """
    if not 0.0 < level < 1.0:
        raise ValueError("the level must lie between 0 and 1")
    a, vertex, lowest = gap_parabola(d, s)
    centre, spread = curve("effect", d, s)
    # the chance of a gap above g is the chance of D outside (vertex - h, vertex + h); it must equal 1 - level
    half = _half_width(lambda h: below(vertex - h, centre, spread) + above(vertex + h, centre, spread), 1.0 - level, spread)
    return lowest + a * half * half / sr.LN10


def clear_region(d: float, s: float, level: float = LEVEL) -> tuple[float, float]:
    """(low, high): both lines are crossed where the test difference is at or below low, or at or above high. Pure.

    The student's rule of entry 136 of the decision record: a result counts as clear only when both lines are
    crossed. The difference line is crossed beyond -line and +line, the gap line at or beyond the two edges of
    gap_region; both together leave the outer one of the two on each side. (An edge of the gap line can never lie
    beyond the difference line's edge of the other side, because each line is crossed in the share level of cases.)
    """
    line = difference_line(s, level)
    low, high = gap_region(gap_line(d, s, level), d, s)
    return min(-line, low), max(line, high)


def chances_of_crossing(d: float, s: float, truth: str, level: float = LEVEL) -> dict[str, float]:
    """How often the two lines for the test copy are crossed if the named thing is true. Pure.

    "difference": D lies further from zero than the difference line. "gap": the gap is at least the gap line.
    "at least one" and "both" follow from the two regions of D. The difference is not crossed between -line and
    +line; the gap is not crossed between low and high.
    """
    centre, spread = curve(truth, d, s)
    line = difference_line(s, level)
    low, high = gap_region(gap_line(d, s, level), d, s)
    inside = lambda lo, hi: max(0.0, below(hi, centre, spread) - below(lo, centre, spread)) if hi > lo else 0.0
    not_difference, not_gap, neither = inside(-line, line), inside(low, high), inside(max(-line, low), min(line, high))
    return {"difference": 1.0 - not_difference, "gap": 1.0 - not_gap, "at least one": 1.0 - neither, "both": 1.0 - (not_difference + not_gap - neither)}

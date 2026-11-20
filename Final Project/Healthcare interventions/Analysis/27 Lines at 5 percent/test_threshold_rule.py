"""Tests of threshold_rule.py: every formula on made-up numbers, each against a second way of calculating (2026-11-20).

No data file is read. Tests T5, T6, T7 and T10 use simulated values (seeded, labelled as simulated, not saved):
they are random numbers, not measurements. The numbers in the other tests are made up for the tests.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "Data pipeline"))
import numpy as np
import threshold_rule as th   # also puts the folder of score_rule.py on the import path
from scipy.stats import norm

import health_data as hd
import score_rule as sr

SIMULATED, SIM_BATCH = 2_000_000, 500_000
# made-up pairs (training difference, standard error): zero, small, near the line, far, negative, other units
CASES = ((0.0, 1.0), (0.3, 1.0), (-1.9, 1.0), (3.8, 1.0), (-68.4, 43.7), (21.2, 47.6), (4.03, 1.05), (-0.95, 0.535))
RESULTS = []


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}")


def refuses(call) -> bool:
    """True if the call raises ValueError."""
    try:
        call()
    except ValueError:
        return True
    return False


def simulated_differences(purpose: str, centre: float, spread: float):
    """Batches of simulated test differences from a normal curve. Seeded by the purpose text. Random numbers, not data."""
    rng = hd.analysis_rng(purpose)
    for _ in range(SIMULATED // SIM_BATCH):
        yield rng.normal(centre, spread, SIM_BATCH)


def gaps(D: np.ndarray, d: float, s: float) -> np.ndarray:
    """The gap for many test differences at once, written out from the two curves' heights (a second way beside score_rule.gap). Pure."""
    return (norm.logpdf(D, d, sr.EFFECT_FACTOR * s) - norm.logpdf(D, 0.0, sr.TEST_FACTOR * s)) / math.log(10.0)


# T1
z = th.z_two_sided(0.05)
worst = max(abs(th.z_two_sided(level) - float(norm.ppf(1 - level / 2))) for level in (0.5, 0.1, 0.05, 0.01, 0.001))
report(worst < 1e-9 and abs(z - 1.959964) < 5e-7 and refuses(lambda: th.z_two_sided(0.0)) and refuses(lambda: th.z_two_sided(1.0)), "T1",
       "the number of spreads for a level equals the library's normal curve at 5 levels, is 1.959964 for 5 percent, and levels 0 and 1 are refused", f"largest difference={worst:.2e} z={z:.6f}")

# T2
worst = 0.0
for d, s in CASES:
    line = th.difference_line(s)
    worst = max(worst, abs(th.chance_difference(line, s) - 0.05), abs(th.chance_difference(-line, s) - 0.05), abs(line - float(norm.ppf(0.975)) * 2.0 * s) / s)
    for D in (-3.0 * s, 0.4 * s, 5.1 * s):
        worst = max(worst, abs(th.chance_difference(D, s) - 2.0 * float(norm.sf(abs(D), 0.0, 2.0 * s))))
own = th.difference_line(1.3, factor=1.0)
report(worst < 1e-9 and abs(th.chance_difference(own, 1.3, factor=1.0) - 0.05) < 1e-12, "T2",
       "difference line: the chance at the line is 5 percent, on both sides and for the training copy's own difference; the chance equals the library's normal curve at 24 made-up points", f"largest difference={worst:.2e}")

# T3
worst_at, worst_min, ok_sides = 0.0, 0.0, True
for d, s in CASES:
    a, vertex, lowest = th.gap_parabola(d, s)
    grid = np.linspace(vertex - 60 * s, vertex + 60 * s, 240_001)
    worst_min = max(worst_min, abs(float(gaps(grid, d, s).min()) - lowest), abs(vertex + 4.0 * d) / s)
    for g in (lowest + 0.01, lowest + 0.3, lowest + 2.0):
        low, high = th.gap_region(g, d, s)
        worst_at = max(worst_at, abs(sr.gap(low, d, s) - g), abs(sr.gap(high, d, s) - g))
        ok_sides = ok_sides and sr.gap(0.5 * (low + high), d, s) < g and sr.gap(low - s, d, s) > g and sr.gap(high + s, d, s) > g
    ok_sides = ok_sides and th.gap_region(lowest, d, s) is None and th.gap_region(lowest - 1.0, d, s) is None
report(worst_at < 1e-9 and worst_min < 1e-6 and ok_sides, "T3",
       "gap region: at low and high the gap equals g, between them it is smaller and beyond them larger; the lowest gap equals a search on a grid and lies at -4 d; no region at or below the lowest gap",
       f"largest difference at the edges={worst_at:.2e} lowest gap against the grid={worst_min:.2e}")

# T4
worst, lines = 0.0, []
for d, s in CASES:
    g = th.gap_line(d, s)
    low, high = th.gap_region(g, d, s)
    second = float(norm.cdf(low, 0.0, 2.0 * s)) + float(norm.sf(high, 0.0, 2.0 * s))
    worst = max(worst, abs(th.chance_gap_at_least(g, d, s) - 0.05), abs(second - 0.05))
    lines.append(f"{g:.4f}")
report(worst < 1e-10, "T4", "gap line: the chance of a gap at least that large is 5 percent if no effect is true, by the module's formula and by the library's normal curve, 8 made-up cases",
       f"largest difference from 0.05={worst:.2e} lines=" + " ".join(lines))

# T5  (simulated values)
worst, shown = 0.0, []
for d, s in ((0.3, 1.0), (3.8, 1.0), (-68.4, 43.7)):
    g, hits = th.gap_line(d, s), 0
    for D in simulated_differences(f"test of the threshold rule 2026-11-20, T5, no effect, d {d}, s {s}", 0.0, 2.0 * s):
        hits += int((gaps(D, d, s) >= g).sum())
    worst = max(worst, abs(hits / SIMULATED - 0.05))
    shown.append(f"{100 * hits / SIMULATED:.3f}")
report(worst < 0.0007, "T5", f"gap line: among {SIMULATED:,} simulated test differences under no effect, the share with a gap at least as large as the line is 5 percent, 3 made-up cases",
       "percent=" + " ".join(shown))

# T6  (simulated values)
worst, shown = 0.0, []
for d, s in ((0.3, 1.0), (3.8, 1.0), (-68.4, 43.7)):
    g, hits = th.gap_line_against_effect(d, s), 0
    for D in simulated_differences(f"test of the threshold rule 2026-11-20, T6, effect, d {d}, s {s}", d, sr.EFFECT_FACTOR * s):
        hits += int((gaps(D, d, s) <= g).sum())
    worst = max(worst, abs(hits / SIMULATED - 0.05))
    shown.append(f"{100 * hits / SIMULATED:.3f}")
    assert g >= th.gap_parabola(d, s)[2]
report(worst < 0.0007, "T6", f"the line against effect: among {SIMULATED:,} simulated test differences under effect, the share with a gap at or below the line is 5 percent, 3 made-up cases",
       "percent=" + " ".join(shown))

# T7  (simulated values)
worst, shown = 0.0, []
d, s = 3.8, 1.0
for truth in th.TRUTHS:
    centre, spread = th.curve(truth, d, s)
    want = th.chances_of_crossing(d, s, truth)
    line, g = th.difference_line(s), th.gap_line(d, s)
    count = {"difference": 0, "gap": 0, "at least one": 0, "both": 0}
    for D in simulated_differences(f"test of the threshold rule 2026-11-20, T7, {truth}", centre, spread):
        a, b = np.abs(D) > line, gaps(D, d, s) >= g
        count["difference"] += int(a.sum()); count["gap"] += int(b.sum()); count["at least one"] += int((a | b).sum()); count["both"] += int((a & b).sum())
    worst = max(worst, max(abs(count[k] / SIMULATED - want[k]) for k in want))
    shown.append(truth + ": " + " ".join(f"{100 * count[k] / SIMULATED:.2f}/{100 * want[k]:.2f}" for k in want))
report(worst < 0.0015, "T7", f"how often the lines are crossed (difference, gap, at least one, both) equals the share among {SIMULATED:,} simulated test differences, for each of three truths, made-up d=3.8 s=1",
       f"largest difference={worst:.5f} simulated/formula in percent | " + " | ".join(shown))

# T8
g0 = th.gap_line(0.0, 1.7)
closed = (math.log(sr.TEST_FACTOR / sr.EFFECT_FACTOR) + z * z * (0.5 - sr.TEST_FACTOR ** 2 / (2.0 * sr.EFFECT_FACTOR ** 2))) / math.log(10.0)
low, high = th.gap_region(g0, 0.0, 1.7)
line = th.difference_line(1.7)
report(abs(g0 - closed) < 1e-10 and abs(low + line) < 1e-8 and abs(high - line) < 1e-8, "T8",
       "with a training difference of zero the gap line has a closed formula, and its two edges are the difference line on both sides", f"gap line={g0:.6f} closed formula={closed:.6f} edges={low:.5f} {high:.5f} difference line={line:.5f}")

# T9
worst = 0.0
for d, s in CASES:
    g = th.gap_line(d, s)
    low, high = th.gap_region(g, d, s)
    mirror = th.gap_region(th.gap_line(-d, s), -d, s)
    worst = max(worst, abs(th.gap_line(-d, s) - g), abs(mirror[0] + high) / s, abs(mirror[1] + low) / s, abs(th.gap_line(7.0 * d, 7.0 * s) - g), abs(th.difference_line(7.0 * s) - 7.0 * th.difference_line(s)) / s)
report(worst < 1e-8, "T9", "the gap line is the same for d and -d (with mirrored edges) and does not change when d and s are stated in another unit; the difference line changes with the unit", f"largest difference={worst:.2e}")

# T10  (simulated values)
worst, shown = 0.0, []
d, s = -1.9, 1.0
for truth in th.TRUTHS:
    centre, spread = th.curve(truth, d, s)
    for g in (-0.2, 0.1, 0.6):
        hits = 0
        for D in simulated_differences(f"test of the threshold rule 2026-11-20, T10, {truth}, g {g}", centre, spread):
            hits += int((gaps(D, d, s) >= g).sum())
        want = th.chance_gap_at_least(g, d, s, truth)
        worst = max(worst, abs(hits / SIMULATED - want))
    shown.append(f"{truth}: centre {centre:.2f} spread {spread:.3f}")
below_lowest = th.chance_gap_at_least(th.gap_parabola(d, s)[2] - 0.5, d, s)
report(worst < 0.0015 and below_lowest == 1.0, "T10", f"the chance of a gap at least g equals the share among {SIMULATED:,} simulated test differences, 3 truths x 3 made-up g; below the lowest possible gap the chance is 1",
       f"largest difference={worst:.5f} | " + " | ".join(shown))

# T11
r = [refuses(lambda: th.curve("something else", 1.0, 1.0)), refuses(lambda: th.curve("effect", 1.0, 0.0)), refuses(lambda: th.difference_line(0.0)), refuses(lambda: th.difference_line(1.0, factor=0.0)),
     refuses(lambda: th.chance_difference(1.0, -1.0)), refuses(lambda: th.gap_parabola(1.0, 0.0)), refuses(lambda: th.gap_line(1.0, 1.0, level=0.0)), refuses(lambda: th.gap_line_against_effect(1.0, 1.0, level=1.0))]
report(all(r), "T11", "an unknown truth, a standard error or factor of zero or below, and a level of 0 or 1 are refused", f"refused={sum(r)} of {len(r)}")

# T12
worst, same_flags, inside = 0.0, True, True
for d, s in CASES:
    low, high = th.clear_region(d, s)
    line, g = th.difference_line(s), th.gap_line(d, s)
    grid = np.linspace(-80.0 * s - 5.0 * abs(d), 80.0 * s + 5.0 * abs(d), 200_001)
    both = (np.abs(grid) > line) & (gaps(grid, d, s) >= g)   # the two lines, each checked by itself
    same_flags = same_flags and bool(np.array_equal(both, (grid <= low) | (grid >= high)))
    inside = inside and low <= -line and high >= line
    for truth in th.TRUTHS:
        centre, spread = th.curve(truth, d, s)
        worst = max(worst, abs(th.chances_of_crossing(d, s, truth)["both"] - (float(norm.cdf(low, centre, spread)) + float(norm.sf(high, centre, spread)))))
report(same_flags and inside and worst < 1e-12, "T12",
       "both lines together: on a grid of 200,001 test differences per case the two lines are both crossed exactly where the test difference is at or beyond the two edges of clear_region; the edges lie at or beyond the difference line; the chance of crossing both equals the library's normal curve beyond the two edges, 8 made-up cases x 3 truths",
       f"largest difference={worst:.2e}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)

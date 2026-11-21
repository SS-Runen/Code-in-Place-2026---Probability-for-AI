"""Tests of description_check.py: its functions on made-up numbers, each against a second way of calculating (2026-11-20).

No data file is read. Tests T3, T7, T8, T10 and T11 use simulated values (seeded, labelled as simulated, not saved):
they are random numbers, not measurements. The numbers in the other tests are made up for the tests.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import description_check as dc   # also puts the pipeline folder and the method folders on the import path
import numpy as np
from scipy.stats import norm

import health_data as hd

SIMULATED, SIM_BATCH = 2_000_000, 500_000
REDRAWS, BATCH = 20_000, 100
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


def made_up_cells(purpose: str, n1: int, n0: int, shift: float) -> list:
    """One cell with weight 1 per unit: simulated values, the lever group shifted. Seeded by the purpose text."""
    rng = hd.analysis_rng(purpose)
    return [(rng.normal(50.0 + shift, 12.0, n1), np.ones(n1), rng.normal(50.0, 9.0, n0), np.ones(n0))]


# T1
worst = 0.0
for z in (-6.0, -1.96, -0.3, 0.0, 0.41, 1.1541, 3.8274):
    worst = max(worst, abs(dc.below(z) - float(norm.cdf(z))), abs(dc.chance_at_least(z) - 2.0 * float(norm.sf(abs(z)))))
report(worst < 1e-12, "T1", "share to the left of z and two-sided chance equal the library's normal curve at 7 made-up points", f"largest difference={worst:.2e}")

# T2
worst = 0.0
for centre in (-3.485, 0.0, 0.2246, 3.8274):
    for spread in (1.0, 2.0, math.sqrt(5.0)):
        for line in (0.0, 1.0, 3.92, 5.74):
            worst = max(worst, abs(dc.chance_beyond_line(centre, spread, line) - (float(norm.sf(line, centre, spread)) + float(norm.cdf(-line, centre, spread)))))
at_zero = dc.chance_beyond_line(0.0, 2.0, 2.0 * dc.Z95)
report(worst < 1e-12 and abs(at_zero - 0.05) < 1e-6, "T2", "chance beyond a line equals the library's normal curve at 48 made-up points, and is 5 percent for a curve around 0 at Z95 spreads", f"largest difference={worst:.2e} at Z95={at_zero:.8f}")

# T3  (simulated values)
worst, cases = 0.0, []
for centre, spread, line in ((1.9, 2.0, 3.92), (-3.485, math.sqrt(5.0), 3.92)):
    rng = hd.analysis_rng(f"test of the description check 2026-11-20, simulated values, centre {centre}, spread {spread:.4f}, line {line}")
    beyond = 0
    for _ in range(SIMULATED // SIM_BATCH):
        beyond += int((np.abs(rng.normal(centre, spread, SIM_BATCH)) > line).sum())
    formula = dc.chance_beyond_line(centre, spread, line)
    cases.append(f"{beyond / SIMULATED:.4f}/{formula:.4f}")
    worst = max(worst, abs(beyond / SIMULATED - formula))
report(worst < 0.002, "T3", f"chance beyond a line equals the share among {SIMULATED:,} simulated values, 2 made-up cases", f"largest difference={worst:.5f} simulated/formula=" + " ".join(cases))

# T4
s1, w1, s0, w0 = np.array([1.0, 2.0, 3.0]), np.array([1.0, 1.0, 2.0]), np.array([10.0, 20.0]), np.array([1.0, 3.0])
job = {"kind": "cells", "data": [(s1, w1, s0, w0)]}
only, pooled = dc.null_source(job, "control group only"), dc.null_source(job, "both groups pooled")
ok = all(np.array_equal(a, b) for a, b in zip(only["data"][0], (s0, w0, s0, w0))) and only["sizes"] == [(3, 2)]
ok = ok and all(np.array_equal(a, b) for a, b in zip(pooled["data"][0], (np.concatenate([s1, s0]), np.concatenate([w1, w0])) * 2)) and pooled["sizes"] == [(3, 2)]
report(ok, "T4", "cells: the control-only source holds the control units in both places, the pooled source all units, and the sizes stay those of the real groups", f"units control only={len(only['data'][0][0])} pooled={len(pooled['data'][0][0])} sizes={only['sizes']}")

# T5
g = {1: (np.array([1.0, 2.0, 3.0, 4.0]), np.array([0.0, 1.0, 0.0, 1.0]), np.ones(4)), 0: (np.array([5.0, 6.0]), np.array([1.0, 1.0]), np.array([0.5, 1.0]))}
job = {"kind": "groups", "data": g}
only, pooled = dc.null_source(job, "control group only"), dc.null_source(job, "both groups pooled")
ok = all(np.array_equal(only["data"][k][i], g[0][i]) for k in (1, 0) for i in range(3)) and only["sizes"] == [(4, 2)]
ok = ok and all(np.array_equal(pooled["data"][k][i], np.concatenate([g[1][i], g[0][i]])) for k in (1, 0) for i in range(3))
report(ok, "T5", "groups: the same for the comparisons that are adjusted for an earlier value", f"units control only={len(only['data'][1][0])} pooled={len(pooled['data'][1][0])} sizes={only['sizes']}")

# T6
job = {"kind": "cells", "data": [(np.array([3.0, 80.0, -5.0, 41.0, 7.0, 9.0]), np.ones(6), np.array([12.5]), np.ones(1)), (np.array([1.0, 2.0, 30.0]), np.ones(3), np.full(4, 6.0), np.ones(4))]}
r = dc.null_redraws(dc.null_source(job, "control group only"), "test of the description check 2026-11-20, T6", 200, 100)
report(len(r) == 200 and float(np.abs(r).max()) == 0.0, "T6", "control group only: with one control unit in a cell, or equal control values, every redrawn difference is exactly 0, whatever the lever group holds", f"redraws={len(r)} largest absolute difference={float(np.abs(r).max()):.1f}")

# T7  (simulated values)
n1, n0 = 300, 120
cells = made_up_cells("test of the description check 2026-11-20, T7 made-up cell", n1, n0, 4.0)
job = {"kind": "cells", "data": cells}
r = dc.null_redraws(dc.null_source(job, "control group only"), "test of the description check 2026-11-20, T7 redraws", REDRAWS, BATCH)
want = float(cells[0][2].std(ddof=0)) * math.sqrt(1.0 / n1 + 1.0 / n0)
got = float(r.std(ddof=1))
report(abs(got / want - 1.0) < 0.02 and abs(float(r.mean())) < 0.05 * want, "T7", "control group only: the spread of the redrawn differences equals the formula from the control group's spread and the two real group sizes", f"redraws={got:.4f} formula={want:.4f} ratio={got / want:.4f} average={float(r.mean()):.4f}")

# T8  (simulated values)
r = dc.null_redraws(dc.null_source(job, "both groups pooled"), "test of the description check 2026-11-20, T8 redraws", REDRAWS, BATCH)
want = float(np.concatenate([cells[0][0], cells[0][2]]).std(ddof=0)) * math.sqrt(1.0 / n1 + 1.0 / n0)
got = float(r.std(ddof=1))
report(abs(got / want - 1.0) < 0.02 and abs(float(r.mean())) < 0.05 * want, "T8", "both groups pooled: the spread equals the formula from the spread of all units together", f"redraws={got:.4f} formula={want:.4f} ratio={got / want:.4f} average={float(r.mean()):.4f}")

# T9
x1, x0 = np.array([0.0, 1.0, 2.0, 5.0, 7.0, 8.0, 9.0]), np.array([1.0, 3.0, 4.0, 6.0, 10.0])
job = {"kind": "groups", "data": {1: (3.0 * x1 + 1.0 + 20.0, x1, np.array([1.0, 2.0, 1.0, 0.5, 1.0, 1.0, 3.0])), 0: (3.0 * x0 + 1.0, x0, np.array([1.0, 1.0, 2.0, 1.0, 0.5]))}}
r = dc.null_redraws(dc.null_source(job, "control group only"), "test of the description check 2026-11-20, T9", 300, 100)
report(len(r) == 300 and float(np.nanmax(np.abs(r))) < 1e-9, "T9", "adjusted comparison, control group only: when the later value follows the earlier one exactly in the control group, every redrawn adjusted difference is 0", f"redraws={len(r)} largest absolute difference={float(np.nanmax(np.abs(r))):.2e}")

# T10  (simulated values)
job = {"kind": "cells", "data": cells}
r = dc.null_redraws(dc.null_source(job, "control group only"), "test of the description check 2026-11-20, T10 redraws", REDRAWS, BATCH, sizes=[(2000, 2000)])
want = float(cells[0][2].std(ddof=0)) * math.sqrt(2.0 / 2000)
got = float(r.std(ddof=1))
report(abs(got / want - 1.0) < 0.02, "T10", "two sets of 2,000 from the control group: the spread equals the formula for sets of that size", f"redraws={got:.4f} formula={want:.4f} ratio={got / want:.4f}")

# T11  (simulated values)
null = dc.null_source(job, "both groups pooled")
a, b, c = dc.null_redraws(null, "test of the description check 2026-11-20, T11 a", 200, 100), dc.null_redraws(null, "test of the description check 2026-11-20, T11 a", 200, 100), dc.null_redraws(null, "test of the description check 2026-11-20, T11 b", 200, 100)
report(np.array_equal(a, b) and not np.array_equal(a, c), "T11", "the same purpose text gives the same redraws, another purpose text gives others", f"equal with the same purpose={np.array_equal(a, b)} equal with another purpose={np.array_equal(a, c)}")

# T12
r1 = refuses(lambda: dc.null_source(job, "lever group only"))
r2 = refuses(lambda: dc.null_redraws(null, "test of the description check 2026-11-20, T12", 250, 100))
r3 = refuses(lambda: dc.null_redraws(null, "test of the description check 2026-11-20, T12", 200, 100, sizes=[(5, 5), (5, 5)]))
r4 = refuses(lambda: dc.chance_beyond_line(1.0, 0.0, 2.0))
r5 = refuses(lambda: dc.chance_beyond_line(1.0, 1.0, -2.0))
report(r1 and r2 and r3 and r4 and r5, "T12", "an unknown source, redraws that are no multiple of the batch, a wrong count of size pairs, a spread of zero and a negative line are refused", f"refused={sum((r1, r2, r3, r4, r5))} of 5")

# T13
got = dc.share_at_least(np.array([-3.0, -1.0, 0.0, 1.0, 2.0, 5.0]), -2.0)
report(got == 0.5, "T13", "share of redrawn differences at least as far from zero as a given difference, 6 made-up values", f"share={got:.4f} by hand=0.5000")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)

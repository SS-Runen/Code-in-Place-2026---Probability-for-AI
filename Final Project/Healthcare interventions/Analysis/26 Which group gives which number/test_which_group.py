"""Tests of which_group.py: its functions on made-up numbers, each against a second way of calculating (2026-11-20).

No data file is read. Tests T3 to T7 and T10 use simulated values (seeded, labelled as simulated, not saved): they
are random numbers, not measurements. The numbers in the other tests are made up for the tests.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import which_group as wg   # also puts the pipeline folder and the method folders on the import path
import numpy as np

import chance_check as cc
import health_data as hd
import illinois_revisions as ir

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


def made_up_cell(purpose: str, n1: int, n0: int) -> tuple:
    """One cell with weight 1 per unit: simulated values, the two groups with different averages and spreads. Seeded by the purpose text."""
    rng = hd.analysis_rng(purpose)
    return (rng.normal(54.0, 12.0, n1), np.ones(n1), rng.normal(50.0, 7.0, n0), np.ones(n0))


# T1
cells = [(np.array([2.0, 6.0, 10.0]), np.array([1.0, 1.0, 2.0]), np.array([3.0, 9.0]), np.array([1.0, 3.0])),
         (np.array([8.0, 4.0]), np.array([2.0, 2.0]), np.array([5.0, 1.0, 6.0]), np.array([1.0, 1.0, 2.0]))]
n = wg.cell_numbers(cells)
# by hand: cell 1 holds weights 4 + 4 = 8, cell 2 holds 4 + 4 = 8, so each share is 0.5; lever averages 18/4 = 4.5 and 12/4 = 3.0; control averages 12/4 = 3.0 and 12/4 = 3.0
ok = n["shares"] == [0.5, 0.5] and abs(n["lever"] - 3.75) < 1e-12 and abs(n["control"] - 3.0) < 1e-12 and abs(n["difference"] - float(cc.combined(cells, None))) < 1e-12
report(ok, "T1", "cells: shares, levels and difference equal a calculation by hand, and the difference equals the project's function", f"shares={n['shares']} lever={n['lever']:.4f} control={n['control']:.4f} difference={n['difference']:.4f} project={float(cc.combined(cells, None)):.4f} by hand=0.5, 0.5, 3.75, 3.0, 0.75")

# T2
y1, x1, w1 = np.array([5.0, 7.0, 9.0, 14.0, 8.0]), np.array([1.0, 2.0, 3.0, 5.0, 2.0]), np.array([1.0, 2.0, 1.0, 0.5, 1.0])
y0, x0, w0 = np.array([2.0, 6.0, 5.0, 9.0]), np.array([1.0, 3.0, 2.0, 5.0]), np.array([1.0, 1.0, 2.0, 1.0])
groups = {1: (y1, x1, w1), 0: (y0, x0, w0)}
n = wg.line_numbers(groups)
# second way: weighted least squares of the later value on a constant, the lever and the earlier value; the lever's coefficient is the adjusted difference
y, x, w, g = np.concatenate([y1, y0]), np.concatenate([x1, x0]), np.concatenate([w1, w0]), np.concatenate([np.ones(5), np.zeros(4)])
design = np.column_stack([np.ones(9), g, x]) * np.sqrt(w)[:, None]
start, change, slope = np.linalg.lstsq(design, y * np.sqrt(w), rcond=None)[0]
ok = abs(n["difference"] - change) < 1e-9 and abs(n["slope"] - slope) < 1e-9 and abs(n["difference"] - float(ir.differences(groups, None)[1])) < 1e-12
ok = ok and abs(n["later"][0] - float((w1 * y1).sum() / w1.sum())) < 1e-12 and abs(n["earlier"][1] - float((w0 * x0).sum() / w0.sum())) < 1e-12 and abs(n["plain"] + n["adjustment"] - n["difference"]) < 1e-12
report(ok, "T2", "adjusted comparison: slope and difference equal a least-squares solver, the averages equal a calculation by hand, plain + adjustment = difference", f"slope={n['slope']:.6f} solver={slope:.6f} difference={n['difference']:.6f} solver={change:.6f} project={float(ir.differences(groups, None)[1]):.6f}")

# T3  (simulated values)
n1, n0 = 300, 120
cell = made_up_cell("test of which group 2026-11-20, T3 made-up cell", n1, n0)
data, sizes = [cell], [(n1, n0)]
r = wg.part_redraws("cells", data, sizes, (), "test of which group 2026-11-20, T3", 200, 100)
plain = float(cell[0].mean() - cell[2].mean())
report(len(r) == 200 and float(np.abs(r - plain).max()) < 1e-12, "T3", "nothing redrawn: every recalculated difference is the difference of the data as they are", f"redraws={len(r)} largest distance from the plain difference={float(np.abs(r - plain).max()):.2e}")

# T4  (simulated values)
sd1, sd0 = float(cell[0].std(ddof=0)), float(cell[2].std(ddof=0))
lever = float(wg.part_redraws("cells", data, sizes, (1,), "test of which group 2026-11-20, T4 lever", REDRAWS, BATCH).std(ddof=1))
control = float(wg.part_redraws("cells", data, sizes, (0,), "test of which group 2026-11-20, T4 control", REDRAWS, BATCH).std(ddof=1))
want1, want0 = sd1 / math.sqrt(n1), sd0 / math.sqrt(n0)
report(abs(lever / want1 - 1) < 0.02 and abs(control / want0 - 1) < 0.02, "T4", "one group redrawn: the spread equals that group's spread between units / square root of its size", f"lever: redraws={lever:.4f} formula={want1:.4f} | control: redraws={control:.4f} formula={want0:.4f}")

# T5  (simulated values)
both = float(wg.part_redraws("cells", data, sizes, (1, 0), "test of which group 2026-11-20, T5 both", REDRAWS, BATCH).std(ddof=1))
want = math.sqrt(sd1 ** 2 / n1 + sd0 ** 2 / n0)
root = wg.root_of_squares(lever, control)
report(abs(both / want - 1) < 0.02 and abs(root / both - 1) < 0.03, "T5", "both groups redrawn: the spread equals the formula for two separate groups, and the root of the two parts' squares", f"redraws={both:.4f} formula={want:.4f} root of the parts={root:.4f}")

# T6  (simulated values)
swapped = [(cell[2], cell[3], cell[2], cell[3])]   # the control group's units in both places, as description_check.null_source gives them
q = float(wg.part_redraws("cells", swapped, sizes, (1,), "test of which group 2026-11-20, T6", REDRAWS, BATCH).std(ddof=1))
want = sd0 / math.sqrt(n1)
report(abs(q / want - 1) < 0.02 and abs(q / lever - sd0 / sd1) < 0.03, "T6", "lever group's place drawn from the control group's units: the spread equals the control group's spread between units / square root of the lever group's size", f"redraws={q:.4f} formula={want:.4f} ratio to the lever group's own part={q / lever:.4f} ratio of the two spreads between units={sd0 / sd1:.4f}")

# T7  (simulated values)
rng = hd.analysis_rng("test of which group 2026-11-20, T7 made-up groups")
xa, xb = rng.normal(40.0, 9.0, 250), rng.normal(43.0, 9.0, 110)
exact = {1: (3.0 + 0.6 * xa + 5.0, xa, np.ones(250)), 0: (3.0 + 0.6 * xb, xb, rng.uniform(0.5, 1.5, 110))}
parts = [wg.part_redraws("groups", exact, [(250, 110)], redrawn, "test of which group 2026-11-20, T7", 300, 100) for redrawn in ((1,), (0,), (1, 0))]
worst = max(float(np.abs(p - 5.0).max()) for p in parts)
report(worst < 1e-9 and all(len(p) == 300 for p in parts), "T7", "adjusted comparison: when the later value follows the earlier one exactly with one slope and the lever group is shifted by 5, every redraw gives 5, whichever group is redrawn", f"largest distance from 5={worst:.2e}")

# T8
ok = wg.places("cells", cells) == [(3, 2), (2, 3)] and wg.places("groups", groups) == [(5, 4)] and refuses(lambda: wg.places("rows", cells))
report(ok, "T8", "the numbers of units held in the two places are counted per cell, and an unknown kind is refused", f"cells={wg.places('cells', cells)} groups={wg.places('groups', groups)}")

# T9
r1 = refuses(lambda: wg.part_redraws("cells", data, sizes, (1,), "test of which group 2026-11-20, T9", 250, 100))
r2 = refuses(lambda: wg.part_redraws("cells", data, sizes, (2,), "test of which group 2026-11-20, T9", 200, 100))
r3 = refuses(lambda: wg.part_redraws("cells", data, [(n1, n0), (n1, n0)], (1,), "test of which group 2026-11-20, T9", 200, 100))
r4 = refuses(lambda: wg.part_redraws("cells", swapped, sizes, (0,), "test of which group 2026-11-20, T9", 200, 100))   # the lever group's place holds 120 units but its size is 300, and it is not redrawn
r5 = refuses(lambda: wg.part_redraws("cells", data, [(n1, 0)], (0,), "test of which group 2026-11-20, T9", 200, 100))
r6 = refuses(lambda: wg.share_of_square(0.0, 0.0))
report(r1 and r2 and r3 and r4 and r5 and r6, "T9", "redraws that are no multiple of the batch, an unknown place, a wrong count of size pairs, a held place of another size, a size of zero and two parts of zero are refused", f"refused={sum((r1, r2, r3, r4, r5, r6))} of 6")

# T10  (simulated values)
a = wg.part_redraws("cells", data, sizes, (1,), "test of which group 2026-11-20, T10 a", 200, 100)
b = wg.part_redraws("cells", data, sizes, (1,), "test of which group 2026-11-20, T10 a", 200, 100)
c = wg.part_redraws("cells", data, sizes, (1,), "test of which group 2026-11-20, T10 b", 200, 100)
report(np.array_equal(a, b) and not np.array_equal(a, c), "T10", "the same purpose text gives the same redraws, another purpose text gives others", f"equal with the same purpose={np.array_equal(a, b)} equal with another purpose={np.array_equal(a, c)}")

# T11
ok = abs(wg.root_of_squares(3.0, 4.0) - 5.0) < 1e-12 and abs(wg.share_of_square(3.0, 4.0) - 0.36) < 1e-12 and abs(wg.share_of_square(3.0, 4.0) + wg.share_of_square(4.0, 3.0) - 1.0) < 1e-12
report(ok, "T11", "root of two squares and share of a square, made-up parts 3 and 4", f"root={wg.root_of_squares(3.0, 4.0):.4f} share={wg.share_of_square(3.0, 4.0):.4f} by hand=5.0000, 0.3600")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)

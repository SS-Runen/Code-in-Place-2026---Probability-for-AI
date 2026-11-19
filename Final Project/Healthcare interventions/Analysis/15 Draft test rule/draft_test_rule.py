"""What a completed version of the student's story would predict for the locked test set (draft, 2026-11-19).

The student's story: the difference between the lever group and the control group follows a normal curve, and
"no difference" is the null hypothesis. To be scored on the test set the story needs a statement about the
difference the test set will show. The draft, written by the AI for the student's approval:
    story "no effect":  test difference ~ normal curve around 0,                    spread 2 x training standard error
    story "effect":     test difference ~ normal curve around the training difference, spread sqrt(5) x training standard error
The factors rest on the test set holding one quarter as many units as the training copy: its own standard error is
sqrt(4) = 2 times as large, and the gap between a test and a training difference has spread sqrt(1 + 4).

Part 1 checks that size rule inside the training copy: the units are split 80 to 20 at random many times, and the
gap between the two parts' differences is compared with what the rule says (factor sqrt(1/0.8 + 1/0.2) = 2.5).
Part 2 lists, per outcome, the range the draft predicts for the test difference and the chance each story gives
to each of the student's three categories.
Training copies only, through health_data; no test copy is read. Seeded: a rerun gives the same numbers.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
import numpy as np
from scipy.stats import norm

import chance_check as cc
import health_data as hd

ADOPTED = {"Illinois": ("plain", "weighted by months of coverage"), "Oregon": ("weighted, within household size",)}
SPLITS, SHARE_A, MIN_UNITS = 500, 0.8, 10


def split_cells(cells, rng) -> tuple[list, list]:
    """Each group of each cell cut at random into a part of SHARE_A of its units and the rest. Pure given rng."""
    a, b = [], []
    for s1, w1, s0, w0 in cells:
        p1, p0 = rng.permutation(len(s1)), rng.permutation(len(s0))
        k1, k0 = math.ceil(SHARE_A * len(s1)), math.ceil(SHARE_A * len(s0))
        a.append((s1[p1[:k1]], w1[p1[:k1]], s0[p0[:k0]], w0[p0[:k0]]))
        b.append((s1[p1[k1:]], w1[p1[k1:]], s0[p0[k0:]], w0[p0[k0:]]))
    return a, b


def category_chances(mean: float, spread: float, band: float) -> tuple[float, float, float]:
    """Chances, in percent, that a normal variable falls below -band, within the band, above +band. Pure."""
    low = norm.cdf(-band, mean, spread)
    high = 1 - norm.cdf(band, mean, spread)
    return 100 * low, 100 * (1 - low - high), 100 * high


jobs = [j for j in cc.build_jobs() if j[2] in ADOPTED[j[1].split()[0]]]

print("=== 1 check of the size rule inside the training copy:", SPLITS, "random splits of", int(100 * SHARE_A), "to", int(100 - 100 * SHARE_A))
print("row | outcome | spread of the gap between the two parts, in standard errors (rule says 2.5) | gaps inside the range the rule predicts for 95 percent, percent")
factor = math.sqrt(1 / SHARE_A + 1 / (1 - SHARE_A))
for row, label, version, cells, _, _ in jobs:
    kept = [c for c in cells if min(len(c[0]), len(c[2])) >= MIN_UNITS]   # a group of fewer than 10 units cannot be split 80 to 20
    se = float(cc.redraw(kept, f"draft test rule 2026-11-19, standard error, row {row}").std(ddof=1))
    rng = hd.analysis_rng(f"draft test rule 2026-11-19, splits, row {row}")
    gaps = np.empty(SPLITS)
    for i in range(SPLITS):
        a, b = split_cells(kept, rng)
        gaps[i] = float(cc.combined(b, None)) - float(cc.combined(a, None))
    print(row, "|", label, "|", round(float(gaps.std(ddof=1)) / se, 2), "|", round(100 * float((np.abs(gaps) <= 1.96 * factor * se).mean()), 1))

print("=== 2 what the draft predicts for the locked test set")
print("row | outcome | training difference | standard error | predicted 95 percent range of the test difference | band | story effect: lower, same, higher, percent | story no effect: lower, same, higher, percent")
L = ["# Draft: what the completed story would predict for the locked test set", "",
     "Made by `draft_test_rule.py` from the training copies. A draft by the AI for the student's approval; not a fixed rule. No test copy was read.", "",
     "| # | Outcome | Training difference | Predicted 95% range of the test difference | Band | Story \"effect\": lower / same / higher | Story \"no effect\": lower / same / higher |", "|---|---|---|---|---|---|---|"]
for row, label, version, cells, _, _ in jobs:
    d = float(cc.combined(cells, None))
    se = float(cc.redraw(cells, f"chance check 2026-11-19, row {row}, {version}").std(ddof=1))
    band = cc.BAND[row]
    s_effect, s_none = math.sqrt(5) * se, 2 * se
    e, n = category_chances(d, s_effect, band), category_chances(0.0, s_none, band)
    lo, hi = d - 1.96 * s_effect, d + 1.96 * s_effect
    print(row, "|", label, "|", round(d, 2), "|", round(se, 3), "|", round(lo, 2), "to", round(hi, 2), "|", band, "|", " ".join(str(round(x, 1)) for x in e), "|", " ".join(str(round(x, 1)) for x in n))
    L.append(f"| {row} | {label} | {d:+.2f} | {lo:+.2f} to {hi:+.2f} | {band:g} | {e[0]:.1f}% / {e[1]:.1f}% / {e[2]:.1f}% | {n[0]:.1f}% / {n[1]:.1f}% / {n[2]:.1f}% |")
(HERE / "Draft test rule.md").write_text("\n".join(L) + "\n", encoding="utf-8")

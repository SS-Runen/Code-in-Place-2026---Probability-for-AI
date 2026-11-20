"""Tests of score_rule.py: every formula is checked against a second way of calculating it (2026-11-20).

No data file is read. Test T9 uses simulated values (seeded, labelled as simulated, not saved): they are random
numbers from a normal curve, not measurements. The numbers in the other tests are made up for the tests.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE))
import numpy as np
from scipy import integrate
from scipy.stats import multivariate_normal, norm

import health_data as hd
import score_rule as sr

SIMULATED, SIM_BATCH = 2_000_000, 500_000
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


# T1
got, want = sr.log10_height(0.0, 0.0, 1.0), -0.5 * math.log10(2.0 * math.pi)
report(abs(got - want) < 1e-14, "T1", "height of the standard normal curve at its centre", f"log10 height={got:.10f} second way={want:.10f}")

# T2
worst = 0.0
for x in (-7.5, -1.0, 0.0, 0.3, 4.0, 250.0):
    for centre in (-3.0, 0.0, 21.2):
        for spread in (0.38, 1.0, 2.0, 95.3):
            worst = max(worst, abs(sr.log10_height(x, centre, spread) - float(norm.logpdf(x, centre, spread)) / math.log(10)))
report(worst < 1e-10, "T2", "log10 height equals the library's normal curve at 72 made-up points", f"largest difference={worst:.2e}")

# T3
got, want = sr.gap(0.0, 0.0, 1.0), math.log10(2.0 / math.sqrt(5.0))
report(abs(got - want) < 1e-14, "T3", "gap when the training and the test difference are both zero", f"gap={got:.10f} log10(2/sqrt 5)={want:.10f}")

# T4
a, b = sr.gap(3.0, 4.0, 1.3), sr.gap(-3.0, -4.0, 1.3)
report(abs(a - b) < 1e-14, "T4", "mirror image: all signs turned gives the same gap", f"gap={a:.10f} mirrored={b:.10f}")

# T5
k = 7.3
a, b = sr.gap(3.0, 4.0, 1.3), sr.gap(k * 3.0, k * 4.0, k * 1.3)
h1, h2 = sr.log10_height(3.0, 4.0, 1.3), sr.log10_height(k * 3.0, k * 4.0, k * 1.3)
report(abs(a - b) < 1e-12 and abs((h1 - h2) - math.log10(k)) < 1e-12, "T5", "another unit of the outcome changes a score but not a gap", f"gap={a:.10f} in the other unit={b:.10f} score shift={h1 - h2:.10f} log10 of the factor={math.log10(k):.10f}")

# T6
D, d, s = [1.0, -2.5, 30.0], [0.5, -3.0, 20.0], [0.8, 1.1, 45.0]
a, b = sr.joint_gap(D, d, s, np.eye(3)), sum(sr.gap(D[i], d[i], s[i]) for i in range(3))
report(abs(a - b) < 1e-12, "T6", "joint gap without correlation equals the sum of the single gaps", f"joint={a:.10f} sum={b:.10f}")

# T7
corr = np.array([[1.0, 0.6, -0.2], [0.6, 1.0, 0.1], [-0.2, 0.1, 1.0]])
cov = np.outer(s, s) * corr
want = (float(multivariate_normal.logpdf(D, mean=d, cov=sr.EFFECT_FACTOR ** 2 * cov)) - float(multivariate_normal.logpdf(D, mean=[0.0, 0.0, 0.0], cov=sr.TEST_FACTOR ** 2 * cov))) / math.log(10)
got = sr.joint_gap(D, d, s, corr)
report(abs(got - want) < 1e-10, "T7", "joint gap with correlation equals the library's joint normal curves", f"joint={got:.10f} second way={want:.10f}")

# T8
worst = 0.0
for d1, s1 in ((0.0, 1.0), (1.5, 1.0), (-3.8, 1.09), (21.2, 47.6)):
    for truth in sr.STORIES:
        centre, spread = sr.stories(d1, s1)[truth]
        value, _ = integrate.quad(lambda v: sr.gap(v, d1, s1) * float(norm.pdf(v, centre, spread)), centre - 12 * spread, centre + 12 * spread, limit=200)
        worst = max(worst, abs(value - sr.expected_gap(d1, s1, truth)))
report(worst < 1e-7, "T8", "expected gap equals the numerical integral, 4 made-up outcomes, both stories", f"largest difference={worst:.2e}")

# T9  (simulated values)
worst, cases = 0.0, []
for d1, s1 in ((0.0, 1.0), (-3.8, 1.09), (1.2, 0.8)):
    for truth in sr.STORIES:
        centre, spread = sr.stories(d1, s1)[truth]
        rng = hd.analysis_rng(f"test of the score rule 2026-11-20, simulated test differences, d {d1}, s {s1}, {truth}")
        above = 0
        for _ in range(SIMULATED // SIM_BATCH):
            v = rng.normal(centre, spread, SIM_BATCH)
            st = sr.stories(d1, s1)
            g = (-np.log10(st["effect"][1]) - ((v - st["effect"][0]) / st["effect"][1]) ** 2 / (2 * sr.LN10)) - (-np.log10(st["no effect"][1]) - ((v - st["no effect"][0]) / st["no effect"][1]) ** 2 / (2 * sr.LN10))
            above += int((g > 0).sum())
        formula = sr.chance_gap_above_zero(d1, s1, truth)
        cases.append(f"{above / SIMULATED:.4f}/{formula:.4f}")
        worst = max(worst, abs(above / SIMULATED - formula))
report(worst < 0.002, "T9", f"chance of a gap above zero equals the share among {SIMULATED:,} simulated values, 3 made-up outcomes, both stories", f"largest difference={worst:.5f} simulated/formula=" + " ".join(cases))

# T10
got = sr.guess_score_gap(2.2, 0.0, sr.TEST_FACTOR * 1.3, 4.0, 1.3, "no effect")
report(abs(got) < 1e-14, "T10", "a guess equal to a story has a gap of zero against that story", f"gap={got:.2e}")

# T11
r1 = refuses(lambda: sr.log10_height(1.0, 0.0, 0.0))
r2 = refuses(lambda: sr.stories(1.0, -0.5))
r3 = refuses(lambda: sr.joint_gap([1.0, 2.0], [0.0, 0.0], [1.0, 1.0], np.eye(3)))
r4 = refuses(lambda: sr.expected_gap(1.0, 1.0, "something else"))
report(r1 and r2 and r3 and r4, "T11", "a spread of zero, a negative standard error, a wrong table of correlations and an unknown story are refused", f"refused={sum((r1, r2, r3, r4))} of 4")

# T12
D1, d1, s1 = 3.0, 4.0, 1.0
height_effect = math.exp(-(D1 - d1) ** 2 / (2 * 5.0 * s1 * s1)) / math.sqrt(2 * math.pi * 5.0 * s1 * s1)
height_none = math.exp(-(D1 ** 2) / (2 * 4.0 * s1 * s1)) / math.sqrt(2 * math.pi * 4.0 * s1 * s1)
want, got = math.log10(height_effect / height_none), sr.gap(D1, d1, s1)
report(abs(got - want) < 1e-12, "T12", "worked example: training difference 4, standard error 1, test difference 3", f"gap={got:.6f} from the two heights={want:.6f} heights effect={height_effect:.6f} no effect={height_none:.6f}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)

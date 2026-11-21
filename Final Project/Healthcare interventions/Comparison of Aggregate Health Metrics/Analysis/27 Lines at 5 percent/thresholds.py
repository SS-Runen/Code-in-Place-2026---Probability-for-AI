"""The lines at 5 percent for the twelve outcomes, calculated from the training results and saved as set (2026-11-20).

Ordered by the student (decision record, entry 134): thresholds at which the difference between the study groups,
and the difference between the two stories' scores (the gap), would occur by chance in fewer than 5 percent of
cases; "once those numbers are calculated and set, proceed". "By chance" is read as: if the story "no effect" of the
accepted rule is true. The formulas are in threshold_rule.py. Training copies only, through health_data; no test
copy is read.

Parts:
    1. The line for a difference. For the training copy's own difference: z x s, beside the training difference and
       the chance, if "no effect" is true, of a difference at least that far from zero. For the difference that will
       be found in a test copy: z x TEST_FACTOR x s. (z = 1.959964, s = the training standard error.)
    2. The line for the gap: the gap that "no effect" reaches or passes in 5 percent of cases. The gap is a function
       of the test difference alone, so the same line is also stated as two edges for the test difference: the gap
       reaches the line where the test difference is at or below the lower edge or at or above the upper edge.
       Beside it: the lowest gap any test difference can give, and the gap at a test difference of zero and at a
       test difference equal to the training difference.
    3. How often each line is crossed, exact formulas: if "no effect" is true (5 percent for each line by
       construction), if the true difference equals the training difference, and if the story "effect" is true.
       Also how often at least one of the two lines is crossed, and how often both are.
    4. A check on the data: QUARTER redraws of a quarter of the units per outcome (the redraws of folder 24, part 2,
       same seeds), moved so that their centre is zero. Counted: how many cross each line. If the curve of
       "no effect" describes the test difference well, the shares are near those of part 3.
    5. For comparison, not set: the gap that the story "effect" reaches or undercuts in 5 percent of cases, beside
       the lowest possible gap, and how often "no effect" gives a gap that low.
    6. Twelve outcomes at once: the chance that at least one line is crossed although there is no effect in any
       outcome. Exact if the twelve were separate pieces of evidence; and from N_SIM simulated sets of twelve test
       differences with the correlations between outcomes of one file measured in folder 24 (random numbers, not
       data, not saved). Last column: at least one outcome with both lines crossed.
    7. The student's rule of entry 136: a result counts as clear only when both lines are crossed. Per outcome the
       two edges for the test difference beyond which that is so, and the chance of a clear result if "no effect" is
       true, split into the side of the training difference and the other side; then the chance if the true
       difference equals the training difference and if the story "effect" is true.

Seeded: a rerun gives the same numbers. Memory: redraws in the batches of folder 24; simulated sets in batches of
SIM_BATCH. Writes "thresholds.csv" (the lines as set, read by `28 Program for the test rule/apply_test_rule.py`) and
"Lines at 5 percent.md" beside this file (replacing the earlier ones).
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "25 Check of the description of the method"))
import description_check as dc   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import threshold_rule as th

import adopted_jobs as aj
import health_data as hd
import score_rule as sr
import test_rule_without_categories as tr

N_SIM, SIM_BATCH = 200_000, 50_000
CSV_COLUMNS = ("row", "outcome", "unit", "training_difference", "standard_error", "level", "z", "line_training_difference", "line_test_difference", "gap_line", "gap_line_test_difference_low", "gap_line_test_difference_high")


def gaps(D: np.ndarray, d, s) -> np.ndarray:
    """The gap for many test differences at once. d and s are one outcome's numbers, or one number per column of D. Pure."""
    t, e = sr.TEST_FACTOR * s, sr.EFFECT_FACTOR * s
    return np.log10(t / e) + (D * D / (2 * t * t) - (D - d) ** 2 / (2 * e * e)) / sr.LN10


def lines(d: float, s: float) -> dict:
    """Every line of one outcome. Pure."""
    g = th.gap_line(d, s)
    low, high = th.gap_region(g, d, s)
    return {"z": th.z_two_sided(), "training": th.difference_line(s, factor=1.0), "test": th.difference_line(s), "gap": g, "low": low, "high": high}


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def main() -> None:
    jobs = {job["row"]: job for job in aj.jobs()}
    rows = sorted(jobs)
    label = {row: jobs[row]["label"] for row in rows}
    saved = dc.reference()
    d, s = {row: saved[row][0] for row in rows}, {row: saved[row][1] for row in rows}
    ln = {row: lines(d[row], s[row]) for row in rows}
    z = th.z_two_sided()

    print("=== 1 the line for a difference: z x s for the training copy's own difference, z x", sr.TEST_FACTOR, "x s for the difference of a test copy; z =", f(z, 6), "| level", th.LEVEL)
    print("row | outcome | unit | training difference | standard error | line for the training copy's own difference | training difference beyond that line | chance, if no effect, of a difference at least as far from zero as the training difference, percent | line for the test difference")
    for row in rows:
        chance = 100 * th.chance_difference(d[row], s[row], factor=1.0)
        print(row, "|", label[row], "|", tr.UNIT[row], "|", f(d[row]), "|", f(s[row]), "|", f(ln[row]["training"]), "|", "yes" if abs(d[row]) > ln[row]["training"] else "no", "|", f(chance), "|", f(ln[row]["test"]))

    print("=== 2 the line for the gap: the gap that no effect reaches or passes in 5 percent of cases, and the same line as two edges for the test difference")
    print("row | outcome | gap line | the gap reaches the line where the test difference is at or below | or at or above | the two edges in training standard errors | lowest possible gap | gap at a test difference of zero | gap at a test difference equal to the training difference")
    for row in rows:
        lowest = th.gap_parabola(d[row], s[row])[2]
        print(row, "|", label[row], "|", f(ln[row]["gap"], 4), "|", f(ln[row]["low"]), "|", f(ln[row]["high"]), "|", f(ln[row]["low"] / s[row], 2), f(ln[row]["high"] / s[row], 2), "|", f(lowest, 4), "|", f(sr.gap(0.0, d[row], s[row]), 4), "|", f(sr.gap(d[row], d[row], s[row]), 4))

    print("=== 3 how often each line is crossed, percent (exact formulas): the difference line, the gap line, at least one of the two, both")
    print("row | outcome | if no effect is true: difference, gap, at least one, both | if the true difference equals the training difference: difference, gap, at least one, both | if the story effect is true: difference, gap, at least one, both")
    cross = {}
    for row in rows:
        cross[row] = {truth: th.chances_of_crossing(d[row], s[row], truth) for truth in ("no effect", "true difference equals the training difference", "effect")}
        print(row, "|", label[row], "|", " | ".join(" ".join(f(100 * c[k], 1) for k in ("difference", "gap", "at least one", "both")) for c in cross[row].values()))

    print("=== 4 check on the data:", tr.QUARTER_REDRAWS, "redraws of a quarter of the units per outcome, moved to centre zero; share that crosses each line, percent (part 3 says for no effect: 5.0 and 5.0)")
    print("row | outcome | difference line: count, percent | gap line: count, percent | at least one: percent (part 3:) | both: percent (part 3:)")
    counted = {}
    for row in rows:
        r = tr.quarter_redraws(jobs[row], f"test rule without categories 2026-11-20, quarter-size redraws, row {row}") - d[row]
        a, b = np.abs(r) > ln[row]["test"], gaps(r, d[row], s[row]) >= ln[row]["gap"]
        counted[row] = (int(a.sum()), int(b.sum()), int((a | b).sum()), int((a & b).sum()), len(r))
        n = len(r)
        print(row, "|", label[row], "|", counted[row][0], f(100 * counted[row][0] / n, 2), "|", counted[row][1], f(100 * counted[row][1] / n, 2), "|", f(100 * counted[row][2] / n, 2), "(" + f(100 * cross[row]["no effect"]["at least one"], 2) + ")",
              "|", f(100 * counted[row][3] / n, 2), "(" + f(100 * cross[row]["no effect"]["both"], 2) + ")")

    print("=== 5 for comparison, not set: the gap that the story effect reaches or undercuts in 5 percent of cases")
    print("row | outcome | lowest possible gap | gap that effect undercuts in 5 percent of cases | that line minus the lowest possible gap | chance of a gap at or below that line if no effect is true, percent")
    against = {}
    for row in rows:
        lowest = th.gap_parabola(d[row], s[row])[2]
        against[row] = th.gap_line_against_effect(d[row], s[row])
        print(row, "|", label[row], "|", f(lowest, 4), "|", f(against[row], 4), "|", f(against[row] - lowest, 4), "|", f(100 * (1 - th.chance_gap_at_least(against[row], d[row], s[row], "no effect")), 1))

    print("=== 6 twelve outcomes at once: chance that at least one line is crossed if there is no effect in any outcome, percent")
    print("way | difference lines | gap lines | any of the 24 lines | at least one outcome with both lines crossed")
    separate = 100 * (1 - (1 - th.LEVEL) ** 12)
    any24 = 100 * (1 - math.prod(1 - cross[row]["no effect"]["at least one"] for row in rows))
    both12 = 100 * (1 - math.prod(1 - cross[row]["no effect"]["both"] for row in rows))
    print("exact, if the twelve were separate pieces of evidence |", f(separate, 2), "|", f(separate, 2), "|", f(any24, 2), "|", f(both12, 2))
    corr = dc.correlations()
    chol = np.linalg.cholesky(corr)
    rng = hd.analysis_rng("lines at 5 percent 2026-11-20, simulated sets of twelve test differences, no effect")
    dv, sv = np.array([d[row] for row in rows]), np.array([s[row] for row in rows])
    line, gline = np.array([ln[row]["test"] for row in rows]), np.array([ln[row]["gap"] for row in rows])
    hits = np.zeros(4, dtype="int64")
    for _ in range(N_SIM // SIM_BATCH):
        D = (rng.standard_normal((SIM_BATCH, 12)) @ chol.T) * (sr.TEST_FACTOR * sv)
        a, b = np.abs(D) > line, gaps(D, dv, sv) >= gline
        hits += np.array([int(a.any(axis=1).sum()), int(b.any(axis=1).sum()), int((a | b).any(axis=1).sum()), int((a & b).any(axis=1).sum())])
    print("with the correlations between outcomes of one file,", N_SIM, "simulated sets (random numbers, not data) |", " | ".join(f(100 * h / N_SIM, 2) for h in hits))

    print("=== 7 the student's rule of entry 136: a result is clear only if both lines are crossed")
    print("row | outcome | clear if the test difference is at or below | or at or above | side of the training difference | chance of a clear result if no effect is true, percent: on the side of the training difference, on the other side, together | together, if the true difference equals the training difference | together, if the story effect is true | check on the redraws of part 4: share that crosses both lines, percent")
    clear = {}
    for row in rows:
        low, high = th.clear_region(d[row], s[row])
        centre, spread = th.curve("no effect", d[row], s[row])
        lower, upper = th.below(low, centre, spread), th.above(high, centre, spread)
        same, other = (lower, upper) if d[row] < 0 else (upper, lower)
        clear[row] = (low, high, same, other)
        print(row, "|", label[row], "|", f(low), "|", f(high), "|", "below zero" if d[row] < 0 else "above zero", "|", f(100 * same, 2), f(100 * other, 2), f(100 * (same + other), 2),
              "|", f(100 * cross[row]["true difference equals the training difference"]["both"], 1), "|", f(100 * cross[row]["effect"]["both"], 1), "|", f(100 * counted[row][3] / counted[row][4], 2))

    with open(HERE / "thresholds.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(CSV_COLUMNS)
        for row in rows:
            w.writerow([row, label[row], tr.UNIT[row]] + [f"{x:.6f}" for x in (d[row], s[row], th.LEVEL, z, ln[row]["training"], ln[row]["test"], ln[row]["gap"], ln[row]["low"], ln[row]["high"])])

    L = ["# Lines at 5 percent", "",
         "Made by `thresholds.py` from the training results, at the student's order of entry 134 of the decision record. The lines are set by that order; the numbers are saved in `thresholds.csv`. By the student's decision of entry 136 a result counts as clear only when both lines are crossed (last table). No test copy was read.", "",
         "\"By chance\" means: if the story \"no effect\" of the accepted rule is true. d = training difference, s = its standard error. The test difference is the difference that will be found in the locked test copy.", "",
         "**The two lines for each outcome.** A test difference further from zero than the difference line would occur by chance in fewer than 5% of cases. A gap at or above the gap line would occur by chance in fewer than 5% of cases. The gap depends on the test difference alone, so the gap line is also given as two edges for the test difference.", "",
         "| # | Outcome | Unit | d | s | Difference line for the test copy (1.96 x 2 x s) | Gap line | Gap line reached where the test difference is | Line for the training copy's own difference (1.96 x s) | Training difference beyond it |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        L.append(f"| {row} | {label[row]} | {tr.UNIT[row]} | {d[row]:+.2f} | {s[row]:.3f} | ±{ln[row]['test']:.2f} | {ln[row]['gap']:+.3f} | at or below {ln[row]['low']:+.2f}, or at or above {ln[row]['high']:+.2f} | ±{ln[row]['training']:.2f} | {'yes' if abs(d[row]) > ln[row]['training'] else 'no'} |")
    L += ["", "**How often the lines are crossed**, in percent, from exact formulas. \"Check\" is the share among 20,000 redraws of a quarter of the units, moved to centre zero.", "",
          "| # | Outcome | No effect: difference line (check) | No effect: gap line (check) | No effect: at least one of the two | True difference = training difference: difference line, gap line | Story \"effect\": difference line, gap line |", "|---|---|---|---|---|---|---|"]
    for row in rows:
        c, n = cross[row], counted[row][4]
        L.append(f"| {row} | {label[row]} | {100 * c['no effect']['difference']:.1f} ({100 * counted[row][0] / n:.1f}) | {100 * c['no effect']['gap']:.1f} ({100 * counted[row][1] / n:.1f}) | {100 * c['no effect']['at least one']:.1f} | "
                 f"{100 * c['true difference equals the training difference']['difference']:.1f}, {100 * c['true difference equals the training difference']['gap']:.1f} | {100 * c['effect']['difference']:.1f}, {100 * c['effect']['gap']:.1f} |")
    L += ["", "**A clear result: both lines crossed** (the student's rule of entry 136). The two lines together leave two edges for the test difference. \"Other side\" is the side opposite to the training difference.", "",
          "| # | Outcome | A result is clear if the test difference is | Chance of a clear result if no effect: side of the training difference | other side | Chance of a clear result if the true difference equals the training difference | if the story \"effect\" is true |", "|---|---|---|---|---|---|---|"]
    for row in rows:
        low, high, same, other = clear[row]
        L.append(f"| {row} | {label[row]} | at or below {low:+.2f}, or at or above {high:+.2f} | {100 * same:.2f}% | {100 * other:.2f}% | {100 * cross[row]['true difference equals the training difference']['both']:.1f}% | {100 * cross[row]['effect']['both']:.1f}% |")
    (HERE / "Lines at 5 percent.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

"""The twelve differences in the versions the student adopted, on the training copies (state of 2026-11-19).

Versions (decision record): Illinois rows 1 and 2 plain, because the control group has no blood pressure value from
before the programme; Illinois rows 3 to 6 adjusted for the value before the programme (entry 103), row 3 also
weighted by months of coverage (entry 81); Oregon rows 7 to 12 with survey weights, within household size (entry 86).
For each: the difference (lever group minus control group), its standard error from 2,000 seeded redraws, the
difference in standard errors, how close the redraws are to a normal curve, and the share of redraws in each of the
student's categories. Then what the draft test rule would predict for the locked test set, and a check of that
rule's size factor for the four adjusted rows. Training copies only, through health_data; no test copy is read.

Note of 2026-11-20: the Oregon rows 7 to 12 of this script include the households with three names on the lottery
list. By the student's decision of entry 138 the reference results leave them out since then
(`22 Replication check/adopted_jobs.py` and `reference_results.csv`). This script and its saved output stay as the
record of the state of 2026-11-19.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
sys.path.insert(0, str(HERE.parent / "18 Illinois revisions from the paper"))
import numpy as np
from scipy.stats import norm, skew

import chance_check as cc
import health_data as hd
import illinois_revisions as ir

# The student's restated first guess: row -> chances of lower, same, higher in percent (decision record, entries 66 and 68).
GUESS = {1: (70, 25, 5), 2: (50, 40, 10), 3: (80, 20, 0), 4: (50, 50, 0), 5: (50, 0, 50), 6: (9, 90, 1),
         7: (70, 25, 5), 8: (50, 40, 10), 9: (90, 9, 1), 10: (90, 9, 1), 11: (0, 50, 50), 12: (0, 50, 50)}
SPLITS, SHARE_A = 500, 0.8


def chances(mean: float, spread: float, band: float) -> tuple[float, float, float]:
    """Chances in percent that a normal variable falls below -band, inside the band, above +band. Pure."""
    low, high = norm.cdf(-band, mean, spread), 1 - norm.cdf(band, mean, spread)
    return 100 * low, 100 * (1 - low - high), 100 * high


entries = []   # (row, outcome, version, difference, redrawn differences)
for row, label, version, cells, _, _ in cc.build_jobs():
    if row in (1, 2) and version == "plain":
        entries.append((row, label, "plain", float(cc.combined(cells, None)), cc.redraw(cells, f"chance check 2026-11-19, row {row}, {version}")))
    if row >= 7 and version == "weighted, within household size":
        entries.append((row, label, "weighted, within household size", float(cc.combined(cells, None)), cc.redraw(cells, f"chance check 2026-11-19, row {row}, {version}")))
adjusted = ir.adjusted_jobs()
for row, label, groups in adjusted:
    name = "Illinois " + label[0].lower() + label[1:].replace(", weighted", "")
    version = "adjusted for the value before" + (", weighted by months of coverage" if row == 3 else "")
    entries.append((row, name, version, float(ir.differences(groups, None)[1]), ir.redraw_both(groups, row)[1]))
entries.sort(key=lambda e: e[0])

print("=== 1 training copies, adopted versions")
print("row | outcome | version | difference | standard error | in standard errors | 95 percent of redraws | skew | redraws within 1.96 standard errors, percent | band | redraws lower, same, higher, percent | falls in | chance the first guess gave it, percent")
T1 = ["# The twelve differences in the adopted versions", "", "Made by `adopted_versions.py` on the training copies. Difference = lever group minus control group. No test copy was read.", "",
      "**State of 2026-11-19.** Rows 7 to 12 include the households with three names on the lottery list. Since the student's decision of entry 138 (2026-11-20) the reference results leave them out; the current numbers are in `22 Replication check/reference_results.csv`.", "",
      "| # | Outcome | Version | Difference | Standard error | In standard errors | 95% of redraws | Band | Falls in |", "|---|---|---|---|---|---|---|---|---|"]
T2 = ["", "## What the draft test rule would predict for the locked test set", "",
      "A draft by the AI, not accepted by the student. \"Effect\": normal curve around the training difference, spread √5 standard errors. \"No effect\": around 0, spread 2 standard errors.", "",
      "| # | Outcome | Predicted 95% range of the test difference | Story \"effect\": lower / same / higher | Story \"no effect\": lower / same / higher |", "|---|---|---|---|---|"]
pred = []
for row, label, version, d, r in entries:
    se = float(r.std(ddof=1))
    lo, hi = np.percentile(r, [2.5, 97.5])
    band = cc.BAND[row]
    shares = (100 * float((r < -band).mean()), 100 * float((np.abs(r) <= band).mean()), 100 * float((r > band).mean()))
    cat = "same" if abs(d) <= band else ("lower" if d < 0 else "higher")
    inside = 100 * float((np.abs(r - r.mean()) <= 1.96 * se).mean())
    print(row, "|", label, "|", version, "|", round(d, 2), "|", round(se, 3), "|", round(d / se, 2), "|", round(float(lo), 2), "to", round(float(hi), 2), "|", round(float(skew(r)), 2), "|", round(inside, 1),
          "|", band, "|", " ".join(str(round(x, 1)) for x in shares), "|", cat, "|", GUESS[row][("lower", "same", "higher").index(cat)])
    T1.append(f"| {row} | {label} | {version} | {d:+.2f} | {se:.2f} | {d / se:+.2f} | {lo:+.2f} to {hi:+.2f} | {band:g} | {cat} |")
    e, n = chances(d, math.sqrt(5) * se, band), chances(0.0, 2 * se, band)
    pred.append((row, label, d - 1.96 * math.sqrt(5) * se, d + 1.96 * math.sqrt(5) * se, e, n))
print("=== 2 what the draft test rule would predict for the locked test set")
print("row | outcome | predicted 95 percent range of the test difference | story effect: lower, same, higher, percent | story no effect: lower, same, higher, percent")
for row, label, lo, hi, e, n in pred:
    print(row, "|", label, "|", round(lo, 2), "to", round(hi, 2), "|", " ".join(str(round(x, 1)) for x in e), "|", " ".join(str(round(x, 1)) for x in n))
    T2.append(f"| {row} | {label} | {lo:+.2f} to {hi:+.2f} | {e[0]:.1f}% / {e[1]:.1f}% / {e[2]:.1f}% | {n[0]:.1f}% / {n[1]:.1f}% / {n[2]:.1f}% |")
(HERE / "Adopted versions.md").write_text("\n".join(T1 + T2) + "\n", encoding="utf-8")

print("=== 3 size rule for the four adjusted rows:", SPLITS, "random 80 to 20 splits of the rows inside each group")
print("row | spread of the gap between the two parts, in standard errors (rule says 2.5) | gaps inside the range the rule predicts for 95 percent, percent")
factor = math.sqrt(1 / SHARE_A + 1 / (1 - SHARE_A))
for row, label, groups in adjusted:
    se = float(ir.redraw_both(groups, row)[1].std(ddof=1))
    rng = hd.analysis_rng(f"adopted versions 2026-11-19, splits, row {row}")
    gaps = np.empty(SPLITS)
    for i in range(SPLITS):
        a, b = {}, {}
        for g in (1, 0):
            order = rng.permutation(len(groups[g][0]))
            k = math.ceil(SHARE_A * len(order))
            a[g] = tuple(v[order[:k]] for v in groups[g])
            b[g] = tuple(v[order[k:]] for v in groups[g])
        gaps[i] = float(ir.differences(b, None)[1]) - float(ir.differences(a, None)[1])
    print(row, "|", round(float(gaps.std(ddof=1)) / se, 2), "|", round(100 * float((np.abs(gaps) <= 1.96 * factor * se).mean()), 1))

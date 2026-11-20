"""The student's description of the method, put beside what the scripts do, in numbers (2026-11-20).

The student described the method in their own words and asked whether the description has a gap (decision record,
entry 128). Where the description and the scripts differ, this script calculates what each of them gives, on the
training copies. It sets no rule and changes no result. Training copies only, through health_data; no test copy is
read.

What the description says and what the scripts do:
    - The description draws sets "with replacement, from the control group". The scripts redraw both study groups,
      each inside itself (guide, section 3.4).
    - The description gives the story "no effect" a spread "around the mean of the redraws". The scripts put that
      story's curve around zero and take from the redraws only their spread.
    - The description draws "a set of 2,000 samples". In the scripts 2,000 is the number of redraws; each redraw
      holds as many units as the study group has.
    - The description decides by "the probability of observing the difference" being "lower than 5%". The draft
      rule of entry 127 compares two stories by their scores and has no such line.

Parts:
    1. Where the project's own redraws centre. Per outcome: the training difference, the average of the 2,000
       redrawn differences (the project's own seeds, so the redraws of the reference results) and their spread,
       which is the reference standard error.
    2. Three ways of redrawing. In all three, as many units are drawn as each study group has, with replacement
       (Illinois: persons; Oregon: households, inside each household size), and the whole calculation of the
       adopted version is repeated on every redraw.
           "each group from itself"   the scripts' way; 2,000 redraws; its spread is the reference standard error
           "control group only"       both groups are drawn from the units of the control group (the description)
           "both groups pooled"       both groups are drawn from the units of both groups taken together
       The second and the third way build "no effect" in: both redrawn groups come from the same units, so the
       difference between them is chance alone. NULL_REDRAWS redraws each.
       The households per household size are printed. (When this script was written, the comparison still held
       the households with three names on the list, among them one not-drawn household. Since the student's
       decision of entry 138 they are left out of rows 7 to 12, and the numbers of this script are those without
       them.)
       For the two plain differences (rows 1 and 2) the spreads of the second and the third way are also
       calculated by a formula, without random numbers, as a check.
    3. The literal reading "a set of 2,000 samples", for the six Illinois outcomes: two sets of SET_SIZE persons,
       both drawn from the control group, SET_REDRAWS times. (Not defined for Oregon, where households are drawn
       inside each household size.)
    4. The chance, if there is no effect, of a difference at least as far from zero as the training difference:
       from the normal curve around 0 with the reference standard error, and counted among the redraws of the
       second and of the third way (a count needs no normal curve).
    5. A line at 5 percent on a locked test set, exact formulas: the chance that the test difference lies further
       from zero than Z95 of its own standard errors (taken as TEST_FACTOR x the training one), if "no effect" is
       true, if the true difference equals the training difference exactly, and if the story "effect" of the draft
       rule is true.
    6. Twelve outcomes each checked at 5 percent: the chance that at least one comes out below 5 percent although
       there is no effect in any of them. Exact if the twelve were separate pieces of evidence; and with the
       correlations between outcomes of one file measured in folder 24, from N_SIM simulated sets (random numbers,
       not data, not saved).

Seeded: a rerun gives the same numbers. Memory: redraws in batches of BATCH (Illinois) and OREGON_BATCH (Oregon), so
at most batch x (units of the largest group) index numbers are held at once; simulated sets in batches of SIM_BATCH.
Writes "Description check.md" beside this file (replacing the earlier one).
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "22 Replication check"))
sys.path.insert(0, str(HERE.parent / "24 Test rule without categories"))
import adopted_jobs as aj   # also puts the pipeline folder and the two method folders on the import path
import numpy as np

import chance_check as cc
import health_data as hd
import illinois_revisions as ir
import score_rule as sr
import test_rule_without_categories as tr

NULL_REDRAWS, BATCH, OREGON_BATCH = 20_000, 100, 50
SET_SIZE, SET_REDRAWS = 2_000, 2_000
N_SIM, SIM_BATCH = 200_000, 50_000
Z95 = 1.959964   # a normal curve holds 95 percent within this many spreads of its centre (usually rounded to 1.96)
SOURCES = ("control group only", "both groups pooled")


def below(z: float) -> float:
    """Share of a standard normal curve that lies to the left of z. Pure."""
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def chance_at_least(z: float) -> float:
    """Chance that a value from a normal curve lies at least |z| spreads from the centre, on either side. Pure."""
    return math.erfc(abs(z) / math.sqrt(2.0))


def chance_beyond_line(centre: float, spread: float, line: float) -> float:
    """Chance that a value from the normal curve with this centre and spread lies further from zero than line. Pure."""
    if not spread > 0:
        raise ValueError("the spread must be above zero")
    if line < 0:
        raise ValueError("the line must not be below zero")
    return below((centre - line) / spread) + below((-centre - line) / spread)


def share_at_least(redrawn: np.ndarray, difference: float) -> float:
    """Share of the redrawn differences that lie at least as far from zero as the given difference. Pure."""
    return float((np.abs(redrawn) >= abs(difference)).mean())


def null_source(job: dict, source: str) -> dict:
    """One comparison of adopted_jobs.jobs() with both study groups replaced by the units of the named source. Pure.

    Returns {"kind", "data", "sizes"}. data has the form the difference functions expect, with the same units in
    the place of the lever group and in the place of the control group. sizes holds the numbers of units of the
    real groups, one pair (lever, control) per cell; Illinois has one cell, Oregon one per household size.
    """
    if source not in SOURCES:
        raise ValueError("source is one of " + ", ".join(SOURCES))
    if job["kind"] == "cells":
        data, sizes = [], []
        for s1, w1, s0, w0 in job["data"]:
            s, w = (s0, w0) if source == "control group only" else (np.concatenate([s1, s0]), np.concatenate([w1, w0]))
            data.append((s, w, s, w))
            sizes.append((len(s1), len(s0)))
        return {"kind": "cells", "data": data, "sizes": sizes}
    groups = job["data"]
    units = groups[0] if source == "control group only" else tuple(np.concatenate([groups[1][i], groups[0][i]]) for i in range(3))
    return {"kind": "groups", "data": {1: units, 0: units}, "sizes": [(len(groups[1][0]), len(groups[0][0]))]}


def null_redraws(null: dict, purpose: str, redraws: int, batch: int, sizes: list | None = None) -> np.ndarray:
    """redraws differences between two groups that are both drawn, with replacement, from the units of the source.

    null is a result of null_source. sizes gives the units drawn for the group in the lever's place and for the
    control group, one pair per cell; None means the sizes of the real groups. Fixed by the purpose text.
    """
    if redraws <= 0 or batch <= 0 or redraws % batch:
        raise ValueError("redraws must be a multiple of batch, both above zero")
    sizes = null["sizes"] if sizes is None else sizes
    if len(sizes) != len(null["sizes"]):
        raise ValueError("one pair of sizes per cell")
    rng = hd.analysis_rng(purpose)
    out = []
    for _ in range(redraws // batch):
        if null["kind"] == "cells":
            idx = [(rng.integers(0, len(c[0]), size=(batch, n1)), rng.integers(0, len(c[0]), size=(batch, n0))) for c, (n1, n0) in zip(null["data"], sizes)]
            out.append(cc.combined(null["data"], idx))
        else:
            units, (n1, n0) = len(null["data"][1][0]), sizes[0]
            idx = {1: rng.integers(0, units, size=(batch, n1)), 0: rng.integers(0, units, size=(batch, n0))}
            out.append(ir.differences(null["data"], idx)[1])
    return np.concatenate(out)


def correlations() -> np.ndarray:
    """The 12 x 12 table of folder 24: how the redrawn differences of two outcomes of one file move together.

    Same functions and same seed purposes as "24 Test rule without categories/test_rule_without_categories.py",
    part 3, so the same numbers. Outcomes of different files are taken as moving separately (0).
    """
    corr = np.eye(12)
    blocks = []
    for file, spec in tr.ILLINOIS_FILES.items():
        blocks.append((tuple(spec), tr.redraw_illinois(tr.illinois_block(file, spec), f"test rule without categories 2026-11-20, joint redraws, Illinois {file}")))
    blocks.append((tuple(tr.OREGON_COLUMNS), tr.redraw_oregon(tr.oregon_block(), "test rule without categories 2026-11-20, joint redraws, Oregon in-person file")[0]))
    for block_rows, redrawn in blocks:
        c = np.corrcoef(redrawn, rowvar=False)
        for i, a in enumerate(block_rows):
            for j, b in enumerate(block_rows):
                corr[a - 1, b - 1] = c[i, j]
    return corr


def reference() -> dict:
    """{row: (difference, standard error)} as saved in reference_results.csv."""
    with open(HERE.parent / "22 Replication check" / "reference_results.csv", encoding="utf-8", newline="") as fh:
        return {int(line["row"]): (float(line["difference"]), float(line["standard_error"])) for line in csv.DictReader(fh)}


def f(x: float, digits: int = 2) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def main() -> None:
    jobs = {job["row"]: job for job in aj.jobs()}
    rows = sorted(jobs)
    label = {row: jobs[row]["label"] for row in rows}
    saved = reference()

    print("=== 1 where the project's own redraws centre (each study group redrawn from itself, 2000 redraws, the project's seeds)")
    print("row | outcome | units drawn per redraw: lever group, control group | training difference | average of the redrawn differences | spread of the redrawn differences = standard error | average minus training difference, in standard errors | difference and standard error equal reference_results.csv to 6 decimals")
    d, s = {}, {}
    for row in rows:
        r = aj.redraws(jobs[row])
        d[row], s[row] = aj.difference(jobs[row]), float(r.std(ddof=1))
        same = round(d[row], 6) == round(saved[row][0], 6) and round(s[row], 6) == round(saved[row][1], 6)
        print(row, "|", label[row], "|", jobs[row]["units"][0], jobs[row]["units"][1], "|", f(d[row], 3), "|", f(float(r.mean()), 3), "|", f(s[row], 3), "|", f((float(r.mean()) - d[row]) / s[row], 3), "|", same)

    print("=== 2 three ways of redrawing: each group from itself (the scripts), control group only (the description), both groups pooled;", NULL_REDRAWS, "redraws for the second and the third way")
    print("row | outcome | units to draw from: control group only, both groups pooled | standard error, each group from itself | control group only: average of the redrawn differences | their spread | spread as percent of the standard error | both groups pooled: average | spread | spread as percent of the standard error")
    null, spread = {}, {}
    for row in rows:
        batch = BATCH if row <= 6 else OREGON_BATCH
        parts = []
        for source in SOURCES:
            n = null_source(jobs[row], source)
            r = null_redraws(n, f"description check 2026-11-20, {source}, row {row}", NULL_REDRAWS, batch)
            null[(row, source)], spread[(row, source)] = r, float(r.std(ddof=1))
            parts += [f(float(r.mean()), 3), f(spread[(row, source)], 3), f(100 * spread[(row, source)] / s[row], 1)]
        print(row, "|", label[row], "|", jobs[row]["units"][1], sum(jobs[row]["units"]), "|", f(s[row], 3), "|", " | ".join(parts))
    print("check by a formula, for the two plain differences (rows 1 and 2): spread of the source's values (denominator: number of values) x square root of (1 / lever size + 1 / control size)")
    print("row | outcome | control group only: formula, redraws | both groups pooled: formula, redraws")
    for row in (1, 2):
        s1, _, s0, _ = jobs[row]["data"][0]   # weight 1 per person, so these sums are the values themselves
        size = math.sqrt(1.0 / len(s1) + 1.0 / len(s0))
        print(row, "|", label[row], "|", f(float(s0.std(ddof=0)) * size, 3), f(spread[(row, SOURCES[0])], 3), "|", f(float(np.concatenate([s1, s0]).std(ddof=0)) * size, 3), f(spread[(row, SOURCES[1])], 3))
    print("Oregon, households per household size that the comparison uses, drawn and not drawn; and the household sizes left out of it (student, entry 138), with their households drawn and not drawn")
    print("row | outcome | sizes used: names on the list, households drawn, not drawn | sizes left out: names on the list, households drawn, not drawn")
    for row in rows[6:]:
        job = jobs[row]
        print(row, "|", label[row], "|", "; ".join(f"{size}: {len(c[0])} {len(c[2])}" for size, c in zip(job["sizes"], job["data"])), "|", "; ".join(f"{e['size']}: {e['units'][0]} {e['units'][1]}" for e in job["excluded"]) or "none")

    print("=== 3 the literal reading: two sets of", SET_SIZE, "persons, both drawn with replacement from the control group;", SET_REDRAWS, "redraws; Illinois only")
    print("row | outcome | persons of the real groups: lever, control | spread of the difference between two sets of " + str(SET_SIZE) + " | standard error, each group from itself | first as percent of second")
    for row in rows[:6]:
        n = null_source(jobs[row], "control group only")
        r = null_redraws(n, f"description check 2026-11-20, two sets of {SET_SIZE} from the control group, row {row}", SET_REDRAWS, BATCH, sizes=[(SET_SIZE, SET_SIZE)])
        print(row, "|", label[row], "|", jobs[row]["units"][0], jobs[row]["units"][1], "|", f(float(r.std(ddof=1)), 3), "|", f(s[row], 3), "|", f(100 * float(r.std(ddof=1)) / s[row], 1))

    print("=== 4 the chance, if there is no effect, of a difference at least as far from zero as the training difference")
    print("row | outcome | training difference | in standard errors | from the normal curve around 0 with the standard error, percent | counted among the " + str(NULL_REDRAWS) + " redraws from the control group only: count, percent | counted among the redraws from both groups pooled: count, percent")
    L = ["# The description of the method beside the scripts, in numbers", "",
         "Made by `description_check.py` from the training copies, for the student's question of entry 128 of the decision record. It sets no rule. No test copy was read.", "",
         "**Three ways of redrawing.** \"Each group from itself\" is what the scripts do; its spread is the standard error of the reference results. \"Control group only\" is what the student's description says. \"Both groups pooled\" draws both groups from all units together. The last two build \"no effect\" in.", "",
         "| # | Outcome | Spread, each group from itself (2,000 redraws) | Spread, control group only (20,000 redraws) | Spread, both groups pooled (20,000 redraws) |", "|---|---|---|---|---|"]
    for row in rows:
        L.append(f"| {row} | {label[row]} | {s[row]:.3f} | {spread[(row, SOURCES[0])]:.3f} ({100 * spread[(row, SOURCES[0])] / s[row]:.1f}%) | {spread[(row, SOURCES[1])]:.3f} ({100 * spread[(row, SOURCES[1])] / s[row]:.1f}%) |")
    L += ["", "**The chance, if there is no effect, of a difference at least as far from zero as the training difference**, and what a line at 5% could tell on a locked test set (the test set's standard error taken as twice the training one).", "",
          "| # | Outcome | Training difference in standard errors | Chance from the normal curve | Counted among redraws from the control group only | Counted among redraws from both groups pooled | Test set: chance of crossing the 5% line if the true difference equals the training difference | Test set: the same if the story \"effect\" of the draft is true |", "|---|---|---|---|---|---|---|---|"]
    line = Z95 * sr.TEST_FACTOR
    crossing = {}
    for row in rows:
        z = d[row] / s[row]
        counts = [int((np.abs(null[(row, source)]) >= abs(d[row])).sum()) for source in SOURCES]
        shares = [100 * share_at_least(null[(row, source)], d[row]) for source in SOURCES]
        print(row, "|", label[row], "|", f(d[row], 3), "|", f(z), "|", f(100 * chance_at_least(z), 3), "|", counts[0], f(shares[0], 3), "|", counts[1], f(shares[1], 3))
        crossing[row] = (100 * chance_beyond_line(0.0, sr.TEST_FACTOR, line), 100 * chance_beyond_line(z, sr.TEST_FACTOR, line), 100 * chance_beyond_line(z, sr.EFFECT_FACTOR, line))
        L.append(f"| {row} | {label[row]} | {z:+.2f} | {100 * chance_at_least(z):.2f}% | {counts[0]:,} of {NULL_REDRAWS:,} ({shares[0]:.2f}%) | {counts[1]:,} of {NULL_REDRAWS:,} ({shares[1]:.2f}%) | {crossing[row][1]:.1f}% | {crossing[row][2]:.1f}% |")
    (HERE / "Description check.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print("=== 5 a line at 5 percent on a locked test set (exact formulas): chance that the test difference lies further from zero than", Z95, "of its own standard errors, taken as", sr.TEST_FACTOR, "x the training standard error")
    print("row | outcome | training difference in standard errors | if no effect is true, percent | if the true difference equals the training difference exactly, percent | if the story effect of the draft rule is true, percent")
    for row in rows:
        print(row, "|", label[row], "|", f(d[row] / s[row]), "|", " | ".join(f(x, 1) for x in crossing[row]))

    print("=== 6 twelve outcomes, each checked at 5 percent: chance that at least one comes out below 5 percent if there is no effect in any of them")
    print("way | chance, percent")
    print("exact, if the twelve were separate pieces of evidence: 1 - 0.95^12 |", f(100 * (1 - 0.95 ** 12), 2))
    corr = correlations()
    print("check: correlations as in folder 24 | rows 1 and 2:", f(corr[0, 1], 3), "| rows 7 and 8:", f(corr[6, 7], 3))
    chol = np.linalg.cholesky(corr)
    rng = hd.analysis_rng("description check 2026-11-20, simulated sets of twelve differences in standard errors, no effect")
    hits = 0
    for _ in range(N_SIM // SIM_BATCH):
        z = rng.standard_normal((SIM_BATCH, 12)) @ chol.T
        hits += int((np.abs(z) > Z95).any(axis=1).sum())
    print("with the correlations between outcomes of one file,", N_SIM, "simulated sets (random numbers, not data) |", f(100 * hits / N_SIM, 2))
    print("exact, the six outcomes of one study alone, if separate: 1 - 0.95^6 |", f(100 * (1 - 0.95 ** 6), 2))


if __name__ == "__main__":
    main()

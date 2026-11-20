"""The test rule without categories, with numbers from the training copies (2026-11-20).

The student decided that the test score uses the difference itself, not three categories (decision record,
entry 126). This script applies the formulas of score_rule.py to the twelve training results and checks two
assumptions of the rule. The AI wrote the rule as a draft; the student accepted it on 2026-11-20 (entry 130).
Training copies only, through health_data; no test copy is read.

State of the rule since the student's decisions of entry 128 (2026-11-20), in which it was accepted: the twelve gaps
are not combined into a total, and no line for a clear result was set at that time (the student set lines at 5 percent
in entry 134; folder 27). Parts 3 and 5 below (how outcomes move together; sums and joint gaps) stay as the
record of what was calculated for the AI's offer of entry 127. They are not part of the rule. Part 3's correlations
are still used to say that the twelve results are not twelve separate pieces of evidence.

Parts:
    1. Per outcome: the training difference d and its standard error s (the reference results), the curve each
       story draws for the test difference (centre and spread), and the range in which the story expects 95 percent
       of test differences.
    2. Is the curve still a normal curve at the size of a test set? For each outcome, a quarter of the units of each
       study group (rounded up) is drawn with replacement QUARTER_REDRAWS times and the difference is recalculated.
       (Ten times as many redraws as elsewhere, because this part counts rare cases: with 2,000 redraws two runs
       with other random numbers gave 7 and 15 cases beyond 3 spreads for row 9.)
       Printed: the spread of these differences beside TEST_FACTOR x s, their skew and extra tail weight (both 0 for
       a normal curve), and how many lie further than 1.96 and than 3 of the story's spreads from the training
       difference (a normal curve: 5 percent and 0.27 percent). The score reads the height of a curve, so it leans
       on the tails of the curve more than a category does.
    3. How the outcomes of one file move together. Outcomes measured on the same people are not separate pieces of
       evidence. For each file that holds more than one outcome, the units (Illinois: persons; Oregon: households,
       inside each household size) are redrawn REDRAWS times with replacement inside their study group, and every
       outcome of the file is recalculated from the same redrawn units. Printed: the correlation between the
       redrawn differences, and the standard error from these joint redraws beside the reference one.
       A unit enters if it is used by at least one outcome of the file; where it lacks an outcome it has weight 0
       for that outcome. The three Illinois files may not be linked to each other (terms of use), so the script
       cannot measure how outcomes of different Illinois files move together; they are taken as moving separately.
    4. What the test set can tell, per outcome: the gap (score of "effect" minus score of "no effect") expected if
       each story is true, and the chance that the gap points to the true story. Exact formulas, no random numbers.
    5. The same for the twelve outcomes together, by simulation: N_SIM simulated sets of twelve test differences
       under each story, drawn with the correlations of part 3. Two ways of combining are compared: the plain sum
       of the twelve gaps, and the joint gap, which counts what outcomes of one file share only once.
       The simulated sets are random numbers, not data, and are not saved.
    6. For the second round of guesses: per outcome the unit, and the spread the test difference has by chance
       alone (TEST_FACTOR x s). A guess with a smaller spread claims more than chance allows.

Seeded: a rerun gives the same numbers. Memory: redraws in batches of BATCH (Illinois) and OREGON_BATCH (Oregon,
six outcomes at once); simulated sets in batches of SIM_BATCH.
Writes "Draft test rule without categories.md" beside this file (replacing the earlier one).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "22 Replication check"))
import adopted_jobs as aj   # also puts the pipeline folder and the two method folders on the import path
import numpy as np
import pandas as pd
from scipy.stats import kurtosis, skew

import chance_check as cc
import health_data as hd
import illinois_revisions as ir
import score_rule as sr

ILL = "illinois_wellness"
YES_NO = (2, 4, 5, 6, 8, 10, 11, 12)
REDRAWS, BATCH, OREGON_BATCH = 2000, 100, 50
QUARTER_REDRAWS = 20_000
N_SIM, SIM_BATCH = 200_000, 50_000
Z95 = 1.96   # as in folders 15 and 19, so that the ranges of the story "effect" equal the ones saved there
UNIT = {1: "mm Hg", 2: "points", 3: "dollars a month", 4: "points", 5: "points", 6: "points", 7: "mm Hg", 8: "points", 9: "dollars a year", 10: "points", 11: "points", 12: "points"}
# file -> rows; Illinois: row -> (later column, earlier column or None, weight column or None)
ILLINOIS_FILES = {"biometrics.csv": {1: ("systolic_2017", None, None), 2: ("high_bp_2017", None, None)},
                  "claims.csv": {3: ("spend_0816_0717", "spend_0715_0716", "covg_0816_0717"), 4: ("nonzero_spend_0816_0717", "nonzero_spend_0715_0716", None), 5: ("pcp_any_visits_0816_0717", "pcp_any_visits_1015_0716", None)}}
OREGON_COLUMNS = {7: "bp_sar_inp", 8: "high_bp", 9: "tot_med_spend_other_inp", 10: "any_oop_spending_inp", 11: "needmet_med_inp", 12: "chl_chk_inp"}
BLOCKS = (("Illinois biometrics.csv", (1, 2)), ("Illinois claims.csv", (3, 4, 5)), ("Illinois online_surveys.csv", (6,)), ("Oregon in-person file", (7, 8, 9, 10, 11, 12)))


def plain_difference(groups: dict, idx: dict | None) -> np.ndarray | float:
    """Weighted average of the later value, lever group minus control group. idx as in illinois_revisions.differences. Pure."""
    mean = {}
    for g in (1, 0):
        y, _, w = groups[g]
        if idx is not None:
            y, w = y[idx[g]], w[idx[g]]
        ax = None if idx is None else 1
        mean[g] = (w * y).sum(axis=ax) / w.sum(axis=ax)
    return mean[1] - mean[0]


def illinois_block(file: str, spec: dict) -> dict:
    """The outcomes of one Illinois file on common rows: {row: {group: (later, earlier, weight)}}, group sizes, which rows are adjusted.

    A row of the file enters if at least one outcome uses it. For an outcome that does not use it, its weight is 0
    and its values are set to 0, so it adds nothing to that outcome's sums.
    """
    t = hd.load_training(ILL, file)
    cols, used = {}, {}
    for row, (ycol, xcol, wcol) in spec.items():
        y = cc.yes_no(t[ycol]) if row in YES_NO else t[ycol].astype("float64")
        x = (cc.yes_no(t[xcol]) if row in YES_NO else t[xcol].astype("float64")) if xcol else pd.Series(0.0, index=t.index)
        w = t[wcol].astype("float64") if wcol else pd.Series(1.0, index=t.index)
        keep = y.notna() & x.notna() & w.notna()
        cols[row], used[row] = (y.where(keep, 0.0), x.where(keep, 0.0), w.where(keep, 0.0)), keep
    union = pd.concat(used, axis=1).any(axis=1)
    groups = {row: {g: tuple(c[union & (t.treat == g)].to_numpy() for c in cols[row]) for g in (1, 0)} for row in spec}
    return {"groups": groups, "sizes": {g: int((union & (t.treat == g)).sum()) for g in (1, 0)}, "adjusted": {row: spec[row][1] is not None for row in spec},
            "rows used by every outcome": int(pd.concat(used, axis=1).all(axis=1).sum()), "rows": int(union.sum())}


def illinois_differences(block: dict, idx: dict | None) -> dict:
    """{row: difference} of every outcome of the block, in the adopted version, from the same rows or the same redrawn rows."""
    return {row: (ir.differences(groups, idx)[1] if block["adjusted"][row] else plain_difference(groups, idx)) for row, groups in block["groups"].items()}


def redraw_illinois(block: dict, purpose: str) -> np.ndarray:
    """REDRAWS jointly redrawn differences, shape (REDRAWS, outcomes of the block). Fixed by the purpose text."""
    rng = hd.analysis_rng(purpose)
    out = []
    for _ in range(REDRAWS // BATCH):
        idx = {g: rng.integers(0, block["sizes"][g], size=(BATCH, block["sizes"][g])) for g in (1, 0)}
        d = illinois_differences(block, idx)
        out.append(np.column_stack([d[row] for row in block["groups"]]))
    return np.concatenate(out)


def oregon_block() -> dict:
    """The six Oregon outcomes on common households: per household size a cell (S1, W1, S0, W0).

    S and W hold, per household and outcome, the sum of weight x value and the sum of weights over the household's
    rows that the outcome uses (0 if it uses none); shape (households, 6). A household enters if at least one
    outcome uses one of its rows. Households are in ascending order of their identifier. The household sizes of
    adopted_jobs.EXCLUDED_HOUSEHOLD_SIZES are left out (three names on the list; student, entry 138).
    """
    inp = cc.oregon_table()
    w = inp.weight_total_inp.astype("float64")
    d = pd.DataFrame({"household": inp.household_id, "g": inp.treatment, "size": inp.numhh_list})
    s_cols, w_cols, used = [], [], []
    for row, col in OREGON_COLUMNS.items():
        v = cc.yes_no(inp[col]) if row in YES_NO else inp[col].astype("float64")
        keep = v.notna() & w.notna()
        d[f"s{row}"], d[f"w{row}"] = (v * w).where(keep, 0.0), w.where(keep, 0.0)
        s_cols.append(f"s{row}"); w_cols.append(f"w{row}"); used.append(keep)
    d = d[pd.concat(used, axis=1).any(axis=1) & ~d["size"].isin(aj.EXCLUDED_HOUSEHOLD_SIZES)]
    per = d.groupby(["size", "g", "household"], sort=True)[s_cols + w_cols].sum().reset_index()
    cells = []
    for size in sorted(per["size"].unique()):
        part = {g: per[(per["size"] == size) & (per.g == g)] for g in (1, 0)}
        cells.append((part[1][s_cols].to_numpy(), part[1][w_cols].to_numpy(), part[0][s_cols].to_numpy(), part[0][w_cols].to_numpy()))
    return {"cells": cells, "households": (sum(len(c[0]) for c in cells), sum(len(c[2]) for c in cells)), "persons": len(d)}


def oregon_differences(cells: list, idx: list | None) -> tuple[np.ndarray, int]:
    """Differences of the six outcomes, combined over household sizes as chance_check.combined does, and a count.

    Shape (6,) for the data as they are, (redraws, 6) for redrawn households. If a redraw leaves an outcome
    without weight in one group of a household size, that size is left out for that outcome in that redraw;
    the count says how often this happened. Pure.
    """
    num = den = 0.0
    left_out = 0
    for k, (s1, w1, s0, w0) in enumerate(cells):
        if idx is None:
            a, b, c, d = s1.sum(axis=0), w1.sum(axis=0), s0.sum(axis=0), w0.sum(axis=0)
        else:
            i1, i0 = idx[k]
            a, b, c, d = s1[i1].sum(axis=1), w1[i1].sum(axis=1), s0[i0].sum(axis=1), w0[i0].sum(axis=1)
        ok = (b > 0) & (d > 0)
        left_out += int((~ok).sum())
        weight = np.where(ok, b + d, 0.0)
        num = num + (a / np.where(ok, b, 1.0) - c / np.where(ok, d, 1.0)) * weight
        den = den + weight
    return num / den, left_out


def redraw_oregon(block: dict, purpose: str) -> tuple[np.ndarray, int]:
    """REDRAWS jointly redrawn differences, shape (REDRAWS, 6), and the count of left-out cases. Fixed by the purpose text."""
    rng = hd.analysis_rng(purpose)
    out, left_out = [], 0
    for _ in range(REDRAWS // OREGON_BATCH):
        idx = [(rng.integers(0, len(c[0]), size=(OREGON_BATCH, len(c[0]))), rng.integers(0, len(c[2]), size=(OREGON_BATCH, len(c[2])))) for c in block["cells"]]
        r, n = oregon_differences(block["cells"], idx)
        out.append(r)
        left_out += n
    return np.concatenate(out), left_out


def quarter_redraws(job: dict, purpose: str) -> np.ndarray:
    """QUARTER_REDRAWS differences, each from a quarter (rounded up) of the units of every study group, drawn with replacement.

    job is one of adopted_jobs.jobs(). Oregon: households inside each household size. Fixed by the purpose text.
    """
    rng = hd.analysis_rng(purpose)
    quarter = lambda n: math.ceil(n / 4)
    out = []
    for _ in range(QUARTER_REDRAWS // BATCH):
        if job["kind"] == "cells":
            idx = [(rng.integers(0, len(c[0]), size=(BATCH, quarter(len(c[0])))), rng.integers(0, len(c[2]), size=(BATCH, quarter(len(c[2]))))) for c in job["data"]]
            out.append(cc.combined(job["data"], idx))
        else:
            idx = {g: rng.integers(0, len(job["data"][g][0]), size=(BATCH, quarter(len(job["data"][g][0])))) for g in (1, 0)}
            out.append(ir.differences(job["data"], idx)[1])
    return np.concatenate(out)


def gaps_single(x: np.ndarray, delta: np.ndarray) -> np.ndarray:
    """Single gaps for many simulated sets at once. x and delta are in standard errors; shape (sets, outcomes). Pure."""
    t2, e2 = sr.TEST_FACTOR ** 2, sr.EFFECT_FACTOR ** 2
    return math.log10(sr.TEST_FACTOR / sr.EFFECT_FACTOR) + (x * x / (2 * t2) - (x - delta) ** 2 / (2 * e2)) / sr.LN10


def gaps_joint(x: np.ndarray, delta: np.ndarray, inverse: np.ndarray) -> np.ndarray:
    """Joint gap of one block for many simulated sets at once (formula of score_rule.joint_gap). Pure."""
    t2, e2 = sr.TEST_FACTOR ** 2, sr.EFFECT_FACTOR ** 2
    q = lambda v: np.einsum("ni,ij,nj->n", v, inverse, v)
    return (x.shape[1] / 2.0) * math.log10(t2 / e2) + (q(x) / t2 - q(x - delta) / e2) / (2 * sr.LN10)


def f(x: float, digits: int = 2) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def main() -> None:
    jobs = {job["row"]: job for job in aj.jobs()}
    rows = sorted(jobs)
    d = {row: aj.difference(jobs[row]) for row in rows}
    s = {row: float(aj.redraws(jobs[row]).std(ddof=1)) for row in rows}
    label = {row: jobs[row]["label"] for row in rows}

    print("=== 1 the two stories' curves for the test difference")
    print("row | outcome | unit | training difference | standard error | story no effect: centre | spread | 95 percent range | story effect: centre | spread | 95 percent range")
    for row in rows:
        st = sr.stories(d[row], s[row])
        (c0, w0), (c1, w1) = st["no effect"], st["effect"]
        print(row, "|", label[row], "|", UNIT[row], "|", f(d[row], 3), "|", f(s[row], 3), "|", f(c0), "|", f(w0, 3), "|", f(c0 - Z95 * w0), "to", f(c0 + Z95 * w0), "|", f(c1, 3), "|", f(w1, 3), "|", f(c1 - Z95 * w1), "to", f(c1 + Z95 * w1))

    print("=== 2 at the size of a test set: is the curve still a normal curve?", QUARTER_REDRAWS, "redraws of a quarter of the units per outcome")
    print("row | outcome | spread of the quarter-size differences | " + str(sr.TEST_FACTOR) + " x the training standard error | first as percent of second | skew | extra tail weight"
          " | further than 1.96 spreads from the training difference, percent (normal curve: 5.0) | further than 3 spreads, percent (normal curve: 0.27) | count further than 3 spreads (normal curve: about " + str(round(QUARTER_REDRAWS * 0.0026998)) + ")")
    for row in rows:
        r = quarter_redraws(jobs[row], f"test rule without categories 2026-11-20, quarter-size redraws, row {row}")
        spread = sr.TEST_FACTOR * s[row]
        far = np.abs(r - d[row]) / spread
        print(row, "|", label[row], "|", f(float(r.std(ddof=1)), 3), "|", f(spread, 3), "|", f(100 * float(r.std(ddof=1)) / spread, 1), "|", f(float(skew(r))), "|", f(float(kurtosis(r))),
              "|", f(100 * float((far > 1.96).mean()), 1), "|", f(100 * float((far > 3).mean()), 2), "|", int((far > 3).sum()))

    print("=== 3 how the outcomes of one file move together:", REDRAWS, "joint redraws per file")
    corr = np.eye(12)
    print("file | units redrawn: lever group, control group | rows or households used by at least one outcome | check: differences from the common units equal the reference differences")
    blocks = {}
    for file, spec in ILLINOIS_FILES.items():
        block = illinois_block(file, spec)
        now = illinois_differences(block, None)
        same = all(math.isclose(float(now[row]), d[row], rel_tol=1e-9) for row in spec)
        print("Illinois", file, "|", block["sizes"][1], block["sizes"][0], "|", block["rows"], "(used by every outcome of the file:", str(block["rows used by every outcome"]) + ")", "|", same)
        blocks[file] = (tuple(spec), redraw_illinois(block, f"test rule without categories 2026-11-20, joint redraws, Illinois {file}"))
    ore = oregon_block()
    now, _ = oregon_differences(ore["cells"], None)
    same = all(math.isclose(float(now[i]), d[row], rel_tol=1e-9) for i, row in enumerate(OREGON_COLUMNS))
    print("Oregon in-person file |", ore["households"][0], ore["households"][1], "households |", sum(ore["households"]), "households with", ore["persons"], "persons |", same)
    redrawn, left_out = redraw_oregon(ore, "test rule without categories 2026-11-20, joint redraws, Oregon in-person file")
    blocks["Oregon in-person file"] = (tuple(OREGON_COLUMNS), redrawn)
    print("Oregon: cases in which a redraw left an outcome without weight in one group of a household size |", left_out, "| of", REDRAWS * 6 * len(ore["cells"]))
    print("row | outcome | standard error from the joint redraws | reference standard error | joint as percent of reference")
    for name, (block_rows, r) in blocks.items():
        c = np.corrcoef(r, rowvar=False)
        for i, a in enumerate(block_rows):
            print(a, "|", label[a], "|", f(float(r[:, i].std(ddof=1)), 3), "|", f(s[a], 3), "|", f(100 * float(r[:, i].std(ddof=1)) / s[a], 1))
            for j, b in enumerate(block_rows):
                corr[a - 1, b - 1] = c[i, j]
    print("correlation between the redrawn differences of two outcomes of the same file (1.00 would be: they always move together)")
    print("rows | outcomes | correlation")
    for name, (block_rows, _) in blocks.items():
        for i, a in enumerate(block_rows):
            for b in block_rows[i + 1:]:
                print(a, "and", b, "|", label[a], "and", label[b], "|", f(corr[a - 1, b - 1], 3))
    print("not measured | row 6 (Illinois online_surveys.csv) with rows 1 to 5, and rows 1, 2 with rows 3 to 5: the Illinois files may not be linked; taken as 0 | every Illinois row with every Oregon row: other people, 0")

    print("=== 4 what the test set can tell, per outcome (exact formulas)")
    print("row | outcome | training difference in standard errors | expected gap if no effect is true | expected gap if effect is true | chance the gap points to no effect if no effect is true, percent | chance the gap points to effect if effect is true, percent")
    L = ["# Test rule without categories (accepted by the student on 2026-11-20)", "",
         "Made by `test_rule_without_categories.py` from the training copies. The AI wrote the rule as a draft; the student accepted it on 2026-11-20 (decision record, entry 130). The file keeps the name \"Draft test rule without categories.md\", under which the student accepted it. Rows 1 to 6 of the table are unchanged since then. Rows 7 to 12 were calculated again on 2026-11-20 without households that have three names on the lottery list (student, entry 138): their training differences and standard errors changed a little, the formulas did not. No test copy was read.", "",
         "**What the accepted rule holds, after the student's decisions of entry 128 of the decision record:** the twelve gaps are not combined into a total, and the first guesses are compared with the results in words. No line for a clear result was set at that time; the student set lines at 5% in entry 134 (`27 Lines at 5 percent/`). The sums and joint gaps in this script's saved output (parts 3 and 5) were calculated for the AI's offer of entry 127 and are not part of the rule. The standard error behind each spread comes from redraws of both study groups, each from itself; the student decided to keep these redraws (entry 130).", "",
         "Story \"no effect\": the test difference follows a normal curve around 0. Story \"effect\": around the training difference. The gap is the score of \"effect\" minus the score of \"no effect\" (log10 of the heights of the two curves at the test difference); +1 means 10 times as likely under \"effect\".", "",
         "| # | Outcome | Training difference | Story \"no effect\": spread | Story \"effect\": centre, spread | Expected gap if \"no effect\" is true | Expected gap if \"effect\" is true | Gap points to the true story: \"no effect\" true / \"effect\" true | Smallest sensible spread of a guess |",
         "|---|---|---|---|---|---|---|---|---|"]
    expected = {"no effect": {}, "effect": {}}
    for row in rows:
        e0, e1 = sr.expected_gap(d[row], s[row], "no effect"), sr.expected_gap(d[row], s[row], "effect")
        p0, p1 = 100 * (1 - sr.chance_gap_above_zero(d[row], s[row], "no effect")), 100 * sr.chance_gap_above_zero(d[row], s[row], "effect")
        expected["no effect"][row], expected["effect"][row] = e0, e1
        print(row, "|", label[row], "|", f(d[row] / s[row]), "|", f(e0, 3), "|", f(e1, 3), "|", f(p0, 1), "|", f(p1, 1))
        st = sr.stories(d[row], s[row])
        L.append(f"| {row} | {label[row]} | {d[row]:+.2f} | {st['no effect'][1]:.2f} | {st['effect'][0]:+.2f}, {st['effect'][1]:.2f} | {e0:+.3f} | {e1:+.3f} | {p0:.1f}% / {p1:.1f}% | {sr.TEST_FACTOR * s[row]:.2f} |")
    for name, part in (("all twelve", rows), ("Illinois, rows 1 to 6", rows[:6]), ("Oregon, rows 7 to 12", rows[6:])):
        print("sum of the expected gaps |", name, "| if no effect is true", f(sum(expected["no effect"][r] for r in part), 3), "| if effect is true", f(sum(expected["effect"][r] for r in part), 3))
    (HERE / "Draft test rule without categories.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print("=== 5 the twelve outcomes together:", N_SIM, "simulated sets of test differences per story (random numbers, not data), drawn with the correlations of part 3")
    print("story that is true | outcomes | way of combining | average gap | gaps that point to the true story, percent | gaps of 1 or more in favour of the true story, percent | gaps of 1 or more in favour of the wrong story, percent")
    delta = np.array([d[row] / s[row] for row in rows])
    chol = np.linalg.cholesky(corr)
    inverses = [(np.array(block_rows) - 1, np.linalg.inv(corr[np.ix_(np.array(block_rows) - 1, np.array(block_rows) - 1)])) for _, block_rows in BLOCKS]
    groups = (("all twelve", np.arange(12), [0, 1, 2, 3]), ("Illinois, rows 1 to 6", np.arange(6), [0, 1, 2]), ("Oregon, rows 7 to 12", np.arange(6, 12), [3]))
    for truth in sr.STORIES:
        rng = hd.analysis_rng(f"test rule without categories 2026-11-20, simulated test differences, story {truth}")
        sign = 1.0 if truth == "effect" else -1.0
        totals = {(name, way): [] for name, _, _ in groups for way in ("sum of the single gaps", "joint gap")}
        for _ in range(N_SIM // SIM_BATCH):
            z = rng.standard_normal((SIM_BATCH, 12)) @ chol.T
            x = (delta + sr.EFFECT_FACTOR * z) if truth == "effect" else sr.TEST_FACTOR * z
            single = gaps_single(x, delta)
            joint = [gaps_joint(x[:, cols], delta[cols], inv) for cols, inv in inverses]
            for name, cols, block_numbers in groups:
                totals[(name, "sum of the single gaps")].append(single[:, cols].sum(axis=1))
                totals[(name, "joint gap")].append(sum(joint[b] for b in block_numbers))
        for (name, way), parts in totals.items():
            g = sign * np.concatenate(parts)   # above zero = points to the true story
            print(truth, "|", name, "|", way, "|", f(sign * float(g.mean()), 3), "|", f(100 * float((g > 0).mean()), 1), "|", f(100 * float((g >= 1).mean()), 1), "|", f(100 * float((g <= -1).mean()), 1))

    print("=== 6 for the second round of guesses: the spread the test difference has by chance alone")
    print("row | outcome | unit | spread by chance alone (" + str(sr.TEST_FACTOR) + " x the training standard error)")
    for row in rows:
        print(row, "|", label[row], "|", UNIT[row], "|", f(sr.TEST_FACTOR * s[row], 3))


if __name__ == "__main__":
    main()

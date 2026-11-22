"""Apply the accepted test rule to one side of the split (2026-11-20).

Ordered by the student (decision record, entry 134: "proceed to the next steps of the analysis"). The rule is the one
the student accepted in entry 130 ("24 Test rule without categories"), with the lines at 5 percent of entry 134
("27 Lines at 5 percent").

    python -I -B apply_test_rule.py                rehearsal on the training copies only (this is what the
                                                   replication check runs; no test copy is read)
    python -I -B apply_test_rule.py --side test    the run on the locked test copies. It stops, without reading
                                                   them, until the student has logged an opening of both datasets
                                                   with "Data pipeline/open_test_set.py". The AI does not run it
                                                   before the student orders it.

What is calculated for each of the twelve outcomes, on the rows of the side (part 10 of the rule):
    - the difference D, lever group minus control group, by the calculation of the adopted version: the same
      functions as the reference results, given another loader. For rows 3 to 6 the slope is fitted on the side's
      rows; for rows 7 to 12 the shares of the household sizes are those of the side (confirmed by the student in
      entry 116).
    - its standard error, by 2,000 seeded redraws of the side's units, each study group from itself; the 95 percent
      range D +/- z x that standard error; D in those standard errors.
    - D in spreads between people. The spread is that of the training copy, all study groups together (folder 23).
    - the score of each story (log10 of the height of its curve at D) and the gap, score of "effect" minus score
      of "no effect". The curves are fixed by d and s, the training difference and its standard error.
    - the chance, if "no effect" is true, of a difference at least as far from zero as D, and whether D lies beyond
      the difference line; the chance, if "no effect" is true, of a gap at least as large, and whether the gap
      reaches the gap line. Both chances use the curve of the story "no effect" (spread 2 x s), not the standard
      error measured on the side.
    - whether the result is clear: by the student's decision of entry 136 a result counts as clear only when both
      lines are crossed.
    - if the student has filled in "second_round_guesses.csv" in this folder: the score of the student's curve
      against each story.
For the test side, d and s are read from "22 Replication check/reference_results.csv" and the lines from
"27 Lines at 5 percent/thresholds.csv". The program stops if the lines in that file differ from the formulas applied
to d and s. It prints the SHA-256 of both files and of the guesses file.
Since 2026-11-22 (decision record, entry 160) the guesses file is read before any test copy, so that a faulty guesses
file stops the run before the test copies are read; before that it was read after the whole calculation, and a fault
in it would have lost the report. And an outcome whose standard error on the side is zero (every unit of the side
has the same value) is reported with "nan" as its difference in standard errors; before, it stopped the whole report
with a division by zero. Neither change alters a number of a run that went through before.

Household sizes that are left out of the Oregon comparison.
    (1) By the student's decision of entry 138: households with three names on the lottery list are left out of
        rows 7 to 12, on the training copies and on a test copy alike. This is done in adopted_jobs.jobs, so the
        reference results, the lines and this program follow one rule. The program prints the households it left
        out for this reason. The student confirmed in entry 142 that they are left out of both sides. (On the test
        side the interview file holds no not-drawn three-name household at all, so no comparison inside that size
        would be possible there; `29 Three-name households`.) A note for reviewers is in the project folder:
        "Data left out of the analysis.md".
    (2) A fallback by the AI: if the rows of a side hold, for one of the remaining household sizes, no unit or no
        weight of one of the two study groups, no difference exists inside that size. The program then leaves that
        size out, combines the other sizes by their shares among themselves, and prints it. With one or two names
        on the list this is not expected: on the whole lottery list the test side holds 754 not-drawn and 1,007
        drawn two-name households ("Data splits/Split summary.md").

The rehearsal (no argument). Training copies only.
    1. The program's calculation on the whole training copies, with the project's own seeds, must give the
       reference results again: difference and standard error to 6 decimals.
    2. An inner split. Inside each training copy, a fifth of the units of every stratum (n / 5, rounded half up, as
       the pipeline's split rule does) is set aside as "inner test part" by a seeded shuffle; the rest is the "inner
       training part". Illinois: persons, per file, strata = the two study groups. Oregon: households, strata =
       lottery result x names on the list. Then everything the test run will do is done with these two parts:
       d and s from the inner training part, the lines from those, D from the inner test part.
       (The project's own split differs from this inner split for Illinois: it has no strata there, and it puts the
       same row numbers of all six files on the test side. For a rehearsal that makes no difference: it only has
       to give the program two parts that it may read.)
       ITS NUMBERS ARE NOT RESULTS OF THE PROJECT. They show that the program runs from end to end on data it may
       read. The inner training part is smaller than the training copy, so its d and s differ from the reference
       results, and the spread between people is still that of the whole training copy. The student's guesses file
       is not read in the rehearsal: the guesses are for the test copies.

Seeded: a rerun gives the same numbers. Memory: the redraws are those of the project (batches of 100).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "27 Lines at 5 percent"))
sys.path.insert(0, str(HERE.parent / "23 Band yardsticks"))
sys.path.insert(0, str(HERE.parent / "25 Check of the description of the method"))
import description_check as dc   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd
import threshold_rule as th

import adopted_jobs as aj
import band_yardsticks as by
import chance_check as cc
import health_data as hd
import score_rule as sr
import test_rule_without_categories as tr

ILL, ORE = "illinois_wellness", "oregon_health_insurance"
DATASETS = (ILL, ORE)
REFERENCE = HERE.parent / "22 Replication check" / "reference_results.csv"
LINES = HERE.parent / "27 Lines at 5 percent" / "thresholds.csv"
GUESSES = HERE / "second_round_guesses.csv"
INNER_PURPOSE = "test rule program 2026-11-20, rehearsal, inner split of the training copies"


def fifth(n: int) -> int:
    """n / 5, rounded half up: the number of test units the pipeline takes from a stratum of n units. Pure."""
    return int(math.floor(n / 5 + 0.5))


def usable(job: dict, sizes: list | None = None) -> tuple[dict, list]:
    """The comparison without the household sizes that lack one of the two study groups, and what was left out. Pure.

    job is one of adopted_jobs.jobs(). sizes names the household size of each cell (None: the cells are numbered
    from 1). A cell is left out if one of its two groups holds no unit or no weight. For rows 3 to 6 nothing can be
    left out: a study group without a row is refused.
    """
    if job["kind"] != "cells":
        if min(len(job["data"][1][0]), len(job["data"][0][0])) == 0:
            raise ValueError("a study group has no row with a value")
        return job, []
    names = list(range(1, len(job["data"]) + 1)) if sizes is None else list(sizes)
    if len(names) != len(job["data"]):
        raise ValueError("one household size per cell")
    kept, left = [], []
    for name, c in zip(names, job["data"]):
        whole = len(c[0]) > 0 and len(c[2]) > 0 and float(c[1].sum()) > 0 and float(c[3].sum()) > 0
        if whole:
            kept.append(c)
        else:
            left.append({"size": name, "units": (len(c[0]), len(c[2]))})
    if not kept:
        raise ValueError("no cell holds both study groups")
    out = dict(job)
    out["data"] = kept
    out["units"] = (sum(len(c[0]) for c in kept), sum(len(c[2]) for c in kept))
    return out, left


def side_results(load, seed_label: str | None) -> dict:
    """{row: label, difference, se, units, left out, excluded} for the rows that load(dataset, name) gives.

    excluded: the household sizes that adopted_jobs.jobs leaves out by the student's decision (three names on the
    list). left out: remaining household sizes that lack one of the two study groups on these rows (the fallback).

    seed_label None: the project's own seed purposes, which give the reference numbers on the training copies.
    Otherwise the redraws of row r are seeded by "test rule program 2026-11-20, <seed_label>, row r".
    """
    out = {}
    for job in aj.jobs(load):
        row = job["row"]
        j, left = usable(job, job["sizes"])
        r = aj.redraws(j, None if seed_label is None else f"test rule program 2026-11-20, {seed_label}, row {row}")
        out[row] = {"label": job["label"], "difference": aj.difference(j), "se": float(r.std(ddof=1)), "units": j["units"], "left out": left, "excluded": job["excluded"]}
    return out


def spreads_between_people() -> dict:
    """{row: spread between people on the training copy, all study groups together}, as folder 23 calculates it."""
    tables = {**by.illinois_tables(), **by.oregon_tables()}
    return {row: by.wsd(t.y, t.w) for row, t in tables.items()}


def lines_for(d: float, s: float) -> dict:
    """The two lines of one outcome for a test difference, from the formulas. Pure."""
    return {"difference": th.difference_line(s), "gap": th.gap_line(d, s)}


def outcome_report(D: float, se_side: float, d: float, s: float, spread_people: float, lines: dict) -> dict:
    """Every number the rule reports for one outcome. Pure."""
    z = th.z_two_sided()
    st = sr.stories(d, s)
    g = sr.gap(D, d, s)
    return {"low": D - z * se_side, "high": D + z * se_side, "in standard errors": D / se_side if se_side > 0 else math.nan, "in spreads": D / spread_people,
            "score no effect": sr.log10_height(D, *st["no effect"]), "score effect": sr.log10_height(D, *st["effect"]), "gap": g,
            "chance difference": th.chance_difference(D, s), "beyond difference line": abs(D) > lines["difference"],
            "chance gap": th.chance_gap_at_least(g, d, s, "no effect"), "gap at or above line": g >= lines["gap"],
            "clear": abs(D) > lines["difference"] and g >= lines["gap"]}   # both lines crossed (student, entry 136)


def inner_masks(purpose: str) -> dict:
    """{(dataset, file): True for the rows of the training copy that form the inner test part}. Fixed by the purpose text."""
    masks = {}
    for name in ("biometrics.csv", "claims.csv", "online_surveys.csv"):
        t = hd.load_training(ILL, name)
        rng = hd.analysis_rng(f"{purpose}, {ILL}, {name}")
        inner = np.zeros(len(t), dtype=bool)
        for g in (1, 0):
            positions = np.flatnonzero(t.treat.astype("float64").to_numpy() == g)
            inner[rng.permutation(positions)[: fifth(len(positions))]] = True
        masks[(ILL, name)] = inner
    desc = hd.load_training(ORE, "oregonhie_descriptive_vars.csv")[["person_id", "household_id", "treatment", "numhh_list"]]
    households = desc.groupby("household_id")[["treatment", "numhh_list"]].first()   # the same for all members of a household (pipeline check A)
    rng = hd.analysis_rng(f"{purpose}, {ORE}, households")
    chosen = set()
    for g, size in sorted(set(zip(households.treatment.tolist(), households.numhh_list.tolist()))):
        ids = np.sort(households.index[((households.treatment == g) & (households.numhh_list == size)).to_numpy()].to_numpy())
        chosen.update(rng.permutation(ids)[: fifth(len(ids))].tolist())
    inp = hd.load_training(ORE, "oregonhie_inperson_vars.csv")[["person_id"]].merge(desc[["person_id", "household_id"]], on="person_id", how="left", validate="one_to_one")
    masks[(ORE, "oregonhie_inperson_vars.csv")] = inp.household_id.isin(chosen).to_numpy()
    return masks


def part_loader(masks: dict, inner_test: bool):
    """A loader that gives the inner test part (or the inner training part) of the training copies named in masks."""
    def load(dataset: str, name: str) -> pd.DataFrame:
        t = hd.load_training(dataset, name)
        if (dataset, name) in masks:
            m = masks[(dataset, name)]
            return t[m if inner_test else ~m].reset_index(drop=True)
        if (dataset, name) == (ORE, "oregonhie_descriptive_vars.csv"):
            return t   # only looked up: household, lottery result and names on the list of each person
        raise KeyError(f"the rehearsal has no part of {dataset}/{name}")
    return load


def read_guesses(path: Path) -> dict | None:
    """{row: (centre, spread)} of the student's second round. None if no cell is filled in. Refused if the file is half filled or a spread is not above zero."""
    with open(path, encoding="utf-8", newline="") as fh:
        lines = list(csv.DictReader(fh))
    rows = [int(line["row"]) for line in lines]
    if rows != list(range(1, 13)):
        raise ValueError("the guesses file must hold the rows 1 to 12, in order")
    filled = [(line["centre"].strip() != "", line["spread"].strip() != "") for line in lines]
    if not any(a or b for a, b in filled):
        return None
    if not all(a and b for a, b in filled):
        raise ValueError("the guesses file is half filled: give a centre and a spread for all twelve rows, or leave all empty")
    out = {int(line["row"]): (float(line["centre"]), float(line["spread"])) for line in lines}
    if not all(math.isfinite(c) and math.isfinite(sp) and sp > 0 for c, sp in out.values()):
        raise ValueError("every centre must be a number and every spread a number above zero")
    return out


def locked(datasets: tuple, opened: set) -> list:
    """The datasets that have no line in the opening log. Pure."""
    return [name for name in datasets if name not in opened]


def sha256(path: Path) -> str:
    """SHA-256 of a small record file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def print_report(side: dict, d: dict, s: dict, lines: dict, spread: dict, guesses: dict | None, no_guesses: str = "not given (second_round_guesses.csv holds no number)") -> None:
    """The lines of the rule's report for the twelve outcomes of one side. no_guesses is printed where guesses is None."""
    rows = sorted(side)
    print("row | outcome | unit | units of this side: lever group, control group | training difference d | training standard error s | difference of this side D | its standard error, 2000 redraws of this side's units | 95 percent range | D in its own standard errors | D in spreads between people")
    for row in rows:
        r, o = side[row], outcome_report(side[row]["difference"], side[row]["se"], d[row], s[row], spread[row], lines[row])
        print(row, "|", r["label"], "|", tr.UNIT[row], "|", r["units"][0], r["units"][1], "|", f(d[row]), "|", f(s[row]), "|", f(r["difference"]), "|", f(r["se"]), "|", f(o["low"]), "to", f(o["high"]), "|", f(o["in standard errors"], 2), "|", f(o["in spreads"], 4))
    print("row | outcome | score of no effect | score of effect | gap | chance, if no effect, of a difference at least this far from zero, percent | difference line | beyond the difference line | chance, if no effect, of a gap at least this large, percent | gap line | gap at or above the gap line | clear result: both lines crossed")
    for row in rows:
        r, o = side[row], outcome_report(side[row]["difference"], side[row]["se"], d[row], s[row], spread[row], lines[row])
        print(row, "|", r["label"], "|", f(o["score no effect"], 4), "|", f(o["score effect"], 4), "|", f(o["gap"], 4), "|", f(100 * o["chance difference"]), "|", f(lines[row]["difference"]), "|", "yes" if o["beyond difference line"] else "no",
              "|", f(100 * o["chance gap"]), "|", f(lines[row]["gap"], 4), "|", "yes" if o["gap at or above line"] else "no", "|", "yes" if o["clear"] else "no")
    excluded = [(row, item) for row in rows for item in side[row]["excluded"]]
    print("household sizes left out by the student's decision of entry 138 (three names on the lottery list) |", len(excluded))
    for row, item in excluded:
        print("left out by decision | row", row, "|", side[row]["label"], "| household size", item["size"], "| households there: lever group, control group |", item["units"][0], item["units"][1])
    left = [(row, item) for row in rows for item in side[row]["left out"]]
    print("further household sizes left out because one study group holds no unit or no weight there |", len(left))
    for row, item in left:
        print("left out | row", row, "|", side[row]["label"], "| household size", item["size"], "| units there: lever group, control group |", item["units"][0], item["units"][1])
    if guesses is None:
        print("second round of guesses |", no_guesses)
    else:
        print("row | outcome | the student's centre | the student's spread | score of the student's curve minus score of no effect | minus score of effect")
        for row in rows:
            centre, sp = guesses[row]
            D = side[row]["difference"]
            print(row, "|", side[row]["label"], "|", f(centre), "|", f(sp), "|", f(sr.guess_score_gap(D, centre, sp, d[row], s[row], "no effect"), 4), "|", f(sr.guess_score_gap(D, centre, sp, d[row], s[row], "effect"), 4))


def rehearsal() -> int:
    saved = dc.reference()
    spread = spreads_between_people()
    print("=== 1 rehearsal: the program's calculation on the whole training copies, with the project's own seeds, against reference_results.csv")
    whole = side_results(hd.load_training, None)
    print("row | outcome | difference | standard error | both equal reference_results.csv to 6 decimals | household sizes left out by the student's decision | further household sizes left out")
    equal = True
    for row in sorted(whole):
        same = round(whole[row]["difference"], 6) == round(saved[row][0], 6) and round(whole[row]["se"], 6) == round(saved[row][1], 6)
        equal = equal and same and not whole[row]["left out"]
        print(row, "|", whole[row]["label"], "|", f(whole[row]["difference"]), "|", f(whole[row]["se"]), "|", same, "|", len(whole[row]["excluded"]), "|", len(whole[row]["left out"]))

    print("=== 2 rehearsal with an inner split of the training copies. NOT RESULTS OF THE PROJECT: d and s come from four fifths of the training copy, D from the remaining fifth")
    masks = inner_masks(INNER_PURPOSE)
    print("file | rows of the training copy | rows in the inner test part")
    for (dataset, name), m in masks.items():
        print(dataset + "/" + name, "|", len(m), "|", int(m.sum()))
    train = side_results(part_loader(masks, False), "rehearsal, inner training part")
    test = side_results(part_loader(masks, True), "rehearsal, inner test part")
    d, s = {row: train[row]["difference"] for row in train}, {row: train[row]["se"] for row in train}
    print("inner training part | household sizes left out by the student's decision |", sum(len(train[row]["excluded"]) for row in train), "| further household sizes left out |", sum(len(train[row]["left out"]) for row in train))
    for row in sorted(train):
        for item in train[row]["left out"]:
            print("left out of the inner training part | row", row, "| household size", item["size"], "| units there: lever group, control group |", item["units"][0], item["units"][1])
    lines = {row: lines_for(d[row], s[row]) for row in train}
    print_report(test, d, s, lines, spread, None, "not read in the rehearsal")   # the student's guesses are for the test copies, not for parts of the training copies
    return 0 if equal else 1


def test_run() -> int:
    opened = set(hd.opening_log().dataset)
    closed = locked(DATASETS, opened)
    for name in DATASETS:
        print("state |", name, "|", "locked" if name in closed else "opened")
    if closed:
        print("not run | no test copy was read | opening a test set is the student's decision, made with \"Data pipeline/open_test_set.py\"")
        return 2
    saved = dc.reference()
    with open(LINES, encoding="utf-8", newline="") as fh:
        stored = {int(line["row"]): line for line in csv.DictReader(fh)}
    d, s = {row: saved[row][0] for row in saved}, {row: saved[row][1] for row in saved}
    lines = {row: lines_for(d[row], s[row]) for row in saved}
    for row in sorted(saved):
        if round(lines[row]["difference"], 6) != round(float(stored[row]["line_test_difference"]), 6) or round(lines[row]["gap"], 6) != round(float(stored[row]["gap_line"]), 6):
            print("stopped | the lines of thresholds.csv differ from the formulas for row", row, "| no test copy was read")
            return 1
    try:
        guesses = read_guesses(GUESSES)   # before any test copy is read: a faulty guesses file stops the run here
    except (ValueError, KeyError) as error:
        print("stopped | the guesses file cannot be used:", error, "| no test copy was read")
        return 1
    print("record files | reference_results.csv sha256", sha256(REFERENCE), "| thresholds.csv sha256", sha256(LINES), "| second_round_guesses.csv sha256", sha256(GUESSES))
    for _, line in hd.opening_log().iterrows():
        print("opening logged |", line.opened_at, "|", line.dataset, "|", line.reason)
    print("=== the accepted rule on the test copies")
    print_report(side_results(hd.load_test, "test copies"), d, s, lines, spreads_between_people(), guesses)
    return 0


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Apply the accepted test rule. Without --side test only training copies are read.")
    ap.add_argument("--side", choices=("rehearsal", "test"), default="rehearsal")
    a = ap.parse_args(argv)
    return test_run() if a.side == "test" else rehearsal()


if __name__ == "__main__":
    sys.exit(main())

"""The two group summaries behind each difference, on the training copies and on the test copies (2026-11-23).

Ordered by the student (decision record, entries 196 and 198). The student asked to see the difference between the
two groups on both copies in the same columns; asked "Also calculate each group's own level on the test copies?",
the student answered "Yes, calculate". Until then the programs of the test side had saved, for each outcome, the
difference D and its standard error, and not the two numbers that are subtracted.

    python -I -B group_summaries.py                the training copies (this is what the replication check runs; no
                                                   test copy is read)
    python -I -B group_summaries.py --side test    the test copies. It stops, without reading them, while a test set
                                                   of the two studies is locked. The central script runs it in its
                                                   segment "final-test".

It sets no rule, no line and no result. The numbers are the parts of differences that are already reported: the
training differences of "22 Replication check/reference_results.csv" and the test differences that
"28 Program for the test rule" printed. No standard error is calculated and nothing is redrawn, so no random number
is used.

What is printed for each of the twelve outcomes, on the rows of the side. The comparisons are those of
adopted_jobs.jobs with the loader of the side, and household sizes are left out exactly as the program of the test
rule leaves them out (apply_test_rule.usable), so the rows are the rows behind the reported difference.
    part 1, the same columns for every outcome:
        summary of the lever group, summary of the control group, lever group minus control group, the adjustment
        for the earlier value (0 where the adopted version has none), and the difference = lever minus control +
        adjustment. "Summary" is
            rows 1 and 2     the average of the group;
            rows 3 to 6      the later average of the group (row 3: weighted by months of coverage);
            rows 7 to 12     the level of the group: its weighted average per household size, combined by the
                             household sizes' shares of the summed weights of both groups.
        These are the numbers of which_group.cell_numbers and which_group.line_numbers ("26 Which group gives which
        number"), which the student asked for on the training copies in entry 130.
    part 2, rows 3 to 6: the earlier average of each group and the one slope fitted inside both groups, from which
        the adjustment comes: adjustment = - slope x (lever group's earlier average - control group's).
    part 3, rows 7 to 12: the household sizes used and their shares of the summed weights of both groups.
    Then the household sizes left out, as the program of the test rule prints them.

Two checks are printed with every line of part 1, and the exit status is 1 if one of them fails:
    (a) the difference rebuilt from the group numbers equals the difference that the adopted calculation
        (adopted_jobs.difference) gives on the same rows, within TOLERANCE;
    (b) that difference equals a number saved earlier. Training copies: reference_results.csv, to 6 decimals. Test
        copies: the difference D in the saved output of the test side of "28 Program for the test rule", to the 3
        decimals printed there. Where that saved output does not exist, the line says so and nothing fails.

Reads the training copies of the Illinois and Oregon studies through health_data; the test copies only with
"--side test" and only after both openings are logged. Prints counts and averages over groups; no row and no value
of a single person. Memory: a comparison holds a few arrays of at most some ten thousand numbers; a table is at most
59,937 rows x 22 columns.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "28 Program for the test rule"))
sys.path.insert(0, str(HERE.parent / "26 Which group gives which number"))
import apply_test_rule as atr   # also puts the pipeline folder and the method folders on the import path
import which_group as wg

import adopted_jobs as aj
import description_check as dc
import health_data as hd
import test_rule_without_categories as tr

TOLERANCE = 1e-9            # the rebuilt difference and the adopted calculation count as equal if they lie closer than this, in units of the larger of 1 and the difference
SAVED_RULE_OUTPUT = HERE.parent / "28 Program for the test rule" / "apply_test_rule test side output.txt"
RULE_HEADING = "row | outcome | unit | units of this side"   # the heading of the table of that saved output which holds the difference D
MAX_SAVED_BYTES = 1_000_000  # a saved output of the test rule holds a few thousand bytes; a larger file is not read


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def summaries(job: dict) -> dict:
    """The group numbers behind one comparison, in one form for all twelve outcomes. Pure.

    job as adopted_jobs.jobs gives it: kind "cells" (rows 1, 2 and 7 to 12) or kind "groups" (rows 3 to 6).
    Returns "lever" and "control", the summary of each group; "plain" = lever - control; "adjustment", which is 0.0
    where the adopted version has none; "difference" = plain + adjustment; "earlier" (lever, control) and "slope"
    for kind "groups", else None; "shares" of the cells for kind "cells", else None.
    """
    if job["kind"] == "cells":
        n = wg.cell_numbers(job["data"])
        return {"lever": n["lever"], "control": n["control"], "plain": n["lever"] - n["control"], "adjustment": 0.0, "difference": n["difference"],
                "earlier": None, "slope": None, "shares": n["shares"]}
    if job["kind"] == "groups":
        n = wg.line_numbers(job["data"])
        return {"lever": n["later"][0], "control": n["later"][1], "plain": n["plain"], "adjustment": n["adjustment"], "difference": n["difference"],
                "earlier": n["earlier"], "slope": n["slope"], "shares": None}
    raise ValueError("kind is cells or groups")


def summarise(jobs: list) -> dict:
    """{row: label, kind, units, sizes, left out, excluded, numbers, adopted} for a list of comparisons. Pure.

    jobs as adopted_jobs.jobs gives them. Household sizes that lack one of the two study groups are left out as the
    program of the test rule leaves them out (apply_test_rule.usable); "sizes" names the sizes that stay, or is None
    where the comparison has no household sizes. "numbers" are the group numbers of summaries(); "adopted" is the
    difference that the adopted calculation gives on the same rows.
    """
    out = {}
    for job in jobs:
        j, left = atr.usable(job, job["sizes"])
        gone = {item["size"] for item in left}
        sizes = None if job["sizes"] is None else [size for size in job["sizes"] if size not in gone]
        out[job["row"]] = {"label": job["label"], "kind": j["kind"], "units": j["units"], "sizes": sizes, "left out": left, "excluded": job["excluded"],
                           "numbers": summaries(j), "adopted": aj.difference(j)}
    return out


def close(a: float, b: float, tolerance: float = TOLERANCE) -> bool:
    """True if two numbers lie closer than the tolerance, in units of the larger of 1 and their sizes. Pure."""
    return abs(a - b) <= tolerance * max(1.0, abs(a), abs(b))


def printed_differences(path: Path) -> dict | None:
    """{row: the difference D as printed, a text with 3 decimals} from a saved output of the test rule; None if the file does not exist.

    The lines are those under the heading that begins with RULE_HEADING, up to the next heading. Refused if the file
    is larger than MAX_SAVED_BYTES or if the table does not hold the rows 1 to 12.
    """
    if not path.is_file():
        return None
    if path.stat().st_size > MAX_SAVED_BYTES:
        raise ValueError("the saved output of the test rule is larger than expected")
    out, inside = {}, False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(RULE_HEADING):
            inside = True
            continue
        if line.startswith("row | ") or line.startswith("==="):
            inside = False
            continue
        parts = line.split(" | ")
        if inside and parts[0].isdigit():
            out[int(parts[0])] = parts[6]
    if sorted(out) != list(range(1, 13)):
        raise ValueError("the saved output of the test rule does not hold the differences of the rows 1 to 12")
    return out


def checks(side: dict, saved: dict | None, saved_is_text: bool) -> dict:
    """{row: (rebuilt equals adopted, adopted equals saved or None)} for the rows of a side. Pure.

    saved: {row: number} compared after rounding to 6 decimals, or, with saved_is_text, {row: text with 3 decimals}
    compared with the adopted difference printed with 3 decimals. None: there is nothing to compare with.
    """
    out = {}
    for row, r in side.items():
        rebuilt = close(r["numbers"]["difference"], r["adopted"]) and close(r["numbers"]["plain"] + r["numbers"]["adjustment"], r["numbers"]["difference"])
        if saved is None:
            as_saved = None
        elif saved_is_text:
            as_saved = f(r["adopted"]) == saved[row]
        else:
            as_saved = round(r["adopted"], 6) == round(saved[row], 6)
        out[row] = (rebuilt, as_saved)
    return out


def report_lines(side: dict, verdicts: dict, saved_name: str) -> list:
    """The printed lines of one side: part 1 for all outcomes, part 2 for the adjusted ones, part 3 for those with household sizes, then what was left out. Pure."""
    rows = sorted(side)
    lines = ["row | outcome | unit | units of this side: lever group, control group | summary of the lever group | summary of the control group | lever group minus control group | adjustment for the earlier value (0 where the adopted version has none) | difference = lever minus control + adjustment | rebuilt from the group numbers, equal to the adopted calculation on these rows | equal to " + saved_name]
    for row in rows:
        r, n = side[row], side[row]["numbers"]
        rebuilt, as_saved = verdicts[row]
        lines.append(" | ".join([str(row), r["label"], tr.UNIT[row], f"{r['units'][0]} {r['units'][1]}", f(n["lever"]), f(n["control"]), f(n["plain"]), f(n["adjustment"]), f(n["difference"]),
                                 str(rebuilt), "nothing to compare with" if as_saved is None else str(as_saved)]))
    lines.append("row | outcome | earlier average of the lever group | earlier average of the control group | slope fitted inside both groups | adjustment = - slope x (lever group's earlier average - control group's)")
    for row in rows:
        n = side[row]["numbers"]
        if n["earlier"] is not None:
            lines.append(" | ".join([str(row), side[row]["label"], f(n["earlier"][0]), f(n["earlier"][1]), f(n["slope"], 4), f(n["adjustment"])]))
    lines.append("row | outcome | household sizes used (names on the lottery list) and their shares of the summed weights of both groups, percent")
    for row in rows:
        r = side[row]
        if r["sizes"] is not None:
            lines.append(" | ".join([str(row), r["label"], " ".join(f"{size}: {f(100 * share, 2)}" for size, share in zip(r["sizes"], r["numbers"]["shares"]))]))
    excluded = [(row, item) for row in rows for item in side[row]["excluded"]]
    lines.append(f"household sizes left out by the student's decision of entry 138 (three names on the lottery list) | {len(excluded)}")
    for row, item in excluded:
        lines.append(f"left out by decision | row {row} | {side[row]['label']} | household size {item['size']} | households there: lever group, control group | {item['units'][0]} {item['units'][1]}")
    left = [(row, item) for row in rows for item in side[row]["left out"]]
    lines.append(f"further household sizes left out because one study group holds no unit or no weight there | {len(left)}")
    for row, item in left:
        lines.append(f"left out | row {row} | {side[row]['label']} | household size {item['size']} | units there: lever group, control group | {item['units'][0]} {item['units'][1]}")
    return lines


def finish(verdicts: dict) -> int:
    """Print the count of the checks and give the exit status: 1 if a check failed."""
    rebuilt = sum(bool(a) for a, _ in verdicts.values())
    compared = [b for _, b in verdicts.values() if b is not None]
    print(f"checks | outcomes={len(verdicts)} | rebuilt difference equal to the adopted calculation={rebuilt} | compared with a saved number={len(compared)} equal={sum(compared)}")
    return 0 if rebuilt == len(verdicts) and all(compared) else 1


def training_run() -> int:
    print("=== the two group summaries behind each difference, on the training copies")
    side = summarise(aj.jobs(hd.load_training))
    verdicts = checks(side, {row: value[0] for row, value in dc.reference().items()}, False)
    for line in report_lines(side, verdicts, "reference_results.csv to 6 decimals"):
        print(line)
    return finish(verdicts)


def test_run() -> int:
    opened = set(hd.opening_log().dataset)
    closed = atr.locked(atr.DATASETS, opened)
    for name in atr.DATASETS:
        print("state |", name, "|", "locked" if name in closed else "opened")
    if closed:
        print("not run | no test copy was read | opening a test set is the student's decision, made with \"Data pipeline/open_test_set.py\"")
        return 2
    try:
        saved = printed_differences(SAVED_RULE_OUTPUT)   # before any test copy is read: a saved output that cannot be used stops the run here
    except ValueError as error:
        print("stopped |", error, "| no test copy was read")
        return 1
    print("=== the two group summaries behind each difference, on the test copies")
    side = summarise(aj.jobs(hd.load_test))
    verdicts = checks(side, saved, True)
    for line in report_lines(side, verdicts, "the difference D in the saved output of the test side of folder 28, to 3 decimals"):
        print(line)
    return finish(verdicts)


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="The two group summaries behind each difference. Without --side test only training copies are read.")
    ap.add_argument("--side", choices=("training", "test"), default="training")
    a = ap.parse_args(argv)
    return test_run() if a.side == "test" else training_run()


if __name__ == "__main__":
    sys.exit(main())

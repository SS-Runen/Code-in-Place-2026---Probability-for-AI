"""Tests of group_summaries.py: its functions on made-up numbers, each against a calculation by hand or a second way (2026-11-23).

No data file is read: no training copy and no test copy. The numbers are made up for the tests. Where a test needs the
loader, the log of openings or the list of comparisons, a made-up one stands in its place for the length of the test
and the real one is put back. Two tests write small made-up files into a temporary folder outside the project.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import group_summaries as gs   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd

import adopted_jobs as aj
import chance_check as cc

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


def printed(call) -> tuple:
    """(what the call returns, the lines it prints)."""
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        value = call()
    return value, text.getvalue().splitlines()


def cells_job(row: int, cells: list, sizes: list | None) -> dict:
    """A made-up comparison of kind "cells", with the fields that group_summaries uses."""
    return {"row": row, "label": f"made-up outcome {row}", "kind": "cells", "data": cells, "sizes": sizes, "excluded": [],
            "units": (sum(len(c[0]) for c in cells), sum(len(c[2]) for c in cells))}


def groups_job(row: int, groups: dict) -> dict:
    """A made-up comparison of kind "groups", with the fields that group_summaries uses."""
    return {"row": row, "label": f"made-up outcome {row}", "kind": "groups", "data": groups, "sizes": None, "excluded": [], "units": (len(groups[1][0]), len(groups[0][0]))}


# made-up numbers. A cell is (S1, W1, S0, W0): per unit the sum of weight x value and the sum of weights, lever group then control group.
CELL_A = (np.array([2.0, 6.0, 10.0]), np.array([1.0, 1.0, 2.0]), np.array([3.0, 9.0]), np.array([1.0, 3.0]))        # lever average 18/4 = 4.5, control average 12/4 = 3.0, weights 4 + 4
CELL_B = (np.array([8.0, 4.0]), np.array([2.0, 2.0]), np.array([5.0, 1.0, 6.0]), np.array([1.0, 1.0, 2.0]))        # lever average 12/4 = 3.0, control average 12/4 = 3.0, weights 4 + 4
CELL_NO_CONTROL = (np.array([7.0]), np.array([1.0]), np.array([]), np.array([]))                                  # a household size that lacks the control group
LATER_1, EARLIER_1, WEIGHT_1 = np.array([5.0, 7.0, 9.0, 14.0, 8.0]), np.array([1.0, 2.0, 3.0, 5.0, 2.0]), np.array([1.0, 2.0, 1.0, 0.5, 1.0])
LATER_0, EARLIER_0, WEIGHT_0 = np.array([2.0, 6.0, 5.0, 9.0]), np.array([1.0, 3.0, 2.0, 5.0]), np.array([1.0, 1.0, 2.0, 1.0])
GROUPS = {1: (LATER_1, EARLIER_1, WEIGHT_1), 0: (LATER_0, EARLIER_0, WEIGHT_0)}

# G1
n = gs.summaries(cells_job(7, [CELL_A, CELL_B], [1, 2]))
# by hand: each cell holds half of the summed weights, so lever = 0.5 x 4.5 + 0.5 x 3.0 = 3.75 and control = 0.5 x 3.0 + 0.5 x 3.0 = 3.0
ok = (abs(n["lever"] - 3.75) < 1e-12 and abs(n["control"] - 3.0) < 1e-12 and abs(n["plain"] - 0.75) < 1e-12 and n["adjustment"] == 0.0 and abs(n["difference"] - 0.75) < 1e-12
      and abs(n["difference"] - float(cc.combined([CELL_A, CELL_B], None))) < 1e-12 and n["shares"] == [0.5, 0.5] and n["earlier"] is None and n["slope"] is None)
report(ok, "G1", "cells: the two group summaries, their difference and the shares equal a calculation by hand; the adjustment is 0; the difference equals the project's function",
       f"lever={n['lever']:.4f} control={n['control']:.4f} plain={n['plain']:.4f} adjustment={n['adjustment']} difference={n['difference']:.4f} shares={n['shares']}")

# G2
n = gs.summaries(groups_job(3, GROUPS))
# second way: weighted least squares of the later value on a constant, the lever and the earlier value; the lever's coefficient is the adjusted difference
y, x, w, g = np.concatenate([LATER_1, LATER_0]), np.concatenate([EARLIER_1, EARLIER_0]), np.concatenate([WEIGHT_1, WEIGHT_0]), np.concatenate([np.ones(5), np.zeros(4)])
root = np.sqrt(w)
coefficients = np.linalg.lstsq(np.column_stack([np.ones(9), g, x]) * root[:, None], y * root, rcond=None)[0]
later = (float(np.average(LATER_1, weights=WEIGHT_1)), float(np.average(LATER_0, weights=WEIGHT_0)))
earlier = (float(np.average(EARLIER_1, weights=WEIGHT_1)), float(np.average(EARLIER_0, weights=WEIGHT_0)))
ok = (abs(n["lever"] - later[0]) < 1e-12 and abs(n["control"] - later[1]) < 1e-12 and abs(n["plain"] - (later[0] - later[1])) < 1e-12
      and abs(n["earlier"][0] - earlier[0]) < 1e-12 and abs(n["earlier"][1] - earlier[1]) < 1e-12 and abs(n["slope"] - coefficients[2]) < 1e-9
      and abs(n["adjustment"] + coefficients[2] * (earlier[0] - earlier[1])) < 1e-9 and abs(n["difference"] - coefficients[1]) < 1e-9
      and abs(n["plain"] + n["adjustment"] - n["difference"]) < 1e-12 and abs(n["difference"] - aj.difference(groups_job(3, GROUPS))) < 1e-9 and n["shares"] is None)
report(ok, "G2", "groups: the later and earlier averages equal numpy's weighted averages; slope and difference equal the coefficients of a weighted least-squares fit; plain + adjustment = difference = the project's function",
       f"lever={n['lever']:.4f} control={n['control']:.4f} plain={n['plain']:.4f} slope={n['slope']:.4f} adjustment={n['adjustment']:.4f} difference={n['difference']:.4f} fit: lever={coefficients[1]:.4f} slope={coefficients[2]:.4f}")

# G3
values_1, values_0 = np.array([120.0, 130.0, 125.0, 141.0]), np.array([118.0, 122.0, 150.0])
n = gs.summaries(cells_job(1, [(values_1, np.ones(4), values_0, np.ones(3))], None))
ok = abs(n["lever"] - values_1.mean()) < 1e-12 and abs(n["control"] - values_0.mean()) < 1e-12 and abs(n["difference"] - (values_1.mean() - values_0.mean())) < 1e-12 and n["shares"] == [1.0]
report(ok, "G3", "one cell with weight 1 per unit (the form of rows 1 and 2): the summaries are the plain averages", f"lever={n['lever']:.4f} control={n['control']:.4f} difference={n['difference']:.4f}")

# G4
side = gs.summarise([cells_job(7, [CELL_A, CELL_NO_CONTROL, CELL_B], [1, 2, 4]), groups_job(3, GROUPS), cells_job(1, [CELL_A], None)])
whole = gs.summaries(cells_job(7, [CELL_A, CELL_B], [1, 4]))
ok = (sorted(side) == [1, 3, 7] and side[7]["sizes"] == [1, 4] and side[7]["left out"] == [{"size": 2, "units": (1, 0)}] and side[7]["units"] == (5, 5)
      and side[7]["numbers"] == whole and abs(side[7]["adopted"] - 0.75) < 1e-12 and side[3]["sizes"] is None and side[3]["left out"] == [] and side[3]["units"] == (5, 4)
      and abs(side[3]["adopted"] - side[3]["numbers"]["difference"]) < 1e-9 and side[1]["sizes"] is None and side[1]["kind"] == "cells" and side[3]["kind"] == "groups")
report(ok, "G4", "summarise: a household size that lacks one study group is left out and named, the sizes that stay and the units are those of the cells that stay, and the numbers are those of the cells that stay",
       f"rows={sorted(side)} sizes of row 7={side[7]['sizes']} left out={side[7]['left out']} units of row 7={side[7]['units']} adopted difference of row 7={side[7]['adopted']:.4f}")

# G5
exact = gs.checks(side, {1: side[1]["adopted"], 3: side[3]["adopted"] + 0.0000004, 7: side[7]["adopted"] + 0.000002}, False)
as_text = gs.checks(side, {1: gs.f(side[1]["adopted"]), 3: gs.f(side[3]["adopted"] + 0.001), 7: gs.f(side[7]["adopted"])}, True)
nothing = gs.checks(side, None, False)
broken = {row: dict(r, numbers=dict(r["numbers"])) for row, r in side.items()}
broken[3]["numbers"]["adjustment"] += 0.01       # plain + adjustment no longer gives the difference
broken[7]["numbers"]["difference"] += 0.01       # the rebuilt difference no longer equals the adopted calculation
wrong = gs.checks(broken, None, False)
ok = (exact == {1: (True, True), 3: (True, True), 7: (True, False)} and as_text == {1: (True, True), 3: (True, False), 7: (True, True)}
      and nothing == {1: (True, None), 3: (True, None), 7: (True, None)} and wrong == {1: (True, None), 3: (False, None), 7: (False, None)})
report(ok, "G5", "checks: a saved number counts as equal when it agrees to 6 decimals, a saved text when it agrees to 3; nothing to compare with gives no verdict; a rebuilt difference that is off by 0.01, or a sum of plain and adjustment that is off, is noticed",
       f"numbers={exact} text={as_text} nothing={nothing} broken={wrong}")

# G6
lines = gs.report_lines(side, exact, "a made-up record")
first = lines[1].split(" | ")
n1 = side[1]["numbers"]
part_2, part_3 = lines.index(next(line for line in lines if line.startswith("row | outcome | earlier average"))), lines.index(next(line for line in lines if line.startswith("row | outcome | household sizes used")))
other_verdicts = [line.split(" | ")[-2:] for line in gs.report_lines(side, {1: (False, None), 3: (True, True), 7: (False, False)}, "a made-up record")[1:4]]
ok = (other_verdicts == [["False", "nothing to compare with"], ["True", "True"], ["False", "False"]] and lines[0].startswith("row | outcome | unit | units of this side: lever group, control group | summary of the lever group | summary of the control group | lever group minus control group | adjustment") and lines[0].endswith("| equal to a made-up record")
      and len(lines[0].split(" | ")) == 11 and all(len(line.split(" | ")) == 11 for line in lines[1:4]) and [line.split(" | ")[0] for line in lines[1:4]] == ["1", "3", "7"]
      and first == ["1", "made-up outcome 1", "mm Hg", "3 2", gs.f(n1["lever"]), gs.f(n1["control"]), gs.f(n1["plain"]), "0.000", gs.f(n1["difference"]), "True", "True"]
      and lines[3].split(" | ")[-2:] == ["True", "False"] and (part_2, part_3) == (4, 6) and lines[5].split(" | ")[0] == "3" and len(lines[5].split(" | ")) == 6
      and lines[7] == "7 | made-up outcome 7 | 1: 50.00 4: 50.00" and lines[8].endswith("| 0") and lines[9].endswith("| 1") and lines[10] == "left out | row 7 | made-up outcome 7 | household size 2 | units there: lever group, control group | 1 0" and len(lines) == 11)
report(ok, "G6", "report_lines: one line with the same eleven fields for every outcome, the earlier averages only for the adjusted outcome, the household sizes only for the outcome that has them, the size that was left out is named, and both verdicts are printed as they were given",
       f"lines={len(lines)} fields per line of part 1={sorted({len(line.split(' | ')) for line in lines[0:4]})} part 2 at line {part_2 + 1}, part 3 at line {part_3 + 1} last line={lines[-1]!r} verdicts of a second set={other_verdicts}")

# G7
with tempfile.TemporaryDirectory() as scratch:
    folder = Path(scratch)
    table = [gs.RULE_HEADING + ": lever group, control group | training difference d | training standard error s | difference of this side D | more"]
    table += [f"{row} | made-up outcome {row} | unit | 10 9 | 0.100 | 0.200 | {row}.{row:03d} | 0.300" for row in range(1, 13)]
    table += ["row | outcome | score of no effect", "1 | made-up outcome 1 | a | b | c | d | NOT A DIFFERENCE | e", "=== another part", "2 | made-up outcome 2 | a | b | c | d | NOT A DIFFERENCE | e"]
    (folder / "whole.txt").write_text("state | made up\n" + "\n".join(table) + "\n", encoding="utf-8")
    (folder / "short.txt").write_text("\n".join(table[:12]) + "\n", encoding="utf-8")   # the heading and the rows 1 to 11
    found = gs.printed_differences(folder / "whole.txt")
    short_refused = refuses(lambda: gs.printed_differences(folder / "short.txt"))
    absent = gs.printed_differences(folder / "no such file.txt")
    saved_limit, gs.MAX_SAVED_BYTES = gs.MAX_SAVED_BYTES, 100
    try:
        large_refused = refuses(lambda: gs.printed_differences(folder / "whole.txt"))
    finally:
        gs.MAX_SAVED_BYTES = saved_limit
ok = found == {row: f"{row}.{row:03d}" for row in range(1, 13)} and short_refused and absent is None and large_refused
report(ok, "G7", "printed_differences: the twelve differences are read from the table under its heading and from no other table; a table without row 12 and a file beyond the size limit are refused; an absent file gives None",
       f"rows found={len(found)} row 8={found[8]!r} short table refused={short_refused} absent file={absent} file beyond the limit refused={large_refused}")

# G8
calls = []
saved_objects = (gs.hd.opening_log, gs.hd.load_test, gs.hd.load_training, gs.aj.jobs, gs.SAVED_RULE_OUTPUT, gs.dc.reference)
try:
    gs.hd.load_test = lambda dataset, name: calls.append(("test copy read", dataset, name))
    gs.hd.load_training = lambda dataset, name: calls.append(("training copy read", dataset, name))
    gs.aj.jobs = lambda load: (calls.append(("jobs asked with the loader of the test copies" if load is gs.hd.load_test else "jobs asked with the loader of the training copies" if load is gs.hd.load_training else "jobs asked with another loader",)),
                               [cells_job(7, [CELL_A, CELL_B], [1, 2]), groups_job(3, GROUPS), cells_job(1, [CELL_A], None)])[1]
    gs.hd.opening_log = lambda: pd.DataFrame({"dataset": [gs.atr.ILL]})
    status_locked, lines_locked = printed(lambda: gs.main(["--side", "test"]))
    calls_locked = list(calls)
    gs.hd.opening_log = lambda: pd.DataFrame({"dataset": []})
    status_none, lines_none = printed(lambda: gs.main(["--side", "test"]))
    calls_none = list(calls)
    with tempfile.TemporaryDirectory() as scratch:
        gs.hd.opening_log = lambda: pd.DataFrame({"dataset": [gs.atr.ORE, gs.atr.ILL]})
        gs.SAVED_RULE_OUTPUT = Path(scratch) / "bad.txt"
        gs.SAVED_RULE_OUTPUT.write_text(gs.RULE_HEADING + "\n1 | a | b | c | d | e | 1.000\n", encoding="utf-8")
        status_bad, lines_bad = printed(lambda: gs.main(["--side", "test"]))
        calls_bad = list(calls)
        gs.SAVED_RULE_OUTPUT = Path(scratch) / "absent.txt"
        status_open, lines_open = printed(lambda: gs.main(["--side", "test"]))
        calls_open = list(calls)
    del calls[:]
    made_up_side = gs.summarise(gs.aj.jobs(None))
    del calls[:]
    gs.dc.reference = lambda: {row: (r["adopted"], 1.0) for row, r in made_up_side.items()}
    status_training, lines_training = printed(lambda: gs.main([]))
    calls_training = list(calls)
finally:
    gs.hd.opening_log, gs.hd.load_test, gs.hd.load_training, gs.aj.jobs, gs.SAVED_RULE_OUTPUT, gs.dc.reference = saved_objects
ok = (status_locked == 2 and calls_locked == [] and lines_locked[:2] == [f"state | {gs.atr.ILL} | opened", f"state | {gs.atr.ORE} | locked"] and lines_locked[2].startswith("not run | no test copy was read") and len(lines_locked) == 3
      and status_none == 2 and calls_none == [] and lines_none[:2] == [f"state | {gs.atr.ILL} | locked", f"state | {gs.atr.ORE} | locked"]
      and status_bad == 1 and calls_bad == [] and lines_bad[-1].startswith("stopped |") and lines_bad[-1].endswith("| no test copy was read")
      and status_open == 0 and calls_open == [("jobs asked with the loader of the test copies",)] and lines_open[2] == "=== the two group summaries behind each difference, on the test copies"
      and all(line.endswith("| True | nothing to compare with") for line in lines_open[4:7]) and lines_open[-1] == "checks | outcomes=3 | rebuilt difference equal to the adopted calculation=3 | compared with a saved number=0 equal=0"
      and status_training == 0 and calls_training == [("jobs asked with the loader of the training copies",)] and lines_training[0] == "=== the two group summaries behind each difference, on the training copies"
      and lines_training[-1] == "checks | outcomes=3 | rebuilt difference equal to the adopted calculation=3 | compared with a saved number=3 equal=3")
report(ok, "G8", "the run on the test copies stops with status 2 and asks for no comparison and no copy while one or both test sets are locked; it stops with status 1, again before any copy is asked for, when the saved output of the rule cannot be used; once both are opened it takes its comparisons with the loader of the test copies, and the run without an argument with the loader of the training copies (made-up log, made-up comparisons)",
       f"one locked: status={status_locked} calls={len(calls_locked)} | both locked: status={status_none} calls={len(calls_none)} | unusable saved output: status={status_bad} calls={len(calls_bad)} | both opened: status={status_open} calls={calls_open} | training: status={status_training} calls={calls_training}")

# G9
all_right, _ = printed(lambda: gs.finish({1: (True, True), 2: (True, None)}))
not_rebuilt, _ = printed(lambda: gs.finish({1: (False, True), 2: (True, True)}))
not_as_saved, counted = printed(lambda: gs.finish({1: (True, False), 2: (True, True), 3: (True, None)}))
ok = (all_right, not_rebuilt, not_as_saved) == (0, 1, 1) and counted == ["checks | outcomes=3 | rebuilt difference equal to the adopted calculation=3 | compared with a saved number=2 equal=1"]
report(ok, "G9", "finish: exit status 0 when every check holds and an outcome without a saved number does not count against it; 1 when a rebuilt difference or a saved number does not agree; the counts are printed", f"status={all_right}, {not_rebuilt}, {not_as_saved} line={counted[0]!r}")

# G10
ok = (refuses(lambda: gs.summaries({"kind": "something else", "data": None})) and gs.close(1.0, 1.0 + 5e-10) and not gs.close(1.0, 1.0 + 5e-9) and gs.close(1000.0, 1000.0 + 5e-7) and not gs.close(1000.0, 1000.0 + 5e-6)
      and gs.close(0.0, 5e-10) and not gs.close(0.0, 5e-9) and gs.f(-0.5225) == "-0.522" and gs.f(1.23456, 4) == "1.2346")
report(ok, "G10", "a comparison of another kind is refused; two numbers count as equal within one part in a thousand million of the larger of 1 and their size, and not beyond; numbers are printed with a fixed count of decimals",
       f"refused={refuses(lambda: gs.summaries({'kind': 'something else', 'data': None}))} close at 1: {gs.close(1.0, 1.0 + 5e-10)}, {gs.close(1.0, 1.0 + 5e-9)} close at 1000: {gs.close(1000.0, 1000.0 + 5e-7)}, {gs.close(1000.0, 1000.0 + 5e-6)}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)

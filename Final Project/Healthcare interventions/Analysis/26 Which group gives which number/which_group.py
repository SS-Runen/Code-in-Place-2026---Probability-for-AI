"""Which study group gives which number of a comparison and of its standard error (2026-11-20).

Asked by the student (decision record, entry 130): "Why is the redraw done per sample group instead of being based
on the control group only? What story or distribution parameters and numbers are taken from which group?" This
script answers with numbers from the training copies. It sets no rule and changes no result. Training copies only,
through health_data; no test copy is read.

Parts:
    1. The numbers behind each difference, by the group they come from.
           rows 1 and 2    the average of each group.
           rows 3 to 6     the later and the earlier average of each group, and the one slope that is fitted
                           inside both groups (guide, section 3.2).
           rows 7 to 12    the level of each group: its weighted averages per household size, combined by the
                           household sizes' shares of the summed weights of both groups (guide, section 3.3).
                           Households with three names on the list are left out (student, entry 138).
       The difference rebuilt from these numbers is compared with reference_results.csv.
    2. The standard error, split by group. PART_REDRAWS redraws per outcome, three times:
           "lever group redrawn"     only the lever group is redrawn, from its own units; the control group stays
                                     as it is
           "control group redrawn"   only the control group is redrawn, from its own units; the lever group stays
                                     as it is
           "both groups redrawn"     both are redrawn, each from its own units. This is the scripts' way (guide,
                                     section 3.4), here with PART_REDRAWS redraws and other random numbers than
                                     the reference results
       The spread of the first is the lever group's part of the standard error, the spread of the second the
       control group's part. If the two parts were separate, the square of the standard error would be the sum of
       their squares. The root of that sum is printed beside the spread of the third and beside the reference
       standard error. For rows 1 and 2 each part is also calculated by a formula without random numbers:
       spread of the group's values (denominator: number of values) / square root of the group's size.
    3. What the way "control group only" changes (folder 25; the student's description of entry 128 named the
       control group as the source of the redraws). The lever group's part is calculated once more, with the lever
       group's place filled by units drawn from the control group (as many as the lever group has) and the control
       group as it is. With the control group's own part of part 2 this gives, by the same sum of squares, the
       spread of the way "control group only". That spread is recalculated here with folder 25's function and
       seeds, so it is the number of folder 25.

Units are what the project's redraws draw: persons in Illinois, households inside each household size in Oregon.
Every redraw repeats the whole calculation of the adopted version (for rows 3 to 6 the slope is fitted again; for
rows 7 to 12 the shares of the household sizes are those of the redraw).
Seeded: a rerun gives the same numbers. Memory: redraws in batches of BATCH (Illinois) and OREGON_BATCH (Oregon), so
at most batch x (units of the largest group) index numbers are held at once.
Writes "Which group gives which number.md" beside this file (replacing the earlier one).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "25 Check of the description of the method"))
import description_check as dc   # also puts the pipeline folder and the method folders on the import path
import numpy as np

import adopted_jobs as aj
import chance_check as cc
import health_data as hd
import illinois_revisions as ir

PART_REDRAWS, BATCH, OREGON_BATCH = 20_000, 100, 50
LEVER, CONTROL = 1, 0   # the two places of a comparison: the lever group's and the control group's


def cell_numbers(cells: list) -> dict:
    """Rows 1, 2 and 7 to 12: what each group gives to the difference. Pure.

    cells as in chance_check: per cell (S1, W1, S0, W0), per unit the sum of weight x value and the sum of weights.
    Returns "shares": each cell's share of the summed weights of both groups; "lever" and "control": the level of
    each group, which is its weighted average per cell combined over the cells by those shares; and "difference",
    lever minus control, which is the difference chance_check.combined calculates.
    """
    weights = [float(w1.sum() + w0.sum()) for _, w1, _, w0 in cells]
    shares = [w / sum(weights) for w in weights]
    lever = sum(share * float(s1.sum() / w1.sum()) for share, (s1, w1, _, _) in zip(shares, cells))
    control = sum(share * float(s0.sum() / w0.sum()) for share, (_, _, s0, w0) in zip(shares, cells))
    return {"shares": shares, "lever": lever, "control": control, "difference": lever - control}


def line_numbers(groups: dict) -> dict:
    """Rows 3 to 6: what each group gives to the adjusted difference. Pure.

    groups as in illinois_revisions: {1: (later values, earlier values, weights), 0: (...)}.
    Returns "later" and "earlier": the weighted averages (lever group, control group); "slope": the one slope fitted
    inside both groups; "plain": the difference of the later averages; "adjustment": - slope x (difference of the
    earlier averages); "difference": plain + adjustment, which is the adjusted difference of illinois_revisions.
    """
    s = {g: ir.sums(*groups[g], None) for g in (LEVER, CONTROL)}
    later = tuple(float(s[g][2] / s[g][0]) for g in (LEVER, CONTROL))
    earlier = tuple(float(s[g][1] / s[g][0]) for g in (LEVER, CONTROL))
    sxy = sum(s[g][4] - s[g][1] * s[g][2] / s[g][0] for g in s)
    sxx = sum(s[g][3] - s[g][1] ** 2 / s[g][0] for g in s)
    slope = float(sxy / sxx)
    plain, adjustment = later[0] - later[1], -slope * (earlier[0] - earlier[1])
    return {"later": later, "earlier": earlier, "slope": slope, "plain": plain, "adjustment": adjustment, "difference": plain + adjustment}


def places(kind: str, data) -> list:
    """The numbers of units that the data hold in the lever group's and in the control group's place, one pair per cell. Pure."""
    if kind == "cells":
        return [(len(c[0]), len(c[2])) for c in data]
    if kind == "groups":
        return [(len(data[LEVER][0]), len(data[CONTROL][0]))]
    raise ValueError("kind is cells or groups")


def part_redraws(kind: str, data, sizes: list, redrawn: tuple, purpose: str, redraws: int, batch: int) -> np.ndarray:
    """redraws recalculated differences in which only the places named in redrawn are drawn with replacement.

    kind and data as in adopted_jobs.jobs(): "cells" with a list of cells, or "groups" with {1: ..., 0: ...}.
    sizes: one pair (lever, control) per cell, the number of units that stand in each place in every redraw.
    redrawn: the places that are drawn, a subset of (1, 0); 1 is the lever group's place, 0 the control group's.
    A place that is not drawn keeps its units as they are, so the data must hold exactly as many units there as
    its size. A place that is drawn takes its units, with replacement, from the units the data hold in that place.
    Fixed by the purpose text.
    """
    if redraws <= 0 or batch <= 0 or redraws % batch:
        raise ValueError("redraws must be a multiple of batch, both above zero")
    if not set(redrawn) <= {LEVER, CONTROL}:
        raise ValueError("redrawn names the places 1 (lever group) and 0 (control group) only")
    held = places(kind, data)
    if len(sizes) != len(held):
        raise ValueError("one pair of sizes per cell")
    for (m1, m0), (n1, n0) in zip(held, sizes):
        if min(m1, m0, n1, n0) <= 0:
            raise ValueError("every place needs at least one unit")
        if (LEVER not in redrawn and m1 != n1) or (CONTROL not in redrawn and m0 != n0):
            raise ValueError("a place that is not redrawn must hold exactly as many units as its size")
    rng = hd.analysis_rng(purpose)

    def positions(units: int, size: int, drawn: bool) -> np.ndarray:
        return rng.integers(0, units, size=(batch, size)) if drawn else np.broadcast_to(np.arange(size), (batch, size))

    out = []
    for _ in range(redraws // batch):
        if kind == "cells":
            idx = [(positions(m1, n1, LEVER in redrawn), positions(m0, n0, CONTROL in redrawn)) for (m1, m0), (n1, n0) in zip(held, sizes)]
            out.append(np.asarray(cc.combined(data, idx), dtype="float64"))
        else:
            (m1, m0), (n1, n0) = held[0], sizes[0]
            idx = {LEVER: positions(m1, n1, LEVER in redrawn), CONTROL: positions(m0, n0, CONTROL in redrawn)}
            out.append(np.asarray(ir.differences(data, idx)[1], dtype="float64"))
    return np.concatenate(out)


def root_of_squares(a: float, b: float) -> float:
    """Square root of (a squared + b squared): two separate parts of a spread, combined. Pure."""
    return math.sqrt(a * a + b * b)


def share_of_square(a: float, b: float) -> float:
    """a squared as a share of (a squared + b squared), between 0 and 1. Pure."""
    if a == 0 and b == 0:
        raise ValueError("both parts are zero")
    return a * a / (a * a + b * b)


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def main() -> None:
    jobs = {job["row"]: job for job in aj.jobs()}
    rows = sorted(jobs)
    label = {row: jobs[row]["label"] for row in rows}
    saved = dc.reference()
    numbers = {row: cell_numbers(jobs[row]["data"]) if jobs[row]["kind"] == "cells" else line_numbers(jobs[row]["data"]) for row in rows}
    same = {row: round(numbers[row]["difference"], 6) == round(saved[row][0], 6) for row in rows}

    print("=== 1 the numbers behind each difference, by the group they come from")
    print("rows 1 and 2 | row | outcome | lever group: persons, average | control group: persons, average | difference = lever average - control average | equal to reference_results.csv to 6 decimals")
    for row in (1, 2):
        n = numbers[row]
        print(row, "|", label[row], "|", jobs[row]["persons"][0], f(n["lever"]), "|", jobs[row]["persons"][1], f(n["control"]), "|", f(n["difference"]), "|", same[row])
    print("rows 3 to 6 | row | outcome | lever group: persons, later average, earlier average | control group: persons, later average, earlier average | from both groups: slope | plain difference of the later averages | adjustment = - slope x (difference of the earlier averages) | adjusted difference = plain + adjustment | equal to reference_results.csv to 6 decimals")
    for row in (3, 4, 5, 6):
        n = numbers[row]
        print(row, "|", label[row], "|", jobs[row]["persons"][0], f(n["later"][0]), f(n["earlier"][0]), "|", jobs[row]["persons"][1], f(n["later"][1]), f(n["earlier"][1]), "|", f(n["slope"], 4), "|", f(n["plain"]), "|", f(n["adjustment"]), "|", f(n["difference"]), "|", same[row])
    print("rows 7 to 12 | row | outcome | lever group: households, persons, level | control group: households, persons, level | from both groups: shares of the household sizes used in the summed weights (names on the list: percent) | difference = lever level - control level | equal to reference_results.csv to 6 decimals")
    for row in rows[6:]:
        n = numbers[row]
        print(row, "|", label[row], "|", jobs[row]["units"][0], jobs[row]["persons"][0], f(n["lever"]), "|", jobs[row]["units"][1], jobs[row]["persons"][1], f(n["control"]), "|", " ".join(f"{size}: {f(100 * s, 2)}" for size, s in zip(jobs[row]["sizes"], n["shares"])), "|", f(n["difference"]), "|", same[row])

    print("=== 2 the standard error, split by group:", PART_REDRAWS, "redraws each; only the lever group redrawn, only the control group redrawn, both redrawn (each from its own units)")
    print("row | outcome | units: lever group, control group | lever group redrawn: spread = the lever group's part | control group redrawn: spread = the control group's part | root of the sum of the two squares | both groups redrawn: spread | root as percent of that spread | reference standard error (2000 redraws) | share of the squared standard error from the lever group, percent | from the control group, percent")
    part = {}
    for row in rows:
        job, batch = jobs[row], BATCH if row <= 6 else OREGON_BATCH
        sizes = places(job["kind"], job["data"])
        for name, redrawn in (("lever", (LEVER,)), ("control", (CONTROL,)), ("both", (LEVER, CONTROL))):
            r = part_redraws(job["kind"], job["data"], sizes, redrawn, f"which group 2026-11-20, {name} redrawn from its own units, row {row}", PART_REDRAWS, batch)
            part[(row, name)] = float(r.std(ddof=1))
        p1, p0, both = part[(row, "lever")], part[(row, "control")], part[(row, "both")]
        root = root_of_squares(p1, p0)
        print(row, "|", label[row], "|", job["units"][0], job["units"][1], "|", f(p1), "|", f(p0), "|", f(root), "|", f(both), "|", f(100 * root / both, 1), "|", f(saved[row][1]), "|", f(100 * share_of_square(p1, p0), 1), "|", f(100 * share_of_square(p0, p1), 1))
    print("check by a formula, for the two plain differences (rows 1 and 2): spread of the group's values (denominator: number of values) / square root of the group's size")
    print("row | outcome | lever group: spread between persons, part by the formula, part by the redraws | control group: spread between persons, part by the formula, part by the redraws")
    spread_between = {}
    for row in (1, 2):
        s1, _, s0, _ = jobs[row]["data"][0]   # weight 1 per person, so these sums are the values themselves
        spread_between[row] = (float(s1.std(ddof=0)), float(s0.std(ddof=0)))
        print(row, "|", label[row], "|", f(spread_between[row][0]), f(spread_between[row][0] / math.sqrt(len(s1))), f(part[(row, "lever")]), "|", f(spread_between[row][1]), f(spread_between[row][1] / math.sqrt(len(s0))), f(part[(row, "control")]))

    print("=== 3 what the way control group only changes: the lever group's place filled by units drawn from the control group, the control group as it is;", PART_REDRAWS, "redraws")
    print("row | outcome | lever group's part from its own units | lever group's part from the control group's units | second as percent of first | control group's part | root of the squares of the second and of the control group's part | way control group only of folder 25: spread (" + str(dc.NULL_REDRAWS) + " redraws) | root as percent of that spread | both groups redrawn from their own units: spread")
    only = {}
    for row in rows:
        job, batch = jobs[row], BATCH if row <= 6 else OREGON_BATCH
        null = dc.null_source(job, "control group only")
        r = part_redraws(null["kind"], null["data"], null["sizes"], (LEVER,), f"which group 2026-11-20, lever group's place drawn from the control group's units, row {row}", PART_REDRAWS, batch)
        part[(row, "lever from control")] = float(r.std(ddof=1))
        only[row] = float(dc.null_redraws(null, f"description check 2026-11-20, control group only, row {row}", dc.NULL_REDRAWS, batch).std(ddof=1))
        p1, q1, p0 = part[(row, "lever")], part[(row, "lever from control")], part[(row, "control")]
        root = root_of_squares(q1, p0)
        print(row, "|", label[row], "|", f(p1), "|", f(q1), "|", f(100 * q1 / p1, 1), "|", f(p0), "|", f(root), "|", f(only[row]), "|", f(100 * root / only[row], 1), "|", f(part[(row, "both")]))
    print("check by a formula, for the two plain differences (rows 1 and 2): spread of the control group's values (denominator: number of values) / square root of the lever group's size")
    print("row | outcome | part by the formula | part by the redraws")
    for row in (1, 2):
        print(row, "|", label[row], "|", f(spread_between[row][1] / math.sqrt(jobs[row]["units"][0])), "|", f(part[(row, "lever from control")]))

    L = ["# Which group gives which number", "",
         "Made by `which_group.py` from the training copies, for the student's questions of entry 130 of the decision record. It sets no rule and changes no result. No test copy was read.", "",
         "**The numbers behind each difference.** Difference = lever group minus control group. \"Level\" (rows 7 to 12) is a group's weighted average per household size, combined by the household sizes' shares of the summed weights of both groups.", "",
         "| # | Outcome | From the lever group | From the control group | From both groups together | Difference |", "|---|---|---|---|---|---|"]
    for row in rows:
        n = numbers[row]
        if row <= 2:
            cells = (f"average {n['lever']:.2f}", f"average {n['control']:.2f}", "nothing")
        elif row <= 6:
            cells = (f"later average {n['later'][0]:.2f}, earlier average {n['earlier'][0]:.2f}", f"later average {n['later'][1]:.2f}, earlier average {n['earlier'][1]:.2f}", f"slope {n['slope']:.3f}")
        else:
            cells = (f"level {n['lever']:.2f}", f"level {n['control']:.2f}", "shares of the household sizes " + " and ".join(str(size) for size in jobs[row]["sizes"]) + ": " + ", ".join(f"{100 * s:.2f}%" for s in n["shares"]))
        L.append(f"| {row} | {label[row]} | {cells[0]} | {cells[1]} | {cells[2]} | {n['difference']:+.2f} |")
    L += ["", f"**The standard error, split by group** ({PART_REDRAWS:,} redraws per column; the reference standard error rests on 2,000). A group's part is the spread of the difference when only that group is redrawn, from its own units. \"From the control group's units\" fills the lever group's place with units drawn from the control group, which is what the way \"control group only\" does.", "",
          "| # | Outcome | Reference standard error | Lever group's part | Control group's part | Root of the two squares | Share of the squared standard error from the lever group | Lever group's part from the control group's units | Standard error by the way \"control group only\" (folder 25) |", "|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        p1, p0, q1 = part[(row, "lever")], part[(row, "control")], part[(row, "lever from control")]
        L.append(f"| {row} | {label[row]} | {saved[row][1]:.3f} | {p1:.3f} | {p0:.3f} | {root_of_squares(p1, p0):.3f} | {100 * share_of_square(p1, p0):.1f}% | {q1:.3f} ({100 * q1 / p1:.1f}% of its own part) | {only[row]:.3f} |")
    (HERE / "Which group gives which number.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

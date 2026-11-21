"""Households with three names on the lottery list: how many there are, and what including them does (2026-11-20).

Asked by the student (decision record, entry 140): "How few of those households are in the test set?", and whether
these households can be included "without leading them to skew the results or allowing their data to introduce
fluctuations due to chance". Since entry 138 they are left out of the Oregon comparisons (rows 7 to 12). This script
counts them and calculates, on the training copy, what the comparisons give with them and without them. It sets no
rule and changes no result.

What is read. Outcome values: the training copies only, through health_data. Counts for the test side: two record
files that the split pipeline wrote when it built the split, namely the unit table (household, stratum, side) and
the row map of the interview file (original row number, household, stratum, side). They hold no outcome and no
other data value. The test copy itself is not read. So the script can say how many three-name households lie on the
test side and how many of their members are in the interview file; it cannot say whether those persons have a value
and a weight for an outcome.

Parts:
    1. How many. (a) Whole lottery list: households per household size, lottery result and side, from the unit
       table. (b) Interview file: rows (persons) and households per household size, lottery result and side, from the
       row map. (c) Training copy, per outcome: the persons and households with three names that have a value and a
       weight; these are the ones the comparisons leave out.
    2. The six differences of the training copy without these households (the reference results) and with them
       (the same calculation with the three-name size as a third cell, as it was until entry 138). No random number.
       The shift is given in the outcome's unit and in reference standard errors.
    3. The standard error by a formula without random numbers, with and without them: the clustered standard error
       of `22 Replication check/oregon_regression_version.py`.
    4. A chance error that no standard error of this project can see. With these households, the comparison inside
       the three-name size rests on ONE not-drawn household. A redraw can only draw that household again, and the
       formula of part 3 treats it the same way, so both take its values as fixed. To show how far the result would
       move if that one household had been another one, the script puts every not-drawn two-name household of the
       training copy in its place, one after the other, and calculates the difference again with the three-name
       size included. No random number: every such household is used once. Printed: the spread and the range of
       these differences, in the outcome's unit and in reference standard errors.
       Assumption (by the AI): the not-drawn two-name households stand in for the not-drawn three-name households
       that could have been interviewed. Three-name households may differ from them; the part shows a size, not a
       measurement.
    5. For all twelve outcomes, the rows of the training copy: how many the copy holds, how many have the outcome
       value (and its weight), how many also have every other value the calculation needs, how many are left out
       by the student's decision, and how many are used. This is the table behind the note for reviewers,
       "Data left out of the analysis.md" in the project folder (ordered by the student in entry 142).

Writes "Three-name households.md" beside this file (replacing the earlier one).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "22 Replication check"))
sys.path.insert(0, str(HERE.parent / "25 Check of the description of the method"))
import description_check as dc   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd

import adopted_jobs as aj
import chance_check as cc
import health_data as hd
import oregon_regression_version as orv

ORE = "oregon_health_insurance"
UNIT_TABLE = hd.SPLITS / "units" / f"{ORE}.units.csv"
ROW_MAP = hd.SPLITS / "row_maps" / ORE / "oregonhie_inperson_vars.csv.rows.csv"
RESULT_NAME = {1: "drawn", 0: "not drawn"}


def stratum_parts(stratum: str) -> dict:
    """A stratum text such as "treatment=1|numhh_list=3" as {"treatment": 1, "numhh_list": 3}. Pure."""
    parts = dict(piece.split("=", 1) for piece in stratum.split("|"))
    return {name: int(value) for name, value in parts.items()}


def design_counts(table: pd.DataFrame) -> dict:
    """{(household size, lottery result, side): (rows, households)} of a unit table or a row map. Pure.

    table has the columns unit_id, stratum and split. In a unit table every row is one household, so rows equal
    households; in a row map a row is one person of the data file.
    """
    out = {}
    for (stratum, side), part in table.groupby(["stratum", "split"], sort=True):
        s = stratum_parts(stratum)
        out[(s["numhh_list"], s["treatment"], side)] = (len(part), int(part.unit_id.nunique()))
    return out


def substituted_differences(cells: list, place: int, donors: tuple) -> np.ndarray:
    """The combined difference with the single control unit of one cell replaced by each donor unit in turn. Pure.

    cells as in chance_check: per cell (S1, W1, S0, W0), per unit the sum of weight x value and the sum of weights.
    place is the position of the cell whose control group holds exactly one unit. donors is (S, W) of the units
    that are put in its place, one at a time. Returns one difference per donor; nothing else in cells is changed.
    """
    if len(cells[place][2]) != 1 or len(cells[place][3]) != 1:
        raise ValueError("the control group of that cell must hold exactly one unit")
    s, w = np.asarray(donors[0], dtype="float64"), np.asarray(donors[1], dtype="float64")
    if len(s) != len(w) or len(s) == 0 or not (w > 0).all():
        raise ValueError("every donor needs a sum and a weight above zero")
    num = den = 0.0
    for k, (s1, w1, s0, w0) in enumerate(cells):
        if k == place:
            continue
        a, b, c, d = s1.sum(), w1.sum(), s0.sum(), w0.sum()
        num, den = num + (a / b - c / d) * (b + d), den + (b + d)
    a, b = cells[place][0].sum(), cells[place][1].sum()
    return (num + (a / b - s / w) * (b + w)) / (den + b + w)


def clustered(row: int, col: str, is_yes_no: bool, inp: pd.DataFrame, excluded: tuple) -> tuple[float, float]:
    """(change, clustered standard error) of the regression version for one outcome, without the named household sizes."""
    v = cc.yes_no(inp[col]) if is_yes_no else inp[col].astype("float64")
    w = inp.weight_total_inp.astype("float64")
    k = inp[v.notna() & w.notna() & ~inp.numhh_list.isin(excluded)]
    v, w = v[k.index], w[k.index]
    sizes = sorted(k.numhh_list.unique())
    X = np.column_stack([np.ones(len(k)), k.treatment.to_numpy(dtype="float64")] + [(k.numhh_list == size).to_numpy(dtype="float64") for size in sizes[1:]])
    coef, se = orv.weighted_line(v.to_numpy(), X, w.to_numpy(), k.household_id.to_numpy())
    return float(coef[1]), float(se[1])


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def main() -> None:
    all_jobs = {job["row"]: job for job in aj.jobs()}
    jobs = {row: job for row, job in all_jobs.items() if row >= 7}
    rows = sorted(jobs)
    label = {row: jobs[row]["label"] for row in rows}
    saved = dc.reference()
    whole = {row: cells for row, _, version, cells, _, _ in cc.build_jobs() if row >= 7 and version == "weighted, within household size"}   # the cells of every household size, as until entry 138
    layout = aj.oregon_layout()

    print("=== 1 how many households with three names on the lottery list there are (the test copy is not read; the test side is counted from the split's record files, which hold no outcome)")
    units = design_counts(pd.read_csv(UNIT_TABLE, dtype="str", keep_default_na=False))
    people = design_counts(pd.read_csv(ROW_MAP, dtype="str", keep_default_na=False))
    print("(a) whole lottery list, from the unit table | names on the list | lottery result | households on the training side | on the test side")
    for size in (1, 2, 3):
        for g in (1, 0):
            print("whole list |", size, "|", RESULT_NAME[g], "|", units.get((size, g, "training"), (0, 0))[1], "|", units.get((size, g, "test"), (0, 0))[1])
    print("(b) interview file, from its row map | names on the list | lottery result | training side: persons, households | test side: persons, households")
    for size in (1, 2, 3):
        for g in (1, 0):
            tr, te = people.get((size, g, "training"), (0, 0)), people.get((size, g, "test"), (0, 0))
            print("interview file |", size, "|", RESULT_NAME[g], "|", tr[0], tr[1], "|", te[0], te[1])
    print("(c) training copy, three names on the list, rows with a value and a weight | row | outcome | drawn: persons, households | not drawn: persons, households")
    for row in rows:
        item = [e for e in jobs[row]["excluded"] if e["size"] == 3][0]
        print(row, "|", label[row], "|", item["persons"][0], item["units"][0], "|", item["persons"][1], item["units"][1])

    print("=== 2 the six differences of the training copy without these households (reference) and with them; no random number")
    print("row | outcome | without them | equal to reference_results.csv to 6 decimals | with them | shift when they are included | shift in reference standard errors | share of the summed weights in the three-name size, percent")
    without, with_them, share = {}, {}, {}
    for row in rows:
        without[row], with_them[row] = aj.difference(jobs[row]), float(cc.combined(whole[row], None))
        weights = [float(c[1].sum() + c[3].sum()) for c in whole[row]]
        share[row] = 100 * weights[layout[row]["sizes"].index(3)] / sum(weights)
        print(row, "|", label[row], "|", f(without[row], 6), "|", round(without[row], 6) == round(saved[row][0], 6), "|", f(with_them[row], 6), "|", f(with_them[row] - without[row], 6), "|", f((with_them[row] - without[row]) / saved[row][1], 3), "|", f(share[row], 3))

    print("=== 3 the standard error by a formula without random numbers (clustered by household), with and without them")
    print("row | outcome | with them | without them | without as percent of with")
    inp = cc.oregon_table()
    formula = {}
    for row, col, is_yes_no in orv.OUTCOMES:
        formula[row] = (clustered(row, col, is_yes_no, inp, ())[1], clustered(row, col, is_yes_no, inp, aj.EXCLUDED_HOUSEHOLD_SIZES)[1])
        print(row, "|", label[row], "|", f(formula[row][0], 5), "|", f(formula[row][1], 5), "|", f(100 * formula[row][1] / formula[row][0], 2))

    print("=== 4 a chance error no standard error sees: the one not-drawn three-name household replaced by each not-drawn two-name household in turn (training copy; no random number)")
    print("row | outcome | not-drawn households in the three-name size | households put in its place | difference with the household that is there | substituted differences: average | spread | smallest | largest | spread in reference standard errors | smallest to largest in reference standard errors")
    moved = {}
    for row in rows:
        cells, sizes = whole[row], layout[row]["sizes"]
        place, two = sizes.index(3), sizes.index(2)
        r = substituted_differences(cells, place, (cells[two][2], cells[two][3]))
        se = saved[row][1]
        moved[row] = (float(r.std(ddof=0)), float(r.min()), float(r.max()), len(r))
        print(row, "|", label[row], "|", len(cells[place][2]), "|", len(r), "|", f(with_them[row], 3), "|", f(float(r.mean()), 3), "|", f(moved[row][0], 3), "|", f(moved[row][1], 3), "|", f(moved[row][2], 3),
              "|", f(moved[row][0] / se, 3), "|", f((moved[row][1] - with_them[row]) / se, 3), "to", f((moved[row][2] - with_them[row]) / se, 3))

    print("=== 5 rows of each training copy, per outcome: in the copy, with the outcome value (and its weight), with every value the calculation needs, left out by decision, used")
    print("row | outcome | training copy | rows in the copy | rows with the outcome value and its weight | rows that also hold the earlier value | rows left out by the student's decision (three names on the list) | rows used | rows used equal the persons of the reference results")
    used_rows, copies = {}, {}
    for row in range(1, 7):
        _, _, copy, ycol, _, xcol, wcol = aj.COLUMNS[row]
        if copy not in copies:
            copies[copy] = hd.load_training("illinois_wellness", copy)
        t = copies[copy]
        has = t[ycol].notna() & (t[wcol].notna() if wcol else True)
        full = has & (t[xcol].notna() if xcol else True)
        used_rows[row] = (copy, len(t), int(has.sum()), int(full.sum()) if xcol else None, 0, int(full.sum()))
    for row in rows:
        has = inp[aj.OREGON_VALUE_COLUMNS[row]].notna() & inp.weight_total_inp.notna()
        left = has & inp.numhh_list.isin(aj.EXCLUDED_HOUSEHOLD_SIZES)
        used_rows[row] = ("oregonhie_inperson_vars.csv", len(inp), int(has.sum()), None, int(left.sum()), int((has & ~left).sum()))
    for row in sorted(used_rows):
        copy, total, has, full, left, used = used_rows[row]
        print(row, "|", all_jobs[row]["label"], "|", copy, "|", total, "|", has, "|", full if full is not None else "no earlier value is used", "|", left, "|", used, "|", used == sum(all_jobs[row]["persons"]))

    L = ["# Households with three names on the lottery list", "",
         "Made by `three_name_households.py`, for the student's questions of entry 140 of the decision record. It sets no rule and changes no result. The test copy was not read: the test side is counted from the split's record files, which hold no outcome.", "",
         "**How many there are.** \"Interview file\" counts persons who are in the file; whether a person on the test side has a value and a weight for an outcome is not known.", "",
         "| Names on the list | Lottery result | Whole list: households, training side | test side | Interview file, training side: persons, households | Interview file, test side: persons, households |", "|---|---|---|---|---|---|"]
    for size in (1, 2, 3):
        for g in (1, 0):
            tr, te = people.get((size, g, "training"), (0, 0)), people.get((size, g, "test"), (0, 0))
            L.append(f"| {size} | {RESULT_NAME[g]} | {units.get((size, g, 'training'), (0, 0))[1]:,} | {units.get((size, g, 'test'), (0, 0))[1]:,} | {tr[0]:,}, {tr[1]:,} | {te[0]:,}, {te[1]:,} |")
    L += ["", "**What including them does on the training copy.** The shift is the difference with them minus the difference without them. \"Formula\" is a standard error without random numbers. The last two columns replace the one not-drawn three-name household by every not-drawn two-name household in turn; this is a chance error that no standard error of the project sees.", "",
          "| # | Outcome | Without them | With them | Shift in standard errors | Formula standard error: change when they are left out | Spread of the difference over the substituted households, in standard errors | Smallest to largest, in standard errors |", "|---|---|---|---|---|---|---|---|"]
    for row in rows:
        se = saved[row][1]
        L.append(f"| {row} | {label[row]} | {without[row]:+.3f} | {with_them[row]:+.3f} | {(with_them[row] - without[row]) / se:+.3f} | {100 * formula[row][1] / formula[row][0] - 100:+.2f}% | {moved[row][0] / se:.3f} | {(moved[row][1] - with_them[row]) / se:+.3f} to {(moved[row][2] - with_them[row]) / se:+.3f} |")
    L += ["", "**Rows of the training copies, per outcome.** A row is used if it has the outcome value and every other value the calculation needs, and is not left out by the student's decision.", "",
          "| # | Outcome | Training copy | Rows in the copy | With the outcome value and its weight | Also with the earlier value | Left out by decision | Used |", "|---|---|---|---|---|---|---|---|"]
    for row in sorted(used_rows):
        copy, total, has, full, left, used = used_rows[row]
        L.append(f"| {row} | {all_jobs[row]['label']} | `{copy}` | {total:,} | {has:,} | {(format(full, ',') if full is not None else 'not needed')} | {left:,} | {used:,} |")
    (HERE / "Three-name households.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

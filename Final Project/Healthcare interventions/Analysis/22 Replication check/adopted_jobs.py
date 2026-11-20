"""The twelve comparisons in the versions the student adopted, as data for other scripts (2026-11-19).

One place that says, for each of the twelve outcomes, which numbers go into the comparison, which columns they come
from and which seed purpose its redraws use. It calls the functions that produced the project's results
(`11 Chance check/chance_check.py` and `18 Illinois revisions from the paper/illinois_revisions.py`) and adds nothing
to the calculation. Used by reference_results.py and redraw_tolerance.py in this folder.
Training copies only, through health_data, unless a caller passes another loader to jobs(); no test copy is read by
any script that calls jobs() without one. This file is a module: running it prints nothing.

Households with three names on the lottery list are left out of the six Oregon comparisons (rows 7 to 12) since
2026-11-20, by the student's decision of entry 138 of the decision record, confirmed for both sides of the split in
entry 142. A note for reviewers is in the project folder: "Data left out of the analysis.md". The rows stay in the training copy and in
the downloaded files; they are left out here, where the comparisons are put together, so every script that takes
its comparisons from jobs() leaves them out in the same way, on whatever rows the loader gives. Scripts written
before that decision that build the Oregon comparison themselves (folders 09 to 21) still include those households.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
sys.path.insert(0, str(HERE.parent / "18 Illinois revisions from the paper"))
import numpy as np

import chance_check as cc
import health_data as hd
import illinois_revisions as ir

OREGON_FILES = "oregonhie_inperson_vars.csv joined to oregonhie_descriptive_vars.csv on person_id"
# row -> (study, unit of the difference, training copy, outcome column or rule, lever column, earlier-value column, weight column)
COLUMNS = {
    1: ("Illinois", "mm Hg", "biometrics.csv", "systolic_2017", "treat", "", ""),
    2: ("Illinois", "percentage points", "biometrics.csv", "high_bp_2017", "treat", "", ""),
    3: ("Illinois", "dollars a month", "claims.csv", "spend_0816_0717", "treat", "spend_0715_0716", "covg_0816_0717"),
    4: ("Illinois", "percentage points", "claims.csv", "nonzero_spend_0816_0717", "treat", "nonzero_spend_0715_0716", ""),
    5: ("Illinois", "percentage points", "claims.csv", "pcp_any_visits_0816_0717", "treat", "pcp_any_visits_1015_0716", ""),
    6: ("Illinois", "percentage points", "online_surveys.csv", "cursmk_0717", "treat", "cursmk_0716", ""),
    7: ("Oregon", "mm Hg", OREGON_FILES, "bp_sar_inp", "treatment", "", "weight_total_inp"),
    8: ("Oregon", "percentage points", OREGON_FILES, "bp_sar_inp >= 130 or bp_dar_inp >= 80 (both present)", "treatment", "", "weight_total_inp"),
    9: ("Oregon", "dollars a year", OREGON_FILES, "tot_med_spend_other_inp", "treatment", "", "weight_total_inp"),
    10: ("Oregon", "percentage points", OREGON_FILES, "any_oop_spending_inp", "treatment", "", "weight_total_inp"),
    11: ("Oregon", "percentage points", OREGON_FILES, "needmet_med_inp", "treatment", "", "weight_total_inp"),
    12: ("Oregon", "percentage points", OREGON_FILES, "chl_chk_inp", "treatment", "", "weight_total_inp"),
}
EXCLUDED_HOUSEHOLD_SIZES = (3,)   # names on the lottery list; left out of rows 7 to 12 (student, decision record, entry 138)
OREGON_VALUE_COLUMNS = {7: "bp_sar_inp", 8: "high_bp", 9: "tot_med_spend_other_inp", 10: "any_oop_spending_inp", 11: "needmet_med_inp", 12: "chl_chk_inp"}   # columns of chance_check.oregon_table
OREGON_VERSION = "weighted, within household size, households with 1 or 2 names on the list"


def oregon_layout(load=hd.load_training) -> dict:
    """{row: {"sizes": [...], "persons": {size: (lever group, control group)}}} for the six Oregon outcomes, before any household size is left out.

    sizes are the household sizes among the rows that have a value and a weight, ascending: the order of the cells
    that chance_check.build_jobs makes for the row. persons counts those rows per size and study group.
    """
    inp = cc.oregon_table(load)
    w = inp.weight_total_inp.astype("float64")
    out = {}
    for row, col in OREGON_VALUE_COLUMNS.items():
        k = inp[inp[col].notna() & w.notna()]
        sizes = sorted(int(x) for x in k.numhh_list.unique())
        out[row] = {"sizes": sizes, "persons": {size: (int(((k.numhh_list == size) & (k.treatment == 1)).sum()), int(((k.numhh_list == size) & (k.treatment == 0)).sum())) for size in sizes}}
    return out


def jobs(load=hd.load_training) -> list[dict]:
    """The twelve comparisons, in row order. Each: row, label, version, kind, data, purpose, units, persons, sizes, excluded.

    load(dataset, name) gives a copy; default: the training copies (added 2026-11-20 for `28 Program for the test rule`).

    kind "cells":  data is the list of cells of chance_check (rows 1, 2 and 7 to 12).
    kind "groups": data is {1: (later, earlier, weights), 0: (...)} of illinois_revisions (rows 3 to 6).
    units are what is redrawn (Illinois: persons; Oregon: households), persons are the rows used; both as (lever group, control group).
    Rows 7 to 12: sizes names the household size of each cell of data; the cells of the sizes in
    EXCLUDED_HOUSEHOLD_SIZES are not in data, and excluded lists them with their units and persons. Other rows:
    sizes is None and excluded is empty.
    """
    out = {}
    layout = oregon_layout(load)
    for row, label, version, cells, _, _ in cc.build_jobs(load):
        if row in (1, 2) and version == "plain":
            units = (len(cells[0][0]), len(cells[0][2]))
            out[row] = {"row": row, "label": label, "version": version, "kind": "cells", "data": cells, "purpose": f"chance check 2026-11-19, row {row}, {version}",
                        "units": units, "persons": units, "sizes": None, "excluded": []}
        if row >= 7 and version == "weighted, within household size":
            sizes, persons = layout[row]["sizes"], layout[row]["persons"]
            if len(sizes) != len(cells):
                raise ValueError(f"row {row}: {len(cells)} cells but {len(sizes)} household sizes")
            kept = [(size, c) for size, c in zip(sizes, cells) if size not in EXCLUDED_HOUSEHOLD_SIZES]
            out[row] = {"row": row, "label": label, "version": OREGON_VERSION, "kind": "cells", "data": [c for _, c in kept], "sizes": [size for size, _ in kept],
                        "excluded": [{"size": size, "units": (len(c[0]), len(c[2])), "persons": persons[size]} for size, c in zip(sizes, cells) if size in EXCLUDED_HOUSEHOLD_SIZES],
                        "purpose": f"adopted versions 2026-11-20, row {row}, {OREGON_VERSION}",
                        "units": (sum(len(c[0]) for _, c in kept), sum(len(c[2]) for _, c in kept)),
                        "persons": (sum(persons[size][0] for size, _ in kept), sum(persons[size][1] for size, _ in kept))}
    for row, label, groups in ir.adjusted_jobs(load):
        n = (len(groups[1][0]), len(groups[0][0]))
        out[row] = {"row": row, "label": "Illinois " + label[0].lower() + label[1:].replace(", weighted", ""),
                    "version": "adjusted for the value before" + (", weighted by months of coverage" if row == 3 else ""),
                    "kind": "groups", "data": groups, "purpose": f"illinois revisions 2026-11-19, row {row}", "units": n, "persons": n, "sizes": None, "excluded": []}
    return [out[row] for row in sorted(out)]


def difference(job: dict) -> float:
    """The difference, lever group minus control group, in the adopted version. Pure."""
    if job["kind"] == "cells":
        return float(cc.combined(job["data"], None))
    return float(ir.differences(job["data"], None)[1])


def redraws(job: dict, purpose: str | None = None) -> np.ndarray:
    """The 2,000 redrawn differences. Without a purpose: the project's own seed purpose, so the project's numbers."""
    if job["kind"] == "cells":
        return cc.redraw(job["data"], purpose or job["purpose"])
    return ir.redraw_both(job["data"], job["row"], purpose or job["purpose"])[1]


def slope(job: dict) -> float | None:
    """The slope on the earlier value (rows 3 to 6); None for the other rows. Pure."""
    if job["kind"] != "groups":
        return None
    s = {g: ir.sums(*job["data"][g], None) for g in (1, 0)}
    sxy = sum(s[g][4] - s[g][1] * s[g][2] / s[g][0] for g in s)
    sxx = sum(s[g][3] - s[g][1] ** 2 / s[g][0] for g in s)
    return float(sxy / sxx)

"""The twelve comparisons in the versions the student adopted, as data for other scripts (2026-11-19).

One place that says, for each of the twelve outcomes, which numbers go into the comparison, which columns they come
from and which seed purpose its redraws use. It calls the functions that produced the project's results
(`11 Chance check/chance_check.py` and `18 Illinois revisions from the paper/illinois_revisions.py`) and adds nothing
to the calculation. Used by reference_results.py and redraw_tolerance.py in this folder.
Training copies only, through health_data; no test copy is read. This file is a module: running it prints nothing.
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


def jobs() -> list[dict]:
    """The twelve comparisons, in row order. Each: row, label, version, kind, data, purpose, units, persons.

    kind "cells":  data is the list of cells of chance_check (rows 1, 2 and 7 to 12).
    kind "groups": data is {1: (later, earlier, weights), 0: (...)} of illinois_revisions (rows 3 to 6).
    units are what is redrawn (Illinois: persons; Oregon: households), persons are the rows used; both as (lever group, control group).
    """
    out, lever_of_kept_rows = {}, {}
    for row, label, version, cells, _, plain_lever in cc.build_jobs():
        if row >= 7 and version == "plain":
            lever_of_kept_rows[row] = plain_lever   # the plain and the weighted Oregon comparison keep the same rows
        if (row in (1, 2) and version == "plain") or (row >= 7 and version == "weighted, within household size"):
            out[row] = {"row": row, "label": label, "version": version, "kind": "cells", "data": cells,
                        "purpose": f"chance check 2026-11-19, row {row}, {version}",
                        "units": (sum(len(c[0]) for c in cells), sum(len(c[2]) for c in cells))}
    for row, job in out.items():
        lever = lever_of_kept_rows.get(row)
        job["persons"] = job["units"] if lever is None else (int((lever == 1).sum()), int((lever == 0).sum()))
    for row, label, groups in ir.adjusted_jobs():
        n = (len(groups[1][0]), len(groups[0][0]))
        out[row] = {"row": row, "label": "Illinois " + label[0].lower() + label[1:].replace(", weighted", ""),
                    "version": "adjusted for the value before" + (", weighted by months of coverage" if row == 3 else ""),
                    "kind": "groups", "data": groups, "purpose": f"illinois revisions 2026-11-19, row {row}", "units": n, "persons": n}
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

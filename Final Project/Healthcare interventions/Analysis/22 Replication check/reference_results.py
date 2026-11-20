"""The twelve reference results of the training copies in machine-readable form (2026-11-19).

Made so that another person, or their AI agent, can compare their own calculation with this project's, number by
number. The calculation is gathered in adopted_jobs.py. For rows 1 to 6 it is the one of
`19 Adopted versions/adopted_versions.py`, with the same functions and the same seeds. For rows 7 to 12 households with
three names on the lottery list are left out since 2026-11-20 (student, decision record, entry 138), with new seeds;
folder 19 still includes them. This script adds no method; it writes the results with more decimals and with the
columns, group sizes and seeds beside them, and prints which household sizes were left out.
Writes reference_results.csv beside this file (replacing the earlier one) and prints the same rows.
Training copies only, through health_data; no test copy is read.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adopted_jobs as aj   # also puts the pipeline folder and the two method folders on the import path
import chance_check as cc
import health_data as hd

FIELDS = ["row", "study", "outcome", "unit_of_the_difference", "training_copy", "outcome_column_or_rule", "lever_column", "earlier_value_column", "weight_column", "version",
          "persons_lever_group", "persons_control_group", "units_redrawn", "units_lever_group", "units_control_group",
          "difference", "standard_error", "difference_in_standard_errors", "slope_on_earlier_value", "band", "category",
          "redraws", "seed_purpose", "seed_number"]


def category(difference: float, band: float) -> str:
    """The student's three categories: inside the band is 'same'. Pure."""
    return "same" if abs(difference) <= band else ("lower" if difference < 0 else "higher")


def result_row(job: dict) -> dict:
    """One line of the reference table for one comparison."""
    study, unit, copy, outcome_column, lever, earlier, weight = aj.COLUMNS[job["row"]]
    d = aj.difference(job)
    r = aj.redraws(job)
    se = float(r.std(ddof=1))
    s = aj.slope(job)
    band = cc.BAND[job["row"]]
    return {"row": job["row"], "study": study, "outcome": job["label"], "unit_of_the_difference": unit, "training_copy": copy, "outcome_column_or_rule": outcome_column,
            "lever_column": lever, "earlier_value_column": earlier, "weight_column": weight, "version": job["version"],
            "persons_lever_group": job["persons"][0], "persons_control_group": job["persons"][1],
            "units_redrawn": "households, inside each household size" if study == "Oregon" else "persons",
            "units_lever_group": job["units"][0], "units_control_group": job["units"][1],
            "difference": f"{d:.6f}", "standard_error": f"{se:.6f}", "difference_in_standard_errors": f"{d / se:.4f}",
            "slope_on_earlier_value": "" if s is None else f"{s:.6f}", "band": f"{band:g}", "category": category(d, band),
            "redraws": len(r), "seed_purpose": job["purpose"], "seed_number": hd.analysis_seed(job["purpose"])}


def main() -> None:
    jobs = aj.jobs()
    rows = [result_row(job) for job in jobs]
    with open(HERE / "reference_results.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(" | ".join(FIELDS))
    for r in rows:
        print(" | ".join(str(r[f]) for f in FIELDS))
    print("rows", len(rows), "| smallest group of persons behind a number of this table", min(min(r["persons_lever_group"], r["persons_control_group"]) for r in rows))
    print("seed text of the project |", hd.ANALYSIS_SEED_TEXT)
    print("household sizes left out of rows 7 to 12 (names on the lottery list) |", " ".join(str(size) for size in aj.EXCLUDED_HOUSEHOLD_SIZES))
    print("row | household size left out | households there: lever group, control group | persons there: lever group, control group")
    for job in jobs:
        for item in job["excluded"]:
            print(job["row"], "|", item["size"], "|", item["units"][0], item["units"][1], "|", item["persons"][0], item["persons"][1])


if __name__ == "__main__":
    main()

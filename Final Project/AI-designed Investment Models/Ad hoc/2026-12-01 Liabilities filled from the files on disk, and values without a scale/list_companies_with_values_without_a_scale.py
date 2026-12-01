#!/usr/bin/env python3
"""Maps the values of the report text that still have no scale to their companies, after the attempts on disk of 2026-12-01 (the scales of `General tools/find_scales_in_report_text.py` and the balance sums),
and writes the list of companies whose MEASURE values cannot be reliably scaled: the input of rule R7 of `General tools/find_companies_to_leave_out.py` and of the take-out from the master split.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's orders of the evening (decision record, entries 482 and 483): "Any values without a scale after the cheap data collection and filling attempts are to be
mapped to their companies and removed from the training subset, test subset, and the list or lists of companies and businesses for which to collect data." and "Remove the measure values of companies with information
that cannot be reliably scaled. Those companies are to be excluded from the data collection targets."
The AI's reading, which the student may correct: a company goes where one of its values of a MEASURE has no scale: net income (C01), total assets (C02), equity (C03), cash from operations (C04), capital expenditure
(C07), revenue (C11, used by a rule), physical assets (C12, used by a rule), total liabilities (H03), current liabilities (C17), non-current liabilities (C18). A company whose only values without a scale are of the two
helper items of the reader (total liabilities and equity, H01; interest or investment income, H02; no measure uses them) is counted apart and NOT listed; its helper values without a scale are not a measure.
Reads `Processed data/Tables of measures/company values from report text.tsv` (the build in force). Writes beside this program (refused if it exists): `companies whose measure values cannot be reliably scaled.tsv`
(company_number, values_without_a_scale, items, sources). Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LONG = PROJECT / "Processed data" / "Tables of measures" / "company values from report text.tsv"
OUTPUT = HERE / "companies whose measure values cannot be reliably scaled.tsv"
MEASURE_ITEMS = {"net_income": "C01", "total_assets": "C02", "equity": "C03", "cash_from_operations": "C04", "capital_expenditure": "C07", "revenue": "C11", "physical_assets": "C12",
                 "total_liabilities": "H03", "current_liabilities": "C17", "noncurrent_liabilities": "C18"}
HELPER_ITEMS = {"total_liabilities_and_equity": "H01", "interest_or_investment_income": "H02"}


def main() -> int:
    if OUTPUT.exists():
        print(f"refused | the table exists | {OUTPUT.name}")
        return 2
    measure: dict[str, list[dict]] = defaultdict(list)
    helper: dict[str, list[dict]] = defaultdict(list)
    companies, counts = set(), Counter()
    with open(LONG, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            companies.add(row["company_number"])
            if row["number_with_its_sign"] == "" or row["value_in_units"] != "":
                continue
            counts[f"values without a scale | {row['item']}"] += 1
            (measure if row["item"] in MEASURE_ITEMS else helper)[row["company_number"]].append(row)
    listed = sorted(measure, key=int)
    helper_only = sorted(set(helper) - set(measure), key=int)
    with open(OUTPUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "values_without_a_scale", "items", "sources"])
        for company in listed:
            rows = measure[company]
            writer.writerow([company, len(rows), " ".join(sorted({MEASURE_ITEMS[row["item"]] for row in rows})), "; ".join(sorted({row["source"].split(" (report")[0] for row in rows}))])
    print(f"companies of the report text | {len(companies)}")
    print(f"companies with a measure value without a scale (listed) | {len(listed)} | their values without a scale of a measure | {sum(len(rows) for rows in measure.values())}")
    print(f"companies whose only values without a scale are helper values (not listed) | {len(helper_only)} | their helper values without a scale | {sum(len(helper[company]) for company in helper_only)}")
    print(f"companies of the report text that keep every measure value with a scale | {len(companies) - len(listed)}")
    for label, count in sorted(counts.items()):
        print(f"{label} | {count}")
    print(f"written | {OUTPUT.name} | rows {len(listed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

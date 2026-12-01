#!/usr/bin/env python3
"""Writes the input of the order of the targeted reading: the companies of the table from report text, each with the one report whose values the table holds, and how many of the three liability values it lacks.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's answer that arrived after 14:07 that day (decision record, entry 477): the reports of the companies read from report text are to be fetched again ("Yes, add them to the queue as well").
Reads `Processed data/Tables of measures/company measures from report text.tsv` and `Processed data/Values from report text/reports read.tsv`; writes one table beside this program (never replaces it).
values_missing: total liabilities (H03), current (C17) and non-current (C18) liabilities. The table from report text holds no C17 and no C18 for any company; it holds H03, calculated as total assets less equity, for some.
So values_missing is 3 for a company without H03 in any of its rows, else 2.
Run: python -I -B companies_to_read_again_for_liabilities.py          Output: labels and data only.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
TEXT_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures from report text.tsv"
REPORTS = PROJECT / "Processed data" / "Values from report text" / "reports read.tsv"
OUTPUT = HERE / "companies of the report text to read again for liabilities (input of the order).tsv"
COLUMNS = ["company_number", "values_missing", "total_liabilities_in_the_table_now", "cik", "name", "form", "date_filed", "address"]


def main() -> int:
    if OUTPUT.exists():
        print(f"refused | the table exists and is never replaced | {OUTPUT.name}")
        return 2
    with open(TEXT_TABLE, encoding="utf-8", newline="") as handle:
        text_rows = list(csv.DictReader(handle, delimiter="\t"))
    with_total = {row["company_number"] for row in text_rows if row["H03_total_liabilities_calculated_as_total_assets_less_equity"].strip()}
    companies = sorted({row["company_number"] for row in text_rows}, key=int)
    with open(REPORTS, encoding="utf-8", newline="") as handle:
        read = {}
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["outcome"] == "read":
                if row["cik"] in read:
                    raise SystemExit(f"refused | company {row['cik']} has two reports read")
                read[row["cik"]] = row
    missing_report = [company for company in companies if company not in read]
    if missing_report:
        raise SystemExit(f"refused | companies without a report read: {len(missing_report)}")
    rows = [{"company_number": company, "values_missing": 2 if company in with_total else 3, "total_liabilities_in_the_table_now": "yes" if company in with_total else "no",
             **{column: read[company][column] for column in ("cik", "name", "form", "date_filed", "address")}} for company in companies]
    with open(OUTPUT, "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"companies | {len(rows)} | values missing 3 (no total liabilities now) {sum(1 for row in rows if row['values_missing'] == 3)} | values missing 2 {sum(1 for row in rows if row['values_missing'] == 2)}")
    print("forms | " + " | ".join(f"{form} {count}" for form, count in Counter(row["form"] for row in rows).most_common()))
    print(f"table | {OUTPUT.name} | rows {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

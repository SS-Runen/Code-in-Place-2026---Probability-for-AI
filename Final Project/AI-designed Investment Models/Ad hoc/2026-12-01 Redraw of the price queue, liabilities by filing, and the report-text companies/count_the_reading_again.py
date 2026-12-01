#!/usr/bin/env python3
"""Counts what the reading again of the 927 companies' reports for their liabilities gave, from the reading's tables and from the company tables built after it.

Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 478). Reads `Processed data/Values from report text/liabilities read again on 2026-12-01/` (reports read, candidate rows, chosen values),
the order of this folder, `Processed data/Tables of measures/company measures from report text.tsv` and `company measures by fiscal year.tsv`, and `record of the company tables.json`; writes nothing but its output.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
READING = PROJECT / "Processed data" / "Values from report text" / "liabilities read again on 2026-12-01"
ORDER = HERE / "order of the reading of liabilities from report text, 2026-12-01.tsv"
TABLES = PROJECT / "Processed data" / "Tables of measures"
LIABILITY_ITEMS = ("total_liabilities", "current_liabilities", "noncurrent_liabilities")
SCALED = {"thousands", "millions", "billions", "units"}


def table(path: Path, **options) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", **options))


def main() -> int:
    order = table(ORDER)
    reports = table(READING / "reports read.tsv")
    candidates = table(READING / "candidate rows.tsv", quoting=csv.QUOTE_NONE)
    chosen = table(READING / "chosen values.tsv", quoting=csv.QUOTE_NONE, escapechar="\\")
    outcomes = Counter(row["outcome"].split(":")[0] for row in reports)
    print(f"reading | companies in the order {len(order)} | rows of the table of reports read {len(reports)} | " + " | ".join(f"{outcome} {count}" for outcome, count in sorted(outcomes.items())))
    read = {row["cik"] for row in reports if row["outcome"] == "read"}
    forms = Counter(row["form"] for row in reports if row["outcome"] == "read")
    print("reports read by form | " + " | ".join(f"{form} {count}" for form, count in forms.most_common()))
    print(f"reports read | bytes in all {sum(int(row['bytes']) for row in reports if row['outcome'] == 'read')} | largest {max((int(row['bytes']) for row in reports if row['outcome'] == 'read'), default=0)}")
    for item in LIABILITY_ITEMS:
        companies = {row["cik"] for row in candidates if row["item"] == item}
        picked = [row for row in chosen if row["item"] == item]
        print(f"item | {item} | companies with a candidate row {len(companies)} | companies with a chosen value {len(picked)} | of them with a known scale {sum(1 for row in picked if row['scale'] in SCALED)} | "
              f"chosen near the balance sheet that balances {sum(1 for row in picked if row['how_chosen'] == 'near the balance sheet that balances')}")
    with_any = {row["cik"] for row in chosen if row["item"] in LIABILITY_ITEMS}
    print(f"companies with a liability total chosen | {len(with_any)} | without {len(read) - len(with_any)}")
    record = json.loads((TABLES / "record of the company tables.json").read_text(encoding="utf-8"))
    for label, count in sorted(record.get("liabilities read again on 2026-12-01 (entry 477)", {}).items()):
        print(f"placed by the builder | {label} | {count}")
    text_rows = table(TABLES / "company measures from report text.tsv")
    columns = ("H03_total_liabilities_as_read", "C17_current_liabilities_as_read", "C18_noncurrent_liabilities_as_read", "C18_noncurrent_liabilities_calculated_as_total_less_current", "H03_total_liabilities_calculated_as_total_assets_less_equity")
    for column in columns:
        print(f"table from report text | {column} | rows {sum(1 for row in text_rows if row[column].strip())} | companies {len({row['company_number'] for row in text_rows if row[column].strip()})}")
    companies = {row["company_number"] for row in text_rows}
    total_now = {row["company_number"] for row in text_rows if row["H03_total_liabilities_as_read"].strip() or row["H03_total_liabilities_calculated_as_total_assets_less_equity"].strip()}
    current_now = {row["company_number"] for row in text_rows if row["C17_current_liabilities_as_read"].strip()}
    noncurrent_now = {row["company_number"] for row in text_rows if row["C18_noncurrent_liabilities_as_read"].strip() or row["C18_noncurrent_liabilities_calculated_as_total_less_current"].strip()}
    print(f"companies of the table from report text | {len(companies)} | with total liabilities, read or calculated {len(total_now)} | with current liabilities {len(current_now)} | with non-current liabilities, read or calculated {len(noncurrent_now)}")
    print(f"companies of the table from report text | with the report read again named {len({row['company_number'] for row in text_rows if row['report_read_again'].strip()})}")
    values = table(TABLES / "company values from report text.tsv")
    again = [row for row in values if row["source"].startswith("read again on 2026-12-01")]
    print(f"long table from report text | values read again {len(again)} | with a level in units {sum(1 for row in again if row['value_in_units'].strip())} | without a known scale {sum(1 for row in again if not row['value_in_units'].strip())} | "
          f"companies {len({row['company_number'] for row in again})} | companies with a level in units {len({row['company_number'] for row in again if row['value_in_units'].strip()})}")
    notes = Counter()
    for row in text_rows:
        for part in row["notes"].split("; "):
            if "liabilities as read differ" in part:
                notes[part.split(" by more")[0]] += 1
    for label, count in sorted(notes.items()):
        print(f"rows of the table from report text with a note | {label} | {count}")
    main_rows = table(TABLES / "company measures by fiscal year.tsv")
    print(f"company table | rows {len(main_rows)} | rows whose values name more than one report {sum(1 for row in main_rows if row['reports_of_the_values'].strip())} | "
          f"companies {len({row['company_number'] for row in main_rows if row['reports_of_the_values'].strip()})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

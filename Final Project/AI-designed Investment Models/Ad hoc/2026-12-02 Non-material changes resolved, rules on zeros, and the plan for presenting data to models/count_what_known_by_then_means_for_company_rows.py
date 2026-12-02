#!/usr/bin/env python3
"""Counts for the open questions on "known by then" for company values (the student's answers of 2026-12-02 on decisions D1 and D2 of the AI's plan; decision record, entry 537 and the entry of the answers).

Written by the AI (Claude Fable 5.2) on 2026-12-02. It reads the company table, the table of item values and the price table and writes nothing.
TRAINING SIDE ONLY: every count is of companies on the training side of the master split (the student's rule of entry 144).

K1  rows of the company table by how long after the fiscal year end their report was filed: within 24 months, later (such a row can never be the newest filed fiscal year of at most 24 months
    of age), filed before the fiscal year end (a fault of the date), no day filed.
K2  rows that hold a value read from a filing that was filed LATER than the row's own report (the table of item values names the filing and its day for each value): the rows, the values, and the
    days between the two filings (median, largest). Such a value was not public on the day the row's report was filed.
K3  companies with a row of the price table and no row of the company table (their company values, if any, stand in the table of values read from report text, which stage 16 does not cover).
K4  companies with rows in more than one stated currency (their one home economy was worked out once, from what the company reports now).
Output: labels and data only.
"""
import csv
import datetime as dt
import gzip
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TABLES = PROJECT / "Processed data" / "Tables of measures"
ITEMS = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"

rows: dict[tuple[str, str], str] = {}        # (company, fiscal year end) -> day filed, training side
currencies: dict[str, set[str]] = defaultdict(set)
states: Counter = Counter()
with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] != "training":
            continue
        rows[(row["company_number"], row["fiscal_year_end"])] = row["date_filed"]
        if row["currency"]:
            currencies[row["company_number"]].add(row["currency"])
        if not row["date_filed"]:
            states["no day filed"] += 1
            continue
        end, filed = dt.date.fromisoformat(row["fiscal_year_end"]), dt.date.fromisoformat(row["date_filed"])
        months = (filed.year - end.year) * 12 + filed.month - end.month
        states["filed before the fiscal year end" if filed < end else "filed within 24 months of the fiscal year end (by the month of filing)" if months <= 24 else "filed more than 24 months after the fiscal year end"] += 1
print(f"K1 | training-side rows of the company table | {len(rows)}")
for label, count in sorted(states.items()):
    print(f"K1 | {label} | {count} | {100 * count / len(rows):.1f} percent")

later_rows: set[tuple[str, str]] = set()
later_values = 0
gaps: list[int] = []
items_later: Counter = Counter()
with gzip.open(ITEMS, "rt", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        key = (row["company_number"], row["fiscal_year_end"])
        filed_row = rows.get(key)
        if not filed_row or not row["date_filed"] or row["date_filed"] <= filed_row:
            continue
        later_values += 1
        later_rows.add(key)
        items_later[row["item"].split(":")[0]] += 1
        gaps.append((dt.date.fromisoformat(row["date_filed"]) - dt.date.fromisoformat(filed_row)).days)
print(f"K2 | training-side rows with a value read from a filing that was filed later than the row's own report | {len(later_rows)} of {len(rows)} | {100 * len(later_rows) / len(rows):.1f} percent | such values | {later_values}")
if gaps:
    gaps.sort()
    print(f"K2 | days from the row's report to the later filing | median {statistics.median(gaps):.0f} | upper quartile {gaps[int(0.75 * len(gaps))]} | largest {gaps[-1]}")
    print("K2 | the five items most often read from a later filing | " + ", ".join(f"{item}: {count}" for item, count in items_later.most_common(5)))

with_rows = {company for company, _end in rows}
priced: set[str] = set()
with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training":
            priced.add(row["company_number"])
print(f"K3 | training-side companies with a row of the price table | {len(priced)} | of these without any row of the company table | {len(priced - with_rows)}")
print(f"K4 | training-side companies of the company table | {len(with_rows)} | with rows in more than one stated currency | {sum(len(found) > 1 for found in currencies.values())}")
sys.exit(0)

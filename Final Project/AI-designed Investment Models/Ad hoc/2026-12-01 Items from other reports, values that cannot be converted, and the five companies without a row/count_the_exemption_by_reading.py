#!/usr/bin/env python3
"""Three readings of "details that do not affect a measure", each counted on the listed companies before anything is changed (one-off count; written by the AI, Claude Fable 5.2, on 2026-12-01 for the student's
messages of 08:35 and 08:38; decision record, entries 468 and 469).

What the register says (`Measures register.tsv`, read at each run): a row with the status "in use" or "used by a rule" is a measure or an item of the project; a row with the status "helper, no measure" is none.
Each item of stage 6 is tied here to its row of the register (ROW_OF_ITEM); an item without a row is no measure of the register: the owners' equity beside the equity (C03_owners), and the two candidates of the wide
nets (C07_wide_net, C11_wide_net). The register's row C08 ("Purchase obligations off the balance sheet", one of the ten items) is built from "commitment tags sorted into families" and says that the totals of each
family are its values and that "no measure is built from them"; only the family purchase obligations has a column in the company table. That leaves three readings of which values are DETAILS:
  reading 1  only what the register does not hold as a measure or item in use: total liabilities (H03, "helper, no measure"), C03_owners, C07_wide_net, C11_wide_net. Every total of commitments is a value of C08.
  reading 2  those, and the totals of the families of commitments other than purchase obligations (no column of a table of measures holds them, and no measure is built from them).
  reading 3  those, and the totals of purchase obligations too (no measure is built from any total of commitments).
For each reading: the companies of rule R4 whose every value set aside is a detail, and the companies of rule R3 whose profit and other values stand in one currency once details are left aside.
Read: the list; the table of values set aside of the stage 6 run of 07:50 on 2026-12-01 (kept); for rule R3 the kept tables of 2026-11-30 that still held those companies. It writes nothing.
Run from the variant folder:  python -I -B "<this file>"      Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
LIST = PROJECT / "Companies left out of the collection.tsv"
REGISTER = PROJECT / "Measures register.tsv"
RUN_OF_07_50 = PROCESSED / "Company item values, run of 2026-12-01 07.50 for 16,006 companies with items read from other filings (superseded 2026-12-01, 128 more companies were left out)"
RUN_OF_22_22 = PROCESSED / "Company item values, run of 2026-11-30 22.22 for 16,012 companies with one report for each fiscal year (superseded 2026-11-30, six more companies were left out)"
PROFIT_OF_22_18 = PROCESSED / "Company profit, run of 2026-11-30 22.18 for 21,158 companies with the report chosen first (superseded 2026-11-30, six more companies were left out)" / "profit by company and year.tsv"
PURCHASE_OBLIGATIONS = "C08 total: purchase obligations"
ROW_OF_ITEM = {"C02": "C02", "C03": "C03", "C04": "C04", "C05": "C05", "C06": "C06", "C07": "C07", "C11": "C11", "C12": "C12", "H03": "H03",
               "C09_operating_lease_liability": "C09", "C09_lease_liabilities_international": "C09", "C09_finance_lease_liability": "C09", "C09_future_minimum_operating_lease_payments": "C09",
               "C10_balance_sheet_count": "C10", "C10_issued": "C10", "C10_weighted_average_basic": "C10", "C10_weighted_average_diluted": "C10", "C10_cover_page_count": "C10",
               "B_net_interest_income": "B01", "B_interest_income": "B01", "B_interest_expense": "B01", "B_noninterest_income": "B01", "B_noninterest_expense": "B01", "B_amortization_of_intangibles": "B01", "B_deposits": "B03",
               "I_premiums_earned": "I01", "I_claims_and_benefits": "I01"}
IN_USE = ("in use", "used by a rule")
READINGS = {"reading 1": "only items that the register does not hold as a measure or item in use", "reading 2": "and the totals of commitments other than purchase obligations",
            "reading 3": "and the totals of purchase obligations too"}
MAX_ROWS = 5_000_000


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def is_detail(item: str, reading: str, status_of: dict[str, str]) -> bool:
    """Whether a value of this item is a detail that affects no measure, under one of the three readings. Pure."""
    if item.startswith("C08 total: "):
        return reading == "reading 3" or (reading == "reading 2" and item != PURCHASE_OBLIGATIONS)
    row = ROW_OF_ITEM.get(item)
    return row is None or status_of.get(row) not in IN_USE


def main() -> int:
    status_of = {row["id"]: row["status"] for row in table(REGISTER)}
    print(f"register | rows {len(status_of)} | rows in use or used by a rule {sum(1 for status in status_of.values() if status in IN_USE)} | the row C08: {status_of.get('C08')} | the row H03: {status_of.get('H03')}")
    listed = {row["company_number"]: row["rule"][:2] for row in table(LIST)}
    names = {}
    for path in sorted((PROCESSED / "Company list").glob("companies*.tsv")):
        for row in table(path):
            names.setdefault(row["company_number"], row["latest_name"])
    r4 = [company for company, rule in listed.items() if rule == "R4"]
    r3 = [company for company, rule in listed.items() if rule == "R3"]
    set_aside = defaultdict(list)
    for row in table(RUN_OF_07_50 / "values in another unit than the row's currency.tsv"):
        if row["company_number"] in r4:
            set_aside[row["company_number"]].append(row)
    items_of_r3 = defaultdict(lambda: defaultdict(Counter))    # company -> currency -> items
    for row in table(RUN_OF_22_22 / "item values by company and fiscal year.tsv.gz"):
        if row["company_number"] in r3 and len(row["unit"]) == 3 and row["unit"].isupper():
            items_of_r3[row["company_number"]][row["unit"]][row["item"]] += 1
    profit_of_r3 = defaultdict(set)
    for row in table(PROFIT_OF_22_18):
        if row["company_number"] in r3:
            profit_of_r3[row["company_number"]].add(row["unit"])
    never_details = sorted({row["item"] for rows in set_aside.values() for row in rows if not row["item"].startswith("C08 total: ") and not is_detail(row["item"], "reading 3", status_of)})
    always_details = sorted({row["item"] for rows in set_aside.values() for row in rows if is_detail(row["item"], "reading 1", status_of)})
    print(f"R4 | listed companies {len(r4)} | values set aside {sum(len(rows) for rows in set_aside.values())} | items among them that are a measure or item in use under every reading {never_details} | items that are details under every reading {always_details}")
    exempt_before: set[str] = set()
    for reading, what in READINGS.items():
        exempt_r4 = sorted((company for company in r4 if set_aside[company] and all(is_detail(row["item"], reading, status_of) for row in set_aside[company])), key=int)
        exempt_r3 = sorted((company for company in r3 if len({unit for unit, items in items_of_r3[company].items() if any(not is_detail(item, reading, status_of) for item in items)} | profit_of_r3[company]) <= 1), key=int)
        kinds = Counter()
        for company in exempt_r4:
            for row in set_aside[company]:
                kinds[row["item"][len("C08 total: "):] if row["item"].startswith("C08 total: ") else row["item"]] += 1
        print(f"{reading} | details: {what} | companies of rule R4 covered {len(exempt_r4)} | of rule R4 not covered {len(r4) - len(exempt_r4)} | companies of rule R3 covered {len(exempt_r3)} of {len(r3)} | covered in all {len(exempt_r4) + len(exempt_r3)} | "
              f"General Electric covered {'40545' in exempt_r4}")
        print(f"{reading} | values of the covered companies of rule R4, by item or family | {dict(kinds.most_common())}")
        new = [company for company in exempt_r4 + exempt_r3 if company not in exempt_before]
        print(f"{reading} | covered here and not under the reading before | {len(new)} | for example {'; '.join(f'{company} {names.get(company, chr(63))}' for company in new[:8])}")
        exempt_before |= set(exempt_r4) | set(exempt_r3)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Which listed companies an exemption for "details that do not affect a measure" would cover, counted before anything is changed (one-off count; written by the AI, Claude Fable 5.2, on 2026-12-01 for the student's message of 08:35).

The definition counted here: an item AFFECTS A MEASURE if `General tools/build_measure_tables.py` writes it into the company table by fiscal year (its list LEVELS: every level column, and every built measure is built from such
items). Every other item of the table of item values is a DETAIL: on 2026-12-01 these are the totals of the families of commitments other than purchase obligations ("C08 total: <family>").
Read: the list `Companies left out of the collection.tsv`; for rule R4, the table of values set aside of the stage 6 run of 07:50 on 2026-12-01 (kept; it is the table in which those companies were found);
for rules R2 and R3, the item table and the table of values set aside of the kept runs of 2026-11-30 that still held those companies, and the kept profit table of 22:18 on 2026-11-30.
Printed: for each of the rules R2, R3 and R4 the listed companies, how many are covered by the exemption (every value that brought them under the rule is a detail), the values by kind of item, and the companies.
It writes nothing. Bounds: tables read row by row; of the item tables only the rows of the listed companies are kept.
Run from the variant folder:  python -I -B "<this file>"      Output: labels and data only.
"""
from __future__ import annotations

import csv
import gzip
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
LIST = PROJECT / "Companies left out of the collection.tsv"
RUN_OF_07_50 = PROCESSED / "Company item values, run of 2026-12-01 07.50 for 16,006 companies with items read from other filings (superseded 2026-12-01, 128 more companies were left out)"
RUNS_OF_2026_11_30 = (PROCESSED / "Company item values, run of 2026-11-30 22.22 for 16,012 companies with one report for each fiscal year (superseded 2026-11-30, six more companies were left out)",
                      PROCESSED / "Company item values, run of 2026-11-30 10.02 for 16,171 companies (superseded 2026-11-30, 159 companies left out at the student's order of 20.48)")
PROFIT_OF_22_18 = PROCESSED / "Company profit, run of 2026-11-30 22.18 for 21,158 companies with the report chosen first (superseded 2026-11-30, six more companies were left out)" / "profit by company and year.tsv"
SET_ASIDE_NAME = "values in another unit than the row's currency.tsv"
ITEM_TABLE_NAME = "item values by company and fiscal year.tsv.gz"
MAX_ROWS = 5_000_000


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def tool(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "General tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def kind_of(item: str, measure_items: set[str]) -> str:
    if item in measure_items:
        return "a total of purchase obligations (the register's C08, a column of the company table)" if item.startswith("C08 total") else "another item of the company table"
    return "a detail: a total of another family of commitments, in no table of measures"


def main() -> int:
    measure_items = {item for _column, item in tool("build_measure_tables").LEVELS}
    listed = {row["company_number"]: row for row in table(LIST)}
    by_rule = defaultdict(list)
    for company, row in listed.items():
        by_rule[row["rule"][:2]].append(company)
    names = {}
    for path in sorted((PROCESSED / "Company list").glob("companies*.tsv")):
        for row in table(path):
            names.setdefault(row["company_number"], row["latest_name"])
    print(f"definition | items that affect a measure (the list LEVELS of build_measure_tables.py) {len(measure_items)} | of them totals of commitments {sorted(item for item in measure_items if item.startswith('C08 total'))}")
    print(f"list | rows {len(listed)} | by rule {dict(sorted((rule, len(companies)) for rule, companies in by_rule.items()))}")

    # ---- rule R4: the values set aside in the run in which the companies were found
    set_aside = defaultdict(list)
    for row in table(RUN_OF_07_50 / SET_ASIDE_NAME):
        if row["company_number"] in by_rule["R4"]:
            set_aside[row["company_number"]].append(row)
    exempt = sorted((company for company in by_rule["R4"] if set_aside[company] and all(row["item"] not in measure_items for row in set_aside[company])), key=int)
    not_exempt = sorted((company for company in by_rule["R4"] if company not in exempt), key=int)
    print(f"R4 | listed companies {len(by_rule['R4'])} | with a value in the table of values set aside of 07:50 {sum(1 for company in by_rule['R4'] if set_aside[company])} | values {sum(len(rows) for rows in set_aside.values())}")
    print(f"R4 | values by kind of item | {dict(Counter(kind_of(row['item'], measure_items) for rows in set_aside.values() for row in rows).most_common())}")
    print(f"R4 | covered by the exemption (every value set aside is a detail) | companies {len(exempt)} | their values {sum(len(set_aside[company]) for company in exempt)}")
    print(f"R4 | not covered | companies {len(not_exempt)} | of them with a total of purchase obligations set aside {sum(1 for company in not_exempt if any(row['item'] == 'C08 total: purchase obligations' for row in set_aside[company]))} | "
          f"of them with only totals of purchase obligations and details set aside {sum(1 for company in not_exempt if all(row['item'].startswith('C08 total') for row in set_aside[company]))} | "
          f"with another item of the company table set aside {sum(1 for company in not_exempt if any(not row['item'].startswith('C08 total') for row in set_aside[company]))}")
    print(f"R4 | details of the exempt companies, by family | {dict(Counter(row['item'][len('C08 total: '):] for company in exempt for row in set_aside[company]).most_common())}")
    print(f"R4 | items of the companies not covered that affect a measure | {dict(Counter(row['item'].split(':')[0] if not row['item'].startswith('C08') else row['item'] for company in not_exempt for row in set_aside[company] if row['item'] in measure_items).most_common())}")
    only_commitments = [company for company in by_rule["R4"] if set_aside[company] and all(row["item"].startswith("C08 total") for row in set_aside[company])]
    print(f"R4 | companies with only totals of commitments set aside (the 81 of the AI's message of 08:28) {len(only_commitments)} | of them covered by the exemption {len(set(only_commitments) & set(exempt))} | "
          f"of them not covered, because a total of purchase obligations is among the values {len(set(only_commitments) - set(exempt))}")
    for company in exempt[:6] + exempt[-2:]:
        first = set_aside[company][0]
        print(f"R4 | exempt, example | company {company} | {names.get(company, '')} | {len(set_aside[company])} values; {first['item']}, fiscal year end {first['fiscal_year_end']}: {first['value']} {first['unit']} in a row of {first['currency_of_the_row']}")
    for company in [company for company in not_exempt if all(row["item"].startswith("C08 total") for row in set_aside[company])][:6]:
        first = next(row for row in set_aside[company] if row["item"] in measure_items)
        print(f"R4 | not exempt although only commitments, example | company {company} | {names.get(company, '')} | {first['item']}, fiscal year end {first['fiscal_year_end']}: {first['value']} {first['unit']} in a row of {first['currency_of_the_row']}")

    # ---- rules R2 and R3: the rows of the kept runs of 2026-11-30 that still held those companies
    wanted = set(by_rule["R2"]) | set(by_rule["R3"])
    rows_of = defaultdict(list)       # company -> rows of the item table and of the table of values set aside (the first kept run that holds the company)
    for run in RUNS_OF_2026_11_30:
        seen_here = defaultdict(list)
        for name in (ITEM_TABLE_NAME, SET_ASIDE_NAME):
            if (run / name).is_file():
                for row in table(run / name):
                    if row["company_number"] in wanted and row["company_number"] not in rows_of:
                        seen_here[row["company_number"]].append({**row, "source": name})
        for company, rows in seen_here.items():
            rows_of[company] = rows
    profit_units = defaultdict(dict)
    for row in table(PROFIT_OF_22_18):
        if row["company_number"] in wanted:
            profit_units[row["company_number"]][row["fiscal_year_end"]] = row["unit"]
    is_currency = lambda unit: len(unit) == 3 and unit.isalpha() and unit.isupper()
    is_money = lambda unit: "/" not in unit and unit not in ("shares", "pure")
    for company in sorted(by_rule["R2"], key=int):
        odd = [row for row in rows_of[company] if is_money(row["unit"]) and not is_currency(row["unit"])]
        print(f"R2 | company {company} | {names.get(company, '')} | money values in a unit that is no currency {len(odd)} | their items {sorted({row['item'] for row in odd})} | all of them details {bool(odd) and all(row['item'] not in measure_items for row in odd)}")
    for company in sorted(by_rule["R3"], key=int):
        currencies = defaultdict(Counter)   # currency -> kinds of what stands in it
        for row in rows_of[company]:
            if row["source"] == ITEM_TABLE_NAME and is_currency(row["unit"]):
                currencies[row["unit"]]["an item that affects a measure" if row["item"] in measure_items else "a detail"] += 1
        for unit in profit_units.get(company, {}).values():
            if is_currency(unit):
                currencies[unit]["the profit"] += 1
        with_measures = [unit for unit, kinds in currencies.items() if kinds["the profit"] or kinds["an item that affects a measure"]]
        print(f"R3 | company {company} | {names.get(company, '')} | currencies of its values {dict((unit, dict(kinds)) for unit, kinds in sorted(currencies.items()))} | currencies in which the profit or an item that affects a measure stands {len(with_measures)} | covered by the exemption {len(with_measures) <= 1}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

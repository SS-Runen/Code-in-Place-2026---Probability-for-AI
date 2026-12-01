#!/usr/bin/env python3
"""Who the companies are that the rules R4, R5 and R6 of 2026-12-01 find, counted before and after they are put on the list (one-off count; written by the AI, Claude Fable 5.2, on 2026-12-01; decision record, entry 465).

The companies looked at: with --from-tables, every company with a value in stage 6's table of values set aside (rule R4 or R5), and every company whose fiscal year ends were all left out (rule R6), as the tables on disk
show them; with --from-list, the companies of `Companies left out of the collection.tsv` whose rule begins R4, R5 or R6.
Printed: how many they are; by side of the master split (from the units in force and the units taken out), home economy and tier; by what was set aside (a commitment total only, or another item too) with the items
and the currencies; how many have a symbol in the key, a price file of their own with months in the price table, and a row still to fetch in the queue of the run within the first PLANNED_SYMBOLS symbols; how many rows
they have in the company table by fiscal year; and the ten with the largest total assets in U.S. dollars among those that report in dollars. It writes nothing. Bounds: tables read row by row.
Run from the variant folder:  python -I -B "<this file>" --from-tables | --from-list      Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
LIST = PROJECT / "Companies left out of the collection.tsv"
SET_ASIDE = PROCESSED / "Company item values" / "values in another unit than the row's currency.tsv"
QUEUE_OF_22_40 = PROCESSED / "Price collection" / "price queue of the keyed draw, without the 165 companies left out by 22.27 on 2026-11-30 (rows left out, nothing else changed).tsv"
PLANNED_SYMBOLS = 425
MAX_ROWS = 5_000_000


def table(path: Path, delimiter: str = "\t"):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def tool(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "General tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--from-tables", action="store_true")
    group.add_argument("--from-list", action="store_true")
    arguments = parser.parse_args(argv)
    finder = tool("find_companies_to_leave_out")
    set_aside: dict[str, list[dict]] = defaultdict(list)
    if SET_ASIDE.is_file():
        for row in table(SET_ASIDE):
            set_aside[row["company_number"]].append(row)
    if arguments.from_tables:
        no_row = finder.rule_no_row(table(finder.PROFIT_TABLE), table(finder.ITEM_TABLE), table(finder.OUTCOMES_TABLE))
        rule_of = {company: "R4 or R5" for company in set_aside} | {company: "R6" for company in no_row if company not in set_aside}
        print(f"source | the tables on disk | companies with a value set aside {len(set_aside)} | companies whose fiscal year ends were all left out {len(no_row)}")
    else:
        rule_of = {row["company_number"]: row["rule"][:2] for row in table(LIST) if row["rule"][:2] in ("R4", "R5", "R6")}
        print(f"source | the list of companies left out | rows of the rules R4, R5 and R6 {len(rule_of)}")
    companies = set(rule_of)
    print(f"companies | {len(companies)} | by rule {dict(sorted(Counter(rule_of.values()).items()))}")
    side_of = {row["unit"]: row["side"] for row in table(PROJECT / "Data splits" / "master" / "units.csv", ",")}
    taken_out = PROJECT / "Data splits" / "master" / "units taken out.csv"
    if taken_out.is_file():
        side_of |= {row["unit"]: row["side_as_drawn"] for row in table(taken_out, ",")}
    print(f"companies | by side of the master split as drawn | {dict(sorted(Counter(side_of.get(company, 'not a unit of the split') for company in companies).items()))}")
    about = {row["company_number"]: row for row in table(PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv")}
    print(f"companies | by home economy | {dict(Counter(about[company]['home_economy'] for company in companies if company in about).most_common())}")
    names = {row["company_number"]: row["latest_name"] for row in table(PROCESSED / "Company list" / "companies.tsv")}
    earlier = sorted((PROCESSED / "Company list").glob("companies (as it stood until*).tsv"))
    for path in earlier:
        names = {row["company_number"]: row["latest_name"] for row in table(path)} | names
    only_commitments = [company for company in companies if set_aside.get(company) and all(row["item"].startswith("C08 total") for row in set_aside[company])]
    with_another_item = [company for company in companies if set_aside.get(company) and not all(row["item"].startswith("C08 total") for row in set_aside[company])]
    print(f"values set aside | values {sum(len(set_aside.get(company, ())) for company in companies)} | companies with only totals of commitments set aside {len(only_commitments)} | companies with another item set aside {len(with_another_item)}")
    print(f"values set aside | by item | {dict(Counter(row['item'].split(':')[0] for company in companies for row in set_aside.get(company, ())).most_common())}")
    print(f"values set aside | by the currency of the value and of its row | {dict(Counter(row['unit'] + ' in a row of ' + row['currency_of_the_row'] for company in companies for row in set_aside.get(company, ())).most_common(12))}")
    print(f"values set aside | fiscal year ends with such a value {len({(company, row['fiscal_year_end']) for company in companies for row in set_aside.get(company, ())})}")
    with_symbol = {row["company_number"] for row in table(PROCESSED / "Ticker to company key" / "key.tsv") if row["company_number"] in companies}
    months = Counter()
    for row in table(PROCESSED / "Tables of measures" / "month-end prices and price changes.tsv.gz"):
        if row["company_number"] in companies:
            months[row["company_number"]] += 1
    price = tool("price_collection")
    queue = [row for row in table(QUEUE_OF_22_40) if row["state"] == "to fetch"]
    wanted = price.symbols_wanted(queue, set(price.files_on_disk()), price.symbols_given_up("Tiingo"))
    planned = wanted[:PLANNED_SYMBOLS]
    print(f"prices | companies with a symbol in the key {len(with_symbol)} | with months in the price table {len(months)} (months {sum(months.values())}) | with a row still to fetch in the queue file of 22:40 {len({row['company_number'] for row in queue} & companies)} | "
          f"of the first {PLANNED_SYMBOLS} symbols of that queue, symbols of these companies {sum(1 for _rank, company, _symbol in planned if company in companies)} (companies {len({company for _rank, company, _symbol in planned if company in companies})})")
    rows_in_the_table, assets = Counter(), {}
    for row in table(PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv"):
        if row["company_number"] in companies:
            rows_in_the_table[row["company_number"]] += 1
            if row["currency"] == "USD" and row["C02_total_assets"]:
                assets[row["company_number"]] = max(assets.get(row["company_number"], 0.0), float(row["C02_total_assets"]))
    print(f"company table by fiscal year | companies with a row {len(rows_in_the_table)} | rows {sum(rows_in_the_table.values())}")
    for company, value in sorted(assets.items(), key=lambda pair: -pair[1])[:10]:
        first = set_aside[company][0] if set_aside.get(company) else None
        print(f"largest by total assets in U.S. dollars | company {company} | {names.get(company, '')} | largest total assets {value:,.0f} | rule {rule_of[company]} | "
              + (f"{len(set_aside[company])} values set aside; for example {first['item']}, fiscal year end {first['fiscal_year_end']}: {first['value']} {first['unit']}" if first else "no value set aside"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

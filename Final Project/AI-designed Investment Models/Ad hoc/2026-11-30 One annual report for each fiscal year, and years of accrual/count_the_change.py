#!/usr/bin/env python3
"""What the new way of reading stage 4 and stage 6 changes, counted before it is put in force: the values the changed programs give are compared with the tables in force.

Written by the AI (Claude Fable 5.2) on 2026-11-30 for the student's orders of 21:42 (decision record, entry 461). A one-off of this folder; it writes no table and changes no file.
It imports `General tools/find_item_values.py` (which imports `find_company_profit.py`) as they stand after the change and reads, one company at a time, the SEC's file of company facts for the covered companies.
"Before" is what the tables in force hold, written by the programs as they stood until 2026-11-30 21:03: `Processed data/Company profit/profit by company and year.tsv` and `Processed data/Company item values/item values by company and fiscal year.tsv.gz`.
"Now" is what the changed functions return: the profit with its period and report; the item values with ONE annual report for each fiscal year end, once with FALLBACK "none" and once with FALLBACK "agreeing reports".

Run from the variant folder:  python -I -B "<this file>" [--limit N] [--before-profit PATH] [--before-items PATH]
Bounds: one company's facts in memory at a time; the table of item values is read as a stream in the order of its companies. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import importlib.util
import itertools
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
MAX_ROWS = 5_000_000


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--before-profit", default=str(PROCESSED / "Company profit" / "profit by company and year.tsv"))
    parser.add_argument("--before-items", default=str(PROCESSED / "Company item values" / "item values by company and fiscal year.tsv.gz"))
    arguments = parser.parse_args(argv)
    spec = importlib.util.spec_from_file_location("find_item_values", PROJECT / "General tools" / "find_item_values.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["find_item_values"] = tool
    spec.loader.exec_module(tool)
    profit_tool = tool.PROFIT
    covered = sorted((row["company_number"] for row in table(PROCESSED / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"), key=int)
    covered_set = set(covered)
    commitment_totals = tool.commitment_totals_of(tool.COMMITMENT_TAGS)
    before_profit: dict[str, dict[str, tuple]] = defaultdict(dict)
    for row in table(Path(arguments.before_profit)):
        if row["company_number"] in covered_set:
            before_profit[row["company_number"]][row["fiscal_year_end"]] = (float(row["profit"]), row["unit"], row["method"])
    groups = itertools.groupby(table(Path(arguments.before_items)), key=lambda row: row["company_number"])
    ahead: list = []   # the one group of the stream that was read and not yet handed out (the stream is in the order of the covered companies)

    def before_items_of(company: str) -> dict[tuple[str, str], tuple]:
        """The values of the table in force for one company; {} for a company without a row. The companies are asked for in rising order of their numbers, as the table is written."""
        while True:
            if not ahead:
                try:
                    number, group = next(groups)
                except StopIteration:
                    return {}
                ahead.append((number, {(row["fiscal_year_end"], row["item"]): (float(row["value"]), row["unit"], row["tag"], row["method"], row["date_filed"]) for row in group}))
            number, values = ahead[0]
            if int(number) > int(company):
                return {}
            ahead.pop()
            if number == company:
                return values

    archive = zipfile.ZipFile(tool.ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    counts: Counter = Counter()
    by_item = {mode: defaultdict(Counter) for mode in ("none", "agreeing reports")}
    currencies_of_rows: dict[str, set[str]] = defaultdict(set)
    done = 0
    for company in covered:
        if arguments.limit and done >= arguments.limit:
            break
        done += 1
        old_items = before_items_of(company)
        member = members.get(company)
        if member is None:
            counts["companies without a file of tagged facts"] += 1
            continue
        facts = json.loads(archive.read(member)).get("facts", {})
        # ---- profit
        new_profit = profit_tool.profit_by_year(facts)
        old_profit = before_profit.get(company, {})
        counts["profit: fiscal years before"] += len(old_profit)
        counts["profit: fiscal years now"] += len(new_profit)
        for end, (value, unit, method) in old_profit.items():
            if end not in new_profit:
                counts["profit: fiscal years before that have no profit now (a calculated profit whose two facts come from two reports or begin on different days)"] += 1
                counts[f"profit: of those, by method {method[:1]}"] += 1
            elif abs(new_profit[end][0] - value) > tool.MONEY_TOLERANCE or new_profit[end][1] != unit:
                counts["profit: fiscal years with another value or unit now"] += 1
        counts["profit: fiscal years now that had no profit before"] += sum(end not in old_profit for end in new_profit)
        relations = profit_tool.relations_of_periods({end: value[5] for end, value in new_profit.items()})
        ends = sorted(new_profit)
        for end in ends:
            before_end, between, shared = relations[end]
            counts["periods: fiscal years with a fiscal year before among the listed periods (it ends at most 7 days from the day before they begin)"] += before_end != ""
            counts["periods: of those, fiscal years that begin on the day after the fiscal year before ends"] += between == 0
            counts["periods: fiscal years that share days with another listed period of the company"] += shared > 0
            counts["periods: of those, fiscal years that share 300 days or more"] += shared >= 300
            counts["periods: of those, fiscal years that share at most 7 days"] += 0 < shared <= 7
            counts["periods: fiscal years whose year of accrual is not the calendar year of the fiscal year end"] += profit_tool.year_of_accrual(new_profit[end][5], end)[0] != int(end[:4])
            if before_end and new_profit[before_end][1] == new_profit[end][1]:
                counts["periods: pairs 'this fiscal year against the fiscal year before', in one currency"] += 1
        counts["periods: companies with a period that shares days with another"] += any(relations[end][2] > 0 for end in ends)
        days = [dt.date.fromisoformat(end) for end in ends]
        for earlier_end, later_end, earlier_day, later_day in zip(ends, ends[1:], days, days[1:]):
            if 350 <= (later_day - earlier_day).days <= 380:
                counts["periods: pairs of fiscal year ends 350 to 380 days apart that follow each other in the table (the rule of the AI's earlier answer)"] += 1
                counts["periods: of those, pairs in which the earlier is the fiscal year before of the later"] += relations[later_end][0] == earlier_end
        labels = Counter(profit_tool.year_of_accrual(new_profit[end][5], end)[0] for end in ends)
        counts["periods: fiscal years that share their year of accrual with another fiscal year of the company"] += sum(count for count in labels.values() if count > 1)
        counts["periods: companies with such fiscal years"] += any(count > 1 for count in labels.values())
        # ---- items, both ways
        old_rows = defaultdict(dict)
        for (end, item), found in old_items.items():
            old_rows[end][item] = found
        counts["before: fiscal year ends with a value"] += len(old_rows)
        counts["before: values"] += len(old_items)
        for end, items in old_rows.items():
            if "C02" in items:
                assets = items["C02"]
                counts["before: rows with total assets below zero"] += assets[0] < 0
                if "C03" in items and items["C03"][1] == assets[1]:
                    counts["before: rows with equity above total assets"] += items["C03"][0] > assets[0] + tool.MONEY_TOLERANCE
                if "C12" in items and items["C12"][1] == assets[1] and items["C12"][2] != tool.C12_GROSS_TAG:
                    counts["before: rows with physical assets, net, above total assets"] += items["C12"][0] > assets[0] + tool.MONEY_TOLERANCE
            money_units = {found[1] for item, found in items.items() if tool.unit_fits(found[1], "money") and not item.startswith("C10")}
            counts["before: rows with money values in more than one unit"] += len(money_units) > 1
            dates = {found[4] for item, found in items.items() if item != "C10_cover_page_count"}
            counts["before: rows whose values come from reports filed on different days"] += len(dates) > 1
        for mode in ("none", "agreeing reports"):
            rows, set_aside, outcomes = tool.item_values(facts, commitment_totals, mode)
            new_items = {(row[0], row[1]): row for row in rows}
            ends_now = {row[0] for row in rows}
            counts[f"now ({mode}): fiscal year ends with a value"] += len(ends_now)
            counts[f"now ({mode}): values"] += len(rows)
            counts[f"now ({mode}): values set aside because they stand in another unit than the row's currency"] += len(set_aside)
            counts[f"now ({mode}): companies with a value set aside"] += bool(set_aside)
            counts[f"now ({mode}): fiscal years corrected by reading another annual report"] += sum(outcome[1] == tool.CORRECTED for outcome in outcomes)
            counts[f"now ({mode}): fiscal years left out"] += sum(outcome[1] == tool.LEFT_OUT_ROW for outcome in outcomes)
            counts[f"now ({mode}): companies with a fiscal year left out"] += any(outcome[1] == tool.LEFT_OUT_ROW for outcome in outcomes)
            for outcome in outcomes:
                for name in outcome[2].split("; "):
                    counts[f"now ({mode}): {'corrected' if outcome[1] == tool.CORRECTED else 'left out'}, contradiction '{name}'"] += 1
            counts[f"now ({mode}): values read from another annual report than the row's"] += sum("read from another annual report" in row[9] for row in rows)
            counts[f"now ({mode}): fiscal year ends that had a value before and have none now"] += len(set(old_rows) - ends_now)
            counts[f"now ({mode}): of those, fiscal year ends left out as contradictory"] += len((set(old_rows) - ends_now) & {outcome[0] for outcome in outcomes if outcome[1] == tool.LEFT_OUT_ROW})
            for key, old in old_items.items():
                item = "C08 (any family)" if key[1].startswith("C08 total: ") else key[1]
                new = new_items.get(key)
                if new is None:
                    by_item[mode][item]["before only"] += 1
                elif abs(new[2] - old[0]) <= tool.MONEY_TOLERANCE and new[3] == old[1]:
                    by_item[mode][item]["same value"] += 1
                else:
                    by_item[mode][item]["another value or unit"] += 1
                if new is not None and key[1] == "C12":
                    counts[f"now ({mode}): C12 was a net tag before and is the gross tag now"] += old[2] != tool.C12_GROSS_TAG and new[5] == tool.C12_GROSS_TAG
                if new is not None and key[1] == "C07":
                    counts[f"now ({mode}): C07 was a main tag before and is the largest of the family now"] += old[3].startswith("read") and new[6].startswith("largest")
            for key, new in new_items.items():
                item = "C08 (any family)" if key[1].startswith("C08 total: ") else key[1]
                by_item[mode][item]["now only"] += key not in old_items
            if mode == "none":
                by_end = defaultdict(dict)
                for row in rows:
                    by_end[row[0]][row[1]] = row
                for end, items in by_end.items():
                    reports = {row[10] for item, row in items.items() if item != "C10_cover_page_count"}
                    counts["now (none): rows whose values come from more than one report (must be 0)"] += len(reports) > 1
                    units = {row[3] for item, row in items.items() if tool.unit_fits(row[3], "money") and not item.startswith("C10")}
                    counts["now (none): rows with money values in more than one unit (must be 0)"] += len(units) > 1
                    currencies_of_rows[company] |= {unit for unit in units if tool.is_currency(unit)}
                    profit = new_profit.get(end)
                    if profit is not None:
                        counts["now (none): rows with a profit"] += 1
                        counts["now (none): of those, rows read from the report of the profit"] += reports == {profit[6]}
                        counts["now (none): of those, rows in another currency than the profit"] += bool(units) and units != {profit[1]}
                        starts = {row[11] for row in items.values() if row[11]}
                        counts["now (none): rows with a profit and a year fact"] += bool(starts)
                        counts["now (none): of those, rows in which a year fact begins on another day than the profit's period"] += bool(starts) and starts != {profit[5]}
        currencies_of_rows[company] |= {value[1] for value in new_profit.values() if tool.is_currency(value[1])}
    counts["now (none): companies whose rows and profits stand in more than one currency over the fiscal years"] = sum(len(units) > 1 for units in currencies_of_rows.values())
    print(f"companies | covered {len(covered)} | read {done}")
    for label in sorted(counts):
        print(f"count | {label} | {counts[label]}")
    for mode in by_item:
        for item in sorted(by_item[mode]):
            c = by_item[mode][item]
            print(f"item ({mode}) | {item} | same value {c['same value']} | another value or unit {c['another value or unit']} | before only {c['before only']} | now only {c['now only']}")
        total = Counter()
        for c in by_item[mode].values():
            total.update(c)
        print(f"item ({mode}) | ALL ITEMS | same value {total['same value']} | another value or unit {total['another value or unit']} | before only {total['before only']} | now only {total['now only']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

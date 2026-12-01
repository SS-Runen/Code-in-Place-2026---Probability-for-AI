#!/usr/bin/env python3
"""Finds the companies that leave the list of targets under the student's orders of 2026-11-30 and 2026-12-01, and keeps the list of them: stage 6b of `Data collection pipeline.md`.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 20:48 (decision record, entry 459); rule R3 and the reading of the table of values set aside were added the same day at the student's order of 21:42
(entry 461); rules R4 and R5 on 2026-12-01 at the student's answer of 07:22 (entry 465). The rules are the student's; how each is read is the AI's and is written out here and in those entries.

The rules
  R1  The company's reporting currency changes over its fiscal years. Read as: the profit by fiscal year of stage 4 (`Processed data/Company profit/profit by company and year.tsv`) stands in more than one currency
      over the company's fiscal years. The pipeline converts no currency of a company's values (the one conversion it has is of the largest total assets into U.S. dollars, for the size of a company), so a model would
      get values that differ because the currency differs. The student's words: "remove companies that do that (155 as per your review) from the list of targets".
  R2  A purchase obligation of stage 6 (an item whose name begins "C08 total: purchase obligations") is tagged in a unit that is no currency (a number of aircraft, for example). Such a value cannot be turned into an amount
      from what is on disk. The student's words: "remove the companies associated to those obligations and ensure they are never included in the data collection pipeline in the future". Since 2026-11-30 stage 6 writes a
      value in another unit than the row's currency into `values in another unit than the row's currency.tsv` and not into the table of item values, so the rule reads both tables.
  R3  The company uses more than one currency over its fiscal years in another way than R1: the money values of its fiscal years (the profit of stage 4 and the items of stage 6) stand in more than one currency, taken
      over all its fiscal years. The student's words (entry 461): "remove the companies that use more than one currency over fiscal years from the possibility of being considered for data collection or augmentation."
      Since stage 6 reads every value of a fiscal year from one annual report in one currency, such a company is one whose reports are in different currencies in different fiscal years.

  R4  An annual report states a money value only in another currency than the currency of its row, and no other filing of the company states the item in the row's currency: stage 6 set the value aside
      (`values in another unit than the row's currency.tsv`). The pipeline converts no currency, so the value cannot be brought into the one measure of its row.
  R5  A money item other than a purchase obligation is tagged in a unit that is no currency. Such a value cannot be turned into an amount either.
      R4 and R5 are rules since 2026-12-01. The student's words (entry 465), in answer to the AI's question whether one fiscal year in another currency removes the whole company or only that year:
      "Remove the company if there are financial data values that cannot be converted into one universal measure by the pipeline." The AI reads "one universal measure" as one measure for all values of the
      company: its one currency, in which the measures of two values (which are free of the currency) are built. It does not read it as U.S. dollars for all companies: a company that reports every value in one
      other currency stays. From 2026-11-30 to that answer the two classes were counted for the student under the names M3 and M4 and no company left under them; the function below still returns them under those names.

  R6  Every fiscal year end of the company was left out by stage 6: in every annual report its values cannot be true together (total assets below zero, equity above total assets, or physical assets, net, above
      total assets), no later report and not the balance sheet of the report itself says which value is wrong, and so the company has no row in the tables of measures. The student's words (entry 465), on the
      five covered companies that had no row left on 2026-11-30: "The five covered companies with no row left should stay as targets if there are no errors, omissions, defects, low information gain filtering, or
      other rules that disqualify them." The AI reads an error of every fiscal year end that the files on disk cannot correct as an error that disqualifies: a company without a row adds nothing to a table or a
      model, and as a target it could only cost requests or tokens. Read from `fiscal years corrected or left out.tsv` of stage 6, the profit table and the item table.

The list: `Companies left out of the collection.tsv` at the top of the variant, one row for each company, in git. This program only ever adds rows. A company once listed stays listed, because after it has left the
coverage stage 6 no longer reads it, and the rules could then not find it again: without a list that is kept, the company would come back at the next run. Only the student takes a row out; the coverage is then built anew.

Where it stands in the pipeline. After stage 4 (R1 needs the profit table, which holds every company of the list of companies) and after stage 6 (R2 and R3 need the tables of stage 6, which hold the covered companies).
If the list grew, `General tools/collection_coverage.py build --covered-set-may-change` is run again; the coverage reads the list, and a listed company is not covered. Every stage that spends requests or tokens (7, 9 and 13)
reads the coverage, so a listed company costs none of either. Stage 4 itself passes a listed company over. This program sends no request and starts no agent: its tables come from the SEC's bulk file on disk.

Commands (run from the variant folder with python -I -B):
  find            prints what the rules find in the tables on disk and what is new against the list; writes nothing
  find --write    also adds the new companies to the list
  show            prints the list's counts by rule
  take-out        takes the companies of the list out of the data sets that hold a row for every company: the list of companies of stage 1 (`Processed data/Company list/companies.tsv`) and the units of the master
                  split (`Data splits/master/units.csv`, through `split_tool.py take-out`, which decides no side again and keeps the units taken out, with the side they had, in a file beside it).
                  Without --overwrite it only prints what it would do. The earlier list of companies is kept beside the new one under a name that says what it is. The student's words (entry 461): "The companies and their
                  associated training or test data rows are to be removed", "Remove all their data from the masterlist and other data set files". What it does not touch: the files as downloaded (the student's rule of
                  entry 234: a dropped company's source files need not be removed, they are marked as dropped; this list is the mark), and tables kept from earlier builds.
Bounds: the profit table (about 13 MB) and the item table (about 25 MB packed) are read row by row; per company a few sets of currencies are kept. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
LIST = PROJECT / "Companies left out of the collection.tsv"
PROFIT_TABLE = PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"
COMPANY_LIST = PROJECT / "Processed data" / "Company list" / "companies.tsv"
SPLITS_FOLDER = PROJECT / "Data splits"
TAKE_OUT_REASON = "left out of the collection: a row of `Companies left out of the collection.tsv`"
TAKE_OUT_DECIDED_BY = "the student; decision record, entries 459, 461 and 465"
ITEM_TABLE = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"
SET_ASIDE_TABLE = ITEM_TABLE.parent / "values in another unit than the row's currency.tsv"
OUTCOMES_TABLE = ITEM_TABLE.parent / "fiscal years corrected or left out.tsv"
LIST_COLUMNS = ["company_number", "rule", "evidence", "found_on", "found_in", "ordered_in"]
RULE_PROFIT = "R1 the profit by fiscal year stands in more than one currency over the fiscal years"
RULE_UNIT = "R2 a purchase obligation is tagged in a unit that is no currency"
RULE_CURRENCIES = "R3 the money values of the fiscal years (the profit or another item) stand in more than one currency"
RULE_SET_ASIDE = "R4 an annual report states a money value only in another currency than the currency of its row, and no other filing states the item in the row's currency"
RULE_OTHER_UNIT = "R5 a money item other than a purchase obligation is tagged in a unit that is no currency"
RULE_NO_ROW = "R6 every fiscal year end of the company holds values that cannot be true together, and the files on disk do not say which value is wrong: the company has no row"
ORDER = "decision record, entry 459 (the student's order of 2026-11-30, 20:48)"
ORDER_OF = {RULE_CURRENCIES: "decision record, entry 461 (the student's order of 2026-11-30, 21:42)", RULE_SET_ASIDE: "decision record, entry 465 (the student's answer of 2026-12-01, 07:22)",
            RULE_OTHER_UNIT: "decision record, entry 465 (the student's answer of 2026-12-01, 07:22)", RULE_NO_ROW: "decision record, entry 465 (the student's answer of 2026-12-01, 07:22)"}   # a rule that is not named here was ordered in ORDER
PURCHASE_OBLIGATION = "C08 total: purchase obligations"
MAX_ROWS = 5_000_000


def is_currency(unit: str) -> bool:
    """A unit of three capital letters, as currency codes are written. Pure."""
    return re.fullmatch(r"[A-Z]{3}", unit) is not None


def is_a_money_unit(unit: str) -> bool:
    """A unit that stage 6 takes as the unit of a money item: no ratio, not shares, not a pure number. Pure."""
    return "/" not in unit and unit not in ("shares", "pure")


def spans(units_by_end: dict[str, str]) -> str:
    """For each currency of a company the fiscal year ends it covers, as text: 'CAD 2010-12-31 to 2013-12-31 (4); USD 2014-12-31 to 2024-12-31 (11)'. Pure."""
    by_unit: dict[str, list[str]] = defaultdict(list)
    for end, unit in units_by_end.items():
        by_unit[unit].append(end)
    return "; ".join(f"{unit} {min(ends)} to {max(ends)} ({len(ends)})" for unit, ends in sorted(by_unit.items(), key=lambda pair: (min(pair[1]), pair[0])))


def rule_profit(profit_rows) -> dict[str, str]:
    """{company: evidence} for rule R1 from the rows of the profit table (company_number, fiscal_year_end, unit). Pure."""
    by_company: dict[str, dict[str, str]] = defaultdict(dict)
    for row in profit_rows:
        by_company[row["company_number"]][row["fiscal_year_end"]] = row["unit"]
    return {company: "profit in " + spans(ends) for company, ends in by_company.items() if len(set(ends.values())) > 1}


def rules_of_the_items(item_rows, profit_rows=(), set_aside_rows=()) -> tuple[dict[str, str], dict[str, str], dict[str, dict[str, str]]]:
    """({company: evidence} for rule R2, {company: evidence} for rule R3, {company: {M3 or M4: evidence}}; M3 is the class of rule R5 and M4 the class of rule R4, under the names they had while they were only counted). Pure.
    item_rows: the rows of the item table (company_number, fiscal_year_end, item, value, unit). profit_rows: the rows of the profit table (company_number, fiscal_year_end, unit).
    set_aside_rows: the rows of stage 6's table of values in another unit than the row's currency (the same columns). Rule R3 holds every company with more than one currency, also a company of rule R1;
    the caller gives R1 the first place."""
    not_a_currency: dict[str, list[str]] = defaultdict(list)
    other_unit: dict[str, list[str]] = defaultdict(list)
    set_aside: dict[str, list[str]] = defaultdict(list)
    of_year: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))          # company -> fiscal year end -> currencies
    for source, rows in (("item", item_rows), ("set aside", set_aside_rows)):
        for row in rows:
            unit = row["unit"]
            if not is_a_money_unit(unit):
                continue
            text_of_the_value = f"{row['item']}, fiscal year end {row['fiscal_year_end']}: {row['value']} {unit}"
            if not is_currency(unit):
                (not_a_currency if row["item"].startswith(PURCHASE_OBLIGATION) else other_unit)[row["company_number"]].append(text_of_the_value)
            elif source == "set aside":
                set_aside[row["company_number"]].append(text_of_the_value)
            else:
                of_year[row["company_number"]][row["fiscal_year_end"]].add(unit)
    for row in profit_rows:
        if is_currency(row["unit"]):
            of_year[row["company_number"]][row["fiscal_year_end"]].add(row["unit"])
    by_currencies: dict[str, str] = {}
    for company, years in of_year.items():
        currencies = sorted({unit for units in years.values() for unit in units})
        if len(currencies) > 1:
            by_currencies[company] = "values in " + "; ".join(f"{unit} {min(ends)} to {max(ends)} ({len(ends)})" for unit, ends in ((unit, [end for end, units in years.items() if unit in units]) for unit in currencies))
    counted: dict[str, dict[str, str]] = defaultdict(dict)
    for company, found in other_unit.items():
        counted[company]["M3"] = "; ".join(found[:3])
    for company, found in set_aside.items():
        counted[company]["M4"] = f"{len(found)} values set aside; for example {found[0]}"
    return {company: "; ".join(found) for company, found in not_a_currency.items()}, by_currencies, dict(counted)


def rule_no_row(profit_rows, item_rows, outcome_rows) -> dict[str, str]:
    """{company: evidence} for rule R6: the companies of which stage 6 left out a fiscal year end and whose every fiscal year end, of the profit table and of the item table, is one that stage 6 left out. Pure.
    profit_rows, item_rows: rows with company_number and fiscal_year_end. outcome_rows: the rows of stage 6's table of fiscal years corrected or left out (company_number, fiscal_year_end, outcome, contradictions).
    The item table holds no value for a fiscal year end that was left out, so a company with any row in it has a fiscal year end that was not left out."""
    left_out: dict[str, dict[str, str]] = defaultdict(dict)
    for row in outcome_rows:
        if row["outcome"].startswith("left out"):
            left_out[row["company_number"]][row["fiscal_year_end"]] = row["contradictions"]
    ends: dict[str, set[str]] = defaultdict(set)
    for rows in (profit_rows, item_rows):
        for row in rows:
            if row["company_number"] in left_out:
                ends[row["company_number"]].add(row["fiscal_year_end"])
    return {company: "; ".join(f"fiscal year end {end}: {what}" for end, what in sorted(by_end.items())) for company, by_end in left_out.items() if ends[company] <= set(by_end)}


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def read_list(path: Path = LIST) -> dict[str, dict[str, str]]:
    """{company number: its row} of the list; an absent file is an empty list."""
    return {row["company_number"]: row for row in table(path)} if path.is_file() else {}


def new_rows(found: dict[str, tuple[str, str, str]], listed: dict[str, dict], now: str) -> list[dict[str, str]]:
    """The rows to add: the companies found that the list does not hold, in the order of their numbers. found: {company: (rule, evidence, table it was found in)}. Pure."""
    return [{"company_number": company, "rule": rule, "evidence": evidence, "found_on": now, "found_in": source, "ordered_in": ORDER_OF.get(rule, ORDER)}
            for company, (rule, evidence, source) in sorted(found.items(), key=lambda pair: int(pair[0])) if company not in listed]


def command_find(arguments: argparse.Namespace) -> int:
    list_path, profit_path, item_path, set_aside_path, outcomes_path = Path(arguments.list), Path(arguments.profit_table), Path(arguments.item_table), Path(arguments.set_aside_table), Path(arguments.outcomes_table)
    name_of = lambda path: str(path.relative_to(PROJECT)) if path.is_relative_to(PROJECT) else path.name
    listed = read_list(list_path)
    by_profit = rule_profit(table(profit_path))
    found = {company: (RULE_PROFIT, evidence, name_of(profit_path)) for company, evidence in by_profit.items()}
    by_unit, by_currencies, counted = ({}, {}, {})
    if item_path.is_file():
        by_unit, by_currencies, counted = rules_of_the_items(table(item_path), table(profit_path), table(set_aside_path) if set_aside_path.is_file() else ())
        for company, evidence in by_unit.items():
            found.setdefault(company, (RULE_UNIT, evidence, name_of(item_path) + (" and " + set_aside_path.name if set_aside_path.is_file() else "")))
        for company, evidence in by_currencies.items():
            found.setdefault(company, (RULE_CURRENCIES, evidence, name_of(item_path) + " and " + profit_path.name))
        for company, kinds in counted.items():   # R5 before R4 for a company under both: a unit that is no currency is the plainer case
            if "M3" in kinds:
                found.setdefault(company, (RULE_OTHER_UNIT, kinds["M3"], name_of(item_path)))
            if "M4" in kinds:
                found.setdefault(company, (RULE_SET_ASIDE, kinds["M4"], name_of(set_aside_path)))
        if not set_aside_path.is_file():
            print(f"note | the table of values set aside is not on disk (an item table written before 2026-11-30 22:00 has none) | {set_aside_path.name}")
        without_a_row = rule_no_row(table(profit_path), table(item_path), table(outcomes_path)) if outcomes_path.is_file() else {}
        for company, evidence in without_a_row.items():
            found.setdefault(company, (RULE_NO_ROW, evidence, name_of(outcomes_path)))
    else:
        without_a_row = {}
        print(f"note | the item table is not on disk, so the rules R2 and R3 and the counts M3 and M4 were not looked at | {item_path.name}")
    additions = new_rows(found, listed, time.strftime("%Y-%m-%d %H:%M"))
    only_other = [company for company in by_currencies if company not in by_profit]
    print(f"found | R1, profit in more than one currency over the fiscal years | companies {len(by_profit)} | of them not yet in the list {sum(1 for company in by_profit if company not in listed)}")
    print(f"found | R2, a purchase obligation in a unit that is no currency | companies {len(by_unit)} | of them not yet in the list {sum(1 for company in by_unit if company not in listed)}")
    for company, evidence in sorted(by_unit.items(), key=lambda pair: int(pair[0])):
        print(f"found | R2 | company {company} | {evidence}")
    print(f"found | R3, money values in more than one currency over the fiscal years, outside R1 | companies {len(only_other)} | of them not yet in the list {sum(1 for company in only_other if company not in listed)}")
    for company in sorted(only_other, key=int):
        print(f"found | R3 | company {company} | {by_currencies[company]}")
    for rule, kind, what in ((RULE_SET_ASIDE, "M4", "R4, a report states a money value only in another currency than its row's, and no other filing states the item in the row's currency"),
                             (RULE_OTHER_UNIT, "M3", "R5, a money item other than a purchase obligation in a unit that is no currency")):
        under = sorted((company for company, kinds in counted.items() if kind in kinds), key=int)
        print(f"found | {what} | companies {len(under)} | of them found under this rule and not under an earlier one {sum(1 for company in under if found[company][0] == rule)} | of them not yet in the list {sum(1 for company in under if company not in listed)}")
        for company in under:
            if company not in listed:
                print(f"found | {rule[:2]} | company {company} | {counted[company][kind]}")
    print(f"found | R6, every fiscal year end left out by stage 6, so that the company has no row | companies {len(without_a_row)} | of them not yet in the list {sum(1 for company in without_a_row if company not in listed)}")
    for company, evidence in sorted(without_a_row.items(), key=lambda pair: int(pair[0])):
        if company not in listed:
            print(f"found | R6 | company {company} | {evidence}")
    print(f"list | {list_path.name} | rows before {len(listed)} | rows to add {len(additions)} | rows of the list that the rules no longer find (they stay: the list only grows) {sum(1 for company in listed if company not in found)}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to add the new companies to the list")
        return 0
    if additions or not list_path.is_file():
        is_new = not list_path.is_file()
        with open(list_path, "a", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=LIST_COLUMNS, delimiter="\t", lineterminator="\n")
            if is_new:
                writer.writeheader()
            writer.writerows(additions)
    print(f"written | {list_path.name} | rows now {len(listed) + len(additions)}")
    return 0


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def without_listed(lines: list[str], listed: set[str]) -> tuple[list[str], int]:
    """(the lines of a tab-separated table without the rows whose first cell is a listed company; the number of rows taken out). The first line is the header and stays. Pure."""
    kept = [lines[0]] + [line for line in lines[1:] if line.split("\t", 1)[0] not in listed]
    return kept, len(lines) - len(kept)


def command_take_out(arguments: argparse.Namespace) -> int:
    list_path, company_list, splits_folder = Path(arguments.list), Path(arguments.company_list), Path(arguments.splits_folder)
    listed = set(read_list(list_path))
    with open(company_list, encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    kept, taken = without_listed(lines, listed)
    print(f"list of companies | {company_list.name} | rows {len(lines) - 1} | of companies left out {taken} | rows without them {len(kept) - 1}")
    if taken and not arguments.overwrite:
        print("dry run | nothing was written; pass --overwrite to write the list of companies without them and to take them out of the master split")
    elif taken:
        now = time.strftime("%Y-%m-%d %H.%M")
        earlier = company_list.with_name(f"{company_list.stem} (as it stood until {now}, with the {taken} companies that were then taken out as left out; superseded).tsv")
        record_file = company_list.with_name(company_list.name + " record.json")
        earlier_sha = sha256_of(company_list)
        company_list.rename(earlier)
        if record_file.is_file():
            record_file.rename(earlier.with_name(earlier.name + " record.json"))
        with open(company_list, "w", encoding="utf-8", newline="") as handle:
            handle.write("\n".join(kept) + "\n")
        record = {"what": "the list of companies of stage 1 without the companies of the list of companies left out; the rows that stay are unchanged", "table": company_list.name, "rows": len(kept) - 1, "sha256": sha256_of(company_list),
                  "rows_taken_out": taken, "earlier_table": earlier.name, "earlier_sha256": earlier_sha, "list_of_companies_left_out_sha256": sha256_of(list_path), "decided_by": TAKE_OUT_DECIDED_BY,
                  "code": Path(__file__).name, "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
        record_file.write_text(json.dumps(record, indent=1), encoding="utf-8")
        print(f"written | {company_list.name} | rows {len(kept) - 1} | the earlier table is kept as | {earlier.name}")
    spec = importlib.util.spec_from_file_location("split_tool", Path(__file__).resolve().parent / "split_tool.py")
    split_tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(split_tool)
    if not (splits_folder / arguments.split_name / "units.csv").is_file():
        print(f"split | {arguments.split_name} | no units file under {splits_folder.name}; nothing to take out")
        return 0
    return split_tool.command_take_out(argparse.Namespace(splits_folder=str(splits_folder), split_name=arguments.split_name, list=str(list_path), unit_column="company_number", delimiter="\t",
                                                          reason=TAKE_OUT_REASON, decided_by=TAKE_OUT_DECIDED_BY, overwrite=arguments.overwrite)) if arguments.overwrite else \
        print(f"split | {arguments.split_name} | units of the split that are companies left out | {len(listed & set(split_tool.read_sides(splits_folder / arguments.split_name)))}") or 0


def command_show(arguments: argparse.Namespace) -> int:
    listed = read_list(Path(arguments.list))
    by_rule = Counter(row["rule"] for row in listed.values())
    print(f"list | {Path(arguments.list).name} | companies {len(listed)}")
    for rule, count in sorted(by_rule.items()):
        print(f"list | {rule} | {count}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("find", "show", "take-out"):
        sub = commands.add_parser(name)
        sub.add_argument("--list", default=str(LIST), help="another path only in tests")
        if name == "take-out":
            sub.add_argument("--overwrite", action="store_true", help="write the list of companies and the units of the split without the companies left out; without it nothing is written")
            sub.add_argument("--company-list", default=str(COMPANY_LIST), help="another path only in tests")
            sub.add_argument("--splits-folder", default=str(SPLITS_FOLDER), help="another path only in tests")
            sub.add_argument("--split-name", default="master")
        if name == "find":
            sub.add_argument("--write", action="store_true", help="add the new companies to the list; without it nothing is written")
            sub.add_argument("--profit-table", default=str(PROFIT_TABLE), help="another path only in tests")
            sub.add_argument("--item-table", default=str(ITEM_TABLE), help="another path only in tests")
            sub.add_argument("--set-aside-table", default=str(SET_ASIDE_TABLE), help="stage 6's table of values in another unit than the row's currency; another path only in tests")
            sub.add_argument("--outcomes-table", default=str(OUTCOMES_TABLE), help="stage 6's table of fiscal years corrected or left out; another path only in tests")
    arguments = parser.parse_args(argv)
    return {"find": command_find, "show": command_show, "take-out": command_take_out}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())

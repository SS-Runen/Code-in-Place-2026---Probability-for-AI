#!/usr/bin/env python3
"""Numeric checks of `Profit text search results.md`. Written by the AI (Claude Fable 5.2) on 2026-11-25.

Every number in the document that is followed by an id in square brackets, such as 2,244 [P20], is counted again here from
the tables on disk and compared. With --planted-errors each counted value is raised by one, and every check must then fail;
this shows that the checks can fail.

Reads (streams, row by row): the list of companies, the two profit tables, and the tables of the text search.
Output: id | what | in the document | computed | pass or FAIL. Exit code 1 on a failure (or, with --planted-errors, on a
planted error that was not detected).
Run: python -I -B Checks/check_profit_text_search.py [--planted-errors]
"""
from __future__ import annotations

import argparse
import collections
import csv
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PROFIT = PROJECT / "Processed data" / "Company profit"
SEARCH = PROFIT / "Text search"
DOCUMENT = PROJECT / "Profit text search results.md"


def read(path: Path):
    csv.field_size_limit(10 ** 8)
    with open(path, newline="", encoding="utf-8") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def distinct(path: Path, column: str) -> set[str]:
    return {row[column] for row in read(path)}


def computed_values() -> dict[str, tuple[str, int]]:
    values: dict[str, tuple[str, int]] = {}
    companies = distinct(PROJECT / "Processed data" / "Company list" / "companies.tsv", "company_number")
    with_year = distinct(PROFIT / "profit by company and year.tsv", "company_number")
    other_only = distinct(PROFIT / "profit for other periods.tsv", "company_number") - with_year
    values["P1"] = ("companies in the list", len(companies))
    values["P2"] = ("companies with a tagged profit for at least one fiscal year", len(with_year))
    values["P3"] = ("companies with a tagged profit for other periods only", len(other_only))
    values["P4"] = ("companies with a tagged profit of either kind", len(with_year | other_only))
    values["P5"] = ("companies without a tagged profit", len(companies - with_year - other_only))
    searched = distinct(SEARCH / "companies for the text search.tsv", "cik")
    values["P6"] = ("companies in the text search", len(searched))
    values["P7"] = ("companies without a tagged profit that are not in the text search", len(companies - with_year - other_only) - len(searched))
    first = collections.Counter()
    for row in read(SEARCH / "results.tsv"):
        first["found" if row["outcome"].startswith("bottom line found") else "none" if row["outcome"].startswith("no bottom line") else "not fetched"] += 1
    values["P10"] = ("first run: bottom line found", first["found"])
    values["P11"] = ("first run: none found", first["none"])
    values["P12"] = ("first run: not fetched", first["not fetched"])
    second = collections.Counter()
    for row in read(SEARCH / "results of the second fetch.tsv"):
        second["found" if row["outcome"].startswith("bottom line found") else "other"] += 1
    values["P13"] = ("second fetch: companies", sum(second.values()))
    values["P14"] = ("second fetch: bottom line found", second["found"])
    classes = collections.Counter()
    groups = collections.Counter()
    for row in read(SEARCH / "companies by class.tsv"):
        classes[row["class"]] += 1
        if not row["class"].startswith("bottom line"):
            groups[row["group"]] += 1
    values["P20"] = ("classes that begin 'bottom line'", sum(count for name, count in classes.items() if name.startswith("bottom line")))
    values["P21"] = ("class: plain row", classes["bottom line in the text, plain row"])
    values["P22"] = ("class: confirmed by reading", classes["bottom line in the text, confirmed by reading"])
    values["P23"] = ("class: under another name, confirmed by reading", classes["bottom line in the text under another name, confirmed by reading"])
    values["P24"] = ("class: under a name the search missed", classes["bottom line in the text under a name the search missed"])
    values["P30"] = ("companies in the list of no profit found", sum(count for name, count in classes.items() if not name.startswith("bottom line")))
    values["P31"] = ("class: not opened one by one", classes["no bottom line seen: not opened one by one"])
    values["P32"] = ("class: no bottom line seen in the report read", classes["no bottom line seen in the report read"])
    values["P33"] = ("class: liquidation basis", classes["no bottom line seen: statements on the liquidation basis"])
    values["P34"] = ("class: no financial statements", classes["no bottom line seen: the report holds no financial statements"])
    values["P35"] = ("class: no profit figure seen", classes["no profit figure seen"])
    values["P36"] = ("class: not settled", classes["not settled"])
    values["P37"] = ("class: report larger than 80 MB", classes["not read: the report is larger than 80 MB"])
    values["P38"] = ("rows of the list file", sum(1 for _ in read(SEARCH / "companies with no profit found (list only, nothing was cut).tsv")))
    values["P40"] = ("list, group: 10-K filer without tagged facts", groups["no tagged facts: 10-K filer"])
    values["P41"] = ("list, group: tagged facts but no profit", groups["tagged facts but no profit for any period"])
    values["P42"] = ("list, group: asset-backed sample", groups["no tagged facts: asset-backed issuer (sample of 30)"])
    values["P43"] = ("list, groups: foreign filer and 10-Q only", groups["no tagged facts: foreign filer"] + groups["no tagged facts: 10-Q only"])
    values["P50"] = ("companies with a profit by tag or in the text", len(with_year | other_only) + values["P20"][1])
    values["P51"] = ("judgements after reading, rows", sum(1 for _ in read(PROJECT / "Ad hoc" / "2026-11-25 Profit search" / "judgements after reading.tsv")))
    return values


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--planted-errors", action="store_true")
    arguments = parser.parse_args()
    in_document = {tag: int(number.replace(",", "")) for number, tag in re.findall(r"(\d[\d,]*) \[(P\d+)\]", DOCUMENT.read_text(encoding="utf-8"))}
    values = computed_values()
    failures = 0
    for tag, (what, value) in values.items():
        if arguments.planted_errors:
            value += 1
        passed = in_document.get(tag) == value
        failures += not passed
        print(f"{tag} | {what} | {in_document.get(tag)} | {value} | {'pass' if passed else 'FAIL'}")
    missing = sorted(set(in_document) - set(values))
    if arguments.planted_errors:
        print(f"planted errors | {len(values)} | not detected | {len(values) - failures}")
        return 1 if failures != len(values) else 0
    print(f"checks | {len(values)} | failures | {failures} | ids in the document without a check | {missing}")
    return 1 if failures or missing else 0


if __name__ == "__main__":
    sys.exit(main())

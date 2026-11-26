#!/usr/bin/env python3
"""Joins the quarterly extracts of the SEC statement files per company.

Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order of entry 246 (complete the search for all quarters).

Input: the tables that `extract_from_statement_files.py` wrote into `Processed data/Statement files/` (one set per quarter) and `Processed data/Company list/companies.tsv`.

Output, into `Processed data/Statement files joined/` (nothing is replaced; the program refuses if an output exists):
- `items by company.tsv`: one row per company number and class of item, with the number of value rows found under a standard tag of the company's own report, under a tag the company made, and as a further registrant in the report of another company (a combined report), the first and last date of the values, and the number of quarterly files with a value.
- `states by company.tsv`: one row per company of the company list, one column per class, with one of: "standard tag", "tag made by the company", "as a further registrant in a combined report", "not found", and, for companies that are in no statement file at all, "company not in the statement files".
- `further registrants matched by name.tsv`: how each name of a further registrant was tied to a company number, with the method.

How a further registrant is tied to a company number: the value rows of a combined report name the further registrant by a name written without spaces; the filing names the company numbers of its further registrants. The name is compared with the names of those companies in the company list (all names a company had), after both are put in lower case, stripped of everything but letters and digits, and four word forms are shortened (company, corporation, incorporated, limited). Endings such as "LLC", "Inc", "Co", "Member" and a mark of the state ("/DE/") are removed too. Methods, in this order: "equal name"; "similar name" (the most similar name of the filing's further registrants, ratio of at least 0.9 by `difflib.SequenceMatcher`, and no second one as similar); else "not tied". A first version (run at 00:00 on 2026-11-26) used a ratio of 0.8 and a method "only one left"; a sample of its ties showed wrong ones (a name "Subsidiaries" tied to a company; "Hawaii Electric Light" tied to "Hawaiian Electric"), so both were removed. Names of the form EBP001 are benefit plans, not companies, and are counted apart.

Bounds: every file is read line by line; what is held in memory is one small record per company and class (at most MAX_RECORDS) and one per name of a further registrant per filer (at most MAX_NAMES).
"""
from __future__ import annotations

import argparse
import csv
import difflib
import gzip
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SOURCE = PROJECT / "Processed data" / "Statement files"
TARGET = PROJECT / "Processed data" / "Statement files joined"
COMPANIES = PROJECT / "Processed data" / "Company list" / "companies.tsv"
CLASSES = ["total_assets", "total_liabilities_and_equity", "total_liabilities", "equity", "physical_assets", "revenue", "interest_or_investment_income", "net_income", "cash_from_operations", "capital_expenditure", "shares"]
MAX_RECORDS = 1_000_000
MAX_NAMES = 200_000
SHORT_FORMS = (("corporation", "corp"), ("incorporated", "inc"), ("company", "co"), ("limited", "ltd"))
BENEFIT_PLAN = re.compile(r"^EBP\d+$")
STATE_MARK = re.compile(r"\s*/[A-Za-z]{2,3}/?$")  # a mark of the state at the end of a name in the SEC's list, as in "CO /DE/"
ENDINGS = ("member", "consolidated", "llc", "inc", "corp", "co", "ltd", "lp")
GENERIC = {"subsidiaries", "subsidiary", "parentcompany", "parent", "partnershipinterest", "guarantorsubsidiaries", "nonguarantorsubsidiaries", "issuer", "guarantor"}


def squash(name: str) -> str:
    """Lower case, letters and digits only, four word forms shortened, a leading "the" removed."""
    text = re.sub(r"[^a-z0-9]", "", STATE_MARK.sub("", name.strip()).lower())
    for long_form, short_form in SHORT_FORMS:
        text = text.replace(long_form, short_form)
    text = text[3:] if text.startswith("the") and len(text) > 6 else text
    changed = True
    while changed:
        changed = False
        for ending in ENDINGS:
            if text.endswith(ending) and len(text) > len(ending) + 3:
                text, changed = text[:-len(ending)], True
    return text


def tie_names(names: list[str], candidates: dict[str, list[str]]) -> dict[str, tuple[str, str]]:
    """Ties each name of a further registrant to one of the candidate company numbers. `candidates` maps a company number to its names. Returns name -> (company number or "", method)."""
    result: dict[str, tuple[str, str]] = {}
    squashed = {number: {squash(n) for n in own_names} for number, own_names in candidates.items()}
    free = set(candidates)
    for name in names:
        if BENEFIT_PLAN.match(name):
            result[name] = ("", "benefit plan, not a company")
            continue
        hits = [number for number in sorted(free) if squash(name) in squashed[number]]
        if len(hits) == 1:
            result[name] = (hits[0], "equal name")
            free.discard(hits[0])
    for name in names:
        if name in result:
            continue
        scored = sorted(((max((difflib.SequenceMatcher(None, squash(name), other).ratio() for other in squashed[number]), default=0.0), number) for number in free), reverse=True)
        if squash(name) not in GENERIC and scored and scored[0][0] >= 0.9 and (len(scored) == 1 or scored[1][0] < scored[0][0]):
            result[name] = (scored[0][1], "similar name")
            free.discard(scored[0][1])
    for name in names:
        result.setdefault(name, ("", "not tied"))
    return result


def quarter_names() -> list[str]:
    return sorted(path.name[len("filings "):-len(".tsv")] for path in SOURCE.glob("filings *.tsv"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.parse_args()
    outputs = [TARGET / "items by company.tsv", TARGET / "states by company.tsv", TARGET / "further registrants matched by name.tsv"]
    for path in outputs:
        if path.exists():
            print(f"refused | the file exists; this program replaces nothing | {path.relative_to(PROJECT)}")
            return 2
    names_of: dict[str, list[str]] = {}
    order: list[str] = []
    latest_name: dict[str, str] = {}
    with open(COMPANIES, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            number = row["company_number"]
            order.append(number)
            latest_name[number] = row["latest_name"]
            names_of[number] = [row["latest_name"]] + [re.sub(r"\s*\[[^\]]*\]\s*$", "", part) for part in row["names_with_quarters"].split(";") if part.strip()]
    quarters = quarter_names()
    # Pass 1: the further registrants of each filing, and the names used for them in the value rows.
    further_of_filing: dict[str, list[str]] = {}
    filers: set[str] = set()
    for quarter in quarters:
        with open(SOURCE / f"filings {quarter}.tsv", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                filers.add(row["cik"])
                if row["aciks"].strip():
                    further_of_filing[row["adsh"]] = row["aciks"].split()
                    filers.update(row["aciks"].split())
    names_seen: dict[tuple[str, str], dict[str, int]] = {}  # (filer, name) -> {further registrants of the filings it stood in, as one text: count}
    for quarter in quarters:
        with gzip.open(SOURCE / f"labelled items {quarter}.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
            previous = None
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                if not row["coreg"]:
                    continue
                key = (row["adsh"], row["coreg"])
                if key == previous:
                    continue
                previous = key
                slot = (row["cik"], row["coreg"])
                if slot not in names_seen:
                    if len(names_seen) >= MAX_NAMES:
                        print("stopped | more names of further registrants than the bound MAX_NAMES")
                        return 3
                    names_seen[slot] = {}
                group = " ".join(further_of_filing.get(row["adsh"], []))
                names_seen[slot][group] = names_seen[slot].get(group, 0) + 1
    # Tie the names per filer, over the union of the further registrants its filings name.
    tied: dict[tuple[str, str], tuple[str, str]] = {}
    by_filer: dict[str, list[str]] = {}
    for filer, name in names_seen:
        by_filer.setdefault(filer, []).append(name)
    for filer, names in by_filer.items():
        numbers: set[str] = set()
        for name in names:
            for group in names_seen[(filer, name)]:
                numbers.update(group.split())
        numbers.discard(filer)
        candidates = {number: names_of.get(number, []) for number in sorted(numbers)}
        for name, answer in tie_names(sorted(names), candidates).items():
            tied[(filer, name)] = answer
    # Pass 2: the value rows.
    records: dict[tuple[str, str], list] = {}  # (company number, class) -> [standard, made, as further registrant, first date, last date, set of quarters]
    for quarter in quarters:
        with gzip.open(SOURCE / f"labelled items {quarter}.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                if row["coreg"]:
                    number = tied.get((row["cik"], row["coreg"]), ("", ""))[0]
                    column = 2
                    if not number:
                        continue
                else:
                    number = row["cik"]
                    column = 1 if row["made_by_the_company"] == "1" else 0
                key = (number, row["class"])
                record = records.get(key)
                if record is None:
                    if len(records) >= MAX_RECORDS:
                        print("stopped | more records than the bound MAX_RECORDS")
                        return 3
                    record = records[key] = [0, 0, 0, row["ddate"], row["ddate"], set()]
                record[column] += 1
                if row["ddate"] < record[3]:
                    record[3] = row["ddate"]
                if row["ddate"] > record[4]:
                    record[4] = row["ddate"]
                record[5].add(quarter)
    TARGET.mkdir(parents=True, exist_ok=True)
    with open(outputs[0], "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "class", "value_rows_under_a_standard_tag", "value_rows_under_a_tag_made_by_the_company", "value_rows_as_a_further_registrant", "first_date_of_a_value", "last_date_of_a_value", "quarterly_files_with_a_value"])
        for (number, name), record in sorted(records.items(), key=lambda item: (int(item[0][0]) if item[0][0].isdigit() else 0, item[0][1])):
            writer.writerow([number, name, record[0], record[1], record[2], record[3], record[4], len(record[5])])
    with open(outputs[1], "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "latest_name", "in_the_statement_files"] + CLASSES)
        for number in order:
            present = number in filers
            cells = []
            for name in CLASSES:
                record = records.get((number, name))
                if not present:
                    cells.append("company not in the statement files")
                elif record is None:
                    cells.append("not found")
                elif record[0]:
                    cells.append("standard tag")
                elif record[1]:
                    cells.append("tag made by the company")
                else:
                    cells.append("as a further registrant in a combined report")
            writer.writerow([number, latest_name[number], "yes" if present else "no"] + cells)
    with open(outputs[2], "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["filer_company_number", "name_of_the_further_registrant_in_the_value_rows", "tied_to_company_number", "latest_name_of_that_company", "method", "filings_with_this_name"])
        for (filer, name), (number, method) in sorted(tied.items(), key=lambda item: (int(item[0][0]) if item[0][0].isdigit() else 0, item[0][1])):
            writer.writerow([filer, name, number, latest_name.get(number, ""), method, sum(names_seen[(filer, name)].values())])
    methods: dict[str, int] = {}
    for _, method in tied.values():
        methods[method] = methods.get(method, 0) + 1
    print(f"quarters read | {len(quarters)}")
    print(f"companies of the list | {len(order)} | in a statement file as filer or further registrant | {sum(1 for number in order if number in filers)}")
    print(f"records of company and class | {len(records)}")
    for method, count in sorted(methods.items()):
        print(f"names of further registrants | {method} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

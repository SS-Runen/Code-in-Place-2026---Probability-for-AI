#!/usr/bin/env python3
"""Numeric checks of the document "Banks and insurers.md".

Written by the AI (Claude Fable 5.2) on 2026-11-25.

In the document a checked number is followed by an id in square brackets, for example "412 [K1]". This script computes
every such quantity again from the SEC's statement file for the third quarter of 2026 (downloaded through the gate,
unchanged; read as a stream, nothing unpacked) and compares it with the number in the document.

What is counted: for each group of companies (banks and lenders, insurers, other finance, all other companies) the
number of companies that filed a quarterly or annual report in the quarter, and how many of them report each of a
list of accounting tags in that report, for the whole company.

With --planted-errors the script changes each tagged number of the document in its last digit, in memory only, and
reports whether the check then fails. With --list it prints every id with its computed value.

Run:  python -I -B check_banks_and_insurers.py [--planted-errors | --list]
Output: id | in the document | computed | pass or FAIL. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENT = PROJECT / "Banks and insurers.md"
ARCHIVE = PROJECT / "Data downloads" / "SEC financial statement data sets" / "2026q3.zip"
MAX_LINES = 60_000_000
GROUPS = ("banks and lenders", "insurers", "other finance", "all other companies")
# Order of the tags fixes the ids: tag number i (from 0) and group number g (from 0) give id K(10 + 4 * i + g).
TAGS = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "CostOfGoodsAndServicesSold", "GrossProfit", "OperatingIncomeLoss",
        "NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities", "PaymentsToAcquirePropertyPlantAndEquipment", "Assets", "StockholdersEquity",
        "InterestExpense", "InterestIncomeExpenseNet", "InterestAndDividendIncomeOperating", "ProvisionForLoanLeaseAndOtherLosses", "Deposits",
        "NoninterestIncome", "NoninterestExpense", "PremiumsEarnedNet", "PolicyholderBenefitsAndClaimsIncurredNet", "ShareBasedCompensation",
        "PaymentsForRepurchaseOfCommonStock")


def group_of(code: str) -> str:
    """Group by the first two digits of the industry code: 60 and 61 banks and lenders; 63 and 64 insurers; 62, 65 and 67 other finance."""
    if not code.strip().isdigit():
        return "all other companies"
    two = int(code.strip().zfill(4)[:2])
    if two in (60, 61):
        return "banks and lenders"
    if two in (63, 64):
        return "insurers"
    if 60 <= two <= 67:
        return "other finance"
    return "all other companies"


def compute_all() -> dict[str, str]:
    archive = zipfile.ZipFile(ARCHIVE)
    group_of_filing: dict[str, str] = {}
    company_of_filing: dict[str, str] = {}
    with archive.open("sub.txt") as raw:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
        for row in reader:
            if row["form"] in ("10-Q", "10-K"):
                group_of_filing[row["adsh"]] = group_of(row["sic"])
                company_of_filing[row["adsh"]] = row["cik"]
    companies: dict[str, set[str]] = {group: set() for group in GROUPS}
    for filing, group in group_of_filing.items():
        companies[group].add(company_of_filing[filing])
    wanted = set(TAGS)
    reporting: dict[tuple[str, str], set[str]] = {}
    with archive.open("num.txt") as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
        header = text.readline().rstrip("\r\n").split("\t")
        position = {name: index for index, name in enumerate(header)}
        for number, line in enumerate(text):
            if number > MAX_LINES:
                raise ValueError("num.txt has more lines than the limit")
            fields = line.split("\t", 8)
            tag = fields[position["tag"]]
            if tag not in wanted:
                continue
            filing = fields[position["adsh"]]
            group = group_of_filing.get(filing)
            if group is None:
                continue
            whole_fields = line.rstrip("\r\n").split("\t")
            if "segments" in position and whole_fields[position["segments"]]:
                continue
            if "coreg" in position and whole_fields[position["coreg"]]:
                continue
            reporting.setdefault((tag, group), set()).add(company_of_filing[filing])
    found = {f"K{1 + index}": f"{len(companies[group])}" for index, group in enumerate(GROUPS)}
    for tag_index, tag in enumerate(TAGS):
        for group_index, group in enumerate(GROUPS):
            share = 100 * len(reporting.get((tag, group), ())) / max(len(companies[group]), 1)
            found[f"K{10 + 4 * tag_index + group_index}"] = f"{share:.0f}"
    return found


def example_checks() -> dict[str, str]:
    """Worked examples of section 9: the bank and the insurer with the largest total assets, among those whose annual report in the
    statement file of the first quarter of 2026 holds every item the example needs (table extracted by the script in the Ad hoc folder)."""
    table = PROJECT / "Ad hoc" / "2026-11-25 Coverage and spreads" / "annual items 2026q1.tsv"
    bank_items = ("InterestIncomeExpenseNet", "NoninterestIncome", "NoninterestExpense", "Deposits", "Assets", "StockholdersEquity", "NetIncomeLoss")
    insurer_items = ("PremiumsEarnedNet", "PolicyholderBenefitsAndClaimsIncurredNet", "Assets", "NetIncomeLoss")
    best: dict[str, dict] = {}
    with open(table, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            needed = bank_items if row["group"] == "banks and lenders" else insurer_items if row["group"] == "insurers" else None
            if needed and all(row[item] for item in needed):
                if row["group"] not in best or float(row["Assets"]) > float(best[row["group"]]["Assets"]):
                    best[row["group"]] = row
    bank = {item: float(best["banks and lenders"][item]) for item in bank_items}
    insurer = {item: float(best["insurers"][item]) for item in insurer_items}
    income = bank["InterestIncomeExpenseNet"] + bank["NoninterestIncome"]
    return {"K200": best["banks and lenders"]["company_number"], "K201": f"{bank['InterestIncomeExpenseNet'] / 1e6:.0f}", "K202": f"{bank['NoninterestIncome'] / 1e6:.0f}",
            "K203": f"{bank['NoninterestExpense'] / 1e6:.0f}", "K204": f"{bank['Assets'] / 1e6:.0f}", "K205": f"{100 * bank['InterestIncomeExpenseNet'] / bank['Assets']:.2f}",
            "K206": f"{100 * bank['NoninterestExpense'] / income:.1f}", "K207": f"{100 * bank['NetIncomeLoss'] / bank['Assets']:.2f}",
            "K208": f"{100 * bank['NetIncomeLoss'] / bank['StockholdersEquity']:.1f}", "K209": f"{100 * bank['Deposits'] / bank['Assets']:.1f}",
            "K210": f"{100 * bank['StockholdersEquity'] / bank['Assets']:.1f}", "K211": best["insurers"]["company_number"],
            "K212": f"{insurer['PremiumsEarnedNet'] / 1e6:.0f}", "K213": f"{insurer['PolicyholderBenefitsAndClaimsIncurredNet'] / 1e6:.0f}",
            "K214": f"{100 * insurer['PolicyholderBenefitsAndClaimsIncurredNet'] / insurer['PremiumsEarnedNet']:.1f}"}


def tagged_numbers(document: str) -> list[tuple[str, str]]:
    return [(match.group(2), match.group(1)) for match in re.finditer(r"(-?[\d][\d,]*(?:\.\d+)?) \[(K\d+)\]", document)]


def spoil(number: str) -> str:
    return number[:-1] + ("1" if number[-1] != "1" else "2")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--planted-errors", action="store_true")
    group.add_argument("--list", action="store_true")
    arguments = parser.parse_args()
    computed = compute_all()
    computed.update(example_checks())
    if arguments.list:
        print(" | ".join(["tag"] + list(GROUPS)))
        print(" | ".join(["companies"] + [computed[f"K{1 + index}"] for index in range(4)]))
        for tag_index, tag in enumerate(TAGS):
            print(" | ".join([tag] + [computed[f"K{10 + 4 * tag_index + group_index}"] for group_index in range(4)]))
        return 0
    with open(DOCUMENT, "rb") as handle:
        written = tagged_numbers(handle.read(5_000_000).decode("utf-8"))
    failures = undetected = 0
    for check_id, number in written:
        shown = spoil(number) if arguments.planted_errors else number
        passed = check_id in computed and shown.replace(",", "") == computed[check_id]
        if arguments.planted_errors:
            undetected += passed
        else:
            failures += not passed
            if not passed:
                print(f"{check_id} | {number} | {computed.get(check_id, 'no such check')} | FAIL")
    print(f"tagged numbers in the document | {len(written)} | checks computed | {len(computed)}")
    if arguments.planted_errors:
        print(f"planted errors | {len(written)} | not detected | {undetected}")
        return 1 if undetected else 0
    print(f"failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

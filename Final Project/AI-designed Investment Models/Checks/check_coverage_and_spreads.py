#!/usr/bin/env python3
"""Numeric checks of the document "Coverage and spreads.md", and the calculation behind its tables.

Written by the AI (Claude Fable 5.2) on 2026-11-25, for the student's order "Analyze coverage and spreads"
(decision record, entry 173).

Input: the tables "annual items <file>.tsv" under "Ad hoc/2026-11-25 Coverage and spreads", which the script
extract_annual_items.py in that folder wrote from the SEC's statement files (one row per annual report on form 10-K).
No share price is read anywhere. In the document a checked number is followed by an id in square brackets, for
example "97.2 [V12]"; this script computes each again and compares.

Coverage: the percentage of a group's annual reports that hold a value for an item, or for every item of a set.
Spread: for a ratio of two items, the middle value (median) and the values below which a quarter and three quarters
of a group's annual reports lie. Ratios are in percent of total assets unless stated; reports without positive total
assets are left out of the ratios.

With --planted-errors each tagged number of the document is changed in its last digit, in memory only. With --tables
the tables are printed as they stand in the document.

Run:  python -I -B check_coverage_and_spreads.py [--planted-errors | --tables]
Output: failures only, then totals. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import re
import statistics
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENT = PROJECT / "Coverage and spreads.md"
TABLES = PROJECT / "Ad hoc" / "2026-11-25 Coverage and spreads"
GROUPS = ("banks and lenders", "insurers", "other finance", "all other companies", "no code")
ITEM_NAMES = (("NetIncomeLoss", "Net income"), ("Assets", "Total assets"), ("StockholdersEquity", "Shareholders' equity"),
              ("NetCashProvidedByUsedInOperatingActivities", "Cash from operations"), ("ShareBasedCompensation", "Share-pay expense"),
              ("PaymentsForRepurchaseOfCommonStock", "Buybacks"), ("PaymentsToAcquirePropertyPlantAndEquipment", "Capital expenditure"),
              ("OperatingLeaseLiability", "Lease liabilities"), ("UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount", "Purchase obligations off the balance sheet"),
              ("CommonStockSharesOutstanding", "Number of shares"), ("REVENUE", "Revenue (either of two tags)"), ("GrossProfit", "Gross profit"),
              ("OperatingIncomeLoss", "Operating income"), ("InterestIncomeExpenseNet", "Net interest income"), ("ProvisionForLoanLeaseAndOtherLosses", "Provision for loan losses"),
              ("NoninterestIncome", "Non-interest income"), ("NoninterestExpense", "Non-interest expense"), ("Deposits", "Deposits"),
              ("PremiumsEarnedNet", "Premiums earned"), ("PolicyholderBenefitsAndClaimsIncurredNet", "Claims and benefits to policyholders"))
SETS = (("The four items nearly all report", ("NetIncomeLoss", "Assets", "StockholdersEquity", "NetCashProvidedByUsedInOperatingActivities")),
        ("Those four with share pay and buybacks (your six)", ("NetIncomeLoss", "Assets", "StockholdersEquity", "NetCashProvidedByUsedInOperatingActivities", "ShareBasedCompensation", "PaymentsForRepurchaseOfCommonStock")),
        ("The four with capital expenditure (free cash flow can be computed)", ("NetIncomeLoss", "Assets", "StockholdersEquity", "NetCashProvidedByUsedInOperatingActivities", "PaymentsToAcquirePropertyPlantAndEquipment")),
        ("Measures of ordinary companies: revenue, gross profit, operating income", ("REVENUE", "GrossProfit", "OperatingIncomeLoss")),
        ("Bank items: net interest income, non-interest income and expense, deposits", ("InterestIncomeExpenseNet", "NoninterestIncome", "NoninterestExpense", "Deposits")),
        ("Insurer items: premiums earned, claims and benefits", ("PremiumsEarnedNet", "PolicyholderBenefitsAndClaimsIncurredNet")))
RATIOS = (("Net income (return on assets)", "NetIncomeLoss", "Assets"), ("Cash from operations", "NetCashProvidedByUsedInOperatingActivities", "Assets"),
          ("Net income less cash from operations (accruals)", "ACCRUALS", "Assets"), ("Shareholders' equity", "StockholdersEquity", "Assets"),
          ("Share-pay expense, where reported", "ShareBasedCompensation", "Assets"), ("Buybacks, where reported", "PaymentsForRepurchaseOfCommonStock", "Assets"),
          ("Capital expenditure, where reported", "PaymentsToAcquirePropertyPlantAndEquipment", "Assets"), ("Free cash flow, where capital expenditure is reported", "FREE", "Assets"),
          ("Net income in percent of equity (return on equity), where equity is positive", "NetIncomeLoss", "StockholdersEquity"))
MAX_ROWS = 2_000_000


def read_reports() -> list[dict]:
    """All annual reports of the extracted tables; each as {'group', 'file', item: value or None}."""
    reports = []
    for path in sorted(TABLES.glob("annual items 20??q?.tsv")):
        with open(path, newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                if len(reports) > MAX_ROWS:
                    raise ValueError("more annual reports than the limit")
                report = {"group": row["group"], "file": row["statement_file"]}
                for key, value in row.items():
                    if key not in ("statement_file", "filing", "company_number", "industry_code", "group", "period_end", "date_filed"):
                        report[key] = float(value) if value not in ("", None) else None
                revenue = report["RevenueFromContractWithCustomerExcludingAssessedTax"]
                report["REVENUE"] = revenue if revenue is not None else report["Revenues"]
                income, cash, spending = report["NetIncomeLoss"], report["NetCashProvidedByUsedInOperatingActivities"], report["PaymentsToAcquirePropertyPlantAndEquipment"]
                report["ACCRUALS"] = income - cash if income is not None and cash is not None else None
                report["FREE"] = cash - spending if cash is not None and spending is not None else None
                reports.append(report)
    return reports


def quartiles(values: list[float]) -> tuple[float, float, float]:
    lower, middle, upper = statistics.quantiles(values, n=4, method="inclusive")
    return lower, middle, upper


def compute_tables() -> tuple[dict[str, str], list[str]]:
    """Return ({id: value}, lines of the document's tables with the ids in place)."""
    reports = read_reports()
    by_group = {group: [report for report in reports if report["group"] == group] for group in GROUPS}
    found: dict[str, str] = {}
    lines: list[str] = []
    counter = 0

    def cell(value: str) -> str:
        nonlocal counter
        counter += 1
        found[f"V{counter}"] = value.replace(",", "")
        return f"{value} [V{counter}]"

    head = "| | " + " | ".join(group.capitalize() for group in GROUPS) + " |\n|---|" + "---|" * len(GROUPS)
    files = sorted({report["file"] for report in reports})
    lines.append("TABLE 1")
    lines.append(head)
    lines.append("| Annual reports, all files | " + " | ".join(cell(f"{len(by_group[group]):,}") for group in GROUPS) + " |")
    lines.append(f"| Of these, in the file of early 2012 | " + " | ".join(cell(f"{sum(1 for report in by_group[group] if report['file'] == '2012q1.zip'):,}") for group in GROUPS) + " |")
    lines.append(f"| Of these, in the file of early 2026 | " + " | ".join(cell(f"{sum(1 for report in by_group[group] if report['file'] == '2026q1.zip'):,}") for group in GROUPS) + " |")
    lines.append("TABLE 2")
    lines.append(head)
    for tag, name in ITEM_NAMES:
        lines.append(f"| {name} | " + " | ".join(cell(f"{100 * sum(1 for report in by_group[group] if report[tag] is not None) / max(len(by_group[group]), 1):.0f}") for group in GROUPS) + " |")
    lines.append("TABLE 3")
    lines.append(head)
    for name, tags in SETS:
        lines.append(f"| {name} | " + " | ".join(cell(f"{100 * sum(1 for report in by_group[group] if all(report[tag] is not None for tag in tags)) / max(len(by_group[group]), 1):.0f}") for group in GROUPS) + " |")
    lines.append("TABLE 4")
    lines.append("| Ratio, in percent of total assets | Group | Annual reports | A quarter lie below | Middle value | Three quarters lie below |\n|---|---|---|---|---|---|")
    for name, top, bottom in RATIOS:
        for group in GROUPS[:4]:
            values = [100 * report[top] / report[bottom] for report in by_group[group]
                      if report[top] is not None and report[bottom] is not None and report[bottom] > 0 and (report["Assets"] or 0) > 0]
            if len(values) < 20:
                lines.append(f"| {name} | {group} | {cell(f'{len(values):,}')} | too few | too few | too few |")
                continue
            lower, middle, upper = quartiles(values)
            lines.append(f"| {name} | {group} | {cell(f'{len(values):,}')} | {cell(f'{lower:.1f}')} | {cell(f'{middle:.1f}')} | {cell(f'{upper:.1f}')} |")
    found["V0"] = str(len(files))
    lines.insert(0, f"FILES {len(files)} [V0] REPORTS {len(reports)}")
    return found, lines


def tagged_numbers(document: str) -> list[tuple[str, str]]:
    return [(match.group(2), match.group(1)) for match in re.finditer(r"(-?[\d][\d,]*(?:\.\d+)?) \[(V\d+)\]", document)]


def spoil(number: str) -> str:
    return number[:-1] + ("1" if number[-1] != "1" else "2")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--planted-errors", action="store_true")
    group.add_argument("--tables", action="store_true")
    arguments = parser.parse_args()
    computed, lines = compute_tables()
    if arguments.tables:
        print("\n".join(lines))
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

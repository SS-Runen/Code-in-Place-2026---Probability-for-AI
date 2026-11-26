#!/usr/bin/env python3
"""Numeric checks of section 7 ("How much the items repeat each other") of "Coverage and spreads.md", and its calculation.

Written by the AI (Claude Fable 5.2) on 2026-11-25, for the student's order of 19:5x (decision record, entry 177).

Input: the tables "annual items <file>.tsv" (one row per annual report). No share price is read anywhere.

What is measured. Each item is first divided by the report's total assets, so that the size of the company does not
drive everything; the size itself is kept as one feature, total assets. For every pair of features and every group of
companies, the script takes the annual reports that hold both and computes the rank agreement between them
(Spearman's rank correlation): each feature's values are replaced by their ranks, ties get the average rank, and the
ordinary correlation of the two rank lists is taken. It runs from -1 (one rises exactly as the other falls) through 0
(no agreement) to 1 (the two order the reports identically). Pairs with fewer than 200 reports are not computed.

With --planted-errors each tagged number of the document is changed in its last digit, in memory only. With --tables
the tables are printed as they stand in the document.

Run:  python -I -B check_item_overlap.py [--planted-errors | --tables]
Output: failures only, then totals. Exit code 1 if a check fails.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENT = PROJECT / "Coverage and spreads.md"
TABLES = PROJECT / "Ad hoc" / "2026-11-25 Coverage and spreads"
MAX_ROWS = 2_000_000
MINIMUM_REPORTS = 200
SHARED = (("size (total assets)", "SIZE"), ("net income", "NetIncomeLoss"), ("cash from operations", "NetCashProvidedByUsedInOperatingActivities"),
          ("equity", "StockholdersEquity"), ("share pay", "ShareBasedCompensation"), ("buybacks", "PaymentsForRepurchaseOfCommonStock"),
          ("capital expenditure", "PaymentsToAcquirePropertyPlantAndEquipment"), ("free cash flow", "FREE"), ("accruals", "ACCRUALS"))
SPECIAL = {"all other companies": (("revenue", "REVENUE"), ("gross profit", "GrossProfit"), ("operating income", "OperatingIncomeLoss")),
           "banks and lenders": (("net interest income", "InterestIncomeExpenseNet"), ("non-interest income", "NoninterestIncome"),
                                 ("non-interest expense", "NoninterestExpense"), ("deposits", "Deposits")),
           "insurers": (("premiums earned", "PremiumsEarnedNet"), ("claims and benefits", "PolicyholderBenefitsAndClaimsIncurredNet")),
           "other finance": (("revenue", "REVENUE"), ("operating income", "OperatingIncomeLoss"))}
GROUPS = ("all other companies", "banks and lenders", "insurers", "other finance")
BUILT_FROM_EACH_OTHER = {frozenset(("free cash flow", "cash from operations")), frozenset(("free cash flow", "capital expenditure")),
                         frozenset(("accruals", "net income")), frozenset(("accruals", "cash from operations"))}


def read_features() -> dict[str, list[dict[str, float]]]:
    """Per group, one dict per annual report: feature name -> value (item divided by total assets; size = total assets)."""
    by_group: dict[str, list[dict[str, float]]] = {group: [] for group in GROUPS}
    rows = 0
    for path in sorted(TABLES.glob("annual items 20??q?.tsv")):
        with open(path, newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                rows += 1
                if rows > MAX_ROWS:
                    raise ValueError("more annual reports than the limit")
                group = row["group"]
                if group not in by_group or not row["Assets"]:
                    continue
                assets = float(row["Assets"])
                if assets <= 0:
                    continue
                value = {key: float(text) for key, text in row.items() if text and key[0].isupper() and key not in ("Assets",)}
                revenue = value.get("RevenueFromContractWithCustomerExcludingAssessedTax", value.get("Revenues"))
                if revenue is not None:
                    value["REVENUE"] = revenue
                if "NetIncomeLoss" in value and "NetCashProvidedByUsedInOperatingActivities" in value:
                    value["ACCRUALS"] = value["NetIncomeLoss"] - value["NetCashProvidedByUsedInOperatingActivities"]
                if "NetCashProvidedByUsedInOperatingActivities" in value and "PaymentsToAcquirePropertyPlantAndEquipment" in value:
                    value["FREE"] = value["NetCashProvidedByUsedInOperatingActivities"] - value["PaymentsToAcquirePropertyPlantAndEquipment"]
                features = {"SIZE": assets}
                features.update({key: number / assets for key, number in value.items()})
                by_group[group].append(features)
    return by_group


def ranks(values: list[float]) -> list[float]:
    """Ranks from 1; equal values get the average of their ranks."""
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    position = 0
    while position < len(order):
        end = position
        while end + 1 < len(order) and values[order[end + 1]] == values[order[position]]:
            end += 1
        average = (position + end) / 2 + 1
        for index in range(position, end + 1):
            result[order[index]] = average
        position = end + 1
    return result


def rank_agreement(first: list[float], second: list[float]) -> float:
    one, two = ranks(first), ranks(second)
    mean_one, mean_two = sum(one) / len(one), sum(two) / len(two)
    covariance = sum((a - mean_one) * (b - mean_two) for a, b in zip(one, two))
    spread = math.sqrt(sum((a - mean_one) ** 2 for a in one) * sum((b - mean_two) ** 2 for b in two))
    return covariance / spread if spread else 0.0


def compute_tables() -> tuple[dict[str, str], list[str]]:
    by_group = read_features()
    found: dict[str, str] = {}
    lines: list[str] = []
    counter = 0

    def cell(value: str) -> str:
        nonlocal counter
        counter += 1
        found[f"X{counter}"] = value.replace(",", "")
        return f"{value} [X{counter}]"

    for group in GROUPS:
        features = SHARED + SPECIAL[group]
        results = []
        for first in range(len(features)):
            for second in range(first + 1, len(features)):
                name_one, key_one = features[first]
                name_two, key_two = features[second]
                pairs = [(report[key_one], report[key_two]) for report in by_group[group] if key_one in report and key_two in report]
                if len(pairs) < MINIMUM_REPORTS:
                    continue
                agreement = rank_agreement([pair[0] for pair in pairs], [pair[1] for pair in pairs])
                results.append((abs(agreement), agreement, name_one, name_two, len(pairs)))
        results.sort(reverse=True)
        strong = sum(1 for result in results if result[0] >= 0.8)
        middle = sum(1 for result in results if 0.5 <= result[0] < 0.8)
        weak = sum(1 for result in results if result[0] < 0.5)
        lines.append(f"GROUP {group}")
        lines.append(f"SUMMARY | {group.capitalize()} | {cell(str(len(features)))} | {cell(str(len(results)))} | {cell(str(strong))} | {cell(str(middle))} | {cell(str(weak))} |")
        lines.append("| Pair of features | Rank agreement | Annual reports with both | Note |\n|---|---|---|---|")
        for _size, agreement, name_one, name_two, reports in results[:8]:
            note = "one is computed from the other" if frozenset((name_one, name_two)) in BUILT_FROM_EACH_OTHER else ""
            lines.append(f"| {name_one} and {name_two} | {cell(f'{agreement:.2f}')} | {cell(f'{reports:,}')} | {note} |")
    return found, lines


def tagged_numbers(document: str) -> list[tuple[str, str]]:
    return [(match.group(2), match.group(1)) for match in re.finditer(r"(-?[\d][\d,]*(?:\.\d+)?) \[(X\d+)\]", document)]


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

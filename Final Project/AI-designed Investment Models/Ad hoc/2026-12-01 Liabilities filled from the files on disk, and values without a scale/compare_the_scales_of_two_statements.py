#!/usr/bin/env python3
"""Measures how often the income statement and the balance sheet of one report stand in the same scale, on the values of the report text whose scale is stated by words or by an agent (not taken from another row).
Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 484), before a rule that gives a balance sheet the scale of the income statement of the same report (option G: the first years are tied
to the company table by their net income). Reads the long table in force (scales of 15:30 and before are the values' own: a scale taken from another row carries a note that says so). Writes nothing.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
LONG = PROJECT / "Processed data" / "Tables of measures" / "company values from report text.tsv"
SCALES = ("units", "thousands", "millions", "billions")
INCOME = ("net_income", "revenue")
BALANCE = ("total_assets", "equity", "total_liabilities_and_equity")


def main() -> int:
    by_year: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    with open(LONG, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["scale"] in SCALES and "is that of" not in row["note"] and row["item"] in INCOME + BALANCE:
                by_year[(row["company_number"], row["year"])]["income statement" if row["item"] in INCOME else "balance sheet"].add(row["scale"])
    counts = Counter()
    for statements in by_year.values():
        income, balance = statements.get("income statement", set()), statements.get("balance sheet", set())
        if len(income) == 1 and len(balance) == 1:
            counts["one scale in each statement | the same" if income == balance else f"one scale in each statement | differ: income statement {next(iter(income))}, balance sheet {next(iter(balance))}"] += 1
        elif income and balance:
            counts["more than one scale within a statement"] += 1
    for label, count in sorted(counts.items()):
        print(f"rows of the report text (company and year) with both statements' own scales | {label} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

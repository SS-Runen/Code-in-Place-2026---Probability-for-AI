#!/usr/bin/env python3
"""How the tables in force hold "no value" and "zero" apart, and where an empty cell may hide a true zero. Training side only. Labels and counts only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for the student's question of 12:49:12 (decision record, entry 517): "Can a model tell the difference between an entry with no value
versus a truly zero entry?" The training side only, so that nothing measured on the test side can steer a choice (the student's rule of entry 144).
Printed:
  Z1  company table, for each column of a measure or item: training rows, empty cells, cells equal to 0, other numbers;
  Z2  for items a company may not have (C05 share pay, C06 buybacks, C07 capital expenditure, C08 purchase obligations, C09 operating lease liability): among the training rows with a
      cash-flow statement (C04 filled) the share empty and the share 0; companies that never have the item, that have it in every row, and that have it in some rows only; the empty
      rows that lie between two filled rows of the same company; companies with at least one explicit 0;
  Z3  item table: values equal to 0 for each item, training companies only (a 0 that the source stated, or that a calculation gave), and the zeros of C18 by method (calculated or read);
  Z4  price table, training rows: P02_1m and P01_1m empty, 0 and other; dividends 0 and other; split factor 1 and other;
  Z5  economy table: values that are empty, 0 and other, for each measure (economies have no side);
  Z6  table of the companies read from report text, training rows: cells equal to 0 in the measure columns (a lone dash in a statement is read as nil, that is 0).
`--plant-error`: one empty C06 cell of the first training row is counted as 0, so that the first line of Z1 for C06 differs by one.
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"
COLUMNS = ("C01_net_income", "C02_total_assets", "C03_equity", "C04_cash_from_operations", "C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C08_purchase_obligations_total",
           "C09_operating_lease_liability", "C09_lease_liabilities_international", "C09_finance_lease_liability", "C09_future_minimum_operating_lease_payments", "C10_shares_balance_sheet",
           "C11_revenue", "C12_physical_assets", "H03_total_liabilities", "C17_current_liabilities", "C18_noncurrent_liabilities", "C19_current_liabilities_from_the_lines_of_the_balance_sheet",
           "C13_free_cash_flow", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets", "B01_efficiency_ratio", "B02_net_interest_income_against_total_assets",
           "B03_deposits_against_total_assets", "B04_liabilities_due_on_demand_or_within_a_year_approximated", "B05_liabilities_due_after_a_year_approximated_as_total_less_b04",
           "I01_claims_against_premiums", "B_amortization_of_intangibles", "B_deposits", "I_premiums_earned", "I_claims_and_benefits")
MAYBE_NONE = ("C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C08_purchase_obligations_total", "C09_operating_lease_liability")


def kind_of(text: str) -> str:
    if not text.strip():
        return "empty"
    return "zero" if float(text) == 0 else "number"


def main(arguments: list[str]) -> int:
    planted = "--plant-error" in arguments
    z1 = {column: Counter() for column in COLUMNS}
    z2 = {column: Counter() for column in MAYBE_NONE}
    by_company = {column: defaultdict(list) for column in MAYBE_NONE}
    training = set()
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if row["side"] != "training":
                continue
            training.add(row["company_number"])
            for column in COLUMNS:
                state = kind_of(row[column])
                if planted and column == "C06_buybacks" and state == "empty" and not z1[column]["planted"]:
                    state, z1[column]["planted"] = "zero", 1
                z1[column][state] += 1
            cash_flow = bool(row["C04_cash_from_operations"].strip())
            for column in MAYBE_NONE:
                state = kind_of(row[column])
                by_company[column][row["company_number"]].append((row["fiscal_year_end"], state))
                if cash_flow:
                    z2[column]["rows with a cash-flow statement"] += 1
                    z2[column][f"of them {state}"] += 1
    for column in COLUMNS:
        print(f"Z1 | {column} | training rows {sum(value for key, value in z1[column].items() if key != 'planted')} | empty {z1[column]['empty']} | 0 {z1[column]['zero']} | other numbers {z1[column]['number']}")
    for column in MAYBE_NONE:
        counts = z2[column]
        rows = counts["rows with a cash-flow statement"]
        never = every = some = between = explicit_zero = 0
        for _company, items in by_company[column].items():
            states = [state for _end, state in sorted(items)]
            filled = [index for index, state in enumerate(states) if state != "empty"]
            explicit_zero += "zero" in states
            if not filled:
                never += 1
            elif len(filled) == len(states):
                every += 1
            else:
                some += 1
                between += sum(1 for index in range(filled[0], filled[-1] + 1) if states[index] == "empty")
        print(f"Z2 | {column} | rows with a cash-flow statement {rows} | of them empty {counts['of them empty']} ({100 * counts['of them empty'] / rows:.1f}%) | 0 {counts['of them zero']} ({100 * counts['of them zero'] / rows:.1f}%)"
              f" | companies never filled {never} | filled in every row {every} | in some rows only {some} | empty rows between two filled rows of one company {between} | companies with an explicit 0 {explicit_zero}")
    zeros = Counter()
    values = Counter()
    c18_zero_methods = Counter()
    with gzip.open(VARIANT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["company_number"] not in training:
                continue
            item = row["item"].split(":")[0].strip()
            values[item] += 1
            try:
                zero = float(row["value"]) == 0
            except ValueError:
                continue
            zeros[item] += zero
            if zero and item == "C18":
                c18_zero_methods["calculated" if row["method"].startswith("calculated") else "read"] += 1
    for item in sorted(values, key=lambda key: -zeros[key])[:24]:
        print(f"Z3 | {item} | values of training companies {values[item]} | equal to 0 {zeros[item]}")
    print(f"Z3 | C18 values equal to 0, by method | calculated {c18_zero_methods['calculated']} | read {c18_zero_methods['read']}")
    prices = defaultdict(Counter)
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["side"] != "training":
                continue
            for column in ("P02_1m", "P01_1m", "dividend_cash"):
                prices[column][kind_of(row[column])] += 1
            prices["split_factor"]["1" if row["split_factor"].strip() and float(row["split_factor"]) == 1 else ("empty" if not row["split_factor"].strip() else "other")] += 1
    for column, counts in prices.items():
        print(f"Z4 | {column} | training rows {sum(counts.values())} | " + " | ".join(f"{key} {value}" for key, value in sorted(counts.items())))
    economy = defaultdict(Counter)
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            economy[row["measure"]][kind_of(row["value"])] += 1
    for measure, counts in sorted(economy.items()):
        print(f"Z5 | {measure} | rows {sum(counts.values())} | empty {counts['empty']} | 0 {counts['zero']} | other numbers {counts['number']}")
    text_zero = Counter()
    with open(TABLES / "company measures from report text.tsv", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        measure_columns = [column for column in reader.fieldnames if column[:3] in ("C01", "C02", "C03", "C04", "C07", "C13", "C14", "C15", "C16", "C17", "C18", "H03")]
        for row in reader:
            if row["side"] != "training":
                continue
            for column in measure_columns:
                text = row[column].strip()
                try:
                    state = kind_of(text) if text else "empty"
                except ValueError:
                    state = "text"
                text_zero[state] += 1
    print(f"Z6 | measure cells of training rows read from report text | " + " | ".join(f"{key} {value}" for key, value in sorted(text_zero.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

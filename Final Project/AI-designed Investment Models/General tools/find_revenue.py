#!/usr/bin/env python3
"""For every company with tagged facts: what kind of income line stands in its tagged facts, under a wide net of tags.
Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order of 23:23 (decision record, entry 242): a wider
set of tags before any company is removed for want of revenue.

Reads:  Data downloads/SEC company facts/companyfacts.zip, one company at a time; Processed data/Company list/companies.tsv.
Writes: Processed data/Essential items/revenue by company.tsv; refuses to replace it unless --overwrite is given.

Per company, for each net: the number of tags hit, the number of period ends with a value other than zero, the number of
facts whose value is exactly zero, the largest absolute value in U.S. dollars and its tag. The nets are regular expressions
on the tag name (the AI's choice, written out below):
  revenue    revenue or sales of any kind, royalties, rents, premiums, fees and commissions (REVENUE)
  interest   interest, dividend and investment income (INTEREST): what banks, lenders and shell companies report
  gains      gains and losses on investments or trading (GAINS): what funds and one-asset trusts report
A fact of the net "revenue" with the value zero is a company's own statement that its revenue was zero.
Pure function `income_lines`; memory: one company at a time.
Run: python -I -B "General tools/find_revenue.py" [--overwrite]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TARGET = PROJECT / "Processed data" / "Essential items" / "revenue by company.tsv"
SKIP = re.compile(r"(Cost|Expense|Deferred|Receivable|Payable|Liabilit|Policy|TextBlock|Percent|IncomeTax|TaxExpense|TaxBenefit|TaxesPaid|Allowance|Unearned|Accrued|Reserve|Remaining|Obligation|ProForma|Refund|Recognized$|NotYet|Benchmark|Concentration|Abstract)")
NETS = {
    "revenue": re.compile(r"(Revenue|^Sales|SalesRevenue|NetSales|Royalt.*(Income|Revenue)|Rental(Income|Revenue)|OperatingLeasesIncomeStatementLeaseRevenue|OperatingLeaseLeaseIncome|PremiumsEarned|FeesAndCommissions|CommissionsAndFees|.*FeeIncome|AdministrativeServicesRevenue|^Turnover)"),
    "interest": re.compile(r"^(InterestAndDividendIncome|InterestIncome|InvestmentIncome|InterestAndFeeIncome|DividendIncome|InterestAndOtherIncome|InvestmentIncomeInterest|InterestRevenue|NetInvestmentIncome|GrossInvestmentIncome|IncomeFromInvestmentsHeldInTrust|InterestIncomeOperating|InterestIncomeOther|InvestmentIncomeNet|FinanceIncome)"),
    "gains": re.compile(r"^(GainLossOnInvestments|RealizedInvestmentGainsLosses|UnrealizedGainLossOnInvestments|TradingGainsLosses|GainLossOnDerivative|NetRealizedAndUnrealizedGainLoss|DebtAndEquitySecuritiesGainLoss|GainLossOnSaleOf|NetChangeInUnrealized|RealizedGainLoss|UnrealizedGainLoss|GainsLossesOn|TradingRevenue|PrincipalTransactionsRevenue)"),
}


def income_lines(facts: dict) -> dict[str, tuple[int, int, int, float, str]]:
    """Pure: per net (tags hit, period ends with a non-zero value, facts with the value zero, largest absolute USD value, its tag)."""
    result = {}
    for name, pattern in NETS.items():
        tags = zeros = 0
        ends: set[str] = set()
        largest, largest_tag = 0.0, ""
        for taxonomy_facts in facts.values():
            for tag, body in taxonomy_facts.items():
                if not pattern.search(tag) or SKIP.search(tag):
                    continue
                tags += 1
                for unit, rows in body.get("units", {}).items():
                    if "/" in unit or unit in ("shares", "pure"):
                        continue
                    for row in rows:
                        value = row.get("val")
                        if not isinstance(value, (int, float)) or "end" not in row or "start" not in row:
                            continue
                        if value == 0:
                            zeros += 1
                            continue
                        ends.add(row["end"])
                        if unit == "USD" and abs(value) > largest:
                            largest, largest_tag = abs(float(value)), tag
        result[name] = (tags, len(ends), zeros, largest, largest_tag)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace an existing table; only the person running the script decides this")
    arguments = parser.parse_args()
    if TARGET.exists() and not arguments.overwrite:
        print(f"refused | the table exists and --overwrite was not given | {TARGET.relative_to(PROJECT)}")
        return 1
    archive = zipfile.ZipFile(PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip")
    members = set(archive.namelist())
    written = 0
    with open(PROJECT / "Processed data" / "Company list" / "companies.tsv", newline="", encoding="utf-8") as handle, open(TARGET, "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number"] + [f"{name}_{part}" for name in NETS for part in ("tags", "period_ends_not_zero", "facts_of_zero", "largest_usd", "tag_of_largest")])
        for row in csv.DictReader(handle, delimiter="\t"):
            member = f"CIK{int(row['company_number']):010d}.json"
            if member in members:
                found = income_lines(json.loads(archive.read(member)).get("facts", {}))
                writer.writerow([row["company_number"]] + [part for net in NETS for part in found[net]])
                written += 1
    print(f"companies with tagged facts | {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

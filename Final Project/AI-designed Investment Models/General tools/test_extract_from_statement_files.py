#!/usr/bin/env python3
"""Tests of the label rules of extract_from_statement_files.py on made-up statement lines (SIMULATED labels; no file is read).
Written by the AI (Claude Fable 5.2) on 2026-11-25. With --planted-errors every expectation is spoiled and each test must fail.
Run: python -I -B "General tools/test_extract_from_statement_files.py" [--planted-errors]
Output: id | statement | label | tag | expected | got | pass or FAIL."""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

CASES = [
    ("BS", "Total assets", "Assets", "total_assets"), ("BS", "TOTAL ASSETS", "SomethingTheCompanyMade", "total_assets"), ("BS", "Assets", "Assets", "total_assets"),
    ("BS", "Total current assets", "AssetsCurrent", ""), ("BS", "Total assets", "AssetsFairValueDisclosure", ""),
    ("BS", "Total liabilities and stockholders' equity", "LiabilitiesAndStockholdersEquity", "total_liabilities_and_equity"),
    ("BS", "Total stockholders' equity", "StockholdersEquity", "equity"), ("BS", "Total equity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "equity"),
    ("BS", "Total partners' capital", "PartnersCapital", "equity"), ("BS", "Total equity and liabilities", "EquityAndLiabilities", "total_liabilities_and_equity"),
    ("BS", "Total shareholders’ deficit", "StockholdersEquity", "equity"), ("BS", "Additional paid-in capital", "AdditionalPaidInCapital", ""),
    ("IS", "Net sales", "RevenueFromContractWithCustomerExcludingAssessedTax", "revenue"), ("IS", "Total revenues", "Revenues", "revenue"),
    ("IS", "Cost of revenue", "CostOfRevenue", ""), ("IS", "Sales and marketing", "SellingAndMarketingExpense", ""),
    ("IS", "Total interest income", "InterestAndDividendIncomeOperating", "interest_or_investment_income"),
    ("IS", "Net income (loss)", "NetIncomeLoss", "net_income"), ("IS", "Net loss and comprehensive loss", "NetIncomeLoss", "net_income"), ("IS", "Net loss for the period", "ProfitLoss", "net_income"),
    ("IS", "Net income (loss)", "EarningsPerShareBasic", ""), ("IS", "Net income attributable to noncontrolling interests", "NetIncomeLossAttributableToNoncontrollingInterest", ""),
    ("IS", "Gross profit", "GrossProfit", ""),
    ("CF", "Net cash provided by (used in) operating activities", "NetCashProvidedByUsedInOperatingActivities", "cash_from_operations"),
    ("CF", "Total cash used in operating activities", "CompanyMadeTag", "cash_from_operations"), ("CF", "Net cash used in investing activities - continuing operations", "NetCashProvidedByUsedInInvestingActivitiesContinuingOperations", ""),
    ("CF", "Purchases of property and equipment", "PaymentsToAcquirePropertyPlantAndEquipment", "capital_expenditure"), ("CF", "Capital expenditures", "CompanyMadeTag", "capital_expenditure"),
    ("CF", "Proceeds from sale of property and equipment", "ProceedsFromSaleOfPropertyPlantAndEquipment", ""), ("CF", "Purchases of investments", "PaymentsToAcquireInvestments", ""),
    ("IS", "Total assets", "Assets", ""),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--planted-errors", action="store_true")
    arguments = parser.parse_args()
    spec = importlib.util.spec_from_file_location("tool", Path(__file__).resolve().parent / "extract_from_statement_files.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    failures = 0
    for number, (statement, label, tag, expected) in enumerate(CASES, start=1):
        if arguments.planted_errors:
            expected = "total_assets" if expected != "total_assets" else ""
        got = "; ".join(tool.classify(statement, label, tag))
        passed = got == expected
        failures += not passed
        print(f"L{number} | {statement} | {label} | {tag} | {expected or '(none)'} | {got or '(none)'} | {'pass' if passed else 'FAIL'}")
    if arguments.planted_errors:
        print(f"planted errors | {len(CASES)} | not detected | {len(CASES) - failures}")
        return 1 if failures != len(CASES) else 0
    print(f"tests | {len(CASES)} | failures | {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

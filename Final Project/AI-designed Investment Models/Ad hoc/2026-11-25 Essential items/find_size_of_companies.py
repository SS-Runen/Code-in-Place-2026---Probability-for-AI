#!/usr/bin/env python3
"""Largest total assets and largest revenue (U.S. dollars, any filing) per company with tagged facts. Written by the AI
(Claude Fable 5.2) on 2026-11-25 for the student's order of 23:02 (decision record, entry 234): to tell a company that has
no long-lived physical assets because it is an empty shell from one that runs a business.
Reads Data downloads/SEC company facts/companyfacts.zip one company at a time and the list of companies; writes the table
named as the one argument and refuses to replace an existing one. Pure function `size`; memory: one company at a time.
Run: python -I -B find_size_of_companies.py <output table>
"""
from __future__ import annotations

import csv
import json
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
ASSETS = re.compile(r"^(Assets|LiabilitiesAndStockholdersEquity|EquityAndLiabilities)$")
REVENUE = re.compile(r"^(Revenues|Revenue|SalesRevenueNet|SalesRevenueGoodsNet|SalesRevenueServicesNet|RevenueFromContractWithCustomerExcludingAssessedTax|RevenueFromContractWithCustomerIncludingAssessedTax|RevenuesNetOfInterestExpense|RealEstateRevenueNet|OperatingLeasesIncomeStatementLeaseRevenue|OilAndGasRevenue|HealthCareOrganizationRevenue|RevenueMineralSales|FoodAndBeverageRevenue|RevenueFromSaleOfGoods|RevenueFromRenderingOfServices)$")


def size(facts: dict) -> tuple[float, float, int]:
    """Pure: (largest absolute total assets in USD, largest absolute revenue in USD, period ends with non-zero revenue)."""
    assets = revenue = 0.0
    ends: set[str] = set()
    for taxonomy_facts in facts.values():
        for tag, body in taxonomy_facts.items():
            is_assets, is_revenue = bool(ASSETS.match(tag)), bool(REVENUE.match(tag))
            if not (is_assets or is_revenue):
                continue
            for unit, rows in body.get("units", {}).items():
                for row in rows:
                    value = row.get("val")
                    if not isinstance(value, (int, float)) or value == 0:
                        continue
                    if is_revenue and "end" in row:
                        ends.add(row["end"])
                    if unit == "USD":
                        if is_assets:
                            assets = max(assets, abs(float(value)))
                        else:
                            revenue = max(revenue, abs(float(value)))
    return assets, revenue, len(ends)


def main() -> int:
    target = Path(sys.argv[1])
    if target.exists():
        print(f"refused | the table exists | {target}")
        return 1
    archive = zipfile.ZipFile(PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip")
    members = set(archive.namelist())
    with open(PROJECT / "Processed data" / "Company list" / "companies.tsv", newline="", encoding="utf-8") as handle, open(target, "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "largest_total_assets_usd", "largest_revenue_usd", "period_ends_with_revenue"])
        for row in csv.DictReader(handle, delimiter="\t"):
            member = f"CIK{int(row['company_number']):010d}.json"
            if member in members:
                writer.writerow([row["company_number"], *size(json.loads(archive.read(member)).get("facts", {}))])
    print("written")
    return 0


if __name__ == "__main__":
    sys.exit(main())

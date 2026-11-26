#!/usr/bin/env python3
"""For every company with tagged facts: is there evidence of long-lived physical assets, and of cash paid for them, under a
wide net of tags. Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order of 23:02 (decision record,
entry 234): a missing capital expenditure may be set to zero only where the company has no long-lived physical assets.

Reads:  Data downloads/SEC company facts/companyfacts.zip, one company at a time; Processed data/Company list/companies.tsv.
Writes: Processed data/Essential items/physical assets and capital expenditure by company.tsv; refuses to replace it unless
        the person running it passes --overwrite.

Per company (any filing, any period), for each of three wide nets of tags: the number of tags hit, the number of period ends
with a value other than zero, the largest absolute value in U.S. dollars (other currencies are counted, not compared), the
name of the tag with that value, and the last period end with a non-zero value.
  spend      cash paid to acquire, build or improve physical long-lived assets (SPEND)
  physical   physical long-lived assets on the balance sheet (PHYSICAL)
  wear       depreciation or depletion charged (WEAR); a company that charges depreciation holds or held depreciable assets
The nets are regular expressions on the tag name, written out below so that they can be judged; they are the AI's choice.
Pure functions except main. Memory: one company's facts at a time.
Run: python -I -B "General tools/find_physical_assets_and_capex.py" [--overwrite]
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
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
COMPANIES = PROJECT / "Processed data" / "Company list" / "companies.tsv"
TARGET = PROJECT / "Processed data" / "Essential items" / "physical assets and capital expenditure by company.tsv"
THING = r"(PropertyPlant|Equipment|ProductiveAssets|RealEstate|Building|Land(?![a-z])|Vessel|Aircraft|FlightEquipment|Mining|MineralPropert|OilAndGas|Timber|Vehicle|Machinery|Furniture|LeaseholdImprovements|Construction|CapitalImprovements|RentalPropert|InvestmentPropert|Facilit|Infrastructure|Pipeline|Satellite|Tower|RevenueEarning)"
NETS = {
    "spend": re.compile(r"^(PaymentsToAcquire|PaymentsFor|PaymentsToDevelop|PaymentsToExplore|PurchaseOf|Purchases?Of|CapitalExpenditure|PaymentsToConstruct|AcquisitionOf|AdditionsTo).*" + THING + r"|^CapitalExpenditures?$|^PaymentsForProceedsFromProductiveAssets$"),
    "physical": re.compile(r"^(PropertyPlantAndEquipment|RealEstateInvestmentProperty|InvestmentProperty|OilAndGasProperty|MineralProperties|Land$|LandAndLandImprovements|Buildings|MachineryAndEquipment|FurnitureAndFixtures|LeaseholdImprovements|ConstructionInProgress|FlightEquipment|Vessels|PublicUtilitiesPropertyPlantAndEquipment|RentalProperties|PropertySubjectToOrAvailableForOperatingLease|RealEstateHeldfor|TimberAndTimberlands|CapitalizedCostsProvedProperties|Vehicles)"),
    "wear": re.compile(r"^(Depreciation$|DepreciationDepletionAndAmortization|DepreciationAndAmortization|DepreciationAmortizationAndAccretionNet|DepreciationNonproduction|CostOfGoodsAndServicesSoldDepreciation|DepreciationExpense|DepreciationPropertyPlantAndEquipment|DepreciationAndDepletion|Depletion|AccumulatedDepreciationDepletionAndAmortizationPropertyPlantAndEquipment|DepreciationAndAmortisationExpense|DepreciationExpense)"),
}
SKIP = re.compile(r"(ProceedsFromSale|Disposal|Impairment|UsefulLife|IncurredButNotYetPaid|Noncash|Deferred|Policy|TextBlock)")


def evidence(facts: dict) -> dict[str, tuple[int, int, float, str, str]]:
    """Pure: for each net (tags hit, period ends with a non-zero value, largest absolute USD value, its tag, last such period end)."""
    result = {}
    for name, pattern in NETS.items():
        tags = 0
        ends: set[str] = set()
        largest, largest_tag, last = 0.0, "", ""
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
                        if not isinstance(value, (int, float)) or value == 0 or "end" not in row:
                            continue
                        ends.add(row["end"])
                        last = max(last, row["end"])
                        if unit == "USD" and abs(value) > largest:
                            largest, largest_tag = abs(float(value)), tag
        result[name] = (tags, len(ends), largest, largest_tag, last)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace an existing table; only the person running the script decides this")
    arguments = parser.parse_args()
    if TARGET.exists() and not arguments.overwrite:
        print(f"refused | the table exists and --overwrite was not given | {TARGET.relative_to(PROJECT)}")
        return 1
    with open(COMPANIES, newline="", encoding="utf-8") as handle:
        companies = [(row["company_number"], row["latest_name"], row["industry_code"]) for row in csv.DictReader(handle, delimiter="\t")]
    archive = zipfile.ZipFile(ARCHIVE)
    members = set(archive.namelist())
    written = 0
    with open(TARGET, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "latest_name", "industry_code"] + [f"{name}_{part}" for name in NETS for part in ("tags", "period_ends_not_zero", "largest_usd", "tag_of_largest", "last_period_end_not_zero")])
        for number, name, code in companies:
            member = f"CIK{int(number):010d}.json"
            if member not in members:
                continue
            found = evidence(json.loads(archive.read(member)).get("facts", {}))
            writer.writerow([number, name, code] + [part for net in NETS for part in found[net]])
            written += 1
    print(f"companies with tagged facts | {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""For every company of the list: which of the items that the student called essential stand in its tagged facts, directly
or in a form from which they can be worked out. Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order of
22:42 (decision record, entry 231).

Reads:  Data downloads/SEC company facts/companyfacts.zip, one member (one company) at a time, never unpacked to disk;
        Processed data/Company list/companies.tsv.
Writes: Processed data/Essential items/items by company.tsv and record.json. Refuses to replace an existing table unless
        the person running it passes --overwrite.

One row per company of the list. For each family of tags below, two numbers: the count of different period-end dates with a
value in an annual report (forms of ANNUAL_FORMS), and the same in a filing of any form. A family is a set of tags that
state the same item; the sets are the AI's choice and are written out here so that they can be judged:

  assets            total assets as a tag
  assets_sum        the total of liabilities and equity (equal to total assets on every balance sheet)
  net_assets        net assets, the form in which funds and trusts state what is theirs (a form of equity)
  liabilities       total liabilities
  equity            equity of the owners in any of its legal forms (stockholders, partners, members; international standards)
  cash_ops          net cash from operating activities
  shares            a number of shares or units outstanding or issued, or the weighted average number, in any taxonomy
  eps               earnings per share or per unit (with a profit, it gives a number of shares)
  capex             cash paid for property, plant, equipment and other physical long-lived assets
  ppe               property, plant and equipment on the balance sheet (shows whether the company holds physical assets)
  bank_interest     net interest income, or interest income and interest expense
  bank_nonint_inc   non-interest income;   bank_nonint_exp  non-interest expense
  bank_deposits     deposits;              bank_provision   provision for loan or credit losses
  ins_premiums      premiums earned;       ins_claims       benefits and claims to policyholders

Memory: one company's facts are held at a time (the largest member is tens of megabytes). Pure functions except main.
Run: python -I -B "General tools/find_essential_items.py" [--overwrite]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
COMPANIES = PROJECT / "Processed data" / "Company list" / "companies.tsv"
TARGET = PROJECT / "Processed data" / "Essential items"
ANNUAL_FORMS = ("10-K", "10-K/A", "10-KT", "10-K405", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT/A")

FAMILIES: dict[str, re.Pattern] = {
    "assets": re.compile(r"^Assets$"),
    "assets_sum": re.compile(r"^(LiabilitiesAndStockholdersEquity|EquityAndLiabilities|LiabilitiesAndPartnersCapital|LiabilitiesAndMembersEquity)$"),
    "net_assets": re.compile(r"^(AssetsNet|NetAssetsLiabilities|NetAssets)$"),
    "liabilities": re.compile(r"^Liabilities$"),
    "equity": re.compile(r"^(StockholdersEquity|StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest|PartnersCapital|PartnersCapitalIncludingPortionAttributableToNoncontrollingInterest|MembersEquity|MembersCapital|LimitedLiabilityCompanyLlcMembersEquityIncludingPortionAttributableToNoncontrollingInterest|Equity|EquityAttributableToOwnersOfParent|TrustCorpus|PartnersCapitalAccount.*|CommonStockholdersEquity)$"),
    "cash_ops": re.compile(r"^(NetCashProvidedByUsedInOperatingActivities|NetCashProvidedByUsedInOperatingActivitiesContinuingOperations|CashFlowsFromUsedInOperatingActivities|CashFlowsFromUsedInOperatingActivitiesContinuingOperations|CashFlowsFromUsedInOperations)$"),
    "shares": re.compile(r"(SharesOutstanding|UnitsOutstanding|SharesIssued$|UnitsIssued$|WeightedAverage.*(Shares|Units)|NumberOfSharesIssued|NumberOfSharesOutstanding)"),
    "eps": re.compile(r"^(EarningsPerShare|IncomeLossFromContinuingOperationsPerBasicShare|BasicEarningsLossPerShare|DilutedEarningsLossPerShare|NetIncomeLossPerOutstandingLimitedPartnershipUnit|IncomeLossPerUnit)"),
    "capex": re.compile(r"^(PaymentsToAcquire(PropertyPlantAndEquipment|ProductiveAssets|OtherPropertyPlantAndEquipment|OtherProductiveAssets|MachineryAndEquipment|BuildingsAndImprovements|OilAndGasProperty.*|MiningAssets|RealEstate.*|AndDevelopRealEstate|CommercialRealEstate|ResidentialRealEstate|EquipmentOnLease|Furniture.*|WaterAndWasteWaterSystems)|PaymentsForCapitalImprovements|PaymentsToDevelopRealEstateAssets|PaymentsForConstructionInProcess|PaymentsToExploreAndDevelopOilAndGasProperties|PurchaseOfPropertyPlantAndEquipment.*|PurchaseOfPropertyPlantAndEquipmentIntangibleAssets.*)$"),
    "ppe": re.compile(r"^(PropertyPlantAndEquipmentNet|PropertyPlantAndEquipmentGross|PropertyPlantAndEquipment|RealEstateInvestmentPropertyNet|PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization|OilAndGasPropertyFullCostMethodNet|OilAndGasPropertySuccessfulEffortMethodNet)$"),
    "bank_interest": re.compile(r"^(InterestIncomeExpenseNet|InterestIncomeExpenseAfterProvisionForLoanLoss|InterestAndDividendIncomeOperating|NetInterestIncome|InterestRevenueExpenseNet)$"),
    "bank_nonint_inc": re.compile(r"^NoninterestIncome$"),
    "bank_nonint_exp": re.compile(r"^NoninterestExpense$"),
    "bank_deposits": re.compile(r"^(Deposits|DepositsFromCustomers|InterestBearingDepositLiabilities)$"),
    "bank_provision": re.compile(r"^(ProvisionFor(LoanLeaseAndOtherLosses|LoanAndLeaseLosses|LoanLossesExpensed|CreditLosses|DoubtfulAccounts)|ProvisionForLoanLossesExpensed|FinancingReceivableCreditLossExpenseReversal|ProvisionForOtherCreditLosses|CreditLossExpenseReversal.*|ImpairmentLossOnFinancialAssets)$"),
    "ins_premiums": re.compile(r"^(PremiumsEarnedNet|PremiumsEarnedNet.*|InsuranceRevenue|PremiumsWrittenNet)$"),
    "ins_claims": re.compile(r"^(PolicyholderBenefitsAndClaimsIncurredNet|BenefitsLossesAndExpenses|IncurredClaimsPropertyCasualtyAndLiability|PolicyholderBenefitsAndClaimsIncurred.*|InsuranceServiceExpense|LiabilityForUnpaidClaimsAndClaimsAdjustmentExpenseIncurredClaims1)$"),
}
FAMILY_UNIT_IS_SHARES = {"shares"}


def items_of(facts: dict) -> dict[str, tuple[int, int]]:
    """Pure: for each family, (period ends with a value in annual reports, period ends with a value in any filing)."""
    annual: dict[str, set[str]] = {name: set() for name in FAMILIES}
    every: dict[str, set[str]] = {name: set() for name in FAMILIES}
    for taxonomy_facts in facts.values():
        for tag, body in taxonomy_facts.items():
            families = [name for name, pattern in FAMILIES.items() if pattern.search(tag)]
            if not families:
                continue
            for unit, rows in body.get("units", {}).items():
                for name in families:
                    if (name in FAMILY_UNIT_IS_SHARES) != (unit == "shares") and name == "shares":
                        continue
                    for row in rows:
                        if row.get("val") is None or "end" not in row:
                            continue
                        every[name].add(row["end"])
                        if row.get("form") in ANNUAL_FORMS:
                            annual[name].add(row["end"])
    return {name: (len(annual[name]), len(every[name])) for name in FAMILIES}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace an existing table; only the person running the script decides this")
    arguments = parser.parse_args()
    table = TARGET / "items by company.tsv"
    if table.exists() and not arguments.overwrite:
        print(f"refused | the table exists and --overwrite was not given | {table.relative_to(PROJECT)}")
        return 1
    TARGET.mkdir(parents=True, exist_ok=True)
    with open(COMPANIES, newline="", encoding="utf-8") as handle:
        companies = [(row["company_number"], row["latest_name"], row["industry_code"], row["industry_division"], row["first_quarter"], row["last_quarter"], row["quarters_with_report"]) for row in csv.DictReader(handle, delimiter="\t")]
    archive = zipfile.ZipFile(ARCHIVE)
    members = set(archive.namelist())
    with_file = 0
    with open(table, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "latest_name", "industry_code", "industry_division", "first_quarter", "last_quarter", "quarters_with_report", "has_file_of_tagged_facts", "tags"]
                        + [f"{name}_{kind}" for name in FAMILIES for kind in ("annual", "any")])
        for number, name, code, division, first, last, quarters in companies:
            member = f"CIK{int(number):010d}.json"
            if member not in members:
                writer.writerow([number, name, code, division, first, last, quarters, "no", 0] + [0] * (2 * len(FAMILIES)))
                continue
            with_file += 1
            facts = json.loads(archive.read(member)).get("facts", {})
            counts = items_of(facts)
            writer.writerow([number, name, code, division, first, last, quarters, "yes", sum(len(body) for body in facts.values())] + [value for family in FAMILIES for value in counts[family]])
    record = {"what": "essential items per company in tagged facts; see the script's text", "companies": len(companies), "companies_with_a_file_of_tagged_facts": with_file,
              "inputs": [{"file": str(ARCHIVE.relative_to(PROJECT)), "sha256": sha256_of(ARCHIVE)}, {"file": str(COMPANIES.relative_to(PROJECT)), "sha256": sha256_of(COMPANIES)}],
              "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (TARGET / "record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"companies | {len(companies)} | with a file of tagged facts | {with_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Choose, by stated rules on the tag's name, which tags of the catalogue count as off-balance-sheet commitments, and put each in a family.

Both sides are chosen, on the student's ruling of entry 211: costs and possible losses, and also revenue, receipts and
possible gains that are bound by contract and not on the balance sheet.

Written by the AI (Claude Fable 5.2) on 2026-11-25, for the student's orders of entries 205 and 206. The rules below were
written by the AI after reading the catalogue's tags that hold commitment words in name, label or description ("Processed
data/Commitments/tag catalogue.tsv", made by find_commitment_facts.py); they are the AI's choice and can be changed by the
student. A tag is given the family of the FIRST rule that its name matches; a name that matches an EXCLUDE pattern is left out.

Each chosen tag is also marked "total" or "part": a part is one line of a schedule by year (due in the second year, and so
on), a rate, a number of claims, or another piece that must not be added to the total.

Outputs: "Processed data/Commitments/commitment tags.tsv" (the chosen tags) and "tags in the wide net not chosen.tsv"
(for reading: what the rules leave out). Nothing is replaced unless --overwrite is passed.

Run:  python -I -B choose_commitment_tags.py [--overwrite]
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
FOLDER = PROJECT / "Processed data" / "Commitments"
EXCLUDE = re.compile(r"(?<!FutureMinimumPayments)Receivable(?!s?$)|Sublease|TaxBenefit|IncomeTax|TaxLoss|FeePercentage|FeeAmount|Fees|Description|Policy|TextBlock|Abstract|InterestIncludedInPayments|PresentValue|"
                     r"UndiscountedExcessAmount|Accrual|Accrued|Recorded(?!Unconditional)|^RecordedUnconditional|CreditLoss|GainLoss|Pension|DefinedBenefit|AssetRetirement|"
                     r"ShareBased|Stock|Shares|Deferred|Derivative|SecuritiesSold|RepurchaseAgreement|Pledged|Collateral|Covenant|Insurance|ExplanationOf|Percentage")
RULES: tuple[tuple[str, str], ...] = (
    ("revenue under contract, not yet recognized", r"^RevenueRemainingPerformanceObligation$|Backlog|^ContractWithCustomerPerformanceObligation.*Unsatisfied|TransactionPriceAllocatedToRemainingPerformanceObligations"),
    ("lease payments to be received", r"^OperatingLeasesFutureMinimumPaymentsReceivable|^LessorOperatingLeasePayments?ToBeReceived|^SalesTypeAndDirectFinancingLeasesLeaseReceivablePaymentsToBeReceived|^SalesTypeLeaseLeaseReceivable.*ToBeReceived|^DirectFinancingLease.*ToBeReceived|MinimumLeasePaymentsReceivable"),
    ("possible gains", r"^GainContingency|^UnrecordedGainContingency"),
    ("purchase obligations", r"^(?:UnrecordedUnconditionalPurchaseObligation|PurchaseObligation|LongTermPurchaseCommitment|PurchaseCommitment|SupplyCommitment|SignificantPurchaseCommitment|SignificantSupplyCommitment)"),
    ("contractual obligations, as the company totals them", r"^ContractualObligation"),
    ("other commitments", r"^OtherCommitment|^CommitmentsAndContingencies$|^ContractualCommitments|^CapitalCommitments|^CommitmentsForAcquisition|^CommitmentsToAcquire|^ConstructionCommitment|^CommitmentsForDevelopment"),
    ("lease payments not yet started", r"NotYetCommenced"),
    ("operating lease payments (off the balance sheet in reports before 2019; on it since)", r"^(?:OperatingLeasesFutureMinimumPayments|LesseeOperatingLeaseLiabilityPaymentsDue)"),
    ("capital and finance lease payments (on the balance sheet)", r"^(?:CapitalLeasesFutureMinimumPayments|FinanceLeaseLiabilityPaymentsDue|FinanceLeaseLiabilityPaymentDue)"),
    ("guarantees, letters of credit, surety", r"^GuaranteeObligations|LettersOfCreditOutstanding|LetterOfCredit|Surety|^Guarantees|MaximumPotential|^Indemnif"),
    ("lending and funding commitments", r"CommitmentsToExtendCredit|CommitmentToLend|Unfunded|^UnusedCommitments|Undrawn|^OffBalanceSheet|OffbalanceSheetRisk|FairValueDisclosureOffbalance|CommitmentsToFund|CommitmentToFund|CommitmentsToInvest|CommitmentToInvest|^LoanCommitments?$|EquityMethodInvestment.*Commitment|CapitalCall"),
    ("exposure to entities not consolidated", r"VariableInterestEntity.*MaximumLossExposure|MaximumExposureToLoss"),
    ("possible losses from disputes", r"^LossContingency(?:EstimateOfPossibleLoss|RangeOfPossibleLoss|DamagesSoughtValue|DamagesAwardedValue)|^LitigationSettlementAmountAwardedToOtherParty"),
)
PART = re.compile(r"Due(?:In|After|Within|Next|Year|Thereafter|Current)|(?:Receivable|Received)(?:In|Current|Thereafter|Next|Two|Three|Four|Five|After|Remainder|Rolling)|OnFirstAnniversary|On(?:Second|Third|Fourth|Fifth)Anniversary|DueAfterFiveYears|RemainderOfFiscalYear|Rolling|Percent|Number|Term|Period|Rate|YearOne|YearTwo|YearThree|YearFour|YearFive")


def family_of(tag: str) -> str:
    """The family of a tag's name by the first rule that matches, or '' if none matches or the name is excluded. Pure."""
    if EXCLUDE.search(tag):
        return ""
    for family, pattern in RULES:
        if re.search(pattern, tag):
            return family
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the script decides this")
    arguments = parser.parse_args()
    chosen_file, left_file = FOLDER / "commitment tags.tsv", FOLDER / "tags in the wide net not chosen.tsv"
    if (chosen_file.exists() or left_file.exists()) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    counts: dict[str, list[int]] = {}
    with open(FOLDER / "tag catalogue.tsv", newline="", encoding="utf-8") as source, open(chosen_file, "w", encoding="utf-8", newline="") as chosen_handle, open(left_file, "w", encoding="utf-8", newline="") as left_handle:
        chosen, left = csv.writer(chosen_handle, delimiter="\t", lineterminator="\n"), csv.writer(left_handle, delimiter="\t", lineterminator="\n")
        chosen.writerow(["taxonomy", "tag", "family", "total_or_part", "companies_using_it_in_annual_reports", "label"])
        left.writerow(["taxonomy", "tag", "companies_using_it_in_annual_reports", "label"])
        for row in csv.DictReader(source, delimiter="\t"):
            family = family_of(row["tag"])
            if family:
                kind = "part" if PART.search(row["tag"]) else "total"
                chosen.writerow([row["taxonomy"], row["tag"], family, kind, row["companies_using_it_in_annual_reports"], row["label"]])
                entry = counts.setdefault(family, [0, 0])
                entry[kind == "total"] += 1
            elif row["in_the_wide_net"] == "yes":
                left.writerow([row["taxonomy"], row["tag"], row["companies_using_it_in_annual_reports"], row["label"]])
    for family, (parts, totals) in counts.items():
        print(f"family | {family} | tags marked total {totals} | tags marked part {parts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

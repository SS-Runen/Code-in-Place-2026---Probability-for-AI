#!/usr/bin/env python3
"""Values of the other company items for each fiscal year (stage 6 of `Data collection pipeline.md`), from the SEC's file of all tagged company facts.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 16:25 (decision record, entry 398): "Find the values of other company items, prices, and all remaining economy series and tables of measures."
Profit (C01 of `Measures register.tsv`) is stage 4 (`find_company_profit.py`); this program does the same for the other items in use: C02 to C12, the helper H03 and the raw items of the bank and insurer measures (B01 to B03, I01).
Every choice of tags and every rule below is the AI's, written out so that it can be judged; the student has not ruled on them. Nothing here decides an open ruling of the register: where a ruling is open, every candidate is written as its own item.

Input: `Data downloads/SEC company facts/companyfacts.zip` (one JSON file per company), read one company at a time, never unpacked; only the covered companies of `Processed data/Collection coverage/companies.tsv`;
       `Processed data/Commitments/commitment tags.tsv` (the tags that state the total of a family of commitments). The file holds only facts without a breakdown (no share classes, no segments).

Which facts count. Only facts of an annual report (the forms of `find_company_profit.py`). For each fiscal year end and tag the value of the report that was filed first: the number first made public, as for profit.
  period "year": a fact that covers 350 to 380 days (as for profit); its end is the fiscal year end.
  period "date": a fact at one date that is a fiscal year end of the company. A company's fiscal year ends are: every fiscal year end of its profit by `find_company_profit.py`; the ends of its year facts of cash from operations and total revenue;
                 and for each annual report the latest date of a balance-sheet total in it (so that a company with a balance sheet and no profit keeps its balance-sheet items).
  period "either" (commitments only): a date fact at a fiscal year end, or a year fact.

Items (the column `item`; the same list with its tags in their order is written to `items.tsv`):
  rule "first": the tags are tried in their order and the first with a value for the fiscal year end is taken. The tag and what it states are written beside the value (columns tag, method).
  C02 total assets; C03 equity, the total including non-controlling interests where it is tagged, else the owners' (the reading rule of the register); C03_owners equity of the owners alone;
  C04 cash from operations; C05 share pay; C06 buybacks; C12 physical assets, net; H03 total liabilities;
  C09_operating_lease_liability, C09_lease_liabilities_international, C09_finance_lease_liability, C09_future_minimum_operating_lease_payments (the note total of reports before 2019): four items, not combined here;
  C10_balance_sheet_count, C10_issued, C10_weighted_average_basic, C10_weighted_average_diluted: the candidates for the number of shares (which count and date is the student's open ruling);
  C10_cover_page_count: the count of the cover page (dei EntityCommonStockSharesOutstanding), tied to the fiscal year of its report; its own date stands in the column note;
  B_net_interest_income, B_interest_income, B_interest_expense, B_noninterest_income, B_noninterest_expense, B_amortization_of_intangibles, B_deposits; I_premiums_earned, I_claims_and_benefits.
  C07 capital expenditure: first the five main tags (CAPEX_MAIN) in their order; if none has a value, the largest absolute value among the other tags of the family "capex" of `find_essential_items.py` (the method says so: it may be a part).
      C07_wide_net: only where C07 has no value, the largest line of the wide net "spend" of `find_physical_assets_and_capex.py`: a candidate, not capital expenditure by the register. The zero rule of C07 is NOT applied: a missing value stays missing.
  C11 revenue: the largest value among the total-revenue tags (REVENUE_TOTAL). C11_wide_net: only where C11 has no value, the largest line among the other tags of the net "revenue" of `find_revenue.py`: a candidate that may be a part of revenue.
      No revenue is worked out from other lines (the student's ruling of entry 344 for banks, lenders, insurers, funds and trusts).
  "C08 total: <family>": for each family of commitments with a tag for its total, that total (tags in the order of the number of companies that use them). How commitments enter a measure is the student's open ruling: no measure is built.
Limits known to the AI: values in two currencies are compared as numbers by the rules "largest" (rare: a company that changed its reporting currency within one year); a company whose share count is tagged by share class has no count here.

Outputs under `Processed data/Company item values/`: `item values by company and fiscal year.tsv.gz` (one row per company, fiscal year end and item, with unit, taxonomy, tag, method, date filed and form),
  `companies and items.tsv` (one row per covered company: fiscal year ends and, per item, the number of fiscal years with a value), `items.tsv` (the legend) and `record.json`. Nothing is replaced unless --overwrite is passed.
Bounds: one company's facts are in memory at a time (a member above MAX_MEMBER_BYTES stops the run); rows are written as they are found.
Run:  python -I -B "General tools/find_item_values.py" [--overwrite] [--limit N]        Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import importlib.util
import io
import json
import sys
import time
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
COVERAGE = PROJECT / "Processed data" / "Collection coverage" / "companies.tsv"
COMMITMENT_TAGS = PROJECT / "Processed data" / "Commitments" / "commitment tags.tsv"
OUT_FOLDER = PROJECT / "Processed data" / "Company item values"
MAX_MEMBER_BYTES = 400_000_000
TAXONOMY_ORDER = ("us-gaap", "ifrs-full")


def load(name: str):
    """Another program of this folder as a module, so that its lists of tags are used here unchanged."""
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


PROFIT = load("find_company_profit")
ANNUAL_FORMS = PROFIT.ANNUAL_FORMS
CAPEX_FAMILY = load("find_essential_items").FAMILIES["capex"]
_PHYSICAL = load("find_physical_assets_and_capex")
SPEND_NET, SPEND_SKIP = _PHYSICAL.NETS["spend"], _PHYSICAL.SKIP
_REVENUE = load("find_revenue")
REVENUE_NET, REVENUE_SKIP = _REVENUE.NETS["revenue"], _REVENUE.SKIP

CASH_FROM_OPERATIONS = (("read: net cash from operating activities", "NetCashProvidedByUsedInOperatingActivities"),
                        ("read: net cash from operating activities (international standards)", "CashFlowsFromUsedInOperatingActivities"),
                        ("read: net cash from operating activities, continuing operations only", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
                        ("read: net cash from operating activities, continuing operations only (international standards)", "CashFlowsFromUsedInOperatingActivitiesContinuingOperations"),
                        ("read: cash generated from operations before interest and tax paid (international standards; a sub-total, not the net cash from operating activities)", "CashFlowsFromUsedInOperations"))
REVENUE_TOTAL = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "RevenuesNetOfInterestExpense", "Revenue", "RevenueFromContractsWithCustomers")
BALANCE_TOTALS = ("Assets", "LiabilitiesAndStockholdersEquity", "EquityAndLiabilities", "LiabilitiesAndPartnersCapital", "LiabilitiesAndMembersEquity", "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "Equity", "AssetsNet")
YEAR_TAGS = tuple(tag for _method, _taxonomy, tags in PROFIT.READ_METHODS for tag in tags) + tuple(PROFIT.BEFORE_TAX) + tuple(tag for _method, tag in CASH_FROM_OPERATIONS[:4]) + REVENUE_TOTAL
OWNERS_EQUITY = (("read: equity of the owners", "StockholdersEquity"), ("read: equity of the owners (international standards)", "EquityAttributableToOwnersOfParent"), ("read: partners' capital", "PartnersCapital"),
                 ("read: members' equity", "MembersEquity"), ("read: members' capital", "MembersCapital"), ("read: equity of the common shareholders", "CommonStockholdersEquity"), ("read: trust corpus", "TrustCorpus"))
CAPEX_MAIN = (("read: payments to acquire property, plant and equipment", "PaymentsToAcquirePropertyPlantAndEquipment"), ("read: payments to acquire productive assets", "PaymentsToAcquireProductiveAssets"),
              ("read: purchase of property, plant and equipment (international standards)", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"), ("read: payments for capital improvements", "PaymentsForCapitalImprovements"),
              ("read: payments to acquire other property, plant and equipment", "PaymentsToAcquireOtherPropertyPlantAndEquipment"))
# (item, what it is, period, unit, (method, tag) in the order in which they are tried)
SPEC = (
    ("C02", "total assets", "date", "money", (("read: total assets", "Assets"), ("read: total of liabilities and equity (equal to total assets on a balance sheet)", "LiabilitiesAndStockholdersEquity"),
                                                ("read: total of equity and liabilities (international standards; equal to total assets)", "EquityAndLiabilities"), ("read: total of liabilities and partners' capital (equal to total assets)", "LiabilitiesAndPartnersCapital"),
                                                ("read: total of liabilities and members' equity (equal to total assets)", "LiabilitiesAndMembersEquity"))),
    ("C03", "equity: the total including non-controlling interests where it is tagged, else the owners' equity, else the net assets of a fund or trust", "date", "money", (
        ("read: total equity including non-controlling interests", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"), ("read: total equity (international standards)", "Equity"),
        ("read: partners' capital including non-controlling interests", "PartnersCapitalIncludingPortionAttributableToNoncontrollingInterest"),
        ("read: members' equity including non-controlling interests", "LimitedLiabilityCompanyLlcMembersEquityIncludingPortionAttributableToNoncontrollingInterest")) + OWNERS_EQUITY + (
        ("read: net assets of a fund or trust", "AssetsNet"), ("read: net assets of a fund or trust", "NetAssets"), ("read: net assets of a fund or trust", "NetAssetsLiabilities"))),
    ("C03_owners", "equity of the owners alone (without non-controlling interests)", "date", "money", OWNERS_EQUITY),
    ("C04", "cash from operations; the total including discontinued operations before a line for continuing operations", "year", "money", CASH_FROM_OPERATIONS),
    ("C05", "share pay", "year", "money", (("read: the register's tag", "ShareBasedCompensation"), ("read: another tag for the expense of share pay (the AI's addition)", "AllocatedShareBasedCompensationExpense"),
                                             ("read: adjustment for share-based payments (international standards; the AI's addition)", "AdjustmentsForSharebasedPayments"),
                                             ("read: expense from share-based payments to employees (international standards; the AI's addition)", "ExpenseFromSharebasedPaymentTransactionsWithEmployees"))),
    ("C06", "buybacks", "year", "money", (("read: the register's tag", "PaymentsForRepurchaseOfCommonStock"), ("read: payments for the repurchase of equity (the AI's addition)", "PaymentsForRepurchaseOfEquity"),
                                            ("read: payments to acquire or redeem the entity's shares (international standards; the AI's addition)", "PaymentsToAcquireOrRedeemEntitysShares"))),
    ("C09_operating_lease_liability", "operating lease liability of the balance sheet (reports from 2019)", "date", "money", (("read: the register's tag", "OperatingLeaseLiability"),)),
    ("C09_lease_liabilities_international", "lease liabilities under international standards", "date", "money", (("read: lease liabilities (international standards)", "LeaseLiabilities"),)),
    ("C09_finance_lease_liability", "finance lease liability of the balance sheet", "date", "money", (("read: finance lease liability", "FinanceLeaseLiability"),)),
    ("C09_future_minimum_operating_lease_payments", "total of the future minimum payments under operating leases, from the notes (reports before 2019)", "date", "money", (("read: future minimum operating lease payments, total", "OperatingLeasesFutureMinimumPaymentsDue"),)),
    ("C10_balance_sheet_count", "shares outstanding at the balance sheet date", "date", "shares", (("read: common shares outstanding", "CommonStockSharesOutstanding"), ("read: number of shares outstanding (international standards)", "NumberOfSharesOutstanding"))),
    ("C10_issued", "shares issued at the balance sheet date", "date", "shares", (("read: common shares issued", "CommonStockSharesIssued"), ("read: number of shares issued (international standards)", "NumberOfSharesIssued"))),
    ("C10_weighted_average_basic", "weighted average number of shares of the year, basic", "year", "shares", (("read: weighted average shares, basic", "WeightedAverageNumberOfSharesOutstandingBasic"), ("read: weighted average shares (international standards)", "WeightedAverageShares"))),
    ("C10_weighted_average_diluted", "weighted average number of shares of the year, diluted", "year", "shares", (("read: weighted average shares, diluted", "WeightedAverageNumberOfDilutedSharesOutstanding"), ("read: adjusted weighted average shares (international standards)", "AdjustedWeightedAverageShares"))),
    ("C12", "physical assets, net, as one balance-sheet line", "date", "money", (
        ("read: property, plant and equipment, net", "PropertyPlantAndEquipmentNet"), ("read: property, plant and equipment with finance lease right-of-use assets, net", "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization"),
        ("read: property, plant and equipment (international standards)", "PropertyPlantAndEquipment"), ("read: real estate investment property, net", "RealEstateInvestmentPropertyNet"),
        ("read: oil and gas property, net (full cost method)", "OilAndGasPropertyFullCostMethodNet"), ("read: oil and gas property, net (successful efforts method)", "OilAndGasPropertySuccessfulEffortMethodNet"),
        ("read: property, plant and equipment, GROSS (before depreciation; not net)", "PropertyPlantAndEquipmentGross"))),
    ("H03", "total liabilities", "date", "money", (("read: total liabilities", "Liabilities"),)),
    ("B_net_interest_income", "net interest income", "year", "money", (("read: net interest income", "InterestIncomeExpenseNet"), ("read: net interest income (another tag)", "NetInterestIncome"), ("read: net interest revenue (another tag)", "InterestRevenueExpenseNet"))),
    ("B_interest_income", "interest and dividend income, before interest expense", "year", "money", (("read: interest and dividend income", "InterestAndDividendIncomeOperating"),)),
    ("B_interest_expense", "interest expense", "year", "money", (("read: interest expense", "InterestExpense"),)),
    ("B_noninterest_income", "non-interest income", "year", "money", (("read: non-interest income", "NoninterestIncome"),)),
    ("B_noninterest_expense", "non-interest expense", "year", "money", (("read: non-interest expense", "NoninterestExpense"),)),
    ("B_amortization_of_intangibles", "amortization of intangible assets", "year", "money", (("read: amortization of intangible assets", "AmortizationOfIntangibleAssets"),)),
    ("B_deposits", "deposits (the total; the tag for interest-bearing deposits alone is left out)", "date", "money", (("read: deposits", "Deposits"), ("read: deposits from customers (international standards)", "DepositsFromCustomers"))),
    ("I_premiums_earned", "premiums earned", "year", "money", (("read: premiums earned, net", "PremiumsEarnedNet"), ("read: insurance revenue (international standards)", "InsuranceRevenue"))),
    ("I_claims_and_benefits", "claims and benefits to policyholders", "year", "money", (
        ("read: policyholder benefits and claims incurred, net", "PolicyholderBenefitsAndClaimsIncurredNet"), ("read: incurred claims, property and casualty", "IncurredClaimsPropertyCasualtyAndLiability"),
        ("read: benefits, losses AND expenses (wider than claims)", "BenefitsLossesAndExpenses"), ("read: insurance service expense (international standards; wider than claims)", "InsuranceServiceExpense"))),
)
SPECIAL_ITEMS = (
    ("C07", "capital expenditure: cash paid for long-lived physical assets", "year", "money", "first of: " + ", ".join(tag for _method, tag in CAPEX_MAIN) + "; else the largest absolute value among the other tags of the family 'capex' of find_essential_items.py"),
    ("C07_wide_net", "a candidate where C07 has no value: the largest line of the wide net 'spend' of find_physical_assets_and_capex.py (it may be a part, or a purchase of another kind)", "year", "money", "largest absolute value of the net"),
    ("C11", "revenue: total revenue or net sales of the year", "year", "money", "largest of: " + ", ".join(REVENUE_TOTAL)),
    ("C11_wide_net", "a candidate where C11 has no value: the largest line among the other tags of the net 'revenue' of find_revenue.py (it may be a part of revenue)", "year", "money", "largest value of the net"),
    ("C10_cover_page_count", "shares outstanding as stated on the cover page of the annual report, dated near the filing; the date of the count stands in the column note", "date of its own", "shares", "dei EntityCommonStockSharesOutstanding, tied to the fiscal year end of its report"),
    ("C08 total: <family>", "the total of a family of commitments, one item per family of `Processed data/Commitments/commitment tags.tsv` that has a tag for its total", "either", "money", "first of the family's total tags, in the order of the number of companies that use them"),
)
COUNTED = tuple(item for item, *_rest in SPEC) + ("C07", "C07_wide_net", "C11", "C11_wide_net", "C10_cover_page_count", "C08 (any family)")


def rows_of(facts: dict, tag: str):
    """(taxonomy, unit, fact) for every fact of a tag, in every taxonomy of the company's facts, us-gaap and ifrs-full first. Pure."""
    for taxonomy in [name for name in TAXONOMY_ORDER if name in facts] + sorted(name for name in facts if name not in TAXONOMY_ORDER):
        for unit, rows in facts[taxonomy].get(tag, {}).get("units", {}).items():
            for row in rows:
                yield taxonomy, unit, row


def unit_fits(unit: str, unit_kind: str) -> bool:
    """'shares': the unit shares. 'money': a currency, so not a ratio (a unit with '/'), not shares and not a pure number. Pure."""
    return unit == "shares" if unit_kind == "shares" else ("/" not in unit and unit not in ("shares", "pure"))


def period_kind(row: dict) -> str:
    """'year' for a fact that covers 350 to 380 days, 'date' for a fact at one date, '' for any other fact or a fact without a number. Pure."""
    value = row.get("val")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or "end" not in row:
        return ""
    if "start" not in row:
        return "date"
    try:
        days = (dt.date.fromisoformat(row["end"]) - dt.date.fromisoformat(row["start"])).days
    except ValueError:
        return ""
    return "year" if 350 <= days <= 380 else ""


def earlier(candidate: tuple, previous: tuple | None) -> bool:
    """Whether a found value (…, date filed at index 2, …, report number at index 6) was filed before another; a value without a date filed counts as filed last. Pure."""
    return previous is None or (candidate[2] or "9999", candidate[6]) < (previous[2] or "9999", previous[6])


def fiscal_year_ends(facts: dict) -> tuple[set[str], dict[str, str]]:
    """(the company's fiscal year ends, {report number: the fiscal year end of that annual report}). Pure. See the program's text for the three sources of a fiscal year end.
    The fiscal year end of a report is the latest end of its year facts (YEAR_TAGS); for a report without such a fact, the latest date of its balance-sheet totals."""
    ends, by_year_fact, by_balance = set(PROFIT.profit_by_year(facts)), {}, {}
    for tags, wanted, target in ((YEAR_TAGS, "year", by_year_fact), (BALANCE_TOTALS, "date", by_balance)):
        for tag in tags:
            for _taxonomy, _unit, row in rows_of(facts, tag):
                if row.get("form") in ANNUAL_FORMS and period_kind(row) == wanted:
                    report = row.get("accn", "")
                    target[report] = max(target.get(report, ""), row["end"])
                    if wanted == "year":
                        ends.add(row["end"])
    ends |= set(by_balance.values())
    return ends, {**by_balance, **by_year_fact}


def values_of(facts: dict, tag: str, kind: str, unit_kind: str, year_ends: set[str]) -> dict[str, tuple]:
    """{fiscal year end: (value, unit, date filed, form, taxonomy, tag, report number)} for one tag from annual reports; for each fiscal year end the value of the report filed first. Pure.
    kind 'year': facts that cover 350 to 380 days. kind 'date': facts at one date that is in `year_ends`. kind 'either': both."""
    found: dict[str, tuple] = {}
    for taxonomy, unit, row in rows_of(facts, tag):
        if row.get("form") not in ANNUAL_FORMS or not unit_fits(unit, unit_kind):
            continue
        period = period_kind(row)
        if not period or (kind != "either" and period != kind) or (period == "date" and row["end"] not in year_ends):
            continue
        candidate = (float(row["val"]), unit, row.get("filed", ""), row["form"], taxonomy, tag, row.get("accn", ""))
        if earlier(candidate, found.get(row["end"])):
            found[row["end"]] = candidate
    return found


def first_with_a_value(facts: dict, sources, kind: str, unit_kind: str, year_ends: set[str]) -> dict[str, tuple[tuple, str]]:
    """{fiscal year end: (found value, method)}: the (method, tag) pairs are tried in their order and the first with a value for a fiscal year end is taken. Pure."""
    result: dict[str, tuple[tuple, str]] = {}
    for method, tag in sources:
        for end, found in values_of(facts, tag, kind, unit_kind, year_ends).items():
            result.setdefault(end, (found, method))
    return result


def largest_of(facts: dict, tags, kind: str, unit_kind: str, year_ends: set[str], absolute: bool = False) -> dict[str, tuple[tuple, int]]:
    """{fiscal year end: (the found value that is largest among the tags, the number of the tags with a value)}; with `absolute` the largest absolute value. Of two equal values the earlier tag of the list is taken. Pure."""
    best: dict[str, tuple] = {}
    counts: dict[str, int] = {}
    for tag in tags:
        for end, found in values_of(facts, tag, kind, unit_kind, year_ends).items():
            counts[end] = counts.get(end, 0) + 1
            size = abs(found[0]) if absolute else found[0]
            if end not in best or size > (abs(best[end][0]) if absolute else best[end][0]):
                best[end] = found
    return {end: (found, counts[end]) for end, found in best.items()}


def tags_matching(facts: dict, pattern, skip=None) -> list[str]:
    """The names of the company's tags that a net catches (and its skip words do not), in alphabetical order, each once. Pure."""
    return sorted({tag for taxonomy_facts in facts.values() for tag in taxonomy_facts if pattern.search(tag) and not (skip is not None and skip.search(tag))})


def cover_page_counts(facts: dict, end_of_report: dict[str, str]) -> dict[str, tuple]:
    """{fiscal year end: (value, unit, date filed, form, taxonomy, tag, report number, date of the count)}: the share count of the cover page of each annual report, tied to that report's fiscal year end; the report filed first. Pure."""
    found: dict[str, tuple] = {}
    for taxonomy, unit, row in rows_of(facts, "EntityCommonStockSharesOutstanding"):
        if unit != "shares" or row.get("form") not in ANNUAL_FORMS or period_kind(row) != "date":
            continue
        year_end = end_of_report.get(row.get("accn", ""))
        if year_end is None:
            continue
        candidate = (float(row["val"]), unit, row.get("filed", ""), row["form"], taxonomy, "EntityCommonStockSharesOutstanding", row.get("accn", ""), row["end"])
        if earlier(candidate, found.get(year_end)):
            found[year_end] = candidate
    return found


def item_values(facts: dict, commitment_totals: dict[str, list[str]]) -> list[tuple]:
    """Every item value of one company: rows (fiscal year end, item, value, unit, taxonomy, tag, method, date filed, form, note), in the order of fiscal year end and item. Pure.
    commitment_totals: {family of commitments: its total tags in the order in which they are tried}."""
    year_ends, end_of_report = fiscal_year_ends(facts)
    rows: list[tuple] = []

    def add(item: str, end: str, found: tuple, method: str, note: str = "") -> None:
        rows.append((end, item, found[0], found[1], found[4], found[5], method, found[2], found[3], note))

    for item, _what, kind, unit_kind, sources in SPEC:
        for end, (found, method) in first_with_a_value(facts, sources, kind, unit_kind, year_ends).items():
            add(item, end, found, method)
    main_tags = {tag for _method, tag in CAPEX_MAIN}
    main = first_with_a_value(facts, CAPEX_MAIN, "year", "money", year_ends)
    family = largest_of(facts, [tag for tag in tags_matching(facts, CAPEX_FAMILY) if tag not in main_tags], "year", "money", year_ends, absolute=True)
    wide = largest_of(facts, [tag for tag in tags_matching(facts, SPEND_NET, SPEND_SKIP) if tag not in main_tags and not CAPEX_FAMILY.search(tag)], "year", "money", year_ends, absolute=True)
    for end, (found, method) in main.items():
        add("C07", end, found, method)
    for end, (found, count) in family.items():
        if end not in main:
            add("C07", end, found, "largest of the other tags of the family (it may be a part of the spending)", f"tags of the family with a value: {count}")
    for end, (found, count) in wide.items():
        if end not in main and end not in family:
            add("C07_wide_net", end, found, "largest line of the wide net (a candidate: it may be a part, or a purchase of another kind)", f"tags of the net with a value: {count}")
    totals = largest_of(facts, REVENUE_TOTAL, "year", "money", year_ends)
    for end, (found, count) in totals.items():
        add("C11", end, found, "read: the largest of the total-revenue tags", f"total-revenue tags with a value: {count}")
    others = largest_of(facts, [tag for tag in tags_matching(facts, REVENUE_NET, REVENUE_SKIP) if tag not in REVENUE_TOTAL], "year", "money", year_ends)
    for end, (found, count) in others.items():
        if end not in totals:
            add("C11_wide_net", end, found, "largest line of the wide net of revenue tags (a candidate: it may be a part of revenue)", f"tags of the net with a value: {count}")
    for end, found in cover_page_counts(facts, end_of_report).items():
        add("C10_cover_page_count", end, found, "read: the count of the cover page, dated near the filing", f"date of the count: {found[7]}")
    for family_name, tags in commitment_totals.items():
        for end, (found, method) in first_with_a_value(facts, [("read: a tag for the total of the family", tag) for tag in tags], "either", "money", year_ends).items():
            add(f"C08 total: {family_name}", end, found, method)
    return sorted(rows, key=lambda row: (row[0], row[1]))


def commitment_totals_of(path: Path) -> dict[str, list[str]]:
    """{family: its total tags, the tag used by the most companies first} from the table of commitment tags."""
    families: dict[str, list[tuple[int, str]]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["total_or_part"] == "total":
                families.setdefault(row["family"], []).append((-int(row["companies_using_it_in_annual_reports"] or 0), row["tag"]))
    return {family: [tag for _count, tag in sorted(tags)] for family, tags in sorted(families.items())}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the program decides this")
    parser.add_argument("--limit", type=int, default=0, help="read at most this many covered companies (for a trial); 0 = all")
    parser.add_argument("--archive", default=str(ARCHIVE), help="another path only in tests")
    parser.add_argument("--coverage", default=str(COVERAGE), help="another path only in tests")
    parser.add_argument("--commitment-tags", default=str(COMMITMENT_TAGS), help="another path only in tests")
    parser.add_argument("--out-folder", default=str(OUT_FOLDER), help="another path only in tests")
    arguments = parser.parse_args(argv)
    out, archive_path, coverage_path, commitments_path = Path(arguments.out_folder), Path(arguments.archive), Path(arguments.coverage), Path(arguments.commitment_tags)
    values_file, companies_file, legend_file = out / "item values by company and fiscal year.tsv.gz", out / "companies and items.tsv", out / "items.tsv"
    if any(path.exists() for path in (values_file, companies_file, legend_file)) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    with open(coverage_path, encoding="utf-8", newline="") as handle:
        covered = sorted((row["company_number"] for row in csv.DictReader(handle, delimiter="\t") if row["covered"] == "yes"), key=int)
    commitment_totals = commitment_totals_of(commitments_path)
    archive = zipfile.ZipFile(archive_path)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    out.mkdir(parents=True, exist_ok=True)
    with open(legend_file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["item", "what_it_is", "period", "unit", "rule_and_tags_in_their_order"])
        for item, what, kind, unit_kind, sources in SPEC:
            writer.writerow([item, what, kind, unit_kind, "first of: " + ", ".join(tag for _method, tag in sources)])
        for row in SPECIAL_ITEMS:
            writer.writerow(row)
        for family, tags in commitment_totals.items():
            writer.writerow([f"C08 total: {family}", "the total of this family of commitments", "either", "money", "first of: " + ", ".join(tags)])
    counts = {"covered companies": len(covered), "covered companies read": 0, "no file of tagged facts": 0, "file of tagged facts but no item value": 0, "at least one item value": 0, "rows written": 0}
    item_rows: dict[str, int] = {}
    item_companies: dict[str, int] = {}
    with open(values_file, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as packed, io.TextIOWrapper(packed, encoding="utf-8", newline="") as values_handle, open(companies_file, "w", encoding="utf-8", newline="") as companies_handle:
        values_writer = csv.writer(values_handle, delimiter="\t", lineterminator="\n")
        companies_writer = csv.writer(companies_handle, delimiter="\t", lineterminator="\n")
        values_writer.writerow(["company_number", "fiscal_year_end", "item", "value", "unit", "taxonomy", "tag", "method", "date_filed", "form", "note"])
        companies_writer.writerow(["company_number", "has_file_of_tagged_facts", "fiscal_year_ends_with_a_value"] + [f"years_with_{item}" for item in COUNTED])
        for company in covered:
            if arguments.limit and counts["covered companies read"] >= arguments.limit:
                break
            counts["covered companies read"] += 1
            member = members.get(company)
            if member is None:
                counts["no file of tagged facts"] += 1
                companies_writer.writerow([company, "no", 0] + [0] * len(COUNTED))
                continue
            if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
                raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
            rows = item_values(json.loads(archive.read(member)).get("facts", {}), commitment_totals)
            counts["at least one item value" if rows else "file of tagged facts but no item value"] += 1
            years: dict[str, set[str]] = {}
            for end, item, value, unit, taxonomy, tag, method, filed, form, note in rows:
                values_writer.writerow([company, end, item, f"{value:.2f}", unit, taxonomy, tag, method, filed, form, note])
                years.setdefault(item, set()).add(end)
                if item.startswith("C08 total: "):
                    years.setdefault("C08 (any family)", set()).add(end)
            counts["rows written"] += len(rows)
            for item, ends in years.items():
                item_rows[item] = item_rows.get(item, 0) + len(ends)
                item_companies[item] = item_companies.get(item, 0) + 1
            companies_writer.writerow([company, "yes", len({end for end, *_rest in rows})] + [len(years.get(item, ())) for item in COUNTED])
    record = {"what": "values of the other company items by fiscal year; see the program's text", "counts": counts, "fiscal years with a value by item": dict(sorted(item_rows.items())), "companies with a value by item": dict(sorted(item_companies.items())),
              "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (archive_path, coverage_path, commitments_path)], "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (out / "record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    for label, count in counts.items():
        print(f"count | {label} | {count}")
    for item in sorted(item_rows):
        print(f"item | {item} | fiscal years with a value {item_rows[item]} | companies {item_companies[item]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

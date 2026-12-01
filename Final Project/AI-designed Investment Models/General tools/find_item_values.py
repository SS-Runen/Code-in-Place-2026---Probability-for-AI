#!/usr/bin/env python3
"""Values of the other company items for each fiscal year (stage 6 of `Data collection pipeline.md`), from the SEC's file of all tagged company facts.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 16:25 (decision record, entry 398): "Find the values of other company items, prices, and all remaining economy series and tables of measures."
Profit (C01 of `Measures register.tsv`) is stage 4 (`find_company_profit.py`); this program does the same for the other items in use: C02 to C12, the helper H03 and the raw items of the bank and insurer measures (B01 to B03, I01).
Every choice of tags and every rule below is the AI's, written out so that it can be judged; the student has not ruled on them. Nothing here decides an open ruling of the register: where a ruling is open, every candidate is written as its own item.

Input: `Data downloads/SEC company facts/companyfacts.zip` (one JSON file per company), read one company at a time, never unpacked; only the covered companies of `Processed data/Collection coverage/companies.tsv`;
       `Processed data/Commitments/commitment tags.tsv` (the tags that state the total of a family of commitments). The file holds only facts without a breakdown (no share classes, no segments).

Which facts count. Only facts of an annual report (the forms of `find_company_profit.py`).
Which report is read (changed on 2026-11-30 at the student's order of 21:42, decision record, entry 461: "Modify the pipeline so it aligns assets and equity by the date those asset and equity values were valid and truthful. Correct the rows with errors if they can be corrected based on available data. Otherwise, remove those rows."):
  One annual report for each fiscal year end. The report is chosen first and the tag second: every value of a company's fiscal year end is read from ONE annual report, so that total assets, equity and the other items of a row
  are numbers of one balance sheet and one set of statements. Until 2026-11-30 the tag was chosen first and each item came from the report filed first for its preferred tag, so that two items of one row could come from two reports.
  The report of a fiscal year end is the report from which `find_company_profit.py` reads the profit of that fiscal year; for a fiscal year end without a profit, the annual report filed first that holds a value for it.
  The currency of a row is the currency of that profit; without a profit, the currency in which the report states the most of the row's money values.
  A money value that the report states only in another currency is CONVERTED into the currency of its row (since 2026-12-01; the student's answer of 08:46 that day, decision record, entry 470: "Purchase or lease
  obligations and other items should be converted to a universal unit (e.g., approximated or exact US dollar values) or removed if that is impossible to engineer into the pipeline."). The conversion goes through
  the U.S. dollar with the exchange rates of the Bank for International Settlements on disk (`exchange_rates.py` says which rate is used for a value at a date and for a value of a period); it sends no request.
  A converted value is an approximation; its note begins with CONVERTED_NOTE and names the value and currency that the report states and the rates used. A total of commitments is converted at the rate of the
  fiscal year end, whatever period its fact names. An item that another filing states in the row's own currency is read there first (FALLBACK) and is not converted.
  Only a value that CANNOT be converted is written into `values in another unit than the row's currency.tsv` and not into the table of values: a value in a unit that is no currency, a value for whose currency
  and month no rate is on file, and a converted value that would contradict the row's other values (equity above total assets, and so on). `find_companies_to_leave_out.py` reads that table: such a company leaves.
  From 2026-11-30 to that answer every value in another unit than the row's currency was set aside, because the pipeline converted no currency.
  A row whose values cannot be true together (total assets below zero; equity above total assets; physical assets, net, above total assets; a difference of up to MONEY_TOLERANCE is no contradiction) is corrected if a later annual report
  holds the items concerned for the same day without such a contradiction: the whole row is then read from that report. If no report does, the fiscal year end gets no row at all. Both cases are written into
  `fiscal years corrected or left out.tsv` with the values that contradict each other; `build_measure_tables.py` gives a fiscal year end that was left out no row either.
  A row whose equity stands above its total assets is first corrected from its own report (added on 2026-12-01; the order of entry 461 above, and the student's answer of 2026-12-01, entry 465, on the five covered companies
  that had no row left): total assets less total liabilities of the same report is worked out; if another equity tag of the report states exactly that amount, that tag is the equity (the tag read first was a part, a sum
  with the wrong sign, or another number); if none does and the tagged equity is that amount with the other sign, the equity is the amount worked out. See equity_by_the_balance_sheet for the guard against a report that
  mixes scales. Only if the row still holds a contradiction is another annual report read, as described above.
  Liabilities (added 2026-12-01 by Claude Opus 5.5 at the student's orders of 12:47 and 12:48; decision record, entry 474: total liabilities is a measure, and current and non-current liabilities are added "If possible").
  H03 total liabilities, C17 current liabilities and C18 non-current liabilities are read as every other item. Where the row's report (or, by FALLBACK, another filing) tags no total liabilities, the total is
  CALCULATED from values of the same row in one unit: current plus non-current liabilities where both are tagged; else total assets less total equity (less the non-controlling interest that the report tags,
  where the equity read is the owners' alone). Where no non-current liabilities are tagged, they are calculated as total liabilities less current liabilities. A calculated value carries a method that begins
  "calculated" and a tag column that names the tags it was made from; it names the row's report, and its note says where an input was read from another filing and names that filing by its accession number (since 2026-12-01, entry 477). These calculations are the AI's rule, not the student's; item_values(..., calculated=False) leaves them out. Temporary equity (shares
  redeemable outside the owners' control), where a report has it, counts here as a liability.
  Added on 2026-12-01 by Claude Opus 5.5 at the student's order of the afternoon (decision record, entry 479: "Attempt all options to fill in liability information using a synthesis of options A to G except parts where new
  downloads that require token consumption or consumption of finite API call 'slots' is required"; the options are those of section 4 of the AI's note on the answers of 14.16). The rules are the AI's:
    A  where the row holds total and non-current liabilities and no current ones, current liabilities are calculated as the total less non-current liabilities (CURRENT_FROM_THE_TOTAL), the mirror of the rule for C18.
    D  where a tagged total is smaller than the current liabilities of the same row and the row holds no non-current liabilities, total assets less equity (as for a total that the report does not tag) take the place of
       the tagged total if they reach current liabilities (LIABILITIES_IN_PLACE_OF_A_SMALLER_TOTAL; the note names the tagged value); otherwise the tagged total stays with the note SMALLER_TOTAL_NOTE. Then C18 follows as before.
    F  where the row holds total liabilities and neither part, and the report tags deposits, time deposits and the time deposits due within a year (a bank's notes), an approximated split is written as two items of
       their own, B04 and B05 (with_the_split_approximated; named C17_approximation and C18_approximation until 2026-12-01 at 21:07, when the student permitted renaming them as measures of banks and lenders of
       their own, register rows B04 and B05; decision record, entries 490 and 491). They never take the place of C17 or C18. No split is approximated for insurers and other finance companies: the tags on disk
       give no maturity of their reserves, payables or other liabilities (the survey of 2026-12-01 in the folder `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/`).
    B  for every report that a value names, whether it tags current liabilities, current assets only, or no current section (current_sections), into the table SECTIONS_NAME; the builder of the tables writes it
       beside each row, so that a missing C17 or C18 of a balance sheet without a current section can be told from one that was not found.
    (Options C, E and G need the text of reports that are not on disk; see the note of entry 479.)
  FALLBACK decides what happens to an item that the row's report does not hold: see the constant. Since 2026-12-01 (the student's answer of 07:22, decision record, entry 465: "Yes, replace missing information with
  information from other data sources if it appears they are reporting about the same company, jurisdiction, and time window.") such an item is read from another filing of the company. How the three things are tested:
    the same company        the filing is in the company's own file of tagged facts, and it states the same values as the row's report for every item of AGREEMENT_ITEMS that both hold (at least one);
    the same jurisdiction   the SEC's file states no jurisdiction for a filing; what a program can test is the same company number (the list of companies gives a company one home economy) and the same currency:
                            a money value is taken only in the currency of the row;
    the same time window    a value at a date: the same day; a value of a year: a period that ends on the row's fiscal year end and begins on a day on which a period of the row begins (the profit's or a year value's).
  period "year": a fact that covers 350 to 380 days (as for profit); its end is the fiscal year end.
  period "date": a fact at one date that is a fiscal year end of the company. A company's fiscal year ends are: every fiscal year end of its profit by `find_company_profit.py`; the ends of its year facts of cash from operations and total revenue;
                 and for each annual report the latest date of a balance-sheet total in it (so that a company with a balance sheet and no profit keeps its balance-sheet items).
  period "either" (commitments only): a date fact at a fiscal year end, or a year fact.

Items (the column `item`; the same list with its tags in their order is written to `items.tsv`):
  rule "first": within the row's report the tags are tried in their order and the first with a value for the fiscal year end is taken. The tag and what it states are written beside the value (columns tag, method).
  C02 total assets; C03 equity, the total including non-controlling interests where it is tagged, else the owners' (the reading rule of the register); C03_owners equity of the owners alone;
  C04 cash from operations; C05 share pay; C06 buybacks; C12 physical assets, net; H03 total liabilities;
  C09_operating_lease_liability, C09_lease_liabilities_international, C09_finance_lease_liability, C09_future_minimum_operating_lease_payments (the note total of reports before 2019): four items, not combined here;
  C10_balance_sheet_count, C10_issued, C10_weighted_average_basic, C10_weighted_average_diluted: the candidates for the number of shares (which count and date is the student's open ruling);
  C10_cover_page_count: the count of the cover page (dei EntityCommonStockSharesOutstanding), tied to the fiscal year of its report; its own date stands in the column note;
  B_net_interest_income, B_interest_income, B_interest_expense, B_noninterest_income, B_noninterest_expense, B_amortization_of_intangibles, B_deposits; I_premiums_earned, I_claims_and_benefits.
  Since 2026-12-01 (entry 479, option F): the parts B_time_deposits, B_time_deposits_due_within_a_year, B_short_term_borrowings, B_repurchase_agreements_and_federal_funds, B_repurchase_agreements, B_federal_funds_purchased,
  B_other_short_term_borrowings, B_debt_due_within_a_year, read as the other items, and the two items made from them, B04 and B05 (method "approximated").
  C07 capital expenditure: first the five main tags (CAPEX_MAIN) in their order; if none has a value, the largest absolute value among the other tags of the family "capex" of `find_essential_items.py` (the method says so: it may be a part).
      C07_wide_net: only where C07 has no value, the largest line of the wide net "spend" of `find_physical_assets_and_capex.py`: a candidate, not capital expenditure by the register. The zero rule of C07 is NOT applied: a missing value stays missing.
  C11 revenue: the largest value among the total-revenue tags (REVENUE_TOTAL). C11_wide_net: only where C11 has no value, the largest line among the other tags of the net "revenue" of `find_revenue.py`: a candidate that may be a part of revenue.
      No revenue is worked out from other lines (the student's ruling of entry 344 for banks, lenders, insurers, funds and trusts).
  "C08 total: <family>": for each family of commitments with a tag for its total, that total (tags in the order of the number of companies that use them). How commitments enter a measure is the student's open ruling: no measure is built.
Limits known to the AI: a company whose share count is tagged by share class has no count here; a row without any value in a currency (its report tags only units that are no currency) is written in the units as tagged.

Outputs under `Processed data/Company item values/`: `item values by company and fiscal year.tsv.gz` (one row per company, fiscal year end and item, with unit, taxonomy, tag, method, date filed, form, note,
  the number of the report it was read from, and for a year fact the first day of its period; a value that FALLBACK read from another filing names that filing and its form, and its note says that it was read there), `values in another unit than the row's currency.tsv`, `fiscal years corrected or left out.tsv`,
  `current section of each report.tsv` (since 2026-12-01: company, report, and which of SECTION_STATES applies),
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
MONEY_TOLERANCE = 0.5   # two money values that differ by at most this are taken as equal; a value above another by at most this is not "above"
# What happens to an item that the row's report does not hold. "none": it stays without a value. "agreeing reports": it is read from another annual report, in the order in which the reports were filed,
# if that report states the same values as the row's report for every item of AGREEMENT_ITEMS that both hold (at least one), holds no contradiction itself, and, for a value of a year, covers a period of the row
# (see the program's text); the value's note says so. "agreeing reports, then other filings": after the annual reports, the company's filings of every other form (a quarterly report states the balance sheet of
# the fiscal year end before it) are tried in the same way. In force since 2026-12-01 at the student's answer of 07:22 (decision record, entry 465); until then "none".
FALLBACK = "agreeing reports, then other filings"
FALLBACKS = ("none", "agreeing reports", "agreeing reports, then other filings")
FALLBACK_NOTE = "read from another annual report that states the same values as the row's report"
FALLBACK_NOTE_OTHER_FORM = "read from a filing of another form that states the same values as the row's report"
AGREEMENT_ITEMS = ("C02", "C03", "C03_owners", "H03", "C04", "C11")
SCALES_MIXED = (1e3, 1e6, 1e9)   # equity_by_the_balance_sheet makes no correction where the equity read is one of these times the amount that fits: the report then states some numbers in thousands, millions or billions as if they were units
VALUE_COLUMNS = ["company_number", "fiscal_year_end", "item", "value", "unit", "taxonomy", "tag", "method", "date_filed", "form", "note", "report", "period_start"]
SET_ASIDE_COLUMNS = ["company_number", "fiscal_year_end", "item", "value", "unit", "currency_of_the_row", "taxonomy", "tag", "date_filed", "form", "report"]
OUTCOME_COLUMNS = ["company_number", "fiscal_year_end", "outcome", "contradictions", "values_that_contradict_each_other", "report_with_the_contradiction", "report_read_instead"]
SECTIONS_NAME = "current section of each report.tsv"   # added 2026-12-01 (entry 479, option B): written beside the table of item values; read by build_measure_tables.py
SECTION_COLUMNS = ["company_number", "report", "current_section"]
CORRECTED, LEFT_OUT_ROW = "corrected: the row is read from another annual report", "left out: no annual report states values for this day that can be true together"
CORRECTED_EQUITY = "corrected: the equity is the one that fits the balance sheet of the same annual report (total assets less total liabilities)"


def load(name: str):
    """Another program of this folder as a module, so that its lists of tags are used here unchanged."""
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


PROFIT = load("find_company_profit")
EXCHANGE = load("exchange_rates")
CONVERTED_NOTE = "converted into the currency of the row"   # the note of a value that the report states only in another currency begins with these words (see the program's text)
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
    ("C17", "current liabilities (short-term)", "date", "money", (("read: current liabilities", "LiabilitiesCurrent"), ("read: current liabilities (international standards)", "CurrentLiabilities"))),
    ("C18", "non-current liabilities (long-term)", "date", "money", (("read: non-current liabilities", "LiabilitiesNoncurrent"), ("read: non-current liabilities (international standards)", "NoncurrentLiabilities"))),
    ("B_net_interest_income", "net interest income", "year", "money", (("read: net interest income", "InterestIncomeExpenseNet"), ("read: net interest income (another tag)", "NetInterestIncome"), ("read: net interest revenue (another tag)", "InterestRevenueExpenseNet"))),
    ("B_interest_income", "interest and dividend income, before interest expense", "year", "money", (("read: interest and dividend income", "InterestAndDividendIncomeOperating"),)),
    ("B_interest_expense", "interest expense", "year", "money", (("read: interest expense", "InterestExpense"),)),
    ("B_noninterest_income", "non-interest income", "year", "money", (("read: non-interest income", "NoninterestIncome"),)),
    ("B_noninterest_expense", "non-interest expense", "year", "money", (("read: non-interest expense", "NoninterestExpense"),)),
    ("B_amortization_of_intangibles", "amortization of intangible assets", "year", "money", (("read: amortization of intangible assets", "AmortizationOfIntangibleAssets"),)),
    ("B_deposits", "deposits (the total; the tag for interest-bearing deposits alone is left out)", "date", "money", (("read: deposits", "Deposits"), ("read: deposits from customers (international standards)", "DepositsFromCustomers"))),
    # The eight items below were added on 2026-12-01 by Claude Opus 5.5 (decision record, entry 479; option F of the note on the answers of 14.16): the parts from which a balance sheet that shows no current section
    # (a bank's) gets an approximated split of its liabilities (with_the_split_approximated). Each is read like every other item; none is a measure of the register.
    ("B_time_deposits", "time deposits, the total (certificates of deposit and other deposits with a set maturity)", "date", "money", (("read: time deposits", "TimeDeposits"),)),
    ("B_time_deposits_due_within_a_year", "time deposits that mature within twelve months of the balance sheet date (a note of the report)", "date", "money", (
        ("read: time deposits maturing in the next fiscal year", "TimeDepositMaturitiesYearOne"), ("read: time deposits maturing in the next twelve months", "TimeDepositMaturitiesNextRollingTwelveMonths"))),
    ("B_short_term_borrowings", "short-term borrowings (debt whose terms run less than a year)", "date", "money", (("read: short-term borrowings", "ShortTermBorrowings"),)),
    ("B_repurchase_agreements_and_federal_funds", "federal funds purchased and securities sold under agreements to repurchase, one line", "date", "money", (("read: federal funds purchased and securities sold under agreements to repurchase", "FederalFundsPurchasedAndSecuritiesSoldUnderAgreementsToRepurchase"),)),
    ("B_repurchase_agreements", "securities sold under agreements to repurchase", "date", "money", (("read: securities sold under agreements to repurchase", "SecuritiesSoldUnderAgreementsToRepurchase"),)),
    ("B_federal_funds_purchased", "federal funds purchased", "date", "money", (("read: federal funds purchased", "FederalFundsPurchased"),)),
    ("B_other_short_term_borrowings", "other short-term borrowings", "date", "money", (("read: other short-term borrowings", "OtherShortTermBorrowings"),)),
    ("B_debt_due_within_a_year", "long-term debt repayable within twelve months of the balance sheet date (a note of the report)", "date", "money", (("read: long-term debt maturing in the next twelve months", "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths"),)),
    ("I_premiums_earned", "premiums earned", "year", "money", (("read: premiums earned, net", "PremiumsEarnedNet"), ("read: insurance revenue (international standards)", "InsuranceRevenue"))),
    ("I_claims_and_benefits", "claims and benefits to policyholders", "year", "money", (
        ("read: policyholder benefits and claims incurred, net", "PolicyholderBenefitsAndClaimsIncurredNet"), ("read: incurred claims, property and casualty", "IncurredClaimsPropertyCasualtyAndLiability"),
        ("read: benefits, losses AND expenses (wider than claims)", "BenefitsLossesAndExpenses"), ("read: insurance service expense (international standards; wider than claims)", "InsuranceServiceExpense"))),
)
C12_GROSS_TAG = "PropertyPlantAndEquipmentGross"   # the one tag of C12 that is not net: a gross value may stand above total assets, so the contradiction "physical assets, net, above total assets" is not tested on it
ITEMS_OF_A_CONTRADICTION = {"total assets below zero": ("C02",), "equity above total assets": ("C02", "C03"), "physical assets, net, above total assets": ("C02", "C12")}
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


def is_currency(unit: str) -> bool:
    """Whether a unit is written as a currency code: three capital letters. Pure."""
    return len(unit) == 3 and unit.isascii() and unit.isalpha() and unit.isupper()


def facts_by_report(facts: dict, tags, year_ends: set[str], annual: bool = True) -> dict[str, dict[str, dict[str, list[tuple]]]]:
    """{tag: {fiscal year end: {report number: [found value, …]}}} for the tags given: every fact of an annual report that covers 350 to 380 days, or stands at one date that is in `year_ends`. Pure.
    annual=False gives the same index for the filings of every form that is NOT an annual report (a fact without a form is in neither index).
    found value = (value, unit, date filed, form, taxonomy, tag, report number, first day of the period or '' for a date fact, 'year' or 'date'). The values of one report keep the order of the company's file."""
    index: dict[str, dict[str, dict[str, list[tuple]]]] = {}
    for tag in tags:
        by_end: dict[str, dict[str, list[tuple]]] = {}
        for taxonomy, unit, row in rows_of(facts, tag):
            if not row.get("form") or (row["form"] in ANNUAL_FORMS) != annual:
                continue
            period = period_kind(row)
            if not period or (period == "date" and row["end"] not in year_ends):
                continue
            by_end.setdefault(row["end"], {}).setdefault(row.get("accn", ""), []).append(
                (float(row["val"]), unit, row.get("filed", ""), row["form"], taxonomy, tag, row.get("accn", ""), row["start"] if period == "year" else "", period))
        if by_end:
            index[tag] = by_end
    return index


def reports_in_order(index: dict, end: str, first: str = "") -> list[str]:
    """The numbers of the annual reports that hold a value for a fiscal year end, in the order in which they were filed (date filed, then report number; a report without a date counts as filed last);
    the report `first` (the report of the fiscal year's profit) stands at the head if it is among them. Pure."""
    filed: dict[str, str] = {}
    for by_end in index.values():
        for report, founds in by_end.get(end, {}).items():
            filed[report] = min(filed.get(report, "9999"), founds[0][2] or "9999")
    order = sorted(filed, key=lambda report: (filed[report], report))
    if first in filed:
        order.remove(first)
        order.insert(0, first)
    return order


def currency_of(index: dict, end: str, report: str) -> str | None:
    """The currency in which a report states the most money values of a fiscal year end among the tags of the index; of two with the same count the first in the alphabet; None if it states none in a currency. Pure."""
    counts: dict[str, int] = {}
    for by_end in index.values():
        for found in by_end.get(end, {}).get(report, ()):
            if is_currency(found[1]):
                counts[found[1]] = counts.get(found[1], 0) + 1
    return min(counts, key=lambda unit: (-counts[unit], unit)) if counts else None


def tag_plan(facts: dict, commitment_totals: dict[str, list[str]]) -> dict:
    """The lists of tags that are tried for one company: {'capex_family', 'capex_wide', 'revenue_other': lists of the company's tags that the nets catch; 'commitments': {family: its total tags}; 'tags': every tag that is read, each once}. Pure."""
    main_tags = {tag for _method, tag in CAPEX_MAIN}
    plan = {"capex_family": [tag for tag in tags_matching(facts, CAPEX_FAMILY) if tag not in main_tags],
            "capex_wide": [tag for tag in tags_matching(facts, SPEND_NET, SPEND_SKIP) if tag not in main_tags and not CAPEX_FAMILY.search(tag)],
            "revenue_other": [tag for tag in tags_matching(facts, REVENUE_NET, REVENUE_SKIP) if tag not in REVENUE_TOTAL], "commitments": commitment_totals}
    tags = [tag for _item, _what, _kind, _unit, sources in SPEC for _method, tag in sources] + [tag for _method, tag in CAPEX_MAIN] + plan["capex_family"] + plan["capex_wide"] + list(REVENUE_TOTAL) + plan["revenue_other"] \
        + [tag for family_tags in commitment_totals.values() for tag in family_tags]
    plan["tags"] = list(dict.fromkeys(tags + list(NONCONTROLLING_TAGS)))
    return plan


def values_from_report(index: dict, plan: dict, end: str, report: str, currency: str | None) -> dict[str, tuple[tuple, str, str]]:
    """{item: (found value, method, note)}: every item of one fiscal year end as ONE annual report states it. Pure.
    currency: a money value is taken only in this currency; None takes a money value in any unit that `unit_fits` lets through."""

    def pick(tag: str, kind: str, unit_kind: str) -> tuple | None:
        for found in index.get(tag, {}).get(end, {}).get(report, ()):
            if (kind == "either" or found[8] == kind) and unit_fits(found[1], unit_kind) and (unit_kind != "money" or currency is None or found[1] == currency):
                return found
        return None

    def first(sources, kind: str, unit_kind: str) -> tuple[tuple, str] | None:
        for method, tag in sources:
            found = pick(tag, kind, unit_kind)
            if found is not None:
                return found, method
        return None

    def largest(tags, kind: str, unit_kind: str, absolute: bool = False) -> tuple[tuple | None, int]:
        best, count = None, 0
        for tag in tags:
            found = pick(tag, kind, unit_kind)
            if found is None:
                continue
            count += 1
            if best is None or (abs(found[0]) if absolute else found[0]) > (abs(best[0]) if absolute else best[0]):
                best = found
        return best, count

    row: dict[str, tuple[tuple, str, str]] = {}
    for item, _what, kind, unit_kind, sources in SPEC:
        got = first(sources, kind, unit_kind)
        if got is not None:
            row[item] = (got[0], got[1], "")
    main = first(CAPEX_MAIN, "year", "money")
    if main is not None:
        row["C07"] = (main[0], main[1], "")
    else:
        best, count = largest(plan["capex_family"], "year", "money", absolute=True)
        if best is not None:
            row["C07"] = (best, "largest of the other tags of the family (it may be a part of the spending)", f"tags of the family with a value: {count}")
        else:
            best, count = largest(plan["capex_wide"], "year", "money", absolute=True)
            if best is not None:
                row["C07_wide_net"] = (best, "largest line of the wide net (a candidate: it may be a part, or a purchase of another kind)", f"tags of the net with a value: {count}")
    best, count = largest(REVENUE_TOTAL, "year", "money")
    if best is not None:
        row["C11"] = (best, "read: the largest of the total-revenue tags", f"total-revenue tags with a value: {count}")
    else:
        best, count = largest(plan["revenue_other"], "year", "money")
        if best is not None:
            row["C11_wide_net"] = (best, "largest line of the wide net of revenue tags (a candidate: it may be a part of revenue)", f"tags of the net with a value: {count}")
    for family_name, tags in plan["commitments"].items():
        got = first([("read: a tag for the total of the family", tag) for tag in tags], "either", "money")
        if got is not None:
            row[f"C08 total: {family_name}"] = (got[0], got[1], "")
    return row


def contradictions(row: dict[str, tuple[tuple, str, str]]) -> list[str]:
    """The names (keys of ITEMS_OF_A_CONTRADICTION) of what cannot be true on one balance sheet among the values of a row; a pair in two units is not compared. Pure."""
    value = lambda item: row[item][0][0] if item in row else None
    unit = lambda item: row[item][0][1] if item in row else None
    assets, found = value("C02"), []
    if assets is None:
        return found
    if assets < 0:
        found.append("total assets below zero")
    if value("C03") is not None and unit("C03") == unit("C02") and value("C03") > assets + MONEY_TOLERANCE:
        found.append("equity above total assets")
    if value("C12") is not None and row["C12"][0][5] != C12_GROSS_TAG and unit("C12") == unit("C02") and value("C12") > assets + MONEY_TOLERANCE:
        found.append("physical assets, net, above total assets")
    return found


def agree(row: dict, other: dict) -> bool:
    """Whether two rows state the same value, in the same unit, for every item of AGREEMENT_ITEMS that both hold, and hold at least one such item in common. Pure."""
    common = [item for item in AGREEMENT_ITEMS if item in row and item in other]
    return bool(common) and all(row[item][0][1] == other[item][0][1] and abs(row[item][0][0] - other[item][0][0]) <= MONEY_TOLERANCE for item in common)


EQUITY_SOURCES = next(sources for item, _what, _kind, _unit, sources in SPEC if item == "C03")
OWNERS_TAGS = frozenset(tag for _method, tag in OWNERS_EQUITY)
NONCONTROLLING_TAGS = ("MinorityInterest", "NoncontrollingInterests")   # the non-controlling interest on the balance sheet (us-gaap, ifrs-full); read only to calculate total liabilities
# The three methods say "of the row's report" since 2026-12-01 at 13:40 (Claude Opus 5.5; decision record, entry 476). Before, they said "of the same report", which was not exact for the 2,833 calculated values of
# the run of 13:25 with an input that FALLBACK read from another filing that states the same values as the row's report; the note of such a value says so.
LIABILITIES_FROM_PARTS = "calculated: current liabilities plus non-current liabilities of the row's report"
LIABILITIES_FROM_THE_BALANCE_SHEET = "calculated: total assets less total equity of the row's report (temporary equity, where a report has it, counts here as a liability)"
NONCURRENT_FROM_THE_TOTAL = "calculated: total liabilities less current liabilities of the row's report"
INPUT_ELSEWHERE_NOTE = "an input was read from another filing that states the same values as the row's report"
# Added on 2026-12-01 by Claude Opus 5.5 at the student's order of the afternoon (decision record, entry 479: "Attempt all options to fill in liability information using a synthesis of options A to G"):
# option A, current liabilities as the total less non-current liabilities, the mirror of NONCURRENT_FROM_THE_TOTAL; option D, a tagged total that is smaller than current liabilities of the same row.
CURRENT_FROM_THE_TOTAL = "calculated: total liabilities less non-current liabilities of the row's report"
LIABILITIES_IN_PLACE_OF_A_SMALLER_TOTAL = "calculated: total assets less total equity of the row's report, in place of a tagged total liabilities that is smaller than current liabilities (temporary equity, where a report has it, counts here as a liability)"
SMALLER_TOTAL_NOTE = "doubtful: the tagged total liabilities are smaller than current liabilities, and total assets less equity do not reach current liabilities either; no part is calculated from this total"
# Option F (the same order): a balance sheet without a current section, as a bank's, gets an approximated split. Liabilities due on demand or within twelve months count as current: that is the test of
# a current liability in IAS 1.69 (the AI's reading from memory, not checked against the text in this work). The parts are items of SPEC. The firm states no such split; the approximation is the AI's construction.
APPROXIMATION_PARTS = ("B_deposits", "B_time_deposits", "B_time_deposits_due_within_a_year")   # needed: without them no approximation is made
SHORT_TERM_KINDS = ("B_repurchase_agreements_and_federal_funds", "B_repurchase_agreements", "B_federal_funds_purchased", "B_other_short_term_borrowings")
APPROXIMATED_CURRENT = ("approximated: liabilities due on demand or within twelve months, as far as the report tags them: deposits less time deposits (payable on demand), plus time deposits due within a year, "
                        "plus short-term borrowings (the larger of the tagged total and the sum of its tagged kinds, so that a kind inside the total is not counted twice), plus long-term debt due within a year; "
                        "the firm states no such split (the AI's construction, 2026-12-01)")
APPROXIMATED_NONCURRENT = "approximated: total liabilities less the approximated current part (the AI's construction, 2026-12-01)"
SECTION_TAGS = (("current liabilities", ("LiabilitiesCurrent", "CurrentLiabilities")), ("current assets", ("AssetsCurrent", "CurrentAssets")))
SECTION_STATES = ("current liabilities tagged", "current assets tagged, current liabilities not tagged", "no current section tagged")


def with_liabilities_calculated(index: dict, end: str, report: str, row: dict[str, tuple[tuple, str, str]]) -> dict[str, tuple[tuple, str, str]]:
    """The row with total liabilities (H03) and non-current liabilities (C18) calculated where it holds no value of them, from values of the same row in one unit (see the program's text). Pure.
    A calculated value is a found value (value, unit, date filed, form, taxonomy, tag, report, '', 'date') whose tag names the tags it was made from; its method begins with "calculated"."""
    row = dict(row)
    value = lambda item: row[item][0][0]
    unit = lambda item: row[item][0][1]

    own = next((found for found, _method, note in row.values() if found[6] == report), None)   # a value of the row's own report, for its date filed and form

    def made(base: str, number: float, tags: str, method: str, note: str = "") -> tuple[tuple, str, str]:
        """A calculated value belongs to the row's report (changed 2026-12-01 at 13:21 by Claude Opus 5.5: until then it took the report of its first input, which can be another filing); its note says if an input was read from another filing,
        and since 2026-12-01 at 14:32 it names that filing or those filings by their accession numbers (the student's answer of 14:16:44, decision record, entry 477: "If several data sources need to be listed for certain values, do it.")."""
        found = row[base][0]
        inputs_elsewhere = [item for item in tags_of_inputs(tags) if item in row and row[item][0][6] != report]
        source = own or found
        filings = sorted({row[item][0][6] for item in inputs_elsewhere})
        note = "; ".join(part for part in (note, f"{INPUT_ELSEWHERE_NOTE}: {', '.join(filings)}" if filings else "") if part)
        return (number, found[1], source[2], source[3], found[4], tags, report, "", "date"), method, note

    tags_of_inputs = lambda tags: [item for item, tag in (("C17", row["C17"][0][5] if "C17" in row else None), ("C18", row["C18"][0][5] if "C18" in row else None), ("C02", row["C02"][0][5] if "C02" in row else None),
                                                       ("C03", row["C03"][0][5] if "C03" in row else None), ("H03", row["H03"][0][5] if "H03" in row else None)) if tag and tag in tags.split(" ")]

    def from_the_balance_sheet() -> tuple[float, str] | None:
        """(total assets less total equity, less the tagged non-controlling interest where the equity read is the owners' alone; the tags it was made from), or None without both values in one unit."""
        if not ("C02" in row and "C03" in row and unit("C02") == unit("C03")):
            return None
        minority, minority_tag = 0.0, ""
        if row["C03"][0][5] in OWNERS_TAGS:
            for tag in NONCONTROLLING_TAGS:
                for found in index.get(tag, {}).get(end, {}).get(report, ()):
                    if found[8] == "date" and found[1] == unit("C02") and not minority_tag:
                        minority, minority_tag = found[0], tag
        return value("C02") - value("C03") - minority, f"{row['C02'][0][5]} minus {row['C03'][0][5]}" + (f" minus {minority_tag}" if minority_tag else "")

    if "H03" not in row:
        if "C17" in row and "C18" in row and unit("C17") == unit("C18"):
            row["H03"] = made("C17", value("C17") + value("C18"), f"{row['C17'][0][5]} plus {row['C18'][0][5]}", LIABILITIES_FROM_PARTS)
        else:
            fitting = from_the_balance_sheet()
            if fitting is not None and fitting[0] >= -MONEY_TOLERANCE:
                row["H03"] = made("C02", fitting[0], fitting[1], LIABILITIES_FROM_THE_BALANCE_SHEET)
    elif "C17" in row and not row["H03"][1].startswith("calculated") and unit("H03") == unit("C17") and value("H03") < value("C17") - MONEY_TOLERANCE:
        # option D (2026-12-01, entry 479): the tagged total is smaller than its own part. Where the row holds no non-current liabilities and total assets less equity reach current liabilities, that amount
        # takes the place of the tagged total (the tag held a part, not the total); otherwise the tagged total stays and its note says that it is doubtful.
        fitting = from_the_balance_sheet() if "C18" not in row else None
        if fitting is not None and fitting[0] >= value("C17") - MONEY_TOLERANCE:
            tagged = row["H03"][0]
            row["H03"] = made("C02", fitting[0], fitting[1], LIABILITIES_IN_PLACE_OF_A_SMALLER_TOTAL,
                              f"corrected: the tag {tagged[5]} states {tagged[0]:.2f} in the report {tagged[6]}, which is smaller than current liabilities {value('C17'):.2f}")
        else:
            row["H03"] = (row["H03"][0], row["H03"][1], "; ".join(part for part in (row["H03"][2], SMALLER_TOTAL_NOTE) if part))
    if "C18" not in row and "H03" in row and "C17" in row and unit("H03") == unit("C17"):
        number = value("H03") - value("C17")
        if number >= -MONEY_TOLERANCE:
            row["C18"] = made("H03", number, f"{row['H03'][0][5]} minus {row['C17'][0][5]}", NONCURRENT_FROM_THE_TOTAL, "" if not row["H03"][1].startswith("calculated") else "the total liabilities are themselves calculated")
    if "C17" not in row and "H03" in row and "C18" in row and unit("H03") == unit("C18"):   # option A (2026-12-01, entry 479)
        number = value("H03") - value("C18")
        if number >= -MONEY_TOLERANCE:
            row["C17"] = made("H03", number, f"{row['H03'][0][5]} minus {row['C18'][0][5]}", CURRENT_FROM_THE_TOTAL, "" if not row["H03"][1].startswith("calculated") else "the total liabilities are themselves calculated")
    return row


def with_the_split_approximated(report: str, row: dict[str, tuple[tuple, str, str]]) -> dict[str, tuple[tuple, str, str]]:
    """Option F (added 2026-12-01 by Claude Opus 5.5; decision record, entry 479): for a row with total liabilities and neither current nor non-current liabilities (read or calculated), the items
    B04 and B05, where the row holds the parts of APPROXIMATION_PARTS in the unit of the total. Pure. See APPROXIMATED_CURRENT for the sum. Nothing is approximated where time deposits
    stand above deposits, the time deposits due within a year above the time deposits, a part below zero, or the sum above total liabilities: the row is then returned unchanged.
    An approximated value is a found value (value, unit, date filed, form, taxonomy, tags, report, '', 'date') like a calculated one; its note lists every part with its value, and names the filings of parts that FALLBACK read elsewhere."""
    if "H03" not in row or "C17" in row or "C18" in row or not all(item in row for item in APPROXIMATION_PARTS):
        return row
    unit = row["H03"][0][1]
    parts = [item for item in APPROXIMATION_PARTS + ("B_short_term_borrowings",) + SHORT_TERM_KINDS + ("B_debt_due_within_a_year",) if item in row]
    if any(row[item][0][1] != unit for item in parts) or any(row[item][0][0] < -MONEY_TOLERANCE for item in parts):
        return row
    value = lambda item: row[item][0][0] if item in row else None
    deposits, time_deposits, within = value("B_deposits"), value("B_time_deposits"), value("B_time_deposits_due_within_a_year")
    if time_deposits > deposits + MONEY_TOLERANCE or within > time_deposits + MONEY_TOLERANCE:
        return row
    combined = value("B_repurchase_agreements_and_federal_funds")
    kinds = (combined if combined is not None else (value("B_repurchase_agreements") or 0.0) + (value("B_federal_funds_purchased") or 0.0)) + (value("B_other_short_term_borrowings") or 0.0)
    total_short = value("B_short_term_borrowings")
    short = max(total_short or 0.0, kinds)
    debt = value("B_debt_due_within_a_year") or 0.0
    current = deposits - time_deposits + within + short + debt
    total = value("H03")
    if current > total + MONEY_TOLERANCE:
        return row
    short_parts = (["B_short_term_borrowings"] if total_short is not None and total_short >= kinds else []) + ([item for item in SHORT_TERM_KINDS if item in row and not (combined is not None and item in ("B_repurchase_agreements", "B_federal_funds_purchased"))] if kinds > (total_short or 0.0) else [])
    used = list(APPROXIMATION_PARTS) + short_parts + (["B_debt_due_within_a_year"] if "B_debt_due_within_a_year" in row else [])
    tags = f"{row['B_deposits'][0][5]} minus {row['B_time_deposits'][0][5]} plus {row['B_time_deposits_due_within_a_year'][0][5]}" + "".join(f" plus {row[item][0][5]}" for item in used[3:])
    elsewhere = sorted({row[item][0][6] for item in used + ["H03"] if row[item][0][6] != report})
    note = "parts: " + ", ".join(f"{item} {row[item][0][0]:.2f}" for item in used) + (f"; {INPUT_ELSEWHERE_NOTE}: {', '.join(elsewhere)}" if elsewhere else "")
    # The date filed and the form are those of a value of the row's own report, as for a calculated liability (fixed 2026-12-01 at 16:23, entry 480: the first run of 16:08 took them from total liabilities,
    # which FALLBACK can read from another filing, so that 1 row of the company table named the date filed of a quarterly report beside its annual report).
    own = next((found for found, _method, _note in row.values() if found[6] == report), None)
    source, total_found = own or row["H03"][0], row["H03"][0]
    row = dict(row)
    row["B04"] = ((current, unit, source[2], source[3], total_found[4], tags, report, "", "date"), APPROXIMATED_CURRENT, note)
    row["B05"] = ((total - current, unit, source[2], source[3], total_found[4], f"{total_found[5]} minus the approximated current part", report, "", "date"), APPROXIMATED_NONCURRENT,
                                "the total liabilities are themselves calculated" if row["H03"][1].startswith("calculated") else "")
    return row


def current_sections(facts: dict, reports) -> dict[str, str]:
    """Option B (added 2026-12-01 by Claude Opus 5.5; decision record, entry 479): {report number: one of SECTION_STATES} for the reports given, by the facts of the company. Pure.
    A report "tags current liabilities" if it holds a fact of LiabilitiesCurrent (us-gaap) or CurrentLiabilities (ifrs-full) for any date; else it "tags current assets" with a fact of AssetsCurrent or CurrentAssets;
    else it tags no current section: its balance sheet, as tagged, shows no split into current and non-current (a bank's or an insurer's order by liquidity, or a balance sheet without classes)."""
    kinds: dict[str, set[str]] = {report: set() for report in reports}
    for kind, tags in SECTION_TAGS:
        for tag in tags:
            for _taxonomy, _unit, fact in rows_of(facts, tag):
                if fact.get("accn", "") in kinds:
                    kinds[fact["accn"]].add(kind)
    return {report: SECTION_STATES[0] if "current liabilities" in found else SECTION_STATES[1] if "current assets" in found else SECTION_STATES[2] for report, found in kinds.items()}


def equity_by_the_balance_sheet(index: dict, end: str, report: str, row: dict[str, tuple[tuple, str, str]]) -> tuple[tuple, str, str] | None:
    """For a row whose equity (C03) stands above its total assets (C02): the equity that the balance sheet of the same report gives, as (found value, method, note); None if the row has no such contradiction or the
    report does not say which number is wrong. Pure. index: the index of the annual reports (facts_by_report); row: the values of the report as values_from_report gives them.
    The amount that fits is total assets less total liabilities (H03) of the row, all three in one unit.
    (1) Another tag of C03's list states exactly that amount (to MONEY_TOLERANCE) for the day in the same report and unit: that fact is the equity. Seen on 2026-12-01: the tag for the total including non-controlling
        interests held the owners' part or the total with the wrong sign while the owners' tag held the total; a fund stated its net assets under their own tag and another number under the tag for equity.
    (2) No tag does, and the equity read is that amount with the other sign: the equity is the amount worked out (calculated); the note names what the fact states.
    No correction where the equity read is 1,000, 1,000,000 or 1,000,000,000 times the amount that fits, to one unit of that scale: the report then states total assets and liabilities in thousands, millions or
    billions as if they were units, and a row built on them would stand in the wrong scale beside a profit in units (seen for one report on 2026-12-01)."""
    if not {"C02", "C03", "H03"} <= set(row):
        return None
    assets, liabilities, equity = row["C02"][0], row["H03"][0], row["C03"][0]
    if not assets[1] == liabilities[1] == equity[1] or equity[0] <= assets[0] + MONEY_TOLERANCE:
        return None
    fitting = assets[0] - liabilities[0]
    if fitting != 0 and any(abs(equity[0] - fitting * scale) <= scale for scale in SCALES_MIXED):
        return None
    for method, tag in EQUITY_SOURCES:
        if tag == equity[5]:
            continue
        for found in index.get(tag, {}).get(end, {}).get(report, ()):
            if found[8] == "date" and found[1] == assets[1] and abs(found[0] - fitting) <= MONEY_TOLERANCE:
                return found, method, f"corrected: the tag read first, {equity[5]}, states {equity[0]:.2f}, which is above total assets; this tag states total assets less total liabilities of the same report"
    if abs(equity[0] + fitting) <= MONEY_TOLERANCE:
        return ((fitting,) + equity[1:], "calculated: total assets less total liabilities of the same report (the tagged equity has this size and the other sign)",
                f"corrected: the fact of {equity[5]} states {equity[0]:.2f}, which is above total assets")
    return None


def with_the_equity_corrected(index: dict, end: str, report: str, values: dict[str, tuple[tuple, str, str]]) -> tuple[dict[str, tuple[tuple, str, str]], tuple | None]:
    """(the values of a report with the equity that its balance sheet gives, the equity as it was read first) where equity_by_the_balance_sheet corrects the equity; (the values unchanged, None) where it does not. Pure.
    The owners' equity (C03_owners) is touched only where it was read from the very fact that stands above total assets: one fact, one mistake. It then gets the corrected equity where that is worked out (the fact's
    sign is wrong) or read from another owners' tag (partners' capital, for example); where the corrected equity is read from a tag that is no owners' tag (the net assets of a fund), the owners' equity has no value."""
    equity = equity_by_the_balance_sheet(index, end, report, values)
    if equity is None:
        return values, None
    corrected = {**values, "C03": equity}
    if "C03_owners" in values and values["C03_owners"][0] == values["C03"][0]:
        if equity[1].startswith("calculated") or equity[0][5] in OWNERS_TAGS:
            corrected["C03_owners"] = equity
        else:
            del corrected["C03_owners"]
    return corrected, values["C03"]


def periods_of(row: dict[str, tuple[tuple, str, str]], profit: tuple | None) -> set[str]:
    """The first days of the periods of a row: of its profit (profit_by_year's tuple, first day at index 5) and of its values of a year. Pure."""
    starts = {found[7] for found, _method, _note in row.values() if found[8] == "year" and found[7]}
    if profit is not None and profit[5]:
        starts.add(profit[5])
    return starts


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


def item_values(facts: dict, commitment_totals: dict[str, list[str]], fallback: str = FALLBACK, same_period: bool = True, rates: dict | None = None, calculated: bool = True) -> tuple[list[tuple], list[tuple], list[tuple]]:
    """Every item value of one company, one annual report for each fiscal year end. Pure. Returns three lists:
    rows (fiscal year end, item, value, unit, taxonomy, tag, method, date filed, form, note, report number, first day of the period or ''), in the order of fiscal year end and item;
    values set aside (fiscal year end, item, value, unit, the row's currency, taxonomy, tag, date filed, form, report number): what the row's report states only in another unit than the row's currency
    and what cannot be converted into it (an item that FALLBACK reads from another filing in the row's currency is not set aside, and a value that is converted is a row);
    rates: the exchange rates as `exchange_rates.load` gives them; None converts nothing, so that every value in another unit is set aside (the rule until 2026-12-01, and the way of the tests of that rule);
    outcomes (fiscal year end, CORRECTED, CORRECTED_EQUITY or LEFT_OUT_ROW, the contradictions, the values that contradict each other, the report with the contradiction, the report read instead or '').
    commitment_totals: {family of commitments: its total tags in the order in which they are tried}. fallback: see FALLBACK.
    same_period: the test of the time window on a value of a year that FALLBACK reads from another filing; it is the rule, and only a count that measures what the test keeps out passes False."""
    if fallback not in FALLBACKS:
        raise ValueError(f"unknown fallback: {fallback}")
    year_ends, end_of_report = fiscal_year_ends(facts)
    profits = PROFIT.profit_by_year(facts)
    plan = tag_plan(facts, commitment_totals)
    index = facts_by_report(facts, plan["tags"], year_ends)
    other_forms = facts_by_report(facts, plan["tags"], year_ends, annual=False) if fallback == "agreeing reports, then other filings" else {}
    rows: list[tuple] = []
    set_aside: list[tuple] = []
    outcomes: list[tuple] = []
    left_out: set[str] = set()

    def read(end: str, report: str) -> tuple[dict, str | None, tuple | None]:
        """(the values of one annual report for the day, with the equity corrected from the report's own balance sheet where that applies; the currency; the equity as it was read first, or None if it was not corrected)."""
        profit = profits.get(end)
        currency = profit[1] if profit is not None and profit[6] == report and is_currency(profit[1]) else currency_of(index, end, report)
        values, equity_read_first = with_the_equity_corrected(index, end, report, values_from_report(index, plan, end, report, currency))
        return values, currency, equity_read_first

    def evidence_of(values: dict, names: list[str]) -> str:
        return "; ".join(f"{item} {values[item][0][0]:.2f} {values[item][0][1]} ({values[item][0][5]})" for item in sorted({item for name in names for item in ITEMS_OF_A_CONTRADICTION[name]}))

    for end in sorted({end for by_end in index.values() for end in by_end}):
        profit = profits.get(end)
        order = reports_in_order(index, end, profit[6] if profit is not None else "")
        chosen = order[0]
        row, currency, equity_read_first = read(end, chosen)
        found = contradictions(row)
        if equity_read_first is not None and not found:
            outcomes.append((end, CORRECTED_EQUITY, "equity above total assets", evidence_of({**row, "C03": equity_read_first}, ["equity above total assets"]), chosen, chosen))
        if found:
            needed = {item for name in found for item in ITEMS_OF_A_CONTRADICTION[name]}
            evidence = evidence_of(row, found)
            for other in order[1:]:
                candidate, candidate_currency, _first = read(end, other)
                if needed <= set(candidate) and not contradictions(candidate):
                    outcomes.append((end, CORRECTED, "; ".join(found), evidence, chosen, other))
                    chosen, row, currency = other, candidate, candidate_currency
                    break
            else:
                outcomes.append((end, LEFT_OUT_ROW, "; ".join(found), evidence, chosen, ""))
                left_out.add(end)
                continue
        for source, source_note in ((index, FALLBACK_NOTE), (other_forms, FALLBACK_NOTE_OTHER_FORM)) if fallback != "none" else ():
            for other in reports_in_order(source, end):
                if other == chosen:
                    continue
                candidate, _first = with_the_equity_corrected(source, end, other, values_from_report(source, plan, end, other, currency))
                starts = periods_of(row, profit)
                missing = []
                for item in candidate:
                    if item in row or (item == "C07_wide_net" and "C07" in row) or (item == "C11_wide_net" and "C11" in row):
                        continue
                    if same_period and candidate[item][0][8] == "year":
                        if starts and candidate[item][0][7] not in starts:
                            continue
                        starts = starts | {candidate[item][0][7]}   # a row without a period takes the period of the first value of a year that is read for it
                    missing.append(item)
                if not missing or not agree(row, candidate) or contradictions(candidate):
                    continue
                merged = dict(row)
                for item in missing:
                    merged[item] = (candidate[item][0], candidate[item][1], "; ".join(part for part in (candidate[item][2], source_note) if part))
                for full, candidate_item in (("C07", "C07_wide_net"), ("C11", "C11_wide_net")):
                    if full in merged:
                        merged.pop(candidate_item, None)
                if not contradictions(merged):
                    row = merged
        if currency is not None:
            aside = lambda item, other_found: set_aside.append((end, item, other_found[0], other_found[1], currency, other_found[4], other_found[5], other_found[2], other_found[3], other_found[6]))
            converted: dict[str, tuple[tuple, tuple[tuple, str, str]]] = {}   # item -> (the value as the report states it, the value as it would stand in the row)
            for item, (other_found, method, _note) in values_from_report(index, plan, end, chosen, None).items():
                if item in row or other_found[1] == currency:
                    continue
                result = None
                if rates is not None and is_currency(other_found[1]) and is_currency(currency):
                    first_day = other_found[7] if other_found[8] == "year" and not item.startswith("C08 total: ") else ""
                    result = EXCHANGE.convert(rates, other_found[0], other_found[1], currency, end, first_day)
                if result is None:
                    aside(item, other_found)
                else:
                    converted[item] = (other_found, ((result[0], currency) + other_found[2:], method, f"{CONVERTED_NOTE}: the report states {other_found[0]:.2f} {other_found[1]}; {result[1]}"))
            against = contradictions({**row, **{item: new for item, (_stated, new) in converted.items()}})
            refused = {item for name in against for item in ITEMS_OF_A_CONTRADICTION[name]} & set(converted)
            if "C03" in refused and "C03_owners" in converted and converted["C03_owners"][0] == converted["C03"][0]:
                refused.add("C03_owners")   # the owners' equity read from the same fact as the equity that is refused: one fact, one answer
            for item in sorted(refused):
                aside(item, converted.pop(item)[0])   # an approximation that would contradict the row's other values is not written
            for item, (_stated, new) in converted.items():
                row[item] = new
            for full, candidate_item in (("C07", "C07_wide_net"), ("C11", "C11_wide_net")):
                if full in converted:
                    row.pop(candidate_item, None)
        if calculated:
            row = with_the_split_approximated(chosen, with_liabilities_calculated(index, end, chosen, row))
        for item, (value_found, method, note) in row.items():
            rows.append((end, item, value_found[0], value_found[1], value_found[4], value_found[5], method, value_found[2], value_found[3], note, value_found[6], value_found[7]))
    for end, found in cover_page_counts(facts, end_of_report).items():
        if end not in left_out:
            rows.append((end, "C10_cover_page_count", found[0], found[1], found[4], found[5], "read: the count of the cover page, dated near the filing", found[2], found[3], f"date of the count: {found[7]}", found[6], ""))
    return sorted(rows, key=lambda row: (row[0], row[1])), set_aside, outcomes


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
    parser.add_argument("--fallback", default=FALLBACK, choices=FALLBACKS, help="what happens to an item that the row's report does not hold; see FALLBACK in the program's text")
    parser.add_argument("--no-conversion", action="store_true", help="convert nothing: every value in another unit than the row's currency is set aside (the rule until 2026-12-01)")
    parser.add_argument("--rates-folder", default=str(EXCHANGE.FOLDER), help="another path only in tests")
    arguments = parser.parse_args(argv)
    out, archive_path, coverage_path, commitments_path = Path(arguments.out_folder), Path(arguments.archive), Path(arguments.coverage), Path(arguments.commitment_tags)
    values_file, companies_file, legend_file = out / "item values by company and fiscal year.tsv.gz", out / "companies and items.tsv", out / "items.tsv"
    set_aside_file, outcomes_file = out / "values in another unit than the row's currency.tsv", out / "fiscal years corrected or left out.tsv"
    sections_file = out / SECTIONS_NAME   # added 2026-12-01 (entry 479): the current section of each report that a row of values names
    if any(path.exists() for path in (values_file, companies_file, legend_file, set_aside_file, outcomes_file, sections_file)) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    with open(coverage_path, encoding="utf-8", newline="") as handle:
        covered = sorted((row["company_number"] for row in csv.DictReader(handle, delimiter="\t") if row["covered"] == "yes"), key=int)
    commitment_totals = commitment_totals_of(commitments_path)
    rates = None if arguments.no_conversion else EXCHANGE.load(Path(arguments.rates_folder))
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
    counts = {"covered companies": len(covered), "covered companies read": 0, "no file of tagged facts": 0, "file of tagged facts but no item value": 0, "at least one item value": 0, "rows written": 0,
              "values set aside because they stand in another unit than the row's currency and cannot be converted": 0, "companies with a value set aside": 0, "fiscal years corrected by reading another annual report": 0, "companies with a fiscal year corrected by reading another annual report": 0,
              "fiscal years corrected from the balance sheet of the same annual report (equity)": 0, "companies with a fiscal year corrected from the balance sheet of the same annual report (equity)": 0,
              "fiscal years left out because no annual report states values that can be true together": 0, "companies with a fiscal year left out": 0, "values read from another annual report than the row's (FALLBACK)": 0,
              "values converted into the currency of their row": 0, "fiscal years with a converted value": 0, "companies with a converted value": 0,
              "values read from a filing of another form (FALLBACK)": 0, "fiscal years with a value read from another filing (FALLBACK)": 0, "companies with a fiscal year that has a value read from another filing (FALLBACK)": 0}
    item_rows: dict[str, int] = {}
    item_companies: dict[str, int] = {}
    with open(values_file, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as packed, io.TextIOWrapper(packed, encoding="utf-8", newline="") as values_handle, open(companies_file, "w", encoding="utf-8", newline="") as companies_handle, \
            open(set_aside_file, "w", encoding="utf-8", newline="") as set_aside_handle, open(outcomes_file, "w", encoding="utf-8", newline="") as outcomes_handle, open(sections_file, "w", encoding="utf-8", newline="") as sections_handle:
        values_writer = csv.writer(values_handle, delimiter="\t", lineterminator="\n")
        companies_writer = csv.writer(companies_handle, delimiter="\t", lineterminator="\n")
        set_aside_writer = csv.writer(set_aside_handle, delimiter="\t", lineterminator="\n")
        outcomes_writer = csv.writer(outcomes_handle, delimiter="\t", lineterminator="\n")
        sections_writer = csv.writer(sections_handle, delimiter="\t", lineterminator="\n")
        values_writer.writerow(VALUE_COLUMNS)
        set_aside_writer.writerow(SET_ASIDE_COLUMNS)
        outcomes_writer.writerow(OUTCOME_COLUMNS)
        sections_writer.writerow(SECTION_COLUMNS)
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
            facts = json.loads(archive.read(member)).get("facts", {})
            rows, set_aside, outcomes = item_values(facts, commitment_totals, arguments.fallback, True, rates)
            for report, state in sorted(current_sections(facts, {row[10] for row in rows}).items()):
                sections_writer.writerow([company, report, state])
                counts[f"reports named by a value, by their current section | {state}"] = counts.get(f"reports named by a value, by their current section | {state}", 0) + 1
            del facts
            counts["at least one item value" if rows else "file of tagged facts but no item value"] += 1
            for end, item, value, unit, currency, taxonomy, tag, filed, form, report in set_aside:
                set_aside_writer.writerow([company, end, item, f"{value:.2f}", unit, currency, taxonomy, tag, filed, form, report])
            for outcome in outcomes:
                outcomes_writer.writerow([company, *outcome])
            counts["values set aside because they stand in another unit than the row's currency and cannot be converted"] += len(set_aside)
            counts["companies with a value set aside"] += bool(set_aside)
            counts["fiscal years corrected by reading another annual report"] += sum(outcome[1] == CORRECTED for outcome in outcomes)
            counts["companies with a fiscal year corrected by reading another annual report"] += any(outcome[1] == CORRECTED for outcome in outcomes)
            counts["fiscal years corrected from the balance sheet of the same annual report (equity)"] += sum(outcome[1] == CORRECTED_EQUITY for outcome in outcomes)
            counts["companies with a fiscal year corrected from the balance sheet of the same annual report (equity)"] += any(outcome[1] == CORRECTED_EQUITY for outcome in outcomes)
            counts["fiscal years left out because no annual report states values that can be true together"] += sum(outcome[1] == LEFT_OUT_ROW for outcome in outcomes)
            counts["companies with a fiscal year left out"] += any(outcome[1] == LEFT_OUT_ROW for outcome in outcomes)
            years: dict[str, set[str]] = {}
            ends_with_another_filing = {end for end, _item, _value, _unit, _taxonomy, _tag, _method, _filed, _form, note, _report, _start in rows if FALLBACK_NOTE in note or FALLBACK_NOTE_OTHER_FORM in note}
            counts["fiscal years with a value read from another filing (FALLBACK)"] += len(ends_with_another_filing)
            counts["companies with a fiscal year that has a value read from another filing (FALLBACK)"] += bool(ends_with_another_filing)
            ends_with_a_converted_value = {end for end, _item, _value, _unit, _taxonomy, _tag, _method, _filed, _form, note, _report, _start in rows if note.startswith(CONVERTED_NOTE)}
            counts["fiscal years with a converted value"] += len(ends_with_a_converted_value)
            counts["companies with a converted value"] += bool(ends_with_a_converted_value)
            for end, item, value, unit, taxonomy, tag, method, filed, form, note, report, start in rows:
                counts["values converted into the currency of their row"] += note.startswith(CONVERTED_NOTE)
                counts["values read from another annual report than the row's (FALLBACK)"] += FALLBACK_NOTE in note
                counts["values read from a filing of another form (FALLBACK)"] += FALLBACK_NOTE_OTHER_FORM in note
                for label, test in ((f"liabilities by method | {CURRENT_FROM_THE_TOTAL}", method == CURRENT_FROM_THE_TOTAL), (f"liabilities by method | {LIABILITIES_IN_PLACE_OF_A_SMALLER_TOTAL}", method == LIABILITIES_IN_PLACE_OF_A_SMALLER_TOTAL),
                                    ("liabilities by method | a tagged total marked as doubtful (SMALLER_TOTAL_NOTE)", SMALLER_TOTAL_NOTE in note), ("liabilities by method | B04 (option F)", item == "B04")):
                    counts[label] = counts.get(label, 0) + test
                values_writer.writerow([company, end, item, f"{value:.2f}", unit, taxonomy, tag, method, filed, form, note, report, start])
                years.setdefault(item, set()).add(end)
                if item.startswith("C08 total: "):
                    years.setdefault("C08 (any family)", set()).add(end)
            counts["rows written"] += len(rows)
            for item, ends in years.items():
                item_rows[item] = item_rows.get(item, 0) + len(ends)
                item_companies[item] = item_companies.get(item, 0) + 1
            companies_writer.writerow([company, "yes", len({end for end, *_rest in rows})] + [len(years.get(item, ())) for item in COUNTED])
    record = {"what": "values of the other company items by fiscal year, one annual report for each fiscal year end; see the program's text", "fallback": arguments.fallback, "conversion": "none" if rates is None else "through the U.S. dollar, by the exchange rates of the BIS on disk", "exchange_rate_files": [] if rates is None else rates["files"], "money_tolerance": MONEY_TOLERANCE, "counts": counts, "fiscal years with a value by item": dict(sorted(item_rows.items())), "companies with a value by item": dict(sorted(item_companies.items())),
              "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (archive_path, coverage_path, commitments_path)], "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (out / "record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    for label, count in counts.items():
        print(f"count | {label} | {count}")
    for item in sorted(item_rows):
        print(f"item | {item} | fiscal years with a value {item_rows[item]} | companies {item_companies[item]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Tests of `find_item_values.py` on made-up company facts. Written by the AI (Claude Fable 5.2) on 2026-11-27; changed on 2026-11-30 with the program (decision record, entry 461):
T02 and T03 test the index of facts by report and the order of the reports, and T17 to T29 test the rule of one annual report for each fiscal year end, the currency of a row, and the rows that are corrected or left out.
Changed on 2026-12-01 with the program (decision record, entry 465): T30 to T34 test the equity that the balance sheet of the same report gives, T35 to T39 the reading of a missing item from another filing.
Changed again on 2026-12-01 (decision record, entry 470): T40 to T46 test the conversion of a value that the report states only in another currency, on made-up exchange rates; T14 reads made-up rate files.
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
T14 runs the whole program on a made-up archive of two companies in a temporary folder, which is removed at the end.
"""
import csv
import gzip
import importlib.util
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("find_item_values", TOOLS / "find_item_values.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["find_item_values"] = tool
spec.loader.exec_module(tool)


def year(end: str, value, filed: str, report: str, form: str = "10-K", start: str | None = None) -> dict:
    return {"start": start or f"{int(end[:4]) - 1}{end[4:]}", "end": end, "val": value, "accn": report, "form": form, "filed": filed}


def date(end: str, value, filed: str, report: str, form: str = "10-K") -> dict:
    return {"end": end, "val": value, "accn": report, "form": form, "filed": filed}


def facts_of(tags: dict, taxonomy: str = "us-gaap") -> dict:
    return {taxonomy: {tag: {"units": units} for tag, units in tags.items()}}


BASE = {
    "NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R20"), year("2021-12-31", 12, "2022-02-01", "R21"), year("2020-12-31", 11, "2022-02-01", "R21")]},
    "Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R20"), date("2021-12-31", 130, "2022-02-01", "R21"), date("2020-12-31", 101, "2022-02-01", "R21"), date("2021-06-30", 115, "2022-02-01", "R21"), date("2021-09-30", 120, "2021-11-01", "Q3", "10-Q")]},
    "StockholdersEquity": {"USD": [date("2020-12-31", 40, "2021-02-01", "R20"), date("2021-12-31", 50, "2022-02-01", "R21")]},
    "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": {"USD": [date("2021-12-31", 55, "2022-02-01", "R21")]},
    "NetCashProvidedByUsedInOperatingActivities": {"USD": [year("2021-12-31", 20, "2022-02-01", "R21"), year("2021-09-30", 15, "2021-11-01", "Q3", "10-Q", "2021-01-01")]},
    "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations": {"USD": [year("2020-12-31", 18, "2021-02-01", "R20"), year("2021-12-31", 19, "2022-02-01", "R21")]},
    "PaymentsToAcquirePropertyPlantAndEquipment": {"USD": [year("2021-12-31", 7, "2022-02-01", "R21")]},
    "PaymentsToAcquireMachineryAndEquipment": {"USD": [year("2020-12-31", 3, "2021-02-01", "R20"), year("2021-12-31", 2, "2022-02-01", "R21")]},
    "PaymentsToAcquireBuildingsAndImprovements": {"USD": [year("2020-12-31", -5, "2021-02-01", "R20")]},
    "Revenues": {"USD": [year("2021-12-31", 200, "2022-02-01", "R21")]},
    "RevenueFromContractWithCustomerExcludingAssessedTax": {"USD": [year("2021-12-31", 180, "2022-02-01", "R21")]},
    "RoyaltyRevenue": {"USD": [year("2020-12-31", 30, "2021-02-01", "R20"), year("2021-12-31", 31, "2022-02-01", "R21")]},
    "RevenueRecognitionPolicyTextBlock": {"USD": [year("2020-12-31", 999, "2021-02-01", "R20")]},
    "CommonStockSharesOutstanding": {"shares": [date("2021-12-31", 1000, "2022-02-01", "R21")], "USD": [date("2021-12-31", 77, "2022-02-01", "R21")]},
    "EarningsPerShareBasic": {"USD/shares": [year("2021-12-31", 0.012, "2022-02-01", "R21")]},
    "PurchaseObligation": {"USD": [date("2021-12-31", 60, "2022-02-01", "R21")]},
    "UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount": {"USD": [date("2021-12-31", 61, "2022-02-01", "R21"), date("2020-12-31", 58, "2021-02-01", "R20")]},
}
FACTS = facts_of(BASE)
FACTS["dei"] = {"EntityCommonStockSharesOutstanding": {"units": {"shares": [date("2022-01-25", 1010, "2022-02-01", "R21"), date("2021-01-20", 990, "2021-02-01", "R20"), date("2021-10-20", 1005, "2021-11-01", "Q3", "10-Q")]}}}
FAMILIES = {"purchase obligations": ["PurchaseObligation", "UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"]}
ENDS, REPORTS = tool.fiscal_year_ends(FACTS)
ROWS, SET_ASIDE, OUTCOMES = tool.item_values(FACTS, FAMILIES, "none", True, None, False)   # the tests T05 to T29 are on the reading of one report; the reading of a missing item from another filing is tested from T35 on
INDEX = tool.facts_by_report(FACTS, ["Assets", "StockholdersEquity"], ENDS)


def rows_of(tags: dict, families: dict | None = None, fallback: str = "none"):
    """(rows as (fiscal year end, item, value, unit, report, note), values set aside, outcomes) of made-up facts given as {tag: {unit: [facts]}}."""
    rows, set_aside, outcomes = tool.item_values(facts_of(tags), families or {}, fallback, True, None, False)   # the tests T05 to T46 are on the rules before the liabilities were calculated (2026-12-01)
    return [(row[0], row[1], row[2], row[3], row[10], row[9]) for row in rows], set_aside, outcomes


def of(item: str, end: str, rows=None):
    """(value, tag, method, note) of an item at a fiscal year end, or None."""
    found = [(row[2], row[5], row[6], row[9]) for row in (ROWS if rows is None else rows) if row[1] == item and row[0] == end]
    return found[0] if found else None


results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


check("T01", "period kind: a year, a date, a quarter, a fact without a number", (tool.period_kind(year("2021-12-31", 1, "", "")), tool.period_kind(date("2021-12-31", 1, "", "")), tool.period_kind(year("2021-12-31", 1, "", "", start="2021-10-01")), tool.period_kind(date("2021-12-31", None, "", "")), tool.period_kind(date("2021-12-31", True, "", ""))), ("year", "date", "", "", ""))
check("T02", "facts by report: only annual reports; a date fact only at a fiscal year end; every report that states the day is kept with its value", {end: {report: found[0][0] for report, found in by_report.items()} for end, by_report in INDEX["Assets"].items()},
      {"2020-12-31": {"R20": 100.0, "R21": 101.0}, "2021-12-31": {"R21": 130.0}})
check("T03", "reports in the order in which they were filed; the report of the profit stands first if it holds a value for the day; a report that holds none is not put in", (tool.reports_in_order(INDEX, "2020-12-31"), tool.reports_in_order(INDEX, "2020-12-31", "R21"), tool.reports_in_order(INDEX, "2020-12-31", "R99")),
      (["R20", "R21"], ["R21", "R20"], ["R20", "R21"]))
check("T04", "fiscal year ends and the fiscal year end of each annual report", (sorted(ENDS), REPORTS), (["2020-12-31", "2021-12-31"], {"R20": "2020-12-31", "R21": "2021-12-31"}))
check("T05", "first with a value: the total including discontinued operations before the line for continuing operations", (of("C04", "2021-12-31")[:2], of("C04", "2020-12-31")[:2]), ((20.0, "NetCashProvidedByUsedInOperatingActivities"), (18.0, "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations")))
check("T06", "equity: the total including non-controlling interests where tagged, else the owners'; the owners' as its own item", (of("C03", "2021-12-31")[:2], of("C03", "2020-12-31")[:2], of("C03_owners", "2021-12-31")[0]), ((55.0, "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"), (40.0, "StockholdersEquity"), 50.0))
check("T07", "capital expenditure: a main tag first; without one the largest absolute value of the family, with the number of tags", (of("C07", "2021-12-31")[:2], of("C07", "2020-12-31")[:2], of("C07", "2020-12-31")[3]), ((7.0, "PaymentsToAcquirePropertyPlantAndEquipment"), (-5.0, "PaymentsToAcquireBuildingsAndImprovements"), "tags of the family with a value: 2"))
check("T08", "revenue: the largest of the total-revenue tags; without one, a candidate of the wide net and no revenue; a policy tag is skipped", (of("C11", "2021-12-31")[:2], of("C11", "2020-12-31"), of("C11_wide_net", "2020-12-31")[:2], of("C11_wide_net", "2021-12-31")), ((200.0, "Revenues"), None, (30.0, "RoyaltyRevenue"), None))
check("T09", "units: a share count takes the unit shares only, money never shares or a ratio", (of("C10_balance_sheet_count", "2021-12-31")[0], tool.unit_fits("USD/shares", "money"), tool.unit_fits("shares", "money"), tool.unit_fits("pure", "money"), tool.unit_fits("EUR", "money"), tool.unit_fits("USD", "shares")), (1000.0, False, False, False, True, False))
check("T10", "cover-page count: tied to the fiscal year of its annual report, with its own date; a quarterly report's count is left out", (of("C10_cover_page_count", "2021-12-31")[0], of("C10_cover_page_count", "2021-12-31")[3], of("C10_cover_page_count", "2020-12-31")[0]), (1010.0, "date of the count: 2022-01-25", 990.0))
check("T11", "commitments: the family's total tags in their order", (of("C08 total: purchase obligations", "2021-12-31")[:2], of("C08 total: purchase obligations", "2020-12-31")[:2]), ((60.0, "PurchaseObligation"), (58.0, "UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount")))
check("T12", "a company without facts has no rows, and no fiscal year end", (tool.item_values({}, FAMILIES), tool.fiscal_year_ends({})), (([], [], []), (set(), {})))
balance_only = facts_of({"Assets": {"USD": [date("2019-06-30", 5, "2019-09-01", "B19"), date("2018-06-30", 4, "2019-09-01", "B19")]}, "Liabilities": {"USD": [date("2019-06-30", 2, "2019-09-01", "B19")]}})
check("T13", "a company with a balance sheet and no year fact: the latest balance date of the report is its fiscal year end; the earlier date is not", ([(row[0], row[1], row[2]) for row in tool.item_values(balance_only, {})[0]], tool.fiscal_year_ends(balance_only)[0]), ([("2019-06-30", "C02", 5.0), ("2019-06-30", "H03", 2.0)], {"2019-06-30"}))
international = facts_of({"Equity": {"EUR": [date("2021-12-31", 70, "2022-03-01", "F21", "20-F")]}, "Revenue": {"EUR": [year("2021-12-31", 300, "2022-03-01", "F21", "20-F")]}, "ProfitLoss": {"EUR": [year("2021-12-31", 9, "2022-03-01", "F21", "20-F")]}}, "ifrs-full")
check("T15", "international standards: equity and revenue are read from ifrs-full, with the unit kept", [(row[1], row[2], row[3], row[4]) for row in tool.item_values(international, {})[0] if row[1] in ("C03", "C11")], [("C03", 70.0, "EUR", "ifrs-full"), ("C11", 300.0, "EUR", "ifrs-full")])
check("T16", "commitment totals of the table: only tags marked total, the most used first", None, None)

# ---- one annual report for each fiscal year end (2026-11-30)
check("T17", "every value of a fiscal year end comes from one report (the cover-page count aside), and it is the report of the profit", {end: sorted({row[10] for row in ROWS if row[0] == end and row[1] != "C10_cover_page_count"}) for end in sorted(ENDS)}, {"2020-12-31": ["R20"], "2021-12-31": ["R21"]})
later_tag = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1")]}, "Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 90, "2022-02-01", "R2")]},
             "StockholdersEquity": {"USD": [date("2020-12-31", 40, "2021-02-01", "R1")]}, "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": {"USD": [date("2020-12-31", 85, "2022-02-01", "R2")]},
             "Liabilities": {"USD": [date("2020-12-31", 5, "2022-02-01", "R2")]}}
check("T18", "the report is chosen first and the tag second: equity is the owners' equity of the row's report, not the preferred tag of a later report; an item that the row's report lacks stays without a value",
      rows_of(later_tag)[0], [("2020-12-31", "C02", 100.0, "USD", "R1", ""), ("2020-12-31", "C03", 40.0, "USD", "R1", ""), ("2020-12-31", "C03_owners", 40.0, "USD", "R1", "")])
anchor = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1")]}, "Assets": {"USD": [date("2020-12-31", 99, "2021-01-15", "R0"), date("2020-12-31", 100, "2021-02-01", "R1")]}}
check("T19", "the row's report is the report of the profit, also where a report without a profit figure was filed earlier with a value for the day", rows_of(anchor)[0], [("2020-12-31", "C02", 100.0, "USD", "R1", "")])
wrong_first = {"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2")]}, "StockholdersEquity": {"USD": [date("2020-12-31", 150, "2021-02-01", "R1"), date("2020-12-31", 50, "2022-02-01", "R2")]},
               "Liabilities": {"USD": [date("2020-12-31", 20, "2021-02-01", "R1")]}}
corrected = rows_of(wrong_first)
check("T20", "equity above total assets in the first report, and a later report holds both without the contradiction: the whole row is read from the later report, and the outcome names the values and both reports",
      (corrected[0], corrected[2]), ([("2020-12-31", "C02", 100.0, "USD", "R2", ""), ("2020-12-31", "C03", 50.0, "USD", "R2", ""), ("2020-12-31", "C03_owners", 50.0, "USD", "R2", "")],
                                     [("2020-12-31", tool.CORRECTED, "equity above total assets", "C02 100.00 USD (Assets); C03 150.00 USD (StockholdersEquity)", "R1", "R2")]))
no_other = {"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2")]}, "StockholdersEquity": {"USD": [date("2020-12-31", 150, "2021-02-01", "R1")]}}
left = tool.item_values({**facts_of(no_other), "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [date("2021-01-20", 990, "2021-02-01", "R1")]}}}}, {})
check("T21", "equity above total assets and no report holds both without the contradiction: the fiscal year end gets no row at all, not even the cover-page count, and the outcome says so",
      (left[0], left[2]), ([], [("2020-12-31", tool.LEFT_OUT_ROW, "equity above total assets", "C02 100.00 USD (Assets); C03 150.00 USD (StockholdersEquity)", "R1", "")]))
physical = lambda tag: rows_of({"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")]}, tag: {"USD": [date("2020-12-31", 120, "2021-02-01", "R1")]}})
check("T22", "physical assets above total assets: a contradiction for a net tag, none for the gross tag", ([row[1] for row in physical("PropertyPlantAndEquipmentNet")[0]], physical("PropertyPlantAndEquipmentNet")[2][0][1:3], [row[1] for row in physical("PropertyPlantAndEquipmentGross")[0]]),
      ([], (tool.LEFT_OUT_ROW, "physical assets, net, above total assets"), ["C02", "C12"]))
below_zero = rows_of({"Assets": {"USD": [date("2020-12-31", -3, "2021-02-01", "R1")]}})
check("T23", "total assets below zero: the fiscal year end is left out", (below_zero[0], below_zero[2][0][1:4]), ([], (tool.LEFT_OUT_ROW, "total assets below zero", "C02 -3.00 USD (Assets)")))
edge = lambda equity: [row[1] for row in rows_of({"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")]}, "StockholdersEquity": {"USD": [date("2020-12-31", equity, "2021-02-01", "R1")]}})[0]]
check("T24", "the tolerance: equity above total assets by the tolerance is no contradiction, by more it is", (edge(100 + tool.MONEY_TOLERANCE), edge(100 + 2 * tool.MONEY_TOLERANCE)), (["C02", "C03", "C03_owners"], []))
two_currencies = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1")]}, "Assets": {"CAD": [date("2020-12-31", 130, "2021-02-01", "R1")], "USD": [date("2020-12-31", 100, "2021-02-01", "R1")]},
                  "Liabilities": {"CAD": [date("2020-12-31", 65, "2021-02-01", "R1")]}}
mixed = rows_of(two_currencies)
check("T25", "the currency of a row is that of its profit: a value is taken in that currency, and a value that the report states only in another currency is set aside, not written",
      (mixed[0], mixed[1]), ([("2020-12-31", "C02", 100.0, "USD", "R1", "")], [("2020-12-31", "H03", 65.0, "CAD", "USD", "us-gaap", "Liabilities", "2021-02-01", "10-K", "R1")]))
check("T26", "without a profit the currency of a row is the one in which the report states the most money values; of two with the same count the first in the alphabet",
      ([row[:4] for row in rows_of({"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")], "CAD": [date("2020-12-31", 130, "2021-02-01", "R1")]}, "Liabilities": {"USD": [date("2020-12-31", 50, "2021-02-01", "R1")]}})[0]],
       [row[:4] for row in rows_of({"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")], "CAD": [date("2020-12-31", 130, "2021-02-01", "R1")]}})[0]]),
      ([("2020-12-31", "C02", 100.0, "USD"), ("2020-12-31", "H03", 50.0, "USD")], [("2020-12-31", "C02", 130.0, "CAD")]))
count_unit = rows_of({"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")]}, "PurchaseObligation": {"aircraft": [date("2020-12-31", 4, "2021-02-01", "R1")]}}, FAMILIES)
check("T27", "a purchase obligation in a unit that is no currency is set aside in a row that has a currency, so that it is never read as an amount; in a row without any currency it is written in its unit as tagged",
      ([row[1] for row in count_unit[0]], [(row[1], row[2], row[3], row[4]) for row in count_unit[1]], [row[:4] for row in rows_of({"PurchaseObligation": {"aircraft": [date("2020-12-31", 4, "2021-02-01", "R1")]}, "NetIncomeLoss": {"USD": [year("2020-12-31", 1, "2021-02-01", "R0")]}}, FAMILIES)[0]]),
      (["C02"], [("C08 total: purchase obligations", 4.0, "aircraft", "USD")], [("2020-12-31", "C08 total: purchase obligations", 4.0, "aircraft")]))
gaps = {"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2"), date("2020-12-31", 90, "2023-02-01", "R3")]},
        "Liabilities": {"USD": [date("2020-12-31", 30, "2022-02-01", "R2"), date("2020-12-31", 31, "2023-02-01", "R3")]}, "PropertyPlantAndEquipmentNet": {"USD": [date("2020-12-31", 20, "2023-02-01", "R3")]}}
check("T28", "an item that the row's report lacks: with the fallback 'none' it has no value; with 'agreeing reports' it is read from a report that states the same total assets, with a note, and not from a report that states another",
      ([row[:5] for row in rows_of(gaps)[0]], [row[:5] for row in rows_of(gaps, fallback="agreeing reports")[0]], [row[5] for row in rows_of(gaps, fallback="agreeing reports")[0]]),
      ([("2020-12-31", "C02", 100.0, "USD", "R1")], [("2020-12-31", "C02", 100.0, "USD", "R1"), ("2020-12-31", "H03", 30.0, "USD", "R2")], ["", "read from another annual report that states the same values as the row's report"]))
check("T29", "the first day of the period is written for a year fact and is empty for a date fact", {row[1]: row[11] for row in ROWS if row[0] == "2021-12-31" and row[1] in ("C02", "C04", "C11")}, {"C02": "", "C04": "2020-12-31", "C11": "2020-12-31"})

# ---- the equity that the balance sheet of the same report gives (2026-12-01)
# (T37b, further down: a value that was read from another filing is part of the row from then on, so a later filing must agree with it too)
SE, SE_ALL = "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
sheet = lambda assets, liabilities, equity: {"Assets": {"USD": [date("2020-12-31", assets, "2021-02-01", "R1")]}, "Liabilities": {"USD": [date("2020-12-31", liabilities, "2021-02-01", "R1")]},
                                             **{tag: {"USD": [date("2020-12-31", value, "2021-02-01", "R1")]} for tag, value in equity.items()}}
swapped = tool.item_values(facts_of(sheet(100, 130, {SE_ALL: 500, SE: -30})), {}, "none")
check("T30", "equity above total assets, and another equity tag of the same report states total assets less total liabilities: that tag is the equity, the row stays in its report, its note names the tag read first, and the outcome says so",
      ([(row[1], row[2], row[5], row[10]) for row in swapped[0] if row[1].startswith("C03")], [row[9] for row in swapped[0] if row[1] == "C03"], swapped[2]),
      ([("C03", -30.0, SE, "R1"), ("C03_owners", -30.0, SE, "R1")], [f"corrected: the tag read first, {SE_ALL}, states 500.00, which is above total assets; this tag states total assets less total liabilities of the same report"],
       [("2020-12-31", tool.CORRECTED_EQUITY, "equity above total assets", f"C02 100.00 USD (Assets); C03 500.00 USD ({SE_ALL})", "R1", "R1")]))
fund = tool.item_values(facts_of(sheet(100, 10, {SE: 150, "AssetsNet": 90})), {}, "none")
partners = tool.item_values(facts_of(sheet(100, 10, {SE: 150, "PartnersCapital": 90})), {}, "none")
check("T30b", "the owners' equity where it was read from the very fact that stands above total assets: no value where the equity that fits is the net assets of a fund (no owners' tag); the equity that fits where that is another owners' tag (partners' capital)",
      ([(row[1], row[2], row[5]) for row in fund[0] if row[1].startswith("C03")], [(row[1], row[2], row[5]) for row in partners[0] if row[1].startswith("C03")]),
      ([("C03", 90.0, "AssetsNet")], [("C03", 90.0, "PartnersCapital"), ("C03_owners", 90.0, "PartnersCapital")]))
turned = tool.item_values(facts_of(sheet(100, 250, {SE: 150})), {}, "none")
check("T31", "equity above total assets, no other tag fits, and the equity read is total assets less total liabilities with the other sign: the equity is the amount worked out, and the owners' equity read from the same fact with it",
      ([(row[1], row[2], row[6]) for row in turned[0] if row[1].startswith("C03")], [row[9] for row in turned[0] if row[1] == "C03"], turned[2][0][1]),
      ([("C03", -150.0, "calculated: total assets less total liabilities of the same report (the tagged equity has this size and the other sign)"), ("C03_owners", -150.0, "calculated: total assets less total liabilities of the same report (the tagged equity has this size and the other sign)")],
       [f"corrected: the fact of {SE} states 150.00, which is above total assets"], tool.CORRECTED_EQUITY))
hidden = tool.item_values(facts_of(sheet(100, 130, {SE: 30})), {}, "none")
check("T31b", "a limit that is known: an equity with the wrong sign that does not stand above total assets is no contradiction, so it is neither found nor corrected",
      ([(row[1], row[2]) for row in hidden[0] if row[1] == "C03"], hidden[2]), ([("C03", 30.0)], []))
scales = tool.item_values(facts_of(sheet(4999, 3119, {SE_ALL: 1879700000, SE: 1880})), {}, "none")
check("T32", "no correction where the equity read is a million times the amount that fits: the report states total assets in millions as if they were units, and the fiscal year end is left out",
      (scales[0], scales[2][0][1]), ([], tool.LEFT_OUT_ROW))
unclear = tool.item_values(facts_of(sheet(3249, 5884, {SE: 4716})), {}, "none")
check("T33", "no correction where no tag states total assets less total liabilities with either sign (the tags of the report do not say which number is wrong): the fiscal year end is left out",
      (unclear[0], unclear[2][0][1]), ([], tool.LEFT_OUT_ROW))
fine = tool.item_values(facts_of(sheet(100, 130, {SE_ALL: -30, SE: 55})), {}, "none")
check("T34", "a row without the contradiction is not touched, also where its owners' equity stands above total assets less total liabilities", ([(row[1], row[2]) for row in fine[0] if row[1].startswith("C03")], fine[2]), ([("C03", -30.0), ("C03_owners", 55.0)], []))

# ---- an item that the row's report lacks, read from another filing (2026-12-01)
def refusal(fallback: str) -> str:
    try:
        tool.item_values({}, {}, fallback)
    except ValueError:
        return "refused"
    return "not refused"


check("T35", "the three ways of FALLBACK are the ones the program knows, the one in force reads other filings after the annual reports, and a way that the program does not know is refused",
      (tool.FALLBACKS, tool.FALLBACK, refusal("agreeing"), refusal("none")), (("none", "agreeing reports", "agreeing reports, then other filings"), "agreeing reports, then other filings", "refused", "not refused"))
periods = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1", start="2020-01-01")]}, "Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2")]},
           "ShareBasedCompensation": {"USD": [year("2020-12-31", 4, "2022-02-01", "R2", start="2020-01-01")]}, "PaymentsForRepurchaseOfCommonStock": {"USD": [year("2020-12-31", 6, "2022-02-01", "R2", start="2019-12-20")]}}
check("T36", "the time window: a value of a year is read from another report only if its period begins on a day on which a period of the row begins; a count that switches the test off reads the other one too",
      ([row[1] for row in rows_of(periods, fallback="agreeing reports")[0]], [row[1] for row in tool.item_values(facts_of(periods), {}, "agreeing reports", False)[0]]), (["C02", "C05"], ["C02", "C05", "C06"]))
quarterly = {"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2021-05-01", "Q1", "10-Q"), date("2020-12-31", 100, "2022-02-01", "R2"), date("2020-12-31", 95, "2021-08-01", "Q2", "10-Q")]},
             "Liabilities": {"USD": [date("2020-12-31", 31, "2021-05-01", "Q1", "10-Q"), date("2020-12-31", 31, "2022-02-01", "R2")]},
             "PropertyPlantAndEquipmentNet": {"USD": [date("2020-12-31", 20, "2021-05-01", "Q1", "10-Q"), date("2020-12-31", 22, "2021-08-01", "Q2", "10-Q")]}}
check("T37", "filings of other forms are tried after the annual reports and only by the way that names them: total liabilities come from the annual report R2, physical assets from the quarterly report that states the same total assets, each with its note and the form of its filing",
      ([(row[1], row[2], row[10], row[8], row[9]) for row in tool.item_values(facts_of(quarterly), {})[0]], [row[1] for row in rows_of(quarterly, fallback="agreeing reports")[0]]),
      ([("C02", 100.0, "R1", "10-K", ""), ("C12", 20.0, "Q1", "10-Q", tool.FALLBACK_NOTE_OTHER_FORM), ("H03", 31.0, "R2", "10-K", tool.FALLBACK_NOTE)], ["C02", "H03"]))
apart = {**quarterly, "Liabilities": {"USD": [date("2020-12-31", 30, "2021-05-01", "Q1", "10-Q"), date("2020-12-31", 31, "2022-02-01", "R2")]}}
check("T37b", "a value read from another filing belongs to the row from then on: a quarterly report that states other total liabilities than the annual report already read does not agree with the row, and nothing is read from it",
      [(row[1], row[10]) for row in tool.item_values(facts_of(apart), {})[0]], [("C02", "R1"), ("H03", "R2")])
converted = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1")]}, "Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2")]},
             "Liabilities": {"CAD": [date("2020-12-31", 65, "2021-02-01", "R1")], "USD": [date("2020-12-31", 50, "2022-02-01", "R2")]}, "PurchaseObligation": {"CAD": [date("2020-12-31", 9, "2021-02-01", "R1")]}}
both = tool.item_values(facts_of(converted), FAMILIES)
check("T38", "a value that the row's report states only in another currency: where another report states the item in the row's currency it is read there and nothing is set aside for it; an item that no filing states in the row's currency stays set aside",
      ([(row[1], row[2], row[3], row[10]) for row in both[0]], [(row[1], row[2], row[3]) for row in both[1]]),
      ([("C02", 100.0, "USD", "R1"), ("H03", 50.0, "USD", "R2")], [("C08 total: purchase obligations", 9.0, "CAD")]))
disputed = {"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2")]}, "StockholdersEquity": {"USD": [date("2020-12-31", 40, "2021-02-01", "R1")]},
            "PropertyPlantAndEquipmentNet": {"USD": [date("2020-12-31", 120, "2022-02-01", "R2")]}, "Liabilities": {"USD": [date("2020-12-31", 60, "2022-02-01", "R2")]}}
check("T39", "nothing is read from a filing that holds a contradiction itself (its physical assets stand above its total assets), not even an item that is not part of the contradiction",
      [row[1] for row in tool.item_values(facts_of(disputed), {}, tool.FALLBACK, True, None, False)[0]], ["C02", "C03", "C03_owners"])

# ---- a value that the report states only in another currency is converted into the currency of its row (2026-12-01); the rates are made up
RATES = {tool.EXCHANGE.END: {"CAD": {"2020-12": 1.30}, "USD": {}}, tool.EXCHANGE.AVERAGE: {"CAD": {f"2020-{month:02d}": 1.25 for month in range(1, 13)}, "USD": {}}}
with_rates = lambda tags, families=None: tool.item_values(facts_of(tags), families or {}, "agreeing reports, then other filings", True, RATES)
at_a_date = with_rates(two_currencies)
check("T40", "a value at a date that the report states only in another currency is converted into the row's currency at the rate of the fiscal year end; its note begins with the mark, names what the report states and the rates; nothing is set aside",
      ([(row[1], round(row[2], 6), row[3]) for row in at_a_date[0]], [row[9] for row in at_a_date[0] if row[1] == "H03"], at_a_date[1]),
      ([("C02", 100.0, "USD"), ("H03", 50.0, "USD")], [f"{tool.CONVERTED_NOTE}: the report states 65.00 CAD; rates of the end of 2020-12: 1.3 CAD and 1 USD for one U.S. dollar"], []))
flow = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1", start="2020-01-01")]}, "ShareBasedCompensation": {"CAD": [year("2020-12-31", 25, "2021-02-01", "R1", start="2020-01-01")]}}
of_a_year = with_rates(flow)
check("T41", "a value of a year is converted month by month at the months' average rates, weighted by the days of the period in each month", ([(row[1], round(row[2], 6), row[3]) for row in of_a_year[0]], "average rates of the 12 months 2020-01 to 2020-12" in of_a_year[0][0][9]),
      ([("C05", 20.0, "USD")], True))
no_rate = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1", start="2020-01-01")]}, "Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")]}, "Liabilities": {"XXX": [date("2020-12-31", 65, "2021-02-01", "R1")]},
           "PurchaseObligation": {"aircraft": [date("2020-12-31", 4, "2021-02-01", "R1")]}}
unconvertible = with_rates(no_rate, FAMILIES)
check("T42", "a value that cannot be converted is set aside and not written: a currency without a rate on file, and a unit that is no currency", ([row[1] for row in unconvertible[0]], [(row[1], row[2], row[3]) for row in unconvertible[1]]),
      (["C02"], [("H03", 65.0, "XXX"), ("C08 total: purchase obligations", 4.0, "aircraft")]))
commitment = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1", start="2020-01-01")]}, "PurchaseObligation": {"CAD": [year("2020-12-31", 13, "2021-02-01", "R1", start="2020-01-01")]}}
check("T43", "a total of commitments is converted at the rate of the fiscal year end, also where its fact names a period", [(row[1], round(row[2], 6), row[3], "rates of the end of 2020-12" in row[9]) for row in with_rates(commitment, FAMILIES)[0]],
      [("C08 total: purchase obligations", 10.0, "USD", True)])
too_large = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1", start="2020-01-01")]}, "Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1")]}, "StockholdersEquity": {"CAD": [date("2020-12-31", 260, "2021-02-01", "R1")]}}
contradicting = with_rates(too_large)
check("T44", "a converted value that would contradict the row's other values (an equity of 200 beside total assets of 100) is not written; it is set aside as the report states it",
      ([row[1] for row in contradicting[0]], sorted((row[1], row[2], row[3]) for row in contradicting[1])), (["C02"], [("C03", 260.0, "CAD"), ("C03_owners", 260.0, "CAD")]))
before_conversion = with_rates(converted, FAMILIES)
check("T45", "an item that another filing states in the row's own currency is read there and not converted; an item that no filing states in it is converted",
      [(row[1], round(row[2], 6), row[3], row[10], row[9].startswith(tool.CONVERTED_NOTE)) for row in before_conversion[0]],
      [("C02", 100.0, "USD", "R1", False), ("C08 total: purchase obligations", round(9 / 1.30, 6), "USD", "R1", True), ("H03", 50.0, "USD", "R2", False)])
candidate = {"NetIncomeLoss": {"USD": [year("2020-12-31", 10, "2021-02-01", "R1", start="2020-01-01")]}, "PaymentsToAcquirePropertyPlantAndEquipment": {"CAD": [year("2020-12-31", 5, "2021-02-01", "R1", start="2020-01-01")]},
             "PurchaseOfAircraft": {"USD": [year("2020-12-31", 3, "2021-02-01", "R1", start="2020-01-01")]}}   # a tag that only the wide net of spending catches
check("T46", "where capital expenditure is converted, the candidate of the wide net in the row's currency is no longer written; without rates the candidate stands and the value is set aside",
      ([(row[1], round(row[2], 6), row[3]) for row in with_rates(candidate)[0]], [row[1] for row in tool.item_values(facts_of(candidate), {}, "none")[0]], [row[1] for row in tool.item_values(facts_of(candidate), {}, "none")[1]]),
      ([("C07", 4.0, "USD")], ["C07_wide_net"], ["C07"]))

# ---- liabilities (2026-12-01, entry 474): current and non-current liabilities read; the totals calculated where the report tags none
liabilities = lambda tags: {(row[1]): (row[2], row[5], row[6]) for row in tool.item_values(facts_of(tags), {}, "none")[0] if row[1] in ("H03", "C17", "C18")}
day = lambda value: [date("2020-12-31", value, "2021-02-01", "R1")]
check("T47", "current and non-current liabilities are read under their own tags, also the tags of international standards; a tagged total is read and not calculated",
      (liabilities({"Assets": {"USD": day(100)}, "Liabilities": {"USD": day(60)}, "LiabilitiesCurrent": {"USD": day(25)}, "LiabilitiesNoncurrent": {"USD": day(35)}}),
       liabilities({"Assets": {"EUR": day(100)}, "CurrentLiabilities": {"EUR": day(20)}, "NoncurrentLiabilities": {"EUR": day(30)}})),
      ({"H03": (60.0, "Liabilities", "read: total liabilities"), "C17": (25.0, "LiabilitiesCurrent", "read: current liabilities"), "C18": (35.0, "LiabilitiesNoncurrent", "read: non-current liabilities")},
       {"C17": (20.0, "CurrentLiabilities", "read: current liabilities (international standards)"), "C18": (30.0, "NoncurrentLiabilities", "read: non-current liabilities (international standards)"),
        "H03": (50.0, "CurrentLiabilities plus NoncurrentLiabilities", tool.LIABILITIES_FROM_PARTS)}))
check("T48", "without a tagged total or both parts, total liabilities are total assets less total equity; where the equity read is the owners' alone, the tagged non-controlling interest is taken out too; non-current liabilities are the total less current liabilities",
      (liabilities({"Assets": {"USD": day(100)}, "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": {"USD": day(30)}, "LiabilitiesCurrent": {"USD": day(25)}}),
       liabilities({"Assets": {"USD": day(100)}, "StockholdersEquity": {"USD": day(30)}, "MinorityInterest": {"USD": day(5)}})),
      ({"H03": (70.0, "Assets minus StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", tool.LIABILITIES_FROM_THE_BALANCE_SHEET), "C17": (25.0, "LiabilitiesCurrent", "read: current liabilities"),
        "C18": (45.0, "Assets minus StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest minus LiabilitiesCurrent", tool.NONCURRENT_FROM_THE_TOTAL)},
       {"H03": (65.0, "Assets minus StockholdersEquity minus MinorityInterest", tool.LIABILITIES_FROM_THE_BALANCE_SHEET)}))
check("T49", "nothing is calculated without the values it needs, none below zero, and none where calculated=False",
      (liabilities({"Assets": {"USD": day(100)}}), liabilities({"Assets": {"USD": day(100)}, "Liabilities": {"USD": day(20)}, "LiabilitiesCurrent": {"USD": day(30)}}),
       [row[1] for row in tool.item_values(facts_of({"Assets": {"USD": day(100)}, "StockholdersEquity": {"USD": day(30)}}), {}, "none", True, None, False)[0]]),
      ({}, {"H03": (20.0, "Liabilities", "read: total liabilities"), "C17": (30.0, "LiabilitiesCurrent", "read: current liabilities")}, ["C02", "C03", "C03_owners"]))

mixed_inputs = {"Assets": {"USD": [date("2020-12-31", 100, "2021-02-01", "R1"), date("2020-12-31", 100, "2022-02-01", "R2")]}, "LiabilitiesNoncurrent": {"USD": day(35)},
                "LiabilitiesCurrent": {"USD": [date("2020-12-31", 25, "2022-02-01", "R2")]}}
calculated_total = [(row[1], row[2], row[10], row[9]) for row in tool.item_values(facts_of(mixed_inputs), {})[0] if row[1] in ("C17", "H03")]
check("T50", "a calculated total belongs to the row's own report, also where an input was read from another filing; its note says so (fixed 2026-12-01 at 13:21)",
      calculated_total, [("C17", 25.0, "R2", tool.FALLBACK_NOTE), ("H03", 60.0, "R1", "an input was read from another filing that states the same values as the row's report: R2")])   # the filing named since 2026-12-01 at 14:32 (entry 477)

# ---- options A, D, F and B of entry 479 (2026-12-01, Claude Opus 5.5)
with_notes = lambda tags: {row[1]: (row[2], row[5], row[6], row[9]) for row in tool.item_values(facts_of(tags), {}, "none")[0] if row[1] in ("H03", "C17", "C18", "B04", "B05")}
check("T51", "option A: with total and non-current liabilities and no current ones, current liabilities are the total less non-current liabilities; not below zero",
      (with_notes({"Assets": {"USD": day(100)}, "Liabilities": {"USD": day(60)}, "LiabilitiesNoncurrent": {"USD": day(35)}}),
       with_notes({"Assets": {"USD": day(100)}, "Liabilities": {"USD": day(30)}, "LiabilitiesNoncurrent": {"USD": day(35)}})),
      ({"H03": (60.0, "Liabilities", "read: total liabilities", ""), "C18": (35.0, "LiabilitiesNoncurrent", "read: non-current liabilities", ""), "C17": (25.0, "Liabilities minus LiabilitiesNoncurrent", tool.CURRENT_FROM_THE_TOTAL, "")},
       {"H03": (30.0, "Liabilities", "read: total liabilities", ""), "C18": (35.0, "LiabilitiesNoncurrent", "read: non-current liabilities", "")}))
check("T52", "option D: a tagged total below current liabilities gives way to total assets less equity where these reach current liabilities; the note names the tagged value; non-current liabilities follow",
      with_notes({"Assets": {"USD": day(100)}, "StockholdersEquity": {"USD": day(30)}, "Liabilities": {"USD": day(10)}, "LiabilitiesCurrent": {"USD": day(40)}}),
      {"H03": (70.0, "Assets minus StockholdersEquity", tool.LIABILITIES_IN_PLACE_OF_A_SMALLER_TOTAL, "corrected: the tag Liabilities states 10.00 in the report R1, which is smaller than current liabilities 40.00"),
       "C17": (40.0, "LiabilitiesCurrent", "read: current liabilities", ""), "C18": (30.0, "Assets minus StockholdersEquity minus LiabilitiesCurrent", tool.NONCURRENT_FROM_THE_TOTAL, "the total liabilities are themselves calculated")})
check("T53", "option D: where total assets less equity do not reach current liabilities, or equity is missing, the tagged total stays with the note that it is doubtful, and no non-current part is calculated",
      (with_notes({"Assets": {"USD": day(100)}, "StockholdersEquity": {"USD": day(80)}, "Liabilities": {"USD": day(10)}, "LiabilitiesCurrent": {"USD": day(40)}}),
       with_notes({"Assets": {"USD": day(100)}, "Liabilities": {"USD": day(20)}, "LiabilitiesCurrent": {"USD": day(30)}})),
      ({"H03": (10.0, "Liabilities", "read: total liabilities", tool.SMALLER_TOTAL_NOTE), "C17": (40.0, "LiabilitiesCurrent", "read: current liabilities", "")},
       {"H03": (20.0, "Liabilities", "read: total liabilities", tool.SMALLER_TOTAL_NOTE), "C17": (30.0, "LiabilitiesCurrent", "read: current liabilities", "")}))
bank = {"Assets": {"USD": day(1200)}, "Liabilities": {"USD": day(1000)}, "Deposits": {"USD": day(800)}, "TimeDeposits": {"USD": day(300)}, "TimeDepositMaturitiesYearOne": {"USD": day(200)},
        "ShortTermBorrowings": {"USD": day(50)}, "SecuritiesSoldUnderAgreementsToRepurchase": {"USD": day(30)}, "FederalFundsPurchased": {"USD": day(10)}, "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths": {"USD": day(20)}}
approximated = lambda tags: {item: found[:3] for item, found in with_notes(tags).items() if item in ("B04", "B05")}   # the items of the split, named C17_approximation and C18_approximation until 2026-12-01 at 21:07 (entry 491)
check("T54", "option F: deposits less time deposits, plus time deposits due within a year, plus the larger of short-term borrowings and the sum of their tagged kinds, plus debt due within a year; the rest is non-current",
      (approximated(bank), approximated({**bank, "ShortTermBorrowings": {"USD": day(30)}}), with_notes(bank)["B04"][3]),
      ({"B04": (770.0, "Deposits minus TimeDeposits plus TimeDepositMaturitiesYearOne plus ShortTermBorrowings plus LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths", tool.APPROXIMATED_CURRENT),
        "B05": (230.0, "Liabilities minus the approximated current part", tool.APPROXIMATED_NONCURRENT)},
       {"B04": (760.0, "Deposits minus TimeDeposits plus TimeDepositMaturitiesYearOne plus SecuritiesSoldUnderAgreementsToRepurchase plus FederalFundsPurchased plus LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths", tool.APPROXIMATED_CURRENT),
        "B05": (240.0, "Liabilities minus the approximated current part", tool.APPROXIMATED_NONCURRENT)},
       "parts: B_deposits 800.00, B_time_deposits 300.00, B_time_deposits_due_within_a_year 200.00, B_short_term_borrowings 50.00, B_debt_due_within_a_year 20.00"))
check("T55", "option F: no approximation where time deposits stand above deposits, where the sum stands above total liabilities, where a part is missing, or where current liabilities are tagged",
      (approximated({**bank, "TimeDeposits": {"USD": day(900)}}), approximated({**bank, "Liabilities": {"USD": day(700)}}), approximated({key: units for key, units in bank.items() if key != "TimeDepositMaturitiesYearOne"}),
       approximated({**bank, "LiabilitiesCurrent": {"USD": day(600)}})),
      ({}, {}, {}, {}))
bank_elsewhere = {key: units for key, units in bank.items() if key != "Liabilities"}
bank_elsewhere["Liabilities"] = {"USD": [date("2020-12-31", 1000, "2021-05-01", "Q1", "10-Q")]}
bank_elsewhere["Assets"] = {"USD": [date("2020-12-31", 1200, "2021-02-01", "R1"), date("2020-12-31", 1200, "2021-05-01", "Q1", "10-Q")]}
split_rows = {row[1]: (row[7], row[8], row[10]) for row in tool.item_values(facts_of(bank_elsewhere), {})[0] if row[1] in ("H03", "B04", "B05")}
check("T58", "option F: where total liabilities were read from another filing, the approximated split carries the date filed and the form of the row's own report, which it names (fixed 2026-12-01, entry 480)",
      split_rows, {"H03": ("2021-05-01", "10-Q", "Q1"), "B04": ("2021-02-01", "10-K", "R1"), "B05": ("2021-02-01", "10-K", "R1")})
sections_facts = facts_of({"LiabilitiesCurrent": {"USD": [date("2019-12-31", 5, "2021-02-01", "R1")]}, "AssetsCurrent": {"USD": [date("2020-12-31", 9, "2021-03-01", "R2"), date("2020-12-31", 9, "2021-02-01", "R1")]}})
check("T56", "option B: a report that tags current liabilities at any date, one that tags current assets only, and one that tags neither",
      tool.current_sections(sections_facts, {"R1", "R2", "R3"}), {"R1": tool.SECTION_STATES[0], "R2": tool.SECTION_STATES[1], "R3": tool.SECTION_STATES[2]})

folder = Path(tempfile.mkdtemp(prefix="test of find_item_values "))
try:
    with zipfile.ZipFile(folder / "facts.zip", "w") as archive:
        archive.writestr("CIK0000000001.json", json.dumps({"facts": FACTS}))
        archive.writestr("CIK0000000002.json", json.dumps({"facts": FACTS}))
    (folder / "coverage.tsv").write_text("company_number\tcovered\n1\tyes\n2\tno\n3\tyes\n", encoding="utf-8")
    (folder / "commitments.tsv").write_text("taxonomy\ttag\tfamily\ttotal_or_part\tcompanies_using_it_in_annual_reports\tlabel\nus-gaap\tUnrecordedUnconditionalPurchaseObligationBalanceSheetAmount\tpurchase obligations\ttotal\t5\tx\nus-gaap\tPurchaseObligation\tpurchase obligations\ttotal\t9\tx\nus-gaap\tPurchaseObligationDueInNextTwelveMonths\tpurchase obligations\tpart\t99\tx\n", encoding="utf-8")
    results[[identifier for identifier, *_rest in results].index("T16")] = ("T16", "commitment totals of the table: only tags marked total, the most used first", tool.commitment_totals_of(folder / "commitments.tsv"), FAMILIES)
    (folder / "rates").mkdir()
    for kind in ("end of month", "average"):
        (folder / "rates" / f"exchange rates by the month {kind} all areas (2026-11-27).csv").write_text("FREQ,REF_AREA,CURRENCY,COLLECTION,TIME_PERIOD,OBS_VALUE\nM,CA,CAD,E,2020-12,1.30\n", encoding="utf-8")
    options = ["--archive", str(folder / "facts.zip"), "--coverage", str(folder / "coverage.tsv"), "--commitment-tags", str(folder / "commitments.tsv"), "--out-folder", str(folder / "out"), "--rates-folder", str(folder / "rates")]
    saved, sys.stdout = sys.stdout, open(folder / "printed.txt", "w", encoding="utf-8")
    try:
        first, second = tool.main(options), tool.main(options)
    finally:
        sys.stdout.close()
        sys.stdout = saved
    with gzip.open(folder / "out" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    with open(folder / "out" / "companies and items.tsv", encoding="utf-8", newline="") as handle:
        companies = {row["company_number"]: row for row in csv.DictReader(handle, delimiter="\t")}
    side_tables = [(folder / "out" / name).read_text(encoding="utf-8").splitlines()[0].split("\t") for name in ("values in another unit than the row's currency.tsv", "fiscal years corrected or left out.tsv")]
    check("T14", "the whole program: only covered companies, a covered company without a file is listed, the rows equal the function's with the report and the first day in their columns, the two side tables are written, a second run without --overwrite is refused",
          (first, second, sorted({row["company_number"] for row in written}), len(written), companies["3"]["has_file_of_tagged_facts"], companies["1"]["years_with_C02"], companies["1"]["years_with_C08 (any family)"], [row["value"] for row in written if row["item"] == "C02"],
           list(written[0]), sorted({row["report"] for row in written}), side_tables),
          (0, 2, ["1"], len(tool.item_values(FACTS, FAMILIES)[0]), "no", "2", "2", ["100.00", "130.00"], tool.VALUE_COLUMNS, ["R20", "R21"], [tool.SET_ASIDE_COLUMNS, tool.OUTCOME_COLUMNS]))
    with open(folder / "out" / tool.SECTIONS_NAME, encoding="utf-8", newline="") as handle:
        sections_written = list(csv.reader(handle, delimiter="\t"))
    check("T57", "the whole program writes the current section of each report that a value names (option B, 2026-12-01)",
          sections_written, [tool.SECTION_COLUMNS, ["1", "R20", tool.SECTION_STATES[2]], ["1", "R21", tool.SECTION_STATES[2]]])
finally:
    shutil.rmtree(folder)

failed = 0
for identifier, what, found, expected in sorted(results):
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)

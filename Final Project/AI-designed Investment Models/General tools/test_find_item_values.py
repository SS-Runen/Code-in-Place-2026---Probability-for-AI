#!/usr/bin/env python3
"""Tests of `find_item_values.py` on made-up company facts. Written by the AI (Claude Fable 5.2) on 2026-11-27; changed on 2026-11-30 with the program (decision record, entry 461):
T02 and T03 test the index of facts by report and the order of the reports, and T17 to T29 test the rule of one annual report for each fiscal year end, the currency of a row, and the rows that are corrected or left out.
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
ROWS, SET_ASIDE, OUTCOMES = tool.item_values(FACTS, FAMILIES)
INDEX = tool.facts_by_report(FACTS, ["Assets", "StockholdersEquity"], ENDS)


def rows_of(tags: dict, families: dict | None = None, fallback: str = "none"):
    """(rows as (fiscal year end, item, value, unit, report, note), values set aside, outcomes) of made-up facts given as {tag: {unit: [facts]}}."""
    rows, set_aside, outcomes = tool.item_values(facts_of(tags), families or {}, fallback)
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

folder = Path(tempfile.mkdtemp(prefix="test of find_item_values "))
try:
    with zipfile.ZipFile(folder / "facts.zip", "w") as archive:
        archive.writestr("CIK0000000001.json", json.dumps({"facts": FACTS}))
        archive.writestr("CIK0000000002.json", json.dumps({"facts": FACTS}))
    (folder / "coverage.tsv").write_text("company_number\tcovered\n1\tyes\n2\tno\n3\tyes\n", encoding="utf-8")
    (folder / "commitments.tsv").write_text("taxonomy\ttag\tfamily\ttotal_or_part\tcompanies_using_it_in_annual_reports\tlabel\nus-gaap\tUnrecordedUnconditionalPurchaseObligationBalanceSheetAmount\tpurchase obligations\ttotal\t5\tx\nus-gaap\tPurchaseObligation\tpurchase obligations\ttotal\t9\tx\nus-gaap\tPurchaseObligationDueInNextTwelveMonths\tpurchase obligations\tpart\t99\tx\n", encoding="utf-8")
    results[[identifier for identifier, *_rest in results].index("T16")] = ("T16", "commitment totals of the table: only tags marked total, the most used first", tool.commitment_totals_of(folder / "commitments.tsv"), FAMILIES)
    options = ["--archive", str(folder / "facts.zip"), "--coverage", str(folder / "coverage.tsv"), "--commitment-tags", str(folder / "commitments.tsv"), "--out-folder", str(folder / "out")]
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
          (0, 2, ["1"], len(ROWS), "no", "2", "2", ["100.00", "130.00"], tool.VALUE_COLUMNS, ["R20", "R21"], [tool.SET_ASIDE_COLUMNS, tool.OUTCOME_COLUMNS]))
finally:
    shutil.rmtree(folder)

failed = 0
for identifier, what, found, expected in sorted(results):
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)

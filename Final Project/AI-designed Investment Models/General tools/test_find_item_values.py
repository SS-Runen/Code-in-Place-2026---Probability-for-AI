#!/usr/bin/env python3
"""Tests of `find_item_values.py` on made-up company facts. Written by the AI (Claude Fable 5.2) on 2026-11-27.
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
ROWS = tool.item_values(FACTS, FAMILIES)


def of(item: str, end: str, rows=None):
    """(value, tag, method, note) of an item at a fiscal year end, or None."""
    found = [(row[2], row[5], row[6], row[9]) for row in (ROWS if rows is None else rows) if row[1] == item and row[0] == end]
    return found[0] if found else None


results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


check("T01", "period kind: a year, a date, a quarter, a fact without a number", (tool.period_kind(year("2021-12-31", 1, "", "")), tool.period_kind(date("2021-12-31", 1, "", "")), tool.period_kind(year("2021-12-31", 1, "", "", start="2021-10-01")), tool.period_kind(date("2021-12-31", None, "", "")), tool.period_kind(date("2021-12-31", True, "", ""))), ("year", "date", "", "", ""))
check("T02", "year facts: only annual reports, 350 to 380 days; of two reports the one filed first", {end: found[0] for end, found in tool.values_of(FACTS, "NetIncomeLoss", "year", "money", ENDS).items()}, {"2020-12-31": 10.0, "2021-12-31": 12.0})
check("T03", "date facts: only at a fiscal year end and from an annual report; the report filed first", {end: found[0] for end, found in tool.values_of(FACTS, "Assets", "date", "money", ENDS).items()}, {"2020-12-31": 100.0, "2021-12-31": 130.0})
check("T04", "fiscal year ends and the fiscal year end of each annual report", (sorted(ENDS), REPORTS), (["2020-12-31", "2021-12-31"], {"R20": "2020-12-31", "R21": "2021-12-31"}))
check("T05", "first with a value: the total including discontinued operations before the line for continuing operations", (of("C04", "2021-12-31")[:2], of("C04", "2020-12-31")[:2]), ((20.0, "NetCashProvidedByUsedInOperatingActivities"), (18.0, "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations")))
check("T06", "equity: the total including non-controlling interests where tagged, else the owners'; the owners' as its own item", (of("C03", "2021-12-31")[:2], of("C03", "2020-12-31")[:2], of("C03_owners", "2021-12-31")[0]), ((55.0, "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"), (40.0, "StockholdersEquity"), 50.0))
check("T07", "capital expenditure: a main tag first; without one the largest absolute value of the family, with the number of tags", (of("C07", "2021-12-31")[:2], of("C07", "2020-12-31")[:2], of("C07", "2020-12-31")[3]), ((7.0, "PaymentsToAcquirePropertyPlantAndEquipment"), (-5.0, "PaymentsToAcquireBuildingsAndImprovements"), "tags of the family with a value: 2"))
check("T08", "revenue: the largest of the total-revenue tags; without one, a candidate of the wide net and no revenue; a policy tag is skipped", (of("C11", "2021-12-31")[:2], of("C11", "2020-12-31"), of("C11_wide_net", "2020-12-31")[:2], of("C11_wide_net", "2021-12-31")), ((200.0, "Revenues"), None, (30.0, "RoyaltyRevenue"), None))
check("T09", "units: a share count takes the unit shares only, money never shares or a ratio", (of("C10_balance_sheet_count", "2021-12-31")[0], tool.unit_fits("USD/shares", "money"), tool.unit_fits("shares", "money"), tool.unit_fits("pure", "money"), tool.unit_fits("EUR", "money"), tool.unit_fits("USD", "shares")), (1000.0, False, False, False, True, False))
check("T10", "cover-page count: tied to the fiscal year of its annual report, with its own date; a quarterly report's count is left out", (of("C10_cover_page_count", "2021-12-31")[0], of("C10_cover_page_count", "2021-12-31")[3], of("C10_cover_page_count", "2020-12-31")[0]), (1010.0, "date of the count: 2022-01-25", 990.0))
check("T11", "commitments: the family's total tags in their order", (of("C08 total: purchase obligations", "2021-12-31")[:2], of("C08 total: purchase obligations", "2020-12-31")[:2]), ((60.0, "PurchaseObligation"), (58.0, "UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount")))
check("T12", "a company without facts has no rows, and no fiscal year end", (tool.item_values({}, FAMILIES), tool.fiscal_year_ends({})), ([], (set(), {})))
balance_only = facts_of({"Assets": {"USD": [date("2019-06-30", 5, "2019-09-01", "B19"), date("2018-06-30", 4, "2019-09-01", "B19")]}, "Liabilities": {"USD": [date("2019-06-30", 2, "2019-09-01", "B19")]}})
check("T13", "a company with a balance sheet and no year fact: the latest balance date of the report is its fiscal year end; the earlier date is not", ([(row[0], row[1], row[2]) for row in tool.item_values(balance_only, {})], tool.fiscal_year_ends(balance_only)[0]), ([("2019-06-30", "C02", 5.0), ("2019-06-30", "H03", 2.0)], {"2019-06-30"}))
international = facts_of({"Equity": {"EUR": [date("2021-12-31", 70, "2022-03-01", "F21", "20-F")]}, "Revenue": {"EUR": [year("2021-12-31", 300, "2022-03-01", "F21", "20-F")]}, "ProfitLoss": {"EUR": [year("2021-12-31", 9, "2022-03-01", "F21", "20-F")]}}, "ifrs-full")
check("T15", "international standards: equity and revenue are read from ifrs-full, with the unit kept", [(row[1], row[2], row[3], row[4]) for row in tool.item_values(international, {}) if row[1] in ("C03", "C11")], [("C03", 70.0, "EUR", "ifrs-full"), ("C11", 300.0, "EUR", "ifrs-full")])
check("T16", "commitment totals of the table: only tags marked total, the most used first", None, None)

folder = Path(tempfile.mkdtemp(prefix="test of find_item_values "))
try:
    with zipfile.ZipFile(folder / "facts.zip", "w") as archive:
        archive.writestr("CIK0000000001.json", json.dumps({"facts": FACTS}))
        archive.writestr("CIK0000000002.json", json.dumps({"facts": FACTS}))
    (folder / "coverage.tsv").write_text("company_number\tcovered\n1\tyes\n2\tno\n3\tyes\n", encoding="utf-8")
    (folder / "commitments.tsv").write_text("taxonomy\ttag\tfamily\ttotal_or_part\tcompanies_using_it_in_annual_reports\tlabel\nus-gaap\tUnrecordedUnconditionalPurchaseObligationBalanceSheetAmount\tpurchase obligations\ttotal\t5\tx\nus-gaap\tPurchaseObligation\tpurchase obligations\ttotal\t9\tx\nus-gaap\tPurchaseObligationDueInNextTwelveMonths\tpurchase obligations\tpart\t99\tx\n", encoding="utf-8")
    results[-1] = ("T16", "commitment totals of the table: only tags marked total, the most used first", tool.commitment_totals_of(folder / "commitments.tsv"), FAMILIES)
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
    check("T14", "the whole program: only covered companies, a covered company without a file is listed, the rows equal the function's, a second run without --overwrite is refused",
          (first, second, sorted({row["company_number"] for row in written}), len(written), companies["3"]["has_file_of_tagged_facts"], companies["1"]["years_with_C02"], companies["1"]["years_with_C08 (any family)"], [row["value"] for row in written if row["item"] == "C02"]),
          (0, 2, ["1"], len(ROWS), "no", "2", "2", ["100.00", "130.00"]))
finally:
    shutil.rmtree(folder)

failed = 0
for identifier, what, found, expected in sorted(results):
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)

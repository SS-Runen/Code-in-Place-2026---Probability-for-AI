#!/usr/bin/env python3
"""Tests of `comparatives_from_reports.py` on made-up company facts. Written by the AI (Claude Fable 5.2) on 2026-12-02 (decision record, entries 533 and 534).
Every fact is MADE UP by this file ("simulated"); no real data is read and no request is sent.
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
C20 runs the whole program on a made-up archive of two companies in a temporary folder, which is removed at the end.
With --plant-error one test expects a wrong value on purpose, to show that a failure is reported (exit code 1).
"""
import csv
import gzip
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("comparatives_from_reports", TOOLS / "comparatives_from_reports.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["comparatives_from_reports"] = tool
spec.loader.exec_module(tool)
ITEMS, PROFIT = tool.ITEMS, tool.PROFIT


def year(end: str, value, filed: str, report: str, form: str = "10-K", start: str | None = None) -> dict:
    return {"start": start or f"{int(end[:4]) - 1}{end[4:]}", "end": end, "val": value, "accn": report, "form": form, "filed": filed}


def date(end: str, value, filed: str, report: str, form: str = "10-K") -> dict:
    return {"end": end, "val": value, "accn": report, "form": form, "filed": filed}


F20, F21 = "2021-02-01", "2022-02-01"
BASE = {
    "NetIncomeLoss": {"USD": [year("2020-12-31", 10, F20, "R20", start="2020-01-01"), year("2021-12-31", 12, F21, "R21", start="2021-01-01"), year("2020-12-31", 11, F21, "R21", start="2020-01-01")]},
    "Assets": {"USD": [date("2020-12-31", 100, F20, "R20"), date("2021-12-31", 130, F21, "R21"), date("2020-12-31", 101, F21, "R21")]},
    "Liabilities": {"USD": [date("2020-12-31", 59, F20, "R20"), date("2021-12-31", 70, F21, "R21"), date("2020-12-31", 60, F21, "R21")]},
    "StockholdersEquity": {"USD": [date("2020-12-31", 40, F20, "R20"), date("2021-12-31", 60, F21, "R21"), date("2020-12-31", 41, F21, "R21")]},
    "Revenues": {"USD": [year("2020-12-31", 190, F20, "R20", start="2020-01-01")]},
    "RevenueFromContractWithCustomerExcludingAssessedTax": {"USD": [year("2021-12-31", 200, F21, "R21", start="2021-01-01"), year("2020-12-31", 185, F21, "R21", start="2020-01-01")]},
    "NetCashProvidedByUsedInOperatingActivities": {"USD": [year("2021-12-31", 20, F21, "R21", start="2021-01-01")]},
    "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations": {"USD": [year("2020-12-31", 17, F21, "R21", start="2020-01-01")]},
    "WeightedAverageNumberOfSharesOutstandingBasic": {"shares": [year("2020-12-31", 1000, F20, "R20", start="2020-01-01"), year("2021-12-31", 2100, F21, "R21", start="2021-01-01"), year("2020-12-31", 2000, F21, "R21", start="2020-01-01")]},
    "OperatingLeaseLiability": {"USD": [date("2021-12-31", 30, F21, "R21")]},
    "OperatingLeaseLiabilityCurrent": {"USD": [date("2021-12-31", 10, F21, "R21")]},
    "OperatingLeaseLiabilityNoncurrent": {"USD": [date("2021-12-31", 20, F21, "R21")]},
    "OperatingLeaseRightOfUseAsset": {"USD": [date("2021-12-31", 28, F21, "R21")]},
    "LesseeOperatingLeaseLiabilityPaymentsDue": {"USD": [date("2021-12-31", 35, F21, "R21")]},
    "OperatingLeasesFutureMinimumPaymentsDue": {"USD": [date("2020-12-31", 40, F20, "R20")]},
    "ContractWithCustomerLiability": {"USD": [date("2021-12-31", 5, F21, "R21")]},
    "EquitySecuritiesFvNi": {"USD": [date("2021-09-30", 3, "2021-11-01", "Q3", "10-Q")]},
    "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest": {"USD": [year("2021-12-31", 15, F21, "R21", start="2021-01-01"), year("2020-12-31", 14, F21, "R21", start="2020-01-01")]},
    "IncomeTaxExpenseBenefit": {"USD": [year("2021-12-31", 3, F21, "R21", start="2021-01-01"), year("2020-12-31", 3.5, F21, "R21", start="2020-01-01")]},
}
FACTS = {"us-gaap": {tag: {"units": units} for tag, units in BASE.items()}}
ENDS, REPORTS = ITEMS.fiscal_year_ends(FACTS)
PLAN = ITEMS.tag_plan(FACTS, {})
INDEX = ITEMS.facts_by_report(FACTS, list(dict.fromkeys(PLAN["tags"] + list(tool.LEASE_TAGS))), ENDS)
_cache: dict = {}


def of(taxonomy: str, tag: str, unit_kind: str = "money") -> dict:
    key = (taxonomy, tag, unit_kind)
    if key not in _cache:
        _cache[key] = PROFIT.annual_facts_by_report(FACTS, taxonomy, tag, unit_kind)
    return _cache[key]


results = []
plant = "--plant-error" in sys.argv


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


check("C01", "the fiscal year end before is the day a year earlier for which the same report states a value; the first report has none",
      (tool.year_end_before(INDEX, "2021-12-31", "R21"), tool.year_end_before(INDEX, "2020-12-31", "R20")), ("2020-12-31", ""))
window = {"T": {"2021-06-14": {"R": [(1.0,)]}, "2020-12-31": {"R": [(1.0,)], "S": [(1.0,)]}, "2019-12-31": {"R": [(1.0,)]}, "2020-11-20": {"S": [(1.0,)]}}}
check("C02", "only a day 300 to 430 days before counts, and only of the same report; of two the later one",
      (tool.year_end_before(window, "2021-12-31", "R"), tool.year_end_before(window, "2021-12-31", "S"), tool.year_end_before(window, "2022-12-31", "R"), tool.year_end_before(window, "2021-12-31", "T")),
      ("2020-12-31", "2020-12-31", "", ""))
check("C03", "the days between two days; no date gives None", (tool.days_between("2020-12-31", "2021-12-31"), tool.days_between("x", "2021-12-31")), (365, None))
before, rows = tool.pairs_of_a_row(INDEX, PLAN, of, "2021-12-31", "R21", "USD", "1 read: net income")
by_item = {row[0]: row for row in rows}
check("C04", "the profit of the row's year and of the year before, both from the row's report under one tag (the restated 11, not the 10 first published)",
      (before, by_item["C01"][1], by_item["C01"][7], by_item["C01"][3], by_item["C01"][8], by_item["C01"][11]), ("2020-12-31", "12.00", "11.00", "NetIncomeLoss", "NetIncomeLoss", "yes"))
check("C05", "total assets: 130 and the 101 that the same report states for the year before", (by_item["C02"][1], by_item["C02"][7], by_item["C02"][6], by_item["C02"][11]), ("130.00", "101.00", "2020-12-31", "yes"))
check("C06", "revenue: both years under the tag of the row's report, not the 190 that the earlier report states under another tag",
      (by_item["C11"][1], by_item["C11"][7], by_item["C11"][3], by_item["C11"][8], by_item["C11"][11]),
      ("200.00", "185.00", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerExcludingAssessedTax", "yes"))
check("C07", "cash from operations: the year before stands under another tag in the same report, and the row says so",
      (by_item["C04"][1], by_item["C04"][7], by_item["C04"][3], by_item["C04"][8], by_item["C04"][11]),
      ("20.00", "17.00", "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", "no"))
check("C08", "the weighted average number of shares: 2100, and the 2000 to which the report restates the year before (a split)",
      (by_item["C10_weighted_average_basic"][1], by_item["C10_weighted_average_basic"][7], by_item["C10_weighted_average_basic"][2]), ("2100.00", "2000.00", "shares"))
check("C09", "a value of a year carries the first days of both periods; a value at a date carries none", (by_item["C01"][5], by_item["C01"][10], by_item["C02"][5], by_item["C02"][10]), ("2021-01-01", "2020-01-01", "", ""))
_before20, rows20 = tool.pairs_of_a_row(INDEX, PLAN, of, "2020-12-31", "R20", "USD", "1 read: net income")
check("C10", "the first report: values of its own year, none of a year before", (_before20, sorted({row[7] for row in rows20}), next(row[1] for row in rows20 if row[0] == "C11")), ("", [""], "190.00"))
check("C11", "the row's currency decides: in another currency the report states nothing for the row", ([row[0] for row in tool.pairs_of_a_row(INDEX, PLAN, of, "2021-12-31", "R21", "EUR", "1 read: net income")[1] if row[2] != "shares"]), [])
check("C12", "a calculated profit (method 7): income before tax minus tax, for both years",
      (tool.profit_in_report(of, "7 calculated: income before tax minus income tax", "2021-12-31", "R21")[:2], tool.profit_in_report(of, "7 calculated: income before tax minus income tax", "2020-12-31", "R21")[0]), ((12.0, "USD"), 10.5))
check("C13", "the profit under a named tag only; a method the report cannot give is None",
      (tool.profit_in_report(of, "1 read: net income", "2020-12-31", "R21", "NetIncomeLoss")[0], tool.profit_in_report(of, "1 read: net income", "2020-12-31", "R21", "ProfitLoss"), tool.profit_in_report(of, "2 read: profit including minority owners", "2021-12-31", "R21")),
      (11.0, None, None))
check("C14", "the lease items of the row's report for its fiscal year end",
      sorted((row[0], row[1], row[4]) for row in tool.lease_items_of_a_row(INDEX, "2021-12-31", "R21", "USD")),
      sorted([("L_operating_lease_liability", "30.00", "OperatingLeaseLiability"), ("L_operating_lease_liability_current", "10.00", "OperatingLeaseLiabilityCurrent"), ("L_operating_lease_liability_noncurrent", "20.00", "OperatingLeaseLiabilityNoncurrent"),
              ("L_operating_lease_right_of_use_asset", "28.00", "OperatingLeaseRightOfUseAsset"), ("L_operating_lease_payments_due_undiscounted", "35.00", "LesseeOperatingLeaseLiabilityPaymentsDue")]))
check("C15", "no lease item where the report states none for the day, and none in another currency", (tool.lease_items_of_a_row(INDEX, "2020-12-31", "R20", "USD"), tool.lease_items_of_a_row(INDEX, "2021-12-31", "R21", "EUR")), ([], []))
rules = {row[0]: row for row in tool.first_reports_with_rule_tags(FACTS, REPORTS)}
check("C16", "the first annual report with the tags of a rule: leases and revenue in the report of 2021; a tag used only in a quarterly report does not count",
      (sorted(rules), rules["leases on the balance sheet"][1:3], rules["revenue from contracts with customers"][1], "ContractWithCustomerLiability" in rules["revenue from contracts with customers"][4]),
      (["leases on the balance sheet", "revenue from contracts with customers"], ("2021-12-31", "R21"), "2021-12-31", True))
many = {"us-gaap": {f"OperatingLeaseLiabilityPart{number}": {"units": {"USD": [date("2021-12-31", 1, F21, "R21")]}} for number in range(9)}}
check("C17", "at most MAX_TAGS_NAMED tags are named, and the rest are counted", tool.first_reports_with_rule_tags(many, {"R21": "2021-12-31"})[0][4].endswith(" and 3 more"), True)
pairs, leases, found_rules = tool.company_results(FACTS, [("2020-12-31", "R20", "USD", "1 read: net income"), ("2021-12-31", "R21", "USD", "1 read: net income"), ("2019-12-31", "", "USD", "")])
check("C18", "one company: the rows of both reports, a row without a report gives nothing, and each row begins with its fiscal year end and its report",
      (sorted({row[:2] for row in pairs}), sorted({row[:2] for row in leases}), len(found_rules)), ([("2020-12-31", "R20"), ("2021-12-31", "R21")], [("2021-12-31", "R21")], 2))
check("C19", "the patterns of the rules: a tag of the new credit-loss rule matches, the older tag with 'Losses' does not; the revenue pattern matches a contract liability",
      (bool(tool.RULES[3][2]["us-gaap"].search("AccountsReceivableAllowanceForCreditLoss")), bool(tool.RULES[3][2]["us-gaap"].search("FinancingReceivableAllowanceForCreditLosses")),
       bool(tool.RULES[1][2]["us-gaap"].search("ContractWithCustomerLiabilityCurrent")), bool(tool.RULES[1][2]["ifrs-full"].search("ContractLiabilities")), bool(tool.RULES[1][2]["ifrs-full"].search("Revenue"))),
      (True, False, True, True, False))

folder = Path(tempfile.mkdtemp(prefix="comparatives test "))
try:
    with zipfile.ZipFile(folder / "facts.zip", "w") as archive:
        archive.writestr("CIK0000000001.json", json.dumps({"cik": 1, "facts": FACTS}))
        archive.writestr("CIK0000000002.json", json.dumps({"cik": 2, "facts": FACTS}))
    with open(folder / "table.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "fiscal_year_end", "report", "currency", "C01_method"])
        writer.writerows([["1", "2020-12-31", "R20", "USD", "1 read: net income"], ["1", "2021-12-31", "R21", "USD", "1 read: net income"], ["3", "2021-12-31", "R9", "USD", "1 read: net income"]])
    arguments = ["--archive", str(folder / "facts.zip"), "--company-table", str(folder / "table.tsv"), "--out-folder", str(folder / "out")]
    saved = sys.stdout
    sys.stdout = io.StringIO()
    try:
        first, second = tool.main(arguments), tool.main(arguments)
    finally:
        sys.stdout = saved
    with gzip.open(folder / "out" / tool.PAIRS_NAME, "rt", encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    with gzip.open(folder / "out" / tool.LEASES_NAME, "rt", encoding="utf-8", newline="") as handle:
        leases_written = list(csv.DictReader(handle, delimiter="\t"))
    with open(folder / "out" / tool.RULES_NAME, encoding="utf-8", newline="") as handle:
        rules_written = list(csv.DictReader(handle, delimiter="\t"))
    record = json.loads((folder / "out" / tool.RECORD_NAME).read_text(encoding="utf-8"))
    check("C20", "the whole program: only companies with a row are read (company 2 of the archive is not, company 3 has no file), the columns are those of the program, the rows equal the function's, and a second run without --overwrite is refused",
          (first, second, sorted({row["company_number"] for row in written}), list(written[0]), len(written), len(leases_written), [row["rule"] for row in rules_written],
           record["counts"]["no file of tagged facts"], record["counts"]["companies read"], next(row["value_of_the_year_before_in_the_report"] for row in written if row["item"] == "C02" and row["fiscal_year_end"] == "2021-12-31")),
          (0, 2, ["1"], tool.PAIR_COLUMNS, len(pairs), len(leases), ["leases on the balance sheet", "revenue from contracts with customers"], 1, 2, "101.00"))
finally:
    shutil.rmtree(folder)

if plant:
    check("C99", "PLANTED: this test expects a wrong value on purpose", tool.days_between("2020-12-31", "2021-12-31"), 0)
failed = 0
for identifier, what, found, expected in sorted(results):
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)

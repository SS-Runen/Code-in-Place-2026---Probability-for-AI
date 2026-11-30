#!/usr/bin/env python3
"""Tests of `find_company_profit.py` on made-up company facts. Written by the AI (Claude Fable 5.2) on 2026-11-30, with the change of the program at the student's order of 21:42 (decision record, entry 461).
Each line: test id | what is tested | value found | value expected | pass or FAIL. The last line counts the tests and the failures. Exit code 1 if a test fails.
P09 runs the whole program on a made-up archive of three companies in a temporary folder, which is removed at the end. Nothing of the project's data is read and nothing is written into the project.
`--plant-error` turns the rule of the later year in a tie of `year_of_accrual` around inside this test only, to show that the tests see it; the run must then fail.
"""
import csv
import importlib.util
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("find_company_profit", TOOLS / "find_company_profit.py")
tool = importlib.util.module_from_spec(spec)
sys.modules["find_company_profit"] = tool
spec.loader.exec_module(tool)

if "--plant-error" in sys.argv:
    true_year = tool.year_of_accrual
    tool.year_of_accrual = lambda first_day, last_day: (true_year(first_day, last_day)[0] - (1 if first_day == "2018-07-02" else 0), true_year(first_day, last_day)[1])


def year(start: str, end: str, value, filed: str, report: str, form: str = "10-K") -> dict:
    return {"start": start, "end": end, "val": value, "accn": report, "form": form, "filed": filed}


def facts_of(tags: dict, taxonomy: str = "us-gaap") -> dict:
    return {taxonomy: {tag: {"units": units} for tag, units in tags.items()}}


results = []


def check(identifier: str, what: str, found, expected) -> None:
    results.append((identifier, what, found, expected))


check("P01", "year of accrual: a calendar year; a year from July to June lies with 184 days in the earlier year; a year of 52 weeks that ends in January lies in the year before; a tie (183 days in each of two years) goes to the later year",
      (tool.year_of_accrual("2020-01-01", "2020-12-31"), tool.year_of_accrual("2014-07-01", "2015-06-30"), tool.year_of_accrual("2009-02-01", "2010-01-29"), tool.year_of_accrual("2018-07-02", "2019-07-02")),
      ((2020, 366), (2014, 184), (2009, 334), (2019, 183)))
relations = tool.relations_of_periods({"2019-12-31": "2019-01-01", "2020-12-31": "2020-01-01", "2021-12-31": "2021-01-04", "2022-12-31": "2021-12-30", "2024-12-31": "2024-01-01"})
check("P02", "the fiscal year before: the period that ends on the day before this one begins (0 days between), or at most 7 days off (3 days between; 2 days shared: -2); none after a missing year; none for the first period",
      relations, {"2019-12-31": ("", "", 0), "2020-12-31": ("2019-12-31", 0, 0), "2021-12-31": ("2020-12-31", 3, 2), "2022-12-31": ("2021-12-31", -2, 2), "2024-12-31": ("", "", 0)})
twice = tool.relations_of_periods({"2015-05-30": "2014-06-01", "2015-05-31": "2014-06-01", "2016-05-31": "2015-06-01", "2015-12-31": "2015-01-01"})
check("P03", "one fiscal year under two end dates and a period that overlaps both: nothing is merged; the days shared are counted, and the fiscal year before of the next year is the period that ends the day before it begins",
      twice, {"2015-05-30": ("", "", 364), "2015-05-31": ("", "", 364), "2016-05-31": ("2015-05-31", 0, 214), "2015-12-31": ("", "", 214)})
check("P04", "of two periods within the tolerance the closer one is the fiscal year before; of two at the same distance the later", (tool.relations_of_periods({"2019-12-28": "2019-01-01", "2019-12-31": "2019-01-01", "2020-12-31": "2020-01-02"})["2020-12-31"][:2],
                                                                                                                    tool.relations_of_periods({"2019-12-29": "2019-01-01", "2019-12-31": "2019-01-01", "2020-12-31": "2019-12-31"})["2020-12-31"][:2]),
      (("2019-12-31", 1), ("2019-12-31", -1)))
FIRST = facts_of({"NetIncomeLoss": {"USD": [year("2020-01-01", "2020-12-31", 10, "2021-02-01", "R20"), year("2020-01-01", "2020-12-31", 11, "2022-02-01", "R21"), year("2021-01-01", "2021-12-31", 12, "2022-02-01", "R21"),
                                            year("2021-10-01", "2021-12-31", 3, "2022-02-01", "R21"), year("2021-01-01", "2021-12-31", 13, "2021-11-01", "Q", "10-Q")]}})
check("P05", "annual values: 350 to 380 days from an annual report, the value filed first, with the first day of the period and the report number", tool.annual_values(FIRST, "us-gaap", "NetIncomeLoss"),
      {"2020-12-31": (10.0, "USD", "2021-02-01", "10-K", "2020-01-01", "R20"), "2021-12-31": (12.0, "USD", "2022-02-01", "10-K", "2021-01-01", "R21")})
check("P06", "profit by year: the method, the first day of the period and the report stand beside the value", tool.profit_by_year(FIRST)["2020-12-31"], (10.0, "USD", "1 read: net income", "2021-02-01", "10-K", "2020-01-01", "R20"))
before_tax = "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
one_report = facts_of({before_tax: {"USD": [year("2020-01-01", "2020-12-31", 100, "2021-02-01", "R20")]}, "IncomeTaxExpenseBenefit": {"USD": [year("2020-01-01", "2020-12-31", 30, "2021-02-01", "R20")]}})
two_reports = facts_of({before_tax: {"USD": [year("2020-01-01", "2020-12-31", 100, "2021-02-01", "R20")]}, "IncomeTaxExpenseBenefit": {"USD": [year("2020-01-01", "2020-12-31", 30, "2022-02-01", "R21")]}})
other_start = facts_of({before_tax: {"USD": [year("2020-01-01", "2020-12-31", 100, "2021-02-01", "R20")]}, "IncomeTaxExpenseBenefit": {"USD": [year("2020-01-05", "2020-12-31", 30, "2021-02-01", "R20")]}})
check("P07", "a calculated profit is built from two facts of one report with the same first day, and not from two reports or two first days",
      (tool.profit_by_year(one_report), tool.profit_by_year(two_reports), tool.profit_by_year(other_start)), ({"2020-12-31": (70.0, "USD", "7 calculated: income before tax minus income tax", "2021-02-01", "10-K", "2020-01-01", "R20")}, {}, {}))
both = tool.profit_by_year(facts_of({"NetIncomeLoss": {"USD": [year("2014-06-01", "2015-05-30", 5, "2015-09-14", "R15"), year("2014-06-01", "2015-05-31", 5, "2015-09-14", "R15"), year("2015-01-01", "2015-12-31", 8, "2017-03-01", "R17")]}}))
check("P08", "fiscal year ends less than 350 days apart: every period that a filing states is kept, each under its own first and last day", {end: found[5] for end, found in both.items()}, {"2015-05-30": "2014-06-01", "2015-05-31": "2014-06-01", "2015-12-31": "2015-01-01"})
first_public = facts_of({"ProfitLoss": {"USD": [year("2020-01-01", "2020-12-31", 9, "2021-02-01", "R20")]}, "NetIncomeLoss": {"USD": [year("2020-01-01", "2020-12-31", 8, "2022-02-01", "R21"), year("2021-01-01", "2021-12-31", 12, "2022-02-01", "R21")]},
                         "IncomeLossFromContinuingOperations": {"USD": [year("2021-01-01", "2021-12-31", 14, "2022-02-01", "R21")]}})
check("P10", "the report is chosen first and the method second: the profit of 2020 is the figure of method 2 in the report filed first, not the figure of method 1 that a later report gives; within one report method 1 stands before method 6",
      {end: (found[0], found[2][:1], found[6]) for end, found in tool.profit_by_year(first_public).items()}, {"2020-12-31": (9.0, "2", "R20"), "2021-12-31": (12.0, "1", "R21")})
two_units = facts_of({"NetIncomeLoss": {"CAD": [year("2020-01-01", "2020-12-31", 13, "2021-02-01", "R20")], "USD": [year("2020-01-01", "2020-12-31", 10, "2021-02-01", "R20")]}})
check("P11", "a report that states one figure in two currencies: the first of the company's file is taken, and a table of facts by report keeps one fact for each report",
      (tool.profit_by_year(two_units)["2020-12-31"][:2], tool.annual_facts_by_report(two_units, "us-gaap", "NetIncomeLoss")), ((13.0, "CAD"), {"2020-12-31": {"R20": (13.0, "CAD", "2021-02-01", "10-K", "2020-01-01")}}))

folder = Path(tempfile.mkdtemp(prefix="test of find_company_profit "))
try:
    with zipfile.ZipFile(folder / "facts.zip", "w") as archive:
        archive.writestr("CIK0000000001.json", json.dumps({"facts": FIRST}))
        archive.writestr("CIK0000000002.json", json.dumps({"facts": FIRST}))
    header = "company_number\tlatest_name\tindustry_division\tfirst_quarter\tlast_quarter\n"
    (folder / "companies.tsv").write_text(header + "1\tONE\tmining\t2010Q1\t2020Q4\n2\tTWO\tmining\t2010Q1\t2020Q4\n3\tTHREE\tmining\t2010Q1\t2020Q4\n", encoding="utf-8")
    (folder / "left out.tsv").write_text("company_number\trule\n2\tR1 made up\n", encoding="utf-8")
    options = ["--archive", str(folder / "facts.zip"), "--company-list", str(folder / "companies.tsv"), "--left-out", str(folder / "left out.tsv"), "--out-folder", str(folder / "out")]
    saved, sys.stdout = sys.stdout, open(folder / "printed.txt", "w", encoding="utf-8")
    try:
        first, second = tool.main(options), tool.main(options)
    finally:
        sys.stdout.close()
        sys.stdout = saved
    with open(folder / "out" / "profit by company and year.tsv", encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle, delimiter="\t"))
    with open(folder / "out" / "companies and profit.tsv", encoding="utf-8", newline="") as handle:
        states = {row["company_number"]: row["state"] for row in csv.DictReader(handle, delimiter="\t")}
    check("P09", "the whole program: the columns of the table; a company of the list of companies left out gets no row in any table; a company without a file is listed; the period columns of a row; a second run without --overwrite is refused",
          (first, second, list(written[0]), sorted({row["company_number"] for row in written}), states, {key: written[1][key] for key in tool.YEAR_COLUMNS[7:]}),
          (0, 2, tool.YEAR_COLUMNS, ["1"], {"1": "profit found", "3": "no file of tagged facts"},
           {"period_start": "2021-01-01", "days_from_first_to_last_day": "364", "year_of_accrual": "2021", "days_in_the_year_of_accrual": "365", "report": "R21", "fiscal_year_before": "2020-12-31", "days_between_the_fiscal_year_before_and_this_period": "0", "days_shared_with_another_period": "0"}))
finally:
    shutil.rmtree(folder)

failed = 0
for identifier, what, found, expected in sorted(results):
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)

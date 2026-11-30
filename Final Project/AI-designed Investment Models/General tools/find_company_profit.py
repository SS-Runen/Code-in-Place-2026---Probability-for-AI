#!/usr/bin/env python3
"""Find each company's profit for each fiscal year in the SEC's file of all tagged company facts, by a cascade of methods.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's orders of 19:52 and 19:5x (decision record,
entries 189 and 190): the measures needed to calculate or read off a company's profit must be kept; a company whose
profit cannot be calculated from disclosed figures is removed from all data sets; profit for a period is the profit
after all deductions for the period.

Input: "Data downloads/SEC company facts/companyfacts.zip" (one JSON file per company with every tagged fact of all
its filings, from the statements and from the notes), read as a stream, one company at a time; nothing is unpacked.
Only companies of "Processed data/Company list/companies.tsv" are read.

What counts as a fiscal year's profit. A fact that covers 350 to 380 days, from an annual report (form 10-K, 20-F or
40-F and their amendments). For each fiscal year end the methods are tried in this order and the first that gives a
value is taken; the method is written beside the value:
  1 read: net income attributable to the company's owners (us-gaap NetIncomeLoss)
  2 read: profit including the share of minority owners (us-gaap ProfitLoss)
  3 read: profit under international standards (ifrs-full ProfitLossAttributableToOwnersOfParent, then ProfitLoss)
  4 read: net income available to common shareholders (us-gaap NetIncomeLossAvailableToCommonStockholdersBasic)
  5 read: the bottom line of an investment company (us-gaap NetIncreaseDecreaseInNetAssetsResultingFromOperations)
  6 read: income from continuing operations after tax (two tags), where no discontinued operations are reported
  7 calculated: income before income taxes minus income tax expense
  8 calculated: comprehensive income minus other comprehensive income
  9 calculated: basic earnings per share times the weighted average number of basic shares
Which report is read (changed on 2026-11-30; decision record, entry 461). Later filings repeat or restate earlier years. For each fiscal year end the annual
reports that state a figure of one of the methods are taken in the order in which they were filed, and the profit is read from the first of them in which the
cascade gives a value: the report is chosen first and the method second, so that the number is the one first made public. Until 2026-11-30 the method was chosen
first, and a figure of method 1 from a later report was taken before a figure of method 2 from the report that was filed first.

Second search, only for a company with no fiscal year's profit by the above (added at 20:1x on the same day, after
the first run showed 1,568 such companies with tagged facts). Read methods 1 to 5 are tried again on periods of any
length from one day to 380 days and on every form, and each period found is written with a kind:
  A  a period of 350 to 380 days in a form that is not an annual report (for example a registration statement)
  B  a period of another length in an annual report (for example a first fiscal year that began at the founding)
  C  a shorter period in another form (for example a quarter in form 10-Q)
A company with such periods gets the state "profit for other periods only".

Outputs, under "Processed data/Company profit": "profit by company and year.tsv", "profit for other periods.tsv"
and "companies and profit.tsv" (one row per company of the list: years found, methods used, and the state). Nothing
is replaced unless the person running the script passes --overwrite.

Changed on 2026-11-30 at the student's order of 21:42 (decision record, entry 461): "List profits under the year they were accrued", and for companies with
fiscal year ends less than 350 days apart "keep the filings as the source of truth and apply the same rule of listing profits or other financial information
under the date at which they were accrued or valid according to the filing contents."
  - Each profit is listed with the period in which it was accrued, as the filing states it: the columns period_start (the first day), fiscal_year_end (the last day)
    and days_from_first_to_last_day (the last day minus the first day, so 364 for a year of 365 days). The column year_of_accrual is the calendar year in which most
    days of the period lie, both days counted (of two years with the same number of days, the later), and days_in_the_year_of_accrual says how many of the period's days
    lie in that year: a fiscal year from July to June lies about half in each of two calendar years, and a reader can see that. The column report is the number of the
    annual report the value was read from (the SEC's accession number).
  - No period is merged or dropped: two fiscal year ends of one company that lie less than 350 days apart both stay, each under its own dates. Two columns let a reader
    see how they lie: fiscal_year_before is the fiscal year end of the company's listed period that this period follows (it ends at most BEFORE_TOLERANCE_DAYS days from the
    day before this period begins; empty if no listed period does), days_between_the_fiscal_year_before_and_this_period is 0 where this period begins on the day after,
    and days_shared_with_another_period is the largest number of days this period has in common with another listed period of the company (0 for periods that do not overlap).
    A reader that compares a fiscal year with the one before uses fiscal_year_before, never the calendar year of the fiscal year end.
  - A calculated profit (methods 7 to 9) is built only from two facts of one annual report with the same first day: two numbers of different reports are not combined.
  - A company of the list "Companies left out of the collection.tsv" (stage 6b) is not read and gets no row in any output table.
The first seven columns of "profit by company and year.tsv" are as before, so that an earlier reader of the table still reads it.

Run:  python -I -B find_company_profit.py [--overwrite] [--limit N]
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
COMPANY_LIST = PROJECT / "Processed data" / "Company list" / "companies.tsv"
OUT_FOLDER = PROJECT / "Processed data" / "Company profit"
LEFT_OUT = PROJECT / "Companies left out of the collection.tsv"   # the list of stage 6b; an absent file is an empty list
YEAR_COLUMNS = ["company_number", "fiscal_year_end", "profit", "unit", "method", "date_filed", "form", "period_start", "days_from_first_to_last_day", "year_of_accrual", "days_in_the_year_of_accrual", "report",
                "fiscal_year_before", "days_between_the_fiscal_year_before_and_this_period", "days_shared_with_another_period"]
BEFORE_TOLERANCE_DAYS = 7   # a period counts as following another if it begins at most this many days before or after the day after the other ends (a first day tagged a few days off, or a year of 52 or 53 weeks)
ANNUAL_FORMS = ("10-K", "10-K/A", "10-KT", "10-K405", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT/A")
MAX_MEMBER_BYTES = 400_000_000
READ_METHODS = (("1 read: net income", "us-gaap", ("NetIncomeLoss",)),
                ("2 read: profit including minority owners", "us-gaap", ("ProfitLoss",)),
                ("3 read: profit under international standards", "ifrs-full", ("ProfitLossAttributableToOwnersOfParent", "ProfitLoss")),
                ("4 read: net income available to common shareholders", "us-gaap", ("NetIncomeLossAvailableToCommonStockholdersBasic",)),
                ("5 read: bottom line of an investment company", "us-gaap", ("NetIncreaseDecreaseInNetAssetsResultingFromOperations",)),
                ("6 read: income from continuing operations", "us-gaap", ("IncomeLossFromContinuingOperations", "IncomeLossFromContinuingOperationsIncludingPortionAttributableToNoncontrollingInterest")))
BEFORE_TAX = ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
              "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
              "IncomeLossFromContinuingOperationsBeforeIncomeTaxesDomestic")
DISCONTINUED = ("IncomeLossFromDiscontinuedOperationsNetOfTax", "IncomeLossFromDiscontinuedOperationsNetOfTaxAttributableToReportingEntity")


def year_of_accrual(first_day: str, last_day: str) -> tuple[int, int]:
    """(the calendar year in which most days of the period lie, the number of the period's days in that year), the first and the last day both counted; of two years with the same number of days, the later. Pure."""
    first, last = dt.date.fromisoformat(first_day), dt.date.fromisoformat(last_day)
    best_year, best_days = last.year, -1
    for year in range(first.year, last.year + 1):
        days = (min(last, dt.date(year, 12, 31)) - max(first, dt.date(year, 1, 1))).days + 1
        if days >= best_days:
            best_year, best_days = year, days
    return best_year, best_days


def relations_of_periods(periods: dict[str, str]) -> dict[str, tuple[str, int | str, int]]:
    """For the periods {fiscal year end: first day} of one company, {fiscal year end: (the fiscal year before, the days between the two, the days shared)}. Pure.
    The fiscal year before: the fiscal year end of the listed period that ends before this period ends and whose last day lies at most BEFORE_TOLERANCE_DAYS days from the day before this period begins;
    of several, the one closest to that day, then the later; '' if there is none.
    The days between the two: 0 if this period begins on the day after the fiscal year before ends, n if n days lie between them, -n if they have n days in common; '' if there is no fiscal year before.
    The days shared: the largest number of days this period has in common with another listed period of the company, both ends counted; 0 if it overlaps none."""
    days = {end: (dt.date.fromisoformat(start), dt.date.fromisoformat(end)) for end, start in periods.items()}
    result: dict[str, tuple[str, int | str, int]] = {}
    for end, (first, last) in days.items():
        best: tuple[int, int, str] | None = None   # (distance from the day before the first day, minus the ordinal of the other end, the other end): the smallest is taken
        for other, (_other_first, other_last) in days.items():
            if other == end or other_last >= last:
                continue
            gap = (first - other_last).days - 1
            if abs(gap) <= BEFORE_TOLERANCE_DAYS and (best is None or (abs(gap), -other_last.toordinal()) < best[:2]):
                best = (abs(gap), -other_last.toordinal(), other)
        shared = max((((min(last, other_last) - max(first, other_first)).days + 1) for other, (other_first, other_last) in days.items() if other != end), default=0)
        result[end] = (best[2], (first - days[best[2]][1]).days - 1, max(shared, 0)) if best is not None else ("", "", max(shared, 0))
    return result


def annual_values(facts: dict, taxonomy: str, tag: str, unit_kind: str = "money") -> dict[str, tuple[float, str, str, str, str, str]]:
    """Return {fiscal year end: (value, unit, date filed, form, first day of the period, report number)} for one tag: facts that cover 350 to 380 days
    from an annual report; for each year end the value of the filing that was filed first."""
    entry = facts.get(taxonomy, {}).get(tag)
    if not entry:
        return {}
    found: dict[str, tuple[float, str, str, str, str, str]] = {}
    for unit, rows in entry.get("units", {}).items():
        is_per_share = "/" in unit
        is_shares = unit == "shares"
        if (unit_kind == "money" and (is_per_share or is_shares)) or (unit_kind == "per share" and not is_per_share) or (unit_kind == "shares" and not is_shares):
            continue
        for row in rows:
            if row.get("form") not in ANNUAL_FORMS or "start" not in row or "end" not in row or row.get("val") is None:
                continue
            try:
                days = (dt.date.fromisoformat(row["end"]) - dt.date.fromisoformat(row["start"])).days
            except ValueError:
                continue
            if not 350 <= days <= 380:
                continue
            previous = found.get(row["end"])
            if previous is None or row.get("filed", "9999") < previous[2]:
                found[row["end"]] = (float(row["val"]), unit, row.get("filed", ""), row["form"], row["start"], row.get("accn", ""))
    return found


def other_periods(facts: dict) -> dict[tuple[str, str], tuple[float, str, str, str, str, str]]:
    """Return {(start, end): (profit, unit, method, date filed, form, kind)} for periods of 1 to 380 days on any form, by read methods
    1 to 5; for each period the first method that has it, and within a method the value filed first. Kinds A, B, C: see the script's text."""
    result: dict[tuple[str, str], tuple[float, str, str, str, str, str]] = {}
    for method, taxonomy, tags in READ_METHODS[:5]:
        for tag in tags:
            found: dict[tuple[str, str], tuple[float, str, str, str, str, str]] = {}
            for unit, rows in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).items():
                if "/" in unit or unit == "shares":
                    continue
                for row in rows:
                    if "start" not in row or "end" not in row or row.get("val") is None:
                        continue
                    try:
                        days = (dt.date.fromisoformat(row["end"]) - dt.date.fromisoformat(row["start"])).days
                    except ValueError:
                        continue
                    if not 1 <= days <= 380:
                        continue
                    is_annual_form = row.get("form") in ANNUAL_FORMS
                    if 350 <= days and is_annual_form:
                        continue
                    kind = "A" if days >= 350 else ("B" if is_annual_form else "C")
                    key = (row["start"], row["end"])
                    previous = found.get(key)
                    if previous is None or row.get("filed", "9999") < previous[3]:
                        found[key] = (float(row["val"]), unit, method, row.get("filed", ""), row.get("form", ""), kind)
            for key, value in found.items():
                result.setdefault(key, value)
    return result


def annual_facts_by_report(facts: dict, taxonomy: str, tag: str, unit_kind: str = "money") -> dict[str, dict[str, tuple[float, str, str, str, str]]]:
    """{fiscal year end: {report number: (value, unit, date filed, form, first day of the period)}} for one tag: facts that cover 350 to 380 days from an annual report.
    Of several facts of one report for one fiscal year end (two units, or two first days) the first in the company's file is kept. Pure."""
    found: dict[str, dict[str, tuple[float, str, str, str, str]]] = {}
    for unit, rows in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).items():
        is_per_share = "/" in unit
        is_shares = unit == "shares"
        if (unit_kind == "money" and (is_per_share or is_shares)) or (unit_kind == "per share" and not is_per_share) or (unit_kind == "shares" and not is_shares):
            continue
        for row in rows:
            if row.get("form") not in ANNUAL_FORMS or "start" not in row or "end" not in row or row.get("val") is None:
                continue
            try:
                days = (dt.date.fromisoformat(row["end"]) - dt.date.fromisoformat(row["start"])).days
            except ValueError:
                continue
            if 350 <= days <= 380:
                found.setdefault(row["end"], {}).setdefault(row.get("accn", ""), (float(row["val"]), unit, row.get("filed", ""), row["form"], row["start"]))
    return found


def profit_by_year(facts: dict) -> dict[str, tuple[float, str, str, str, str, str, str]]:
    """Return {fiscal year end: (profit, unit, method, date filed, form, first day of the period, report number)}. Pure.
    The report is chosen first and the method second (since 2026-11-30): for each fiscal year end the annual reports that state a figure of one of the methods are taken in the order in which they were filed
    (date filed, then report number), and the profit is read from the first report in which a method of the cascade gives a value; within that report the methods are tried in their order.
    So the number is the one first made public, and the method says what it is. A calculated profit (methods 7 to 9) is built only from two facts of that one report that begin on the same day."""
    cache: dict[tuple[str, str, str], dict] = {}

    def of(taxonomy: str, tag: str, unit_kind: str = "money") -> dict[str, dict[str, tuple[float, str, str, str, str]]]:
        key = (taxonomy, tag, unit_kind)
        if key not in cache:
            cache[key] = annual_facts_by_report(facts, taxonomy, tag, unit_kind)
        return cache[key]

    discontinued_years: set[str] = set()
    for tag in DISCONTINUED:
        discontinued_years |= {year_end for year_end, value in annual_values(facts, "us-gaap", tag).items() if value[0] != 0}
    sources = [("us-gaap" if taxonomy == "us-gaap" else taxonomy, tag, "money") for _method, taxonomy, tags in READ_METHODS for tag in tags] + [("us-gaap", tag, "money") for tag in BEFORE_TAX] \
        + [("us-gaap", "ComprehensiveIncomeNetOfTax", "money"), ("us-gaap", "EarningsPerShareBasic", "per share")]
    filed_of: dict[str, dict[str, str]] = {}   # fiscal year end -> {report: date filed}, over every fact that can begin a method
    for taxonomy, tag, unit_kind in sources:
        for year_end, by_report in of(taxonomy, tag, unit_kind).items():
            for report, found in by_report.items():
                filed_of.setdefault(year_end, {}).setdefault(report, found[2] or "9999")

    def from_report(year_end: str, report: str) -> tuple[float, str, str, str, str, str, str] | None:
        fact = lambda taxonomy, tag, unit_kind="money": of(taxonomy, tag, unit_kind).get(year_end, {}).get(report)
        for method, taxonomy, tags in READ_METHODS:
            if method.startswith("6") and year_end in discontinued_years:
                continue
            for tag in tags:
                found = fact(taxonomy, tag)
                if found is not None:
                    return (found[0], found[1], method, found[2], found[3], found[4], report)
        tax = fact("us-gaap", "IncomeTaxExpenseBenefit")
        for tag in BEFORE_TAX:
            before = fact("us-gaap", tag)
            if before is not None and tax is not None and tax[1] == before[1] and tax[4] == before[4]:
                return (before[0] - tax[0], before[1], "7 calculated: income before tax minus income tax", before[2], before[3], before[4], report)
        comprehensive, other = fact("us-gaap", "ComprehensiveIncomeNetOfTax"), fact("us-gaap", "OtherComprehensiveIncomeLossNetOfTax")
        if comprehensive is not None and other is not None and other[1] == comprehensive[1] and other[4] == comprehensive[4]:
            return (comprehensive[0] - other[0], comprehensive[1], "8 calculated: comprehensive income minus other comprehensive income", comprehensive[2], comprehensive[3], comprehensive[4], report)
        per_share, shares = fact("us-gaap", "EarningsPerShareBasic", "per share"), fact("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", "shares")
        if per_share is not None and shares is not None and shares[4] == per_share[4]:
            return (per_share[0] * shares[0], per_share[1].split("/")[0], "9 calculated: earnings per share times average shares", per_share[2], per_share[3], per_share[4], report)
        return None

    result: dict[str, tuple[float, str, str, str, str, str, str]] = {}
    for year_end, reports in filed_of.items():
        for report in sorted(reports, key=lambda number: (reports[number], number)):
            found = from_report(year_end, report)
            if found is not None:
                result[year_end] = found
                break
    return result


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the script decides this")
    parser.add_argument("--limit", type=int, default=0, help="read at most this many companies (for a trial); 0 = all")
    parser.add_argument("--archive", default=str(ARCHIVE), help="another path only in tests")
    parser.add_argument("--company-list", default=str(COMPANY_LIST), help="another path only in tests")
    parser.add_argument("--left-out", default=str(LEFT_OUT), help="the list of companies left out (stage 6b); another path only in tests")
    parser.add_argument("--out-folder", default=str(OUT_FOLDER), help="another path only in tests")
    arguments = parser.parse_args(argv)
    archive_path, company_list, left_out_file, out_folder = Path(arguments.archive), Path(arguments.company_list), Path(arguments.left_out), Path(arguments.out_folder)
    by_year_file = out_folder / "profit by company and year.tsv"
    by_company_file = out_folder / "companies and profit.tsv"
    other_file = out_folder / "profit for other periods.tsv"
    if (by_year_file.exists() or by_company_file.exists() or other_file.exists()) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    left_out: set[str] = set()
    if left_out_file.is_file():
        with open(left_out_file, newline="", encoding="utf-8") as handle:
            left_out = {row["company_number"] for row in csv.DictReader(handle, delimiter="\t")}
    companies: dict[str, dict] = {}
    in_the_list_and_left_out = 0
    with open(company_list, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["company_number"] in left_out:
                in_the_list_and_left_out += 1
                continue
            companies[row["company_number"]] = row
    archive = zipfile.ZipFile(archive_path)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    out_folder.mkdir(parents=True, exist_ok=True)
    counts = {"companies in the list, without those left out": len(companies), "companies of the list that were passed over because they are left out": in_the_list_and_left_out, "no file of tagged facts": 0, "file of tagged facts but no profit for any period": 0, "profit for other periods only": 0, "profit found for at least one fiscal year": 0}
    counts_of_periods = {"fiscal years": 0, "fiscal years with a fiscal year before among the listed periods": 0, "of those, fiscal years that begin on the day after the fiscal year before ends": 0, "fiscal years that share days with another listed period of the company": 0,
                         "fiscal years whose year of accrual is not the calendar year of the fiscal year end": 0}
    kind_counts = {"A": 0, "B": 0, "C": 0}
    companies_by_kind = {"A": 0, "B": 0, "C": 0}
    method_years: dict[str, int] = {}
    done = 0
    with open(by_year_file, "w", encoding="utf-8", newline="") as year_handle, open(by_company_file, "w", encoding="utf-8", newline="") as company_handle, open(other_file, "w", encoding="utf-8", newline="") as other_handle:
        other_writer = csv.writer(other_handle, delimiter="\t", lineterminator="\n")
        other_writer.writerow(["company_number", "period_start", "period_end", "days", "profit", "unit", "method", "date_filed", "form", "kind"])
        year_writer = csv.writer(year_handle, delimiter="\t", lineterminator="\n")
        company_writer = csv.writer(company_handle, delimiter="\t", lineterminator="\n")
        year_writer.writerow(YEAR_COLUMNS)
        company_writer.writerow(["company_number", "latest_name", "industry_division", "first_quarter", "last_quarter", "state", "fiscal_years_with_profit",
                                 "first_fiscal_year_end", "last_fiscal_year_end", "methods_used", "tags_in_the_file", "other_periods_with_profit", "kinds_of_other_periods"])
        for company in sorted(companies, key=int):
            if arguments.limit and done >= arguments.limit:
                break
            done += 1
            row = companies[company]
            member = members.get(company)
            if member is None:
                counts["no file of tagged facts"] += 1
                company_writer.writerow([company, row["latest_name"], row["industry_division"], row["first_quarter"], row["last_quarter"], "no file of tagged facts", 0, "", "", "", 0, 0, ""])
                continue
            if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
                raise ValueError(f"{member} is larger than the limit")
            facts = json.loads(archive.read(member)).get("facts", {})
            profits = profit_by_year(facts)
            tags = sum(len(group) for group in facts.values())
            if not profits:
                periods = other_periods(facts)
                kinds = sorted({value[5] for value in periods.values()})
                for (start, end) in sorted(periods):
                    value, unit, method, filed, form, kind = periods[(start, end)]
                    kind_counts[kind] += 1
                    days = (dt.date.fromisoformat(end) - dt.date.fromisoformat(start)).days
                    other_writer.writerow([company, start, end, days, f"{value:.2f}", unit, method, filed, form, kind])
                for kind in kinds:
                    companies_by_kind[kind] += 1
                state = "profit for other periods only" if periods else "tagged facts but no profit for any period"
                counts["profit for other periods only" if periods else "file of tagged facts but no profit for any period"] += 1
                company_writer.writerow([company, row["latest_name"], row["industry_division"], row["first_quarter"], row["last_quarter"], state, 0, "", "", "", tags, len(periods), "; ".join(kinds)])
                continue
            counts["profit found for at least one fiscal year"] += 1
            methods = sorted({value[2] for value in profits.values()})
            relations = relations_of_periods({year_end: value[5] for year_end, value in profits.items()})
            for year_end in sorted(profits):
                value, unit, method, filed, form, start, report = profits[year_end]
                method_years[method] = method_years.get(method, 0) + 1
                counts_of_periods["fiscal years"] += 1
                accrual_year, accrual_days = year_of_accrual(start, year_end)
                counts_of_periods["fiscal years with a fiscal year before among the listed periods"] += relations[year_end][0] != ""
                counts_of_periods["of those, fiscal years that begin on the day after the fiscal year before ends"] += relations[year_end][1] == 0
                counts_of_periods["fiscal years that share days with another listed period of the company"] += relations[year_end][2] > 0
                counts_of_periods["fiscal years whose year of accrual is not the calendar year of the fiscal year end"] += accrual_year != int(year_end[:4])
                year_writer.writerow([company, year_end, f"{value:.2f}", unit, method, filed, form, start, (dt.date.fromisoformat(year_end) - dt.date.fromisoformat(start)).days, accrual_year, accrual_days, report, *relations[year_end]])
            company_writer.writerow([company, row["latest_name"], row["industry_division"], row["first_quarter"], row["last_quarter"], "profit found", len(profits),
                                     min(profits), max(profits), "; ".join(methods), tags, 0, ""])
    record = {"what": "profit per company and fiscal year by a cascade of methods; see the script's text", "counts": counts, "periods": counts_of_periods, "fiscal years by method": method_years, "other periods by kind": kind_counts, "companies with other periods of each kind": companies_by_kind,
              "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (archive_path, company_list) + ((left_out_file,) if left_out_file.is_file() else ())],
              "code_sha256": sha256_of(Path(__file__)), "written": dt.datetime.now().isoformat(timespec="seconds"), "companies_read": done}
    with open(out_folder / "record.json", "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    for label, count in counts.items():
        print(f"count | {label} | {count}")
    for label, count in counts_of_periods.items():
        print(f"periods | {label} | {count}")
    for method in sorted(method_years):
        print(f"fiscal years | {method} | {method_years[method]}")
    for kind in sorted(kind_counts):
        print(f"other periods | kind {kind} | periods {kind_counts[kind]} | companies {companies_by_kind[kind]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

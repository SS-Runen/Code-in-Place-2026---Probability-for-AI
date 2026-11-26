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
Where a fiscal year end has several values of one tag (later filings repeat or restate earlier years), the value of
the filing that was filed first is taken, so that the number is the one first made public.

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


def annual_values(facts: dict, taxonomy: str, tag: str, unit_kind: str = "money") -> dict[str, tuple[float, str, str, str]]:
    """Return {fiscal year end: (value, unit, date filed, form)} for one tag: facts that cover 350 to 380 days from an annual report;
    for each year end the value of the filing that was filed first."""
    entry = facts.get(taxonomy, {}).get(tag)
    if not entry:
        return {}
    found: dict[str, tuple[float, str, str, str]] = {}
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
                found[row["end"]] = (float(row["val"]), unit, row.get("filed", ""), row["form"])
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


def profit_by_year(facts: dict) -> dict[str, tuple[float, str, str, str, str]]:
    """Return {fiscal year end: (profit, unit, method, date filed, form)} by the cascade of methods of this script."""
    result: dict[str, tuple[float, str, str, str, str]] = {}

    def take(method: str, values: dict[str, tuple[float, str, str, str]]) -> None:
        for year_end, (value, unit, filed, form) in values.items():
            if year_end not in result:
                result[year_end] = (value, unit, method, filed, form)

    discontinued_years: set[str] = set()
    for tag in DISCONTINUED:
        discontinued_years |= {year_end for year_end, value in annual_values(facts, "us-gaap", tag).items() if value[0] != 0}
    for method, taxonomy, tags in READ_METHODS:
        for tag in tags:
            values = annual_values(facts, taxonomy, tag)
            if method.startswith("6"):
                values = {year_end: value for year_end, value in values.items() if year_end not in discontinued_years}
            take(method, values)
    tax = annual_values(facts, "us-gaap", "IncomeTaxExpenseBenefit")
    for tag in BEFORE_TAX:
        before = annual_values(facts, "us-gaap", tag)
        take("7 calculated: income before tax minus income tax", {year_end: (value[0] - tax[year_end][0], value[1], max(value[2], tax[year_end][2]), value[3])
                                                                 for year_end, value in before.items() if year_end in tax and tax[year_end][1] == value[1]})
    comprehensive = annual_values(facts, "us-gaap", "ComprehensiveIncomeNetOfTax")
    other = annual_values(facts, "us-gaap", "OtherComprehensiveIncomeLossNetOfTax")
    take("8 calculated: comprehensive income minus other comprehensive income", {year_end: (value[0] - other[year_end][0], value[1], max(value[2], other[year_end][2]), value[3])
                                                                              for year_end, value in comprehensive.items() if year_end in other and other[year_end][1] == value[1]})
    per_share = annual_values(facts, "us-gaap", "EarningsPerShareBasic", "per share")
    shares = annual_values(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", "shares")
    take("9 calculated: earnings per share times average shares", {year_end: (value[0] * shares[year_end][0], value[1].split("/")[0], max(value[2], shares[year_end][2]), value[3])
                                                                 for year_end, value in per_share.items() if year_end in shares})
    return result


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the script decides this")
    parser.add_argument("--limit", type=int, default=0, help="read at most this many companies (for a trial); 0 = all")
    arguments = parser.parse_args()
    by_year_file = OUT_FOLDER / "profit by company and year.tsv"
    by_company_file = OUT_FOLDER / "companies and profit.tsv"
    other_file = OUT_FOLDER / "profit for other periods.tsv"
    if (by_year_file.exists() or by_company_file.exists() or other_file.exists()) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    companies: dict[str, dict] = {}
    with open(COMPANY_LIST, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            companies[row["company_number"]] = row
    archive = zipfile.ZipFile(ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    OUT_FOLDER.mkdir(parents=True, exist_ok=True)
    counts = {"companies in the list": len(companies), "no file of tagged facts": 0, "file of tagged facts but no profit for any period": 0, "profit for other periods only": 0, "profit found for at least one fiscal year": 0}
    kind_counts = {"A": 0, "B": 0, "C": 0}
    companies_by_kind = {"A": 0, "B": 0, "C": 0}
    method_years: dict[str, int] = {}
    done = 0
    with open(by_year_file, "w", encoding="utf-8", newline="") as year_handle, open(by_company_file, "w", encoding="utf-8", newline="") as company_handle, open(other_file, "w", encoding="utf-8", newline="") as other_handle:
        other_writer = csv.writer(other_handle, delimiter="\t", lineterminator="\n")
        other_writer.writerow(["company_number", "period_start", "period_end", "days", "profit", "unit", "method", "date_filed", "form", "kind"])
        year_writer = csv.writer(year_handle, delimiter="\t", lineterminator="\n")
        company_writer = csv.writer(company_handle, delimiter="\t", lineterminator="\n")
        year_writer.writerow(["company_number", "fiscal_year_end", "profit", "unit", "method", "date_filed", "form"])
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
            for year_end in sorted(profits):
                value, unit, method, filed, form = profits[year_end]
                method_years[method] = method_years.get(method, 0) + 1
                year_writer.writerow([company, year_end, f"{value:.2f}", unit, method, filed, form])
            company_writer.writerow([company, row["latest_name"], row["industry_division"], row["first_quarter"], row["last_quarter"], "profit found", len(profits),
                                     min(profits), max(profits), "; ".join(methods), tags, 0, ""])
    record = {"what": "profit per company and fiscal year by a cascade of methods; see the script's text", "counts": counts, "fiscal years by method": method_years, "other periods by kind": kind_counts, "companies with other periods of each kind": companies_by_kind,
              "inputs": [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for path in (ARCHIVE, COMPANY_LIST)],
              "code_sha256": sha256_of(Path(__file__)), "written": dt.datetime.now().isoformat(timespec="seconds"), "companies_read": done}
    with open(OUT_FOLDER / "record.json", "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    for label, count in counts.items():
        print(f"count | {label} | {count}")
    for method in sorted(method_years):
        print(f"fiscal years | {method} | {method_years[method]}")
    for kind in sorted(kind_counts):
        print(f"other periods | kind {kind} | periods {kind_counts[kind]} | companies {companies_by_kind[kind]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""What one annual report states about two years, the lease items of each report, and the first fiscal year in which a company uses the tags of an accounting rule
(stage 16 of `Data collection pipeline.md`, its first step), from the SEC's file of all tagged company facts.

Written by the AI (Claude Fable 5.2) on 2026-12-02 at the student's authorization of 16:37:43 that day (decision record, entry 533): "I authorize you to extend or update the pipeline to include sections or
modules for resolving all currently known non-material changes so that companies or businesses and economic information values reflect changes to the underlying measured idea or concept."
Every rule below is the AI's and is written out so that it can be judged; the student has not ruled on them. This program changes no table of the earlier stages.

Why. A row of `Processed data/Tables of measures/company measures by fiscal year.tsv` holds the figures of one fiscal year as its own annual report first made them public. The row before it was read from
ANOTHER report. Between the two reports the company may have restated the earlier year, switched a tag, changed its reporting currency, changed its accounting standards, or applied a new accounting rule to
both years. A change taken across two reports then mixes a change of the business with a change of the reporting. An annual report states the year before beside its own year (the comparative column), by the
rules, the tags and the currency of that one report. So the change from the year before TAKEN INSIDE ONE REPORT is free of restatements, of switches of tags and of currency, and of every rule that the company
applied to both columns. It is not free of a rule that the company applied to the new year only (see `Data collection pipeline.md`, section 20, for what cannot be reconciled).

Input: `Data downloads/SEC company facts/companyfacts.zip` (one JSON file per company), read one company at a time, never unpacked;
       `Processed data/Tables of measures/company measures by fiscal year.tsv` (the rows: company, fiscal year end, the row's report, its currency, the method of its profit).
       Only the companies with a row are read; only the report that the row names is read for it.

What is written, under `Processed data/Non-material changes/`:
  `values of each report for its own year and the year before.tsv.gz`: one row per company, fiscal year end and item for which the row's report states a value of its own year.
      value_in_the_report: the item for the row's fiscal year end as the row's report states it, by the rules of `find_item_values.py` (values_from_report, the equity corrected from the report's own balance
        sheet, the liabilities calculated, the split of a bank approximated) and, for the profit (C01), by the method that the row's profit names (`find_company_profit.py`). It is read again here, from the
        row's report alone: where the company table holds a value that stage 6 read from another filing, converted from another currency, or took from a later report, this column differs from the table or is absent.
      fiscal_year_end_before: the latest fiscal year end of the company that lies DAYS_BEFORE[0] to DAYS_BEFORE[1] days before the row's and for which the same report states a value.
      value_of_the_year_before_in_the_report: the same item for that day or for the year that ends on it, read from the SAME report by the SAME rules; empty where the report states none.
      tag and tag_of_the_year_before: the tags behind the two values (for a calculated value, the tags it was made from). same_tag says whether they are equal; a pair with two tags is not one measurement.
      period_start and period_start_of_the_year_before: the first days of the two periods, for a value of a year.
  `lease items of each report.tsv.gz`: one row per company, fiscal year end and lease item (LEASE_ITEMS) that the row's report states for the row's fiscal year end, in the row's currency: the operating lease
      liability and its current and non-current parts, the right-of-use asset of operating leases, the lease liabilities and right-of-use assets under international standards, the payments of lease liabilities
      that international standards put among the financing cash flows, and the undiscounted payments due under operating leases. `resolve_non_material_changes.py` takes them out of liabilities, assets and
      cash from operations (the lease rule of 2019).
  `first fiscal year with the tags of an accounting rule.tsv`: one row per company and rule of RULES whose tags the company uses in an annual report: the fiscal year end of the first annual report (by the
      day it was filed) that uses one of them, the number of that report, and up to MAX_TAGS_NAMED of the tags. The tags of RULES are the AI's choice from its memory of the tag lists; they were not read at
      a source. Whether they mark the rule is checked against the years in which they first appear (`Data collection pipeline.md`, section 20.5).
  `record of the comparatives.json`: counts, the hashes of the inputs and of this program.
Nothing is replaced unless --overwrite is passed.
Bounds: one company's facts are in memory at a time (a member above MAX_MEMBER_BYTES stops the run); the rows of the company table that are kept are five short texts per row (at most MAX_TABLE_ROWS rows); rows are written as they are found.
Run:  python -I -B "General tools/comparatives_from_reports.py" [--overwrite] [--limit N]        Output: labels and data only.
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
import re
import sys
import time
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
COMPANY_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
OUT_FOLDER = PROJECT / "Processed data" / "Non-material changes"
PAIRS_NAME = "values of each report for its own year and the year before.tsv.gz"
LEASES_NAME = "lease items of each report.tsv.gz"
RULES_NAME = "first fiscal year with the tags of an accounting rule.tsv"
RECORD_NAME = "record of the comparatives.json"
MAX_MEMBER_BYTES = 400_000_000
MAX_TABLE_ROWS = 2_000_000
DAYS_BEFORE = (300, 430)   # the fiscal year end before lies this many days before the row's: a year, with room for a year of 52 or 53 weeks and for a fiscal year that was moved by a month or two
MAX_TAGS_NAMED = 6
PAIR_COLUMNS = ["company_number", "fiscal_year_end", "report", "item", "value_in_the_report", "unit", "tag", "method", "period_start",
                "fiscal_year_end_before", "value_of_the_year_before_in_the_report", "tag_of_the_year_before", "method_of_the_year_before", "period_start_of_the_year_before", "same_tag"]
LEASE_COLUMNS = ["company_number", "fiscal_year_end", "report", "item", "value", "unit", "taxonomy", "tag"]
RULE_COLUMNS = ["company_number", "rule", "fiscal_year_end_of_the_first_annual_report_with_its_tags", "report", "date_filed", "tags_in_that_report"]


def load(name: str):
    """Another program of this folder as a module, so that its rules are used here unchanged."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


ITEMS = load("find_item_values")
PROFIT = ITEMS.PROFIT

# The lease items: (item, what it is, period, tags in their order). Each is read like an item of `find_item_values.py`: the first tag with a value for the fiscal year end in the row's report, in the row's currency.
LEASE_ITEMS = (
    ("L_operating_lease_liability", "operating lease liability, the total (U.S. standards, reports from 2019)", "date", ("OperatingLeaseLiability",)),
    ("L_operating_lease_liability_current", "operating lease liability, the part due within a year", "date", ("OperatingLeaseLiabilityCurrent",)),
    ("L_operating_lease_liability_noncurrent", "operating lease liability, the part due after a year", "date", ("OperatingLeaseLiabilityNoncurrent",)),
    ("L_operating_lease_right_of_use_asset", "right-of-use asset of operating leases (U.S. standards)", "date", ("OperatingLeaseRightOfUseAsset",)),
    ("L_lease_liabilities_international", "lease liabilities, the total (international standards; from 2019 every lease)", "date", ("LeaseLiabilities",)),
    ("L_lease_liabilities_international_current", "lease liabilities due within a year (international standards)", "date", ("CurrentLeaseLiabilities",)),
    ("L_lease_liabilities_international_noncurrent", "lease liabilities due after a year (international standards)", "date", ("NoncurrentLeaseLiabilities",)),
    ("L_right_of_use_assets_international", "right-of-use assets (international standards)", "date", ("RightofuseAssets", "RightofuseAssetsThatDoNotMeetDefinitionOfInvestmentProperty")),
    ("L_payments_of_lease_liabilities_in_financing_international", "payments of lease liabilities shown among the financing cash flows (international standards)", "year", ("PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities",)),
    ("L_operating_lease_payments_due_undiscounted", "payments due under operating leases, the undiscounted total of the note (U.S. standards, reports from 2019)", "date", ("LesseeOperatingLeaseLiabilityPaymentsDue",)),
)
LEASE_TAGS = tuple(tag for _item, _what, _kind, tags in LEASE_ITEMS for tag in tags)

# The accounting rules whose first use is looked for: (name, what changed in the numbers, {taxonomy: pattern of the tags that only a report under the rule uses}).
# The patterns are the AI's, from its memory of the tag lists of the two taxonomies (not read at a source for this work).
RULES = (
    ("leases on the balance sheet", "operating leases stand on the balance sheet as a liability and an asset (U.S. rule ASC 842, international rule IFRS 16; first fiscal years 2019)",
     {"us-gaap": re.compile(r"^OperatingLease(Liability|RightOfUseAsset)"), "ifrs-full": re.compile(r"^(LeaseLiabilities|CurrentLeaseLiabilities|NoncurrentLeaseLiabilities|RightofuseAssets)")}),
    ("revenue from contracts with customers", "when and how much revenue is recognized (U.S. rule ASC 606, international rule IFRS 15; first fiscal years 2018)",
     {"us-gaap": re.compile(r"ContractWithCustomer|^RevenueRemainingPerformanceObligation"), "ifrs-full": re.compile(r"^(RevenueFromContractsWithCustomers|(Current|Noncurrent)?Contract(Liabilities|Assets))$")}),
    ("equity investments at fair value through profit", "changes in the fair value of equity investments go through net income (U.S. rule ASU 2016-01; first fiscal years 2018)",
     {"us-gaap": re.compile(r"^EquitySecuritiesFvNi")}),
    ("expected credit losses", "loss allowances are the losses expected over the life of a loan or receivable (U.S. rule ASU 2016-13; first fiscal years 2020 to 2023)",
     {"us-gaap": re.compile(r"AllowanceForCreditLoss(?!es)|^OffBalanceSheetCreditLossLiability")}),
    ("financial instruments, international", "classes and loss allowances of financial assets (international rule IFRS 9; first fiscal years 2018)",
     {"ifrs-full": re.compile(r"^FinancialAssetsAtAmortisedCost|MandatorilyMeasuredAtFairValue|^FinancialAssetsMeasuredAtFairValueThroughOtherComprehensiveIncome")}),
    ("insurance contracts, international", "insurance revenue and liabilities are measured anew (international rule IFRS 17; first fiscal years 2023)",
     {"ifrs-full": re.compile(r"^Insurance(Revenue|ServiceExpense|ServiceResult)$")}),
    ("long-duration insurance contracts", "liabilities of long-duration insurance contracts are measured anew (U.S. rule ASU 2018-12; first fiscal years 2023)",
     {"us-gaap": re.compile(r"^MarketRiskBenefit")}),
)


def days_between(earlier: str, later: str) -> int | None:
    """The days from one day to another (ISO dates); None if one of them is not a date. Pure."""
    try:
        return (dt.date.fromisoformat(later) - dt.date.fromisoformat(earlier)).days
    except ValueError:
        return None


def year_end_before(index: dict, end: str, report: str, days: tuple[int, int] = DAYS_BEFORE) -> str:
    """The latest fiscal year end before `end` for which the report states a value of a tag of the index, among the days that lie days[0] to days[1] days before `end`; '' if there is none. Pure.
    index: {tag: {fiscal year end: {report: [found value, ...]}}} as `find_item_values.facts_by_report` gives it."""
    candidates = set()
    for by_end in index.values():
        for day, by_report in by_end.items():
            if day < end and report in by_report:
                gap = days_between(day, end)
                if gap is not None and days[0] <= gap <= days[1]:
                    candidates.add(day)
    return max(candidates, default="")


def report_values(index: dict, plan: dict, end: str, report: str, currency: str | None) -> dict[str, tuple[tuple, str, str]]:
    """{item: (found value, method, note)}: every item of one fiscal year end as ONE annual report states it, by the rules of stage 6 for a row's own report: the equity corrected from the
    report's own balance sheet, the liabilities calculated, the split of a bank approximated. Nothing is read from another filing and nothing is converted. Pure."""
    values, _equity_read_first = ITEMS.with_the_equity_corrected(index, end, report, ITEMS.values_from_report(index, plan, end, report, currency))
    return ITEMS.with_the_split_approximated(report, ITEMS.with_liabilities_calculated(index, end, report, values))


def profit_in_report(of, method: str, year_end: str, report: str, tag: str = "") -> tuple[float, str, str, str] | None:
    """(profit, unit, tag or tags, first day of the period) of one fiscal year end as one annual report states it by ONE method of `find_company_profit.py` (its number is the first character of `method`);
    None if the report does not state it by that method. tag: read only this tag (for the year before: the tag of the row's own year). Pure, given `of`.
    of(taxonomy, tag, unit kind) -> {fiscal year end: {report: (value, unit, date filed, form, first day)}} as `find_company_profit.annual_facts_by_report` gives it."""
    fact = lambda taxonomy, name, unit_kind="money": of(taxonomy, name, unit_kind).get(year_end, {}).get(report)
    number = method[:1]
    for read_method, taxonomy, tags in PROFIT.READ_METHODS:
        if read_method[:1] != number:
            continue
        for name in tags:
            if tag and name != tag:
                continue
            found = fact(taxonomy, name)
            if found is not None:
                return found[0], found[1], name, found[4]
        return None
    if number == "7":
        tax = fact("us-gaap", "IncomeTaxExpenseBenefit")
        for name in PROFIT.BEFORE_TAX:
            if tag and tag != f"{name} minus IncomeTaxExpenseBenefit":
                continue
            before = fact("us-gaap", name)
            if before is not None and tax is not None and tax[1] == before[1] and tax[4] == before[4]:
                return before[0] - tax[0], before[1], f"{name} minus IncomeTaxExpenseBenefit", before[4]
        return None
    if number == "8":
        comprehensive, other = fact("us-gaap", "ComprehensiveIncomeNetOfTax"), fact("us-gaap", "OtherComprehensiveIncomeLossNetOfTax")
        if comprehensive is not None and other is not None and other[1] == comprehensive[1] and other[4] == comprehensive[4]:
            return comprehensive[0] - other[0], comprehensive[1], "ComprehensiveIncomeNetOfTax minus OtherComprehensiveIncomeLossNetOfTax", comprehensive[4]
        return None
    if number == "9":
        per_share, shares = fact("us-gaap", "EarningsPerShareBasic", "per share"), fact("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", "shares")
        if per_share is not None and shares is not None and shares[4] == per_share[4]:
            return per_share[0] * shares[0], per_share[1].split("/")[0], "EarningsPerShareBasic times WeightedAverageNumberOfSharesOutstandingBasic", per_share[4]
    return None


def pairs_of_a_row(index: dict, plan: dict, of, end: str, report: str, currency: str | None, profit_method: str) -> tuple[str, list[tuple]]:
    """(the fiscal year end before as the report states it or '', the rows of PAIR_COLUMNS from the column item on) for one row of the company table. Pure, given `of`.
    A value of the year before is kept only in the unit of the row's value. For the profit the year before is read under the tag of the row's own year, so that one tag stands behind both."""
    before = year_end_before(index, end, report)
    now = report_values(index, plan, end, report, currency)
    then = report_values(index, plan, before, report, currency) if before else {}
    rows = []
    profit = profit_in_report(of, profit_method, end, report) if profit_method else None
    if profit is not None and (currency is None or profit[1] == currency):
        earlier = profit_in_report(of, profit_method, before, report, profit[2]) if before else None
        if earlier is not None and earlier[1] != profit[1]:
            earlier = None
        rows.append(("C01", f"{profit[0]:.2f}", profit[1], profit[2], profit_method, profit[3], before if earlier is not None else "",
                     f"{earlier[0]:.2f}" if earlier is not None else "", earlier[2] if earlier is not None else "", profit_method if earlier is not None else "", earlier[3] if earlier is not None else "",
                     "yes" if earlier is not None else ""))
    for item in sorted(now):
        found, method, _note = now[item]
        earlier = then.get(item)
        if earlier is not None and earlier[0][1] != found[1]:
            earlier = None
        rows.append((item, f"{found[0]:.2f}", found[1], found[5], method, found[7], before if earlier is not None else "",
                     f"{earlier[0][0]:.2f}" if earlier is not None else "", earlier[0][5] if earlier is not None else "", earlier[1] if earlier is not None else "", earlier[0][7] if earlier is not None else "",
                     ("yes" if earlier[0][5] == found[5] else "no") if earlier is not None else ""))
    return before, rows


def lease_items_of_a_row(index: dict, end: str, report: str, currency: str | None) -> list[tuple]:
    """The rows of LEASE_COLUMNS from the column item on: each lease item that the report states for the fiscal year end, the first tag of the item with a value, in the row's currency
    (any currency where the row has none). Pure."""
    rows = []
    for item, _what, kind, tags in LEASE_ITEMS:
        for tag in tags:
            found = next((found for found in index.get(tag, {}).get(end, {}).get(report, ()) if found[8] == kind and ITEMS.unit_fits(found[1], "money") and (currency is None or found[1] == currency)), None)
            if found is not None:
                rows.append((item, f"{found[0]:.2f}", found[1], found[4], tag))
                break
    return rows


def first_reports_with_rule_tags(facts: dict, end_of_report: dict[str, str]) -> list[tuple]:
    """The rows of RULE_COLUMNS from the column rule on: for each rule of RULES whose tags an annual report of the company uses, the annual report filed first that uses one (the day filed, then the
    report number), with the fiscal year end of that report and up to MAX_TAGS_NAMED of the tags it uses. A report without a fiscal year end in `end_of_report` is not counted. Pure."""
    rows = []
    for rule, _what, patterns in RULES:
        by_report: dict[str, tuple[str, set[str]]] = {}
        for taxonomy, pattern in patterns.items():
            for tag, body in facts.get(taxonomy, {}).items():
                if not pattern.search(tag):
                    continue
                for unit_rows in body.get("units", {}).values():
                    for row in unit_rows:
                        report = row.get("accn", "")
                        if row.get("form") in ITEMS.ANNUAL_FORMS and report in end_of_report and row.get("val") is not None:
                            filed, tags = by_report.get(report, ("9999", set()))
                            tags.add(tag)
                            by_report[report] = (min(filed, row.get("filed") or "9999"), tags)
        if by_report:
            report = min(by_report, key=lambda number: (by_report[number][0], number))
            filed, tags = by_report[report]
            rows.append((rule, end_of_report[report], report, "" if filed == "9999" else filed, ", ".join(sorted(tags)[:MAX_TAGS_NAMED]) + (f" and {len(tags) - MAX_TAGS_NAMED} more" if len(tags) > MAX_TAGS_NAMED else "")))
    return rows


def company_results(facts: dict, table_rows: list[tuple[str, str, str, str]]) -> tuple[list[tuple], list[tuple], list[tuple]]:
    """Everything this program writes for one company. Pure. table_rows: (fiscal year end, report, currency or '', method of the profit or '') for each of its rows of the company table.
    Returns (pair rows, lease rows, rule rows), each without the company number; pair and lease rows begin with the fiscal year end and the report."""
    year_ends, end_of_report = ITEMS.fiscal_year_ends(facts)
    plan = ITEMS.tag_plan(facts, {})   # no totals of commitments: a commitment is stated for the years after its date, and its total of the year before is not a comparative of the same kind
    index = ITEMS.facts_by_report(facts, list(dict.fromkeys(plan["tags"] + list(LEASE_TAGS))), year_ends)
    cache: dict[tuple[str, str, str], dict] = {}

    def of(taxonomy: str, tag: str, unit_kind: str = "money") -> dict:
        key = (taxonomy, tag, unit_kind)
        if key not in cache:
            cache[key] = PROFIT.annual_facts_by_report(facts, taxonomy, tag, unit_kind)
        return cache[key]

    pairs, leases = [], []
    for end, report, currency, profit_method in table_rows:
        if not report:
            continue
        _before, rows = pairs_of_a_row(index, plan, of, end, report, currency or None, profit_method)
        pairs.extend((end, report) + row for row in rows)
        leases.extend((end, report) + row for row in lease_items_of_a_row(index, end, report, currency or None))
    return pairs, leases, first_reports_with_rule_tags(facts, end_of_report)


def rows_of_the_company_table(path: Path) -> dict[str, list[tuple[str, str, str, str]]]:
    """{company number: [(fiscal year end, report, currency, method of the profit), ...]} from the company table; at most MAX_TABLE_ROWS rows."""
    result: dict[str, list[tuple[str, str, str, str]]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
            if number > MAX_TABLE_ROWS:
                raise ValueError(f"{path.name} has more than MAX_TABLE_ROWS rows")
            result.setdefault(row["company_number"], []).append((row["fiscal_year_end"], row["report"], row["currency"], row["C01_method"]))
    return result


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def packed_writer(stack, path: Path):
    """A writer of tab-separated rows into a gzip file whose bytes do not depend on the time of writing (mtime 0, no file name inside). `stack` is a contextlib.ExitStack that closes it."""
    raw = stack.enter_context(open(path, "wb"))
    packed = stack.enter_context(gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0))
    return csv.writer(stack.enter_context(io.TextIOWrapper(packed, encoding="utf-8", newline="")), delimiter="\t", lineterminator="\n")


def main(argv: list[str] | None = None) -> int:
    import contextlib
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the program decides this")
    parser.add_argument("--limit", type=int, default=0, help="read at most this many companies (for a trial); 0 = all")
    parser.add_argument("--archive", default=str(ARCHIVE), help="another path only in tests")
    parser.add_argument("--company-table", default=str(COMPANY_TABLE), help="another path only in tests")
    parser.add_argument("--out-folder", default=str(OUT_FOLDER), help="another path only in tests")
    arguments = parser.parse_args(argv)
    out, archive_path, table_path = Path(arguments.out_folder), Path(arguments.archive), Path(arguments.company_table)
    outputs = [out / name for name in (PAIRS_NAME, LEASES_NAME, RULES_NAME, RECORD_NAME)]
    if any(path.exists() for path in outputs) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    table = rows_of_the_company_table(table_path)
    companies = sorted(table, key=int)
    archive = zipfile.ZipFile(archive_path)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    out.mkdir(parents=True, exist_ok=True)
    counts = {"companies with a row of the company table": len(companies), "companies read": 0, "no file of tagged facts": 0, "rows of the company table read": 0, "rows whose report states a fiscal year end before": 0,
              "pairs written (a value of the row's own year)": 0, "pairs with a value of the year before": 0, "pairs with a value of the year before under another tag": 0, "lease items written": 0, "rules found (company and rule)": 0}
    by_item: dict[str, list[int]] = {}
    by_rule: dict[str, dict[str, int]] = {}
    by_lease: dict[str, int] = {}
    with contextlib.ExitStack() as stack:
        pair_writer, lease_writer = packed_writer(stack, outputs[0]), packed_writer(stack, outputs[1])
        rule_writer = csv.writer(stack.enter_context(open(outputs[2], "w", encoding="utf-8", newline="")), delimiter="\t", lineterminator="\n")
        pair_writer.writerow(PAIR_COLUMNS)
        lease_writer.writerow(LEASE_COLUMNS)
        rule_writer.writerow(RULE_COLUMNS)
        for company in companies:
            if arguments.limit and counts["companies read"] >= arguments.limit:
                break
            counts["companies read"] += 1
            member = members.get(company)
            if member is None:
                counts["no file of tagged facts"] += 1
                continue
            if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
                raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
            facts = json.loads(archive.read(member)).get("facts", {})
            pairs, leases, rules = company_results(facts, table[company])
            del facts
            counts["rows of the company table read"] += len(table[company])
            counts["rows whose report states a fiscal year end before"] += len({(row[0], row[1]) for row in pairs if row[8]})
            for row in pairs:
                pair_writer.writerow((company,) + row)
                tally = by_item.setdefault(row[2], [0, 0, 0])
                tally[0] += 1
                tally[1] += bool(row[9])
                tally[2] += row[13] == "no"
            counts["pairs written (a value of the row's own year)"] += len(pairs)
            counts["pairs with a value of the year before"] += sum(bool(row[9]) for row in pairs)
            counts["pairs with a value of the year before under another tag"] += sum(row[13] == "no" for row in pairs)
            for row in leases:
                lease_writer.writerow((company,) + row)
                by_lease[row[2]] = by_lease.get(row[2], 0) + 1
            counts["lease items written"] += len(leases)
            for row in rules:
                rule_writer.writerow((company,) + row)
                years = by_rule.setdefault(row[0], {})
                years[row[1][:4]] = years.get(row[1][:4], 0) + 1
            counts["rules found (company and rule)"] += len(rules)
    record = {"what": "what each row's own annual report states for its year and the year before, the lease items of each report, and the first annual report with the tags of an accounting rule; see the program's text",
              "days_before": list(DAYS_BEFORE), "counts": counts,
              "pairs by item (values of the row's own year, with a value of the year before, of these under another tag)": dict(sorted(by_item.items())),
              "lease items (rows)": dict(sorted(by_lease.items())),
              "companies by rule and by the calendar year of the fiscal year end of the first annual report with its tags (both sides of the master split together; a count of files, not of outcomes)": {rule: dict(sorted(years.items())) for rule, years in sorted(by_rule.items())},
              "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (archive_path, table_path)], "code_sha256": sha256_of(Path(__file__)), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    outputs[3].write_text(json.dumps(record, indent=1), encoding="utf-8")
    for label, count in counts.items():
        print(f"count | {label} | {count}")
    for item, (own, before, other_tag) in sorted(by_item.items()):
        print(f"item | {item} | values of the row's own year {own} | with a value of the year before {before} | of these under another tag {other_tag}")
    for item, count in sorted(by_lease.items()):
        print(f"lease item | {item} | rows {count}")
    for rule, years in sorted(by_rule.items()):
        print(f"rule | {rule} | companies {sum(years.values())} | by year of the first annual report with its tags | " + ", ".join(f"{year}: {count}" for year, count in sorted(years.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())

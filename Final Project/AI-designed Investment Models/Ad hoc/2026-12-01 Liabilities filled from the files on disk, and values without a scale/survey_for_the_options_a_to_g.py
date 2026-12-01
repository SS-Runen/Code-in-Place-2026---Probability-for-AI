#!/usr/bin/env python3
"""Survey, before any rule is written, of what the files on disk hold for the options A to G of the note on the answers of 14.16 (the folder `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing,
and the report-text companies/`, section 4): which rows each option concerns, and which tags the rows' reports hold at the rows' dates.

Written by the AI (Claude Opus 5.5) on 2026-12-01 for the student's order of the afternoon (decision record, entry 479): "Perform as much data fills as you can given data on disk. Attempt all options to fill in
liability information using a synthesis of options A to G except parts where new downloads that require token consumption or consumption of finite API call 'slots' is required."
Reads `Processed data/Tables of measures/company measures by fiscal year.tsv` (the table in force) and, for the companies concerned, their files in `Data downloads/SEC company facts/companyfacts.zip`
(one company at a time, never unpacked; no request). Writes nothing but its output.

Groups of rows (by the columns H03, C17, C18 and C02 of the table):
  A  total and non-current liabilities, no current;        B, C, E, F  total only (B: whether the row's report tags a current section; C: those that do; E: all other companies; F: banks, other finance, insurers);
  D  total and current, no non-current (the total is smaller than current liabilities);   G  no total assets (first fiscal year of the company in the table, or a later one).
What is looked up for a row in its report (the report named in the column report), for the fiscal year end of the row (a fact at that date, of an annual or any other form):
  the current-section tags (us-gaap AssetsCurrent, LiabilitiesCurrent; ifrs-full CurrentAssets, CurrentLiabilities) at any date and at the row's date; the same tags at the row's date in any other filing;
  for F, the tags of TAGS_F at the row's date in the row's report (a tag is counted once per row); for D, total assets less equity against current liabilities.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
MAX_MEMBER_BYTES = 400_000_000
CURRENT_ASSETS = ("AssetsCurrent", "CurrentAssets")
CURRENT_LIABILITIES = ("LiabilitiesCurrent", "CurrentLiabilities")
NONCURRENT_LIABILITIES = ("LiabilitiesNoncurrent", "NoncurrentLiabilities")
# tags whose presence at the row's date is counted for option F, and for the rows of option C that tag current assets only (parts of current liabilities)
TAGS_F = re.compile(r"^(?:Deposits|DepositsFromCustomers|DepositsFromBanks|TimeDeposits|InterestBearingDepositLiabilities|NoninterestBearingDepositLiabilities|TimeDepositMaturit\w*|TimeDeposits\w*Maturit\w*|"
                    r"ShortTermBorrowings|OtherShortTermBorrowings|CommercialPaper|FederalFundsPurchased\w*|SecuritiesSoldUnderAgreementsToRepurchase\w*|OtherBorrowings|"
                    r"LongTermDebt|LongTermDebtCurrent|LongTermDebtNoncurrent|DebtCurrent|LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths|AdvancesFromFederalHomeLoanBanks|FederalHomeLoanBankAdvances\w*|"
                    r"OtherLiabilities|AccruedLiabilitiesAndOtherLiabilities|InterestPayableCurrentAndNoncurrent|AccountsPayableAndAccruedLiabilitiesCurrentAndNoncurrent|"
                    r"UnearnedPremiums|LiabilityForUnpaidClaimsAndClaimsAdjustmentExpense\w*|LiabilityForFuturePolicyBenefits\w*|PolicyholderFunds|PolicyholderContractDeposits|SeparateAccountsLiability|"
                    r"AccountsPayableCurrent|AccruedLiabilitiesCurrent|AccountsPayableAndAccruedLiabilitiesCurrent|EmployeeRelatedLiabilitiesCurrent|TaxesPayableCurrent|OtherLiabilitiesCurrent|ShortTermBorrowings|"
                    r"FinancialLiabilitiesAtAmortisedCost|BorrowingsCurrent|BorrowingsNoncurrent|Borrowings)$")


def number(text: str) -> float | None:
    try:
        return float(text) if text.strip() else None
    except ValueError:
        return None


def group_of(row: dict) -> str:
    """The group of the program's text for a row of the company table. Pure."""
    h03, c17, c18 = (row[column].strip() != "" for column in ("H03_total_liabilities", "C17_current_liabilities", "C18_noncurrent_liabilities"))
    if h03 and c18 and not c17:
        return "A total and non-current, no current"
    if h03 and not c17 and not c18:
        return "total only"
    if h03 and c17 and not c18:
        return "D total and current, no non-current"
    if c17 and not h03 and not c18:
        return "current only"
    if not h03 and not c17 and not c18:
        return "none of the three"
    if c18 and not h03 and not c17:
        return "non-current only"
    return "all three"


def kind_group(kind: str) -> str:
    return kind if kind in ("banks and lenders", "other finance", "insurers", "no code") else "all other companies"


def main() -> int:
    rows_by_company: dict[str, list[dict]] = defaultdict(list)
    counts = Counter()
    first_year: dict[str, str] = {}
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            group = group_of(row)
            counts[("rows by group", group, "")] += 1
            company = row["company_number"]
            if company not in first_year or row["fiscal_year_end"] < first_year[company]:
                first_year[company] = row["fiscal_year_end"]
            keep = {key: row[key] for key in ("company_number", "fiscal_year_end", "report", "kind", "industry_division", "C02_total_assets", "C03_equity", "H03_total_liabilities", "C17_current_liabilities", "C18_noncurrent_liabilities", "C01_net_income", "values_calculated")}
            keep["group"] = group
            rows_by_company[company].append(keep)
    # G: rows without total assets, by first year or later and by the year of the fiscal year end
    for company, rows in rows_by_company.items():
        for row in rows:
            if row["C02_total_assets"].strip() == "":
                place = "the company's first fiscal year in the table" if row["fiscal_year_end"] == first_year[company] else "a later fiscal year"
                counts[("G rows without total assets", place, row["fiscal_year_end"][:4])] += 1
                counts[("G rows without total assets", place, "with a profit" if row["C01_net_income"].strip() else "without a profit")] += 1
    # D: from the table alone
    for rows in rows_by_company.values():
        for row in rows:
            if row["group"] != "D total and current, no non-current":
                continue
            assets, equity, total, current = (number(row[column]) for column in ("C02_total_assets", "C03_equity", "H03_total_liabilities", "C17_current_liabilities"))
            if assets is None or equity is None:
                counts[("D", "total assets or equity missing", "")] += 1
            elif assets - equity >= current - 0.5:
                counts[("D", "total assets less equity is at least current liabilities", "")] += 1
            else:
                counts[("D", "total assets less equity is below current liabilities too", "")] += 1
            counts[("D", "total liabilities as tagged against current liabilities, share", f"{(total / current if current else 0):.1f}"[:3])] += 1
    archive = zipfile.ZipFile(ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    wanted_groups = {"total only", "A total and non-current, no current", "D total and current, no non-current", "current only"}
    tags_by_kind: dict[str, Counter] = defaultdict(Counter)
    rows_by_kind = Counter()
    for company, rows in sorted(rows_by_company.items(), key=lambda item: int(item[0])):
        rows = [row for row in rows if row["group"] in wanted_groups]
        if not rows:
            continue
        name = members.get(company)
        if name is None or archive.getinfo(name).file_size > MAX_MEMBER_BYTES:
            counts[("rows without a file of tagged facts read", "", "")] += len(rows)
            continue
        with archive.open(name) as member:
            facts = json.load(member).get("facts", {})
        # index: tag -> list of (accession, end, form, unit, has start)
        index: dict[str, list[tuple]] = {}
        for taxonomy, by_tag in facts.items():
            for tag, body in by_tag.items():
                if tag in CURRENT_ASSETS + CURRENT_LIABILITIES + NONCURRENT_LIABILITIES or TAGS_F.match(tag):
                    for unit, unit_rows in body.get("units", {}).items():
                        for fact in unit_rows:
                            index.setdefault(tag, []).append((fact.get("accn", ""), fact.get("end", ""), fact.get("form", ""), unit, "start" in fact))
        for row in rows:
            report, end, kind = row["report"], row["fiscal_year_end"], kind_group(row["kind"])
            at_date_in_report = {tag for tag, facts_of_tag in index.items() for accn, fact_end, _form, _unit, has_start in facts_of_tag if accn == report and fact_end == end and not has_start}
            in_report_any_date = {tag for tag, facts_of_tag in index.items() for accn, _end, _form, _unit, _has_start in facts_of_tag if accn == report}
            elsewhere_at_date = {tag for tag, facts_of_tag in index.items() for accn, fact_end, _form, _unit, has_start in facts_of_tag if accn != report and fact_end == end and not has_start}
            group = row["group"]
            if group == "total only":
                section = "tags a current section" if in_report_any_date & set(CURRENT_ASSETS + CURRENT_LIABILITIES) else "tags no current section"
                counts[("B and C total only", kind, section)] += 1
                if section == "tags a current section":
                    if in_report_any_date & set(CURRENT_LIABILITIES):
                        where = ("current liabilities at the row's date in the row's report" if at_date_in_report & set(CURRENT_LIABILITIES) else
                                 "current liabilities in the row's report at another date only; at the row's date in another filing" if elsewhere_at_date & set(CURRENT_LIABILITIES) else
                                 "current liabilities in the row's report at another date only; at the row's date in no filing")
                        counts[("C current liabilities tagged", where, "")] += 1
                    else:
                        parts = sorted(tag for tag in at_date_in_report if tag.endswith("Current") and tag not in CURRENT_ASSETS)
                        counts[("C current assets only", "with a part of current liabilities at the row's date" if parts else "with no part of current liabilities at the row's date", "")] += 1
                        counts[("C current assets only", "current liabilities at the row's date in another filing" if elsewhere_at_date & set(CURRENT_LIABILITIES) else "current liabilities at the row's date in no other filing", "")] += 1
                if kind in ("banks and lenders", "other finance", "insurers"):
                    rows_by_kind[kind] += 1
                    for tag in at_date_in_report:
                        if TAGS_F.match(tag):
                            tags_by_kind[kind][tag] += 1
                else:
                    counts[("E total only, not a bank or insurer", kind, row["industry_division"] or "(no division)")] += 1
            elif group == "A total and non-current, no current":
                counts[("A", "current liabilities tagged at the row's date in another filing" if elsewhere_at_date & set(CURRENT_LIABILITIES) else "no current liabilities at the row's date anywhere", "")] += 1
            elif group == "current only":
                counts[("current only", "non-current liabilities at the row's date in the report" if at_date_in_report & set(NONCURRENT_LIABILITIES) else "no non-current liabilities at the row's date in the report", "")] += 1
            elif group == "D total and current, no non-current":
                counts[("D", "non-current liabilities tagged at the row's date in the report" if at_date_in_report & set(NONCURRENT_LIABILITIES) else "no non-current liabilities tagged at the row's date in the report", "")] += 1
    for key, count in sorted(counts.items()):
        print(" | ".join(part for part in key if part != "") + f" | {count}")
    for kind, tags in sorted(tags_by_kind.items()):
        print(f"F rows with total only | {kind} | rows {rows_by_kind[kind]}")
        for tag, count in tags.most_common():
            print(f"F rows with the tag at the row's date in the row's report | {kind} | {tag} | {count} | share {count / rows_by_kind[kind]:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

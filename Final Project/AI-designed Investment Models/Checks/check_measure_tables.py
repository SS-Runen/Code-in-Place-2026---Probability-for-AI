#!/usr/bin/env python3
"""Checks the item values (stage 6) and the tables of measures (stage 14) against the tables and files they were built from. Written by the AI (Claude Fable 5.2) on 2026-11-27.

It loads neither `General tools/find_item_values.py` nor `General tools/build_measure_tables.py`: every number is counted or worked out here anew.
  K01 to K04  counts: rows of the item values against their record; every covered company stands in exactly one of the two company tables; the companies of the text table are the covered companies whose data path is the report text
  K05         for a keyed sample of rows of the company table (about one in 256): C13 to C16 worked out anew from the profit table and the item values
  K06         one company and year against the AI's memory of the printed annual report (Apple, fiscal year 2023, in millions of dollars): an anchor from outside the files, marked as memory
  K07         for a keyed sample of rows of the price table: P02 over 12 months worked out anew from the provider's file
  K08         no row of the price table lies outside the months 2009-12 to 2025-11
  K09         three values of the economy table against the downloaded files (BEA, BIS)
  K10         three values of the IMF's series in the economy table against the IMF's files, read with patterns of text and not with the project's reader (added 2026-11-30)
  K11         no row of the IMF's column of E01 lies after the year that the IMF's file names as the economy's latest actual year (later years are projections), and the column has every covered economy (40 until the coverage was widened on 2026-11-30, 64 since)
  K12         the debt measures in columns: a source and a frequency keep their own column (added 2026-11-30)
  K13         whose prices a file holds (added 2026-11-30 for the student's rule of entry 446: only a company's own row counts): for every pair of company and symbol of the pairs table, worked out here anew from the first provider's list of symbols and the key
              whether the file is the company's own; no pair that is not may have a row in the price table or a month in the pairs table, and the mark that the builder wrote for the pair must say the same
  K14         the nine pairs that held another holder's prices on 2026-11-30 (`Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`): none has a row in the price table.
              How many of the nine stand in the pairs table is printed and not required: a pair stands there only while its price file is on disk, and the student may delete such a file (changed on 2026-11-30, after the student said so; decision record, entry 448)
  K15 to K20  (added 2026-11-30 for the student's orders of 21:42; decision record, entry 461) the rules of stage 4, 6 and 14 since then, counted here anew from the tables:
              K15  every fiscal year end of the item values is read from one annual report (the cover-page count aside), and holds money values in one unit only
              K16  no fiscal year end that stage 6 left out has a row in the company table, and none has a value in the item values; how many were left out is printed
              K17  no row of the item values holds total assets below zero, equity above total assets, or physical assets (a net tag) above total assets, by more than half a unit of the currency
              K18  no covered company holds money values (profit or items) in more than one currency over its fiscal years
              K19  for the keyed sample of K05: the year of accrual and its days, counted day by day from the first and the last day of the period, and the fiscal year before, searched anew among the company's periods of the profit table
              K20  a covered company that stands in neither company table has had every one of its fiscal year ends left out by stage 6 (K02 states how many such companies there are)
              K05 now also asks that both values of a measure were read from one report, as the builder does since 2026-11-30.
  K21 to K23  (added 2026-12-01 for the student's answers of 07:22; decision record, entry 465) the rules of stage 6 and 6b since then, counted here anew from the tables:
              K15 and K05 changed with them: a value whose note says that stage 6 read it from another filing (an item that the row's report lacks) is no value of a second report of the row; it counts as a value of the row's report.
              K21  the values read from another filing: none names the row's own report; none of a year begins on a day on which no period of the row begins (the profit's period or a year value of the row's report)
              K22  the fiscal year ends whose equity was corrected from the balance sheet of the same report: in the item values their equity is total assets less total liabilities, to half a unit of the currency
              K23  no value of a covered company is set aside in another unit than its row's currency, and no money value of the item values stands in a unit that is no currency (a company with either leaves under rule R2, R4 or R5)
  K23 to K26  (changed and added 2026-12-01 by Claude Opus 5.5 for the student's answers of 12:47; decision record, entry 474) a value that cannot be converted leaves, flagged, and its company stays:
              K23  every value that stage 6 set aside is named in the column values_not_convertible of its row of the company table, and no money value of the item values stands in a unit that is no currency
              K24  for a keyed sample of rows, the levels in U.S. dollars of profit, total assets and total liabilities worked out anew from the BIS's files of rates by the month, read here by a parser of this check
                   and not by `General tools/exchange_rates.py` (a value at a date: the end-of-month rate nearest to the fiscal year end; a value of a period: the average rates of its months weighted by days)
              K25  the liabilities that stage 6 calculated equal their formula in the item values: current plus non-current; total assets less total equity (where no non-controlling interest was taken out);
                   total less current liabilities
              K26  no row of the list of companies left out names a rule that no longer takes a company out (R2, R4, R5), and no listed company has a row in the company table
  K25, K27, K28 (changed and added 2026-12-01 by Claude Opus 5.5 for the student's order of the afternoon; decision record, entry 479: options A, B, D and F of the AI's note on the answers of 14.16):
              K25  also: current liabilities calculated as the total less non-current liabilities (option A); a total that took the place of a tagged total smaller than current liabilities (option D) is
                   checked as every total from total assets less equity
              K27  the approximated split of a balance sheet without a current section (option F; items B04 and B05 since 2026-12-01 at 21:07, entry 491, until then C17_approximation and C18_approximation),
                   worked out anew from its parts in the item values: deposits less time deposits, plus time deposits due
                   within a year, plus the larger of short-term borrowings and the sum of their tagged kinds, plus debt due within a year; the rest of total liabilities is the non-current part; no such split beside a C17 or C18
              K28  every report named by a value of the item values has its current section in stage 6's table, and every row of the company table whose report has one shows it
              K30  (added 2026-12-01, entry 484) every row with values placed from report text (column values_read_from_report_text): its tie holds by exactly one scale (the row's profit or total assets against the
                   reading's printed net income or total assets), every value read is the chosen printed number times a scale, and every value worked out is its formula; K05 leaves such rows to K30.
                   Since 2026-12-01 at 21:10 (entry 491) a row may instead be explained by the column of its own year (a fiscal year ending in April to December), in which the balance sheet must balance
              K31  (added 2026-12-01, entry 493) C19, current liabilities from the lines of the balance sheet: every value is its row's value in the result table of
                   `current_liabilities_from_balance_sheet_lines.py` (same report, kind in C19_how); a value of the kind of the balance sheet's own total is that line's value, and one of the kind
                   "all liability lines marked current" is the value of the line of total liabilities, both read anew from the kept lines; every value of the result table for a row's own report is placed
              K29  (added 2026-12-01, entry 480, after the AI found that the approximated split of the run of 16:08 took the date filed and the form of a value read from another filing) every value that
                   names a report and is not marked as read from another filing carries one and the same date filed and form for that report
  K18 restated  (2026-12-01 by Claude Opus 5.5, for the student's answers of 12:47; decision record, entries 474 and 476) a company whose money values stand in more than one currency stays when every value can be converted:
              no covered company with money values (profit or items) in more than one currency over its fiscal years has a value that stage 6 set aside, or a money value in a currency other than the U.S. dollar
              for whose date (the end-of-month rate nearest to the fiscal year end) or period (every month's average rate) the BIS's files, read by this check's parser, hold no rate. Fiscal year ends left out by stage 6 do not count.
              The check's parser takes the euro from the euro area (XM), a currency from the area whose code is the currency's first two letters (AU for AUD, CA for CAD), else a month in which all its areas state the same rate.
`--plant-error K05` makes the recounted value of that id wrong, to show that the check can fail. Output: one labelled line per id. Exit code 1 if a check fails.
"""
import csv
import datetime as dt
import gzip
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
TABLES = PROJECT / "Processed data" / "Tables of measures"
ITEMS = PROJECT / "Processed data" / "Company item values"
DOWNLOADS = PROJECT / "Data downloads"


def table(path: Path, delimiter: str = "\t"):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter=delimiter)


def keyed(text: str, prefix: str) -> bool:
    return hashlib.sha256(text.encode("utf-8")).hexdigest().startswith(prefix)


def number(text: str):
    return float(text) if text != "" else None


def close(first, second, tolerance: float = 5e-7) -> bool:
    return (first is None and second is None) or (first is not None and second is not None and abs(first - second) <= tolerance * max(1.0, abs(first), abs(second)) + 0.006)


covered = {row["company_number"]: row for row in table(PROJECT / "Processed data" / "Collection coverage" / "companies.tsv") if row["covered"] == "yes"}
wide = list(table(TABLES / "company measures by fiscal year.tsv"))
text_companies = {row["company_number"] for row in table(TABLES / "company measures from report text.tsv")}
wide_companies = {row["company_number"] for row in wide}
sample = {(row["company_number"], row["fiscal_year_end"]): row for row in wide if keyed(row["company_number"] + " " + row["fiscal_year_end"], "00") and not row.get("values_read_from_report_text")}   # a row with values placed from report text is K30's (2026-12-01, entry 484)
found: dict[tuple, dict] = defaultdict(dict)
item_rows = 0
reports_of: dict[tuple, set] = defaultdict(set)        # (company, fiscal year end) -> the reports its values were read from, the cover-page count aside
money_units_of: dict[tuple, set] = defaultdict(set)    # (company, fiscal year end) -> the units of its money values
currencies_of: dict[str, set] = defaultdict(set)       # company -> the currencies of its money values and profits
balance: dict[tuple, dict] = defaultdict(dict)         # (company, fiscal year end) -> {C02, C03, C12, H03, C17, C18 and, since 2026-12-01 (entry 479), the parts and items of the approximated split: (value, unit, tag, method)}
BANK_PARTS = ("B_deposits", "B_time_deposits", "B_time_deposits_due_within_a_year", "B_short_term_borrowings", "B_repurchase_agreements_and_federal_funds", "B_repurchase_agreements", "B_federal_funds_purchased", "B_other_short_term_borrowings", "B_debt_due_within_a_year")
BALANCE_ITEMS = ("C02", "C03", "C12", "H03", "C17", "C18", "B04", "B05") + BANK_PARTS
named_reports: set[tuple[str, str]] = set()           # (company, report) of every value of the item values but the cover-page count (K28)
filed_of_report: dict[tuple[str, str], set] = defaultdict(set)   # (company, report) -> {(date filed, form)} of its values not marked as read from another filing (K29)
ELSEWHERE = ("read from another annual report that states the same values as the row's report", "read from a filing of another form that states the same values as the row's report")   # the two notes of stage 6, written out here and not imported
elsewhere: dict[tuple, list] = defaultdict(list)       # (company, fiscal year end) -> [(item, report, first day of the period or '')] of the values read from another filing
own_starts: dict[tuple, set] = defaultdict(set)        # (company, fiscal year end) -> the first days of the year values of the row's own report
no_currency_values = 0
foreign_values: dict[str, set] = defaultdict(set)      # company -> {(currency, first day of the period or '', fiscal year end)} of its money values and profits in a currency other than the U.S. dollar (K18)
GROSS_TAG = "PropertyPlantAndEquipmentGross"
is_money = lambda unit: "/" not in unit and unit not in ("shares", "pure")
is_currency = lambda unit: re.fullmatch(r"[A-Z]{3}", unit) is not None
for row in table(ITEMS / "item values by company and fiscal year.tsv.gz"):
    item_rows += 1
    key = (row["company_number"], row["fiscal_year_end"])
    marked = any(note in row["note"] for note in ELSEWHERE)
    if marked:
        elsewhere[key].append((row["item"], row["report"], row["period_start"]))
    elif row["item"] != "C10_cover_page_count":
        reports_of[key].add(row["report"])
        if row["period_start"]:
            own_starts[key].add(row["period_start"])
    if is_money(row["unit"]):
        money_units_of[key].add(row["unit"])
        no_currency_values += not is_currency(row["unit"])
        if is_currency(row["unit"]):
            currencies_of[row["company_number"]].add(row["unit"])
            if row["unit"] != "USD":
                foreign_values[row["company_number"]].add((row["unit"], row["period_start"], row["fiscal_year_end"]))
    if row["item"] in BALANCE_ITEMS:
        balance[key][row["item"]] = (float(row["value"]), row["unit"], row["tag"], row["method"])
    if row["item"] != "C10_cover_page_count":
        named_reports.add((row["company_number"], row["report"]))
        if not marked:
            filed_of_report[(row["company_number"], row["report"])].add((row["date_filed"], row["form"]))
    if key in sample and row["item"] in ("C02", "C03", "C04", "C07"):
        found[key][row["item"]] = (float(row["value"]), row["unit"], row["report"], marked)
periods_of: dict[str, dict[str, str]] = defaultdict(dict)   # company -> {fiscal year end: first day}, for the companies of the sample
profit_start: dict[tuple, str] = {}                         # (company, fiscal year end) -> the first day of the profit's period, for the fiscal year ends with a value read from another filing
sample_companies = {company for company, _end in sample}
for row in table(PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"):
    key = (row["company_number"], row["fiscal_year_end"])
    if row["company_number"] in covered and is_currency(row["unit"]):
        currencies_of[row["company_number"]].add(row["unit"])
        if row["unit"] != "USD":
            foreign_values[row["company_number"]].add((row["unit"], row["period_start"], row["fiscal_year_end"]))
    if row["company_number"] in sample_companies:
        periods_of[row["company_number"]][row["fiscal_year_end"]] = row["period_start"]
    if key in elsewhere:
        profit_start[key] = row["period_start"]
    if key in sample:
        found[key]["C01"] = (float(row["profit"]), row["unit"], row["report"], False)
outcomes = list(table(ITEMS / "fiscal years corrected or left out.tsv"))
left_out_ends = {(row["company_number"], row["fiscal_year_end"]) for row in outcomes if row["outcome"].startswith("left out")}
corrected_by_another_report = sum(1 for row in outcomes if row["outcome"] == "corrected: the row is read from another annual report")
equity_corrected_ends = {(row["company_number"], row["fiscal_year_end"]) for row in outcomes if row["outcome"].startswith("corrected: the equity")}
equity_faults = sum(1 for key in equity_corrected_ends if not ({"C02", "C03", "H03"} <= set(balance.get(key, {})) and abs(balance[key]["C03"][0] - (balance[key]["C02"][0] - balance[key]["H03"][0])) <= 0.5))
elsewhere_faults = [0, 0]   # values that name the row's own report; values of a year that begin on a day on which no period of the row begins
for key, values in elsewhere.items():
    starts = set(own_starts.get(key, ())) | ({profit_start[key]} if profit_start.get(key) else set())
    for _item, report, start in values:
        elsewhere_faults[0] += report in reports_of.get(key, ())
        if start:
            elsewhere_faults[1] += bool(starts) and start not in starts
            starts = starts or {start}   # a row without a period takes the period of the first year value read for it
set_aside_rows = list(table(ITEMS / "values in another unit than the row's currency.tsv"))
flags_of = {(row["company_number"], row["fiscal_year_end"]): row.get("values_not_convertible", "") for row in wide}
set_aside_unnamed = sum(1 for row in set_aside_rows if f"{row['item']}: {row['value']} {row['unit']}" not in flags_of.get((row["company_number"], row["fiscal_year_end"]), ""))
liability_faults = 0
for key, values in balance.items():
    get = lambda item: values[item][0] if item in values else None
    if "H03" in values and values["H03"][3].startswith("calculated: current liabilities plus"):
        liability_faults += get("C17") is None or get("C18") is None or abs(get("H03") - get("C17") - get("C18")) > 0.5
    if "H03" in values and values["H03"][3].startswith("calculated: total assets less total equity") and " minus MinorityInterest" not in values["H03"][2] and " minus NoncontrollingInterests" not in values["H03"][2]:
        liability_faults += get("C02") is None or get("C03") is None or abs(get("H03") - get("C02") + get("C03")) > 0.5
    if "C18" in values and values["C18"][3].startswith("calculated: total liabilities less current"):
        liability_faults += get("H03") is None or get("C17") is None or abs(get("C18") - get("H03") + get("C17")) > 0.5
    if "C17" in values and values["C17"][3].startswith("calculated: total liabilities less non-current"):   # option A (2026-12-01, entry 479)
        liability_faults += get("H03") is None or get("C18") is None or abs(get("C17") - get("H03") + get("C18")) > 0.5
calculated_liabilities = sum(1 for values in balance.values() for item in ("H03", "C17", "C18") if item in values and values[item][3].startswith("calculated"))
# K27 (2026-12-01, entry 479, option F): the approximated split worked out anew from its parts in the item values, by the rule as the AI wrote it in its note, not by the program's function.
split_faults, split_beside_a_part, approximated_rows = 0, 0, 0
for values in balance.values():
    if "B04" not in values and "B05" not in values:
        continue
    approximated_rows += 1
    get = lambda item: values[item][0] if item in values else None
    split_beside_a_part += "C17" in values or "C18" in values
    if get("B_deposits") is None or get("B_time_deposits") is None or get("B_time_deposits_due_within_a_year") is None or get("H03") is None or get("B04") is None or get("B05") is None:
        split_faults += 1
        continue
    kinds = (get("B_repurchase_agreements_and_federal_funds") if get("B_repurchase_agreements_and_federal_funds") is not None else (get("B_repurchase_agreements") or 0.0) + (get("B_federal_funds_purchased") or 0.0)) + (get("B_other_short_term_borrowings") or 0.0)
    anew = get("B_deposits") - get("B_time_deposits") + get("B_time_deposits_due_within_a_year") + max(get("B_short_term_borrowings") or 0.0, kinds) + (get("B_debt_due_within_a_year") or 0.0)
    split_faults += abs(anew - get("B04")) > 0.5 or abs(get("H03") - anew - get("B05")) > 0.5 or anew > get("H03") + 0.5
# K28 (2026-12-01, entry 479, option B): stage 6's table of the current section of each report covers every report named by a value, and the builder filled the column wherever the row's report has a row there.
sections_table = {(row["company_number"], row["report"]): row["current_section"] for row in table(ITEMS / "current section of each report.tsv")}
sections_missing = len(named_reports - set(sections_table))
section_cells_empty = sum(1 for row in wide if (row["company_number"], row["report"]) in sections_table and row["current_section_tagged_in_the_report"] == "")
# K30 (2026-12-01, entry 484): every value placed from report text, worked out anew from the reading's chosen values, by this check's own reading of the tables and not by the builder's function.
SCALE_FACTORS = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
READINGS_FOLDER = PROJECT / "Processed data" / "Values from report text"
chosen_by_reading: dict[str, dict[tuple[str, str], dict[str, dict]]] = {}
ties_of_reading: dict[str, str] = {}
if (READINGS_FOLDER / "readings for the company table.tsv").is_file():
    for reading in table(READINGS_FOLDER / "readings for the company table.tsv"):
        chosen_file = READINGS_FOLDER / reading["folder"] / "chosen values.tsv"
        if not chosen_file.is_file():
            continue
        ties_of_reading[reading["folder"]] = reading["tie"]
        by_key: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
        with open(chosen_file, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\"):
                by_key[(row["cik"], row.get("report", ""))][row["item"]] = row
        chosen_by_reading[reading["folder"]] = by_key
TEXT_ITEM_OF = {"C02": "total_assets", "C03": "equity", "H03": "total_liabilities", "C17": "current_liabilities", "C18": "noncurrent_liabilities"}
placed_rows = placed_values = placed_faults = 0
for row in wide:
    placed_here = row.get("values_read_from_report_text", "").split()
    if not placed_here:
        continue
    placed_rows += 1
    cell = lambda column_id: number(row[next(column for column in row if column.startswith(column_id + "_") and not column.endswith("_usd") and "approximated" not in column and "candidate" not in column and "owners" not in column)])
    candidates = []   # (folder, chosen items) whose report is the row's report or a report named in the row's column reports_of_the_values
    for folder, by_key in chosen_by_reading.items():
        for (company, report), items in by_key.items():
            # The row's own report counts too (2026-12-01 at 20:12, entry 488): the builder fills reports_of_the_values only where a row's values name more than one report, so a row whose values,
            # placed ones included, all come from its own report has that column empty; until then K30 found no reading for 58 such rows of the build of 20:06 and failed them.
            if company == row["company_number"] and (report == "" or report == row["report"] or report in row["reports_of_the_values"]):
                candidates.append((folder, items))
    calculated_here = set(row["values_calculated"].split())
    explained = False
    # The column of the row's own year (2026-12-01 at 21:10, entry 491): a value may come from the column whose heading names the row's own year (a fiscal year ending in April to December) instead of the
    # column that `choose` read; K30 then reads that column of each chosen row itself (the numbers and years of the row, less a dropped reference to a note), and the balance sheet must balance in it.
    own_year_here = row["fiscal_year_end"][:4] if row["fiscal_year_end"][5:7] >= "04" else ""
    for folder, items in candidates:
        for column_year in ("",) + ((own_year_here,) if own_year_here else ()):

            def printed_number(chosen_row: dict | None) -> float | None:
                if chosen_row is None:
                    return None
                if not column_year:
                    return float(chosen_row["number_as_printed"].replace(",", ""))
                numbers, years = chosen_row.get("numbers", "").split(), chosen_row.get("years", "").split()
                if chosen_row.get("first_number_dropped_as_a_reference_to_a_note") == "yes":
                    numbers = numbers[1:]
                if not years or len(numbers) < len(years) or len(set(years)) != len(years) or column_year not in years:
                    return None
                return float(numbers[years.index(column_year)])

            tie_item, tie_column = ("net_income", "C01") if ties_of_reading[folder] == "net income" else ("total_assets", "C02")
            tie_value = number(row["C01_net_income"]) if tie_column == "C01" else cell("C02")
            tie_printed = printed_number(items.get(tie_item))
            tie_scales = [name for name, factor in SCALE_FACTORS.items() if tie_printed is not None and tie_value is not None and abs(tie_printed * factor - tie_value) <= max(factor / 2, abs(tie_value) * 0.001)]
            ok = len(tie_scales) == 1
            if column_year:
                ok = ok and printed_number(items.get("total_assets")) is not None and printed_number(items.get("total_assets")) == printed_number(items.get("total_liabilities_and_equity"))
            allowed = set(tie_scales)   # the scales a value of the balance sheet may have: that of the tie; for a tie by net income also the scale stated for total assets, or the one that ties equity to the row's own
            if ok and ties_of_reading[folder] == "net income":
                allowed |= {items["total_assets"]["scale"]} if items.get("total_assets", {}).get("scale") in SCALE_FACTORS else set()
                own_equity = cell("C03") if "C03" not in placed_here else None
                printed_equity = printed_number(items.get("equity"))
                if own_equity is not None and printed_equity is not None:
                    allowed |= {name for name, factor in SCALE_FACTORS.items() if abs(printed_equity * factor - own_equity) <= max(factor / 2, abs(own_equity) * 0.001)}
            scales_of_values = []
            for column_id in placed_here:
                value = cell(column_id)
                if column_id in calculated_here:
                    formula = {"H03": (cell("C02"), cell("C03"), "minus"), "C18": (cell("H03"), cell("C17"), "minus"), "C17": (cell("H03"), cell("C18"), "minus")}[column_id]
                    ok = ok and None not in formula[:2] and value is not None and abs(value - (formula[0] - formula[1])) <= 0.5
                else:
                    chosen_item = items.get(TEXT_ITEM_OF[column_id])   # not "found": that name holds the sample of K05
                    printed = printed_number(chosen_item)
                    fitting = {name for name, factor in SCALE_FACTORS.items() if printed is not None and value is not None and abs(printed * factor - value) <= 0.5}
                    ok = ok and bool(fitting & (allowed | ({chosen_item["scale"]} if chosen_item and chosen_item.get("scale") in SCALE_FACTORS else set())))
                    scales_of_values.append(fitting)
            ok = ok and (not scales_of_values or bool(set.intersection(*scales_of_values)))   # the values read from one balance sheet stand in one scale
            if ok:
                explained = True
                break
        if explained:
            break
    placed_values += len(placed_here)
    placed_faults += not explained


def one_series(currency: str, areas: dict[str, dict[str, float]]) -> dict[str, float]:
    """The series of a currency: the euro from the euro area (XM); a currency from the area whose code is its first two letters; else the months in which all its areas state the same rate (to one part in a million).
    Changed 2026-12-01 by Claude Opus 5.5: until then any currency but the euro was read from the first area of the file, which for the Australian dollar (areas AU and KI) depended on the order of the file's rows."""
    if currency == "EUR":
        return areas.get("XM", {})
    if currency[:2] in areas:
        return areas[currency[:2]]
    months = {month for series in areas.values() for month in series}
    agreed = {}
    for month in months:
        values = [series[month] for series in areas.values() if month in series]
        if max(values) - min(values) <= 1e-6 * max(values):
            agreed[month] = values[0]
    return agreed


def bis_rates(pattern: str, wanted: set[str]) -> dict[str, dict[str, float]]:
    """{currency: {month: units for one dollar}} from the newest BIS file of a kind, for the currencies wanted, every month of the file; see one_series for the area. Read with csv here."""
    path = sorted((DOWNLOADS / "BIS").glob(pattern))[-1]
    found: dict[str, dict[str, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    with open(path, encoding="utf-8", newline="") as handle:
        for line in csv.DictReader(handle):
            if line["CURRENCY"] in wanted and line["OBS_VALUE"] not in ("", "NaN") and float(line["OBS_VALUE"]) > 0:
                found[line["CURRENCY"]][line["REF_AREA"]][line["TIME_PERIOD"]] = float(line["OBS_VALUE"])
    return {currency: one_series(currency, areas) for currency, areas in found.items()}


dollar_sample = [row for row in wide if keyed(row["company_number"] + " dollars " + row["fiscal_year_end"], "0") and row["currency"] not in ("", "USD")][:400]
multi_currency = {company for company, units in currencies_of.items() if company in covered and len(units) > 1}
wanted_currencies = {row["currency"] for row in dollar_sample} | {unit for company in multi_currency for unit, _first, _last in foreign_values.get(company, ())}
end_rates, average_rates = bis_rates("exchange rates by the month end of month all areas (*.csv", wanted_currencies), bis_rates("exchange rates by the month average all areas (*.csv", wanted_currencies)
item_periods: dict[tuple, dict[str, str]] = defaultdict(dict)
sample_keys = {(row["company_number"], row["fiscal_year_end"]) for row in dollar_sample}
for row in table(ITEMS / "item values by company and fiscal year.tsv.gz"):
    if (row["company_number"], row["fiscal_year_end"]) in sample_keys and row["item"] in ("C02", "H03"):
        item_periods[(row["company_number"], row["fiscal_year_end"])][row["item"]] = row["unit"]


def month_end_before(day: str) -> str:
    year, month, date_of_month = (int(part) for part in day.split("-"))
    if date_of_month > 15:
        return f"{year:04d}-{month:02d}"
    return f"{year - 1:04d}-12" if month == 1 else f"{year:04d}-{month - 1:02d}"


def dollars_over(value: float, currency: str, first: str, last: str):
    start, end = dt.date.fromisoformat(first), dt.date.fromisoformat(last)
    days = (end - start).days + 1
    total, day = 0.0, start
    while day <= end:
        rate = average_rates.get(currency, {}).get(f"{day.year:04d}-{day.month:02d}")
        if rate is None:
            return None
        next_month = dt.date(day.year + (day.month == 12), 1 if day.month == 12 else day.month + 1, 1)
        stop = min(end, next_month - dt.timedelta(days=1))
        total += ((stop - day).days + 1) / days / rate
        day = next_month
    return value * total


dollar_faults = dollar_compared = 0
for row in dollar_sample:
    currency, end = row["currency"], row["fiscal_year_end"]
    for column, kind in (("C02_total_assets", "date"), ("H03_total_liabilities", "date"), ("C01_net_income", "period")):
        stated, level = number(row[f"{column}_usd"]), number(row[column])
        if level is None:
            dollar_faults += stated is not None
            continue
        if kind == "date":
            rate = end_rates.get(currency, {}).get(month_end_before(end))
            anew = None if rate is None else level / rate
        else:
            anew = dollars_over(level, currency, row["period_start"], end) if row["period_start"] else None
        dollar_compared += anew is not None
        dollar_faults += not close(anew, stated, 1e-6)


def has_a_rate(currency: str, first: str, last: str) -> bool:
    """Whether the check's rates hold the end-of-month rate nearest to `last` (a value at a date, `first` empty), or the average rate of every month from `first` to `last` (a value of a period)."""
    if not first:
        return month_end_before(last) in end_rates.get(currency, {})
    year, month = int(first[:4]), int(first[5:7])
    while f"{year:04d}-{month:02d}" <= last[:7]:
        if f"{year:04d}-{month:02d}" not in average_rates.get(currency, {}):
            return False
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return True


set_aside_companies = {row["company_number"] for row in set_aside_rows}
multi_currency_without_a_rate = {company for company in multi_currency for currency, first, last in foreign_values.get(company, ()) if (company, last) not in left_out_ends and not has_a_rate(currency, first, last)}
listed_now ={line["company_number"]: line["rule"] for line in table(PROJECT / "Companies left out of the collection.tsv")}
old_rules_in_the_list = sum(1 for rule in listed_now.values() if rule[:2] in ("R2", "R4", "R5"))
listed_with_a_row = len(set(listed_now) & wide_companies)
contradictions = [0, 0, 0]
for key, items in balance.items():
    if "C02" in items:
        assets = items["C02"]
        contradictions[0] += assets[0] < 0
        contradictions[1] += "C03" in items and items["C03"][1] == assets[1] and items["C03"][0] > assets[0] + 0.5
        contradictions[2] += "C12" in items and items["C12"][1] == assets[1] and items["C12"][2] != GROSS_TAG and items["C12"][0] > assets[0] + 0.5


def accrual_day_by_day(first_day: str, last_day: str) -> tuple[str, str]:
    """(the calendar year that holds most days of the period, the number of those days), counted one day at a time; of two years with the same number, the later."""
    day, last, days = dt.date.fromisoformat(first_day), dt.date.fromisoformat(last_day), defaultdict(int)
    while day <= last:
        days[day.year] += 1
        day += dt.timedelta(days=1)
    year = max(days, key=lambda value: (days[value], value))
    return str(year), str(days[year])


def before_anew(periods: dict[str, str], end: str) -> tuple[str, str]:
    """(the fiscal year before, the days between): among the company's other periods that end earlier, the one whose last day lies closest to the day before this period begins, at most 7 days off; of two at the same distance the later."""
    first = dt.date.fromisoformat(periods[end])
    candidates = []
    for other in periods:
        if other < end:
            gap = (first - dt.date.fromisoformat(other)).days - 1
            if abs(gap) <= 7:
                candidates.append((abs(gap), [-ord(letter) for letter in other], other, gap))
    if not candidates:
        return "", ""
    _distance, _order, other, gap = min(candidates)
    return other, str(gap)


period_faults = 0
for (company, end), row in sample.items():
    if row["period_start"]:
        period_faults += (row["year_of_accrual"], row["days_in_the_year_of_accrual"]) != accrual_day_by_day(row["period_start"], end)
    if end in periods_of.get(company, {}):
        period_faults += (row["fiscal_year_before"], row["days_between_the_fiscal_year_before_and_this_period"]) != before_anew(periods_of[company], end)
        period_faults += row["period_start"] != periods_of[company][end]


def of_two(items: dict, first: str, second: str, combine, own: set = frozenset()):
    """`combine` of two values of one unit and one report, else None. A value marked as read from another filing counts as a value of the row's own report, where the row's own values name exactly one report (`own`)."""
    report = lambda name: next(iter(own)) if items[name][3] and len(own) == 1 else items[name][2]
    if first not in items or second not in items or items[first][1] != items[second][1] or report(first) != report(second):
        return None
    try:
        return combine(items[first][0], items[second][0])
    except ZeroDivisionError:
        return None


wrong = 0
for key, row in sample.items():
    items = found.get(key, {})
    own = reports_of.get(key, set())
    anew = (of_two(items, "C04", "C07", lambda a, b: a - b, own), of_two(items, "C01", "C02", lambda a, b: a / b, own), of_two(items, "C01", "C03", lambda a, b: a / b, own), of_two(items, "C03", "C02", lambda a, b: a / b, own))
    stated = (number(row["C13_free_cash_flow"]), number(row["C14_return_on_assets"]), number(row["C15_return_on_equity"]), number(row["C16_equity_against_total_assets"]))
    wrong += not all(close(first, second) for first, second in zip(anew, stated))
apple = next((row for row in wide if row["company_number"] == "320193" and row["fiscal_year_end"] == "2023-09-30"), {})
apple_stated = tuple(round(float(apple.get(column) or 0) / 1e6) for column in ("C01_net_income", "C02_total_assets", "C03_equity", "C04_cash_from_operations", "C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C11_revenue"))

files = {(row["company_number"], row["symbol"]): row for row in table(TABLES / "price files by company and symbol.tsv")}
price_sample, outside, price_rows = [], 0, 0
pairs_with_rows = set()
for row in table(TABLES / "month-end prices and price changes.tsv.gz"):
    price_rows += 1
    pairs_with_rows.add((row["company_number"], row["symbol"]))
    outside += not "2009-12" <= row["month"] <= "2025-11"
    if row["P02_12m"] != "" and len(price_sample) < 300 and keyed(row["company_number"] + row["symbol"] + row["month"], "0"):
        price_sample.append(row)
adjusted_by_file: dict[str, dict[str, tuple[str, float]]] = {}
price_wrong = 0
for row in price_sample:
    about = files[(row["company_number"], row["symbol"])]
    name = about["provider"] + "/" + about["file"]
    if name not in adjusted_by_file:
        months: dict[str, tuple[str, float]] = {}
        for line in table(DOWNLOADS / about["provider"] / about["file"], ","):
            date, value = (line.get("date") or line.get("timestamp"))[:10], float(line.get("adjClose") or line.get("adjusted close"))
            if date[:7] not in months or date > months[date[:7]][0]:
                months[date[:7]] = (date, value)
        adjusted_by_file[name] = months
    months = adjusted_by_file[name]
    later = f"{int(row['month'][:4]) + 1}-{row['month'][5:7]}"
    price_wrong += not (row["month"] in months and later in months and close(months[later][1] / months[row["month"]][1] - 1, float(row["P02_12m"]), 2e-6))

# K13 and K14: whose prices a file holds, worked out anew. The rule (decision record, entry 446): a pair whose rows of the key all have trading dates keeps its file only if, at the first provider, the row of the provider's list of symbols with the latest last date
# has the two trading dates of one of those rows (to 7 days), or, where there is no such list (the second provider, or a symbol that the list does not hold), the file's dates lie within the trading dates of one of those rows (31 days of slack at each end).
newest_row: dict[str, tuple[str, str]] = {}   # {symbol: (first date, last date)} of the row with the latest last date, of any kind and currency; of two with the same last date, the one that began later
for row in table(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv", ","):
    if row.get("startDate") and row.get("endDate") and (row["ticker"].upper() not in newest_row or (row["endDate"], row["startDate"]) > (newest_row[row["ticker"].upper()][1], newest_row[row["ticker"].upper()][0])):
        newest_row[row["ticker"].upper()] = (row["startDate"], row["endDate"])
trading_dates: dict[tuple, list[tuple[str, str]]] = defaultdict(list)
for row in table(PROJECT / "Processed data" / "Ticker to company key" / "key.tsv"):
    trading_dates[(row["company_number"], row["symbol"])].append(((row["first_trading_date"] or "").strip(), (row["last_trading_date"] or "").strip()))


def days_from(first: str, second: str) -> int:
    return (dt.date.fromisoformat(second) - dt.date.fromisoformat(first)).days


def own_anew(provider: str, symbol: str, first_date: str, last_date: str, spans: list[tuple[str, str]]) -> bool:
    """Whether a file is the company's own by the rule stated above; a pair with a row of the key that lacks a trading date is not checked and counts as own."""
    if not spans or any(not first or not last for first, last in spans):
        return True
    newest = newest_row.get(symbol.upper()) if provider == "Tiingo" else None
    if newest is not None:
        return any(abs(days_from(first, newest[0])) <= 7 and abs(days_from(last, newest[1])) <= 7 for first, last in spans)
    return any(days_from(first_date, first) <= 31 and days_from(last, last_date) <= 31 for first, last in spans)


not_own_pairs = {pair for pair, about in files.items() if not own_anew(about["provider"], pair[1], about["first_date_in_the_file"], about["last_date_in_the_file"], trading_dates.get(pair, []))}
own_faults = (len(not_own_pairs & pairs_with_rows), sum(1 for pair in not_own_pairs if int(files[pair]["months_in_the_window"] or 0) > 0), sum(1 for pair, about in files.items() if (pair in not_own_pairs) != about["the_file_is_the_company_s_own"].startswith("no:")))
NINE = (("1173431", "AMTD"), ("1838293", "CHAA"), ("1859639", "CZOOF"), ("1166141", "DCM"), ("1426945", "ECHO"), ("888919", "HCC"), ("1372414", "HIVE"), ("1637655", "HZN"), ("96763", "PULS"))


def imf_text(pattern: str) -> str:
    return next((DOWNLOADS / "IMF").glob(pattern)).read_text(encoding="utf-8")


def imf_value(text: str, attributes: dict[str, str], period: str):
    """The value of one period of the series of an IMF file whose series line carries all the attributes given; None if there is no such series or period. Read with patterns of text."""
    for match in re.finditer(r"<Series ([^>]*?)(/>|>(.*?)</Series>)", text, re.S):
        if all(f'{key}="{value}"' in match.group(1) for key, value in attributes.items()):
            found = re.search(rf'<Obs TIME_PERIOD="{re.escape(period)}" OBS_VALUE="([^"]+)"', match.group(3) or "")
            return float(found.group(1)) if found else None
    return None


wanted = {("E03", "US", "A067RX", "2019-12"): None, ("E01", "US", "total credit, US", "2019-Q4"): None, ("E05", "US", "LB000003", "2019-Q4"): None,
          ("E01", "US", "GGXWDG_NGDP", "2019"): None, ("E02", "DE", "F3T4_PS_POGDP_PT", "2019"): None, ("E05", "RU", "B1GQ.Q.NSA.XDC", "2019-Q4"): None}
weo_text = imf_text("WEO general government gross debt as a share of GDP_ all areas_ by the year (*.xml")
latest_actual = {}  # {area: the latest actual year of the file}; a fiscal year written FY2024/25 counts as its first year (2024), so that a projection can never count as actual
for group in re.finditer(r'<Group\b((?:[^>"]|"[^"]*")*)>', weo_text):
    area, stated = re.search(r'\bCOUNTRY="(\w+)"', group.group(1)), re.search(r'\bLATEST_ACTUAL_ANNUAL_DATA="[^"0-9]*(\d{4})', group.group(1))
    if area and stated:
        latest_actual[area.group(1)] = stated.group(1)
after_latest, imf_debt_economies = 0, set()
for row in table(TABLES / "economy measures.tsv"):
    key = (row["measure"], row["economy"], row["series"], row["period"])
    if key in wanted:
        wanted[key] = float(row["value"])
    if row["measure"] == "E01" and row["source"] == "IMF":
        imf_debt_economies.add(row["economy"])
        after_latest += row["period"] > latest_actual.get(row["area_code_of_the_source"], "")
imf_in_table = (wanted[("E01", "US", "GGXWDG_NGDP", "2019")], wanted[("E02", "DE", "F3T4_PS_POGDP_PT", "2019")], wanted[("E05", "RU", "B1GQ.Q.NSA.XDC", "2019-Q4")])
imf_in_files = (imf_value(weo_text, {"COUNTRY": "USA", "INDICATOR": "GGXWDG_NGDP"}, "2019"),
                imf_value(imf_text("Global Debt Database_ all series_ all areas_ by the year (*.xml"), {"COUNTRY": "DEU", "INDICATOR": "F3T4_PS_POGDP_PT"}, "2019"),
                imf_value(imf_text("quarterly accounts_ all areas_ GDP and household consumption (*.xml"), {"COUNTRY": "RUS", "INDICATOR": "B1GQ", "PRICE_TYPE": "Q", "S_ADJUSTMENT": "NSA", "TYPE_OF_TRANSFORMATION": "XDC"}, "2019-Q4"))
raw = {}
for name, code, period in (("NipaDataM.txt", "A067RX", "2019M12"), ("NipaDataQ.txt", "LB000003", "2019Q4")):
    with open(DOWNLOADS / "BEA" / name, encoding="utf-8", newline="") as handle:
        raw[code] = next(float(cells[2].replace(",", "")) for cells in csv.reader(handle) if len(cells) == 3 and cells[0] == code and cells[1] == period)
raw["BIS"] = next(float(row["OBS_VALUE"]) for row in table(DOWNLOADS / "BIS" / "total credit_ general government nominal_ all countries.csv", ",") if row["BORROWERS_CTY"] == "US" and row["TIME_PERIOD"] == "2019-Q4")
# K12 (added 2026-11-30 for the student's rule of 10:10, decision record, entry 415): a series that stands in for another keeps its own column, and a yearly series shares no table with a quarterly one
by_quarter, by_year = list(table(TABLES / "debt measures in columns, by the quarter.tsv")), list(table(TABLES / "debt measures in columns, by the year.tsv"))
on_the_imf_series = {row["home_economy"] for row in table(PROJECT / "Processed data" / "Collection coverage" / "economies.tsv") if "IMF" in row.get("debt_series_behind_the_tier", "")}
cell = lambda rows, economy, period, name: next((row[name] for row in rows if row["economy"] == economy and row["period"] == period), "")
column_faults = (sum(1 for name in by_quarter[0] if "IMF" in name or "World Bank" in name) + sum(1 for name in by_year[0] if "BIS" in name) + sum(1 for row in by_quarter if row["economy"] in on_the_imf_series)
                 + (cell(by_year, "US", "2019", "E01 | IMF | by the year") != f"{wanted[('E01', 'US', 'GGXWDG_NGDP', '2019')]:.6f}") + (cell(by_year, "DE", "2019", "E02 | IMF | by the year") != f"{wanted[('E02', 'DE', 'F3T4_PS_POGDP_PT', '2019')]:.6f}")
                 + sum(1 for row in by_year if row["economy"] in on_the_imf_series and "E01 | BIS | by the quarter" in row))
record = json.loads((ITEMS / "record.json").read_text(encoding="utf-8"))
text_path = {number for number, row in covered.items() if row["data_path"] == "report text"}
in_neither = set(covered) - wide_companies - text_companies
only_left_out = {company for company, _end in left_out_ends} - wide_companies
# K31 (added 2026-12-01 by Claude Opus 5.5, entry 493): the column C19, current liabilities from the lines of the balance sheet. Read anew from the lines that `current_liabilities_from_balance_sheet_lines.py`
# kept (its files "lines <quarter>.tsv"), with this check's own patterns: a value of the kind "the balance sheet's own line of total current liabilities" must be the value of that line, a value of the kind "all liability
# lines marked current" must be the value of the line of total liabilities; every C19 must be the value of the program's result table for its row, with its kind in C19_how and its report the row's report; and every
# row of the result table with a value whose row of the company table names the same report must have its C19.
import re as _re
C19_FOLDER = PROJECT / "Processed data" / "Current liabilities from balance-sheet lines"
C19_COLUMN, C19_KINDS = "C19_current_liabilities_from_the_lines_of_the_balance_sheet", ("the balance sheet's own line of total current liabilities", "all liability lines marked current: total liabilities")
c19_result = {(row["company_number"], row["fiscal_year_end"]): row for row in table(C19_FOLDER / "current liabilities from the lines of the balance sheet.tsv") if row["value"]} \
    if (C19_FOLDER / "current liabilities from the lines of the balance sheet.tsv").is_file() else {}
c19_wanted = {(row["report"], row["fiscal_year_end"]) for row in c19_result.values()}
c19_lines: dict[tuple, list] = defaultdict(list)
for path in sorted(C19_FOLDER.glob("lines *.tsv")):
    for row in table(path):
        if (row["report"], row["date"]) in c19_wanted:
            c19_lines[(row["report"], row["date"])].append(row)
c19_rows = c19_faults = 0
c19_total_current = _re.compile(r"^(?:total current liabilities|current liabilities,? total)\s*:?\s*(?:\([^)]*\))?$")
c19_total_liabilities = _re.compile(r"^(?:total liabilities|liabilities,? total)$")
signed = lambda line: (-1.0 if line["negating"] == "1" else 1.0) * float(line["value"])
c19_table_rows = {(row["company_number"], row["fiscal_year_end"]): row for row in wide}
for key, row in c19_table_rows.items():
    if not row.get(C19_COLUMN):
        result = c19_result.get(key)
        c19_faults += result is not None and result["report"] == row["report"]   # a value of the result table for the row's own report that was not placed
        continue
    c19_rows += 1
    result = c19_result.get(key)
    if result is None or abs(float(row[C19_COLUMN]) - float(result["value"])) > 0.005 or row.get("C19_how", "") != result["kind"] or result["report"] != row["report"]:
        c19_faults += 1
        continue
    lines = sorted(c19_lines.get((result["report"], result["fiscal_year_end"]), []), key=lambda line: int(line["line"]))
    if result["kind"] == C19_KINDS[0]:
        found = next((signed(line) for line in lines if line["value"] and (c19_total_current.match(line["label"].lower().strip()) or (line["tag"] in ("LiabilitiesCurrent", "CurrentLiabilities") and line["taxonomy"] != "own"))), None)
        c19_faults += found is None or abs(found - float(row[C19_COLUMN])) > 0.005
    elif result["kind"] == C19_KINDS[1]:
        assets_at = next((index for index, line in enumerate(lines) if (line["tag"] == "Assets" and line["taxonomy"] != "own") or line["label"].lower().strip() in ("total assets", "assets, total", "assets total")), None)
        found = None if assets_at is None else next((signed(line) for line in lines[assets_at + 1:] if line["value"] and ((line["tag"] == "Liabilities" and line["taxonomy"] != "own") or c19_total_liabilities.match(line["label"].lower().strip()))), None)
        c19_faults += found is None or abs(found - float(row[C19_COLUMN])) > 0.005

checks = [
    ("K01", "rows of the item values equal the count of their record", item_rows, record["counts"]["rows written"]),
    ("K02", f"covered companies that stand in neither company table (stated: exactly the {len(only_left_out)} companies whose fiscal year ends were all left out by stage 6)", len(in_neither), len(only_left_out)),
    ("K03", "no company stands in both, and none that is not covered", (len(wide_companies & text_companies), len((wide_companies | text_companies) - set(covered))), (0, 0)),
    ("K04", "the companies of the table from report text are the covered companies whose data path is the report text", text_companies == text_path, True),
    ("K05", f"C13 to C16 worked out anew for a keyed sample of {len(sample)} rows: rows that differ", wrong, 0),
    ("K06", "Apple, fiscal year 2023, millions of dollars: C01, C02, C03, C04, C05, C06, C07, C11 against the AI's memory of the annual report", apple_stated, (96995, 352583, 62146, 110543, 10833, 77550, 10959, 383285)),
    ("K07", f"P02 over 12 months worked out anew from the provider's file for a keyed sample of {len(price_sample)} rows: rows that differ", price_wrong, 0),
    ("K08", f"rows of the price table ({price_rows}) outside the months 2009-12 to 2025-11", outside, 0),
    ("K09", "economy table against the files: BEA A067RX 2019-12, BIS credit to general government US 2019-Q4, BEA LB000003 2019-Q4", (wanted[("E03", "US", "A067RX", "2019-12")], wanted[("E01", "US", "total credit, US", "2019-Q4")], wanted[("E05", "US", "LB000003", "2019-Q4")]), (raw["A067RX"], raw["BIS"], raw["LB000003"])),
    ("K10", f"IMF series in the economy table against the IMF's files: government debt US 2019, private debt DE 2019, real GDP RU 2019-Q4: in the table {imf_in_table}, in the files {imf_in_files}; all three the same",
     all(close(first, second) for first, second in zip(imf_in_table, imf_in_files)) and None not in imf_in_table, True),
    ("K11", "the IMF's column of E01: rows after the economy's latest actual year in the file, and covered economies in the column (stated: none, and every covered economy of the coverage table)", (after_latest, len(imf_debt_economies)),
     (0, len({row["home_economy"] for row in covered.values()}))),
    ("K12", f"the debt measures in columns: columns of a yearly source in the table by the quarter, columns of the BIS in the table by the year, rows by the quarter for the {len(on_the_imf_series)} economies whose tier rests on the IMF's yearly series, and two cells of the table by the year that differ from the long table: all together",
     column_faults, 0),
    ("K13", f"whose prices a file holds, worked out anew for the {len(files)} pairs of the pairs table ({len(not_own_pairs)} are not the company's own): such pairs with a row in the price table; such pairs with a month in the pairs table; pairs whose mark in the pairs table says otherwise",
     own_faults, (0, 0, 0)),
    ("K14", f"the nine pairs that held another holder's prices on 2026-11-30 ({sum(1 for pair in NINE if pair in files)} of them stand in the pairs table now; a pair leaves it when its price file is no longer on disk): those with a row in the price table",
     sum(1 for pair in NINE if pair in pairs_with_rows), 0),
]
checks += [
    ("K15", f"fiscal year ends of the item values ({len(reports_of)}): those whose own values (the cover-page count and the values marked as read from another filing aside) come from more than one annual report, and those with money values in more than one unit",
     (sum(len(reports) > 1 for reports in reports_of.values()), sum(len(units) > 1 for units in money_units_of.values())), (0, 0)),
    ("K16", f"the {len(left_out_ends)} fiscal year ends that stage 6 left out ({corrected_by_another_report} more were corrected by reading another annual report, {len(equity_corrected_ends)} from the balance sheet of their own report): those with a row in the company table, and those with a value in the item values",
     (sum(1 for row in wide if (row["company_number"], row["fiscal_year_end"]) in left_out_ends), sum(1 for key in reports_of if key in left_out_ends) + sum(1 for key in balance if key in left_out_ends)), (0, 0)),
    ("K17", "fiscal year ends of the item values with total assets below zero, with equity above total assets, with physical assets (a net tag) above total assets", tuple(contradictions), (0, 0, 0)),
    ("K18", f"the {len(multi_currency)} covered companies whose money values (profit and items) stand in more than one currency over their fiscal years (restated 2026-12-01 for the rule of 12:47): those with a value that stage 6 set aside, and those with a value in another currency than the U.S. dollar for whose date or period the BIS's files hold no rate",
     (len(multi_currency & set_aside_companies), len(multi_currency_without_a_rate)), (0, 0)),
    ("K19", f"the keyed sample of {len(sample)} rows: differences in the year of accrual and its days counted day by day, in the fiscal year before searched anew, and in the first day of the period against the profit table", period_faults, 0),
    ("K20", "covered companies in neither company table that still have a fiscal year end which stage 6 did not leave out", len(in_neither - only_left_out), 0),
]
checks += [
    ("K21", f"the {sum(len(values) for values in elsewhere.values())} values of {len(elsewhere)} fiscal year ends that stage 6 read from another filing: those that name the row's own report, and those of a year that begin on a day on which no period of the row begins", tuple(elsewhere_faults), (0, 0)),
    ("K22", f"the {len(equity_corrected_ends)} fiscal year ends whose equity was corrected from the balance sheet of their own report: those whose equity in the item values is not total assets less total liabilities to half a unit", equity_faults, 0),
    ("K23", f"the {len(set_aside_rows)} values that stage 6 set aside: those not named in the column values_not_convertible of their row; and money values of the item values in a unit that is no currency", (set_aside_unnamed, no_currency_values), (0, 0)),
    ("K24", f"levels in U.S. dollars worked out anew from the BIS's files for a keyed sample of {len(dollar_sample)} rows in another currency ({dollar_compared} values compared): values that differ, or a dollar value where the level has none", dollar_faults, 0),
    ("K25", f"the {calculated_liabilities} liabilities that stage 6 calculated (totals, current and non-current): those that do not equal their formula in the item values", liability_faults, 0),
    ("K26", f"the list of companies left out ({len(listed_now)} rows): rows that name rule R2, R4 or R5, and listed companies with a row in the company table", (old_rules_in_the_list, listed_with_a_row), (0, 0)),
    ("K27", f"the {approximated_rows} fiscal year ends with an approximated split of their liabilities (option F, entry 479): those whose split is not its parts worked out anew, and those that also hold C17 or C18", (split_faults, split_beside_a_part), (0, 0)),
    ("K30", f"the {placed_rows} rows of the company table with values placed from report text ({placed_values} values; entry 484): values that are not the chosen printed number times a scale, or whose row is not tied to the reading by the same scale, and worked-out values that are not their formula", placed_faults, 0),
    ("K29", f"the {len(filed_of_report)} pairs of company and report named by values not marked as read from another filing (added 2026-12-01, entry 480): those whose values carry more than one date filed or form", sum(1 for found in filed_of_report.values() if len(found) > 1), 0),
    ("K31", f"the {c19_rows} rows with C19, current liabilities from the lines of the balance sheet (entry 493): values that are not the result table's for the row and report or not the line they name, and values of the result table for a row's own report that were not placed", c19_faults, 0),
    ("K28", f"the current section of each report (option B, entry 479): pairs of company and report named by a value of the item values ({len(named_reports)}) without a row in stage 6's table, and rows of the company table whose report has a row there and whose column is empty", (sections_missing, section_cells_empty), (0, 0)),
]
# ---- Zeros read from a dash (added 2026-12-02 by Claude Fable 5.2; decision record, entries 564 to 568): the helper file `Dashes not resolved.tsv` against the table that the build writes, and the cells of the
# dashes that were not taken as zero. The helper file is written by `General tools/build_measure_tables.py unresolved-dashes`; a failure of K32 after a new build means that it has to be written again.
from collections import Counter   # noqa: E402 (kept beside the two checks that use it)

dash_table_path, dash_helper_path = TABLES / "zeros read from a dash in report text, each with its verdict.tsv", PROJECT / "Dashes not resolved.tsv"
dash_rows = list(table(dash_table_path)) if dash_table_path.is_file() else []
dash_key = lambda row, reason: (row["company_number"], row["table"], row["fiscal_year_end_or_year"], row["column_or_item"], row[reason])
dashes_not_taken = Counter(dash_key(row, "verdict") for row in dash_rows if row["taken_as_zero"] != "yes")
dashes_listed = Counter(dash_key(row, "why_not_resolved") for row in table(dash_helper_path)) if dash_helper_path.is_file() else Counter()
DASH_CELLS = {"C02": "C02_total_assets", "C03": "C03_equity", "H03": "H03_total_liabilities", "C17": "C17_current_liabilities", "C18": "C18_noncurrent_liabilities"}
cells_not_taken: dict[tuple[str, str], set[str]] = defaultdict(set)
numbers_not_taken: set[tuple[str, str, str]] = set()
for row in dash_rows:
    if row["taken_as_zero"] == "yes":
        continue
    if row["table"] == "company measures by fiscal year.tsv":
        cells_not_taken[(row["company_number"], row["fiscal_year_end_or_year"])].add(DASH_CELLS[row["column_or_item"].split(" ")[0]])
    else:
        numbers_not_taken.add((row["company_number"], row["fiscal_year_end_or_year"], row["column_or_item"]))
cells_still_zero = sum(1 for row in wide for column in cells_not_taken.get((row["company_number"], row["fiscal_year_end"]), ()) if row[column] != "" and float(row[column]) == 0)
numbers_still_zero = sum(1 for row in table(TABLES / "company values from report text.tsv")
                         if (row["company_number"], row["year"], row["item"]) in numbers_not_taken and row["number_with_its_sign"].strip() != "" and float(row["number_with_its_sign"]) == 0)
checks += [
    ("K32", f"the helper file of dashes not resolved against the {len(dash_rows)} zeros read from a dash that the build lists ({sum(dashes_not_taken.values())} of them not taken as zero): such dashes that the helper file lacks, and rows of the helper file that are no such dash",
     (sum((dashes_not_taken - dashes_listed).values()), sum((dashes_listed - dashes_not_taken).values())), (0, 0)),
    ("K33", f"the {sum(dashes_not_taken.values())} dashes not taken as zero: cells of the company table, and numbers of the table of values from report text, that still hold a zero for them", (cells_still_zero, numbers_still_zero), (0, 0)),
]
failed = 0
for identifier, what, counted, stated in checks:
    if identifier == PLANT:
        counted = (not counted) if isinstance(counted, bool) else (counted + 1 if isinstance(counted, (int, float)) else tuple(value + 1 for value in counted))
    ok = counted == stated
    failed += not ok
    print(f"{identifier} | {what} | counted {counted} | stated {stated} | {'pass' if ok else 'FAIL'}")
print(f"checks | {len(checks)} | failed | {failed}")
sys.exit(1 if failed else 0)

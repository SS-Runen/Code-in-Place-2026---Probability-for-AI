#!/usr/bin/env python3
"""Compares the entries of the pipeline's tables with the files as they were downloaded, and draws a keyed random sample of entries that is traced, one by one, to its raw record and to the row of the download manifest.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:43 (decision record, entry 451: "Randomly select a few entries added by the data pipeline and verify them against the real raw data sources.").
A one-off of the folder `Ad hoc/2026-11-30 Partial run and data quality check/`. It reads tables and downloaded files and changes nothing of the pipeline.

Two things are done, because a program can do the first at no cost in AI tokens:
  1. EVERY entry of the tables named below is looked up in the raw file it came from, with readers written here (no reader of the pipeline is called).
  2. A SAMPLE of entries is drawn by a keyed hash and written out with the raw record found, the address the raw file was fetched from and whether the file still has the hash recorded at its download
     (`sample of entries traced to their raw records (the price providers' values left out).tsv` in this folder; the copy with those values is written to `Processed data/Data quality check of 2026-11-30/`, which is not in git).
     The sample is what a person can read through; the program `ask_the_sources_again.py` of this folder takes the same sample to the sources themselves.

What "looked up" means for each table (each rule is the AI's choice; where a rule cannot decide, the row is counted under its own label and not as verified):
  S1  item values of stage 6 (`Processed data/Company item values/item values by company and fiscal year.tsv.gz`), every row: the SEC's file of all tagged company facts (companyfacts.zip, one JSON file per company) must hold,
      under the row's taxonomy, tag and unit, a fact whose end date is the row's fiscal year end and whose value is the row's value (to half a cent), filed on the row's date with the row's form.
      One item is dated otherwise: the share count of the cover page is a fact of the day of the count, which the row keeps in its column note; it is looked up at that day.
      (The first run of this program looked it up at the fiscal year end and so reported 81,922 of these rows as not found; the output of that run is kept beside the second.)
  S2  profit of stage 4 (`Processed data/Company profit/profit by company and year.tsv`), every row whose method begins with a number and "read": some fact of the company with the row's unit, end date, value, date filed and form
      must exist; the tags under which it stands are counted. Rows whose method says "calculated" are not single facts and are counted apart.
  S3  company measures of stage 14 (`Processed data/Tables of measures/company measures by fiscal year.tsv`), every row: the profit cell is the profit table's value, and each of the 31 level cells is the item table's value for the item
      that the builder's own list LEVELS ties to the column (the list is read from the builder as data; the comparison is done here). Cells placed from report text (K30) and, since 2026-12-01 (entry 494), cells of C19
      from the lines of the balance sheet (K31) have no row in the item table; they are counted apart and left to those checks.
  E   economy measures of stage 14 (`economy measures.tsv`), every row: the raw file named in the row's column file must hold an observation of the row's area and period with the row's value (to the table's six decimals), and the row's series
      must be that observation's series. Rows whose source says "computed here" are computed again from the raw values by the rule in the builder's text.
  K   the key from stock symbols to companies of stage 1 (`Processed data/Ticker to company key/key.tsv`), every row: a current symbol must stand in the SEC's list of tickers with the same company number; an ended symbol must stand in the
      second provider's list of delisted stocks with the same name and the same two dates. That a name of that list was tied to the right company is NOT checked here: no raw file states it.
  T   values read from report text (`company values from report text.tsv`), every row with a number: the number, as printed with or without separators of thousands, must stand in the text file of the company's report.

The sample. An entry's place is int(SHA-256(SEED_TEXT | family | key of the entry), 16); the entries with the smallest places of each family are taken. The seed text was fixed in this file before any result was seen.

Run from the variant folder:  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/verify_against_raw_files.py" [--parts S,E,K,T,P] [--plant-error NAME]
--plant-error NAME changes one value in memory, never on disk, to show that a test can fail (names: item-value, economy-value, key-row, text-number).
Bounds: the SEC archive is read one company at a time (the largest company file is some tens of megabytes); one raw economy file at a time is held as an index; the tables of stage 6 and 14 are read row by row,
and of the company table only the filled level cells are held (about 1.6 million small entries). Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import re
import sys
import time
import xml.etree.ElementTree as ElementTree
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
PROCESSED = PROJECT / "Processed data"
DOWNLOADS = PROJECT / "Data downloads"
MEASURES = PROCESSED / "Tables of measures"
ITEM_TABLE = PROCESSED / "Company item values" / "item values by company and fiscal year.tsv.gz"
PROFIT_TABLE = PROCESSED / "Company profit" / "profit by company and year.tsv"
COMPANY_TABLE = MEASURES / "company measures by fiscal year.tsv"
ECONOMY_TABLE = MEASURES / "economy measures.tsv"
PRICE_TABLE = MEASURES / "month-end prices and price changes.tsv.gz"
PAIRS_TABLE = MEASURES / "price files by company and symbol.tsv"
TEXT_VALUES = MEASURES / "company values from report text.tsv"
KEY_TABLE = PROCESSED / "Ticker to company key" / "key.tsv"
ARCHIVE = DOWNLOADS / "SEC company facts" / "companyfacts.zip"
SEC_TICKERS = DOWNLOADS / "SEC company lists" / "company_tickers_exchange.json"
DELISTED = DOWNLOADS / "Alpha Vantage" / "listing status delisted (second request).csv"
TEXT_FOLDERS = PROJECT / "Ad hoc" / "2026-11-26 Search methods"
MANIFEST = DOWNLOADS / "Download manifest.md"
# The sample is written twice. The first provider's page on permitted use says that its data may not be redistributed in any form (`API rules of the data sources.md`, section 3), and this folder is in git:
# the copy here leaves the price providers' values out; the copy with them goes to `Processed data/`, which is not in git.
FULL_SAMPLE_FILE = PROCESSED / "Data quality check of 2026-11-30" / "sample of entries traced to their raw records (with the price providers' values; not for git).tsv"
SAMPLE_FILE = HERE / "sample of entries traced to their raw records (the price providers' values left out).tsv"
SAMPLE_COLUMNS = ["family", "key_of_the_entry", "table", "entry", "raw_file", "member_or_place", "raw_record", "verdict", "address_in_the_download_manifest", "fetched_at", "file_has_the_hash_recorded_at_its_download", "what_to_ask_the_source"]
VALUES_LEFT_OUT = "the provider's values are left out of this copy: its data may not be redistributed (the copy with the values is in Processed data, which is not in git)"
SEED_TEXT = "data quality check of 2026-11-30, sample of entries"
SAMPLE_SIZES = {"price": 6, "item value": 6, "profit": 3, "economy BEA": 2, "economy BIS": 2, "economy IMF": 2, "economy DBnomics": 2, "economy World Bank": 2, "key current": 2, "key ended": 2, "text value": 4}
EXAMPLES = 4
MONEY_TOLERANCE = 0.0051        # the tables print amounts with two decimals
COUNT_DATE_NOTE = "date of the count: "   # how the item table writes the day of a cover-page share count into its column note
SIX_DECIMALS = 5.1e-7           # the economy table prints six decimals


def place(family: str, key: str) -> int:
    """The keyed place of an entry in its family's order. Pure."""
    return int(hashlib.sha256(f"{SEED_TEXT}|{family}|{key}".encode("utf-8")).hexdigest(), 16)


class Sample:
    """Keeps, for each family, the entries with the smallest keyed places; at most the family's size is held."""

    def __init__(self) -> None:
        self.kept: dict[str, list[tuple[int, str, dict]]] = defaultdict(list)

    def offer(self, family: str, key: str, make_entry) -> None:
        size = SAMPLE_SIZES[family]
        rank = place(family, key)
        kept = self.kept[family]
        if len(kept) < size or rank < kept[-1][0]:
            kept.append((rank, key, make_entry()))
            kept.sort(key=lambda item: item[0])
            del kept[size:]

    def rows(self) -> list[dict]:
        return [{"family": family, "key_of_the_entry": key, **entry} for family in SAMPLE_SIZES for _rank, key, entry in self.kept.get(family, [])]


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def manifest_rows() -> dict[str, dict[str, str]]:
    """{folder and file: address, when fetched, SHA-256 recorded} from the download manifest; the last row of a file wins."""
    rows = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) >= 12 and cells[1].isdigit():
            rows[cells[2].strip("`")] = {"address": cells[5], "when": cells[10], "sha256": cells[11].strip("`")}
    return rows


def number(text: str) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


class Tally:
    def __init__(self, name: str) -> None:
        self.name, self.counts, self.examples = name, Counter(), defaultdict(list)

    def add(self, label: str, example: str = "") -> None:
        self.counts[label] += 1
        if example and len(self.examples[label]) < EXAMPLES:
            self.examples[label].append(example)

    def show(self, verified_labels: tuple[str, ...]) -> int:
        """Prints the counts; returns the number of entries under a label that is not among verified_labels."""
        not_verified = 0
        for label, count in sorted(self.counts.items(), key=lambda item: -item[1]):
            verified = label in verified_labels
            not_verified += 0 if verified else count
            print(f"{self.name} | {'verified' if verified else 'NOT VERIFIED'} | {label} | {count}" + (f" | {'; '.join(self.examples[label])}" if self.examples[label] and not verified else ""))
        return not_verified


# ---------------------------------------------------------------------------------------------------------------- S: the SEC's file of tagged facts

def grouped_by_company(path: Path, opener):
    """(company number, its rows) of a table whose rows of one company stand together."""
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        current, rows = None, []
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["company_number"] != current:
                if rows:
                    yield current, rows
                current, rows = row["company_number"], []
            rows.append(row)
        if rows:
            yield current, rows


CALCULATED_EQUITY = "an equity that stage 6 worked out from the balance sheet of the report; the fact of the row's tag stands in the SEC's file with the other sign, as the row's note says"
# Added 2026-12-01 by Claude Opus 5.5 (decision record, entry 474): two more kinds of value that are no single fact of the file.
PLACED_FROM_TEXT = "a level cell that stage 14 placed from a report's text (column values_read_from_report_text); not in the item table; Checks/check_measure_tables.py, K30, checks it against the reading"
C19_COLUMN = "C19_current_liabilities_from_the_lines_of_the_balance_sheet"   # added 2026-12-01 by Claude Opus 5.5 (decision record, entries 493 and 494)
FROM_THE_LINES = ("a cell of C19, current liabilities from the lines of the balance sheet (stage 14a); not in the item table; Checks/check_measure_tables.py, K31, checks it against the lines that "
                  "`General tools/current_liabilities_from_balance_sheet_lines.py` kept from the SEC's statement data sets; not traced here to those raw files")
CALCULATED_LIABILITY = "a liability that stage 6 calculated from other values of its row (its method says how); not looked up as one fact; Checks/check_measure_tables.py, K25, checks the formula"
CONVERTED_VALUE = "a value that stage 6 converted into the row's currency; the fact stands in the SEC's file in the unit and with the value that the row's note names, with the same tag, end date, date filed and form"
CONVERTED_NOTE = "converted into the currency of the row: the report states "


def part_s(sample: Sample, plant: str | None) -> int:
    builder_spec = importlib.util.spec_from_file_location("build_measure_tables", PROJECT / "General tools" / "build_measure_tables.py")
    builder = importlib.util.module_from_spec(builder_spec)
    sys.modules["build_measure_tables"] = builder
    builder_spec.loader.exec_module(builder)
    levels = list(builder.LEVELS)   # (column of the company table, item of the item table): read as data
    lead = lambda name: re.split(r"[_ ]", name, maxsplit=1)[0]
    print(f"S3 | columns tied to items by the builder's list {len(levels)} | pairs whose column and item do not begin with the same id {sum(lead(column) != lead(item) for column, item in levels)}")

    profit_by_company: dict[str, list[dict]] = defaultdict(list)
    with open(PROFIT_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            profit_by_company[row["company_number"]].append(row)
    level_cells: dict[str, dict[tuple[str, str], str]] = defaultdict(dict)   # company -> {(fiscal year end, column): cell}, filled cells only
    placed_cells: dict[str, set[tuple[str, str]]] = defaultdict(set)          # company -> cells placed from report text (2026-12-01, entry 484); Checks/check_measure_tables.py, K30, checks them
    lines_cells: dict[str, set[tuple[str, str]]] = defaultdict(set)           # company -> cells of C19 (2026-12-01, entry 494); Checks/check_measure_tables.py, K31, checks them
    profit_cells: dict[str, dict[str, tuple[str, str]]] = defaultdict(dict)  # company -> {fiscal year end: (C01 cell, C01 method)}
    company_rows = 0
    with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            company_rows += 1
            if row["C01_net_income"] != "":
                profit_cells[row["company_number"]][row["fiscal_year_end"]] = (row["C01_net_income"], row["C01_method"])
            placed_here = set(row.get("values_read_from_report_text", "").split())   # since 2026-12-01 (entry 484): values that stage 14 placed from report text; they have no row in the item table
            for column, item in levels:
                if row[column] != "":
                    if column == C19_COLUMN:   # since 2026-12-01 (entry 494): C19 comes from the lines of the balance sheet, not from the item table
                        lines_cells[row["company_number"]].add((row["fiscal_year_end"], column))
                        continue
                    if item in placed_here:
                        placed_cells[row["company_number"]].add((row["fiscal_year_end"], column))
                        continue
                    level_cells[row["company_number"]][(row["fiscal_year_end"], column)] = row[column]
    item_of_column = {item: column for column, item in levels}

    s1, s2, s3 = Tally("S1 item values"), Tally("S2 profit"), Tally("S3 company table")
    profit_tags = Counter()
    seen_profit_companies = set()
    started, companies = time.time(), 0
    planted = False
    with zipfile.ZipFile(ARCHIVE) as archive:
        members = set(archive.namelist())

        def facts_of(company: str):
            name = f"CIK{int(company):010d}.json"
            if name not in members:
                return None
            with archive.open(name) as handle:
                return json.load(handle).get("facts", {})

        def check_profit(company: str, facts) -> None:
            rows = profit_by_company.get(company, [])
            seen_profit_companies.add(company)
            wanted = defaultdict(set)
            for row in rows:
                wanted[row["unit"]].add(row["fiscal_year_end"])
            found: dict[tuple[str, str], list[tuple]] = defaultdict(list)
            if facts is not None and wanted:
                for taxonomy, tags in facts.items():
                    for tag, body in tags.items():
                        for unit, unit_facts in body.get("units", {}).items():
                            ends = wanted.get(unit)
                            if not ends:
                                continue
                            for fact in unit_facts:
                                if fact.get("end") in ends:
                                    found[(unit, fact["end"])].append((fact.get("val"), fact.get("filed"), fact.get("form"), taxonomy, tag))
            for row in rows:
                value = float(row["profit"])
                cell = profit_cells.get(company, {}).get(row["fiscal_year_end"])
                if cell is not None:
                    s3.add("the profit cell is the profit table's value and method" if abs(float(cell[0]) - value) <= MONEY_TOLERANCE and cell[1] == row["method"] else "the profit cell differs from the profit table", f"{company} {row['fiscal_year_end']}: {cell} against {row['profit']}, {row['method']}")
                if "calculated" in row["method"]:
                    s2.add("calculated from several facts by the method named in the row; not looked up as one fact")
                    continue
                if facts is None:
                    s2.add("the archive has no file for the company", f"{company} {row['fiscal_year_end']}")
                    continue
                candidates = found.get((row["unit"], row["fiscal_year_end"]), [])
                same_value = [c for c in candidates if isinstance(c[0], (int, float)) and abs(c[0] - value) <= MONEY_TOLERANCE]
                exact = [c for c in same_value if c[1] == row["date_filed"] and c[2] == row["form"]]
                if exact:
                    s2.add("a fact with the same unit, end date, value, date filed and form stands in the SEC's file")
                    for tag in sorted({f"{c[3]}:{c[4]}" for c in exact}):
                        profit_tags[(row["method"], tag)] += 1
                    sample.offer("profit", f"{company}|{row['fiscal_year_end']}", lambda row=row, exact=exact: {"table": PROFIT_TABLE.name, "entry": f"company {company}, fiscal year end {row['fiscal_year_end']}, profit {row['profit']} {row['unit']}, method {row['method']}, filed {row['date_filed']} on form {row['form']}",
                                                                                                    "raw_file": "SEC company facts/companyfacts.zip", "member_or_place": f"CIK{int(company):010d}.json", "raw_record": "; ".join(sorted({f'{c[3]}:{c[4]} val {c[0]} filed {c[1]} form {c[2]}' for c in exact})),
                                                                                                    "verdict": "equal", "what_to_ask_the_source": f"sec-concept|{int(company)}|{exact[0][3]}|{exact[0][4]}|{row['unit']}|{row['fiscal_year_end']}|{row['profit']}|{row['date_filed']}|{row['form']}"})
                elif same_value:
                    s2.add("the value stands with the unit and end date, but only under another filing date or form", f"{company} {row['fiscal_year_end']} {row['profit']}")
                else:
                    s2.add("no fact with that unit, end date and value", f"{company} {row['fiscal_year_end']} {row['profit']} {row['unit']} {row['method']}")

        for company, rows in grouped_by_company(ITEM_TABLE, gzip.open):
            companies += 1
            facts = facts_of(company)
            cells = level_cells.get(company, {})
            matched_cells = set()
            for row in rows:
                value = float(row["value"])
                if plant == "item-value" and not planted:
                    value, planted = value + 1000.0, True
                column = item_of_column.get(row["item"])
                if column is not None:
                    cell = cells.get((row["fiscal_year_end"], column))
                    if cell is None:
                        s3.add("an item value has no cell in the company table", f"{company} {row['fiscal_year_end']} {row['item']}")
                    else:
                        matched_cells.add((row["fiscal_year_end"], column))
                        s3.add("a level cell is the item table's value" if abs(float(cell) - float(row["value"])) <= MONEY_TOLERANCE else "a level cell differs from the item table", f"{company} {row['fiscal_year_end']} {column}: {cell} against {row['value']}")
                if facts is None:
                    s1.add("the archive has no file for the company", f"{company}")
                    continue
                if (row["item"] in ("H03", "C17", "C18") and row["method"].startswith("calculated")) or (row["item"] in ("B04", "B05") and row["method"].startswith("approximated")):
                    s1.add(CALCULATED_LIABILITY)   # C17 calculated (option A) and the approximated split (option F) added 2026-12-01 (entry 479); K25 and K27 of Checks/check_measure_tables.py check their formulas; the split's items are B04 and B05 since 21:07 (entry 491)
                    continue
                if row["note"].startswith(CONVERTED_NOTE):
                    stated_value, stated_unit = row["note"][len(CONVERTED_NOTE):].split(";")[0].split(" ")
                    stated_facts = facts.get(row["taxonomy"], {}).get(row["tag"], {}).get("units", {}).get(stated_unit, [])
                    found_stated = [fact for fact in stated_facts if fact.get("end") == row["fiscal_year_end"] and isinstance(fact.get("val"), (int, float)) and abs(fact["val"] - float(stated_value)) <= MONEY_TOLERANCE
                                    and fact.get("filed") == row["date_filed"] and fact.get("form") == row["form"]]
                    s1.add(CONVERTED_VALUE if found_stated else "a value that stage 6 converted, and no fact with the unit and value of its note stands in the SEC's file", f"{company} {row['fiscal_year_end']} {row['item']} {row['note'][:80]}")
                    continue
                unit_facts = facts.get(row["taxonomy"], {}).get(row["tag"], {}).get("units", {}).get(row["unit"])
                if unit_facts is None:
                    s1.add("the company's file has no facts under that taxonomy, tag and unit", f"{company} {row['taxonomy']}:{row['tag']} [{row['unit']}]")
                    continue
                # The share count of the cover page is a fact dated on the day of the count, near the filing, not on the fiscal year end; the item table keeps that day in its column note.
                end_date = row["note"][len(COUNT_DATE_NOTE):] if row["note"].startswith(COUNT_DATE_NOTE) else row["fiscal_year_end"]
                at_end = [fact for fact in unit_facts if fact.get("end") == end_date]
                if row["method"].startswith("calculated: total assets less total liabilities"):
                    # Added 2026-12-01 (decision record, entry 465): stage 6 works an equity out from the balance sheet of the report where the tagged equity has the size of that amount and the other sign.
                    # Such a value is no fact of the file; what the file must hold is the fact of the row's tag with the other sign, filed on the row's date with the row's form, as the row's note says.
                    turned = [fact for fact in at_end if isinstance(fact.get("val"), (int, float)) and abs(fact["val"] + value) <= MONEY_TOLERANCE and fact.get("filed") == row["date_filed"] and fact.get("form") == row["form"]]
                    s1.add(CALCULATED_EQUITY if turned else "an equity that stage 6 worked out, and no fact of the row's tag with the other sign stands in the SEC's file", f"{company} {row['fiscal_year_end']} {row['item']} {row['value']}")
                    continue
                same_value = [fact for fact in at_end if isinstance(fact.get("val"), (int, float)) and abs(fact["val"] - value) <= MONEY_TOLERANCE]
                exact = [fact for fact in same_value if fact.get("filed") == row["date_filed"] and fact.get("form") == row["form"]]
                if exact:
                    s1.add("the fact stands in the SEC's file with the same tag, unit, end date, value, date filed and form")
                    sample.offer("item value", f"{company}|{row['fiscal_year_end']}|{row['item']}", lambda row=row, exact=exact: {"table": ITEM_TABLE.name, "entry": f"company {company}, fiscal year end {row['fiscal_year_end']}, item {row['item']}, value {row['value']} {row['unit']}, tag {row['taxonomy']}:{row['tag']}, filed {row['date_filed']} on form {row['form']}",
                                                                                                             "raw_file": "SEC company facts/companyfacts.zip", "member_or_place": f"CIK{int(company):010d}.json", "raw_record": json.dumps(exact[0], sort_keys=True),
                                                                                                             "verdict": "equal", "what_to_ask_the_source": f"sec-concept|{int(company)}|{row['taxonomy']}|{row['tag']}|{row['unit']}|{end_date}|{row['value']}|{row['date_filed']}|{row['form']}"})
                elif same_value:
                    s1.add("the value stands with tag, unit and end date, but only under another filing date or form", f"{company} {row['fiscal_year_end']} {row['item']} {row['value']}: table {row['date_filed']} {row['form']}, file {[(fact.get('filed'), fact.get('form')) for fact in same_value][:3]}")
                elif at_end:
                    s1.add("tag, unit and end date stand, but with another value", f"{company} {row['fiscal_year_end']} {row['item']} table {row['value']}, file {[fact.get('val') for fact in at_end][:4]}")
                else:
                    s1.add("no fact with that tag, unit and end date", f"{company} {row['fiscal_year_end']} {row['item']} {row['taxonomy']}:{row['tag']}")
            for (fiscal_year_end, column) in cells:
                if (fiscal_year_end, column) not in matched_cells:
                    s3.add("a level cell of the company table has no row in the item table", f"{company} {fiscal_year_end} {column}")
            check_profit(company, facts)
            if companies % 3000 == 0:
                print(f"S | progress | companies read {companies} | seconds {time.time() - started:.0f}", flush=True)
        for company in sorted(set(profit_by_company) - seen_profit_companies, key=int):   # companies with a profit row and no item row
            check_profit(company, facts_of(company))
    print(f"S | companies of the item table {companies} | rows of the company table {company_rows} | companies of the profit table {len(profit_by_company)} | seconds {time.time() - started:.0f}")
    not_verified = s1.show(("the fact stands in the SEC's file with the same tag, unit, end date, value, date filed and form", CALCULATED_EQUITY, CALCULATED_LIABILITY, CONVERTED_VALUE))
    not_verified += s2.show(("a fact with the same unit, end date, value, date filed and form stands in the SEC's file", "calculated from several facts by the method named in the row; not looked up as one fact"))
    for company, cells in placed_cells.items():
        for _cell in cells:
            s3.add(PLACED_FROM_TEXT)
    for company, cells in lines_cells.items():
        for _cell in cells:
            s3.add(FROM_THE_LINES)
    not_verified += s3.show(("the profit cell is the profit table's value and method", "a level cell is the item table's value", PLACED_FROM_TEXT, FROM_THE_LINES))
    by_method = defaultdict(list)
    for (method, tag), count in sorted(profit_tags.items(), key=lambda item: -item[1]):
        by_method[method].append(f"{tag} {count}")
    for method in sorted(by_method):
        print(f"S2 profit | tags under which the fact of a row stands | {method} | {'; '.join(by_method[method][:6])}")
    return not_verified


# ---------------------------------------------------------------------------------------------------------------- E: the raw economy files

def plain_period(text: str) -> str:
    """One form for the periods of all sources: 2000, 2000-Q1, 2000-01. Pure."""
    text = text.strip()
    match = re.fullmatch(r"(\d{4})-?Q([1-4])", text)
    if match:
        return f"{match.group(1)}-Q{match.group(2)}"
    match = re.fullmatch(r"(\d{4})-?M(\d{2})", text)
    if match:
        return f"{match.group(1)}-{match.group(2)}"
    return text


def find_raw_file(name: str) -> Path | None:
    for folder in ("BEA", "BIS", "IMF", "World Bank", "DBnomics"):
        if (DOWNLOADS / folder / name).is_file():
            return DOWNLOADS / folder / name
    return None


def bea_index(path: Path) -> dict[tuple[str, str], float]:
    """{(series code, period): value} of one of the BEA's flat files (lines: code, period, value with separators of thousands in quotes)."""
    index = {}
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            if len(row) == 3:
                value = number(row[2].replace(",", ""))
                if value is not None:
                    index[(row[0], plain_period(row[1]))] = value
    return index


def bis_index(path: Path) -> dict[tuple[str, str], list[tuple[float, dict]]]:
    """{(area, period): [(value, the whole row)]} of a BIS file in the SDMX form of CSV."""
    index = defaultdict(list)
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            value = number(row.get("OBS_VALUE", ""))
            area = row.get("REF_AREA") or row.get("BORROWERS_CTY") or ""
            if value is not None and area:
                index[(area, plain_period(row.get("TIME_PERIOD", "")))].append((value, row))
    return index


# Which attribute of a series each part of the table's series name stands for, by the beginning of the raw file's name. The table's names are put together so by the builder (its text says so);
# the lookup itself is done here: a raw series must have exactly these values in exactly these attributes.
IMF_NAME_PARTS = (("quarterly accounts", ("INDICATOR", "PRICE_TYPE", "S_ADJUSTMENT", "TYPE_OF_TRANSFORMATION")), ("labor statistics", ("INDICATOR", "TYPE_OF_TRANSFORMATION", "FREQUENCY")),
                  ("WEO ", ("INDICATOR",)), ("Global Debt Database", ("INDICATOR",)))


def imf_index(path: Path) -> dict[tuple[str, str], list[tuple[float, dict]]]:
    """{(the attribute COUNTRY of the series, period): [(value, the attributes of the series)]} of an IMF file (SDMX 2.1, structure-specific)."""
    index = defaultdict(list)
    series_attributes: dict[str, str] = {}
    for event, element in ElementTree.iterparse(path, events=("start", "end")):
        tag = element.tag.rsplit("}", 1)[-1]
        if event == "start" and tag == "Series":
            series_attributes = dict(element.attrib)
        elif event == "end" and tag == "Obs":
            value = number(element.attrib.get("OBS_VALUE", ""))
            if value is not None:
                period = plain_period(element.attrib.get("TIME_PERIOD", ""))
                index[(series_attributes.get("COUNTRY", ""), period)].append((value, series_attributes))
            element.clear()
        elif event == "end" and tag == "Series":
            element.clear()
    return index


def dbnomics_index(path: Path) -> dict[tuple[str, str], float]:
    """{(series code, period): value} of a page of series values as DBnomics sends it."""
    index = {}
    data = json.loads(path.read_text(encoding="utf-8"))
    for doc in data.get("series", {}).get("docs", []):
        for period, value in zip(doc.get("period", []), doc.get("value", [])):
            if isinstance(value, (int, float)):
                index[(doc.get("series_code", ""), plain_period(str(period)))] = float(value)
    return index


def world_bank_index(path: Path) -> dict[tuple[str, str, str], float]:
    """{(indicator, three-letter code of the area, period): value} of an answer of the World Bank's Indicators interface."""
    index = {}
    data = json.loads(path.read_text(encoding="utf-8"))
    for record in data[1] if isinstance(data, list) and len(data) > 1 and data[1] else []:
        if isinstance(record.get("value"), (int, float)):
            index[(record["indicator"]["id"], record.get("countryiso3code", ""), plain_period(str(record.get("date", ""))))] = float(record["value"])
    return index


def code_tokens(series: str) -> list[str]:
    """The parts of a series name that are codes (capitals, digits and underscores, at least two characters). Pure."""
    return [token for token in re.split(r"[ .,]+", series) if re.fullmatch(r"[A-Z0-9_]{2,}", token)]


def part_e(sample: Sample, plant: str | None) -> int:
    by_file: dict[str, list[dict]] = defaultdict(list)
    computed: list[dict] = []
    with open(ECONOMY_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            (computed if "computed here" in row["source"] else by_file[row["file"]]).append(row)
    tally = Tally("E economy measures")
    manifest = manifest_rows()
    planted = False
    bea_monthly = bea_quarterly = None
    bls_nominal: dict[tuple[str, str], float] = {}
    for name in sorted(by_file):
        rows = by_file[name]
        path = find_raw_file(name)
        if path is None:
            for row in rows:
                tally.add("the raw file named in the row is not on disk", name)
            continue
        folder = path.parent.name
        family = f"economy {folder}"
        if folder == "BEA":
            index = bea_index(path)
            if name == "NipaDataM.txt":
                bea_monthly = index
            else:
                bea_quarterly = index
        elif folder == "BIS":
            index = bis_index(path)
        elif folder == "IMF":
            index = imf_index(path)
        elif folder == "DBnomics":
            index = dbnomics_index(path)
            if " BLS " in name:
                bls_nominal.update(index)
        else:
            index = world_bank_index(path)
        for row in rows:
            stated = float(row["value"])
            if plant == "economy-value" and not planted:
                stated, planted = stated + 1.0, True
            period, area, series = row["period"], row["area_code_of_the_source"], row["series"]
            close = lambda raw: abs(raw - stated) <= SIX_DECIMALS + 1e-12 * abs(raw)
            if folder == "BEA":
                raw = index.get((series, period))
                verdict, record = ("equal", f"{series},{period},{raw}") if raw is not None and close(raw) else ("the raw file has another value" if raw is not None else "the raw file has no observation of that series and period", f"{raw}")
            elif folder == "DBnomics":
                raw = index.get((series, period))
                verdict, record = ("equal", f"series {series}, period {period}, value {raw}") if raw is not None and close(raw) else ("the raw file has another value" if raw is not None else "the raw file has no observation of that series and period", f"{raw}")
            elif folder == "World Bank":
                raw = index.get((series, area, period))
                verdict, record = ("equal", f"indicator {series}, area {area}, date {period}, value {raw}") if raw is not None and close(raw) else ("the raw file has another value" if raw is not None else "the raw file has no observation of that indicator, area and period", f"{raw}")
            else:   # BIS and IMF: observations are found by area and period; the series is settled by the codes in its name
                candidates = index.get((area, period), [])
                tokens = code_tokens(series)
                if folder == "IMF":
                    names = next((parts for beginning, parts in IMF_NAME_PARTS if name.startswith(beginning)), None)
                    parts_of_the_name = series.split(".")
                    of_the_series = [] if names is None or len(names) != len(parts_of_the_name) else [c for c in candidates if all(c[1].get(attribute) == part for attribute, part in zip(names, parts_of_the_name))]
                else:
                    of_the_series = [c for c in candidates if all(token in set(c[1].values()) for token in tokens)]
                equal = [c for c in of_the_series if close(c[0])]
                if equal and len(of_the_series) == 1:
                    verdict, record = "equal", json.dumps({key: value for key, value in equal[0][1].items() if value and key not in ("TITLE", "TITLE_TS", "COMPILATION", "SUPP_INFO_BREAKS", "SOURCE_REF")}, sort_keys=True)[:600]
                elif equal:
                    verdict, record = "equal to one of several observations that carry the codes of the series name", f"{len(of_the_series)} observations"
                elif of_the_series:
                    verdict, record = "the raw file has another value", f"{[c[0] for c in of_the_series][:4]}"
                elif any(close(c[0]) for c in candidates):
                    verdict, record = "the value stands for that area and period, but not under the codes of the series name", f"{tokens}"
                else:
                    verdict, record = "the raw file has no observation of that area and period", ""
            tally.add(f"{folder}: {verdict}", "" if verdict == "equal" else f"{row['measure']} {row['source']} {area} {series} {period}: table {row['value']}, raw {record[:120]}")
            if verdict == "equal":
                relative = f"{folder}/{name}"
                sample.offer(family, f"{row['measure']}|{row['source']}|{area}|{series}|{period}", lambda row=row, record=record, relative=relative: {
                    "table": ECONOMY_TABLE.name, "entry": f"measure {row['measure']}, source {row['source']}, economy {row['economy']} (area code {row['area_code_of_the_source']}), series {row['series']}, period {row['period']}, value {row['value']} [{row['unit']}]",
                    "raw_file": relative, "member_or_place": "", "raw_record": record, "verdict": "equal",
                    "what_to_ask_the_source": f"economy|{relative}|{row['area_code_of_the_source']}|{row['series']}|{row['period']}|{row['value']}"})
    # the rows that the builder computed: computed again here by the rule in the builder's text
    if computed and (bea_monthly is None or bea_quarterly is None):
        bea_monthly = bea_monthly or bea_index(DOWNLOADS / "BEA" / "NipaDataM.txt")
        bea_quarterly = bea_quarterly or bea_index(DOWNLOADS / "BEA" / "NipaDataQ.txt")

    def quarterly_mean(code: str, period: str) -> float | None:
        year, quarter = period[:4], int(period[-1])
        months = [bea_monthly.get((code, f"{year}-{month:02d}")) for month in range(3 * quarter - 2, 3 * quarter + 1)]
        return None if any(value is None for value in months) else sum(months) / 3

    for row in computed:
        stated, series, period = float(row["value"]), row["series"], row["period"]
        again = None
        if " - " in series:
            first, second = series.split(" - ")
            a, b = bea_quarterly.get((first, period)), bea_quarterly.get((second, period))
            again = None if a is None or b is None else a - b
            rule = "difference of two series of the BEA's quarterly file"
        elif series.endswith(", by the quarter"):
            again = quarterly_mean(series.split(",")[0], period)
            rule = "mean of the three months of the quarter"
        elif " made real with " in series:
            nominal_code, index_code = series.split(" made real with ")
            nominal, index_value = bls_nominal.get((nominal_code, period)), quarterly_mean(index_code, period)
            again = None if nominal is None or index_value is None else nominal * 100 / index_value
            rule = "nominal value x 100 / the mean of the price index over the quarter"
        else:
            rule = "a rule this program does not know"
        if again is None:
            tally.add(f"computed here: could not be computed again ({rule})", f"{series} {period}")
        elif abs(again - stated) <= SIX_DECIMALS + 1e-9 * abs(again):
            tally.add(f"computed here: equal to the value computed again ({rule})")
        else:
            tally.add(f"computed here: differs from the value computed again ({rule})", f"{series} {period}: table {row['value']}, computed again {again:.6f}")
    verified = tuple(label for label in tally.counts if label.endswith(": equal") or label.startswith("computed here: equal"))
    return tally.show(verified)


# ---------------------------------------------------------------------------------------------------------------- K: the key from symbols to companies

def part_k(sample: Sample, plant: str | None) -> int:
    listed = {(str(row[0]), str(row[2]).upper()): (row[1], row[3]) for row in json.loads(SEC_TICKERS.read_text(encoding="utf-8"))["data"]}
    delisted = defaultdict(list)
    with open(DELISTED, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            delisted[row["symbol"].upper()].append(row)
    tally = Tally("K symbol key")
    planted_current = planted_ended = False
    with open(KEY_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            symbol, company = row["symbol"].upper(), row["company_number"]
            # The planted error changes what the lookup of each kind of row looks at: the company number of the first current row, and the last trading date of the first ended row.
            # (The first form of this planted error changed the company number of the first row of the key, an ended one. The lookup of an ended row does not use the company number, because no raw file states it, so that trial reported nothing.)
            if plant == "key-row" and row["state"] == "current" and not planted_current:
                company, planted_current = company + "9", True
            if plant == "key-row" and row["state"] != "current" and not planted_ended:
                row, planted_ended = {**row, "last_trading_date": "1999-01-01"}, True
            if row["state"] == "current":
                found = listed.get((company, symbol))
                if found is None:
                    tally.add("current: the SEC's list has no row with that symbol and company number", f"{row['symbol']} {row['company_number']}")
                elif (found[1] or "") != row["exchange"]:
                    tally.add("current: symbol and company number stand in the SEC's list; the exchange is written otherwise", f"{row['symbol']}: key {row['exchange']!r}, list {found[1]!r}")
                else:
                    tally.add("current: symbol, company number and exchange stand in the SEC's list of tickers")
                    sample.offer("key current", f"{row['symbol']}|{row['company_number']}", lambda row=row, found=found: {"table": KEY_TABLE.name, "entry": f"symbol {row['symbol']}, state current, company {row['company_number']}, exchange {row['exchange']}", "raw_file": "SEC company lists/company_tickers_exchange.json",
                                                                                                        "member_or_place": "", "raw_record": json.dumps([int(row["company_number"]), found[0], row["symbol"], found[1]]), "verdict": "equal", "what_to_ask_the_source": f"sec-tickers|{row['company_number']}|{row['symbol']}"})
            else:
                same = [r for r in delisted.get(symbol, []) if r["name"] == row["name_in_source"] and r["ipoDate"] == row["first_trading_date"] and r["delistingDate"] == row["last_trading_date"]]
                if same:
                    tally.add("ended: symbol, name and both dates stand in the second provider's list of delisted stocks")
                    sample.offer("key ended", f"{row['symbol']}|{row['company_number']}", lambda row=row, same=same: {"table": KEY_TABLE.name, "entry": f"symbol {row['symbol']}, state ended, company {row['company_number']}, name {row['name_in_source']}, traded {row['first_trading_date']} to {row['last_trading_date']}",
                                                                                                    "raw_file": "Alpha Vantage/listing status delisted (second request).csv", "member_or_place": "", "raw_record": ",".join(same[0].values()), "verdict": "equal", "what_to_ask_the_source": "not asked again: the second provider allowed no request"})
                else:
                    tally.add("ended: the list of delisted stocks has no row with that symbol, name and dates", f"{row['symbol']} {row['name_in_source']} {row['first_trading_date']} {row['last_trading_date']}")
    return tally.show(("current: symbol, company number and exchange stand in the SEC's list of tickers", "ended: symbol, name and both dates stand in the second provider's list of delisted stocks"))


# ---------------------------------------------------------------------------------------------------------------- T: values read from report text

def printed_forms(number_text: str) -> list[str]:
    """The forms under which a number can stand in a report: its digits plain and with commas between groups of three; a sign and a decimal part are kept apart. Pure."""
    digits = number_text.lstrip("+-")
    whole, _, decimals = digits.partition(".")
    grouped = f"{int(whole):,}" if whole.isdigit() else whole
    tail = f".{decimals}" if decimals else ""
    return list(dict.fromkeys([grouped + tail, whole + tail]))


def part_t(sample: Sample, plant: str | None) -> int:
    texts = {}
    for path in TEXT_FOLDERS.rglob("texts/*.txt"):
        texts.setdefault(path.stem, path)
    rows_by_company: dict[str, list[dict]] = defaultdict(list)
    with open(TEXT_VALUES, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            rows_by_company[row["company_number"]].append(row)
    tally = Tally("T values from report text")
    planted = False
    for company, rows in rows_by_company.items():
        path = texts.get(company)
        text = path.read_text(encoding="utf-8", errors="replace") if path is not None else None
        for row in rows:
            printed = row["number_with_its_sign"]
            corrected = row["note"].startswith("corrected from ")   # since 2026-11-30 a value can carry a number from the student's table of corrections; the number that was read from the report is then the one to search for
            if corrected:
                printed = row["note"][len("corrected from "):].split(" to ", 1)[0]
            if printed == "":
                tally.add("a row without a number (a legitimate missing item or an answer without a value)")
                continue
            if plant == "text-number" and not planted:
                printed, planted = printed + "731", True
            if text is None:
                tally.add("no text file of the company's report was found", company)
                continue
            found = next((form for form in printed_forms(printed) if re.search(rf"(?<![\d.,]){re.escape(form)}(?![\d]|[.,]\d)", text)), None)
            loose = None
            if found is None and not set(printed.lstrip('+-')) <= {"0", "."}:
                match = re.search(r"(?<!\d)" + r"[ \u00a0,]{0,3}".join(re.escape(character) for character in printed.lstrip("+-")) + r"(?!\d)", text)
                loose = match.group(0) if match else None
            if found is None and set(printed.lstrip('+-')) <= {"0", "."}:
                tally.add("the number is zero; a zero is not searched for")
            elif corrected and (found is not None or loose is not None):
                tally.add("a value corrected by the student's table of corrections: the number that was read stands in the text, the table holds the corrected one", f"{company} {row['item']}: read {printed}, corrected to {row['number_with_its_sign']}")
            elif found is None and loose is not None:
                tally.add("the digits stand in the text with other separators (blanks, a comma in another place, or a decimal part after them)", f"{company} {row['item']} {row['number_with_its_sign']}: the text prints {loose!r}")
            elif found is not None:
                tally.add("the number stands in the text of the company's report")
                sample.offer("text value", f"{company}|{row['item']}|{row['year']}", lambda row=row, found=found, path=path: {"table": TEXT_VALUES.name, "entry": f"company {company}, item {row['item']}, number {row['number_with_its_sign']}, scale {row['scale']}, year {row['year']}, source {row['source']}",
                                                                                                                 "raw_file": str(path.relative_to(PROJECT)), "member_or_place": "", "raw_record": f"the text holds {found!r}", "verdict": "the number stands in the text", "what_to_ask_the_source": "not asked again"})
            else:
                tally.add("the number was not found in the text as printed here", f"{company} {row['item']} {row['number_with_its_sign']} ({row['source'][:30]})")
    for label in ("the digits stand in the text with other separators (blanks, a comma in another place, or a decimal part after them)",):
        for example in tally.examples.get(label, []):
            print(f"T values from report text | example | {label} | {example}")
    return tally.show(("the number stands in the text of the company's report", "a row without a number (a legitimate missing item or an answer without a value)", "the number is zero; a zero is not searched for",
                       "the digits stand in the text with other separators (blanks, a comma in another place, or a decimal part after them)",
                       "a value corrected by the student's table of corrections: the number that was read stands in the text, the table holds the corrected one"))


# ---------------------------------------------------------------------------------------------------------------- P: a sample of price rows

def part_p(sample: Sample) -> int:
    """Price rows were compared with their files, every row, by `check_columns.py` of this folder; here a sample is drawn for the trace."""
    spec = importlib.util.spec_from_file_location("check_columns", HERE / "check_columns.py")
    columns = importlib.util.module_from_spec(spec)
    sys.modules["check_columns"] = columns
    spec.loader.exec_module(columns)
    pairs = {}
    with open(PAIRS_TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            pairs[(row["company_number"], row["symbol"], row["provider"])] = row["file"]
    with gzip.open(PRICE_TABLE, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            sample.offer("price", f"{row['company_number']}|{row['symbol']}|{row['month']}", lambda row=row: dict(row))
    faults = 0
    for position, (rank, key, row) in enumerate(sample.kept["price"]):
        name = pairs[(row["company_number"], row["symbol"], row["provider"])]
        _kind, _findings, by_date = columns.check_price_file(row["provider"], DOWNLOADS / row["provider"] / name, None)
        raw = by_date.get(row["date"])
        names = ("close", "adjClose", "divCash", "splitFactor") if row["provider"] == "Tiingo" else ("close", "adjusted close", "dividend amount")
        equal = raw is not None and all(abs(float(row[column]) - float(raw[raw_name])) <= SIX_DECIMALS + 1e-9 * abs(float(raw[raw_name])) for column, raw_name in zip(("price_as_traded", "adjusted_price", "dividend_cash", "split_factor"), names))
        faults += not equal
        sample.kept["price"][position] = (rank, key, {"table": PRICE_TABLE.name, "entry": f"company {row['company_number']}, symbol {row['symbol']}, provider {row['provider']}, month {row['month']}, date {row['date']}, traded price {row['price_as_traded']}, adjusted price {row['adjusted_price']}, dividend {row['dividend_cash']}, split factor {row['split_factor']}",
                                                     "raw_file": f"{row['provider']}/{name}", "member_or_place": f"the row of {row['date']}", "raw_record": "no row of that date" if raw is None else ",".join(f"{key}={value}" for key, value in raw.items()),
                                                     "verdict": "equal" if equal else "DIFFERS", "what_to_ask_the_source": f"price|{row['provider']}|{row['symbol']}|{row['date']}|{name}"})
    print(f"P sample of price rows | drawn {len(sample.kept['price'])} | not equal to the row of the price file {faults}")
    return faults


def without_the_providers_values(row: dict) -> dict:
    """The row of the sample as it may stand in git: for a price row the values of the provider are taken out of the entry and of the raw record. Pure."""
    if row["family"] != "price":
        return dict(row)
    return {**row, "entry": re.sub(r", traded price .*$", "", row["entry"]) + f" ({VALUES_LEFT_OUT})", "raw_record": VALUES_LEFT_OUT}


def write_samples(rows: list[dict]) -> None:
    FULL_SAMPLE_FILE.parent.mkdir(parents=True, exist_ok=True)
    for target, shown in ((FULL_SAMPLE_FILE, rows), (SAMPLE_FILE, [without_the_providers_values(row) for row in rows])):
        with open(target, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=SAMPLE_COLUMNS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(shown)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--copy-for-git-only", action="store_true", help="run no check: read the sample with the providers' values and write the copy without them")
    parser.add_argument("--parts", default="S,E,K,T,P")
    parser.add_argument("--plant-error", choices=("item-value", "economy-value", "key-row", "text-number"))
    arguments = parser.parse_args(argv)
    csv.field_size_limit(10 ** 8)
    if arguments.copy_for_git_only:
        with open(FULL_SAMPLE_FILE, encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        write_samples(rows)
        print(f"sample | copy without the price providers' values written to {SAMPLE_FILE.name} | rows {len(rows)} | price rows {sum(row['family'] == 'price' for row in rows)}")
        return 0
    parts = [part.strip() for part in arguments.parts.split(",")]
    sample = Sample()
    not_verified = 0
    print(f"seed text of the sample | {SEED_TEXT}")
    if "P" in parts:
        not_verified += part_p(sample)
    if "K" in parts:
        not_verified += part_k(sample, arguments.plant_error)
    if "T" in parts:
        not_verified += part_t(sample, arguments.plant_error)
    if "E" in parts:
        not_verified += part_e(sample, arguments.plant_error)
    if "S" in parts:
        not_verified += part_s(sample, arguments.plant_error)
    rows = sample.rows()
    manifest = manifest_rows()
    hashes: dict[str, str] = {}
    for row in rows:
        entry = manifest.get(row["raw_file"])
        row["address_in_the_download_manifest"] = entry["address"] if entry else "the file is not in the download manifest (it is not a download: a text written from a filing)"
        row["fetched_at"] = entry["when"] if entry else ""
        if entry and row["raw_file"] not in hashes:
            hashes[row["raw_file"]] = sha256_of(DOWNLOADS / row["raw_file"])
        row["file_has_the_hash_recorded_at_its_download"] = "" if not entry else ("yes" if hashes[row["raw_file"]] == entry["sha256"] else "NO")
    print(f"sample | entries drawn {len(rows)} | by family {dict(Counter(row['family'] for row in rows))} | with a row in the download manifest {sum(bool(row['fetched_at']) for row in rows)} | whose file has the recorded hash {sum(row['file_has_the_hash_recorded_at_its_download'] == 'yes' for row in rows)}")
    if arguments.plant_error is None and parts == ["S", "E", "K", "T", "P"] and rows:
        write_samples(rows)
        print(f"sample | written to {SAMPLE_FILE.name} and, with the price providers' values, to {FULL_SAMPLE_FILE.relative_to(PROJECT)}")
    print(f"total | entries not verified {not_verified}")
    return 1 if not_verified else 0


if __name__ == "__main__":
    sys.exit(main())

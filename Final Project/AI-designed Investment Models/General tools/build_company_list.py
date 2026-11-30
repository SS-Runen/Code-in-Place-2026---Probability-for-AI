#!/usr/bin/env python3
"""Build two processed tables from downloaded SEC files: the list of companies, and the key from ended stocks to companies.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's rulings of that day (decision record, entries 96,
127, 143 and 145): companies from 2010 on; the lock by company with the industry division as stratum; a key by name
with doubtful matches left out; files read as streams.

Commands
  companies   One row per company that filed a periodic report (forms 10-K, 10-Q, 20-F, 40-F) in any quarter of the
              SEC's index of all filings from 2010 on: first and last such quarter, number of quarters, names used
              (with the quarters in which each name was seen), the first date of a form for leaving an exchange or
              ending registration, and the industry code, country and size category from the SEC's statement files.
  labels      For every statement file on disk, the list of its filings with industry code, country and size category,
              as one small table per quarter under "Processed data/SEC filer labels". Done before "companies".
  key         One row per stock of Alpha Vantage's list of delisted stocks (delisted from 2010 on) and per ticker of
              the SEC's current list. A delisted stock is tied to a company only if its name, in matching form, equals
              a name that exactly one company used in a quarter that overlaps the stock's trading dates.

Every input is read as a stream; archives are not unpacked. Outputs are written into a new folder under
"Processed data" together with a record (inputs with SHA-256, this script's SHA-256, rows, columns). An existing
output is never replaced unless the person running the script passes --overwrite.

Since 2026-11-30 (the student's orders of 20:48 and 21:42; decision record, entries 459 and 461) the command companies writes no row for a company of the list
"Companies left out of the collection.tsv" (stage 6b): such a company is barred from the pipeline, and a list that is built again must not bring it back. The master split is not made again from
a list built this way: its sides were drawn on 2026-11-25, and `split_tool.py take-out` only takes units out of it.

Run:  python -I -B build_company_list.py labels|companies|key [--overwrite]
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOWNLOADS = PROJECT / "Data downloads"
PROCESSED = PROJECT / "Processed data"
INDEX_FOLDER = DOWNLOADS / "SEC full index"
STATEMENT_FOLDER = DOWNLOADS / "SEC financial statement data sets"
FIRST_YEAR = 2010
PERIODIC_FORMS = ("10-K", "10-Q", "20-F", "40-F")
LEAVING_FORMS = ("25", "25-NSE", "15-12B", "15-12G", "15-15D")
MAX_LINES = 5_000_000
MAX_NAMES_PER_COMPANY = 12
LEFT_OUT = PROJECT / "Companies left out of the collection.tsv"   # the list of stage 6b; an absent file is an empty list
NAME_WORDS_DROPPED = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "LLC", "LP", "SA", "NV", "AG", "THE",
                      "DE", "MD", "NY", "NJ", "CA", "TX", "FL", "OH", "PA", "VA", "MN", "WA", "NEW", "COM", "COMMON", "STOCK", "CLASS", "A", "B",
                      "ADR", "ADS", "ORDINARY", "SHARES", "HOLDINGS", "HOLDING", "GROUP", "TRUST"}
# Divisions of the U.S. Standard Industrial Classification by the first two digits of the code.
DIVISIONS = (("farming, forestry, fishing", 1, 9), ("mining", 10, 14), ("construction", 15, 17), ("manufacturing", 20, 39),
             ("transport and utilities", 40, 49), ("wholesale trade", 50, 51), ("retail trade", 52, 59),
             ("finance, insurance, real estate", 60, 67), ("services", 70, 89), ("public administration and other", 90, 99))


def name_key(name: str) -> str:
    """The matching form of a company name: upper case, signs removed, "&" read as "and", common endings and share words dropped."""
    words = re.sub(r"[^A-Z0-9 ]", " ", name.upper().replace("&", " AND ")).split()
    return " ".join(word for word in words if word not in NAME_WORDS_DROPPED)


def division_of(code: str) -> str:
    """The industry division of a four-digit industry code; 'no code' if there is none or it is outside the ranges."""
    if not code.strip().isdigit():
        return "no code"
    two = int(code.strip().zfill(4)[:2])
    for name, low, high in DIVISIONS:
        if low <= two <= high:
            return name
    return "no code"


def quarter_of_file(path: Path) -> str | None:
    """'2015Q1' from 'full-index 2015 QTR1 form.gz'; None for other names."""
    match = re.fullmatch(r"full-index (\d{4}) QTR([1-4]) form\.gz", path.name)
    return f"{match.group(1)}Q{match.group(2)}" if match else None


def quarter_bounds(quarter: str) -> tuple[str, str]:
    """First and last day of a quarter such as '2015Q1', as ISO dates."""
    year, number = int(quarter[:4]), int(quarter[5])
    first = dt.date(year, 3 * number - 2, 1)
    last = dt.date(year + (number == 4), 3 * number % 12 + 1, 1) - dt.timedelta(days=1)
    return first.isoformat(), last.isoformat()


def index_rows(path: Path):
    """Yield (form, company name, company number, date filed) from one index file by form type (fixed-width columns)."""
    started = False
    with gzip.open(path, "rt", encoding="latin-1") as handle:
        for number, line in enumerate(handle):
            if number > MAX_LINES:
                raise ValueError(f"{path.name} has more lines than the limit")
            if line.startswith("-----"):
                started = True
                continue
            if not started or not line.strip():
                continue
            parts = line.rstrip().split()
            if len(parts) >= 4:
                yield line[:12].strip(), line[12:74].strip(), parts[-3], parts[-2]


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def index_files() -> list[tuple[str, Path]]:
    found = []
    for path in sorted(INDEX_FOLDER.glob("full-index * form.gz")):
        quarter = quarter_of_file(path)
        if quarter and int(quarter[:4]) >= FIRST_YEAR:
            found.append((quarter, path))
    return found


def read_companies_from_indexes(files: list[tuple[str, Path]]) -> dict[str, dict]:
    """One entry per company with a periodic report: quarters, names with the quarters each was seen in, first leaving date."""
    companies: dict[str, dict] = {}
    leaving: dict[str, str] = {}
    for quarter, path in files:
        for form, name, company, date in index_rows(path):
            if form in PERIODIC_FORMS:
                entry = companies.setdefault(company, {"first": quarter, "last": quarter, "quarters": set(), "names": {}})
                entry["quarters"].add(quarter)
                entry["last"] = max(entry["last"], quarter)
                entry["first"] = min(entry["first"], quarter)
                seen = entry["names"].get(name)
                if seen:
                    seen[1] = max(seen[1], quarter)
                    seen[0] = min(seen[0], quarter)
                elif len(entry["names"]) < MAX_NAMES_PER_COMPANY:
                    entry["names"][name] = [quarter, quarter]
            elif form in LEAVING_FORMS:
                if company not in leaving or date < leaving[company]:
                    leaving[company] = date
    for company, entry in companies.items():
        entry["first_leaving_form"] = leaving.get(company, "")
    return companies


LABELS_FOLDER = PROCESSED / "SEC filer labels"
LABEL_COLUMNS = ["company_number", "industry_code", "country_of_business_address", "size_category", "form", "date_filed"]


def command_labels(arguments: argparse.Namespace) -> int:
    """For every statement file on disk, write the list of its filings with their labels as a small table, unless that table exists.

    The statement files are large because of their table of numbers; the labels need only the list of filings (sub.txt).
    With these small tables on disk a statement file can be deleted and fetched again later from its recorded address."""
    LABELS_FOLDER.mkdir(parents=True, exist_ok=True)
    written = 0
    for path in sorted(STATEMENT_FOLDER.glob("20??q?.zip")):
        target = LABELS_FOLDER / f"{path.stem}.tsv"
        if target.exists():
            continue
        archive = zipfile.ZipFile(path)
        rows = 0
        with archive.open("sub.txt") as raw, open(target, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(LABEL_COLUMNS + [f"# from {path.name}, SHA-256 {sha256_of(path)}"])
            reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
            for number, row in enumerate(reader):
                if number > MAX_LINES:
                    raise ValueError(f"sub.txt of {path.name} has more lines than the limit")
                writer.writerow([row["cik"].lstrip("0"), row["sic"].strip(), row["countryba"].strip(), row["afs"].strip(), row["form"].strip(), row["filed"].strip(), ""])
                rows += 1
        written += 1
        print(f"written | {target.relative_to(PROJECT)} | filings {rows}")
    print(f"label tables written now | {written} | label tables on disk | {len(list(LABELS_FOLDER.glob('20??q?.tsv')))}")
    return 0


def read_statement_labels() -> tuple[dict[str, dict], list[Path]]:
    """Industry code, country of the business address and size category per company, from the label tables, later quarters first in rank."""
    labels: dict[str, dict] = {}
    files = sorted(LABELS_FOLDER.glob("20??q?.tsv"))
    for path in files:
        with open(path, newline="", encoding="utf-8") as handle:
            for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
                if number > MAX_LINES:
                    raise ValueError(f"{path.name} has more lines than the limit")
                company = row["company_number"]
                previous = labels.get(company, {"sic": "", "country": "", "size": "", "from": ""})
                labels[company] = {"sic": row["industry_code"] or previous["sic"], "country": row["country_of_business_address"] or previous["country"],
                                   "size": row["size_category"] or previous["size"], "from": path.stem if row["industry_code"] else previous["from"]}
    return labels, files


def write_table(folder: Path, name: str, columns: list[str], rows, record: dict, overwrite: bool) -> int:
    """Write a tab-separated table and its record into the folder. Refuses to replace an existing table unless overwrite is true."""
    table = folder / name
    if table.exists() and not overwrite:
        print(f"refused | {table.relative_to(PROJECT)} exists; pass --overwrite to replace it")
        return 2
    folder.mkdir(parents=True, exist_ok=True)
    count = 0
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)
            count += 1
    record.update({"table": name, "columns": columns, "rows": count, "sha256": sha256_of(table), "code": Path(__file__).name,
                   "code_sha256": sha256_of(Path(__file__)), "written": dt.datetime.now().isoformat(timespec="seconds")})
    with open(folder / (name + " record.json"), "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    print(f"written | {table.relative_to(PROJECT)} | rows {count} | sha256 {record['sha256'][:16]}")
    return 0


def left_out_companies(path: Path = LEFT_OUT) -> set[str]:
    """The company numbers of the list of companies left out; an absent file is an empty list."""
    if not path.is_file():
        return set()
    with open(path, newline="", encoding="utf-8") as handle:
        return {row["company_number"] for row in csv.DictReader(handle, delimiter="\t")}


def command_companies(arguments: argparse.Namespace) -> int:
    files = index_files()
    companies = read_companies_from_indexes(files)
    left_out = left_out_companies()
    passed_over = sorted(company for company in companies if company in left_out)
    companies = {company: entry for company, entry in companies.items() if company not in left_out}
    labels, statement_files = read_statement_labels()
    columns = ["company_number", "latest_name", "first_quarter", "last_quarter", "quarters_with_report", "first_leaving_form_date",
               "industry_code", "industry_division", "country_of_business_address", "size_category", "labels_from_statement_file", "names_with_quarters"]

    def rows():
        for company in sorted(companies, key=int):
            entry = companies[company]
            label = labels.get(company, {"sic": "", "country": "", "size": "", "from": ""})
            names = sorted(entry["names"].items(), key=lambda item: item[1][1])
            yield [company, names[-1][0], entry["first"], entry["last"], len(entry["quarters"]), entry["first_leaving_form"], label["sic"],
                   division_of(label["sic"]), label["country"], label["size"], label["from"],
                   " | ".join(f"{name} [{seen[0]} to {seen[1]}]" for name, seen in names)]

    record = {"what": "companies with a periodic report in the SEC's index of all filings, 2010 Q1 onward",
              "inputs": [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for _quarter, path in files]
                        + [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for path in statement_files],
              "quarters": [quarter for quarter, _path in files],
              "companies_of_the_index_that_got_no_row_because_they_are_left_out": len(passed_over), "list_of_companies_left_out_sha256": sha256_of(LEFT_OUT) if LEFT_OUT.is_file() else ""}
    code = write_table(PROCESSED / "Company list", "companies.tsv", columns, rows(), record, arguments.overwrite)
    if code == 0:
        print(f"companies left out | in the index and given no row | {len(passed_over)} | companies in the list of companies left out | {len(left_out)}")
        with_code = sum(1 for company in companies if labels.get(company, {}).get("sic"))
        print(f"companies | {len(companies)} | with an industry code | {with_code} | index files {len(files)} | statement files {len(statement_files)}")
    return code


def read_company_names() -> dict[str, list[tuple[str, str, str]]]:
    """From the company list: matching form of a name -> list of (company number, first day, last day the name was seen)."""
    names: dict[str, list[tuple[str, str, str]]] = {}
    with open(PROCESSED / "Company list" / "companies.tsv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            for part in row["names_with_quarters"].split(" | "):
                match = re.fullmatch(r"(.*) \[(\d{4}Q[1-4]) to (\d{4}Q[1-4])\]", part)
                if not match:
                    continue
                key = name_key(match.group(1))
                if key:
                    names.setdefault(key, []).append((row["company_number"], quarter_bounds(match.group(2))[0], quarter_bounds(match.group(3))[1]))
    return names


def command_key(arguments: argparse.Namespace) -> int:
    company_list = PROCESSED / "Company list" / "companies.tsv"
    if not company_list.exists():
        print("refused | run the command 'companies' first")
        return 2
    names = read_company_names()
    delisted_file = DOWNLOADS / "Alpha Vantage" / "listing status delisted (second request).csv"
    current_file = DOWNLOADS / "SEC company lists" / "company_tickers_exchange.json"
    counts = {"delisted stocks from 2010": 0, "one company": 0, "several companies": 0, "no company": 0, "no name": 0}
    key_rows = []
    with open(delisted_file, newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle)):
            if number > MAX_LINES:
                raise ValueError("the list of delisted stocks has more lines than the limit")
            if row["assetType"] != "Stock" or row["delistingDate"] < f"{FIRST_YEAR}-01-01":
                continue
            counts["delisted stocks from 2010"] += 1
            start = row["ipoDate"] if row["ipoDate"][:4].isdigit() else "0000-00-00"
            key = name_key(row["name"])
            if not key:
                counts["no name"] += 1
                continue
            matches = {company for company, first, last in names.get(key, []) if first <= row["delistingDate"] and last >= start}
            if len(matches) == 1:
                counts["one company"] += 1
                key_rows.append([row["symbol"], "ended", "name match", next(iter(matches)), row["name"], row["ipoDate"], row["delistingDate"], row["exchange"]])
            elif matches:
                counts["several companies"] += 1
            else:
                counts["no company"] += 1
    listing = json.loads(current_file.read_bytes()[:30_000_000])
    position = {name: index for index, name in enumerate(listing["fields"])}
    for row in listing["data"]:
        key_rows.append([str(row[position["ticker"]]), "current", "SEC ticker list", str(row[position["cik"]]), str(row[position["name"]]), "", "", str(row[position["exchange"]] or "")])
    columns = ["symbol", "state", "how_tied", "company_number", "name_in_source", "first_trading_date", "last_trading_date", "exchange"]
    record = {"what": "key from stock symbols to SEC company numbers; ended stocks by name match (exactly one company), current tickers from the SEC's list",
              "inputs": [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for path in (company_list, delisted_file, current_file)],
              "counts": counts, "rule": "name_key() of this script; a match needs the name's quarters to overlap the stock's trading dates; several or no matches are left out"}
    code = write_table(PROCESSED / "Ticker to company key", "key.tsv", columns, key_rows, record, arguments.overwrite)
    if code == 0:
        for label, count in counts.items():
            print(f"count | {label} | {count}")
        print(f"count | current tickers from the SEC's list | {len(listing['data'])}")
    return code


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("companies", "key", "labels"):
        command = commands.add_parser(name)
        command.add_argument("--overwrite", action="store_true", help="replace an existing output table; only the person running the script decides this")
    arguments = parser.parse_args()
    return {"companies": command_companies, "key": command_key, "labels": command_labels}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())

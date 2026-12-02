#!/usr/bin/env python3
"""The home economy of each row of the company table: from the row's own reporting currency and from the business address that the company's filings stated by the day the row's report was filed.

Written by the AI (Claude Fable 5.2) on 2026-12-02 at the student's order of that day (decision record, entry 559): "Work the home economy out for each row if you have the data on disk for it or if
working it out does not require many downloads per company. A home economy applies to all rows for which there was no more up-to-date new home economy."
Until then every row of a company carried one home economy, worked out once from what the company reports now (`Processed data/Collection coverage/`). That column of the company table is left as it
is; this program writes a table of its own beside it. It downloads nothing: both inputs are on disk.

Inputs
  the company table           `Processed data/Tables of measures/company measures by fiscal year.tsv`: for each row its fiscal year end, the day its report was filed, and its reporting currency;
  the SEC filer labels        `Processed data/SEC filer labels/<year>q<quarter>.tsv` (stage 1 of the pipeline, from the SEC's statement files, 2010q1 on): for each company and quarter one filing with
                              the country of the business address that it states, and the day it was filed.

The rule for one row (the AI's rule of 2026-11-27, moved here from the one-off script `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`,
function home_economy; the student has not ruled on its parts):
  1  a reporting currency other than the U.S. dollar: the economy that issues it; for the euro the country of the address if it is a member of the euro area, else XM (euro area, member not known);
  2  else the country of the business address, unless it is a place where companies are only registered (REGISTRATION_PLACES): then the rule gives nothing;
  3  else nothing. Nothing is never a guess: the cell stays empty.
What is new per row (the student's order):
  the currency is the row's own; the address is that of the company's newest label filed on or before the day the row's report was filed. A row whose report was filed before the company's first
  label takes that first label, and the table says so (address_label_against_the_report).
  A row for which the rule gives nothing takes the home economy of the nearest earlier row that has one ("no more up-to-date new home economy"). A row before the company's first row with one takes
  that first one, and the table says so (basis). A company without any stays without.

Output (never into the folder of the tables of measures): `Processed data/Home economy of each row/home economy of each row.tsv`, one row for each row of the company table in its order, and
`record of the home economy of each row.json` (inputs with their SHA-256, the code's SHA-256, counts). Counts of the test side alone are not written (the student's rule of entry 144).

Command: build [--overwrite] [--company-table PATH] [--labels-folder PATH] [--out-folder PATH]
Bounds: a label table is read line by line and refused above MAX_LABEL_ROWS lines; kept are, for each company, the days and countries of its labels (at most one a quarter). The company table is
read one company at a time; it must be in rising order of company number as the builder writes it, otherwise the program stops.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parent
PROCESSED = PROJECT / "Processed data"
COMPANY_TABLE = PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv"
LABELS_FOLDER = PROCESSED / "SEC filer labels"
OUT_FOLDER = PROCESSED / "Home economy of each row"
TABLE_NAME = "home economy of each row.tsv"
RECORD_NAME = "record of the home economy of each row.json"
MAX_LABEL_ROWS = 200_000
MAX_ROWS_OF_A_COMPANY = 2_000
HASH_CHUNK = 1_048_576

CURRENCY_ECONOMY = {"CNY": "CN", "CAD": "CA", "JPY": "JP", "BRL": "BR", "GBP": "GB", "ILS": "IL", "HKD": "HK", "SGD": "SG", "MYR": "MY", "AUD": "AU", "CHF": "CH", "TWD": "TW",
                    "MXN": "MX", "INR": "IN", "KRW": "KR", "ARS": "AR", "ZAR": "ZA", "RUB": "RU", "PEN": "PE", "VND": "VN", "SEK": "SE", "DKK": "DK", "NOK": "NO", "NZD": "NZ",
                    "CLP": "CL", "COP": "CO", "PHP": "PH", "IDR": "ID", "THB": "TH", "TRY": "TR", "PLN": "PL"}
EURO_AREA = {"AT", "BE", "CY", "EE", "FI", "FR", "DE", "GR", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PT", "SK", "SI", "ES", "HR"}
REGISTRATION_PLACES = {"KY", "BM", "VG", "JE", "GG", "IM", "BS", "MH", "PA", "CW", "AN", "MU", "SC", "BZ", "GI", "LI", "MC"}
COLUMNS = ("company_number", "side", "fiscal_year_end", "home_economy_of_the_row", "basis", "address_country_used", "address_label_filed_on", "address_label_against_the_report", "currency_of_the_row",
           "home_economy_in_the_company_table", "compared_with_the_company_table")
LABEL_ON_OR_BEFORE, LABEL_AFTER, NO_LABEL = "filed on or before the row's report", "the company's first label, filed after the row's report", "the company has no label"


def home_economy(address: str, currency: str) -> tuple[str, str]:
    """(home economy, what it rests on) of one address country and one reporting currency, by the rule of this file's description; ('', why) where the rule gives nothing. Pure."""
    if currency and currency != "USD":
        if currency == "EUR":
            return (address, "currency and address") if address in EURO_AREA else ("XM", "currency (euro, member not known)")
        if currency in CURRENCY_ECONOMY:
            return CURRENCY_ECONOMY[currency], "currency"
    if address:
        return ("", "nothing: the address is a place of registration") if address in REGISTRATION_PLACES else (address, "address")
    return "", "nothing: no address and no currency that names an economy"


def address_for(labels: list[tuple[str, str]], day: str) -> tuple[str, str, str]:
    """(country, the day the label was filed, how the label stands against the report) for a report filed on day. labels: (day filed, country) in rising order of the day, countries not empty.
    The newest label filed on or before the day; if there is none, the company's first label; ('', '', NO_LABEL) for a company without labels. Pure."""
    if not labels:
        return "", "", NO_LABEL
    position = bisect.bisect_right(labels, (day, "￿"))
    if position == 0:
        return labels[0][1], labels[0][0], LABEL_AFTER
    return labels[position - 1][1], labels[position - 1][0], LABEL_ON_OR_BEFORE


def rows_with_a_home(rows: list[dict], labels: list[tuple[str, str]]) -> list[dict]:
    """The output rows of one company. rows: its rows of the company table (dicts with company_number, side, fiscal_year_end, date_filed, currency, home_economy), in any order; the output is in the
    order given. A row without a day filed is placed by its fiscal year end. Pure."""
    by_time = sorted(range(len(rows)), key=lambda index: rows[index]["fiscal_year_end"])
    found: dict[int, dict] = {}
    for index in by_time:
        row = rows[index]
        country, label_day, against = address_for(labels, row["date_filed"] or row["fiscal_year_end"])
        home, basis = home_economy(country, row["currency"])
        found[index] = {"company_number": row["company_number"], "side": row["side"], "fiscal_year_end": row["fiscal_year_end"], "home_economy_of_the_row": home, "basis": basis,
                        "address_country_used": country, "address_label_filed_on": label_day, "address_label_against_the_report": against, "currency_of_the_row": row["currency"],
                        "home_economy_in_the_company_table": row["home_economy"]}
    newest: tuple[str, str] | None = None      # (home economy, fiscal year end) of the nearest earlier row that has one of its own
    for index in by_time:
        out = found[index]
        if out["home_economy_of_the_row"]:
            newest = (out["home_economy_of_the_row"], out["fiscal_year_end"])
        elif newest is not None:
            out["home_economy_of_the_row"], out["basis"] = newest[0], f"carried forward from the row of {newest[1]} ({out['basis']})"
    first = next(((found[index]["home_economy_of_the_row"], found[index]["fiscal_year_end"]) for index in by_time if found[index]["home_economy_of_the_row"]), None)
    for index in by_time:
        out = found[index]
        if not out["home_economy_of_the_row"] and first is not None:
            out["home_economy_of_the_row"], out["basis"] = first[0], f"taken from the later row of {first[1]}, because no earlier row has one ({out['basis']})"
        table, here = out["home_economy_in_the_company_table"], out["home_economy_of_the_row"]
        out["compared_with_the_company_table"] = "the same" if here and here == table else "neither has one" if not here and not table else "this row has none" if not here else \
            "the company table has none" if not table else "another"
    return [found[index] for index in range(len(rows))]


def labels_of(folder: Path) -> tuple[dict[str, list[tuple[str, str]]], list[Path]]:
    """{company: [(day filed as YYYY-MM-DD, country)] in rising order of the day} from the label tables of a folder, and the files read. A label without a country or without a day is left out."""
    labels: dict[str, list[tuple[str, str]]] = {}
    files = sorted(folder.glob("20??q?.tsv"))
    for path in files:
        with open(path, encoding="utf-8", newline="") as handle:
            for count, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
                if count > MAX_LABEL_ROWS:
                    raise ValueError(f"{path.name} has more lines than MAX_LABEL_ROWS")
                country, day = (row.get("country_of_business_address") or "").strip(), (row.get("date_filed") or "").strip()
                if country and len(day) == 8 and day.isdigit():
                    labels.setdefault(row["company_number"], []).append((f"{day[:4]}-{day[4:6]}-{day[6:]}", country))
    for found in labels.values():
        found.sort()
    return labels, files


def companies_of(path: Path):
    """Yield (company number, its rows) from the company table, one company at a time; stops if the table is not in rising order of company number."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows: list[dict] = []
        last = -1
        for row in csv.DictReader(handle, delimiter="\t"):
            number = int(row["company_number"])
            if rows and row["company_number"] != rows[0]["company_number"]:
                yield rows[0]["company_number"], rows
                rows = []
            if number < last:
                raise ValueError("the company table is not in rising order of company number")
            last = number
            rows.append({key: row[key] for key in ("company_number", "side", "fiscal_year_end", "date_filed", "currency", "home_economy")})
            if len(rows) > MAX_ROWS_OF_A_COMPANY:
                raise ValueError(f"company {row['company_number']} has more rows than MAX_ROWS_OF_A_COMPANY")
        if rows:
            yield rows[0]["company_number"], rows


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(HASH_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def kind_of_basis(basis: str) -> str:
    """The basis without the fiscal year end and the reason in parentheses that some of them carry, for counting. Pure."""
    for begin in ("carried forward from the row of", "taken from the later row of"):
        if basis.startswith(begin):
            return begin + " ..."
    return basis


def command_build(arguments: argparse.Namespace) -> int:
    company_table, folder, out = Path(arguments.company_table), Path(arguments.labels_folder), Path(arguments.out_folder)
    outputs = [out / TABLE_NAME, out / RECORD_NAME]
    if any(path.exists() for path in outputs) and not arguments.overwrite:
        print("refused | the output table exists; pass --overwrite to replace it")
        return 2
    labels, files = labels_of(folder)
    if not files:
        print(f"refused | no label table in {folder}")
        return 2
    out.mkdir(parents=True, exist_ok=True)
    counts: Counter = Counter()
    with open(outputs[0], "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for company, rows in companies_of(company_table):
            written = rows_with_a_home(rows, labels.get(company, []))
            homes = {row["home_economy_of_the_row"] for row in written if row["home_economy_of_the_row"]}
            for row in written:
                writer.writerow(row)
                for side in ("all rows", f"{row['side']} side"):
                    if side == "test side":
                        continue   # counts of the test side alone are not written: nothing measured there may steer a choice (the student's rule of entry 144)
                    counts[f"{side} | rows"] += 1
                    counts[f"{side} | basis | {kind_of_basis(row['basis'])}"] += 1
                    counts[f"{side} | compared with the company table | {row['compared_with_the_company_table']}"] += 1
                    counts[f"{side} | address label | {row['address_label_against_the_report']}"] += 1
            for side in ("all rows", f"{rows[0]['side']} side"):
                if side != "test side":
                    counts[f"{side} | companies"] += 1
                    counts[f"{side} | companies with {'no' if not homes else 'one' if len(homes) == 1 else 'more than one'} home economy over their rows"] += 1
    record = {"what": "the home economy of each row of the company table, from the row's own currency and the address of the newest label filed by the day of the row's report; see the program's text",
              "counts": dict(sorted(counts.items())), "label_tables": len(files), "first_label_table": files[0].name, "last_label_table": files[-1].name, "companies_with_a_label": len(labels),
              "inputs": [{"file": str(company_table), "sha256": sha256_of(company_table)}] + [{"file": str(path), "sha256": sha256_of(path)} for path in files],
              "code_sha256": {"home_economy_by_row.py": sha256_of(TOOLS / "home_economy_by_row.py")}, "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    outputs[1].write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"label tables | {len(files)} | {files[0].name} to {files[-1].name} | companies with a label | {len(labels)}")
    for label, value in sorted(counts.items()):
        print(f"count | {label} | {value}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The home economy of each row of the company table, from the row's own currency and the address stated by the day its report was filed. Downloads nothing.")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="write the table and its record")
    build.add_argument("--company-table", default=str(COMPANY_TABLE))
    build.add_argument("--labels-folder", default=str(LABELS_FOLDER))
    build.add_argument("--out-folder", default=str(OUT_FOLDER))
    build.add_argument("--overwrite", action="store_true", help="replace an existing output table")
    arguments = parser.parse_args(argv)
    return command_build(arguments)


if __name__ == "__main__":
    sys.exit(main())

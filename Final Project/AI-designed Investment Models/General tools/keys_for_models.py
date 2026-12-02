#!/usr/bin/env python3
"""The table of keys for models: for each company and month with a price, which fiscal year of the company the month reads, how old that fiscal year is, and the home economy of that row.

Written by the AI (Claude Fable 5.2) on 2026-12-02 after the student's answer "Fiscal year 2019" (decision record, entry 563) and their acceptance of a table of keys (entry 559, on D5).
It holds keys and ages only, no value of a measure: a model joins the company tables to it by company_number and fiscal_year_end, and nothing is copied, so no missing value can turn into a zero.

THE RULE (the student's, entries 561 and 563): a company's month reads the fiscal year that the month lies in, whenever the report of that fiscal year was filed. Alignment by the time that the
information is about goes before what could be known at the time.
How the program carries it out (points 2 to 5 are the AI's readings; each is named in `Presentation settings.tsv` or in the output):
  1  A month lies in a fiscal year if the last day of the month is on or after the period start of the row and on or before its fiscal year end.
  2  A month that lies in no fiscal year of the company's rows reads the latest fiscal year that ended before it, if that year ended at most the setting "largest age in months of an earlier fiscal
     year" before the end of the month (24: the student's largest age of entries 539 and 559). Otherwise it reads none; the cell is empty and how_it_applies says why.
  3  If two rows cover the month, the one that ends first is read, and other_rows_that_cover_the_month counts the others.
  4  A row without a period start is taken to begin on the day after its fiscal year end of a year before; period_start_basis says so.
  5  Which rows may be read at all: the settings "a row filed more than 24 months after its fiscal year end" and "a row with a day filed before its fiscal year end" (applies or never applies).
     Under the rule above the day filed does not decide what a month reads; the settings exist because the student ruled on such rows under an earlier rule (entry 559).
The three numbers by which a model is told the age (the student's acceptance in entry 559): the whole months from the fiscal year end to the end of the month (zero or below zero for a month inside
its fiscal year, above zero for an earlier fiscal year); the days from the day the report was filed to the end of the month (below zero where the report was filed after the month; empty where the
table has no day filed); and the fiscal year end itself.

Inputs: the price table (which companies and months have a price; a company with two symbols has two price rows a month and one row here), the company table (period start, fiscal year end and day
filed of each row), the table of stage 17 (the home economy of each row), and `Presentation settings.tsv`.
Output: `Processed data/Keys for models/fiscal year that each company-month reads.tsv`, in rising order of company number and month, and `record of the keys.json`. Both sides of the master split
are written, as in the tables it is built from; the split tool makes the copies. Counts of the test side alone are not written (the student's rule of entry 144).

Commands: build [--overwrite] [...paths]; settings (print the settings as read and any problem).
Bounds: the price table is read row by row and only its (company, month) pairs are kept (refused above MAX_PRICE_ROWS rows); the company table and the table of home economies are read one company
at a time and only for companies with a price.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import gzip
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
PRICE_TABLE = PROCESSED / "Tables of measures" / "month-end prices and price changes.tsv.gz"
HOME_TABLE = PROCESSED / "Home economy of each row" / "home economy of each row.tsv"
SETTINGS_FILE = PROJECT / "Presentation settings.tsv"
OUT_FOLDER = PROCESSED / "Keys for models"
TABLE_NAME = "fiscal year that each company-month reads.tsv"
RECORD_NAME = "record of the keys.json"
MAX_PRICE_ROWS = 5_000_000
MAX_SETTINGS_BYTES = 100_000
HASH_CHUNK = 1_048_576
LATE_MONTHS = 24                       # "filed more than 24 months after its fiscal year end": the count of the student's ruling of entry 559
AGE, LATE, EARLY = "largest age in months of an earlier fiscal year", "a row filed more than 24 months after its fiscal year end", "a row with a day filed before its fiscal year end"
SETTING_NAMES = (AGE, LATE, EARLY)
SWITCH = ("applies", "never applies")
INSIDE, EARLIER = "the month lies in the fiscal year", "the latest earlier fiscal year"
COLUMNS = ("company_number", "side", "month", "last_day_of_the_month", "fiscal_year_end_that_applies", "how_it_applies", "months_from_the_fiscal_year_end_to_the_end_of_the_month",
           "days_from_the_day_the_report_was_filed_to_the_end_of_the_month", "day_the_report_was_filed", "period_start_of_that_fiscal_year", "period_start_basis", "other_rows_that_cover_the_month",
           "home_economy_of_that_row", "note_on_that_row")


def read_settings(text: str | None) -> tuple[dict, list[str]]:
    """The settings from the text of `Presentation settings.tsv` (None: the file is absent), and the problems found. Pure. With a problem nothing is built."""
    if text is None:
        return {}, ["is absent (it belongs in the variant folder and in git)"]
    lines = [line.rstrip("\r") for line in text.lstrip("﻿").split("\n") if line.strip()]
    header = lines[0].split("\t") if lines else []
    if "setting" not in header or "value" not in header:
        return {}, ["has no heading with the columns setting and value"]
    raw, problems = {}, []
    for line in lines[1:]:
        cells = dict(zip(header, [cell.strip() for cell in line.split("\t")]))
        if cells.get("setting", "") in raw:
            problems.append(f"has two rows for the setting {cells['setting']}")
        raw[cells.get("setting", "")] = cells.get("value", "")
    settings: dict = {}
    for name in SETTING_NAMES:
        if name not in raw:
            problems.append(f"has no row for the setting {name}")
        elif name == AGE:
            if raw[name].isdigit() and 0 <= int(raw[name]) <= 120:
                settings[name] = int(raw[name])
            else:
                problems.append(f"says {name} '{raw[name]}'; allowed: a whole number from 0 to 120")
        elif raw[name] in SWITCH:
            settings[name] = raw[name]
        else:
            problems.append(f"says {name} '{raw[name]}'; allowed: " + " or ".join(SWITCH))
    return settings, problems


def settings_of(path: Path) -> tuple[dict, list[str]]:
    if not path.is_file():
        return read_settings(None)
    if path.stat().st_size > MAX_SETTINGS_BYTES:
        return {}, [f"is larger than {MAX_SETTINGS_BYTES} bytes, which no table of three settings needs"]
    return read_settings(path.read_text(encoding="utf-8"))


def last_day_of(month: str) -> str:
    """'2019-06-30' for '2019-06'. Pure."""
    year, number = int(month[:4]), int(month[5:7])
    return f"{year:04d}-{number:02d}-{calendar.monthrange(year, number)[1]:02d}"


def month_count(day: str) -> int:
    return int(day[:4]) * 12 + int(day[5:7])


def a_year_before_plus_a_day(end: str) -> str:
    """The day after the same day of the year before: the period start that is taken for a row without one. '2019-01-01' for '2019-12-31'; for 29 February the day after 28 February. Pure."""
    day = dt.date.fromisoformat(end)
    try:
        before = day.replace(year=day.year - 1)
    except ValueError:
        before = dt.date(day.year - 1, 2, 28)
    return (before + dt.timedelta(days=1)).isoformat()


def notes_of(row: dict) -> list[str]:
    """What is unusual about the filing of a row: filed more than LATE_MONTHS months after its fiscal year end; filed before its fiscal year end; no day filed. Pure."""
    end, filed = row["fiscal_year_end"], row.get("date_filed", "")
    if not filed:
        return ["no day filed"]
    notes = []
    if filed < end:
        notes.append("filed before its fiscal year end")
    if month_count(filed) - month_count(end) > LATE_MONTHS or (month_count(filed) - month_count(end) == LATE_MONTHS and filed[8:10] > end[8:10]):
        notes.append(f"filed more than {LATE_MONTHS} months after its fiscal year end")
    return notes


def readable_rows(rows: list[dict], settings: dict) -> list[dict]:
    """The rows of one company that a month may read, each with its period start (and the basis of that start) and its notes; in rising order of fiscal year end. A row that a setting switches off is left out. Pure."""
    kept = []
    for row in rows:
        notes = notes_of(row)
        if settings[LATE] == SWITCH[1] and any(note.startswith("filed more than") for note in notes):
            continue
        if settings[EARLY] == SWITCH[1] and "filed before its fiscal year end" in notes:
            continue
        start = row.get("period_start", "")
        kept.append({"fiscal_year_end": row["fiscal_year_end"], "date_filed": row.get("date_filed", ""), "start": start or a_year_before_plus_a_day(row["fiscal_year_end"]),
                     "start_basis": "as the company table states it" if start else "not in the company table: taken as the day after the fiscal year end of a year before", "notes": "; ".join(notes)})
    return sorted(kept, key=lambda entry: entry["fiscal_year_end"])


def key_of_a_month(month: str, readable: list[dict], largest_age: int) -> dict:
    """The key of one month of one company: which of its readable rows the month reads, how, and the ages. readable: as `readable_rows` gives them. Pure."""
    last = last_day_of(month)
    out = {"month": month, "last_day_of_the_month": last, "fiscal_year_end_that_applies": "", "months_from_the_fiscal_year_end_to_the_end_of_the_month": "",
           "days_from_the_day_the_report_was_filed_to_the_end_of_the_month": "", "day_the_report_was_filed": "", "period_start_of_that_fiscal_year": "", "period_start_basis": "",
           "other_rows_that_cover_the_month": "", "note_on_that_row": ""}
    covering = [entry for entry in readable if entry["start"] <= last <= entry["fiscal_year_end"]]
    if covering:
        chosen, how = covering[0], INSIDE
        out["other_rows_that_cover_the_month"] = str(len(covering) - 1)
    else:
        earlier = [entry for entry in readable if entry["fiscal_year_end"] < last]
        if not earlier:
            out["how_it_applies"] = "none: no fiscal year of the company's rows covers the month or ended before it"
            return out
        chosen, how = earlier[-1], EARLIER
        age = month_count(last) - month_count(chosen["fiscal_year_end"])
        if age > largest_age:
            out["how_it_applies"] = f"none: the latest earlier fiscal year ended {age} months before the end of the month, more than the largest age of {largest_age}"
            return out
        out["other_rows_that_cover_the_month"] = "0"
    out.update({"fiscal_year_end_that_applies": chosen["fiscal_year_end"], "how_it_applies": how,
                "months_from_the_fiscal_year_end_to_the_end_of_the_month": str(month_count(last) - month_count(chosen["fiscal_year_end"])),
                "days_from_the_day_the_report_was_filed_to_the_end_of_the_month": str((dt.date.fromisoformat(last) - dt.date.fromisoformat(chosen["date_filed"])).days) if chosen["date_filed"] else "",
                "day_the_report_was_filed": chosen["date_filed"], "period_start_of_that_fiscal_year": chosen["start"], "period_start_basis": chosen["start_basis"], "note_on_that_row": chosen["notes"]})
    return out


def months_with_a_price(path: Path) -> dict[str, tuple[str, set[str]]]:
    """{company: (side, the months with a price)} from the price table; a company with two symbols has each month once."""
    found: dict[str, tuple[str, set[str]]] = {}
    opener = gzip.open(path, "rt", encoding="utf-8", newline="") if path.name.endswith(".gz") else open(path, encoding="utf-8", newline="")
    with opener as handle:
        for count, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
            if count > MAX_PRICE_ROWS:
                raise ValueError("the price table has more rows than MAX_PRICE_ROWS")
            found.setdefault(row["company_number"], (row["side"], set()))[1].add(row["month"])
    return found


def rows_by_company(path: Path, wanted: set[str], columns: tuple[str, ...]):
    """Yield (company, its rows with the columns named) from a table in the order of its rows, one company at a time, for the companies wanted only."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows: list[dict] = []
        for row in csv.DictReader(handle, delimiter="\t"):
            if rows and row["company_number"] != rows[0]["company_number"]:
                yield rows[0]["company_number"], rows
                rows = []
            if row["company_number"] in wanted:
                rows.append({key: row[key] for key in columns})
        if rows:
            yield rows[0]["company_number"], rows


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(HASH_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def command_build(arguments: argparse.Namespace) -> int:
    company_table, price_table, home_table, out = Path(arguments.company_table), Path(arguments.price_table), Path(arguments.home_table), Path(arguments.out_folder)
    outputs = [out / TABLE_NAME, out / RECORD_NAME]
    if any(path.exists() for path in outputs) and not arguments.overwrite:
        print("refused | the output table exists; pass --overwrite to replace it")
        return 2
    settings, problems = settings_of(Path(arguments.settings))
    if problems:
        print(f"refused | `{Path(arguments.settings).name}` " + "; ".join(problems))
        return 2
    priced = months_with_a_price(price_table)
    homes = {(company, row["fiscal_year_end"]): row["home_economy_of_the_row"] for company, rows in rows_by_company(home_table, set(priced), ("company_number", "fiscal_year_end", "home_economy_of_the_row")) for row in rows}
    company_rows = dict(rows_by_company(company_table, set(priced), ("company_number", "fiscal_year_end", "period_start", "date_filed")))
    out.mkdir(parents=True, exist_ok=True)
    counts: Counter = Counter()
    with open(outputs[0], "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for company in sorted(priced, key=int):
            side, months = priced[company]
            readable = readable_rows(company_rows.get(company, []), settings)
            sides = [label for label in ("all rows", f"{side} side") if label != "test side"]   # counts of the test side alone are not written (the student's rule of entry 144)
            for label in sides:
                counts[f"{label} | companies with a price"] += 1
                counts[f"{label} | rows of the company table that no month may read by the settings"] += len(company_rows.get(company, [])) - len(readable)
            for month in sorted(months):
                key = key_of_a_month(month, readable, settings[AGE])
                end = key["fiscal_year_end_that_applies"]
                key.update(company_number=company, side=side, home_economy_of_that_row=homes.get((company, end), "") if end else "")
                writer.writerow(key)
                how = key["how_it_applies"] if not key["how_it_applies"].startswith("none: the latest earlier fiscal year ended") else "none: the latest earlier fiscal year is older than the largest age"
                for label in sides:
                    counts[f"{label} | company-months"] += 1
                    counts[f"{label} | how it applies | {how}"] += 1
                    if end:
                        counts[f"{label} | with a fiscal year | home economy of that row {'known' if key['home_economy_of_that_row'] else 'not known'}"] += 1
                        counts[f"{label} | with a fiscal year | the report was filed {'after the end of the month' if key['days_from_the_day_the_report_was_filed_to_the_end_of_the_month'].startswith('-') else 'by the end of the month' if key['day_the_report_was_filed'] else 'on a day the table does not hold'}"] += 1
                        if key["other_rows_that_cover_the_month"] not in ("", "0"):
                            counts[f"{label} | with a fiscal year | another row covers the month too"] += 1
                        if key["period_start_basis"].startswith("not in"):
                            counts[f"{label} | with a fiscal year | period start taken as a year before the end"] += 1
                        for note in filter(None, key["note_on_that_row"].split("; ")):
                            counts[f"{label} | with a fiscal year | that row was {note}" if note.startswith("filed") else f"{label} | with a fiscal year | that row has {note}"] += 1
    record = {"what": "for each company and month with a price: the fiscal year of the company that the month reads, the three ages, and the home economy of that row; see the program's text",
              "settings": settings, "counts": dict(sorted(counts.items())),
              "inputs": [{"file": str(path), "sha256": sha256_of(path)} for path in (price_table, company_table, home_table, Path(arguments.settings))],
              "code_sha256": {"keys_for_models.py": sha256_of(TOOLS / "keys_for_models.py")}, "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
    outputs[1].write_text(json.dumps(record, indent=1), encoding="utf-8")
    print("settings | " + " | ".join(f"{name}: {settings[name]}" for name in SETTING_NAMES))
    for label, value in sorted(counts.items()):
        print(f"count | {label} | {value}")
    return 0


def command_settings(arguments: argparse.Namespace) -> int:
    settings, problems = settings_of(Path(arguments.settings))
    for name in SETTING_NAMES:
        print(f"setting | {name} | {settings.get(name, '(not read)')}")
    for problem in problems:
        print(f"problem | `{Path(arguments.settings).name}` {problem}")
    return 2 if problems else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The table of keys for models: which fiscal year of a company each company-month reads, with ages and the home economy of that row. Downloads nothing.")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="write the table of keys and its record")
    build.add_argument("--company-table", default=str(COMPANY_TABLE))
    build.add_argument("--price-table", default=str(PRICE_TABLE))
    build.add_argument("--home-table", default=str(HOME_TABLE))
    build.add_argument("--out-folder", default=str(OUT_FOLDER))
    build.add_argument("--overwrite", action="store_true", help="replace an existing output table")
    show = commands.add_parser("settings", help="print the settings as read, and any problem")
    for command in (build, show):
        command.add_argument("--settings", default=str(SETTINGS_FILE))
    arguments = parser.parse_args(argv)
    return command_build(arguments) if arguments.command == "build" else command_settings(arguments)


if __name__ == "__main__":
    sys.exit(main())

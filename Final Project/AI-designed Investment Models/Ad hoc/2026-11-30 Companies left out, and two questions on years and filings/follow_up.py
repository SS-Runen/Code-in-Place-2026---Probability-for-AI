#!/usr/bin/env python3
"""Three things that follow from the student's message of 20:48 on 2026-11-30 (decision record, entry 459): the queue of the run of 2026-12-01 without the companies left out, and counts for the two questions of that message.

Written by the AI (Claude Fable 5.2) on 2026-11-30. A one-off of this folder. It changes no pipeline file. Only the command queue writes, and only with --write: one new table beside the queue of the keyed draw, which itself stays as it is.

Commands
  queue     The queue of the keyed draw (`Processed data/Price collection/price queue of the keyed draw.tsv`, written at 13:40 on 2026-11-30 and fixed) without the rows of the companies that stand in
            `Companies left out of the collection.tsv`. Order, ranks, chances and every other cell stay as they are: the queue is not built anew, rows are only left out. The loop of the price tool reads the queue file
            it is given and does not look at the coverage, so this table is what keeps requests from being spent on a company that was left out. Printed: how many rows leave, how many of them stood inside the stretch
            that was planned, and where the first 425 symbols end before and after (taken with the price tool's own function `symbols_wanted`, with the price files on disk as they are; no request is made).
  years     The student's question: "Can the current pipeline be modified so that profits are listed under the year the were actually accrued?" The profit table lists every profit under the end date of its fiscal year.
            Counted here for the covered companies: how often two fiscal years of one company fall on one label, and how often "the label before" is not the fiscal year before, under three ways of naming a fiscal year:
              (a) the calendar year of the fiscal year end, as `profit_outcomes` of the price tool does;
              (b) the calendar year in which most days of the fiscal year lie, which is the calendar year of the day 182 days before the end;
              (c) no calendar year at all: a fiscal year is paired with the fiscal year that ends 350 to 380 days before it.
            Also counted: how far two fiscal year ends that follow each other in the profit table lie apart. Ends that lie 1 to 10 days apart are one fiscal year that two filings date differently
            (a year of 52 or 53 weeks is dated on its last Saturday in one filing and on December 31 in another); the profit table then has two rows for one fiscal year.
  filings   The student's question: "If the filings were made on different days, is there no way to align the assets and equity to the days when such assets and equity values were up to date?" Both values are of the same day,
            the fiscal year end; what differs is the filing in which stage 6 found each. Counted here, with the SEC's file of tagged facts: for the rows whose total assets and equity (and, apart, total assets and physical
            assets) come from filings of different days, whether one filing holds both values under the tags that stage 6 chose, and what the two values are when both are taken from the earliest such filing.

  left      Who the companies of the list are: by rule, side and home economy, how many have a price file on disk, and the names of the companies of rule R2.

Run from the variant folder:  python -I -B "Ad hoc/2026-11-30 Companies left out, and two questions on years and filings/follow_up.py" queue [--write] | years | filings | left
Bounds: tables are read row by row; of the SEC's archive only the files of the companies concerned are read, one at a time. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import importlib.util
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
QUEUE = PROCESSED / "Price collection" / "price queue of the keyed draw.tsv"
QUEUE_WITHOUT = PROCESSED / "Price collection" / "price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv"
LIST = PROJECT / "Companies left out of the collection.tsv"
COVERAGE = PROCESSED / "Collection coverage" / "companies.tsv"
PROFIT_TABLE = PROCESSED / "Company profit" / "profit by company and year.tsv"
ITEM_TABLE = PROCESSED / "Company item values" / "item values by company and fiscal year.tsv.gz"
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
ANNUAL_FORMS = ("10-K", "10-K/A", "10-KT", "10-K405", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT/A")
PLANNED_SYMBOLS = 425          # the run of 2026-12-01 as planned: 400 symbols at the first provider and 25 at the second (decision record, entry 435)
FIRST_YEAR, LAST_YEAR = 2010, 2025
MONEY_TOLERANCE = 0.0051


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def command_queue(arguments: argparse.Namespace) -> int:
    spec = importlib.util.spec_from_file_location("price_collection", PROJECT / "General tools" / "price_collection.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["price_collection"] = tool
    spec.loader.exec_module(tool)
    left_out = {row["company_number"] for row in table(LIST)}
    with open(QUEUE, encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    header = lines[0].split("\t")
    position = header.index("company_number")
    kept = [lines[0]] + [line for line in lines[1:] if line and line.split("\t")[position] not in left_out]
    rows = list(table(QUEUE))
    leaving = [row for row in rows if row["company_number"] in left_out]
    print(f"queue | rows {len(rows)} | rows of companies left out {len(leaving)} | rows kept {len(kept) - 1} | of the rows that leave, inside the stretch planned {sum(row['in_the_stretch_planned'].startswith('yes') for row in leaving)}")
    files, given_up = set(tool.files_on_disk()), tool.symbols_given_up("Tiingo")
    for label, queue in (("the queue as it was", [row for row in rows if row["state"] == "to fetch"]), ("the queue without the companies left out", [row for row in rows if row["state"] == "to fetch" and row["company_number"] not in left_out])):
        wanted = tool.symbols_wanted(queue, files, given_up)
        taken = wanted[:PLANNED_SYMBOLS]
        of_left_out = sum(1 for _rank, company, _symbol in taken if company in left_out)
        print(f"queue | {label} | symbols still to fetch {len(wanted)} | the first {PLANNED_SYMBOLS} symbols reach rank {taken[-1][0] if taken else 'none'} | companies among them {len({company for _rank, company, _symbol in taken})} | of the {PLANNED_SYMBOLS} symbols, for companies left out {of_left_out}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the queue without the companies left out")
        return 0
    if QUEUE_WITHOUT.exists():
        print(f"refused | the table exists and is not replaced: {QUEUE_WITHOUT.name}")
        return 2
    QUEUE_WITHOUT.write_text("\n".join(kept) + "\n", encoding="utf-8")
    print(f"written | {QUEUE_WITHOUT.relative_to(PROJECT)} | rows {len(kept) - 1}")
    return 0


def command_left(arguments: argparse.Namespace) -> int:
    """Who the companies of the list are: by rule, side and home economy; how many have a price file on disk; the names of the companies of rule R2."""
    listed = {row["company_number"]: row for row in table(LIST)}
    about = {row["company_number"]: row for row in table(COVERAGE) if row["company_number"] in listed}
    names = {row["company_number"]: row["latest_name"] for row in table(PROCESSED / "Company list" / "companies.tsv") if row["company_number"] in listed}
    earlier = PROCESSED / "Tables of measures, price tables of the build of 2026-11-30 17.41 (superseded 2026-11-30, 159 companies left out at the student's order of 20.48)"
    files: dict[str, set[str]] = defaultdict(set)
    months: Counter = Counter()
    for row in table(earlier / "price files by company and symbol.tsv"):
        if row["company_number"] in listed:
            files[row["company_number"]].add(row["file"])
    for row in table(earlier / "month-end prices and price changes.tsv.gz"):
        if row["company_number"] in listed:
            months[row["company_number"]] += 1
    for rule in sorted({row["rule"] for row in listed.values()}):
        members = [company for company, row in listed.items() if row["rule"] == rule]
        sides = Counter(about[company]["side"] for company in members)
        economies = Counter(about[company]["home_economy"] for company in members)
        print(f"left | {rule} | companies {len(members)} | training side {sides['training']} | test side {sides['test']} | home economies {len(economies)}: " + ", ".join(f"{code} {count}" for code, count in economies.most_common(8))
              + f" | with a price file on disk {sum(company in files for company in members)} | price files {len({name for company in members for name in files.get(company, ())})} | with a row in the price table before {sum(company in months for company in members)} | their months {sum(months[company] for company in members)}")
        if rule.startswith("R2"):
            for company in sorted(members, key=int):
                print(f"left | R2 | company {company} | {names.get(company, 'no name in the list of companies')} | {listed[company]['evidence']}")
    print(f"left | all rules | not covered now {sum(about[company]['covered'] == 'no' for company in listed)} of {len(listed)} | reason in the coverage table begins 'left out at the student's order' {sum(about[company]['reason'].startswith(chr(108) + 'eft out at the student') for company in listed)}")
    return 0


def command_years(arguments: argparse.Namespace) -> int:
    covered = {row["company_number"] for row in table(COVERAGE) if row["covered"] == "yes"}
    ends_of: dict[str, list[str]] = defaultdict(list)
    for row in table(PROFIT_TABLE):
        if row["company_number"] in covered:
            ends_of[row["company_number"]].append(row["fiscal_year_end"])
    counts = Counter()
    for company, ends in ends_of.items():
        ends = sorted(ends)
        days = [dt.date.fromisoformat(end) for end in ends]
        counts["fiscal years"] += len(ends)
        following = sum(350 <= (later - earlier).days <= 380 for earlier, later in zip(days, days[1:]))
        counts["(c) pairs of fiscal years that end 350 to 380 days apart"] += following
        gaps = [(later - earlier).days for earlier, later in zip(days, days[1:])]
        for gap in gaps:   # how far two fiscal year ends that follow each other in the table lie apart
            counts["gap: " + ("1 to 10 days (one fiscal year under two end dates)" if gap <= 10 else "11 to 349 days (a shorter year or a changed fiscal year)" if gap < 350 else "350 to 380 days (a fiscal year after the one before)"
                              if gap <= 380 else "381 to 760 days (a fiscal year is missing in between)" if gap <= 760 else "more than 760 days")] += 1
        counts["companies with two fiscal year ends 1 to 10 days apart"] += any(gap <= 10 for gap in gaps)
        counts["companies with two fiscal year ends 11 to 349 days apart"] += any(10 < gap < 350 for gap in gaps)
        for name, label in (("(a) calendar year of the fiscal year end", lambda day: day.year), ("(b) calendar year in which most days of the fiscal year lie", lambda day: (day - dt.timedelta(days=182)).year)):
            labels = [label(day) for day in days]
            by_label: dict[int, dt.date] = {}
            for value, day in zip(labels, days):   # a later fiscal year of the same label replaces an earlier one, as in a table with one cell for each year
                counts[f"{name}: fiscal years that share their label with another fiscal year of the company"] += value in by_label
                by_label[value] = day
            pairs = [(by_label[value - 1], by_label[value]) for value in by_label if value - 1 in by_label]
            counts[f"{name}: pairs 'this label against the label before'"] += len(pairs)
            counts[f"{name}: of them, pairs whose two fiscal years do not end 350 to 380 days apart"] += sum(not 350 <= (later - earlier).days <= 380 for earlier, later in pairs)
            counts[f"{name}: companies with a shared label"] += len(set(labels)) < len(labels)
    print(f"years | covered companies with a profit by fiscal year {len(ends_of)} | fiscal years {counts['fiscal years']}")
    for label in sorted(key for key in counts if key != "fiscal years"):
        print(f"years | {label} | {counts[label]}")
    return 0


def command_filings(arguments: argparse.Namespace) -> int:
    covered = {row["company_number"] for row in table(COVERAGE) if row["covered"] == "yes"}
    chosen: dict[tuple[str, str], dict[str, tuple]] = defaultdict(dict)   # (company, fiscal year end) -> {item: (value, unit, taxonomy, tag, date filed)}
    for row in table(ITEM_TABLE):
        if row["item"] in ("C02", "C03", "C12") and row["company_number"] in covered:
            chosen[(row["company_number"], row["fiscal_year_end"])][row["item"]] = (float(row["value"]), row["unit"], row["taxonomy"], row["tag"], row["date_filed"])
    counts = Counter()
    wanted: dict[str, list[tuple[str, str]]] = defaultdict(list)   # company -> [(fiscal year end, the other item)]
    for (company, end), items in chosen.items():
        for other, name in (("C03", "equity"), ("C12", "physical assets")):
            if "C02" in items and other in items and items["C02"][1] == items[other][1]:
                counts[f"{name}: rows with total assets and {name} in one currency"] += 1
                above = items[other][0] > items["C02"][0] + MONEY_TOLERANCE
                counts[f"{name}: rows with {name} above total assets"] += above
                if items["C02"][4] != items[other][4]:
                    counts[f"{name}: rows whose two values come from filings of different days"] += 1
                    counts[f"{name}: of those, rows with {name} above total assets"] += above
                    wanted[company].append((end, other))
    with zipfile.ZipFile(ARCHIVE) as archive:
        members = set(archive.namelist())
        for company in sorted(wanted, key=int):
            name = f"CIK{int(company):010d}.json"
            if name not in members:
                continue
            with archive.open(name) as handle:
                facts = json.load(handle).get("facts", {})

            def by_filing(item: tuple, end: str) -> dict[str, tuple[float, str]]:
                """{accession number: (value, date filed)} of the annual-report facts of the item's tag and unit at the fiscal year end."""
                _value, unit, taxonomy, tag, _filed = item
                found = {}
                for fact in facts.get(taxonomy, {}).get(tag, {}).get("units", {}).get(unit, []):
                    if fact.get("end") == end and fact.get("form") in ANNUAL_FORMS and isinstance(fact.get("val"), (int, float)) and fact.get("accn") and "start" not in fact:
                        found.setdefault(fact["accn"], (float(fact["val"]), fact.get("filed", "")))
                return found

            for end, other in wanted[company]:
                label = "equity" if other == "C03" else "physical assets"
                items = chosen[(company, end)]
                assets, second = by_filing(items["C02"], end), by_filing(items[other], end)
                common = sorted(set(assets) & set(second), key=lambda accession: (assets[accession][1], accession))
                was_above = items[other][0] > items["C02"][0] + MONEY_TOLERANCE
                if not common:
                    counts[f"{label}: no single filing holds both values"] += 1
                    counts[f"{label}: no single filing holds both values, and {label} is above total assets"] += was_above
                    continue
                first = common[0]
                counts[f"{label}: one filing holds both values"] += 1
                same = abs(assets[first][0] - items["C02"][0]) <= MONEY_TOLERANCE and abs(second[first][0] - items[other][0]) <= MONEY_TOLERANCE
                counts[f"{label}: one filing holds both values, and they are the two values of the table"] += same
                counts[f"{label}: one filing holds both values, and at least one differs from the table"] += not same
                now_above = second[first][0] > assets[first][0] + MONEY_TOLERANCE
                if was_above:
                    counts[f"{label}: one filing holds both values, {label} was above total assets in the table"] += 1
                    counts[f"{label}: of those, {label} is no longer above total assets when both are taken from that filing"] += not now_above
                elif now_above:
                    counts[f"{label}: one filing holds both values, {label} was not above total assets in the table and is when both are taken from that filing"] += 1
    for label in sorted(counts):
        print(f"filings | {label} | {counts[label]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("queue", "years", "filings", "left"):
        sub = commands.add_parser(name)
        if name == "queue":
            sub.add_argument("--write", action="store_true", help="write the queue without the companies left out; without it nothing is written")
    arguments = parser.parse_args(argv)
    csv.field_size_limit(10 ** 8)
    return {"queue": command_queue, "years": command_years, "filings": command_filings, "left": command_left}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())

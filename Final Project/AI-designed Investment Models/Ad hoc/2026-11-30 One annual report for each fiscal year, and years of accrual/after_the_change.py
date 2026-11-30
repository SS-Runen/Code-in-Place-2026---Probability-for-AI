#!/usr/bin/env python3
"""What follows from the rebuilt tables of 2026-11-30 22:36 for the run of 2026-12-01, and two lists for the student.

Written by the AI (Claude Fable 5.2) on 2026-11-30 for the student's orders of 21:42 (decision record, entry 461). A one-off of this folder. It changes no pipeline file. The commands queue and sources write one new table each,
and only with --write; neither replaces a file.

Commands
  queue     The queue of the keyed draw (`Processed data/Price collection/price queue of the keyed draw.tsv`, written at 13:40 on 2026-11-30 and fixed) without the rows of the companies that stand in
            `Companies left out of the collection.tsv`. Order, ranks, chances and every other cell stay as they are: rows are only left out. The loop of the price tool reads the queue file it is given and does not look
            at the coverage, so this table is what keeps requests from being spent on a company that was left out. The table written at 21:00 for the same purpose lacks the six companies that were listed at 22:27.
            Printed: how many rows leave, and where the first 425 symbols end before and after (with the price tool's own function `symbols_wanted`, with the price files on disk as they are; no request is made).
  sources   The price files on disk that were fetched for a company that has since been left out. They are source files: by the student's rule of entry 234 they need not be removed and are marked as dropped. With --write the
            list is written to `Processed data/Companies left out/`. A file is named for a company if a table of pairs of company and symbol (the one in force or one kept from an earlier build) names it for that company.
  no-row    The covered companies without a row in either company table (every one of their fiscal year ends was left out by stage 6), with their place in the queue for the run.
  six       The six companies that were added to the list at 22:27, with what the tables held for them before.

Run from the variant folder:  python -I -B "<this file>" queue [--write] | sources [--write] | no-row | six
Bounds: tables are read row by row. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
QUEUE = PROCESSED / "Price collection" / "price queue of the keyed draw.tsv"
QUEUE_OF_21 = PROCESSED / "Price collection" / "price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv"
QUEUE_WITHOUT = PROCESSED / "Price collection" / "price queue of the keyed draw, without the 165 companies left out by 22.27 on 2026-11-30 (rows left out, nothing else changed).tsv"
LIST = PROJECT / "Companies left out of the collection.tsv"
COVERAGE = PROCESSED / "Collection coverage" / "companies.tsv"
SOURCES_TABLE = PROCESSED / "Companies left out" / "price files on disk of the companies left out (source files marked as dropped; none was deleted).tsv"
PAIR_TABLES = (PROCESSED / "Tables of measures" / "price files by company and symbol.tsv",
               PROCESSED / "Tables of measures, price tables of the build of 2026-11-30 21.03 (superseded 2026-11-30, six more companies left out at the student's order of 21.42)" / "price files by company and symbol.tsv",
               PROCESSED / "Tables of measures, price tables of the build of 2026-11-30 17.41 (superseded 2026-11-30, 159 companies left out at the student's order of 20.48)" / "price files by company and symbol.tsv")
PLANNED_SYMBOLS = 425          # the run of 2026-12-01 as planned: 400 symbols at the first provider and 25 at the second (decision record, entry 435)


def table(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def price_tool():
    spec = importlib.util.spec_from_file_location("price_collection", PROJECT / "General tools" / "price_collection.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["price_collection"] = tool
    spec.loader.exec_module(tool)
    return tool


def command_queue(arguments: argparse.Namespace) -> int:
    tool = price_tool()
    left_out = {row["company_number"] for row in table(LIST)}
    with open(QUEUE, encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    position = lines[0].split("\t").index("company_number")
    kept = [lines[0]] + [line for line in lines[1:] if line and line.split("\t")[position] not in left_out]
    rows = list(table(QUEUE))
    leaving = [row for row in rows if row["company_number"] in left_out]
    in_the_table_of_21 = {row["company_number"] for row in table(QUEUE_OF_21)}
    print(f"queue | rows {len(rows)} | rows of the {len(left_out)} companies left out {len(leaving)} | rows kept {len(kept) - 1} | rows of the table written at 21:00 {len(in_the_table_of_21)} | of them, rows of companies left out since {len(in_the_table_of_21 & left_out)}")
    files, given_up = set(tool.files_on_disk()), tool.symbols_given_up("Tiingo")
    for label, queue in (("the queue as it was drawn", [row for row in rows if row["state"] == "to fetch"]), ("the table written at 21:00", [row for row in table(QUEUE_OF_21) if row["state"] == "to fetch"]),
                         ("the queue without the companies left out", [row for row in rows if row["state"] == "to fetch" and row["company_number"] not in left_out])):
        wanted = tool.symbols_wanted(queue, files, given_up)
        taken = wanted[:PLANNED_SYMBOLS]
        print(f"queue | {label} | symbols still to fetch {len(wanted)} | the first {PLANNED_SYMBOLS} symbols reach rank {taken[-1][0] if taken else 'none'} | companies among them {len({company for _rank, company, _symbol in taken})} | "
              f"of the {PLANNED_SYMBOLS} symbols, for companies left out {sum(1 for _rank, company, _symbol in taken if company in left_out)}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the queue without the companies left out")
        return 0
    if QUEUE_WITHOUT.exists():
        print(f"refused | the table exists and is not replaced: {QUEUE_WITHOUT.name}")
        return 2
    QUEUE_WITHOUT.write_text("\n".join(kept) + "\n", encoding="utf-8")
    print(f"written | {QUEUE_WITHOUT.relative_to(PROJECT)} | rows {len(kept) - 1} | SHA-256 begins {sha256_of(QUEUE_WITHOUT)[:16]}")
    return 0


def command_sources(arguments: argparse.Namespace) -> int:
    left_out = {row["company_number"]: row["rule"][:2] for row in table(LIST)}
    covered = {row["company_number"] for row in table(COVERAGE) if row["covered"] == "yes"}
    named: dict[tuple[str, str, str, str], str] = {}   # (company, symbol, provider, file) -> the table that names it
    of_a_covered_company: set[tuple[str, str]] = set()
    for path in PAIR_TABLES:
        for row in table(path):
            if row["company_number"] in left_out:
                named.setdefault((row["company_number"], row["symbol"], row["provider"], row["file"]), path.parent.name[:70])
            elif row["company_number"] in covered and path == PAIR_TABLES[0]:
                of_a_covered_company.add((row["provider"], row["file"]))
    on_disk = [(key, source) for key, source in sorted(named.items(), key=lambda pair: (int(pair[0][0]), pair[0][1])) if (PROJECT / "Data downloads" / key[2] / key[3]).is_file()]
    print(f"sources | pairs of a company left out and a price file named in a table of pairs {len(named)} | of them with the file on disk {len(on_disk)} | companies {len({key[0] for key, _source in on_disk})} | files {len({(key[2], key[3]) for key, _source in on_disk})}"
          f" | of the files, also the file of a covered company {len({(key[2], key[3]) for key, _source in on_disk} & of_a_covered_company)}")
    print(f"sources | by rule | {dict(Counter(left_out[key[0]] for key, _source in on_disk))}")
    if not arguments.write:
        print("dry run | nothing was written; pass --write to write the list")
        return 0
    if SOURCES_TABLE.exists():
        print(f"refused | the table exists and is not replaced: {SOURCES_TABLE.name}")
        return 2
    with open(SOURCES_TABLE, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "rule_of_the_list", "symbol", "provider", "file_under_Data_downloads", "bytes", "also_the_file_of_a_covered_company", "state"])
        for (company, symbol, provider, name), _source in on_disk:
            writer.writerow([company, left_out[company], symbol, provider, f"{provider}/{name}", (PROJECT / "Data downloads" / provider / name).stat().st_size, "yes" if (provider, name) in of_a_covered_company else "no",
                             "dropped: the company was left out; no table of measures reads the file for this company; the file is on disk and was not deleted"])
    print(f"written | {SOURCES_TABLE.relative_to(PROJECT)} | rows {len(on_disk)}")
    return 0


def command_no_row(arguments: argparse.Namespace) -> int:
    covered = {row["company_number"]: row for row in table(COVERAGE) if row["covered"] == "yes"}
    with_row = {row["company_number"] for row in table(PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv")} | {row["company_number"] for row in table(PROCESSED / "Tables of measures" / "company measures from report text.tsv")}
    left = defaultdict(list)
    for row in table(PROCESSED / "Company item values" / "fiscal years corrected or left out.tsv"):
        if row["outcome"].startswith("left out"):
            left[row["company_number"]].append(row["fiscal_year_end"])
    queue = {row["company_number"]: row for row in table(QUEUE_WITHOUT if QUEUE_WITHOUT.exists() else QUEUE)}
    names = {row["company_number"]: row["latest_name"] for row in table(PROCESSED / "Company list" / "companies.tsv")}
    missing = sorted(set(covered) - with_row, key=int)
    print(f"no row | covered companies {len(covered)} | without a row in either company table {len(missing)} | companies with a fiscal year end left out {len(left)} | fiscal year ends left out {sum(len(ends) for ends in left.values())}")
    for company in missing:
        row = queue.get(company)
        print(f"no row | company {company} | {names.get(company, '')} | side {covered[company]['side']} | home economy {covered[company]['home_economy']} | fiscal year ends left out {', '.join(left.get(company, []))} | "
              + (f"in the queue for the run at rank {row['rank']}, state {row['state']}, symbols to fetch: {row['symbols_to_fetch'] or 'none'}" if row else "not in the queue for the run (no symbol in the key)"))
    return 0


def command_six(arguments: argparse.Namespace) -> int:
    listed = list(table(LIST))
    newest = max(row["found_on"] for row in listed)
    six = {row["company_number"]: row for row in listed if row["found_on"] == newest}
    names = {row["company_number"]: row["latest_name"] for row in table(next(PROCESSED.joinpath("Company list").glob("companies (as it stood until*).tsv")))}
    about = {row["company_number"]: row for row in table(COVERAGE)}
    rows_before, months_before = Counter(), Counter()
    earlier = PROCESSED / "Tables of measures, company tables of the build of 2026-11-30 21.03 for 16,012 companies (superseded 2026-11-30, a row's values came from several reports and no period was written)" / "company measures by fiscal year.tsv"
    for row in table(earlier):
        rows_before[row["company_number"]] += row["company_number"] in six
    for row in table(PAIR_TABLES[1].parent / "month-end prices and price changes.tsv.gz"):
        months_before[row["company_number"]] += row["company_number"] in six
    print(f"six | companies added to the list at {newest} | {len(six)} | by rule {dict(Counter(row['rule'][:2] for row in six.values()))} | by side {dict(Counter(about[company]['side'] for company in six))} | by home economy {dict(Counter(about[company]['home_economy'] for company in six))}")
    for company, row in sorted(six.items(), key=lambda pair: int(pair[0])):
        print(f"six | {company} | {names.get(company, '')} | {row['rule'][:2]} | {row['evidence']} | side {about[company]['side']} | home economy {about[company]['home_economy']} | rows in the company table before {rows_before[company]} | months in the price table before {months_before[company]} | covered now {about[company]['covered']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("queue", "sources", "no-row", "six"):
        sub = commands.add_parser(name)
        if name in ("queue", "sources"):
            sub.add_argument("--write", action="store_true")
    arguments = parser.parse_args(argv)
    return {"queue": command_queue, "sources": command_sources, "no-row": command_no_row, "six": command_six}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())

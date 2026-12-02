#!/usr/bin/env python3
"""Tests a throwaway clone of the repository: what it holds, whether its tests pass, and whether the pipeline in it builds again the tables in force on this computer.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's question of entry 500 ("If the repository were cloned, can the current pipeline be ran end-to-end to reproduce
all the measures, business information, and economic metrics currently available on this computer?"). It sends no request: no step that fetches is run, and the clone holds no key.
The clone lies outside the repository; it is a scratch copy and may be deleted by the person who runs this.

Commands (CLONE is a folder outside the repository; the variant folder of the clone is CLONE/Final Project/AI-designed Investment Models):
  make CLONE      `git clone --depth 1 file://<repository>` of HEAD into CLONE.
  bare CLONE      in the clone as it is: whether each input in INPUTS is present; every `General tools/test_*.py`; then stage 1, to show what a clone lacks first.
  give CLONE      links into the clone, read-only by use, what only this computer holds and the stages read (GIVEN): the downloaded files, the report texts of 2026-11-26,
                  the outputs of the readings at the SEC (their fetches cannot be repeated without requests), the table that names those readings and the tables of picks it names.
                  The links are hard links (the clone lies on the same file system), so that a path that a program resolves stays inside the clone; a first try with symbolic links
                  on 2026-12-02 made the coverage program fail, because it resolved a raw file's path to this computer's folder and then took it relative to the clone (its output is
                  kept under `superseded runs/`). No step of REBUILD writes into a linked file; the folder `_incoming` of the download gate is not linked.
  rebuild CLONE   runs the steps of REBUILD in the clone, in order, each under a memory cap and a time limit; a failed step does not stop the steps after it.
  compare CLONE   compares each table of COMPARED that the rebuild wrote with the same table in force on this computer: equal bytes, or the number of lines found only on one side.
Output: labels and data only.
"""
from __future__ import annotations

import gzip
import hashlib
import os
import shlex
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
REPOSITORY = VARIANT.parents[1]
INSIDE = VARIANT.relative_to(REPOSITORY)
PYTHON = "/home/joachim/Downloads/python_venv/.venv-3.14/bin/python"
MEMORY_KB = 4_000_000

# Inputs that the stage programs read and a clone needs, with the program that reads each (from the programs' path constants, 2026-12-02).
INPUTS = [
    ("Data downloads/SEC company facts/companyfacts.zip", "stages 4, 5, 6, 6b (find_company_profit, find_essential_items, find_revenue, find_physical_assets_and_capex, find_commitment_facts, find_item_values, find_companies_to_leave_out)"),
    ("Data downloads/SEC full index", "stage 1 (build_company_list companies)"),
    ("Data downloads/SEC financial statement data sets", "stage 1 (build_company_list labels), stage 5 (extract_from_statement_files), stage 14a (current_liabilities_from_balance_sheet_lines)"),
    ("Data downloads/SEC company lists/company_tickers_exchange.json", "stage 1 (build_company_list key)"),
    ("Data downloads/Alpha Vantage/listing status delisted (second request).csv", "stage 1 (build_company_list key)"),
    ("Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv", "stages 13 and 14 (price_collection, build_measure_tables prices)"),
    ("Data downloads/Tiingo", "stage 14 (build_measure_tables prices): the price files"),
    ("Data downloads/Alpha Vantage", "stage 14 (build_measure_tables prices): the price files"),
    ("Data downloads/BIS", "stages 6 and 14 (exchange_rates; economy measures)"),
    ("Data downloads/IMF", "stage 3 (collection_coverage through the IMF program) and stage 14 (economy measures)"),
    ("Data downloads/World Bank/countries.json", "stage 14 (build_measure_tables)"),
    ("Data downloads/DBnomics", "stage 14 (economy measures)"),
    ("Data downloads/BEA", "stage 14 (economy measures)"),
    ("Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks", "stages 3 and 14 (the report-text run: requests, answers, accepted values)"),
    ("Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts", "find_scales_in_report_text (the scales of values read from report text)"),
    ("Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/companies - home economy and completeness.tsv", "stages 3, 13 and 14"),
    ("Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/sources read by program (all areas).tsv", "stage 3 (collection_coverage)"),
    ("Ad hoc/2026-11-30 IMF data for the gaps of the economies/imf_coverage.py", "stage 3 (collection_coverage)"),
    ("Companies left out of the collection.tsv", "stages 1, 3, 4, 6b, 13 (the register of companies left out)"),
    ("Corrections to values from report text.tsv", "stage 14 (the student's corrections)"),
    ("Data splits/master/units.csv", "the master split (data_loader, split_tool)"),
    ("Processed data/Values from report text/readings for the company table.tsv", "stage 14 (which readings at the SEC are placed into the company table)"),
    ("Processed data/Values from report text/first years read on 2026-12-01", "stage 14 (a reading at the SEC of 2026-12-01)"),
    ("Processed data/Values from report text/current liabilities read on 2026-12-01", "stage 14 (a reading at the SEC of 2026-12-01)"),
    ("Processed data/Values from report text/liabilities read again on 2026-12-01", "stage 14 (a reading at the SEC of 2026-12-01)"),
    ("Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the first years to read from report text, 2026-12-01.tsv", "stage 14 (picks of a reading, named in the readings table)"),
    ("Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the reports of option C to read from report text, 2026-12-01.tsv", "stage 14 (picks of a reading, named in the readings table)"),
    ("Processed data/Company list/companies (as it stood until 2026-11-30 22.32, with the 165 companies that were then taken out as left out; superseded).tsv", "stage 6b (find_companies_to_leave_out find and review: the default of --full-company-list)"),
    ("Keys (never commit)/sec contact header.txt", "every fetch at the SEC (User-Agent)"),
    ("Keys (never commit)/tiingo auth header.txt", "the price fetch at Tiingo"),
    ("Keys (never commit)/alpha vantage key.txt", "the price fetch at Alpha Vantage"),
]

READINGS_FOLDER = "Processed data/Values from report text"
GIVEN_UNDER_AD_HOC = [
    "Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts",
    "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the first years to read from report text, 2026-12-01.tsv",
    "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the reports of option C to read from report text, 2026-12-01.tsv",
    "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option C.tsv",
    "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option E.tsv",
    "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option G.tsv",
]
GIVEN_UNDER_READINGS = ["readings for the company table.tsv", "first years read on 2026-12-01", "current liabilities read on 2026-12-01", "liabilities read again on 2026-12-01",
                        "trial of option C on 2026-12-01", "trial of option E on 2026-12-01", "trial of option G on 2026-12-01"]

STATEMENT_ZIPS = "Data downloads/SEC financial statement data sets"


def rebuild_steps(variant: Path) -> list[tuple[str, list[str]]]:
    """The local steps of a rebuild from the raw files, in the order of `Data collection pipeline.md` (sections 2, 9.3, 14.2, 16.2, 17.2), as the AI put them together on 2026-12-02. No step fetches."""
    tools = "General tools/"
    steps = [
        ("stage 1: SEC filer labels", [tools + "build_company_list.py", "labels"]),
        ("stage 1: list of companies", [tools + "build_company_list.py", "companies"]),
        ("stage 1: key from symbols to companies", [tools + "build_company_list.py", "key"]),
        ("stage 3: coverage", [tools + "collection_coverage.py", "build", "--covered-set-may-change"]),
        ("stage 5: commitment facts", [tools + "find_commitment_facts.py"]),
        ("stage 5: commitment tags", [tools + "choose_commitment_tags.py"]),
        ("stage 5: essential items", [tools + "find_essential_items.py"]),
        ("stage 5: revenue", [tools + "find_revenue.py"]),
        ("stage 5: physical assets and capital expenditure", [tools + "find_physical_assets_and_capex.py"]),
        ("stage 4: profit", [tools + "find_company_profit.py"]),
        ("stage 5: states by essential items", [tools + "sort_companies_by_essential_items.py"]),
        ("stage 6: item values", [tools + "find_item_values.py"]),
        ("stage 6b: search for companies to leave out (dry run)", [tools + "find_companies_to_leave_out.py", "find"]),
        ("scales of values read from report text", [tools + "find_scales_in_report_text.py", "--write"]),
        ("stage 14: economy store", [tools + "build_measure_tables.py", "extract"]),
        ("stage 14: economy measures", [tools + "build_measure_tables.py", "economies"]),
        ("stage 14: economy columns", [tools + "build_measure_tables.py", "columns"]),
        ("stage 14: company tables, first build (without C19)", [tools + "build_measure_tables.py", "companies"]),
        ("stage 14a: targets of C19", [tools + "current_liabilities_from_balance_sheet_lines.py", "targets"]),
    ]
    for zip_path in sorted((variant / STATEMENT_ZIPS).glob("20??q?.zip")):
        steps.append((f"stage 5: statement file {zip_path.stem}", [tools + "extract_from_statement_files.py", "extract", "--zip", str(zip_path), "--quarter", zip_path.stem]))
        steps.append((f"stage 14a: lines of {zip_path.stem}", [tools + "current_liabilities_from_balance_sheet_lines.py", "extract", "--zip", str(zip_path), "--quarter", zip_path.stem]))
    steps += [
        ("stage 5: statement files joined", [tools + "join_statement_files.py"]),
        ("stage 14a: build of C19", [tools + "current_liabilities_from_balance_sheet_lines.py", "build"]),
        ("stage 14: company tables, second build (with C19)", [tools + "build_measure_tables.py", "companies", "--overwrite"]),
        ("stage 14: price tables", [tools + "build_measure_tables.py", "prices"]),
        ("stage 13: price tool's weights and queue", [tools + "price_collection.py", "queue", "--overwrite"]),
    ]
    return steps


COMPARED = [
    "Processed data/Company list/companies.tsv",
    "Processed data/Ticker to company key/key.tsv",
    "Processed data/Collection coverage/companies.tsv",
    "Processed data/Collection coverage/economies.tsv",
    "Processed data/Commitments/commitment tags.tsv",
    "Processed data/Commitments/tag catalogue.tsv",
    "Processed data/Essential items/items by company.tsv",
    "Processed data/Essential items/revenue by company.tsv",
    "Processed data/Essential items/physical assets and capital expenditure by company.tsv",
    "Processed data/Essential items/states by company.tsv",
    "Processed data/Company profit/profit by company and year.tsv",
    "Processed data/Company profit/companies and profit.tsv",
    "Processed data/Company profit/profit for other periods.tsv",
    "Processed data/Company item values/item values by company and fiscal year.tsv.gz",
    "Processed data/Company item values/current section of each report.tsv",
    "Processed data/Company item values/values in another unit than the row's currency.tsv",
    "Processed data/Values from report text/scales found in the report texts.tsv",
    "Processed data/Economy series/extracted series, all areas, from 2000 (packed).tsv.gz",
    "Processed data/Tables of measures/economy measures.tsv",
    "Processed data/Tables of measures/economy measures - columns (measure, source and frequency).tsv",
    "Processed data/Tables of measures/debt measures in columns, by the quarter.tsv",
    "Processed data/Tables of measures/debt measures in columns, by the year.tsv",
    "Processed data/Tables of measures/company measures by fiscal year.tsv",
    "Processed data/Tables of measures/company measures from report text.tsv",
    "Processed data/Tables of measures/company values from report text.tsv",
    "Processed data/Current liabilities from balance-sheet lines/targets.tsv",
    "Processed data/Current liabilities from balance-sheet lines/current liabilities from the lines of the balance sheet.tsv",
    "Processed data/Statement files joined/states by company.tsv",
    "Processed data/Statement files joined/items by company.tsv",
    "Processed data/Tables of measures/month-end prices and price changes.tsv.gz",
    "Processed data/Tables of measures/price files by company and symbol.tsv",
    "Processed data/Price collection/price queue.tsv",
]


def clone_variant(clone: Path) -> Path:
    return clone / INSIDE


def run(command: list[str], cwd: Path, seconds: int) -> tuple[int, str, float]:
    """Runs one program under the memory cap and a time limit; (exit code, last lines of its output, seconds)."""
    start = time.time()
    shell = f"ulimit -v {MEMORY_KB} && exec timeout {seconds} {PYTHON} -I -B " + " ".join(shlex.quote(argument) for argument in command)
    result = subprocess.run(["bash", "-c", shell], cwd=cwd, capture_output=True, text=True)
    lines = [line for line in (result.stdout + "\n" + result.stderr).splitlines() if line.strip()]
    return result.returncode, " // ".join(lines[-3:])[:600], time.time() - start


def command_make(clone: Path) -> int:
    if clone.exists():
        print(f"refused | the folder exists | {clone}")
        return 2
    if REPOSITORY in clone.resolve().parents:
        print("refused | the clone must lie outside the repository")
        return 2
    result = subprocess.run(["git", "clone", "--quiet", "--depth", "1", f"file://{REPOSITORY}", str(clone)], capture_output=True, text=True)
    head = subprocess.run(["git", "-C", str(clone), "log", "-1", "--format=%h %s"], capture_output=True, text=True).stdout.strip()
    files = subprocess.run(["git", "-C", str(clone), "ls-files"], capture_output=True, text=True).stdout.count("\n")
    print(f"clone | exit {result.returncode} | commit {head} | files in git {files}")
    return result.returncode


def command_bare(clone: Path) -> int:
    variant = clone_variant(clone)
    for path, reader in INPUTS:
        print(f"input | {'present' if (variant / path).exists() else 'ABSENT'} | {path} | read by {reader}")
    for top in ("Processed data", "Data downloads", "Keys (never commit)"):
        entries = sorted(entry.name for entry in (variant / top).iterdir()) if (variant / top).is_dir() else []
        print(f"folder | {top} | {'absent' if not (variant / top).exists() else 'entries ' + str(len(entries)) + ': ' + '; '.join(entries)[:300]}")
    passed = 0
    tests = sorted((variant / "General tools").glob("test_*.py"))
    for test in tests:
        code, last, seconds = run([str(test.relative_to(variant))], variant, 900)
        passed += code == 0
        print(f"test | {test.name} | exit {code} | {seconds:.0f} s | {last}")
    print(f"tests | programs {len(tests)} | exit 0 {passed}")
    code, last, seconds = run(["General tools/build_company_list.py", "companies"], variant, 600)
    print(f"bare stage 1 | exit {code} | {seconds:.0f} s | {last}")
    return 0


def link_into(source: Path, target: Path) -> int:
    """Hard links of a file, or of every file of a folder (its sub-folders made as real folders), from this computer into the clone. Returns the number of files linked."""
    if source.is_dir():
        count = 0
        for path in sorted(source.rglob("*")):
            destination = target / path.relative_to(source)
            if path.is_dir():
                destination.mkdir(parents=True, exist_ok=True)
            elif path.is_file():
                destination.parent.mkdir(parents=True, exist_ok=True)
                os.link(path, destination)
                count += 1
        return count
    target.parent.mkdir(parents=True, exist_ok=True)
    os.link(source, target)
    return 1


def command_give(clone: Path) -> int:
    variant = clone_variant(clone)
    linked = Counter()
    for entry in sorted((VARIANT / "Data downloads").iterdir()):
        target = variant / "Data downloads" / entry.name
        if entry.name != "_incoming" and not target.exists():
            linked["downloaded files"] += link_into(entry, target)
    for path in GIVEN_UNDER_AD_HOC:
        if not (variant / path).exists():
            linked["report texts, picks and orders under Ad hoc/"] += link_into(VARIANT / path, variant / path)
    for name in GIVEN_UNDER_READINGS:
        target = variant / READINGS_FOLDER / name
        if not target.exists():
            linked["files of the readings of 2026-12-01 and their table"] += link_into(VARIANT / READINGS_FOLDER / name, target)
    print("given | hard links | " + " | ".join(f"{key} {value}" for key, value in linked.items()))
    return 0


def command_rebuild(clone: Path) -> int:
    variant = clone_variant(clone)
    steps = rebuild_steps(variant)
    failed = 0
    for number, (name, command) in enumerate(steps, start=1):
        code, last, seconds = run(command, variant, 3600)
        failed += code != 0
        print(f"step {number} | {name} | exit {code} | {seconds:.0f} s | {last}", flush=True)
    print(f"rebuild | steps {len(steps)} | not exit 0 {failed}")
    return 0


def line_hashes(path: Path) -> Counter:
    """A count of each line of a table, by an 8-byte hash of the line (bounded memory for tables of millions of lines)."""
    opener = gzip.open if path.suffix == ".gz" else open
    counts: Counter = Counter()
    with opener(path, "rb") as handle:
        for line in handle:
            counts[hashlib.blake2b(line.rstrip(b"\r\n"), digest_size=8).digest()] += 1
    return counts


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def command_compare(clone: Path) -> int:
    variant = clone_variant(clone)
    same = 0
    for path in COMPARED:
        mine, built = VARIANT / path, variant / path
        if not mine.is_file() or not built.is_file():
            print(f"compare | {path} | in force {'present' if mine.is_file() else 'ABSENT'} | rebuilt {'present' if built.is_file() else 'ABSENT'}")
            continue
        if file_sha256(mine) == file_sha256(built):
            same += 1
            print(f"compare | {path} | same bytes")
            continue
        here, there = line_hashes(mine), line_hashes(built)
        only_here, only_there = sum((here - there).values()), sum((there - here).values())
        print(f"compare | {path} | DIFFERENT | lines in force {sum(here.values())} | lines rebuilt {sum(there.values())} | lines only in the table in force {only_here} | lines only in the rebuilt table {only_there}")
    print(f"compare | tables {len(COMPARED)} | same bytes {same}")
    return 0


if __name__ == "__main__":
    commands = {"make": command_make, "bare": command_bare, "give": command_give, "rebuild": command_rebuild, "compare": command_compare}
    if len(sys.argv) != 3 or sys.argv[1] not in commands:
        print("use: make|bare|give|rebuild|compare CLONE_FOLDER")
        sys.exit(2)
    sys.exit(commands[sys.argv[1]](Path(sys.argv[2])))

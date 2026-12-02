#!/usr/bin/env python3
"""The programs of the pipeline, sorted by use: run again by every rebuild, fetch (needs the network and a key or the SEC contact), one-time (made a fixed result), records, or library;
whether each table in force was built by the code now in git; and the functions that nothing calls.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's request of entry 500 ("Recheck the pipeline. Note what pipeline functions are for one-time use.").
It reads programs, records and the pipeline document and writes nothing; it prints labels and data only.

Commands:
  programs   every program of `General tools/` (tests left out) and every command of it, with the use the AI gives it in USES (the AI's judgement, with its reason), whether it sends
             requests (it calls the download gate or a fetch), whether it has a test program, and how often `Data collection pipeline.md` names it.
  records    for each record of a table in force (RECORDS): when it was written, and whether the SHA-256 of the program that it names equals the program now on disk and in HEAD.
  unused     functions defined in `General tools/` (tests left out) whose name stands nowhere else in `General tools/`, `Checks/` or the programs of `Ad hoc/` (a dispatch table such as
             {"build": command_build} counts as a use).
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/inventory_of_the_pipeline.py" programs|records|unused
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TOOLS = VARIANT / "General tools"
PIPELINE_DOCUMENT = VARIANT / "Data collection pipeline.md"

REBUILD, FETCH, ONE_TIME, RECORDS_USE, LIBRARY = "run again by a rebuild", "fetch (network; a key or the SEC contact)", "one-time: made a fixed result", "records of the work", "library or helper"
# (program, command or "" for a program without commands) -> (use, reason). The AI's judgement on 2026-12-02.
USES = {
    ("build_company_list.py", "labels"): (REBUILD, "stage 1, from the statement files on disk"),
    ("build_company_list.py", "companies"): (REBUILD, "stage 1; skips the companies of the register of companies left out"),
    ("build_company_list.py", "key"): (REBUILD, "stage 1"),
    ("collection_coverage.py", "build"): (REBUILD, "stage 3; reads tables of Ad hoc/ of 2026-11-27 that are in git"),
    ("collection_coverage.py", "show"): (LIBRARY, "prints the coverage"),
    ("find_commitment_facts.py", ""): (REBUILD, "stage 5"),
    ("choose_commitment_tags.py", ""): (REBUILD, "stage 5"),
    ("find_essential_items.py", ""): (REBUILD, "stage 5"),
    ("find_revenue.py", ""): (REBUILD, "stage 5"),
    ("find_physical_assets_and_capex.py", ""): (REBUILD, "stage 5; stage 14 reads its table"),
    ("sort_companies_by_essential_items.py", ""): (REBUILD, "stage 5"),
    ("find_company_profit.py", ""): (REBUILD, "stage 4"),
    ("find_item_values.py", ""): (REBUILD, "stage 6"),
    ("extract_from_statement_files.py", "extract"): (REBUILD, "stage 5, one statement file on disk"),
    ("extract_from_statement_files.py", "run-all"): (FETCH, "fetches the statement files that are not on disk"),
    ("join_statement_files.py", ""): (REBUILD, "stage 5"),
    ("find_companies_to_leave_out.py", "take-out"): (REBUILD, "applies the register to the list of companies and the units of the split"),
    ("find_companies_to_leave_out.py", "show"): (LIBRARY, "prints the register"),
    ("find_companies_to_leave_out.py", "find"): (ONE_TIME, "searched for companies under rules R1 to R8 as the student ordered them; its results are the register in git; its default input is a superseded list that only this computer holds"),
    ("find_companies_to_leave_out.py", "review"): (ONE_TIME, "reviewed the register under the answers of 12:47 on 2026-12-01; same default input"),
    ("find_companies_to_leave_out.py", "put-back"): (ONE_TIME, "put 292 companies back at 12:58 on 2026-12-01"),
    ("find_scales_in_report_text.py", ""): (REBUILD, "reads the report texts, which are not in git"),
    ("read_values_from_report_text.py", "rows"): (REBUILD, "reads report texts on disk"),
    ("read_values_from_report_text.py", "choose"): (REBUILD, "chooses values among the rows read"),
    ("read_values_from_report_text.py", "run"): (FETCH, "fetches reports at the SEC in the order of a table of picks"),
    ("build_measure_tables.py", "extract"): (REBUILD, "stage 14, the store of economy series"),
    ("build_measure_tables.py", "economies"): (REBUILD, "stage 14"),
    ("build_measure_tables.py", "columns"): (REBUILD, "stage 14"),
    ("build_measure_tables.py", "companies"): (REBUILD, "stage 14; reads the table of readings and its picks, which are not in git"),
    ("build_measure_tables.py", "prices"): (REBUILD, "stage 14"),
    ("current_liabilities_from_balance_sheet_lines.py", "targets"): (REBUILD, "stage 14a; reads the company table"),
    ("current_liabilities_from_balance_sheet_lines.py", "extract"): (REBUILD, "stage 14a, one statement file on disk"),
    ("current_liabilities_from_balance_sheet_lines.py", "build"): (REBUILD, "stage 14a"),
    ("current_liabilities_from_balance_sheet_lines.py", "run-all"): (FETCH, "fetches the statement files that are not on disk"),
    ("price_collection.py", "weights"): (REBUILD, "describes the companies with prices; its check runs after each fetch"),
    ("price_collection.py", "queue"): (REBUILD, "describes what is still to fetch; its check runs after each fetch"),
    ("price_collection.py", "plan"): (FETCH, "plans requests inside the providers' limits"),
    ("price_collection.py", "fetch"): (FETCH, "one batch of requests"),
    ("price_collection.py", "collect"): (FETCH, "the paced loop; the price fetch ended on 2026-12-02 (entry 431)"),
    ("price_draw.py", "build"): (ONE_TIME, "the keyed draw of 13:40 on 2026-11-30, the order of the last price fetch; a copy is in git"),
    ("price_draw.py", "capacity"): (ONE_TIME, "played the run of 2026-12-01 through to count what it could fetch"),
    ("order_by_information_gain.py", "order"): (ONE_TIME, "ordered the readings at the SEC of 2026-12-01; reads a queue file named in its code, which only this computer holds"),
    ("search_filing_text_for_profit.py", "pick"): (ONE_TIME, "the profit text search of 2026-11-25 and 2026-11-26"),
    ("search_filing_text_for_profit.py", "run"): (FETCH, "fetched reports for the profit text search"),
    ("search_filing_text_for_profit.py", "search"): (ONE_TIME, "the profit text search of 2026-11-25 and 2026-11-26"),
    ("search_filing_text_for_commitments.py", "search"): (ONE_TIME, "a search of report texts for commitments"),
    ("search_filing_text_for_commitments.py", "recall"): (ONE_TIME, "measured that search on known cases"),
    ("split_tool.py", "make"): (ONE_TIME, "made the master split; never made again (the student's rule); its units are in git"),
    ("split_tool.py", "take-out"): (ONE_TIME, "events applied to the master split on the student's orders; recorded in git"),
    ("split_tool.py", "put-back"): (ONE_TIME, "events applied to the master split on the student's orders; recorded in git"),
    ("split_tool.py", "check"): (REBUILD, "checks the split"),
    ("split_tool.py", "copy"): (LIBRARY, "writes the training and test copies of a table for a model"),
    ("data_loader.py", "receipt"): (LIBRARY, "the one way a model reads a side"),
    ("download_gate.py", "fetch"): (FETCH, "the one program that fetches into Data downloads/"),
    ("download_gate.py", "screen"): (LIBRARY, "screens a file"),
    ("download_gate.py", "unpack"): (LIBRARY, "unpacks an archive"),
    ("download_gate.py", "verify"): (LIBRARY, "compares the files with their recorded hashes"),
    ("download_gate.py", "retire"): (LIBRARY, "records a deletion"),
    ("fetch_economy_series.py", "list"): (LIBRARY, "prints what is on disk and what is missing"),
    ("fetch_economy_series.py", "fetch"): (FETCH, "stage 12"),
    ("economy_files.py", "summary"): (LIBRARY, "readers of the economy files"),
    ("exchange_rates.py", ""): (LIBRARY, "rates of the BIS files on disk"),
    ("add_log_entry.py", ""): (RECORDS_USE, "the decision record"),
    ("extract_log_evidence.py", ""): (RECORDS_USE, "the copies of the student's messages"),
    ("check_helper_files.py", ""): (RECORDS_USE, "checks the helper files"),
}
RECORDS = {
    "Processed data/Company list/companies.tsv record.json": "find_companies_to_leave_out.py",
    "Processed data/Ticker to company key/key.tsv record.json": "build_company_list.py",
    "Processed data/Collection coverage/record.json": "collection_coverage.py",
    "Processed data/Commitments/record.json": "choose_commitment_tags.py",
    "Processed data/Essential items/record.json": "sort_companies_by_essential_items.py",
    "Processed data/Company profit/record.json": "find_company_profit.py",
    "Processed data/Company item values/record.json": "find_item_values.py",
    "Processed data/Economy series/record.json": "build_measure_tables.py",
    "Processed data/Tables of measures/record of the company tables.json": "build_measure_tables.py",
    "Processed data/Tables of measures/record of the economy tables.json": "build_measure_tables.py",
    "Processed data/Tables of measures/record of the price tables.json": "build_measure_tables.py",
    "Processed data/Current liabilities from balance-sheet lines/record of the build.json": "current_liabilities_from_balance_sheet_lines.py",
}


def commands_of(source: str) -> list[str]:
    """The subcommands of a program, from its add_parser calls (also a loop over a tuple of names). Pure."""
    names = set(re.findall(r"add_parser\(\s*\"([a-z][a-z\-]*)\"", source))
    for group in re.findall(r"for name in \(([^)]*)\):\s*\n\s*\w+ = \w+\.add_parser\(name", source):
        names |= set(re.findall(r"\"([a-z][a-z\-]*)\"", group))
    return sorted(names)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command_programs() -> int:
    document = PIPELINE_DOCUMENT.read_text(encoding="utf-8")
    by_use = Counter()
    for program in sorted(TOOLS.glob("*.py")):
        if program.name.startswith("test_"):
            continue
        source = program.read_text(encoding="utf-8")
        sends = "yes" if ("download_gate" in source and program.name != "download_gate.py") or program.name == "download_gate.py" else "no"
        tested = "yes" if (TOOLS / f"test_{program.name}").is_file() else "no"
        mentions = document.count(program.name)
        for command in commands_of(source) or [""]:
            use, reason = USES.get((program.name, command), ("NOT SORTED", ""))
            by_use[use] += 1
            print(f"program | {program.name} | {command or '(no command)'} | {use} | {reason} | uses the download gate {sends} | test program {tested} | named in the pipeline document {mentions} times")
    print("programs | commands by use | " + " | ".join(f"{use} {count}" for use, count in sorted(by_use.items())))
    return 0


def command_records() -> int:
    for record_path, program in RECORDS.items():
        path = VARIANT / record_path
        if not path.is_file():
            print(f"record | {record_path} | ABSENT")
            continue
        record = json.loads(path.read_text(encoding="utf-8"))
        named = record.get("code") or program
        now = TOOLS / named
        at_head = subprocess.run(["git", "show", f"HEAD:./General tools/{named}"], capture_output=True, cwd=VARIANT)
        head_sha = hashlib.sha256(at_head.stdout).hexdigest() if at_head.returncode == 0 else ""
        recorded = record.get("code_sha256", "")
        print(f"record | {record_path} | written {record.get('written', '(not stated)')} | program {named} | recorded program SHA-256 {'(none)' if not recorded else recorded[:12]}"
              f" | equal to the program on disk {'yes' if recorded and now.is_file() and sha256_of(now) == recorded else 'no' if recorded else 'not stated'}"
              f" | equal to the program in HEAD {'yes' if recorded and head_sha == recorded else 'no' if recorded else 'not stated'}")
    return 0


def command_unused() -> int:
    defined = {}
    for program in sorted(TOOLS.glob("*.py")):
        if program.name.startswith("test_"):
            continue
        tree = ast.parse(program.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                defined[(program.name, node.name)] = node.lineno
    texts = {}
    for path in list(TOOLS.glob("*.py")) + list((VARIANT / "Checks").glob("*.py")) + list((VARIANT / "Ad hoc").rglob("*.py")):
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
    unused = 0
    for (program, name), line in sorted(defined.items()):
        if name == "main" or name.startswith("__"):
            continue
        pattern = re.compile(r"\b" + re.escape(name) + r"\b")
        uses = 0
        for path, text in texts.items():
            count = len(pattern.findall(text))
            if path.name == program and path.parent == TOOLS:
                count -= 1  # its own definition
            uses += count
        if uses <= 0:
            unused += 1
            print(f"unused | {program} | {name} | line {line}")
    print(f"unused | functions defined {len(defined)} | used nowhere {unused}")
    return 0


if __name__ == "__main__":
    commands = {"programs": command_programs, "records": command_records, "unused": command_unused}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print("use: programs | records | unused")
        sys.exit(2)
    sys.exit(commands[sys.argv[1]]())

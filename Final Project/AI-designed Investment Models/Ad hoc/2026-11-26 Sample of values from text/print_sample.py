#!/usr/bin/env python3
"""One-off: prints, for a keyed sample of the companies in `Processed data/Values from report text/chosen values.tsv`, the chosen values and beside them the rows of the report that a wider net of words catches, so that the AI can compare them by eye.

Written by the AI (Claude Fable 5.2) on 2026-11-26 for the step "read a keyed sample of chosen rows against the reports" (student's order of entry 252). Nothing imports this file. On 2026-11-26 at 03:43 the options --seed, --skip and --max-lines were added, for a fresh sample of the second run that leaves out the 10 companies the reader was corrected on.

Sample: the companies with a chosen value, ordered by SHA-256 of SEED + "|" + company number; the first --count are taken. Each report is fetched again through the download gate, printed from, and retired (deleted with a record), as the student permitted in entry 189. The wider net is not the reader's patterns: it prints every row that holds a number and one of the words of WIDE, and every row that looks like a statement heading or a scale note, capped at MAX_LINES per company.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import re
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
SEED = "sample of chosen values 2026-11-26"
WIDE = re.compile(r"total assets|total liabilit|equity|deficit|revenue|sales|net (income|loss|earnings)|operating activities|purchase|acquisition of|capital expenditure|property|equipment|outstanding", re.I)
HEADING = re.compile(r"balance sheet|financial (position|condition)|statements? of (operations|income|earnings|cash|loss)|in thousands|in millions|expressed in", re.I)
MAX_LINES = 110


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "General tools" / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--seed", default=SEED, help="text of the key; another text gives another sample")
    parser.add_argument("--skip", default="", help="a table with a column cik; its companies are left out of the sample")
    parser.add_argument("--max-lines", type=int, default=MAX_LINES)
    parser.add_argument("--contact-file", required=True)
    arguments = parser.parse_args()
    reader = module("read_values_from_report_text")
    tool = reader.load("search_filing_text_for_profit")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    folder = PROJECT / "Processed data" / "Values from report text"
    chosen: dict[str, list[dict]] = {}
    with open(folder / "chosen values.tsv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            chosen.setdefault(row["cik"], []).append(row)
    with open(folder / "companies and reports to read.tsv", newline="", encoding="utf-8") as handle:
        picks = {row["cik"]: row for row in csv.DictReader(handle, delimiter="\t")}
    skipped: set[str] = set()
    if arguments.skip:
        with open(arguments.skip, newline="", encoding="utf-8") as handle:
            skipped = {row["cik"] for row in csv.DictReader(handle, delimiter="\t")}
    sample = sorted((cik for cik in chosen if cik not in skipped), key=lambda cik: hashlib.sha256(f"{arguments.seed}|{cik}".encode()).hexdigest())[:arguments.count]
    for cik in sample:
        pick = picks[cik]
        print(f"=== {cik} | {pick['name']} | {pick['form']} | {pick['date_filed']} | {pick['address']}")
        for row in chosen[cik]:
            print(f"CHOSEN | {row['item']} | {row.get('number_as_printed', row.get('first_number_as_printed'))} | {row['scale']} | year {row.get('year_of_the_column', '')} | {row.get('currency_note', '')} | {row['how_chosen']} | {row.get('how_the_column_was_picked', '')[:40]} | {row['row'][:110]}")
        accession = pick["address"].rsplit("/", 1)[-1].removesuffix(".txt")
        answer = tool.gate(["fetch", "--url", pick["address"], "--source", tool.SOURCE_FOLDER, "--name", f"sample of values {cik} {accession}.txt", "--terms", "SEC: public data; fair-access rule read (S005)", "--who", "AI (Claude), print_sample.py", "--max-bytes", str(tool.MAX_FILE_BYTES), "--contact", contact])
        saved = answer.split(" | ")[1] if answer.startswith("accepted") and " | " in answer else ""
        if not saved:
            print("NOT FETCHED")
            continue
        with open(tool.DOWNLOADS / saved, encoding="latin-1") as source:
            text = source.read(tool.MAX_FILE_BYTES)
        printed = 0
        first = text.split("<DOCUMENT>")[1] if "<DOCUMENT>" in text else text
        for position, row in enumerate(tool.rows_of(first)):
            if len(row) < 200 and ((WIDE.search(row) and re.search(r"\d", row)) or (HEADING.search(row) and len(row) < 160)):
                print(f"TEXT {position} | {row[:200]}")
                printed += 1
                if printed >= arguments.max_lines:
                    print("TEXT | (cap reached)")
                    break
        tool.gate(["retire", "--reason", "read for a sample check by print_sample.py (entry 252; fetching and deleting permitted in entry 189); the address stays in the manifest", "--yes-delete", saved])
        time.sleep(3)
    return 0


if __name__ == "__main__":
    sys.exit(main())

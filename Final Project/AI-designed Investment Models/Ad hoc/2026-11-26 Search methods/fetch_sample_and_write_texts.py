#!/usr/bin/env python3
"""Fetches the sampled reports through the download gate (they stay on disk while the methods are tested) and writes each as a text file of numbered rows.

Written by the AI (Claude Fable 5.2) on 2026-11-26 for the student's order of entry 261. One report in memory at a time, at most 80,000,000 bytes. A report already fetched (its text file exists) is skipped; nothing is replaced.

The text file of a report holds the rows of the documents the pattern reader also reads (the main document, exhibits 13 and 99; data files and other exhibits are left out), cut by the same row cutter. Each line: row number, a tab, the row. A line "=== DOCUMENT <type> ===" starts each document; row numbers run on through the whole file. The table of texts lists, per report, the saved download, the rows and the characters.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["SEARCH_METHODS_DATA"]).resolve() if os.environ.get("SEARCH_METHODS_DATA") else HERE  # the folder that holds the sample, the texts, the reference reads and the spot checks; set for the test on fresh reports (added 2026-11-26)
PROJECT = HERE.parent.parent
TEXTS = DATA / "texts"
LISTING = DATA / "texts written.tsv"


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "General tools" / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contact-file", required=True)
    arguments = parser.parse_args()
    tool = module("search_filing_text_for_profit")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    with open(DATA / "sample of reports.tsv", newline="", encoding="utf-8") as handle:
        sample = list(csv.DictReader(handle, delimiter="\t"))
    TEXTS.mkdir(exist_ok=True)
    new = not LISTING.exists()
    with open(LISTING, "a", newline="", encoding="utf-8") as listing_handle:
        listing = csv.writer(listing_handle, delimiter="\t", lineterminator="\n")
        if new:
            listing.writerow(["cik", "saved_download", "documents", "rows", "characters", "outcome"])
        for pick in sample:
            target = TEXTS / f"{pick['cik']}.txt"
            if target.exists():
                continue
            accession = pick["address"].rsplit("/", 1)[-1].removesuffix(".txt")
            answer = tool.gate(["fetch", "--url", pick["address"], "--source", tool.SOURCE_FOLDER, "--name", f"test document for search methods {pick['cik']} {accession}.txt", "--terms", "SEC: public data; fair-access rule read (S005)", "--who", "AI (Claude), fetch_sample_and_write_texts.py", "--max-bytes", str(tool.MAX_FILE_BYTES), "--contact", contact])
            saved = answer.split(" | ")[1] if answer.startswith("accepted") and " | " in answer else ""
            if not saved:
                listing.writerow([pick["cik"], "", "", "", "", "not fetched: " + answer[:120].replace(contact, "(contact)")])
                time.sleep(3)
                continue
            with open(tool.DOWNLOADS / saved, encoding="latin-1") as source:
                text = source.read(tool.MAX_FILE_BYTES)
            documents = rows = characters = 0
            with open(target, "x", encoding="utf-8") as out:
                for part in text.split("<DOCUMENT>")[1:]:
                    match = re.search(r"<TYPE>([^\n]+)", part[:600])
                    kind = match.group(1).strip() if match else ""
                    if kind in tool.SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
                        continue
                    if kind.startswith("EX-") and not kind.startswith("EX-13") and not kind.startswith("EX-99"):
                        continue
                    documents += 1
                    out.write(f"=== DOCUMENT {kind} ===\n")
                    for row in tool.rows_of(part):
                        rows += 1
                        characters += len(row)
                        out.write(f"{rows}\t{row}\n")
            listing.writerow([pick["cik"], saved, documents, rows, characters, "written"])
            listing_handle.flush()
            time.sleep(3)
    return 0


if __name__ == "__main__":
    sys.exit(main())

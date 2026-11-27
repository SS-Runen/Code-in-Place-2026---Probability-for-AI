#!/usr/bin/env python3
"""Fetches the reports of `reports to run.tsv` through the download gate, writes each as a text file of numbered rows (as `fetch_sample_and_write_texts.py` does), and then deletes the download through the gate's own "retire" command, because the 1,869 reports together are about 4.2 GB and the disk has not the room to keep them.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order "Run remaining reports" (decision record, entry 304). Deleting rests on the student's permission to fetch such files and delete them later (entry 189) and happens only with the flag `--delete-each-download-after-its-text-is-written`; without the flag the downloads stay and the program stops when the disk has less than 3,500,000,000 bytes free. One report in memory at a time, at most the gate's byte limit. A report whose text file exists is skipped, so the program can be started again after a stop. Nothing is replaced. At least 3 seconds between fetches. Prints labels and data only.

The data folder is given by SEARCH_METHODS_DATA. Output there: `texts/<company number>.txt` and the table `texts written.tsv` (company number, documents, rows, characters, outcome).
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import os
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["SEARCH_METHODS_DATA"]).resolve()
PROJECT = HERE.parent.parent
TEXTS = DATA / "texts"
LISTING = DATA / "texts written.tsv"
MIN_FREE = 3_500_000_000


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "General tools" / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contact-file", required=True)
    parser.add_argument("--delete-each-download-after-its-text-is-written", action="store_true", dest="delete")
    parser.add_argument("--limit", type=int, default=0, help="stop after this many reports fetched in this run; 0 = no limit")
    arguments = parser.parse_args()
    tool = module("search_filing_text_for_profit")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    with open(DATA / "reports to run.tsv", newline="", encoding="utf-8") as handle:
        picks = list(csv.DictReader(handle, delimiter="\t"))
    TEXTS.mkdir(exist_ok=True)
    new = not LISTING.exists()
    done = written = failed = 0
    with open(LISTING, "a", newline="", encoding="utf-8") as listing_handle:
        listing = csv.writer(listing_handle, delimiter="\t", lineterminator="\n")
        if new:
            listing.writerow(["cik", "documents", "rows", "characters", "outcome"])
        for pick in picks:
            target = TEXTS / f"{pick['cik']}.txt"
            if target.exists():
                done += 1
                continue
            if shutil.disk_usage(PROJECT).free < MIN_FREE:
                print(f"stopped | less than {MIN_FREE} bytes free on the disk")
                break
            if arguments.limit and written + failed >= arguments.limit:
                break
            accession = pick["address"].rsplit("/", 1)[-1].removesuffix(".txt")
            name = f"report for the two-reader run {pick['cik']} {accession}.txt"
            answer = tool.gate(["fetch", "--url", pick["address"], "--source", tool.SOURCE_FOLDER, "--name", name, "--terms", "SEC: public data; fair-access rule read (S005)", "--who", "AI (Claude), order of entry 304", "--contact", contact])
            saved = answer.split(" | ")[1] if answer.startswith("accepted") and " | " in answer else ""
            if not saved:
                listing.writerow([pick["cik"], "", "", "", "not fetched: " + answer[:120].replace(contact, "(contact)")])
                listing_handle.flush()
                failed += 1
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
            del text
            outcome = "written"
            if arguments.delete:
                tool.gate(["retire", "--reason", "written as numbered rows by fetch_remaining_and_write_texts.py on the student's order of entry 304; the student permitted fetching and deleting such files (entry 189); its address stays in reports to run.tsv", "--yes-delete", saved])
                outcome = "written; download deleted through the gate"
            listing.writerow([pick["cik"], documents, rows, characters, outcome])
            listing_handle.flush()
            written += 1
            time.sleep(3)
    print(f"reports in the list | {len(picks)} | had a text before this run | {done} | written in this run | {written} | not fetched | {failed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

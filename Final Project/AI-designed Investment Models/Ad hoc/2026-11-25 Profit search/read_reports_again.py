#!/usr/bin/env python3
"""Fetch named reports again through the download gate, print every row that could be a bottom line, and delete the file again
through the gate. Written by the AI (Claude Fable 5.2) on 2026-11-25 for the follow-up of the profit text search (decision
record, entries 226 and 229): the first run kept at most four rows per company and deleted the report, so a doubtful company
can only be settled by reading its report again.

Input table (tab-separated, with header): cik, name, why, address.
Output (tab-separated, appended; never replaced): cik, name, why, address, bytes, kind_of_row, row
  kind_of_row "label"  = a row that the first search's rule takes (all of them, up to MAX_ROWS)
  kind_of_row "wide"   = a row under 300 characters that holds a number and begins with one of the wider words below
                         (up to MAX_ROWS); printed so that a bottom line under another name can be seen
  kind_of_row "none"   = the report was read and no such row stands in it;  "not fetched" = the gate's answer
The student's contact text is read from the file given and sent only to the SEC as the gate does; it is never printed.
Bounded: one report in memory at a time, at most MAX_FILE_BYTES of it (the search tool's limit).
Run: python -I -B read_reports_again.py --list <table> --out <table> --contact-file <file> [--seconds 3]
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent.parent / "General tools"
MAX_ROWS = 40
WIDE = re.compile(r"^\W{0,6}(?:total\s+|net\s+|consolidated\s+)*(?:comprehensive\s+)?(?:\(?(?:income|loss|earnings|profit|surplus|deficit|increase|decrease|change|excess|deficiency|result|results)\)?)\b", re.I)


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rows_of_interest(tool, text: str) -> list[tuple[str, str]]:
    """Pure: the label rows and the wide rows of one submission's text, each list cut at MAX_ROWS."""
    label: list[str] = []
    wide: list[str] = []
    for part in text.split("<DOCUMENT>")[1:]:
        match = re.search(r"<TYPE>([^\n]+)", part[:600])
        kind = match.group(1).strip() if match else ""
        if kind in tool.SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
            continue
        for row in tool.rows_of(part):
            if len(row) >= 400 or not re.search(r"\d", row):
                continue
            if tool.LABEL.match(row):
                if len(label) < MAX_ROWS:
                    label.append(f"[{kind}] {row[:300]}")
            elif len(row) < 300 and WIDE.match(row) and len(wide) < MAX_ROWS:
                wide.append(f"[{kind}] {row}")
    return [("label", row) for row in label] + [("wide", row) for row in wide]


IN_STATEMENT = re.compile(r"^\W{0,6}(?:total\s+|net\s+|consolidated\s+)*(?:comprehensive\s+)?\(?(?:income|loss|earnings|profit|surplus|deficit|increase|decrease|change|excess|deficiency|result|results|revenues?|expenses)\b", re.I)


def statement_rows(tool, text: str) -> list[tuple[str, str]]:
    """Pure: rows that stand within 80 rows after a row holding the words of an income statement, hold a number, are under 200
    characters and begin with a word of IN_STATEMENT; at most MAX_ROWS. Added at 22:38 to see a statement whose bottom line has
    a name that neither the label rule nor the wide rule takes."""
    kept: list[str] = []
    for part in text.split("<DOCUMENT>")[1:]:
        match = re.search(r"<TYPE>([^\n]+)", part[:600])
        kind = match.group(1).strip() if match else ""
        if kind in tool.SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
            continue
        left = 0
        for row in tool.rows_of(part):
            if len(row) < 120 and tool.STATEMENT_WORDS.search(row) and not re.search(r"\d{3}", row):
                left = 80
                continue
            if left > 0:
                left -= 1
                if len(row) < 200 and re.search(r"\d", row) and IN_STATEMENT.match(row) and len(kept) < MAX_ROWS:
                    kept.append(f"[{kind}] {row}")
    return [("statement", row) for row in kept]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--list", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--contact-file", required=True)
    parser.add_argument("--seconds", type=float, default=3.0)
    parser.add_argument("--statement-rows", action="store_true", help="print the rows that follow the heading of an income statement instead of the label and wide rows")
    arguments = parser.parse_args()
    tool = load("search_filing_text_for_profit")
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    done: set[str] = set()
    out = Path(arguments.out)
    if out.exists():
        with open(out, newline="", encoding="utf-8") as handle:
            done = {row["cik"] for row in csv.DictReader(handle, delimiter="\t")}
    with open(arguments.list, newline="", encoding="utf-8") as handle:
        wanted = [row for row in csv.DictReader(handle, delimiter="\t") if row["cik"] not in done]
    is_new = not out.exists()
    with open(out, "a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        if is_new:
            writer.writerow(["cik", "name", "why", "address", "bytes", "kind_of_row", "row"])
        for row in wanted:
            started = time.monotonic()
            accession = row["address"].rsplit("/", 1)[-1].removesuffix(".txt")
            name = f"profit search read again {row['cik']} ({accession}).txt"
            # The first attempt (22:35) named the files with a comma, which the gate turns into "_"; the script then did not find
            # them and wrote "not fetched" although all were fetched. A file left by that attempt is read from disk, not fetched again.
            left = tool.DOWNLOADS / tool.SOURCE_FOLDER / f"profit search_ read again {row['cik']} ({accession}).txt"
            if left.is_file():
                name = left.name
            answer = "accepted (on disk from the first attempt)" if left.is_file() else tool.gate(["fetch", "--url", row["address"], "--source", tool.SOURCE_FOLDER, "--name", name, "--terms", "SEC: public data; fair-access rule read (S005)",
                                "--who", "AI (Claude), read_reports_again.py", "--max-bytes", str(tool.MAX_FILE_BYTES), "--contact", contact])
            path = tool.DOWNLOADS / tool.SOURCE_FOLDER / name
            head = [row["cik"], row["name"], row["why"], row["address"]]
            if not answer.startswith("accepted") or not path.is_file():
                writer.writerow(head + ["", "not fetched", answer[:150].replace(contact, "(contact)")])
            else:
                size = path.stat().st_size
                with open(path, encoding="latin-1") as source:
                    text = source.read(tool.MAX_FILE_BYTES)
                    found = statement_rows(tool, text) if arguments.statement_rows else rows_of_interest(tool, text)
                for kind, text in found or [("none", "")]:
                    writer.writerow(head + [size, kind, text])
                tool.gate(["retire", "--reason", "read again by read_reports_again.py for the follow-up of the profit text search (entries 226, 229); the student permitted fetching and deleting such files (entry 189); its address stays in the manifest and in the output table",
                           "--yes-delete", f"{tool.SOURCE_FOLDER}/{name}"])
            handle.flush()
            wait = arguments.seconds - (time.monotonic() - started)
            if wait > 0:
                time.sleep(wait)
    print(f"reports asked for | {len(wanted)} | skipped, already in the output | {len(done)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

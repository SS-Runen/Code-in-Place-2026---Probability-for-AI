#!/usr/bin/env python3
"""Checks the form of the answer files of the spot checks against their requests. Written by the AI (Claude Sonnet 5.5) on 2026-11-26 (decision record, entries 314, 315): several agents could not count tabs themselves.

For every answer file in `<data folder>/spot checks/answers/`: the header has the ten columns of the instructions; every line has exactly 10 tab-separated cells; the items are those of the request `<data folder>/spot checks/requests/<company>.md` (headings starting `## `), each once, in its order; the status is found, not disclosed or unclear; a found item has a number with digits. Cells are compared after stripping spaces (a lone space in an empty cell is reported as a warning, not a fault). Prints labels and data only; exit code 1 when a file has a fault. Data folder from SEARCH_METHODS_DATA. `--plant-error` checks one made-up bad answer to show the check can fail.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

HEADER = ["item", "status", "number_as_printed", "sign", "scale", "currency", "period_end", "months", "row", "note"]
STATUSES = {"found", "not disclosed", "unclear"}


def faults_of(answer: str, request_items: list[str]) -> tuple[list[str], list[str]]:
    """Pure. Returns (faults, warnings) for the text of one answer file."""
    faults, warnings = [], []
    lines = answer.rstrip("\n").split("\n")
    if [c.strip() for c in lines[0].split("\t")] != HEADER:
        faults.append("header")
    items = []
    for number, line in enumerate(lines[1:], start=2):
        cells = line.split("\t")
        if len(cells) != 10:
            faults.append(f"line {number}: {len(cells)} cells")
            continue
        if any(c != c.strip() and not c.strip() for c in cells):
            warnings.append(f"line {number}: a cell of spaces only")
        item, status, value = cells[0].strip(), cells[1].strip(), cells[2].strip()
        items.append(item)
        if status not in STATUSES:
            faults.append(f"line {number}: status '{status}'")
        if status == "found" and not re.search(r"\d", value):
            faults.append(f"line {number}: found without a number")
    if items != request_items:
        faults.append(f"items {items} differ from the request {request_items}")
    return faults, warnings


def main() -> int:
    if "--plant-error" in sys.argv:
        faults, _ = faults_of("item\tstatus\nrevenue\tfound\t\n", ["revenue"])
        print(f"planted | faults found | {len(faults)}")
        return 0 if faults else 1
    data = Path(os.environ["SEARCH_METHODS_DATA"]).resolve()
    checked = bad = warned = 0
    for path in sorted((data / "spot checks" / "answers").glob("*.tsv")):
        request = (data / "spot checks" / "requests" / f"{path.stem}.md").read_text(encoding="utf-8")
        faults, warnings = faults_of(path.read_text(encoding="utf-8"), re.findall(r"^## (\S+)", request, re.M))
        checked += 1
        bad += bool(faults)
        warned += bool(warnings)
        if faults or warnings:
            print(f"{path.stem} | faults | {'; '.join(faults) or '-'} | warnings | {'; '.join(warnings) or '-'}")
    print(f"answer files | {checked} | with a fault | {bad} | with a warning | {warned}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

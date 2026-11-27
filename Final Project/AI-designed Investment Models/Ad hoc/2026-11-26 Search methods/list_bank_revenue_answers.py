#!/usr/bin/env python3
"""Lists the revenue answers of the spot checks that the student's ruling of 15:27 on 2026-11-26 (decision record, entry 344) says not to use as revenue: answers with status found or unclear and a number, whose note says that the statement shows no total revenue (or net sales) line. They come from the time before the ruling, when agents were told to answer "unclear" with the totals or took total interest income as revenue. The answer files are not changed; the list is what a merge step must read as "legitimate missing item".

Written by the AI (Claude Opus 5.5 session, run by Sonnet 5.5) on 2026-11-26. Usage: `list_bank_revenue_answers.py --data <data folder> --out <table>` (refuses if the output exists); `--test` runs the unit tests; `--plant-error` runs them with one phrase of the rule removed, to show that they can fail.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

PHRASES = [r"no total revenue", r"no line named revenue", r"no single total revenue", r"no revenue or net sales"]


def selected(lines: list[list[str]], phrases: list[str] = PHRASES) -> list[list[str]]:
    """Pure: the revenue lines (10 cells) with status found or unclear, a number, and a note that names one of the phrases."""
    pattern = re.compile("|".join(phrases))
    return [cells for cells in lines if len(cells) >= 10 and cells[0] == "revenue" and cells[1] in ("found", "unclear") and cells[2] and pattern.search(cells[9].lower())]


def tests(plant: bool) -> int:
    phrases = PHRASES[1:] if plant else PHRASES
    line = lambda status, number, note: ["revenue", status, number, "positive", "thousands", "USD", "2010-12-31", "12", "5", note]
    cases = [
        ("a bank line with a number is listed", len(selected([line("unclear", "157,198", "Bank income statement has no total revenue line")], phrases)), 1),
        ("a not-disclosed line is not listed", len(selected([line("not disclosed", "", "no total revenue line")], phrases)), 0),
        ("an ordinary found line is not listed", len(selected([line("found", "100", "Net sales of the consolidated statement")], phrases)), 0),
        ("another item is not listed", len(selected([["net_income"] + line("found", "5", "no total revenue line")[1:]], phrases)), 0),
    ]
    failed = 0
    for name, got, want in cases:
        failed += got != want
        print(f"test | {name} | {'pass' if got == want else 'FAIL'}")
    print(f"tests | {len(cases)} | failed | {failed}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data")
    parser.add_argument("--out")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--plant-error", action="store_true")
    arguments = parser.parse_args()
    if arguments.test or arguments.plant_error:
        return tests(arguments.plant_error)
    out = Path(arguments.out)
    if out.exists():
        print("refused | the output exists; this program replaces nothing")
        return 2
    rows = []
    for path in sorted((Path(arguments.data) / "spot checks" / "answers").glob("*.tsv")):
        lines = [line.split("\t") for line in path.read_text(encoding="utf-8").split("\n")[1:] if line.strip()]
        rows += [[path.stem] + cells[:9] + [cells[9]] for cells in selected(lines)]
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company", "item", "status", "number_as_printed", "sign", "scale", "currency", "period_end", "months", "row", "note"])
        writer.writerows(rows)
    print(f"revenue answers listed | {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

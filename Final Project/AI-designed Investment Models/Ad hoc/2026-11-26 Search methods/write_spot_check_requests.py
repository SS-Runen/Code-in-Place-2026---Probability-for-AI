#!/usr/bin/env python3
"""Writes, per report, the request for a spot check by an agent: the items that the acceptance rule leaves open, with what each search method found and where.

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's order: spot checks may be inserted, and are kept only if they improve on the combinations of search methods). An item is ACCEPTED without a look when the methods `patterns` and `combined strict` give the same number and scale; every other statement item of the report goes into the request (the number of shares is not part of it). The reference reads are NOT used here: the request holds only what the search methods found.

Output: `spot checks/requests/<company number>.md`, and `spot checks/accepted values.tsv` with the accepted values. Refuses if the folder of requests exists.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["SEARCH_METHODS_DATA"]).resolve() if os.environ.get("SEARCH_METHODS_DATA") else HERE  # the folder that holds the sample, the texts, the reference reads and the spot checks; set for the test on fresh reports (added 2026-11-26)
ITEMS = ["total_assets", "total_liabilities_and_equity", "equity", "physical_assets", "revenue", "interest_or_investment_income", "net_income", "cash_from_operations", "capital_expenditure"]
SHOWN = ["patterns", "combined strict", "boolean proximity", "bm25", "structure"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", required=True)
    arguments = parser.parse_args()
    folder = DATA / "spot checks" / "requests"
    if folder.exists():
        print("refused | the folder of requests exists; this program replaces nothing")
        return 2
    folder.mkdir(parents=True)
    (DATA / "spot checks" / "answers").mkdir(exist_ok=True)
    answers: dict[str, dict[str, dict[str, dict]]] = {}
    with open(arguments.answers, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            answers.setdefault(row["cik"], {}).setdefault(row["item"], {})[row["method"]] = row
    accepted_rows = []
    open_items = 0
    for cik in sorted(answers, key=int):
        lines = [f"# Spot check request for report {cik}", "", f"Text file: `texts/{cik}.txt` (numbered rows).", "", "Items to settle, with what the search programs found (number as picked, scale words found, row number). A program's pick may be wrong; `-` means it found nothing.", ""]
        open_here = []
        hints: set[int] = set()
        for item in ITEMS:
            found = answers[cik].get(item, {})
            a, b = found.get("patterns"), found.get("combined strict")
            if a and b and (a["number"], a["scale"]) == (b["number"], b["scale"]):
                accepted_rows.append([cik, item, a["number"], a["scale"], a["year"], a["row"]])
                hints.add(int(a["row"]))
                continue
            open_here.append(item)
            lines.append(f"## {item}")
            for method in SHOWN:
                r = found.get(method)
                lines.append(f"- {method}: " + (f"{r['number']} | scale {r['scale']} | row {r['row']}" if r else "-"))
            lines.append("")
        if hints:
            lines += ["Rows of items already settled by the programs (the statements are probably near them): " + ", ".join(str(n) for n in sorted(hints)), ""]
        open_items += len(open_here)
        if open_here:
            (folder / f"{cik}.md").write_text("\n".join(lines), encoding="utf-8")
    with open(DATA / "spot checks" / "accepted values.tsv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "item", "number", "scale", "year", "row"])
        writer.writerows(accepted_rows)
    print(f"reports | {len(answers)} | requests written | {len(list(folder.glob('*.md')))} | items accepted | {len(accepted_rows)} | items left open | {open_items}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

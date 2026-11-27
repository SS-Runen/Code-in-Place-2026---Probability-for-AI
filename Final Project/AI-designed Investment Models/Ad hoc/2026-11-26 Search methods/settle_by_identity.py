#!/usr/bin/env python3
"""Settles open items by the one exact tie of a balance sheet: total liabilities and equity equals total assets. Written by the AI (Claude Sonnet 5.5) on 2026-11-26 on the student's order to settle the open items by programs first (decision record, entries 308 and 310).

Rule (pure function `settle`): when `total_assets` is an ACCEPTED value of a report (both readers gave the same number and scale) and `total_liabilities_and_equity` is not accepted, the second takes the number, scale and year of the first (row = row of total assets) and is written to the output with the rule name. The other direction is not used: no case of it occurred in the sample reports. On the sample reports with reference reads the rule gave 4 right of 4 (development and first test) and 5 right of 5 (second and third test), checked by a scratch program of the session; the check is not part of this file.

Usage: `settle_by_identity.py --accepted <accepted values.tsv> --out <settled by identity.tsv>`; refuses if the output exists. `--plant-error` runs the unit tests with one rule changed to show that they can fail. `--test` runs the unit tests.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def settle(accepted: list[dict]) -> list[dict]:
    """Pure. accepted: rows with cik, item, number, scale, year, row. Returns derived rows (cik, item, number, scale, year, row, rule)."""
    have: dict[str, dict[str, dict]] = {}
    for row in accepted:
        have.setdefault(row["cik"], {})[row["item"]] = row
    derived = []
    for cik in sorted(have, key=int):
        items = have[cik]
        if "total_assets" in items and "total_liabilities_and_equity" not in items:
            source = items["total_assets"]
            derived.append({"cik": cik, "item": "total_liabilities_and_equity", "number": source["number"], "scale": source["scale"], "year": source["year"], "row": source["row"], "rule": "equal to accepted total_assets"})
    return derived


def tests(plant: bool) -> int:
    rule = settle if not plant else (lambda rows: [dict(r, number="0") for r in settle(rows)])
    row = lambda cik, item, n: {"cik": cik, "item": item, "number": n, "scale": "thousands", "year": "2010", "row": "5"}
    failed = 0
    cases = [
        ("copies total assets", rule([row("1", "total_assets", "100")]), [("1", "total_liabilities_and_equity", "100")]),
        ("nothing when both accepted", rule([row("1", "total_assets", "100"), row("1", "total_liabilities_and_equity", "100")]), []),
        ("nothing from total liabilities and equity alone", rule([row("1", "total_liabilities_and_equity", "100")]), []),
        ("nothing without total assets", rule([row("1", "equity", "50")]), []),
        ("two reports kept apart", rule([row("2", "total_assets", "7"), row("10", "total_assets", "9")]), [("2", "total_liabilities_and_equity", "7"), ("10", "total_liabilities_and_equity", "9")]),
    ]
    for name, got, want in cases:
        ok = [(r["cik"], r["item"], r["number"]) for r in got] == want
        failed += not ok
        print(f"test | {name} | {'pass' if ok else 'FAIL'}")
    print(f"tests | {len(cases)} | failed | {failed}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--accepted")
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
    with open(arguments.accepted, encoding="utf-8", newline="") as handle:
        accepted = list(csv.DictReader(handle, delimiter="\t"))
    derived = settle(accepted)
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "item", "number", "scale", "year", "row", "rule"])
        for r in derived:
            writer.writerow([r[k] for k in ("cik", "item", "number", "scale", "year", "row", "rule")])
    print(f"accepted rows | {len(accepted)} | settled by identity | {len(derived)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

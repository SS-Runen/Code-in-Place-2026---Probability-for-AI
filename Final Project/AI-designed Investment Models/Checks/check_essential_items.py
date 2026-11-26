#!/usr/bin/env python3
"""Numeric checks of `Essential items by company.md`. Written by the AI (Claude Fable 5.2) on 2026-11-25.

Every number in the document followed by an id in square brackets, such as 134 [E6], is counted again from
`Processed data/Essential items/states by company.tsv` and the list of companies left out, and compared. With
--planted-errors each counted value is raised by one and every check must then fail.
Output: id | what | in the document | computed | pass or FAIL. Exit code 1 on a failure (or on a planted error not detected).
Run: python -I -B Checks/check_essential_items.py [--planted-errors]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ITEMS = PROJECT / "Processed data" / "Essential items"
DOCUMENT = PROJECT / "Essential items by company.md"
BANK = ["bank_interest", "bank_nonint_inc", "bank_nonint_exp", "bank_deposits", "bank_provision"]
INSURER = ["ins_premiums", "ins_claims"]


def computed_values() -> dict[str, tuple[str, int]]:
    with open(ITEMS / "states by company.tsv", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    with open(ITEMS / "companies left out (list only, nothing was cut).tsv", newline="", encoding="utf-8") as handle:
        left = list(csv.DictReader(handle, delimiter="\t"))

    def count(test) -> int:
        return sum(1 for row in rows if test(row))
    tagged = lambda row: row["total_assets"] != "no tagged facts"
    out = lambda row: row["profit"] in ("not found", "not searched: issuer of asset-backed securities")
    kept = lambda row: not out(row)
    known = ("tag", "can be worked out")
    four = lambda row: row["total_assets"] in known and row["equity"] in known and row["profit"].startswith("tag") and row["cash_from_operations"] == "tag"
    has_all = lambda row, items: all(row[item + "_in_tagged_facts"] == "yes" for item in items)
    code = lambda row: row["industry_code"].strip().zfill(4)
    deposit = lambda row: kept(row) and row["kind"] == "banks and lenders" and code(row)[:3] in ("602", "603")
    lender = lambda row: kept(row) and row["kind"] == "banks and lenders" and code(row)[:3] not in ("602", "603")
    carrier = lambda row: kept(row) and row["kind"] == "insurers" and code(row)[:2] == "63"
    agent = lambda row: kept(row) and row["kind"] == "insurers" and code(row)[:2] == "64"
    values = {
        "E1": ("companies", len(rows)), "E2": ("with tagged facts", count(tagged)), "E3": ("without tagged facts", count(lambda r: not tagged(r))),
        "E4": ("total assets: tag", count(lambda r: r["total_assets"] == "tag")), "E5": ("total assets: can be worked out", count(lambda r: r["total_assets"] == "can be worked out")),
        "E6": ("total assets: not in tagged facts", count(lambda r: r["total_assets"] == "not in tagged facts")),
        "E7": ("equity: tag", count(lambda r: r["equity"] == "tag")), "E8": ("equity: can be worked out", count(lambda r: r["equity"] == "can be worked out")),
        "E9": ("equity: not in tagged facts", count(lambda r: r["equity"] == "not in tagged facts")),
        "E10": ("cash from operations: tag", count(lambda r: r["cash_from_operations"] == "tag")), "E11": ("cash from operations: not in tagged facts", count(lambda r: r["cash_from_operations"] == "not in tagged facts")),
        "E12": ("shares: tag", count(lambda r: r["number_of_shares"] == "tag")), "E13": ("shares: can be worked out", count(lambda r: r["number_of_shares"] == "can be worked out")),
        "E14": ("shares: not in tagged facts", count(lambda r: r["number_of_shares"] == "not in tagged facts")),
        "E15": ("capital expenditure: tag", count(lambda r: r["capital_expenditure"] == "tag")),
        "E16": ("capital expenditure: none, holds physical assets", count(lambda r: r["capital_expenditure"] == "not in tagged facts, holds physical assets")),
        "E17": ("capital expenditure: none, no physical assets tagged", count(lambda r: r["capital_expenditure"] == "not in tagged facts, no physical assets tagged")),
        "E20": ("rows of the list of companies left out", len(left)), "E21": ("left out: profit not found", count(lambda r: r["profit"] == "not found")),
        "E22": ("left out: issuers of asset-backed securities not read", count(lambda r: r["profit"].startswith("not searched"))),
        "E23": ("companies not on the list", count(kept)), "E24": ("not on the list, with tagged facts", count(lambda r: kept(r) and tagged(r))),
        "E25": ("not on the list, without tagged facts", count(lambda r: kept(r) and not tagged(r))), "E26": ("not on the list, all four items in tagged facts", count(lambda r: kept(r) and four(r))),
        "E27": ("not on the list, profit in the text only", count(lambda r: kept(r) and r["profit"] == "in the text of a report")),
        "E30": ("kept and tagged, no total assets", count(lambda r: kept(r) and r["total_assets"] == "not in tagged facts")),
        "E31": ("kept and tagged, no equity", count(lambda r: kept(r) and r["equity"] == "not in tagged facts")),
        "E32": ("kept and tagged, no cash from operations", count(lambda r: kept(r) and r["cash_from_operations"] == "not in tagged facts")),
        "E33": ("of these, commodity pools and one-asset trusts", count(lambda r: kept(r) and r["cash_from_operations"] == "not in tagged facts" and r["finer_kind"].startswith("commodity"))),
        "E34": ("kept and tagged, no number of shares", count(lambda r: kept(r) and r["number_of_shares"] == "not in tagged facts")),
        "E35": ("of these, shell companies", count(lambda r: kept(r) and r["number_of_shares"] == "not in tagged facts" and r["finer_kind"].startswith("shell"))),
        "E36": ("kept, no total assets, 10 or fewer tags", count(lambda r: kept(r) and r["total_assets"] == "not in tagged facts" and int(r["tags_in_the_file"]) <= 10)),
        "E40": ("deposit banks kept", count(deposit)), "E41": ("deposit banks with all five items", count(lambda r: deposit(r) and has_all(r, BANK))),
        "E42": ("other banking and lending kept", count(lender)), "E43": ("other banking and lending with all five", count(lambda r: lender(r) and has_all(r, BANK))),
        "E44": ("insurance carriers kept", count(carrier)), "E45": ("insurance carriers with both items", count(lambda r: carrier(r) and has_all(r, INSURER))),
        "E46": ("insurance agents kept", count(agent)), "E47": ("insurance agents with both items", count(lambda r: agent(r) and has_all(r, INSURER))),
        "E48": ("other finance kept", count(lambda r: kept(r) and r["kind"] == "other finance")), "E49": ("other finance with the four items", count(lambda r: kept(r) and r["kind"] == "other finance" and four(r))),
        "E50": ("kept without an industry code", count(lambda r: kept(r) and r["kind"] == "no code")),
    }
    return values


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--planted-errors", action="store_true")
    arguments = parser.parse_args()
    in_document = {tag: int(number.replace(",", "")) for number, tag in re.findall(r"(\d[\d,]*) \[(E\d+)\]", DOCUMENT.read_text(encoding="utf-8"))}
    values = computed_values()
    failures = 0
    for tag, (what, value) in values.items():
        if arguments.planted_errors:
            value += 1
        passed = in_document.get(tag) == value
        failures += not passed
        print(f"{tag} | {what} | {in_document.get(tag)} | {value} | {'pass' if passed else 'FAIL'}")
    missing = sorted(set(in_document) - set(values))
    if arguments.planted_errors:
        print(f"planted errors | {len(values)} | not detected | {len(values) - failures}")
        return 1 if failures != len(values) else 0
    print(f"checks | {len(values)} | failures | {failures} | ids in the document without a check | {missing}")
    return 1 if failures or missing else 0


if __name__ == "__main__":
    sys.exit(main())

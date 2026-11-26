#!/usr/bin/env python3
"""Give every company of the list a state for each item the student called essential, and write the list of companies left
out under the student's rule on net income. Written by the AI (Claude Fable 5.2) on 2026-11-25 on the student's order of
22:42 (decision record, entry 231).

Reads:  Processed data/Essential items/items by company.tsv (made by find_essential_items.py),
        Processed data/Company profit/profit by company and year.tsv and profit for other periods.tsv,
        Processed data/Company profit/Text search/companies by class.tsv.
Writes: Processed data/Essential items/states by company.tsv
        Processed data/Essential items/companies left out (list only, nothing was cut).tsv
        Refuses to replace an existing file unless the person running it passes --overwrite.

States (the words are fixed; the check script counts them):
  total assets      "tag" | "can be worked out" (the total of liabilities and equity, or liabilities plus equity) |
                    "not in tagged facts" | "no tagged facts"
  equity            "tag" (equity in any legal form, or net assets) | "can be worked out" (assets minus liabilities) | as above
  profit            "tag, fiscal year" | "tag, other period" | "in the text of a report" | "not found" |
                    "not searched: issuer of asset-backed securities" | "not settled" | "not read: report too large"
  cash from operations   "tag" | "not in tagged facts" | "no tagged facts"
  number of shares  "tag" | "can be worked out" (profit and earnings per share) | "not in tagged facts" | "no tagged facts"
  capital expenditure    "tag" | "not in tagged facts, holds physical assets" | "not in tagged facts, no physical assets tagged" | "no tagged facts"
Kind of company (from the industry code; the AI's grouping, used only to describe patterns):
  banks and lenders (60, 61), insurers (63, 64), other finance (62, 65, 67), all other companies, no code;
  and inside them a finer word for codes 6221 and 6199 (commodity pools and trusts that hold one asset), 6770 (shell companies
  formed to buy a business), 6795 and 6798 (royalty and real-estate trusts).
Left out: only under the student's rule that a company without a profit ("net income") is rejected. A company is put on the
list when its profit state is "not found" or "not searched: issuer of asset-backed securities". The other items lead to no
entry; their states are for the student's ruling.
Pure functions except main. Run: python -I -B "General tools/sort_companies_by_essential_items.py" [--overwrite]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ITEMS = PROJECT / "Processed data" / "Essential items"
PROFIT = PROJECT / "Processed data" / "Company profit"


def group_of(code: str) -> tuple[str, str]:
    if not code.strip().isdigit():
        return "no code", ""
    full = code.strip().zfill(4)
    two = int(full[:2])
    finer = {"6221": "commodity pool or trust holding one asset", "6199": "commodity pool or trust holding one asset", "6770": "shell company formed to buy a business",
             "6795": "royalty or real-estate trust", "6798": "royalty or real-estate trust"}.get(full, "")
    if two in (60, 61):
        return "banks and lenders", finer
    if two in (63, 64):
        return "insurers", finer
    if 60 <= two <= 67:
        return "other finance", finer
    return "all other companies", finer


def states_of(row: dict, with_year: set[str], other_period: set[str], text_class: dict[str, str]) -> dict[str, str]:
    """Pure: the six states of one company."""
    def has(name: str) -> bool:
        return int(row[name + "_any"]) > 0
    number = row["company_number"]
    no_file = row["has_file_of_tagged_facts"] != "yes"
    klass = text_class.get(number)
    if number in with_year:
        profit = "tag, fiscal year"
    elif number in other_period:
        profit = "tag, other period"
    elif klass is None:
        profit = "not searched: issuer of asset-backed securities"
    elif klass.startswith("bottom line"):
        profit = "in the text of a report"
    elif klass == "not settled":
        profit = "not settled"
    elif klass.startswith("not read"):
        profit = "not read: report too large"
    else:
        profit = "not found"
    if no_file:
        return {"total_assets": "no tagged facts", "equity": "no tagged facts", "profit": profit, "cash_from_operations": "no tagged facts", "number_of_shares": "no tagged facts", "capital_expenditure": "no tagged facts"}
    own = has("equity") or has("net_assets")
    return {
        "total_assets": "tag" if has("assets") else "can be worked out" if has("assets_sum") or (has("liabilities") and own) else "not in tagged facts",
        "equity": "tag" if own else "can be worked out" if (has("assets") or has("assets_sum")) and has("liabilities") else "not in tagged facts",
        "profit": profit,
        "cash_from_operations": "tag" if has("cash_ops") else "not in tagged facts",
        "number_of_shares": "tag" if has("shares") else "can be worked out" if has("eps") and profit.startswith("tag") else "not in tagged facts",
        "capital_expenditure": "tag" if has("capex") else "not in tagged facts, holds physical assets" if has("ppe") else "not in tagged facts, no physical assets tagged",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output; only the person running the script decides this")
    arguments = parser.parse_args()
    states_path = ITEMS / "states by company.tsv"
    left_path = ITEMS / "companies left out (list only, nothing was cut).tsv"
    for path in (states_path, left_path):
        if path.exists() and not arguments.overwrite:
            print(f"refused | the file exists and --overwrite was not given | {path.relative_to(PROJECT)}")
            return 1
    csv.field_size_limit(10 ** 8)

    def column(path: Path, name: str) -> set[str]:
        with open(path, newline="", encoding="utf-8") as handle:
            return {row[name] for row in csv.DictReader(handle, delimiter="\t")}
    with_year = column(PROFIT / "profit by company and year.tsv", "company_number")
    other_period = column(PROFIT / "profit for other periods.tsv", "company_number")
    with open(PROFIT / "Text search" / "companies by class.tsv", newline="", encoding="utf-8") as handle:
        text_class = {row["cik"]: row["class"] for row in csv.DictReader(handle, delimiter="\t")}
    names = ["total_assets", "equity", "profit", "cash_from_operations", "number_of_shares", "capital_expenditure"]
    bank = ["bank_interest", "bank_nonint_inc", "bank_nonint_exp", "bank_deposits", "bank_provision", "ins_premiums", "ins_claims"]
    left = 0
    with open(ITEMS / "items by company.tsv", newline="", encoding="utf-8") as source, open(states_path, "w", newline="", encoding="utf-8") as out, open(left_path, "w", newline="", encoding="utf-8") as out_left:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer_left = csv.writer(out_left, delimiter="\t", lineterminator="\n")
        head = ["company_number", "latest_name", "industry_code", "kind", "finer_kind", "first_quarter", "last_quarter", "quarters_with_report", "tags_in_the_file"] + names + [name + "_in_tagged_facts" for name in bank]
        writer.writerow(head)
        writer_left.writerow(["company_number", "latest_name", "industry_code", "kind", "rule", "reason", "class_in_the_text_search"])
        for row in csv.DictReader(source, delimiter="\t"):
            kind, finer = group_of(row["industry_code"])
            states = states_of(row, with_year, other_period, text_class)
            writer.writerow([row["company_number"], row["latest_name"], row["industry_code"], kind, finer, row["first_quarter"], row["last_quarter"], row["quarters_with_report"], row["tags"]]
                            + [states[name] for name in names] + ["yes" if int(row[name + "_any"]) > 0 else "no" for name in bank])
            if states["profit"] in ("not found", "not searched: issuer of asset-backed securities"):
                left += 1
                writer_left.writerow([row["company_number"], row["latest_name"], row["industry_code"], kind, "net income (entry 231): a company without this metric is rejected",
                                      "no profit in tagged facts and none in the reports read" if states["profit"] == "not found" else "no tagged facts; issuer of asset-backed securities, not read one by one (in a sample of 30 none shows a profit)",
                                      text_class.get(row["company_number"], "")])
    print(f"companies left out, as a list | {left}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Compares the agents' `found` answers of the spot checks with the SEC's tagged facts (bulk file of the company facts interface, S064) for the same company, item and period end. Read-only; writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-11-26 at the student's order to check the spot checks against observable objects. The report texts of these companies were read because their tagged facts lacked the item for that report (pipeline, source 3); so for most answers no tagged fact exists, and the comparison covers only the answers where one does. A tagged fact is a second, independent reading by the filer itself; it is not a reference read and agreement does not prove the agent's reading of the period or scale.

Data folder: the environment variable SEARCH_METHODS_DATA. The company facts file: `--facts <path to companyfacts.zip>`; each company's JSON member is read alone, never unpacked to disk.
Match: the answer's value (digits times scale, with its sign) is within 0.5 percent of a tagged value of a mapped tag with the same end date (and, for flows, a period of the answer's months within 20 days); sign is compared too (`sign only` when only the absolute value matches).
`--plant-error`: one compared answer's value is multiplied by 10 in memory, to show that a mismatch is reported.
`--list`: prints each compared answer with its verdict.
"""
from __future__ import annotations

import json
import os
import re
import sys
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path

TAGS = {
    "total_assets": ["Assets"],
    "total_liabilities_and_equity": ["LiabilitiesAndStockholdersEquity"],
    "equity": ["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity"],
    "physical_assets": ["PropertyPlantAndEquipmentNet"],
    "revenue": ["Revenues", "SalesRevenueNet", "SalesRevenueGoodsNet", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueServicesNet"],
    "interest_or_investment_income": ["InvestmentIncomeInterest", "InvestmentIncomeInterestAndDividend", "InterestAndDividendIncomeOperating", "InterestIncomeOperating"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "cash_from_operations": ["NetCashProvidedByUsedInOperatingActivities"],
    "capital_expenditure": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
}
SCALE = {"units": 1, "thousands": 1_000, "millions": 1_000_000, "billions": 1_000_000_000}
FLOWS = {"revenue", "interest_or_investment_income", "net_income", "cash_from_operations", "capital_expenditure"}


def value_of(answer: dict) -> float | None:
    """Pure: the answer's value in units with its sign, or None if it cannot be read."""
    printed = re.sub(r"[^0-9.]", "", answer.get("number_as_printed", ""))
    if not printed or answer.get("scale") not in SCALE:
        return None
    try:
        number = float(printed) * SCALE[answer["scale"]]
    except ValueError:
        return None
    return -number if answer.get("sign") == "negative" else number


def facts_for(company_facts: dict, item: str) -> list[dict]:
    """Pure: the tagged values (us-gaap, USD) of the tags mapped to one item."""
    found = []
    for tag in TAGS[item]:
        units = company_facts.get("facts", {}).get("us-gaap", {}).get(tag, {}).get("units", {})
        found += [dict(fact, tag=tag) for fact in units.get("USD", [])]
    return found


def verdict(answer: dict, item: str, facts: list[dict]) -> str:
    """Pure: `match`, `sign only`, `mismatch` or `no fact` for one answer and the company's facts."""
    value = value_of(answer)
    end = answer.get("period_end", "")
    if value is None or not end:
        return "no fact"
    candidates = [fact for fact in facts if fact.get("end") == end]
    if item in FLOWS and answer.get("months", "").isdigit():
        months = int(answer["months"])
        def length_ok(fact: dict) -> bool:
            if not fact.get("start"):
                return False
            days = (date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])).days
            return abs(days - months * 30.44) <= 20
        candidates = [fact for fact in candidates if length_ok(fact)]
    if not candidates:
        return "no fact"
    def close(a: float, b: float) -> bool:
        return abs(a - b) <= 0.005 * max(abs(a), abs(b), 1)
    if any(close(value, float(fact["val"])) for fact in candidates):
        return "match"
    if any(close(abs(value), abs(float(fact["val"]))) for fact in candidates):
        return "sign only"
    return "mismatch | tagged " + ", ".join(sorted({f"{fact['tag']}={fact['val']}" for fact in candidates})[:3])


def main() -> int:
    data = Path(os.environ["SEARCH_METHODS_DATA"])
    facts_path = Path(sys.argv[sys.argv.index("--facts") + 1])
    plant = "--plant-error" in sys.argv
    counts, by_item = Counter(), {}
    lines_out = []
    with zipfile.ZipFile(facts_path) as archive:
        members = set(archive.namelist())
        for path in sorted((data / "spot checks" / "answers").glob("*.tsv")):
            company = path.stem
            member = f"CIK{int(company):010d}.json"
            rows = [line.split("\t") for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]
            header, answers = rows[0], [dict(zip(rows[0], row)) for row in rows[1:]]
            found = [a for a in answers if a.get("status") == "found" and a.get("item") in TAGS]
            if not found:
                continue
            if member not in members:
                counts["answers of companies without a facts file"] += len(found)
                continue
            company_facts = json.loads(archive.read(member))
            for answer in found:
                if plant and counts["compared"] == 0 and value_of(answer):
                    answer = dict(answer, number_as_printed=str(float(re.sub(r"[^0-9.]", "", answer["number_as_printed"])) * 10))
                result = verdict(answer, answer["item"], facts_for(company_facts, answer["item"]))
                key = result.split(" |")[0]
                counts["answers checked"] += 1
                counts[key] += 1
                if key != "no fact":
                    counts["compared"] += 1
                    by_item.setdefault(answer["item"], Counter())[key] += 1
                    lines_out.append(f"{company} | {answer['item']} | {answer['number_as_printed']} {answer.get('scale')} {answer.get('sign')} | {answer.get('period_end')} | {result}")
    for key in ("answers of companies without a facts file", "answers checked", "no fact", "compared", "match", "sign only", "mismatch"):
        print(f"{key} | {counts[key]}")
    for item, c in sorted(by_item.items()):
        print(f"item | {item} | " + " | ".join(f"{k} {v}" for k, v in sorted(c.items())))
    if "--list" in sys.argv:
        for line in lines_out:
            print("compared | " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())

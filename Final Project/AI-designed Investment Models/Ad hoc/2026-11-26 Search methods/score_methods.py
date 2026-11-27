#!/usr/bin/env python3
"""Scores the answers of the search methods against the reference reads.

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's order of entry 261). Prints labels and data only.

For each report, item and method one of five outcomes:
- `same value`: the reference read found the item and the method gives the same digits and the same scale (a method's "not stated" counts as units, as the reference's rule is "if the statement says nothing, units"). The sign is not compared here, because the reference gives the sign by meaning ("loss", "used") and the methods by print; `--with-sign` also requires the sign as printed in brackets to agree.
- `other value`: the reference found the item, the method gives something else.
- `no value`: the reference found the item, the method gives nothing.
- `value where the reference has none`: the reference says "not disclosed" or "unclear", the method gives a value.
- `both none`.
`--half development|test|all`: the reports of the sample are in the order of the draw, four per stratum; the first two of each stratum are the development half, the other two the test half.
`--details <method>` lists every item of that method that is not `same value` or `both none`.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["SEARCH_METHODS_DATA"]).resolve() if os.environ.get("SEARCH_METHODS_DATA") else HERE  # the folder that holds the sample, the texts, the reference reads and the spot checks; set for the test on fresh reports (added 2026-11-26)
ITEMS = ["total_assets", "total_liabilities_and_equity", "equity", "physical_assets", "revenue", "interest_or_investment_income", "net_income", "cash_from_operations", "capital_expenditure", "shares"]
OUTCOMES = ["same value", "other value", "no value", "value where the reference has none", "both none"]


def digits(text: str) -> str:
    kept = "".join(ch for ch in text if ch.isdigit() or ch == ".")
    if "." in kept:
        kept = kept.rstrip("0").rstrip(".")
    return kept.lstrip("0") or "0"


def reference() -> dict[tuple[str, str], dict]:
    result = {}
    for path in sorted((DATA / "reference reads").glob("*.tsv")):
        with open(path, encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
        for row in rows:
            if row.get("item") in ITEMS:
                result[(path.stem, row["item"])] = {key: (value or "") for key, value in row.items() if key}  # a line with fewer cells than the header gets empty cells
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", required=True)
    parser.add_argument("--half", default="all", choices=["all", "development", "test"])
    parser.add_argument("--with-sign", action="store_true")
    parser.add_argument("--details", default="")
    arguments = parser.parse_args()
    with open(DATA / "sample of reports.tsv", encoding="utf-8", newline="") as handle:
        sample = list(csv.DictReader(handle, delimiter="\t"))
    seen: Counter = Counter()
    chosen = []
    for row in sample:
        key = (row["length_group"], row["layout_group"])
        seen[key] += 1
        half = "development" if seen[key] <= 2 else "test"
        if arguments.half in ("all", half):
            chosen.append(row["cik"])
    truth = reference()
    answers: dict[tuple[str, str, str], dict] = {}
    with open(arguments.answers, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            answers[(row["cik"], row["method"], row["item"])] = row
    methods = sorted({key[1] for key in answers})
    missing = [(cik, item) for cik in chosen for item in ITEMS if (cik, item) not in truth]
    print(f"reports | {len(chosen)} | items expected | {len(chosen) * len(ITEMS)} | reference lines missing | {len(missing)} | reference found | {sum(truth[(c, i)]['status'] == 'found' for c in chosen for i in ITEMS if (c, i) in truth)}")
    for method in methods:
        tally: Counter = Counter()
        per_item: dict[str, Counter] = {item: Counter() for item in ITEMS}
        whole = 0
        for cik in chosen:
            bad = 0
            for item in ITEMS:
                ref = truth.get((cik, item))
                if ref is None:
                    continue
                answer = answers.get((cik, method, item))
                found = ref["status"] == "found" and ref["number_as_printed"].strip() != ""
                if found and answer:
                    same = digits(answer["number"]) == digits(ref["number_as_printed"]) and (answer["scale"].replace("not stated", "units") == ref["scale"].strip().lower())
                    if same and arguments.with_sign and item != "shares":
                        same = answer["number"].startswith("-") == (ref["sign"].strip() == "negative") or digits(answer["number"]) == "0"
                    outcome = "same value" if same else "other value"
                elif found:
                    outcome = "no value"
                elif answer:
                    outcome = "value where the reference has none"
                else:
                    outcome = "both none"
                tally[outcome] += 1
                per_item[item][outcome] += 1
                bad += outcome in ("other value", "value where the reference has none")
                if arguments.details == method and outcome not in ("same value", "both none"):
                    print(f"detail | {cik} | {item} | {outcome} | method {answer['number'] + ' ' + answer['scale'] + ' row ' + answer['row'] if answer else '-'} | reference {ref['status']} {ref['number_as_printed']} {ref['sign']} {ref['scale']} row {ref['row']} | {ref['note'][:90]}")
            whole += bad == 0
        given = tally["same value"] + tally["other value"] + tally["value where the reference has none"]
        print(f"method | {method} | " + " | ".join(f"{name} {tally[name]}" for name in OUTCOMES) + f" | values given {given} | of them same as the reference {tally['same value']} | reports with no differing value {whole} of {len(chosen)}")
        if not arguments.details:
            print(f"per item | {method} | " + " | ".join(f"{item} {per_item[item]['same value']}/{per_item[item]['other value'] + per_item[item]['value where the reference has none']}/{per_item[item]['no value']}" for item in ITEMS))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Rules for accepting a value without a further look, measured against the reference reads.

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's orders on combining methods and on spot checks). Prints labels and data only.

Each rule takes the value of one base method and accepts it when a condition on the other methods holds; what it does not accept would go to a further look (another method, or a spot check by an agent). Per rule, over the nine statement items of all reports: values accepted, of them the same as the reference, of them differing (other value, or a value where the reference has none); and what is left: items where the reference found a value that the rule does not answer, split into those the base method had right and those it had wrong or lacked.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("score_methods", HERE / "score_methods.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", required=True)
    arguments = parser.parse_args()
    truth = S.reference()
    answers: dict[tuple[str, str], dict[str, tuple[str, str]]] = {}
    with open(arguments.answers, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["item"] != "shares":
                answers.setdefault((row["cik"], row["item"]), {})[row["method"]] = (S.digits(row["number"]), row["scale"].replace("not stated", "units"))
    others = ("first phrase", "boolean proximity", "bm25", "structure", "cluster")
    rules = {
        "patterns, always": lambda a: a.get("patterns"),
        "combined filled, always": lambda a: a.get("combined filled"),
        "combined strict, always": lambda a: a.get("combined strict"),
        "boolean proximity, always": lambda a: a.get("boolean proximity"),
        "patterns, when boolean proximity gives the same": lambda a: a.get("patterns") if a.get("patterns") and a.get("patterns") == a.get("boolean proximity") else None,
        "patterns, when combined strict gives the same": lambda a: a.get("patterns") if a.get("patterns") and a.get("patterns") == a.get("combined strict") else None,
        "patterns, when boolean proximity or combined strict gives the same": lambda a: a.get("patterns") if a.get("patterns") and a.get("patterns") in (a.get("boolean proximity"), a.get("combined strict")) else None,
        "patterns, when bm25 gives the same": lambda a: a.get("patterns") if a.get("patterns") and a.get("patterns") == a.get("bm25") else None,
        "patterns, when at least 2 of the 5 other methods give the same": lambda a: a.get("patterns") if a.get("patterns") and sum(a.get(m) == a.get("patterns") for m in others) >= 2 else None,
        "patterns, when at least 3 of the 5 other methods give the same": lambda a: a.get("patterns") if a.get("patterns") and sum(a.get(m) == a.get("patterns") for m in others) >= 3 else None,
        "patterns, when at least 4 of the 5 other methods give the same": lambda a: a.get("patterns") if a.get("patterns") and sum(a.get(m) == a.get("patterns") for m in others) >= 4 else None,
        "patterns, when no other method gives another value": lambda a: a.get("patterns") if a.get("patterns") and all(a.get(m) in (None, a.get("patterns")) for m in others) else None,
        "patterns, when no other method gives another value and at least 1 gives the same": lambda a: a.get("patterns") if a.get("patterns") and all(a.get(m) in (None, a.get("patterns")) for m in others) and any(a.get(m) == a.get("patterns") for m in others) else None,
    }
    for name, rule in rules.items():
        accepted = same = differ = left_right = left_wrong = 0
        for (cik, item), ref in truth.items():
            if item == "shares":
                continue
            a = answers.get((cik, item), {})
            found = ref["status"] == "found" and ref["number_as_printed"].strip() != ""
            target = (S.digits(ref["number_as_printed"]), ref["scale"].strip().lower()) if found else None
            value = rule(a)
            if value is not None:
                accepted += 1
                same += value == target
                differ += value != target
            elif found:
                base = a.get(name.split(",")[0])
                left_right += base == target
                left_wrong += base != target
        print(f"rule | {name} | accepted {accepted} | same as the reference {same} | differing {differ} | left for a further look {left_right + left_wrong} | of those the base method was right {left_right} | wrong or without a value {left_wrong}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

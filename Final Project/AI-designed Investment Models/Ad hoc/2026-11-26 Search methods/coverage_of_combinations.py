#!/usr/bin/env python3
"""Can the methods cover each other's failures? Measured against the reference reads.

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's order to analyse whether different methods can be combined to cover their documented failure kinds). Prints labels and data only. Changes no table.

Nine statement items (shares left out), only items where the reference read found a value. Per item of a report: which methods give the reference value. Printed: per method how many it has right; the upper bound of ANY way of choosing among the methods (at least one method right); for every failure kind of a base method (read from a table of classify_failures.py) how many of its failures another method has right; pairs (A fails, B right); and selectors that need no reference: a fixed order of methods (first that gives a value), and one method per item. With --print-best the best method per item on these reports is printed so that it can be applied to OTHER reports with --per-item.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("score_methods", HERE / "score_methods.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

METHODS = ("patterns", "first phrase", "boolean proximity", "bm25", "structure", "cluster", "combined strict", "combined filled", "vote")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", required=True)
    parser.add_argument("--failures", required=True, help="table of classify_failures.py for the same answers")
    parser.add_argument("--base", default="patterns")
    parser.add_argument("--per-item", default="", help="item=method;item=method ... chosen on other reports")
    parser.add_argument("--order", action="append", default=[], help="methods separated by > ; first that gives a value is taken; may be given several times")
    arguments = parser.parse_args()
    truth = S.reference()
    answers: dict[tuple[str, str], dict[str, tuple[str, str]]] = {}
    with open(arguments.answers, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["item"] != "shares":
                answers.setdefault((row["cik"], row["item"]), {})[row["method"]] = (S.digits(row["number"]), row["scale"].replace("not stated", "units"))
    kinds: dict[tuple[str, str], str] = {}
    with open(arguments.failures, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["method"] == arguments.base and row["item"] != "shares":
                kinds[(row["cik"], row["item"])] = row["kind_of_outcome"]
    targets = {}
    none_keys = []
    for (cik, item), ref in truth.items():
        if item == "shares":
            continue
        if ref["status"] == "found" and ref["number_as_printed"].strip() != "":
            targets[(cik, item)] = (S.digits(ref["number_as_printed"]), ref["scale"].strip().lower())
        else:
            none_keys.append((cik, item))
    print(f"statement items the reference found | {len(targets)} | items where the reference has none | {len(none_keys)}")
    right = {key: {m for m in METHODS if answers.get(key, {}).get(m) == target} for key, target in targets.items()}
    for method in METHODS:
        print(f"method alone | {method} | right {sum(method in r for r in right.values())}")
    print(f"upper bound | at least one of the six single methods right | {sum(bool(r & set(METHODS[:6])) for r in right.values())}")
    print(f"upper bound | at least one of all nine right | {sum(bool(r) for r in right.values())}")
    print(f"no method right | {sum(not r for r in right.values())}")
    by_kind_total: Counter = Counter()
    by_kind_any: Counter = Counter()
    by_kind_method: Counter = Counter()
    for key in targets:
        if arguments.base in right[key]:
            continue
        kind = kinds.get(key, "not in the failures table")
        by_kind_total[kind] += 1
        others = right[key] - {arguments.base, "combined filled", "vote"}
        by_kind_any[kind] += bool(others)
        for method in others:
            by_kind_method[(kind, method)] += 1
    for kind, total in sorted(by_kind_total.items()):
        detail = " | ".join(f"{m} {by_kind_method[(kind, m)]}" for m in METHODS if by_kind_method[(kind, m)])
        print(f"failures of {arguments.base} | {kind} | {total} | another method right {by_kind_any[kind]} | {detail}")
    for a in METHODS[:7]:
        cells = " | ".join(f"{b} {sum(a not in r and b in r for r in right.values())}" for b in METHODS[:7] if b != a)
        print(f"{a} not right, the other right | {cells}")
    items = sorted({item for _, item in targets})
    best = {}
    for item in items:
        counts = {m: sum(m in right[key] for key in targets if key[1] == item) for m in METHODS[:7]}
        best[item] = max(METHODS[:7], key=lambda m: counts[m])
    print("best single method per item on these reports | " + ";".join(f"{item}={best[item]}" for item in items))

    def score(name, choose):
        same = other = none = extra = 0
        for key, target in targets.items():
            value = choose(key)
            same += value == target
            other += value is not None and value != target
            none += value is None
        for key in none_keys:
            extra += choose(key) is not None
        print(f"selector | {name} | same {same} | other value {other} | no value {none} | value where the reference has none {extra}")

    for text in arguments.order:
        order = [part.strip() for part in text.split(">")]
        score("order " + " > ".join(order), lambda key, order=order: next((answers.get(key, {})[m] for m in order if m in answers.get(key, {})), None))
    if arguments.per_item:
        chosen = dict(part.split("=") for part in arguments.per_item.split(";"))
        score("one method per item, chosen on other reports", lambda key: answers.get(key, {}).get(chosen[key[1]]))
        score("one method per item, chosen on other reports, then patterns", lambda key: answers.get(key, {}).get(chosen[key[1]]) or answers.get(key, {}).get("patterns"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Scores answer tables against the reference reads for a chosen list of reports, and measures agreement between two methods as a rule for accepting a value.

Written by the AI (Claude Fable 5.2) on 2026-11-26. Prints labels and data only. The data folder is taken from SEARCH_METHODS_DATA as in score_methods.py. `--only` names a file with one company number per line (used to keep reports of companies on the test side of the master split out of development). Nine statement items; shares left out. With `--details <method>` every item of that method that is not the same as the reference is listed; with `--agree A B` the rule "accept when A and B give the same number and scale" is scored, and its misses listed.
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
    parser.add_argument("--answers", action="append", required=True)
    parser.add_argument("--only", default="")
    parser.add_argument("--methods", default="patterns,independent reader")
    parser.add_argument("--details", default="")
    parser.add_argument("--agree", nargs=2, default=None)
    arguments = parser.parse_args()
    only = set(Path(arguments.only).read_text(encoding="utf-8").split()) if arguments.only else None
    truth = {key: ref for key, ref in S.reference().items() if key[1] != "shares" and (only is None or key[0] in only)}
    answers: dict[tuple[str, str], dict[str, tuple[str, str, str]]] = {}
    for path in arguments.answers:
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                answers.setdefault((row["cik"], row["item"]), {})[row["method"]] = (S.digits(row["number"]), row["scale"].replace("not stated", "units"), row["row"])
    target = {}
    for key, ref in truth.items():
        found = ref["status"] == "found" and ref["number_as_printed"].strip() != ""
        target[key] = (S.digits(ref["number_as_printed"]), ref["scale"].strip().lower()) if found else None
    print(f"reports | {len({key[0] for key in truth})} | statement items | {len(truth)} | found by the reference | {sum(v is not None for v in target.values())}")
    for method in arguments.methods.split(","):
        same = other = none = extra = 0
        for key, wanted in target.items():
            given = answers.get(key, {}).get(method)
            value = given[:2] if given else None
            if wanted is None:
                extra += value is not None
            elif value is None:
                none += 1
            elif value == wanted:
                same += 1
            else:
                other += 1
            if method == arguments.details and value != wanted and not (wanted is None and value is None):
                ref = truth[key]
                print(f"detail | {key[0]} | {key[1]} | method {given} | reference {ref['status']} {ref['number_as_printed']} {ref['scale']} row {ref.get('row', '')} | {ref.get('note', '')[:110]}")
        print(f"method | {method} | same {same} | other value {other} | no value {none} | value where the reference has none {extra}")
    if arguments.agree:
        a, b = arguments.agree
        accepted = same = 0
        left = 0
        for key, wanted in target.items():
            first, second = answers.get(key, {}).get(a), answers.get(key, {}).get(b)
            if first and second and first[:2] == second[:2]:
                accepted += 1
                same += first[:2] == wanted
                if first[:2] != wanted:
                    ref = truth[key]
                    print(f"accepted miss | {key[0]} | {key[1]} | both {first[:2]} rows {first[2]} and {second[2]} | reference {ref['status']} {ref['number_as_printed']} {ref['scale']} row {ref.get('row', '')} | {ref.get('note', '')[:110]}")
            else:
                left += 1
        print(f"rule | accept when '{a}' and '{b}' give the same | accepted {accepted} | same as the reference {same} | differing {accepted - same} | left open {left}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

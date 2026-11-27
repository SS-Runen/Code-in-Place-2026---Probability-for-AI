#!/usr/bin/env python3
"""How often a value is the same as the reference read, by the number of search methods that agree on it.

Written by the AI (Claude Fable 5.2) on 2026-11-26 (student's order of entry 261). Prints labels and data only.

For each report and item (the number of shares left out: all methods take it from one function, so their agreement says nothing), the value that most methods give is taken (a tie for first place: no value) with the number of methods that give it. Per number of agreeing methods the program counts: values, those equal to the reference (digits and scale; "not stated" counts as units), those that differ, and those where the reference has no value. Halves as in `score_methods.py`.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import os
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["SEARCH_METHODS_DATA"]).resolve() if os.environ.get("SEARCH_METHODS_DATA") else HERE  # the folder that holds the sample, the texts, the reference reads and the spot checks; set for the test on fresh reports (added 2026-11-26)
spec = importlib.util.spec_from_file_location("score_methods", HERE / "score_methods.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


SIX = ("patterns", "first phrase", "boolean proximity", "bm25", "structure", "cluster")  # the six locating methods; the combined ones are built from them and do not vote


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", required=True)
    arguments = parser.parse_args()
    truth = S.reference()
    with open(DATA / "sample of reports.tsv", encoding="utf-8", newline="") as handle:
        sample = list(csv.DictReader(handle, delimiter="\t"))
    seen: Counter = Counter()
    half_of = {}
    for row in sample:
        key = (row["length_group"], row["layout_group"])
        seen[key] += 1
        half_of[row["cik"]] = "development" if seen[key] <= 2 else "test"
    given: dict[tuple[str, str], Counter] = {}
    with open(arguments.answers, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["method"] in SIX and row["item"] != "shares":
                given.setdefault((row["cik"], row["item"]), Counter())[(S.digits(row["number"]), row["scale"].replace("not stated", "units"))] += 1
    methods = 6
    for half in ("development", "test", "all"):
        tally: dict[int, Counter] = {k: Counter() for k in range(0, methods + 1)}
        for cik in half_of:
            if half != "all" and half_of[cik] != half:
                continue
            for item in S.ITEMS[:-1]:
                ref = truth[(cik, item)]
                found = ref["status"] == "found" and ref["number_as_printed"].strip() != ""
                ranked = given.get((cik, item), Counter()).most_common(2)
                if not ranked or (len(ranked) == 2 and ranked[0][1] == ranked[1][1]):
                    tally[0]["reference found, no value" if found else "both none"] += 1
                    continue
                (number, scale), count = ranked[0]
                if not found:
                    tally[count]["reference has none"] += 1
                elif number == S.digits(ref["number_as_printed"]) and scale == ref["scale"].strip().lower():
                    tally[count]["same"] += 1
                else:
                    tally[count]["differs"] += 1
        for k in range(methods, -1, -1):
            if k:
                print(f"{half} | {k} methods agree | values {sum(tally[k].values())} | same as the reference {tally[k]['same']} | differs {tally[k]['differs']} | reference has none {tally[k]['reference has none']}")
            else:
                print(f"{half} | no agreed value | reference found {tally[0]['reference found, no value']} | both none {tally[0]['both none']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

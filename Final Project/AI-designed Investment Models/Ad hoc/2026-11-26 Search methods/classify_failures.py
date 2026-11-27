#!/usr/bin/env python3
"""Sorts every difference between a search method and the reference read into a kind of failure.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order to look for patterns in the failures of the methods (decision record, the entry that quotes "Try to check for patterns in the failures"). Prints labels and data only; `--out` writes one line per report, item and method.

For an item that the reference read found, with the row number it took the number from:
- `same`: same digits and scale.
- `scale`: same digits, another scale (sub-kind: the method found no scale words, or found other ones).
- `column`: the method took its number from the reference's row (or the row before it, where a name and its numbers stand on two rows) but another number of that row.
- `other row, reference row was a candidate`: the patterns saw the reference's row as a row of this item, and the method took another row (a failure of LOCATING; sub-kind by where the method's row stands: before or after the reference's row, and how many rows away).
- `other row, reference row was no candidate`: the patterns did not see the reference's row as this item (a failure of the ROW PATTERNS: a word variant, a total without a name, a number inside a sentence), and the method took another row.
- `no value, reference row was a candidate` / `no value, reference row was no candidate`: likewise, the method gave nothing.
For an item the reference did not find: `value where the reference has none`.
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


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


S = load("score_methods")
M = load("search_methods")


def candidate_rows(cik: str) -> dict[str, dict[int, dict]]:
    """Per item, the candidate rows of a report by their row number in the text file."""
    result: dict[str, dict[int, dict]] = {}
    for kind, rows, first_row in M.documents_of(DATA / "texts" / f"{cik}.txt"):
        for c in M.R.candidates_of(rows, kind, cap=10_000):
            result.setdefault(c["item"], {})[first_row + int(c["position"])] = c
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", required=True)
    parser.add_argument("--out", default="")
    arguments = parser.parse_args()
    truth = S.reference()
    answers: dict[tuple[str, str, str], dict] = {}
    with open(arguments.answers, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            answers[(row["cik"], row["method"], row["item"])] = row
    methods = sorted({key[1] for key in answers} - {"vote"})
    ciks = sorted({key[0] for key in truth}, key=int)
    lines = []
    tally: dict[str, Counter] = {m: Counter() for m in methods}
    for cik in ciks:
        candidates = candidate_rows(cik)
        for item in S.ITEMS[:-1]:
            ref = truth[(cik, item)]
            found = ref["status"] == "found" and ref["number_as_printed"].strip() != ""
            ref_row = int(ref["row"]) if ref.get("row", "").strip().isdigit() else None
            is_candidate = ref_row is not None and any(r in candidates.get(item, {}) for r in (ref_row, ref_row - 1))
            for method in methods:
                answer = answers.get((cik, method, item))
                detail = ""
                if not found:
                    kind = "value where the reference has none" if answer else "both none"
                elif not answer:
                    kind = "no value, reference row was a candidate" if is_candidate else "no value, reference row was no candidate"
                else:
                    same_digits = S.digits(answer["number"]) == S.digits(ref["number_as_printed"])
                    same_scale = answer["scale"].replace("not stated", "units") == ref["scale"].strip().lower()
                    row = int(answer["row"])
                    if same_digits and same_scale:
                        kind = "same"
                    elif same_digits:
                        kind, detail = "scale", f"method {answer['scale']}, reference {ref['scale']}"
                    elif ref_row is not None and row in (ref_row, ref_row - 1):
                        kind, detail = "column", f"method {answer['number']}, reference {ref['number_as_printed']}"
                    else:
                        kind = "other row, reference row was a candidate" if is_candidate else "other row, reference row was no candidate"
                        if ref_row is not None:
                            distance = row - ref_row
                            detail = ("before" if distance < 0 else "after") + " by " + ("under 50" if abs(distance) < 50 else "50 to 499" if abs(distance) < 500 else "500 or more") + " rows"
                tally[method][kind] += 1
                lines.append([cik, item, method, kind, detail, answer["row"] if answer else "", ref.get("row", ""), ref.get("note", "")[:160]])
    kinds = ["same", "scale", "column", "other row, reference row was a candidate", "other row, reference row was no candidate", "no value, reference row was a candidate", "no value, reference row was no candidate", "value where the reference has none", "both none"]
    for method in methods:
        print(f"method | {method} | " + " | ".join(f"{k} {tally[method][k]}" for k in kinds))
    if arguments.out:
        out = Path(arguments.out)
        if out.exists():
            print(f"refused | the file exists; this program replaces nothing | {out.name}")
            return 2
        with open(out, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(["cik", "item", "method", "kind_of_outcome", "detail", "row_of_the_method", "row_of_the_reference", "note_of_the_reference"])
            writer.writerows(lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Puts the accepted values and the answers of the spot checks into one table of answers, in the form `score_methods.py` reads.

Written by the AI (Claude Fable 5.2) on 2026-11-26. Method name in the output: "accepted or spot check". An item the spot check calls "not disclosed" or "unclear" gets no row. A report whose spot check has no answer file is listed, and its open items get no row. Refuses if the output exists.
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["SEARCH_METHODS_DATA"]).resolve() if os.environ.get("SEARCH_METHODS_DATA") else HERE  # the folder that holds the sample, the texts, the reference reads and the spot checks; set for the test on fresh reports (added 2026-11-26)
OUT = DATA / "spot checks" / "answers of accepted values and spot checks.tsv"


def main() -> int:
    if OUT.exists():
        print("refused | the file exists; this program replaces nothing")
        return 2
    rows = []
    with open(DATA / "spot checks" / "accepted values.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            rows.append([row["cik"], "accepted or spot check", row["item"], row["number"], row["scale"], row["year"], row["row"], "accepted"])
    requests = sorted(p.stem for p in (DATA / "spot checks" / "requests").glob("*.md"))
    missing = []
    checked = 0
    for cik in requests:
        path = DATA / "spot checks" / "answers" / f"{cik}.tsv"
        if not path.exists():
            missing.append(cik)
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                row = {key: (value or "") for key, value in row.items() if key}
                if row.get("status") == "found" and row.get("number_as_printed", "").strip():
                    sign = "-" if row.get("sign", "").strip() == "negative" else ""
                    rows.append([cik, "accepted or spot check", row["item"], sign + row["number_as_printed"].replace(",", ""), row.get("scale", "").strip().lower(), row.get("period_end", "")[:4], row.get("row", ""), "spot check"])
                    checked += 1
    with open(OUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "method", "item", "number", "scale", "year", "row", "methods_that_agree"])
        writer.writerows(rows)
    print(f"rows | {len(rows)} | from spot checks | {checked} | requests | {len(requests)} | without an answer file | {len(missing)} | {' '.join(missing)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

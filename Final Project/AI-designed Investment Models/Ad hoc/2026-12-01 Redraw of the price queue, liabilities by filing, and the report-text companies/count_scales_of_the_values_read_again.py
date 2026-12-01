#!/usr/bin/env python3
"""For the values read again that a build of the company tables placed in the long table from report text: where their scale came from, and whether the value and the total assets read again were both chosen inside
the balance sheet that balances. Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 478), to count the values of the build of 15:16 that took the scale of total assets from outside their
balance sheet (the fault fixed for the build of 15:30), and the same for the build in force.
Arguments: the folder of a build of the company tables, and the table of chosen values that the build read. Writes nothing but its output.
Run from the variant folder: python -I -B "<this file>" "<folder of the build>" "<chosen values>"          Output: labels and data only.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

SCALES = ("units", "thousands", "millions", "billions")
NEAR = "near the balance sheet that balances"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage | <folder of the build> <chosen values>")
        return 2
    build, chosen_path = Path(argv[0]), Path(argv[1])
    with open(chosen_path, encoding="utf-8", newline="") as handle:
        chosen: dict[str, dict[str, dict]] = {}
        for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\"):
            chosen.setdefault(row["cik"], {})[row["item"]] = row
    with open(build / "company values from report text.tsv", encoding="utf-8", newline="") as handle:
        placed = [row for row in csv.DictReader(handle, delimiter="\t") if row["source"].startswith("read again on 2026-12-01")]
    counts = Counter()
    for row in placed:
        own = chosen[row["company_number"]][row["item"]]
        assets = chosen[row["company_number"]].get("total_assets", {})
        same = own.get("how_chosen") == NEAR and assets.get("how_chosen") == NEAR
        if row["value_in_units"] == "":
            counts["no level in units"] += 1
        elif own["scale"] in SCALES:
            counts["a level by the scale of its own row"] += 1
        elif same:
            counts["a level by a scale taken from total assets, both chosen inside the balance sheet that balances"] += 1
        else:
            counts["a level by a scale taken from total assets, the two not both chosen inside the balance sheet that balances"] += 1
    print(f"build | {build.name} | values read again placed {len(placed)}")
    for label, count in sorted(counts.items()):
        print(f"values read again | {label} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

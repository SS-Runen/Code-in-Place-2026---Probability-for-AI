#!/usr/bin/env python3
"""The groups of the order of the reading of liabilities from report text (this folder), with the range of the price queue's ranks of the companies that have one. Written by the AI (Claude Opus 5.5) on 2026-12-01
(decision record, entry 478). Reads the order of this folder; writes nothing but its output.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

ORDER = Path(__file__).resolve().parent / "order of the reading of liabilities from report text, 2026-12-01.tsv"


def main() -> int:
    with open(ORDER, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    groups = Counter((row["price_state"], row["values_missing"]) for row in rows)
    for (state, missing), count in sorted(groups.items()):
        print(f"order | {state} | values missing {missing} | companies {count}")
    ranks = sorted(int(row["rank_in_the_price_queue"]) for row in rows if row["rank_in_the_price_queue"])
    print(f"order | companies with a rank in the price queue {len(ranks)} | smallest rank {ranks[0] if ranks else ''} | largest rank {ranks[-1] if ranks else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

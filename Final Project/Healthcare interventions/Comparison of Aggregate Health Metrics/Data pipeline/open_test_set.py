#!/usr/bin/env python3
"""Record the opening of a locked test set.

Opening a test set is the student's decision. The course rule is to open the locked test set
once: a second opening of the same dataset is refused unless --again is given, and it is logged too.

    python -I open_test_set.py --list
    python -I open_test_set.py --dataset oregon_health_insurance --reason "score of the final model"

The only file this script writes is "Data splits/test_set_opening_log.csv" (one line appended).
health_data.load_test() refuses a dataset that has no line in that log.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

SPLITS = Path(__file__).resolve().parent.parent / "Data splits"
LOG = SPLITS / "test_set_opening_log.csv"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dataset")
    ap.add_argument("--reason")
    ap.add_argument("--again", action="store_true")
    a = ap.parse_args()
    built = json.loads((SPLITS / "build_info.json").read_text(encoding="utf-8"))["datasets"]
    with open(LOG, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if a.list or not a.dataset:
        print(f"log entries | {len(rows)}")
        for r in rows:
            print(f"opened | {r['opened_at']} | {r['dataset']} | {r['reason']}")
        for name in built:
            print(f"state | {name} | {'opened' if any(r['dataset'] == name for r in rows) else 'locked'}")
        return 0
    if a.dataset not in built:
        print(f"unknown dataset | {a.dataset} | known: {', '.join(built)}")
        return 2
    if not a.reason or not a.reason.strip():
        print("a reason is required | --reason")
        return 2
    if any(r["dataset"] == a.dataset for r in rows) and not a.again:
        print(f"already opened | {a.dataset} | pass --again to log a further opening")
        return 2
    with open(LOG, "a", encoding="utf-8", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerow([dt.datetime.now().strftime("%Y-%m-%d %H:%M"), a.dataset, a.reason.strip()])
    print(f"opening logged | {a.dataset}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

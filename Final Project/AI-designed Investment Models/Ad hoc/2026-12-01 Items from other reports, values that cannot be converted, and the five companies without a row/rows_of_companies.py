#!/usr/bin/env python3
"""The outcomes and the balance-sheet values that stage 6 gives for named companies, read straight from the SEC's file with `item_values` of `General tools/find_item_values.py` (one-off look; written by the AI, Claude Fable 5.2, on 2026-12-01).

For each company number given: its name, every outcome of stage 6 (corrected or left out), and for every fiscal year end named in an outcome the values of C02, C03, C03_owners, H03 and C12 with their tag, method and note.
It writes nothing and changes no file of the pipeline. Bounds: one company's member in memory at a time.
Run:  python -I -B "<this file>" NUMBER [NUMBER ...]      Output: labels and data only.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TOOLS = PROJECT / "General tools"
MAX_MEMBER_BYTES = 400_000_000


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main(argv: list[str]) -> int:
    items = load("find_item_values")
    totals = items.commitment_totals_of(items.COMMITMENT_TAGS)
    archive = zipfile.ZipFile(items.ARCHIVE)
    for company in argv:
        member = f"CIK{int(company):010d}.json"
        if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
        data = json.loads(archive.read(member))
        rows, set_aside, outcomes = items.item_values(data.get("facts", {}), totals)
        print(f"company {company} | {data.get('entityName', '')} | values {len(rows)} | fiscal year ends with a value {len({row[0] for row in rows})} | values set aside {len(set_aside)} | outcomes {len(outcomes)}")
        for end, outcome, what, evidence, report, instead in outcomes:
            print(f"    outcome | {end} | {outcome} | {what} | {evidence} | report {report} | read instead {instead}")
            for row in rows:
                if row[0] == end and row[1] in ("C02", "C03", "C03_owners", "H03", "C12"):
                    print(f"        value | {row[1]} | {row[2]:.2f} {row[3]} | {row[5]} | {row[6]} | note: {row[9]} | report {row[10]} ({row[8]})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

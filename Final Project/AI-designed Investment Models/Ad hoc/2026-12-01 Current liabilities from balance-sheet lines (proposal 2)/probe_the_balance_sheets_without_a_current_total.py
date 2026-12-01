#!/usr/bin/env python3
"""Probe of 2026-12-01 by the AI (Claude Opus 5.5), first written and run in the scratchpad at 22:18 (the time of that file; saved here at 22:35, unchanged but for this text and the folder of the project) for proposal 2 (decision record, entry 493), before `General tools/current_liabilities_from_balance_sheet_lines.py` was written: (1) the target rows of the company table
and the quarters of their dates filed; (2) in the statement data set of 2026q3 on disk, the balance sheets that show current assets under a standard tag and no total of current liabilities under a standard tag:
whether they show a heading or a line labelled total current liabilities. Reads files on disk only; writes nothing. Run from the variant folder: python -I -B "<this file>" .
"""
import csv
import io
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
STATEMENTS = PROJECT / "Data downloads" / "SEC financial statement data sets" / "2026q3.zip"
CURRENT_ASSETS = {"AssetsCurrent", "CurrentAssets"}
CURRENT_TOTAL = {"LiabilitiesCurrent", "CurrentLiabilities"}
TOTAL_LABEL = re.compile(r"^total current liabilities\b")

states, targets, quarters = Counter(), [], Counter()
with open(TABLE, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        state = row["current_section_tagged_in_the_report"]
        states[(state, row["C17_current_liabilities"] == "")] += 1
        if row["C17_current_liabilities"] == "" and state.startswith("current assets tagged"):
            targets.append(row)
            date = row["date_filed"]
            quarters[f"{date[:4]}q{(int(date[5:7]) - 1) // 3 + 1}" if date else "(no date)"] += 1
for (state, empty), n in sorted(states.items()):
    print(f"table | current section {state or '(empty)'} | C17 empty {empty} | rows {n}")
print(f"targets | rows {len(targets)} | reports {len({r['report'] for r in targets})} | companies {len({r['company_number'] for r in targets})} | quarters {len(quarters)}")
print("targets by quarter | " + " ".join(f"{q}:{n}" for q, n in sorted(quarters.items())))

sheets = defaultdict(list)
with zipfile.ZipFile(STATEMENTS) as archive, archive.open("pre.txt") as handle:
    text = io.TextIOWrapper(handle, encoding="utf-8", errors="replace")
    header = next(text).rstrip("\n").split("\t")
    at = {name: header.index(name) for name in header}
    for line in text:
        cells = line.rstrip("\n").split("\t")
        if len(cells) < len(header) or cells[at["stmt"]] != "BS" or cells[at["inpth"]] != "0":
            continue
        version = cells[at["version"]]
        sheets[(cells[at["adsh"]], cells[at["report"]])].append((int(cells[at["line"]]), cells[at["tag"]], version.split("/")[0] if "/" in version else "own", cells[at["plabel"]]))
print(f"pre | columns {' '.join(header)} | balance sheets {len(sheets)}")
abstract_rows = sum(1 for lines in sheets.values() for _l, tag, _v, _p in lines if tag.endswith("Abstract"))
print(f"pre | balance-sheet lines with a tag ending in Abstract | {abstract_rows}")
kinds, ends, heads = Counter(), Counter(), Counter()
for key, lines in sheets.items():
    lines.sort()
    tags = {tag for _l, tag, v, _p in lines if v != "own"}
    if not (tags & CURRENT_ASSETS) or (tags & CURRENT_TOTAL):
        continue
    heading = next((n for n, (_l, tag, _v, plabel) in enumerate(lines) if tag in ("LiabilitiesCurrentAbstract", "CurrentLiabilitiesAbstract") or re.match(r"^current liabilities\b", plabel.lower())), None)
    total = next((n for n, (_l, tag, v, plabel) in enumerate(lines) if TOTAL_LABEL.match(plabel.lower())), None)
    kinds[("heading of current liabilities" if heading is not None else "no heading", "total line found by label" if total is not None else "no total line")] += 1
    if total is not None:
        kinds[("total line's tag is", lines[total][2] + ":" + ("standard" if lines[total][2] != "own" else "own extension"))] += 1
    if heading is not None and total is None:
        after = lines[heading + 1:]
        first_not = next(((tag, plabel) for _l, tag, _v, plabel in after if tag.endswith("Abstract")), ("(none)", ""))
        ends[first_not[1].lower()[:50]] += 1
    if heading is not None:
        heads[lines[heading][3].lower()[:40]] += 1
for kind, n in sorted(kinds.items()):
    print(f"current assets under a standard tag, no standard total of current liabilities | {' | '.join(kind)} | {n}")
for label, n in ends.most_common(10):
    print(f"no total line: the next heading after the current-liabilities heading | {label} | {n}")
for label, n in heads.most_common(6):
    print(f"heading label | {label} | {n}")

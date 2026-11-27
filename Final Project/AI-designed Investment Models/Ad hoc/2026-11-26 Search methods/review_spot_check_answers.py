#!/usr/bin/env python3
"""Reads every agent answer file of the spot checks and checks each answer against observable objects on disk: the report text the agent read and the request the programs wrote. Read-only; writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-11-26 at the student's order to take stock of the spot checks and look for error patterns. Prints labels and data only (explanations live in the decision record).

Data folder: the environment variable SEARCH_METHODS_DATA (as for `check_spot_check_answers.py`), holding `texts/`, `spot checks/answers/` and `spot checks/requests/`.

Checks per answer line (pure functions below):
- R1 status mix per item (found / not disclosed / unclear);
- R2 for `found`: the number as printed (digits only) stands in the text at the row given (exact, the row itself; within 3 rows counts separately as "near");
- R3 for `found`: the value equals at least one program pick of the request (digits, ignoring sign and scale);
- R4 within one file: total_assets equals total_liabilities_and_equity when both are found with the same scale;
- R5 within one file: all balance sheet items share one period_end, all flow items share one period_end;
- R6 period_end after 2025-12-31 (the window of entry 308);
- R7 scale `units` while a program (the independent reader) found thousands or millions for the same item.
`--plant-error`: one found number is changed in memory to digits that do not stand in its row, to show that R2 can fail.
`--list <check>`: prints the lines that fail one check (R2, R3, R4, R5, R6, R7).
"""
from __future__ import annotations

import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

BALANCE = {"total_assets", "total_liabilities_and_equity", "equity", "physical_assets"}


def digits(text: str) -> str:
    """Pure: the digits of a printed number, without leading zeros (\"0\" stays \"0\")."""
    only = re.sub(r"[^0-9]", "", text or "")
    return only.lstrip("0") or ("0" if only else "")


def answers_of(text: str) -> list[dict]:
    """Pure: the answer lines of one answer file as dicts by column name."""
    lines = [line for line in text.split("\n") if line.strip()]
    if not lines:
        return []
    header = lines[0].split("\t")
    return [dict(zip(header, line.split("\t"))) for line in lines[1:]]


def picks_of(request_text: str) -> dict[str, list[tuple[str, str, str]]]:
    """Pure: per item, the programs' picks as (program, digits of the number, scale words)."""
    picks: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    item = None
    for line in request_text.split("\n"):
        if line.startswith("## "):
            item = line[3:].strip()
        elif item and line.startswith("- ") and ":" in line:
            program, rest = line[2:].split(":", 1)
            cells = [cell.strip() for cell in rest.split("|")]
            if cells and cells[0] != "-":
                picks[item].append((program.strip(), digits(cells[0]), cells[1] if len(cells) > 1 else ""))
    return picks


def row_text(rows: dict[int, str], row: str) -> str:
    try:
        return rows.get(int(row), "")
    except ValueError:
        return ""


def number_in_row(number: str, text: str) -> bool:
    """Pure: the digits of the number stand in the row's text as one printed number."""
    wanted = digits(number)
    if not wanted:
        return False
    return any(digits(found) == wanted for found in re.findall(r"\d[\d,]*(?:\.\d+)?", text))


def main() -> int:
    data = Path(os.environ["SEARCH_METHODS_DATA"])
    plant = "--plant-error" in sys.argv
    listing = sys.argv[sys.argv.index("--list") + 1] if "--list" in sys.argv else None
    status_mix: dict[str, Counter] = defaultdict(Counter)
    fails: dict[str, list[str]] = defaultdict(list)
    counts = Counter()
    planted = False
    for path in sorted((data / "spot checks" / "answers").glob("*.tsv")):
        company = path.stem
        lines = answers_of(path.read_text(encoding="utf-8"))
        request = (data / "spot checks" / "requests" / f"{company}.md").read_text(encoding="utf-8")
        picks = picks_of(request)
        rows = {}
        with open(data / "texts" / f"{company}.txt", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                number, _, text = line.rstrip("\n").partition("\t")
                if number.isdigit():
                    rows[int(number)] = text
        found = {}
        for answer in lines:
            item, status = answer.get("item", ""), answer.get("status", "")
            status_mix[item][status] += 1
            if status != "found":
                continue
            counts["found"] += 1
            number = answer.get("number_as_printed", "")
            if plant and not planted:
                number, planted = "987654321", True
            found[item] = answer
            text = row_text(rows, answer.get("row", ""))
            if number_in_row(number, text):
                counts["R2 in row"] += 1
            else:
                near = any(number_in_row(number, row_text(rows, str(int(answer["row"]) + shift))) for shift in (-3, -2, -1, 1, 2, 3)) if answer.get("row", "").isdigit() else False
                counts["R2 near row" if near else "R2 not in row"] += 1
                if not near:
                    fails["R2"].append(f"{company} | {item} | {number} | row {answer.get('row')} | {text[:90]}")
            item_picks = picks.get(item, [])
            if any(pick == digits(number) for _, pick, _ in item_picks):
                counts["R3 equals a pick"] += 1
            else:
                counts["R3 differs from every pick"] += 1
                fails["R3"].append(f"{company} | {item} | {number} | picks {sorted({p for _, p, _ in item_picks}) or '-'} | {answer.get('note', '')[:90]}")
            reader = [scale for program, _, scale in item_picks if program == "independent reader"]
            if answer.get("scale") == "units" and any(word in ("thousands", "millions") for word in reader):
                counts["R7 units against reader's scale"] += 1
                fails["R7"].append(f"{company} | {item} | {number} | reader scale {reader}")
            if (answer.get("period_end") or "") > "2025-12-31":
                counts["R6 after 2025"] += 1
                fails["R6"].append(f"{company} | {item} | {answer.get('period_end')}")
        a, b = found.get("total_assets"), found.get("total_liabilities_and_equity")
        if a and b and a.get("scale") == b.get("scale"):
            counts["R4 pairs"] += 1
            if digits(a["number_as_printed"]) != digits(b["number_as_printed"]):
                counts["R4 pairs not equal"] += 1
                fails["R4"].append(f"{company} | {a['number_as_printed']} vs {b['number_as_printed']}")
        for group, members in (("balance", [v for k, v in found.items() if k in BALANCE]), ("flow", [v for k, v in found.items() if k not in BALANCE])):
            ends = {v.get("period_end") for v in members}
            if len(ends) > 1:
                counts[f"R5 files with mixed {group} dates"] += 1
                fails["R5"].append(f"{company} | {group} | {sorted(ends)}")
        counts["files"] += 1
    print("files | " + str(counts["files"]))
    for item, mix in sorted(status_mix.items()):
        print(f"R1 | {item} | " + " | ".join(f"{s} {n}" for s, n in sorted(mix.items())))
    for key in ("found", "R2 in row", "R2 near row", "R2 not in row", "R3 equals a pick", "R3 differs from every pick", "R4 pairs", "R4 pairs not equal", "R5 files with mixed balance dates", "R5 files with mixed flow dates", "R6 after 2025", "R7 units against reader's scale"):
        print(f"{key} | {counts[key]}")
    if listing:
        for line in fails.get(listing, []):
            print(f"{listing} | {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

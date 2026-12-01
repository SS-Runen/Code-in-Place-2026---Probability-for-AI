#!/usr/bin/env python3
"""Looks up every number of section 10 of the note of this folder in the saved output that the note names. Written by the AI (Claude Fable 5.2) on 2026-12-01 (decision record, entry 465); the same check as that of the note of 2026-11-30, for the note of this folder.

Each row of the table of section 10 names a value, a file of this folder by the beginning of its name, and a text. The check passes for a row if exactly one file of this folder begins with that name, and one of its lines
holds the text and holds the value as a number of its own (not as a part of a longer number; thousands separators are not used in the outputs, except in one line of one output, which this check does not use). It also looks for each value in the note's sections 0 to 9, written with
thousands separators, and counts the rows whose value is not used there (such a row is allowed: it is printed, not failed).
`--plant-error` changes the value of the third row inside this check, to show that the check can fail.
Run from the variant folder:  python -I -B "<this file>"        Output: one labelled line per row. Exit code 1 if a row fails."""
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
NOTE = FOLDER / "note (written by the AI, 2026-12-01).md"


def main() -> int:
    text = NOTE.read_text(encoding="utf-8")
    body, _heading, table = text.partition("## 10. The numbers and where each was printed")
    rows = []
    for line in table.splitlines():
        if line.startswith("| ") and not line.startswith("| Number") and not line.startswith("|---"):
            cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            rows.append(cells)
    if "--plant-error" in sys.argv and len(rows) > 2:
        rows[2][1] = str(int(rows[2][1]) + 1)
    failed = unused = 0
    for what, value, name, wanted in rows:
        files = [path for path in FOLDER.iterdir() if path.name.startswith(name) and path.suffix == ".txt"]
        found = False
        if len(files) == 1:
            pattern = re.compile(r"(?<![\d.])" + re.escape(value) + r"(?![\d]|\.\d)")
            found = any(wanted in line and pattern.search(line) for line in files[0].read_text(encoding="utf-8").splitlines())
        shown = f"{int(value):,}" if value.isdigit() else value
        in_the_text = shown in body
        unused += not in_the_text
        failed += not found
        print(f"{'pass' if found else 'FAIL'} | {what} | {value} | file {'found' if len(files) == 1 else f'{len(files)} files begin with this name'}: {name} | used in sections 0 to 9 as {shown}: {'yes' if in_the_text else 'no'}")
    print(f"rows | {len(rows)} | failed | {failed} | values not used in sections 0 to 9 | {unused}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

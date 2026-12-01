#!/usr/bin/env python3
"""Looks up every number of the last section of the note on the answers of 21.02 in this folder in the saved output that the note names. Written by Claude Opus 5.5 on 2026-12-01 at 21:24 (decision record, entry 491) as a copy of
`check_note_numbers_of_17.24.py` beside it, with only the note's name and the heading of its last section changed; that check was itself a copy of the check of the folder
`Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/` (entry 478) and the same check as `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/check_rulings_note_numbers.py`.

Each row of the table of the last section names a value, a file of this folder by the beginning of its name, and a text. The check passes for a row if exactly one file of this folder (a .txt) begins with that name,
and one of its lines holds the text and holds the value as a number of its own (not as a part of a longer number; the outputs use no thousands separators). It also looks for each value in the note's
other sections, written with thousands separators, and counts the rows whose value is not used there (such a row is allowed: it is printed, not failed).
`--plant-error` changes the value of the third row inside this check, to show that the check can fail.
Run from the variant folder:  python -I -B "<this file>"        Output: one labelled line per row. Exit code 1 if a row fails."""
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
NOTE = FOLDER / "note on the answers of 21.02 (written by the AI, 2026-12-01).md"
HEADING = "## 9. The numbers and where each was printed"


def main() -> int:
    text = NOTE.read_text(encoding="utf-8")
    body, _heading, table = text.partition(HEADING)
    rows = []
    for line in table.splitlines():
        if line.startswith("| ") and not line.startswith("| Number") and not line.startswith("|---"):
            cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            rows.append(cells)
    if "--plant-error" in sys.argv and len(rows) > 2:
        rows[2][1] = str(int(rows[2][1]) + 1) if rows[2][1].isdigit() else rows[2][1] + "0"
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
        print(f"{'pass' if found else 'FAIL'} | {what} | {value} | file {'found' if len(files) == 1 else f'{len(files)} files begin with this name'}: {name} | used in the other sections as {shown}: {'yes' if in_the_text else 'no'}")
    print(f"rows | {len(rows)} | failed | {failed} | values not used in the other sections | {unused}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Takes out of `File index.md` the rows whose path is one of the 53 set-aside folders moved into the trash on 2026-12-02 (decision record, entries 515 and 516), or a file inside one.
Labels and data only.

Written by the AI (Claude Opus 5.5) on 2026-12-02. The folders are read from the table beside this program that was written before the move
(`files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv`). A row is a line that begins with "| `";
its path is the text between the first two backticks. Without `--write` it only prints the rows it would take out. With `--write` it first writes those rows,
word for word, into `rows of File index.md taken out with the 53 folders moved to the trash (output of remove_the_index_rows_of_the_moved_folders.py).md` beside this
program (refused if that file exists), then writes `File index.md` without them; every other line stays as it is.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parents[1]
INDEX = VARIANT / "File index.md"
TABLE = HERE / "files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv"
KEPT_ROWS = HERE / "rows of File index.md taken out with the 53 folders moved to the trash (output of remove_the_index_rows_of_the_moved_folders.py).md"


def path_of_row(line: str) -> str | None:
    if not line.startswith("| `"):
        return None
    end = line.find("`", 3)
    return line[3:end] if end > 3 else None


def main(arguments: list[str]) -> int:
    with open(TABLE, encoding="utf-8", newline="") as handle:
        moved = sorted({row["folder"] for row in csv.DictReader(handle, delimiter="\t")})
    lines = INDEX.read_text(encoding="utf-8").split("\n")
    taken, kept = [], []
    for number, line in enumerate(lines, 1):
        path = path_of_row(line)
        if path and any(path.rstrip("/") == folder or path.startswith(folder + "/") for folder in moved):
            taken.append((number, line))
        else:
            kept.append(line)
    print(f"folders moved | {len(moved)} | rows of File index.md | taken out {len(taken)} | lines kept {len(kept)}")
    for number, line in taken:
        print(f"row | line {number} | {path_of_row(line)[:200]}")
    if "--write" not in arguments:
        print("dry run | nothing was written; pass --write to take the rows out")
        return 0
    if KEPT_ROWS.exists():
        print(f"refused | the file exists | {KEPT_ROWS.relative_to(VARIANT)}")
        return 2
    with open(KEPT_ROWS, "x", encoding="utf-8") as handle:
        handle.write("# Rows of `File index.md` taken out with the 53 folders moved to the trash\n\n"
                     "Written by `Ad hoc/2026-12-02 Set-aside folders that no program names/remove_the_index_rows_of_the_moved_folders.py` on 2026-12-02 (decision record, entries 515 and 516). "
                     "Each row as it stood in `File index.md` before it was taken out, with its line number there. The folders it names were moved into the user's trash; "
                     "their files, bytes and SHA-256 are in `Ad hoc/2026-12-02 Set-aside folders that no program names/files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv`.\n\n")
        for number, line in taken:
            handle.write(f"line {number}:\n\n{line}\n\n")
    INDEX.write_text("\n".join(kept), encoding="utf-8")
    print(f"written | {KEPT_ROWS.relative_to(VARIANT)} | rows {len(taken)}")
    print(f"written | File index.md | lines {len(kept)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

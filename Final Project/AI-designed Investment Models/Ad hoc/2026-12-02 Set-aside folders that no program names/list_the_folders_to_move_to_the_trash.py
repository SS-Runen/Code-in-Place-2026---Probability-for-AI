#!/usr/bin/env python3
"""The 53 folders set aside under `Processed data/` on which nothing relies, by the note beside this program: the list, and a table of every file in them with its size and SHA-256.
It moves and deletes nothing; the move into the trash is a separate command, typed with the folders' paths written out.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for the student's order of 12:38:12 ("Delete files that are known to be unnecessary."; decision record, entries 515 and 516).
The folders: those of `Ad hoc/2026-12-02 Set-aside folders that no program names/find_what_relies_on_the_set_aside_folders.py` (set aside, at depth 1 or 2, named by no program
outside this folder), less those of its groups G1 to G3 (named there by the start of their names). The table is written beside this program, refused if it exists:
`files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv`, columns folder, file (path inside the folder), bytes, sha256.
Printed: the number of folders and files and their bytes, one line per folder, and the absolute path of each folder (for the command of the move).
`--plant-error`: the first folder of the list is taken as named by a program, so that the count is 52 and the run stops with code 1 before it writes the table.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parents[1]
TABLE = HERE / "files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv"
EXPECTED = 53


def load_search():
    spec = importlib.util.spec_from_file_location("search_of_the_set_aside_folders", HERE / "find_what_relies_on_the_set_aside_folders.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(arguments: list[str]) -> int:
    search = load_search()
    programs = [path.read_text(encoding="utf-8", errors="replace") for path in VARIANT.rglob("*.py")
                if not ({"Processed data", "Data downloads"} & set(path.relative_to(VARIANT).parts)) and HERE not in path.parents]
    starts = {start for _label, group in search.GROUPS for start in group}
    not_named = [folder for folder in search.set_aside_folders() if not any(folder.name in text for text in programs)]
    if "--plant-error" in arguments and not_named:
        not_named = not_named[1:]
    kept = [folder for folder in not_named if any(folder.name.startswith(start) for start in starts)]
    to_move = [folder for folder in not_named if folder not in kept]
    print(f"set-aside folders named by no program | {len(not_named)} | of groups G1 to G3, kept | {len(kept)} | to move | {len(to_move)}")
    if len(to_move) != EXPECTED or len(kept) != 5:
        print(f"stopped | the note counts {EXPECTED} folders to move and 5 kept; the table is not written")
        return 1
    if TABLE.exists():
        print(f"refused | the table exists | {TABLE.relative_to(VARIANT)}")
        return 2
    rows, total = [], 0
    for folder in to_move:
        files = sorted(path for path in folder.rglob("*") if path.is_file())
        size = sum(path.stat().st_size for path in files)
        total += size
        rows += [[str(folder.relative_to(VARIANT)), str(path.relative_to(folder)), path.stat().st_size, sha256_of(path)] for path in files]
        print(f"folder | {folder.relative_to(VARIANT / 'Processed data')} | files {len(files)} | bytes {size}")
    with open(TABLE, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["folder", "file", "bytes", "sha256"])
        writer.writerows(rows)
    print(f"total | folders {len(to_move)} | files {len(rows)} | bytes {total} | MB {total / 1048576:.1f}")
    print(f"written | {TABLE.relative_to(VARIANT)} | rows {len(rows)}")
    for folder in kept:
        print(f"kept | {folder.relative_to(VARIANT / 'Processed data')}")
    for folder in to_move:
        print(f"path | {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

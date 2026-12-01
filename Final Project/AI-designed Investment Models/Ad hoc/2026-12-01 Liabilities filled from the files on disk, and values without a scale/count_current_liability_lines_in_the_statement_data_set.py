#!/usr/bin/env python3
"""Counts, in the SEC's financial statement data set on disk (`Data downloads/SEC financial statement data sets/2026q3.zip`, filings of the third quarter of 2026), the balance-sheet lines whose label says
"total current liabilities", by whether their tag is a standard one (us-gaap or ifrs-full) or one the company made itself. It measures how often a total of current liabilities stands under a company's own tag,
which the SEC's file of tagged facts (companyfacts.zip, standard tags only) cannot hold: option C of the note on the answers of 14.16.

Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 480); the same count was first printed by a command typed in the session, not saved. Reads the archive as a stream, one line at a time; sends no request.
Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
ARCHIVE = PROJECT / "Data downloads" / "SEC financial statement data sets" / "2026q3.zip"
LABEL = re.compile(r"total\s+current\s+liabilities", re.I)


def main() -> int:
    standard = custom = 0
    with zipfile.ZipFile(ARCHIVE) as archive, archive.open("pre.txt") as handle:
        text = io.TextIOWrapper(handle, encoding="utf-8", errors="replace")
        header = next(text).rstrip("\n").split("\t")
        statement, version, label = header.index("stmt"), header.index("version"), header.index("plabel")
        for line in text:
            cells = line.rstrip("\n").split("\t")
            if len(cells) <= label or cells[statement] != "BS" or not LABEL.search(cells[label]):
                continue
            if cells[version].startswith(("us-gaap", "ifrs")):
                standard += 1
            else:
                custom += 1
    print(f"statement data set | {ARCHIVE.name} | balance-sheet lines labelled total current liabilities | standard tag {standard} | a company's own tag {custom} | in all {standard + custom}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

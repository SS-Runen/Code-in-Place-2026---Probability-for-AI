#!/usr/bin/env python3
"""Counts for the note on the answers of 22.15 (decision record, entries 493 and 494): the target rows of `General tools/current_liabilities_from_balance_sheet_lines.py` (its targets.tsv), and the SEC's statement files that
it fetched through the download gate on 2026-12-01 (the rows of `Data downloads/Download manifest.md` that name it), with their bytes and whether each is on disk. Written by the AI (Claude Opus 5.5) on 2026-12-01.
Reads files on disk only; writes nothing. Run from the variant folder: python -I -B "<this file>"          Output: labels and data only.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TARGETS = PROJECT / "Processed data" / "Current liabilities from balance-sheet lines" / "targets.tsv"
MANIFEST = PROJECT / "Data downloads" / "Download manifest.md"
FILES = PROJECT / "Data downloads" / "SEC financial statement data sets"
WHO = "current_liabilities_from_balance_sheet_lines.py"


def main() -> int:
    with open(TARGETS, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    quarters = Counter(row["quarter"] for row in rows)
    print(f"targets | rows {len(rows)} | of them with current liabilities in the company table {sum(1 for row in rows if row['C17_current_liabilities'])} | "
          f"of them without {sum(1 for row in rows if not row['C17_current_liabilities'])} | reports {len({row['report'] for row in rows})} | companies {len({row['company_number'] for row in rows})} | quarters {len(quarters)}")
    print(f"targets | quarters after 2026q3 (no statement file published yet) | {' '.join(sorted(q for q in quarters if q > '2026q3'))} | rows {sum(n for q, n in quarters.items() if q > '2026q3')}")
    fetched, size = [], 0
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if WHO in line and "SEC financial statement data sets/" in line:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            fetched.append(cells[1].strip("`"))
            size += int(cells[2].replace(",", ""))
    on_disk = sum(1 for name in fetched if (PROJECT / "Data downloads" / name).is_file())
    print(f"statement files fetched by {WHO} | {len(fetched)} | bytes {size} | on disk now {on_disk}")
    print(f"statement files in Data downloads/SEC financial statement data sets/ | {sum(1 for path in FILES.glob('*.zip'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

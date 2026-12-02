#!/usr/bin/env python3
"""The raw files behind the tables in force, and what a person with a clone of the repository would need to fetch them again.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's question of entry 500 (whether a clone can reproduce everything on this computer). It reads the download records
(`Data downloads/Download manifest.md`, `Data downloads/Deleted files.tsv`), the records and tables in force, and the files on disk; it writes nothing and sends no request.
It prints labels and counts only.

What it counts (the classes are the AI's judgement, by source; a judgement, not a test, of how a source behaves after the day of the fetch):
  ARCHIVAL  a file that the source does not change after it is published: a filing in the SEC's archive, a quarterly statement data set, the full index of a quarter that has ended.
            Fetched again from the same address, it should give the same bytes; the SHA-256 in the manifest tells whether it does.
  CHANGING  a file whose content the source keeps changing: the SEC's bulk file of tagged facts (rebuilt every night), its lists of companies and symbols, its frames and concepts,
            the price providers' files (data up to the day of the fetch; adjusted prices change after each later dividend or split), the economy sources (new periods and revisions).
            Fetched again, it gives other bytes, and the tables built from it can differ.
  Each manifest row is a file the download gate accepted; a row whose file is listed in the table of deleted files was deleted after its use (for most filings: after their text
  was written or their values read).
Run from the variant folder:
  python -I -B "Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/trace_the_raw_inputs.py"
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
DOWNLOADS = VARIANT / "Data downloads"
MANIFEST = DOWNLOADS / "Download manifest.md"
DELETED = DOWNLOADS / "Deleted files.tsv"
PRICE_FILES = VARIANT / "Processed data" / "Tables of measures" / "price files by company and symbol.tsv"
ECONOMY_RECORD = VARIANT / "Processed data" / "Economy series" / "record.json"
CLASS_OF_SOURCE = {
    "SEC filings": "ARCHIVAL", "SEC financial statement data sets": "ARCHIVAL", "SEC notes data sets": "ARCHIVAL", "SEC full index": "ARCHIVAL (the quarter in progress: CHANGING)",
    "SEC company facts": "CHANGING", "SEC company lists": "CHANGING", "SEC frames": "CHANGING", "SEC company concepts": "CHANGING",
    "Tiingo": "CHANGING", "Alpha Vantage": "CHANGING",
}
NEEDS = {
    "SEC": "the SEC contact as User-Agent; at most 10 requests a second (the SEC's page); the gate keeps 3 seconds or more between fetches",
    "Tiingo": "a key of one's own as a header; free plan: 500 different symbols a month, 50 requests an hour, 1,000 a day",
    "Alpha Vantage": "a key of one's own in the address; free plan as the project kept it: 25 requests a day",
    "economy sources": "no key; some sources refuse scripts (FRED, the IMF's DataMapper, the OECD's site were read in the browser), but every file in force was fetched by program through the gate",
}


def manifest_rows() -> list[dict]:
    rows = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| #") or line.startswith("|---"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if len(cells) >= 11 and cells[0].isdigit():
            rows.append({"file": cells[1].strip("`"), "bytes": int(cells[2].replace(",", "") or 0), "source": cells[3], "address": cells[4], "who": cells[8], "when": cells[9], "sha256": cells[10].strip("`")})
    return rows


def main() -> int:
    rows = manifest_rows()
    deleted = {row["folder_and_file"] for row in csv.DictReader(open(DELETED, encoding="utf-8"), delimiter="\t")}
    on_disk = {str(path.relative_to(DOWNLOADS)) for path in DOWNLOADS.rglob("*") if path.is_file() and path.parent != DOWNLOADS and "_incoming" not in path.parts}
    names_by_source = {}
    bytes_by_source = Counter()
    for row in rows:
        names_by_source.setdefault(row["source"], set()).add(row["file"])
        bytes_by_source[row["source"]] += row["bytes"]
    names = {row["file"] for row in rows}
    not_by_the_ai = Counter(row["who"] for row in rows if not row["who"].startswith("AI"))
    print(f"manifest | rows {len(rows)} | different file names {len(names)} | every address begins with http {all(row['address'].startswith('http') for row in rows)} | first {min(row['when'] for row in rows)} | last {max(row['when'] for row in rows)}")
    print("manifest | rows whose fetch is not marked as the AI's | " + (" | ".join(f"{who} {count}" for who, count in not_by_the_ai.most_common()) or "none"))
    print(f"manifest | file names on disk now {len(names & on_disk)} | deleted and not on disk {len((names & deleted) - on_disk)} | neither (moved or replaced) {len(names - on_disk - deleted)} | files on disk without a manifest row {len(on_disk - names)}: " + "; ".join(sorted(on_disk - names))[:300])
    for source, source_names in sorted(names_by_source.items(), key=lambda item: -len(item[1])):
        kind = CLASS_OF_SOURCE.get(source, "CHANGING" if source not in ("Checks against the sources", "Papers", "filings.xbrl.org") else "other")
        print(f"source | {source} | {kind} | file names fetched {len(source_names)} | on disk now {len(source_names & on_disk)} | deleted and not on disk {len((source_names & deleted) - on_disk)} | megabytes fetched {bytes_by_source[source] / 1e6:.0f}")
    classes = Counter()
    for source, source_names in names_by_source.items():
        classes[CLASS_OF_SOURCE.get(source, "CHANGING").split(" ")[0]] += len(source_names & on_disk)
    print("on disk | file names by class | " + " | ".join(f"{key} {value}" for key, value in sorted(classes.items())))

    price_files = list(csv.DictReader(open(PRICE_FILES, encoding="utf-8"), delimiter="\t"))
    used_price_files = {f"{row['provider']}/{row['file']}" for row in price_files}
    rows_by_file = {row["file"]: row for row in rows}
    print(f"tables in force | price files named in the table of pairs {len(used_price_files)} | with a manifest row {sum(name in rows_by_file for name in used_price_files)} | by provider " + " | ".join(f"{key} {value}" for key, value in Counter(name.split('/')[0] for name in used_price_files).items())
          + f" | fetched from {min(rows_by_file[name]['when'] for name in used_price_files if name in rows_by_file)} to {max(rows_by_file[name]['when'] for name in used_price_files if name in rows_by_file)}")
    economy = json.loads(ECONOMY_RECORD.read_text(encoding="utf-8"))
    raw = economy.get("raw_files_read", {})
    print(f"tables in force | raw files of the economy store {len(raw)} | with a manifest row {sum(name in rows_by_file for name in raw)} | by source " + " | ".join(f"{key} {value}" for key, value in Counter(rows_by_file[name]['source'] if name in rows_by_file else 'no manifest row' for name in raw).most_common()))
    for name in ("SEC company facts/companyfacts.zip",):
        row = rows_by_file.get(name)
        print(f"tables in force | {name} | fetched {row['when'] if row else 'no manifest row'} | read by stages 4, 5, 6 and 6b")
    for key, text in NEEDS.items():
        print(f"to fetch again | {key} | {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

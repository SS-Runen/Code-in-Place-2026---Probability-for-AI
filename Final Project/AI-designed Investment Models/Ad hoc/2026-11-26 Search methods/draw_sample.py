#!/usr/bin/env python3
"""Draws the test documents for the comparison of search methods: a random sample within strata of textual traits.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order of entry 261 ("Pick stratified randomly sampled documents based on textual characteristics (text length, distance of target words from balance sheets, separation by page or word count between phrases you know are targets, etc.)").

Population: the 2,013 reports of `Processed data/Values from report text/reports read.tsv` (second run), without the 25 companies of the two earlier samples (the reader was corrected on 10 of them and judged on 15).

Traits, all taken from tables on disk (no report is fetched here):
- length: the size of the report in bytes, cut into three groups of equal count (short, middle, long);
- layout: "no balancing pair" when the pattern reader found no row of total assets followed within 150 rows by a row of total liabilities and equity with the same number; else the distance in rows between the row of total assets and the picked row of cash from operations of the same report, cut at its median into "statements close together" and "statements far apart" (a report with a balancing pair and no pick of cash from operations counts as far apart).
Strata: 3 lengths x 3 layouts = 9. From each stratum --per-stratum reports are taken: the reports of the stratum ordered by SHA-256 of SEED + "|" + company number, the first ones. No random generator and no clock is used, so the draw can be repeated.

Output: a table with one row per sampled report and the traits; prints the size of every stratum. Refuses if the output exists.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
FOLDER = PROJECT / "Processed data" / "Values from report text"
OUT = Path(__file__).resolve().parent / "sample of reports.tsv"
SEED = "test documents for search methods 2026-11-26"
NEAR = "near the balance sheet that balances"
EARLIER = [FOLDER / "companies of the sample of 10.tsv", PROJECT / "Ad hoc" / "2026-11-26 Sample of values from text" / "judgements of the fresh sample of 15.tsv"]
EARLIER_15 = ["788206", "931069", "1317362", "1491831", "1348909", "1050776", "1505947", "1093661", "710752", "1219097", "1072019", "1015789", "1257499", "1410637", "1410690"]  # the fresh sample of 15 (entry 258); not all of them stand in the table of judgements


def table(path: Path, quoting=csv.QUOTE_MINIMAL) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=quoting))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-stratum", type=int, default=4)
    parser.add_argument("--seed", default=SEED, help="text of the key; another text gives another draw")
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--also-skip", default="", help="a table with a column cik whose companies are left out too (the first draw, for a test on fresh reports)")
    arguments = parser.parse_args()
    out = Path(arguments.out)
    if out.exists():
        print(f"refused | the file exists; this program replaces nothing | {out.name}")
        return 2
    left_out = set(EARLIER_15)
    if arguments.also_skip:
        left_out.update(row["cik"] for row in table(Path(arguments.also_skip)))
    for path in EARLIER:
        left_out.update(row["cik"] for row in table(path))
    reports = {row["cik"]: row for row in table(FOLDER / "reports read.tsv") if row["outcome"] == "read" and row["cik"] not in left_out}
    picks: dict[str, dict[str, dict]] = {}
    for row in table(FOLDER / "chosen values.tsv", csv.QUOTE_NONE):
        picks.setdefault(row["cik"], {})[row["item"]] = row
    positions: dict[tuple[str, str], int] = {}
    wanted = {(cik, item, picks[cik][item]["row"][:120]) for cik in picks for item in ("total_assets", "cash_from_operations") if item in picks[cik]}
    for row in table(FOLDER / "candidate rows.tsv", csv.QUOTE_NONE):
        if (row["cik"], row["item"], row["row"][:120]) in wanted and (row["cik"], row["item"]) not in positions:
            positions[(row["cik"], row["item"])] = int(row["position"])
    sizes = sorted(int(row["bytes"]) for row in reports.values())
    cut_1, cut_2 = sizes[len(sizes) // 3], sizes[2 * len(sizes) // 3]
    distances = {}
    for cik in reports:
        if picks.get(cik, {}).get("total_assets", {}).get("how_chosen") == NEAR:
            a, c = positions.get((cik, "total_assets")), positions.get((cik, "cash_from_operations"))
            distances[cik] = abs(c - a) if a is not None and c is not None else 10**9
    finite = sorted(d for d in distances.values() if d < 10**9)
    median = finite[len(finite) // 2]
    strata: dict[tuple[str, str], list[str]] = {}
    traits = {}
    for cik, row in reports.items():
        size = int(row["bytes"])
        length = "short" if size < cut_1 else "middle" if size < cut_2 else "long"
        layout = "no balancing pair" if cik not in distances else "statements close together" if distances[cik] <= median else "statements far apart"
        strata.setdefault((length, layout), []).append(cik)
        traits[cik] = (length, layout, size, "" if cik not in distances or distances[cik] == 10**9 else distances[cik])
    print(f"population | {len(reports)} | cuts of the size in bytes | {cut_1} | {cut_2} | median distance in rows | {median}")
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["cik", "name", "form", "date_filed", "address", "length_group", "layout_group", "bytes", "rows_between_total_assets_and_cash_from_operations", "reports_in_the_stratum"])
        for key in sorted(strata):
            members = sorted(strata[key], key=lambda cik: hashlib.sha256(f"{arguments.seed}|{cik}".encode()).hexdigest())
            print(f"stratum | {key[0]} | {key[1]} | reports | {len(members)} | taken | {min(len(members), arguments.per_stratum)}")
            for cik in members[:arguments.per_stratum]:
                row = reports[cik]
                writer.writerow([cik, row["name"], row["form"], row["date_filed"], row["address"], traits[cik][0], traits[cik][1], traits[cik][2], traits[cik][3], len(members)])
    return 0


if __name__ == "__main__":
    sys.exit(main())

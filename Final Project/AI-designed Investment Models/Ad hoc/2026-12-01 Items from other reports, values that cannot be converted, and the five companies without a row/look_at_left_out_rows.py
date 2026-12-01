#!/usr/bin/env python3
"""What every filing of a company states for the day of a fiscal year end that stage 6 left out (one-off look; written by the AI, Claude Fable 5.2, on 2026-12-01).

Reads `Processed data/Company item values/fiscal years corrected or left out.tsv` (the rows whose outcome begins "left out") and, for each company and day, prints from the SEC's file of tagged facts
(`Data downloads/SEC company facts/companyfacts.zip`, one member per company, never unpacked) every fact at that day of the balance-sheet tags named in TAGS, in every filing of any form: value, unit, form, date filed, report number.
It changes no file of the pipeline. Bounds: one company's member in memory at a time (at most MAX_MEMBER_BYTES); at most MAX_ROWS rows of the outcomes table.
Run:  python -I -B "<this file>" [--company N ...]      Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
OUTCOMES = PROJECT / "Processed data" / "Company item values" / "fiscal years corrected or left out.tsv"
MAX_MEMBER_BYTES = 400_000_000
MAX_ROWS = 100_000
TAGS = ("Assets", "LiabilitiesAndStockholdersEquity", "EquityAndLiabilities", "Liabilities", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity", "Equity", "MinorityInterest",
        "AssetsNet", "NetAssets", "PartnersCapital", "MembersEquity", "PropertyPlantAndEquipmentNet", "PropertyPlantAndEquipment", "LiabilitiesCurrent", "AssetsCurrent")


def facts_at(facts: dict, day: str) -> list[tuple]:
    """(tag, value, unit, form, date filed, report number) for every fact of TAGS at one day (a fact without a first day), in the order of TAGS, then date filed. Pure."""
    found = []
    for position, tag in enumerate(TAGS):
        for taxonomy in sorted(facts):
            for unit, rows in facts[taxonomy].get(tag, {}).get("units", {}).items():
                for row in rows:
                    if row.get("end") == day and "start" not in row:
                        found.append((position, row.get("filed", ""), tag, row.get("val"), unit, row.get("form", ""), row.get("accn", "")))
    return [(tag, value, unit, form, filed, report) for _position, filed, tag, value, unit, form, report in sorted(found, key=lambda item: (item[0], item[1], item[6]))]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--company", action="append", default=[], help="only these company numbers; without it every company with a fiscal year end left out")
    parser.add_argument("--outcomes", default=str(OUTCOMES), help="another table of fiscal years corrected or left out than the one in force (a kept one)")
    arguments = parser.parse_args(argv)
    with open(arguments.outcomes, encoding="utf-8", newline="") as handle:
        rows = [row for number, row in enumerate(csv.DictReader(handle, delimiter="\t")) if number < MAX_ROWS and row["outcome"].startswith("left out") and (not arguments.company or row["company_number"] in arguments.company)]
    archive = zipfile.ZipFile(ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    print(f"left out | fiscal year ends {len(rows)} | companies {len({row['company_number'] for row in rows})}")
    for company in sorted({row["company_number"] for row in rows}, key=int):
        member = members[company]
        if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
        data = json.loads(archive.read(member))
        for row in (row for row in rows if row["company_number"] == company):
            print(f"company {company} | {data.get('entityName', '')} | fiscal year end {row['fiscal_year_end']} | {row['contradictions']} | {row['values_that_contradict_each_other']} | report {row['report_with_the_contradiction']}")
            for tag, value, unit, form, filed, report in facts_at(data.get("facts", {}), row["fiscal_year_end"]):
                print(f"    fact | {tag} | {value} {unit} | {form} | filed {filed} | report {report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

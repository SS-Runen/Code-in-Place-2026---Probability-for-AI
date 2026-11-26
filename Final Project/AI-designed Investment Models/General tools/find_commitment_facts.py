#!/usr/bin/env python3
"""List every tag of the SEC's file of all tagged company facts, and pull out the facts whose tag may name a commitment.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's orders of 21:31 and 21:32 (decision record,
entries 205 and 206): off-balance-sheet disclosures (purchase, spending, lease and other commitments, guarantees) must
be found. This script is the part that works on tagged facts; the part that works on the text of reports is
"search_filing_text_for_commitments.py".

Why a catalogue. Companies tag the same kind of commitment with different tags (entry 203), so a short list of tags
from memory misses most of them. This script therefore writes down every tag that any company of the list uses in an
annual report, with the tag's own label and description as the SEC's file gives them and the number of companies that
use it. The choice of which tags count as commitments is then made from that table and kept as a table of its own
("Processed data/Commitments/commitment tags.tsv", made by reading, not by this script).

What is pulled out in the same pass. For tags whose NAME holds one of the word parts in BROAD (a wide net on purpose),
every fact from an annual report (form 10-K, 20-F, 40-F and amendments) of a company of the list; where one tag, start
and end date has several facts, the one filed first. These go to "candidate facts.tsv.gz".

Input: "Data downloads/SEC company facts/companyfacts.zip", read as a stream, one company at a time; nothing is
unpacked. Outputs under "Processed data/Commitments". Nothing is replaced unless --overwrite is passed.

Run:  python -I -B find_commitment_facts.py [--overwrite] [--limit N]
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
COMPANY_LIST = PROJECT / "Processed data" / "Company list" / "companies.tsv"
OUT_FOLDER = PROJECT / "Processed data" / "Commitments"
ANNUAL_FORMS = ("10-K", "10-K/A", "10-KT", "10-K405", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT/A")
MAX_MEMBER_BYTES = 400_000_000
BROAD = re.compile(r"Commitment|Obligation|Guarantee|Unrecorded|NotYetCommenced|PaymentsDue|PaymentDue|LetterOfCredit|LettersOfCredit|Surety|Unfunded|Unused|"
                   r"LossContingenc|OffBalance|MaximumExposure|Indemnif|TakeOrPay|MinimumPayments|FutureMinimum|Contingent|Contingenc|Undrawn|ToBePaid|Backlog|"
                   r"RemainingPerformance|ToBeReceived|GainContingenc|MinimumLeasePayments|Milestone|Unsatisfied|Pledged|Collateral|Litigation|Penalt|Termination|Covenant|RepurchaseAgreement|StandbyLetters")


def candidate_facts(tag_body: dict) -> dict[tuple[str, str, str], tuple[str, str, str]]:
    """Return {(start or '', end, unit): (value, date filed, form)} for annual-report facts of one tag; per key the fact filed first. Pure."""
    found: dict[tuple[str, str, str], tuple[str, str, str]] = {}
    for unit, rows in tag_body.get("units", {}).items():
        for row in rows:
            if row.get("form") not in ANNUAL_FORMS or "end" not in row or row.get("val") is None:
                continue
            key = (row.get("start", ""), row["end"], unit)
            previous = found.get(key)
            if previous is None or row.get("filed", "9999") < previous[1]:
                found[key] = (str(row["val"]), row.get("filed", ""), row["form"])
    return found


def uses_in_annual_reports(tag_body: dict) -> bool:
    return any(row.get("form") in ANNUAL_FORMS for rows in tag_body.get("units", {}).values() for row in rows)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overwrite", action="store_true", help="replace existing output tables; only the person running the script decides this")
    parser.add_argument("--limit", type=int, default=0, help="read at most this many companies (for a trial); 0 = all")
    arguments = parser.parse_args()
    catalogue_file = OUT_FOLDER / "tag catalogue.tsv"
    facts_file = OUT_FOLDER / "candidate facts.tsv.gz"
    if (catalogue_file.exists() or facts_file.exists()) and not arguments.overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return 2
    with open(COMPANY_LIST, newline="", encoding="utf-8") as handle:
        companies = sorted((row["company_number"] for row in csv.DictReader(handle, delimiter="\t")), key=int)
    archive = zipfile.ZipFile(ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    OUT_FOLDER.mkdir(parents=True, exist_ok=True)
    catalogue: dict[tuple[str, str], list] = {}
    read = 0
    fact_rows = 0
    with gzip.open(facts_file, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "taxonomy", "tag", "period_start", "period_end", "unit", "value", "date_filed", "form"])
        for company in companies:
            member = members.get(company)
            if member is None:
                continue
            if arguments.limit and read >= arguments.limit:
                break
            read += 1
            if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
                raise ValueError(f"{member} is larger than the limit")
            facts = json.loads(archive.read(member)).get("facts", {})
            for taxonomy, tags in facts.items():
                if taxonomy == "dei":
                    continue
                for tag, body in tags.items():
                    if not uses_in_annual_reports(body):
                        continue
                    entry = catalogue.get((taxonomy, tag))
                    if entry is None:
                        entry = catalogue[(taxonomy, tag)] = [0, (body.get("label") or "").replace("\t", " ").replace("\n", " "), (body.get("description") or "").replace("\t", " ").replace("\n", " ")]
                    entry[0] += 1
                    if BROAD.search(tag):
                        for (start, end, unit), (value, filed, form) in sorted(candidate_facts(body).items()):
                            writer.writerow([company, taxonomy, tag, start, end, unit, value, filed, form])
                            fact_rows += 1
    with open(catalogue_file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["taxonomy", "tag", "companies_using_it_in_annual_reports", "in_the_wide_net", "label", "description"])
        for (taxonomy, tag), (count, label, description) in sorted(catalogue.items(), key=lambda item: (-item[1][0], item[0])):
            writer.writerow([taxonomy, tag, count, "yes" if BROAD.search(tag) else "no", label, description])
    record = {"what": "catalogue of tags used in annual reports, and facts of tags in the wide net; see the script's text", "companies_read": read, "tags": len(catalogue),
              "tags_in_the_wide_net": sum(1 for (_taxonomy, tag) in catalogue if BROAD.search(tag)), "candidate_fact_rows": fact_rows,
              "inputs": [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for path in (ARCHIVE, COMPANY_LIST)],
              "code_sha256": sha256_of(Path(__file__)), "written": dt.datetime.now().isoformat(timespec="seconds")}
    with open(OUT_FOLDER / "record.json", "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    print(f"companies read | {read} | tags | {record['tags']} | tags in the wide net | {record['tags_in_the_wide_net']} | candidate fact rows | {fact_rows}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

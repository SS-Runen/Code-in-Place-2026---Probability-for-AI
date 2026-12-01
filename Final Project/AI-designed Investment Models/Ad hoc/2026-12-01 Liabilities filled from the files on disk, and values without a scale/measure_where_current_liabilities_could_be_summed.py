#!/usr/bin/env python3
"""Where a measure of current liabilities summed from their tagged line items could be built from the files on disk, and how close such a sum comes to a tagged total (proposal 2 of the AI's note on the
orders of 17.24, section 8; the student's question of 2026-12-01 at 21:02:33, decision record, entry 490: "What is the applicability across jurisdictions, filings, filings on disk, and company of that measure?").

Written by the AI (Claude Opus 5.5) on 2026-12-01. Builds no measure, writes nothing, sends no request. Counts only.
  1. The tags of current line items. In the SEC's financial statement data set of the third quarter of 2026 on disk (`Data downloads/SEC financial statement data sets/2026q3.zip`, table pre: the lines of each
     statement as presented), a balance sheet (stmt BS, not parenthetical) that shows total assets (us-gaap Assets or ifrs-full Assets) and after it a total of current liabilities (us-gaap LiabilitiesCurrent
     or ifrs-full CurrentLiabilities) presents its current line items between the two. The tags of standard taxonomies (us-gaap, ifrs-full) found there in at least MIN_BALANCE_SHEETS balance sheets, less
     abstract headings, are the list of current line items. Tags of a filer's own extension are not in the SEC's file of tagged facts, so they are left out.
  2. The rows. The company table in force (`Processed data/Tables of measures/company measures by fiscal year.tsv`), each with its report, fiscal year end, currency, home economy, industry division and
     the current section that its report tags (column current_section_tagged_in_the_report).
  3. The facts. The SEC's file of tagged facts (`Data downloads/SEC company facts/companyfacts.zip`), read one company at a time: for a row, the facts of its own report, at its fiscal year end (a balance-sheet
     date, no start), in its currency, under the tags of the list; and the form of that report.
  4. Counts. For the rows without current liabilities: by the current section tagged, whether the report tags at least one current line item at the row's date; for those rows, by taxonomy, home economy,
     form and industry division. For the rows with a tagged total of current liabilities (C17 read, not calculated): the sum of the line items tagged at the same date against the total; a sum can miss items
     (tags of the filer's own, items not tagged) or count an item twice (a line and its parts, both tagged), and the comparison shows how often each happens.
Bounds: the presentation table is read line by line and only balance-sheet lines are kept (a few hundred thousand short tuples); the tagged facts are read one company at a time and freed. Output: labels and data only.
Run from the variant folder: python -I -B "<this file>"
"""
from __future__ import annotations

import csv
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
STATEMENTS = PROJECT / "Data downloads" / "SEC financial statement data sets" / "2026q3.zip"
FACTS = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
MIN_BALANCE_SHEETS = 5
TOTAL_ASSETS = {("us-gaap", "Assets"), ("ifrs", "Assets")}
TOTAL_CURRENT = {("us-gaap", "LiabilitiesCurrent"), ("ifrs", "CurrentLiabilities")}
TAXONOMY_OF_VERSION = {"us-gaap": "us-gaap", "ifrs": "ifrs-full"}
CLOSE = 0.01     # a sum within one percent of the total counts as equal to it
FAR = 0.10       # a sum more than ten percent below the total misses much


def taxonomy_of(version: str) -> str:
    """'us-gaap' or 'ifrs' for a version of a standard taxonomy (for example 'us-gaap/2026'), else '' (an extension of the filer, whose version is its accession number). Pure."""
    head = version.split("/", 1)[0]
    return head if head in TAXONOMY_OF_VERSION else ""


def line_item_tags() -> tuple[Counter, int, int]:
    """(Counter of (taxonomy of the file of facts, tag) over balance sheets, balance sheets read, balance sheets with total assets and then a total of current liabilities) from the presentation table."""
    sheets: dict[tuple[str, str], list[tuple[int, str, str]]] = defaultdict(list)
    with zipfile.ZipFile(STATEMENTS) as archive, archive.open("pre.txt") as handle:
        text = io.TextIOWrapper(handle, encoding="utf-8", errors="replace")
        header = next(text).rstrip("\n").split("\t")
        at = {name: header.index(name) for name in ("adsh", "report", "line", "stmt", "inpth", "tag", "version")}
        for line in text:
            cells = line.rstrip("\n").split("\t")
            if len(cells) < len(header) or cells[at["stmt"]] != "BS" or cells[at["inpth"]] != "0":
                continue
            sheets[(cells[at["adsh"]], cells[at["report"]])].append((int(cells[at["line"]]), taxonomy_of(cells[at["version"]]), cells[at["tag"]]))
    counts, usable = Counter(), 0
    for lines in sheets.values():
        lines.sort()
        keys = [(taxonomy, tag) for _line, taxonomy, tag in lines]
        assets = next((n for n, key in enumerate(keys) if key in TOTAL_ASSETS), None)
        current = next((n for n, key in enumerate(keys) if key in TOTAL_CURRENT), None)
        if assets is None or current is None or current <= assets:
            continue
        usable += 1
        for taxonomy, tag in set(keys[assets + 1:current]):
            if taxonomy and not tag.endswith("Abstract") and (taxonomy, tag) not in TOTAL_CURRENT:
                counts[(TAXONOMY_OF_VERSION[taxonomy], tag)] += 1
    return counts, len(sheets), usable


def main() -> int:
    counts, read, usable = line_item_tags()
    items = {key for key, n in counts.items() if n >= MIN_BALANCE_SHEETS}
    print(f"tag list | balance sheets in the statement data set of 2026q3 | {read} | with total assets and then a total of current liabilities | {usable} | "
          f"tags of current line items in at least {MIN_BALANCE_SHEETS} of them | {len(items)} | us-gaap {sum(1 for t, _ in items if t == 'us-gaap')} | ifrs-full {sum(1 for t, _ in items if t == 'ifrs-full')}")
    for (taxonomy, tag), n in counts.most_common(12):
        print(f"tag list | most used | {taxonomy}:{tag} | balance sheets {n}")
    totals = {("us-gaap", "LiabilitiesCurrent"), ("ifrs-full", "CurrentLiabilities")}
    rows_by_company: dict[str, list[dict]] = defaultdict(list)
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            rows_by_company[row["company_number"]].append({name: row[name] for name in ("fiscal_year_end", "report", "currency", "home_economy", "industry_division", "current_section_tagged_in_the_report",
                                                                                        "C17_current_liabilities", "values_calculated", "values_read_from_report_text")})
    without, with_items, by = Counter(), Counter(), defaultdict(Counter)
    companies_without, companies_with_items = defaultdict(set), defaultdict(set)
    check = Counter()
    with zipfile.ZipFile(FACTS) as archive:
        names = {name.removeprefix("CIK").removesuffix(".json").lstrip("0"): name for name in archive.namelist() if name.endswith(".json")}
        for company, rows in rows_by_company.items():
            facts_by_key: dict[tuple[str, str, str], dict[tuple[str, str], float]] = defaultdict(dict)   # (report, date, unit) -> {(taxonomy, tag): value}
            form_of: dict[str, str] = {}
            if company in names:
                facts = json.loads(archive.read(names[company])).get("facts", {})
                for taxonomy in ("us-gaap", "ifrs-full"):
                    for tag, concept in facts.get(taxonomy, {}).items():
                        if (taxonomy, tag) not in items and (taxonomy, tag) not in totals:
                            continue
                        for unit, found in concept.get("units", {}).items():
                            for fact in found:
                                if "start" in fact or "accn" not in fact or "end" not in fact:
                                    continue
                                facts_by_key[(fact["accn"], fact["end"], unit)].setdefault((taxonomy, tag), fact["val"])
                                form_of.setdefault(fact["accn"], fact.get("form", ""))
                del facts
            for row in rows:
                found = facts_by_key.get((row["report"], row["fiscal_year_end"], row["currency"]), {})
                parts = {key: value for key, value in found.items() if key in items}
                state = row["current_section_tagged_in_the_report"] or "(no report of stage 6 named)"
                if row["C17_current_liabilities"] == "":
                    without[state] += 1
                    companies_without[state].add(company)
                    if parts:
                        with_items[state] += 1
                        companies_with_items[state].add(company)
                        for label, value in (("taxonomy of the items", "+".join(sorted({t for t, _ in parts}))), ("home economy", "United States" if row["home_economy"] == "US" else "other"),
                                             ("form of the report", form_of.get(row["report"], "") or "(none)"), ("industry division", row["industry_division"] or "(none)")):
                            by[(state, label)][value] += 1
                elif "C17" not in row["values_calculated"].split() and "C17" not in row["values_read_from_report_text"].split():   # a total read from the report's tags, not calculated, not placed from text
                    total = next((value for key, value in found.items() if key in totals), None)
                    if total is None:
                        check["rows with a read total of current liabilities whose report gives no total at the row's date in the file of facts"] += 1
                        continue
                    check["rows with a read total of current liabilities"] += 1
                    if not parts:
                        check["of them without any current line item tagged"] += 1
                        continue
                    share = sum(parts.values()) / total if total else None
                    check["of them with current line items tagged"] += 1
                    check["of these: the sum within one percent of the total" if share is not None and abs(share - 1) <= CLOSE else
                          "of these: the sum more than one percent above the total (an item counted twice, or more)" if share is not None and share > 1 + CLOSE else
                          "of these: the sum one to ten percent below the total" if share is not None and share >= 1 - FAR else
                          "of these: the sum more than ten percent below the total, or the total zero"] += 1
    for state in sorted(without):
        print(f"rows without current liabilities | {state} | rows {without[state]} | companies {len(companies_without[state])} | rows whose report tags a current line item at the row's date {with_items[state]} | "
              f"their companies {len(companies_with_items[state])}")
    for (state, label), values in sorted(by.items()):
        for value, n in values.most_common(8):
            print(f"rows without current liabilities, with a current line item | {state} | {label} | {value} | {n}")
    for label in ("rows with a read total of current liabilities", "rows with a read total of current liabilities whose report gives no total at the row's date in the file of facts",
                  "of them without any current line item tagged", "of them with current line items tagged", "of these: the sum within one percent of the total",
                  "of these: the sum one to ten percent below the total", "of these: the sum more than ten percent below the total, or the total zero",
                  "of these: the sum more than one percent above the total (an item counted twice, or more)"):
        print(f"test on the rows with a total | {label} | {check[label]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

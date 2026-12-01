#!/usr/bin/env python3
"""What each way of reading an item that the row's annual report lacks would give, counted in one pass over the covered companies (one-off count; written by the AI, Claude Fable 5.2, on 2026-12-01).

For every covered company it calls `item_values` of `General tools/find_item_values.py` four times on the company's tagged facts and adds up what comes back:
  "none"                                       no item is read from another filing (the rule until 2026-12-01)
  "agreeing reports, without the period test"  another annual report that states the same main values; a value of a year is taken whatever its first day (only this count runs it)
  "agreeing reports"                           the same, and a value of a year must cover a period of the row
  "agreeing reports, then other filings"       after the annual reports, the company's filings of every other form
The correction of an equity above total assets from the balance sheet of the same report is part of `item_values` and so of all four.
Printed: for each way the values, fiscal year ends and companies with a value, the values read from another filing (by item, and by the form of that filing), the outcomes (corrected, left out), the values set aside
in another unit than the row's currency with their companies; and for the values read from another filing, how many come from a filing of another family of forms or of another taxonomy than the row's report.
It writes nothing and changes no file of the pipeline. Bounds: one company's member in memory at a time (at most MAX_MEMBER_BYTES); counters only.
Run:  python -I -B "<this file>" [--limit N]      Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TOOLS = PROJECT / "General tools"
MAX_MEMBER_BYTES = 400_000_000


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ITEMS = load("find_item_values")
WAYS = (("none", "none", True), ("agreeing reports, without the period test", "agreeing reports", False), ("agreeing reports", "agreeing reports", True),
        ("agreeing reports, then other filings", "agreeing reports, then other filings", True))


def family_of(form: str) -> str:
    """The family of a form: the form without the marks of an amendment (/A) and of a transition period (T after 10-K). Pure."""
    return form.replace("/A", "").replace("10-KT", "10-K").strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--limit", type=int, default=0, help="read at most this many covered companies (for a trial); 0 = all")
    arguments = parser.parse_args(argv)
    started = time.time()
    with open(ITEMS.COVERAGE, encoding="utf-8", newline="") as handle:
        covered = sorted((row["company_number"] for row in csv.DictReader(handle, delimiter="\t") if row["covered"] == "yes"), key=int)
    totals = ITEMS.commitment_totals_of(ITEMS.COMMITMENT_TAGS)
    archive = zipfile.ZipFile(ITEMS.ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    counts = {way: Counter() for way, _fallback, _period in WAYS}
    by_item = {way: Counter() for way, _fallback, _period in WAYS}
    by_form, other_family, other_taxonomy, set_aside_items = Counter(), Counter(), Counter(), Counter()
    read = 0
    for company in covered:
        if arguments.limit and read >= arguments.limit:
            break
        read += 1
        member = members.get(company)
        if member is None:
            continue
        if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
        facts = json.loads(archive.read(member)).get("facts", {})
        for way, fallback, same_period in WAYS:
            rows, set_aside, outcomes = ITEMS.item_values(facts, totals, fallback, same_period)
            tally = counts[way]
            tally["values"] += len(rows)
            tally["fiscal year ends with a value"] += len({row[0] for row in rows})
            tally["companies with a value"] += bool(rows)
            from_annual = [row for row in rows if ITEMS.FALLBACK_NOTE in row[9]]
            from_other = [row for row in rows if ITEMS.FALLBACK_NOTE_OTHER_FORM in row[9]]
            tally["values read from another annual report"] += len(from_annual)
            tally["values read from a filing of another form"] += len(from_other)
            tally["fiscal year ends with a value read from another filing"] += len({row[0] for row in from_annual + from_other})
            tally["companies with a value read from another filing"] += bool(from_annual or from_other)
            for outcome in outcomes:
                tally["outcome | " + outcome[1]] += 1
            tally["companies with a fiscal year end left out"] += any(outcome[1] == ITEMS.LEFT_OUT_ROW for outcome in outcomes)
            in_a_currency = [row for row in set_aside if ITEMS.is_currency(row[3])]
            tally["values set aside in another currency than the row's"] += len(in_a_currency)
            tally["companies with such a value"] += bool(in_a_currency)
            tally["values set aside in a unit that is no currency"] += len(set_aside) - len(in_a_currency)
            tally["companies with such a value "] += len(set_aside) > len(in_a_currency)
            for row in from_annual + from_other:
                by_item[way][row[1].split(":")[0]] += 1
            if way == WAYS[-1][0]:
                report_of_the_row = {}
                for row in rows:
                    if ITEMS.FALLBACK_NOTE not in row[9] and ITEMS.FALLBACK_NOTE_OTHER_FORM not in row[9] and row[1] != "C10_cover_page_count":
                        report_of_the_row.setdefault(row[0], (row[8], row[4]))
                for row in from_annual + from_other:
                    by_form[("annual report" if row in from_annual else "other form") + " | " + row[8]] += 1
                    form, taxonomy = report_of_the_row.get(row[0], ("", ""))
                    other_family[f"the row's report {family_of(form)} | the value's filing {family_of(row[8])}"] += family_of(form) != family_of(row[8]) and row in from_annual
                    other_taxonomy[f"the row's report {taxonomy} | the value's filing {row[4]}"] += taxonomy != row[4]
                for row in in_a_currency:
                    set_aside_items[row[1].split(":")[0]] += 1
    print(f"read | covered companies {len(covered)} | read {read} | seconds {time.time() - started:.0f}")
    for way, _fallback, _period in WAYS:
        for label, count in sorted(counts[way].items()):
            print(f"count | {way} | {label} | {count}")
    for way, _fallback, _period in WAYS[1:]:
        for item, count in sorted(by_item[way].items(), key=lambda pair: (-pair[1], pair[0])):
            print(f"read from another filing, by item | {way} | {item} | {count}")
    for label, count in sorted(by_form.items(), key=lambda pair: (-pair[1], pair[0])):
        print(f"read from another filing, by its form | {WAYS[-1][0]} | {label} | {count}")
    for label, count in sorted(other_family.items(), key=lambda pair: (-pair[1], pair[0])):
        if count:
            print(f"read from an annual report of another family of forms than the row's | {label} | {count}")
    print(f"read from an annual report of another family of forms than the row's | all | {sum(other_family.values())}")
    for label, count in sorted(other_taxonomy.items(), key=lambda pair: (-pair[1], pair[0])):
        if count:
            print(f"read from a filing whose value stands in another taxonomy than the row's first value | {label} | {count}")
    print(f"read from a filing whose value stands in another taxonomy than the row's first value | all | {sum(other_taxonomy.values())}")
    for item, count in sorted(set_aside_items.items(), key=lambda pair: (-pair[1], pair[0])):
        print(f"set aside in another currency, by item | {WAYS[-1][0]} | {item} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

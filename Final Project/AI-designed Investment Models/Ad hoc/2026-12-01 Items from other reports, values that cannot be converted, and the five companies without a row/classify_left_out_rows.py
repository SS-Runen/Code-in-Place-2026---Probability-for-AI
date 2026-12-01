#!/usr/bin/env python3
"""Whether the files on disk hold what is needed to correct a fiscal year end that stage 6 left out (one-off count; written by the AI, Claude Fable 5.2, on 2026-12-01).

For each row of `Processed data/Company item values/fiscal years corrected or left out.tsv` whose outcome begins "left out", it reads the company's member of the SEC's file of tagged facts and prints, for the report with the contradiction:
total assets (A), total liabilities (L), the total of liabilities and equity (T), every equity tag of stage 6's list for C03 with its value, and physical assets, net; then one class:
  "another equity tag of the same report equals A - L"      the report's own balance sheet names the equity that fits its assets and liabilities, under another tag than the one stage 6 reads first
  "the equity read is -(A - L): its sign is wrong"            the tagged equity has the size of A - L and the other sign
  "no total liabilities in the report"                        A - L cannot be worked out from the report
  "none of these"                                             the tags of the report do not say which value is wrong
and whether another filing of the company, of any form, states for the same day an equity (by stage 6's order of tags) that is not above A.
It imports the lists of tags of `General tools/find_item_values.py` and changes no file of the pipeline. Bounds: one member in memory at a time; at most MAX_ROWS rows of the outcomes table.
Run:  python -I -B "<this file>" [--outcomes "<a kept table of fiscal years corrected or left out>"]      Output: labels and data only.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TOOLS = PROJECT / "General tools"
ARCHIVE = PROJECT / "Data downloads" / "SEC company facts" / "companyfacts.zip"
OUTCOMES = PROJECT / "Processed data" / "Company item values" / "fiscal years corrected or left out.tsv"
MAX_MEMBER_BYTES = 400_000_000
MAX_ROWS = 100_000


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ITEMS = load("find_item_values")
SPEC = {item: [tag for _method, tag in sources] for item, _what, _kind, _unit, sources in ITEMS.SPEC}
TOLERANCE = ITEMS.MONEY_TOLERANCE


def at_day(facts: dict, tag: str, day: str) -> list[tuple]:
    """(value, unit, form, date filed, report number) of every fact of a tag at one day (a fact without a first day), in the order of the company's file. Pure."""
    return [(float(row["val"]), unit, row.get("form", ""), row.get("filed", ""), row.get("accn", "")) for _taxonomy, unit, row in ITEMS.rows_of(facts, tag)
            if row.get("end") == day and "start" not in row and isinstance(row.get("val"), (int, float)) and not isinstance(row.get("val"), bool)]


def first_of(facts: dict, tags, day: str, report: str, unit: str | None) -> tuple | None:
    """(value, unit, tag) of the first tag of a list with a fact at the day in one report (and one unit, if given). Pure."""
    for tag in tags:
        for value, fact_unit, _form, _filed, fact_report in at_day(facts, tag, day):
            if fact_report == report and (unit is None or fact_unit == unit):
                return value, fact_unit, tag
    return None


def main() -> int:
    outcomes = Path(sys.argv[sys.argv.index("--outcomes") + 1]) if "--outcomes" in sys.argv else OUTCOMES   # another table of fiscal years corrected or left out than the one in force (a kept one)
    with open(outcomes, encoding="utf-8", newline="") as handle:
        rows = [row for number, row in enumerate(csv.DictReader(handle, delimiter="\t")) if number < MAX_ROWS and row["outcome"].startswith("left out")]
    archive = zipfile.ZipFile(ARCHIVE)
    members = {name[3:13].lstrip("0"): name for name in archive.namelist() if name.startswith("CIK") and name.endswith(".json")}
    classes, other_filing_counts, kinds = Counter(), Counter(), Counter()
    print(f"left out | fiscal year ends {len(rows)} | companies {len({row['company_number'] for row in rows})} | table read: {outcomes.parent.name[:60]}")
    for company in sorted({row["company_number"] for row in rows}, key=int):
        member = members[company]
        if archive.getinfo(member).file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"{member} is larger than MAX_MEMBER_BYTES")
        data = json.loads(archive.read(member))
        facts = data.get("facts", {})
        for row in (row for row in rows if row["company_number"] == company):
            day, report = row["fiscal_year_end"], row["report_with_the_contradiction"]
            kinds[row["contradictions"]] += 1
            assets = first_of(facts, SPEC["C02"], day, report, None)
            unit = assets[1] if assets else None
            liabilities = first_of(facts, SPEC["H03"], day, report, unit)
            equity = first_of(facts, SPEC["C03"], day, report, unit)
            physical = first_of(facts, SPEC["C12"], day, report, unit)
            candidates = [(tag, value) for tag in SPEC["C03"] + ["MinorityInterest"] for value, fact_unit, _form, _filed, fact_report in at_day(facts, tag, day) if fact_report == report and fact_unit == unit]
            by_identity = assets[0] - liabilities[0] if assets and liabilities else None
            if "equity above total assets" not in row["contradictions"]:
                verdict = "not a contradiction of equity"
            elif by_identity is None:
                verdict = "no total liabilities in the report"
            elif any(abs(value - by_identity) <= TOLERANCE and tag != "MinorityInterest" and (equity is None or tag != equity[2]) for tag, value in candidates):
                verdict = "another equity tag of the same report equals A - L"
            elif equity is not None and abs(equity[0] + by_identity) <= TOLERANCE:
                verdict = "the equity read is -(A - L): its sign is wrong"
            else:
                verdict = "none of these"
            classes[verdict] += 1
            other = []
            for other_report in dict.fromkeys(fact[4] for tag in SPEC["C03"] for fact in at_day(facts, tag, day)):
                if other_report == report:
                    continue
                other_assets = first_of(facts, SPEC["C02"], day, other_report, unit)
                other_equity = first_of(facts, SPEC["C03"], day, other_report, unit)
                form = next((fact[2] for tag in SPEC["C03"] for fact in at_day(facts, tag, day) if fact[4] == other_report), "")
                if other_assets and other_equity and other_assets[0] >= 0 and other_equity[0] <= other_assets[0] + TOLERANCE:
                    other.append(f"{form} {other_report}: A {other_assets[0]:.0f}, equity {other_equity[0]:.0f} ({other_equity[2]})")
            other_filing_counts["another filing states total assets and an equity that is not above them" if other else "no other filing does"] += 1
            show = lambda found: "none" if found is None else f"{found[0]:.0f} ({found[2]})"
            print(f"row | {company} | {data.get('entityName', '')[:40]} | {day} | {row['contradictions']} | A {show(assets)} | L {show(liabilities)} | A - L {'none' if by_identity is None else format(by_identity, '.0f')} | equity read {show(equity)} | physical {show(physical)}"
                  f" | equity tags of the report: {'; '.join(f'{tag} {value:.0f}' for tag, value in candidates) or 'none'} | {verdict} | other filings: {'; '.join(other[:2]) or 'none'}")
    for label, count in sorted(kinds.items()):
        print(f"count | contradiction | {label} | {count}")
    for label, count in sorted(classes.items()):
        print(f"count | class | {label} | {count}")
    for label, count in sorted(other_filing_counts.items()):
        print(f"count | other filings | {label} | {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

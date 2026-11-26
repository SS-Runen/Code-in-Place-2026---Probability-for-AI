#!/usr/bin/env python3
"""Checks `Measures register.tsv` (the one machine-readable list of measures, with definitions, rulings, programs, tables and uses) against the files of the project, and can write a readable view of it.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on the student's order to consolidate the measures and their definitions. Prints labels and data only; exit code 1 if a check fails.

Checks:
- K1 every id is there once; K2 every status is one of the known words; K3 the cells id, group, measure, status, definition, decided_in and used_in_the_project are filled;
- K4 every path written in backticks exists on disk; K5 every source key (S and three digits) stands in `SOURCES.md`; K6 every entry number named is not beyond the last entry of the decision record;
- K7 every id named in the column built_from (such as C04) is an id of the register;
- K8 every measure named in the tables and the ratio paragraph of section 13 of `Measures catalogue.md` (13.2 to 13.5) has a row whose cell name_in_section_13 names it; K9 every row with the status in use, used by a rule or dropped names a measure that stands in section 13.
`--plant-error`: one path of the register is changed in memory to one that does not exist, to show that the run can fail.
`--write-view`: writes `Measures register (readable view).md` from the register; refuses if that file exists (move the old one aside first; nothing is replaced).
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REGISTER = PROJECT / "Measures register.tsv"
VIEW = PROJECT / "Measures register (readable view).md"
STATUSES = ("in use", "used by a rule", "helper, no measure", "defined, not ruled on", "dropped")
REQUIRED = ("id", "group", "measure", "status", "definition", "decided_in", "used_in_the_project")


def rows_of_register() -> list[dict]:
    with open(REGISTER, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def section_13() -> str:
    text = (PROJECT / "Measures catalogue.md").read_text(encoding="utf-8")
    return text[text.index("\n## 13. "):]


def names_in_section_13(section: str) -> list[str]:
    """Pure: the first cells of the table rows of 13.2 to 13.5, and the three ratios named in the paragraph of 13.2."""
    names = []
    part = section[section.index("### 13.2"):section.index("### 13.6")]
    for line in part.split("\n"):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) >= 2 and not set(cells[0]) <= set("-: ") and cells[0] not in ("Item", "Column", "Measure"):
            names.append(cells[0])
    names += ["Return on assets", "Return on equity", "Equity against total assets"]
    return names


def main() -> int:
    plant = "--plant-error" in sys.argv
    rows = rows_of_register()
    if plant:
        rows[1]["program"] = rows[1]["program"].replace("`General tools/find_essential_items.py`", "`General tools/no such program.py`")
    failed = 0

    def report(key: str, what: str, bad: list) -> None:
        nonlocal failed
        failed += bool(bad)
        print(f"{key} | {what} | {'pass' if not bad else 'FAIL'} | {'; '.join(str(b) for b in bad[:8])}")

    ids = Counter(row["id"] for row in rows)
    report("K1", "every id once", [i for i, n in ids.items() if n > 1 or not i])
    report("K2", "known status", [f"{row['id']}: {row['status']}" for row in rows if row["status"] not in STATUSES])
    report("K3", "required cells filled", [f"{row['id']}: {name}" for row in rows for name in REQUIRED if not (row.get(name) or "").strip()])
    whole = "\n".join("\t".join(row.values()) for row in rows)
    paths = sorted(set(re.findall(r"`([^`]+\.(?:py|tsv|md|csv|json|txt)|[^`]+/)`", whole)))
    report("K4", f"paths in backticks exist ({len(paths)} checked)", [p for p in paths if not (PROJECT / p).exists()])
    sources = (PROJECT / "SOURCES.md").read_text(encoding="utf-8")
    keys = sorted(set(re.findall(r"\bS\d{3}\b", whole)))
    report("K5", f"source keys stand in SOURCES.md ({len(keys)} checked)", [k for k in keys if not re.search(r"\b" + k + r"\b", sources)])
    record = (PROJECT / "AI use and decision record.md").read_text(encoding="utf-8")
    last = max(int(n) for n in re.findall(r"^\| (\d+) \| ", record, re.M))
    cited = sorted({int(n) for passage in re.findall(r"entr(?:y|ies) ([\d, andto]+)", whole) for n in re.findall(r"\d+", passage)})
    report("K6", f"entry numbers not beyond the last entry {last} ({len(cited)} checked)", [n for n in cited if n > last or n < 1])
    named = sorted({i for row in rows for i in re.findall(r"\b[A-Z]\d{2}\b", row["built_from"])})
    report("K7", f"ids named in built_from are rows ({len(named)} checked)", [i for i in named if i not in ids])
    section = section_13()
    in_section = names_in_section_13(section)
    in_register = {row["name_in_section_13"] for row in rows if row["name_in_section_13"]}
    report("K8", f"every measure of section 13 has a row ({len(in_section)} checked)", [name for name in in_section if name not in in_register])
    must = [row for row in rows if row["status"] in ("in use", "used by a rule", "dropped")]
    report("K9", f"rows in use, used by a rule or dropped stand in section 13 ({len(must)} checked)", [row["id"] for row in must if not row["name_in_section_13"] or row["name_in_section_13"] not in section])
    print("rows | " + " | ".join(f"{status} {count}" for status, count in Counter(row["status"] for row in rows).items()))
    print(f"checks | 9 | failed | {failed}")
    if "--write-view" in sys.argv and not failed and not plant:
        if VIEW.exists():
            print("view | refused: the file exists; this program replaces nothing")
            return 2
        lines = ["# Measures register: readable view", "", "Written by the program `Checks/check_measures_register.py --write-view` from `Measures register.tsv`; do not edit this view by hand, edit the register and write the view anew (move this file aside first). The register is the one list of measures of the project: what each is, whether it is in use, who decided it, which program reads it and where its values are. Rulings are the student's; definitions marked as the AI's are the AI's reading. Narrative, worked examples and counts stay in `Measures catalogue.md` (section 13 is the list of rulings in force; sections 2 to 4 hold the examples).", ""]
        for status in STATUSES:
            part = [row for row in rows if row["status"] == status]
            lines += [f"## Status: {status} ({len(part)})", ""]
            for row in part:
                lines += [f"### {row['id']} {row['measure']} ({row['group']})", "", f"- **Definition:** {row['definition']}"]
                for label, name in (("Built from", "built_from"), ("Decided in", "decided_in"), ("Source of the definition", "definition_source"), ("Program", "program"), ("Values on disk", "values_on_disk"), ("Used in the project", "used_in_the_project")):
                    if row[name]:
                        lines.append(f"- **{label}:** {row[name]}")
                lines.append("")
        VIEW.write_text("\n".join(lines), encoding="utf-8")
        print(f"view | written | {VIEW.name} | {len(lines)} lines")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Current liabilities from the lines of the balance sheet: register row C19, proposal 2 of the AI's note on the orders of 17.24 (section 8), built on the student's order of 2026-12-01 at 22:15
(decision record, entry 493: "If the proposal 2 costs exceed that of scripts and code execution, skip it. Otherwise, build it"). Written by the AI (Claude Opus 5.5) on 2026-12-01.

For whom. The rows of the company table whose report tags current assets but no total of current liabilities (column current_section_tagged_in_the_report = TARGET_SECTION). The SEC's file of tagged facts holds only
standard tags, and the measurement of 2026-12-01 (`Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/measure_where_current_liabilities_could_be_summed.py`) showed that a plain sum
of the tagged current items is unreliable: a line and its parts are both tagged, and items under a filer's own tags are missing. The SEC's financial statement data sets hold, for every filing of their quarter, the lines
of each statement as presented (member pre.txt: report, line, tag, label, negating) and the values under every tag, the filer's own tags included (member num.txt). From them, for the row's report and fiscal year end:

  kind 1  "the balance sheet's own line of total current liabilities": the first line of the balance sheet whose label reads "total current liabilities" (or "current liabilities, total"; a colon or a note in
          parentheses may follow), or that stands under a standard tag of that total; its value. It is the balance sheet's own total.
  kind 2  "all liability lines marked current: total liabilities": every line of the liabilities, subtotals included, is marked current (is_marked_current), whether or not it has a value of its own, and the line of
          total liabilities has a value. The balance sheet then shows no long-term liability, and its total liabilities are its current liabilities. The note says whether the lines with a value add up to the total:
          a line can show a value that stands only under a dimension (such as related parties against others), which the data set does not tie to the line.
  kind 3  "the lines marked current, summed: a lower bound": some lines of the liabilities are not marked current (their tag and label do not say current, or they say non-current); the sum of the lines marked current
          that have a value, each with the sign it is shown with. It is at most the current liabilities as far as the marks are right. The note names the lines left out.
  none    no balance sheet of the report in the data sets read, no line of total assets or of total liabilities, or no line marked current with a value; the reason stands in the column note.
The liabilities are the lines after the last line of total assets or of total equity before the line of total liabilities (a balance sheet under international standards can show equity first). A subtotal is never summed:
a line whose label begins with "total" or ends with ", total", or whose value equals the sum of the lines with a value before it in the section (at least two; without_subtotals). A value is the line's value at the fiscal
year end, for no period (qtrs 0), in the row's currency, for the whole filer (no co-registrant, no segment). The kinds and their order are the AI's (entry 493): kind 1 is a total the balance sheet shows itself, kind 2 a
total the balance sheet shows under another name, kind 3 a sum.

The check (columns of "check <quarter>.tsv"), for the annual reports of every filer of a quarter whose balance sheet shows a total of current liabilities under a standard tag:
  - the lines of the current section (after the last line of total assets, total equity or total non-current liabilities before that total) against the total: how well the lines with a value add up;
  - the rule of kind 2, where the balance sheet also shows total liabilities: whether all lines of the liabilities (the current total left aside) are marked current, against whether the balance sheet shows long-term
    liabilities (total liabilities above the current total). All lines marked with long-term liabilities shown would be a wrong kind 2; the build counts such sheets;
  - the sum of the lines marked current against the current total: how far kind 3 falls short on a classified balance sheet.

Commands (run from the variant folder with: python -I -B "General tools/current_liabilities_from_balance_sheet_lines.py" ...):
  targets                         write "targets.tsv" (the rows above, with the quarter of their date filed) and print the quarters
  run-all --contact-file F [--last 2026q3]
                                  for each quarter of the targets up to --last whose three outputs are not all written: take the statement file of the quarter from `Data downloads/SEC financial statement data sets/`, or fetch it
                                  through the download gate (the only program that fetches), and extract. Nothing is deleted. It can be started again after a stop.
  extract --zip Z --quarter Q [--only-check]
                                  extract one quarter: "filings Q.tsv", "lines Q.tsv" (every line of the balance sheet of each target report found, with its value) and "check Q.tsv"; with --only-check
                                  only the check file (used once on 2026-12-01, after the rules of the check were changed while the first run went on)
  build [--overwrite]             write "current liabilities from the lines of the balance sheet.tsv" (one row per target row) and "record of the build.json", and print counts and the check
Output folder: Processed data/Current liabilities from balance-sheet lines/. Output on screen: labels and data only.
Bounds: the members are read line by line. One quarter's balance-sheet lines of its annual reports are held (some hundred thousand short tuples, capped at MAX_LINES) with their values.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
import sys
import time
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "Processed data" / "Current liabilities from balance-sheet lines"
TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
SOURCE = "SEC financial statement data sets"
FILES = PROJECT / "Data downloads" / SOURCE
GATE = PROJECT / "General tools" / "download_gate.py"
RESULT_NAME = "current liabilities from the lines of the balance sheet.tsv"
TARGET_SECTION = "current assets tagged, current liabilities not tagged"
ANNUAL_FORMS = frozenset({"10-K", "10-K/A", "10-KT", "10-KT/A", "20-F", "20-F/A", "40-F", "40-F/A"})
TOLERANCE = 0.005          # a share: a sum this close to a total counts as equal to it
MAX_LINES = 3_000_000
TOTAL_ASSETS_TAGS = frozenset({"Assets"})
TOTAL_LIABILITIES_TAGS = frozenset({"Liabilities"})
CURRENT_TOTAL_TAGS = frozenset({"LiabilitiesCurrent", "CurrentLiabilities"})
TOTAL_CURRENT_LABEL = re.compile(r"^(?:total current liabilities|current liabilities,? total)\s*:?\s*(?:\([^)]*\))?$")   # a colon or a note in parentheses may follow; "... of discontinued operations" does not match
TOTAL_ASSETS_LABEL = re.compile(r"^(?:total assets|assets,? total)$")
TOTAL_LIABILITIES_LABEL = re.compile(r"^(?:total liabilities|liabilities,? total)$")
SUBTOTAL_LABEL = re.compile(r"^total\b|,\s*total$")
EQUITY_TOTAL_TAGS = frozenset({"Equity", "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "EquityAttributableToOwnersOfParent", "PartnersCapital", "MembersEquity"})
TOTAL_EQUITY_LABEL = re.compile(r"^total\b(?!.*liabilit).*\b(?:equity|deficit|deficiency)\b")
NONCURRENT_TOTAL_TAGS = frozenset({"LiabilitiesNoncurrent", "NoncurrentLiabilities"})
TOTAL_NONCURRENT_LABEL = re.compile(r"^total (?:non[- ]?current|long[- ]term) liabilities")
NOT_CURRENT_LABEL = re.compile(r"\bnon[- ]?current\b|\b(?:net of|less|excluding|exclusive of|without)\W+(?:the\W+)?current\b")
NOT_CURRENT_NAME = re.compile(r"(?:netof|less|excluding)current")
LONG_TERM_LABEL = re.compile(r"\blong[- ]?term\b")
WORD_CURRENT = re.compile(r"\bcurrent\b")
CURRENT_LABEL = re.compile(r"\bcurrent\b|\bshort[- ]term\b")
KINDS = ("the balance sheet's own line of total current liabilities", "all liability lines marked current: total liabilities", "the lines marked current, summed: a lower bound")
TARGET_COLUMNS = ("company_number", "fiscal_year_end", "report", "date_filed", "quarter", "currency", "C17_current_liabilities")
LINE_COLUMNS = ("report", "date", "statement", "line", "tag", "taxonomy", "label", "negating", "value", "unit")
FILING_COLUMNS = ("report", "company_number", "form", "period", "filed", "balance_sheet", "lines")
CHECK_COLUMNS = ("report", "form", "unit", "total", "total_liabilities", "lines_to_the_total", "sum_of_the_lines_to_the_total", "lines_of_the_liabilities", "lines_marked_current", "sum_of_the_lines_marked_current",
                 "all_lines_marked_current", "long_term_liabilities_shown")
RESULT_COLUMNS = ("company_number", "fiscal_year_end", "report", "date_filed", "currency", "quarter", "kind", "value", "lines_summed", "lines_left_out", "note")


def quarter_of(date: str) -> str:
    """The quarter of a date '2012-03-30' as '2012q1'; '' for an empty date. Pure."""
    return f"{date[:4]}q{(int(date[5:7]) - 1) // 3 + 1}" if len(date) >= 7 else ""


def taxonomy_of(version: str) -> str:
    """'us-gaap', 'ifrs' and so on for a standard taxonomy's version ('us-gaap/2026'); 'own' for a filer's own extension, whose version is its accession number. Pure."""
    return version.split("/", 1)[0] if "/" in version else "own"


def is_marked_current(tag: str, label: str) -> bool:
    """True if a liability line is marked current. Not current: a tag's name with Noncurrent, or with NetOfCurrent, LessCurrent or ExcludingCurrent (a long-term part "net of current portion"); a label with
    non-current, or with current after "net of", "less", "excluding", "exclusive of" or "without" ("notes payable, net of current portion"); a label that says long-term and holds no word current ("long-term advances
    from related party", whatever its tag). Then current: a tag's name with Current or ShortTerm, or else a label with the word current or short-term ("current portion of long-term debt").
    A line whose tag and label say nothing of the maturity is not marked. The rules are the AI's (entry 494: the first rules let 204 classified balance sheets of the check pass for kind 2). Pure."""
    name = tag.lower()
    text = label.lower()
    if "noncurrent" in name or NOT_CURRENT_NAME.search(name) or NOT_CURRENT_LABEL.search(text):
        return False
    if LONG_TERM_LABEL.search(text) and not WORD_CURRENT.search(text):
        return False
    if "current" in name or "shortterm" in name:
        return True
    return bool(CURRENT_LABEL.search(text))


def is_subtotal(label: str) -> bool:
    """True for a subtotal line by its label: it begins with 'total' or ends with ', total'. Pure."""
    return bool(SUBTOTAL_LABEL.search(label.lower().strip()))


def shown(value: float, negating: str) -> float:
    """The value as the line shows it: a line with a negated label shows the negative of the value stored under its tag. Pure."""
    return -value if negating == "1" else value


def number(text: str) -> float | None:
    """A value of the lines table as a number; None for an empty cell. Pure."""
    return float(text) if text not in ("", None) else None


def is_standard(line: dict) -> bool:
    """True for a line under a tag of a standard taxonomy (not the filer's own). Pure."""
    return line["taxonomy"] != "own"


def position(lines: list[dict], tags: frozenset, label: re.Pattern, start: int = 0) -> int | None:
    """The index of the first line from start whose tag is in tags (a standard taxonomy's) or whose label matches; None if there is none. Pure."""
    for index in range(start, len(lines)):
        line = lines[index]
        if (line["tag"] in tags and is_standard(line)) or label.match(line["label"].lower().strip()):
            return index
    return None


def is_major_total(line: dict, with_noncurrent: bool = False) -> bool:
    """True for a line of total assets or of total equity (and, with with_noncurrent, of total non-current liabilities), by a standard tag or by its label. Pure."""
    label = line["label"].lower().strip()
    if (is_standard(line) and line["tag"] in TOTAL_ASSETS_TAGS | EQUITY_TOTAL_TAGS) or TOTAL_ASSETS_LABEL.match(label) or TOTAL_EQUITY_LABEL.match(label):
        return True
    return with_noncurrent and ((is_standard(line) and line["tag"] in NONCURRENT_TOTAL_TAGS) or bool(TOTAL_NONCURRENT_LABEL.match(label)))


def section(lines: list[dict], end: int, with_noncurrent: bool = False) -> list[int] | None:
    """The indices of the lines between the last major total before end (is_major_total) and end; None if no major total stands before end. Pure."""
    start = next((index for index in range(end - 1, -1, -1) if is_major_total(lines[index], with_noncurrent)), None)
    return None if start is None else list(range(start + 1, end))


def without_subtotals(lines: list[dict], indices: list[int]) -> list[int]:
    """The indices less the subtotals: a label that begins with 'total' or ends with ', total', or a value that equals the sum of the lines with a value before it in the list (at least two of them, the sum not zero).
    A subtotal found by its value does not end the running sum, so that a later subtotal of it and further lines is found too. Pure."""
    kept, running, count = [], 0.0, 0
    for index in indices:
        line = lines[index]
        if is_subtotal(line["label"]):
            continue
        value = number(line["value"])
        if value is not None:
            amount = shown(value, line["negating"])
            if count >= 2 and running != 0 and abs(amount - running) <= TOLERANCE * abs(running):
                continue
            running += amount
            count += 1
        kept.append(index)
    return kept


def kind_of_the_sheet(lines: list[dict]) -> tuple[str, float | None, list[str], list[str], str]:
    """(kind or '', value or None, lines used, lines left out, note) for the lines of one balance sheet in the order shown, each a dict with the keys line, tag, taxonomy, label, negating and value (the value at the
    row's date in the row's currency, '' if the line has none). See the program's text for the kinds. Pure."""
    describe = lambda line: f"{line['tag']} ({line['label']})"
    for line in lines:
        if (TOTAL_CURRENT_LABEL.match(line["label"].lower().strip()) or (line["tag"] in CURRENT_TOTAL_TAGS and is_standard(line))) and number(line["value"]) is not None:
            return KINDS[0], shown(number(line["value"]), line["negating"]), [describe(line)], [], f"line {line['line']} under the tag {line['taxonomy']}:{line['tag']}"
    assets = position(lines, TOTAL_ASSETS_TAGS, TOTAL_ASSETS_LABEL)
    if assets is None:
        return "", None, [], [], "no line of total assets on the balance sheet"
    end = position(lines, TOTAL_LIABILITIES_TAGS, TOTAL_LIABILITIES_LABEL, assets + 1)
    if end is None:
        return "", None, [], [], "no line of total liabilities after total assets on the balance sheet"
    between = section(lines, end) or []
    kept = without_subtotals(lines, between)
    marked = [index for index in kept if is_marked_current(lines[index]["tag"], lines[index]["label"])]
    unmarked = [index for index in between if not is_marked_current(lines[index]["tag"], lines[index]["label"])]   # subtotals included: a total of long-term liabilities is not marked current
    total = number(lines[end]["value"])
    valued = lambda indices: [index for index in indices if number(lines[index]["value"]) is not None]
    total_of = lambda indices: sum(shown(number(lines[index]["value"]), lines[index]["negating"]) for index in valued(indices))
    without_value = len(kept) - len(valued(kept))
    if between and not unmarked and total is not None:
        total = shown(total, lines[end]["negating"])
        adds_up = abs(total_of(kept) - total) <= TOLERANCE * max(abs(total), 1.0)
        note = f"total liabilities {total:.2f}; the lines with a value " + ("add up to it" if adds_up else f"sum to {total_of(kept):.2f}") + (f"; {without_value} line(s) without a value of their own at the date" if without_value else "")
        return KINDS[1], total, [describe(lines[index]) for index in marked], [], note
    if not valued(marked):
        return "", None, [], [describe(lines[index]) for index in unmarked], "no line of the liabilities is marked current and has a value"
    without_marked = len(marked) - len(valued(marked))
    note = f"{len(unmarked)} line(s) not marked current left out" + (f"; {without_marked} marked line(s) without a value of their own at the date" if without_marked else "") + \
           (f"; total liabilities {total:.2f}" if total is not None else "; the line of total liabilities has no value")
    return KINDS[2], total_of(marked), [describe(lines[index]) for index in marked], [describe(lines[index]) for index in unmarked], note


def check_of_the_sheet(lines: list[dict]) -> dict[str, str] | None:
    """The check columns (CHECK_COLUMNS less report, form and unit) for a balance sheet that shows a total of current liabilities under a standard tag, the lines valued in the unit of that total; None for another sheet.
    See the program's text. Pure."""
    current_at = next((index for index, line in enumerate(lines) if line["tag"] in CURRENT_TOTAL_TAGS and is_standard(line) and number(line["value"]) is not None), None)
    if current_at is None:
        return None
    current_section = section(lines, current_at, with_noncurrent=True)
    if current_section is None:
        return None
    total = shown(number(lines[current_at]["value"]), lines[current_at]["negating"])
    summed = lambda indices: sum(shown(number(lines[index]["value"]), lines[index]["negating"]) for index in indices if number(lines[index]["value"]) is not None)
    to_the_total = without_subtotals(lines, current_section)
    row = {"total": f"{total:.2f}", "total_liabilities": "", "lines_to_the_total": str(len(to_the_total)), "sum_of_the_lines_to_the_total": f"{summed(to_the_total):.2f}", "lines_of_the_liabilities": "",
           "lines_marked_current": "", "sum_of_the_lines_marked_current": "", "all_lines_marked_current": "", "long_term_liabilities_shown": ""}
    end = position(lines, TOTAL_LIABILITIES_TAGS, TOTAL_LIABILITIES_LABEL, current_at + 1)
    if end is None or number(lines[end]["value"]) is None or section(lines, end) is None:
        return row
    total_liabilities = shown(number(lines[end]["value"]), lines[end]["negating"])
    between = section(lines, end)
    liabilities = [index for index in without_subtotals(lines, [index for index in between if index != current_at]) if not (lines[index]["tag"] in NONCURRENT_TOTAL_TAGS and is_standard(lines[index]))]
    marked = [index for index in liabilities if is_marked_current(lines[index]["tag"], lines[index]["label"])]
    row.update(total_liabilities=f"{total_liabilities:.2f}", lines_of_the_liabilities=str(len(between)), lines_marked_current=str(sum(1 for index in between if is_marked_current(lines[index]["tag"], lines[index]["label"]))),
               sum_of_the_lines_marked_current=f"{summed(marked):.2f}",
               all_lines_marked_current="yes" if between and all(is_marked_current(lines[index]["tag"], lines[index]["label"]) for index in between) else "no",
               long_term_liabilities_shown="yes" if total_liabilities - total > TOLERANCE * max(abs(total_liabilities), 1.0) else "no")
    return row


def main_sheet(sheets: dict[str, list[tuple]]) -> str:
    """The number of the balance sheet of a filing: of its balance-sheet reports, the first (lowest number) that holds a line of total assets; else the first. sheets: {report number: [(line, tag, taxonomy, label, negating)]}. Pure."""
    with_assets = [report for report, lines in sheets.items() if any((tag in TOTAL_ASSETS_TAGS and taxonomy != "own") or TOTAL_ASSETS_LABEL.match(label.lower().strip()) for _line, tag, taxonomy, label, _negating in lines)]
    return min(with_assets or list(sheets), key=int)


def rows_of(archive: zipfile.ZipFile, member: str):
    """The rows of a member of a statement file as dictionaries, read line by line (tab-separated, the first line names the columns); a short line is skipped."""
    with archive.open(member) as handle:
        text = io.TextIOWrapper(handle, encoding="utf-8", errors="replace")
        header = next(text).rstrip("\n").rstrip("\r").split("\t")
        for line in text:
            cells = line.rstrip("\n").rstrip("\r").split("\t")
            if len(cells) >= len(header):
                yield dict(zip(header, cells))


def read_targets() -> list[dict]:
    """The rows of targets.tsv."""
    with open(OUT / "targets.tsv", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, columns: tuple, rows) -> int:
    """Write rows (dictionaries) as a tab-separated table; returns the number of rows."""
    count = 0
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def command_targets(_arguments: argparse.Namespace) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with open(TABLE, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["current_section_tagged_in_the_report"] == TARGET_SECTION and row["report"]:
                rows.append({**{name: row[name] for name in TARGET_COLUMNS if name in row}, "quarter": quarter_of(row["date_filed"])})
    count = write_tsv(OUT / "targets.tsv", TARGET_COLUMNS, rows)
    quarters = Counter(row["quarter"] for row in rows)
    print(f"targets | rows {count} | of them with current liabilities in the company table {sum(1 for row in rows if row['C17_current_liabilities'])} | reports {len({row['report'] for row in rows})} | "
          f"companies {len({row['company_number'] for row in rows})} | quarters {len(quarters)}")
    print("targets by quarter | " + " ".join(f"{quarter}:{n}" for quarter, n in sorted(quarters.items())))
    return 0


def command_extract(arguments: argparse.Namespace) -> int:
    """Extract one quarter (see the program's text). Refuses to replace an output."""
    quarter = arguments.quarter
    outputs = [OUT / f"{name} {quarter}.tsv" for name in ("filings", "lines", "check")]
    only_check = getattr(arguments, "only_check", False)
    if any(path.exists() for path in (outputs[2:] if only_check else outputs)):
        print(f"quarter | {quarter} | not extracted: an output exists")
        return 2
    targets = defaultdict(list)
    for row in read_targets():
        targets[row["report"]].append(row)
    with zipfile.ZipFile(arguments.zip) as archive:
        filings = {}
        for row in rows_of(archive, "sub.txt"):
            if row["adsh"] in targets or row["form"] in ANNUAL_FORMS:
                filings[row["adsh"]] = row
        sheets: dict[str, dict[str, list[tuple]]] = defaultdict(lambda: defaultdict(list))
        held = 0
        for row in rows_of(archive, "pre.txt"):
            if row["stmt"] == "BS" and row["inpth"] == "0" and row["adsh"] in filings:
                sheets[row["adsh"]][row["report"]].append((int(row["line"]), row["tag"], taxonomy_of(row["version"]), row["plabel"], row.get("negating", "0")))
                held += 1
                if held > MAX_LINES:
                    raise SystemExit(f"more than {MAX_LINES} balance-sheet lines in {quarter}")
        chosen = {adsh: sorted(by_report[main_sheet(by_report)]) for adsh, by_report in sheets.items()}
        wanted = {(adsh, tag) for adsh, lines in chosen.items() for _line, tag, _taxonomy, _label, _negating in lines}
        # The dates of a report: the fiscal year ends of all target rows that name it (a report's balance sheet also shows the year before, and stage 6 can take a row's values from a later report),
        # or the period of the filing for a report that is only checked.
        dates_of: dict[str, set[str]] = {adsh: ({row["fiscal_year_end"].replace("-", "") for row in targets[adsh]} if adsh in targets else {filings[adsh]["period"]}) for adsh in chosen}
        values: dict[tuple[str, str, str, str], dict[str, float]] = defaultdict(dict)   # (adsh, tag, taxonomy, date) -> {unit: value}
        for row in rows_of(archive, "num.txt"):
            adsh = row["adsh"]
            if (adsh, row["tag"]) not in wanted or row["ddate"] not in dates_of[adsh] or row["qtrs"] != "0" or row.get("coreg", "") or row.get("segments", "") or row["value"] == "":
                continue
            values[(adsh, row["tag"], taxonomy_of(row["version"]), row["ddate"])].setdefault(row["uom"], float(row["value"]))
    filing_rows, line_rows, check_rows = [], [], []
    for adsh, lines in chosen.items():
        if adsh in targets:
            filing = filings[adsh]
            filing_rows.append({"report": adsh, "company_number": filing.get("cik", ""), "form": filing.get("form", ""), "period": filing.get("period", ""), "filed": filing.get("filed", ""),
                                "balance_sheet": main_sheet(sheets[adsh]), "lines": str(len(lines))})
            for date, unit in sorted({(row["fiscal_year_end"], row["currency"]) for row in targets[adsh]}):
                for line, tag, taxonomy, label, negating in lines:
                    value = values.get((adsh, tag, taxonomy, date.replace("-", "")), {}).get(unit)
                    line_rows.append({"report": adsh, "date": date, "statement": main_sheet(sheets[adsh]), "line": str(line), "tag": tag, "taxonomy": taxonomy, "label": label, "negating": negating,
                                      "value": "" if value is None else f"{value:.15g}", "unit": unit})
        if filings[adsh]["form"] in ANNUAL_FORMS:
            total_line = next(((tag, taxonomy) for _l, tag, taxonomy, _p, _n in lines if tag in CURRENT_TOTAL_TAGS and taxonomy != "own"), None)
            if total_line is None:
                continue
            period = filings[adsh]["period"]
            units = values.get((adsh,) + total_line + (period,), {})
            if len(units) != 1:
                continue
            unit = next(iter(units))
            as_dicts = [{"line": str(line), "tag": tag, "taxonomy": taxonomy, "label": label, "negating": negating, "value": (lambda v: "" if v is None else f"{v:.15g}")(values.get((adsh, tag, taxonomy, period), {}).get(unit))}
                        for line, tag, taxonomy, label, negating in lines]
            check = check_of_the_sheet(as_dicts)
            if check is not None:
                check_rows.append({"report": adsh, "form": filings[adsh]["form"], "unit": unit, **check})
    if not only_check:
        write_tsv(outputs[0], FILING_COLUMNS, filing_rows)
        write_tsv(outputs[1], LINE_COLUMNS, line_rows)
    write_tsv(outputs[2], CHECK_COLUMNS, check_rows)
    print(f"quarter | {quarter} | target reports found {len(filing_rows)} | their lines {len(line_rows)} | of them with a value {sum(1 for row in line_rows if row['value'])} | balance sheets checked {len(check_rows)}", flush=True)
    return 0


def command_run_all(arguments: argparse.Namespace) -> int:
    """For each quarter of the targets up to --last without its three outputs: the statement file from disk or through the download gate, then extract. Nothing is deleted."""
    contact = Path(arguments.contact_file).read_text(encoding="utf-8").strip().split(" ", 1)[1]
    wanted = sorted({row["quarter"] for row in read_targets() if row["quarter"] and row["quarter"] <= arguments.last})
    later = sorted({row["quarter"] for row in read_targets() if row["quarter"] > arguments.last})
    print(f"run-all | quarters of the targets up to {arguments.last} | {len(wanted)} | quarters after it, not yet published or left for later | {' '.join(later) or 'none'}", flush=True)
    done = failed = fetched = 0
    for quarter in wanted:
        if all((OUT / f"{name} {quarter}.tsv").exists() for name in ("filings", "lines", "check")):
            continue
        started = time.monotonic()
        local = FILES / f"{quarter}.zip"
        if not local.is_file():
            answer = subprocess.run([sys.executable, "-I", "-B", str(GATE), "fetch", "--url", f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{quarter}.zip", "--source", SOURCE,
                                     "--terms", "SEC: public data; fair-access rule read (S005)", "--who", "AI (Claude), current_liabilities_from_balance_sheet_lines.py", "--max-bytes", "400000000",
                                     "--max-unpacked-bytes", "6000000000", "--contact", contact], capture_output=True, text=True, timeout=1800)
            last_line = ((answer.stdout + answer.stderr).strip().splitlines() or [""])[-1]
            if not last_line.startswith("accepted") or not local.is_file():
                print(f"quarter | {quarter} | not fetched | {last_line[:160].replace(contact, '(contact)')}", flush=True)
                failed += 1
                time.sleep(5)
                continue
            fetched += 1
        for name in ("filings", "lines", "check"):
            partial = OUT / f"{name} {quarter}.tsv"
            if partial.exists():
                partial.rename(OUT / f"{name} {quarter}.tsv (unfinished, moved aside {time.strftime('%H.%M.%S')})")
        code = command_extract(argparse.Namespace(zip=str(local), quarter=quarter))
        done += code == 0
        failed += code != 0
        wait = 3.0 - (time.monotonic() - started)
        if wait > 0:
            time.sleep(wait)
    print(f"run-all | quarters extracted {done} | statement files fetched {fetched} | failed {failed}", flush=True)
    return 1 if failed else 0


def command_build(arguments: argparse.Namespace) -> int:
    result = OUT / RESULT_NAME
    if result.exists() and not arguments.overwrite:
        print(f"build | not written: {RESULT_NAME} exists (pass --overwrite)")
        return 2
    targets = read_targets()
    lines_of: dict[tuple[str, str], list[dict]] = defaultdict(list)   # (report, date) -> lines
    quarter_found: dict[str, str] = {}
    for path in sorted(OUT.glob("lines *.tsv")):
        quarter = path.stem.split(" ", 1)[1]
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                if quarter_found.setdefault(row["report"], quarter) == quarter:   # a report found in two quarters' files is taken from the first
                    lines_of[(row["report"], row["date"])].append(row)
    rows, counts = [], Counter()
    for target in targets:
        report = target["report"]
        lines = sorted(lines_of.get((report, target["fiscal_year_end"]), []), key=lambda line: int(line["line"]))
        base = {"company_number": target["company_number"], "fiscal_year_end": target["fiscal_year_end"], "report": report, "date_filed": target["date_filed"], "currency": target["currency"], "quarter": quarter_found.get(report, "")}
        if not lines:
            reason = "the report is not in the statement files read" if quarter_found.get(report) is None else "no balance-sheet line"
            rows.append({**base, "kind": "", "value": "", "lines_summed": "", "lines_left_out": "", "note": reason})
            counts[f"rows | no value | {reason}"] += 1
            continue
        kind, value, summed, left_out, note = kind_of_the_sheet(lines)
        rows.append({**base, "kind": kind, "value": "" if value is None else f"{value:.2f}", "lines_summed": "; ".join(summed), "lines_left_out": "; ".join(left_out), "note": note})
        counts[f"rows | {kind or 'no value'}" + ("" if kind else f" | {note.split(':')[0]}")] += 1
        if kind and target["C17_current_liabilities"]:
            c17 = float(target["C17_current_liabilities"])
            share = value / c17 if c17 else None
            counts[f"rows with current liabilities in the company table | {kind} | " + ("within one percent of it" if share is not None and abs(share - 1) <= 0.01 else "above it by more than one percent" if share is not None and share > 1 else "below it by more than one percent")] += 1
    write_tsv(result, RESULT_COLUMNS, rows)
    check = Counter()
    share = lambda part, whole: "within one percent of the total" if whole and abs(part / whole - 1) <= 0.01 else "above it by more than one percent" if part > whole else "below it by more than one percent"
    for path in sorted(OUT.glob("check *.tsv")):
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                total = float(row["total"])
                check[("balance sheets checked", "")] += 1
                check[("the lines of the current section with a value, summed", share(float(row["sum_of_the_lines_to_the_total"]), total))] += 1
                if row["all_lines_marked_current"]:
                    check[("of them with a line of total liabilities", "")] += 1
                    check[("the rule of kind 2", {("yes", "no"): "all lines marked current, no long-term liabilities shown: kind 2 would be right",
                                                   ("yes", "yes"): "all lines marked current, long-term liabilities shown: kind 2 would be wrong",
                                                   ("no", "no"): "not all lines marked current, no long-term liabilities shown: kind 3 where kind 2 was due",
                                                   ("no", "yes"): "not all lines marked current, long-term liabilities shown: kind 3, as due"}[(row["all_lines_marked_current"], row["long_term_liabilities_shown"])])] += 1
                    check[("the lines marked current with a value, summed (kind 3)", share(float(row["sum_of_the_lines_marked_current"]), total))] += 1
    record = {"what": "current liabilities from the lines of the balance sheet (register row C19); see the program's text", "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "rows": len(rows), "counts": dict(counts),
              "check": {" | ".join(key).rstrip(" |"): n for key, n in check.items()}, "quarters read": sorted({path.stem.split(" ", 1)[1] for path in OUT.glob("lines *.tsv")})}
    (OUT / "record of the build.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"build | rows {len(rows)} | with a value {sum(1 for row in rows if row['value'])} | quarters read {len(record['quarters read'])}")
    for label, n in sorted(counts.items()):
        print(f"build | {label} | {n}")
    for (label, outcome), n in sorted(check.items()):
        print(f"check | {label}" + (f" | {outcome}" if outcome else "") + f" | {n}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("targets")
    run_all = commands.add_parser("run-all")
    run_all.add_argument("--contact-file", required=True, help="file whose one line is 'User-Agent: <contact text>'; given by the student for the SEC")
    run_all.add_argument("--last", default="2026q3")
    extract = commands.add_parser("extract")
    extract.add_argument("--zip", required=True)
    extract.add_argument("--quarter", required=True)
    extract.add_argument("--only-check", action="store_true", help="write only the check file of the quarter (after the rules of the check changed); the other two files are left as they are")
    build = commands.add_parser("build")
    build.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    return {"targets": command_targets, "run-all": command_run_all, "extract": command_extract, "build": command_build}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())

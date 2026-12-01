#!/usr/bin/env python3
"""Finds the scale (units, thousands, millions, billions) of values read from report text, in the texts of the reports kept on disk, and measures each kind of evidence on the values whose scale is known.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's orders of the evening (decision record, entries 482 and 483): "the priority before starting any queue to download data and expend tokens on data collection
is to fill in data based on information available on disk"; "Any values without a scale after the cheap data collection and filling attempts are to be mapped to their companies and removed from the training
subset, test subset, and the list or lists of companies and businesses for which to collect data"; "Remove the measure values of companies with information that cannot be reliably scaled."
Reads files on disk only and sends no request. It changes no table of measures; with --write it writes the table SCALES_TABLE, which `build_measure_tables.py companies` reads.

Why. The reports of the 927 companies whose data path is the report text were deleted after their reading, but the text run of 2026-11-26 kept each report's text as numbered rows: TEXTS, one file a company,
the documents that the reader reads (main document, exhibits 13 and 99) one after another, each under a line "=== DOCUMENT <kind> ===", the rows numbered on through all documents. The values of the text run
and the agents' answers name these row numbers. The reader of 2026-12-01 (`read_values_from_report_text.py`, the same cutter and the same documents) numbers the rows of each document from 0 (position): row =
the document's first row + position. Until this program, `build_measure_tables.py` compared the two numberings as if they were one (row = position + 1), which holds only in a report's first document
(about one text in five has more than one document); since its build of 2026-12-01 at 17:37, the builder takes the scales of this table instead.

What is done for each value of the report text (the values that the builder assembles, by its own functions text_values and values_read_again, so that both use the same values):
  locate   the row of the text that holds the value: for a value of the text run or an agent, the row it names; for a value read again, the row of the reader's candidate whose text is the value's row,
           its position turned into the row number of the text. The row must hold the printed number; otherwise the value is "not located".
  extent   the statement around the row: from the nearest statement heading above it (the reader's HEADINGS, at most MAX_UP rows up) to the next heading below the heading, at most MAX_EXTENT rows.
  evidence (the first that gives one scale is taken, in this order; each kind is measured on the values of known scale, and a kind is used only if it never disagreed there; see ADOPTED):
    E1   words on the scale in the value's own row (the reader's patterns SCALE and SCALE_MORE).
    E2w  words on the scale in another row of the extent, from 5 rows above the heading to the value's row, rows of up to MAX_WORD_ROW characters, all such words agreeing.
    E2a  the scale that an agent gave to another row of the extent, all such scales agreeing.
    E2r  the scale that the reader of 2026-12-01 found for another candidate row of the extent, all agreeing.
    U    words that state whole currency units ("in U.S. dollars", "(in dollars)") in the extent, with no words on thousands or millions there.
    W2   at least two rows of the extent whose amounts carry two decimals (cents), and none of them a row of a rate, a price or a par value: whole currency units.
    W3   for net income only: the earnings per share printed in the same statement, times the count of shares on the cover of the report, against the printed net income: the one scale of the four that brings
         them within a factor of 3 (only where earnings per share are at least 0.01 in size and the two have the same sign).
Validation: for a value whose scale is known (its own words, the reader's words, or an agent's scale), each kind is worked out without the value's own row, and compared with the known scale.

Outputs: printed counts; with --write, SCALES_TABLE (company_number, source, item, year, number_as_printed, scale_of_its_own, row_in_the_text, statement, statement_rows, evidence, scale_found, all_evidence),
refused if it exists unless --overwrite. Run from the variant folder: python -I -B "General tools/find_scales_in_report_text.py" [--write] [--overwrite]          Output: labels and data only.
Bounds: one text in memory at a time (the largest text is some tens of megabytes); the values and candidate rows of the 927 companies (a few megabytes).
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
TEXTS = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "texts"
SCALES_TABLE = PROJECT / "Processed data" / "Values from report text" / "scales found in the report texts.tsv"
SCALES = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
MAX_UP, MAX_EXTENT, MAX_WORD_ROW = 300, 250, 200
UNITS_WORDS = re.compile(r"\(\s*(?:amounts\s+|expressed\s+|stated\s+|presented\s+)?in\s+(?:u\.?\s?s\.?\s*|united\s+states\s+|canadian\s+|hong\s+kong\s+|australian\s+|singapore\s+|new\s+taiwan\s+)?dollars\s*\)"
                         r"|\b(?:expressed|stated|presented)\s+in\s+(?:u\.?\s?s\.?\s*|united\s+states\s+|canadian\s+)?dollars\b", re.I)
LARGER_WORDS = re.compile(r"thousand|million|billion|\b000\b|'000", re.I)
CENTS = re.compile(r"(?<![\d.,])\(?\$?\s?\d{1,3}(?:,\d{3})*\.\d{2}(?![\d.])")
NOT_AN_AMOUNT_ROW = re.compile(r"per\s+share|par\s+value|\bpar\b|%|\brate\b|\bprice\b|exercise|warrant|option", re.I)
EPS_ROW = re.compile(r"per\s+(?:common\s+|ordinary\s+)?share", re.I)
ORDER = ("E1", "C", "E2w", "E2a", "E2r", "U", "W2", "W3")   # C: the consensus of E2w, E2a, E2r and U (added after the first validation of 2026-12-01 at 17:34, which found single kinds disagreeing with known scales)
ADOPTED_DEFAULT = ("E1", "E2w", "E2a", "E2r")   # the kinds used unless the validation of a run shows a disagreement; U, W2 and W3 only where the validation of the run shows none (see adopted_kinds)


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_text(path: Path) -> tuple[dict[int, str], list[tuple[str, int]]]:
    """({row number: text}, [(document kind, its first row number)]) of a text of TEXTS. Pure but for the reading."""
    rows: dict[int, str] = {}
    documents: list[tuple[str, int]] = []
    pending = None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if line.startswith("=== DOCUMENT ") and line.endswith(" ==="):
                pending = line[len("=== DOCUMENT "):-4]
                continue
            number, _tab, text = line.partition("\t")
            if not number.isdigit():
                continue
            rows[int(number)] = text
            if pending is not None:
                documents.append((pending, int(number)))
                pending = None
    return rows, documents


def holds(text: str, printed: float, numbers_in) -> bool:
    """Whether a row holds the printed number (in size; the sign is the reader's matter). Pure."""
    return any(abs(abs(number) - abs(printed)) < 1e-6 for number in numbers_in(text))


def words_scale(text: str, reader) -> set[str]:
    """The scales named by words in a row, by the reader's patterns. Pure."""
    found = set()
    match = reader.SCALE.search(text)
    if match:
        word = next((group for group in match.groups() if group), "thousands").lower()
        found.add("thousands" if word == "000" else word if word.endswith("s") else word + "s")
    more = reader.SCALE_MORE.search(text)
    if more:
        word = next(group for group in more.groups() if group).lower()
        found.add("thousands" if word == "000" else word + "s")
    return found


def eps_scale(net_income: float, eps: float, shares: float) -> str | None:
    """W3: the one scale s for which net income x s / shares lies within a factor of 3 of the earnings per share; None if none or the numbers do not allow a test. Pure."""
    if not net_income or not shares or abs(eps) < 0.01 or (net_income < 0) != (eps < 0):
        return None
    fits = [scale for scale, factor in SCALES.items() if abs(math.log10(abs(net_income) * factor / shares) - math.log10(abs(eps))) < math.log10(3)]
    return fits[0] if len(fits) == 1 else None


def one(scales) -> str | None:
    known = {scale for scale in scales if scale in SCALES}
    return known.pop() if len(known) == 1 else None


def evidence_for(rows: dict[int, str], row: int, item: str, reader, agents: list[dict], reader_rows: list[tuple[int, str, str]], shares: float | None, exclude_own: bool) -> tuple[dict[str, str | None], tuple[int, int, str]]:
    """({kind: scale or None} for the kinds of ORDER, (first row, last row, kind) of the extent). Pure. exclude_own: leave out the value's own row (for the validation)."""
    heading_row, kind = None, "none"
    for number in range(row, max(row - MAX_UP, 0) - 1, -1):
        text = rows.get(number, "")
        if len(text) < 160:
            for name, pattern in reader.HEADINGS.items():
                if pattern.match(text) and not re.search(r"\d", reader.YEAR.sub("", reader.MONTH_WORDS.sub("", text))):
                    heading_row, kind = number, name
                    break
        if heading_row is not None:
            break
    first = heading_row if heading_row is not None else max(row - 60, 1)
    last = first + MAX_EXTENT
    for number in range(first + 1, first + MAX_EXTENT + 1):
        text = rows.get(number, "")
        if number > row and len(text) < 160 and any(pattern.match(text) and not re.search(r"\d", reader.YEAR.sub("", reader.MONTH_WORDS.sub("", text))) for pattern in reader.HEADINGS.values()):
            last = number - 1
            break
    found: dict[str, str | None] = dict.fromkeys(ORDER)
    own = rows.get(row, "")
    found["E1"] = None if exclude_own else one(words_scale(own, reader))
    near = [rows.get(number, "") for number in range(max(first - 5, 1), row + 1) if number != row]
    found["E2w"] = one(scale for text in near if len(text) <= MAX_WORD_ROW for scale in words_scale(text, reader))
    found["E2a"] = one(answer["scale"] for answer in agents if first <= answer["row"] <= last and answer["row"] != row)
    found["E2r"] = one(scale for number, _item, scale in reader_rows if first <= number <= last and number != row)
    block = [rows.get(number, "") for number in range(max(first - 5, 1), last + 1)]
    if any(UNITS_WORDS.search(text) for text in block if len(text) <= MAX_WORD_ROW) and not any(LARGER_WORDS.search(text) for text in block if len(text) <= MAX_WORD_ROW and (UNITS_WORDS.search(text) or reader.SCALE.search(text) or reader.SCALE_MORE.search(text))):
        found["U"] = "units"
    cents_rows = sum(1 for number in range(first, last + 1) if number != row or not exclude_own for text in (rows.get(number, ""),) if len(text) < 300 and not NOT_AN_AMOUNT_ROW.search(text) and CENTS.search(text))
    found["W2"] = "units" if cents_rows >= 2 else None
    found["C"] = one([found[name] for name in ("E2w", "E2a", "E2r", "U") if found[name] is not None]) if any(found[name] is not None for name in ("E2w", "E2a", "E2r", "U")) and len({found[name] for name in ("E2w", "E2a", "E2r", "U") if found[name] is not None}) == 1 else None
    if item == "net_income" and shares:
        own_numbers = reader.numbers_in(own)
        for number in range(row + 1, min(row + 41, last + 1)):
            text = rows.get(number, "")
            if EPS_ROW.search(text) and not re.search(r"dilut", text, re.I):
                eps_numbers = reader.numbers_in(EPS_ROW.split(text, 1)[-1])
                if eps_numbers and own_numbers:
                    found["W3"] = eps_scale(own_numbers[0], eps_numbers[0], shares)
                break
    return found, (first, last, kind)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--write", action="store_true", help="write SCALES_TABLE")
    parser.add_argument("--overwrite", action="store_true", help="replace SCALES_TABLE; only the person running the program decides this")
    arguments = parser.parse_args(argv)
    if arguments.write and SCALES_TABLE.exists() and not arguments.overwrite:
        print(f"refused | the table exists | {SCALES_TABLE.relative_to(PROJECT)}")
        return 2
    builder = load("build_measure_tables")
    reader = load("read_values_from_report_text")
    companies = builder.covered_companies()
    wanted = {company for company, about in companies.items() if about["data_path"] == "report text"}
    corrections = list(builder.read_table(builder.CORRECTIONS)) if builder.CORRECTIONS.is_file() else []
    values = builder.text_values(builder.TEXT_RUN, wanted, corrections)
    read_again_folder = builder.LIABILITIES_READ_AGAIN
    with open(read_again_folder / "chosen values.tsv", encoding="utf-8", newline="") as handle:
        chosen = [row for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\") if row["cik"] in wanted]
    reports_again = {row["cik"]: row["address"].rsplit("/", 1)[-1].removesuffix(".txt") for row in builder.read_table(read_again_folder / "reports read.tsv") if row["outcome"] == "read"}
    values = values + builder.values_read_again(chosen, reports_again, values)[0]
    shares = {row["cik"]: float(row["number_as_printed"]) for row in chosen if row["item"] == "shares" and row["number_as_printed"].replace(".", "", 1).isdigit()}
    candidates: dict[str, list[dict]] = defaultdict(list)
    with open(read_again_folder / "candidate rows.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\"):
            if row["cik"] in wanted and row["item"] != "shares":
                candidates[row["cik"]].append(row)
    by_company: dict[str, list[dict]] = defaultdict(list)
    for value in values:
        by_company[value["company_number"]].append(value)
    counts, validation, table_rows = Counter(), Counter(), []
    for company in sorted(by_company, key=int):
        path = TEXTS / f"{company}.txt"
        if not path.is_file():
            counts["values of companies without a text on disk"] += len(by_company[company])
            continue
        rows, documents = read_text(path)
        starts: dict[str, list[int]] = defaultdict(list)
        for kind, first_row in documents:
            starts[kind].append(first_row)
        reader_rows = []   # (row of the text, item, scale) of the candidate rows of the reading of 2026-12-01 that hold words on the scale
        for candidate in candidates.get(company, []):
            for first_row in starts.get(candidate["document"], []):
                number = first_row + int(candidate["position"])
                if candidate["row"][:40] and candidate["row"][:40].split()[0:3] == rows.get(number, "")[:200].split()[0:3]:
                    reader_rows.append((number, candidate["item"], candidate["scale"]))
                    break
        agents = [{"row": value["row"], "scale": value["scale"]} for value in by_company[company] if value["source"] == "spot check by an agent" and value.get("row") and value["scale"] in SCALES]
        for value in by_company[company]:
            if value["number"] is None:
                continue
            source = "agent" if value["source"] == "spot check by an agent" else ("text run" if value["source"].startswith("accepted") else "read again")
            row = None
            if value.get("row") and holds(rows.get(value["row"], ""), value["number"], reader.numbers_in):
                row = value["row"]
            elif value.get("row_text"):
                for candidate in candidates.get(company, []):
                    if candidate["item"] == value["item"] and candidate["row"] == value["row_text"]:
                        for first_row in starts.get(candidate["document"], []):
                            number = first_row + int(candidate["position"])
                            if holds(rows.get(number, ""), value["number"], reader.numbers_in):
                                row = number
                                break
                    if row is not None:
                        break
            if row is None:
                counts[f"values not located in the text | {source}"] += 1
                continue
            known = value["scale"] in SCALES and not value.get("scale_from_another_row")
            found, (first, last, kind) = evidence_for(rows, row, value["item"], reader, agents, reader_rows, shares.get(company), exclude_own=known)
            if known:   # validation: every kind against the known scale, without the value's own row
                for name in ORDER[1:]:
                    if found[name] is not None:
                        validation[(source, name, "agrees" if found[name] == value["scale"] else f"DIFFERS ({found[name]} for {value['scale']})")] += 1
                continue
            counts[f"values without a scale of their own | {source}"] += 1
            table_rows.append({"company_number": company, "source": source, "item": value["item"], "year": value["year"], "number_as_printed": f"{value['number']:.15g}", "scale_of_its_own": value["scale"],
                               "row_in_the_text": row, "statement": kind, "statement_rows": f"{first}-{last}", "evidence": "", "scale_found": "",
                               "all_evidence": "; ".join(f"{name} {found[name]}" for name in ORDER if found[name])})
            table_rows[-1]["found"] = found
    adopted = [name for name in ORDER if not any(key[1] == name and key[2].startswith("DIFFERS") for key in validation) and (name in ADOPTED_DEFAULT or sum(count for key, count in validation.items() if key[1] == name) >= 30)]
    for entry in table_rows:
        found = entry.pop("found")
        for name in ORDER:
            if name in adopted and found[name] is not None:
                entry["evidence"], entry["scale_found"] = name, found[name]
                break
        counts[f"values without a scale of their own | scale found by {entry['evidence'] or 'none'}"] += 1
        if entry["scale_found"]:
            counts[f"values without a scale of their own | scale found | {entry['scale_found']}"] += 1
    for key, count in sorted(validation.items()):
        print("validation | " + " | ".join(key) + f" | {count}")
    print("kinds of evidence used (none of them disagreed with a known scale, and the kinds U, W2, W3 were tested on at least 30 values) | " + " ".join(adopted))
    for label, count in sorted(counts.items()):
        print(f"{label} | {count}")
    if arguments.write:
        SCALES_TABLE.parent.mkdir(parents=True, exist_ok=True)
        with open(SCALES_TABLE, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, ["company_number", "source", "item", "year", "number_as_printed", "scale_of_its_own", "row_in_the_text", "statement", "statement_rows", "evidence", "scale_found", "all_evidence"], delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(table_rows)
        print(f"written | {SCALES_TABLE.relative_to(PROJECT)} | rows {len(table_rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

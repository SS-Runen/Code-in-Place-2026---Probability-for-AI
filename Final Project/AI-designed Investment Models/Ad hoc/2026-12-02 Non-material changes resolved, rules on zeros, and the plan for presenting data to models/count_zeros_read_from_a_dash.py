#!/usr/bin/env python3
"""Counts the zeros in the tables of values read from report text, and how many of them the program reader read from a dash that stands alone in a column.

Written by the AI (Claude Fable 5.2) on 2026-12-02 for the student's ruling of 16:37:43 (decision record, entry 533): a zero may stand only where a source states it. `General tools/read_values_from_report_text.py`
reads a dash that stands alone in a column as 0 (a nil in a statement). This program reads tables and writes nothing. Counts are of both sides of the master split together: they are counts of marks in
report texts, not of outcomes. Output: labels and data only.

Z1  `Processed data/Tables of measures/company values from report text.tsv`: rows whose number is 0, by source.
Z2  the values that the two program readers accepted (`Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/accepted values.tsv`) with the number 0: whether the row text holds the zero as a
    dash that stands alone, as a digit 0, or both (the reader's own tokens: a token at whose place a dash stands is a dash).
Z3  the same for the chosen values of the three readings of 2026-12-01 that the tables use (`Processed data/Values from report text/<reading>/chosen values.tsv`).
Z4  the main company table: rows with a value placed from report text (column values_read_from_report_text), and how many of the placed values are 0.
"""
import csv
import importlib.util
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
spec = importlib.util.spec_from_file_location("read_values_from_report_text", PROJECT / "General tools" / "read_values_from_report_text.py")
reader = importlib.util.module_from_spec(spec)
sys.modules["read_values_from_report_text"] = reader
spec.loader.exec_module(reader)


def rows_of(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def kind_of_zero(row_text: str) -> str:
    """How the zeros of a row are printed, by the reader's own tokens: 'a dash', 'a digit 0', 'both', or 'no zero token in the kept text' (the table keeps at most 300 characters of a row)."""
    cleaned, tokens = reader.tokens_in(row_text)
    marks = {("a dash" if cleaned[place] in "-–—" else "a digit 0") for value, place in tokens if value == 0}
    return "both" if len(marks) == 2 else next(iter(marks)) if marks else "no zero token in the kept text"


values = list(rows_of(PROJECT / "Processed data" / "Tables of measures" / "company values from report text.tsv"))
zero = [row for row in values if row["number_with_its_sign"].strip() != "" and float(row["number_with_its_sign"]) == 0]
print(f"Z1 | rows of the table of values read from report text | {len(values)} | with the number 0 | {len(zero)}")
for source, count in sorted(Counter(row["source"] for row in zero).items()):
    print(f"Z1 | with the number 0, by source | {source} | {count}")

accepted = [row for row in rows_of(PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "spot checks" / "accepted values.tsv") if row["number"].strip() != "" and float(row["number"]) == 0]
print(f"Z2 | values accepted by the two program readers with the number 0 | {len(accepted)}")
for kind, count in sorted(Counter(kind_of_zero(row["row"]) for row in accepted).items()):
    print(f"Z2 | by how the row prints its zero | {kind} | {count}")

for reading in ("first years read on 2026-12-01", "current liabilities read on 2026-12-01", "liabilities read again on 2026-12-01"):
    path = PROJECT / "Processed data" / "Values from report text" / reading / "chosen values.tsv"
    if not path.is_file():
        print(f"Z3 | {reading} | no table of chosen values")
        continue
    chosen = list(rows_of(path))
    zeros = [row for row in chosen if row["number_as_printed"].strip() != "" and float(row["number_as_printed"]) == 0]
    print(f"Z3 | {reading} | chosen values {len(chosen)} | with the number 0 | {len(zeros)}")
    for kind, count in sorted(Counter(kind_of_zero(row["row"]) for row in zeros).items()):
        print(f"Z3 | {reading} | by how the row prints its zero | {kind} | {count}")

placed_rows = placed_values = placed_zero = 0
columns = {"C02": "C02_total_assets", "C03": "C03_equity", "H03": "H03_total_liabilities", "C17": "C17_current_liabilities", "C18": "C18_noncurrent_liabilities"}
for row in rows_of(PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"):
    names = row["values_read_from_report_text"].split()
    if not names:
        continue
    placed_rows += 1
    for name in names:
        column = columns.get(name)
        if column and row[column] != "":
            placed_values += 1
            placed_zero += float(row[column]) == 0
print(f"Z4 | rows of the company table with a value placed from report text | {placed_rows} | placed values of C02, C03, H03, C17, C18 | {placed_values} | of these 0 | {placed_zero}")

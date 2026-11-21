"""Writes the column list of the Oregon training copies as a Markdown file.

Sources: the schema files (stored type, variable label, value labels), the build record split_files.csv (rows per side)
and the training copies (count of present values per column, read in bounded chunks through health_data).
No test copy is read. No value of any column is tabulated: only whether a cell is present.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import pandas as pd

import health_data as hd

DATASET = "oregon_health_insurance"
OUT = HERE / "Oregon training copies - column list.md"
MAX_VALUE_LABELS_SHOWN = 12   # longer code lists are cut, with the number of codes stated


def present_in_chunk(chunk) -> dict:
    """Cells with a value, per column. A number is present if it is not missing; a text is present if it is not empty. Pure.

    Corrected on 2026-11-19: the first version used notna() for every column. The loader reads an empty text cell
    as an empty text, not as a missing value, so empty cells of the 12 text columns were counted as present.
    """
    out = {}
    for c in chunk.columns:
        s = chunk[c]
        if pd.api.types.is_numeric_dtype(s.dtype):
            out[c] = int(s.notna().sum())
        else:
            out[c] = int((s.notna() & (s.astype("str").str.strip() != "")).sum())
    return out


def present_counts(name: str) -> tuple[dict, int]:
    """Present cells per column and the row count of a training copy, chunk by chunk."""
    total, rows = Counter(), 0
    for chunk in hd.iter_training(DATASET, name):
        total.update(present_in_chunk(chunk))
        rows += len(chunk)
    return dict(total), rows


def codes_text(codes: dict) -> str:
    """Value labels as 'code = label; ...'. Pure."""
    items = [f"{k} = {v}" for k, v in codes.items()]
    shown = "; ".join(items[:MAX_VALUE_LABELS_SHOWN])
    return shown if len(items) <= MAX_VALUE_LABELS_SHOWN else f"{shown}; ... ({len(items)} codes in all)"


def cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


with open(hd.SPLITS / "split_files.csv", newline="", encoding="utf-8") as fh:
    recs = [r for r in csv.DictReader(fh) if r["dataset"] == DATASET and r["role"] == "data copy"]
names = [Path(r["path"]).name for r in recs if r["split"] == "training"]
rows_side = {(Path(r["path"]).name, r["split"]): int(r["rows"]) for r in recs}

lines = ["# Oregon Health Insurance Experiment: column list of the training copies", "",
         "Made by `make_oregon_column_list.py` from the schema files, the build record and the training copies. No test copy was read.",
         "\"Present\" is the number of training rows with a value in the column; an empty cell is a missing value.",
         "Corrected on 2026-11-19: in the first version, empty cells of the 12 text columns (return mode and language of the three mail surveys; party and status codes of the voting file) were counted as present. The numbers of all other columns are unchanged.", "",
         "| File | Training rows | Test rows (locked) | Columns |", "|---|---|---|---|"]
tables = []
for name in names:
    sc = hd.schema(DATASET, name)
    counts, rows = present_counts(name)
    assert rows == rows_side[(name, "training")]
    lines.append(f"| `{name}` | {rows:,} | {rows_side[(name, 'test')]:,} | {len(sc['columns'])} |")
    sets = sc.get("value_labels", {})
    t = ["", f"## `{name}`", "", f"Source file: `{sc['source_file']}`. Training rows: {rows:,}.", "",
         "| # | Column | Stored type | Present | Label in the file | Codes |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(sc["columns"], 1):
        codes = sets.get(c.get("value_label_set"), {})
        t.append(f"| {i} | `{c['name']}` | {c['dtype']} | {counts[c['name']]:,} | {cell(c.get('label', ''))} | {cell(codes_text(codes))} |")
    tables += t
OUT.write_text("\n".join(lines + tables) + "\n", encoding="utf-8")
print("files", len(names), "lines", len(lines + tables))

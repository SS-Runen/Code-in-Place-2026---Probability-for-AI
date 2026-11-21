"""Second count of what list_effectiveness_measures.py reports, with the csv module only.

Reads effectiveness_measures.csv (the list with the first counts) and the training copies as plain text.
It does not use pandas or health_data, so a mistake in how those read a file would show as a difference.
Counts: rows per file; non-empty cells per listed column; cells of text columns that hold only a dot; group sizes of the design columns.
No value of an outcome is tabulated. Columns whose count is withheld by the first script (measures.WITHHOLD) are not compared and not printed.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRAINING = HERE.parent.parent / "Data splits" / "training"
SCHEMAS = HERE.parent.parent / "Data splits" / "schemas"
MAX_ROWS = 1_000_000   # most rows read from one file
# Fixed-width fields of the NHANES mortality file used here: name -> (first, last), counted from 1 (see the pipeline's NHANES_MORT_FIELDS).
MORT_FIELDS = {"seqn": (1, 6), "eligstat": (15, 15), "mortstat": (16, 16), "ucod_leading": (17, 19), "diabetes": (20, 20), "hyperten": (21, 21),
               "permth_int": (43, 45), "permth_exm": (46, 48)}


def is_present(text: str, fixed_width: bool) -> bool:
    """A cell is present if it is not empty. In the fixed-width file a lone '.' also means missing (the loader's rule). Pure."""
    t = text.strip()
    return t != "" and not (fixed_width and t == ".")


def canon(text: str) -> str:
    """'1.0' -> '1'. Pure."""
    try:
        v = float(text)
    except ValueError:
        return text if text != "" else "missing"
    return str(int(v)) if v == int(v) else text


def rows_of(dataset: str, name: str):
    """Rows of a training copy as dicts, streamed."""
    path = TRAINING / dataset / name
    if name.endswith(".dat"):
        with open(path, encoding="ascii") as fh:
            for i, line in enumerate(fh):
                if i >= MAX_ROWS:
                    raise SystemExit(f"STOP: more than {MAX_ROWS} rows in {path}")
                yield {k: line[a - 1:b] for k, (a, b) in MORT_FIELDS.items()}
        return
    with open(path, newline="", encoding="utf-8") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            if i >= MAX_ROWS:
                raise SystemExit(f"STOP: more than {MAX_ROWS} rows in {path}")
            yield row


with open(HERE / "effectiveness_measures.csv", newline="", encoding="utf-8") as fh:
    listed = list(csv.DictReader(fh))
by_file: dict = defaultdict(list)
for r in listed:
    by_file[(r["dataset"], r["file"])].append(r)

DESIGN = {  # (dataset, file) -> design columns whose group sizes are recounted
    ("uganda_hiv_retesting", "aim3trial_final.csv"): ["studygroup"],
    ("in_it_to_quit", "I2Q_Tables_Data.csv"): ["treatment"],
    ("cares_philippines", "cares6m.combined4_preanalysis.csv"): ["group3"],
    ("cares_philippines", "cares1yr_preanalysis.csv"): ["group3"],
    ("illinois_wellness", "participation.csv"): ["treat"], ("illinois_wellness", "biometrics.csv"): ["treat"], ("illinois_wellness", "claims.csv"): ["treat"],
    ("illinois_wellness", "firm_admin.csv"): ["treat"], ("illinois_wellness", "marathon.csv"): ["treat"], ("illinois_wellness", "online_surveys.csv"): ["treat"],
    ("oregon_health_insurance", "oregonhie_descriptive_vars.csv"): ["treatment", "numhh_list"],
    ("kenya_malaria_subsidy", "ACT_AllMain_FINAL_pub.csv"): ["coartemprice", "rdt_any"],
    ("rand_hie_extract", "RandHIE.csv"): ["coins"],
    ("nhanes_2017_2018", "NHANES_2017_2018_MORT_2019_PUBLIC.dat"): ["eligstat"],
}

checked = differ = withheld = 0
print("=== present cells per listed column: first count against this count")
for (dataset, name), items in by_file.items():
    cols = [r["column"] for r in items]
    present: Counter = Counter()
    dots: Counter = Counter()
    groups: Counter = Counter()
    schema = json.loads((SCHEMAS / dataset / (name + ".schema.json")).read_text(encoding="utf-8"))
    types = {c["name"]: c["dtype"] for c in schema.get("columns", [])}   # text columns are the ones stored as str
    design = DESIGN.get((dataset, name))
    n = 0
    for row in rows_of(dataset, name):
        n += 1
        for c in cols:
            if is_present(row[c], name.endswith(".dat")):
                present[c] += 1
            if row[c].strip() == "." and not name.endswith(".dat") and types.get(c) == "str":
                dots[c] += 1
        if design:
            groups[tuple(canon(row[c].strip()) for c in design)] += 1
    withheld += sum(r["present"] == "" for r in items)   # counts the first script does not write; they are not compared and not printed
    bad = [(r["column"], r["present"], present[r["column"]]) for r in items if r["present"] != "" and int(r["present"]) != present[r["column"]]]
    bad += [(r["column"], "dots", r["cells_holding_only_a_dot"], dots[r["column"]]) for r in items if int(r["cells_holding_only_a_dot"]) != dots[r["column"]]]
    rows_bad = int(items[0]["training_rows"]) != n
    checked += len(items)
    differ += len(bad)
    print(dataset, name, "rows", n, "rows equal", not rows_bad, "columns", len(items), "different", len(bad), bad[:5])
    if design:
        print("   groups", design, sorted(groups.items()))
print("=== result")
print("columns listed", checked, "compared", checked - withheld, "not compared because the count is withheld", withheld, "different", differ)
sys.exit(1 if differ else 0)

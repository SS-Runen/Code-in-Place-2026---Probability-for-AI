"""Read access to the split data, and controlled randomness, for analysis code.

Data
    files()                          table of the copies (dataset, side, name, rows)
    load_training(dataset, name)     training copy as one table, with the stored types of the original;
                                     refused if the table is larger than max_cells
    iter_training(dataset, name)     the same rows in chunks of bounded size
    load_test(dataset, name)         test copy; refused until open_test_set.py has logged an opening
    schema(dataset, name)            column types, variable labels, value labels, source file
    labels(dataset, name)            (variable labels, value labels per variable)
    missing_codes(dataset, name)     Stata extended missing codes (.a to .z) of the training copy
    training_rows(dataset, name)     row map of the training copy
    stata_days_to_dates(series)      Stata day numbers -> dates

Randomness
    analysis_seed(purpose)           a whole number fixed by the purpose text
    analysis_rng(purpose)            a numpy random generator started from that number
    Every random step of an analysis (a bootstrap, a shuffle, starting values of a fit) takes its
    generator from analysis_rng and names its purpose. The result of the step then depends on
    the purpose text alone: not on the clock, not on the order in which steps run, and not on
    any global random state. No other source of randomness is used.

Memory
    load_training holds one whole table in memory, so it first works out rows x columns from the
    build records and refuses a table above max_cells (default MAX_LOAD_CELLS). Larger tables are
    read with iter_training, whose chunks hold at most MAX_CHUNK_CELLS cells.

Rule: analysis code reads data only through this module. It does not open "Data downloads",
because the original files hold the test rows as well.

Use from a notebook:
    import sys; sys.path.append("<path to>/Healthcare interventions/Comparison of Aggregate Health Metrics/Data pipeline")
    import health_data as hd
    df = hd.load_training("oregon_health_insurance", "oregonhie_inperson_vars.csv")
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterator

import numpy as np
import pandas as pd

SPLITS = Path(__file__).resolve().parent.parent / "Data splits"
_SIDE_DIR = {"training": "training", "test": "test (locked)"}

MAX_LOAD_CELLS = 25_000_000   # cells of a table that load_training returns whole (about 200 MB of numbers)
MAX_CHUNK_CELLS = 1_000_000   # cells of one chunk of iter_training
# The one place where the seed of analysis randomness is set. Text, hashed together with a purpose.
ANALYSIS_SEED_TEXT = "healthcare-interventions-analysis-v1"


def analysis_seed(purpose: str, seed_text: str = ANALYSIS_SEED_TEXT) -> int:
    """A whole number below 2**64 fixed by (seed_text, purpose). Pure."""
    if not purpose or not purpose.strip():
        raise ValueError("a purpose is required, for example 'bootstrap of the Oregon score'")
    return int(hashlib.sha256(f"{seed_text}|{purpose}".encode("utf-8")).hexdigest()[:16], 16)


def analysis_rng(purpose: str, seed_text: str = ANALYSIS_SEED_TEXT) -> np.random.Generator:
    """A new random generator whose stream is fixed by (seed_text, purpose)."""
    return np.random.default_rng(analysis_seed(purpose, seed_text))


def files() -> pd.DataFrame:
    """One row per data copy: dataset, side, file name, rows, source file."""
    f = pd.read_csv(SPLITS / "split_files.csv", dtype="str", keep_default_na=False)
    f = f[f.role == "data copy"].copy()
    f["name"] = f.path.map(lambda p: Path(p).name)
    return f[["dataset", "split", "name", "rows", "source_file"]].reset_index(drop=True)


def schema(dataset: str, name: str) -> dict:
    """The schema file of a copy: source, stored types, labels."""
    return json.loads((SPLITS / "schemas" / dataset / (name + ".schema.json")).read_text(encoding="utf-8"))


def shape(side: str, dataset: str, name: str) -> tuple[int, int]:
    """(rows, columns) of a copy, from the build records, without reading the data."""
    f = files()
    row = f[(f.dataset == dataset) & (f.name == name) & (f.split == side)]
    if len(row) != 1:
        raise KeyError(f"no {side} copy named {name} in dataset {dataset}")
    sc = schema(dataset, name)
    if "columns" in sc:
        cols = len(sc["columns"])
    elif "fields_first_last_from_1" in sc:
        cols = len(sc["fields_first_last_from_1"])
    else:
        cols = sc["header_line"].count(",") + 1
    return int(row.rows.iloc[0]), cols


def _fixed_width(raw: pd.DataFrame, markers: list[str]) -> pd.DataFrame:
    """Text fields of a fixed-width chunk as numbers; the missing markers become missing values. Pure."""
    return raw.apply(lambda s: pd.to_numeric(s.str.strip().mask(s.str.strip().isin(markers))))


def _reader(side: str, dataset: str, name: str, chunk_rows: int | None):
    """(reader or table, converter) for a copy. With chunk_rows the first item iterates over chunks."""
    sc = schema(dataset, name)
    path = SPLITS / _SIDE_DIR[side] / dataset / name
    if sc["copy_format"] == "CSV of stored values":
        # Stored values of a Stata or SAS transport file: codes, not labels; day numbers, not dates.
        dtypes = {c["name"]: c["dtype"] for c in sc["columns"]}
        numeric = [n for n, t in dtypes.items() if t != "str"]
        return pd.read_csv(path, dtype=dtypes, keep_default_na=False, na_values={n: [""] for n in numeric},
                           encoding="utf-8", chunksize=chunk_rows), (lambda d: d)
    if "fields_first_last_from_1" in sc:
        # Fixed-width text (NHANES linked mortality file): positions from the NCHS read-in program.
        fields = sc["fields_first_last_from_1"]
        markers = sc["missing_markers"]
        return pd.read_fwf(path, colspecs=[(a - 1, b) for _, a, b in fields], names=[n for n, _, _ in fields],
                           header=None, dtype="str", keep_default_na=False, chunksize=chunk_rows), (lambda d: _fixed_width(d, markers))
    return pd.read_csv(path, chunksize=chunk_rows), (lambda d: d)   # a text file copied line by line


def _load(side: str, dataset: str, name: str, max_cells: int) -> pd.DataFrame:
    rows, cols = shape(side, dataset, name)
    if rows * cols > max_cells:
        raise MemoryError(f"{dataset}/{name} has {rows} rows x {cols} columns = {rows * cols} cells, above max_cells={max_cells}. "
                          f"Read it in chunks with iter_training, or pass a larger max_cells on purpose.")
    table, convert = _reader(side, dataset, name, None)
    return convert(table)


def load_training(dataset: str, name: str, max_cells: int = MAX_LOAD_CELLS) -> pd.DataFrame:
    """The training copy as one table. Refused (MemoryError) if rows x columns is above max_cells."""
    return _load("training", dataset, name, max_cells)


def iter_training(dataset: str, name: str, chunk_cells: int = MAX_CHUNK_CELLS) -> Iterator[pd.DataFrame]:
    """The training copy in chunks of at most chunk_cells cells, in the order of the file."""
    rows, cols = shape("training", dataset, name)
    reader, convert = _reader("training", dataset, name, max(1, chunk_cells // max(1, cols)))
    with reader:
        for chunk in reader:
            yield convert(chunk)


def opening_log() -> pd.DataFrame:
    """The log of test-set openings (empty until the student opens one)."""
    return pd.read_csv(SPLITS / "test_set_opening_log.csv", dtype="str", keep_default_na=False)


def load_test(dataset: str, name: str, max_cells: int = MAX_LOAD_CELLS) -> pd.DataFrame:
    """The test copy as one table. Refused (PermissionError) until an opening of the dataset is logged."""
    if dataset not in set(opening_log().dataset):
        raise PermissionError(
            f"The test set of '{dataset}' is locked. Opening it is the student's decision and is done "
            f"once, with open_test_set.py, which writes the opening into test_set_opening_log.csv.")
    return _load("test", dataset, name, max_cells)


def labels(dataset: str, name: str) -> tuple[dict, dict]:
    """(variable labels, value labels per variable) from the schema."""
    sc = schema(dataset, name)
    cols = sc.get("columns", [])
    sets = sc.get("value_labels", {})
    variable_labels = {c["name"]: c.get("label", "") for c in cols}
    value_labels = {c["name"]: sets[c["value_label_set"]] for c in cols if c.get("value_label_set") in sets}
    return variable_labels, value_labels


def missing_codes(dataset: str, name: str) -> pd.DataFrame:
    """Stata extended missing codes of the training copy: orig_row, variable, code."""
    path = SPLITS / _SIDE_DIR["training"] / dataset / (name + ".missing_codes.csv")
    if not path.exists():
        return pd.DataFrame(columns=["orig_row", "variable", "code"])
    return pd.read_csv(path, dtype={"orig_row": "int64", "variable": "str", "code": "str"}, keep_default_na=False)


def training_rows(dataset: str, name: str) -> pd.DataFrame:
    """Row map of the training copy: the original row number, unit and stratum of each of its rows, in order."""
    m = pd.read_csv(SPLITS / "row_maps" / dataset / (name + ".rows.csv"),
                    dtype={"orig_row": "int64", "unit_id": "str", "stratum": "str", "split": "str"}, keep_default_na=False)
    return m[m.split == "training"].reset_index(drop=True)


def stata_days_to_dates(days: pd.Series) -> pd.Series:
    """Stata %td / %d values count days from 1960-01-01. Pure."""
    return pd.Timestamp("1960-01-01") + pd.to_timedelta(days, unit="D")

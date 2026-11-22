#!/usr/bin/env python3
"""Training/test split pipeline for the healthcare data (final project, Probability for AI).

Commands
    baseline   record the SHA-256 of every original file (append-only)
    build      write training and test copies, row maps, unit tables, schemas and file tags
    verify     run every check again; exit status 1 if any check fails

A hash mismatch warns and does not stop for good (decision record, entries 174 and 176; added 2026-11-22)
    The build first compares every original file with its recorded SHA-256 (checks O1 and O2). Where a file differs,
    the build prints a warning and asks for the person's confirmation: a question that is answered by typing yes or
    no (confirmation.py beside this file). On yes it builds the copies from the files as they are now, and its own
    checks then report the mismatch in the build's summary. On no, and where no answer can be read (a run without a
    terminal), it ends with exit status 2 and has written nothing. No option answers the question ahead. Before the
    question, each original file that differs is described in a line that begins with "confirmation context": its
    recorded SHA-256, its SHA-256 now, its size and date, and its rows and columns as they are now (decision record,
    entry 177: the checks include the summaries of the files). A failed
    check of the originals that is not about a hash (O3, a data file without a tag) stops the build as before.
    "verify" only reports: it prints a FAIL line and stops nothing.

Safeguards built into the code
    - Originals are opened for reading only.
    - Every output path is checked to lie inside the splits folder and outside the originals folder.
    - Output files are created in exclusive mode ("x"): an existing file is never overwritten.
    - The pipeline has no delete and no rename operation.

Randomness
    The pipeline uses no random number generator, no clock and no built-in hash() to decide
    anything. The side of a unit (training or test) is a pure function of four explicit inputs:
    the salt, the dataset name, the unit id, and the set of units in its stratum. The salt and the
    test share are the constants SALT, TEST_NUM and TEST_DEN below; every function that needs them
    receives them as arguments.

Memory
    No file is ever held in memory as a whole table. Tables are read, written and compared in
    chunks of at most MAX_CHUNK_CELLS cells; text files are streamed line by line. What is held
    whole is small per row (key columns, row map, unit table), and its size is bounded by the
    explicit limits MAX_ROWS_PER_FILE, MAX_ROWS_PER_DATASET, MAX_COLUMNS, MAX_LINE_BYTES and
    MAX_ORIGINAL_FILES, which are enforced before any data is read. A file beyond a limit stops
    the pipeline. Measured on 2026-11-19: build and verify of all nine datasets peak at about
    0.4 GB, most of it the key tables of the largest dataset (519,569 rows over nine files).
    At the limit of MAX_ROWS_PER_DATASET rows the same tables would take roughly 0.8 GB.

Run with Python's isolated flag, so that no code is imported from the data folders:
    python -I split_pipeline.py verify

The rules, and the reasons for each choice of unit, are in README.md beside this file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator

import numpy as np
import pandas as pd
from pandas.io.stata import StataMissingValue, StataReader

SPLIT_VERSION = 1
# The one place where the split's seed is set. It is text, hashed together with each unit id.
SALT = "healthcare-interventions-split-v1"
# Test share of the units in each stratum, as an exact fraction (1/5 = 20%).
TEST_NUM, TEST_DEN = 1, 5
TRAIN, TEST = "training", "test"
SIDE_DIR = {TRAIN: "training", TEST: "test (locked)"}
MANIFEST_NAME = "Download manifest.md"  # a record that changes over time; not hashed

# Explicit resource limits (see "Memory" above). One cell of a numeric table takes 8 bytes or
# less, so a chunk of numbers takes at most about 8 MB; text cells take more.
MAX_CHUNK_CELLS = 1_000_000      # cells of one table chunk held in memory at a time
MAX_ROWS_PER_FILE = 500_000      # rows of one data file (key columns and row map are held whole)
MAX_ROWS_PER_DATASET = 1_000_000 # rows of all files of one dataset together (their key tables are held together)
MAX_COLUMNS = 5_000              # columns of one data file
MAX_LINE_BYTES = 1_000_000       # length of one line of a text file
MAX_ORIGINAL_FILES = 50_000      # files under the originals folder
HASH_BLOCK_BYTES = 1 << 20       # bytes read at a time when hashing a file

HERE = Path(__file__).resolve().parent
DEFAULT_DOWNLOADS = HERE.parent.parent / "Data downloads"   # the originals lie beside the method folder, shared by all analysis methods
DEFAULT_SPLITS = HERE.parent / "Data splits"

# First 16 hex digits of the SHA-256 recorded when each file arrived (download manifest and merge check).
HASHES_RECORDED_AT_DOWNLOAD = {
    "Chamie 2021 Uganda (Harvard Dataverse)/dataverse_files.zip": "4ca3ddb9da86cdb7",
    "NHANES 2017-2018 (CDC NCHS)/COT_J.xpt": "a36faa8b31578e4f",
    "NHANES 2017-2018 (CDC NCHS)/BIOPRO_J.xpt": "5bcd5722c1892883",
    "NHANES 2017-2018 (CDC NCHS)/NHANES_2017_2018_MORT_2019_PUBLIC.dat": "42989d4fe35754d6",
    "Illinois Workplace Wellness Study (GitHub)/illinois-wellness-data.zip": "da892c450534b221",
    "RAND HIE teaching extract (Rdatasets)/RandHIE.csv": "ee37d1f769532423",
    "Seguro Popular Mexico (Harvard Dataverse)/dataverse_files.zip": "9362d4d186992af2",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_AllMain_FINAL_pub.dta": "bfb795f7fa5c8d1f",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_BaselineMal_FINAL_pub.dta": "a5036e88916fc502",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_HHFollowUp_All_FINAL_pub.dta": "ca62cbd4b23d16a7",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_IllLvlMainWithMalProbs_FINAL_pub.dta": "4d114c8901df7293",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_MainPaperTables_REPLICATION.do": "7b113cc7fa63a5b9",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_NonProjectTxns_FINAL_pub.dta": "d88017fe3c09de7c",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_PharmLogPos_FINAL_pub.dta": "91b7f9f949bbf76a",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_WebAppendixH_REPLICATION.do": "2dd9f468dbdca4ab",
    "Kenya malaria subsidy (Harvard Dataverse)/ACT_WebAppendixM_REPLICATION.do": "ceb14a7337db474c",
    "Kenya malaria subsidy (Harvard Dataverse)/fdr_sharpened_qvalues.do": "9724b2aa85d078ae",
    "Kenya malaria subsidy (Harvard Dataverse)/Price Subsidies Dataverse/adofiles.zip": "a4d88f153ff7f5a8",
    "Kenya malaria subsidy (Harvard Dataverse)/Price Subsidies Dataverse/Price Subsidies Dataverse Files.zip": "57c7266d55ccb944",
    "Kenya malaria subsidy (Harvard Dataverse)/Price Subsidies Readme.pdf": "02b29bbfb9893467",
}

# Column positions (first, last; counted from 1) of the NHANES public-use linked mortality file,
# as given in the NCHS read-in program R_ReadInProgramAllSurveys.R (read on 2026-11-19).
NHANES_MORT_FIELDS = (
    ("seqn", 1, 6), ("eligstat", 15, 15), ("mortstat", 16, 16), ("ucod_leading", 17, 19),
    ("diabetes", 20, 20), ("hyperten", 21, 21), ("permth_int", 43, 45), ("permth_exm", 46, 48),
)

SUPPORTED_DTYPES = {"int8", "int16", "int32", "int64", "float32", "float64", "str"}


# --------------------------------------------------------------------------------------------
# Pure helpers (same input, same output; no file, clock or global state is touched)
# --------------------------------------------------------------------------------------------
def canon_int(x) -> str:
    """Identifier stored as a number (93703.0, '093703', 93703) -> the text '93703'. Pure."""
    f = float(x)
    if math.isnan(f) or not f.is_integer():
        raise ValueError(f"identifier is not a whole number: {x!r}")
    return str(int(f))


def n_test_units(n: int, num: int, den: int) -> int:
    """Number of test units in a stratum of n units: n*num/den rounded half up, in whole numbers. Pure."""
    return (2 * n * num + den) // (2 * den)


def unit_key(salt: str, dataset: str, unit_id: str) -> str:
    """The key that orders units inside a stratum: SHA-256 of 'salt|dataset|unit id'. Pure."""
    return hashlib.sha256(f"{salt}|{dataset}|{unit_id}".encode("utf-8")).hexdigest()


def assign_units(pairs: pd.DataFrame, dataset: str, salt: str, num: int, den: int) -> pd.DataFrame:
    """Put every unit on a side. Pure: the result depends only on the arguments.

    pairs    table with the columns unit_id and stratum; rows may repeat and may be in any order
    returns  one row per unit: unit_id, stratum, key_sha256, split, ordered by stratum and key

    Inside a stratum the units are ordered by unit_key(); the first n_test_units(n) are test units.
    """
    u = pairs[["unit_id", "stratum"]].drop_duplicates().reset_index(drop=True)
    if not u.unit_id.is_unique:
        raise SystemExit(f"STOP: {dataset}: a unit appears in more than one stratum")
    u["key_sha256"] = [unit_key(salt, dataset, x) for x in u.unit_id]
    u = u.sort_values(["stratum", "key_sha256", "unit_id"], kind="mergesort").reset_index(drop=True)
    rank = u.groupby("stratum").cumcount()
    size = u.groupby("stratum").unit_id.transform("size")
    u["split"] = np.where(rank < size.map(lambda n: n_test_units(int(n), num, den)), TEST, TRAIN)
    return u[["unit_id", "stratum", "key_sha256", "split"]]


def rows_per_chunk(columns: int, max_cells: int = MAX_CHUNK_CELLS) -> int:
    """Rows of a table chunk so that rows x columns stays within max_cells. Pure."""
    return max(1, max_cells // max(1, columns))


def check_limits(rows: int, columns: int, where: str,
                 max_rows: int = MAX_ROWS_PER_FILE, max_columns: int = MAX_COLUMNS) -> None:
    """Stop before any data is read if a file is larger than the explicit limits."""
    if rows > max_rows:
        raise SystemExit(f"STOP: {where}: {rows} rows is above the limit of {max_rows} rows per file")
    if columns > max_columns:
        raise SystemExit(f"STOP: {where}: {columns} columns is above the limit of {max_columns} columns per file")


def difference_summary(a: pd.DataFrame, b: pd.DataFrame) -> str:
    """Where two tables differ, without printing any value. Pure."""
    if list(a.columns) != list(b.columns):
        return "column names differ"
    if len(a) != len(b):
        return "row counts differ"
    for c in a.columns:
        if str(a[c].dtype) != str(b[c].dtype):
            return f"stored type differs in column {c}"
        x, y = a[c].reset_index(drop=True), b[c].reset_index(drop=True)
        n = int((~((x == y) | (x.isna() & y.isna()))).sum())
        if n:
            return f"first column that differs={c} cells that differ in it={n}"
    return "tables differ in a way this summary does not locate"


def promote_types(seen: dict[str, str], chunk: pd.DataFrame) -> dict[str, str]:
    """Combine the column types of one more chunk with those seen so far. Pure.

    A whole-number column that has a missing value somewhere is read as a float column in the
    chunks that hold the missing value. The stored type of the column is the common type.
    """
    out = dict(seen)
    for c in chunk.columns:
        t = str(chunk[c].dtype)
        if c not in out or out[c] == t:
            out[c] = t
        elif "str" in (out[c], t):
            raise SystemExit(f"STOP: column {c} is text in one part of the file and a number in another")
        else:
            out[c] = str(np.result_type(np.dtype(out[c]), np.dtype(t)))
    return out


def cast_chunk(chunk: pd.DataFrame, dtypes: dict[str, str]) -> pd.DataFrame:
    """A chunk with every column in the stored type of the whole file. Pure (returns a new table)."""
    change = {c: t for c, t in dtypes.items() if t != "str" and str(chunk[c].dtype) != t}
    return chunk.astype(change) if change else chunk


# --------------------------------------------------------------------------------------------
# Writing: every write of the pipeline goes through this class
# --------------------------------------------------------------------------------------------
class Output:
    """Guarded writer: paths must lie inside the splits folder, and files are created, never replaced."""

    def __init__(self, splits: Path, downloads: Path):
        self.root = splits.resolve()
        self.downloads = downloads.resolve()
        if (self.root == self.downloads or self.downloads in self.root.parents
                or self.root in self.downloads.parents):
            raise SystemExit("STOP: the splits folder and the originals folder must not contain each other")

    def path(self, *parts: str) -> Path:
        """A path inside the splits folder; its parent folder is created if needed."""
        p = self.root.joinpath(*parts).resolve()
        if self.root not in p.parents:
            raise SystemExit(f"STOP: refusing to write outside the splits folder: {p}")
        if p == self.downloads or self.downloads in p.parents:
            raise SystemExit(f"STOP: refusing to write under the originals folder: {p}")
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def create_text(self, p: Path, text: str) -> None:
        """Create a text file; fails if it exists."""
        with open(p, "x", encoding="utf-8", newline="") as fh:
            fh.write(text)

    def create_csv(self, p: Path, df: pd.DataFrame) -> None:
        """Create a CSV file from a small table (unit table, row map, tags); fails if it exists."""
        with open(p, "x", encoding="utf-8", newline="") as fh:
            df.to_csv(fh, index=False, lineterminator="\n")


# --------------------------------------------------------------------------------------------
# Reading: sizes first, then bounded chunks (raw stored values: no label, date or missing-code conversion)
# --------------------------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks of HASH_BLOCK_BYTES."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(HASH_BLOCK_BYTES), b""):
            h.update(block)
    return h.hexdigest()


def iter_lines(path: Path) -> Iterator[bytes]:
    """Lines of a text file as bytes, one at a time, each with its line ending.

    Stops the pipeline on a line longer than MAX_LINE_BYTES, on a line without a line ending,
    and on a carriage return that is not part of a CR LF ending.
    """
    with open(path, "rb") as fh:
        while True:
            ln = fh.readline(MAX_LINE_BYTES + 1)
            if not ln:
                return
            if len(ln) > MAX_LINE_BYTES:
                raise SystemExit(f"STOP: a line longer than {MAX_LINE_BYTES} bytes in {path}")
            if not ln.endswith(b"\n") or b"\r" in ln[:-2]:
                raise SystemExit(f"STOP: a line without a plain line ending in {path}")
            yield ln


def table_shape(path: Path, kind: str) -> tuple[int, int]:
    """(rows, columns) of a data file, found without loading the data."""
    if kind == "stata":
        with StataReader(path) as r:
            r._ensure_open()
            return int(r._nobs), int(r._nvar)   # pandas internals (3.1.1): header fields of the file
    if kind == "xport":
        rdr = pd.read_sas(path, format="xport", iterator=True)
        try:
            return int(rdr.nobs), len(rdr.fields)
        finally:
            rdr.close()
    rows = sum(1 for _ in iter_lines(path))
    if kind == "csv_text":
        header = next(iter_lines(path))
        return rows - 1, header.count(b",") + 1
    return rows, len(NHANES_MORT_FIELDS)


def iter_table(path: Path, kind: str, columns: list[str] | None = None, convert_missing: bool = False) -> Iterator[pd.DataFrame]:
    """Chunks of a Stata or SAS transport file, each within MAX_CHUNK_CELLS cells."""
    rows, cols = table_shape(path, kind)
    check_limits(rows, cols, str(path))
    n = rows_per_chunk(len(columns) if columns else cols)
    if kind == "stata":
        with pd.read_stata(path, convert_categoricals=False, convert_dates=False, convert_missing=convert_missing,
                           preserve_dtypes=True, columns=columns, chunksize=n) as reader:
            for chunk in reader:
                yield chunk[columns] if columns else chunk
    elif kind == "xport":
        n = rows_per_chunk(cols)   # the reader always returns all columns
        with pd.read_sas(path, format="xport", encoding="latin-1", chunksize=n) as reader:
            for chunk in reader:
                yield chunk[columns] if columns else chunk
    else:
        raise SystemExit(f"STOP: {kind} is not a table format")


def column_types(path: Path, kind: str) -> dict[str, str]:
    """Stored type of every column of a table file, from one pass in chunks."""
    seen: dict[str, str] = {}
    for chunk in iter_table(path, kind):
        seen = promote_types(seen, chunk)
        for c in chunk.columns:
            if str(chunk[c].dtype) == "str" and chunk[c].isna().any():
                raise SystemExit(f"STOP: {path}: missing value in text column {c}")
    if not set(seen.values()) <= SUPPORTED_DTYPES:
        raise SystemExit(f"STOP: {path}: column type not supported: {sorted(set(seen.values()) - SUPPORTED_DTYPES)}")
    return seen


def copy_reader(path: Path, schema: dict):
    """Chunked reader of a CSV copy with the stored types of the original; use .get_chunk(k)."""
    dtypes = {c["name"]: c["dtype"] for c in schema["columns"]}
    numeric = [n for n, t in dtypes.items() if t != "str"]
    return pd.read_csv(path, dtype=dtypes, keep_default_na=False, na_values={n: [""] for n in numeric},
                       encoding="utf-8", iterator=True)


def stata_schema(path: Path, dtypes: dict[str, str]) -> dict:
    """Types, variable labels, display formats and value labels of a Stata file (header only)."""
    with StataReader(path) as r:
        r._ensure_open()
        names = list(r._varlist)       # pandas internals (3.1.1): names, value-label sets, display formats
        label_sets = list(r._lbllist)
        formats = list(r._fmtlist)
        version = r._format_version
        var_labels = r.variable_labels()
        val_labels = r.value_labels()
    if names != list(dtypes):
        raise SystemExit(f"STOP: column names differ between header and data in {path}")
    used = set(label_sets)
    return {
        "reader": "pandas.read_stata(convert_categoricals=False, convert_dates=False, convert_missing=False)",
        "stata_format_version": int(version),
        "columns": [{"name": n, "dtype": dtypes[n], "label": str(var_labels.get(n, "")),
                     "stata_format": f, "value_label_set": s}
                    for n, s, f in zip(names, label_sets, formats)],
        "value_labels": {k: {str(code): str(text) for code, text in v.items()}
                         for k, v in val_labels.items() if k in used},
    }


def xport_schema(path: Path, dtypes: dict[str, str]) -> dict:
    """Types and variable labels of a SAS transport file (header only)."""
    rdr = pd.read_sas(path, format="xport", iterator=True)
    try:
        labels = {f["name"].decode("latin-1"): f["label"].decode("latin-1").strip() for f in rdr.fields}
    finally:
        rdr.close()
    return {
        "reader": "pandas.read_sas(format='xport', encoding='latin-1')",
        "columns": [{"name": n, "dtype": t, "label": labels.get(n, "")} for n, t in dtypes.items()],
    }


def extended_missing(path: Path, dtypes: dict[str, str]) -> pd.DataFrame:
    """Cells of a Stata file that hold an extended missing code (.a to .z), which read as plain missing.

    Read in chunks. The result has one row per such cell, ordered by column and row; more than
    MAX_CHUNK_CELLS of them stops the pipeline.
    """
    numeric = [c for c, t in dtypes.items() if t != "str"]
    rows: list[tuple[int, str, str]] = []
    start = 0
    if numeric:
        for coded in iter_table(path, "stata", columns=numeric, convert_missing=True):
            for c in coded.columns:
                if coded[c].dtype != object:
                    continue   # no missing value in this chunk of the column
                vals = coded[c].to_numpy(dtype=object)
                for i in np.flatnonzero([isinstance(v, StataMissingValue) for v in vals]):
                    if vals[i].string != ".":
                        rows.append((start + int(i) + 1, c, vals[i].string))
            if len(rows) > MAX_CHUNK_CELLS:
                raise SystemExit(f"STOP: {path}: more than {MAX_CHUNK_CELLS} extended missing codes")
            start += len(coded)
    rows.sort(key=lambda r: (numeric.index(r[1]), r[0]))
    return pd.DataFrame(rows, columns=["orig_row", "variable", "code"])


# --------------------------------------------------------------------------------------------
# Dataset definitions: which files are split, by which unit, within which strata
# --------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class DataFile:
    """One data file that is split."""
    rel: str        # path inside the dataset's download folder
    kind: str       # "stata", "xport", "csv_text" (copied line by line), "fixed_text" (copied line by line)
    out_name: str   # file name of the copies

    @property
    def copy_format(self) -> str:
        return {"stata": "CSV of stored values", "xport": "CSV of stored values",
                "csv_text": "same text lines as the original", "fixed_text": "same text lines as the original"}[self.kind]


@dataclass(frozen=True)
class Dataset:
    """One dataset: its files, its unit and strata in words, and the function that finds the unit of every row."""
    name: str
    folder: str                      # folder under the originals folder
    unit: str
    strata: str
    files: tuple[DataFile, ...]
    resolve: Callable                # (Context) -> {file.rel: DataFrame[unit_id, stratum]}, one row per data row
    reference: tuple[tuple[str, str, str], ...] = ()   # (path pattern, tag, note) for data files left unsplit


class Context:
    """Read access to the key columns of one dataset, and the list of assumptions that were tested."""

    def __init__(self, downloads: Path, ds: Dataset):
        self.downloads, self.ds = downloads, ds
        self.checks: list[tuple[bool, str, str]] = []

    def path(self, f: DataFile) -> Path:
        return self.downloads / self.ds.folder / f.rel

    def keys(self, f: DataFile, columns: list[str]) -> pd.DataFrame:
        """The named columns of a file, for all rows. Read in chunks; only these columns are kept.

        The result is bounded by MAX_ROWS_PER_FILE rows times the few columns asked for.
        """
        p = self.path(f)
        columns = list(columns)
        if f.kind in ("stata", "xport"):
            parts = list(iter_table(p, f.kind, columns=columns))
            return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=columns)
        rows, cols = table_shape(p, f.kind)
        check_limits(rows, cols, str(p))
        if f.kind == "csv_text":   # every field as the text that is in the file
            with pd.read_csv(p, dtype="str", keep_default_na=False, usecols=columns, chunksize=rows_per_chunk(len(columns))) as reader:
                return pd.concat(list(reader), ignore_index=True)[columns]
        if f.kind == "fixed_text":
            wanted = [(name, a, b) for name, a, b in NHANES_MORT_FIELDS if name in columns]
            data = {name: [] for name, _, _ in wanted}
            for ln in iter_lines(p):
                for name, a, b in wanted:
                    data[name].append(ln[a - 1:b].decode("ascii").strip())
            return pd.DataFrame(data)
        raise SystemExit(f"STOP: unknown kind {f.kind}")

    def check(self, label: str, ok, data: str) -> None:
        self.checks.append((bool(ok), label, data))


def _frame(unit_ids, strata) -> pd.DataFrame:
    """(unit_id, stratum) table as plain Python text."""
    return pd.DataFrame({"unit_id": pd.Series(list(unit_ids), dtype="object"),
                         "stratum": pd.Series(list(strata), dtype="object")})


def resolve_uganda(ctx: Context) -> dict:
    """Unit: participant. The trial randomised individuals to three arms."""
    f = ctx.ds.files[0]
    k = ctx.keys(f, ["studyid", "studygroup"])
    ctx.check("studyid differs on every row", k.studyid.is_unique, f"rows={len(k)} distinct={k.studyid.nunique()}")
    ctx.check("studygroup is present on every row", not k.studygroup.isna().any(), f"missing={int(k.studygroup.isna().sum())}")
    return {f.rel: _frame(k.studyid.astype(str), "studygroup=" + k.studygroup.map(canon_int))}


def resolve_nhanes(ctx: Context) -> dict:
    """Unit: person (SEQN), the same side in all files. Strata: mortality-linkage eligibility.

    The first file of the dataset is the mortality file; every other file is a table with a SEQN column.
    """
    mort, *tables = ctx.ds.files
    m = ctx.keys(mort, ["seqn", "eligstat"])
    seq = m.seqn.map(canon_int)
    ctx.check("mortality file: SEQN differs on every line", seq.is_unique, f"lines={len(seq)} distinct={seq.nunique()}")
    elig = dict(zip(seq, m.eligstat))
    out = {mort.rel: _frame(seq, "eligstat=" + m.eligstat)}
    for f in tables:
        s = ctx.keys(f, ["SEQN"]).SEQN.map(canon_int)
        ctx.check(f"{f.out_name}: SEQN differs on every row", s.is_unique, f"rows={len(s)} distinct={s.nunique()}")
        missing = int((~s.isin(list(elig))).sum())
        ctx.check(f"{f.out_name}: every SEQN is in the mortality file", missing == 0, f"not found={missing}")
        out[f.rel] = _frame(s, s.map(lambda x: "eligstat=" + elig.get(x, "not in the mortality file")))
    return out


def resolve_rows(arm_col: str | None, count_col: str | None = None) -> Callable:
    """Unit: row number, for files without an identifier.

    With arm_col, the strata are the trial arms (one file).
    Without arm_col, the side depends on the row number alone, so the same row numbers are test
    rows in every file of the dataset; count_col is read only to count the rows, and the files
    are never compared with each other.
    """
    def resolve(ctx: Context) -> dict:
        out = {}
        for f in ctx.ds.files:
            if arm_col:
                arm = ctx.keys(f, [arm_col])[arm_col]
                ctx.check(f"{f.out_name}: {arm_col} is present on every row", not arm.isna().any(),
                          f"rows={len(arm)} missing={int(arm.isna().sum())}")
                strata = list(arm_col + "=" + arm.map(canon_int))
            else:
                strata = ["all rows"] * len(ctx.keys(f, [count_col]))
            out[f.rel] = _frame([f"row {i}" for i in range(1, len(strata) + 1)], strata)
        if not arm_col:
            sizes = {len(v) for v in out.values()}
            ctx.check("every file has the same number of rows", len(sizes) == 1, f"row counts={sorted(sizes)}")
        return out
    return resolve


def cares_person(d: pd.DataFrame) -> pd.Series:
    """Person key of the CARES files. Pure.

    caresid restarts in the second recruitment batch; old_new tells the batches apart.
    """
    batch = d.old_new.map(lambda s: s if s else "blank")
    return batch.astype("object") + "|" + d.caresid.map(canon_int)


def resolve_cares(ctx: Context) -> dict:
    """Unit: person = (old_new, caresid), the same side in the 6-month, 1-year and deposit files."""
    by = {f.out_name: f for f in ctx.ds.files}
    m4, m3, y1 = by["cares6m.combined4_preanalysis.csv"], by["cares6m.combined3_preanalysis.csv"], by["cares1yr_preanalysis.csv"]
    cols = ["old_new", "caresid", "group3", "cid"]
    t4 = ctx.keys(m4, cols)
    k4 = cares_person(t4)
    ctx.check("6-month file (combined4): (old_new, caresid) differs on every row", k4.is_unique, f"rows={len(k4)} distinct={k4.nunique()}")
    arm = dict(zip(k4, "group3=" + t4.group3.map(canon_int)))
    has_cid = ~t4.cid.isna()
    cid_person = dict(zip(t4.cid[has_cid].map(canon_int), k4[has_cid]))
    ctx.check("6-month file (combined4): account number cid differs on every row that has one",
              len(cid_person) == int(has_cid.sum()), f"rows with cid={int(has_cid.sum())} distinct={len(cid_person)}")
    out = {m4.rel: _frame(k4, k4.map(arm))}
    for f in (m3, y1):
        t = ctx.keys(f, cols)
        k = cares_person(t)
        ctx.check(f"{f.out_name}: (old_new, caresid) differs on every row", k.is_unique, f"rows={len(k)} distinct={k.nunique()}")
        unknown = int((~k.isin(list(arm))).sum())
        ctx.check(f"{f.out_name}: every person is in the 6-month file (combined4)", unknown == 0, f"not found={unknown}")
        same_arm = int((k.map(arm) != "group3=" + t.group3.map(canon_int)).sum())
        ctx.check(f"{f.out_name}: group3 equals the 6-month file (combined4) for every person", same_arm == 0, f"different={same_arm}")
        c = ~t.cid.isna()
        same_cid = int((t.cid[c].map(canon_int).map(cid_person) != k[c]).sum())
        ctx.check(f"{f.out_name}: cid points to the same person as in the 6-month file (combined4)", same_cid == 0, f"rows with cid={int(c.sum())} different={same_cid}")
        out[f.rel] = _frame(k, k.map(arm))
    for name in ("cares_deposit.csv", "cared_deposit_formerge.csv", "cares_deposit_final.csv"):
        f = by[name]
        cid = ctx.keys(f, ["cid"]).cid
        ctx.check(f"{name}: cid is present on every row", not cid.isna().any(), f"rows={len(cid)} missing={int(cid.isna().sum())}")
        unit = cid.map(canon_int).map(lambda c: cid_person.get(c, "cid " + c))
        out[f.rel] = _frame(unit, unit.map(lambda u: arm.get(u, "deposit account not in the survey files")))
    return out


def resolve_oregon(ctx: Context) -> dict:
    """Unit: household, because the lottery selected households.

    Strata: lottery result x household size on the lottery list (selection was random only given that size).
    """
    desc = ctx.ds.files[0]
    d = ctx.keys(desc, ["person_id", "household_id", "treatment", "numhh_list"])
    pid = d.person_id.map(canon_int)
    hh = "household " + d.household_id.map(canon_int)
    ctx.check("descriptive file: person_id differs on every row", pid.is_unique, f"rows={len(pid)} distinct={pid.nunique()}")
    g = d.assign(hh=hh).groupby("hh")
    mixed_t = int((g.treatment.nunique() > 1).sum())
    mixed_n = int((g.numhh_list.nunique() > 1).sum())
    ctx.check("lottery result is the same for all members of a household", mixed_t == 0, f"households={g.ngroups} with two results={mixed_t}")
    ctx.check("numhh_list is the same for all members of a household", mixed_n == 0, f"households={g.ngroups} with two values={mixed_n}")
    stratum = "treatment=" + d.treatment.map(canon_int) + "|numhh_list=" + d.numhh_list.map(canon_int)
    unit_of, stratum_of = dict(zip(pid, hh)), dict(zip(pid, stratum))
    out = {}
    for f in ctx.ds.files:
        p = ctx.keys(f, ["person_id"]).person_id.map(canon_int)
        if f is not desc:
            ctx.check(f"{f.out_name}: person_id differs on every row", p.is_unique, f"rows={len(p)} distinct={p.nunique()}")
            unknown = int((~p.isin(list(unit_of))).sum())
            ctx.check(f"{f.out_name}: every person_id is in the descriptive file", unknown == 0, f"not found={unknown}")
        out[f.rel] = _frame(p.map(unit_of), p.map(stratum_of))
    return out


RAND_FAMILY_COLUMNS = ["site", "plan", "income", "mdeoff", "pioff"]


def resolve_rand(ctx: Context) -> dict:
    """Unit: family-like group. Strata: plan.

    The extract has no family identifier, and the experiment assigned plans to families. A
    family-like group is the people with the same site, plan, family income and the two
    family-level offers (mdeoff, pioff), taken as the text in the file.
    """
    f = ctx.ds.files[0]
    t = ctx.keys(f, ["zper", "year"] + RAND_FAMILY_COLUMNS)
    unit = t[RAND_FAMILY_COLUMNS[0]].map(lambda v: f"{RAND_FAMILY_COLUMNS[0]}={v}")
    for c in RAND_FAMILY_COLUMNS[1:]:
        unit = unit + "|" + c + "=" + t[c]
    per_person = t.assign(unit=unit).groupby("zper").unit.nunique()
    ctx.check("every person (zper) falls in exactly one family-like group", int((per_person > 1).sum()) == 0,
              f"persons={len(per_person)} in two groups={int((per_person > 1).sum())} groups={unit.nunique()}")
    ctx.check("(zper, year) differs on every row", not t.duplicated(["zper", "year"]).any(), f"rows={len(t)}")
    return {f.rel: _frame(unit, "plan=" + t.plan)}


def resolve_seguro(ctx: Context) -> dict:
    """Unit: matched pair of health clusters (one treated, one control).

    Treatment was assigned to clusters within pairs, so a pair goes to one side with all its households.
    """
    by = {f.out_name: f for f in ctx.ds.files}
    lst, allf, demo = by["clustmatchlist.csv"], by["ALL.csv"], by["combined6statesfinal.csv"]
    m = ctx.keys(lst, ["cluster", "clust_match", "treatment"])
    per_pair = m.groupby("clust_match")
    ctx.check("pair list: cluster differs on every row", m.cluster.is_unique, f"rows={len(m)} distinct={m.cluster.nunique()}")
    ctx.check("pair list: every pair has two clusters, one of them treated",
              bool((per_pair.size() == 2).all() and (per_pair.treatment.sum() == 1).all()), f"pairs={per_pair.ngroups}")
    pair_of = dict(zip(m.cluster.astype(str), "pair " + m.clust_match.map(canon_int)))
    treat_of = dict(zip(m.cluster.astype(str), m.treatment.map(canon_int)))
    a = ctx.keys(allf, ["cluster", "treatment"])
    cl = a.cluster.astype(str)
    unknown = int((~cl.isin(list(pair_of))).sum())
    ctx.check("ALL.csv: every household's cluster is in the pair list", unknown == 0, f"households={len(a)} not found={unknown}")
    diff = int((cl.map(treat_of) != a.treatment.map(canon_int)).sum())
    ctx.check("ALL.csv: treatment equals the pair list for every household", diff == 0, f"different={diff}")
    study = "matched pairs of study clusters"
    out = {lst.rel: _frame(m.cluster.astype(str).map(pair_of), [study] * len(m)),
           allf.rel: _frame(cl.map(pair_of), [study] * len(a))}
    c = ctx.keys(demo, ["cluster"]).cluster.astype(str)
    ctx.check("combined6statesfinal.csv: cluster differs on every row", c.is_unique, f"rows={len(c)} distinct={c.nunique()}")
    unit = c.map(lambda x: pair_of.get(x, "cluster " + x))
    out[demo.rel] = _frame(unit, c.map(lambda x: study if x in pair_of else "clusters outside the 100 study clusters"))
    return out


def resolve_kenya(ctx: Context) -> dict:
    """Unit: household (the unit that was randomised). Strata: drug price x whether a test voucher was given."""
    by = {f.out_name: f for f in ctx.ds.files}
    main = by["ACT_AllMain_FINAL_pub.csv"]
    k = ctx.keys(main, ["householdid", "coartemprice", "rdt_any"])
    hh = "household " + k.householdid.map(canon_int)
    ctx.check("main file: householdid differs on every row", hh.is_unique, f"rows={len(hh)} distinct={hh.nunique()}")
    arm = dict(zip(hh, "price=" + k.coartemprice.map(canon_int) + "|rdt_any=" + k.rdt_any.map(canon_int)))
    price = dict(zip(hh, k.coartemprice.map(canon_int)))
    out = {main.rel: _frame(hh, hh.map(arm))}
    for name in ("ACT_BaselineMal_FINAL_pub.csv", "ACT_HHFollowUp_All_FINAL_pub.csv",
                 "ACT_IllLvlMainWithMalProbs_FINAL_pub.csv", "ACT_PharmLogPos_FINAL_pub.csv"):
        f = by[name]
        has_price = name in ("ACT_BaselineMal_FINAL_pub.csv", "ACT_IllLvlMainWithMalProbs_FINAL_pub.csv")
        t = ctx.keys(f, ["householdid"] + (["coartemprice"] if has_price else []))
        u = "household " + t.householdid.map(canon_int)
        if has_price:
            diff = int((u.map(price) != t.coartemprice.map(canon_int)).sum())
            ctx.check(f"{name}: price equals the main file on every row", diff == 0, f"rows={len(t)} different={diff}")
        out[f.rel] = _frame(u, u.map(lambda x: arm.get(x, "household not in the main file")))
    f = by["ACT_NonProjectTxns_FINAL_pub.csv"]
    log = "shop log " + ctx.keys(f, ["a1_log_id"]).a1_log_id.map(canon_int)
    out[f.rel] = _frame(log, ["purchases outside the project"] * len(log))
    return out


def _stata(rel: str) -> DataFile:
    return DataFile(rel, "stata", Path(rel).stem + ".csv")


_ILL = "reifjulian-illinois-wellness-data-d94e43c/data/"
_CARES = "Smoking-Cessation--CARES----edited/data---edited/"
_OHIE = "OHIE_Public_Use_Files/OHIE_Data/"

DATASETS: tuple[Dataset, ...] = (
    Dataset("uganda_hiv_retesting", "Chamie 2021 Uganda (Harvard Dataverse)",
            unit="participant (studyid)", strata="trial arm (studygroup)",
            files=(_stata("aim3trial_final.dta"),), resolve=resolve_uganda),
    Dataset("nhanes_2017_2018", "NHANES 2017-2018 (CDC NCHS)",
            unit="person (SEQN), same side in all four files", strata="mortality-linkage eligibility (ELIGSTAT)",
            files=(DataFile("NHANES_2017_2018_MORT_2019_PUBLIC.dat", "fixed_text", "NHANES_2017_2018_MORT_2019_PUBLIC.dat"),
                   DataFile("COT_J.xpt", "xport", "COT_J.csv"), DataFile("BIOPRO_J.xpt", "xport", "BIOPRO_J.csv"),
                   DataFile("DEMO_J.xpt", "xport", "DEMO_J.csv")),   # added 2026-11-19 after the first build; see README section 11
            resolve=resolve_nhanes),
    Dataset("illinois_wellness", "Illinois Workplace Wellness Study (GitHub)",
            unit="row number, same row numbers in all six files", strata="none",
            files=tuple(_stata(_ILL + f"stata/{n}.dta") for n in
                        ("biometrics", "claims", "firm_admin", "marathon", "online_surveys", "participation")),
            resolve=resolve_rows(None, count_col="treat"),
            reference=((_ILL + "csv/*.csv", "data: rounded text copy of a split file, not split",
                        "same rows as the Stata file of the same name"),)),
    Dataset("in_it_to_quit", "I2Q - Dataverse Files",
            unit="row number (one participant per row)", strata="trial arm (treatment)",
            files=(_stata("data/I2Q_Tables_Data.dta"),), resolve=resolve_rows("treatment")),
    Dataset("cares_philippines", "113767-V1",
            unit="person (old_new, caresid), same side in all six files", strata="trial arm (group3)",
            files=tuple(_stata(_CARES + n) for n in
                        ("cares6m.combined4_preanalysis.dta", "cares6m.combined3_preanalysis.dta", "cares1yr_preanalysis.dta",
                         "cares_deposit.dta", "cared_deposit_formerge.dta", "cares_deposit_final.dta")),
            resolve=resolve_cares),
    Dataset("oregon_health_insurance", "oregon_puf",
            unit="household (household_id), same side in all nine files", strata="lottery result x household size on the list",
            files=tuple(_stata(_OHIE + n) for n in
                        ("oregonhie_descriptive_vars.dta", "oregonhie_stateprograms_vars.dta", "oregonhie_survey0m_vars.dta",
                         "oregonhie_survey6m_vars.dta", "oregonhie_survey12m_vars.dta", "oregonhie_inperson_vars.dta",
                         "oregonhie_ed_vars.dta", "oregonhie_patterns_vars.dta"))
            + (_stata("OHIE_Public_Use_Files/OHIE_QJPS_Voting_Replication_Data_Code/Data/oregon_voting_vars.dta"),),
            resolve=resolve_oregon),
    Dataset("rand_hie_extract", "RAND HIE teaching extract (Rdatasets)",
            unit="family-like group (same site, plan, income, mdeoff, pioff)", strata="insurance plan (plan)",
            files=(DataFile("RandHIE.csv", "csv_text", "RandHIE.csv"),), resolve=resolve_rand),
    Dataset("seguro_popular_mexico", "Seguro Popular Mexico (Harvard Dataverse)",
            unit="matched pair of health clusters (clust_match)", strata="study pairs; other clusters separately",
            files=(_stata("ALL.dta"), _stata("clustmatchlist.dta"), _stata("combined6statesfinal.dta")),
            resolve=resolve_seguro,
            reference=(("Clustersurbantotal.dta", "data: reference, not split", "sampling frame of urban clusters; no study cluster key"),
                       ("DATABASERURALALL3km.dta", "data: reference, not split", "sampling frame of rural localities; no study cluster key"),
                       ("rurBlockData.dta", "data: reference, not split", "cluster-level block data without a cluster key"),
                       ("urbBlockData.dta", "data: reference, not split", "cluster-level block data without a cluster key"),
                       ("rurblockList.RData", "data: reference, not split", "R binary file, not opened"),
                       ("urbblockList.RData", "data: reference, not split", "R binary file, not opened"))),
    Dataset("kenya_malaria_subsidy", "Kenya malaria subsidy (Harvard Dataverse)",
            unit="household (householdid); shop log entry for purchases outside the project", strata="drug price x test voucher",
            files=tuple(_stata(n) for n in
                        ("ACT_AllMain_FINAL_pub.dta", "ACT_BaselineMal_FINAL_pub.dta", "ACT_HHFollowUp_All_FINAL_pub.dta",
                         "ACT_IllLvlMainWithMalProbs_FINAL_pub.dta", "ACT_PharmLogPos_FINAL_pub.dta", "ACT_NonProjectTxns_FINAL_pub.dta")),
            resolve=resolve_kenya),
)
BY_NAME = {d.name: d for d in DATASETS}


def resolve_dataset(downloads: Path, ds: Dataset, salt: str, num: int, den: int):
    """Units and row maps of one dataset, computed from the originals' key columns."""
    total = 0
    for f in ds.files:   # sizes first: stop before reading if the dataset is above the limits
        rows, cols = table_shape(downloads / ds.folder / f.rel, f.kind)
        check_limits(rows, cols, f"{ds.name}/{f.rel}")
        total += rows
    if total > MAX_ROWS_PER_DATASET:
        raise SystemExit(f"STOP: {ds.name}: {total} rows in all files is above the limit of {MAX_ROWS_PER_DATASET} rows per dataset")
    ctx = Context(downloads, ds)
    per_file = ds.resolve(ctx)
    # one row per unit of each file is enough for the assignment
    units = assign_units(pd.concat([v.drop_duplicates() for v in per_file.values()], ignore_index=True), ds.name, salt, num, den)
    side_of = dict(zip(units.unit_id, units.split))
    row_maps = {}
    for f in ds.files:
        r = per_file[f.rel]
        row_maps[f.rel] = pd.DataFrame({"orig_row": np.arange(1, len(r) + 1), "unit_id": r.unit_id,
                                        "stratum": r.stratum, "split": r.unit_id.map(side_of)})
    return ctx, units, row_maps


# --------------------------------------------------------------------------------------------
# Tags for every original file
# --------------------------------------------------------------------------------------------
DOC_EXT = {".pdf", ".html", ".htm", ".doc", ".docx", ".txt", ".md", ".xls", ".xlsx", ".tex", ".cff"}
CODE_EXT = {".do", ".ado", ".r", ".hlp", ".sthlp", ".mlib", ".trk", ".svn-base", ".pref", ".sas", ".py"}
ARCHIVE_EXT = {".zip", ".gz", ".tar", ".tgz"}
DATA_EXT = {".dta", ".csv", ".tab", ".tsv", ".xpt", ".dat", ".rdata", ".rds", ".sav", ".parquet"}


def classify_file(rel: str, datasets: tuple[Dataset, ...] = DATASETS) -> tuple[str, str, str]:
    """(dataset name, tag, note) of one original file, from its path alone. Pure."""
    folder, _, inner = rel.partition("/")
    ds = next((d for d in datasets if d.folder == folder), None)
    ext = Path(rel).suffix.lower()
    base = Path(rel).name
    tag, note = "", ""
    if ds:
        for f in ds.files:
            if inner == f.rel:
                tag, note = "data: split into training and test copies", f"copies named {f.out_name}"
        for pattern, t, n in ds.reference:
            if Path(inner).match(pattern) or inner == pattern:
                tag, note = t, n
    if not tag:
        if "__MACOSX" in rel.split("/") or base == ".DS_Store":
            tag = "system file"
        elif ext in ARCHIVE_EXT:
            tag, note = "archive (not opened by the pipeline)", "may hold further copies of the data"
        elif ext in DATA_EXT:
            tag = "data: UNCLASSIFIED"
        elif ext in CODE_EXT:
            tag = "code (not run)"
        elif ext in DOC_EXT or base in ("LICENSE", "README"):
            tag = "documentation"
        else:
            tag = "other"
    return (ds.name if ds else ""), tag, note


def walk_originals(downloads: Path) -> list[str]:
    """Relative paths of all original files, sorted. Stops above MAX_ORIGINAL_FILES files."""
    rels = []
    for p in downloads.rglob("*"):
        if p.is_file() and not p.is_symlink():
            rels.append(p.relative_to(downloads).as_posix())
            if len(rels) > MAX_ORIGINAL_FILES:
                raise SystemExit(f"STOP: more than {MAX_ORIGINAL_FILES} files under {downloads}")
    return sorted(r for r in rels if r != MANIFEST_NAME)


def tag_files(downloads: Path, hashes: dict[str, str]) -> pd.DataFrame:
    """One row per original file: path, size, SHA-256, dataset, tag, note."""
    rows = []
    for rel in walk_originals(downloads):
        name, tag, note = classify_file(rel)
        rows.append({"path": rel, "bytes": (downloads / rel).stat().st_size, "sha256": hashes.get(rel, ""),
                     "dataset": name, "tag": tag, "note": note})
    return pd.DataFrame(rows, columns=["path", "bytes", "sha256", "dataset", "tag", "note"])


# --------------------------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------------------------
class Report:
    """Collects check results and prints one line per check: result, id, sample, claim, numbers."""

    def __init__(self):
        self.rows: list[tuple[bool, str, str, str, str]] = []

    def add(self, ok, check_id: str, sample: str, label: str, data: str = "") -> bool:
        self.rows.append((bool(ok), check_id, sample, label, data))
        print(f"{'PASS' if ok else 'FAIL'} | {check_id} | {sample} | {label} | {data}", flush=True)
        return bool(ok)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.rows if not r[0])


def read_baseline(path: Path) -> dict[str, str]:
    """Recorded SHA-256 of the original files: {relative path: digest}."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                digest, rel = line.rstrip("\n").split("  ", 1)
                out[rel] = digest
    return out


def check_originals(downloads: Path, splits: Path, rep: Report) -> dict[str, str]:
    """O1-O3: the originals are the files that were recorded."""
    base = read_baseline(splits / "originals.sha256")
    now = {rel: sha256_file(downloads / rel) for rel in walk_originals(downloads)}
    changed = sorted(r for r in base if r in now and now[r] != base[r])
    missing = sorted(r for r in base if r not in now)
    new = sorted(r for r in now if r not in base)
    rep.add(not changed and not missing, "O1", "all original files", "SHA-256 equals the recorded baseline",
            f"files in baseline={len(base)} equal={len(base) - len(changed) - len(missing)} changed={len(changed)} missing={len(missing)} new since baseline={len(new)}"
            + (f" first changed={changed[0]}" if changed else "") + (f" first missing={missing[0]}" if missing else ""))
    present = {r: p for r, p in HASHES_RECORDED_AT_DOWNLOAD.items() if r in now}
    bad = sorted(r for r, p in present.items() if not now[r].startswith(p))
    rep.add(not bad, "O2", "files hashed when they arrived", "first 16 hex digits of SHA-256 equal the value recorded at download",
            f"files={len(present)} equal={len(present) - len(bad)} different={len(bad)}")
    unclassified = sorted(r for r in now if classify_file(r)[1] == "data: UNCLASSIFIED")
    rep.add(not unclassified, "O3", "all original files", "every data file has a tag",
            f"files={len(now)} unclassified data files={len(unclassified)}" + (f" first={unclassified[0]}" if unclassified else ""))
    return now


HASH_CHECKS = ("O1", "O2")   # the checks of the originals that compare a SHA-256; a failure of one of them is a hash mismatch
MAX_DESCRIBED = 50            # original files described, one line each, before the build asks whether it goes on


def original_incidents(base: dict[str, str], now: dict[str, str], at_download: dict[str, str]) -> list[tuple[str, str, str]]:
    """The original files that a hash check finds fault with, in the order of their paths: (path, what is recorded, what is found now). Pure.

    base: {path: SHA-256} of the recorded baseline. now: {path: SHA-256} of the files as they are. at_download: {path: first hex digits
    of the SHA-256} recorded when a file arrived. A file is named once, by the baseline where that differs (check O1), otherwise by the
    value of the download (check O2).
    """
    out = []
    for rel in sorted(set(base) | set(at_download)):
        if rel in base and rel not in now:
            out.append((rel, f"SHA-256 recorded {base[rel]}", "absent now"))
        elif rel in base and now[rel] != base[rel]:
            out.append((rel, f"SHA-256 recorded {base[rel]}", f"SHA-256 now {now[rel]}"))
        elif rel in at_download and rel in now and not now[rel].startswith(at_download[rel]):
            out.append((rel, f"SHA-256 recorded at the download begins {at_download[rel]}", f"SHA-256 now {now[rel]}"))
    return out


def describe_originals(downloads: Path, incidents: list[tuple[str, str, str]], tell: Callable) -> None:
    """One line per original file that differs (at most MAX_DESCRIBED), for the person who is asked: what is recorded, what is found now, and of the file as it is now its size, its date and, where it is a data file of a dataset, its rows and columns."""
    kinds = {f"{ds.folder}/{f.rel}": f.kind for ds in DATASETS for f in ds.files}
    for rel, recorded, found in incidents[:MAX_DESCRIBED]:
        path, facts = downloads / rel, ""
        if path.is_file():
            facts = f" | bytes now={path.stat().st_size} changed={dt.datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M')}"
            if rel in kinds:
                try:
                    rows, columns = table_shape(path, kinds[rel])
                    facts += f" rows now={rows} columns now={columns}"
                except (Exception, SystemExit) as problem:     # a file with other bytes may not be readable as the table it was
                    facts += f" rows and columns now=not readable as a table ({type(problem).__name__})"
        tell(f"confirmation context | original file | {rel} | {recorded} | {found}{facts}")
    if len(incidents) > MAX_DESCRIBED:
        tell(f"confirmation context | original files | {len(incidents) - MAX_DESCRIBED} more differ and are not described here; 'verify' gives the numbers")


def originals_decision(failed: tuple[str, ...], go_on: bool) -> str:
    """What the build does after the checks of the originals. Pure.

    failed: the ids of the checks that failed. go_on: whether the person has answered yes to the question whether
    the build goes on after a hash mismatch.
    Returns "build" if no check failed, or if only hash checks failed and the person said yes; "confirm" if only
    hash checks failed and the person has not said yes (the build then asks, and writes nothing unless the answer
    is yes); "stop" if a check failed that is not about a hash.
    """
    if not failed:
        return "build"
    if any(check_id not in HASH_CHECKS for check_id in failed):
        return "stop"
    return "build" if go_on else "confirm"


def copy_paths(splits: Path, ds: Dataset, f: DataFile) -> dict[str, Path]:
    return {s: splits / SIDE_DIR[s] / ds.name / f.out_name for s in (TRAIN, TEST)}


def compare_table(src: Path, kind: str, schema: dict, sides: np.ndarray, paths: dict[str, Path]) -> tuple[dict, bool, str]:
    """Compare a table file with its two CSV copies, chunk by chunk.

    Each chunk of the original is rebuilt from the next rows of the two copies (how many from
    each is given by the row map) and compared cell by cell. Returns (rows read from each copy,
    equal?, detail). Memory: one chunk of the original and its rebuilt twin at a time.
    """
    recorded = {c["name"]: c["dtype"] for c in schema["columns"]}
    dtypes = column_types(src, kind)   # stored types taken from the original itself, not from the schema
    readers = {s: copy_reader(paths[s], schema) for s in (TRAIN, TEST)}
    got = {TRAIN: 0, TEST: 0}
    equal, detail, start = True, "", 0
    if recorded != dtypes:
        wrong = [c for c in dtypes if recorded.get(c) != dtypes[c]] or sorted(set(recorded) - set(dtypes))
        equal, detail = False, f"stored type or name in the schema differs from the original, first column={wrong[0]}"
    try:
        for chunk in iter_table(src, kind):
            chunk = cast_chunk(chunk, dtypes).reset_index(drop=True)
            side = sides[start:start + len(chunk)]
            parts, positions = [], []
            for s in (TRAIN, TEST):
                idx = np.flatnonzero(side == s)
                if len(idx):
                    try:
                        part = readers[s].get_chunk(len(idx))
                    except StopIteration:
                        part = chunk.iloc[0:0]
                    got[s] += len(part)
                    parts.append(part)
                    positions.append(idx[:len(part)])
            start += len(chunk)
            if not equal:
                continue   # keep counting rows, stop comparing
            if sum(len(p) for p in parts) != len(chunk):
                equal, detail = False, "a copy has fewer rows than the row map says"
                continue
            both = pd.concat(parts, ignore_index=True) if parts else chunk.iloc[0:0]
            rebuilt = both.iloc[np.argsort(np.concatenate(positions), kind="mergesort")].reset_index(drop=True) if parts else both
            try:
                pd.testing.assert_frame_equal(chunk, rebuilt, check_exact=True)
            except AssertionError:
                equal, detail = False, difference_summary(chunk, rebuilt)
        for s in (TRAIN, TEST):   # rows left over in a copy
            for extra in readers[s]:
                got[s] += len(extra)
                equal, detail = False, detail or "a copy has more rows than the row map says"
    finally:
        for r in readers.values():
            r.close()
    return got, equal, detail


def compare_text(src: Path, head: int, sides: np.ndarray, paths: dict[str, Path]) -> tuple[dict, bool]:
    """Compare a text file with its two line-by-line copies, streaming all three files."""
    copies = {s: iter_lines(paths[s]) for s in (TRAIN, TEST)}
    got = {TRAIN: 0, TEST: 0}
    equal = True
    for i, ln in enumerate(iter_lines(src)):
        if i < head:
            equal &= all(next(copies[s], None) == ln for s in (TRAIN, TEST))
            continue
        s = sides[i - head] if i - head < len(sides) else None
        if s is None:
            equal = False
            continue
        other = next(copies[s], None)
        got[s] += other is not None
        equal &= other == ln
    for s in (TRAIN, TEST):
        for _ in copies[s]:
            got[s] += 1
            equal = False
    return got, equal


def check_file(downloads: Path, splits: Path, ds: Dataset, f: DataFile, row_map: pd.DataFrame, rep: Report) -> None:
    """S1, S2, S2m: the two copies together are the original, row for row and cell for cell."""
    sample = f"{ds.name}/{f.out_name}"
    src = downloads / ds.folder / f.rel
    paths = copy_paths(splits, ds, f)
    sides = row_map.split.to_numpy()
    want = {s: int((sides == s).sum()) for s in (TRAIN, TEST)}
    n_orig = len(sides)
    table = f.kind in ("stata", "xport")
    claim2 = ("copies put back in the original order equal the original, cell by cell" if table
              else "every line of the copies is the same bytes as the original line")
    try:
        if table:
            schema = json.loads((splits / "schemas" / ds.name / (f.out_name + ".schema.json")).read_text(encoding="utf-8"))
            got, equal, detail = compare_table(src, f.kind, schema, sides, paths)
        else:
            head = 1 if f.kind == "csv_text" else 0
            got, equal = compare_text(src, head, sides, paths)
            detail = ""
    except (OSError, ValueError, KeyError, pd.errors.ParserError, pd.errors.EmptyDataError) as e:   # unreadable copy, wrong type, missing file
        rep.add(False, "S1", sample, "rows(training) + rows(test) = rows(original)", f"copy unreadable: {type(e).__name__}")
        rep.add(False, "S2", sample, claim2, f"copy unreadable: {type(e).__name__}")
        return
    ok1 = got == want
    rep.add(ok1, "S1", sample, "rows(training) + rows(test) = rows(original)",
            f"{got[TRAIN]} + {got[TEST]} = {got[TRAIN] + got[TEST]}; original {n_orig}")
    if table:
        cols = len(schema["columns"])
        rep.add(ok1 and equal, "S2", sample, claim2, f"rows={n_orig} columns={cols} cells={n_orig * cols}" if ok1 and equal else (detail or "row counts differ"))
    else:
        rep.add(ok1 and equal, "S2", sample, claim2, f"lines={n_orig} header lines={1 if f.kind == 'csv_text' else 0}")
    if f.kind == "stata":
        want_codes = extended_missing(src, {c["name"]: c["dtype"] for c in schema["columns"]})
        got_codes = []
        for s in (TRAIN, TEST):
            p = paths[s].with_name(f.out_name + ".missing_codes.csv")
            if p.exists():
                got_codes.append(pd.read_csv(p, dtype={"orig_row": "int64", "variable": "str", "code": "str"}, keep_default_na=False))
        got_codes = pd.concat(got_codes, ignore_index=True) if got_codes else want_codes.iloc[0:0]
        key = lambda d: sorted(map(tuple, d[["orig_row", "variable", "code"]].astype(str).values.tolist()))
        if len(want_codes) or len(got_codes):
            rep.add(key(want_codes) == key(got_codes), "S2m", sample, "extended missing codes (.a to .z) in the copies equal the original",
                    f"cells in original={len(want_codes)} in copies={len(got_codes)}")


def check_dataset(downloads: Path, splits: Path, ds: Dataset, rep: Report, salt: str, num: int, den: int) -> None:
    """A: assumptions about keys. S3-S5: sides are disjoint, sized as stated, and reproducible."""
    ctx, units, row_maps = resolve_dataset(downloads, ds, salt, num, den)
    for ok, label, data in ctx.checks:
        rep.add(ok, "A", ds.name, label, data)
    stored_units = pd.read_csv(splits / "units" / f"{ds.name}.units.csv", dtype="str", keep_default_na=False)
    same_units = (len(stored_units) == len(units)
                  and stored_units[["unit_id", "stratum", "key_sha256", "split"]].values.tolist() == units.astype(str).values.tolist())
    stored_maps = {}
    same_maps = True
    for f in ds.files:
        p = splits / "row_maps" / ds.name / (f.out_name + ".rows.csv")
        sm = pd.read_csv(p, dtype={"orig_row": "int64", "unit_id": "str", "stratum": "str", "split": "str"}, keep_default_na=False)
        stored_maps[f.rel] = sm
        fresh = row_maps[f.rel]
        same_maps &= (len(sm) == len(fresh) and sm.orig_row.tolist() == fresh.orig_row.tolist()
                      and sm[["unit_id", "stratum", "split"]].values.tolist() == fresh[["unit_id", "stratum", "split"]].astype(str).values.tolist())
    rep.add(same_units and same_maps, "S5", ds.name, "stored unit table and row maps equal a fresh computation from the originals",
            f"units={len(units)} files={len(ds.files)} unit table equal={same_units} row maps equal={same_maps}")
    sides_per_unit: dict[str, set] = {}
    unassigned = 0
    for sm in stored_maps.values():
        unassigned += int((~sm.split.isin([TRAIN, TEST])).sum())
        for unit, side in sm[["unit_id", "split"]].drop_duplicates().itertuples(index=False):
            sides_per_unit.setdefault(unit, set()).add(side)
    both = sum(1 for v in sides_per_unit.values() if len(v) > 1)
    rep.add(both == 0 and unassigned == 0, "S3", ds.name, "no unit has rows on both sides, across all files of the dataset",
            f"units={len(sides_per_unit)} on both sides={both} rows without a side={unassigned}")
    per = stored_units.groupby("stratum").split.agg(n="size", test=lambda s: int((s == TEST).sum()))
    wrong = int((per.test != per.n.map(lambda n: n_test_units(int(n), num, den))).sum())
    rep.add(wrong == 0, "S4", ds.name, "test units per stratum = units/5 rounded half up",
            f"strata={len(per)} units={int(per.n.sum())} test units={int(per.test.sum())} strata with another count={wrong}")
    for f in ds.files:
        check_file(downloads, splits, ds, f, stored_maps[f.rel], rep)


def check_copies(splits: Path, rep: Report) -> None:
    """S6, S7: the generated files are the files that were written at build time."""
    rec = pd.read_csv(splits / "split_files.csv", dtype="str", keep_default_na=False)
    bad = []
    for path, digest in zip(rec.path, rec.sha256):
        p = splits / path
        if not p.is_file() or sha256_file(p) != digest:
            bad.append(path)
    rep.add(not bad, "S6", "all generated files (copies, row maps, unit tables, schemas)", "SHA-256 equals the value recorded at build",
            f"files={len(rec)} equal={len(rec) - len(bad)} different or missing={len(bad)}" + (f" first={bad[0]}" if bad else ""))
    known = set(rec.path)
    extra = []
    for side in (*SIDE_DIR.values(), "units", "row_maps", "schemas"):
        root = splits / side
        if root.exists():
            extra += [p.relative_to(splits).as_posix() for p in root.rglob("*") if p.is_file() and p.relative_to(splits).as_posix() not in known]
    rep.add(not extra, "S7", "training, test, unit, row-map and schema folders", "no file other than the recorded ones",
            f"unexpected files={len(extra)}" + (f" first={sorted(extra)[0]}" if extra else ""))


def run_checks(downloads: Path, splits: Path) -> Report:
    """All checks. The salt and test share are read from build_info.json and must equal the code's constants (S0)."""
    rep = Report()
    info = json.loads((splits / "build_info.json").read_text(encoding="utf-8"))
    num, den = (int(x) for x in info["test_fraction"].split("/"))
    rep.add(info["salt"] == SALT and (num, den) == (TEST_NUM, TEST_DEN) and info["split_version"] == SPLIT_VERSION, "S0", "build record",
            "salt, test share and split version recorded at build equal the constants of the code",
            f"salt equal={info['salt'] == SALT} test share recorded={num}/{den} code={TEST_NUM}/{TEST_DEN} version recorded={info['split_version']} code={SPLIT_VERSION}")
    check_originals(downloads, splits, rep)
    for name in info["datasets"]:
        try:
            check_dataset(downloads, splits, BY_NAME[name], rep, info["salt"], num, den)
        except Exception as e:  # a file that cannot be read at all is a failed check, not a crash
            rep.add(False, "E", name, "the checks of this dataset ran to the end", f"error type={type(e).__name__}")
    check_copies(splits, rep)
    after = {rel: sha256_file(downloads / rel) for rel in walk_originals(downloads)}
    base = read_baseline(splits / "originals.sha256")
    changed = [r for r in base if after.get(r) != base[r]]
    rep.add(not changed, "O4", "all original files", "SHA-256 still equals the baseline after the checks have run",
            f"files in baseline={len(base)} changed or missing={len(changed)}")
    return rep


# --------------------------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------------------------
def cmd_baseline(downloads: Path, splits: Path, add_new: bool) -> int:
    """Create originals.sha256, or report how the originals differ from it; --add-new appends new files."""
    out = Output(splits, downloads)
    p = out.path("originals.sha256")
    now = {rel: sha256_file(downloads / rel) for rel in walk_originals(downloads)}
    if not p.exists():
        out.create_text(p, "".join(f"{now[r]}  {r}\n" for r in sorted(now)))
        print(f"baseline | created | files={len(now)}")
        return 0
    base = read_baseline(p)
    new = sorted(r for r in now if r not in base)
    changed = sorted(r for r in base if r in now and now[r] != base[r])
    missing = sorted(r for r in base if r not in now)
    print(f"baseline | exists | files in baseline={len(base)} changed={len(changed)} missing={len(missing)} new={len(new)}")
    if new and add_new:
        with open(p, "a", encoding="utf-8", newline="") as fh:  # append only; recorded lines stay as they are
            fh.write("".join(f"{now[r]}  {r}\n" for r in new))
        print(f"baseline | appended | files={len(new)}")
    return 1 if changed or missing else 0


def write_table_copies(src: Path, kind: str, dtypes: dict[str, str], sides: np.ndarray, paths: dict[str, Path]) -> None:
    """Write the two CSV copies of a table file, chunk by chunk. Each chunk is routed by the row map."""
    with open(paths[TRAIN], "x", encoding="utf-8", newline="") as ftr, open(paths[TEST], "x", encoding="utf-8", newline="") as fte:
        handles = {TRAIN: ftr, TEST: fte}
        start, first = 0, True
        for chunk in iter_table(src, kind):
            chunk = cast_chunk(chunk, dtypes)
            side = sides[start:start + len(chunk)]
            for s, fh in handles.items():
                chunk[side == s].to_csv(fh, index=False, lineterminator="\n", header=first)
            start += len(chunk)
            first = False
        if first:   # a file without rows still gets its header line
            for fh in handles.values():
                fh.write(",".join(dtypes) + "\n")
        if start != len(sides):
            raise SystemExit(f"STOP: {src}: {start} rows read but the row map has {len(sides)}")


def write_text_copies(src: Path, head: int, sides: np.ndarray, paths: dict[str, Path]) -> str:
    """Write the two line-by-line copies of a text file, streaming. Returns the header line (or '')."""
    header = b""
    with open(paths[TRAIN], "xb") as ftr, open(paths[TEST], "xb") as fte:
        handles = {TRAIN: ftr, TEST: fte}
        n = 0
        for i, ln in enumerate(iter_lines(src)):
            if i < head:
                header = ln
                for fh in handles.values():
                    fh.write(ln)
                continue
            if n >= len(sides):
                raise SystemExit(f"STOP: {src}: more data lines than rows in the row map ({len(sides)})")
            handles[sides[n]].write(ln)
            n += 1
        if n != len(sides):
            raise SystemExit(f"STOP: {src}: {n} data lines but the row map has {len(sides)} rows")
    return header.decode("utf-8").rstrip("\r\n")


def write_dataset(out: Output, downloads: Path, ds: Dataset, originals: dict[str, str]) -> list[dict]:
    """Write the unit table, row maps, schemas and copies of one dataset. Returns one record per file written."""
    ctx, units, row_maps = resolve_dataset(downloads, ds, SALT, TEST_NUM, TEST_DEN)
    failed = [label for ok, label, _ in ctx.checks if not ok]
    if failed:
        raise SystemExit(f"STOP: {ds.name}: assumption not met: {failed[0]}")
    rel = lambda p: p.relative_to(out.root).as_posix()
    up = out.path("units", f"{ds.name}.units.csv")
    out.create_csv(up, units)
    records = [{"dataset": ds.name, "source_file": "", "split": "", "role": "unit table", "path": rel(up), "rows": len(units)}]
    for f in ds.files:
        src = downloads / ds.folder / f.rel
        rm = row_maps[f.rel]
        rp = out.path("row_maps", ds.name, f.out_name + ".rows.csv")
        out.create_csv(rp, rm)
        records.append({"dataset": ds.name, "source_file": f"{ds.folder}/{f.rel}", "split": "", "role": "row map", "path": rel(rp), "rows": len(rm)})
        sides = rm.split.to_numpy()
        schema = {"dataset": ds.name, "source_file": f"{ds.folder}/{f.rel}", "source_sha256": originals[f"{ds.folder}/{f.rel}"],
                  "copy_format": f.copy_format, "rows_original": int(len(rm))}
        paths = {s: out.path(SIDE_DIR[s], ds.name, f.out_name) for s in (TRAIN, TEST)}
        ext = None
        if f.kind in ("stata", "xport"):
            dtypes = column_types(src, f.kind)
            schema.update(stata_schema(src, dtypes) if f.kind == "stata" else xport_schema(src, dtypes))
            write_table_copies(src, f.kind, dtypes, sides, paths)
            ext = extended_missing(src, dtypes) if f.kind == "stata" else None
        else:
            head = 1 if f.kind == "csv_text" else 0
            header = write_text_copies(src, head, sides, paths)
            if f.kind == "csv_text":
                schema.update({"reader": "pandas.read_csv", "header_line": header})
            else:
                schema.update({"reader": "fixed-width text; positions from the NCHS read-in program R_ReadInProgramAllSurveys.R",
                               "fields_first_last_from_1": [list(x) for x in NHANES_MORT_FIELDS], "missing_markers": ["", "."]})
        for s in (TRAIN, TEST):   # same order of records as in split version 1: per side, the codes file, then (below) schema and copies
            if ext is not None and len(ext):
                mine = ext[ext.orig_row.isin(rm.orig_row[sides == s])]
                mp = out.path(SIDE_DIR[s], ds.name, f.out_name + ".missing_codes.csv")
                out.create_csv(mp, mine)
                records.append({"dataset": ds.name, "source_file": schema["source_file"], "split": s, "role": "extended missing codes",
                                "path": rel(mp), "rows": len(mine)})
        sp = out.path("schemas", ds.name, f.out_name + ".schema.json")
        out.create_text(sp, json.dumps(schema, indent=1, ensure_ascii=False) + "\n")
        records.append({"dataset": ds.name, "source_file": schema["source_file"], "split": "", "role": "schema", "path": rel(sp), "rows": 0})
        for s in (TRAIN, TEST):
            records.append({"dataset": ds.name, "source_file": schema["source_file"], "split": s, "role": "data copy",
                            "path": rel(paths[s]), "rows": int((sides == s).sum())})
    return records


def cmd_build(downloads: Path, splits: Path, only: list[str] | None, confirm: Callable | None = None, tell: Callable | None = None) -> int:
    """Build all generated files, then run every check. Stops if any output already exists.

    A hash mismatch of an original file does not stop the build for good: it is a warning, and the build asks the
    person whether it goes on. confirm is the function that asks: (what, yes, no) -> True only for the answer yes;
    None means that nobody can be asked, which counts as no. Without a yes the build returns 2 and has written nothing.
    tell is the function that prints the lines which describe the differing files before the question; None means print.
    """
    out = Output(splits, downloads)
    if not (splits / "originals.sha256").exists():
        raise SystemExit("STOP: no baseline; run the baseline command first")
    for sub in ("build_info.json", "units", "row_maps", "schemas", *SIDE_DIR.values()):
        if (splits / sub).exists():
            raise SystemExit(f"STOP: {sub} already exists in the splits folder; the pipeline never overwrites")
    pre = Report()
    originals = check_originals(downloads, splits, pre)
    failed = tuple(check_id for ok, check_id, *_ in pre.rows if not ok)
    decision = originals_decision(failed, False)
    mismatched = [check_id for check_id in failed if check_id in HASH_CHECKS]
    if mismatched:
        print(f"warning | hash mismatch | original files do not have their recorded SHA-256 (checks {', '.join(mismatched)}; the FAIL lines above give the numbers) | "
              + ("the build stops because of another failed check" if decision == "stop" else "the build goes on only with the person's confirmation, which is asked for now"), flush=True)
    if decision == "stop":
        raise SystemExit("STOP: a check on the originals failed (see the FAIL line above)")
    if decision == "confirm":
        describe_originals(downloads, original_incidents(read_baseline(splits / "originals.sha256"), originals, HASHES_RECORDED_AT_DOWNLOAD), tell or (lambda line: print(line, flush=True)))
        approved = bool(confirm) and confirm("the build would make the training and test copies from original files that do not have their recorded SHA-256",
                                             "the copies are made from the files as they are now, and the checks of the build report the mismatch", "nothing is built")
        if originals_decision(failed, approved) != "build":
            print("decision | not built | the hash mismatch of the original files was not confirmed, so nothing was written", flush=True)
            return 2
        print("decision | build | the person confirmed: the copies are made from the original files as they are now", flush=True)
    selected = [d for d in DATASETS if not only or d.name in only]
    records = []
    for ds in selected:
        records += write_dataset(out, downloads, ds, originals)
        print(f"built | {ds.name} | files={len(ds.files)}", flush=True)
    for r in records:
        p = splits / r["path"]
        r["bytes"], r["sha256"] = p.stat().st_size, sha256_file(p)
    out.create_csv(out.path("split_files.csv"), pd.DataFrame(records)[["dataset", "source_file", "split", "role", "path", "rows", "bytes", "sha256"]])
    out.create_csv(out.path("file_tags.csv"), tag_files(downloads, originals))
    out.create_text(out.path("test_set_opening_log.csv"), "opened_at,dataset,reason\n")
    info = {"split_version": SPLIT_VERSION, "salt": SALT, "test_fraction": f"{TEST_NUM}/{TEST_DEN}",
            "built_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "datasets": [d.name for d in selected],
            "limits": {"max_chunk_cells": MAX_CHUNK_CELLS, "max_rows_per_file": MAX_ROWS_PER_FILE, "max_rows_per_dataset": MAX_ROWS_PER_DATASET, "max_columns": MAX_COLUMNS,
                       "max_line_bytes": MAX_LINE_BYTES, "max_original_files": MAX_ORIGINAL_FILES},
            "python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__}
    out.create_text(out.path("build_info.json"), json.dumps(info, indent=1) + "\n")
    rep = run_checks(downloads, splits)
    out.create_text(out.path("Split summary.md"), summary_markdown(splits, info, rep))
    print(f"checks | total={len(rep.rows)} passed={len(rep.rows) - rep.failed} failed={rep.failed}")
    return 1 if rep.failed else 0


def cmd_verify(downloads: Path, splits: Path) -> int:
    """Run every check and print the state of the test sets."""
    rep = run_checks(downloads, splits)
    log = json.loads((splits / "build_info.json").read_text(encoding="utf-8"))
    with open(splits / "test_set_opening_log.csv", encoding="utf-8") as fh:
        opened = max(0, sum(1 for _ in fh) - 1)
    print(f"state | test sets opened (log entries)={opened} | built at={log['built_at']}")
    print(f"checks | total={len(rep.rows)} passed={len(rep.rows) - rep.failed} failed={rep.failed}")
    return 1 if rep.failed else 0


# --------------------------------------------------------------------------------------------
# Summary tables (labels and numbers only; the explanations are in README.md)
# --------------------------------------------------------------------------------------------
def _table(headers: list[str], rows: list[list]) -> str:
    """A Markdown table. Pure."""
    esc = lambda v: str(v).replace("|", "\\|")
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    lines += ["| " + " | ".join(esc(v) for v in r) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def summary_markdown(splits: Path, info: dict, rep: Report) -> str:
    """Text of Split summary.md, from the generated tables and the check results."""
    files = pd.read_csv(splits / "split_files.csv", dtype="str", keep_default_na=False)
    tags = pd.read_csv(splits / "file_tags.csv", dtype="str", keep_default_na=False)
    parts = ["# Split summary (generated by split_pipeline.py)\n",
             f"Built at: {info['built_at']} | split version: {info['split_version']} | salt: `{info['salt']}` | test fraction: {info['test_fraction']} of the units in each stratum\n",
             f"Software: Python {info['python']}, pandas {info['pandas']}, numpy {info['numpy']}\n",
             "## Units per dataset\n"]
    rows, strata_rows = [], []
    for name in info["datasets"]:
        ds = BY_NAME[name]
        u = pd.read_csv(splits / "units" / f"{name}.units.csv", dtype="str", keep_default_na=False)
        n_test = int((u.split == TEST).sum())
        rows.append([name, ds.unit, ds.strata, len(u), len(u) - n_test, n_test, f"{100 * n_test / len(u):.1f}%"])
        for stratum, g in u.groupby("stratum"):
            strata_rows.append([name, stratum, len(g), int((g.split == TRAIN).sum()), int((g.split == TEST).sum())])
    parts.append(_table(["Dataset", "Unit", "Strata", "Units", "Training units", "Test units", "Test share of units"], rows))
    parts.append("## Units per stratum\n")
    parts.append(_table(["Dataset", "Stratum", "Units", "Training units", "Test units"], strata_rows))
    parts.append("## Rows per data file\n")
    d = files[files.role == "data copy"]
    frows = []
    for (ds_name, src), g in d.groupby(["dataset", "source_file"], sort=False):
        tr = int(g[g.split == TRAIN].rows.iloc[0])
        te = int(g[g.split == TEST].rows.iloc[0])
        frows.append([ds_name, src, Path(g.path.iloc[0]).name, tr + te, tr, te])
    parts.append(_table(["Dataset", "Original file", "Name of the copies", "Rows in original", "Rows in training copy", "Rows in test copy"], frows))
    parts.append("## Tags of the original files\n")
    parts.append(_table(["Tag", "Files", "Bytes"], [[t, len(g), int(g.bytes.astype("int64").sum())] for t, g in tags.groupby("tag")]))
    parts.append("## Checks at build time\n")
    parts.append(f"Total: {len(rep.rows)} | passed: {len(rep.rows) - rep.failed} | failed: {rep.failed}\n")
    parts.append(_table(["Result", "Check", "Sample", "Claim tested", "Numbers"],
                        [["PASS" if ok else "FAIL", cid, sample, label, data] for ok, cid, sample, label, data in rep.rows]))
    return "\n".join(parts)


def confirmation_module():
    """The file confirmation.py beside this file, loaded by its path as a module (the import path is left as it is). It holds the question that the build asks."""
    spec = importlib.util.spec_from_file_location("confirmation", HERE / "confirmation.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["baseline", "build", "verify"])
    ap.add_argument("--downloads", type=Path, default=DEFAULT_DOWNLOADS)
    ap.add_argument("--splits", type=Path, default=DEFAULT_SPLITS)
    ap.add_argument("--only", default="", help="comma-separated dataset names (build)")
    ap.add_argument("--add-new", action="store_true", help="baseline: append files that are not yet recorded")
    a = ap.parse_args()
    downloads, splits = a.downloads.resolve(), a.splits.resolve()
    if a.command == "baseline":
        return cmd_baseline(downloads, splits, a.add_new)
    if a.command == "build":
        module = confirmation_module()
        return cmd_build(downloads, splits, [x for x in a.only.split(",") if x] or None, module.ask, module.teller())
    return cmd_verify(downloads, splits)


if __name__ == "__main__":
    sys.exit(main())

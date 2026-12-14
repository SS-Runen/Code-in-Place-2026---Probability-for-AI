#!/usr/bin/env python3
"""Six probes of data files that a data pipeline wrote. Every path is an argument, so the same probes can be run again when more data has been fetched.

Written on 2026-12-14 by the helper agent `program-writer` (Claude Fable 5.2) from the brief `briefs/2 program-writer, data probes.md` of the folder that holds this file's folder.

Use:
    defect_probes_of_the_data.py PROBE [paths as arguments] [--pipeline-dir DIR]
    PROBE is one of: realized-weights, very-complete-and-training-share, price-fields, filer-status-drift, deflation-tier2, download-index, all

What the program prints (standard output): one header line and then tab-separated lines with the four fields `probe`, `case`, `quantity`, `value`. Labels and data only. The time that each probe took goes to the error output in the same form, so that the standard output of two runs on the same files is the same text.

What the program never does:
- It writes no file and deletes none. It only reads the paths it is given and prints.
- It prints no price value (no high, low, close, adjusted close, volume, dividend amount, split factor). From price files it prints counts and bins only.
- It prints no symbol and no identifier of any company. A price file whose symbol belongs to a row of the entity master that is not on the training side, or to no row at all, is not opened; it is counted.
- It prints no address of the download index and no part of one except the host name; keys in addresses are counted and never printed.
- It refuses a path that has a folder named `Secrets` in it.
- It sends nothing to the internet.
- It imports nothing from the pipeline through `sys.path`. A pipeline module is read from `--pipeline-dir` as text, compiled and run in a module object of its own (`load_pipeline_module`), so no `__pycache__` folder is written and `sys.path` and `sys.modules` stay as they were. The two pipeline functions that are called (`core.scoring.compute_realized_stratum_ipw_weights`, `core.deflation_stability.run_full_g1_21_empirical_audit`) only read files and compute.

Bounded memory (the largest object of each part is named in the docstring of its function):
- Tables are streamed row by row where no full list is needed. Where a list is needed, only the named columns are kept and the number of rows is limited by `--max-table-rows`.
- A price file is read only when it is no larger than `--max-file-bytes`; a member of the zip only when it is no larger than `--max-member-bytes`. Larger ones are counted and skipped.
- The zip of filing histories is read member by member. The module `zipfile` itself holds the directory of the archive in memory (one entry per member; measured on 2026-12-14 on the archive of 1,001,984 members: about 0.8 GB resident memory).

Explanations of the quantities stand in the docstrings of the functions `compute_...` and `lines_of_...` below, not in the output.

Quantities that the brief did not list and that were added because they are counts of the same kind and help to read the listed ones: probe 1, the checks of `stratum_train_n`, `stratum_batch1_n` and `draw_probability`, the classes of the symbols, and the count of quoted column names in the text search; probe 3, the readings `r_unchanged` and `factor_squared` of a split event, the bins apart for factors above and below 1, the month pairs with and without a dividend, and the equality of highest and lowest price as numbers beside the equality as text; probe 4, the companies without a status, the share among the companies read, the table of the column's status against the status at the cutoff, and the main members that name an older member which the archive lacks; probe 6, the counts per value of further columns and the count of key-like parameters that are not redacted.
"""
import argparse
import ast
import csv
import json
import math
import os
import re
import sys
import time
import traceback
import types
import zipfile
from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

PROBE_NAMES = (
    "realized-weights",
    "very-complete-and-training-share",
    "price-fields",
    "filer-status-drift",
    "deflation-tier2",
    "download-index",
)
OUTPUT_HEADER = ("probe", "case", "quantity", "value")
TRAIN_SIDE_VALUE = "train_company"
DOMESTIC_FORMS = frozenset({"10-K", "10-Q", "10-K/A", "10-Q/A"})
FOREIGN_FORMS = frozenset({"20-F", "40-F", "6-K", "20-F/A", "40-F/A"})
FILER_STATUS_VALUES = ("domestic", "foreign", "mixed_domestic_foreign")
ZERO_KEYS_OF_PROBE_5 = ("std_1m_pct", "std_12m_pct", "std_60m_pct", "peak_to_trough_pct")
US_MONTHLY_SUFFIX = "_monthly_adj.json"
US_SPLITS_SUFFIX = "_splits.json"
TW_FILE_NAME = re.compile(r"^(.+)_(\d{4})\.json$")
OLDER_MEMBER_NAME = re.compile(r"^CIK(\d{10})-submissions-\d+\.json$")


# ----------------------------------------------------------------------------------------------------------------------
# Small pure helpers
# ----------------------------------------------------------------------------------------------------------------------

def text_of(value):
    """Turns a value into the text of an output field: yes/no for a truth value, `absent` for None, the shortest text that gives the same float back for a float (full precision), and tabs and line ends replaced by spaces. Pure function."""
    if value is True:
        return "yes"
    if value is False:
        return "no"
    if value is None:
        return "absent"
    if isinstance(value, float):
        return repr(value)
    return str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def format_line(line):
    """Joins the four fields of an output line with tabs. Pure function."""
    return "\t".join(text_of(field) for field in line)


def fraction_to_decimals(value, decimals):
    """Writes an exact fraction with a fixed number of decimals, rounded half up in exact arithmetic. Pure function."""
    fraction = Fraction(value)
    with localcontext() as context:
        context.prec = 60
        exact = Decimal(fraction.numerator) / Decimal(fraction.denominator)
        return str(exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP))


def number_or_none(text):
    """Reads a number written as text, with thousands separators allowed. Returns a finite float, or None when the text is no number. Pure function."""
    try:
        value = float(str(text).replace(",", "").strip())
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def previous_month(year_month):
    """Returns the calendar month before `YYYY-MM` in the same form. Pure function."""
    year, month = int(year_month[:4]), int(year_month[5:7])
    if month == 1:
        return f"{year - 1:04d}-12"
    return f"{year:04d}-{month - 1:02d}"


def add_counts(total, part):
    """Returns a new dictionary with the counts of `part` added to those of `total`. Pure function; neither argument is changed."""
    result = dict(total)
    for key, value in part.items():
        result[key] = result.get(key, 0) + value
    return result


def has_secrets_component(path):
    """Says whether a path has a folder or file named `Secrets` in it. Pure function."""
    return "Secrets" in Path(path).parts


# ----------------------------------------------------------------------------------------------------------------------
# Input functions (these read from disk; nothing in this program writes to disk)
# ----------------------------------------------------------------------------------------------------------------------

def checked_path(path):
    """Returns the path as a Path, and refuses a path inside a folder named `Secrets`."""
    if has_secrets_component(path):
        raise PermissionError("a path with a folder named Secrets is refused")
    return Path(path)


def iter_tsv_rows(path):
    """Yields the rows of a tab-separated file as dictionaries, one at a time (no list is built)."""
    with open(checked_path(path), encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def read_tsv_header(path):
    """Returns the column names of a tab-separated file."""
    with open(checked_path(path), encoding="utf-8", newline="") as handle:
        return next(csv.reader(handle, delimiter="\t"), [])


def read_table_columns(path, columns, max_rows):
    """Reads the named columns of a tab-separated file into a list of dictionaries. The list has one small dictionary per row and at most `max_rows` rows (more rows raise an error); a missing column raises an error that names the column."""
    header = read_tsv_header(path)
    missing = [column for column in columns if column not in header]
    if missing:
        raise KeyError("columns missing in the table: " + ", ".join(missing))
    rows = []
    for row in iter_tsv_rows(path):
        if len(rows) >= max_rows:
            raise MemoryError(f"the table has more than {max_rows} rows (--max-table-rows)")
        rows.append({column: (row[column] or "") for column in columns})
    return rows


def list_file_names(directory, max_names):
    """Returns the sorted names of the files of one folder (not of folders below it). The list has at most `max_names` names (more raise an error)."""
    names = []
    with os.scandir(checked_path(directory)) as entries:
        for entry in entries:
            if entry.is_file():
                if len(names) >= max_names:
                    raise MemoryError(f"the folder has more than {max_names} files (--max-file-names)")
                names.append(entry.name)
    return sorted(names)


def read_json_file_bounded(path, max_bytes):
    """Reads one JSON file. Returns the pair (document, reason): the document and an empty reason, or None and one of the labels `larger_than_the_limit`, `not_readable_as_json`. The largest object is the one parsed document of a file of at most `max_bytes` bytes."""
    path = checked_path(path)
    if path.stat().st_size > max_bytes:
        return None, "larger_than_the_limit"
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle), ""
    except (ValueError, UnicodeDecodeError):
        return None, "not_readable_as_json"


def read_zip_member_json(archive, name, max_bytes):
    """Reads one member of an open zip archive as JSON. Returns the pair (document, reason) with the reasons `absent`, `larger_than_the_limit`, `not_readable_as_json`. The largest object is the one parsed member of at most `max_bytes` bytes."""
    try:
        info = archive.getinfo(name)
    except KeyError:
        return None, "absent"
    if info.file_size > max_bytes:
        return None, "larger_than_the_limit"
    try:
        with archive.open(info) as handle:
            return json.loads(handle.read(max_bytes + 1)), ""
    except (ValueError, UnicodeDecodeError):
        return None, "not_readable_as_json"


def load_pipeline_module(pipeline_dir, relative_file):
    """Runs one source file of the pipeline copy in a module object of its own and returns the pair (module, reason).

    The file is read as text, compiled and executed; it is not imported through `sys.path`, the module is not put into `sys.modules`, and no bytecode file is written. A file that needs sibling modules of the pipeline (`from core.x import ...`) therefore fails to load and is reported with the label `not_loadable:<type of the error>`; the two files that this program loads (`core/scoring.py`, `core/deflation_stability.py`) need the standard library only, in both copies that the brief names.
    """
    path = checked_path(Path(pipeline_dir) / relative_file)
    if not path.is_file():
        return None, "file_absent"
    source = path.read_text(encoding="utf-8")
    module = types.ModuleType("pipeline_copy_" + re.sub(r"\W", "_", relative_file))
    module.__file__ = str(path)
    try:
        exec(compile(source, str(path), "exec", dont_inherit=True), module.__dict__)
    except Exception as error:  # the reason names the type only; a message could carry data
        return None, "not_loadable:" + type(error).__name__
    return module, ""


# ----------------------------------------------------------------------------------------------------------------------
# Shared: which price files belong to which row of the entity master
# ----------------------------------------------------------------------------------------------------------------------

def symbols_from_price_file_names(tw_file_names, us_file_names):
    """Finds the symbols in the names of the price files. Pure function.

    Taiwan: `<SYMBOL>_<YEAR>.json` with a year of four digits. United States: `<SYMBOL>_monthly_adj.json` (the monthly series) and `<SYMBOL>_splits.json` (the split events). A company "with data" is a symbol that has at least one Taiwan file or a monthly file of the United States; a symbol with a splits file only is not one.
    Returns a dictionary with `TW` and `US` (sorted lists of the symbols with data), `tw_files_by_symbol` (symbol to sorted file names), `us_symbols_with_splits_file` (sorted list) and `names_of_another_form` (a count). The lists are as long as the lists of names given.
    """
    tw_files_by_symbol = {}
    other = 0
    for name in tw_file_names:
        match = TW_FILE_NAME.match(name)
        if match:
            tw_files_by_symbol.setdefault(match.group(1), []).append(name)
        else:
            other += 1
    us_monthly, us_splits = set(), set()
    for name in us_file_names:
        if name.endswith(US_MONTHLY_SUFFIX) and len(name) > len(US_MONTHLY_SUFFIX):
            us_monthly.add(name[: -len(US_MONTHLY_SUFFIX)])
        elif name.endswith(US_SPLITS_SUFFIX) and len(name) > len(US_SPLITS_SUFFIX):
            us_splits.add(name[: -len(US_SPLITS_SUFFIX)])
        else:
            other += 1
    return {
        "TW": sorted(tw_files_by_symbol),
        "US": sorted(us_monthly),
        "tw_files_by_symbol": {symbol: sorted(names) for symbol, names in tw_files_by_symbol.items()},
        "us_symbols_with_splits_file": sorted(us_splits),
        "names_of_another_form": other,
    }


def index_master_rows_by_symbol(master_rows):
    """Returns a dictionary from (jurisdiction_exchange, primary_symbol) to the list of rows of the entity master with that pair. One entry per row. Pure function."""
    index = {}
    for row in master_rows:
        index.setdefault((row["jurisdiction_exchange"], row["primary_symbol"].strip()), []).append(row)
    return index


def class_of_symbol(rows_with_the_symbol, train_side_value=TRAIN_SIDE_VALUE):
    """Says what the rows of the entity master with one symbol allow. Pure function.

    `not_in_the_entity_master`: no row, so the side is unknown and the file is not opened. `not_training_side`: at least one row with the symbol is not on the training side, so the file is not opened. `one_training_side_row`: exactly one row, on the training side. `several_training_side_rows`: more than one row, all on the training side; the file may be opened, but the company cannot be given one stratum.
    """
    if not rows_with_the_symbol:
        return "not_in_the_entity_master"
    if any(row["side"] != train_side_value for row in rows_with_the_symbol):
        return "not_training_side"
    if len(rows_with_the_symbol) == 1:
        return "one_training_side_row"
    return "several_training_side_rows"


# ----------------------------------------------------------------------------------------------------------------------
# Probe 1: realized-weights
# ----------------------------------------------------------------------------------------------------------------------

def equals_to_recorded_decimals(recorded_text, exact_fraction):
    """Says whether a number recorded with d decimals equals an exact fraction after rounding: the two differ by at most half a unit of the d-th decimal. Returns None when the text is no decimal number. Pure function, exact arithmetic."""
    text = str(recorded_text).strip()
    if not re.fullmatch(r"[+-]?\d+(\.\d+)?", text):
        return None
    decimals = len(text.split(".")[1]) if "." in text else 0
    return abs(Fraction(text) - Fraction(exact_fraction)) <= Fraction(1, 2 * 10 ** decimals)


def data_is_the_first_rows_of_the_order(stratum_sample_rows, rank_column, entity_ids_with_data):
    """Says whether the companies with data of one stratum are exactly the first f rows of that stratum's sample rows when these are ordered by `rank_column` (ascending, as whole numbers; equal ranks keep the order of the file). Returns None when a rank is missing or no whole number. Pure function."""
    try:
        ordered = sorted(stratum_sample_rows, key=lambda row: int(row[rank_column]))
    except (KeyError, ValueError, TypeError):
        return None
    wanted = set(entity_ids_with_data)
    if len(ordered) < len(wanted):
        return False
    return {row["entity_id"] for row in ordered[: len(wanted)]} == wanted


def compute_realized_weights(master_rows, sample_rows, symbols_by_jurisdiction, train_side_value=TRAIN_SIDE_VALUE, taiwan_code="TW"):
    """Computes, per sampling stratum, the weight recorded in the sample file and the weight that the companies with data really carry. Pure function.

    Per stratum: `R` = training-side rows of the stratum in the entity master; `N` = all rows of the stratum in the entity master; `n` = rows of the stratum in the sample file; `f` = companies of the stratum with data (symbols of price files that match exactly one row of the entity master, a training-side row). The weight that makes the f companies stand for the R is R / f; the recorded weight is the column `ipw_weight`; the factor between the two is n / f (= (R / f) / (R / n)).
    The checks of the recorded columns compare, in exact arithmetic, the recorded text with a fraction after rounding to the decimals recorded (`equals_to_recorded_decimals`).
    The share of the total weight that the Taiwan companies with data carry among all companies with data is computed twice: with the recorded weights (the `ipw_weight` of each company's own sample row; a company with data that has no sample row has no recorded weight and is left out and counted) and with R / f.
    Largest objects: one dictionary entry per row of `master_rows` and per row of `sample_rows`.
    Returns a dictionary; `lines_of_realized_weights` turns it into output lines. It also holds `observed_entity_ids` and the weights per company by this program (`weight_train_by_company` = R / f, `weight_frame_by_company` = N / f) for the comparison with the pipeline's function; these are never printed.
    """
    stratum_train, stratum_all = {}, {}
    master_by_id = {}
    for row in master_rows:
        stratum = row["sampling_stratum_id"]
        stratum_all[stratum] = stratum_all.get(stratum, 0) + 1
        if row["side"] == train_side_value:
            stratum_train[stratum] = stratum_train.get(stratum, 0) + 1
        master_by_id[row["entity_id"]] = row
    rows_by_symbol = index_master_rows_by_symbol(master_rows)

    symbol_classes = {"one_training_side_row": 0, "several_training_side_rows": 0, "not_training_side": 0, "not_in_the_entity_master": 0}
    companies_with_data = []
    for jurisdiction in sorted(symbols_by_jurisdiction):
        for symbol in sorted(set(symbols_by_jurisdiction[jurisdiction])):
            rows = rows_by_symbol.get((jurisdiction, symbol), [])
            symbol_class = class_of_symbol(rows, train_side_value)
            symbol_classes[symbol_class] += 1
            if symbol_class == "one_training_side_row":
                companies_with_data.append({"entity_id": rows[0]["entity_id"], "jurisdiction": jurisdiction, "stratum": rows[0]["sampling_stratum_id"]})
    ids_with_data_by_stratum = {}
    for company in companies_with_data:
        ids_with_data_by_stratum.setdefault(company["stratum"], []).append(company["entity_id"])

    sample_by_stratum, sample_by_id = {}, {}
    for row in sample_rows:
        sample_by_stratum.setdefault(row["sampling_stratum_id"], []).append(row)
        sample_by_id[row["entity_id"]] = row

    checks = {
        "sample_rows": 0,
        "sample_rows_that_are_a_training_side_row_of_the_entity_master": 0,
        "sample_rows_whose_stratum_equals_that_of_the_entity_master": 0,
        "sample_rows_whose_stratum_train_n_equals_R": 0,
        "sample_rows_whose_stratum_batch1_n_equals_n": 0,
        "sample_rows_whose_ipw_weight_equals_R_over_n_to_the_decimals_recorded": 0,
        "sample_rows_whose_ipw_weight_equals_stratum_train_n_over_stratum_batch1_n_to_the_decimals_recorded": 0,
        "sample_rows_whose_draw_probability_equals_n_over_R_to_the_decimals_recorded": 0,
    }
    for stratum, rows in sample_by_stratum.items():
        r_count, n_count = stratum_train.get(stratum, 0), len(rows)
        for row in rows:
            checks["sample_rows"] += 1
            master_row = master_by_id.get(row["entity_id"])
            if master_row is not None and master_row["side"] == train_side_value:
                checks["sample_rows_that_are_a_training_side_row_of_the_entity_master"] += 1
            if master_row is not None and master_row["sampling_stratum_id"] == stratum:
                checks["sample_rows_whose_stratum_equals_that_of_the_entity_master"] += 1
            recorded_r = row.get("stratum_train_n", "").strip()
            recorded_n = row.get("stratum_batch1_n", "").strip()
            if recorded_r.isdigit() and int(recorded_r) == r_count:
                checks["sample_rows_whose_stratum_train_n_equals_R"] += 1
            if recorded_n.isdigit() and int(recorded_n) == n_count:
                checks["sample_rows_whose_stratum_batch1_n_equals_n"] += 1
            if equals_to_recorded_decimals(row.get("ipw_weight", ""), Fraction(r_count, n_count)):
                checks["sample_rows_whose_ipw_weight_equals_R_over_n_to_the_decimals_recorded"] += 1
            if recorded_r.isdigit() and recorded_n.isdigit() and int(recorded_n) > 0 and equals_to_recorded_decimals(row.get("ipw_weight", ""), Fraction(int(recorded_r), int(recorded_n))):
                checks["sample_rows_whose_ipw_weight_equals_stratum_train_n_over_stratum_batch1_n_to_the_decimals_recorded"] += 1
            if r_count > 0 and equals_to_recorded_decimals(row.get("draw_probability", ""), Fraction(n_count, r_count)):
                checks["sample_rows_whose_draw_probability_equals_n_over_R_to_the_decimals_recorded"] += 1

    strata_with_data = {}
    weight_train_by_company, weight_frame_by_company = {}, {}
    for stratum in sorted(ids_with_data_by_stratum):
        ids = ids_with_data_by_stratum[stratum]
        r_count, total_count, n_count, f_count = stratum_train.get(stratum, 0), stratum_all.get(stratum, 0), len(sample_by_stratum.get(stratum, [])), len(ids)
        stratum_rows = sample_by_stratum.get(stratum, [])
        strata_with_data[stratum] = {
            "R": r_count,
            "N": total_count,
            "n": n_count,
            "f": f_count,
            "recorded_ipw_weight_values": sorted({row.get("ipw_weight", "") for row in stratum_rows}),
            "weight_R_over_f": Fraction(r_count, f_count),
            "factor_n_over_f": Fraction(n_count, f_count),
            "first_f_rows_by_stratum_draw_rank": data_is_the_first_rows_of_the_order(stratum_rows, "stratum_draw_rank", ids),
            "first_f_rows_by_batch1_priority_rank": data_is_the_first_rows_of_the_order(stratum_rows, "batch1_priority_rank", ids),
        }
        for entity_id in ids:
            weight_train_by_company[entity_id] = Fraction(r_count, f_count)
            weight_frame_by_company[entity_id] = Fraction(total_count, f_count)

    strata_by_n = {}
    for stratum, rows in sample_by_stratum.items():
        strata_by_n[len(rows)] = strata_by_n.get(len(rows), 0) + 1

    recorded_total, recorded_taiwan, without_recorded = Fraction(0), Fraction(0), 0
    realized_total, realized_taiwan = Fraction(0), Fraction(0)
    companies_by_jurisdiction = {}
    for company in companies_with_data:
        companies_by_jurisdiction[company["jurisdiction"]] = companies_by_jurisdiction.get(company["jurisdiction"], 0) + 1
        realized = weight_train_by_company[company["entity_id"]]
        realized_total += realized
        if company["jurisdiction"] == taiwan_code:
            realized_taiwan += realized
        sample_row = sample_by_id.get(company["entity_id"])
        recorded_text = (sample_row or {}).get("ipw_weight", "").strip()
        if sample_row is None or not re.fullmatch(r"\d+(\.\d+)?", recorded_text):
            without_recorded += 1
            continue
        recorded_total += Fraction(recorded_text)
        if company["jurisdiction"] == taiwan_code:
            recorded_taiwan += Fraction(recorded_text)

    factors = [entry["factor_n_over_f"] for entry in strata_with_data.values()]
    positive_factors = [factor for factor in factors if factor > 0]
    return {
        "symbol_classes": symbol_classes,
        "companies_with_data": len(companies_with_data),
        "companies_with_data_by_jurisdiction": companies_by_jurisdiction,
        "companies_with_data_that_have_no_row_in_the_sample_file": sum(1 for company in companies_with_data if company["entity_id"] not in sample_by_id),
        "checks": checks,
        "strata_with_data": strata_with_data,
        "strata_in_the_sample_file_by_n": strata_by_n,
        "strata_in_the_sample_file": len(sample_by_stratum),
        "strata_in_the_sample_file_without_data": sum(1 for stratum in sample_by_stratum if stratum not in strata_with_data),
        "strata_of_the_training_side": len(stratum_train),
        "strata_of_the_training_side_without_data": sum(1 for stratum in stratum_train if stratum not in strata_with_data),
        "training_side_companies_in_the_strata_with_data": sum(stratum_train.get(stratum, 0) for stratum in strata_with_data),
        "training_side_companies_in_all_strata": sum(stratum_train.values()),
        "largest_factor": max(factors) if factors else None,
        "smallest_factor": min(factors) if factors else None,
        "largest_factor_divided_by_smallest": (max(positive_factors) / min(positive_factors)) if positive_factors and len(positive_factors) == len(factors) else None,
        "taiwan_share_of_weight_recorded": (recorded_taiwan / recorded_total) if recorded_total > 0 else None,
        "taiwan_share_of_weight_R_over_f": (realized_taiwan / realized_total) if realized_total > 0 else None,
        "companies_with_data_without_a_recorded_weight": without_recorded,
        "observed_entity_ids": sorted(company["entity_id"] for company in companies_with_data),
        "weight_train_by_company": weight_train_by_company,
        "weight_frame_by_company": weight_frame_by_company,
    }


def float_or_none(fraction):
    """Returns the float of a fraction, or None for None. Pure function."""
    return None if fraction is None else float(fraction)


def lines_of_realized_weights(result, probe="realized-weights"):
    """Turns the result of `compute_realized_weights` into output lines (a list as long as the strata with data times ten, plus about forty). It leaves out the entity identifiers and the weights per company. Pure function."""
    lines = []
    for label, count in result["symbol_classes"].items():
        lines.append((probe, "symbols_in_price_file_names", label, count))
    lines.append((probe, "companies_with_data", "companies", result["companies_with_data"]))
    for jurisdiction in sorted(result["companies_with_data_by_jurisdiction"]):
        lines.append((probe, "companies_with_data", "companies_of_" + jurisdiction, result["companies_with_data_by_jurisdiction"][jurisdiction]))
    lines.append((probe, "companies_with_data", "companies_that_have_no_row_in_the_sample_file", result["companies_with_data_that_have_no_row_in_the_sample_file"]))
    for label, count in result["checks"].items():
        lines.append((probe, "recorded_columns_of_the_sample_file", label, count))
    for stratum, entry in result["strata_with_data"].items():
        lines.append((probe, stratum, "R_training_side_companies_in_the_entity_master", entry["R"]))
        lines.append((probe, stratum, "N_companies_in_the_entity_master", entry["N"]))
        lines.append((probe, stratum, "n_rows_in_the_sample_file", entry["n"]))
        lines.append((probe, stratum, "f_companies_with_data", entry["f"]))
        lines.append((probe, stratum, "recorded_ipw_weight", ";".join(entry["recorded_ipw_weight_values"]) if entry["recorded_ipw_weight_values"] else None))
        lines.append((probe, stratum, "weight_R_over_f", float(entry["weight_R_over_f"])))
        lines.append((probe, stratum, "factor_n_over_f", float(entry["factor_n_over_f"])))
        for column in ("stratum_draw_rank", "batch1_priority_rank"):
            answer = entry["first_f_rows_by_" + column]
            lines.append((probe, stratum, "companies_with_data_are_exactly_the_first_f_rows_by_" + column, "not_decidable" if answer is None else answer))
    for n_count in sorted(result["strata_in_the_sample_file_by_n"]):
        lines.append((probe, "strata_in_the_sample_file_by_n", f"strata_with_n_equal_{n_count}", result["strata_in_the_sample_file_by_n"][n_count]))
    for label in ("strata_in_the_sample_file", "strata_in_the_sample_file_without_data", "strata_of_the_training_side", "strata_of_the_training_side_without_data", "training_side_companies_in_the_strata_with_data", "training_side_companies_in_all_strata"):
        lines.append((probe, "summary", label, result[label]))
    lines.append((probe, "summary", "strata_with_data", len(result["strata_with_data"])))
    for label in ("largest_factor", "smallest_factor", "largest_factor_divided_by_smallest"):
        lines.append((probe, "summary", label + ("_n_over_f" if label != "largest_factor_divided_by_smallest" else ""), float_or_none(result[label])))
    lines.append((probe, "summary", "share_of_total_weight_carried_by_taiwan_companies_with_data_recorded_weights", float_or_none(result["taiwan_share_of_weight_recorded"])))
    lines.append((probe, "summary", "share_of_total_weight_carried_by_taiwan_companies_with_data_weights_R_over_f", float_or_none(result["taiwan_share_of_weight_R_over_f"])))
    lines.append((probe, "summary", "companies_with_data_without_a_recorded_weight_left_out_of_the_recorded_share", result["companies_with_data_without_a_recorded_weight"]))
    return lines


def compare_with_pipeline_weights(pipeline_result, my_weight_by_company):
    """Compares the weights per company of the pipeline's function with this program's. Returns the largest absolute difference over this program's companies (None when a company is missing in the pipeline's result or there is no company) and the number of companies in the pipeline's result. Pure function."""
    theirs = pipeline_result.get("ipw_weight_by_company", {})
    differences = []
    for entity_id, mine in my_weight_by_company.items():
        if entity_id not in theirs:
            return None, len(theirs)
        differences.append(abs(float(theirs[entity_id]) - float(mine)))
    return (max(differences) if differences else None), len(theirs)


def lines_of_pipeline_weight_comparison(scoring_module, load_reason, result, master_rows, train_side_value=TRAIN_SIDE_VALUE, probe="realized-weights"):
    """Calls `compute_realized_stratum_ipw_weights` of the given pipeline module, when it exists, with the companies with data, once per weight basis, and returns the lines of the comparison. When the function does not exist the one line `function_present ... no` is returned. A failure of the call is reported by the type of the error only. Pure given a pure pipeline function."""
    name = "core.scoring.compute_realized_stratum_ipw_weights"
    function = getattr(scoring_module, "compute_realized_stratum_ipw_weights", None) if scoring_module is not None else None
    if function is None:
        lines = [(probe, "function_present", name, False)]
        if load_reason:
            lines.append((probe, "function_present", "core/scoring.py", load_reason))
        return lines
    lines = [(probe, "function_present", name, True)]
    for basis, mine in (("train", result["weight_train_by_company"]), ("frame", result["weight_frame_by_company"])):
        case = "pipeline_function_weight_basis_" + basis
        try:
            theirs = function(list(result["observed_entity_ids"]), master_rows, side=train_side_value, weight_basis=basis)
        except Exception as error:  # the type only: a message of the pipeline's function can hold an identifier
            lines.append((probe, case, "call_failed_with", type(error).__name__))
            continue
        largest, companies = compare_with_pipeline_weights(theirs, mine)
        lines.append((probe, case, "companies_in_its_result", companies))
        lines.append((probe, case, "largest_absolute_difference_between_its_weights_and_this_programs", "not_computable_a_company_is_missing_in_its_result_or_there_is_no_company" if largest is None else largest))
        lines.append((probe, case, "covered_strata", len(theirs.get("covered_strata", []))))
        lines.append((probe, case, "missing_strata", len(theirs.get("missing_strata", []))))
        lines.append((probe, case, "is_partial_frame", theirs.get("is_partial_frame")))
    return lines


QUOTED_RECORDED_COLUMN = re.compile(r"""["'](ipw_weight|draw_probability)["']""")


def matching_source_lines(lines_of_text, needles, cut=160):
    """Yields (line number, line cut to `cut` characters) for the lines of an iterable of text lines that hold one of the needles. Pure function; no list is built."""
    for number, text in enumerate(lines_of_text, start=1):
        if any(needle in text for needle in needles):
            yield number, text.strip()[:cut]


def iter_python_files(pipeline_dir):
    """Yields the `.py` files below a folder in sorted order, as paths relative to the folder. Folders named `Secrets` and `__pycache__` are not entered."""
    root = checked_path(pipeline_dir)
    for folder, folder_names, file_names in os.walk(root):
        folder_names[:] = sorted(name for name in folder_names if name not in ("Secrets", "__pycache__"))
        for file_name in sorted(file_names):
            if file_name.endswith(".py"):
                yield (Path(folder) / file_name).relative_to(root)


def probe_realized_weights(args):
    """Probe 1. Reads the entity master (five columns, all rows), the sample file (all rows), the names of the price files (no price file is opened) and the `.py` files of the pipeline copy line by line. Yields output lines.

    The text search counts every line that holds the letters `ipw_weight` or `draw_probability`, so it also finds longer names such as `ipw_weight_by_company`; a second count gives the lines among them that hold one of the two names as a quoted text (in double or single quotes), which is how a program names a column of the sample file.
    """
    probe = "realized-weights"
    master_rows = read_table_columns(args.entity_master, ("entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side"), args.max_table_rows)
    sample_rows = read_table_columns(args.sample, ("batch1_priority_rank", "entity_id", "sampling_stratum_id", "stratum_train_n", "stratum_draw_rank", "stratum_batch1_n", "draw_probability", "ipw_weight"), args.max_table_rows)
    symbols = symbols_from_price_file_names(list_file_names(args.tw_dir, args.max_file_names), list_file_names(args.us_dir, args.max_file_names))
    result = compute_realized_weights(master_rows, sample_rows, {"TW": symbols["TW"], "US": symbols["US"]})
    yield from lines_of_realized_weights(result, probe)
    if args.pipeline_dir is None:
        yield (probe, "not_run", "missing_argument_for_the_pipeline_function_and_the_text_search", "--pipeline-dir")
        return
    module, reason = load_pipeline_module(args.pipeline_dir, "core/scoring.py")
    yield from lines_of_pipeline_weight_comparison(module, reason, result, master_rows, probe=probe)
    needles = ("ipw_weight", "draw_probability")
    total = quoted = files = 0
    for relative in iter_python_files(args.pipeline_dir):
        files += 1
        with open(Path(args.pipeline_dir) / relative, encoding="utf-8", errors="replace") as handle:
            for number, text in matching_source_lines(handle, needles):
                total += 1
                quoted += int(bool(QUOTED_RECORDED_COLUMN.search(text)))
                yield (probe, f"{relative.as_posix()}:{number}", "line_that_holds_ipw_weight_or_draw_probability", text)
    yield (probe, "text_search_of_the_py_files_of_the_pipeline_dir", "py_files_searched", files)
    yield (probe, "text_search_of_the_py_files_of_the_pipeline_dir", "lines_that_hold_ipw_weight_or_draw_probability", total)
    yield (probe, "text_search_of_the_py_files_of_the_pipeline_dir", "of_those_the_lines_whose_first_160_characters_hold_one_of_the_two_names_as_a_quoted_text", quoted)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 2: very-complete-and-training-share
# ----------------------------------------------------------------------------------------------------------------------

def satisfies_very_complete_rule(row):
    """The rule `sec_tagged_reporter == 'yes' and anchor_ge80_count >= 9 and xbrl_n_fys >= 5`. Returns None when a count is no whole number. Pure function."""
    try:
        anchors, years = int(row["anchor_ge80_count"]), int(row["xbrl_n_fys"])
    except (KeyError, ValueError, TypeError):
        return None
    return row.get("sec_tagged_reporter") == "yes" and anchors >= 9 and years >= 5


def round_half_up_of_share(size, share_text):
    """Returns `size × share` rounded half up to a whole number, in exact decimal arithmetic (the share is read from its text, for example "0.2"). Pure function."""
    return int((Decimal(int(size)) * Decimal(str(share_text))).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def compute_very_complete_and_training_share(master_rows, train_side_value=TRAIN_SIDE_VALUE, test_share_text="0.2", max_distinct_values=50):
    """Counts the rows of the entity master by the completeness rule and by stratum and side. Pure function over an iterable of rows; the rows are read once and not kept.

    The "test side" of a stratum is every row whose `side` is not the training-side value. The largest objects are one small dictionary entry per stratum and at most `max_distinct_values` distinct values of the column `is_very_complete_v1` (further distinct values are counted together).
    """
    counts = {
        "rows": 0,
        "rows_with_is_very_complete_v1_equal_to_yes": 0,
        "rows_that_satisfy_the_rule_tagged_and_anchor_ge80_count_at_least_9_and_xbrl_n_fys_at_least_5": 0,
        "rows_where_the_rule_and_the_column_disagree": 0,
        "rows_whose_counts_are_no_whole_numbers": 0,
        "rows_tagged_with_anchor_ge90_count_equal_to_12": 0,
        "rows_tagged_with_anchor_ge90_count_at_least_11": 0,
    }
    distinct_values, further_values = {}, 0
    strata = {}
    for row in master_rows:
        counts["rows"] += 1
        column_value = row.get("is_very_complete_v1", "")
        if column_value in distinct_values or len(distinct_values) < max_distinct_values:
            distinct_values[column_value] = distinct_values.get(column_value, 0) + 1
        else:
            further_values += 1
        column_yes = column_value == "yes"
        rule = satisfies_very_complete_rule(row)
        if rule is None:
            counts["rows_whose_counts_are_no_whole_numbers"] += 1
        counts["rows_with_is_very_complete_v1_equal_to_yes"] += int(column_yes)
        counts["rows_that_satisfy_the_rule_tagged_and_anchor_ge80_count_at_least_9_and_xbrl_n_fys_at_least_5"] += int(bool(rule))
        counts["rows_where_the_rule_and_the_column_disagree"] += int(bool(rule) != column_yes)
        try:
            anchors_90 = int(row.get("anchor_ge90_count", ""))
        except (ValueError, TypeError):
            anchors_90 = None
        if row.get("sec_tagged_reporter") == "yes" and anchors_90 is not None:
            counts["rows_tagged_with_anchor_ge90_count_equal_to_12"] += int(anchors_90 == 12)
            counts["rows_tagged_with_anchor_ge90_count_at_least_11"] += int(anchors_90 >= 11)
        entry = strata.setdefault(row.get("sampling_stratum_id", ""), {"size": 0, "train": 0})
        entry["size"] += 1
        entry["train"] += int(row.get("side") == train_side_value)

    per_stratum = {}
    not_half_up = 0
    for stratum in sorted(strata):
        size, train = strata[stratum]["size"], strata[stratum]["train"]
        expected_test = round_half_up_of_share(size, test_share_text)
        not_half_up += int(size - train != expected_test)
        per_stratum[stratum] = {"size": size, "train": train, "test": size - train, "expected_test": expected_test, "training_share": Fraction(train, size)}
    shares = [entry["training_share"] for entry in per_stratum.values()]
    smallest, largest = (min(shares), max(shares)) if shares else (None, None)
    return {
        "counts": counts,
        "distinct_values": distinct_values,
        "rows_with_further_distinct_values": further_values,
        "per_stratum": per_stratum,
        "strata": len(per_stratum),
        "smallest_training_share": smallest,
        "largest_training_share": largest,
        "largest_over_smallest_minus_1_percent": ((largest / smallest - 1) * 100) if shares and smallest > 0 else None,
        "strata_whose_test_side_count_is_not_the_half_up_rounding": not_half_up,
        "test_share_text": str(test_share_text),
    }


def lines_of_very_complete_and_training_share(result, probe="very-complete-and-training-share"):
    """Turns the result of `compute_very_complete_and_training_share` into output lines (five per stratum plus about twenty). Shares are written with 6 decimals, the percentage with 4, both rounded half up from the exact fractions. Pure function."""
    lines = []
    for value in sorted(result["distinct_values"], key=lambda key: (-result["distinct_values"][key], key)):
        lines.append((probe, "distinct_values_of_is_very_complete_v1", "rows_with_the_value_" + (value if value != "" else "(empty)"), result["distinct_values"][value]))
    if result["rows_with_further_distinct_values"]:
        lines.append((probe, "distinct_values_of_is_very_complete_v1", "rows_with_further_values_not_listed", result["rows_with_further_distinct_values"]))
    for label, count in result["counts"].items():
        lines.append((probe, "entity_master", label, count))
    for stratum, entry in result["per_stratum"].items():
        lines.append((probe, stratum, "companies", entry["size"]))
        lines.append((probe, stratum, "training_side_companies", entry["train"]))
        lines.append((probe, stratum, "training_share", fraction_to_decimals(entry["training_share"], 6)))
        lines.append((probe, stratum, "companies_not_on_the_training_side", entry["test"]))
        lines.append((probe, stratum, f"companies_times_{result['test_share_text']}_rounded_half_up", entry["expected_test"]))
    lines.append((probe, "summary", "strata", result["strata"]))
    lines.append((probe, "summary", "smallest_training_share", None if result["smallest_training_share"] is None else fraction_to_decimals(result["smallest_training_share"], 6)))
    lines.append((probe, "summary", "largest_training_share", None if result["largest_training_share"] is None else fraction_to_decimals(result["largest_training_share"], 6)))
    lines.append((probe, "summary", "largest_share_divided_by_smallest_share_minus_1_in_percent", None if result["largest_over_smallest_minus_1_percent"] is None else fraction_to_decimals(result["largest_over_smallest_minus_1_percent"], 4)))
    lines.append((probe, "summary", f"strata_whose_count_not_on_the_training_side_is_not_companies_times_{result['test_share_text']}_rounded_half_up", result["strata_whose_test_side_count_is_not_the_half_up_rounding"]))
    return lines


def probe_very_complete_and_training_share(args):
    """Probe 2. Streams the entity master once. Yields output lines."""
    result = compute_very_complete_and_training_share(iter_tsv_rows(args.entity_master), test_share_text=args.test_share)
    yield from lines_of_very_complete_and_training_share(result)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 3: price-fields
# ----------------------------------------------------------------------------------------------------------------------

def bin_of_q(q):
    """The bin of a ratio q that would be 1 if a reading held: within 5% of 1 (|q − 1| ≤ 0.05), within 20% of 1 but not 5% (0.05 < |q − 1| ≤ 0.20), or outside. The comparison is made in binary floating point, so a q that lies on a boundary to within about 1e-16 (for example 0.95, whose distance from 1 is 0.050000000000000044 in binary) can fall on either side of it. Pure function."""
    distance = abs(q - 1.0)
    if distance <= 0.05:
        return "within_5_percent_of_1"
    if distance <= 0.20:
        return "within_20_percent_of_1_but_not_5_percent"
    return "outside_20_percent_of_1"


def ratio_by_month_of_series(series):
    """Returns (r by month, months with more than one row) for a monthly series `date -> fields`, where r(t) = close(t) / adjusted close(t). A month whose close or adjusted close is no number above 0 gets None. When a month has several rows the latest date stands for it. One entry per month. Pure function."""
    ratios, rows_per_month = {}, {}
    for date in sorted(series):
        fields = series[date] if isinstance(series[date], dict) else {}
        month = str(date)[:7]
        rows_per_month[month] = rows_per_month.get(month, 0) + 1
        close, adjusted = number_or_none(fields.get("4. close")), number_or_none(fields.get("5. adjusted close"))
        ratios[month] = (close / adjusted) if close is not None and adjusted is not None and close > 0.0 and adjusted > 0.0 else None
    return ratios, sum(1 for count in rows_per_month.values() if count > 1)


def half_unit_of_last_decimal(number_text):
    """Half a unit of the last decimal that a number is written with ("12.3400" gives 0.00005; "12" gives 0.5): the most that rounding to the recorded decimals can have moved the number. Pure function."""
    text = str(number_text).replace(",", "").strip()
    decimals = len(text.split(".")[1]) if "." in text else 0
    return 0.5 * 10.0 ** (-decimals)


def rounding_bound_by_month_of_series(series):
    """Returns, per month of a monthly series, the largest relative change of r(t) = close(t) / adjusted close(t) that the rounding of the two recorded numbers can cause, to first order: half a unit of the last decimal of the close divided by the close, plus the same for the adjusted close. None where r is not readable. The latest date of a month stands for it, as in `ratio_by_month_of_series`. One entry per month. Pure function."""
    bounds = {}
    for date in sorted(series):
        fields = series[date] if isinstance(series[date], dict) else {}
        close, adjusted = number_or_none(fields.get("4. close")), number_or_none(fields.get("5. adjusted close"))
        if close is not None and adjusted is not None and close > 0.0 and adjusted > 0.0:
            bounds[str(date)[:7]] = half_unit_of_last_decimal(fields.get("4. close")) / close + half_unit_of_last_decimal(fields.get("5. adjusted close")) / adjusted
        else:
            bounds[str(date)[:7]] = None
    return bounds


def month_pair_counts(ratio_by_month, bound_by_month, dividend_by_month, months_left_out):
    """Counts the pairs of consecutive calendar months (t - 1, t) of one company by two questions: is there a dividend above 0 in month t, and does r differ between the two months by more than rounding can explain (|r(t - 1) / r(t) - 1| above 1.01 x (bound of t - 1 + bound of t) + 1e-9)? Pairs whose later month is in `months_left_out` (the effective months of split events) and pairs with an unreadable r are not put into these four classes; they are counted apart, as are the months whose month before is not in the series (the first month of a series and every month after a gap), so that the classes and these three counts add up to the months of the series. For the pairs with a dividend in which r differs it also counts those in which r is smaller in the later month. Pure function; returns counts only."""
    prefix = "us_month_pairs_outside_split_months|"
    counts = {}
    for month in sorted(ratio_by_month):
        before = previous_month(month)
        left_out = ("us_months_whose_month_before_is_not_in_the_series" if before not in ratio_by_month
                    else "us_month_pairs_left_out_because_the_later_month_is_an_effective_month_of_a_split_event" if month in months_left_out
                    else "us_month_pairs_left_out_because_r_is_not_readable" if ratio_by_month[month] is None or ratio_by_month[before] is None
                    else "")
        if left_out:
            counts[left_out] = counts.get(left_out, 0) + 1
            continue
        differs = abs(ratio_by_month[before] / ratio_by_month[month] - 1.0) > 1.01 * (bound_by_month[before] + bound_by_month[month]) + 1e-9
        dividend = bool(dividend_by_month.get(month))
        key = prefix + ("dividend_above_0_in_the_later_month" if dividend else "no_dividend_in_the_later_month") + ("|r_differs_by_more_than_rounding" if differs else "|r_is_the_same_up_to_rounding")
        counts[key] = counts.get(key, 0) + 1
        if dividend and differs and ratio_by_month[month] < ratio_by_month[before]:
            key = prefix + "dividend_above_0_in_the_later_month|r_is_smaller_in_the_later_month"
            counts[key] = counts.get(key, 0) + 1
    return counts


def evaluate_split_event(event, ratio_by_month):
    """Evaluates one split event against the series of r(t) = close(t) / adjusted close(t). Pure function.

    Returns (reason, ratio, factor). With an empty reason, `ratio` = r(month before the effective month) / r(effective month) and `factor` is the split factor. Otherwise the reason says why the event could not be evaluated:
    `factor_not_readable` (the split factor is no number above 0); `no_such_month_in_the_series` (the effective month is not in the series, or the month before it is missing although the series begins earlier); `no_month_before` (the effective month is the first month of the series); `price_not_readable` (a close or adjusted close of one of the two months is no number above 0).
    """
    factor = number_or_none(event.get("split_factor") if isinstance(event, dict) else None)
    if factor is None or factor <= 0.0:
        return "factor_not_readable", None, None
    effective = str(event.get("effective_date", ""))[:7]
    if not re.fullmatch(r"\d{4}-\d{2}", effective) or effective not in ratio_by_month:
        return "no_such_month_in_the_series", None, None
    before = previous_month(effective)
    if before not in ratio_by_month:
        return ("no_month_before" if effective == min(ratio_by_month) else "no_such_month_in_the_series"), None, None
    if ratio_by_month[effective] is None or ratio_by_month[before] is None:
        return "price_not_readable", None, None
    return "", ratio_by_month[before] / ratio_by_month[effective], factor


def us_company_counts(monthly_document, splits_document, window_end):
    """Counts for one company of the United States from its monthly document and its splits document (None when the company has no readable splits file). Pure function; returns a dictionary of counts only, no price.

    Readings of a split event, each of which would give a q of 1: `direct`, q = (r(month before) / r(effective month)) / split factor; `inverse`, q = (r(effective month) / r(month before)) / split factor. Two more readings were added to the two of the brief, so that an event outside both can be told from noise: `r_unchanged`, q = r(month before) / r(effective month) (the ratio of close to adjusted close does not move at the split), and `factor_squared`, q = (r(month before) / r(effective month)) / (split factor x split factor) (r moves by the square of the factor; added on 2026-12-14 after the first run on the real files showed one event outside the other three readings). Each q is put into a bin by `bin_of_q`. The bins are also counted apart for the events whose factor is above 1 and for those whose factor is below 1.
    Outside the effective months of split events (of every event with a readable date), the pairs of consecutive months are counted by `month_pair_counts`: does r move when there is a dividend, and only then? These counts were added to the brief's list as well.
    For a company without a split event (a splits document with an empty list): is r(t) constant over its months (largest r divided by smallest r, minus 1, at most 1e-6)? The months with a dividend above 0 of such a company are counted as months (a month with several rows counts once).
    For a company without a readable splits file neither split events nor month pairs are counted, because the months to leave out are not known.
    Highest price equal to lowest price is counted twice: as text (the two fields are the same text after stripping blanks, the pipeline's comparison) and as numbers (both fields are numbers and equal).
    """
    counts = {"us_companies": 1}
    series = monthly_document.get("Monthly Adjusted Time Series") if isinstance(monthly_document, dict) else None
    series = series if isinstance(series, dict) else {}
    counts["us_monthly_rows"] = len(series)
    counts["us_companies_with_zero_monthly_rows"] = int(len(series) == 0)
    dividend_months = 0
    dividend_by_month = {}
    for date, fields in series.items():
        fields = fields if isinstance(fields, dict) else {}
        counts["us_rows_whose_month_lies_after_the_window_end"] = counts.get("us_rows_whose_month_lies_after_the_window_end", 0) + int(str(date)[:7] > window_end)
        high_text, low_text = str(fields.get("2. high", "")).strip(), str(fields.get("3. low", "")).strip()
        high, low = number_or_none(high_text), number_or_none(low_text)
        counts["us_rows_whose_highest_price_equals_the_lowest_as_text"] = counts.get("us_rows_whose_highest_price_equals_the_lowest_as_text", 0) + int(high_text == low_text)
        counts["us_rows_whose_highest_price_equals_the_lowest_as_numbers"] = counts.get("us_rows_whose_highest_price_equals_the_lowest_as_numbers", 0) + int(high is not None and low is not None and high == low)
        dividend = number_or_none(fields.get("7. dividend amount"))
        dividend_months += int(dividend is not None and dividend > 0.0)
        dividend_by_month[str(date)[:7]] = dividend_by_month.get(str(date)[:7], False) or (dividend is not None and dividend > 0.0)
    counts["us_rows_with_a_dividend_amount_above_0"] = dividend_months
    ratio_by_month, months_with_several_rows = ratio_by_month_of_series(series)
    counts["us_months_with_more_than_one_row"] = months_with_several_rows

    if splits_document is None:
        counts["us_companies_without_a_readable_splits_file"] = 1
        return counts
    events = splits_document.get("data") if isinstance(splits_document, dict) else None
    events = events if isinstance(events, list) else []
    counts["us_split_events"] = len(events)
    counts["us_companies_with_at_least_one_split_event"] = int(len(events) > 0)
    counts["us_companies_with_no_split_event"] = int(len(events) == 0)
    effective_months = set()
    for event in events:
        effective_months.add(str(event.get("effective_date", ""))[:7] if isinstance(event, dict) else "")
        readable_factor = number_or_none(event.get("split_factor") if isinstance(event, dict) else None)
        if readable_factor is not None and readable_factor > 0.0:
            key = "us_split_events_with_a_factor_" + ("above_1" if readable_factor > 1.0 else "below_1" if readable_factor < 1.0 else "equal_to_1")
            counts[key] = counts.get(key, 0) + 1
        reason, ratio, factor = evaluate_split_event(event, ratio_by_month)
        if reason:
            key = "us_split_events_not_evaluated|" + reason
            counts[key] = counts.get(key, 0) + 1
            continue
        counts["us_split_events_evaluated"] = counts.get("us_split_events_evaluated", 0) + 1
        for reading, q in (("direct", ratio / factor), ("inverse", (1.0 / ratio) / factor), ("r_unchanged", ratio), ("factor_squared", ratio / (factor * factor))):
            keys = [f"us_split_events|reading_{reading}|{bin_of_q(q)}"]
            if factor != 1.0:
                keys.append(f"us_split_events_with_a_factor_{'above_1' if factor > 1.0 else 'below_1'}|reading_{reading}|{bin_of_q(q)}")
            for key in keys:
                counts[key] = counts.get(key, 0) + 1
    counts = add_counts(counts, month_pair_counts(ratio_by_month, rounding_bound_by_month_of_series(series), dividend_by_month, effective_months))
    if not events:
        readable = [ratio for ratio in ratio_by_month.values() if ratio is not None]
        if readable and (max(readable) / min(readable) - 1.0) > 1e-6:
            counts["us_companies_with_no_split_event_in_which_r_is_not_constant"] = 1
            counts["us_months_with_a_dividend_above_0_in_those_companies"] = sum(1 for has_dividend in dividend_by_month.values() if has_dividend)
        else:
            counts["us_companies_with_no_split_event_in_which_r_is_constant"] = 1
            counts["us_months_with_a_dividend_above_0_in_the_companies_with_constant_r"] = sum(1 for has_dividend in dividend_by_month.values() if has_dividend)
    return counts


def tw_file_counts(document):
    """Counts for one Taiwan file (one company and year; rows are months). Pure function; counts only.

    The columns of the highest and the lowest price are found by the names `最高價` and `最低價` in `fields`; without them the third and fourth column are taken, as the pipeline does. A file whose `stat` is not `OK` or whose `data` is no list has no rows and is counted.
    """
    counts = {"tw_files_read": 1}
    if not isinstance(document, dict) or document.get("stat") != "OK" or not isinstance(document.get("data"), list):
        counts["tw_files_whose_stat_is_not_OK_or_without_rows_list"] = 1
        return counts
    fields = document.get("fields") if isinstance(document.get("fields"), list) else []
    high_index = fields.index("最高價") if "最高價" in fields else 2
    low_index = fields.index("最低價") if "最低價" in fields else 3
    counts["tw_monthly_rows"] = 0
    counts["tw_rows_whose_highest_price_equals_the_lowest_as_text"] = 0
    counts["tw_rows_whose_highest_price_equals_the_lowest_as_numbers"] = 0
    for row in document["data"]:
        counts["tw_monthly_rows"] += 1
        if not isinstance(row, list) or len(row) <= max(high_index, low_index):
            counts["tw_rows_without_the_two_price_columns"] = counts.get("tw_rows_without_the_two_price_columns", 0) + 1
            continue
        high_text, low_text = str(row[high_index]).strip(), str(row[low_index]).strip()
        high, low = number_or_none(high_text), number_or_none(low_text)
        counts["tw_rows_whose_highest_price_equals_the_lowest_as_text"] += int(high_text == low_text)
        counts["tw_rows_whose_highest_price_equals_the_lowest_as_numbers"] += int(high is not None and low is not None and high == low)
    return counts


PRICE_FIELD_QUANTITIES = (
    "us_files_in_the_folder", "us_monthly_files", "us_splits_files", "us_files_of_another_name_form",
    "us_companies", "us_companies_not_opened_because_the_symbol_is_not_training_side", "us_companies_not_opened_because_the_symbol_is_not_in_the_entity_master", "us_companies_whose_monthly_file_was_not_read",
    "us_companies_with_zero_monthly_rows", "us_monthly_rows", "us_rows_whose_month_lies_after_the_window_end",
    "us_rows_whose_highest_price_equals_the_lowest_as_text", "us_rows_whose_highest_price_equals_the_lowest_as_numbers", "us_rows_with_a_dividend_amount_above_0", "us_months_with_more_than_one_row",
    "us_split_events", "us_companies_with_at_least_one_split_event", "us_companies_with_no_split_event", "us_companies_without_a_readable_splits_file",
    "us_split_events_with_a_factor_above_1", "us_split_events_with_a_factor_below_1", "us_split_events_with_a_factor_equal_to_1",
    "us_split_events_evaluated",
    "us_split_events_not_evaluated|no_month_before", "us_split_events_not_evaluated|no_such_month_in_the_series", "us_split_events_not_evaluated|factor_not_readable", "us_split_events_not_evaluated|price_not_readable",
) + tuple(
    f"us_split_events{factor_class}|reading_{reading}|{bin_label}"
    for factor_class in ("", "_with_a_factor_above_1", "_with_a_factor_below_1")
    for reading in ("direct", "inverse", "r_unchanged", "factor_squared")
    for bin_label in ("within_5_percent_of_1", "within_20_percent_of_1_but_not_5_percent", "outside_20_percent_of_1")
) + (
    "us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_differs_by_more_than_rounding",
    "us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_is_smaller_in_the_later_month",
    "us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_is_the_same_up_to_rounding",
    "us_month_pairs_outside_split_months|no_dividend_in_the_later_month|r_differs_by_more_than_rounding",
    "us_month_pairs_outside_split_months|no_dividend_in_the_later_month|r_is_the_same_up_to_rounding",
    "us_month_pairs_left_out_because_the_later_month_is_an_effective_month_of_a_split_event", "us_month_pairs_left_out_because_r_is_not_readable", "us_months_whose_month_before_is_not_in_the_series",
    "us_companies_with_no_split_event_in_which_r_is_not_constant", "us_months_with_a_dividend_above_0_in_those_companies",
    "us_companies_with_no_split_event_in_which_r_is_constant", "us_months_with_a_dividend_above_0_in_the_companies_with_constant_r",
    "tw_files_in_the_folder", "tw_files_of_another_name_form", "tw_companies", "tw_companies_not_opened_because_the_symbol_is_not_training_side", "tw_companies_not_opened_because_the_symbol_is_not_in_the_entity_master",
    "tw_files_read", "tw_files_not_read", "tw_files_whose_stat_is_not_OK_or_without_rows_list", "tw_monthly_rows",
    "tw_rows_whose_highest_price_equals_the_lowest_as_text", "tw_rows_whose_highest_price_equals_the_lowest_as_numbers", "tw_rows_without_the_two_price_columns",
)


def lines_of_price_fields(counts, window_end, probe="price-fields"):
    """Turns the counts of probe 3 into output lines in a fixed order; a quantity that was never counted is printed as 0. The case is `united_states` or `taiwan`. Pure function."""
    lines = [(probe, "united_states", "window_end_month", window_end)]
    for quantity in PRICE_FIELD_QUANTITIES:
        case = "united_states" if quantity.startswith("us_") else "taiwan"
        lines.append((probe, case, quantity[3:], counts.get(quantity, 0)))
    return lines


def compute_price_field_counts(us_dir, tw_dir, master_rows, window_end, us_file_names, tw_file_names, read_json, train_side_value=TRAIN_SIDE_VALUE):
    """Goes through the price files company by company and adds up the counts. `read_json(path)` returns (document, reason) and is the only thing that touches a file, so a test can pass a reader that records what was opened. A file is opened only when every row of the entity master with its symbol is on the training side and there is at least one such row. One document is held at a time. Returns the dictionary of counts."""
    symbols = symbols_from_price_file_names(tw_file_names, us_file_names)
    rows_by_symbol = index_master_rows_by_symbol(master_rows)
    splits_symbols = set(symbols["us_symbols_with_splits_file"])
    counts = {
        "us_files_in_the_folder": len(us_file_names),
        "us_monthly_files": len(symbols["US"]),
        "us_splits_files": len(splits_symbols),
        "us_files_of_another_name_form": sum(1 for name in us_file_names if not (name.endswith(US_MONTHLY_SUFFIX) or name.endswith(US_SPLITS_SUFFIX))),
        "tw_files_in_the_folder": len(tw_file_names),
        "tw_files_of_another_name_form": sum(1 for name in tw_file_names if not TW_FILE_NAME.match(name)),
        "tw_companies": len(symbols["TW"]),
    }
    openable = ("one_training_side_row", "several_training_side_rows")
    for symbol in symbols["US"]:
        symbol_class = class_of_symbol(rows_by_symbol.get(("US", symbol), []), train_side_value)
        if symbol_class not in openable:
            counts = add_counts(counts, {"us_companies": 1, "us_companies_not_opened_because_the_symbol_is_" + ("not_training_side" if symbol_class == "not_training_side" else "not_in_the_entity_master"): 1})
            continue
        monthly, reason = read_json(Path(us_dir) / (symbol + US_MONTHLY_SUFFIX))
        if monthly is None:
            counts = add_counts(counts, {"us_companies": 1, "us_companies_whose_monthly_file_was_not_read": 1})
            continue
        splits = read_json(Path(us_dir) / (symbol + US_SPLITS_SUFFIX))[0] if symbol in splits_symbols else None
        counts = add_counts(counts, us_company_counts(monthly, splits, window_end))
    for symbol in symbols["TW"]:
        symbol_class = class_of_symbol(rows_by_symbol.get(("TW", symbol), []), train_side_value)
        if symbol_class not in openable:
            counts = add_counts(counts, {"tw_companies_not_opened_because_the_symbol_is_" + ("not_training_side" if symbol_class == "not_training_side" else "not_in_the_entity_master"): 1})
            continue
        for name in symbols["tw_files_by_symbol"][symbol]:
            document, reason = read_json(Path(tw_dir) / name)
            if document is None:
                counts = add_counts(counts, {"tw_files_not_read": 1})
                continue
            counts = add_counts(counts, tw_file_counts(document))
    return counts


def probe_price_fields(args):
    """Probe 3. Reads the entity master (three columns, all rows), the names of the price files, and the price files of training-side companies one at a time. Yields output lines (counts and bins only)."""
    master_rows = read_table_columns(args.entity_master, ("jurisdiction_exchange", "primary_symbol", "side"), args.max_table_rows)
    us_names = list_file_names(args.us_dir, args.max_file_names)
    tw_names = list_file_names(args.tw_dir, args.max_file_names)
    counts = compute_price_field_counts(args.us_dir, args.tw_dir, master_rows, args.window_end, us_names, tw_names, lambda path: read_json_file_bounded(path, args.max_file_bytes))
    yield from lines_of_price_fields(counts, args.window_end)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 4: filer-status-drift
# ----------------------------------------------------------------------------------------------------------------------

def form_flags_up_to_cutoff(forms, filing_dates, cutoff_month):
    """Says whether the filings filed up to and including the cutoff month (`YYYY-MM`; the first seven characters of the filing date are compared) hold a domestic form (10-K, 10-Q, 10-K/A, 10-Q/A) and whether they hold a foreign form (20-F, 40-F, 6-K, 20-F/A, 40-F/A). Returns the pair (has domestic form, has foreign form). Pure function."""
    has_domestic = has_foreign = False
    for form, date in zip(forms or [], filing_dates or []):
        if str(date)[:7] <= cutoff_month and len(str(date)) >= 7:
            has_domestic = has_domestic or form in DOMESTIC_FORMS
            has_foreign = has_foreign or form in FOREIGN_FORMS
    return has_domestic, has_foreign


def status_of_flags(has_domestic, has_foreign):
    """`domestic` if a domestic form and no foreign form; `foreign` if the reverse; `mixed_domestic_foreign` if both; the empty text (no status) if neither. Pure function."""
    if has_domestic and has_foreign:
        return "mixed_domestic_foreign"
    if has_domestic:
        return "domestic"
    if has_foreign:
        return "foreign"
    return ""


def statuses_at_cutoffs(lists_of_forms_and_dates, cutoffs):
    """Returns the status at each cutoff from several pairs (forms, filing dates), one pair per member of the archive; a form of any member counts. Pure function."""
    statuses = {}
    for cutoff in cutoffs:
        has_domestic = has_foreign = False
        for forms, dates in lists_of_forms_and_dates:
            domestic, foreign = form_flags_up_to_cutoff(forms, dates, cutoff)
            has_domestic, has_foreign = has_domestic or domestic, has_foreign or foreign
        statuses[cutoff] = status_of_flags(has_domestic, has_foreign)
    return statuses


def forms_and_dates_of_main_member(document):
    """Returns the pair (forms, filing dates) of `filings.recent` of a main member, empty lists when absent. Pure function."""
    filings = document.get("filings") if isinstance(document, dict) else None
    recent = filings.get("recent") if isinstance(filings, dict) else None
    recent = recent if isinstance(recent, dict) else {}
    forms, dates = recent.get("form"), recent.get("filingDate")
    return (forms if isinstance(forms, list) else []), (dates if isinstance(dates, list) else [])


def forms_and_dates_of_older_member(document):
    """Returns the pair (forms, filing dates) from the top level of an older member, empty lists when absent. Pure function."""
    document = document if isinstance(document, dict) else {}
    forms, dates = document.get("form"), document.get("filingDate")
    return (forms if isinstance(forms, list) else []), (dates if isinstance(dates, list) else [])


def select_companies_for_drift(master_rows, train_side_value=TRAIN_SIDE_VALUE):
    """Selects the rows of the entity master that have a `sec_cik` and a `domestic_vs_foreign_filer` of domestic, foreign or mixed_domestic_foreign, and groups them by the CIK padded to 10 digits. Returns (dictionary CIK -> list of (is training side, status of the column), rows with a `sec_cik` that is not all digits). One entry per selected row. Pure function."""
    by_cik, not_digits = {}, 0
    for row in master_rows:
        cik = (row.get("sec_cik") or "").strip()
        status = row.get("domestic_vs_foreign_filer", "")
        if not cik or status not in FILER_STATUS_VALUES:
            continue
        if not cik.isdigit():
            not_digits += 1
            continue
        by_cik.setdefault(cik.zfill(10), []).append((row.get("side") == train_side_value, status))
    return by_cik, not_digits


def add_company_to_drift_counts(counts, count_kind, cutoff, is_training_side, column_status, status_at_cutoff):
    """Returns the counts with one company added, for the scope `all_companies` and, when it is on the training side, for `training_side_companies`. Pure function; the argument is not changed."""
    part = {}
    for scope in ("all_companies",) + (("training_side_companies",) if is_training_side else ()):
        base = (count_kind, cutoff, scope)
        part[base + ("companies_read",)] = 1
        if status_at_cutoff:
            part[base + ("companies_with_a_status_at_the_cutoff",)] = 1
            if status_at_cutoff != column_status:
                part[base + ("companies_whose_status_at_the_cutoff_differs_from_the_column",)] = 1
        else:
            part[base + ("companies_without_a_status_at_the_cutoff",)] = 1
        part[base + (f"column_{column_status}|at_the_cutoff_{status_at_cutoff or 'no_status'}",)] = 1
    return add_counts(counts, part)


def lines_of_drift_counts(counts, general, cutoffs, probe="filer-status-drift"):
    """Turns the counts of probe 4 into output lines in a fixed order (about 20 per cutoff, scope and kind of count). Pure function.

    The kinds of count: `recent_only` reads `filings.recent` of the main member only (the other tool's count); `with_older_members` also reads the members `CIK##########-submissions-###.json`. The share is printed twice with 2 decimals: among the companies with a status at the cutoff and among the companies read.
    """
    lines = [(probe, "selection", label, value) for label, value in general.items()]
    for count_kind in ("recent_only", "with_older_members"):
        for cutoff in cutoffs:
            for scope in ("all_companies", "training_side_companies"):
                base = (count_kind, cutoff, scope)
                case = f"{count_kind}|cutoff={cutoff}|{scope}"
                read = counts.get(base + ("companies_read",), 0)
                with_status = counts.get(base + ("companies_with_a_status_at_the_cutoff",), 0)
                differs = counts.get(base + ("companies_whose_status_at_the_cutoff_differs_from_the_column",), 0)
                lines.append((probe, case, "companies_read", read))
                lines.append((probe, case, "companies_with_a_status_at_the_cutoff", with_status))
                lines.append((probe, case, "companies_without_a_status_at_the_cutoff", counts.get(base + ("companies_without_a_status_at_the_cutoff",), 0)))
                lines.append((probe, case, "companies_whose_status_at_the_cutoff_differs_from_the_column", differs))
                lines.append((probe, case, "differing_companies_as_share_of_companies_with_a_status_at_the_cutoff_percent", fraction_to_decimals(Fraction(100 * differs, with_status), 2) if with_status else None))
                lines.append((probe, case, "differing_companies_as_share_of_companies_read_percent", fraction_to_decimals(Fraction(100 * differs, read), 2) if read else None))
                if count_kind == "with_older_members":
                    lines.append((probe, case, "companies_for_which_older_members_existed", counts.get(("older_members_existed", scope), 0)))
                for column_status in FILER_STATUS_VALUES:
                    for at_cutoff in FILER_STATUS_VALUES + ("no_status",):
                        quantity = f"column_{column_status}|at_the_cutoff_{at_cutoff}"
                        lines.append((probe, case, quantity, counts.get(base + (quantity,), 0)))
    return lines


def probe_filer_status_drift(args):
    """Probe 4. Reads the entity master (three columns, all rows) and the zip of filing histories member by member: for every selected CIK the main member, then its older members. Yields output lines (counts only).

    Largest objects: the directory of the archive that `zipfile` holds (one entry per member); one dictionary entry per selected row of the entity master; the names of the older members of the selected CIKs; one parsed member at a time, of at most `--max-member-bytes` bytes. `--max-members` bounds the number of distinct CIKs read, in ascending order of the CIK (for trials).
    """
    cutoffs = [cutoff.strip() for cutoff in args.cutoffs.split(",") if cutoff.strip()]
    for cutoff in cutoffs:
        if not re.fullmatch(r"\d{4}-\d{2}", cutoff):
            raise ValueError("a cutoff is not of the form YYYY-MM")
    master_rows = read_table_columns(args.entity_master, ("sec_cik", "domestic_vs_foreign_filer", "side"), args.max_table_rows)
    by_cik, not_digits = select_companies_for_drift(master_rows)
    del master_rows
    ciks = sorted(by_cik)
    bounded = ciks if args.max_members is None else ciks[: max(0, args.max_members)]
    counts = {}
    general = {
        "entity_master_rows_selected": sum(len(rows) for rows in by_cik.values()),
        "entity_master_rows_selected_training_side": sum(1 for rows in by_cik.values() for is_train, _ in rows if is_train),
        "distinct_ciks_selected": len(ciks),
        "ciks_shared_by_more_than_one_selected_row": sum(1 for rows in by_cik.values() if len(rows) > 1),
        "rows_with_a_sec_cik_that_is_not_all_digits": not_digits,
        "max_members_bound_on_distinct_ciks": "none" if args.max_members is None else args.max_members,
        "distinct_ciks_looked_up": len(bounded),
        "cutoff_months": ",".join(cutoffs),
    }
    members = {"main_members_read": 0, "main_members_absent": 0, "main_members_larger_than_the_limit": 0, "main_members_not_readable_as_json": 0, "older_members_read": 0, "older_members_not_read": 0, "ciks_whose_main_member_names_an_older_member_that_is_absent_from_the_archive": 0}
    with zipfile.ZipFile(checked_path(args.submissions_zip)) as archive:
        general["members_in_the_archive"] = len(archive.filelist)
        wanted = set(bounded)
        older_names = {}
        for info in archive.filelist:
            match = OLDER_MEMBER_NAME.match(info.filename)
            if match and match.group(1) in wanted:
                older_names.setdefault(match.group(1), []).append(info.filename)
        for cik in bounded:
            document, reason = read_zip_member_json(archive, f"CIK{cik}.json", args.max_member_bytes)
            if document is None:
                members["main_members_" + reason] += 1
                continue
            members["main_members_read"] += 1
            recent = forms_and_dates_of_main_member(document)
            filings = document.get("filings") if isinstance(document, dict) else None
            named = filings.get("files") if isinstance(filings, dict) else None
            named_older = {entry.get("name") for entry in named if isinstance(entry, dict)} if isinstance(named, list) else set()
            del document
            names = sorted(older_names.get(cik, []))
            members["ciks_whose_main_member_names_an_older_member_that_is_absent_from_the_archive"] += int(bool(named_older - set(names)))
            recent_statuses = statuses_at_cutoffs([recent], cutoffs)
            flags = {cutoff: form_flags_up_to_cutoff(recent[0], recent[1], cutoff) for cutoff in cutoffs}
            del recent
            for name in names:
                older_document, older_reason = read_zip_member_json(archive, name, args.max_member_bytes)
                if older_document is None:
                    members["older_members_not_read"] += 1
                    continue
                members["older_members_read"] += 1
                forms, dates = forms_and_dates_of_older_member(older_document)
                del older_document
                for cutoff in cutoffs:
                    domestic, foreign = form_flags_up_to_cutoff(forms, dates, cutoff)
                    flags[cutoff] = (flags[cutoff][0] or domestic, flags[cutoff][1] or foreign)
            for is_train, column_status in by_cik[cik]:
                if names:
                    counts = add_counts(counts, {("older_members_existed", "all_companies"): 1})
                    if is_train:
                        counts = add_counts(counts, {("older_members_existed", "training_side_companies"): 1})
                for cutoff in cutoffs:
                    counts = add_company_to_drift_counts(counts, "recent_only", cutoff, is_train, column_status, recent_statuses[cutoff])
                    counts = add_company_to_drift_counts(counts, "with_older_members", cutoff, is_train, column_status, status_of_flags(*flags[cutoff]))
    general.update(members)
    yield from lines_of_drift_counts(counts, general, cutoffs)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 5: deflation-tier2
# ----------------------------------------------------------------------------------------------------------------------

def quantile_linear(sorted_values, q):
    """The quantile by linear interpolation between order statistics at the position q × (n − 1) of the sorted values (the default method `linear` of numpy, type 7 of Hyndman and Fan). Pure function."""
    if not sorted_values:
        return None
    position = q * (len(sorted_values) - 1)
    low, high = int(math.floor(position)), int(math.ceil(position))
    if low == high:
        return float(sorted_values[low])
    return float(sorted_values[low]) + (position - low) * (float(sorted_values[high]) - float(sorted_values[low]))


def finite_number_or_none(value):
    """Returns the value as a float when it is a finite number (not a truth value), else None. Pure function."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def compute_tier2_summary(currency_audit, range_low, range_high):
    """Summarises, over the currencies of the benchmark's result, the entry `methods["tier2_imf_cpi_loglin_error_vs_bis"]`. A currency "has a tier-2 value" when the entry exists and its `std_12m_pct` is a finite number. The quantiles are taken over those values at full precision by `quantile_linear`. Pure function; one entry per currency."""
    values = {}
    for currency in sorted(currency_audit):
        entry = (currency_audit[currency].get("methods") or {}).get("tier2_imf_cpi_loglin_error_vs_bis")
        value = finite_number_or_none(entry.get("std_12m_pct")) if isinstance(entry, dict) else None
        if value is not None:
            values[currency] = value
    ordered = sorted(values.values())
    smallest = min(values, key=lambda currency: (values[currency], currency)) if values else None
    largest = max(values, key=lambda currency: (values[currency], currency)) if values else None
    return {
        "currencies": len(currency_audit),
        "currencies_with_a_tier2_value": len(values),
        "smallest": ordered[0] if ordered else None,
        "first_quartile": quantile_linear(ordered, 0.25),
        "median": quantile_linear(ordered, 0.5),
        "third_quartile": quantile_linear(ordered, 0.75),
        "largest": ordered[-1] if ordered else None,
        "currency_of_the_smallest": smallest,
        "currency_of_the_largest": largest,
        "TWD_has_a_tier2_value": "TWD" in values,
        "currencies_inside_the_range": sum(1 for value in ordered if range_low <= value <= range_high),
    }


def lines_of_deflation_audit(currency_audit, range_low, range_high, probe="deflation-tier2"):
    """Turns the currency part of the benchmark's result into output lines: nine per currency and twelve of summary. Numbers are printed at full precision. Pure function."""
    lines = []
    for currency in sorted(currency_audit):
        methods = currency_audit[currency].get("methods") or {}
        tier2 = methods.get("tier2_imf_cpi_loglin_error_vs_bis")
        lines.append((probe, currency, "tier2_imf_cpi_loglin_error_vs_bis_entry_exists", isinstance(tier2, dict)))
        lines.append((probe, currency, "tier2_imf_cpi_loglin_error_vs_bis|std_12m_pct", tier2.get("std_12m_pct") if isinstance(tier2, dict) else None))
        method2ab = methods.get("method2ab_local_cpi_fixed_2025_anchor")
        lines.append((probe, currency, "method2ab_local_cpi_fixed_2025_anchor_entry_exists", isinstance(method2ab, dict)))
        for key in ("std_1m_pct", "std_12m_pct", "std_60m_pct", "peak_to_trough_pct", "jan_jump_ratio"):
            lines.append((probe, currency, "method2ab_local_cpi_fixed_2025_anchor|" + key, method2ab.get(key) if isinstance(method2ab, dict) else None))
        for key in ("benchmark_scope", "note"):
            lines.append((probe, currency, f"method2ab_local_cpi_fixed_2025_anchor|key_{key}_exists", isinstance(method2ab, dict) and key in method2ab))
    summary = compute_tier2_summary(currency_audit, range_low, range_high)
    lines.append((probe, "summary", "currencies", summary["currencies"]))
    lines.append((probe, "summary", "currencies_with_a_tier2_value", summary["currencies_with_a_tier2_value"]))
    lines.append((probe, "summary", "quantile_method", "linear_interpolation_between_order_statistics_at_position_q_times_n_minus_1"))
    for label in ("smallest", "first_quartile", "median", "third_quartile", "largest"):
        lines.append((probe, "summary", "tier2_std_12m_pct_" + label, summary[label]))
    lines.append((probe, "summary", "currency_of_the_smallest_tier2_std_12m_pct", summary["currency_of_the_smallest"]))
    lines.append((probe, "summary", "currency_of_the_largest_tier2_std_12m_pct", summary["currency_of_the_largest"]))
    lines.append((probe, "summary", "TWD_has_a_tier2_value", summary["TWD_has_a_tier2_value"]))
    lines.append((probe, "summary", f"currencies_whose_tier2_std_12m_pct_lies_inside_{range_low!r}_to_{range_high!r}_ends_included", summary["currencies_inside_the_range"]))
    return lines


def lines_assigning_literal_zero(source_text, function_name, keys):
    """Finds, in the source of one function, the lines that assign a literal `0.0` to one of the keys. Pure function.

    Three forms are found by the syntax tree: an entry of a dictionary display (`"key": 0.0`), an assignment to a subscript (`x["key"] = 0.0`) and a keyword of a call of `dict` (`dict(key=0.0)`). Only a float literal equal to zero counts; the whole number `0` does not. Returns (function found, sorted list of line numbers in the file), a list no longer than the function.
    """
    def is_key(node):
        return isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in keys

    def is_zero(node):
        return isinstance(node, ast.Constant) and isinstance(node.value, float) and node.value == 0.0

    found, function_found = set(), False
    for node in ast.walk(ast.parse(source_text)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == function_name:
            function_found = True
            for inner in ast.walk(node):
                if isinstance(inner, ast.Dict):
                    for key, value in zip(inner.keys, inner.values):
                        if key is not None and is_key(key) and is_zero(value):
                            found.add(value.lineno)
                elif isinstance(inner, ast.Assign) and is_zero(inner.value):
                    if any(isinstance(target, ast.Subscript) and is_key(target.slice) for target in inner.targets):
                        found.add(inner.lineno)
                elif isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name) and inner.func.id == "dict":
                    for keyword in inner.keywords:
                        if keyword.arg in keys and is_zero(keyword.value):
                            found.add(keyword.value.lineno)
    return function_found, sorted(found)


def parse_range(text):
    """Reads `low,high` into two floats. Pure function."""
    low, high = (float(part) for part in str(text).split(","))
    return low, high


def probe_deflation_tier2(args):
    """Probe 5. Loads `core/deflation_stability.py` of the pipeline copy, calls its `run_full_g1_21_empirical_audit` on the folder of economy-level series (the function reads files and writes none) and reads the source of that file. Yields output lines. The largest object is what the pipeline's function builds: monthly series of 20 currencies."""
    probe = "deflation-tier2"
    name = "core.deflation_stability.run_full_g1_21_empirical_audit"
    range_low, range_high = parse_range(args.tier2_range)
    module, reason = load_pipeline_module(args.pipeline_dir, "core/deflation_stability.py")
    function = getattr(module, "run_full_g1_21_empirical_audit", None) if module is not None else None
    yield (probe, "function_present", name, function is not None)
    if module is None:
        yield (probe, "function_present", "core/deflation_stability.py", reason)
    if function is not None:
        try:
            result = function(checked_path(args.stage2_raw_dir))
        except Exception as error:  # the type only; the source count below is still printed
            result = None
            yield (probe, "result", "call_failed_with", type(error).__name__)
        currency_audit = result.get("currency_audit") if isinstance(result, dict) else None
        if isinstance(currency_audit, dict):
            yield from lines_of_deflation_audit(currency_audit, range_low, range_high, probe)
        elif result is not None:
            yield (probe, "result", "key_currency_audit_exists", False)
    source_path = checked_path(Path(args.pipeline_dir) / "core" / "deflation_stability.py")
    if source_path.is_file():
        function_found, line_numbers = lines_assigning_literal_zero(source_path.read_text(encoding="utf-8"), "run_full_g1_21_empirical_audit", ZERO_KEYS_OF_PROBE_5)
        yield (probe, "source_of_core/deflation_stability.py", "function_run_full_g1_21_empirical_audit_found_in_the_source", function_found)
        yield (probe, "source_of_core/deflation_stability.py", "lines_inside_the_function_that_assign_a_literal_0.0_to_std_1m_pct_std_12m_pct_std_60m_pct_or_peak_to_trough_pct", len(line_numbers))
        yield (probe, "source_of_core/deflation_stability.py", "line_numbers_of_those_lines", ",".join(str(number) for number in line_numbers) if line_numbers else "none")


# ----------------------------------------------------------------------------------------------------------------------
# Probe 6: download-index
# ----------------------------------------------------------------------------------------------------------------------

def detect_index_columns(header):
    """Finds, by their names, the columns of the download index that hold the time, the address, the saved file's path and the HTTP status. Returns a dictionary with the four names (None where no column fits). Pure function."""
    def first(*tests):
        for test in tests:
            for name in header:
                if test(name.lower()):
                    return name
        return None

    return {
        "time": first(lambda name: name == "requested_at", lambda name: "time" in name, lambda name: name.endswith("_at"), lambda name: "date" in name),
        "address": first(lambda name: "url" in name, lambda name: "address" in name, lambda name: "uri" in name),
        "path": first(lambda name: "path" in name),
        "status": first(lambda name: "status" in name),
    }


def key_counts_of_address(address, key_parameter="apikey", redacted_text="REDACTED"):
    """Looks for `<key_parameter>=` in an address (the name in any case of letters) and says what follows it up to the next `&`, `#` or blank. Returns a dictionary of truth values: `redacted` (the redacted text follows), `something_else` (another non-empty text follows), `empty` (nothing follows). Pure function; the text that follows is never returned."""
    found = {"redacted": False, "something_else": False, "empty": False}
    for match in re.finditer(re.escape(key_parameter) + r"=([^&#\s]*)", address, flags=re.IGNORECASE):
        value = match.group(1)
        if value == redacted_text:
            found["redacted"] = True
        elif value == "":
            found["empty"] = True
        else:
            found["something_else"] = True
    return found


def has_key_like_parameter_not_redacted(address, redacted_text="REDACTED"):
    """Says whether the query of an address has a parameter whose name holds `key` or `token` (any case of letters) and whose value is not empty and not the redacted text. Pure function; neither name nor value is returned."""
    try:
        query = urlsplit(address).query
    except ValueError:
        return False
    for name, value in parse_qsl(query, keep_blank_values=True):
        lowered = name.lower()
        if ("key" in lowered or "token" in lowered) and value not in ("", redacted_text):
            return True
    return False


def host_of_address(address):
    """Returns the host name of an address, or `(no host)`. Pure function."""
    try:
        return urlsplit(address).hostname or "(no host)"
    except ValueError:
        return "(no host)"


def compute_download_index_counts(rows, columns, first_fetch_from, api_address_text, key_parameter, count_columns, file_exists, max_distinct=1000):
    """Counts the rows of the download index. Pure function given `file_exists` (a function from the text of the path column to a truth value); the rows are read once and not kept.

    Times are compared as text: the day is the first 10 characters of the time column, and a row is "from the first fetch on" when the first 19 characters of its time (`YYYY-MM-DD HH:MM:SS`, the clock time as written, without its offset) are not smaller than `first_fetch_from`. The number of distinct offsets (the text after the 19th character) is counted so that a reader sees whether all rows share one offset.
    Largest objects: one counter entry per distinct day, host, status, offset and value of a counted column, each kind limited to `max_distinct` entries (rows beyond are counted under `(further values)`).
    """
    def bump(counter, key):
        if key in counter or len(counter) < max_distinct:
            counter[key] = counter.get(key, 0) + 1
        else:
            counter["(further values)"] = counter.get("(further values)", 0) + 1

    result = {
        "rows": 0, "first_time": None, "last_time": None, "rows_per_day": {}, "offsets": {},
        "api_rows": 0, "api_rows_per_day": {}, "api_rows_with_key_redacted": 0, "api_rows_with_key_followed_by_something_else": 0, "api_rows_with_key_parameter_empty": 0, "api_rows_without_the_key_parameter": 0,
        "rows_with_key_parameter_followed_by_something_else": 0, "rows_with_a_key_like_parameter_not_redacted": 0, "rows_whose_address_holds_the_redacted_text": 0,
        "from_rows": 0, "from_rows_per_host": {}, "from_rows_per_status": {}, "from_rows_whose_saved_file_does_not_exist": 0, "from_rows_with_an_empty_path": 0,
        "per_column": {column: {} for column in count_columns}, "from_per_column": {column: {} for column in count_columns},
    }
    for row in rows:
        result["rows"] += 1
        time_text = (row.get(columns["time"]) or "") if columns["time"] else ""
        address = (row.get(columns["address"]) or "") if columns["address"] else ""
        if time_text:
            result["first_time"] = time_text if result["first_time"] is None or time_text < result["first_time"] else result["first_time"]
            result["last_time"] = time_text if result["last_time"] is None or time_text > result["last_time"] else result["last_time"]
        bump(result["rows_per_day"], time_text[:10])
        bump(result["offsets"], time_text[19:].strip())
        key_found = key_counts_of_address(address, key_parameter)
        result["rows_with_key_parameter_followed_by_something_else"] += int(key_found["something_else"])
        result["rows_with_a_key_like_parameter_not_redacted"] += int(has_key_like_parameter_not_redacted(address))
        result["rows_whose_address_holds_the_redacted_text"] += int("REDACTED" in address)
        if api_address_text in address:
            result["api_rows"] += 1
            bump(result["api_rows_per_day"], time_text[:10])
            result["api_rows_with_key_redacted"] += int(key_found["redacted"])
            result["api_rows_with_key_followed_by_something_else"] += int(key_found["something_else"])
            result["api_rows_with_key_parameter_empty"] += int(key_found["empty"])
            result["api_rows_without_the_key_parameter"] += int(not any(key_found.values()))
        for column in count_columns:
            bump(result["per_column"][column], row.get(column) or "")
        if time_text[:19] >= first_fetch_from:
            result["from_rows"] += 1
            bump(result["from_rows_per_host"], host_of_address(address))
            bump(result["from_rows_per_status"], (row.get(columns["status"]) or "") if columns["status"] else "")
            path_text = (row.get(columns["path"]) or "") if columns["path"] else ""
            if not path_text:
                result["from_rows_with_an_empty_path"] += 1
            elif not file_exists(path_text):
                result["from_rows_whose_saved_file_does_not_exist"] += 1
            for column in count_columns:
                bump(result["from_per_column"][column], row.get(column) or "")
    return result


def lines_of_download_index(result, columns, first_fetch_from, api_address_text, key_parameter, probe="download-index"):
    """Turns the counts of probe 6 into output lines. No address is among them: of an address only the host name appears, and the fixed text that was searched for. Pure function."""
    def named(value):
        return value if value != "" else "(empty)"

    lines = [(probe, "columns_used", "column_of_the_" + role, columns[role]) for role in ("time", "address", "path", "status")]
    lines.append((probe, "all_rows", "rows", result["rows"]))
    lines.append((probe, "all_rows", "first_time", result["first_time"]))
    lines.append((probe, "all_rows", "last_time", result["last_time"]))
    lines.append((probe, "all_rows", "distinct_offsets_after_the_clock_time", len(result["offsets"])))
    for day in sorted(result["rows_per_day"]):
        lines.append((probe, "all_rows", "rows_on_" + named(day), result["rows_per_day"][day]))
    lines.append((probe, "all_rows", "rows_whose_address_holds_the_text_REDACTED", result["rows_whose_address_holds_the_redacted_text"]))
    lines.append((probe, "all_rows", f"rows_whose_address_holds_{key_parameter}=_followed_by_anything_other_than_REDACTED", result["rows_with_key_parameter_followed_by_something_else"]))
    lines.append((probe, "all_rows", "rows_with_a_query_parameter_whose_name_holds_key_or_token_and_whose_value_is_not_empty_and_not_REDACTED", result["rows_with_a_key_like_parameter_not_redacted"]))
    for column in result["per_column"]:
        for value in sorted(result["per_column"][column]):
            lines.append((probe, "all_rows", f"rows_with_{column}_equal_to_{named(value)}", result["per_column"][column][value]))
    api_case = "rows_whose_address_holds_" + api_address_text
    lines.append((probe, api_case, "rows", result["api_rows"]))
    for day in sorted(result["api_rows_per_day"]):
        lines.append((probe, api_case, "rows_on_" + named(day), result["api_rows_per_day"][day]))
    lines.append((probe, api_case, f"rows_that_hold_{key_parameter}=REDACTED", result["api_rows_with_key_redacted"]))
    lines.append((probe, api_case, f"rows_that_hold_{key_parameter}=_followed_by_anything_else", result["api_rows_with_key_followed_by_something_else"]))
    lines.append((probe, api_case, f"rows_that_hold_{key_parameter}=_followed_by_nothing", result["api_rows_with_key_parameter_empty"]))
    lines.append((probe, api_case, f"rows_without_{key_parameter}=", result["api_rows_without_the_key_parameter"]))
    from_case = "rows_from_" + first_fetch_from.replace(" ", "_") + "_on"
    lines.append((probe, from_case, "rows", result["from_rows"]))
    for host in sorted(result["from_rows_per_host"]):
        lines.append((probe, from_case, "rows_of_host_" + host, result["from_rows_per_host"][host]))
    for status in sorted(result["from_rows_per_status"]):
        lines.append((probe, from_case, "rows_with_http_status_" + named(status), result["from_rows_per_status"][status]))
    for column in result["from_per_column"]:
        for value in sorted(result["from_per_column"][column]):
            lines.append((probe, from_case, f"rows_with_{column}_equal_to_{named(value)}", result["from_per_column"][column][value]))
    lines.append((probe, from_case, "rows_whose_saved_file_does_not_exist_on_disk", result["from_rows_whose_saved_file_does_not_exist"]))
    lines.append((probe, from_case, "rows_with_an_empty_path", result["from_rows_with_an_empty_path"]))
    return lines


def find_root_for_relative_paths(index_path, first_relative_path):
    """Finds the folder against which the paths of the download index are to be read: the nearest folder above the index file in which the first part of the first row's path exists. Returns the folder of the index file when none fits. Reads the disk (existence checks only)."""
    index_path = Path(index_path).resolve()
    first_part = Path(first_relative_path).parts[0] if first_relative_path and Path(first_relative_path).parts else None
    if first_part is not None and not Path(first_relative_path).is_absolute():
        for ancestor in index_path.parents:
            if (ancestor / first_part).exists():
                return ancestor
    return index_path.parent


def probe_download_index(args):
    """Probe 6. Reads the header of the download index, then streams its rows once. For the rows from the first fetch on it asks the disk whether the saved file exists (the file is not opened; a path with a folder named `Secrets` is not asked about and counts as not existing). Yields output lines (counts only)."""
    header = read_tsv_header(args.download_index)
    columns = detect_index_columns(header)
    count_columns = [column for column in (name.strip() for name in args.index_count_columns.split(",")) if column and column in header]
    root = Path(args.index_paths_root) if args.index_paths_root else None
    if root is None:
        first_path = ""
        if columns["path"]:
            for row in iter_tsv_rows(args.download_index):
                first_path = row.get(columns["path"]) or ""
                break
        root = find_root_for_relative_paths(args.download_index, first_path)

    def file_exists(path_text):
        candidate = Path(path_text) if Path(path_text).is_absolute() else root / path_text
        return (not has_secrets_component(candidate)) and candidate.is_file()

    result = compute_download_index_counts(iter_tsv_rows(args.download_index), columns, args.first_fetch_from, args.api_address_text, args.key_parameter, count_columns, file_exists)
    yield ("download-index", "columns_used", "folder_against_which_the_paths_are_read", str(root))
    yield from lines_of_download_index(result, columns, args.first_fetch_from, args.api_address_text, args.key_parameter)


# ----------------------------------------------------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------------------------------------------------

PROBE_FUNCTIONS = {
    "realized-weights": (probe_realized_weights, ("entity_master", "sample", "tw_dir", "us_dir")),
    "very-complete-and-training-share": (probe_very_complete_and_training_share, ("entity_master",)),
    "price-fields": (probe_price_fields, ("us_dir", "tw_dir", "entity_master")),
    "filer-status-drift": (probe_filer_status_drift, ("entity_master", "submissions_zip")),
    "deflation-tier2": (probe_deflation_tier2, ("stage2_raw_dir", "pipeline_dir")),
    "download-index": (probe_download_index, ("download_index",)),
}


def build_argument_parser():
    """Builds the parser of the command line. Pure function."""
    parser = argparse.ArgumentParser(description="Six probes of data files that a data pipeline wrote. Prints tab-separated lines: probe, case, quantity, value.")
    parser.add_argument("probe", choices=PROBE_NAMES + ("all",))
    parser.add_argument("--entity-master", help="entity_master_v1.tsv (probes 1, 2, 3, 4)")
    parser.add_argument("--sample", help="stage3_batch1_train_sample.tsv (probe 1)")
    parser.add_argument("--tw-dir", help="folder of the Taiwan price files <SYMBOL>_<YEAR>.json (probes 1, 3)")
    parser.add_argument("--us-dir", help="folder of the United States price files <SYMBOL>_monthly_adj.json and <SYMBOL>_splits.json (probes 1, 3)")
    parser.add_argument("--pipeline-dir", help="a copy of the pipeline's programs (probes 1, 5)")
    parser.add_argument("--window-end", default="2026-11", help="last month of the window, YYYY-MM (probe 3)")
    parser.add_argument("--submissions-zip", help="submissions.zip of the SEC (probe 4)")
    parser.add_argument("--cutoffs", default="2018-12,2022-12", help="cutoff months, comma-separated (probe 4)")
    parser.add_argument("--max-members", type=int, default=None, help="read at most this many distinct CIKs, for trials (probe 4)")
    parser.add_argument("--stage2-raw-dir", help="folder of the economy-level series (probe 5)")
    parser.add_argument("--tier2-range", default="0.59,0.83", help="range low,high for the count of tier-2 values inside it (probe 5)")
    parser.add_argument("--download-index", help="Download index.tsv (probe 6)")
    parser.add_argument("--first-fetch-from", default="2026-12-11 13:33:00", help="clock time from which rows count as the first fetch of prices (probe 6)")
    parser.add_argument("--api-address-text", default="alphavantage.co/query?", help="text that marks the addresses of one provider's API (probe 6)")
    parser.add_argument("--key-parameter", default="apikey", help="name of the key parameter in an address (probe 6)")
    parser.add_argument("--index-paths-root", default=None, help="folder against which the paths of the download index are read; found from the first row when not given (probe 6)")
    parser.add_argument("--index-count-columns", default="event_kind,source_id", help="further columns of the download index whose values are counted, when they exist (probe 6)")
    parser.add_argument("--test-share", default="0.2", help="share of a stratum that goes to the test side, as decimal text (probe 2)")
    parser.add_argument("--skip", default="", help="with `all`: probes to leave out, comma-separated")
    parser.add_argument("--max-table-rows", type=int, default=5_000_000, help="largest number of rows of a table that is read into a list")
    parser.add_argument("--max-file-names", type=int, default=1_000_000, help="largest number of files of a price folder")
    parser.add_argument("--max-file-bytes", type=int, default=50_000_000, help="a price file larger than this is not read")
    parser.add_argument("--max-member-bytes", type=int, default=100_000_000, help="a member of the zip larger than this is not read")
    return parser


def main(argv=None, out=None, err=None):
    """Runs the probe named on the command line, or all six in their order. Prints the output lines to `out` and, per probe, the seconds it took to `err`. A probe that lacks an argument is not run and says which; a probe that fails says so with the type of the error on `out` and the places in this program on `err` (never the message of the error, which could hold data). Returns 0 when every probe that was asked for ran, else 1."""
    out = sys.stdout if out is None else out
    err = sys.stderr if err is None else err
    args = build_argument_parser().parse_args(argv)
    skipped = {name.strip() for name in args.skip.split(",") if name.strip()}
    names = [name for name in PROBE_NAMES if name not in skipped] if args.probe == "all" else [args.probe]
    print(format_line(OUTPUT_HEADER), file=out)
    exit_code = 0
    for name in names:
        function, needed = PROBE_FUNCTIONS[name]
        missing = ["--" + argument.replace("_", "-") for argument in needed if getattr(args, argument) is None]
        if missing:
            print(format_line((name, "not_run", "missing_argument", ",".join(missing))), file=out)
            exit_code = 1
            continue
        started = time.monotonic()
        try:
            for line in function(args):
                print(format_line(line), file=out)
        except Exception as error:
            exit_code = 1
            print(format_line((name, "error", "probe_stopped_with", type(error).__name__)), file=out)
            print(format_line((name, "error", "probe_stopped_with", type(error).__name__)), file=err)
            for frame in traceback.extract_tb(error.__traceback__):
                print(format_line((name, "error", "place", f"{Path(frame.filename).name}:{frame.lineno}:{frame.name}")), file=err)
        out.flush()
        print(format_line((name, "timing", "seconds", f"{time.monotonic() - started:.1f}")), file=err)
        err.flush()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Ten probes of five tables that a data pipeline's alignment step wrote (monthly entries, two tables of targets, a table of fundamentals, a summary), and of its run records and its dataset index. The probes count and recompute; they decide nothing. Every path is an argument.

Written on 2026-12-14 by the helper agent `program-writer` (Claude Fable 5.2, effort high) from the brief `briefs/6 program-writer, probes of the aligned tables.md` of the folder that holds this file's folder.

Use:
    defect_probes_of_the_aligned_tables.py PROBE [paths as arguments]
    PROBE is one of: sides-and-window, raw-to-entries, split-only-adjustment, targets, input-timing, flags, filer-status, open-part-statistics, run-records, dataset-index, all

What the program prints (standard output): one header line and then tab-separated lines with the four fields `probe`, `case`, `quantity`, `value`. Labels and data only. First come lines of the pseudo-probe `inputs` (case `at_the_start|--argument`): the size in bytes, the time of last change and the SHA-256 of every table the run reads; the same lines follow at the end (case `at_the_end|--argument`) with the line `inputs_unchanged_during_the_run yes|no`. The time that each probe took goes to the error output.

What the program never does:
- It writes no file and deletes none. It only reads the paths it is given and prints.
- It prints no price value, no company identifier, no symbol and no company name. It prints counts, yes/no, month strings, names of columns, files, segments and status values, largest differences between a recomputed and a stored number, and (probe `open-part-statistics` only) aggregate statistics of the column `w_gap` over the rows whose month is at or before `--open-until`.
- It opens a raw price file only when its symbol belongs to exactly one row of the entity master and that row is on the training side. Other files are counted and not opened. (The probes of the data program, whose functions are reused, also open a file whose symbol has several rows, all on the training side; here such a file cannot be joined to one company, so it is counted and not opened.)
- It runs and imports nothing of the pipeline. It loads `defect_probes_of_the_data.py` from its own folder (the reading functions and the functions that classify the filer status) and nothing else outside the standard library.
- It refuses a path that has a folder named `Secrets` in it, and sends nothing to the internet.

A file, an argument or a column that a probe (or a part of one) needs and that is missing gives a line with the case `not_run` (or `<part>|not_run`), and the program goes on. The exit code is 0 unless a probe stopped with an error.

Bounded memory: every table is streamed row by row. What is kept: of entries, one small entry per row (the few columns a probe needs), at most `--max-table-rows` rows; of tier1, the text of `w_gap` per row for the check of `lag1_w_gap`, with the same bound; the sets of the distinct `entity_id` of a table, at most `--max-table-rows`; in probe `open-part-statistics` the list of the `w_gap` values of the open part, with the same bound; one parsed price file or one parsed member of the zip at a time, of at most `--max-file-bytes` or `--max-member-bytes` bytes. The module `zipfile` holds the directory of the archive (one entry per member).

Explanations of the quantities stand in the docstrings below, not in the output.

Quantities that the brief did not list and that were added because they are counts of the same kind and are needed to read the listed ones (each is described in the docstring of its function): the values of a month column that are no month; the classes of the symbols of the price file names; in `raw-to-entries` the rows inside the window, the rows that do not stand for their month, the rows in which only the third price is unusable, and for Taiwan the rows whose year differs from the year of the file name; in `split-only-adjustment` the split events left out because of their factor or date, the rows in which the provider's adjusted close cannot be told apart from the split-only close, and the rows that could not be recomputed; in `targets` the split of the tier-1 counts by jurisdiction, the same check of the anchor over all rows of entries, the rows with an empty `lag1_w_gap`, the stored against the recomputed pair role for the rows that differ, and the comparison of the three role columns of tier1 with the calendar; in `input-timing` the months between the macro period end and the buy month, the tier-1 rows whose period end is later than the row's month, and the rows per value of a mask column; in `filer-status` the table of stored against recomputed status and the same counts with the recent filings only; in `open-part-statistics` the rows left out because their company is not a training-side row of the entity master (so that no statistic is ever taken over a row of the locked test side) and the rows with `w_gap` below 0 or not readable.
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
import time
import traceback
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True  # so that loading the data probes below leaves no __pycache__ folder beside them, also without -B
_SPEC = importlib.util.spec_from_file_location("defect_probes_of_the_data", Path(__file__).resolve().with_name("defect_probes_of_the_data.py"))
data_probes = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(data_probes)

format_line = data_probes.format_line
number_or_none = data_probes.number_or_none
previous_month = data_probes.previous_month
add_counts = data_probes.add_counts
checked_path = data_probes.checked_path
iter_tsv_rows = data_probes.iter_tsv_rows
read_tsv_header = data_probes.read_tsv_header
read_table_columns = data_probes.read_table_columns
list_file_names = data_probes.list_file_names
read_json_file_bounded = data_probes.read_json_file_bounded

PROBE_NAMES = (
    "sides-and-window",
    "raw-to-entries",
    "split-only-adjustment",
    "targets",
    "input-timing",
    "flags",
    "filer-status",
    "open-part-statistics",
    "run-records",
    "dataset-index",
)
OUTPUT_HEADER = data_probes.OUTPUT_HEADER
TRAIN_SIDE_VALUE = data_probes.TRAIN_SIDE_VALUE
TEST_SIDE_VALUE = "locked_test_company"
OBSERVED = "observed_full_month"
TARGET_COLUMNS = ("y_high", "y_low", "m_direction", "w_gap")
MONTH_FORM = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
DATE_FORM = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
MAX_DISTINCT_VALUES = 60
OTHER_VALUES = "(other values, beyond the bound on distinct values)"
KEY_ABSENT = "key absent"
JURISDICTIONS_WITH_PRICE_FILES = ("US", "TW")
H60_UNAVAILABLE_CUTOFF, H60_UNAVAILABLE_HORIZON = "2022-12", 60
MASK_VALUE = "period_ends_after_cutoff"
KNOWN_FILER_STATUSES = data_probes.FILER_STATUS_VALUES
UNKNOWN_FILER_STATUS = "unknown"
TABLE_ARGUMENTS = ("entries", "tier1", "tier2", "fundamentals", "summary", "entity_master", "calendar", "dataset_index")
FOLDER_ARGUMENTS = ("us_dir", "tw_dir", "run_records_dir")


# ----------------------------------------------------------------------------------------------------------------------
# Small pure helpers
# ----------------------------------------------------------------------------------------------------------------------

def is_month(text):
    """Says whether a text has the form `YYYY-MM` with a month from 01 to 12. Pure function."""
    return bool(MONTH_FORM.match(text or ""))


def month_index(year_month):
    """The number of months from `0000-01` to `YYYY-MM`. Pure function."""
    return int(year_month[:4]) * 12 + int(year_month[5:7]) - 1


def add_months(year_month, months):
    """Returns the month that lies `months` calendar months after `YYYY-MM` (before it for a negative number). Pure function."""
    index = month_index(year_month) + months
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def bump(counts, key, by=1):
    """Adds `by` to `counts[key]`. Changes the dictionary it is given; it is used inside the counting functions on their own local dictionaries only."""
    counts[key] = counts.get(key, 0) + by


def label_of(value, limit=80):
    """The text of a value of a status column for use inside a quantity name: tabs and line ends replaced, `(empty)` for an empty value, cut after `limit` characters. Pure function."""
    text = "" if value is None else str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")
    if text == "":
        return "(empty)"
    return text if len(text) <= limit else text[:limit] + "(cut)"


def bump_value(counts, value, max_distinct=MAX_DISTINCT_VALUES):
    """Adds 1 to the count of one value of a status column. At most `max_distinct` distinct values get a count of their own; further ones are counted together. Changes the dictionary it is given (see `bump`)."""
    key = label_of(value)
    if key not in counts and len(counts) >= max_distinct:
        key = OTHER_VALUES
    counts[key] = counts.get(key, 0) + 1


def bounded_label(seen, value, max_distinct=MAX_DISTINCT_VALUES):
    """Returns `label_of(value)`, or the label for "other values" when `seen` already holds `max_distinct` other labels. Adds a new label to the set `seen` (a local set of the calling function)."""
    label = label_of(value)
    if label not in seen:
        if len(seen) >= max_distinct:
            return OTHER_VALUES
        seen.add(label)
    return label


def text_of_field(row, column):
    """The stripped text of one field of a row; the empty text when the field is absent. Pure function."""
    return (row.get(column) or "").strip()


def scientific(value):
    """Writes a largest difference with four significant digits, `none` when no row was compared. Pure function."""
    return "none" if value is None else f"{value:.3e}"


def larger_of(current, value):
    """The larger of a running maximum (None at the start) and a new value. Pure function."""
    return value if current is None or value > current else current


def parse_month_list(text):
    """Reads a comma-separated list of months `YYYY-MM` and returns them sorted; raises an error for another form. Pure function."""
    months = [part.strip() for part in text.split(",") if part.strip()]
    for month in months:
        if not is_month(month):
            raise ValueError("a month of a list is not of the form YYYY-MM")
    return sorted(months)


def parse_horizon_list(text):
    """Reads a comma-separated list of whole numbers of months. Pure function."""
    return [int(part.strip()) for part in text.split(",") if part.strip()]


def side_by_entity_id_of(master_rows):
    """Returns the dictionary entity_id -> side of the entity master. An entity_id that stands in several rows with different sides gets `several_side_values`. One entry per row. Pure function."""
    sides = {}
    for row in master_rows:
        entity_id = row["entity_id"]
        sides[entity_id] = row["side"] if sides.get(entity_id, row["side"]) == row["side"] else "several_side_values"
    return sides


def classify_price_symbols(master_rows, symbols):
    """For every symbol found in the names of the price files, says what the entity master allows. Pure function.

    `symbols` is the result of `symbols_from_price_file_names` of the data probes. Returns a dictionary jurisdiction (`US`, `TW`) -> list of (symbol, class, entity_id). The class is that of `class_of_symbol` of the data probes; the entity_id is given only for the class `one_training_side_row` (the symbol equals the `primary_symbol` of exactly one row of that jurisdiction, and the row is on the training side), else None.
    """
    rows_by_symbol = data_probes.index_master_rows_by_symbol(master_rows)
    result = {}
    for jurisdiction in JURISDICTIONS_WITH_PRICE_FILES:
        classified = []
        for symbol in symbols[jurisdiction]:
            rows = rows_by_symbol.get((jurisdiction, symbol), [])
            symbol_class = data_probes.class_of_symbol(rows, TRAIN_SIDE_VALUE)
            classified.append((symbol, symbol_class, rows[0]["entity_id"] if symbol_class == "one_training_side_row" else None))
        result[jurisdiction] = classified
    return result


# ----------------------------------------------------------------------------------------------------------------------
# Input functions (these read from disk; nothing in this program writes to disk)
# ----------------------------------------------------------------------------------------------------------------------

def lacking_lines(probe, part, args, needs):
    """Looks whether the arguments, files and columns that a probe (or a part of one) needs are there. Returns output lines that say what is missing; an empty list when nothing is.

    `needs` is a list of (name of the argument, kind, columns): kind `table` (a file with a header line whose columns are checked), `file`, `folder` or `value`. The lines name arguments and columns, never a path.
    """
    not_given, missing_files, missing_columns = [], [], []
    for argument, kind, columns in needs:
        option = "--" + argument.replace("_", "-")
        value = getattr(args, argument)
        if value is None or value == "":
            not_given.append(option)
            continue
        if kind == "value":
            continue
        path = checked_path(value)
        if (kind == "folder" and not path.is_dir()) or (kind != "folder" and not path.is_file()):
            missing_files.append(option)
            continue
        if kind == "table":
            header = read_tsv_header(path)
            missing_columns.extend(f"{argument}:{column}" for column in columns if column not in header)
    case = "not_run" if not part else part + "|not_run"
    lines = []
    if not_given:
        lines.append((probe, case, "argument_not_given", ",".join(not_given)))
    if missing_files:
        lines.append((probe, case, "file_or_folder_missing", ",".join(missing_files)))
    if missing_columns:
        lines.append((probe, case, "column_missing", ",".join(missing_columns)))
    return lines


def file_state(path, with_sha256, chunk_bytes=1 << 20):
    """Returns (size in bytes, time of last change in UTC as text, SHA-256 or `not_computed`) of one file, read in chunks of `chunk_bytes` bytes."""
    path = checked_path(path)
    status = path.stat()
    changed = datetime.datetime.fromtimestamp(status.st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not with_sha256:
        return status.st_size, changed, "not_computed"
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_bytes), b""):
            digest.update(chunk)
    return status.st_size, changed, digest.hexdigest()


def count_files_of_folder(directory):
    """Counts the files of one folder and of the folders directly below it (no names are kept)."""
    total = 0
    with os.scandir(checked_path(directory)) as entries:
        for entry in entries:
            if entry.is_file():
                total += 1
            elif entry.is_dir() and entry.name != "Secrets":
                with os.scandir(entry.path) as inner:
                    total += sum(1 for item in inner if item.is_file())
    return total


def state_of_inputs(args, arguments):
    """Reads the state of every input named in `arguments` and returns a dictionary argument -> tuple. A table: (file name, size, time of last change, SHA-256). The zip of filing histories: the same without the SHA-256 (the archive is large and is not a table). A folder: (`folder`, number of files in it and directly below it). An argument that was not given or a path that is not there gets a tuple that says so."""
    states = {}
    for argument in arguments:
        value = getattr(args, argument)
        if value is None or value == "":
            states[argument] = ("argument_not_given",)
            continue
        try:
            path = checked_path(value)
            if argument in FOLDER_ARGUMENTS:
                states[argument] = ("folder", count_files_of_folder(path)) if path.is_dir() else ("file_or_folder_missing",)
            elif not path.is_file():
                states[argument] = ("file_or_folder_missing",)
            else:
                states[argument] = (path.name,) + file_state(path, with_sha256=argument != "submissions_zip")
        except OSError as error:  # PermissionError (a folder named Secrets) is an OSError; the type is named, never the message
            states[argument] = ("not_read:" + type(error).__name__,)
    return states


def lines_of_input_states(states, moment):
    """Turns the states of the inputs into output lines of the pseudo-probe `inputs`. `moment` is `at_the_start` or `at_the_end`. Pure function."""
    lines = []
    for argument, state in states.items():
        case = f"{moment}|--{argument.replace('_', '-')}"
        if len(state) == 1:
            lines.append(("inputs", case, "state", state[0]))
        elif state[0] == "folder":
            lines.append(("inputs", case, "files_in_the_folder_and_directly_below_it", state[1]))
        else:
            lines.append(("inputs", case, "file_name", state[0]))
            lines.append(("inputs", case, "size_in_bytes", state[1]))
            lines.append(("inputs", case, "modification_time_utc", state[2]))
            lines.append(("inputs", case, "sha256", state[3]))
    return lines


def read_master(args, columns):
    """Reads the named columns of the entity master (all rows, at most `--max-table-rows`)."""
    return read_table_columns(args.entity_master, columns, args.max_table_rows)


def price_file_symbols(args, master_rows):
    """Lists the names of the price files of the two folders (a folder that was not given or is not there counts as empty) and classifies their symbols. Returns (symbols, classified); see `classify_price_symbols`."""
    us_names = list_file_names(args.us_dir, args.max_file_names) if args.us_dir and checked_path(args.us_dir).is_dir() else []
    tw_names = list_file_names(args.tw_dir, args.max_file_names) if args.tw_dir and checked_path(args.tw_dir).is_dir() else []
    symbols = data_probes.symbols_from_price_file_names(tw_names, us_names)
    return symbols, classify_price_symbols(master_rows, symbols)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 1: sides-and-window
# ----------------------------------------------------------------------------------------------------------------------

TABLES_OF_PROBE_1 = (("entries", ("month",)), ("tier1", ("month",)), ("tier2", ("buy_month", "sell_month")), ("fundamentals", ("period_end_month",)))


def compute_sides_and_window_of_table(rows, columns_present, month_columns, jurisdiction_by_entity_id, window_start, window_end, max_entities):
    """Counts one table for probe 1. Pure function (it reads the iterable `rows` once).

    Returns a dictionary: `rows`; `entity_ids` (the set of distinct values of `entity_id`, at most `max_entities`); `rows_per_side` (None when the table has no column `side`); `ids_per_jurisdiction` (jurisdiction -> set of entity_id; the jurisdiction is the table's own column `jurisdiction_exchange` when it has one, else that of the company's row of the entity master, which `jurisdiction_from_the_entity_master` then says); per month column the smallest and the largest value among the values of the form `YYYY-MM`, the rows after `window_end`, the rows before `window_start` and the rows whose value is no month; and, when the table has `sell_month` and `target_status`, per target status the rows whose sell month lies after the window end and how many of them hold a non-empty `y_high`, `y_low`, `m_direction` or `w_gap` (at least one of the four).
    """
    has_side, has_jurisdiction = "side" in columns_present, "jurisdiction_exchange" in columns_present
    tier2_extras = "sell_month" in month_columns and "target_status" in columns_present
    result = {
        "rows": 0, "entity_ids": set(), "rows_per_side": {} if has_side else None, "ids_per_jurisdiction": {}, "jurisdiction_from_the_entity_master": not has_jurisdiction,
        "months": {column: {"smallest": None, "largest": None, "after": 0, "before": 0, "no_month": 0} for column in month_columns},
        "sell_after_by_status": {} if tier2_extras else None,
    }
    for row in rows:
        result["rows"] += 1
        entity_id = row.get("entity_id") or ""
        if entity_id not in result["entity_ids"]:
            if len(result["entity_ids"]) >= max_entities:
                raise MemoryError("more distinct entity_id than --max-table-rows")
            result["entity_ids"].add(entity_id)
        if has_side:
            bump_value(result["rows_per_side"], row.get("side"))
        jurisdiction = label_of(row.get("jurisdiction_exchange") if has_jurisdiction else jurisdiction_by_entity_id.get(entity_id, "(in no row of the entity master)"))
        if jurisdiction not in result["ids_per_jurisdiction"] and len(result["ids_per_jurisdiction"]) >= MAX_DISTINCT_VALUES:
            jurisdiction = OTHER_VALUES
        result["ids_per_jurisdiction"].setdefault(jurisdiction, set()).add(entity_id)
        for column in month_columns:
            value, of_column = text_of_field(row, column), result["months"][column]
            if not is_month(value):
                of_column["no_month"] += 1
                continue
            of_column["smallest"] = value if of_column["smallest"] is None or value < of_column["smallest"] else of_column["smallest"]
            of_column["largest"] = value if of_column["largest"] is None or value > of_column["largest"] else of_column["largest"]
            of_column["after"] += int(value > window_end)
            of_column["before"] += int(value < window_start)
        if tier2_extras:
            sell_month = text_of_field(row, "sell_month")
            if is_month(sell_month) and sell_month > window_end:
                status = label_of(row.get("target_status"))
                if status not in result["sell_after_by_status"] and len(result["sell_after_by_status"]) >= MAX_DISTINCT_VALUES:
                    status = OTHER_VALUES
                entry = result["sell_after_by_status"].setdefault(status, [0, 0])
                entry[0] += 1
                entry[1] += int(any(text_of_field(row, column) for column in TARGET_COLUMNS))
    return result


def lines_of_table_sides_and_window(table, result, month_columns, side_by_entity_id, window_start, window_end, probe="sides-and-window"):
    """Turns the counts of one table into output lines. Pure function. The distinct `entity_id` are put into four classes by the entity master: a `train_company` row, a `locked_test_company` row, a row with another side value, no row."""
    lines = [(probe, table, "data_rows", result["rows"]), (probe, table, "distinct_entity_id", len(result["entity_ids"]))]
    classes = {"train": 0, "test": 0, "other": 0, "none": 0}
    for entity_id in result["entity_ids"]:
        side = side_by_entity_id.get(entity_id)
        classes["none" if side is None else "train" if side == TRAIN_SIDE_VALUE else "test" if side == TEST_SIDE_VALUE else "other"] += 1
    lines.append((probe, table, "distinct_entity_id_that_are_a_train_company_row_of_the_entity_master", classes["train"]))
    lines.append((probe, table, "distinct_entity_id_that_are_a_locked_test_company_row_of_the_entity_master", classes["test"]))
    lines.append((probe, table, "distinct_entity_id_that_are_a_row_of_the_entity_master_with_another_side_value", classes["other"]))
    lines.append((probe, table, "distinct_entity_id_that_are_in_no_row_of_the_entity_master", classes["none"]))
    if result["rows_per_side"] is None:
        lines.append((probe, table, "rows_per_value_of_side", "the table has no column side"))
    else:
        for value in sorted(result["rows_per_side"]):
            lines.append((probe, table, f"rows_with_side={value}", result["rows_per_side"][value]))
    lines.append((probe, table, "the_jurisdiction_is_taken_from", "the entity master (the table has no column jurisdiction_exchange)" if result["jurisdiction_from_the_entity_master"] else "the table's column jurisdiction_exchange"))
    for jurisdiction in sorted(result["ids_per_jurisdiction"]):
        lines.append((probe, table, f"distinct_entity_id_with_jurisdiction={jurisdiction}", len(result["ids_per_jurisdiction"][jurisdiction])))
    for column in month_columns:
        of_column = result["months"][column]
        lines.append((probe, table, f"smallest_{column}", of_column["smallest"] if of_column["smallest"] is not None else "none"))
        lines.append((probe, table, f"largest_{column}", of_column["largest"] if of_column["largest"] is not None else "none"))
        lines.append((probe, table, f"rows_whose_{column}_lies_after_the_window_end_{window_end}", of_column["after"]))
        lines.append((probe, table, f"rows_whose_{column}_lies_before_the_window_start_{window_start}", of_column["before"]))
        lines.append((probe, table, f"rows_whose_{column}_is_not_of_the_form_YYYY-MM", of_column["no_month"]))
    if result["sell_after_by_status"] is not None:
        for status in sorted(result["sell_after_by_status"]):
            rows_after, with_target = result["sell_after_by_status"][status]
            lines.append((probe, table, f"rows_whose_sell_month_lies_after_the_window_end|target_status={status}", rows_after))
            lines.append((probe, table, f"rows_whose_sell_month_lies_after_the_window_end_and_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status={status}", with_target))
    return lines


def lines_of_set_comparisons(id_sets, probe="sides-and-window"):
    """For every pair of the tables entries, tier1 and tier2 that were read: whether their sets of `entity_id` are equal, and the size of each difference. Pure function."""
    lines = []
    names = [name for name in ("entries", "tier1", "tier2") if name in id_sets]
    for first_index, first in enumerate(names):
        for second in names[first_index + 1:]:
            case = f"entity_id_sets|{first}_and_{second}"
            lines.append((probe, case, "the_two_sets_are_equal", id_sets[first] == id_sets[second]))
            lines.append((probe, case, f"entity_id_in_{first}_and_not_in_{second}", len(id_sets[first] - id_sets[second])))
            lines.append((probe, case, f"entity_id_in_{second}_and_not_in_{first}", len(id_sets[second] - id_sets[first])))
    return lines


def lines_of_price_file_companies(classified, entries_ids_per_jurisdiction, entries_ids, probe="sides-and-window"):
    """The companies that have price files on disk, per jurisdiction and together, against the companies of entries. Pure function.

    A company with price files is a symbol of the file names (a Taiwan file `<SYMBOL>_<YEAR>.json`, or a monthly file of the United States) that equals the `primary_symbol` of exactly one row of the entity master of that jurisdiction, a training-side row. Symbols of the other three classes are counted and belong to no company here. `entries_ids_per_jurisdiction` is None when entries was not read; then only the price-file side is printed.
    """
    lines, all_ids = [], set()
    for jurisdiction in JURISDICTIONS_WITH_PRICE_FILES:
        case = f"price_files|jurisdiction={jurisdiction}"
        classes = {"one_training_side_row": 0, "several_training_side_rows": 0, "not_training_side": 0, "not_in_the_entity_master": 0}
        ids = set()
        for _symbol, symbol_class, entity_id in classified[jurisdiction]:
            classes[symbol_class] += 1
            if entity_id is not None:
                ids.add(entity_id)
        all_ids |= ids
        lines.append((probe, case, "symbols_in_the_price_file_names", len(classified[jurisdiction])))
        for symbol_class, count in classes.items():
            lines.append((probe, case, f"symbols_in_the_price_file_names|{symbol_class}", count))
        lines.append((probe, case, "companies_with_price_files_on_disk", len(ids)))
        if entries_ids_per_jurisdiction is not None:
            of_entries = entries_ids_per_jurisdiction.get(jurisdiction, set())
            lines.append((probe, case, "distinct_entity_id_of_entries_with_that_jurisdiction", len(of_entries)))
            lines.append((probe, case, "the_two_sets_are_equal", ids == of_entries))
            lines.append((probe, case, "companies_with_price_files_and_not_in_entries", len(ids - of_entries)))
            lines.append((probe, case, "companies_in_entries_and_without_price_files", len(of_entries - ids)))
    case = "price_files|all_jurisdictions"
    lines.append((probe, case, "companies_with_price_files_on_disk", len(all_ids)))
    if entries_ids is not None:
        lines.append((probe, case, "distinct_entity_id_of_entries", len(entries_ids)))
        lines.append((probe, case, "the_two_sets_are_equal", all_ids == entries_ids))
        lines.append((probe, case, "companies_with_price_files_and_not_in_entries", len(all_ids - entries_ids)))
        lines.append((probe, case, "companies_in_entries_and_without_price_files", len(entries_ids - all_ids)))
    return lines


def probe_sides_and_window(args):
    """Probe 1. Reads the entity master (four columns, all rows), streams each of the four tables once, and lists the names of the price files (no price file is opened). Yields output lines. Largest objects: the list of the master's rows and one set of distinct `entity_id` per table."""
    probe = "sides-and-window"
    lacking = lacking_lines(probe, "", args, [("entity_master", "table", ("entity_id", "jurisdiction_exchange", "primary_symbol", "side")), ("window_start", "value", ()), ("window_end", "value", ())])
    if lacking:
        yield from lacking
        return
    master_rows = read_master(args, ("entity_id", "jurisdiction_exchange", "primary_symbol", "side"))
    side_by_entity_id = side_by_entity_id_of(master_rows)
    jurisdiction_by_entity_id = {row["entity_id"]: row["jurisdiction_exchange"] for row in master_rows}
    id_sets, entries_ids_per_jurisdiction = {}, None
    for table, month_columns in TABLES_OF_PROBE_1:
        lacking = lacking_lines(probe, table, args, [(table, "table", ("entity_id",) + month_columns)])
        if lacking:
            yield from lacking
            continue
        result = compute_sides_and_window_of_table(iter_tsv_rows(getattr(args, table)), set(read_tsv_header(getattr(args, table))), month_columns, jurisdiction_by_entity_id, args.window_start, args.window_end, args.max_table_rows)
        yield from lines_of_table_sides_and_window(table, result, month_columns, side_by_entity_id, args.window_start, args.window_end)
        id_sets[table] = result["entity_ids"]
        if table == "entries":
            entries_ids_per_jurisdiction = result["ids_per_jurisdiction"]
    yield from lines_of_set_comparisons(id_sets)
    lacking = lacking_lines(probe, "price_files", args, [("us_dir", "folder", ()), ("tw_dir", "folder", ())])
    if lacking:
        yield from lacking
        return
    _symbols, classified = price_file_symbols(args, master_rows)
    yield from lines_of_price_file_companies(classified, entries_ids_per_jurisdiction, id_sets.get("entries"))


# ----------------------------------------------------------------------------------------------------------------------
# Probe 2: raw-to-entries
# ----------------------------------------------------------------------------------------------------------------------

def unusable_class(high_text, low_text, close_text):
    """Says why a raw row has no usable highest, lowest or closing price. Pure function.

    Returns (class, only the third price is unusable). The class is `not_a_number_or_missing` when at least one of the three is missing or no finite number; else `zero_or_negative` when at least one of the three is not above 0; else the empty text (the row is usable). A row with both kinds of fault is counted under `not_a_number_or_missing`.
    """
    numbers = [number_or_none(text) for text in (high_text, low_text, close_text)]
    first_two_usable = all(number is not None and number > 0.0 for number in numbers[:2])
    if any(number is None for number in numbers):
        return "not_a_number_or_missing", first_two_usable
    if any(number <= 0.0 for number in numbers):
        return "zero_or_negative", first_two_usable
    return "", False


def us_raw_rows(monthly_document):
    """Returns the raw rows of one monthly document of the United States as a list of (month, highest, lowest, closing price as recorded), in ascending order of the date key. Pure function.

    The rows are the entries of `Monthly Adjusted Time Series`. The month of a row is the first 7 characters of its date key; a key that is no date `YYYY-MM-DD` gives the month None. Because the list is in ascending order of the date, the last row of a month is the one with the latest date; it stands for the month.
    """
    series = monthly_document.get("Monthly Adjusted Time Series") if isinstance(monthly_document, dict) else None
    series = series if isinstance(series, dict) else {}
    rows = []
    for date in sorted(series, key=str):
        fields = series[date] if isinstance(series[date], dict) else {}
        rows.append((str(date)[:7] if DATE_FORM.match(str(date)) else None, fields.get("2. high"), fields.get("3. low"), fields.get("4. close")))
    return rows


def tw_raw_rows(document, year_of_file_name):
    """Returns (raw rows, counts) of one Taiwan file (one company and year; its rows are months). Pure function.

    How the month of a row is formed: the file's columns `年度` (the year) and `月份` (the month of the year) are read (found by these names in `fields`; without them the first and the second column). The year of these files is counted from 1911 (the year 109 is 2020), so 1911 is added to a year below 1000; a year of 1000 or more is taken as it stands. The month is then `YYYY-MM`. A row whose year or month is no whole number, or whose month is not 1 to 12, has the month None. A row whose year differs from the year in the file name is counted.
    The highest and the lowest price are the columns `最高價` and `最低價` (else the third and fourth column), as in the data probes. These files hold no closing price; the third price is the column `加權(A/B)平均價` (the average price weighted by volume; else the fifth column), and it stands where the brief says "closing price".
    A file whose `stat` is not `OK` or whose `data` is no list has no rows and is counted.
    """
    counts = {"files_read": 1}
    if not isinstance(document, dict) or document.get("stat") != "OK" or not isinstance(document.get("data"), list):
        counts["files_whose_stat_is_not_OK_or_without_rows_list"] = 1
        return [], counts
    fields = document.get("fields") if isinstance(document.get("fields"), list) else []
    index = {name: (fields.index(name) if name in fields else fallback) for name, fallback in (("年度", 0), ("月份", 1), ("最高價", 2), ("最低價", 3), ("加權(A/B)平均價", 4))}
    rows = []
    for row in document["data"]:
        if not isinstance(row, list) or len(row) <= max(index.values()):
            bump(counts, "raw_rows_without_the_five_columns")
            rows.append((None, None, None, None))
            continue
        year_text, month_text = str(row[index["年度"]]).strip(), str(row[index["月份"]]).strip()
        month = None
        if year_text.isdigit() and month_text.isdigit() and 1 <= int(month_text) <= 12:
            year = int(year_text) + (1911 if int(year_text) < 1000 else 0)
            month = f"{year:04d}-{int(month_text):02d}"
            if str(year) != str(year_of_file_name):
                bump(counts, "raw_rows_whose_year_differs_from_the_year_in_the_file_name")
        rows.append((month, row[index["最高價"]], row[index["最低價"]], row[index["加權(A/B)平均價"]]))
    return rows, counts


def expected_months_of_raw_rows(raw_rows, window_start, window_end):
    """Counts the raw rows of one company and says which months are expected in entries. Pure function.

    `raw_rows` is a list of (month or None, highest, lowest, third price as recorded) in which the last row of a month stands for the month. Returns (counts, set of expected months). A month is expected in entries when it lies inside the window (`window_start` ≤ month ≤ `window_end`) and the row that stands for it has a usable highest, lowest and third price (`unusable_class`).
    The counts add up like this: raw_rows = rows whose month is not readable + rows after the window end + rows before the window start + rows inside the window; rows inside the window = rows that do not stand for their month + months inside the window; months inside the window = months whose row has no usable prices (two classes) + rows expected in entries.
    """
    counts = {key: 0 for key in (
        "raw_rows", "raw_rows_whose_month_is_not_readable", "raw_rows_whose_month_lies_after_the_window_end", "raw_rows_whose_month_lies_before_the_window_start", "raw_rows_inside_the_window",
        "raw_rows_without_usable_prices|not_a_number_or_missing", "raw_rows_without_usable_prices|zero_or_negative", "raw_rows_without_usable_prices_in_which_only_the_third_price_is_unusable",
    )}
    rows_per_month, standing = {}, {}
    for month, high, low, close in raw_rows:
        counts["raw_rows"] += 1
        fault, only_third = unusable_class(high, low, close)
        if fault:
            counts["raw_rows_without_usable_prices|" + fault] += 1
            counts["raw_rows_without_usable_prices_in_which_only_the_third_price_is_unusable"] += int(only_third)
        if month is None:
            counts["raw_rows_whose_month_is_not_readable"] += 1
            continue
        rows_per_month[month] = rows_per_month.get(month, 0) + 1
        standing[month] = (high, low, close)
        if month > window_end:
            counts["raw_rows_whose_month_lies_after_the_window_end"] += 1
        elif month < window_start:
            counts["raw_rows_whose_month_lies_before_the_window_start"] += 1
        else:
            counts["raw_rows_inside_the_window"] += 1
    counts["months_that_occur_more_than_once_for_one_company"] = sum(1 for count in rows_per_month.values() if count > 1)
    expected = set()
    counts["months_inside_the_window"] = 0
    counts["months_inside_the_window_whose_row_has_no_usable_prices|not_a_number_or_missing"] = 0
    counts["months_inside_the_window_whose_row_has_no_usable_prices|zero_or_negative"] = 0
    for month, (high, low, close) in standing.items():
        if window_start <= month <= window_end:
            counts["months_inside_the_window"] += 1
            fault, _ = unusable_class(high, low, close)
            if fault:
                counts["months_inside_the_window_whose_row_has_no_usable_prices|" + fault] += 1
            else:
                expected.add(month)
    counts["raw_rows_inside_the_window_that_do_not_stand_for_their_month"] = counts["raw_rows_inside_the_window"] - counts["months_inside_the_window"]
    counts["rows_expected_in_entries"] = len(expected)
    return counts, expected


def collect_entries_months(rows, max_rows):
    """Reads entries into {jurisdiction: {entity_id: set of months}} and counts the rows per jurisdiction. One entry per (company, month), at most `max_rows` rows. Pure function (it reads the iterable once)."""
    months, rows_per_jurisdiction, total = {}, {}, 0
    for row in rows:
        total += 1
        if total > max_rows:
            raise MemoryError("entries has more rows than --max-table-rows")
        jurisdiction = row.get("jurisdiction_exchange") or ""
        bump(rows_per_jurisdiction, jurisdiction)
        months.setdefault(jurisdiction, {}).setdefault(row.get("entity_id") or "", set()).add(text_of_field(row, "month"))
    return months, rows_per_jurisdiction


def compute_raw_to_entries_of_jurisdiction(classified, entries_months_by_entity, entries_rows, raw_rows_of_symbol, window_start, window_end):
    """Goes through the companies with price files of one jurisdiction and compares the months expected from the raw files with the months of entries. `raw_rows_of_symbol(symbol)` returns (raw rows or None, counts) and is the only thing that touches a file. It is called only for a symbol of the class `one_training_side_row`. One company's rows are held at a time. Returns a dictionary of counts.

    `pairs_in_entries_but_not_expected` holds also every (company, month) of entries whose company has no raw files that were read; these are counted apart as well.
    `companies_whose_expected_months_equal_their_months_in_entries` counts also a company whose raw files give no expected month and that has no row in entries (two empty sets are equal); such companies are counted apart as `companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries_and_that_have_no_row_in_entries`, so the first number can be larger than `entries_companies`.
    """
    counts = {"symbols_in_the_price_file_names": len(classified), "companies_whose_raw_files_were_read": 0, "rows_expected_in_entries": 0, "pairs_in_entries_but_not_expected": 0, "pairs_expected_but_not_in_entries": 0, "companies_whose_expected_months_equal_their_months_in_entries": 0, "companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries": 0, "companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries_and_that_have_no_row_in_entries": 0, "companies_whose_raw_files_were_read_and_that_have_no_row_in_entries": 0}
    visited = set()
    for symbol, symbol_class, entity_id in classified:
        if symbol_class != "one_training_side_row":
            bump(counts, "symbols_not_opened|" + symbol_class)
            continue
        raw_rows, part = raw_rows_of_symbol(symbol)
        counts = add_counts(counts, part)
        if raw_rows is None:
            continue
        counts["companies_whose_raw_files_were_read"] += 1
        part, expected = expected_months_of_raw_rows(raw_rows, window_start, window_end)
        counts = add_counts(counts, part)
        in_entries = entries_months_by_entity.get(entity_id, set())
        visited.add(entity_id)
        counts["pairs_in_entries_but_not_expected"] += len(in_entries - expected)
        counts["pairs_expected_but_not_in_entries"] += len(expected - in_entries)
        counts["companies_whose_expected_months_equal_their_months_in_entries"] += int(in_entries == expected)
        counts["companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries"] += int(not expected)
        counts["companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries_and_that_have_no_row_in_entries"] += int(not expected and not in_entries)
        counts["companies_whose_raw_files_were_read_and_that_have_no_row_in_entries"] += int(not in_entries)
    counts["entries_rows"] = entries_rows
    counts["entries_distinct_company_month_pairs"] = sum(len(months) for months in entries_months_by_entity.values())
    counts["entries_companies"] = len(entries_months_by_entity)
    counts["entries_companies_without_raw_files_that_were_read"] = 0
    counts["pairs_of_entries_companies_without_raw_files_that_were_read"] = 0
    for entity_id, months in entries_months_by_entity.items():
        if entity_id not in visited:
            counts["entries_companies_without_raw_files_that_were_read"] += 1
            counts["pairs_of_entries_companies_without_raw_files_that_were_read"] += len(months)
            counts["pairs_in_entries_but_not_expected"] += len(months)
    counts["entries_rows_minus_rows_expected_in_entries"] = counts["entries_rows"] - counts["rows_expected_in_entries"]
    return counts


RAW_TO_ENTRIES_QUANTITIES = (
    "symbols_in_the_price_file_names", "symbols_not_opened|several_training_side_rows", "symbols_not_opened|not_training_side", "symbols_not_opened|not_in_the_entity_master",
    "companies_whose_monthly_file_was_not_read", "files_read", "files_not_read", "files_whose_stat_is_not_OK_or_without_rows_list", "companies_whose_raw_files_were_read",
    "raw_rows", "raw_rows_without_the_five_columns", "raw_rows_whose_year_differs_from_the_year_in_the_file_name", "raw_rows_whose_month_is_not_readable",
    "raw_rows_whose_month_lies_after_the_window_end", "raw_rows_whose_month_lies_before_the_window_start", "raw_rows_inside_the_window",
    "raw_rows_without_usable_prices|not_a_number_or_missing", "raw_rows_without_usable_prices|zero_or_negative", "raw_rows_without_usable_prices_in_which_only_the_third_price_is_unusable",
    "months_that_occur_more_than_once_for_one_company", "raw_rows_inside_the_window_that_do_not_stand_for_their_month", "months_inside_the_window",
    "months_inside_the_window_whose_row_has_no_usable_prices|not_a_number_or_missing", "months_inside_the_window_whose_row_has_no_usable_prices|zero_or_negative",
    "rows_expected_in_entries", "entries_rows", "entries_rows_minus_rows_expected_in_entries", "entries_distinct_company_month_pairs", "entries_companies",
    "pairs_in_entries_but_not_expected", "pairs_expected_but_not_in_entries", "companies_whose_expected_months_equal_their_months_in_entries",
    "companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries", "companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries_and_that_have_no_row_in_entries", "companies_whose_raw_files_were_read_and_that_have_no_row_in_entries",
    "entries_companies_without_raw_files_that_were_read", "pairs_of_entries_companies_without_raw_files_that_were_read",
)
THIRD_PRICE_LABEL = {"US": "4. close (the closing price)", "TW": "加權(A/B)平均價 (the average price weighted by volume; these files hold no closing price)"}


def lines_of_raw_to_entries(jurisdiction, counts, window_start, window_end, probe="raw-to-entries"):
    """Turns the counts of one jurisdiction into output lines in a fixed order; a quantity that was never counted is printed as 0. Pure function."""
    case = f"jurisdiction={jurisdiction}"
    lines = [(probe, case, "window", f"{window_start} to {window_end}"), (probe, case, "the_third_price_of_a_raw_row_is_the_field", THIRD_PRICE_LABEL.get(jurisdiction, ""))]
    return lines + [(probe, case, quantity, counts.get(quantity, 0)) for quantity in RAW_TO_ENTRIES_QUANTITIES]


def raw_rows_reader(jurisdiction, args, symbols):
    """Returns the function `raw_rows_of_symbol(symbol)` of one jurisdiction for `compute_raw_to_entries_of_jurisdiction`. It reads one file at a time, of at most `--max-file-bytes` bytes. For Taiwan the files of one company are read in ascending order of their names, so that of two rows of one month the one of the later file stands for the month."""
    def of_united_states(symbol):
        document, _reason = read_json_file_bounded(Path(args.us_dir) / (symbol + data_probes.US_MONTHLY_SUFFIX), args.max_file_bytes)
        if document is None:
            return None, {"companies_whose_monthly_file_was_not_read": 1}
        return us_raw_rows(document), {"files_read": 1}

    def of_taiwan(symbol):
        rows, counts = [], {}
        for name in symbols["tw_files_by_symbol"][symbol]:
            document, _reason = read_json_file_bounded(Path(args.tw_dir) / name, args.max_file_bytes)
            if document is None:
                counts = add_counts(counts, {"files_not_read": 1})
                continue
            part_rows, part_counts = tw_raw_rows(document, data_probes.TW_FILE_NAME.match(name).group(2))
            rows.extend(part_rows)
            counts = add_counts(counts, part_counts)
        return rows, counts

    return of_united_states if jurisdiction == "US" else of_taiwan


def probe_raw_to_entries(args):
    """Probe 2. Reads the entity master (four columns), entries (company and month of every row) and the raw price files of training-side companies, one file at a time. Yields output lines (counts only)."""
    probe = "raw-to-entries"
    lacking = lacking_lines(probe, "", args, [("entries", "table", ("entity_id", "jurisdiction_exchange", "month")), ("entity_master", "table", ("entity_id", "jurisdiction_exchange", "primary_symbol", "side")), ("window_start", "value", ()), ("window_end", "value", ())])
    if lacking:
        yield from lacking
        return
    master_rows = read_master(args, ("entity_id", "jurisdiction_exchange", "primary_symbol", "side"))
    entries_months, rows_per_jurisdiction = collect_entries_months(iter_tsv_rows(args.entries), args.max_table_rows)
    for jurisdiction, argument in (("US", "us_dir"), ("TW", "tw_dir")):
        lacking = lacking_lines(probe, f"jurisdiction={jurisdiction}", args, [(argument, "folder", ())])
        if lacking:
            yield from lacking
            continue
        symbols, classified = price_file_symbols(args, master_rows)
        counts = compute_raw_to_entries_of_jurisdiction(classified[jurisdiction], entries_months.get(jurisdiction, {}), rows_per_jurisdiction.get(jurisdiction, 0), raw_rows_reader(jurisdiction, args, symbols), args.window_start, args.window_end)
        yield from lines_of_raw_to_entries(jurisdiction, counts, args.window_start, args.window_end)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 3: split-only-adjustment
# ----------------------------------------------------------------------------------------------------------------------

STORED_COLUMNS_OF_PROBE_3 = ("raw_high", "raw_low", "raw_close", "cum_split_factor_to_latest", "adj_high", "adj_low", "adj_close", "has_split_in_month", "intra_month_split_hl_contaminated")
RAW_FIELD_OF = {"raw_high": "2. high", "raw_low": "3. low", "raw_close": "4. close"}
ADJUSTED_OF = (("adj_high", "raw_high"), ("adj_low", "raw_low"), ("adj_close", "raw_close"))


def us_fields_by_month(monthly_document):
    """Returns the dictionary month -> fields of one monthly document of the United States; when several dates fall into one month the latest date stands for it. A date key that is no date is left out. Pure function."""
    series = monthly_document.get("Monthly Adjusted Time Series") if isinstance(monthly_document, dict) else None
    series = series if isinstance(series, dict) else {}
    by_month = {}
    for date in sorted(series, key=str):
        if DATE_FORM.match(str(date)):
            by_month[str(date)[:7]] = series[date] if isinstance(series[date], dict) else {}
    return by_month


def usable_split_events(splits_document):
    """Returns (usable events, counts) of one splits document. A usable event is a pair (effective date `YYYY-MM-DD`, factor) whose factor is a number above 0 and not equal to 1 and whose date is readable. The other events are left out and counted by the reason. Pure function."""
    events = splits_document.get("data") if isinstance(splits_document, dict) else None
    events = events if isinstance(events, list) else []
    usable, counts = [], {"split_events_in_the_raw_splits_files": len(events)}
    for event in events:
        event = event if isinstance(event, dict) else {}
        factor, date_text = number_or_none(event.get("split_factor")), str(event.get("effective_date", ""))[:10]
        if factor is None:
            bump(counts, "split_events_left_out|factor_missing_or_not_a_number")
        elif factor <= 0.0:
            bump(counts, "split_events_left_out|factor_not_above_0")
        elif factor == 1.0:
            bump(counts, "split_events_left_out|factor_equal_to_1")
        elif not DATE_FORM.match(date_text):
            bump(counts, "split_events_left_out|effective_date_not_readable")
        else:
            usable.append((date_text, factor))
    counts["split_events_used"] = len(usable)
    return usable, counts


def cum_split_factor(usable_events, month):
    """The product of the factors of the usable split events whose effective month is after `month`; 1 when there is none. Pure function."""
    return math.prod(factor for date_text, factor in usable_events if date_text[:7] > month)


def first_weekday_not_new_years_day(year, month):
    """The first day of a month that is a Monday to Friday and is not 1 January. Pure function."""
    day = datetime.date(year, month, 1)
    while day.weekday() >= 5 or (day.month == 1 and day.day == 1):
        day += datetime.timedelta(days=1)
    return day


def is_on_first_weekday(date_text):
    """Says whether a date `YYYY-MM-DD` is the first Monday-to-Friday day of its month that is not 1 January; False for a text that is no calendar date. Pure function."""
    try:
        day = datetime.date.fromisoformat(date_text)
    except ValueError:
        return False
    return day == first_weekday_not_new_years_day(day.year, day.month)


def within_adjusted_tolerance(stored, reference):
    """Says whether a stored adjusted price equals a reference: the absolute difference is at most 0.000001 or at most 1e-6 times the reference, whichever bound is larger. Pure function."""
    return abs(stored - reference) <= max(1e-6, 1e-6 * abs(reference))


def relative_difference(stored, reference):
    """|stored − reference| / |reference|. Pure function; the reference is above 0 wherever this is called."""
    return abs(stored - reference) / abs(reference)


def compare_us_company_with_entries(stored_by_month, fields_by_month, usable_events):
    """Recomputes the split-only adjustment of one company of the United States and compares it with the stored rows of entries. Pure function.

    `stored_by_month`: month -> the stored texts of the columns of `STORED_COLUMNS_OF_PROBE_3`. `fields_by_month`: the raw monthly fields (`us_fields_by_month`). `usable_events`: see `usable_split_events`.
    For every stored row: `cum` = `cum_split_factor(usable_events, month)`; the recomputed adjusted prices are the raw file's highest, lowest and closing price divided by `cum`.
    Returns (counts, largest differences). The counts:
    - `entries_rows_of_the_companies_compared`; rows whose month is not in the raw file; rows not recomputed because a raw price is missing or not above 0; `entries_rows_recomputed`.
    - `raw_prices`: rows in which the stored `raw_high`, `raw_low` and `raw_close` all equal the raw file's numbers within 0.0000005; rows in which at least one differs or is not readable.
    - `cum_split_factor_to_latest`: rows equal to `cum` (relative difference at most 1e-7), differing, not readable.
    - `adj_high`, `adj_low`, `adj_close`: rows equal to the recomputed value (`within_adjusted_tolerance`), differing, not readable.
    - the provider's adjusted close (the raw field `5. adjusted close`): rows whose stored `adj_close` equals it although it differs from raw close / `cum`; rows in which the provider's adjusted close itself equals raw close / `cum`, so that the two cannot be told apart in that row.
    - rows of months with a dividend amount above 0 in the raw file, and in how many of them the stored `adj_close` equals raw close / `cum`.
    - the split months: see `lines_of_split_only_adjustment`. The split months of the raw file are the effective months of the usable events that are months of the raw monthly series. For the rows of entries that are such a month: the value of `intra_month_split_hl_contaminated`, and whether every effective date of the month is the first Monday-to-Friday day of the month that is not 1 January.
    The largest differences: the largest absolute difference of a stored raw price, and the largest relative difference of `cum_split_factor_to_latest`, `adj_high`, `adj_low` and `adj_close`.
    """
    counts, largest = {}, {}
    for month, stored in stored_by_month.items():
        bump(counts, "entries_rows_of_the_companies_compared")
        fields = fields_by_month.get(month)
        if fields is None:
            bump(counts, "entries_rows_whose_month_is_not_in_the_raw_monthly_file")
            continue
        raw = {name: number_or_none(fields.get(key)) for name, key in RAW_FIELD_OF.items()}
        if any(value is None or value <= 0.0 for value in raw.values()):
            bump(counts, "entries_rows_not_recomputed_because_a_raw_price_is_missing_or_not_above_0")
            continue
        bump(counts, "entries_rows_recomputed")
        cum = cum_split_factor(usable_events, month)
        stored_raw = {name: number_or_none(stored[name]) for name in RAW_FIELD_OF}
        if any(value is None for value in stored_raw.values()):
            bump(counts, "raw_prices|rows_in_which_at_least_one_differs_or_is_not_readable")
        else:
            difference = max(abs(stored_raw[name] - raw[name]) for name in RAW_FIELD_OF)
            largest["raw_prices"] = larger_of(largest.get("raw_prices"), difference)
            bump(counts, "raw_prices|rows_in_which_all_three_equal_the_raw_file" if difference <= 0.0000005 + 1e-12 else "raw_prices|rows_in_which_at_least_one_differs_or_is_not_readable")
        stored_cum = number_or_none(stored["cum_split_factor_to_latest"])
        if stored_cum is None:
            bump(counts, "cum_split_factor_to_latest|rows_not_readable")
        else:
            difference = relative_difference(stored_cum, cum)
            largest["cum_split_factor_to_latest"] = larger_of(largest.get("cum_split_factor_to_latest"), difference)
            bump(counts, "cum_split_factor_to_latest|rows_equal_to_the_recomputed_value" if difference <= 1e-7 else "cum_split_factor_to_latest|rows_that_differ_from_the_recomputed_value")
        for adjusted_name, raw_name in ADJUSTED_OF:
            stored_value, recomputed = number_or_none(stored[adjusted_name]), raw[raw_name] / cum
            if stored_value is None:
                bump(counts, adjusted_name + "|rows_not_readable")
                continue
            largest[adjusted_name] = larger_of(largest.get(adjusted_name), relative_difference(stored_value, recomputed))
            bump(counts, adjusted_name + ("|rows_equal_to_the_recomputed_value" if within_adjusted_tolerance(stored_value, recomputed) else "|rows_that_differ_from_the_recomputed_value"))
        stored_close, split_only_close = number_or_none(stored["adj_close"]), raw["raw_close"] / cum
        provider_close = number_or_none(fields.get("5. adjusted close"))
        if provider_close is not None and within_adjusted_tolerance(provider_close, split_only_close):
            bump(counts, "rows_in_which_the_providers_adjusted_close_equals_raw_close_over_cum_so_the_two_cannot_be_told_apart")
        if stored_close is not None and provider_close is not None and within_adjusted_tolerance(stored_close, provider_close) and not within_adjusted_tolerance(stored_close, split_only_close):
            bump(counts, "rows_whose_stored_adj_close_equals_the_providers_adjusted_close_although_it_differs_from_raw_close_over_cum")
        dividend = number_or_none(fields.get("7. dividend amount"))
        if dividend is not None and dividend > 0.0:
            bump(counts, "rows_of_months_with_a_dividend_amount_above_0_in_the_raw_file")
            if stored_close is not None and within_adjusted_tolerance(stored_close, split_only_close):
                bump(counts, "rows_of_months_with_a_dividend_amount_above_0_whose_stored_adj_close_equals_raw_close_over_cum")
    split_months = {date_text[:7] for date_text, _factor in usable_events if date_text[:7] in fields_by_month}
    flagged = {month for month, stored in stored_by_month.items() if stored["has_split_in_month"] == "yes"}
    with_row = split_months & set(stored_by_month)
    bump(counts, "split_events_used_whose_effective_month_is_not_in_the_companys_raw_monthly_series", sum(1 for date_text, _factor in usable_events if date_text[:7] not in fields_by_month))
    bump(counts, "split_months_of_the_raw_files_inside_the_companys_raw_monthly_series", len(split_months))
    bump(counts, "split_months_of_the_raw_files_with_a_row_in_entries", len(with_row))
    bump(counts, "split_months_of_the_raw_files_without_a_row_in_entries", len(split_months - set(stored_by_month)))
    bump(counts, "entries_rows_with_has_split_in_month_yes", len(flagged))
    bump(counts, "split_months_of_the_raw_files_with_a_row_in_entries_that_is_not_flagged", len(with_row - flagged))
    bump(counts, "entries_rows_with_has_split_in_month_yes_without_a_split_event_in_the_raw_file", len(flagged - split_months))
    for month in with_row:
        every_date_on_first_day = all(is_on_first_weekday(date_text) for date_text, _factor in usable_events if date_text[:7] == month)
        value = stored_by_month[month]["intra_month_split_hl_contaminated"]
        group = "yes" if value == "yes" else "no" if value == "no" else "another_value"
        bump(counts, f"split_months_with_a_row|intra_month_split_hl_contaminated={group}")
        bump(counts, f"split_months_with_a_row|intra_month_split_hl_contaminated={group}|" + ("every_effective_date_is_the_first_weekday_of_the_month" if every_date_on_first_day else "an_effective_date_is_not_the_first_weekday_of_the_month"))
    return counts, largest


def collect_entries_for_split_probe(rows, has_anchor_basis, max_rows):
    """Reads entries once for probe 3. Returns (stored rows of the United States as {entity_id: {month: stored texts}}, counts of the Taiwan rows). At most `max_rows` rows of the United States are kept. Pure function (it reads the iterable once).

    The Taiwan counts come from entries alone: rows; rows with `has_split_in_month` = `yes`; rows with `intra_month_split_hl_contaminated` = `yes`; rows per value of `entry_hl_status`; rows per value of `anchor_basis` (when the table has that column).
    """
    us_rows, kept = {}, 0
    taiwan = {"rows": 0, "has_split_yes": 0, "contaminated_yes": 0, "entry_hl_status": {}, "anchor_basis": {} if has_anchor_basis else None}
    for row in rows:
        jurisdiction = row.get("jurisdiction_exchange")
        if jurisdiction == "US":
            kept += 1
            if kept > max_rows:
                raise MemoryError("entries has more rows of the United States than --max-table-rows")
            us_rows.setdefault(row.get("entity_id") or "", {})[text_of_field(row, "month")] = {column: text_of_field(row, column) for column in STORED_COLUMNS_OF_PROBE_3}
        elif jurisdiction == "TW":
            taiwan["rows"] += 1
            taiwan["has_split_yes"] += int(row.get("has_split_in_month") == "yes")
            taiwan["contaminated_yes"] += int(row.get("intra_month_split_hl_contaminated") == "yes")
            bump_value(taiwan["entry_hl_status"], row.get("entry_hl_status"))
            if has_anchor_basis:
                bump_value(taiwan["anchor_basis"], row.get("anchor_basis"))
    return us_rows, taiwan


def compute_split_only_adjustment(classified_us, us_rows_by_entity, documents_of_symbol):
    """Goes through the companies of the United States with price files and adds up the counts of `compare_us_company_with_entries`. `documents_of_symbol(symbol)` returns (monthly document or None, splits document or None) and is the only thing that touches a file; it is called only for a symbol of the class `one_training_side_row`. Returns (counts, largest differences).

    A company whose splits file is missing or not readable is not recomputed (the factor `cum` is not known); its rows of entries are counted. So are the rows of entries of companies without a raw monthly file that was read.
    """
    counts, largest, visited = {"symbols_in_the_price_file_names": len(classified_us)}, {}, set()
    for symbol, symbol_class, entity_id in classified_us:
        if symbol_class != "one_training_side_row":
            bump(counts, "symbols_not_opened|" + symbol_class)
            continue
        monthly, splits = documents_of_symbol(symbol)
        if monthly is None:
            bump(counts, "companies_whose_monthly_file_was_not_read")
            continue
        visited.add(entity_id)
        stored_by_month = us_rows_by_entity.get(entity_id, {})
        if splits is None:
            bump(counts, "companies_without_a_readable_splits_file")
            bump(counts, "entries_rows_of_companies_without_a_readable_splits_file", len(stored_by_month))
            continue
        bump(counts, "companies_compared")
        usable_events, part = usable_split_events(splits)
        counts = add_counts(counts, part)
        part, part_largest = compare_us_company_with_entries(stored_by_month, us_fields_by_month(monthly), usable_events)
        counts = add_counts(counts, part)
        for key, value in part_largest.items():
            largest[key] = larger_of(largest.get(key), value)
    for entity_id, stored_by_month in us_rows_by_entity.items():
        if entity_id not in visited:
            bump(counts, "entries_companies_without_a_raw_monthly_file_that_was_read")
            bump(counts, "entries_rows_of_companies_without_a_raw_monthly_file_that_was_read", len(stored_by_month))
    return counts, largest


SPLIT_ONLY_QUANTITIES = (
    "symbols_in_the_price_file_names", "symbols_not_opened|several_training_side_rows", "symbols_not_opened|not_training_side", "symbols_not_opened|not_in_the_entity_master",
    "companies_whose_monthly_file_was_not_read", "companies_without_a_readable_splits_file", "entries_rows_of_companies_without_a_readable_splits_file", "companies_compared",
    "entries_companies_without_a_raw_monthly_file_that_was_read", "entries_rows_of_companies_without_a_raw_monthly_file_that_was_read",
    "split_events_in_the_raw_splits_files", "split_events_left_out|factor_missing_or_not_a_number", "split_events_left_out|factor_not_above_0", "split_events_left_out|factor_equal_to_1", "split_events_left_out|effective_date_not_readable", "split_events_used",
    "entries_rows_of_the_companies_compared", "entries_rows_whose_month_is_not_in_the_raw_monthly_file", "entries_rows_not_recomputed_because_a_raw_price_is_missing_or_not_above_0", "entries_rows_recomputed",
    "raw_prices|rows_in_which_all_three_equal_the_raw_file", "raw_prices|rows_in_which_at_least_one_differs_or_is_not_readable",
    "cum_split_factor_to_latest|rows_equal_to_the_recomputed_value", "cum_split_factor_to_latest|rows_that_differ_from_the_recomputed_value", "cum_split_factor_to_latest|rows_not_readable",
    "adj_high|rows_equal_to_the_recomputed_value", "adj_high|rows_that_differ_from_the_recomputed_value", "adj_high|rows_not_readable",
    "adj_low|rows_equal_to_the_recomputed_value", "adj_low|rows_that_differ_from_the_recomputed_value", "adj_low|rows_not_readable",
    "adj_close|rows_equal_to_the_recomputed_value", "adj_close|rows_that_differ_from_the_recomputed_value", "adj_close|rows_not_readable",
    "rows_whose_stored_adj_close_equals_the_providers_adjusted_close_although_it_differs_from_raw_close_over_cum",
    "rows_in_which_the_providers_adjusted_close_equals_raw_close_over_cum_so_the_two_cannot_be_told_apart",
    "rows_of_months_with_a_dividend_amount_above_0_in_the_raw_file", "rows_of_months_with_a_dividend_amount_above_0_whose_stored_adj_close_equals_raw_close_over_cum",
    "split_events_used_whose_effective_month_is_not_in_the_companys_raw_monthly_series", "split_months_of_the_raw_files_inside_the_companys_raw_monthly_series",
    "split_months_of_the_raw_files_with_a_row_in_entries", "split_months_of_the_raw_files_without_a_row_in_entries", "entries_rows_with_has_split_in_month_yes",
    "split_months_of_the_raw_files_with_a_row_in_entries_that_is_not_flagged", "entries_rows_with_has_split_in_month_yes_without_a_split_event_in_the_raw_file",
) + tuple(
    f"split_months_with_a_row|intra_month_split_hl_contaminated={group}{detail}"
    for group in ("no", "yes", "another_value")
    for detail in ("", "|every_effective_date_is_the_first_weekday_of_the_month", "|an_effective_date_is_not_the_first_weekday_of_the_month")
)


def lines_of_split_only_adjustment(counts, largest, taiwan, probe="split-only-adjustment"):
    """Turns the counts of probe 3 into output lines in a fixed order; a quantity that was never counted is printed as 0. Pure function.

    Two answers on the split months of the United States: the set of the raw files' split months that have a row in entries equals the set of the rows of entries with `has_split_in_month` = `yes` (no such month is unflagged and no flagged row is without an event); and the same with all split months inside the raw series (then also no split month is without a row in entries).
    `taiwan` is the second result of `collect_entries_for_split_probe`.
    """
    case = "united_states"
    lines = [(probe, case, quantity, counts.get(quantity, 0)) for quantity in SPLIT_ONLY_QUANTITIES]
    unflagged, without_event, without_row = (counts.get(key, 0) for key in ("split_months_of_the_raw_files_with_a_row_in_entries_that_is_not_flagged", "entries_rows_with_has_split_in_month_yes_without_a_split_event_in_the_raw_file", "split_months_of_the_raw_files_without_a_row_in_entries"))
    lines.append((probe, case, "the_split_months_with_a_row_in_entries_and_the_rows_with_has_split_in_month_yes_are_the_same_set", unflagged == 0 and without_event == 0))
    lines.append((probe, case, "the_split_months_inside_the_raw_series_and_the_rows_with_has_split_in_month_yes_are_the_same_set", unflagged == 0 and without_event == 0 and without_row == 0))
    lines.append((probe, case, "raw_prices|largest_absolute_difference", scientific(largest.get("raw_prices"))))
    for name in ("cum_split_factor_to_latest", "adj_high", "adj_low", "adj_close"):
        lines.append((probe, case, f"{name}|largest_relative_difference", scientific(largest.get(name))))
    case = "taiwan_counts_from_entries_alone"
    lines.append((probe, case, "entries_rows", taiwan["rows"]))
    lines.append((probe, case, "entries_rows_with_has_split_in_month_yes", taiwan["has_split_yes"]))
    lines.append((probe, case, "entries_rows_with_intra_month_split_hl_contaminated_yes", taiwan["contaminated_yes"]))
    for value in sorted(taiwan["entry_hl_status"]):
        lines.append((probe, case, f"entries_rows_with_entry_hl_status={value}", taiwan["entry_hl_status"][value]))
    if taiwan["anchor_basis"] is None:
        lines.append((probe, case, "entries_rows_per_value_of_anchor_basis", "the table has no column anchor_basis"))
    else:
        for value in sorted(taiwan["anchor_basis"]):
            lines.append((probe, case, f"entries_rows_with_anchor_basis={value}", taiwan["anchor_basis"][value]))
    return lines


def probe_split_only_adjustment(args):
    """Probe 3. Reads the entity master (four columns), entries (nine stored columns of the rows of the United States) and the two raw files of every training-side company of the United States, one company at a time. Yields output lines (counts and largest differences)."""
    probe = "split-only-adjustment"
    lacking = lacking_lines(probe, "", args, [("entries", "table", ("entity_id", "jurisdiction_exchange", "month", "entry_hl_status") + STORED_COLUMNS_OF_PROBE_3), ("entity_master", "table", ("entity_id", "jurisdiction_exchange", "primary_symbol", "side")), ("us_dir", "folder", ())])
    if lacking:
        yield from lacking
        return
    master_rows = read_master(args, ("entity_id", "jurisdiction_exchange", "primary_symbol", "side"))
    us_rows_by_entity, taiwan = collect_entries_for_split_probe(iter_tsv_rows(args.entries), "anchor_basis" in read_tsv_header(args.entries), args.max_table_rows)
    us_names = list_file_names(args.us_dir, args.max_file_names)
    symbols = data_probes.symbols_from_price_file_names([], us_names)
    classified = classify_price_symbols(master_rows, symbols)
    with_splits_file = set(symbols["us_symbols_with_splits_file"])

    def documents_of_symbol(symbol):
        monthly = read_json_file_bounded(Path(args.us_dir) / (symbol + data_probes.US_MONTHLY_SUFFIX), args.max_file_bytes)[0]
        splits = read_json_file_bounded(Path(args.us_dir) / (symbol + data_probes.US_SPLITS_SUFFIX), args.max_file_bytes)[0] if monthly is not None and symbol in with_splits_file else None
        return monthly, splits

    counts, largest = compute_split_only_adjustment(classified["US"], us_rows_by_entity, documents_of_symbol)
    yield from lines_of_split_only_adjustment(counts, largest, taiwan)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 4: targets
# ----------------------------------------------------------------------------------------------------------------------

def collect_entries_prices(rows, max_rows):
    """Reads entries into the dictionary (entity_id, month) -> (adj_high, adj_low, adj_close, adj_anchor_prior_close, the anchor's text is empty, jurisdiction); a number that is not readable is None. One entry per row, at most `max_rows`. Pure function (it reads the iterable once)."""
    prices = {}
    for row in rows:
        if len(prices) >= max_rows:
            raise MemoryError("entries has more rows than --max-table-rows")
        anchor_text = text_of_field(row, "adj_anchor_prior_close")
        prices[(row.get("entity_id") or "", text_of_field(row, "month"))] = (number_or_none(row.get("adj_high")), number_or_none(row.get("adj_low")), number_or_none(row.get("adj_close")), number_or_none(anchor_text), anchor_text == "", row.get("jurisdiction_exchange") or "")
    return prices


def recompute_targets(high, low, anchor):
    """Recomputes the four targets with natural logarithms. Pure function.

    y_high = ln(high / anchor); y_low = ln(low / anchor); m_direction = (y_high + y_low) / 2; w_gap = y_high − y_low. The bound on the absolute difference between a stored and a recomputed target is 2e-8 + 1e-6 × (1 / high + 1 / low + 2 / anchor): the stored prices have 6 decimals. Returns ({name: value}, bound), or None when one of the three prices is missing or not above 0.
    """
    if high is None or low is None or anchor is None or high <= 0.0 or low <= 0.0 or anchor <= 0.0:
        return None
    y_high, y_low = math.log(high / anchor), math.log(low / anchor)
    return {"y_high": y_high, "y_low": y_low, "m_direction": (y_high + y_low) / 2.0, "w_gap": y_high - y_low}, 2e-8 + 1e-6 * (1.0 / high + 1.0 / low + 2.0 / anchor)


def tally_targets(counts, largest, case, row, recomputed):
    """Adds one observed row to the counts of a case: per target, inside or outside the bound or not a number, and the largest absolute difference; and the sign of the stored `w_gap`. Changes the two dictionaries it is given (local ones of the calling function)."""
    targets, bound = recomputed
    for name in TARGET_COLUMNS:
        stored = number_or_none(row.get(name))
        if stored is None:
            bump(counts, (case, f"{name}|rows_whose_stored_value_is_not_a_number"))
            continue
        difference = abs(stored - targets[name])
        largest[(case, name)] = larger_of(largest.get((case, name)), difference)
        bump(counts, (case, f"{name}|rows_inside_the_bound" if difference <= bound else f"{name}|rows_outside_the_bound"))


def tally_w_gap_sign(counts, case, row):
    """Adds one row to the counts of the stored `w_gap` of a case: below 0, equal to 0, above 0, not a number. Changes the dictionary it is given (a local one of the calling function)."""
    stored = number_or_none(row.get("w_gap"))
    bump(counts, (case, "rows_with_stored_w_gap_" + ("that_is_not_a_number" if stored is None else "below_0" if stored < 0.0 else "equal_to_0" if stored == 0.0 else "above_0")))


def anchor_class(prices, entity_id, month):
    """Compares the anchor of one row of entries with the `adj_close` of the same company's row of the calendar month before. Pure function.

    Returns (class, relative difference or None). The classes: `anchor_equals_the_adj_close_of_the_month_before` (both numbers, absolute difference at most 0.0000005); `anchor_differs_from_the_adj_close_of_the_month_before`; `month_before_has_a_row_and_the_anchor_is_empty`; `month_before_has_a_row_and_the_anchor_or_its_adj_close_is_not_a_number`; `no_row_for_the_month_before|anchor_empty`; `no_row_for_the_month_before|anchor_not_empty`; `month_is_not_of_the_form_YYYY-MM`.
    """
    if not is_month(month):
        return "month_is_not_of_the_form_YYYY-MM", None
    anchor, anchor_empty = prices[(entity_id, month)][3], prices[(entity_id, month)][4]
    before = prices.get((entity_id, previous_month(month)))
    if before is None:
        return "no_row_for_the_month_before|" + ("anchor_empty" if anchor_empty else "anchor_not_empty"), None
    if anchor_empty:
        return "month_before_has_a_row_and_the_anchor_is_empty", None
    if anchor is None or before[2] is None:
        return "month_before_has_a_row_and_the_anchor_or_its_adj_close_is_not_a_number", None
    difference = abs(anchor - before[2])
    return ("anchor_equals_the_adj_close_of_the_month_before" if difference <= 0.0000005 + 1e-12 else "anchor_differs_from_the_adj_close_of_the_month_before"), (difference / abs(before[2]) if before[2] != 0.0 else None)


ANCHOR_CLASSES = (
    "anchor_equals_the_adj_close_of_the_month_before", "anchor_differs_from_the_adj_close_of_the_month_before", "month_before_has_a_row_and_the_anchor_is_empty",
    "month_before_has_a_row_and_the_anchor_or_its_adj_close_is_not_a_number", "no_row_for_the_month_before|anchor_empty", "no_row_for_the_month_before|anchor_not_empty", "month_is_not_of_the_form_YYYY-MM",
)


def compute_anchor_check_of_entries(prices):
    """The classes of `anchor_class` over all rows of entries, together and per jurisdiction, with the largest relative difference of the rows that were compared. Pure function. Returns (counts keyed by (case, class), largest keyed by case)."""
    counts, largest, jurisdictions = {}, {}, set()
    for (entity_id, month), row in prices.items():
        name, difference = anchor_class(prices, entity_id, month)
        for case in ("entries|all_rows", f"entries|jurisdiction={bounded_label(jurisdictions, row[5])}"):
            bump(counts, (case, name))
            if difference is not None:
                largest[case] = larger_of(largest.get(case), difference)
    return counts, largest


def collect_w_gap_by_company_month(rows, max_rows):
    """Reads tier1 into the dictionary (entity_id, month) -> stored text of `w_gap`, for the check of `lag1_w_gap`. One entry per row, at most `max_rows`. Pure function (it reads the iterable once)."""
    w_gaps = {}
    for row in rows:
        if len(w_gaps) >= max_rows:
            raise MemoryError("tier1 has more rows than --max-table-rows")
        w_gaps[(row.get("entity_id") or "", text_of_field(row, "month"))] = text_of_field(row, "w_gap")
    return w_gaps


def period_label(month, cutoffs):
    """Says in which stretch of months a month lies, for the sorted cutoff months: at or before the first, between two of them, or after the last. Pure function."""
    if not is_month(month):
        return "month_is_not_of_the_form_YYYY-MM"
    if month <= cutoffs[0]:
        return f"month_at_or_before_{cutoffs[0]}"
    for earlier, later in zip(cutoffs, cutoffs[1:]):
        if month <= later:
            return f"month_from_{add_months(earlier, 1)}_to_{later}"
    return f"month_after_{cutoffs[-1]}"


def compute_tier1_targets(rows, prices, w_gap_by_key, cutoffs, calendar_by_month):
    """Counts tier1 for probe 4. Pure function (it reads the iterable `rows` once). Returns (counts keyed by (case, quantity), largest absolute differences keyed by (case, target)).

    Cases `tier1|all` and `tier1|jurisdiction=<J>` (the jurisdiction of the tier-1 row), for the rows with `target_status` = `observed_full_month`: the rows; the rows whose row of entries of the same company and month is missing; the rows not recomputed because a price of that row of entries is missing or not above 0; the rows recomputed; per target the rows inside and outside the bound of `recompute_targets` and those whose stored value is no number; the sign of the stored `w_gap`; and the class of `anchor_class` of the joined row of entries.
    Case `tier1|all`, all rows: the rows per `target_status`; per status other than observed, the rows that hold a non-empty `y_high`, `y_low`, `m_direction` or `w_gap`; the rows per value of each role column (`cutoff_<year>_role` for every cutoff, `closed_until_precovid_selection`), also split by `period_label`.
    Case `tier1|lag1_w_gap`, all rows: with a non-empty `lag1_w_gap`, whether it equals the stored `w_gap` of the same company's tier-1 row of the calendar month before (equal as numbers within 1e-9; different; that row is missing; that row has an empty `w_gap`, which is the case when it is not observed); with an empty `lag1_w_gap`, whether that row has a stored `w_gap`.
    Case `tier1|calendar` (only when `calendar_by_month` is given): the rows whose three role columns equal those of the calendar's row of the month, those that differ in at least one, and those whose month is not in the calendar.
    """
    counts, largest = {}, {}
    role_columns = [f"cutoff_{cutoff[:4]}_role" for cutoff in cutoffs] + ["closed_until_precovid_selection"]
    distinct_role_values, statuses, jurisdictions = set(), {OBSERVED}, set()
    for quantity in ("rows_with_a_non_empty_lag1_w_gap", "rows_with_a_non_empty_lag1_w_gap|equal_to_the_stored_w_gap_of_the_month_before", "rows_with_a_non_empty_lag1_w_gap|different_from_the_stored_w_gap_of_the_month_before", "rows_with_a_non_empty_lag1_w_gap|the_row_of_the_month_before_is_missing", "rows_with_a_non_empty_lag1_w_gap|the_row_of_the_month_before_has_an_empty_w_gap", "rows_with_an_empty_lag1_w_gap|the_row_of_the_month_before_has_a_stored_w_gap", "rows_with_an_empty_lag1_w_gap|the_row_of_the_month_before_is_missing_or_has_an_empty_w_gap"):
        counts[("tier1|lag1_w_gap", quantity)] = 0
    if calendar_by_month is not None:
        for quantity in ("rows_whose_role_columns_equal_those_of_the_calendar", "rows_with_a_role_column_that_differs_from_the_calendar", "rows_whose_month_is_not_in_the_calendar"):
            counts[("tier1|calendar", quantity)] = 0
    for row in rows:
        entity_id, month, status = row.get("entity_id") or "", text_of_field(row, "month"), bounded_label(statuses, row.get("target_status"))
        all_case = "tier1|all"
        bump(counts, (all_case, f"rows_with_target_status={status}"))
        if status == OBSERVED:
            for case in (all_case, f"tier1|jurisdiction={bounded_label(jurisdictions, row.get('jurisdiction_exchange'))}"):
                bump(counts, (case, "rows_with_target_status_observed_full_month"))
                tally_w_gap_sign(counts, case, row)
                of_entries = prices.get((entity_id, month))
                if of_entries is None:
                    bump(counts, (case, "rows_whose_row_of_entries_is_missing"))
                    continue
                bump(counts, (case, "anchor_of_the_joined_row_of_entries|" + anchor_class(prices, entity_id, month)[0]))
                recomputed = recompute_targets(of_entries[0], of_entries[1], of_entries[3])
                if recomputed is None:
                    bump(counts, (case, "rows_not_recomputed_because_a_price_of_the_row_of_entries_is_missing_or_not_above_0"))
                    continue
                bump(counts, (case, "rows_recomputed"))
                tally_targets(counts, largest, case, row, recomputed)
        else:
            bump(counts, (all_case, f"rows_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status={status}"), int(any(text_of_field(row, column) for column in TARGET_COLUMNS)))
        for column in role_columns:
            value = label_of(row.get(column))
            if (column, value) not in distinct_role_values and len(distinct_role_values) >= MAX_DISTINCT_VALUES:
                value = OTHER_VALUES
            distinct_role_values.add((column, value))
            bump(counts, (all_case, f"rows_with_{column}={value}"))
            bump(counts, (all_case, f"rows_with_{column}={value}|{period_label(month, cutoffs)}"))
        lag_case, lag_text = "tier1|lag1_w_gap", text_of_field(row, "lag1_w_gap")
        before_text = w_gap_by_key.get((entity_id, previous_month(month))) if is_month(month) else None
        if lag_text == "":
            bump(counts, (lag_case, "rows_with_an_empty_lag1_w_gap|" + ("the_row_of_the_month_before_has_a_stored_w_gap" if before_text else "the_row_of_the_month_before_is_missing_or_has_an_empty_w_gap")))
        else:
            bump(counts, (lag_case, "rows_with_a_non_empty_lag1_w_gap"))
            lag, before = number_or_none(lag_text), number_or_none(before_text) if before_text else None
            if before_text is None:
                bump(counts, (lag_case, "rows_with_a_non_empty_lag1_w_gap|the_row_of_the_month_before_is_missing"))
            elif before_text == "":
                bump(counts, (lag_case, "rows_with_a_non_empty_lag1_w_gap|the_row_of_the_month_before_has_an_empty_w_gap"))
            elif lag is not None and before is not None and abs(lag - before) <= 1e-9:
                bump(counts, (lag_case, "rows_with_a_non_empty_lag1_w_gap|equal_to_the_stored_w_gap_of_the_month_before"))
            else:
                bump(counts, (lag_case, "rows_with_a_non_empty_lag1_w_gap|different_from_the_stored_w_gap_of_the_month_before"))
        if calendar_by_month is not None:
            of_calendar = calendar_by_month.get(month)
            if of_calendar is None:
                bump(counts, ("tier1|calendar", "rows_whose_month_is_not_in_the_calendar"))
            elif all(text_of_field(row, column) == of_calendar.get(column, "") for column in role_columns):
                bump(counts, ("tier1|calendar", "rows_whose_role_columns_equal_those_of_the_calendar"))
            else:
                bump(counts, ("tier1|calendar", "rows_with_a_role_column_that_differs_from_the_calendar"))
    return counts, largest


def pair_role(buy_month, sell_month, horizon, cutoff):
    """The role of a pair of a buy month and a sell month at one cutoff, by the rule of the brief. Pure function.

    `h60_unavailable_2022_cutoff` if the cutoff is `2022-12` and the horizon is 60; else `in_cutoff_train_pair` if the sell month is at or before the cutoff; else `post_cutoff_future_pair` if the buy month is after the cutoff; else `crossing_boundary_excluded`.
    """
    if cutoff == H60_UNAVAILABLE_CUTOFF and horizon == H60_UNAVAILABLE_HORIZON:
        return "h60_unavailable_2022_cutoff"
    if sell_month <= cutoff:
        return "in_cutoff_train_pair"
    if buy_month > cutoff:
        return "post_cutoff_future_pair"
    return "crossing_boundary_excluded"


def compute_tier2_targets(rows, prices, cutoffs, horizons):
    """Counts tier2 for probe 4. Pure function (it reads the iterable `rows` once). Returns (counts keyed by (case, quantity), largest absolute differences keyed by (case, target)).

    Cases `tier2|horizon=<H>|all` and `tier2|horizon=<H>|jurisdiction=<J>`, for the rows with `target_status` = `observed_full_month`: as in tier1, with the anchor = `adj_close` of the row of entries of the buy month and the highest and lowest price = `adj_high` and `adj_low` of the row of entries of the sell month; a missing row of entries is counted apart for the buy month and for the sell month.
    Case `tier2|horizon=<H>|all`, all rows of the horizon: the rows per `target_status`, and per status other than observed the rows that hold a non-empty target. A horizon that is not in `horizons` is put under `horizon=<its text>` as well, up to the bound on distinct values.
    Case `tier2|all_rows`: the rows whose `sell_month` is `buy_month` plus `horizon_months` calendar months, those where it is not, and those where a month or the horizon is not readable.
    Case `tier2|cutoff=<C>`: the rows whose stored `cutoff_<year>_pair_role` equals `pair_role`, those that differ (also by stored and recomputed value), those not recomputed, and the rows per stored value.
    """
    counts, largest, horizon_labels = {}, {}, {str(horizon) for horizon in horizons}
    statuses, jurisdictions, stored_roles = {OBSERVED}, set(), set()
    for quantity in ("rows_whose_sell_month_is_buy_month_plus_horizon_months", "rows_whose_sell_month_is_not_buy_month_plus_horizon_months", "rows_whose_buy_month_sell_month_or_horizon_months_is_not_readable"):
        counts[("tier2|all_rows", quantity)] = 0
    for cutoff in cutoffs:
        for quantity in ("rows_whose_stored_role_equals_the_recomputed_role", "rows_whose_stored_role_differs_from_the_recomputed_role", "rows_whose_role_was_not_recomputed"):
            counts[(f"tier2|cutoff={cutoff}", quantity)] = 0
    for row in rows:
        entity_id, buy_month, sell_month = row.get("entity_id") or "", text_of_field(row, "buy_month"), text_of_field(row, "sell_month")
        horizon_text, status = text_of_field(row, "horizon_months"), bounded_label(statuses, row.get("target_status"))
        horizon_label = bounded_label(horizon_labels, horizon_text, MAX_DISTINCT_VALUES + len(horizons))
        all_case = f"tier2|horizon={horizon_label}|all"
        bump(counts, (all_case, f"rows_with_target_status={status}"))
        if status == OBSERVED:
            for case in (all_case, f"tier2|horizon={horizon_label}|jurisdiction={bounded_label(jurisdictions, row.get('jurisdiction_exchange'))}"):
                bump(counts, (case, "rows_with_target_status_observed_full_month"))
                tally_w_gap_sign(counts, case, row)
                of_buy, of_sell = prices.get((entity_id, buy_month)), prices.get((entity_id, sell_month))
                if of_buy is None or of_sell is None:
                    if of_buy is None:
                        bump(counts, (case, "rows_whose_row_of_entries_of_the_buy_month_is_missing"))
                    if of_sell is None:
                        bump(counts, (case, "rows_whose_row_of_entries_of_the_sell_month_is_missing"))
                    continue
                recomputed = recompute_targets(of_sell[0], of_sell[1], of_buy[2])
                if recomputed is None:
                    bump(counts, (case, "rows_not_recomputed_because_a_price_of_the_rows_of_entries_is_missing_or_not_above_0"))
                    continue
                bump(counts, (case, "rows_recomputed"))
                tally_targets(counts, largest, case, row, recomputed)
        else:
            bump(counts, (all_case, f"rows_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status={status}"), int(any(text_of_field(row, column) for column in TARGET_COLUMNS)))
        readable = is_month(buy_month) and is_month(sell_month) and horizon_text.isdigit()
        if not readable:
            bump(counts, ("tier2|all_rows", "rows_whose_buy_month_sell_month_or_horizon_months_is_not_readable"))
        else:
            bump(counts, ("tier2|all_rows", "rows_whose_sell_month_is_buy_month_plus_horizon_months" if add_months(buy_month, int(horizon_text)) == sell_month else "rows_whose_sell_month_is_not_buy_month_plus_horizon_months"))
        for cutoff in cutoffs:
            case = f"tier2|cutoff={cutoff}"
            stored_role = bounded_label(stored_roles, row.get(f"cutoff_{cutoff[:4]}_pair_role"))
            bump(counts, (case, f"rows_with_stored_role={stored_role}"))
            if not readable:
                bump(counts, (case, "rows_whose_role_was_not_recomputed"))
                continue
            recomputed_role = pair_role(buy_month, sell_month, int(horizon_text), cutoff)
            if stored_role == recomputed_role:
                bump(counts, (case, "rows_whose_stored_role_equals_the_recomputed_role"))
            else:
                bump(counts, (case, "rows_whose_stored_role_differs_from_the_recomputed_role"))
                bump(counts, (case, f"rows_that_differ|stored={stored_role}|recomputed={recomputed_role}"))
    return counts, largest


def lines_of_target_counts(counts, largest, fixed_quantities, probe="targets"):
    """Turns counts keyed by (case, quantity) into output lines: the cases in sorted order; within a case first the quantities of `fixed_quantities` that apply (0 when never counted, for the cases that hold observed rows), then the largest absolute difference per target, then the other quantities in sorted order. Pure function."""
    lines = []
    for case in sorted({case for case, _quantity in counts}):
        of_case = {quantity: value for (its_case, quantity), value in counts.items() if its_case == case}
        if "rows_with_target_status_observed_full_month" in of_case:
            for quantity in fixed_quantities:
                lines.append((probe, case, quantity, of_case.pop(quantity, 0)))
            for name in TARGET_COLUMNS:
                lines.append((probe, case, f"{name}|largest_absolute_difference", scientific(largest.get((case, name)))))
        for quantity in sorted(of_case):
            lines.append((probe, case, quantity, of_case[quantity]))
    return lines


def fixed_target_quantities(missing_row_quantities, not_recomputed_quantity):
    """The quantities that are printed for every case with observed rows, also when their count is 0. Pure function."""
    return ("rows_with_target_status_observed_full_month",) + tuple(missing_row_quantities) + (not_recomputed_quantity, "rows_recomputed") + tuple(
        f"{name}|{kind}" for name in TARGET_COLUMNS for kind in ("rows_inside_the_bound", "rows_outside_the_bound", "rows_whose_stored_value_is_not_a_number")
    ) + ("rows_with_stored_w_gap_below_0", "rows_with_stored_w_gap_equal_to_0", "rows_with_stored_w_gap_above_0", "rows_with_stored_w_gap_that_is_not_a_number")


def lines_of_anchor_check(counts, largest, probe="targets"):
    """Turns the result of `compute_anchor_check_of_entries` into output lines; every class is printed, 0 when never counted. Pure function."""
    lines = []
    for case in sorted({case for case, _name in counts}):
        for name in ANCHOR_CLASSES:
            lines.append((probe, case, name, counts.get((case, name), 0)))
        lines.append((probe, case, "largest_relative_difference_between_the_anchor_and_the_adj_close_of_the_month_before", scientific(largest.get(case))))
    return lines


def probe_targets(args):
    """Probe 4. Reads entries (four prices per row), streams tier1 twice (once for the stored `w_gap` per company and month, once for the counts) and tier2 once, and reads the calendar when it is given. Yields output lines (counts and largest differences)."""
    probe = "targets"
    lacking = lacking_lines(probe, "", args, [("entries", "table", ("entity_id", "jurisdiction_exchange", "month", "adj_high", "adj_low", "adj_close", "adj_anchor_prior_close")), ("cutoffs", "value", ()), ("horizons", "value", ())])
    if lacking:
        yield from lacking
        return
    cutoffs, horizons = parse_month_list(args.cutoffs), parse_horizon_list(args.horizons)
    prices = collect_entries_prices(iter_tsv_rows(args.entries), args.max_table_rows)
    yield from lines_of_anchor_check(*compute_anchor_check_of_entries(prices))
    role_columns = tuple(f"cutoff_{cutoff[:4]}_role" for cutoff in cutoffs) + ("closed_until_precovid_selection",)
    lacking = lacking_lines(probe, "tier1", args, [("tier1", "table", ("entity_id", "jurisdiction_exchange", "month", "target_status", "lag1_w_gap") + TARGET_COLUMNS + role_columns)])
    if lacking:
        yield from lacking
    else:
        calendar_by_month = None
        lacking = lacking_lines(probe, "tier1|calendar", args, [("calendar", "table", ("month",) + role_columns)])
        if lacking:
            yield from lacking
        else:
            calendar_by_month = {row["month"]: row for row in read_table_columns(args.calendar, ("month",) + role_columns, args.max_table_rows)}
        w_gap_by_key = collect_w_gap_by_company_month(iter_tsv_rows(args.tier1), args.max_table_rows)
        counts, largest = compute_tier1_targets(iter_tsv_rows(args.tier1), prices, w_gap_by_key, cutoffs, calendar_by_month)
        del w_gap_by_key
        yield from lines_of_target_counts(counts, largest, fixed_target_quantities(("rows_whose_row_of_entries_is_missing",), "rows_not_recomputed_because_a_price_of_the_row_of_entries_is_missing_or_not_above_0"))
    pair_role_columns = tuple(f"cutoff_{cutoff[:4]}_pair_role" for cutoff in cutoffs)
    lacking = lacking_lines(probe, "tier2", args, [("tier2", "table", ("entity_id", "jurisdiction_exchange", "buy_month", "horizon_months", "sell_month", "target_status") + TARGET_COLUMNS + pair_role_columns)])
    if lacking:
        yield from lacking
        return
    counts, largest = compute_tier2_targets(iter_tsv_rows(args.tier2), prices, cutoffs, horizons)
    yield from lines_of_target_counts(counts, largest, fixed_target_quantities(("rows_whose_row_of_entries_of_the_buy_month_is_missing", "rows_whose_row_of_entries_of_the_sell_month_is_missing"), "rows_not_recomputed_because_a_price_of_the_rows_of_entries_is_missing_or_not_above_0"))


# ----------------------------------------------------------------------------------------------------------------------
# Probe 5: input-timing
# ----------------------------------------------------------------------------------------------------------------------

def compute_tier2_input_timing(rows):
    """Counts tier2 for probe 5. Pure function (it reads the iterable once). Returns a dictionary kind (`macro`, `fund`) -> counts.

    Per kind, with the column `<kind>_input_period_end`: the rows with a non-empty value; of those, the rows where it is later than `buy_month`; the rows where one of the two is no month; and the smallest and the largest number of calendar months from the period end to the buy month (buy month minus period end; negative when the period end is later).
    """
    result = {kind: {"non_empty": 0, "later": 0, "not_readable": 0, "smallest": None, "largest": None} for kind in ("macro", "fund")}
    for row in rows:
        buy_month = text_of_field(row, "buy_month")
        for kind, of_kind in result.items():
            period_end = text_of_field(row, f"{kind}_input_period_end")
            if period_end == "":
                continue
            of_kind["non_empty"] += 1
            if not is_month(period_end) or not is_month(buy_month):
                of_kind["not_readable"] += 1
                continue
            of_kind["later"] += int(period_end > buy_month)
            months = month_index(buy_month) - month_index(period_end)
            of_kind["smallest"] = months if of_kind["smallest"] is None or months < of_kind["smallest"] else of_kind["smallest"]
            of_kind["largest"] = months if of_kind["largest"] is None or months > of_kind["largest"] else of_kind["largest"]
    return result


def compute_tier1_input_timing(rows, cutoffs):
    """Counts tier1 for probe 5. Pure function (it reads the iterable once). Returns a dictionary (kind, cutoff) -> counts and a dictionary kind -> counts.

    Per kind (`macro`, `fund`) and cutoff C, with the period end `<kind>_input_period_end` and the mask column `<kind>_tier1_masked_<year of C>`: among the rows with month at or before C and a non-empty period end, the four counts of (period end later than C: yes or no) × (mask column equals `period_ends_after_cutoff`: yes or no); the rows with month after C whose mask column is not `no`; and the rows per value of the mask column.
    Per kind: the rows with a non-empty period end, and those whose period end is later than the row's own month.
    """
    per_cutoff = {(kind, cutoff): {"later_yes|mask_yes": 0, "later_yes|mask_no": 0, "later_no|mask_yes": 0, "later_no|mask_no": 0, "after_cutoff_mask_not_no": 0, "after_cutoff": 0, "mask_values": {}} for kind in ("macro", "fund") for cutoff in cutoffs}
    per_kind = {kind: {"non_empty": 0, "later_than_month": 0} for kind in ("macro", "fund")}
    for row in rows:
        month = text_of_field(row, "month")
        for kind in ("macro", "fund"):
            period_end = text_of_field(row, f"{kind}_input_period_end")
            per_kind[kind]["non_empty"] += int(period_end != "")
            per_kind[kind]["later_than_month"] += int(period_end != "" and period_end > month)
            for cutoff in cutoffs:
                of_cutoff, mask = per_cutoff[(kind, cutoff)], text_of_field(row, f"{kind}_tier1_masked_{cutoff[:4]}")
                bump_value(of_cutoff["mask_values"], mask)
                if month > cutoff:
                    of_cutoff["after_cutoff"] += 1
                    of_cutoff["after_cutoff_mask_not_no"] += int(mask != "no")
                elif period_end != "":
                    of_cutoff[("later_yes" if period_end > cutoff else "later_no") + ("|mask_yes" if mask == MASK_VALUE else "|mask_no")] += 1
    return per_cutoff, per_kind


def lines_of_input_timing_tier2(result, probe="input-timing"):
    """Output lines of the tier-2 part of probe 5. Pure function."""
    lines = []
    for kind, of_kind in result.items():
        case, column = f"tier2|{kind}", f"{kind}_input_period_end"
        lines.append((probe, case, f"rows_with_a_non_empty_{column}", of_kind["non_empty"]))
        lines.append((probe, case, f"rows_whose_{column}_is_later_than_buy_month", of_kind["later"]))
        lines.append((probe, case, f"rows_with_a_non_empty_{column}_in_which_it_or_buy_month_is_not_of_the_form_YYYY-MM", of_kind["not_readable"]))
        lines.append((probe, case, f"smallest_number_of_months_from_{column}_to_buy_month", "none" if of_kind["smallest"] is None else of_kind["smallest"]))
        lines.append((probe, case, f"largest_number_of_months_from_{column}_to_buy_month", "none" if of_kind["largest"] is None else of_kind["largest"]))
    return lines


def lines_of_input_timing_tier1(per_cutoff, per_kind, probe="input-timing"):
    """Output lines of the tier-1 part of probe 5. Pure function."""
    lines = []
    for kind, of_kind in per_kind.items():
        case, column = f"tier1|{kind}", f"{kind}_input_period_end"
        lines.append((probe, case, f"rows_with_a_non_empty_{column}", of_kind["non_empty"]))
        lines.append((probe, case, f"rows_whose_{column}_is_later_than_month", of_kind["later_than_month"]))
    for (kind, cutoff), of_cutoff in per_cutoff.items():
        case, column, mask_column = f"tier1|{kind}|cutoff={cutoff}", f"{kind}_input_period_end", f"{kind}_tier1_masked_{cutoff[:4]}"
        for later in ("yes", "no"):
            for mask in ("yes", "no"):
                lines.append((probe, case, f"rows_with_month_at_or_before_the_cutoff_and_a_non_empty_{column}|period_end_later_than_the_cutoff={later}|{mask_column}_equals_{MASK_VALUE}={mask}", of_cutoff[f"later_{later}|mask_{mask}"]))
        lines.append((probe, case, "rows_with_month_after_the_cutoff", of_cutoff["after_cutoff"]))
        lines.append((probe, case, f"rows_with_month_after_the_cutoff_whose_{mask_column}_is_not_no", of_cutoff["after_cutoff_mask_not_no"]))
        for value in sorted(of_cutoff["mask_values"]):
            lines.append((probe, case, f"rows_with_{mask_column}={value}", of_cutoff["mask_values"][value]))
    return lines


def probe_input_timing(args):
    """Probe 5. Streams tier2 once and tier1 once. Yields output lines (counts and numbers of months)."""
    probe = "input-timing"
    lacking = lacking_lines(probe, "tier2", args, [("tier2", "table", ("buy_month", "macro_input_period_end", "fund_input_period_end"))])
    if lacking:
        yield from lacking
    else:
        yield from lines_of_input_timing_tier2(compute_tier2_input_timing(iter_tsv_rows(args.tier2)))
    lacking = lacking_lines(probe, "tier1", args, [("cutoffs", "value", ())])
    if lacking:
        yield from lacking
        return
    cutoffs = parse_month_list(args.cutoffs)
    mask_columns = tuple(f"{kind}_tier1_masked_{cutoff[:4]}" for kind in ("macro", "fund") for cutoff in cutoffs)
    lacking = lacking_lines(probe, "tier1", args, [("tier1", "table", ("month", "macro_input_period_end", "fund_input_period_end") + mask_columns)])
    if lacking:
        yield from lacking
        return
    yield from lines_of_input_timing_tier1(*compute_tier1_input_timing(iter_tsv_rows(args.tier1), cutoffs))


# ----------------------------------------------------------------------------------------------------------------------
# Probe 6: flags
# ----------------------------------------------------------------------------------------------------------------------

def compute_flags_of_entries(rows, cutoffs, max_entities):
    """Counts entries for probe 6. Pure function (it reads the iterable once). Returns a dictionary; `lines_of_flags` turns it into output lines.

    - The Taiwan flag of October 2008: rows with jurisdiction `TW` and month `2008-10`; rows with `twse_oct2008_down_limit_3_5pct` = `yes`; rows that are `TW` and `2008-10` without the flag; rows with the flag that are not `TW` and `2008-10`.
    - `asc842_active_in_month`: rows per value and jurisdiction; rows with a non-empty `asc842_adopted_fy` in which "year of the month ≥ adopted year" disagrees with `asc842_active_in_month` = `yes` (and the rows in which the adopted year or the month is not readable).
    - Companies of the United States (distinct `entity_id` of rows with jurisdiction `US`): with an adoption year, without one, with more than one distinct value of `asc842_adopted_fy`; the number of companies per adoption year.
    - Per cutoff year: distinct companies of the United States per value of `filer_status_<year>_hist`; distinct companies (all jurisdictions) with `filer_status_diff_vs_2026_<year>` = `yes`.
    - Rows per `entry_hl_status` and jurisdiction; rows with `intra_month_split_hl_contaminated` = `yes`; rows and distinct companies in all and per jurisdiction (for the comparison with the summary file).
    The sets of distinct companies hold at most `max_entities` values each.
    """
    years = [cutoff[:4] for cutoff in cutoffs]
    result = {
        "rows": 0, "tw_2008_10": 0, "flag_yes": 0, "tw_2008_10_without_flag": 0, "flag_outside_tw_2008_10": 0, "asc842_active": {}, "asc842_disagree": 0, "asc842_not_readable": 0, "asc842_non_empty": 0,
        "us_adoption_values": {}, "filer_status": {year: {} for year in years}, "filer_diff_yes": {year: set() for year in years}, "entry_hl_status": {}, "contaminated_yes": 0, "ids_per_jurisdiction": {}, "ids": set(),
    }
    for row in rows:
        result["rows"] += 1
        entity_id, jurisdiction, month = row.get("entity_id") or "", row.get("jurisdiction_exchange") or "", text_of_field(row, "month")
        if entity_id not in result["ids"]:
            if len(result["ids"]) >= max_entities:
                raise MemoryError("more distinct entity_id than --max-table-rows")
            result["ids"].add(entity_id)
        jurisdiction_label = label_of(jurisdiction)
        if jurisdiction_label not in result["ids_per_jurisdiction"] and len(result["ids_per_jurisdiction"]) >= MAX_DISTINCT_VALUES:
            jurisdiction_label = OTHER_VALUES
        result["ids_per_jurisdiction"].setdefault(jurisdiction_label, set()).add(entity_id)
        is_tw_month, flag = jurisdiction == "TW" and month == "2008-10", row.get("twse_oct2008_down_limit_3_5pct") == "yes"
        result["tw_2008_10"] += int(is_tw_month)
        result["flag_yes"] += int(flag)
        result["tw_2008_10_without_flag"] += int(is_tw_month and not flag)
        result["flag_outside_tw_2008_10"] += int(flag and not is_tw_month)
        active, adopted = text_of_field(row, "asc842_active_in_month"), text_of_field(row, "asc842_adopted_fy")
        bump_value(result["asc842_active"], f"{label_of(active)}|jurisdiction={jurisdiction_label}", 4 * MAX_DISTINCT_VALUES)
        if adopted != "":
            result["asc842_non_empty"] += 1
            if not adopted.isdigit() or not is_month(month):
                result["asc842_not_readable"] += 1
            elif (int(month[:4]) >= int(adopted)) != (active == "yes"):
                result["asc842_disagree"] += 1
        if jurisdiction == "US":
            result["us_adoption_values"].setdefault(entity_id, set()).add(adopted)
            for year in years:
                result["filer_status"][year].setdefault(label_of(row.get(f"filer_status_{year}_hist")), set()).add(entity_id)
        for year in years:
            if row.get(f"filer_status_diff_vs_2026_{year}") == "yes":
                result["filer_diff_yes"][year].add(entity_id)
        bump_value(result["entry_hl_status"], f"{label_of(row.get('entry_hl_status'))}|jurisdiction={jurisdiction_label}", 4 * MAX_DISTINCT_VALUES)
        result["contaminated_yes"] += int(row.get("intra_month_split_hl_contaminated") == "yes")
    return result


def count_rows_per_target_status(rows):
    """Returns (number of rows, rows per value of `target_status`) of a table. Pure function (it reads the iterable once)."""
    total, per_status = 0, {}
    for row in rows:
        total += 1
        bump_value(per_status, row.get("target_status"))
    return total, per_status


def lines_of_flags(result, cutoffs, probe="flags"):
    """Output lines of the part of probe 6 that is counted in entries. Pure function."""
    case = "entries|twse_oct2008_down_limit_3_5pct"
    lines = [
        (probe, case, "rows_with_jurisdiction_TW_and_month_2008-10", result["tw_2008_10"]),
        (probe, case, "rows_with_the_flag_yes", result["flag_yes"]),
        (probe, case, "rows_with_jurisdiction_TW_and_month_2008-10_without_the_flag_yes", result["tw_2008_10_without_flag"]),
        (probe, case, "rows_with_the_flag_yes_that_are_not_jurisdiction_TW_and_month_2008-10", result["flag_outside_tw_2008_10"]),
    ]
    case = "entries|asc842"
    for value in sorted(result["asc842_active"]):
        lines.append((probe, case, f"rows_with_asc842_active_in_month={value}", result["asc842_active"][value]))
    lines.append((probe, case, "rows_with_a_non_empty_asc842_adopted_fy", result["asc842_non_empty"]))
    lines.append((probe, case, "rows_with_a_non_empty_asc842_adopted_fy_in_which_year_of_the_month_at_or_after_the_adopted_year_disagrees_with_asc842_active_in_month_yes", result["asc842_disagree"]))
    lines.append((probe, case, "rows_with_a_non_empty_asc842_adopted_fy_in_which_it_or_the_month_is_not_readable", result["asc842_not_readable"]))
    values = result["us_adoption_values"]
    lines.append((probe, case, "distinct_US_companies", len(values)))
    lines.append((probe, case, "distinct_US_companies_with_an_adoption_year", sum(1 for adopted in values.values() if adopted - {""})))
    lines.append((probe, case, "distinct_US_companies_without_an_adoption_year", sum(1 for adopted in values.values() if not adopted - {""})))
    lines.append((probe, case, "distinct_US_companies_with_more_than_one_distinct_value_of_asc842_adopted_fy", sum(1 for adopted in values.values() if len(adopted) > 1)))
    per_year = {}
    for adopted in values.values():
        for year in adopted - {""}:
            bump_value(per_year, year)
    for year in sorted(per_year):
        lines.append((probe, case, f"distinct_US_companies_with_asc842_adopted_fy={year}", per_year[year]))
    for cutoff in cutoffs:
        year = cutoff[:4]
        case = f"entries|filer_status|cutoff={cutoff}"
        for value in sorted(result["filer_status"][year]):
            lines.append((probe, case, f"distinct_US_companies_with_filer_status_{year}_hist={value}", len(result["filer_status"][year][value])))
        lines.append((probe, case, f"distinct_companies_with_filer_status_diff_vs_2026_{year}=yes", len(result["filer_diff_yes"][year])))
    case = "entries|entry_hl_status"
    for value in sorted(result["entry_hl_status"]):
        lines.append((probe, case, f"rows_with_entry_hl_status={value}", result["entry_hl_status"][value]))
    return lines


def lines_of_summary_comparison(summary, counted, counted_statuses, probe="flags"):
    """Compares numbers of the summary file with numbers counted in the tables. Pure function.

    `counted`: key of the summary -> number counted, or None when the table was not read. `counted_statuses`: `tier1_by_target_status` and `tier2_by_target_status` -> {status: rows counted}, or None when the table was not read. For every key three lines: the summary's number (`key absent` when the summary lacks it), the number counted, and whether they are equal. A status that occurs in the table and not in the summary is listed too.
    """
    lines = []

    def three_lines(case, in_summary, in_tables):
        lines.append((probe, case, "number_in_the_summary_file", KEY_ABSENT if in_summary is None else in_summary))
        lines.append((probe, case, "number_counted_in_the_tables", "table not read" if in_tables is None else in_tables))
        lines.append((probe, case, "equal", in_summary is not None and in_tables is not None and not isinstance(in_summary, bool) and in_summary == in_tables))

    for key, in_tables in counted.items():
        three_lines(f"summary|{key}", summary.get(key), in_tables)
    for key, per_status in counted_statuses.items():
        of_summary = summary.get(key) if isinstance(summary.get(key), dict) else {}
        for status in sorted(set(of_summary) | set(per_status or {})):
            three_lines(f"summary|{key}|{label_of(status)}", of_summary.get(status), None if per_status is None else per_status.get(status, 0))
    return lines


def probe_flags(args):
    """Probe 6. Streams entries, tier1 and tier2 once each and reads the summary file. Yields output lines (counts, years and yes/no).

    What is counted in the tables for each key of the summary: `entries_monthly_total`, the data rows of entries; `tier1_rows_total` and `tier2_rows_total`, the data rows of the two tables; `intra_month_split_hl_flagged`, the rows of entries with `intra_month_split_hl_contaminated` = `yes`; `twse_oct2008_flagged_rows`, the rows of entries with `twse_oct2008_down_limit_3_5pct` = `yes`; `train_companies_aligned`, the distinct `entity_id` of entries; `tw_companies_aligned` and `us_companies_aligned`, the distinct `entity_id` of the rows of entries with jurisdiction `TW` and `US`; every key of `tier1_by_target_status` and `tier2_by_target_status`, the rows of the table with that `target_status`.
    """
    probe = "flags"
    counted = {key: None for key in ("entries_monthly_total", "tier1_rows_total", "tier2_rows_total", "intra_month_split_hl_flagged", "twse_oct2008_flagged_rows", "train_companies_aligned", "tw_companies_aligned", "us_companies_aligned")}
    counted_statuses = {"tier1_by_target_status": None, "tier2_by_target_status": None}
    lacking = lacking_lines(probe, "entries", args, [("cutoffs", "value", ())])
    cutoffs = [] if lacking else parse_month_list(args.cutoffs)
    year_columns = tuple(column for cutoff in cutoffs for column in (f"filer_status_{cutoff[:4]}_hist", f"filer_status_diff_vs_2026_{cutoff[:4]}"))
    lacking = lacking or lacking_lines(probe, "entries", args, [("entries", "table", ("entity_id", "jurisdiction_exchange", "month", "twse_oct2008_down_limit_3_5pct", "asc842_adopted_fy", "asc842_active_in_month", "entry_hl_status", "intra_month_split_hl_contaminated") + year_columns)])
    if lacking:
        yield from lacking
    else:
        result = compute_flags_of_entries(iter_tsv_rows(args.entries), cutoffs, args.max_table_rows)
        yield from lines_of_flags(result, cutoffs)
        counted.update({
            "entries_monthly_total": result["rows"], "intra_month_split_hl_flagged": result["contaminated_yes"], "twse_oct2008_flagged_rows": result["flag_yes"],
            "train_companies_aligned": len(result["ids"]), "tw_companies_aligned": len(result["ids_per_jurisdiction"].get("TW", ())), "us_companies_aligned": len(result["ids_per_jurisdiction"].get("US", ())),
        })
    for table in ("tier1", "tier2"):
        lacking = lacking_lines(probe, table, args, [(table, "table", ("target_status",))])
        if lacking:
            yield from lacking
            continue
        counted[f"{table}_rows_total"], counted_statuses[f"{table}_by_target_status"] = count_rows_per_target_status(iter_tsv_rows(getattr(args, table)))
    lacking = lacking_lines(probe, "summary", args, [("summary", "file", ())])
    if lacking:
        yield from lacking
        return
    summary, reason = read_json_file_bounded(args.summary, args.max_file_bytes)
    if not isinstance(summary, dict):
        yield (probe, "summary|not_run", "summary_file", reason or "not_a_json_object")
        return
    yield from lines_of_summary_comparison(summary, counted, counted_statuses)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 7: filer-status
# ----------------------------------------------------------------------------------------------------------------------

def collect_stored_filer_statuses(rows, cutoffs, side_by_entity_id, max_entities):
    """Reads from entries, for every distinct company of the United States, its `sec_cik` and its stored values of `filer_status_<year>_hist` per cutoff. Pure function (it reads the iterable once).

    Returns (companies, counts): `companies` is entity_id -> {"ciks": set, cutoff: set of stored values}, for the companies that are a training-side row of the entity master; the others are counted and left out, so that nothing is looked up for a company of the locked test side. At most `max_entities` companies.
    """
    companies, left_out = {}, set()
    for row in rows:
        if row.get("jurisdiction_exchange") != "US":
            continue
        entity_id = row.get("entity_id") or ""
        if side_by_entity_id.get(entity_id) != TRAIN_SIDE_VALUE:
            if len(left_out) < max_entities:
                left_out.add(entity_id)
            continue
        if entity_id not in companies:
            if len(companies) >= max_entities:
                raise MemoryError("more distinct companies than --max-table-rows")
            companies[entity_id] = {"ciks": set(), **{cutoff: set() for cutoff in cutoffs}}
        companies[entity_id]["ciks"].add(text_of_field(row, "sec_cik"))
        for cutoff in cutoffs:
            companies[entity_id][cutoff].add(text_of_field(row, f"filer_status_{cutoff[:4]}_hist"))
    return companies, {"distinct_US_companies_of_entries_left_out_because_they_are_not_a_training_side_row_of_the_entity_master": len(left_out)}


def single_cik_of(company):
    """Returns (padded CIK, empty reason) of a company of `collect_stored_filer_statuses`, or (None, reason) with the reason `without_a_sec_cik` or `not_all_digits_or_not_one_value`. Pure function."""
    ciks = company["ciks"] - {""}
    if not ciks:
        return None, "without_a_sec_cik"
    if len(ciks) != 1 or not next(iter(ciks)).isdigit():
        return None, "not_all_digits_or_not_one_value"
    return next(iter(ciks)).zfill(10), ""


def filer_status_comparison_class(stored_values, recomputed_status):
    """Puts one company and cutoff into a class. Pure function.

    `stored_values` is the set of the stored values over the company's rows; `recomputed_status` is the status word of the data probes (`domestic`, `foreign`, `mixed_domestic_foreign`, or the empty text when no form of either kind was filed up to the cutoff). The empty text is compared with the stored word `unknown`; the three other words are compared with the same stored words.
    Returns (class, stored word, recomputed word). The classes: `stored_equals_recomputed_both_known`; `both_known_and_differ`; `stored_unknown_and_recomputed_known`; `stored_known_and_recomputed_unknown`; `both_unknown`; `stored_value_is_another_word_or_differs_between_the_rows_of_the_company`.
    """
    recomputed = recomputed_status or UNKNOWN_FILER_STATUS
    if len(stored_values) != 1 or next(iter(stored_values)) not in KNOWN_FILER_STATUSES + (UNKNOWN_FILER_STATUS,):
        return "stored_value_is_another_word_or_differs_between_the_rows_of_the_company", "(another word or several)", recomputed
    stored = next(iter(stored_values))
    stored_known, recomputed_known = stored != UNKNOWN_FILER_STATUS, recomputed != UNKNOWN_FILER_STATUS
    if stored_known and recomputed_known:
        return ("stored_equals_recomputed_both_known" if stored == recomputed else "both_known_and_differ"), stored, recomputed
    if recomputed_known:
        return "stored_unknown_and_recomputed_known", stored, recomputed
    if stored_known:
        return "stored_known_and_recomputed_unknown", stored, recomputed
    return "both_unknown", stored, recomputed


FILER_STATUS_CLASSES = ("stored_equals_recomputed_both_known", "both_known_and_differ", "stored_unknown_and_recomputed_known", "stored_known_and_recomputed_unknown", "both_unknown", "stored_value_is_another_word_or_differs_between_the_rows_of_the_company")


def compute_filer_status_comparison(companies, cutoffs, flags_of_cik):
    """Compares the stored filer status of every company with the status recomputed from the archive. `flags_of_cik(cik padded to 10 digits)` returns None when the archive has no main member for the company, else {kind: {cutoff: (has a domestic form, has a foreign form)}} for the kinds `with_older_members` and `recent_only`; it is the only thing that touches the archive. Returns (general counts, counts keyed by (kind, cutoff, quantity)).

    The rule (that of the probe `filer-status-drift` of the data probes, kind `with_older_members`): a filing counts when the first 7 characters of its filing date are at or before the cutoff month, which is the same as a filing date at or before the last day of the cutoff month; the forms 10-K, 10-Q, 10-K/A, 10-Q/A are domestic and 20-F, 40-F, 6-K, 20-F/A, 40-F/A are foreign (`form_flags_up_to_cutoff`); the status is `domestic` with a domestic and no foreign form, `foreign` with the reverse, `mixed_domestic_foreign` with both, and no status with neither (`status_of_flags`). The filings are those of `filings.recent` of the main member `CIK##########.json` together with those of the older members `CIK##########-submissions-###.json`. The kind `recent_only` reads `filings.recent` alone and is printed beside it.
    A company without a `sec_cik`, with a `sec_cik` that is not all digits, or with several values of `sec_cik` is counted and not looked up.
    """
    general = {"distinct_US_companies_of_entries_on_the_training_side": len(companies), "companies_without_a_sec_cik": 0, "companies_whose_sec_cik_is_not_all_digits_or_not_one_value": 0, "companies_looked_up": 0, "companies_without_a_member_in_the_archive": 0, "companies_compared": 0}
    counts = {}
    for entity_id in sorted(companies):
        company = companies[entity_id]
        cik, reason = single_cik_of(company)
        if cik is None:
            general["companies_without_a_sec_cik" if reason == "without_a_sec_cik" else "companies_whose_sec_cik_is_not_all_digits_or_not_one_value"] += 1
            continue
        general["companies_looked_up"] += 1
        flags = flags_of_cik(cik)
        if flags is None:
            general["companies_without_a_member_in_the_archive"] += 1
            continue
        general["companies_compared"] += 1
        for kind, per_cutoff in flags.items():
            for cutoff in cutoffs:
                name, stored, recomputed = filer_status_comparison_class(company[cutoff], data_probes.status_of_flags(*per_cutoff[cutoff]))
                bump(counts, (kind, cutoff, name))
                bump(counts, (kind, cutoff, f"stored_{stored}|recomputed_{recomputed}"))
    return general, counts


def lines_of_filer_status(general, counts, cutoffs, probe="filer-status"):
    """Output lines of probe 7: the mapping of the status words, the general counts, and per kind and cutoff the six classes (0 when never counted) and the table of stored against recomputed word. Pure function."""
    lines = [(probe, "mapping_of_status_words", f"recomputed_{word}_is_compared_with_the_stored_word", word) for word in KNOWN_FILER_STATUSES]
    lines.append((probe, "mapping_of_status_words", "recomputed_no_status_(no_domestic_and_no_foreign_form_filed_up_to_the_cutoff)_is_compared_with_the_stored_word", UNKNOWN_FILER_STATUS))
    lines.extend((probe, "selection", quantity, value) for quantity, value in general.items())
    for kind in ("with_older_members", "recent_only"):
        for cutoff in cutoffs:
            case = f"{kind}|cutoff={cutoff}"
            for name in FILER_STATUS_CLASSES:
                lines.append((probe, case, "companies|" + name, counts.get((kind, cutoff, name), 0)))
            for key in sorted(key for key in counts if key[0] == kind and key[1] == cutoff and key[2].startswith("stored_") and "|recomputed_" in key[2]):
                lines.append((probe, case, "companies|" + key[2], counts[key]))
    return lines


def probe_filer_status(args):
    """Probe 7. Reads the entity master (two columns), entries (the stored status columns of the rows of the United States) and the zip of filing histories member by member, for the companies of entries only. Yields output lines (counts and status words).

    Largest objects: the directory of the archive that `zipfile` holds (one entry per member); the names of the older members of the companies looked up; one parsed member at a time, of at most `--max-member-bytes` bytes.
    """
    probe = "filer-status"
    lacking = lacking_lines(probe, "", args, [("cutoffs", "value", ())])
    cutoffs = [] if lacking else parse_month_list(args.cutoffs)
    lacking = lacking or lacking_lines(probe, "", args, [("entries", "table", ("entity_id", "jurisdiction_exchange", "sec_cik") + tuple(f"filer_status_{cutoff[:4]}_hist" for cutoff in cutoffs)), ("entity_master", "table", ("entity_id", "side")), ("submissions_zip", "file", ())])
    if lacking:
        yield from lacking
        return
    side_by_entity_id = side_by_entity_id_of(read_master(args, ("entity_id", "side")))
    companies, left_out = collect_stored_filer_statuses(iter_tsv_rows(args.entries), cutoffs, side_by_entity_id, args.max_table_rows)
    del side_by_entity_id
    wanted = {single_cik_of(company)[0] for company in companies.values()} - {None}
    members = {"main_members_read": 0, "main_members_absent": 0, "main_members_larger_than_the_limit": 0, "main_members_not_readable_as_json": 0, "older_members_read": 0, "older_members_not_read": 0}
    with zipfile.ZipFile(checked_path(args.submissions_zip)) as archive:
        older_names = {}
        for info in archive.filelist:
            match = data_probes.OLDER_MEMBER_NAME.match(info.filename)
            if match and match.group(1) in wanted:
                older_names.setdefault(match.group(1), []).append(info.filename)

        def flags_of_cik(cik):
            document, reason = data_probes.read_zip_member_json(archive, f"CIK{cik}.json", args.max_member_bytes)
            if document is None:
                members["main_members_" + reason] += 1
                return None
            members["main_members_read"] += 1
            recent = data_probes.forms_and_dates_of_main_member(document)
            del document
            recent_flags = {cutoff: data_probes.form_flags_up_to_cutoff(recent[0], recent[1], cutoff) for cutoff in cutoffs}
            all_flags = dict(recent_flags)
            for name in sorted(older_names.get(cik, [])):
                older_document, _older_reason = data_probes.read_zip_member_json(archive, name, args.max_member_bytes)
                if older_document is None:
                    members["older_members_not_read"] += 1
                    continue
                members["older_members_read"] += 1
                forms, dates = data_probes.forms_and_dates_of_older_member(older_document)
                del older_document
                for cutoff in cutoffs:
                    domestic, foreign = data_probes.form_flags_up_to_cutoff(forms, dates, cutoff)
                    all_flags[cutoff] = (all_flags[cutoff][0] or domestic, all_flags[cutoff][1] or foreign)
            return {"with_older_members": all_flags, "recent_only": recent_flags}

        general, counts = compute_filer_status_comparison(companies, cutoffs, flags_of_cik)
    general = {**left_out, **general, **members, "cutoff_months": ",".join(cutoffs)}
    yield from lines_of_filer_status(general, counts, cutoffs)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 8: open-part-statistics
# ----------------------------------------------------------------------------------------------------------------------

QUANTILE_LEVELS = (5, 25, 50, 75, 95, 99)


def moment_statistics(values):
    """The mean, the spread and the shape of a list of numbers. Pure function; every sum is taken with `math.fsum`.

    With n values x, the mean x̄ = Σx / n and the central moments m_k = Σ(x − x̄)^k / n (divisor n):
    - `mean` = x̄;
    - `sample_standard_deviation` = sqrt(Σ(x − x̄)² / (n − 1)) (divisor n − 1; None for n < 2);
    - `skewness_g1` = m3 / m2^1.5 and `excess_kurtosis_g2` = m4 / m2² − 3 (the plain moment forms; None when m2 is 0 or n is 0);
    - `skewness_G1_sample_adjusted` = g1 × sqrt(n × (n − 1)) / (n − 2) (None for n < 3);
    - `excess_kurtosis_G2_sample_adjusted` = ((n − 1) / ((n − 2) × (n − 3))) × ((n + 1) × g2 + 6) (None for n < 4).
    """
    n = len(values)
    result = {"mean": None, "sample_standard_deviation": None, "skewness_g1": None, "excess_kurtosis_g2": None, "skewness_G1_sample_adjusted": None, "excess_kurtosis_G2_sample_adjusted": None}
    if n == 0:
        return result
    mean = math.fsum(values) / n
    result["mean"] = mean
    m2, m3, m4 = (math.fsum((value - mean) ** power for value in values) / n for power in (2, 3, 4))
    if n >= 2:
        result["sample_standard_deviation"] = math.sqrt(m2 * n / (n - 1))
    if m2 > 0.0:
        g1, g2 = m3 / m2 ** 1.5, m4 / (m2 * m2) - 3.0
        result["skewness_g1"], result["excess_kurtosis_g2"] = g1, g2
        if n >= 3:
            result["skewness_G1_sample_adjusted"] = g1 * math.sqrt(n * (n - 1)) / (n - 2)
        if n >= 4:
            result["excess_kurtosis_G2_sample_adjusted"] = ((n - 1) / ((n - 2) * (n - 3))) * ((n + 1) * g2 + 6.0)
    return result


def compute_open_part(rows, month_column, open_until, side_by_entity_id, horizon_text, max_values):
    """Collects the open part of one table for probe 8. Pure function (it reads the iterable once).

    The open part: rows with `target_status` = `observed_full_month`, with `month_column` (the month of tier1, the sell month of tier2) at or before `open_until`, with `horizon_months` equal to `horizon_text` when that is given, and whose company is a training-side row of the entity master. Rows that meet the first three conditions and not the last are counted and left out, so that no statistic is taken over a row of the locked test side.
    Returns a dictionary: the rows; the rows per jurisdiction; the distinct companies; the rows with `w_gap` equal to 0, below 0 and not a number; and the list of the `w_gap` values above 0 (at most `max_values` values).
    """
    result = {"rows": 0, "left_out": 0, "per_jurisdiction": {}, "companies": set(), "zero": 0, "negative": 0, "not_a_number": 0, "positive_values": []}
    for row in rows:
        month = text_of_field(row, month_column)
        if row.get("target_status") != OBSERVED or not is_month(month) or month > open_until:
            continue
        if horizon_text is not None and text_of_field(row, "horizon_months") != horizon_text:
            continue
        entity_id = row.get("entity_id") or ""
        if side_by_entity_id.get(entity_id) != TRAIN_SIDE_VALUE:
            result["left_out"] += 1
            continue
        result["rows"] += 1
        bump_value(result["per_jurisdiction"], row.get("jurisdiction_exchange"))
        result["companies"].add(entity_id)
        w_gap = number_or_none(row.get("w_gap"))
        if w_gap is None:
            result["not_a_number"] += 1
        elif w_gap == 0.0:
            result["zero"] += 1
        elif w_gap < 0.0:
            result["negative"] += 1
        else:
            if len(result["positive_values"]) >= max_values:
                raise MemoryError("more values of w_gap in the open part than --max-table-rows")
            result["positive_values"].append(w_gap)
    return result


def lines_of_open_part(case, result, probe="open-part-statistics"):
    """Output lines of one table of probe 8: counts, then the statistics of the `w_gap` values above 0 to 4 decimals (`none` where a statistic is not defined), then the quantiles at 5, 25, 50, 75, 95 and 99 percent by linear interpolation between order statistics at the position (n − 1) × p. Pure function."""
    values = sorted(result["positive_values"])
    lines = [
        (probe, case, "rows", result["rows"]),
        (probe, case, "rows_left_out_because_the_company_is_not_a_training_side_row_of_the_entity_master", result["left_out"]),
    ]
    for jurisdiction in sorted(result["per_jurisdiction"]):
        lines.append((probe, case, f"rows_with_jurisdiction={jurisdiction}", result["per_jurisdiction"][jurisdiction]))
    lines.extend([
        (probe, case, "distinct_companies", len(result["companies"])),
        (probe, case, "rows_with_w_gap_equal_to_0", result["zero"]),
        (probe, case, "rows_with_w_gap_below_0", result["negative"]),
        (probe, case, "rows_with_w_gap_that_is_not_a_number", result["not_a_number"]),
        (probe, case, "rows_with_w_gap_above_0", len(values)),
    ])
    for name, value in moment_statistics(values).items():
        lines.append((probe, case, f"w_gap_above_0|{name}", "none" if value is None else f"{value:.4f}"))
    for level in QUANTILE_LEVELS:
        quantile = data_probes.quantile_linear(values, level / 100.0)
        lines.append((probe, case, f"w_gap_above_0|quantile_at_{level}_percent", "none" if quantile is None else f"{quantile:.4f}"))
    return lines


def probe_open_part_statistics(args):
    """Probe 8. Reads the entity master (two columns) and streams tier1 and tier2 once each. Yields output lines: counts and the aggregate statistics of `w_gap` over the open part (month or sell month at or before `--open-until`). Largest object: the list of the `w_gap` values above 0 of one table's open part."""
    probe = "open-part-statistics"
    lacking = lacking_lines(probe, "", args, [("entity_master", "table", ("entity_id", "side")), ("open_until", "value", ())])
    if lacking:
        yield from lacking
        return
    if not is_month(args.open_until):
        raise ValueError("--open-until is not of the form YYYY-MM")
    side_by_entity_id = side_by_entity_id_of(read_master(args, ("entity_id", "side")))
    for table, month_column, horizon_text, extra_columns in (("tier1", "month", None, ()), ("tier2", "sell_month", "1", ("horizon_months",))):
        case = f"{table}|target_status={OBSERVED}|{month_column}_at_or_before_{args.open_until}" + ("" if horizon_text is None else f"|horizon_months={horizon_text}")
        lacking = lacking_lines(probe, table, args, [(table, "table", ("entity_id", "jurisdiction_exchange", "target_status", "w_gap", month_column) + extra_columns)])
        if lacking:
            yield from lacking
            continue
        yield from lines_of_open_part(case, compute_open_part(iter_tsv_rows(getattr(args, table)), month_column, args.open_until, side_by_entity_id, horizon_text, args.max_table_rows))


# ----------------------------------------------------------------------------------------------------------------------
# Probe 9: run-records
# ----------------------------------------------------------------------------------------------------------------------

def scalar_or_absent(document, key):
    """The value of a key of a run record for printing: `key absent` when the record lacks the key, the value when it is a text, a number or a truth value, else `not a single value`. Pure function."""
    if key not in document:
        return KEY_ABSENT
    value = document[key]
    return value if isinstance(value, (str, int, float, bool)) or value is None else "not a single value"


def summarize_run_record(document):
    """Returns the list of (quantity, value) of one run record. Pure function.

    The quantities: `segment`, `schema_version`, `python_version`, `python_isolated`, `python_dont_write_bytecode`, the first 7 characters of `git_commit`, `git_working_tree_dirty`, the number of entries of `git_untracked_pipeline_code`, whether `pipeline_code_sha256` is present and non-empty, the number of recorded input paths (the keys of the object `inputs_sha256`) and of recorded output paths (the keys of the object `outputs_sha256`). A key that the record lacks gives `key absent`.
    """
    document = document if isinstance(document, dict) else {}
    commit = scalar_or_absent(document, "git_commit")

    def number_of_entries(key):
        if key not in document:
            return KEY_ABSENT
        return len(document[key]) if isinstance(document[key], (list, dict)) else "not a list or object"

    return [
        ("segment", scalar_or_absent(document, "segment")),
        ("schema_version", scalar_or_absent(document, "schema_version")),
        ("python_version", scalar_or_absent(document, "python_version")),
        ("python_isolated", scalar_or_absent(document, "python_isolated")),
        ("python_dont_write_bytecode", scalar_or_absent(document, "python_dont_write_bytecode")),
        ("git_commit_first_7_characters", commit[:7] if isinstance(commit, str) and commit != KEY_ABSENT else commit),
        ("git_working_tree_dirty", scalar_or_absent(document, "git_working_tree_dirty")),
        ("git_untracked_pipeline_code_number_of_entries", number_of_entries("git_untracked_pipeline_code")),
        ("pipeline_code_sha256_present_and_non_empty", isinstance(document.get("pipeline_code_sha256"), str) and document.get("pipeline_code_sha256") != ""),
        ("recorded_input_paths_number_of_keys_of_inputs_sha256", number_of_entries("inputs_sha256")),
        ("recorded_output_paths_number_of_keys_of_outputs_sha256", number_of_entries("outputs_sha256")),
    ]


def lines_of_run_records(records, probe="run-records"):
    """Output lines of probe 9. `records` is a list of (label of the file, is a history file, list of (quantity, value) or None when the file was not readable), in the order to print. Pure function. After the lines per file come the totals: files per `python_version`, per `schema_version` and per `segment`, and per segment the number of history files."""
    lines, totals = [], {"python_version": {}, "schema_version": {}, "segment": {}, "history_segment": {}}
    for label, is_history, summary in records:
        case = f"file={label}"
        if summary is None:
            lines.append((probe, case, "state", "not_readable_as_json_or_larger_than_the_limit"))
            continue
        of_record = dict(summary)
        lines.extend((probe, case, quantity, value) for quantity, value in summary)
        for key in ("python_version", "schema_version", "segment"):
            bump_value(totals[key], data_probes.text_of(of_record[key]), 10 * MAX_DISTINCT_VALUES)
        totals["history_segment"].setdefault(label_of(data_probes.text_of(of_record["segment"])), 0)
        if is_history:
            bump(totals["history_segment"], label_of(data_probes.text_of(of_record["segment"])))
    lines.append((probe, "totals", "files", len(records)))
    lines.append((probe, "totals", "files_in_the_subfolder_history", sum(1 for _label, is_history, _summary in records if is_history)))
    for key in ("python_version", "schema_version", "segment"):
        for value in sorted(totals[key]):
            lines.append((probe, "totals", f"files_with_{key}={value}", totals[key][value]))
    for value in sorted(totals["history_segment"]):
        lines.append((probe, "totals", f"history_files_with_segment={value}", totals["history_segment"][value]))
    return lines


def probe_run_records(args):
    """Probe 9. Reads every `.json` file of the run records folder and of its subfolder `history`, in sorted order of the names, one at a time. Yields output lines (file names, values of the named keys, counts)."""
    probe = "run-records"
    lacking = lacking_lines(probe, "", args, [("run_records_dir", "folder", ())])
    if lacking:
        yield from lacking
        return
    records = []
    for folder, prefix, is_history in ((Path(args.run_records_dir), "", False), (Path(args.run_records_dir) / "history", "history/", True)):
        if not folder.is_dir():
            continue
        for name in list_file_names(folder, args.max_file_names):
            if name.endswith(".json"):
                document, _reason = read_json_file_bounded(folder / name, args.max_file_bytes)
                records.append((prefix + name, is_history, None if document is None else summarize_run_record(document)))
    yield from lines_of_run_records(records)


# ----------------------------------------------------------------------------------------------------------------------
# Probe 10: dataset-index
# ----------------------------------------------------------------------------------------------------------------------

def summarize_dataset_index(rows, max_paths):
    """Reads the dataset index. Pure function (it reads the iterable once). Returns (rows per `dataset_id`, dictionary relative path -> [number of rows, `sha256` of the last row, `row_count` of the last row], in the order of first appearance). At most `max_paths` distinct paths."""
    per_dataset, per_path = {}, {}
    for row in rows:
        bump_value(per_dataset, row.get("dataset_id"), 100 * MAX_DISTINCT_VALUES)
        path = row.get("relative_path") or ""
        if path not in per_path:
            if len(per_path) >= max_paths:
                raise MemoryError("more distinct paths in the dataset index than --max-table-rows")
            per_path[path] = [0, "", ""]
        per_path[path][0] += 1
        per_path[path][1], per_path[path][2] = text_of_field(row, "sha256"), text_of_field(row, "row_count")
    return per_dataset, per_path


def sha256_and_line_count(path, chunk_bytes=1 << 20):
    """Returns (SHA-256, number of lines) of a file, read in chunks. The number of lines is the number of line feeds, plus 1 when the file does not end with a line feed and is not empty."""
    digest, line_feeds, last_byte = hashlib.sha256(), 0, b""
    with open(checked_path(path), "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_bytes), b""):
            digest.update(chunk)
            line_feeds += chunk.count(b"\n")
            last_byte = chunk[-1:]
    return digest.hexdigest(), line_feeds + int(last_byte not in (b"", b"\n"))


def path_inside_root(repo_root, relative_path):
    """Returns the path of an index row read against the repository root, or None when the path is empty, absolute, leaves the root, or has a folder named `Secrets` in it. Pure function (no file is touched)."""
    if not relative_path or os.path.isabs(relative_path) or ".." in Path(relative_path).parts or data_probes.has_secrets_component(relative_path):
        return None
    return Path(repo_root) / relative_path


def lines_of_dataset_index(per_dataset, per_path, state_of_path, probe="dataset-index"):
    """Output lines of probe 10. `state_of_path(relative path)` returns None when the path is not opened (`path_inside_root`), `absent` when the file does not exist, else (SHA-256, number of lines); it is the only thing that touches a file.

    Per distinct path: the rows of the index; whether the file exists; whether the `sha256` of the last row for that path equals the file's SHA-256 now; and whether the `row_count` of that last row equals the file's number of data lines. For a `.tsv` file the data lines are the lines minus the header line. For another file all lines are counted, and the quantity name says so (the brief defines the data lines for `.tsv` files only).
    """
    lines = [(probe, "index", "rows", sum(per_dataset.values())), (probe, "index", "distinct_relative_path", len(per_path))]
    for dataset in sorted(per_dataset):
        lines.append((probe, "index", f"rows_with_dataset_id={dataset}", per_dataset[dataset]))
    totals = {"paths_whose_file_exists": 0, "paths_whose_last_sha256_equals_the_files_sha256_now": 0, "paths_whose_last_sha256_differs_from_the_files_sha256_now": 0, "tsv_paths_whose_last_row_count_equals_the_files_data_lines": 0, "tsv_paths_whose_last_row_count_differs_from_the_files_data_lines": 0}
    for relative_path, (rows, last_sha256, last_row_count) in per_path.items():
        case = f"path={label_of(relative_path, 400)}"
        lines.append((probe, case, "rows_of_the_index", rows))
        state = state_of_path(relative_path)
        if state is None:
            lines.append((probe, case, "file_exists", "not looked at (the path is empty, absolute, leaves the root or has a folder named Secrets)"))
            continue
        lines.append((probe, case, "file_exists", state != "absent"))
        if state == "absent":
            continue
        sha256_now, line_count = state
        is_tsv = relative_path.endswith(".tsv")
        data_lines = max(line_count - 1, 0) if is_tsv else line_count
        hash_equal, count_equal = last_sha256 == sha256_now, last_row_count == str(data_lines)
        lines.append((probe, case, "sha256_of_the_last_row_equals_the_files_sha256_now", hash_equal))
        lines.append((probe, case, "row_count_of_the_last_row", last_row_count if re.fullmatch(r"\d+", last_row_count) else "not a whole number"))
        lines.append((probe, case, "data_lines_of_the_file_now_(lines_minus_the_header_line)" if is_tsv else "lines_of_the_file_now_(no_tsv_file_so_all_lines_are_counted)", data_lines))
        lines.append((probe, case, "row_count_of_the_last_row_equals_that_number", count_equal))
        totals["paths_whose_file_exists"] += 1
        totals["paths_whose_last_sha256_equals_the_files_sha256_now" if hash_equal else "paths_whose_last_sha256_differs_from_the_files_sha256_now"] += 1
        if is_tsv:
            totals["tsv_paths_whose_last_row_count_equals_the_files_data_lines" if count_equal else "tsv_paths_whose_last_row_count_differs_from_the_files_data_lines"] += 1
    lines.extend((probe, "totals", quantity, value) for quantity, value in totals.items())
    return lines


def probe_dataset_index(args):
    """Probe 10. Streams the dataset index once, then reads every listed file in chunks for its SHA-256 and its number of lines. Yields output lines (counts, yes/no and paths relative to the repository root)."""
    probe = "dataset-index"
    lacking = lacking_lines(probe, "", args, [("dataset_index", "table", ("dataset_id", "relative_path", "row_count", "sha256")), ("repo_root", "folder", ())])
    if lacking:
        yield from lacking
        return
    per_dataset, per_path = summarize_dataset_index(iter_tsv_rows(args.dataset_index), args.max_table_rows)

    def state_of_path(relative_path):
        path = path_inside_root(args.repo_root, relative_path)
        if path is None:
            return None
        return sha256_and_line_count(path) if path.is_file() else "absent"

    yield from lines_of_dataset_index(per_dataset, per_path, state_of_path)


# ----------------------------------------------------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------------------------------------------------

PROBE_FUNCTIONS = {
    "sides-and-window": (probe_sides_and_window, ("entries", "tier1", "tier2", "fundamentals", "entity_master", "us_dir", "tw_dir")),
    "raw-to-entries": (probe_raw_to_entries, ("entries", "entity_master", "us_dir", "tw_dir")),
    "split-only-adjustment": (probe_split_only_adjustment, ("entries", "entity_master", "us_dir")),
    "targets": (probe_targets, ("entries", "tier1", "tier2", "calendar")),
    "input-timing": (probe_input_timing, ("tier1", "tier2")),
    "flags": (probe_flags, ("entries", "tier1", "tier2", "summary")),
    "filer-status": (probe_filer_status, ("entries", "entity_master", "submissions_zip")),
    "open-part-statistics": (probe_open_part_statistics, ("tier1", "tier2", "entity_master")),
    "run-records": (probe_run_records, ("run_records_dir",)),
    "dataset-index": (probe_dataset_index, ("dataset_index",)),
}
INPUT_ORDER = ("entries", "tier1", "tier2", "fundamentals", "summary", "entity_master", "calendar", "dataset_index", "submissions_zip", "us_dir", "tw_dir", "run_records_dir")


def build_argument_parser():
    """Builds the parser of the command line. Pure function."""
    parser = argparse.ArgumentParser(description="Ten probes of the tables that a data pipeline's alignment step wrote. Prints tab-separated lines: probe, case, quantity, value.")
    parser.add_argument("probe", choices=PROBE_NAMES + ("all",))
    parser.add_argument("--entries", help="entries_monthly.tsv")
    parser.add_argument("--tier1", help="aligned_tier1_train.tsv")
    parser.add_argument("--tier2", help="aligned_tier2_train.tsv")
    parser.add_argument("--fundamentals", help="sec_fundamentals_train.tsv")
    parser.add_argument("--summary", help="align_entries_summary.json")
    parser.add_argument("--entity-master", help="entity_master_v1.tsv")
    parser.add_argument("--calendar", help="calendar_master_v1.tsv")
    parser.add_argument("--us-dir", help="folder of the United States price files <SYMBOL>_monthly_adj.json and <SYMBOL>_splits.json")
    parser.add_argument("--tw-dir", help="folder of the Taiwan price files <SYMBOL>_<YEAR>.json")
    parser.add_argument("--submissions-zip", help="submissions.zip of the SEC")
    parser.add_argument("--run-records-dir", help="folder of the run records (with a subfolder history)")
    parser.add_argument("--dataset-index", help="Dataset index.tsv")
    parser.add_argument("--repo-root", help="folder against which the paths of the dataset index are read")
    parser.add_argument("--window-start", default="1946-01", help="first month of the window, YYYY-MM")
    parser.add_argument("--window-end", default="2026-11", help="last month of the window, YYYY-MM")
    parser.add_argument("--cutoffs", default="2018-12,2022-12", help="cutoff months, comma-separated")
    parser.add_argument("--horizons", default="1,12,36,60", help="horizons in months, comma-separated")
    parser.add_argument("--open-until", default="2018-12", help="statistics of values are taken only over rows whose month (tier1) or sell month (tier2) is at or before this month")
    parser.add_argument("--skip", default="", help="with `all`: probes to leave out, comma-separated")
    parser.add_argument("--max-table-rows", type=int, default=5_000_000, help="largest number of rows, companies or values that are kept of one table")
    parser.add_argument("--max-file-names", type=int, default=1_000_000, help="largest number of files of one folder")
    parser.add_argument("--max-file-bytes", type=int, default=50_000_000, help="a price file, run record or summary file larger than this is not read")
    parser.add_argument("--max-member-bytes", type=int, default=100_000_000, help="a member of the zip larger than this is not read")
    return parser


def main(argv=None, out=None, err=None):
    """Runs the probe named on the command line, or all ten in their order. Prints the state of the inputs, the output lines of the probes and the state of the inputs again to `out`, and per probe the seconds it took to `err`. A probe that stops with an error says so with the type of the error on `out` and the places in the program on `err` (never the message of the error, which could hold data). Returns 0 unless a probe stopped with an error; then 1."""
    out = sys.stdout if out is None else out
    err = sys.stderr if err is None else err
    args = build_argument_parser().parse_args(argv)
    skipped = {name.strip() for name in args.skip.split(",") if name.strip()}
    names = [name for name in PROBE_NAMES if name not in skipped] if args.probe == "all" else [args.probe]
    used = {argument for name in names for argument in PROBE_FUNCTIONS[name][1]}
    input_arguments = [argument for argument in INPUT_ORDER if argument in used]
    print(format_line(OUTPUT_HEADER), file=out)
    started = time.monotonic()
    states_at_the_start = state_of_inputs(args, input_arguments)
    for line in lines_of_input_states(states_at_the_start, "at_the_start"):
        print(format_line(line), file=out)
    print(format_line(("inputs", "timing", "seconds_at_the_start", f"{time.monotonic() - started:.1f}")), file=err)
    exit_code = 0
    for name in names:
        function = PROBE_FUNCTIONS[name][0]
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
    started = time.monotonic()
    states_at_the_end = state_of_inputs(args, input_arguments)
    for line in lines_of_input_states(states_at_the_end, "at_the_end"):
        print(format_line(line), file=out)
    print(format_line(("inputs", "at_the_end", "inputs_unchanged_during_the_run", states_at_the_start == states_at_the_end)), file=out)
    print(format_line(("inputs", "timing", "seconds_at_the_end", f"{time.monotonic() - started:.1f}")), file=err)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

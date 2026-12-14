#!/usr/bin/env python3
"""Tests of `defect_probes_of_the_aligned_tables.py`.

Written on 2026-12-14 by the helper agent `program-writer` (Claude Fable 5.2, effort high).

Every fixture is SIMULATED: made-up companies, made-up prices, made-up split events, made-up filings, made-up run records. The tests write their fixtures into temporary folders whose names begin with `SIMULATED_`, below the scratch folder named in `SCRATCH_FOLDER` (when that folder cannot be made, below the system's temporary folder), and need no file of the project's data. The expected numbers are worked out by hand in the comments beside them.

The clean fixture (three training-side companies with data: two of the United States, one of Taiwan; one company of each jurisdiction on the locked test side, whose price files hold text that is no JSON):
- Company A (United States): raw months 2018-08 (no closing price), 2018-09 (lowest price 0), 2018-10 to 2019-02 (2019-02 with two dates), 2026-12 (after the window). One split of 2 for 1 on 2019-01-02, the first weekday of the month that is not 1 January; one event with the factor 1 (left out); one event of 2017-05 (outside the series). A dividend in 2018-11.
- Company B (United States): raw months 2018-11 to 2019-01. One split with the factor 0.5 on 2018-12-13, inside the month. A dividend in 2018-12.
- Company T (Taiwan): raw months 2008-10, 2018-09 (prices `--`), 2018-10 to 2019-02; one file whose `stat` is not `OK`.
Entries holds the 5 + 3 + 6 = 14 months with usable prices inside the window. Tier1 has one row per row of entries; tier2 one row per row of entries and horizon (1 and 60 months), so 28 rows.

Run:
    ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "<this folder>/test_defect_probes_of_the_aligned_tables.py"
"""
import copy
import hashlib
import importlib.util
import io
import json
import math
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True  # so that loading the program below leaves no __pycache__ folder beside it, also without -B
_SPEC = importlib.util.spec_from_file_location("defect_probes_of_the_aligned_tables", Path(__file__).resolve().with_name("defect_probes_of_the_aligned_tables.py"))
probes = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(probes)

SCRATCH_FOLDER = Path(os.environ.get("SCRATCH_FOLDER_OF_THE_TESTS", "/tmp/claude-1000/s/201488495666/scratchpad/brief_6"))


def temporary_folder():
    """A temporary folder for one SIMULATED fixture, below the scratch folder when it can be made."""
    try:
        SCRATCH_FOLDER.mkdir(parents=True, exist_ok=True)
        return tempfile.TemporaryDirectory(prefix="SIMULATED_", dir=SCRATCH_FOLDER)
    except OSError:
        return tempfile.TemporaryDirectory(prefix="SIMULATED_")


TRAIN, TEST = "train_company", "locked_test_company"
A, B, C, T, U = "SIM_US_0009917731", "SIM_US_0009917732", "SIM_US_0009917733", "SIM_TW_TWSIMZA", "SIM_TW_TWSIMZB"
MASTER_COLUMNS = ("entity_id", "jurisdiction_exchange", "primary_symbol", "all_symbols", "sec_cik", "side", "sampling_stratum_id", "domestic_vs_foreign_filer")
SIMULATED_MASTER = [
    (A, "US", "SIMQA", "SIMQA", "0009917731", TRAIN, "SIM_S1", "domestic"),
    (B, "US", "SIMQB", "SIMQB", "0009917732", TRAIN, "SIM_S1", "domestic"),
    (C, "US", "SIMQC", "SIMQC", "0009917733", TEST, "SIM_S1", "domestic"),
    (T, "TW", "TWSIMZA", "TWSIMZA", "", TRAIN, "SIM_S2", "unknown"),
    (U, "TW", "TWSIMZB", "TWSIMZB", "", TEST, "SIM_S2", "unknown"),
]
IDENTIFIERS_AND_SYMBOLS = [A, B, C, T, U, "SIMQA", "SIMQB", "SIMQC", "TWSIMZA", "TWSIMZB", "TWSIMZX", "0009917731", "0009917732", "0009917733", "9917731", "9917732"]

# SIMULATED raw monthly rows of the United States: date -> (highest, lowest, closing price, provider's adjusted close, dividend amount).
SIMULATED_US_MONTHLY = {
    "SIMQA": {
        "2018-08-31": ("97.3737", "93.1717", "", "46.2222", "0.0000"),  # no closing price: not expected in entries
        "2018-09-28": ("99.3737", "0.0000", "98.5353", "47.3333", "0.0000"),  # lowest price 0: not expected in entries
        "2018-10-31": ("101.3737", "95.1717", "100.5353", "49.1111", "0.0000"),
        "2018-11-30": ("105.3737", "99.1717", "104.5353", "51.2222", "0.7171"),
        "2018-12-31": ("111.3737", "103.1717", "110.5353", "54.9999", "0.0000"),
        "2019-01-31": ("57.3737", "53.1717", "56.5353", "56.3333", "0.0000"),
        "2019-02-27": ("58.1111", "54.1111", "57.1111", "57.1111", "0.0000"),  # an earlier date of the same month: the later date stands for 2019-02
        "2019-02-28": ("59.3737", "55.1717", "58.5353", "58.5353", "0.0000"),
        "2026-12-31": ("61.3737", "59.1717", "60.5353", "60.5353", "0.0000"),  # after the window end 2026-11
    },
    "SIMQB": {
        "2018-11-30": ("10.3939", "9.1919", "10.1515", "20.3030", "0.0000"),
        "2018-12-31": ("22.3939", "9.9191", "21.1515", "21.1515", "0.2929"),
        "2019-01-31": ("23.3939", "20.1919", "22.1515", "22.1515", "0.0000"),
    },
}
SIMULATED_US_SPLITS = {
    "SIMQA": [
        {"effective_date": "2019-01-02", "split_factor": "2.0000"},  # 1 January 2019 is a Tuesday and is skipped, so 2 January is the first weekday that counts
        {"effective_date": "2018-11-15", "split_factor": "1.0000"},  # factor 1: left out
        {"effective_date": "2017-05-01", "split_factor": "3.0000"},  # used, but its month is before the series, so it changes no factor and is no split month of the series
    ],
    "SIMQB": [{"effective_date": "2018-12-13", "split_factor": "0.5000"}],  # a Thursday inside the month (the first weekday of December 2018 is Monday the 3rd)
}
TW_FIELDS = ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交筆數", "成交金額(A)", "成交股數(B)", "週轉率(%)"]
# SIMULATED Taiwan files of company T: file name -> document. The years 97, 107 and 108 are 2008, 2018 and 2019.
SIMULATED_TW_FILES = {
    "TWSIMZA_2008.json": {"stat": "OK", "fields": TW_FIELDS, "data": [[97, 10, "30.3131", "28.1313", "29.5757", "1", "1", "1", "1"]]},
    "TWSIMZA_2018.json": {"stat": "OK", "fields": TW_FIELDS, "data": [
        [107, 9, "--", "--", "--", "0", "0", "0", "0"],  # no usable price: not expected in entries
        [107, 10, "50.3131", "48.1313", "49.5757", "1", "1", "1", "1"],
        [107, 11, "52.3131", "49.1313", "51.5757", "1", "1", "1", "1"],
        [107, 12, "53.3131", "50.1313", "52.5757", "1", "1", "1", "1"],
    ]},
    "TWSIMZA_2019.json": {"stat": "OK", "fields": TW_FIELDS, "data": [
        [108, 1, "54.3131", "51.1313", "53.5757", "1", "1", "1", "1"],
        [108, 2, "1,055.3131", "52.1313", "54.5757", "1", "1", "1", "1"],  # a thousands separator
    ]},
    "TWSIMZA_2020.json": {"stat": "SIMULATED no data"},
}
NOT_TO_BE_OPENED = "SIMULATED file of a company that is not on the training side or not in the entity master: this is no JSON"

ENTRIES_COLUMNS = (
    "entity_id", "jurisdiction_exchange", "primary_symbol", "sec_cik", "side", "month", "raw_open", "raw_high", "raw_low", "raw_close", "dividend_amount", "split_factor_in_month", "cum_split_factor_to_latest",
    "adj_open", "adj_high", "adj_low", "adj_close", "adj_anchor_prior_close", "anchor_basis", "has_split_in_month", "split_effective_date", "intra_month_split_hl_contaminated", "entry_hl_status",
    "twse_oct2008_down_limit_3_5pct", "asc842_adopted_fy", "asc842_active_in_month", "filer_status_2018_hist", "filer_status_2022_hist", "filer_status_diff_vs_2026_2018", "filer_status_diff_vs_2026_2022",
)
# SIMULATED rows of entries, written out by hand: (company, month, raw high, raw low, raw close, cum, adj high, adj low, adj close, anchor, has split, split date, contaminated).
# Company A: the factor 2 of the split of 2019-01 divides the months before 2019-01 (101.3737 / 2 = 50.68685 and so on). Company B: the factor 0.5 of 2018-12 divides 2018-11 (10.3939 / 0.5 = 20.7878 and so on).
# The anchor is the adjusted close of the month before; it is empty where entries has no row for the month before.
ENTRIES_BY_HAND = [
    (A, "2018-10", "101.373700", "95.171700", "100.535300", "2.00000000", "50.686850", "47.585850", "50.267650", "", "no", "", "no"),
    (A, "2018-11", "105.373700", "99.171700", "104.535300", "2.00000000", "52.686850", "49.585850", "52.267650", "50.267650", "no", "", "no"),
    (A, "2018-12", "111.373700", "103.171700", "110.535300", "2.00000000", "55.686850", "51.585850", "55.267650", "52.267650", "no", "", "no"),
    (A, "2019-01", "57.373700", "53.171700", "56.535300", "1.00000000", "57.373700", "53.171700", "56.535300", "55.267650", "yes", "2019-01-02", "no"),
    (A, "2019-02", "59.373700", "55.171700", "58.535300", "1.00000000", "59.373700", "55.171700", "58.535300", "56.535300", "no", "", "no"),
    (B, "2018-11", "10.393900", "9.191900", "10.151500", "0.50000000", "20.787800", "18.383800", "20.303000", "", "no", "", "no"),
    (B, "2018-12", "22.393900", "9.919100", "21.151500", "1.00000000", "22.393900", "9.919100", "21.151500", "20.303000", "yes", "2018-12-13", "yes"),
    (B, "2019-01", "23.393900", "20.191900", "22.151500", "1.00000000", "23.393900", "20.191900", "22.151500", "21.151500", "no", "", "no"),
    (T, "2008-10", "30.313100", "28.131300", "29.575700", "1.00000000", "30.313100", "28.131300", "29.575700", "", "no", "", "no"),
    (T, "2018-10", "50.313100", "48.131300", "49.575700", "1.00000000", "50.313100", "48.131300", "49.575700", "", "no", "", "no"),
    (T, "2018-11", "52.313100", "49.131300", "51.575700", "1.00000000", "52.313100", "49.131300", "51.575700", "49.575700", "no", "", "no"),
    (T, "2018-12", "53.313100", "50.131300", "52.575700", "1.00000000", "53.313100", "50.131300", "52.575700", "51.575700", "no", "", "no"),
    (T, "2019-01", "54.313100", "51.131300", "53.575700", "1.00000000", "54.313100", "51.131300", "53.575700", "52.575700", "no", "", "no"),
    (T, "2019-02", "1055.313100", "52.131300", "54.575700", "1.00000000", "1055.313100", "52.131300", "54.575700", "53.575700", "no", "", "no"),
]
MASTER_BY_ID = {row[0]: dict(zip(MASTER_COLUMNS, row)) for row in SIMULATED_MASTER}
DIVIDEND_BY_KEY = {(A, "2018-11"): "0.717100", (B, "2018-12"): "0.292900"}


def shift(month, months):
    """The month `months` calendar months after `YYYY-MM`, worked out here apart from the program."""
    year, number = int(month[:4]), int(month[5:7]) + months
    while number > 12:
        year, number = year + 1, number - 12
    while number < 1:
        year, number = year - 1, number + 12
    return f"{year:04d}-{number:02d}"


def entries_rows():
    """The SIMULATED rows of entries as dictionaries."""
    rows = []
    for entity_id, month, raw_high, raw_low, raw_close, cum, adj_high, adj_low, adj_close, anchor, has_split, split_date, contaminated in ENTRIES_BY_HAND:
        master, is_us = MASTER_BY_ID[entity_id], MASTER_BY_ID[entity_id]["jurisdiction_exchange"] == "US"
        adopted = "2019" if entity_id == A else ""  # company A adopted in 2019; company B and the Taiwan company have no adoption year
        rows.append({
            "entity_id": entity_id, "jurisdiction_exchange": master["jurisdiction_exchange"], "primary_symbol": master["primary_symbol"], "sec_cik": master["sec_cik"], "side": master["side"], "month": month,
            "raw_open": raw_close if is_us else "", "raw_high": raw_high, "raw_low": raw_low, "raw_close": raw_close, "dividend_amount": DIVIDEND_BY_KEY.get((entity_id, month), "0.000000"),
            "split_factor_in_month": "1.00000000", "cum_split_factor_to_latest": cum, "adj_open": adj_close if is_us else "", "adj_high": adj_high, "adj_low": adj_low, "adj_close": adj_close, "adj_anchor_prior_close": anchor,
            "anchor_basis": "prior_month_split_only_close" if is_us else "prior_month_twse_split_only_vwap", "has_split_in_month": has_split, "split_effective_date": split_date, "intra_month_split_hl_contaminated": contaminated,
            "entry_hl_status": "intra_month_split_unadjusted_hl" if contaminated == "yes" else "ok_full_month", "twse_oct2008_down_limit_3_5pct": "yes" if (entity_id, month) == (T, "2008-10") else "no",
            "asc842_adopted_fy": adopted, "asc842_active_in_month": ("yes" if adopted and month[:4] >= adopted else "no") if is_us else "not_applicable",
            "filer_status_2018_hist": "domestic" if is_us else "unknown", "filer_status_2022_hist": "domestic" if is_us else "unknown", "filer_status_diff_vs_2026_2018": "no", "filer_status_diff_vs_2026_2022": "no",
        })
    return rows


def targets_of(high_text, low_text, anchor_text):
    """The four targets of the fixture, written with 8 decimals as the tables hold them."""
    y_high, y_low = math.log(float(high_text) / float(anchor_text)), math.log(float(low_text) / float(anchor_text))
    return {"y_high": f"{y_high:.8f}", "y_low": f"{y_low:.8f}", "m_direction": f"{(y_high + y_low) / 2:.8f}", "w_gap": f"{y_high - y_low:.8f}"}


NO_TARGETS = {"y_high": "", "y_low": "", "m_direction": "", "w_gap": ""}
TIER1_COLUMNS = (
    "entity_id", "jurisdiction_exchange", "side", "month", "cutoff_2018_role", "cutoff_2022_role", "closed_until_precovid_selection", "target_status", "y_high", "y_low", "m_direction", "w_gap", "lag1_w_gap", "lag1_m_direction",
    "macro_input_period_end", "macro_tier1_masked_2018", "macro_tier1_masked_2022", "fund_input_period_end", "fund_tier1_masked_2018", "fund_tier1_masked_2022",
)
TIER2_COLUMNS = ("entity_id", "jurisdiction_exchange", "side", "buy_month", "horizon_months", "sell_month", "cutoff_2018_pair_role", "cutoff_2022_pair_role", "target_status", "y_high", "y_low", "m_direction", "w_gap", "macro_input_period_end", "fund_input_period_end")


def month_roles(month):
    """The three role columns of a month in the SIMULATED calendar and in tier1."""
    return {
        "cutoff_2018_role": "in_cutoff_train_months" if month <= "2018-12" else "future_post_cutoff_months",
        "cutoff_2022_role": "in_cutoff_train_months" if month <= "2022-12" else "future_post_cutoff_months",
        "closed_until_precovid_selection": "yes" if "2019-01" <= month <= "2022-12" else "no",
    }


def tier1_rows(entries):
    """One SIMULATED row of tier1 per row of entries. Observed: a non-empty anchor and no split inside the month. The row of company A of 2018-12 has a macro period end of 2019-01, after the cutoff 2018-12, and is masked for that cutoff."""
    rows, by_key = [], {}
    for entry in entries:
        entity_id, month, is_us = entry["entity_id"], entry["month"], entry["jurisdiction_exchange"] == "US"
        if entry["intra_month_split_hl_contaminated"] == "yes":
            status, targets = "target_intra_month_split_unadjusted_hl", NO_TARGETS
        elif entry["adj_anchor_prior_close"] == "":
            status, targets = "target_missing_prior_month_anchor", NO_TARGETS
        else:
            status, targets = "observed_full_month", targets_of(entry["adj_high"], entry["adj_low"], entry["adj_anchor_prior_close"])
        before = by_key.get((entity_id, shift(month, -1)))
        masked = (entity_id, month) == (A, "2018-12")
        row = {
            "entity_id": entity_id, "jurisdiction_exchange": entry["jurisdiction_exchange"], "side": entry["side"], "month": month, **month_roles(month), "target_status": status, **targets,
            "lag1_w_gap": before["w_gap"] if before else "", "lag1_m_direction": before["m_direction"] if before else "",
            "macro_input_period_end": "2019-01" if masked else shift(month, -1), "macro_tier1_masked_2018": "period_ends_after_cutoff" if masked else "no", "macro_tier1_masked_2022": "no",
            "fund_input_period_end": shift(month, -3) if is_us else "", "fund_tier1_masked_2018": "no", "fund_tier1_masked_2022": "no",
        }
        by_key[(entity_id, month)] = row
        rows.append(row)
    return rows


def role_of_pair_by_the_briefs_rule(buy_month, sell_month, horizon, cutoff):
    if cutoff == "2022-12" and horizon == 60:
        return "h60_unavailable_2022_cutoff"
    return "in_cutoff_train_pair" if sell_month <= cutoff else "post_cutoff_future_pair" if buy_month > cutoff else "crossing_boundary_excluded"


def tier2_rows(entries):
    """One SIMULATED row of tier2 per row of entries and horizon (1 and 60 months). Observed: entries has a row for the sell month and that month has no split inside it."""
    by_key = {(entry["entity_id"], entry["month"]): entry for entry in entries}
    rows = []
    for entry in entries:
        for horizon in (1, 60):
            buy_month, sell_month = entry["month"], shift(entry["month"], horizon)
            of_sell = by_key.get((entry["entity_id"], sell_month))
            if of_sell is None:
                status, targets = "target_delisted_during_hold", NO_TARGETS
            elif of_sell["intra_month_split_hl_contaminated"] == "yes":
                status, targets = "target_intra_month_split_unadjusted_hl", NO_TARGETS
            else:
                status, targets = "observed_full_month", targets_of(of_sell["adj_high"], of_sell["adj_low"], entry["adj_close"])
            rows.append({
                "entity_id": entry["entity_id"], "jurisdiction_exchange": entry["jurisdiction_exchange"], "side": entry["side"], "buy_month": buy_month, "horizon_months": str(horizon), "sell_month": sell_month,
                "cutoff_2018_pair_role": role_of_pair_by_the_briefs_rule(buy_month, sell_month, horizon, "2018-12"), "cutoff_2022_pair_role": role_of_pair_by_the_briefs_rule(buy_month, sell_month, horizon, "2022-12"),
                "target_status": status, **targets, "macro_input_period_end": shift(buy_month, -1), "fund_input_period_end": shift(buy_month, -3) if entry["jurisdiction_exchange"] == "US" else "",
            })
    return rows


RUN_RECORD_V2 = {
    "command_argv": ["--segments", "align-entries"], "git_commit": "abcdef1234567890", "git_untracked_pipeline_code": ["SIMULATED/a.py"], "git_working_tree_dirty": True,
    "inputs_sha256": {"SIMULATED/in1": "0", "SIMULATED/in2": "0"}, "outputs_sha256": {"SIMULATED/out1": "0", "SIMULATED/out2": "0", "SIMULATED/out3": "0"}, "pipeline_code_sha256": "ff00",
    "python_dont_write_bytecode": True, "python_isolated": True, "python_version": "3.14.10", "schema_version": "run_record_v2", "segment": "align-entries", "summary": {"SIMULATED": 1},
}
RUN_RECORD_V1 = {"command_argv": ["--segments", "init-workspace"], "git_commit": "1234567abcdef", "inputs_sha256": {"SIMULATED/in1": "0"}, "outputs_sha256": {"SIMULATED/out1": "0", "SIMULATED/out2": "0"}, "python_version": "3.10.12", "schema_version": "run_record_v1", "segment": "init-workspace"}


def build_fixture():
    """The clean SIMULATED fixture as Python objects; a test changes a copy of it to plant a fault and then writes it with `write_fixture`."""
    entries = entries_rows()
    tier1, tier2 = tier1_rows(entries), tier2_rows(entries)
    return {
        "master": [dict(zip(MASTER_COLUMNS, row)) for row in SIMULATED_MASTER],
        "entries": entries, "tier1": tier1, "tier2": tier2,
        "fundamentals": [{"entity_id": A, "period_end_month": "2018-09"}, {"entity_id": A, "period_end_month": "2018-12"}, {"entity_id": B, "period_end_month": "2018-09"}],
        "calendar": [{"month": month, **month_roles(month)} for month in ["2008-10"] + [shift("2018-08", number) for number in range(8)]],
        # The summary, counted by hand: 14 rows of entries; tier1 9 observed (A 4, B 1, T 4), 4 without an anchor (A 2018-10, B 2018-11, T 2008-10 and 2018-10), 1 with a split inside the month (B 2018-12);
        # tier2 9 observed (horizon 1: A 4, B 1, T 4), 1 whose sell month has the split inside it (B, buy month 2018-11), 18 without a row for the sell month (horizon 1: A 1, B 1, T 2; horizon 60: all 14).
        "summary": {
            "entries_monthly_total": 14, "tier1_rows_total": 14, "tier2_rows_total": 28, "intra_month_split_hl_flagged": 1, "twse_oct2008_flagged_rows": 1, "train_companies_aligned": 3, "tw_companies_aligned": 1, "us_companies_aligned": 2,
            "tier1_by_target_status": {"observed_full_month": 9, "target_missing_prior_month_anchor": 4, "target_intra_month_split_unadjusted_hl": 1},
            "tier2_by_target_status": {"observed_full_month": 9, "target_intra_month_split_unadjusted_hl": 1, "target_delisted_during_hold": 18},
        },
        "us_monthly": copy.deepcopy(SIMULATED_US_MONTHLY), "us_splits": copy.deepcopy(SIMULATED_US_SPLITS), "tw_files": copy.deepcopy(SIMULATED_TW_FILES),
        # SIMULATED filing histories. Company A: a 10-K of 2017 and a 10-Q of 2021 in the recent filings: domestic at both cutoffs. Company B: a 20-F of 2023 in the recent filings and a 10-K of 2015 in an older member: domestic at both cutoffs with the older member, no status with the recent filings alone.
        "zip_members": {
            "CIK0009917731.json": {"filings": {"recent": {"form": ["10-Q", "10-K"], "filingDate": ["2021-05-01", "2017-03-01"]}, "files": []}},
            "CIK0009917732.json": {"filings": {"recent": {"form": ["20-F"], "filingDate": ["2023-01-15"]}, "files": [{"name": "CIK0009917732-submissions-001.json"}]}},
            "CIK0009917732-submissions-001.json": {"form": ["10-K", "8-K"], "filingDate": ["2015-01-01", "2014-01-01"]},
            "CIK0009917733.json": {"filings": {"recent": {"form": ["20-F"], "filingDate": ["2010-01-01"]}, "files": []}},
        },
        "run_records": {"align-entries_run_record.json": RUN_RECORD_V2, "history/align-entries_run_record_20261214T000000Z_aaaaaaaa.json": RUN_RECORD_V2},
        "stale_index_row": False,
    }


def write_tsv(path, columns, rows):
    path.write_text("\n".join("\t".join(line) for line in [tuple(columns)] + [tuple(row[column] for column in columns) for row in rows]) + "\n", encoding="utf-8")


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_fixture(root, fixture, tier1_columns=TIER1_COLUMNS):
    """Writes a SIMULATED fixture below `root` and returns the dictionary of its paths."""
    root = Path(root)
    paths = {name: root / name for name in ("tables", "us", "tw", "run_records", "submissions.zip", "Dataset index.tsv")}
    for name in ("tables", "us", "tw", "run_records"):
        paths[name].mkdir()
    (paths["run_records"] / "history").mkdir()
    for name in ("entries", "tier1", "tier2", "fundamentals", "entity_master", "calendar"):
        paths[name] = paths["tables"] / f"{name}.tsv"
    paths["summary"] = paths["tables"] / "summary.json"
    write_tsv(paths["entity_master"], MASTER_COLUMNS, fixture["master"])
    write_tsv(paths["entries"], ENTRIES_COLUMNS, fixture["entries"])
    write_tsv(paths["tier1"], tier1_columns, fixture["tier1"])
    write_tsv(paths["tier2"], TIER2_COLUMNS, fixture["tier2"])
    write_tsv(paths["fundamentals"], ("entity_id", "period_end_month"), fixture["fundamentals"])
    write_tsv(paths["calendar"], ("month", "cutoff_2018_role", "cutoff_2022_role", "closed_until_precovid_selection"), fixture["calendar"])
    paths["summary"].write_text(json.dumps(fixture["summary"], indent=2) + "\n", encoding="utf-8")
    for symbol, series in fixture["us_monthly"].items():
        document = {"Meta Data": {"1. Information": "SIMULATED", "2. Symbol": symbol}, "Monthly Adjusted Time Series": {date: {"1. open": close, "2. high": high, "3. low": low, "4. close": close, "5. adjusted close": adjusted, "6. volume": "12345", "7. dividend amount": dividend} for date, (high, low, close, adjusted, dividend) in series.items()}}
        (paths["us"] / f"{symbol}_monthly_adj.json").write_text(json.dumps(document), encoding="utf-8")
    for symbol, events in fixture["us_splits"].items():
        (paths["us"] / f"{symbol}_splits.json").write_text(json.dumps({"symbol": symbol, "data": events}), encoding="utf-8")
    for name in ("SIMQC_monthly_adj.json", "SIMQC_splits.json"):  # SIMQC is a row of the locked test side
        (paths["us"] / name).write_text(NOT_TO_BE_OPENED, encoding="utf-8")
    for name, document in fixture["tw_files"].items():
        (paths["tw"] / name).write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    (paths["tw"] / "TWSIMZB_2018.json").write_text(NOT_TO_BE_OPENED, encoding="utf-8")  # a row of the locked test side
    (paths["tw"] / "TWSIMZX_2018.json").write_text(NOT_TO_BE_OPENED, encoding="utf-8")  # in no row of the entity master
    with zipfile.ZipFile(paths["submissions.zip"], "w") as archive:
        archive.writestr("placeholder.txt", "SIMULATED")
        for name, document in fixture["zip_members"].items():
            archive.writestr(name, json.dumps(document))
    for name, document in fixture["run_records"].items():
        (paths["run_records"] / name).write_text(json.dumps(document, indent=2), encoding="utf-8")
    (paths["run_records"] / "notes.txt").write_text("SIMULATED file that is no run record\n", encoding="utf-8")
    # SIMULATED dataset index: entries has two rows (an older one with another hash and count, then the true one), tier1 one true row, the summary one row. With `stale_index_row` the row of tier1 holds a wrong hash and a wrong count.
    index_rows = [
        {"dataset_id": "sim_entries", "relative_path": "tables/entries.tsv", "row_count": "5", "sha256": "0" * 64},
        {"dataset_id": "sim_entries", "relative_path": "tables/entries.tsv", "row_count": str(len(fixture["entries"])), "sha256": sha256_of(paths["entries"])},
        {"dataset_id": "sim_tier1", "relative_path": "tables/tier1.tsv", "row_count": "3" if fixture["stale_index_row"] else str(len(fixture["tier1"])), "sha256": "1" * 64 if fixture["stale_index_row"] else sha256_of(paths["tier1"])},
        {"dataset_id": "sim_summary", "relative_path": "tables/summary.json", "row_count": "1", "sha256": sha256_of(paths["summary"])},
    ]
    write_tsv(paths["Dataset index.tsv"], ("dataset_id", "relative_path", "row_count", "sha256"), index_rows)
    paths["root"] = root
    return paths


def arguments_of(paths, probe, leave_out=()):
    arguments = [probe]
    for option, name in (("--entries", "entries"), ("--tier1", "tier1"), ("--tier2", "tier2"), ("--fundamentals", "fundamentals"), ("--summary", "summary"), ("--entity-master", "entity_master"), ("--calendar", "calendar"), ("--us-dir", "us"), ("--tw-dir", "tw"), ("--submissions-zip", "submissions.zip"), ("--run-records-dir", "run_records"), ("--dataset-index", "Dataset index.tsv"), ("--repo-root", "root")):
        if option not in leave_out:
            arguments += [option, str(paths[name])]
    return arguments


def run_main(arguments):
    """Runs the program's `main` and returns (exit code, standard output, error output)."""
    out, err = io.StringIO(), io.StringIO()
    code = probes.main([str(argument) for argument in arguments], out=out, err=err)
    return code, out.getvalue(), err.getvalue()


def values_of(output):
    """Parses the output into a dictionary (probe, case, quantity) -> value and checks the form of every line."""
    values = {}
    lines = output.splitlines()
    assert lines[0] == "probe\tcase\tquantity\tvalue", lines[0]
    for line in lines[1:]:
        fields = line.split("\t")
        assert len(fields) == 4, line
        assert tuple(fields[:3]) not in values, line
        values[tuple(fields[:3])] = fields[3]
    return values


def run_probe(probe, change=None, leave_out=(), extra=(), tier1_columns=TIER1_COLUMNS):
    """Writes the fixture (after `change(fixture)` when given), runs one probe on it and returns (exit code, values, output)."""
    fixture = build_fixture()
    if change is not None:
        change(fixture)
    with temporary_folder() as folder:
        paths = write_fixture(folder, fixture, tier1_columns)
        code, output, _errors = run_main(arguments_of(paths, probe, leave_out) + list(extra))
    return code, values_of(output), output


def probe_lines_of(output):
    """The output without the lines of the pseudo-probe `inputs` (their sizes and hashes can hold any digits by chance)."""
    return "\n".join(line for line in output.splitlines() if not line.startswith("inputs\t"))


def row_of(rows, **wanted):
    """The one row of a table of the fixture with the given values."""
    found = [row for row in rows if all(row[column] == value for column, value in wanted.items())]
    assert len(found) == 1, (wanted, len(found))
    return found[0]


def listing_of(root):
    """Every file and folder below `root` with its size and time of last change, to show that a run wrote nothing."""
    result = []
    for folder, folder_names, file_names in os.walk(root):
        for name in sorted(folder_names) + sorted(file_names):
            status = os.stat(Path(folder) / name)
            result.append((str(Path(folder) / name), status.st_size, status.st_mtime_ns))
    return sorted(result)


class SmallHelpers(unittest.TestCase):
    def test_months(self):
        self.assertTrue(probes.is_month("2018-12"))
        for text in ("2018-13", "2018-00", "2018-1", "18-12", "", None, "2018-12-01"):
            self.assertFalse(probes.is_month(text), text)
        self.assertEqual(probes.add_months("2018-12", 1), "2019-01")
        self.assertEqual(probes.add_months("2018-01", -1), "2017-12")
        self.assertEqual(probes.add_months("2018-10", 60), "2023-10")
        self.assertEqual(probes.add_months("2018-11", 12), "2019-11")
        self.assertEqual(probes.month_index("2019-02") - probes.month_index("2018-11"), 3)

    def test_labels_are_bounded(self):
        self.assertEqual(probes.label_of(""), "(empty)")
        self.assertEqual(probes.label_of("a\tb"), "a b")
        counts = {}
        for value in ("x", "y", "x", "z"):
            probes.bump_value(counts, value, max_distinct=2)
        self.assertEqual(counts, {"x": 2, "y": 1, probes.OTHER_VALUES: 1})
        seen = set()
        self.assertEqual([probes.bounded_label(seen, value, 2) for value in ("x", "y", "z", "x")], ["x", "y", probes.OTHER_VALUES, "x"])

    def test_month_and_horizon_lists(self):
        self.assertEqual(probes.parse_month_list("2022-12, 2018-12"), ["2018-12", "2022-12"])
        self.assertRaises(ValueError, probes.parse_month_list, "2018")
        self.assertEqual(probes.parse_horizon_list("1,12, 36,60"), [1, 12, 36, 60])

    def test_side_of_a_company(self):
        self.assertEqual(probes.side_by_entity_id_of([{"entity_id": "x", "side": TRAIN}, {"entity_id": "y", "side": TEST}, {"entity_id": "x", "side": TEST}]), {"x": "several_side_values", "y": TEST})


class Probe1SidesAndWindow(unittest.TestCase):
    PROBE = "sides-and-window"

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        for table, rows in (("entries", "14"), ("tier1", "14"), ("tier2", "28")):
            self.assertEqual(values[(self.PROBE, table, "data_rows")], rows)
            self.assertEqual(values[(self.PROBE, table, "distinct_entity_id")], "3")
            self.assertEqual(values[(self.PROBE, table, "distinct_entity_id_that_are_a_train_company_row_of_the_entity_master")], "3")
            self.assertEqual(values[(self.PROBE, table, "distinct_entity_id_that_are_a_locked_test_company_row_of_the_entity_master")], "0")
            self.assertEqual(values[(self.PROBE, table, "distinct_entity_id_that_are_in_no_row_of_the_entity_master")], "0")
            self.assertEqual(values[(self.PROBE, table, "rows_with_side=train_company")], rows)
            self.assertEqual(values[(self.PROBE, table, "distinct_entity_id_with_jurisdiction=US")], "2")
            self.assertEqual(values[(self.PROBE, table, "distinct_entity_id_with_jurisdiction=TW")], "1")
        self.assertEqual(values[(self.PROBE, "entries", "smallest_month")], "2008-10")
        self.assertEqual(values[(self.PROBE, "entries", "largest_month")], "2019-02")
        self.assertEqual(values[(self.PROBE, "entries", "rows_whose_month_lies_after_the_window_end_2026-11")], "0")
        self.assertEqual(values[(self.PROBE, "entries", "rows_whose_month_lies_before_the_window_start_1946-01")], "0")
        self.assertEqual(values[(self.PROBE, "tier2", "smallest_buy_month")], "2008-10")
        self.assertEqual(values[(self.PROBE, "tier2", "smallest_sell_month")], "2008-11")
        self.assertEqual(values[(self.PROBE, "tier2", "largest_sell_month")], "2024-02")  # 2019-02 plus 60 months
        self.assertEqual(values[(self.PROBE, "tier2", "rows_whose_sell_month_lies_after_the_window_end_2026-11")], "0")
        # The fundamentals: 3 rows of 2 companies; no column side and no column jurisdiction_exchange.
        self.assertEqual(values[(self.PROBE, "fundamentals", "data_rows")], "3")
        self.assertEqual(values[(self.PROBE, "fundamentals", "distinct_entity_id")], "2")
        self.assertEqual(values[(self.PROBE, "fundamentals", "rows_per_value_of_side")], "the table has no column side")
        self.assertEqual(values[(self.PROBE, "fundamentals", "distinct_entity_id_with_jurisdiction=US")], "2")
        self.assertEqual(values[(self.PROBE, "fundamentals", "smallest_period_end_month")], "2018-09")
        for pair in ("entries_and_tier1", "entries_and_tier2", "tier1_and_tier2"):
            self.assertEqual(values[(self.PROBE, f"entity_id_sets|{pair}", "the_two_sets_are_equal")], "yes")
        # Price files: United States SIMQA, SIMQB (training side) and SIMQC (test side); Taiwan TWSIMZA (training side), TWSIMZB (test side), TWSIMZX (in no row).
        case = "price_files|jurisdiction=US"
        self.assertEqual(values[(self.PROBE, case, "symbols_in_the_price_file_names")], "3")
        self.assertEqual(values[(self.PROBE, case, "symbols_in_the_price_file_names|one_training_side_row")], "2")
        self.assertEqual(values[(self.PROBE, case, "symbols_in_the_price_file_names|not_training_side")], "1")
        self.assertEqual(values[(self.PROBE, case, "companies_with_price_files_on_disk")], "2")
        self.assertEqual(values[(self.PROBE, case, "the_two_sets_are_equal")], "yes")
        case = "price_files|jurisdiction=TW"
        self.assertEqual(values[(self.PROBE, case, "symbols_in_the_price_file_names|one_training_side_row")], "1")
        self.assertEqual(values[(self.PROBE, case, "symbols_in_the_price_file_names|not_training_side")], "1")
        self.assertEqual(values[(self.PROBE, case, "symbols_in_the_price_file_names|not_in_the_entity_master")], "1")
        case = "price_files|all_jurisdictions"
        self.assertEqual(values[(self.PROBE, case, "companies_with_price_files_on_disk")], "3")
        self.assertEqual(values[(self.PROBE, case, "the_two_sets_are_equal")], "yes")
        self.assertEqual(values[(self.PROBE, case, "companies_in_entries_and_without_price_files")], "0")

    def test_planted_company_of_the_test_side_in_a_table(self):
        def change(fixture):
            planted = dict(row_of(fixture["tier1"], entity_id=A, month="2019-02"))
            planted.update({"entity_id": C, "side": TEST})
            fixture["tier1"].append(planted)
            fixture["tier1"].append(dict(planted, entity_id="SIM_US_IN_NO_ROW"))

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "tier1", "distinct_entity_id")], "5")
        self.assertEqual(values[(self.PROBE, "tier1", "distinct_entity_id_that_are_a_locked_test_company_row_of_the_entity_master")], "1")
        self.assertEqual(values[(self.PROBE, "tier1", "distinct_entity_id_that_are_in_no_row_of_the_entity_master")], "1")
        self.assertEqual(values[(self.PROBE, "tier1", "rows_with_side=locked_test_company")], "2")
        self.assertEqual(values[(self.PROBE, "entity_id_sets|entries_and_tier1", "the_two_sets_are_equal")], "no")
        self.assertEqual(values[(self.PROBE, "entity_id_sets|entries_and_tier1", "entity_id_in_tier1_and_not_in_entries")], "2")
        self.assertEqual(values[(self.PROBE, "entity_id_sets|entries_and_tier1", "entity_id_in_entries_and_not_in_tier1")], "0")

    def test_planted_rows_outside_the_window(self):
        def change(fixture):
            fixture["entries"].append(dict(row_of(fixture["entries"], entity_id=A, month="2019-02"), month="2026-12"))
            fixture["entries"].append(dict(row_of(fixture["entries"], entity_id=A, month="2018-10"), month="1945-12"))
            fixture["entries"].append(dict(row_of(fixture["entries"], entity_id=A, month="2018-11"), month="SIMULATED no month"))
            # Two rows of tier2 whose sell month lies after the window end: one observed row that keeps its targets, one row without targets.
            row_of(fixture["tier2"], entity_id=A, buy_month="2018-10", horizon_months="1")["sell_month"] = "2026-12"
            row_of(fixture["tier2"], entity_id=A, buy_month="2018-10", horizon_months="60").update({"sell_month": "2027-01", "target_status": "target_sell_month_beyond_window"})

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "entries", "rows_whose_month_lies_after_the_window_end_2026-11")], "1")
        self.assertEqual(values[(self.PROBE, "entries", "rows_whose_month_lies_before_the_window_start_1946-01")], "1")
        self.assertEqual(values[(self.PROBE, "entries", "rows_whose_month_is_not_of_the_form_YYYY-MM")], "1")
        self.assertEqual(values[(self.PROBE, "entries", "largest_month")], "2026-12")
        self.assertEqual(values[(self.PROBE, "tier2", "rows_whose_sell_month_lies_after_the_window_end_2026-11")], "2")
        self.assertEqual(values[(self.PROBE, "tier2", "rows_whose_sell_month_lies_after_the_window_end|target_status=observed_full_month")], "1")
        self.assertEqual(values[(self.PROBE, "tier2", "rows_whose_sell_month_lies_after_the_window_end_and_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status=observed_full_month")], "1")
        self.assertEqual(values[(self.PROBE, "tier2", "rows_whose_sell_month_lies_after_the_window_end|target_status=target_sell_month_beyond_window")], "1")
        self.assertEqual(values[(self.PROBE, "tier2", "rows_whose_sell_month_lies_after_the_window_end_and_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status=target_sell_month_beyond_window")], "0")

    def test_a_table_that_was_not_given_is_named_and_the_others_are_counted(self):
        code, values, _ = run_probe(self.PROBE, leave_out=("--fundamentals",))
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "fundamentals|not_run", "argument_not_given")], "--fundamentals")
        self.assertEqual(values[(self.PROBE, "tier2", "data_rows")], "28")


class Probe2RawToEntries(unittest.TestCase):
    PROBE = "raw-to-entries"

    def test_unusable_classes(self):
        self.assertEqual(probes.unusable_class("2.5", "1.5", "2.0"), ("", False))
        self.assertEqual(probes.unusable_class("1,002.5", "1.5", "2.0"), ("", False))
        self.assertEqual(probes.unusable_class("2.5", "1.5", ""), ("not_a_number_or_missing", True))
        self.assertEqual(probes.unusable_class("2.5", "1.5", None), ("not_a_number_or_missing", True))
        self.assertEqual(probes.unusable_class("--", "1.5", "2.0"), ("not_a_number_or_missing", False))
        self.assertEqual(probes.unusable_class("2.5", "0.0000", "2.0"), ("zero_or_negative", False))
        self.assertEqual(probes.unusable_class("2.5", "1.5", "-1"), ("zero_or_negative", True))
        self.assertEqual(probes.unusable_class("nan", "0", "2.0"), ("not_a_number_or_missing", False))  # both kinds of fault: counted under the first

    def test_expected_months_by_hand(self):
        # 8 rows: one without a readable month; 2019-03 after the window; 2018-01 before it; inside the window 2018-06 twice (the later row stands for it and is usable), 2018-07 (no closing price), 2018-08 (lowest price 0), 2018-09 (usable).
        raw_rows = [(None, "1", "1", "1"), ("2018-01", "3", "2", "2.5"), ("2018-06", "0", "0", "0"), ("2018-06", "3", "2", "2.5"), ("2018-07", "3", "2", ""), ("2018-08", "3", "0", "2.5"), ("2018-09", "3", "2", "2.5"), ("2019-03", "3", "2", "2.5")]
        counts, expected = probes.expected_months_of_raw_rows(raw_rows, "2018-02", "2019-02")
        self.assertEqual(expected, {"2018-06", "2018-09"})
        self.assertEqual(counts["raw_rows"], 8)
        self.assertEqual(counts["raw_rows_whose_month_is_not_readable"], 1)
        self.assertEqual(counts["raw_rows_whose_month_lies_after_the_window_end"], 1)
        self.assertEqual(counts["raw_rows_whose_month_lies_before_the_window_start"], 1)
        self.assertEqual(counts["raw_rows_inside_the_window"], 5)
        self.assertEqual(counts["raw_rows_without_usable_prices|not_a_number_or_missing"], 1)
        self.assertEqual(counts["raw_rows_without_usable_prices|zero_or_negative"], 2)
        self.assertEqual(counts["raw_rows_without_usable_prices_in_which_only_the_third_price_is_unusable"], 1)
        self.assertEqual(counts["months_that_occur_more_than_once_for_one_company"], 1)
        self.assertEqual(counts["raw_rows_inside_the_window_that_do_not_stand_for_their_month"], 1)
        self.assertEqual(counts["months_inside_the_window"], 4)
        self.assertEqual(counts["months_inside_the_window_whose_row_has_no_usable_prices|not_a_number_or_missing"], 1)
        self.assertEqual(counts["months_inside_the_window_whose_row_has_no_usable_prices|zero_or_negative"], 1)
        self.assertEqual(counts["rows_expected_in_entries"], 2)

    def test_month_of_a_taiwan_row(self):
        document = {"stat": "OK", "fields": TW_FIELDS, "data": [[107, 9, "5", "4", "4.5", "", "", "", ""], [108, 1, "5", "4", "4.5", "", "", "", ""], [2018, 12, "5", "4", "4.5", "", "", "", ""], ["x", 1, "5", "4", "4.5", "", "", "", ""], [107, 13, "5", "4", "4.5", "", "", "", ""], [107, 1]]}
        rows, counts = probes.tw_raw_rows(document, "2018")
        self.assertEqual([row[0] for row in rows], ["2018-09", "2019-01", "2018-12", None, None, None])  # 107 + 1911 = 2018; 108 + 1911 = 2019; a year of 1000 or more stands as it is
        self.assertEqual(rows[0][1:], ("5", "4", "4.5"))
        self.assertEqual(counts, {"files_read": 1, "raw_rows_whose_year_differs_from_the_year_in_the_file_name": 1, "raw_rows_without_the_five_columns": 1})
        self.assertEqual(probes.tw_raw_rows({"stat": "SIMULATED"}, "2018"), ([], {"files_read": 1, "files_whose_stat_is_not_OK_or_without_rows_list": 1}))

    def test_month_of_a_row_of_the_united_states_and_the_latest_date(self):
        document = {"Monthly Adjusted Time Series": {"2019-02-28": {"2. high": "9", "3. low": "7", "4. close": "8"}, "2019-02-27": {"2. high": "6", "3. low": "4", "4. close": "5"}, "SIMULATED": {}}}
        self.assertEqual(probes.us_raw_rows(document), [("2019-02", "6", "4", "5"), ("2019-02", "9", "7", "8"), (None, None, None, None)])
        self.assertEqual(probes.us_fields_by_month(document), {"2019-02": {"2. high": "9", "3. low": "7", "4. close": "8"}})

    def test_only_files_of_one_training_side_row_are_opened(self):
        opened = []

        def raw_rows_of_symbol(symbol):
            opened.append(symbol)
            return [("2018-06", "3", "2", "2.5")], {}

        classified = [("S1", "one_training_side_row", "E1"), ("S2", "not_training_side", None), ("S3", "not_in_the_entity_master", None), ("S4", "several_training_side_rows", None)]
        counts = probes.compute_raw_to_entries_of_jurisdiction(classified, {"E1": {"2018-06"}, "E9": {"2018-06", "2018-07"}}, 3, raw_rows_of_symbol, "1946-01", "2026-11")
        self.assertEqual(opened, ["S1"])
        self.assertEqual(counts["symbols_not_opened|not_training_side"], 1)
        self.assertEqual(counts["symbols_not_opened|not_in_the_entity_master"], 1)
        self.assertEqual(counts["symbols_not_opened|several_training_side_rows"], 1)
        self.assertEqual(counts["entries_companies_without_raw_files_that_were_read"], 1)
        self.assertEqual(counts["pairs_in_entries_but_not_expected"], 2)  # the two months of the company without raw files
        self.assertEqual(counts["pairs_expected_but_not_in_entries"], 0)
        self.assertEqual(counts["entries_rows_minus_rows_expected_in_entries"], 2)

    def test_companies_whose_raw_files_give_no_expected_month(self):
        # SIMULATED. S1: one usable month, in entries. S2: only a month with the lowest price 0, and no row in entries. S3: only a month without a closing price, and one row in entries. S4: one usable month, and no row in entries.
        raw = {"S1": [("2018-06", "3", "2", "2.5")], "S2": [("2018-06", "3", "0", "2.5")], "S3": [("2018-06", "3", "2", "")], "S4": [("2018-06", "3", "2", "2.5")]}
        classified = [(symbol, "one_training_side_row", "E" + symbol[1]) for symbol in sorted(raw)]
        counts = probes.compute_raw_to_entries_of_jurisdiction(classified, {"E1": {"2018-06"}, "E3": {"2018-06"}}, 2, lambda symbol: (raw[symbol], {}), "1946-01", "2026-11")
        self.assertEqual(counts["companies_whose_raw_files_were_read"], 4)
        self.assertEqual(counts["companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries"], 2)  # S2 and S3
        self.assertEqual(counts["companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries_and_that_have_no_row_in_entries"], 1)  # S2
        self.assertEqual(counts["companies_whose_raw_files_were_read_and_that_have_no_row_in_entries"], 2)  # S2 and S4
        self.assertEqual(counts["companies_whose_expected_months_equal_their_months_in_entries"], 2)  # S1, and S2 with two empty sets
        self.assertEqual(counts["entries_companies"], 2)
        self.assertEqual(counts["pairs_in_entries_but_not_expected"], 1)  # S3
        self.assertEqual(counts["pairs_expected_but_not_in_entries"], 1)  # S4

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        case = "jurisdiction=US"
        # Company A has 9 raw rows and company B has 3. After the window: 2026-12. Without usable prices: 2018-08 (no closing price) and 2018-09 (lowest price 0). 2019-02 has two dates.
        # Inside the window 11 rows; 1 does not stand for its month; 10 months; 2 of them without usable prices; 8 expected = the 5 + 3 rows of entries.
        expected = {
            "symbols_in_the_price_file_names": "3", "symbols_not_opened|not_training_side": "1", "companies_whose_monthly_file_was_not_read": "0", "companies_whose_raw_files_were_read": "2", "raw_rows": "12",
            "raw_rows_whose_month_lies_after_the_window_end": "1", "raw_rows_whose_month_lies_before_the_window_start": "0", "raw_rows_inside_the_window": "11",
            "raw_rows_without_usable_prices|not_a_number_or_missing": "1", "raw_rows_without_usable_prices|zero_or_negative": "1", "raw_rows_without_usable_prices_in_which_only_the_third_price_is_unusable": "1",
            "months_that_occur_more_than_once_for_one_company": "1", "raw_rows_inside_the_window_that_do_not_stand_for_their_month": "1", "months_inside_the_window": "10",
            "months_inside_the_window_whose_row_has_no_usable_prices|not_a_number_or_missing": "1", "months_inside_the_window_whose_row_has_no_usable_prices|zero_or_negative": "1",
            "rows_expected_in_entries": "8", "entries_rows": "8", "entries_rows_minus_rows_expected_in_entries": "0", "pairs_in_entries_but_not_expected": "0", "pairs_expected_but_not_in_entries": "0",
            "companies_whose_expected_months_equal_their_months_in_entries": "2", "entries_companies_without_raw_files_that_were_read": "0",
            "companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries": "0", "companies_whose_raw_files_were_read_and_give_no_row_expected_in_entries_and_that_have_no_row_in_entries": "0", "companies_whose_raw_files_were_read_and_that_have_no_row_in_entries": "0",
        }
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, case, quantity)], value, quantity)
        case = "jurisdiction=TW"
        # Company T: 4 files read, one of them without rows; 1 + 4 + 2 = 7 raw rows; 2018-09 has no usable price; 6 expected = the 6 rows of entries.
        expected = {
            "symbols_in_the_price_file_names": "3", "symbols_not_opened|not_training_side": "1", "symbols_not_opened|not_in_the_entity_master": "1", "files_read": "4", "files_not_read": "0", "files_whose_stat_is_not_OK_or_without_rows_list": "1",
            "raw_rows": "7", "raw_rows_whose_year_differs_from_the_year_in_the_file_name": "0", "raw_rows_without_usable_prices|not_a_number_or_missing": "1", "raw_rows_without_usable_prices|zero_or_negative": "0",
            "months_inside_the_window": "7", "rows_expected_in_entries": "6", "entries_rows": "6", "entries_rows_minus_rows_expected_in_entries": "0", "pairs_in_entries_but_not_expected": "0", "pairs_expected_but_not_in_entries": "0",
        }
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, case, quantity)], value, quantity)

    def test_planted_rows_of_entries_that_the_raw_files_do_not_give(self):
        def change(fixture):
            fixture["entries"].append(dict(row_of(fixture["entries"], entity_id=A, month="2019-02"), month="2026-12"))  # the raw row of 2026-12 lies after the window end
            fixture["entries"].append(dict(row_of(fixture["entries"], entity_id=A, month="2018-10"), month="2018-09"))  # the raw row of 2018-09 has the lowest price 0
            fixture["entries"].remove(row_of(fixture["entries"], entity_id=T, month="2018-12"))  # a usable raw row that entries lacks

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "raw_rows_whose_month_lies_after_the_window_end")], "1")
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "raw_rows_without_usable_prices|zero_or_negative")], "1")
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "pairs_in_entries_but_not_expected")], "2")
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "entries_rows_minus_rows_expected_in_entries")], "2")
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "companies_whose_expected_months_equal_their_months_in_entries")], "1")
        self.assertEqual(values[(self.PROBE, "jurisdiction=TW", "pairs_expected_but_not_in_entries")], "1")
        self.assertEqual(values[(self.PROBE, "jurisdiction=TW", "entries_rows_minus_rows_expected_in_entries")], "-1")

    def test_a_window_start_inside_the_data(self):
        code, values, _ = run_probe(self.PROBE, extra=("--window-start", "2018-11"))
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "raw_rows_whose_month_lies_before_the_window_start")], "3")  # company A: 2018-08, 2018-09, 2018-10
        self.assertEqual(values[(self.PROBE, "jurisdiction=US", "pairs_in_entries_but_not_expected")], "1")  # company A, 2018-10
        self.assertEqual(values[(self.PROBE, "jurisdiction=TW", "raw_rows_whose_month_lies_before_the_window_start")], "3")  # 2008-10, 2018-09, 2018-10


class Probe3SplitOnlyAdjustment(unittest.TestCase):
    PROBE = "split-only-adjustment"

    def test_split_events_and_the_factor(self):
        usable, counts = probes.usable_split_events({"data": [{"effective_date": "2019-01-02", "split_factor": "2.0000"}, {"effective_date": "2018-11-15", "split_factor": "1.0000"}, {"effective_date": "2018-06-15", "split_factor": "0"}, {"effective_date": "2018-06-15", "split_factor": "2:1"}, {"effective_date": "2018-06", "split_factor": "4"}, {"effective_date": "2020-03-02", "split_factor": "0.25"}]})
        self.assertEqual(usable, [("2019-01-02", 2.0), ("2020-03-02", 0.25)])
        self.assertEqual(counts, {"split_events_in_the_raw_splits_files": 6, "split_events_left_out|factor_equal_to_1": 1, "split_events_left_out|factor_not_above_0": 1, "split_events_left_out|factor_missing_or_not_a_number": 1, "split_events_left_out|effective_date_not_readable": 1, "split_events_used": 2})
        self.assertEqual(probes.cum_split_factor(usable, "2018-12"), 0.5)  # both events are after 2018-12: 2 × 0.25
        self.assertEqual(probes.cum_split_factor(usable, "2019-01"), 0.25)  # the event of 2019-01 is not after 2019-01
        self.assertEqual(probes.cum_split_factor(usable, "2020-03"), 1)

    def test_first_weekday_that_is_not_new_years_day(self):
        self.assertTrue(probes.is_on_first_weekday("2019-01-02"))  # 1 January 2019 is a Tuesday and does not count
        self.assertFalse(probes.is_on_first_weekday("2019-01-01"))
        self.assertTrue(probes.is_on_first_weekday("2018-12-03"))  # 1 December 2018 is a Saturday
        self.assertFalse(probes.is_on_first_weekday("2018-12-13"))
        self.assertTrue(probes.is_on_first_weekday("2022-01-03"))  # 1 January 2022 is a Saturday
        self.assertTrue(probes.is_on_first_weekday("2018-11-01"))  # a Thursday
        self.assertFalse(probes.is_on_first_weekday("2018-11-31"))  # no calendar date

    def test_tolerance_of_an_adjusted_price(self):
        self.assertTrue(probes.within_adjusted_tolerance(50.267650, 50.26765))
        self.assertTrue(probes.within_adjusted_tolerance(0.000002, 0.0000011))  # absolute difference 0.0000009
        self.assertFalse(probes.within_adjusted_tolerance(0.0000031, 0.000002))  # absolute difference 0.0000011
        self.assertTrue(probes.within_adjusted_tolerance(5000.004, 5000.0))  # relative difference 8e-7
        self.assertFalse(probes.within_adjusted_tolerance(5000.006, 5000.0))  # relative difference 1.2e-6

    def test_only_files_of_one_training_side_row_are_opened(self):
        opened = []

        def documents_of_symbol(symbol):
            opened.append(symbol)
            return {"Monthly Adjusted Time Series": {}}, {"data": []}

        counts, _largest = probes.compute_split_only_adjustment([("S1", "one_training_side_row", "E1"), ("S2", "not_training_side", None), ("S3", "not_in_the_entity_master", None)], {"E9": {"2018-06": {}}}, documents_of_symbol)
        self.assertEqual(opened, ["S1"])
        self.assertEqual(counts["companies_compared"], 1)
        self.assertEqual(counts["entries_rows_of_companies_without_a_raw_monthly_file_that_was_read"], 1)

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        case = "united_states"
        # 4 split events in the two files; the one with the factor 1 is left out; 3 are used, one of them (2017-05) outside the series. Split months of the series: A 2019-01 and B 2018-12, both flagged.
        # The provider's adjusted close equals raw close / cum in A 2019-02 and in the three months of B (4 rows). Dividends: A 2018-11 and B 2018-12.
        expected = {
            "symbols_in_the_price_file_names": "3", "symbols_not_opened|not_training_side": "1", "companies_compared": "2", "split_events_in_the_raw_splits_files": "4", "split_events_left_out|factor_equal_to_1": "1", "split_events_used": "3",
            "entries_rows_of_the_companies_compared": "8", "entries_rows_whose_month_is_not_in_the_raw_monthly_file": "0", "entries_rows_recomputed": "8",
            "raw_prices|rows_in_which_all_three_equal_the_raw_file": "8", "raw_prices|rows_in_which_at_least_one_differs_or_is_not_readable": "0",
            "cum_split_factor_to_latest|rows_equal_to_the_recomputed_value": "8", "cum_split_factor_to_latest|rows_that_differ_from_the_recomputed_value": "0",
            "adj_high|rows_equal_to_the_recomputed_value": "8", "adj_low|rows_equal_to_the_recomputed_value": "8", "adj_close|rows_equal_to_the_recomputed_value": "8", "adj_close|rows_that_differ_from_the_recomputed_value": "0",
            "rows_whose_stored_adj_close_equals_the_providers_adjusted_close_although_it_differs_from_raw_close_over_cum": "0", "rows_in_which_the_providers_adjusted_close_equals_raw_close_over_cum_so_the_two_cannot_be_told_apart": "4",
            "rows_of_months_with_a_dividend_amount_above_0_in_the_raw_file": "2", "rows_of_months_with_a_dividend_amount_above_0_whose_stored_adj_close_equals_raw_close_over_cum": "2",
            "split_events_used_whose_effective_month_is_not_in_the_companys_raw_monthly_series": "1", "split_months_of_the_raw_files_inside_the_companys_raw_monthly_series": "2", "split_months_of_the_raw_files_with_a_row_in_entries": "2",
            "split_months_of_the_raw_files_without_a_row_in_entries": "0", "entries_rows_with_has_split_in_month_yes": "2", "split_months_of_the_raw_files_with_a_row_in_entries_that_is_not_flagged": "0",
            "entries_rows_with_has_split_in_month_yes_without_a_split_event_in_the_raw_file": "0",
            "the_split_months_with_a_row_in_entries_and_the_rows_with_has_split_in_month_yes_are_the_same_set": "yes", "the_split_months_inside_the_raw_series_and_the_rows_with_has_split_in_month_yes_are_the_same_set": "yes",
            "split_months_with_a_row|intra_month_split_hl_contaminated=no": "1", "split_months_with_a_row|intra_month_split_hl_contaminated=no|every_effective_date_is_the_first_weekday_of_the_month": "1",
            "split_months_with_a_row|intra_month_split_hl_contaminated=no|an_effective_date_is_not_the_first_weekday_of_the_month": "0",
            "split_months_with_a_row|intra_month_split_hl_contaminated=yes": "1", "split_months_with_a_row|intra_month_split_hl_contaminated=yes|every_effective_date_is_the_first_weekday_of_the_month": "0",
            "split_months_with_a_row|intra_month_split_hl_contaminated=yes|an_effective_date_is_not_the_first_weekday_of_the_month": "1",
        }
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, case, quantity)], value, quantity)
        self.assertLess(float(values[(self.PROBE, case, "adj_close|largest_relative_difference")]), 1e-9)
        self.assertLess(float(values[(self.PROBE, case, "raw_prices|largest_absolute_difference")]), 1e-9)
        case = "taiwan_counts_from_entries_alone"
        self.assertEqual(values[(self.PROBE, case, "entries_rows")], "6")
        self.assertEqual(values[(self.PROBE, case, "entries_rows_with_has_split_in_month_yes")], "0")
        self.assertEqual(values[(self.PROBE, case, "entries_rows_with_intra_month_split_hl_contaminated_yes")], "0")
        self.assertEqual(values[(self.PROBE, case, "entries_rows_with_entry_hl_status=ok_full_month")], "6")
        self.assertEqual(values[(self.PROBE, case, "entries_rows_with_anchor_basis=prior_month_twse_split_only_vwap")], "6")

    def test_planted_adjusted_close_of_the_provider(self):
        def change(fixture):
            row_of(fixture["entries"], entity_id=A, month="2018-10")["adj_close"] = "49.111100"  # the provider's adjusted close of that month; raw close / cum is 50.26765

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        case = "united_states"
        self.assertEqual(values[(self.PROBE, case, "rows_whose_stored_adj_close_equals_the_providers_adjusted_close_although_it_differs_from_raw_close_over_cum")], "1")
        self.assertEqual(values[(self.PROBE, case, "adj_close|rows_that_differ_from_the_recomputed_value")], "1")
        self.assertEqual(values[(self.PROBE, case, "adj_close|rows_equal_to_the_recomputed_value")], "7")
        self.assertEqual(values[(self.PROBE, case, "adj_high|rows_equal_to_the_recomputed_value")], "8")
        # |49.1111 − 50.26765| / 50.26765 = 1.15655 / 50.26765 = 0.023008
        self.assertAlmostEqual(float(values[(self.PROBE, case, "adj_close|largest_relative_difference")]), 0.023008, places=5)

    def test_planted_split_month_that_is_not_flagged_and_other_faults(self):
        def change(fixture):
            row_of(fixture["entries"], entity_id=A, month="2019-01")["has_split_in_month"] = "no"  # a split month that is not flagged
            row_of(fixture["entries"], entity_id=T, month="2018-11")["has_split_in_month"] = "yes"  # Taiwan: counted from entries alone
            row_of(fixture["entries"], entity_id=A, month="2018-11")["cum_split_factor_to_latest"] = "1.00000000"  # the factor of the later split is missing
            row_of(fixture["entries"], entity_id=A, month="2018-12")["adj_high"] = "111.373700"  # the highest price was not divided
            row_of(fixture["entries"], entity_id=B, month="2019-01")["raw_low"] = "20.191800"  # differs from the raw file by 0.0001
            row_of(fixture["entries"], entity_id=B, month="2018-11")["has_split_in_month"] = "yes"  # flagged without an event
            row_of(fixture["entries"], entity_id=B, month="2018-12")["intra_month_split_hl_contaminated"] = "no"  # a split inside the month that is not marked as contaminated

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        case = "united_states"
        self.assertEqual(values[(self.PROBE, case, "split_months_of_the_raw_files_with_a_row_in_entries_that_is_not_flagged")], "1")
        self.assertEqual(values[(self.PROBE, case, "entries_rows_with_has_split_in_month_yes_without_a_split_event_in_the_raw_file")], "1")
        self.assertEqual(values[(self.PROBE, case, "the_split_months_with_a_row_in_entries_and_the_rows_with_has_split_in_month_yes_are_the_same_set")], "no")
        self.assertEqual(values[(self.PROBE, case, "cum_split_factor_to_latest|rows_that_differ_from_the_recomputed_value")], "1")
        self.assertEqual(values[(self.PROBE, case, "cum_split_factor_to_latest|largest_relative_difference")], "5.000e-01")  # |1 − 2| / 2
        self.assertEqual(values[(self.PROBE, case, "adj_high|rows_that_differ_from_the_recomputed_value")], "1")
        self.assertEqual(values[(self.PROBE, case, "adj_high|largest_relative_difference")], "1.000e+00")  # |111.3737 − 55.68685| / 55.68685
        self.assertEqual(values[(self.PROBE, case, "raw_prices|rows_in_which_at_least_one_differs_or_is_not_readable")], "1")
        self.assertEqual(values[(self.PROBE, case, "raw_prices|largest_absolute_difference")], "1.000e-04")
        self.assertEqual(values[(self.PROBE, case, "split_months_with_a_row|intra_month_split_hl_contaminated=no")], "2")
        self.assertEqual(values[(self.PROBE, case, "split_months_with_a_row|intra_month_split_hl_contaminated=no|an_effective_date_is_not_the_first_weekday_of_the_month")], "1")
        self.assertEqual(values[(self.PROBE, "taiwan_counts_from_entries_alone", "entries_rows_with_has_split_in_month_yes")], "1")

    def test_a_split_month_without_a_row_in_entries(self):
        def change(fixture):
            fixture["us_splits"]["SIMQA"].append({"effective_date": "2018-09-04", "split_factor": "1.5000"})  # 2018-09 is in the raw series (lowest price 0) and not in entries

        code, values, _ = run_probe(self.PROBE, change)
        case = "united_states"
        self.assertEqual(values[(self.PROBE, case, "split_months_of_the_raw_files_without_a_row_in_entries")], "1")
        self.assertEqual(values[(self.PROBE, case, "the_split_months_with_a_row_in_entries_and_the_rows_with_has_split_in_month_yes_are_the_same_set")], "yes")
        self.assertEqual(values[(self.PROBE, case, "the_split_months_inside_the_raw_series_and_the_rows_with_has_split_in_month_yes_are_the_same_set")], "no")
        self.assertEqual(values[(self.PROBE, case, "cum_split_factor_to_latest|rows_equal_to_the_recomputed_value")], "8")  # the new event is before every month of entries


class Probe4Targets(unittest.TestCase):
    PROBE = "targets"

    def test_recomputation_by_hand(self):
        targets, bound = probes.recompute_targets(200.0, 50.0, 100.0)
        self.assertAlmostEqual(targets["y_high"], 0.693147180559945, places=14)  # ln 2
        self.assertAlmostEqual(targets["y_low"], -0.693147180559945, places=14)  # ln 0.5
        self.assertAlmostEqual(targets["m_direction"], 0.0, places=14)
        self.assertAlmostEqual(targets["w_gap"], 1.386294361119891, places=14)  # ln 4
        self.assertAlmostEqual(bound, 2e-8 + 1e-6 * (0.005 + 0.02 + 0.02), places=18)  # 6.5e-8
        for prices in ((None, 50.0, 100.0), (200.0, 0.0, 100.0), (200.0, 50.0, -1.0)):
            self.assertIsNone(probes.recompute_targets(*prices))

    def test_pair_roles_by_hand(self):
        cases = [
            ("2018-11", "2018-12", 1, "2018-12", "in_cutoff_train_pair"), ("2018-12", "2019-01", 1, "2018-12", "crossing_boundary_excluded"), ("2019-01", "2019-02", 1, "2018-12", "post_cutoff_future_pair"),
            ("2018-10", "2023-10", 60, "2022-12", "h60_unavailable_2022_cutoff"), ("2010-01", "2015-01", 60, "2022-12", "h60_unavailable_2022_cutoff"), ("2018-10", "2023-10", 60, "2018-12", "crossing_boundary_excluded"),
            ("2019-01", "2024-01", 60, "2018-12", "post_cutoff_future_pair"), ("2010-01", "2015-01", 60, "2018-12", "in_cutoff_train_pair"), ("2022-12", "2023-12", 12, "2022-12", "crossing_boundary_excluded"), ("2021-12", "2022-12", 12, "2022-12", "in_cutoff_train_pair"),
        ]
        for buy_month, sell_month, horizon, cutoff, role in cases:
            self.assertEqual(probes.pair_role(buy_month, sell_month, horizon, cutoff), role, (buy_month, horizon, cutoff))

    def test_periods(self):
        cutoffs = ["2018-12", "2022-12"]
        self.assertEqual(probes.period_label("2018-12", cutoffs), "month_at_or_before_2018-12")
        self.assertEqual(probes.period_label("2019-01", cutoffs), "month_from_2019-01_to_2022-12")
        self.assertEqual(probes.period_label("2022-12", cutoffs), "month_from_2019-01_to_2022-12")
        self.assertEqual(probes.period_label("2023-01", cutoffs), "month_after_2022-12")

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        # Tier1: 9 observed rows (A 4, B 1, T 4), all recomputed inside the bound.
        for case, rows in (("tier1|all", "9"), ("tier1|jurisdiction=US", "5"), ("tier1|jurisdiction=TW", "4")):
            self.assertEqual(values[(self.PROBE, case, "rows_with_target_status_observed_full_month")], rows)
            self.assertEqual(values[(self.PROBE, case, "rows_whose_row_of_entries_is_missing")], "0")
            self.assertEqual(values[(self.PROBE, case, "rows_recomputed")], rows)
            for name in ("y_high", "y_low", "m_direction", "w_gap"):
                self.assertEqual(values[(self.PROBE, case, f"{name}|rows_inside_the_bound")], rows)
                self.assertEqual(values[(self.PROBE, case, f"{name}|rows_outside_the_bound")], "0")
                self.assertLess(float(values[(self.PROBE, case, f"{name}|largest_absolute_difference")]), 1.1e-8)
            self.assertEqual(values[(self.PROBE, case, "rows_with_stored_w_gap_below_0")], "0")
            self.assertEqual(values[(self.PROBE, case, "rows_with_stored_w_gap_equal_to_0")], "0")
            self.assertEqual(values[(self.PROBE, case, "rows_with_stored_w_gap_above_0")], rows)
            self.assertEqual(values[(self.PROBE, case, "anchor_of_the_joined_row_of_entries|anchor_equals_the_adj_close_of_the_month_before")], rows)
        case = "tier1|all"
        self.assertEqual(values[(self.PROBE, case, "rows_with_target_status=observed_full_month")], "9")
        self.assertEqual(values[(self.PROBE, case, "rows_with_target_status=target_missing_prior_month_anchor")], "4")
        self.assertEqual(values[(self.PROBE, case, "rows_with_target_status=target_intra_month_split_unadjusted_hl")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status=target_missing_prior_month_anchor")], "0")
        self.assertEqual(values[(self.PROBE, case, "rows_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status=target_intra_month_split_unadjusted_hl")], "0")
        # Role columns: 9 rows at or before 2018-12 (A 3, B 2, T 4) and 5 rows of 2019.
        self.assertEqual(values[(self.PROBE, case, "rows_with_cutoff_2018_role=in_cutoff_train_months")], "9")
        self.assertEqual(values[(self.PROBE, case, "rows_with_cutoff_2018_role=in_cutoff_train_months|month_at_or_before_2018-12")], "9")
        self.assertEqual(values[(self.PROBE, case, "rows_with_cutoff_2018_role=future_post_cutoff_months|month_from_2019-01_to_2022-12")], "5")
        self.assertEqual(values[(self.PROBE, case, "rows_with_cutoff_2022_role=in_cutoff_train_months")], "14")
        self.assertEqual(values[(self.PROBE, case, "rows_with_closed_until_precovid_selection=yes|month_from_2019-01_to_2022-12")], "5")
        self.assertEqual(values[(self.PROBE, case, "rows_with_closed_until_precovid_selection=no|month_at_or_before_2018-12")], "9")
        # The anchor over all rows of entries: 10 rows equal the adjusted close of the month before (A 4, B 2, T 4); 4 rows have no row for the month before and an empty anchor.
        self.assertEqual(values[(self.PROBE, "entries|all_rows", "anchor_equals_the_adj_close_of_the_month_before")], "10")
        self.assertEqual(values[(self.PROBE, "entries|all_rows", "anchor_differs_from_the_adj_close_of_the_month_before")], "0")
        self.assertEqual(values[(self.PROBE, "entries|all_rows", "no_row_for_the_month_before|anchor_empty")], "4")
        self.assertEqual(values[(self.PROBE, "entries|all_rows", "no_row_for_the_month_before|anchor_not_empty")], "0")
        self.assertEqual(values[(self.PROBE, "entries|jurisdiction=TW", "anchor_equals_the_adj_close_of_the_month_before")], "4")
        # lag1_w_gap: non-empty where the row of the month before is observed: A 2018-12, 2019-01, 2019-02 and T 2018-12, 2019-01, 2019-02.
        case = "tier1|lag1_w_gap"
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap")], "6")
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap|equal_to_the_stored_w_gap_of_the_month_before")], "6")
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap|different_from_the_stored_w_gap_of_the_month_before")], "0")
        self.assertEqual(values[(self.PROBE, case, "rows_with_an_empty_lag1_w_gap|the_row_of_the_month_before_is_missing_or_has_an_empty_w_gap")], "8")
        self.assertEqual(values[(self.PROBE, case, "rows_with_an_empty_lag1_w_gap|the_row_of_the_month_before_has_a_stored_w_gap")], "0")
        self.assertEqual(values[(self.PROBE, "tier1|calendar", "rows_whose_role_columns_equal_those_of_the_calendar")], "14")
        self.assertEqual(values[(self.PROBE, "tier1|calendar", "rows_with_a_role_column_that_differs_from_the_calendar")], "0")
        # Tier2, horizon 1: 9 observed (A 4, B 1, T 4), 4 without a row for the sell month, 1 whose sell month has the split inside it. Horizon 60: 14 without a row for the sell month.
        for case, rows in (("tier2|horizon=1|all", "9"), ("tier2|horizon=1|jurisdiction=US", "5"), ("tier2|horizon=1|jurisdiction=TW", "4")):
            self.assertEqual(values[(self.PROBE, case, "rows_with_target_status_observed_full_month")], rows)
            self.assertEqual(values[(self.PROBE, case, "rows_recomputed")], rows)
            for name in ("y_high", "y_low", "m_direction", "w_gap"):
                self.assertEqual(values[(self.PROBE, case, f"{name}|rows_inside_the_bound")], rows)
                self.assertEqual(values[(self.PROBE, case, f"{name}|rows_outside_the_bound")], "0")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "rows_with_target_status=target_delisted_during_hold")], "4")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "rows_with_target_status=target_intra_month_split_unadjusted_hl")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=60|all", "rows_with_target_status=target_delisted_during_hold")], "14")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=60|all", "rows_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status=target_delisted_during_hold")], "0")
        self.assertEqual(values[(self.PROBE, "tier2|all_rows", "rows_whose_sell_month_is_buy_month_plus_horizon_months")], "28")
        self.assertEqual(values[(self.PROBE, "tier2|all_rows", "rows_whose_sell_month_is_not_buy_month_plus_horizon_months")], "0")
        for cutoff in ("2018-12", "2022-12"):
            self.assertEqual(values[(self.PROBE, f"tier2|cutoff={cutoff}", "rows_whose_stored_role_equals_the_recomputed_role")], "28")
            self.assertEqual(values[(self.PROBE, f"tier2|cutoff={cutoff}", "rows_whose_stored_role_differs_from_the_recomputed_role")], "0")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2022-12", "rows_with_stored_role=h60_unavailable_2022_cutoff")], "14")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2022-12", "rows_with_stored_role=in_cutoff_train_pair")], "14")
        # Cutoff 2018-12, horizon 1: the sell month is at or before 2018-12 for the buy months 2008-10, 2018-10, 2018-11 (A 2, B 1, T 3 = 6 rows); the buy month 2018-12 crosses (3 rows); buy months of 2019 are after it (5 rows).
        # Horizon 60: the buy months up to 2018-12 cross (9 rows) except T 2008-10, whose sell month 2013-10 is before the cutoff (so 8 cross and 1 is inside); buy months of 2019 are after it (5 rows).
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2018-12", "rows_with_stored_role=in_cutoff_train_pair")], "7")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2018-12", "rows_with_stored_role=crossing_boundary_excluded")], "11")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2018-12", "rows_with_stored_role=post_cutoff_future_pair")], "10")

    def test_planted_targets_that_do_not_match(self):
        def change(fixture):
            row = row_of(fixture["tier1"], entity_id=A, month="2018-11")
            row["y_high"] = f"{float(row['y_high']) + 0.001:.8f}"  # outside the bound, which is about 1e-7 here
            row = row_of(fixture["tier1"], entity_id=T, month="2018-12")
            row["w_gap"] = "-0.01000000"  # a gap below 0
            row_of(fixture["tier1"], entity_id=T, month="2019-01")["w_gap"] = "0.00000000"  # a gap of 0 that the prices do not give
            row_of(fixture["tier1"], entity_id=B, month="2018-12")["y_low"] = "0.12345678"  # a target in a row that is not observed
            row_of(fixture["tier1"], entity_id=A, month="2019-01")["lag1_w_gap"] = "0.99999999"  # not the gap of the month before
            row_of(fixture["tier1"], entity_id=B, month="2018-12")["lag1_w_gap"] = "0.5"  # the row of the month before (B 2018-11) has an empty gap
            row_of(fixture["tier1"], entity_id=T, month="2008-10")["lag1_w_gap"] = "0.5"  # no row for the month before
            row_of(fixture["tier1"], entity_id=A, month="2018-10")["cutoff_2018_role"] = "future_post_cutoff_months"  # differs from the calendar
            row_of(fixture["entries"], entity_id=A, month="2019-02")["adj_anchor_prior_close"] = "55.267650"  # the adjusted close of 2018-12, not of 2019-01 (56.5353)
            row = row_of(fixture["tier2"], entity_id=A, buy_month="2018-11", horizon_months="1")
            row["m_direction"] = f"{float(row['m_direction']) - 0.5:.8f}"

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        case = "tier1|all"
        self.assertEqual(values[(self.PROBE, case, "y_high|rows_outside_the_bound")], "2")  # the planted one of A 2018-11, and A 2019-02 whose anchor in entries was changed
        self.assertEqual(values[(self.PROBE, case, "y_high|rows_inside_the_bound")], "7")  # 9 observed less those 2
        self.assertEqual(values[(self.PROBE, case, "y_low|rows_outside_the_bound")], "1")  # A 2019-02
        self.assertAlmostEqual(float(values[(self.PROBE, case, "y_high|largest_absolute_difference")]), max(0.001, math.log(56.5353 / 55.26765)), places=5)  # the changed anchor moves y_high of A 2019-02 by ln(56.5353 / 55.26765) = 0.02268; the output has 4 significant digits
        self.assertEqual(values[(self.PROBE, case, "w_gap|rows_outside_the_bound")], "2")  # the two planted gaps; the changed anchor moves y_high and y_low alike and leaves the gap
        self.assertEqual(values[(self.PROBE, case, "m_direction|rows_outside_the_bound")], "1")  # A 2019-02
        self.assertEqual(values[(self.PROBE, case, "rows_with_stored_w_gap_below_0")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_stored_w_gap_equal_to_0")], "1")
        self.assertEqual(values[(self.PROBE, "tier1|jurisdiction=TW", "rows_with_stored_w_gap_below_0")], "1")
        self.assertEqual(values[(self.PROBE, "tier1|jurisdiction=US", "rows_with_stored_w_gap_below_0")], "0")
        self.assertEqual(values[(self.PROBE, case, "rows_that_hold_a_non_empty_y_high_y_low_m_direction_or_w_gap|target_status=target_intra_month_split_unadjusted_hl")], "1")
        self.assertEqual(values[(self.PROBE, "entries|all_rows", "anchor_differs_from_the_adj_close_of_the_month_before")], "1")
        self.assertEqual(values[(self.PROBE, "entries|all_rows", "anchor_equals_the_adj_close_of_the_month_before")], "9")
        self.assertAlmostEqual(float(values[(self.PROBE, "entries|all_rows", "largest_relative_difference_between_the_anchor_and_the_adj_close_of_the_month_before")]), (56.5353 - 55.26765) / 56.5353, places=5)
        self.assertEqual(values[(self.PROBE, case, "anchor_of_the_joined_row_of_entries|anchor_differs_from_the_adj_close_of_the_month_before")], "1")
        case = "tier1|lag1_w_gap"
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap")], "8")
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap|different_from_the_stored_w_gap_of_the_month_before")], "3")  # the planted one of A 2019-01, and T 2019-01 and T 2019-02, whose months before got the planted gaps
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap|equal_to_the_stored_w_gap_of_the_month_before")], "3")  # A 2018-12, A 2019-02, T 2018-12
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap|the_row_of_the_month_before_has_an_empty_w_gap")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_lag1_w_gap|the_row_of_the_month_before_is_missing")], "1")
        self.assertEqual(values[(self.PROBE, "tier1|calendar", "rows_with_a_role_column_that_differs_from_the_calendar")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "m_direction|rows_outside_the_bound")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "m_direction|largest_absolute_difference")], "5.000e-01")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "y_high|rows_outside_the_bound")], "0")

    def test_planted_pair_role_and_sell_month(self):
        def change(fixture):
            row_of(fixture["tier2"], entity_id=A, buy_month="2018-12", horizon_months="1")["cutoff_2018_pair_role"] = "in_cutoff_train_pair"  # the sell month 2019-01 is after the cutoff: the pair crosses
            row_of(fixture["tier2"], entity_id=T, buy_month="2018-10", horizon_months="60")["cutoff_2022_pair_role"] = "crossing_boundary_excluded"  # horizon 60 at the cutoff 2022-12
            row_of(fixture["tier2"], entity_id=B, buy_month="2019-01", horizon_months="1")["sell_month"] = "2019-03"  # two months after the buy month; the role columns stay as they were
            fixture["tier2"].remove(row_of(fixture["tier2"], entity_id=T, buy_month="2019-02", horizon_months="60"))
            row_of(fixture["entries"], entity_id=T, month="2018-11")["adj_close"] = ""  # the anchor of the pair T 2018-11 -> 2018-12 is missing

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2018-12", "rows_whose_stored_role_differs_from_the_recomputed_role")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2018-12", "rows_that_differ|stored=in_cutoff_train_pair|recomputed=crossing_boundary_excluded")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2018-12", "rows_whose_stored_role_equals_the_recomputed_role")], "26")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2022-12", "rows_whose_stored_role_differs_from_the_recomputed_role")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|cutoff=2022-12", "rows_that_differ|stored=crossing_boundary_excluded|recomputed=h60_unavailable_2022_cutoff")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|all_rows", "rows_whose_sell_month_is_not_buy_month_plus_horizon_months")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|all_rows", "rows_whose_sell_month_is_buy_month_plus_horizon_months")], "26")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "rows_not_recomputed_because_a_price_of_the_rows_of_entries_is_missing_or_not_above_0")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|horizon=1|all", "rows_recomputed")], "8")

    def test_a_missing_column_is_named_and_the_rest_is_counted(self):
        code, values, _ = run_probe(self.PROBE, tier1_columns=tuple(column for column in TIER1_COLUMNS if column not in ("w_gap", "lag1_w_gap")))
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "tier1|not_run", "column_missing")], "tier1:lag1_w_gap,tier1:w_gap")
        self.assertEqual(values[(self.PROBE, "tier2|all_rows", "rows_whose_sell_month_is_buy_month_plus_horizon_months")], "28")


class Probe5InputTiming(unittest.TestCase):
    PROBE = "input-timing"

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        # Tier2: the macro period end is the month before the buy month in all 28 rows; the fund period end is three months before it in the 16 rows of the United States.
        self.assertEqual(values[(self.PROBE, "tier2|macro", "rows_with_a_non_empty_macro_input_period_end")], "28")
        self.assertEqual(values[(self.PROBE, "tier2|macro", "rows_whose_macro_input_period_end_is_later_than_buy_month")], "0")
        self.assertEqual(values[(self.PROBE, "tier2|macro", "smallest_number_of_months_from_macro_input_period_end_to_buy_month")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|fund", "rows_with_a_non_empty_fund_input_period_end")], "16")
        self.assertEqual(values[(self.PROBE, "tier2|fund", "rows_whose_fund_input_period_end_is_later_than_buy_month")], "0")
        self.assertEqual(values[(self.PROBE, "tier2|fund", "smallest_number_of_months_from_fund_input_period_end_to_buy_month")], "3")
        self.assertEqual(values[(self.PROBE, "tier2|fund", "largest_number_of_months_from_fund_input_period_end_to_buy_month")], "3")
        # Tier1, macro, cutoff 2018-12: 9 rows at or before the cutoff; one of them (A 2018-12) has a period end of 2019-01 and is masked.
        case = "tier1|macro|cutoff=2018-12"
        prefix = "rows_with_month_at_or_before_the_cutoff_and_a_non_empty_macro_input_period_end|period_end_later_than_the_cutoff="
        self.assertEqual(values[(self.PROBE, case, prefix + "yes|macro_tier1_masked_2018_equals_period_ends_after_cutoff=yes")], "1")
        self.assertEqual(values[(self.PROBE, case, prefix + "yes|macro_tier1_masked_2018_equals_period_ends_after_cutoff=no")], "0")
        self.assertEqual(values[(self.PROBE, case, prefix + "no|macro_tier1_masked_2018_equals_period_ends_after_cutoff=yes")], "0")
        self.assertEqual(values[(self.PROBE, case, prefix + "no|macro_tier1_masked_2018_equals_period_ends_after_cutoff=no")], "8")
        self.assertEqual(values[(self.PROBE, case, "rows_with_month_after_the_cutoff")], "5")
        self.assertEqual(values[(self.PROBE, case, "rows_with_month_after_the_cutoff_whose_macro_tier1_masked_2018_is_not_no")], "0")
        self.assertEqual(values[(self.PROBE, case, "rows_with_macro_tier1_masked_2018=no")], "13")
        case = "tier1|macro|cutoff=2022-12"
        self.assertEqual(values[(self.PROBE, case, "rows_with_month_at_or_before_the_cutoff_and_a_non_empty_macro_input_period_end|period_end_later_than_the_cutoff=no|macro_tier1_masked_2022_equals_period_ends_after_cutoff=no")], "14")
        case = "tier1|fund|cutoff=2018-12"  # the rows of the United States at or before 2018-12: A 3, B 2
        self.assertEqual(values[(self.PROBE, case, "rows_with_month_at_or_before_the_cutoff_and_a_non_empty_fund_input_period_end|period_end_later_than_the_cutoff=no|fund_tier1_masked_2018_equals_period_ends_after_cutoff=no")], "5")
        self.assertEqual(values[(self.PROBE, "tier1|macro", "rows_whose_macro_input_period_end_is_later_than_month")], "1")
        self.assertEqual(values[(self.PROBE, "tier1|fund", "rows_whose_fund_input_period_end_is_later_than_month")], "0")

    def test_planted_period_ends_and_a_missing_mask(self):
        def change(fixture):
            row_of(fixture["tier2"], entity_id=A, buy_month="2018-11", horizon_months="1")["fund_input_period_end"] = "2018-12"  # one month after the buy month
            row_of(fixture["tier2"], entity_id=T, buy_month="2018-11", horizon_months="60")["macro_input_period_end"] = "2019-05"  # six months after the buy month
            row_of(fixture["tier1"], entity_id=B, month="2018-11")["fund_input_period_end"] = "2019-03"  # after the cutoff 2018-12, and the mask column says `no`: a missing mask
            row_of(fixture["tier1"], entity_id=A, month="2019-01")["macro_tier1_masked_2018"] = "period_ends_after_cutoff"  # a mask in a month after the cutoff
            row_of(fixture["tier1"], entity_id=T, month="2018-10")["macro_tier1_masked_2018"] = "period_ends_after_cutoff"  # a mask although the period end 2018-09 is not after the cutoff

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "tier2|fund", "rows_whose_fund_input_period_end_is_later_than_buy_month")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|fund", "smallest_number_of_months_from_fund_input_period_end_to_buy_month")], "-1")
        self.assertEqual(values[(self.PROBE, "tier2|macro", "rows_whose_macro_input_period_end_is_later_than_buy_month")], "1")
        self.assertEqual(values[(self.PROBE, "tier2|macro", "smallest_number_of_months_from_macro_input_period_end_to_buy_month")], "-6")
        case = "tier1|fund|cutoff=2018-12"
        prefix = "rows_with_month_at_or_before_the_cutoff_and_a_non_empty_fund_input_period_end|period_end_later_than_the_cutoff="
        self.assertEqual(values[(self.PROBE, case, prefix + "yes|fund_tier1_masked_2018_equals_period_ends_after_cutoff=no")], "1")
        self.assertEqual(values[(self.PROBE, case, prefix + "no|fund_tier1_masked_2018_equals_period_ends_after_cutoff=no")], "4")
        case = "tier1|macro|cutoff=2018-12"
        self.assertEqual(values[(self.PROBE, case, "rows_with_month_after_the_cutoff_whose_macro_tier1_masked_2018_is_not_no")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_month_at_or_before_the_cutoff_and_a_non_empty_macro_input_period_end|period_end_later_than_the_cutoff=no|macro_tier1_masked_2018_equals_period_ends_after_cutoff=yes")], "1")


class Probe6Flags(unittest.TestCase):
    PROBE = "flags"

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        case = "entries|twse_oct2008_down_limit_3_5pct"
        self.assertEqual(values[(self.PROBE, case, "rows_with_jurisdiction_TW_and_month_2008-10")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_the_flag_yes")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_jurisdiction_TW_and_month_2008-10_without_the_flag_yes")], "0")
        self.assertEqual(values[(self.PROBE, case, "rows_with_the_flag_yes_that_are_not_jurisdiction_TW_and_month_2008-10")], "0")
        case = "entries|asc842"  # company A adopted in 2019: its 2 months of 2019 are active; its 3 months of 2018 and the 3 months of company B are not
        self.assertEqual(values[(self.PROBE, case, "rows_with_asc842_active_in_month=yes|jurisdiction=US")], "2")
        self.assertEqual(values[(self.PROBE, case, "rows_with_asc842_active_in_month=no|jurisdiction=US")], "6")
        self.assertEqual(values[(self.PROBE, case, "rows_with_asc842_active_in_month=not_applicable|jurisdiction=TW")], "6")
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_asc842_adopted_fy")], "5")
        self.assertEqual(values[(self.PROBE, case, "rows_with_a_non_empty_asc842_adopted_fy_in_which_year_of_the_month_at_or_after_the_adopted_year_disagrees_with_asc842_active_in_month_yes")], "0")
        self.assertEqual(values[(self.PROBE, case, "distinct_US_companies")], "2")
        self.assertEqual(values[(self.PROBE, case, "distinct_US_companies_with_an_adoption_year")], "1")
        self.assertEqual(values[(self.PROBE, case, "distinct_US_companies_without_an_adoption_year")], "1")
        self.assertEqual(values[(self.PROBE, case, "distinct_US_companies_with_asc842_adopted_fy=2019")], "1")
        self.assertEqual(values[(self.PROBE, "entries|filer_status|cutoff=2018-12", "distinct_US_companies_with_filer_status_2018_hist=domestic")], "2")
        self.assertEqual(values[(self.PROBE, "entries|filer_status|cutoff=2022-12", "distinct_companies_with_filer_status_diff_vs_2026_2022=yes")], "0")
        case = "entries|entry_hl_status"
        self.assertEqual(values[(self.PROBE, case, "rows_with_entry_hl_status=ok_full_month|jurisdiction=US")], "7")
        self.assertEqual(values[(self.PROBE, case, "rows_with_entry_hl_status=intra_month_split_unadjusted_hl|jurisdiction=US")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_entry_hl_status=ok_full_month|jurisdiction=TW")], "6")
        counted = {
            "entries_monthly_total": "14", "tier1_rows_total": "14", "tier2_rows_total": "28", "intra_month_split_hl_flagged": "1", "twse_oct2008_flagged_rows": "1", "train_companies_aligned": "3", "tw_companies_aligned": "1", "us_companies_aligned": "2",
            "tier1_by_target_status|observed_full_month": "9", "tier1_by_target_status|target_missing_prior_month_anchor": "4", "tier1_by_target_status|target_intra_month_split_unadjusted_hl": "1",
            "tier2_by_target_status|observed_full_month": "9", "tier2_by_target_status|target_intra_month_split_unadjusted_hl": "1", "tier2_by_target_status|target_delisted_during_hold": "18",
        }
        for key, number in counted.items():
            self.assertEqual(values[(self.PROBE, f"summary|{key}", "number_in_the_summary_file")], number, key)
            self.assertEqual(values[(self.PROBE, f"summary|{key}", "number_counted_in_the_tables")], number, key)
            self.assertEqual(values[(self.PROBE, f"summary|{key}", "equal")], "yes", key)
        self.assertEqual(sum(1 for key in values if key[0] == self.PROBE and key[2] == "equal"), len(counted))

    def test_planted_flags_in_the_wrong_rows_and_a_summary_that_differs(self):
        def change(fixture):
            row_of(fixture["entries"], entity_id=T, month="2018-10")["twse_oct2008_down_limit_3_5pct"] = "yes"  # a flag in the wrong month
            row_of(fixture["entries"], entity_id=A, month="2018-11")["twse_oct2008_down_limit_3_5pct"] = "yes"  # a flag in the wrong jurisdiction
            row_of(fixture["entries"], entity_id=T, month="2008-10")["twse_oct2008_down_limit_3_5pct"] = "no"  # the flag is missing where it belongs
            row_of(fixture["entries"], entity_id=A, month="2018-12")["asc842_active_in_month"] = "yes"  # active before the adopted year 2019
            row_of(fixture["entries"], entity_id=A, month="2019-02")["asc842_active_in_month"] = "no"  # not active in the adopted year
            row_of(fixture["entries"], entity_id=B, month="2019-01")["filer_status_diff_vs_2026_2018"] = "yes"
            row_of(fixture["entries"], entity_id=B, month="2018-11")["filer_status_2022_hist"] = "foreign"  # company B then has two values of the column
            fixture["summary"]["entries_monthly_total"] = 15
            fixture["summary"]["tier2_by_target_status"]["target_delisted_during_hold"] = 17
            fixture["summary"]["tier2_by_target_status"]["target_sell_month_beyond_window"] = 1  # a status of the summary that no row has
            del fixture["summary"]["us_companies_aligned"]
            row_of(fixture["tier1"], entity_id=A, month="2019-02")["target_status"] = "SIMULATED status that the summary lacks"

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        case = "entries|twse_oct2008_down_limit_3_5pct"
        self.assertEqual(values[(self.PROBE, case, "rows_with_the_flag_yes")], "2")
        self.assertEqual(values[(self.PROBE, case, "rows_with_jurisdiction_TW_and_month_2008-10_without_the_flag_yes")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_the_flag_yes_that_are_not_jurisdiction_TW_and_month_2008-10")], "2")
        self.assertEqual(values[(self.PROBE, "entries|asc842", "rows_with_a_non_empty_asc842_adopted_fy_in_which_year_of_the_month_at_or_after_the_adopted_year_disagrees_with_asc842_active_in_month_yes")], "2")
        self.assertEqual(values[(self.PROBE, "entries|filer_status|cutoff=2018-12", "distinct_companies_with_filer_status_diff_vs_2026_2018=yes")], "1")
        self.assertEqual(values[(self.PROBE, "entries|filer_status|cutoff=2022-12", "distinct_US_companies_with_filer_status_2022_hist=foreign")], "1")
        self.assertEqual(values[(self.PROBE, "entries|filer_status|cutoff=2022-12", "distinct_US_companies_with_filer_status_2022_hist=domestic")], "2")
        self.assertEqual(values[(self.PROBE, "summary|entries_monthly_total", "equal")], "no")
        self.assertEqual(values[(self.PROBE, "summary|twse_oct2008_flagged_rows", "number_counted_in_the_tables")], "2")
        self.assertEqual(values[(self.PROBE, "summary|twse_oct2008_flagged_rows", "equal")], "no")
        self.assertEqual(values[(self.PROBE, "summary|us_companies_aligned", "number_in_the_summary_file")], "key absent")
        self.assertEqual(values[(self.PROBE, "summary|us_companies_aligned", "equal")], "no")
        self.assertEqual(values[(self.PROBE, "summary|tier2_by_target_status|target_delisted_during_hold", "equal")], "no")
        self.assertEqual(values[(self.PROBE, "summary|tier2_by_target_status|target_sell_month_beyond_window", "number_counted_in_the_tables")], "0")
        self.assertEqual(values[(self.PROBE, "summary|tier2_by_target_status|target_sell_month_beyond_window", "equal")], "no")
        self.assertEqual(values[(self.PROBE, "summary|tier1_by_target_status|SIMULATED status that the summary lacks", "number_in_the_summary_file")], "key absent")
        self.assertEqual(values[(self.PROBE, "summary|tier1_by_target_status|observed_full_month", "number_counted_in_the_tables")], "8")
        self.assertEqual(values[(self.PROBE, "summary|tier1_by_target_status|observed_full_month", "equal")], "no")
        self.assertEqual(values[(self.PROBE, "summary|tier1_rows_total", "equal")], "yes")


class Probe7FilerStatus(unittest.TestCase):
    PROBE = "filer-status"

    def test_classes(self):
        self.assertEqual(probes.filer_status_comparison_class({"domestic"}, "domestic")[0], "stored_equals_recomputed_both_known")
        self.assertEqual(probes.filer_status_comparison_class({"domestic"}, "mixed_domestic_foreign"), ("both_known_and_differ", "domestic", "mixed_domestic_foreign"))
        self.assertEqual(probes.filer_status_comparison_class({"unknown"}, "foreign")[0], "stored_unknown_and_recomputed_known")
        self.assertEqual(probes.filer_status_comparison_class({"foreign"}, ""), ("stored_known_and_recomputed_unknown", "foreign", "unknown"))
        self.assertEqual(probes.filer_status_comparison_class({"unknown"}, "")[0], "both_unknown")
        self.assertEqual(probes.filer_status_comparison_class({"domestic", "foreign"}, "domestic")[0], "stored_value_is_another_word_or_differs_between_the_rows_of_the_company")
        self.assertEqual(probes.filer_status_comparison_class({"SIMULATED word"}, "domestic")[0], "stored_value_is_another_word_or_differs_between_the_rows_of_the_company")

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "mapping_of_status_words", "recomputed_domestic_is_compared_with_the_stored_word")], "domestic")
        self.assertEqual(values[(self.PROBE, "mapping_of_status_words", "recomputed_no_status_(no_domestic_and_no_foreign_form_filed_up_to_the_cutoff)_is_compared_with_the_stored_word")], "unknown")
        expected = {"distinct_US_companies_of_entries_on_the_training_side": "2", "distinct_US_companies_of_entries_left_out_because_they_are_not_a_training_side_row_of_the_entity_master": "0", "companies_looked_up": "2", "companies_without_a_member_in_the_archive": "0", "companies_compared": "2", "main_members_read": "2", "older_members_read": "1"}
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, "selection", quantity)], value, quantity)
        # With the older members both companies are domestic at both cutoffs, as stored.
        for cutoff in ("2018-12", "2022-12"):
            case = f"with_older_members|cutoff={cutoff}"
            self.assertEqual(values[(self.PROBE, case, "companies|stored_equals_recomputed_both_known")], "2")
            self.assertEqual(values[(self.PROBE, case, "companies|both_known_and_differ")], "0")
            self.assertEqual(values[(self.PROBE, case, "companies|stored_domestic|recomputed_domestic")], "2")
        # With the recent filings alone company B has no status: its only recent filing is of 2023.
        case = "recent_only|cutoff=2018-12"
        self.assertEqual(values[(self.PROBE, case, "companies|stored_equals_recomputed_both_known")], "1")
        self.assertEqual(values[(self.PROBE, case, "companies|stored_known_and_recomputed_unknown")], "1")

    def test_planted_status_that_differs(self):
        def change(fixture):
            for row in fixture["entries"]:
                if row["entity_id"] == B:
                    row["filer_status_2018_hist"] = "foreign"  # the archive gives domestic
                if row["entity_id"] == A:
                    row["filer_status_2022_hist"] = "unknown"  # the archive gives domestic
            del fixture["zip_members"]["CIK0009917732-submissions-001.json"]  # company B then has no form up to either cutoff
            fixture["zip_members"]["CIK0009917732.json"]["filings"]["recent"] = {"form": ["10-K", "6-K"], "filingDate": ["2016-02-01", "2020-06-01"]}  # domestic at 2018-12, mixed at 2022-12
            planted = dict(row_of(fixture["entries"], entity_id=A, month="2019-02"))
            planted.update({"entity_id": C, "sec_cik": "0009917733", "side": TEST})
            fixture["entries"].append(planted)  # a company of the test side: counted and not looked up

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "selection", "distinct_US_companies_of_entries_left_out_because_they_are_not_a_training_side_row_of_the_entity_master")], "1")
        self.assertEqual(values[(self.PROBE, "selection", "main_members_read")], "2")
        case = "with_older_members|cutoff=2018-12"
        self.assertEqual(values[(self.PROBE, case, "companies|both_known_and_differ")], "1")
        self.assertEqual(values[(self.PROBE, case, "companies|stored_foreign|recomputed_domestic")], "1")
        self.assertEqual(values[(self.PROBE, case, "companies|stored_equals_recomputed_both_known")], "1")
        case = "with_older_members|cutoff=2022-12"
        self.assertEqual(values[(self.PROBE, case, "companies|stored_unknown_and_recomputed_known")], "1")
        self.assertEqual(values[(self.PROBE, case, "companies|both_known_and_differ")], "1")
        self.assertEqual(values[(self.PROBE, case, "companies|stored_domestic|recomputed_mixed_domestic_foreign")], "1")

    def test_a_company_without_a_member_in_the_archive(self):
        def change(fixture):
            del fixture["zip_members"]["CIK0009917731.json"]

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "selection", "companies_without_a_member_in_the_archive")], "1")
        self.assertEqual(values[(self.PROBE, "selection", "companies_compared")], "1")


class Probe8OpenPartStatistics(unittest.TestCase):
    PROBE = "open-part-statistics"

    def test_moments_by_hand(self):
        # The values 1, 2, 3, 4, 10: n = 5, mean 4; deviations −3, −2, −1, 0, 6; squares 9, 4, 1, 0, 36 (sum 50), so m2 = 10 and the sample standard deviation is sqrt(50 / 4) = 3.535534;
        # cubes −27, −8, −1, 0, 216 (sum 180), so m3 = 36 and g1 = 36 / 10^1.5 = 1.138420; fourth powers 81, 16, 1, 0, 1296 (sum 1394), so m4 = 278.8 and g2 = 278.8 / 100 − 3 = −0.212;
        # G1 = g1 × sqrt(5 × 4) / 3 = 1.697056; G2 = (4 / (3 × 2)) × (6 × (−0.212) + 6) = 3.152.
        result = probes.moment_statistics([1.0, 2.0, 3.0, 4.0, 10.0])
        self.assertAlmostEqual(result["mean"], 4.0, places=12)
        self.assertAlmostEqual(result["sample_standard_deviation"], 3.5355339059, places=9)
        self.assertAlmostEqual(result["skewness_g1"], 1.1384199577, places=9)
        self.assertAlmostEqual(result["excess_kurtosis_g2"], -0.212, places=12)
        self.assertAlmostEqual(result["skewness_G1_sample_adjusted"], 1.6970562748, places=9)
        self.assertAlmostEqual(result["excess_kurtosis_G2_sample_adjusted"], 3.152, places=12)
        self.assertEqual(probes.moment_statistics([]), {"mean": None, "sample_standard_deviation": None, "skewness_g1": None, "excess_kurtosis_g2": None, "skewness_G1_sample_adjusted": None, "excess_kurtosis_G2_sample_adjusted": None})
        self.assertEqual(probes.moment_statistics([2.0, 2.0])["skewness_g1"], None)  # no spread
        self.assertEqual(probes.moment_statistics([1.0, 3.0])["sample_standard_deviation"], math.sqrt(2.0))
        self.assertEqual(probes.moment_statistics([1.0, 2.0, 4.0])["excess_kurtosis_G2_sample_adjusted"], None)  # needs n of 4 or more

    def test_statistics_of_a_made_up_table_by_hand(self):
        # SIMULATED tier1 and tier2 with gaps that are easy to work out. The open part of each is: gaps 1, 2, 3, 4, 10 and one gap of 0. Rows outside it: a month after 2018-12 (gap 1000),
        # a company of the test side (gap 500), a company in no row of the entity master (gap 600), a row that is not observed (gap 700), and in tier2 a row of the horizon 12 (gap 800).
        def tier1_row(entity_id, month, status, w_gap, jurisdiction="US"):
            return {"entity_id": entity_id, "jurisdiction_exchange": jurisdiction, "side": TRAIN, "month": month, "target_status": status, "w_gap": w_gap}

        observed = "observed_full_month"
        tier1 = [
            tier1_row(A, "2018-01", observed, "1.00000000"), tier1_row(A, "2018-02", observed, "2.00000000"), tier1_row(B, "2018-03", observed, "3.00000000"), tier1_row(T, "2018-04", observed, "4.00000000", "TW"),
            tier1_row(T, "2018-12", observed, "10.00000000", "TW"), tier1_row(T, "2018-11", observed, "0.00000000", "TW"), tier1_row(A, "2019-01", observed, "1000.00000000"), tier1_row(C, "2018-05", observed, "500.00000000"),
            tier1_row("SIM_US_IN_NO_ROW", "2018-05", observed, "600.00000000"), tier1_row(A, "2018-06", "target_missing_prior_month_anchor", "700.00000000"),
        ]
        tier2 = [{"entity_id": row["entity_id"], "jurisdiction_exchange": row["jurisdiction_exchange"], "side": TRAIN, "buy_month": shift(row["month"], -1), "horizon_months": "1", "sell_month": row["month"], "target_status": row["target_status"], "w_gap": row["w_gap"]} for row in tier1]
        tier2.append({"entity_id": A, "jurisdiction_exchange": "US", "side": TRAIN, "buy_month": "2017-01", "horizon_months": "12", "sell_month": "2018-01", "target_status": observed, "w_gap": "800.00000000"})
        with temporary_folder() as folder:
            folder = Path(folder)
            write_tsv(folder / "entity_master.tsv", MASTER_COLUMNS, [dict(zip(MASTER_COLUMNS, row)) for row in SIMULATED_MASTER])
            write_tsv(folder / "tier1.tsv", ("entity_id", "jurisdiction_exchange", "side", "month", "target_status", "w_gap"), tier1)
            write_tsv(folder / "tier2.tsv", ("entity_id", "jurisdiction_exchange", "side", "buy_month", "horizon_months", "sell_month", "target_status", "w_gap"), tier2)
            code, output, _ = run_main([self.PROBE, "--entity-master", folder / "entity_master.tsv", "--tier1", folder / "tier1.tsv", "--tier2", folder / "tier2.tsv"])
        self.assertEqual(code, 0)
        values = values_of(output)
        for case in ("tier1|target_status=observed_full_month|month_at_or_before_2018-12", "tier2|target_status=observed_full_month|sell_month_at_or_before_2018-12|horizon_months=1"):
            expected = {
                "rows": "6", "rows_left_out_because_the_company_is_not_a_training_side_row_of_the_entity_master": "2", "rows_with_jurisdiction=US": "3", "rows_with_jurisdiction=TW": "3", "distinct_companies": "3",
                "rows_with_w_gap_equal_to_0": "1", "rows_with_w_gap_below_0": "0", "rows_with_w_gap_above_0": "5",
                "w_gap_above_0|mean": "4.0000", "w_gap_above_0|sample_standard_deviation": "3.5355", "w_gap_above_0|skewness_g1": "1.1384", "w_gap_above_0|excess_kurtosis_g2": "-0.2120",
                "w_gap_above_0|skewness_G1_sample_adjusted": "1.6971", "w_gap_above_0|excess_kurtosis_G2_sample_adjusted": "3.1520",
                # The positions (n − 1) × p = 4p in the sorted values 1, 2, 3, 4, 10: 0.2 -> 1.2; 1 -> 2; 2 -> 3; 3 -> 4; 3.8 -> 4 + 0.8 × 6 = 8.8; 3.96 -> 4 + 0.96 × 6 = 9.76.
                "w_gap_above_0|quantile_at_5_percent": "1.2000", "w_gap_above_0|quantile_at_25_percent": "2.0000", "w_gap_above_0|quantile_at_50_percent": "3.0000", "w_gap_above_0|quantile_at_75_percent": "4.0000",
                "w_gap_above_0|quantile_at_95_percent": "8.8000", "w_gap_above_0|quantile_at_99_percent": "9.7600",
            }
            for quantity, value in expected.items():
                self.assertEqual(values[(self.PROBE, case, quantity)], value, (case, quantity))
        for text in ("1000", "500.", "600.", "700.", "800."):  # no value from outside the open part reaches the output
            self.assertNotIn(text, probe_lines_of(output))

    def test_another_open_until_month(self):
        code, values, _ = run_probe(self.PROBE, extra=("--open-until", "2018-11"))
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "tier1|target_status=observed_full_month|month_at_or_before_2018-11", "rows")], "2")  # A 2018-11 and T 2018-11
        self.assertEqual(values[(self.PROBE, "tier2|target_status=observed_full_month|sell_month_at_or_before_2018-11|horizon_months=1", "rows")], "2")  # sell month 2018-11 of A and of T

    def test_clean_fixture_and_a_planted_company_of_the_test_side(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        case = "tier1|target_status=observed_full_month|month_at_or_before_2018-12"
        self.assertEqual(values[(self.PROBE, case, "rows")], "4")  # A 2018-11, 2018-12 and T 2018-11, 2018-12
        self.assertEqual(values[(self.PROBE, case, "rows_with_jurisdiction=US")], "2")
        self.assertEqual(values[(self.PROBE, case, "distinct_companies")], "2")
        self.assertEqual(values[(self.PROBE, case, "rows_left_out_because_the_company_is_not_a_training_side_row_of_the_entity_master")], "0")
        clean_mean = values[(self.PROBE, case, "w_gap_above_0|mean")]

        def change(fixture):
            planted = dict(row_of(fixture["tier1"], entity_id=A, month="2018-11"))
            planted.update({"entity_id": C, "side": TRAIN, "w_gap": "777.00000000"})  # the table calls it training side; the entity master says test side
            fixture["tier1"].append(planted)
            row_of(fixture["tier1"], entity_id=T, month="2018-12")["w_gap"] = "-0.01000000"

        code, values, output = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, case, "rows_left_out_because_the_company_is_not_a_training_side_row_of_the_entity_master")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows")], "4")
        self.assertEqual(values[(self.PROBE, case, "rows_with_w_gap_below_0")], "1")
        self.assertEqual(values[(self.PROBE, case, "rows_with_w_gap_above_0")], "3")
        self.assertNotEqual(values[(self.PROBE, case, "w_gap_above_0|mean")], clean_mean)
        self.assertLess(float(values[(self.PROBE, case, "w_gap_above_0|mean")]), 1.0)  # the planted 777 is not in the mean
        self.assertNotIn("777", probe_lines_of(output))


class Probe9RunRecords(unittest.TestCase):
    PROBE = "run-records"

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        for case in ("file=align-entries_run_record.json", "file=history/align-entries_run_record_20261214T000000Z_aaaaaaaa.json"):
            expected = {
                "segment": "align-entries", "schema_version": "run_record_v2", "python_version": "3.14.10", "python_isolated": "yes", "python_dont_write_bytecode": "yes", "git_commit_first_7_characters": "abcdef1", "git_working_tree_dirty": "yes",
                "git_untracked_pipeline_code_number_of_entries": "1", "pipeline_code_sha256_present_and_non_empty": "yes", "recorded_input_paths_number_of_keys_of_inputs_sha256": "2", "recorded_output_paths_number_of_keys_of_outputs_sha256": "3",
            }
            for quantity, value in expected.items():
                self.assertEqual(values[(self.PROBE, case, quantity)], value, quantity)
        expected = {"files": "2", "files_in_the_subfolder_history": "1", "files_with_python_version=3.14.10": "2", "files_with_schema_version=run_record_v2": "2", "files_with_segment=align-entries": "2", "history_files_with_segment=align-entries": "1"}
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, "totals", quantity)], value, quantity)

    def test_planted_record_without_the_new_keys(self):
        def change(fixture):
            fixture["run_records"]["init-workspace_run_record.json"] = RUN_RECORD_V1
            fixture["run_records"]["history/broken_run_record.json"] = "SIMULATED"  # written as the JSON text "SIMULATED": a document that is no object

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        case = "file=init-workspace_run_record.json"
        expected = {
            "segment": "init-workspace", "schema_version": "run_record_v1", "python_version": "3.10.12", "python_isolated": "key absent", "python_dont_write_bytecode": "key absent", "git_commit_first_7_characters": "1234567",
            "git_working_tree_dirty": "key absent", "git_untracked_pipeline_code_number_of_entries": "key absent", "pipeline_code_sha256_present_and_non_empty": "no",
            "recorded_input_paths_number_of_keys_of_inputs_sha256": "1", "recorded_output_paths_number_of_keys_of_outputs_sha256": "2",
        }
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, case, quantity)], value, quantity)
        self.assertEqual(values[(self.PROBE, "file=history/broken_run_record.json", "segment")], "key absent")
        expected = {"files": "4", "files_in_the_subfolder_history": "2", "files_with_python_version=3.10.12": "1", "files_with_python_version=3.14.10": "2", "files_with_python_version=key absent": "1", "files_with_schema_version=run_record_v1": "1", "history_files_with_segment=init-workspace": "0", "history_files_with_segment=align-entries": "1"}
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, "totals", quantity)], value, quantity)


class Probe10DatasetIndex(unittest.TestCase):
    PROBE = "dataset-index"

    def test_lines_are_counted_with_and_without_a_last_line_feed(self):
        with temporary_folder() as folder:
            for name, content, lines in (("a.txt", b"SIMULATED\nx\n", 2), ("b.txt", b"SIMULATED\nx", 2), ("c.txt", b"", 0), ("d.txt", b"\n", 1)):
                (Path(folder) / name).write_bytes(content)
                self.assertEqual(probes.sha256_and_line_count(Path(folder) / name), (hashlib.sha256(content).hexdigest(), lines), name)

    def test_paths_outside_the_root_are_not_looked_at(self):
        self.assertIsNone(probes.path_inside_root("/SIMULATED/root", "../x.tsv"))
        self.assertIsNone(probes.path_inside_root("/SIMULATED/root", "/etc/x.tsv"))
        self.assertIsNone(probes.path_inside_root("/SIMULATED/root", "a/Secrets/x.tsv"))
        self.assertIsNone(probes.path_inside_root("/SIMULATED/root", ""))
        self.assertEqual(probes.path_inside_root("/SIMULATED/root", "a/x.tsv"), Path("/SIMULATED/root/a/x.tsv"))

    def test_clean_fixture(self):
        code, values, _ = run_probe(self.PROBE)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "index", "rows")], "4")
        self.assertEqual(values[(self.PROBE, "index", "distinct_relative_path")], "3")
        self.assertEqual(values[(self.PROBE, "index", "rows_with_dataset_id=sim_entries")], "2")
        case = "path=tables/entries.tsv"
        self.assertEqual(values[(self.PROBE, case, "rows_of_the_index")], "2")
        self.assertEqual(values[(self.PROBE, case, "file_exists")], "yes")
        self.assertEqual(values[(self.PROBE, case, "sha256_of_the_last_row_equals_the_files_sha256_now")], "yes")
        self.assertEqual(values[(self.PROBE, case, "data_lines_of_the_file_now_(lines_minus_the_header_line)")], "14")
        self.assertEqual(values[(self.PROBE, case, "row_count_of_the_last_row_equals_that_number")], "yes")
        case = "path=tables/summary.json"  # written with one key per line, so its lines are not its row count of 1
        self.assertEqual(values[(self.PROBE, case, "sha256_of_the_last_row_equals_the_files_sha256_now")], "yes")
        self.assertEqual(values[(self.PROBE, case, "row_count_of_the_last_row_equals_that_number")], "no")
        self.assertIn((self.PROBE, case, "lines_of_the_file_now_(no_tsv_file_so_all_lines_are_counted)"), values)
        expected = {"paths_whose_file_exists": "3", "paths_whose_last_sha256_equals_the_files_sha256_now": "3", "paths_whose_last_sha256_differs_from_the_files_sha256_now": "0", "tsv_paths_whose_last_row_count_equals_the_files_data_lines": "2", "tsv_paths_whose_last_row_count_differs_from_the_files_data_lines": "0"}
        for quantity, value in expected.items():
            self.assertEqual(values[(self.PROBE, "totals", quantity)], value, quantity)

    def test_planted_stale_row(self):
        def change(fixture):
            fixture["stale_index_row"] = True

        code, values, _ = run_probe(self.PROBE, change)
        self.assertEqual(code, 0)
        case = "path=tables/tier1.tsv"
        self.assertEqual(values[(self.PROBE, case, "sha256_of_the_last_row_equals_the_files_sha256_now")], "no")
        self.assertEqual(values[(self.PROBE, case, "row_count_of_the_last_row")], "3")
        self.assertEqual(values[(self.PROBE, case, "data_lines_of_the_file_now_(lines_minus_the_header_line)")], "14")
        self.assertEqual(values[(self.PROBE, case, "row_count_of_the_last_row_equals_that_number")], "no")
        self.assertEqual(values[(self.PROBE, "totals", "paths_whose_last_sha256_differs_from_the_files_sha256_now")], "1")
        self.assertEqual(values[(self.PROBE, "totals", "tsv_paths_whose_last_row_count_differs_from_the_files_data_lines")], "1")

    def test_a_listed_file_that_is_not_there(self):
        fixture = build_fixture()
        with temporary_folder() as folder:
            paths = write_fixture(folder, fixture)
            paths["tier1"].unlink()  # a file of the SIMULATED fixture, removed so that the index names a file that is not there
            code, output, _ = run_main([self.PROBE, "--dataset-index", paths["Dataset index.tsv"], "--repo-root", paths["root"]])
        values = values_of(output)
        self.assertEqual(code, 0)
        self.assertEqual(values[(self.PROBE, "path=tables/tier1.tsv", "file_exists")], "no")
        self.assertEqual(values[(self.PROBE, "totals", "paths_whose_file_exists")], "2")


class WholeProgram(unittest.TestCase):
    def test_all_probes_on_the_clean_fixture_print_no_identifier_no_symbol_and_no_price(self):
        fixture = build_fixture()
        with temporary_folder() as folder:
            paths = write_fixture(folder, fixture)
            before = listing_of(folder)
            code, output, errors = run_main(arguments_of(paths, "all"))
            self.assertEqual(listing_of(folder), before)  # the program wrote nothing and changed nothing
        self.assertEqual(code, 0)
        values = values_of(output)
        self.assertEqual(sorted({key[0] for key in values}), sorted(probes.PROBE_NAMES + ("inputs",)))
        self.assertFalse(any(key[1] == "error" or key[1].endswith("not_run") for key in values), [key for key in values if key[1] == "error" or key[1].endswith("not_run")])
        for name in probes.PROBE_NAMES:
            self.assertIn(f"{name}\ttiming\tseconds\t", errors)
        # No file of a company of the test side or of no row was opened: such a file is no JSON and would be counted as not read.
        self.assertEqual(values[("raw-to-entries", "jurisdiction=US", "companies_whose_monthly_file_was_not_read")], "0")
        self.assertEqual(values[("raw-to-entries", "jurisdiction=TW", "files_not_read")], "0")
        self.assertEqual(values[("split-only-adjustment", "united_states", "companies_whose_monthly_file_was_not_read")], "0")
        # The texts that must not reach the output: every identifier and symbol, every raw price and dividend, every stored price, every stored target.
        forbidden = set(IDENTIFIERS_AND_SYMBOLS)
        for series in fixture["us_monthly"].values():
            for row in series.values():
                forbidden.update(text for text in row if text not in ("", "0.0000"))
        for document in fixture["tw_files"].values():
            for row in document.get("data", []):
                forbidden.update(text for text in row[2:5] if text != "--")
        for row in fixture["entries"]:
            forbidden.update(row[column] for column in ("raw_high", "raw_low", "raw_close", "adj_high", "adj_low", "adj_close", "adj_anchor_prior_close") if row[column])
            forbidden.update(row[column] for column in ("dividend_amount",) if row[column] != "0.000000")
        for table in ("tier1", "tier2"):
            for row in fixture[table]:
                forbidden.update(row[column] for column in ("y_high", "y_low", "m_direction", "w_gap") if row[column])
        self.assertGreater(len(forbidden), 150)
        for text in sorted(forbidden):
            self.assertNotIn(text, output, text)
            self.assertNotIn(text, errors, text)
        self.assertNotIn(str(Path(folder)), output)  # no path of an input, only names of files

    def test_state_of_the_inputs_at_the_start_and_at_the_end(self):
        fixture = build_fixture()
        with temporary_folder() as folder:
            paths = write_fixture(folder, fixture)
            code, output, _ = run_main(arguments_of(paths, "flags"))
            sha256_of_entries, size_of_entries = sha256_of(paths["entries"]), paths["entries"].stat().st_size
        values = values_of(output)
        self.assertEqual(code, 0)
        for moment in ("at_the_start", "at_the_end"):
            self.assertEqual(values[("inputs", f"{moment}|--entries", "file_name")], "entries.tsv")
            self.assertEqual(values[("inputs", f"{moment}|--entries", "size_in_bytes")], str(size_of_entries))
            self.assertEqual(values[("inputs", f"{moment}|--entries", "sha256")], sha256_of_entries)
            self.assertRegex(values[("inputs", f"{moment}|--entries", "modification_time_utc")], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
            self.assertIn(("inputs", f"{moment}|--summary", "sha256"), values)
            self.assertNotIn(("inputs", f"{moment}|--entity-master", "sha256"), values)  # the probe `flags` does not read the entity master
        self.assertEqual(values[("inputs", "at_the_end", "inputs_unchanged_during_the_run")], "yes")
        self.assertEqual(output.splitlines()[-1], "inputs\tat_the_end\tinputs_unchanged_during_the_run\tyes")

    def test_a_table_that_changes_during_the_run_is_reported(self):
        fixture = build_fixture()
        with temporary_folder() as folder:
            paths = write_fixture(folder, fixture)
            original = probes.PROBE_FUNCTIONS["input-timing"]

            def probe_that_changes_a_table(args):
                yield from original[0](args)
                with open(paths["tier1"], "a", encoding="utf-8") as handle:  # the SIMULATED table of the fixture, changed by the test while the program runs
                    handle.write("SIMULATED line added during the run\n")

            probes.PROBE_FUNCTIONS["input-timing"] = (probe_that_changes_a_table, original[1])
            try:
                code, output, _ = run_main(arguments_of(paths, "input-timing"))
            finally:
                probes.PROBE_FUNCTIONS["input-timing"] = original
        self.assertEqual(code, 0)
        self.assertEqual(output.splitlines()[-1], "inputs\tat_the_end\tinputs_unchanged_during_the_run\tno")

    def test_missing_arguments_files_and_columns_give_lines_and_the_exit_code_0(self):
        fixture = build_fixture()
        with temporary_folder() as folder:
            paths = write_fixture(folder, fixture)
            code, output, _ = run_main(["all"])
            self.assertEqual(code, 0)
            values = values_of(output)
            self.assertEqual(values[("sides-and-window", "not_run", "argument_not_given")], "--entity-master")
            self.assertEqual(values[("raw-to-entries", "not_run", "argument_not_given")], "--entries,--entity-master")
            self.assertEqual(values[("split-only-adjustment", "not_run", "argument_not_given")], "--entries,--entity-master,--us-dir")
            self.assertEqual(values[("targets", "not_run", "argument_not_given")], "--entries")
            self.assertEqual(values[("input-timing", "tier2|not_run", "argument_not_given")], "--tier2")
            self.assertEqual(values[("input-timing", "tier1|not_run", "argument_not_given")], "--tier1")
            self.assertEqual(values[("flags", "summary|not_run", "argument_not_given")], "--summary")
            self.assertEqual(values[("filer-status", "not_run", "argument_not_given")], "--entries,--entity-master,--submissions-zip")
            self.assertEqual(values[("open-part-statistics", "not_run", "argument_not_given")], "--entity-master")
            self.assertEqual(values[("run-records", "not_run", "argument_not_given")], "--run-records-dir")
            self.assertEqual(values[("dataset-index", "not_run", "argument_not_given")], "--dataset-index,--repo-root")
            self.assertEqual(values[("inputs", "at_the_start|--entries", "state")], "argument_not_given")
            self.assertEqual(values[("inputs", "at_the_end", "inputs_unchanged_during_the_run")], "yes")
            # A file that is not there, and a table without a column.
            arguments = arguments_of(paths, "all", leave_out=("--tier2", "--entries"))
            write_tsv(paths["tables"] / "entries_without_columns.tsv", [column for column in ENTRIES_COLUMNS if column not in ("adj_close", "month")], fixture["entries"])
            code, output, _ = run_main(arguments + ["--tier2", paths["tables"] / "SIMULATED_file_that_is_not_there.tsv", "--entries", paths["tables"] / "entries_without_columns.tsv"])
            self.assertEqual(code, 0)
            values = values_of(output)
            self.assertEqual(values[("inputs", "at_the_start|--tier2", "state")], "file_or_folder_missing")
            self.assertEqual(values[("sides-and-window", "tier2|not_run", "file_or_folder_missing")], "--tier2")
            self.assertEqual(values[("sides-and-window", "entries|not_run", "column_missing")], "entries:month")
            self.assertEqual(values[("sides-and-window", "tier1", "data_rows")], "14")
            self.assertEqual(values[("raw-to-entries", "not_run", "column_missing")], "entries:month")
            self.assertEqual(values[("targets", "not_run", "column_missing")], "entries:month,entries:adj_close")
            self.assertEqual(values[("input-timing", "tier2|not_run", "file_or_folder_missing")], "--tier2")
            self.assertEqual(values[("input-timing", "tier1|macro", "rows_with_a_non_empty_macro_input_period_end")], "14")
            self.assertEqual(values[("flags", "summary|tier2_rows_total", "number_counted_in_the_tables")], "table not read")
            self.assertEqual(values[("flags", "summary|tier1_rows_total", "equal")], "yes")
            self.assertEqual(values[("run-records", "totals", "files")], "2")

    def test_a_probe_that_fails_names_the_type_of_the_error_and_not_its_message(self):
        fixture = build_fixture()
        with temporary_folder() as folder:
            paths = write_fixture(folder, fixture)
            secret = Path(folder) / "Secrets"
            secret.mkdir()
            write_tsv(secret / "tier1.tsv", TIER1_COLUMNS, fixture["tier1"])
            code, output, errors = run_main(["input-timing", "--tier2", paths["tier2"], "--tier1", secret / "tier1.tsv"])
        self.assertEqual(code, 1)
        values = values_of(output)
        self.assertEqual(values[("inputs", "at_the_start|--tier1", "state")], "not_read:PermissionError")
        self.assertEqual(values[("input-timing", "tier2|macro", "rows_with_a_non_empty_macro_input_period_end")], "28")  # the part before the refused path ran
        self.assertEqual(values[("input-timing", "error", "probe_stopped_with")], "PermissionError")
        self.assertIn("input-timing\terror\tplace\tdefect_probes_of_the_aligned_tables.py:", errors)
        self.assertNotIn("Secrets is refused", errors)  # the message of the error is not printed

    def test_loading_the_program_leaves_no_bytecode_folder(self):
        self.assertFalse((Path(__file__).resolve().parent / "__pycache__").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

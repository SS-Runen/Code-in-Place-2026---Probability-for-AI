#!/usr/bin/env python3
"""Tests of `defect_probes_of_the_data.py`.

Written on 2026-12-14 by the helper agent `program-writer` (Claude Fable 5.2).

Every fixture is SIMULATED: made-up companies, made-up prices, made-up filings, made-up addresses, a made-up pipeline copy. The tests write their fixtures into temporary folders and need no file of the project's data. The expected numbers are computed by hand in the comments beside them.

Run:
    ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "<this folder>/test_defect_probes_of_the_data.py"
"""
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True  # so that loading the program below leaves no __pycache__ folder beside it, also without -B
_SPEC = importlib.util.spec_from_file_location("defect_probes_of_the_data", Path(__file__).resolve().with_name("defect_probes_of_the_data.py"))
probes = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(probes)

MASTER_COLUMNS = ("entity_id", "jurisdiction_exchange", "primary_symbol", "sec_cik", "sec_tagged_reporter", "domestic_vs_foreign_filer", "xbrl_n_fys", "anchor_ge80_count", "anchor_ge90_count", "is_very_complete_v1", "sampling_stratum_id", "side")
TRAIN, TEST = "train_company", "locked_test_company"

# SIMULATED entity master: 22 companies in 4 strata. SIM_A (Taiwan): 6 rows, 5 training. SIM_B (US): 10 rows, 8 training. SIM_C (US): 4 rows, 3 training. SIM_D (US): 2 rows, 2 training.
SIMULATED_MASTER = [
    ("SIM_TW_1", "TW", "9101", "", "no", "unknown", "0", "0", "0", "no", "SIM_A", TRAIN),
    ("SIM_TW_2", "TW", "9102", "", "no", "unknown", "0", "0", "0", "no", "SIM_A", TRAIN),
    ("SIM_TW_3", "TW", "9103", "", "no", "unknown", "0", "0", "0", "no", "SIM_A", TRAIN),
    ("SIM_TW_4", "TW", "9104", "", "no", "unknown", "0", "0", "0", "no", "SIM_A", TRAIN),
    ("SIM_TW_5", "TW", "9105", "", "no", "unknown", "0", "0", "0", "no", "SIM_A", TRAIN),
    ("SIM_TW_6", "TW", "9106", "", "no", "unknown", "0", "0", "0", "no", "SIM_A", TEST),
    ("SIM_US_1", "US", "SIMA", "0000000001", "yes", "domestic", "6", "10", "12", "yes", "SIM_B", TRAIN),
    ("SIM_US_2", "US", "SIMB", "0000000002", "yes", "domestic", "5", "9", "11", "yes", "SIM_B", TEST),
    ("SIM_US_3", "US", "SIMC", "0000000003", "yes", "foreign", "4", "12", "12", "no", "SIM_B", TRAIN),
    ("SIM_US_4", "US", "SIMD", "", "no", "unknown", "0", "0", "0", "no", "SIM_B", TRAIN),
    ("SIM_US_5", "US", "SIME", "0000000005", "yes", "domestic", "9", "8", "10", "yes", "SIM_B", TRAIN),
    ("SIM_US_6", "US", "SIMF", "", "no", "unknown", "0", "0", "0", "no", "SIM_B", TRAIN),
    ("SIM_US_7", "US", "SIMG", "", "no", "unknown", "0", "0", "0", "no", "SIM_B", TRAIN),
    ("SIM_US_8", "US", "SIMH", "", "no", "unknown", "0", "0", "0", "no", "SIM_B", TRAIN),
    ("SIM_US_9", "US", "SIMI", "", "no", "unknown", "0", "0", "0", "no", "SIM_B", TRAIN),
    ("SIM_US_10", "US", "SIMJ", "", "no", "unknown", "0", "0", "0", "no", "SIM_B", TEST),
    ("SIM_US_11", "US", "SIMK", "", "no", "unknown", "0", "0", "0", "no", "SIM_C", TRAIN),
    ("SIM_US_12", "US", "SIML", "", "no", "unknown", "0", "0", "0", "no", "SIM_C", TRAIN),
    ("SIM_US_13", "US", "SIMM", "", "no", "unknown", "0", "0", "0", "no", "SIM_C", TRAIN),
    ("SIM_US_14", "US", "SIMN", "", "no", "unknown", "0", "0", "0", "no", "SIM_C", TEST),
    ("SIM_US_15", "US", "SIMO", "", "no", "unknown", "0", "0", "0", "no", "SIM_D", TRAIN),
    ("SIM_US_16", "US", "SIMP", "", "no", "unknown", "0", "0", "0", "no", "SIM_D", TRAIN),
]

SAMPLE_COLUMNS = ("batch1_priority_rank", "entity_id", "sampling_stratum_id", "stratum_train_n", "stratum_draw_rank", "stratum_batch1_n", "draw_probability", "ipw_weight")
# SIMULATED sample file: n = 4, 3, 1, 1 rows in the strata SIM_A, SIM_B, SIM_C, SIM_D. Recorded weight R / n: 5/4 = 1.25; 8/3 = 2.666667; SIM_C planted wrong (9 instead of 3/1); 2/1 = 2.
SIMULATED_SAMPLE = [
    ("5", "SIM_TW_1", "SIM_A", "5", "1", "4", "0.80000000", "1.250000"),
    ("1", "SIM_TW_2", "SIM_A", "5", "2", "4", "0.80000000", "1.250000"),
    ("2", "SIM_TW_3", "SIM_A", "5", "3", "4", "0.80000000", "1.250000"),
    ("6", "SIM_TW_4", "SIM_A", "5", "4", "4", "0.80000000", "1.250000"),
    ("3", "SIM_US_1", "SIM_B", "8", "1", "3", "0.37500000", "2.666667"),
    ("4", "SIM_US_3", "SIM_B", "8", "2", "3", "0.37500000", "2.666667"),
    ("7", "SIM_US_4", "SIM_B", "8", "3", "3", "0.37500000", "2.666667"),
    ("8", "SIM_US_11", "SIM_C", "3", "1", "1", "0.33333333", "9.000000"),
    ("9", "SIM_US_15", "SIM_D", "2", "1", "1", "0.50000000", "2.000000"),
]

# SIMULATED price files. Every price is written with four decimals so that the tests can look for these texts in the output.
SIMULATED_US_MONTHLY = {
    # A split of 2 for 1 planted at 2020-04 (r = close / adjusted close falls from 2 to 1) and a dividend planted in 2020-02.
    "SIMA": {
        "2020-01-31": ("101.3737", "99.7373", "100.4646", "49.7373", "0.0000"),
        "2020-02-28": ("105.3737", "103.7373", "104.4646", "52.2323", "1.0707"),
        "2020-03-31": ("111.3737", "109.7373", "110.4848", "55.2424", "0.0000"),
        "2020-04-30": ("57.3737", "57.3737", "56.4747", "56.4747", "0.0000"),
        "2026-12-31": ("61.3737", "59.7373", "60.4747", "60.4747", "0.0000"),
    },
    # No split event; a dividend in 2021-02, so r is not constant: it is 10.4646 / 9.9696 before the dividend month and 1 from it on.
    "SIMC": {
        "2021-01-29": ("10.3737", "9.7373", "10.4646", "9.9696", "0.0000"),
        "2021-02-26": ("10.4747", "9.6363", "10.4646", "10.4646", "0.5757"),
        "2021-03-31": ("10.6767", "9.4343", "10.4646", "10.4646", "0.0000"),
    },
    # No split event, no dividend, r constant. In 2022-02 the highest and lowest price are equal as numbers and differ as text.
    "SIMK": {
        "2022-01-31": ("5.3737", "4.7373", "5.1717", "5.1717", "0.0000"),
        "2022-02-28": ("5.2727", "5.27270", "5.2828", "5.2828", "0.0000"),
    },
}
SIMULATED_US_SPLITS = {
    "SIMA": [
        {"effective_date": "2020-04-15", "split_factor": "2.0000"},  # evaluated
        {"effective_date": "2019-06-01", "split_factor": "3.0000"},  # the effective month is not in the series
        {"effective_date": "2020-01-10", "split_factor": "2.0000"},  # the effective month is the first month of the series
        {"effective_date": "2020-03-05", "split_factor": "2:1"},  # the factor is not readable
        {"effective_date": "2026-12-01", "split_factor": "2.0000"},  # the month before is missing inside the series
    ],
    "SIMC": [],
    "SIMK": [],
}
PRICE_TEXTS = sorted({text for series in SIMULATED_US_MONTHLY.values() for row in series.values() for text in row} - {"0.0000"}) + ["50.1717", "48.1717", "51.1717", "1,000.1717", "1000.1717"]
TW_FIELDS = ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交筆數", "成交金額(A)", "成交股數(B)", "週轉率(%)"]
NOT_TO_BE_OPENED = "SIMULATED file of a company that is not on the training side or not in the entity master: this is no JSON, a program that opens it fails"


def write_tsv(path, columns, rows):
    path.write_text("\n".join("\t".join(line) for line in [columns] + [tuple(row) for row in rows]) + "\n", encoding="utf-8")


def master_dictionaries():
    return [dict(zip(MASTER_COLUMNS, row)) for row in SIMULATED_MASTER]


def sample_dictionaries():
    return [dict(zip(SAMPLE_COLUMNS, row)) for row in SIMULATED_SAMPLE]


def us_monthly_document(symbol):
    series = {}
    for date, (high, low, close, adjusted, dividend) in SIMULATED_US_MONTHLY[symbol].items():
        series[date] = {"1. open": close, "2. high": high, "3. low": low, "4. close": close, "5. adjusted close": adjusted, "6. volume": "12345", "7. dividend amount": dividend}
    return {"Meta Data": {"1. Information": "SIMULATED", "2. Symbol": symbol}, "Monthly Adjusted Time Series": series}


SIMULATED_SCORING_WITH_FUNCTION = '''"""SIMULATED pipeline module for the tests."""
def compute_realized_stratum_ipw_weights(observed_entity_ids, entity_master_rows, *, side="train_company", weight_basis="train"):
    observed = set(observed_entity_ids)
    pool, frame, seen, stratum_of = {}, {}, {}, {}
    for row in entity_master_rows:
        stratum = row["sampling_stratum_id"]
        frame[stratum] = frame.get(stratum, 0) + 1
        if row["side"] == side:
            pool[stratum] = pool.get(stratum, 0) + 1
        if row["entity_id"] in observed:
            seen[stratum] = seen.get(stratum, 0) + 1
            stratum_of[row["entity_id"]] = stratum
    size = pool if weight_basis == "train" else frame
    return {
        "ipw_weight_by_company": {entity: size[stratum] / seen[stratum] for entity, stratum in stratum_of.items()},
        "covered_strata": sorted(seen),
        "missing_strata": sorted(stratum for stratum in pool if stratum not in seen),
        "is_partial_frame": any(stratum not in seen for stratum in pool),
    }
'''
SIMULATED_SCORING_WITHOUT_FUNCTION = '''"""SIMULATED pipeline module for the tests; it reads the recorded columns and has no function for realized weights."""
def read_recorded(row):
    weight = float(row["ipw_weight"])
    return weight, float(row["draw_probability"])
'''
SIMULATED_DEFLATION_WITH_CONSTANTS = '''"""SIMULATED pipeline module for the tests. Tier-2 values: 0.5, 0.6, 0.8, 1.0, 2.0."""
UNRELATED = {"std_12m_pct": 0.0}


def run_full_g1_21_empirical_audit(stage2_raw_dir):
    def constants():
        return {
            "status": "ok",
            "std_1m_pct": 0.0,
            "std_12m_pct": 0.0,
            "std_60m_pct": 0.0,
            "peak_to_trough_pct": 0.0,
            "jan_jump_ratio": 1.0,
            "n_months": 0,
            "note": "SIMULATED",
        }
    audit = {"USD": {"methods": {}}, "TWD": {"methods": {"method2ab_local_cpi_fixed_2025_anchor": constants()}}}
    for currency, value in (("AAA", 0.5), ("BBB", 0.6), ("CCC", 0.8), ("DDD", 1.0), ("EEE", 2.0)):
        audit[currency] = {"methods": {"method2ab_local_cpi_fixed_2025_anchor": constants(), "tier2_imf_cpi_loglin_error_vs_bis": {"status": "ok", "std_12m_pct": value}}}
    return {"currency_audit": audit}
'''
SIMULATED_DEFLATION_WITHOUT_FUNCTION = '''"""SIMULATED pipeline module for the tests without the benchmark function."""
def something_else():
    return {"std_12m_pct": 0.0}
'''


def write_fixture(root):
    """Writes the whole SIMULATED fixture below `root` and returns the dictionary of its paths."""
    root = Path(root)
    paths = {name: root / name for name in ("entity_master.tsv", "sample.tsv", "tw", "us", "stage2", "pipeline_with", "pipeline_without", "submissions.zip", "Download index.tsv", "sim_files")}
    write_tsv(paths["entity_master.tsv"], MASTER_COLUMNS, SIMULATED_MASTER)
    write_tsv(paths["sample.tsv"], SAMPLE_COLUMNS, SIMULATED_SAMPLE)
    for name in ("tw", "us", "stage2", "sim_files"):
        paths[name].mkdir()
    for symbol in SIMULATED_US_MONTHLY:
        (paths["us"] / f"{symbol}_monthly_adj.json").write_text(json.dumps(us_monthly_document(symbol)), encoding="utf-8")
        (paths["us"] / f"{symbol}_splits.json").write_text(json.dumps({"symbol": symbol, "data": SIMULATED_US_SPLITS[symbol]}), encoding="utf-8")
    (paths["us"] / "SIMB_monthly_adj.json").write_text(NOT_TO_BE_OPENED, encoding="utf-8")  # SIMB is a test-side row
    (paths["us"] / "SIMB_splits.json").write_text(NOT_TO_BE_OPENED, encoding="utf-8")
    (paths["tw"] / "9101_2020.json").write_text(json.dumps({"stat": "OK", "fields": TW_FIELDS, "data": [[109, 1, "50.1717", "48.1717", "49", "1", "1", "1", "1"], [109, 2, "51.1717", "51.1717", "51", "1", "1", "1", "1"]]}, ensure_ascii=False), encoding="utf-8")
    (paths["tw"] / "9101_2021.json").write_text(json.dumps({"stat": "SIMULATED no data"}), encoding="utf-8")
    (paths["tw"] / "9102_2020.json").write_text(json.dumps({"stat": "OK", "fields": TW_FIELDS, "data": [[109, 1, "1,000.1717", "1000.1717", "1000", "1", "1", "1", "1"]]}, ensure_ascii=False), encoding="utf-8")
    (paths["tw"] / "9106_2020.json").write_text(NOT_TO_BE_OPENED, encoding="utf-8")  # 9106 is a test-side row
    (paths["tw"] / "9999_2020.json").write_text(NOT_TO_BE_OPENED, encoding="utf-8")  # 9999 is in no row of the entity master
    for name, scoring, deflation in (("pipeline_with", SIMULATED_SCORING_WITH_FUNCTION, SIMULATED_DEFLATION_WITH_CONSTANTS), ("pipeline_without", SIMULATED_SCORING_WITHOUT_FUNCTION, SIMULATED_DEFLATION_WITHOUT_FUNCTION)):
        (paths[name] / "core").mkdir(parents=True)
        (paths[name] / "core" / "scoring.py").write_text(scoring, encoding="utf-8")
        (paths[name] / "core" / "deflation_stability.py").write_text(deflation, encoding="utf-8")
        (paths[name] / "notes.txt").write_text("SIMULATED text that holds ipw_weight but is no .py file\n", encoding="utf-8")
    # SIMULATED filing histories of three companies (CIK 1, 2, 3), one company of no row (CIK 99), nothing for CIK 5.
    with zipfile.ZipFile(paths["submissions.zip"], "w") as archive:
        archive.writestr("placeholder.txt", "SIMULATED")
        archive.writestr("CIK0000000001.json", json.dumps({"filings": {"recent": {"form": ["10-Q", "10-K", "8-K"], "filingDate": ["2021-05-01", "2017-03-01", "2016-01-01"]}, "files": [{"name": "CIK0000000001-submissions-001.json"}]}}))
        archive.writestr("CIK0000000002.json", json.dumps({"filings": {"recent": {"form": ["10-K", "20-F"], "filingDate": ["2021-02-01", "2016-04-01"]}, "files": []}}))
        archive.writestr("CIK0000000003.json", json.dumps({"filings": {"recent": {"form": ["20-F"], "filingDate": ["2023-01-15"]}, "files": [{"name": "CIK0000000003-submissions-001.json"}]}}))
        archive.writestr("CIK0000000003-submissions-001.json", json.dumps({"form": ["10-K", "8-K"], "filingDate": ["2015-01-01", "2014-01-01"]}))
        archive.writestr("CIK0000000099.json", json.dumps({"filings": {"recent": {"form": ["20-F"], "filingDate": ["2010-01-01"]}, "files": []}}))
    index_columns = ("source_id", "redacted_url", "requested_at", "http_status", "bytes", "sha256", "relative_path", "event_kind", "replaces_sha256", "notes")
    index_rows = [
        ("sim_api", "https://www.alphavantage.co/query?function=SIMULATED&symbol=SIMA&apikey=REDACTED", "2026-12-11 13:40:00 +0800", "200", "1", "0", "sim_files/a.json", "sim_price_fetch", "", ""),
        ("sim_api", "https://www.alphavantage.co/query?function=SIMULATED&symbol=SIMC&apikey=SIMULATEDKEY123", "2026-12-11 13:41:00 +0800", "200", "1", "0", "sim_files/b.json", "sim_price_fetch", "", ""),
        ("sim_tw", "https://www.twse.example/rwd?stockNo=9101", "2026-12-11 13:33:00 +0800", "404", "1", "0", "sim_files/c.json", "sim_price_fetch", "", ""),
        ("sim_other", "https://data.example.org/series?token=REDACTED", "2026-12-11 09:00:00 +0800", "200", "1", "0", "sim_files/d.json", "sim_measure_fetch", "", ""),
        ("sim_api", "https://www.alphavantage.co/query?function=SIMULATED&apikey=REDACTED", "2026-12-10 10:00:00 +0800", "200", "1", "0", "sim_files/e.json", "sim_probe", "", ""),
        ("sim_other", "https://data.example.org/x?api_key=SIMULATEDOTHERKEY9", "2026-12-10 11:00:00 +0800", "200", "1", "0", "sim_files/f.json", "sim_probe", "", ""),
    ]
    write_tsv(paths["Download index.tsv"], index_columns, index_rows)
    for name in ("a.json", "c.json", "e.json"):
        (paths["sim_files"] / name).write_text("SIMULATED", encoding="utf-8")
    return paths


def listing_of(root):
    """Every file and folder below `root` with its size and time of last change, to show that a run wrote nothing."""
    result = []
    for folder, folder_names, file_names in os.walk(root):
        for name in sorted(folder_names) + sorted(file_names):
            status = os.stat(Path(folder) / name)
            result.append((str(Path(folder) / name), status.st_size, status.st_mtime_ns))
    return sorted(result)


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


def all_arguments(paths, pipeline):
    return [
        "all", "--entity-master", paths["entity_master.tsv"], "--sample", paths["sample.tsv"], "--tw-dir", paths["tw"], "--us-dir", paths["us"],
        "--pipeline-dir", paths[pipeline], "--submissions-zip", paths["submissions.zip"], "--stage2-raw-dir", paths["stage2"], "--download-index", paths["Download index.tsv"],
    ]


class SmallHelpers(unittest.TestCase):
    def test_text_of(self):
        self.assertEqual(probes.text_of(True), "yes")
        self.assertEqual(probes.text_of(False), "no")
        self.assertEqual(probes.text_of(None), "absent")
        self.assertEqual(probes.text_of(0.1 + 0.2), "0.30000000000000004")
        self.assertEqual(probes.text_of("a\tb\nc"), "a b c")
        self.assertEqual(probes.text_of(7), "7")

    def test_fraction_to_decimals_rounds_half_up_exactly(self):
        self.assertEqual(probes.fraction_to_decimals(Fraction(1, 8), 2), "0.13")  # 0.125: half up gives 0.13, half even would give 0.12
        self.assertEqual(probes.fraction_to_decimals(Fraction(2, 3), 6), "0.666667")
        self.assertEqual(probes.fraction_to_decimals(Fraction(5, 6), 6), "0.833333")
        self.assertEqual(probes.fraction_to_decimals(Fraction(100, 9), 4), "11.1111")
        self.assertEqual(probes.fraction_to_decimals(0, 2), "0.00")

    def test_number_or_none(self):
        self.assertEqual(probes.number_or_none("1,000.50"), 1000.5)
        self.assertIsNone(probes.number_or_none("2:1"))
        self.assertIsNone(probes.number_or_none(None))
        self.assertIsNone(probes.number_or_none("nan"))

    def test_previous_month(self):
        self.assertEqual(probes.previous_month("2020-04"), "2020-03")
        self.assertEqual(probes.previous_month("2020-01"), "2019-12")

    def test_add_counts_changes_no_argument(self):
        total, part = {"a": 1}, {"a": 2, "b": 3}
        self.assertEqual(probes.add_counts(total, part), {"a": 3, "b": 3})
        self.assertEqual((total, part), ({"a": 1}, {"a": 2, "b": 3}))

    def test_a_path_inside_a_folder_named_secrets_is_refused(self):
        self.assertTrue(probes.has_secrets_component("/x/Secrets/y.tsv"))
        self.assertFalse(probes.has_secrets_component("/x/Secrets of the trade/y.tsv"))
        with self.assertRaises(PermissionError):
            probes.checked_path("/x/Secrets/y.tsv")
        with self.assertRaises(PermissionError):
            list(probes.iter_tsv_rows("/x/Secrets/y.tsv"))


class Probe1RealizedWeights(unittest.TestCase):
    def setUp(self):
        self.result = probes.compute_realized_weights(master_dictionaries(), sample_dictionaries(), {"TW": ["9101", "9102", "9106", "9999"], "US": ["SIMA", "SIMB", "SIMC", "SIMK"]})

    def test_symbols_from_price_file_names(self):
        found = probes.symbols_from_price_file_names(["9101_2020.json", "9101_2021.json", "9102_2020.json", "readme.txt"], ["SIMA_monthly_adj.json", "SIMA_splits.json", "SIMZ_splits.json", "other.json"])
        self.assertEqual(found["TW"], ["9101", "9102"])
        self.assertEqual(found["US"], ["SIMA"])  # SIMZ has a splits file only and is no company with data
        self.assertEqual(found["tw_files_by_symbol"]["9101"], ["9101_2020.json", "9101_2021.json"])
        self.assertEqual(found["us_symbols_with_splits_file"], ["SIMA", "SIMZ"])
        self.assertEqual(found["names_of_another_form"], 2)

    def test_class_of_symbol(self):
        train, test = {"side": TRAIN}, {"side": TEST}
        self.assertEqual(probes.class_of_symbol([]), "not_in_the_entity_master")
        self.assertEqual(probes.class_of_symbol([train]), "one_training_side_row")
        self.assertEqual(probes.class_of_symbol([test]), "not_training_side")
        self.assertEqual(probes.class_of_symbol([train, test]), "not_training_side")
        self.assertEqual(probes.class_of_symbol([train, train]), "several_training_side_rows")

    def test_equals_to_recorded_decimals(self):
        self.assertTrue(probes.equals_to_recorded_decimals("4.816667", Fraction(289, 60)))  # 289 / 60 = 4.81666...
        self.assertFalse(probes.equals_to_recorded_decimals("4.816666", Fraction(289, 60)))
        self.assertTrue(probes.equals_to_recorded_decimals("0.125", Fraction(1, 8)))
        self.assertTrue(probes.equals_to_recorded_decimals("3", Fraction(7, 2)))  # half a unit away counts as equal
        self.assertIsNone(probes.equals_to_recorded_decimals("abc", Fraction(1, 8)))

    def test_prefix_check(self):
        rows = [{"entity_id": "a", "rank": "2"}, {"entity_id": "b", "rank": "1"}, {"entity_id": "c", "rank": "10"}]
        self.assertTrue(probes.data_is_the_first_rows_of_the_order(rows, "rank", ["b"]))
        self.assertTrue(probes.data_is_the_first_rows_of_the_order(rows, "rank", ["a", "b"]))
        self.assertFalse(probes.data_is_the_first_rows_of_the_order(rows, "rank", ["a"]))
        self.assertFalse(probes.data_is_the_first_rows_of_the_order(rows, "rank", ["b", "c"]))  # rank 10 comes after rank 2: ranks are compared as numbers
        self.assertFalse(probes.data_is_the_first_rows_of_the_order(rows, "rank", ["a", "b", "c", "d"]))
        self.assertIsNone(probes.data_is_the_first_rows_of_the_order(rows, "no_such_column", ["a"]))

    def test_weights_by_hand(self):
        strata = self.result["strata_with_data"]
        self.assertEqual(sorted(strata), ["SIM_A", "SIM_B", "SIM_C"])
        # SIM_A: R = 5, N = 6, n = 4, f = 2 (9101, 9102): R / f = 2.5, n / f = 2
        self.assertEqual((strata["SIM_A"]["R"], strata["SIM_A"]["N"], strata["SIM_A"]["n"], strata["SIM_A"]["f"]), (5, 6, 4, 2))
        self.assertEqual((strata["SIM_A"]["weight_R_over_f"], strata["SIM_A"]["factor_n_over_f"]), (Fraction(5, 2), Fraction(2)))
        self.assertEqual(strata["SIM_A"]["recorded_ipw_weight_values"], ["1.250000"])
        # SIM_B: R = 8, N = 10, n = 3, f = 2 (SIMA, SIMC): R / f = 4, n / f = 1.5
        self.assertEqual((strata["SIM_B"]["R"], strata["SIM_B"]["N"], strata["SIM_B"]["n"], strata["SIM_B"]["f"]), (8, 10, 3, 2))
        self.assertEqual((strata["SIM_B"]["weight_R_over_f"], strata["SIM_B"]["factor_n_over_f"]), (Fraction(4), Fraction(3, 2)))
        # SIM_C: R = 3, N = 4, n = 1, f = 1 (SIMK): R / f = 3, n / f = 1
        self.assertEqual((strata["SIM_C"]["R"], strata["SIM_C"]["N"], strata["SIM_C"]["n"], strata["SIM_C"]["f"]), (3, 4, 1, 1))
        self.assertEqual((strata["SIM_C"]["weight_R_over_f"], strata["SIM_C"]["factor_n_over_f"]), (Fraction(3), Fraction(1)))
        self.assertEqual(self.result["largest_factor_divided_by_smallest"], Fraction(2))  # 2 / 1
        self.assertEqual(self.result["weight_frame_by_company"], {"SIM_TW_1": 3, "SIM_TW_2": 3, "SIM_US_1": 5, "SIM_US_3": 5, "SIM_US_11": 4})  # N / f: 6/2, 10/2, 4/1
        self.assertEqual(self.result["weight_train_by_company"]["SIM_US_3"], 4)

    def test_counts_by_hand(self):
        self.assertEqual(self.result["symbol_classes"], {"one_training_side_row": 5, "several_training_side_rows": 0, "not_training_side": 2, "not_in_the_entity_master": 1})
        self.assertEqual(self.result["companies_with_data"], 5)
        self.assertEqual(self.result["companies_with_data_by_jurisdiction"], {"TW": 2, "US": 3})
        self.assertEqual(self.result["observed_entity_ids"], ["SIM_TW_1", "SIM_TW_2", "SIM_US_1", "SIM_US_11", "SIM_US_3"])
        self.assertEqual(self.result["strata_in_the_sample_file_by_n"], {4: 1, 3: 1, 1: 2})
        self.assertEqual((self.result["strata_in_the_sample_file"], self.result["strata_in_the_sample_file_without_data"]), (4, 1))
        self.assertEqual((self.result["strata_of_the_training_side"], self.result["strata_of_the_training_side_without_data"]), (4, 1))
        self.assertEqual((self.result["training_side_companies_in_the_strata_with_data"], self.result["training_side_companies_in_all_strata"]), (16, 18))  # 5 + 8 + 3; plus 2 of SIM_D

    def test_recorded_columns_by_hand(self):
        checks = self.result["checks"]
        self.assertEqual(checks["sample_rows"], 9)
        self.assertEqual(checks["sample_rows_that_are_a_training_side_row_of_the_entity_master"], 9)
        self.assertEqual(checks["sample_rows_whose_stratum_equals_that_of_the_entity_master"], 9)
        self.assertEqual(checks["sample_rows_whose_stratum_train_n_equals_R"], 9)
        self.assertEqual(checks["sample_rows_whose_stratum_batch1_n_equals_n"], 9)
        self.assertEqual(checks["sample_rows_whose_ipw_weight_equals_R_over_n_to_the_decimals_recorded"], 8)  # the row of SIM_C records 9 instead of 3
        self.assertEqual(checks["sample_rows_whose_ipw_weight_equals_stratum_train_n_over_stratum_batch1_n_to_the_decimals_recorded"], 8)
        self.assertEqual(checks["sample_rows_whose_draw_probability_equals_n_over_R_to_the_decimals_recorded"], 9)

    def test_taiwan_share_by_hand(self):
        # Recorded: Taiwan 2 × 1.25 = 2.5; all = 2.5 + 2 × 2.666667 + 9 = 16.833334
        self.assertEqual(self.result["taiwan_share_of_weight_recorded"], Fraction("2.5") / Fraction("16.833334"))
        # R / f: Taiwan 2 × 2.5 = 5; all = 5 + 2 × 4 + 3 = 16
        self.assertEqual(self.result["taiwan_share_of_weight_R_over_f"], Fraction(5, 16))
        self.assertEqual(self.result["companies_with_data_without_a_recorded_weight"], 0)

    def test_prefix_answers_by_hand(self):
        strata = self.result["strata_with_data"]
        self.assertTrue(strata["SIM_A"]["first_f_rows_by_stratum_draw_rank"])  # draw ranks 1 and 2 are SIM_TW_1 and SIM_TW_2
        self.assertFalse(strata["SIM_A"]["first_f_rows_by_batch1_priority_rank"])  # priority ranks 1 and 2 are SIM_TW_2 and SIM_TW_3
        self.assertTrue(strata["SIM_B"]["first_f_rows_by_stratum_draw_rank"])
        self.assertTrue(strata["SIM_B"]["first_f_rows_by_batch1_priority_rank"])
        self.assertTrue(strata["SIM_C"]["first_f_rows_by_stratum_draw_rank"])

    def test_a_company_with_data_outside_the_sample_file(self):
        result = probes.compute_realized_weights(master_dictionaries(), sample_dictionaries(), {"TW": ["9105"], "US": []})
        self.assertEqual(result["companies_with_data_that_have_no_row_in_the_sample_file"], 1)
        self.assertFalse(result["strata_with_data"]["SIM_A"]["first_f_rows_by_stratum_draw_rank"])
        self.assertEqual(result["companies_with_data_without_a_recorded_weight"], 1)
        self.assertIsNone(result["taiwan_share_of_weight_recorded"])

    def test_lines_hold_no_identifier_and_no_symbol(self):
        text = "\n".join(probes.format_line(line) for line in probes.lines_of_realized_weights(self.result))
        for forbidden in ("SIM_TW_", "SIM_US_", "9101", "9106", "SIMA", "SIMB"):
            self.assertNotIn(forbidden, text)
        self.assertIn("realized-weights\tSIM_A\tweight_R_over_f\t2.5", text)
        self.assertIn("realized-weights\tSIM_B\tfactor_n_over_f\t1.5", text)

    def test_comparison_with_the_pipelines_function(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            before = listing_of(folder)
            module, reason = probes.load_pipeline_module(paths["pipeline_with"], "core/scoring.py")
            self.assertEqual(reason, "")
            lines = {line[1:3]: line[3] for line in probes.lines_of_pipeline_weight_comparison(module, reason, self.result, master_dictionaries())}
            self.assertIs(lines[("function_present", "core.scoring.compute_realized_stratum_ipw_weights")], True)
            for basis in ("train", "frame"):
                case = "pipeline_function_weight_basis_" + basis
                self.assertEqual(lines[(case, "largest_absolute_difference_between_its_weights_and_this_programs")], 0.0)
                self.assertEqual((lines[(case, "companies_in_its_result")], lines[(case, "covered_strata")], lines[(case, "missing_strata")], lines[(case, "is_partial_frame")]), (5, 3, 1, True))
            module, reason = probes.load_pipeline_module(paths["pipeline_without"], "core/scoring.py")
            self.assertEqual(probes.lines_of_pipeline_weight_comparison(module, reason, self.result, master_dictionaries()), [("realized-weights", "function_present", "core.scoring.compute_realized_stratum_ipw_weights", False)])
            self.assertEqual(probes.load_pipeline_module(paths["pipeline_with"], "core/no_such_file.py"), (None, "file_absent"))
            self.assertEqual(listing_of(folder), before)  # loading wrote nothing, in particular no __pycache__
            self.assertNotIn("pipeline_copy_core_scoring_py", sys.modules)

    def test_a_pipeline_function_that_fails_is_reported_by_type_only(self):
        module = type(sys)("simulated")
        exec("def compute_realized_stratum_ipw_weights(ids, rows, *, side, weight_basis):\n    raise ValueError('SIMULATED message with the identifier ' + ids[0])\n", module.__dict__)
        lines = probes.lines_of_pipeline_weight_comparison(module, "", self.result, master_dictionaries())
        self.assertIn(("realized-weights", "pipeline_function_weight_basis_train", "call_failed_with", "ValueError"), lines)
        self.assertNotIn("SIM_", "\n".join(probes.format_line(line) for line in lines))

    def test_a_module_that_cannot_be_loaded_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "core").mkdir()
            (Path(folder) / "core" / "scoring.py").write_text("from core.no_such_sibling_SIMULATED import x\n", encoding="utf-8")
            module, reason = probes.load_pipeline_module(folder, "core/scoring.py")
            self.assertIsNone(module)
            self.assertEqual(reason, "not_loadable:ModuleNotFoundError")

    def test_matching_source_lines(self):
        text = ["a = 1\n", "    w = row['ipw_weight']  # " + "x" * 300 + "\n", "p = draw_probability\n", "nothing\n"]
        found = list(probes.matching_source_lines(text, ("ipw_weight", "draw_probability")))
        self.assertEqual([number for number, _ in found], [2, 3])
        self.assertEqual(len(found[0][1]), 160)
        self.assertTrue(found[0][1].startswith("w = row['ipw_weight']"))


class Probe2VeryCompleteAndTrainingShare(unittest.TestCase):
    def test_the_rule(self):
        self.assertTrue(probes.satisfies_very_complete_rule({"sec_tagged_reporter": "yes", "anchor_ge80_count": "9", "xbrl_n_fys": "5"}))
        self.assertFalse(probes.satisfies_very_complete_rule({"sec_tagged_reporter": "yes", "anchor_ge80_count": "8", "xbrl_n_fys": "5"}))
        self.assertFalse(probes.satisfies_very_complete_rule({"sec_tagged_reporter": "yes", "anchor_ge80_count": "9", "xbrl_n_fys": "4"}))
        self.assertFalse(probes.satisfies_very_complete_rule({"sec_tagged_reporter": "no", "anchor_ge80_count": "12", "xbrl_n_fys": "9"}))
        self.assertIsNone(probes.satisfies_very_complete_rule({"sec_tagged_reporter": "yes", "anchor_ge80_count": "", "xbrl_n_fys": "9"}))

    def test_half_up_rounding_in_exact_decimal_arithmetic(self):
        self.assertEqual([probes.round_half_up_of_share(size, "0.2") for size in (1, 2, 3, 5, 7, 8, 12, 13)], [0, 0, 1, 1, 1, 2, 2, 3])  # 0.2 0.4 0.6 1.0 1.4 1.6 2.4 2.6
        self.assertEqual([probes.round_half_up_of_share(size, "0.5") for size in (1, 3, 5)], [1, 2, 3])  # 0.5 1.5 2.5: half even would give 0 2 2
        self.assertEqual(probes.round_half_up_of_share(289 + 72, "0.2"), 72)  # 361 × 0.2 = 72.2
        self.assertEqual(probes.round_half_up_of_share(15, "0.1"), 2)  # 1.5 exactly; in binary floating point 15 × 0.1 is 1.5000000000000002

    def test_counts_by_hand(self):
        result = probes.compute_very_complete_and_training_share(iter(master_dictionaries()))
        counts = result["counts"]
        self.assertEqual(counts["rows"], 22)
        self.assertEqual(result["distinct_values"], {"no": 19, "yes": 3})  # yes: SIM_US_1, SIM_US_2, SIM_US_5
        self.assertEqual(counts["rows_with_is_very_complete_v1_equal_to_yes"], 3)
        self.assertEqual(counts["rows_that_satisfy_the_rule_tagged_and_anchor_ge80_count_at_least_9_and_xbrl_n_fys_at_least_5"], 2)  # SIM_US_1 (10, 6) and SIM_US_2 (9, 5); SIM_US_3 has 4 years, SIM_US_5 has 8 anchors
        self.assertEqual(counts["rows_where_the_rule_and_the_column_disagree"], 1)  # SIM_US_5
        self.assertEqual(counts["rows_tagged_with_anchor_ge90_count_equal_to_12"], 2)  # SIM_US_1, SIM_US_3
        self.assertEqual(counts["rows_tagged_with_anchor_ge90_count_at_least_11"], 3)  # and SIM_US_2
        self.assertEqual(counts["rows_whose_counts_are_no_whole_numbers"], 0)
        self.assertEqual(result["strata"], 4)
        self.assertEqual({stratum: (entry["size"], entry["train"]) for stratum, entry in result["per_stratum"].items()}, {"SIM_A": (6, 5), "SIM_B": (10, 8), "SIM_C": (4, 3), "SIM_D": (2, 2)})
        self.assertEqual((result["smallest_training_share"], result["largest_training_share"]), (Fraction(3, 4), Fraction(1)))
        self.assertEqual(result["largest_over_smallest_minus_1_percent"], Fraction(100, 3))  # 1 / 0.75 − 1 = 33.33...%
        self.assertEqual(result["strata_whose_test_side_count_is_not_the_half_up_rounding"], 0)  # 6 × 0.2 = 1.2 → 1; 10 × 0.2 = 2; 4 × 0.2 = 0.8 → 1; 2 × 0.2 = 0.4 → 0
        text = "\n".join(probes.format_line(line) for line in probes.lines_of_very_complete_and_training_share(result))
        self.assertIn("very-complete-and-training-share\tSIM_A\ttraining_share\t0.833333", text)
        self.assertIn("\tsummary\tsmallest_training_share\t0.750000", text)
        self.assertIn("\tsummary\tlargest_training_share\t1.000000", text)
        self.assertIn("\tsummary\tlargest_share_divided_by_smallest_share_minus_1_in_percent\t33.3333", text)
        self.assertIn("\tdistinct_values_of_is_very_complete_v1\trows_with_the_value_no\t19", text)

    def test_a_stratum_that_is_not_rounded_half_up_is_counted(self):
        rows = [{"sampling_stratum_id": "SIM_X", "side": TEST if index < 2 else TRAIN} for index in range(5)]  # 5 × 0.2 = 1, but 2 are on the test side
        rows += [{"sampling_stratum_id": "SIM_Y", "side": TEST if index < 1 else TRAIN} for index in range(5)]
        result = probes.compute_very_complete_and_training_share(rows)
        self.assertEqual(result["strata_whose_test_side_count_is_not_the_half_up_rounding"], 1)
        self.assertEqual(result["counts"]["rows_whose_counts_are_no_whole_numbers"], 10)


class Probe3PriceFields(unittest.TestCase):
    def test_bins(self):
        # The values are binary fractions, so that the distance from 1 is exact: 3/64 = 0.046875, 1/16 = 0.0625, 3/16 = 0.1875, 13/64 = 0.203125.
        self.assertEqual(probes.bin_of_q(1.0), "within_5_percent_of_1")
        self.assertEqual(probes.bin_of_q(0.953125), "within_5_percent_of_1")
        self.assertEqual(probes.bin_of_q(1.046875), "within_5_percent_of_1")
        self.assertEqual(probes.bin_of_q(1.0625), "within_20_percent_of_1_but_not_5_percent")
        self.assertEqual(probes.bin_of_q(0.9375), "within_20_percent_of_1_but_not_5_percent")
        self.assertEqual(probes.bin_of_q(0.8125), "within_20_percent_of_1_but_not_5_percent")
        self.assertEqual(probes.bin_of_q(1.203125), "outside_20_percent_of_1")
        self.assertEqual(probes.bin_of_q(0.796875), "outside_20_percent_of_1")
        self.assertEqual(probes.bin_of_q(0.5), "outside_20_percent_of_1")

    def test_ratio_by_month(self):
        ratios, several = probes.ratio_by_month_of_series({"2020-01-15": {"4. close": "8", "5. adjusted close": "4"}, "2020-01-31": {"4. close": "9", "5. adjusted close": "3"}, "2020-02-28": {"4. close": "x", "5. adjusted close": "3"}, "2020-03-31": {"4. close": "5", "5. adjusted close": "0"}})
        self.assertEqual(ratios, {"2020-01": 3.0, "2020-02": None, "2020-03": None})  # the latest date of a month stands for it
        self.assertEqual(several, 1)

    def test_split_event_reasons(self):
        ratios = {"2020-01": 2.0, "2020-02": 2.0, "2020-03": 2.0, "2020-04": 1.0, "2020-06": 1.0, "2020-07": None}
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2020-04-15", "split_factor": "2.0"}, ratios), ("", 2.0, 2.0))
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2020-04-15", "split_factor": "2:1"}, ratios)[0], "factor_not_readable")
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2020-04-15", "split_factor": "0"}, ratios)[0], "factor_not_readable")
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2019-06-01", "split_factor": "2"}, ratios)[0], "no_such_month_in_the_series")
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2020-01-10", "split_factor": "2"}, ratios)[0], "no_month_before")
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2020-06-10", "split_factor": "2"}, ratios)[0], "no_such_month_in_the_series")  # 2020-05 is a gap
        self.assertEqual(probes.evaluate_split_event({"effective_date": "2020-07-10", "split_factor": "2"}, ratios)[0], "price_not_readable")
        self.assertEqual(probes.evaluate_split_event({"split_factor": "2"}, ratios)[0], "no_such_month_in_the_series")

    def test_company_with_a_planted_split_and_a_planted_dividend(self):
        counts = probes.us_company_counts(us_monthly_document("SIMA"), {"data": SIMULATED_US_SPLITS["SIMA"]}, "2026-11")
        self.assertEqual(counts["us_monthly_rows"], 5)
        self.assertEqual(counts["us_rows_whose_month_lies_after_the_window_end"], 1)  # 2026-12
        self.assertEqual(counts["us_rows_whose_highest_price_equals_the_lowest_as_text"], 1)  # 2020-04
        self.assertEqual(counts["us_rows_whose_highest_price_equals_the_lowest_as_numbers"], 1)
        self.assertEqual(counts["us_rows_with_a_dividend_amount_above_0"], 1)  # 2020-02
        self.assertEqual((counts["us_split_events"], counts["us_companies_with_at_least_one_split_event"], counts["us_companies_with_no_split_event"]), (5, 1, 0))
        self.assertEqual(counts["us_split_events_evaluated"], 1)
        # r(2020-03) = 110.4848 / 55.2424 = 2, r(2020-04) = 56.4747 / 56.4747 = 1, factor 2: direct q = (2 / 1) / 2 = 1; inverse q' = (1 / 2) / 2 = 0.25; r unchanged q'' = 2
        self.assertEqual(counts["us_split_events|reading_direct|within_5_percent_of_1"], 1)
        self.assertEqual(counts["us_split_events|reading_inverse|outside_20_percent_of_1"], 1)
        self.assertEqual(counts["us_split_events|reading_r_unchanged|outside_20_percent_of_1"], 1)
        self.assertEqual(counts["us_split_events|reading_factor_squared|outside_20_percent_of_1"], 1)  # 2 / 4 = 0.5
        self.assertEqual(counts["us_split_events_with_a_factor_above_1|reading_direct|within_5_percent_of_1"], 1)
        self.assertEqual(counts["us_split_events_with_a_factor_above_1"], 4)  # 2, 3, 2, 2; the fifth factor is not readable
        self.assertNotIn("us_split_events_with_a_factor_below_1", counts)
        # Month pairs: (2020-01, 2020-02) has the dividend and r falls from 100.4646 / 49.7373 to 2; the later months of the other pairs are effective months of split events (2020-03, 2020-04) or have no month before (2026-12).
        self.assertEqual(counts["us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_differs_by_more_than_rounding"], 1)
        self.assertEqual(counts["us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_is_smaller_in_the_later_month"], 1)
        self.assertEqual(sum(value for key, value in counts.items() if key.startswith("us_month_pairs_outside_split_months|") and "r_is_smaller" not in key), 1)
        self.assertEqual((counts["us_month_pairs_left_out_because_the_later_month_is_an_effective_month_of_a_split_event"], counts["us_months_whose_month_before_is_not_in_the_series"]), (2, 2))  # 2020-03 and 2020-04; 2020-01 and 2026-12
        self.assertEqual(counts["us_split_events_not_evaluated|no_such_month_in_the_series"], 2)  # 2019-06, and 2026-12 whose month before is a gap
        self.assertEqual(counts["us_split_events_not_evaluated|no_month_before"], 1)  # 2020-01
        self.assertEqual(counts["us_split_events_not_evaluated|factor_not_readable"], 1)
        self.assertNotIn("us_companies_with_no_split_event_in_which_r_is_not_constant", counts)
        self.assertTrue(all(isinstance(value, int) for value in counts.values()))

    def test_the_inverse_reading_is_found_when_the_data_is_the_other_way_round(self):
        document = {"Monthly Adjusted Time Series": {"2020-03-31": {"4. close": "55.0000", "5. adjusted close": "55.0000"}, "2020-04-30": {"4. close": "112.0000", "5. adjusted close": "56.0000"}}}
        counts = probes.us_company_counts(document, {"data": [{"effective_date": "2020-04-01", "split_factor": "2"}]}, "2026-11")
        self.assertEqual(counts["us_split_events|reading_inverse|within_5_percent_of_1"], 1)  # (2 / 1) / 2 = 1
        self.assertEqual(counts["us_split_events|reading_direct|outside_20_percent_of_1"], 1)  # (1 / 2) / 2 = 0.25

    def test_an_adjusted_close_that_ignores_the_split_is_found(self):
        document = {"Monthly Adjusted Time Series": {"2020-03-31": {"4. close": "110.0000", "5. adjusted close": "110.0000"}, "2020-04-30": {"4. close": "56.0000", "5. adjusted close": "56.0000"}}}
        counts = probes.us_company_counts(document, {"data": [{"effective_date": "2020-04-01", "split_factor": "2"}]}, "2026-11")
        self.assertEqual(counts["us_split_events|reading_r_unchanged|within_5_percent_of_1"], 1)  # r = 1 in both months
        self.assertEqual(counts["us_split_events|reading_direct|outside_20_percent_of_1"], 1)  # 1 / 2 = 0.5
        self.assertEqual(counts["us_split_events|reading_inverse|outside_20_percent_of_1"], 1)

    def test_a_factor_below_1_and_the_reading_of_the_squared_factor(self):
        # SIMULATED reverse split with the factor 0.25 in which r moves by 0.0625 = 0.25 x 0.25: r(2020-03) = 5 / 80 = 0.0625, r(2020-04) = 1
        document = {"Monthly Adjusted Time Series": {"2020-03-31": {"4. close": "5.0000", "5. adjusted close": "80.0000"}, "2020-04-30": {"4. close": "21.0000", "5. adjusted close": "21.0000"}}}
        counts = probes.us_company_counts(document, {"data": [{"effective_date": "2020-04-01", "split_factor": "0.25"}]}, "2026-11")
        self.assertEqual(counts["us_split_events_with_a_factor_below_1"], 1)
        self.assertEqual(counts["us_split_events|reading_factor_squared|within_5_percent_of_1"], 1)  # 0.0625 / 0.0625 = 1
        self.assertEqual(counts["us_split_events_with_a_factor_below_1|reading_factor_squared|within_5_percent_of_1"], 1)
        self.assertEqual(counts["us_split_events|reading_direct|outside_20_percent_of_1"], 1)  # 0.0625 / 0.25 = 0.25
        self.assertEqual(counts["us_split_events|reading_inverse|outside_20_percent_of_1"], 1)  # 16 / 0.25 = 64
        self.assertEqual(counts["us_split_events|reading_r_unchanged|outside_20_percent_of_1"], 1)  # 0.0625

    def test_month_pairs_and_the_rounding_of_the_recorded_decimals(self):
        self.assertEqual(probes.half_unit_of_last_decimal("12.3400"), 0.00005)
        self.assertEqual(probes.half_unit_of_last_decimal("1,012"), 0.5)
        # SIMULATED: r = 10.00 / 3.33 = 3.0030 and 20.00 / 6.67 = 2.9985 differ by 0.15%; rounding to two decimals can explain 0.005/10 + 0.005/3.33 + 0.005/20 + 0.005/6.67 = 0.30%: the same up to rounding.
        # Then r = 30.00 / 6.67 = 4.4978: differs. Then 2020-04 with a dividend and the same r as 2020-03; 2020-05 is left out; 2020-07 has no month before.
        series = {
            "2020-01-31": {"4. close": "10.00", "5. adjusted close": "3.33", "7. dividend amount": "0"},
            "2020-02-28": {"4. close": "20.00", "5. adjusted close": "6.67", "7. dividend amount": "0"},
            "2020-03-31": {"4. close": "30.00", "5. adjusted close": "6.67", "7. dividend amount": "0"},
            "2020-04-30": {"4. close": "30.00", "5. adjusted close": "6.67", "7. dividend amount": "0.5"},
            "2020-05-29": {"4. close": "90.00", "5. adjusted close": "6.67", "7. dividend amount": "0"},
            "2020-07-31": {"4. close": "90.00", "5. adjusted close": "6.67", "7. dividend amount": "0"},
        }
        ratios, _ = probes.ratio_by_month_of_series(series)
        bounds = probes.rounding_bound_by_month_of_series(series)
        self.assertAlmostEqual(bounds["2020-01"], 0.005 / 10 + 0.005 / 3.33, places=15)
        counts = probes.month_pair_counts(ratios, bounds, {"2020-04": True}, {"2020-05"})
        self.assertEqual(counts, {
            "us_month_pairs_outside_split_months|no_dividend_in_the_later_month|r_is_the_same_up_to_rounding": 1,
            "us_month_pairs_outside_split_months|no_dividend_in_the_later_month|r_differs_by_more_than_rounding": 1,
            "us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_is_the_same_up_to_rounding": 1,
            "us_months_whose_month_before_is_not_in_the_series": 2,  # 2020-01 and, after the gap, 2020-07
            "us_month_pairs_left_out_because_the_later_month_is_an_effective_month_of_a_split_event": 1,  # 2020-05
        })
        self.assertEqual(sum(counts.values()), len(series))  # every month of the series is in exactly one count

    def test_companies_without_a_split_event(self):
        counts = probes.us_company_counts(us_monthly_document("SIMC"), {"data": []}, "2026-11")
        self.assertEqual(counts["us_companies_with_no_split_event"], 1)
        self.assertEqual(counts["us_companies_with_no_split_event_in_which_r_is_not_constant"], 1)  # r = 10.4646/9.9696, 1, 1
        self.assertEqual(counts["us_months_with_a_dividend_above_0_in_those_companies"], 1)
        self.assertEqual(counts["us_month_pairs_outside_split_months|dividend_above_0_in_the_later_month|r_is_smaller_in_the_later_month"], 1)  # (2021-01, 2021-02)
        self.assertEqual(counts["us_month_pairs_outside_split_months|no_dividend_in_the_later_month|r_is_the_same_up_to_rounding"], 1)  # (2021-02, 2021-03)
        counts = probes.us_company_counts(us_monthly_document("SIMK"), {"data": []}, "2026-11")
        self.assertEqual(counts["us_companies_with_no_split_event_in_which_r_is_constant"], 1)
        self.assertEqual(counts["us_months_with_a_dividend_above_0_in_the_companies_with_constant_r"], 0)
        self.assertEqual((counts["us_rows_whose_highest_price_equals_the_lowest_as_text"], counts["us_rows_whose_highest_price_equals_the_lowest_as_numbers"]), (0, 1))  # "5.2727" and "5.27270"
        counts = probes.us_company_counts(us_monthly_document("SIMK"), None, "2026-11")
        self.assertEqual(counts["us_companies_without_a_readable_splits_file"], 1)
        self.assertNotIn("us_companies_with_no_split_event", counts)

    def test_taiwan_file(self):
        document = {"stat": "OK", "fields": TW_FIELDS, "data": [[109, 1, "50.1000", "48.1000"], [109, 2, "51.1000", "51.1000"], [109, 3, "1,000.1000", "1000.1000"], [109, 4]]}
        counts = probes.tw_file_counts(document)
        self.assertEqual((counts["tw_monthly_rows"], counts["tw_rows_whose_highest_price_equals_the_lowest_as_text"], counts["tw_rows_whose_highest_price_equals_the_lowest_as_numbers"], counts["tw_rows_without_the_two_price_columns"]), (4, 1, 2, 1))
        self.assertEqual(probes.tw_file_counts({"stat": "SIMULATED no data"}), {"tw_files_read": 1, "tw_files_whose_stat_is_not_OK_or_without_rows_list": 1})
        moved = {"stat": "OK", "fields": ["最低價", "x", "最高價"], "data": [["7.1000", "9", "7.1000"], ["7.1000", "7.1000", "8.1000"]]}
        self.assertEqual(probes.tw_file_counts(moved)["tw_rows_whose_highest_price_equals_the_lowest_as_text"], 1)  # the columns are found by their names

    def test_files_of_companies_not_on_the_training_side_are_not_opened(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            opened = []

            def recording_reader(path):
                opened.append(Path(path).name)
                return probes.read_json_file_bounded(path, 1_000_000)

            counts = probes.compute_price_field_counts(paths["us"], paths["tw"], master_dictionaries(), "2026-11", sorted(os.listdir(paths["us"])), sorted(os.listdir(paths["tw"])), recording_reader)
            self.assertEqual(sorted(opened), ["9101_2020.json", "9101_2021.json", "9102_2020.json", "SIMA_monthly_adj.json", "SIMA_splits.json", "SIMC_monthly_adj.json", "SIMC_splits.json", "SIMK_monthly_adj.json", "SIMK_splits.json"])
            self.assertEqual(counts["us_companies_not_opened_because_the_symbol_is_not_training_side"], 1)  # SIMB
            self.assertEqual(counts["tw_companies_not_opened_because_the_symbol_is_not_training_side"], 1)  # 9106
            self.assertEqual(counts["tw_companies_not_opened_because_the_symbol_is_not_in_the_entity_master"], 1)  # 9999
            self.assertEqual((counts["us_files_in_the_folder"], counts["us_monthly_files"], counts["us_splits_files"], counts["us_companies"]), (8, 4, 4, 4))
            self.assertEqual((counts["us_monthly_rows"], counts["us_rows_with_a_dividend_amount_above_0"], counts["us_split_events"]), (10, 2, 5))  # 5 + 3 + 2 rows
            self.assertEqual((counts["us_companies_with_at_least_one_split_event"], counts["us_companies_with_no_split_event"]), (1, 2))
            self.assertEqual((counts["tw_files_in_the_folder"], counts["tw_companies"], counts["tw_files_read"], counts["tw_monthly_rows"]), (5, 4, 3, 3))
            self.assertEqual((counts["tw_rows_whose_highest_price_equals_the_lowest_as_text"], counts["tw_rows_whose_highest_price_equals_the_lowest_as_numbers"], counts["tw_files_whose_stat_is_not_OK_or_without_rows_list"]), (1, 2, 1))

    def test_a_file_larger_than_the_limit_is_not_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "big.json"
            path.write_text(json.dumps({"SIMULATED": "x" * 100}), encoding="utf-8")
            self.assertEqual(probes.read_json_file_bounded(path, 10), (None, "larger_than_the_limit"))
            self.assertEqual(probes.read_json_file_bounded(path, 1000)[1], "")
            path.write_text(NOT_TO_BE_OPENED, encoding="utf-8")
            self.assertEqual(probes.read_json_file_bounded(path, 1000), (None, "not_readable_as_json"))


class Probe4FilerStatusDrift(unittest.TestCase):
    def test_classification_of_forms(self):
        self.assertEqual(probes.status_of_flags(True, False), "domestic")
        self.assertEqual(probes.status_of_flags(False, True), "foreign")
        self.assertEqual(probes.status_of_flags(True, True), "mixed_domestic_foreign")
        self.assertEqual(probes.status_of_flags(False, False), "")
        forms = ["10-K", "20-F", "8-K", "6-K", "10-Q/A", "40-F/A"]
        dates = ["2019-01-01", "2018-12-31", "2010-01-01", "2023-01-01", "2022-12-31", "2023-01-01"]
        self.assertEqual(probes.form_flags_up_to_cutoff(forms, dates, "2018-11"), (False, False))  # only the 8-K
        self.assertEqual(probes.form_flags_up_to_cutoff(forms, dates, "2018-12"), (False, True))  # the cutoff month is included
        self.assertEqual(probes.form_flags_up_to_cutoff(forms, dates, "2022-12"), (True, True))
        self.assertEqual(probes.form_flags_up_to_cutoff(["10-K405", "10-KT", "20-FR12B"], ["2000-01-01"] * 3, "2022-12"), (False, False))  # only the nine forms named count
        self.assertEqual(probes.form_flags_up_to_cutoff(["10-K"], [""], "2022-12"), (False, False))  # a filing without a date is not counted
        self.assertEqual(probes.form_flags_up_to_cutoff(None, None, "2022-12"), (False, False))

    def test_statuses_over_several_members(self):
        members = [(["20-F"], ["2023-01-15"]), (["10-K", "8-K"], ["2015-01-01", "2014-01-01"])]
        self.assertEqual(probes.statuses_at_cutoffs(members[:1], ["2018-12", "2022-12", "2023-12"]), {"2018-12": "", "2022-12": "", "2023-12": "foreign"})
        self.assertEqual(probes.statuses_at_cutoffs(members, ["2018-12", "2023-12"]), {"2018-12": "domestic", "2023-12": "mixed_domestic_foreign"})

    def test_reading_of_members(self):
        self.assertEqual(probes.forms_and_dates_of_main_member({"filings": {"recent": {"form": ["10-K"], "filingDate": ["2020-01-01"]}}}), (["10-K"], ["2020-01-01"]))
        self.assertEqual(probes.forms_and_dates_of_main_member({"filings": None}), ([], []))
        self.assertEqual(probes.forms_and_dates_of_main_member([]), ([], []))
        self.assertEqual(probes.forms_and_dates_of_older_member({"form": ["10-K"], "filingDate": ["2020-01-01"]}), (["10-K"], ["2020-01-01"]))
        self.assertEqual(probes.forms_and_dates_of_older_member(None), ([], []))

    def test_selection(self):
        by_cik, not_digits = probes.select_companies_for_drift(master_dictionaries() + [{"sec_cik": "12", "domestic_vs_foreign_filer": "mixed_domestic_foreign", "side": TEST}, {"sec_cik": "SIMULATED", "domestic_vs_foreign_filer": "domestic", "side": TRAIN}, {"sec_cik": "77", "domestic_vs_foreign_filer": "unknown", "side": TRAIN}])
        self.assertEqual(sorted(by_cik), ["0000000001", "0000000002", "0000000003", "0000000005", "0000000012"])
        self.assertEqual(by_cik["0000000003"], [(True, "foreign")])
        self.assertEqual(by_cik["0000000012"], [(False, "mixed_domestic_foreign")])
        self.assertEqual(not_digits, 1)

    def test_made_up_zip_of_three_companies_one_with_an_older_member(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            code, output, errors = run_main(["filer-status-drift", "--entity-master", paths["entity_master.tsv"], "--submissions-zip", paths["submissions.zip"]])
            self.assertEqual(code, 0)
            values = values_of(output)
            probe = "filer-status-drift"
            self.assertEqual(values[(probe, "selection", "entity_master_rows_selected")], "4")  # SIM_US_1, 2, 3, 5
            self.assertEqual(values[(probe, "selection", "entity_master_rows_selected_training_side")], "3")
            self.assertEqual((values[(probe, "selection", "main_members_read")], values[(probe, "selection", "main_members_absent")]), ("3", "1"))  # CIK 5 has no member
            self.assertEqual((values[(probe, "selection", "older_members_read")], values[(probe, "selection", "members_in_the_archive")]), ("1", "6"))
            self.assertEqual(values[(probe, "selection", "ciks_whose_main_member_names_an_older_member_that_is_absent_from_the_archive")], "1")  # CIK 1
            # recent_only at 2018-12: CIK 1 domestic (column domestic); CIK 2 foreign (column domestic: differs); CIK 3 no status
            case = "recent_only|cutoff=2018-12|all_companies"
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("companies_read", "companies_with_a_status_at_the_cutoff", "companies_without_a_status_at_the_cutoff", "companies_whose_status_at_the_cutoff_differs_from_the_column")], ["3", "2", "1", "1"])
            self.assertEqual(values[(probe, case, "differing_companies_as_share_of_companies_with_a_status_at_the_cutoff_percent")], "50.00")
            self.assertEqual(values[(probe, case, "differing_companies_as_share_of_companies_read_percent")], "33.33")
            self.assertEqual(values[(probe, case, "column_domestic|at_the_cutoff_foreign")], "1")
            self.assertEqual(values[(probe, case, "column_foreign|at_the_cutoff_no_status")], "1")
            case = "recent_only|cutoff=2018-12|training_side_companies"  # CIK 1 and CIK 3
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("companies_read", "companies_with_a_status_at_the_cutoff", "companies_whose_status_at_the_cutoff_differs_from_the_column", "differing_companies_as_share_of_companies_with_a_status_at_the_cutoff_percent")], ["2", "1", "0", "0.00"])
            case = "recent_only|cutoff=2022-12|all_companies"  # CIK 2 is mixed now (10-K of 2021 and 20-F of 2016): still differs
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("companies_with_a_status_at_the_cutoff", "companies_whose_status_at_the_cutoff_differs_from_the_column", "column_domestic|at_the_cutoff_mixed_domestic_foreign")], ["2", "1", "1"])
            # with_older_members at 2018-12: CIK 3 gets the 10-K of 2015 from its older member: domestic, the column says foreign
            case = "with_older_members|cutoff=2018-12|all_companies"
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("companies_read", "companies_with_a_status_at_the_cutoff", "companies_whose_status_at_the_cutoff_differs_from_the_column", "differing_companies_as_share_of_companies_with_a_status_at_the_cutoff_percent", "companies_for_which_older_members_existed")], ["3", "3", "2", "66.67", "1"])
            self.assertEqual(values[(probe, case, "column_foreign|at_the_cutoff_domestic")], "1")
            case = "with_older_members|cutoff=2018-12|training_side_companies"
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("companies_read", "companies_with_a_status_at_the_cutoff", "companies_whose_status_at_the_cutoff_differs_from_the_column", "differing_companies_as_share_of_companies_with_a_status_at_the_cutoff_percent", "companies_for_which_older_members_existed")], ["2", "2", "1", "50.00", "1"])
            self.assertNotIn("0000000001", output)
            self.assertIn("filer-status-drift\ttiming\tseconds\t", errors)

    def test_the_bound_for_trials_and_the_size_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            base = ["filer-status-drift", "--entity-master", paths["entity_master.tsv"], "--submissions-zip", paths["submissions.zip"]]
            values = values_of(run_main(base + ["--max-members", "1"])[1])
            self.assertEqual(values[("filer-status-drift", "selection", "distinct_ciks_looked_up")], "1")
            self.assertEqual(values[("filer-status-drift", "recent_only|cutoff=2018-12|all_companies", "companies_read")], "1")
            values = values_of(run_main(base + ["--max-member-bytes", "5"])[1])
            self.assertEqual(values[("filer-status-drift", "selection", "main_members_larger_than_the_limit")], "3")
            self.assertEqual(values[("filer-status-drift", "recent_only|cutoff=2018-12|all_companies", "companies_read")], "0")
            self.assertEqual(values[("filer-status-drift", "recent_only|cutoff=2018-12|all_companies", "differing_companies_as_share_of_companies_read_percent")], "absent")


class Probe5DeflationTier2(unittest.TestCase):
    def test_quantiles_by_hand(self):
        self.assertEqual(probes.quantile_linear([1.0, 2.0, 3.0, 4.0], 0.25), 1.75)  # position 0.75
        self.assertEqual(probes.quantile_linear([1.0, 2.0, 3.0, 4.0], 0.5), 2.5)
        self.assertEqual(probes.quantile_linear([1.0, 2.0, 3.0, 4.0], 0.75), 3.25)
        self.assertEqual(probes.quantile_linear([1.0, 2.0, 3.0, 4.0, 10.0], 0.75), 4.0)  # position 3
        self.assertEqual(probes.quantile_linear([5.0], 0.25), 5.0)
        self.assertIsNone(probes.quantile_linear([], 0.5))

    def test_quantiles_agree_with_numpy(self):
        try:
            import numpy
        except ImportError:
            self.skipTest("numpy is not installed")
        values = sorted([0.31, 0.59, 0.6, 0.83, 1.9, 2.2, 0.77, 0.05, 3.3, 0.66, 0.71, 0.4, 1.1, 0.9, 0.5, 0.62])  # SIMULATED
        for q in (0.0, 0.25, 0.5, 0.75, 1.0, 0.1):
            self.assertAlmostEqual(probes.quantile_linear(values, q), float(numpy.quantile(values, q, method="linear")), places=12)

    def test_summary_by_hand(self):
        audit = {
            "USD": {"methods": {}},
            "TWD": {"methods": {"method2ab_local_cpi_fixed_2025_anchor": {"std_12m_pct": 0.0}}},
            "AAA": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"std_12m_pct": 0.5}}},
            "BBB": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"std_12m_pct": 0.6}}},
            "CCC": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"std_12m_pct": 0.8}}},
            "DDD": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"std_12m_pct": 1.0}}},
            "EEE": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"std_12m_pct": 2.0}}},
            "FFF": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"std_12m_pct": float("nan")}}},
            "GGG": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"status": "insufficient_months"}}},
        }
        summary = probes.compute_tier2_summary(audit, 0.59, 0.83)
        self.assertEqual((summary["currencies"], summary["currencies_with_a_tier2_value"]), (9, 5))
        self.assertEqual((summary["smallest"], summary["first_quartile"], summary["median"], summary["third_quartile"], summary["largest"]), (0.5, 0.6, 0.8, 1.0, 2.0))
        self.assertEqual((summary["currency_of_the_smallest"], summary["currency_of_the_largest"]), ("AAA", "EEE"))
        self.assertFalse(summary["TWD_has_a_tier2_value"])
        self.assertEqual(summary["currencies_inside_the_range"], 2)  # 0.6 and 0.8
        self.assertEqual(probes.compute_tier2_summary(audit, 0.6, 0.8)["currencies_inside_the_range"], 2)  # the ends are included
        self.assertEqual(probes.compute_tier2_summary({}, 0.59, 0.83)["currencies_with_a_tier2_value"], 0)

    def test_lines_that_assign_a_literal_zero(self):
        source = SIMULATED_DEFLATION_WITH_CONSTANTS
        found, lines = probes.lines_assigning_literal_zero(source, "run_full_g1_21_empirical_audit", probes.ZERO_KEYS_OF_PROBE_5)
        self.assertTrue(found)
        self.assertEqual(len(lines), 4)  # the four keys of the dictionary; `"n_months": 0`, `"jan_jump_ratio": 1.0` and the line outside the function do not count
        self.assertEqual([source.splitlines()[number - 1].strip() for number in lines], ['"std_1m_pct": 0.0,', '"std_12m_pct": 0.0,', '"std_60m_pct": 0.0,', '"peak_to_trough_pct": 0.0,'])
        other = "def f():\n    m = {}\n    m['std_1m_pct'] = 0.0\n    m['std_12m_pct'] = 0\n    m['std_60m_pct'] = compute()\n    n = dict(peak_to_trough_pct=0.0, jan_jump_ratio=0.0)\n    m['other'] = 0.0\n"
        self.assertEqual(probes.lines_assigning_literal_zero(other, "f", probes.ZERO_KEYS_OF_PROBE_5), (True, [3, 6]))
        self.assertEqual(probes.lines_assigning_literal_zero(other, "g", probes.ZERO_KEYS_OF_PROBE_5), (False, []))

    def test_probe_on_the_two_made_up_pipeline_copies(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            probe = "deflation-tier2"
            code, output, _ = run_main([probe, "--stage2-raw-dir", paths["stage2"], "--pipeline-dir", paths["pipeline_with"]])
            values = values_of(output)
            self.assertEqual(code, 0)
            self.assertEqual(values[(probe, "function_present", "core.deflation_stability.run_full_g1_21_empirical_audit")], "yes")
            self.assertEqual((values[(probe, "TWD", "tier2_imf_cpi_loglin_error_vs_bis_entry_exists")], values[(probe, "TWD", "tier2_imf_cpi_loglin_error_vs_bis|std_12m_pct")]), ("no", "absent"))
            self.assertEqual((values[(probe, "TWD", "method2ab_local_cpi_fixed_2025_anchor|std_12m_pct")], values[(probe, "TWD", "method2ab_local_cpi_fixed_2025_anchor|jan_jump_ratio")]), ("0.0", "1.0"))
            self.assertEqual((values[(probe, "TWD", "method2ab_local_cpi_fixed_2025_anchor|key_benchmark_scope_exists")], values[(probe, "TWD", "method2ab_local_cpi_fixed_2025_anchor|key_note_exists")]), ("no", "yes"))
            self.assertEqual(values[(probe, "USD", "method2ab_local_cpi_fixed_2025_anchor_entry_exists")], "no")
            self.assertEqual(values[(probe, "CCC", "tier2_imf_cpi_loglin_error_vs_bis|std_12m_pct")], "0.8")
            self.assertEqual([values[(probe, "summary", quantity)] for quantity in ("currencies", "currencies_with_a_tier2_value", "tier2_std_12m_pct_smallest", "tier2_std_12m_pct_first_quartile", "tier2_std_12m_pct_median", "tier2_std_12m_pct_third_quartile", "tier2_std_12m_pct_largest")], ["7", "5", "0.5", "0.6", "0.8", "1.0", "2.0"])
            self.assertEqual((values[(probe, "summary", "currency_of_the_smallest_tier2_std_12m_pct")], values[(probe, "summary", "currency_of_the_largest_tier2_std_12m_pct")], values[(probe, "summary", "TWD_has_a_tier2_value")]), ("AAA", "EEE", "no"))
            self.assertEqual(values[(probe, "summary", "currencies_whose_tier2_std_12m_pct_lies_inside_0.59_to_0.83_ends_included")], "2")
            self.assertEqual(values[(probe, "source_of_core/deflation_stability.py", "lines_inside_the_function_that_assign_a_literal_0.0_to_std_1m_pct_std_12m_pct_std_60m_pct_or_peak_to_trough_pct")], "4")
            code, output, _ = run_main([probe, "--stage2-raw-dir", paths["stage2"], "--pipeline-dir", paths["pipeline_without"]])
            values = values_of(output)
            self.assertIn("deflation-tier2\tfunction_present\tcore.deflation_stability.run_full_g1_21_empirical_audit\tno", output.splitlines())
            self.assertEqual(values[(probe, "source_of_core/deflation_stability.py", "function_run_full_g1_21_empirical_audit_found_in_the_source")], "no")
            self.assertEqual(values[(probe, "source_of_core/deflation_stability.py", "lines_inside_the_function_that_assign_a_literal_0.0_to_std_1m_pct_std_12m_pct_std_60m_pct_or_peak_to_trough_pct")], "0")


class Probe6DownloadIndex(unittest.TestCase):
    def test_columns_are_found_by_their_names(self):
        header = ["source_id", "redacted_url", "requested_at", "http_status", "bytes", "sha256", "relative_path", "event_kind", "replaces_sha256", "notes"]
        self.assertEqual(probes.detect_index_columns(header), {"time": "requested_at", "address": "redacted_url", "path": "relative_path", "status": "http_status"})
        self.assertEqual(probes.detect_index_columns(["Address", "Fetch time", "x"]), {"time": "Fetch time", "address": "Address", "path": None, "status": None})

    def test_key_in_an_address(self):
        self.assertEqual(probes.key_counts_of_address("https://h.example/query?a=1&apikey=REDACTED"), {"redacted": True, "something_else": False, "empty": False})
        self.assertEqual(probes.key_counts_of_address("https://h.example/query?APIKEY=SIMULATEDKEY&a=1"), {"redacted": False, "something_else": True, "empty": False})
        self.assertEqual(probes.key_counts_of_address("https://h.example/query?apikey=REDACTED2"), {"redacted": False, "something_else": True, "empty": False})
        self.assertEqual(probes.key_counts_of_address("https://h.example/query?apikey=&a=1"), {"redacted": False, "something_else": False, "empty": True})
        self.assertEqual(probes.key_counts_of_address("https://h.example/query?a=1"), {"redacted": False, "something_else": False, "empty": False})
        self.assertTrue(probes.has_key_like_parameter_not_redacted("https://h.example/x?api_key=SIMULATED"))
        self.assertTrue(probes.has_key_like_parameter_not_redacted("https://h.example/x?a=1&Token=SIMULATED"))
        self.assertFalse(probes.has_key_like_parameter_not_redacted("https://h.example/x?token=REDACTED&a=SIMULATED"))
        self.assertEqual(probes.host_of_address("https://www.h.example:8443/a/b?c=d"), "www.h.example")
        self.assertEqual(probes.host_of_address("SIMULATED no address"), "(no host)")

    def test_made_up_index_with_one_unredacted_key_that_is_counted_and_never_printed(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            probe = "download-index"
            code, output, errors = run_main([probe, "--download-index", paths["Download index.tsv"]])
            self.assertEqual(code, 0)
            values = values_of(output)
            for forbidden in ("SIMULATEDKEY123", "SIMULATEDOTHERKEY9", "https://", "function=", "symbol=", "stockNo", "/rwd", "/series", "token="):
                self.assertNotIn(forbidden, output + errors)
            self.assertEqual([values[(probe, "all_rows", quantity)] for quantity in ("rows", "first_time", "last_time", "distinct_offsets_after_the_clock_time", "rows_on_2026-12-10", "rows_on_2026-12-11")], ["6", "2026-12-10 10:00:00 +0800", "2026-12-11 13:41:00 +0800", "1", "2", "4"])
            self.assertEqual(values[(probe, "all_rows", "rows_whose_address_holds_the_text_REDACTED")], "3")
            self.assertEqual(values[(probe, "all_rows", "rows_whose_address_holds_apikey=_followed_by_anything_other_than_REDACTED")], "1")
            self.assertEqual(values[(probe, "all_rows", "rows_with_a_query_parameter_whose_name_holds_key_or_token_and_whose_value_is_not_empty_and_not_REDACTED")], "2")
            self.assertEqual(values[(probe, "all_rows", "rows_with_event_kind_equal_to_sim_price_fetch")], "3")
            case = "rows_whose_address_holds_alphavantage.co/query?"
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("rows", "rows_on_2026-12-10", "rows_on_2026-12-11", "rows_that_hold_apikey=REDACTED", "rows_that_hold_apikey=_followed_by_anything_else", "rows_without_apikey=")], ["3", "1", "2", "2", "1", "0"])
            case = "rows_from_2026-12-11_13:33:00_on"  # the row at 13:33:00 itself is included, the row at 09:00:00 is not
            self.assertEqual([values[(probe, case, quantity)] for quantity in ("rows", "rows_of_host_www.alphavantage.co", "rows_of_host_www.twse.example", "rows_with_http_status_200", "rows_with_http_status_404", "rows_whose_saved_file_does_not_exist_on_disk", "rows_with_event_kind_equal_to_sim_price_fetch")], ["3", "2", "1", "2", "1", "1", "3"])
            self.assertEqual(values[(probe, "columns_used", "folder_against_which_the_paths_are_read")], str(Path(folder).resolve()))
            other_root = Path(folder) / "sim_files"
            values = values_of(run_main([probe, "--download-index", paths["Download index.tsv"], "--index-paths-root", other_root])[1])
            self.assertEqual(values[(probe, case, "rows_whose_saved_file_does_not_exist_on_disk")], "3")  # read against another folder no path leads to a file

    def test_counting_is_bounded_in_its_distinct_values(self):
        rows = ({"requested_at": f"2026-12-{day:02d} 00:00:00 +0800", "redacted_url": "https://h.example/x", "relative_path": "", "http_status": "200"} for day in range(1, 11))
        columns = {"time": "requested_at", "address": "redacted_url", "path": "relative_path", "status": "http_status"}
        result = probes.compute_download_index_counts(rows, columns, "2026-12-05 00:00:00", "h.example/x", "apikey", [], lambda path: True, max_distinct=3)
        self.assertEqual(result["rows_per_day"], {"2026-12-01": 1, "2026-12-02": 1, "2026-12-03": 1, "(further values)": 7})
        self.assertEqual((result["rows"], result["from_rows"], result["from_rows_with_an_empty_path"], result["api_rows_without_the_key_parameter"]), (10, 6, 6, 10))


class WholeProgram(unittest.TestCase):
    def test_all_probes_on_the_made_up_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            before = listing_of(folder)
            code, output, errors = run_main(all_arguments(paths, "pipeline_with"))
            self.assertEqual(code, 0)
            self.assertEqual(listing_of(folder), before)  # the program wrote nothing and left no __pycache__
            self.assertEqual(run_main(all_arguments(paths, "pipeline_with"))[1], output)  # the standard output of two runs is the same text
            values = values_of(output)
            self.assertEqual(sorted({key[0] for key in values}), sorted(probes.PROBE_NAMES))
            self.assertEqual([line.split("\t")[0] for line in errors.splitlines()], list(probes.PROBE_NAMES))  # one timing line per probe and no error
            # no identifier, no symbol of a company, no price, no key
            for forbidden in ["SIM_TW_", "SIM_US_", "SIMA", "SIMB", "SIMC", "SIMK", "9101", "9102", "9106", "9999", "SIMULATEDKEY123", "SIMULATEDOTHERKEY9", "https://"] + PRICE_TEXTS:
                self.assertNotIn(forbidden, output + errors, forbidden)
            probe = "realized-weights"
            self.assertEqual([values[(probe, "SIM_A", quantity)] for quantity in ("R_training_side_companies_in_the_entity_master", "N_companies_in_the_entity_master", "n_rows_in_the_sample_file", "f_companies_with_data", "recorded_ipw_weight", "weight_R_over_f", "factor_n_over_f")], ["5", "6", "4", "2", "1.250000", "2.5", "2.0"])
            self.assertEqual((values[(probe, "SIM_A", "companies_with_data_are_exactly_the_first_f_rows_by_stratum_draw_rank")], values[(probe, "SIM_A", "companies_with_data_are_exactly_the_first_f_rows_by_batch1_priority_rank")]), ("yes", "no"))
            self.assertEqual([values[(probe, "strata_in_the_sample_file_by_n", f"strata_with_n_equal_{n}")] for n in (1, 3, 4)], ["2", "1", "1"])
            self.assertEqual([values[(probe, "summary", quantity)] for quantity in ("strata_with_data", "strata_in_the_sample_file_without_data", "training_side_companies_in_the_strata_with_data", "training_side_companies_in_all_strata", "largest_factor_divided_by_smallest")], ["3", "1", "16", "18", "2.0"])
            self.assertEqual(values[(probe, "summary", "share_of_total_weight_carried_by_taiwan_companies_with_data_weights_R_over_f")], "0.3125")
            self.assertEqual(values[(probe, "summary", "share_of_total_weight_carried_by_taiwan_companies_with_data_recorded_weights")], repr(2.5 / 16.833334))
            self.assertEqual(values[(probe, "symbols_in_price_file_names", "not_training_side")], "2")
            self.assertEqual(values[(probe, "function_present", "core.scoring.compute_realized_stratum_ipw_weights")], "yes")
            self.assertEqual(values[(probe, "pipeline_function_weight_basis_frame", "largest_absolute_difference_between_its_weights_and_this_programs")], "0.0")
            self.assertEqual(values[(probe, "text_search_of_the_py_files_of_the_pipeline_dir", "lines_that_hold_ipw_weight_or_draw_probability")], "2")  # in the made-up scoring.py: the line of `def compute_realized_stratum_ipw_weights` and the line of `"ipw_weight_by_company"`
            self.assertEqual(values[(probe, "text_search_of_the_py_files_of_the_pipeline_dir", "of_those_the_lines_whose_first_160_characters_hold_one_of_the_two_names_as_a_quoted_text")], "0")  # neither of the two lines holds one of the two names as a quoted text
            probe = "price-fields"
            self.assertEqual([values[(probe, "united_states", quantity)] for quantity in ("files_in_the_folder", "companies", "monthly_rows", "rows_whose_month_lies_after_the_window_end", "rows_whose_highest_price_equals_the_lowest_as_text", "rows_whose_highest_price_equals_the_lowest_as_numbers", "rows_with_a_dividend_amount_above_0", "split_events", "companies_with_at_least_one_split_event", "companies_with_no_split_event")], ["8", "4", "10", "1", "1", "2", "2", "5", "1", "2"])
            self.assertEqual([values[(probe, "united_states", quantity)] for quantity in ("split_events|reading_direct|within_5_percent_of_1", "split_events|reading_direct|within_20_percent_of_1_but_not_5_percent", "split_events|reading_direct|outside_20_percent_of_1", "split_events|reading_inverse|outside_20_percent_of_1", "split_events_not_evaluated|no_month_before", "split_events_not_evaluated|no_such_month_in_the_series", "split_events_not_evaluated|factor_not_readable")], ["1", "0", "0", "1", "1", "2", "1"])
            self.assertEqual([values[(probe, "united_states", quantity)] for quantity in ("companies_with_no_split_event_in_which_r_is_not_constant", "months_with_a_dividend_above_0_in_those_companies", "companies_with_no_split_event_in_which_r_is_constant")], ["1", "1", "1"])
            # month pairs: with a dividend and a moved r: (2020-01, 2020-02) of SIMA and (2021-01, 2021-02) of SIMC; without a dividend and with the same r: (2021-02, 2021-03) of SIMC and (2022-01, 2022-02) of SIMK
            self.assertEqual([values[(probe, "united_states", "month_pairs_outside_split_months|" + quantity)] for quantity in ("dividend_above_0_in_the_later_month|r_differs_by_more_than_rounding", "dividend_above_0_in_the_later_month|r_is_smaller_in_the_later_month", "dividend_above_0_in_the_later_month|r_is_the_same_up_to_rounding", "no_dividend_in_the_later_month|r_differs_by_more_than_rounding", "no_dividend_in_the_later_month|r_is_the_same_up_to_rounding")], ["2", "2", "0", "0", "2"])
            self.assertEqual([values[(probe, "united_states", quantity)] for quantity in ("split_events_with_a_factor_above_1", "split_events_with_a_factor_below_1", "split_events|reading_factor_squared|outside_20_percent_of_1", "split_events_with_a_factor_above_1|reading_direct|within_5_percent_of_1")], ["4", "0", "1", "1"])
            self.assertEqual([values[(probe, "taiwan", quantity)] for quantity in ("files_in_the_folder", "companies", "monthly_rows", "rows_whose_highest_price_equals_the_lowest_as_text", "rows_whose_highest_price_equals_the_lowest_as_numbers")], ["5", "4", "3", "1", "2"])
            self.assertEqual(values[("very-complete-and-training-share", "entity_master", "rows")], "22")
            self.assertEqual(values[("filer-status-drift", "with_older_members|cutoff=2018-12|all_companies", "companies_whose_status_at_the_cutoff_differs_from_the_column")], "2")
            self.assertEqual(values[("deflation-tier2", "summary", "currencies_with_a_tier2_value")], "5")
            self.assertEqual(values[("download-index", "all_rows", "rows")], "6")

    def test_text_search_lists_file_line_and_text_of_py_files_only(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            _, output, _ = run_main(["realized-weights", "--entity-master", paths["entity_master.tsv"], "--sample", paths["sample.tsv"], "--tw-dir", paths["tw"], "--us-dir", paths["us"], "--pipeline-dir", paths["pipeline_without"]])
            lines = [line.split("\t") for line in output.splitlines() if "line_that_holds_ipw_weight_or_draw_probability" in line]
            self.assertEqual([(line[1], line[3]) for line in lines], [("core/scoring.py:3", 'weight = float(row["ipw_weight"])'), ("core/scoring.py:4", 'return weight, float(row["draw_probability"])')])
            self.assertIn("realized-weights\tfunction_present\tcore.scoring.compute_realized_stratum_ipw_weights\tno", output.splitlines())
            self.assertIn("realized-weights\ttext_search_of_the_py_files_of_the_pipeline_dir\tlines_that_hold_ipw_weight_or_draw_probability\t2", output.splitlines())
            self.assertIn("realized-weights\ttext_search_of_the_py_files_of_the_pipeline_dir\tof_those_the_lines_whose_first_160_characters_hold_one_of_the_two_names_as_a_quoted_text\t2", output.splitlines())
            self.assertIn("realized-weights\ttext_search_of_the_py_files_of_the_pipeline_dir\tpy_files_searched\t2", output.splitlines())

    def test_a_probe_without_its_arguments_is_not_run_and_says_which(self):
        code, output, errors = run_main(["all", "--skip", "download-index,deflation-tier2"])
        self.assertEqual(code, 1)
        self.assertEqual(output.splitlines()[1:], [
            "realized-weights\tnot_run\tmissing_argument\t--entity-master,--sample,--tw-dir,--us-dir",
            "very-complete-and-training-share\tnot_run\tmissing_argument\t--entity-master",
            "price-fields\tnot_run\tmissing_argument\t--us-dir,--tw-dir,--entity-master",
            "filer-status-drift\tnot_run\tmissing_argument\t--entity-master,--submissions-zip",
        ])

    def test_a_probe_that_fails_names_the_type_of_the_error_and_not_its_message(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = write_fixture(folder)
            write_tsv(paths["entity_master.tsv"], ("entity_id", "SIMULATED_SECRET_COLUMN"), [("SIM_US_1", "x")])
            code, output, errors = run_main(["price-fields", "--entity-master", paths["entity_master.tsv"], "--tw-dir", paths["tw"], "--us-dir", paths["us"]])
            self.assertEqual(code, 1)
            self.assertEqual(output.splitlines()[1:], ["price-fields\terror\tprobe_stopped_with\tKeyError"])
            self.assertIn("price-fields\terror\tplace\tdefect_probes_of_the_data.py:", errors)
            self.assertNotIn("jurisdiction_exchange", errors)  # the message of the error is not printed

    def test_a_path_in_a_folder_named_secrets_stops_the_probe(self):
        with tempfile.TemporaryDirectory() as folder:
            secret = Path(folder) / "Secrets"
            secret.mkdir()
            write_tsv(secret / "entity_master.tsv", MASTER_COLUMNS, SIMULATED_MASTER)
            code, output, _ = run_main(["very-complete-and-training-share", "--entity-master", secret / "entity_master.tsv"])
            self.assertEqual(code, 1)
            self.assertEqual(output.splitlines()[1:], ["very-complete-and-training-share\terror\tprobe_stopped_with\tPermissionError"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

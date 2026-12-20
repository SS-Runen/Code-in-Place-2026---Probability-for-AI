"""SIMULATED unit tests of the Stage 6 post-opening fetch of TWSE `TWT49UDetail` and `TWTAVUDetail` corporate-action detail files for sealed Taiwan `locked_test_company` symbols (opening gate, symmetric lock check, allowed request forms, retain-by-default, budgets, pacing, counts-only output; zero network, zero real sealed data).

Written on 2026-12-20 by Claude Fable 5.2 (helper agent `program-writer` in Claude Code). Every company, symbol, `entity_id`, event, ledger row, registry row and TWSE answer in this file is SIMULATED and is written by the test itself into `tempfile.TemporaryDirectory()`. No request leaves the computer: every run receives a fake `fetch_fn` that records the URLs it is given and writes made-up JSON. The only real project files that are read are the reusable `fetch_pages.py` (copied into the temporary tree so that the real pacing function is used) and the pipeline's own modules.

The SIMULATED sealed price files are given the file mode 000 where the operating system honours it (not for the user root), so that any attempt of the module to open a price file fails the test.

Hand count on the fixture (see `_write_sim_event_lists`): 3 target symbols (LTWA, LTWB, LTWC); 2 `TWTAVUDetail` events (LTWA 20190305, LTWC 20220815); 4 `TWT49UDetail` events (LTWA 20200618, LTWB 20200702, LTWC 20210812, LTWB 20210901); 6 requests in all.
"""
import contextlib
import csv
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import assert_no_private_identifiers
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.registry import REGISTRY_COLUMNS
from stages.stage3_align import parse_twse_twt49u_detail_payloads, parse_twse_twtauu_detail_payloads
from stages import stage6_tw_locked_detail_fetch as mod
from stages.stage6_tw_locked_detail_fetch import (
    DOWNLOAD_INDEX_EVENT_KIND,
    RUN_RECORD_FILE_NAME,
    assert_allowed_twse_detail_url,
    count_target_symbols_on_non_locked_side,
    extract_twt49u_detail_keys_from_twt49u_list,
    extract_twtavu_detail_keys_from_twtauu_list,
    plan_locked_test_tw_corporate_action_detail_fetch,
    read_fetch_budget_from_config,
    run_fetch_locked_test_tw_corporate_action_details,
)

SIM_ARGV = ["--segments", "SIMULATED-locked-test-tw-detail-fetch"]
# Every SIMULATED symbol of the fixture; none of them may appear in anything the module prints or returns.
SIM_SYMBOLS = ("LTWA", "LTWB", "LTWC", "LTWD", "LTWO", "TRWA", "TRWB", "TRWX", "XSYM", "LUSA", "TRUS", "ZZZZ")
IDENTIFIER_MARKERS = ("E_TW_", "E_US_", "ENT_")

EXPECTED_TWTAVU_URLS = [
    "https://www.twse.com.tw/rwd/zh/reducation/TWTAVUDetail?STK_NO=LTWA&FILE_DATE=20190305&response=json",
    "https://www.twse.com.tw/rwd/zh/reducation/TWTAVUDetail?STK_NO=LTWC&FILE_DATE=20220815&response=json",
]
EXPECTED_TWT49U_URLS = [
    "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=json",
    "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWB&T1=20200702&response=json",
    "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWC&T1=20210812&response=json",
    "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWB&T1=20210901&response=json",
]
EXPECTED_URLS = EXPECTED_TWTAVU_URLS + EXPECTED_TWT49U_URLS
EXPECTED_TWTAVU_FILES = ["LTWA_20190305.json", "LTWC_20220815.json"]
EXPECTED_TWT49U_FILES = ["LTWA_20200618.json", "LTWB_20200702.json", "LTWB_20210901.json", "LTWC_20210812.json"]

TWT49U_LIST_FIELDS_WITHOUT_CASH_COLUMN = ["資料日期", "股票代號", "股票名稱", "除權息前收盤價", "除權息參考價", "權值+息值", "權/息", "漲停價格", "跌停價格", "開盤競價基準", "減除股利參考價", "詳細資料", "最近一次申報資料 季別/日期", "最近一次申報每股 (單位)淨值", "最近一次申報每股 (單位)盈餘"]
TWT49U_LIST_FIELDS_WITH_CASH_COLUMN = ["資料日期", "股票代號", "股票名稱", "除權息前收盤價", "除權息參考價", "權值", "息值", "權值+息值", "權/息", "漲停價格", "跌停價格", "開盤競價基準", "減除股利參考價", "詳細資料", "最近一次申報資料 季別/日期", "最近一次申報每股 (單位)淨值", "最近一次申報每股 (單位)盈餘"]
TWTAUU_LIST_FIELDS = ["恢復買賣日期", "股票代號", "名稱", "停止買賣前收盤價格", "恢復買賣參考價", "漲停價格", "跌停價格", "開盤競價基準", "除權參考價", "減資原因", "詳細資料"]
TWT49U_DETAIL_FIELDS = ["股票代號", "股票名稱", "(每股配發現金股利)除息", "(增資配股) 除權", "A. 按普通股股東持股比例每千股無償配股", "B. 員工紅利轉增資", "C. (有償) 現金增資", "每股認購金額", "a. 公開承銷", "b. 員工認購", "c. 原股東認購", "按股東持股比例每千股認購"]
TWTAVU_DETAIL_FIELDS = ["股票代號：", "股票名稱：", "停止買賣日期：", "每壹仟股換發新股票：", "每股退還股款：", "原股每股配發現金股利：", "減資並(有償)現金增資：", "每股認購金額：", "a. 公開承銷：", "b. 員工認購：", "c. 原股東認購：", "按股東持股比例每千股認購："]

LEDGER_HEADER = "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
LEDGER_STAGE5_ROW = "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tSIMULATED\n"
LEDGER_OPENING_ROW = "2026-12-20 12:00:00 +0800\tSIMULATED\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18\t999\tSIMULATED\n"


def _sim_entity_master_rows():
    """SIMULATED entity master: 5 locked-test Taiwan rows (one without price files, one whose symbol is shared across sides), 3 training Taiwan rows, 1 locked-test and 1 training US row."""
    def _row(entity_id, side, jx, primary, all_symbols=None):
        return {"entity_id": entity_id, "side": side, "jurisdiction_exchange": jx, "primary_symbol": primary, "all_symbols": all_symbols or primary}

    return [
        _row("E_TW_900001", "locked_test_company", "TW", "LTWA"),
        _row("E_TW_900002", "locked_test_company", "TW", "LTWB"),
        _row("E_TW_900003", "locked_test_company", "TW", "LTWC", "LTWC|LTWO"),
        _row("E_TW_900004", "locked_test_company", "TW", "LTWD"),
        _row("E_TW_900005", "train_company", "TW", "TRWA"),
        _row("E_TW_900006", "train_company", "TW", "TRWB"),
        _row("E_TW_900007", "locked_test_company", "TW", "XSYM"),
        _row("E_TW_900008", "train_company", "TW", "TRWX", "TRWX|XSYM"),
        _row("E_US_900001", "locked_test_company", "US", "LUSA"),
        _row("E_US_900002", "train_company", "US", "TRUS"),
    ]


def _twt49u_row(roc_date, code, kind, detail):
    """One SIMULATED row of a TWT49U list in the layout without the `息值` column."""
    return [roc_date, code, "SIMULATED", "0", "0", "0", kind, "0", "0", "0", "0", detail, "SIMULATED", "0", "0"]


def _twtauu_row(roc_date, code, detail):
    """One SIMULATED row of a TWTAUU list."""
    return [roc_date, code, "SIMULATED", "0", "0", "0", "0", "0", "0", "SIMULATED", detail]


def _write_sim_event_lists(raw_stage3):
    """Writes the SIMULATED market-wide event lists. They hold events of both sides, of a locked-test company without price files, and of a company that is not in the entity master.

    Rows that must be selected (the hand count of the module docstring): TWTAUU 2019 row LTWA and 2022 row LTWC; TWT49U 2020 rows LTWA and LTWB, 2021 rows LTWC and LTWB. Every other row must be left out, for the reason written beside it.
    """
    tauu_dir = raw_stage3 / "twse_twtauu"
    t49_dir = raw_stage3 / "twse_twt49u"
    tauu_dir.mkdir(parents=True)
    t49_dir.mkdir(parents=True)

    def _dump(path, doc):
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

    _dump(tauu_dir / "twtauu_2019.json", {"stat": "OK", "fields": TWTAUU_LIST_FIELDS, "data": [
        _twtauu_row("108/03/05", "LTWA", "LTWA  ,20190305"),  # selected
        _twtauu_row("108/04/10", "TRWA", "TRWA  ,20190410"),  # training side
        _twtauu_row("108/05/02", "LTWB", ""),  # no detail key
        _twtauu_row("108/06/03", "LTWC", "LTWC  ,2019ABCD"),  # date is not all digits
        _twtauu_row("108/07/04", "LTWD", "LTWD  ,20190704"),  # locked-test company without price files
        _twtauu_row("108/08/05", "ZZZZ", "ZZZZ  ,20190805"),  # not in the entity master
    ]})
    _dump(tauu_dir / "twtauu_2022.json", {"stat": "OK", "fields": TWTAUU_LIST_FIELDS, "data": [
        _twtauu_row("111/08/15", "LTWC", "LTWC  ,20220815"),  # selected
        _twtauu_row("108/03/05", "LTWA", "LTWA  ,20190305"),  # duplicate of a 2019 key
        _twtauu_row("111/11/11", "LTWB", "LTWA  ,20221111"),  # detail key names another code
        _twtauu_row("111/12/12", "TRWB", "TRWB  ,20221212"),  # training side
    ]})

    _dump(t49_dir / "twt49u_2005.json", {"stat": "OK", "fields": TWT49U_LIST_FIELDS_WITHOUT_CASH_COLUMN, "data": [
        _twt49u_row("94年08月01日", "LTWA", "權息", "LTWA,20050801"),  # before 20090101
    ]})
    # The next payload is dated after 20090101 on purpose, so that its explicit 息值 column is the only reason to leave its row out.
    explicit_row = ["99年07月15日", "LTWA", "SIMULATED", "0", "0", "0", "0", "0", "權息", "0", "0", "0", "0", "LTWA,20100715", "SIMULATED", "0", "0"]
    _dump(t49_dir / "twt49u_2010.json", {"stat": "OK", "fields": TWT49U_LIST_FIELDS_WITH_CASH_COLUMN, "data": [explicit_row]})  # whole payload skipped: explicit 息值 column
    _dump(t49_dir / "twt49u_2020.json", {"stat": "OK", "fields": TWT49U_LIST_FIELDS_WITHOUT_CASH_COLUMN, "data": [
        _twt49u_row("109年06月18日", "LTWA", "權息", "LTWA  ,20200618"),  # selected
        _twt49u_row("109年09月01日", "LTWA", "息", "LTWA  ,20200901"),  # cash dividend only
        _twt49u_row("109年07月02日", "LTWB", "權息", ""),  # selected; date taken from the ROC date
        _twt49u_row("109年07月10日", "TRWA", "權息", "TRWA  ,20200710"),  # training side
        _twt49u_row("109年08月05日", "LTWD", "權息", "LTWD  ,20200805"),  # locked-test company without price files
        _twt49u_row("109年06月18日", "LTWA", "權息", "LTWA  ,20200618"),  # duplicate inside the file
        _twt49u_row("109年10月10日", "ZZZZ", "權息", "ZZZZ  ,20201010"),  # not in the entity master
        _twt49u_row("109年11月11日", "LTWC", "權", "LTWC  ,20201111"),  # stock dividend only
        _twt49u_row("109年12月01日", "XSYM", "權息", "XSYM  ,20201201"),  # symbol shared across sides
    ]})
    _dump(t49_dir / "twt49u_2021.json", {"stat": "OK", "fields": TWT49U_LIST_FIELDS_WITHOUT_CASH_COLUMN, "data": [
        _twt49u_row("110年08月12日", "LTWC", "權息", "LTWC,20210812"),  # selected
        _twt49u_row("109年06月18日", "LTWA", "權息", "LTWA  ,20200618"),  # duplicate of a 2020 key
        _twt49u_row("110年08月20日", "TRWB", "權息", "TRWB  ,20210820"),  # training side
        _twt49u_row("110年09月01日", "LTWB", "權息", "TRWA  ,20210999"),  # selected; detail key names another code, so the ROC date is used
    ]})
    _dump(t49_dir / "twt49u_2022.json", {"stat": "SIMULATED no data", "fields": [], "data": []})  # stat is not OK
    (t49_dir / "twt49u_2023.json").write_text("SIMULATED text that is not JSON", encoding="utf-8")


def _write_sim_registry(path, *, min_pause_seconds="0.01", student_confirmed="yes"):
    """Writes a SIMULATED source registry with the single row `twse_taiwan`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "source_id": "twse_taiwan", "source_name": "SIMULATED", "role": "primary", "jurisdiction_scope": "TW", "access_mode": "http_json",
        "keeping_class": "keep", "read_once": "no", "terms_verified": "yes", "student_confirmed": student_confirmed, "requires_key": "no",
        "secret_file_name": "", "sec_user_agent_required": "no", "min_pause_seconds": min_pause_seconds, "daily_request_limit": "none",
        "terms_url": "https://example.invalid", "terms_fetch_sha256": "0" * 64, "terms_read_date": "2026-12-11", "allowed_save_raw": "yes",
        "allowed_train_models": "yes", "allowed_publish_results": "yes", "allowed_ai_tool_use": "yes", "attribution_notice": "SIMULATED",
        "status": "terms_verified_ready", "notes": "SIMULATED",
    }
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(REGISTRY_COLUMNS), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerow(row)


def _build_sim_tree(root, *, opened=True, min_pause_seconds="0.01", student_confirmed="yes"):
    """Builds the SIMULATED project tree under `root` and returns its paths dict."""
    (root / ".git").mkdir()
    paths = build_project_paths(root)
    locks = paths["processed_dir"] / "locks"
    locks.mkdir(parents=True)
    em_rows = _sim_entity_master_rows()
    with open(locks / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(em_rows)
    (locks / "opening_ledger.tsv").write_text(LEDGER_HEADER + LEDGER_STAGE5_ROW + (LEDGER_OPENING_ROW if opened else ""), encoding="utf-8")

    _write_sim_registry(paths["source_registry"], min_pause_seconds=min_pause_seconds, student_confirmed=student_confirmed)
    real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
    paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
    paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())

    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"
    sealed_tw = sealed_root / "twse_fmsrfk"
    sealed_av = sealed_root / "av_us"
    sealed_tw.mkdir(parents=True)
    sealed_av.mkdir(parents=True)
    for name in ("LTWA_2019.json", "LTWA_2020.json", "LTWB_2020.json", "LTWC_2021.json"):
        price_file = sealed_tw / name
        price_file.write_text("SIMULATED sealed price file; the module must never open it", encoding="utf-8")
        os.chmod(price_file, 0o000)
    us_file = sealed_av / "LUSA_monthly_adj.json"
    us_file.write_text("SIMULATED sealed price file; the module must never open it", encoding="utf-8")
    os.chmod(us_file, 0o000)

    _write_sim_event_lists(paths["raw_dir"] / "stage3_prices")
    return paths


def _sim_detail_payload(url):
    """Returns the made-up (SIMULATED) TWSE answer for one of the two detail request forms, in the field layout of the real endpoints."""
    parts = urllib.parse.urlsplit(url)
    code = dict(urllib.parse.parse_qsl(parts.query)).get("STK_NO", "")
    if parts.path.endswith("TWT49UDetail"):
        return {"stat": "ok", "fields": TWT49U_DETAIL_FIELDS, "data": [[code, "SIMULATED", "1.50000000", "", "200.00000000", "0.00000000", "0.00000000", "0", "0", "0", "0", "0"]]}
    return {"stat": "OK", "fields": TWTAVU_DETAIL_FIELDS, "data": [[code, "SIMULATED", "108/03/01", "700.00000000 股", "0 元", "0 元", "0 股", "0 元", "0 股", "0 股", "0 股", "0 股"]]}


class _FakeClock:
    """SIMULATED monotonic clock: time passes only when the fake sleeper is called or a fake request takes time."""

    def __init__(self, start=1000.0):
        self.t = float(start)
        self.sleeps = []

    def now(self):
        return self.t

    def sleep(self, seconds):
        self.sleeps.append(float(seconds))
        self.t += float(seconds)


class _FakeFetcher:
    """Fake `fetch_fn`: records every URL it is given and writes made-up JSON. `behaviors` maps the 0-based index of a call to `not_json`, `http_500`, `stat_not_string`, `stat_no_data`, `offline` or `race`; every other call answers a valid SIMULATED payload."""

    def __init__(self, behaviors=None, clock=None, seconds_per_request=0.0):
        self.behaviors = dict(behaviors or {})
        self.clock = clock
        self.seconds_per_request = float(seconds_per_request)
        self.urls = []
        self.start_times = []
        self.end_times = []

    def __call__(self, url, output_path, *, fetch_pages_module, max_bytes, min_free_disk_gb, timeout_seconds):
        behavior = self.behaviors.get(len(self.urls), "ok")
        self.urls.append(url)
        if self.clock is not None:
            self.start_times.append(self.clock.now())
            self.clock.t += self.seconds_per_request
            self.end_times.append(self.clock.now())
        out = Path(output_path)
        if behavior == "offline":
            return {"redacted_url": url, "http_status": 0, "bytes": 0, "sha256": "", "error": "URLError: <urlopen error [Errno -3] Temporary failure in name resolution>"}
        if behavior == "http_500":
            return {"redacted_url": url, "http_status": 500, "bytes": 0, "sha256": "", "error": "HTTP 500"}
        if behavior == "not_json":
            text = "<html>SIMULATED busy page</html>"
        elif behavior == "stat_not_string":
            text = json.dumps({"stat": 5, "SIMULATED": True})
        elif behavior == "stat_no_data":
            text = json.dumps({"stat": "SIMULATED no data", "fields": [], "data": []})
        else:
            text = json.dumps(_sim_detail_payload(url), ensure_ascii=False)
        data = text.encode("utf-8")
        out.write_bytes(data)
        if behavior == "race":
            # Another writer puts the final file in place while the request runs (the name of the temporary file is `.tmp_<final name>`).
            (out.parent / out.name[len(".tmp_"):]).write_text("SIMULATED file written by another process", encoding="utf-8")
        return {"redacted_url": url, "http_status": 200, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "error": ""}


def _run(paths, config, fetcher, *, clock=None, sleeps=None):
    """Runs the module with the fake fetcher and a fake sleeper, capturing standard output. Returns `(stats, stdout_text)`."""
    cfg = {"min_free_disk_gb": 0.0, "max_requests": 100}
    cfg.update(config)
    recorded_sleeps = sleeps if sleeps is not None else []
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        if clock is not None:
            stats = run_fetch_locked_test_tw_corporate_action_details(paths, cfg, SIM_ARGV, fetch_fn=fetcher, sleep_fn=clock.sleep, monotonic_fn=clock.now)
        else:
            stats = run_fetch_locked_test_tw_corporate_action_details(paths, cfg, SIM_ARGV, fetch_fn=fetcher, sleep_fn=recorded_sleeps.append)
    return stats, out.getvalue()


def _detail_dirs(paths):
    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"
    return sealed_root / "twse_twtauu_detail", sealed_root / "twse_twt49u_detail"


def _file_names(directory):
    return sorted(p.name for p in directory.iterdir()) if directory.is_dir() else []


def _tree_snapshot(root):
    """Returns every path under `root` with its kind, size and modification time, to show that a call wrote nothing."""
    snap = []
    for p in sorted(Path(root).rglob("*")):
        st = p.lstat()
        snap.append((p.relative_to(root).as_posix(), p.is_dir(), st.st_size if p.is_file() else -1, st.st_mtime_ns))
    return snap


def _read_download_index_rows(paths):
    if not paths["download_index"].is_file():
        return []
    with open(paths["download_index"], encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _load_detail_jsons_like_alignment(directory):
    """Loads a detail folder the way `_load_detail_jsons` inside `align_locked_test_entries` does: the key is the file stem split at the first `_`."""
    out_m = {}
    if directory.is_dir():
        for p in sorted(directory.glob("*.json")):
            parts = p.stem.split("_", 1)
            if len(parts) == 2:
                try:
                    out_m[(parts[0].upper(), parts[1])] = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    continue
    return out_m


class TestStage6TwLockedDetailFetch(unittest.TestCase):
    """SIMULATED checks of every rule of `stages/stage6_tw_locked_detail_fetch.py`."""

    def _assert_no_identifier_text(self, text):
        for marker in SIM_SYMBOLS + IDENTIFIER_MARKERS:
            self.assertNotIn(marker, text)

    def _assert_counts_only(self, stats, stdout_text=""):
        assert_no_private_identifiers(stats)
        self._assert_no_identifier_text(json.dumps(stats, ensure_ascii=False, sort_keys=True))
        self._assert_no_identifier_text(stdout_text)

    def test_01_plan_counts_test_side_events_only_and_equals_hand_count(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=False)
            before = _tree_snapshot(td)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                plan = plan_locked_test_tw_corporate_action_detail_fetch(paths)
            self.assertEqual(_tree_snapshot(td), before)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(plan["target_tw_locked_test_symbols"], 3)
            self.assertEqual(plan["sealed_tw_price_symbols_on_disk"], 3)
            self.assertEqual(plan["twtavu_detail_events"], 2)
            self.assertEqual(plan["twt49u_detail_events"], 4)
            self.assertEqual(plan["twtavu_detail_files_on_disk"], 0)
            self.assertEqual(plan["twt49u_detail_files_on_disk"], 0)
            self.assertEqual(plan["twtavu_detail_requests_remaining"], 2)
            self.assertEqual(plan["twt49u_detail_requests_remaining"], 4)
            self.assertEqual(plan["detail_events_total"], 6)
            self.assertEqual(plan["detail_files_on_disk_total"], 0)
            self.assertEqual(plan["detail_requests_remaining_total"], 6)
            self.assertEqual(plan["min_pacing_seconds_for_remaining_requests_at_2s_floor"], 10.0)
            self.assertEqual(plan["requests_sent"], 0)
            self.assertEqual(plan["twtauu_list_files_used"], 2)
            self.assertEqual(plan["twt49u_list_files_used"], 3)
            self.assertEqual(plan["twt49u_list_files_skipped_explicit_cash_dividend_column"], 1)
            self.assertEqual(plan["twt49u_list_files_skipped_unreadable_or_stat_not_ok"], 2)
            self.assertEqual(plan["twt49u_list_files_skipped_missing_columns"], 0)
            self._assert_counts_only(plan)

            # Files that are on disk already are counted as such; an empty file is not.
            tauu_det, t49_det = _detail_dirs(paths)
            tauu_det.mkdir(parents=True)
            t49_det.mkdir(parents=True)
            (tauu_det / "LTWA_20190305.json").write_text(json.dumps({"stat": "OK", "SIMULATED": True}), encoding="utf-8")
            (t49_det / "LTWB_20200702.json").write_text("", encoding="utf-8")
            plan2 = plan_locked_test_tw_corporate_action_detail_fetch(paths)
            self.assertEqual(plan2["twtavu_detail_files_on_disk"], 1)
            self.assertEqual(plan2["twtavu_detail_requests_remaining"], 1)
            self.assertEqual(plan2["twt49u_detail_files_on_disk"], 0)
            self.assertEqual(plan2["detail_requests_remaining_total"], 5)

    def test_02_real_run_without_opening_row_is_refused_with_zero_requests(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=False)
            fetcher = _FakeFetcher()
            before = _tree_snapshot(td)
            with self.assertRaises(LockViolationError) as ctx:
                _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, [])
            self.assertEqual(_tree_snapshot(td), before)
            self._assert_no_identifier_text(str(ctx.exception))
            # A missing ledger refuses as well.
            (paths["processed_dir"] / "locks" / "opening_ledger.tsv").unlink()
            with self.assertRaises(LockViolationError):
                _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, [])
            # A WINDOW_OPENED row never opens the locked test set, whatever it names.
            (paths["processed_dir"] / "locks" / "opening_ledger.tsv").write_text(
                LEDGER_HEADER + LEDGER_STAGE5_ROW + "2026-12-17 09:00:00 +0800\tSIMULATED\tWINDOW_OPENED_Q1_22\tv1\tQ1_22 Q4_18\t255\tSIMULATED\n", encoding="utf-8"
            )
            with self.assertRaises(LockViolationError):
                _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, [])

    def test_03_opened_run_requests_expected_urls_on_twse_host_and_none_for_training_side(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher()
            stats, stdout_text = _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, EXPECTED_URLS)
            for url in fetcher.urls:
                parts = urllib.parse.urlsplit(url)
                self.assertEqual(parts.scheme, "https")
                self.assertEqual(parts.netloc, "www.twse.com.tw")
                self.assertIn(parts.path, ("/rwd/zh/reducation/TWTAVUDetail", "/rwd/zh/exRight/TWT49UDetail"))
                requested_code = dict(urllib.parse.parse_qsl(parts.query))["STK_NO"]
                self.assertIn(requested_code, ("LTWA", "LTWB", "LTWC"))
                for other in ("TRWA", "TRWB", "TRWX", "XSYM", "LTWD", "ZZZZ", "LUSA", "TRUS"):
                    self.assertNotIn(other, url)
            self.assertEqual(stats["requests_sent"], 6)
            self.assertEqual(stats["fetched"], 6)
            self.assertEqual(stats["retained"], 0)
            self.assertEqual(stats["errors"], 0)
            self.assertEqual(stats["remaining"], 0)
            self.assertEqual(stats["twtavu_detail_fetched"], 2)
            self.assertEqual(stats["twt49u_detail_fetched"], 4)
            self.assertEqual(stats["fetched_kept_with_stat_not_ok"], 0)
            self.assertEqual(stats["status"], "complete")
            self.assertEqual(stats["stop_reason"], "")
            self.assertEqual(stats["refusal_reason"], "")
            self.assertFalse(stats["offline_dns_failure"])
            self.assertFalse(stats["dry_run"])
            self.assertEqual(stats["authorized_locked_test_quadrants"], ["Q4_18"])
            self.assertEqual(stats["requests_to_other_hosts_or_endpoints"], 0)
            self.assertEqual(stdout_text, "")
            self._assert_counts_only(stats, stdout_text)

    def test_04_files_land_in_sealed_detail_folders_and_alignment_parsers_accept_them(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            _run(paths, {}, _FakeFetcher())
            tauu_det, t49_det = _detail_dirs(paths)
            self.assertEqual(tauu_det, paths["raw_dir"] / "stage4_locked_test_prices" / "twse_twtauu_detail")
            self.assertEqual(t49_det, paths["raw_dir"] / "stage4_locked_test_prices" / "twse_twt49u_detail")
            self.assertEqual(_file_names(tauu_det), EXPECTED_TWTAVU_FILES)
            self.assertEqual(_file_names(t49_det), EXPECTED_TWT49U_FILES)
            # Nothing was written into the training-side detail folders.
            self.assertFalse((paths["raw_dir"] / "stage3_prices" / "twse_twtauu_detail").exists())
            self.assertFalse((paths["raw_dir"] / "stage3_prices" / "twse_twt49u_detail").exists())

            parsed_49 = parse_twse_twt49u_detail_payloads(_load_detail_jsons_like_alignment(t49_det))
            self.assertEqual(set(parsed_49), {("LTWA", "20200618"), ("LTWB", "20200702"), ("LTWC", "20210812"), ("LTWB", "20210901")})
            for value in parsed_49.values():
                self.assertEqual(value, {"cash_div": 1.5, "stock_div_per_1000": 200.0, "emp_bonus_shares": 0.0, "paid_rights_shares": 0.0})
            parsed_avu = parse_twse_twtauu_detail_payloads(_load_detail_jsons_like_alignment(tauu_det))
            self.assertEqual(set(parsed_avu), {("LTWA", "20190305"), ("LTWC", "20220815")})
            for value in parsed_avu.values():
                self.assertEqual(value, {"new_per_1000": 700.0, "cash_refund_per_share": 0.0, "cash_div_per_share": 0.0, "paid_rights_shares": 0.0})

    def test_05_second_run_sends_zero_requests_and_overwrites_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            _run(paths, {}, _FakeFetcher())
            tauu_det, t49_det = _detail_dirs(paths)
            # A retained file keeps its content even when it differs from what TWSE would answer now.
            marked = t49_det / "LTWA_20200618.json"
            marked.write_text(json.dumps({"stat": "OK", "SIMULATED_MARK": "kept as it is"}), encoding="utf-8")
            before = {p: p.read_bytes() for d in (tauu_det, t49_det) for p in d.iterdir()}
            index_rows_before = len(_read_download_index_rows(paths))
            fetcher2 = _FakeFetcher()
            sleeps = []
            stats2, stdout_text = _run(paths, {}, fetcher2, sleeps=sleeps)
            self.assertEqual(fetcher2.urls, [])
            self.assertEqual(sleeps, [])
            self.assertEqual(stats2["requests_sent"], 0)
            self.assertEqual(stats2["fetched"], 0)
            self.assertEqual(stats2["retained"], 6)
            self.assertEqual(stats2["remaining"], 0)
            self.assertEqual(stats2["status"], "complete")
            self.assertEqual({p: p.read_bytes() for d in (tauu_det, t49_det) for p in d.iterdir()}, before)
            self.assertEqual(len(_read_download_index_rows(paths)), index_rows_before)
            self._assert_counts_only(stats2, stdout_text)
            plan = plan_locked_test_tw_corporate_action_detail_fetch(paths)
            self.assertEqual(plan["detail_files_on_disk_total"], 6)
            self.assertEqual(plan["detail_requests_remaining_total"], 0)

    def test_06_max_requests_stops_the_run_reports_remaining_and_a_later_run_completes(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher1 = _FakeFetcher()
            stats1, out1 = _run(paths, {"max_requests": 4}, fetcher1)
            self.assertEqual(fetcher1.urls, EXPECTED_URLS[:4])
            self.assertEqual(stats1["requests_sent"], 4)
            self.assertEqual(stats1["fetched"], 4)
            self.assertEqual(stats1["remaining"], 2)
            self.assertEqual(stats1["twt49u_detail_remaining"], 2)
            self.assertEqual(stats1["twtavu_detail_remaining"], 0)
            self.assertEqual(stats1["stop_reason"], "max_requests_reached")
            self.assertEqual(stats1["status"], "stopped_with_events_remaining")
            self.assertEqual(stats1["max_requests"], 4)
            self._assert_counts_only(stats1, out1)

            fetcher2 = _FakeFetcher()
            stats2, _ = _run(paths, {"max_requests": 25}, fetcher2)
            self.assertEqual(fetcher2.urls, EXPECTED_URLS[4:])
            self.assertEqual(stats2["requests_sent"], 2)
            self.assertEqual(stats2["retained"], 4)
            self.assertEqual(stats2["fetched"], 2)
            self.assertEqual(stats2["remaining"], 0)
            self.assertEqual(stats2["stop_reason"], "")
            self.assertEqual(stats2["status"], "complete")
            tauu_det, t49_det = _detail_dirs(paths)
            self.assertEqual(_file_names(tauu_det), EXPECTED_TWTAVU_FILES)
            self.assertEqual(_file_names(t49_det), EXPECTED_TWT49U_FILES)

            # A cap of zero sends nothing and reports everything as remaining.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher0 = _FakeFetcher()
            stats0, _ = _run(paths, {"max_requests": 0}, fetcher0)
            self.assertEqual(fetcher0.urls, [])
            self.assertEqual(stats0["requests_sent"], 0)
            self.assertEqual(stats0["remaining"], 6)
            self.assertEqual(stats0["stop_reason"], "max_requests_reached")

    def test_07_training_side_or_unknown_symbol_in_sealed_price_folder_refuses_with_zero_requests(self):
        for planted in ("TRWA_2020.json", "ZZZZ_2020.json", "XSYM_2020.json"):
            with self.subTest(planted=planted), tempfile.TemporaryDirectory() as td:
                paths = _build_sim_tree(Path(td), opened=True)
                sealed_tw = paths["raw_dir"] / "stage4_locked_test_prices" / "twse_fmsrfk"
                (sealed_tw / planted).write_text("SIMULATED planted file", encoding="utf-8")
                fetcher = _FakeFetcher()
                with self.assertRaises(LockViolationError) as ctx:
                    _run(paths, {}, fetcher)
                self.assertEqual(fetcher.urls, [])
                self._assert_no_identifier_text(str(ctx.exception))
                tauu_det, t49_det = _detail_dirs(paths)
                self.assertFalse(tauu_det.exists())
                self.assertFalse(t49_det.exists())
                self.assertEqual(_read_download_index_rows(paths), [])
                # The plan and the dry run refuse too.
                with self.assertRaises(LockViolationError):
                    plan_locked_test_tw_corporate_action_detail_fetch(paths)
                with self.assertRaises(LockViolationError):
                    _run(paths, {"dry_run": True}, fetcher)
                self.assertEqual(fetcher.urls, [])

    def test_07b_target_symbol_on_non_locked_side_is_counted_and_refused(self):
        em_rows = _sim_entity_master_rows()
        self.assertEqual(count_target_symbols_on_non_locked_side({"LTWA": "x", "LTWB": "y", "LTWC": "z"}, em_rows), 0)
        self.assertEqual(count_target_symbols_on_non_locked_side(["LTWA", "TRWA", "XSYM"], em_rows), 2)
        # A row with an unexpected side value counts as not locked (fail closed).
        odd_rows = em_rows + [{"entity_id": "E_TW_900099", "side": "", "jurisdiction_exchange": "TW", "primary_symbol": "LTWB", "all_symbols": "LTWB"}]
        self.assertEqual(count_target_symbols_on_non_locked_side(["LTWA", "LTWB"], odd_rows), 1)
        # The target selection leaves out the symbol shared across sides, the locked company without price files, and every training symbol.
        targets = mod._select_locked_test_tw_target_symbols(em_rows, ["LTWA_2019", "LTWA_2020", "LTWB_2020", "LTWC_2021", "XSYM_2020", "TRWA_2020", "ZZZZ_2020", "ltwc_2022"])
        self.assertEqual(targets, {"LTWA": "E_TW_900001", "LTWB": "E_TW_900002", "LTWC": "E_TW_900003"})
        # When the run meets a target symbol that is also on a non-locked side, it refuses before any request.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher()
            with mock.patch.object(mod, "count_target_symbols_on_non_locked_side", return_value=1):
                with self.assertRaises(LockViolationError):
                    _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, [])

    def test_08_invalid_or_failed_responses_are_discarded_counted_and_leave_no_file(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher(behaviors={1: "not_json", 3: "http_500", 4: "stat_not_string"})
            stats, stdout_text = _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, EXPECTED_URLS)
            self.assertEqual(stats["requests_sent"], 6)
            self.assertEqual(stats["fetched"], 3)
            self.assertEqual(stats["errors"], 3)
            self.assertEqual(stats["remaining"], 3)
            self.assertEqual(stats["twtavu_detail_errors"], 1)
            self.assertEqual(stats["twt49u_detail_errors"], 2)
            self.assertEqual(stats["status"], "finished_with_errors_remaining")
            self.assertEqual(stats["stop_reason"], "")
            tauu_det, t49_det = _detail_dirs(paths)
            # No file for a discarded answer and no temporary file left behind.
            self.assertEqual(_file_names(tauu_det), ["LTWA_20190305.json"])
            self.assertEqual(_file_names(t49_det), ["LTWA_20200618.json", "LTWB_20210901.json"])
            rows = _read_download_index_rows(paths)
            self.assertEqual(len(rows), 6)
            discarded = [r for r in rows if "[INVALID_OR_ERROR_DISCARDED]" in r["notes"]]
            self.assertEqual(len(discarded), 3)
            for r in discarded:
                self.assertEqual(r["relative_path"], "")
                self.assertEqual(r["bytes"], "0")
                self.assertEqual(r["sha256"], "")
            self.assertEqual(sorted(r["http_status"] for r in discarded), ["200", "200", "500"])
            self._assert_counts_only(stats, stdout_text)

            # A later run asks again for exactly the three discarded events.
            fetcher2 = _FakeFetcher()
            stats2, _ = _run(paths, {}, fetcher2)
            self.assertEqual(fetcher2.urls, [EXPECTED_URLS[1], EXPECTED_URLS[3], EXPECTED_URLS[4]])
            self.assertEqual(stats2["remaining"], 0)
            self.assertEqual(stats2["retained"], 3)
            self.assertEqual(stats2["fetched"], 3)

    def test_08b_valid_json_with_stat_not_ok_is_kept_counted_and_not_requested_again(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher(behaviors={2: "stat_no_data"})
            stats, _ = _run(paths, {}, fetcher)
            self.assertEqual(stats["fetched"], 6)
            self.assertEqual(stats["errors"], 0)
            self.assertEqual(stats["fetched_kept_with_stat_not_ok"], 1)
            _, t49_det = _detail_dirs(paths)
            self.assertEqual(json.loads((t49_det / "LTWA_20200618.json").read_text(encoding="utf-8"))["stat"], "SIMULATED no data")
            # The alignment parser leaves such a file out, as it does for the training side.
            parsed_49 = parse_twse_twt49u_detail_payloads(_load_detail_jsons_like_alignment(t49_det))
            self.assertNotIn(("LTWA", "20200618"), parsed_49)
            fetcher2 = _FakeFetcher()
            stats2, _ = _run(paths, {}, fetcher2)
            self.assertEqual(fetcher2.urls, [])
            self.assertEqual(stats2["retained"], 6)

    def test_08c_file_that_appears_during_a_request_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher(behaviors={0: "race"})
            stats, _ = _run(paths, {}, fetcher)
            tauu_det, _t49 = _detail_dirs(paths)
            self.assertEqual((tauu_det / "LTWA_20190305.json").read_text(encoding="utf-8"), "SIMULATED file written by another process")
            self.assertEqual(stats["requests_sent"], 6)
            self.assertEqual(stats["fetched"], 5)
            self.assertEqual(stats["retained"], 1)
            self.assertEqual(stats["errors"], 0)
            self.assertEqual(stats["remaining"], 0)
            self.assertEqual(_file_names(tauu_det), EXPECTED_TWTAVU_FILES)
            rows = _read_download_index_rows(paths)
            self.assertEqual(len([r for r in rows if "[RESPONSE_DISCARDED_EXISTING_FILE_KEPT]" in r["notes"]]), 1)

    def test_09_offline_error_aborts_cleanly_with_counts(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher(behaviors={2: "offline"})
            stats, stdout_text = _run(paths, {}, fetcher)
            # Two answered requests, then the attempt that met the DNS failure, then nothing more.
            self.assertEqual(fetcher.urls, EXPECTED_URLS[:3])
            self.assertTrue(stats["offline_dns_failure"])
            self.assertEqual(stats["stop_reason"], "offline_dns_failure")
            self.assertEqual(stats["requests_sent"], 2)
            self.assertEqual(stats["fetched"], 2)
            self.assertEqual(stats["errors"], 0)
            self.assertEqual(stats["remaining"], 4)
            self.assertEqual(stats["status"], "stopped_with_events_remaining")
            tauu_det, t49_det = _detail_dirs(paths)
            self.assertEqual(_file_names(tauu_det), EXPECTED_TWTAVU_FILES)
            self.assertEqual(_file_names(t49_det), [])
            self.assertEqual(len(_read_download_index_rows(paths)), 2)
            self._assert_counts_only(stats, stdout_text)

    def test_10_dry_run_sends_nothing_writes_nothing_and_prints_label_value_lines(self):
        for opened, gate in ((False, "blocked_until_LOCKED_TEST_OPENED_row"), (True, "authorized")):
            with self.subTest(opened=opened), tempfile.TemporaryDirectory() as td:
                paths = _build_sim_tree(Path(td), opened=opened)
                before = _tree_snapshot(td)
                fetcher = _FakeFetcher()
                sleeps = []
                stats, stdout_text = _run(paths, {"dry_run": True, "max_requests": 4}, fetcher, sleeps=sleeps)
                self.assertEqual(fetcher.urls, [])
                self.assertEqual(sleeps, [])
                self.assertEqual(_tree_snapshot(td), before)
                self.assertTrue(stats["dry_run"])
                self.assertEqual(stats["requests_sent"], 0)
                self.assertEqual(stats["opening_gate"], gate)
                self.assertEqual(stats["twse_source_permission"], "allowed")
                self.assertEqual(stats["detail_requests_remaining_total"], 6)
                self.assertEqual(stats["requests_within_max_requests_cap"], 4)
                self.assertEqual(stats["requests_remaining_beyond_max_requests_cap"], 2)
                lines = stdout_text.splitlines()
                self.assertGreater(len(lines), 10)
                for line in lines:
                    self.assertEqual(len(line.split("\t")), 2, msg=line)
                self.assertIn("requests_sent\t0", lines)
                self.assertIn("dry_run\tTrue", lines)
                self.assertIn("target_tw_locked_test_symbols\t3", lines)
                self.assertIn("twtavu_detail_requests_remaining\t2", lines)
                self.assertIn("twt49u_detail_requests_remaining\t4", lines)
                self.assertIn(f"opening_gate\t{gate}", lines)
                self.assertIn(f"authorized_locked_test_quadrants\t{'Q4_18' if opened else 'none'}", lines)
                self._assert_counts_only(stats, stdout_text)

    def test_11_no_symbol_and_no_entity_id_in_returned_dicts_stdout_run_record_or_refusals(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                plan = plan_locked_test_tw_corporate_action_detail_fetch(paths)
            self._assert_counts_only(plan, out.getvalue())
            dry_stats, dry_out = _run(paths, {"dry_run": True}, _FakeFetcher())
            self._assert_counts_only(dry_stats, dry_out)
            self.assertFalse((paths["run_records_dir"] / RUN_RECORD_FILE_NAME).exists())
            real_stats, real_out = _run(paths, {}, _FakeFetcher(behaviors={1: "not_json"}))
            self._assert_counts_only(real_stats, real_out)
            self.assertEqual(real_stats["errors"], 1)
            # The run record exists only after a real run, carries the same counts, and names no company.
            record_path = paths["run_records_dir"] / RUN_RECORD_FILE_NAME
            self.assertTrue(record_path.is_file())
            record_text = record_path.read_text(encoding="utf-8")
            self._assert_no_identifier_text(record_text)
            record = json.loads(record_text)
            self.assertEqual(record["summary"], real_stats)
            self.assertEqual(record["command_argv"], SIM_ARGV)
            self.assertEqual(record["outputs_sha256"], {})
            self.assertTrue(any(k.endswith("entity_master_v1.tsv") for k in record["inputs_sha256"]))
            self.assertTrue(any(k.endswith("opening_ledger.tsv") for k in record["inputs_sha256"]))
            self.assertTrue(any(k.endswith("twt49u_2020.json") for k in record["inputs_sha256"]))

    def test_11a_identifier_planted_into_the_counts_is_refused_by_the_module_itself(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            original = mod._resolve_locked_test_tw_targets

            def _leaking_key(p):
                targets, counts, em_path = original(p)
                return targets, dict(counts, primary_symbol="LTWA"), em_path

            def _leaking_value(p):
                targets, counts, em_path = original(p)
                return targets, dict(counts, sim_note="E_TW_900001"), em_path

            for leaking in (_leaking_key, _leaking_value):
                with self.subTest(leak=leaking.__name__):
                    fetcher = _FakeFetcher()
                    with mock.patch.object(mod, "_resolve_locked_test_tw_targets", leaking):
                        with self.assertRaises(LockViolationError):
                            plan_locked_test_tw_corporate_action_detail_fetch(paths)
                        with self.assertRaises(LockViolationError):
                            _run(paths, {"dry_run": True}, fetcher)
                    self.assertEqual(fetcher.urls, [])

    def test_11b_download_index_rows_follow_the_sealed_bookkeeping_convention(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            _run(paths, {}, _FakeFetcher())
            rows = _read_download_index_rows(paths)
            self.assertEqual(len(rows), 6)
            self.assertEqual([r["redacted_url"] for r in rows], EXPECTED_URLS)
            expected_entity = {"LTWA": "E_TW_900001", "LTWB": "E_TW_900002", "LTWC": "E_TW_900003"}
            for r in rows:
                self.assertEqual(r["source_id"], "twse_taiwan")
                self.assertEqual(r["event_kind"], DOWNLOAD_INDEX_EVENT_KIND)
                self.assertEqual(r["event_kind"], "stage6_locked_test_twse_corp_action_detail")
                self.assertEqual(r["http_status"], "200")
                self.assertEqual(r["replaces_sha256"], "")
                query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(r["redacted_url"]).query))
                code = query["STK_NO"]
                date = query.get("T1") or query.get("FILE_DATE")
                subdir = "twse_twt49u_detail" if "T1" in query else "twse_twtauu_detail"
                self.assertTrue(r["relative_path"].endswith(f"Pipeline data/raw/stage4_locked_test_prices/{subdir}/{code}_{date}.json"), msg=r["relative_path"])
                kept = paths["repo_root"] / r["relative_path"]
                self.assertEqual(hashlib.sha256(kept.read_bytes()).hexdigest(), r["sha256"])
                self.assertEqual(str(kept.stat().st_size), r["bytes"])
                # The note names the company by its entity_id and not by its symbol.
                self.assertIn(expected_entity[code], r["notes"])
                self.assertNotIn(code, r["notes"])
                self.assertIn(date, r["notes"])

    def test_12_pacing_waits_at_least_two_seconds_between_consecutive_requests(self):
        # The SIMULATED registry asks for 0.01 seconds only; the floor of 2.0 seconds must hold all the same.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True, min_pause_seconds="0.01")
            clock = _FakeClock()
            fetcher = _FakeFetcher(clock=clock, seconds_per_request=0.25)
            stats, _ = _run(paths, {"max_runtime_seconds": 10_000}, fetcher, clock=clock)
            self.assertEqual(stats["requests_sent"], 6)
            self.assertEqual(stats["min_pause_seconds_between_requests"], 2.0)
            self.assertEqual(len(clock.sleeps), 5)
            for asked in clock.sleeps:
                self.assertGreaterEqual(asked, 2.0)
            for previous_end, next_start in zip(fetcher.end_times[:-1], fetcher.start_times[1:]):
                self.assertGreaterEqual(next_start - previous_end, 2.0)
        # A longer pause in the registry is honoured.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True, min_pause_seconds="3.5")
            clock = _FakeClock()
            fetcher = _FakeFetcher(clock=clock, seconds_per_request=0.25)
            stats, _ = _run(paths, {"max_runtime_seconds": 10_000}, fetcher, clock=clock)
            self.assertEqual(stats["min_pause_seconds_between_requests"], 3.5)
            self.assertEqual(clock.sleeps, [3.5] * 5)
        # Failed answers are paced as well.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            clock = _FakeClock()
            fetcher = _FakeFetcher(behaviors={0: "http_500", 1: "not_json"}, clock=clock, seconds_per_request=0.25)
            _run(paths, {"max_runtime_seconds": 10_000}, fetcher, clock=clock)
            for previous_end, next_start in zip(fetcher.end_times[:-1], fetcher.start_times[1:]):
                self.assertGreaterEqual(next_start - previous_end, 2.0)

    def test_13_max_runtime_seconds_stops_the_run_cleanly(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            clock = _FakeClock()
            fetcher = _FakeFetcher(clock=clock, seconds_per_request=0.25)
            # Requests start at 0.00, 2.25 and 4.50 SIMULATED seconds; the fourth would start at 6.75, beyond the budget of 5.
            stats, _ = _run(paths, {"max_runtime_seconds": 5}, fetcher, clock=clock)
            self.assertEqual(fetcher.urls, EXPECTED_URLS[:3])
            self.assertEqual(stats["requests_sent"], 3)
            self.assertEqual(stats["remaining"], 3)
            self.assertEqual(stats["stop_reason"], "max_runtime_seconds_reached")
            self.assertEqual(clock.sleeps, [2.0, 2.0])

    def test_14_free_disk_floor_stops_before_any_request(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher()
            stats, stdout_text = _run(paths, {"min_free_disk_gb": 1e12}, fetcher)
            self.assertEqual(fetcher.urls, [])
            self.assertEqual(stats["requests_sent"], 0)
            self.assertEqual(stats["remaining"], 6)
            self.assertEqual(stats["stop_reason"], "free_disk_floor_refusal")
            self.assertIn("Insufficient free disk space", stats["refusal_reason"])
            self._assert_counts_only(stats, stdout_text)

    def test_15_source_registry_refusal_sends_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True, student_confirmed="no")
            fetcher = _FakeFetcher()
            with self.assertRaises(LockViolationError) as ctx:
                _run(paths, {}, fetcher)
            self.assertIn("Refused TWSE fetch", str(ctx.exception))
            self.assertEqual(fetcher.urls, [])
            tauu_det, t49_det = _detail_dirs(paths)
            self.assertFalse(tauu_det.exists())
            self.assertFalse(t49_det.exists())
            dry_stats, dry_out = _run(paths, {"dry_run": True}, fetcher)
            self.assertEqual(dry_stats["twse_source_permission"], "refused")
            self.assertIn("twse_source_permission\trefused", dry_out.splitlines())
            self.assertEqual(fetcher.urls, [])

    def test_16_only_the_two_detail_request_forms_on_the_twse_host_are_allowed(self):
        for url in EXPECTED_URLS:
            self.assertTrue(assert_allowed_twse_detail_url(url))
        self.assertEqual(mod.build_twtavu_detail_url("LTWA", "20190305"), EXPECTED_TWTAVU_URLS[0])
        self.assertEqual(mod.build_twt49u_detail_url("LTWA", "20200618"), EXPECTED_TWT49U_URLS[0])
        refused = [
            "https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date=20200101&stockNo=LTWA",
            "https://www.twse.com.tw/exchangeReport/TWTAUU?startDate=20200101&endDate=20201231&response=json",
            "https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=LUSA",
            "http://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=json",
            "https://www.twse.com.tw.example.invalid/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=json",
            "https://www.twse.com.tw:8443/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=json",
            "https://user@www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=json",
            "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=json&extra=1",
            "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&FILE_DATE=20200618&response=json",
            "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=LTWA&T1=20200618&response=csv",
            "https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=&T1=20200618&response=json",
            "https://www.twse.com.tw/rwd/zh/reducation/TWTAVUDetail?STK_NO=LTWA&FILE_DATE=20190305&response=json#fragment",
            "",
            None,
        ]
        for url in refused:
            with self.subTest(url=url):
                with self.assertRaises(LockViolationError) as ctx:
                    assert_allowed_twse_detail_url(url)
                self._assert_no_identifier_text(str(ctx.exception))
        # Inside a run the guard sits directly before the request: a URL of a price endpoint is never handed to the fetcher.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher()
            with mock.patch.object(mod, "build_twt49u_detail_url", side_effect=lambda code, t1: f"https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date={t1}&stockNo={code}"):
                with self.assertRaises(LockViolationError):
                    _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, EXPECTED_TWTAVU_URLS)

    def test_17_event_selection_rules_of_single_list_payloads(self):
        targets = frozenset({"LTWA", "LTWB", "LTWC"})
        # TWT49U: explicit 息值 column skips the whole payload.
        explicit_row = ["109年07月15日", "LTWA", "SIMULATED", "0", "0", "0", "0", "0", "權息", "0", "0", "0", "0", "LTWA,20200715", "SIMULATED", "0", "0"]
        self.assertEqual(
            extract_twt49u_detail_keys_from_twt49u_list({"stat": "OK", "fields": TWT49U_LIST_FIELDS_WITH_CASH_COLUMN, "data": [explicit_row]}, targets),
            ("skipped_explicit_cash_dividend_column", []),
        )
        # TWT49U: the date boundary 20090101 is included, the day before is not; a short row and a non-list row are passed over.
        doc = {"stat": "OK", "fields": TWT49U_LIST_FIELDS_WITHOUT_CASH_COLUMN, "data": [
            _twt49u_row("97年12月31日", "LTWA", "權息", "LTWA,20081231"),
            _twt49u_row("98年01月01日", "LTWA", "權息", "LTWA,20090101"),
            _twt49u_row("98年01月02日", "ltwb", "權息", ""),
            _twt49u_row("not a date", "LTWC", "權息", ""),
            ["98年02月02日", "LTWC"],
            "SIMULATED not a row",
        ]}
        self.assertEqual(extract_twt49u_detail_keys_from_twt49u_list(doc, targets), ("used", [("LTWA", "20090101"), ("LTWB", "20090102")]))
        self.assertEqual(extract_twt49u_detail_keys_from_twt49u_list({"stat": "OK", "fields": ["股票代號"], "data": []}, targets), ("skipped_missing_columns", []))
        self.assertEqual(extract_twt49u_detail_keys_from_twt49u_list(None, targets), ("skipped_unreadable_or_stat_not_ok", []))
        self.assertEqual(extract_twt49u_detail_keys_from_twt49u_list({"stat": "SIMULATED no data"}, targets), ("skipped_unreadable_or_stat_not_ok", []))
        # TWTAUU: only rows of target symbols whose detail key names the same code and an all-digit date.
        doc_tauu = {"stat": "OK", "fields": TWTAUU_LIST_FIELDS, "data": [
            _twtauu_row("108/03/05", "LTWA", "LTWA  ,20190305"),
            _twtauu_row("108/03/06", "TRWA", "TRWA  ,20190306"),
            _twtauu_row("108/03/07", "LTWB", "LTWC  ,20190307"),
            _twtauu_row("108/03/08", "LTWC", "LTWC"),
            ["108/03/09"],
        ]}
        self.assertEqual(extract_twtavu_detail_keys_from_twtauu_list(doc_tauu, targets), ("used", [("LTWA", "20190305")]))
        self.assertEqual(extract_twtavu_detail_keys_from_twtauu_list({"stat": "OK", "fields": ["名稱"], "data": []}, targets), ("skipped_missing_columns", []))
        self.assertEqual(extract_twtavu_detail_keys_from_twtauu_list([], targets), ("skipped_unreadable_or_stat_not_ok", []))
        # With no target symbol nothing is selected, whatever the lists hold.
        self.assertEqual(extract_twtavu_detail_keys_from_twtauu_list(doc_tauu, frozenset()), ("used", []))
        self.assertEqual(extract_twt49u_detail_keys_from_twt49u_list(doc, frozenset()), ("used", []))

    def test_18_budget_keys_defaults_and_validation(self):
        self.assertEqual(read_fetch_budget_from_config({}), {"max_requests": 25, "max_runtime_seconds": 2880, "max_bytes": 20_000_000, "min_free_disk_gb": 2.0})
        self.assertEqual(
            read_fetch_budget_from_config({"max_requests": 600, "max_runtime_seconds": 3000, "max_bytes": 1000, "min_free_disk_gb": 0.5, "max_requests_unused": None}),
            {"max_requests": 600, "max_runtime_seconds": 3000, "max_bytes": 1000, "min_free_disk_gb": 0.5},
        )
        self.assertEqual(read_fetch_budget_from_config({"max_requests": None})["max_requests"], 25)
        for bad in ({"max_requests": -1}, {"max_runtime_seconds": 0}, {"max_bytes": 0}, {"min_free_disk_gb": -0.1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    read_fetch_budget_from_config(bad)
        # An invalid budget refuses before anything else happens.
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            fetcher = _FakeFetcher()
            with self.assertRaises(ValueError):
                _run(paths, {"max_requests": -1}, fetcher)
            self.assertEqual(fetcher.urls, [])

    def test_19_no_sealed_price_files_means_no_targets_and_no_requests(self):
        with tempfile.TemporaryDirectory() as td:
            paths = _build_sim_tree(Path(td), opened=True)
            sealed_tw = paths["raw_dir"] / "stage4_locked_test_prices" / "twse_fmsrfk"
            for p in list(sealed_tw.iterdir()):
                p.unlink()
            plan = plan_locked_test_tw_corporate_action_detail_fetch(paths)
            self.assertEqual(plan["target_tw_locked_test_symbols"], 0)
            self.assertEqual(plan["detail_events_total"], 0)
            fetcher = _FakeFetcher()
            stats, _ = _run(paths, {}, fetcher)
            self.assertEqual(fetcher.urls, [])
            self.assertEqual(stats["requests_sent"], 0)
            self.assertEqual(stats["detail_events_total"], 0)
            self.assertEqual(stats["status"], "complete")


def _defect_opening_gate_always_open(_ledger_path):
    return {"authorized_open": ["Q1_18"], "closed_open": [], "authorized_locked_test": ["Q4_18"], "sealed_locked_test": [], "ledger_event_count": 1}


def _defect_sealed_audit_always_clean(_sealed_tw_dir, _sealed_av_dir, _entity_master_rows):
    return {"sealed_tw_companies_on_disk": 3, "sealed_us_companies_on_disk": 1, "train_companies_touched": 0, "unknown_symbols_on_disk": 0, "train_symbols_detected": [], "unknown_symbols_detected": []}


def _defect_targets_include_a_training_symbol(entity_master_rows, sealed_tw_price_file_stems):
    return {"LTWA": "E_TW_900001", "LTWB": "E_TW_900002", "LTWC": "E_TW_900003", "TRWA": "E_TW_900005"}


_ORIGINAL_EXTRACT_TWT49U = mod.extract_twt49u_detail_keys_from_twt49u_list
_ORIGINAL_READ_BUDGET = mod.read_fetch_budget_from_config


def _defect_explicit_cash_column_not_skipped(doc, target_symbols):
    if isinstance(doc, dict):
        doc = dict(doc, fields=["SIMULATED renamed column" if str(f).strip() == "息值" else f for f in (doc.get("fields") or [])])
    return _ORIGINAL_EXTRACT_TWT49U(doc, target_symbols)


def _defect_max_requests_ignored(config):
    return dict(_ORIGINAL_READ_BUDGET(config), max_requests=1_000_000)


def _defect_price_files_are_opened(sealed_tw_dir):
    for path in sorted(Path(sealed_tw_dir).glob("*.json")):
        path.read_text(encoding="utf-8")
        yield path.stem


class TestPlantedDefectsAreCaught(unittest.TestCase):
    """Planted-defect gate: each SIMULATED defect is patched into the module, and the named test of `TestStage6TwLockedDetailFetch` must then fail. A defect that leaves its test passing would show that the test checks too little."""

    PLANTED_DEFECTS = (
        ("opening gate always open", (("inspect_authorized_open_quadrants", _defect_opening_gate_always_open),), "test_02_real_run_without_opening_row_is_refused_with_zero_requests"),
        ("sealed folder audit always clean", (("count_sealed_locked_test_files_on_disk", _defect_sealed_audit_always_clean),), "test_07_training_side_or_unknown_symbol_in_sealed_price_folder_refuses_with_zero_requests"),
        ("training symbol among the targets, second check blind", (("_select_locked_test_tw_target_symbols", _defect_targets_include_a_training_symbol), ("count_target_symbols_on_non_locked_side", lambda targets, rows: 0)), "test_03_opened_run_requests_expected_urls_on_twse_host_and_none_for_training_side"),
        ("training symbol among the targets, plan", (("_select_locked_test_tw_target_symbols", _defect_targets_include_a_training_symbol), ("count_target_symbols_on_non_locked_side", lambda targets, rows: 0)), "test_01_plan_counts_test_side_events_only_and_equals_hand_count"),
        ("retained files requested again", (("_is_retained_file", lambda path: False),), "test_05_second_run_sends_zero_requests_and_overwrites_nothing"),
        ("sealed price files are opened (caught through the file mode 000 of the fixture; not caught when the tests run as the user root)", (("_iter_sealed_tw_price_file_stems", _defect_price_files_are_opened),), "test_01_plan_counts_test_side_events_only_and_equals_hand_count"),
        ("max_requests ignored", (("read_fetch_budget_from_config", _defect_max_requests_ignored),), "test_06_max_requests_stops_the_run_reports_remaining_and_a_later_run_completes"),
        ("URL guard removed", (("assert_allowed_twse_detail_url", lambda url: True),), "test_16_only_the_two_detail_request_forms_on_the_twse_host_are_allowed"),
        ("pause floor removed", (("TWSE_MIN_PAUSE_SECONDS_FLOOR", 0.0),), "test_12_pacing_waits_at_least_two_seconds_between_consecutive_requests"),
        ("date rule 20090101 removed", (("TWT49U_DETAIL_FIRST_T1", "00000000"),), "test_01_plan_counts_test_side_events_only_and_equals_hand_count"),
        ("explicit cash-dividend column not skipped", (("extract_twt49u_detail_keys_from_twt49u_list", _defect_explicit_cash_column_not_skipped),), "test_01_plan_counts_test_side_events_only_and_equals_hand_count"),
        ("source permission always granted", (("check_data_fetch_allowed", lambda row, will_write_raw_to_disk=True, origin_row=None: []),), "test_15_source_registry_refusal_sends_nothing"),
        ("files written into the training-side folder names", (("DETAIL_SUBDIR_BY_KIND", {"twtavu_detail": "twse_twtauu_detail_wrong", "twt49u_detail": "twse_twt49u_detail_wrong"}),), "test_04_files_land_in_sealed_detail_folders_and_alignment_parsers_accept_them"),
    )

    def test_every_planted_defect_makes_its_test_fail(self):
        for label, patches, test_name in self.PLANTED_DEFECTS:
            if label.startswith("sealed price files are opened") and hasattr(os, "geteuid") and os.geteuid() == 0:
                continue
            with self.subTest(defect=label):
                # Without the defect the named test passes ...
                clean = unittest.TestResult()
                TestStage6TwLockedDetailFetch(test_name).run(clean)
                self.assertTrue(clean.wasSuccessful(), msg=f"{test_name} must pass without a planted defect")
                # ... and with the defect it fails or errors.
                with contextlib.ExitStack() as stack:
                    for attribute, replacement in patches:
                        stack.enter_context(mock.patch.object(mod, attribute, replacement))
                    planted = unittest.TestResult()
                    with contextlib.redirect_stdout(io.StringIO()):
                        TestStage6TwLockedDetailFetch(test_name).run(planted)
                self.assertFalse(planted.wasSuccessful(), msg=f"planted defect {label!r} was not caught by {test_name}")
                self.assertGreater(len(planted.failures) + len(planted.errors), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

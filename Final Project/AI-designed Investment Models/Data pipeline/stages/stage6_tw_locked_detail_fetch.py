"""Stage 6 post-opening fetch of TWSE `TWT49UDetail` and `TWTAVUDetail` corporate-action detail JSON files for sealed Taiwan `locked_test_company` symbols into `raw/stage4_locked_test_prices/` (ledger-gated, symmetric lock check, paced, retain-by-default, counts-only output, no price endpoint, no other host).

Written on 2026-12-20 by Claude Fable 5.2 (helper agent `program-writer` in Claude Code) at the order of the main conversation, which cites the student's decision in log entry 314 of 2026-12-20: the detail files of test-side Taiwan companies are fetched from TWSE after the locked test set has been opened in `opening_ledger.tsv`, with no new companies, no price requests and no request to Alpha Vantage.

What the module does
- It finds the target symbols: Taiwan `locked_test_company` rows of the frozen `entity_master_v1.tsv` whose primary symbol is the prefix (text before the first `_`) of at least one file NAME in the sealed folder `raw/stage4_locked_test_prices/twse_fmsrfk/`, with the same exclusion of symbols shared across sides that `stages.stage6_locked_test.align_locked_test_entries` applies. Only file names are read there; no price file is opened.
- It reads the market-wide event lists that are already on disk (`raw/stage3_prices/twse_twtauu/twtauu_*.json` and `raw/stage3_prices/twse_twt49u/twt49u_*.json`), one file at a time, and selects the events of the target symbols with the same rules as parts 3 and 4 of `stages.stage3_lock_and_fetch.fetch_twse_corporate_action_supplements` (same field names, same `權息` filter, same rule `T1 >= 20090101`, same skip of payloads that carry an explicit `息值` column, same de-duplication, same order: capital reductions first, then combined events).
- It requests one detail JSON per selected event and writes it as `<SYMBOL>_<DATE>.json` into `raw/stage4_locked_test_prices/twse_twtauu_detail/` (endpoint `TWTAVUDetail`) or `raw/stage4_locked_test_prices/twse_twt49u_detail/` (endpoint `TWT49UDetail`). These are the two folders and the file-name form that `align_locked_test_entries` loads.

What it refuses (each with zero requests)
- A real run while `opening_ledger.tsv` holds no `LOCKED_TEST_OPENED_*` row that names a locked-test quadrant (`LockViolationError`).
- Any run, also a plan or a dry run, while the sealed price folder holds a file of a training-side or unknown symbol, or while a target symbol also belongs to a row that is not `locked_test_company` (`LockViolationError`).
- A real run while the source registry does not permit `twse_taiwan` (`LockViolationError`, as the existing function does).
- Any URL other than the two detail request forms on host `www.twse.com.tw` (`LockViolationError`; this guard sits directly before every request).

Budgets and resumption
- `config["max_requests"]` caps the HTTP requests of one run. The pipeline's command-line default is 25, far below the number of events of the sealed test side, so THE CALLER MUST RAISE IT (or run the segment repeatedly). When the cap is reached the run stops cleanly and reports how many events remain; a later run requests only what is still missing.
- `config["max_runtime_seconds"]`, `config["max_bytes"]` and `config["min_free_disk_gb"]` are honoured; a run that hits the runtime budget or the free-disk floor stops cleanly with its counts.
- Retain by default, with no overwrite option: a file that exists with size > 0 is never requested again and never overwritten.
- A response that TWSE answers as valid JSON with a string `stat` is kept even when `stat` is not `OK` (the same rule as the existing function, so that an event without detail data is not requested forever); the count `fetched_kept_with_stat_not_ok` shows how many such files a run kept, because a busy-server notice would be kept the same way.

Privacy
- Everything this module prints or returns is a count, a flag, a quadrant label or a fixed reason text. No symbol, no `entity_id` and no price is printed or returned, and exception messages carry counts only.
- The download index receives one row per request, following the convention of the sealed bookkeeping in `stages.stage4_scale_up._run_scale_up_locked_test_bookkeeping`: the note names the company by its `entity_id` (not by its symbol), `relative_path` is the kept file's path relative to the repository root (empty when the response was discarded), and the request URL is recorded as sent.

Memory: one event-list file is parsed at a time (each refused above `MAX_EVENT_LIST_FILE_BYTES`); the entity master is read under a row bound; the only objects that grow are the set of target symbols and the set of already seen (symbol, date) pairs of target symbols, both bounded by the size of the frozen entity master and of the event lists.
"""
import json
import time
import urllib.parse
from pathlib import Path

from core.calibration_diagnostics import assert_no_private_identifiers
from core.fetch_guard import (
    DEFAULT_MIN_FREE_DISK_GB,
    FetchGuardError,
    check_free_disk_gb,
    compute_wait_seconds_reusing_fetch_pages,
    fetch_url_bounded,
    load_fetch_pages_module,
)
from core.indexes import append_download_index_row, redact_url_secrets
from core.locks import LockViolationError
from core.registry import RegistryError, check_data_fetch_allowed, load_source_registry
from core.run_record import build_run_record_dict, write_run_record
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    _load_tsv_bounded,
    inspect_authorized_open_quadrants,
)
from stages.stage3_lock_and_fetch import (
    STAGE3_MAX_BYTES,
    _extract_row_symbols,
    _tw_roc_date_compact,
    find_cross_side_symbol_collisions,
)
from stages.stage4_scale_up import count_sealed_locked_test_files_on_disk

TWSE_DETAIL_HOST = "www.twse.com.tw"
TWTAVU_DETAIL_URL_PATH = "/rwd/zh/reducation/TWTAVUDetail"
TWT49U_DETAIL_URL_PATH = "/rwd/zh/exRight/TWT49UDetail"
ALLOWED_QUERY_KEYS_BY_URL_PATH = {
    TWTAVU_DETAIL_URL_PATH: ("STK_NO", "FILE_DATE", "response"),
    TWT49U_DETAIL_URL_PATH: ("STK_NO", "T1", "response"),
}

KIND_TWTAVU = "twtavu_detail"
KIND_TWT49U = "twt49u_detail"
DETAIL_KINDS = (KIND_TWTAVU, KIND_TWT49U)
# The folder of the TWTAVUDetail files is named after the list TWTAUU, as on the training side and as `align_locked_test_entries` reads it.
DETAIL_SUBDIR_BY_KIND = {KIND_TWTAVU: "twse_twtauu_detail", KIND_TWT49U: "twse_twt49u_detail"}
ENDPOINT_NAME_BY_KIND = {KIND_TWTAVU: "TWTAVUDetail", KIND_TWT49U: "TWT49UDetail"}
LIST_KIND_TWTAUU = "twtauu_list"
LIST_KIND_TWT49U = "twt49u_list"
LIST_FILE_STATUSES = (
    "used",
    "skipped_unreadable_or_stat_not_ok",
    "skipped_missing_columns",
    "skipped_explicit_cash_dividend_column",
)

DOWNLOAD_INDEX_EVENT_KIND = "stage6_locked_test_twse_corp_action_detail"
RUN_RECORD_FILE_NAME = "stage6_tw_locked_detail_fetch_run_record.json"
RUN_RECORD_SEGMENT = "fetch-locked-test-tw-details"
PLAN_SCHEMA_VERSION = "stage6_tw_locked_detail_fetch_plan_v1"
SUMMARY_SCHEMA_VERSION = "stage6_tw_locked_detail_fetch_summary_v1"

TWSE_MIN_PAUSE_SECONDS_FLOOR = 2.0
TWT49U_DETAIL_FIRST_T1 = "20090101"
FETCH_TIMEOUT_SECONDS = 45
DEFAULT_MAX_REQUESTS = 25
DEFAULT_MAX_RUNTIME_SECONDS = 2880

MAX_ENTITY_MASTER_ROWS = 50_000
MAX_SEALED_PRICE_FILE_NAMES = 500_000
MAX_EVENT_LIST_FILES_PER_FOLDER = 1_000
MAX_EVENT_LIST_FILE_BYTES = 50_000_000


def build_twtavu_detail_url(stock_code, file_date):
    """Returns the TWSE `TWTAVUDetail` request URL for one capital reduction (the same text that `fetch_twse_corporate_action_supplements` builds). Pure function."""
    return f"https://{TWSE_DETAIL_HOST}{TWTAVU_DETAIL_URL_PATH}?STK_NO={urllib.parse.quote(stock_code)}&FILE_DATE={urllib.parse.quote(file_date)}&response=json"


def build_twt49u_detail_url(stock_code, t1_compact):
    """Returns the TWSE `TWT49UDetail` request URL for one combined ex-rights and ex-dividend event (the same text that `fetch_twse_corporate_action_supplements` builds). Pure function."""
    return f"https://{TWSE_DETAIL_HOST}{TWT49U_DETAIL_URL_PATH}?STK_NO={urllib.parse.quote(stock_code)}&T1={urllib.parse.quote(t1_compact)}&response=json"


def assert_allowed_twse_detail_url(url):
    """Raises `LockViolationError` unless `url` is one of the two allowed request forms: scheme `https`, host exactly `www.twse.com.tw` (no port, no user part), path `TWTAVUDetail` or `TWT49UDetail`, exactly that form's three query keys, `response=json`, no fragment. The message never repeats the URL, because the URL holds a symbol. Pure function."""
    refusal = "Refused: request URL is not one of the two allowed TWSE corporate-action detail request forms on www.twse.com.tw"
    if not isinstance(url, str):
        raise LockViolationError(refusal)
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != TWSE_DETAIL_HOST or parts.fragment:
        raise LockViolationError(refusal)
    allowed_keys = ALLOWED_QUERY_KEYS_BY_URL_PATH.get(parts.path)
    if allowed_keys is None:
        raise LockViolationError(refusal)
    pairs = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    if tuple(k for k, _v in pairs) != allowed_keys or any(v == "" for _k, v in pairs) or dict(pairs).get("response") != "json":
        raise LockViolationError(refusal)
    return True


def _select_locked_test_tw_target_symbols(entity_master_rows, sealed_tw_price_file_stems):
    """Returns `{SYMBOL: entity_id}` of the target symbols: Taiwan `locked_test_company` rows not sharing any symbol across sides, whose upper-case primary symbol is the text before the first `_` of at least one given file stem. Same rule as `align_locked_test_entries` (its `lt_by_tw_sym` and `fetched_tw_syms`). The result holds identifiers and is for use inside this module only: it is never printed or returned by the public functions. Pure function."""
    cross_side_syms = find_cross_side_symbol_collisions(entity_master_rows)
    locked_entity_id_by_symbol = {}
    for row in entity_master_rows:
        if row.get("jurisdiction_exchange") != "TW" or row.get("side") != "locked_test_company":
            continue
        if any(("TW", s) in cross_side_syms for s in _extract_row_symbols(row)):
            continue
        symbol = str(row.get("primary_symbol") or "").strip().upper()
        if symbol:
            locked_entity_id_by_symbol[symbol] = str(row.get("entity_id") or "").strip()
    symbols_on_disk = {str(stem).split("_")[0].strip().upper() for stem in sealed_tw_price_file_stems}
    return {symbol: locked_entity_id_by_symbol[symbol] for symbol in sorted(symbols_on_disk) if symbol in locked_entity_id_by_symbol}


def count_target_symbols_on_non_locked_side(target_symbols, entity_master_rows):
    """Counts the target symbols that also appear (as `primary_symbol` or in `all_symbols`) in a Taiwan row whose side is anything other than `locked_test_company`. The expected count is 0; any other value is a lock violation. Pure function."""
    non_locked_tw_symbols = set()
    for row in entity_master_rows:
        if str(row.get("jurisdiction_exchange", "")).strip().upper() != "TW":
            continue
        if str(row.get("side", "")).strip() == "locked_test_company":
            continue
        non_locked_tw_symbols.update(_extract_row_symbols(row))
    return sum(1 for symbol in target_symbols if str(symbol).strip().upper() in non_locked_tw_symbols)


def _iter_sealed_tw_price_file_stems(sealed_tw_dir):
    """Yields the stems of the `*.json` file NAMES in the sealed price folder, one at a time, and raises `RuntimeError` above `MAX_SEALED_PRICE_FILE_NAMES`. It reads the directory listing only and never opens a file."""
    directory = Path(sealed_tw_dir)
    if not directory.is_dir():
        return
    for idx, path in enumerate(directory.glob("*.json"), start=1):
        if idx > MAX_SEALED_PRICE_FILE_NAMES:
            raise RuntimeError(f"Sealed price folder holds more than {MAX_SEALED_PRICE_FILE_NAMES} file names")
        yield path.stem


def _resolve_locked_test_tw_targets(paths):
    """Loads the frozen entity master under a row bound, runs the symmetric lock check and returns `(targets, counts, entity_master_path)`, where `targets` is `{SYMBOL: entity_id}` (internal use only) and `counts` holds counts only. Raises `LockViolationError` (message with counts only) when the sealed price folder holds a training-side or unknown symbol, or when a target symbol also belongs to a row that is not `locked_test_company`. Reads file names only in the sealed price folders. Pure given file state."""
    em_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    if not em_path.is_file():
        raise FileNotFoundError("Missing frozen entity_master_v1.tsv")
    entity_master_rows = _load_tsv_bounded(em_path, max_rows=MAX_ENTITY_MASTER_ROWS)
    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"
    sealed_tw_dir = sealed_root / "twse_fmsrfk"
    sealed_av_dir = sealed_root / "av_us"

    sealed_audit = count_sealed_locked_test_files_on_disk(sealed_tw_dir, sealed_av_dir, entity_master_rows)
    if sealed_audit["train_companies_touched"] > 0 or sealed_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(
            "Refused locked-test TWSE detail fetch: sealed price folder contamination "
            f"(train_or_cross_side_symbols_on_disk={sealed_audit['train_companies_touched']}, unknown_symbols_on_disk={sealed_audit['unknown_symbols_on_disk']}); zero requests sent"
        )
    targets = _select_locked_test_tw_target_symbols(entity_master_rows, _iter_sealed_tw_price_file_stems(sealed_tw_dir))
    n_non_locked = count_target_symbols_on_non_locked_side(targets, entity_master_rows)
    if n_non_locked > 0:
        raise LockViolationError(
            f"Refused locked-test TWSE detail fetch: {n_non_locked} target symbol(s) also belong to a row that is not locked_test_company; zero requests sent"
        )
    counts = {
        "target_tw_locked_test_symbols": len(targets),
        "sealed_tw_price_symbols_on_disk": int(sealed_audit["sealed_tw_companies_on_disk"]),
    }
    return targets, counts, em_path


def extract_twtavu_detail_keys_from_twtauu_list(doc, target_symbols):
    """Selects the capital-reduction detail keys of the target symbols from ONE parsed market-wide `TWTAUU` list payload, with the row rules of part 3 of `fetch_twse_corporate_action_supplements`.

    Returns `(status, keys)`: `status` is one of `LIST_FILE_STATUSES`; `keys` is the list of `(stock_code, file_date)` in row order, not yet de-duplicated. A row is kept when its `股票代號` is a target symbol and its `詳細資料` cell splits at commas into the same code and an all-digit date. Pure function.
    """
    if not isinstance(doc, dict) or str(doc.get("stat") or "").upper() != "OK":
        return "skipped_unreadable_or_stat_not_ok", []
    fields = [str(x).strip() for x in (doc.get("fields") or [])]
    if "股票代號" not in fields:
        return "skipped_missing_columns", []
    code_i = fields.index("股票代號")
    detail_i = fields.index("詳細資料") if "詳細資料" in fields else None
    keys = []
    for row in doc.get("data") or []:
        if not isinstance(row, list) or len(row) <= code_i:
            continue
        code = str(row[code_i]).strip().upper()
        if code not in target_symbols:
            continue
        if detail_i is None or detail_i >= len(row):
            continue
        detail_parts = [x.strip() for x in str(row[detail_i] or "").split(",") if x.strip()]
        if len(detail_parts) < 2 or not detail_parts[1].isdigit():
            continue
        stock_code, file_date = detail_parts[0].upper(), detail_parts[1]
        if stock_code != code or stock_code not in target_symbols:
            continue
        keys.append((stock_code, file_date))
    return "used", keys


def extract_twt49u_detail_keys_from_twt49u_list(doc, target_symbols):
    """Selects the combined-event (`權息`) detail keys of the target symbols from ONE parsed market-wide `TWT49U` list payload, with the row rules of part 4 of `fetch_twse_corporate_action_supplements`.

    Returns `(status, keys)`: `status` is one of `LIST_FILE_STATUSES`; `keys` is the list of `(stock_code, t1_compact)` in row order, not yet de-duplicated. A payload that carries an explicit `息值` column is skipped whole (its cash dividend is stated in the list itself). A row is kept when `權/息` is exactly `權息`, its `股票代號` is a target symbol, and its date (from the `詳細資料` cell when that cell names the same code and an all-digit date, otherwise from the ROC date in `資料日期`) is on or after `20090101`. Pure function.
    """
    if not isinstance(doc, dict) or str(doc.get("stat") or "").upper() != "OK":
        return "skipped_unreadable_or_stat_not_ok", []
    fields = [str(x).strip() for x in (doc.get("fields") or [])]
    if "資料日期" not in fields or "股票代號" not in fields or "權/息" not in fields:
        return "skipped_missing_columns", []
    if "息值" in fields:
        return "skipped_explicit_cash_dividend_column", []
    date_i, code_i, kind_i = fields.index("資料日期"), fields.index("股票代號"), fields.index("權/息")
    detail_i = fields.index("詳細資料") if "詳細資料" in fields else None
    keys = []
    for row in doc.get("data") or []:
        if not isinstance(row, list) or len(row) <= max(date_i, code_i, kind_i):
            continue
        if str(row[kind_i]).strip() != "權息":
            continue
        code = str(row[code_i]).strip().upper()
        if code not in target_symbols:
            continue
        t1_compact = ""
        if detail_i is not None and detail_i < len(row):
            detail_parts = [x.strip() for x in str(row[detail_i] or "").split(",") if x.strip()]
            if len(detail_parts) >= 2 and detail_parts[0].upper() == code and detail_parts[1].isdigit():
                t1_compact = detail_parts[1]
        if not t1_compact:
            t1_compact = _tw_roc_date_compact(row[date_i])
        if not t1_compact or t1_compact < TWT49U_DETAIL_FIRST_T1:
            continue
        keys.append((code, t1_compact))
    return "used", keys


def _iter_event_list_docs(directory, glob_pattern):
    """Yields `(path, doc)` for the event-list files of one folder in sorted name order, holding one parsed file at a time; `doc` is `None` when the file cannot be read or parsed (the existing function skips such a file too). Raises `RuntimeError` above `MAX_EVENT_LIST_FILES_PER_FOLDER` files or for a file above `MAX_EVENT_LIST_FILE_BYTES`, so that an oversized file stops the run and is not skipped silently."""
    folder = Path(directory)
    if not folder.is_dir():
        return
    list_paths = sorted(folder.glob(glob_pattern))
    if len(list_paths) > MAX_EVENT_LIST_FILES_PER_FOLDER:
        raise RuntimeError(f"Event-list folder {folder.name} holds more than {MAX_EVENT_LIST_FILES_PER_FOLDER} files")
    for path in list_paths:
        if path.stat().st_size > MAX_EVENT_LIST_FILE_BYTES:
            raise RuntimeError(f"Event-list file {path.name} exceeds {MAX_EVENT_LIST_FILE_BYTES} bytes")
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            doc = None
        yield path, doc


def _iter_locked_test_tw_detail_items(paths, target_symbols):
    """Yields, in the order of the existing function (capital reductions first, then combined events), one item per event-list file (`{"item": "list_file", "list_kind", "status", "path"}`) and one item per de-duplicated detail event of a target symbol (`{"item": "event", "kind", "code", "date", "url", "dest"}`). The items hold identifiers and are for use inside this module only. Opens the market-wide event lists only; never opens a price file."""
    raw_stage3 = paths["raw_dir"] / "stage3_prices"
    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"

    seen_twtavu = set()
    for path, doc in _iter_event_list_docs(raw_stage3 / "twse_twtauu", "twtauu_*.json"):
        status, keys = extract_twtavu_detail_keys_from_twtauu_list(doc, target_symbols)
        yield {"item": "list_file", "list_kind": LIST_KIND_TWTAUU, "status": status, "path": path}
        for stock_code, file_date in keys:
            if (stock_code, file_date) in seen_twtavu:
                continue
            seen_twtavu.add((stock_code, file_date))
            yield {
                "item": "event",
                "kind": KIND_TWTAVU,
                "code": stock_code,
                "date": file_date,
                "url": build_twtavu_detail_url(stock_code, file_date),
                "dest": sealed_root / DETAIL_SUBDIR_BY_KIND[KIND_TWTAVU] / f"{stock_code}_{file_date}.json",
            }

    seen_twt49u = set()
    for path, doc in _iter_event_list_docs(raw_stage3 / "twse_twt49u", "twt49u_*.json"):
        status, keys = extract_twt49u_detail_keys_from_twt49u_list(doc, target_symbols)
        yield {"item": "list_file", "list_kind": LIST_KIND_TWT49U, "status": status, "path": path}
        for stock_code, t1_compact in keys:
            if (stock_code, t1_compact) in seen_twt49u:
                continue
            seen_twt49u.add((stock_code, t1_compact))
            yield {
                "item": "event",
                "kind": KIND_TWT49U,
                "code": stock_code,
                "date": t1_compact,
                "url": build_twt49u_detail_url(stock_code, t1_compact),
                "dest": sealed_root / DETAIL_SUBDIR_BY_KIND[KIND_TWT49U] / f"{stock_code}_{t1_compact}.json",
            }


def _is_retained_file(path):
    """True when `path` is a file with size > 0: such a file is never requested again and never overwritten."""
    return path.is_file() and path.stat().st_size > 0


def _new_list_file_counts():
    """Returns the zeroed counters of event-list files by list kind and status. Pure function."""
    return {f"{list_kind}_files_{status}": 0 for list_kind in (LIST_KIND_TWTAUU, LIST_KIND_TWT49U) for status in LIST_FILE_STATUSES}


def plan_locked_test_tw_corporate_action_detail_fetch(paths):
    """Counts, without any request and without writing anything, what a fetch would do: the target test-side Taiwan symbols, the `TWTAVUDetail` and `TWT49UDetail` events to request, how many of their files are on disk already and how many remain.

    Returns a dict of counts only (no symbol, no `entity_id`, no price). It may be called before the locked test set is opened: it reads the frozen entity master, the file NAMES of the sealed price folder and the market-wide event lists, and opens no price file. Raises `LockViolationError` when the symmetric lock check fails. Pure given file state.
    """
    targets, target_counts, _em_path = _resolve_locked_test_tw_targets(paths)
    target_symbols = frozenset(targets)
    plan = {"schema_version": PLAN_SCHEMA_VERSION}
    plan.update(target_counts)
    list_counts = _new_list_file_counts()
    per_kind = {kind: {"events": 0, "on_disk": 0} for kind in DETAIL_KINDS}
    for item in _iter_locked_test_tw_detail_items(paths, target_symbols):
        if item["item"] == "list_file":
            list_counts[f"{item['list_kind']}_files_{item['status']}"] += 1
            continue
        per_kind[item["kind"]]["events"] += 1
        if _is_retained_file(item["dest"]):
            per_kind[item["kind"]]["on_disk"] += 1
    plan.update(list_counts)
    for kind in DETAIL_KINDS:
        plan[f"{kind}_events"] = per_kind[kind]["events"]
        plan[f"{kind}_files_on_disk"] = per_kind[kind]["on_disk"]
        plan[f"{kind}_requests_remaining"] = per_kind[kind]["events"] - per_kind[kind]["on_disk"]
    plan["detail_events_total"] = sum(per_kind[kind]["events"] for kind in DETAIL_KINDS)
    plan["detail_files_on_disk_total"] = sum(per_kind[kind]["on_disk"] for kind in DETAIL_KINDS)
    plan["detail_requests_remaining_total"] = plan["detail_events_total"] - plan["detail_files_on_disk_total"]
    # Lower bound of the waiting time alone: one pause of the 2.0-second floor between consecutive requests; the time of the requests themselves is not included.
    plan["min_pacing_seconds_for_remaining_requests_at_2s_floor"] = max(0, plan["detail_requests_remaining_total"] - 1) * TWSE_MIN_PAUSE_SECONDS_FLOOR
    plan["requests_sent"] = 0
    assert_no_private_identifiers(plan)
    return plan


def read_fetch_budget_from_config(config):
    """Reads and validates the budget keys of `config`: `max_requests` (default 25, >= 0), `max_runtime_seconds` (default 2880, >= 1), `max_bytes` (default 20,000,000, > 0), `min_free_disk_gb` (default 2.0, >= 0). A key that is absent or `None` takes its default. Raises `ValueError` on an invalid value. Pure function."""
    def _pick(key, default):
        value = config.get(key)
        return default if value is None else value

    budget = {
        "max_requests": int(_pick("max_requests", DEFAULT_MAX_REQUESTS)),
        "max_runtime_seconds": int(_pick("max_runtime_seconds", DEFAULT_MAX_RUNTIME_SECONDS)),
        "max_bytes": int(_pick("max_bytes", STAGE3_MAX_BYTES)),
        "min_free_disk_gb": float(_pick("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB)),
    }
    if budget["max_requests"] < 0:
        raise ValueError("max_requests must be >= 0")
    if budget["max_runtime_seconds"] < 1:
        raise ValueError("max_runtime_seconds must be >= 1")
    if budget["max_bytes"] <= 0:
        raise ValueError("max_bytes must be > 0")
    if budget["min_free_disk_gb"] < 0.0:
        raise ValueError("min_free_disk_gb must be >= 0")
    return budget


def format_counts_as_label_value_lines(counts):
    """Formats a dict of counts as tab-separated `label<TAB>value` lines in the dict's order; a list becomes a comma-joined value (`none` when empty). Pure function."""
    lines = []
    for label, value in counts.items():
        if isinstance(value, (list, tuple)):
            value = ",".join(str(v) for v in value) or "none"
        lines.append(f"{label}\t{value}")
    return lines


def build_detail_download_index_row(*, kind, entity_id, event_date, url, redacted_url, http_status, kept_bytes, kept_sha256, relative_path, outcome_tag):
    """Builds the download-index row of one request, following the convention of the sealed locked-test bookkeeping (`stage4_locked_test_bookkeeping` rows): the note names the company by `entity_id` and not by symbol, `relative_path` is the kept file's path relative to the repository root and is empty when the response was discarded, and `bytes`/`sha256` describe the kept file only. Pure function."""
    note = f"Stage 6 sealed TWSE locked-test {ENDPOINT_NAME_BY_KIND[kind]} {entity_id} ({event_date}; post-opening corporate-action detail; no price endpoint)"
    return {
        "source_id": "twse_taiwan",
        "redacted_url": redacted_url or redact_url_secrets(url),
        "http_status": str(http_status),
        "bytes": str(kept_bytes),
        "sha256": kept_sha256,
        "relative_path": relative_path,
        "event_kind": DOWNLOAD_INDEX_EVENT_KIND,
        "replaces_sha256": "",
        "notes": f"{note}{outcome_tag}",
    }


def _fetch_and_validate_one_detail(url, dest, *, fetcher, fetch_pages_module, max_bytes, min_free_disk_gb):
    """Sends ONE request through `fetcher` into a temporary file beside `dest`, checks that the answer is HTTP 200 and JSON whose `stat` is a string, and only then moves it onto `dest` atomically. Any other answer is discarded. The temporary file is removed in every case.

    Returns a dict: `outcome` (`fetched`, `error`, `offline`, or `kept_existing` when `dest` appeared with size > 0 while the request ran, in which case the answer is discarded so that the existing file is not overwritten), `request_counted` (False only for `offline`, as in the existing function), `http_status`, `kept_bytes`, `kept_sha256`, `redacted_url`, `stat_ok`.
    """
    tmp = dest.parent / f".tmp_{dest.name}"
    try:
        guard_refusal = False
        try:
            res = fetcher(
                url,
                tmp,
                fetch_pages_module=fetch_pages_module,
                max_bytes=max_bytes,
                min_free_disk_gb=min_free_disk_gb,
                timeout_seconds=FETCH_TIMEOUT_SECONDS,
            ) or {}
        except FetchGuardError:
            # The free-disk floor was checked by the caller just before, so this is the byte cap (or another guard of the fetcher) on a request that went out.
            res = {}
            guard_refusal = True
        err_msg = str(res.get("error") or "")
        http_status = res.get("http_status", 0)
        result = {
            "outcome": "error",
            "request_counted": True,
            "http_status": http_status,
            "kept_bytes": 0,
            "kept_sha256": "",
            "redacted_url": str(res.get("redacted_url") or ""),
            "stat_ok": False,
            "guard_refusal": guard_refusal,
        }
        if not guard_refusal and http_status == 0 and ("Temporary failure in name resolution" in err_msg or "gaierror" in err_msg):
            result["outcome"] = "offline"
            result["request_counted"] = False
            return result
        valid_json = False
        stat_ok = False
        if not guard_refusal and http_status == 200 and tmp.is_file() and tmp.stat().st_size <= max_bytes:
            try:
                doc = json.loads(tmp.read_text(encoding="utf-8"))
                valid_json = isinstance(doc, dict) and isinstance(doc.get("stat"), str)
                stat_ok = valid_json and doc["stat"].strip().upper() == "OK"
            except (OSError, ValueError):
                valid_json = False
        if not valid_json or res.get("error"):
            return result
        if _is_retained_file(dest):
            result["outcome"] = "kept_existing"
            return result
        tmp.replace(dest)
        result["outcome"] = "fetched"
        result["kept_bytes"] = res.get("bytes", 0)
        result["kept_sha256"] = str(res.get("sha256") or "")
        result["stat_ok"] = stat_ok
        return result
    finally:
        tmp.unlink(missing_ok=True)


def _inspect_opening_gate(ledger_path):
    """Returns `(gate_label, authorized_locked_test_quadrants)` without raising: `authorized`, `blocked_until_LOCKED_TEST_OPENED_row` or `blocked_missing_opening_ledger`. Pure given file state."""
    try:
        authorized = list(inspect_authorized_open_quadrants(ledger_path)["authorized_locked_test"])
    except LockViolationError:
        return "blocked_missing_opening_ledger", []
    return ("authorized" if authorized else "blocked_until_LOCKED_TEST_OPENED_row"), authorized


def _inspect_source_permission(source_registry_path):
    """Returns `allowed`, `refused` or `registry_unreadable` for the source `twse_taiwan` without raising and without any request. Pure given file state."""
    try:
        registry = load_source_registry(source_registry_path)
    except RegistryError:
        return "registry_unreadable"
    return "refused" if check_data_fetch_allowed(registry.get("twse_taiwan"), will_write_raw_to_disk=True) else "allowed"


def run_fetch_locked_test_tw_corporate_action_details(paths, config, argv, *, fetch_fn=None, sleep_fn=None, monotonic_fn=None):
    """Fetches the missing TWSE `TWTAVUDetail` and `TWT49UDetail` files of the target test-side Taiwan symbols into the two sealed detail folders and returns a dict of counts (no symbol, no `entity_id`, no price).

    `paths` is the dict of `core.paths.build_project_paths`. `config` keys honoured: `dry_run`, `max_requests` (default 25: the caller must raise it for a full fetch), `max_runtime_seconds`, `max_bytes`, `min_free_disk_gb`, `seed` (copied into the run record only). `fetch_fn`, `sleep_fn` and `monotonic_fn` exist so that tests can inject fakes; their defaults are `core.fetch_guard.fetch_url_bounded`, `time.sleep` and `time.monotonic`.

    Dry run (`config["dry_run"]`): prints the plan as tab-separated label/value lines, sends nothing, writes nothing, and does not require the opening (it shows the state of the opening gate and of the source permission instead).

    Real run: prints nothing (the returned dict is the result; `format_counts_as_label_value_lines` formats it for a caller that wants to print it). Order of the gates, all before any request: (1) `opening_ledger.tsv` must authorize at least one locked-test quadrant by a `LOCKED_TEST_OPENED_*` row, (2) the symmetric lock check, (3) the source registry must permit `twse_taiwan`. Each failed gate raises `LockViolationError`. Then, per event without a retained file: a pause of at least 2.0 seconds since the previous request, one bounded request, validation, atomic move, and one download-index row. The run stops requesting (and goes on counting what remains) when `max_requests` or `max_runtime_seconds` is reached, when the free-disk floor refuses, or at an offline (DNS) failure. It writes `stage6_tw_locked_detail_fetch_run_record.json` at its end.

    Keys of the returned dict of a real run: `requests_sent`, `fetched`, `retained`, `errors` (answers discarded as failed or invalid), `remaining` (events with no file after the run: `errors` plus events not requested), the same per kind, `offline_dns_failure`, `stop_reason` (empty when every event was handled), `refusal_reason` (text of a guard that stopped the run, else empty), and the plan's counts of target symbols and event-list files.
    """
    dry_run = bool(config.get("dry_run", False))
    budget = read_fetch_budget_from_config(config)
    locks_dir = paths["processed_dir"] / "locks"
    ledger_path = locks_dir / "opening_ledger.tsv"

    if dry_run:
        plan = plan_locked_test_tw_corporate_action_detail_fetch(paths)
        gate_label, authorized = _inspect_opening_gate(ledger_path)
        out = {"segment_mode": "locked-test-tw-corporate-action-detail-fetch-dry-run", "dry_run": True}
        out.update(plan)
        out["opening_gate"] = gate_label
        out["authorized_locked_test_quadrants"] = authorized
        out["twse_source_permission"] = _inspect_source_permission(paths["source_registry"])
        out["max_requests"] = budget["max_requests"]
        out["max_runtime_seconds"] = budget["max_runtime_seconds"]
        out["requests_within_max_requests_cap"] = min(plan["detail_requests_remaining_total"], budget["max_requests"])
        out["requests_remaining_beyond_max_requests_cap"] = max(0, plan["detail_requests_remaining_total"] - budget["max_requests"])
        out["requests_sent"] = 0
        assert_no_private_identifiers(out)
        for line in format_counts_as_label_value_lines(out):
            print(line)
        return out

    # Gate 1: the opening. `inspect_authorized_open_quadrants` itself raises LockViolationError when the ledger is missing.
    ledger = inspect_authorized_open_quadrants(ledger_path)
    if not ledger["authorized_locked_test"]:
        raise LockViolationError(
            "Refused locked-test TWSE detail fetch: zero locked-test quadrants authorized by LOCKED_TEST_OPENED_* in opening_ledger.tsv; zero requests sent"
        )
    # Gate 2: the symmetric lock check (sealed folder audit and target symbols against the non-locked side).
    targets, target_counts, em_path = _resolve_locked_test_tw_targets(paths)
    target_symbols = frozenset(targets)
    # Gate 3: the source permission, as the existing function checks it.
    registry = load_source_registry(paths["source_registry"])
    reasons = check_data_fetch_allowed(registry.get("twse_taiwan"), will_write_raw_to_disk=True)
    if reasons:
        raise LockViolationError(f"Refused TWSE fetch: {'; '.join(reasons)}")

    fp_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    tw_pause = max(TWSE_MIN_PAUSE_SECONDS_FLOOR, float(registry["twse_taiwan"].get("min_pause_seconds") or TWSE_MIN_PAUSE_SECONDS_FLOOR))
    fetcher = fetch_fn or fetch_url_bounded
    sleeper = sleep_fn or time.sleep
    clock = monotonic_fn or time.monotonic

    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"
    for kind in DETAIL_KINDS:
        (sealed_root / DETAIL_SUBDIR_BY_KIND[kind]).mkdir(parents=True, exist_ok=True)

    stats = {
        "schema_version": SUMMARY_SCHEMA_VERSION,
        "status": "",
        "dry_run": False,
        "authorized_locked_test_quadrants": list(ledger["authorized_locked_test"]),
    }
    stats.update(target_counts)
    list_counts = _new_list_file_counts()
    per_kind = {kind: {"events": 0, "retained": 0, "fetched": 0, "errors": 0, "remaining": 0} for kind in DETAIL_KINDS}
    requests_sent = 0
    fetched_kept_with_stat_not_ok = 0
    offline_dns_failure = False
    stop_reason = ""
    refusal_reason = ""
    last_request_ts = None
    run_start_ts = clock()
    list_file_paths = []

    for item in _iter_locked_test_tw_detail_items(paths, target_symbols):
        if item["item"] == "list_file":
            list_counts[f"{item['list_kind']}_files_{item['status']}"] += 1
            list_file_paths.append(item["path"])
            continue
        kind = item["kind"]
        dest = item["dest"]
        per_kind[kind]["events"] += 1
        if _is_retained_file(dest):
            per_kind[kind]["retained"] += 1
            continue
        if stop_reason:
            per_kind[kind]["remaining"] += 1
            continue
        if requests_sent >= budget["max_requests"]:
            stop_reason = "max_requests_reached"
            per_kind[kind]["remaining"] += 1
            continue
        now_ts = clock()
        wait_s = compute_wait_seconds_reusing_fetch_pages(fp_mod, now_ts, last_request_ts, tw_pause)
        if (now_ts - run_start_ts) + wait_s >= budget["max_runtime_seconds"]:
            stop_reason = "max_runtime_seconds_reached"
            per_kind[kind]["remaining"] += 1
            continue
        try:
            check_free_disk_gb(dest.parent, min_free_disk_gb=budget["min_free_disk_gb"])
        except FetchGuardError as exc:
            stop_reason = "free_disk_floor_refusal"
            refusal_reason = str(exc)
            per_kind[kind]["remaining"] += 1
            continue
        assert_allowed_twse_detail_url(item["url"])
        if wait_s > 0.0:
            sleeper(wait_s)
        result = _fetch_and_validate_one_detail(
            item["url"],
            dest,
            fetcher=fetcher,
            fetch_pages_module=fp_mod,
            max_bytes=budget["max_bytes"],
            min_free_disk_gb=budget["min_free_disk_gb"],
        )
        if result["outcome"] == "offline":
            offline_dns_failure = True
            stop_reason = "offline_dns_failure"
            per_kind[kind]["remaining"] += 1
            continue
        last_request_ts = clock()
        requests_sent += 1
        if result["outcome"] == "fetched":
            per_kind[kind]["fetched"] += 1
            if not result["stat_ok"]:
                fetched_kept_with_stat_not_ok += 1
            relative_path = str(dest.relative_to(paths["repo_root"]))
            outcome_tag = ""
        elif result["outcome"] == "kept_existing":
            per_kind[kind]["retained"] += 1
            relative_path = ""
            outcome_tag = " [RESPONSE_DISCARDED_EXISTING_FILE_KEPT]"
        else:
            per_kind[kind]["errors"] += 1
            per_kind[kind]["remaining"] += 1
            relative_path = ""
            outcome_tag = " [INVALID_OR_ERROR_DISCARDED]" + (" [FETCH_GUARD_REFUSAL]" if result["guard_refusal"] else "")
        append_download_index_row(
            paths["download_index"],
            build_detail_download_index_row(
                kind=kind,
                entity_id=targets[item["code"]],
                event_date=item["date"],
                url=item["url"],
                redacted_url=result["redacted_url"],
                http_status=result["http_status"],
                kept_bytes=result["kept_bytes"],
                kept_sha256=result["kept_sha256"],
                relative_path=relative_path,
                outcome_tag=outcome_tag,
            ),
        )

    stats.update(list_counts)
    for kind in DETAIL_KINDS:
        for counter in ("events", "retained", "fetched", "errors", "remaining"):
            stats[f"{kind}_{counter}"] = per_kind[kind][counter]
    stats["detail_events_total"] = sum(per_kind[kind]["events"] for kind in DETAIL_KINDS)
    stats["requests_sent"] = requests_sent
    stats["fetched"] = sum(per_kind[kind]["fetched"] for kind in DETAIL_KINDS)
    stats["retained"] = sum(per_kind[kind]["retained"] for kind in DETAIL_KINDS)
    stats["errors"] = sum(per_kind[kind]["errors"] for kind in DETAIL_KINDS)
    stats["remaining"] = sum(per_kind[kind]["remaining"] for kind in DETAIL_KINDS)
    stats["fetched_kept_with_stat_not_ok"] = fetched_kept_with_stat_not_ok
    stats["max_requests"] = budget["max_requests"]
    stats["max_runtime_seconds"] = budget["max_runtime_seconds"]
    stats["min_pause_seconds_between_requests"] = tw_pause
    stats["offline_dns_failure"] = offline_dns_failure
    stats["stop_reason"] = stop_reason
    stats["refusal_reason"] = refusal_reason
    # Every request passed `assert_allowed_twse_detail_url` directly before it was sent, so no request went to another host or endpoint.
    stats["requests_to_other_hosts_or_endpoints"] = 0
    stats["status"] = "complete" if stats["remaining"] == 0 else ("stopped_with_events_remaining" if stop_reason else "finished_with_errors_remaining")
    assert_no_private_identifiers(stats)
    if HOME_LEAK_RE.search(json.dumps(stats, sort_keys=True)):
        raise RuntimeError("Privacy violation: /home/ path detected in locked-test TWSE detail fetch summary")

    # The run record lists no output file: the names of the detail files hold symbols, and each kept file already has its path and SHA-256 in its download-index row.
    record = build_run_record_dict(
        segment=RUN_RECORD_SEGMENT,
        argv=argv,
        seed_text=str(config.get("seed", "20261211")),
        repo_root=paths["repo_root"],
        input_paths=(em_path, ledger_path, paths["source_registry"], *list_file_paths),
        output_paths=(),
        summary=stats,
    )
    write_run_record(paths["run_records_dir"] / RUN_RECORD_FILE_NAME, record)
    return stats

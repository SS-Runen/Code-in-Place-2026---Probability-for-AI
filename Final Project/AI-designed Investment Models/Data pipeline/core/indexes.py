"""Bounded readers and append-only writers for Download index.tsv (with mandatory URL key redaction) and Dataset index.tsv.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 12, 13.1, 13.2, and 13.3.
"""
import csv
import datetime
import re
import urllib.parse
from pathlib import Path

CLOCK_FORMAT = "%Y-%m-%d %H:%M:%S %z"
MAX_INDEX_BYTES = 50_000_000
MAX_INDEX_LINE_CHARS = 100_000

DOWNLOAD_INDEX_COLUMNS = (
    "source_id",
    "redacted_url",
    "requested_at",
    "http_status",
    "bytes",
    "sha256",
    "relative_path",
    "event_kind",
    "replaces_sha256",
    "notes",
)

DATASET_INDEX_COLUMNS = (
    "dataset_id",
    "stage",
    "relative_path",
    "row_count",
    "sha256",
    "created_at",
    "fetch_date",
    "keeping_class",
    "notes",
)

SENSITIVE_QUERY_KEYS = frozenset({
    "apikey",
    "api_key",
    "key",
    "token",
    "access_token",
    "auth_token",
    "secret",
    "api_secret",
    "password",
    "client_secret",
    "userid",
    "registrationkey",
})

UNREDACTED_KEY_PATTERN = re.compile(
    r"(?i)([?&](?:apikey|api_key|key|token|access_token|auth_token|secret|api_secret|password|client_secret|userid|registrationkey)=)(?!REDACTED(?:&|$))([^&]+)"
)


class ProvenanceSecurityError(ValueError):
    """Raised when an unredacted API key or secret is detected in a URL intended for recording."""


def redact_url_secrets(url):
    """Returns `url` with any sensitive query parameter values replaced by `REDACTED`. Pure function."""
    if not isinstance(url, str) or not url:
        return ""
    parsed = urllib.parse.urlsplit(url)
    if not parsed.query:
        return url
    pairs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    redacted_pairs = []
    for k, v in pairs:
        if k.lower() in SENSITIVE_QUERY_KEYS and v != "":
            redacted_pairs.append((k, "REDACTED"))
        else:
            redacted_pairs.append((k, v))
    new_query = urllib.parse.urlencode(redacted_pairs, safe="")
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, parsed.fragment))


def assert_url_has_no_unredacted_secret(url, secret_values=()):
    """Raises ProvenanceSecurityError if `url` contains any unredacted sensitive query parameter or any literal secret value. Pure function."""
    if not isinstance(url, str):
        raise ProvenanceSecurityError("URL must be a string")
    if UNREDACTED_KEY_PATTERN.search(url):
        raise ProvenanceSecurityError("Refused: URL contains an unredacted sensitive query parameter (use redact_url_secrets first)")
    for secret in secret_values:
        if isinstance(secret, str) and len(secret) >= 4 and secret in url:
            raise ProvenanceSecurityError("Refused: URL contains a literal secret value")


def _clean_cell(value):
    """Normalizes whitespace in a TSV cell so it stays on one line without tabs. Pure function."""
    return " ".join(str(value if value is not None else "").split())


def format_tsv_row(columns, values):
    """Formats one TSV line for `columns` from dict `values`. Pure function."""
    return "\t".join(_clean_cell(values.get(col, "")) for col in columns) + "\n"


def ensure_index_header(path, columns):
    """Creates an empty TSV index file with header `columns` if it does not exist; never overwrites an existing file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        with open(target, "x", encoding="utf-8", newline="") as handle:
            handle.write("\t".join(columns) + "\n")
        return True
    return False


def append_download_index_row(index_path, row, secret_values=()):
    """Validates URL redaction and appends one row to Download index.tsv (never modifies existing rows)."""
    url = row.get("redacted_url", "")
    assert_url_has_no_unredacted_secret(url, secret_values=secret_values)
    ensure_index_header(index_path, DOWNLOAD_INDEX_COLUMNS)
    row_copy = dict(row)
    if not row_copy.get("requested_at"):
        row_copy["requested_at"] = datetime.datetime.now().astimezone().strftime(CLOCK_FORMAT)
    line = format_tsv_row(DOWNLOAD_INDEX_COLUMNS, row_copy)
    with open(index_path, "a", encoding="utf-8", newline="") as handle:
        handle.write(line)
    return line


def append_dataset_index_row(index_path, row):
    """Appends one row to Dataset index.tsv (never modifies existing rows)."""
    ensure_index_header(index_path, DATASET_INDEX_COLUMNS)
    row_copy = dict(row)
    if not row_copy.get("created_at"):
        row_copy["created_at"] = datetime.datetime.now().astimezone().strftime(CLOCK_FORMAT)
    line = format_tsv_row(DATASET_INDEX_COLUMNS, row_copy)
    with open(index_path, "a", encoding="utf-8", newline="") as handle:
        handle.write(line)
    return line


def _normalize_utc_datetime(value):
    """Normalizes a naive or timezone-aware datetime to UTC (defaults to current UTC time). Pure function."""
    if value is None:
        return datetime.datetime.now(datetime.timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=datetime.timezone.utc)
    return value.astimezone(datetime.timezone.utc)


def _parse_index_timestamp_utc(raw_ts):
    """Parses a Download index.tsv `requested_at` timestamp into `(dt_utc_or_None, utc_YYYY_MM_DD)`. Pure function."""
    ts = str(raw_ts or "").strip()
    if not ts:
        return None, ""
    try:
        dt_utc = datetime.datetime.strptime(ts, CLOCK_FORMAT).astimezone(datetime.timezone.utc)
        return dt_utc, dt_utc.strftime("%Y-%m-%d")
    except ValueError:
        pass
    if len(ts) >= 19:
        try:
            dt_utc = datetime.datetime.strptime(ts[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
            return dt_utc, dt_utc.strftime("%Y-%m-%d")
        except ValueError:
            pass
    if len(ts) >= 10:
        try:
            datetime.date.fromisoformat(ts[:10])
            return None, ts[:10]
        except ValueError:
            pass
    return None, ""


def count_requests_in_utc_day_or_rolling_window(
    index_path,
    source_id,
    *,
    now_utc=None,
    window_hours=24.0,
    url_substring="",
):
    """Streams Download index.tsv in bounded memory and returns max(UTC calendar-day count, rolling window_hours count) so timezone offsets cannot bypass daily caps. Pure given index state and now_utc."""
    path = Path(index_path)
    if not path.is_file():
        return 0
    if path.stat().st_size > MAX_INDEX_BYTES:
        raise ValueError(f"Download index exceeds {MAX_INDEX_BYTES} bytes")
    now_dt = _normalize_utc_datetime(now_utc)
    now_utc_date = now_dt.strftime("%Y-%m-%d")
    window_sec = float(window_hours) * 3600.0
    substr = str(url_substring or "")
    utc_day_count = 0
    rolling_count = 0
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            if (row.get("source_id") or "").strip() != source_id:
                continue
            event_kind = (row.get("event_kind") or "").strip()
            if event_kind == "deleted_after_processing":
                continue
            if substr and substr not in str(row.get("redacted_url") or ""):
                continue
            dt_utc, utc_date = _parse_index_timestamp_utc(row.get("requested_at"))
            if utc_date == now_utc_date:
                utc_day_count += 1
            if window_sec > 0.0 and dt_utc is not None:
                age_sec = (now_dt - dt_utc).total_seconds()
                if 0.0 <= age_sec < window_sec:
                    rolling_count += 1
    return max(utc_day_count, rolling_count)


def count_daily_requests_in_index(index_path, source_id, utc_or_local_date_prefix):
    """Streams Download index.tsv line-by-line (bounded memory) and counts requests matching `source_id` whose `requested_at` starts with `utc_or_local_date_prefix` (e.g., '2026-12-11')."""
    path = Path(index_path)
    if not path.is_file():
        return 0
    if path.stat().st_size > MAX_INDEX_BYTES:
        raise ValueError(f"Download index exceeds {MAX_INDEX_BYTES} bytes")
    count = 0
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            if (row.get("source_id") or "").strip() != source_id:
                continue
            event_kind = (row.get("event_kind") or "").strip()
            if event_kind == "deleted_after_processing":
                continue
            if (row.get("requested_at") or "").strip().startswith(utc_or_local_date_prefix):
                count += 1
    return count

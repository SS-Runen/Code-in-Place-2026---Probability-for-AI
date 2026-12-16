"""Bounded readers and append-only writers for Download index.tsv (with mandatory URL key redaction) and Dataset index.tsv.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 12, 13.1, 13.2, and 13.3.
"""
import csv
import datetime
import re
import urllib.parse
from pathlib import Path

CLOCK_FORMAT = "%Y-%m-%d %H:%M:%S %z"
UTC_ISO_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
ALPHA_VANTAGE_ROLLING_WINDOW_HOURS = 24.0
ALPHA_VANTAGE_UNLOCK_BUFFER_SECONDS = 30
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


def count_requests_in_utc_day(
    index_path,
    source_id,
    *,
    now_utc=None,
    url_substring="",
):
    """Streams Download index.tsv in bounded memory and counts requests for `source_id` on the current UTC calendar date (no rolling 24h window). Pure given index state and now_utc."""
    path = Path(index_path)
    if not path.is_file():
        return 0
    if path.stat().st_size > MAX_INDEX_BYTES:
        raise ValueError(f"Download index exceeds {MAX_INDEX_BYTES} bytes")
    now_dt = _normalize_utc_datetime(now_utc)
    now_utc_date = now_dt.strftime("%Y-%m-%d")
    substr = str(url_substring or "")
    utc_day_count = 0
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            if (row.get("source_id") or "").strip() != source_id:
                continue
            event_kind = (row.get("event_kind") or "").strip()
            if event_kind.startswith("deleted_"):
                continue
            if substr and substr not in str(row.get("redacted_url") or ""):
                continue
            _, utc_date = _parse_index_timestamp_utc(row.get("requested_at"))
            if utc_date == now_utc_date:
                utc_day_count += 1
    return utc_day_count


def _format_utc_iso_or_empty(dt_obj):
    """Formats a UTC datetime as ISO `YYYY-MM-DDTHH:MM:SSZ` (or '' when None). Pure function."""
    if dt_obj is None:
        return ""
    return _normalize_utc_datetime(dt_obj).strftime(UTC_ISO_FORMAT)


def _is_quota_notice_index_row(row):
    """Classifies whether a Download index.tsv row records a quota exhaustion / rate-limit response. Pure function."""
    status_txt = str(row.get("http_status") or "").strip()
    notes_txt = str(row.get("notes") or "")
    notes_lower = notes_txt.lower()
    return (
        "[QUOTA_NOTICE_DISCARDED]" in notes_txt
        or status_txt == "429"
        or "allowance" in notes_lower
        or "rate limit" in notes_lower
    )


def _compute_unlock_utc_for_needed(
    *,
    needed_calls,
    now_dt,
    safe_cap,
    window_sec,
    safety_buffer_seconds,
    utc_day_total_count,
    rolling_ts_utc,
    rolling_24h_total_count,
    server_quota_cooldown_active,
    last_notice_dt,
    effective_remaining,
):
    """Computes earliest UTC datetime string when `needed_calls` will safely fit inside local UTC-day, rolling window, and server-notice bounds. Pure function."""
    if effective_remaining >= needed_calls:
        return ""
    candidates = []
    if window_sec > 0.0 and rolling_24h_total_count + needed_calls > safe_cap and rolling_ts_utc:
        k_expire = rolling_24h_total_count + needed_calls - safe_cap
        idx = min(len(rolling_ts_utc) - 1, max(0, k_expire - 1))
        candidates.append(rolling_ts_utc[idx] + datetime.timedelta(seconds=window_sec + safety_buffer_seconds))
    if server_quota_cooldown_active and last_notice_dt is not None:
        prior_to_notice = [t for t in rolling_ts_utc if t < last_notice_dt]
        base_dt = prior_to_notice[0] if prior_to_notice else last_notice_dt
        wait_base_sec = window_sec if window_sec > 0.0 else 86400.0
        candidates.append(base_dt + datetime.timedelta(seconds=wait_base_sec + safety_buffer_seconds))
    if utc_day_total_count + needed_calls > safe_cap:
        next_utc_midnight = (now_dt + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        candidates.append(next_utc_midnight + datetime.timedelta(seconds=safety_buffer_seconds))
    if not candidates:
        return ""
    return _format_utc_iso_or_empty(max(candidates))


def inspect_source_quota_window(
    index_path,
    source_id,
    *,
    safe_cap=24,
    window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
    safety_buffer_seconds=ALPHA_VANTAGE_UNLOCK_BUFFER_SECONDS,
    url_substring="",
    now_utc=None,
):
    """Streams Download index.tsv in bounded memory to compute exact zero-HTTP quota window state, server-notice cooldown, and UTC unlock timestamps. Pure given index state and now_utc."""
    now_dt = _normalize_utc_datetime(now_utc)
    now_utc_date = now_dt.strftime("%Y-%m-%d")
    cap_i = int(safe_cap)
    win_h = float(window_hours)
    buf_s = int(safety_buffer_seconds)
    window_sec = win_h * 3600.0
    substr = str(url_substring or "")

    utc_day_total_count = 0
    utc_day_accepted_count = 0
    rolling_events = []
    prior_utc_ts = []
    recently_expired_ts = []

    path = Path(index_path)
    if path.is_file():
        if path.stat().st_size > MAX_INDEX_BYTES:
            raise ValueError(f"Download index exceeds {MAX_INDEX_BYTES} bytes")
        with open(path, "r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            for row in reader:
                if (row.get("source_id") or "").strip() != source_id:
                    continue
                event_kind = (row.get("event_kind") or "").strip()
                if event_kind.startswith("deleted_"):
                    continue
                if substr and substr not in str(row.get("redacted_url") or ""):
                    continue
                is_notice = _is_quota_notice_index_row(row)
                try:
                    n_bytes = int(str(row.get("bytes") or "0").strip())
                except ValueError:
                    n_bytes = 0
                is_accepted = (str(row.get("http_status") or "").strip() == "200") and (n_bytes > 0) and (not is_notice)
                dt_utc, utc_date = _parse_index_timestamp_utc(row.get("requested_at"))
                if utc_date == now_utc_date:
                    utc_day_total_count += 1
                    if is_accepted:
                        utc_day_accepted_count += 1
                if dt_utc is not None and window_sec > 0.0:
                    age_sec = (now_dt - dt_utc).total_seconds()
                    if 0.0 <= age_sec < window_sec:
                        rolling_events.append((dt_utc, utc_date, is_accepted, is_notice))
                        if utc_date < now_utc_date:
                            prior_utc_ts.append(dt_utc)
                    elif window_sec <= age_sec < 2.0 * window_sec:
                        recently_expired_ts.append(dt_utc)

    rolling_events.sort(key=lambda item: item[0])
    rolling_ts_utc = [item[0] for item in rolling_events]
    rolling_24h_total_count = len(rolling_events)
    rolling_24h_accepted_count = sum(1 for item in rolling_events if item[2])
    rolling_notice_ts = [item[0] for item in rolling_events if item[3]]
    rolling_24h_quota_notices = len(rolling_notice_ts)
    last_notice_dt = rolling_notice_ts[-1] if rolling_notice_ts else None

    calls_expired_since_last_notice = 0
    if last_notice_dt is not None and window_sec > 0.0:
        calls_expired_since_last_notice = sum(
            1 for t in recently_expired_ts if 0.0 <= (last_notice_dt - t).total_seconds() < window_sec
        )
    server_quota_cooldown_active = (last_notice_dt is not None) and (calls_expired_since_last_notice == 0)

    effective_used = max(utc_day_total_count, rolling_24h_total_count) if window_sec > 0.0 else utc_day_total_count
    effective_remaining = 0 if server_quota_cooldown_active else max(0, cap_i - effective_used)

    next_1_call_unlock_utc = _compute_unlock_utc_for_needed(
        needed_calls=1,
        now_dt=now_dt,
        safe_cap=cap_i,
        window_sec=window_sec,
        safety_buffer_seconds=buf_s,
        utc_day_total_count=utc_day_total_count,
        rolling_ts_utc=rolling_ts_utc,
        rolling_24h_total_count=rolling_24h_total_count,
        server_quota_cooldown_active=server_quota_cooldown_active,
        last_notice_dt=last_notice_dt,
        effective_remaining=effective_remaining,
    )
    next_2_calls_unlock_utc = _compute_unlock_utc_for_needed(
        needed_calls=2,
        now_dt=now_dt,
        safe_cap=cap_i,
        window_sec=window_sec,
        safety_buffer_seconds=buf_s,
        utc_day_total_count=utc_day_total_count,
        rolling_ts_utc=rolling_ts_utc,
        rolling_24h_total_count=rolling_24h_total_count,
        server_quota_cooldown_active=server_quota_cooldown_active,
        last_notice_dt=last_notice_dt,
        effective_remaining=effective_remaining,
    )

    prior_utc_burst_unlock_utc = ""
    if window_sec > 0.0 and prior_utc_ts:
        prior_utc_burst_unlock_utc = _format_utc_iso_or_empty(
            max(prior_utc_ts) + datetime.timedelta(seconds=window_sec + buf_s)
        )
    remaining_after_prior_burst = max(0, cap_i - utc_day_total_count)

    full_window_unlock_utc = ""
    if window_sec > 0.0 and rolling_ts_utc:
        full_window_unlock_utc = _format_utc_iso_or_empty(
            max(rolling_ts_utc) + datetime.timedelta(seconds=window_sec + buf_s)
        )
    elif utc_day_total_count > 0:
        next_utc_midnight = (now_dt + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        full_window_unlock_utc = _format_utc_iso_or_empty(next_utc_midnight + datetime.timedelta(seconds=buf_s))

    if effective_remaining >= 2:
        window_status = "ready"
    elif effective_remaining == 1:
        window_status = "partial_single_call_only"
    elif utc_day_total_count >= cap_i and rolling_24h_total_count >= cap_i:
        window_status = "blocked_utc_and_rolling_24h"
    elif rolling_24h_total_count >= cap_i:
        window_status = "blocked_rolling_24h"
    elif utc_day_total_count >= cap_i:
        window_status = "blocked_utc_day_cap"
    elif server_quota_cooldown_active:
        window_status = "blocked_server_quota_notice"
    else:
        window_status = "blocked_quota"

    return {
        "source_id": source_id,
        "checked_at_utc": _format_utc_iso_or_empty(now_dt),
        "safe_cap": cap_i,
        "window_hours": win_h,
        "safety_buffer_seconds": buf_s,
        "url_substring": substr,
        "utc_day_total_count": utc_day_total_count,
        "utc_day_accepted_count": utc_day_accepted_count,
        "rolling_24h_total_count": rolling_24h_total_count,
        "rolling_24h_accepted_count": rolling_24h_accepted_count,
        "rolling_24h_quota_notices": rolling_24h_quota_notices,
        "last_quota_notice_utc": _format_utc_iso_or_empty(last_notice_dt),
        "calls_expired_since_last_notice": calls_expired_since_last_notice,
        "server_quota_cooldown_active": server_quota_cooldown_active,
        "effective_used": effective_used,
        "effective_remaining": effective_remaining,
        "next_1_call_unlock_utc": next_1_call_unlock_utc,
        "next_2_calls_unlock_utc": next_2_calls_unlock_utc,
        "prior_utc_burst_unlock_utc": prior_utc_burst_unlock_utc,
        "remaining_after_prior_burst": remaining_after_prior_burst,
        "full_window_unlock_utc": full_window_unlock_utc,
        "window_status": window_status,
    }


def count_requests_in_utc_day_or_rolling_window(
    index_path,
    source_id,
    *,
    now_utc=None,
    window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
    url_substring="",
    safe_cap=24,
):
    """Returns effective request count = max(UTC-day, rolling window_hours) in Download index.tsv without sending HTTP calls. Pure given index state and now_utc."""
    return int(
        inspect_source_quota_window(
            index_path,
            source_id,
            safe_cap=safe_cap,
            window_hours=window_hours,
            url_substring=url_substring,
            now_utc=now_utc,
        )["effective_used"]
    )


def format_quota_window_refusal_message(quota_info, *, needed_calls=1, context=""):
    """Formats a concise, secret-free diagnostic refusal string citing window status, counts, unlock UTC times, and zero HTTP calls wasted. Pure function."""
    need = int(needed_calls)
    next_unlock = quota_info.get("next_2_calls_unlock_utc") if need >= 2 else quota_info.get("next_1_call_unlock_utc")
    if not next_unlock:
        next_unlock = quota_info.get("full_window_unlock_utc") or "unknown"
    ctx_prefix = f"[{context}] " if context else ""
    parts = [
        f"{ctx_prefix}{quota_info.get('source_id', 'source')} window_status={quota_info.get('window_status', 'blocked')}",
        f"effective_used={quota_info.get('effective_used', 0)}/{quota_info.get('safe_cap', 0)}",
        f"utc_day={quota_info.get('utc_day_total_count', 0)}",
        (
            f"rolling_24h={quota_info.get('rolling_24h_total_count', 0)}"
            f"(accepted={quota_info.get('rolling_24h_accepted_count', 0)},"
            f"notices={quota_info.get('rolling_24h_quota_notices', 0)})"
        ),
        f"remaining={quota_info.get('effective_remaining', 0)}",
        f"needed={need}",
        f"next_unlock_utc={next_unlock}",
    ]
    prior_unlock = quota_info.get("prior_utc_burst_unlock_utc")
    if prior_unlock:
        parts.append(
            f"prior_utc_burst_unlock_utc={prior_unlock}(remaining_after_prior_burst={quota_info.get('remaining_after_prior_burst', 0)})"
        )
    full_unlock = quota_info.get("full_window_unlock_utc")
    if full_unlock:
        parts.append(f"full_window_unlock_utc={full_unlock}")
    parts.append("0 HTTP calls sent (local Download index.tsv pre-flight guard; no status-check call wasted)")
    return "; ".join(parts)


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
            if event_kind.startswith("deleted_"):
                continue
            if (row.get("requested_at") or "").strip().startswith(utc_or_local_date_prefix):
                count += 1
    return count

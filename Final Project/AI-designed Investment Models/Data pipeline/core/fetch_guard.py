"""Bounded chunked and paced HTTP fetch helper reusing Data Downloads/Download tools/fetch_pages.py pacing and redirect primitives, with runtime-only Secrets/ loading and SEC-host-only User-Agent guard.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 13.3 and 13.4.
"""
import hashlib
import importlib.util
import json
import shutil
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .indexes import assert_url_has_no_unredacted_secret, redact_url_secrets
from .paths import is_path_within

DEFAULT_MAX_BYTES_PER_RESPONSE = 40_000_000
DEFAULT_MIN_FREE_DISK_GB = 2.0
DEFAULT_TIMEOUT_SECONDS = 60
CHUNK_SIZE_BYTES = 65_536
PLAIN_USER_AGENT = "research-reader/1.0"
SEC_ALLOWED_HOST_SUFFIXES = ("sec.gov",)


class FetchGuardError(RuntimeError):
    """Raised when a fetch violates operational, security, byte-cap, disk-cap, or allowance guards."""


def load_fetch_pages_module(fetch_pages_path):
    """Dynamically loads the existing reusable Data Downloads/Download tools/fetch_pages.py module."""
    path = Path(fetch_pages_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Reusable fetch_pages.py not found at {path}")
    spec = importlib.util.spec_from_file_location("project_fetch_pages", str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def is_sec_host(url):
    """Returns True iff the URL's hostname is sec.gov or a subdomain of sec.gov. Pure function."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower().rstrip(".")
    return any(host == suffix or host.endswith("." + suffix) for suffix in SEC_ALLOWED_HOST_SUFFIXES)


def _normalize_secret_stem(name):
    """Normalizes a secret filename stem to lowercase alphanumeric tokens for in-memory matching only. Pure function."""
    stem = str(name)
    for ext in (".txt", ".key", ".secret"):
        if stem.lower().endswith(ext):
            stem = stem[: -len(ext)]
            break
    return "".join(ch for ch in stem.lower() if ch.isalnum())


def read_secret_at_runtime(secrets_dir, secret_file_name):
    """Reads one single-line secret strictly inside `secrets_dir` at request time (exact name first, then normalized stem/provider match in memory). Never logs or prints filenames or values."""
    if not secret_file_name or "/" in secret_file_name or "\\" in secret_file_name or secret_file_name in (".", ".."):
        raise FetchGuardError(f"Invalid secret_file_name: {secret_file_name!r}")
    sdir = Path(secrets_dir)
    target = sdir / secret_file_name
    if not is_path_within(target, sdir):
        raise FetchGuardError("Refused: secret path escapes Secrets/ directory")
    if not target.is_file() and sdir.is_dir():
        want = _normalize_secret_stem(secret_file_name)
        matches = []
        for child in sorted(sdir.iterdir(), key=lambda p: p.name):
            if not child.is_file() or not is_path_within(child, sdir):
                continue
            cand = _normalize_secret_stem(child.name)
            if cand == want or (want.endswith("apikey") and cand == want[:-6]):
                matches.append(child)
        if len(matches) == 1:
            target = matches[0]
    if not target.is_file():
        raise FileNotFoundError(f"Required secret file not found inside Secrets/: {secret_file_name}")
    value = target.read_text(encoding="utf-8").strip()
    if not value:
        raise FetchGuardError(f"Secret file is empty: {secret_file_name}")
    return value


def build_request_headers(url, *, sec_user_agent=None, api_key_header=None, extra_headers=None):
    """Builds safe HTTP headers, enforcing that `sec_user_agent` is sent to SEC hosts ONLY. Pure function."""
    headers = {"Accept": "*/*", "Accept-Encoding": "identity"}
    if sec_user_agent is not None:
        if not is_sec_host(url):
            raise FetchGuardError(f"Refused: SEC User-Agent may only be sent to SEC hosts, got {urllib.parse.urlsplit(url).hostname!r}")
        headers["User-Agent"] = sec_user_agent
    else:
        headers["User-Agent"] = PLAIN_USER_AGENT
    if api_key_header is not None:
        header_name, header_value = api_key_header
        headers[header_name] = header_value
    if extra_headers:
        for k, v in extra_headers.items():
            headers[str(k)] = str(v)
    return headers


def check_free_disk_gb(target_dir, min_free_disk_gb=DEFAULT_MIN_FREE_DISK_GB):
    """Returns free GiB on the filesystem containing `target_dir` and raises FetchGuardError if below `min_free_disk_gb`."""
    probe = Path(target_dir).resolve()
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    usage = shutil.disk_usage(probe)
    free_gb = usage.free / (1024 ** 3)
    if free_gb < float(min_free_disk_gb):
        raise FetchGuardError(f"Insufficient free disk space: {free_gb:.2f} GiB < required {min_free_disk_gb:.2f} GiB")
    return free_gb


def detect_exhausted_allowance(http_status, body_prefix_bytes):
    """Returns a non-empty reason string if HTTP status or response body indicates rate-limit / exhausted API allowance, else ''. Pure function."""
    if http_status == 429:
        return "HTTP 429 Too Many Requests (exhausted allowance)"
    sample = body_prefix_bytes[:4096].decode("utf-8", errors="replace")
    lower = sample.lower()
    if "thank you for using alpha vantage" in lower and ("rate limit" in lower or "25 requests per day" in lower or "standard api" in lower):
        return "Alpha Vantage exhausted daily/minute API allowance notice"
    try:
        parsed = json.loads(sample)
        if isinstance(parsed, dict):
            for key in ("Information", "Note"):
                val = parsed.get(key)
                if isinstance(val, str) and ("rate limit" in val.lower() or "api call frequency" in val.lower() or "premium" in val.lower()):
                    return f"Provider allowance/tier message in JSON key {key!r}"
    except json.JSONDecodeError:
        pass
    return ""


def detect_alpha_vantage_non_data_notice(payload_or_bytes):
    """Detects Alpha Vantage JSON non-data notices (`Information` / `Note` without `Monthly Adjusted Time Series`, `Monthly Time Series`, or `data`). Pure function."""
    if isinstance(payload_or_bytes, dict):
        doc = payload_or_bytes
    else:
        if isinstance(payload_or_bytes, (bytes, bytearray)):
            text = bytes(payload_or_bytes).decode("utf-8", errors="replace").strip()
        elif isinstance(payload_or_bytes, str):
            text = payload_or_bytes.strip()
        else:
            return ""
        if not text or not text.startswith("{"):
            return ""
        try:
            doc = json.loads(text)
        except ValueError:
            return ""
    if not isinstance(doc, dict):
        return ""
    if any(k in doc for k in ("Monthly Adjusted Time Series", "Monthly Time Series", "data")):
        return ""
    for key in ("Information", "Note"):
        val = doc.get(key)
        if val is not None and str(val).strip():
            snippet = " ".join(str(val).split())[:180]
            return f"Alpha Vantage non-data advisory in JSON key {key!r}: {snippet}"
    return ""


def detect_host_refusal_or_bot_gate(http_status, body_prefix_bytes):
    """Returns a non-empty reason string if HTTP status or body signals host refusal, sign-in wall, or CAPTCHA/bot gate (never bypassed), else ''. Pure function."""
    if http_status in (401, 403):
        return f"HTTP {http_status} host refusal or authorization gate (never bypassed)"
    sample = body_prefix_bytes[:4096].decode("utf-8", errors="replace").lower()
    for marker in ("verify you are human", "captcha", "cloudflare turnstile", "access denied", "enable javascript and cookies to continue"):
        if marker in sample:
            return f"Bot-check or access gate marker detected ({marker!r}; never bypassed)"
    return ""


def stream_response_to_file_bounded(byte_stream, output_path, *, max_bytes=DEFAULT_MAX_BYTES_PER_RESPONSE, chunk_size=CHUNK_SIZE_BYTES, refuse_on_exceed=True):
    """Streams `byte_stream` in fixed-size chunks to `output_path`, enforcing `max_bytes`. Returns dict(bytes_written, sha256, truncated, prefix_bytes). If `refuse_on_exceed` is True and stream exceeds `max_bytes`, removes partial file and raises FetchGuardError."""
    if max_bytes <= 0:
        raise FetchGuardError(f"max_bytes must be positive, got {max_bytes}")
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    bytes_written = 0
    prefix_chunks = []
    prefix_len = 0
    truncated = False
    try:
        with open(out, "wb") as handle:
            while True:
                remaining = max_bytes - bytes_written
                if remaining <= 0:
                    extra = byte_stream.read(1)
                    if extra:
                        truncated = True
                        if refuse_on_exceed:
                            raise FetchGuardError(f"Response exceeded max_bytes cap ({max_bytes} bytes)")
                    break
                piece = byte_stream.read(min(chunk_size, remaining))
                if not piece:
                    break
                handle.write(piece)
                digest.update(piece)
                bytes_written += len(piece)
                if prefix_len < 4096:
                    take = piece[: 4096 - prefix_len]
                    prefix_chunks.append(take)
                    prefix_len += len(take)
    except Exception:
        if out.exists() and refuse_on_exceed:
            out.unlink()
        raise
    return {
        "bytes_written": bytes_written,
        "sha256": digest.hexdigest(),
        "truncated": truncated,
        "prefix_bytes": b"".join(prefix_chunks),
    }


def compute_wait_seconds_reusing_fetch_pages(fetch_pages_module, now_monotonic, last_request_monotonic, min_pause_seconds):
    """Delegates per-host pacing directly to `fetch_pages.seconds_still_to_wait`. Pure function."""
    return float(fetch_pages_module.seconds_still_to_wait(now_monotonic, last_request_monotonic, float(min_pause_seconds)))


def fetch_url_bounded(
    url,
    output_path,
    *,
    fetch_pages_module,
    method="GET",
    json_body=None,
    extra_headers=None,
    max_bytes=DEFAULT_MAX_BYTES_PER_RESPONSE,
    min_free_disk_gb=DEFAULT_MIN_FREE_DISK_GB,
    timeout_seconds=DEFAULT_TIMEOUT_SECONDS,
    sec_user_agent=None,
    api_key_header=None,
    secret_values=(),
    refuse_on_exceed=True,
):
    """Performs one bounded, redirect-limited HTTP GET/POST/HEAD using `fetch_pages.RedirectsLimited`, saving GET/POST body to `output_path` and returning redacted provenance metadata."""
    redacted_url = redact_url_secrets(url)
    assert_url_has_no_unredacted_secret(redacted_url, secret_values=secret_values)
    method_upper = str(method or "GET").upper()
    if method_upper not in ("GET", "POST", "HEAD"):
        raise FetchGuardError(f"Unsupported HTTP method: {method_upper!r}")
    if method_upper != "HEAD":
        check_free_disk_gb(Path(output_path).parent, min_free_disk_gb=min_free_disk_gb)
    req_headers = build_request_headers(
        url,
        sec_user_agent=sec_user_agent,
        api_key_header=api_key_header,
        extra_headers=extra_headers,
    )
    body_bytes = None
    if json_body is not None:
        body_bytes = json.dumps(json_body).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    opener = urllib.request.build_opener(fetch_pages_module.RedirectsLimited)
    request = urllib.request.Request(url, data=body_bytes, headers=req_headers, method=method_upper)
    out_path = Path(output_path)
    tmp_path = out_path.parent / f".tmp_{out_path.name}" if method_upper != "HEAD" else None
    try:
        try:
            response = opener.open(request, timeout=timeout_seconds)
        except urllib.error.HTTPError as http_err:
            response = http_err
        with response:
            status = int(response.status if hasattr(response, "status") else response.code)
            final_url_redacted = redact_url_secrets(response.geturl())
            content_type = str(response.headers.get("Content-Type") or "")
            content_length_hdr = str(response.headers.get("Content-Length") or "")
            last_modified = str(response.headers.get("Last-Modified") or "")
            http_err_msg = f"HTTP {status}" if status >= 400 else (f"HTTP {status} non-200 status" if status != 200 else "")
            if method_upper == "HEAD":
                return {
                    "redacted_url": redacted_url,
                    "final_redacted_url": final_url_redacted,
                    "http_status": status,
                    "content_type": content_type,
                    "content_length_header": content_length_hdr,
                    "last_modified": last_modified,
                    "bytes": 0,
                    "sha256": "",
                    "truncated": False,
                    "allowance_exhausted": "HTTP 429 Too Many Requests" if status == 429 else "",
                    "host_refusal": f"HTTP {status} host refusal" if status in (401, 403) else "",
                    "error": http_err_msg,
                }
            streamed = stream_response_to_file_bounded(
                response,
                tmp_path,
                max_bytes=max_bytes,
                chunk_size=getattr(fetch_pages_module, "PIECE_IN_BYTES", CHUNK_SIZE_BYTES),
                refuse_on_exceed=refuse_on_exceed,
            )
            allowance_msg = detect_exhausted_allowance(status, streamed["prefix_bytes"])
            refusal_msg = detect_host_refusal_or_bot_gate(status, streamed["prefix_bytes"])
            combined_error = allowance_msg or refusal_msg or http_err_msg
            if combined_error:
                tmp_path.unlink(missing_ok=True)
                return {
                    "redacted_url": redacted_url,
                    "final_redacted_url": final_url_redacted,
                    "http_status": status,
                    "content_type": content_type,
                    "content_length_header": content_length_hdr,
                    "last_modified": last_modified,
                    "bytes": 0,
                    "sha256": "",
                    "truncated": streamed["truncated"],
                    "allowance_exhausted": allowance_msg,
                    "host_refusal": refusal_msg,
                    "error": combined_error,
                }
            out_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path.replace(out_path)
            return {
                "redacted_url": redacted_url,
                "final_redacted_url": final_url_redacted,
                "http_status": status,
                "content_type": content_type,
                "content_length_header": content_length_hdr,
                "last_modified": last_modified,
                "bytes": streamed["bytes_written"],
                "sha256": streamed["sha256"],
                "truncated": streamed["truncated"],
                "allowance_exhausted": "",
                "host_refusal": "",
                "error": "",
            }
    except (urllib.error.URLError, OSError, ValueError) as exc:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
        return {
            "redacted_url": redacted_url,
            "final_redacted_url": "",
            "http_status": 0,
            "content_type": "",
            "content_length_header": "",
            "last_modified": "",
            "bytes": 0,
            "sha256": "",
            "truncated": False,
            "allowance_exhausted": "",
            "host_refusal": "",
            "error": f"{type(exc).__name__}: {exc}",
        }

"""Pure validation and bounded TSV loader for Source registry.tsv enforcing terms-verified fetches and keeping-class rules.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.5, 1.1, and 13.3.
"""
import csv
from pathlib import Path

MAX_REGISTRY_ROWS = 5_000
MAX_REGISTRY_BYTES = 5_000_000

REGISTRY_COLUMNS = (
    "source_id",
    "source_name",
    "role",
    "jurisdiction_scope",
    "access_mode",
    "keeping_class",
    "read_once",
    "terms_verified",
    "student_confirmed",
    "requires_key",
    "secret_file_name",
    "sec_user_agent_required",
    "min_pause_seconds",
    "daily_request_limit",
    "terms_url",
    "terms_fetch_sha256",
    "terms_read_date",
    "allowed_save_raw",
    "allowed_train_models",
    "allowed_publish_results",
    "allowed_ai_tool_use",
    "attribution_notice",
    "status",
    "notes",
)

VALID_KEEPING_CLASSES = ("keep", "keep-private", "no-keep")
VALID_BOOL_TEXT = ("yes", "no")
VALID_STATUSES = (
    "pending_stage0_terms",
    "terms_verified_ready",
    "blocked_awaiting_student",
    "fallback_no_requests",
    "excluded_by_terms",
)


class RegistryError(ValueError):
    """Raised when a Source registry.tsv row is invalid or a fetch violates registry rules."""


def validate_registry_row(row):
    """Validates one Source registry.tsv dictionary row and returns a list of violation strings (empty if valid). Pure function."""
    errors = []
    missing = [col for col in REGISTRY_COLUMNS if col not in row]
    if missing:
        return [f"missing columns: {', '.join(missing)}"]
    sid = (row.get("source_id") or "").strip()
    if not sid:
        errors.append("source_id is empty")
    kc = (row.get("keeping_class") or "").strip()
    if kc not in VALID_KEEPING_CLASSES:
        errors.append(f"{sid}: invalid keeping_class {kc!r}")
    for col in ("read_once", "terms_verified", "student_confirmed", "requires_key", "sec_user_agent_required"):
        val = (row.get(col) or "").strip()
        if val not in VALID_BOOL_TEXT:
            errors.append(f"{sid}: {col} must be yes/no, got {val!r}")
    status = (row.get("status") or "").strip()
    if status not in VALID_STATUSES:
        errors.append(f"{sid}: invalid status {status!r}")
    try:
        pause = float((row.get("min_pause_seconds") or "").strip())
        if pause < 0.0:
            errors.append(f"{sid}: min_pause_seconds must be >= 0")
    except ValueError:
        errors.append(f"{sid}: min_pause_seconds is not a valid float")
    limit_text = (row.get("daily_request_limit") or "").strip()
    if limit_text != "none":
        try:
            if int(limit_text) <= 0:
                errors.append(f"{sid}: daily_request_limit must be positive int or 'none'")
        except ValueError:
            errors.append(f"{sid}: daily_request_limit must be positive int or 'none'")
    if (row.get("terms_verified") or "").strip() == "yes":
        for req_col in ("terms_url", "terms_fetch_sha256", "terms_read_date", "allowed_save_raw", "allowed_train_models"):
            if not (row.get(req_col) or "").strip() or (row.get(req_col) or "").strip() == "unverified":
                errors.append(f"{sid}: terms_verified=yes requires non-empty {req_col}")
    return errors


def check_data_fetch_allowed(row, will_write_raw_to_disk=True):
    """Checks whether a data/listing/price fetch is permitted for a registry row. Returns list of refusal reasons (empty if allowed). Pure function."""
    reasons = []
    sid = (row.get("source_id") or "").strip() or "<unknown>"
    status = (row.get("status") or "").strip()
    if status in ("fallback_no_requests", "excluded_by_terms", "blocked_awaiting_student"):
        reasons.append(f"{sid}: source status is {status!r}; requests are forbidden")
    if (row.get("terms_verified") or "").strip() != "yes":
        reasons.append(f"{sid}: terms record is not yet verified (terms_verified != 'yes')")
    if (row.get("student_confirmed") or "").strip() != "yes":
        reasons.append(f"{sid}: student confirmation of terms is missing (student_confirmed != 'yes')")
    if will_write_raw_to_disk and (row.get("keeping_class") or "").strip() == "no-keep":
        reasons.append(f"{sid}: keeping_class='no-keep' forbids writing raw files to disk")
    if will_write_raw_to_disk and (row.get("allowed_save_raw") or "").strip() not in ("yes", "yes_private"):
        reasons.append(f"{sid}: terms do not record allowed_save_raw in ('yes', 'yes_private')")
    return reasons


def load_source_registry(path):
    """Loads Source registry.tsv under bounded byte/row limits and returns dict[source_id, row]. Raises RegistryError on malformed data."""
    registry_path = Path(path)
    if not registry_path.is_file():
        raise RegistryError(f"Source registry not found: {registry_path}")
    if registry_path.stat().st_size > MAX_REGISTRY_BYTES:
        raise RegistryError(f"Source registry exceeds {MAX_REGISTRY_BYTES} bytes")
    rows = {}
    with open(registry_path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None or tuple(reader.fieldnames) != REGISTRY_COLUMNS:
            raise RegistryError(f"Unexpected Source registry.tsv header: {reader.fieldnames}")
        for idx, raw_row in enumerate(reader, start=1):
            if idx > MAX_REGISTRY_ROWS:
                raise RegistryError(f"Source registry exceeds {MAX_REGISTRY_ROWS} rows")
            cleaned = {k: (v or "").strip() for k, v in raw_row.items()}
            errs = validate_registry_row(cleaned)
            if errs:
                raise RegistryError("; ".join(errs))
            sid = cleaned["source_id"]
            if sid in rows:
                raise RegistryError(f"Duplicate source_id in registry: {sid}")
            rows[sid] = cleaned
    return rows

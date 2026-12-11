"""Retain-by-default, single-file and batch-coverage --overwrite confirmation (PRE-2), and strict --delete-raw-after-processing guards.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 13.2, 13.3, and 18.
"""
from pathlib import Path

from .indexes import append_download_index_row
from .locks import assert_not_frozen_overwrite
from .paths import is_path_within


class RetentionPolicyError(PermissionError):
    """Raised when an overwrite or raw-deletion request violates Section 13.2 or Section 13.3 rules."""


def decide_output_action(
    target_path,
    *,
    overwrite=False,
    overwrite_mode="confirm",
    confirm_fn=None,
):
    """Determines whether to 'write', 'retain', or 'overwrite' `target_path`.

    - Unconditionally raises LockViolationError if `target_path` is a frozen lock or gate-parameter file.
    - If `target_path` does not exist: returns 'write'.
    - If `target_path` exists and `overwrite=False`: returns 'retain' (retain-by-default).
    - If `target_path` exists and `overwrite=True`:
      - Under `overwrite_mode == 'confirm'` (PRE-2 Option 1 default): calls `confirm_fn(prompt)` and requires exact lowercase 'yes'; empty/'no'/anything else returns 'retain'.
      - Under `overwrite_mode == 'direct'` (PRE-2 Option 2): returns 'overwrite'.
    """
    assert_not_frozen_overwrite(target_path)
    path = Path(target_path)
    if not path.exists():
        return "write"
    if not overwrite:
        return "retain"
    if overwrite_mode == "direct":
        return "overwrite"
    if overwrite_mode != "confirm":
        raise RetentionPolicyError(f"Invalid overwrite_mode {overwrite_mode!r}; expected 'confirm' or 'direct'")
    if confirm_fn is None:
        return "retain"
    answer = confirm_fn(f"Overwrite existing file {path.name}? Type 'yes' to replace (anything else retains): ")
    if isinstance(answer, str) and answer.strip().lower() == "yes":
        return "overwrite"
    return "retain"


def decide_batch_overwrite_action(
    target_paths,
    *,
    overwrite=False,
    overwrite_mode="confirm",
    confirm_fn=None,
    repo_root=None,
):
    """Determines per-target actions ('write', 'retain', or 'overwrite') for a batch of files using ONE typed 'yes' confirmation after disclosing exact batch coverage (student PRE-2 decision, log entry 153).

    - Unconditionally raises LockViolationError if ANY path in `target_paths` is a frozen lock or gate-parameter file.
    - Non-existing targets receive 'write'.
    - Existing targets receive 'retain' if `overwrite=False`.
    - When `overwrite=True` and `overwrite_mode == 'confirm'`, discloses the exact count and sorted paths of every existing target in one prompt; one exact 'yes' authorizes overwriting the disclosed batch, and anything else retains all existing targets.
    """
    ordered_paths = [Path(p) for p in target_paths]
    for path in ordered_paths:
        assert_not_frozen_overwrite(path)

    actions = {}
    existing = []
    for path in ordered_paths:
        if path.exists():
            existing.append(path)
        else:
            actions[path] = "write"

    if not existing:
        return actions
    if not overwrite:
        for path in existing:
            actions[path] = "retain"
        return actions
    if overwrite_mode == "direct":
        for path in existing:
            actions[path] = "overwrite"
        return actions
    if overwrite_mode != "confirm":
        raise RetentionPolicyError(f"Invalid overwrite_mode {overwrite_mode!r}; expected 'confirm' or 'direct'")
    if confirm_fn is None:
        for path in existing:
            actions[path] = "retain"
        return actions

    def display_name(p):
        if repo_root is not None:
            try:
                return p.resolve().relative_to(Path(repo_root).resolve()).as_posix()
            except ValueError:
                pass
        return p.name

    coverage_lines = sorted(display_name(p) for p in existing)
    prompt = (
        f"Batch overwrite coverage ({len(coverage_lines)} existing file(s)):\n"
        + "\n".join(f"  - {item}" for item in coverage_lines)
        + "\nType 'yes' once to overwrite all listed files (anything else retains all): "
    )
    answer = confirm_fn(prompt)
    decision = "overwrite" if isinstance(answer, str) and answer.strip().lower() == "yes" else "retain"
    for path in existing:
        actions[path] = decision
    return actions


def validate_delete_raw_request(target_path, *, raw_dir, registry_row, checks_passed, delete_flag_enabled):
    """Pure guard verifying ALL four conditions for deleting a raw file per Section 13.3. Raises RetentionPolicyError on any violation."""
    if not delete_flag_enabled:
        raise RetentionPolicyError("Refused: --delete-raw-after-processing is off by default and was not enabled")
    if not is_path_within(target_path, raw_dir):
        raise RetentionPolicyError(f"Refused: delete target {target_path} lies outside Data Downloads/Pipeline data/raw/")
    if not isinstance(registry_row, dict) or (registry_row.get("read_once") or "").strip() != "yes":
        sid = registry_row.get("source_id", "<unknown>") if isinstance(registry_row, dict) else "<unknown>"
        raise RetentionPolicyError(f"Refused: source {sid!r} is not marked read_once='yes' in Source registry.tsv")
    if not checks_passed:
        raise RetentionPolicyError("Refused: processed table has not passed all verification checks")
    return True


def delete_raw_after_processing(
    target_path,
    *,
    raw_dir,
    registry_row,
    checks_passed,
    delete_flag_enabled,
    download_index_path,
    original_sha256,
    redacted_url,
):
    """Deletes one verified `read_once` raw file inside `raw_dir` and appends a provenance row marking 'deleted after processing' to Download index.tsv."""
    validate_delete_raw_request(
        target_path,
        raw_dir=raw_dir,
        registry_row=registry_row,
        checks_passed=checks_passed,
        delete_flag_enabled=delete_flag_enabled,
    )
    path = Path(target_path)
    if not path.is_file():
        raise FileNotFoundError(f"Raw file to delete does not exist: {path}")
    path.unlink()
    append_download_index_row(
        download_index_path,
        {
            "source_id": registry_row["source_id"],
            "redacted_url": redacted_url,
            "http_status": "0",
            "bytes": "0",
            "sha256": original_sha256,
            "relative_path": "deleted after processing",
            "event_kind": "deleted_after_processing",
            "replaces_sha256": original_sha256,
            "notes": f"Deleted read-once raw file {path.name} after processed table checks passed",
        },
    )
    return True

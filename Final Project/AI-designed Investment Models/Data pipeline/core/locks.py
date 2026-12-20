"""Gated data loader, calendar-window validator, unconditional lock/parameter freeze guard, opening ledger, and entity_master invariance checker.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.2, 4, 13.2, 13.3, and 18.
"""
import datetime
import fnmatch
import re
from pathlib import Path

WINDOW_START_MONTH = "1946-01"
WINDOW_END_MONTH = "2026-11"
MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

FROZEN_FILENAME_PATTERNS = (
    "entity_master_v*.parquet",
    "entity_master_v*.tsv",
    "entity_master_v*.json",
    "calendar_master_v*.parquet",
    "calendar_master_v*.tsv",
    "calendar_master_v*.json",
    "split_manifest_v*.json",
    "opening_ledger.tsv",
    "gate*_parameters_v*.json",
    "d02_preregistration_v*.json",
    "stage4_nested_draw_order_test_v*.tsv",
    "stage4_test_side_sample_v*.tsv",
    "stage6_roster_lock_v*.json",
    "stage6_step_completion_*.json",
)

OPENING_LEDGER_COLUMNS = (
    "timestamp",
    "actor",
    "event_type",
    "artifact_version",
    "cutoff_or_scope",
    "authorized_by_log_entry",
    "notes",
)


class LockViolationError(PermissionError):
    """Raised whenever a caller attempts to access locked test data, closed post-cutoff months, forbidden features, or overwrite a frozen lock/parameter file."""


def validate_month_in_window(month_str, label="month"):
    """Validates YYYY-MM format and enforces the student-locked window 1946-01 through 2026-11 (2026-12 excluded). Pure function."""
    if not isinstance(month_str, str) or not MONTH_PATTERN.match(month_str):
        raise ValueError(f"{label} must be YYYY-MM, got {month_str!r}")
    if month_str < WINDOW_START_MONTH or month_str > WINDOW_END_MONTH:
        raise ValueError(f"{label} {month_str!r} lies outside allowed window [{WINDOW_START_MONTH}, {WINDOW_END_MONTH}]")
    return month_str


def validate_month_range(start_month, end_month):
    """Validates both endpoints lie within [1946-01, 2026-11] and start_month <= end_month. Pure function."""
    s = validate_month_in_window(start_month, "start_month")
    e = validate_month_in_window(end_month, "end_month")
    if s > e:
        raise ValueError(f"start_month {s!r} exceeds end_month {e!r}")
    return s, e


def is_frozen_lock_or_parameter_path(path):
    """Returns True if `path`'s basename matches an unconditionally frozen lock or gate-parameter file pattern. Pure function."""
    name = Path(path).name
    return any(fnmatch.fnmatch(name, pat) for pat in FROZEN_FILENAME_PATTERNS)


def assert_not_frozen_overwrite(path):
    """Unconditionally refuses overwriting any frozen lock or gate-parameter file regardless of --overwrite. Pure function."""
    if is_frozen_lock_or_parameter_path(path):
        raise LockViolationError(
            f"Refused: {Path(path).name} is a frozen lock or gate-parameter file and can NEVER be overwritten "
            "(create a new numbered *_v2.* version with student approval and append to opening_ledger.tsv)"
        )


ADDON_DOC_PROVENANCE_KEYS = frozenset({
    "schema_version",
    "frozen_date",
    "status",
    "supersedes",
    "authorized_by_log_entries",
    "immutability_notice",
    "_config_file",
    "gate1_parameters_v1_sha256",
    "gate1_parameters_v2_sha256",
    "gate1_parameters_v3_sha256",
    "gate1_parameters_v4_sha256",
    "gate1_parameters_v5_sha256",
})

FROZEN_D02_V1_PROSE_ALIASES = frozenset({
    (
        "decisions.G1-19_primary_result_and_winning_rule.winner_selection_rule",
        "cheapest_within_50pct_bound_ladder (|d_i| <= 0.67448975 * SE(d_i) against highest-scoring model b on identical company set; pick cheapest/simplest model inside 50% tie band; self-comparison d_b=0, SE(d_b)=0)",
        "cheapest_within_50pct_bound_ladder",
    ),
    (
        "decisions.G1-22_placebo_protocol.copy_scaling",
        "Option 2 (small pre-registered m_primary with N_total >= 10 * m_primary - 1; secondary cells apart)",
        "Option 2 (N_total >= max(2200, 10 * m_primary - 1))",
    ),
})


def merge_frozen_gate1_with_addon_config(gate1_doc, addon_doc):
    """Merges an immutable frozen Gate 1 lock dictionary with an add-on config, refusing any alteration of overlapping frozen keys, non-dict payloads, missing/unfrozen lock state, or omitted top-level lock fields while preserving base Gate 1 provenance and omitted nested subkeys (e.g. d02_preregistration_v1.json). Pure function."""
    if not isinstance(gate1_doc, dict) or not gate1_doc.get("frozen"):
        raise LockViolationError("Refused: base Gate 1 configuration must be frozen=True")
    if not isinstance(addon_doc, dict):
        raise LockViolationError("Refused: add-on config must be a JSON object/dict")
    addon = addon_doc

    if addon.get("frozen") is not True:
        raise LockViolationError("Refused: add-on config must specify frozen=True and cannot unfreeze a frozen Gate 1 lock")
    if "decisions" in addon and not isinstance(addon["decisions"], dict):
        raise LockViolationError("Refused: add-on config 'decisions' must be a JSON object/dict")

    def _verify_and_merge_dict(frozen_map, addon_map, key_path):
        merged = dict(frozen_map)
        for key, val in addon_map.items():
            if key not in frozen_map:
                merged[key] = val
                continue
            f_val = frozen_map[key]
            if isinstance(f_val, dict):
                if not isinstance(val, dict):
                    raise LockViolationError(
                        f"Refused: add-on config alters frozen dict key {key_path}.{key} from dict to {type(val).__name__}"
                    )
                merged[key] = _verify_and_merge_dict(f_val, val, f"{key_path}.{key}")
            elif isinstance(val, dict) or val != f_val:
                if (f"{key_path}.{key}", f_val, val) in FROZEN_D02_V1_PROSE_ALIASES:
                    merged[key] = f_val
                else:
                    raise LockViolationError(
                        f"Refused: add-on config alters frozen key {key_path}.{key} from {f_val!r} to {val!r}"
                    )
        return merged

    for k, f_val in gate1_doc.items():
        if k in ("decisions", "frozen"):
            continue
        if k in ADDON_DOC_PROVENANCE_KEYS:
            if k.startswith("gate1_parameters_") and k.endswith("_sha256") and k in addon and addon[k] != f_val:
                raise LockViolationError(f"Refused: add-on config alters frozen hash chain key {k!r}")
            continue
        if k not in addon:
            raise LockViolationError(f"Refused: add-on config omits frozen top-level key {k!r}")
        if isinstance(f_val, dict) and isinstance(addon[k], dict):
            _verify_and_merge_dict(f_val, addon[k], k)
        elif addon[k] != f_val:
            raise LockViolationError(
                f"Refused: add-on config alters frozen top-level key {k!r} from {f_val!r} to {addon[k]!r}"
            )

    merged_decisions = _verify_and_merge_dict(
        gate1_doc.get("decisions", {}), addon.get("decisions") or {}, "decisions"
    )
    out = dict(gate1_doc)
    addon_meta = {}
    for k, v in addon.items():
        if k in ("decisions", "frozen"):
            continue
        if k in ADDON_DOC_PROVENANCE_KEYS:
            addon_meta[k] = v
        elif k in gate1_doc and isinstance(gate1_doc[k], dict) and isinstance(v, dict):
            out[k] = _verify_and_merge_dict(gate1_doc[k], v, k)
        elif k not in gate1_doc:
            out[k] = v
    if addon_meta:
        out["addon_metadata"] = addon_meta
    out["decisions"] = merged_decisions
    out["frozen"] = True
    return out


def validate_open_training_request(
    rows,
    *,
    feature_columns,
    cutoff_month=None,
    tier="tier1",
    tier1_cutoff_policy="mask_inputs",
    allow_locked_test=False,
    allow_closed_post_cutoff=False,
):
    """Gated loader filter/validator enforcing Section 0.2 and Section 18 item 6 on canonical rows before any training-side model sees them.

    Refuses:
    - Any unknown `tier` (must be `'tier1'` or `'tier2'`).
    - Any feature referencing `sampling_stratum_id` (must use cutoff-safe `model_stratum_id(c)` instead).
    - Any row belonging to `locked_test_company` unless `allow_locked_test=True` (Stage 6 `score-locked-test` only).
    - Any row whose target month exceeds `cutoff_month` (when `cutoff_month` is set and `allow_closed_post_cutoff=False`).
    - Any Tier 2 (`tier == 'tier2'`) training pair with `sell_month < month` or `sell_month > cutoff_month`.
    - Any Tier 1 (`tier == 'tier1'`) training input under cutoff `c` with `input_period_end > cutoff_month` when `tier1_cutoff_policy == 'mask_inputs'` (Option 1 of G1-13) and the input is not masked.
    Pure function.
    """
    if tier not in ("tier1", "tier2"):
        raise LockViolationError(f"Refused: invalid tier {tier!r}; must be 'tier1' or 'tier2'")
    if "sampling_stratum_id" in set(feature_columns):
        raise LockViolationError("Refused: sampling_stratum_id uses future/full-window completeness and is forbidden as a model input (use cutoff-safe model_stratum_id(c))")
    if cutoff_month is not None:
        validate_month_in_window(cutoff_month, "cutoff_month")
    accepted = []
    for idx, row in enumerate(rows):
        side = row.get("side")
        if side == "locked_test_company" and not allow_locked_test:
            raise LockViolationError(f"Refused at row {idx}: locked_test_company ({row.get('entity_id')}) is blocked outside score-locked-test")
        if side not in ("train_company", "locked_test_company"):
            raise LockViolationError(f"Refused at row {idx}: invalid or missing side {side!r}")
        month = validate_month_in_window(row.get("month"), f"row[{idx}].month")
        if tier == "tier2" and (row.get("sell_month") or (cutoff_month is not None and not allow_closed_post_cutoff)):
            sell_month = row.get("sell_month")
            if not sell_month:
                raise LockViolationError(f"Refused at row {idx}: Tier 2 row missing sell_month")
            validate_month_in_window(sell_month, f"row[{idx}].sell_month")
            if sell_month < month:
                raise LockViolationError(f"Refused at row {idx}: Tier 2 training pair has sell_month ({sell_month}) < buy_month ({month})")
        if cutoff_month is not None and not allow_closed_post_cutoff:
            if month > cutoff_month:
                raise LockViolationError(f"Refused at row {idx}: closed post-cutoff month {month} > cutoff {cutoff_month}")
            if tier == "tier2":
                sell_month = row.get("sell_month")
                if sell_month > cutoff_month:
                    raise LockViolationError(f"Refused at row {idx}: Tier 2 training pair has sell_month {sell_month} > cutoff {cutoff_month}")
                input_end = row.get("input_period_end")
                if input_end:
                    validate_month_in_window(input_end, f"row[{idx}].input_period_end")
                    if input_end > month:
                        raise LockViolationError(f"Refused at row {idx}: Tier 2 Option B requires input_period_end ({input_end}) <= buy_month ({month})")
            elif tier == "tier1" and tier1_cutoff_policy == "mask_inputs":
                input_end = row.get("input_period_end")
                status_flag = row.get("status_flag", "")
                if input_end:
                    validate_month_in_window(input_end, f"row[{idx}].input_period_end")
                    if input_end > cutoff_month and status_flag != "period_ends_after_cutoff":
                        raise LockViolationError(
                            f"Refused at row {idx}: Tier 1 unmasked input has input_period_end ({input_end}) > cutoff ({cutoff_month}) under G1-13 Option 1"
                        )
                for end_k, flag_k in (("macro_input_period_end", "macro_status_flag"), ("fund_input_period_end", "fund_status_flag")):
                    if end_k in row and flag_k in row:
                        half_end = row.get(end_k) or ""
                        half_flag = row.get(flag_k) or ""
                        if half_end:
                            validate_month_in_window(half_end, f"row[{idx}].{end_k}")
                            if half_end > cutoff_month and half_flag != "period_ends_after_cutoff":
                                raise LockViolationError(
                                    f"Refused at row {idx}: Tier 1 unmasked {end_k} ({half_end}) > cutoff ({cutoff_month}) under G1-13 Option 1"
                                )
        accepted.append(row)
    return accepted


def verify_entity_master_invariance(prior_records, new_records, authorized_removals=()):
    """Verifies that a newer entity_master_v*.parquet snapshot makes zero unauthorized modifications to prior `side` or `train_cv_fold` assignments.

    `authorized_removals` may contain entity_ids explicitly authorized (per G1-06 Option 1 cross-side merge removal logged in opening_ledger.tsv) to move from `locked_test_company` to `removed_merged_cross_side`.
    Raises LockViolationError on any unauthorized change. Pure function.
    """
    prior_by_id = {rec["entity_id"]: rec for rec in prior_records}
    new_by_id = {rec["entity_id"]: rec for rec in new_records}
    auth_set = set(authorized_removals)
    for eid, old in prior_by_id.items():
        if eid not in new_by_id:
            raise LockViolationError(f"Entity {eid} disappeared from new entity_master snapshot without record")
        new = new_by_id[eid]
        if old.get("side") != new.get("side"):
            if not (eid in auth_set and old.get("side") == "locked_test_company" and new.get("side") == "removed_merged_cross_side"):
                raise LockViolationError(f"Unauthorized side change for {eid}: {old.get('side')!r} -> {new.get('side')!r}")
        if old.get("train_cv_fold") != new.get("train_cv_fold"):
            if eid not in auth_set:
                raise LockViolationError(f"Unauthorized train_cv_fold change for {eid}: {old.get('train_cv_fold')!r} -> {new.get('train_cv_fold')!r}")
    return True


def append_opening_ledger_row(ledger_path, *, actor, event_type, artifact_version, cutoff_or_scope, authorized_by_log_entry, notes):
    """Appends one immutable row to opening_ledger.tsv (never edits or overwrites prior rows)."""
    path = Path(ledger_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with open(path, "x", encoding="utf-8", newline="") as handle:
            handle.write("\t".join(OPENING_LEDGER_COLUMNS) + "\n")
    ts = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    cells = [ts, actor, event_type, artifact_version, cutoff_or_scope, authorized_by_log_entry, notes]
    line = "\t".join(" ".join(str(c).split()) for c in cells) + "\n"
    with open(path, "a", encoding="utf-8", newline="") as handle:
        handle.write(line)
    return line

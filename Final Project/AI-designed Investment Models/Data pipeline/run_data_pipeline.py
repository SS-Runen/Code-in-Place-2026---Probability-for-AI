"""Centralized 16-segment CLI orchestrating Stage 0 through Stage 6 data collection, verification, replay, and catalog checks with retain-by-default and gated overwrite rules.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 4 and 13.2.

Usage (from any folder, using isolated bytecode-free Python):
    python3 -I -B "Final Project/AI-designed Investment Models/Data pipeline/run_data_pipeline.py" --segments verify-pipeline
"""
import argparse
import json
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.fetch_guard import DEFAULT_MAX_BYTES_PER_RESPONSE, DEFAULT_MIN_FREE_DISK_GB
from core.locks import WINDOW_END_MONTH, WINDOW_START_MONTH, LockViolationError, validate_month_range
from core.paths import build_project_paths, find_repo_root
from core.run_record import write_error_run_record
from stages.gated_stages import GATED_STAGE_SPECS, run_gated_stage
from stages.stage0 import (
    run_build_catalog,
    run_fetch_terms_and_check_registry,
    run_init_workspace,
    run_replay_run,
    run_test_endpoints,
    run_verify_pipeline,
)
from stages.stage1 import run_census_frame
from stages.stage2 import run_census_measures
from stages.stage3_align import run_align_entries
from stages.stage3_evaluate import run_evaluate_value
from stages.stage3_lock_and_fetch import run_draw_samples, run_fetch_batch_1, run_lock_splits
from stages.stage4_scale_up import run_draw_samples_stage4, run_scale_up_fetch
from stages.stage5_analyze_gaps import run_analyze_gaps
from stages.stage5_evaluate_value import run_stage5_evaluate_value
from stages.stage6_locked_test import run_score_locked_test
from stages.stage6_sequenced_opening import run_open_and_score_stage6
from stages.stage6_tw_locked_detail_fetch import format_counts_as_label_value_lines, run_fetch_locked_test_tw_corporate_action_details

ALL_SEGMENTS = (
    "init-workspace",
    "fetch-terms-and-check-registry",
    "test-endpoints",
    "census-frame",
    "census-measures",
    "lock-splits",
    "draw-samples",
    "fetch-batch-1",
    "align-entries",
    "evaluate-value",
    "scale-up-fetch",
    "analyze-gaps",
    "score-locked-test",
    "verify-pipeline",
    "replay-run",
    "build-catalog",
)

MAX_CONFIG_BYTES = 1_000_000


def parse_csv_arg(value):
    """Splits a comma-separated CLI option into a clean list of non-empty tokens. Pure function."""
    if not value:
        return None
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    items = [part.strip() for part in str(value).split(",") if part.strip()]
    return items or None


def build_arg_parser(*, suppress_defaults=False):
    """Constructs the argument parser covering every Section 13.2 CLI argument."""
    parser = argparse.ArgumentParser(
        description="Centralized 16-segment data collection and verification pipeline (Version 4, retain-by-default)."
    )
    if suppress_defaults:
        parser.set_defaults()
    def _d(val):
        return argparse.SUPPRESS if suppress_defaults else val

    parser.add_argument("--config", default=_d(""), help="Optional JSON config file holding CLI arguments and gate choices.")
    parser.add_argument("--segments", default=_d(""), help=f"Comma-separated segment(s) from: {', '.join(ALL_SEGMENTS)}")
    parser.add_argument("--sources", default=_d(""), help="Optional comma-separated source_id filter.")
    parser.add_argument("--measures", default=_d(""), help="Optional comma-separated measure family filter.")
    parser.add_argument("--jurisdictions", default=_d(""), help="Optional comma-separated jurisdiction filter.")
    parser.add_argument("--entities", default=_d(""), help="Optional comma-separated entity filter.")
    parser.add_argument("--start-month", default=_d(WINDOW_START_MONTH), help="Window start YYYY-MM (>= 1946-01).")
    parser.add_argument("--end-month", default=_d(WINDOW_END_MONTH), help="Window end YYYY-MM (<= 2026-11).")
    parser.add_argument("--frequency", default=_d("monthly"), help="Target frequency (default: monthly).")
    parser.add_argument("--max-requests", type=int, default=_d(25), help="Maximum requests per run.")
    parser.add_argument("--max-bytes", type=int, default=_d(DEFAULT_MAX_BYTES_PER_RESPONSE), help="Maximum bytes per response.")
    parser.add_argument("--min-free-disk-gb", type=float, default=_d(DEFAULT_MIN_FREE_DISK_GB), help="Minimum free disk space in GiB.")
    parser.add_argument("--seed", default=_d("20261211"), help="Master deterministic seed text.")
    parser.add_argument("--stage", default=_d(""), help="Stage disambiguator (e.g., stage3 vs stage5 for evaluate-value).")
    parser.add_argument("--run-record", default=_d(""), help="Path to a run-record JSON file for replay-run.")
    parser.add_argument("--check", action="store_true", default=_d(False), help="Check mode for build-catalog (fails on any bijection mismatch).")
    parser.add_argument("--strict", action="store_true", default=_d(False), help="Fail-closed strict mode for replay-run (exits non-zero on any replay difference or crash).")
    parser.add_argument("--dry-run", action="store_true", default=_d(False), help="Print request/action plan and fetch or write nothing.")
    parser.add_argument("--overwrite", action="store_true", default=_d(False), help="Allow overwriting existing non-frozen outputs (off by default).")
    parser.add_argument("--overwrite-mode", choices=("confirm", "direct"), default=_d("confirm"), help="PRE-2 overwrite mode (default: interactive 'yes' confirmation).")
    parser.add_argument("--delete-raw-after-processing", action="store_true", default=_d(False), help="Delete read-once raw files only after processed checks pass (off by default).")
    parser.add_argument("--max-tw-companies", type=int, default=_d(12), help="Bounded Stage 3 TWSE training companies to fetch per invocation (retain-by-default).")
    parser.add_argument("--max-us-companies", type=int, default=_d(9), help="Bounded Stage 3 free Alpha Vantage US training companies per invocation (guarded <=24 calls/day).")
    parser.add_argument("--tw-start-year", type=int, default=_d(2004), help="Earliest TWSE FMSRFK year floor for Stage 3/4 fetches (default: 2004).")
    parser.add_argument("--max-runtime-seconds", type=int, default=_d(2880), help="Hard wall-clock runtime budget in seconds for Stage 4 scale-up-fetch (default: 2880 = 48 min, capped < 60 min).")
    parser.add_argument("--wave1-only", action="store_true", default=_d(False), help="Stage 4 scale-up-fetch: run TWSE Wave-1 pre-2019 n_min fill only (skip Wave 2).")
    parser.add_argument("--skip-limited-apis", action="store_true", default=_d(False), help="Stage 4 scale-up-fetch: skip rate-limited APIs (e.g. Alpha Vantage); run free uncapped sources only.")
    parser.add_argument("--us-exploration-stratum", default=_d(""), help="Optional Stage 4 US exploration stratum ID (or '<sid1>:<n1>,<sid2>:<n2>') for plan_stage4_us_train_expansion().")
    parser.add_argument("--adaptive-splits", action="store_true", default=_d(False), help="Enable fail-closed adaptive SPLITS detection from monthly_adj to avoid redundant zero-split AV calls.")
    parser.add_argument("--locked-test-bookkeeping", action="store_true", default=_d(False), help="Stage 4 scale-up-fetch: run sealed locked_test_company price bookkeeping into raw/stage4_locked_test_prices/ (zero alignment or test evaluation).")
    parser.add_argument("--tw-test-mode", choices=("tw_test_a", "tw_test_b"), default=_d("tw_test_a"), help="TWSE locked-test bookkeeping mode: tw_test_a (all 263 feasible TW locked-test cos, prioritizing 223 TW-Test-B first) or tw_test_b (223 TW-Test-B sample only).")
    parser.add_argument("--us-locked-test-limit", type=int, default=_d(12), help="Max US locked_test_company entities to fetch from free Alpha Vantage daily budget per locked-test-bookkeeping run (0 to skip).")
    parser.add_argument("--stage6-action", default=_d(""), help="Stage 6 sequenced-opening action (status, freeze, record-freeze, step, amend-freeze).")
    parser.add_argument("--stage6-step", default=_d(""), help="Stage 6 sequenced-opening step id (e.g., S1_OPEN_Q2_18).")
    parser.add_argument("--stage6-workers", type=int, default=_d(1), help="Bounded worker processes for Stage 6 sequenced opening (default: 1).")
    parser.add_argument("--stage6-amend-reason", default=_d(""), help="Reason recorded in Stage 6 amend-freeze lock amendments.")
    parser.add_argument("--authorized-by-log-entries", default=_d(""), help="Comma-separated decision-log entry numbers authorizing Stage 6 freeze/step/amend-freeze.")
    parser.add_argument("--allow-tw-detail-fetch-remaining", action="store_true", default=_d(False), help="Stage 6 sequenced opening S1: proceed even if TWSE detail fetch stopped with events remaining.")
    return parser


def load_effective_config(args, *, explicit_cli_dests=None):
    """Merges optional JSON --config with explicit CLI flags (explicit CLI flags take precedence even when equal to defaults) and validates the fixed 1946-01..2026-11 window."""
    cfg = {}
    if args.config:
        cfg_path = Path(args.config)
        if not cfg_path.is_file():
            raise FileNotFoundError(f"Config file not found: {cfg_path}")
        if cfg_path.stat().st_size > MAX_CONFIG_BYTES:
            raise ValueError(f"Config file exceeds {MAX_CONFIG_BYTES} bytes")
        loaded = json.loads(cfg_path.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise ValueError("JSON config must be an object")
        cfg.update(loaded)

    def pick(key, cli_val, default_val, *, cli_attr=None):
        attr_name = cli_attr or key
        if explicit_cli_dests is not None:
            if attr_name in explicit_cli_dests:
                return cli_val
            return cfg[key] if key in cfg else cli_val
        if cli_val != default_val or key not in cfg:
            return cli_val
        return cfg[key]

    effective = {
        "segments": parse_csv_arg(pick("segments", args.segments, "")),
        "sources": parse_csv_arg(pick("sources", args.sources, "")),
        "measures": parse_csv_arg(pick("measures", args.measures, "")),
        "jurisdictions": parse_csv_arg(pick("jurisdictions", args.jurisdictions, "")),
        "entities": parse_csv_arg(pick("entities", args.entities, "")),
        "start_month": pick("start_month", args.start_month, WINDOW_START_MONTH),
        "end_month": pick("end_month", args.end_month, WINDOW_END_MONTH),
        "frequency": pick("frequency", args.frequency, "monthly"),
        "max_requests": int(pick("max_requests", args.max_requests, 25)),
        "max_bytes": int(pick("max_bytes", args.max_bytes, DEFAULT_MAX_BYTES_PER_RESPONSE)),
        "min_free_disk_gb": float(pick("min_free_disk_gb", args.min_free_disk_gb, DEFAULT_MIN_FREE_DISK_GB)),
        "seed": str(pick("seed", args.seed, "20261211")),
        "stage": str(pick("stage", args.stage, "")),
        "run_record": str(pick("run_record", args.run_record, "")),
        "check": bool(args.check or cfg.get("check", False)),
        "strict": bool(args.strict or cfg.get("strict", False)),
        "dry_run": bool(args.dry_run or cfg.get("dry_run", False)),
        "overwrite": bool(args.overwrite or cfg.get("overwrite", False)),
        "overwrite_mode": str(pick("overwrite_mode", args.overwrite_mode, "confirm")),
        "delete_raw_after_processing": bool(args.delete_raw_after_processing or cfg.get("delete_raw_after_processing", False)),
        "max_tw_companies": int(pick("max_tw_companies", args.max_tw_companies, 12)),
        "max_us_companies": int(pick("max_us_companies", args.max_us_companies, 9)),
        "tw_start_year": int(pick("tw_start_year", args.tw_start_year, 2004)),
        "max_runtime_seconds": int(pick("max_runtime_seconds", args.max_runtime_seconds, 2880)),
        "wave1_only": bool(args.wave1_only or cfg.get("wave1_only", False)),
        "skip_limited_apis": bool(args.skip_limited_apis or cfg.get("skip_limited_apis", False)),
        "us_exploration_stratum": str(pick("us_exploration_stratum", args.us_exploration_stratum, "")),
        "adaptive_splits": bool(args.adaptive_splits or cfg.get("adaptive_splits", False)),
        "locked_test_bookkeeping": bool(args.locked_test_bookkeeping or cfg.get("locked_test_bookkeeping", False)),
        "tw_test_mode": str(pick("tw_test_mode", args.tw_test_mode, "tw_test_a")),
        "us_locked_test_limit": int(pick("us_locked_test_limit", args.us_locked_test_limit, 12)),
        "stage6_action": str(pick("stage6_action", args.stage6_action, "")),
        "stage6_step": str(pick("stage6_step", args.stage6_step, "")),
        "stage6_workers": int(pick("stage6_workers", args.stage6_workers, 1)),
        "stage6_amend_reason": str(pick("stage6_amend_reason", args.stage6_amend_reason, "")),
        "allow_tw_detail_fetch_remaining": bool(args.allow_tw_detail_fetch_remaining or cfg.get("allow_tw_detail_fetch_remaining", False)),
        "pre_stage0_decisions": cfg.get("pre_stage0_decisions", {}),
        "frozen": bool(cfg.get("frozen", False)),
        "decisions": cfg.get("decisions", {}),
        "d02_preregistration": cfg.get("d02_preregistration"),
        **({k: str(cfg[k]) for k in ("gate1_parameters_v1_sha256", "gate1_parameters_v2_sha256", "gate1_parameters_v3_sha256", "gate1_parameters_v4_sha256", "gate1_parameters_v5_sha256") if k in cfg}),
        "_config_file": str(Path(args.config).resolve()) if args.config else "",
        "_max_us_companies_explicit": ("max_us_companies" in (explicit_cli_dests or ())) or ("max_us_companies" in cfg),
        "authorized_by_log_entries": (
            args.authorized_by_log_entries
            if (explicit_cli_dests is not None and "authorized_by_log_entries" in explicit_cli_dests)
            else cfg.get("authorized_by_log_entries", args.authorized_by_log_entries if args.authorized_by_log_entries else [])
        ),
    }
    validate_month_range(effective["start_month"], effective["end_month"])
    for non_neg_key in (
        "max_requests",
        "max_tw_companies",
        "max_us_companies",
        "max_runtime_seconds",
        "us_locked_test_limit",
    ):
        if effective[non_neg_key] < 0:
            raise ValueError(f"{non_neg_key} must be >= 0")
    if effective["tw_start_year"] < 1946:
        raise ValueError("tw_start_year must be >= 1946")
    if effective["max_bytes"] <= 0:
        raise ValueError("max_bytes must be > 0")
    if effective["min_free_disk_gb"] < 0.0:
        raise ValueError("min_free_disk_gb must be >= 0")
    if not effective["segments"]:
        raise ValueError(f"--segments is required; choose one or more from: {', '.join(ALL_SEGMENTS)}")
    unknown = [s for s in effective["segments"] if s not in ALL_SEGMENTS]
    if unknown:
        raise ValueError(f"Unknown segment(s): {', '.join(unknown)}")
    return effective


def dispatch_segment(segment_name, paths, config, argv, confirm_fn=None):
    """Dispatches one validated segment name to its handler."""
    if segment_name == "init-workspace":
        return run_init_workspace(paths, config, argv)
    if segment_name == "fetch-terms-and-check-registry":
        return run_fetch_terms_and_check_registry(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "test-endpoints":
        return run_test_endpoints(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "census-frame":
        return run_census_frame(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "census-measures":
        return run_census_measures(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "lock-splits":
        return run_lock_splits(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "draw-samples":
        if str(config.get("stage", "")).strip().lower() == "stage4":
            return run_draw_samples_stage4(paths, config, argv, confirm_fn=confirm_fn)
        return run_draw_samples(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "fetch-batch-1":
        return run_fetch_batch_1(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "align-entries":
        return run_align_entries(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "evaluate-value":
        if str(config.get("stage", "")).strip().lower() == "stage5":
            return run_stage5_evaluate_value(paths, config, argv, confirm_fn=confirm_fn)
        return run_evaluate_value(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "scale-up-fetch":
        return run_scale_up_fetch(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "analyze-gaps":
        return run_analyze_gaps(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "score-locked-test":
        st = str(config.get("stage", "")).strip().lower()
        if st == "stage6-tw-details":
            try:
                res = run_fetch_locked_test_tw_corporate_action_details(paths, config, argv)
            except LockViolationError as exc:
                print(f"refused\t{exc}")
                return 2
            if not config.get("dry_run", False) and isinstance(res, dict):
                for line in format_counts_as_label_value_lines(res):
                    print(line)
                return 1 if int(res.get("remaining", 0)) > 0 else 0
            return 0
        if st == "stage6-sequenced" or str(config.get("stage6_action") or "").strip():
            return run_open_and_score_stage6(paths, config, argv)
        return run_score_locked_test(paths, config, argv, confirm_fn=confirm_fn)
    if segment_name == "verify-pipeline":
        return run_verify_pipeline(paths, config, argv)
    if segment_name == "replay-run":
        return run_replay_run(paths, config, argv)
    if segment_name == "build-catalog":
        return run_build_catalog(paths, config, argv)
    if segment_name in GATED_STAGE_SPECS:
        return run_gated_stage(segment_name, paths, config, argv)
    raise ValueError(f"Unhandled segment: {segment_name}")


def main(argv=None, repo_root=None, confirm_fn=None):
    """CLI entry point returning integer exit code."""
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    parser = build_arg_parser()
    args = parser.parse_args(raw_argv)
    explicit_cli_dests = set(vars(build_arg_parser(suppress_defaults=True).parse_args(raw_argv)).keys())
    try:
        config = load_effective_config(args, explicit_cli_dests=explicit_cli_dests)
    except (ValueError, FileNotFoundError) as exc:
        print(f"refused\t{exc}", file=sys.stderr)
        return 2

    root = Path(repo_root).resolve() if repo_root is not None else find_repo_root(PIPELINE_DIR)
    paths = build_project_paths(root)
    prompt_fn = confirm_fn if confirm_fn is not None else (input if sys.stdin.isatty() else None)

    for segment_name in config["segments"]:
        try:
            code = dispatch_segment(segment_name, paths, config, raw_argv, confirm_fn=prompt_fn)
        except Exception as exc:
            if not config.get("dry_run", False):
                try:
                    write_error_run_record(
                        paths["run_records_dir"],
                        segment=segment_name,
                        argv=raw_argv,
                        seed_text=config.get("seed", "20261211"),
                        repo_root=root,
                        exit_code=1,
                        error_reason=f"{type(exc).__name__}: {exc}",
                    )
                except OSError:
                    pass
            raise
        if code != 0:
            if not config.get("dry_run", False) and not config.get("_error_record_written", False):
                try:
                    write_error_run_record(
                        paths["run_records_dir"],
                        segment=segment_name,
                        argv=raw_argv,
                        seed_text=config.get("seed", "20261211"),
                        repo_root=root,
                        exit_code=code,
                        error_reason=config.get("_last_error_reason") or f"Segment {segment_name!r} returned non-zero exit code {code}",
                        extra_summary=config.get("_last_error_details") if isinstance(config.get("_last_error_details"), dict) else None,
                    )
                except OSError:
                    pass
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())

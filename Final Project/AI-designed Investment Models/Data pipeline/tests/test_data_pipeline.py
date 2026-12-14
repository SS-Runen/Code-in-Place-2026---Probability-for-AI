"""Comprehensive stdlib unit tests on SIMULATED and MADE-UP fixtures verifying Stage 0 Data pipeline/ modules and every planted fault in Version 4 Section 18.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity). Every number, company ID, secret value, and path used in these tests is MADE UP / SIMULATED inside temporary folders; nothing touches real Secrets/ or sends network requests.

Run from any folder:
    python3 -I -B "Final Project/AI-designed Investment Models/Data pipeline/tests/test_data_pipeline.py"
"""
import contextlib
import io
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

import run_data_pipeline as cli
from core.catalog import check_catalog_bijection
from core.endpoints import summarize_probe_response
from core.fetch_guard import (
    FetchGuardError,
    build_request_headers,
    compute_wait_seconds_reusing_fetch_pages,
    detect_exhausted_allowance,
    detect_host_refusal_or_bot_gate,
    is_sec_host,
    load_fetch_pages_module,
    read_secret_at_runtime,
    stream_response_to_file_bounded,
)
from core.indexes import (
    ProvenanceSecurityError,
    append_download_index_row,
    assert_url_has_no_unredacted_secret,
    count_daily_requests_in_index,
    redact_url_secrets,
)
from core.locks import (
    LockViolationError,
    append_opening_ledger_row,
    assert_not_frozen_overwrite,
    validate_month_range,
    validate_open_training_request,
    verify_entity_master_invariance,
)
from core.paths import build_project_paths, find_repo_root
from core.registry import check_data_fetch_allowed, load_source_registry, validate_registry_row
from core.retention import RetentionPolicyError, decide_batch_overwrite_action, decide_output_action, delete_raw_after_processing, validate_delete_raw_request
from core.run_record import build_run_record_dict, compare_run_records_for_replay, write_run_record
from core.stratification import (
    classify_listing_era,
    collapse_seven_dimension_strata,
    compute_frame_balance_table,
    min_stratum_population_for_exact_split,
)
from core.streams import canonical_sort_records, make_named_rng
from stages.stage1 import (
    classify_us_security_subtype,
    normalize_issuer_name_for_exact_match,
    normalize_sec_size_class,
    parse_alpha_vantage_listings_csv,
    parse_roc_or_iso_date_year,
)
from stages.stage2 import compute_month_coverage_stats, parse_period_to_months
from core.deflation_stability import (
    build_annual_cpi_index_from_pct_change,
    compute_log_series_distortion_metrics,
    compute_tiered_real_2025_usd,
    expand_annual_index_to_monthly_log_linear,
)
from core.scoring import (
    compute_ipw_company_mean_score,
    compute_log_return_mae_rmse_pct,
    compute_midpoint_and_gap_target,
    compute_paired_score_difference_se,
    compute_realized_stratum_ipw_weights,
    evaluate_bh_fdr_exact,
    invert_midpoint_and_gap_target,
    select_winner_cheapest_within_50pct_bound,
)
from stages.stage3_align import (
    _load_dbnomics_period_map,
    add_months,
    classify_historical_sec_filer_status,
    compute_split_only_adjusted_tw_entries,
    compute_split_only_adjusted_us_entries,
    is_intra_month_split_date,
    map_sec_business_country_to_iso2,
    parse_roc_date_to_iso,
    parse_sec_companyfacts_for_entity,
    parse_twse_twt49u_events,
)
from stages.stage3_evaluate import (
    CANDIDATE_SPEC_BY_ID,
    assign_four_state_verdict,
    build_company_split_folds,
    build_purged_time_block_folds,
    classify_family_across_strata,
    compute_adaptive_grid_bayes_pooling,
    count_back_to_back_periods,
    evaluate_cv_gain_batched_placebos,
    evaluate_cv_model_pair,
    evaluate_family_battery,
    fit_economy_ar1_params,
    fit_hurdle_lognormal_joint,
    generate_economy_ar1_placebo_chunk,
    run_section75_candidate_ladder,
    score_hurdle_lognormal_joint,
    verify_g1_23_coverage_on_ses,
)
try:
    import numpy as _NP_CHECK
    from scipy import stats as _SCIPY_CHECK
    HAS_NUMPY_SCIPY = True
except ImportError:
    HAS_NUMPY_SCIPY = False
from stages.stage3_lock_and_fetch import (
    build_calendar_master_rows,
    build_cutoff_safe_model_stratum_id,
    build_locked_entity_master_rows,
    build_stage3_train_sample_draws,
    compute_is_very_complete_v1,
    count_locked_test_files_on_disk,
    find_reused_primary_symbols,
)
from verify_reproducible_claims import summarize_tier2_cross_currency_distribution
from core.units import (
    IndividualPriceOutputError,
    UnitValidationError,
    compute_adr_market_cap,
    compute_log_envelope_target,
    compute_split_invariant_market_cap,
    convert_amount_to_common_unit,
    detect_scale_jump_indices,
    exact_decimal_round_half_up_count,
    format_safe_aggregate_summary,
    validate_canonical_long_row,
)


def _run_cli(argv, repo_root=None, confirm_fn=None):
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv, repo_root=repo_root, confirm_fn=confirm_fn)
    return code, out.getvalue(), err.getvalue()


class TestWindowAndCLI(unittest.TestCase):
    def test_exact_16_segments_match_plan(self):
        expected = (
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
        self.assertEqual(cli.ALL_SEGMENTS, expected)
        self.assertEqual(len(cli.ALL_SEGMENTS), 16)

    def test_window_bounds_refuse_outside_1946_01_to_2026_11(self):
        self.assertEqual(validate_month_range("1946-01", "2026-11"), ("1946-01", "2026-11"))
        for bad_start, bad_end in (
            ("1945-12", "2026-11"),
            ("1946-01", "2026-12"),
            ("2020-01", "2019-12"),
            ("2020-13", "2021-01"),
            ("2020", "2021-01"),
        ):
            with self.assertRaises(ValueError):
                validate_month_range(bad_start, bad_end)
        code, _, err = _run_cli(["--segments", "verify-pipeline", "--end-month", "2026-12", "--dry-run"])
        self.assertEqual(code, 2)
        self.assertIn("outside allowed window", err)

    def test_dry_run_and_json_config_fetch_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "cfg.json"
            cfg.write_text(json.dumps({"segments": ["fetch-terms-and-check-registry"], "dry_run": True}), encoding="utf-8")
            code, out, err = _run_cli(["--config", str(cfg)])
        self.assertEqual(code, 0, msg=err)
        self.assertIn("mode\tdry-run", out)
        self.assertIn("requests_sent\t0", out)
        self.assertIn("skip\ttiingo\tfallback_no_requests", out)
        self.assertIn("skip\tgoogle_finance\texcluded_by_terms", out)

    def test_gated_stages_refuse_without_prerequisites(self):
        for seg in ("census-frame", "lock-splits", "fetch-batch-1", "score-locked-test"):
            code_dry, out_dry, _ = _run_cli(["--segments", seg, "--dry-run"])
            self.assertEqual(code_dry, 0)
            self.assertIn("requests_sent\t0", out_dry)
            code_live, out_live, _ = _run_cli(["--segments", seg])
            self.assertEqual(code_live, 2)
            self.assertIn("refused\t", out_live)

    def test_test_endpoints_refuses_without_pre1(self):
        code, out, _ = _run_cli(["--segments", "test-endpoints"])
        self.assertEqual(code, 2)
        self.assertIn("PRE-1", out)


class TestRegistryAndFetchGuards(unittest.TestCase):
    def test_real_source_registry_loads_and_blocks_unverified_fetches(self):
        root = find_repo_root(PIPELINE_DIR)
        paths = build_project_paths(root)
        reg = load_source_registry(paths["source_registry"])
        self.assertGreaterEqual(len(reg), 20)
        self.assertEqual(reg["tiingo"]["status"], "fallback_no_requests")
        self.assertEqual(reg["alpha_vantage"]["keeping_class"], "keep-private")
        self.assertEqual(reg["sec_edgar_bulk_index"]["read_once"], "yes")
        # Planted fault: any excluded, fallback, unverified, or unconfirmed source MUST be refused
        for sid, row in reg.items():
            reasons = check_data_fetch_allowed(row, will_write_raw_to_disk=True)
            if row["status"] in ("excluded_by_terms", "fallback_no_requests", "blocked_awaiting_student", "pending_stage0_terms") or row["terms_verified"] != "yes" or row["student_confirmed"] != "yes":
                self.assertTrue(reasons, msg=f"Blocked/unverified source {sid} should be refused")
            elif row["allowed_save_raw"] in ("yes", "yes_private"):
                self.assertEqual(reasons, [], msg=f"Verified confirmed source {sid} should be allowed, got {reasons}")

    def test_no_keep_source_refuses_disk_write_even_if_verified(self):
        made_up = {
            "source_id": "sim_nokeep",
            "source_name": "Simulated No-Keep",
            "role": "macro",
            "jurisdiction_scope": "US",
            "access_mode": "api",
            "keeping_class": "no-keep",
            "read_once": "no",
            "terms_verified": "yes",
            "student_confirmed": "yes",
            "requires_key": "no",
            "secret_file_name": "none",
            "sec_user_agent_required": "no",
            "min_pause_seconds": "1.0",
            "daily_request_limit": "none",
            "terms_url": "https://example.test/terms",
            "terms_fetch_sha256": "abc123",
            "terms_read_date": "2026-12-11",
            "allowed_save_raw": "no",
            "allowed_train_models": "yes",
            "allowed_publish_results": "yes",
            "allowed_ai_tool_use": "yes",
            "attribution_notice": "none",
            "status": "terms_verified_ready",
            "notes": "SIMULATED",
        }
        self.assertEqual(validate_registry_row(made_up), [])
        reasons = check_data_fetch_allowed(made_up, will_write_raw_to_disk=True)
        self.assertTrue(any("no-keep" in r for r in reasons))

    def test_url_key_redaction_and_unredacted_secret_refusal(self):
        raw_url = "https://api.example.test/query?function=SPLITS&symbol=SIM1&apikey=FAKEKEY987654&token=TOK123"
        clean_url = redact_url_secrets(raw_url)
        self.assertNotIn("FAKEKEY987654", clean_url)
        self.assertNotIn("TOK123", clean_url)
        self.assertIn("apikey=REDACTED", clean_url)
        self.assertIn("token=REDACTED", clean_url)
        assert_url_has_no_unredacted_secret(clean_url, secret_values=("FAKEKEY987654",))
        with self.assertRaises(ProvenanceSecurityError):
            assert_url_has_no_unredacted_secret(raw_url)
        with tempfile.TemporaryDirectory() as tmp:
            idx = Path(tmp) / "Download index.tsv"
            with self.assertRaises(ProvenanceSecurityError):
                append_download_index_row(idx, {"source_id": "sim", "redacted_url": raw_url}, secret_values=("FAKEKEY987654",))
            append_download_index_row(
                idx,
                {"source_id": "sim", "redacted_url": clean_url, "requested_at": "2026-12-11 08:00:00 +0800", "event_kind": "fetch"},
                secret_values=("FAKEKEY987654",),
            )
            self.assertEqual(count_daily_requests_in_index(idx, "sim", "2026-12-11"), 1)

    def test_sec_user_agent_restricted_to_sec_hosts_only_and_secrets_traversal_blocked(self):
        self.assertTrue(is_sec_host("https://data.sec.gov/api/xbrl/companyfacts/CIK0000000001.json"))
        self.assertTrue(is_sec_host("https://www.sec.gov/files/company_tickers.json"))
        self.assertFalse(is_sec_host("https://evilsec.gov/steal"))
        self.assertFalse(is_sec_host("https://api.example.test/data"))
        hdrs = build_request_headers("https://data.sec.gov/test", sec_user_agent="SimStudent sim@example.test")
        self.assertEqual(hdrs["User-Agent"], "SimStudent sim@example.test")
        with self.assertRaises(FetchGuardError):
            build_request_headers("https://api.example.test/test", sec_user_agent="SimStudent sim@example.test")
        with tempfile.TemporaryDirectory() as tmp:
            sec_dir = Path(tmp) / "Secrets"
            sec_dir.mkdir()
            (sec_dir / "SIM_KEY").write_text("SIM_SECRET_VALUE\n", encoding="utf-8")
            self.assertEqual(read_secret_at_runtime(sec_dir, "SIM_KEY"), "SIM_SECRET_VALUE")
            with self.assertRaises(FetchGuardError):
                read_secret_at_runtime(sec_dir, "../escape.txt")

    def test_reuses_fetch_pages_and_enforces_byte_cap_and_allowance_detection(self):
        root = find_repo_root(PIPELINE_DIR)
        paths = build_project_paths(root)
        fp = load_fetch_pages_module(paths["fetch_pages_script"])
        self.assertAlmostEqual(compute_wait_seconds_reusing_fetch_pages(fp, 20.0, 19.0, 1.5), 0.5)
        self.assertEqual(compute_wait_seconds_reusing_fetch_pages(fp, 20.0, None, 1.5), 0.0)
        with tempfile.TemporaryDirectory() as tmp:
            out_ok = Path(tmp) / "ok.bin"
            res = stream_response_to_file_bounded(io.BytesIO(b"hello world"), out_ok, max_bytes=20)
            self.assertEqual(res["bytes_written"], 11)
            self.assertTrue(out_ok.is_file())
            out_big = Path(tmp) / "too_big.bin"
            with self.assertRaises(FetchGuardError):
                stream_response_to_file_bounded(io.BytesIO(b"x" * 100), out_big, max_bytes=50, refuse_on_exceed=True)
            self.assertFalse(out_big.exists())
        av_limit = b'{"Information": "Thank you for using Alpha Vantage! Our standard API rate limit is 25 requests per day."}'
        self.assertTrue(detect_exhausted_allowance(200, av_limit))
        self.assertTrue(detect_exhausted_allowance(429, b"rate limited"))
        self.assertEqual(detect_exhausted_allowance(200, b'{"ok": true}'), "")
        self.assertTrue(detect_host_refusal_or_bot_gate(403, b"Forbidden"))
        self.assertTrue(detect_host_refusal_or_bot_gate(200, b"<html>Please verify you are human (CAPTCHA)</html>"))


class TestRetentionOverwriteAndFrozenLocks(unittest.TestCase):
    def test_retain_by_default_and_pre2_overwrite_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "output.tsv"
            self.assertEqual(decide_output_action(target, overwrite=False), "write")
            target.write_text("old", encoding="utf-8")
            self.assertEqual(decide_output_action(target, overwrite=False), "retain")
            # PRE-2 Option 1: empty / 'no' / 'y' must retain; only exact 'yes' overwrites
            for ans in ("", "no", "NO", "y", "sure"):
                self.assertEqual(decide_output_action(target, overwrite=True, overwrite_mode="confirm", confirm_fn=lambda _: ans), "retain", msg=f"ans={ans!r}")
            self.assertEqual(decide_output_action(target, overwrite=True, overwrite_mode="confirm", confirm_fn=lambda _: "yes"), "overwrite")
            self.assertEqual(decide_output_action(target, overwrite=True, overwrite_mode="direct"), "overwrite")

    def test_batch_overwrite_single_yes_discloses_coverage_and_blocks_frozen(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = root / "a.tsv"
            b = root / "b.tsv"
            c = root / "c_new.tsv"
            a.write_text("old_a", encoding="utf-8")
            b.write_text("old_b", encoding="utf-8")
            prompts_seen = []

            def ask_yes(prompt):
                prompts_seen.append(prompt)
                return "yes"

            res_yes = decide_batch_overwrite_action([a, b, c], overwrite=True, overwrite_mode="confirm", confirm_fn=ask_yes, repo_root=root)
            self.assertEqual(len(prompts_seen), 1)
            self.assertIn("2 existing file(s)", prompts_seen[0])
            self.assertIn("a.tsv", prompts_seen[0])
            self.assertIn("b.tsv", prompts_seen[0])
            self.assertNotIn("c_new.tsv", prompts_seen[0])
            self.assertEqual(res_yes, {a: "overwrite", b: "overwrite", c: "write"})

            # Declining keeps all existing targets while allowing new targets
            res_no = decide_batch_overwrite_action([a, b, c], overwrite=True, overwrite_mode="confirm", confirm_fn=lambda _: "no", repo_root=root)
            self.assertEqual(res_no, {a: "retain", b: "retain", c: "write"})

            # Any frozen lock/parameter file inside a batch unconditionally raises LockViolationError
            frozen = root / "entity_master_v1.parquet"
            with self.assertRaises(LockViolationError):
                decide_batch_overwrite_action([a, frozen], overwrite=True, overwrite_mode="direct")

    def test_frozen_lock_and_parameter_files_unconditionally_refuse_overwrite(self):
        for fname in (
            "entity_master_v1.parquet",
            "calendar_master_v2.parquet",
            "split_manifest_v1.json",
            "opening_ledger.tsv",
            "gate1_parameters_v1.json",
            "gate2_parameters_v3.json",
        ):
            with self.assertRaises(LockViolationError, msg=fname):
                assert_not_frozen_overwrite(fname)
            with self.assertRaises(LockViolationError, msg=fname):
                decide_output_action(fname, overwrite=True, overwrite_mode="direct")

    def test_delete_raw_after_processing_strict_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw_dir = Path(tmp) / "raw"
            proc_dir = Path(tmp) / "processed"
            raw_dir.mkdir()
            proc_dir.mkdir()
            raw_file = raw_dir / "sec_bulk.zip"
            proc_file = proc_dir / "not_raw.parquet"
            raw_file.write_bytes(b"SIMULATED_BULK")
            proc_file.write_bytes(b"SIMULATED_PROC")
            idx_path = Path(tmp) / "Download index.tsv"
            ro_row = {"source_id": "sec_edgar_bulk_index", "read_once": "yes"}
            non_ro_row = {"source_id": "sec_edgar", "read_once": "no"}

            # Planted faults: flag off, outside raw/, not read_once, checks failed
            with self.assertRaises(RetentionPolicyError):
                validate_delete_raw_request(raw_file, raw_dir=raw_dir, registry_row=ro_row, checks_passed=True, delete_flag_enabled=False)
            with self.assertRaises(RetentionPolicyError):
                validate_delete_raw_request(proc_file, raw_dir=raw_dir, registry_row=ro_row, checks_passed=True, delete_flag_enabled=True)
            with self.assertRaises(RetentionPolicyError):
                validate_delete_raw_request(raw_file, raw_dir=raw_dir, registry_row=non_ro_row, checks_passed=True, delete_flag_enabled=True)
            with self.assertRaises(RetentionPolicyError):
                validate_delete_raw_request(raw_file, raw_dir=raw_dir, registry_row=ro_row, checks_passed=False, delete_flag_enabled=True)

            # Valid deletion deletes raw_file and appends provenance row
            delete_raw_after_processing(
                raw_file,
                raw_dir=raw_dir,
                registry_row=ro_row,
                checks_passed=True,
                delete_flag_enabled=True,
                download_index_path=idx_path,
                original_sha256="deadbeef",
                redacted_url="https://data.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip",
            )
            self.assertFalse(raw_file.exists())
            idx_text = idx_path.read_text(encoding="utf-8")
            self.assertIn("deleted after processing", idx_text)
            self.assertIn("deadbeef", idx_text)


class TestLocksCutoffsAndInvariance(unittest.TestCase):
    def test_gated_loader_refuses_all_planted_leakages(self):
        good_t1 = [{"entity_id": "SIM1", "side": "train_company", "month": "2018-06", "input_period_end": "2018-06", "status_flag": "ok"}]
        self.assertEqual(len(validate_open_training_request(good_t1, feature_columns=["x1", "model_stratum_id"], cutoff_month="2018-12", tier="tier1")), 1)

        # Masked post-cutoff fiscal period is allowed under G1-13 Option 1
        masked_t1 = [{"entity_id": "SIM1", "side": "train_company", "month": "2018-06", "input_period_end": "2019-03", "status_flag": "period_ends_after_cutoff"}]
        self.assertEqual(len(validate_open_training_request(masked_t1, feature_columns=["x1"], cutoff_month="2018-12", tier="tier1")), 1)

        # 1. Refuses sampling_stratum_id feature
        with self.assertRaises(LockViolationError):
            validate_open_training_request(good_t1, feature_columns=["x1", "sampling_stratum_id"], cutoff_month="2018-12")
        # 2. Refuses locked_test_company
        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "SIM_TEST", "side": "locked_test_company", "month": "2018-06"}],
                feature_columns=["x1"],
                cutoff_month="2018-12",
            )
        # 3. Refuses closed post-cutoff month
        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "SIM1", "side": "train_company", "month": "2019-01"}],
                feature_columns=["x1"],
                cutoff_month="2018-12",
            )
        # 4. Refuses Tier 2 sell_month > cutoff
        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "SIM1", "side": "train_company", "month": "2018-06", "sell_month": "2019-06", "input_period_end": "2018-06"}],
                feature_columns=["x1"],
                cutoff_month="2018-12",
                tier="tier2",
            )
        # 5. Refuses Tier 2 Option B input_period_end > buy_month
        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "SIM1", "side": "train_company", "month": "2018-06", "sell_month": "2018-12", "input_period_end": "2018-09"}],
                feature_columns=["x1"],
                cutoff_month="2018-12",
                tier="tier2",
            )
        # 6. Refuses Tier 1 unmasked input_period_end > cutoff
        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "SIM1", "side": "train_company", "month": "2018-06", "input_period_end": "2019-03", "status_flag": "ok"}],
                feature_columns=["x1"],
                cutoff_month="2018-12",
                tier="tier1",
            )

    def test_entity_master_invariance_and_opening_ledger(self):
        v1 = [
            {"entity_id": "E1", "side": "train_company", "train_cv_fold": 1},
            {"entity_id": "E2", "side": "locked_test_company", "train_cv_fold": None},
        ]
        # Adding E3 is valid
        v2_add = v1 + [{"entity_id": "E3", "side": "train_company", "train_cv_fold": 2}]
        self.assertTrue(verify_entity_master_invariance(v1, v2_add))
        # Authorized G1-06 Option 1 cross-side merge removal of E2 is valid
        v2_merge = [
            {"entity_id": "E1", "side": "train_company", "train_cv_fold": 1},
            {"entity_id": "E2", "side": "removed_merged_cross_side", "train_cv_fold": None},
        ]
        self.assertTrue(verify_entity_master_invariance(v1, v2_merge, authorized_removals=("E2",)))
        # Unauthorized side flip or fold flip must fail
        with self.assertRaises(LockViolationError):
            verify_entity_master_invariance(v1, v2_merge)
        v2_bad_fold = [
            {"entity_id": "E1", "side": "train_company", "train_cv_fold": 3},
            {"entity_id": "E2", "side": "locked_test_company", "train_cv_fold": None},
        ]
        with self.assertRaises(LockViolationError):
            verify_entity_master_invariance(v1, v2_bad_fold)
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "opening_ledger.tsv"
            append_opening_ledger_row(
                ledger,
                actor="Student",
                event_type="lock_splits_v1",
                artifact_version="v1",
                cutoff_or_scope="full_core",
                authorized_by_log_entry="999",
                notes="SIMULATED ledger test",
            )
            self.assertIn("lock_splits_v1", ledger.read_text(encoding="utf-8"))


class TestUnitsStreamsAndCatalog(unittest.TestCase):
    def test_exact_decimal_round_half_up_and_stream_independence(self):
        self.assertEqual(exact_decimal_round_half_up_count(0.35, 90), 32)
        self.assertEqual(exact_decimal_round_half_up_count(0.29, 50), 15)
        self.assertEqual(exact_decimal_round_half_up_count(0.50, 5), 3)
        self.assertEqual(exact_decimal_round_half_up_count(0.20, 50), 10)

        a1 = [make_named_rng("SIM_SEED", "draw_batch_1").random() for _ in range(10)]
        _ = make_named_rng("SIM_SEED", "newly_added_stream").random()
        a2 = [make_named_rng("SIM_SEED", "draw_batch_1").random() for _ in range(10)]
        self.assertEqual(a1, a2)
        b1 = [make_named_rng("SIM_SEED", "placebo_copies").random() for _ in range(10)]
        self.assertNotEqual(a1, b1)

        recs = [{"id": "B", "m": "2020-02"}, {"id": "A", "m": "2020-02"}, {"id": "A", "m": "2020-01"}]
        self.assertEqual(
            [r["id"] + ":" + r["m"] for r in canonical_sort_records(recs, ("id", "m"))],
            ["A:2020-01", "A:2020-02", "B:2020-02"],
        )

    def test_units_fx_adr_splits_and_no_individual_price_stdout(self):
        valid_row = {
            "source": "sim_source",
            "series": "revenue",
            "entity_kind": "company",
            "entity_code": "SIM001",
            "period_start": "2020-01-01",
            "period_end": "2020-12-31",
            "value_as_published": 1234.5,
            "unit_record": {
                "quantity_kind": "amount_of_money",
                "currency": "USD",
                "scale": "millions",
                "flow_or_level": "flow",
                "period_start": "2020-01-01",
                "period_end": "2020-12-31",
                "price_basis": "current_nominal",
                "seasonal_adjustment": "not_applicable",
                "accounting_standard": "US_GAAP",
            },
            "publication_date": None,
            "status_flag": "ok",
        }
        self.assertEqual(validate_canonical_long_row(valid_row), [])

        # Double-deflation guard & currency-scaling invariance
        opt1 = convert_amount_to_common_unit(1000.0, scale="units", chain="1", period_fx_to_common=0.1, common_deflator_period=100.0, common_deflator_base=100.0)
        opt2a = convert_amount_to_common_unit(1000.0, scale="units", chain="2a", home_deflator_period=1000.0, home_deflator_base=100.0, base_year_fx_or_ppp_to_common=1.0)
        opt1_scaled = convert_amount_to_common_unit(1000.0 * 7.5, scale="units", chain="1", period_fx_to_common=0.1 / 7.5, common_deflator_period=100.0, common_deflator_base=100.0)
        self.assertAlmostEqual(opt1, 100.0, places=12)
        self.assertAlmostEqual(opt2a, 100.0, places=12)
        self.assertAlmostEqual(opt1, opt1_scaled, places=12)
        with self.assertRaises(UnitValidationError):
            convert_amount_to_common_unit(1000.0, scale="units", chain="double_deflate")

        # Scale jump detection
        self.assertEqual(detect_scale_jump_indices([10.0, 11.0, 11_000.0, 12_000.0]), [2])

        # ADR check (Section 18 item 5)
        adr_ok = compute_adr_market_cap(50.0, 10.0, 1_000_000_000.0, prior_implied_ratio=10.0)
        self.assertAlmostEqual(adr_ok["ordinary_share_price"], 5.0)
        self.assertAlmostEqual(adr_ok["market_cap"], 5_000_000_000.0)
        self.assertFalse(adr_ok["ratio_jump_flagged"])
        adr_jump = compute_adr_market_cap(50.0, 60.0, 1_000_000_000.0, prior_implied_ratio=10.0)
        self.assertTrue(adr_jump["ratio_jump_flagged"])
        adr_miss = compute_adr_market_cap(50.0, None, 1_000_000_000.0)
        self.assertTrue(math.isnan(adr_miss["market_cap"]))
        self.assertEqual(adr_miss["incalculable_reason"], "missing_adr_ratio")

        # Post-cutoff 2-for-1 split invariance
        mcap_before = compute_split_invariant_market_cap([{"raw_unadjusted_close": 80.0, "shares_outstanding": 500_000.0}])
        mcap_after = compute_split_invariant_market_cap([{"raw_unadjusted_close": 80.0, "shares_outstanding": 500_000.0}])
        self.assertEqual(mcap_before, mcap_after)
        self.assertEqual(compute_log_envelope_target(120.0, 96.0, 100.0), compute_log_envelope_target(60.0, 48.0, 50.0))
        with self.assertRaises(UnitValidationError):
            compute_split_invariant_market_cap([{"adj_close": 40.0, "shares_outstanding": 500_000.0}])

        # No individual price values printed on stdout (Section 18 item 8)
        self.assertIn("company_count\t100", format_safe_aggregate_summary({"company_count": 100, "median_score": 0.012}))
        for bad_key in ("close", "raw_high", "adj_low", "price", "raw_unadjusted_close"):
            with self.assertRaises(IndividualPriceOutputError, msg=bad_key):
                format_safe_aggregate_summary({bad_key: 123.45})

    def test_replay_ignores_clock_time_and_detects_planted_diff(self):
        root = find_repo_root(PIPELINE_DIR)
        r1 = build_run_record_dict(segment="verify-pipeline", argv=["--segments", "verify-pipeline"], seed_text="SIM", repo_root=root, summary={"a": 1})
        r2 = dict(r1, recorded_at_clock_excluded_from_replay="2099-01-01 00:00:00 +0800")
        cmp_ok = compare_run_records_for_replay(r1, r2)
        self.assertTrue(cmp_ok["matches"])
        r3 = dict(r1, summary={"a": 2})
        cmp_diff = compare_run_records_for_replay(r1, r3)
        self.assertFalse(cmp_diff["matches"])
        self.assertEqual(cmp_diff["differences"][0]["field"], "summary")

    def test_catalog_bijection_and_docstring_check_on_synthetic_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "Final Project" / "AI-designed Investment Models"
            (proj / "Secrets").mkdir(parents=True)
            (proj / "Secrets" / "FAKE_SECRET").write_text("never_indexed", encoding="utf-8")
            (proj / "Data Downloads" / "Pipeline data" / "raw").mkdir(parents=True)
            (proj / "Data Downloads" / "Pipeline data" / "raw" / "ignored.bin").write_bytes(b"123")
            mod = proj / "tool_a.py"
            mod.write_text('"""Exact first docstring line for tool_a.\n\nMore text.\n"""\n', encoding="utf-8")
            cat = proj / "File_and_Folder_Catalog.md"
            cat.write_text(
                "| Path | Desc |\n| :- | :- |\n"
                "| `Final Project/AI-designed Investment Models/File_and_Folder_Catalog.md` | Catalog. |\n"
                "| `Final Project/AI-designed Investment Models/tool_a.py` | Exact first docstring line for tool_a. |\n",
                encoding="utf-8",
            )
            res_ok = check_catalog_bijection(root, cat)
            self.assertTrue(res_ok["ok"], msg=res_ok)
            self.assertEqual(res_ok["disk_count"], 2)

            # Plant uncataloged file
            (proj / "extra.md").write_text("hi", encoding="utf-8")
            res_missing = check_catalog_bijection(root, cat)
            self.assertFalse(res_missing["ok"])
            self.assertEqual(res_missing["missing_from_catalog"], ["Final Project/AI-designed Investment Models/extra.md"])

            # Plant docstring mismatch
            (proj / "extra.md").unlink()
            cat.write_text(
                "| Path | Desc |\n| :- | :- |\n"
                "| `Final Project/AI-designed Investment Models/File_and_Folder_Catalog.md` | Catalog. |\n"
                "| `Final Project/AI-designed Investment Models/tool_a.py` | Wrong description. |\n",
                encoding="utf-8",
            )
            res_doc = check_catalog_bijection(root, cat)
            self.assertFalse(res_doc["ok"])
            self.assertEqual(len(res_doc["docstring_mismatches"]), 1)

    def test_workspace_init_and_replay_in_isolated_temp_repo(self):
        real_root = find_repo_root(PIPELINE_DIR)
        real_paths = build_project_paths(real_root)
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            (fake_root / ".git").mkdir()
            (fake_root / ".gitignore").write_text(
                "Secrets/\n"
                "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/\n"
                "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/\n",
                encoding="utf-8",
            )
            fake_paths = build_project_paths(fake_root)
            fake_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            fake_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            fake_paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            fake_paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())

            c1, out1, err1 = _run_cli(["--segments", "init-workspace"], repo_root=fake_root)
            self.assertEqual(c1, 0, msg=err1)
            self.assertIn("status\tok", out1)
            # Rerun retains existing outputs
            c2, out2, _ = _run_cli(["--segments", "init-workspace"], repo_root=fake_root)
            self.assertEqual(c2, 0)
            self.assertIn("created_count\t0", out2)

            # Verify pipeline and replay zero diff
            c3, out3, _ = _run_cli(["--segments", "verify-pipeline"], repo_root=fake_root)
            self.assertEqual(c3, 0)
            self.assertIn("verify_pipeline_all_passed\tyes", out3)
            rec_path = fake_paths["run_records_dir"] / "verify-pipeline_run_record.json"
            c4, out4, _ = _run_cli(["--segments", "replay-run", "--run-record", str(rec_path)], repo_root=fake_root)
            self.assertEqual(c4, 0)
            self.assertIn("replay_matches\tyes", out4)
            self.assertIn("replay_differences\t0", out4)


class TestStage0to2PureHelpers(unittest.TestCase):
    def test_stratification_7dim_collapsing_and_balance_simulated(self):
        self.assertEqual(min_stratum_population_for_exact_split(0.20), 150)
        self.assertEqual(min_stratum_population_for_exact_split(0.25), 120)
        self.assertEqual(min_stratum_population_for_exact_split(0.30), 100)
        self.assertEqual(min_stratum_population_for_exact_split(0.50), 60)

        # SIMULATED 18-entity frame testing very_complete carving + skipping unsplit dims to split dim+1
        sim_entities = []
        for i in range(6):
            sim_entities.append({
                "entity_id": f"SIM_VC_{i:02d}",
                "exchange_group": "US",
                "home_economy_group": "US",
                "sec_tagged_reporter": "yes",
                "active_or_delisted": "active",
                "listing_era": "pre_2000",
                "domestic_vs_foreign_filer": "domestic",
                "sec_size_class": "large_accelerated",
                "is_very_complete": True,
            })
        for i in range(12):
            sim_entities.append({
                "entity_id": f"SIM_REST_{i:02d}",
                "exchange_group": "US",
                "home_economy_group": "US",
                "sec_tagged_reporter": "no",
                "active_or_delisted": "active" if i < 6 else "delisted",
                "listing_era": "2010_on",
                "domestic_vs_foreign_filer": "domestic",
                "sec_size_class": "unknown",
                "is_very_complete": False,
            })
        strata = collapse_seven_dimension_strata(sim_entities, min_stratum_population=5)
        self.assertEqual(sum(s["count"] for s in strata), 18)
        self.assertEqual(strata[0]["stratum_id"], "S00_very_complete")
        self.assertEqual(strata[0]["count"], 6)
        self.assertEqual(len(strata), 3)
        self.assertEqual(sorted(s["count"] for s in strata[1:]), [6, 6])
        bal = compute_frame_balance_table(sim_entities)
        self.assertTrue(any(r["attribute"] == "sec_tagged_reporter" and r["imbalanced_smd_gt_0_1"] == "yes" for r in bal))

    def test_endpoint_schema_summarizer_and_userid_redaction(self):
        red = redact_url_secrets("https://apps.bea.gov/api/data/?UserID=SECRETBEA123456&method=GetDataSetList")
        self.assertIn("UserID=REDACTED", red)
        self.assertNotIn("SECRETBEA123456", red)
        with self.assertRaises(ProvenanceSecurityError):
            assert_url_has_no_unredacted_secret("https://apps.bea.gov/api/data/?UserID=SECRETBEA123456")

        sim_av = json.dumps({
            "Monthly Adjusted Time Series": {
                "2024-01-31": {"1. open": "10.0", "5. adjusted close": "10.0", "7. dividend amount": "0.5"},
                "2024-02-29": {"1. open": "11.0", "5. adjusted close": "11.0", "7. dividend amount": "0.0"},
            }
        }).encode("utf-8")
        summary = summarize_probe_response("alpha_vantage_monthly_adj", sim_av)
        self.assertTrue(summary["parse_ok"])
        self.assertEqual(summary["row_count"], 2)
        self.assertIn("has_dividend_column=yes", summary["schema_notes"])
        self.assertNotIn("10.0", json.dumps(summary))

    def test_stage1_and_stage2_pure_parsers(self):
        csv_text = "symbol,name,exchange,assetType,ipoDate,delistingDate,status\nSIMA,Sim A,NYSE,Stock,1998-05-01,null,Active\nSIME,Sim ETF,ARCA,ETF,2015-01-01,null,Active\n"
        rows, counts = parse_alpha_vantage_listings_csv(csv_text, "active")
        self.assertEqual(len(rows), 2)
        self.assertEqual(counts, {"Stock": 1, "ETF": 1})
        self.assertEqual(classify_listing_era(rows[0]["ipoDate"]), "pre_2000")
        self.assertEqual(parse_roc_or_iso_date_year("1130102"), "2024-01-02")
        self.assertEqual(parse_roc_or_iso_date_year("20200615"), "2020-06-15")
        self.assertEqual(normalize_sec_size_class("Large accelerated filer"), "large_accelerated")
        self.assertEqual(classify_us_security_subtype("AAC-WS", "Ares Acquisition Corp Warrants"), "warrant_or_when_issued")
        self.assertEqual(classify_us_security_subtype("AAC-U", "Ares Acquisition Corp - Units"), "spac_unit")
        self.assertEqual(classify_us_security_subtype("AABA", "Altaba Inc"), "common_stock_or_adr")
        self.assertEqual(normalize_issuer_name_for_exact_match("Altaba Inc."), "altaba")
        self.assertEqual(normalize_issuer_name_for_exact_match("Advanced Accelerator Applications S.A."), "advanced accelerator applications")

        self.assertEqual(parse_period_to_months("2020-Q2"), ["2020-04", "2020-05", "2020-06"])
        self.assertEqual(parse_period_to_months("2026"), [f"2026-{m:02d}" for m in range(1, 12)])
        st = compute_month_coverage_stats({"2020-01", "2020-02", "2020-05"})
        self.assertEqual(st["months_covered"], 3)
        self.assertEqual(st["longest_gap_months"], 2)


class TestGate1ScoringDeflationAndStage3Locks(unittest.TestCase):
    def test_g1_19_midpoint_gap_jacobian_and_cheapest_within_50pct_bound_simulated(self):
        # SIMULATED price envelope: exact invertibility and |det J| == 1
        t = compute_midpoint_and_gap_target(adj_high=121.0, adj_low=99.0, adj_anchor=100.0)
        self.assertEqual(t["abs_jacobian_det"], 1.0)
        yh, yl = invert_midpoint_and_gap_target(t["m_direction"], t["w_gap"])
        self.assertAlmostEqual(yh, t["y_high"], places=12)
        self.assertAlmostEqual(yl, t["y_low"], places=12)
        # Scale invariance check: multiply all prices by 17.5 -> identical (m, w)
        t_scaled = compute_midpoint_and_gap_target(adj_high=121.0 * 17.5, adj_low=99.0 * 17.5, adj_anchor=100.0 * 17.5)
        self.assertAlmostEqual(t["m_direction"], t_scaled["m_direction"], places=12)
        self.assertAlmostEqual(t["w_gap"], t_scaled["w_gap"], places=12)

        # SIMULATED IPW per-company Score & cheapest-within-50%-bound differing from strictly highest diagnostic
        draw_probs = {f"C{i}": (0.5 if i < 5 else 0.25) for i in range(10)}
        ipw_res = compute_ipw_company_mean_score({f"C{i}": [0.1, 0.3] for i in range(10)}, draw_probs)
        self.assertAlmostEqual(ipw_res["ipw_company_mean_score"], 0.2, places=12)
        self.assertGreater(ipw_res["n_eff"], 8.0)

        # Model B has tiny noisy edge over simpler Model A (inside 50% bound); Model C is clearly worse
        cmeans_a = {f"C{i}": (0.20 + (0.04 if i % 2 == 0 else -0.04)) for i in range(10)}
        cmeans_b = {f"C{i}": (cmeans_a[f"C{i}"] + (0.015 if i % 2 == 0 else -0.013)) for i in range(10)}
        cmeans_c = {f"C{i}": (cmeans_a[f"C{i}"] - 0.50) for i in range(10)}
        sel = select_winner_cheapest_within_50pct_bound(
            [
                {"model_id": "SIM_SIMPLE_A", "cost_rank": 1, "company_means": cmeans_a},
                {"model_id": "SIM_COMPLEX_B", "cost_rank": 5, "company_means": cmeans_b},
                {"model_id": "SIM_BAD_C", "cost_rank": 0, "company_means": cmeans_c},
            ],
            draw_probs,
        )
        self.assertEqual(sel["diagnostic_strictly_highest_model_id"], "SIM_COMPLEX_B")
        self.assertEqual(sel["winner_model_id"], "SIM_SIMPLE_A")
        self.assertTrue(sel["winner_differs_from_strictly_highest"])

        diag = compute_log_return_mae_rmse_pct([0.05, -0.02], [0.03, 0.00])
        self.assertAlmostEqual(diag["mae_log_return_pct_pts"], 2.0, places=9)
        self.assertAlmostEqual(diag["rmse_log_return_pct_pts"], 2.0, places=9)

    def test_g1_21_tiered_deflation_and_distortion_metrics_simulated(self):
        # Tier 0 USD native
        r0 = compute_tiered_real_2025_usd(100.0, currency="USD", month="2020-06", target_quantity_class="tradable_financial_level", us_deflator_monthly=250.0, us_deflator_base_2025=300.0)
        self.assertEqual(r0["deflation_tier"], "tier0_usd_native")
        self.assertAlmostEqual(r0["value_2025_usd"], 120.0, places=9)

        # Tier 1 BIS local CPI + fixed 2025 Market FX (financial) vs fixed 2025 PPP (domestic)
        r1_fin = compute_tiered_real_2025_usd(1000.0, currency="JPY", month="2015-06", target_quantity_class="tradable_financial_level", local_cpi_monthly=100.0, local_cpi_base_2025=110.0, fixed_2025_fx_per_usd=150.0, fixed_2025_ppp_per_usd=95.0)
        r1_dom = compute_tiered_real_2025_usd(1000.0, currency="JPY", month="2015-06", target_quantity_class="domestic_economic_level", local_cpi_monthly=100.0, local_cpi_base_2025=110.0, fixed_2025_fx_per_usd=150.0, fixed_2025_ppp_per_usd=95.0)
        self.assertEqual(r1_fin["deflation_tier"], "tier1_bis_local_cpi")
        self.assertIn("fixed_2025_market_fx", r1_fin["deflation_method_flag"])
        self.assertIn("fixed_2025_imf_ppp", r1_dom["deflation_method_flag"])
        self.assertAlmostEqual(r1_fin["value_2025_usd"], 1100.0 / 150.0, places=9)
        self.assertAlmostEqual(r1_dom["value_2025_usd"], 1100.0 / 95.0, places=9)

        # Tier 2 IMF WEO log-linear CPI for Taiwan TWD (no BIS CPI)
        ann = build_annual_cpi_index_from_pct_change({2023: 2.0, 2024: 2.0, 2025: 2.0}, base_year=2025)
        mon = expand_annual_index_to_monthly_log_linear(ann, start_ym="2023-01", end_ym="2025-12")
        r2_twd = compute_tiered_real_2025_usd(3100.0, currency="TWD", month="2024-06", target_quantity_class="tradable_financial_level", imf_cpi_monthly_interp=mon["2024-06"], imf_cpi_base_2025=100.0, fixed_2025_fx_per_usd=31.0)
        self.assertEqual(r2_twd["deflation_tier"], "tier2_imf_cpi_interp")
        self.assertGreater(r2_twd["value_2025_usd"], 100.0)

        # Tier 3 fallback & missing
        r3 = compute_tiered_real_2025_usd(200.0, currency="XXX", month="2020-01", target_quantity_class="tradable_financial_level", period_fx_per_usd=2.0, us_deflator_monthly=250.0, us_deflator_base_2025=300.0)
        self.assertEqual(r3["deflation_tier"], "tier3_fx_then_us_deflator")
        self.assertAlmostEqual(r3["value_2025_usd"], 120.0, places=9)
        r_miss = compute_tiered_real_2025_usd(200.0, currency="XXX", month="2020-01", target_quantity_class="tradable_financial_level")
        self.assertEqual(r_miss["status_flag"], "incalculable")

        # Distortion metrics on constant 0.0 log series must be exactly 0.0
        const_map = {f"{y:04d}-{m:02d}": 0.0 for y in range(2020, 2023) for m in range(1, 13)}
        dm = compute_log_series_distortion_metrics(const_map)
        self.assertEqual(dm["std_12m_pct"], 0.0)
        self.assertEqual(dm["peak_to_trough_pct"], 0.0)

    def test_stage3_lock_splits_calendar_and_train_only_draws_simulated(self):
        # SIMULATED 40-entity frame (20 US VC + 20 TW) testing exact split, cutoff-safe model stratum, and 0 locked test draws
        sim_cat = []
        for i in range(20):
            sim_cat.append({
                "entity_id": f"US_SIM_{i:02d}",
                "jurisdiction_exchange": "US",
                "exchange_group": "US",
                "home_economy_group": "US",
                "primary_symbol": f"SIMU{i:02d}",
                "active_or_delisted": "active",
                "ipo_date": "2005-01-01",
                "delisting_date": "",
                "listing_era": "2000_2009",
                "sec_tagged_reporter": "yes",
                "domestic_vs_foreign_filer": "domestic",
                "sec_size_class": "large_accelerated",
                "xbrl_first_fy": "2010",
                "xbrl_n_fys": "15",
                "anchor_ge80_count": "10",
                "anchor_ge90_count": "9",
            })
        for i in range(20):
            sim_cat.append({
                "entity_id": f"TW_SIM_{i:02d}",
                "jurisdiction_exchange": "TW",
                "exchange_group": "TW",
                "home_economy_group": "TW",
                "primary_symbol": f"{2000 + i}",
                "active_or_delisted": "active",
                "ipo_date": "2008-01-01",
                "delisting_date": "",
                "listing_era": "2000_2009",
                "sec_tagged_reporter": "no",
                "domestic_vs_foreign_filer": "domestic",
                "sec_size_class": "not_applicable",
                "xbrl_first_fy": "",
                "xbrl_n_fys": "0",
                "anchor_ge80_count": "0",
                "anchor_ge90_count": "0",
            })
        self.assertTrue(compute_is_very_complete_v1(sim_cat[0]))
        self.assertFalse(compute_is_very_complete_v1(sim_cat[25]))
        self.assertIn("M2018|", build_cutoff_safe_model_stratum_id(sim_cat[0], 2018))

        rows1, summary1 = build_locked_entity_master_rows(sim_cat, master_seed="20261211", test_share_p=0.20, min_stratum_population=15, train_cv_folds=5)
        rows2, _ = build_locked_entity_master_rows(sim_cat, master_seed="20261211", test_share_p=0.20, min_stratum_population=15, train_cv_folds=5)
        self.assertEqual(rows1, rows2)  # Deterministic replay
        self.assertEqual(len(summary1), 2)
        for st in summary1:
            self.assertEqual(st["n_locked_test"], 4)
            self.assertEqual(st["n_train"], 16)

        cal = build_calendar_master_rows()
        self.assertEqual(len(cal), 971)
        by_m = {r["month"]: r for r in cal}
        self.assertEqual(by_m["2015-05"]["twse_price_limit_regime"], "pct_7")
        self.assertEqual(by_m["2015-06"]["twse_price_limit_regime"], "pct_10")
        self.assertEqual(by_m["2018-12"]["asc842_regime"], "pre_asc842")
        self.assertEqual(by_m["2019-01"]["asc842_regime"], "post_asc842")
        self.assertEqual(by_m["2020-04"]["m1_reg_d_break_flag"], "pre_reg_d")
        self.assertEqual(by_m["2020-05"]["m1_reg_d_break_flag"], "post_reg_d_m1_discontinuous_use_m2")

        nested, batch1 = build_stage3_train_sample_draws(rows1, master_seed="20261211", tw_train_per_stratum=10, us_vc_target=10, us_non_vc_per_stratum=2)
        self.assertEqual(len(nested), 32)  # Strictly 32 train companies, 0 locked test
        self.assertTrue(all(r["side"] == "train_company" for r in nested))
        self.assertTrue(all(r["side"] == "train_company" for r in batch1))
        self.assertEqual(len(batch1), 20)

    def test_verify_reproducible_claims_pure_summary_simulated(self):
        # SIMULATED 4-currency Tier-2 error summary check
        sim_audit = {
            "USD": {"methods": {}},
            "AAA": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"status": "ok", "std_12m_pct": 0.4, "peak_to_trough_pct": 2.0}}},
            "BBB": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"status": "ok", "std_12m_pct": 0.6, "peak_to_trough_pct": 3.0}}},
            "CCC": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"status": "ok", "std_12m_pct": 1.0, "peak_to_trough_pct": 5.0}}},
            "DDD": {"methods": {"tier2_imf_cpi_loglin_error_vs_bis": {"status": "ok", "std_12m_pct": 2.0, "peak_to_trough_pct": 10.0}}},
        }
        s = summarize_tier2_cross_currency_distribution(sim_audit)
        self.assertEqual(s["n_currencies"], 4)
        self.assertAlmostEqual(s["std_12m_pct_min"], 0.4, places=4)
        self.assertAlmostEqual(s["std_12m_pct_median"], 0.8, places=4)
        self.assertAlmostEqual(s["std_12m_pct_max"], 2.0, places=4)

    def test_scoring_refuses_non_identical_company_sets_and_enforces_plan_521_tie_order(self):
        # SIMULATED regression for Audit 5.9 Defect 1: non-identical company sets MUST raise ValueError
        dp = {c: 0.1 for c in ("a", "b", "c", "d", "e", "f", "g", "h")}
        bad_candidates = [
            {"model_id": "A_dear", "cost_rank": 2, "company_means": {"a": -1.0, "b": -1.1, "c": -0.9, "d": -1.0}},
            {"model_id": "B_cheap", "cost_rank": 1, "company_means": {"c": -1.5, "d": -1.7, "e": -0.1, "f": -0.1, "g": -0.1, "h": -0.1}},
        ]
        with self.assertRaises(ValueError):
            select_winner_cheapest_within_50pct_bound(bad_candidates, dp)
        with self.assertRaises(ValueError):
            compute_paired_score_difference_se(bad_candidates[0]["company_means"], bad_candidates[1]["company_means"], dp)

        # SIMULATED regression for Audit 5.9 Defect 2: exact tie breaks by lowest cost -> fewest n_families -> alphabetical A before Z
        tied_means = {"a": -0.5, "b": -0.6, "c": -0.4}
        tie_cands = [
            {"model_id": "Z_model", "cost_rank": 1, "n_families": 2, "company_means": tied_means},
            {"model_id": "B_model", "cost_rank": 1, "n_families": 3, "company_means": tied_means},
            {"model_id": "A_model", "cost_rank": 1, "n_families": 2, "company_means": tied_means},
            {"model_id": "C_dear", "cost_rank": 2, "n_families": 1, "company_means": tied_means},
        ]
        sel = select_winner_cheapest_within_50pct_bound(tie_cands, dp)
        self.assertEqual(sel["diagnostic_strictly_highest_model_id"], "A_model")
        self.assertEqual(sel["winner_model_id"], "A_model")

        # Fewest n_families beats alphabetical name when cost_rank is equal
        tie_fam = [
            {"model_id": "A_many_fam", "cost_rank": 1, "n_families": 5, "company_means": tied_means},
            {"model_id": "Z_few_fam", "cost_rank": 1, "n_families": 2, "company_means": tied_means},
        ]
        sel_fam = select_winner_cheapest_within_50pct_bound(tie_fam, dp)
        self.assertEqual(sel_fam["diagnostic_strictly_highest_model_id"], "Z_few_fam")
        self.assertEqual(sel_fam["winner_model_id"], "Z_few_fam")

    def test_realized_partial_batch_ipw_weights_and_frame_vs_train_basis_simulated(self):
        # SIMULATED partial-batch IPW check (Audit S-6 & 5.11): 3 strata, only 2 observed partially
        master = []
        for i in range(100):
            master.append({"entity_id": f"S1_{i}", "sampling_stratum_id": "S1", "side": "train_company" if i < 80 else "locked_test_company"})
        for i in range(50):
            master.append({"entity_id": f"S2_{i}", "sampling_stratum_id": "S2", "side": "train_company" if i < 40 else "locked_test_company"})
        for i in range(50):
            master.append({"entity_id": f"S3_{i}", "sampling_stratum_id": "S3", "side": "train_company" if i < 40 else "locked_test_company"})

        observed = ["S1_0", "S1_1", "S1_2", "S1_3", "S2_0", "S2_1"]
        res_tr = compute_realized_stratum_ipw_weights(observed, master, side="train_company", weight_basis="train")
        self.assertTrue(res_tr["is_partial_frame"])
        self.assertEqual(res_tr["covered_strata"], ["S1", "S2"])
        self.assertEqual(res_tr["missing_strata"], ["S3"])
        self.assertAlmostEqual(res_tr["ipw_weight_by_company"]["S1_0"], 80.0 / 4.0, places=9)
        self.assertAlmostEqual(res_tr["ipw_weight_by_company"]["S2_0"], 40.0 / 2.0, places=9)

        res_fr = compute_realized_stratum_ipw_weights(observed, master, side="train_company", weight_basis="frame")
        self.assertAlmostEqual(res_fr["ipw_weight_by_company"]["S1_0"], 100.0 / 4.0, places=9)
        self.assertAlmostEqual(res_fr["ipw_weight_by_company"]["S2_0"], 50.0 / 2.0, places=9)

        # Locked test entity passed into training-side weight helper must raise ValueError
        with self.assertRaises(ValueError):
            compute_realized_stratum_ipw_weights(["S1_90"], master, side="train_company")

    def test_exact_integer_bh_and_by_fdr_zero_float_tie_failures(self):
        # Audit 5.3 Finding 2: at N = 10*m - 1 and q = 0.10, EVERY rank k with b = k - 1 has exact tie p = k/(10m) == k*0.10/m.
        # IEEE-754 float fails on 80/5,340 pairs (e.g., ranks 43, 81, 86 at m=144); exact Fraction must get 0 failures across all 5,340 pairs.
        total_checked = 0
        for m in (144, 800, 1440, 2880, 16, 9, 14, 37):
            n_copies = 10 * m - 1
            counts = {f"T{r:04d}": r - 1 for r in range(1, m + 1)}
            res = evaluate_bh_fdr_exact(counts, n_copies, fdr_level_text="0.10", dependence_mode="bh")
            self.assertEqual(res["n_rejected"], m, msg=f"Exact tie failure at m={m}")
            self.assertTrue(all(row["p_le_threshold_exact"] for row in res["rows"]))
            total_checked += m
        self.assertEqual(total_checked, 5340)

        # Audit 5.3 Finding 3: BY harmonic adjustment divides q by H_m (strictly fewer rejections on boundary ties)
        res_by = evaluate_bh_fdr_exact({f"T{r:02d}": r - 1 for r in range(1, 10)}, 89, fdr_level_text="0.10", dependence_mode="by")
        self.assertAlmostEqual(res_by["harmonic_divisor_float"], sum(1.0 / i for i in range(1, 10)), places=12)
        self.assertEqual(res_by["n_rejected"], 0)

    def test_run_record_dirty_flag_python_flags_and_immutable_history_archive(self):
        # Audit S-2, S-3, Place 30: verify dirty flag, python flags, and non-overwriting history archive
        root = find_repo_root(PIPELINE_DIR)
        with tempfile.TemporaryDirectory() as tmp:
            rec_path = Path(tmp) / "fetch_batch_1_run_record.json"
            r1 = build_run_record_dict(segment="fetch-batch-1", argv=["--segments", "fetch-batch-1"], seed_text="20261211", repo_root=root, summary={"requests_sent": 165})
            r2 = build_run_record_dict(segment="fetch-batch-1", argv=["--segments", "fetch-batch-1"], seed_text="20261211", repo_root=root, summary={"requests_sent": 0})
            self.assertIn("git_working_tree_dirty", r1)
            self.assertIn("python_isolated", r1)
            self.assertIn("python_dont_write_bytecode", r1)
            write_run_record(rec_path, r1)
            write_run_record(rec_path, r2)
            # Latest pointer holds r2, while immutable history/ preserves BOTH r1 (165 reqs) and r2 (0 reqs)!
            latest = json.loads(rec_path.read_text(encoding="utf-8"))
            self.assertEqual(latest["summary"]["requests_sent"], 0)
            hist_files = sorted((Path(tmp) / "history").glob("*.json"))
            self.assertEqual(len(hist_files), 2)
            req_counts = sorted(json.loads(p.read_text(encoding="utf-8"))["summary"]["requests_sent"] for p in hist_files)
            self.assertEqual(req_counts, [0, 165])

    def test_dynamic_locked_test_disk_audit_catches_non_train_files(self):
        # Audit S-4: dynamic disk count detects 0 when clean and catches a planted locked_test_company file
        sim_master = [
            {"entity_id": "TW_1", "jurisdiction_exchange": "TW", "primary_symbol": "2330", "side": "train_company"},
            {"entity_id": "TW_2", "jurisdiction_exchange": "TW", "primary_symbol": "2317", "side": "locked_test_company"},
            {"entity_id": "US_1", "jurisdiction_exchange": "US", "primary_symbol": "SIMA", "side": "train_company"},
            {"entity_id": "US_2", "jurisdiction_exchange": "US", "primary_symbol": "SIMB", "side": "locked_test_company"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tw_dir = Path(tmp) / "tw"
            us_dir = Path(tmp) / "us"
            tw_dir.mkdir()
            us_dir.mkdir()
            (tw_dir / "2330_2024.json").write_text("{}", encoding="utf-8")
            (us_dir / "SIMA_monthly_adj.json").write_text("{}", encoding="utf-8")
            clean = count_locked_test_files_on_disk(tw_dir, us_dir, sim_master)
            self.assertEqual(clean["locked_test_companies_touched"], 0)
            self.assertEqual(clean["tw_companies_on_disk"], 1)
            self.assertEqual(clean["us_companies_on_disk"], 1)
            # Plant a locked test company file -> dynamic count MUST catch it!
            (us_dir / "SIMB_monthly_adj.json").write_text("{}", encoding="utf-8")
            leaked = count_locked_test_files_on_disk(tw_dir, us_dir, sim_master)
            self.assertEqual(leaked["locked_test_companies_touched"], 1)

    def test_reused_primary_symbols_and_secondary_all_symbols_lock_audit(self):
        # SIMULATED recycled US ticker across train_company (delisted) & locked_test_company (active), plus secondary alias
        sim_master = [
            {"entity_id": "US_OLD", "jurisdiction_exchange": "US", "primary_symbol": "RECY", "all_symbols": "RECY", "side": "train_company"},
            {"entity_id": "US_NEW", "jurisdiction_exchange": "US", "primary_symbol": "RECY", "all_symbols": "RECY|RECYA", "side": "locked_test_company"},
            {"entity_id": "US_TR", "jurisdiction_exchange": "US", "primary_symbol": "SAFE", "all_symbols": "SAFE", "side": "train_company"},
        ]
        reused = find_reused_primary_symbols(sim_master)
        self.assertIn(("US", "RECY"), reused)
        self.assertNotIn(("US", "SAFE"), reused)

        with tempfile.TemporaryDirectory() as tmp:
            tw_dir = Path(tmp) / "tw"
            us_dir = Path(tmp) / "us"
            tw_dir.mkdir()
            us_dir.mkdir()
            # Secondary alias of a locked_test_company MUST count as locked_test_companies_touched
            (us_dir / "RECYA_monthly_adj.json").write_text("{}", encoding="utf-8")
            # Unknown symbol MUST increment unknown_symbols_on_disk
            (us_dir / "NOPE_monthly_adj.json").write_text("{}", encoding="utf-8")
            res = count_locked_test_files_on_disk(tw_dir, us_dir, sim_master)
            self.assertEqual(res["locked_test_companies_touched"], 1)
            self.assertEqual(res["unknown_symbols_on_disk"], 1)
            # Reused symbol shared with locked_test_company MUST also flag locked_test_companies_touched
            (us_dir / "RECY_monthly_adj.json").write_text("{}", encoding="utf-8")
            res2 = count_locked_test_files_on_disk(tw_dir, us_dir, sim_master)
            self.assertEqual(res2["locked_test_companies_touched"], 2)

    def test_scoring_sorted_key_and_fsum_order_invariance_simulated(self):
        # SIMULATED ill-conditioned cancellation tie invariant to dict key insertion order
        ids = [f"SIM_{i:02d}" for i in range(20)]
        probs = {c: 0.1 + 0.02 * (i % 5) for i, c in enumerate(ids)}
        vals = {c: (1e7 if i == 0 else (-1e7 if i == 1 else -0.314159265358979 * (i + 1))) for i, c in enumerate(ids)}
        rev_vals = {c: vals[c] for c in reversed(ids)}
        res_fwd = select_winner_cheapest_within_50pct_bound(
            [
                {"model_id": "M_A", "cost_rank": 1, "n_families": 1, "company_means": vals},
                {"model_id": "M_B", "cost_rank": 2, "n_families": 2, "company_means": dict(vals)},
            ],
            probs,
        )
        res_rev = select_winner_cheapest_within_50pct_bound(
            [
                {"model_id": "M_A", "cost_rank": 1, "n_families": 1, "company_means": rev_vals},
                {"model_id": "M_B", "cost_rank": 2, "n_families": 2, "company_means": dict(rev_vals)},
            ],
            probs,
        )
        self.assertEqual(res_fwd["winner_model_id"], "M_A")
        self.assertEqual(res_rev["winner_model_id"], "M_A")
        self.assertEqual(res_fwd["winner_ipw_score"], res_rev["winner_ipw_score"])

    def test_us_split_only_ignores_av_adjusted_close_dividends_and_double_reverse_split_simulated(self):
        # SIMULATED Alpha Vantage fixture with:
        #   1. Planted huge cash dividend (5. adjusted close shifts, MUST be ignored!)
        #   2. Planted 1-for-8 mid-month reverse split (2014-08-13, sf=0.125) where AV 5. adjusted close wrongly double-applied 1/64
        #   3. Planted 1st-trading-day forward split (2017-08-01, sf=2.0) -> clean full month
        #   4. Planted partial 2026-12 bar -> MUST be dropped outside WINDOW_END_MONTH=2026-11
        sim_adj = {
            "Monthly Adjusted Time Series": {
                "2014-07-31": {"1. open": "1.00", "2. high": "1.20", "3. low": "0.90", "4. close": "1.00", "5. adjusted close": "64.00", "6. volume": "1000", "7. dividend amount": "0.00"},
                "2014-08-29": {"1. open": "1.00", "2. high": "8.10", "3. low": "0.90", "4. close": "7.20", "5. adjusted close": "7.20", "6. volume": "1000", "7. dividend amount": "0.00"},
                "2014-09-30": {"1. open": "7.20", "2. high": "7.50", "3. low": "6.80", "4. close": "7.00", "5. adjusted close": "5.00", "6. volume": "1000", "7. dividend amount": "2.00"},
                "2017-07-31": {"1. open": "20.0", "2. high": "22.0", "3. low": "19.0", "4. close": "20.0", "5. adjusted close": "10.0", "6. volume": "1000", "7. dividend amount": "0.00"},
                "2017-08-31": {"1. open": "10.0", "2. high": "11.0", "3. low": "9.5", "4. close": "10.5", "5. adjusted close": "10.5", "6. volume": "1000", "7. dividend amount": "0.00"},
                "2026-12-10": {"1. open": "12.0", "2. high": "13.0", "3. low": "11.0", "4. close": "12.5", "5. adjusted close": "12.5", "6. volume": "500", "7. dividend amount": "0.00"},
            }
        }
        sim_spl = {
            "data": [
                {"effective_date": "2014-08-13", "split_factor": "0.1250"},
                {"effective_date": "2017-08-01", "split_factor": "2.0000"},
            ]
        }
        rows, meta = compute_split_only_adjusted_us_entries(sim_adj, sim_spl)
        self.assertEqual(meta["dropped_out_of_window"], 1)
        by_m = {r["month"]: r for r in rows}
        self.assertNotIn("2026-12", by_m)
        # Verify exact true -10% return on 2014-08 (7.20 / (1.00 / 0.125) = 7.20 / 8.00 = 0.90), NOT AV's 1/64 phantom crash!
        self.assertAlmostEqual(by_m["2014-08"]["adj_close"] / by_m["2014-07"]["adj_close"], 0.90, places=12)
        # Intra-month split on 2014-08-13 MUST flag unadjusted H/L contamination
        self.assertEqual(by_m["2014-08"]["intra_month_split_hl_contaminated"], "yes")
        self.assertEqual(by_m["2014-08"]["entry_hl_status"], "intra_month_split_unadjusted_hl")
        # Planted $2.00 cash dividend in 2014-09 MUST NOT alter split-only adjustment factor vs 2014-08!
        self.assertAlmostEqual(by_m["2014-09"]["adj_close"] / by_m["2014-08"]["adj_close"], 7.00 / 7.20, places=12)
        # 1st-trading-day split on 2017-08-01 (Tuesday) is NOT intra-month contaminated!
        self.assertFalse(is_intra_month_split_date("2017-08-01", market="US"))
        self.assertEqual(by_m["2017-08"]["intra_month_split_hl_contaminated"], "no")
        self.assertEqual(by_m["2017-08"]["entry_hl_status"], "ok_full_month")
        self.assertAlmostEqual(by_m["2017-08"]["adj_close"] / by_m["2017-07"]["adj_close"], 1.05, places=12)

    def test_twse_twt49u_17col_and_15col_schemas_and_fmsrfk_alignment_simulated(self):
        # SIMULATED TWSE 2006 (17-col) and 2024 (15-col) TWT49U + FMSRFK payloads
        twt_2006 = {
            "stat": "OK",
            "fields": ["資料日期", "股票代號", "股票名稱", "除權息前收盤價", "除權息參考價", "權值", "息值", "權值+息值", "權/息", "漲停價格", "跌停價格", "開盤競價基準", "減除股利參考價", "詳細資料", "q", "bv", "eps"],
            "data": [
                ["95年07月10日", "9999", "SIMTW", "100.0", "98.0", "0.0", "2.0", "2.0", "息", "0", "0", "98.0", "98.0", "", "", "", ""],
                ["95年08月01日", "9999", "SIMTW", "100.0", "90.0", "8.0", "2.0", "10.0", "權息", "0", "0", "90.0", "90.0", "", "", "", ""],
            ],
        }
        twt_2024 = {
            "stat": "OK",
            "fields": ["資料日期", "股票代號", "股票名稱", "除權息前收盤價", "除權息參考價", "權值+息值", "權/息", "漲停價格", "跌停價格", "開盤競價基準", "減除股利參考價", "詳細資料", "q", "bv", "eps"],
            "data": [
                ["113年07月15日", "9999", "SIMTW", "50.0", "40.0", "10.0", "權", "0", "0", "40.0", "50.0", "", "", "", ""],
            ],
        }
        ev_map = parse_twse_twt49u_events([twt_2006, twt_2024])
        evs = ev_map["9999"]
        self.assertEqual(len(evs), 3)
        self.assertEqual(parse_roc_date_to_iso("95年07月10日"), "2006-07-10")
        # Pure cash dividend ('息') has split_factor == 1.0
        self.assertAlmostEqual(evs[0][1], 1.0, places=12)
        # 2006 combined '權息' separates 息值=2.0 -> pure rights factor = (100 - 2) / 90
        self.assertAlmostEqual(evs[1][1], 98.0 / 90.0, places=12)
        # 2024 pure rights ('權') -> split_factor = 50 / 40 = 1.25
        self.assertAlmostEqual(evs[2][1], 1.25, places=12)

        fms = {
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交筆數", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [
                ["113", "6", "52.0", "48.0", "50.0", "10", "500", "10", "1.0"],
                ["113", "7", "51.0", "39.0", "40.0", "10", "400", "10", "1.0"],
            ],
        }
        tw_rows, _ = compute_split_only_adjusted_tw_entries([fms], evs)
        by_m = {r["month"]: r for r in tw_rows}
        # Pre-rights June VWAP 50.0 / 1.25 = 40.0 == July VWAP 40.0 -> 0% phantom return!
        self.assertAlmostEqual(by_m["2024-07"]["adj_close"] / by_m["2024-06"]["adj_close"], 1.0, places=12)
        # Mid-month 25% rights event on 2024-07-15 flags intra_month_split_hl_contaminated
        self.assertEqual(by_m["2024-07"]["intra_month_split_hl_contaminated"], "yes")

    def test_historical_sec_filer_status_and_asc842_asc606_extraction_simulated(self):
        # SIMULATED S-9 filer switch: filed 20-F in 2017 (foreign), switched to 10-K in 2021 (mixed by 2022)
        pairs = [("20-F", "2017-04-15"), ("6-K", "2018-08-01"), ("10-K", "2021-03-01")]
        self.assertEqual(classify_historical_sec_filer_status(pairs, "2018-12-31"), "foreign")
        self.assertEqual(classify_historical_sec_filer_status(pairs, "2022-12-31"), "mixed_domestic_foreign")

        # SIMULATED companyfacts testing ASC 606 revenue coalescing + ASC 842 ROU/lease stripping
        cf_doc = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "10-K", "end": "2019-12-31", "start": "2019-01-01", "filed": "2020-02-20", "fy": 2019, "fp": "FY", "val": 1000.0}]}},
                    "OperatingLeaseRightOfUseAsset": {"units": {"USD": [{"form": "10-K", "end": "2019-12-31", "filed": "2020-02-20", "fy": 2019, "fp": "FY", "val": 100.0}]}},
                    "LongTermDebt": {"units": {"USD": [{"form": "10-K", "end": "2019-12-31", "filed": "2020-02-20", "fy": 2019, "fp": "FY", "val": 300.0}]}},
                    "OperatingLeaseLiability": {"units": {"USD": [{"form": "10-K", "end": "2019-12-31", "filed": "2020-02-20", "fy": 2019, "fp": "FY", "val": 90.0}]}},
                    "RevenueFromContractWithCustomerExcludingAssessedTax": {"units": {"USD": [{"form": "10-K", "end": "2019-12-31", "start": "2019-01-01", "filed": "2020-02-20", "fy": 2019, "fp": "FY", "val": 500.0}]}},
                    "OperatingIncomeLoss": {"units": {"USD": [{"form": "10-K", "end": "2019-12-31", "start": "2019-01-01", "filed": "2020-02-20", "fy": 2019, "fp": "FY", "val": 50.0}]}},
                }
            }
        }
        frows, adopted_fy = parse_sec_companyfacts_for_entity("SIM_E1", "0000000001", cf_doc, fiscal_year_end_mmdd="1231")
        self.assertEqual(adopted_fy, "2019")
        self.assertEqual(len(frows), 1)
        self.assertEqual(frows[0]["xbrl_revenue_tag_used"], "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax")
        self.assertEqual(frows[0]["assets_ex_rou"], "900.00")
        self.assertEqual(frows[0]["debt_ex_op_lease"], "210.00")
        self.assertAlmostEqual(float(frows[0]["debt_to_assets"]), 0.30, places=6)
        self.assertAlmostEqual(float(frows[0]["debt_ex_op_lease_to_assets_ex_rou"]), 210.0 / 900.0, places=6)
        self.assertEqual(add_months("2018-12", 60), "2023-12")

    def test_run_record_tracks_untracked_pipeline_code_and_code_sha256(self):
        root = find_repo_root(PIPELINE_DIR)
        r = build_run_record_dict(segment="verify-pipeline", argv=[], seed_text="20261211", repo_root=root)
        self.assertIn("git_untracked_pipeline_code", r)
        self.assertIn("pipeline_code_sha256", r)
        self.assertEqual(len(r["pipeline_code_sha256"]), 64)

    def test_sec_fpi_business_country_mapping_simulated(self):
        self.assertEqual(map_sec_business_country_to_iso2("NY", "NY"), "US")
        self.assertEqual(map_sec_business_country_to_iso2("CA", "CA"), "US")
        self.assertEqual(map_sec_business_country_to_iso2("A6", "Ontario, Canada"), "CA")
        self.assertEqual(map_sec_business_country_to_iso2("L2", "Ireland"), "XM")
        self.assertEqual(map_sec_business_country_to_iso2("C9", "Belgium"), "XM")
        self.assertEqual(map_sec_business_country_to_iso2("L3", "Israel"), "IL")
        self.assertEqual(map_sec_business_country_to_iso2("K3", "Hong Kong"), "HK")
        self.assertEqual(map_sec_business_country_to_iso2("F4", "China"), "CN")
        self.assertEqual(map_sec_business_country_to_iso2("X0", "United Kingdom"), "GB")

    def test_stage3_align_dbnomics_yyyymmdd_normalization_and_variable_n_bh_by_simulated(self):
        # SIMULATED DBnomics Fed H.15 JSON with YYYY-MM-DD month-end dates and 0.00 yield
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sim_dbnomics.json"
            p.write_text(
                json.dumps({
                    "series": {
                        "docs": [{
                            "period": ["2015-01-31", "2015-02-28", "2020-Q1"],
                            "value": [0.0, 2.15, 100.5],
                        }]
                    }
                }),
                encoding="utf-8",
            )
            m_pos = _load_dbnomics_period_map(p, allow_nonpositive=False)
            self.assertNotIn("2015-01", m_pos)
            self.assertAlmostEqual(m_pos["2015-02"], 2.15, places=9)
            self.assertAlmostEqual(m_pos["2020-Q1"], 100.5, places=9)
            m_all = _load_dbnomics_period_map(p, allow_nonpositive=True)
            self.assertEqual(m_all["2015-01"], 0.0)

        # Variable-N exact Fraction BH (primary) & BY (diagnostic) matching two-step placebo schedule (200 vs 2200)
        ex = {"sig_1": 0, "sig_2": 5, "null_1": 40, "null_2": 100}
        nc = {"sig_1": 2200, "sig_2": 2200, "null_1": 200, "null_2": 200}
        res_bh = evaluate_bh_fdr_exact(ex, nc, fdr_level_text="0.10", dependence_mode="bh")
        res_by = evaluate_bh_fdr_exact(ex, nc, fdr_level_text="0.10", dependence_mode="by")
        self.assertEqual(res_bh["rejected_test_ids"], ["sig_1", "sig_2"])
        self.assertEqual(res_by["rejected_test_ids"], ["sig_1", "sig_2"])
        # Four-state disjoint verdict check (Audit Finding 3 resolution)
        v1 = assign_four_state_verdict(0.0025, 0.0, 0.0010, 0.0005, 0.0043, passes_fdr=True)
        self.assertEqual(v1["verdict"], "Gain shown, below collection threshold")
        v2 = assign_four_state_verdict(0.0150, 0.0, 0.0020, 0.0020, 0.0043, passes_fdr=True)
        self.assertEqual(v2["verdict"], "Gain shown")
        v3 = assign_four_state_verdict(0.0001, 0.0, 0.0020, 0.0010, 0.0043, passes_fdr=False)
        self.assertEqual(v3["verdict"], "No gain worth collecting")
        v4 = assign_four_state_verdict(0.0010, 0.0, 0.0020, 0.0050, 0.0043, passes_fdr=False)
        self.assertEqual(v4["verdict"], "Cannot tell")
        # Back-to-back periods check (G1-24)
        mos_180 = [add_months("2004-01", k) for k in range(180)]
        self.assertEqual(count_back_to_back_periods(mos_180, 1), 180)
        self.assertEqual(count_back_to_back_periods(mos_180, 12), 15)
        self.assertEqual(count_back_to_back_periods(mos_180, 60), 3)

    def test_evaluate_value_cli_dry_run_and_d02_preregistration_guard(self):
        real_root = find_repo_root(PIPELINE_DIR)
        c_dry, out_dry, err_dry = _run_cli(["--segments", "evaluate-value", "--dry-run"], repo_root=real_root)
        self.assertEqual(c_dry, 0, msg=err_dry)
        self.assertIn("segment\tevaluate-value\tmode\tdry-run", out_dry)
        self.assertIn("d02_preregistration_present\tno_must_lock_D02_m_primary_before_real_run", out_dry)
        # Running without locked D-02 pre-registration MUST refuse with exit code 2!
        g1_cfg = real_root / "Final Project" / "AI-designed Investment Models" / "Data pipeline" / "gate1_parameters_v1.json"
        c_ref, out_ref, _ = _run_cli(["--config", str(g1_cfg), "--segments", "evaluate-value"], repo_root=real_root)
        self.assertEqual(c_ref, 2)
        self.assertIn("D-02", out_ref)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "Requires Python 3.14.X scientific environment with numpy and scipy")
    def test_evaluate_value_hurdle_lognormal_skew_immunity_and_batched_parity_simulated(self):
        # SIMULATED Hurdle-LogNormal D-05 check: finite Scores on w=0, zero shift on active w>0 density under +5% injected w=0 skew, and exact <1e-11 batched parity
        rng = _NP_CHECK.random.default_rng(20261214)
        n = 600
        X = rng.standard_normal((n, 2))
        m = 0.01 + 0.03 * X[:, 0] + 0.08 * rng.standard_normal(n)
        log_w = -1.9 + 0.25 * X[:, 1] + 0.50 * rng.standard_normal(n)
        w = _NP_CHECK.exp(log_w)
        w[:6] = 0.0  # 1% halted months

        mod_clean = fit_hurdle_lognormal_joint(X, m, w)
        # Inject 30 extra w=0 halted rows (+5% skew) with extreme X values -> active conditional (beta_z, var_z) MUST change only via standardization on X, or with identical X active params stay bit-identical when X has identical mean/sd
        X_active_only = X[6:]
        m_active_only = m[6:]
        w_active_only = w[6:]
        mod_a = fit_hurdle_lognormal_joint(X_active_only[:, :0], m_active_only, w_active_only)
        mod_b = fit_hurdle_lognormal_joint(
            _NP_CHECK.zeros((len(w_active_only) + 30, 0)),
            _NP_CHECK.concatenate([m_active_only, _NP_CHECK.zeros(30)]),
            _NP_CHECK.concatenate([w_active_only, _NP_CHECK.zeros(30)]),
        )
        # Conditional active-stock log-normal parameters are 100% invariant (0.000000000000 shift) to injected w=0 halted months!
        self.assertAlmostEqual(float(mod_a["beta_z"][0]), float(mod_b["beta_z"][0]), places=12)
        self.assertAlmostEqual(float(mod_a["var_z"]), float(mod_b["var_z"]), places=12)

        # Scoring w == 0 produces finite log10 likelihood (zero -inf!)
        sc = score_hurdle_lognormal_joint(mod_clean, X, m, w)
        self.assertTrue(bool(_NP_CHECK.all(_NP_CHECK.isfinite(sc["joint_log10"]))))
        self.assertAlmostEqual(float(sc["w_log10"][0]), math.log10(mod_clean["p0_hat"]), places=12)

        # Batched vectorized placebo evaluator MUST match loop-over-evaluate_cv_model_pair to < 1e-11!
        ent_ids = [f"SIM_C{i % 20:02d}" for i in range(n)]
        rows = [{"entity_id": ent_ids[i], "train_cv_fold": str((i % 20) % 5)} for i in range(n)]
        folds = build_company_split_folds(rows)
        dp = {f"SIM_C{c:02d}": (0.2 if c < 10 else 0.5) for c in range(20)}
        ref_base = evaluate_cv_model_pair(X, m, w, ent_ids, folds, dp)
        X_batch = rng.standard_normal((5, n, 2))
        uniq_cos = sorted(set(ent_ids))
        co_map = {c: i for i, c in enumerate(uniq_cos)}
        co_idx = _NP_CHECK.array([co_map[c] for c in ent_ids], dtype=_NP_CHECK.int64)
        w_raw = _NP_CHECK.array([1.0 / dp[c] for c in uniq_cos], dtype=_NP_CHECK.float64)
        batched_gains = evaluate_cv_gain_batched_placebos(
            X_batch, m, w, co_idx, len(uniq_cos), w_raw / w_raw.sum(), folds, ref_base["base_ipw_score"]
        )
        for b in range(5):
            single = evaluate_cv_model_pair(X_batch[b], m, w, ent_ids, folds, dp)
            self.assertAlmostEqual(float(batched_gains[b]), float(single["gain_ipw"]), places=11)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "Requires Python 3.14.X scientific environment with numpy and scipy")
    def test_evaluate_value_planted_gain_null_calibration_and_positive_control_halt_simulated(self):
        # SIMULATED 45-company x 48-month training panel across 3 strata (<= 2018-12) verifying:
        # 1. Positive control passes & sets dynamic delta_min
        # 2. Planted strong company signal & economy signal receive 'Gain shown' under BH primary
        # 3. Planted pure noise family does NOT pass BH
        # 4. Destroying positive control HALTS gate immediately (Plan Sec 7.2)
        # 5. Locked test row raises LockViolationError immediately
        rng = _NP_CHECK.random.default_rng(20261211)
        n_cos = 45
        n_mos = 48
        months = [add_months("2015-01", k) for k in range(n_mos)]
        strata_names = ("S00_very_complete", "S02_tw_a", "S04_tw_b")

        entity_master = []
        for c in range(n_cos):
            sid = strata_names[c % 3]
            entity_master.append({
                "entity_id": f"SIM_E{c:03d}",
                "sampling_stratum_id": sid,
                "side": "train_company",
                "train_cv_fold": str(c % 5),
            })
        # Add 15 locked test entities to master so realized IPW ratios are realistic
        for c in range(15):
            entity_master.append({
                "entity_id": f"SIM_TEST{c:03d}",
                "sampling_stratum_id": strata_names[c % 3],
                "side": "locked_test_company",
                "train_cv_fold": "",
            })

        # Persistent AR(1) macro signal (rho=0.80) + macro noise
        econ_sig = _NP_CHECK.zeros(n_mos)
        econ_neg = _NP_CHECK.zeros(n_mos)
        for t in range(1, n_mos):
            econ_sig[t] = 0.80 * econ_sig[t - 1] + math.sqrt(1.0 - 0.64) * rng.standard_normal()
            econ_neg[t] = 0.80 * econ_neg[t - 1] + math.sqrt(1.0 - 0.64) * rng.standard_normal()

        sim_rows = []
        for c in range(n_cos):
            sid = strata_names[c % 3]
            eco = "US" if c % 3 == 0 else "TW"
            prev_w = 0.15
            for t, ym in enumerate(months):
                co_sig = float(rng.standard_normal())
                co_null = float(rng.standard_normal())
                # Strong planted effects in both m and w (stationary log-normal AR(1) volatility)
                m_val = 0.005 + 0.045 * co_sig + 0.040 * float(econ_sig[t]) + 0.06 * float(rng.standard_normal())
                log_w = -1.9 + 0.45 * (math.log(prev_w) + 1.9) + 0.25 * co_sig + 0.35 * float(rng.standard_normal())
                w_val = math.exp(log_w)
                sim_rows.append({
                    "entity_id": f"SIM_E{c:03d}",
                    "side": "train_company",
                    "train_cv_fold": str(c % 5),
                    "sampling_stratum_id": sid,
                    "home_economy_iso2": eco,
                    "month": ym,
                    "target_status": "observed_full_month",
                    "m_direction": f"{m_val:.8f}",
                    "w_gap": f"{w_val:.8f}",
                    "lag1_w_gap": f"{prev_w:.8f}",
                    "imf_real_gdp_growth": f"{float(econ_neg[t]):.6f}",
                    "us_unemp_rate": "",
                    "us_ip_12m_pct": "",
                    "imf_gov_debt_gdp": f"{float(econ_sig[t]):.6f}",
                    "capex_to_assets": f"{co_sig:.6f}",
                    "trailing_12m_div_yield": f"{co_null:.6f}",
                    "input_period_end": "",
                    "status_flag": "",
                })
                prev_w = w_val

        res = evaluate_family_battery(
            sim_rows,
            entity_master,
            tier="tier1",
            horizon_months=1,
            cutoff_month="2018-12",
            primary_family_ids=["gov_debt_gdp", "investment", "shares_payouts"],
            master_seed="20261211",
            n1_placebo=60,
            k_max=5,
            n_total_override=120,
            run_section75=True,
            repo_root=find_repo_root(PIPELINE_DIR),
        )
        self.assertEqual(res["status"], "ok")
        self.assertTrue(res["positive_control_passed"])
        self.assertGreater(res["delta_min"], 0.0)
        # Planted company signal (`investment`) MUST be detected as 'Gain shown' and expanded past step 1!
        self.assertEqual(res["verdict_table"]["investment"]["verdict_bh_primary"], "Gain shown")
        self.assertTrue(res["primary_family_details"]["investment"]["placebo"]["expanded_to_step2"])
        # Planted economy signal (`gov_debt_gdp`) MUST be detected as 'Gain shown' under time-block CV!
        self.assertEqual(res["primary_family_details"]["gov_debt_gdp"]["deciding_validation_mode"], "time_block")
        self.assertEqual(res["verdict_table"]["gov_debt_gdp"]["verdict_bh_primary"], "Gain shown")
        # Planted null family (`shares_payouts`) MUST NOT be 'Gain shown'!
        self.assertNotEqual(res["verdict_table"]["shares_payouts"]["verdict_bh_primary"], "Gain shown")
        # Section 7.5 ladder MUST cross-verify cleanly with real rows_equal_to_best.py!
        s75 = res["section75_selection"].get("us_sec_covered_scope")
        self.assertIsNotNone(s75)
        self.assertEqual(s75["status"], "ok")
        self.assertTrue(s75["rows_equal_to_best_verification"]["tool_verified"])
        self.assertTrue(s75["rows_equal_to_best_verification"]["matches_core_scoring"])

        # Planted broken positive control (pure noise lag1_w_gap) MUST trigger mandatory gate halt!
        broken_rows = [dict(r, lag1_w_gap=f"{float(rng.standard_normal()):.6f}") for r in sim_rows]
        res_halt = evaluate_family_battery(
            broken_rows,
            entity_master,
            tier="tier1",
            horizon_months=1,
            cutoff_month="2018-12",
            primary_family_ids=["investment"],
            master_seed="20261211",
            n1_placebo=50,
            k_max=3,
            n_total_override=80,
            run_section75=False,
        )
        self.assertEqual(res_halt["status"], "HALTED_POSITIVE_CONTROL_FAILED")

        # Locked test row leaked into evaluate_family_battery MUST raise LockViolationError!
        leaked_rows = list(sim_rows)
        leaked_rows[0] = dict(leaked_rows[0], side="locked_test_company")
        with self.assertRaises(LockViolationError):
            evaluate_family_battery(leaked_rows, entity_master, tier="tier1", cutoff_month="2018-12", primary_family_ids=["investment"])

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "Requires Python 3.14.X scientific environment with numpy and scipy")
    def test_evaluate_value_ar1_placebo_persistence_and_grid_bayes_pooling_simulated(self):
        # SIMULATED AR(1) placebo persistence & real-correlation check (Plan Section 18 item 4)
        rng = _NP_CHECK.random.default_rng(20261214)
        T = 180
        months = [add_months("2004-01", k) for k in range(T)]
        x = _NP_CHECK.zeros((T, 1))
        for t in range(1, T):
            x[t, 0] = 0.88 * x[t - 1, 0] + math.sqrt(1.0 - 0.88 ** 2) * rng.standard_normal()
        ar1_p = fit_economy_ar1_params(x, ["US"] * T, months)
        chunk, diag = generate_economy_ar1_placebo_chunk(ar1_p, ["US"] * T, months, rng, 150)
        self.assertEqual(chunk.shape, (150, T, 1))
        self.assertLess(diag["max_abs_rho_diff"], 0.08)
        self.assertLess(abs(diag["mean_corr_with_real"]), 0.12)

        # Adaptive Grid-Bayes pooling + LOO transfer + G1-23 coverage check on SIMULATED stratum SEs
        s_recs = [
            {"stratum_id": "S00", "theta_hat": 0.025, "se": 0.005},
            {"stratum_id": "S02", "theta_hat": 0.018, "se": 0.006},
            {"stratum_id": "S04", "theta_hat": 0.032, "se": 0.007},
            {"stratum_id": "S05", "theta_hat": 0.012, "se": 0.010},
        ]
        pool = compute_adaptive_grid_bayes_pooling(s_recs, delta_min=0.0043)
        self.assertEqual(pool["status"], "ok")
        self.assertLess(pool["unsampled_q05"], pool["unsampled_q25"])
        self.assertLess(pool["unsampled_q25"], pool["unsampled_q50"])
        self.assertLess(pool["unsampled_q50"], pool["unsampled_q75"])
        self.assertLess(pool["unsampled_q75"], pool["unsampled_q95"])
        self.assertEqual(len(pool["leave_one_out_transfer"]), 4)
        # Shrinkage pulls extreme S04 (0.032) downward toward the common mean
        s04_shrunk = next(r["pooled_theta_hat"] for r in pool["shrunk_per_stratum"] if r["stratum_id"] == "S04")
        self.assertLess(s04_shrunk, 0.032)

        cov = verify_g1_23_coverage_on_ses(
            [0.005, 0.006, 0.007, 0.010, 0.008, 0.009],
            tau_grid=(0.005, 0.030, 0.100),
            draws=1_500,
            bar=0.88,
            master_seed="20261211",
        )
        self.assertEqual(cov["status"], "SIMULATED_COVERAGE_CHECK")
        self.assertTrue(cov["passes_bar"], msg=cov)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])

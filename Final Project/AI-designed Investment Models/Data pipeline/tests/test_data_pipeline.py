"""Comprehensive stdlib unit tests on SIMULATED and MADE-UP fixtures verifying Stage 0 Data pipeline/ modules and every planted fault in Version 4 Section 18.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity). Every number, company ID, secret value, and path used in these tests is MADE UP / SIMULATED inside temporary folders; nothing touches real Secrets/ or sends network requests.

Run from any folder:
    python3 -I -B "Final Project/AI-designed Investment Models/Data pipeline/tests/test_data_pipeline.py"
"""
import contextlib
import csv
import datetime
import io
import json
import math
import os
import shutil
import sys
import tempfile
import unittest
import unittest.mock
import zipfile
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
from core.stage4_parsers import (
    WELCH_GOYAL_FORBIDDEN_COLS,
    load_cbc_taiwan_table,
    load_ecb_ciss_monthly,
    load_epu_monthly,
    load_fed_ddp_xml_series,
    load_ken_french_monthly_zip,
    load_oecd_cli_multi,
    load_shiller_cape_monthly,
    load_treasury_avg_ir_notes,
    load_welch_goyal_monthly,
    select_single_zip_member,
)
from stages.stage3_align import (
    ALIGNED_TIER2_COLUMNS,
    _causal_split_adjusted_shares_at_month,
    _compute_firm_metrics_at_month,
    _convert_stmt_amount_to_price_currency,
    _deflate_local_amount_2025_usd,
    _load_dbnomics_period_map,
    _select_latest_annual_fundamental,
    _select_latest_expected_vol_fundamental,
    _select_latest_public_float_fundamental,
    _select_latest_shares_fundamental,
    _select_latest_statement_fundamental,
    _select_macro_row_option_b,
    add_months,
    classify_historical_sec_filer_status,
    compute_split_only_adjusted_tw_entries,
    compute_split_only_adjusted_us_entries,
    is_intra_month_split_date,
    map_sec_business_country_to_iso2,
    parse_roc_date_to_iso,
    parse_sec_companyfacts_for_entity,
    parse_twse_twt49u_bvps_eps,
    parse_twse_twt49u_events,
)
from stages.stage4_scale_up import (
    build_stage4_test_side_sample_draws,
    month_end_weekday_candidates,
    parse_twse_bwibbu_payload,
    parse_twse_mi_index_payload,
    plan_stage4_tw_train_expansion,
    plan_stage4_us_train_expansion,
    run_scale_up_fetch,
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


def setUpModule():
    """Fails closed when PAI_REQUIRE_SCIENTIFIC_STACK=1 and numpy/scipy/sklearn are unavailable, preventing silent skips."""
    if os.environ.get("PAI_REQUIRE_SCIENTIFIC_STACK") == "1":
        import importlib.util
        missing = [pkg for pkg in ("numpy", "scipy", "sklearn") if importlib.util.find_spec(pkg) is None]
        if missing or not HAS_NUMPY_SCIPY:
            raise RuntimeError(f"PAI_REQUIRE_SCIENTIFIC_STACK=1 requires numpy/scipy/sklearn; missing={missing}")
from stages.stage3_lock_and_fetch import (
    build_calendar_master_rows,
    build_cutoff_safe_model_stratum_id,
    build_locked_entity_master_rows,
    build_stage3_train_sample_draws,
    compute_is_very_complete_v1,
    count_locked_test_files_on_disk,
    find_reused_primary_symbols,
    run_fetch_batch_1,
    select_train_entities_for_fetch,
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
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            code, _, err = _run_cli(["--segments", "verify-pipeline", "--end-month", "2026-12", "--dry-run"], repo_root=fake_root)
        self.assertEqual(code, 2)
        self.assertIn("outside allowed window", err)

    def test_dry_run_and_json_config_fetch_nothing(self):
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            fake_paths = build_project_paths(fake_root)
            fake_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            fake_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            cfg = Path(tmp) / "cfg.json"
            cfg.write_text(json.dumps({"segments": ["fetch-terms-and-check-registry"], "dry_run": True}), encoding="utf-8")
            code, out, err = _run_cli(["--config", str(cfg)], repo_root=fake_root)
        self.assertEqual(code, 0, msg=err)
        self.assertIn("mode\tdry-run", out)
        self.assertIn("requests_sent\t0", out)
        self.assertIn("skip\ttiingo\tfallback_no_requests", out)
        self.assertIn("skip\tgoogle_finance\texcluded_by_terms", out)

    def test_gated_stages_refuse_without_prerequisites(self):
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            fake_paths = build_project_paths(fake_root)
            fake_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            fake_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            for seg in ("census-frame", "lock-splits", "fetch-batch-1", "score-locked-test"):
                code_dry, out_dry, _ = _run_cli(["--segments", seg, "--dry-run"], repo_root=fake_root)
                self.assertEqual(code_dry, 0)
                self.assertIn("requests_sent\t0", out_dry)
                code_live, out_live, _ = _run_cli(["--segments", seg], repo_root=fake_root)
                self.assertEqual(code_live, 2)
                self.assertIn("refused\t", out_live)

    def test_test_endpoints_refuses_without_pre1(self):
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            fake_paths = build_project_paths(fake_root)
            fake_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            fake_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            code, out, _ = _run_cli(["--segments", "test-endpoints"], repo_root=fake_root)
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

        # Post-cutoff 2-for-1 split invariance (genuine price halved + shares doubled) & NaN/Inf refusal
        mcap_before = compute_split_invariant_market_cap([{"raw_unadjusted_close": 80.0, "shares_outstanding": 500_000.0}])
        mcap_after = compute_split_invariant_market_cap([{"raw_unadjusted_close": 40.0, "shares_outstanding": 1_000_000.0}])
        self.assertAlmostEqual(mcap_before, 40_000_000.0, places=9)
        self.assertAlmostEqual(mcap_before, mcap_after, places=9)
        self.assertEqual(compute_log_envelope_target(120.0, 96.0, 100.0), compute_log_envelope_target(60.0, 48.0, 50.0))
        with self.assertRaises(UnitValidationError):
            compute_split_invariant_market_cap([{"adj_close": 40.0, "shares_outstanding": 500_000.0}])
        with self.assertRaises(UnitValidationError):
            compute_split_invariant_market_cap([{"raw_unadjusted_close": float("nan"), "shares_outstanding": 100.0}])
        with self.assertRaises(UnitValidationError):
            convert_amount_to_common_unit(float("inf"), scale="units", chain="1", period_fx_to_common=1.0, common_deflator_period=100.0, common_deflator_base=100.0)
        with self.assertRaises(UnitValidationError):
            compute_log_envelope_target(float("inf"), 90.0, 100.0)
        self.assertEqual(compute_adr_market_cap(float("nan"), 10.0, 100.0)["incalculable_reason"], "invalid_price_or_shares")
        self.assertEqual(detect_scale_jump_indices([10.0, float("nan"), 11.0, 11_000.0]), [3])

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
            for lock_f in ("gate1_parameters_v1.json", "gate1_parameters_v2.json", "gate1_parameters_v3.json", "gate1_parameters_v4.json", "gate1_parameters_v5.json", "d02_preregistration_v2.json"):
                (fake_paths["pipeline_dir"] / lock_f).write_bytes((real_paths["pipeline_dir"] / lock_f).read_bytes())
            (fake_paths["project_dir"] / "Data Sources.md").write_bytes((real_paths["project_dir"] / "Data Sources.md").read_bytes())
            ref_rel = Path("Data Downloads") / "Reference tools" / "check_reference_list.py"
            (fake_paths["project_dir"] / ref_rel).parent.mkdir(parents=True, exist_ok=True)
            (fake_paths["project_dir"] / ref_rel).write_bytes((real_paths["project_dir"] / ref_rel).read_bytes())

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
        self.assertEqual(frows[0]["debt_ex_op_lease"], "300.00")
        self.assertAlmostEqual(float(frows[0]["debt_to_assets"]), 0.30, places=6)
        self.assertAlmostEqual(float(frows[0]["debt_ex_op_lease_to_assets_ex_rou"]), 300.0 / 900.0, places=6)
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
        g1_cfg = real_root / "Final Project" / "AI-designed Investment Models" / "Data pipeline" / "gate1_parameters_v1.json"
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            c_dry, out_dry, err_dry = _run_cli(["--segments", "evaluate-value", "--dry-run"], repo_root=fake_root)
            self.assertEqual(c_dry, 0, msg=err_dry)
            self.assertIn("segment\tevaluate-value\tmode\tdry-run", out_dry)
            self.assertIn("d02_preregistration_present\tno_must_lock_D02_m_primary_before_real_run", out_dry)
            # Running without locked D-02 pre-registration MUST refuse with exit code 2 (without touching real_root/processed/run_records)
            c_ref, out_ref, _ = _run_cli(["--config", str(g1_cfg), "--segments", "evaluate-value"], repo_root=fake_root)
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

    def test_stage4_test_sample_draws_determinism_and_freeze_guards_simulated(self):
        # SIMULATED entity_master covering 2 TW strata + 1 US stratum across train_company & locked_test_company
        sim_em = []
        for idx in range(60):
            sid = "S02_tw_a" if idx < 20 else ("S05_tw_delisted" if idx < 40 else "S00_very_complete")
            jx = "TW" if idx < 40 else "US"
            side = "locked_test_company" if (idx % 5 == 0) else "train_company"
            sim_em.append({
                "entity_id": f"SIM_ENT_{idx:03d}",
                "jurisdiction_exchange": jx,
                "primary_symbol": f"SYM{idx:03d}",
                "sampling_stratum_id": sid,
                "side": side,
                "ipo_date": "2010-01-01",
                "delisting_date": "2019-06-01" if sid == "S05_tw_delisted" else "",
                "active_or_delisted": "delisted" if sid == "S05_tw_delisted" else "active",
            })

        nest1, samp1 = build_stage4_test_side_sample_draws(
            sim_em, master_seed="20261211", tw_test_per_stratum=3, us_vc_target=2, us_non_vc_per_stratum=1
        )
        nest2, samp2 = build_stage4_test_side_sample_draws(
            sim_em, master_seed="20261211", tw_test_per_stratum=3, us_vc_target=2, us_non_vc_per_stratum=1
        )
        self.assertEqual(nest1, nest2)
        self.assertEqual(samp1, samp2)
        self.assertEqual(len(nest1), 12)  # 60 / 5 locked_test_company rows
        self.assertTrue(all(r["side"] == "locked_test_company" for r in nest1))
        self.assertTrue(all(r["side"] == "locked_test_company" for r in samp1))
        self.assertEqual(len(samp1), 8)  # 3 + 3 TW + 2 US

        # Stage 4 frozen manifest overwrite guards MUST raise LockViolationError
        for frozen_name in ("gate2_parameters_v1.json", "stage4_nested_draw_order_test_v1.tsv", "stage4_test_side_sample_v1.tsv"):
            with self.assertRaises(LockViolationError):
                assert_not_frozen_overwrite(Path("/tmp") / frozen_name)

        # Training expansion planner prioritizes pre-2019 S05 delisted buffer first, then round-robin wave 2
        train_nest = [
            {
                "entity_id": f"TW_T{i:02d}",
                "jurisdiction_exchange": "TW",
                "primary_symbol": f"90{i:02d}",
                "sampling_stratum_id": "S05_tw_delisted",
                "side": "train_company",
                "stratum_draw_rank": str(i + 1),
                "ipo_date": "2010-01-01" if i < 6 else "2020-01-01",
                "delisting_date": "2015-05-01" if i < 6 else "2022-05-01",
            }
            for i in range(10)
        ]
        plan = plan_stage4_tw_train_expansion(
            train_nest, fetched_tw_syms=["9000"], target_pre19_per_stratum=2, delisted_pre19_buffer=2, target_total_per_stratum=8
        )
        waves = [r["expansion_wave"] for r in plan]
        self.assertEqual(waves[:3], ["wave1_pre19_n_min_fill"] * 3)  # goal = 2+2 = 4, already have 1 -> 3 needed in wave 1
        self.assertEqual(waves[3:], ["wave2_round_robin_scaleup"] * 4)  # total goal 8 - 1 existing - 3 wave1 = 4

    def test_stage4_twse_mi_index_bwibbu_and_anchor_option1_repair_simulated(self):
        # SIMULATED TWSE MI_INDEX payload (`tables` schema) + BWIBBU_d payload (7-col schema) + TWT49U BVPS/EPS
        sim_mi = {
            "stat": "OK",
            "date": "20150130",
            "tables": [
                {"fields": ["指數", "收盤指數"], "data": [["發行量加權股價指數", "9,361.91"]]},
                {
                    "fields": ["證券代號", "證券名稱", "成交股數", "開盤價", "最高價", "最低價", "收盤價"],
                    "data": [["9991", "SIM CORP", "1,000,000", "50.00", "52.00", "49.50", "51.20"]],
                },
            ],
        }
        stocks, mmeta = parse_twse_mi_index_payload(sim_mi)
        self.assertIn("9991", stocks)
        self.assertAlmostEqual(stocks["9991"]["close"], 51.20, places=6)
        self.assertAlmostEqual(mmeta["taiex_close"], 9361.91, places=4)

        sim_bw = {
            "stat": "OK",
            "fields": ["證券代號", "證券名稱", "殖利率(%)", "股利年度", "本益比", "股價淨值比", "財報年/季"],
            "data": [["9991", "SIM CORP", "4.50", "103", "12.50", "2.00", "103/3"]],
        }
        bw = parse_twse_bwibbu_payload(sim_bw)
        self.assertAlmostEqual(bw["9991"]["book_to_market"], 0.50, places=6)
        self.assertAlmostEqual(bw["9991"]["earnings_yield"], 0.08, places=6)
        self.assertAlmostEqual(bw["9991"]["div_yield_pct"], 4.50, places=6)

        sim_twt = [{
            "stat": "OK",
            "fields": ["資料日期", "股票代號", "權/息", "最近一次申報每股 (單位)淨值", "最近一次申報每股 (單位)盈餘"],
            "data": [["104年06月15日", "9991", "息", "25.50", "3.20"]],
        }]
        bv_map = parse_twse_twt49u_bvps_eps(sim_twt)
        self.assertEqual(bv_map["9991"], [("2015-06", 25.50, 3.20)])

        # SIMULATED FMSRFK with 3 months: month 1 has MI_INDEX close, month 2 has corrupted negative VWAP (repaired via TradeValue/TradeVolume) and no MI_INDEX close, month 3 has MI_INDEX close -> checks Anchor Option 1 + fallback + repair + implied shares
        sim_fms = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [
                ["104", "1", "55.00", "48.00", "50.00", "500,000,000", "10,000,000", "2.00"],
                ["104", "2", "58.00", "51.00", "-12.50", "540,000,000", "10,000,000", "2.50"],
                ["104", "3", "60.00", "53.00", "56.00", "560,000,000", "10,000,000", "2.00"],
            ],
        }]
        rows, diag = compute_split_only_adjusted_tw_entries(
            sim_fms,
            [],
            mi_close_by_month={"2015-01": 51.20, "2015-03": 57.50},
        )
        self.assertEqual(len(rows), 3)
        self.assertEqual(diag["neg_vwap_repaired"], 1)
        self.assertEqual(diag["mi_close_count"], 2)
        self.assertEqual(diag["vwap_fallback_count"], 1)
        # Month 1: raw_close = MI_INDEX 51.20, implied shares = 10M / 0.02 = 500M
        self.assertAlmostEqual(rows[0]["raw_close"], 51.20, places=6)
        self.assertAlmostEqual(rows[0]["implied_shares_fmsrfk"], 500_000_000.0, places=2)
        # Month 2: anchor is prior month's MI_INDEX close (51.20) -> prior_month_split_only_close; own close falls back to repaired VWAP 540M/10M = 54.00
        self.assertEqual(rows[1]["anchor_basis"], "prior_month_split_only_close")
        self.assertAlmostEqual(rows[1]["adj_anchor_prior_close"], 51.20, places=6)
        self.assertAlmostEqual(rows[1]["raw_vwap"], 54.00, places=6)
        self.assertAlmostEqual(rows[1]["raw_close"], 54.00, places=6)
        # Month 3: prior month (2015-02) fell back to VWAP -> anchor_basis explicitly flags VWAP fallback!
        self.assertEqual(rows[2]["anchor_basis"], "prior_month_twse_split_only_vwap")
        self.assertAlmostEqual(rows[2]["adj_anchor_prior_close"], 54.00, places=6)

    def test_stage4_parsers_welch_goyal_cbc_fed_xml_kf_oecd_and_option_b_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1. SIMULATED Welch-Goyal minimal .xlsx with forbidden FRED/Bloomberg columns (lty, ltr, corpr)
            wg_p = td / "sim_wg.xlsx"
            sheet_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
                '<row r="1">'
                '<c r="A1" t="inlineStr"><is><t>yyyymm</t></is></c>'
                '<c r="B1" t="inlineStr"><is><t>AAA</t></is></c>'
                '<c r="C1" t="inlineStr"><is><t>BAA</t></is></c>'
                '<c r="D1" t="inlineStr"><is><t>svar</t></is></c>'
                '<c r="E1" t="inlineStr"><is><t>ntis</t></is></c>'
                '<c r="F1" t="inlineStr"><is><t>lty</t></is></c>'
                '<c r="G1" t="inlineStr"><is><t>ltr</t></is></c>'
                '<c r="H1" t="inlineStr"><is><t>corpr</t></is></c>'
                '</row>'
                '<row r="2">'
                '<c r="A2"><v>201501</v></c>'
                '<c r="B2"><v>0.035</v></c>'
                '<c r="C2"><v>0.045</v></c>'
                '<c r="D2"><v>0.0021</v></c>'
                '<c r="E2"><v>0.012</v></c>'
                '<c r="F2"><v>0.025</v></c>'
                '<c r="G2"><v>0.010</v></c>'
                '<c r="H2"><v>0.015</v></c>'
                '</row>'
                '</sheetData></worksheet>'
            )
            wb_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                '<sheets><sheet name="Monthly" sheetId="1" r:id="rId1"/></sheets></workbook>'
            )
            rels_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                'Target="worksheets/sheet1.xml"/></Relationships>'
            )
            with zipfile.ZipFile(wg_p, "w") as zf:
                zf.writestr("xl/workbook.xml", wb_xml)
                zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
                zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
            wg = load_welch_goyal_monthly(wg_p)
            for forb in WELCH_GOYAL_FORBIDDEN_COLS:
                self.assertNotIn(forb, wg)
            self.assertAlmostEqual(wg["wg_baa_aaa_spread"]["2015-01"], 1.0, places=6)
            self.assertAlmostEqual(wg["wg_svar"]["2015-01"], 0.0021, places=6)
            self.assertAlmostEqual(wg["wg_ntis"]["2015-01"], 0.012, places=6)

            # 2. SIMULATED Taiwan CBC SDMX-JSON
            cbc_p = td / "sim_cbc.json"
            cbc_p.write_text(json.dumps({
                "data": {
                    "structure": {"dim0": [{"data": "M2"}], "dim1": [{"data": "YoY"}]},
                    "dataSets": [["2015M01", "6.15"], ["201502", "6.40"]],
                }
            }), encoding="utf-8")
            cols, cbc_mp = load_cbc_taiwan_table(cbc_p)
            self.assertEqual(cols, ["M2 | YoY"])
            self.assertAlmostEqual(cbc_mp["M2 | YoY"]["2015-01"], 6.15, places=6)
            self.assertAlmostEqual(cbc_mp["M2 | YoY"]["2015-02"], 6.40, places=6)

            # 3. SIMULATED Fed DDP XML zip (monthly YYYY-MM-DD & quarterly YYYY-Q#)
            fed_p = td / "sim_fed.zip"
            fed_xml = (
                '<root>'
                '<Series SERIES_NAME="RIFLGFCY02_N.M">'
                '<Obs TIME_PERIOD="2015-01-31" OBS_VALUE="0.55"/>'
                '<Obs TIME_PERIOD="2015-02-28" OBS_VALUE="ND"/>'
                '</Series>'
                '<Series SERIES_NAME="SUBLPDCILS_N.Q">'
                '<Obs TIME_PERIOD="2015-Q1" OBS_VALUE="12.5"/>'
                '</Series>'
                '</root>'
            )
            with zipfile.ZipFile(fed_p, "w") as zf:
                zf.writestr("H15_data.xml", fed_xml)
            fd = load_fed_ddp_xml_series(fed_p, ("RIFLGFCY02_N.M", "SUBLPDCILS_N.Q"))
            self.assertAlmostEqual(fd["RIFLGFCY02_N.M"]["2015-01"], 0.55, places=6)
            self.assertNotIn("2015-02", fd["RIFLGFCY02_N.M"])
            self.assertAlmostEqual(fd["SUBLPDCILS_N.Q"]["2015-03"], 12.5, places=6)

            # 4. SIMULATED Kenneth French CSV zip with -99.99 missing & Annual Factors block after blank line
            kf_p = td / "sim_kf.zip"
            kf_csv = (
                "SIMULATED Fama-French Factors\n"
                "\n"
                ",Mkt-RF,SMB,HML,RMW,CMA,RF\n"
                "201501,1.25,-0.50,-99.99,0.30,0.10,0.01\n"
                "201502,2.10,0.40,0.20,0.15,-0.05,0.01\n"
                "\n"
                "Annual Factors: January-December\n"
                "2015,10.0,1.0,2.0,3.0,4.0,0.1\n"
            )
            with zipfile.ZipFile(kf_p, "w") as zf:
                zf.writestr("factors.csv", kf_csv)
            kf = load_ken_french_monthly_zip(kf_p)
            self.assertEqual(sorted(kf.keys()), ["2015-01", "2015-02"])
            self.assertNotIn("HML", kf["2015-01"])  # -99.99 stripped as missing
            self.assertAlmostEqual(kf["2015-02"]["Mkt-RF"], 2.10, places=6)

            # 5. SIMULATED OECD CLI, ECB CISS & Treasury Avg IR
            oecd_p = td / "sim_oecd.csv"
            oecd_p.write_text("REF_AREA,TIME_PERIOD,OBS_VALUE\nUSA,2015-01,100.4\nEA19,2015-01,99.8\n", encoding="utf-8")
            oecd = load_oecd_cli_multi(oecd_p)
            self.assertAlmostEqual(oecd["US"]["2015-01"], 100.4, places=6)
            self.assertAlmostEqual(oecd["XM"]["2015-01"], 99.8, places=6)

            ciss_p = td / "sim_ciss.csv"
            ciss_p.write_text("TIME_PERIOD,OBS_VALUE\n2015-01-02,0.10\n2015-01-05,0.20\n", encoding="utf-8")
            self.assertAlmostEqual(load_ecb_ciss_monthly(ciss_p)["2015-01"], 0.15, places=9)

            tr_p = td / "sim_tr.json"
            tr_p.write_text(json.dumps({
                "data": [
                    {"security_desc": "Treasury Notes", "record_date": "2015-01-31", "avg_interest_rate_amt": "2.05"},
                    {"security_desc": "Treasury Bills", "record_date": "2015-01-31", "avg_interest_rate_amt": "0.10"},
                ]
            }), encoding="utf-8")
            self.assertAlmostEqual(load_treasury_avg_ir_notes(tr_p)["2015-01"], 2.05, places=6)

        # 6. Option B strict completed-quarter & completed-year enforcement on Stage 4 Fed quarterly + IMF annual columns
        base_cols = {
            "bis_credit_priv_gdp_adj_a": "150", "bis_credit_gap_adj_a": "1.0", "bis_dsr_priv": "14.0", "bis_credit_period_end": "2015-03",
            "bis_spp_yoy_pct": "3.0", "bis_spp_period_end": "2015-03",
            "us_corp_profits_bn": "2000", "us_corp_profits_12m_pct": "5.0", "us_corp_profits_period_end": "2015-03",
            "us_sloos_ci_tightening": "10.0", "us_chgdel_all_loans_pct": "2.1", "us_fed_dsr_pct": "9.8", "us_fed_q_period_end": "2015-03",
            "imf_cpi_annual_pct": "1.5", "imf_gov_debt_gdp": "104.0", "imf_real_gdp_growth": "2.7", "imf_current_account_gdp": "-2.2",
            "imf_unemp_rate": "5.3", "imf_gdp_per_capita_usd": "56000", "imf_gdp_per_capita_yoy_pct": "3.1",
            "imf_gdp_per_capita_ppp": "56000", "imf_gov_revenue_gdp": "31.0", "imf_gov_balance_gdp": "-3.5",
            "imf_priv_debt_gdp": "195.0", "imf_hh_debt_gdp": "79.0", "imf_nfc_debt_gdp": "116.0",
            "imf_annual_period_end": "2015-12",
        }
        prior_yr_row = dict(base_cols, bis_credit_period_end="2014-12", bis_spp_period_end="2014-12", us_corp_profits_period_end="2014-12", us_fed_q_period_end="2014-12", us_sloos_ci_tightening="-5.0", imf_unemp_rate="6.2", imf_priv_debt_gdp="190.0", imf_annual_period_end="2014-12")
        lookup = {
            ("US", "2014-12"): prior_yr_row,
            ("US", "2015-02"): base_cols,
        }
        opt_b, _ = _select_macro_row_option_b(lookup, "US", "2015-02")
        # In 2015-02, 2015-Q1 (2015-03) and 2015 annual (2015-12) have NOT ended yet -> MUST attach 2014-12 values!
        self.assertEqual(opt_b["us_fed_q_period_end"], "2014-12")
        self.assertEqual(opt_b["us_sloos_ci_tightening"], "-5.0")
        self.assertEqual(opt_b["imf_annual_period_end"], "2014-12")
        self.assertEqual(opt_b["imf_unemp_rate"], "6.2")
        self.assertEqual(opt_b["imf_priv_debt_gdp"], "190.0")

    def test_stage4_sec_extra_concepts_and_ratios_simulated(self):
        # SIMULATED 2-year SEC companyfacts verifying all 13 Stage 4 untapped XBRL tags + ratios + 12m growth
        def _mk_obs(v20, v21):
            return [
                {"form": "10-K", "end": "2020-12-31", "start": "2020-01-01", "fy": 2020, "fp": "FY", "filed": "2021-02-15", "val": v20},
                {"form": "10-K", "end": "2021-12-31", "start": "2021-01-01", "fy": 2021, "fp": "FY", "filed": "2022-02-15", "val": v21},
            ]
        sim_cf = {
            "facts": {
                "dei": {
                    "EntityCommonStockSharesOutstanding": {"units": {"shares": _mk_obs(100.0, 110.0)}},
                    "EntityPublicFloat": {"units": {"USD": _mk_obs(900.0, 1200.0)}},
                },
                "us-gaap": {
                    "Assets": {"units": {"USD": _mk_obs(1000.0, 1200.0)}},
                    "StockholdersEquity": {"units": {"USD": _mk_obs(400.0, 500.0)}},
                    "Revenues": {"units": {"USD": _mk_obs(500.0, 600.0)}},
                    "CostOfRevenue": {"units": {"USD": _mk_obs(200.0, 240.0)}},
                    "OperatingIncomeLoss": {"units": {"USD": _mk_obs(100.0, 120.0)}},
                    "NetIncomeLoss": {"units": {"USD": _mk_obs(80.0, 100.0)}},
                    "NetCashProvidedByUsedInOperatingActivities": {"units": {"USD": _mk_obs(110.0, 140.0)}},
                    "PaymentsToAcquirePropertyPlantAndEquipment": {"units": {"USD": _mk_obs(30.0, 20.0)}},
                    "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": _mk_obs(150.0, 240.0)}},
                    "LongTermDebtNoncurrent": {"units": {"USD": _mk_obs(200.0, 260.0)}},
                    "ShortTermBorrowings": {"units": {"USD": _mk_obs(50.0, 40.0)}},
                    "InterestExpense": {"units": {"USD": _mk_obs(10.0, 12.0)}},
                    "DepreciationDepletionAndAmortization": {"units": {"USD": _mk_obs(25.0, 30.0)}},
                    "ResearchAndDevelopmentExpense": {"units": {"USD": _mk_obs(40.0, 60.0)}},
                    "PaymentsForRepurchaseOfCommonStock": {"units": {"USD": _mk_obs(15.0, 25.0)}},
                    "StockRepurchasedDuringPeriodShares": {"units": {"shares": _mk_obs(2.0, 3.0)}},
                    "AssetsCurrent": {"units": {"USD": _mk_obs(300.0, 400.0)}},
                    "LiabilitiesCurrent": {"units": {"USD": _mk_obs(150.0, 200.0)}},
                    "EarningsPerShareDiluted": {"units": {"USD/shares": _mk_obs(0.80, 0.91)}},
                    "ShareBasedCompensationArrangementByShareBasedPaymentAwardFairValueAssumptionsExpectedVolatilityRate": {
                        "units": {"pure": _mk_obs(0.32, 0.35)}
                    },
                },
            }
        }
        frows, _ = parse_sec_companyfacts_for_entity("SIM_US_1", "0000000001", sim_cf)
        self.assertEqual(len(frows), 2)
        r21 = frows[1]
        # Gross profit = 600 - 240 = 360 -> gross_profitability = 360 / 1200 = 0.30
        self.assertAlmostEqual(float(r21["gross_profitability"]), 0.30, places=6)
        # EBITDA = 120 + 30 = 150 -> ebitda_margin = 150 / 600 = 0.25
        self.assertAlmostEqual(float(r21["ebitda_margin"]), 0.25, places=6)
        # Interest coverage = 120 / 12 = 10.0; current_ratio = 400 / 200 = 2.0
        self.assertAlmostEqual(float(r21["interest_coverage"]), 10.0, places=6)
        self.assertAlmostEqual(float(r21["current_ratio"]), 2.0, places=6)
        # FCF = 140 - 20 = 120 -> fcf_to_assets = 120 / 1200 = 0.10; accruals = (100 - 140)/1200 = -1/30
        self.assertAlmostEqual(float(r21["fcf_to_assets"]), 0.10, places=6)
        self.assertAlmostEqual(float(r21["accruals_to_assets"]), -40.0 / 1200.0, places=6)
        # Net debt = (260 + 40 - 240) = 60 -> net_debt_to_assets = 60 / 1200 = 0.05
        self.assertAlmostEqual(float(r21["net_debt_to_assets"]), 0.05, places=6)
        self.assertAlmostEqual(float(r21["roe"]), 100.0 / 500.0, places=6)
        self.assertAlmostEqual(float(r21["rd_to_assets"]), 60.0 / 1200.0, places=6)
        self.assertAlmostEqual(float(r21["expected_vol"]), 0.35, places=6)
        self.assertAlmostEqual(float(r21["eps_diluted"]), 0.91, places=6)
        # 12m growth: assets 1200/1000 - 1 = 0.20, revenue 600/500 - 1 = 0.20, shares log(110/100)
        self.assertAlmostEqual(float(r21["asset_growth_12m"]), 0.20, places=6)
        self.assertAlmostEqual(float(r21["revenue_growth_12m"]), 0.20, places=6)
        self.assertAlmostEqual(float(r21["share_issuance_12m"]), math.log(110.0 / 100.0), places=6)


class TestCalibrationDiagnostics(unittest.TestCase):
    """SIMULATED and MADE-UP verification tests for core/calibration_diagnostics.py."""

    @staticmethod
    def _has_scientific_stack():
        import importlib.util
        return all(importlib.util.find_spec(p) is not None for p in ("numpy", "scipy", "sklearn"))

    def test_load_refuses_locked_test_and_private_identifier_guard(self):
        from core.calibration_diagnostics import assert_no_private_identifiers, load_open_q1_tier2_h1_and_tw_entries

        assert_no_private_identifiers({"ok": [1, 2, {"summary": "no secrets or entity keys"}]})
        with self.assertRaises(LockViolationError):
            assert_no_private_identifiers({"nested": {"raw_close": 12.34}})
        with self.assertRaises(LockViolationError):
            assert_no_private_identifiers({"nested": ["ok", "leaked E_TW_0001 string"]})

        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "processed" / "aligned_base").mkdir(parents=True)
            (d / "processed" / "locks").mkdir(parents=True)
            (d / "processed" / "aligned_base" / "aligned_tier2_train.tsv").write_text(
                "entity_id\tside\thorizon_months\tcutoff_2018_pair_role\ttarget_status\tbuy_month\tsell_month\n"
                "SIM_1\tlocked_test_company\t1\tin_cutoff_train_pair\tobserved_full_month\t2015-01\t2015-02\n",
                encoding="utf-8",
            )
            with self.assertRaises(LockViolationError):
                load_open_q1_tier2_h1_and_tw_entries(d)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy/sklearn")
    def test_calibration_metrics_classifications_simulated(self):
        import numpy as np
        from core.calibration_diagnostics import compute_calibration_metrics

        n = 4_000
        # 1. Exact uniform grid -> calibrated
        u_cal = (np.arange(n, dtype=np.float64) + 0.5) / n
        r_cal = compute_calibration_metrics(u_cal)
        self.assertEqual(r_cal["calibration_verdict"], "calibrated")

        # 2. Overconfident (concentrated in tails near 0 and 1, away from 0.5)
        u_over = np.concatenate([np.full(400, 0.01), np.linspace(0.06, 0.94, 3_200), np.full(400, 0.99)])
        r_over = compute_calibration_metrics(u_over)
        self.assertIn(r_over["calibration_verdict"], ("overconfident", "overconfident_in_tails_underconfident_in_center"))

        # 3. Overconfident in tails + underconfident in center (heavy-tail mismatch)
        u_mix = np.concatenate([np.full(260, 0.01), np.full(260, 0.99), np.full(2_480, 0.45), np.linspace(0.06, 0.94, 1_000)])
        r_mix = compute_calibration_metrics(u_mix)
        self.assertEqual(r_mix["calibration_verdict"], "overconfident_in_tails_underconfident_in_center")

        # 4. Underconfident (compressed inside [0.15, 0.85])
        u_under = np.linspace(0.15, 0.85, n)
        r_under = compute_calibration_metrics(u_under)
        self.assertEqual(r_under["calibration_verdict"], "underconfident")

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy/sklearn")
    def test_heavy_tailed_m_and_scale_coupled_mw_simulated(self):
        import numpy as np
        from scipy import stats as sp_stats
        from core.calibration_diagnostics import (
            _fit_joint_mw_model_fold,
            _score_joint_mw_model_fold,
            benchmark_joint_mw_dependence,
            benchmark_m_distributions,
            benchmark_w_distributions_and_skew,
            run_simulated_null_calibration_check,
        )

        # Build SIMULATED 25-company x 48-month panel with scale-coupled heavy-tailed m | w and LogNormal w + 2 zeros
        rng = np.random.default_rng(20261214)
        n_cos = 25
        n_mos = 48
        em_rows = []
        t2_rows = []
        for c_i in range(n_cos):
            eid = f"SIM_TW_{c_i:03d}"
            em_rows.append({"entity_id": eid, "side": "train_company", "sampling_stratum_id": "SIM_S0", "jurisdiction_exchange": "TW", "delisting_date": ""})
        for c_i in range(n_cos):
            eid = f"SIM_TW_{c_i:03d}"
            fold = (c_i % 5) + 1
            for t in range(n_mos):
                yr = 2012 + (t // 12)
                mo = (t % 12) + 1
                ym = f"{yr:04d}-{mo:02d}"
                z_val = float(rng.normal(-2.0, 0.55))
                w_val = 0.0 if (c_i < 2 and t == 0) else math.exp(z_val)
                sig_m = math.exp(-2.6 + 0.75 * ((z_val + 2.0) / 0.55))
                m_val = float(sig_m * sp_stats.t.rvs(df=4.0, random_state=rng))
                t2_rows.append({
                    "entity_id": eid,
                    "side": "train_company",
                    "train_cv_fold": str(fold),
                    "sampling_stratum_id": "SIM_S0",
                    "jurisdiction_exchange": "TW",
                    "home_economy_iso2": "TW",
                    "buy_month": ym,
                    "sell_month": ym,
                    "month": ym,
                    "m_direction": str(m_val),
                    "w_gap": str(w_val),
                    "lag1_w_gap": str(abs(float(rng.normal(0.15, 0.05)))),
                    "trailing_12m_div_yield": str(abs(float(rng.normal(0.03, 0.01)))),
                    "imf_cpi_annual_pct": "1.2",
                    "imf_gov_debt_gdp": "35.0",
                    "bis_real_eer_broad": "100.0",
                    "imf_current_account_gdp": "12.0",
                })

        # 1. Suite 2A: Student-t beats Normal on heavy-tailed scale-mixed df=4 simulated data (higher Score & smaller overall PIT/calibration error)
        res_m = benchmark_m_distributions(t2_rows, em_rows)
        tb_m = res_m["unconditional_all_q1"]["splits"]["purged_time_block"]
        self.assertGreater(tb_m["m_student_t"]["ipw_m_score"], tb_m["m_normal"]["ipw_m_score"])
        self.assertLess(tb_m["m_student_t"]["calibration"]["mean_abs_cal_error_50_95"], tb_m["m_normal"]["calibration"]["mean_abs_cal_error_50_95"])
        self.assertLess(tb_m["m_student_t"]["calibration"]["pit_ks_stat"], tb_m["m_normal"]["calibration"]["pit_ks_stat"])

        # 2. Suite 2B: scale-coupled Student-t beats indep_normal on Score & high-w tail calibration + exact proper conditional density integral == 1.0 check
        res_j = benchmark_joint_mw_dependence(t2_rows[:n_cos * n_mos], em_rows)
        tb_j = res_j["joint_density_benchmarks"]["unconditional_all_q1"]["splits"]["purged_time_block"]
        self.assertGreater(tb_j["scale_coupled_student_t_hurdle_ln"]["ipw_joint_score"], tb_j["indep_normal_hurdle_ln"]["ipw_joint_score"])
        self.assertGreater(
            tb_j["scale_coupled_student_t_hurdle_ln"]["regime_m_calibration"]["high_w"]["coverages"]["95pct"]["empirical"],
            tb_j["indep_normal_hurdle_ln"]["regime_m_calibration"]["high_w"]["coverages"]["95pct"]["empirical"],
        )
        m_all = np.array([float(r["m_direction"]) for r in t2_rows], dtype=np.float64)
        w_all = np.array([float(r["w_gap"]) for r in t2_rows], dtype=np.float64)
        mod_sc = _fit_joint_mw_model_fold(np.zeros((len(m_all), 0)), m_all, w_all, "scale_coupled_student_t_hurdle_ln")
        m_grid = np.linspace(-2.5, 2.5, 5_001)
        sc_grid = _score_joint_mw_model_fold(mod_sc, np.zeros((len(m_grid), 0)), m_grid, np.full_like(m_grid, 0.18))
        pdf_m_given_w = np.power(10.0, sc_grid["m_given_w_log10"])
        self.assertAlmostEqual(float(np.trapezoid(pdf_m_given_w, m_grid)), 1.0, places=3)

        # 3. Suite 2C: Hurdle-LogNormal +5% zero shift strictly smaller in magnitude than Shifted-LogNormal (c=0.001)
        res_w = benchmark_w_distributions_and_skew(t2_rows, em_rows)
        tb_w = res_w["splits"]["purged_time_block"]
        self.assertLess(abs(tb_w["hurdle_lognormal"]["like_for_like_shift_on_pos_w"]), abs(tb_w["shifted_lognormal_c0001"]["like_for_like_shift_on_pos_w"]))
        # Verify analytical delta_log10(1 - p0) matches actual +5% zero shift within 0.001 Score units
        self.assertAlmostEqual(tb_w["hurdle_lognormal"]["like_for_like_shift_on_pos_w"], res_w["analytical_5pct_zero_delta_log10_1mp0"], places=2)

        # 4. Suite 2D: SIMULATED null calibration small fast run
        null_res = run_simulated_null_calibration_check(master_seed="20261211", n_worlds=5, n_placebo=20, n_companies=12, n_months=25)
        self.assertEqual(null_res["data_origin"], "SIMULATED")
        self.assertEqual(null_res["n_worlds"], 5)


class TestAudit098ce9cDefectMitigations(unittest.TestCase):
    """SIMULATED and isolated regression tests verifying all commit-098ce9c defect mitigations and Option 2A Student-t(m) upgrades."""

    @staticmethod
    def _build_sim_em_and_rows(n_cos=24, months=None, *, seed_text="20261211", strata_split=True):
        """Creates deterministic SIMULATED entity master and open Tier 2 rows without touching real data. Pure function."""
        import numpy as np

        months = months or [f"2010-{m:02d}" for m in range(1, 13)]
        rng = np.random.default_rng(int(seed_text))
        em = []
        rows = []
        for idx in range(n_cos):
            eid = f"SIM_CO_{idx:03d}"
            sid = "S00_very_complete" if (not strata_split or idx % 2 == 0) else "S01_mid"
            em.append({"entity_id": eid, "sampling_stratum_id": sid, "side": "train_company"})
        for _ in range(max(0, 120 - n_cos)):
            idx = len(em)
            sid = "S00_very_complete" if (not strata_split or idx % 2 == 0) else "S01_mid"
            em.append({"entity_id": f"SIM_UNOBS_{idx:03d}", "sampling_stratum_id": sid, "side": "train_company"})

        for m_i, ym in enumerate(months):
            buy_m = ym
            next_m = f"2010-{m_i + 2:02d}" if m_i + 2 <= 12 else "2011-01"
            eco_signal = 0.8 * math.sin(m_i * 0.7)
            for idx in range(n_cos):
                eid = f"SIM_CO_{idx:03d}"
                sid = "S00_very_complete" if (not strata_split or idx % 2 == 0) else "S01_mid"
                mcap = 100.0 + 15.0 * idx + 5.0 * math.cos(idx + m_i)
                lag_w = 0.04 + 0.015 * ((idx + m_i) % 3)
                noise_t = float(rng.standard_t(3.0) * 0.04)
                m_val = 0.002 + 0.025 * eco_signal + noise_t
                w_val = max(0.005, 0.02 + 0.55 * lag_w + float(abs(rng.normal(0.0, 0.004))))
                rows.append({
                    "entity_id": eid,
                    "jurisdiction_exchange": "US",
                    "home_economy_iso2": "US",
                    "sampling_stratum_id": sid,
                    "side": "train_company",
                    "train_cv_fold": str((idx % 5) + 1),
                    "month": buy_m,
                    "buy_month": buy_m,
                    "sell_month": next_m,
                    "horizon_months": "1",
                    "input_period_end": buy_m,
                    "macro_input_period_end": buy_m,
                    "fund_input_period_end": buy_m,
                    "m_direction": str(m_val),
                    "w_gap": str(w_val),
                    "lag1_w_gap": str(lag_w),
                    "cbpol_rate": str(eco_signal),
                    "us_fedfunds_rate": str(eco_signal * 0.9),
                    "real_2025_usd_mcap_fx": str(mcap),
                    "book_to_market": str(0.5 + 0.02 * idx),
                    "status_flag": "observed_full_month",
                    "target_status": "observed_full_month",
                    "cutoff_2018_pair_role": "in_cutoff_train_pair",
                })
        return em, rows

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def02_student_t_em_batched_parity_and_heavy_tail(self):
        from stages.stage3_evaluate import _fit_student_t_em_fixed_df

        rng = _NP_CHECK.random.default_rng(20261211)
        A = _NP_CHECK.column_stack([_NP_CHECK.ones(60), rng.normal(0.0, 1.0, (60, 2))])
        m_sim = A @ _NP_CHECK.array([0.005, 0.03, -0.02]) + rng.standard_t(3.0, 60) * 0.04
        for nu in (2.5, 6.0):
            b1, s1 = _fit_student_t_em_fixed_df(A, m_sim, nu)
            A_batch = _NP_CHECK.stack([A, A[:, [0, 2, 1]], rng.normal(0.0, 1.0, (60, 3))], axis=0)
            bB, sB = _fit_student_t_em_fixed_df(A_batch, m_sim, nu)
            self.assertLess(float(_NP_CHECK.max(_NP_CHECK.abs(b1 - bB[0]))), 1e-11)
            self.assertLess(abs(float(s1) - float(sB[0])), 1e-11)

        em, rows = self._build_sim_em_and_rows(n_cos=20)
        dp = compute_realized_stratum_ipw_weights([r["entity_id"] for r in rows], em, side="train_company")["draw_prob_by_company"]
        X_c = _NP_CHECK.array([[float(r["cbpol_rate"])] for r in rows], dtype=_NP_CHECK.float64)
        m_v = _NP_CHECK.array([float(r["m_direction"]) for r in rows], dtype=_NP_CHECK.float64)
        w_v = _NP_CHECK.array([float(r["w_gap"]) for r in rows], dtype=_NP_CHECK.float64)
        eids = [r["entity_id"] for r in rows]
        folds = build_purged_time_block_folds(rows, tier="tier2", horizon_months=1)

        ev_norm = evaluate_cv_model_pair(X_c, m_v, w_v, eids, folds, dp, m_distribution="normal")
        ev_stud = evaluate_cv_model_pair(X_c, m_v, w_v, eids, folds, dp, m_distribution="student_t")
        self.assertGreater(ev_stud["cand_ipw_score"], ev_norm["cand_ipw_score"])

        uniq_cos = sorted(set(eids))
        c_to_i = {c: i for i, c in enumerate(uniq_cos)}
        c_idx = _NP_CHECK.array([c_to_i[c] for c in eids], dtype=_NP_CHECK.int64)
        raw_w = _NP_CHECK.array([1.0 / dp[c] for c in uniq_cos], dtype=_NP_CHECK.float64)
        batched = evaluate_cv_gain_batched_placebos(
            X_c[None, ...],
            m_v,
            w_v,
            c_idx,
            len(uniq_cos),
            raw_w / _NP_CHECK.sum(raw_w),
            folds,
            ev_stud["base_ipw_score"],
            m_distribution="student_t",
            fixed_m_dfs_by_fold=ev_stud["fold_m_dfs"],
        )
        self.assertLess(abs(float(batched[0]) - float(ev_stud["gain_ipw"])), 1e-11)

        bat = evaluate_family_battery(
            rows,
            em,
            tier="tier2",
            horizon_months=1,
            cutoff_month="2018-12",
            primary_family_ids=["policy_short_rates"],
            n1_placebo=19,
            n_total_override=19,
            run_section75=False,
            m_distribution="student_t",
        )
        self.assertEqual(bat["status"], "ok")
        self.assertIn("Option 2A Student-t(m)", bat["model_story"])

    def test_def04_s05_feasible_pool_override(self):
        sim_em = (
            [{"entity_id": f"S05_{i:03d}", "sampling_stratum_id": "S05_rest", "side": "train_company"} for i in range(211)]
            + [{"entity_id": f"S01_{i:03d}", "sampling_stratum_id": "S01_a", "side": "train_company"} for i in range(100)]
        )
        def_w = compute_realized_stratum_ipw_weights(["S05_000", "S01_000"], sim_em, side="train_company")
        ov_w = compute_realized_stratum_ipw_weights(
            ["S05_000", "S01_000"],
            sim_em,
            side="train_company",
            feasible_pool_overrides={"S05_rest": {"n_side_pool": 161, "n_frame_total": 201}},
        )
        self.assertAlmostEqual(def_w["ipw_weight_by_company"]["S05_000"], 211.0, places=12)
        self.assertAlmostEqual(ov_w["ipw_weight_by_company"]["S05_000"], 161.0, places=12)
        self.assertTrue(ov_w["stratum_details"]["S05_rest"]["pool_overridden"])
        with self.assertRaises(ValueError):
            compute_realized_stratum_ipw_weights(
                ["S05_000"], sim_em, side="train_company", feasible_pool_overrides={"S05_rest": {"n_side_pool": 0}}
            )

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def06_frozen_gate1_override_refused(self):
        from core.locks import merge_frozen_gate1_with_addon_config
        from core.run_record import sha256_file
        from stages.stage3_evaluate import run_evaluate_value

        base_lock = {
            "frozen": True,
            "decisions": {"G1-05": {"seed": "20261211", "k": 5}, "G1-24": {"n_eff_min": 30}},
        }
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(
                base_lock,
                {"frozen": True, "decisions": {"G1-05": {"seed": "20261211", "k": 5}, "G1-24": {"n_eff_min": 5}}},
            )
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(
                base_lock,
                {"decisions": {"G1-05": {"seed": "20261211", "k": 5}}},
            )
        merged = merge_frozen_gate1_with_addon_config(
            base_lock,
            {"frozen": True, "decisions": {"G1-05": {"seed": "20261211"}}, "d02_preregistration": {"cutoff_month": "2018-12"}},
        )
        self.assertEqual(merged["decisions"]["G1-05"]["k"], 5)
        self.assertEqual(merged["decisions"]["G1-24"]["n_eff_min"], 30)
        self.assertEqual(merged["d02_preregistration"]["cutoff_month"], "2018-12")

        v1_doc = json.loads((PIPELINE_DIR / "gate1_parameters_v1.json").read_text(encoding="utf-8"))
        d02_doc = json.loads((PIPELINE_DIR / "d02_preregistration_v1.json").read_text(encoding="utf-8"))
        m_v1_d02 = merge_frozen_gate1_with_addon_config(v1_doc, d02_doc)
        g19_merged = m_v1_d02["decisions"]["G1-19_primary_result_and_winning_rule"]
        self.assertIn("primary_tuple", g19_merged)
        self.assertEqual(g19_merged["winner_selection_rule"], v1_doc["decisions"]["G1-19_primary_result_and_winning_rule"]["winner_selection_rule"])
        self.assertAlmostEqual(g19_merged["z_bound"], d02_doc["decisions"]["G1-19_primary_result_and_winning_rule"]["z_bound"], places=12)
        self.assertTrue(m_v1_d02["frozen"])
        v3_doc = json.loads((PIPELINE_DIR / "gate1_parameters_v3.json").read_text(encoding="utf-8"))
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(v3_doc, d02_doc)

        real_v2 = (PIPELINE_DIR / "gate1_parameters_v2.json").read_text(encoding="utf-8")
        v2_doc = json.loads(real_v2)
        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            fake_pipe = tmp_root / "Final Project" / "AI-designed Investment Models" / "Data pipeline"
            fake_pipe.mkdir(parents=True, exist_ok=True)
            v2_p = fake_pipe / "gate1_parameters_v2.json"
            v2_p.write_text(real_v2, encoding="utf-8")
            tampered = dict(v2_doc)
            tampered["gate1_parameters_v2_sha256"] = sha256_file(v2_p)
            tampered_dec = json.loads(json.dumps(v2_doc["decisions"]))
            tampered_dec["G1-24_thresholds_and_tolerances"]["n_eff_min"] = 5
            tampered["decisions"] = tampered_dec
            tampered["d02_preregistration"] = {
                "cutoff_month": "2018-12",
                "primary_tests": [{"tier": "tier2", "horizon_months": 1, "families": ["policy_short_rates"]}],
            }

            paths_d = build_project_paths(tmp_root)
            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                code = run_evaluate_value(paths_d, tampered, ["--segments", "evaluate-value"])
            self.assertEqual(code, 2)
            self.assertIn("refused\t", out_buf.getvalue().lower())

    def test_def07_untracked_py_dirty_and_error_run_record(self):
        import subprocess
        from core.run_record import current_git_working_tree_dirty

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "pipeline").mkdir(parents=True)
            (repo / "unrelated.txt").write_text("hi\n", encoding="utf-8")
            (repo / "pipeline" / "module_a.py").write_text("X = 1\n", encoding="utf-8")
            git_env = {"GIT_TERMINAL_PROMPT": "0"}
            subprocess.run(["git", "init", "--quiet"], cwd=repo, check=True, env=git_env)
            subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", "unrelated.txt", "pipeline/module_a.py"],
                cwd=repo,
                check=True,
                env=git_env,
            )
            subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-m", "init"],
                cwd=repo,
                check=True,
                env=git_env,
            )
            self.assertFalse(current_git_working_tree_dirty(repo))

            (repo / "pipeline" / "module_b.py").write_text("NEW = 1\n", encoding="utf-8")
            self.assertTrue(current_git_working_tree_dirty(repo))
            rec = build_run_record_dict(segment="test", argv=["x"], seed_text="0", repo_root=repo)
            self.assertTrue(rec["git_working_tree_dirty"])

            # Error run-record creation on CLI failure
            real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
            fake_paths = build_project_paths(repo)
            fake_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            fake_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            c_err, _, _ = _run_cli(["--segments", "evaluate-value", "--stage", "stage3"], repo_root=repo)
            self.assertEqual(c_err, 2)
            err_rec_p = fake_paths["run_records_dir"] / "evaluate-value_error_run_record.json"
            self.assertTrue(err_rec_p.is_file())
            err_doc = json.loads(err_rec_p.read_text(encoding="utf-8"))
            self.assertEqual(err_doc["summary"]["status"], "error")
            self.assertEqual(err_doc["summary"]["exit_code"], 2)
            hist_files = list((fake_paths["run_records_dir"] / "history").glob("evaluate-value_error_run_record_*.json"))
            self.assertGreaterEqual(len(hist_files), 1)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def09_tier1_mask_covers_all_stage4_columns(self):
        import csv
        from stages.stage3_align import ALIGNED_TIER1_COLUMNS, TIER1_MASK_FIRM_COLS, TIER1_MASK_MACRO_COLS
        from stages.stage3_evaluate import _load_open_q1_rows_from_aligned_tsv

        self.assertEqual(len(TIER1_MASK_MACRO_COLS), 83)
        self.assertEqual(len(TIER1_MASK_FIRM_COLS), 33)
        self.assertIn("raw_unadj_mcap_local", TIER1_MASK_FIRM_COLS)
        self.assertNotIn("anchor_basis_used", TIER1_MASK_FIRM_COLS)

        with tempfile.TemporaryDirectory() as td:
            tsv_p = Path(td) / "aligned_tier1_train.tsv"
            base_row = {col: "" for col in ALIGNED_TIER1_COLUMNS}
            base_row.update({
                "entity_id": "SIM_E1",
                "jurisdiction_exchange": "US",
                "home_economy_iso2": "US",
                "sampling_stratum_id": "S00_very_complete",
                "side": "train_company",
                "target_status": "observed_full_month",
                "cutoff_2018_role": "in_cutoff_train_months",
                "cutoff_2022_role": "in_cutoff_train_months",
                "m_direction": "0.01",
                "w_gap": "0.02",
                "anchor_basis_used": "mi_index_close",
            })
            for c in TIER1_MASK_MACRO_COLS + TIER1_MASK_FIRM_COLS:
                if c in base_row:
                    base_row[c] = "1.23"
            row_keep = dict(base_row, month="2018-06", macro_tier1_masked_2018="in_cutoff", fund_tier1_masked_2018="in_cutoff")
            row_mask = dict(base_row, month="2018-12", macro_tier1_masked_2018="period_ends_after_cutoff", fund_tier1_masked_2018="period_ends_after_cutoff")
            with open(tsv_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow(row_keep)
                w.writerow(row_mask)

            loaded, _ = _load_open_q1_rows_from_aligned_tsv(tsv_p, tier="tier1", cutoff_month="2018-12")
            self.assertEqual(len(loaded), 2)
            for c in TIER1_MASK_MACRO_COLS + TIER1_MASK_FIRM_COLS:
                if c in loaded[1]:
                    self.assertEqual(loaded[1][c], "", msg=f"Column {c} was not masked on post-cutoff row")
                    self.assertEqual(loaded[0][c], "1.23")
            self.assertEqual(loaded[1]["anchor_basis_used"], "mi_index_close")

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def10_n_eff_min_frame_establishment_label(self):
        # Unequal inclusion across 16+1 companies gives Kish n_eff < 30
        em_a, rows_a = self._build_sim_em_and_rows(n_cos=16, strata_split=False)
        for i in range(100):
            em_a.append({"entity_id": f"SIM_EXTRA_{i:03d}", "sampling_stratum_id": "S01_mid", "side": "train_company"})
        em_a.append({"entity_id": "SIM_HEAVY_0", "sampling_stratum_id": "S01_mid", "side": "train_company"})
        for r in list(rows_a):
            if r["entity_id"] == "SIM_CO_000":
                rows_a.append(dict(r, entity_id="SIM_HEAVY_0", sampling_stratum_id="S01_mid"))
        bat = evaluate_family_battery(
            rows_a,
            em_a,
            tier="tier2",
            horizon_months=1,
            cutoff_month="2018-12",
            primary_family_ids=["policy_short_rates"],
            n1_placebo=19,
            n_total_override=19,
            n_eff_min=30,
            run_section75=False,
        )
        vt = bat["verdict_table"]["policy_short_rates"]
        self.assertLess(vt["n_eff_kish"], 30.0)
        self.assertFalse(vt["meets_n_eff_min"])
        self.assertEqual(vt["frame_establishment_status"], "not established for the frame")

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def11_section75_min_company_floor_and_time_block_se(self):
        em_small, rows_small = self._build_sim_em_and_rows(n_cos=10)
        dp_small = compute_realized_stratum_ipw_weights([r["entity_id"] for r in rows_small], em_small, side="train_company")["draw_prob_by_company"]
        folds_small = build_purged_time_block_folds(rows_small, tier="tier2", horizon_months=1)
        res_small = run_section75_candidate_ladder(
            rows_small,
            ["policy_short_rates", "size_valuation"],
            CANDIDATE_SPEC_BY_ID,
            folds_small,
            dp_small,
            tier="tier2",
            entity_master_rows=em_small,
            min_common_companies=15,
        )
        self.assertEqual(res_small["status"], "insufficient_common_companies_below_floor")
        self.assertEqual(res_small["n_common_companies"], 10)

        em_big, rows_big = self._build_sim_em_and_rows(n_cos=18)
        dp_big = compute_realized_stratum_ipw_weights([r["entity_id"] for r in rows_big], em_big, side="train_company")["draw_prob_by_company"]
        folds_big = build_purged_time_block_folds(rows_big, tier="tier2", horizon_months=1)
        res_big = run_section75_candidate_ladder(
            rows_big,
            ["policy_short_rates", "size_valuation"],
            CANDIDATE_SPEC_BY_ID,
            folds_big,
            dp_big,
            tier="tier2",
            entity_master_rows=em_big,
            min_common_companies=15,
        )
        self.assertEqual(res_big["status"], "ok")
        self.assertEqual(res_big["n_common_companies"], 18)
        sel = res_big["selection"]
        self.assertTrue(sel["use_time_block_se_floor"])
        for lrow in sel["ladder_table"]:
            if lrow["paired_se_time_block"] is not None and lrow["model_id"] != sel["diagnostic_strictly_highest_model_id"]:
                self.assertAlmostEqual(lrow["paired_se"], max(lrow["paired_se_company"], lrow["paired_se_time_block"]), places=12)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def12_secondary_exact_rational_and_exploratory_label(self):
        from core.scoring import exact_placebo_p_le

        self.assertTrue(exact_placebo_p_le(4, 99, 1, 20))
        self.assertFalse(exact_placebo_p_le(5, 99, 1, 20))
        self.assertEqual(
            classify_family_across_strata(
                "Exploratory signal (unadjusted)",
                "Gain shown",
                [{"verdict": "Exploratory signal (unadjusted)", "excess_gain": 0.02}],
            ),
            "General",
        )

        # Strong SIMULATED signal on 60 companies (30 S00 + 30 S01)
        em = (
            [{"entity_id": f"S00_{i:02d}", "sampling_stratum_id": "S00_very_complete", "side": "train_company"} for i in range(30)]
            + [{"entity_id": f"S01_{i:02d}", "sampling_stratum_id": "S01_mid", "side": "train_company"} for i in range(30)]
        )
        rows = []
        rng = _NP_CHECK.random.default_rng(20261211)
        for m_i in range(1, 13):
            bm = f"2010-{m_i:02d}"
            sm = f"2010-{m_i + 1:02d}" if m_i < 12 else "2011-01"
            for r_ent in em:
                eid = r_ent["entity_id"]
                lag_w = 0.03 + 0.02 * ((int(eid[-2:]) + m_i) % 4)
                sz = 100.0 + 300.0 * (int(eid[-2:]) / 30.0)
                m_val = 0.05 * math.log(sz) - 0.15 + float(rng.normal(0.0, 0.015))
                w_val = max(0.005, 0.02 + 0.6 * lag_w + float(abs(rng.normal(0.0, 0.003))))
                rows.append({
                    "entity_id": eid,
                    "jurisdiction_exchange": "US",
                    "home_economy_iso2": "US",
                    "sampling_stratum_id": r_ent["sampling_stratum_id"],
                    "side": "train_company",
                    "train_cv_fold": str((int(eid[-2:]) % 5) + 1),
                    "month": bm,
                    "buy_month": bm,
                    "sell_month": sm,
                    "horizon_months": "1",
                    "input_period_end": bm,
                    "macro_input_period_end": bm,
                    "fund_input_period_end": bm,
                    "m_direction": str(m_val),
                    "w_gap": str(w_val),
                    "lag1_w_gap": str(lag_w),
                    "real_2025_usd_mcap_fx": str(sz),
                    "book_to_market": str(0.5 + 0.01 * int(eid[-2:])),
                    "status_flag": "observed_full_month",
                    "target_status": "observed_full_month",
                    "cutoff_2018_pair_role": "in_cutoff_train_pair",
                })
        bat = evaluate_family_battery(
            rows,
            em,
            tier="tier2",
            horizon_months=1,
            cutoff_month="2018-12",
            primary_family_ids=["size_valuation"],
            n1_placebo=39,
            n_total_override=39,
            run_section75=False,
        )
        vt = bat["verdict_table"]["size_valuation"]
        self.assertEqual(vt["verdict_bh_primary"], "Gain shown")
        for sv in vt["stratum_verdicts"]:
            self.assertNotEqual(sv["verdict"], "Gain shown")
        self.assertTrue(any(sv["verdict"] == "Exploratory signal (unadjusted)" for sv in vt["stratum_verdicts"]))

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def13_g1_23_strict_bar_no_mc_slack(self):
        cov = verify_g1_23_coverage_on_ses([0.01, 0.02, 0.03], draws=300, bar=0.88)
        self.assertEqual(cov["pass_floor"], 0.88)
        self.assertLess(cov["pass_floor_diagnostic_with_mc_slack"], 0.88)
        self.assertEqual(cov["passes_bar"], cov["min_observed_coverage"] >= 0.88)
        # Strict bar boundary check: when min_observed_coverage falls in [bar - 3*SE_MC, bar), passes_bar MUST be False (zero MC slack)
        min_obs = float(cov["min_observed_coverage"])
        strict_bar = min(0.999, min_obs + 0.005)
        cov_strict = verify_g1_23_coverage_on_ses([0.01, 0.02, 0.03], draws=300, bar=strict_bar)
        self.assertLess(cov_strict["pass_floor_diagnostic_with_mc_slack"], cov_strict["min_observed_coverage"])
        self.assertLess(cov_strict["min_observed_coverage"], strict_bar)
        self.assertFalse(cov_strict["passes_bar"])

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def15_replay_run_isolated_align_entries_and_evaluate_value(self):
        import csv
        from core.run_record import sha256_file
        from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        real_v2 = (PIPELINE_DIR / "gate1_parameters_v2.json").read_text(encoding="utf-8")
        v2_doc = json.loads(real_v2)

        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            (tmp_root / ".git").mkdir()
            (tmp_root / ".gitignore").write_text("Secrets/\n", encoding="utf-8")
            t_paths = build_project_paths(tmp_root)
            t_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            t_paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())

            v2_copy = t_paths["pipeline_dir"] / "gate1_parameters_v2.json"
            v2_copy.parent.mkdir(parents=True, exist_ok=True)
            v2_copy.write_text(real_v2, encoding="utf-8")

            em, sim_rows = self._build_sim_em_and_rows(n_cos=8, strata_split=True)
            locks_dir = t_paths["processed_dir"] / "locks"
            locks_dir.mkdir(parents=True, exist_ok=True)
            em_p = locks_dir / "entity_master_v1.tsv"
            with open(em_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "exchange_group", "home_economy_group", "primary_symbol", "all_symbols", "issuer_name", "sec_cik", "active_or_delisted", "ipo_date", "delisting_date", "is_very_complete_v1", "domestic_vs_foreign_filer", "sampling_stratum_id", "side", "train_cv_fold"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx_e, r in enumerate(em):
                    w.writerow({
                        "entity_id": r["entity_id"],
                        "jurisdiction_exchange": "US",
                        "exchange_group": "US",
                        "home_economy_group": "US",
                        "primary_symbol": f"S{idx_e:03d}",
                        "all_symbols": f"S{idx_e:03d}",
                        "issuer_name": f"Sim {idx_e}",
                        "sec_cik": "",
                        "active_or_delisted": "active",
                        "ipo_date": "2005-01-01",
                        "delisting_date": "",
                        "is_very_complete_v1": "no",
                        "domestic_vs_foreign_filer": "domestic",
                        "sampling_stratum_id": r["sampling_stratum_id"],
                        "side": r["side"],
                        "train_cv_fold": str((idx_e % 5) + 1),
                    })
            cal_p = locks_dir / "calendar_master_v1.tsv"
            with open(cal_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["month", "is_in_window"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for ym_c in ("2010-01", "2010-02", "2010-03"):
                    w.writerow({"month": ym_c, "is_in_window": "yes"})
            t_paths["dataset_index"].write_text("dataset_id\tstage\trelative_path\trow_count\tsha256\tfetch_date\tkeeping_class\tnotes\n", encoding="utf-8")
            t_paths["download_index"].write_text("source_id\turl\tsha256\n", encoding="utf-8")

            # 1) Confirm run_replay_run routes segment='align-entries' without 'no runner' warning
            dummy_al_rec = t_paths["run_records_dir"] / "align-entries_run_record.json"
            dummy_al_rec.parent.mkdir(parents=True, exist_ok=True)
            dummy_al_rec.write_text(
                json.dumps({
                    "schema_version": "run_record_v2",
                    "segment": "align-entries",
                    "seed_text": "20261211",
                    "command_argv": ["--config", str(v2_copy), "--segments", "align-entries"],
                    "parameters_sha256": sha256_file(v2_copy),
                    "inputs_sha256": {},
                    "outputs_sha256": {},
                    "summary": {"status": "ok"},
                }),
                encoding="utf-8",
            )
            c_rep_al, out_rep_al, _ = _run_cli(["--segments", "replay-run", "--run-record", str(dummy_al_rec)], repo_root=tmp_root)
            self.assertEqual(c_rep_al, 0)
            self.assertIn("replay_segment\talign-entries", out_rep_al)
            self.assertNotIn("does not yet have an automated replay runner", out_rep_al)

            # 2) Isolated evaluate-value run + replay-run on tiny SIMULATED aligned TSVs (zero live mutations)
            aligned_dir = t_paths["processed_dir"] / "aligned_base"
            aligned_dir.mkdir(parents=True, exist_ok=True)
            t1_p = aligned_dir / "aligned_tier1_train.tsv"
            t2_p = aligned_dir / "aligned_tier2_train.tsv"
            with open(t1_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
            rng_null = _NP_CHECK.random.default_rng(20261211)
            with open(t2_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                for r in sim_rows:
                    out_r = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                    for k_c in r:
                        if k_c in out_r:
                            out_r[k_c] = r[k_c]
                    out_r["cbpol_rate"] = str(float(rng_null.normal(0.0, 0.01)))
                    out_r["us_fedfunds_rate"] = str(float(rng_null.normal(0.0, 0.01)))
                    w.writerow(out_r)

            cfg_eval = {
                "frozen": True,
                "gate1_parameters_v2_sha256": sha256_file(v2_copy),
                "decisions": v2_doc["decisions"],
                "d02_preregistration": {
                    "cutoff_month": "2018-12",
                    "run_g1_23_real_se_check": False,
                    "primary_tests": [{"tier": "tier2", "horizon_months": 1, "families": ["policy_short_rates"]}],
                },
            }
            cfg_eval_p = t_paths["pipeline_dir"] / "eval_sim_cfg.json"
            cfg_eval_p.write_text(json.dumps(cfg_eval), encoding="utf-8")
            c_ev, out_ev, err_ev = _run_cli(["--config", str(cfg_eval_p), "--segments", "evaluate-value", "--stage", "stage3", "--overwrite", "--overwrite-mode", "direct"], repo_root=tmp_root)
            self.assertEqual(c_ev, 0, msg=f"out={out_ev}\nerr={err_ev}")

            ev_report_p = t_paths["processed_dir"] / "stage3_eval" / "evaluate_value_report.json"
            pre_sha = sha256_file(ev_report_p)
            ev_rec = t_paths["run_records_dir"] / "stage3_evaluate-value_run_record.json"
            c_rep_ev, out_rep_ev, _ = _run_cli(["--segments", "replay-run", "--run-record", str(ev_rec)], repo_root=tmp_root)
            self.assertEqual(c_rep_ev, 0)
            self.assertIn("replay_matches\tyes", out_rep_ev)
            self.assertIn("replay_differences\t0", out_rep_ev)
            self.assertEqual(sha256_file(ev_report_p), pre_sha)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def16_verify_pipeline_expanded_23_checks(self):
        from stages.stage0 import _compute_verify_pipeline_checks

        checks = _compute_verify_pipeline_checks(build_project_paths(find_repo_root(PIPELINE_DIR)), "20261211")
        self.assertEqual(len(checks), 34)
        self.assertTrue(checks.get("option3a_v3_lock_and_s05_161_204_ok"))
        self.assertTrue(checks.get("gate1_v4_tightened_thresholds_lock_ok"))
        self.assertTrue(checks.get("gate1_v5_and_d02_v2_locks_ok"))
        self.assertTrue(checks.get("source_mapping_bijection_ok"))
        self.assertTrue(checks.get("source_registry_terms_bijection_ok"))
        self.assertTrue(checks.get("currency_area_map_imf_euro_ok"))
        self.assertTrue(checks.get("stage4_no_deleted_raw_specs_ok"))
        self.assertTrue(checks.get("snapshot_no_home_leaks_ok"))
        self.assertTrue(checks.get("reference_lists_valid_ok"))
        self.assertTrue(checks.get("av_zero_http_quota_window_guard_ok"))
        self.assertTrue(checks.get("stage5_analyze_gaps_contract_ok"))
        self.assertTrue(checks.get("stage6_locked_test_contract_ok"))
        for k, v in checks.items():
            if isinstance(v, bool):
                self.assertTrue(v, msg=f"verify-pipeline check failed: {k}")
            else:
                self.assertGreater(v, 0, msg=f"verify-pipeline check failed: {k}")

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_option3a_gate1_v3_lock_and_s05_161_204_weights(self):
        import csv
        from core.run_record import sha256_file
        from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS
        from stages.stage3_evaluate import run_evaluate_value

        real_v2_p = PIPELINE_DIR / "gate1_parameters_v2.json"
        real_v3_p = PIPELINE_DIR / "gate1_parameters_v3.json"
        v3_text = real_v3_p.read_text(encoding="utf-8")
        v3_doc = json.loads(v3_text)
        self.assertTrue(v3_doc["frozen"])
        self.assertEqual(v3_doc["gate1_parameters_v2_sha256"], sha256_file(real_v2_p))
        s05_sid = "S05_rest|exchange_group=TW|active_or_delisted=delisted"
        ov = v3_doc["decisions"]["G1-03_frame_definition"]["s05_feasible_pool_override"]
        self.assertEqual(ov[s05_sid]["n_side_pool"], 161)
        self.assertEqual(ov[s05_sid]["n_frame_total"], 204)

        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            (tmp_root / ".git").mkdir()
            (tmp_root / ".gitignore").write_text("Secrets/\n", encoding="utf-8")
            t_paths = build_project_paths(tmp_root)
            real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
            t_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            t_paths["pipeline_dir"].mkdir(parents=True, exist_ok=True)
            v3_copy = t_paths["pipeline_dir"] / "gate1_parameters_v3.json"
            v3_copy.write_text(v3_text, encoding="utf-8")

            # Tampered v3 override MUST refuse fail-closed
            bad_cfg = {
                "frozen": True,
                "gate1_parameters_v3_sha256": sha256_file(v3_copy),
                "decisions": json.loads(json.dumps(v3_doc["decisions"])),
                "d02_preregistration": {"cutoff_month": "2018-12", "primary_tests": [{"tier": "tier2", "horizon_months": 1, "families": ["policy_short_rates"]}]},
            }
            bad_cfg["decisions"]["G1-03_frame_definition"]["s05_feasible_pool_override"] = None
            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                bad_code = run_evaluate_value(t_paths, bad_cfg, ["--segments", "evaluate-value"])
            self.assertEqual(bad_code, 2)
            self.assertIn("refused\t", out_buf.getvalue().lower())

            # Clean v3 config propagates S05=161/204 weights into SIMULATED evaluate-value report
            locks_dir = t_paths["processed_dir"] / "locks"
            locks_dir.mkdir(parents=True, exist_ok=True)
            em_rows = (
                [{"entity_id": f"TW_D{i:03d}", "sampling_stratum_id": s05_sid, "side": "train_company"} for i in range(211)]
                + [{"entity_id": f"TW_T{i:03d}", "sampling_stratum_id": s05_sid, "side": "locked_test_company"} for i in range(53)]
                + [{"entity_id": f"US_S{i:03d}", "sampling_stratum_id": "S00_very_complete", "side": "train_company"} for i in range(40)]
            )
            with open(locks_dir / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for r in em_rows:
                    w.writerow(r)

            aligned_dir = t_paths["processed_dir"] / "aligned_base"
            aligned_dir.mkdir(parents=True, exist_ok=True)
            with open(aligned_dir / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n").writeheader()

            rng = _NP_CHECK.random.default_rng(20261211)
            obs_cos = [em_rows[0], em_rows[1], em_rows[2], em_rows[264], em_rows[265], em_rows[266]]
            with open(aligned_dir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for m_i in range(1, 10):
                    bm = f"2010-{m_i:02d}"
                    sm = f"2010-{m_i + 1:02d}"
                    sig = float(rng.normal(0.0, 0.02))
                    for c_i, ent in enumerate(obs_cos):
                        row = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                        lagw = 0.03 + 0.01 * ((m_i + c_i) % 3)
                        row.update({
                            "entity_id": ent["entity_id"],
                            "jurisdiction_exchange": "TW" if ent["entity_id"].startswith("TW") else "US",
                            "home_economy_iso2": "TW" if ent["entity_id"].startswith("TW") else "US",
                            "sampling_stratum_id": ent["sampling_stratum_id"],
                            "side": "train_company",
                            "train_cv_fold": str((c_i % 5) + 1),
                            "buy_month": bm,
                            "sell_month": sm,
                            "horizon_months": "1",
                            "cutoff_2018_pair_role": "in_cutoff_train_pair",
                            "cutoff_2022_pair_role": "in_cutoff_train_pair",
                            "target_status": "observed_full_month",
                            "m_direction": str(float(rng.standard_t(4.0) * 0.04)),
                            "w_gap": str(max(0.005, 0.02 + 0.5 * lagw + float(abs(rng.normal(0.0, 0.003))))),
                            "lag1_w_gap": str(lagw),
                            "cbpol_rate": str(sig),
                            "macro_input_period_end": bm,
                        })
                        wr.writerow(row)
            t_paths["dataset_index"].write_text("dataset_id\tstage\trelative_path\trow_count\tsha256\tfetch_date\tkeeping_class\tnotes\n", encoding="utf-8")

            good_cfg = {
                "frozen": True,
                "gate1_parameters_v3_sha256": sha256_file(v3_copy),
                "decisions": v3_doc["decisions"],
                "d02_preregistration": {
                    "cutoff_month": "2018-12",
                    "run_g1_23_real_se_check": False,
                    "primary_tests": [{"tier": "tier2", "horizon_months": 1, "families": ["policy_short_rates"]}],
                },
            }
            cfg_p = t_paths["pipeline_dir"] / "eval_v3_cfg.json"
            cfg_p.write_text(json.dumps(good_cfg), encoding="utf-8")
            c_ok, out_ok, err_ok = _run_cli(
                ["--config", str(cfg_p), "--segments", "evaluate-value", "--stage", "stage3", "--overwrite", "--overwrite-mode", "direct"],
                repo_root=tmp_root,
            )
            self.assertEqual(c_ok, 0, msg=f"out={out_ok}\nerr={err_ok}")
            rep = json.loads((t_paths["processed_dir"] / "stage3_eval" / "evaluate_value_report.json").read_text(encoding="utf-8"))
            c_rep = rep["cells"]["tier2_h1"]
            self.assertTrue(c_rep["s05_feasible_pool_override_active"])
            self.assertEqual(c_rep["ipw_train_scope"]["stratum_details"][s05_sid]["n_side_pool"], 161)
            self.assertEqual(c_rep["ipw_frame_scope_check"]["stratum_details"][s05_sid]["n_frame_total"], 204)

    def test_stage4_tw_expansion_preserves_contiguous_prefix_with_interleaved_post2018_ipos_simulated(self):
        # SIMULATED TW stratum where rank 2 has a 2024 IPO between 2010 IPOs at ranks 1, 3, 4 -> rank 2 MUST NOT be skipped!
        sim_nest = [
            {"entity_id": "TW_S0", "jurisdiction_exchange": "TW", "primary_symbol": "8001", "sampling_stratum_id": "S03_rest", "side": "train_company", "stratum_draw_rank": "1", "ipo_date": "2010-05-01", "delisting_date": ""},
            {"entity_id": "TW_S1", "jurisdiction_exchange": "TW", "primary_symbol": "8002", "sampling_stratum_id": "S03_rest", "side": "train_company", "stratum_draw_rank": "2", "ipo_date": "2024-08-20", "delisting_date": ""},
            {"entity_id": "TW_S2", "jurisdiction_exchange": "TW", "primary_symbol": "8003", "sampling_stratum_id": "S03_rest", "side": "train_company", "stratum_draw_rank": "3", "ipo_date": "2016-03-10", "delisting_date": ""},
            {"entity_id": "TW_S3", "jurisdiction_exchange": "TW", "primary_symbol": "8004", "sampling_stratum_id": "S03_rest", "side": "train_company", "stratum_draw_rank": "4", "ipo_date": "2022-01-15", "delisting_date": ""},
            {"entity_id": "TW_S4", "jurisdiction_exchange": "TW", "primary_symbol": "8005", "sampling_stratum_id": "S03_rest", "side": "train_company", "stratum_draw_rank": "5", "ipo_date": "2012-07-01", "delisting_date": ""},
        ]
        # Scenario A: rank 1 fetched; target 2 pre-2019 entities requires prefix through rank 3 -> ranks 2 AND 3 in wave 1!
        q_a = plan_stage4_tw_train_expansion(sim_nest, fetched_tw_syms=["8001"], target_pre19_per_stratum=2, delisted_pre19_buffer=0, target_total_per_stratum=5)
        self.assertEqual([(r["stratum_draw_rank"], r["expansion_wave"]) for r in q_a[:2]], [("2", "wave1_pre19_n_min_fill"), ("3", "wave1_pre19_n_min_fill")])
        self.assertEqual([r["stratum_draw_rank"] for r in q_a[2:]], ["4", "5"])

        # Scenario B: if rank 3 was already fetched earlier while rank 2 was skipped, Wave 1 STILL repairs gap rank 2 first!
        q_b = plan_stage4_tw_train_expansion(sim_nest, fetched_tw_syms=["8001", "8003"], target_pre19_per_stratum=2, delisted_pre19_buffer=0, target_total_per_stratum=5)
        self.assertEqual(q_b[0]["stratum_draw_rank"], "2")
        self.assertEqual(q_b[0]["expansion_wave"], "wave1_pre19_n_min_fill")

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_precollection_and_ablation_diagnostics_simulated(self):
        from core.calibration_diagnostics import assert_no_private_identifiers
        from core.precollection_and_ablation_diagnostics import (
            _evaluate_ablation_scope,
            run_feature_redundancy_and_missingness_audit,
        )

        # Fail-closed privacy assertion test on synthetic entity_id and forbidden price key
        with self.assertRaises(LockViolationError):
            assert_no_private_identifiers({"bad": "leaked E_TW_001 symbol"})
        with self.assertRaises(LockViolationError):
            assert_no_private_identifiers({"adj_high": 100.0})

        # SIMULATED heteroskedastic open-Q1 fixture where lag1_w_gap drives true sigma_m
        em, base_rows = self._build_sim_em_and_rows(n_cos=30, months=[f"2010-{m:02d}" for m in range(1, 13)], strata_split=True)
        rng = _NP_CHECK.random.default_rng(20261211)
        sim_rows = []
        for idx_r, r in enumerate(base_rows):
            lw = 0.02 if (idx_r % 3 != 0) else 0.14
            m_val = float(rng.standard_t(4.0) * (0.35 * lw))
            w_val = max(0.004, 0.01 + 0.65 * lw + float(abs(rng.normal(0.0, 0.002))))
            nr = dict(r)
            nr.update({
                "m_direction": str(m_val),
                "w_gap": str(w_val),
                "lag1_w_gap": str(lw),
                "lag1_m_direction": str(float(rng.normal(0.0, 0.02))),
                "trailing_12m_div_yield": str(2.0 + 0.05 * (idx_r % 10)),
                "imf_cpi_annual_pct": str(1.5 + 0.1 * ((idx_r // 30) % 5)),
                "imf_gov_debt_gdp": str(60.0 + 0.5 * ((idx_r // 30) % 5)),
                "bis_real_eer_broad": str(100.0 + float(r["cbpol_rate"])),
                "ea_10y_yield": str(3.0 + 2.0 * float(r["cbpol_rate"])),  # intentional collinear pair vs cbpol_rate
                "operating_margin": "" if (idx_r % 4 == 0) else str(0.15 + 0.01 * (idx_r % 5)),
                "earnings_yield": str(0.07 + 0.002 * (idx_r % 7)),
                "home_credit_spread": str(1.2),
                "twse_price_limit_regime_buy": "pct_7",
            })
            sim_rows.append(nr)

        em_161 = list(em)
        ab = _evaluate_ablation_scope(sim_rows, em, em_161, master_seed="20261211", scope_tag="sim_test", run_mlps=False)
        self.assertEqual(ab["status"], "ok")
        assert_no_private_identifiers(ab)
        tb = ab["splits"]["purged_time_block"]
        self.assertGreater(tb["models"]["M1a_pred_heterosk_lagw"]["ipw_joint_3a"], tb["models"]["M0_ridge10"]["ipw_joint_3a"])
        self.assertIn("share_abs_m_over_w_le_050", ab["m4_geometry_diagnostic"])
        self.assertIn("calibration_verdict", tb["models"]["M4_factorized_joint_t"]["subgroup_m_calibration"]["all"])

        fake_ctx = {
            "entity_master_rows": em,
            "t2_h1_rows": sim_rows,
            "t2_fieldnames": list(sim_rows[0].keys()),
        }
        sc = run_feature_redundancy_and_missingness_audit(fake_ctx)
        assert_no_private_identifiers(sc)
        pair_cols = {tuple(sorted((p["col_a"], p["col_b"]))) for p in sc["collinear_pairs_abs_r_ge_090"]}
        self.assertIn(("bis_real_eer_broad", "cbpol_rate"), pair_cols)
        self.assertTrue(any(m["missingness_flag_id"] == "miss_sec_fund" for m in sc["missingness_mechanism_option2a"]))


class TestStage4bDefectMitigationsDEF19to24(unittest.TestCase):
    def test_def19_fed_ddp_xml_skips_non_a_obs_status_and_preserves_negative_valid_simulated(self):
        # SIMULATED Fed DDP XML zip containing -9999 ND/NA/NC sentinels alongside valid negative & positive OBS_STATUS="A" rows
        xml_body = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<MessageGroup xmlns:frb="http://www.federalreserve.gov/structure/compact/common">\n'
            '  <Series SERIES_NAME="SIM_CP">\n'
            '    <Obs OBS_STATUS="ND" OBS_VALUE="-9999" TIME_PERIOD="2015-01" />\n'
            '    <Obs OBS_STATUS="NA" OBS_VALUE="-9999" TIME_PERIOD="2015-02" />\n'
            '    <Obs OBS_STATUS="NC" OBS_VALUE="-9999" TIME_PERIOD="2015-03" />\n'
            '    <Obs OBS_STATUS="A" OBS_VALUE="-1.25" TIME_PERIOD="2015-04" />\n'
            '    <Obs OBS_STATUS="A" OBS_VALUE="3.50" TIME_PERIOD="2015-05" />\n'
            '  </Series>\n'
            '</MessageGroup>\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "sim_cp.zip"
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("CP_data.xml", xml_body.encode("utf-8"))
            parsed = load_fed_ddp_xml_series(zpath, ("SIM_CP",))
        self.assertEqual(parsed["SIM_CP"], {"2015-04": -1.25, "2015-05": 3.50})

    def test_def20_twse_fmsrfk_negative_turnover_sentinel_nulled_simulated(self):
        # SIMULATED TWSE FMSRFK payload carrying exact -8000.0 vendor sentinel in turnover alongside valid month row
        payloads = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "平均價", "成交金額", "成交股數", "週轉率(%)"],
            "data": [
                ["99", "1", "25.00", "20.00", "22.50", "2250000", "100000", "-8000.00"],
                ["99", "2", "26.00", "21.00", "23.50", "4700000", "200000", "2.00"],
            ],
        }]
        rows, meta = compute_split_only_adjusted_tw_entries(payloads, [], ipo_date="2000-01-01", delisting_date="")
        self.assertEqual(len(rows), 2)
        self.assertEqual(meta["neg_turnover_nulled"], 1)
        self.assertIsNone(rows[0]["monthly_turnover_pct"])
        self.assertIsNone(rows[0]["implied_shares_fmsrfk"])
        self.assertAlmostEqual(rows[1]["monthly_turnover_pct"], 2.0)
        self.assertAlmostEqual(rows[1]["implied_shares_fmsrfk"], 10_000_000.0)

    def test_def21_sec_xbrl_causal_shares_scale_anomaly_and_real_split_simulated(self):
        # SIMULATED SEC XBRL timeline testing: (1) row-0 1000x NI/EPS contradiction nulled, (2) valid row-1 accepted,
        # (3) same-period restatement rescuing initial 1000x typo, (4) isolated 1000x typo without NI/EPS nulled & propagated
        # to _compute_firm_metrics_at_month, and (5) genuine 60-for-1 split in splits.json NOT falsely flagged.
        sim_cf = {
            "facts": {
                "us-gaap": {
                    "NetIncomeLoss": {"units": {"USD": [
                        {"form": "10-Q", "start": "2010-01-01", "end": "2010-03-31", "filed": "2010-05-01", "fy": 2010, "fp": "Q1", "val": 10_000_000.0},
                        {"form": "10-Q", "start": "2010-04-01", "end": "2010-06-30", "filed": "2010-08-01", "fy": 2010, "fp": "Q2", "val": 10_000_000.0},
                        {"form": "10-Q", "start": "2010-07-01", "end": "2010-09-30", "filed": "2010-11-01", "fy": 2010, "fp": "Q3", "val": 10_000_000.0},
                        {"form": "10-Q", "start": "2011-01-01", "end": "2011-03-31", "filed": "2011-05-01", "fy": 2011, "fp": "Q1", "val": 60_000_000.0},
                    ]}},
                    "EarningsPerShareDiluted": {"units": {"USD/shares": [
                        {"form": "10-Q", "start": "2010-01-01", "end": "2010-03-31", "filed": "2010-05-01", "fy": 2010, "fp": "Q1", "val": 0.10},
                        {"form": "10-Q", "start": "2010-04-01", "end": "2010-06-30", "filed": "2010-08-01", "fy": 2010, "fp": "Q2", "val": 0.10},
                        {"form": "10-Q", "start": "2011-01-01", "end": "2011-03-31", "filed": "2011-05-01", "fy": 2011, "fp": "Q1", "val": 0.01},
                    ]}},
                    "StockholdersEquity": {"units": {"USD": [
                        {"form": "10-K", "start": "2010-01-01", "end": "2010-12-31", "filed": "2011-02-01", "fy": 2010, "fp": "FY", "val": 500_000_000.0},
                    ]}},
                    "WeightedAverageNumberOfSharesOutstandingBasic": {"units": {"shares": [
                        {"form": "10-Q", "start": "2010-01-01", "end": "2010-03-31", "filed": "2010-05-01", "fy": 2010, "fp": "Q1", "val": 100_000.0},
                        {"form": "10-Q", "start": "2010-04-01", "end": "2010-06-30", "filed": "2010-08-01", "fy": 2010, "fp": "Q2", "val": 100_000_000.0},
                        {"form": "10-Q", "start": "2010-07-01", "end": "2010-09-30", "filed": "2010-11-01", "fy": 2010, "fp": "Q3", "val": 100_500_000_000.0},
                        {"form": "10-Q", "start": "2010-07-01", "end": "2010-09-30", "filed": "2011-11-01", "fy": 2010, "fp": "Q3", "val": 100_500_000.0},
                        {"form": "10-K", "start": "2010-01-01", "end": "2010-12-31", "filed": "2011-02-01", "fy": 2010, "fp": "FY", "val": 100_500.0},
                        {"form": "10-Q", "start": "2011-01-01", "end": "2011-03-31", "filed": "2011-05-01", "fy": 2011, "fp": "Q1", "val": 6_030_000_000.0},
                        {"form": "10-Q", "start": "2011-04-01", "end": "2011-06-30", "filed": "2011-08-01", "fy": 2011, "fp": "Q2", "val": 0.0},
                    ]}},
                }
            }
        }
        frows, _ = parse_sec_companyfacts_for_entity(
            "SIM_US_SCALE",
            "0000000001",
            sim_cf,
            fiscal_year_end_mmdd="1231",
            us_split_events=[("2011-02-15", 60.0)],
        )
        by_end = {r["period_end"]: r for r in frows}
        self.assertEqual(by_end["2010-03-31"]["shares_outstanding"], "")
        self.assertIn("sec_xbrl_shares_scale_anomaly", by_end["2010-03-31"]["incalculable_reason"])
        self.assertEqual(by_end["2010-06-30"]["shares_outstanding"], "100000000.00")
        self.assertEqual(by_end["2010-09-30"]["shares_outstanding"], "100500000.00")
        self.assertEqual(by_end["2010-12-31"]["shares_outstanding"], "")
        self.assertIn("sec_xbrl_shares_scale_anomaly", by_end["2010-12-31"]["incalculable_reason"])
        self.assertEqual(by_end["2011-03-31"]["shares_outstanding"], "6030000000.00")
        self.assertNotIn("sec_xbrl_shares_scale_anomaly", by_end["2011-03-31"]["incalculable_reason"])
        self.assertEqual(by_end["2011-06-30"]["shares_outstanding"], "0.00")
        self.assertNotIn("sec_xbrl_shares_scale_anomaly", by_end["2011-06-30"]["incalculable_reason"])

        defl_ctx = {
            "bis_cpi_by_iso2": {"US": {"2010-12": 70.0, "2011-06": 71.0}},
            "bis_cpi_base_2025": {"US": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"US": 1.0},
            "fixed_2025_ppp": {"US": 1.0},
            "bis_fx_by_iso2": {"US": {"2010-12": 1.0, "2011-06": 1.0}},
            "us_cpi_base_2025": 100.0,
        }
        fm = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="US",
            month="2010-12",
            er={"raw_close": 20.0, "volume": 1_000_000.0, "trade_value_local": 20_000_000.0, "anchor_basis": "prior_month_split_only_close"},
            f_row=by_end["2010-12-31"],
            f_ann=by_end["2010-12-31"],
            defl_ctx=defl_ctx,
        )
        self.assertEqual(fm["mcap_incalculable_reason"], "sec_xbrl_shares_scale_anomaly")
        self.assertEqual(fm["raw_unadj_mcap_local"], "")
        self.assertEqual(fm["book_to_market"], "")
        self.assertEqual(fm["monthly_turnover_pct"], "")

        fm_zero = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="US",
            month="2011-06",
            er={"raw_close": 20.0, "volume": 1_000_000.0, "trade_value_local": 20_000_000.0, "anchor_basis": "prior_month_split_only_close"},
            f_row=by_end["2011-06-30"],
            f_ann=by_end["2010-12-31"],
            defl_ctx=defl_ctx,
        )
        self.assertEqual(fm_zero["mcap_incalculable_reason"], "zero_shares_outstanding")

    def test_def22_twse_lunar_new_year_month_end_candidates_10(self):
        cands_09_7 = month_end_weekday_candidates("2009-01", max_candidates=7)
        cands_09_10 = month_end_weekday_candidates("2009-01", max_candidates=10)
        self.assertNotIn("20090121", cands_09_7)
        self.assertIn("20090121", cands_09_10)
        cands_25_7 = month_end_weekday_candidates("2025-01", max_candidates=7)
        cands_25_10 = month_end_weekday_candidates("2025-01", max_candidates=10)
        self.assertNotIn("20250122", cands_25_7)
        self.assertIn("20250122", cands_25_10)

    def test_def23_cli_refusal_tests_do_not_pollute_live_run_records(self):
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        err_files = list(real_paths["run_records_dir"].glob("*_error_run_record.json"))
        self.assertEqual(err_files, [], msg=f"Unexpected live error run records: {[p.name for p in err_files]}")

    def test_def24_wave1_only_and_plan_stage4_us_train_expansion_simulated(self):
        # SIMULATED TW + US nested draw order verifying wave1_only and contiguous US exploration + >=20% floor
        sim_tw = [
            {
                "entity_id": f"SIM_TW_{i}",
                "jurisdiction_exchange": "TW",
                "primary_symbol": f"9{i:03d}",
                "sampling_stratum_id": "S03_rest|exchange_group=TW|active_or_delisted=active|tw_listing_era=pre_2019",
                "side": "train_company",
                "ipo_date": "2010-01-01",
                "delisting_date": "",
                "stratum_draw_rank": str(i),
            }
            for i in range(1, 45)
        ]
        q_w1 = plan_stage4_tw_train_expansion(sim_tw, set(), target_pre19_per_stratum=30, delisted_pre19_buffer=0, target_total_per_stratum=44, wave1_only=True)
        self.assertEqual(len(q_w1), 30)
        self.assertTrue(all(r["expansion_wave"] == "wave1_pre19_n_min_fill" for r in q_w1))
        q_full = plan_stage4_tw_train_expansion(sim_tw, set(), target_pre19_per_stratum=30, delisted_pre19_buffer=0, target_total_per_stratum=44, wave1_only=False)
        self.assertEqual(len(q_full), 44)
        self.assertEqual(sum(1 for r in q_full if r["expansion_wave"] == "wave2_round_robin_scaleup"), 14)

        sim_em = [
            {"entity_id": f"SIM_S00_{i}", "jurisdiction_exchange": "US", "primary_symbol": f"S00_{i}", "side": "train_company", "sampling_stratum_id": "S00_very_complete"}
            for i in range(1, 15)
        ] + [
            {"entity_id": f"SIM_S17_{i}", "jurisdiction_exchange": "US", "primary_symbol": f"S17_{i}", "side": "train_company", "sampling_stratum_id": "S17_sim"}
            for i in range(1, 6)
        ] + [
            {"entity_id": "SIM_REUSE_A", "jurisdiction_exchange": "US", "primary_symbol": "DUPSYM", "side": "train_company", "sampling_stratum_id": "S00_very_complete"},
            {"entity_id": "SIM_REUSE_B", "jurisdiction_exchange": "US", "primary_symbol": "DUPSYM", "side": "locked_test_company", "sampling_stratum_id": "S00_very_complete"},
            {"entity_id": "SIM_TEST_1", "jurisdiction_exchange": "US", "primary_symbol": "TSTX", "side": "locked_test_company", "sampling_stratum_id": "S17_sim"},
        ]
        sim_nested = [
            dict(r, stratum_draw_rank=str(idx + 1))
            for idx, r in enumerate(sim_em)
            if r["side"] == "train_company"
        ]
        us_plan = plan_stage4_us_train_expansion(
            sim_nested,
            sim_em,
            {"S00_1", "S00_2"},
            s00_target_add=9,
            exploration_stratum_id="S17_sim",
            exploration_target_add=3,
            max_us_companies=12,
        )
        self.assertEqual(len(us_plan), 12)
        self.assertNotIn("DUPSYM", [r["primary_symbol"] for r in us_plan])
        self.assertTrue(all(r["side"] == "train_company" for r in us_plan))
        self.assertEqual([r["primary_symbol"] for r in us_plan[:3]], ["S17_1", "S17_2", "S17_3"])
        self.assertEqual([r["primary_symbol"] for r in us_plan[3:]], [f"S00_{i}" for i in range(3, 12)])
        with self.assertRaises(ValueError):
            plan_stage4_us_train_expansion(sim_nested, sim_em, set(), exploration_stratum_id="S99_nonexistent")

        with tempfile.TemporaryDirectory() as tmp:
            c_dry, out_dry, err_dry = _run_cli(
                ["--segments", "scale-up-fetch", "--wave1-only", "--skip-limited-apis", "--dry-run"],
                repo_root=Path(tmp),
            )
        self.assertEqual(c_dry, 0, msg=err_dry)
        self.assertIn("mode=wave1_only", out_dry)
        self.assertIn("skip_limited_apis\tTrue", out_dry)

    def _build_fake_fetch_repo(self, fake_root, *, include_batch1=True):
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        fp = build_project_paths(fake_root)
        fp["source_registry"].parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(real_paths["source_registry"], fp["source_registry"])
        fp["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(real_paths["fetch_pages_script"], fp["fetch_pages_script"])
        fp["secrets_dir"].mkdir(parents=True, exist_ok=True)
        (fp["secrets_dir"] / "Alpha_Vantage_API_Key.txt").write_text("SIM_FAKE_KEY_TEST\n", encoding="utf-8")
        (fp["processed_dir"] / "locks").mkdir(parents=True, exist_ok=True)
        fp["run_records_dir"].mkdir(parents=True, exist_ok=True)

        g1_doc = {
            "schema_version": "3.0",
            "frozen": True,
            "decisions": {
                "G1-05_locked_split": {"master_seed": "20261211"},
                "G1-07_strata_and_very_complete_cut": {},
            },
        }
        g2_doc = {
            "schema_version": "1.0",
            "frozen": True,
            "decisions": {
                "G2-01_stage4_scope_and_constraints": {"max_wall_clock_seconds": 600},
                "G2-02_frozen_test_side_draw": {"master_seed": "20261211"},
            },
        }
        (fp["pipeline_dir"] / "gate1_parameters_v3.json").write_text(json.dumps(g1_doc), encoding="utf-8")
        (fp["pipeline_dir"] / "gate2_parameters_v1.json").write_text(json.dumps(g2_doc), encoding="utf-8")

        em_rows = [
            {
                "entity_id": f"SIM_B1_{i}",
                "jurisdiction_exchange": "US",
                "primary_symbol": f"B1SYM{i}",
                "all_symbols": f"B1SYM{i}",
                "sampling_stratum_id": "S08_sim_b1",
                "side": "train_company",
                "ipo_date": "2010-01-01",
                "delisting_date": "",
                "active_or_delisted": "active",
                "sec_cik": f"00001000{i:02d}",
            }
            for i in range(1, 3)
        ] + [
            {
                "entity_id": f"SIM_NEST_S00_{i}",
                "jurisdiction_exchange": "US",
                "primary_symbol": f"S00SYM{i:02d}",
                "all_symbols": f"S00SYM{i:02d}",
                "sampling_stratum_id": "S00_very_complete",
                "side": "train_company",
                "ipo_date": "2010-01-01",
                "delisting_date": "",
                "active_or_delisted": "active",
                "sec_cik": f"00002000{i:02d}",
            }
            for i in range(1, 13)
        ] + [
            {
                "entity_id": f"SIM_S17_{i}",
                "jurisdiction_exchange": "US",
                "primary_symbol": f"S17SYM{i}",
                "all_symbols": f"S17SYM{i}",
                "sampling_stratum_id": "S17_sim",
                "side": "train_company",
                "ipo_date": "2012-01-01",
                "delisting_date": "",
                "active_or_delisted": "active",
                "sec_cik": f"00003000{i:02d}",
            }
            for i in range(1, 6)
        ] + [
            {
                "entity_id": "SIM_LOCKED_US",
                "jurisdiction_exchange": "US",
                "primary_symbol": "TSTLK",
                "all_symbols": "TSTLK",
                "sampling_stratum_id": "S00_very_complete",
                "side": "locked_test_company",
                "ipo_date": "2010-01-01",
                "delisting_date": "",
                "active_or_delisted": "active",
                "sec_cik": "0000999999",
            }
        ]

        em_cols = (
            "entity_id", "jurisdiction_exchange", "primary_symbol", "all_symbols",
            "sampling_stratum_id", "side", "ipo_date", "delisting_date", "active_or_delisted", "sec_cik",
        )
        with open(fp["processed_dir"] / "locks" / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=em_cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(em_rows)

        nested_cols = (
            "entity_id", "jurisdiction_exchange", "primary_symbol", "sec_cik", "active_or_delisted",
            "ipo_date", "delisting_date", "sampling_stratum_id", "side", "train_cv_fold",
            "stratum_train_n", "stratum_draw_rank",
        )
        nested_rows = []
        rank_by_stratum = {}
        for r in em_rows:
            if r["side"] != "train_company":
                continue
            sid = r["sampling_stratum_id"]
            rk = rank_by_stratum.get(sid, 0) + 1
            rank_by_stratum[sid] = rk
            nested_rows.append({
                "entity_id": r["entity_id"],
                "jurisdiction_exchange": r["jurisdiction_exchange"],
                "primary_symbol": r["primary_symbol"],
                "sec_cik": r["sec_cik"],
                "active_or_delisted": r["active_or_delisted"],
                "ipo_date": r["ipo_date"],
                "delisting_date": r["delisting_date"],
                "sampling_stratum_id": sid,
                "side": r["side"],
                "train_cv_fold": "0",
                "stratum_train_n": "15",
                "stratum_draw_rank": str(rk),
            })
        with open(fp["processed_dir"] / "stage3_nested_draw_order_train.tsv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=nested_cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(nested_rows)

        if include_batch1:
            batch1_cols = (
                "batch1_priority_rank", *nested_cols, "batch1_role", "exploration_flag",
                "source_id", "stratum_batch1_n", "draw_probability", "ipw_weight",
            )
            batch1_rows = []
            b_rank = 0
            for r in nested_rows:
                # Deliberately include B1_1, B1_2 and early S00 1..3 ONLY (leaving S00 4..12 and all S17 strictly in nested_train)
                if r["sampling_stratum_id"] == "S08_sim_b1" or (
                    r["sampling_stratum_id"] == "S00_very_complete" and int(r["stratum_draw_rank"]) <= 3
                ):
                    b_rank += 1
                    batch1_rows.append(dict(
                        r,
                        batch1_priority_rank=str(b_rank),
                        batch1_role="exploration" if r["sampling_stratum_id"] != "S00_very_complete" else "very_complete",
                        exploration_flag="yes" if r["sampling_stratum_id"] != "S00_very_complete" else "no",
                        source_id="alpha_vantage",
                        stratum_batch1_n="3",
                        draw_probability="0.2",
                        ipw_weight="5.0",
                    ))
            with open(fp["processed_dir"] / "stage3_batch1_train_sample.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=batch1_cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(batch1_rows)

        return fp, g1_doc, g2_doc

    def test_def24_fetch_batch1_honors_ordered_entities_beyond_batch1_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            fp, g1_doc, _ = self._build_fake_fetch_repo(Path(tmp), include_batch1=True)
            with open(fp["processed_dir"] / "locks" / "entity_master_v1.tsv", encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            side_by_id = {r["entity_id"]: r["side"] for r in em_rows}
            with open(fp["processed_dir"] / "stage3_nested_draw_order_train.tsv", encoding="utf-8", newline="") as fh:
                nested_rows = list(csv.DictReader(fh, delimiter="\t"))
            with open(fp["processed_dir"] / "stage3_batch1_train_sample.tsv", encoding="utf-8", newline="") as fh:
                batch1_rows = list(csv.DictReader(fh, delimiter="\t"))

            picked = select_train_entities_for_fetch(
                ["SIM_S17_3", "SIM_NEST_S00_11", "SIM_S17_3", "SIM_NEST_S00_12"],
                jurisdiction_exchange="US",
                side_by_id=side_by_id,
                nested_train_rows=nested_rows,
                batch1_rows=batch1_rows,
            )
            self.assertEqual([r["entity_id"] for r in picked], ["SIM_S17_3", "SIM_NEST_S00_11", "SIM_NEST_S00_12"])

            called = []

            def _fake_fetch(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                Path(output_path).write_text('{"sim": true}\n', encoding="utf-8")
                called.append((Path(output_path).name, redact_url_secrets(url)))
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200,
                    "bytes": 15,
                    "sha256": "0" * 64,
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "",
                }

            cfg = {
                "frozen": True,
                "decisions": g1_doc["decisions"],
                "sources": ["alpha_vantage"],
                "entities": ["SIM_S17_3", "SIM_NEST_S00_11", "SIM_NEST_S00_12"],
                "max_tw_companies": 0,
                "max_us_companies": 3,
                "overwrite": False,
            }
            with unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_fake_fetch), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.time.sleep"
            ):
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = run_fetch_batch_1(fp, cfg, ["--segments", "fetch-batch-1"])
            self.assertEqual(rc, 0)
            self.assertEqual(
                [name for name, _ in called],
                [
                    "S17SYM3_monthly_adj.json",
                    "S17SYM3_splits.json",
                    "S00SYM11_monthly_adj.json",
                    "S00SYM11_splits.json",
                    "S00SYM12_monthly_adj.json",
                    "S00SYM12_splits.json",
                ],
            )
            self.assertFalse(any("B1SYM" in name for name, _ in called))

            # Works cleanly with only nested_train (even when stage3_batch1_train_sample.tsv is absent)
            (fp["processed_dir"] / "stage3_batch1_train_sample.tsv").unlink()
            called_nested_only = []

            def _fake_fetch_nested(url, output_path, **kwargs):
                called_nested_only.append(Path(output_path).name)
                return _fake_fetch(url, output_path, **kwargs)

            cfg_nested = dict(cfg, entities=["SIM_S17_4"], max_us_companies=1)
            with unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_fake_fetch_nested), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.time.sleep"
            ):
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_nested = run_fetch_batch_1(fp, cfg_nested, ["--segments", "fetch-batch-1"])
            self.assertEqual(rc_nested, 0)
            self.assertEqual(called_nested_only, ["S17SYM4_monthly_adj.json", "S17SYM4_splits.json"])

    def test_def24_fetch_batch1_refuses_locked_test_entity_in_config_entities_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            fp, g1_doc, _ = self._build_fake_fetch_repo(Path(tmp), include_batch1=True)
            mock_fetch = unittest.mock.MagicMock()
            for src_filter in (["alpha_vantage"], []):
                cfg = {
                    "frozen": True,
                    "decisions": g1_doc["decisions"],
                    "sources": src_filter,
                    "entities": ["SIM_LOCKED_US"],
                    "max_tw_companies": 0,
                    "max_us_companies": 1,
                }
                with unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", mock_fetch):
                    with self.assertRaises(LockViolationError):
                        run_fetch_batch_1(fp, cfg, ["--segments", "fetch-batch-1"])
            self.assertEqual(mock_fetch.call_count, 0)

    def test_def24_scale_up_dry_run_validates_us_stratum_and_prints_aggregate_counts_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            fp, _, _ = self._build_fake_fetch_repo(fake_root, include_batch1=True)
            g2_cfg = fp["pipeline_dir"] / "gate2_parameters_v1.json"

            c_ok, out_ok, err_ok = _run_cli(
                [
                    "--config", str(g2_cfg),
                    "--segments", "scale-up-fetch",
                    "--wave1-only",
                    "--us-exploration-stratum", "S17_sim",
                    "--dry-run",
                ],
                repo_root=fake_root,
            )
            self.assertEqual(c_ok, 0, msg=err_ok)
            self.assertIn("av_daily_used_today\t0", out_ok)
            self.assertIn("av_daily_remaining_today\t24", out_ok)
            self.assertIn("planned_us_exploration_stratum\tS17_sim", out_ok)
            self.assertIn("planned_us_next_full_day_total\t12", out_ok)
            self.assertIn("planned_us_next_full_day_s00\t9", out_ok)
            self.assertIn("planned_us_next_full_day_exploration\t3", out_ok)
            self.assertIn("planned_us_next_full_day_exploration_share\t0.2500", out_ok)
            self.assertIn("requests_sent\t0", out_ok)
            for forbidden in ("SIM_NEST_S00", "SIM_S17", "S00SYM", "S17SYM", "TSTLK"):
                self.assertNotIn(forbidden, out_ok)

            for bad_stratum in ("S00_very_complete", "S99_invalid"):
                c_bad, out_bad, _ = _run_cli(
                    [
                        "--config", str(g2_cfg),
                        "--segments", "scale-up-fetch",
                        "--wave1-only",
                        "--us-exploration-stratum", bad_stratum,
                        "--dry-run",
                    ],
                    repo_root=fake_root,
                )
                self.assertEqual(c_bad, 2)
                self.assertIn("refused\t", out_bad)
            self.assertEqual(list(fp["run_records_dir"].glob("*_error_run_record.json")), [])

    def test_def24_scale_up_phase5_end_to_end_mocked_and_propagates_av_rc_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            fp, _, g2_doc = self._build_fake_fetch_repo(Path(tmp), include_batch1=True)
            av_calls = []

            def _fake_av(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                Path(output_path).write_text('{"Meta Data": {"sim": true}}\n', encoding="utf-8")
                av_calls.append(Path(output_path).name)
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200,
                    "bytes": 28,
                    "sha256": "1" * 64,
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "",
                }

            macro_should_not_run = unittest.mock.MagicMock()
            cfg = {
                "frozen": True,
                "decisions": g2_doc["decisions"],
                "wave1_only": True,
                "us_exploration_stratum": "S17_sim",
                "max_runtime_seconds": 300,
            }
            out_buf = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.STAGE4_OPEN_MACRO_SPECS", ()), unittest.mock.patch(
                "stages.stage4_scale_up.MI_INDEX_START_MONTH", "2026-12"
            ), unittest.mock.patch("stages.stage4_scale_up.BWIBBU_START_MONTH", "2026-12"), unittest.mock.patch(
                "stages.stage4_scale_up.fetch_url_bounded", macro_should_not_run
            ), unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_fake_av), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.time.sleep"
            ), contextlib.redirect_stdout(out_buf):
                rc = run_scale_up_fetch(fp, cfg, ["--segments", "scale-up-fetch", "--wave1-only", "--us-exploration-stratum", "S17_sim"])
            self.assertEqual(rc, 0)
            self.assertEqual(macro_should_not_run.call_count, 0)
            self.assertEqual(len(av_calls), 24)
            self.assertEqual(
                av_calls[:6],
                [
                    "S17SYM1_monthly_adj.json",
                    "S17SYM1_splits.json",
                    "S17SYM2_monthly_adj.json",
                    "S17SYM2_splits.json",
                    "S17SYM3_monthly_adj.json",
                    "S17SYM3_splits.json",
                ],
            )
            self.assertTrue(all(f"S00SYM{i:02d}_splits.json" in av_calls[6:] for i in range(1, 10)))
            self.assertFalse(any("B1SYM" in nm for nm in av_calls))
            summary = json.loads((fp["processed_dir"] / "stage4_scale_up_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["av_fetch_rc"], 0)
            self.assertEqual(summary["av_companies_newly_fetched"], 12)
            self.assertEqual(summary["av_requests_sent_now"], 24)

        with tempfile.TemporaryDirectory() as tmp_err:
            fp_err, _, g2_doc_err = self._build_fake_fetch_repo(Path(tmp_err), include_batch1=True)

            def _offline_av(url, output_path, **kwargs):
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": "",
                    "http_status": 0,
                    "bytes": 0,
                    "sha256": "",
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "gaierror: [Errno -3] Temporary failure in name resolution",
                }

            cfg_err = {
                "frozen": True,
                "decisions": g2_doc_err["decisions"],
                "wave1_only": True,
                "us_exploration_stratum": "S17_sim",
                "max_runtime_seconds": 300,
            }
            out_err_buf = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.STAGE4_OPEN_MACRO_SPECS", ()), unittest.mock.patch(
                "stages.stage4_scale_up.MI_INDEX_START_MONTH", "2026-12"
            ), unittest.mock.patch("stages.stage4_scale_up.BWIBBU_START_MONTH", "2026-12"), unittest.mock.patch(
                "stages.stage4_scale_up.fetch_url_bounded", unittest.mock.MagicMock()
            ), unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_offline_av), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.time.sleep"
            ), contextlib.redirect_stdout(out_err_buf):
                rc_err = run_scale_up_fetch(fp_err, cfg_err, ["--segments", "scale-up-fetch"])
            self.assertEqual(rc_err, 1)
            summary_err = json.loads((fp_err["processed_dir"] / "stage4_scale_up_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary_err["av_fetch_rc"], 1)
            self.assertEqual(summary_err["av_companies_newly_fetched"], 0)
            self.assertIn("av_fetch_rc\t1", out_err_buf.getvalue())


class TestFinalCycleMacroAndLockedTestBookkeeping(unittest.TestCase):
    def test_fed_h41_weekly_latest_and_treasury_mts_deficit_12m_simulated(self):
        import zipfile
        from core.stage4_parsers import load_fed_ddp_xml_series, load_treasury_mts_deficit_ratio_12m

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            h41_zip = tp / "fed_ddp_H41.zip"
            xml_body = """<?xml version="1.0" encoding="UTF-8"?>
<DataSet xmlns="http://www.federalreserve.gov/structure/compact/common">
  <Series SERIES_NAME="RESPPA_N.WW">
    <Obs TIME_PERIOD="2018-01-31" OBS_VALUE="4400000" OBS_STATUS="A"/>
    <Obs TIME_PERIOD="2018-01-10" OBS_VALUE="4300000" OBS_STATUS="A"/>
    <Obs TIME_PERIOD="2018-01-24" OBS_VALUE="-9999" OBS_STATUS="ND"/>
    <Obs TIME_PERIOD="2018-02-07" OBS_VALUE="4390000" OBS_STATUS="A"/>
    <Obs TIME_PERIOD="2018-02-28" OBS_VALUE="4420000" OBS_STATUS="A"/>
  </Series>
</DataSet>
"""
            with zipfile.ZipFile(h41_zip, "w") as zf:
                zf.writestr("H41_data.xml", xml_body)
            loaded_h41 = load_fed_ddp_xml_series(h41_zip, ("RESPPA_N.WW",))
            self.assertEqual(loaded_h41["RESPPA_N.WW"]["2018-01"], 4400000.0)
            self.assertEqual(loaded_h41["RESPPA_N.WW"]["2018-02"], 4420000.0)

            mts_json = tp / "treasury_mts_table_1.json"
            month_names = [
                ("2017-01", "January", "01"),
                ("2017-02", "February", "02"),
                ("2017-03", "March", "03"),
                ("2017-04", "April", "04"),
                ("2017-05", "May", "05"),
                ("2017-06", "June", "06"),
                ("2017-07", "July", "07"),
                ("2017-08", "August", "08"),
                ("2017-09", "September", "09"),
                ("2017-10", "October", "10"),
                ("2017-11", "November", "11"),
                ("2017-12", "December", "12"),
                ("2018-01", "January", "01"),
            ]
            rows = [
                {
                    "record_date": "2018-01-31",
                    "classification_desc": "Total Outlays",
                    "record_calendar_month": "01",
                    "sequence_number_cd": "2.99",
                    "current_month_gross_outly_amt": "999999",
                    "current_month_dfct_sur_amt": "-999999",
                },
                {
                    "record_date": "2018-01-31",
                    "classification_desc": "January",
                    "record_calendar_month": "01",
                    "sequence_number_cd": "1.1",
                    "current_month_gross_outly_amt": "900",
                    "current_month_dfct_sur_amt": "-900",
                },
            ]
            for idx, (ym, mname, rcm) in enumerate(month_names):
                rows.append({
                    "record_date": f"{ym}-28",
                    "classification_desc": mname,
                    "record_calendar_month": rcm,
                    "sequence_number_cd": f"2.{idx + 1}",
                    "current_month_gross_outly_amt": "100.0" if ym != "2018-01" else "200.0",
                    "current_month_dfct_sur_amt": "-10.0" if ym != "2018-01" else "-50.0",
                })
            mts_json.write_text(json.dumps({"data": rows}), encoding="utf-8")
            mts_out = load_treasury_mts_deficit_ratio_12m(mts_json)
            self.assertNotIn("2017-11", mts_out)
            self.assertAlmostEqual(mts_out["2017-12"], (-120.0 / 1200.0) * 100.0, places=9)
            self.assertAlmostEqual(mts_out["2018-01"], (-160.0 / 1300.0) * 100.0, places=9)

    def test_macro_panel_emits_five_orthogonal_columns_simulated(self):
        import zipfile
        from stages.stage3_align import STAGE4_ALIGNED_MACRO_COLS, TIER1_MASK_MACRO_COLS, build_stage2_macro_monthly_panel

        for col in (
            "us_fed_assets_12m_pct",
            "tw_reserve_money_12m_pct",
            "home_cb_balance_sheet_12m_pct",
            "tw_fx_deposits_12m_pct",
            "us_treasury_deficit_outlay_pct",
        ):
            self.assertIn(col, STAGE4_ALIGNED_MACRO_COLS)
            self.assertIn(col, TIER1_MASK_MACRO_COLS)
        self.assertEqual(len(TIER1_MASK_MACRO_COLS), 83)

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            s2 = tp / "s2"
            s4m = tp / "s4m"
            s2.mkdir(parents=True)
            s4m.mkdir(parents=True)
            for zname in (
                "bis_WS_LONG_CPI_csv_col.zip",
                "bis_WS_XRU_csv_col.zip",
                "bis_WS_CBPOL_csv_col.zip",
                "bis_WS_TC_csv_col.zip",
                "bis_WS_CREDIT_GAP_csv_col.zip",
                "bis_WS_DSR_csv_col.zip",
                "bis_WS_EER_csv_col.zip",
                "bis_WS_SPP_csv_col.zip",
            ):
                with zipfile.ZipFile(s2 / zname, "w") as zf:
                    zf.writestr("data.csv", "REF_AREA,FREQ,UNIT_MEASURE,COLLECTION,2018-01,2018-Q1\n")
            for jname in (
                "imf_weo_PCPIPCH.json",
                "imf_weo_PPPEX.json",
                "imf_weo_GGXWDG_NGDP.json",
                "imf_weo_NGDP_RPCH.json",
                "imf_weo_BCA_NGDPD.json",
                "imf_weo_LUR.json",
                "imf_weo_NGDPDPC.json",
                "imf_weo_PPPPC.json",
                "imf_weo_GGR_G01_GDP_PT.json",
                "imf_weo_GGXCNL_NGDP.json",
                "imf_Privatedebt_all.json",
                "imf_HH_ALL.json",
                "imf_NFC_ALL.json",
            ):
                (s2 / jname).write_text("{}", encoding="utf-8")

            # Fed H4.1 2017-01 (4000) -> 2018-01 (4400 => +10.0%)
            with zipfile.ZipFile(s4m / "fed_ddp_H41.zip", "w") as zf:
                zf.writestr(
                    "H41_data.xml",
                    '<?xml version="1.0" encoding="UTF-8"?>'
                    '<DataSet><Series SERIES_NAME="RESPPA_N.WW">'
                    '<Obs TIME_PERIOD="2017-01-25" OBS_VALUE="4000" OBS_STATUS="A"/>'
                    '<Obs TIME_PERIOD="2018-01-31" OBS_VALUE="4400" OBS_STATUS="A"/>'
                    "</Series></DataSet>",
                )

            # CBC EF01 & EF03
            cbc_res = {
                "data": {
                    "structure": {"1": [{"data": "Reserve money"}], "2": [{"data": "End of period"}], "3": [{"data": "Annual growth rate"}]},
                    "dataSets": [["2018M01", "7.50"]],
                }
            }
            (s4m / "cbc_EF01M01en.json").write_text(json.dumps(cbc_res), encoding="utf-8")
            cbc_fx = {
                "data": {
                    "structure": {"1": [{"data": "Deposits of monetary institutions-Deposits held by enterprises & individuals-Foreign currency deposits"}], "2": [{"data": "Annual growth rate"}]},
                    "dataSets": [["2018M01", "11.25"]],
                }
            }
            (s4m / "cbc_EF03M01en.json").write_text(json.dumps(cbc_fx), encoding="utf-8")

            # Treasury MTS 12 months ending 2018-01
            m_seq = [
                ("2017-02", "February", "02"), ("2017-03", "March", "03"), ("2017-04", "April", "04"),
                ("2017-05", "May", "05"), ("2017-06", "June", "06"), ("2017-07", "July", "07"),
                ("2017-08", "August", "08"), ("2017-09", "September", "09"), ("2017-10", "October", "10"),
                ("2017-11", "November", "11"), ("2017-12", "December", "12"), ("2018-01", "January", "01"),
            ]
            mts_rows = [
                {
                    "record_date": f"{ym}-28",
                    "classification_desc": nm,
                    "record_calendar_month": rcm,
                    "sequence_number_cd": "2.1",
                    "current_month_gross_outly_amt": "100",
                    "current_month_dfct_sur_amt": "-15",
                }
                for ym, nm, rcm in m_seq
            ]
            (s4m / "treasury_mts_table_1.json").write_text(json.dumps({"data": mts_rows}), encoding="utf-8")

            _, macro_lookup, _ = build_stage2_macro_monthly_panel(s2, ["2018-01"], stage4_macro_dir=s4m)
            us_rec = macro_lookup[("US", "2018-01")]
            tw_rec = macro_lookup[("TW", "2018-01")]
            gb_rec = macro_lookup[("GB", "2018-01")]
            self.assertAlmostEqual(float(us_rec["us_fed_assets_12m_pct"]), 10.0, places=4)
            self.assertAlmostEqual(float(us_rec["home_cb_balance_sheet_12m_pct"]), 10.0, places=4)
            self.assertAlmostEqual(float(us_rec["us_treasury_deficit_outlay_pct"]), -15.0, places=4)
            self.assertEqual(us_rec["tw_reserve_money_12m_pct"], "")
            self.assertEqual(us_rec["tw_fx_deposits_12m_pct"], "")

            self.assertAlmostEqual(float(tw_rec["tw_reserve_money_12m_pct"]), 7.5, places=4)
            self.assertAlmostEqual(float(tw_rec["home_cb_balance_sheet_12m_pct"]), 7.5, places=4)
            self.assertAlmostEqual(float(tw_rec["tw_fx_deposits_12m_pct"]), 11.25, places=4)
            self.assertEqual(tw_rec["us_fed_assets_12m_pct"], "")
            self.assertEqual(tw_rec["us_treasury_deficit_outlay_pct"], "")

            self.assertEqual(gb_rec["home_cb_balance_sheet_12m_pct"], "")

    def test_locked_test_bookkeeping_planning_and_isolation_guards_simulated(self):
        from core.locks import LockViolationError
        from stages.stage4_scale_up import (
            count_sealed_locked_test_files_on_disk,
            plan_stage4_tw_locked_test_bookkeeping,
            plan_stage4_us_locked_test_bookkeeping,
        )

        em = [
            {"entity_id": "TW_B", "jurisdiction_exchange": "TW", "primary_symbol": "2330", "all_symbols": "2330", "side": "locked_test_company"},
            {"entity_id": "TW_AEXT", "jurisdiction_exchange": "TW", "primary_symbol": "2317", "all_symbols": "2317", "side": "locked_test_company"},
            {"entity_id": "TW_PRE04", "jurisdiction_exchange": "TW", "primary_symbol": "1101", "all_symbols": "1101", "side": "locked_test_company"},
            {"entity_id": "TW_TRAIN", "jurisdiction_exchange": "TW", "primary_symbol": "2454", "all_symbols": "2454", "side": "train_company"},
            {"entity_id": "US_T1", "jurisdiction_exchange": "US", "primary_symbol": "SIMT1", "all_symbols": "SIMT1", "side": "locked_test_company"},
            {"entity_id": "US_T2", "jurisdiction_exchange": "US", "primary_symbol": "SIMT2", "all_symbols": "SIMT2", "side": "locked_test_company"},
            {"entity_id": "US_REUSE_1", "jurisdiction_exchange": "US", "primary_symbol": "DUP", "all_symbols": "DUP", "side": "locked_test_company"},
            {"entity_id": "US_REUSE_2", "jurisdiction_exchange": "US", "primary_symbol": "DUP", "all_symbols": "DUP", "side": "train_company"},
        ]
        nested = [
            {"entity_id": "TW_AEXT", "jurisdiction_exchange": "TW", "primary_symbol": "2317", "sampling_stratum_id": "S02", "side": "locked_test_company", "stratum_draw_rank": "1", "ipo_date": "2010-01-01", "delisting_date": ""},
            {"entity_id": "TW_PRE04", "jurisdiction_exchange": "TW", "primary_symbol": "1101", "sampling_stratum_id": "S05", "side": "locked_test_company", "stratum_draw_rank": "1", "ipo_date": "1995-01-01", "delisting_date": "2002-06-01"},
            {"entity_id": "TW_B", "jurisdiction_exchange": "TW", "primary_symbol": "2330", "sampling_stratum_id": "S03", "side": "locked_test_company", "stratum_draw_rank": "2", "ipo_date": "2000-01-01", "delisting_date": ""},
        ]
        sample = [
            {"test_sample_priority_rank": "1", "entity_id": "TW_B", "jurisdiction_exchange": "TW", "primary_symbol": "2330", "sampling_stratum_id": "S03", "side": "locked_test_company"},
            {"test_sample_priority_rank": "2", "entity_id": "US_REUSE_1", "jurisdiction_exchange": "US", "primary_symbol": "DUP", "sampling_stratum_id": "S00", "side": "locked_test_company"},
            {"test_sample_priority_rank": "3", "entity_id": "US_T1", "jurisdiction_exchange": "US", "primary_symbol": "SIMT1", "sampling_stratum_id": "S00", "side": "locked_test_company"},
            {"test_sample_priority_rank": "4", "entity_id": "US_T2", "jurisdiction_exchange": "US", "primary_symbol": "SIMT2", "sampling_stratum_id": "S17", "side": "locked_test_company"},
        ]

        plan_a = plan_stage4_tw_locked_test_bookkeeping(nested, sample, em, tw_test_mode="tw_test_a")
        self.assertEqual([x["entity_id"] for x in plan_a], ["TW_B", "TW_AEXT"])
        self.assertEqual([x["tw_test_subset"] for x in plan_a], ["tw_test_b_sample", "tw_test_a_extension"])

        plan_b = plan_stage4_tw_locked_test_bookkeeping(nested, sample, em, tw_test_mode="tw_test_b")
        self.assertEqual([x["entity_id"] for x in plan_b], ["TW_B"])

        with self.assertRaises(LockViolationError):
            plan_stage4_tw_locked_test_bookkeeping(
                nested + [{"entity_id": "TW_TRAIN", "jurisdiction_exchange": "TW", "primary_symbol": "2454", "side": "train_company"}],
                sample,
                em,
            )

        us_plan = plan_stage4_us_locked_test_bookkeeping(sample, em, {"SIMT1"}, max_us_companies=10)
        self.assertEqual([x["entity_id"] for x in us_plan], ["US_T2"])

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            s_tw = tp / "tw"
            s_av = tp / "av"
            s_tw.mkdir()
            s_av.mkdir()
            (s_tw / "2330_2020.json").write_text("{}", encoding="utf-8")
            (s_tw / "2454_2020.json").write_text("{}", encoding="utf-8")
            (s_av / "DUP_monthly_adj.json").write_text("{}", encoding="utf-8")
            audit = count_sealed_locked_test_files_on_disk(s_tw, s_av, em)
            self.assertEqual(audit["train_companies_touched"], 2)
            self.assertEqual(audit["sealed_tw_companies_on_disk"], 2)
            self.assertEqual(audit["sealed_us_companies_on_disk"], 1)

    def test_locked_test_bookkeeping_dry_run_and_mocked_sealed_fetch_simulated(self):
        import csv
        from core.indexes import redact_url_secrets
        from core.paths import build_project_paths
        from stages.stage4_scale_up import run_scale_up_fetch

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fp = build_project_paths(root)
            for d in (
                fp["source_registry"].parent,
                fp["processed_dir"] / "locks",
                fp["raw_dir"] / "stage3_prices" / "twse_fmsrfk",
                fp["raw_dir"] / "stage3_prices" / "av_us",
                fp["run_records_dir"] / "history",
                fp["secrets_dir"],
            ):
                d.mkdir(parents=True, exist_ok=True)
            (fp["secrets_dir"] / "alpha_vantage_api_key.txt").write_text("SIM_SECRET_KEY\n", encoding="utf-8")
            (fp["fetch_pages_script"]).parent.mkdir(parents=True, exist_ok=True)
            (fp["fetch_pages_script"]).write_text(
                "def seconds_still_to_wait(now_monotonic, last_request_monotonic, min_pause_seconds):\n    return 0.0\n",
                encoding="utf-8",
            )

            from core.registry import REGISTRY_COLUMNS

            with open(fp["source_registry"], "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(REGISTRY_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                for sid in ("twse_taiwan", "alpha_vantage"):
                    w.writerow({
                        "source_id": sid,
                        "source_name": sid,
                        "role": "primary",
                        "jurisdiction_scope": "TW" if sid == "twse_taiwan" else "US",
                        "access_mode": "http_json",
                        "keeping_class": "keep-private" if sid == "alpha_vantage" else "keep",
                        "read_once": "no",
                        "terms_verified": "yes",
                        "student_confirmed": "yes",
                        "requires_key": "yes" if sid == "alpha_vantage" else "no",
                        "secret_file_name": "alpha_vantage_api_key.txt" if sid == "alpha_vantage" else "",
                        "sec_user_agent_required": "no",
                        "min_pause_seconds": "0.01",
                        "daily_request_limit": "25" if sid == "alpha_vantage" else "none",
                        "terms_url": "https://example.invalid",
                        "terms_fetch_sha256": "0" * 64,
                        "terms_read_date": "2026-12-11",
                        "allowed_save_raw": "yes_private" if sid == "alpha_vantage" else "yes",
                        "allowed_train_models": "yes",
                        "allowed_publish_results": "no" if sid == "alpha_vantage" else "yes",
                        "allowed_ai_tool_use": "yes",
                        "attribution_notice": "sim",
                        "status": "terms_verified_ready",
                        "notes": "sim",
                    })

            em_rows = [
                {"entity_id": "SIM_TWB", "jurisdiction_exchange": "TW", "primary_symbol": "9901", "all_symbols": "9901", "side": "locked_test_company"},
                {"entity_id": "SIM_TWA", "jurisdiction_exchange": "TW", "primary_symbol": "9902", "all_symbols": "9902", "side": "locked_test_company"},
                {"entity_id": "SIM_UST", "jurisdiction_exchange": "US", "primary_symbol": "SIMUS", "all_symbols": "SIMUS", "side": "locked_test_company"},
                {"entity_id": "SIM_TR", "jurisdiction_exchange": "US", "primary_symbol": "SIMTR", "all_symbols": "SIMTR", "side": "train_company"},
            ]
            with open(fp["processed_dir"] / "locks" / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "all_symbols", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(em_rows)

            nested_rows = [
                {"entity_id": "SIM_TWB", "jurisdiction_exchange": "TW", "primary_symbol": "9901", "sampling_stratum_id": "S03", "side": "locked_test_company", "stratum_draw_rank": "1", "ipo_date": "2024-01-01", "delisting_date": "2025-12-31"},
                {"entity_id": "SIM_TWA", "jurisdiction_exchange": "TW", "primary_symbol": "9902", "sampling_stratum_id": "S02", "side": "locked_test_company", "stratum_draw_rank": "2", "ipo_date": "2025-01-01", "delisting_date": "2025-12-31"},
            ]
            with open(fp["processed_dir"] / "locks" / "stage4_nested_draw_order_test_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side", "stratum_draw_rank", "ipo_date", "delisting_date"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(nested_rows)

            sample_rows = [
                {"test_sample_priority_rank": "1", "entity_id": "SIM_TWB", "jurisdiction_exchange": "TW", "primary_symbol": "9901", "sampling_stratum_id": "S03", "side": "locked_test_company"},
                {"test_sample_priority_rank": "2", "entity_id": "SIM_UST", "jurisdiction_exchange": "US", "primary_symbol": "SIMUS", "sampling_stratum_id": "S00", "side": "locked_test_company"},
            ]
            with open(fp["processed_dir"] / "locks" / "stage4_test_side_sample_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(sample_rows)

            g2_doc = {"frozen": True, "decisions": {"G2-01_stage4_scope_and_constraints": {"max_wall_clock_seconds": 600}, "G2-02_frozen_test_side_draw": {"master_seed": "20261211"}}}
            g2_path = fp["pipeline_dir"] / "gate2_parameters_v1.json"
            g2_path.write_text(json.dumps(g2_doc), encoding="utf-8")

            c_dry, out_dry, err_dry = _run_cli(
                [
                    "--config", str(g2_path),
                    "--segments", "scale-up-fetch",
                    "--locked-test-bookkeeping",
                    "--tw-test-mode", "tw_test_a",
                    "--skip-limited-apis",
                    "--dry-run",
                ],
                repo_root=root,
            )
            self.assertEqual(c_dry, 0, msg=err_dry)
            self.assertIn("planned_tw_locked_test_companies\t2", out_dry)
            self.assertIn("planned_tw_b_sample_companies\t1", out_dry)
            self.assertIn("planned_tw_a_extension_companies\t1", out_dry)
            self.assertIn("planned_tw_fmsrfk_requests_remaining\t3", out_dry)
            self.assertIn("requests_sent\t0", out_dry)
            for forbidden in ("SIM_TWB", "SIM_TWA", "9901", "9902", "SIMUS"):
                self.assertNotIn(forbidden, out_dry)

            def _fake_sealed_fetch(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                payload = '{"stat": "OK", "data": []}\n' if "twse.com.tw" in url else '{"Meta Data": {"sim": true}}\n'
                Path(output_path).write_text(payload + " " * 60, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200,
                    "bytes": len(payload) + 60,
                    "sha256": "2" * 64,
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "",
                }

            out_tw_buf = io.StringIO()
            cfg_tw = {
                "frozen": True,
                "decisions": g2_doc["decisions"],
                "locked_test_bookkeeping": True,
                "tw_test_mode": "tw_test_a",
                "skip_limited_apis": True,
                "max_runtime_seconds": 600,
            }
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=_fake_sealed_fetch), unittest.mock.patch(
                "stages.stage4_scale_up.time.sleep"
            ), contextlib.redirect_stdout(out_tw_buf):
                rc_tw = run_scale_up_fetch(fp, cfg_tw, ["--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--skip-limited-apis"])
            self.assertEqual(rc_tw, 0)
            self.assertEqual(list((fp["raw_dir"] / "stage3_prices" / "twse_fmsrfk").glob("*")), [])
            self.assertEqual(len(list((fp["raw_dir"] / "stage4_locked_test_prices" / "twse_fmsrfk").glob("*.json"))), 3)

            # Day 2 US sealed fetch preserves existing TW manifest rows
            cfg_us = {
                "frozen": True,
                "decisions": g2_doc["decisions"],
                "locked_test_bookkeeping": True,
                "tw_test_mode": "tw_test_a",
                "sources": ["alpha_vantage"],
                "us_locked_test_limit": 12,
                "max_runtime_seconds": 600,
            }
            out_us_buf = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=_fake_sealed_fetch), unittest.mock.patch(
                "stages.stage4_scale_up.time.sleep"
            ), contextlib.redirect_stdout(out_us_buf):
                rc_us = run_scale_up_fetch(fp, cfg_us, ["--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage"])
            self.assertEqual(rc_us, 0)
            self.assertEqual(list((fp["raw_dir"] / "stage3_prices" / "av_us").glob("*")), [])
            self.assertTrue((fp["raw_dir"] / "stage4_locked_test_prices" / "av_us" / "SIMUS_monthly_adj.json").is_file())
            self.assertTrue((fp["raw_dir"] / "stage4_locked_test_prices" / "av_us" / "SIMUS_splits.json").is_file())
            manifest_p = fp["processed_dir"] / "stage4_locked_test_bookkeeping_manifest.tsv"
            with open(manifest_p, encoding="utf-8", newline="") as fh:
                m_rows = list(csv.DictReader(fh, delimiter="\t"))
            self.assertEqual(len(m_rows), 3)
            self.assertEqual({r["entity_id"]: r["bookkeeping_status"] for r in m_rows}, {"SIM_TWB": "complete", "SIM_TWA": "complete", "SIM_UST": "complete"})

            from core.locks import LockViolationError

            (fp["raw_dir"] / "stage4_locked_test_prices" / "av_us" / "SIMTR_monthly_adj.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(LockViolationError):
                run_scale_up_fetch(fp, cfg_tw, ["--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--skip-limited-apis"])

    def test_count_requests_in_utc_day(self):
        from core.indexes import append_download_index_row, count_requests_in_utc_day

        with tempfile.TemporaryDirectory() as tmp:
            idx = Path(tmp) / "Download index.tsv"
            for sec in ("01", "02"):
                append_download_index_row(
                    idx,
                    {
                        "source_id": "alpha_vantage",
                        "redacted_url": "https://www.alphavantage.co/query?function=SPLITS&symbol=SIM&apikey=REDACTED",
                        "requested_at": f"2026-12-14 09:40:{sec} +0800",
                        "http_status": "200",
                        "bytes": "40",
                        "sha256": "a" * 64,
                        "relative_path": "",
                        "event_kind": "stage3_batch1_fetch",
                    },
                )
            append_download_index_row(
                idx,
                {
                    "source_id": "alpha_vantage",
                    "redacted_url": "https://www.alphavantage.co/terms_of_service/",
                    "requested_at": "2026-12-14 09:35:00 +0800",
                    "http_status": "200",
                    "bytes": "100",
                    "sha256": "b" * 64,
                    "relative_path": "",
                    "event_kind": "terms_fetch",
                },
            )
            append_download_index_row(
                idx,
                {
                    "source_id": "alpha_vantage",
                    "redacted_url": "https://www.alphavantage.co/query?function=SPLITS&symbol=DEL&apikey=REDACTED",
                    "requested_at": "2026-12-14 09:40:05 +0800",
                    "http_status": "200",
                    "bytes": "40",
                    "sha256": "c" * 64,
                    "relative_path": "",
                    "event_kind": "deleted_after_processing",
                },
            )

            # Local +0800 crossed to 2026-12-15 (02:05 +0800), still 2026-12-14 18:05 UTC -> stays locked on same UTC day
            t_local_next = datetime.datetime(2026, 12, 14, 18, 5, 0, tzinfo=datetime.timezone.utc)
            self.assertEqual(
                count_requests_in_utc_day(idx, "alpha_vantage", now_utc=t_local_next, url_substring="/query?"),
                2,
            )
            # Without url_substring filter, terms_fetch in same UTC day is also counted
            self.assertEqual(
                count_requests_in_utc_day(idx, "alpha_vantage", now_utc=t_local_next),
                3,
            )
            # Next UTC day even <24h after requests (2026-12-15 00:30 UTC, <24h after 2026-12-14 01:40 UTC) -> 0 (no 24h rolling lock)
            t_utc_next_lt24 = datetime.datetime(2026, 12, 15, 0, 30, 0, tzinfo=datetime.timezone.utc)
            self.assertEqual(
                count_requests_in_utc_day(idx, "alpha_vantage", now_utc=t_utc_next_lt24, url_substring="/query?"),
                0,
            )

    def test_detect_us_splits_needed_from_monthly_adjusted(self):
        from stages.stage3_lock_and_fetch import detect_us_splits_needed_from_monthly_adjusted

        # Zero-split steady + regular dividend series -> False
        zero_split_doc = {
            "Monthly Adjusted Time Series": {
                "2024-01-31": {"4. close": "100.00", "5. adjusted close": "98.00", "7. dividend amount": "0.00"},
                "2024-02-29": {"4. close": "105.00", "5. adjusted close": "102.90", "7. dividend amount": "0.00"},
                "2024-03-29": {"4. close": "100.00", "5. adjusted close": "98.98", "7. dividend amount": "1.00"},
                "2024-04-30": {"4. close": "103.00", "5. adjusted close": "101.9494", "7. dividend amount": "0.00"},
            }
        }
        need, reason = detect_us_splits_needed_from_monthly_adjusted(zero_split_doc)
        self.assertFalse(need)
        self.assertEqual(reason, "verified_zero_split")

        # Non-dividend 2:1 split (close drops by 2, adjusted close continuous -> gross_fac ~ 2.0) -> True
        split_2to1_doc = {
            "Monthly Adjusted Time Series": {
                "2024-01-31": {"4. close": "100.00", "5. adjusted close": "50.00", "7. dividend amount": "0.00"},
                "2024-02-29": {"4. close": "50.00", "5. adjusted close": "50.00", "7. dividend amount": "0.00"},
            }
        }
        need2, reason2 = detect_us_splits_needed_from_monthly_adjusted(split_2to1_doc)
        self.assertTrue(need2)
        self.assertEqual(reason2, "nodiv_factor_jump")

        # Dividend-month 2:1 split -> True
        div_split_doc = {
            "Monthly Adjusted Time Series": {
                "2024-01-31": {"4. close": "100.00", "5. adjusted close": "49.50", "7. dividend amount": "0.00"},
                "2024-02-29": {"4. close": "50.00", "5. adjusted close": "50.00", "7. dividend amount": "1.00"},
            }
        }
        need3, reason3 = detect_us_splits_needed_from_monthly_adjusted(div_split_doc)
        self.assertTrue(need3)
        self.assertEqual(reason3, "div_month_factor_jump")

        # AV double-applied 0.125 reverse split (gross_fac = 0.015625) -> True
        rev_bug_doc = {
            "Monthly Adjusted Time Series": {
                "2014-07-31": {"4. close": "1.00", "5. adjusted close": "64.00", "7. dividend amount": "0.00"},
                "2014-08-29": {"4. close": "8.00", "5. adjusted close": "8.00", "7. dividend amount": "0.00"},
            }
        }
        need4, reason4 = detect_us_splits_needed_from_monthly_adjusted(rev_bug_doc)
        self.assertTrue(need4)
        self.assertEqual(reason4, "nodiv_factor_jump")

        # Small cumulative drift across dividend adjustments exceeding 2% -> True
        drift_doc = {
            "Monthly Adjusted Time Series": {
                "2024-01-31": {"4. close": "100.00", "5. adjusted close": "95.00", "7. dividend amount": "0.00"},
                "2024-02-29": {"4. close": "100.00", "5. adjusted close": "96.50", "7. dividend amount": "1.00"},
                "2024-03-29": {"4. close": "100.00", "5. adjusted close": "98.10", "7. dividend amount": "1.00"},
                "2024-04-30": {"4. close": "100.00", "5. adjusted close": "99.80", "7. dividend amount": "1.00"},
                "2024-05-31": {"4. close": "100.00", "5. adjusted close": "101.50", "7. dividend amount": "1.00"},
            }
        }
        need5, reason5 = detect_us_splits_needed_from_monthly_adjusted(drift_doc)
        self.assertTrue(need5)
        self.assertEqual(reason5, "cumulative_factor_drift")

        # Fail-open skip on AV Error Message / empty / single-month, fail-closed on missing Monthly Adjusted key stub
        self.assertEqual(detect_us_splits_needed_from_monthly_adjusted({"Error Message": "Invalid API call"}), (False, "provider_error_or_notice_skip_splits"))
        self.assertEqual(detect_us_splits_needed_from_monthly_adjusted({"Monthly Adjusted Time Series": {}}), (False, "empty_monthly_series_skip_splits"))
        self.assertEqual(
            detect_us_splits_needed_from_monthly_adjusted({"Monthly Adjusted Time Series": {"2026-11-30": {"4. close": "10", "5. adjusted close": "10", "7. dividend amount": "0"}}}),
            (False, "single_month_no_prior_bar"),
        )
        self.assertEqual(detect_us_splits_needed_from_monthly_adjusted({"Meta Data": {"sim": True}}), (True, "missing_monthly_series_fetch_splits"))

    def test_adaptive_splits_and_multi_stratum_train_and_sealed_test(self):
        from stages.stage4_scale_up import plan_stage4_us_train_expansion, run_scale_up_fetch

        with tempfile.TemporaryDirectory() as tmp:
            fp, _, g2_doc = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(Path(tmp), include_batch1=True)
            em_path = fp["processed_dir"] / "locks" / "entity_master_v1.tsv"
            nt_path = fp["processed_dir"] / "stage3_nested_draw_order_train.tsv"

            # Extend simulated repo with S20_sim, S21_sim, extra S00 up to 14 unfetched, plus locked-test US entities
            with open(em_path, encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            with open(nt_path, encoding="utf-8", newline="") as fh:
                nt_rows = list(csv.DictReader(fh, delimiter="\t"))

            for idx in range(13, 19):
                eid = f"SIM_NEST_S00_{idx}"
                sym = f"S00SYM{idx}"
                em_rows.append({
                    "entity_id": eid, "jurisdiction_exchange": "US", "primary_symbol": sym,
                    "all_symbols": sym, "side": "train_company", "sampling_stratum_id": "S00_very_complete",
                })
                nt_rows.append({
                    "entity_id": eid, "jurisdiction_exchange": "US", "primary_symbol": sym,
                    "sampling_stratum_id": "S00_very_complete", "side": "train_company",
                    "stratum_draw_rank": str(idx), "ipo_date": "2005-01-01", "delisting_date": "",
                })
            for sid, prefix in (("S20_sim", "S20SYM"), ("S21_sim", "S21SYM")):
                for idx in (1, 2, 3):
                    eid = f"SIM_{sid}_{idx}"
                    sym = f"{prefix}{idx}"
                    em_rows.append({
                        "entity_id": eid, "jurisdiction_exchange": "US", "primary_symbol": sym,
                        "all_symbols": sym, "side": "train_company", "sampling_stratum_id": sid,
                    })
                    nt_rows.append({
                        "entity_id": eid, "jurisdiction_exchange": "US", "primary_symbol": sym,
                        "sampling_stratum_id": sid, "side": "train_company",
                        "stratum_draw_rank": str(idx), "ipo_date": "2005-01-01", "delisting_date": "",
                    })
            for idx, sym in ((1, "TSTUS0"), (2, "TSTUSS")):
                em_rows.append({
                    "entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym,
                    "all_symbols": sym, "side": "locked_test_company", "sampling_stratum_id": "S00_very_complete",
                })

            with open(em_path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(em_rows)
            with open(nt_path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(nt_rows[0].keys()), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(nt_rows)

            sample_cols = ("test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side")
            sample_rows = [
                {"test_sample_priority_rank": "1", "entity_id": "SIM_LK_1", "jurisdiction_exchange": "US", "primary_symbol": "TSTUS0", "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"},
                {"test_sample_priority_rank": "2", "entity_id": "SIM_LK_2", "jurisdiction_exchange": "US", "primary_symbol": "TSTUSS", "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"},
            ]
            with open(fp["processed_dir"] / "locks" / "stage4_nested_draw_order_test_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side", "stratum_draw_rank"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "TSTUS0"), (2, "TSTUSS")):
                    w.writerow({"entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company", "stratum_draw_rank": str(idx)})
            with open(fp["processed_dir"] / "locks" / "stage4_test_side_sample_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=sample_cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(sample_rows)

            # Validate multi-stratum planning & fail-closed refusals
            plan_multi = plan_stage4_us_train_expansion(
                nt_rows,
                em_rows,
                set(),
                s00_target_add=14,
                exploration_stratum_id="S20_sim:2,S21_sim:2",
                exploration_target_add=4,
                max_us_companies=18,
            )
            self.assertEqual(len(plan_multi), 18)
            self.assertEqual([r["entity_id"] for r in plan_multi[:4]], ["SIM_S20_sim_1", "SIM_S20_sim_2", "SIM_S21_sim_1", "SIM_S21_sim_2"])
            self.assertEqual(sum(1 for r in plan_multi if r["expansion_role"] == "us_s00_vc"), 14)
            for bad in ("S00_very_complete:2,S20_sim:2", "S20_sim:1,S20_sim:1", "S99_bad:2", "S20_sim:0", "S20_sim,S21_sim"):
                with self.assertRaises(ValueError):
                    plan_stage4_us_train_expansion(nt_rows, em_rows, set(), exploration_stratum_id=bad)

            zero_payload = {
                "Monthly Adjusted Time Series": {
                    "2024-01-31": {"4. close": "100.00", "5. adjusted close": "100.00", "7. dividend amount": "0.00"},
                    "2024-02-29": {"4. close": "104.00", "5. adjusted close": "104.00", "7. dividend amount": "0.00"},
                }
            }
            split_payload = {
                "Monthly Adjusted Time Series": {
                    "2024-01-31": {"4. close": "100.00", "5. adjusted close": "50.00", "7. dividend amount": "0.00"},
                    "2024-02-29": {"4. close": "50.00", "5. adjusted close": "50.00", "7. dividend amount": "0.00"},
                }
            }

            train_http_calls = []

            def _fake_adaptive_train(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                nm = Path(output_path).name
                train_http_calls.append(nm)
                if nm.endswith("_monthly_adj.json"):
                    doc = split_payload if nm.startswith("S21SYM1_") else zero_payload
                else:
                    doc = {"symbol": nm.split("_")[0], "data": [{"effective_date": "2024-02-15", "split_factor": "2.0"}]}
                raw_txt = json.dumps(doc)
                Path(output_path).write_text(raw_txt, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url), "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200, "bytes": len(raw_txt), "sha256": "3" * 64,
                    "truncated": False, "allowance_exhausted": "", "host_refusal": "", "error": "",
                }

            cfg_day1 = {
                "frozen": True, "decisions": g2_doc["decisions"], "wave1_only": True,
                "us_exploration_stratum": "S20_sim:2,S21_sim:2", "adaptive_splits": True, "max_runtime_seconds": 300,
            }
            with unittest.mock.patch("stages.stage4_scale_up.STAGE4_OPEN_MACRO_SPECS", ()), unittest.mock.patch(
                "stages.stage4_scale_up.MI_INDEX_START_MONTH", "2026-12"
            ), unittest.mock.patch("stages.stage4_scale_up.BWIBBU_START_MONTH", "2026-12"), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_fake_adaptive_train
            ), unittest.mock.patch("stages.stage3_lock_and_fetch.time.sleep"), contextlib.redirect_stdout(io.StringIO()):
                rc_d1 = run_scale_up_fetch(fp, cfg_day1, ["--segments", "scale-up-fetch", "--wave1-only", "--adaptive-splits"])
            self.assertEqual(rc_d1, 0)
            self.assertIn("S21SYM1_splits.json", train_http_calls)
            self.assertNotIn("S20SYM1_splits.json", train_http_calls)
            self.assertTrue((fp["raw_dir"] / "stage3_prices" / "av_us" / "S20SYM1_splits.json").is_file())
            stub_s20 = json.loads((fp["raw_dir"] / "stage3_prices" / "av_us" / "S20SYM1_splits.json").read_text(encoding="utf-8"))
            self.assertEqual(stub_s20["data"], [])
            self.assertEqual(stub_s20["split_source"], "adaptive_verified_zero_split")
            self.assertLessEqual(len(train_http_calls), 24)
            s_d1 = json.loads((fp["processed_dir"] / "stage4_scale_up_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(s_d1["av_companies_newly_fetched"], 18)
            self.assertEqual(s_d1["av_requests_sent_now"], 19)

            # Sealed Day 2 locked-test adaptive SPLITS (fresh Download index so full 24/day cap applies)
            (fp["download_index"]).write_text(
                "source_id\tredacted_url\trequested_at\thttp_status\tbytes\tsha256\trelative_path\tevent_kind\treplaces_sha256\tnotes\n",
                encoding="utf-8",
            )
            sealed_http_calls = []

            def _fake_adaptive_sealed(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                nm = Path(output_path).name
                sealed_http_calls.append(nm)
                if nm.endswith("_monthly_adj.json"):
                    doc = split_payload if nm.startswith("TSTUSS_") else zero_payload
                else:
                    doc = {"symbol": "TSTUSS", "data": [{"effective_date": "2024-02-15", "split_factor": "2.0"}]}
                raw_txt = json.dumps(doc)
                Path(output_path).write_text(raw_txt, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url), "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200, "bytes": len(raw_txt), "sha256": "4" * 64,
                    "truncated": False, "allowance_exhausted": "", "host_refusal": "", "error": "",
                }

            cfg_d2 = {
                "frozen": True, "decisions": g2_doc["decisions"], "locked_test_bookkeeping": True,
                "sources": ["alpha_vantage"], "adaptive_splits": True, "us_locked_test_limit": 24, "max_runtime_seconds": 300,
            }
            out_d2 = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=_fake_adaptive_sealed), unittest.mock.patch(
                "stages.stage4_scale_up.time.sleep"
            ), contextlib.redirect_stdout(out_d2):
                rc_d2 = run_scale_up_fetch(fp, cfg_d2, ["--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage", "--adaptive-splits"])
            self.assertEqual(rc_d2, 0)
            self.assertEqual(sealed_http_calls, ["TSTUS0_monthly_adj.json", "TSTUSS_monthly_adj.json", "TSTUSS_splits.json"])
            self.assertIn("av_splits_calls_saved\t1", out_d2.getvalue())
            self.assertIn("av_requests_sent_now\t3", out_d2.getvalue())
            self.assertIn("av_companies_newly_fetched\t2", out_d2.getvalue())
            self.assertIn("sealed_dir_train_touched\t0", out_d2.getvalue())

    def test_defects_abd_sealed_storage_path_provider_no_data_and_v3_run_record(self):
        from core.indexes import redact_url_secrets
        from core.run_record import sha256_file
        from stages.stage4_scale_up import _classify_us_sealed_bookkeeping_status, run_scale_up_fetch

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            adj_p = tdir / "A_monthly_adj.json"
            spl_p = tdir / "A_splits.json"
            self.assertEqual(_classify_us_sealed_bookkeeping_status(adj_p, spl_p), (0, "pending"))
            adj_p.write_text('{"Monthly Adjusted Time Series": {"2024-01-31": {"4. close": "10"}}}', encoding="utf-8")
            self.assertEqual(_classify_us_sealed_bookkeeping_status(adj_p, spl_p), (1, "partial"))
            spl_p.write_text('{"symbol": "A", "data": []}', encoding="utf-8")
            self.assertEqual(_classify_us_sealed_bookkeeping_status(adj_p, spl_p), (2, "complete"))
            adj_p.write_text('{"Error Message": "Invalid API call."}', encoding="utf-8")
            self.assertEqual(_classify_us_sealed_bookkeeping_status(adj_p, spl_p), (2, "provider_no_data"))
            adj_p.write_text('{"Monthly Adjusted Time Series": {}}', encoding="utf-8")
            self.assertEqual(_classify_us_sealed_bookkeeping_status(adj_p, spl_p), (2, "provider_no_data"))

            fp, _, g2_doc = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(tdir / "repo", include_batch1=True)
            em_path = fp["processed_dir"] / "locks" / "entity_master_v1.tsv"
            with open(em_path, encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            for idx, sym in ((1, "TSTERR"), (2, "TSTOK")):
                em_rows.append({
                    "entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym,
                    "all_symbols": sym, "side": "locked_test_company", "sampling_stratum_id": "S00_very_complete",
                })
            with open(em_path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(em_rows)
            with open(fp["processed_dir"] / "locks" / "stage4_nested_draw_order_test_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side", "stratum_draw_rank"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "TSTERR"), (2, "TSTOK")):
                    w.writerow({"entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company", "stratum_draw_rank": str(idx)})
            with open(fp["processed_dir"] / "locks" / "stage4_test_side_sample_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "TSTERR"), (2, "TSTOK")):
                    w.writerow({"test_sample_priority_rank": str(idx), "entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"})

            # Defect A: --dry-run sealed storage path must point to Data Downloads/Pipeline data/raw/...
            rc_dry, out_dry, err_dry = _run_cli(
                [
                    "--config", str(fp["pipeline_dir"] / "gate2_parameters_v1.json"),
                    "--segments", "scale-up-fetch",
                    "--locked-test-bookkeeping",
                    "--sources", "alpha_vantage",
                    "--adaptive-splits",
                    "--dry-run",
                ],
                repo_root=tdir / "repo",
            )
            self.assertEqual(rc_dry, 0, msg=err_dry)
            self.assertIn("storage_root_sealed\tFinal Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/stage4_locked_test_prices", out_dry)
            self.assertNotIn("Data pipeline/raw/stage4_locked_test_prices", out_dry)

            # Defect B + Defect D on Day 1 train
            train_calls = []

            def _fake_train_err(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                nm = Path(output_path).name
                train_calls.append(nm)
                if nm == "S17SYM1_monthly_adj.json":
                    doc = {"Error Message": "Invalid API call."}
                elif nm == "S17SYM2_monthly_adj.json":
                    doc = {"Monthly Adjusted Time Series": {}}
                elif nm.endswith("_monthly_adj.json"):
                    doc = {
                        "Monthly Adjusted Time Series": {
                            "2024-01-31": {"4. close": "100.00", "5. adjusted close": "100.00", "7. dividend amount": "0.00"},
                            "2024-02-29": {"4. close": "102.00", "5. adjusted close": "102.00", "7. dividend amount": "0.00"},
                        }
                    }
                else:
                    doc = {"data": []}
                raw_txt = json.dumps(doc)
                Path(output_path).write_text(raw_txt, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url), "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200, "bytes": len(raw_txt), "sha256": "5" * 64,
                    "truncated": False, "allowance_exhausted": "", "host_refusal": "", "error": "",
                }

            cfg_d1 = {
                "frozen": True, "decisions": g2_doc["decisions"], "wave1_only": True,
                "us_exploration_stratum": "S17_sim:2", "adaptive_splits": True, "max_runtime_seconds": 300,
            }
            out_d1 = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.STAGE4_OPEN_MACRO_SPECS", ()), unittest.mock.patch(
                "stages.stage4_scale_up.MI_INDEX_START_MONTH", "2026-12"
            ), unittest.mock.patch("stages.stage4_scale_up.BWIBBU_START_MONTH", "2026-12"), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_fake_train_err
            ), unittest.mock.patch("stages.stage3_lock_and_fetch.time.sleep"), contextlib.redirect_stdout(out_d1):
                rc_d1 = run_scale_up_fetch(fp, cfg_d1, ["--segments", "scale-up-fetch", "--wave1-only", "--adaptive-splits"])
            self.assertEqual(rc_d1, 0)
            self.assertNotIn("S17SYM1_splits.json", train_calls)
            self.assertNotIn("S17SYM2_splits.json", train_calls)
            self.assertIn("av_provider_no_data_companies\t2", out_d1.getvalue())
            b1_rec = json.loads((fp["run_records_dir"] / "fetch_batch_1_run_record.json").read_text(encoding="utf-8"))
            self.assertEqual(b1_rec["summary"]["us_provider_no_data_skipped"], 2)
            self.assertEqual(b1_rec["parameters_sha256"], sha256_file(fp["pipeline_dir"] / "gate1_parameters_v3.json"))

            # Defect B on Day 2 sealed locked-test manifest
            sealed_calls = []

            def _fake_sealed_err(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                nm = Path(output_path).name
                sealed_calls.append(nm)
                if nm == "TSTERR_monthly_adj.json":
                    doc = {"Error Message": "Invalid API call."}
                elif nm == "TSTOK_monthly_adj.json":
                    doc = {
                        "Monthly Adjusted Time Series": {
                            "2024-01-31": {"4. close": "100.00", "5. adjusted close": "50.00", "7. dividend amount": "0.00"},
                            "2024-02-29": {"4. close": "50.00", "5. adjusted close": "50.00", "7. dividend amount": "0.00"},
                        }
                    }
                else:
                    doc = {"symbol": "TSTOK", "data": [{"effective_date": "2024-02-15", "split_factor": "2.0"}]}
                raw_txt = json.dumps(doc)
                Path(output_path).write_text(raw_txt, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url), "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200, "bytes": len(raw_txt), "sha256": "6" * 64,
                    "truncated": False, "allowance_exhausted": "", "host_refusal": "", "error": "",
                }

            cfg_d2 = {
                "frozen": True, "decisions": g2_doc["decisions"], "locked_test_bookkeeping": True,
                "sources": ["alpha_vantage"], "adaptive_splits": True, "us_locked_test_limit": 24, "max_runtime_seconds": 300,
            }
            out_d2 = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=_fake_sealed_err), unittest.mock.patch(
                "stages.stage4_scale_up.time.sleep"
            ), contextlib.redirect_stdout(out_d2):
                rc_d2 = run_scale_up_fetch(fp, cfg_d2, ["--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage", "--adaptive-splits"])
            self.assertEqual(rc_d2, 0)
            self.assertEqual(sealed_calls, ["TSTERR_monthly_adj.json", "TSTOK_monthly_adj.json", "TSTOK_splits.json"])
            self.assertIn("av_provider_no_data_companies\t1", out_d2.getvalue())
            with open(fp["processed_dir"] / "stage4_locked_test_bookkeeping_manifest.tsv", encoding="utf-8", newline="") as fh:
                m_by_sym = {r["primary_symbol"]: r["bookkeeping_status"] for r in csv.DictReader(fh, delimiter="\t")}
            self.assertEqual(m_by_sym["TSTERR"], "provider_no_data")
            self.assertEqual(m_by_sym["TSTOK"], "complete")

    def test_sealed_fetch_discards_generic_av_notice_and_stops_quota(self):
        from core.indexes import redact_url_secrets
        from stages.stage4_scale_up import run_scale_up_fetch

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            fp, _, g2_doc = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(tdir / "repo", include_batch1=True)
            em_path = fp["processed_dir"] / "locks" / "entity_master_v1.tsv"
            with open(em_path, encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            for idx, sym in ((1, "TSTNTC1"), (2, "TSTNTC2")):
                em_rows.append({
                    "entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym,
                    "all_symbols": sym, "side": "locked_test_company", "sampling_stratum_id": "S00_very_complete",
                })
            with open(em_path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(em_rows)
            with open(fp["processed_dir"] / "locks" / "stage4_nested_draw_order_test_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side", "stratum_draw_rank"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "TSTNTC1"), (2, "TSTNTC2")):
                    w.writerow({"entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company", "stratum_draw_rank": str(idx)})
            with open(fp["processed_dir"] / "locks" / "stage4_test_side_sample_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "TSTNTC1"), (2, "TSTNTC2")):
                    w.writerow({"test_sample_priority_rank": str(idx), "entity_id": f"SIM_LK_{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"})

            calls = []

            def _fake_generic_notice(url, output_path, **kwargs):
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                calls.append(Path(output_path).name)
                raw_txt = json.dumps({"Information": "Generic provider advisory without rate-limit keyword"})
                Path(output_path).write_text(raw_txt, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200,
                    "bytes": len(raw_txt),
                    "sha256": "7" * 64,
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "",
                }

            cfg = {
                "frozen": True,
                "decisions": g2_doc["decisions"],
                "locked_test_bookkeeping": True,
                "sources": ["alpha_vantage"],
                "adaptive_splits": True,
                "us_locked_test_limit": 24,
                "max_runtime_seconds": 300,
            }
            out = io.StringIO()
            err_out = io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=_fake_generic_notice), unittest.mock.patch(
                "stages.stage4_scale_up.time.sleep"
            ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err_out):
                rc = run_scale_up_fetch(fp, cfg, ["--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage", "--adaptive-splits"])
            self.assertEqual(rc, 1)
            out_txt = out.getvalue()
            err_txt = err_out.getvalue()
            self.assertIn("status\tfailed_av_server_quota_notice", out_txt)
            self.assertIn("av_companies_newly_fetched\t0", out_txt)
            self.assertIn("server quota notice", err_txt.lower())
            self.assertEqual(calls, ["TSTNTC1_monthly_adj.json"])

            err_rec_p = fp["run_records_dir"] / "scale-up-fetch_error_run_record.json"
            self.assertTrue(err_rec_p.is_file())
            err_rec_txt = err_rec_p.read_text(encoding="utf-8")
            err_rec = json.loads(err_rec_txt)
            self.assertEqual(err_rec["summary"]["exit_code"], 1)
            self.assertEqual(err_rec["summary"]["mode"], "locked_test_bookkeeping")
            self.assertEqual(err_rec["summary"]["failure_category"], "server_quota_notice")
            for forbidden in ("TSTNTC1", "TSTNTC2", "SIM_LK_1", "SIM_LK_2"):
                self.assertNotIn(forbidden, err_rec_txt)
                self.assertNotIn(forbidden, err_txt)
            hist_err = list((fp["run_records_dir"] / "history").glob("scale-up-fetch_error_run_record_*.json"))
            self.assertEqual(len(hist_err), 1)

            sealed_av_dir = fp["raw_dir"] / "stage4_locked_test_prices" / "av_us"
            self.assertEqual(list(sealed_av_dir.glob("*_monthly_adj.json")), [])
            self.assertEqual(list(sealed_av_dir.glob("*_splits.json")), [])

            with open(fp["download_index"], encoding="utf-8", newline="") as fh:
                dl_rows = [r for r in csv.DictReader(fh, delimiter="\t") if r.get("event_kind") == "stage4_locked_test_bookkeeping"]
            self.assertEqual(len(dl_rows), 1)
            self.assertIn("[QUOTA_NOTICE_DISCARDED]", dl_rows[0]["notes"])
            self.assertEqual(dl_rows[0]["bytes"], "0")
            self.assertEqual(dl_rows[0]["sha256"], "")
            self.assertEqual(dl_rows[0]["relative_path"], "")

            with open(fp["processed_dir"] / "stage4_locked_test_bookkeeping_manifest.tsv", encoding="utf-8", newline="") as fh:
                m_by_sym = {r["primary_symbol"]: r["bookkeeping_status"] for r in csv.DictReader(fh, delimiter="\t")}
            self.assertEqual(m_by_sym["TSTNTC1"], "pending")
            self.assertEqual(m_by_sym["TSTNTC2"], "pending")

    def test_inspect_source_quota_window_rolling_24h_server_cooldown_and_unlock_math(self):
        from core.indexes import append_download_index_row, format_quota_window_refusal_message, inspect_source_quota_window

        with tempfile.TemporaryDirectory() as tmp:
            idx = Path(tmp) / "Download index.tsv"
            for i in range(23):
                append_download_index_row(
                    idx,
                    {
                        "source_id": "alpha_vantage",
                        "redacted_url": f"https://www.alphavantage.co/query?function=SPLITS&symbol=P{i:02d}&apikey=REDACTED",
                        "requested_at": f"2026-12-15 12:10:{i + 1:02d} +0800",
                        "http_status": "200",
                        "bytes": "140",
                        "sha256": "a" * 64,
                        "relative_path": "",
                        "event_kind": "stage3_batch1_fetch",
                        "notes": "prior burst",
                    },
                )
            # Non-query terms fetch & deleted_ row MUST be excluded when url_substring="/query?"
            append_download_index_row(
                idx,
                {
                    "source_id": "alpha_vantage",
                    "redacted_url": "https://www.alphavantage.co/terms_of_service/",
                    "requested_at": "2026-12-16 08:00:00 +0800",
                    "http_status": "200",
                    "bytes": "500",
                    "sha256": "c" * 64,
                    "relative_path": "",
                    "event_kind": "terms_fetch",
                },
            )
            append_download_index_row(
                idx,
                {
                    "source_id": "alpha_vantage",
                    "redacted_url": "https://www.alphavantage.co/query?function=SPLITS&symbol=DEL&apikey=REDACTED",
                    "requested_at": "2026-12-16 08:05:00 +0800",
                    "http_status": "200",
                    "bytes": "50",
                    "sha256": "d" * 64,
                    "relative_path": "",
                    "event_kind": "deleted_redundant_raw",
                },
            )
            for i, (sz, note_txt) in enumerate(((18000, "ok1"), (96000, "ok2"), (0, "sealed [QUOTA_NOTICE_DISCARDED]"))):
                append_download_index_row(
                    idx,
                    {
                        "source_id": "alpha_vantage",
                        "redacted_url": f"https://www.alphavantage.co/query?function=SPLITS&symbol=T{i:02d}&apikey=REDACTED",
                        "requested_at": f"2026-12-16 09:04:{36 + i * 2:02d} +0800",
                        "http_status": "200",
                        "bytes": str(sz),
                        "sha256": "b" * 64 if sz > 0 else "",
                        "relative_path": "",
                        "event_kind": "stage4_locked_test_bookkeeping",
                        "notes": note_txt,
                    },
                )

            q_blk = inspect_source_quota_window(
                idx,
                "alpha_vantage",
                safe_cap=24,
                window_hours=24.0,
                safety_buffer_seconds=30,
                url_substring="/query?",
                now_utc=datetime.datetime(2026, 12, 16, 2, 0, 0, tzinfo=datetime.timezone.utc),
            )
            self.assertEqual(q_blk["utc_day_total_count"], 3)
            self.assertEqual(q_blk["utc_day_accepted_count"], 2)
            self.assertEqual(q_blk["rolling_24h_total_count"], 26)
            self.assertEqual(q_blk["rolling_24h_accepted_count"], 25)
            self.assertEqual(q_blk["rolling_24h_quota_notices"], 1)
            self.assertTrue(q_blk["server_quota_cooldown_active"])
            self.assertEqual(q_blk["calls_expired_since_last_notice"], 0)
            self.assertEqual(q_blk["effective_remaining"], 0)
            self.assertEqual(q_blk["window_status"], "blocked_rolling_24h")
            self.assertEqual(q_blk["next_1_call_unlock_utc"], "2026-12-16T04:10:33Z")
            self.assertEqual(q_blk["next_2_calls_unlock_utc"], "2026-12-16T04:10:34Z")
            self.assertEqual(q_blk["prior_utc_burst_unlock_utc"], "2026-12-16T04:10:53Z")
            self.assertEqual(q_blk["remaining_after_prior_burst"], 21)
            self.assertEqual(q_blk["full_window_unlock_utc"], "2026-12-17T01:05:10Z")
            msg = format_quota_window_refusal_message(q_blk, needed_calls=2, context="sim")
            self.assertIn("0 HTTP calls sent", msg)
            self.assertIn("2026-12-16T04:10:34Z", msg)

            q_rdy = inspect_source_quota_window(
                idx,
                "alpha_vantage",
                safe_cap=24,
                window_hours=24.0,
                safety_buffer_seconds=30,
                url_substring="/query?",
                now_utc=datetime.datetime(2026, 12, 16, 4, 11, 30, tzinfo=datetime.timezone.utc),
            )
            self.assertEqual(q_rdy["calls_expired_since_last_notice"], 23)
            self.assertFalse(q_rdy["server_quota_cooldown_active"])
            self.assertEqual(q_rdy["rolling_24h_total_count"], 3)
            self.assertEqual(q_rdy["effective_remaining"], 21)
            self.assertEqual(q_rdy["window_status"], "ready")
            self.assertEqual(q_rdy["next_2_calls_unlock_utc"], "")

            # External-key exhaustion: <24 logged local calls on same UTC day, notice triggers server cooldown
            idx_cd = Path(tmp) / "Download_index_cd.tsv"
            for i, (sz, n_tag) in enumerate(((100, "ok"), (0, "[QUOTA_NOTICE_DISCARDED]"))):
                append_download_index_row(
                    idx_cd,
                    {
                        "source_id": "alpha_vantage",
                        "redacted_url": f"https://www.alphavantage.co/query?function=SPLITS&symbol=E{i}&apikey=REDACTED",
                        "requested_at": f"2026-12-16 09:00:0{i} +0800",
                        "http_status": "200",
                        "bytes": str(sz),
                        "sha256": "e" * 64 if sz > 0 else "",
                        "relative_path": "",
                        "event_kind": "stage4_locked_test_bookkeeping",
                        "notes": n_tag,
                    },
                )
            q_cd = inspect_source_quota_window(
                idx_cd,
                "alpha_vantage",
                url_substring="/query?",
                now_utc=datetime.datetime(2026, 12, 16, 2, 0, 0, tzinfo=datetime.timezone.utc),
            )
            self.assertTrue(q_cd["server_quota_cooldown_active"])
            self.assertEqual(q_cd["effective_remaining"], 0)
            self.assertEqual(q_cd["window_status"], "blocked_server_quota_notice")
            self.assertEqual(q_cd["next_1_call_unlock_utc"], "2026-12-17T01:00:30Z")

    def test_av_preflight_zero_http_failure_and_error_records_all_5_stages(self):
        from core.indexes import append_download_index_row
        from run_data_pipeline import main as pipeline_main

        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp) / "repo"
            fp, _, g2_doc = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(troot, include_batch1=True)

            # Add sealed US locked-test entity in entity_master and stage4_test_side_sample_v1
            em_path = fp["processed_dir"] / "locks" / "entity_master_v1.tsv"
            with open(em_path, encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            em_rows.append({
                "entity_id": "SIM_LK_AV1",
                "jurisdiction_exchange": "US",
                "primary_symbol": "LKTST1",
                "all_symbols": "LKTST1",
                "side": "locked_test_company",
                "sampling_stratum_id": "S00_very_complete",
            })
            with open(em_path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(em_rows)
            with open(fp["processed_dir"] / "locks" / "stage4_nested_draw_order_test_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side", "stratum_draw_rank"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow({"entity_id": "SIM_LK_AV1", "jurisdiction_exchange": "US", "primary_symbol": "LKTST1", "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company", "stratum_draw_rank": "1"})
            with open(fp["processed_dir"] / "locks" / "stage4_test_side_sample_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow({"test_sample_priority_rank": "1", "entity_id": "SIM_LK_AV1", "jurisdiction_exchange": "US", "primary_symbol": "LKTST1", "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"})

            # Pre-populate 24 AV /query? rows 3 hours before current UTC time (active inside 24h rolling window)
            now_utc = datetime.datetime.now(datetime.timezone.utc)
            base_ts = now_utc - datetime.timedelta(hours=3)
            for i in range(24):
                ts_str = (base_ts + datetime.timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S +0000")
                append_download_index_row(
                    fp["download_index"],
                    {
                        "source_id": "alpha_vantage",
                        "redacted_url": f"https://www.alphavantage.co/query?function=SPLITS&symbol=SIMB{i:02d}&apikey=REDACTED",
                        "requested_at": ts_str,
                        "http_status": "200",
                        "bytes": "100",
                        "sha256": "a" * 64,
                        "relative_path": "",
                        "event_kind": "stage3_batch1_fetch",
                        "notes": "sim rolling 24h burn",
                    },
                )

            # Create non-AV Stage 1 files on disk so census-frame retains them and stops ONLY at unretained av_listing_active
            from stages.stage1 import STAGE1_FETCH_SPECS
            for spec in STAGE1_FETCH_SPECS:
                if spec["source_id"] != "alpha_vantage":
                    p = fp["raw_dir"] / spec["rel_subpath"]
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text("{}", encoding="utf-8")

            s01_cfg = Path(tmp) / "s01_cfg.json"
            s01_cfg.write_text(
                json.dumps({
                    "pre_stage0_decisions": {
                        "PRE-1": "both",
                        "PRE-3_alpha_vantage_non_commercial_confirmed": True,
                    },
                }),
                encoding="utf-8",
            )
            g1_cfg = fp["pipeline_dir"] / "gate1_parameters_v3.json"
            g2_cfg = fp["pipeline_dir"] / "gate2_parameters_v1.json"

            http_spy = unittest.mock.MagicMock(side_effect=AssertionError("HTTP MUST NOT be called when AV quota window is blocked!"))
            with unittest.mock.patch("stages.stage0.fetch_url_bounded", http_spy), unittest.mock.patch(
                "stages.stage1.fetch_url_bounded", http_spy
            ), unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", http_spy), unittest.mock.patch(
                "stages.stage4_scale_up.fetch_url_bounded", http_spy
            ), unittest.mock.patch("stages.stage4_scale_up.STAGE4_OPEN_MACRO_SPECS", ()), unittest.mock.patch(
                "stages.stage4_scale_up.MI_INDEX_START_MONTH", "2026-12"
            ), unittest.mock.patch("stages.stage4_scale_up.BWIBBU_START_MONTH", "2026-12"):
                # Verify --dry-run succeeds cleanly (0, requests_sent=0, av_ready_for_live_fetch=no, 0 error records)
                dry_out = io.StringIO()
                with contextlib.redirect_stdout(dry_out):
                    rc_dry = pipeline_main(
                        ["--config", str(g2_cfg), "--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage", "--adaptive-splits", "--dry-run"],
                        repo_root=troot,
                    )
                self.assertEqual(rc_dry, 0)
                self.assertIn("requests_sent\t0", dry_out.getvalue())
                self.assertIn("av_ready_for_live_fetch\tno", dry_out.getvalue())
                self.assertEqual(list(fp["run_records_dir"].glob("*_error_run_record.json")), [])

                cases = (
                    ("test-endpoints", ["--config", str(s01_cfg), "--segments", "test-endpoints", "--sources", "alpha_vantage"], None),
                    ("census-frame", ["--config", str(s01_cfg), "--segments", "census-frame"], None),
                    ("fetch-batch-1", ["--config", str(g1_cfg), "--segments", "fetch-batch-1", "--sources", "alpha_vantage"], None),
                    ("scale-up-fetch", ["--config", str(g2_cfg), "--segments", "scale-up-fetch", "--wave1-only", "--us-exploration-stratum", "S17_sim", "--sources", "alpha_vantage"], "open_train_scale_up"),
                    ("scale-up-fetch", ["--config", str(g2_cfg), "--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage", "--adaptive-splits"], "locked_test_bookkeeping"),
                )
                for idx_c, (seg_name, cli_args, expected_mode) in enumerate(cases):
                    for old_err in fp["run_records_dir"].glob("*_error_run_record.json"):
                        old_err.unlink()
                    hist_dir = fp["run_records_dir"] / "history"
                    if hist_dir.is_dir():
                        for old_h in hist_dir.glob("*_error_run_record_*.json"):
                            old_h.unlink()

                    o_buf, e_buf = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(o_buf), contextlib.redirect_stderr(e_buf):
                        rc = pipeline_main(cli_args, repo_root=troot)
                    self.assertEqual(rc, 2, msg=f"{seg_name} ({idx_c}) stdout={o_buf.getvalue()} stderr={e_buf.getvalue()}")
                    self.assertIn("0 HTTP calls sent", e_buf.getvalue())
                    err_files = list(fp["run_records_dir"].glob("*_error_run_record.json"))
                    self.assertEqual([p.name for p in err_files], [f"{seg_name}_error_run_record.json"])
                    err_txt = err_files[0].read_text(encoding="utf-8")
                    err_doc = json.loads(err_txt)
                    self.assertEqual(err_doc["summary"]["exit_code"], 2)
                    self.assertEqual(err_doc["summary"]["failure_category"], "pre_flight_quota_window_blocked")
                    self.assertEqual(err_doc["summary"]["av_quota_window"]["effective_remaining"], 0)
                    if expected_mode is not None:
                        self.assertEqual(err_doc["summary"]["mode"], expected_mode)
                    self.assertNotIn("LKTST1", err_txt)
                    self.assertNotIn("SIM_LK_AV1", err_txt)
                    self.assertNotIn("LKTST1", e_buf.getvalue())
                    # Verify main() did not duplicate history archive
                    self.assertEqual(len(list(hist_dir.glob(f"{seg_name}_error_run_record_*.json"))), 1)
            self.assertEqual(http_spy.call_count, 0)

    def test_av_midrun_server_notice_and_http_error_fail_fast_with_records(self):
        from core.indexes import redact_url_secrets
        from run_data_pipeline import main as pipeline_main

        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp) / "repo"
            fp, _, _ = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(troot, include_batch1=True)
            em_path = fp["processed_dir"] / "locks" / "entity_master_v1.tsv"
            with open(em_path, encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            for idx, sym in ((1, "LKER1"), (2, "LKER2")):
                em_rows.append({
                    "entity_id": f"SIM_LK_E{idx}",
                    "jurisdiction_exchange": "US",
                    "primary_symbol": sym,
                    "all_symbols": sym,
                    "side": "locked_test_company",
                    "sampling_stratum_id": "S00_very_complete",
                })
            with open(em_path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(em_rows)
            with open(fp["processed_dir"] / "locks" / "stage4_nested_draw_order_test_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side", "stratum_draw_rank"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "LKER1"), (2, "LKER2")):
                    w.writerow({"entity_id": f"SIM_LK_E{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company", "stratum_draw_rank": str(idx)})
            with open(fp["processed_dir"] / "locks" / "stage4_test_side_sample_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                for idx, sym in ((1, "LKER1"), (2, "LKER2")):
                    w.writerow({"test_sample_priority_rank": str(idx), "entity_id": f"SIM_LK_E{idx}", "jurisdiction_exchange": "US", "primary_symbol": sym, "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"})

            # 1) Stage 0 test-endpoints mid-run server notice short-circuits remaining 2 AV probes after 1st failure
            s0_cfg = Path(tmp) / "s0_cfg.json"
            s0_cfg.write_text(
                json.dumps({
                    "pre_stage0_decisions": {
                        "PRE-1": "both",
                        "PRE-3_alpha_vantage_non_commercial_confirmed": True,
                    },
                }),
                encoding="utf-8",
            )
            s0_calls = []

            def _fake_s0_notice(url, output_path, **kwargs):
                s0_calls.append(url)
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                raw = json.dumps({"Information": "Standard API rate limit is 25 requests per day."})
                Path(output_path).write_text(raw, encoding="utf-8")
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 200,
                    "bytes": len(raw),
                    "sha256": "1" * 64,
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "",
                }

            o0, e0 = io.StringIO(), io.StringIO()
            with unittest.mock.patch("stages.stage0.fetch_url_bounded", side_effect=_fake_s0_notice), unittest.mock.patch(
                "stages.stage0.time.sleep"
            ), contextlib.redirect_stdout(o0), contextlib.redirect_stderr(e0):
                rc0 = pipeline_main(["--config", str(s0_cfg), "--segments", "test-endpoints", "--sources", "alpha_vantage"], repo_root=troot)
            self.assertEqual(rc0, 1)
            self.assertEqual(len(s0_calls), 1)
            self.assertEqual(len(list((fp["run_records_dir"] / "history").glob("test-endpoints_error_run_record_*.json"))), 1)
            err0 = json.loads((fp["run_records_dir"] / "test-endpoints_error_run_record.json").read_text(encoding="utf-8"))
            self.assertEqual(err0["summary"]["failure_category"], "server_quota_notice")

            # 2) Sealed scale-up-fetch HTTP 503 fails fast after 1 call with error record and zero symbol leak
            # Reset Download index so Step 1's server quota notice cooldown does not pre-flight-block Step 2
            fp["download_index"].write_text(
                "source_id\tredacted_url\trequested_at\thttp_status\tbytes\tsha256\trelative_path\tevent_kind\treplaces_sha256\tnotes\n",
                encoding="utf-8",
            )
            http503_calls = []

            def _fake_503(url, output_path, **kwargs):
                http503_calls.append(Path(output_path).name)
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 503,
                    "bytes": 0,
                    "sha256": "",
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "HTTP 503",
                }

            g2_cfg = fp["pipeline_dir"] / "gate2_parameters_v1.json"
            o2, e2 = io.StringIO(), io.StringIO()
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=_fake_503), unittest.mock.patch(
                "stages.stage4_scale_up.time.sleep"
            ), contextlib.redirect_stdout(o2), contextlib.redirect_stderr(e2):
                rc2 = pipeline_main(
                    ["--config", str(g2_cfg), "--segments", "scale-up-fetch", "--locked-test-bookkeeping", "--sources", "alpha_vantage", "--adaptive-splits"],
                    repo_root=troot,
                )
            self.assertEqual(rc2, 1)
            self.assertEqual(http503_calls, ["LKER1_monthly_adj.json"])
            err2_p = fp["run_records_dir"] / "scale-up-fetch_error_run_record.json"
            self.assertTrue(err2_p.is_file())
            err2_txt = err2_p.read_text(encoding="utf-8")
            err2_doc = json.loads(err2_txt)
            self.assertEqual(err2_doc["summary"]["exit_code"], 1)
            self.assertEqual(err2_doc["summary"]["failure_category"], "server_http_error")
            self.assertEqual(err2_doc["summary"]["mode"], "locked_test_bookkeeping")
            self.assertNotIn("LKER1", err2_txt)
            self.assertNotIn("LKER2", err2_txt)
            self.assertNotIn("LKER1", e2.getvalue())
            self.assertEqual(len(list((fp["run_records_dir"] / "history").glob("scale-up-fetch_error_run_record_*.json"))), 1)

            # 3) fetch-batch-1 mid-run HTTP 503 stops after 1 call with error record and zero wasted follow-ups
            fp["download_index"].write_text(
                "source_id\tredacted_url\trequested_at\thttp_status\tbytes\tsha256\trelative_path\tevent_kind\treplaces_sha256\tnotes\n",
                encoding="utf-8",
            )
            b1_calls = []

            def _fake_b1_503(url, output_path, **kwargs):
                b1_calls.append(Path(output_path).name)
                return {
                    "redacted_url": redact_url_secrets(url),
                    "final_redacted_url": redact_url_secrets(url),
                    "http_status": 503,
                    "bytes": 0,
                    "sha256": "",
                    "truncated": False,
                    "allowance_exhausted": "",
                    "host_refusal": "",
                    "error": "HTTP 503",
                }

            g1_cfg = fp["pipeline_dir"] / "gate1_parameters_v3.json"
            o1, e1 = io.StringIO(), io.StringIO()
            with unittest.mock.patch("stages.stage3_lock_and_fetch.fetch_url_bounded", side_effect=_fake_b1_503), unittest.mock.patch(
                "stages.stage3_lock_and_fetch.time.sleep"
            ), contextlib.redirect_stdout(o1), contextlib.redirect_stderr(e1):
                rc1 = pipeline_main(
                    ["--config", str(g1_cfg), "--segments", "fetch-batch-1", "--sources", "alpha_vantage"],
                    repo_root=troot,
                )
            self.assertEqual(rc1, 1)
            self.assertEqual(len(b1_calls), 1)
            err1_doc = json.loads((fp["run_records_dir"] / "fetch-batch-1_error_run_record.json").read_text(encoding="utf-8"))
            self.assertEqual(err1_doc["summary"]["exit_code"], 1)
            self.assertEqual(err1_doc["summary"]["failure_category"], "server_http_error")
            self.assertEqual(len(list((fp["run_records_dir"] / "history").glob("fetch-batch-1_error_run_record_*.json"))), 1)

    def test_multiquadrant_guardrailed_targeting_value_free_and_pareto(self):
        from core.calibration_diagnostics import assert_no_private_identifiers
        from core.precollection_and_ablation_diagnostics import (
            _compute_pareto_skyline,
            _pareto_dominates,
            evaluate_multiquadrant_guardrailed_targeting,
        )

        s08_sid = "S08_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=active|sec_size_class=non_accelerated"
        s09_sid = "S09_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=delisted"
        s20_sid = "S20_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=active|listing_era=pre_2000"
        s05_sid = "S05_rest|exchange_group=TW|active_or_delisted=delisted"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = root / "processed"
            locks = proc / "locks"
            aligned = proc / "aligned_base"
            locks.mkdir(parents=True)
            aligned.mkdir(parents=True)

            # Strictly SIMULATED entity_master + nested_draw_order (incl. 1 pre-2004 S05 exclusion for Option 3a)
            em_rows = [
                {
                    "entity_id": "SIM_US_001", "jurisdiction_exchange": "US", "primary_symbol": "SIMU1",
                    "sampling_stratum_id": "S00_very_complete", "side": "train_company",
                    "ipo_date": "2010-01-01", "delisting_date": "", "active_or_delisted": "active",
                    "sec_cik": "", "sic": "7370",
                },
                {
                    "entity_id": "SIM_TW_001", "jurisdiction_exchange": "TW", "primary_symbol": "9901",
                    "sampling_stratum_id": s05_sid, "side": "train_company",
                    "ipo_date": "2004-02-01", "delisting_date": "2015-06-01", "active_or_delisted": "delisted",
                    "sec_cik": "", "sic": "2330",
                },
                {
                    "entity_id": "SIM_TW_PRE04", "jurisdiction_exchange": "TW", "primary_symbol": "9900",
                    "sampling_stratum_id": s05_sid, "side": "train_company",
                    "ipo_date": "2000-01-01", "delisting_date": "2003-06-01", "active_or_delisted": "delisted",
                    "sec_cik": "", "sic": "2330",
                },
            ]
            # Add unfetched US draw candidates across S00, S08, S09, S20
            nested_rows = []
            for idx in range(1, 7):
                eid = f"SIM_US_S00_{idx:02d}"
                r = {
                    "entity_id": eid, "jurisdiction_exchange": "US", "primary_symbol": f"USV{idx}",
                    "sampling_stratum_id": "S00_very_complete", "side": "train_company",
                    "ipo_date": "2005-01-01", "delisting_date": "", "active_or_delisted": "active",
                    "sec_cik": "", "sic": str(1000 + idx * 100), "stratum_draw_rank": str(idx),
                }
                em_rows.append(r)
                nested_rows.append(dict(r))
            for idx in range(1, 5):
                for sid, pref, act, iy, dy in (
                    (s08_sid, "US8", "active", "2020-01-01", ""),
                    (s09_sid, "US9", "delisted", "2010-01-01", "2024-03-01"),
                    (s20_sid, "US2", "active", "1998-01-01", ""),
                ):
                    eid = f"SIM_US_{pref}_{idx:02d}"
                    r = {
                        "entity_id": eid, "jurisdiction_exchange": "US", "primary_symbol": f"{pref}{idx}",
                        "sampling_stratum_id": sid, "side": "train_company",
                        "ipo_date": iy, "delisting_date": dy, "active_or_delisted": act,
                        "sec_cik": "", "sic": str(3000 + idx * 100), "stratum_draw_rank": str(idx),
                    }
                    em_rows.append(r)
                    nested_rows.append(dict(r))

            em_cols = list(em_rows[0].keys())
            with open(locks / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=em_cols, delimiter="\t", extrasaction="ignore")
                w.writeheader()
                w.writerows(em_rows)
            nt_cols = list(nested_rows[0].keys())
            with open(proc / "stage3_nested_draw_order_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=nt_cols, delimiter="\t")
                w.writeheader()
                w.writerows(nested_rows)

            # Value-free aligned_tier2_train.tsv (NO y_high/y_low/m_direction/w_gap columns exist on disk!)
            t2_cols = ("entity_id", "side", "jurisdiction_exchange", "home_economy_iso2", "sampling_stratum_id", "buy_month", "sell_month", "horizon_months", "target_status")
            # Option 3a pools: S00=7, S05=1 (pre-2004 excluded!), S08=4, S09=4, S20=4
            t2_rows = [
                # Q1_18: SIM_US_001 (S00 n=1 -> w=7) + SIM_TW_001 (S05 n=1 -> w=1), both h=1 & h=60
                {"entity_id": "SIM_US_001", "side": "train_company", "jurisdiction_exchange": "US", "home_economy_iso2": "US", "sampling_stratum_id": "S00_very_complete", "buy_month": "2018-11", "sell_month": "2018-12", "horizon_months": "1", "target_status": "observed_full_month"},
                {"entity_id": "SIM_TW_001", "side": "train_company", "jurisdiction_exchange": "TW", "home_economy_iso2": "TW", "sampling_stratum_id": s05_sid, "buy_month": "2018-11", "sell_month": "2018-12", "horizon_months": "1", "target_status": "observed_full_month"},
                {"entity_id": "SIM_US_001", "side": "train_company", "jurisdiction_exchange": "US", "home_economy_iso2": "US", "sampling_stratum_id": "S00_very_complete", "buy_month": "2013-12", "sell_month": "2018-12", "horizon_months": "60", "target_status": "observed_full_month"},
                # Q3_18: SIM_US_001 only (h=1)
                {"entity_id": "SIM_US_001", "side": "train_company", "jurisdiction_exchange": "US", "home_economy_iso2": "US", "sampling_stratum_id": "S00_very_complete", "buy_month": "2019-01", "sell_month": "2019-02", "horizon_months": "1", "target_status": "observed_full_month"},
                # Q1_22: SIM_US_001 (h=1)
                {"entity_id": "SIM_US_001", "side": "train_company", "jurisdiction_exchange": "US", "home_economy_iso2": "US", "sampling_stratum_id": "S00_very_complete", "buy_month": "2022-11", "sell_month": "2022-12", "horizon_months": "1", "target_status": "observed_full_month"},
                # Q3_22: SIM_US_001 only (h=1; h=60 strictly 0)
                {"entity_id": "SIM_US_001", "side": "train_company", "jurisdiction_exchange": "US", "home_economy_iso2": "US", "sampling_stratum_id": "S00_very_complete", "buy_month": "2023-01", "sell_month": "2023-02", "horizon_months": "1", "target_status": "observed_full_month"},
            ]
            with open(aligned / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=t2_cols, delimiter="\t")
                w.writeheader()
                w.writerows(t2_rows)

            res = evaluate_multiquadrant_guardrailed_targeting(root, em_rows, nested_rows, {"SIMU1"})
            self.assertTrue(assert_no_private_identifiers(res))

            b_q1 = res["baseline_open_train_quadrants"]["Q1_18"]
            # S00 N=7,n=1 (w=7) and S05 N=1,n=1 (w=1; pre-2004 excluded) -> n_eff = (7+1)^2 / (49+1) = 64/50 = 1.28, max_w = 7.0
            self.assertAlmostEqual(b_q1["h1_n_eff_kish"], 1.28, places=6)
            self.assertAlmostEqual(b_q1["h1_max_w"], 7.0, places=6)
            self.assertEqual(b_q1["by_horizon"]["h60"]["n_total"], 1)
            self.assertEqual(res["baseline_open_train_quadrants"]["Q3_22"]["by_horizon"]["h60"]["n_total"], 0)
            self.assertEqual(res["baseline_open_train_quadrants"]["Q3_18"]["h1_n_companies"], 1)
            # Q1_22 (<= 2022-12) nests Q1_18 (SIM_TW_001) + SIM_US_001 -> 2 companies
            self.assertEqual(res["baseline_open_train_quadrants"]["Q1_22"]["h1_n_companies"], 2)

            pareto = res["exhaustive_all_us_non_vc_pareto_summary"]
            self.assertEqual(pareto["n_non_vc_strata_searched"], 3)
            self.assertEqual(pareto["n_evaluated"], 15)  # combinations_with_replacement(3 strata, 4 slots) = C(6,4) = 15
            self.assertGreaterEqual(pareto["n_core6_pareto_nondominated"], 1)
            self.assertGreaterEqual(pareto["n_full10_pareto_nondominated"], pareto["n_core6_pareto_nondominated"])
            self.assertTrue(pareto["alt_u_summary"]["present"])
            self.assertIn("exp_months_sec_era_2009plus", res["named_option_a1_candidates_4q"]["ALT_U"])
            self.assertIn("is_core6_pareto_nondominated", res["named_option_a1_candidates_4q"]["ALT_U"])
            self.assertIn("is_full10_pareto_nondominated", res["named_option_a1_candidates_4q"]["ALT_U"])
            self.assertEqual(
                pareto["alt_u_summary"]["is_core6_pareto_nondominated"],
                pareto["alt_u_summary"]["dominated_by_count_core6"] == 0,
            )

            # Deterministic Pareto check + skyline parity against brute-force _pareto_dominates (including near-1e-12 edge)
            keys = ("a", "b")
            self.assertTrue(_pareto_dominates({"a": 2.0, "b": 1.0}, {"a": 1.0, "b": 1.0}, keys))
            self.assertFalse(_pareto_dominates({"a": 2.0, "b": 0.5}, {"a": 1.0, "b": 1.0}, keys))
            synth = [
                {"label": "P1", "a": 2.0 + 5e-13, "b": 1.0},
                {"label": "P2", "a": 2.0, "b": 3.0},  # dominates P1 even though sorted after P1 by a
                {"label": "P3", "a": 1.5, "b": 4.0},
                {"label": "P4", "a": 1.0, "b": 2.0},  # dominated by P2
            ]
            brute_front = {
                x["label"]
                for x in synth
                if not any(y["label"] != x["label"] and _pareto_dominates(y, x, keys) for y in synth)
            }
            self.assertEqual(_compute_pareto_skyline(synth, keys), brute_front)
            self.assertEqual(brute_front, {"P2", "P3"})

            # Fail-closed LockViolationError if any locked_test_company row is injected into aligned_tier2_train.tsv
            with open(aligned / "aligned_tier2_train.tsv", "a", encoding="utf-8", newline="") as fh:
                csv.DictWriter(fh, fieldnames=t2_cols, delimiter="\t").writerow({
                    "entity_id": "SIM_LT_999", "side": "locked_test_company", "jurisdiction_exchange": "US",
                    "home_economy_iso2": "US", "sampling_stratum_id": "S00_very_complete",
                    "buy_month": "2018-11", "sell_month": "2018-12", "horizon_months": "1", "target_status": "observed_full_month",
                })
            with self.assertRaises(LockViolationError):
                evaluate_multiquadrant_guardrailed_targeting(root, em_rows, nested_rows, {"SIMU1"})


class TestParserAndSecAlignmentHardening(unittest.TestCase):
    """SIMULATED and MADE-UP regression tests for CODE-ALIGN-DEI-SHADOW, wrong-parsing hardening, and schema parity."""

    @staticmethod
    def _build_minimal_biff8_xls(sheet_name, cells):
        """Constructs a minimal single-sheet BIFF8 OLE2 `.xls` byte buffer strictly for isolated unit tests. Pure function."""
        import struct

        sst = []
        sst_idx = {}
        for _, _, v in cells:
            if isinstance(v, str) and v not in sst_idx:
                sst_idx[v] = len(sst)
                sst.append(v)

        def _rec(rid, payload):
            return struct.pack("<HH", rid, len(payload)) + payload

        sst_payload = bytearray(struct.pack("<II", len(sst), len(sst)))
        for s in sst:
            bs = s.encode("latin-1")
            sst_payload.extend(struct.pack("<HB", len(bs), 0) + bs)

        sheet_recs = bytearray()
        for r, c, v in cells:
            if isinstance(v, str):
                sheet_recs.extend(_rec(0x00FD, struct.pack("<HHHI", r, c, 0, sst_idx[v])))
            else:
                sheet_recs.extend(_rec(0x0203, struct.pack("<HHH", r, c, 0) + struct.pack("<d", float(v))))
        sheet_recs.extend(_rec(0x000A, b""))

        name_b = sheet_name.encode("latin-1")
        sst_rec = _rec(0x00FC, bytes(sst_payload))
        eof_rec = _rec(0x000A, b"")
        # Dummy boundsheet to measure exact size first, then patch offset
        dummy_bs = _rec(0x0085, struct.pack("<IHBB", 0, 0, len(name_b), 0) + name_b)
        sheet_off = len(sst_rec) + len(dummy_bs) + len(eof_rec)
        bs_rec = _rec(0x0085, struct.pack("<IHBB", sheet_off, 0, len(name_b), 0) + name_b)
        wb_bytes = sst_rec + bs_rec + eof_rec + bytes(sheet_recs)

        sec_size = 512
        n_wb_secs = max(1, (len(wb_bytes) + sec_size - 1) // sec_size)
        wb_padded = wb_bytes + b"\x00" * (n_wb_secs * sec_size - len(wb_bytes))

        # Sector 0 = FAT, Sector 1 = Directory, Sectors 2..(2+n_wb_secs-1) = Workbook
        hdr = bytearray(sec_size)
        hdr[:8] = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
        struct.pack_into("<HHHH", hdr, 24, 0x003E, 0x0003, 0xFFFE, 9)
        struct.pack_into("<I", hdr, 44, 1)  # 1 FAT sector
        struct.pack_into("<I", hdr, 48, 1)  # first dir sector = 1
        struct.pack_into("<I", hdr, 60, 0xFFFFFFFE)
        struct.pack_into("<I", hdr, 64, 0xFFFFFFFE)
        struct.pack_into("<I", hdr, 68, 0xFFFFFFFE)
        struct.pack_into("<I", hdr, 72, 0)
        difat = [0] + [0xFFFFFFFF] * 108
        struct.pack_into("<109I", hdr, 76, *difat)

        fat = bytearray([0xFF] * sec_size)
        fat_ints = [0xFFFFFFFF] * (sec_size // 4)
        fat_ints[0] = 0xFFFFFFFD
        fat_ints[1] = 0xFFFFFFFE
        for i in range(n_wb_secs):
            sec_id = 2 + i
            fat_ints[sec_id] = (sec_id + 1) if (i + 1 < n_wb_secs) else 0xFFFFFFFE
        struct.pack_into(f"<{len(fat_ints)}I", fat, 0, *fat_ints)

        dir_sec = bytearray(sec_size)
        # Root Entry (entry 0) + Workbook stream (entry 1)
        root_nm = "Root Entry".encode("utf-16-le") + b"\x00\x00"
        dir_sec[:len(root_nm)] = root_nm
        struct.pack_into("<HBB", dir_sec, 64, len(root_nm), 5, 1)
        struct.pack_into("<I", dir_sec, 76, 1)  # child = entry 1
        struct.pack_into("<I", dir_sec, 116, 0xFFFFFFFE)

        wb_nm = "Workbook".encode("utf-16-le") + b"\x00\x00"
        dir_sec[128 : 128 + len(wb_nm)] = wb_nm
        struct.pack_into("<HBB", dir_sec, 128 + 64, len(wb_nm), 2, 1)
        struct.pack_into("<IIII", dir_sec, 128 + 68, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, 0)
        struct.pack_into("<II", dir_sec, 128 + 116, 2, len(wb_bytes))

        return bytes(hdr) + bytes(fat) + bytes(dir_sec) + wb_padded

    def test_code_align_dei_shadow_and_duration_enforcement_simulated(self):
        # SIMULATED multi-year companyfacts with:
        # 1) FY2020 & FY2021 10-K (incl. later comparative filed_date that must NOT overwrite earliest 2021-02-15)
        # 2) Rejected 90d 10-K quarterly footnote EPS/NI obs (even when placed before 12m!)
        # 3) 10-K cover-page DEI shares (02-15) & DEI public float (06-30) + 10-Q cover-page DEI shares (05-05, 08-05, 11-05)
        # 4) 10-Q with YTD placed BEFORE 3m in obs_list, YTD-only OCF/CapEx, and 10-year repurchased_shares footnote
        # 5) Comparative FYE BS-only 10-Q row + a DEF-21 1000x scale-anomaly cover-page row
        cf_doc = {
            "facts": {
                "dei": {
                    "EntityCommonStockSharesOutstanding": {
                        "units": {
                            "shares": [
                                {"form": "10-Q", "end": "2020-11-05", "filed": "2020-11-10", "fy": 2020, "fp": "Q3", "val": 99.0},
                                {"form": "10-K", "end": "2021-02-15", "filed": "2021-02-20", "fy": 2020, "fp": "FY", "val": 100.0},
                                {"form": "10-Q", "end": "2021-05-05", "filed": "2021-05-10", "fy": 2021, "fp": "Q1", "val": 102.0},
                                {"form": "10-Q", "end": "2021-08-05", "filed": "2021-08-10", "fy": 2021, "fp": "Q2", "val": 104.0},
                                {"form": "10-Q", "end": "2021-11-05", "filed": "2021-11-10", "fy": 2021, "fp": "Q3", "val": 105.0},
                                {"form": "10-K", "end": "2022-02-15", "filed": "2022-02-20", "fy": 2021, "fp": "FY", "val": 106.0},
                                {"form": "10-Q", "end": "2022-05-05", "filed": "2022-05-10", "fy": 2022, "fp": "Q1", "val": 108.0},
                                # DEF-21 1000x unit error on cover-page share count in 2022-08
                                {"form": "10-Q", "end": "2022-08-05", "filed": "2022-08-10", "fy": 2022, "fp": "Q2", "val": 108_000.0},
                                {"form": "10-Q", "end": "2022-11-05", "filed": "2022-11-10", "fy": 2022, "fp": "Q3", "val": 110.0},
                            ]
                        }
                    },
                    "EntityPublicFloat": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "end": "2020-06-30", "filed": "2021-02-20", "fy": 2020, "fp": "FY", "val": 800.0},
                                {"form": "10-K", "end": "2021-06-30", "filed": "2022-02-20", "fy": 2021, "fp": "FY", "val": 900.0},
                                {"form": "10-K", "end": "2022-06-30", "filed": "2023-02-20", "fy": 2022, "fp": "FY", "val": 1100.0},
                            ]
                        }
                    },
                },
                "us-gaap": {
                    "Assets": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 1000.0},
                                {"form": "10-K", "end": "2020-12-31", "filed": "2022-02-20", "fy": 2021, "fp": "FY", "val": 1000.0},
                                {"form": "10-Q", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 1100.0},
                                {"form": "10-K", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 1200.0},
                                # Comparative FYE balance-sheet row inside a 10-Q (must not beat 10-K in tier1_covering!)
                                {"form": "10-Q", "end": "2021-12-31", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 1200.0},
                                {"form": "10-Q", "end": "2022-03-31", "filed": "2022-05-01", "fy": 2022, "fp": "Q1", "val": 1250.0},
                                {"form": "10-Q", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 1300.0},
                                {"form": "10-Q", "end": "2022-09-30", "filed": "2022-11-01", "fy": 2022, "fp": "Q3", "val": 1350.0},
                            ]
                        }
                    },
                    "StockholdersEquity": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 500.0},
                                {"form": "10-Q", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 550.0},
                                {"form": "10-K", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 600.0},
                                {"form": "10-Q", "end": "2021-12-31", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 600.0},
                                {"form": "10-Q", "end": "2022-03-31", "filed": "2022-05-01", "fy": 2022, "fp": "Q1", "val": 620.0},
                                {"form": "10-Q", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 640.0},
                                {"form": "10-Q", "end": "2022-09-30", "filed": "2022-11-01", "fy": 2022, "fp": "Q3", "val": 660.0},
                            ]
                        }
                    },
                    "Revenues": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 400.0},
                                {"form": "10-Q", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 240.0},
                                {"form": "10-Q", "start": "2021-04-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 120.0},
                                # 90d footnote inside 10-K placed BEFORE 365d -> MUST be rejected!
                                {"form": "10-K", "start": "2021-10-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 130.0},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 480.0},
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-03-31", "filed": "2022-05-01", "fy": 2022, "fp": "Q1", "val": 130.0},
                                # YTD placed BEFORE 3m in obs_list -> TTM uses YTD(300) + FY(480) - prevYTD(240) = 540, operating_margin uses 3m(160)!
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 300.0},
                                {"form": "10-Q", "start": "2022-04-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 170.0},
                                {"form": "10-Q", "start": "2022-07-01", "end": "2022-09-30", "filed": "2022-11-01", "fy": 2022, "fp": "Q3", "val": 150.0},
                            ]
                        }
                    },
                    "OperatingIncomeLoss": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 80.0},
                                {"form": "10-Q", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 48.0},
                                {"form": "10-Q", "start": "2021-04-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 24.0},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 96.0},
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 75.0},
                                {"form": "10-Q", "start": "2022-04-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 51.0},
                            ]
                        }
                    },
                    "NetIncomeLoss": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 60.0},
                                {"form": "10-Q", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 36.0},
                                {"form": "10-Q", "start": "2021-04-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 18.0},
                                # 90d footnote in 10-K placed BEFORE 365d -> MUST be rejected!
                                {"form": "10-K", "start": "2021-10-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 20.0},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 72.0},
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-03-31", "filed": "2022-05-01", "fy": 2022, "fp": "Q1", "val": 22.0},
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 50.0},
                                {"form": "10-Q", "start": "2022-04-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 28.0},
                                {"form": "10-Q", "start": "2022-07-01", "end": "2022-09-30", "filed": "2022-11-01", "fy": 2022, "fp": "Q3", "val": 30.0},
                            ]
                        }
                    },
                    "NetCashProvidedByUsedInOperatingActivities": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 90.0},
                                {"form": "10-Q", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 50.0},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 110.0},
                                # YTD-only in Q2 2022 -> TTM OCF = 110 + 70 - 50 = 130
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 70.0},
                            ]
                        }
                    },
                    "PaymentsToAcquirePropertyPlantAndEquipment": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 20.0},
                                {"form": "10-Q", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-01", "fy": 2021, "fp": "Q2", "val": 10.0},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 25.0},
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 15.0},
                            ]
                        }
                    },
                    "EarningsPerShareDiluted": {
                        "units": {
                            "USD/shares": [
                                {"form": "10-K", "start": "2020-10-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 0.15},
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 0.60},
                                {"form": "10-K", "start": "2021-10-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 0.20},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 0.72},
                            ]
                        }
                    },
                    "PaymentsForRepurchaseOfCommonStock": {
                        "units": {
                            "USD": [
                                {"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-02-15", "fy": 2020, "fp": "FY", "val": 12.0},
                                {"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 18.0},
                            ]
                        }
                    },
                    "StockRepurchasedDuringPeriodShares": {
                        "units": {
                            "shares": [
                                # 10-year program summary footnote that used to stretch period_start -> MUST be rejected!
                                {"form": "10-Q", "start": "2012-01-01", "end": "2022-06-30", "filed": "2022-08-01", "fy": 2022, "fp": "Q2", "val": 50.0},
                            ]
                        }
                    },
                },
            }
        }

        frows, _, audit = parse_sec_companyfacts_for_entity("SIM_SHADOW", "0000000001", cf_doc, return_audit=True)
        # 4 non-FY 10-K flows rejected + 1 multi-year quarterly repurchase footnote rejected
        self.assertGreaterEqual(audit["sec_annual_non_fy_flow_rejected"], 4)
        self.assertGreaterEqual(audit["sec_quarterly_invalid_span_rejected"], 1)
        self.assertGreaterEqual(audit["sec_ttm_computed_rows"], 1)

        by_key = {(r["period_end"], "annual" if r["form"] in {"10-K", "20-F", "40-F"} else "quarterly"): r for r in frows}
        # Comparative 2022-02-20 filing MUST NOT overwrite 2020-12-31 earliest filed_date (2021-02-15)
        r20 = by_key[("2020-12-31", "annual")]
        self.assertEqual(r20["filed_date"], "2021-02-15")
        self.assertAlmostEqual(float(r20["eps_diluted"]), 0.60, places=6)

        r21 = by_key[("2021-12-31", "annual")]
        self.assertAlmostEqual(float(r21["revenue"]), 480.0, places=4)
        self.assertAlmostEqual(float(r21["net_income"]), 72.0, places=4)
        self.assertAlmostEqual(float(r21["eps_diluted"]), 0.72, places=6)

        # Q2 2022-06-30: period_start is 2022-04-01 (NOT stretched to 2012-01-01!),
        # and flow margin & asset ratios share an apples-to-apples exact GAAP TTM basis
        # (TTM op_inc = 96 + 75 - 48 = 123; TTM rev = 480 + 300 - 240 = 540 -> 123/540).
        r22_q2 = by_key[("2022-06-30", "quarterly")]
        self.assertEqual(r22_q2["period_start"], "2022-04-01")
        self.assertEqual(r22_q2["record_kind"], "core_statement")
        self.assertEqual(r22_q2["flow_duration_basis"], "3m_and_ttm_exact")
        self.assertAlmostEqual(float(r22_q2["operating_margin"]), 123.0 / 540.0, places=6)
        # TTM net_income = 72 + 50 - 36 = 86; roa = 86 / 1300
        self.assertAlmostEqual(float(r22_q2["roa"]), 86.0 / 1300.0, places=6)
        # TTM rev = 480 + 300 - 240 = 540; asset_turnover = 540 / 1300
        self.assertAlmostEqual(float(r22_q2["asset_turnover"]), 540.0 / 1300.0, places=6)
        # TTM ocf = 110 + 70 - 50 = 130; TTM capex = 25 + 15 - 10 = 30; fcf_to_assets = (130 - 30) / 1300; accruals_to_assets = (86 - 130) / 1300
        self.assertAlmostEqual(float(r22_q2["fcf_to_assets"]), 100.0 / 1300.0, places=6)
        self.assertAlmostEqual(float(r22_q2["accruals_to_assets"]), -44.0 / 1300.0, places=6)

        # Concept-gated _find_prior_12m_bucket: 2021-12-31 -> 2020-12-31 ignoring 2021-02-15 DEI row;
        # cover-page DEI shares 2022-05-05 -> 2021-05-05 share_issuance_12m = log(108/102)
        self.assertAlmostEqual(float(r21["asset_growth_12m"]), 0.20, places=6)
        self.assertAlmostEqual(float(r21["revenue_growth_12m"]), 0.20, places=6)
        r22_sh_q1 = by_key[("2022-05-05", "quarterly")]
        self.assertEqual(r22_sh_q1["record_kind"], "dei_shares_cover")
        self.assertAlmostEqual(float(r22_sh_q1["share_issuance_12m"]), math.log(108.0 / 102.0), places=6)

        # Fail-closed DEF-21 on 2022-08-05 cover-page shares
        r22_sh_anom = by_key[("2022-08-05", "quarterly")]
        self.assertEqual(r22_sh_anom["shares_outstanding"], "")
        self.assertIn("sec_xbrl_shares_scale_anomaly", r22_sh_anom["incalculable_reason"])

        fund_sorted = sorted(frows, key=lambda r: (r["period_end"], r["form"]))
        # In tier1_covering at 2021-10: both 10-K (2021-12-31, 12m_annual) and comparative 10-Q (2021-12-31, none_instant) cover; 10-K MUST win!
        t1_stmt = _select_latest_statement_fundamental(fund_sorted, "2021-10", mode="tier1_covering")
        self.assertIsNotNone(t1_stmt)
        self.assertEqual(t1_stmt["form"], "10-K")
        self.assertEqual(t1_stmt["period_end"], "2021-12-31")

        # G1-13 Tier 1 cutoff mask check across secondary tracks: f_stmt ends <= 2018-12 (2018-10)
        # while covering secondary f_shares ends 2019-01 -> max(track_ends) > "2018-12" MUST mask!
        g113_rows = [
            {"entity_id": "SIM_C", "form": "10-Q", "period_start": "2018-08-01", "period_end": "2018-10-31", "period_end_month": "2018-10", "record_kind": "core_statement", "flow_duration_basis": "3m_only_no_ttm", "assets": "100.0", "revenue": "20.0", "shares_outstanding": ""},
            {"entity_id": "SIM_C", "form": "10-Q", "period_start": "2018-11-01", "period_end": "2019-01-31", "period_end_month": "2019-01", "record_kind": "dei_shares_cover", "flow_duration_basis": "none_instant", "shares_outstanding": "50.0", "incalculable_reason": ""},
        ]
        c_st = _select_latest_statement_fundamental(g113_rows, "2018-12", mode="tier1_covering")
        c_sh = _select_latest_shares_fundamental(g113_rows, "2018-12", mode="tier1_covering")
        c_ends = [r["period_end_month"] for r in (c_st, c_sh) if r]
        self.assertEqual(c_st["period_end_month"], "2018-10")
        self.assertEqual(c_sh["period_end_month"], "2019-01")
        self.assertGreater(max(c_ends), "2018-12")

        # Across ALL 12 calendar months of 2022 (excluding anomaly month 2022-08/09/10 for mcap),
        # 5 independent tracks keep statement ratios, annual yields, AND public_float populated year-round!
        defl_ctx = {
            "bis_cpi_by_iso2": {"US": {f"{yr}-{m:02d}": 100.0 for yr in (2020, 2021, 2022) for m in range(1, 13)}},
            "bis_cpi_base_2025": {"US": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"US": 1.0},
            "fixed_2025_ppp": {"US": 1.0},
            "bis_fx_by_iso2": {"US": {f"{yr}-{m:02d}": 1.0 for yr in (2020, 2021, 2022) for m in range(1, 13)}},
            "us_cpi_base_2025": 100.0,
        }
        for m in range(1, 13):
            ym = f"2022-{m:02d}"
            f_st = _select_latest_statement_fundamental(fund_sorted, ym, mode="tier2_option_b")
            f_an = _select_latest_annual_fundamental(fund_sorted, ym, mode="tier2_option_b")
            f_sh = _select_latest_shares_fundamental(fund_sorted, ym, mode="tier2_option_b")
            f_pf = _select_latest_public_float_fundamental(fund_sorted, ym, mode="tier2_option_b")
            f_ev = _select_latest_expected_vol_fundamental(fund_sorted, ym, mode="tier2_option_b")
            for tr in (f_st, f_an, f_sh, f_pf, f_ev):
                if tr:
                    self.assertLessEqual(tr["period_end_month"], ym)
            sh_iss_adj_val = float(f_sh["share_issuance_12m"]) if (f_sh and f_sh.get("share_issuance_12m")) else None
            fm = _compute_firm_metrics_at_month(
                jx="US", currency="USD", home_iso2="US", month=ym,
                er={"raw_close": 10.0, "volume": 10.0, "trade_value_local": 100.0, "anchor_basis": "prior_month_split_only_close"},
                f_row=f_st, f_ann=f_an, defl_ctx=defl_ctx,
                f_shares=f_sh, f_pub_float=f_pf, f_exp_vol=f_ev,
                share_issuance_12m_adj=sh_iss_adj_val,
            )
            self.assertNotEqual(fm["roa"], "", msg=f"roa missing at {ym}")
            self.assertNotEqual(fm["operating_margin"], "", msg=f"operating_margin missing at {ym}")
            self.assertNotEqual(fm["real_2025_usd_public_float"], "", msg=f"public_float missing at {ym}")
            if ym == "2022-01":
                self.assertEqual(f_pf["filed_date"], "2021-02-20")
                self.assertAlmostEqual(float(f_pf["public_float"]), 800.0, places=4)
            elif ym == "2022-02":
                self.assertEqual(f_pf["filed_date"], "2022-02-20")
                self.assertAlmostEqual(float(f_pf["public_float"]), 900.0, places=4)
            if ym in ("2022-08", "2022-09", "2022-10"):
                # DEF-21 fail-closed anomaly on cover-page share row MUST block fallback to older unflagged row AND whole-entity market-cap yields!
                self.assertEqual(fm["mcap_incalculable_reason"], "sec_xbrl_shares_scale_anomaly")
                self.assertEqual(fm["book_to_market"], "")
                self.assertEqual(fm["earnings_yield"], "")
                self.assertEqual(fm["share_issuance_12m"], "")
            else:
                self.assertNotEqual(fm["earnings_yield"], "", msg=f"earnings_yield missing at {ym}")
                self.assertNotEqual(fm["share_issuance_12m"], "", msg=f"share_issuance_12m missing at {ym}")
                self.assertNotEqual(fm["book_to_market"], "", msg=f"book_to_market missing at {ym}")
                self.assertNotEqual(fm["fcf_yield"], "", msg=f"fcf_yield missing at {ym}")
                self.assertNotEqual(fm["buyback_yield"], "", msg=f"buyback_yield missing at {ym}")
                if ym == "2022-06":
                    # D1-A strict PIT (filed_date <= 2022-06-30): Q2 2022-06-30 (filed 2022-08-01) is NOT yet public,
                    # so earnings_yield uses causally filed FY2021 net income (72.0) / (10.0 * 108.0), NOT stale annual EPS/P or future Aug-01 TTM!
                    self.assertLessEqual(f_st["filed_date"], "2022-06-30")
                    self.assertAlmostEqual(float(fm["earnings_yield"]), 72.0 / (10.0 * 108.0), places=5)

    def test_tag_enforced_parsers_reject_positional_fallback_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)

            # 1. OOXML EPU & Welch-Goyal: wrong sheet name / wrong header MUST fail closed (not fallback to sheet1/col 0,1,2)
            epu_p = td / "sim_epu.xlsx"
            s1_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
                '<row r="1"><c r="A1" t="inlineStr"><is><t>Year</t></is></c>'
                '<c r="B1" t="inlineStr"><is><t>Month</t></is></c>'
                '<c r="C1" t="inlineStr"><is><t>DummyCol</t></is></c></row>'
                '<row r="2"><c r="A2"><v>2020</v></c><c r="B2"><v>5</v></c><c r="C2"><v>999.0</v></c></row>'
                '</sheetData></worksheet>'
            )
            s2_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
                '<row r="1"><c r="A1" t="inlineStr"><is><t>Month</t></is></c>'
                '<c r="B1" t="inlineStr"><is><t>Year</t></is></c>'
                '<c r="C1" t="inlineStr"><is><t>News_Based_Policy_Uncert_Index</t></is></c></row>'
                '<row r="2"><c r="A2"><v>5</v></c><c r="B2"><v>2020</v></c><c r="C2"><v>188.5</v></c></row>'
                '</sheetData></worksheet>'
            )
            wb_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                '<sheets><sheet name="WrongFirst" sheetId="1" r:id="rId1"/>'
                '<sheet name="Main News Index" sheetId="2" r:id="rId2"/></sheets></workbook>'
            )
            rels_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="/xl/worksheets/sheet1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
                '</Relationships>'
            )
            with zipfile.ZipFile(epu_p, "w") as zf:
                zf.writestr("xl/workbook.xml", wb_xml)
                zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
                zf.writestr("xl/worksheets/sheet1.xml", s1_xml)
                zf.writestr("xl/worksheets/sheet2.xml", s2_xml)
            epu_ok, a_ok = load_epu_monthly(epu_p, sheet_name="Main News Index", value_col="News_Based_Policy_Uncert_Index", return_audit=True)
            self.assertEqual(a_ok["schema_mismatches"], [])
            self.assertAlmostEqual(epu_ok["2020-05"], 188.5, places=6)
            epu_bad_col, a_bad = load_epu_monthly(epu_p, sheet_name="WrongFirst", value_col="News_Based_Policy_Uncert_Index", return_audit=True)
            self.assertEqual(epu_bad_col, {})
            self.assertTrue(a_bad["schema_mismatches"])
            epu_bad_sheet, a_bs = load_epu_monthly(epu_p, sheet_name="NonExistent", value_col="News_Based_Policy_Uncert_Index", return_audit=True)
            self.assertEqual(epu_bad_sheet, {})
            self.assertTrue(a_bs["schema_mismatches"])

            wg_bad = td / "sim_wg_missing_sheet.xlsx"
            with zipfile.ZipFile(wg_bad, "w") as zf:
                zf.writestr("xl/workbook.xml", wb_xml)
                zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
                zf.writestr("xl/worksheets/sheet1.xml", s1_xml)
            wg_res, wg_aud = load_welch_goyal_monthly(wg_bad, sheet_name="Monthly", return_audit=True)
            self.assertEqual(wg_res, {"wg_baa_aaa_spread": {}, "wg_svar": {}, "wg_ntis": {}})
            self.assertTrue(wg_aud["schema_mismatches"])

            # 2. Shiller BIFF8: shifted header row (row 2), stacked Date/Fraction distractor in col 4
            #    (matching Yale ie_data.xls), reordered columns (col 3=Date, col 5=CAPE, col 7=Excess CAPE Yield),
            #    plus TR CAPE distractor in col 6 (must NOT match CAPE!)
            sh_ok_p = td / "sim_shiller_shifted.xls"
            sh_ok_p.write_bytes(self._build_minimal_biff8_xls("Data", [
                (0, 5, "Cyclically Adjusted"),
                (0, 6, "Total Return"),
                (1, 4, "Date  "),
                (1, 5, "P/E10 or"),
                (1, 6, "TR P/E10"),
                (1, 7, "Excess CAPE"),
                (2, 3, "Date"),
                (2, 4, "Fraction"),
                (2, 5, "CAPE"),
                (2, 6, "TR CAPE"),
                (2, 7, "Yield"),
                (3, 3, 2020.06),
                (3, 4, 2020.4583),
                (3, 5, 29.5),
                (3, 6, 33.1),
                (3, 7, 0.042),
            ]))
            c_m, e_m, sh_aud = load_shiller_cape_monthly(sh_ok_p, return_audit=True)
            self.assertEqual(sh_aud["schema_mismatches"], [])
            self.assertAlmostEqual(c_m["2020-06"], 29.5, places=6)
            self.assertAlmostEqual(e_m["2020-06"], 0.042, places=6)

            sh_bad_p = td / "sim_shiller_bad.xls"
            sh_bad_p.write_bytes(self._build_minimal_biff8_xls("Data", [
                (2, 0, "NotDate"), (2, 12, "CAPE"), (3, 0, 2020.06), (3, 12, 29.5),
            ]))
            cb_m, eb_m, sh_bad_aud = load_shiller_cape_monthly(sh_bad_p, return_audit=True)
            self.assertEqual(cb_m, {})
            self.assertEqual(eb_m, {})
            self.assertTrue(sh_bad_aud["schema_mismatches"])

            # 3. OECD SDMX tag enforcement & duplicate rejection
            oecd_p = td / "sim_oecd_tags.csv"
            oecd_p.write_text(
                "REF_AREA,FREQ,MEASURE,ADJUSTMENT,UNIT_MEASURE,TIME_PERIOD,OBS_VALUE\n"
                "USA,M,OTHER,AA,IX,2020-01,999.0\n"
                "USA,M,LI,AA,IX,2020-01,100.2\n"
                "USA,M,LI,AA,IX,2020-01,888.0\n",
                encoding="utf-8",
            )
            oecd_d, oecd_aud = load_oecd_cli_multi(oecd_p, return_audit=True)
            self.assertAlmostEqual(oecd_d["US"]["2020-01"], 100.2, places=6)
            self.assertEqual(oecd_aud["oecd_rejected_tag_rows"], 1)
            self.assertEqual(oecd_aud["oecd_duplicate_key_rows"], 1)

            # 4. CBC natural Table1..Table10 order + width mismatch rejection
            cbc_p = td / "sim_cbc_nat.json"
            cbc_p.write_text(json.dumps({
                "data": {
                    "structure": {
                        "Table2": [{"data": "X"}],
                        "Table10": [{"data": "Y"}],
                    },
                    "dataSets": [
                        ["2020M01", "1.25"],
                        ["2020M02", "2.50", "EXTRA_CELL"],
                    ],
                }
            }), encoding="utf-8")
            c_cols, c_map, c_aud = load_cbc_taiwan_table(cbc_p, return_audit=True)
            self.assertEqual(c_cols, ["X | Y"])
            self.assertAlmostEqual(c_map["X | Y"]["2020-01"], 1.25, places=6)
            self.assertNotIn("2020-02", c_map["X | Y"])
            self.assertEqual(c_aud["cbc_row_width_mismatch"], 1)

            # 5. TWSE MI_INDEX TAIEX reordered columns + mismatch detection
            stocks, m_reord = parse_twse_mi_index_payload({
                "stat": "OK",
                "date": "20200130",
                "tables": [{
                    "fields": ["漲跌點數", "收盤指數", "指數"],
                    "data": [["+10", "12,345.67", "發行量加權股價指數"]],
                }],
            })
            self.assertFalse(m_reord["taiex_header_mismatch"])
            self.assertAlmostEqual(m_reord["taiex_close"], 12345.67, places=4)
            _, m_mis = parse_twse_mi_index_payload({
                "stat": "OK",
                "tables": [{"fields": ["指數名", "數值"], "data": [["發行量加權股價指數", "12345"]]}],
            })
            self.assertTrue(m_mis["taiex_header_mismatch"])
            self.assertIsNone(m_mis["taiex_close"])

            # 6. Ambiguous zip member & mismatched DBnomics series_code fail closed
            amb_zip = td / "ambiguous.zip"
            with zipfile.ZipFile(amb_zip, "w") as zf:
                zf.writestr("a.csv", "col\n1\n")
                zf.writestr("b.csv", "col\n2\n")
            with zipfile.ZipFile(amb_zip) as zf:
                mem, zerr = select_single_zip_member(zf, suffix=".csv", label="amb.zip")
            self.assertIsNone(mem)
            self.assertIn("ambiguous_2_members", zerr)

            dbn_p = td / "sim_dbn_mismatch.json"
            dbn_p.write_text(json.dumps({
                "series": {"docs": [{"series_code": "WRONG_CODE", "period": ["2020-01"], "value": [5.0]}]}
            }), encoding="utf-8")
            dbn_m, dbn_aud = _load_dbnomics_period_map(dbn_p, expected_series_code="EXPECTED_CODE", return_audit=True)
            self.assertEqual(dbn_m, {})
            self.assertTrue(dbn_aud["schema_mismatches"])

    def test_us8_sec_aligned_families_schema_parity(self):
        from core.precollection_and_ablation_diagnostics import (
            US8_SEC_ALIGNED_FAMILIES,
            US8_SEC_FAMILIES,
            count_us8_sec_aligned_families_in_window,
        )

        self.assertEqual(US8_SEC_FAMILIES, US8_SEC_ALIGNED_FAMILIES)
        aligned_set = set(ALIGNED_TIER2_COLUMNS)
        for fam, cols in US8_SEC_ALIGNED_FAMILIES:
            for col in cols:
                self.assertIn(col, aligned_set, msg=f"{fam}:{col} missing from ALIGNED_TIER2_COLUMNS")

        # Assets-only core row + shares-only row MUST NOT unlock efficiency/earnings_yield/profitability without real ratios
        sparse_recs = [
            {"form": "10-Q", "record_kind": "core_statement", "assets": "1000.00", "equity": "400.00"},
            {"form": "10-Q", "record_kind": "dei_shares_cover", "shares_outstanding": "100.00"},
        ]
        self.assertEqual(count_us8_sec_aligned_families_in_window(sparse_recs), 1)  # valuation_book only (equity + shares)

    def test_sec_parser_permutation_invariance_multicurrency_and_ifrs_6k_simulated(self):
        import copy
        import random

        base_cf = {
            "facts": {
                "us-gaap": {
                    # Census fallback ONLY — must NEVER populate `liabilities` in aligned SEC table!
                    "LiabilitiesAndStockholdersEquity": {
                        "units": {"USD": [{"form": "10-K", "end": "2021-12-31", "filed": "2022-02-15", "fy": 2021, "fp": "FY", "val": 9999.0}]}
                    },
                    "WeightedAverageNumberOfSharesOutstandingBasic": {
                        "units": {
                            "shares": [
                                # Same (end, fb, filed, accn), different start spans (3m vs 9m YTD): MUST NOT depend on obs_list order!
                                {"form": "10-Q", "start": "2022-01-01", "end": "2022-09-30", "filed": "2022-11-01", "accn": "0001-22-0001", "fy": 2022, "fp": "Q3", "val": 210.0},
                                {"form": "10-Q", "start": "2022-07-01", "end": "2022-09-30", "filed": "2022-11-01", "accn": "0001-22-0001", "fy": 2022, "fp": "Q3", "val": 200.0},
                            ]
                        }
                    },
                },
                "ifrs-full": {
                    "Assets": {
                        "units": {
                            "EUR": [
                                {"form": "20-F", "end": "2020-12-31", "filed": "2021-03-01", "accn": "0002-21-0001", "fy": 2020, "fp": "FY", "val": 1000.0},
                                {"form": "6-K", "end": "2021-06-30", "filed": "2021-08-15", "accn": "0002-21-0002", "fy": 2021, "fp": "H1", "val": 1100.0},
                                {"form": "20-F", "end": "2021-12-31", "filed": "2022-03-01", "accn": "0002-22-0001", "fy": 2021, "fp": "FY", "val": 1200.0},
                                {"form": "20-F/A", "end": "2021-12-31", "filed": "2022-03-01", "accn": "0002-22-0002", "fy": 2021, "fp": "FY", "val": 1200.0},
                                {"form": "6-K", "end": "2022-06-30", "filed": "2022-08-15", "accn": "0002-22-0003", "fy": 2022, "fp": "H1", "val": 1300.0},
                            ],
                            # Multi-currency tag: 2020/2021 only EUR, while 2022-12 has BOTH USD & EUR -> USD deterministically wins on 2022-12,
                            # AND if Revenue on 2022-12 is EUR-only, mixed-currency ratios MUST fail closed!
                            "USD": [
                                {"form": "20-F", "end": "2022-12-31", "filed": "2023-03-01", "accn": "0002-23-0001", "fy": 2022, "fp": "FY", "val": 1500.0},
                            ],
                        }
                    },
                    "Equity": {
                        "units": {
                            "EUR": [
                                {"form": "20-F", "end": "2020-12-31", "filed": "2021-03-01", "fy": 2020, "fp": "FY", "val": 500.0},
                                {"form": "6-K", "end": "2021-06-30", "filed": "2021-08-15", "fy": 2021, "fp": "H1", "val": 550.0},
                                {"form": "20-F", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 600.0},
                                {"form": "6-K", "end": "2022-06-30", "filed": "2022-08-15", "fy": 2022, "fp": "H1", "val": 650.0},
                            ]
                        }
                    },
                    "Revenue": {
                        "units": {
                            "EUR": [
                                {"form": "20-F", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-03-01", "fy": 2020, "fp": "FY", "val": 800.0},
                                {"form": "6-K", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-15", "fy": 2021, "fp": "H1", "val": 420.0},
                                {"form": "20-F", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 900.0},
                                {"form": "6-K", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-15", "fy": 2022, "fp": "H1", "val": 500.0},
                                # Mixed-currency test at 2022-12 (Assets USD vs Revenue EUR)
                                {"form": "20-F", "start": "2022-01-01", "end": "2022-12-31", "filed": "2023-03-01", "fy": 2022, "fp": "FY", "val": 1100.0},
                            ]
                        }
                    },
                    "ProfitLossFromOperatingActivities": {
                        "units": {
                            "EUR": [
                                {"form": "20-F", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-03-01", "fy": 2020, "fp": "FY", "val": 80.0},
                                {"form": "6-K", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-15", "fy": 2021, "fp": "H1", "val": 42.0},
                                {"form": "20-F", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 90.0},
                                {"form": "6-K", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-15", "fy": 2022, "fp": "H1", "val": 60.0},
                            ]
                        }
                    },
                    "ProfitLoss": {
                        "units": {
                            "EUR": [
                                {"form": "20-F", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-03-01", "fy": 2020, "fp": "FY", "val": 60.0},
                                {"form": "6-K", "start": "2021-01-01", "end": "2021-06-30", "filed": "2021-08-15", "fy": 2021, "fp": "H1", "val": 30.0},
                                {"form": "20-F", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 70.0},
                                {"form": "6-K", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-15", "fy": 2022, "fp": "H1", "val": 45.0},
                            ]
                        }
                    },
                    "DepreciationAndAmortisationExpense": {
                        "units": {"EUR": [{"form": "20-F", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 18.0}]}
                    },
                    "CurrentLeaseLiabilities": {
                        "units": {"EUR": [{"form": "20-F", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 15.0}]}
                    },
                    "NoncurrentLeaseLiabilities": {
                        "units": {"EUR": [{"form": "20-F", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 45.0}]}
                    },
                    "DividendsPaid": {
                        "units": {"EUR": [{"form": "20-F", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 12.0}]}
                    },
                    "ShorttermBorrowings": {
                        "units": {"EUR": [{"form": "20-F", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 25.0}]}
                    },
                    "AdjustedWeightedAverageShares": {
                        "units": {"shares": [
                            {"form": "20-F", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 100.0},
                            {"form": "6-K", "start": "2022-01-01", "end": "2022-06-30", "filed": "2022-08-15", "fy": 2022, "fp": "H1", "val": 100.0},
                        ]}
                    },
                },
            }
        }
        ref_rows, _, ref_aud = parse_sec_companyfacts_for_entity("SIM_IFRS", "0000000099", base_cf, return_audit=True)
        self.assertGreaterEqual(ref_aud["sec_currency_mismatch_blocked"], 1)

        rng = random.Random(20261215)
        for _ in range(5):
            perm_cf = copy.deepcopy(base_cf)
            for tax, tags in perm_cf["facts"].items():
                items = list(tags.items())
                rng.shuffle(items)
                new_tags = {}
                for tname, tobj in items:
                    u_items = list(tobj["units"].items())
                    rng.shuffle(u_items)
                    for u_k, obs_l in u_items:
                        rng.shuffle(obs_l)
                    tobj["units"] = dict(u_items)
                    new_tags[tname] = tobj
                perm_cf["facts"][tax] = new_tags
            p_rows, _, p_aud = parse_sec_companyfacts_for_entity("SIM_IFRS", "0000000099", perm_cf, return_audit=True)
            self.assertEqual(p_rows, ref_rows)
            self.assertEqual(p_aud, ref_aud)

        by_key = {(r["period_end"], r["form"]): r for r in ref_rows}
        # LiabilitiesAndStockholdersEquity NEVER leaks into liabilities!
        self.assertEqual(by_key[("2021-12-31", "20-F")]["liabilities"], "")
        self.assertAlmostEqual(float(by_key[("2021-12-31", "20-F")]["da"]), 18.0, places=4)
        self.assertAlmostEqual(float(by_key[("2021-12-31", "20-F")]["operating_lease_liability"]), 60.0, places=4)
        self.assertAlmostEqual(float(by_key[("2021-12-31", "20-F")]["dividends_paid"]), 12.0, places=4)
        self.assertAlmostEqual(float(by_key[("2021-12-31", "20-F")]["short_term_debt"]), 25.0, places=4)
        # Q3 2022-09-30 picks 3m 200.0 deterministically over 9m 210.0 regardless of shuffle
        self.assertAlmostEqual(float(by_key[("2022-09-30", "10-Q")]["shares_outstanding"]), 200.0, places=4)
        # 6-K 2022-06-30 computes exact half-year TTM: NI=70+45-30=85, Rev=900+500-420=980, OpInc=90+60-42=108
        r_6k = by_key[("2022-06-30", "6-K")]
        self.assertEqual(r_6k["period_start"], "2022-01-01")
        self.assertEqual(r_6k["flow_duration_basis"], "ytd_and_ttm_exact")
        self.assertAlmostEqual(float(r_6k["net_income_12m"]), 85.0, places=4)
        self.assertAlmostEqual(float(r_6k["roa"]), 85.0 / 1300.0, places=6)
        self.assertAlmostEqual(float(r_6k["asset_turnover"]), 980.0 / 1300.0, places=6)
        self.assertAlmostEqual(float(r_6k["operating_margin"]), 108.0 / 980.0, places=6)
        # Mixed-currency 2022-12 (Assets USD vs Revenue EUR): mixed ratios MUST block while pure EUR YoY revenue growth still computes!
        r_mix = by_key[("2022-12-31", "20-F")]
        self.assertIn("currency_mismatch_in_ratio", r_mix["incalculable_reason"])
        self.assertEqual(r_mix["asset_turnover"], "")
        self.assertEqual(r_mix["asset_growth_12m"], "")
        self.assertAlmostEqual(float(r_mix["revenue_growth_12m"]), 1100.0 / 900.0 - 1.0, places=5)

        # Cross-currency conversion (EUR statement vs USD share price)
        defl_fx = {
            "bis_cpi_by_iso2": {"US": {"2022-08": 100.0}},
            "bis_cpi_base_2025": {"US": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"US": 1.0},
            "fixed_2025_ppp": {"US": 1.0},
            "bis_fx_by_iso2": {"XM": {f"2022-{m:02d}": 0.80 for m in range(1, 9)}},
            "us_cpi_base_2025": 100.0,
        }
        conv_eq, converted, err_fx = _convert_stmt_amount_to_price_currency(800.0, "EUR", "USD", "2022-06", "2022-08", defl_fx, is_flow=False)
        self.assertTrue(converted)
        self.assertEqual(err_fx, "")
        self.assertAlmostEqual(conv_eq, 1000.0, places=4)

    def test_whole_entity_earnings_yield_and_causal_split_mcap_continuity_simulated(self):
        cf_split = {
            "facts": {
                "dei": {
                    "EntityCommonStockSharesOutstanding": {
                        "units": {
                            "shares": [
                                {"form": "10-Q", "end": "2017-05-01", "filed": "2017-05-05", "fy": 2017, "fp": "Q1", "val": 100_000_000.0},
                                # Cover-page shares measured BEFORE 2017-08-01 0.031x reverse split, filed AFTER 2017-08-09 -> MUST adjust by 0.031!
                                {"form": "10-Q", "end": "2017-07-28", "filed": "2017-08-09", "fy": 2017, "fp": "Q2", "val": 100_000_000.0},
                                {"form": "10-Q", "end": "2018-03-16", "filed": "2018-03-17", "fy": 2018, "fp": "Q1", "val": 30_000_000.0},
                                # Retroactive post-split 10-Q filed AFTER 2018-04-13 0.3333x split -> ALREADY restated 30M -> 10M, MUST NOT double-adjust!
                                {"form": "10-Q", "end": "2018-04-02", "filed": "2018-05-12", "fy": 2018, "fp": "Q1", "val": 10_000_000.0},
                            ]
                        }
                    }
                },
                "us-gaap": {
                    "Assets": {"units": {"USD": [
                        {"form": "10-K", "end": "2017-12-31", "filed": "2018-02-15", "fy": 2017, "fp": "FY", "val": 500_000_000.0},
                    ]}},
                    "StockholdersEquity": {"units": {"USD": [
                        {"form": "10-K", "end": "2017-12-31", "filed": "2018-02-15", "fy": 2017, "fp": "FY", "val": 200_000_000.0},
                    ]}},
                    "CommonStockSharesOutstanding": {"units": {"shares": [
                        # ASC 260-10-55-12 retroactively restated 2018-03-31 BS shares filed AFTER 2018-04-13 1:3 reverse split -> PIT-primary selection MUST NOT peek at this before 2018-05!
                        {"form": "10-Q", "end": "2018-03-31", "filed": "2018-05-12", "fy": 2018, "fp": "Q1", "val": 10_000_000.0},
                    ]}},
                    "NetIncomeLoss": {"units": {"USD": [
                        {"form": "10-K", "start": "2017-01-01", "end": "2017-12-31", "filed": "2018-02-15", "fy": 2017, "fp": "FY", "val": 40_000_000.0},
                    ]}},
                    "EarningsPerShareDiluted": {"units": {"USD/shares": [
                        # Deliberately stale/unadjusted EPS trap: whole-entity earnings_yield MUST ignore this!
                        {"form": "10-K", "start": "2017-01-01", "end": "2017-12-31", "filed": "2018-02-15", "fy": 2017, "fp": "FY", "val": 999.0},
                    ]}},
                },
            }
        }
        splits_pre = [("2017-08-01", 0.031), ("2018-04-13", 0.3333333333)]
        splits_with_post_cutoff = splits_pre + [("2019-06-15", 2.0)]

        frows, _ = parse_sec_companyfacts_for_entity("SIM_SPL", "0000000077", cf_split, us_split_events=splits_pre)
        f_sorted = sorted(frows, key=lambda r: (r["period_end"], r["form"], r["filed_date"]))
        f_sh_aug17 = _select_latest_shares_fundamental(f_sorted, "2017-08", mode="tier2_option_b")
        adj_aug17, did_aug17 = _causal_split_adjusted_shares_at_month(f_sh_aug17, "2017-08", f_sorted, splits_pre)
        self.assertTrue(did_aug17)
        self.assertAlmostEqual(adj_aug17, 3_100_000.0, places=2)

        f_sh_mar18 = _select_latest_shares_fundamental(f_sorted, "2018-03", mode="tier2_option_b")
        adj_mar18, did_mar18 = _causal_split_adjusted_shares_at_month(f_sh_mar18, "2018-03", f_sorted, splits_pre)
        self.assertEqual(f_sh_mar18["period_end"], "2018-03-16")
        self.assertFalse(did_mar18)
        self.assertAlmostEqual(adj_mar18, 30_000_000.0, places=2)

        f_sh_apr18 = _select_latest_shares_fundamental(f_sorted, "2018-04", mode="tier2_option_b")
        adj_apr18, did_apr18 = _causal_split_adjusted_shares_at_month(f_sh_apr18, "2018-04", f_sorted, splits_pre)
        self.assertEqual(f_sh_apr18["period_end"], "2018-03-16")
        self.assertTrue(did_apr18)
        self.assertAlmostEqual(adj_apr18, 10_000_000.0, places=2)

        f_sh_may18 = _select_latest_shares_fundamental(f_sorted, "2018-05", mode="tier2_option_b")
        adj_may18_a, did_may18_a = _causal_split_adjusted_shares_at_month(f_sh_may18, "2018-05", f_sorted, splits_pre)
        self.assertFalse(did_may18_a)
        self.assertAlmostEqual(adj_may18_a, 10_000_000.0, places=2)

        # Planted post-cutoff 2-for-1 split on 2019-06-15 MUST leave all pre-2018-12 inputs bit-identical (diff == 0.0)!
        adj_may18_b, _ = _causal_split_adjusted_shares_at_month(f_sh_may18, "2018-12", f_sorted, splits_with_post_cutoff)
        self.assertEqual(adj_may18_a, adj_may18_b)

        f_st_18 = _select_latest_statement_fundamental(f_sorted, "2018-12", mode="tier2_option_b")
        f_an_18 = _select_latest_annual_fundamental(f_sorted, "2018-12", mode="tier2_option_b")
        defl_ctx = {
            "bis_cpi_by_iso2": {"US": {"2018-12": 90.0}},
            "bis_cpi_base_2025": {"US": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"US": 1.0},
            "fixed_2025_ppp": {"US": 1.0},
            "bis_fx_by_iso2": {"US": {"2018-12": 1.0}},
            "us_cpi_base_2025": 100.0,
        }
        fm_a = _compute_firm_metrics_at_month(
            jx="US", currency="USD", home_iso2="US", month="2018-12",
            er={"raw_close": 20.0, "volume": 100.0, "trade_value_local": 2000.0, "anchor_basis": "prior_month_split_only_close"},
            f_row=f_st_18, f_ann=f_an_18, defl_ctx=defl_ctx, f_shares=f_sh_may18, shares_at_month_override=adj_may18_a,
        )
        fm_b = _compute_firm_metrics_at_month(
            jx="US", currency="USD", home_iso2="US", month="2018-12",
            er={"raw_close": 20.0, "volume": 100.0, "trade_value_local": 2000.0, "anchor_basis": "prior_month_split_only_close"},
            f_row=f_st_18, f_ann=f_an_18, defl_ctx=defl_ctx, f_shares=f_sh_may18, shares_at_month_override=adj_may18_b,
        )
        for col in ("raw_unadj_mcap_local", "real_2025_usd_mcap_fx", "book_to_market", "earnings_yield"):
            self.assertEqual(fm_a[col], fm_b[col])
        self.assertAlmostEqual(float(fm_a["raw_unadj_mcap_local"]), 200_000_000.0, places=2)
        self.assertAlmostEqual(float(fm_a["earnings_yield"]), 40_000_000.0 / 200_000_000.0, places=6)

    def test_usd_tier2_imf_cpi_fallback_for_missing_bis_month(self):
        res_ok = compute_tiered_real_2025_usd(
            1000.0,
            currency="USD",
            month="2025-10",
            target_quantity_class="tradable_financial_level",
            imf_cpi_monthly_interp=150.0,
            imf_cpi_base_2025=148.5,
            us_deflator_monthly=None,
            us_deflator_base_2025=148.0,
        )
        self.assertEqual(res_ok["status_flag"], "ok")
        self.assertEqual(res_ok["deflation_tier"], "tier2_imf_cpi_interp")
        self.assertEqual(res_ok["deflation_method_flag"], "usd_imf_weo_cpi_loglin_2025")
        self.assertAlmostEqual(res_ok["value_2025_usd"], 1000.0 * (148.5 / 150.0), places=6)

        res_miss = compute_tiered_real_2025_usd(
            1000.0,
            currency="USD",
            month="2025-10",
            target_quantity_class="tradable_financial_level",
            imf_cpi_monthly_interp=None,
            imf_cpi_base_2025=None,
            us_deflator_monthly=None,
            us_deflator_base_2025=148.0,
        )
        self.assertEqual(res_miss["status_flag"], "incalculable")
        self.assertEqual(res_miss["deflation_method_flag"], "missing_us_deflator")

        # Currency-matched ADR check: foreign-domiciled USD ADRs (XM without IMF series, CA with distinct IMF CPI)
        # MUST use US IMF CPI rather than failing or leaking home_iso2 CPI!
        adr_defl_ctx = {
            "bis_cpi_by_iso2": {"US": {"2025-10": None}, "CA": {"2025-10": None}, "XM": {"2025-10": None}},
            "bis_cpi_base_2025": {"US": 148.0, "CA": 130.0, "XM": 125.0},
            "imf_cpi_monthly": {"US": {"2025-10": 150.0}, "CA": {"2025-10": 200.0}},
            "imf_cpi_base_2025": {"US": 148.5, "CA": 180.0},
            "fixed_2025_fx": {"US": 1.0, "CA": 1.38, "XM": 0.90},
            "fixed_2025_ppp": {"US": 1.0, "CA": 1.25, "XM": 0.80},
            "bis_fx_by_iso2": {"US": {"2025-10": 1.0}, "CA": {"2025-10": 1.39}, "XM": {"2025-10": 0.91}},
            "us_cpi_base_2025": 148.0,
        }
        v_xm, tier_xm, flag_xm, err_xm = _deflate_local_amount_2025_usd(
            1000.0, currency="USD", home_iso2="XM", month="2025-10", defl_ctx=adr_defl_ctx
        )
        self.assertEqual(err_xm, "")
        self.assertEqual(tier_xm, "tier2_imf_cpi_interp")
        self.assertEqual(flag_xm, "usd_imf_weo_cpi_loglin_2025")
        self.assertAlmostEqual(v_xm, 1000.0 * (148.5 / 150.0), places=6)

        v_ca, tier_ca, flag_ca, err_ca = _deflate_local_amount_2025_usd(
            1000.0, currency="USD", home_iso2="CA", month="2025-10", defl_ctx=adr_defl_ctx
        )
        self.assertEqual(err_ca, "")
        self.assertEqual(tier_ca, "tier2_imf_cpi_interp")
        self.assertEqual(flag_ca, "usd_imf_weo_cpi_loglin_2025")
        self.assertAlmostEqual(v_ca, 1000.0 * (148.5 / 150.0), places=6)


class TestSourceContractMacroAndAllocationFixes(unittest.TestCase):
    """SIMULATED and MADE-UP tests for source-to-measure bijection, macro EURO/GPR/US3M/BLS fixes, adaptive quota DP, pool-aware Kish, EB S_h, and quality regression gating."""

    def test_source_mapping_contract_bijection_and_planted_faults(self):
        from core.paths import build_project_paths, find_repo_root
        from core.source_mapping_and_sanity_audit import (
            CANONICAL_MEASURE_SOURCE_MAP,
            audit_measure_to_source_contract,
        )
        from stages.stage3_align import ALIGNED_TIER2_COLUMNS

        paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        ok_res = audit_measure_to_source_contract(paths, check_disk_files=False)
        self.assertTrue(ok_res["contract_ok"])
        self.assertEqual(ok_res["overlap_cols"], [])
        self.assertEqual(ok_res["unmapped_cols"], [])
        self.assertEqual(ok_res["missing_family_cols"], [])
        self.assertEqual(ok_res["registry_violations"], [])
        self.assertEqual(ok_res["data_sources_missing"], [])
        self.assertEqual(ok_res["currency_area_map_eur"], ("XM", "EURO"))

        # Planted fault 1: unmapped column in canonical table schema
        bad_schema = audit_measure_to_source_contract(
            paths,
            check_disk_files=False,
            schema_tables={"sim_tier2": ALIGNED_TIER2_COLUMNS + ("sim_unmapped_col",)},
        )
        self.assertFalse(bad_schema["schema_bijection_ok"])
        self.assertIn("sim_unmapped_col", bad_schema["unmapped_cols"])

        # Planted fault 2: excluded_by_terms ('fred') or fallback_no_requests ('hf_data_library') source referenced
        bad_map = dict(CANONICAL_MEASURE_SOURCE_MAP)
        bad_map["cbpol_rate"] = {
            **bad_map["cbpol_rate"],
            "primary_source_ids": ("fred",),
            "fallback_source_ids": ("hf_data_library",),
        }
        bad_src = audit_measure_to_source_contract(paths, check_disk_files=False, measure_source_map=bad_map)
        self.assertFalse(bad_src["registry_terms_ok"])
        self.assertTrue(any("fred" in v for v in bad_src["registry_violations"]))
        self.assertTrue(any("hf_data_library" in v for v in bad_src["registry_violations"]))

        # Planted fault 3: dbnomics without an accompanying verified origin source
        bad_db = dict(CANONICAL_MEASURE_SOURCE_MAP)
        bad_db["us_pce_12m_pct"] = {
            **bad_db["us_pce_12m_pct"],
            "primary_source_ids": ("dbnomics",),
            "fallback_source_ids": (),
            "origin_source_ids": (),
        }
        res_db = audit_measure_to_source_contract(paths, check_disk_files=False, measure_source_map=bad_db)
        self.assertFalse(res_db["registry_terms_ok"])
        self.assertTrue(any("dbnomics_missing_verified_origin_source" in v for v in res_db["registry_violations"]))

    def test_macro_euro_imf_code_gpr_generalization_us3m_basis_and_bls_direct_parser(self):
        import datetime
        import tempfile
        import zipfile
        from core.deflation_stability import CURRENCY_AREA_MAP, load_imf_datamapper_annual
        from core.stage4_parsers import load_bls_direct_v1_json, load_gpr_monthly, load_oecd_cli_multi
        from stages.stage3_align import build_stage2_macro_monthly_panel

        self.assertEqual(CURRENCY_AREA_MAP["EUR"], ("XM", "EURO"))

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            # 1. IMF DataMapper audit modes + EURO mapping
            imf_ok_p = td / "imf_ok.json"
            imf_ok_p.write_text(json.dumps({"values": {"PCPIPCH": {"EURO": {"2024": 2.4}, "USA": {"2024": 2.9}}}}), encoding="utf-8")
            imf_res, imf_aud = load_imf_datamapper_annual(imf_ok_p, "PCPIPCH", ["EURO", "USA"], return_audit=True)
            self.assertEqual(imf_aud["status"], "ok")
            self.assertAlmostEqual(imf_res["EURO"][2024], 2.4, places=6)

            _, imf_bad_aud = load_imf_datamapper_annual(imf_ok_p, "WRONG_IND", ["USA"], return_audit=True)
            self.assertEqual(imf_bad_aud["status"], "indicator_mismatch")

            # 2. GPR BIFF8 dynamic GPRC_* discovery (including GPRC_CAN and GPRC_ISR)
            serial_jan20 = float((datetime.date(2020, 1, 15) - datetime.date(1899, 12, 30)).days)
            gpr_xls_p = td / "sim_gpr.xls"
            gpr_xls_p.write_bytes(TestParserAndSecAlignmentHardening._build_minimal_biff8_xls("Sheet1", [
                (0, 0, "month"),
                (0, 1, "GPR"),
                (0, 2, "GPRH"),
                (0, 3, "GPRC_CAN"),
                (0, 4, "GPRC_ISR"),
                (1, 0, serial_jan20),
                (1, 1, 110.5),
                (1, 2, 108.0),
                (1, 3, 0.42),
                (1, 4, 1.85),
            ]))
            gpr_out, gpr_aud = load_gpr_monthly(gpr_xls_p, return_audit=True)
            self.assertEqual(gpr_aud["schema_mismatches"], [])
            self.assertAlmostEqual(gpr_out["GPRC_CAN"]["2020-01"], 0.42, places=6)
            self.assertAlmostEqual(gpr_out["GPRC_ISR"]["2020-01"], 1.85, places=6)

            # 3. Expanded OECD CLI multi ISO map & EA19/EA20 handling vs true duplicate check
            oecd_p = td / "sim_oecd_multi.csv"
            oecd_p.write_text(
                "REF_AREA,FREQ,MEASURE,ADJUSTMENT,UNIT_MEASURE,TIME_PERIOD,OBS_VALUE\n"
                "CAN,M,LI,AA,IX,2024-06,101.25\n"
                "AUS,M,LI,AA,IX,2024-06,99.80\n"
                "ISR,M,LI,AA,IX,2024-06,100.40\n"
                "EA20,M,LI,AA,IX,2024-06,98.00\n"
                "EA19,M,LI,AA,IX,2024-06,99.10\n"
                "CAN,M,LI,AA,IX,2024-06,999.00\n",
                encoding="utf-8",
            )
            oecd_d, oecd_aud = load_oecd_cli_multi(oecd_p, return_audit=True)
            self.assertAlmostEqual(oecd_d["CA"]["2024-06"], 101.25, places=6)
            self.assertAlmostEqual(oecd_d["AU"]["2024-06"], 99.80, places=6)
            self.assertAlmostEqual(oecd_d["IL"]["2024-06"], 100.40, places=6)
            self.assertAlmostEqual(oecd_d["XM"]["2024-06"], 99.10, places=6)
            self.assertEqual(oecd_aud["oecd_duplicate_key_rows"], 1)

            # 4. BLS API v1 JSON parser (M01..M12 accepted, M13 skipped, missing series caught)
            bls_ok_p = td / "sim_bls_ok.json"
            bls_ok_p.write_text(json.dumps({
                "status": "REQUEST_SUCCEEDED",
                "Results": {
                    "series": [
                        {
                            "seriesID": "LNS14000000",
                            "data": [
                                {"year": "2024", "period": "M13", "value": "9.9"},
                                {"year": "2024", "period": "M01", "value": "3.7"},
                                {"year": "2026", "period": "M06", "value": "4.2"},
                            ],
                        },
                        {"seriesID": "CES0000000001", "data": [{"year": "2024", "period": "M01", "value": "157000"}]},
                        {"seriesID": "CUSR0000SA0L1E", "data": [{"year": "2024", "period": "M01", "value": "314.0"}]},
                        {"seriesID": "CUSR0000SA0", "data": [{"year": "2024", "period": "M01", "value": "309.0"}]},
                        {"seriesID": "CUUR0000SA0", "data": [{"year": "2024", "period": "M01", "value": "308.4"}]},
                    ]
                },
            }), encoding="utf-8")
            bls_parsed, bls_aud = load_bls_direct_v1_json(
                bls_ok_p,
                ("LNS14000000", "CES0000000001", "CUSR0000SA0L1E", "CUSR0000SA0", "CUUR0000SA0"),
                return_audit=True,
            )
            self.assertEqual(bls_aud["schema_mismatches"], [])
            self.assertAlmostEqual(bls_parsed["LNS14000000"]["2026-06"], 4.2, places=6)
            _, bls_miss_aud = load_bls_direct_v1_json(bls_ok_p, ("LNS14000000", "NO_SUCH_SERIES"), return_audit=True)
            self.assertTrue(any("missing_seriesID:NO_SUCH_SERIES" in x for x in bls_miss_aud["schema_mismatches"]))

            # 5. End-to-end build_stage2_macro_monthly_panel verifying RIFLGFCM03_N.M CMT, EURO IMF, & BLS overlap
            s2 = td / "stage2_measures"
            s4m = td / "stage4_macro"
            s4a = td / "stage4_academic"
            s2.mkdir(); s4m.mkdir(); s4a.mkdir()
            for zname in (
                "bis_WS_LONG_CPI_csv_col.zip", "bis_WS_XRU_csv_col.zip", "bis_WS_CBPOL_csv_col.zip",
                "bis_WS_TC_csv_col.zip", "bis_WS_CREDIT_GAP_csv_col.zip", "bis_WS_DSR_csv_col.zip",
                "bis_WS_EER_csv_col.zip", "bis_WS_SPP_csv_col.zip",
            ):
                with zipfile.ZipFile(s2 / zname, "w") as zf:
                    zf.writestr("data.csv", "REF_AREA,FREQ,UNIT_MEASURE,COLLECTION,TC_BORROWERS,TC_LENDERS,VALUATION,UNIT_TYPE,TC_ADJUST,CG_DTYPE,DSR_BORROWERS,EER_TYPE,EER_BASKET,VALUE,2024-01,2024-Q1\n")
            for jname in (
                "imf_weo_PPPEX.json", "imf_weo_GGXWDG_NGDP.json", "imf_weo_NGDP_RPCH.json",
                "imf_weo_BCA_NGDPD.json", "imf_weo_LUR.json", "imf_weo_NGDPDPC.json",
                "imf_weo_PPPPC.json", "imf_weo_GGR_G01_GDP_PT.json", "imf_weo_GGXCNL_NGDP.json",
                "imf_Privatedebt_all.json", "imf_HH_ALL.json", "imf_NFC_ALL.json",
            ):
                (s2 / jname).write_text("{}", encoding="utf-8")
            (s2 / "imf_weo_PCPIPCH.json").write_text(json.dumps({"values": {"PCPIPCH": {"EURO": {"2024": 2.4}, "USA": {"2024": 2.9}}}}), encoding="utf-8")
            (s2 / "dbnomics_bls_unemp.json").write_text(json.dumps({"series": {"docs": [{"series_code": "LNS14000000", "period": ["2024-01"], "value": [3.7]}]}}), encoding="utf-8")
            with zipfile.ZipFile(s4m / "fed_ddp_H15.zip", "w") as zf:
                zf.writestr(
                    "H15_data.xml",
                    '<?xml version="1.0" encoding="UTF-8"?>'
                    '<DataSet>'
                    '<Series SERIES_NAME="RIFLGFCM03_N.M"><Obs TIME_PERIOD="2024-01" OBS_VALUE="5.45" OBS_STATUS="A"/></Series>'
                    '<Series SERIES_NAME="RIFSGFSM03_N.M"><Obs TIME_PERIOD="2024-01" OBS_VALUE="9.99" OBS_STATUS="A"/></Series>'
                    '</DataSet>',
                )
            shutil.copy2(bls_ok_p, s4m / "bls_direct_2017_2026.json")
            _, mlook, ctx_meta = build_stage2_macro_monthly_panel(s2, ["2024-01", "2026-06"], stage4_macro_dir=s4m, stage4_academic_dir=s4a)
            self.assertAlmostEqual(float(mlook[("XM", "2024-01")]["imf_cpi_annual_pct"]), 2.4, places=4)
            self.assertAlmostEqual(float(mlook[("US", "2024-01")]["us_3m_tbill_yield"]), 5.45, places=4)
            self.assertAlmostEqual(float(mlook[("US", "2026-06")]["us_unemp_rate"]), 4.2, places=4)
            ov = ctx_meta["parser_schema_audit"]["bls_direct_vs_dbnomics_overlap"]
            self.assertAlmostEqual(ov["LNS14000000"]["max_abs_diff"], 0.0, places=6)

            # Inject >0.35 pp drift on LNS14000000 and verify fail-closed detection
            (s2 / "dbnomics_bls_unemp.json").write_text(json.dumps({"series": {"docs": [{"series_code": "LNS14000000", "period": ["2024-01"], "value": [2.0]}]}}), encoding="utf-8")
            _, _, ctx_drift = build_stage2_macro_monthly_panel(s2, ["2024-01"], stage4_macro_dir=s4m, stage4_academic_dir=s4a)
            self.assertTrue(any("overlap_abs_diff" in x for x in ctx_drift["parser_schema_audit"]["macro_schema_mismatches"]))

    def test_allocation_quota_stopping_dp_kish_frame_eff_n_and_eb_sh(self):
        from core.precollection_and_ablation_diagnostics import (
            _compute_kish_from_stratum_counts,
            compute_adaptive_quota_stopping_distribution,
            compute_plan53_empirical_bayes_sh_allocation,
        )

        # 1. Exact DP under used + 2 <= daily_cap stops at 23 (never 24!) for n_queued=24, p_split=0
        dp0 = compute_adaptive_quota_stopping_distribution(24, 0.0, daily_cap=24)
        self.assertEqual(dp0["max_k_zero_splits"], 23)
        self.assertAlmostEqual(dp0["expected_k"], 23.0, places=4)
        self.assertEqual(dp0["prob_all_queued_fit"], 0.0)
        self.assertAlmostEqual(sum(dp0["k_pmf"].values()), 1.0, places=6)

        dp18 = compute_adaptive_quota_stopping_distribution(18, 0.5, daily_cap=24)
        self.assertEqual(dp18["min_feasible_k"], 12)
        self.assertAlmostEqual(sum(dp18["k_pmf"].values()), 1.0, places=6)
        self.assertTrue(0.0 < dp18["prob_all_queued_fit"] < 1.0)
        self.assertTrue(12.0 <= dp18["expected_k"] <= 18.0)

        # 2. Pool-aware Kish n_eff
        kish = _compute_kish_from_stratum_counts({"S1": 10}, {"S1": 20, "S2": 80})
        self.assertAlmostEqual(kish["n_eff_kish"], 10.0, places=6)
        self.assertAlmostEqual(kish["covered_pool_share"], 0.2, places=6)
        self.assertAlmostEqual(kish["uncovered_pool_share"], 0.8, places=6)
        self.assertAlmostEqual(kish["frame_effective_n"], 2.0, places=6)

        # 3. Empirical Bayes S_h allocation shrinks singleton strata to grand median
        rows = [
            {"sampling_stratum_id": "S_LO", "entity_id": "E1", "m_direction": "0.01", "w_gap": "0.05"},
            {"sampling_stratum_id": "S_LO", "entity_id": "E2", "m_direction": "0.02", "w_gap": "0.06"},
            {"sampling_stratum_id": "S_HI", "entity_id": "E3", "m_direction": "-0.10", "w_gap": "0.02"},
            {"sampling_stratum_id": "S_HI", "entity_id": "E4", "m_direction": "0.20", "w_gap": "0.32"},
            {"sampling_stratum_id": "S_SINGLE", "entity_id": "E5", "m_direction": "0.05", "w_gap": "0.10"},
        ]
        pool = {"S_LO": 100, "S_HI": 50, "S_SINGLE": 30}
        eb = compute_plan53_empirical_bayes_sh_allocation(rows, pool, shrinkage_kappa=5.0, alphas=(0.5,))
        self.assertEqual(eb["n_strata_with_ge2_obs"], 2)
        self.assertGreater(eb["dispersion_ratio_max_over_min"], 1.0)
        self.assertAlmostEqual(eb["stratum_dispersion"]["S_SINGLE"]["s_eb"], eb["grand_median_s_raw"], places=6)
        a05 = eb["allocation_by_alpha"]["alpha_0.5"]
        self.assertAlmostEqual(a05["us_target_share_eb_sh"] + a05["tw_target_share_eb_sh"], 1.0, places=6)

    def test_compare_data_quality_metrics_catches_regression_and_accepts_documented_artifact_fix(self):
        from core.source_mapping_and_sanity_audit import compare_data_quality_metrics

        def _make_audit(*, roa_q1=0.60, pf_q3=0.50, spread_roa=20.0, min_roa=40.0, xm_imf=8, locked=0, us3m_m=971, yc_m=884):
            return {
                "safety_invariants": {
                    "locked_test_rows_total": locked,
                    "lookahead_violations_total": 0,
                    "sec_optionb_filing_lag_violations": 0,
                    "tier1_mask_violations_total": 0,
                    "tier1_mask_contract_violations": 0,
                    "macro_schema_mismatch_count": 0,
                },
                "macro_coverage_and_freshness": {
                    "xm_imf_populated_indicators": xm_imf,
                    "oecd_cli_economies_with_data_count": 6,
                    "gpr_home_country_non_null_months_by_iso2": {"US": 100},
                    "macro_non_null_months": {
                        "oecd_cli_index": 3000,
                        "us_unemp_rate": 300,
                        "us_payrolls_12m_pct": 300,
                        "us_core_cpi_12m_pct": 300,
                        "us_3m_tbill_yield": us3m_m,
                        "us_yield_curve_10y_3m": yc_m,
                    },
                    "latest_populated_month": {"us_unemp_rate": "2026-11"},
                },
                "sec_dei_shadow_diagnostics": {
                    "us_q3_h1_calendar_month_spread": {"roa": {"spread_pp": spread_roa, "min_pct": min_roa}},
                },
                "plan_section6_completeness": {
                    q: {
                        "n_rows_h1": 100,
                        "n_rows_all_horizons": 300,
                        "n_companies_h1": 10,
                        "n_companies_all_horizons": 10,
                        "share_h1": {"roa": roa_q1, "real_2025_usd_public_float": pf_q3 if q == "Q3_18" else 0.2},
                        "share_all_horizons": {"roa": roa_q1, "real_2025_usd_public_float": pf_q3 if q == "Q3_18" else 0.2},
                        "share_h1_us": {"roa": roa_q1, "real_2025_usd_public_float": pf_q3 if q == "Q3_18" else 0.2},
                        "share_h1_tw": {"roa": roa_q1, "real_2025_usd_public_float": 0.0},
                    }
                    for q in ("Q1_18", "Q1_22", "Q3_18", "Q3_22")
                },
                "open_q1_h1_23_families": {"profitability": {"n_companies_h1": 25, "n_eff_h1_3a": 12.0, "frame_effective_n_h1_3a": 14.0}},
                "families_ge_30_count": 10,
            }

        before = _make_audit(roa_q1=0.60, pf_q3=0.50, spread_roa=70.0, min_roa=15.0, xm_imf=0)
        after_good = _make_audit(roa_q1=0.80, pf_q3=0.65, spread_roa=10.0, min_roa=70.0, xm_imf=8)
        res_good = compare_data_quality_metrics(before, after_good)
        self.assertTrue(res_good["all_valid_metrics_better_or_equal"])
        self.assertEqual(res_good["regressions"], [])

        after_reg = _make_audit(roa_q1=0.55, pf_q3=0.65, spread_roa=10.0, min_roa=70.0, xm_imf=8)
        res_reg = compare_data_quality_metrics(before, after_reg)
        self.assertFalse(res_reg["all_valid_metrics_better_or_equal"])
        self.assertTrue(any(r["metric"] == "quad.Q1_18.share_h1.roa" for r in res_reg["regressions"]))

        after_art = _make_audit(roa_q1=0.80, pf_q3=0.40, spread_roa=10.0, min_roa=70.0, xm_imf=8)
        res_art_unflagged = compare_data_quality_metrics(before, after_art)
        self.assertFalse(res_art_unflagged["all_valid_metrics_better_or_equal"])
        res_art_flagged = compare_data_quality_metrics(
            before,
            after_art,
            documented_bug_artifact_fixes={
                "quad.Q3_18.share_h1.real_2025_usd_public_float": "DEI bug-artifact fix",
                "quad.Q3_18.share_all_horizons.real_2025_usd_public_float": "DEI bug-artifact fix",
                "quad.Q3_18.share_h1_us.real_2025_usd_public_float": "DEI bug-artifact fix",
            },
        )
        self.assertTrue(res_art_flagged["all_valid_metrics_better_or_equal"])
        self.assertEqual(res_art_flagged["summary_counts"]["DOCUMENTED_BUG_ARTIFACT_CORRECTION"], 3)

        # All macro_non_null_months keys checked: dropping us_3m_tbill_yield fails unless explicitly documented
        after_3m = _make_audit(roa_q1=0.80, pf_q3=0.65, spread_roa=10.0, min_roa=70.0, xm_imf=8, us3m_m=543, yc_m=543)
        res_3m_unflagged = compare_data_quality_metrics(before, after_3m)
        self.assertFalse(res_3m_unflagged["all_valid_metrics_better_or_equal"])
        self.assertIn("macro.non_null_months.us_3m_tbill_yield", {r["metric"] for r in res_3m_unflagged["regressions"]})
        self.assertIn("macro.non_null_months.us_yield_curve_10y_3m", {r["metric"] for r in res_3m_unflagged["regressions"]})
        res_3m_flagged = compare_data_quality_metrics(
            before,
            after_3m,
            documented_bug_artifact_fixes={
                "macro.non_null_months.us_3m_tbill_yield": "CODE-MACRO-US3M-BASIS-SPLICE fix",
                "macro.non_null_months.us_yield_curve_10y_3m": "CODE-MACRO-US3M-BASIS-SPLICE fix",
            },
        )
        self.assertTrue(res_3m_flagged["all_valid_metrics_better_or_equal"])
        self.assertEqual(res_3m_flagged["summary_counts"]["DOCUMENTED_BUG_ARTIFACT_CORRECTION"], 2)

    def test_audit_tier1_mask_vs_tier2_causal_lookahead_simulated(self):
        import tempfile
        from core.paths import build_project_paths
        from core.source_mapping_and_sanity_audit import audit_raw_to_aligned_data_integrity
        from stages.stage3_align import (
            ALIGNED_TIER1_COLUMNS,
            ALIGNED_TIER2_COLUMNS,
            ENTRIES_MONTHLY_COLUMNS,
            MACRO_PANEL_COLUMNS,
            SEC_FUNDAMENTALS_COLUMNS,
        )

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            adir = td / "sim_aligned"
            adir.mkdir()
            (adir / "entries_monthly.tsv").write_text("\t".join(ENTRIES_MONTHLY_COLUMNS) + "\n", encoding="utf-8")
            (adir / "macro_monthly_panel.tsv").write_text("\t".join(MACRO_PANEL_COLUMNS) + "\n", encoding="utf-8")
            (adir / "sec_fundamentals_train.tsv").write_text("\t".join(SEC_FUNDAMENTALS_COLUMNS) + "\n", encoding="utf-8")

            def _write_t1_t2(t1_rows, t2_rows):
                with open(adir / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                    w.writeheader()
                    for r in t1_rows:
                        w.writerow({c: r.get(c, "") for c in ALIGNED_TIER1_COLUMNS})
                with open(adir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                    w.writeheader()
                    for r in t2_rows:
                        w.writerow({c: r.get(c, "") for c in ALIGNED_TIER2_COLUMNS})

            # Valid Tier 1 covering row (2018-01 covered by 2018-12 within cutoff) + valid post-cutoff masked row
            _write_t1_t2(
                [
                    {
                        "entity_id": "SIM_01", "side": "train_company", "month": "2018-01",
                        "cutoff_2018_role": "in_cutoff_train_months", "macro_input_period_end": "2018-12",
                        "macro_tier1_masked_2018": "no", "macro_tier1_masked_2022": "no",
                        "fund_tier1_masked_2018": "no", "fund_tier1_masked_2022": "no",
                    },
                    {
                        "entity_id": "SIM_01", "side": "train_company", "month": "2018-11",
                        "cutoff_2018_role": "in_cutoff_train_months", "fund_input_period_end": "2019-02",
                        "macro_tier1_masked_2018": "no", "macro_tier1_masked_2022": "no",
                        "fund_tier1_masked_2018": "period_ends_after_cutoff", "fund_tier1_masked_2022": "no",
                    },
                ],
                [
                    {
                        "entity_id": "SIM_01", "side": "train_company", "buy_month": "2018-11", "horizon_months": "1",
                        "target_status": "observed_full_month", "fund_input_period_end": "2018-11", "macro_input_period_end": "2018-10",
                    }
                ],
            )
            ok_aud = audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)
            self.assertEqual(ok_aud["safety_invariants"]["lookahead_violations_total"], 0)
            self.assertEqual(ok_aud["safety_invariants"]["tier1_mask_violations_total"], 0)
            self.assertEqual(ok_aud["safety_invariants"]["tier1_cutoff_masked_rows_2018"], 1)
            q1_s = ok_aud["plan_section6_completeness"]["Q1_18"]["share_h1"]
            self.assertNotIn("us_3m_tbill_yield", q1_s)
            self.assertIn("us_yield_curve_10y_3m", q1_s)
            self.assertIn("us_10y_cmt_yield", q1_s)
            self.assertEqual(set(q1_s) - set(ALIGNED_TIER2_COLUMNS), set())

            # Unmasked post-cutoff Tier 1 row must trigger tier1_mask_violations_total, and Tier 2 lookahead must trigger lookahead_violations_total
            _write_t1_t2(
                [
                    {
                        "entity_id": "SIM_01", "side": "train_company", "month": "2018-11",
                        "fund_input_period_end": "2019-02", "fund_tier1_masked_2018": "no",
                    }
                ],
                [
                    {
                        "entity_id": "SIM_01", "side": "train_company", "buy_month": "2018-11", "horizon_months": "1",
                        "target_status": "observed_full_month", "fund_input_period_end": "2018-12", "macro_input_period_end": "2018-11",
                    }
                ],
            )
            bad_aud = audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)
            self.assertEqual(bad_aud["safety_invariants"]["tier1_mask_violations_total"], 1)
            self.assertEqual(bad_aud["safety_invariants"]["lookahead_violations_total"], 1)


class TestOptionARegressionFixes(unittest.TestCase):
    """Simulated regression tests verifying Option A pipeline fixes #1-#11 on made-up fixtures (zero network, zero real raw data)."""

    def test_fix1_fix2_pit_shares_filed_date_and_bidirectional_causal_splits(self):
        from stages.stage3_align import SEC_FUNDAMENTALS_COLUMNS

        self.assertIn("shares_filed_date", SEC_FUNDAMENTALS_COLUMNS)
        self.assertEqual(
            SEC_FUNDAMENTALS_COLUMNS.index("shares_filed_date"),
            SEC_FUNDAMENTALS_COLUMNS.index("filed_date") + 1,
        )

        # Reverse-chronological JSON where late amended 10-K share restatement appears BEFORE earlier PIT 10-Q/DEI filing
        cf_doc = {
            "entityName": "SIMULATED SHARES CO",
            "facts": {
                "us-gaap": {
                    "Assets": {
                        "units": {
                            "USD": [
                                {"end": "2020-06-30", "val": 5000.0, "form": "10-Q", "filed": "2020-11-10", "fy": 2020, "fp": "Q2"},
                            ]
                        }
                    },
                    "CommonStockSharesOutstanding": {
                        "units": {
                            "shares": [
                                {"end": "2020-06-30", "val": 400.0, "form": "10-Q", "filed": "2021-03-01", "fy": 2020, "fp": "Q2"},
                            ]
                        }
                    },
                },
                "dei": {
                    "EntityCommonStockSharesOutstanding": {
                        "units": {
                            "shares": [
                                {"end": "2020-06-30", "val": 100.0, "form": "10-Q", "filed": "2020-07-31", "fy": 2020, "fp": "Q2"},
                            ]
                        }
                    }
                },
            },
        }
        splits = [("2020-08-15", 4.0)]
        recs, _, _ = parse_sec_companyfacts_for_entity("SIM_FIX_1", "0000900001", cf_doc, us_split_events=splits, return_audit=True)
        q2 = next(r for r in recs if r["period_end"] == "2020-06-30" and r["record_kind"] == "core_statement")
        self.assertEqual(q2["filed_date"], "2020-11-10")
        self.assertEqual(q2["shares_filed_date"], "2020-07-31")
        self.assertAlmostEqual(float(q2["shares_outstanding"]), 100.0, places=6)

        # Option B share selection (mode='tier2_option_b') uses shares_filed_date independently of bucket filed_date
        pick_q2 = _select_latest_shares_fundamental(recs, "2020-07", mode="tier2_option_b")
        self.assertIsNotNone(pick_q2)
        self.assertEqual(pick_q2["period_end"], "2020-06-30")
        early_sh = dict(q2, period_end="2020-03-31", period_end_month="2020-03", filed_date="2020-04-15", shares_filed_date="2020-04-15")
        late_sh = dict(q2, period_end="2020-06-30", period_end_month="2020-06", shares_filed_date="2020-09-01")
        pick_pit = _select_latest_shares_fundamental([early_sh, late_sh], "2020-08", mode="tier2_option_b")
        self.assertIsNotNone(pick_pit)
        self.assertEqual(pick_pit["period_end"], "2020-03-31")

        # #1b Same-period_end valid primary 20-F beats comparative 6-K scale-anomaly, while newer period_end scale-anomaly still fails closed (DEF-21)
        f20_ok = {"period_end": "2022-12-31", "period_end_month": "2022-12", "form": "20-F", "filed_date": "2023-03-01", "shares_filed_date": "2023-03-01", "flow_duration_basis": "12m_annual", "shares_outstanding": "100.0", "incalculable_reason": ""}
        s6k_same_anom = {"period_end": "2022-12-31", "period_end_month": "2022-12", "form": "6-K", "filed_date": "2023-05-01", "shares_filed_date": "2023-05-01", "flow_duration_basis": "none_instant", "shares_outstanding": "", "incalculable_reason": "sec_xbrl_shares_scale_anomaly"}
        s6k_newer_anom = {"period_end": "2023-06-30", "period_end_month": "2023-06", "form": "6-K", "filed_date": "2023-08-01", "shares_filed_date": "2023-08-01", "flow_duration_basis": "3m_only_no_ttm", "shares_outstanding": "", "incalculable_reason": "sec_xbrl_shares_scale_anomaly"}
        pick_same = _select_latest_shares_fundamental([f20_ok, s6k_same_anom], "2023-06", mode="tier2_option_b")
        self.assertIsNotNone(pick_same)
        self.assertEqual(pick_same["form"], "20-F")
        self.assertEqual(pick_same["shares_outstanding"], "100.0")
        pick_newer = _select_latest_shares_fundamental([f20_ok, s6k_same_anom, s6k_newer_anom], "2023-09", mode="tier2_option_b")
        self.assertIsNotNone(pick_newer)
        self.assertEqual(pick_newer["period_end"], "2023-06-30")
        self.assertIn("sec_xbrl_shares_scale_anomaly", pick_newer["incalculable_reason"])

        # Reverse un-adjustment when covering interval spans split (2020-08-31 > split 2020-08-15 > target 2020-07)
        sh_cov = {
            "period_end": "2020-08-31",
            "filed_date": "2020-09-05",
            "shares_filed_date": "2020-09-05",
            "shares_outstanding": "400.0",
            "record_kind": "core_statement",
        }
        adj_uncov, changed_uncov = _causal_split_adjusted_shares_at_month(sh_cov, "2020-07", [sh_cov], splits)
        self.assertTrue(changed_uncov)
        self.assertAlmostEqual(adj_uncov, 100.0, places=6)

        # Strip retroactive restatement on fallback row (period_end 2020-07-31, filed 2020-09-01 after 2020-08-15 split) at month 2020-06
        hist = [
            {"period_end": "2020-06-30", "filed_date": "2020-07-15", "shares_filed_date": "2020-07-15", "shares_outstanding": "100.0", "form": "10-Q", "record_kind": "core_statement"},
            {"period_end": "2020-07-31", "filed_date": "2020-09-01", "shares_filed_date": "2020-09-01", "shares_outstanding": "400.0", "form": "10-K", "record_kind": "core_statement"},
        ]
        adj_retro, changed_retro = _causal_split_adjusted_shares_at_month(hist[1], "2020-06", hist, splits)
        self.assertTrue(changed_retro)
        self.assertAlmostEqual(adj_retro, 100.0, places=6)

        # p_mult chaining + <15% small stock dividend (sf=1.05): distinguish already-restated vs un-restated rows
        chain_splits = [("2020-05-01", 2.0), ("2020-07-01", 1.05)]
        r_prev = {"period_end": "2020-03-31", "filed_date": "2020-04-15", "shares_filed_date": "2020-04-15", "shares_outstanding": "100.0", "form": "10-Q", "record_kind": "core_statement"}
        r_restated = {"period_end": "2020-06-30", "filed_date": "2020-07-10", "shares_filed_date": "2020-07-10", "shares_outstanding": "210.0", "form": "10-Q", "record_kind": "core_statement"}
        r_unadj = {"period_end": "2020-06-30", "filed_date": "2020-07-10", "shares_filed_date": "2020-07-10", "shares_outstanding": "200.0", "form": "10-Q", "record_kind": "core_statement"}
        val_rest, ch_rest = _causal_split_adjusted_shares_at_month(r_restated, "2020-07", [r_prev, r_restated], chain_splits)
        val_unadj, ch_unadj = _causal_split_adjusted_shares_at_month(r_unadj, "2020-07", [r_prev, r_unadj], chain_splits)
        self.assertFalse(ch_rest)
        self.assertAlmostEqual(val_rest, 210.0, places=6)
        self.assertTrue(ch_unadj)
        self.assertAlmostEqual(val_unadj, 210.0, places=6)

    def test_fix3_dual_corroborated_unit_typo_vs_split_and_nci(self):
        from stages.stage3_align import resolve_sec_shares_scale_anomalies

        def _mk_b(end_dt, fb, cands, ni=10.0, eps=0.10, cur="USD"):
            return (
                (end_dt, fb),
                {
                    "filed_date": cands[0][1] if len(cands[0]) == 4 else cands[0][2],
                    "values": {"assets": 1000.0, "net_income": ni, "eps_diluted": eps, "shares_outstanding": cands[0][-1]},
                    "priorities": {"shares_outstanding": 0},
                    "tags": {"shares_outstanding": cands[0][3] if len(cands[0]) == 4 else cands[0][5]},
                    "shares_candidates": cands,
                    "currency": cur,
                },
            )

        # Case A: 10x unit typo with same-bucket sane alternative -> selects sane candidate
        items_a = [
            _mk_b("2020-03-31", "quarterly", [(0, "2020-04-15", 100.0, "tagA")]),
            _mk_b("2020-06-30", "quarterly", [(0, "2020-07-15", 1000.0, "tagA"), (1, "2020-07-15", 100.0, "tagB")]),
        ]
        resolve_sec_shares_scale_anomalies(items_a)
        self.assertFalse(items_a[1][1]["shares_scale_anomaly"])
        self.assertAlmostEqual(items_a[1][1]["values"]["shares_outstanding"], 100.0, places=6)

        # Case B: Sole 10x typo contradicted by both prior_valid and NI/EPS -> flagged anomaly
        items_b = [
            _mk_b("2020-03-31", "quarterly", [(0, "2020-04-15", 100.0, "tagA")]),
            _mk_b("2020-06-30", "quarterly", [(0, "2020-07-15", 1000.0, "tagA")], ni=10.0, eps=0.10),
        ]
        resolve_sec_shares_scale_anomalies(items_b)
        self.assertTrue(items_b[1][1]["shares_scale_anomaly"])
        self.assertIsNone(items_b[1][1]["values"]["shares_outstanding"])

        # Case C: 30x real split + 36x NCI NI/EPS distortion must NOT false-trigger
        items_c = [
            _mk_b("2020-03-31", "quarterly", [(0, "2020-04-15", 100.0, "tagA")], ni=10.0, eps=0.10),
            _mk_b("2020-06-30", "quarterly", [(0, "2020-07-15", 3000.0, "tagA")], ni=300.0, eps=0.10),
            _mk_b("2020-09-30", "quarterly", [(0, "2020-10-15", 3060.0, "tagA")], ni=11016.0, eps=0.10),  # 36x NCI spread vs shares
        ]
        resolve_sec_shares_scale_anomalies(items_c, us_split_events=[("2020-05-15", 30.0)])
        self.assertFalse(items_c[1][1]["shares_scale_anomaly"])
        self.assertAlmostEqual(items_c[1][1]["values"]["shares_outstanding"], 3000.0, places=6)
        self.assertFalse(items_c[2][1]["shares_scale_anomaly"])
        self.assertAlmostEqual(items_c[2][1]["values"]["shares_outstanding"], 3060.0, places=6)

    def test_fix4_fix5_fix6_fix7_macro_option_b_bls_causal_imf_and_h15_spreads(self):
        from core.deflation_stability import expand_annual_index_to_monthly_causal
        from stages.stage3_align import build_stage2_macro_monthly_panel

        # Causal annual IMF expansion respects max_year and uses completed year Y-1 for Jan..Nov, Y for Dec
        ann = {2024: 100.0, 2025: 103.0, 2026: 106.0, 2027: 199.0}
        m_causal = expand_annual_index_to_monthly_causal(ann, start_ym="2025-11", end_ym="2026-12", max_year=2026)
        self.assertAlmostEqual(m_causal["2025-11"], 100.0, places=6)
        self.assertAlmostEqual(m_causal["2025-12"], 103.0, places=6)
        self.assertAlmostEqual(m_causal["2026-11"], 103.0, places=6)
        self.assertAlmostEqual(m_causal["2026-12"], 106.0, places=6)
        r_caus = compute_tiered_real_2025_usd(
            100.0,
            currency="USD",
            month="2026-11",
            target_quantity_class="tradable_financial_level",
            imf_cpi_monthly_interp=m_causal["2026-11"],
            imf_cpi_base_2025=103.0,
            imf_method_suffix="causal",
        )
        self.assertEqual(r_caus["deflation_method_flag"], "usd_imf_weo_cpi_causal_2025")

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            s2 = tp / "s2"
            s4m = tp / "s4m"
            s2.mkdir(parents=True)
            s4m.mkdir(parents=True)

            # Minimal BIS zips; WS_LONG_CPI spans 2017-01..2026-10 (omitting 2026-11 so BLS splice fills it)
            months_bis = []
            y, m = 2017, 1
            while (y, m) <= (2026, 10):
                months_bis.append(f"{y:04d}-{m:02d}")
                m += 1
                if m > 12:
                    y, m = y + 1, 1
            bis_hdr = ["REF_AREA", "FREQ", "UNIT_MEASURE", *months_bis]
            bis_vals = [100.0 + 0.2 * i for i in range(len(months_bis))]
            with zipfile.ZipFile(s2 / "bis_WS_LONG_CPI_csv_col.zip", "w") as zf:
                zf.writestr("data.csv", ",".join(bis_hdr) + "\n" + ",".join(["US", "M", "628"] + [f"{v:.4f}" for v in bis_vals]) + "\n")
            with zipfile.ZipFile(s2 / "bis_WS_CBPOL_csv_col.zip", "w") as zf:
                zf.writestr("data.csv", "REF_AREA,FREQ,1970-01,1981-08,1981-09\nUS,M,8.98,17.82,15.87\n")
            for zname in (
                "bis_WS_XRU_csv_col.zip",
                "bis_WS_TC_csv_col.zip",
                "bis_WS_CREDIT_GAP_csv_col.zip",
                "bis_WS_DSR_csv_col.zip",
                "bis_WS_EER_csv_col.zip",
                "bis_WS_SPP_csv_col.zip",
            ):
                with zipfile.ZipFile(s2 / zname, "w") as zf:
                    zf.writestr("data.csv", "REF_AREA,BORROWERS_CTY,FREQ,COLLECTION,UNIT_MEASURE,TC_BORROWERS,TC_LENDERS,VALUATION,UNIT_TYPE,TC_ADJUST,CG_DTYPE,DSR_BORROWERS,EER_TYPE,EER_BASKET,VALUE,2020-01,2020-Q1\n")

            # IMF PCPIPCH with forecast years beyond 2026
            (s2 / "imf_weo_PCPIPCH.json").write_text(
                json.dumps({"values": {"PCPIPCH": {"USA": {"2024": 3.0, "2025": 2.5, "2026": 2.4, "2027": 2.2}}}}),
                encoding="utf-8",
            )
            # BLS Direct API CUUR0000SA0 = 2.0 * BIS CPI on 2017-2024 overlap, plus 2026-11 = 248.0 -> spliced BIS = 124.0
            bls_series = []
            cuur_data = []
            for idx, ym in enumerate(months_bis):
                yr_s, mo_s = ym.split("-")
                cuur_data.append({"year": yr_s, "period": f"M{mo_s}", "value": f"{2.0 * bis_vals[idx]:.4f}"})
            cuur_data.append({"year": "2026", "period": "M11", "value": "248.0000"})
            bls_series.append({"seriesID": "CUUR0000SA0", "data": cuur_data})
            for extra_id, base_v in (("LNS14000000", "4.0"), ("CES0000000001", "150000"), ("CUSR0000SA0L1E", "300.0"), ("CUSR0000SA0", "305.0")):
                bls_series.append({"seriesID": extra_id, "data": [{"year": "2026", "period": "M11", "value": base_v}]})
            (s4m / "bls_direct_2017_2026.json").write_text(
                json.dumps({"status": "REQUEST_SUCCEEDED", "Results": {"series": bls_series}}),
                encoding="utf-8",
            )

            # Fed H.15 XML: CMT RIFLGFCM03_N.M absent in 1970-01/1981-08 (#7); discount RIFSGFSM03_N.M used for CP (#6)
            h15_xml = (
                "<Root>"
                "<Series SERIES_NAME='RIFSPFF_N.M'><Obs TIME_PERIOD='1970-01' OBS_VALUE='8.98'/><Obs TIME_PERIOD='1981-08' OBS_VALUE='17.82'/><Obs TIME_PERIOD='1981-09' OBS_VALUE='15.87'/><Obs TIME_PERIOD='2026-09' OBS_VALUE='4.10'/><Obs TIME_PERIOD='2026-11' OBS_VALUE='4.10'/></Series>"
                "<Series SERIES_NAME='RIFLGFCY10_N.M'><Obs TIME_PERIOD='1981-08' OBS_VALUE='14.94'/><Obs TIME_PERIOD='1981-09' OBS_VALUE='15.32'/><Obs TIME_PERIOD='2026-09' OBS_VALUE='4.20'/><Obs TIME_PERIOD='2026-11' OBS_VALUE='4.30'/></Series>"
                "<Series SERIES_NAME='RIFLGFCY02_N.M'><Obs TIME_PERIOD='2026-09' OBS_VALUE='3.80'/><Obs TIME_PERIOD='2026-11' OBS_VALUE='3.85'/></Series>"
                "<Series SERIES_NAME='RIFLGFCM03_N.M'><Obs TIME_PERIOD='1981-09' OBS_VALUE='14.95'/><Obs TIME_PERIOD='2026-09' OBS_VALUE='4.05'/><Obs TIME_PERIOD='2026-11' OBS_VALUE='4.05'/></Series>"
                "<Series SERIES_NAME='RIFSGFSM03_N.M'><Obs TIME_PERIOD='2026-09' OBS_VALUE='3.95'/><Obs TIME_PERIOD='2026-11' OBS_VALUE='3.95'/></Series>"
                "<Series SERIES_NAME='RIFSPPNAAD90_N.M'><Obs TIME_PERIOD='2026-09' OBS_VALUE='4.02'/></Series>"
                "<Series SERIES_NAME='RIFSPPFAAD90_N.M'><Obs TIME_PERIOD='2026-09' OBS_VALUE='4.01'/></Series>"
                "<Series SERIES_NAME='RIFSPBLP_N.M'><Obs TIME_PERIOD='2026-09' OBS_VALUE='7.50'/></Series>"
                "</Root>"
            )
            with zipfile.ZipFile(s4m / "fed_ddp_H15.zip", "w") as zf:
                zf.writestr("H15_data.xml", h15_xml)
            with zipfile.ZipFile(s4m / "fed_ddp_SLOOS.zip", "w") as zf:
                zf.writestr("SLOOS_data.xml", "<Root><Series SERIES_NAME='SUBLPDCILS_N.Q'><Obs TIME_PERIOD='2026-Q2' OBS_VALUE='12.5'/><Obs TIME_PERIOD='2026-Q3' OBS_VALUE='15.0'/></Series></Root>")
            with zipfile.ZipFile(s4m / "fed_ddp_DSR.zip", "w") as zf:
                zf.writestr("DSR_data.xml", "<Root><Series SERIES_NAME='DSR_RATIO'><Obs TIME_PERIOD='2026-Q2' OBS_VALUE='9.8'/></Series></Root>")

            _, macro_lookup, defl_ctx = build_stage2_macro_monthly_panel(
                s2,
                ["1970-01", "1981-08", "1981-09", "2026-06", "2026-09", "2026-11"],
                stage4_macro_dir=s4m,
            )
            self.assertNotIn("2027", str(sorted(defl_ctx["imf_cpi_monthly_causal"].get("US", {}))))
            self.assertEqual(macro_lookup[("US", "2026-11")]["deflation_tier"], "tier0_usd_native")
            self.assertAlmostEqual(defl_ctx["bis_cpi_by_iso2"]["US"]["2026-11"], 124.0, places=6)

            # Fix #6: discount-basis CP minus RIFSGFSM03_N.M (3.95), NOT CMT RIFLGFCM03_N.M (4.05 -> negative)
            self.assertAlmostEqual(float(macro_lookup[("US", "2026-09")]["us_cp_3m_nonfin_spread"]), 0.07, places=4)
            self.assertAlmostEqual(float(macro_lookup[("US", "2026-09")]["us_cp_3m_fin_spread"]), 0.06, places=4)
            self.assertAlmostEqual(float(macro_lookup[("US", "2026-09")]["us_prime_tbill_spread"]), 3.45, places=4)

            # Fix #7: no pre-1981-09 Fed Funds/cbpol splice in US home_short_rate / home_yield_curve
            self.assertEqual(macro_lookup[("US", "1970-01")]["home_short_rate"], "")
            self.assertEqual(macro_lookup[("US", "1981-08")]["home_short_rate"], "")
            self.assertEqual(macro_lookup[("US", "1981-08")]["home_yield_curve"], "")
            self.assertAlmostEqual(float(macro_lookup[("US", "1981-09")]["home_short_rate"]), 14.95, places=4)
            self.assertAlmostEqual(float(macro_lookup[("US", "1981-09")]["home_yield_curve"]), 0.37, places=4)

            # Fix #4: Option B independent 4Q lookback preserves 2026-06 DSR alongside 2026-09 SLOOS
            opt_b_row, _ = _select_macro_row_option_b(macro_lookup, "US", "2026-11")
            self.assertAlmostEqual(float(opt_b_row["us_sloos_ci_tightening"]), 15.0, places=4)
            self.assertAlmostEqual(float(opt_b_row["us_fed_dsr_pct"]), 9.8, places=4)

    def test_fix8_fix9_public_float_period_end_and_tier1_cutoff_mask(self):
        from stages.stage3_align import TIER1_MASK_FIRM_COLS, TIER1_MASK_MACRO_COLS, apply_tier1_cutoff_mask

        defl_ctx = {
            "bis_cpi_by_iso2": {"US": {"2020-06": 100.0, "2025-06": 200.0}},
            "bis_cpi_base_2025": {"US": 200.0},
            "imf_cpi_monthly": {"US": {"2020-06": 100.0, "2025-06": 200.0}},
            "imf_cpi_base_2025": {"US": 200.0},
            "imf_cpi_monthly_causal": {"US": {"2020-06": 100.0, "2025-06": 200.0}},
            "imf_cpi_base_2025_causal": {"US": 200.0},
            "bis_fx_by_iso2": {},
            "fixed_2025_fx": {"US": 1.0},
            "fixed_2025_ppp": {"US": 1.0},
            "us_cpi_base_2025": 200.0,
        }
        res = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="US",
            month="2025-06",
            er={"raw_close": 10.0, "volume": 100.0, "trade_value_local": 1000.0},
            f_row=None,
            f_ann=None,
            defl_ctx=defl_ctx,
            f_pub_float={"period_end_month": "2020-06", "public_float": "1000.0", "currency": "USD"},
            causal_deflation=True,
        )
        # Deflated from public_float's own 2020-06 period_end_month (1000 * 200/100 = 2000), NOT buy_month 2025-06 (1000)
        self.assertEqual(res["real_2025_usd_public_float"], "2000.00")

        # apply_tier1_cutoff_mask blanks only the flagged track for the targeted cutoff
        sample = {
            "month": "2018-11",
            "macro_tier1_masked_2018": "period_ends_after_cutoff",
            "fund_tier1_masked_2018": "no",
            "macro_tier1_masked_2022": "no",
            "fund_tier1_masked_2022": "period_ends_after_cutoff",
            TIER1_MASK_MACRO_COLS[0]: "4.5",
            TIER1_MASK_FIRM_COLS[0]: "1000.0",
        }
        m18 = apply_tier1_cutoff_mask(sample, "2018-12")
        self.assertEqual(m18[TIER1_MASK_MACRO_COLS[0]], "")
        self.assertEqual(m18[TIER1_MASK_FIRM_COLS[0]], "1000.0")
        m22 = apply_tier1_cutoff_mask(sample, "2022-12")
        self.assertEqual(m22[TIER1_MASK_MACRO_COLS[0]], "4.5")
        self.assertEqual(m22[TIER1_MASK_FIRM_COLS[0]], "")

    def test_fix10abcd_flow_margin_ttm_fpi_currency_continuity_and_10kt_transition(self):
        # #10b FPI continuity: prior FY23 HKD -> FY24 20-F reporting both full HKD and convenience USD stays HKD
        cf_fpi = {
            "entityName": "SIMULATED FPI CO",
            "facts": {
                "ifrs-full": {
                    "Assets": {
                        "units": {
                            "HKD": [
                                {"end": "2023-12-31", "val": 1000.0, "form": "20-F", "filed": "2024-04-20", "fy": 2023, "fp": "FY"},
                                {"end": "2024-12-31", "val": 1200.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"},
                            ],
                            "USD": [
                                {"end": "2024-12-31", "val": 154.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"},
                            ],
                        }
                    },
                    "Revenue": {
                        "units": {
                            "HKD": [
                                {"start": "2023-01-01", "end": "2023-12-31", "val": 500.0, "form": "20-F", "filed": "2024-04-20", "fy": 2023, "fp": "FY"},
                                {"start": "2024-01-01", "end": "2024-12-31", "val": 600.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"},
                            ],
                            "USD": [
                                {"start": "2024-01-01", "end": "2024-12-31", "val": 77.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"},
                            ],
                        }
                    },
                    "ProfitLoss": {
                        "units": {
                            "HKD": [
                                {"start": "2023-01-01", "end": "2023-12-31", "val": 80.0, "form": "20-F", "filed": "2024-04-20", "fy": 2023, "fp": "FY"},
                                {"start": "2024-01-01", "end": "2024-12-31", "val": 96.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"},
                            ],
                            "USD": [
                                {"start": "2024-01-01", "end": "2024-12-31", "val": 12.3, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"},
                            ],
                        }
                    },
                }
            },
        }
        fpi_recs, _, _ = parse_sec_companyfacts_for_entity("SIM_FPI_1", "0000900002", cf_fpi, return_audit=True)
        fy24 = next(r for r in fpi_recs if r["period_end"] == "2024-12-31")
        self.assertEqual(fy24["currency"], "HKD")
        self.assertAlmostEqual(float(fy24["assets"]), 1200.0, places=4)
        self.assertNotIn("currency_mismatch_in_ratio", fy24["incalculable_reason"])

        # #10c Mixed currency inside a single bucket flags currency_mismatch_in_ratio without cross-currency ratio math
        cf_mix = {
            "entityName": "SIMULATED MIXED CUR CO",
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"end": "2024-12-31", "val": 1000.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"}]}},
                    "Revenues": {"units": {"EUR": [{"start": "2024-01-01", "end": "2024-12-31", "val": 500.0, "form": "20-F", "filed": "2025-04-20", "fy": 2024, "fp": "FY"}]}},
                }
            },
        }
        mix_recs, _, _ = parse_sec_companyfacts_for_entity("SIM_MIX_1", "0000900003", cf_mix, return_audit=True)
        mix_fy = next(r for r in mix_recs if r["period_end"] == "2024-12-31")
        self.assertIn("currency_mismatch_in_ratio", mix_fy["incalculable_reason"])
        self.assertEqual(mix_fy["asset_turnover"], "")

        # #10d 10-KT transition filing (~90d): flow stays quarterly and companion instant BS shell merges cleanly (no flowless orphan)
        cf_10kt = {
            "entityName": "SIMULATED 10KT CO",
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"end": "2023-03-31", "val": 500.0, "form": "10-KT", "filed": "2023-06-15", "fy": 2023, "fp": "FY"}]}},
                    "Revenues": {"units": {"USD": [{"start": "2023-01-01", "end": "2023-03-31", "val": 150.0, "form": "10-KT", "filed": "2023-06-15", "fy": 2023, "fp": "FY"}]}},
                    "OperatingIncomeLoss": {"units": {"USD": [{"start": "2023-01-01", "end": "2023-03-31", "val": 30.0, "form": "10-KT", "filed": "2023-06-15", "fy": 2023, "fp": "FY"}]}},
                }
            },
        }
        kt_recs, _, _ = parse_sec_companyfacts_for_entity("SIM_10KT_1", "0000900004", cf_10kt, return_audit=True)
        self.assertEqual(len(kt_recs), 1)
        self.assertEqual(kt_recs[0]["form"], "10-KT")
        self.assertEqual(kt_recs[0]["period_start"], "2023-01-01")
        self.assertEqual(kt_recs[0]["flow_duration_basis"], "3m_only_no_ttm")
        self.assertAlmostEqual(float(kt_recs[0]["assets"]), 500.0, places=4)
        self.assertEqual(kt_recs[0]["operating_margin"], "")

        # #10d-1 _select_latest_annual_fundamental ignores short-period 10-KT transition row and picks prior 12m 10-K
        f_10k_12m = {"period_end": "2022-03-31", "period_end_month": "2022-03", "period_start": "2021-04-01", "filed_date": "2022-06-15", "form": "10-K", "flow_duration_basis": "12m_annual", "net_income": "120.0", "operating_margin": "0.15"}
        pick_ann = _select_latest_annual_fundamental([f_10k_12m, kt_recs[0]], "2023-07", mode="tier2_option_b")
        self.assertIsNotNone(pick_ann)
        self.assertEqual(pick_ann["form"], "10-K")
        self.assertEqual(pick_ann["flow_duration_basis"], "12m_annual")

        # #10d-2 Same-end-date 10-KT quarterly transition flow does NOT swallow separate 10-K dei:EntityPublicFloat
        cf_10kt_pf = {
            "entityName": "SIMULATED 10KT PF CO",
            "facts": {
                "us-gaap": {
                    "Revenues": {"units": {"USD": [{"start": "2022-10-01", "end": "2022-12-31", "val": 120.0, "form": "10-KT", "filed": "2023-03-01", "fy": 2022, "fp": "FY"}]}},
                },
                "dei": {
                    "EntityPublicFloat": {"units": {"USD": [{"end": "2022-12-31", "val": 900.0, "form": "10-K", "filed": "2023-03-01", "fy": 2022, "fp": "FY"}]}},
                },
            },
        }
        pf_kt_recs, _, _ = parse_sec_companyfacts_for_entity("SIM_10KT_PF", "0000900005", cf_10kt_pf, return_audit=True)
        self.assertEqual(len(pf_kt_recs), 2)
        self.assertTrue(any(r["record_kind"] == "dei_public_float" and r["form"] == "10-K" and float(r["public_float"]) == 900.0 for r in pf_kt_recs))

        # #10e Exact 0.0 footnote Revenues does not shadow positive SalesRevenueNet, while genuinely negative revenue is preserved
        cf_zero_rev = {
            "entityName": "SIMULATED ZERO REV SHADOW CO",
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [
                        {"end": "2021-12-31", "val": 10000.0, "form": "10-K", "filed": "2022-03-01", "fy": 2021, "fp": "FY"},
                        {"end": "2022-12-31", "val": 10000.0, "form": "10-K", "filed": "2023-03-01", "fy": 2022, "fp": "FY"},
                    ]}},
                    "Revenues": {"units": {"USD": [
                        {"start": "2021-01-01", "end": "2021-12-31", "val": 0.0, "form": "10-K", "filed": "2022-03-01", "fy": 2021, "fp": "FY"},
                        {"start": "2022-01-01", "end": "2022-12-31", "val": -2700.0, "form": "10-K", "filed": "2023-03-01", "fy": 2022, "fp": "FY"},
                    ]}},
                    "SalesRevenueNet": {"units": {"USD": [
                        {"start": "2021-01-01", "end": "2021-12-31", "val": 4500.0, "form": "10-K", "filed": "2022-03-01", "fy": 2021, "fp": "FY"},
                    ]}},
                    "OperatingIncomeLoss": {"units": {"USD": [
                        {"start": "2021-01-01", "end": "2021-12-31", "val": 450.0, "form": "10-K", "filed": "2022-03-01", "fy": 2021, "fp": "FY"},
                        {"start": "2022-01-01", "end": "2022-12-31", "val": -500.0, "form": "10-K", "filed": "2023-03-01", "fy": 2022, "fp": "FY"},
                    ]}},
                }
            },
        }
        zr_recs, _, _ = parse_sec_companyfacts_for_entity("SIM_ZREV_1", "0000900006", cf_zero_rev, return_audit=True)
        r21_z = next(r for r in zr_recs if r["period_end"] == "2021-12-31")
        r22_z = next(r for r in zr_recs if r["period_end"] == "2022-12-31")
        self.assertEqual(r21_z["xbrl_revenue_tag_used"], "us-gaap:SalesRevenueNet")
        self.assertAlmostEqual(float(r21_z["revenue"]), 4500.0, places=4)
        self.assertAlmostEqual(float(r21_z["operating_margin"]), 0.1, places=6)
        self.assertEqual(r22_z["xbrl_revenue_tag_used"], "us-gaap:Revenues")
        self.assertAlmostEqual(float(r22_z["revenue"]), -2700.0, places=4)
        self.assertIn("zero_or_neg_revenue", r22_z["incalculable_reason"])

        # #10a _compute_firm_metrics_at_month: standalone 3m f_row falls back to f_ann operating_margin instead of mixing horizons
        defl_min = {
            "bis_cpi_by_iso2": {"US": {"2024-03": 100.0}},
            "bis_cpi_base_2025": {"US": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "imf_cpi_monthly_causal": {},
            "imf_cpi_base_2025_causal": {},
            "bis_fx_by_iso2": {},
            "fixed_2025_fx": {"US": 1.0},
            "fixed_2025_ppp": {"US": 1.0},
            "us_cpi_base_2025": 100.0,
        }
        m_fb = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="US",
            month="2024-03",
            er={"raw_close": 10.0},
            f_row={"flow_duration_basis": "3m_only_no_ttm", "operating_margin": "0.100000", "period_end_month": "2023-03", "currency": "USD", "shares_outstanding": ""},
            f_ann={"flow_duration_basis": "12m_annual", "operating_margin": "0.250000", "period_end_month": "2022-12", "currency": "USD"},
            defl_ctx=defl_min,
        )
        self.assertEqual(m_fb["operating_margin"], "0.250000")

    def test_fix11_us8_aligned_families_and_plan53_eb_cost_floor30(self):
        from core.precollection_and_ablation_diagnostics import (
            compute_plan53_empirical_bayes_sh_allocation,
            count_us8_sec_aligned_families_in_window,
        )

        # 1) prof_n == 1 satisfies profitability; scale anomaly excluded from shares; currency_mismatch excluded from ann_core
        recs_ok = [{"record_kind": "core_statement", "form": "10-Q", "roa": "0.08", "incalculable_reason": ""}]
        self.assertEqual(count_us8_sec_aligned_families_in_window(recs_ok), 1)

        recs_anom = [
            {
                "record_kind": "core_statement",
                "form": "10-K",
                "equity": "100.0",
                "shares_outstanding": "5000000.0",
                "net_income": "10.0",
                "operating_cash_flow": "12.0",
                "capex": "3.0",
                "incalculable_reason": "sec_xbrl_shares_scale_anomaly;currency_mismatch_in_ratio",
            }
        ]
        self.assertEqual(count_us8_sec_aligned_families_in_window(recs_anom), 0)

        # 2) Plan 5.3 EB S_h custom cost + excess gain spread + constrained floor-30 math
        eb = compute_plan53_empirical_bayes_sh_allocation(
            q1_h1_rows=[],
            pool_counts_by_stratum={"TW1|exchange_group=TW|x": 100, "US1|exchange_group=US|y": 40},
            alphas=(0.5,),
            cost_by_stratum={"TW1|exchange_group=TW|x": 1.0, "US1|exchange_group=US|y": 4.0},
            excess_gain_spread_by_stratum={"TW1|exchange_group=TW|x": 2.0, "US1|exchange_group=US|y": 2.0},
            min_stratum_floor=30,
            total_budget=100,
        )
        self.assertEqual(eb["s_h_proxy_mode"], "plan53_excess_gain_spread")
        self.assertEqual(eb["cost_basis"], "supplied_empirical_per_stratum")
        fl = eb["allocation_by_alpha"]["alpha_0.5"]["floor30_constrained_allocation"]
        self.assertEqual(fl["min_budget_for_all_strata_floor"], 60)
        self.assertTrue(fl["budget_meets_all_floors"])
        self.assertEqual(fl["n_strata_meeting_floor30"], 2)


class TestPhase1AuditLocksAndGates(unittest.TestCase):
    """SIMULATED and MADE-UP unit tests for Phase 1 auditor, lock, registry, catalog, Stage 0 replay, Stage 3/4 guards, and Tier 1 masking."""

    def test_auditor_reservoir_and_zero_trust_locked_test_guards(self):
        from core.source_mapping_and_sanity_audit import (
            _append_bounded_quantile,
            audit_raw_to_aligned_data_integrity,
        )
        from stages.stage3_align import (
            ALIGNED_TIER1_COLUMNS,
            ALIGNED_TIER2_COLUMNS,
            ENTRIES_MONTHLY_COLUMNS,
            MACRO_PANEL_COLUMNS,
            SEC_FUNDAMENTALS_COLUMNS,
        )

        # 1. Reservoir sample over 200,000 monotonically increasing floats must represent tail too (not stuck at idx 0)
        samples = []
        for idx in range(1, 200_001):
            _append_bounded_quantile(samples, float(idx) / 200_000.0, idx, max_len=1_000)
        s_sorted = sorted(samples)
        q99 = s_sorted[int(0.99 * (len(s_sorted) - 1))]
        q01 = s_sorted[int(0.01 * (len(s_sorted) - 1))]
        self.assertGreater(q99, 0.96)
        self.assertLess(q01, 0.04)

        # 2. Forged train row matching entity_master_v1.tsv locked_test_company MUST trigger LockViolationError + Option-B lag check
        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            locks_dir = paths["processed_dir"] / "locks"
            locks_dir.mkdir(parents=True, exist_ok=True)
            with open(locks_dir / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["entity_id", "sampling_stratum_id", "side"], delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow({"entity_id": "SIM_TR_01", "sampling_stratum_id": "S00_very_complete", "side": "train_company"})
                w.writerow({"entity_id": "SIM_LK_01", "sampling_stratum_id": "S00_very_complete", "side": "locked_test_company"})

            adir = td / "isolated_aligned"
            adir.mkdir()
            # Intentionally create an invalid entries_monthly in live paths["processed_dir"] to prove adir does NOT fall back to it
            (paths["processed_dir"] / "entries_monthly.tsv").write_text("entity_id\tside\nSIM_LK_01\tlocked_test_company\n", encoding="utf-8")

            for fn, cols in (
                ("entries_monthly.tsv", ENTRIES_MONTHLY_COLUMNS),
                ("macro_monthly_panel.tsv", MACRO_PANEL_COLUMNS),
                ("sec_fundamentals_train.tsv", SEC_FUNDAMENTALS_COLUMNS),
                ("aligned_tier1_train.tsv", ALIGNED_TIER1_COLUMNS),
            ):
                (adir / fn).write_text("\t".join(cols) + "\n", encoding="utf-8")

            with open(adir / "sec_fundamentals_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(SEC_FUNDAMENTALS_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row = {c: "" for c in SEC_FUNDAMENTALS_COLUMNS}
                row.update({"entity_id": "SIM_TR_01", "period_end": "2018-12-31", "filed_date": "2019-03-01", "assets": "100.0"})
                w.writerow(row)
            with open(adir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row2 = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                row2.update({
                    "entity_id": "SIM_TR_01",
                    "jurisdiction_exchange": "US",
                    "side": "train_company",
                    "buy_month": "2018-12",
                    "horizon_months": "1",
                    "sell_month": "2019-01",
                    "target_status": "observed_full_month",
                    "fund_input_period_end": "2018-12",
                    "roa": "0.10",
                })
                w.writerow(row2)
            # Isolated adir MUST ignore live paths["processed_dir"]/entries_monthly.tsv AND detect SEC Option-B filing-lag violation
            aud = audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)
            self.assertGreaterEqual(aud["safety_invariants"]["sec_optionb_filing_lag_violations"], 1)

            # Adding forged side='train_company' row for SIM_LK_01 in sec_fundamentals_train.tsv MUST raise LockViolationError
            with open(adir / "sec_fundamentals_train.tsv", "a", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(SEC_FUNDAMENTALS_COLUMNS), delimiter="\t", lineterminator="\n")
                row_fk = {c: "" for c in SEC_FUNDAMENTALS_COLUMNS}
                row_fk.update({"entity_id": "SIM_LK_01", "period_end": "2018-12-31", "filed_date": "2019-03-01", "assets": "50.0"})
                w.writerow(row_fk)
            with self.assertRaises(LockViolationError):
                audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)

    def test_auditor_train_slice_labels_strict_q1_and_relative_paths(self):
        from core.source_mapping_and_sanity_audit import audit_raw_to_aligned_data_integrity
        from stages.stage3_align import (
            ALIGNED_TIER1_COLUMNS,
            ALIGNED_TIER2_COLUMNS,
            ENTRIES_MONTHLY_COLUMNS,
            MACRO_PANEL_COLUMNS,
            SEC_FUNDAMENTALS_COLUMNS,
        )

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            adir = paths["processed_dir"] / "aligned_base"
            adir.mkdir(parents=True)
            for fn, cols in (
                ("entries_monthly.tsv", ENTRIES_MONTHLY_COLUMNS),
                ("macro_monthly_panel.tsv", MACRO_PANEL_COLUMNS),
                ("sec_fundamentals_train.tsv", SEC_FUNDAMENTALS_COLUMNS),
                ("aligned_tier1_train.tsv", ALIGNED_TIER1_COLUMNS),
            ):
                (adir / fn).write_text("\t".join(cols) + "\n", encoding="utf-8")
            with open(adir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                # Crossing pair: buy_month=2018-12, sell_month=2019-01 MUST NOT count in Q1_18 open_q1_h1_23_families
                row.update({
                    "entity_id": "SIM_CROSS",
                    "jurisdiction_exchange": "TW",
                    "side": "train_company",
                    "sampling_stratum_id": "S01_a",
                    "buy_month": "2018-12",
                    "horizon_months": "1",
                    "sell_month": "2019-01",
                    "target_status": "observed_full_month",
                    "operating_margin": "0.1",
                    "roa": "0.05",
                    "book_to_market": "0.8",
                    "earnings_yield": "0.06",
                    "fcf_yield": "0.04",
                    "buyback_yield": "0.0",
                })
                w.writerow(row)
            aud = audit_raw_to_aligned_data_integrity(paths)
            self.assertEqual(set(aud["plan_section6_completeness"].keys()), {"Q1_18", "Q1_22", "Q3_18", "Q3_22"})
            self.assertEqual(aud["open_q1_h1_23_families"]["profitability"]["n_companies_h1"], 0)
            self.assertNotIn("/home/", aud["aligned_dir"])

    def test_auditor_contract_reverse_bijection_and_compare_unions(self):
        from core.source_mapping_and_sanity_audit import (
            CANONICAL_MEASURE_SOURCE_MAP,
            audit_measure_to_source_contract,
            compare_data_quality_metrics,
        )

        paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        dead_map = dict(CANONICAL_MEASURE_SOURCE_MAP)
        dead_map["ghost_unused_column"] = {
            **dead_map["roa"],
            "parser_symbol": "stages.stage3_align.nonexistent_symbol_xyz",
        }
        res_dead = audit_measure_to_source_contract(paths, check_disk_files=False, measure_source_map=dead_map)
        self.assertFalse(res_dead["schema_bijection_ok"])
        self.assertIn("ghost_unused_column", res_dead["dead_mapping_cols"])
        self.assertFalse(res_dead["parser_symbols_ok"])
        self.assertTrue(any("nonexistent_symbol_xyz" in s for s in res_dead["missing_parser_symbols"]))

        # Union check catches dropped keys and US Simpson collapse when TW improves
        b = {
            "safety_invariants": {"locked_test_rows_total": 0, "lookahead_violations_total": 0, "sec_optionb_filing_lag_violations": 0, "tier1_mask_violations_total": 0, "tier1_mask_contract_violations": 0, "macro_schema_mismatch_count": 0},
            "macro_coverage_and_freshness": {"xm_imf_populated_indicators": 8, "oecd_cli_economies_with_data_count": 10, "gpr_home_country_non_null_months_by_iso2": {"DE": 50}, "macro_non_null_months": {"us_unemp_rate": 300}, "latest_populated_month": {"us_unemp_rate": "2026-11"}},
            "sec_dei_shadow_diagnostics": {"us_q3_h1_calendar_month_spread": {"roa": {"spread_pp": 20.0, "min_pct": 50.0}}},
            "plan_section6_completeness": {"Q1_18": {"n_rows_h1": 100, "n_rows_all_horizons": 200, "n_companies_h1": 10, "n_companies_all_horizons": 10, "share_h1": {"roa": 0.5}, "share_all_horizons": {"roa": 0.5}, "share_h1_us": {"roa": 0.8}, "share_h1_tw": {"roa": 0.2}}},
            "open_q1_h1_23_families": {"profitability": {"n_companies_h1": 20, "n_eff_h1_3a": 10.0, "frame_effective_n_h1_3a": 12.0}},
            "families_ge_30_count": 5,
        }
        a_simpson = json.loads(json.dumps(b))
        a_simpson["plan_section6_completeness"]["Q1_18"]["share_h1"]["roa"] = 0.6
        a_simpson["plan_section6_completeness"]["Q1_18"]["share_h1_us"]["roa"] = 0.7
        a_simpson["plan_section6_completeness"]["Q1_18"]["share_h1_tw"]["roa"] = 0.5
        a_simpson["macro_coverage_and_freshness"]["latest_populated_month"]["us_unemp_rate"] = "2026-10"
        res_u = compare_data_quality_metrics(b, a_simpson)
        self.assertFalse(res_u["all_valid_metrics_better_or_equal"])
        reg_metrics = {r["metric"] for r in res_u["regressions"]}
        self.assertIn("quad.Q1_18.share_h1_us.roa", reg_metrics)
        self.assertIn("macro.latest_populated_month.us_unemp_rate", reg_metrics)

    def test_locks_top_level_protection_and_registry_rate_limits(self):
        from core.indexes import DOWNLOAD_INDEX_COLUMNS
        from core.locks import merge_frozen_gate1_with_addon_config
        from core.registry import check_daily_request_limit_available

        g_base = {"frozen": True, "custom_lock_tag": "L1", "decisions": {"a": 1, "sub": {"x": 10, "y": 20}}}
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(g_base, {"frozen": True, "decisions": {"a": 1}})
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(g_base, {"frozen": True, "custom_lock_tag": "BAD", "decisions": {"a": 1}})
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(g_base, {"frozen": False, "custom_lock_tag": "L1", "decisions": {"a": 1}})
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(g_base, {"custom_lock_tag": "L1", "decisions": {"a": 1}})
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(g_base, {"frozen": True, "custom_lock_tag": "L1", "decisions": ["bad"]})
        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config(g_base, ["bad"])
        m_sub = merge_frozen_gate1_with_addon_config(g_base, {"frozen": True, "custom_lock_tag": "L1", "decisions": {"sub": {"x": 10, "z": 30}}})
        self.assertEqual(m_sub["decisions"]["sub"], {"x": 10, "y": 20, "z": 30})
        with self.assertRaises(LockViolationError):
            validate_open_training_request([], feature_columns=[], tier="tier3")
        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "E1", "side": "train_company", "month": "2018-06", "sell_month": "2018-05"}],
                feature_columns=[],
                tier="tier2",
            )

        real_reg = load_source_registry(build_project_paths(find_repo_root(PIPELINE_DIR))["source_registry"])
        db_no_orig = check_data_fetch_allowed(real_reg["dbnomics"], will_write_raw_to_disk=True, origin_row=None)
        self.assertTrue(db_no_orig)
        self.assertEqual(check_data_fetch_allowed(real_reg["dbnomics"], will_write_raw_to_disk=True, origin_row=real_reg["bea"]), [])
        self.assertTrue(check_data_fetch_allowed(real_reg["dbnomics"], will_write_raw_to_disk=True, origin_row=real_reg["fred"]))
        bad_openfigi = dict(real_reg["openfigi"], min_pause_seconds="1.0")
        self.assertTrue(validate_registry_row(bad_openfigi))
        bad_nan = dict(real_reg["bea"], min_pause_seconds="nan")
        self.assertTrue(validate_registry_row(bad_nan))
        with tempfile.TemporaryDirectory() as td_q:
            idx_q = Path(td_q) / "Download index.tsv"
            with open(idx_q, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=DOWNLOAD_INDEX_COLUMNS, delimiter="\t", lineterminator="\n")
                w.writeheader()
                for i in range(25):
                    w.writerow({"source_id": "bls", "redacted_url": f"https://api.bls.gov/{i}", "requested_at": "2026-12-15 10:00:00 +0000", "http_status": "200", "bytes": "10", "sha256": "x", "relative_path": "r", "event_kind": "fetch", "replaces_sha256": "", "notes": ""})
            now_dt = datetime.datetime(2026, 12, 15, 12, 0, tzinfo=datetime.timezone.utc)
            self.assertTrue(check_daily_request_limit_available(real_reg["bls"], idx_q, now_utc=now_dt))
            self.assertEqual(check_daily_request_limit_available(real_reg["bea"], idx_q, now_utc=now_dt), "")

    def test_verify_pipeline_fail_closed_and_catalog_docstrings(self):
        from core.catalog import first_docstring_line, inspect_python_docstring
        from stages.stage0 import _compute_verify_pipeline_checks

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        with tempfile.TemporaryDirectory() as td_str:
            fake_root = Path(td_str)
            (fake_root / ".git").mkdir()
            f_paths = build_project_paths(fake_root)
            f_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            f_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            f_paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            f_paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())
            # Deliberately omit Data Sources.md & gate1_parameters_v2/v3 -> MUST fail closed (no __file__ fallback)
            chk = _compute_verify_pipeline_checks(f_paths, "20261211")
            self.assertFalse(chk["def13_g1_23_strict_bar_and_v2_lock_ok"])
            self.assertFalse(chk["option3a_v3_lock_and_s05_161_204_ok"])
            self.assertFalse(chk["source_registry_terms_bijection_ok"])
            self.assertFalse(chk["reference_lists_valid_ok"])

            bad_py = fake_root / "bad_syntax.py"
            bad_py.write_text("def oops(:\n    pass\n", encoding="utf-8")
            doc_l, err_s = inspect_python_docstring(bad_py)
            self.assertEqual(doc_l, "")
            self.assertTrue(err_s.startswith("syntax_error:"))
            self.assertEqual(first_docstring_line(bad_py), "")

    def test_verify_reproducible_claims_adaptive_splits_and_recycled_syms(self):
        from core.indexes import DOWNLOAD_INDEX_COLUMNS
        import verify_reproducible_claims as vrc

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            locks_d = paths["processed_dir"] / "locks"
            locks_d.mkdir(parents=True)
            em_cols = ["entity_id", "jurisdiction_exchange", "primary_symbol", "all_symbols", "side", "sampling_stratum_id", "active_or_delisted"]
            with open(locks_d / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=em_cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow({"entity_id": "US_OK", "jurisdiction_exchange": "US", "primary_symbol": "SIMOK", "all_symbols": "SIMOK", "side": "train_company", "sampling_stratum_id": "S00", "active_or_delisted": "active"})
                w.writerow({"entity_id": "TW_OK", "jurisdiction_exchange": "TW", "primary_symbol": "9999", "all_symbols": "9999", "side": "train_company", "sampling_stratum_id": "S01", "active_or_delisted": "active"})
            b1_cols = ["entity_id", "jurisdiction_exchange", "primary_symbol", "side", "sampling_stratum_id"]
            with open(paths["processed_dir"] / "stage3_batch1_train_sample.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=b1_cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow({"entity_id": "US_OK", "jurisdiction_exchange": "US", "primary_symbol": "SIMOK", "side": "train_company", "sampling_stratum_id": "S00"})
                w.writerow({"entity_id": "TW_OK", "jurisdiction_exchange": "TW", "primary_symbol": "9999", "side": "train_company", "sampling_stratum_id": "S01"})

            raw_s3 = paths["raw_dir"] / "stage3_prices"
            (raw_s3 / "twse_twt49u").mkdir(parents=True)
            (raw_s3 / "twse_fmsrfk").mkdir(parents=True)
            (raw_s3 / "av_us").mkdir(parents=True)
            # Write ONLY SIMOK_monthly_adj.json without SIMOK_splits.json (adaptive-splits skip!)
            (raw_s3 / "av_us" / "SIMOK_monthly_adj.json").write_text(json.dumps({"Monthly Adjusted Time Series": {"2024-01-31": {"2. high": "10", "3. low": "9"}}}), encoding="utf-8")
            with open(paths["download_index"], "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=DOWNLOAD_INDEX_COLUMNS, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerow({"source_id": "alpha_vantage", "redacted_url": "https://api.example/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=SIMOK", "requested_at": "2026-12-15 23:30:00 +0800", "http_status": "200", "bytes": "10", "sha256": "a", "relative_path": "r", "event_kind": "stage4_scale_up_fetch", "replaces_sha256": "", "notes": "SIMULATED"})
                w.writerow({"source_id": "alpha_vantage", "redacted_url": "https://api.example/query?x=1", "requested_at": "2026-12-15 23:30:00 +0800", "http_status": "0", "bytes": "0", "sha256": "b", "relative_path": "r2", "event_kind": "deleted_redundant_raw", "replaces_sha256": "", "notes": "deleted"})
            res = vrc.audit_stage3_checkpoint2_fetches(paths)
            self.assertEqual(res["us_adaptive_splits_skipped_count"], 1)
            self.assertEqual(res["download_index_stage4_requests"], 1)
            self.assertEqual(res["alpha_vantage_query_calls_by_date"], {"2026-12-15": 1})

    def test_stage4_all_symbols_collision_fail_closed_bookkeeping_and_draw_or_guard(self):
        from stages.stage3_lock_and_fetch import find_cross_side_symbol_collisions
        from stages.stage4_scale_up import (
            plan_stage4_tw_locked_test_bookkeeping,
            plan_stage4_us_locked_test_bookkeeping,
            plan_stage4_us_train_expansion,
            run_draw_samples_stage4,
        )

        em_rows = [
            {"entity_id": "US_T", "jurisdiction_exchange": "US", "primary_symbol": "CUR1", "all_symbols": "CUR1|OLDX", "side": "train_company"},
            {"entity_id": "US_T2", "jurisdiction_exchange": "US", "primary_symbol": "CUR2", "all_symbols": "CUR2", "side": "train_company"},
            {"entity_id": "US_L", "jurisdiction_exchange": "US", "primary_symbol": "OLDX", "all_symbols": "OLDX", "side": "locked_test_company"},
        ]
        col = find_cross_side_symbol_collisions(em_rows)
        self.assertIn(("US", "OLDX"), col)

        # Derived rows intentionally OMIT 'all_symbols': planner MUST still join entity_master_rows 'all_symbols'
        derived_nested = [
            {"entity_id": "US_T", "jurisdiction_exchange": "US", "primary_symbol": "CUR1", "side": "train_company", "sampling_stratum_id": "S00_very_complete", "stratum_draw_rank": "1"},
            {"entity_id": "US_T2", "jurisdiction_exchange": "US", "primary_symbol": "CUR2", "side": "train_company", "sampling_stratum_id": "S00_very_complete", "stratum_draw_rank": "2"},
        ]
        exp_plan = plan_stage4_us_train_expansion(
            derived_nested, em_rows, [], s00_target_add=2, exploration_target_add=0, max_us_companies=2, min_exploration_share=0.0
        )
        self.assertEqual([r["entity_id"] for r in exp_plan], ["US_T2"])

        with self.assertRaises(LockViolationError):
            plan_stage4_tw_locked_test_bookkeeping(
                [{"entity_id": "UNKNOWN_TW", "jurisdiction_exchange": "TW", "side": "locked_test_company", "primary_symbol": "9999"}],
                [],
                em_rows,
            )
        with self.assertRaises(LockViolationError):
            plan_stage4_us_locked_test_bookkeeping(
                [{"entity_id": "UNKNOWN_US", "jurisdiction_exchange": "US", "side": "locked_test_company", "primary_symbol": "ZZZZ"}],
                em_rows,
                [],
            )

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            locks_d = paths["processed_dir"] / "locks"
            locks_d.mkdir(parents=True)
            (locks_d / "entity_master_v1.tsv").write_text("entity_id\n", encoding="utf-8")
            (locks_d / "stage4_nested_draw_order_test_v1.tsv").write_text("frozen\n", encoding="utf-8")
            cfg = {"frozen": True, "overwrite": True, "decisions": {"G2-01_stage4_scope_and_constraints": True}}
            with self.assertRaises(LockViolationError):
                run_draw_samples_stage4(paths, cfg, [])

    def test_tier1_unknown_cutoff_raises_value_error(self):
        from stages.stage3_align import ALIGNED_TIER1_COLUMNS, apply_tier1_cutoff_mask
        from stages.stage3_evaluate import _load_open_q1_rows_from_aligned_tsv

        with self.assertRaises(ValueError):
            apply_tier1_cutoff_mask({"month": "2018-06"}, "2020-06")
        with tempfile.TemporaryDirectory() as td_str:
            t1_p = Path(td_str) / "t1.tsv"
            with open(t1_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                row.update({
                    "entity_id": "E1",
                    "side": "train_company",
                    "month": "2018-11",
                    "cutoff_2018_role": "in_cutoff_train_months",
                    "target_status": "observed_full_month",
                    "macro_input_period_end": "2018-10",
                    "fund_input_period_end": "2019-02-28",
                    "macro_tier1_masked_2018": "no",
                    "fund_tier1_masked_2018": "period_ends_after_cutoff",
                })
                w.writerow(row)
            with self.assertRaises(ValueError):
                _load_open_q1_rows_from_aligned_tsv(t1_p, tier="tier1", cutoff_month="2020-06")
            rows, _ = _load_open_q1_rows_from_aligned_tsv(t1_p, tier="tier1", cutoff_month="2018-12")
            self.assertEqual(rows[0]["input_period_end"], "2018-10")

    def test_def09_tier1_mask_covers_all_stage4_columns(self):
        from core.source_mapping_and_sanity_audit import CANONICAL_METADATA_AND_FLAG_COLUMNS
        from stages.stage3_align import (
            ALIGNED_TIER1_COLUMNS,
            MACRO_PANEL_COLUMNS,
            STAGE4_ALIGNED_FIRM_COLS,
            STAGE4_ALIGNED_MACRO_COLS,
            TIER1_MASK_FIRM_COLS,
            TIER1_MASK_MACRO_COLS,
            apply_tier1_cutoff_mask,
        )

        self.assertTrue(set(STAGE4_ALIGNED_MACRO_COLS).issubset(TIER1_MASK_MACRO_COLS))
        self.assertTrue(((set(ALIGNED_TIER1_COLUMNS) & set(MACRO_PANEL_COLUMNS)) - CANONICAL_METADATA_AND_FLAG_COLUMNS).issubset(TIER1_MASK_MACRO_COLS))
        self.assertTrue((set(STAGE4_ALIGNED_FIRM_COLS) - {"anchor_basis_used"}).issubset(TIER1_MASK_FIRM_COLS))
        self.assertNotIn("anchor_basis_used", TIER1_MASK_FIRM_COLS)
        row = {c: "9.99" for c in (TIER1_MASK_MACRO_COLS + TIER1_MASK_FIRM_COLS)}
        row["anchor_basis_used"] = "prior_month_split_only_close"
        row["macro_tier1_masked_2022"] = "period_ends_after_cutoff"
        row["fund_tier1_masked_2022"] = "period_ends_after_cutoff"
        masked = apply_tier1_cutoff_mask(row, "2022-12")
        self.assertTrue(all(masked[c] == "" for c in (TIER1_MASK_MACRO_COLS + TIER1_MASK_FIRM_COLS)))
        self.assertEqual(masked["anchor_basis_used"], "prior_month_split_only_close")


class TestPhase2RemediationFixes(unittest.TestCase):
    """Comprehensive Phase-2 unit tests covering TW corporate actions, SEC fundamentals, deflation, macro, and Stage 4/fetch guards."""

    def test_tw_twt49u_bvps_eps_future_leak_removed(self):
        from stages.stage3_align import _compute_firm_metrics_at_month

        defl_ctx = {
            "bis_cpi_by_iso2": {"TW": {"2024-05": 100.0, "2024-06": 100.0}, "US": {"2024-05": 100.0, "2024-06": 100.0}},
            "bis_cpi_base_2025": {"TW": 100.0, "US": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"TW": 32.0, "US": 1.0},
            "fixed_2025_ppp": {"TW": 15.0, "US": 1.0},
            "bis_fx_by_iso2": {"TW": {"2024-05": 32.0, "2024-06": 32.0}},
            "us_cpi_base_2025": 100.0,
        }
        er = {"raw_close": 50.0, "implied_shares_fmsrfk": 1000.0, "volume": 100.0}
        # Negative-P/E month where BWIBBU_d leaves earnings_yield None; legacy TWT49U BVPS/EPS list MUST NEVER backfill!
        fm = _compute_firm_metrics_at_month(
            jx="TW",
            currency="TWD",
            home_iso2="TW",
            month="2024-06",
            er=er,
            f_row=None,
            f_ann=None,
            defl_ctx=defl_ctx,
            bwibbu_rec={"book_to_market": 0.4, "earnings_yield": None, "div_yield_pct": 3.0},
            twt_bvps_eps_list=[("2024-06", 20.0, 4.0)],
            causal_deflation=True,
        )
        self.assertEqual(fm["earnings_yield"], "")
        self.assertEqual(fm["book_to_market"], "0.400000")
        fm_no_bwi = _compute_firm_metrics_at_month(
            jx="TW",
            currency="TWD",
            home_iso2="TW",
            month="2024-06",
            er=er,
            f_row=None,
            f_ann=None,
            defl_ctx=defl_ctx,
            bwibbu_rec=None,
            twt_bvps_eps_list=[("2024-06", 20.0, 4.0)],
            causal_deflation=True,
        )
        self.assertEqual(fm_no_bwi["book_to_market"], "")
        self.assertEqual(fm_no_bwi["earnings_yield"], "")

    def test_tw_twtauu_twtb8u_cap_reduction_and_unresolved_split_mask(self):
        from stages.stage3_align import (
            compute_split_only_adjusted_tw_entries,
            parse_twse_twtauu_detail_payloads,
            parse_twse_twtauu_events,
            parse_twse_twtb8u_events,
        )

        # TWTAUU + TWTAVUDetail: cash capital reduction with 500 new shares per 1000 + 5.0 NT cash refund -> sf=0.5 (pure share consolidation!)
        det_tau = parse_twse_twtauu_detail_payloads({
            ("9991", "20240718"): {
                "stat": "ok",
                "fields": ["股票代號：", "股票名稱：", "停止買賣日期：", "每壹仟股換發新股票：", "每股退還股款：", "原股每股配發現金股利：", "減資並(有償)現金增資：", "每股認購金額："],
                "data": [["9991", "SIM9991", "113/07/18", "500.0股", "5.0元", "0", "無", "0"]],
            }
        })
        self.assertAlmostEqual(det_tau[("9991", "20240718")]["new_per_1000"], 500.0, places=6)
        self.assertAlmostEqual(det_tau[("9991", "20240718")]["cash_refund_per_share"], 5.0, places=6)
        tau_events = parse_twse_twtauu_events(
            [{
                "stat": "OK",
                "fields": ["恢復買賣日期", "股票代號", "名稱", "停止買賣前收盤價格", "恢復買賣參考價", "漲停價格", "跌停價格", "開盤競價基準", "除權參考價", "減資原因", "詳細資料"],
                "data": [
                    ["113/07/29", "9991", "SIM9991", "20.0", "35.0", "38.5", "31.5", "35.0", "0", "退還股款", "9991  ,20240718"],
                    ["113/09/02", "9994", "SIM9994", "10.0", "20.0", "22.0", "18.0", "20.0", "0", "彌補虧損", "9994  ,20240820"],
                    ["113/10/01", "9995", "SIM9995", "20.0", "30.0", "33.0", "27.0", "30.0", "0", "退還股款", "9995  ,20240920"],
                ],
            }],
            detail_by_key=det_tau,
        )
        # Verify cash refund NOT baked into sf (20/35 = 0.571 != 0.50)
        self.assertAlmostEqual(tau_events["9991"][0][1], 0.5, places=6)
        # Verify pure 彌補虧損 fallback uses sc/rr = 10/20 = 0.50
        self.assertAlmostEqual(tau_events["9994"][0][1], 0.5, places=6)
        # Verify missing detail on cash refund fails closed (sf=None, 減資未解)
        self.assertIsNone(tau_events["9995"][0][1])
        self.assertEqual(tau_events["9995"][0][3], "減資未解")

        # TWTB8U par-value change 10->1: stop_close/resume_ref = 100.0/10.0 = 10.0
        tb8_events = parse_twse_twtb8u_events([{
            "stat": "OK",
            "fields": ["恢復買賣日期", "股票代號", "名稱", "停止買賣前收盤價格", "恢復買賣參考價"],
            "data": [["113/08/01", "9991", "SIM9991", "100.0", "10.0"]],
        }])
        self.assertAlmostEqual(tb8_events["9991"][0][1], 10.0, places=6)

        # End-to-end TW entries: resolved June/July capital reduction adjusts pre-event 20.0 / 0.5 = 40.0 cleanly;
        # unresolved pre-2011 jump (price 10 -> 20, implied shares 1000 -> 500) flags unresolved_split!
        fms = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [
                ["95", "01", "10.0", "9.0", "10.0", "1000", "100", "10.0"],
                ["95", "02", "20.0", "19.0", "20.0", "1000", "50", "10.0"],
            ],
        }]
        rows, _ = compute_split_only_adjusted_tw_entries(fms, [])
        r_feb = next(r for r in rows if r["month"] == "2006-02")
        self.assertEqual(r_feb["entry_hl_status"], "unresolved_split")
        self.assertEqual(r_feb["intra_month_split_hl_contaminated"], "yes")

        fms_tau = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [
                ["113", "06", "20.0", "18.0", "20.0", "2000", "100", "5.0"],
                ["113", "07", "36.0", "34.0", "35.0", "1750", "50", "5.0"],
            ],
        }]
        rows_tau, _ = compute_split_only_adjusted_tw_entries(fms_tau, tau_events["9991"], mi_close_by_month={"2024-06": 20.0, "2024-07": 35.0})
        r_jun = next(r for r in rows_tau if r["month"] == "2024-06")
        self.assertAlmostEqual(float(r_jun["adj_close"]), 40.0, places=6)

    def test_tw_twt49u_combined_qxi_cash_stock_separation(self):
        from stages.stage3_align import (
            compute_split_only_adjusted_tw_entries,
            parse_twse_twt49u_detail_payloads,
            parse_twse_twt49u_events,
        )

        det_49 = parse_twse_twt49u_detail_payloads({
            ("9993", "20240715"): {
                "stat": "ok",
                "fields": ["股票代號", "股票名稱", "(每股配發現金股利)除息", "(增資配股) 除權", "A. 按普通股股東持股比例每千股無償配股", "B. 員工紅利轉增資", "C. (有償) 現金增資", "每股認購金額"],
                "data": [["9993", "SIM9993", "2.0元", "1.0元", "100.0股", "0", "無", "0"]],
            },
            ("9996", "20240715"): {
                "stat": "ok",
                "fields": ["股票代號", "股票名稱", "(每股配發現金股利)除息", "(增資配股) 除權", "A. 按普通股股東持股比例每千股無償配股", "B. 員工紅利轉增資", "C. (有償) 現金增資", "每股認購金額", "a. 公開承銷", "b. 員工認購", " c. 原股東認購", "按股東持股比例每千股認購"],
                "data": [["9996", "SIM9996", "2.0元", "1.0元", "100.0股", "0", "30,000,000 股", "10.0元", "0", "0", "50", "50.0股"]],
            },
        })
        t49 = parse_twse_twt49u_events(
            [{
                "stat": "OK",
                "fields": ["資料日期", "股票代號", "名稱", "除權息前收盤價", "除權息參考價", "權值+息值", "權/息", "詳細資料"],
                "data": [
                    ["113年07月15日", "9993", "SIM9993", "112.0", "100.0", "12.0", "權息", "TWT49UDetail?STK_NO=9993&T1=20240715"],
                    ["113年07月15日", "9996", "SIM9996", "112.0", "95.0", "17.0", "權息", "TWT49UDetail?STK_NO=9996&T1=20240715"],
                    ["113年07月15日", "9997", "SIM9997", "112.0", "100.0", "12.0", "權息", "TWT49UDetail?STK_NO=9997&T1=20240715"],
                ],
            }],
            detail_by_key=det_49,
        )
        self.assertEqual(len(t49["9993"]), 1)
        self.assertAlmostEqual(t49["9993"][0][1], 1.1, places=6)
        self.assertAlmostEqual(t49["9993"][0][2], 2.0, places=6)
        # Paid rights > 0 with separable TWT49UDetail cash_div uses exact (pb - cash_div) / pr (NOT pb / pr!); missing detail fails closed!
        self.assertAlmostEqual(t49["9996"][0][1], (112.0 - 2.0) / 95.0, places=6)
        self.assertAlmostEqual(t49["9996"][0][2], 2.0, places=6)
        self.assertIsNone(t49["9997"][0][1])
        self.assertIsNone(t49["9997"][0][2])

        fms = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [["113", "07", "102.0", "98.0", "100.0", "10000", "100", "2.0"]],
        }]
        rows_unres, _ = compute_split_only_adjusted_tw_entries(fms, t49["9997"])
        self.assertEqual(rows_unres[0]["entry_hl_status"], "unresolved_combined_qxi")
        self.assertEqual(rows_unres[0]["intra_month_split_hl_contaminated"], "yes")
        self.assertIsNone(rows_unres[0]["dividend_amount"])

    def test_tw_intramonth_split_threshold_vwap_anchor_and_low_turnover(self):
        from stages.stage3_align import compute_split_only_adjusted_tw_entries
        from stages.stage4_scale_up import parse_twse_mi_index_payload

        fms = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [
                ["113", "06", "51.0", "49.0", "50.0", "5000", "100", "0.05"],
                ["113", "07", "51.0", "49.0", "50.0", "5000", "100", "1.00"],
                ["113", "08", "52.0", "48.0", "50.0", "5000", "100", "1.00"],
            ],
        }]
        # Tiny 1.0001 split mid-month in July (without MI_INDEX in July -> VWAP anchor) + low turnover (0.05%) in June
        twt_events = [("2024-07-15", 1.0001, 0.0, "權", "no")]
        rows, _ = compute_split_only_adjusted_tw_entries(
            fms, twt_events, mi_close_by_month={"2024-06": 50.0, "2024-08": 50.0}
        )
        by_m = {r["month"]: r for r in rows}
        self.assertIsNone(by_m["2024-06"]["implied_shares_fmsrfk"])
        self.assertEqual(by_m["2024-07"]["intra_month_split_hl_contaminated"], "yes")
        self.assertEqual(by_m["2024-08"]["anchor_basis"], "prior_month_twse_split_vwap_contaminated")
        self.assertEqual(by_m["2024-08"]["intra_month_split_hl_contaminated"], "yes")

        # parse_twse_mi_index_payload: second stock-like table must NOT overwrite first, and TAIEX header mismatch is non-sticky
        payload = {
            "stat": "OK",
            "date": "20240830",
            "tables": [
                {"title": "價格指數(臺灣證券交易所)", "fields": ["指數", "收盤指數"], "data": [["其他指數", "100.0"]]},
                {"title": "價格指數", "fields": ["指數", "收盤指數"], "data": [["發行量加權股價指數", "22,268.09"]]},
                {"title": "每日收盤行情(全部(不含權證、牛熊證、可展延牛熊證))", "fields": ["證券代號", "收盤價"], "data": [["2330", "944.00"]]},
                {"title": "每日收盤行情(延伸表)", "fields": ["證券代號", "收盤價"], "data": [["2330", "111.11"]]},
            ],
        }
        stocks_mi, meta_mi = parse_twse_mi_index_payload(payload)
        self.assertAlmostEqual(stocks_mi["2330"]["close"], 944.0, places=4)
        self.assertAlmostEqual(meta_mi["taiex_close"], 22268.09, places=4)
        self.assertFalse(meta_mi["taiex_header_mismatch"])

    def test_sec_xbrl_earliest_filed_before_priority_idx(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        # Higher priority Revenues tag filed LATER (2023-03-01, comparative restatement) vs SalesRevenueNet filed EARLIER (2022-03-01)
        cf_doc = {
            "facts": {
                "us-gaap": {
                    "Revenues": {
                        "units": {"USD": [{"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2023-03-01", "fy": 2022, "fp": "FY", "val": 999.0}]}
                    },
                    "SalesRevenueNet": {
                        "units": {"USD": [{"form": "10-K", "start": "2021-01-01", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 480.0}]}
                    },
                    "Assets": {
                        "units": {"USD": [{"form": "10-K", "end": "2021-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 1000.0}]}
                    },
                }
            }
        }
        rows, _, audit = parse_sec_companyfacts_for_entity("SIM_PIT", "0000123456", cf_doc, return_audit=True)
        r21 = next(r for r in rows if r["period_end"] == "2021-12-31" and r["form"] == "10-K")
        self.assertAlmostEqual(float(r21["revenue"]), 480.0, places=4)
        self.assertEqual(r21["filed_date"], "2022-03-01")

    def test_sec_optionb_strict_pit_filed_date_all_selectors(self):
        from stages.stage3_align import (
            _select_latest_annual_fundamental,
            _select_latest_expected_vol_fundamental,
            _select_latest_fundamental,
            _select_latest_public_float_fundamental,
            _select_latest_shares_fundamental,
            _select_latest_statement_fundamental,
        )

        # Period ends Dec 2024 / Q2 2024, but filed Feb 2025 -> MUST be invisible in Jan 2025 under tier2_option_b!
        rows = [
            {"period_end": "2023-06-30", "period_end_month": "2023-06", "period_start": "2023-06-30", "filed_date": "2024-02-20", "form": "10-K", "record_kind": "dei_public_float", "flow_duration_basis": "none_instant", "public_float": "800"},
            {"period_end": "2023-12-31", "period_end_month": "2023-12", "period_start": "2023-01-01", "filed_date": "2024-02-20", "form": "10-K", "record_kind": "core_statement", "flow_duration_basis": "12m_annual", "assets": "100", "net_income": "20", "operating_margin": "0.15", "shares_outstanding": "50", "expected_vol": "0.25"},
            {"period_end": "2024-06-30", "period_end_month": "2024-06", "period_start": "2024-06-30", "filed_date": "2025-02-20", "form": "10-K", "record_kind": "dei_public_float", "flow_duration_basis": "none_instant", "public_float": "950"},
            {"period_end": "2024-12-31", "period_end_month": "2024-12", "period_start": "2024-01-01", "filed_date": "2025-02-20", "form": "10-K", "record_kind": "core_statement", "flow_duration_basis": "12m_annual", "assets": "200", "net_income": "40", "operating_margin": "0.20", "shares_outstanding": "60", "expected_vol": "0.35"},
        ]
        for sel in (
            _select_latest_fundamental,
            _select_latest_statement_fundamental,
            _select_latest_annual_fundamental,
            _select_latest_shares_fundamental,
            _select_latest_public_float_fundamental,
            _select_latest_expected_vol_fundamental,
        ):
            r_jan = sel(rows, "2025-01", mode="tier2_option_b")
            self.assertIsNotNone(r_jan)
            self.assertLessEqual(r_jan["filed_date"], "2025-01-31")
            self.assertEqual(r_jan["filed_date"], "2024-02-20")
            r_feb = sel(rows, "2025-02", mode="tier2_option_b")
            self.assertEqual(r_feb["filed_date"], "2025-02-20")

        # Shares selector has NO non-PIT fallback when only future-filed rows exist
        unfiled_only = [
            {"period_end": "2024-12-31", "period_end_month": "2024-12", "period_start": "2024-12-31", "filed_date": "2025-02-20", "form": "10-K", "record_kind": "dei_shares_cover", "flow_duration_basis": "none_instant", "shares_outstanding": "60"}
        ]
        self.assertIsNone(_select_latest_shares_fundamental(unfiled_only, "2025-01", mode="tier2_option_b"))

    def test_sec_asc842_no_double_lease_subtract_and_no_debt_double_count(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        cf_us = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 1000.0}]}},
                    "OperatingLeaseRightOfUseAsset": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 100.0}]}},
                    "OperatingLeaseLiability": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 90.0}]}},
                    "LongTermDebt": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 400.0}]}},
                    "LongTermDebtCurrent": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 100.0}]}},
                }
            }
        }
        rows_us, _, _ = parse_sec_companyfacts_for_entity("SIM_ASC_US", "0000100011", cf_us, return_audit=True)
        r = rows_us[0]
        # LongTermDebt excludes operating leases (stays 400) AND already includes LongTermDebtCurrent (tot_debt=400, NOT 500!)
        self.assertEqual(r["debt_ex_op_lease"], "400.00")
        self.assertAlmostEqual(float(r["debt_to_assets"]), 0.4, places=6)

        # Combined lease-inclusive tag subtracts operating lease, while LongTermDebtNoncurrent adds Current portion
        cf_comb = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 1000.0}]}},
                    "OperatingLeaseLiability": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 90.0}]}},
                    "LongTermDebtAndCapitalLeaseObligations": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 390.0}]}},
                    "DebtCurrent": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 50.0}]}},
                }
            }
        }
        rows_comb, _, _ = parse_sec_companyfacts_for_entity("SIM_ASC_C", "0000100012", cf_comb, return_audit=True)
        self.assertEqual(rows_comb[0]["debt_ex_op_lease"], "300.00")
        self.assertAlmostEqual(float(rows_comb[0]["debt_to_assets"]), 0.39, places=6)

        # IFRS Borrowings already includes CurrentPortionOfLongtermBorrowings
        cf_ifrs = {
            "facts": {
                "ifrs-full": {
                    "Assets": {"units": {"EUR": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-03-15", "fy": 2024, "fp": "FY", "val": 1000.0}]}},
                    "Borrowings": {"units": {"EUR": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-03-15", "fy": 2024, "fp": "FY", "val": 500.0}]}},
                    "CurrentPortionOfLongtermBorrowings": {"units": {"EUR": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-03-15", "fy": 2024, "fp": "FY", "val": 100.0}]}},
                }
            }
        }
        rows_ifrs, _, _ = parse_sec_companyfacts_for_entity("SIM_IFRS", "0000100013", cf_ifrs, return_audit=True)
        self.assertAlmostEqual(float(rows_ifrs[0]["debt_to_assets"]), 0.5, places=6)

    def test_sec_fpi_cross_currency_public_float_and_buybacks(self):
        from stages.stage3_align import _compute_firm_metrics_at_month, parse_sec_companyfacts_for_entity

        cf_fpi = {
            "facts": {
                "ifrs-full": {
                    "Assets": {"units": {"JPY": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-03-20", "fy": 2024, "fp": "FY", "val": 100000.0}]}},
                    "Equity": {"units": {"JPY": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-03-20", "fy": 2024, "fp": "FY", "val": 50000.0}]}},
                    "Revenue": {"units": {"JPY": [{"form": "20-F", "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-03-20", "fy": 2024, "fp": "FY", "val": 40000.0}]}},
                },
                "us-gaap": {
                    "PaymentsForRepurchaseOfCommonStock": {"units": {"JPY": [{"form": "20-F", "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-03-20", "fy": 2024, "fp": "FY", "val": 1500.0}]}},
                },
                "dei": {
                    "EntityPublicFloat": {"units": {"USD": [{"form": "20-F", "end": "2024-06-30", "filed": "2025-03-20", "fy": 2024, "fp": "FY", "val": 250.0}]}},
                    "EntityCommonStockSharesOutstanding": {"units": {"shares": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-03-20", "fy": 2024, "fp": "FY", "val": 100.0}]}},
                },
            }
        }
        rows, _, _ = parse_sec_companyfacts_for_entity("SIM_FPI_CC", "0000100021", cf_fpi, return_audit=True)
        pf_r = next(r for r in rows if r["public_float"])
        self.assertEqual(pf_r["public_float_currency"], "USD")
        stmt_r = next(r for r in rows if r["buybacks_cash"])
        self.assertEqual(stmt_r["buybacks_currency"], "JPY")
        self.assertEqual(stmt_r["currency"], "JPY")

        jp_2024 = {f"2024-{m:02d}": 150.0 for m in range(1, 13)}
        defl_ctx = {
            "bis_cpi_by_iso2": {"US": {f"2024-{m:02d}": 100.0 for m in range(1, 13)} | {"2025-04": 100.0}, "JP": jp_2024 | {"2025-04": 100.0}},
            "bis_cpi_base_2025": {"US": 100.0, "JP": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"US": 1.0, "JP": 150.0},
            "fixed_2025_ppp": {"US": 1.0, "JP": 100.0},
            "bis_fx_by_iso2": {"US": {f"2024-{m:02d}": 1.0 for m in range(1, 13)} | {"2025-04": 1.0}, "JP": jp_2024 | {"2025-04": 150.0}},
            "us_cpi_base_2025": 100.0,
        }
        fm = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="JP",
            month="2025-04",
            er={"raw_close": 10.0, "volume": 10.0, "trade_value_local": 100.0},
            f_row=stmt_r,
            f_ann=stmt_r,
            defl_ctx=defl_ctx,
            f_shares=stmt_r,
            f_pub_float=pf_r,
            causal_deflation=True,
        )
        # USD public float deflates by US CPI (=250.0, NOT JPY FX/150!), JPY buybacks convert JPY->USD (1500/150=10 -> buyback_yield=10/1000=0.01)
        self.assertAlmostEqual(float(fm["real_2025_usd_public_float"]), 250.0, places=2)
        self.assertAlmostEqual(float(fm["buyback_yield"]), 0.01, places=6)

    def test_sec_ttm_no_3m_flow_fallback(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        # Standalone Q1 with ONLY 3m flows (no 12m_ttm possible) MUST NOT emit 3m margins into operating_margin / ebitda_margin / interest_coverage!
        cf_3m = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "10-Q", "end": "2024-03-31", "filed": "2024-05-01", "fy": 2024, "fp": "Q1", "val": 1000.0}]}},
                    "Revenues": {"units": {"USD": [{"form": "10-Q", "start": "2024-01-01", "end": "2024-03-31", "filed": "2024-05-01", "fy": 2024, "fp": "Q1", "val": 100.0}]}},
                    "OperatingIncomeLoss": {"units": {"USD": [{"form": "10-Q", "start": "2024-01-01", "end": "2024-03-31", "filed": "2024-05-01", "fy": 2024, "fp": "Q1", "val": 25.0}]}},
                    "InterestExpense": {"units": {"USD": [{"form": "10-Q", "start": "2024-01-01", "end": "2024-03-31", "filed": "2024-05-01", "fy": 2024, "fp": "Q1", "val": 5.0}]}},
                    "DepreciationDepletionAndAmortization": {"units": {"USD": [{"form": "10-Q", "start": "2024-01-01", "end": "2024-03-31", "filed": "2024-05-01", "fy": 2024, "fp": "Q1", "val": 10.0}]}},
                }
            }
        }
        rows, _, _ = parse_sec_companyfacts_for_entity("SIM_3M", "0000100031", cf_3m, return_audit=True)
        q1 = rows[0]
        self.assertEqual(q1["flow_duration_basis"], "3m_only_no_ttm")
        self.assertEqual(q1["operating_margin"], "")
        self.assertEqual(q1["ebitda_margin"], "")
        self.assertEqual(q1["interest_coverage"], "")

    def test_sec_share_issuance_split_adjusted_and_no_self_compare(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        # 2-for-1 split on 2024-07-01: pre-split Dec 2023 shares = 100, post-split Dec 2024 shares = 200 -> true issuance = log(200 / (100*2)) = 0.0!
        cf_sh = {
            "facts": {
                "us-gaap": {
                    "CommonStockSharesOutstanding": {
                        "units": {
                            "shares": [
                                {"form": "10-K", "end": "2023-12-31", "filed": "2024-02-15", "fy": 2023, "fp": "FY", "val": 100.0},
                                {"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 200.0},
                            ]
                        }
                    }
                }
            }
        }
        rows, _, _ = parse_sec_companyfacts_for_entity(
            "SIM_SH_SPL",
            "0000100041",
            cf_sh,
            us_split_events=[("2024-07-01", 2.0)],
            return_audit=True,
        )
        r23 = next(r for r in rows if r["period_end"] == "2023-12-31")
        r24 = next(r for r in rows if r["period_end"] == "2024-12-31")
        # Earliest row has no prior 12m row (never self-compares to 0.0!), and FY24 has split-adjusted 0.0 issuance!
        self.assertEqual(r23["share_issuance_12m"], "")
        self.assertAlmostEqual(float(r24["share_issuance_12m"]), 0.0, places=6)

    def test_sec_capex_abs_and_negative_da_guard(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        cf_neg_da = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 1000.0}]}},
                    "Revenues": {"units": {"USD": [{"form": "10-K", "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 500.0}]}},
                    "OperatingIncomeLoss": {"units": {"USD": [{"form": "10-K", "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 100.0}]}},
                    "DepreciationDepletionAndAmortization": {"units": {"USD": [{"form": "10-K", "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": -20.0}]}},
                    "PaymentsToAcquirePropertyPlantAndEquipment": {"units": {"USD": [{"form": "10-K", "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": -50.0}]}},
                }
            }
        }
        rows, _, _ = parse_sec_companyfacts_for_entity("SIM_CAPEX", "0000100051", cf_neg_da, return_audit=True)
        r = rows[0]
        self.assertAlmostEqual(float(r["capex_to_assets"]), 0.05, places=6)
        self.assertEqual(r["ebitda_margin"], "")
        self.assertIn("negative_da", r["incalculable_reason"])

    def test_sec_edgar_country_map_codes_and_word_boundaries(self):
        from stages.stage3_align import extract_historical_sec_filer_statuses_from_zip, map_sec_business_country_to_iso2

        self.assertEqual(map_sec_business_country_to_iso2("E9", "CAYMAN ISLANDS"), "KY")
        self.assertEqual(map_sec_business_country_to_iso2("D0", "BERMUDA"), "BM")
        self.assertEqual(map_sec_business_country_to_iso2("M0", "JAPAN"), "JP")
        self.assertEqual(map_sec_business_country_to_iso2("IN", "Indiana"), "US")
        self.assertEqual(map_sec_business_country_to_iso2("NM", "New Mexico"), "US")
        self.assertEqual(map_sec_business_country_to_iso2("", "Indiana"), "UNKNOWN")
        self.assertEqual(map_sec_business_country_to_iso2("ZZ", "Uncharted"), "UNKNOWN")

        with tempfile.TemporaryDirectory() as td_str:
            zp = Path(td_str) / "submissions.zip"
            sub_doc = {
                "cik": "0000100061",
                "sic": "2834",
                "addresses": {"business": {"stateOrCountry": "E9", "stateOrCountryDescription": "CAYMAN ISLANDS"}},
                "stateOfIncorporation": "E9",
                "filings": {
                    "recent": {
                        "form": ["F-6", "20-F"],
                        "filingDate": ["2020-05-01", "2024-04-01"],
                        "reportDate": ["", "2023-12-31"],
                        "primaryDocument": ["f6.htm", "f20.htm"],
                    }
                },
            }
            with zipfile.ZipFile(zp, "w") as zf:
                zf.writestr("CIK0000100061.json", json.dumps(sub_doc))
            meta = extract_historical_sec_filer_statuses_from_zip(zp, {"0000100061"})
            self.assertTrue(meta["0000100061"]["has_f6_adr"])
            self.assertEqual(meta["0000100061"]["business_country_code"], "E9")

    def test_sec_adr_ratio_wired_and_missing_flag(self):
        from stages.stage3_align import _compute_firm_metrics_at_month

        defl_ctx = {
            "bis_cpi_by_iso2": {"US": {"2025-06": 100.0}, "GB": {"2025-06": 100.0}},
            "bis_cpi_base_2025": {"US": 100.0, "GB": 100.0},
            "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {},
            "fixed_2025_fx": {"US": 1.0, "GB": 0.8},
            "fixed_2025_ppp": {"US": 1.0, "GB": 0.8},
            "bis_fx_by_iso2": {"US": {"2025-06": 1.0}, "GB": {"2025-06": 0.8}},
            "us_cpi_base_2025": 100.0,
        }
        sh_row = {"shares_outstanding": "1000.0", "incalculable_reason": ""}
        # Missing ADR ratio MUST fail closed with missing_adr_ratio!
        fm_miss = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="GB",
            month="2025-06",
            er={"raw_close": 20.0, "volume": 10.0, "trade_value_local": 200.0},
            f_row=None,
            f_ann=None,
            defl_ctx=defl_ctx,
            f_shares=sh_row,
            causal_deflation=True,
            is_adr=True,
            adr_ratio_r=None,
        )
        self.assertEqual(fm_miss["real_2025_usd_mcap_fx"], "")
        self.assertIn("missing_adr_ratio", fm_miss["mcap_incalculable_reason"])

        # Explicit ADR ratio (2 ordinary shares per ADR -> 1000/2 = 500 ADRs * 20 = 10,000 USD mcap)
        fm_ok = _compute_firm_metrics_at_month(
            jx="US",
            currency="USD",
            home_iso2="GB",
            month="2025-06",
            er={"raw_close": 20.0, "volume": 10.0, "trade_value_local": 200.0},
            f_row=None,
            f_ann=None,
            defl_ctx=defl_ctx,
            f_shares=sh_row,
            causal_deflation=True,
            is_adr=True,
            adr_ratio_r=2.0,
        )
        self.assertAlmostEqual(float(fm_ok["real_2025_usd_mcap_fx"]), 10000.0, places=2)

    def test_fix5_bls_cpi_splice_and_causal_imf_deflation_tier_flag(self):
        from core.deflation_stability import build_annual_cpi_index_from_pct_change, compute_tiered_real_2025_usd, expand_annual_index_to_monthly_causal

        ann = build_annual_cpi_index_from_pct_change({2024: 2.0, 2025: 3.0, 2026: 4.0, 2027: 50.0}, base_year=2025)
        self.assertAlmostEqual(ann[2025], 100.0, places=6)
        imf_c = expand_annual_index_to_monthly_causal(ann, start_ym="2024-01", end_ym="2026-11")
        dm = compute_tiered_real_2025_usd(
            100.0,
            currency="TWD",
            month="2025-06",
            target_quantity_class="tradable_financial_level",
            imf_cpi_monthly_interp=imf_c["2025-06"],
            imf_cpi_base_2025=ann[2025],
            fixed_2025_fx_per_usd=32.0,
            imf_method_suffix="causal",
        )
        self.assertEqual(dm["deflation_tier"], "tier2_imf_cpi_interp")
        self.assertIn("causal", dm["deflation_method_flag"])
        self.assertAlmostEqual(dm["value_2025_usd"], 100.0 * (ann[2025] / imf_c["2025-06"]) / 32.0, places=6)

    def test_deflation_causal_base2025_tw_100_and_tier1_causal(self):
        from stages.stage3_align import _deflate_local_amount_2025_usd

        # Changing 2027 future forecast MUST NOT alter imf_cpi_base_2025_causal=100.0 or Tier-1 2025 values
        defl_ctx = {
            "bis_cpi_by_iso2": {},
            "bis_cpi_base_2025": {},
            "imf_cpi_monthly": {"TW": {"2025-06": 100.0}},
            "imf_cpi_base_2025": {"TW": 100.0},
            "imf_cpi_monthly_causal": {"TW": {"2025-06": 100.0}},
            "imf_cpi_base_2025_causal": {"TW": 100.0},
            "fixed_2025_fx": {"TW": 30.0},
            "fixed_2025_ppp": {"TW": 15.0},
            "bis_fx_by_iso2": {},
            "us_cpi_base_2025": 100.0,
        }
        val, tier, flag, _ = _deflate_local_amount_2025_usd(
            300.0, currency="TWD", home_iso2="TW", month="2025-06", defl_ctx=defl_ctx, causal_deflation=True
        )
        self.assertEqual(tier, "tier2_imf_cpi_interp")
        self.assertIn("causal", flag)
        self.assertAlmostEqual(val, 10.0, places=6)

        # Also verify real pipeline build_stage2_macro_monthly_panel TW base == 100.0 if local raw files exist
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        s2_real = real_paths["raw_dir"] / "stage2_measures"
        if (s2_real / "imf_weo_PCPIPCH.json").is_file():
            from stages.stage3_align import build_stage2_macro_monthly_panel
            cal_ms = [f"{yr}-{m:02d}" for yr in range(2020, 2027) for m in range(1, 13) if f"{yr}-{m:02d}" <= "2026-11"]
            _, _, rctx = build_stage2_macro_monthly_panel(s2_real, cal_ms)
            self.assertAlmostEqual(rctx["imf_cpi_base_2025_causal"]["TW"], 100.0, places=6)
            self.assertNotAlmostEqual(rctx["imf_cpi_base_2025"]["TW"], 100.0, places=3)

    def test_deflation_chain_finite_and_causal_audit_benchmark(self):
        from core.deflation_stability import build_annual_cpi_index_from_pct_change, compute_tiered_real_2025_usd, run_full_g1_21_empirical_audit

        # Fail closed on <= -100% / non-finite / year gap around base_year
        self.assertEqual(build_annual_cpi_index_from_pct_change({2024: 2.0, 2025: -100.0}, base_year=2025), {})
        self.assertEqual(build_annual_cpi_index_from_pct_change({2024: float("nan"), 2025: 2.0}, base_year=2025), {})
        gapped = build_annual_cpi_index_from_pct_change({2020: 1.0, 2024: 2.0, 2025: 3.0}, base_year=2025)
        self.assertNotIn(2020, gapped)
        self.assertIn(2024, gapped)

        bad_nan = compute_tiered_real_2025_usd(float("nan"), currency="USD", month="2025-06", target_quantity_class="tradable_financial_level")
        self.assertEqual(bad_nan["status_flag"], "incalculable")

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        s2_dir = real_paths["raw_dir"] / "stage2_measures"
        if (s2_dir / "bis_WS_LONG_CPI_csv_col.zip").is_file() and (s2_dir / "imf_weo_PCPIPCH.json").is_file():
            aud = run_full_g1_21_empirical_audit(s2_dir)
            aud_methods = aud["currency_audit"]["AUD"]["methods"]
            self.assertIn("tier2_imf_cpi_causal_error_vs_bis", aud_methods)
            self.assertNotIn("16 BIS+IMF", aud_methods["method2ab_local_cpi_fixed_2025_anchor"]["note"])

    def test_macro_imf_annual_lookback_and_unclamped_2026_12(self):
        from stages.stage3_align import MACRO_PANEL_COLUMNS, _select_macro_row_option_b

        base_empty = {c: "" for c in MACRO_PANEL_COLUMNS}
        # In 2026-06, base_ann_yr = 2025; 2025 has WEO GDP growth ("3.1") but lacks GDD priv_debt (stopped at 2024-12)!
        r24 = dict(base_empty, economy_iso2="US", month="2024-12", imf_annual_period_end="2024-12", imf_real_gdp_growth="2.8", imf_priv_debt_gdp="145.0")
        r25 = dict(base_empty, economy_iso2="US", month="2025-12", imf_annual_period_end="2025-12", imf_real_gdp_growth="3.1", imf_priv_debt_gdp="")
        r26 = dict(base_empty, economy_iso2="US", month="2026-06", imf_annual_period_end="2026-12", imf_real_gdp_growth="2.5", imf_priv_debt_gdp="")
        r26_12 = dict(base_empty, economy_iso2="US", month="2026-11", imf_annual_period_end="2026-12", imf_real_gdp_growth="2.5", imf_priv_debt_gdp="")
        lk = {("US", "2024-12"): r24, ("US", "2025-12"): r25, ("US", "2026-06"): r26, ("US", "2026-11"): r26_12}
        sel, _ = _select_macro_row_option_b(lk, "US", "2026-06")
        self.assertEqual(sel["imf_real_gdp_growth"], "3.1")
        self.assertEqual(sel["imf_priv_debt_gdp"], "145.0")
        self.assertEqual(sel["imf_annual_period_end"], "2025-12")
        # 2026-12 period_end is NOT visible at 2026-11
        sel11, _ = _select_macro_row_option_b(lk, "US", "2026-11")
        self.assertEqual(sel11["imf_annual_period_end"], "2025-12")

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        s2_real = real_paths["raw_dir"] / "stage2_measures"
        if (s2_real / "imf_weo_NGDP_RPCH.json").is_file():
            from stages.stage3_align import build_stage2_macro_monthly_panel
            cal_ms = [f"{yr}-{m:02d}" for yr in range(2025, 2027) for m in range(1, 13) if f"{yr}-{m:02d}" <= "2026-11"]
            _, rlk, _ = build_stage2_macro_monthly_panel(s2_real, cal_ms)
            if ("US", "2026-11") in rlk and rlk[("US", "2026-11")].get("imf_real_gdp_growth"):
                self.assertEqual(rlk[("US", "2026-11")]["imf_annual_period_end"], "2026-12")

    def test_oecd_ea20_to_xm_mapping(self):
        from core.stage4_parsers import load_oecd_cli_multi
        from stages.stage4_scale_up import STAGE4_OPEN_MACRO_SPECS

        oecd_spec = next(sp for sp in STAGE4_OPEN_MACRO_SPECS if sp["fetch_id"] == "oecd_stes_cli_fixed")
        self.assertIn("EA20", oecd_spec["url"])
        self.assertNotIn("EA19", oecd_spec["url"])

        with tempfile.TemporaryDirectory() as td_str:
            csv_p = Path(td_str) / "oecd.csv"
            csv_p.write_text(
                "REF_AREA,FREQ,MEASURE,ADJUSTMENT,UNIT_MEASURE,TIME_PERIOD,OBS_VALUE\n"
                "EA20,M,LI,AA,IX,2024-01,100.5\n"
                "EA20,M,LI,AA,IX,2024-02,100.8\n"
                "EA19,M,LI,AA,IX,2024-02,99.9\n"
                "EA20,M,BCICP,AA,IX,2024-03,98.0\n",
                encoding="utf-8",
            )
            data, aud = load_oecd_cli_multi(csv_p, return_audit=True)
            self.assertAlmostEqual(data["XM"]["2024-01"], 100.5, places=4)
            self.assertAlmostEqual(data["XM"]["2024-02"], 99.9, places=4)
            self.assertNotIn("2024-03", data["XM"])
            self.assertEqual(aud["oecd_rejected_tag_rows"], 1)

    def test_stage4_day2_sources_alpha_vantage_isolation_and_no_deleted_specs(self):
        from stages.stage4_scale_up import STAGE4_OPEN_MACRO_SPECS, plan_stage4_us_train_expansion, run_scale_up_fetch

        fids = {sp["fetch_id"] for sp in STAGE4_OPEN_MACRO_SPECS}
        self.assertNotIn("cbc_EG37M01en", fids)

        # Empty exp_rows with min_exploration_share > 0 fails closed with s00_cap == 0!
        nest = [
            {"entity_id": "E1", "jurisdiction_exchange": "US", "primary_symbol": "S00A", "all_symbols": "S00A", "side": "train_company", "sampling_stratum_id": "S00_very_complete", "stratum_draw_rank": "1"},
            {"entity_id": "E2", "jurisdiction_exchange": "US", "primary_symbol": "S14A", "all_symbols": "S14A", "side": "train_company", "sampling_stratum_id": "S14_rest", "stratum_draw_rank": "1"},
        ]
        # Mark S14A already fetched -> exp_rows is empty -> s00_cap MUST be 0!
        empty_exp_plan = plan_stage4_us_train_expansion(
            nest, nest, {"S14A"}, s00_target_add=1, exploration_stratum_id="S14_rest", exploration_target_add=1, max_us_companies=2, min_exploration_share=0.20
        )
        self.assertEqual(empty_exp_plan, [])

        # sources=["alpha_vantage"] skips open macro & TWSE fetches cleanly!
        with tempfile.TemporaryDirectory() as tmp:
            fp, _, g2_doc = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(Path(tmp), include_batch1=True)
            cfg_av = {
                "frozen": True,
                "decisions": g2_doc["decisions"],
                "sources": ["alpha_vantage"],
                "us_exploration_stratum": "S17_sim:1",
                "max_us_companies": 0,
                "max_runtime_seconds": 60,
            }
            called_urls = []
            with unittest.mock.patch("stages.stage4_scale_up.fetch_url_bounded", side_effect=lambda u, *a, **kw: called_urls.append(u)), contextlib.redirect_stdout(io.StringIO()):
                rc = run_scale_up_fetch(fp, cfg_av, ["--segments", "scale-up-fetch", "--sources", "alpha_vantage"])
            self.assertEqual(rc, 0)
            self.assertEqual(called_urls, [])

    def test_fetch_guard_atomic_no_error_html_and_utc_quota_excludes_deleted_raw(self):
        from core.fetch_guard import fetch_url_bounded, load_fetch_pages_module
        from core.indexes import append_download_index_row, count_requests_in_utc_day

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            out_p = td / "bad.json"
            idx_p = td / "Download index.tsv"
            fp_mod = load_fetch_pages_module(BUILD_PATHS_FOR_TEST["fetch_pages_script"])

            class _Http404Resp:
                status = 404
                headers = {}
                def geturl(self):
                    return "https://example.com/missing"
                def read(self, n=-1):
                    return b"<html>404 Not Found</html>"
                def __enter__(self):
                    return self
                def __exit__(self, *a):
                    return False

            def _raise_http_404(req, timeout=60):
                import urllib.error
                raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(b"<html>404</html>"))

            class _MockOpener:
                def open(self, req, timeout=60):
                    return _raise_http_404(req, timeout=timeout)

            with unittest.mock.patch("urllib.request.build_opener", return_value=_MockOpener()):
                res = fetch_url_bounded("https://example.com/missing", out_p, fetch_pages_module=fp_mod, min_free_disk_gb=0.0)
            self.assertEqual(res["http_status"], 404)
            self.assertEqual(res["error"], "HTTP 404")
            self.assertFalse(out_p.exists())
            self.assertEqual(list(td.glob(".tmp_*")), [])

            append_download_index_row(idx_p, {
                "source_id": "alpha_vantage",
                "redacted_url": "https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=AAA",
                "http_status": "200",
                "bytes": "10",
                "sha256": "a" * 64,
                "relative_path": "x",
                "event_kind": "stage3_batch1_fetch",
                "replaces_sha256": "",
                "notes": "real",
            })
            append_download_index_row(idx_p, {
                "source_id": "alpha_vantage",
                "redacted_url": "https://www.alphavantage.co/query?function=SPLITS&symbol=AAA",
                "http_status": "200",
                "bytes": "0",
                "sha256": "",
                "relative_path": "",
                "event_kind": "deleted_redundant_raw",
                "replaces_sha256": "a" * 64,
                "notes": "cleanup",
            })
            self.assertEqual(count_requests_in_utc_day(idx_p, "alpha_vantage", url_substring="/query?"), 1)

    def test_detect_us_splits_terminal_bar(self):
        from stages.stage3_lock_and_fetch import detect_us_splits_needed_from_monthly_adjusted

        term_split = {
            "Monthly Adjusted Time Series": {
                "2026-10-31": {"4. close": "100.0", "5. adjusted close": "100.0", "7. dividend amount": "0.0"},
                "2026-11-30": {"4. close": "50.0", "5. adjusted close": "100.0", "7. dividend amount": "0.0"},
            }
        }
        need, reason = detect_us_splits_needed_from_monthly_adjusted(term_split)
        self.assertTrue(need)
        self.assertEqual(reason, "terminal_bar_adj_close_mismatch")

    def test_partial_retain_no_overwrite_and_cli_explicit_default_precedence(self):
        from run_data_pipeline import build_arg_parser, load_effective_config

        with tempfile.TemporaryDirectory() as td_str:
            cfg_p = Path(td_str) / "cfg.json"
            cfg_p.write_text(json.dumps({"max_tw_companies": 3, "max_us_companies": 4}), encoding="utf-8")
            raw_no_flag = ["--segments", "verify-pipeline", "--config", str(cfg_p)]
            args_a = build_arg_parser().parse_args(raw_no_flag)
            exp_a = set(vars(build_arg_parser(suppress_defaults=True).parse_args(raw_no_flag)).keys())
            eff_a = load_effective_config(args_a, explicit_cli_dests=exp_a)
            self.assertEqual(eff_a["max_tw_companies"], 3)

            # Passing default value explicitly on CLI MUST override config 3 -> 12!
            raw_explicit = ["--segments", "verify-pipeline", "--config", str(cfg_p), "--max-tw-companies", "12"]
            args_b = build_arg_parser().parse_args(raw_explicit)
            exp_b = set(vars(build_arg_parser(suppress_defaults=True).parse_args(raw_explicit)).keys())
            eff_b = load_effective_config(args_b, explicit_cli_dests=exp_b)
            self.assertEqual(eff_b["max_tw_companies"], 12)

            c_neg, _, err_neg = _run_cli(["--segments", "verify-pipeline", "--max-requests", "-1"])
            self.assertEqual(c_neg, 2)
            self.assertIn("must be >= 0", err_neg)

            # Partial-retain hygiene in evaluate-value: existing report_path MUST NOT be overwritten when overwrite=False and verdict_tsv is missing
            fp, g1_doc, _ = TestStage4bDefectMitigationsDEF19to24("_build_fake_fetch_repo")._build_fake_fetch_repo(Path(td_str) / "repo", include_batch1=False)
            rep_p = fp["processed_dir"] / "evaluation" / "stage3_value_report.md"
            rep_p.parent.mkdir(parents=True, exist_ok=True)
            rep_p.write_text("KEEP_SENTINEL\n", encoding="utf-8")
            from core.retention import decide_batch_overwrite_action
            actions = decide_batch_overwrite_action([rep_p, rep_p.parent / "missing.tsv"], overwrite=False, overwrite_mode="confirm", confirm_fn=lambda _: True)
            self.assertEqual(actions[rep_p], "retain")


BUILD_PATHS_FOR_TEST = build_project_paths(find_repo_root(PIPELINE_DIR))


class TestPhase3RemediationFixes(unittest.TestCase):
    """Comprehensive pure-function, independent-SciPy-oracle, and synthetic end-to-end verification tests for Phase 3."""

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_eval_purged_tb_h1_boundary_rows_purged(self):
        months = [add_months("2015-01", i) for i in range(12)]
        rows = []
        for c in range(4):
            for ym in months:
                rows.append({
                    "entity_id": f"SIM_C{c}",
                    "buy_month": ym,
                    "sell_month": add_months(ym, 1),
                    "month": ym,
                })
        folds = build_purged_time_block_folds(rows, tier="tier2", horizon_months=1, n_blocks=3)
        self.assertEqual(len(folds), 3)
        for fld in folds:
            tr = fld["train_mask"]
            te = fld["test_mask"]
            self.assertFalse(bool(_NP_CHECK.any(tr & te)))
            te_idxs = _NP_CHECK.flatnonzero(te)
            tr_idxs = _NP_CHECK.flatnonzero(tr)
            te_min_buy = min(int(rows[int(i)]["buy_month"][:4]) * 12 + int(rows[int(i)]["buy_month"][5:7]) - 1 for i in te_idxs)
            te_max_sell = max(int(rows[int(i)]["sell_month"][:4]) * 12 + int(rows[int(i)]["sell_month"][5:7]) - 1 for i in te_idxs)
            for ti in tr_idxs:
                b_int = int(rows[int(ti)]["buy_month"][:4]) * 12 + int(rows[int(ti)]["buy_month"][5:7]) - 1
                s_int = int(rows[int(ti)]["sell_month"][:4]) * 12 + int(rows[int(ti)]["sell_month"][5:7]) - 1
                self.assertTrue(s_int < te_min_buy or b_int > te_max_sell)
            # Boundary rows sharing endpoints [te_min_buy, te_max_sell] must be excluded from BOTH masks
            unassigned = [i for i in range(len(rows)) if not (tr[i] or te[i])]
            if folds.index(fld) == 1:
                self.assertGreater(len(unassigned), 0)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_eval_unified_bh_updates_section74_and_form_dependent(self):
        from core.run_record import sha256_file
        from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS

        real_v3_p = PIPELINE_DIR / "gate1_parameters_v3.json"
        v3_text = real_v3_p.read_text(encoding="utf-8")
        v3_doc = json.loads(v3_text)
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))

        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            (tmp_root / ".git").mkdir()
            (tmp_root / ".gitignore").write_text("Secrets/\n", encoding="utf-8")
            t_paths = build_project_paths(tmp_root)
            t_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            t_paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())
            v3_copy = t_paths["pipeline_dir"] / "gate1_parameters_v3.json"
            v3_copy.parent.mkdir(parents=True, exist_ok=True)
            v3_copy.write_text(v3_text, encoding="utf-8")

            # Build 40 companies (30 TW in S00, 10 US in S07) plus S05 pool matching gate1_parameters_v3.json s05_feasible_pool_override
            rng = _NP_CHECK.random.default_rng(20261215)
            em_rows = []
            for c_i in range(40):
                is_us = c_i >= 30
                em_rows.append({
                    "entity_id": f"SIM_{'US' if is_us else 'TW'}_{c_i:03d}",
                    "jurisdiction_exchange": "US" if is_us else "TW",
                    "exchange_group": "US" if is_us else "TW",
                    "home_economy_group": "US" if is_us else "TW",
                    "primary_symbol": f"SYM{c_i:03d}",
                    "all_symbols": f"SYM{c_i:03d}",
                    "issuer_name": f"Sim {c_i}",
                    "sec_cik": "",
                    "active_or_delisted": "active",
                    "ipo_date": "2008-01-01",
                    "delisting_date": "",
                    "is_very_complete_v1": "no" if is_us else "yes",
                    "domestic_vs_foreign_filer": "domestic",
                    "sampling_stratum_id": "S07_rest" if is_us else "S00_very_complete",
                    "side": "train_company",
                    "train_cv_fold": str((c_i % 5) + 1),
                })
            s05_sid = "S05_rest|exchange_group=TW|active_or_delisted=delisted"
            for s_i in range(264):
                is_tr = s_i < 211
                is_pre04 = (s_i < 50) if is_tr else (s_i >= 254)
                em_rows.append({
                    "entity_id": f"SIM_S05_{s_i:03d}",
                    "jurisdiction_exchange": "TW",
                    "exchange_group": "TW",
                    "home_economy_group": "TW",
                    "primary_symbol": f"9S{s_i:02d}",
                    "all_symbols": f"9S{s_i:02d}",
                    "issuer_name": f"S05 {s_i}",
                    "sec_cik": "",
                    "active_or_delisted": "delisted",
                    "ipo_date": "1998-01-01",
                    "delisting_date": "2002-06-01" if is_pre04 else "2019-06-01",
                    "is_very_complete_v1": "no",
                    "domestic_vs_foreign_filer": "domestic",
                    "sampling_stratum_id": s05_sid,
                    "side": "train_company" if is_tr else "locked_test_company",
                    "train_cv_fold": str((s_i % 5) + 1) if is_tr else "",
                })
            locks_dir = t_paths["processed_dir"] / "locks"
            locks_dir.mkdir(parents=True, exist_ok=True)
            with open(locks_dir / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for er in em_rows:
                    wr.writerow(er)
            with open(locks_dir / "calendar_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=["month", "is_in_window"], delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for m_i in range(36):
                    wr.writerow({"month": add_months("2015-01", m_i), "is_in_window": "yes"})
            t_paths["dataset_index"].write_text("dataset_id\tstage\trelative_path\trow_count\tsha256\tfetch_date\tkeeping_class\tnotes\n", encoding="utf-8")
            t_paths["download_index"].write_text("source_id\turl\tsha256\n", encoding="utf-8")

            aligned_dir = t_paths["processed_dir"] / "aligned_base"
            aligned_dir.mkdir(parents=True, exist_ok=True)
            cpi_m = [float(rng.normal(0.0, 1.0)) for _ in range(36)]
            debt_m = [float(rng.normal(0.0, 1.0)) for _ in range(36)]
            with open(aligned_dir / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh1, open(
                aligned_dir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline=""
            ) as fh2:
                w1 = csv.DictWriter(fh1, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w2 = csv.DictWriter(fh2, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                w1.writeheader()
                w2.writeheader()
                for t_i in range(36):
                    bm = add_months("2015-01", t_i)
                    sm = add_months(bm, 1)
                    for c_i, er in enumerate(em_rows[:40]):
                        lagw = 0.04 + 0.015 * ((t_i + c_i) % 3)
                        # Plant a subtle positive effect on m ONLY in tier2 cpi, zero in tier1 debt
                        m_t2 = 0.018 * cpi_m[t_i] + float(rng.standard_t(5.0) * 0.03)
                        m_t1 = float(rng.standard_t(5.0) * 0.05)
                        w_v = max(0.005, 0.02 + 0.6 * lagw + float(abs(rng.normal(0.0, 0.003))))
                        common = {
                            "entity_id": er["entity_id"],
                            "jurisdiction_exchange": er["jurisdiction_exchange"],
                            "home_economy_iso2": er["jurisdiction_exchange"],
                            "sampling_stratum_id": er["sampling_stratum_id"],
                            "side": "train_company",
                            "train_cv_fold": er["train_cv_fold"],
                            "target_status": "observed_full_month",
                            "lag1_w_gap": str(lagw),
                            "imf_cpi_annual_pct": str(cpi_m[t_i]),
                            "imf_gov_debt_gdp": str(debt_m[t_i]),
                            "macro_input_period_end": bm,
                            "w_gap": str(w_v),
                        }
                        r1 = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                        r1.update(common)
                        r1.update({"month": bm, "cutoff_2018_role": "in_cutoff_train_months", "m_direction": str(m_t1)})
                        w1.writerow(r1)
                        r2 = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                        r2.update(common)
                        r2.update({"buy_month": bm, "sell_month": sm, "horizon_months": "1", "cutoff_2018_pair_role": "in_cutoff_train_pair", "m_direction": str(m_t2)})
                        w2.writerow(r2)

            # Force single-cell inflation verdict = 'Gain shown', while unified_bh flips inflation out of BH rejection to check Section 7.4 + form_dependent sync!
            cfg_eval = {
                "frozen": True,
                "gate1_parameters_v3_sha256": sha256_file(v3_copy),
                "decisions": v3_doc["decisions"],
                "d02_preregistration": {
                    "cutoff_month": "2018-12",
                    "run_g1_23_real_se_check": False,
                    "n1_placebo": 19,
                    "n_total_placebo": 19,
                    "min_back_to_back_periods": 3,
                    "primary_tests": [
                        {"tier": "tier1", "horizon_months": 1, "families": ["gov_debt_gdp", "inflation"]},
                        {"tier": "tier2", "horizon_months": 1, "families": ["gov_debt_gdp", "inflation"]},
                    ],
                },
            }
            cfg_p = t_paths["pipeline_dir"] / "eval_unified_cfg.json"
            cfg_p.write_text(json.dumps(cfg_eval), encoding="utf-8")

            from core import scoring as _sc_mod
            # Deterministic mock on evaluate_bh_fdr_exact so single-cell (<=2 tests) rejects 'inflation', while unified (>2 tests) rejects NONE
            orig_bh = _sc_mod.evaluate_bh_fdr_exact
            def _mock_bh(exc, ncop, *, fdr_level_text="0.10", dependence_mode="bh"):
                res = orig_bh(exc, ncop, fdr_level_text=fdr_level_text, dependence_mode=dependence_mode)
                if dependence_mode == "bh":
                    if len(exc) <= 2 and "inflation" in exc:
                        res["rejected_test_ids"] = ["inflation"]
                        res["n_rejected"] = 1
                    elif len(exc) > 2:
                        res["rejected_test_ids"] = []
                        res["n_rejected"] = 0
                return res

            from stages import stage3_evaluate as _ev_mod
            with unittest.mock.patch.object(_ev_mod, "evaluate_bh_fdr_exact", side_effect=_mock_bh):
                c_ok, out_ok, err_ok = _run_cli(
                    ["--config", str(cfg_p), "--segments", "evaluate-value", "--stage", "stage3", "--overwrite", "--overwrite-mode", "direct"],
                    repo_root=tmp_root,
                )
            self.assertEqual(c_ok, 0, msg=f"out={out_ok}\nerr={err_ok}")
            rep = json.loads((t_paths["processed_dir"] / "stage3_eval" / "evaluate_value_report.json").read_text(encoding="utf-8"))
            vt_inf = rep["cells"]["tier2_h1"]["verdict_table"]["inflation"]
            self.assertNotEqual(vt_inf["verdict_bh_primary"], "Gain shown")
            expected_cls = classify_family_across_strata(
                vt_inf.get("vc_verdict", "not_evaluated"),
                vt_inf["verdict_bh_primary"],
                vt_inf["stratum_verdicts"],
            )
            self.assertEqual(vt_inf["family_class_section74"], expected_cls)
            alt_v_raw = vt_inf["alternate_form_verdict"]
            alt_cmp = "Gain shown" if alt_v_raw == "Exploratory signal (unadjusted)" else alt_v_raw
            self.assertEqual(vt_inf["form_dependent"], (alt_cmp != vt_inf["verdict_bh_primary"]))

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_eval_grid_bayes_loo_quadrature_coverage_nominal(self):
        rng = _NP_CHECK.random.default_rng(20261215)
        n_rep = 250
        s_vec = [0.005, 0.006, 0.007, 0.008, 0.010, 0.012]
        covered = 0
        for r_i in range(n_rep):
            mu_true = 0.02
            tau_true = 0.015
            thetas = rng.normal(mu_true, tau_true, size=6)
            y_obs = thetas + rng.normal(0.0, 1.0, size=6) * _NP_CHECK.array(s_vec)
            recs = [{"stratum_id": f"S{k}", "theta_hat": float(y_obs[k]), "se": float(s_vec[k])} for k in range(6)]
            res = compute_adaptive_grid_bayes_pooling(recs, scale_mult=5.0, grid_points=60)
            self.assertEqual(len(res["leave_one_out_transfer"]), 6)
            loo0 = res["leave_one_out_transfer"][0]
            self.assertIn("loo_obs_pred_q05", loo0)
            self.assertIn("loo_obs_pred_q95", loo0)
            self.assertIn("loo_obs_cdf", loo0)
            if loo0["inside_predictive_90_with_obs_se"]:
                covered += 1
        emp_cov = covered / float(n_rep)
        # Nominal 90% quadrature interval (old additive linear SD gives ~98%+)
        self.assertGreaterEqual(emp_cov, 0.83)
        self.assertLessEqual(emp_cov, 0.96)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_eval_alternate_rank_midrank_permutation_invariance(self):
        from stages.stage3_evaluate import extract_family_dataset

        base_vals = [10.0, 10.0, 20.0, 10.0, 30.0]
        rows_a = [
            {"id": f"R{i}", "buy_month": "2018-01", "val": str(v)}
            for i, v in enumerate(base_vals)
        ]
        perm = [3, 4, 0, 2, 1]
        rows_b = [rows_a[p] for p in perm]
        ka, Xa, _ = extract_family_dataset(rows_a, ("val",), level="company", form_mode="alternate", tier="tier2")
        kb, Xb, _ = extract_family_dataset(rows_b, ("val",), level="company", form_mode="alternate", tier="tier2")
        map_a = {rows_a[idx]["id"]: float(Xa[pos, 0]) for pos, idx in enumerate(ka)}
        map_b = {rows_b[idx]["id"]: float(Xb[pos, 0]) for pos, idx in enumerate(kb)}
        for rid, va in map_a.items():
            self.assertAlmostEqual(va, map_b[rid], places=12)
        # Tied rows {R0, R1, R3} must share exact midrank (2.0 - 0.5) / 5 = 0.30
        self.assertAlmostEqual(map_a["R0"], 0.30, places=12)
        self.assertAlmostEqual(map_a["R1"], 0.30, places=12)
        self.assertAlmostEqual(map_a["R3"], 0.30, places=12)
        self.assertAlmostEqual(map_a["R2"], 0.70, places=12)
        self.assertAlmostEqual(map_a["R4"], 0.90, places=12)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_eval_economy_decade_and_missingness_use_purged_tb_and_2019_2022(self):
        from stages import stage3_evaluate as _ev_mod

        rng = _NP_CHECK.random.default_rng(20261215)
        em = [
            {"entity_id": f"E_{i:02d}", "sampling_stratum_id": "S00_very_complete", "side": "train_company", "train_cv_fold": str((i % 5) + 1)}
            for i in range(12)
        ]
        rows = []
        months_dec = ("2008-06", "2008-07", "2008-08", "2008-09", "2015-01", "2015-02", "2015-03", "2015-04", "2020-01", "2020-02", "2020-03", "2020-04", "2020-05", "2020-06")
        for m_idx, ym in enumerate(months_dec):
            for i in range(12):
                miss = (ym in ("2015-01", "2020-01") and i < 6)
                lagw = 0.04 + 0.03 * ((m_idx + i) % 4)
                rows.append({
                    "entity_id": f"E_{i:02d}",
                    "home_economy_iso2": "US",
                    "sampling_stratum_id": "S00_very_complete",
                    "side": "train_company",
                    "train_cv_fold": str((i % 5) + 1),
                    "buy_month": ym,
                    "sell_month": add_months(ym, 1),
                    "month": ym,
                    "horizon_months": "1",
                    "m_direction": str(float(rng.normal(0.0, 0.04))),
                    "w_gap": str(max(0.01, 0.02 + 0.80 * lagw + float(abs(rng.normal(0.0, 0.004))))),
                    "lag1_w_gap": str(lagw),
                    "imf_cpi_annual_pct": "" if miss else str(float(rng.normal(2.0, 0.5))),
                })
        calls_tb = []
        calls_co = []
        orig_tb = _ev_mod.build_purged_time_block_folds
        orig_co = _ev_mod.build_company_split_folds
        with unittest.mock.patch.object(_ev_mod, "build_purged_time_block_folds", side_effect=lambda *a, **kw: (calls_tb.append(len(a[0])), orig_tb(*a, **kw))[1]), unittest.mock.patch.object(
            _ev_mod, "build_company_split_folds", side_effect=lambda *a, **kw: (calls_co.append(len(a[0])), orig_co(*a, **kw))[1]
        ):
            bat22 = evaluate_family_battery(
                rows,
                em,
                tier="tier2",
                horizon_months=1,
                cutoff_month="2022-12",
                primary_family_ids=["inflation"],
                n1_placebo=19,
                n_total_override=19,
                run_section75=False,
                m_distribution="student_t",
            )
        self.assertEqual(bat22["status"], "ok")
        inf_det = bat22["primary_family_details"]["inflation"]
        self.assertIn("2019_2022", inf_det["decade_stability"])
        # Economy-level missingness_flag_only_gain + decade_stability must use purged_time_block rather than falling back to company_split
        self.assertGreater(len(calls_tb), 2)

    def test_binary_smd_disjoint_groups_nonzero_imbalanced(self):
        from core.stratification import compute_binary_smd, compute_frame_balance_table

        self.assertEqual(compute_binary_smd([True, True], [False, False]), math.inf)
        self.assertEqual(compute_binary_smd([False, False], [True, True]), -math.inf)
        self.assertEqual(compute_binary_smd([True, True], [True, True]), 0.0)
        sim_ent = [
            {"entity_id": "US1", "exchange_group": "US", "active_or_delisted": "active", "sec_tagged_reporter": "yes", "listing_era": "2010_on", "domestic_vs_foreign_filer": "domestic", "is_very_complete": True},
            {"entity_id": "US2", "exchange_group": "US", "active_or_delisted": "active", "sec_tagged_reporter": "yes", "listing_era": "2010_on", "domestic_vs_foreign_filer": "domestic", "is_very_complete": True},
            {"entity_id": "TW1", "exchange_group": "TW", "active_or_delisted": "active", "sec_tagged_reporter": "no", "listing_era": "2010_on", "domestic_vs_foreign_filer": "domestic", "is_very_complete": False},
        ]
        bal = compute_frame_balance_table(sim_ent)
        us_row = next(r for r in bal if r["attribute"] == "exchange_is_US")
        self.assertGreater(abs(us_row["smd"]), 0.1)
        self.assertEqual(us_row["imbalanced_smd_gt_0_1"], "yes")

    def test_scoring_time_block_se_fail_closed_and_nan_guards(self):
        from core.scoring import compute_paired_time_block_se

        dp = {"C1": 0.5, "C2": 0.5}
        cands = [
            {"model_id": "A", "cost_rank": 0, "company_means": {"C1": -0.5, "C2": -0.5}, "fold_ipw_scores": [-0.5]},
            {"model_id": "B", "cost_rank": 1, "company_means": {"C1": -0.4, "C2": -0.4}, "fold_ipw_scores": [-0.4]},
        ]
        with self.assertRaises(ValueError):
            select_winner_cheapest_within_50pct_bound(cands, dp, use_time_block_se_floor=True)
        # Unknown stratum override must fail closed
        with self.assertRaises(ValueError):
            compute_realized_stratum_ipw_weights(["C1"], [{"entity_id": "C1", "sampling_stratum_id": "S0", "side": "train_company"}], feasible_pool_overrides={"NO_SUCH_STRATUM": {"n_side_pool": 1}})
        # Non-finite guards across scoring helpers
        with self.assertRaises(ValueError):
            compute_midpoint_and_gap_target(float("nan"), 10.0, 10.0)
        with self.assertRaises(ValueError):
            invert_midpoint_and_gap_target(float("inf"), 0.1)
        with self.assertRaises(ValueError):
            compute_ipw_company_mean_score({"C1": [float("nan")]}, dp)
        with self.assertRaises(ValueError):
            compute_paired_score_difference_se({"C1": float("inf"), "C2": 0.0}, {"C1": 0.0, "C2": 0.0}, dp)
        with self.assertRaises(ValueError):
            compute_paired_time_block_se([0.1, float("nan")], [0.0, 0.0])
        with self.assertRaises(ValueError):
            compute_log_return_mae_rmse_pct([float("nan")], [0.0])

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_diag_adaptive_split_rate_unbiased_and_ifrs_recycled_safe(self):
        from core.precollection_and_ablation_diagnostics import _has_xbrl_split_hint, evaluate_multiquadrant_guardrailed_targeting

        # IFRS taxonomy split hint check
        ifrs_doc = {"facts": {"ifrs-full": {"SubdivisionOfShares": {"units": {"shares": []}}}}}
        self.assertTrue(_has_xbrl_split_hint(ifrs_doc))

        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            proc = d / "processed"
            raw = d / "raw"
            (proc / "locks").mkdir(parents=True)
            (proc / "aligned_base").mkdir(parents=True)
            (raw / "sec_bulk").mkdir(parents=True)
            av_dir = raw / "stage3_prices" / "av_us"
            av_dir.mkdir(parents=True)

            em = []
            nest = []
            # 8 non-recycled fetched US companies (2 with splits, 1 explicit empty splits, 5 adaptively skipped monthly_adj only) + 2 recycled symbol collisions
            for i in range(10):
                is_rec = i >= 8
                sym = "RECYC" if is_rec else f"U{i:02d}"
                cik = f"{1000 + i:010d}"
                em.append({
                    "entity_id": f"E_US_{i:03d}",
                    "jurisdiction_exchange": "US",
                    "exchange_group": "US",
                    "home_economy_group": "US",
                    "active_or_delisted": "active",
                    "listing_era": "2000_2009",
                    "sec_tagged_reporter": "yes",
                    "domestic_vs_foreign_filer": "domestic",
                    "sec_size_class": "accelerated",
                    "is_very_complete_v1": "yes",
                    "sampling_stratum_id": "S00_very_complete",
                    "side": "train_company",
                    "ipo_date": "2005-01-01",
                    "delisting_date": "",
                    "primary_symbol": sym,
                    "all_symbols": sym,
                    "sec_cik": cik,
                    "train_cv_fold": "1",
                })
                nest.append(dict(em[-1], stratum_draw_rank=i + 1))

            with open(proc / "locks" / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=list(em[0].keys()), delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for r in em:
                    wr.writerow(r)
            with open(proc / "stage3_nested_draw_order_train.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=list(nest[0].keys()), delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for r in nest:
                    wr.writerow(r)
            (proc / "aligned_base" / "aligned_tier2_train.tsv").write_text(
                "entity_id\tside\ttarget_status\thorizon_months\tbuy_month\tsell_month\tjurisdiction_exchange\thome_economy_iso2\n",
                encoding="utf-8",
            )
            with zipfile.ZipFile(raw / "sec_bulk" / "companyfacts.zip", "w") as zf:
                zf.writestr("CIK0000001000.json", json.dumps(ifrs_doc))

            for i in range(8):
                sym = f"U{i:02d}"
                (av_dir / f"{sym}_monthly_adj.json").write_text(
                    json.dumps({"Monthly Adjusted Time Series": {"2018-12-31": {"8. split coefficient": "1.0"}}}),
                    encoding="utf-8",
                )
                if i < 2:
                    (av_dir / f"{sym}_splits.json").write_text(json.dumps({"data": [{"effective_date": "2015-06-01", "split_factor": "2.0"}]}), encoding="utf-8")
                elif i == 2:
                    (av_dir / f"{sym}_splits.json").write_text(json.dumps({"data": []}), encoding="utf-8")
            (av_dir / "RECYC_splits.json").write_text(json.dumps({"data": [{"effective_date": "2014-01-02"}]}), encoding="utf-8")

            res = evaluate_multiquadrant_guardrailed_targeting(d)
            sqm = res["empirical_split_quota_model"]
            self.assertEqual(sqm["n_open_us_train_split_checked"], 8)
            self.assertEqual(sqm["n_with_observed_splits"], 2)
            self.assertEqual(sqm["n_adaptively_inferred_without_splits_file"], 5)
            self.assertEqual(sqm["n_excluded_recycled_symbols"], 2)
            self.assertAlmostEqual(sqm["empirical_split_rate"], 0.25, places=6)
            self.assertEqual(sqm["xbrl_stock_split_hint_confusion"]["tp"], 1)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_diag_best_changed_even_median_10kt_unified_shares_and_floor_cap(self):
        from core.precollection_and_ablation_diagnostics import (
            _exact_median,
            compute_plan53_empirical_bayes_sh_allocation,
            count_us8_sec_aligned_families_in_window,
            summarize_option3a_vs_3b_sensitivity,
        )

        # 1. Even-length median fix
        self.assertAlmostEqual(_exact_median([10.0, 20.0, 40.0, 80.0]), 30.0, places=12)
        self.assertAlmostEqual(_exact_median([10.0, 20.0, 40.0]), 20.0, places=12)

        # 2. Multihorizon best_changed_3a_vs_3b propagation
        sa = {"kish_n_eff_baseline": {"option3a_train_161": {"n_eff_kish": 50.0}, "option3b_train_211_sensitivity": {"n_eff_kish": 48.0}}}
        sc = {"missingness_mechanism_option2a": []}
        sd = {
            "h1_scopes": {},
            "multihorizon_purged_tb_stability": {
                "tw_only": {
                    "h12": {
                        "status": "ok",
                        "winner_3a": "M0_intercept",
                        "winner_3b": "M0_intercept",
                        "strictly_highest_3a": "M1a_pred_heterosk_lagw",
                        "strictly_highest_3b": "M3_pred_heterosk_hurdle_log_t",
                        "winner_changed_3a_vs_3b": False,
                        "best_changed_3a_vs_3b": True,
                    }
                }
            },
        }
        se = summarize_option3a_vs_3b_sensitivity(sa, sc, sd)
        self.assertEqual(se["n_strictly_best_flips_3a_vs_3b"], 1)
        self.assertTrue(se["comparisons"][0]["best_changed"])

        # 3. Short-period 10-KT + unified/scale-anomalous shares in count_us8_sec_aligned_families_in_window
        short_10kt = [{
            "record_kind": "core_statement",
            "form": "10-KT",
            "form_bucket": "quarterly",
            "flow_duration_basis": "ytd_only_no_ttm",
            "assets": "100.0",
            "equity": "50.0",
            "net_income": "10.0",
            "buybacks_cash": "5.0",
            "operating_cash_flow": "12.0",
            "capex": "2.0",
            "shares_outstanding": "1000.0",
            "incalculable_reason": "sec_xbrl_shares_scale_anomaly",
        }]
        self.assertEqual(count_us8_sec_aligned_families_in_window(short_10kt), 0)
        # Valid unified 12m-spaced BS + DEI share records unlock shares_payouts, valuation_book, and earnings_yield
        valid_1y = [
            {
                "record_kind": "dei_shares_cover",
                "form": "10-Q",
                "period_end": "2016-12-31",
                "shares_outstanding": "950.0",
            },
            {
                "record_kind": "core_statement",
                "form": "10-K",
                "form_bucket": "annual",
                "flow_duration_basis": "12m_annual",
                "period_end": "2017-12-31",
                "assets": "100.0",
                "equity": "50.0",
                "net_income": "10.0",
                "shares_outstanding": "1000.0",
            },
        ]
        self.assertEqual(count_us8_sec_aligned_families_in_window(valid_1y), 3)

        # 4. Plan §5.3 constrained floor30 pool cap waterfilling
        pool = {"S_SMALL": 5, "S_MED": 35, "S_LARGE": 200}
        q1_rows = [
            {"sampling_stratum_id": sid, "entity_id": f"{sid}_{k}", "m_direction": str(0.01 * (k + 1)), "w_gap": str(0.05 + 0.02 * k)}
            for sid, nh in pool.items()
            for k in range(min(3, nh))
        ]
        alloc = compute_plan53_empirical_bayes_sh_allocation(q1_rows, pool, min_stratum_floor=30, total_budget=230)
        a1 = alloc["allocation_by_alpha"]["alpha_1"]
        for top in a1["top5_eb_shares"]:
            self.assertLessEqual(top["floor30_budget_n"], float(pool[top["stratum_id"]]) + 1e-6)
        self.assertLessEqual(a1["floor30_constrained_allocation"]["effective_capped_budget"], 230.0 + 1e-6)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_calib_shifted_lognorm_norm_loc_t_sell_month_and_timeblocked_inner_mlp(self):
        from scipy import integrate as sp_int
        from core.calibration_diagnostics import _build_inner_cal_mask, _fit_and_score_w_family, run_simulated_null_calibration_check

        rng = _NP_CHECK.random.default_rng(20261215)
        w_tr = _NP_CHECK.exp(rng.normal(-2.0, 0.5, size=300))
        w_tr[:15] = 0.0
        # 1. Truncated shifted_lognormal integrates to 1.0 over [0, +inf)
        def _pdf_shifted(x):
            ll, _, _ = _fit_and_score_w_family(w_tr, _NP_CHECK.array([x]), "shifted_lognormal_c0001")
            return float(10.0 ** ll[0])

        integral, _ = sp_int.quad(_pdf_shifted, 0.0, 200.0, limit=100)
        self.assertAlmostEqual(integral, 1.0, places=4)
        _, pit_pos, p0_none = _fit_and_score_w_family(w_tr, _NP_CHECK.array([0.001, 0.2, 1.5]), "shifted_lognormal_c0001")
        self.assertIsNone(p0_none)
        self.assertTrue(bool(_NP_CHECK.all((pit_pos >= 0.0) & (pit_pos <= 1.0))))

        # 2. _build_inner_cal_mask chronological purge under purged_time_block vs company split
        rows_sub = []
        eids = []
        for c in range(6):
            for m in range(20):
                bm = add_months("2015-01", m)
                sm = add_months(bm, 1)
                rows_sub.append({"entity_id": f"E{c}", "buy_month": bm, "sell_month": sm, "month": bm})
                eids.append(f"E{c}")
        tr_idxs = _NP_CHECK.arange(len(rows_sub))
        in_tr_tb, in_val_tb = _build_inner_cal_mask("purged_time_block", tr_idxs, eids, rows_sub=rows_sub)
        max_tr_sell = max(rows_sub[int(tr_idxs[i])]["sell_month"] for i in _NP_CHECK.flatnonzero(in_tr_tb))
        min_val_buy = min(rows_sub[int(tr_idxs[i])]["buy_month"] for i in _NP_CHECK.flatnonzero(in_val_tb))
        self.assertLess(max_tr_sell, min_val_buy)
        in_tr_co, in_val_co = _build_inner_cal_mask("company_split", tr_idxs, eids, rows_sub=rows_sub)
        self.assertEqual(set(eids[int(tr_idxs[i])] for i in _NP_CHECK.flatnonzero(in_tr_co)) & set(eids[int(tr_idxs[i])] for i in _NP_CHECK.flatnonzero(in_val_co)), set())

        # 3. Simulated null calibration verifies sell_month = add_months(ym, 1) (purging active!)
        with unittest.mock.patch("core.calibration_diagnostics.build_purged_time_block_folds", wraps=build_purged_time_block_folds) as m_folds:
            null_res = run_simulated_null_calibration_check(master_seed="20261211", n_worlds=2, n_placebo=10, n_companies=8, n_months=20)
            self.assertEqual(null_res["n_worlds"], 2)
            passed_rows = m_folds.call_args[0][0]
            self.assertGreater(passed_rows[0]["sell_month"], passed_rows[0]["buy_month"])

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_diag_spearman_and_vif_collinearity(self):
        from core.precollection_and_ablation_diagnostics import _compute_group_vif_audit, run_feature_redundancy_and_missingness_audit

        rng = _NP_CHECK.random.default_rng(20261215)
        n = 150
        x1 = rng.normal(0.0, 1.0, size=n)
        x2 = rng.normal(0.0, 1.0, size=n)
        x3 = 0.7 * x1 + 0.7 * x2  # pairwise |r| ~ 0.70, exact VIF = inf (capped 1e12)!
        x_monotone = _NP_CHECK.exp(3.0 * x1)  # Spearman=1.0, Pearson < 0.85!
        self.assertLess(abs(float(_NP_CHECK.corrcoef(x1, x_monotone)[0, 1])), 0.85)
        rows = []
        em = []
        for i in range(n):
            eid = f"E_{i % 15:02d}"
            if i < 15:
                em.append({"entity_id": eid, "side": "train_company", "sampling_stratum_id": "S00_very_complete", "delisting_date": ""})
            rows.append({
                "entity_id": eid,
                "jurisdiction_exchange": "US",
                "train_cv_fold": str((i % 5) + 1),
                "buy_month": add_months("2010-01", i // 5),
                "sell_month": add_months("2010-01", (i // 5) + 1),
                "m_direction": str(float(rng.normal(0.0, 0.05))),
                "w_gap": str(0.08 + 0.02 * ((i // 5) % 3)),
                "lag1_w_gap": str(0.06 + 0.02 * ((i // 5) % 3)),
                "cbpol_rate": str(float(x1[i])),
                "us_fedfunds_rate": str(float(x_monotone[i])),
                "col_sum": str(float(x3[i])),
                "col_b": str(float(x2[i])),
            })
        vif_res = _compute_group_vif_audit(rows, [("exact_3way", ("cbpol_rate", "col_b", "col_sum"))], min_complete=50)
        self.assertTrue(vif_res[0]["has_vif_ge_10"])
        self.assertGreaterEqual(len(vif_res[0]["exact_collinear_columns"]), 1)

        ctx = {
            "t2_h1_rows": rows,
            "entity_master_rows": em,
            "t2_fieldnames": ["entity_id", "jurisdiction_exchange", "train_cv_fold", "buy_month", "sell_month", "m_direction", "w_gap", "cbpol_rate", "us_fedfunds_rate"],
        }
        sc = run_feature_redundancy_and_missingness_audit(ctx)
        sp_pairs = sc["collinear_pairs_abs_spearman_ge_090"]
        self.assertTrue(any({p["col_a"], p["col_b"]} == {"cbpol_rate", "us_fedfunds_rate"} for p in sp_pairs))

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_def02_student_t_mle_and_hurdle_integral_oracles(self):
        from scipy import integrate as sp_int
        from scipy import optimize as sp_opt
        from scipy import stats as sp_stats
        from stages.stage3_evaluate import _fit_student_t_em_fixed_df

        rng = _NP_CHECK.random.default_rng(20261215)
        n = 120
        X = rng.normal(0.0, 1.0, size=(n, 2))
        m = 0.01 + 0.04 * X[:, 0] - 0.02 * X[:, 1] + rng.standard_t(4.0, size=n) * 0.05
        w = _NP_CHECK.exp(rng.normal(-2.0, 0.5, size=n))
        w[:8] = 0.0

        # 1. Independent scipy.optimize.minimize oracle for fixed-df Student-t unpenalized MLE
        A = _NP_CHECK.column_stack([_NP_CHECK.ones(n), X])
        nu = 4.0
        beta_em, scale2_em = _fit_student_t_em_fixed_df(A, m, nu, reg=None, var_floor=1e-12)
        def _t_nll(params):
            b = params[:3]
            s = math.exp(params[3])
            return -float(_NP_CHECK.sum(sp_stats.t.logpdf(m - A @ b, df=nu, loc=0.0, scale=s)))
        opt = sp_opt.minimize(_t_nll, x0=_NP_CHECK.array([0.0, 0.0, 0.0, math.log(0.05)]), method="BFGS")
        self.assertTrue(float(_NP_CHECK.max(_NP_CHECK.abs(beta_em - opt.x[:3]))) < 1e-6)
        self.assertAlmostEqual(math.sqrt(scale2_em), math.exp(float(opt.x[3])), places=6)

        # 2. Independent scipy.integrate.quad integral == 1.0 for m marginal and Hurdle-LogNormal(w >= 0)
        mod = fit_hurdle_lognormal_joint(X, m, w, m_distribution="student_t", fixed_m_df=nu)
        x0 = _NP_CHECK.zeros((1, 2))
        int_m, _ = sp_int.quad(lambda mv: float(10.0 ** score_hurdle_lognormal_joint(mod, x0, _NP_CHECK.array([mv]), _NP_CHECK.array([0.1]))["m_log10"][0]), -10.0, 10.0, limit=120)
        int_w_pos, _ = sp_int.quad(lambda wv: float(10.0 ** score_hurdle_lognormal_joint(mod, x0, _NP_CHECK.array([0.0]), _NP_CHECK.array([wv]))["w_log10"][0]), 1e-9, 100.0, limit=120)
        self.assertAlmostEqual(int_m, 1.0, places=4)
        self.assertAlmostEqual(float(mod["p0_hat"]) + int_w_pos, 1.0, places=4)

    def test_def11_direct_paired_time_block_se_oracle(self):
        from core.scoring import compute_paired_time_block_se

        f_cand = [-0.10, -0.05, 0.02, -0.08, -0.04]
        f_best = [-0.12, -0.06, -0.01, -0.09, -0.05]
        diffs = [a - b for a, b in zip(f_cand, f_best)]
        k = len(diffs)
        d_bar = sum(diffs) / k
        oracle_se = math.sqrt((sum((d - d_bar) ** 2 for d in diffs) / (k - 1)) / k)
        got = compute_paired_time_block_se(f_cand, f_best)
        self.assertAlmostEqual(got["paired_diff"], d_bar, places=12)
        self.assertAlmostEqual(got["paired_se_time_block"], oracle_se, places=12)

        dp = {"C1": 0.5, "C2": 0.5}
        sel = select_winner_cheapest_within_50pct_bound(
            [
                {"model_id": "BEST", "cost_rank": 3, "company_means": {"C1": -0.049, "C2": -0.049}, "fold_ipw_scores": f_best},
                {"model_id": "CAND", "cost_rank": 1, "company_means": {"C1": -0.050, "C2": -0.050}, "fold_ipw_scores": f_cand},
            ],
            dp,
            use_time_block_se_floor=True,
        )
        cand_row = next(r for r in sel["ladder_table"] if r["model_id"] == "CAND")
        self.assertAlmostEqual(cand_row["paired_se_time_block"], oracle_se, places=12)
        self.assertAlmostEqual(cand_row["paired_se"], oracle_se, places=12)

    def test_welch_goyal_forbidden_columns_mutation_invariant(self):
        def _write_wg(path, extra_cols):
            cols = [("yyyymm", 201501), ("AAA", 0.035), ("BAA", 0.045), ("svar", 0.0021), ("ntis", 0.012)] + extra_cols
            hdr_cells = "".join(f'<c r="{chr(65 + i)}1" t="inlineStr"><is><t>{k}</t></is></c>' for i, (k, _) in enumerate(cols))
            val_cells = "".join(f'<c r="{chr(65 + i)}2"><v>{v}</v></c>' for i, (_, v) in enumerate(cols))
            sxml = f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1">{hdr_cells}</row><row r="2">{val_cells}</row></sheetData></worksheet>'
            wb = '<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Monthly" sheetId="1" r:id="rId1"/></sheets></workbook>'
            rels = '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'
            with zipfile.ZipFile(path, "w") as zf:
                zf.writestr("xl/workbook.xml", wb)
                zf.writestr("xl/_rels/workbook.xml.rels", rels)
                zf.writestr("xl/worksheets/sheet1.xml", sxml)

        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "wg1.xlsx"
            p2 = Path(td) / "wg2.xlsx"
            _write_wg(p1, [("lty", 0.025), ("ltr", 0.010), ("corpr", 0.015), ("LTY", 0.999)])
            _write_wg(p2, [("lty", 99.0), ("ltr", -55.0), ("corpr", 123.0), ("LTY", -99.0)])
            r1 = load_welch_goyal_monthly(p1)
            r2 = load_welch_goyal_monthly(p2)
            self.assertEqual(r1, r2)
            for forb in WELCH_GOYAL_FORBIDDEN_COLS:
                self.assertNotIn(forb, r1)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_e2e_synthetic_stage1_stage2_stage3_stage4_segments(self):
        from core.run_record import sha256_file

        # 1. Stage 1 & Stage 2 pure flow + Stage 3 locks + align-entries -> evaluate-value -> replay-run --strict
        v3_text = (PIPELINE_DIR / "gate1_parameters_v3.json").read_text(encoding="utf-8")
        v3_doc = json.loads(v3_text)
        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))

        av_csv = "symbol,name,exchange,assetType,ipoDate,delistingDate,status\nSYM00,Alpha Corp,NYSE,Stock,2005-01-01,,Active\n"
        st1_rows, _ = parse_alpha_vantage_listings_csv(av_csv, "active")
        self.assertEqual(normalize_issuer_name_for_exact_match(st1_rows[0]["name"]), "alpha")
        self.assertEqual(len(parse_period_to_months("2015-Q1")), 3)

        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            (tmp_root / ".git").mkdir()
            (tmp_root / ".gitignore").write_text("Secrets/\n", encoding="utf-8")
            t_paths = build_project_paths(tmp_root)
            t_paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            t_paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            t_paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())
            v3_copy = t_paths["pipeline_dir"] / "gate1_parameters_v3.json"
            v3_copy.parent.mkdir(parents=True, exist_ok=True)
            v3_copy.write_text(v3_text, encoding="utf-8")

            # Build Stage 3 master locks (10 US + 2 TW train, 4 locked test)
            em_rows = []
            for i in range(12):
                is_tw = i >= 10
                em_rows.append({
                    "entity_id": f"E_{'TW' if is_tw else 'US'}_{i:04d}",
                    "jurisdiction_exchange": "TW" if is_tw else "US",
                    "exchange_group": "TW" if is_tw else "US",
                    "home_economy_group": "TW" if is_tw else "US",
                    "primary_symbol": f"9{i:03d}" if is_tw else f"U{i:02d}",
                    "all_symbols": f"9{i:03d}" if is_tw else f"U{i:02d}",
                    "issuer_name": f"Corp {i}",
                    "sec_cik": f"{2000 + i:010d}" if not is_tw else "",
                    "active_or_delisted": "active",
                    "ipo_date": "2008-01-01",
                    "delisting_date": "",
                    "is_very_complete_v1": "yes",
                    "domestic_vs_foreign_filer": "domestic",
                    "sampling_stratum_id": "S00_very_complete",
                    "side": "train_company",
                    "train_cv_fold": str((i % 5) + 1),
                })
            for i in range(4):
                em_rows.append({
                    "entity_id": f"E_US_{90 + i:04d}",
                    "jurisdiction_exchange": "US",
                    "exchange_group": "US",
                    "home_economy_group": "US",
                    "primary_symbol": f"TST{i:02d}",
                    "all_symbols": f"TST{i:02d}",
                    "issuer_name": f"Test {i}",
                    "sec_cik": "",
                    "active_or_delisted": "active",
                    "ipo_date": "2008-01-01",
                    "delisting_date": "",
                    "is_very_complete_v1": "yes",
                    "domestic_vs_foreign_filer": "domestic",
                    "sampling_stratum_id": "S00_very_complete",
                    "side": "locked_test_company",
                    "train_cv_fold": "",
                })
            s05_sid = "S05_rest|exchange_group=TW|active_or_delisted=delisted"
            for s_i in range(264):
                is_tr = s_i < 211
                is_pre04 = (s_i < 50) if is_tr else (s_i >= 254)
                em_rows.append({
                    "entity_id": f"E_TW_S05_{s_i:03d}",
                    "jurisdiction_exchange": "TW",
                    "exchange_group": "TW",
                    "home_economy_group": "TW",
                    "primary_symbol": f"9S{s_i:02d}",
                    "all_symbols": f"9S{s_i:02d}",
                    "issuer_name": f"S05 {s_i}",
                    "sec_cik": "",
                    "active_or_delisted": "delisted",
                    "ipo_date": "1998-01-01",
                    "delisting_date": "2002-06-01" if is_pre04 else "2019-06-01",
                    "is_very_complete_v1": "no",
                    "domestic_vs_foreign_filer": "domestic",
                    "sampling_stratum_id": s05_sid,
                    "side": "train_company" if is_tr else "locked_test_company",
                    "train_cv_fold": str((s_i % 5) + 1) if is_tr else "",
                })
            locks_dir = t_paths["processed_dir"] / "locks"
            locks_dir.mkdir(parents=True, exist_ok=True)
            with open(locks_dir / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=list(em_rows[0].keys()), delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for er in em_rows:
                    wr.writerow(er)
            with open(locks_dir / "calendar_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=["month", "is_in_window"], delimiter="\t", lineterminator="\n")
                wr.writeheader()
                for m_i in range(36):
                    wr.writerow({"month": add_months("2014-01", m_i), "is_in_window": "yes"})

            # Synthetic US monthly adjusted + splits + TW FMSRFK/TWTAUU + minimal BIS policy rate + IMF WEO
            us_dir = t_paths["raw_dir"] / "stage3_prices" / "av_us"
            tw_dir = t_paths["raw_dir"] / "stage3_prices" / "twse_fmsrfk"
            us_dir.mkdir(parents=True, exist_ok=True)
            tw_dir.mkdir(parents=True, exist_ok=True)
            rng = _NP_CHECK.random.default_rng(20261215)
            months_36 = [add_months("2014-01", k) for k in range(36)]
            for i in range(10):
                sym = f"U{i:02d}"
                ts = {}
                px = 40.0 + i
                vol_state = float(rng.normal(0.0, 0.8))
                for ym in months_36:
                    px = max(10.0, px * math.exp(float(rng.normal(0.005, 0.05))))
                    # Company-specific persistent AR(1) volatility regime so lag1_w_gap clears reassignment placebo cleanly
                    vol_state = 0.88 * vol_state + float(rng.normal(0.0, 0.45))
                    half_band = min(0.35, max(0.015, 0.06 * math.exp(vol_state)))
                    ts[f"{ym}-28"] = {
                        "1. open": f"{px:.4f}",
                        "2. high": f"{px * (1.0 + half_band):.4f}",
                        "3. low": f"{px * (1.0 - 0.5 * half_band):.4f}",
                        "4. close": f"{px:.4f}",
                        "5. adjusted close": f"{px:.4f}",
                        "6. volume": "100000",
                        "7. dividend amount": "0.0000",
                    }
                (us_dir / f"{sym}_monthly_adj.json").write_text(json.dumps({"Monthly Adjusted Time Series": ts}), encoding="utf-8")
                (us_dir / f"{sym}_splits.json").write_text(json.dumps({"symbol": sym, "data": []}), encoding="utf-8")
            for i in range(10, 12):
                sym = f"9{i:03d}"
                vol_state = float(rng.normal(0.0, 0.8))
                px_tw = 48.0 + (i - 10)
                for yr in (2014, 2015, 2016):
                    rows_tw = []
                    for m in range(1, 13):
                        px_tw = max(15.0, px_tw * math.exp(float(rng.normal(0.004, 0.04))))
                        vol_state = 0.88 * vol_state + float(rng.normal(0.0, 0.45))
                        hb = min(0.35, max(0.015, 0.06 * math.exp(vol_state)))
                        rows_tw.append([f"{yr}", f"{m}", f"{px_tw * (1.0 + hb):.2f}", f"{px_tw * (1.0 - 0.5 * hb):.2f}", f"{px_tw:.2f}", f"{px_tw:.2f}", "1,000,000"])
                    (tw_dir / f"{sym}_{yr}.json").write_text(json.dumps({"stat": "OK", "data": rows_tw}), encoding="utf-8")
            s2_dir = t_paths["raw_dir"] / "stage2_measures"
            s2_dir.mkdir(parents=True, exist_ok=True)
            months_full = [add_months("2013-01", k) for k in range(156)]  # 2013-01 .. 2025-12
            with zipfile.ZipFile(s2_dir / "bis_WS_CBPOL_csv_col.zip", "w") as zf:
                hdr = "REF_AREA,FREQ," + ",".join(months_full) + "\n"
                us_r = "US,M," + ",".join(f"{0.25 + 0.05 * k:.2f}" for k in range(156)) + "\n"
                zf.writestr("bis_WS_CBPOL.csv", hdr + us_r)
            with zipfile.ZipFile(s2_dir / "bis_WS_LONG_CPI_csv_col.zip", "w") as zf:
                hdr = "REF_AREA,FREQ,UNIT_MEASURE," + ",".join(months_full) + "\n"
                us_c = "US,M,628," + ",".join(f"{100.0 + 0.1 * k:.2f}" for k in range(156)) + "\n"
                tw_c = "TW,M,628," + ",".join(f"{100.0 + 0.08 * k:.2f}" for k in range(156)) + "\n"
                zf.writestr("bis_WS_LONG_CPI.csv", hdr + us_c + tw_c)
            with zipfile.ZipFile(s2_dir / "bis_WS_XRU_csv_col.zip", "w") as zf:
                hdr = "REF_AREA,FREQ,COLLECTION," + ",".join(months_full) + "\n"
                us_x = "US,M,A," + ",".join("1.0" for _ in range(156)) + "\n"
                tw_x = "TW,M,A," + ",".join("30.0" for _ in range(156)) + "\n"
                zf.writestr("bis_WS_XRU.csv", hdr + us_x + tw_x)
            (s2_dir / "imf_weo_PCPIPCH.json").write_text(
                json.dumps({"values": {"PCPIPCH": {c: {str(yr): 2.0 for yr in range(2012, 2027)} for c in ("USA", "TWN")}}}),
                encoding="utf-8",
            )
            t_paths["dataset_index"].write_text("dataset_id\tstage\trelative_path\trow_count\tsha256\tfetch_date\tkeeping_class\tnotes\n", encoding="utf-8")
            t_paths["download_index"].write_text("source_id\turl\tsha256\n", encoding="utf-8")

            c_al, out_al, err_al = _run_cli(["--config", str(v3_copy), "--segments", "align-entries", "--overwrite", "--overwrite-mode", "direct"], repo_root=tmp_root)
            self.assertEqual(c_al, 0, msg=f"out={out_al}\nerr={err_al}")
            al_rec = t_paths["run_records_dir"] / "align-entries_run_record.json"
            c_rep1, out_rep1, err_rep1 = _run_cli(["--segments", "replay-run", "--strict", "--run-record", str(al_rec)], repo_root=tmp_root)
            self.assertEqual(c_rep1, 0, msg=f"out={out_rep1}\nerr={err_rep1}")
            self.assertIn("replay_matches\tyes", out_rep1)
            self.assertIn("replay_differences\t0", out_rep1)

            cfg_eval = {
                "frozen": True,
                "gate1_parameters_v3_sha256": sha256_file(v3_copy),
                "decisions": v3_doc["decisions"],
                "d02_preregistration": {
                    "cutoff_month": "2018-12",
                    "run_g1_23_real_se_check": False,
                    "n1_placebo": 19,
                    "n_total_placebo": 19,
                    "primary_tests": [{"tier": "tier2", "horizon_months": 1, "families": ["policy_short_rates"]}],
                },
            }
            cfg_ep = t_paths["pipeline_dir"] / "eval_e2e.json"
            cfg_ep.write_text(json.dumps(cfg_eval), encoding="utf-8")
            from stages import stage3_evaluate as s3e
            with unittest.mock.patch.multiple(s3e, DEFAULT_N1_PLACEBO=19, DEFAULT_MIN_N_TOTAL_PLACEBO=19):
                c_ev, out_ev, err_ev = _run_cli(["--config", str(cfg_ep), "--segments", "evaluate-value", "--stage", "stage3", "--overwrite", "--overwrite-mode", "direct"], repo_root=tmp_root)
                self.assertEqual(c_ev, 0, msg=f"out={out_ev}\nerr={err_ev}")
                ev_rec = t_paths["run_records_dir"] / "stage3_evaluate-value_run_record.json"
                c_rep2, out_rep2, err_rep2 = _run_cli(["--segments", "replay-run", "--strict", "--run-record", str(ev_rec)], repo_root=tmp_root)
                self.assertEqual(c_rep2, 0, msg=f"out={out_rep2}\nerr={err_rep2}")
                self.assertIn("replay_matches\tyes", out_rep2)
                self.assertIn("replay_differences\t0", out_rep2)

    def test_sec_comparative_column_future_concept_not_poisoning_bucket_filed_date(self):
        from stages.stage3_align import _select_latest_annual_fundamental, _select_latest_statement_fundamental

        # 2018-12-31 10-K originally filed 2019-02-20, plus a later comparative column (filed 2020-02-18) for a newly added tag
        cf_doc = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"end": "2018-12-31", "val": 1000.0, "form": "10-K", "filed": "2019-02-20", "accn": "0001"}]}},
                    "NetIncomeLoss": {"units": {"USD": [{"start": "2018-01-01", "end": "2018-12-31", "val": 120.0, "form": "10-K", "filed": "2019-02-20", "accn": "0001"}]}},
                    "Revenues": {"units": {"USD": [{"start": "2018-01-01", "end": "2018-12-31", "val": 500.0, "form": "10-K", "filed": "2019-02-20", "accn": "0001"}]}},
                    "PaymentsOfDividends": {"units": {"USD": [{"start": "2018-01-01", "end": "2018-12-31", "val": 30.0, "form": "10-K", "filed": "2019-02-20", "accn": "0001"}]}},
                    "PaymentsForRepurchaseOfCommonStock": {"units": {"USD": [{"start": "2018-01-01", "end": "2018-12-31", "val": 50.0, "form": "10-K", "filed": "2020-02-18", "accn": "0002"}]}},
                }
            }
        }
        rows, _, aud = parse_sec_companyfacts_for_entity("E_COMP_01", "0000001234", cf_doc, return_audit=True)
        self.assertGreaterEqual(aud["sec_comparative_future_concept_rejected"], 1)
        r18 = next(r for r in rows if r["period_end"] == "2018-12-31" and r["form"] == "10-K")
        self.assertEqual(r18["filed_date"], "2019-02-20")
        self.assertEqual(r18["buybacks_cash"], "")
        self.assertAlmostEqual(float(r18["dividends_paid"]), 30.0, places=6)
        sel_stmt = _select_latest_statement_fundamental(rows, "2019-07", mode="tier2_option_b")
        sel_ann = _select_latest_annual_fundamental(rows, "2019-07", mode="tier2_option_b")
        self.assertIsNotNone(sel_stmt)
        self.assertIsNotNone(sel_ann)
        self.assertEqual(sel_stmt["filed_date"], "2019-02-20")
        self.assertEqual(sel_ann["filed_date"], "2019-02-20")

    def test_sec_pre_asc606_goods_revenue_tag_and_dual_guard(self):
        # 1. Pure goods issuer reporting pre-ASC-606 sole SalesRevenueGoodsNet in 2017 + later comparative ASC 606 tag in 2019
        cf_pure = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"end": "2017-12-31", "val": 1000.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "NetIncomeLoss": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 80.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "OperatingIncomeLoss": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 100.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "SalesRevenueGoodsNet": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 500.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "RevenueFromContractWithCustomerExcludingAssessedTax": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 505.0, "form": "10-K", "filed": "2019-02-25", "accn": "0002"}]}},
                }
            }
        }
        rows_p, _, aud_p = parse_sec_companyfacts_for_entity("E_PRE606_PURE", "0000001235", cf_pure, return_audit=True)
        r_p = next(r for r in rows_p if r["period_end"] == "2017-12-31" and r["form"] == "10-K")
        self.assertEqual(r_p["filed_date"], "2018-02-26")
        self.assertEqual(r_p["xbrl_revenue_tag_used"], "us-gaap:SalesRevenueGoodsNet")
        self.assertAlmostEqual(float(r_p["operating_margin"]), 0.2, places=6)
        self.assertEqual(aud_p["sec_dual_partial_revenue_rejected"], 0)

        # 2. Mixed issuer reporting BOTH GoodsNet and ServicesNet without any total tag at original vintage -> fail closed!
        cf_dual = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"end": "2017-12-31", "val": 1000.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "OperatingIncomeLoss": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 100.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "SalesRevenueGoodsNet": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 300.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                    "SalesRevenueServicesNet": {"units": {"USD": [{"start": "2017-01-01", "end": "2017-12-31", "val": 200.0, "form": "10-K", "filed": "2018-02-26", "accn": "0001"}]}},
                }
            }
        }
        rows_d, _, aud_d = parse_sec_companyfacts_for_entity("E_PRE606_DUAL", "0000001236", cf_dual, return_audit=True)
        r_d = next(r for r in rows_d if r["period_end"] == "2017-12-31" and r["form"] == "10-K")
        self.assertEqual(r_d["revenue"], "")
        self.assertEqual(r_d["operating_margin"], "")
        self.assertGreaterEqual(aud_d["sec_dual_partial_revenue_rejected"], 1)

    def test_cleanroom_primary_key_diff_catches_entries_and_row_drops(self):
        import importlib.util

        spec_tables = (
            ("entries_monthly.tsv", ("entity_id", "month")),
            ("macro_monthly_panel.tsv", ("economy_iso2", "month")),
            ("sec_fundamentals_train.tsv", ("entity_id", "period_end", "form", "record_kind", "flow_duration_basis")),
            ("aligned_tier1_train.tsv", ("entity_id", "month")),
            ("aligned_tier2_train.tsv", ("entity_id", "buy_month", "horizon_months")),
        )

        def _write_cleanroom_fixture(base_dir: Path, entries_rows):
            (base_dir / "aligned_base").mkdir(parents=True, exist_ok=True)
            specs = [
                (base_dir / "entries_monthly.tsv", ["entity_id", "month", "adj_close"], entries_rows),
                (base_dir / "aligned_base" / "macro_monthly_panel.tsv", ["economy_iso2", "month", "cbpol_rate"], [{"economy_iso2": "US", "month": "2018-01", "cbpol_rate": "1.50"}]),
                (base_dir / "aligned_base" / "sec_fundamentals_train.tsv", ["entity_id", "period_end", "form", "record_kind", "flow_duration_basis", "assets"], [{"entity_id": "E1", "period_end": "2017-12-31", "form": "10-K", "record_kind": "core_statement", "flow_duration_basis": "12m_annual", "assets": "100.0"}]),
                (base_dir / "aligned_base" / "aligned_tier1_train.tsv", ["entity_id", "month", "m_direction"], [{"entity_id": "E1", "month": "2018-01", "m_direction": "0.01"}]),
                (base_dir / "aligned_base" / "aligned_tier2_train.tsv", ["entity_id", "buy_month", "horizon_months", "m_direction"], [{"entity_id": "E1", "buy_month": "2018-01", "horizon_months": "1", "m_direction": "0.01"}]),
            ]
            for fp, cols, rows_list in specs:
                with open(fp, "w", encoding="utf-8", newline="") as fh:
                    wr = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
                    wr.writeheader()
                    for row in rows_list:
                        wr.writerow(row)

        def _inline_pk_diff(b_dir: Path, a_dir: Path):
            dropped_tot, changed_tot = 0, 0
            for fn, pk_cols in spec_tables:
                bp = (b_dir / fn) if (b_dir / fn).is_file() else (b_dir / "aligned_base" / fn)
                ap = (a_dir / fn) if (a_dir / fn).is_file() else (a_dir / "aligned_base" / fn)
                with open(bp, encoding="utf-8", newline="") as f1:
                    b_map = {tuple(r[k] for k in pk_cols): r for r in csv.DictReader(f1, delimiter="\t")}
                with open(ap, encoding="utf-8", newline="") as f2:
                    a_map = {tuple(r[k] for k in pk_cols): r for r in csv.DictReader(f2, delimiter="\t")}
                dropped_tot += len(set(b_map) - set(a_map))
                changed_tot += sum(1 for pk in (set(b_map) & set(a_map)) if b_map[pk] != a_map[pk])
            return {"ok": dropped_tot == 0 and changed_tot == 0, "dropped": dropped_tot, "changed": changed_tot}

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            base_rows = [
                {"entity_id": "E1", "month": "2018-01", "adj_close": "10.0"},
                {"entity_id": "E1", "month": "2018-02", "adj_close": "11.0"},
            ]
            mut_rows = [
                {"entity_id": "E1", "month": "2018-01", "adj_close": "10.0"},
                {"entity_id": "E1", "month": "2018-02", "adj_close": "99.9"},
            ]
            drop_rows = [
                {"entity_id": "E1", "month": "2018-01", "adj_close": "10.0"},
            ]
            _write_cleanroom_fixture(td / "before", base_rows)
            _write_cleanroom_fixture(td / "same", base_rows)
            _write_cleanroom_fixture(td / "mutated", mut_rows)
            _write_cleanroom_fixture(td / "dropped", drop_rows)

            self.assertTrue(_inline_pk_diff(td / "before", td / "same")["ok"])
            self.assertFalse(_inline_pk_diff(td / "before", td / "mutated")["ok"])
            self.assertFalse(_inline_pk_diff(td / "before", td / "dropped")["ok"])

            # If a canonical cleanroom module exists in-repo (e.g. during pre-cleanup verification), exercise it cleanly
            cands = list(PIPELINE_DIR.parent.glob("Independent Verification Archive*/independent_phases0_5_verifier.py"))
            for vpath in cands[:1]:
                sp = importlib.util.spec_from_file_location("cleanroom_verifier_tmp", str(vpath))
                mod = importlib.util.module_from_spec(sp)
                sp.loader.exec_module(mod)
                self.assertTrue(mod.compare_aligned_dirs_by_primary_key(td / "before", td / "same", strict_equal_mode=True)["ok"])
                r_mut = mod.compare_aligned_dirs_by_primary_key(td / "before", td / "mutated", strict_equal_mode=True)
                self.assertFalse(r_mut["ok"])
                self.assertEqual(r_mut["tables"]["entries_monthly.tsv"]["changed_row_count"], 1)
                self.assertIn("adj_close", r_mut["tables"]["entries_monthly.tsv"]["top_changed_cols"])
                r_drp = mod.compare_aligned_dirs_by_primary_key(td / "before", td / "dropped", strict_equal_mode=True)
                self.assertFalse(r_drp["ok"])
                self.assertEqual(r_drp["tables"]["entries_monthly.tsv"]["dropped_pk_count"], 1)


class TestPlantedDefectMutationGates(unittest.TestCase):
    """Fail-closed mutation tests injecting real planted defects and asserting detectors fail non-zero."""

    def test_mutation_forged_locked_test_in_sec_and_aligned(self):
        from core.source_mapping_and_sanity_audit import audit_raw_to_aligned_data_integrity
        from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, ENTRIES_MONTHLY_COLUMNS, MACRO_PANEL_COLUMNS, SEC_FUNDAMENTALS_COLUMNS

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            (paths["processed_dir"] / "locks").mkdir(parents=True)
            (paths["processed_dir"] / "locks" / "entity_master_v1.tsv").write_text("entity_id\tsampling_stratum_id\tside\nLK_MUT\tS00\tlocked_test_company\n", encoding="utf-8")
            adir = paths["processed_dir"] / "aligned_base"
            adir.mkdir(parents=True)
            for fn, cols in (("entries_monthly.tsv", ENTRIES_MONTHLY_COLUMNS), ("macro_monthly_panel.tsv", MACRO_PANEL_COLUMNS), ("sec_fundamentals_train.tsv", SEC_FUNDAMENTALS_COLUMNS), ("aligned_tier2_train.tsv", ALIGNED_TIER2_COLUMNS)):
                (adir / fn).write_text("\t".join(cols) + "\n", encoding="utf-8")
            with open(adir / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                row.update({"entity_id": "LK_MUT", "side": "train_company", "month": "2018-06"})
                w.writerow(row)
            with self.assertRaises(LockViolationError):
                audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)

    def test_mutation_replay_crash_and_auditor_failure_exit_nonzero(self):
        from core import source_mapping_and_sanity_audit as audit_mod
        from stages.stage0 import run_replay_run

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            paths["run_records_dir"].mkdir(parents=True)
            rec = paths["run_records_dir"] / "align-entries_run_record.json"
            rec.write_text(json.dumps({
                "schema_version": "run_record_v2",
                "segment": "align-entries",
                "seed_text": "20261211",
                "command_argv": ["--segments", "align-entries"],
                "parameters_sha256": "deadbeef" * 8,
                "inputs_sha256": {},
                "outputs_sha256": {},
                "summary": {"status": "ok"},
            }), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                rc_strict = run_replay_run(paths, {"run_record": str(rec), "dry_run": True, "strict": True}, ["--segments", "replay-run", "--strict"])
            self.assertEqual(rc_strict, 1)

            paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            paths["source_registry"].write_bytes(build_project_paths(find_repo_root(PIPELINE_DIR))["source_registry"].read_bytes())
            with unittest.mock.patch.object(audit_mod, "find_repo_root", return_value=td):
                with contextlib.redirect_stdout(io.StringIO()):
                    rc_aud = audit_mod.main(["--audit-contract"])
            self.assertEqual(rc_aud, 1)

    def test_mutation_home_path_leak_blocked(self):
        from stages.stage0 import _compute_verify_pipeline_checks

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())
            for lock_f in ("gate1_parameters_v1.json", "gate1_parameters_v2.json", "gate1_parameters_v3.json", "gate1_parameters_v4.json"):
                (paths["pipeline_dir"] / lock_f).write_bytes((real_paths["pipeline_dir"] / lock_f).read_bytes())
            (paths["project_dir"] / "Data Sources.md").write_bytes((real_paths["project_dir"] / "Data Sources.md").read_bytes())
            ref_rel = Path("Data Downloads") / "Reference tools" / "check_reference_list.py"
            (paths["project_dir"] / ref_rel).parent.mkdir(parents=True, exist_ok=True)
            (paths["project_dir"] / ref_rel).write_bytes((real_paths["project_dir"] / ref_rel).read_bytes())
            snap_dir = paths["pipeline_dir"] / "Replication snapshots"
            snap_dir.mkdir(parents=True, exist_ok=True)
            (snap_dir / "leak_test.json").write_text(json.dumps({"aligned_dir": "/" + "/".join(["home", "alice", "secret", "aligned"])}), encoding="utf-8")
            chk = _compute_verify_pipeline_checks(paths, "20261211")
            self.assertFalse(chk["snapshot_no_home_leaks_ok"])

    def test_mutation_dropped_h60_and_simpson_us_collapse_detected(self):
        from core.source_mapping_and_sanity_audit import compare_data_quality_metrics

        b = {
            "safety_invariants": {"locked_test_rows_total": 0, "lookahead_violations_total": 0, "sec_optionb_filing_lag_violations": 0, "tier1_mask_violations_total": 0, "tier1_mask_contract_violations": 0, "macro_schema_mismatch_count": 0},
            "macro_coverage_and_freshness": {"xm_imf_populated_indicators": 8, "oecd_cli_economies_with_data_count": 10, "gpr_home_country_non_null_months_by_iso2": {}, "macro_non_null_months": {}, "latest_populated_month": {}},
            "sec_dei_shadow_diagnostics": {"us_q3_h1_calendar_month_spread": {"roa": {"spread_pp": 10.0, "min_pct": 60.0}}},
            "plan_section6_completeness": {"Q1_18": {"n_rows_h1": 100, "n_rows_all_horizons": 400, "n_companies_h1": 10, "n_companies_all_horizons": 10, "share_h1": {"roa": 0.5}, "share_all_horizons": {"roa": 0.5}, "share_h1_us": {"roa": 0.8}, "share_h1_tw": {"roa": 0.2}}},
            "open_q1_h1_23_families": {},
            "families_ge_30_count": 0,
        }
        a = json.loads(json.dumps(b))
        a["plan_section6_completeness"]["Q1_18"]["n_rows_all_horizons"] = 100
        a["plan_section6_completeness"]["Q1_18"]["share_h1"]["roa"] = 0.6
        a["plan_section6_completeness"]["Q1_18"]["share_h1_us"]["roa"] = 0.5
        a["plan_section6_completeness"]["Q1_18"]["share_h1_tw"]["roa"] = 0.7
        res = compare_data_quality_metrics(b, a)
        self.assertFalse(res["all_valid_metrics_better_or_equal"])
        reg_m = {r["metric"] for r in res["regressions"]}
        self.assertIn("quad.Q1_18.n_rows_all_horizons", reg_m)
        self.assertIn("quad.Q1_18.share_h1_us.roa", reg_m)

    def test_mutation_verify_claims_diff_exits_nonzero(self):
        import verify_reproducible_claims as vrc

        fake_aud = {
            "claim_group_1_stage0_and_registry": {"stage0_probes_ok": 1, "stage0_probes_total": 1},
            "claim_group_2_stage1_and_g1_07": {"n_clean_operating_issuers": 10},
            "claim_group_3_stage2_and_g1_21_breaks": {"stage2_datasets_ok": 1, "stage2_datasets_total": 1, "g1_21_empirical_audit": {"tier2_imf_vs_bis_16_currency_summary": {}}},
            "claim_group_4_gate1_lock_and_draw_replay": {"manifest_sha256_all_match": True, "entity_master_replay_diffs": 1, "calendar_master_replay_diffs": 0, "nested_train_replay_diffs": 0, "batch1_train_replay_diffs": 0},
            "claim_group_5_stage3_checkpoint2_fetches": {"dynamically_verified_locked_test_companies_fetched": 0, "dynamically_verified_unknown_symbols_on_disk": 0, "dynamically_verified_cross_side_collisions_fetched": 0, "tw_total_monthly_rows": 0, "us_total_monthly_rows": 0, "total_fetched_monthly_rows_tw_plus_us": 0, "equal_high_low_months_across_fetched_rows": 0},
        }
        with unittest.mock.patch.object(vrc, "run_all_reproducible_audits", return_value=fake_aud):
            with contextlib.redirect_stdout(io.StringIO()):
                rc = vrc.main([])
        self.assertEqual(rc, 1)

    def test_mutation_top_level_gate1_override_refused(self):
        from core.locks import merge_frozen_gate1_with_addon_config

        with self.assertRaises(LockViolationError):
            merge_frozen_gate1_with_addon_config({"frozen": True, "decisions": {}, "gate1_parameters_v1_sha256": "abc"}, {"frozen": True, "decisions": {}, "gate1_parameters_v1_sha256": "xyz"})

    def test_mutation_single_existing_stage4_frozen_file_refused(self):
        from stages.stage4_scale_up import run_draw_samples_stage4

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            locks_d = paths["processed_dir"] / "locks"
            locks_d.mkdir(parents=True)
            (locks_d / "entity_master_v1.tsv").write_text("entity_id\n", encoding="utf-8")
            (locks_d / "stage4_test_side_sample_v1.tsv").write_text("frozen\n", encoding="utf-8")
            with self.assertRaises(LockViolationError):
                run_draw_samples_stage4(paths, {"frozen": True, "overwrite": True, "decisions": {"G2-01_stage4_scope_and_constraints": True}}, [])

    def test_mutation_unmasked_post_cutoff_tier1_refused(self):
        from core import source_mapping_and_sanity_audit as audit_mod
        from stages import stage3_align as s3a
        from stages.stage3_evaluate import _load_open_q1_rows_from_aligned_tsv, run_evaluate_value

        with self.assertRaises(LockViolationError):
            validate_open_training_request(
                [{"entity_id": "E1", "side": "train_company", "month": "2018-06", "input_period_end": "2019-02", "status_flag": "no"}],
                feature_columns=["roa"],
                cutoff_month="2018-12",
                tier="tier1",
            )

        # F4 planted bypass: fund masked at 2019-02, macro UNMASKED at 2019-06 > 2018-12 MUST be refused
        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            t1_p = td / "t1_bypass.tsv"
            with open(t1_p, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(s3a.ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row = {c: "" for c in s3a.ALIGNED_TIER1_COLUMNS}
                row.update({
                    "entity_id": "E1",
                    "side": "train_company",
                    "month": "2018-11",
                    "cutoff_2018_role": "in_cutoff_train_months",
                    "target_status": "observed_full_month",
                    "macro_input_period_end": "2019-06",
                    "fund_input_period_end": "2019-02",
                    "macro_tier1_masked_2018": "no",
                    "fund_tier1_masked_2018": "period_ends_after_cutoff",
                    "cbpol_rate": "9.99",
                })
                w.writerow(row)
            q1_rows, _ = _load_open_q1_rows_from_aligned_tsv(t1_p, tier="tier1", cutoff_month="2018-12")
            with self.assertRaises(LockViolationError):
                validate_open_training_request(q1_rows, feature_columns=["cbpol_rate"], cutoff_month="2018-12", tier="tier1")

            # F3 planted defect: omitting cbpol_rate from TIER1_MASK_MACRO_COLS MUST increase tier1_mask_contract_violations
            adir = paths["processed_dir"] / "aligned_base"
            adir.mkdir(parents=True)
            for fn, cols in (
                ("entries_monthly.tsv", s3a.ENTRIES_MONTHLY_COLUMNS),
                ("macro_monthly_panel.tsv", s3a.MACRO_PANEL_COLUMNS),
                ("sec_fundamentals_train.tsv", s3a.SEC_FUNDAMENTALS_COLUMNS),
                ("aligned_tier2_train.tsv", s3a.ALIGNED_TIER2_COLUMNS),
            ):
                (adir / fn).write_text("\t".join(cols) + "\n", encoding="utf-8")
            with open(adir / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(s3a.ALIGNED_TIER1_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row2 = dict(row, macro_tier1_masked_2018="period_ends_after_cutoff")
                w.writerow(row2)
            patched_tuple = tuple(c for c in s3a.TIER1_MASK_MACRO_COLS if c != "cbpol_rate")
            with unittest.mock.patch.object(s3a, "TIER1_MASK_MACRO_COLS", patched_tuple), unittest.mock.patch.object(
                audit_mod, "TIER1_MASK_MACRO_COLS", patched_tuple
            ):
                aud_m = audit_mod.audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)
            self.assertGreater(aud_m["safety_invariants"]["tier1_mask_contract_violations"], 0)

            # F2 planted bypass: tampered decisions WITHOUT gate1_parameters_v*_sha256 MUST still refuse via canonical Gate 1 merge
            paths["pipeline_dir"].mkdir(parents=True, exist_ok=True)
            (paths["pipeline_dir"] / "gate1_parameters_v3.json").write_bytes((PIPELINE_DIR / "gate1_parameters_v3.json").read_bytes())
            v3_tampered = json.loads((PIPELINE_DIR / "gate1_parameters_v3.json").read_text(encoding="utf-8"))
            v3_tampered["decisions"]["G1-24_thresholds_and_tolerances"]["n_eff_min"] = 2
            with contextlib.redirect_stdout(io.StringIO()):
                rc_tamper = run_evaluate_value(paths, v3_tampered, ["--segments", "evaluate-value"])
            self.assertEqual(rc_tamper, 2)

    def test_mutation_twt49u_future_bvps_eps_rejected(self):
        from core import source_mapping_and_sanity_audit as audit_mod
        from stages import stage3_align as s3a

        for cname in ("book_to_market", "earnings_yield"):
            c = audit_mod.CANONICAL_MEASURE_SOURCE_MAP[cname]
            self.assertNotIn("stage3_prices/twse_twt49u", c["raw_paths"])
        src_align = (PIPELINE_DIR / "stages" / "stage3_align.py").read_text(encoding="utf-8")
        fn_body = src_align[src_align.index("def run_align_entries(") :]
        self.assertNotIn("_select_twt49u_bvps_eps", fn_body)
        self.assertIn("BWIBBU_d", s3a._compute_firm_metrics_at_month.__doc__ or "BWIBBU_d")

    def test_mutation_unadjusted_tw_cap_reduction_flagged(self):
        from stages.stage3_align import compute_split_only_adjusted_tw_entries

        # Unrecorded 1-for-3 capital reduction jump (close 10->30, shares 900->300): MUST fail closed with unresolved_split!
        fms = [{
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交金額(A)", "成交股數(B)", "週轉率(%)"],
            "data": [
                ["96", "05", "10.0", "9.0", "10.0", "900", "90", "10.0"],
                ["96", "06", "31.0", "29.0", "30.0", "900", "30", "10.0"],
            ],
        }]
        rows, _ = compute_split_only_adjusted_tw_entries(fms, [])
        self.assertEqual(rows[-1]["entry_hl_status"], "unresolved_split")
        self.assertEqual(rows[-1]["intra_month_split_hl_contaminated"], "yes")

    def test_mutation_priority_before_filed_date_detected(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        cf_restated = {
            "facts": {
                "us-gaap": {
                    "Revenues": {"units": {"USD": [{"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2022-03-01", "fy": 2021, "fp": "FY", "val": 999.0}]}},
                    "SalesRevenueNet": {"units": {"USD": [{"form": "10-K", "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-03-01", "fy": 2020, "fp": "FY", "val": 250.0}]}},
                }
            }
        }
        rows, _, aud = parse_sec_companyfacts_for_entity("SIM_MUT_FD", "0000888001", cf_restated, return_audit=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["filed_date"], "2021-03-01")
        self.assertAlmostEqual(float(rows[0]["revenue"]), 250.0, places=4)

    def test_mutation_optionb_post_buy_filed_date_rejected(self):
        from core import source_mapping_and_sanity_audit as audit_mod
        from stages import stage3_align as s3a

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            adir = paths["processed_dir"] / "aligned_base"
            adir.mkdir(parents=True)
            for fn, cols in (
                ("entries_monthly.tsv", s3a.ENTRIES_MONTHLY_COLUMNS),
                ("macro_monthly_panel.tsv", s3a.MACRO_PANEL_COLUMNS),
                ("sec_fundamentals_train.tsv", s3a.SEC_FUNDAMENTALS_COLUMNS),
                ("aligned_tier1_train.tsv", s3a.ALIGNED_TIER1_COLUMNS),
            ):
                (adir / fn).write_text("\t".join(cols) + "\n", encoding="utf-8")
            with open(adir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(s3a.ALIGNED_TIER2_COLUMNS), delimiter="\t", lineterminator="\n")
                w.writeheader()
                row = {c: "" for c in s3a.ALIGNED_TIER2_COLUMNS}
                row.update({
                    "entity_id": "SIM_LAG",
                    "jurisdiction_exchange": "US",
                    "side": "train_company",
                    "buy_month": "2024-01",
                    "sell_month": "2024-02",
                    "horizon_months": "1",
                    "target_status": "observed_full_month",
                    "fund_input_period_end": "2023-12-31",
                    "fund_filed_date": "2024-02-20",
                    "roa": "0.10",
                })
                w.writerow(row)
            aud = audit_mod.audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir)
            self.assertGreater(aud["safety_invariants"]["sec_optionb_filing_lag_violations"], 0)

    def test_mutation_tot_debt_gt_liabilities_detected(self):
        from stages.stage3_align import parse_sec_companyfacts_for_entity

        # 1. LongTermDebt (includes current) + LongTermDebtCurrent -> must NOT double-count (net_debt_to_assets proves tot_debt == 400)
        cf_dedup = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 1000.0}]}},
                    "Liabilities": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 450.0}]}},
                    "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 50.0}]}},
                    "LongTermDebt": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 400.0}]}},
                    "LongTermDebtCurrent": {"units": {"USD": [{"form": "10-K", "end": "2024-12-31", "filed": "2025-02-15", "fy": 2024, "fp": "FY", "val": 120.0}]}},
                }
            }
        }
        rows1, _, aud1 = parse_sec_companyfacts_for_entity("SIM_DEBT_1", "0000888002", cf_dedup, return_audit=True)
        self.assertAlmostEqual(float(rows1[0]["net_debt_to_assets"]), (400.0 - 50.0) / 1000.0, places=5)
        self.assertEqual(aud1["sec_debt_exceeds_liabilities_blocked"], 0)

        # 2. LongTermDebtNoncurrent + ShortTermBorrowings (> Liabilities & > LiabilitiesCurrent) -> nulls net_debt_to_assets while keeping valid debt_to_assets
        cf_st_over = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-05-12", "fy": 2024, "fp": "FY", "val": 6600.0}]}},
                    "Liabilities": {"units": {"USD": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-05-12", "fy": 2024, "fp": "FY", "val": 5250.0}]}},
                    "LiabilitiesCurrent": {"units": {"USD": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-05-12", "fy": 2024, "fp": "FY", "val": 2020.0}]}},
                    "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-05-12", "fy": 2024, "fp": "FY", "val": 1000.0}]}},
                    "LongTermDebtNoncurrent": {"units": {"USD": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-05-12", "fy": 2024, "fp": "FY", "val": 3225.0}]}},
                    "ShortTermBorrowings": {"units": {"USD": [{"form": "20-F", "end": "2024-12-31", "filed": "2025-05-12", "fy": 2024, "fp": "FY", "val": 5178.0}]}},
                }
            }
        }
        rows2, _, aud2 = parse_sec_companyfacts_for_entity("SIM_DEBT_2", "0000888003", cf_st_over, return_audit=True)
        self.assertGreater(aud2["sec_debt_exceeds_liabilities_blocked"], 0)
        self.assertEqual(rows2[0]["net_debt_to_assets"], "")
        self.assertIn("sec_st_debt_exceeds_current_liabilities", rows2[0]["incalculable_reason"])
        self.assertAlmostEqual(float(rows2[0]["debt_to_assets"]), 3225.0 / 6600.0, places=5)

        # 3. LongTermDebt > Liabilities -> nulls BOTH debt_to_assets, debt_ex_op_lease_to_assets_ex_rou, and net_debt_to_assets
        cf_lt_over = {
            "facts": {
                "us-gaap": {
                    "Assets": {"units": {"USD": [{"form": "6-K", "end": "2025-06-30", "filed": "2025-12-15", "fy": 2025, "fp": "Q2", "val": 14000.0}]}},
                    "Liabilities": {"units": {"USD": [{"form": "6-K", "end": "2025-06-30", "filed": "2025-12-15", "fy": 2025, "fp": "Q2", "val": 5300.0}]}},
                    "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [{"form": "6-K", "end": "2025-06-30", "filed": "2025-12-15", "fy": 2025, "fp": "Q2", "val": 5000.0}]}},
                    "LongTermDebt": {"units": {"USD": [{"form": "6-K", "end": "2025-06-30", "filed": "2025-12-15", "fy": 2025, "fp": "Q2", "val": 5750.0}]}},
                    "AssetsCurrent": {"units": {"USD": [{"form": "6-K", "end": "2025-06-30", "filed": "2025-12-15", "fy": 2025, "fp": "Q2", "val": 7000.0}]}},
                    "NetIncomeLoss": {"units": {"USD": [{"form": "6-K", "end": "2025-06-30", "filed": "2025-12-15", "fy": 2025, "fp": "Q2", "start": "2025-01-01", "val": 400.0}]}},
                }
            }
        }
        rows3, _, aud3 = parse_sec_companyfacts_for_entity("SIM_DEBT_3", "0000888004", cf_lt_over, return_audit=True)
        self.assertGreater(aud3["sec_debt_exceeds_liabilities_blocked"], 0)
        self.assertEqual(rows3[0]["debt_to_assets"], "")
        self.assertEqual(rows3[0]["debt_ex_op_lease_to_assets_ex_rou"], "")
        self.assertEqual(rows3[0]["net_debt_to_assets"], "")
        self.assertIn("sec_lt_debt_exceeds_liabilities", rows3[0]["incalculable_reason"])

    def test_mutation_tier1_h2_2027_weo_leak_detected(self):
        from core.deflation_stability import build_annual_cpi_index_from_pct_change, expand_annual_index_to_monthly_causal
        from stages.stage3_align import _deflate_local_amount_2025_usd

        ann = build_annual_cpi_index_from_pct_change({2024: 2.0, 2025: 0.0, 2026: 2.0, 2027: 500.0}, base_year=2025)
        self.assertAlmostEqual(ann[2025], 100.0, places=6)
        causal_m = expand_annual_index_to_monthly_causal(ann, start_ym="2024-01", end_ym="2026-11")
        ctx_bad = {
            "bis_cpi_by_iso2": {},
            "bis_cpi_base_2025": {},
            "imf_cpi_monthly": {"TW": causal_m},
            "imf_cpi_base_2025": {"TW": 999.0},
            "imf_cpi_monthly_causal": {"TW": causal_m},
            "imf_cpi_base_2025_causal": {"TW": ann[2025]},
            "fixed_2025_fx": {"TW": 32.0},
            "fixed_2025_ppp": {"TW": 15.0},
            "bis_fx_by_iso2": {},
            "us_cpi_base_2025": 100.0,
        }
        # Tier-1 causal_deflation=True MUST use causal base (100.0), ignoring contaminated 999.0!
        val_causal, _, flag_c, _ = _deflate_local_amount_2025_usd(320.0, currency="TWD", home_iso2="TW", month="2025-06", defl_ctx=ctx_bad, causal_deflation=True)
        val_leaked, _, _, _ = _deflate_local_amount_2025_usd(320.0, currency="TWD", home_iso2="TW", month="2025-06", defl_ctx=ctx_bad, causal_deflation=False)
        self.assertIn("causal", flag_c)
        self.assertAlmostEqual(val_causal, 10.0, places=4)
        self.assertNotAlmostEqual(val_leaked, 10.0, places=2)

    def test_mutation_deleted_macro_spec_in_stage4_rejected(self):
        from stages import stage4_scale_up as s4u
        from stages.stage0 import run_verify_pipeline

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        idx_rows = []
        with open(real_paths["download_index"], encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if str(r.get("event_kind") or "").startswith("deleted_"):
                    idx_rows.append(r)
        self.assertGreater(len(idx_rows), 0)
        deleted_sp = {
            "fetch_id": "planted_deleted_spec",
            "source_id": "cbc_taiwan",
            "url": idx_rows[0]["redacted_url"],
            "rel_subpath": "stage4_macro/planted_deleted_spec.json",
        }
        mutated = tuple(s4u.STAGE4_OPEN_MACRO_SPECS) + (deleted_sp,)
        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            paths["download_index"].parent.mkdir(parents=True, exist_ok=True)
            paths["download_index"].write_bytes(real_paths["download_index"].read_bytes())
            paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())
            for lock_f in ("gate1_parameters_v1.json", "gate1_parameters_v2.json", "gate1_parameters_v3.json", "gate1_parameters_v4.json"):
                (paths["pipeline_dir"] / lock_f).write_bytes((real_paths["pipeline_dir"] / lock_f).read_bytes())
            (paths["project_dir"] / "Data Sources.md").write_bytes((real_paths["project_dir"] / "Data Sources.md").read_bytes())
            ref_rel = Path("Data Downloads") / "Reference tools" / "check_reference_list.py"
            (paths["project_dir"] / ref_rel).parent.mkdir(parents=True, exist_ok=True)
            (paths["project_dir"] / ref_rel).write_bytes((real_paths["project_dir"] / ref_rel).read_bytes())
            buf = io.StringIO()
            with unittest.mock.patch.object(s4u, "STAGE4_OPEN_MACRO_SPECS", mutated):
                with contextlib.redirect_stdout(buf):
                    c_rc = run_verify_pipeline(paths, {"dry_run": False, "seed": "20261211"}, ["--segments", "verify-pipeline"])
            out_v = buf.getvalue()
        self.assertNotEqual(c_rc, 0)
        self.assertIn("check\tstage4_no_deleted_raw_specs_ok\tFalse", out_v)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_mutation_unpurged_h1_boundary_row_detected(self):
        months = [add_months("2016-01", i) for i in range(9)]
        rows = [{"entity_id": f"E{c}", "buy_month": ym, "sell_month": add_months(ym, 1)} for c in range(2) for ym in months]
        folds = build_purged_time_block_folds(rows, tier="tier2", horizon_months=1, n_blocks=3)
        fld1 = folds[1]
        # Plant an unpurged boundary row whose sell_month == te_min_buy into train_mask -> detector must catch overlap!
        te_idxs = _NP_CHECK.flatnonzero(fld1["test_mask"])
        te_min_buy = min(rows[int(i)]["buy_month"] for i in te_idxs)
        leaked_tr = fld1["train_mask"].copy()
        for i, r in enumerate(rows):
            if r["sell_month"] == te_min_buy:
                leaked_tr[i] = True
        def _has_boundary_overlap(tr_m, te_m):
            tmin = min(rows[int(i)]["buy_month"] for i in _NP_CHECK.flatnonzero(te_m))
            tmax = max(rows[int(i)]["sell_month"] for i in _NP_CHECK.flatnonzero(te_m))
            return any(not (rows[int(i)]["sell_month"] < tmin or rows[int(i)]["buy_month"] > tmax) for i in _NP_CHECK.flatnonzero(tr_m))
        self.assertFalse(_has_boundary_overlap(fld1["train_mask"], fld1["test_mask"]))
        self.assertTrue(_has_boundary_overlap(leaked_tr, fld1["test_mask"]))

    def test_mutation_suite_all_pass_with_require_scientific_stack(self):
        self.assertTrue(HAS_NUMPY_SCIPY)
        with unittest.mock.patch.dict(os.environ, {"PAI_REQUIRE_SCIENTIFIC_STACK": "1"}):
            setUpModule()
            with unittest.mock.patch(f"{__name__}.HAS_NUMPY_SCIPY", False):
                with self.assertRaises(RuntimeError):
                    setUpModule()

    def test_bm_ky_global_macro_populated_without_us_domestic_fabrication(self):
        from stages.stage3_align import EXTRA_HOME_ECONOMY_META, _select_macro_row_option_b, build_stage2_macro_monthly_panel

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        self.assertEqual(EXTRA_HOME_ECONOMY_META["BM"], ("BMU", "BMD"))
        self.assertEqual(EXTRA_HOME_ECONOMY_META["KY"], ("CYM", "KYD"))
        panel_rows, macro_lookup, _ = build_stage2_macro_monthly_panel(
            real_paths["raw_dir"] / "stage2_measures",
            ["2020-06"],
            base_year=2025,
            stage4_macro_dir=real_paths["raw_dir"] / "stage4_macro",
            stage4_academic_dir=real_paths["raw_dir"] / "stage4_academic",
        )
        self.assertEqual(len(panel_rows), 22)
        for iso in ("BM", "KY"):
            row = macro_lookup[(iso, "2020-06")]
            self.assertNotEqual(row["shiller_cape"], "")
            self.assertNotEqual(row["wg_baa_aaa_spread"], "")
            self.assertNotEqual(row["ecb_ciss_monthly"], "")
            self.assertNotEqual(row["epu_global_index"], "")
            self.assertEqual(row["us_10y_cmt_yield"], "")
            self.assertEqual(row["us_fedfunds_rate"], "")
            self.assertEqual(row["cbpol_rate"], "")
            self.assertEqual(row["imf_gov_debt_gdp"], "")
            if iso == "BM":
                self.assertEqual(row["deflation_tier"], "missing")
            else:
                self.assertNotEqual(row["bis_fx_per_usd"], "")
                self.assertEqual(row["deflation_tier"], "tier3_fx_then_us_deflator")
            opt_b, mb_end = _select_macro_row_option_b(macro_lookup, iso, "2020-06")
            self.assertIsNotNone(opt_b)
            self.assertEqual(mb_end, "2020-06")

    def test_tw_unresolved_split_and_vwap_buy_anchor_excluded_across_multihorizon(self):
        from stages.stage3_align import compute_split_only_adjusted_tw_entries

        # Two consecutive VWAP-only months where 2006-05 has an unrecorded ~2.2x jump (2006-06 must also flag VWAP anchor contamination)
        fms_payload = {
            "stat": "OK",
            "fields": ["年度", "月份", "最高價", "最低價", "平均價", "成交金額", "成交股數", "週轉率"],
            "data": [
                ["95", "04", "11.0", "9.0", "10.0", "1000000", "100000", "10.0"],
                ["95", "05", "24.0", "20.0", "22.0", "2200000", "100000", "20.0"],
                ["95", "06", "23.0", "21.0", "22.0", "2200000", "100000", "20.0"],
            ],
        }
        rows, _ = compute_split_only_adjusted_tw_entries([fms_payload], [], mi_close_by_month={"2006-04": 10.0})
        by_m = {r["month"]: r for r in rows}
        self.assertEqual(by_m["2006-05"]["entry_hl_status"], "unresolved_split")
        self.assertFalse(by_m["2006-05"]["close_is_mi_index"])
        self.assertEqual(by_m["2006-06"]["entry_hl_status"], "prior_anchor_split_vwap_contaminated")

    def test_sec_sh_row_strict_pit_no_fallback_to_f_row(self):
        from stages.stage3_align import _compute_firm_metrics_at_month

        f_row = {
            "period_end": "2024-12-31",
            "period_end_month": "2024-12",
            "filed_date": "2025-02-10",
            "shares_filed_date": "2025-03-20",
            "currency": "USD",
            "assets": "1000.00",
            "equity": "500.00",
            "net_income": "100.00",
            "net_income_12m": "100.00",
            "shares_outstanding": "10.00",
            "flow_duration_basis": "12m_annual",
        }
        er = {"raw_close": 20.0, "adj_close": 20.0, "trade_value_local": 1000.0, "monthly_turnover_pct": None}
        defl = {
            "bis_cpi_by_iso2": {}, "bis_cpi_base_2025": {}, "imf_cpi_monthly": {},
            "imf_cpi_base_2025": {}, "imf_cpi_monthly_causal": {}, "imf_cpi_base_2025_causal": {},
            "bis_fx_by_iso2": {}, "fixed_2025_fx": {"US": 1.0}, "fixed_2025_ppp": {"US": 1.0},
            "us_cpi_base_2025": 100.0,
        }
        fm_none = _compute_firm_metrics_at_month(
            jx="US", currency="USD", home_iso2="US", month="2025-02", er=er,
            f_row=f_row, f_ann=f_row, defl_ctx=defl, f_shares=None, f_pub_float=None,
        )
        self.assertEqual(fm_none["real_2025_usd_mcap_fx"], "")
        self.assertEqual(fm_none["book_to_market"], "")

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_calibration_inner_cal_mask_never_splits_same_month(self):
        from core.calibration_diagnostics import _build_inner_cal_mask

        rows_3m = [
            {"entity_id": f"E{c}", "buy_month": bm, "sell_month": add_months(bm, 1)}
            for bm in ("2015-01", "2015-02", "2015-03")
            for c in range(5)
        ]
        tr_idxs = _NP_CHECK.arange(len(rows_3m))
        eids = [r["entity_id"] for r in rows_3m]
        itr, ival = _build_inner_cal_mask("purged_time_block", tr_idxs, eids, rows_sub=rows_3m)
        tr_bms = {rows_3m[i]["buy_month"] for i in _NP_CHECK.flatnonzero(itr)}
        val_bms = {rows_3m[i]["buy_month"] for i in _NP_CHECK.flatnonzero(ival)}
        self.assertTrue(tr_bms)
        self.assertTrue(val_bms)
        self.assertEqual(tr_bms & val_bms, set())

        rows_1m = [{"entity_id": f"E{c}", "buy_month": "2015-01", "sell_month": "2015-02"} for c in range(4)]
        with self.assertRaises(ValueError):
            _build_inner_cal_mask("purged_time_block", _NP_CHECK.arange(4), [r["entity_id"] for r in rows_1m], rows_sub=rows_1m)

    def test_mutation_l88_or_home_path_leak_blocked(self):
        from stages.stage0 import _compute_verify_pipeline_checks

        g1_p = PIPELINE_DIR / "G1_19_and_G1_21_Methodology_and_Assumption_Audit.md"
        g1_txt = g1_p.read_text(encoding="utf-8")
        self.assertNotRegex(g1_txt, r"TSMC|\bTSM\b|Taiwan Semi")

        real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            paths["fetch_pages_script"].parent.mkdir(parents=True, exist_ok=True)
            paths["fetch_pages_script"].write_bytes(real_paths["fetch_pages_script"].read_bytes())
            for lock_f in ("gate1_parameters_v1.json", "gate1_parameters_v2.json", "gate1_parameters_v3.json", "gate1_parameters_v4.json"):
                (paths["pipeline_dir"] / lock_f).write_bytes((real_paths["pipeline_dir"] / lock_f).read_bytes())
            (paths["project_dir"] / "Data Sources.md").write_bytes((real_paths["project_dir"] / "Data Sources.md").read_bytes())
            ref_rel = Path("Data Downloads") / "Reference tools" / "check_reference_list.py"
            (paths["project_dir"] / ref_rel).parent.mkdir(parents=True, exist_ok=True)
            (paths["project_dir"] / ref_rel).write_bytes((real_paths["project_dir"] / ref_rel).read_bytes())
            chk_clean = _compute_verify_pipeline_checks(paths, "20261211")
            self.assertTrue(chk_clean["snapshot_no_home_leaks_ok"])
            (paths["pipeline_dir"] / "leaked_doc.md").write_text(
                "Link [reg](file://" + "/" + "/".join(["home", "bob", "work", "file.md"]) + ")\n",
                encoding="utf-8",
            )
            chk_dirty = _compute_verify_pipeline_checks(paths, "20261211")
            self.assertFalse(chk_dirty["snapshot_no_home_leaks_ok"])

    def test_mutation_compare_missing_backup_dir_fails_closed(self):
        from core import source_mapping_and_sanity_audit as audit_mod

        with tempfile.TemporaryDirectory() as td_str:
            td = Path(td_str)
            (td / ".git").mkdir()
            paths = build_project_paths(td)
            real_paths = build_project_paths(find_repo_root(PIPELINE_DIR))
            paths["source_registry"].parent.mkdir(parents=True, exist_ok=True)
            paths["source_registry"].write_bytes(real_paths["source_registry"].read_bytes())
            with unittest.mock.patch.object(audit_mod, "find_repo_root", return_value=td):
                with self.assertRaises(FileNotFoundError):
                    audit_mod.main(["--compare-backups", "nonexistent_backup_xyz"])


@unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
class TestStage5AnalyzeGaps(unittest.TestCase):
    """Tests Stage 5 analyze-gaps ledger gate, anti-leakage boundaries, Option 2A/3a diagnostics, retain semantics, and strict 0-diff replay."""

    def _build_simulated_stage5_repo(self, td_str):
        """Constructs a minimal SIMULATED repository with closed Stage 4 ledger and open/post-cutoff/sealed fixtures."""
        import json
        from stages.stage3_align import ALIGNED_TIER2_COLUMNS

        td = Path(td_str)
        (td / ".git").mkdir(exist_ok=True)
        paths = build_project_paths(td)
        locks_dir = paths["processed_dir"] / "locks"
        aligned_dir = paths["processed_dir"] / "aligned_base"
        paths["pipeline_dir"].mkdir(parents=True, exist_ok=True)
        locks_dir.mkdir(parents=True, exist_ok=True)
        aligned_dir.mkdir(parents=True, exist_ok=True)
        (paths["processed_dir"] / "stage3_eval").mkdir(parents=True, exist_ok=True)

        real_g3 = PIPELINE_DIR / "gate1_parameters_v3.json"
        g3_txt = real_g3.read_text(encoding="utf-8")
        g3_cfg = json.loads(g3_txt)
        (paths["pipeline_dir"] / "gate1_parameters_v3.json").write_text(g3_txt, encoding="utf-8")

        em_cols = [
            "entity_id", "jurisdiction_exchange", "exchange_group", "exchange_names", "home_economy_group",
            "primary_symbol", "all_symbols", "symbol_count", "issuer_name", "sec_cik", "match_method",
            "active_or_delisted", "ipo_date", "delisting_date", "listing_era", "sec_tagged_reporter",
            "domestic_vs_foreign_filer", "sec_size_class", "sic", "xbrl_currencies", "xbrl_first_fy",
            "xbrl_last_fy", "xbrl_n_fys", "anchor_ge80_count", "anchor_ge90_count", "is_very_complete_v1",
            "sampling_stratum_id", "model_stratum_id_2018", "model_stratum_id_2022", "side", "train_cv_fold",
        ]
        em_rows = []
        # 20 TW S00 active open companies
        for idx in range(20):
            em_rows.append({
                "entity_id": f"SIM_TW_S00_{idx:03d}", "jurisdiction_exchange": "TW", "exchange_group": "TW",
                "exchange_names": "TWSE", "home_economy_group": "TW", "primary_symbol": f"9{idx:03d}",
                "all_symbols": f"9{idx:03d}", "symbol_count": "1", "issuer_name": f"SIM Co {idx}",
                "active_or_delisted": "active", "ipo_date": "1998-01-01", "delisting_date": "",
                "listing_era": "pre_2000", "sec_tagged_reporter": "no", "domestic_vs_foreign_filer": "domestic",
                "sic": "3674", "is_very_complete_v1": "yes", "sampling_stratum_id": "S00_very_complete",
                "model_stratum_id_2018": "M2018|TW|TW|sec=no|pre_2000|domestic",
                "model_stratum_id_2022": "M2022|TW|TW|sec=no|pre_2000|domestic",
                "side": "train_company", "train_cv_fold": str((idx % 5) + 1),
            })
        # 4 TW S05 delisted train + 43 locked_test post-2004, plus 157/204 filler to match Option 3a override (161/204 vs 211/264)
        for idx in range(211):
            dl_d = "2002-06-01" if idx >= 161 else "2016-06-01"
            em_rows.append({
                "entity_id": f"SIM_TW_S05_TR_{idx:03d}", "jurisdiction_exchange": "TW", "exchange_group": "TW",
                "exchange_names": "TWSE", "home_economy_group": "TW", "primary_symbol": f"8{idx:03d}",
                "all_symbols": f"8{idx:03d}", "symbol_count": "1", "issuer_name": f"SIM Del {idx}",
                "active_or_delisted": "delisted", "ipo_date": "1995-01-01", "delisting_date": dl_d,
                "listing_era": "pre_2000", "sec_tagged_reporter": "no", "domestic_vs_foreign_filer": "domestic",
                "sic": "2834", "is_very_complete_v1": "no", "sampling_stratum_id": "S05_rest|exchange_group=TW|active_or_delisted=delisted",
                "side": "train_company", "train_cv_fold": str((idx % 5) + 1),
            })
        for idx in range(53):
            dl_d = "2002-07-01" if idx >= 43 else "2017-05-01"
            em_rows.append({
                "entity_id": f"SIM_TW_S05_TE_{idx:03d}", "jurisdiction_exchange": "TW", "exchange_group": "TW",
                "exchange_names": "TWSE", "home_economy_group": "TW", "primary_symbol": f"7{idx:03d}",
                "all_symbols": f"7{idx:03d}", "symbol_count": "1", "issuer_name": f"SIM Te Del {idx}",
                "active_or_delisted": "delisted", "ipo_date": "1996-01-01", "delisting_date": dl_d,
                "listing_era": "pre_2000", "sec_tagged_reporter": "no", "domestic_vs_foreign_filer": "domestic",
                "sic": "2834", "is_very_complete_v1": "no", "sampling_stratum_id": "S05_rest|exchange_group=TW|active_or_delisted=delisted",
                "side": "locked_test_company", "train_cv_fold": "",
            })
        # 5 US train (3 domestic S00 + 2 TW-FPI in S14_rest) + 2 US locked_test
        for idx in range(3):
            em_rows.append({
                "entity_id": f"SIM_US_S00_{idx:03d}", "jurisdiction_exchange": "US", "exchange_group": "US",
                "exchange_names": "NASDAQ", "home_economy_group": "US", "primary_symbol": f"US{idx}",
                "all_symbols": f"US{idx}", "symbol_count": "1", "issuer_name": f"SIM US {idx}",
                "sec_cik": f"000000100{idx}", "match_method": "sec_edgar", "active_or_delisted": "active",
                "ipo_date": "2001-01-01", "delisting_date": "", "listing_era": "2000_2009",
                "sec_tagged_reporter": "yes", "domestic_vs_foreign_filer": "domestic",
                "sic": "7372", "is_very_complete_v1": "yes", "sampling_stratum_id": "S00_very_complete",
                "side": "train_company", "train_cv_fold": str((idx % 5) + 1),
            })
        for idx in range(2):
            em_rows.append({
                "entity_id": f"SIM_US_FPI_{idx:03d}", "jurisdiction_exchange": "US", "exchange_group": "US",
                "exchange_names": "NYSE", "home_economy_group": "TW", "primary_symbol": f"FPI{idx}",
                "all_symbols": f"FPI{idx}", "symbol_count": "1", "issuer_name": f"SIM FPI {idx}",
                "sec_cik": f"000000200{idx}", "match_method": "sec_edgar", "active_or_delisted": "active",
                "ipo_date": "2002-01-01", "delisting_date": "", "listing_era": "2000_2009",
                "sec_tagged_reporter": "yes", "domestic_vs_foreign_filer": "foreign",
                "sic": "3674", "is_very_complete_v1": "no",
                "sampling_stratum_id": "S14_rest|exchange_group=US|active_or_delisted=active|sec_tagged_reporter=yes|listing_era=2000_2009|domestic_vs_foreign_filer=foreign",
                "side": "train_company", "train_cv_fold": "1",
            })
        for idx in range(2):
            em_rows.append({
                "entity_id": f"SIM_US_TE_{idx:03d}", "jurisdiction_exchange": "US", "exchange_group": "US",
                "exchange_names": "NYSE", "home_economy_group": "US", "primary_symbol": f"UST{idx}",
                "all_symbols": f"UST{idx}", "symbol_count": "1", "issuer_name": f"SIM UST {idx}",
                "sec_cik": f"000000300{idx}", "match_method": "sec_edgar", "active_or_delisted": "active",
                "ipo_date": "2003-01-01", "delisting_date": "", "listing_era": "2000_2009",
                "sec_tagged_reporter": "yes", "domestic_vs_foreign_filer": "domestic",
                "sic": "3571", "is_very_complete_v1": "yes", "sampling_stratum_id": "S00_very_complete",
                "side": "locked_test_company", "train_cv_fold": "",
            })

        with open(locks_dir / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=em_cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            for r in em_rows:
                w.writerow({c: r.get(c, "") for c in em_cols})

        (locks_dir / "calendar_master_v1.tsv").write_text("month\n2015-01\n2015-02\n2019-06\n2023-06\n", encoding="utf-8")
        (locks_dir / "opening_ledger.tsv").write_text(
            "timestamp\tactor\taction\tversion\tsnapshot_id\tlog_entry\tnotes\n"
            "2026-12-16 13:52:00 +0800\tAI\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tsim_closed\t250\tsimulated Stage 4 close\n",
            encoding="utf-8",
        )
        (locks_dir / "stage4_test_side_sample_v1.tsv").write_text(
            "entity_id\tjurisdiction_exchange\nSIM_TW_S05_TE_000\tTW\n", encoding="utf-8"
        )
        (paths["processed_dir"] / "stage4_locked_test_bookkeeping_manifest.tsv").write_text(
            "entity_id\tjurisdiction_exchange\tbookkeeping_status\tfiles_on_disk\n"
            "SIM_TW_S05_TE_000\tTW\tcomplete\t1\n"
            "SIM_US_TE_000\tUS\tcomplete\t1\n",
            encoding="utf-8",
        )

        # Macro monthly panel (TW + US across 2015..2023)
        macro_cols = [
            "economy_iso2", "month", "cbpol_rate", "imf_cpi_annual_pct", "imf_gov_debt_gdp",
            "imf_real_gdp_growth", "imf_current_account_gdp", "bis_credit_priv_gdp_adj_a",
            "bis_credit_gap_adj_a", "bis_dsr_priv", "bis_real_eer_broad", "bis_spp_yoy_pct",
            "home_short_rate", "home_10y_yield", "home_yield_curve", "home_credit_spread",
            "home_m2_12m_pct", "oecd_cli_index", "imf_unemp_rate", "imf_gdp_per_capita_usd",
            "imf_gdp_per_capita_yoy_pct", "imf_gdp_per_capita_ppp", "imf_gov_revenue_gdp",
            "imf_gov_balance_gdp", "imf_priv_debt_gdp", "imf_hh_debt_gdp", "imf_nfc_debt_gdp",
            "imf_pcps_all_12m_pct", "epu_us_index", "epu_global_index", "gpr_global_index",
            "gpr_home_country_index", "wg_baa_aaa_spread", "wg_svar", "wg_ntis", "shiller_cape",
            "kf_home_mkt_rf", "kf_home_smb", "kf_home_hml", "kf_home_rmw", "kf_home_cma",
            "kf_us_mom", "home_cb_balance_sheet_12m_pct", "tw_fx_deposits_12m_pct",
            "us_treasury_deficit_outlay_pct", "us_fed_assets_12m_pct", "tw_reserve_money_12m_pct",
        ]
        all_months = [f"{y}-{m:02d}" for y in range(2015, 2024) for m in (1, 2, 3, 6)]
        with open(aligned_dir / "macro_monthly_panel.tsv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=macro_cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for eco_i, eco in enumerate(("TW", "US")):
                for mi, ym in enumerate(all_months):
                    row = {c: str(round(1.5 + 0.1 * eco_i + 0.02 * mi + 0.01 * ci, 4)) for ci, c in enumerate(macro_cols)}
                    row["economy_iso2"] = eco
                    row["month"] = ym
                    w.writerow(row)

        # Tier 1 & Tier 2 training rows
        t1_cols = [
            "entity_id", "jurisdiction_exchange", "home_economy_iso2", "side", "sampling_stratum_id",
            "month", "cutoff_2018_role", "cutoff_2022_role", "target_status",
            "macro_missing_reason", "fund_missing_reason", "mcap_incalculable_reason", "fund_incalculable_reason",
        ]
        sample_train_em = [
            r for r in em_rows
            if r["side"] == "train_company"
            and (r["jurisdiction_exchange"] == "US" or r["entity_id"].startswith("SIM_TW_S00_") or r["entity_id"] in {"SIM_TW_S05_TR_000", "SIM_TW_S05_TR_001", "SIM_TW_S05_TR_002", "SIM_TW_S05_TR_003"})
        ]
        t1_months = (
            ("2015-01", "in_cutoff_train_months", "in_cutoff_train_months"),
            ("2015-02", "in_cutoff_train_months", "in_cutoff_train_months"),
            ("2015-03", "in_cutoff_train_months", "in_cutoff_train_months"),
            ("2015-06", "in_cutoff_train_months", "in_cutoff_train_months"),
            ("2019-06", "future_post_cutoff_months", "in_cutoff_train_months"),
            ("2023-06", "future_post_cutoff_months", "future_post_cutoff_months"),
        )
        with open(aligned_dir / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=t1_cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for em in sample_train_em:
                for ym, r18, r22 in t1_months:
                    w.writerow({
                        "entity_id": em["entity_id"],
                        "jurisdiction_exchange": em["jurisdiction_exchange"],
                        "home_economy_iso2": em["home_economy_group"],
                        "side": "train_company",
                        "sampling_stratum_id": em["sampling_stratum_id"],
                        "month": ym,
                        "cutoff_2018_role": r18,
                        "cutoff_2022_role": r22,
                        "target_status": "observed_full_month",
                        "macro_missing_reason": "", "fund_missing_reason": "",
                        "mcap_incalculable_reason": "", "fund_incalculable_reason": "",
                    })

        t2_cols = list(ALIGNED_TIER2_COLUMNS)
        pair_specs = (
            ("2015-01", "2015-02", 1, "in_cutoff_train_pair", "in_cutoff_train_pair"),
            ("2015-02", "2015-03", 1, "in_cutoff_train_pair", "in_cutoff_train_pair"),
            ("2015-03", "2015-04", 1, "in_cutoff_train_pair", "in_cutoff_train_pair"),
            ("2019-06", "2019-07", 1, "post_cutoff_future_pair", "in_cutoff_train_pair"),
            ("2023-06", "2023-07", 1, "post_cutoff_future_pair", "post_cutoff_future_pair"),
        )
        with open(aligned_dir / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=t2_cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            for ei, em in enumerate(sample_train_em):
                for pi, (bm, sm, h, p18, p22) in enumerate(pair_specs):
                    base_val = 0.02 * ((ei % 7) - 3) + 0.01 * pi
                    w_val = 0.0 if (ei + pi) % 5 == 0 else (0.04 + 0.01 * ((ei + pi) % 4))
                    row = {c: str(round(0.5 + 0.03 * (ei % 5) + 0.02 * (pi % 3) + 0.005 * (ci % 9), 4)) for ci, c in enumerate(t2_cols)}
                    row.update({
                        "entity_id": em["entity_id"],
                        "jurisdiction_exchange": em["jurisdiction_exchange"],
                        "home_economy_iso2": em["home_economy_group"],
                        "side": "train_company",
                        "train_cv_fold": em["train_cv_fold"],
                        "sampling_stratum_id": em["sampling_stratum_id"],
                        "model_stratum_id_2018_hist": em.get("model_stratum_id_2018", ""),
                        "model_stratum_id_2022_hist": em.get("model_stratum_id_2022", ""),
                        "buy_month": bm,
                        "sell_month": sm,
                        "horizon_months": str(h),
                        "cutoff_2018_pair_role": p18,
                        "cutoff_2022_pair_role": p22,
                        "target_status": "observed_full_month",
                        "m_direction": str(round(base_val, 6)),
                        "w_gap": str(round(w_val, 6)),
                        "lag1_w_gap": str(round(0.03 + 0.01 * (ei % 3), 6)),
                        "lag1_m_direction": str(round(0.01 * ((ei % 3) - 1), 6)),
                        "sic_code": em["sic"],
                        "macro_missing_reason": "", "fund_missing_reason": "",
                        "mcap_incalculable_reason": "", "fund_incalculable_reason": "",
                    })
                    w.writerow(row)

        (aligned_dir / "align_entries_summary.json").write_text(
            json.dumps({"parser_schema_audit": {"macro_schema_mismatch_count": 0}, "sec_parse_audit": {}, "locked_test_companies_aligned": 0}),
            encoding="utf-8",
        )
        (paths["processed_dir"] / "stage2_measure_census.tsv").write_text(
            "measure_id\tnative_frequency\tunit_record_valid\nm1\tmonthly\tyes\n", encoding="utf-8"
        )
        (paths["processed_dir"] / "stage3_eval" / "evaluate_value_verdicts.tsv").write_text(
            "family_id\tn_companies\tn_rows\texact_p_float\tverdict_bh_primary\ninflation\t10\t30\t0.42\tCannot tell\n", encoding="utf-8"
        )
        paths["dataset_index"].write_text(
            "dataset_id\tstage\trelative_path\trow_count\tsha256\tfetch_date\tkeeping_class\tnotes\n",
            encoding="utf-8",
        )
        return paths, g3_cfg

    def test_refuse_without_stage4_ledger_entry_and_dry_run_ok(self):
        import contextlib
        import io
        from stages.stage5_analyze_gaps import run_analyze_gaps

        with tempfile.TemporaryDirectory() as td_str:
            paths, g3_cfg = self._build_simulated_stage5_repo(td_str)
            (paths["processed_dir"] / "locks" / "opening_ledger.tsv").write_text(
                "timestamp\tactor\taction\tversion\tsnapshot_id\tlog_entry\tnotes\n",
                encoding="utf-8",
            )
            out_dry = io.StringIO()
            with contextlib.redirect_stdout(out_dry):
                rc_dry = run_analyze_gaps(paths, dict(g3_cfg, dry_run=True), ["--segments", "analyze-gaps", "--dry-run"])
            self.assertEqual(rc_dry, 0)
            self.assertIn("requests_sent\t0", out_dry.getvalue())
            self.assertIn("no_requires_STAGE4_CLOSED_ENTER_STAGE5", out_dry.getvalue())

            out_ref = io.StringIO()
            with contextlib.redirect_stdout(out_ref):
                rc_ref = run_analyze_gaps(paths, dict(g3_cfg, dry_run=False), ["--segments", "analyze-gaps"])
            self.assertEqual(rc_ref, 2)
            self.assertIn("STAGE4_CLOSED_ENTER_STAGE5", out_ref.getvalue())

    def test_anti_leakage_blocks_locked_test_disguised_train_and_post_2018_value(self):
        from core.locks import LockViolationError
        from stages.stage5_analyze_gaps import build_canonical_23_family_specs, stream_multiquadrant_and_q1_dataset

        fspecs = build_canonical_23_family_specs()
        with tempfile.TemporaryDirectory() as td_str:
            paths, g3_cfg = self._build_simulated_stage5_repo(td_str)
            with open(paths["processed_dir"] / "locks" / "entity_master_v1.tsv", encoding="utf-8", newline="") as fh:
                em_rows = list(csv.DictReader(fh, delimiter="\t"))
            t1 = paths["processed_dir"] / "aligned_base" / "aligned_tier1_train.tsv"
            t2 = paths["processed_dir"] / "aligned_base" / "aligned_tier2_train.tsv"
            mc = paths["processed_dir"] / "aligned_base" / "macro_monthly_panel.tsv"
            orig_t2 = t2.read_text(encoding="utf-8")

            # (a) Explicit locked_test_company in tier2
            lines = orig_t2.splitlines()
            first_row = lines[1].split("\t")
            cols = lines[0].split("\t")
            r_locked = dict(zip(cols, first_row))
            r_locked["entity_id"] = "SIM_US_TE_000"
            r_locked["side"] = "locked_test_company"
            t2.write_text(orig_t2 + "\t".join(r_locked[c] for c in cols) + "\n", encoding="utf-8")
            with self.assertRaises(LockViolationError):
                stream_multiquadrant_and_q1_dataset(
                    entity_master_rows=em_rows, tier1_path=t1, tier2_path=t2, macro_path=mc,
                    family_specs=fspecs, feasible_pool_overrides=g3_cfg["decisions"]["G1-03_frame_definition"]["s05_feasible_pool_override"],
                )

            # (b) Disguised side="train_company" whose entity_id is locked_test_company in entity_master_v1.tsv
            r_disguised = dict(zip(cols, first_row))
            r_disguised["entity_id"] = "SIM_US_TE_000"
            r_disguised["side"] = "train_company"
            t2.write_text(orig_t2 + "\t".join(r_disguised[c] for c in cols) + "\n", encoding="utf-8")
            with self.assertRaises(LockViolationError):
                stream_multiquadrant_and_q1_dataset(
                    entity_master_rows=em_rows, tier1_path=t1, tier2_path=t2, macro_path=mc,
                    family_specs=fspecs, feasible_pool_overrides=g3_cfg["decisions"]["G1-03_frame_definition"]["s05_feasible_pool_override"],
                )

            # (c) Post-2018-12 row mislabeled as in_cutoff_train_pair
            r_post = dict(zip(cols, first_row))
            r_post["buy_month"] = "2018-12"
            r_post["sell_month"] = "2019-01"
            r_post["cutoff_2018_pair_role"] = "in_cutoff_train_pair"
            t2.write_text(orig_t2 + "\t".join(r_post[c] for c in cols) + "\n", encoding="utf-8")
            with self.assertRaises(LockViolationError):
                stream_multiquadrant_and_q1_dataset(
                    entity_master_rows=em_rows, tier1_path=t1, tier2_path=t2, macro_path=mc,
                    family_specs=fspecs, feasible_pool_overrides=g3_cfg["decisions"]["G1-03_frame_definition"]["s05_feasible_pool_override"],
                )

    def test_end_to_end_analyze_gaps_retain_and_strict_replay(self):
        import contextlib
        import io
        import json
        from core.calibration_diagnostics import assert_no_private_identifiers
        from stages.stage0 import run_replay_run
        from stages.stage5_analyze_gaps import run_analyze_gaps

        with tempfile.TemporaryDirectory() as td_str:
            paths, g3_cfg = self._build_simulated_stage5_repo(td_str)
            cfg_file = paths["pipeline_dir"] / "gate1_parameters_v3.json"
            argv = ["--segments", "analyze-gaps", "--config", str(cfg_file)]
            run_cfg = dict(g3_cfg, overwrite=False, overwrite_mode="confirm", dry_run=False, _config_file=str(cfg_file))

            out1 = io.StringIO()
            with contextlib.redirect_stdout(out1):
                rc1 = run_analyze_gaps(paths, run_cfg, argv)
            self.assertEqual(rc1, 0)
            self.assertIn("requests_sent\t0", out1.getvalue())

            rep_p = paths["processed_dir"] / "stage5_gaps" / "analyze_gaps_report.json"
            reg_p = paths["processed_dir"] / "stage5_gaps" / "exploration_and_set_aside_register.tsv"
            rec_p = paths["run_records_dir"] / "analyze-gaps_run_record.json"
            self.assertTrue(rep_p.is_file())
            self.assertTrue(reg_p.is_file())
            self.assertTrue(rec_p.is_file())

            rep = json.loads(rep_p.read_text(encoding="utf-8"))
            assert_no_private_identifiers(rep)
            self.assertEqual(rep["scope_boundaries_enforced"]["locked_test_rows_read"], 0)
            self.assertEqual(rep["scope_boundaries_enforced"]["post_2018_value_rows_stored"], 0)
            self.assertFalse(rep["scope_boundaries_enforced"]["d02_v2_preregistration_created"])
            self.assertFalse(rep["scope_boundaries_enforced"]["stage5_evaluate_value_executed"])
            self.assertFalse(rep["scope_boundaries_enforced"]["predictive_model_designed"])
            self.assertEqual(rep["stage4_closure_summary"]["families_total"], 23)
            self.assertIn("cross_market_confounding_and_asymmetry_audit", rep)
            h_aud = rep["cross_market_confounding_and_asymmetry_audit"]
            self.assertIn("exchange_confounded_shared_columns", h_aud)
            self.assertIn("cross_market_asymmetries", h_aud)
            self.assertIn("adhoc_open_q1_hazard_stress_test", h_aud)
            max_q1_rows = rep["stage4_closure_summary"]["open_q1_18_h1_rows"]
            for fam_prof in rep["d02_v2_readiness_diagnostics"]["family_quantile_profiles_p01_p50_p99"]:
                for col_st in fam_prof["columns"]:
                    self.assertLessEqual(col_st["n_valid"], max_q1_rows)

            with open(reg_p, encoding="utf-8", newline="") as fh:
                reg_rows = list(csv.DictReader(fh, delimiter="\t"))
            self.assertEqual(len(reg_rows), 26)
            for rr in reg_rows:
                self.assertNotIn("n_eff=)", rr["gate2_historical_verdict"])
                self.assertNotIn("rows=;", rr["gate2_historical_verdict"])
                for k, v in rr.items():
                    self.assertTrue(str(v).strip(), msg=f"Blank register field {k} in {rr['family_id']}")
            # Jurisdiction mapping detects the SIM_US_FPI TW-domiciled issuers
            jx_m = rep["section73_zero_cost_replays"]["jurisdiction_mapping_fpi_test"]
            self.assertEqual(jx_m["n_fpi_companies"], 2)

            # Second run defaults to retain-existing without overwrite
            out2 = io.StringIO()
            with contextlib.redirect_stdout(out2):
                rc2 = run_analyze_gaps(paths, run_cfg, argv)
            self.assertEqual(rc2, 0)
            self.assertIn("retained_existing", out2.getvalue())

            # Strict replay must reproduce bit-exact SHA-256 outputs
            out_rp = io.StringIO()
            with contextlib.redirect_stdout(out_rp):
                rc_rp = run_replay_run(
                    paths,
                    {"run_record": str(rec_p), "strict": True},
                    ["--segments", "replay-run", "--run-record", str(rec_p), "--strict"],
                )
            self.assertEqual(rc_rp, 0, msg=out_rp.getvalue())
            self.assertIn("replay_matches\tyes", out_rp.getvalue())
            self.assertIn("replay_differences\t0", out_rp.getvalue())


class TestStage5HazardMitigationDiagnostics(unittest.TestCase):
    """Tests pure transforms, ledger/quadrant anti-leakage locks, macro cutoff filtering, and piecewise centering on SIMULATED fixtures."""

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_hazard3_transforms_monotonic_and_no_saturation(self):
        import numpy as np
        from scipy import stats as sp_stats
        from core.stage5_hazard_mitigation_diagnostics import apply_hazard3_transform

        vals = np.array(
            [
                -2919.0, -500.0, -72.19, 0.0,
                0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.11,
                0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.25, 10.0, 500.0, 1000.0,
            ],
            dtype=np.float64,
        )
        rows = [{"month": f"2018-{((i % 12) + 1):02d}"} for i in range(len(vals))]

        sig_res = apply_hazard3_transform("robust_sigmoid", vals, vals, rows, rows, np, sp_stats)
        self.assertEqual(sig_res["status"], "ok")
        self.assertGreaterEqual(sig_res["test_exact_boundary_ties"], 2)
        self.assertLess(sig_res["test_distinct_ratio"], 1.0)

        for tname in ("robust_softsign", "robust_arctan", "raw_softsign", "raw_arctan", "raw_asinh", "yeo_johnson_softsign"):
            res = apply_hazard3_transform(tname, vals, vals, rows, rows, np, sp_stats)
            self.assertEqual(res["status"], "ok", msg=f"{tname} failed: {res}")
            self.assertAlmostEqual(res["test_spearman_rho_vs_raw"], 1.0, places=12, msg=tname)
            self.assertEqual(res["test_exact_boundary_ties"], 0, msg=tname)
            self.assertAlmostEqual(res["test_distinct_ratio"], 1.0, places=12, msg=tname)

    def test_opening_ledger_and_quadrant_gate_refuses_closed_or_locked_test(self):
        import tempfile
        from core.locks import LockViolationError
        from core.stage5_hazard_mitigation_diagnostics import (
            inspect_authorized_open_quadrants,
            parse_score_quadrants_arg,
        )

        with tempfile.TemporaryDirectory() as td:
            ledger = Path(td) / "opening_ledger.tsv"
            ledger.write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tstage4_closed_q1_2018_12_only\t250\t2019-2022 remains strictly CLOSED\n",
                encoding="utf-8",
            )
            info = inspect_authorized_open_quadrants(ledger)
            self.assertEqual(info["authorized_open"], ["Q1_18"])
            self.assertEqual(info["closed_open"], ["Q3_18", "Q1_22", "Q3_22"])
            self.assertEqual(parse_score_quadrants_arg("authorized", info["authorized_open"]), ["Q1_18"])
            for blocked in ("Q1_22", "Q3_18", "Q3_22", "Q2_18", "Q4_18", "Q2_22", "Q4_22", "all"):
                with self.assertRaises(LockViolationError, msg=f"Should block {blocked}"):
                    parse_score_quadrants_arg(blocked, info["authorized_open"])

            with open(ledger, "a", encoding="utf-8") as fh:
                fh.write("2026-12-17 09:00:00 +0800\tSIMULATED\tWINDOW_OPENED_Q1_22\tv1\tQ1_22_2019_2022\t255\tStudent opened Q1_22\n")
            info2 = inspect_authorized_open_quadrants(ledger)
            self.assertEqual(info2["authorized_open"], ["Q1_18", "Q1_22"])
            self.assertEqual(parse_score_quadrants_arg("authorized", info2["authorized_open"]), ["Q1_18", "Q1_22"])
            with self.assertRaises(LockViolationError):
                parse_score_quadrants_arg("Q2_22", info2["authorized_open"])

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_piecewise_centered_earnings_yield_and_macro_cutoff(self):
        import tempfile
        import numpy as np
        from core.stage5_hazard_mitigation_diagnostics import (
            _robust_center_scale,
            build_precutoff_macro_economy_stats,
        )

        # Verify piecewise centering gives exact 0 correlation with is_TW on SIMULATED TW+US data
        sim_ey = [0.04, 0.08, 0.12, None, None, 0.03, 0.09, -0.02, -0.15, -0.40]
        sim_tw = [1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        neg_vals = np.array([x for x in sim_ey if x is not None and x <= 0.0], dtype=np.float64)
        n_med, n_scale = _robust_center_scale(neg_vals, np)
        n_soft = ((neg_vals - n_med) / n_scale) / (1.0 + np.abs((neg_vals - n_med) / n_scale))
        n_mu = float(np.mean(n_soft))
        neg_exc = np.array(
            [
                (((x - n_med) / n_scale) / (1.0 + abs((x - n_med) / n_scale)) - n_mu)
                if (x is not None and x <= 0.0)
                else 0.0
                for x in sim_ey
            ],
            dtype=np.float64,
        )
        r_exc_tw = float(np.corrcoef(neg_exc, np.array(sim_tw, dtype=np.float64))[0, 1])
        self.assertLess(abs(r_exc_tw), 1e-12)

        # Verify pre-cutoff macro baseline excludes > 2018-12 rows
        with tempfile.TemporaryDirectory() as td:
            mp = Path(td) / "macro_monthly_panel.tsv"
            mp.write_text(
                "economy_iso2\tmonth\timf_gov_debt_gdp\n"
                "TW\t2017-12\t34.0\n"
                "TW\t2018-12\t36.0\n"
                "TW\t2019-06\t999.0\n"
                "XM\t2018-06\t85.0\n"
                "XM\t2018-12\t87.0\n",
                encoding="utf-8",
            )
            st = build_precutoff_macro_economy_stats(mp, cutoff_month="2018-12", columns=("imf_gov_debt_gdp",))
            self.assertAlmostEqual(st["TW"]["imf_gov_debt_gdp"]["mean"], 35.0, places=12)
            self.assertAlmostEqual(st["TW"]["imf_gov_debt_gdp"]["sd"], 1.0, places=12)
            self.assertEqual(st["TW"]["imf_gov_debt_gdp"]["n_months"], 2)
            self.assertAlmostEqual(st["XM"]["imf_gov_debt_gdp"]["mean"], 86.0, places=12)


class TestStage5CrossHazardInteractionDiagnostics(unittest.TestCase):
    """Tests within-economy singularity, stealth quadratic exchange leakage, H2xH3 orthogonality, purged macro stats, leverage/tail metrics, and quadrant locks on SIMULATED fixtures."""

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_within_economy_singularity_and_stealth_sd_ratio_leakage_detected(self):
        import numpy as np
        from core.stage5_cross_hazard_interaction_diagnostics import (
            compute_exchange_leakage_probes,
            compute_matrix_collinearity_diagnostics,
        )

        rng = np.random.default_rng(20261217)
        n_eco = 80
        sr_tw = rng.normal(0.0, 0.5, n_eco)
        y10_tw = rng.normal(0.0, 2.5, n_eco)
        yc_tw = y10_tw - sr_tw
        sr_us = rng.normal(0.0, 3.0, n_eco)
        y10_us = rng.normal(0.0, 1.0, n_eco)
        yc_us = y10_us - sr_us

        def _z(a):
            return (a - np.mean(a)) / np.std(a)

        X3_tw = np.column_stack([_z(sr_tw), _z(y10_tw), _z(yc_tw)])
        X3_us = np.column_stack([_z(sr_us), _z(y10_us), _z(yc_us)])
        X3 = np.vstack([X3_tw, X3_us])
        X2 = X3[:, 1:]
        is_tw = np.array([1.0] * n_eco + [0.0] * n_eco, dtype=np.float64)

        perm = rng.permutation(2 * n_eco)
        tr_idx = perm[:n_eco]
        te_idx = perm[n_eco:]

        c3 = compute_matrix_collinearity_diagnostics(X3[tr_idx], is_tw[tr_idx], np)
        c2 = compute_matrix_collinearity_diagnostics(X2[tr_idx], is_tw[tr_idx], np)
        self.assertLess(c3["cond_pooled"], 100.0)
        self.assertGreater(c3["cond_within_tw"], 1e8)
        self.assertGreater(c3["cond_within_us"], 1e8)
        self.assertLess(c2["cond_within_tw"], 50.0)
        self.assertLess(c2["cond_within_us"], 50.0)

        p3 = compute_exchange_leakage_probes(X3[tr_idx], is_tw[tr_idx], X3[te_idx], is_tw[te_idx], np)
        p2 = compute_exchange_leakage_probes(X2[tr_idx], is_tw[tr_idx], X2[te_idx], is_tw[te_idx], np)
        self.assertLess(abs(p3["max_abs_r_col_is_tw"]), 0.25)
        self.assertLess(p3["r2_is_tw_linear"], 0.15)
        self.assertGreater(p3["r2_is_tw_quadratic"], 0.15)
        self.assertLess(p2["r2_is_tw_quadratic"], p3["r2_is_tw_quadratic"] - 0.10)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_h2_piecewise_centered_zero_tw_corr_across_all_h3_transforms(self):
        import numpy as np
        from scipy import stats as sp_stats
        from core.stage5_cross_hazard_interaction_diagnostics import (
            COV_COLS,
            INTERACTION_H3_TRANSFORMS,
            build_h2_earnings_yield_fold_features,
        )

        # SIMULATED TW (positive or missing ey) + US (positive and negative ey) across shared months
        rows = []
        ey_list = []
        tw_list = []
        for m_i in range(1, 13):
            ym = f"2018-{m_i:02d}"
            for k in range(2):
                rows.append({"month": ym, "jurisdiction_exchange": "TW"})
                ey_list.append(0.03 + 0.01 * k + 0.002 * m_i)
                tw_list.append(1.0)
                rows.append({"month": ym, "jurisdiction_exchange": "TW"})
                ey_list.append(float("nan"))
                tw_list.append(1.0)
                rows.append({"month": ym, "jurisdiction_exchange": "US"})
                ey_list.append(0.04 + 0.015 * k + 0.001 * m_i)
                tw_list.append(0.0)
                rows.append({"month": ym, "jurisdiction_exchange": "US"})
                ey_list.append(-0.02 - 0.08 * k - 0.01 * m_i)
                tw_list.append(0.0)

        n = len(rows)
        ey_arr = np.array(ey_list, dtype=np.float64)
        tw_arr = np.array(tw_list, dtype=np.float64)
        cov_arrays = {c: np.full(n, 0.1, dtype=np.float64) for c in COV_COLS}
        cov_arrays["real_2025_usd_mcap_fx"] = np.full(n, 1e9, dtype=np.float64)

        tr_idxs = np.arange(0, 72, dtype=np.int64)
        te_idxs = np.arange(72, n, dtype=np.int64)

        for t3 in INTERACTION_H3_TRANSFORMS:
            res = build_h2_earnings_yield_fold_features(
                "piecewise_centered", t3, tr_idxs, te_idxs, ey_arr, tw_arr, cov_arrays, rows, np, sp_stats
            )
            self.assertEqual(res["status"], "ok", msg=f"{t3} failed: {res}")
            self.assertLess(abs(res["r_neg_excess_is_tw_tr"]), 1e-12, msg=t3)
            r_pos_nonpos = float(np.corrcoef(res["X_tr"][:, 0], res["X_tr"][:, 1])[0, 1])
            self.assertLess(abs(r_pos_nonpos), 1e-12, msg=t3)

        naive = build_h2_earnings_yield_fold_features(
            "naive_tw_flag_imp0", "robust_softsign", tr_idxs, te_idxs, ey_arr, tw_arr, cov_arrays, rows, np, sp_stats
        )
        self.assertEqual(naive["status"], "ok")
        r_nv = float(np.corrcoef(naive["X_tr"][:, 1], tw_arr[tr_idxs])[0, 1])
        self.assertGreater(r_nv, 0.30)

    def test_purged_macro_stats_exclude_held_out_time_block(self):
        import tempfile
        from core.stage5_cross_hazard_interaction_diagnostics import (
            compute_purged_macro_stats,
            load_precutoff_macro_series_by_economy,
        )
        from stages.stage3_evaluate import _month_to_int

        with tempfile.TemporaryDirectory() as td:
            mp = Path(td) / "macro_monthly_panel.tsv"
            mp.write_text(
                "economy_iso2\tmonth\timf_gov_debt_gdp\n"
                "TW\t2016-01\t30.0\n"
                "TW\t2017-01\t32.0\n"
                "TW\t2018-06\t999.0\n"
                "TW\t2018-12\t999.0\n"
                "TW\t2019-06\t8888.0\n",
                encoding="utf-8",
            )
            series = load_precutoff_macro_series_by_economy(mp, cutoff_month="2018-12", columns=("imf_gov_debt_gdp",))
            st_range = compute_purged_macro_stats(
                series,
                exclude_min_int=_month_to_int("2018-01"),
                exclude_max_int=_month_to_int("2018-12"),
            )
            self.assertEqual(st_range["TW"]["imf_gov_debt_gdp"]["n_months"], 2)
            self.assertAlmostEqual(st_range["TW"]["imf_gov_debt_gdp"]["mean"], 31.0, places=12)
            self.assertAlmostEqual(st_range["TW"]["imf_gov_debt_gdp"]["sd"], 1.0, places=12)

            st_set = compute_purged_macro_stats(
                series,
                exclude_month_ints={_month_to_int("2018-06"), _month_to_int("2018-12")},
            )
            self.assertEqual(st_set["TW"]["imf_gov_debt_gdp"]["n_months"], 2)
            self.assertAlmostEqual(st_set["TW"]["imf_gov_debt_gdp"]["mean"], 31.0, places=12)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_leverage_and_tail_distinction_metrics(self):
        import numpy as np
        from scipy import stats as sp_stats
        from core.stage5_cross_hazard_interaction_diagnostics import compute_outlier_preservation_metrics
        from core.stage5_hazard_mitigation_diagnostics import apply_hazard3_transform

        vals = []
        rows = []
        for m_i in range(1, 13):
            ym = f"2018-{m_i:02d}"
            base = 0.05 * m_i
            for k in range(10):
                vals.append(base + 0.002 * k)
                rows.append({"month": ym})
        # Inject distinct heavy upper extremes on final month (strictly above train p99)
        vals[-4:] = [10.0, 50.0, 200.0, 5000.0]
        v_arr = np.array(vals, dtype=np.float64)

        # Test metrics across raw, winsor, smoothers, and rank on SIMULATED fixture
        v_tr_sim = v_arr.copy()
        v_te_sim = v_arr.copy()
        t_raw = apply_hazard3_transform("raw_z", v_tr_sim, v_te_sim, rows, rows, np, sp_stats)
        m_raw = compute_outlier_preservation_metrics(v_tr_sim, v_te_sim, t_raw["pre_tr"], t_raw["pre_te"], rows, rows, np, sp_stats)
        t_win = apply_hazard3_transform("winsor_p01_p99", v_tr_sim, v_te_sim, rows, rows, np, sp_stats)
        m_win = compute_outlier_preservation_metrics(v_tr_sim, v_te_sim, t_win["pre_tr"], t_win["pre_te"], rows, rows, np, sp_stats)
        t_rnk = apply_hazard3_transform("within_month_rank", v_tr_sim, v_te_sim, rows, rows, np, sp_stats)
        m_rnk = compute_outlier_preservation_metrics(v_tr_sim, v_te_sim, t_rnk["pre_tr"], t_rnk["pre_te"], rows, rows, np, sp_stats)

        self.assertGreater(m_raw["max_leverage_share_te"], 0.80)
        self.assertGreater(t_win["test_exact_boundary_ties"], 0)
        self.assertLess(m_win["tail_distinct_ratio_outside_p01_p99"], 1.0)
        self.assertLess(abs(m_rnk["cross_time_median_spearman"]), 0.30)

        for sm in ("robust_softsign", "robust_arctan", "robust_asinh", "yeo_johnson_softsign"):
            t_sm = apply_hazard3_transform(sm, v_tr_sim, v_te_sim, rows, rows, np, sp_stats)
            m_sm = compute_outlier_preservation_metrics(v_tr_sim, v_te_sim, t_sm["pre_tr"], t_sm["pre_te"], rows, rows, np, sp_stats)
            self.assertEqual(t_sm["test_exact_boundary_ties"], 0, msg=sm)
            self.assertAlmostEqual(t_sm["test_spearman_rho_vs_raw"], 1.0, places=12, msg=sm)
            self.assertAlmostEqual(m_sm["tail_distinct_ratio_outside_p01_p99"], 1.0, places=12, msg=sm)
            self.assertGreater(m_sm["cross_time_median_spearman"], 0.90, msg=sm)
            if sm == "robust_asinh":
                # Logarithmic tail is unbounded (log-scale growth vs bounded (-1, 1)), though >2x tighter than raw linear
                self.assertLess(m_sm["max_leverage_share_te"], m_raw["max_leverage_share_te"] * 0.50, msg=sm)
            else:
                self.assertLess(m_sm["max_leverage_share_te"], 0.15, msg=sm)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_cross_hazard_cli_refuses_closed_and_locked_test_quadrants(self):
        import tempfile
        from core.locks import LockViolationError
        from core.stage5_cross_hazard_interaction_diagnostics import (
            run_stage5_cross_hazard_interaction_diagnostics,
        )

        with tempfile.TemporaryDirectory() as td:
            data_dir = Path(td) / "data"
            pipe_dir = Path(td) / "pipe"
            (data_dir / "processed" / "locks").mkdir(parents=True)
            pipe_dir.mkdir(parents=True)
            (data_dir / "processed" / "locks" / "opening_ledger.tsv").write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tstage4_closed_q1_2018_12_only\t250\t2019-2022 remains strictly CLOSED\n",
                encoding="utf-8",
            )
            for bad_q in ("Q2_18", "Q4_18", "Q3_18", "Q1_22", "Q3_22", "all"):
                with self.assertRaises(LockViolationError, msg=f"Should block {bad_q}"):
                    run_stage5_cross_hazard_interaction_diagnostics(
                        data_dir=data_dir,
                        pipeline_dir=pipe_dir,
                        score_quadrants_arg=bad_q,
                    )


class TestStage5MitigationSelectionAndWindowDiagnostics(unittest.TestCase):
    """Tests extended H3 transforms, causal/purged macro baseline windows, inner-CV ridge regularization, no-is_TW Hazard #5 scale adaptation, and quadrant locks on SIMULATED fixtures."""

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_extended_h3_transforms_monotonic_zero_ties_and_cross_time_preserved(self):
        import numpy as np
        from scipy import stats as sp_stats
        from core.stage5_mitigation_selection_and_window_diagnostics import (
            apply_extended_hazard3_transform,
        )

        rng = np.random.default_rng(20261217)
        tr_vals = []
        tr_rows = []
        for m_i in range(1, 11):
            ym = f"2015-{m_i:02d}"
            base = 0.6 * m_i
            vals = base + rng.normal(0.0, 0.4, 25)
            for v in vals:
                tr_vals.append(float(v))
                tr_rows.append({"buy_month": ym, "entity_id": f"SIM_{m_i}"})
        # Inject realistic heavy training outliers
        tr_vals[5] = -35.0
        tr_vals[12] = 65.0

        te_vals = []
        te_rows = []
        for m_i in range(1, 11):
            ym = f"2016-{m_i:02d}"
            base = 0.6 * m_i
            vals = base + rng.normal(0.0, 0.4, 20)
            for v in vals:
                te_vals.append(float(v))
                te_rows.append({"buy_month": ym, "entity_id": f"SIM_TE_{m_i}"})
        # Inject distinct unseen test extremes well outside training [min, max]
        te_vals[0] = -80.0
        te_vals[1] = 90.0
        te_vals[2] = 180.0
        te_vals[3] = 420.0

        tr_a = np.array(tr_vals, dtype=np.float64)
        te_a = np.array(te_vals, dtype=np.float64)

        for t_name in (
            "robust_softsign_c3",
            "robust_arctan_c3",
            "robust_tanh_c3",
            "signed_log1p",
            "train_ecdf_probit",
        ):
            res = apply_extended_hazard3_transform(t_name, tr_a, te_a, tr_rows, te_rows, np, sp_stats)
            self.assertEqual(res["status"], "ok")
            self.assertTrue(np.all(np.isfinite(res["X_tr"])))
            self.assertTrue(np.all(np.isfinite(res["X_te"])))
            self.assertGreater(res["test_spearman_rho_vs_raw"], 0.999)
            self.assertGreaterEqual(res["cross_time_median_spearman"], 0.95)
            if t_name != "robust_tanh_c3":
                self.assertEqual(res["test_exact_boundary_ties"], 0)
                self.assertEqual(res["tail_distinct_ratio_outside_p01_p99"], 1.0)
                self.assertGreaterEqual(res["test_distinct_ratio"], 0.99)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_windowed_macro_transform_causal_no_future_leak_and_matched_start(self):
        import numpy as np
        from core.stage5_mitigation_selection_and_window_diagnostics import (
            compute_windowed_macro_transform,
        )
        from stages.stage3_evaluate import _month_to_int

        tw_pairs = []
        us_pairs = []
        for yr in range(1980, 2016):
            for mo in range(1, 13):
                ym = f"{yr:04d}-{mo:02d}"
                m_int = _month_to_int(ym)
                us_v = 8.0 - 0.015 * ((yr - 1980) * 12 + mo) + 0.1 * ((mo % 4) - 1.5)
                us_pairs.append((m_int, us_v))
                if yr >= 2000:
                    tw_v = 2.0 + 0.01 * ((yr - 2000) * 12 + mo) + 0.08 * ((mo % 3) - 1.0)
                    tw_pairs.append((m_int, tw_v))

        base_series = {
            "TW": {"home_10y_yield": list(tw_pairs)},
            "US": {"home_10y_yield": list(us_pairs)},
        }
        mut_future = {
            "TW": {"home_10y_yield": [(m, v + 999.0 if m > _month_to_int("2010-06") else v) for m, v in tw_pairs]},
            "US": {"home_10y_yield": [(m, v + 999.0 if m > _month_to_int("2010-06") else v) for m, v in us_pairs]},
        }
        mut_purged = {
            "TW": {"home_10y_yield": [(m, v + 500.0 if _month_to_int("2011-01") <= m <= _month_to_int("2012-12") else v) for m, v in tw_pairs]},
            "US": {"home_10y_yield": [(m, v + 500.0 if _month_to_int("2011-01") <= m <= _month_to_int("2012-12") else v) for m, v in us_pairs]},
        }

        probe_rows = [
            {"home_economy_iso2": "TW", "buy_month": "2010-06", "home_10y_yield": str(dict(tw_pairs)[_month_to_int("2010-06")])},
            {"home_economy_iso2": "US", "buy_month": "2010-06", "home_10y_yield": str(dict(us_pairs)[_month_to_int("2010-06")])},
        ]
        early_row = [
            {"home_economy_iso2": "TW", "buy_month": "2000-03", "home_10y_yield": str(dict(tw_pairs)[_month_to_int("2000-03")])},
        ]

        # Causal windows: mutating future > 2010-06 has zero effect on 2010-06; <12 months marks valid=False
        for c_rule in ("W7_rolling_10y_causal", "W8_rolling_15y_causal", "W9_expanding_causal"):
            z1, _, v1, _, _ = compute_windowed_macro_transform(base_series, c_rule, ("home_10y_yield",), probe_rows, [], np=np)
            z2, _, v2, _, _ = compute_windowed_macro_transform(mut_future, c_rule, ("home_10y_yield",), probe_rows, [], np=np)
            self.assertTrue(np.all(v1) and np.all(v2))
            self.assertEqual(float(np.max(np.abs(z1 - z2))), 0.0)
            z_e, _, v_e, _, _ = compute_windowed_macro_transform(base_series, c_rule, ("home_10y_yield",), early_row, [], np=np, min_causal_obs=12)
            self.assertFalse(bool(v_e[0]))
            self.assertTrue(math.isnan(float(z_e[0, 0])))

        # Fixed purged windows & matched TW/US start (W6 starts US at 2000-01 instead of 1980-01)
        ex_lo, ex_hi = _month_to_int("2011-01"), _month_to_int("2012-12")
        for f_rule in ("W0_full_pre_cutoff", "W1_50y_1969", "W6_per_col_matched_tw_us_start"):
            z_b, _, _, _, meta = compute_windowed_macro_transform(
                base_series, f_rule, ("home_10y_yield",), probe_rows, [],
                exclude_min_int=ex_lo, exclude_max_int=ex_hi, np=np,
            )
            z_m, _, _, _, _ = compute_windowed_macro_transform(
                mut_purged, f_rule, ("home_10y_yield",), probe_rows, [],
                exclude_min_int=ex_lo, exclude_max_int=ex_hi, np=np,
            )
            self.assertEqual(float(np.max(np.abs(z_b - z_m))), 0.0)
            if f_rule == "W6_per_col_matched_tw_us_start":
                self.assertEqual(meta["matched_starts"]["home_10y_yield"], _month_to_int("2000-01"))

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_inner_cv_ridge_selector_rescues_collinear_overfit(self):
        import numpy as np
        from core.stage5_mitigation_selection_and_window_diagnostics import (
            select_inner_cv_ridge_lambda,
        )
        from stages.stage3_evaluate import fit_hurdle_lognormal_joint, score_hurdle_lognormal_joint

        rng = np.random.default_rng(20261217)
        n_tr = 150
        n_te = 150
        p = 10

        def _make_block(n_rows, eid_offset):
            rows = []
            z0 = rng.normal(0.0, 1.0, n_rows)
            # Near-collinear columns with tiny noise so OLS/lam=1e-4 blows up on test
            X = z0[:, None] + rng.normal(0.0, 0.02, (n_rows, p))
            m = 0.01 * z0 + rng.normal(0.0, 0.08, n_rows)
            w = np.exp(-2.0 + 0.02 * z0 + rng.normal(0.0, 0.25, n_rows))
            for i in range(n_rows):
                yr = 2005 + (i // 12)
                mo = 1 + (i % 12)
                rows.append({
                    "entity_id": f"SIM_{eid_offset + (i % 15):03d}",
                    "buy_month": f"{yr:04d}-{mo:02d}",
                    "sell_month": f"{yr:04d}-{mo:02d}",
                })
            return X, m, w, rows

        X_tr, m_tr, w_tr, tr_rows = _make_block(n_tr, 0)
        X_te, m_te, w_te, _ = _make_block(n_te, 100)

        for cv_kind in ("cs", "tb"):
            best_lam, diag = select_inner_cv_ridge_lambda(X_tr, m_tr, w_tr, tr_rows, cv_kind, 1, np=np)
            self.assertEqual(diag["status"], "ok")
            self.assertGreaterEqual(best_lam, 10.0)
            mod_reg = fit_hurdle_lognormal_joint(X_tr, m_tr, w_tr, ridge_lambda=best_lam, m_distribution="student_t")
            mod_unreg = fit_hurdle_lognormal_joint(X_tr, m_tr, w_tr, ridge_lambda=1e-4, m_distribution="student_t")
            sc_reg = float(np.mean(score_hurdle_lognormal_joint(mod_reg, X_te, m_te, w_te)["joint_log10"]))
            sc_unreg = float(np.mean(score_hurdle_lognormal_joint(mod_unreg, X_te, m_te, w_te)["joint_log10"]))
            self.assertGreater(sc_reg, sc_unreg)

    @unittest.skipUnless(HAS_NUMPY_SCIPY, "requires numpy/scipy")
    def test_heteroscedastic_scale_diagnostic_no_is_tw_improves_coverage_and_score(self):
        import numpy as np
        from scipy import stats as sp_stats
        from core.calibration_diagnostics import compute_calibration_metrics
        from core.stage5_mitigation_selection_and_window_diagnostics import (
            fit_and_score_heteroscedastic_scale_diagnostic,
        )

        rng = np.random.default_rng(20261217)

        def _make_regimes(n_per):
            regime = np.array([0] * n_per + [1] * n_per, dtype=np.int64)
            s0 = np.where(regime == 0, -1.2, 1.2) + rng.normal(0.0, 0.15, 2 * n_per)
            s1 = rng.normal(0.0, 1.0, 2 * n_per)
            S = np.column_stack([s0, s1])
            X = rng.normal(0.0, 1.0, (2 * n_per, 2))
            sig_m = np.where(regime == 0, 0.04, 0.18)
            sig_z = np.where(regime == 0, 0.18, 0.55)
            m = 0.02 * X[:, 0] + sig_m * rng.normal(0.0, 1.0, 2 * n_per)
            w = np.exp(-1.9 + 0.1 * X[:, 1] + sig_z * rng.normal(0.0, 1.0, 2 * n_per))
            return X, S, m, w, regime

        X_tr, S_tr, m_tr, w_tr, _ = _make_regimes(200)
        X_te, S_te, m_te, w_te, reg_te = _make_regimes(200)

        out = fit_and_score_heteroscedastic_scale_diagnostic(
            X_tr, S_tr, m_tr, w_tr, X_te, S_te, m_te, w_te,
            ridge_lambda=10.0, fixed_m_df=12.0, np=np, sp_stats=sp_stats,
        )
        self.assertGreater(float(np.mean(out["het_joint_log10"])), float(np.mean(out["homo_joint_log10"])) + 0.05)

        lo_m = reg_te == 0
        hi_m = reg_te == 1
        ho_lo = compute_calibration_metrics(out["pit_m_homo"][lo_m])["coverages"]["95pct"]["empirical"]
        ho_hi = compute_calibration_metrics(out["pit_m_homo"][hi_m])["coverages"]["95pct"]["empirical"]
        he_lo = compute_calibration_metrics(out["pit_m_het"][lo_m])["coverages"]["95pct"]["empirical"]
        he_hi = compute_calibration_metrics(out["pit_m_het"][hi_m])["coverages"]["95pct"]["empirical"]
        self.assertLess(abs(he_lo - he_hi), abs(ho_lo - ho_hi))

    def test_cli_refuses_closed_and_locked_test_quadrants(self):
        import tempfile
        from core.locks import LockViolationError
        from core.stage5_mitigation_selection_and_window_diagnostics import (
            run_stage5_mitigation_selection_and_window_diagnostics,
        )

        with tempfile.TemporaryDirectory() as td:
            data_dir = Path(td) / "data"
            pipe_dir = Path(td) / "pipe"
            (data_dir / "processed" / "locks").mkdir(parents=True)
            pipe_dir.mkdir(parents=True)
            (data_dir / "processed" / "locks" / "opening_ledger.tsv").write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tstage4_closed_q1_2018_12_only\t250\t2019-2022 remains strictly CLOSED\n",
                encoding="utf-8",
            )
            for bad_q in ("Q2_18", "Q4_18", "Q3_18", "Q1_22", "Q3_22", "all"):
                with self.assertRaises(LockViolationError, msg=f"Should block {bad_q}"):
                    run_stage5_mitigation_selection_and_window_diagnostics(
                        data_dir=data_dir,
                        pipeline_dir=pipe_dir,
                        score_quadrants_arg=bad_q,
                    )


class TestGate1V4AndStage5LockedMitigationDiagnostics(unittest.TestCase):
    """Tests frozen gate1_parameters_v4.json, v4 5%/0.003 battery rules, 24-family D1+H6-Split spec, and Suite 8 lock guards on SIMULATED fixtures."""

    def test_gate1_v4_lock_chain_and_ledger(self):
        """Verifies gate1_parameters_v4.json freezes tightened 5%/0.003 rules and chains immutably to v3 and opening_ledger.tsv Row 8."""
        import hashlib

        v3_path = PIPELINE_DIR / "gate1_parameters_v3.json"
        v4_path = PIPELINE_DIR / "gate1_parameters_v4.json"
        self.assertTrue(v3_path.is_file())
        self.assertTrue(v4_path.is_file())
        v3_sha = hashlib.sha256(v3_path.read_bytes()).hexdigest()
        v4_doc = json.loads(v4_path.read_text(encoding="utf-8"))
        self.assertTrue(v4_doc["frozen"])
        self.assertEqual(v4_doc["schema_version"], "4.0")
        self.assertEqual(v4_doc["gate1_parameters_v3_sha256"], v3_sha)
        g24 = v4_doc["decisions"]["G1-24_thresholds_and_tolerances"]
        self.assertAlmostEqual(float(g24["bh_fdr"]), 0.05, places=12)
        self.assertAlmostEqual(float(g24["by_fdr_diagnostic"]), 0.05, places=12)
        self.assertAlmostEqual(float(g24["delta_min_floor"]), 0.003, places=12)
        self.assertAlmostEqual(float(g24["delta_min_pct_of_pos_control"]), 0.10, places=12)
        self.assertEqual(g24["delta_min_rule"], "max_of_0.003_and_10pct_of_positive_control_excess_gain")
        snap_ledger = PIPELINE_DIR / "Replication snapshots" / "opening_ledger.tsv"
        self.assertIn("LOCK_CREATED_GATE1_V4", snap_ledger.read_text(encoding="utf-8"))
        live_ledger = PIPELINE_DIR.parent / "Data Downloads" / "Pipeline data" / "processed" / "locks" / "opening_ledger.tsv"
        if live_ledger.is_file():
            self.assertIn("LOCK_CREATED_GATE1_V4", live_ledger.read_text(encoding="utf-8"))

    def test_evaluate_family_battery_v4_tightened_5pct_and_003_floor(self):
        """Verifies evaluate_family_battery enforces 5% BH/BY FDR and max(0.003, 10% positive-control excess gain) under v4 on SIMULATED data."""
        if _NP_CHECK is None:
            self.fail("SciPy/NumPy required under PAI_REQUIRE_SCIENTIFIC_STACK=1")
        rng = _NP_CHECK.random.default_rng(20261217)
        strata_names = ["S00_very_complete", "S04_rest", "S05_rest"]
        n_cos = 36
        n_mos = 48
        months = [f"{2015 + (m // 12):04d}-{(m % 12) + 1:02d}" for m in range(n_mos)]
        entity_master = []
        for c in range(n_cos):
            entity_master.append({
                "entity_id": f"SIM_V4_E{c:03d}",
                "sampling_stratum_id": strata_names[c % 3],
                "side": "train_company",
                "train_cv_fold": str(c % 5),
            })
        sim_rows = []
        for c in range(n_cos):
            sid = strata_names[c % 3]
            eco = "US" if c % 3 == 0 else "TW"
            prev_w = 0.15
            for t, ym in enumerate(months):
                co_sig = float(rng.standard_normal())
                co_null = float(rng.standard_normal())
                m_val = 0.003 + 0.030 * co_sig + 0.08 * float(rng.standard_normal())
                # Moderate lag1 persistence yields positive_control_excess_gain inside (0.003, 0.025) so v4 clamps to 0.003 while v3 < 0.003
                log_w = -1.9 + 0.25 * (math.log(prev_w) + 1.9) + 0.10 * co_sig + 0.35 * float(rng.standard_normal())
                w_val = math.exp(log_w)
                sim_rows.append({
                    "entity_id": f"SIM_V4_E{c:03d}",
                    "side": "train_company",
                    "train_cv_fold": str(c % 5),
                    "sampling_stratum_id": sid,
                    "home_economy_iso2": eco,
                    "month": ym,
                    "target_status": "observed_full_month",
                    "m_direction": f"{m_val:.8f}",
                    "w_gap": f"{w_val:.8f}",
                    "lag1_w_gap": f"{prev_w:.8f}",
                    "imf_real_gdp_growth": f"{float(rng.standard_normal()):.6f}",
                    "us_unemp_rate": "",
                    "us_ip_12m_pct": "",
                    "capex_to_assets": f"{co_sig:.6f}",
                    "trailing_12m_div_yield": f"{co_null:.6f}",
                    "input_period_end": "",
                    "status_flag": "",
                })
                prev_w = w_val

        common_kw = dict(
            tier="tier1",
            horizon_months=1,
            cutoff_month="2018-12",
            primary_family_ids=["investment", "shares_payouts"],
            master_seed="20261217",
            n1_placebo=30,
            k_max=3,
            n_total_override=60,
            run_section75=False,
            repo_root=find_repo_root(PIPELINE_DIR),
        )
        res_v3 = evaluate_family_battery(
            sim_rows,
            entity_master,
            fdr_level_text="0.10",
            by_fdr_level_text="0.10",
            delta_min_pct_of_pos_control=0.10,
            delta_min_floor=0.0,
            **common_kw,
        )
        res_v4 = evaluate_family_battery(
            sim_rows,
            entity_master,
            fdr_level_text="0.05",
            by_fdr_level_text="0.05",
            delta_min_pct_of_pos_control=0.10,
            delta_min_floor=0.003,
            **common_kw,
        )
        self.assertEqual(res_v3["status"], "ok")
        self.assertEqual(res_v4["status"], "ok")
        self.assertTrue(res_v4["positive_control_passed"])
        pos_ex = float(res_v4["positive_control"]["excess_gain"])
        self.assertGreater(pos_ex, 0.0)
        self.assertLess(0.10 * pos_ex, 0.003)
        self.assertAlmostEqual(float(res_v3["delta_min"]), 0.10 * pos_ex, places=12)
        self.assertAlmostEqual(float(res_v4["delta_min"]), 0.003, places=12)
        self.assertEqual(res_v4["delta_min_source"], "max_of_0.003_and_10pct_of_positive_control_excess_gain")
        self.assertIn("BH_5pct_exact_Fraction", res_v4["primary_fdr_rule"])
        self.assertIn("BY_5pct_exact_Fraction", res_v4["primary_fdr_rule"])

    def test_canonical_24_family_specs_h6_split_d1_d2(self):
        """Verifies D1 Option A + H6-Split + D2 pair1_10y_curve produces an exact 16-confirmatory + 8-exploratory 24-family partition."""
        from core.stage5_locked_mitigation_and_macro_diagnostics import build_canonical_24_family_specs
        from stages.stage3_align import ALIGNED_TIER2_COLUMNS

        specs = build_canonical_24_family_specs()
        self.assertEqual(len(specs), 24)
        self.assertEqual(len({s["family_id"] for s in specs}), 24)
        by_id = {s["family_id"]: s for s in specs}
        self.assertNotIn("oecd_ecb_stress_stage4", by_id)
        self.assertEqual(by_id["ecb_ciss_stress_stage4"]["d1_partition"], "confirmatory_m_primary")
        self.assertTrue(by_id["ecb_ciss_stress_stage4"]["q1_18_meets_n_min_30"])
        self.assertEqual(by_id["oecd_cli_stage4"]["d1_partition"], "exploratory_n_lt_30")
        self.assertFalse(by_id["oecd_cli_stage4"]["q1_18_meets_n_min_30"])
        self.assertEqual(tuple(by_id["home_yield_curve_stage4"]["columns"]), ("home_10y_yield", "home_yield_curve"))
        self.assertEqual(tuple(by_id["home_yield_curve_stage4"]["sensitivity_columns"]), ("home_short_rate",))
        conf = [s for s in specs if s["d1_partition"] == "confirmatory_m_primary"]
        exp = [s for s in specs if s["d1_partition"] == "exploratory_n_lt_30"]
        self.assertEqual(len(conf), 16)
        self.assertEqual(len(exp), 8)
        t2_set = set(ALIGNED_TIER2_COLUMNS)
        for sp in specs:
            self.assertTrue(set(sp["columns"]).issubset(t2_set))

    def test_suite8_macro_policy_and_quadrant_seal_refusal(self):
        """Verifies SIMULATED macro smoothing bounds and fail-closed LockViolationError on closed/sealed quadrants in Suite 8 runner."""
        from core.calibration_diagnostics import _require_scientific_stack
        from core.locks import LockViolationError
        from core.stage5_locked_mitigation_and_macro_diagnostics import (
            _apply_macro_policy_matrix,
            run_stage5_locked_mitigation_and_macro_diagnostics,
        )

        np_m, sp_stats, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(77)
        X_tr = rng.normal(0.0, 1.0, (60, 3))
        X_te = rng.normal(0.0, 1.0, (20, 3))
        X_te[0, 0] = 25.0
        cols = ("imf_gov_debt_gdp", "gpr_home_country_index", "home_cb_balance_sheet_12m_pct")
        rows_tr = [{"entity_id": "SIM_A", "month": "2010-01"} for _ in range(60)]
        rows_te = [{"entity_id": "SIM_A", "month": "2011-01"} for _ in range(20)]

        none_tr, none_te = _apply_macro_policy_matrix(X_tr, X_te, cols, "macro_none", rows_tr, rows_te, np_m, sp_stats)
        np_m.testing.assert_allclose(none_tr, X_tr)
        self.assertGreater(float(none_te[0, 0]), 20.0)

        h_tr, h_te = _apply_macro_policy_matrix(X_tr, X_te, cols, "macro_heavy_only_softsign", rows_tr, rows_te, np_m, sp_stats)
        self.assertIsNotNone(h_tr)
        self.assertGreater(float(h_te[0, 0]), 20.0)

        all_tr, all_te = _apply_macro_policy_matrix(X_tr, X_te, cols, "macro_all_softsign", rows_tr, rows_te, np_m, sp_stats)
        self.assertIsNotNone(all_tr)
        self.assertLess(float(np_m.max(np_m.abs(all_te))), 5.0)

        with tempfile.TemporaryDirectory() as td:
            data_dir = Path(td) / "data"
            pipe_dir = Path(td) / "pipe"
            (data_dir / "processed" / "locks").mkdir(parents=True)
            pipe_dir.mkdir(parents=True)
            (data_dir / "processed" / "locks" / "opening_ledger.tsv").write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tstage4_closed_q1_2018_12_only\t250\t2019-2022 remains strictly CLOSED\n",
                encoding="utf-8",
            )
            for bad_q in ("Q2_18", "Q4_18", "Q3_18", "Q1_22", "Q3_22", "all"):
                with self.assertRaises(LockViolationError, msg=f"Should block {bad_q}"):
                    run_stage5_locked_mitigation_and_macro_diagnostics(
                        data_dir=data_dir,
                        pipeline_dir=pipe_dir,
                        score_quadrants_arg=bad_q,
                    )


class TestStage5SelectiveSmoothingAndH2ConfidenceDiagnostics(unittest.TestCase):
    """Unit tests on SIMULATED fixtures for Suite 9 selective smoothing, fast PIT/MAE parity, inner-ridge cache parity, 4-method confidence audit, and lock enforcement."""

    def test_accuracy_and_fast_pit_calibration_parity_and_pit_w_shapes(self):
        from core.calibration_diagnostics import _require_scientific_stack, compute_calibration_metrics
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
            compute_fast_pit_coverages_50_90_95,
            compute_ipw_accuracy_and_calibration,
        )

        np_m, sp_stats, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(901)
        n_cos = 12
        rows_per = 5
        n_rows = n_cos * rows_per
        eids = [f"SIM_S9_E{i // rows_per:02d}" for i in range(n_rows)]
        dp = {f"SIM_S9_E{c:02d}": 0.25 for c in range(n_cos)}

        m_te = rng.normal(0.01, 0.08, n_rows)
        pred_m = rng.normal(0.0, 0.03, n_rows)
        w_te = np_m.abs(rng.normal(0.14, 0.05, n_rows)) + 0.01
        w_te[0] = 0.0
        w_te[7] = 0.0
        pos_mask = w_te > 0.0
        pred_w_med = np_m.abs(rng.normal(0.13, 0.03, n_rows)) + 0.01
        pred_w_mean = pred_w_med * 1.04
        is_tw = np_m.array([1.0 if ((i // rows_per) % 2 == 0) else 0.0 for i in range(n_rows)], dtype=np_m.float64)
        pit_m = sp_stats.t.cdf((m_te - pred_m) / 0.075, df=6.0)
        pit_w_full = sp_stats.norm.cdf((np_m.log(np_m.maximum(w_te, 1e-6)) - np_m.log(pred_w_med)) / 0.45)
        pit_w_pos = pit_w_full[pos_mask]

        # 1. Parity with calibration_diagnostics.compute_calibration_metrics & scoring.compute_log_return_mae_rmse_pct
        cal_m_ref = compute_calibration_metrics(pit_m)
        cal_w_ref = compute_calibration_metrics(pit_w_pos)
        fast_d = compute_fast_pit_coverages_50_90_95(pit_m, is_tw, pit_w_pos, is_tw[pos_mask], np_m)
        self.assertAlmostEqual(fast_d["m50_all"], cal_m_ref["coverages"]["50pct"]["empirical"], places=12)
        self.assertAlmostEqual(fast_d["m90_all"], cal_m_ref["coverages"]["90pct"]["empirical"], places=12)
        self.assertAlmostEqual(fast_d["m95_all"], cal_m_ref["coverages"]["95pct"]["empirical"], places=12)
        self.assertAlmostEqual(fast_d["w95_all"], cal_w_ref["coverages"]["95pct"]["empirical"], places=12)

        mae_m_ref = compute_log_return_mae_rmse_pct(pred_m, m_te)
        mae_w_med_ref = compute_log_return_mae_rmse_pct(pred_w_med, w_te)
        mae_w_mean_ref = compute_log_return_mae_rmse_pct(pred_w_mean, w_te)

        acc_pos = compute_ipw_accuracy_and_calibration(
            eids_te=eids, m_te=m_te, w_te=w_te, pred_m=pred_m, pred_w_med=pred_w_med,
            pred_w_mean=pred_w_mean, pit_m=pit_m, pit_w=pit_w_pos, is_tw_te=is_tw,
            pos_te_mask=pos_mask, dp=dp, np=np_m,
        )
        acc_full = compute_ipw_accuracy_and_calibration(
            eids_te=eids, m_te=m_te, w_te=w_te, pred_m=pred_m, pred_w_med=pred_w_med,
            pred_w_mean=pred_w_mean, pit_m=pit_m, pit_w=pit_w_full, is_tw_te=is_tw,
            pos_te_mask=pos_mask, dp=dp, np=np_m,
        )
        for k in ("m_mae_pp", "m_rmse_pp", "w_mae_pp", "w_rmse_pp", "m50_all", "m90_all", "m95_all", "w95_all", "cal_err_95"):
            self.assertAlmostEqual(acc_pos[k], acc_full[k], places=12)
        self.assertAlmostEqual(acc_pos["m_mae_pp"], mae_m_ref["mae_log_return_pct_pts"], places=10)
        self.assertAlmostEqual(acc_pos["m_rmse_pp"], mae_m_ref["rmse_log_return_pct_pts"], places=10)
        self.assertAlmostEqual(acc_pos["w_mae_pp"], mae_w_med_ref["mae_log_return_pct_pts"], places=10)
        self.assertAlmostEqual(acc_pos["w_rmse_pp"], mae_w_mean_ref["rmse_log_return_pct_pts"], places=10)

        with self.assertRaises(ValueError):
            compute_ipw_accuracy_and_calibration(
                eids_te=eids, m_te=m_te, w_te=w_te, pred_m=pred_m, pred_w_med=pred_w_med,
                pred_w_mean=pred_w_mean, pit_m=pit_m, pit_w=pit_w_pos[:-1], is_tw_te=is_tw,
                pos_te_mask=pos_mask, dp=dp, np=np_m,
            )

    def test_paired_comparison_with_confidence_oracle_and_degenerate(self):
        from core.calibration_diagnostics import _require_scientific_stack
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import compute_paired_comparison_with_confidence

        _, sp_stats, _, _ = _require_scientific_stack()
        dp = {f"SIM_C{i:02d}": (0.2 if i < 6 else 0.5) for i in range(12)}
        co_a = {f"SIM_C{i:02d}": 0.02 + 0.002 * (i % 4) for i in range(12)}
        co_b = {f"SIM_C{i:02d}": 0.005 - 0.001 * (i % 3) for i in range(12)}
        folds_a = [0.021, 0.019, 0.025, 0.022, 0.018]
        folds_b = [0.004, 0.007, 0.002, 0.006, 0.005]

        res = compute_paired_comparison_with_confidence(co_a, co_b, folds_a, folds_b, dp)
        expected_se_eff = max(res["se_company"], res["se_time_block"])
        self.assertAlmostEqual(res["se_eff"], expected_se_eff, places=12)
        self.assertAlmostEqual(res["z_stat"], res["delta_ipw"] / expected_se_eff, places=12)
        self.assertAlmostEqual(res["one_sided_conf_gt0"], float(sp_stats.norm.cdf(res["z_stat"])), places=12)
        self.assertAlmostEqual(res["two_sided_p"], float(2.0 * sp_stats.norm.sf(abs(res["z_stat"]))), places=12)
        self.assertAlmostEqual(res["ci95_low"], res["delta_ipw"] - 1.959963984540054 * expected_se_eff, places=12)
        self.assertAlmostEqual(res["ci95_high"], res["delta_ipw"] + 1.959963984540054 * expected_se_eff, places=12)
        self.assertEqual(res["tb_fold_wins"], 5)
        self.assertEqual(res["tb_n_folds"], 5)

        same = compute_paired_comparison_with_confidence(co_a, co_a, folds_a, folds_a, dp)
        self.assertEqual(same["delta_ipw"], 0.0)
        self.assertEqual(same["z_stat"], 0.0)
        self.assertAlmostEqual(same["one_sided_conf_gt0"], 0.5, places=12)
        self.assertAlmostEqual(same["two_sided_p"], 1.0, places=12)
        self.assertTrue(same["inside_50pct_band"])

    def test_unsupervised_tail_gate_zero_y_peeking_and_thresholds(self):
        import inspect
        from core.calibration_diagnostics import _require_scientific_stack
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import evaluate_unsupervised_tail_gate

        sig = inspect.signature(evaluate_unsupervised_tail_gate)
        self.assertEqual(list(sig.parameters.keys())[0], "z_tr")
        for y_tok in ("m_tr", "w_tr", "y_tr", "m_te", "w_te"):
            self.assertNotIn(y_tok, sig.parameters)

        np_m, _, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(1234)
        z_calm = np_m.clip(rng.normal(0.0, 1.0, 500), -2.8, 2.8)
        out_calm = evaluate_unsupervised_tail_gate(z_calm, np=np_m)
        self.assertFalse(out_calm["trigger_smooth"])
        self.assertLessEqual(out_calm["max_abs_z"], 4.5)

        z_spike = np_m.concatenate([z_calm, np_m.array([6.5])])
        out_spike = evaluate_unsupervised_tail_gate(z_spike, np=np_m)
        self.assertTrue(out_spike["trigger_smooth"])
        self.assertGreater(out_spike["max_abs_z"], 4.5)

    def test_inner_ridge_cache_exact_parity_cs_and_tb(self):
        from core.calibration_diagnostics import _require_scientific_stack
        from core.stage5_mitigation_selection_and_window_diagnostics import select_inner_cv_ridge_lambda
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
            precompute_inner_ridge_target_cache,
            select_inner_cv_ridge_lambda_from_cache,
        )

        np_m, _, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(4242)
        rows = []
        months = [f"201{yr}-{mo:02d}" for yr in range(1, 5) for mo in range(1, 13)]
        for i in range(96):
            mo = months[i % len(months)]
            yr, m_num = map(int, mo.split("-"))
            s_mo = f"{yr + (m_num // 12):04d}-{(m_num % 12) + 1:02d}"
            rows.append({
                "entity_id": f"SIM_IR_{i % 12:02d}",
                "month": mo,
                "sell_month": s_mo,
            })
        m_tr = rng.normal(0.0, 0.08, 96)
        w_tr = np_m.abs(rng.normal(0.15, 0.05, 96)) + 0.01

        for cv_kind, h_m in (("cs", 1), ("tb", 1), ("tb", 12)):
            cache = precompute_inner_ridge_target_cache(m_tr, w_tr, rows, cv_kind, h_m, np=np_m)
            for p in (2, 5):
                X_tr = rng.normal(0.0, 1.0, (96, p))
                lam_ref, info_ref = select_inner_cv_ridge_lambda(X_tr, m_tr, w_tr, rows, cv_kind, h_m, np=np_m)
                lam_cat, info_cat = select_inner_cv_ridge_lambda_from_cache(X_tr, cache, np=np_m)
                self.assertEqual(lam_cat, lam_ref)
                self.assertEqual(info_cat.get("status"), info_ref.get("status"))
                if "best_score" in info_ref:
                    self.assertAlmostEqual(info_cat["best_score"], info_ref["best_score"], places=12)

    def test_4method_selection_audit_safety_parsimony_confidence_minimax(self):
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import run_4method_selection_audit

        dp = {f"SIM_M{i:02d}": 0.25 for i in range(10)}
        recs = [
            {
                "model_id": "SIM_BASE_LOW",
                "cost_rank": 1,
                "n_families": 9,
                "mean_dec3": 0.005,
                "dec_by_view": {"tier1": 0.005, "h1": 0.005, "h12": 0.005},
                "mean_cal_err_95": 0.015,
                "tb_r2l": -0.10,
                "company_means": {f"SIM_M{i:02d}": 0.005 for i in range(10)},
                "fold_ipw_scores": [0.004, 0.006, 0.005, 0.004, 0.006],
            },
            {
                "model_id": "SIM_LEAK_HIGH",
                "cost_rank": 2,
                "n_families": 9,
                "mean_dec3": 0.040,
                "dec_by_view": {"tier1": 0.045, "h1": 0.040, "h12": 0.035},
                "mean_cal_err_95": 0.015,
                "tb_r2l": 0.15,
                "company_means": {f"SIM_M{i:02d}": 0.040 for i in range(10)},
                "fold_ipw_scores": [0.039, 0.041, 0.040, 0.039, 0.041],
            },
            {
                "model_id": "SIM_MID_NOISY",
                "cost_rank": 2,
                "n_families": 9,
                "mean_dec3": 0.007,
                "dec_by_view": {"tier1": 0.012, "h1": 0.010, "h12": -0.001},
                "mean_cal_err_95": 0.015,
                "tb_r2l": -0.12,
                "company_means": {f"SIM_M{i:02d}": 0.007 + (0.04 if i % 2 == 0 else -0.04) for i in range(10)},
                "fold_ipw_scores": [0.025, -0.015, 0.020, -0.010, 0.015],
            },
            {
                "model_id": "SIM_STRONG_SAFE",
                "cost_rank": 3,
                "n_families": 9,
                "mean_dec3": 0.030,
                "dec_by_view": {"tier1": 0.030, "h1": 0.031, "h12": 0.029},
                "mean_cal_err_95": 0.012,
                "tb_r2l": -0.15,
                "company_means": {f"SIM_M{i:02d}": 0.030 + 0.0005 * (i % 2) for i in range(10)},
                "fold_ipw_scores": [0.029, 0.031, 0.030, 0.030, 0.030],
            },
        ]
        audit = run_4method_selection_audit(recs, dp, safe_filter=lambda r: r["tb_r2l"] <= 0.0)
        self.assertEqual(audit["M1_plain_argmax_winner"], "SIM_LEAK_HIGH")
        self.assertNotEqual(audit["M3_safety_gated_strictly_highest"], "SIM_LEAK_HIGH")
        self.assertEqual(audit["M3_safety_gated_strictly_highest"], "SIM_STRONG_SAFE")
        self.assertEqual(audit["M4_confidence_gated_winners"]["conf_95pct"], "SIM_STRONG_SAFE")
        self.assertEqual(audit["M4_minimax_regret_safe_winner"], "SIM_STRONG_SAFE")

        noisy_audit = run_4method_selection_audit([recs[0], recs[2]], dp, safe_filter=lambda r: r["tb_r2l"] <= 0.0)
        self.assertEqual(noisy_audit["M1_plain_argmax_winner"], "SIM_MID_NOISY")
        self.assertEqual(noisy_audit["M4_confidence_gated_winners"]["conf_75pct"], "SIM_BASE_LOW")
        self.assertEqual(noisy_audit["M4_confidence_gated_winners"]["conf_95pct"], "SIM_BASE_LOW")

    def test_het_prediction_keys_and_quadrant_seal_refusal(self):
        from core.calibration_diagnostics import _require_scientific_stack
        from core.locks import LockViolationError
        from core.stage5_mitigation_selection_and_window_diagnostics import fit_and_score_heteroscedastic_scale_diagnostic
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
            run_stage5_selective_smoothing_and_h2_confidence_diagnostics,
        )

        np_m, sp_stats, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(2026)
        n_tr, n_te = 80, 30
        X_tr = rng.normal(0.0, 1.0, (n_tr, 3))
        S_tr = rng.normal(0.0, 1.0, (n_tr, 4))
        m_tr = 0.02 * X_tr[:, 0] + rng.normal(0.0, 0.06, n_tr)
        w_tr = np_m.abs(0.14 + 0.03 * S_tr[:, 0] + rng.normal(0.0, 0.03, n_tr)) + 0.01
        X_te = rng.normal(0.0, 1.0, (n_te, 3))
        S_te = rng.normal(0.0, 1.0, (n_te, 4))
        m_te = 0.02 * X_te[:, 0] + rng.normal(0.0, 0.06, n_te)
        w_te = np_m.abs(0.14 + 0.03 * S_te[:, 0] + rng.normal(0.0, 0.03, n_te)) + 0.01

        hs = fit_and_score_heteroscedastic_scale_diagnostic(
            X_tr, S_tr, m_tr, w_tr, X_te, S_te, m_te, w_te,
            ridge_lambda=10.0, fixed_m_df=8.0, np=np_m, sp_stats=sp_stats,
        )
        for key in ("pred_m", "pred_z_te", "pred_w_med", "pred_w_mean_homo", "pred_w_mean_het", "p0_hat"):
            self.assertIn(key, hs)
        self.assertEqual(tuple(hs["pred_m"].shape), (n_te,))
        self.assertEqual(tuple(hs["pred_w_med"].shape), (n_te,))
        np_m.testing.assert_allclose(hs["pred_w_med"], np_m.exp(hs["pred_z_te"]))
        self.assertTrue(all(np_m.all(np_m.isfinite(hs[k])) for k in ("pred_m", "pred_z_te", "pred_w_med", "pred_w_mean_homo", "pred_w_mean_het")))

        with tempfile.TemporaryDirectory() as td:
            data_dir = Path(td) / "data"
            pipe_dir = Path(td) / "pipe"
            (data_dir / "processed" / "locks").mkdir(parents=True)
            pipe_dir.mkdir(parents=True)
            (data_dir / "processed" / "locks" / "opening_ledger.tsv").write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tstage4_closed_q1_2018_12_only\t250\t2019-2022 remains strictly CLOSED\n",
                encoding="utf-8",
            )
            for bad_q in ("Q2_18", "Q4_18", "Q3_18", "Q1_22", "Q3_22", "all"):
                with self.assertRaises(LockViolationError, msg=f"Should block {bad_q}"):
                    run_stage5_selective_smoothing_and_h2_confidence_diagnostics(
                        data_dir=data_dir,
                        pipeline_dir=pipe_dir,
                        score_quadrants_arg=bad_q,
                    )

    def test_suite9c_coupled_pair_smoothing_audit_common_companies_and_contract(self):
        """Verifies Suite 9C coupled-pair helper intersects common companies across tier1/h1/h12 cleanly with zero KeyError or private-ID leak on SIMULATED data."""
        from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
        from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import _evaluate_coupled_pair_family_3v
        from stages.stage3_evaluate import _month_to_int

        np_m, sp_stats, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(903)

        def _ym_add(base_ym, offset):
            y, m = (int(x) for x in base_ym.split("-"))
            tot = y * 12 + (m - 1) + offset
            return f"{tot // 12:04d}-{(tot % 12) + 1:02d}"

        all_macros_months = [_ym_add("2004-01", k) for k in range(180)]
        epu_vals = {ym: float(100.0 + 18.0 * rng.standard_normal() + (95.0 if k % 41 == 0 else 0.0)) for k, ym in enumerate(all_macros_months)}
        gpr_tw = {ym: float(0.05 + 0.02 * abs(rng.standard_normal())) for ym in all_macros_months}
        gpr_us = {ym: float(2.0 + 0.6 * abs(rng.standard_normal())) for ym in all_macros_months}

        macro_series = {
            "TW": {"gpr_home_country_index": [(_month_to_int(ym), gpr_tw[ym]) for ym in all_macros_months]},
            "US": {"gpr_home_country_index": [(_month_to_int(ym), gpr_us[ym]) for ym in all_macros_months]},
        }
        global_series = {
            "epu_global_index": [(_month_to_int(ym), epu_vals[ym]) for ym in all_macros_months],
        }

        common_cos = [f"SIM_9C_E{c:02d}" for c in range(10)]
        extra_co = "SIM_9C_EXTRA_T1"
        entity_master = []
        for idx, cid in enumerate(common_cos + [extra_co]):
            is_tw = idx % 2 == 1
            entity_master.append({
                "entity_id": cid,
                "side": "train_company",
                "jurisdiction_exchange": ("TW" if is_tw else "US"),
                "home_economy_iso2": ("TW" if is_tw else "US"),
                "sampling_stratum_id": ("S02_rest|TW|active|2000_2009" if is_tw else "S00_very_complete"),
            })
        for p_idx in range(20):
            entity_master.append({
                "entity_id": f"SIM_9C_POOL_{p_idx:02d}",
                "side": "train_company",
                "jurisdiction_exchange": ("TW" if p_idx % 2 == 1 else "US"),
                "home_economy_iso2": ("TW" if p_idx % 2 == 1 else "US"),
                "sampling_stratum_id": ("S02_rest|TW|active|2000_2009" if p_idx % 2 == 1 else "S00_very_complete"),
            })

        def _make_rows(cos_list, *, tier, horizon_m, n_months):
            rows_out = []
            for idx, cid in enumerate(cos_list):
                is_tw = idx % 2 == 1
                sid = "S02_rest|TW|active|2000_2009" if is_tw else "S00_very_complete"
                eco = "TW" if is_tw else "US"
                prev_w = 0.16
                for t in range(n_months):
                    bm = _ym_add("2009-01", t)
                    sm = _ym_add(bm, horizon_m)
                    epu_v = epu_vals[bm]
                    gpr_v = gpr_tw[bm] if is_tw else gpr_us[bm]
                    m_val = 0.002 - 0.005 * ((epu_v - 100.0) / 30.0) + 0.06 * float(rng.standard_normal())
                    w_val = max(0.02, 0.15 + 0.02 * (0.0 if is_tw else 1.0) + 0.03 * float(rng.standard_normal()))
                    r = {
                        "entity_id": cid,
                        "side": "train_company",
                        "train_cv_fold": str(idx % 5),
                        "sampling_stratum_id": sid,
                        "jurisdiction_exchange": eco,
                        "home_economy_iso2": eco,
                        "target_status": "observed_full_month",
                        "m_direction": f"{m_val:.8f}",
                        "w_gap": f"{w_val:.8f}",
                        "lag1_w_gap": f"{prev_w:.8f}",
                        "real_2025_usd_mcap_fx": f"{1e9 if is_tw else 4e9:.2f}",
                        "epu_global_index": f"{epu_v:.6f}",
                        "gpr_home_country_index": f"{gpr_v:.6f}",
                    }
                    if tier == "tier1":
                        r["month"] = bm
                    else:
                        r["buy_month"] = bm
                        r["sell_month"] = sm
                    rows_out.append(r)
                    prev_w = w_val
            return rows_out

        views_by_key = {
            "tier1": _make_rows(common_cos + [extra_co], tier="tier1", horizon_m=0, n_months=60),
            "h1": _make_rows(common_cos, tier="tier2", horizon_m=1, n_months=60),
            "h12": _make_rows(common_cos, tier="tier2", horizon_m=12, n_months=60),
        }

        res = _evaluate_coupled_pair_family_3v(
            family_id="uncertainty_epu_gpr_stage4",
            d1_partition="confirmatory_m_primary",
            within_cols=("gpr_home_country_index",),
            global_cols=("epu_global_index",),
            views_by_key=views_by_key,
            entity_master_rows=entity_master,
            feasible_pool_overrides=None,
            macro_series=macro_series,
            global_series=global_series,
            cutoff_month="2018-12",
            np=np_m,
            sp_stats=sp_stats,
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["n_common_3v_companies"], len(common_cos))
        expected_cfgs = {
            "both_unsmoothed",
            "only_epu_global_index_smoothed",
            "only_gpr_home_country_index_smoothed",
            "both_smoothed",
        }
        self.assertEqual(set(res["configs"].keys()), expected_cfgs)
        for cname in expected_cfgs:
            cfg = res["configs"][cname]
            self.assertEqual(cfg["n_common_3v_companies"], len(common_cos))
            self.assertTrue(math.isfinite(cfg["dec3_het_feature"]))
            self.assertTrue(math.isfinite(cfg["mean_m_mae_pp"]))
            self.assertTrue(math.isfinite(cfg["mean_w_mae_pp"]))
            self.assertTrue(math.isfinite(cfg["mean_cal_err_95"]))
            self.assertEqual(cfg["vs_both_unsmoothed"]["n_common_companies"], len(common_cos))
        self.assertEqual(res["configs"]["both_unsmoothed"]["vs_both_unsmoothed"]["delta_ipw"], 0.0)
        assert_no_private_identifiers(res)


class TestStage5NonlinearMitigationDiagnostics(unittest.TestCase):
    """Synthetic verification of Suite 10 exact Option 2A likelihood parity, pw_lin_iso linear-skip invariance, is_TW classifiers, and lock enforcement."""

    def test_score_option2a_predictions_both_scales_exact_parity_with_ridge_diagnostic(self):
        """Verifies score_option2a_predictions_both_scales matches fit_and_score_heteroscedastic_scale_diagnostic bit-for-bit (< 1e-11)."""
        from core.calibration_diagnostics import _require_scientific_stack
        from core.stage5_mitigation_selection_and_window_diagnostics import fit_and_score_heteroscedastic_scale_diagnostic
        from core.stage5_nonlinear_mitigation_diagnostics import score_option2a_predictions_both_scales
        from stages.stage3_evaluate import fit_hurdle_lognormal_joint, score_hurdle_lognormal_joint

        np_m, sp_stats, _, _ = _require_scientific_stack()
        rng = np_m.random.default_rng(1001)
        n_tr, n_te = 160, 50
        X_tr = rng.standard_normal((n_tr, 4))
        X_te = rng.standard_normal((n_te, 4))
        S_tr = rng.standard_normal((n_tr, 4))
        S_te = rng.standard_normal((n_te, 4))
        m_tr = 0.005 + 0.02 * X_tr[:, 0] + (0.04 + 0.02 * np_m.abs(S_tr[:, 0])) * rng.standard_t(6.0, size=n_tr)
        m_te = 0.005 + 0.02 * X_te[:, 0] + (0.04 + 0.02 * np_m.abs(S_te[:, 0])) * rng.standard_t(6.0, size=n_te)
        w_tr = np_m.exp(-1.9 + 0.1 * X_tr[:, 1] + 0.25 * rng.standard_normal(n_tr))
        w_te = np_m.exp(-1.9 + 0.1 * X_te[:, 1] + 0.25 * rng.standard_normal(n_te))
        w_tr[:8] = 0.0
        w_te[:3] = 0.0

        ref = fit_and_score_heteroscedastic_scale_diagnostic(
            X_tr, S_tr, m_tr, w_tr, X_te, S_te, m_te, w_te, ridge_lambda=10.0, fixed_m_df=6.0, np=np_m, sp_stats=sp_stats,
        )
        mod_h = fit_hurdle_lognormal_joint(X_tr, m_tr, w_tr, ridge_lambda=10.0, m_distribution="student_t", fixed_m_df=6.0)
        sc_tr = score_hurdle_lognormal_joint(mod_h, X_tr, m_tr, w_tr)
        pos_tr = w_tr > 0.0
        r_m_cal = m_tr - sc_tr["pred_m"]
        r_z_cal_pos = np_m.log(w_tr[pos_tr]) - np_m.log(sc_tr["pred_w_median"][pos_tr])

        got_exact = score_option2a_predictions_both_scales(
            r_m_cal, r_z_cal_pos, S_tr, pos_tr, w_tr,
            ref["pred_m"], ref["pred_z_te"], S_te, m_te, w_te,
            fixed_m_df=6.0, var_m_homo_override=mod_h["var_m"], var_z_homo_override=mod_h["var_z"],
            np=np_m, sp_stats=sp_stats,
        )
        for key in ("homo_joint_log10", "het_joint_log10", "pit_m_homo", "pit_m_het", "pit_w_homo", "pit_w_het", "pred_w_mean_het"):
            np_m.testing.assert_allclose(got_exact[key], ref[key], rtol=1e-11, atol=1e-11)

        got_em = score_option2a_predictions_both_scales(
            r_m_cal, r_z_cal_pos, S_tr, pos_tr, w_tr,
            ref["pred_m"], ref["pred_z_te"], S_te, m_te, w_te,
            fixed_m_df=6.0, np=np_m, sp_stats=sp_stats,
        )
        np_m.testing.assert_allclose(got_em["het_joint_log10"], ref["het_joint_log10"], rtol=1e-7, atol=1e-7)

    def test_pw_lin_iso_strict_linear_skip_invariant_across_all_nonlinear_models(self):
        """Proves holding X_sym fixed and varying ne across (-2,-1,0,1,2) gives exact linear pred_m and pred_z (2nd diff < 1e-10) for spline_ridge, hgb, and mlp under pw_lin_iso."""
        from core.stage5_nonlinear_mitigation_diagnostics import _require_nonlinear_stack, fit_predict_nonlinear_option2a_fold

        sk = _require_nonlinear_stack()
        np_m = sk["np"]
        rng = np_m.random.default_rng(1002)
        n_tr = 180
        X_sym_tr = rng.standard_normal((n_tr, 3))
        X_sym_tr[:, 1] = (rng.random(n_tr) < 0.3).astype(np_m.float64)
        ne_tr = np_m.where(X_sym_tr[:, 1] > 0.5, rng.standard_normal(n_tr) - 0.5, 0.0)
        S_tr = rng.standard_normal((n_tr, 4))
        m_tr = 0.01 * np_m.tanh(X_sym_tr[:, 0]) + 0.03 * ne_tr + 0.04 * rng.standard_normal(n_tr)
        w_tr = np_m.exp(-1.8 + 0.08 * X_sym_tr[:, 0] + 0.06 * ne_tr + 0.2 * rng.standard_normal(n_tr))
        tr_rows = [
            {
                "entity_id": f"SIM_L_{i % 15:02d}",
                "month": f"{2008 + (i // 12):04d}-{(i % 12) + 1:02d}",
                "sell_month": f"{2008 + ((i + 1) // 12):04d}-{((i + 1) % 12) + 1:02d}",
            }
            for i in range(n_tr)
        ]

        # Test grid: 5 identical rows of X_sym_te, differing ONLY in ne_te = [-2, -1, 0, 1, 2]
        x_fixed = np_m.array([0.4, 1.0, -0.7], dtype=np_m.float64)
        X_sym_te = np_m.tile(x_fixed, (5, 1))
        ne_te = np_m.array([-2.0, -1.0, 0.0, 1.0, 2.0], dtype=np_m.float64)
        S_te = np_m.zeros((5, 4), dtype=np_m.float64)
        m_te = np_m.zeros(5, dtype=np_m.float64)
        w_te = np_m.full(5, 0.16, dtype=np_m.float64)

        for mk in ("spline_ridge", "hgb", "mlp"):
            res = fit_predict_nonlinear_option2a_fold(
                mk, "pw_lin_iso", X_sym_tr, X_sym_te, ne_tr, ne_te, S_tr, S_te,
                m_tr, w_tr, m_te, w_te, tr_rows=tr_rows, sp_name="cs", horizon_months=1, fixed_m_df=8.0, sk=sk,
            )
            self.assertEqual(res["status"], "ok", msg=f"{mk} failed: {res}")
            hs = res["hs"]
            d2_m = np_m.max(np_m.abs(np_m.diff(hs["pred_m"], 2)))
            d2_z = np_m.max(np_m.abs(np_m.diff(hs["pred_z_te"], 2)))
            self.assertLess(float(d2_m), 1e-10, msg=f"{mk} pred_m nonlinearly depends on ne: {hs['pred_m']}")
            self.assertLess(float(d2_z), 1e-10, msg=f"{mk} pred_z nonlinearly depends on ne: {hs['pred_z_te']}")
            if mk in ("hgb", "mlp"):
                self.assertIsNotNone(res["beta_ne_m"])
                self.assertIsNotNone(res["beta_ne_z"])
                sc_res = fit_predict_nonlinear_option2a_fold(
                    mk, "sc", X_sym_tr, X_sym_te, None, None, S_tr, S_te,
                    m_tr, w_tr, m_te, w_te, tr_rows=tr_rows, sp_name="cs", horizon_months=1, fixed_m_df=8.0, sk=sk,
                )
                cached_pw = fit_predict_nonlinear_option2a_fold(
                    mk, "pw_lin_iso", X_sym_tr, X_sym_te, ne_tr, ne_te, S_tr, S_te,
                    m_tr, w_tr, m_te, w_te, tr_rows=tr_rows, sp_name="cs", horizon_months=1, fixed_m_df=8.0,
                    precomputed_sym_nl=sc_res["sym_nl_cache"], sk=sk,
                )
                self.assertEqual(cached_pw["status"], "ok")
                np_m.testing.assert_array_equal(cached_pw["hs"]["het_joint_log10"], hs["het_joint_log10"])
                np_m.testing.assert_array_equal(cached_pw["hs"]["pred_m"], hs["pred_m"])
                np_m.testing.assert_array_equal(cached_pw["hs"]["pred_z_te"], hs["pred_z_te"])

    def test_suite10_end_to_end_simulated_and_lock_enforcement(self):
        """Exercises Suite 10 classifiers + lock enforcement blocking Q2_18/Q4_18/Q3_18/Q1_22/Q3_22/all on SIMULATED data."""
        from core.calibration_diagnostics import assert_no_private_identifiers
        from core.locks import LockViolationError
        from core.stage5_nonlinear_mitigation_diagnostics import (
            _fit_eval_is_tw_probe_split,
            _require_nonlinear_stack,
            run_stage5_nonlinear_mitigation_diagnostics,
        )

        sk = _require_nonlinear_stack()
        np_m = sk["np"]
        rng = np_m.random.default_rng(1003)
        folds = []
        for _ in range(3):
            y_tr = rng.integers(0, 2, size=120)
            y_te = rng.integers(0, 2, size=40)
            X_tr = rng.standard_normal((120, 3)) + 0.8 * y_tr[:, None]
            X_te = rng.standard_normal((40, 3)) + 0.8 * y_te[:, None]
            folds.append((X_tr, y_tr, X_te, y_te))
        probe = _fit_eval_is_tw_probe_split(folds, sk=sk)
        for clf in ("logreg", "hgb_cls", "mlp_cls"):
            self.assertEqual(probe[clf]["status"], "ok")
            self.assertGreater(probe[clf]["pooled_roc_auc"], 0.65)
            self.assertLessEqual(probe[clf]["pooled_roc_auc"], 1.0)
            self.assertTrue(math.isfinite(probe[clf]["pooled_bss"]))
        assert_no_private_identifiers(probe)

        with tempfile.TemporaryDirectory() as td:
            data_dir = Path(td) / "data"
            pipe_dir = Path(td) / "pipe"
            (data_dir / "processed" / "locks").mkdir(parents=True)
            pipe_dir.mkdir(parents=True)
            (data_dir / "processed" / "locks" / "opening_ledger.tsv").write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tstage4_closed_q1_2018_12_only\t250\t2019-2022 remains strictly CLOSED\n",
                encoding="utf-8",
            )
            for bad_q in ("Q2_18", "Q4_18", "Q3_18", "Q1_22", "Q3_22", "all"):
                with self.assertRaises(LockViolationError, msg=f"Should block {bad_q}"):
                    run_stage5_nonlinear_mitigation_diagnostics(
                        data_dir=data_dir,
                        pipeline_dir=pipe_dir,
                        score_quadrants_arg=bad_q,
                    )

    def test_suite10b3_handles_zero_neg_ey_regime_cleanly(self):
        """Verifies run_suite10b3_regime_extrapolation handles neg_ey=0 in 2004-2007 without KeyError, scoring __sc in fwd and both __sc + __pw_lin_iso in rev on SIMULATED data."""
        from core.stage5_nonlinear_mitigation_diagnostics import PANEL_A_MACRO_6, _eval_suite10b3_panel_view, _require_nonlinear_stack
        from stages.stage3_evaluate import _month_to_int

        sk = _require_nonlinear_stack()
        np_m = sk["np"]
        rng = np_m.random.default_rng(1004)

        def _ym_add(base_ym, offset):
            y, m = (int(x) for x in base_ym.split("-"))
            tot = y * 12 + (m - 1) + offset
            return f"{tot // 12:04d}-{(tot % 12) + 1:02d}"

        macros_all = PANEL_A_MACRO_6
        months_04_07 = [_ym_add("2004-01", k) for k in range(36)]
        months_10_18 = [_ym_add("2010-01", k) for k in range(36)]
        all_ms = months_04_07 + months_10_18
        macro_series = {"TW": {}, "US": {}}
        for eco_i, eco in enumerate(("TW", "US")):
            for j, mc in enumerate(macros_all):
                macro_series[eco][mc] = [
                    (_month_to_int(ym), float((eco_i + 1) * (j + 1) + 0.5 * rng.standard_normal() + (0.4 if ym >= "2010-01" else 0.0)))
                    for ym in all_ms
                ]

        em_rows = []
        for idx in range(16):
            is_tw = idx % 2 == 1
            em_rows.append({
                "entity_id": f"SIM_B3_{idx:02d}",
                "side": "train_company",
                "jurisdiction_exchange": ("TW" if is_tw else "US"),
                "home_economy_iso2": ("TW" if is_tw else "US"),
                "sampling_stratum_id": ("S02_rest|TW|active|2000_2009" if is_tw else "S00_very_complete"),
            })
        h1_rows = []
        for idx in range(16):
            is_tw = idx % 2 == 1
            eco = "TW" if is_tw else "US"
            sid = "S02_rest|TW|active|2000_2009" if is_tw else "S00_very_complete"
            eid = f"SIM_B3_{idx:02d}"
            for ym in all_ms:
                sm = _ym_add(ym, 1)
                row = {
                    "entity_id": eid,
                    "side": "train_company",
                    "train_cv_fold": str(idx % 5),
                    "sampling_stratum_id": sid,
                    "jurisdiction_exchange": eco,
                    "home_economy_iso2": eco,
                    "target_status": "observed_full_month",
                    "buy_month": ym,
                    "sell_month": sm,
                    "m_direction": f"{0.004 + 0.05 * rng.standard_normal():.6f}",
                    "w_gap": f"{max(0.02, 0.16 + 0.04 * rng.standard_normal()):.6f}",
                    "lag1_w_gap": f"{max(0.02, 0.16 + 0.03 * rng.standard_normal()):.6f}",
                    "real_2025_usd_mcap_fx": f"{1e9 if is_tw else 3e9:.1f}",
                    "book_to_market": f"{0.4 + 0.3 * abs(rng.standard_normal()):.6f}",
                    "trailing_12m_div_yield": f"{0.02 + 0.015 * abs(rng.standard_normal()):.6f}",
                }
                for mc in macros_all:
                    row[mc] = f"{dict(macro_series[eco][mc])[_month_to_int(ym)]:.6f}"
                if ym < "2008-01":
                    # Strictly non-negative in 2004-2007 so neg_ey_tr == 0!
                    if not is_tw or (hash((eid, ym)) % 5 != 0):
                        row["earnings_yield"] = f"{0.03 + 0.02 * abs(rng.standard_normal()):.6f}"
                    else:
                        row["earnings_yield"] = ""
                else:
                    # Include negative US earnings_yield in 2010-2018!
                    if (not is_tw) and (idx % 4 == 0):
                        row["earnings_yield"] = f"{-0.04 - 0.02 * abs(rng.standard_normal()):.6f}"
                    elif not is_tw or (hash((eid, ym)) % 5 != 0):
                        row["earnings_yield"] = f"{0.04 + 0.02 * abs(rng.standard_normal()):.6f}"
                    else:
                        row["earnings_yield"] = ""
                h1_rows.append(row)

        out = _eval_suite10b3_panel_view("Panel_A", "h1", h1_rows, em_rows, None, macro_series, {}, sk=sk)
        fwd = out["fwd_2004_2007_to_2010_2018"]
        rev = out["rev_2010_2018_to_2004_2007"]
        self.assertEqual(fwd["status"], "ok")
        self.assertEqual(fwd["n_neg_ey_tr"], 0)
        self.assertIn("insufficient_negative_ey", fwd["pw_lin_iso_statuses"])
        self.assertEqual(fwd["results"]["ridge_linear__macro_option_ma__robust_softsign__sc"]["status"], "ok")
        self.assertEqual(fwd["results"]["hgb__macro_option_ma__robust_softsign__sc"]["status"], "ok")
        self.assertEqual(rev["status"], "ok")
        self.assertGreaterEqual(rev["n_neg_ey_tr"], 3)
        self.assertEqual(rev["results"]["ridge_linear__macro_option_ma__robust_softsign__sc"]["status"], "ok")
        self.assertEqual(rev["results"]["ridge_linear__macro_option_ma__robust_softsign__pw_lin_iso"]["status"], "ok")
        self.assertEqual(rev["results"]["hgb__macro_option_ma__robust_softsign__pw_lin_iso"]["status"], "ok")


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])

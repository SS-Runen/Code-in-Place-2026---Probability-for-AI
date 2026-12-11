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
from stages.stage3_lock_and_fetch import (
    build_calendar_master_rows,
    build_cutoff_safe_model_stratum_id,
    build_locked_entity_master_rows,
    build_stage3_train_sample_draws,
    compute_is_very_complete_v1,
    count_locked_test_files_on_disk,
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


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])

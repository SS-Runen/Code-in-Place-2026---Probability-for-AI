"""SIMULATED unit tests verifying Stage 6 locked-test alignment, ledger-gated quadrant isolation, PAI (W1-W6) secondary diagnostics, W5_2004 extrapolation monitor, and frozen-2018 vs refit-2022 paired comparisons (zero real sealed data touched).

Written on 2026-12-20 implementing Stage 6 readiness verification. Every entity, price, macro observation, and ledger event in this file is SIMULATED inside `tempfile.TemporaryDirectory()`.
"""
import csv
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError
from core.paths import build_project_paths
from core.stage5_hazard_mitigation_diagnostics import (
    inspect_authorized_open_quadrants,
    parse_stage6_quadrants_arg,
)
import run_data_pipeline as cli
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS
from stages.stage6_locked_test import (
    _compute_crps_normal_and_student_t,
    _compute_distance_corr_bounded,
    _compute_pit_ks_and_ece,
    align_locked_test_entries,
    build_frozen_scale_covariate_matrices,
    compare_frozen_vs_refit_on_quadrant,
    compute_w5_2004_extrapolation_audit,
    evaluate_pretest_judgment_metrics,
    load_authorized_causal_context_rows,
    load_authorized_stage6_quadrant_rows,
    score_frozen_predictions_stage6,
)


def _write_tsv(path, cols, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cols), delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def _sim_entity_master():
    rows = []
    for i in range(10):
        jx = "TW" if i < 5 else "US"
        rows.append({
            "entity_id": f"SIM_TR_{i:02d}", "side": "train_company", "train_cv_fold": str(i % 5),
            "sampling_stratum_id": "S02_TW" if jx == "TW" else "S00_US",
            "jurisdiction_exchange": jx, "primary_symbol": f"TR{i}" if jx == "TW" else f"USTR{i}",
            "all_symbols": f"TR{i}" if jx == "TW" else f"USTR{i}", "sec_cik": "", "ipo_date": "2010-01-01", "delisting_date": "",
            "active_or_delisted": "active", "home_economy_iso2": jx,
        })
    for i in range(10):
        jx = "TW" if i < 5 else "US"
        rows.append({
            "entity_id": f"SIM_LT_{i:02d}", "side": "locked_test_company", "train_cv_fold": "",
            "sampling_stratum_id": "S02_TW" if jx == "TW" else "S00_US",
            "jurisdiction_exchange": jx, "primary_symbol": f"LT{i}" if jx == "TW" else f"USLT{i}",
            "all_symbols": f"LT{i}" if jx == "TW" else f"USLT{i}", "sec_cik": "", "ipo_date": "2010-01-01", "delisting_date": "",
            "active_or_delisted": "active", "home_economy_iso2": jx,
        })
    return rows


def _sim_calendar_rows():
    out = []
    for yr in (2018, 2019, 2022, 2023):
        for mo in range(1, 13):
            ym = f"{yr:04d}-{mo:02d}"
            out.append({
                "month": ym,
                "cutoff_2018_role": "in_cutoff_train_months" if ym <= "2018-12" else "future_post_cutoff_months",
                "cutoff_2022_role": "in_cutoff_train_months" if ym <= "2022-12" else "future_post_cutoff_months",
                "closed_until_precovid_selection": "yes" if ym >= "2019-01" else "no",
                "twse_price_limit_regime": "pct_10",
                "m1_reg_d_break_flag": "no",
            })
    return out


class TestStage6LockedTestInfrastructure(unittest.TestCase):
    """SIMULATED end-to-end checks for Stage 6 locked-test alignment, ledger guards, PAI diagnostics, and frozen-vs-refit comparison."""

    def test_ledger_strictly_separates_open_and_locked_test_quadrants(self):
        with tempfile.TemporaryDirectory() as td:
            ledger = Path(td) / "opening_ledger.tsv"
            ledger.write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tSIMULATED\n"
                "2026-12-17 09:00:00 +0800\tSIMULATED\tWINDOW_OPENED_Q1_22\tv1\tQ1_22 Q4_18 Q2_22\t255\tWINDOW_OPENED must NEVER unlock Q2/Q4\n",
                encoding="utf-8",
            )
            info = inspect_authorized_open_quadrants(ledger)
            self.assertEqual(info["authorized_open"], ["Q1_18", "Q1_22"])
            self.assertEqual(info["authorized_locked_test"], [])
            self.assertEqual(info["sealed_locked_test"], ["Q2_18", "Q4_18", "Q2_22", "Q4_22"])
            with self.assertRaises(LockViolationError):
                parse_stage6_quadrants_arg("authorized_locked_test", info)
            with self.assertRaises(LockViolationError):
                parse_stage6_quadrants_arg("all", info)

            with open(ledger, "a", encoding="utf-8") as fh:
                fh.write("2026-12-20 12:00:00 +0800\tSIMULATED\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18,Q4_22\t999\tSIMULATED\n")
            info2 = inspect_authorized_open_quadrants(ledger)
            self.assertEqual(info2["authorized_locked_test"], ["Q4_18", "Q4_22"])
            self.assertEqual(info2["sealed_locked_test"], ["Q2_18", "Q2_22"])
            self.assertEqual(parse_stage6_quadrants_arg("Q4_18,Q1_22", info2), ["Q4_18", "Q1_22"])
            with self.assertRaises(LockViolationError):
                parse_stage6_quadrants_arg("Q2_18", info2)

    def test_score_locked_test_cli_dry_run_and_sealed_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".git").mkdir()
            paths = build_project_paths(root)
            locks = paths["processed_dir"] / "locks"
            locks.mkdir(parents=True)
            (locks / "opening_ledger.tsv").write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tSIMULATED\n",
                encoding="utf-8",
            )
            import contextlib
            import io
            out_dry, out_ref = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out_dry):
                rc_dry = cli.main(["--segments", "score-locked-test", "--dry-run"], repo_root=root)
            self.assertEqual(rc_dry, 0)
            self.assertIn("requests_sent\t0", out_dry.getvalue())
            self.assertIn("authorized_locked_test\tnone", out_dry.getvalue())
            with contextlib.redirect_stdout(out_ref):
                rc_ref = cli.main(["--segments", "score-locked-test"], repo_root=root)
            self.assertEqual(rc_ref, 2)
            self.assertIn("refused\t", out_ref.getvalue())

    def test_align_locked_test_disjoint_and_rejects_train_contamination_simulated(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".git").mkdir()
            paths = build_project_paths(root)
            locks = paths["processed_dir"] / "locks"
            locks.mkdir(parents=True)
            em = _sim_entity_master()
            cal = _sim_calendar_rows()
            _write_tsv(locks / "entity_master_v1.tsv", list(em[0].keys()), em)
            _write_tsv(locks / "calendar_master_v1.tsv", list(cal[0].keys()), cal)
            ledger = locks / "opening_ledger.tsv"
            ledger.write_text(
                "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
                "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tSIMULATED\n",
                encoding="utf-8",
            )
            aligned_base = paths["processed_dir"] / "aligned_base"
            aligned_base.mkdir(parents=True)
            sentinel = aligned_base / "aligned_tier2_train.tsv"
            sentinel.write_text("SENTINEL_UNTOUCHED\n", encoding="utf-8")

            # Must refuse before LOCKED_TEST_OPENED_* row exists
            with self.assertRaises(LockViolationError):
                align_locked_test_entries(paths, {"overwrite": True}, ["--segments", "score-locked-test"])

            # Authorize Q4_18 and Q4_22 ONLY
            with open(ledger, "a", encoding="utf-8") as fh:
                fh.write("2026-12-20 12:00:00 +0800\tSIMULATED\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18,Q4_22\t999\tSIMULATED\n")

            # Write minimal SIMULATED raw files for 1 TW + 1 US locked_test_company
            sealed_tw = paths["raw_dir"] / "stage4_locked_test_prices" / "twse_fmsrfk"
            sealed_av = paths["raw_dir"] / "stage4_locked_test_prices" / "av_us"
            sealed_tw.mkdir(parents=True)
            sealed_av.mkdir(parents=True)
            (sealed_tw / "LT0_2022.json").write_text(json.dumps({
                "stat": "OK",
                "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交股數(B)", "成交金額(A)", "成交筆數", "週轉率(%)"],
                "data": [[111, m, "105.0", "95.0", "100.0", "100000", "10000000", "500", "1.0"] for m in range(1, 13)],
            }), encoding="utf-8")
            (sealed_tw / "LT0_2023.json").write_text(json.dumps({
                "stat": "OK",
                "fields": ["年度", "月份", "最高價", "最低價", "加權(A/B)平均價", "成交股數(B)", "成交金額(A)", "成交筆數", "週轉率(%)"],
                "data": [[112, m, "108.0", "96.0", "101.0", "110000", "11110000", "520", "1.1"] for m in range(1, 13)],
            }), encoding="utf-8")
            ts_av = {}
            for yr in (2022, 2023):
                for m in range(1, 13):
                    ts_av[f"{yr:04d}-{m:02d}-28"] = {
                        "1. open": "50.0", "2. high": "54.0", "3. low": "48.0", "4. close": "51.0",
                        "5. adjusted close": "51.0", "6. volume": "500000", "7. dividend amount": "0.0",
                    }
            (sealed_av / "USLT5_monthly_adj.json").write_text(json.dumps({"Monthly Adjusted Time Series": ts_av}), encoding="utf-8")
            (sealed_av / "USLT5_splits.json").write_text(json.dumps({"data": []}), encoding="utf-8")
            det_tauu = paths["raw_dir"] / "stage4_locked_test_prices" / "twse_twtauu_detail"
            det_49u = paths["raw_dir"] / "stage4_locked_test_prices" / "twse_twt49u_detail"
            det_tauu.mkdir(parents=True)
            det_49u.mkdir(parents=True)
            (det_tauu / "LT0_20230101.json").write_text(json.dumps({"stat": "OK", "data": []}), encoding="utf-8")
            (det_49u / "LT0_20230102.json").write_text(json.dumps({"stat": "OK", "data": []}), encoding="utf-8")
            (paths["raw_dir"] / "stage2_measures").mkdir(parents=True, exist_ok=True)
            from unittest import mock
            sim_defl = {
                "bis_cpi_by_iso2": {}, "bis_cpi_base_2025": {},
                "imf_cpi_monthly": {}, "imf_cpi_base_2025": {},
                "imf_cpi_monthly_causal": {}, "imf_cpi_base_2025_causal": {},
                "fixed_2025_fx": {}, "fixed_2025_ppp": {},
                "bis_fx_by_iso2": {}, "us_cpi_base_2025": {},
                "parser_schema_audit": {"macro_schema_mismatch_count": 0, "macro_schema_mismatches": []},
            }
            with mock.patch("stages.stage6_locked_test.build_stage2_macro_monthly_panel", return_value=([], {}, sim_defl)):
                stats = align_locked_test_entries(paths, {"overwrite": True}, ["--segments", "score-locked-test"])
            self.assertEqual(stats["locked_test_companies_aligned"], 2)
            self.assertEqual(stats["train_company_overlap_count"], 0)
            self.assertTrue(stats["tw_detail_dirs_present"]["twse_twtauu_detail_locked"])
            self.assertTrue(stats["tw_detail_dirs_present"]["twse_twt49u_detail_locked"])
            self.assertEqual(stats["tw_detail_dirs_present"]["twse_twtauu_detail_locked_file_count"], 1)
            self.assertEqual(stats["tw_detail_dirs_present"]["twse_twt49u_detail_locked_file_count"], 1)
            manifest_tsv = paths["processed_dir"] / "aligned_locked_test" / "align_locked_test_input_manifest.tsv"
            manifest_txt = manifest_tsv.read_text(encoding="utf-8")
            self.assertIn("twse_twtauu_detail/LT0_20230101.json", manifest_txt)
            self.assertIn("twse_twt49u_detail/LT0_20230102.json", manifest_txt)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "SENTINEL_UNTOUCHED\n")

            lt_t2 = paths["processed_dir"] / "aligned_locked_test" / "aligned_tier2_locked_test.tsv"
            self.assertTrue(lt_t2.is_file())
            # Verify loader reads Q4_22 strictly as locked_test_company and refuses sealed Q2_22
            q4_rows, _ = load_authorized_stage6_quadrant_rows(paths, "Q4_22", "h1", tw_test_subset="tw_test_a")
            self.assertTrue(len(q4_rows) > 0)
            self.assertTrue(all(r["side"] == "locked_test_company" for r in q4_rows))
            with self.assertRaises(LockViolationError):
                load_authorized_stage6_quadrant_rows(paths, "Q2_22", "h1")
            # Q4_22 pulls strictly <= 2022-12 (and sell_month <= 2022-12) warmup rows from authorized Q4_18, zero duplicates
            ctx_rows, used_q = load_authorized_causal_context_rows(paths, "Q4_22", "h1")
            self.assertEqual(used_q, ["Q4_18"])
            self.assertGreater(len(ctx_rows), 0)
            ctx_keys = [(r["entity_id"], r["buy_month"]) for r in ctx_rows]
            self.assertEqual(len(ctx_keys), len(set(ctx_keys)))
            self.assertTrue(all(r["buy_month"] <= "2022-12" and r["sell_month"] <= "2022-12" for r in ctx_rows))
            # Q4_18 has Q2_18 sealed -> zero warmup rows
            ctx_18, used_18 = load_authorized_causal_context_rows(paths, "Q4_18", "h1")
            self.assertEqual(ctx_18, [])
            self.assertEqual(used_18, [])

            # Plant a train_company file inside sealed dir -> MUST fail closed
            (sealed_tw / "TR0_2023.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(LockViolationError):
                align_locked_test_entries(paths, {"overwrite": True, "overwrite_mode": "direct"}, ["--segments", "score-locked-test"])

    def test_pai_secondary_diagnostics_and_frozen_vs_refit_simulated(self):
        np, sp_stats, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261220)
        em = _sim_entity_master()
        lt_cos = [r for r in em if r["side"] == "locked_test_company"]
        tr_rows, ev_rows = [], []
        for c in lt_cos:
            eco = c["jurisdiction_exchange"]
            for m in range(1, 13):
                lw = max(0.05, 0.16 + 0.04 * math.sin(m))
                vol = 0.03 + 0.25 * lw
                mv = float(rng.normal(0.0, vol))
                # Inject mild residual coupling |r_m| <-> r_z so independence audit detects it
                wv = max(0.03, float(math.exp(-1.8 + 0.4 * abs(mv) / max(vol, 1e-4))))
                ev_rows.append({
                    "entity_id": c["entity_id"], "side": "locked_test_company", "jurisdiction_exchange": eco,
                    "buy_month": f"2023-{m:02d}", "month": f"2023-{m:02d}", "m_direction": f"{mv:.6f}", "w_gap": f"{wv:.6f}",
                    "lag1_w_gap": f"{lw:.6f}", "real_2025_usd_mcap_fx": f"{1e9 * (1.5 if eco == 'US' else 0.7):.2f}",
                })
        for i in range(60):
            lw = max(0.05, float(0.16 + rng.normal(0.0, 0.03)))
            tr_rows.append({
                "lag1_w_gap": f"{lw:.6f}", "real_2025_usd_mcap_fx": f"{1e9 * math.exp(float(rng.normal(0.0, 0.4))):.2f}",
            })
        Sd_cal, Sd_te, Sm_cal, Sm_te = build_frozen_scale_covariate_matrices(tr_rows, ev_rows, np, sp_stats)
        cal_m = rng.normal(0.005, 0.06, size=60)
        cal_rm = rng.normal(0.0, 0.06, size=60)
        cal_rz = rng.normal(0.0, 0.30, size=60)
        cal_pos = np.ones(60, dtype=bool)
        cal_w = np.full(60, 0.18, dtype=np.float64)
        pm_f = np.zeros(len(ev_rows))
        pz_f = np.full(len(ev_rows), -1.8)
        pm_r = np.full(len(ev_rows), 0.002)
        pz_r = np.full(len(ev_rows), -1.65)
        X_ext = np.array([[4.2] if i % 4 == 0 else [0.5] for i in range(len(ev_rows))], dtype=np.float64)
        ext = compute_w5_2004_extrapolation_audit(X_ext, np.ones_like(X_ext, dtype=bool), ["home_10y_yield"], {"home_10y_yield"}, np)
        self.assertAlmostEqual(ext["home_10y_yield"]["max_abs_z"], 4.2, places=6)
        self.assertAlmostEqual(ext["home_10y_yield"]["frac_abs_z_gt_3"], 0.25, places=6)

        res_f = score_frozen_predictions_stage6(
            entry_id="SIM::frozen", model_id="sim", topology="sim_ridge", complexity_rank=2, n_params=10, df_eff=7.5,
            feature_names=("home_10y_yield",), train_cutoff_month="2018-12", eval_quadrant="Q4_22", view_key="h1",
            eval_rows=ev_rows, entity_master_rows=em, pred_m=pm_f, pred_z=pz_f,
            cal_r_m=cal_rm, cal_r_z_pos=cal_rz, cal_pos_mask=cal_pos, cal_w_tr=cal_w, cal_m_tr=cal_m, fixed_m_df=5.0,
            S_d4c_cal=Sd_cal, S_d4c_te=Sd_te, S_mcap_cal=Sm_cal, S_mcap_te=Sm_te,
            X_metrics_te=X_ext, obs_mask_te=np.ones_like(X_ext, dtype=bool), macro_cols_set={"home_10y_yield"},
            is_refit_variant=False, include_pai_diagnostics=True,
        )
        res_r = score_frozen_predictions_stage6(
            entry_id="SIM::refit", model_id="sim", topology="sim_ridge", complexity_rank=2, n_params=10, df_eff=7.5,
            feature_names=("home_10y_yield",), train_cutoff_month="2022-12", eval_quadrant="Q4_22", view_key="h1",
            eval_rows=ev_rows, entity_master_rows=em, pred_m=pm_r, pred_z=pz_r,
            cal_r_m=cal_rm, cal_r_z_pos=cal_rz, cal_pos_mask=cal_pos, cal_w_tr=cal_w, cal_m_tr=cal_m, fixed_m_df=5.0,
            S_d4c_cal=Sd_cal, S_d4c_te=Sd_te, S_mcap_cal=Sm_cal, S_mcap_te=Sm_te,
            is_refit_variant=True, include_pai_diagnostics=True,
        )
        # Exact constant training-target null baseline verification (non-zero null_mu_z = ln(0.18) ~= -1.7148)
        from stages.stage3_evaluate import _estimate_fold_student_t_df
        null_mu_m = float(np.mean(cal_m))
        null_mu_z = float(np.mean(np.log(cal_w[cal_pos])))
        null_r_m = cal_m - null_mu_m
        null_r_z = np.log(cal_w[cal_pos]) - null_mu_z
        res_null_exact = score_frozen_predictions_stage6(
            entry_id="SIM::null_const", model_id="sim", topology="null", complexity_rank=0, n_params=2, df_eff=2.0,
            feature_names=(), train_cutoff_month="2018-12", eval_quadrant="Q4_22", view_key="h1",
            eval_rows=ev_rows, entity_master_rows=em,
            pred_m=np.full(len(ev_rows), null_mu_m), pred_z=np.full(len(ev_rows), null_mu_z),
            cal_r_m=null_r_m, cal_r_z_pos=null_r_z, cal_pos_mask=cal_pos, cal_w_tr=cal_w, cal_m_tr=cal_m,
            fixed_m_df=float(_estimate_fold_student_t_df(null_r_m)),
            S_d4c_cal=Sd_cal, S_d4c_te=Sd_te, S_mcap_cal=Sm_cal, S_mcap_te=Sm_te,
            include_pai_diagnostics=False,
        )
        self.assertAlmostEqual(null_mu_z, math.log(0.18), places=6)
        self.assertAlmostEqual(
            res_f["scale_heads"]["homo_no_lag"]["null_ref_ipw_score_option3a"],
            res_null_exact["scale_heads"]["homo_no_lag"]["ipw_score_option3a"],
            places=9,
        )
        self.assertAlmostEqual(
            res_f["scale_heads"]["het_mcap_only_no_lag"]["null_ref_ipw_score_option3a"],
            res_null_exact["scale_heads"]["het_mcap_only_no_lag"]["ipw_score_option3a"],
            places=9,
        )
        # Guard against accidentally applying a train-side pool override larger than locked_test raw pool
        with self.assertRaises(ValueError):
            score_frozen_predictions_stage6(
                entry_id="SIM::bad_ov", model_id="sim", topology="sim_ridge", complexity_rank=2, n_params=10, df_eff=7.5,
                feature_names=("home_10y_yield",), train_cutoff_month="2018-12", eval_quadrant="Q4_22", view_key="h1",
                eval_rows=ev_rows, entity_master_rows=em, pred_m=pm_f, pred_z=pz_f,
                cal_r_m=cal_rm, cal_r_z_pos=cal_rz, cal_pos_mask=cal_pos, cal_w_tr=cal_w, cal_m_tr=cal_m, fixed_m_df=5.0,
                S_d4c_cal=Sd_cal, S_d4c_te=Sd_te, feasible_pool_overrides={"S02_TW": {"n_side_pool": 999}},
                include_pai_diagnostics=False,
            )
        # Also verify missing cal_m_tr fails closed
        with self.assertRaises(ValueError):
            score_frozen_predictions_stage6(
                entry_id="SIM::no_cal_m", model_id="sim", topology="sim_ridge", complexity_rank=2, n_params=10, df_eff=7.5,
                feature_names=("home_10y_yield",), train_cutoff_month="2018-12", eval_quadrant="Q4_22", view_key="h1",
                eval_rows=ev_rows, entity_master_rows=em, pred_m=pm_f, pred_z=pz_f,
                cal_r_m=cal_rm, cal_r_z_pos=cal_rz, cal_pos_mask=cal_pos, cal_w_tr=cal_w, fixed_m_df=5.0,
                S_d4c_cal=Sd_cal, S_d4c_te=Sd_te, include_pai_diagnostics=False,
            )
        self.assertEqual(res_f["frame_power_label"], "not established for the frame")
        self.assertIn("het_mcap_only_no_lag", res_f["scale_heads"])
        for sh_name in ("het_locked_d4c_uses_lag1_w_in_scale_only", "homo_no_lag"):
            sh = res_f["scale_heads"][sh_name]
            self.assertIn("intercept_only_null_ipw_score_option3a", sh)
            self.assertIn("delta_vs_intercept_only_null", sh)
            self.assertIn("month_series", sh)
            self.assertIn("months", sh["month_series"])
            self.assertIn("n_companies", sh["month_series"])
        pai = res_f["pai_secondary_diagnostics"]
        self.assertGreater(pai["w1_conditional_independence"]["abs_r_m_vs_r_z"]["pearson_r"], 0.25)
        self.assertEqual(pai["w2_w6_full_distribution_calibration"]["pit_m"]["ece_10_definition"], "bin_weighted_ecdf_gap_at_upper_decile_edges")
        self.assertEqual(pai["w2_w6_full_distribution_calibration"]["pit_w_pos"]["ece_10_definition"], "bin_weighted_ecdf_gap_at_upper_decile_edges")
        self.assertIsNotNone(pai["w2_w6_full_distribution_calibration"]["crps"]["crps_m_mean"])
        self.assertIsNotNone(pai["w2_w6_full_distribution_calibration"]["crps"]["crps_z_mean"])
        self.assertIsNotNone(pai["w6_subgroup_fairness_and_leakage"]["abs_m95_tw_minus_us"])
        self.assertIsNotNone(pai["w6_subgroup_fairness_and_leakage"]["abs_w95_tw_minus_us"])
        self.assertIn("abstain_20pct", pai["w6_selective_abstention_curve"])
        self.assertAlmostEqual(pai["w3_w5_parsimony_and_gap"]["df_eff"], 7.5, places=6)

        comp = compare_frozen_vs_refit_on_quadrant(res_f, res_r)
        self.assertEqual(comp["entity_universe_sha256"], res_f["entity_universe_sha256"])
        self.assertIn("delta_ipw", comp["refit_minus_frozen"])

        pj = evaluate_pretest_judgment_metrics([True, True, False, False, True, False], [True, False, False, False, True, True], y_prob=[0.8, 0.4, 0.2, 0.1, 0.9, 0.6])
        self.assertEqual(pj["confusion_matrix"], {"tp": 2, "fp": 1, "fn": 1, "tn": 2})
        self.assertAlmostEqual(pj["mcc"], 1.0 / 3.0, places=6)
        self.assertIsNotNone(pj["brier_score"])

    def test_dcor_scale_invariance_ece_label_and_crps_128_accuracy(self):
        np, sp_stats, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261224)
        x = rng.normal(0.0, 1.0, size=120)
        y = 0.7 * x + rng.normal(0.0, 0.5, size=120)
        d1 = _compute_distance_corr_bounded(x, y, np=np)
        d2 = _compute_distance_corr_bounded(100.0 * x, 100.0 * y, np=np)
        self.assertAlmostEqual(d1, d2, places=12)
        self.assertAlmostEqual(_compute_distance_corr_bounded(x, 3.0 * x + 5.0, np=np), 1.0, places=10)
        pit = _compute_pit_ks_and_ece(rng.uniform(0.0, 1.0, size=200), np)
        self.assertEqual(pit["ece_10_definition"], "bin_weighted_ecdf_gap_at_upper_decile_edges")

        ym = rng.normal(0.0, 0.15, size=80)
        mm = np.zeros(80, dtype=np.float64)
        sm = np.full(80, 0.10, dtype=np.float64)
        empty = np.zeros(0, dtype=np.float64)
        for df in (2.5, 4.0, 10.0, 30.0):
            c128 = _compute_crps_normal_and_student_t(ym, mm, sm, df, empty, empty, empty, np=np, sp_stats=sp_stats)["crps_m_mean"]
            u_ref = (np.arange(2048, dtype=np.float64) + 0.5) / 2048.0
            q_ref = np.sort(sp_stats.t.ppf(u_ref, df=df))
            idx_w = 2.0 * np.arange(1, 2049, dtype=np.float64) - 2049.0
            half_pair = float(np.sum(idx_w * q_ref)) / float(2048 * 2048)
            std_err = np.abs(ym - mm) / sm
            term1 = np.mean(np.abs(q_ref[None, :] - std_err[:, None]), axis=1)
            c_ref = float(np.mean(sm * (term1 - half_pair)))
            self.assertLess(abs(c128 - c_ref), 1e-4, msg=f"CRPS 128-pt error too large at df={df}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

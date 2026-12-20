"""Model-specific unit tests on SIMULATED fixtures verifying the isolated W6 Cell 46 Abnormal-Value Gated Neural Network workspace (`Data analysis/cell46_abnormal_gated_nn/cell46_abnormal_gated_nn.py`), including exact Option 2A MLE gradients, Joint TW+US vs. US-Adapted apples-to-apples scoring, normality/C1/objective variant suite, and strict lock enforcement.

Written on 2026-12-19 (Gemini 4 Neon in Google Antigravity). All test arrays, company identifiers, and target distributions in this file are SIMULATED.
"""
import csv
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent
PIPELINE_DIR = MODEL_DIR.parents[1] / "Data pipeline"
for _p in (str(MODEL_DIR), str(PIPELINE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from cell46_abnormal_gated_nn import (
    DEFAULT_ABNORMAL_PROP_GRID,
    DEFAULT_JOINT_TW_US_FEATURES,
    DEFAULT_US_ADAPTED_FEATURES,
    DEFAULT_VIEWS,
    PRIMARY_SCALE_HEAD,
    audit_candidate_is_tw_leakage,
    compute_abnormal_gate_mask,
    compute_model_grading_cost_rank,
    detect_feature_governance_and_collinearity_notes,
    evaluate_candidate_across_horizons,
    evaluate_frozen_cell46_model_on_authorized_quadrant,
    fit_frozen_cell46_model,
    prepare_locked_fold_feature_matrices,
    run_comparable_variant_suite,
    run_self_test as run_nn_self_test,
    validate_candidate_feature_list,
)
from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError
from core.scoring import select_winner_cheapest_within_50pct_bound
from core.stage5_mitigation_selection_and_window_diagnostics import _prepare_fixed_and_causal_window_stats
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS
from stages.stage3_evaluate import _month_to_int


class TestCell46AbnormalGatedNNWorkspace(unittest.TestCase):
    """Verifies SIMULATED mathematical, statistical, governance, dual-CV, and apples-to-apples variant invariants."""

    def test_builtin_simulated_self_test_and_mle_gradients(self):
        nn_res = run_nn_self_test()
        self.assertEqual(nn_res["status"], "SIMULATED_SELF_TEST_PASSED")
        self.assertLess(nn_res["grad_max_rel_err"]["cell46_tanh_128"], 1e-6)
        self.assertLess(nn_res["grad_max_rel_err"]["gated_linear"], 1e-6)
        self.assertLess(nn_res["grad_max_rel_err"]["cell46_legacy_3layer"], 1e-6)
        self.assertLess(nn_res["grad_max_rel_err_option2a_mle"]["cell46_tanh_128"], 1e-6)
        self.assertLess(nn_res["grad_max_rel_err_option2a_mle"]["gated_linear"], 1e-6)
        self.assertLess(nn_res["grad_max_rel_err_option2a_mle"]["cell46_legacy_3layer"], 1e-6)
        self.assertEqual(nn_res["cell46_tanh_128_n_params_d4"], 4 + 4 * 128 + 128 + 128 * 2 + 2)
        self.assertEqual(nn_res["cell46_tanh_128_mle_n_params_d4"], 4 + 4 * 128 + 128 + 128 * 2 + 2 + 2)
        self.assertEqual(nn_res["gated_linear_n_params_d4"], 4 + 4 * 2 + 2)

    def test_student_feature_sets_validation_and_audit_notes(self):
        j_cols = validate_candidate_feature_list(DEFAULT_JOINT_TW_US_FEATURES, pooled_cross_market=True)
        u_cols = validate_candidate_feature_list(DEFAULT_US_ADAPTED_FEATURES, pooled_cross_market=False)
        self.assertEqual(len(j_cols), 8)
        self.assertEqual(len(u_cols), 14)
        # Pooled mode must refuse US-only columns
        with self.assertRaises(LockViolationError):
            validate_candidate_feature_list(DEFAULT_US_ADAPTED_FEATURES, pooled_cross_market=True)
        j_notes = {n["code"] for n in detect_feature_governance_and_collinearity_notes(j_cols, pooled_cross_market=True)}
        u_notes = {n["code"] for n in detect_feature_governance_and_collinearity_notes(u_cols, pooled_cross_market=False)}
        self.assertIn("NEGATIVE_CONTROL_C1_INCLUDED", j_notes)
        self.assertIn("SUITE10C_ANNUAL_IMF_FINGERPRINT_RISK", j_notes)
        self.assertIn("ACCOUNTING_IDENTITY_COLLINEARITY", u_notes)
        self.assertEqual(DEFAULT_VIEWS, ("tier1", "h1"))
        self.assertIn(0.20, DEFAULT_ABNORMAL_PROP_GRID)
        self.assertEqual(PRIMARY_SCALE_HEAD, "het_locked_d4c_uses_lag1_w_in_scale_only")

    def test_g119_model_grading_lexicographic_complexity_then_features_excluding_collection_cost(self):
        # Verify lexicographic (model_complexity -> feature_count) order with collection cost excluded
        c_ridge_14 = compute_model_grading_cost_rank("plain_ridge", 14)
        c_gated_8 = compute_model_grading_cost_rank("gated_linear", 8)
        c_nn_8 = compute_model_grading_cost_rank("cell46_tanh_128", 8)
        c_nn_14 = compute_model_grading_cost_rank("cell46_tanh_128", 14)
        self.assertFalse(c_ridge_14["collection_cost_included"])
        self.assertLess(tuple(c_ridge_14["lexicographic_key"]), tuple(c_gated_8["lexicographic_key"]))
        self.assertLess(tuple(c_gated_8["lexicographic_key"]), tuple(c_nn_8["lexicographic_key"]))
        self.assertLess(tuple(c_nn_8["lexicographic_key"]), tuple(c_nn_14["lexicographic_key"]))

        # SIMULATED tied models within 50% SE: lower model complexity wins over fewer features; equal complexity breaks ties by fewer features
        dp = {f"SIM_C{i}": 0.5 for i in range(6)}
        base = {f"SIM_C{i}": -0.50 + 0.05 * (i % 3) for i in range(6)}
        tiny_win = {k: v + (0.0050 if int(k[-1]) % 2 == 0 else -0.0049) for k, v in base.items()}
        w1 = select_winner_cheapest_within_50pct_bound(
            [
                {"model_id": "plain_ridge_14f", "cost_rank": c_ridge_14["cost_rank"], "n_families": c_ridge_14["n_families_slot"], "company_means": base},
                {"model_id": "gated_linear_8f", "cost_rank": c_gated_8["cost_rank"], "n_families": c_gated_8["n_families_slot"], "company_means": tiny_win},
            ],
            dp,
        )
        self.assertTrue(all(r["inside_50pct_tie_band"] for r in w1["ladder_table"]))
        self.assertEqual(w1["winner_model_id"], "plain_ridge_14f")

        w2 = select_winner_cheapest_within_50pct_bound(
            [
                {"model_id": "cell46_nn_8f", "cost_rank": c_nn_8["cost_rank"], "n_families": c_nn_8["n_families_slot"], "company_means": base},
                {"model_id": "cell46_nn_14f", "cost_rank": c_nn_14["cost_rank"], "n_families": c_nn_14["n_families_slot"], "company_means": tiny_win},
            ],
            dp,
        )
        self.assertTrue(all(r["inside_50pct_tie_band"] for r in w2["ladder_table"]))
        self.assertEqual(w2["winner_model_id"], "cell46_nn_8f")

    def test_abnormal_gate_only_boosts_abnormal_observed_metrics_when_proportion_met(self):
        np, sp_stats, _, _ = _require_scientific_stack()
        X = np.array([
            [3.0, 0.1, -0.2, 0.0],
            [3.0, 0.2, -3.5, 0.1],
            [3.0, 0.2, 0.1, 0.0],
        ], dtype=np.float64)
        M = np.array([
            [True, True, True, True],
            [True, True, True, True],
            [True, True, True, False],
        ], dtype=bool)
        g = compute_abnormal_gate_mask(X, M, tau_p=0.05, tau_frac=0.40, tail_mode="gaussian", np=np, sp_stats=sp_stats)
        self.assertFalse(bool(g["row_triggered"][0]))
        self.assertTrue(bool(g["row_triggered"][1]))
        self.assertFalse(bool(g["row_triggered"][2]))
        self.assertEqual(g["active_boost_mask"][1].tolist(), [1.0, 0.0, 1.0, 0.0])
        self.assertAlmostEqual(float(g["abnormal_proportion"][2]), 1.0 / 3.0, places=9)

    def test_empirical_rank_tail_mode_handles_heavy_tails_simulated(self):
        np, sp_stats, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(777)
        X_tr = rng.standard_t(df=2.5, size=(300, 3))
        M_tr = np.ones_like(X_tr, dtype=bool)
        sorted_cols = [np.sort(X_tr[:, j]) for j in range(3)]
        g = compute_abnormal_gate_mask(
            X_tr, M_tr, tau_p=0.10, tau_frac=0.34, tail_mode="empirical_rank",
            train_sorted_cols=sorted_cols, np=np, sp_stats=sp_stats,
        )
        for rate in np.mean(g["is_abnormal"], axis=0):
            self.assertGreater(float(rate), 0.07)
            self.assertLess(float(rate), 0.13)

    def test_locked_fold_preprocessing_h1_h2_h3_and_pre_softsign_tail_simulated(self):
        np, sp_stats, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261219)
        months = [f"{y:04d}-{m:02d}" for y in range(2004, 2019) for m in range(1, 13)]
        macro_series = {
            "TW": {"imf_gov_debt_gdp": [(_month_to_int(ym), 35.0 + 1.5 * math.sin(i / 10.0)) for i, ym in enumerate(months)]},
            "US": {"imf_gov_debt_gdp": [(_month_to_int(ym), 90.0 + 10.0 * math.sin(i / 10.0)) for i, ym in enumerate(months)]},
        }
        win_prep = _prepare_fixed_and_causal_window_stats(macro_series, ("imf_gov_debt_gdp",), cutoff_month="2018-12")
        global_series = {
            "epu_global_index": [(_month_to_int(ym), 110.0 + 30.0 * math.cos(i / 6.0) + (120.0 if i % 40 == 0 else 0.0)) for i, ym in enumerate(months)],
        }

        def _make_rows(n_rows, offset):
            rows = []
            for i in range(n_rows):
                is_tw = i < (n_rows // 2)
                ym = months[(i + offset) % len(months)]
                eco = "TW" if is_tw else "US"
                debt_val = (35.0 if is_tw else 90.0) + (1.5 if is_tw else 10.0) * math.sin(((i + offset) % len(months)) / 10.0)
                epu_val = 110.0 + 30.0 * math.cos(((i + offset) % len(months)) / 6.0)
                bm_val = 950.0 if i == 3 else float(rng.normal(0.8, 0.3))
                ey_raw = float(rng.normal(0.03, 0.08))
                rows.append({
                    "jurisdiction_exchange": eco,
                    "home_economy_iso2": eco,
                    "buy_month": ym,
                    "imf_gov_debt_gdp": f"{debt_val:.6f}",
                    "epu_global_index": f"{epu_val:.6f}",
                    "book_to_market": "" if ((not is_tw) and (i % 2 == 0)) else f"{bm_val:.6f}",
                    "earnings_yield": "" if (is_tw and ey_raw <= 0.0) else f"{ey_raw:.6f}",
                })
            return rows

        tr_rows, te_rows = _make_rows(120, 0), _make_rows(60, 17)
        pre = prepare_locked_fold_feature_matrices(
            ["imf_gov_debt_gdp", "epu_global_index", "book_to_market", "earnings_yield"],
            tr_rows, te_rows, win_prep=win_prep, global_series_by_col=global_series,
            cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats,
        )
        debt_idx = pre["metric_names"].index("imf_gov_debt_gdp")
        is_tw_tr = np.array([1.0 if r["jurisdiction_exchange"] == "TW" else 0.0 for r in tr_rows])
        self.assertLess(abs(float(np.corrcoef(pre["X_metrics_tr"][:, debt_idx], is_tw_tr)[0, 1])), 0.15)
        self.assertIn("earnings_yield__h2_ep", pre["metric_names"])
        self.assertIn("earnings_yield__h2_np", pre["flag_names"])
        self.assertIsNotNone(pre["ne_skip_tr"])
        bm_idx = pre["metric_names"].index("book_to_market")
        self.assertLess(float(np.max(np.abs(pre["X_metrics_tr"][:, bm_idx]))), 6.0)
        self.assertGreater(float(np.max(np.abs(pre["X_tail_z_tr"][:, bm_idx]))), 50.0)
        self.assertIn("miss_book_to_market", pre["skipped_leaky_missing_flags"])

    def test_suite10c_is_tw_audit_detects_planted_leakage_vs_clean_simulated(self):
        np, _, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261219)
        n = 200
        is_tw = np.array([1 if i < 100 else 0 for i in range(n)], dtype=np.int64)
        cs_folds = [(np.where((np.arange(n) % 5) != k)[0], np.where((np.arange(n) % 5) == k)[0]) for k in range(5)]
        X_clean = rng.normal(0.0, 1.0, size=(n, 3))
        pred_leaky = np.column_stack([0.05 * is_tw + rng.normal(0.0, 0.01, size=n), -1.8 + rng.normal(0.0, 0.2, size=n)])
        audit = audit_candidate_is_tw_leakage(X_clean, pred_leaky, is_tw, cs_folds, seed=20261219)
        self.assertLess(audit["preprocessed_inputs"]["logreg"]["roc_auc"], 0.65)
        self.assertGreater(audit["nn_predictions_m_z"]["logreg"]["roc_auc"], 0.90)

    def test_end_to_end_comparable_variant_suite_joint_and_us_adapted_simulated(self):
        np, _, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261219)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "Final Project" / "AI-designed Investment Models"
            pipe = proj / "Data pipeline"
            proc = proj / "Data Downloads" / "Pipeline data" / "processed"
            locks = proc / "locks"
            aligned = proc / "aligned_base"
            for d in (pipe, locks, aligned):
                d.mkdir(parents=True, exist_ok=True)
            (root / ".git").mkdir()

            with open(locks / "opening_ledger.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, delimiter="\t")
                w.writerow(["timestamp", "actor", "event_type", "artifact_version", "cutoff_or_scope", "authorized_by_log_entry", "notes"])
                w.writerow(["2026-12-19 00:00:00 +0800", "AI", "STAGE4_CLOSED_ENTER_STAGE5", "v1", "Q1_18", "250", "SIMULATED"])

            (pipe / "gate1_parameters_v4.json").write_text(
                json.dumps({"frozen": True, "decisions": {"G1-03_frame_definition": {}}}),
                encoding="utf-8",
            )

            em_cols = ["entity_id", "side", "train_cv_fold", "sampling_stratum_id", "jurisdiction_exchange"]
            em_rows = []
            for idx in range(20):
                eco = "TW" if idx < 10 else "US"
                sid = "S02_SIM_TW" if eco == "TW" else "S00_SIM_US"
                em_rows.append({
                    "entity_id": f"SIM_ENT_{idx:03d}",
                    "side": "train_company",
                    "train_cv_fold": str(idx % 5),
                    "sampling_stratum_id": sid,
                    "jurisdiction_exchange": eco,
                })
            with open(locks / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=em_cols, delimiter="\t")
                w.writeheader()
                w.writerows(em_rows)

            months = [f"{y:04d}-{m:02d}" for y in (2015, 2016, 2017) for m in range(1, 13)]
            macro_rows = []
            for eco in ("TW", "US"):
                for mi, ym in enumerate(months):
                    row = {c: "" for c in MACRO_PANEL_COLUMNS}
                    row["economy_iso2"] = eco
                    row["economy_iso3"] = "TWN" if eco == "TW" else "USA"
                    row["currency"] = "TWD" if eco == "TW" else "USD"
                    row["month"] = ym
                    row["imf_real_gdp_growth"] = f"{(3.0 if eco == 'TW' else 2.2) + 0.5 * math.sin(mi / 6.0):.4f}"
                    row["home_m2_12m_pct"] = f"{(5.0 if eco == 'TW' else 6.0) + 1.2 * math.cos(mi / 5.0):.4f}"
                    row["home_cb_balance_sheet_12m_pct"] = f"{4.0 + 3.0 * math.sin(mi / 4.0):.4f}"
                    row["imf_gov_revenue_gdp"] = f"{(15.0 if eco == 'TW' else 31.0) + 0.4 * math.cos(mi / 6.0):.4f}"
                    row["imf_gov_balance_gdp"] = f"{(-1.5 if eco == 'TW' else -4.0) + 0.6 * math.sin(mi / 5.0):.4f}"
                    row["imf_gov_debt_gdp"] = f"{(35.0 if eco == 'TW' else 95.0) + 0.5 * math.sin(mi / 5.0):.4f}"
                    row["imf_current_account_gdp"] = f"{(10.0 if eco == 'TW' else -2.5) + 0.8 * math.cos(mi / 6.0):.4f}"
                    if eco == "US":
                        row["us_rdpi_12m_pct"] = f"{2.8 + 0.9 * math.sin(mi / 4.0):.4f}"
                    macro_rows.append(row)
            with open(aligned / "macro_monthly_panel.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(MACRO_PANEL_COLUMNS), delimiter="\t")
                w.writeheader()
                w.writerows(macro_rows)

            macro_by_key = {(r["economy_iso2"], r["month"]): r for r in macro_rows}
            t1_rows, t2_rows = [], []
            for r_em in em_rows:
                eco = r_em["jurisdiction_exchange"]
                base_mcap = 1.5e9 if eco == "TW" else 4.0e9
                for mi in range(len(months)):
                    bm = months[mi]
                    mr = macro_by_key[(eco, bm)]
                    si_v = float(rng.normal(0.02, 0.08))
                    opm_v = float(rng.normal(0.14, 0.08))
                    gp_v = float(rng.normal(0.32, 0.12))
                    da_v = float(max(0.02, rng.normal(0.30, 0.12)))
                    ca_v = float(max(0.01, rng.normal(0.12, 0.06)))
                    nda_v = da_v - ca_v
                    mcap_v = base_mcap * math.exp(float(rng.normal(0.0, 0.4)))
                    lw_v = max(0.03, (0.16 if eco == "TW" else 0.21) + float(rng.normal(0.0, 0.04)))
                    m_val = -0.02 * si_v + (0.03 * opm_v if eco == "US" else 0.0) + float(rng.normal(0.0, 0.04))
                    w_val = max(0.02, (0.16 if eco == "TW" else 0.21) - (0.04 * opm_v if eco == "US" else 0.0) + float(rng.normal(0.0, 0.02)))
                    base_fields = {
                        "entity_id": r_em["entity_id"],
                        "jurisdiction_exchange": eco,
                        "home_economy_iso2": eco,
                        "side": "train_company",
                        "train_cv_fold": r_em["train_cv_fold"],
                        "sampling_stratum_id": r_em["sampling_stratum_id"],
                        "target_status": "observed_full_month",
                        "y_high": f"{m_val + 0.5 * w_val:.6f}",
                        "y_low": f"{m_val - 0.5 * w_val:.6f}",
                        "m_direction": f"{m_val:.6f}",
                        "w_gap": f"{w_val:.6f}",
                        "lag1_w_gap": f"{lw_v:.6f}",
                        "real_2025_usd_mcap_fx": f"{mcap_v:.2f}",
                        "macro_input_period_end": bm,
                        "fund_input_period_end": bm,
                        "imf_real_gdp_growth": mr["imf_real_gdp_growth"],
                        "home_m2_12m_pct": mr["home_m2_12m_pct"],
                        "home_cb_balance_sheet_12m_pct": mr["home_cb_balance_sheet_12m_pct"],
                        "imf_gov_revenue_gdp": mr["imf_gov_revenue_gdp"],
                        "imf_gov_balance_gdp": mr["imf_gov_balance_gdp"],
                        "imf_gov_debt_gdp": mr["imf_gov_debt_gdp"],
                        "imf_current_account_gdp": mr["imf_current_account_gdp"],
                        "share_issuance_12m": f"{si_v:.6f}",
                    }
                    if eco == "US":
                        base_fields.update({
                            "us_rdpi_12m_pct": mr["us_rdpi_12m_pct"],
                            "operating_margin": f"{opm_v:.6f}",
                            "gross_profitability": f"{gp_v:.6f}",
                            "debt_to_assets": f"{da_v:.6f}",
                            "net_debt_to_assets": f"{nda_v:.6f}",
                            "cash_to_assets": f"{ca_v:.6f}",
                        })
                    r1 = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                    r1.update(base_fields)
                    r1.update({"month": bm, "cutoff_2018_role": "in_cutoff_train_months", "cutoff_2022_role": "in_cutoff_train_months"})
                    t1_rows.append(r1)
                    if mi + 1 < len(months):
                        r2 = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                        r2.update(base_fields)
                        r2.update({
                            "buy_month": bm, "horizon_months": "1", "sell_month": months[mi + 1],
                            "cutoff_2018_pair_role": "in_cutoff_train_pair", "cutoff_2022_pair_role": "in_cutoff_train_pair",
                        })
                        t2_rows.append(r2)

            with open(aligned / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t")
                w.writeheader()
                w.writerows(t1_rows)
            with open(aligned / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t")
                w.writeheader()
                w.writerows(t2_rows)

            suite = run_comparable_variant_suite(
                root,
                joint_features=DEFAULT_JOINT_TW_US_FEATURES,
                us_adapted_features=DEFAULT_US_ADAPTED_FEATURES,
                views=("tier1", "h1"),
                ablation_views=("h1",),
                topologies=("plain_ridge", "gated_linear", "cell46_tanh_128"),
                tau_p_grid=(0.20,),
                tau_frac_grid=(0.30,),
                l2_grid=(0.1,),
                hidden2=8,
                inner_maxiter=15,
                outer_maxiter=25,
            )
            self.assertEqual(suite["locked_test_rows_read"], 0)
            self.assertEqual(suite["post_2018_value_rows_read"], 0)
            self.assertEqual(suite["primary_scale_head"], PRIMARY_SCALE_HEAD)
            self.assertTrue(suite["collection_cost_excluded_from_model_grading"])
            expected_variants = (
                "joint_tw_us_primary",
                "us_adapted_primary",
                "us_only_shared_features_control",
                "joint_tw_us_without_c1",
                "us_adapted_without_c1",
                "joint_tw_us_gaussian_mse_ablation",
                "joint_tw_us_post_softsign_gaussian_ablation",
                "joint_tw_us_empirical_rank_ablation",
            )
            for vn in expected_variants:
                self.assertIn(vn, suite["variants"])
                req_vs = ("tier1", "h1") if vn in ("joint_tw_us_primary", "us_adapted_primary") else ("h1",)
                for vk in req_vs:
                    hv = suite["variants"][vn]["horizons"][vk]
                    self.assertEqual(hv["status"], "ok")
                    self.assertEqual(hv["primary_scale_head"], PRIMARY_SCALE_HEAD)
                    self.assertIn(hv["g1_19_winner_by_split_and_scale"]["tb"][PRIMARY_SCALE_HEAD]["winner_model_id"], ("plain_ridge", "gated_linear", "cell46_tanh_128"))
                    td = hv["topologies"]["cell46_tanh_128"]
                    self.assertEqual(td["splits"]["cs"]["status"], "ok")
                    self.assertEqual(td["splits"]["tb"]["status"], "ok")
                    if hv["market_subset"] == "ALL":
                        self.assertIsNotNone(td["splits"]["cs"]["suite10c_is_tw_audit"])
                    else:
                        self.assertIsNone(td["splits"]["cs"]["suite10c_is_tw_audit"])
                    self.assertIsNotNone(td["splits"]["tb"]["het_minus_homo"])
                    self.assertTrue(len(td["splits"]["tb"]["scale_heads"][PRIMARY_SCALE_HEAD]["entity_universe_sha256"]) == 64)
                    dec = td["deciding_min_cs_tb"][PRIMARY_SCALE_HEAD]
                    self.assertIsNotNone(dec["us_subgroup_min_cs_tb_ipw_score"])

            # Verify output landed strictly in isolated model_preprocessed/cell46_abnormal_gated_nn/
            out_file = proc / "model_preprocessed" / "cell46_abnormal_gated_nn" / "cell46_comparable_variants_q1_18.json"
            self.assertTrue(out_file.is_file())

            # Verify sealed quadrant and excluded horizons (h12/h36/h60) strictly refused
            with self.assertRaises(LockViolationError):
                evaluate_candidate_across_horizons(root, DEFAULT_JOINT_TW_US_FEATURES, views=("h1",), score_quadrants_arg="Q3_18")
            for bad_v in ("h12", "h36", "h60"):
                with self.assertRaises(ValueError):
                    evaluate_candidate_across_horizons(root, DEFAULT_JOINT_TW_US_FEATURES, views=(bad_v,))

            # Verify frozen-model locked-test-ready gate refuses sealed quadrants and allows authorized Q1_18
            stub_frozen = {"topology": "cell46_tanh_128"}
            for sealed_q in ("Q3_18", "Q1_22", "Q2_18", "Q4_18"):
                with self.assertRaises(LockViolationError):
                    evaluate_frozen_cell46_model_on_authorized_quadrant(root, stub_frozen, sealed_q, "h1")
            self.assertEqual(evaluate_frozen_cell46_model_on_authorized_quadrant(root, stub_frozen, "Q1_18", "h1")["status"], "authorized_ready")
            self.assertTrue(callable(fit_frozen_cell46_model))
            # Fit real SIMULATED frozen Cell 46 model & score on authorized Q4_18 locked_test fixture
            from core.stage5_cross_hazard_interaction_diagnostics import load_precutoff_macro_series_by_economy
            from core.stage5_locked_mitigation_and_macro_diagnostics import _load_global_month_series
            from core.stage5_hazard_mitigation_diagnostics import _load_authorized_open_views_and_suite5
            l_open = _load_authorized_open_views_and_suite5(
                entity_master_path=proc / "locks" / "entity_master_v1.tsv",
                tier1_path=proc / "aligned_base" / "aligned_tier1_train.tsv",
                tier2_path=proc / "aligned_base" / "aligned_tier2_train.tsv",
                score_quadrants=["Q1_18"], authorized_open=["Q1_18"],
            )
            tr_q1 = l_open["stored_views"]["Q1_18"]["h1"]
            wm_cols = ("imf_real_gdp_growth", "home_m2_12m_pct", "home_cb_balance_sheet_12m_pct", "imf_gov_revenue_gdp", "imf_gov_balance_gdp", "imf_gov_debt_gdp", "imf_current_account_gdp")
            m_ser = load_precutoff_macro_series_by_economy(proc / "aligned_base" / "macro_monthly_panel.tsv", cutoff_month="2018-12", columns=wm_cols)
            fr_c46 = fit_frozen_cell46_model(tr_q1[:120], m_ser, {}, topology="plain_ridge", l2_weight_decay=10.0)
            em_all = list(l_open["entity_master_rows"])
            lt_em = [{"entity_id": f"SIM_LT_{i:02d}", "side": "locked_test_company", "train_cv_fold": "", "sampling_stratum_id": "S02_TW" if i < 5 else "S00_US", "jurisdiction_exchange": "TW" if i < 5 else "US"} for i in range(10)]
            em_all.extend(lt_em)
            lt_t2 = []
            for e in lt_em:
                eco = e["jurisdiction_exchange"]
                base_r = dict(tr_q1[0])
                for m_i in range(1, 7):
                    lt_t2.append({**base_r, "entity_id": e["entity_id"], "side": "locked_test_company", "train_cv_fold": "", "sampling_stratum_id": e["sampling_stratum_id"], "jurisdiction_exchange": eco, "home_economy_iso2": eco, "buy_month": f"2019-{m_i:02d}", "sell_month": f"2019-{m_i+1:02d}", "horizon_months": "1", "cutoff_2018_pair_role": "post_cutoff_future_pair", "target_status": "observed_full_month"})
            with open(proc / "locks" / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_all[0].keys()), delimiter="\t"); w.writeheader(); w.writerows(em_all)
            alt_d = proc / "aligned_locked_test"; alt_d.mkdir()
            with open(alt_d / "aligned_tier2_locked_test.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(lt_t2[0].keys()), delimiter="\t"); w.writeheader(); w.writerows(lt_t2)
            with open(proc / "locks" / "opening_ledger.tsv", "a", encoding="utf-8", newline="") as fh:
                fh.write("2026-12-20 01:00:00 +0800\tAI\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18\t999\tSIMULATED\n")
            sc46 = evaluate_frozen_cell46_model_on_authorized_quadrant(root, fr_c46, "Q4_18", "h1")
            self.assertEqual(sc46["status"], "ok")
            self.assertEqual(sc46["eval_side"], "locked_test_company")
            self.assertIsNotNone(sc46["pai_secondary_diagnostics"])


if __name__ == "__main__":
    unittest.main()

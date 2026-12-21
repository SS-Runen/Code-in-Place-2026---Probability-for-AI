"""Unit tests for `stage6_attribution_and_derivatives.py` on SIMULATED data only.

Tests exact analytical chain-rule Jacobians (`dm_hat/dz`, `dz_hat/dz`, `dScore_m/dz`, `dScore_w/dz`, `dScore/dz`), `dx/dz` for unsmoothed vs. `robust_softsign` columns, `w == 0` hurdle rows, active/inactive abnormal gates, `all_at_baseline` vs. `intercept_only_null` exact decomposition, Spearman rank check, privacy/home-path guards, and planted-fault sensitivity. Zero real data or network calls.
"""
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy import stats as sp_stats

THIS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = THIS_DIR.parent
PIPELINE_DIR = PROJECT_DIR / "Data pipeline"
WORKSPACE_DIR = THIS_DIR / "cell46_abnormal_gated_nn"
for d in (THIS_DIR, PIPELINE_DIR, WORKSPACE_DIR):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))

import cell46_abnormal_gated_nn as c46
import stage6_attribution_and_derivatives as mod
from core.calibration_diagnostics import assert_no_private_identifiers
from core.locks import LockViolationError
from core.stage5_hazard_mitigation_diagnostics import _parse_float_opt, _robust_center_scale
from core.stage5_nonlinear_mitigation_diagnostics import score_option2a_predictions_both_scales


def _make_simulated_model_and_rows():
    """Creates a small SIMULATED 2-feature Cell 46 tanh-128 network (1 macro unsmoothed + 1 company softsign) and synthetic rows."""
    rng = np.random.default_rng(20261221)
    n_tr, n_te = 40, 20
    cols = ("imf_gov_debt_gdp", "share_issuance_12m")
    tr_rows, te_rows = [], []
    for i in range(n_tr):
        tr_rows.append({
            "entity_id": f"SIM_{i % 6:02d}",
            "jurisdiction_exchange": "TW" if i % 2 == 0 else "US",
            "home_economy_iso2": "TW" if i % 2 == 0 else "US",
            "buy_month": f"2018-{(i % 12) + 1:02d}",
            "sell_month": f"2018-{(i % 12) + 1:02d}",
            "imf_gov_debt_gdp": repr(float(35.0 + rng.normal(0.0, 2.0))),
            "share_issuance_12m": repr(float(rng.normal(0.01, 0.05))),
            "m_direction": repr(float(rng.normal(0.0, 0.05))),
            "w_gap": repr(0.0 if i == 0 else float(abs(rng.normal(0.15, 0.05)) + 0.02)),
        })
    for i in range(n_te):
        te_rows.append({
            "entity_id": f"SIMT_{i % 5:02d}",
            "jurisdiction_exchange": "TW" if i % 2 == 0 else "US",
            "home_economy_iso2": "TW" if i % 2 == 0 else "US",
            "buy_month": f"2019-{(i % 6) + 1:02d}",
            "sell_month": f"2019-{(i % 6) + 1:02d}",
            "imf_gov_debt_gdp": repr(float(38.0 + rng.normal(0.0, 4.0))),
            "share_issuance_12m": repr(float(rng.normal(0.02, 0.08))),
            "m_direction": repr(float(rng.normal(0.0, 0.06))),
            "w_gap": repr(0.0 if i in (0, 7) else float(abs(rng.normal(0.16, 0.06)) + 0.02)),
        })

    win_prep = {
        "fixed_by_rule": {
            "W5_2004_tw_us_overlap": {
                "TW": {"imf_gov_debt_gdp": [35.0, 2.0]},
                "US": {"imf_gov_debt_gdp": [35.0, 2.5]},
            }
        }
    }
    pre = c46.prepare_locked_fold_feature_matrices(
        cols, tr_rows, te_rows,
        win_prep=win_prep, global_series_by_col={}, cutoff_month="2018-12",
        pooled_cross_market=True, np=np, sp_stats=sp_stats,
    )
    d_m = pre["X_metrics_tr"].shape[1]
    d_f = pre["X_flags_tr"].shape[1]
    hidden2 = 128
    # Build random non-degenerate theta using workspace helper layout
    n_in = d_m + d_f
    n_theta = d_m + (n_in * hidden2) + hidden2 + (hidden2 * 2) + 2 + 2
    theta = rng.normal(0.0, 0.15, size=n_theta)
    fit_obj = {
        "theta": theta,
        "hidden1": 0,
        "hidden2": hidden2,
        "topology": "cell46_tanh_128",
        "max_multiplier": 3.0,
        "loss_mode": "option2a_mle",
        "tau_p": 0.25,
        "tau_frac": 0.5,
        "tail_mode": "gaussian",
        "train_sorted_cols": None,
        "mu_m": 0.002,
        "sd_m": 0.05,
        "mu_z": -1.8,
        "sd_z": 0.3,
        "beta_ne_m": 0.0,
        "beta_ne_z": 0.0,
        "n_params": n_theta,
    }
    model = {
        "feature_columns": cols,
        "train_rows_ref": tr_rows,
        "win_prep": win_prep,
        "global_series_by_col": {},
        "cutoff_month": "2018-12",
        "pooled_cross_market": True,
        "topology": "cell46_tanh_128",
        "gate_input_mode": "pre_softsign_z",
        "fit_obj": fit_obj,
        "fixed_m_df": 4.0,
        "cal_w_tr": np.array([float(r["w_gap"]) for r in tr_rows], dtype=np.float64),
        "cal_m_tr": np.array([float(r["m_direction"]) for r in tr_rows], dtype=np.float64),
        "cal_r_m": rng.normal(0.0, 0.05, size=n_tr),
        "cal_r_z_pos": rng.normal(0.0, 0.35, size=n_tr - 1),
        "cal_pos_mask": np.array([float(r["w_gap"]) > 0.0 for r in tr_rows], dtype=bool),
    }
    S_cal = rng.normal(0.0, 1.0, size=(n_tr, 2))
    S_te = rng.normal(0.0, 1.0, size=(n_te, 2))
    ctx = {
        "S_d4c_cal": S_cal,
        "S_d4c_te": S_te,
        "m_te": np.array([float(r["m_direction"]) for r in te_rows], dtype=np.float64),
        "w_te": np.array([float(r["w_gap"]) for r in te_rows], dtype=np.float64),
    }
    return model, tr_rows, te_rows, pre, ctx, cols


class TestStage6AttributionAndDerivatives(unittest.TestCase):
    def test_analytical_derivatives_match_central_fd_including_softsign_and_hurdle_zero(self):
        model, tr_rows, te_rows, pre, ctx, cols = _make_simulated_model_and_rows()
        pr = c46.predict_abnormal_gated_nn(
            model["fit_obj"], pre["X_metrics_te"], pre["obs_mask_te"],
            X_tail=pre["X_tail_z_te"], X_flags=pre["X_flags_te"],
            np=np, sp_stats=sp_stats,
        )
        dx_dz, meta = mod.compute_transform_dx_d_zgate(
            cols, tr_rows, te_rows,
            win_prep=model["win_prep"], locked_window="W5_2004_tw_us_overlap",
            macro_cols=frozenset({"imf_gov_debt_gdp"}),
            option_ma_cols=c46.OPTION_MA_LOCKED_MACRO_SMOOTH_COLS,
            parse_float=_parse_float_opt, robust_center_scale=_robust_center_scale,
            iqr_to_normal_sigma=c46.IQR_TO_NORMAL_SIGMA, np=np,
        )
        self.assertEqual(meta["imf_gov_debt_gdp"]["mode"], "macro_unsmoothed_z")
        self.assertEqual(meta["share_issuance_12m"]["mode"], "company_robust_softsign")

        sc = score_option2a_predictions_both_scales(
            model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"],
            model["cal_pos_mask"], model["cal_w_tr"],
            pr["pred_m"], pr["pred_z"], ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"],
            fixed_m_df=model["fixed_m_df"], np=np, sp_stats=sp_stats,
        )
        deriv = mod.compute_analytical_chain_rule_derivatives(
            pr=pr, fit_obj=model["fit_obj"], dx_d_zgate=dx_dz,
            sc_out=sc, m_te=ctx["m_te"], w_te=ctx["w_te"], np=np,
        )

        # Hurdle rows (w == 0 at idx 0 and 7) must have strictly zero dScore_w_dz
        for z_idx in (0, 7):
            for h in mod.HEADS:
                self.assertEqual(float(deriv["heads"][h]["dScore_w_dz_hat"][z_idx]), 0.0)
                self.assertTrue(np.all(deriv["heads"][h]["dScore_w_dz"][z_idx, :] == 0.0))

        # Verify against central FD on non-switching rows
        h = 1e-5
        gate_r = np.asarray(pr["gate"]["row_triggered"], dtype=bool)
        for j, col in enumerate(cols):
            if col == "imf_gov_debt_gdp":
                scales = [2.0 if r["home_economy_iso2"] == "TW" else 2.5 for r in te_rows]
            else:
                vals = np.array([float(r[col]) for r in tr_rows], dtype=np.float64)
                q25, q75 = np.percentile(vals, [25.0, 75.0])
                scales = [float(q75 - q25) / float(c46.IQR_TO_NORMAL_SIGMA)] * len(te_rows)
            rows_p = [dict(r, **{col: repr(float(r[col]) + h * s)}) for r, s in zip(te_rows, scales)]
            rows_m = [dict(r, **{col: repr(float(r[col]) - h * s)}) for r, s in zip(te_rows, scales)]
            pre_p = c46.prepare_locked_fold_feature_matrices(cols, tr_rows, rows_p, win_prep=model["win_prep"], global_series_by_col={}, cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats)
            pre_m = c46.prepare_locked_fold_feature_matrices(cols, tr_rows, rows_m, win_prep=model["win_prep"], global_series_by_col={}, cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats)
            pr_p = c46.predict_abnormal_gated_nn(model["fit_obj"], pre_p["X_metrics_te"], pre_p["obs_mask_te"], X_tail=pre_p["X_tail_z_te"], X_flags=pre_p["X_flags_te"], np=np, sp_stats=sp_stats)
            pr_m = c46.predict_abnormal_gated_nn(model["fit_obj"], pre_m["X_metrics_te"], pre_m["obs_mask_te"], X_tail=pre_m["X_tail_z_te"], X_flags=pre_m["X_flags_te"], np=np, sp_stats=sp_stats)
            sc_p = score_option2a_predictions_both_scales(model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"], model["cal_pos_mask"], model["cal_w_tr"], pr_p["pred_m"], pr_p["pred_z"], ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"], fixed_m_df=model["fixed_m_df"], np=np, sp_stats=sp_stats)
            sc_m = score_option2a_predictions_both_scales(model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"], model["cal_pos_mask"], model["cal_w_tr"], pr_m["pred_m"], pr_m["pred_z"], ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"], fixed_m_df=model["fixed_m_df"], np=np, sp_stats=sp_stats)
            ok = (pr_p["gate"]["row_triggered"] == gate_r) & (pr_m["gate"]["row_triggered"] == gate_r)
            self.assertGreater(int(np.sum(ok)), 5)
            fd_dx = (pre_p["X_metrics_te"][ok, j] - pre_m["X_metrics_te"][ok, j]) / (2.0 * h)
            fd_dm = (pr_p["pred_m"][ok] - pr_m["pred_m"][ok]) / (2.0 * h)
            fd_dz = (pr_p["pred_z"][ok] - pr_m["pred_z"][ok]) / (2.0 * h)
            self.assertLess(float(np.max(np.abs(dx_dz[ok, j] - fd_dx))), 1e-7)
            self.assertLess(float(np.max(np.abs(deriv["dm_hat_dz"][ok, j] - fd_dm))), 1e-6)
            self.assertLess(float(np.max(np.abs(deriv["dz_hat_dz"][ok, j] - fd_dz))), 1e-6)
            for head, key in ((mod.PRIMARY_HEAD, "het_joint_log10"), (mod.COMPANION_HEAD, "homo_joint_log10")):
                fd_ds = (sc_p[key][ok] - sc_m[key][ok]) / (2.0 * h)
                self.assertLess(float(np.max(np.abs(deriv["heads"][head]["dScore_dz"][ok, j] - fd_ds))), 1e-5)

    def test_reconciliation_identity_holds_exactly(self):
        model, _, te_rows, pre, ctx, _ = _make_simulated_model_and_rows()
        pr = c46.predict_abnormal_gated_nn(model["fit_obj"], pre["X_metrics_te"], pre["obs_mask_te"], X_tail=pre["X_tail_z_te"], X_flags=pre["X_flags_te"], np=np, sp_stats=sp_stats)
        sc_real = score_option2a_predictions_both_scales(model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"], model["cal_pos_mask"], model["cal_w_tr"], pr["pred_m"], pr["pred_z"], ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"], fixed_m_df=model["fixed_m_df"], np=np, sp_stats=sp_stats)
        pm_b = np.full(len(te_rows), 0.01)
        pz_b = np.full(len(te_rows), -1.75)
        sc_base = score_option2a_predictions_both_scales(model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"], model["cal_pos_mask"], model["cal_w_tr"], pm_b, pz_b, ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"], fixed_m_df=model["fixed_m_df"], np=np, sp_stats=sp_stats)
        idx = {"row_co_idx": np.arange(len(te_rows)) % 5, "company_row_counts": np.full(5, 4.0), "company_weights": np.array([1.0, 2.0, 1.5, 3.0, 0.5]), "n_companies": 5}

        def owm(index, row_vals, np_mod):
            cm = np_mod.bincount(index["row_co_idx"], weights=np_mod.asarray(row_vals), minlength=5) / index["company_row_counts"]
            wn = index["company_weights"] / np_mod.sum(index["company_weights"])
            return float(np_mod.sum(wn * cm))

        rec = mod.reconcile_all_at_baseline_vs_null(
            sc_real=sc_real, sc_base_model=sc_base,
            cal_r_m_null=model["cal_r_m"] * 1.1, cal_r_z_pos_null=model["cal_r_z_pos"] * 1.2,
            cal_pos_mask=model["cal_pos_mask"], cal_w_tr=model["cal_w_tr"],
            m_base_const=0.01, z_base_const=-1.75, m_null_const=0.0, z_null_const=-1.85,
            m_te=ctx["m_te"], w_te=ctx["w_te"], S_d4c_cal=ctx["S_d4c_cal"], S_d4c_te=ctx["S_d4c_te"],
            fixed_m_df=model["fixed_m_df"], index=idx, option2a=score_option2a_predictions_both_scales,
            overall_weighted_mean=owm, np=np, sp_stats=sp_stats,
        )
        for h in mod.HEADS:
            self.assertLess(rec["by_head"][h]["identity_residual"], 1e-12)
            self.assertLess(rec["by_head"][h]["real_identity_residual"], 1e-12)

    def test_spearman_rank_inversion_and_privacy_guard(self):
        r = mod.spearman_rank_check([1.0, 2.0, 3.0, 4.0], [4.0, 3.0, 2.0, 1.0], sp_stats)
        self.assertAlmostEqual(r["rho"], -1.0, places=12)
        with self.assertRaises(mod.AttributionError):
            mod._assert_clean_payload({"bad": "/home/alice/secret.txt"}, assert_no_private_identifiers)
        with self.assertRaises((mod.AttributionError, LockViolationError)):
            mod._assert_clean_payload({"bad": "E_US_0001"}, assert_no_private_identifiers)
        with self.assertRaises((mod.AttributionError, LockViolationError)):
            mod._assert_clean_payload({"entity_id": "ok"}, assert_no_private_identifiers)
        # Planted fault: corrupting dx_dz breaks FD check in derivative sign
        model, tr_rows, te_rows, pre, ctx, cols = _make_simulated_model_and_rows()
        pr = c46.predict_abnormal_gated_nn(model["fit_obj"], pre["X_metrics_te"], pre["obs_mask_te"], X_tail=pre["X_tail_z_te"], X_flags=pre["X_flags_te"], np=np, sp_stats=sp_stats)
        dx_dz, _ = mod.compute_transform_dx_d_zgate(cols, tr_rows, te_rows, win_prep=model["win_prep"], locked_window="W5_2004_tw_us_overlap", macro_cols=frozenset({"imf_gov_debt_gdp"}), option_ma_cols=c46.OPTION_MA_LOCKED_MACRO_SMOOTH_COLS, parse_float=_parse_float_opt, robust_center_scale=_robust_center_scale, iqr_to_normal_sigma=c46.IQR_TO_NORMAL_SIGMA, np=np)
        sc = score_option2a_predictions_both_scales(model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"], model["cal_pos_mask"], model["cal_w_tr"], pr["pred_m"], pr["pred_z"], ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"], fixed_m_df=model["fixed_m_df"], np=np, sp_stats=sp_stats)
        d_good = mod.compute_analytical_chain_rule_derivatives(pr=pr, fit_obj=model["fit_obj"], dx_d_zgate=dx_dz, sc_out=sc, m_te=ctx["m_te"], w_te=ctx["w_te"], np=np)
        d_bad = mod.compute_analytical_chain_rule_derivatives(pr=pr, fit_obj=model["fit_obj"], dx_d_zgate=-dx_dz, sc_out=sc, m_te=ctx["m_te"], w_te=ctx["w_te"], np=np)
        self.assertGreater(float(np.max(np.abs(d_good["heads"][mod.PRIMARY_HEAD]["dScore_dz"] - d_bad["heads"][mod.PRIMARY_HEAD]["dScore_dz"]))), 1e-6)

    def test_macro_robust_softsign_dx_dz_matches_fd(self):
        rng = np.random.default_rng(77)
        cols = ("home_m2_12m_pct",)
        tr_rows = [
            {
                "entity_id": f"SIM_{i % 4:02d}",
                "jurisdiction_exchange": "TW" if i % 2 == 0 else "US",
                "home_economy_iso2": "TW" if i % 2 == 0 else "US",
                "buy_month": f"2018-{(i % 12) + 1:02d}",
                "home_m2_12m_pct": repr(float(6.0 + rng.normal(0.0, 3.0))),
            }
            for i in range(30)
        ]
        te_rows = [
            {
                "entity_id": f"SIMT_{i % 4:02d}",
                "jurisdiction_exchange": "TW" if i % 2 == 0 else "US",
                "home_economy_iso2": "TW" if i % 2 == 0 else "US",
                "buy_month": f"2019-{(i % 6) + 1:02d}",
                "home_m2_12m_pct": repr(float(12.0 + rng.normal(0.0, 6.0))),
            }
            for i in range(12)
        ]
        win_prep = {"fixed_by_rule": {"W5_2004_tw_us_overlap": {"TW": {"home_m2_12m_pct": [6.0, 2.0]}, "US": {"home_m2_12m_pct": [6.0, 3.5]}}}}
        dx_dz, meta = mod.compute_transform_dx_d_zgate(
            cols, tr_rows, te_rows,
            win_prep=win_prep, locked_window="W5_2004_tw_us_overlap",
            macro_cols=frozenset({"home_m2_12m_pct"}),
            option_ma_cols=c46.OPTION_MA_LOCKED_MACRO_SMOOTH_COLS,
            parse_float=_parse_float_opt, robust_center_scale=_robust_center_scale,
            iqr_to_normal_sigma=c46.IQR_TO_NORMAL_SIGMA, np=np,
        )
        self.assertEqual(meta["home_m2_12m_pct"]["mode"], "macro_robust_softsign")
        h = 1e-6
        scales = [2.0 if r["home_economy_iso2"] == "TW" else 3.5 for r in te_rows]
        rp = [dict(r, home_m2_12m_pct=repr(float(r["home_m2_12m_pct"]) + h * s)) for r, s in zip(te_rows, scales)]
        rm = [dict(r, home_m2_12m_pct=repr(float(r["home_m2_12m_pct"]) - h * s)) for r, s in zip(te_rows, scales)]
        pre_p = c46.prepare_locked_fold_feature_matrices(cols, tr_rows, rp, win_prep=win_prep, global_series_by_col={}, cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats)
        pre_m = c46.prepare_locked_fold_feature_matrices(cols, tr_rows, rm, win_prep=win_prep, global_series_by_col={}, cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats)
        fd = (pre_p["X_metrics_te"][:, 0] - pre_m["X_metrics_te"][:, 0]) / (2.0 * h)
        self.assertLess(float(np.max(np.abs(dx_dz[:, 0] - fd))), 1e-7)

    def test_main_refuses_overwrite_without_flag_and_check_missing(self):
        with tempfile.TemporaryDirectory() as td:
            oj = Path(td) / "out.json"
            or_ = Path(td) / "out.md"
            oj.write_text("{}\n", encoding="utf-8")
            self.assertEqual(mod.main(["--output-json", str(oj), "--output-report", str(or_)]), 2)


if __name__ == "__main__":
    unittest.main()

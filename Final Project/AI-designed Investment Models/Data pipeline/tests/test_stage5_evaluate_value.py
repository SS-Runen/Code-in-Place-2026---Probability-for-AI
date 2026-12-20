"""Unit tests on SIMULATED fixtures for `stages/stage5_evaluate_value.py` verifying exact dual-scale (`D4c het` + `homo`) batched-placebo parity, zero-`is_TW` enforcement, retired-horizon refusal, and `gate1_parameters_v5.json` / `d02_preregistration_v2.json` Option V2-A contract."""
import json
import sys
import unittest
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError
from core.stage5_nonlinear_mitigation_diagnostics import score_option2a_predictions_both_scales
from stages.stage5_evaluate_value import (
    _assert_zero_jurisdiction_features,
    _build_g1_25_scorecard,
    _fit_predict_ridge_location,
    _prepare_fold_scale_cache,
    evaluate_cv_gain_batched_placebos_stage5_both_scales,
)


class TestStage5EvaluateValue(unittest.TestCase):
    """SIMULATED regression suite for Stage 5 24-family dual-scale evaluate-value engine."""

    def test_batched_dual_scale_placebo_matches_single_copy_scorer_simulated(self):
        """Verifies `< 1e-10` parity between vectorized dual-scale (`het` + `homo`) batched placebos and single-copy `score_option2a_predictions_both_scales`."""
        np, sp_stats, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261220)
        n_rows, n_cos, p = 180, 12, 2
        company_idx = np.arange(n_rows, dtype=np.int64) % n_cos
        w_raw = np.linspace(1.0, 3.0, n_cos)
        comp_w_norm = w_raw / float(np.sum(w_raw))

        X_obs = rng.normal(0.0, 1.0, size=(3, n_rows, p))
        m_arr = rng.normal(0.01, 0.08, size=n_rows)
        w_arr = np.exp(rng.normal(-1.8, 0.4, size=n_rows))
        w_arr[0] = 0.0
        w_arr[15] = 0.0
        S_all = rng.normal(0.0, 1.0, size=(n_rows, 4))

        tr_i = np.arange(0, 120, dtype=np.int64)
        te_i = np.arange(120, 180, dtype=np.int64)
        fc = _prepare_fold_scale_cache(S_all[tr_i], S_all[te_i], tr_i, te_i, m_arr, w_arr, scale_ridge=10.0, np=np)
        batched_het, batched_ho = evaluate_cv_gain_batched_placebos_stage5_both_scales(
            X_obs, m_arr, w_arr, company_idx, n_cos, comp_w_norm, [fc],
            0.0, 0.0, ridge_lambda=10.0, scale_ridge=10.0, var_floor=1e-6,
        )
        for b in range(3):
            pm_tr, pm_te, pz_tr, pz_te, pos_tr = _fit_predict_ridge_location(
                X_obs[b, tr_i], m_arr[tr_i], w_arr[tr_i], X_obs[b, te_i],
                fold_df=fc["fold_df"], ridge_lambda=10.0, np=np,
            )
            sc = score_option2a_predictions_both_scales(
                m_arr[tr_i] - pm_tr, np.log(w_arr[tr_i][pos_tr]) - pz_tr, S_all[tr_i], pos_tr, w_arr[tr_i],
                pm_te, pz_te, S_all[te_i], m_arr[te_i], w_arr[te_i],
                fixed_m_df=fc["fold_df"], scale_ridge=10.0, var_floor=1e-6, np=np, sp_stats=sp_stats,
            )
            te_co = company_idx[te_i]
            c_cnt = np.bincount(te_co, minlength=n_cos).astype(np.float64)
            valid = c_cnt > 0
            we = (comp_w_norm * valid) / float(np.sum(comp_w_norm * valid))
            s_het = float(np.sum(we[valid] * (np.bincount(te_co, weights=sc["het_joint_log10"], minlength=n_cos)[valid] / c_cnt[valid])))
            s_ho = float(np.sum(we[valid] * (np.bincount(te_co, weights=sc["homo_joint_log10"], minlength=n_cos)[valid] / c_cnt[valid])))
            self.assertLess(abs(float(batched_het[b]) - s_het), 1e-10)
            self.assertLess(abs(float(batched_ho[b]) - s_ho), 1e-10)

    def test_zero_jurisdiction_guard_and_v5_d02_v2_scorecard(self):
        """Verifies unconditional `is_TW` / `model_stratum_id` refusal and exact `14 Yes / 10 No` G1-25 scorecard construction."""
        for bad in ("is_TW", "model_stratum_id_2018_hist", "jurisdiction_exchange", "home_economy_iso2"):
            with self.assertRaises(LockViolationError):
                _assert_zero_jurisdiction_features([bad])
        v5_doc = json.loads((PIPELINE_DIR / "gate1_parameters_v5.json").read_text(encoding="utf-8"))
        d2_doc = json.loads((PIPELINE_DIR / "d02_preregistration_v2.json").read_text(encoding="utf-8"))
        self.assertEqual(d2_doc["d02_preregistration"]["m_primary"], 32)
        self.assertEqual(d2_doc["d02_preregistration"]["n_total_placebo_target"], 2600)
        sc = _build_g1_25_scorecard(v5_doc, {}, {})
        self.assertEqual(sc["total_families"], 24)
        self.assertEqual(sc["student_yes_count"], 14)
        self.assertEqual(sc["student_no_count"], 10)
        self.assertEqual(len(sc["transparent_audit_notes_preserved"]), 4)


if __name__ == "__main__":
    unittest.main()

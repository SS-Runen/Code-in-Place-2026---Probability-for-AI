"""Model-specific unit tests on SIMULATED fixtures verifying `cell46_best_practices_nn.py`, including exact Option 2A MLE gradients (plain gated linear, compact residual-skip tanh_16, and tanh_128), Governance §3.5 + US accounting-identity refusals, non-parametric empirical_rank gating, end-to-end dual CV with feature selection, and fail-closed locked-test seals.

Written on 2026-12-20 (Gemini 4 Neon in Google Antigravity). All test arrays, company identifiers, and target distributions in this file are SIMULATED.
"""
import csv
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

from cell46_best_practices_nn import (
    DEFAULT_ALL_CAUSAL_SHARED_POOL,
    DEFAULT_NON_PRICE_SHARED_POOL,
    DEFAULT_US_SEC_ALL_CAUSAL_POOL,
    DEFAULT_US_SEC_NON_PRICE_POOL,
    compute_empirical_rank_gate_mask,
    evaluate_bp_ladder_on_view,
    evaluate_frozen_best_practices_model_on_authorized_quadrant,
    fit_frozen_best_practices_model,
    run_self_test,
    validate_bp_candidate_pool,
)
from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError
from stages.stage3_evaluate import _month_to_int


class TestCell46BestPracticesNN(unittest.TestCase):
    """SIMULATED unit checks for best-practices feature-selected Cell 46 workspace."""

    def test_mle_gradients_and_ecdf_gate(self):
        res = run_self_test()
        self.assertEqual(res["status"], "SIMULATED_SELF_TEST_PASSED")
        for topo, err in res["grad_max_rel_err"].items():
            self.assertLess(err, 1e-6, msg=topo)
        np, _, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(42)
        X = rng.standard_t(df=2.5, size=(200, 3))
        M = np.ones_like(X, dtype=bool)
        sc = [np.sort(X[:, j]) for j in range(3)]
        g = compute_empirical_rank_gate_mask(X, M, tau_p=0.10, tau_frac=0.34, train_sorted_cols=sc, np=np)
        for rate in np.mean(g["is_abnormal"], axis=0):
            self.assertGreater(float(rate), 0.07)
            self.assertLess(float(rate), 0.13)

    def test_strict_pool_validation_and_accounting_identity_refusal(self):
        self.assertEqual(len(validate_bp_candidate_pool(DEFAULT_ALL_CAUSAL_SHARED_POOL, pooled_cross_market=True)), 17)
        self.assertEqual(len(validate_bp_candidate_pool(DEFAULT_NON_PRICE_SHARED_POOL, pooled_cross_market=True, enforce_no_prior_prices=True, enforce_no_price_containing=True)), 10)
        self.assertEqual(len(validate_bp_candidate_pool(DEFAULT_US_SEC_ALL_CAUSAL_POOL, pooled_cross_market=False)), 22)
        self.assertEqual(len(validate_bp_candidate_pool(DEFAULT_US_SEC_NON_PRICE_POOL, pooled_cross_market=False, enforce_no_prior_prices=True, enforce_no_price_containing=True)), 15)
        for bad in (["is_TW"], ["imf_gov_debt_gdp"], ["home_credit_spread"], ["operating_margin"]):
            with self.assertRaises(LockViolationError):
                validate_bp_candidate_pool(bad, pooled_cross_market=True)
        with self.assertRaises(ValueError):
            validate_bp_candidate_pool(["debt_to_assets", "cash_to_assets", "net_debt_to_assets"], pooled_cross_market=False)

    def test_end_to_end_feature_selection_dual_cv_and_sealed_refusal_simulated(self):
        np, _, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261220)
        em_rows = [{"entity_id": f"SIM_{i:02d}", "side": "train_company", "train_cv_fold": str(i % 5), "sampling_stratum_id": "S02_TW" if i < 10 else "S00_US", "jurisdiction_exchange": "TW" if i < 10 else "US"} for i in range(20)]
        months = [f"{y:04d}-{m:02d}" for y in (2015, 2016, 2017) for m in range(1, 13)]
        m_ser = {"TW": {"home_m2_12m_pct": [(_month_to_int(ym), 5.0 + 1.1 * math.sin(i / 5.0)) for i, ym in enumerate(months)]}, "US": {"home_m2_12m_pct": [(_month_to_int(ym), 6.0 + 1.2 * math.sin(i / 5.0)) for i, ym in enumerate(months)]}}
        g_ser = {"ecb_ciss_monthly": [(_month_to_int(ym), 0.15 + 0.08 * math.cos(i / 4.0)) for i, ym in enumerate(months)], "epu_global_index": [(_month_to_int(ym), 120.0 + 30.0 * math.sin(i / 4.0)) for i, ym in enumerate(months)]}
        t2_rows = []
        for em in em_rows:
            eco = em["jurisdiction_exchange"]
            for mi, bm in enumerate(months[:-1]):
                sm = months[mi + 1]
                mv = float(rng.normal(0.0, 0.04))
                ey = float(rng.normal(0.03, 0.06))
                wv = max(0.02, 0.18 + 0.05 * math.cos(mi / 4.0) + float(rng.normal(0.0, 0.02)))
                t2_rows.append({
                    "entity_id": em["entity_id"], "jurisdiction_exchange": eco, "home_economy_iso2": eco,
                    "side": "train_company", "train_cv_fold": em["train_cv_fold"], "sampling_stratum_id": em["sampling_stratum_id"],
                    "buy_month": bm, "horizon_months": "1", "sell_month": sm, "cutoff_2018_pair_role": "pre_cutoff",
                    "target_status": "observed_full_month", "m_direction": f"{mv:.6f}", "w_gap": f"{wv:.6f}",
                    "lag1_w_gap": f"{wv:.6f}", "real_2025_usd_mcap_fx": f"{2e9 * math.exp(float(rng.normal(0, 0.3))):.2f}",
                    "ecb_ciss_monthly": f"{0.15 + 0.08 * math.cos(mi / 4.0):.5f}",
                    "epu_global_index": f"{120.0 + 30.0 * math.sin(mi / 4.0):.4f}",
                    "home_m2_12m_pct": f"{(5.0 if eco == 'TW' else 6.0) + 1.1 * math.sin(mi / 5.0):.4f}",
                    "earnings_yield": "" if (eco == "TW" and ey <= 0.0) else f"{ey:.6f}",
                })
        res = evaluate_bp_ladder_on_view(
            t2_rows, em_rows, None, m_ser, g_ser,
            pool_columns=("ecb_ciss_monthly", "epu_global_index", "home_m2_12m_pct", "earnings_yield"),
            tier="tier2", horizon_months=1, cutoff_month="2018-12", market_subset="ALL",
            topologies=("bp_fs_plain_ridge", "bp_fs_gated_linear", "bp_fs_cell46_tanh_16"),
            tau_p_grid=(0.20,), tau_frac_grid=(0.30,), l2_grid=(0.1,), ridge_l2_grid=(10.0,),
            max_selected_features=3, inner_maxiter=12, outer_maxiter=18,
        )
        self.assertEqual(res["status"], "ok")
        self.assertIsNotNone(res["topologies"]["bp_fs_cell46_tanh_16"]["splits"]["cs"]["suite10c_prediction_is_tw_audit"])

        fr = fit_frozen_best_practices_model(t2_rows[:120], m_ser, g_ser, selected_features=("ecb_ciss_monthly", "epu_global_index"), topology="bp_fs_plain_ridge")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / ".git").mkdir()
            locks = root / "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/locks"
            locks.mkdir(parents=True)
            with open(locks / "opening_ledger.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, delimiter="\t")
                w.writerow(["timestamp", "actor", "event_type", "artifact_version", "cutoff_or_scope", "authorized_by_log_entry", "notes"])
                w.writerow(["2026-12-20 00:00:00 +0800", "AI", "STAGE4_CLOSED_ENTER_STAGE5", "v1", "Q1_18", "250", "SIMULATED"])
            for sq in ("Q3_18", "Q1_22", "Q2_18", "Q4_18"):
                with self.assertRaises(LockViolationError):
                    evaluate_frozen_best_practices_model_on_authorized_quadrant(root, fr, sq, "h1")
            self.assertEqual(evaluate_frozen_best_practices_model_on_authorized_quadrant(root, fr, "Q1_18", "h1")["status"], "authorized_ready")
            em_lt = [{"entity_id": f"SIM_LT_{i:02d}", "side": "locked_test_company", "train_cv_fold": "", "sampling_stratum_id": "S02_TW" if i < 5 else "S00_US", "jurisdiction_exchange": "TW" if i < 5 else "US"} for i in range(10)]
            lt_rows = []
            for e in em_lt:
                eco = e["jurisdiction_exchange"]
                for m in range(1, 13):
                    lt_rows.append({**t2_rows[0], "entity_id": e["entity_id"], "side": "locked_test_company", "train_cv_fold": "", "sampling_stratum_id": e["sampling_stratum_id"], "jurisdiction_exchange": eco, "home_economy_iso2": eco, "buy_month": f"2019-{m:02d}", "sell_month": f"2019-{m+1:02d}" if m < 12 else "2020-01", "horizon_months": "1", "cutoff_2018_pair_role": "post_cutoff_future_pair", "target_status": "observed_full_month"})
            all_em = em_rows + em_lt
            with open(locks / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(all_em[0].keys()), delimiter="\t"); w.writeheader(); w.writerows(all_em)
            alt_dir = locks.parent / "aligned_locked_test"; alt_dir.mkdir()
            with open(alt_dir / "aligned_tier2_locked_test.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(lt_rows[0].keys()), delimiter="\t"); w.writeheader(); w.writerows(lt_rows)
            with open(locks / "opening_ledger.tsv", "a", encoding="utf-8", newline="") as fh:
                fh.write("2026-12-20 01:00:00 +0800\tAI\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18\t999\tSIMULATED\n")
            sc = evaluate_frozen_best_practices_model_on_authorized_quadrant(root, fr, "Q4_18", "h1")
            self.assertEqual(sc["status"], "ok")
            self.assertEqual(sc["eval_side"], "locked_test_company")
            self.assertIsNotNone(sc["pai_secondary_diagnostics"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

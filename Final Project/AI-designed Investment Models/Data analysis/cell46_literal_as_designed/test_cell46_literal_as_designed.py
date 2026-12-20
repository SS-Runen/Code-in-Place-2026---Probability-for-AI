"""Model-specific unit tests on SIMULATED fixtures verifying the isolated literal unmitigated Cell 46 workspace (`cell46_literal_as_designed.py`), including exact finite-difference MSE gradients, raw pooled z-scoring lapses, fixed (0.20, 0.20) step gating, working Suite 10C audit, and fail-closed locked-test seals.

Written on 2026-12-20 (Gemini 4 Neon in Google Antigravity). All test arrays, company identifiers, and target distributions in this file are SIMULATED.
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

from cell46_literal_as_designed import (
    DEFAULT_JOINT_TW_US_FEATURES,
    DEFAULT_US_ADAPTED_FEATURES,
    LITERAL_FIXED_TAU_FRAC,
    LITERAL_FIXED_TAU_P,
    compute_literal_gaussian_gate_mask,
    evaluate_frozen_literal_model_on_authorized_quadrant,
    evaluate_literal_dual_cv_on_view,
    fit_frozen_literal_model,
    prepare_literal_raw_pooled_fold_matrices,
    run_self_test,
    validate_literal_feature_list,
)
from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError


class TestCell46LiteralAsDesigned(unittest.TestCase):
    """SIMULATED unit checks for literal unmitigated Cell 46 behavior and fail-closed seals."""

    def test_mse_finite_difference_gradients(self):
        res = run_self_test()
        self.assertEqual(res["status"], "SIMULATED_SELF_TEST_PASSED")
        for topo, err in res["grad_max_rel_err"].items():
            self.assertLess(err, 1e-6, msg=topo)

    def test_literal_raw_pooled_zscore_preserves_tw_us_gap_and_unfiltered_flags(self):
        np, _, _, _ = _require_scientific_stack()
        tr_rows = []
        for i in range(40):
            tw = i < 20
            tr_rows.append({
                "jurisdiction_exchange": "TW" if tw else "US",
                "imf_gov_debt_gdp": f"{35.0 + (i % 3) if tw else 95.0 + (i % 3):.4f}",
                "share_issuance_12m": "" if (tw and i % 2 == 0) else f"{0.01 * (i % 5):.4f}",
            })
        pre = prepare_literal_raw_pooled_fold_matrices(["imf_gov_debt_gdp", "share_issuance_12m"], tr_rows, tr_rows[:10], pooled_cross_market=True, np=np)
        is_tw = np.array([1.0 if r["jurisdiction_exchange"] == "TW" else 0.0 for r in tr_rows])
        r_debt = abs(float(np.corrcoef(pre["X_metrics_tr"][:, 0], is_tw)[0, 1]))
        # Raw pooled z-score MUST preserve strong TW-vs-US separation (no W5_2004 de-confounding!)
        self.assertGreater(r_debt, 0.95)
        # Unfiltered raw missing flag MUST be kept despite high is_TW correlation
        self.assertIn("miss_share_issuance_12m", pre["flag_names"])

    def test_fixed_gate_and_is_tw_ban(self):
        np, sp_stats, _, _ = _require_scientific_stack()
        with self.assertRaises(LockViolationError):
            validate_literal_feature_list(["is_TW", "share_issuance_12m"], pooled_cross_market=True)
        X = np.array([[2.0, 0.0, 0.0, 0.0, 0.0], [2.0, -2.0, 0.0, 0.0, 0.0]])
        M = np.ones_like(X, dtype=bool)
        g = compute_literal_gaussian_gate_mask(X, M, tau_p=LITERAL_FIXED_TAU_P, tau_frac=LITERAL_FIXED_TAU_FRAC, np=np, sp_stats=sp_stats)
        self.assertTrue(bool(g["row_triggered"][0]))  # 1/5 = 0.20 >= 0.20
        self.assertEqual(g["active_boost_mask"][1].tolist(), [1.0, 1.0, 0.0, 0.0, 0.0])

    def test_end_to_end_dual_cv_suite10c_and_sealed_refusal_simulated(self):
        np, _, _, _ = _require_scientific_stack()
        rng = np.random.default_rng(20261220)
        em_rows = [{"entity_id": f"SIM_{i:02d}", "side": "train_company", "train_cv_fold": str(i % 5), "sampling_stratum_id": "S02_TW" if i < 10 else "S00_US", "jurisdiction_exchange": "TW" if i < 10 else "US"} for i in range(20)]
        months = [f"{y:04d}-{m:02d}" for y in (2016, 2017) for m in range(1, 13)]
        t2_rows = []
        for em in em_rows:
            eco = em["jurisdiction_exchange"]
            for mi, bm in enumerate(months[:-1]):
                sm = months[mi + 1]
                mv = float(rng.normal(0.0, 0.04))
                wv = max(0.02, (0.16 if eco == "TW" else 0.22) + float(rng.normal(0.0, 0.02)))
                t2_rows.append({
                    "entity_id": em["entity_id"], "jurisdiction_exchange": eco, "home_economy_iso2": eco,
                    "side": "train_company", "train_cv_fold": em["train_cv_fold"], "sampling_stratum_id": em["sampling_stratum_id"],
                    "buy_month": bm, "horizon_months": "1", "sell_month": sm, "cutoff_2018_pair_role": "pre_cutoff",
                    "target_status": "observed_full_month", "m_direction": f"{mv:.6f}", "w_gap": f"{wv:.6f}",
                    "real_2025_usd_mcap_fx": f"{2e9 * math.exp(float(rng.normal(0, 0.3))):.2f}",
                    "lag1_w_gap": f"{wv:.6f}",
                    "imf_real_gdp_growth": f"{(3.0 if eco == 'TW' else 2.2) + 0.3 * math.sin(mi):.4f}",
                    "home_m2_12m_pct": f"{5.0 + 0.5 * math.cos(mi):.4f}",
                    "home_cb_balance_sheet_12m_pct": f"{4.0 + math.sin(mi):.4f}",
                    "imf_gov_revenue_gdp": f"{16.0 if eco == 'TW' else 31.0:.4f}",
                    "imf_gov_balance_gdp": f"{-1.0 if eco == 'TW' else -4.0:.4f}",
                    "imf_gov_debt_gdp": f"{35.0 if eco == 'TW' else 95.0:.4f}",
                    "imf_current_account_gdp": f"{10.0 if eco == 'TW' else -2.5:.4f}",
                    "share_issuance_12m": "" if (eco == "US" and mi % 3 == 0) else f"{float(rng.normal(0.01, 0.05)):.4f}",
                })
        res = evaluate_literal_dual_cv_on_view(
            t2_rows, em_rows, None, feature_columns=DEFAULT_JOINT_TW_US_FEATURES,
            tier="tier2", horizon_months=1, cutoff_month="2018-12", market_subset="ALL",
            topologies=("literal_plain_ridge", "literal_gated_linear", "literal_tanh_128", "literal_legacy_3layer"),
            l2_grid=(0.1,), plain_ridge_l2_grid=(10.0,), inner_maxiter=15, outer_maxiter=20,
        )
        self.assertEqual(res["status"], "ok")
        s10 = res["topologies"]["literal_tanh_128"]["splits"]["cs"]["suite10c_is_tw_audit"]
        self.assertIsNotNone(s10)
        self.assertGreater(s10["preprocessed_inputs"]["hgb"]["roc_auc"], 0.90)
        self.assertEqual(len(DEFAULT_US_ADAPTED_FEATURES), 14)

        frozen = fit_frozen_literal_model(t2_rows[:100], topology="literal_plain_ridge")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".git").mkdir()
            locks = root / "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/locks"
            locks.mkdir(parents=True)
            with open(locks / "opening_ledger.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, delimiter="\t")
                w.writerow(["timestamp", "actor", "event_type", "artifact_version", "cutoff_or_scope", "authorized_by_log_entry", "notes"])
                w.writerow(["2026-12-20 00:00:00 +0800", "AI", "STAGE4_CLOSED_ENTER_STAGE5", "v1", "Q1_18", "250", "SIMULATED"])
            for sealed_q in ("Q3_18", "Q1_22", "Q2_18", "Q4_18"):
                with self.assertRaises(LockViolationError):
                    evaluate_frozen_literal_model_on_authorized_quadrant(root, frozen, sealed_q, "h1")
            ok_q = evaluate_frozen_literal_model_on_authorized_quadrant(root, frozen, "Q1_18", "h1")
            self.assertEqual(ok_q["status"], "authorized_ready")

            # Authorize Q4_18 on SIMULATED aligned_locked_test table and verify forward-only Stage 6 scoring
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
            scored = evaluate_frozen_literal_model_on_authorized_quadrant(root, frozen, "Q4_18", "h1")
            self.assertEqual(scored["status"], "ok")
            self.assertEqual(scored["eval_side"], "locked_test_company")
            self.assertEqual(scored["frame_power_label"], "not established for the frame")
            self.assertIsNotNone(scored["pai_secondary_diagnostics"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

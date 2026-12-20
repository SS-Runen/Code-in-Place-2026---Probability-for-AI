"""Model-specific unit tests on SIMULATED fixtures verifying the isolated AI-designed Feature-Selected Causal Sequence Model workspace (`Data analysis/ai_fs_sequence_model/ai_fs_sequence_model.py`), covering exact BPTT/attention analytical Option 2A MLE gradients, strictly causal gap-aware per-company sequencing, fold-internal Suite 10C anti-jurisdiction feature selection, Tier 1 (h = 0) + Tier 2 (h = 1) dual CV with D4c het primary scoring, G1-19 lexicographic (model_complexity -> feature_count) winner selection excluding collection cost, and fail-closed quadrant/horizon seal enforcement.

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

from ai_fs_sequence_model import (
    DEFAULT_ALL_CAUSAL_SHARED_POOL,
    DEFAULT_ALL_TOPOLOGIES,
    DEFAULT_NON_PRICE_SHARED_POOL,
    DEFAULT_US_SEC_ALL_CAUSAL_POOL,
    DEFAULT_US_SEC_NON_PRICE_POOL,
    DEFAULT_VIEWS,
    PRIMARY_SCALE_HEAD,
    build_causal_company_sequences,
    compute_causal_ewma_features,
    compute_model_grading_cost_rank,
    evaluate_ai_model_across_authorized_quadrants,
    evaluate_frozen_sequence_model_on_authorized_quadrant,
    run_self_test as run_ai_self_test,
    validate_ai_candidate_pool,
)
from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS


class TestAIFSSequenceModelWorkspace(unittest.TestCase):
    """Verifies SIMULATED mathematical, causal-sequencing, anti-jurisdiction feature-selection, and seal-enforcement invariants."""

    def test_builtin_simulated_self_test_gru_and_transformer_gradients(self):
        res = run_ai_self_test()
        self.assertEqual(res["status"], "SIMULATED_SELF_TEST_PASSED")
        for key, err in res["grad_max_rel_err"].items():
            self.assertLess(err, 1e-6, f"Gradient error too large on {key}: {err}")

    def test_strict_governance_pool_validation_and_cost_ordering(self):
        p_all = validate_ai_candidate_pool(DEFAULT_ALL_CAUSAL_SHARED_POOL, pooled_cross_market=True)
        p_np = validate_ai_candidate_pool(DEFAULT_NON_PRICE_SHARED_POOL, pooled_cross_market=True, enforce_no_prior_prices=True, enforce_no_price_containing=True)
        p_us_all = validate_ai_candidate_pool(DEFAULT_US_SEC_ALL_CAUSAL_POOL, pooled_cross_market=False)
        p_us_np = validate_ai_candidate_pool(DEFAULT_US_SEC_NON_PRICE_POOL, pooled_cross_market=False, enforce_no_prior_prices=True, enforce_no_price_containing=True)
        self.assertEqual(len(p_all), 17)
        self.assertEqual(len(p_np), 10)
        self.assertEqual(len(p_us_all), 22)
        self.assertEqual(len(p_us_np), 15)
        self.assertEqual(DEFAULT_VIEWS, ("tier1", "h1"))
        self.assertEqual(PRIMARY_SCALE_HEAD, "het_locked_d4c_uses_lag1_w_in_scale_only")
        # Must refuse annual IMF fingerprinting columns, is_TW, and single-market columns
        for bad in (["imf_gov_debt_gdp"], ["home_credit_spread"], ["is_TW"], ["operating_margin"]):
            with self.assertRaises(LockViolationError):
                validate_ai_candidate_pool(bad, pooled_cross_market=True)
        # Must refuse is_TW even in US-only mode
        with self.assertRaises(LockViolationError):
            validate_ai_candidate_pool(["is_TW"], pooled_cross_market=False)
        # Lexicographic (model_complexity -> feature_count), excluding data collection cost
        keys = [compute_model_grading_cost_rank(t, 4) for t in DEFAULT_ALL_TOPOLOGIES]
        self.assertTrue(all(not k["collection_cost_included"] for k in keys))
        for a, b in zip(keys, keys[1:]):
            self.assertLess(tuple(a["lexicographic_key"]), tuple(b["lexicographic_key"]))

    def test_causal_company_sequences_zero_future_leak_and_gap_decay(self):
        np, _, _, _ = _require_scientific_stack()
        # Entity A observed at months 10, 11, 14 (gap of 3 months between 11 and 14); Entity B at month 12
        X = np.array([[1.0], [2.0], [99.0], [3.0]], dtype=np.float64)
        eids = ["SIM_A", "SIM_A", "SIM_B", "SIM_A"]
        months = [10, 11, 12, 14]
        seq = build_causal_company_sequences(X, eids, months, seq_len=3, gap_decay=0.5, np=np)
        # Row 0 (SIM_A, m=10): [pad, pad, 1.0]
        self.assertEqual(seq["M_seq"][0].tolist(), [0.0, 0.0, 1.0])
        self.assertEqual(seq["X_seq"][0, :, 0].tolist(), [0.0, 0.0, 1.0])
        # Row 3 (SIM_A, m=14): [1.0, 2.0, 3.0], zero cross-contamination from SIM_B (99.0), gap decay 0.5**(3-1) = 0.25 at slot 2
        self.assertEqual(seq["X_seq"][3, :, 0].tolist(), [1.0, 2.0, 3.0])
        self.assertAlmostEqual(float(seq["G_seq"][3, 1]), 1.0, places=9)
        self.assertAlmostEqual(float(seq["G_seq"][3, 2]), 0.25, places=9)
        ewma = compute_causal_ewma_features(seq, np=np)
        self.assertEqual(ewma.shape, (4, 3))
        self.assertTrue(np.all(np.isfinite(ewma)))

    def test_end_to_end_tier1_and_h1_feature_selection_sequence_ladder_simulated(self):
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
                em_rows.append({
                    "entity_id": f"SIM_ENT_{idx:03d}",
                    "side": "train_company",
                    "train_cv_fold": str(idx % 5),
                    "sampling_stratum_id": "S02_SIM_TW" if eco == "TW" else "S00_SIM_US",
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
                    row["ecb_ciss_monthly"] = f"{0.15 + 0.08 * math.sin(mi / 4.0):.5f}"
                    row["epu_global_index"] = f"{120.0 + 35.0 * math.cos(mi / 5.0):.4f}"
                    row["home_m2_12m_pct"] = f"{(5.5 if eco == 'TW' else 6.0) + 1.1 * math.sin(mi / 6.0):.4f}"
                    macro_rows.append(row)
            with open(aligned / "macro_monthly_panel.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(MACRO_PANEL_COLUMNS), delimiter="\t")
                w.writeheader()
                w.writerows(macro_rows)

            m_by_k = {(r["economy_iso2"], r["month"]): r for r in macro_rows}
            t1_rows, t2_rows = [], []
            for r_em in em_rows:
                eco = r_em["jurisdiction_exchange"]
                prev_w = 0.16 if eco == "TW" else 0.20
                prev_m = 0.0
                for mi, bm in enumerate(months):
                    mr = m_by_k[(eco, bm)]
                    ciss = float(mr["ecb_ciss_monthly"])
                    bm_val = float(rng.normal(0.8, 0.3))
                    ey_val = float(rng.normal(0.04, 0.06))
                    mcap_val = (2.0e9 if eco == "TW" else 3.5e9) * math.exp(float(rng.normal(0.0, 0.3)))
                    w_val = max(0.02, 0.06 + 0.55 * prev_w + 0.20 * ciss + float(rng.normal(0.0, 0.015)))
                    m_val = -0.15 * prev_m + 0.02 * bm_val + float(rng.normal(0.0, 0.03))
                    base_f = {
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
                        "lag1_w_gap": f"{prev_w:.6f}",
                        "lag1_m_direction": f"{prev_m:.6f}",
                        "real_2025_usd_mcap_fx": f"{mcap_val:.2f}",
                        "book_to_market": f"{bm_val:.6f}",
                        "earnings_yield": "" if (eco == "TW" and ey_val <= 0.0) else f"{ey_val:.6f}",
                        "ecb_ciss_monthly": mr["ecb_ciss_monthly"],
                        "epu_global_index": mr["epu_global_index"],
                        "home_m2_12m_pct": mr["home_m2_12m_pct"],
                        "macro_input_period_end": bm,
                        "fund_input_period_end": bm,
                    }
                    r1 = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                    r1.update(base_f)
                    r1.update({"month": bm, "cutoff_2018_role": "in_cutoff_train_months", "cutoff_2022_role": "in_cutoff_train_months"})
                    t1_rows.append(r1)
                    if mi + 1 < len(months):
                        r2 = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                        r2.update(base_f)
                        r2.update({
                            "buy_month": bm, "horizon_months": "1", "sell_month": months[mi + 1],
                            "cutoff_2018_pair_role": "in_cutoff_train_pair", "cutoff_2022_pair_role": "in_cutoff_train_pair",
                        })
                        t2_rows.append(r2)
                    prev_w, prev_m = w_val, m_val

            with open(aligned / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t")
                w.writeheader(); w.writerows(t1_rows)
            with open(aligned / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t")
                w.writeheader(); w.writerows(t2_rows)

            sim_pool = ("lag1_w_gap", "lag1_m_direction", "book_to_market", "earnings_yield", "ecb_ciss_monthly", "epu_global_index", "home_m2_12m_pct")
            rep = evaluate_ai_model_across_authorized_quadrants(
                root,
                pool_columns=sim_pool,
                views=("tier1", "h1"),
                seq_len=4,
                hidden_dim=4,
                max_selected_features=4,
                inner_maxiter=12,
                outer_maxiter=20,
            )
            self.assertEqual(rep["locked_test_rows_read"], 0)
            self.assertEqual(rep["post_2018_value_rows_read"], 0)
            self.assertEqual(rep["primary_scale_head"], PRIMARY_SCALE_HEAD)
            self.assertTrue(rep["collection_cost_excluded_from_model_grading"])
            self.assertIn(rep["empirical_tabular_nonlinear_winner"][PRIMARY_SCALE_HEAD]["winner_model_id"], ("fs_spline_ridge", "fs_hgb"))
            for vk in ("tier1", "h1"):
                v_out = rep["quadrants"]["Q1_18"][vk]
                self.assertEqual(v_out["status"], "ok")
                self.assertIn(v_out["g1_19_winner_by_split_and_scale"]["tb"][PRIMARY_SCALE_HEAD]["winner_model_id"], DEFAULT_ALL_TOPOLOGIES)
                for topo in DEFAULT_ALL_TOPOLOGIES:
                    for sp_k in ("cs", "tb"):
                        sp_d = v_out["topologies"][topo]["splits"][sp_k]
                        self.assertEqual(sp_d["status"], "ok")
                        self.assertIsNotNone(sp_d["het_minus_homo"])
                        sh_d = sp_d["scale_heads"][PRIMARY_SCALE_HEAD]
                        self.assertEqual(len(sh_d["entity_universe_sha256"]), 64)
                        self.assertEqual(len(sh_d["company_score_vec"]), sp_d["n_companies"])
                        self.assertEqual(len(sh_d["draw_prob_vec"]), sp_d["n_companies"])
                    self.assertIsNotNone(v_out["topologies"][topo]["deciding_min_cs_tb"][PRIMARY_SCALE_HEAD])

            # Verify US-only SEC sibling mode runs cleanly with US-only column (`operating_margin` populated synthetically)
            us_t1, us_t2 = [], []
            for r in t1_rows:
                if r["jurisdiction_exchange"] == "US":
                    rr = dict(r)
                    rr["operating_margin"] = f"{float(rng.normal(0.12, 0.05)):.5f}"
                    us_t1.append(rr)
            for r in t2_rows:
                if r["jurisdiction_exchange"] == "US":
                    rr = dict(r)
                    rr["operating_margin"] = f"{float(rng.normal(0.12, 0.05)):.5f}"
                    us_t2.append(rr)
            with open(aligned / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t")
                w.writeheader(); w.writerows(t1_rows[:-len(us_t1)] + us_t1)
            with open(aligned / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t")
                w.writeheader(); w.writerows(t2_rows[:-len(us_t2)] + us_t2)
            # Re-write strictly preserving TW rows + updated US rows
            tw_t1 = [r for r in t1_rows if r["jurisdiction_exchange"] == "TW"]
            tw_t2 = [r for r in t2_rows if r["jurisdiction_exchange"] == "TW"]
            with open(aligned / "aligned_tier1_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER1_COLUMNS), delimiter="\t")
                w.writeheader(); w.writerows(tw_t1 + us_t1)
            with open(aligned / "aligned_tier2_train.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t")
                w.writeheader(); w.writerows(tw_t2 + us_t2)
            rep_us = evaluate_ai_model_across_authorized_quadrants(
                root,
                pool_columns=("lag1_w_gap", "book_to_market", "operating_margin", "ecb_ciss_monthly"),
                views=("h1",),
                market_subset="US",
                pooled_cross_market=False,
                topologies=("fs_linear_ridge", "fs_spline_ridge", "fs_hgb"),
                seq_len=3,
                hidden_dim=4,
                max_selected_features=3,
                inner_maxiter=10,
                outer_maxiter=15,
            )
            self.assertEqual(rep_us["market_subset"], "US")
            self.assertEqual(rep_us["quadrants"]["Q1_18"]["h1"]["status"], "ok")
            self.assertIsNone(rep_us["quadrants"]["Q1_18"]["h1"]["topologies"]["fs_linear_ridge"]["splits"]["cs"]["scale_heads"][PRIMARY_SCALE_HEAD]["subgroup_ipw_scores"]["tw"])

            # Must strictly refuse sealed quadrant AND excluded horizons (h12/h36/h60)
            with self.assertRaises(LockViolationError):
                evaluate_ai_model_across_authorized_quadrants(root, pool_columns=sim_pool, views=("h1",), score_quadrants_arg="Q3_18")
            with self.assertRaises(ValueError):
                evaluate_ai_model_across_authorized_quadrants(root, pool_columns=sim_pool, views=("h12",))
            for sealed_q in ("Q3_18", "Q1_22", "Q2_18", "Q4_18"):
                with self.assertRaises(LockViolationError):
                    evaluate_frozen_sequence_model_on_authorized_quadrant(root, {"topology": "fs_causal_residual_gru"}, sealed_q, "h1")
            self.assertEqual(evaluate_frozen_sequence_model_on_authorized_quadrant(root, {"topology": "fs_causal_residual_gru"}, "Q1_18", "h1")["status"], "authorized_ready")
            # Fit real SIMULATED frozen AI sequence model (EWMA ridge) and score on authorized Q4_18 with causal warmup isolation
            from ai_fs_sequence_model import fit_frozen_sequence_model
            from core.stage5_locked_mitigation_and_macro_diagnostics import _load_global_month_series
            g_ser = _load_global_month_series(aligned / "macro_monthly_panel.tsv", ("ecb_ciss_monthly",), cutoff_month="2018-12")
            fr_seq = fit_frozen_sequence_model(
                (tw_t2 + us_t2)[:120], {}, g_ser,
                selected_features=("lag1_w_gap", "ecb_ciss_monthly"), cutoff_month="2018-12",
                topology="fs_causal_ewma_ridge", seq_len=3, ridge_l2_lambda=10.0,
            )
            lt_em = [{"entity_id": f"SIM_LT_{i:02d}", "side": "locked_test_company", "train_cv_fold": "", "sampling_stratum_id": "S02_TW" if i < 5 else "S00_US", "jurisdiction_exchange": "TW" if i < 5 else "US"} for i in range(10)]
            em_all = list(em_rows) + lt_em
            lt_t2 = []
            for e in lt_em:
                eco = e["jurisdiction_exchange"]
                b_row = dict((tw_t2 if eco == "TW" else us_t2)[0])
                for m_i in range(1, 6):
                    lt_t2.append({**b_row, "entity_id": e["entity_id"], "side": "locked_test_company", "train_cv_fold": "", "sampling_stratum_id": e["sampling_stratum_id"], "jurisdiction_exchange": eco, "home_economy_iso2": eco, "buy_month": f"2019-{m_i:02d}", "sell_month": f"2019-{m_i+1:02d}", "horizon_months": "1", "cutoff_2018_pair_role": "post_cutoff_future_pair", "target_status": "observed_full_month"})
            with open(locks / "entity_master_v1.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(em_all[0].keys()), delimiter="\t"); w.writeheader(); w.writerows(em_all)
            alt_d = proc / "aligned_locked_test"; alt_d.mkdir()
            with open(alt_d / "aligned_tier2_locked_test.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ALIGNED_TIER2_COLUMNS), delimiter="\t"); w.writeheader(); w.writerows(lt_t2)
            with open(locks / "opening_ledger.tsv", "a", encoding="utf-8", newline="") as fh:
                fh.write("2026-12-20 01:00:00 +0800\tAI\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18\t999\tSIMULATED\n")
            sc_seq = evaluate_frozen_sequence_model_on_authorized_quadrant(root, fr_seq, "Q4_18", "h1")
            self.assertEqual(sc_seq["status"], "ok")
            self.assertEqual(sc_seq["eval_side"], "locked_test_company")
            self.assertEqual(sc_seq["causal_warmup_quadrants_used"], [])
            self.assertIsNotNone(sc_seq["pai_secondary_diagnostics"])


if __name__ == "__main__":
    unittest.main()

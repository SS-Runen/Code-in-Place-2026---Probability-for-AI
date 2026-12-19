"""Unit tests on SIMULATED fixtures verifying the reusable Stage 5 input-feature-to-target correlation ranker (`core/stage5_feature_target_correlation.py`, zero real price reads, zero locked-test access).

Written on 2026-12-19 (Gemini 4 Neon in Google Antigravity). All test arrays, company identifiers, and target distributions in this file are SIMULATED.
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
from core.stage5_feature_target_correlation import (
    classify_aligned_candidate_features,
    run_feature_target_correlation_audit,
    run_self_test as run_corr_self_test,
)
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS


class TestStage5FeatureTargetCorrelation(unittest.TestCase):
    """Verifies SIMULATED mathematical, statistical, preprocessing, and lock invariants for the correlation ranker."""

    def test_builtin_simulated_self_test(self):
        corr_res = run_corr_self_test()
        self.assertEqual(corr_res["status"], "SIMULATED_SELF_TEST_PASSED")
        self.assertEqual(corr_res["tier2_feature_count"], 118)
        self.assertEqual(corr_res["tier1_feature_count"], 119)

    def test_feature_classification_causality_and_locks(self):
        cat_t2 = {m["column"]: m for m in classify_aligned_candidate_features(tier="tier2")}
        self.assertEqual(len(cat_t2), 118)
        self.assertTrue(cat_t2["book_to_market"]["contains_stock_price"])
        self.assertFalse(cat_t2["imf_gov_debt_gdp"]["contains_stock_price"])
        self.assertTrue(cat_t2["imf_gov_debt_gdp"]["cell46_strict_non_price_no_lag_level"])
        self.assertTrue(cat_t2["lag1_w_gap"]["uses_prior_price"])
        self.assertFalse(cat_t2["lag1_w_gap"]["cell46_no_prior_price_clean"])
        self.assertTrue(cat_t2["epu_global_index"]["option_ma_smoothed"])
        self.assertFalse(cat_t2["home_10y_yield"]["option_ma_smoothed"])
        self.assertTrue(cat_t2["sic_code"]["is_categorical_code"])

    def test_end_to_end_correlation_audit_on_simulated_temp_repo(self):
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

            months = [f"{y:04d}-{m:02d}" for y in (2016, 2017) for m in range(1, 13)]
            macro_rows = []
            for eco in ("TW", "US"):
                for mi, ym in enumerate(months):
                    row = {c: "" for c in MACRO_PANEL_COLUMNS}
                    row["economy_iso2"] = eco
                    row["economy_iso3"] = "TWN" if eco == "TW" else "USA"
                    row["currency"] = "TWD" if eco == "TW" else "USD"
                    row["month"] = ym
                    row["imf_gov_debt_gdp"] = f"{(35.0 if eco == 'TW' else 95.0) + 0.3 * mi:.4f}"
                    row["epu_global_index"] = f"{120.0 + 15.0 * math.sin(mi / 3.0):.4f}"
                    macro_rows.append(row)
            with open(aligned / "macro_monthly_panel.tsv", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(MACRO_PANEL_COLUMNS), delimiter="\t")
                w.writeheader()
                w.writerows(macro_rows)

            t1_rows = []
            t2_rows = []
            for r_em in em_rows:
                eco = r_em["jurisdiction_exchange"]
                for mi in range(len(months) - 1):
                    bm = months[mi]
                    sm = months[mi + 1]
                    bm_val = float(rng.normal(1.0, 0.3))
                    m_val = 0.02 * bm_val + float(rng.normal(0.0, 0.04))
                    w_val = max(0.02, (0.16 if eco == "TW" else 0.22) + 0.03 * bm_val + float(rng.normal(0.0, 0.02)))
                    r1 = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                    r1.update({
                        "entity_id": r_em["entity_id"],
                        "jurisdiction_exchange": eco,
                        "home_economy_iso2": eco,
                        "side": "train_company",
                        "train_cv_fold": r_em["train_cv_fold"],
                        "sampling_stratum_id": r_em["sampling_stratum_id"],
                        "month": bm,
                        "cutoff_2018_role": "in_cutoff_train_months",
                        "cutoff_2022_role": "in_cutoff_train_months",
                        "target_status": "observed_full_month",
                        "y_high": f"{m_val + 0.5 * w_val:.6f}",
                        "y_low": f"{m_val - 0.5 * w_val:.6f}",
                        "m_direction": f"{m_val:.6f}",
                        "w_gap": f"{w_val:.6f}",
                        "macro_input_period_end": bm,
                        "fund_input_period_end": bm,
                        "book_to_market": f"{bm_val:.6f}",
                        "imf_gov_debt_gdp": f"{(35.0 if eco == 'TW' else 95.0) + 0.3 * mi:.4f}",
                        "epu_global_index": f"{120.0 + 15.0 * math.sin(mi / 3.0):.4f}",
                    })
                    t1_rows.append(r1)

                    r2 = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                    r2.update({
                        "entity_id": r_em["entity_id"],
                        "jurisdiction_exchange": eco,
                        "home_economy_iso2": eco,
                        "side": "train_company",
                        "train_cv_fold": r_em["train_cv_fold"],
                        "sampling_stratum_id": r_em["sampling_stratum_id"],
                        "buy_month": bm,
                        "horizon_months": "1",
                        "sell_month": sm,
                        "cutoff_2018_pair_role": "in_cutoff_train_pair",
                        "cutoff_2022_pair_role": "in_cutoff_train_pair",
                        "target_status": "observed_full_month",
                        "y_high": f"{m_val + 0.5 * w_val:.6f}",
                        "y_low": f"{m_val - 0.5 * w_val:.6f}",
                        "m_direction": f"{m_val:.6f}",
                        "w_gap": f"{w_val:.6f}",
                        "macro_input_period_end": bm,
                        "fund_input_period_end": bm,
                        "book_to_market": f"{bm_val:.6f}",
                        "imf_gov_debt_gdp": f"{(35.0 if eco == 'TW' else 95.0) + 0.3 * mi:.4f}",
                        "epu_global_index": f"{120.0 + 15.0 * math.sin(mi / 3.0):.4f}",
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

            out_j = proc / "diagnostics" / "sim_corr.json"
            out_t = proc / "diagnostics" / "sim_corr.tsv"
            rep = run_feature_target_correlation_audit(
                root,
                views=("h1",),
                dry_run=False,
                output_json=out_j,
                output_tsv=out_t,
            )
            self.assertEqual(rep["locked_test_rows_read"], 0)
            self.assertEqual(rep["post_2018_value_rows_read"], 0)
            self.assertTrue(out_j.is_file() and out_t.is_file())
            h1 = rep["views"]["h1"]
            self.assertEqual(h1["n_rows"], len(t2_rows))
            by_col = {f["column"]: f for f in h1["features"]}
            bm_prof = by_col["book_to_market"]["forms"]["stage5_locked"]["targets"]["w_gap"]
            self.assertGreater(bm_prof["partial_r_ctrl_is_tw"], 0.20)
            debt_raw = by_col["imf_gov_debt_gdp"]["forms"]["raw"]["targets"]["w_gap"]
            debt_locked = by_col["imf_gov_debt_gdp"]["forms"]["stage5_locked"]["targets"]["w_gap"]
            self.assertGreater(abs(debt_raw["r_with_is_tw"]), 0.90)
            self.assertLess(abs(debt_locked["r_with_is_tw"]), 0.10)


if __name__ == "__main__":
    unittest.main()

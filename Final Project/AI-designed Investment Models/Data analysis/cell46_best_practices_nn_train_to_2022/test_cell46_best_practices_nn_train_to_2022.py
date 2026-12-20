"""SIMULATED unit tests for the separate 2022-12 best-practices Cell 46 NN refit variant workspace."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent
DATA_ANALYSIS_DIR = WORKSPACE_DIR.parent
PIPELINE_DIR = DATA_ANALYSIS_DIR.parent / "Data pipeline"
for _p in (str(WORKSPACE_DIR), str(PIPELINE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cell46_best_practices_nn_train_to_2022 as mod22
from core.locks import LockViolationError


def _make_sim_panel():
    import numpy as np
    rng = np.random.default_rng(20261222)
    rows = []
    em_rows = []
    macro_by_eco = {"TW": {}, "US": {}}
    global_series = {}
    months = [f"{y:04d}-{m:02d}" for y in range(2004, 2023) for m in range(1, 13)]
    macro_by_eco["TW"]["home_m2_12m_pct"] = [(int(ym[:4]) * 12 + int(ym[5:7]), 6.0 + float(rng.normal(0, 1.0))) for ym in months]
    macro_by_eco["US"]["home_m2_12m_pct"] = [(int(ym[:4]) * 12 + int(ym[5:7]), 6.0 + float(rng.normal(0, 1.0))) for ym in months]
    for ci in range(8):
        jx = "TW" if ci < 4 else "US"
        eid = f"ENT_SIM_{ci:03d}"
        em_rows.append({"entity_id": eid, "side": "train_company", "jurisdiction_exchange": jx, "home_economy_iso2": jx, "sampling_stratum_id": "S00"})
        for ym in months[-24:]:
            rows.append({
                "entity_id": eid, "side": "train_company", "jurisdiction_exchange": jx, "home_economy_iso2": jx,
                "month": ym, "buy_month": ym, "sell_month": ym, "target_status": "observed_full_month",
                "m_direction": float(rng.normal(0.0, 0.06)),
                "w_gap": float(abs(rng.normal(0.15, 0.04)) + 0.01),
                "lag1_w_gap": float(abs(rng.normal(0.15, 0.04)) + 0.01),
                "real_2025_usd_mcap_fx": float(10.0 ** rng.uniform(8.0, 10.0)),
                "home_m2_12m_pct": 6.0 + float(rng.normal(0, 1.0)),
                "share_issuance_12m": float(rng.normal(0.01, 0.05)),
                "debt_to_assets": float(np.clip(rng.normal(0.4, 0.1), 0.05, 0.9)),
            })
    return rows, em_rows, macro_by_eco, global_series


class TestCell46BestPracticesTrainTo2022(unittest.TestCase):
    def test_constants_and_distinct_artifact_dir(self):
        self.assertEqual(mod22.MODEL_ID, "cell46_best_practices_nn_train_to_2022")
        self.assertEqual(mod22.TRAIN_QUADRANT, "Q1_22")
        self.assertEqual(mod22.CUTOFF_MONTH, "2022-12")
        self.assertTrue(mod22.IS_REFIT_VARIANT)
        fake_paths = {"processed_dir": Path("/tmp/sim_processed")}
        d22 = mod22.artifact_dir(fake_paths)
        d18 = fake_paths["processed_dir"] / "model_preprocessed" / mod22.BASE_WORKSPACE / "stage6_frozen_train_to_2018"
        self.assertNotEqual(d22, d18)
        self.assertIn("cell46_best_practices_nn_train_to_2022", str(d22))

    def test_refuses_sealed_q1_22_and_wrong_cutoff_and_fixed_features(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".git").mkdir()
            ledger = root / "Final Project" / "AI-designed Investment Models" / "Data Downloads" / "Pipeline data" / "processed" / "locks" / "opening_ledger.tsv"
            ledger.parent.mkdir(parents=True, exist_ok=True)
            ledger.write_text(
                "row_id\ttimestamp_local\tevent_type\tcutoff_or_scope\tartifact_sha256\tactor\tauthorized_by_log_entries\tnotes\n"
                "1\t2026-12-11\tWINDOW_OPENED_Q1_18\tQ1_18\tdeadbeef\tSIM\t1\tSIMULATED Q1_18 open only\n",
                encoding="utf-8",
            )
            with self.assertRaises(LockViolationError):
                mod22.load_training_inputs_train_to_2022(root, variant_or_track="pooled_non_price_shared", view_key="h1")
            with self.assertRaises(ValueError):
                mod22.fit_frozen_train_to_2022(root, variant_or_track="pooled_non_price_shared", view_key="h1", selected_features=("home_m2_12m_pct",))
            with self.assertRaises(ValueError):
                mod22.predict_frozen_train_to_2022({"cutoff_month": "2018-12"}, [])
            with self.assertRaises(ValueError):
                mod22.score_frozen_train_to_2022({"cutoff_month": "2018-12"}, [], [])

    def test_simulated_dry_run_and_extrapolation_z_and_model_id_stamp(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = mod22.main(["--dry-run"])
        self.assertEqual(rc, 0)
        doc = json.loads(buf.getvalue())
        self.assertEqual(doc["model_id"], mod22.MODEL_ID)
        self.assertEqual(doc["cutoff_month"], "2022-12")
        self.assertFalse(doc["q1_22_authorized"])
        self.assertEqual(doc["requests_sent"], 0)
        self.assertNotIn("/home/", buf.getvalue())

        rows, em_rows, macro_by_eco, global_series = _make_sim_panel()
        tr_rows = [r for r in rows if r["month"] <= "2022-06"]
        ev_rows = [r for r in rows if r["month"] > "2022-06"]
        ev_rows[0] = dict(ev_rows[0], home_m2_12m_pct=95.0)
        frozen = mod22._base.fit_frozen_best_practices_model(
            tr_rows, macro_by_eco, global_series,
            selected_features=("home_m2_12m_pct", "share_issuance_12m"),
            pool_columns=("home_m2_12m_pct", "share_issuance_12m"),
            cutoff_month="2022-12", pooled_cross_market=True, topology="bp_fs_plain_ridge",
            hparam_selection="fixed", l2_weight_decay=1.0, outer_maxiter=20, is_refit_variant=True,
        )
        frozen["model_id"] = mod22.MODEL_ID
        pred = mod22.predict_frozen_train_to_2022(frozen, ev_rows)
        self.assertIn("X_extrap_z_te", pred)
        self.assertGreater(float(abs(pred["X_extrap_z_te"][0, 0])), 3.0)
        self.assertGreater(float(abs(pred["X_extrap_z_te"][0, 0])), 5.0 * float(abs(pred["X_metrics_te"][0, 0])))
        scored = mod22.score_frozen_train_to_2022(frozen, ev_rows, em_rows, eval_quadrant="Q4_22", view_key="h1", include_pai_diagnostics=False)
        self.assertEqual(scored["model_id"], mod22.MODEL_ID)
        self.assertTrue(scored["is_refit_variant"])
        self.assertGreater(scored["w5_2004_extrapolation_audit"]["home_m2_12m_pct"]["max_abs_z"], 3.0)


if __name__ == "__main__":
    unittest.main()

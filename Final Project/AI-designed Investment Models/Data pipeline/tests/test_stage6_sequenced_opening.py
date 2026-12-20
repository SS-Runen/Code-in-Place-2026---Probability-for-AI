"""SIMULATED unit tests for Stage 6 model adapters, sequenced opening S1..S8, cutoff isolation, privacy stripping, and CLI dispatch."""
import contextlib
import csv
import hashlib
import io
import json
import math
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

PIPELINE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = PIPELINE_DIR.parents[2]
DATA_ANALYSIS_DIR = PIPELINE_DIR.parent / "Data analysis"
for _p in (str(PIPELINE_DIR), str(DATA_ANALYSIS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from core.calibration_diagnostics import _require_scientific_stack
from core.locks import LockViolationError
from core.paths import build_project_paths
import run_data_pipeline as cli
from stages import stage6_model_adapters as real_adapters
from stages import stage6_sequenced_opening as seq
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS


def _write_tsv(path, cols, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cols), delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def _row_keys_sha(rows):
    h = hashlib.sha256()
    for i, r in enumerate(rows):
        line = f"{r.get('entity_id') or ''}|{r.get('month') or ''}|{r.get('sell_month') or ''}"
        h.update((line if i == 0 else "\n" + line).encode("utf-8"))
    return h.hexdigest()


def _make_fake_adapters(code_rel_path):
    """Returns a lightweight picklable-free in-process SIMULATED adapter honoring Entry 316 cutoff-distinct dirs & model_ids."""
    np, _, _, _ = _require_scientific_stack()

    def _artifact_dir(paths, entry, *, train_cutoff_month):
        ws = entry["workspace"]
        if train_cutoff_month == "2018-12":
            return Path(paths["processed_dir"]) / "model_preprocessed" / ws / "stage6_frozen_train_to_2018"
        return Path(paths["processed_dir"]) / "model_preprocessed" / f"{ws}_train_to_2022" / "stage6_frozen_train_to_2022"

    def _load_rows(repo_root, entry, *, view_key, train_quadrant):
        paths = build_project_paths(Path(repo_root))
        from stages.stage6_locked_test import load_authorized_stage6_quadrant_rows
        rows, _ = load_authorized_stage6_quadrant_rows(paths, train_quadrant, view_key)
        rows = _filter_rows(entry, rows)
        return {"train_rows": rows, "train_row_keys_sha256": _row_keys_sha(rows)}

    def _filter_rows(entry, rows):
        if entry["market_subset"] == "US":
            return [r for r in rows if r.get("jurisdiction_exchange") == "US"]
        return list(rows)

    def _fit(repo_root, entry, *, view_key, train_quadrant, is_refit_variant, fit_parameters):
        del fit_parameters
        loaded = _load_rows(repo_root, entry, view_key=view_key, train_quadrant=train_quadrant)
        tr = loaded["train_rows"]
        n = len(tr)
        cutoff = "2018-12" if train_quadrant == "Q1_18" else "2022-12"
        model_id = f"{entry['workspace']}_train_to_2022" if is_refit_variant else entry["workspace"]
        m_tr = np.array([float(r["m_direction"]) for r in tr], dtype=np.float64)
        w_tr = np.array([float(r["w_gap"]) for r in tr], dtype=np.float64)
        bias_m = float(np.mean(m_tr))
        bias_z = float(np.mean(np.log(np.maximum(w_tr, 1e-4))))
        cal_idx = np.arange(n, dtype=np.int64)
        return {
            "model_id": model_id,
            "is_refit_variant": bool(is_refit_variant),
            "feature_columns": ["sim_f1", "sim_f2"],
            "bias_m": bias_m,
            "bias_z": bias_z,
            "train_rows_ref": tr,
            "cal_rows_ref": tr,
            "cal_idx": cal_idx,
            "train_row_keys_sha256": loaded["train_row_keys_sha256"],
            "cutoff_month": cutoff,
            "best_hparams": {"l2": 1.0},
            "n_params": 4,
            "fixed_m_df": 6.0,
            "calibration_row_coverage": 1.0,
            "hparam_selection_mode": "inner_cv",
            "inner_cv_kind": "tb",
            "cal_r_m": m_tr - bias_m,
            "cal_r_z_pos": np.log(np.maximum(w_tr, 1e-4)) - bias_z,
            "cal_pos_mask": w_tr > 0.0,
            "cal_w_tr": w_tr,
            "cal_m_tr": m_tr,
        }

    def _predict_train(entry, model, *, view_key):
        del entry, view_key
        n = len(model["train_rows_ref"])
        return {
            "pred_m": np.full(n, model["bias_m"], dtype=np.float64),
            "pred_z": np.full(n, model["bias_z"], dtype=np.float64),
        }

    def _score(entry, model, eval_rows, entity_master_rows, *, causal_context_rows, eval_label, view_key, feasible_pool_overrides, option3b_overrides, tw_test_subset, result_entry_id, complexity_rank, is_refit_variant):
        del causal_context_rows
        np, sp_stats, _, _ = _require_scientific_stack()
        from stages.stage6_locked_test import build_frozen_scale_covariate_matrices, score_frozen_predictions_stage6
        n = len(eval_rows)
        pm = np.full(n, model["bias_m"] + (0.002 if is_refit_variant else 0.0), dtype=np.float64)
        pz = np.full(n, model["bias_z"] - (0.01 if is_refit_variant else 0.0), dtype=np.float64)
        Sd_c, Sd_e, Sm_c, Sm_e = build_frozen_scale_covariate_matrices(model["cal_rows_ref"], eval_rows, np, sp_stats)
        return score_frozen_predictions_stage6(
            entry_id=result_entry_id, model_id=model["model_id"], topology=entry["topology"],
            complexity_rank=complexity_rank, n_params=4, df_eff=4.0, feature_names=("sim_f1", "sim_f2"),
            train_cutoff_month=model["cutoff_month"], eval_quadrant=eval_label, view_key=view_key,
            eval_rows=eval_rows, entity_master_rows=entity_master_rows, pred_m=pm, pred_z=pz,
            cal_r_m=model["cal_r_m"], cal_r_z_pos=model["cal_r_z_pos"], cal_pos_mask=model["cal_pos_mask"],
            cal_w_tr=model["cal_w_tr"], cal_m_tr=model["cal_m_tr"], fixed_m_df=6.0,
            S_d4c_cal=Sd_c, S_d4c_te=Sd_e, S_mcap_cal=Sm_c, S_mcap_te=Sm_e,
            feasible_pool_overrides=feasible_pool_overrides, option3b_overrides=option3b_overrides,
            tw_test_subset=tw_test_subset, is_refit_variant=bool(is_refit_variant),
            include_pai_diagnostics=True, seed=20261220,
        )

    def _code_files(repo_root):
        del repo_root
        return [code_rel_path]

    return types.SimpleNamespace(
        fit_entry_on_training_quadrant=_fit,
        load_training_rows_for_entry=_load_rows,
        predict_training_rows=_predict_train,
        filter_rows_to_entry_market=_filter_rows,
        score_entry_on_rows=_score,
        artifact_dir_for_entry=_artifact_dir,
        code_files_to_freeze=_code_files,
    )


def _setup_sim_repo(root):
    import numpy as np
    rng = np.random.default_rng(20261225)
    (root / ".git").mkdir(parents=True, exist_ok=True)
    paths = build_project_paths(root)
    locks = paths["processed_dir"] / "locks"
    aligned = paths["processed_dir"] / "aligned_base"
    aligned_lt = paths["processed_dir"] / "aligned_locked_test"
    pipe = paths["pipeline_dir"]
    core = pipe / "core"
    stages = pipe / "stages"
    snap = pipe / "Replication snapshots"
    for d in (locks, aligned, aligned_lt, core, stages, snap):
        d.mkdir(parents=True, exist_ok=True)

    (core / "__init__.py").write_text("", encoding="utf-8")
    (stages / "__init__.py").write_text("", encoding="utf-8")
    (pipe / "run_data_pipeline.py").write_text("# SIMULATED\n", encoding="utf-8")
    (pipe / "gate1_parameters_v3.json").write_text(json.dumps({
        "s05_option3a_train_pool_overrides": {"S02_TW": {"n_side_pool": 6}},
        "s05_option3a_locked_test_pool_overrides": {"S02_TW": {"n_side_pool": 6}},
    }), encoding="utf-8")
    (pipe / "gate1_parameters_v5.json").write_text(json.dumps({"schema": "SIM"}), encoding="utf-8")
    (pipe / "d02_preregistration_v2.json").write_text(json.dumps({"schema": "SIM"}), encoding="utf-8")
    code_rel = "Final Project/AI-designed Investment Models/Data analysis/sim_model.py"
    code_file = root / code_rel
    code_file.parent.mkdir(parents=True, exist_ok=True)
    code_file.write_text("# SIMULATED model v1\n", encoding="utf-8")

    # Minimal log file containing entries 318 and 321
    log_p = paths["project_dir"] / seq.LOG_FILE_NAME
    log_p.write_text(
        "| Entry | Time | Who | Type | Scope | Summary | Asked | Refs |\n"
        "| - | - | - | - | - | - | - | - |\n"
        "| 318 | 2026-12-20 | Student | decided | locked test set | SIMULATED roster lock | | |\n"
        "| 321 | 2026-12-20 | Student | decided | locked test set | SIMULATED amendment | | |\n",
        encoding="utf-8",
    )

    # Opening ledger starting at Q1_18 open only
    ledger = locks / "opening_ledger.tsv"
    ledger.write_text(
        "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
        "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tSIMULATED\n",
        encoding="utf-8",
    )

    # Entity master: 12 train (6 TW, 6 US) + 12 locked_test (6 TW, 6 US) so some months have >= 5 companies and some < 5
    em = []
    for side, pref in (("train_company", "SIM_TR"), ("locked_test_company", "SIM_LT")):
        for i in range(12):
            jx = "TW" if i < 6 else "US"
            em.append({
                "entity_id": f"{pref}_{i:02d}", "side": side,
                "train_cv_fold": str(i % 5) if side == "train_company" else "",
                "sampling_stratum_id": "S02_TW" if jx == "TW" else "S00_US",
                "jurisdiction_exchange": jx, "primary_symbol": f"{pref}{i}", "all_symbols": f"{pref}{i}",
                "sec_cik": "", "ipo_date": "2010-01-01", "delisting_date": "", "active_or_delisted": "active", "home_economy_iso2": jx,
            })
    _write_tsv(locks / "entity_master_v1.tsv", list(em[0].keys()), em)
    _write_tsv(locks / "stage4_test_side_sample_v1.tsv", ["entity_id", "jurisdiction_exchange"], [
        {"entity_id": r["entity_id"], "jurisdiction_exchange": r["jurisdiction_exchange"]}
        for r in em if r["side"] == "locked_test_company" and r["jurisdiction_exchange"] == "TW"
    ][:5])

    months = ["2018-07", "2018-08", "2018-09", "2018-10", "2018-11", "2018-12", "2019-01", "2019-02", "2023-01", "2023-02"]
    for side, out_dir, suf in (("train_company", aligned, "train"), ("locked_test_company", aligned_lt, "locked_test")):
        t1_rows, t2_rows = [], []
        cos = [r for r in em if r["side"] == side]
        for ym in months:
            sub_cos = cos[:3] if ym == "2019-02" else cos  # 3 companies (< 5) tests month masking in summary!
            for r in sub_cos:
                mv = float(rng.normal(0.0, 0.05))
                wv = float(max(0.04, abs(rng.normal(0.16, 0.04))))
                c18 = "in_cutoff_train_months" if ym <= "2018-12" else "future_post_cutoff_months"
                c22 = "in_cutoff_train_months" if ym <= "2022-12" else "future_post_cutoff_months"
                p18 = "in_cutoff_train_pair" if ym <= "2018-12" else "post_cutoff_future_pair"
                p22 = "in_cutoff_train_pair" if ym <= "2022-12" else "post_cutoff_future_pair"
                base = {c: "" for c in ALIGNED_TIER1_COLUMNS}
                base.update({
                    "entity_id": r["entity_id"], "side": side, "jurisdiction_exchange": r["jurisdiction_exchange"],
                    "home_economy_iso2": r["home_economy_iso2"], "sampling_stratum_id": r["sampling_stratum_id"],
                    "month": ym, "target_status": "observed_full_month",
                    "cutoff_2018_role": c18, "cutoff_2022_role": c22,
                    "m_direction": f"{mv:.6f}", "w_gap": f"{wv:.6f}", "lag1_w_gap": f"{max(0.04, wv):.6f}",
                    "real_2025_usd_mcap_fx": "1000000000.0",
                })
                t1_rows.append(base)
                t2 = {c: "" for c in ALIGNED_TIER2_COLUMNS}
                t2.update({
                    "entity_id": r["entity_id"], "side": side, "jurisdiction_exchange": r["jurisdiction_exchange"],
                    "home_economy_iso2": r["home_economy_iso2"], "sampling_stratum_id": r["sampling_stratum_id"],
                    "buy_month": ym, "sell_month": ym, "horizon_months": "1", "target_status": "observed_full_month",
                    "cutoff_2018_pair_role": p18, "cutoff_2022_pair_role": p22,
                    "m_direction": f"{mv:.6f}", "w_gap": f"{wv:.6f}", "lag1_w_gap": f"{max(0.04, wv):.6f}",
                    "real_2025_usd_mcap_fx": "1000000000.0",
                })
                t2_rows.append(t2)
        _write_tsv(out_dir / f"aligned_tier1_{suf}.tsv", ALIGNED_TIER1_COLUMNS, t1_rows)
        _write_tsv(out_dir / f"aligned_tier2_{suf}.tsv", ALIGNED_TIER2_COLUMNS, t2_rows)
    return paths, code_file, code_rel


class TestStage6ModelAdaptersAndSequencedOpening(unittest.TestCase):
    def test_real_adapters_contract_and_distinct_dirs_and_sealed_q1_22(self):
        for fn in seq.REQUIRED_ADAPTER_FUNCTIONS:
            self.assertTrue(callable(getattr(real_adapters, fn, None)), msg=f"Missing {fn}")
        paths = build_project_paths(REPO_ROOT)
        self.assertTrue(seq.assert_artifact_dirs_differ_by_cutoff(paths, real_adapters))
        files = real_adapters.code_files_to_freeze(REPO_ROOT)
        self.assertEqual(len(files), 6)
        self.assertTrue(all(not f.endswith("test_.py") and "/test_" not in f for f in files))
        self.assertTrue(all((REPO_ROOT / f).is_file() for f in files))
        self.assertEqual(len(real_adapters.filter_rows_to_entry_market({"market_subset": "US"}, [{"jurisdiction_exchange": "TW"}, {"jurisdiction_exchange": "US"}])), 1)
        with self.assertRaises(LockViolationError):
            real_adapters.load_training_rows_for_entry(REPO_ROOT, seq.STAGE6_ROSTER_V1[0], view_key="h1", train_quadrant="Q1_22")

    def test_cli_dispatch_dry_run_stage6_sequenced_and_tw_details(self):
        buf1 = io.StringIO()
        with contextlib.redirect_stdout(buf1):
            rc1 = cli.main(["--segments", "score-locked-test", "--stage", "stage6-sequenced", "--stage6-action", "status", "--dry-run"], repo_root=REPO_ROOT)
        self.assertEqual(rc1, 0)
        self.assertIn("next_step\tS1_OPEN_Q2_18", buf1.getvalue())
        self.assertIn("requests_sent\t0", buf1.getvalue())
        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2):
            rc2 = cli.main(["--segments", "score-locked-test", "--stage", "stage6-tw-details", "--dry-run", "--max-requests", "2000"], repo_root=REPO_ROOT)
        self.assertEqual(rc2, 0)
        self.assertIn("requests_sent\t0", buf2.getvalue())

    def test_full_simulated_sequenced_opening_lifecycle(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            paths, code_file, code_rel = _setup_sim_repo(root)
            adapters = _make_fake_adapters(code_rel)
            clean_git = lambda _r, rels: {"git_commit": "0" * 40, "paths_not_tracked_or_modified": []}
            dirty_git = lambda _r, rels: {"git_commit": "0" * 40, "paths_not_tracked_or_modified": list(rels[:1])}
            fake_align = lambda p, c, a: {"status": "ok", "aligned_sim": True}
            fetch_calls = []

            def partial_fetch(p, c, a):
                fetch_calls.append("partial")
                return {"requests_sent": 1, "fetched": 1, "retained": 1, "errors": 0, "remaining": 2, "stop_reason": "max_requests"}

            def done_fetch(p, c, a):
                fetch_calls.append("done")
                return {"requests_sent": 2, "fetched": 2, "retained": 2, "errors": 0, "remaining": 0, "stop_reason": ""}

            def _run(cfg, **kw):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = seq.run_open_and_score_stage6(paths, cfg, ["--segments", "score-locked-test"], adapters=adapters, **kw)
                return rc, buf.getvalue()

            # 1. Dirty git must refuse freeze
            rc, _ = _run({"stage6_action": "freeze", "authorized_by_log_entries": "318"}, git_state_fn=dirty_git)
            self.assertEqual(rc, 2)

            # 2. Clean freeze -> record-freeze
            rc, out_txt = _run({"stage6_action": "freeze", "authorized_by_log_entries": "318"}, git_state_fn=clean_git)
            self.assertEqual(rc, 0, msg=out_txt)
            rc, out_txt = _run({"stage6_action": "record-freeze", "authorized_by_log_entries": "318"}, git_state_fn=clean_git)
            self.assertEqual(rc, 0, msg=out_txt)

            # 3. Out-of-order S2 before S1 refused (exit 2)
            rc, _ = _run({"stage6_action": "step", "stage6_step": "S2_OPEN_Q4_18", "authorized_by_log_entries": "318"}, git_state_fn=clean_git)
            self.assertEqual(rc, 2)

            # 4. S1 resumable fetch: first call remaining=2 -> exit 1; second call remaining=0 -> exit 0
            def _fetch_res_partial(p, c, a, **kw):
                fetch_calls.append("partial")
                return {"status": "partial", "requests_sent": 1, "fetched": 1, "retained": 1, "errors": 0, "remaining": 2, "stop_reason": "max_requests"}

            def _fetch_res_done(p, c, a, **kw):
                fetch_calls.append("done")
                return {"status": "complete", "requests_sent": 2, "fetched": 2, "retained": 2, "errors": 0, "remaining": 0, "stop_reason": ""}

            with mock.patch.object(seq.s6, "_load_lock_s05_override", return_value={"S02_TW": {"n_side_pool": 6}}):
                with mock.patch.object(seq.s6fetch, "run_fetch_locked_test_tw_corporate_action_details", side_effect=_fetch_res_partial):
                    rc, out_txt = _run({"stage6_action": "step", "stage6_step": "S1_OPEN_Q2_18", "authorized_by_log_entries": "318"}, align_fn=fake_align, git_state_fn=clean_git)
                self.assertEqual(rc, 1, msg=out_txt)
                with mock.patch.object(seq.s6fetch, "run_fetch_locked_test_tw_corporate_action_details", side_effect=_fetch_res_done):
                    rc, out_txt = _run({"stage6_action": "step", "stage6_step": "S1_OPEN_Q2_18", "authorized_by_log_entries": "318"}, align_fn=fake_align, git_state_fn=clean_git)
                self.assertEqual(rc, 0, msg=out_txt)

                # 5. Code drift after S1 must refuse S2 until amend-freeze
                code_file.write_text("# SIMULATED model v2\n", encoding="utf-8")
                rc, _ = _run({"stage6_action": "step", "stage6_step": "S2_OPEN_Q4_18", "authorized_by_log_entries": "318"}, git_state_fn=clean_git)
                self.assertEqual(rc, 2)
                rc, _ = _run({"stage6_action": "amend-freeze", "stage6_amend_reason": "SIMULATED doc/comment update", "authorized_by_log_entries": "321"}, git_state_fn=clean_git)
                self.assertEqual(rc, 0)

                # 6. Run S2..S8 strictly in sequence
                for st in seq.STAGE6_SEQUENCE_PLAN_V1[1:]:
                    rc, out_txt = _run({"stage6_action": "step", "stage6_step": st["step_id"], "authorized_by_log_entries": "318"}, git_state_fn=clean_git)
                    self.assertEqual(rc, 0, msg=f"{st['step_id']} failed:\n{out_txt}")

            # 7. Verify ledger row count (1 header + 1 initial + 1 lock_v1 + 1 amend_v2 + 7 opening steps; S4 writes 0 rows!)
            ledger_lines = (paths["processed_dir"] / "locks" / "opening_ledger.tsv").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(ledger_lines), 1 + 1 + 1 + 1 + 7)

            # 8. Verify privacy stripping, <5 company month masking, distinct 2022-vs-2018 model_ids, and S7/S8 hash parity
            s7_sum_p = seq.tracked_summary_path(paths, "S7_OPEN_Q4_22")
            s7_sum = json.loads(s7_sum_p.read_text(encoding="utf-8"))
            s7_txt = s7_sum_p.read_text(encoding="utf-8")
            self.assertFalse(seq._has_forbidden_dict_key(s7_sum, seq.COMPANY_KEYED_KEY_NAMES))
            self.assertIn("company_score_vec", s7_sum["results"][0]["scale_heads"][seq.PRIMARY_SCALE_HEAD]["head_keys_not_copied"])
            self.assertNotIn("/home/", s7_txt)
            self.assertTrue(all(r["result_scalars"]["model_id"].endswith("_train_to_2022") for r in s7_sum["results"] if r["status"] == "ok"))
            self.assertTrue(len(s7_sum["comparisons_2022_variant_vs_2018_model"]) > 0)
            self.assertTrue(all(c["status"] == "ok" and c["row_key_hashes_equal"] for c in s7_sum["comparisons_2022_variant_vs_2018_model"]))

            s2_sum = json.loads(seq.tracked_summary_path(paths, "S2_OPEN_Q4_18").read_text(encoding="utf-8"))
            ms = s2_sum["results"][0]["scale_heads"][seq.PRIMARY_SCALE_HEAD]["month_series"]
            self.assertGreaterEqual(ms["n_months_with_values_removed"], 1)  # 2019-02 had 3 < 5 companies

            # Verify hash chain integrity end-to-end
            state = seq.describe_sequence_state(paths)
            self.assertIsNone(state["next_step_id"])
            self.assertTrue(all(s["state"] == "complete_verified" for s in state["steps"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)

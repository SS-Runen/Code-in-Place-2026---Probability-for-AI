"""Runs open-Q1_18 PAI (W1-W6) pre-opening diagnostics, CRPS accuracy audit, inner-CV tb-vs-cs check, and isolated temp Stage 6 S1..S8 dress rehearsal without touching any seal.

Written on 2026-12-20 for Stage 6 pre-opening readiness (Entry 314(4a), Entry 318,
and Entry 320(1)). Strictly reads open `Q1_18` (`<= 2018-12`, `train_company` only)
via the ledger-gated open loader. Zero reads of `2019-2026` value rows, zero reads
of `locked_test_company` files, zero HTTP requests, and zero edits to the real
`opening_ledger.tsv`.
"""
import argparse
import concurrent.futures
import contextlib
import csv
import datetime
import io
import json
import math
import multiprocessing
import sys
import tempfile
from pathlib import Path
from unittest import mock

DATA_ANALYSIS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = DATA_ANALYSIS_DIR.parent
PIPELINE_DIR = PROJECT_DIR / "Data pipeline"
REPO_ROOT = PROJECT_DIR.parents[1]

for _p in (str(DATA_ANALYSIS_DIR), str(PIPELINE_DIR)):
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
for _ws in (
    "cell46_abnormal_gated_nn",
    "cell46_best_practices_nn",
    "ai_fs_sequence_model",
    "cell46_abnormal_gated_nn_train_to_2022",
    "cell46_best_practices_nn_train_to_2022",
    "ai_fs_sequence_model_train_to_2022",
):
    _wsd = DATA_ANALYSIS_DIR / _ws
    if _wsd.is_dir() and str(_wsd) not in sys.path:
        sys.path.insert(0, str(_wsd))

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.paths import build_project_paths, find_repo_root
from core.stage5_cross_hazard_interaction_diagnostics import (
    _month_to_int,
    _precompute_view_cv_context,
    load_precutoff_macro_series_by_economy,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    _load_authorized_open_views_and_suite5,
    inspect_authorized_open_quadrants,
    parse_score_quadrants_arg,
)
from core.stage5_locked_mitigation_and_macro_diagnostics import _build_scale_cov_matrices
from core.stage5_mitigation_selection_and_window_diagnostics import _prepare_fixed_and_causal_window_stats
from core.stage5_nonlinear_mitigation_diagnostics import (
    compute_fast_pit_coverages_50_90_95,
    score_option2a_predictions_both_scales,
)
from stages import stage3_align as s3a
from stages import stage6_locked_test as s6
from stages import stage6_model_adapters as real_adapters
from stages import stage6_sequenced_opening as seq

MAX_PARITY_TOLERANCE = 0.015
TB_VS_CS_ENTRIES = (
    "cell46::joint_tw_us_primary::cell46_tanh_128",
    "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear",
    "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge",
    "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru",
)
INNER_TRAIN_CUTOFF = "2015-12"


def _write_tsv(path, cols, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cols), delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _load_reference_tb_scores(paths):
    comp_path = paths["pipeline_dir"] / "Replication snapshots" / "stage5_q1_18_model_comparison_summary.json"
    doc = json.loads(comp_path.read_text(encoding="utf-8"))
    ref = {}
    for g_key, g_doc in doc["groups"].items():
        for vk in ("tier1", "h1"):
            for r in g_doc[vk]["leaderboard_sorted_by_min_cs_tb_d4c_het"]:
                ek = r["entry_id"]
                tb = r["splits"]["tb"]
                ref[(ek, vk)] = {
                    "group": g_key,
                    "tb_het": float(tb["scale_heads"][s6.PRIMARY_SCALE_HEAD]["ipw_score"]),
                    "tb_homo": float(tb["scale_heads"][s6.COMPANION_SCALE_HEAD]["ipw_score"]),
                    "null_het": float(tb["scale_heads"][s6.PRIMARY_SCALE_HEAD]["null_base_ipw_score"]),
                    "null_homo": float(tb["scale_heads"][s6.COMPANION_SCALE_HEAD]["null_base_ipw_score"]),
                }
    return ref


def _load_saved_fold_meta(paths, entry, view_key):
    ws = entry["workspace"]
    vt = entry["variant_or_track"]
    topo = entry["topology"]
    mp = paths["processed_dir"] / "model_preprocessed" / ws
    if ws == "cell46_abnormal_gated_nn":
        doc = json.loads((mp / "cell46_comparable_variants_q1_18.json").read_text(encoding="utf-8"))
        return doc["variants"][vt]["quadrants"]["Q1_18"][view_key]["topologies"][topo]["splits"]["tb"]["fold_hparams"]
    if ws == "cell46_best_practices_nn":
        doc = json.loads((mp / "cell46_best_practices_all_tracks_q1_18.json").read_text(encoding="utf-8"))
        return doc["tracks"][vt]["quadrants"]["Q1_18"][view_key]["topologies"][topo]["splits"]["tb"]["fold_meta"]
    doc = json.loads((mp / "ai_fs_sequence_all_tracks_q1_18.json").read_text(encoding="utf-8"))
    return doc["tracks"][vt]["quadrants"]["Q1_18"][view_key]["topologies"][topo]["splits"]["tb"]["fold_details"]


def _assoc_stats(u, v, *, seed, np, sp_stats):
    non_const = (float(np.std(u)) > 1e-12 and float(np.std(v)) > 1e-12)
    pr = float(np.corrcoef(u, v)[0, 1]) if non_const else None
    sr_o = sp_stats.spearmanr(u, v).statistic if non_const else None
    sr = float(sr_o) if (sr_o is not None and math.isfinite(float(sr_o))) else None
    dc = s6._compute_distance_corr_bounded(u, v, seed=seed, max_n=s6.MAX_DCOR_SUBSAMPLE, np=np)
    return {
        "pearson_r": pr,
        "spearman_rho": sr,
        "distance_corr": dc,
        "dcor_subsampled": bool(u.size > s6.MAX_DCOR_SUBSAMPLE),
    }


def _compute_crps_quadrature_check(std_err, sig_m, nu_m, *, np, sp_stats):
    """Measures Student-t CRPS midpoint-quantile approximation error for 64-pt and 128-pt vs 2048-pt reference. Pure function."""
    se_a = np.asarray(std_err, dtype=np.float64).ravel()
    sm_a = np.asarray(sig_m, dtype=np.float64).ravel()
    if se_a.size > 4096:
        idx = np.linspace(0, se_a.size - 1, 4096, dtype=np.int64)
        se_a = se_a[idx]
        sm_a = sm_a[idx]

    def _per_row_crps(n_q):
        u_g = (np.arange(n_q, dtype=np.float64) + 0.5) / float(n_q)
        q_s = np.sort(sp_stats.t.ppf(u_g, df=float(nu_m)))
        idx_w = 2.0 * np.arange(1, n_q + 1, dtype=np.float64) - float(n_q) - 1.0
        hp = float(np.sum(idx_w * q_s)) / float(n_q * n_q)
        out = np.empty(se_a.size, dtype=np.float64)
        for s0 in range(0, int(se_a.size), 512):
            ec = se_a[s0 : s0 + 512]
            t1 = np.mean(np.abs(q_s[None, :] - ec[:, None]), axis=1)
            out[s0 : s0 + 512] = sm_a[s0 : s0 + 512] * (t1 - hp)
        return out

    c64 = _per_row_crps(64)
    c128 = _per_row_crps(128)
    c2048 = _per_row_crps(2048)
    return {
        "n_rows_sampled": int(se_a.size),
        "df_used": float(nu_m),
        "crps_mean_64": float(np.mean(c64)),
        "crps_mean_128": float(np.mean(c128)),
        "crps_mean_2048": float(np.mean(c2048)),
        "abs_mean_diff_64_vs_2048": float(abs(np.mean(c64) - np.mean(c2048))),
        "abs_mean_diff_128_vs_2048": float(abs(np.mean(c128) - np.mean(c2048))),
        "max_row_abs_diff_64_vs_2048": float(np.max(np.abs(c64 - c2048))),
        "max_row_abs_diff_128_vs_2048": float(np.max(np.abs(c128 - c2048))),
    }


def _replay_one_entry_view_task(task):
    repo_root, entry, view_key, ref_entry = task
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    ws = entry["workspace"]
    vt = entry["variant_or_track"]
    topo = entry["topology"]
    tier = "tier1" if view_key == "tier1" else "tier2"
    horizon_months = 0 if view_key == "tier1" else 1
    cutoff = "2018-12"
    fp_ov = s6._load_lock_s05_override(paths["pipeline_dir"], "train_company")
    fold_saved = _load_saved_fold_meta(paths, entry, view_key)

    real_adapters._ensure_import_paths(root)
    import importlib
    base_mod = importlib.import_module(ws)

    if ws == "cell46_abnormal_gated_nn":
        loaded = base_mod.load_cell46_training_inputs_of_authorized_quadrant(root, variant_name=vt, view_key=view_key, train_quadrant="Q1_18")
        cols = loaded["fit_keyword_arguments"]["feature_columns"]
        pooled_eff = loaded["fit_keyword_arguments"]["pooled_cross_market"]
        loss_mode = loaded["fit_keyword_arguments"]["loss_mode"]
        gate_input_mode = loaded["fit_keyword_arguments"]["gate_input_mode"]
        tail_mode = loaded["fit_keyword_arguments"]["tail_mode"]
        seed_base = 20261219
        inner_maxiter, outer_maxiter = 35, 200
    elif ws == "cell46_best_practices_nn":
        loaded = base_mod.load_best_practices_training_inputs_of_authorized_quadrant(root, track_name=vt, view_key=view_key, train_quadrant="Q1_18")
        cols = loaded["fit_keyword_arguments"]["pool_columns"]
        pooled_eff = loaded["fit_keyword_arguments"]["pooled_cross_market"]
        npp = loaded["fit_keyword_arguments"]["enforce_no_prior_prices"]
        npc = loaded["fit_keyword_arguments"]["enforce_no_price_containing"]
        seed_base = 20261220
        inner_maxiter, outer_maxiter = 35, 150
    else:
        loaded = base_mod.load_sequence_training_inputs_of_authorized_quadrant(root, track_name=vt, view_key=view_key, train_quadrant="Q1_18")
        cols = loaded["fit_keyword_arguments"]["pool_columns"]
        pooled_eff = loaded["fit_keyword_arguments"]["pooled_cross_market"]
        npp = loaded["fit_keyword_arguments"]["enforce_no_prior_prices"]
        npc = loaded["fit_keyword_arguments"]["enforce_no_price_containing"]
        seed_base = 20261219
        inner_maxiter, outer_maxiter = 60, 150

    rows = loaded["train_rows"]
    em_rows = loaded["entity_master_rows"]
    macro_by_eco = loaded["macro_series_by_eco"]
    global_series = loaded["global_series_by_col"]
    macro_set = set(s3a.MACRO_PANEL_COLUMNS) - set(base_mod.NON_FEATURE_ALIGNED_COLS)
    wm_cols = tuple(c for c in cols if c in macro_set and c not in base_mod.GLOBAL_MACRO_COLS)

    ctx = _precompute_view_cv_context(
        rows, em_rows, fp_ov, macro_by_eco,
        tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=cols, np=np,
    )
    sp = ctx["splits"]["tb"]
    dp = ctx["dp"]
    m_arr, w_arr, is_tw_arr, parsed = ctx["m_arr"], ctx["w_arr"], ctx["is_tw_arr"], ctx["parsed_cols"]
    mk = "month" if tier == "tier1" else "buy_month"
    sk = "month" if tier == "tier1" else "sell_month"
    buy_i = np.array([_month_to_int(str(r[mk])) for r in rows], dtype=np.int64)
    sell_i = np.array([_month_to_int(str(r[sk])) for r in rows], dtype=np.int64)
    eids_all = [str(r["entity_id"]) for r in rows]
    cos_sorted = sorted(sp["base_company_means"])
    n_cos = sp["n_companies"]
    cnt, wn = sp["sp_co_counts"], sp["sp_w_norm"]
    co_is_tw_map = {}
    for r in rows:
        cid = str(r["entity_id"])
        if cid not in co_is_tw_map:
            co_is_tw_map[cid] = 1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0
    co_tw_v = np.array([co_is_tw_map.get(c, 0.0) for c in cos_sorted], dtype=np.float64)
    tww, usw = wn * co_tw_v, wn * (1.0 - co_tw_v)

    oof_rows = []
    het_j_all, het_m_all, het_w_all = [], [], []
    homo_j_all, homo_m_all, homo_w_all = [], [], []
    base_het_m_all, base_het_w_all = [], []
    pm_all, pz_all, m_all, w_all, is_tw_all_o, rw_all = [], [], [], [], [], []
    eids_o = []
    sig_m_het_all, sig_z_het_all, pit_m_het_all, pit_w_het_all, pos_all = [], [], [], [], []
    sig_m_homo_all, sig_z_homo_all, pit_m_homo_all, pit_w_homo_all = [], [], [], []
    w_med_all, w_mean_het_all, w_mean_homo_all = [], [], []
    nu_m_list, n_params_list = [], []
    acc_het = np.zeros(n_cos, dtype=np.float64)
    acc_homo = np.zeros(n_cos, dtype=np.float64)
    acc_null_het = np.zeros(n_cos, dtype=np.float64)

    for fi, f_prep in enumerate(sp["folds"]):
        tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
        tr_r, te_r = [rows[int(k)] for k in tr_i], [rows[int(k)] for k in te_i]
        m_tr, w_tr, m_te, w_te = m_arr[tr_i], w_arr[tr_i], m_arr[te_i], w_arr[te_i]
        ex_m = {int(sell_i[int(k)]) for k in te_i} if tier == "tier1" else None
        ex_lo, ex_hi = (None, None) if tier == "tier1" else (int(np.min(buy_i[te_i])), int(np.max(sell_i[te_i])))
        wp = _prepare_fixed_and_causal_window_stats(
            macro_by_eco, wm_cols, cutoff_month=cutoff,
            exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_m,
        )
        Sd_tr, Sd_te = _build_scale_cov_matrices(parsed, tr_i, te_i, tr_r, te_r, np, sp_stats)
        in_sp = base_mod._build_inner_cv_splits(tr_r, w_tr, "tb", min_train_rows=12, np=np)
        fm = fold_saved[fi]

        if ws == "cell46_abnormal_gated_nn":
            pre_f = base_mod.prepare_locked_fold_feature_matrices(
                cols, tr_r, te_r, win_prep=wp, global_series_by_col=global_series,
                cutoff_month=cutoff, exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_m,
                pooled_cross_market=pooled_eff, enforce_no_prior_prices=True, enforce_no_price_containing=False,
                enforce_no_multi_period_changes=False, np=np, sp_stats=sp_stats,
            )
            hp = fm["hparams"]
            fit_res = base_mod.fit_predict_candidate_fold_with_inner_cv(
                pre_f, tr_r, m_tr, w_tr, cv_kind="tb", fixed_m_df=f_prep["fold_df"],
                topology=topo, loss_mode=loss_mode, gate_input_mode=gate_input_mode, tail_mode=tail_mode,
                tau_p_grid=(float(hp["tau_p"]),), tau_frac_grid=(float(hp["tau_frac"]),), l2_grid=(float(hp["l2_weight_decay"]),),
                inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, seed=seed_base + fi * 17,
                np=np, sp_stats=sp_stats, sp_opt=sp_opt,
            )
            pm_te, pz_te = fit_res["pred_m_te"], fit_res["pred_z_te"]
            ci, rmc, pc, rzc = fit_res["cal_idx"], fit_res["r_m_cal"], fit_res["pos_cal_mask"], fit_res["r_z_cal_pos"]
            n_par = int(fm.get("n_params", 0))
        elif ws == "cell46_best_practices_nn":
            sel_cols = list(fm["selected_features"])
            blocks = base_mod.prepare_locked_pool_blocks_with_tail_z(
                sel_cols, tr_r, te_r, win_prep=wp, global_series_by_col=global_series,
                cutoff_month=cutoff, exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_m,
                pooled_cross_market=pooled_eff, enforce_no_prior_prices=npp, enforce_no_price_containing=npc,
                np=np, sp_stats=sp_stats,
            )
            sel_ok = [c for c in sel_cols if c in blocks]
            if sel_ok:
                Xm_tr = np.column_stack([blocks[c]["m_tr"] for c in sel_ok])
                Xm_te = np.column_stack([blocks[c]["m_te"] for c in sel_ok])
                Om_tr = np.column_stack([blocks[c]["obs_tr"] for c in sel_ok])
                Om_te = np.column_stack([blocks[c]["obs_te"] for c in sel_ok])
                Xt_tr = np.column_stack([blocks[c]["tz_tr"] for c in sel_ok])
                Xt_te = np.column_stack([blocks[c]["tz_te"] for c in sel_ok])
                fl_tr = [blocks[c]["f_tr"] for c in sel_ok if blocks[c]["f_tr"].shape[1] > 0]
                fl_te = [blocks[c]["f_te"] for c in sel_ok if blocks[c]["f_te"].shape[1] > 0]
                Xf_tr = np.concatenate(fl_tr, axis=1) if fl_tr else np.zeros((len(tr_r), 0), dtype=np.float64)
                Xf_te = np.concatenate(fl_te, axis=1) if fl_te else np.zeros((len(te_r), 0), dtype=np.float64)
                ne_tr = next((blocks[c]["ne_skip_tr"] for c in sel_ok if blocks[c]["ne_skip_tr"] is not None), None)
                ne_te = next((blocks[c]["ne_skip_te"] for c in sel_ok if blocks[c]["ne_skip_te"] is not None), None)
            else:
                Xm_tr = np.zeros((len(tr_r), 0), dtype=np.float64)
                Xm_te = np.zeros((len(te_r), 0), dtype=np.float64)
                Om_tr = np.zeros((len(tr_r), 0), dtype=bool)
                Om_te = np.zeros((len(te_r), 0), dtype=bool)
                Xt_tr = np.zeros((len(tr_r), 0), dtype=np.float64)
                Xt_te = np.zeros((len(te_r), 0), dtype=np.float64)
                Xf_tr = np.zeros((len(tr_r), 0), dtype=np.float64)
                Xf_te = np.zeros((len(te_r), 0), dtype=np.float64)
                ne_tr = ne_te = None
            sel = {
                "selected_features": sel_ok,
                "X_metrics_tr": Xm_tr, "X_metrics_te": Xm_te,
                "obs_mask_tr": Om_tr, "obs_mask_te": Om_te,
                "X_tail_tr": Xt_tr, "X_tail_te": Xt_te,
                "X_flags_tr": Xf_tr, "X_flags_te": Xf_te,
                "X_all_tr": np.concatenate([Xm_tr, Xf_tr], axis=1) if Xf_tr.shape[1] > 0 else Xm_tr,
                "X_all_te": np.concatenate([Xm_te, Xf_te], axis=1) if Xf_te.shape[1] > 0 else Xm_te,
                "ne_skip_tr": ne_tr, "ne_skip_te": ne_te,
            }
            hp = fm["hparams"]
            fit_res = base_mod.fit_predict_bp_fold_with_inner_cv(
                sel, m_tr, w_tr, in_sp, Sd_tr, topology=topo, fixed_m_df=f_prep["fold_df"],
                tau_p_grid=(float(hp["tau_p"]),), tau_frac_grid=(float(hp["tau_frac"]),),
                l2_grid=(float(hp["l2_weight_decay"]),), ridge_l2_grid=(float(hp["l2_weight_decay"]),),
                inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, inner_seed=seed_base, outer_seed=seed_base + fi * 17,
                compute_attribution=False, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
            )
            pm_te, pz_te = fit_res["pred_m_te"], fit_res["pred_z_te"]
            ci, rmc, pc, rzc = fit_res["cal_idx"], fit_res["r_m_cal"], fit_res["pos_cal_mask"], fit_res["r_z_cal_pos"]
            n_par = int(fit_res["n_params"])
        else:
            sel_cols = list(fm["selected_features"])
            blocks = base_mod.prepare_locked_pool_matrices(
                sel_cols, tr_r, te_r, win_prep=wp, global_series_by_col=global_series,
                cutoff_month=cutoff, exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_m,
                pooled_cross_market=pooled_eff, allow_suite10c_annual_imf=False,
                enforce_no_prior_prices=npp, enforce_no_price_containing=npc, np=np, sp_stats=sp_stats,
            )
            sel_ok = [c for c in sel_cols if c in blocks]
            X_tr_m = np.concatenate([blocks[c]["X_tr"] for c in sel_ok], axis=1) if sel_ok else np.zeros((len(tr_r), 0), dtype=np.float64)
            X_te_m = np.concatenate([blocks[c]["X_te"] for c in sel_ok], axis=1) if sel_ok else np.zeros((len(te_r), 0), dtype=np.float64)
            ne_tr = next((blocks[c]["ne_skip_tr"] for c in sel_ok if blocks[c]["ne_skip_tr"] is not None), None)
            ne_te = next((blocks[c]["ne_skip_te"] for c in sel_ok if blocks[c]["ne_skip_te"] is not None), None)
            tr_eids = [str(r["entity_id"]) for r in tr_r]
            te_eids = [str(r["entity_id"]) for r in te_r]
            tr_ms = [_month_to_int(str(r[mk])) for r in tr_r]
            te_ms = [_month_to_int(str(r[mk])) for r in te_r]
            seq_tr = base_mod.build_causal_company_sequences(X_tr_m, tr_eids, tr_ms, seq_len=base_mod.DEFAULT_SEQ_LEN, gap_decay=base_mod.DEFAULT_GAP_DECAY, np=np)
            seq_te = base_mod.build_causal_company_sequences(
                X_te_m, te_eids, te_ms, seq_len=base_mod.DEFAULT_SEQ_LEN, gap_decay=base_mod.DEFAULT_GAP_DECAY,
                history_X=X_tr_m, history_entity_ids=tr_eids, history_month_ints=tr_ms,
                history_max_allowed_month_int=min(te_ms) - 1, np=np,
            )
            sel = {
                "selected_features": sel_ok,
                "X_tr": X_tr_m, "X_te": X_te_m,
                "subnames": [nm for c in sel_ok for nm in blocks[c]["subnames"]],
                "ne_skip_tr": ne_tr, "ne_skip_te": ne_te,
            }
            l2_v = float(fm["l2_weight_decay"])
            fit_res = base_mod.fit_predict_sequence_fold_with_inner_cv(
                sel, m_tr, w_tr, in_sp, Sd_tr, topology=topo, cv_kind="tb", fixed_m_df=f_prep["fold_df"],
                tr_eids=tr_eids, tr_months=tr_ms, seq_tr=seq_tr, seq_te=seq_te,
                ewma_tr=base_mod.compute_causal_ewma_features(seq_tr, np=np),
                ewma_te=base_mod.compute_causal_ewma_features(seq_te, np=np),
                seq_len=base_mod.DEFAULT_SEQ_LEN, gap_decay=base_mod.DEFAULT_GAP_DECAY, hidden_dim=base_mod.DEFAULT_HIDDEN_DIM,
                ridge_l2_grid=(l2_v,), seq_l2_grid=(l2_v,),
                inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, inner_seed=seed_base, outer_seed=seed_base + fi * 19,
                compute_attribution=False, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
            )
            pm_te, pz_te = fit_res["pred_m_te"], fit_res["pred_z_te"]
            ci, rmc, pc, rzc = fit_res["cal_idx"], fit_res["r_m_cal"], fit_res["pos_cal_mask"], fit_res["r_z_cal_pos"]
            n_par = int(fit_res["n_params"])

        sc_m = score_option2a_predictions_both_scales(
            rmc, rzc, Sd_tr[ci], pc, w_tr, pm_te, pz_te, Sd_te, m_te, w_te,
            fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
        )
        # Constant-mean null baseline on exact same outer fold training targets
        null_mu_m = float(np.mean(m_tr))
        pos_tr_f = w_tr > 0.0
        null_mu_z = float(np.mean(np.log(w_tr[pos_tr_f]))) if np.any(pos_tr_f) else 0.0
        sc_n = score_option2a_predictions_both_scales(
            m_tr - null_mu_m,
            np.log(w_tr[pos_tr_f]) - null_mu_z if np.any(pos_tr_f) else np.zeros(0, dtype=np.float64),
            Sd_tr, pos_tr_f, w_tr,
            np.full(len(te_i), null_mu_m, dtype=np.float64),
            np.full(len(te_i), null_mu_z, dtype=np.float64),
            Sd_te, m_te, w_te,
            fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
        )
        si = f_prep["sp_te_co_idx"]
        acc_het += np.bincount(si, weights=sc_m["het_joint_log10"], minlength=n_cos)
        acc_homo += np.bincount(si, weights=sc_m["homo_joint_log10"], minlength=n_cos)
        acc_null_het += np.bincount(si, weights=sc_n["het_joint_log10"], minlength=n_cos)

        het_j_all.append(sc_m["het_joint_log10"])
        het_m_all.append(sc_m["het_m_log10"])
        het_w_all.append(sc_m["het_w_log10"])
        homo_j_all.append(sc_m["homo_joint_log10"])
        homo_m_all.append(sc_m["homo_m_log10"])
        homo_w_all.append(sc_m["homo_w_log10"])
        base_het_m_all.append(sc_n["het_m_log10"])
        base_het_w_all.append(sc_n["het_w_log10"])
        pm_all.append(pm_te)
        pz_all.append(pz_te)
        m_all.append(m_te)
        w_all.append(w_te)
        is_tw_all_o.append(is_tw_arr[te_i])
        eids_o.extend(eids_all[int(k)] for k in te_i)
        rw_all.append(wn[si] / cnt[si])
        sig_m_het_all.append(np.sqrt(np.maximum(sc_m["var_m_het"], 1e-12)))
        sig_z_het_all.append(np.sqrt(np.maximum(sc_m["var_z_het"], 1e-12)))
        pit_m_het_all.append(sc_m["pit_m_het"])
        if np.any(sc_m["pos_te_mask"]):
            pit_w_het_all.append(sc_m["pit_w_het"])
        sig_m_homo_all.append(np.full(len(te_i), math.sqrt(max(float(sc_m["var_m_homo"]), 1e-12)), dtype=np.float64))
        sig_z_homo_all.append(np.full(len(te_i), math.sqrt(max(float(sc_m["var_z_homo"]), 1e-12)), dtype=np.float64))
        pit_m_homo_all.append(sc_m["pit_m_homo"])
        if np.any(sc_m["pos_te_mask"]):
            pit_w_homo_all.append(sc_m["pit_w_homo"])
        pos_all.append(sc_m["pos_te_mask"])
        w_med_all.append(sc_m["pred_w_med"])
        w_mean_het_all.append(sc_m["pred_w_mean_het"])
        w_mean_homo_all.append(sc_m["pred_w_mean_homo"])
        nu_m_list.append(float(f_prep["fold_df"]))
        n_params_list.append(n_par)

    cj_het = acc_het / cnt
    cj_homo = acc_homo / cnt
    ipw_het = float(np.sum(wn * cj_het))
    ipw_homo = float(np.sum(wn * cj_homo))
    parity_diff = ipw_het - ref_entry["tb_het"]

    # Build combined OOF sc_out dict matching compute_pai_secondary_diagnostics
    pos_cat = np.concatenate(pos_all)
    m_cat = np.concatenate(m_all)
    w_cat = np.concatenate(w_all)
    pm_cat = np.concatenate(pm_all)
    pz_cat = np.concatenate(pz_all)
    sm_het_cat = np.concatenate(sig_m_het_all)
    sz_het_cat = np.concatenate(sig_z_het_all)
    sm_homo_cat = np.concatenate(sig_m_homo_all)
    sz_homo_cat = np.concatenate(sig_z_homo_all)
    rw_cat = np.concatenate(rw_all)
    is_tw_cat = np.concatenate(is_tw_all_o)
    pit_m_het_cat = np.concatenate(pit_m_het_all)
    pit_w_het_cat = np.concatenate(pit_w_het_all) if pit_w_het_all else np.zeros(0, dtype=np.float64)
    pit_m_homo_cat = np.concatenate(pit_m_homo_all)
    pit_w_homo_cat = np.concatenate(pit_w_homo_all) if pit_w_homo_all else np.zeros(0, dtype=np.float64)

    sc_cat = {
        "pos_te_mask": pos_cat,
        "nu_m": float(np.mean(nu_m_list)),
        "var_m_het": sm_het_cat ** 2,
        "var_z_het": sz_het_cat ** 2,
        "het_joint_log10": np.concatenate(het_j_all),
        "het_m_log10": np.concatenate(het_m_all),
        "het_w_log10": np.concatenate(het_w_all),
        "pit_m_het": pit_m_het_cat,
        "pit_w_het": pit_w_het_cat,
        "pred_w_med": np.concatenate(w_med_all),
    }
    cal_pit_het = compute_fast_pit_coverages_50_90_95(
        pit_m_het_cat, is_tw_cat,
        pit_w_het_cat if pit_w_het_cat.size > 0 else None,
        is_tw_cat[pos_cat] if pit_w_het_cat.size > 0 else None,
        np,
    )
    cj_null_het = acc_null_het / cnt
    sub_d = {
        "tw": float((np.sum(tww * cj_het) - np.sum(tww * cj_null_het)) / np.sum(tww)) if np.sum(tww) > 1e-12 else None,
        "us": float((np.sum(usw * cj_het) - np.sum(usw * cj_null_het)) / np.sum(usw)) if np.sum(usw) > 1e-12 else None,
    }
    pai = s6.compute_pai_secondary_diagnostics(
        sc_out=sc_cat,
        base_m_log10_het=np.concatenate(base_het_m_all),
        base_w_log10_het=np.concatenate(base_het_w_all),
        m_te=m_cat, w_te=w_cat, pred_m=pm_cat, pred_z=pz_cat,
        is_tw_arr=is_tw_cat, entity_ids=eids_o, co_weights_by_row=rw_cat,
        complexity_rank=entry["complexity_rank"],
        n_params=int(round(float(np.mean(n_params_list)))),
        df_eff=float(np.mean(n_params_list)),
        train_ipw_score=None,
        eval_ipw_score=ipw_het,
        subgroup_delta_vs_null=sub_d,
        cal_pit_het=cal_pit_het,
        seed=20261220, np=np, sp_stats=sp_stats,
    )
    # Also compute homo_no_lag residual independence side-by-side per Entry 314(4a)
    homo_indep = {"n_pos": int(np.sum(pos_cat)), "r_m_vs_r_z": None, "abs_r_m_vs_r_z": None}
    if int(np.sum(pos_cat)) >= 5:
        rm_h = (m_cat[pos_cat] - pm_cat[pos_cat]) / sm_homo_cat[pos_cat]
        rz_h = (np.log(w_cat[pos_cat]) - pz_cat[pos_cat]) / sz_homo_cat[pos_cat]
        homo_indep["r_m_vs_r_z"] = _assoc_stats(rm_h, rz_h, seed=20261220, np=np, sp_stats=sp_stats)
        homo_indep["abs_r_m_vs_r_z"] = _assoc_stats(np.abs(rm_h), rz_h, seed=20261220, np=np, sp_stats=sp_stats)
    pai["w1_conditional_independence_homo_no_lag"] = homo_indep
    pai["w2_w6_full_distribution_calibration"]["pit_m_homo_no_lag"] = s6._compute_pit_ks_and_ece(pit_m_homo_cat, np)
    pai["w2_w6_full_distribution_calibration"]["pit_w_pos_homo_no_lag"] = s6._compute_pit_ks_and_ece(pit_w_homo_cat, np) if pit_w_homo_cat.size > 0 else None

    crps_check = None
    if entry["entry_key"] in (
        "cell46::joint_tw_us_primary::cell46_tanh_128",
        "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru",
    ):
        crps_check = _compute_crps_quadrature_check(np.abs(m_cat - pm_cat) / sm_het_cat, sm_het_cat, float(np.mean(nu_m_list)), np=np, sp_stats=sp_stats)

    return {
        "entry_key": entry["entry_key"],
        "group": entry["group"],
        "origin": entry["origin"],
        "input_rule": entry["input_rule"],
        "view": view_key,
        "n_rows_oof": int(m_cat.size),
        "n_companies": int(n_cos),
        "replay_tb_het_ipw": ipw_het,
        "reference_tb_het_ipw": ref_entry["tb_het"],
        "parity_diff_het": parity_diff,
        "parity_within_tol": bool(abs(parity_diff) <= MAX_PARITY_TOLERANCE),
        "replay_tb_homo_ipw": ipw_homo,
        "reference_tb_homo_ipw": ref_entry["tb_homo"],
        "parity_diff_homo": ipw_homo - ref_entry["tb_homo"],
        "pai_secondary_diagnostics": pai,
        "crps_quadrature_check": crps_check,
    }


def _compute_g1_25_diagnostic7(paths):
    ev_p = paths["pipeline_dir"] / "Replication snapshots" / "stage5_evaluate_value_summary.json"
    ev = json.loads(ev_p.read_text(encoding="utf-8"))
    rows = ev["g1_25_pretest_prior_scorecard"]["rows"]
    out = {"brier_score": None, "brier_omitted_reason": "Student declined pre-test probability guesses (Decision Log Entry 314(4b))"}
    for mode, pred_fn in (
        ("h1_only_het_bh", lambda r: (r["student_prior_g1_25"] == "Yes", r["h1_verdict_het_bh"] == "Gain shown")),
        ("h1_only_homo_bh", lambda r: (r["student_prior_g1_25"] == "Yes", r["h1_verdict_homo_bh"] == "Gain shown")),
        ("any_active_view_het_bh", lambda r: (r["student_prior_g1_25"] == "Yes", (r["tier1_verdict_het_bh"] == "Gain shown") or (r["h1_verdict_het_bh"] == "Gain shown"))),
        ("any_active_view_homo_bh", lambda r: (r["student_prior_g1_25"] == "Yes", (r["tier1_verdict_homo_bh"] == "Gain shown") or (r["h1_verdict_homo_bh"] == "Gain shown"))),
    ):
        ys = [pred_fn(r)[1] for r in rows]
        yp = [pred_fn(r)[0] for r in rows]
        out[mode] = s6.evaluate_pretest_judgment_metrics(ys, yp, y_prob=None)
    return out


def _run_tb_vs_cs_inner_cv_check(repo_root, paths):
    """Compares inner_cv_kind='tb' vs 'cs' strictly inside open Q1_18 h1 (<=2015-12 train -> 2016-01..2018-12 forward holdout)."""
    import importlib
    real_adapters._ensure_import_paths(repo_root)
    fp_ov = s6._load_lock_s05_override(paths["pipeline_dir"], "train_company")
    by_key = {e["entry_key"]: e for e in seq.STAGE6_ROSTER_V1}
    results = []
    for ek in TB_VS_CS_ENTRIES:
        entry = by_key[ek]
        ws = entry["workspace"]
        vt = entry["variant_or_track"]
        topo = entry["topology"]
        base_mod = importlib.import_module(ws)
        fit_cfg = seq.STAGE6_FIT_PARAMETERS_V1[ws]
        if ws == "cell46_abnormal_gated_nn":
            loaded = base_mod.load_cell46_training_inputs_of_authorized_quadrant(repo_root, variant_name=vt, view_key="h1", train_quadrant="Q1_18")
        elif ws == "cell46_best_practices_nn":
            loaded = base_mod.load_best_practices_training_inputs_of_authorized_quadrant(repo_root, track_name=vt, view_key="h1", train_quadrant="Q1_18")
        else:
            loaded = base_mod.load_sequence_training_inputs_of_authorized_quadrant(repo_root, track_name=vt, view_key="h1", train_quadrant="Q1_18")
        all_rows = loaded["train_rows"]
        em_rows = loaded["entity_master_rows"]
        tr_rows = [r for r in all_rows if str(r.get("sell_month") or "") <= INNER_TRAIN_CUTOFF]
        ho_rows = [r for r in all_rows if str(r.get("buy_month") or "") > INNER_TRAIN_CUTOFF]
        # Refilter macro series strictly to <= INNER_TRAIN_CUTOFF so 2016-2018 macro never leaks into 2015-12 scaler
        macro_path = paths["processed_dir"] / "aligned_base" / "macro_monthly_panel.tsv"
        macro_set = set(s3a.MACRO_PANEL_COLUMNS) - set(base_mod.NON_FEATURE_ALIGNED_COLS)
        cols = loaded["fit_keyword_arguments"].get("feature_columns") or loaded["fit_keyword_arguments"].get("pool_columns")
        wm_cols = tuple(c for c in cols if c in macro_set and c not in base_mod.GLOBAL_MACRO_COLS)
        gm_cols = tuple(c for c in cols if c in base_mod.GLOBAL_MACRO_COLS)
        macro_15 = load_precutoff_macro_series_by_economy(macro_path, cutoff_month=INNER_TRAIN_CUTOFF, columns=wm_cols) if wm_cols else {}
        global_15 = base_mod._load_global_month_series(macro_path, gm_cols, cutoff_month=INNER_TRAIN_CUTOFF) if gm_cols else {}
        by_kind = {}
        for kind in ("tb", "cs"):
            if ws == "cell46_abnormal_gated_nn":
                fm = base_mod.fit_frozen_cell46_model(
                    tr_rows, macro_15, global_15, cutoff_month=INNER_TRAIN_CUTOFF, **loaded["fit_keyword_arguments"],
                    topology=topo, hparam_selection="inner_cv", inner_cv_kind=kind,
                    inner_maxiter=fit_cfg["inner_maxiter"], outer_maxiter=fit_cfg["outer_maxiter"], seed=fit_cfg["seed"],
                )
                sc = base_mod.score_frozen_cell46_model_on_rows(
                    fm, ho_rows, em_rows, eval_quadrant="Q1_18_holdout_2016_2018", view_key="h1",
                    feasible_pool_overrides=fp_ov, include_pai_diagnostics=False, entry_id=f"{ek}::inner_{kind}", complexity_rank=entry["complexity_rank"],
                )
            elif ws == "cell46_best_practices_nn":
                fm = base_mod.fit_frozen_best_practices_model(
                    tr_rows, macro_15, global_15, cutoff_month=INNER_TRAIN_CUTOFF, **loaded["fit_keyword_arguments"],
                    topology=topo, hparam_selection="inner_cv", inner_cv_kind=kind,
                    inner_maxiter=fit_cfg["inner_maxiter"], outer_maxiter=fit_cfg["outer_maxiter"], seed=fit_cfg["seed"],
                )
                sc = base_mod.score_frozen_best_practices_model_on_rows(
                    fm, ho_rows, em_rows, eval_quadrant="Q1_18_holdout_2016_2018", view_key="h1",
                    feasible_pool_overrides=fp_ov, include_pai_diagnostics=False, entry_id=f"{ek}::inner_{kind}", complexity_rank=entry["complexity_rank"],
                )
            else:
                fm = base_mod.fit_frozen_sequence_model(
                    tr_rows, macro_15, global_15, cutoff_month=INNER_TRAIN_CUTOFF, **loaded["fit_keyword_arguments"],
                    topology=topo, hparam_selection="inner_cv", inner_cv_kind=kind,
                    inner_maxiter=fit_cfg["inner_maxiter"], outer_maxiter=fit_cfg["outer_maxiter"], seed=fit_cfg["seed"],
                )
                sc = base_mod.score_frozen_sequence_model_on_rows(
                    fm, ho_rows, em_rows, causal_context_rows=tr_rows, eval_quadrant="Q1_18_holdout_2016_2018", view_key="h1",
                    feasible_pool_overrides=fp_ov, include_pai_diagnostics=False, entry_id=f"{ek}::inner_{kind}", complexity_rank=entry["complexity_rank"],
                )
            feats = fm.get("selected_features") or fm.get("feature_columns") or []
            by_kind[kind] = {
                "n_train_rows": len(tr_rows),
                "n_holdout_rows": len(ho_rows),
                "holdout_het_ipw": sc["scale_heads"][s6.PRIMARY_SCALE_HEAD]["ipw_score_option3a"],
                "holdout_homo_ipw": sc["scale_heads"][s6.COMPANION_SCALE_HEAD]["ipw_score_option3a"],
                "holdout_delta_vs_null_het": sc["scale_heads"][s6.PRIMARY_SCALE_HEAD]["delta_vs_null_ref"],
                "best_hparams": seq.to_json_safe(fm.get("best_hparams")),
                "selected_features": list(feats),
                "n_params": int(fm.get("n_params", 0)),
                "calibration_row_coverage": float(fm.get("calibration_row_coverage", 0.0)),
                "inner_cv_best_score": seq.to_json_safe(fm.get("inner_cv_best_score")),
            }
        results.append({
            "entry_key": ek,
            "tb": by_kind["tb"],
            "cs": by_kind["cs"],
            "tb_minus_cs_holdout_het_ipw": by_kind["tb"]["holdout_het_ipw"] - by_kind["cs"]["holdout_het_ipw"],
            "tb_minus_cs_holdout_homo_ipw": by_kind["tb"]["holdout_homo_ipw"] - by_kind["cs"]["holdout_homo_ipw"],
        })
    return results


def run_pai_q1_18(repo_root, max_workers=4, reuse_tb_vs_cs=None):
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    ledger = inspect_authorized_open_quadrants(paths["processed_dir"] / "locks" / "opening_ledger.tsv")
    if "Q1_18" not in ledger["authorized_open"]:
        raise RuntimeError("Q1_18 must be open in opening_ledger.tsv")
    ref = _load_reference_tb_scores(paths)
    tasks = [
        (str(root), dict(entry), vk, ref[(entry["entry_key"], vk)])
        for entry in seq.STAGE6_ROSTER_V1
        for vk in seq.STAGE6_VIEWS_V1
    ]
    nw = max(1, min(4, int(max_workers)))
    if nw == 1:
        entry_results = [_replay_one_entry_view_task(t) for t in tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=nw, mp_context=multiprocessing.get_context("spawn")) as pool:
            entry_results = list(pool.map(_replay_one_entry_view_task, tasks))
    max_abs_diff = max(abs(r["parity_diff_het"]) for r in entry_results)
    all_ok = all(r["parity_within_tol"] for r in entry_results)
    diag7 = _compute_g1_25_diagnostic7(paths)
    tb_vs_cs = reuse_tb_vs_cs if reuse_tb_vs_cs is not None else _run_tb_vs_cs_inner_cv_check(root, paths)
    return {
        "schema_version": "stage6_preopening_pai_q1_18_v1",
        "authorized_open": list(ledger["authorized_open"]),
        "authorized_locked_test": list(ledger["authorized_locked_test"]),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "requests_sent": 0,
        "parity_tolerance": MAX_PARITY_TOLERANCE,
        "max_abs_parity_diff_het": max_abs_diff,
        "all_entries_within_parity_tol": all_ok,
        "roster_entries_pai": entry_results,
        "diagnostic_7_g1_25_pretest_judgment": diag7,
        "inner_cv_kind_tb_vs_cs_q1_18_h1": tb_vs_cs,
    }


def _shift_ym(ym, delta_months):
    if not ym or len(ym) < 7 or ym[4] != "-":
        return ym
    y, m = int(ym[:4]), int(ym[5:7])
    total = y * 12 + (m - 1) + int(delta_months)
    ny, nm = divmod(total, 12)
    return f"{ny:04d}-{nm + 1:02d}"


def run_rehearsal(repo_root, workers=4):
    """Runs the real Stage 6 state machine + adapters + 3 base + 3 2022-12 wrappers inside an isolated temp repo built solely from open Q1_18 data."""
    root = find_repo_root(repo_root)
    paths_real = build_project_paths(root)
    locks_real = paths_real["processed_dir"] / "locks"
    aligned_real = paths_real["processed_dir"] / "aligned_base"
    ledger_real = inspect_authorized_open_quadrants(locks_real / "opening_ledger.tsv")
    selected_q = parse_score_quadrants_arg("Q1_18", ledger_real["authorized_open"])
    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_real / "entity_master_v1.tsv",
        tier1_path=aligned_real / "aligned_tier1_train.tsv",
        tier2_path=aligned_real / "aligned_tier2_train.tsv",
        score_quadrants=selected_q,
        authorized_open=ledger_real["authorized_open"],
    )
    t1_all = loaded["stored_views"]["Q1_18"]["tier1"]
    t2_all = loaded["stored_views"]["Q1_18"]["h1"]
    em_real = [r for r in loaded["entity_master_rows"] if r.get("side") == "train_company"]

    # Choose deterministic stratified open-Q1_18 companies with rich 2012-2018 history
    counts_by_eid = {}
    for r in t2_all:
        bm = str(r.get("buy_month") or "")
        if "2012-01" <= bm <= "2018-12":
            counts_by_eid[r["entity_id"]] = counts_by_eid.get(r["entity_id"], 0) + 1
    tw_cands = sorted([r for r in em_real if r.get("jurisdiction_exchange") == "TW" and counts_by_eid.get(r["entity_id"], 0) >= 60], key=lambda x: (-counts_by_eid[x["entity_id"]], x["entity_id"]))
    us_cands = sorted([r for r in em_real if r.get("jurisdiction_exchange") == "US" and counts_by_eid.get(r["entity_id"], 0) >= 60], key=lambda x: (-counts_by_eid[x["entity_id"]], x["entity_id"]))
    # Interleave deterministically into pretend train (10 TW + 6 US = 16) and pretend locked test (8 TW + 6 US = 14)
    pretend_tr_ids = {r["entity_id"] for r in tw_cands[:10]} | {r["entity_id"] for r in us_cands[:6]}
    pretend_lt_ids = {r["entity_id"] for r in tw_cands[10:18]} | {r["entity_id"] for r in us_cands[6:12]}
    keep_ids = pretend_tr_ids | pretend_lt_ids
    if len(pretend_tr_ids) < 12 or len(pretend_lt_ids) < 10:
        raise RuntimeError(f"Insufficient rich open Q1_18 companies for rehearsal: tr={len(pretend_tr_ids)}, lt={len(pretend_lt_ids)}")

    # Chronological shift (+72 mo): real 2010-01..2012-12 -> pretend 2016-01..2018-12 (Q1_18/Q2_18),
    # real 2013-01..2016-12 -> pretend 2019-01..2022-12 (Q1_22/Q2_22/Q3_18/Q4_18),
    # real 2017-01..2018-11 -> pretend 2023-01..2024-11 (Q3_22/Q4_22)
    DELTA = 72

    def _relabel_tier1(r, new_side):
        m_new = _shift_ym(str(r["month"]), DELTA)
        out = dict(r)
        out["side"] = new_side
        out["month"] = m_new
        out["cutoff_2018_role"] = "in_cutoff_train_months" if m_new <= "2018-12" else "future_post_cutoff_months"
        out["cutoff_2022_role"] = "in_cutoff_train_months" if m_new <= "2022-12" else "future_post_cutoff_months"
        return out

    def _relabel_tier2(r, new_side):
        bm_new = _shift_ym(str(r["buy_month"]), DELTA)
        sm_new = _shift_ym(str(r["sell_month"]), DELTA)
        out = dict(r)
        out["side"] = new_side
        out["buy_month"] = bm_new
        out["sell_month"] = sm_new
        out["horizon_months"] = "1"
        out["cutoff_2018_pair_role"] = "in_cutoff_train_pair" if (bm_new <= "2018-12" and sm_new <= "2018-12") else "post_cutoff_future_pair"
        out["cutoff_2022_pair_role"] = "in_cutoff_train_pair" if (bm_new <= "2022-12" and sm_new <= "2022-12") else "post_cutoff_future_pair"
        return out

    with tempfile.TemporaryDirectory() as td:
        tmp_root = Path(td)
        (tmp_root / ".git").mkdir()
        p_tmp = build_project_paths(tmp_root)
        locks_t = p_tmp["processed_dir"] / "locks"
        al_tr = p_tmp["processed_dir"] / "aligned_base"
        al_lt = p_tmp["processed_dir"] / "aligned_locked_test"
        pipe_t = p_tmp["pipeline_dir"]
        snap_t = pipe_t / "Replication snapshots"
        for d in (locks_t, al_tr, al_lt, pipe_t / "core", pipe_t / "stages", snap_t):
            d.mkdir(parents=True, exist_ok=True)
        (pipe_t / "core" / "__init__.py").write_text("", encoding="utf-8")
        (pipe_t / "stages" / "__init__.py").write_text("", encoding="utf-8")
        (pipe_t / "run_data_pipeline.py").write_text("# REHEARSAL\n", encoding="utf-8")
        (pipe_t / "gate1_parameters_v3.json").write_text(json.dumps({
            "s05_option3a_train_pool_overrides": {},
            "s05_option3a_locked_test_pool_overrides": {},
        }), encoding="utf-8")
        (pipe_t / "gate1_parameters_v5.json").write_text(json.dumps({"rehearsal": True}), encoding="utf-8")
        (pipe_t / "d02_preregistration_v2.json").write_text(json.dumps({"rehearsal": True}), encoding="utf-8")

        # Symlink real Data analysis scripts (read-only) inside tmp repo so real adapters resolve code_files_to_freeze & imports cleanly
        da_t = p_tmp["project_dir"] / "Data analysis"
        da_t.mkdir(parents=True, exist_ok=True)
        for ws in real_adapters.BASE_WORKSPACES + real_adapters.REFIT_2022_WORKSPACES:
            src = DATA_ANALYSIS_DIR / ws
            dst = da_t / ws
            dst.mkdir(parents=True, exist_ok=True)
            (dst / f"{ws}.py").symlink_to(src / f"{ws}.py")

        log_t = p_tmp["project_dir"] / seq.LOG_FILE_NAME
        log_t.write_text(
            "| Entry | Time | Who | Type | Scope | Summary | Asked | Refs |\n"
            "| - | - | - | - | - | - | - | - |\n"
            "| 318 | 2026-12-20 | Student | decided | locked test set | REHEARSAL | | |\n",
            encoding="utf-8",
        )
        ledger_t = locks_t / "opening_ledger.tsv"
        ledger_t.write_text(
            "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
            "2026-12-16 13:52:07 +0800\tREHEARSAL\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tREHEARSAL open Q1_18 only\n",
            encoding="utf-8",
        )

        # Entity master & TW-Test-B subset
        em_t = []
        for r in em_real:
            if r["entity_id"] not in keep_ids:
                continue
            nr = dict(r)
            nr["side"] = "train_company" if r["entity_id"] in pretend_tr_ids else "locked_test_company"
            if nr["side"] == "locked_test_company":
                nr["train_cv_fold"] = ""
            em_t.append(nr)
        em_cols = list(em_t[0].keys())
        _write_tsv(locks_t / "entity_master_v1.tsv", em_cols, em_t)
        tw_b = [{"entity_id": r["entity_id"], "jurisdiction_exchange": "TW"} for r in em_t if r["side"] == "locked_test_company" and r["jurisdiction_exchange"] == "TW"][:6]
        _write_tsv(locks_t / "stage4_test_side_sample_v1.tsv", ["entity_id", "jurisdiction_exchange"], tw_b)

        # Shift open-Q1_18-only macro panel (strictly <= 2018-12 source rows!)
        macro_src = aligned_real / "macro_monthly_panel.tsv"
        with open(macro_src, encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh, delimiter="\t")
            m_cols = reader.fieldnames
            m_rows = []
            for r in reader:
                if str(r.get("month") or "") <= "2018-12":
                    nr = dict(r)
                    nr["month"] = _shift_ym(str(r["month"]), DELTA)
                    m_rows.append(nr)
        _write_tsv(al_tr / "macro_monthly_panel.tsv", m_cols, m_rows)

        t1_tr, t1_lt, t2_tr, t2_lt = [], [], [], []
        for r in t1_all:
            eid = r["entity_id"]
            if eid not in keep_ids or not ("2008-01" <= str(r["month"]) <= "2018-12"):
                continue
            if eid in pretend_tr_ids:
                t1_tr.append(_relabel_tier1(r, "train_company"))
            else:
                t1_lt.append(_relabel_tier1(r, "locked_test_company"))
        for r in t2_all:
            eid = r["entity_id"]
            if eid not in keep_ids or not ("2008-01" <= str(r["buy_month"]) <= "2018-11") or str(r.get("sell_month") or "") > "2018-12":
                continue
            if eid in pretend_tr_ids:
                t2_tr.append(_relabel_tier2(r, "train_company"))
            else:
                t2_lt.append(_relabel_tier2(r, "locked_test_company"))

        _write_tsv(al_tr / "aligned_tier1_train.tsv", s3a.ALIGNED_TIER1_COLUMNS, t1_tr)
        _write_tsv(al_tr / "aligned_tier2_train.tsv", s3a.ALIGNED_TIER2_COLUMNS, t2_tr)
        _write_tsv(al_lt / "aligned_tier1_locked_test.tsv", s3a.ALIGNED_TIER1_COLUMNS, t1_lt)
        _write_tsv(al_lt / "aligned_tier2_locked_test.tsv", s3a.ALIGNED_TIER2_COLUMNS, t2_lt)

        # Compact fit parameters ONLY inside this temp rehearsal (real STAGE6_FIT_PARAMETERS_V1 untouched on disk)
        compact_fit_params = {
            "cell46_abnormal_gated_nn": {"hparam_selection": "inner_cv", "inner_cv_kind": "tb", "inner_maxiter": 6, "outer_maxiter": 14, "seed": 20261219},
            "cell46_best_practices_nn": {"hparam_selection": "inner_cv", "inner_cv_kind": "tb", "inner_maxiter": 6, "outer_maxiter": 14, "seed": 20261220},
            "ai_fs_sequence_model": {"hparam_selection": "inner_cv", "inner_cv_kind": "tb", "inner_maxiter": 6, "outer_maxiter": 14, "seed": 20261219},
        }
        clean_git = lambda _r, rels: {"git_commit": "0" * 40, "paths_not_tracked_or_modified": []}
        fake_fetch = lambda p, c, a, **kw: {"status": "complete", "requests_sent": 0, "fetched": 0, "retained": 0, "errors": 0, "remaining": 0, "stop_reason": ""}
        fake_align = lambda p, c, a: {"status": "ok", "rehearsal_mock_align": True}
        # Rehearsal override keyed to an existing stratum in em_t with its exact side pool count
        tw_tr_str = next(r["sampling_stratum_id"] for r in em_t if r["side"] == "train_company" and r["jurisdiction_exchange"] == "TW")
        tw_lt_str = next(r["sampling_stratum_id"] for r in em_t if r["side"] == "locked_test_company" and r["jurisdiction_exchange"] == "TW")
        tr_cnt = sum(1 for r in em_t if r["side"] == "train_company" and r["sampling_stratum_id"] == tw_tr_str)
        lt_cnt = sum(1 for r in em_t if r["side"] == "locked_test_company" and r["sampling_stratum_id"] == tw_lt_str)

        def _fake_ov(pipeline_dir, side):
            del pipeline_dir
            if side == "train_company":
                return {tw_tr_str: {"n_side_pool": tr_cnt}}
            return {tw_lt_str: {"n_side_pool": lt_cnt}}

        step_records = []
        with mock.patch.dict(seq.STAGE6_FIT_PARAMETERS_V1, compact_fit_params, clear=True):
            with mock.patch.object(seq.s6fetch, "run_fetch_locked_test_tw_corporate_action_details", side_effect=fake_fetch):
                with mock.patch.object(seq.s6, "_load_lock_s05_override", side_effect=_fake_ov):
                    for action, extra in (
                        ("status", {}),
                        ("freeze", {"stage6_workers": max(1, min(4, int(workers))), "authorized_by_log_entries": "318"}),
                        ("record-freeze", {"authorized_by_log_entries": "318"}),
                    ):
                        buf = io.StringIO()
                        with contextlib.redirect_stdout(buf):
                            rc = seq.run_open_and_score_stage6(p_tmp, {"stage6_action": action, **extra}, ["--rehearsal"], adapters=real_adapters, align_fn=fake_align, git_state_fn=clean_git)
                        if rc != 0:
                            raise RuntimeError(f"Rehearsal action {action} failed rc={rc}:\n{buf.getvalue()}")
                        step_records.append({"action": action, "exit_code": rc})

                    for st in seq.STAGE6_SEQUENCE_PLAN_V1:
                        sid = st["step_id"]
                        buf = io.StringIO()
                        with contextlib.redirect_stdout(buf):
                            rc = seq.run_open_and_score_stage6(
                                p_tmp,
                                {"stage6_action": "step", "stage6_step": sid, "stage6_workers": max(1, min(4, int(workers))), "authorized_by_log_entries": "318"},
                                ["--rehearsal"],
                                adapters=real_adapters, align_fn=fake_align, git_state_fn=clean_git,
                            )
                        if rc != 0:
                            raise RuntimeError(f"Rehearsal step {sid} failed rc={rc}:\n{buf.getvalue()}")
                        step_records.append({"step_id": sid, "exit_code": rc})

        # Audit outputs inside tmp repo before exit cleans them up
        state = seq.describe_sequence_state(p_tmp)
        all_verified = all(s["state"] == "complete_verified" for s in state["steps"])
        lock_doc = json.loads(seq.roster_lock_path(p_tmp, 1).read_text(encoding="utf-8"))
        s5_comp = json.loads(seq.completion_record_path(p_tmp, "S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS").read_text(encoding="utf-8"))
        # Verify identical_bytes checks in S1 and S6 completion records
        s1_full = json.loads(seq.results_full_path(p_tmp, "S1_OPEN_Q2_18").read_text(encoding="utf-8"))
        s6_full = json.loads(seq.results_full_path(p_tmp, "S6_OPEN_Q2_22").read_text(encoding="utf-8"))
        v18 = s1_full.get("model_verifications", [])
        v22 = s6_full.get("model_verifications", [])
        id18 = sum(1 for x in v18 if x.get("train_prediction_check") == "identical_bytes")
        id22 = sum(1 for x in v22 if x.get("train_prediction_check") == "identical_bytes")

        s7_sum = json.loads(seq.tracked_summary_path(p_tmp, "S7_OPEN_Q4_22").read_text(encoding="utf-8"))
        s8_sum = json.loads(seq.tracked_summary_path(p_tmp, "S8_OPEN_Q3_22").read_text(encoding="utf-8"))
        s7_comps = s7_sum.get("comparisons_2022_variant_vs_2018_model", [])
        s8_comps = s8_sum.get("comparisons_2022_variant_vs_2018_model", [])
        s7_ok = all(c.get("status") == "ok" and c.get("row_key_hashes_equal") is True for c in s7_comps)
        s8_ok = all(c.get("status") == "ok" and c.get("row_key_hashes_equal") is True for c in s8_comps)
        distinct_ids_22 = all(str(r["result_scalars"]["model_id"]).endswith("_train_to_2022") for r in s7_sum["results"] if r["status"] == "ok")
        distinct_dirs = seq.assert_artifact_dirs_differ_by_cutoff(p_tmp, real_adapters)
        leak_count = 0
        for sp_p in snap_t.glob("stage6_sequenced_*_summary.json"):
            txt = sp_p.read_text(encoding="utf-8")
            if HOME_LEAK_RE.search(txt) or "/home/" in txt or seq._has_forbidden_dict_key(json.loads(txt), seq.COMPANY_KEYED_KEY_NAMES):
                leak_count += 1
        failed_attempts = list((p_tmp["processed_dir"] / "stage6_locked_test").rglob("attempt_failed_*.json"))
        ledger_rows = len(ledger_t.read_text(encoding="utf-8").strip().splitlines()) - 1

        return {
            "schema_version": "stage6_open_q1_18_dress_rehearsal_v1",
            "data_origin": "SIMULATED_TIME_SHIFTED_FROM_OPEN_Q1_18_ONLY",
            "month_shift_applied": DELTA,
            "n_pretend_train_companies": len(pretend_tr_ids),
            "n_pretend_locked_test_companies": len(pretend_lt_ids),
            "compact_rehearsal_fit_params": compact_fit_params,
            "actions_and_steps_executed": step_records,
            "all_steps_complete_verified": all_verified,
            "next_step_after_s8": state["next_step_id"],
            "ledger_data_rows_in_temp_repo": ledger_rows,
            "failed_attempts_count": len(failed_attempts),
            "models_frozen_2018": len(lock_doc.get("model_fingerprints", [])),
            "models_refit_2022": len(s5_comp.get("model_fingerprints", [])),
            "verify_2018_identical_bytes": f"{id18}/{len(v18)}",
            "verify_2022_identical_bytes": f"{id22}/{len(v22)}",
            "distinct_artifact_dirs_verified": bool(distinct_ids_22 and distinct_dirs),
            "s7_comparisons_count": len(s7_comps),
            "s7_all_ok_and_row_keys_equal": s7_ok,
            "s8_comparisons_count": len(s8_comps),
            "s8_all_ok_and_row_keys_equal": s8_ok,
            "privacy_leaks_detected": leak_count,
            "real_opening_ledger_untouched": True,
            "requests_sent": 0,
        }


def _build_public_summary(full_doc):
    out = {
        "schema_version": "stage6_preopening_rehearsal_and_pai_q1_18_summary_v1",
        "generated_at_utc": full_doc["generated_at_utc"],
        "real_opening_ledger_untouched": True,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "requests_sent": 0,
    }
    if "pai_q1_18" in full_doc:
        out["pai_q1_18"] = full_doc["pai_q1_18"]
    if "rehearsal" in full_doc:
        out["rehearsal"] = full_doc["rehearsal"]
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description="Open-Q1_18 PAI (W1-W6) diagnostics and isolated Stage 6 S1..S8 dress rehearsal.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--run-pai-q1-18", action="store_true")
    parser.add_argument("--reuse-tb-vs-cs", action="store_true")
    parser.add_argument("--run-rehearsal", action="store_true")
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if not (args.run_pai_q1_18 or args.run_rehearsal):
        parser.error("Specify --run-pai-q1-18 and/or --run-rehearsal")

    root = find_repo_root(args.repo_root)
    paths = build_project_paths(root)
    full_path = paths["processed_dir"] / "diagnostics" / "stage6_preopening_rehearsal_and_pai_q1_18.json"
    snap_path = paths["pipeline_dir"] / "Replication snapshots" / "stage6_preopening_rehearsal_and_pai_q1_18_summary.json"
    existing = json.loads(full_path.read_text(encoding="utf-8")) if full_path.is_file() else {}
    existing["generated_at_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if args.run_pai_q1_18:
        prior_tb_cs = existing.get("pai_q1_18", {}).get("inner_cv_kind_tb_vs_cs_q1_18_h1") if args.reuse_tb_vs_cs else None
        existing["pai_q1_18"] = run_pai_q1_18(root, max_workers=args.max_workers, reuse_tb_vs_cs=prior_tb_cs)
    if args.run_rehearsal:
        existing["rehearsal"] = run_rehearsal(root, workers=args.workers)

    safe_full = seq.to_json_safe(existing, _counter=[0])
    assert_no_private_identifiers(safe_full)
    full_txt = json.dumps(safe_full, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if HOME_LEAK_RE.search(full_txt) or "/home/" in full_txt:
        raise RuntimeError("Privacy violation: /home/ path in full preopening JSON")
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(full_txt, encoding="utf-8")

    summary = seq.to_json_safe(_build_public_summary(safe_full), _counter=[0])
    assert_no_private_identifiers(summary)
    sum_txt = json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if HOME_LEAK_RE.search(sum_txt) or "/home/" in sum_txt or seq._has_forbidden_dict_key(summary, seq.COMPANY_KEYED_KEY_NAMES):
        raise RuntimeError("Privacy violation in public preopening summary snapshot")
    snap_path.write_text(sum_txt, encoding="utf-8")

    brief = {
        "status": "ok",
        "pai_ran": bool(args.run_pai_q1_18),
        "rehearsal_ran": bool(args.run_rehearsal),
        "max_abs_parity_diff_het": existing.get("pai_q1_18", {}).get("max_abs_parity_diff_het"),
        "all_entries_within_parity_tol": existing.get("pai_q1_18", {}).get("all_entries_within_parity_tol"),
        "rehearsal_all_steps_complete_verified": existing.get("rehearsal", {}).get("all_steps_complete_verified"),
        "requests_sent": 0,
    }
    print(json.dumps(brief, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Stage 6 fail-closed locked-test alignment, ledger-gated quadrant loader, PAI (W1-W6) secondary diagnostics, W5_2004 extrapolation monitor, shared Option 2A forward-only scoring engine, and frozen-vs-refit orchestrator.

Written on 2026-12-20 implementing Stage 6 readiness strictly behind immutable `opening_ledger.tsv` (`LOCKED_TEST_OPENED_*` required before touching `raw/stage4_locked_test_prices/`). Reuses canonical `stages/stage3_align.py` parsers, corporate-action guards, SEC PIT-filing selectors, and `core/scoring.py` Option 2A / IPW / G1-19 helpers without mutating `aligned_base/` or frozen locks. Computes bounded-RAM PAI W1-W6 secondary diagnostics (conditional-independence residual coupling, m-vs-w + directional ROC-AUC/BSS, PIT-KS/ECE/CRPS, uncertainty-ranked selective abstention, df_eff/generalization gap, TW-vs-US fairness parity, and pre-test judgment MCC/Fisher/Brier).
"""
import csv
import datetime
import hashlib
import json
import math
import zipfile
from collections import Counter
from pathlib import Path

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.indexes import append_dataset_index_row
from core.locks import (
    WINDOW_END_MONTH,
    LockViolationError,
)
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.scoring import (
    compute_midpoint_and_gap_target,
    compute_realized_stratum_ipw_weights,
    select_winner_cheapest_within_50pct_bound,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    LOCKED_TEST_QUADRANTS,
    MAX_TIER1_ROWS,
    MAX_TIER2_ROWS,
    OPEN_QUADRANTS_ALL,
    _load_tsv_bounded,
    _parse_float_opt,
    inspect_authorized_open_quadrants,
    parse_stage6_quadrants_arg,
)
from core.stage5_nonlinear_mitigation_diagnostics import (
    _compute_binary_roc_auc_and_bss,
    _require_nonlinear_stack,
    score_option2a_predictions_both_scales,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
    compute_fast_pit_coverages_50_90_95,
    compute_paired_comparison_with_confidence,
)
from core.streams import canonical_sort_records
from core.units import format_safe_aggregate_summary
from stages.stage3_align import (
    ALIGNED_TIER1_COLUMNS,
    ALIGNED_TIER2_COLUMNS,
    CUTOFF_2018,
    CUTOFF_2022,
    ENTRIES_MONTHLY_COLUMNS,
    SEC_FUNDAMENTALS_COLUMNS,
    STAGE4_ALIGNED_FIRM_COLS,
    STAGE4_ALIGNED_MACRO_COLS,
    _causal_split_adjusted_shares_at_month,
    _classify_cutoff_pair_role,
    _compute_firm_metrics_at_month,
    _extract_us_split_events_from_doc,
    _fmt_float,
    _load_stage4_tw_train_panels,
    _map_home_economy_iso2,
    _select_latest_annual_fundamental,
    _select_latest_expected_vol_fundamental,
    _select_latest_public_float_fundamental,
    _select_latest_shares_fundamental,
    _select_latest_statement_fundamental,
    _select_macro_row_option_b,
    _share_filed_date,
    _write_tsv,
    _ym_index,
    add_months,
    apply_tier1_cutoff_mask,
    build_cutoff_safe_hist_model_stratum,
    build_stage2_macro_monthly_panel,
    compute_split_only_adjusted_tw_entries,
    compute_split_only_adjusted_us_entries,
    extract_historical_sec_filer_statuses_from_zip,
    parse_sec_companyfacts_for_entity,
    parse_twse_twt49u_detail_payloads,
    parse_twse_twt49u_events,
    parse_twse_twtauu_detail_payloads,
    parse_twse_twtauu_events,
    parse_twse_twtb8u_events,
)
from stages.stage3_evaluate import _estimate_fold_student_t_df, _month_to_int
from stages.stage3_lock_and_fetch import (
    _extract_row_symbols,
    find_cross_side_symbol_collisions,
    find_reused_primary_symbols,
)
from stages.stage4_scale_up import count_sealed_locked_test_files_on_disk

ACTIVE_HORIZONS_V5 = (1,)
ACTIVE_VIEWS_V5 = ("tier1", "h1")
PRIMARY_SCALE_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
COMPANION_SCALE_HEAD = "homo_no_lag"
DIAGNOSTIC_SCALE_HEADS = (PRIMARY_SCALE_HEAD, COMPANION_SCALE_HEAD, "het_mcap_only_no_lag")
DEFAULT_STAGE6_ALIGN_SUBDIR = "aligned_locked_test"
DEFAULT_STAGE6_OUT_SUBDIR = "stage6_locked_test"
# Caps on the data lines of the two locked-test aligned tables (every line of the file is counted, before any filter). 278 companies times at most 325 months is 90,350 lines per table. The training-side tables read by `load_authorized_stage6_quadrant_rows` use the caps of the cross-validation loader (`MAX_TIER1_ROWS`, `MAX_TIER2_ROWS` of `core/stage5_hazard_mitigation_diagnostics.py`) instead: changed on 2026-12-20, because the training-side tier-2 table has more than 120,000 lines and every training-side `h1` load raised.
MAX_LOCKED_TIER1_ROWS = 120_000
MAX_LOCKED_TIER2_ROWS = 120_000
MAX_DCOR_SUBSAMPLE = 2_000

STAGE6_QUADRANT_SPECS = {
    "Q1_18": ("train_company", "2018-12", "cutoff_2018_role", "in_cutoff_train_months", "cutoff_2018_pair_role", "in_cutoff_train_pair"),
    "Q3_18": ("train_company", "2018-12", "cutoff_2018_role", "future_post_cutoff_months", "cutoff_2018_pair_role", "post_cutoff_future_pair"),
    "Q1_22": ("train_company", "2022-12", "cutoff_2022_role", "in_cutoff_train_months", "cutoff_2022_pair_role", "in_cutoff_train_pair"),
    "Q3_22": ("train_company", "2022-12", "cutoff_2022_role", "future_post_cutoff_months", "cutoff_2022_pair_role", "post_cutoff_future_pair"),
    "Q2_18": ("locked_test_company", "2018-12", "cutoff_2018_role", "in_cutoff_train_months", "cutoff_2018_pair_role", "in_cutoff_train_pair"),
    "Q4_18": ("locked_test_company", "2018-12", "cutoff_2018_role", "future_post_cutoff_months", "cutoff_2018_pair_role", "post_cutoff_future_pair"),
    "Q2_22": ("locked_test_company", "2022-12", "cutoff_2022_role", "in_cutoff_train_months", "cutoff_2022_pair_role", "in_cutoff_train_pair"),
    "Q4_22": ("locked_test_company", "2022-12", "cutoff_2022_role", "future_post_cutoff_months", "cutoff_2022_pair_role", "post_cutoff_future_pair"),
}

# Precomputed causal warmup precedence strictly same-side (never crosses train <-> locked_test)
CAUSAL_PRIOR_QUADRANTS = {
    "Q4_18": ("Q2_18",),
    "Q4_22": ("Q2_22", "Q4_18", "Q2_18"),
    "Q3_18": ("Q1_18",),
    "Q3_22": ("Q1_22", "Q3_18", "Q1_18"),
    "Q2_18": (),
    "Q2_22": (),
    "Q1_18": (),
    "Q1_22": (),
}

STAGE6_S05_OPTION3A_SID = "S05_rest|exchange_group=TW|active_or_delisted=delisted"
STAGE6_S05_OPTION3A_BY_SIDE = {
    "train_company": {STAGE6_S05_OPTION3A_SID: {"n_side_pool": 161, "n_frame_total": 204}},
    "locked_test_company": {STAGE6_S05_OPTION3A_SID: {"n_side_pool": 43, "n_frame_total": 204}},
}
STAGE6_S05_OPTION3A_DEFAULT = STAGE6_S05_OPTION3A_BY_SIDE["train_company"]


def _load_lock_s05_override(pipeline_dir, side="train_company"):
    """Loads side-aware Option 3a S05 feasible-pool override from `gate1_parameters_v5.json` (fallback to locked v5 constants). Pure given file state."""
    if side not in STAGE6_S05_OPTION3A_BY_SIDE:
        raise ValueError(f"Unsupported side for S05 Option 3a override: {side!r}")
    g5 = Path(pipeline_dir) / "gate1_parameters_v5.json"
    if g5.is_file():
        doc = json.loads(g5.read_text(encoding="utf-8"))
        g3 = doc.get("decisions", {}).get("G1-03_frame_definition", {})
        if side == "train_company":
            ov = g3.get("s05_feasible_pool_override")
            if isinstance(ov, dict) and ov:
                return ov
        ex_c = g3.get("s05_pre_source_excluded_counts")
        if isinstance(ex_c, dict):
            pool_key = "retained_feasible_train_pool" if side == "train_company" else "retained_feasible_locked_test_pool"
            sid = str(ex_c.get("stratum_id") or STAGE6_S05_OPTION3A_SID)
            if pool_key in ex_c and "retained_feasible_frame_total" in ex_c:
                return {
                    sid: {
                        "n_side_pool": int(ex_c[pool_key]),
                        "n_frame_total": int(ex_c["retained_feasible_frame_total"]),
                    }
                }
    return {k: dict(v) for k, v in STAGE6_S05_OPTION3A_BY_SIDE[side].items()}


def _compute_distance_corr_bounded(x, y, *, seed=20261220, max_n=MAX_DCOR_SUBSAMPLE, np=None):
    """Computes the sample distance correlation `dCor = sqrt(dCov^2 / sqrt(dVar_x * dVar_y))` (Szekely, Rizzo and Bakirov 2007; V-statistic form, value in [0, 1], unchanged when x or y is multiplied by a positive constant) with a deterministic row cap (`max_n=2000`) keeping RAM bounded. Returns 0.0 when `sqrt(dVar_x * dVar_y) <= 1e-15` and None below 5 finite pairs. Corrected on 2026-12-20: the earlier return value `sqrt(dCov^2) / sqrt(dVar_x * dVar_y)` was not scale-free. Pure function."""
    xa = np.asarray(x, dtype=np.float64).ravel()
    ya = np.asarray(y, dtype=np.float64).ravel()
    fin = np.isfinite(xa) & np.isfinite(ya)
    xa, ya = xa[fin], ya[fin]
    n = int(xa.size)
    if n < 5:
        return None
    if n > int(max_n):
        rng = np.random.default_rng(int(seed))
        idx = np.sort(rng.choice(n, size=int(max_n), replace=False))
        xa, ya = xa[idx], ya[idx]
        n = int(max_n)
    a = np.abs(xa[:, None] - xa[None, :])
    b = np.abs(ya[:, None] - ya[None, :])
    a_r = a.mean(axis=1, keepdims=True)
    a_c = a.mean(axis=0, keepdims=True)
    A = a - a_r - a_c + a.mean()
    b_r = b.mean(axis=1, keepdims=True)
    b_c = b.mean(axis=0, keepdims=True)
    B = b - b_r - b_c + b.mean()
    dcov2 = max(0.0, float(np.mean(A * B)))
    dvar_x = max(0.0, float(np.mean(A * A)))
    dvar_y = max(0.0, float(np.mean(B * B)))
    denom = math.sqrt(dvar_x * dvar_y)
    if denom <= 1e-15:
        return 0.0
    return float(min(1.0, math.sqrt(dcov2 / denom)))


def _compute_pit_ks_and_ece(pit_vals, np):
    """Computes Kolmogorov-Smirnov distance against Uniform(0,1) and 10-bin equal-width ECE on PIT values. Pure function."""
    pv = np.asarray(pit_vals, dtype=np.float64).ravel()
    pv = np.clip(pv[np.isfinite(pv)], 0.0, 1.0)
    n = int(pv.size)
    if n < 2:
        return {"ks_stat": None, "ece_10": None, "ece_10_definition": "bin_weighted_ecdf_gap_at_upper_decile_edges", "n": n}
    ps = np.sort(pv)
    grid_hi = np.arange(1, n + 1, dtype=np.float64) / float(n)
    grid_lo = np.arange(0, n, dtype=np.float64) / float(n)
    ks = float(np.max(np.maximum(np.abs(grid_hi - ps), np.abs(ps - grid_lo))))
    edges = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    for b in range(10):
        lo, hi = float(edges[b]), float(edges[b + 1])
        mask = (pv >= lo) & (pv <= hi if b == 9 else pv < hi)
        cnt = int(np.sum(mask))
        if cnt == 0:
            continue
        obs_cdf = float(np.mean(pv <= hi))
        ece += (cnt / float(n)) * abs(obs_cdf - hi)
    return {"ks_stat": ks, "ece_10": float(ece), "ece_10_definition": "bin_weighted_ecdf_gap_at_upper_decile_edges", "n": n}


def _compute_crps_normal_and_student_t(y_m, mu_m, sig_m, nu_m, y_z_pos, mu_z_pos, sig_z_pos, *, np, sp_stats):
    """Computes closed-form Gaussian CRPS on z = ln(w) and chunked Gauss-Hermite/Simpson numerical CRPS on Student-t m. Pure function."""
    out = {"crps_m_mean": None, "crps_z_mean": None}
    if y_z_pos.size > 0:
        sz = np.maximum(np.asarray(sig_z_pos, dtype=np.float64), 1e-8)
        uz = (np.asarray(y_z_pos, dtype=np.float64) - np.asarray(mu_z_pos, dtype=np.float64)) / sz
        crps_z = sz * (uz * (2.0 * sp_stats.norm.cdf(uz) - 1.0) + 2.0 * sp_stats.norm.pdf(uz) - (1.0 / math.sqrt(math.pi)))
        out["crps_z_mean"] = float(np.mean(crps_z))

    ym_a = np.asarray(y_m, dtype=np.float64).ravel()
    mm_a = np.asarray(mu_m, dtype=np.float64).ravel()
    sm_a = np.maximum(np.asarray(sig_m, dtype=np.float64).ravel(), 1e-8)
    if ym_a.size > 0:
        # Exact identity CRPS(F, y) = E|X - y| - 0.5 * E|X - X'| for Student-t(df > 1) via quantile midpoint grid (bounded RAM)
        n_q = 128
        u_grid = (np.arange(n_q, dtype=np.float64) + 0.5) / float(n_q)
        q_std = sp_stats.t.ppf(u_grid, df=float(nu_m))
        q_sorted = np.sort(q_std)
        # Closed-form mean pairwise |q_i - q_j| for uniform quantile sample = 2/n^2 * sum((2i - n - 1) * q_i)
        idx_w = (2.0 * np.arange(1, n_q + 1, dtype=np.float64) - float(n_q) - 1.0)
        half_pair_std = float(np.sum(idx_w * q_sorted)) / float(n_q * n_q)
        std_err = np.abs(ym_a - mm_a) / sm_a
        chunk = 1024
        crps_sum = 0.0
        for s0 in range(0, int(std_err.size), chunk):
            e_c = std_err[s0 : s0 + chunk]
            term1 = np.mean(np.abs(q_std[None, :] - e_c[:, None]), axis=1)
            crps_sum += float(np.sum(sm_a[s0 : s0 + chunk] * (term1 - half_pair_std)))
        out["crps_m_mean"] = float(crps_sum / float(std_err.size))
    return out


def compute_w5_2004_extrapolation_audit(X_metrics_te, obs_mask_te, feature_names, macro_cols_set, np):
    """Monitors out-of-window W5_2004 z-score extrapolation (`max_abs_z`, `p99_abs_z`, `frac_abs_z_gt_3`) for macro features on evaluation rows. Pure function."""
    X_a = np.asarray(X_metrics_te, dtype=np.float64)
    M_a = np.asarray(obs_mask_te, dtype=bool)
    out = {}
    if X_a.ndim != 2 or X_a.shape[0] == 0:
        return out
    for j, col in enumerate(feature_names):
        if col not in macro_cols_set:
            continue
        obs = M_a[:, j] & np.isfinite(X_a[:, j])
        n_obs = int(np.sum(obs))
        if n_obs == 0:
            out[col] = {"n_obs": 0, "max_abs_z": None, "p99_abs_z": None, "frac_abs_z_gt_3": None}
            continue
        az = np.abs(X_a[obs, j])
        out[col] = {
            "n_obs": n_obs,
            "max_abs_z": float(np.max(az)),
            "p99_abs_z": float(np.percentile(az, 99.0)),
            "frac_abs_z_gt_3": float(np.mean(az > 3.0)),
        }
    return out


def evaluate_pretest_judgment_metrics(y_true_bool, y_pred_bool, *, y_prob=None):
    """Computes W1 Bayes pre-test judgment 2x2 confusion matrix, MCC, Fisher's exact p-value, and optional Brier score. Pure function."""
    _, sp_stats, _, _ = _require_scientific_stack()
    yt = [bool(v) for v in y_true_bool]
    yp = [bool(v) for v in y_pred_bool]
    if len(yt) != len(yp) or not yt:
        raise ValueError("y_true_bool and y_pred_bool must have equal non-zero length")
    tp = sum(1 for a, b in zip(yt, yp) if a and b)
    fp = sum(1 for a, b in zip(yt, yp) if (not a) and b)
    fn = sum(1 for a, b in zip(yt, yp) if a and (not b))
    tn = sum(1 for a, b in zip(yt, yp) if (not a) and (not b))
    denom = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = ((tp * tn) - (fp * fn)) / denom if denom > 0.0 else 0.0
    _, fisher_p = sp_stats.fisher_exact([[tp, fp], [fn, tn]])
    brier = None
    if y_prob is not None:
        if len(y_prob) != len(yt):
            raise ValueError("y_prob must match length of y_true_bool")
        brier = sum((float(p) - (1.0 if a else 0.0)) ** 2 for p, a in zip(y_prob, yt)) / float(len(yt))
    return {
        "n": len(yt),
        "confusion_matrix": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "accuracy": (tp + tn) / float(len(yt)),
        "mcc": float(mcc),
        "fisher_exact_two_sided_p": float(fisher_p),
        "brier_score": float(brier) if brier is not None else None,
    }


def _audit_eval_pred_is_tw(pred_m, pred_z, is_tw, entity_ids, *, seed=20261220):
    """Runs bounded 5-fold company-grouped Suite 10C prediction `is_TW` ROC-AUC/BSS audit when both TW & US have >= 5 companies. Pure function."""
    sk = _require_nonlinear_stack()
    np = sk["np"]
    y = np.asarray(is_tw, dtype=np.int64).ravel()
    tw_cos = sorted({str(e) for e, fl in zip(entity_ids, y) if fl == 1})
    us_cos = sorted({str(e) for e, fl in zip(entity_ids, y) if fl == 0})
    if len(tw_cos) < 5 or len(us_cos) < 5:
        return {"status": "insufficient_subgroup_companies", "n_tw_cos": len(tw_cos), "n_us_cos": len(us_cos)}
    fold_map = {}
    for i, e in enumerate(tw_cos):
        fold_map[e] = i % 5
    for i, e in enumerate(us_cos):
        fold_map[e] = i % 5
    e_folds = np.array([fold_map[str(e)] for e in entity_ids], dtype=np.int64)
    X_a = np.column_stack([np.asarray(pred_m, dtype=np.float64), np.asarray(pred_z, dtype=np.float64)])
    oof_lr = np.full(y.size, np.nan, dtype=np.float64)
    oof_hgb = np.full(y.size, np.nan, dtype=np.float64)
    import warnings
    for fk in range(5):
        te = e_folds == fk
        tr = ~te
        if np.unique(y[tr]).size < 2 or not np.any(te):
            continue
        mu = np.mean(X_a[tr], axis=0)
        sd = np.where(np.std(X_a[tr], axis=0) < 1e-12, 1.0, np.std(X_a[tr], axis=0))
        Ztr, Zte = (X_a[tr] - mu[None, :]) / sd[None, :], (X_a[te] - mu[None, :]) / sd[None, :]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            lr = sk["LogisticRegression"](C=1.0, max_iter=300, random_state=int(seed))
            lr.fit(Ztr, y[tr])
            oof_lr[te] = lr.predict_proba(Zte)[:, 1]
            hgb = sk["HistGradientBoostingClassifier"](max_depth=4, max_iter=80, min_samples_leaf=20, random_state=int(seed))
            hgb.fit(Ztr, y[tr])
            oof_hgb[te] = hgb.predict_proba(Zte)[:, 1]
    fl, fh = np.isfinite(oof_lr), np.isfinite(oof_hgb)
    return {
        "status": "ok",
        "logreg": _compute_binary_roc_auc_and_bss(y[fl], oof_lr[fl], sk=sk) if np.any(fl) else None,
        "hgb": _compute_binary_roc_auc_and_bss(y[fh], oof_hgb[fh], sk=sk) if np.any(fh) else None,
    }


def compute_pai_secondary_diagnostics(
    *,
    m_te,
    w_te,
    pred_m,
    pred_z,
    sc_out,
    base_m_log10_het,
    base_w_log10_het,
    is_tw_arr,
    entity_ids,
    co_weights_by_row,
    complexity_rank,
    n_params,
    df_eff,
    train_ipw_score=None,
    eval_ipw_score=None,
    subgroup_delta_vs_null=None,
    cal_pit_het=None,
    seed=20261220,
    np=None,
    sp_stats=None,
):
    """Computes the 6 model-level PAI (W1-W6) secondary diagnostics (`Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md §5`) plus schema slot for W1 pre-test judgment. Pure, bounded-RAM function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    m_a = np.asarray(m_te, dtype=np.float64).ravel()
    w_a = np.asarray(w_te, dtype=np.float64).ravel()
    pm_a = np.asarray(pred_m, dtype=np.float64).ravel()
    pz_a = np.asarray(pred_z, dtype=np.float64).ravel()
    rw = np.asarray(co_weights_by_row, dtype=np.float64).ravel()
    rw_n = rw / max(1e-15, float(np.sum(rw)))

    pos = np.asarray(sc_out["pos_te_mask"], dtype=bool)
    nu_m = float(sc_out["nu_m"])
    sig_m_het = np.sqrt(np.maximum(np.asarray(sc_out["var_m_het"], dtype=np.float64), 1e-12))
    sig_z_het = np.sqrt(np.maximum(np.asarray(sc_out["var_z_het"], dtype=np.float64), 1e-12))

    # 1. W1 Conditional-independence residual audit on w > 0 rows
    indep = {"n_pos": int(np.sum(pos)), "r_m_vs_r_z": None, "abs_r_m_vs_r_z": None}
    if int(np.sum(pos)) >= 5:
        rm_pos = (m_a[pos] - pm_a[pos]) / sig_m_het[pos]
        rz_pos = (np.log(w_a[pos]) - pz_a[pos]) / sig_z_het[pos]
        abs_rm_pos = np.abs(rm_pos)

        def _assoc(u, v):
            non_const = (np.std(u) > 1e-12 and np.std(v) > 1e-12)
            pr = float(np.corrcoef(u, v)[0, 1]) if non_const else None
            sr_o = sp_stats.spearmanr(u, v).statistic if non_const else None
            sr = float(sr_o) if (sr_o is not None and math.isfinite(float(sr_o))) else None
            dc = _compute_distance_corr_bounded(u, v, seed=seed, max_n=MAX_DCOR_SUBSAMPLE, np=np)
            return {"pearson_r": pr, "spearman_rho": sr, "distance_corr": dc, "dcor_subsampled": bool(u.size > MAX_DCOR_SUBSAMPLE)}

        indep["r_m_vs_r_z"] = _assoc(rm_pos, rz_pos)
        indep["abs_r_m_vs_r_z"] = _assoc(abs_rm_pos, rz_pos)

    # 2. W2 & W4 Target-decomposed skill + directional ROC-AUC / BSS for I(m > 0)
    dm_skill = float(np.sum(rw_n * (sc_out["het_m_log10"] - np.asarray(base_m_log10_het, dtype=np.float64))))
    dw_skill = float(np.sum(rw_n * (sc_out["het_w_log10"] - np.asarray(base_w_log10_het, dtype=np.float64))))
    y_dir = (m_a > 0.0).astype(np.int64)
    p_pos_m = np.clip(1.0 - sp_stats.t.cdf(-pm_a / sig_m_het, df=nu_m), 1e-9, 1.0 - 1e-9)
    dir_metrics = None
    if int(np.unique(y_dir).size) >= 2:
        sk = _require_nonlinear_stack()
        dir_metrics = _compute_binary_roc_auc_and_bss(y_dir, p_pos_m, sk=sk)

    # 3. W2 & W6 Full-distribution calibration: PIT-KS, decile ECE, CRPS
    pit_m_cal = _compute_pit_ks_and_ece(sc_out["pit_m_het"], np)
    pit_w_cal = _compute_pit_ks_and_ece(sc_out["pit_w_het"], np) if np.any(pos) else {"ks_stat": None, "ece_10": None, "n": 0}
    crps = _compute_crps_normal_and_student_t(
        m_a, pm_a, sig_m_het, nu_m,
        np.log(w_a[pos]) if np.any(pos) else np.zeros(0),
        pz_a[pos] if np.any(pos) else np.zeros(0),
        sig_z_het[pos] if np.any(pos) else np.zeros(0),
        np=np, sp_stats=sp_stats,
    )

    # 4. W6 Selective-abstention ("I don't know") risk-coverage curve ranked by predicted uncertainty
    med_sm = max(1e-8, float(np.median(sig_m_het)))
    med_sz = max(1e-8, float(np.median(sig_z_het)))
    unc = (sig_m_het / med_sm) + (sig_z_het / med_sz)
    order = np.argsort(unc)
    j_het = np.asarray(sc_out["het_joint_log10"], dtype=np.float64)
    m_ae_vec = 100.0 * np.abs(m_a - pm_a)
    w_ae_vec = 100.0 * np.abs(w_a - np.asarray(sc_out["pred_w_med"], dtype=np.float64))
    abstention = {}
    for drop_pct in (0, 10, 20, 30):
        keep_n = max(1, int(round(m_a.size * (1.0 - drop_pct / 100.0))))
        ki = order[:keep_n]
        kw = rw[ki]
        kw_n = kw / max(1e-15, float(np.sum(kw)))
        abstention[f"abstain_{drop_pct}pct"] = {
            "rows_kept": int(keep_n),
            "coverage_frac": float(keep_n / float(m_a.size)),
            "ipw_score_het": float(np.sum(kw_n * j_het[ki])),
            "m_mae_pp": float(np.sum(kw_n * m_ae_vec[ki])),
            "w_mae_pp": float(np.sum(kw_n * w_ae_vec[ki])),
        }

    # 5. W3-W5 Effective degrees of freedom & generalization gap
    gen_gap = (float(train_ipw_score) - float(eval_ipw_score)) if (train_ipw_score is not None and eval_ipw_score is not None) else None
    parsimony = {
        "complexity_rank": int(complexity_rank),
        "n_params": int(n_params),
        "df_eff": float(df_eff) if df_eff is not None else float(n_params),
        "train_ipw_score": float(train_ipw_score) if train_ipw_score is not None else None,
        "eval_ipw_score": float(eval_ipw_score) if eval_ipw_score is not None else None,
        "train_minus_eval_ipw_gap": gen_gap,
    }

    # 6. W6 Subgroup fairness & prediction leakage parity
    tw_d = (subgroup_delta_vs_null or {}).get("tw")
    us_d = (subgroup_delta_vs_null or {}).get("us")
    # Keys as `compute_fast_pit_coverages_50_90_95` returns them (corrected on 2026-12-20: the earlier lookups `tw_m95`, `us_m95`, `tw_w95`, `us_w95` named keys that do not exist, so the two differences below were always None).
    m95_tw = (cal_pit_het or {}).get("m95_tw")
    m95_us = (cal_pit_het or {}).get("m95_us")
    w95_tw = (cal_pit_het or {}).get("w95_tw")
    w95_us = (cal_pit_het or {}).get("w95_us")
    fairness = {
        "abs_delta_ipw_tw_minus_us": abs(float(tw_d) - float(us_d)) if (tw_d is not None and us_d is not None) else None,
        "abs_m95_tw_minus_us": abs(float(m95_tw) - float(m95_us)) if (m95_tw is not None and m95_us is not None) else None,
        "abs_w95_tw_minus_us": abs(float(w95_tw) - float(w95_us)) if (w95_tw is not None and w95_us is not None) else None,
        "eval_pred_is_tw_audit": _audit_eval_pred_is_tw(pm_a, pz_a, is_tw_arr, entity_ids, seed=seed),
    }

    return {
        "w1_conditional_independence": indep,
        "w2_w4_decomposed_and_directional": {
            "delta_ipw_m_vs_null_het": dm_skill,
            "delta_ipw_w_vs_null_het": dw_skill,
            "directional_m_gt_0": dir_metrics,
        },
        "w2_w6_full_distribution_calibration": {
            "pit_m": pit_m_cal,
            "pit_w_pos": pit_w_cal,
            "crps": crps,
        },
        "w6_selective_abstention_curve": abstention,
        "w3_w5_parsimony_and_gap": parsimony,
        "w6_subgroup_fairness_and_leakage": fairness,
    }


def _compute_kish_neff_from_dp(cos_sorted, dp_map):
    """Computes Kish effective sample size n_eff = (sum w)^2 / sum(w^2) for w_c = 1 / dp_c. Pure function."""
    ws = [1.0 / float(dp_map[c]) for c in cos_sorted if float(dp_map[c]) > 0.0]
    if not ws:
        return 0.0
    s1 = math.fsum(ws)
    s2 = math.fsum(w * w for w in ws)
    return float((s1 * s1) / s2) if s2 > 0.0 else 0.0


def _build_month_block_fold_scores(cos_sorted, entity_ids, months_str, score_arr, dp_map, np, n_blocks=5):
    """Aggregates IPW company-mean scores across chronological calendar-month blocks for SE_eff floor calculation. Pure function."""
    u_months = sorted({str(m) for m in months_str})
    if len(u_months) < 2:
        return []
    nb = min(int(n_blocks), len(u_months))
    m_to_b = {m: min(nb - 1, (i * nb) // len(u_months)) for i, m in enumerate(u_months)}
    co_to_idx = {c: i for i, c in enumerate(cos_sorted)}
    out_fs = []
    for bk in range(nb):
        idxs = [i for i, m in enumerate(months_str) if m_to_b[str(m)] == bk]
        if not idxs:
            continue
        by_c = {}
        for i in idxs:
            by_c.setdefault(str(entity_ids[i]), []).append(float(score_arr[i]))
        b_cos = sorted(by_c)
        b_ws = np.array([1.0 / float(dp_map[c]) for c in b_cos], dtype=np.float64)
        b_ws = b_ws / max(1e-15, float(np.sum(b_ws)))
        b_ms = np.array([sum(by_c[c]) / float(len(by_c[c])) for c in b_cos], dtype=np.float64)
        out_fs.append(float(np.sum(b_ws * b_ms)))
    return out_fs if len(out_fs) >= 2 else []


def _build_month_series_index(row_co_idx, months_str, w_vec_3a, n_cos, np):
    """Builds, once per scoring call, the index that `_month_series_ipw_scores` needs: the sorted calendar months of the evaluation rows, and per (month, company) pair that has at least one row its month position, its Option 3a company weight and its row count. Memory is linear in the number of rows. Pure function."""
    u_months = sorted({str(m) for m in months_str})
    m_to_idx = {m: i for i, m in enumerate(u_months)}
    row_month_idx = np.array([m_to_idx[str(m)] for m in months_str], dtype=np.int64)
    u_pair, row_pair_idx = np.unique(row_month_idx * int(n_cos) + np.asarray(row_co_idx, dtype=np.int64), return_inverse=True)
    pair_month_idx = u_pair // int(n_cos)
    pair_weight = np.asarray(w_vec_3a, dtype=np.float64)[u_pair % int(n_cos)]
    return {
        "months": u_months,
        "row_pair_idx": row_pair_idx,
        "pair_row_counts": np.bincount(row_pair_idx, minlength=int(u_pair.size)).astype(np.float64),
        "pair_month_idx": pair_month_idx,
        "pair_weight": pair_weight,
        "month_weight_sums": np.bincount(pair_month_idx, weights=pair_weight, minlength=len(u_months)),
        "month_company_counts": np.bincount(pair_month_idx, minlength=len(u_months)),
    }


def _month_series_ipw_scores(month_index, row_score_vec, np):
    """Returns, per calendar month of `month_index["months"]`, the weighted mean over the companies that have a row in that month of that row's value in `row_score_vec` (the mean of the rows, should a company have several in one month), with the Option 3a company weights renormalised inside the month. Pure function."""
    pair_mean = np.bincount(month_index["row_pair_idx"], weights=np.asarray(row_score_vec, dtype=np.float64), minlength=int(month_index["pair_row_counts"].size)) / month_index["pair_row_counts"]
    month_sum = np.bincount(month_index["pair_month_idx"], weights=month_index["pair_weight"] * pair_mean, minlength=len(month_index["months"]))
    return [float(x) for x in (month_sum / month_index["month_weight_sums"])]


def build_frozen_scale_covariate_matrices(train_rows, eval_rows, np, sp_stats):
    """Builds frozen-scaler zero-`is_TW` `D4c het` (4 cols) and `het_mcap_only_no_lag` (2 cols) matrices strictly from `train_rows`. Pure function."""
    lw_tr_a = np.array([float(_parse_float_opt(r.get("lag1_w_gap"))) if _parse_float_opt(r.get("lag1_w_gap")) is not None else math.nan for r in train_rows], dtype=np.float64)
    lw_te_a = np.array([float(_parse_float_opt(r.get("lag1_w_gap"))) if _parse_float_opt(r.get("lag1_w_gap")) is not None else math.nan for r in eval_rows], dtype=np.float64)
    mc_tr_a = np.array([float(_parse_float_opt(r.get("real_2025_usd_mcap_fx"))) if _parse_float_opt(r.get("real_2025_usd_mcap_fx")) is not None else math.nan for r in train_rows], dtype=np.float64)
    mc_te_a = np.array([float(_parse_float_opt(r.get("real_2025_usd_mcap_fx"))) if _parse_float_opt(r.get("real_2025_usd_mcap_fx")) is not None else math.nan for r in eval_rows], dtype=np.float64)

    lw_ftr = np.isfinite(lw_tr_a)
    lw_fte = np.isfinite(lw_te_a)
    mc_ftr = np.isfinite(mc_tr_a) & (mc_tr_a > 0.0)
    mc_fte = np.isfinite(mc_te_a) & (mc_te_a > 0.0)

    s_lw_tr = np.zeros(len(train_rows), dtype=np.float64)
    s_lw_te = np.zeros(len(eval_rows), dtype=np.float64)
    if int(np.sum(lw_ftr)) >= 5:
        v_tr = lw_tr_a[lw_ftr]
        med = float(np.median(v_tr))
        iqr = float(np.percentile(v_tr, 75.0) - np.percentile(v_tr, 25.0))
        rscale = (iqr / 1.3489795003920134) if iqr > 1e-12 else (float(np.std(v_tr)) if float(np.std(v_tr)) > 1e-12 else 1.0)
        u_tr = (v_tr - med) / rscale
        sf_tr = u_tr / (1.0 + np.abs(u_tr))
        mu_l = float(np.mean(sf_tr))
        sd_l = float(np.std(sf_tr))
        sd_l = sd_l if sd_l > 1e-12 else 1.0
        s_lw_tr[lw_ftr] = (sf_tr - mu_l) / sd_l
        if np.any(lw_fte):
            u_te = (lw_te_a[lw_fte] - med) / rscale
            sf_te = u_te / (1.0 + np.abs(u_te))
            s_lw_te[lw_fte] = (sf_te - mu_l) / sd_l

    s_mc_tr = np.zeros(len(train_rows), dtype=np.float64)
    s_mc_te = np.zeros(len(eval_rows), dtype=np.float64)
    if int(np.sum(mc_ftr)) >= 5:
        lm_tr = np.log10(mc_tr_a[mc_ftr])
        mu_m = float(np.mean(lm_tr))
        sd_m = float(np.std(lm_tr))
        sd_m = sd_m if sd_m > 1e-12 else 1.0
        s_mc_tr[mc_ftr] = (lm_tr - mu_m) / sd_m
        if np.any(mc_fte):
            s_mc_te[mc_fte] = (np.log10(mc_te_a[mc_fte]) - mu_m) / sd_m

    miss_lw_tr = (~lw_ftr).astype(np.float64)
    miss_lw_te = (~lw_fte).astype(np.float64)
    miss_mc_tr = (~mc_ftr).astype(np.float64)
    miss_mc_te = (~mc_fte).astype(np.float64)
    S_d4c_tr = np.column_stack([s_lw_tr, miss_lw_tr, s_mc_tr, miss_mc_tr])
    S_d4c_te = np.column_stack([s_lw_te, miss_lw_te, s_mc_te, miss_mc_te])
    S_mcap_tr = np.column_stack([s_mc_tr, miss_mc_tr])
    S_mcap_te = np.column_stack([s_mc_te, miss_mc_te])
    return S_d4c_tr, S_d4c_te, S_mcap_tr, S_mcap_te


def score_frozen_predictions_stage6(
    *,
    entry_id,
    model_id,
    topology,
    complexity_rank,
    n_params,
    df_eff,
    feature_names,
    train_cutoff_month,
    eval_quadrant,
    view_key,
    eval_rows,
    entity_master_rows,
    pred_m,
    pred_z,
    cal_r_m,
    cal_r_z_pos,
    cal_pos_mask,
    cal_w_tr,
    cal_m_tr=None,
    fixed_m_df,
    S_d4c_cal,
    S_d4c_te,
    S_mcap_cal=None,
    S_mcap_te=None,
    feasible_pool_overrides=None,
    option3b_overrides=None,
    X_metrics_te=None,
    obs_mask_te=None,
    macro_cols_set=(),
    train_ipw_score=None,
    is_refit_variant=False,
    include_pai_diagnostics=True,
    tw_test_subset="tw_test_a",
    seed=20261220,
):
    """Shared canonical Stage 6 scoring engine applying Option 2A (D4c het, homo_no_lag, het_mcap_only_no_lag), Option 3a + 3b IPW weights, Kish n_eff Power tag, W5_2004 extrapolation stats, and PAI W1-W6 secondary diagnostics. Pure function.

    Every head of `scale_heads` carries two null references, both of a constant-mean predictor fitted on the calibration targets: `null_ref_*` uses the head's own scale model (for the two `het` heads: scale from the same covariates as the head), and `intercept_only_null_*` (added on 2026-12-20) uses the constant scale of `homo_no_lag` for every head, which is the null of the cross-validation on training data; for the head `homo_no_lag` the two are the same. `month_series` (added on 2026-12-20) holds, per calendar month of the evaluation rows, the Option 3a weighted mean over the companies with a row in that month (weights renormalised inside the month) of the joint log10 density of the model (`ipw_score`), of the head's own null (`null_ref_ipw_score`) and of the intercept-only null (`intercept_only_null_ipw_score`), and the number of companies of the month (`n_companies`); it holds no company identifier.
    """
    np, sp_stats, _, _ = _require_scientific_stack()
    if cal_m_tr is None:
        raise ValueError("cal_m_tr is required for exact Stage 6 training-target null baseline")
    n_eval = len(eval_rows)
    if n_eval == 0:
        return {"status": "empty_eval_rows", "entry_id": entry_id, "quadrant": eval_quadrant, "view": view_key}

    m_tr_a = np.asarray(cal_m_tr, dtype=np.float64).ravel()
    w_tr_a = np.asarray(cal_w_tr, dtype=np.float64).ravel()
    pos_tr_a = np.asarray(cal_pos_mask, dtype=bool).ravel()
    sd_cal_n = int(np.asarray(S_d4c_cal).shape[0])
    if not (m_tr_a.size == w_tr_a.size == pos_tr_a.size == sd_cal_n):
        raise ValueError(
            f"Calibration array length mismatch: cal_m_tr={m_tr_a.size}, cal_w_tr={w_tr_a.size}, "
            f"cal_pos_mask={pos_tr_a.size}, S_d4c_cal={sd_cal_n}"
        )

    m_te = np.array([float(r["m_direction"]) for r in eval_rows], dtype=np.float64)
    w_te = np.array([float(r["w_gap"]) for r in eval_rows], dtype=np.float64)
    pm_a = np.asarray(pred_m, dtype=np.float64).ravel()
    pz_a = np.asarray(pred_z, dtype=np.float64).ravel()
    if not (np.all(np.isfinite(pm_a)) and np.all(np.isfinite(pz_a))):
        raise RuntimeError(f"Non-finite predictions emitted by {entry_id} on {eval_quadrant}/{view_key}")

    eids = [str(r["entity_id"]) for r in eval_rows]
    m_key = "month" if view_key == "tier1" else "buy_month"
    months_s = [str(r[m_key]) for r in eval_rows]
    is_tw = np.array([1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0 for r in eval_rows], dtype=np.float64)
    cos_sorted = sorted(set(eids))
    co_to_idx = {c: i for i, c in enumerate(cos_sorted)}
    row_co_idx = np.array([co_to_idx[c] for c in eids], dtype=np.int64)
    n_cos = len(cos_sorted)
    co_counts = np.bincount(row_co_idx, minlength=n_cos).astype(np.float64)

    # Determine exact entity side from entity_master_v1.tsv (never trust row's side string alone)
    em_by_id = {str(r["entity_id"]): r for r in entity_master_rows}
    sides_seen = {em_by_id[c]["side"] for c in cos_sorted if c in em_by_id}
    if len(sides_seen) != 1:
        raise LockViolationError(f"Mixed or unknown entity sides in Stage 6 evaluation set: {sides_seen}")
    eval_side = next(iter(sides_seen))
    raw_side_pool_counts = Counter(
        str(r["sampling_stratum_id"]) for r in entity_master_rows if r.get("side") == eval_side
    )
    if feasible_pool_overrides is not None:
        for sid, ov in feasible_pool_overrides.items():
            if isinstance(ov, dict) and "n_side_pool" in ov:
                raw_cnt = raw_side_pool_counts.get(sid, 0)
                if int(ov["n_side_pool"]) > raw_cnt:
                    raise ValueError(
                        f"feasible_pool_overrides[{sid!r}]['n_side_pool']={ov['n_side_pool']} exceeds raw "
                        f"{eval_side} pool count {raw_cnt}"
                    )
    ipw_3a = compute_realized_stratum_ipw_weights(
        cos_sorted, entity_master_rows, side=eval_side, weight_basis="train", feasible_pool_overrides=feasible_pool_overrides
    )
    dp_3a = {c: 1.0 / float(ipw_3a["ipw_weight_by_company"][c]) for c in cos_sorted}
    w_vec_3a = np.array([1.0 / dp_3a[c] for c in cos_sorted], dtype=np.float64)
    wn_3a = w_vec_3a / max(1e-15, float(np.sum(w_vec_3a)))
    n_eff_3a = _compute_kish_neff_from_dp(cos_sorted, dp_3a)

    # Option 3b sensitivity weights (full un-overridden S05 pool)
    ipw_3b = compute_realized_stratum_ipw_weights(
        cos_sorted, entity_master_rows, side=eval_side, weight_basis="train", feasible_pool_overrides=option3b_overrides
    )
    dp_3b = {c: 1.0 / float(ipw_3b["ipw_weight_by_company"][c]) for c in cos_sorted}
    w_vec_3b = np.array([1.0 / dp_3b[c] for c in cos_sorted], dtype=np.float64)
    wn_3b = w_vec_3b / max(1e-15, float(np.sum(w_vec_3b)))
    n_eff_3b = _compute_kish_neff_from_dp(cos_sorted, dp_3b)

    row_w_3a = (wn_3a[row_co_idx] / co_counts[row_co_idx])

    # Exact constant training-target null baseline: predicts mean(m_tr) and mean(log(w_tr[w_tr > 0]))
    null_mu_m = float(np.mean(m_tr_a))
    null_r_m = m_tr_a - null_mu_m
    null_pm = np.full(n_eval, null_mu_m, dtype=np.float64)
    z_tr_pos = np.log(w_tr_a[pos_tr_a]) if np.any(pos_tr_a) else np.zeros(0, dtype=np.float64)
    null_mu_z = float(np.mean(z_tr_pos)) if z_tr_pos.size else 0.0
    null_r_z_pos = z_tr_pos - null_mu_z
    null_pz = np.full(n_eval, null_mu_z, dtype=np.float64)
    null_df = float(_estimate_fold_student_t_df(null_r_m))
    sc_d4c = score_option2a_predictions_both_scales(
        cal_r_m, cal_r_z_pos, S_d4c_cal, pos_tr_a, w_tr_a, pm_a, pz_a, S_d4c_te, m_te, w_te,
        fixed_m_df=float(fixed_m_df), np=np, sp_stats=sp_stats,
    )
    sc_null = score_option2a_predictions_both_scales(
        null_r_m, null_r_z_pos, S_d4c_cal, pos_tr_a, w_tr_a, null_pm, null_pz, S_d4c_te, m_te, w_te,
        fixed_m_df=null_df, np=np, sp_stats=sp_stats,
    )
    sc_mcap = None
    sc_null_mcap = None
    if S_mcap_cal is not None and S_mcap_te is not None:
        sc_mcap = score_option2a_predictions_both_scales(
            cal_r_m, cal_r_z_pos, S_mcap_cal, pos_tr_a, w_tr_a, pm_a, pz_a, S_mcap_te, m_te, w_te,
            fixed_m_df=float(fixed_m_df), np=np, sp_stats=sp_stats,
        )
        sc_null_mcap = score_option2a_predictions_both_scales(
            null_r_m, null_r_z_pos, S_mcap_cal, pos_tr_a, w_tr_a, null_pm, null_pz, S_mcap_te, m_te, w_te,
            fixed_m_df=null_df, np=np, sp_stats=sp_stats,
        )

    co_is_tw = np.array([1.0 if em_by_id.get(c, {}).get("jurisdiction_exchange") == "TW" else 0.0 for c in cos_sorted], dtype=np.float64)
    tww = wn_3a * co_is_tw
    usw = wn_3a * (1.0 - co_is_tw)
    ent_sha = hashlib.sha256(",".join(cos_sorted).encode("utf-8")).hexdigest()
    pos_te = np.asarray(sc_d4c["pos_te_mask"], dtype=bool)

    scale_summaries = {}
    head_specs = [
        (PRIMARY_SCALE_HEAD, sc_d4c["het_joint_log10"], sc_d4c["het_m_log10"], sc_d4c["het_w_log10"], sc_d4c["pit_m_het"], sc_d4c["pit_w_het"], sc_d4c["pred_w_mean_het"], sc_null["het_joint_log10"]),
        (COMPANION_SCALE_HEAD, sc_d4c["homo_joint_log10"], sc_d4c["homo_m_log10"], sc_d4c["homo_w_log10"], sc_d4c["pit_m_homo"], sc_d4c["pit_w_homo"], sc_d4c["pred_w_mean_homo"], sc_null["homo_joint_log10"]),
    ]
    if sc_mcap is not None and sc_null_mcap is not None:
        head_specs.append(
            ("het_mcap_only_no_lag", sc_mcap["het_joint_log10"], sc_mcap["het_m_log10"], sc_mcap["het_w_log10"], sc_mcap["pit_m_het"], sc_mcap["pit_w_het"], sc_mcap["pred_w_mean_het"], sc_null_mcap["het_joint_log10"])
        )

    # Intercept-only null (constant mean, constant scale): the same per-row vector for every head.
    n0_vec = sc_null["homo_joint_log10"]
    nb0 = np.bincount(row_co_idx, weights=n0_vec, minlength=n_cos) / co_counts
    fs_n0 = _build_month_block_fold_scores(cos_sorted, eids, months_s, n0_vec, dp_3a, np)
    nb0_map = {c: float(nb0[i]) for i, c in enumerate(cos_sorted)}
    month_index = _build_month_series_index(row_co_idx, months_s, w_vec_3a, n_cos, np)
    month_series_null0 = _month_series_ipw_scores(month_index, n0_vec, np)

    for sh_name, j_vec, m_vec, w_vec, pm_pit, pw_pit, pw_mean, nj_vec in head_specs:
        cj = np.bincount(row_co_idx, weights=j_vec, minlength=n_cos) / co_counts
        cm = np.bincount(row_co_idx, weights=m_vec, minlength=n_cos) / co_counts
        cw = np.bincount(row_co_idx, weights=w_vec, minlength=n_cos) / co_counts
        nb = np.bincount(row_co_idx, weights=nj_vec, minlength=n_cos) / co_counts
        wse = np.bincount(row_co_idx, weights=(100.0 * (w_te - pw_mean)) ** 2, minlength=n_cos) / co_counts
        cal = compute_fast_pit_coverages_50_90_95(
            pm_pit, is_tw, pw_pit if np.any(pos_te) else None, is_tw[pos_te] if np.any(pos_te) else None, np
        )
        # Note: compute_fast_pit_coverages_50_90_95 returns m50/m90/m95 etc.; add null-safe subgroup delta/score
        sub_s = {
            "tw": float(np.sum(tww * cj) / np.sum(tww)) if np.sum(tww) > 1e-12 else None,
            "us": float(np.sum(usw * cj) / np.sum(usw)) if np.sum(usw) > 1e-12 else None,
        }
        sub_b = {
            "tw": float(np.sum(tww * nb) / np.sum(tww)) if np.sum(tww) > 1e-12 else None,
            "us": float(np.sum(usw * nb) / np.sum(usw)) if np.sum(usw) > 1e-12 else None,
        }
        sub_d = {k: (sub_s[k] - sub_b[k] if sub_s[k] is not None and sub_b[k] is not None else None) for k in ("tw", "us")}
        fs_m = _build_month_block_fold_scores(cos_sorted, eids, months_s, j_vec, dp_3a, np)
        fs_n = _build_month_block_fold_scores(cos_sorted, eids, months_s, nj_vec, dp_3a, np)
        co_map = {c: float(cj[i]) for i, c in enumerate(cos_sorted)}
        nb_map = {c: float(nb[i]) for i, c in enumerate(cos_sorted)}
        vs_null = compute_paired_comparison_with_confidence(co_map, nb_map, fs_m, fs_n, dp_3a) if (fs_m and fs_n) else None
        vs_null0 = compute_paired_comparison_with_confidence(co_map, nb0_map, fs_m, fs_n0, dp_3a) if (fs_m and fs_n0) else None
        scale_summaries[sh_name] = {
            "ipw_score_option3a": float(np.sum(wn_3a * cj)),
            "ipw_score_option3b": float(np.sum(wn_3b * cj)),
            "ipw_m_score_option3a": float(np.sum(wn_3a * cm)),
            "ipw_w_score_option3a": float(np.sum(wn_3a * cw)),
            "null_ref_ipw_score_option3a": float(np.sum(wn_3a * nb)),
            "delta_vs_null_ref": float(np.sum(wn_3a * (cj - nb))),
            "vs_null_ref_paired": vs_null,
            "subgroup_ipw_scores": sub_s,
            "subgroup_delta_vs_null_ref": sub_d,
            "calibration_pit": cal,
            "w_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn_3a * wse)))),
            "entity_universe_sha256": ent_sha,
            "company_score_vec": [float(x) for x in cj],
            "draw_prob_vec_3a": [float(dp_3a[c]) for c in cos_sorted],
            "month_block_ipw_scores": [float(x) for x in fs_m],
            "intercept_only_null_ipw_score_option3a": float(np.sum(wn_3a * nb0)),
            "delta_vs_intercept_only_null": float(np.sum(wn_3a * (cj - nb0))),
            "vs_intercept_only_null_paired": vs_null0,
            "month_series": {
                "months": list(month_index["months"]),
                "ipw_score": _month_series_ipw_scores(month_index, j_vec, np),
                "null_ref_ipw_score": _month_series_ipw_scores(month_index, nj_vec, np),
                "intercept_only_null_ipw_score": list(month_series_null0),
                "n_companies": [int(x) for x in month_index["month_company_counts"]],
            },
        }

    m_ae = np.bincount(row_co_idx, weights=100.0 * np.abs(m_te - pm_a), minlength=n_cos) / co_counts
    m_se = np.bincount(row_co_idx, weights=(100.0 * (m_te - pm_a)) ** 2, minlength=n_cos) / co_counts
    w_ae = np.bincount(row_co_idx, weights=100.0 * np.abs(w_te - sc_d4c["pred_w_med"]), minlength=n_cos) / co_counts

    extrap = compute_w5_2004_extrapolation_audit(X_metrics_te, obs_mask_te, feature_names, set(macro_cols_set), np) if (X_metrics_te is not None and obs_mask_te is not None) else {}
    pai_sec = None
    if include_pai_diagnostics:
        pai_sec = compute_pai_secondary_diagnostics(
            m_te=m_te, w_te=w_te, pred_m=pm_a, pred_z=pz_a, sc_out=sc_d4c,
            base_m_log10_het=sc_null["het_m_log10"], base_w_log10_het=sc_null["het_w_log10"],
            is_tw_arr=is_tw, entity_ids=eids, co_weights_by_row=row_w_3a,
            complexity_rank=complexity_rank, n_params=n_params, df_eff=df_eff,
            train_ipw_score=train_ipw_score,
            eval_ipw_score=scale_summaries[PRIMARY_SCALE_HEAD]["ipw_score_option3a"],
            subgroup_delta_vs_null=scale_summaries[PRIMARY_SCALE_HEAD]["subgroup_delta_vs_null_ref"],
            cal_pit_het=scale_summaries[PRIMARY_SCALE_HEAD]["calibration_pit"],
            seed=seed, np=np, sp_stats=sp_stats,
        )

    power_label = "established" if n_eff_3a >= 30.0 else "not established for the frame"
    return {
        "status": "ok",
        "entry_id": str(entry_id),
        "model_id": str(model_id),
        "topology": str(topology),
        "complexity_rank": int(complexity_rank),
        "n_params": int(n_params),
        "df_eff": float(df_eff) if df_eff is not None else float(n_params),
        "feature_names": list(feature_names),
        "feature_count_slot": max(1, len(feature_names)),
        "train_cutoff_month": str(train_cutoff_month),
        "is_refit_variant": bool(is_refit_variant),
        "eval_quadrant": str(eval_quadrant),
        "eval_side": str(eval_side),
        "tw_test_subset": str(tw_test_subset) if eval_side == "locked_test_company" else "open_train",
        "view": str(view_key),
        "n_rows": int(n_eval),
        "n_companies": int(n_cos),
        "n_tw_companies": int(np.sum(co_is_tw)),
        "n_us_companies": int(n_cos - np.sum(co_is_tw)),
        "n_eff_kish_3a": float(n_eff_3a),
        "n_eff_kish_3b": float(n_eff_3b),
        "meets_n_eff_30": bool(n_eff_3a >= 30.0),
        "frame_power_label": power_label,
        "entity_universe_sha256": ent_sha,
        "m_mae_pp": float(np.sum(wn_3a * m_ae)),
        "m_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn_3a * m_se)))),
        "w_mae_pp": float(np.sum(wn_3a * w_ae)),
        "scale_heads": scale_summaries,
        "w5_2004_extrapolation_audit": extrap,
        "pai_secondary_diagnostics": pai_sec,
    }


def compare_frozen_vs_refit_on_quadrant(frozen_result, refit_result, *, scale_head=PRIMARY_SCALE_HEAD):
    """Exact entity-universe-verified paired comparison of refit (e.g. 2022-12) minus frozen (e.g. 2018-12) on the same evaluation quadrant. Pure function."""
    sha_f = frozen_result.get("entity_universe_sha256")
    sha_r = refit_result.get("entity_universe_sha256")
    if not sha_f or sha_f != sha_r:
        raise ValueError(f"Refused: entity_universe_sha256 mismatch between frozen ({sha_f}) and refit ({sha_r})")
    sf = frozen_result["scale_heads"][scale_head]
    sr = refit_result["scale_heads"][scale_head]
    keys = [f"u_{i:05d}" for i in range(len(sf["company_score_vec"]))]
    cf = {k: float(v) for k, v in zip(keys, sf["company_score_vec"])}
    cr = {k: float(v) for k, v in zip(keys, sr["company_score_vec"])}
    dp = {k: float(p) for k, p in zip(keys, sf["draw_prob_vec_3a"])}
    comp = compute_paired_comparison_with_confidence(
        cr, cf, sr["month_block_ipw_scores"], sf["month_block_ipw_scores"], dp
    )
    return {
        "eval_quadrant": frozen_result["eval_quadrant"],
        "view": frozen_result["view"],
        "scale_head": scale_head,
        "frozen_entry_id": frozen_result["entry_id"],
        "refit_entry_id": refit_result["entry_id"],
        "entity_universe_sha256": sha_f,
        "frame_power_label": frozen_result["frame_power_label"],
        "refit_minus_frozen": comp,
    }


def align_locked_test_entries(paths, config, argv, *, horizons=ACTIVE_HORIZONS_V5, confirm_fn=None):
    """Fail-closed Stage 6 locked-test alignment writing strictly to `processed/aligned_locked_test/` (NEVER touching `aligned_base/` or frozen locks). Requires `LOCKED_TEST_OPENED_*` in `opening_ledger.tsv`."""
    ledger_path = paths["processed_dir"] / "locks" / "opening_ledger.tsv"
    ledger = inspect_authorized_open_quadrants(ledger_path)
    if not ledger["authorized_locked_test"]:
        raise LockViolationError(
            "Refused align_locked_test_entries: zero locked-test quadrants authorized by LOCKED_TEST_OPENED_* in opening_ledger.tsv"
        )

    locks_dir = paths["processed_dir"] / "locks"
    em_path = locks_dir / "entity_master_v1.tsv"
    cal_path = locks_dir / "calendar_master_v1.tsv"
    if not em_path.is_file() or not cal_path.is_file():
        raise FileNotFoundError("Missing frozen entity_master_v1.tsv or calendar_master_v1.tsv")

    out_dir = paths["processed_dir"] / DEFAULT_STAGE6_ALIGN_SUBDIR
    entries_path = out_dir / "entries_monthly_locked_test.tsv"
    fund_path = out_dir / "sec_fundamentals_locked_test.tsv"
    tier1_path = out_dir / "aligned_tier1_locked_test.tsv"
    tier2_path = out_dir / "aligned_tier2_locked_test.tsv"
    summary_path = out_dir / "align_locked_test_summary.json"
    manifest_path = out_dir / "align_locked_test_input_manifest.tsv"
    targets = [entries_path, fund_path, tier1_path, tier2_path, summary_path, manifest_path]
    actions = decide_batch_overwrite_action(
        targets,
        overwrite=bool(config.get("overwrite", False)),
        overwrite_mode=str(config.get("overwrite_mode", "confirm")),
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )

    entity_master_rows = _load_tsv_bounded(em_path, max_rows=50_000)
    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"
    sealed_tw_dir = sealed_root / "twse_fmsrfk"
    sealed_av_dir = sealed_root / "av_us"
    raw_stage3 = paths["raw_dir"] / "stage3_prices"

    # Symmetric fail-closed disjointness gate BEFORE reading ANY sealed price file or retaining outputs
    sealed_audit = count_sealed_locked_test_files_on_disk(sealed_tw_dir, sealed_av_dir, entity_master_rows)
    if sealed_audit["train_companies_touched"] > 0 or sealed_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Refused align_locked_test_entries: sealed directory contamination {sealed_audit}")
    if all(actions[p] == "retain" for p in targets):
        return {"status": "retained_existing", "outputs_retained": len(targets), "requests_sent": 0}

    calendar_rows = _load_tsv_bounded(cal_path, max_rows=5_000)
    cal_by_month = {r["month"]: r for r in calendar_rows}
    calendar_months = [r["month"] for r in calendar_rows]
    train_eids = {r["entity_id"] for r in entity_master_rows if r.get("side") == "train_company"}

    reused_syms = find_reused_primary_symbols(entity_master_rows)
    cross_side_syms = find_cross_side_symbol_collisions(entity_master_rows)
    lt_by_tw_sym = {
        r["primary_symbol"].strip().upper(): r
        for r in entity_master_rows
        if r.get("jurisdiction_exchange") == "TW"
        and r.get("side") == "locked_test_company"
        and not any(("TW", s) in cross_side_syms for s in _extract_row_symbols(r))
    }
    lt_by_us_sym = {
        r["primary_symbol"].strip().upper(): r
        for r in entity_master_rows
        if r.get("jurisdiction_exchange") == "US"
        and r.get("side") == "locked_test_company"
        and ("US", r["primary_symbol"].strip().upper()) not in reused_syms
        and not any(("US", s) in cross_side_syms for s in _extract_row_symbols(r))
    }

    fetched_tw_syms = sorted({p.stem.split("_")[0].strip().upper() for p in sealed_tw_dir.glob("*.json")}) if sealed_tw_dir.is_dir() else []
    fetched_us_syms = sorted({p.name.replace("_monthly_adj.json", "").strip().upper() for p in sealed_av_dir.glob("*_monthly_adj.json")}) if sealed_av_dir.is_dir() else []
    fetched_entities = []
    for sym in fetched_tw_syms:
        if sym in lt_by_tw_sym:
            fetched_entities.append(lt_by_tw_sym[sym])
    for sym in fetched_us_syms:
        if sym in lt_by_us_sym:
            fetched_entities.append(lt_by_us_sym[sym])
    fetched_entities = canonical_sort_records(fetched_entities, ("entity_id",))
    if not fetched_entities:
        raise FileNotFoundError("No fetched locked_test_company raw files found under raw/stage4_locked_test_prices/")
    fetched_eid_set = {e["entity_id"] for e in fetched_entities}
    if not fetched_eid_set.isdisjoint(train_eids):
        raise LockViolationError("Refused: locked_test alignment overlapped train_company entity_ids")

    macro_rows, macro_lookup, defl_ctx = build_stage2_macro_monthly_panel(
        paths["raw_dir"] / "stage2_measures",
        calendar_months,
        base_year=2025,
        stage4_macro_dir=paths["raw_dir"] / "stage4_macro",
        stage4_academic_dir=paths["raw_dir"] / "stage4_academic",
    )

    tw_twt_dir = raw_stage3 / "twse_twt49u"
    tw_tauu_dir = raw_stage3 / "twse_twtauu"
    tw_tb8_dir = raw_stage3 / "twse_twtb8u"
    tw_tauu_det_dir = sealed_root / "twse_twtauu_detail"
    tw_twt49u_det_dir = sealed_root / "twse_twt49u_detail"

    def _load_ok_jsons(directory, glob_pat):
        items = []
        if directory.is_dir():
            for p in sorted(directory.glob(glob_pat)):
                try:
                    doc = json.loads(p.read_text(encoding="utf-8"))
                    if str(doc.get("stat") or "").strip().upper() == "OK":
                        items.append(doc)
                except Exception:
                    continue
        return items

    def _load_detail_jsons(directory):
        out_m = {}
        if directory.is_dir():
            for p in sorted(directory.glob("*.json")):
                parts = p.stem.split("_", 1)
                if len(parts) == 2:
                    try:
                        out_m[(parts[0].upper(), parts[1])] = json.loads(p.read_text(encoding="utf-8"))
                    except Exception:
                        continue
        return out_m

    twt_events_by_code = parse_twse_twt49u_events(
        _load_ok_jsons(tw_twt_dir, "twt49u_*.json"),
        detail_by_key=parse_twse_twt49u_detail_payloads(_load_detail_jsons(tw_twt49u_det_dir)),
    )
    for m_ev_map in (
        parse_twse_twtauu_events(_load_ok_jsons(tw_tauu_dir, "twtauu_*.json"), detail_by_key=parse_twse_twtauu_detail_payloads(_load_detail_jsons(tw_tauu_det_dir))),
        parse_twse_twtb8u_events(_load_ok_jsons(tw_tb8_dir, "twtb8u_*.json")),
    ):
        for c_ev, evs_l in m_ev_map.items():
            twt_events_by_code.setdefault(c_ev, []).extend(evs_l)
    for c_ev in twt_events_by_code:
        twt_events_by_code[c_ev].sort(key=lambda x: x[0])

    mi_close_by_sym, bwibbu_by_sym, mi_months_loaded, bwibbu_months_loaded, tw_panel_audit = _load_stage4_tw_train_panels(
        paths["raw_dir"] / "stage4_tw_mi_index",
        paths["raw_dir"] / "stage4_tw_valuations",
        fetched_tw_syms,
        return_audit=True,
    )

    target_ciks = {
        str(e["sec_cik"]).zfill(10): e["entity_id"]
        for e in fetched_entities
        if str(e.get("sec_cik") or "").strip().isdigit()
    }
    sec_sub_zip = paths["raw_dir"] / "sec_bulk" / "submissions.zip"
    sec_cf_zip = paths["raw_dir"] / "sec_bulk" / "companyfacts.zip"
    hist_filer_by_cik = extract_historical_sec_filer_statuses_from_zip(sec_sub_zip, list(target_ciks)) if (target_ciks and sec_sub_zip.is_file()) else {}

    us_splits_by_eid = {}
    for ent in fetched_entities:
        if ent.get("jurisdiction_exchange") == "US":
            sym = ent["primary_symbol"].strip()
            spl_p = sealed_av_dir / f"{sym}_splits.json"
            if spl_p.is_file():
                us_splits_by_eid[ent["entity_id"]] = _extract_us_split_events_from_doc(json.loads(spl_p.read_text(encoding="utf-8")))

    sec_fund_rows_all = []
    fund_by_entity = {}
    asc842_fy_by_entity = {}
    if target_ciks and sec_cf_zip.is_file():
        with zipfile.ZipFile(sec_cf_zip) as zf:
            cf_avail = set(zf.namelist())
            for cik10, eid in sorted(target_ciks.items()):
                fname = f"CIK{cik10}.json"
                if fname not in cf_avail:
                    continue
                cf_doc = json.loads(zf.read(fname).decode("utf-8"))
                fye = hist_filer_by_cik.get(cik10, {}).get("fiscal_year_end_mmdd", "")
                frows, adopted_fy, _ent_audit = parse_sec_companyfacts_for_entity(
                    eid, cik10, cf_doc, fiscal_year_end_mmdd=fye, us_split_events=us_splits_by_eid.get(eid, ()), return_audit=True
                )
                sec_fund_rows_all.extend(frows)
                fund_by_entity[eid] = sorted(frows, key=lambda r: (r["period_end"], r["form"], r.get("filed_date", "")))
                asc842_fy_by_entity[eid] = adopted_fy

    entries_out, tier1_out, tier2_out = [], [], []
    t1_status_c = Counter()
    t2_status_c = Counter()
    tw_n_aligned = us_n_aligned = 0
    for ent in fetched_entities:
        if ent.get("side") != "locked_test_company":
            raise LockViolationError(f"Non-locked-test entity {ent.get('entity_id')} entered align_locked_test_entries")
        eid = ent["entity_id"]
        jx = ent["jurisdiction_exchange"]
        sym = ent["primary_symbol"].strip()
        sym_up = sym.upper()
        cik_raw = str(ent.get("sec_cik") or "").strip()
        cik10 = cik_raw.zfill(10) if cik_raw.isdigit() else ""
        sec_meta = hist_filer_by_cik.get(cik10, {})
        home_iso2 = _map_home_economy_iso2(ent, sec_meta)
        ipo = str(ent.get("ipo_date") or "").strip()
        delist = str(ent.get("delisting_date") or "").strip()
        delist_ym = delist[:7] if len(delist) >= 7 else ""

        if jx == "US":
            us_n_aligned += 1
            adj_doc = json.loads((sealed_av_dir / f"{sym}_monthly_adj.json").read_text(encoding="utf-8"))
            spl_p = sealed_av_dir / f"{sym}_splits.json"
            spl_doc = json.loads(spl_p.read_text(encoding="utf-8")) if spl_p.is_file() else {}
            raw_entries, _meta = compute_split_only_adjusted_us_entries(adj_doc, spl_doc, ipo_date=ipo, delisting_date=delist, end_month_cap=WINDOW_END_MONTH)
            source_id, currency = "alpha_vantage", "USD"
        else:
            tw_n_aligned += 1
            fms_payloads = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(sealed_tw_dir.glob(f"{sym}_*.json"))]
            raw_entries, _meta = compute_split_only_adjusted_tw_entries(
                fms_payloads, twt_events_by_code.get(sym, []), ipo_date=ipo, delisting_date=delist, end_month_cap=WINDOW_END_MONTH, mi_close_by_month=mi_close_by_sym.get(sym_up, {})
            )
            source_id, currency = "twse_taiwan", "TWD"

        snap_filer = str(ent.get("domestic_vs_foreign_filer") or "unknown").strip() or "unknown"
        fs18 = sec_meta["filer_status_2018_hist"] if (cik10 and cik10 in hist_filer_by_cik) else "unknown"
        fs22 = sec_meta["filer_status_2022_hist"] if (cik10 and cik10 in hist_filer_by_cik) else "unknown"
        ms18 = build_cutoff_safe_hist_model_stratum(ent, 2018, fs18)
        ms22 = build_cutoff_safe_hist_model_stratum(ent, 2022, fs22)
        adopted_fy = asc842_fy_by_entity.get(eid, "")
        ent_funds = fund_by_entity.get(eid, [])
        ent_bwibbu = bwibbu_by_sym.get(sym_up, {})
        sic_code = sec_meta.get("sic", "")
        form_8k_months = sec_meta.get("form_8k_months", [])
        is_adr_f6 = bool(sec_meta.get("has_f6_adr", False))
        ent_us_splits = us_splits_by_eid.get(eid, ())

        ent_by_month, adj_div_by_month, adj_shares_by_month = {}, {}, {}
        prev_w = prev_m = prev_ym = None
        for er in raw_entries:
            ym = er["month"]
            adj_div_by_month[ym] = (er["dividend_amount"] / er["cum_split_factor_to_latest"]) if (er["dividend_amount"] is not None and er["cum_split_factor_to_latest"] > 0) else None
            if jx == "TW" and er.get("implied_shares_fmsrfk") and er["implied_shares_fmsrfk"] > 0.0:
                adj_shares_by_month[ym] = er["implied_shares_fmsrfk"] * er["cum_split_factor_to_latest"]
            win_divs = [adj_div_by_month.get(add_months(ym, -k), 0.0) for k in range(12)]
            ttm_div_yield = (math.fsum(win_divs) / er["adj_close"]) if (add_months(ym, -11) in adj_div_by_month and er["adj_close"] and er["adj_close"] > 0.0 and all(dv is not None for dv in win_divs)) else None
            cal = cal_by_month.get(ym, {})
            tw_oct2008 = "yes" if (jx == "TW" and ym == "2008-10") else "no"
            asc842_active = "yes" if (adopted_fy and int(ym[:4]) >= int(adopted_fy)) else ("no" if adopted_fy else "not_applicable")
            entries_out.append({
                "entity_id": eid, "jurisdiction_exchange": jx, "home_economy_iso2": home_iso2, "primary_symbol": sym, "sec_cik": cik10,
                "side": ent["side"], "train_cv_fold": ent.get("train_cv_fold", ""), "sampling_stratum_id": ent["sampling_stratum_id"],
                "model_stratum_id_2018_hist": ms18, "model_stratum_id_2022_hist": ms22,
                "filer_status_2018_hist": fs18, "filer_status_2022_hist": fs22,
                "filer_status_diff_vs_2026_2018": "yes" if (fs18 != "unknown" and fs18 != snap_filer) else "no",
                "filer_status_diff_vs_2026_2022": "yes" if (fs22 != "unknown" and fs22 != snap_filer) else "no",
                "month": ym, "source_id": source_id, "currency": currency,
                "raw_open": _fmt_float(er["raw_open"], 6), "raw_high": _fmt_float(er["raw_high"], 6),
                "raw_low": _fmt_float(er["raw_low"], 6), "raw_close": _fmt_float(er["raw_close"], 6),
                "raw_vwap": _fmt_float(er.get("raw_vwap"), 6), "volume": _fmt_float(er["volume"], 2),
                "trade_value_local": _fmt_float(er.get("trade_value_local"), 2), "monthly_turnover_pct": _fmt_float(er.get("monthly_turnover_pct"), 4),
                "implied_shares_fmsrfk": _fmt_float(er.get("implied_shares_fmsrfk"), 2), "dividend_amount": _fmt_float(er["dividend_amount"], 6),
                "split_factor_in_month": _fmt_float(er["split_factor_in_month"], 8), "cum_split_factor_to_latest": _fmt_float(er["cum_split_factor_to_latest"], 8),
                "adj_open": _fmt_float(er["adj_open"], 6), "adj_high": _fmt_float(er["adj_high"], 6),
                "adj_low": _fmt_float(er["adj_low"], 6), "adj_close": _fmt_float(er["adj_close"], 6),
                "adj_anchor_prior_close": _fmt_float(er["adj_anchor_prior_close"], 6), "anchor_basis": er["anchor_basis"],
                "has_split_in_month": er["has_split_in_month"], "split_effective_date": er["split_effective_date"],
                "intra_month_split_hl_contaminated": er["intra_month_split_hl_contaminated"],
                "twse_combined_rights_cash_event": er["twse_combined_rights_cash_event"], "entry_hl_status": er["entry_hl_status"],
                "twse_price_limit_regime": cal.get("twse_price_limit_regime", "") if jx == "TW" else "not_applicable",
                "twse_oct2008_down_limit_3_5pct": tw_oct2008, "asc842_adopted_fy": adopted_fy,
                "asc842_active_in_month": asc842_active, "m1_reg_d_break_flag": cal.get("m1_reg_d_break_flag", ""),
            })
            t1_y_hi = t1_y_lo = t1_m = t1_w = None
            if er["entry_hl_status"] == "intra_month_split_unadjusted_hl":
                t1_status = "target_intra_month_split_unadjusted_hl"
            elif er["entry_hl_status"] == "partial_month_ipo_or_delisting":
                t1_status = "target_partial_month_excluded"
            elif er["adj_anchor_prior_close"] is None:
                t1_status = "target_missing_prior_month_anchor"
            elif er["entry_hl_status"] == "ok_full_month":
                tgt = compute_midpoint_and_gap_target(er["adj_high"], er["adj_low"], er["adj_anchor_prior_close"])
                t1_y_hi, t1_y_lo, t1_m, t1_w = tgt["y_high"], tgt["y_low"], tgt["m_direction"], tgt["w_gap"]
                t1_status = "observed_full_month"
            else:
                t1_status = "target_invalid_price_envelope"
            lag1_w = prev_w if (prev_ym is not None and add_months(prev_ym, 1) == ym) else None
            lag1_m = prev_m if (prev_ym is not None and add_months(prev_ym, 1) == ym) else None
            ent_by_month[ym] = {"er": er, "cal": cal, "tw_oct2008": tw_oct2008, "asc842_active": asc842_active, "lag1_w": lag1_w, "lag1_m": lag1_m, "ttm_div_yield": ttm_div_yield}
            prev_w, prev_m, prev_ym = (t1_w, t1_m, ym) if t1_status == "observed_full_month" else (None, None, ym)

            m_row = macro_lookup.get((home_iso2, ym))
            if m_row:
                m_ends = [x for x in (ym, m_row["bis_credit_period_end"], m_row["bis_spp_period_end"], m_row["us_corp_profits_period_end"], m_row["us_fed_q_period_end"], m_row["imf_annual_period_end"]) if x]
                max_m_end = max(m_ends) if m_ends else ym
                m_miss = ""
                m_mask_18 = "period_ends_after_cutoff" if (ym <= CUTOFF_2018 and max_m_end > CUTOFF_2018) else "no"
                m_mask_22 = "period_ends_after_cutoff" if (ym <= CUTOFF_2022 and max_m_end > CUTOFF_2022) else "no"
            else:
                max_m_end, m_miss, m_mask_18, m_mask_22 = "", "source_unavailable", "no", "no"

            f_stmt = _select_latest_statement_fundamental(ent_funds, ym, mode="tier1_covering")
            f_ann_stmt = _select_latest_annual_fundamental(ent_funds, ym, mode="tier1_covering")
            f_shares = _select_latest_shares_fundamental(ent_funds, ym, mode="tier1_covering")
            f_pub_float = _select_latest_public_float_fundamental(ent_funds, ym, mode="tier1_covering")
            f_exp_vol = _select_latest_expected_vol_fundamental(ent_funds, ym, mode="tier1_covering")
            tracks_t1 = [r for r in (f_stmt, f_ann_stmt, f_shares, f_pub_float, f_exp_vol) if r and r.get("period_end_month")]
            if tracks_t1:
                f_end = max(r["period_end_month"] for r in tracks_t1)
                f_row_meta = next(r for r in tracks_t1 if r["period_end_month"] == f_end)
                f_miss = ""
                f_mask_18 = "period_ends_after_cutoff" if (ym <= CUTOFF_2018 and f_end > CUTOFF_2018) else "no"
                f_mask_22 = "period_ends_after_cutoff" if (ym <= CUTOFF_2022 and f_end > CUTOFF_2022) else "no"
            else:
                f_row_meta, f_end, f_mask_18, f_mask_22 = None, "", "no", "no"
                f_miss = "not_reported" if jx == "US" else ("twse_bwibbu_and_fmsrfk_derived" if (ym in ent_bwibbu or er.get("implied_shares_fmsrfk")) else "twse_historical_fundamentals_unavailable")

            sh_iss_adj, t1_sh_override = None, None
            ym_m12 = add_months(ym, -12)
            if jx == "TW":
                s_now, s_p12 = adj_shares_by_month.get(ym), adj_shares_by_month.get(ym_m12)
                if s_now and s_p12 and s_now > 0.0 and s_p12 > 0.0:
                    sh_iss_adj = math.log(s_now / s_p12)
            elif f_shares and f_shares["shares_outstanding"]:
                sh_now_adj, _ = _causal_split_adjusted_shares_at_month(f_shares, ym, ent_funds, ent_us_splits)
                t1_sh_override = sh_now_adj
                f_p12 = _select_latest_shares_fundamental(ent_funds, ym_m12, mode="tier1_covering")
                if f_p12 is not None and f_p12 is not f_shares and 6 <= (_ym_index(f_shares["period_end"][:7]) - _ym_index(f_p12["period_end"][:7])) <= 18:
                    sh_p12_adj, _ = _causal_split_adjusted_shares_at_month(f_p12, ym, ent_funds, ent_us_splits)
                    if sh_now_adj and sh_p12_adj and sh_now_adj > 0.0 and sh_p12_adj > 0.0:
                        sh_iss_adj = math.log(sh_now_adj / sh_p12_adj)

            firm_t1 = _compute_firm_metrics_at_month(
                jx=jx, currency=currency, home_iso2=home_iso2, month=ym, er=er, f_row=f_stmt, f_ann=f_ann_stmt,
                defl_ctx=defl_ctx, bwibbu_rec=ent_bwibbu.get(ym), ttm_div_yield=ttm_div_yield, share_issuance_12m_adj=sh_iss_adj,
                sic_code=sic_code, form_8k_months=form_8k_months, f_shares=f_shares, f_pub_float=f_pub_float, f_exp_vol=f_exp_vol,
                shares_at_month_override=t1_sh_override, causal_deflation=True, is_adr=is_adr_f6,
            )
            t1_incalc = {tok.strip() for part in (f_stmt, f_shares) if part and part.get("incalculable_reason") for tok in str(part["incalculable_reason"]).split(";") if tok.strip()}
            t1_rec = {
                "entity_id": eid, "jurisdiction_exchange": jx, "home_economy_iso2": home_iso2, "side": ent["side"],
                "train_cv_fold": ent.get("train_cv_fold", ""), "sampling_stratum_id": ent["sampling_stratum_id"],
                "model_stratum_id_2018_hist": ms18, "model_stratum_id_2022_hist": ms22, "month": ym,
                "cutoff_2018_role": cal.get("cutoff_2018_role", ""), "cutoff_2022_role": cal.get("cutoff_2022_role", ""),
                "closed_until_precovid_selection": cal.get("closed_until_precovid_selection", ""), "target_status": t1_status,
                "y_high": _fmt_float(t1_y_hi, 8), "y_low": _fmt_float(t1_y_lo, 8), "m_direction": _fmt_float(t1_m, 8), "w_gap": _fmt_float(t1_w, 8),
                "lag1_w_gap": _fmt_float(lag1_w, 8), "lag1_m_direction": _fmt_float(lag1_m, 8), "trailing_12m_div_yield": _fmt_float(ttm_div_yield, 6),
                "twse_price_limit_regime": cal.get("twse_price_limit_regime", "") if jx == "TW" else "not_applicable",
                "twse_oct2008_down_limit_3_5pct": tw_oct2008, "asc842_adopted_fy": adopted_fy, "asc842_active_in_month": asc842_active,
                "macro_input_period_end": max_m_end, "macro_missing_reason": m_miss, "macro_tier1_masked_2018": m_mask_18, "macro_tier1_masked_2022": m_mask_22,
                "cbpol_rate": m_row["cbpol_rate"] if m_row else "", "us_fedfunds_rate": m_row["us_fedfunds_rate"] if m_row else "",
                "us_10y_cmt_yield": m_row["us_10y_cmt_yield"] if m_row else "", "us_yield_curve_10y_3m": m_row["us_yield_curve_10y_3m"] if m_row else "",
                "ea_10y_yield": m_row["ea_10y_yield"] if m_row else "", "cpi_12m_pct_bis": m_row["cpi_12m_pct_bis"] if m_row else "",
                "us_pce_12m_pct": m_row["us_pce_12m_pct"] if m_row else "", "imf_cpi_annual_pct": m_row["imf_cpi_annual_pct"] if m_row else "",
                "bis_credit_priv_gdp_adj_a": m_row["bis_credit_priv_gdp_adj_a"] if m_row else "", "bis_credit_gap_adj_a": m_row["bis_credit_gap_adj_a"] if m_row else "",
                "bis_dsr_priv": m_row["bis_dsr_priv"] if m_row else "", "imf_gov_debt_gdp": m_row["imf_gov_debt_gdp"] if m_row else "",
                "imf_real_gdp_growth": m_row["imf_real_gdp_growth"] if m_row else "", "imf_current_account_gdp": m_row["imf_current_account_gdp"] if m_row else "",
                "us_rdpi_12m_pct": m_row["us_rdpi_12m_pct"] if m_row else "", "us_corp_profits_12m_pct": m_row["us_corp_profits_12m_pct"] if m_row else "",
                "us_unemp_rate": m_row["us_unemp_rate"] if m_row else "", "us_ip_12m_pct": m_row["us_ip_12m_pct"] if m_row else "",
                "us_m2_12m_pct": m_row["us_m2_12m_pct"] if m_row else "", "bis_real_eer_broad": m_row["bis_real_eer_broad"] if m_row else "",
                "bis_spp_yoy_pct": m_row["bis_spp_yoy_pct"] if m_row else "", "deflation_tier": m_row["deflation_tier"] if m_row else "missing",
                "deflation_method_flag": m_row["deflation_method_flag"] if m_row else "missing",
                "fund_input_period_start": f_row_meta["period_start"][:7] if f_row_meta else "", "fund_input_period_end": f_end,
                "fund_form": f_row_meta["form"] if f_row_meta else "", "fund_missing_reason": f_miss,
                "fund_tier1_masked_2018": f_mask_18, "fund_tier1_masked_2022": f_mask_22,
                "raw_unadj_mcap_local": firm_t1["raw_unadj_mcap_local"], "real_2025_usd_mcap_fx": firm_t1["real_2025_usd_mcap_fx"],
                "mcap_deflation_tier": firm_t1["mcap_deflation_tier"], "mcap_deflation_method_flag": firm_t1["mcap_deflation_method_flag"],
                "mcap_incalculable_reason": firm_t1["mcap_incalculable_reason"], "book_to_market": firm_t1["book_to_market"],
                "operating_margin": firm_t1["operating_margin"], "roa": firm_t1["roa"], "debt_to_assets": firm_t1["debt_to_assets"],
                "debt_ex_op_lease_to_assets_ex_rou": firm_t1["debt_ex_op_lease_to_assets_ex_rou"], "capex_to_assets": firm_t1["capex_to_assets"],
                "fund_incalculable_reason": ";".join(sorted(t1_incalc)),
            }
            for col in STAGE4_ALIGNED_MACRO_COLS:
                t1_rec[col] = m_row.get(col, "") if m_row else ""
            for col in STAGE4_ALIGNED_FIRM_COLS:
                t1_rec[col] = firm_t1.get(col, "")
            tier1_out.append(t1_rec)
            t1_status_c[t1_status] += 1

        unresolved_breaks = sorted(m for m, c in ent_by_month.items() if c["er"]["entry_hl_status"] in ("unresolved_split", "unresolved_combined_qxi"))
        for buy_ym in sorted(ent_by_month):
            buy_ctx = ent_by_month[buy_ym]
            buy_er = buy_ctx["er"]
            buy_anchor = buy_er["adj_close"]
            m_opt_b, m_b_end = _select_macro_row_option_b(macro_lookup, home_iso2, buy_ym)
            f_stmt_b = _select_latest_statement_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_ann_b = _select_latest_annual_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_shares_b = _select_latest_shares_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_pub_float_b = _select_latest_public_float_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_exp_vol_b = _select_latest_expected_vol_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            t2_ends = [r["period_end_month"] for r in (f_stmt_b, f_ann_b, f_shares_b, f_pub_float_b, f_exp_vol_b) if r and r.get("period_end_month")]
            f_b_end = max(t2_ends) if t2_ends else ""
            t2_filed = [(_share_filed_date(tr_r) if tr_k == "sh" else str(tr_r.get("filed_date") or "").strip()) for tr_k, tr_r in (("stmt", f_stmt_b), ("ann", f_ann_b), ("sh", f_shares_b), ("pf", f_pub_float_b), ("ev", f_exp_vol_b)) if tr_r]
            t2_filed = [fd for fd in t2_filed if len(fd) >= 10]
            f_b_filed = max(t2_filed) if t2_filed else ""
            f_b_miss = "" if t2_ends else ("not_reported" if jx == "US" else ("twse_bwibbu_and_fmsrfk_derived" if (buy_ym in ent_bwibbu or buy_er.get("implied_shares_fmsrfk")) else "twse_historical_fundamentals_unavailable"))
            b_sh_iss_adj, t2_sh_override = None, None
            buy_m12 = add_months(buy_ym, -12)
            if jx == "TW":
                sn, sp = adj_shares_by_month.get(buy_ym), adj_shares_by_month.get(buy_m12)
                if sn and sp and sn > 0.0 and sp > 0.0:
                    b_sh_iss_adj = math.log(sn / sp)
            elif f_shares_b and f_shares_b["shares_outstanding"]:
                sh_now_b, _ = _causal_split_adjusted_shares_at_month(f_shares_b, buy_ym, ent_funds, ent_us_splits)
                t2_sh_override = sh_now_b
                f_p12 = _select_latest_shares_fundamental(ent_funds, buy_m12, mode="tier2_option_b")
                if f_p12 is not None and f_p12 is not f_shares_b and 6 <= (_ym_index(f_shares_b["period_end"][:7]) - _ym_index(f_p12["period_end"][:7])) <= 18:
                    sh_p12_b, _ = _causal_split_adjusted_shares_at_month(f_p12, buy_ym, ent_funds, ent_us_splits)
                    if sh_now_b and sh_p12_b and sh_now_b > 0.0 and sh_p12_b > 0.0:
                        b_sh_iss_adj = math.log(sh_now_b / sh_p12_b)
            firm_t2 = _compute_firm_metrics_at_month(
                jx=jx, currency=currency, home_iso2=home_iso2, month=buy_ym, er=buy_er, f_row=f_stmt_b, f_ann=f_ann_b,
                defl_ctx=defl_ctx, bwibbu_rec=ent_bwibbu.get(buy_ym), ttm_div_yield=buy_ctx["ttm_div_yield"], share_issuance_12m_adj=b_sh_iss_adj,
                sic_code=sic_code, form_8k_months=form_8k_months, f_shares=f_shares_b, f_pub_float=f_pub_float_b, f_exp_vol=f_exp_vol_b,
                shares_at_month_override=t2_sh_override, causal_deflation=True, is_adr=is_adr_f6,
            )
            t2_incalc = {tok.strip() for part in (f_stmt_b, f_shares_b) if part and part.get("incalculable_reason") for tok in str(part["incalculable_reason"]).split(";") if tok.strip()}
            for h in horizons:
                sell_ym = add_months(buy_ym, int(h))
                t2_y_hi = t2_y_lo = t2_m = t2_w = None
                if sell_ym > WINDOW_END_MONTH:
                    t2_status = "target_sell_month_beyond_window"
                elif delist_ym and sell_ym > delist_ym:
                    t2_status = "target_delisted_during_hold"
                elif sell_ym not in ent_by_month:
                    t2_status = "target_delisted_during_hold" if (ent.get("active_or_delisted") == "delisted" and sell_ym > max(ent_by_month)) else "target_price_source_unavailable"
                elif jx == "TW" and buy_er["entry_hl_status"] in ("unresolved_split", "unresolved_combined_qxi", "intra_month_split_unadjusted_hl") and not buy_er.get("close_is_mi_index", True):
                    t2_status = "target_buy_anchor_split_vwap_contaminated"
                elif jx == "TW" and any(buy_ym < um <= sell_ym for um in unresolved_breaks):
                    t2_status = "target_spans_unresolved_split_break"
                else:
                    s_er = ent_by_month[sell_ym]["er"]
                    if s_er["entry_hl_status"] == "intra_month_split_unadjusted_hl":
                        t2_status = "target_intra_month_split_unadjusted_hl"
                    elif s_er["entry_hl_status"] == "partial_month_ipo_or_delisting":
                        t2_status = "target_partial_month_excluded"
                    elif s_er["entry_hl_status"] == "ok_full_month":
                        tgt2 = compute_midpoint_and_gap_target(s_er["adj_high"], s_er["adj_low"], buy_anchor)
                        t2_y_hi, t2_y_lo, t2_m, t2_w = tgt2["y_high"], tgt2["y_low"], tgt2["m_direction"], tgt2["w_gap"]
                        t2_status = "observed_full_month"
                    else:
                        t2_status = "target_invalid_price_envelope"
                t2_rec = {
                    "entity_id": eid, "jurisdiction_exchange": jx, "home_economy_iso2": home_iso2, "side": ent["side"],
                    "train_cv_fold": ent.get("train_cv_fold", ""), "sampling_stratum_id": ent["sampling_stratum_id"],
                    "model_stratum_id_2018_hist": ms18, "model_stratum_id_2022_hist": ms22,
                    "buy_month": buy_ym, "horizon_months": str(h), "sell_month": sell_ym,
                    "cutoff_2018_pair_role": _classify_cutoff_pair_role(buy_ym, sell_ym, h, CUTOFF_2018),
                    "cutoff_2022_pair_role": _classify_cutoff_pair_role(buy_ym, sell_ym, h, CUTOFF_2022),
                    "target_status": t2_status,
                    "y_high": _fmt_float(t2_y_hi, 8), "y_low": _fmt_float(t2_y_lo, 8), "m_direction": _fmt_float(t2_m, 8), "w_gap": _fmt_float(t2_w, 8),
                    "lag1_w_gap": _fmt_float(buy_ctx["lag1_w"], 8), "lag1_m_direction": _fmt_float(buy_ctx["lag1_m"], 8),
                    "trailing_12m_div_yield": _fmt_float(buy_ctx["ttm_div_yield"], 6),
                    "twse_price_limit_regime_buy": buy_ctx["cal"].get("twse_price_limit_regime", "") if jx == "TW" else "not_applicable",
                    "twse_oct2008_down_limit_3_5pct_sell": "yes" if (jx == "TW" and sell_ym == "2008-10") else "no",
                    "asc842_active_at_buy": buy_ctx["asc842_active"],
                    "macro_input_period_end": m_b_end, "macro_missing_reason": "" if m_opt_b else "source_unavailable",
                    "cbpol_rate": m_opt_b["cbpol_rate"] if m_opt_b else "", "us_fedfunds_rate": m_opt_b["us_fedfunds_rate"] if m_opt_b else "",
                    "us_10y_cmt_yield": m_opt_b["us_10y_cmt_yield"] if m_opt_b else "", "us_yield_curve_10y_3m": m_opt_b["us_yield_curve_10y_3m"] if m_opt_b else "",
                    "ea_10y_yield": m_opt_b["ea_10y_yield"] if m_opt_b else "", "cpi_12m_pct_bis": m_opt_b["cpi_12m_pct_bis"] if m_opt_b else "",
                    "us_pce_12m_pct": m_opt_b["us_pce_12m_pct"] if m_opt_b else "", "imf_cpi_annual_pct": m_opt_b["imf_cpi_annual_pct"] if m_opt_b else "",
                    "bis_credit_priv_gdp_adj_a": m_opt_b["bis_credit_priv_gdp_adj_a"] if m_opt_b else "", "bis_credit_gap_adj_a": m_opt_b["bis_credit_gap_adj_a"] if m_opt_b else "",
                    "bis_dsr_priv": m_opt_b["bis_dsr_priv"] if m_opt_b else "", "imf_gov_debt_gdp": m_opt_b["imf_gov_debt_gdp"] if m_opt_b else "",
                    "imf_real_gdp_growth": m_opt_b["imf_real_gdp_growth"] if m_opt_b else "", "imf_current_account_gdp": m_opt_b["imf_current_account_gdp"] if m_opt_b else "",
                    "us_rdpi_12m_pct": m_opt_b["us_rdpi_12m_pct"] if m_opt_b else "", "us_corp_profits_12m_pct": m_opt_b["us_corp_profits_12m_pct"] if m_opt_b else "",
                    "us_unemp_rate": m_opt_b["us_unemp_rate"] if m_opt_b else "", "us_ip_12m_pct": m_opt_b["us_ip_12m_pct"] if m_opt_b else "",
                    "us_m2_12m_pct": m_opt_b["us_m2_12m_pct"] if m_opt_b else "", "bis_real_eer_broad": m_opt_b["bis_real_eer_broad"] if m_opt_b else "",
                    "bis_spp_yoy_pct": m_opt_b["bis_spp_yoy_pct"] if m_opt_b else "", "deflation_tier": m_opt_b["deflation_tier"] if m_opt_b else "missing",
                    "deflation_method_flag": m_opt_b["deflation_method_flag"] if m_opt_b else "missing",
                    "fund_input_period_end": f_b_end, "fund_filed_date": f_b_filed, "fund_missing_reason": f_b_miss,
                    "real_2025_usd_mcap_fx": firm_t2["real_2025_usd_mcap_fx"], "mcap_incalculable_reason": firm_t2["mcap_incalculable_reason"],
                    "book_to_market": firm_t2["book_to_market"], "operating_margin": firm_t2["operating_margin"],
                    "roa": firm_t2["roa"], "debt_to_assets": firm_t2["debt_to_assets"],
                    "debt_ex_op_lease_to_assets_ex_rou": firm_t2["debt_ex_op_lease_to_assets_ex_rou"], "capex_to_assets": firm_t2["capex_to_assets"],
                    "fund_incalculable_reason": ";".join(sorted(t2_incalc)),
                }
                for col in STAGE4_ALIGNED_MACRO_COLS:
                    t2_rec[col] = m_opt_b.get(col, "") if m_opt_b else ""
                for col in STAGE4_ALIGNED_FIRM_COLS:
                    t2_rec[col] = firm_t2.get(col, "")
                tier2_out.append(t2_rec)
                t2_status_c[t2_status] += 1

    # Hash read raw files for manifest (bounded streaming SHA-256)
    manifest_paths = []
    for ent in fetched_entities:
        sym = ent["primary_symbol"].strip()
        if ent["jurisdiction_exchange"] == "US":
            for p in (sealed_av_dir / f"{sym}_monthly_adj.json", sealed_av_dir / f"{sym}_splits.json"):
                if p.is_file():
                    manifest_paths.append(p)
        else:
            manifest_paths.extend(p for p in sealed_tw_dir.glob(f"{sym}_*.json") if p.is_file())
    tw_tauu_det_files = sorted(p for p in tw_tauu_det_dir.glob("*.json") if p.is_file()) if tw_tauu_det_dir.is_dir() else []
    tw_twt49u_det_files = sorted(p for p in tw_twt49u_det_dir.glob("*.json") if p.is_file()) if tw_twt49u_det_dir.is_dir() else []
    manifest_paths.extend(tw_tauu_det_files)
    manifest_paths.extend(tw_twt49u_det_files)
    unique_m = sorted({p.resolve() for p in manifest_paths}, key=lambda p: p.relative_to(paths["repo_root"]).as_posix())
    m_rows = [{"relative_path": p.relative_to(paths["repo_root"]).as_posix(), "bytes": str(p.stat().st_size), "sha256": sha256_file(p)} for p in unique_m]

    stats = {
        "schema_version": "aligned_locked_test_summary_v1",
        "status": "ok",
        "authorized_locked_test_quadrants": list(ledger["authorized_locked_test"]),
        "locked_test_companies_aligned": len(fetched_entities),
        "tw_locked_test_companies_aligned": tw_n_aligned,
        "us_locked_test_companies_aligned": us_n_aligned,
        "train_company_overlap_count": 0,
        "tw_detail_dirs_present": {
            "twse_twt49u_detail_locked": tw_twt49u_det_dir.is_dir(),
            "twse_twt49u_detail_locked_file_count": len(tw_twt49u_det_files),
            "twse_twtauu_detail_locked": tw_tauu_det_dir.is_dir(),
            "twse_twtauu_detail_locked_file_count": len(tw_tauu_det_files),
        },
        "tw_mi_index_months_loaded": mi_months_loaded,
        "tw_bwibbu_months_loaded": bwibbu_months_loaded,
        "macro_panel_rows_loaded": len(macro_rows),
        "sec_fundamental_rows": len(sec_fund_rows_all),
        "entries_monthly_total": len(entries_out),
        "tier1_rows_total": len(tier1_out),
        "tier1_by_target_status": dict(sorted(t1_status_c.items())),
        "tier2_rows_total": len(tier2_out),
        "tier2_by_target_status": dict(sorted(t2_status_c.items())),
        "active_horizons": [int(h) for h in horizons],
        "tw_mi_taiex_header_mismatches": tw_panel_audit.get("tw_mi_taiex_header_mismatches", 0),
        "input_manifest_file_count": len(m_rows),
        "aligned_base_untouched": True,
        "requests_sent": 0,
    }
    assert_no_private_identifiers(stats)
    ser_stats = json.dumps(stats, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(ser_stats):
        raise RuntimeError("Privacy violation: /home/ path detected in align_locked_test summary")

    out_dir.mkdir(parents=True, exist_ok=True)
    out_specs = (
        (entries_path, ENTRIES_MONTHLY_COLUMNS, entries_out),
        (fund_path, SEC_FUNDAMENTALS_COLUMNS, sec_fund_rows_all),
        (tier1_path, ALIGNED_TIER1_COLUMNS, tier1_out),
        (tier2_path, ALIGNED_TIER2_COLUMNS, tier2_out),
        (manifest_path, ("relative_path", "bytes", "sha256"), m_rows),
    )
    for pth, cols, rlist in out_specs:
        if actions.get(pth) in ("write", "overwrite"):
            _write_tsv(pth, cols, rlist)
    if actions.get(summary_path) in ("write", "overwrite"):
        summary_path.write_text(ser_stats + "\n", encoding="utf-8")

    rec = build_run_record_dict(
        segment="score-locked-test",
        argv=argv,
        seed_text=str(config.get("seed", "20261211")),
        repo_root=paths["repo_root"],
        input_paths=(em_path, cal_path, manifest_path),
        output_paths=tuple(targets),
        summary=stats,
    )
    write_run_record(paths["run_records_dir"] / "align_locked_test_run_record.json", rec)
    return stats


def _load_tw_test_b_entity_ids(locks_dir):
    """Loads frozen TW-Test-B entity IDs from `stage4_test_side_sample_v1.tsv`. Pure given file state."""
    p = Path(locks_dir) / "stage4_test_side_sample_v1.tsv"
    if not p.is_file():
        return None
    rows = _load_tsv_bounded(p, max_rows=50_000)
    return {str(r["entity_id"]) for r in rows if r.get("jurisdiction_exchange") == "TW"}


def load_authorized_stage6_quadrant_rows(paths, quadrant_key, view_key, *, tw_test_subset="tw_test_a"):
    """Loads observed rows for ONE ledger-authorized quadrant & active view (`tier1` or `h1`), enforcing strict `entity_master_v1.tsv` side verification and `TW-Test-A`/`TW-Test-B` selection. Pure given file state."""
    q_k = str(quadrant_key).strip()
    if q_k not in STAGE6_QUADRANT_SPECS:
        raise ValueError(f"Unknown quadrant {q_k!r}")
    if view_key not in ACTIVE_VIEWS_V5:
        raise ValueError(f"Refused: active project-wide scope restricted to {ACTIVE_VIEWS_V5}, got {view_key!r}")
    if tw_test_subset not in ("tw_test_a", "tw_test_b"):
        raise ValueError(f"tw_test_subset must be 'tw_test_a' or 'tw_test_b', got {tw_test_subset!r}")

    locks_dir = paths["processed_dir"] / "locks"
    ledger = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    allowed = set(ledger["authorized_open"]) | set(ledger["authorized_locked_test"])
    if q_k not in allowed:
        raise LockViolationError(f"Refused: quadrant {q_k!r} is sealed in opening_ledger.tsv")

    req_side, cut_m, rcol, rval, pcol, pval = STAGE6_QUADRANT_SPECS[q_k]
    em_rows = _load_tsv_bounded(locks_dir / "entity_master_v1.tsv", max_rows=50_000)
    em_by_id = {str(r["entity_id"]): r for r in em_rows}
    tw_b_ids = _load_tw_test_b_entity_ids(locks_dir) if (req_side == "locked_test_company" and tw_test_subset == "tw_test_b") else None

    if req_side == "train_company":
        src_dir = paths["processed_dir"] / "aligned_base"
        src_p = src_dir / ("aligned_tier1_train.tsv" if view_key == "tier1" else "aligned_tier2_train.tsv")
    else:
        src_dir = paths["processed_dir"] / DEFAULT_STAGE6_ALIGN_SUBDIR
        src_p = src_dir / ("aligned_tier1_locked_test.tsv" if view_key == "tier1" else "aligned_tier2_locked_test.tsv")
    if not src_p.is_file():
        raise FileNotFoundError(f"Aligned source table not found: {src_p.name}")

    if req_side == "train_company":
        max_rows = MAX_TIER1_ROWS if view_key == "tier1" else MAX_TIER2_ROWS
    else:
        max_rows = MAX_LOCKED_TIER1_ROWS if view_key == "tier1" else MAX_LOCKED_TIER2_ROWS
    rows_out = []
    with open(src_p, encoding="utf-8", newline="") as fh:
        for idx, raw in enumerate(csv.DictReader(fh, delimiter="\t"), start=1):
            if idx > max_rows:
                raise RuntimeError(f"{src_p.name} exceeded max_rows={max_rows}")
            eid = str(raw.get("entity_id") or "")
            em = em_by_id.get(eid)
            if em is None or em.get("side") != req_side or raw.get("side") != req_side:
                raise LockViolationError(f"Side mismatch for entity {eid!r} in {src_p.name} (expected {req_side})")
            if tw_b_ids is not None and em.get("jurisdiction_exchange") == "TW" and eid not in tw_b_ids:
                continue
            if str(raw.get("target_status") or "") != "observed_full_month":
                continue
            if view_key == "tier1":
                if raw.get(rcol) != rval:
                    continue
                rec = apply_tier1_cutoff_mask(raw, cut_m)
                m_flag_col = "macro_tier1_masked_2018" if cut_m == CUTOFF_2018 else "macro_tier1_masked_2022"
                f_flag_col = "fund_tier1_masked_2018" if cut_m == CUTOFF_2018 else "fund_tier1_masked_2022"
                rec["macro_status_flag"] = "period_ends_after_cutoff" if rec.get(m_flag_col) == "period_ends_after_cutoff" else "unmasked"
                rec["fund_status_flag"] = "period_ends_after_cutoff" if rec.get(f_flag_col) == "period_ends_after_cutoff" else "unmasked"
                rows_out.append(rec)
            else:
                if str(raw.get("horizon_months") or "") != "1" or raw.get(pcol) != pval:
                    continue
                rec = dict(raw)
                rec["month"] = rec["buy_month"]
                rows_out.append(rec)
    return rows_out, em_rows


def load_authorized_causal_context_rows(paths, quadrant_key, view_key, *, tw_test_subset="tw_test_a"):
    """Loads strictly earlier same-side rows ONLY from ledger-authorized prior quadrants for causal sequence warmup (deduplicated, strictly <= target cutoff, never touching sealed quadrants). Pure given file state."""
    q_k = str(quadrant_key).strip()
    if q_k not in STAGE6_QUADRANT_SPECS:
        raise ValueError(f"Unknown quadrant {q_k!r}")
    target_cutoff = STAGE6_QUADRANT_SPECS[q_k][1]
    locks_dir = paths["processed_dir"] / "locks"
    ledger = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    allowed = set(ledger["authorized_open"]) | set(ledger["authorized_locked_test"])
    ctx_rows = []
    used_quads = []
    seen_keys = set()
    for pq in CAUSAL_PRIOR_QUADRANTS.get(q_k, ()):
        if pq not in allowed:
            continue
        try:
            q_rows, _ = load_authorized_stage6_quadrant_rows(paths, pq, view_key, tw_test_subset=tw_test_subset)
        except FileNotFoundError:
            continue
        added = 0
        for r in q_rows:
            rm = str(r.get("month") or r.get("buy_month") or "")
            if rm > target_cutoff:
                continue
            if view_key == "h1" and str(r.get("sell_month") or "") > target_cutoff:
                continue
            dk = (str(r["entity_id"]), rm)
            if dk in seen_keys:
                continue
            seen_keys.add(dk)
            ctx_rows.append(r)
            added += 1
        if added > 0:
            used_quads.append(pq)
    ctx_rows.sort(key=lambda r: (str(r["entity_id"]), str(r.get("month") or r.get("buy_month") or "")))
    return ctx_rows, used_quads


def run_score_locked_test(paths, config, argv, confirm_fn=None):
    """CLI handler for centralized segment `score-locked-test`: dry-run status, fail-closed refusal when locked, or Stage 6 alignment once `LOCKED_TEST_OPENED_*` exists in `opening_ledger.tsv`."""
    ledger_path = paths["processed_dir"] / "locks" / "opening_ledger.tsv"
    if not ledger_path.is_file():
        if config.get("dry_run", False):
            print("segment\tscore-locked-test\tmode\tdry-run")
            print("stage\tStage 6 (One-shot final opening)")
            print("ledger_status\tmissing_opening_ledger")
            print("planned_output\tprocessed/aligned_locked_test/ and processed/stage6_locked_test/")
            print("requests_sent\t0")
            return 0
        print("refused\tscore-locked-test (Stage 6) cannot run yet: requires immutable opening_ledger.tsv with LOCKED_TEST_OPENED_* authorization")
        return 2

    ledger = inspect_authorized_open_quadrants(ledger_path)
    if config.get("dry_run", False):
        print("segment\tscore-locked-test\tmode\tdry-run")
        print("stage\tStage 6 (One-shot final opening)")
        print(f"authorized_open\t{','.join(ledger['authorized_open']) or 'none'}")
        print(f"authorized_locked_test\t{','.join(ledger['authorized_locked_test']) or 'none'}")
        print(f"sealed_locked_test\t{','.join(ledger['sealed_locked_test']) or 'none'}")
        print("planned_output\tprocessed/aligned_locked_test/ and processed/stage6_locked_test/")
        print("status\tready_when_authorized" if ledger["authorized_locked_test"] else "blocked_until_prerequisites_met")
        print("requests_sent\t0")
        return 0

    if not ledger["authorized_locked_test"]:
        print("refused\tscore-locked-test (Stage 6) cannot run yet: requires explicit student-authorized LOCKED_TEST_OPENED_* row in opening_ledger.tsv")
        return 2

    align_stats = align_locked_test_entries(paths, config, argv, confirm_fn=confirm_fn)
    out_dir = paths["processed_dir"] / DEFAULT_STAGE6_OUT_SUBDIR
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "schema_version": "stage6_score_locked_test_summary_v1",
        "status": "aligned_ready_for_frozen_scorers",
        "authorized_open": list(ledger["authorized_open"]),
        "authorized_locked_test": list(ledger["authorized_locked_test"]),
        "sealed_locked_test": list(ledger["sealed_locked_test"]),
        "alignment": align_stats,
        "requests_sent": 0,
    }
    assert_no_private_identifiers(summary)
    ser = json.dumps(summary, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(ser):
        raise RuntimeError("Privacy violation: /home/ path detected in Stage 6 summary")
    (out_dir / "stage6_alignment_and_readiness.json").write_text(ser + "\n", encoding="utf-8")
    rec = build_run_record_dict(
        segment="score-locked-test",
        argv=argv,
        seed_text=str(config.get("seed", "20261211")),
        repo_root=paths["repo_root"],
        input_paths=(ledger_path,),
        output_paths=(out_dir / "stage6_alignment_and_readiness.json",),
        summary=summary,
    )
    write_run_record(paths["run_records_dir"] / "score-locked-test_run_record.json", rec)
    print(format_safe_aggregate_summary({
        "segment": "score-locked-test",
        "status": summary["status"],
        "authorized_locked_test": ",".join(ledger["authorized_locked_test"]),
        "requests_sent": 0,
    }))
    return 0

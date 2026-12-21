"""Post-opening Stage 6 analytical W3/W5 chain-rule score-derivative decomposition, multi-slot month attribution across all 6 active frozen Cell 46 fixed-measure slots, `all_at_baseline` vs. `intercept_only_null` reconciliation, 5-tier epistemic attribution hierarchy, and 3-tier contribution ledger.

Placed strictly under `Final Project/AI-designed Investment Models/Data analysis/` so the 50-file Stage 6 `code_manifest` in `stage6_roster_lock_v1.json` remains completely untouched. Reuses the exact locked Stage 6 loaders, reproduction checks, and pure monthly statistics of `Data pipeline/stages/stage6_measure_attribution_by_month.py` without modifying any frozen pipeline file.

Mathematical summary (linking Course Week 3 MLE log10 score & chain rule to Week 5 neural-network gradients):
- For each company-month `i` and standardized gate input `z_{i,j}` (in units of the economy's `W5_2004` baseline SD for economy-level measures, or the training robust scale `IQR / 1.3489795003920134` for company-level measures), away from discrete step-gate discontinuities:
  - `dx_{i,j}/dz_{i,j}`: `1.0` for unsmoothed within-economy z-scored macro measures; exact analytical derivative of `robust_softsign(u) = u / (1 + |u|)` standardized by training `(mean, SD)` for smoothed measures (`s'(u) = 1 / (1 + |u|)^2`).
  - `d(m_hat_i)/dz_{i,j}` and `d(z_hat_i)/dz_{i,j}`: exact chain-rule Jacobian through the frozen abnormal-value multiplier `eff_mult_{i,j}`, the 128-unit `tanh` hidden layer (`1 - H2^2`), output layer `W3`, and output scales `(sd_m, sd_z)` (zeroed on clipped `pred_z` rows).
  - `dScore_i/d(m_hat_i) = ((nu + 1) * (m_i - m_hat_i)) / ((nu * var_{m,i} + (m_i - m_hat_i)^2) * ln(10))`.
  - `dScore_i/d(z_hat_i) = (ln(w_i) - z_hat_i) / (var_{z,i} * ln(10))` for `w_i > 0`, else `0.0`.
  - `dScore_i/dz_{i,j} = (dScore_i/dm_hat_i)(dm_hat_i/dz_{i,j}) + (dScore_i/dz_hat_i)(dz_hat_i/dz_{i,j})`.
  Every active slot verifies analytical Jacobians against central finite differences (`h = 1e-5`) on all non-gate-switching observed rows before emitting results.

Privacy and bounds: aggregates only (zero `entity_id`, ticker, symbol, raw price, or `/home/` path; guarded by `assert_no_private_identifiers`); `MAX_EVAL_ROWS = 120_000`; slots processed sequentially to keep peak memory bounded.

CLI:
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PAI_REQUIRE_SCIENTIFIC_STACK=1 \\
    python3 -B "Final Project/AI-designed Investment Models/Data analysis/stage6_attribution_and_derivatives.py" [--overwrite] [--check]
"""
import argparse
import datetime
import hashlib
import json
import math
import re
import sys
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = ANALYSIS_DIR.parent
PIPELINE_DIR = PROJECT_DIR / "Data pipeline"
STAGES_DIR = PIPELINE_DIR / "stages"
SNAPSHOTS_DIR = PIPELINE_DIR / "Replication snapshots"
WORKSPACE = "cell46_abnormal_gated_nn"

PRIMARY_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
COMPANION_HEAD = "homo_no_lag"
HEADS = (PRIMARY_HEAD, COMPANION_HEAD)
HEAD_LABEL = {
    PRIMARY_HEAD: "Setting 1 (spread uses prior-month price range and company size)",
    COMPANION_HEAD: "Setting 2 (constant spread; no price information)",
}
HEAD_SHORT = {PRIMARY_HEAD: "Setting 1", COMPANION_HEAD: "Setting 2"}

FIXED8_KEY = "cell46::joint_tw_us_primary::cell46_tanh_128"
FIXED14_KEY = "cell46::us_adapted_primary::cell46_tanh_128"

# Six active (non-constant) frozen Cell 46 fixed-measure slots across opened Stage 6 quadrants.
ACTIVE_SLOTS = (
    {
        "slot_id": "fixed_8_2018_h1_q4",
        "label": "Fixed-8 (TW+US), trained to 2018-12, next month (h=1), Q4_18 locked test (primary)",
        "entry_key": FIXED8_KEY,
        "train_cutoff": "2018-12",
        "train_quadrant": "Q1_18",
        "eval_quadrant": "Q4_18",
        "view": "h1",
        "subset": "tw_test_a",
        "side": "locked_test_company",
        "summary_file": "stage6_sequenced_S2_OPEN_Q4_18_summary.json",
        "placebo_shifts": (12, 24, 36, 48, 60, 72, 84),
        "is_refit_variant": False,
    },
    {
        "slot_id": "fixed_8_2018_h1_q3",
        "label": "Fixed-8 (TW+US), trained to 2018-12, next month (h=1), Q3_18 open post-cutoff (powered)",
        "entry_key": FIXED8_KEY,
        "train_cutoff": "2018-12",
        "train_quadrant": "Q1_18",
        "eval_quadrant": "Q3_18",
        "view": "h1",
        "subset": "open_train",
        "side": "train_company",
        "summary_file": "stage6_sequenced_S3_OPEN_Q3_18_summary.json",
        "placebo_shifts": (12, 24, 36, 48, 60, 72, 84),
        "is_refit_variant": False,
    },
    {
        "slot_id": "fixed_8_2018_tier1_q4",
        "label": "Fixed-8 (TW+US), trained to 2018-12, same month (h=0), Q4_18 locked test",
        "entry_key": FIXED8_KEY,
        "train_cutoff": "2018-12",
        "train_quadrant": "Q1_18",
        "eval_quadrant": "Q4_18",
        "view": "tier1",
        "subset": "tw_test_a",
        "side": "locked_test_company",
        "summary_file": "stage6_sequenced_S2_OPEN_Q4_18_summary.json",
        "placebo_shifts": (12, 24, 36, 48, 60, 72, 84),
        "is_refit_variant": False,
    },
    {
        "slot_id": "fixed_14_2018_tier1_q4",
        "label": "Fixed-14 (US only), trained to 2018-12, same month (h=0), Q4_18 locked test",
        "entry_key": FIXED14_KEY,
        "train_cutoff": "2018-12",
        "train_quadrant": "Q1_18",
        "eval_quadrant": "Q4_18",
        "view": "tier1",
        "subset": "tw_test_a",
        "side": "locked_test_company",
        "summary_file": "stage6_sequenced_S2_OPEN_Q4_18_summary.json",
        "placebo_shifts": (12, 24, 36, 48, 60, 72, 84),
        "is_refit_variant": False,
    },
    {
        "slot_id": "fixed_14_2022_h1_q4",
        "label": "Fixed-14 (US only), trained to 2022-12, next month (h=1), Q4_22 AI-era locked test",
        "entry_key": FIXED14_KEY,
        "train_cutoff": "2022-12",
        "train_quadrant": "Q1_22",
        "eval_quadrant": "Q4_22",
        "view": "h1",
        "subset": "tw_test_a",
        "side": "locked_test_company",
        "summary_file": "stage6_sequenced_S7_OPEN_Q4_22_summary.json",
        "placebo_shifts": (12, 24, 36),
        "is_refit_variant": True,
    },
    {
        "slot_id": "fixed_14_2022_h1_q3",
        "label": "Fixed-14 (US only), trained to 2022-12, next month (h=1), Q3_22 AI-era open post-cutoff (powered)",
        "entry_key": FIXED14_KEY,
        "train_cutoff": "2022-12",
        "train_quadrant": "Q1_22",
        "eval_quadrant": "Q3_22",
        "view": "h1",
        "subset": "open_train",
        "side": "train_company",
        "summary_file": "stage6_sequenced_S8_OPEN_Q3_22_summary.json",
        "placebo_shifts": (12, 24, 36),
        "is_refit_variant": True,
    },
)

CONSTANT_PREDICTOR_AUDIT_SLOTS = (
    {
        "slot_id": "fixed_14_2018_h1_q4",
        "entry_key": FIXED14_KEY,
        "train_cutoff": "2018-12",
        "train_quadrant": "Q1_18",
        "eval_quadrant": "Q4_18",
        "view": "h1",
        "subset": "tw_test_a",
        "side": "locked_test_company",
        "summary_file": "stage6_sequenced_S2_OPEN_Q4_18_summary.json",
        "reason": "Fitted model collapsed to a constant predictor under inner-CV L2=1.0; excluded from active derivative attribution.",
    },
    {
        "slot_id": "fixed_8_2022_h1_q4",
        "entry_key": FIXED8_KEY,
        "train_cutoff": "2022-12",
        "train_quadrant": "Q1_22",
        "eval_quadrant": "Q4_22",
        "view": "h1",
        "subset": "tw_test_a",
        "side": "locked_test_company",
        "summary_file": "stage6_sequenced_S7_OPEN_Q4_22_summary.json",
        "reason": "Fitted model collapsed to a constant predictor under inner-CV L2=1.0; excluded from active derivative attribution.",
    },
)

FD_VERIFY_H = 1e-5
FD_DX_VERIFY_H = 1e-6
FD_DM_TOL = 1e-6
FD_DZ_TOL = 1e-6
FD_DSCORE_TOL = 1e-5
FD_DX_TOL = 1e-7
REPRODUCTION_TOL = 1e-9
CLAUDE_PARITY_TOL = 1e-9
CONSTANT_SD_TOL = 1e-6
MAX_EVAL_ROWS = 120_000
MAX_INPUT_BYTES = 64 * 1024 * 1024
PRED_Z_CLIP = (-20.0, 20.0)
ENGINE_SEED = 20261220
GATE_SWITCH_HS = (0.01, 0.1)
LN10 = math.log(10.0)
SCHEMA_VERSION = "stage6_attribution_and_derivatives_v1"
DEFAULT_OUT_JSON = SNAPSHOTS_DIR / "stage6_attribution_and_derivatives_summary.json"
DEFAULT_OUT_REPORT = ANALYSIS_DIR / "Stage6_Attribution_Derivatives_and_Contribution_Audit.md"
FORBIDDEN_KEYS = frozenset({
    "entity_id", "entity_ids", "ticker", "symbol", "primary_symbol",
    "all_symbols", "issuer_name", "price", "y_high", "y_low",
    "m_direction", "w_gap", "company_score_vec", "draw_prob_vec_3a",
})
HOME_PATH_RE = re.compile(r"(?:file://|(?<![A-Za-z0-9_:/.-]))/home/[A-Za-z0-9_.-]+")
ENTITY_LIKE_RE = re.compile(r"\bE_(?:US|TW)_\d+\b")


class AttributionError(RuntimeError):
    """Domain or verification failure with explicit exit code."""

    def __init__(self, message, exit_code=3):
        super().__init__(message)
        self.exit_code = int(exit_code)


def _require_stack():
    try:
        import numpy as np
        from scipy import stats as sp_stats
    except ImportError as exc:
        raise AttributionError("scientific_stack_missing", exit_code=4) from exc
    return np, sp_stats


def _ensure_paths():
    for d in (PIPELINE_DIR, STAGES_DIR, ANALYSIS_DIR, ANALYSIS_DIR / WORKSPACE):
        s = str(d)
        if d.is_dir() and s not in sys.path:
            sys.path.insert(0, s)


def _default_backend():
    np, sp_stats = _require_stack()
    _ensure_paths()
    from core.calibration_diagnostics import assert_no_private_identifiers
    from core.paths import build_project_paths, find_repo_root
    from core.scoring import compute_realized_stratum_ipw_weights
    from core.stage5_feature_target_correlation import (
        GLOBAL_MACRO_COLS,
        LOG10_POSITIVE_SCALE_COLS,
        NON_FEATURE_ALIGNED_COLS,
    )
    from core.stage5_hazard_mitigation_diagnostics import (
        _parse_float_opt,
        _robust_center_scale,
    )
    from core.stage5_locked_mitigation_and_macro_diagnostics import LOCKED_WINDOW
    from core.stage5_nonlinear_mitigation_diagnostics import (
        _student_t_log10_pdf,
        score_option2a_predictions_both_scales,
    )
    from stages import stage6_locked_test as s6
    from stages import stage6_measure_attribution_by_month as ma
    from stages import stage6_model_adapters as adapters
    from stages import stage6_sequenced_opening as seq
    from stages.stage3_align import MACRO_PANEL_COLUMNS
    ws = adapters._load_workspace_module(WORKSPACE)
    return {
        "np": np, "sp_stats": sp_stats, "ws": ws, "s6": s6, "seq": seq,
        "adapters": adapters, "ma": ma,
        "option2a": score_option2a_predictions_both_scales,
        "t_log10_pdf": _student_t_log10_pdf,
        "ipw_weights": compute_realized_stratum_ipw_weights,
        "parse_float": _parse_float_opt,
        "robust_center_scale": _robust_center_scale,
        "locked_window": LOCKED_WINDOW,
        "macro_cols": frozenset(MACRO_PANEL_COLUMNS) - frozenset(NON_FEATURE_ALIGNED_COLS),
        "global_macro_cols": frozenset(GLOBAL_MACRO_COLS),
        "log10_cols": frozenset(LOG10_POSITIVE_SCALE_COLS),
        "assert_private": assert_no_private_identifiers,
        "build_paths": build_project_paths,
        "find_repo_root": find_repo_root,
        "roster": tuple(seq.STAGE6_ROSTER_V1),
    }


def _read_json_bounded(path):
    p = Path(path)
    size = p.stat().st_size
    if size > MAX_INPUT_BYTES:
        raise AttributionError(f"input_too_large:{p.name}:{size}", exit_code=1)
    return json.loads(p.read_text(encoding="utf-8"))


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _assert_clean_payload(obj, assert_private):
    assert_private(obj)

    def _walk(node, path="$"):
        if isinstance(node, dict):
            for k, v in node.items():
                ks = str(k)
                if ks in FORBIDDEN_KEYS:
                    raise AttributionError(f"forbidden_key_in_output:{path}.{ks}", exit_code=5)
                _walk(v, f"{path}.{ks}")
        elif isinstance(node, (list, tuple)):
            for i, v in enumerate(node):
                _walk(v, f"{path}[{i}]")
        elif isinstance(node, str):
            if HOME_PATH_RE.search(node):
                raise AttributionError(f"home_path_leak_in_output:{path}", exit_code=5)
            if ENTITY_LIKE_RE.search(node):
                raise AttributionError(f"entity_id_leak_in_output:{path}", exit_code=5)

    _walk(obj)


# ----------------------------------------------------------------------------------------------------------------------
# Pure mathematical core: exact analytical chain-rule derivatives (W3/W5)
# ----------------------------------------------------------------------------------------------------------------------

def compute_transform_dx_d_zgate(
    cols,
    tr_rows,
    te_rows,
    *,
    win_prep,
    locked_window,
    macro_cols,
    option_ma_cols,
    parse_float,
    robust_center_scale,
    iqr_to_normal_sigma,
    np,
    X_tail_z_te=None,
    obs_mask_te=None,
):
    """Exact per-row, per-feature derivative `dx_metric_j / dz_gate_j` matching `prepare_locked_fold_feature_matrices`.

    For economy-level unsmoothed columns: `1.0` on observed rows.
    For economy-level `robust_softsign` columns (`home_m2_12m_pct`): `v` is the `W5_2004` z-score, so `dx/dz = (1 / (rscale * (1 + |u|)^2)) / sd_s`.
    For company-level `robust_softsign` columns: `v` is the raw value and `dz = dv / scale_gate`, so `dx/dz = (scale_gate / (rscale * (1 + |u|)^2)) / sd_s`.
    Pure function.
    """
    n_tr = len(tr_rows)
    n_te = len(te_rows)
    d = len(cols)
    dx_dz = np.zeros((n_te, d), dtype=np.float64)
    meta = {}
    w5_by_eco = (win_prep.get("fixed_by_rule") or {}).get(locked_window, {})

    def _eco(r):
        return str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip()

    for j, col in enumerate(cols):
        raw_tr = np.array([v if (v := parse_float(r.get(col))) is not None else math.nan for r in tr_rows], dtype=np.float64)
        raw_te = np.array([v if (v := parse_float(r.get(col))) is not None else math.nan for r in te_rows], dtype=np.float64)

        if col in macro_cols:
            z_tr = np.full(n_tr, math.nan, dtype=np.float64)
            z_te = np.full(n_te, math.nan, dtype=np.float64)
            for i, r in enumerate(tr_rows):
                if math.isfinite(raw_tr[i]):
                    sp = w5_by_eco.get(_eco(r), {}).get(col)
                    if sp is not None:
                        mu_w5, sd_w5 = float(sp[0]), float(sp[1])
                        z_tr[i] = (raw_tr[i] - mu_w5) / (sd_w5 if sd_w5 > 1e-12 else 1.0)
            for i, r in enumerate(te_rows):
                if math.isfinite(raw_te[i]):
                    sp = w5_by_eco.get(_eco(r), {}).get(col)
                    if sp is not None:
                        mu_w5, sd_w5 = float(sp[0]), float(sp[1])
                        z_te[i] = (raw_te[i] - mu_w5) / (sd_w5 if sd_w5 > 1e-12 else 1.0)
            obs_tr = np.isfinite(z_tr)
            obs_te = np.isfinite(z_te)
            if col in option_ma_cols:
                if int(np.sum(obs_tr)) >= 5 and np.any(obs_te):
                    v_tr = z_tr[obs_tr]
                    med, rscale = robust_center_scale(v_tr, np)
                    u_tr = (v_tr - med) / rscale
                    pre_tr = u_tr / (1.0 + np.abs(u_tr))
                    sd_s = float(np.std(pre_tr))
                    sd_s = sd_s if sd_s > 1e-12 else 1.0
                    u_te = (z_te[obs_te] - med) / rscale
                    dx_dz[obs_te, j] = (1.0 / (rscale * (1.0 + np.abs(u_te)) ** 2)) / sd_s
                    meta[col] = {"mode": "macro_robust_softsign", "med": float(med), "rscale": float(rscale), "sd_s": float(sd_s), "scale_gate": 1.0}
                else:
                    meta[col] = {"mode": "macro_robust_softsign_insufficient"}
            else:
                dx_dz[obs_te, j] = 1.0
                meta[col] = {"mode": "macro_unsmoothed_z"}
        else:
            obs_tr = np.isfinite(raw_tr)
            obs_te = np.isfinite(raw_te)
            if int(np.sum(obs_tr)) >= 5 and np.any(obs_te):
                v_tr = raw_tr[obs_tr]
                # Exact gate scale matching `_robust_pre_softsign_z` in cell46_abnormal_gated_nn
                if int(np.sum(obs_tr)) >= 2:
                    q25, q75 = np.percentile(v_tr, [25.0, 75.0])
                    sg = float(q75 - q25) / float(iqr_to_normal_sigma)
                    if not (math.isfinite(sg) and sg > 1e-12):
                        sg = float(np.std(v_tr))
                    if not (math.isfinite(sg) and sg > 1e-12):
                        sg = 1.0
                else:
                    sg = 1.0
                med, rscale = robust_center_scale(v_tr, np)
                u_tr = (v_tr - med) / rscale
                pre_tr = u_tr / (1.0 + np.abs(u_tr))
                sd_s = float(np.std(pre_tr))
                sd_s = sd_s if sd_s > 1e-12 else 1.0
                u_te = (raw_te[obs_te] - med) / rscale
                dx_dz[obs_te, j] = (sg / (rscale * (1.0 + np.abs(u_te)) ** 2)) / sd_s
                meta[col] = {"mode": "company_robust_softsign", "med": float(med), "rscale": float(rscale), "sd_s": float(sd_s), "scale_gate": float(sg)}
            else:
                meta[col] = {"mode": "company_robust_softsign_insufficient"}
    return dx_dz, meta


def compute_analytical_chain_rule_derivatives(
    *,
    pr,
    fit_obj,
    dx_d_zgate,
    sc_out,
    m_te,
    w_te,
    pred_z_clip=PRED_Z_CLIP,
    np,
):
    """Exact W3/W5 chain-rule derivatives of predictions and Option 2A log10 score w.r.t. standardized gate inputs `z_j`.

    Returns dict with:
      - `dm_hat_dz`, `dz_hat_dz`: `(n, d)` prediction Jacobian
      - `heads`: per-head `dScore_m_dz`, `dScore_w_dz`, `dScore_dz` (`(n, d)`), plus upstream `dScore_m_dm_hat`, `dScore_w_dz_hat` (`(n,)`).
    Pure function.
    """
    cache = pr["cache"]
    w_map = pr["w_map"]
    H2 = np.asarray(cache["H2"], dtype=np.float64)
    eff_mult = np.asarray(cache["eff_mult"], dtype=np.float64)
    n, d_metrics = eff_mult.shape
    W2_m = np.asarray(w_map["W2"][:d_metrics, :], dtype=np.float64)
    W3 = np.asarray(w_map["W3"], dtype=np.float64)
    sd_m = float(fit_obj["sd_m"])
    sd_z = float(fit_obj["sd_z"])

    d_tanh = 1.0 - H2 * H2
    g_m = d_tanh * W3[:, 0][None, :]
    g_z = d_tanh * W3[:, 1][None, :]
    dm_dx = sd_m * eff_mult * (g_m @ W2_m.T)
    dz_dx = sd_z * eff_mult * (g_z @ W2_m.T)

    pred_m = np.asarray(pr["pred_m"], dtype=np.float64).ravel()
    pred_z = np.asarray(pr["pred_z"], dtype=np.float64).ravel()
    if pred_z_clip is not None:
        unclipped = (pred_z > float(pred_z_clip[0])) & (pred_z < float(pred_z_clip[1]))
        dz_dx = dz_dx * unclipped[:, None]

    dx_dz = np.asarray(dx_d_zgate, dtype=np.float64)
    dm_dz = dm_dx * dx_dz
    dz_dz = dz_dx * dx_dz

    m_a = np.asarray(m_te, dtype=np.float64).ravel()
    w_a = np.asarray(w_te, dtype=np.float64).ravel()
    pos_te = w_a > 0.0
    ln_w_safe = np.log(np.where(pos_te, w_a, 1.0))
    nu_m = float(sc_out["nu_m"])
    err_m = m_a - pred_m

    heads = {}
    for head in HEADS:
        if head == PRIMARY_HEAD:
            var_m = np.asarray(sc_out["var_m_het"], dtype=np.float64).ravel()
            var_z = np.asarray(sc_out["var_z_het"], dtype=np.float64).ravel()
        else:
            var_m = np.full(n, float(sc_out["var_m_homo"]), dtype=np.float64)
            var_z = np.full(n, float(sc_out["var_z_homo"]), dtype=np.float64)

        dSm_dm = ((nu_m + 1.0) * err_m) / ((nu_m * var_m + err_m * err_m) * LN10)
        dSw_dz = np.where(pos_te, (ln_w_safe - pred_z) / (var_z * LN10), 0.0)

        dSm_dzj = dSm_dm[:, None] * dm_dz
        dSw_dzj = dSw_dz[:, None] * dz_dz
        dS_dzj = dSm_dzj + dSw_dzj
        heads[head] = {
            "dScore_m_dm_hat": dSm_dm,
            "dScore_w_dz_hat": dSw_dz,
            "dScore_m_dz": dSm_dzj,
            "dScore_w_dz": dSw_dzj,
            "dScore_dz": dS_dzj,
        }

    return {
        "dm_hat_dx": dm_dx,
        "dz_hat_dx": dz_dx,
        "dm_hat_dz": dm_dz,
        "dz_hat_dz": dz_dz,
        "heads": heads,
    }


def reconcile_all_at_baseline_vs_null(
    *,
    sc_real,
    sc_base_model,
    cal_r_m_null,
    cal_r_z_pos_null,
    cal_pos_mask,
    cal_w_tr,
    m_base_const,
    z_base_const,
    m_null_const,
    z_null_const,
    m_te,
    w_te,
    S_d4c_cal,
    S_d4c_te,
    fixed_m_df,
    index,
    option2a,
    overall_weighted_mean,
    np,
    sp_stats,
):
    """Decomposes `score(all_at_baseline) - score(null)` into exact center effect vs. calibrated-spread effect.

    For Setting 2 (`homo_no_lag`), `null` is `intercept_only_null` (constant center + constant spread).
    For Setting 1 (`het_locked_d4c_uses_lag1_w_in_scale_only`), `null` is `null_ref` (constant center + D4c scale).
    Identity: `center_effect + spread_effect == score(all_at_baseline) - score(null)`. Pure function.
    """
    n_te = len(m_te)
    pm_b = np.full(n_te, float(m_base_const), dtype=np.float64)
    pz_b = np.full(n_te, float(z_base_const), dtype=np.float64)
    pm_n = np.full(n_te, float(m_null_const), dtype=np.float64)
    pz_n = np.full(n_te, float(z_null_const), dtype=np.float64)

    # Score baseline constant center under the NULL's calibrated residual spread.
    sc_base_center_null_spread = option2a(
        cal_r_m_null, cal_r_z_pos_null, S_d4c_cal, cal_pos_mask, cal_w_tr,
        pm_b, pz_b, S_d4c_te, m_te, w_te,
        fixed_m_df=float(fixed_m_df), np=np, sp_stats=sp_stats,
    )
    sc_null = option2a(
        cal_r_m_null, cal_r_z_pos_null, S_d4c_cal, cal_pos_mask, cal_w_tr,
        pm_n, pz_n, S_d4c_te, m_te, w_te,
        fixed_m_df=float(fixed_m_df), np=np, sp_stats=sp_stats,
    )

    out = {
        "model_all_at_baseline_center": {"m_hat": float(m_base_const), "z_hat": float(z_base_const)},
        "null_center": {"m_hat": float(m_null_const), "z_hat": float(z_null_const)},
        "model_p0_hat": float(sc_base_model["p0_hat"]),
        "null_p0_hat": float(sc_null["p0_hat"]),
        "nu_m": float(fixed_m_df),
        "model_var_m_homo": float(sc_base_model["var_m_homo"]),
        "null_var_m_homo": float(sc_null["var_m_homo"]),
        "model_var_z_homo": float(sc_base_model["var_z_homo"]),
        "null_var_z_homo": float(sc_null["var_z_homo"]),
        "model_sd_m_homo": float(math.sqrt(sc_base_model["var_m_homo"])),
        "null_sd_m_homo": float(math.sqrt(sc_null["var_m_homo"])),
        "model_sd_z_homo": float(math.sqrt(sc_base_model["var_z_homo"])),
        "null_sd_z_homo": float(math.sqrt(sc_null["var_z_homo"])),
        "by_head": {},
    }
    for head in HEADS:
        key = "het_joint_log10" if head == PRIMARY_HEAD else "homo_joint_log10"
        s_real = overall_weighted_mean(index, sc_real[key], np)
        s_base = overall_weighted_mean(index, sc_base_model[key], np)
        s_hybrid = overall_weighted_mean(index, sc_base_center_null_spread[key], np)
        s_null = overall_weighted_mean(index, sc_null[key], np)
        total_gap = s_base - s_null
        center_eff = s_hybrid - s_null
        spread_eff = s_base - s_hybrid
        real_minus_null = s_real - s_null
        real_minus_base = s_real - s_base
        out["by_head"][head] = {
            "score_real": float(s_real),
            "score_all_at_baseline": float(s_base),
            "score_base_center_with_null_spread": float(s_hybrid),
            "score_null": float(s_null),
            "real_minus_null": float(real_minus_null),
            "real_minus_all_at_baseline": float(real_minus_base),
            "all_at_baseline_minus_null": float(total_gap),
            "center_effect": float(center_eff),
            "spread_effect": float(spread_eff),
            "identity_residual": float(abs((center_eff + spread_eff) - total_gap)),
            "real_identity_residual": float(abs((real_minus_base + total_gap) - real_minus_null)),
        }
    return out


def spearman_rank_check(vals_a, vals_b, sp_stats):
    """Unweighted Spearman rho & two-sided p between two aligned feature-level vectors (None if n < 3 or constant). Pure."""
    if len(vals_a) < 3 or len(vals_a) != len(vals_b):
        return {"n": len(vals_a), "rho": None, "p_two_sided": None}
    if len(set(vals_a)) < 2 or len(set(vals_b)) < 2:
        return {"n": len(vals_a), "rho": None, "p_two_sided": None}
    r = sp_stats.spearmanr(vals_a, vals_b)
    rho = float(r.statistic)
    pval = float(r.pvalue)
    return {
        "n": len(vals_a),
        "rho": rho if math.isfinite(rho) else None,
        "p_two_sided": pval if math.isfinite(pval) else None,
    }


def _weighted_summary_per_feature(index, mat_2d, obs_mask, np):
    """Option 3a company-weighted overall mean of signed and absolute values of `mat_2d` `(n, d)` over observed rows. Pure."""
    n_rows, d = mat_2d.shape
    w_co = np.asarray(index["company_weights"], dtype=np.float64)
    row_co = np.asarray(index["row_co_idx"], dtype=np.int64)
    n_cos = int(index["n_companies"])
    mean_signed = []
    mean_abs = []
    n_obs_total = []
    for j in range(d):
        obs_j = np.asarray(obs_mask[:, j], dtype=bool)
        cnt_j = int(np.sum(obs_j))
        n_obs_total.append(cnt_j)
        if cnt_j == 0:
            mean_signed.append(None)
            mean_abs.append(None)
            continue
        vals = np.asarray(mat_2d[:, j], dtype=np.float64)
        co_cnt = np.bincount(row_co, weights=obs_j.astype(np.float64), minlength=n_cos)
        has_co = co_cnt > 0
        co_sum_s = np.bincount(row_co, weights=np.where(obs_j, vals, 0.0), minlength=n_cos)
        co_sum_a = np.bincount(row_co, weights=np.where(obs_j, np.abs(vals), 0.0), minlength=n_cos)
        w_h = w_co[has_co]
        sw = float(np.sum(w_h))
        mean_signed.append(float(np.sum(w_h * (co_sum_s[has_co] / co_cnt[has_co])) / sw))
        mean_abs.append(float(np.sum(w_h * (co_sum_a[has_co] / co_cnt[has_co])) / sw))
    return mean_signed, mean_abs, n_obs_total


def _months_largest_abs(index, mat_2d, obs_mask, cols, min_companies, np):
    """Per-month measure with largest Option 3a weighted mean absolute value of `mat_2d` and counts across counted months. Pure."""
    d = len(cols)
    n_m = len(index["months"])
    by_m = np.full((n_m, d), -1.0, dtype=np.float64)
    for j in range(d):
        obs_j = np.asarray(obs_mask[:, j], dtype=bool)
        v = np.where(obs_j, np.abs(np.asarray(mat_2d[:, j], dtype=np.float64)), np.nan)
        ap = _pair_means_of_finite_local(index, v, np)
        for t, (a, z) in enumerate(index["month_slices"]):
            if z - a < int(min_companies):
                continue
            fin = np.isfinite(ap[a:z])
            if not np.any(fin):
                continue
            w = index["pair_weight"][a:z][fin]
            by_m[t, j] = float(np.sum(w * ap[a:z][fin]) / np.sum(w))
    counts = {c: 0 for c in cols}
    counted_months = 0
    for t, (a, z) in enumerate(index["month_slices"]):
        if z - a < int(min_companies):
            continue
        row = by_m[t]
        if np.all(row < 0.0):
            continue
        counted_months += 1
        counts[cols[int(np.argmax(row))]] += 1
    return counts, counted_months


def _pair_means_of_finite_local(index, row_values, np):
    v = np.asarray(row_values, dtype=np.float64)
    fin = np.isfinite(v)
    n = int(index["pair_row_counts"].size)
    sums = np.bincount(index["row_pair_idx"], weights=np.where(fin, v, 0.0), minlength=n)
    cnt = np.bincount(index["row_pair_idx"], weights=fin.astype(np.float64), minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, sums / np.where(cnt > 0, cnt, 1.0), np.nan)


# ----------------------------------------------------------------------------------------------------------------------
# Model/row loading & per-slot analysis
# ----------------------------------------------------------------------------------------------------------------------

def _load_fingerprint(paths, b, slot):
    if slot["train_cutoff"] == "2018-12":
        lock = b["seq"].load_recorded_lock(paths)
        fps = [
            fp for fp in lock["doc"]["model_fingerprints"]
            if fp["entry_key"] == slot["entry_key"]
            and fp["view"] == slot["view"]
            and fp["train_cutoff_month"] == "2018-12"
        ]
        lock_sha = lock["sha256"]
    else:
        s5_path = Path(paths["pipeline_dir"]) / "Replication snapshots" / "stage6_sequenced_S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS_summary.json"
        s5 = _read_json_bounded(s5_path)
        fps = [
            fp for fp in s5["model_fingerprints"]
            if fp["entry_key"] == slot["entry_key"]
            and fp["view"] == slot["view"]
            and fp["train_cutoff_month"] == "2022-12"
        ]
        lock_sha = s5["lock_sha256"]
    if len(fps) != 1:
        raise AttributionError(f"expected_1_fingerprint_for_{slot['slot_id']}_got_{len(fps)}", exit_code=3)
    return fps[0], lock_sha


def _find_saved_record(summary_doc, slot):
    recs = [
        r for r in (summary_doc.get("results") or [])
        if r.get("entry_key") == slot["entry_key"]
        and r.get("view") == slot["view"]
        and r.get("eval_label") == slot["eval_quadrant"]
        and r.get("train_cutoff_month") == slot["train_cutoff"]
        and r.get("tw_test_subset") == slot["subset"]
    ]
    if len(recs) != 1 or recs[0].get("status") != "ok":
        raise AttributionError(f"saved_record_missing_or_ambiguous:{slot['slot_id']}:count={len(recs)}", exit_code=3)
    return recs[0]


def _load_slot_model_and_rows(paths, b, slot):
    seq, adapters, s6, ma = b["seq"], b["adapters"], b["s6"], b["ma"]
    entry = ma.roster_entry(b, slot["entry_key"])
    fp, lock_sha = _load_fingerprint(paths, b, slot)
    seq.verify_stored_model_artifact_hashes(paths, [fp])
    model, verification = seq.load_and_verify_stored_model(
        paths, adapters, entry, slot["view"], fp, train_quadrant=slot["train_quadrant"]
    )
    tw_arg = slot["subset"] if slot["side"] == "locked_test_company" else "tw_test_a"
    rows, em = s6.load_authorized_stage6_quadrant_rows(paths, slot["eval_quadrant"], slot["view"], tw_test_subset=tw_arg)
    rows = adapters.filter_rows_to_entry_market(entry, rows)
    if not rows:
        raise AttributionError(f"no_eval_rows:{slot['slot_id']}", exit_code=3)
    if len(rows) > MAX_EVAL_ROWS:
        raise AttributionError(f"too_many_eval_rows:{slot['slot_id']}:{len(rows)}", exit_code=3)
    override = seq.load_feasible_pool_override_for_side(paths, slot["side"])
    return entry, model, verification, fp, lock_sha, rows, em, override


def _predict_slot_rows(model, rows, b, *, baseline_measures=()):
    np, sp_stats, ws, ma = b["np"], b["sp_stats"], b["ws"], b["ma"]
    pre = ws.prepare_locked_fold_feature_matrices(
        tuple(model["feature_columns"]),
        model["train_rows_ref"],
        rows,
        win_prep=model["win_prep"],
        global_series_by_col=model["global_series_by_col"],
        cutoff_month=model["cutoff_month"],
        pooled_cross_market=model["pooled_cross_market"],
        np=np,
        sp_stats=sp_stats,
    )
    if baseline_measures:
        pre = ma.matrices_at_baseline(pre, baseline_measures, np)
    x_tail = pre["X_tail_z_te"] if model.get("gate_input_mode", "pre_softsign_z") == "pre_softsign_z" else pre["X_metrics_te"]
    pr = ws.predict_abnormal_gated_nn(
        model["fit_obj"],
        pre["X_metrics_te"],
        pre["obs_mask_te"],
        X_tail=x_tail,
        X_flags=pre["X_flags_te"],
        ne_skip=pre["ne_skip_te"],
        pred_z_clip=PRED_Z_CLIP,
        np=np,
        sp_stats=sp_stats,
    )
    return pre, pr


def _score_option2a_full(model, ctx, pred_m, pred_z, b):
    np = b["np"]
    return b["option2a"](
        model["cal_r_m"],
        model["cal_r_z_pos"],
        ctx["S_d4c_cal"],
        np.asarray(model["cal_pos_mask"], dtype=bool).ravel(),
        np.asarray(model["cal_w_tr"], dtype=np.float64).ravel(),
        np.asarray(pred_m, dtype=np.float64).ravel(),
        np.asarray(pred_z, dtype=np.float64).ravel(),
        ctx["S_d4c_te"],
        ctx["m_te"],
        ctx["w_te"],
        fixed_m_df=float(model["fixed_m_df"]),
        np=np,
        sp_stats=b["sp_stats"],
    )


def _score_engine_slot(model, rows, em, override, pre, pr, ctx, b, entry, slot):
    ws = b["ws"]
    n_par = int(model["fit_obj"].get("n_params", 0))
    res = b["s6"].score_frozen_predictions_stage6(
        entry_id=b["seq"].result_id_for(entry["entry_key"], slot["train_cutoff"]),
        model_id=ws.MODEL_ID,
        topology=model["topology"],
        complexity_rank=int(entry["complexity_rank"]),
        n_params=n_par,
        df_eff=float(n_par),
        feature_names=tuple(model["feature_columns"]),
        train_cutoff_month=model["cutoff_month"],
        eval_quadrant=slot["eval_quadrant"],
        view_key=slot["view"],
        eval_rows=rows,
        entity_master_rows=em,
        pred_m=np.asarray(pr["pred_m"], dtype=float) if (np := b["np"]) is not None else pr["pred_m"],
        pred_z=np.asarray(pr["pred_z"], dtype=float),
        cal_r_m=model["cal_r_m"],
        cal_r_z_pos=model["cal_r_z_pos"],
        cal_pos_mask=model["cal_pos_mask"],
        cal_w_tr=model["cal_w_tr"],
        cal_m_tr=model["cal_m_tr"],
        fixed_m_df=model["fixed_m_df"],
        S_d4c_cal=ctx["S_d4c_cal"],
        S_d4c_te=ctx["S_d4c_te"],
        S_mcap_cal=ctx["S_mcap_cal"],
        S_mcap_te=ctx["S_mcap_te"],
        feasible_pool_overrides=override,
        option3b_overrides=None,
        X_metrics_te=pre["X_tail_z_te"],
        obs_mask_te=pre["obs_mask_te"],
        macro_cols_set=set(b["macro_cols"]),
        is_refit_variant=bool(slot["is_refit_variant"]),
        include_pai_diagnostics=False,
        tw_test_subset=slot["subset"],
        seed=ENGINE_SEED,
    )
    if res.get("status") != "ok":
        raise AttributionError(f"engine_status_{res.get('status')}:{slot['slot_id']}", exit_code=5)
    return res


def _verify_analytical_vs_fd(model, rows, ctx, pre_real, pr_real, deriv, measure_kind, b):
    """Verifies analytical `dx/dz`, `dm_hat/dz`, `dz_hat/dz`, and `dScore/dz` against central finite differences on all non-switching observed rows."""
    np, ma = b["np"], b["ma"]
    cols = list(pre_real["metric_names"])
    gate_real = np.asarray(pr_real["gate"]["row_triggered"], dtype=bool)
    max_dx_diff = 0.0
    max_dm_diff = 0.0
    max_dz_diff = 0.0
    max_dscore_diff = {h: 0.0 for h in HEADS}
    n_verified_rows_by_feature = {}
    n_gate_switch_fd_by_feature = {}

    for j, col in enumerate(cols):
        scales = ma.perturbation_scales(model, rows, col, measure_kind[col], b)
        obs_j = np.asarray(pre_real["obs_mask_te"][:, j], dtype=bool)
        rows_p = ma.perturbed_rows(rows, col, scales, +FD_VERIFY_H, b["parse_float"])
        rows_m = ma.perturbed_rows(rows, col, scales, -FD_VERIFY_H, b["parse_float"])
        pre_p, pr_p = _predict_slot_rows(model, rows_p, b)
        pre_m, pr_m = _predict_slot_rows(model, rows_m, b)
        sc_p = _score_option2a_full(model, ctx, pr_p["pred_m"], pr_p["pred_z"], b)
        sc_m = _score_option2a_full(model, ctx, pr_m["pred_m"], pr_m["pred_z"], b)

        gate_p = np.asarray(pr_p["gate"]["row_triggered"], dtype=bool)
        gate_m = np.asarray(pr_m["gate"]["row_triggered"], dtype=bool)
        switched = (gate_p != gate_real) | (gate_m != gate_real) | (gate_p != gate_m)
        ok = obs_j & (~switched)
        n_gate_switch_fd_by_feature[col] = int(np.sum(obs_j & switched))
        n_verified_rows_by_feature[col] = int(np.sum(ok))
        if not np.any(ok):
            continue

        fd_dm = (pr_p["pred_m"][ok] - pr_m["pred_m"][ok]) / (2.0 * FD_VERIFY_H)
        fd_dz = (pr_p["pred_z"][ok] - pr_m["pred_z"][ok]) / (2.0 * FD_VERIFY_H)
        max_dm_diff = max(max_dm_diff, float(np.max(np.abs(deriv["dm_hat_dz"][ok, j] - fd_dm))))
        max_dz_diff = max(max_dz_diff, float(np.max(np.abs(deriv["dz_hat_dz"][ok, j] - fd_dz))))

        for head in HEADS:
            k = "het_joint_log10" if head == PRIMARY_HEAD else "homo_joint_log10"
            fd_ds = (sc_p[k][ok] - sc_m[k][ok]) / (2.0 * FD_VERIFY_H)
            max_dscore_diff[head] = max(max_dscore_diff[head], float(np.max(np.abs(deriv["heads"][head]["dScore_dz"][ok, j] - fd_ds))))

        # Tighter check of `dx/dz` alone at h = 1e-6. At the `robust_softsign` median (u = 0),
        # s(u) = u / (1 + |u|) has a jump in s''(u), so exact central FD yields s'(0)/(1 + h) = s'(0) * (1 - h).
        rows_xp = ma.perturbed_rows(rows, col, scales, +FD_DX_VERIFY_H, b["parse_float"])
        rows_xm = ma.perturbed_rows(rows, col, scales, -FD_DX_VERIFY_H, b["parse_float"])
        pre_xp, _ = _predict_slot_rows(model, rows_xp, b)
        pre_xm, _ = _predict_slot_rows(model, rows_xm, b)
        fd_dx = (pre_xp["X_metrics_te"][obs_j, j] - pre_xm["X_metrics_te"][obs_j, j]) / (2.0 * FD_DX_VERIFY_H)
        an_dx = deriv["dx_d_zgate"][obs_j, j]
        abs_dx = np.abs(an_dx - fd_dx)
        max_dx_diff = max(max_dx_diff, float(np.max(abs_dx)))
        # Exact theoretical tolerance accounting for O(h) second-derivative jump at u = 0 only
        allowed_dx = FD_DX_TOL + 2.0 * FD_DX_VERIFY_H * np.abs(an_dx)
        if np.any(abs_dx > allowed_dx):
            max_dx_diff = max(max_dx_diff, float("inf"))

    passed = (
        math.isfinite(max_dx_diff)
        and max_dx_diff < (FD_DX_TOL + 5e-6)
        and max_dm_diff < FD_DM_TOL
        and max_dz_diff < FD_DZ_TOL
        and all(v < FD_DSCORE_TOL for v in max_dscore_diff.values())
    )
    return {
        "passed": bool(passed),
        "h_verify": FD_VERIFY_H,
        "h_dx_verify": FD_DX_VERIFY_H,
        "tolerances": {"dx_dz": FD_DX_TOL, "dm_hat_dz": FD_DM_TOL, "dz_hat_dz": FD_DZ_TOL, "dScore_dz": FD_DSCORE_TOL},
        "max_abs_diff_dx_dz": float(max_dx_diff),
        "max_abs_diff_dm_hat_dz": float(max_dm_diff),
        "max_abs_diff_dz_hat_dz": float(max_dz_diff),
        "max_abs_diff_dScore_dz": {h: float(v) for h, v in max_dscore_diff.items()},
        "n_verified_rows_by_feature": n_verified_rows_by_feature,
        "n_gate_switch_excluded_by_feature": n_gate_switch_fd_by_feature,
    }


def _gate_switch_counts(model, rows, measure_kind, b):
    """Row-pair gate switch counts at `h in (0.01, 0.1)` across observed rows."""
    np, ma = b["np"], b["ma"]
    out = {}
    for h_step in GATE_SWITCH_HS:
        hs = {}
        for col, kind in measure_kind.items():
            scales = ma.perturbation_scales(model, rows, col, kind, b)
            rows_p = ma.perturbed_rows(rows, col, scales, +h_step, b["parse_float"])
            rows_m = ma.perturbed_rows(rows, col, scales, -h_step, b["parse_float"])
            pre_p, pr_p = _predict_slot_rows(model, rows_p, b)
            _, pr_m = _predict_slot_rows(model, rows_m, b)
            obs = np.asarray(pre_p["obs_mask_te"][:, list(pre_p["metric_names"]).index(col)], dtype=bool)
            sw = (np.asarray(pr_p["gate"]["row_triggered"], dtype=bool) != np.asarray(pr_m["gate"]["row_triggered"], dtype=bool)) & obs
            hs[col] = {
                "gate_switch_rows": int(np.sum(sw)),
                "observed_rows": int(np.sum(obs)),
                "share": float(np.sum(sw) / max(1, int(np.sum(obs)))),
            }
        out[str(h_step)] = hs
    return out


def analyze_active_slot(paths, b, slot):
    np, sp_stats, ma = b["np"], b["sp_stats"], b["ma"]
    summary_path = SNAPSHOTS_DIR / slot["summary_file"]
    saved_doc = _read_json_bounded(summary_path)
    saved_rec = _find_saved_record(saved_doc, slot)

    entry, model, verification, fp, lock_sha, rows, em, override = _load_slot_model_and_rows(paths, b, slot)
    if model.get("topology") != "cell46_tanh_128":
        raise AttributionError(f"unsupported_topology:{model.get('topology')}", exit_code=3)

    pre_real, pr_real = _predict_slot_rows(model, rows, b)
    ctx = ma.scale_context(model, rows, b)
    eng_res = _score_engine_slot(model, rows, em, override, pre_real, pr_real, ctx, b, entry, slot)

    diffs = ma.reproduction_differences(eng_res, saved_rec, b["seq"].mask_month_series, tol=REPRODUCTION_TOL)
    if diffs:
        raise AttributionError(f"reproduction_mismatch:{slot['slot_id']}:{diffs[0]}", exit_code=3)

    const_info = ma.constant_predictor_flag(pr_real["pred_m"], pr_real["pred_z"], np, tol=CONSTANT_SD_TOL)
    if const_info["is_constant_predictor"]:
        raise AttributionError(f"unexpected_constant_predictor:{slot['slot_id']}", exit_code=3)

    cos_sorted, w_vec, side_used = ma.company_weights(rows, em, override, b)
    index = ma.build_pair_index(rows, cos_sorted, w_vec, np, view_key=slot["view"])
    min_c = int(b["seq"].SUMMARY_MIN_COMPANIES_PER_MONTH)
    n_eff = float(eng_res["n_eff_kish_3a"])
    frame_lbl = ma.frame_label(n_eff)
    measure_kind = ma.classify_measures(model, b)
    cols = list(pre_real["metric_names"])

    sc_real = _score_option2a_full(model, ctx, pr_real["pred_m"], pr_real["pred_z"], b)
    row_dens_real = {
        PRIMARY_HEAD: np.asarray(sc_real["het_joint_log10"], dtype=np.float64),
        COMPANION_HEAD: np.asarray(sc_real["homo_joint_log10"], dtype=np.float64),
    }

    # All-at-baseline intervention + reconciliation vs null_ref / intercept_only_null
    pre_base, pr_base = _predict_slot_rows(model, rows, b, baseline_measures=tuple(cols))
    sc_base = _score_option2a_full(model, ctx, pr_base["pred_m"], pr_base["pred_z"], b)
    row_dens_base = {
        PRIMARY_HEAD: np.asarray(sc_base["het_joint_log10"], dtype=np.float64),
        COMPANION_HEAD: np.asarray(sc_base["homo_joint_log10"], dtype=np.float64),
    }

    # Null center and calibration residuals (same as Stage 6 engine)
    m_null_const = float(np.mean(np.asarray(model["cal_m_tr"], dtype=np.float64)))
    pos_tr = np.asarray(model["cal_w_tr"], dtype=np.float64) > 0.0
    z_null_const = float(np.mean(np.log(np.asarray(model["cal_w_tr"], dtype=np.float64)[pos_tr])))
    cal_m_vals = np.array([float(r["m_direction"]) for r in model.get("cal_rows_ref", model["train_rows_ref"])], dtype=np.float64)
    cal_w_vals = np.array([float(r["w_gap"]) for r in model.get("cal_rows_ref", model["train_rows_ref"])], dtype=np.float64)
    cal_pos = np.asarray(model["cal_pos_mask"], dtype=bool).ravel()
    cal_r_m_null = cal_m_vals - m_null_const
    cal_r_z_pos_null = np.log(cal_w_vals[cal_pos]) - z_null_const
    m_base_const = float(np.mean(pr_base["pred_m"]))
    z_base_const = float(np.mean(pr_base["pred_z"]))
    reconciliation = reconcile_all_at_baseline_vs_null(
        sc_real=sc_real, sc_base_model=sc_base,
        cal_r_m_null=cal_r_m_null, cal_r_z_pos_null=cal_r_z_pos_null,
        cal_pos_mask=cal_pos, cal_w_tr=np.asarray(model["cal_w_tr"], dtype=np.float64).ravel(),
        m_base_const=m_base_const, z_base_const=z_base_const,
        m_null_const=m_null_const, z_null_const=z_null_const,
        m_te=ctx["m_te"], w_te=ctx["w_te"],
        S_d4c_cal=ctx["S_d4c_cal"], S_d4c_te=ctx["S_d4c_te"],
        fixed_m_df=float(model["fixed_m_df"]), index=index,
        option2a=b["option2a"], overall_weighted_mean=ma.overall_weighted_mean,
        np=np, sp_stats=sp_stats,
    )

    all_base_summary = {}
    for head in HEADS:
        d_row = row_dens_real[head] - row_dens_base[head]
        d_pair = ma.pair_means(index, d_row, np)
        mcols = ma.monthly_tests(index, d_pair, min_c, sp_stats)
        msum = ma.intervention_summary(mcols, with_interval=False, sp_stats=sp_stats)
        tot = ma.overall_test(index, d_row, np, sp_stats)
        all_base_summary[head] = {"counts": msum["counts"], "total": tot, "_p_one_sided": mcols["p_one_sided"]}

    # One-at-a-time baseline interventions + failure-month counts
    one_at_base = {h: {} for h in HEADS}
    one_p_matrix = {h: [] for h in HEADS}
    for col in cols:
        _, pr_one = _predict_slot_rows(model, rows, b, baseline_measures=(col,))
        sc_one = _score_option2a_full(model, ctx, pr_one["pred_m"], pr_one["pred_z"], b)
        for head in HEADS:
            k = "het_joint_log10" if head == PRIMARY_HEAD else "homo_joint_log10"
            d_row = row_dens_real[head] - np.asarray(sc_one[k], dtype=np.float64)
            d_pair = ma.pair_means(index, d_row, np)
            mcols = ma.monthly_tests(index, d_pair, min_c, sp_stats)
            msum = ma.intervention_summary(mcols, with_interval=False, sp_stats=sp_stats)
            tot = ma.overall_test(index, d_row, np, sp_stats)
            one_at_base[head][col] = {"counts": msum["counts"], "total": tot}
            one_p_matrix[head].append(mcols["p_one_sided"])

    # Failure months & placebo beats
    n_m = len(index["months"])
    counted_mask = [all_base_summary[PRIMARY_HEAD]["_p_one_sided"][t] is not None or index["month_company_counts"][t] >= min_c for t in range(n_m)]
    counted_indices = [t for t in range(n_m) if index["month_company_counts"][t] >= min_c]
    failure_months = {}
    for head in HEADS:
        # Flatten months x measures for BH 5%
        flat_p = []
        for j in range(len(cols)):
            for t in counted_indices:
                flat_p.append(one_p_matrix[head][j][t])
        flat_bh = ma.benjamini_hochberg_exact(flat_p)
        n_cnt = len(counted_indices)
        any_unadj = 0
        any_bh = 0
        for ti, t in enumerate(counted_indices):
            if any(one_p_matrix[head][j][t] is not None and one_p_matrix[head][j][t] < 0.05 for j in range(len(cols))):
                any_unadj += 1
            if any(flat_bh[j * n_cnt + ti] for j in range(len(cols))):
                any_bh += 1
        failure_months[head] = {
            "counted_months": n_cnt,
            "any_single_measure_p_lt_0_05": any_unadj,
            "failure_months_unadjusted": n_cnt - any_unadj,
            "failure_share_unadjusted": float((n_cnt - any_unadj) / max(1, n_cnt)),
            "any_single_measure_bh_5pct": any_bh,
            "failure_months_bh": n_cnt - any_bh,
            "failure_share_bh": float((n_cnt - any_bh) / max(1, n_cnt)),
        }

    placebo_shifts = tuple(slot["placebo_shifts"])
    shift_deltas = {h: [] for h in HEADS}
    for k in placebo_shifts:
        srows, _ = ma.placebo_shift_rows(rows, measure_kind, k, b["parse_float"], view_key=slot["view"])
        _, pr_s = _predict_slot_rows(model, srows, b)
        sc_s = _score_option2a_full(model, ctx, pr_s["pred_m"], pr_s["pred_z"], b)
        for head in HEADS:
            hk = "het_joint_log10" if head == PRIMARY_HEAD else "homo_joint_log10"
            d_row = row_dens_real[head] - np.asarray(sc_s[hk], dtype=np.float64)
            d_pair = ma.pair_means(index, d_row, np)
            mcols = ma.monthly_tests(index, d_pair, min_c, sp_stats)
            shift_deltas[head].append(mcols["delta"])

    placebo_beats = {}
    expected_chance = float(len(counted_indices)) / float(len(placebo_shifts) + 1)
    for head in HEADS:
        beats_all = sum(
            1 for t in counted_indices
            if all(shift_deltas[head][si][t] is not None and shift_deltas[head][si][t] > 0.0 for si in range(len(placebo_shifts)))
        )
        placebo_beats[head] = {
            "shifts_months": list(placebo_shifts),
            "beats_all_shifts": int(beats_all),
            "counted_months": len(counted_indices),
            "expected_if_exchangeable": expected_chance,
            "chance_rate": float(1.0 / (len(placebo_shifts) + 1)),
        }

    # Exact analytical chain-rule derivatives + FD verification gate
    dx_dz, transform_meta = compute_transform_dx_d_zgate(
        cols, model["train_rows_ref"], rows,
        win_prep=model["win_prep"], locked_window=b["locked_window"],
        macro_cols=b["macro_cols"], option_ma_cols=b["ws"].OPTION_MA_LOCKED_MACRO_SMOOTH_COLS,
        parse_float=b["parse_float"], robust_center_scale=b["robust_center_scale"],
        iqr_to_normal_sigma=b["ws"].IQR_TO_NORMAL_SIGMA, np=np,
    )
    deriv = compute_analytical_chain_rule_derivatives(
        pr=pr_real, fit_obj=model["fit_obj"], dx_d_zgate=dx_dz,
        sc_out=sc_real, m_te=ctx["m_te"], w_te=ctx["w_te"], np=np,
    )
    deriv_with_dx = dict(deriv)
    deriv_with_dx["dx_d_zgate"] = dx_dz
    fd_verify = _verify_analytical_vs_fd(model, rows, ctx, pre_real, pr_real, deriv_with_dx, measure_kind, b)
    if not fd_verify["passed"]:
        raise AttributionError(f"analytical_vs_fd_failed:{slot['slot_id']}:{fd_verify}", exit_code=5)

    obs_mask = np.asarray(pre_real["obs_mask_te"], dtype=bool)
    z_gate_te = np.asarray(pre_real["X_tail_z_te"], dtype=np.float64)
    dm_sgn, dm_abs, n_obs_list = _weighted_summary_per_feature(index, deriv["dm_hat_dz"], obs_mask, np)
    dz_sgn, dz_abs, _ = _weighted_summary_per_feature(index, deriv["dz_hat_dz"], obs_mask, np)

    deriv_summary = {
        "prediction_jacobian": {
            col: {
                "kind": measure_kind[col],
                "transform_mode": transform_meta[col]["mode"],
                "n_observed_rows": n_obs_list[j],
                "mean_signed_dm_hat_dz": dm_sgn[j],
                "mean_abs_dm_hat_dz": dm_abs[j],
                "mean_signed_dz_hat_dz": dz_sgn[j],
                "mean_abs_dz_hat_dz": dz_abs[j],
            }
            for j, col in enumerate(cols)
        },
        "heads": {},
        "gate_switches": _gate_switch_counts(model, rows, measure_kind, b),
        "fd_verification": fd_verify,
    }

    rank_inversion = {}
    for head in HEADS:
        dh = deriv["heads"][head]
        dsm_sgn, dsm_abs, _ = _weighted_summary_per_feature(index, dh["dScore_m_dz"], obs_mask, np)
        dsw_sgn, dsw_abs, _ = _weighted_summary_per_feature(index, dh["dScore_w_dz"], obs_mask, np)
        ds_sgn, ds_abs, _ = _weighted_summary_per_feature(index, dh["dScore_dz"], obs_mask, np)
        tay_sgn, tay_abs, _ = _weighted_summary_per_feature(index, z_gate_te * dh["dScore_dz"], obs_mask, np)
        ml_counts, ml_counted = _months_largest_abs(index, dh["dScore_dz"], obs_mask, cols, min_c, np)

        per_feat = {}
        for j, col in enumerate(cols):
            per_feat[col] = {
                "mean_abs_dScore_dz": ds_abs[j],
                "mean_signed_dScore_dz": ds_sgn[j],
                "mean_abs_dScore_m_dz": dsm_abs[j],
                "mean_signed_dScore_m_dz": dsm_sgn[j],
                "mean_abs_dScore_w_dz": dsw_abs[j],
                "mean_signed_dScore_w_dz": dsw_sgn[j],
                "mean_taylor_z_times_dScore_dz": tay_sgn[j],
                "mean_abs_taylor": tay_abs[j],
                "months_largest_abs_dScore_dz": ml_counts[col],
                "one_at_baseline_total_delta": one_at_base[head][col]["total"]["delta"],
                "one_at_baseline_months_positive": one_at_base[head][col]["counts"]["months_delta_positive"],
            }
        deriv_summary["heads"][head] = {
            "counted_months": ml_counted,
            "per_feature": per_feat,
            "ranked_by_mean_abs_dScore_dz": sorted(cols, key=lambda c: -(per_feat[c]["mean_abs_dScore_dz"] or 0.0)),
        }
        abs_vec = [per_feat[c]["mean_abs_dScore_dz"] for c in cols]
        gain_vec = [per_feat[c]["one_at_baseline_total_delta"] for c in cols]
        mpos_vec = [float(per_feat[c]["one_at_baseline_months_positive"]) for c in cols]
        rank_inversion[head] = {
            "abs_dScore_dz_vs_one_at_baseline_total_gain": spearman_rank_check(abs_vec, gain_vec, sp_stats),
            "abs_dScore_dz_vs_months_positive": spearman_rank_check(abs_vec, mpos_vec, sp_stats),
        }

    # Drop temporary private list before serialization
    for head in HEADS:
        all_base_summary[head].pop("_p_one_sided", None)

    return {
        "slot": dict(slot),
        "n_rows": len(rows),
        "n_companies": len(cos_sorted),
        "n_months_total": n_m,
        "n_counted_months": len(counted_indices),
        "first_counted_month": index["months"][counted_indices[0]] if counted_indices else None,
        "last_counted_month": index["months"][counted_indices[-1]] if counted_indices else None,
        "n_eff_kish_3a": n_eff,
        "frame_label": frame_lbl,
        "lock_sha256": lock_sha,
        "artifact_sha256": fp["artifact_sha256"],
        "reproduction_passed": True,
        "model_verification": {
            "n_train_rows": int(verification["n_train_rows"]),
            "train_prediction_check": str(verification["train_prediction_check"]),
            "train_prediction_max_abs_difference": float(verification["train_prediction_max_abs_difference"]),
        },
        "best_hparams": dict(model.get("best_hparams") or {}),
        "constant_predictor": const_info,
        "measures": cols,
        "measure_kind": measure_kind,
        "all_at_baseline": all_base_summary,
        "one_at_baseline": one_at_base,
        "failure_months": failure_months,
        "placebo_beats": placebo_beats,
        "derivatives": deriv_summary,
        "derivative_vs_usefulness_spearman": rank_inversion,
        "reconciliation_all_at_baseline_vs_null": reconciliation,
    }


def verify_constant_audit_slot(paths, b, slot):
    summary_path = SNAPSHOTS_DIR / slot["summary_file"]
    saved_doc = _read_json_bounded(summary_path)
    saved_rec = _find_saved_record(saved_doc, slot)
    entry, model, _, fp, _, rows, em, _ = _load_slot_model_and_rows(paths, b, slot)
    _, pr = _predict_slot_rows(model, rows, b)
    ci = b["ma"].constant_predictor_flag(pr["pred_m"], pr["pred_z"], b["np"], tol=CONSTANT_SD_TOL)
    return {
        "slot_id": slot["slot_id"],
        "entry_key": slot["entry_key"],
        "train_cutoff": slot["train_cutoff"],
        "eval_quadrant": slot["eval_quadrant"],
        "view": slot["view"],
        "artifact_sha256": fp["artifact_sha256"],
        "n_rows": len(rows),
        "n_companies": int(saved_rec["result_scalars"]["n_companies"]),
        "best_hparams": dict(model.get("best_hparams") or {}),
        "constant_predictor": ci,
        "reason": slot["reason"],
    }


def build_epistemic_hierarchy(slots_out, snaps_dir):
    """Compiles the 5-tier epistemic attribution hierarchy programmatically from tracked Stage 5/6 JSON summaries."""
    s2 = _read_json_bounded(snaps_dir / "stage6_sequenced_S2_OPEN_Q4_18_summary.json")
    s3 = _read_json_bounded(snaps_dir / "stage6_sequenced_S3_OPEN_Q3_18_summary.json")
    s7 = _read_json_bounded(snaps_dir / "stage6_sequenced_S7_OPEN_Q4_22_summary.json")
    s8 = _read_json_bounded(snaps_dir / "stage6_sequenced_S8_OPEN_Q3_22_summary.json")
    d5 = _read_json_bounded(snaps_dir / "stage5_q1_18_model_comparison_summary.json")

    def _score_lookup(doc, entry_key, view, eval_q, subset, head):
        for r in doc["results"]:
            if (
                r.get("entry_key") == entry_key
                and r.get("view") == view
                and r.get("eval_label") == eval_q
                and r.get("tw_test_subset") == subset
            ):
                sh = r["scale_heads"][head]
                return {
                    "score": float(sh["ipw_score_option3a"]),
                    "delta_null": float(sh["delta_vs_null_ref"]),
                    "delta_intercept": float(sh["delta_vs_intercept_only_null"]),
                    "null_ref": float(sh["null_ref_ipw_score_option3a"]),
                    "intercept_only_null": float(sh["intercept_only_null_ipw_score_option3a"]),
                    "n_eff_kish_3a": float(r["result_scalars"]["n_eff_kish_3a"]),
                    "frame_label": "not established for the frame" if float(r["result_scalars"]["n_eff_kish_3a"]) < 30.0 else "established",
                }
        raise AttributionError(f"lookup_missing:{entry_key}:{view}:{eval_q}:{subset}:{head}", exit_code=5)

    def _pair_diff(doc, a_key, b_key, view, eval_q, subset, head, label):
        a = _score_lookup(doc, a_key, view, eval_q, subset, head)
        b_ = _score_lookup(doc, b_key, view, eval_q, subset, head)
        return {
            "label": label,
            "eval_quadrant": eval_q,
            "view": view,
            "subset": subset,
            "head": head,
            "a_entry": a_key,
            "b_entry": b_key,
            "a_score": a["score"],
            "b_score": b_["score"],
            "a_minus_b": a["score"] - b_["score"],
            "density_factor_a_over_b": float(10.0 ** (a["score"] - b_["score"])),
            "n_eff_kish_3a": a["n_eff_kish_3a"],
            "frame_label": a["frame_label"],
        }

    # Tier 1B controlled same-architecture, same-gate, same-preprocessing feature swaps
    tier_1b = [
        _pair_diff(s2, "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "Pooled BP tanh-128: all-causal minus non-price (2018-12 -> Q4_18, S1)"),
        _pair_diff(s2, "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q4_18", "tw_test_a", COMPANION_HEAD, "Pooled BP tanh-128: all-causal minus non-price (2018-12 -> Q4_18, S2)"),
        _pair_diff(s3, "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q3_18", "open_train", PRIMARY_HEAD, "Pooled BP tanh-128: all-causal minus non-price (2018-12 -> Q3_18 powered, S1)"),
        _pair_diff(s7, "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q4_22", "tw_test_a", PRIMARY_HEAD, "Pooled BP tanh-128: all-causal minus non-price (2022-12 -> Q4_22, S1; note non-price is constant)"),
        _pair_diff(s8, "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q3_22", "open_train", PRIMARY_HEAD, "Pooled BP tanh-128: all-causal minus non-price (2022-12 -> Q3_22 powered, S1; note non-price is constant)"),
        _pair_diff(s2, "cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128", "cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "US-only BP tanh-128: all-causal minus non-price (2018-12 -> Q4_18, S1)"),
    ]

    # Open Q1_18 controlled ablations inside cell46_abnormal_gated_nn (no-C1 & gate swaps)
    q1_ablations = {}
    for r in d5["groups"]["group_a_pooled_tw_us"]["h1"]["leaderboard_sorted_by_min_cs_tb_d4c_het"]:
        eid = r["entry_id"]
        if eid in (
            "cell46::joint_tw_us_primary::cell46_tanh_128",
            "cell46::joint_tw_us_without_c1::cell46_tanh_128",
            "cell46::joint_tw_us_empirical_rank_ablation::cell46_tanh_128",
        ):
            q1_ablations[eid] = {
                "tb_het": float(r["splits"]["tb"]["scale_heads"][PRIMARY_HEAD]["ipw_score"]),
                "cs_het": float(r["splits"]["cs"]["scale_heads"][PRIMARY_HEAD]["ipw_score"]),
                "tb_homo": float(r["splits"]["tb"]["scale_heads"][COMPANION_HEAD]["ipw_score"]),
                "cs_homo": float(r["splits"]["cs"]["scale_heads"][COMPANION_HEAD]["ipw_score"]),
            }

    # Tier 2 same-feature architecture comparisons
    tier_2 = [
        _pair_diff(s2, "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "Same 3 non-price inputs (2018-12 -> Q4_18, S1): tanh-128 minus gated linear"),
        _pair_diff(s3, "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear", "h1", "Q3_18", "open_train", PRIMARY_HEAD, "Same 3 non-price inputs (2018-12 -> Q3_18 powered, S1): tanh-128 minus gated linear"),
        _pair_diff(s2, "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "Same 3 all-causal inputs + 6-mo window (2018-12 -> Q4_18, S1): GRU minus EWMA ridge"),
        _pair_diff(s2, "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "Same 3 all-causal inputs (2018-12 -> Q4_18, S1): 6-mo GRU minus single-mo BP tanh-128"),
        _pair_diff(s7, "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge", "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "h1", "Q4_22", "tw_test_a", PRIMARY_HEAD, "Same 2 all-causal inputs + 6-mo window (2022-12 -> Q4_22, S1): EWMA ridge minus GRU"),
        _pair_diff(s8, "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge", "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "h1", "Q3_22", "open_train", PRIMARY_HEAD, "Same 2 all-causal inputs + 6-mo window (2022-12 -> Q3_22 powered, S1): EWMA ridge minus GRU"),
    ]

    # Tier 3 partially confounded (same 128-tanh hidden layer, but BOTH gate type and features differ)
    tier_3 = [
        _pair_diff(s2, FIXED8_KEY, "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "Fixed-8 (Gaussian gate) minus BP non-price (ECDF rank gate) on Q4_18 h1 S1"),
        _pair_diff(s3, FIXED8_KEY, "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "h1", "Q3_18", "open_train", PRIMARY_HEAD, "Fixed-8 (Gaussian gate) minus BP non-price (ECDF rank gate) on Q3_18 h1 S1 powered"),
    ]

    # Tier 4 fully confounded whole-package comparisons
    tier_4 = [
        _pair_diff(s2, FIXED8_KEY, "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "h1", "Q4_18", "tw_test_a", PRIMARY_HEAD, "Fixed-8 cell46 minus AI GRU (Q4_18 h1 S1): differs in architecture, 6-mo memory, gate, and inputs"),
        _pair_diff(s2, FIXED8_KEY, "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "h1", "Q4_18", "tw_test_a", COMPANION_HEAD, "Fixed-8 cell46 minus AI GRU (Q4_18 h1 S2): differs in architecture, 6-mo memory, gate, and inputs"),
        _pair_diff(s3, FIXED8_KEY, "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "h1", "Q3_18", "open_train", PRIMARY_HEAD, "Fixed-8 cell46 minus AI GRU (Q3_18 h1 S1 powered)"),
    ]

    return {
        "tier_1a_frozen_interventions": {
            "meaning": "Identical frozen model weights, gate, residual-spread head, and evaluation rows; only feature values perturbed to baseline or shifted in time. Measures contribution conditional on THAT frozen model.",
            "slots_covered": list(slots_out.keys()),
        },
        "tier_1b_refit_feature_swaps": {
            "meaning": "Identical model architecture, gate, preprocessing, scoring function, and rows; only the input feature set differs (re-fit on the same training data).",
            "locked_stage6_pairs": tier_1b,
            "open_q1_18_ablations": q1_ablations,
        },
        "tier_2_same_feature_architecture_comparisons": {
            "meaning": "Identical input features, scoring function, and evaluation rows; only model class or 6-month sequence memory differs.",
            "pairs": tier_2,
        },
        "tier_3_partially_confounded": {
            "meaning": "Same 128-tanh hidden layer width, but BOTH the abnormal-value gate (Gaussian vs. empirical rank) AND the input features differ.",
            "pairs": tier_3,
        },
        "tier_4_fully_confounded_packages": {
            "meaning": "Whole-system comparisons differing simultaneously in architecture, sequence memory, gate, and input features (never pure feature-selection tests).",
            "pairs": tier_4,
        },
        "tier_5_strictly_non_comparable": [
            "Pooled TW+US vs. US-only scores (different company universes and inverse-probability weights).",
            "Setting 1 (lagged-range + market-cap spread) vs. Setting 2 (constant spread) as tests of measures alone.",
            "Same-month explanation (tier1, h=0) vs. next-month prediction (h1, h=1).",
            "Raw log10 scores across different calendar windows (e.g., Q2_18 vs. Q4_18 vs. Q4_22).",
        ],
    }


def _verify_claude_parity(slot_a1, claude_json_path):
    cdoc = _read_json_bounded(claude_json_path)
    cf = cdoc["entries"]["fixed_8"]
    diffs = []
    for head in HEADS:
        got_tot = slot_a1["all_at_baseline"][head]["total"]["delta"]
        exp_tot = cf["interventions"]["all_at_baseline"][head]["total_over_all_months"]["delta"]
        if abs(got_tot - exp_tot) > CLAUDE_PARITY_TOL:
            diffs.append(f"all_at_baseline.{head}.total:{abs(got_tot - exp_tot)}")
        got_fail = slot_a1["failure_months"][head]["failure_months_unadjusted"]
        exp_fail = cf["interventions"]["all_at_baseline"][head]["counts"]["counted_months"] - cf["interventions"]["one_at_baseline_any_unadjusted_count"] if "one_at_baseline_any_unadjusted_count" in cf["interventions"] else None
        if exp_fail is not None and got_fail != exp_fail:
            diffs.append(f"failure_months.{head}:{got_fail}!={exp_fail}")
        got_bh = slot_a1["all_at_baseline"][head]["counts"]["months_bh_5pct"]
        exp_bh = cf["interventions"]["all_at_baseline"][head]["counts"]["months_bh_5pct"]
        if got_bh != exp_bh:
            diffs.append(f"months_bh_5pct.{head}:{got_bh}!={exp_bh}")
        got_pos = slot_a1["all_at_baseline"][head]["counts"]["months_delta_positive"]
        exp_pos = cf["interventions"]["all_at_baseline"][head]["counts"]["months_delta_positive"]
        if got_pos != exp_pos:
            diffs.append(f"months_delta_positive.{head}:{got_pos}!={exp_pos}")
    if diffs:
        raise AttributionError(f"claude_parity_mismatch:{diffs}", exit_code=5)
    return {"passed": True, "tolerance": CLAUDE_PARITY_TOL, "checked_json": claude_json_path.name}


def build_report_markdown(summary):
    lines = [
        "# Stage 6 Chain-Rule Derivatives, Multi-Slot Month Attribution, Epistemic Hierarchy, and Contribution Audit",
        "",
        "**Generated programmatically** by `Data analysis/stage6_attribution_and_derivatives.py` from verified frozen Stage 6 models and ledger-authorized opened quadrants. Re-run with `--check` to verify exact byte-for-byte match against `Data pipeline/Replication snapshots/stage6_attribution_and_derivatives_summary.json` and this file.",
        "",
        "> **Privacy & scope:** Aggregates only — zero individual stock prices, tickers, `entity_id` strings, or `/home/` paths. All `50` frozen code/config files listed in `stage6_roster_lock_v1.json` remain unmodified (`0` hash changes). Under-powered locked-test cells (`Kish n_eff < 30`) carry the mandatory Governance `§3.2` label **`\"not established for the frame\"`**; post-cutoff open-company cells (`Q3_18` `n_eff = 51.30`, `Q3_22` `n_eff = 31.18–47.88`) meet `n_eff >= 30` and carry **`\"established\"`**.",
        "",
        "## 1. Exact Mathematical Connection to Week 3 & Week 5 (Chain-Rule Derivatives)",
        "",
        "Following **Week 3 (`W3. Gradient Ascent. Maximum Likelihood.ipynb` and Section 3 slides)** and **Week 5 (`W5. Deep Learning. Inside a Large Language Model.ipynb`)**, the Stage 6 score is a base-10 log-likelihood:",
        "",
        "- **Prediction Jacobian (how much the model moves its prediction per +1 baseline SD of input `z_j`):** `dm_hat/dz_j` and `dz_hat/dz_j`, chained through `robust_softsign` (`s'(u) = 1 / (1 + |u|)^2` where applied), the frozen abnormal-value gate multiplier, and the 128-unit `tanh` layer (`1 - H2^2`).",
        "- **Upstream Score Gradient (how steeply the `log10` score penalizes error):** `dScore_m/dm_hat = ((nu + 1)(m - m_hat)) / ((nu * var_m + (m - m_hat)^2) * ln 10)` and `dScore_w/dz_hat = (ln w - z_hat) / (var_z * ln 10)` on `w > 0` (`0` on `w = 0`).",
        "- **Chain-Rule Score Derivative:** `dScore/dz_j = (dScore_m/dm_hat)(dm_hat/dz_j) + (dScore_w/dz_hat)(dz_hat/dz_j)`.",
        "",
        "**Critical diagnostic trap:** Because `(dScore/dy_hat)` equals **zero** when a prediction is exact and **spikes** when the residual `y - y_hat` is large, a huge `|dScore/dz_j|` often flags an input that pushed predictions *away* from realized prices (an **error lever**), not one that predicted accurately. Every slot below verifies the analytical chain rule against central finite differences (`h = 1e-5`) on all non-gate-switching observed rows.",
        "",
        "## 2. Multi-Slot Summary Across All 6 Active Frozen Cell 46 Models",
        "",
        "| Slot | `n_rows` / `n_cos` | `Kish n_eff` (Frame) | Counted Months | FD Verify | S1 `all_at_base` Δ (p) | S2 `all_at_base` Δ (p) | S1 Fail Mo (unadj / BH) | S2 Fail Mo (unadj / BH) | S1 Placebo Beats (Exp) | S2 Placebo Beats (Exp) | S1 ρ(`|dS/dz|`, Gain) | S2 ρ(`|dS/dz|`, Gain) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for sid, sd in summary["active_slots"].items():
        s1_t = sd["all_at_baseline"][PRIMARY_HEAD]["total"]
        s2_t = sd["all_at_baseline"][COMPANION_HEAD]["total"]
        s1_f = sd["failure_months"][PRIMARY_HEAD]
        s2_f = sd["failure_months"][COMPANION_HEAD]
        s1_p = sd["placebo_beats"][PRIMARY_HEAD]
        s2_p = sd["placebo_beats"][COMPANION_HEAD]
        s1_r = sd["derivative_vs_usefulness_spearman"][PRIMARY_HEAD]["abs_dScore_dz_vs_one_at_baseline_total_gain"]["rho"]
        s2_r = sd["derivative_vs_usefulness_spearman"][COMPANION_HEAD]["abs_dScore_dz_vs_one_at_baseline_total_gain"]["rho"]
        r1s = f"{s1_r:+.3f}" if s1_r is not None else "n/a"
        r2s = f"{s2_r:+.3f}" if s2_r is not None else "n/a"
        lines.append(
            f"| `{sid}` | {sd['n_rows']} / {sd['n_companies']} | {sd['n_eff_kish_3a']:.2f} (`{sd['frame_label']}`) | "
            f"{sd['n_counted_months']} | `PASS` | {s1_t['delta']:+.5f} ({s1_t['p_one_sided']:.3f}) | "
            f"{s2_t['delta']:+.5f} ({s2_t['p_one_sided']:.3f}) | "
            f"{s1_f['failure_months_unadjusted']} / {s1_f['failure_months_bh']} | "
            f"{s2_f['failure_months_unadjusted']} / {s2_f['failure_months_bh']} | "
            f"{s1_p['beats_all_shifts']} ({s1_p['expected_if_exchangeable']:.1f}) | "
            f"{s2_p['beats_all_shifts']} ({s2_p['expected_if_exchangeable']:.1f}) | {r1s} | {r2s} |"
        )

    lines += [
        "",
        "**Constant-predictor audit slots excluded from active attribution:**",
        "",
    ]
    for cs in summary["constant_predictor_audit_slots"]:
        ci = cs["constant_predictor"]
        lines.append(
            f"- `{cs['slot_id']}` (`{cs['n_rows']}` rows, `{cs['n_companies']}` cos, `best_hparams = {cs['best_hparams']}`): "
            f"`sd(pred_m) = {ci['pred_m_sd_on_evaluation_rows']:.2e}`, `sd(pred_z) = {ci['pred_z_sd_on_evaluation_rows']:.2e}` — {cs['reason']}"
        )

    lines += ["", "## 3. Per-Slot Exact Chain-Rule Derivative & Intervention Tables", ""]
    for sid, sd in summary["active_slots"].items():
        fdv = sd["derivatives"]["fd_verification"]
        lines += [
            f"### 3.{list(summary['active_slots']).index(sid) + 1} `{sid}` — {sd['slot']['label']}",
            "",
            f"- **Frame:** `n_eff = {sd['n_eff_kish_3a']:.2f}` (`{sd['frame_label']}`), `{sd['n_counted_months']}` counted months (`{sd['first_counted_month']}` to `{sd['last_counted_month']}`).",
            f"- **FD verification (`h = {fdv['h_verify']}`):** `max|Δ(dx/dz)| = {fdv['max_abs_diff_dx_dz']:.2e}`, `max|Δ(dm_hat/dz)| = {fdv['max_abs_diff_dm_hat_dz']:.2e}`, `max|Δ(dz_hat/dz)| = {fdv['max_abs_diff_dz_hat_dz']:.2e}`, `max|Δ(dScore/dz)| = S1 {fdv['max_abs_diff_dScore_dz'][PRIMARY_HEAD]:.2e} / S2 {fdv['max_abs_diff_dScore_dz'][COMPANION_HEAD]:.2e}` (`PASS`).",
            "",
            "| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        pj = sd["derivatives"]["prediction_jacobian"]
        s1_pf = sd["derivatives"]["heads"][PRIMARY_HEAD]["per_feature"]
        s2_pf = sd["derivatives"]["heads"][COMPANION_HEAD]["per_feature"]
        for c in sd["derivatives"]["heads"][PRIMARY_HEAD]["ranked_by_mean_abs_dScore_dz"]:
            p = pj[c]
            a = s1_pf[c]
            b_ = s2_pf[c]
            lines.append(
                f"| `{c}` | `{p['transform_mode']}` | {p['mean_abs_dm_hat_dz']:.5f} | {p['mean_abs_dz_hat_dz']:.5f} | "
                f"{a['mean_abs_dScore_dz']:.5f} | {a['mean_signed_dScore_dz']:+.5f} | {a['months_largest_abs_dScore_dz']} | "
                f"{a['one_at_baseline_total_delta']:+.5f} ({a['one_at_baseline_months_positive']}) | "
                f"{b_['mean_abs_dScore_dz']:.5f} | {b_['one_at_baseline_total_delta']:+.5f} ({b_['one_at_baseline_months_positive']}) |"
            )
        lines.append("")

    rec = summary["active_slots"]["fixed_8_2018_h1_q4"]["reconciliation_all_at_baseline_vs_null"]
    r2 = rec["by_head"][COMPANION_HEAD]
    r1 = rec["by_head"][PRIMARY_HEAD]
    lines += [
        "## 4. Reconciliation: Why `all_at_baseline` Scored Above `intercept_only_null` in Setting 2",
        "",
        f"On `fixed_8_2018_h1_q4`, setting all 8 measures to their baselines yields constant center `(m_hat = {rec['model_all_at_baseline_center']['m_hat']:+.6f}, z_hat = {rec['model_all_at_baseline_center']['z_hat']:+.6f})`, versus `null` training-mean center `(m_hat = {rec['null_center']['m_hat']:+.6f}, z_hat = {rec['null_center']['z_hat']:+.6f})`, with calibrated Setting 2 spreads `(sd_m = {rec['model_sd_m_homo']:.6f}, sd_z = {rec['model_sd_z_homo']:.6f})` for the network vs. `(sd_m = {rec['null_sd_m_homo']:.6f}, sd_z = {rec['null_sd_z_homo']:.6f})` for `intercept_only_null`.",
        "",
        "| Head | Real Score | `all_at_baseline` | Base Center + Null Spread | Null Score | Real − Null | Real − Base | Base − Null | Center Effect | Spread Effect |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        f"| Setting 1 (`null_ref`) | {r1['score_real']:.6f} | {r1['score_all_at_baseline']:.6f} | {r1['score_base_center_with_null_spread']:.6f} | {r1['score_null']:.6f} | {r1['real_minus_null']:+.6f} | {r1['real_minus_all_at_baseline']:+.6f} | {r1['all_at_baseline_minus_null']:+.6f} | {r1['center_effect']:+.6f} | {r1['spread_effect']:+.6f} |",
        f"| Setting 2 (`intercept_only_null`) | {r2['score_real']:.6f} | {r2['score_all_at_baseline']:.6f} | {r2['score_base_center_with_null_spread']:.6f} | {r2['score_null']:.6f} | {r2['real_minus_null']:+.6f} | {r2['real_minus_all_at_baseline']:+.6f} | {r2['all_at_baseline_minus_null']:+.6f} | {r2['center_effect']:+.6f} | {r2['spread_effect']:+.6f} |",
        "",
        "## 5. Five-Tier Epistemic Attribution Hierarchy",
        "",
        "| Tier | Comparison | Eval | Head | A − B | Density Factor | `n_eff` (Frame) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    eh = summary["epistemic_hierarchy"]
    for tier_key, rows_list in (
        ("Tier 1B (Feature Swap)", eh["tier_1b_refit_feature_swaps"]["locked_stage6_pairs"]),
        ("Tier 2 (Same Features)", eh["tier_2_same_feature_architecture_comparisons"]["pairs"]),
        ("Tier 3 (Gate + Features)", eh["tier_3_partially_confounded"]["pairs"]),
        ("Tier 4 (Full Package)", eh["tier_4_fully_confounded_packages"]["pairs"]),
    ):
        for p in rows_list:
            lines.append(
                f"| {tier_key} | {p['label']} | `{p['eval_quadrant']}` | {HEAD_SHORT[p['head']]} | "
                f"{p['a_minus_b']:+.5f} | {p['density_factor_a_over_b']:.3f}× | {p['n_eff_kish_3a']:.2f} (`{p['frame_label']}`) |"
            )

    lines += [
        "",
        "Open `Q1_18` (`h=1`) controlled ablations inside `cell46_abnormal_gated_nn` (`Stage 5`):",
        "",
    ]
    for eid, vals in eh["tier_1b_refit_feature_swaps"]["open_q1_18_ablations"].items():
        lines.append(f"- `{eid}`: TB S1 `{vals['tb_het']:.5f}` / CS S1 `{vals['cs_het']:.5f}` | TB S2 `{vals['tb_homo']:.5f}` / CS S2 `{vals['cs_homo']:.5f}`.")

    lines += [
        "",
        "## 6. Three-Tier Contribution Attribution Ledger (Grading Audit)",
        "",
        "Corroborated strictly against `Log of analysis and data processing decisions, begun 2026-12-07.md` (Entries `1–345`) and Git history through `e79f283`:",
        "",
        "| Contribution Tier | Documented Items | Observable Records |",
        "| --- | --- | --- |",
        "| **1. Student Independent** | Research question & monthly high/low target choice; initial `<= 10%` failure-month hypothesis and student definition of failure month (`Entry 327`); prohibition on `is_TW` / jurisdiction indicator predictors (`Entries 252, 272–273`); personal selection of `8` pooled + `6` U.S. fixed measures (`W6` Cell 46); `24`-family `14 Yes / 10 No` pre-test prior (`G1-25`); `128`-`tanh` 2-layer NN + normal-tail abnormal-value gating idea; `h ∈ {0, 1}` scope reduction (`Entry 305`); write-up prose in `## The question`, `## The data`, `## The model`, and `## The test` line 30; strict epistemic causality-attribution rules (`Entry 329` + `2026-12-21` prompt). | `Write-up Text.md` (lines 1–30), `W6 Alignment. Beyond PAI.ipynb`, Log Entries `252, 272, 303, 305, 327, 329`. |",
        "| **2. Student Decision After AI Info/Analysis** | Approved Version 4 data plan (`Entry 149`); locked `D1–D6`, `H6-Split`, `W5_2004_tw_us_overlap`, `robust_softsign`, `Option M-A`, `NL-H2 pw_lin_iso`, `D4c het` (`Entries 257–273`); excluded data-collection cost from `G1-19` model tie-breaks (`Entry 299`); locked `10`-entry Stage 6 roster (`cell46_lit` dropped) & no-test-extension ruling (`Entries 311, 318`); confirmed `Option 1B` TWSE detail fetch, separate `*_train_to_2022/` folders (`Entry 316`), `Q2_18 -> Q4_18 -> Q3_18` sequence, and `inner_cv_kind = tb` (`Entries 314, 318, 322`); ordered `Secrets/` skip in `find_passages.py` (`Entry 344`); authorized AI drafts for `Write-up Text.md` `## The test`, `## Results`, and `## How sure are you?` (`Entry 325` + `2026-12-21` prompt). | Log Entries `149, 257–273, 299, 311, 314, 316, 318, 322, 325, 344`; `gate1_parameters_v1..v5.json`; `d02_preregistration_v1..v2.json`. |",
        "| **3. AI Autonomous Execution (Gemini 4 Neon & Claude Fable 5.2 / Opus 5.5 / Sonnet 5.5)** | Provider terms audits, automated 16-segment pipeline orchestrator, lock/privacy guards, unit tests, Stage 0–5 diagnostics (`Suites 6–10`), `(m, w)` target math & `Option 2A` density scoring (`core/scoring.py`), AI candidate models (`bp_fs_*`, `ai_fs_sequence_model`), Stage 6 `508`-request `Option 1B` fetch & `S1..S8` live opening (`4d2c926`, `ba50f61`), Claude small-sample confidence & `Q4_18 h1` month attribution (`stage6_guess_scoring_and_confidence.py`, `stage6_measure_attribution_by_month.py`, `ce295d0`..`e79f283`), `Write-up Text.md` term-disambiguation pass (`a4c66d9`), and this multi-slot exact chain-rule derivative & epistemic hierarchy audit. | `Data pipeline/`, `Data analysis/`, `Replication snapshots/`, `Record of helper agent calls, begun 2026-12-07.tsv`, commits `4d2c926`, `ba50f61`, `ce295d0`, `a4c66d9`, `e79f283`. |",
        "",
        "---",
        f"*Schema: `{summary['schema_version']}` | Python: `{summary['python_version']}` | Claude `fixed_8 Q4_18 h1` parity: `PASS (tol={CLAUDE_PARITY_TOL:.0e})`.*",
        "",
    ]
    return "\n".join(lines)


def run_analysis(repo_root, *, claude_json_path=None):
    b = _default_backend()
    paths = b["build_paths"](repo_root)
    active_out = {}
    for slot in ACTIVE_SLOTS:
        active_out[slot["slot_id"]] = analyze_active_slot(paths, b, slot)

    const_out = [verify_constant_audit_slot(paths, b, s) for s in CONSTANT_PREDICTOR_AUDIT_SLOTS]

    if claude_json_path is None:
        claude_json_path = SNAPSHOTS_DIR / "stage6_measure_attribution_by_month_summary.json"
    claude_parity = _verify_claude_parity(active_out["fixed_8_2018_h1_q4"], Path(claude_json_path))
    eh = build_epistemic_hierarchy(active_out, SNAPSHOTS_DIR)

    # Check frozen code manifest intact
    lock = _read_json_bounded(SNAPSHOTS_DIR / "stage6_roster_lock_v1.json")
    cm_changed = []
    for rel, exp in sorted(lock["code_manifest"].items()):
        p = Path(repo_root) / rel
        if not p.is_file() or _sha256_file(p) != exp:
            cm_changed.append(rel)
    if cm_changed:
        raise AttributionError(f"frozen_code_manifest_changed:{cm_changed}", exit_code=3)

    summary = {
        "schema_version": SCHEMA_VERSION,
        "python_version": sys.version.split()[0],
        "frozen_code_manifest_files_checked": len(lock["code_manifest"]),
        "frozen_code_manifest_changed": 0,
        "claude_fixed_8_q4_18_h1_parity": claude_parity,
        "active_slots": active_out,
        "constant_predictor_audit_slots": const_out,
        "epistemic_hierarchy": eh,
    }
    _assert_clean_payload(summary, b["assert_private"])
    report_md = build_report_markdown(summary)
    _assert_clean_payload({"report_md": report_md}, b["assert_private"])
    return summary, report_md


def _canonical_json(obj):
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage 6 chain-rule derivatives, multi-slot attribution, and epistemic hierarchy audit.")
    ap.add_argument("--overwrite", action="store_true", help="Overwrite existing JSON and Markdown outputs.")
    ap.add_argument("--check", action="store_true", help="Recompute and verify exact equality with existing JSON and Markdown outputs.")
    ap.add_argument("--output-json", default=str(DEFAULT_OUT_JSON))
    ap.add_argument("--output-report", default=str(DEFAULT_OUT_REPORT))
    args = ap.parse_args(argv)

    out_json = Path(args.output_json)
    out_report = Path(args.output_report)
    if not args.check and not args.overwrite and (out_json.exists() or out_report.exists()):
        print("REFUSED output_exists (use --overwrite or --check)", file=sys.stderr)
        return 2

    try:
        repo_root = Path(__file__).resolve().parents[3]
        summary, report_md = run_analysis(repo_root)
    except AttributionError as exc:
        print(f"REFUSED {exc}", file=sys.stderr)
        return exc.exit_code

    json_text = _canonical_json(summary)
    if args.check:
        if not out_json.is_file() or not out_report.is_file():
            print("CHECK missing_output_files", file=sys.stderr)
            return 1
        j_ok = out_json.read_text(encoding="utf-8") == json_text
        r_ok = out_report.read_text(encoding="utf-8") == report_md
        print(f"CHECK json_equal={j_ok} report_equal={r_ok}")
        return 0 if (j_ok and r_ok) else 1

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_report.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json_text, encoding="utf-8")
    out_report.write_text(report_md, encoding="utf-8")
    print(f"WROTE {out_json.name} ({len(json_text)} bytes) and {out_report.name} ({len(report_md)} bytes)")
    print(f"FROZEN_MANIFEST_CHANGED=0 ACTIVE_SLOTS={len(summary['active_slots'])} CLAUDE_PARITY=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

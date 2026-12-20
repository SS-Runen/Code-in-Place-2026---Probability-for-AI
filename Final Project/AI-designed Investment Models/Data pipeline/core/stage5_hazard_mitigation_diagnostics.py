"""Reusable lock-compliant Stage 5 hazard-mitigation benchmark suite across authorized open quadrants (Tier 1 + h={1,12,36,60}) and all-quadrant value-free availability (zero locked-test access, zero closed-window values, zero private identifiers).

Written on 2026-12-17 implementing Version 4 anti-leakage rules and Agent_Governance_and_Quality_Gates.md (`G1-17`, `§3.5` Entry `252`, Hazards #1-#4). All candidate mitigation benchmarks execute strictly on quadrants explicitly authorized in `opening_ledger.tsv` (`Q1_18` currently), while closed `2019-2026` quadrants (`Q3_18`, `Q1_22`, `Q3_22`) emit strictly value-free presence/applicability counts and `Q2`/`Q4` locked-test quadrants remain sealed until Stage 6.
"""
import argparse
import csv
import datetime
import json
import math
import re
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.locks import LockViolationError, validate_open_training_request
from core.paths import build_project_paths, find_repo_root
from core.scoring import compute_ipw_company_mean_score, compute_realized_stratum_ipw_weights
from stages.stage3_align import TIER2_HORIZONS_LOCKED, apply_tier1_cutoff_mask
from stages.stage3_evaluate import fit_hurdle_lognormal_joint, score_hurdle_lognormal_joint

MAX_TIER1_ROWS = 50_000
MAX_TIER2_ROWS = 200_000
MAX_MACRO_ROWS = 50_000

OPEN_QUADRANTS_ALL = ("Q1_18", "Q3_18", "Q1_22", "Q3_22")
LOCKED_TEST_QUADRANTS = ("Q2_18", "Q4_18", "Q2_22", "Q4_22")
VIEW_KEYS = ("tier1", "h1", "h12", "h36", "h60")

OPEN_QUADRANT_SPECS = (
    ("Q1_18", "2018-12", "cutoff_2018_role", "in_cutoff_train_months", "cutoff_2018_pair_role", "in_cutoff_train_pair"),
    ("Q3_18", "2018-12", "cutoff_2018_role", "future_post_cutoff_months", "cutoff_2018_pair_role", "post_cutoff_future_pair"),
    ("Q1_22", "2022-12", "cutoff_2022_role", "in_cutoff_train_months", "cutoff_2022_pair_role", "in_cutoff_train_pair"),
    ("Q3_22", "2022-12", "cutoff_2022_role", "future_post_cutoff_months", "cutoff_2022_pair_role", "post_cutoff_future_pair"),
)

HAZARD1_MACRO_COLS = (
    "imf_gov_debt_gdp",
    "imf_gov_revenue_gdp",
    "imf_gov_balance_gdp",
    "imf_current_account_gdp",
    "imf_gdp_per_capita_usd",
    "gpr_home_country_index",
    "home_10y_yield",
    "bis_credit_priv_gdp_adj_a",
    "imf_priv_debt_gdp",
)

HAZARD3_RATIO_COLS = (
    "operating_margin",
    "roe",
    "trailing_12m_div_yield",
    "earnings_yield",
    "book_to_market",
    "gross_profitability",
    "us_fed_assets_12m_pct",
    "home_short_rate",
)

HAZARD3_TRANSFORM_NAMES = (
    "raw_z",
    "winsor_p01_p99",
    "raw_z_sigmoid",
    "robust_sigmoid",
    "robust_softsign",
    "robust_arctan",
    "robust_asinh",
    "raw_softsign",
    "raw_arctan",
    "raw_asinh",
    "yeo_johnson_softsign",
    "within_month_rank",
)

SUITE5_AUDIT_COLS = (
    "imf_gov_debt_gdp",
    "bis_credit_priv_gdp_adj_a",
    "imf_priv_debt_gdp",
    "operating_margin",
    "roe",
    "trailing_12m_div_yield",
    "earnings_yield",
    "book_to_market",
    "gross_profitability",
    "us_fed_assets_12m_pct",
    "home_short_rate",
    "home_10y_yield",
    "home_yield_curve",
)

HOME_LEAK_RE = re.compile(r"(?:file://|(?<![A-Za-z0-9_:/.-]))/home/[A-Za-z0-9_.-]+")


def _parse_float_opt(val):
    """Parses a TSV string as a finite float; returns None on empty, non-numeric, or non-finite inputs. Pure function."""
    s = str(val or "").strip()
    if not s:
        return None
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _is_nonempty_numeric_str(val):
    """Returns True if a TSV cell holds a finite numeric value without retaining the number. Pure function."""
    return _parse_float_opt(val) is not None


def _load_tsv_bounded(path, max_rows):
    """Reads a UTF-8 TSV table with a strict row bound. Pure given filesystem state."""
    rows = []
    with open(path, encoding="utf-8", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh, delimiter="\t"), start=1):
            if idx > max_rows:
                raise RuntimeError(f"{Path(path).name} exceeded max_rows={max_rows}")
            rows.append(row)
    return rows


def inspect_authorized_open_quadrants(ledger_path):
    """Inspects immutable `opening_ledger.tsv` to classify open and locked-test quadrants fail-closed. Pure given file state."""
    path = Path(ledger_path)
    if not path.is_file():
        raise LockViolationError(f"Refused: missing immutable opening ledger {path.name}")
    rows = _load_tsv_bounded(path, max_rows=5_000)

    authorized = set()
    authorized_locked = set()
    ledger_events = []
    for row in rows:
        ev = str(row.get("event_type") or "").strip()
        scope = str(row.get("cutoff_or_scope") or "").strip()
        notes = str(row.get("notes") or "").strip()
        ledger_events.append({"event_type": ev, "cutoff_or_scope": scope})
        if ev in ("STAGE4_CLOSED_ENTER_STAGE5", "PREREGISTRATION_LOCKED_D02_V1"):
            authorized.add("Q1_18")
        elif ev.startswith(("WINDOW_OPENED_", "QUADRANT_OPENED_")):
            hay = f"{ev} {scope} {notes}"
            if "Q1_18" in hay or "2018-12" in hay:
                authorized.add("Q1_18")
            if "Q1_22" in hay or "2019-2022" in hay or "2022-12" in hay:
                authorized.add("Q1_22")
            if "Q3_18" in hay:
                authorized.add("Q3_18")
            if "Q3_22" in hay or "2023-2026" in hay:
                authorized.add("Q3_22")
        elif ev.startswith("LOCKED_TEST_OPENED_"):
            hay = f"{ev} {scope} {notes}"
            for q_lt in LOCKED_TEST_QUADRANTS:
                if re.search(rf"(?<![A-Za-z0-9_]){re.escape(q_lt)}(?![A-Za-z0-9_])", hay):
                    authorized_locked.add(q_lt)

    authorized_open = [q for q in OPEN_QUADRANTS_ALL if q in authorized]
    closed_open = [q for q in OPEN_QUADRANTS_ALL if q not in authorized]
    auth_locked_list = [q for q in LOCKED_TEST_QUADRANTS if q in authorized_locked]
    sealed_locked_list = [q for q in LOCKED_TEST_QUADRANTS if q not in authorized_locked]
    return {
        "authorized_open": authorized_open,
        "closed_open": closed_open,
        "authorized_locked_test": auth_locked_list,
        "sealed_locked_test": sealed_locked_list,
        "ledger_event_count": len(ledger_events),
    }


def parse_stage6_quadrants_arg(quadrants_arg, ledger_info):
    """Validates Stage 6 quadrant requests strictly against `opening_ledger.tsv` (`authorized_open` + `authorized_locked_test`), refusing `'all'` and any sealed quadrant. Pure function."""
    raw = str(quadrants_arg or "authorized_locked_test").strip()
    auth_open = list(ledger_info.get("authorized_open") or ())
    auth_locked = list(ledger_info.get("authorized_locked_test") or ())
    if raw.lower() == "all":
        raise LockViolationError(
            "Refused: '--score-quadrants all' attempts to score sealed quadrants without explicit authorization"
        )
    if raw.lower() == "authorized_locked_test":
        if not auth_locked:
            raise LockViolationError(
                "Refused: no locked-test quadrants are authorized by a LOCKED_TEST_OPENED_* entry in opening_ledger.tsv"
            )
        return auth_locked
    if raw.lower() == "authorized_all":
        combined = auth_open + auth_locked
        if not combined:
            raise LockViolationError("Refused: no quadrants are authorized in opening_ledger.tsv")
        return combined

    allowed = set(auth_open) | set(auth_locked)
    known = set(OPEN_QUADRANTS_ALL) | set(LOCKED_TEST_QUADRANTS)
    out = []
    seen = set()
    for tok in (t.strip() for t in raw.split(",") if t.strip()):
        if tok not in known:
            raise ValueError(f"Unknown quadrant {tok!r}; expected one of {OPEN_QUADRANTS_ALL + LOCKED_TEST_QUADRANTS}")
        if tok not in allowed:
            kind = "locked-test" if tok in LOCKED_TEST_QUADRANTS else "closed post-cutoff"
            raise LockViolationError(
                f"Refused: {kind} quadrant {tok!r} is still sealed in opening_ledger.tsv "
                f"(authorized_open={auth_open}, authorized_locked_test={auth_locked})"
            )
        if tok not in seen:
            seen.add(tok)
            out.append(tok)
    if not out:
        raise ValueError("quadrants_arg must not be empty")
    return out


def parse_score_quadrants_arg(score_quadrants_arg, authorized_open):
    """Validates `--score-quadrants` against ledger authorization and unconditionally refuses locked-test/closed scopes. Pure function."""
    raw = str(score_quadrants_arg or "authorized").strip()
    if raw.lower() == "authorized":
        if not authorized_open:
            raise LockViolationError("Refused: no open quadrants are authorized in opening_ledger.tsv")
        return list(authorized_open)
    if raw.lower() == "all":
        raise LockViolationError(
            "Refused: '--score-quadrants all' attempts to score sealed Q2/Q4 locked-test and closed 2019-2026 windows"
        )

    requested = [tok.strip() for tok in raw.split(",") if tok.strip()]
    if not requested:
        raise ValueError("score_quadrants must not be empty")
    auth_set = set(authorized_open)
    out = []
    seen = set()
    for q_id in requested:
        if q_id in LOCKED_TEST_QUADRANTS:
            raise LockViolationError(
                f"Refused: quadrant {q_id!r} contains locked_test_company entities sealed until Stage 6 score-locked-test"
            )
        if q_id not in OPEN_QUADRANTS_ALL:
            raise ValueError(f"Unknown quadrant {q_id!r}; expected one of {OPEN_QUADRANTS_ALL}")
        if q_id not in auth_set:
            raise LockViolationError(
                f"Refused: quadrant {q_id!r} is still CLOSED under G1-17 in opening_ledger.tsv (authorized={list(authorized_open)})"
            )
        if q_id not in seen:
            seen.add(q_id)
            out.append(q_id)
    return out


def _sigmoid_arr(z, np):
    """Numerically overflow-safe elementwise logistic sigmoid in float64 using masked positive/negative branches. Pure function."""
    z_arr = np.asarray(z, dtype=np.float64)
    out = np.empty_like(z_arr, dtype=np.float64)
    pos = z_arr >= 0.0
    neg = ~pos
    if np.any(pos):
        out[pos] = 1.0 / (1.0 + np.exp(-z_arr[pos]))
    if np.any(neg):
        ez = np.exp(np.clip(z_arr[neg], -750.0, 0.0))
        out[neg] = ez / (1.0 + ez)
    return out


def _z_std_pair(tr_vals, te_vals, np):
    """Standardizes `(tr_vals, te_vals)` strictly by training mean and training SD (ddof=0). Pure function."""
    tr_a = np.asarray(tr_vals, dtype=np.float64).ravel()
    te_a = np.asarray(te_vals, dtype=np.float64).ravel()
    mu = float(np.mean(tr_a))
    sd = float(np.std(tr_a))
    sd = sd if sd > 1e-12 else 1.0
    return ((tr_a - mu) / sd).reshape(-1, 1), ((te_a - mu) / sd).reshape(-1, 1)


def _robust_center_scale(tr_vals, np):
    """Computes strictly training-fitted `(median, rscale)` with `IQR/1.3489795 -> 1.4826*MAD -> SD -> 1.0` fallback. Pure function."""
    tr_a = np.asarray(tr_vals, dtype=np.float64).ravel()
    med = float(np.median(tr_a))
    iqr = float(np.quantile(tr_a, 0.75) - np.quantile(tr_a, 0.25))
    if iqr > 1e-12:
        rscale = iqr / 1.3489795
    else:
        mad = float(np.median(np.abs(tr_a - med)))
        if mad > 1e-12:
            rscale = 1.482602218505602 * mad
        else:
            sd = float(np.std(tr_a))
            rscale = sd if sd > 1e-12 else 1.0
    return med, rscale


def _within_month_centered_rank(rows_sub, vals_sub, np, sp_stats):
    """Computes average-tie within-month ranks mapped linearly onto `[-1, +1]` using `buy_month` or `month`. Pure function."""
    by_ym = {}
    for idx_r, rr in enumerate(rows_sub):
        ym = str(rr.get("buy_month") or rr.get("month") or "")
        by_ym.setdefault(ym, []).append(idx_r)
    ranks = np.zeros(len(rows_sub), dtype=np.float64)
    for _ym, idxs in sorted(by_ym.items()):
        n_m = len(idxs)
        if n_m <= 1:
            continue
        rk = sp_stats.rankdata(np.array([vals_sub[i] for i in idxs], dtype=np.float64), method="average")
        scaled = 2.0 * (rk - 1.0) / float(n_m - 1) - 1.0
        for pos_i, orig_i in enumerate(idxs):
            ranks[orig_i] = float(scaled[pos_i])
    return ranks.reshape(-1, 1)


def apply_hazard3_transform(transform_name, v_tr, v_te, tr_rows, te_rows, np, sp_stats):
    """Applies one named outlier transform fitted strictly on `v_tr` and evaluates test ordering & boundary metrics. Pure function."""
    v_tr_a = np.asarray(v_tr, dtype=np.float64).ravel()
    v_te_a = np.asarray(v_te, dtype=np.float64).ravel()

    med, rscale = _robust_center_scale(v_tr_a, np)
    zrob_tr = (v_tr_a - med) / rscale
    zrob_te = (v_te_a - med) / rscale
    mu_raw = float(np.mean(v_tr_a))
    sd_raw = float(np.std(v_tr_a))
    sd_raw = sd_raw if sd_raw > 1e-12 else 1.0
    raw_z_tr = (v_tr_a - mu_raw) / sd_raw
    raw_z_te = (v_te_a - mu_raw) / sd_raw

    meta = {"robust_median": med, "robust_scale": rscale}
    boundary_ties_te = 0

    if transform_name == "raw_z":
        pre_tr, pre_te = raw_z_tr, raw_z_te
        X_tr, X_te = raw_z_tr.reshape(-1, 1), raw_z_te.reshape(-1, 1)
    elif transform_name == "winsor_p01_p99":
        q01 = float(np.quantile(v_tr_a, 0.01))
        q99 = float(np.quantile(v_tr_a, 0.99))
        pre_tr = np.clip(v_tr_a, q01, q99)
        pre_te = np.clip(v_te_a, q01, q99)
        boundary_ties_te = int(np.sum((v_te_a < q01) | (v_te_a > q99)))
        meta["train_p01"] = q01
        meta["train_p99"] = q99
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "raw_z_sigmoid":
        pre_tr = _sigmoid_arr(raw_z_tr, np)
        pre_te = _sigmoid_arr(raw_z_te, np)
        boundary_ties_te = int(np.sum((pre_te <= 0.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "robust_sigmoid":
        pre_tr = _sigmoid_arr(zrob_tr, np)
        pre_te = _sigmoid_arr(zrob_te, np)
        boundary_ties_te = int(np.sum((pre_te <= 0.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "robust_softsign":
        pre_tr = zrob_tr / (1.0 + np.abs(zrob_tr))
        pre_te = zrob_te / (1.0 + np.abs(zrob_te))
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "robust_arctan":
        inv_half_pi = 2.0 / math.pi
        pre_tr = inv_half_pi * np.arctan(zrob_tr)
        pre_te = inv_half_pi * np.arctan(zrob_te)
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "robust_asinh":
        pre_tr = np.arcsinh(zrob_tr)
        pre_te = np.arcsinh(zrob_te)
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "raw_softsign":
        pre_tr = v_tr_a / (1.0 + np.abs(v_tr_a))
        pre_te = v_te_a / (1.0 + np.abs(v_te_a))
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "raw_arctan":
        inv_half_pi = 2.0 / math.pi
        pre_tr = inv_half_pi * np.arctan(v_tr_a)
        pre_te = inv_half_pi * np.arctan(v_te_a)
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "raw_asinh":
        pre_tr = np.arcsinh(v_tr_a)
        pre_te = np.arcsinh(v_te_a)
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "yeo_johnson_softsign":
        try:
            yj_tr, lmbda = sp_stats.yeojohnson(zrob_tr)
            yj_te = sp_stats.yeojohnson(zrob_te, lmbda=lmbda)
            if (
                not math.isfinite(float(lmbda))
                or not np.all(np.isfinite(yj_tr))
                or not np.all(np.isfinite(yj_te))
            ):
                return {"status": "nonfinite_yj"}
            z_yj_tr, z_yj_te = _z_std_pair(yj_tr, yj_te, np)
            zy_tr = z_yj_tr.ravel()
            zy_te = z_yj_te.ravel()
            pre_tr = zy_tr / (1.0 + np.abs(zy_tr))
            pre_te = zy_te / (1.0 + np.abs(zy_te))
            boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
            meta["yeo_johnson_lambda"] = float(lmbda)
            X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
        except Exception as exc:
            return {"status": "nonfinite_yj", "error": str(exc)}
    elif transform_name == "within_month_rank":
        X_tr = _within_month_centered_rank(tr_rows, v_tr_a, np, sp_stats)
        X_te = _within_month_centered_rank(te_rows, v_te_a, np, sp_stats)
        pre_tr = X_tr.ravel()
        pre_te = X_te.ravel()
    else:
        raise ValueError(f"Unknown Hazard #3 transform: {transform_name!r}")

    if not np.all(np.isfinite(X_tr)) or not np.all(np.isfinite(X_te)):
        return {"status": "nonfinite_transformed"}

    n_uniq_raw_te = int(np.unique(v_te_a).size)
    n_uniq_pre_te = int(np.unique(pre_te).size)
    distinct_ratio = float(n_uniq_pre_te / max(1, n_uniq_raw_te))

    if n_uniq_raw_te <= 1 or n_uniq_pre_te <= 1:
        rho = None
    else:
        res_rho = sp_stats.spearmanr(v_te_a, pre_te)
        rho_val = float(res_rho.statistic)
        rho = rho_val if math.isfinite(rho_val) else None

    return {
        "status": "ok",
        "pre_tr": pre_tr,
        "pre_te": pre_te,
        "X_tr": X_tr,
        "X_te": X_te,
        "test_spearman_rho_vs_raw": rho,
        "test_exact_boundary_ties": boundary_ties_te,
        "test_distinct_ratio": distinct_ratio,
        "meta": meta,
    }


def _fit_baseline_once(tr_sub, te_sub, np):
    """Fits and scores the empty Option 2A baseline once per `(view, subset)` for fast cached candidate evaluation. Pure function."""
    tr_m = np.array([float(r["m_direction"]) for r in tr_sub], dtype=np.float64)
    tr_w = np.array([float(r["w_gap"]) for r in tr_sub], dtype=np.float64)
    te_m = np.array([float(r["m_direction"]) for r in te_sub], dtype=np.float64)
    te_w = np.array([float(r["w_gap"]) for r in te_sub], dtype=np.float64)
    mb = fit_hurdle_lognormal_joint(
        np.zeros((len(tr_sub), 0), dtype=np.float64),
        tr_m,
        tr_w,
        m_distribution="student_t",
    )
    sb = score_hurdle_lognormal_joint(
        mb,
        np.zeros((len(te_sub), 0), dtype=np.float64),
        te_m,
        te_w,
    )
    return {
        "tr_m": tr_m,
        "tr_w": tr_w,
        "te_m": te_m,
        "te_w": te_w,
        "m_df": float(mb["m_df"]),
        "sb_joint": sb["joint_log10"],
        "sb_m": sb["m_log10"],
        "sb_w": sb["w_log10"],
    }


def _score_candidate_vs_baseline(base, X_tr, X_te, np):
    """Fits Option 2A candidate using cached `m_df` and scores out-of-sample gains against cached baseline. Pure function."""
    mc = fit_hurdle_lognormal_joint(
        X_tr,
        base["tr_m"],
        base["tr_w"],
        m_distribution="student_t",
        fixed_m_df=base["m_df"],
    )
    sc = score_hurdle_lognormal_joint(mc, X_te, base["te_m"], base["te_w"])
    return {
        "joint_gain": float(np.mean(sc["joint_log10"] - base["sb_joint"])),
        "m_gain": float(np.mean(sc["m_log10"] - base["sb_m"])),
        "w_gain": float(np.mean(sc["w_log10"] - base["sb_w"])),
        "sc_joint": sc["joint_log10"],
    }


def _split_adhoc_folds(rows_view, *, min_tr=20, min_te=10, min_tr_cos=3, min_te_cos=2):
    """Splits open rows on frozen `train_cv_fold` (`1-3` -> `4-5`) and checks count floors. Pure function."""
    tr_sub = [r for r in rows_view if str(r.get("train_cv_fold") or "").strip() in ("1", "2", "3")]
    te_sub = [r for r in rows_view if str(r.get("train_cv_fold") or "").strip() in ("4", "5")]
    tr_cos = {r["entity_id"] for r in tr_sub}
    te_cos = {r["entity_id"] for r in te_sub}
    if (
        len(tr_sub) < min_tr
        or len(te_sub) < min_te
        or len(tr_cos) < min_tr_cos
        or len(te_cos) < min_te_cos
        or (tr_cos & te_cos)
    ):
        return None, None, {
            "status": "insufficient_rows",
            "n_train": len(tr_sub),
            "n_test": len(te_sub),
            "n_train_companies": len(tr_cos),
            "n_test_companies": len(te_cos),
        }
    return tr_sub, te_sub, None


def build_precutoff_macro_economy_stats(macro_path, *, cutoff_month="2018-12", columns=()):
    """Computes pre-cutoff `(mean, sd)` per `economy_iso2` strictly from `macro_monthly_panel.tsv` without test or post-cutoff leakage. Pure given file state."""
    cm = str(cutoff_month)
    sums = {}
    sq_sums = {}
    counts = {}
    cols = tuple(columns)
    with open(macro_path, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        for idx, row in enumerate(reader, start=1):
            if idx > MAX_MACRO_ROWS:
                raise RuntimeError(f"macro_monthly_panel exceeded MAX_MACRO_ROWS={MAX_MACRO_ROWS}")
            m_str = str(row.get("month") or "").strip()
            if not m_str or m_str > cm:
                continue
            iso = str(row.get("economy_iso2") or "").strip()
            if not iso:
                continue
            if iso not in sums:
                sums[iso] = {c: 0.0 for c in cols}
                sq_sums[iso] = {c: 0.0 for c in cols}
                counts[iso] = {c: 0 for c in cols}
            s_iso = sums[iso]
            q_iso = sq_sums[iso]
            n_iso = counts[iso]
            for c in cols:
                v = _parse_float_opt(row.get(c))
                if v is not None:
                    s_iso[c] += v
                    q_iso[c] += v * v
                    n_iso[c] += 1

    out = {}
    for iso in sorted(sums):
        eco_map = {}
        for c in cols:
            n = counts[iso][c]
            if n < 2:
                continue
            mu = sums[iso][c] / n
            var = max(0.0, (sq_sums[iso][c] / n) - (mu * mu))
            sd = math.sqrt(var)
            if sd > 1e-12:
                eco_map[c] = {"mean": mu, "sd": sd, "n_months": n}
        out[iso] = eco_map
    return out


def _empty_suite5_view_cell():
    """Initializes an integer-only, zero-value accumulator for one Suite 5 `(quadrant, view)` cell. Pure function."""
    return {
        "total_rows": 0,
        "obs_rows": 0,
        "obs_cos": set(),
        "tw_cos": set(),
        "us_cos": set(),
        "tw_bm_only_inferred_le0_rows": 0,
        "tw_bm_only_inferred_le0_cos": set(),
        "col_rows": {c: 0 for c in SUITE5_AUDIT_COLS},
        "col_cos": {c: set() for c in SUITE5_AUDIT_COLS},
    }


def _update_suite5_cell(cell, row, eid, jx, cols_present):
    """Updates one Suite 5 cell with integer presence counts only (never stores values). Pure function."""
    cell["obs_rows"] += 1
    cell["obs_cos"].add(eid)
    if jx == "TW":
        cell["tw_cos"].add(eid)
        if cols_present.get("book_to_market", False) and not cols_present.get("earnings_yield", False):
            cell["tw_bm_only_inferred_le0_rows"] += 1
            cell["tw_bm_only_inferred_le0_cos"].add(eid)
    elif jx == "US":
        cell["us_cos"].add(eid)
    for c in SUITE5_AUDIT_COLS:
        if cols_present.get(c, False):
            cell["col_rows"][c] += 1
            cell["col_cos"][c].add(eid)


def _finalize_suite5_cell(cell, *, data_exposure_mode):
    """Serializes integer Suite 5 counts deterministically without company identifiers. Pure function."""
    return {
        "data_exposure_mode": data_exposure_mode,
        "total_rows_in_scope": cell["total_rows"],
        "observed_full_month_rows": cell["obs_rows"],
        "observed_companies": len(cell["obs_cos"]),
        "tw_companies": len(cell["tw_cos"]),
        "us_companies": len(cell["us_cos"]),
        "tw_bm_only_inferred_le0": {
            "rows": cell["tw_bm_only_inferred_le0_rows"],
            "companies": len(cell["tw_bm_only_inferred_le0_cos"]),
        },
        "audited_columns": {
            c: {"rows": cell["col_rows"][c], "companies": len(cell["col_cos"][c])}
            for c in SUITE5_AUDIT_COLS
        },
    }


def _load_authorized_open_views_and_suite5(
    *,
    entity_master_path,
    tier1_path,
    tier2_path,
    score_quadrants,
    authorized_open,
):
    """Streams aligned Tier 1 & Tier 2 training TSVs, verifies `entity_master_v1.tsv` train membership, emits Suite 5 value-free counts for all 4 open quadrants x 5 views, and validates rows strictly for `score_quadrants`. Pure given files."""
    entity_master_rows = _load_tsv_bounded(entity_master_path, max_rows=50_000)
    em_by_id = {str(r["entity_id"]): r for r in entity_master_rows}
    train_ids = {eid for eid, r in em_by_id.items() if r.get("side") == "train_company"}

    score_set = set(score_quadrants)
    auth_set = set(authorized_open)
    modes = {q: ("authorized_open_scored" if q in score_set else ("authorized_open_unscored" if q in auth_set else "value_free_count_only_g1_17_closed")) for q in OPEN_QUADRANTS_ALL}

    suite5_cells = {q: {v: _empty_suite5_view_cell() for v in VIEW_KEYS} for q in OPEN_QUADRANTS_ALL}
    stored_views = {q: {v: [] for v in VIEW_KEYS} for q in score_quadrants}

    locked_test_rows_read = 0
    post_2018_value_rows_stored = 0

    def _check_train_entity(raw, src_name):
        nonlocal locked_test_rows_read
        eid = str(raw.get("entity_id") or "")
        m_row = em_by_id.get(eid)
        if raw.get("side") != "train_company" or m_row is None or m_row.get("side") != "train_company":
            locked_test_rows_read += 1
            raise LockViolationError(f"Unauthorized or locked_test_company entity {eid!r} found in {src_name}")
        return eid

    # 1. Stream aligned_tier1_train.tsv once
    with open(tier1_path, encoding="utf-8", newline="") as fh:
        for idx, raw in enumerate(csv.DictReader(fh, delimiter="\t"), start=1):
            if idx > MAX_TIER1_ROWS:
                raise RuntimeError(f"aligned_tier1_train exceeded MAX_TIER1_ROWS={MAX_TIER1_ROWS}")
            eid = _check_train_entity(raw, Path(tier1_path).name)
            jx = str(raw.get("jurisdiction_exchange") or "")
            tstat = str(raw.get("target_status") or "")
            masked_18 = None
            masked_22 = None

            for q_id, cut_m, rcol, rval, _pcol, _pval in OPEN_QUADRANT_SPECS:
                if raw.get(rcol) != rval:
                    continue
                cell = suite5_cells[q_id]["tier1"]
                cell["total_rows"] += 1
                if tstat != "observed_full_month":
                    continue
                if cut_m == "2018-12":
                    if masked_18 is None:
                        masked_18 = apply_tier1_cutoff_mask(raw, "2018-12")
                    row_eval = masked_18
                else:
                    if masked_22 is None:
                        masked_22 = apply_tier1_cutoff_mask(raw, "2022-12")
                    row_eval = masked_22
                cols_pres = {c: _is_nonempty_numeric_str(row_eval.get(c)) for c in SUITE5_AUDIT_COLS}
                _update_suite5_cell(cell, row_eval, eid, jx, cols_pres)

                if q_id in score_set:
                    rec = dict(row_eval)
                    m_mask_col = "macro_tier1_masked_2018" if cut_m == "2018-12" else "macro_tier1_masked_2022"
                    f_mask_col = "fund_tier1_masked_2018" if cut_m == "2018-12" else "fund_tier1_masked_2022"
                    m_masked = (rec.get(m_mask_col) == "period_ends_after_cutoff")
                    f_masked = (rec.get(f_mask_col) == "period_ends_after_cutoff")
                    rec["macro_status_flag"] = "period_ends_after_cutoff" if m_masked else "unmasked"
                    rec["fund_status_flag"] = "period_ends_after_cutoff" if f_masked else "unmasked"
                    un_m = "" if m_masked else rec.get("macro_input_period_end", "")
                    un_f = "" if f_masked else rec.get("fund_input_period_end", "")
                    rec["input_period_end"] = max([x for x in (un_m, un_f) if x], default="")
                    rec["status_flag"] = "period_ends_after_cutoff" if not rec["input_period_end"] else "partial_unmasked_active"
                    if str(rec.get("month") or "") > "2018-12":
                        post_2018_value_rows_stored += 1
                    stored_views[q_id]["tier1"].append(rec)

    # 2. Stream aligned_tier2_train.tsv once
    with open(tier2_path, encoding="utf-8", newline="") as fh:
        for idx, raw in enumerate(csv.DictReader(fh, delimiter="\t"), start=1):
            if idx > MAX_TIER2_ROWS:
                raise RuntimeError(f"aligned_tier2_train exceeded MAX_TIER2_ROWS={MAX_TIER2_ROWS}")
            eid = _check_train_entity(raw, Path(tier2_path).name)
            h = int(raw.get("horizon_months") or 0)
            if h not in TIER2_HORIZONS_LOCKED:
                continue
            vkey = f"h{h}"
            jx = str(raw.get("jurisdiction_exchange") or "")
            tstat = str(raw.get("target_status") or "")
            cols_pres = None

            for q_id, cut_m, _rcol, _rval, pcol, pval in OPEN_QUADRANT_SPECS:
                if raw.get(pcol) != pval:
                    continue
                cell = suite5_cells[q_id][vkey]
                cell["total_rows"] += 1
                if tstat != "observed_full_month":
                    continue
                if cols_pres is None:
                    cols_pres = {c: _is_nonempty_numeric_str(raw.get(c)) for c in SUITE5_AUDIT_COLS}
                _update_suite5_cell(cell, raw, eid, jx, cols_pres)

                if q_id in score_set:
                    rec = dict(raw)
                    rec["month"] = rec["buy_month"]
                    m_end = rec.get("macro_input_period_end", "")
                    f_end = rec.get("fund_input_period_end", "")
                    rec["input_period_end"] = max([x for x in (m_end, f_end) if x], default="")
                    if str(rec.get("sell_month") or "") > "2018-12":
                        post_2018_value_rows_stored += 1
                    stored_views[q_id][vkey].append(rec)

    # 3. Validate every loaded view through core.locks.validate_open_training_request
    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        allow_post_cut = q_id in ("Q3_18", "Q3_22")
        for vkey in VIEW_KEYS:
            vrows = stored_views[q_id][vkey]
            if not vrows:
                continue
            validate_open_training_request(
                vrows,
                feature_columns=(),
                cutoff_month=cut_m,
                tier="tier1" if vkey == "tier1" else "tier2",
                tier1_cutoff_policy="mask_inputs",
                allow_locked_test=False,
                allow_closed_post_cutoff=allow_post_cut,
            )

    suite5_out = {
        "open_quadrants": {
            q_id: {vkey: _finalize_suite5_cell(suite5_cells[q_id][vkey], data_exposure_mode=modes[q_id]) for vkey in VIEW_KEYS}
            for q_id in OPEN_QUADRANTS_ALL
        },
        "sealed_locked_test_quadrants": {
            q_id: {"status": "locked_test_sealed_until_stage6", "locked_test_rows_read": 0}
            for q_id in LOCKED_TEST_QUADRANTS
        },
    }
    return {
        "entity_master_rows": entity_master_rows,
        "train_ids": train_ids,
        "stored_views": stored_views,
        "suite5_matrix": suite5_out,
        "guard_counts": {
            "locked_test_rows_read": locked_test_rows_read,
            "post_2018_value_rows_stored": post_2018_value_rows_stored,
        },
    }


def _evaluate_suite1_hazard1_view(rows_view, macro_eco_stats, np):
    """Suite 1: Hazard #1 cross-market macro de-confounding across all economies (gov & private debt) for one view. Pure function."""
    tr_all, te_all, err_sp = _split_adhoc_folds(rows_view)
    if err_sp is not None:
        return err_sp

    out_cols = {}
    for col in HAZARD1_MACRO_COLS:
        tr_sub = [
            r for r in tr_all
            if _parse_float_opt(r.get(col)) is not None
            and col in macro_eco_stats.get(str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or ""), {})
        ]
        te_sub = [
            r for r in te_all
            if _parse_float_opt(r.get(col)) is not None
            and col in macro_eco_stats.get(str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or ""), {})
        ]
        tr_cos = {r["entity_id"] for r in tr_sub}
        te_cos = {r["entity_id"] for r in te_sub}
        if len(tr_sub) < 20 or len(te_sub) < 10 or len(tr_cos) < 3 or len(te_cos) < 2 or (tr_cos & te_cos):
            out_cols[col] = {
                "status": "insufficient_rows",
                "n_train": len(tr_sub),
                "n_test": len(te_sub),
                "n_train_companies": len(tr_cos),
                "n_test_companies": len(te_cos),
            }
            continue

        base = _fit_baseline_once(tr_sub, te_sub, np)
        v_tr = np.array([float(_parse_float_opt(r.get(col))) for r in tr_sub], dtype=np.float64)
        v_te = np.array([float(_parse_float_opt(r.get(col))) for r in te_sub], dtype=np.float64)
        is_tw_tr = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in tr_sub], dtype=np.float64)
        is_tw_te = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in te_sub], dtype=np.float64)
        ecos_tr = [str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "") for r in tr_sub]
        ecos_te = [str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "") for r in te_sub]

        # 1. Pooled standardized raw levels
        X_raw_tr, X_raw_te = _z_std_pair(v_tr, v_te, np)

        # 2. Entry 252 rule: within-economy z using all-economy pre-cutoff macro_monthly_panel.tsv, NO is_TW
        X_mp_tr = np.array([[(v_tr[i] - macro_eco_stats[ecos_tr[i]][col]["mean"]) / macro_eco_stats[ecos_tr[i]][col]["sd"]] for i in range(len(tr_sub))], dtype=np.float64)
        X_mp_te = np.array([[(v_te[i] - macro_eco_stats[ecos_te[i]][col]["mean"]) / macro_eco_stats[ecos_te[i]][col]["sd"]] for i in range(len(te_sub))], dtype=np.float64)

        # 3. Stock-rows-fitted within-economy z (shows unseen single-company economy gap vs macro_panel)
        by_eco_vals = {}
        for i, eco in enumerate(ecos_tr):
            by_eco_vals.setdefault(eco, []).append(float(v_tr[i]))
        stock_stats = {}
        for eco, vals in by_eco_vals.items():
            if len(vals) >= 2:
                arr_e = np.array(vals, dtype=np.float64)
                sd_e = float(np.std(arr_e))
                if sd_e > 1e-12:
                    stock_stats[eco] = (float(np.mean(arr_e)), sd_e)
        mu_pool = float(np.mean(v_tr))
        sd_pool = float(np.std(v_tr))
        sd_pool = sd_pool if sd_pool > 1e-12 else 1.0
        n_unseen_stock_eco_te = sum(1 for eco in ecos_te if eco not in stock_stats)
        X_sr_tr = np.array([[(v_tr[i] - stock_stats.get(ecos_tr[i], (mu_pool, sd_pool))[0]) / stock_stats.get(ecos_tr[i], (mu_pool, sd_pool))[1]] for i in range(len(tr_sub))], dtype=np.float64)
        X_sr_te = np.array([[(v_te[i] - stock_stats.get(ecos_te[i], (mu_pool, sd_pool))[0]) / stock_stats.get(ecos_te[i], (mu_pool, sd_pool))[1]] for i in range(len(te_sub))], dtype=np.float64)

        # 4. is_TW only & 5. is_TW + within_economy_z_macro_panel
        has_both_jx = (0.0 < float(np.mean(is_tw_tr)) < 1.0) and (0.0 < float(np.mean(is_tw_te)) < 1.0)
        if has_both_jx:
            v_all = np.concatenate([v_tr, v_te])
            tw_all = np.concatenate([is_tw_tr, is_tw_te])
            mp_all = np.concatenate([X_mp_tr[:, 0], X_mp_te[:, 0]])
            r_raw = float(np.corrcoef(v_all, tw_all)[0, 1]) if np.std(v_all) > 1e-12 else 0.0
            r_mp = float(np.corrcoef(mp_all, tw_all)[0, 1]) if np.std(mp_all) > 1e-12 else 0.0
            res_tw = _score_candidate_vs_baseline(base, is_tw_tr.reshape(-1, 1), is_tw_te.reshape(-1, 1), np)
            res_both = _score_candidate_vs_baseline(base, np.column_stack([is_tw_tr, X_mp_tr[:, 0]]), np.column_stack([is_tw_te, X_mp_te[:, 0]]), np)
            tw_only_rec = {k: res_tw[k] for k in ("joint_gain", "m_gain", "w_gain")}
            both_rec = {k: res_both[k] for k in ("joint_gain", "m_gain", "w_gain")}
        else:
            r_raw = None
            r_mp = None
            tw_only_rec = {"status": "single_exchange_subset"}
            both_rec = {"status": "single_exchange_subset"}

        res_raw = _score_candidate_vs_baseline(base, X_raw_tr, X_raw_te, np)
        res_mp = _score_candidate_vs_baseline(base, X_mp_tr, X_mp_te, np)
        res_sr = _score_candidate_vs_baseline(base, X_sr_tr, X_sr_te, np)

        out_cols[col] = {
            "status": "ok",
            "n_train": len(tr_sub),
            "n_test": len(te_sub),
            "n_train_companies": len(tr_cos),
            "n_test_companies": len(te_cos),
            "n_economies": len(set(ecos_tr) | set(ecos_te)),
            "economies": sorted(set(ecos_tr) | set(ecos_te)),
            "has_tw_and_us": has_both_jx,
            "r_with_is_tw_raw": r_raw,
            "r_with_is_tw_macro_panel_z": r_mp,
            "n_test_unseen_stock_eco_rows": n_unseen_stock_eco_te,
            "is_tw_only": tw_only_rec,
            "raw_level_pooled": {k: res_raw[k] for k in ("joint_gain", "m_gain", "w_gain")},
            "within_economy_z_macro_panel": {k: res_mp[k] for k in ("joint_gain", "m_gain", "w_gain")},
            "within_economy_z_stock_rows": {k: res_sr[k] for k in ("joint_gain", "m_gain", "w_gain")},
            "is_tw_plus_within_economy_z": both_rec,
        }
    return {"status": "ok", "columns": out_cols}


def _evaluate_suite2_hazard3_view(rows_view, np, sp_stats):
    """Suite 2: Hazard #3 `12` outlier transforms across heavy-tail ratios and macro series for one view. Pure function."""
    tr_all, te_all, err_sp = _split_adhoc_folds(rows_view)
    if err_sp is not None:
        return err_sp

    out_cols = {}
    for col in HAZARD3_RATIO_COLS:
        tr_sub = [r for r in tr_all if _parse_float_opt(r.get(col)) is not None]
        te_sub = [r for r in te_all if _parse_float_opt(r.get(col)) is not None]
        tr_cos = {r["entity_id"] for r in tr_sub}
        te_cos = {r["entity_id"] for r in te_sub}
        if len(tr_sub) < 20 or len(te_sub) < 10 or len(tr_cos) < 3 or len(te_cos) < 2 or (tr_cos & te_cos):
            out_cols[col] = {
                "status": "insufficient_rows",
                "n_train": len(tr_sub),
                "n_test": len(te_sub),
                "n_train_companies": len(tr_cos),
                "n_test_companies": len(te_cos),
            }
            continue

        base = _fit_baseline_once(tr_sub, te_sub, np)
        v_tr = np.array([float(_parse_float_opt(r.get(col))) for r in tr_sub], dtype=np.float64)
        v_te = np.array([float(_parse_float_opt(r.get(col))) for r in te_sub], dtype=np.float64)

        tr_results = {}
        for tname in HAZARD3_TRANSFORM_NAMES:
            t_res = apply_hazard3_transform(tname, v_tr, v_te, tr_sub, te_sub, np, sp_stats)
            if t_res["status"] != "ok":
                tr_results[tname] = t_res
                continue
            scored = _score_candidate_vs_baseline(base, t_res["X_tr"], t_res["X_te"], np)
            tr_results[tname] = {
                "status": "ok",
                "joint_gain": scored["joint_gain"],
                "m_gain": scored["m_gain"],
                "w_gain": scored["w_gain"],
                "test_spearman_rho_vs_raw": t_res["test_spearman_rho_vs_raw"],
                "test_exact_boundary_ties": t_res["test_exact_boundary_ties"],
                "test_distinct_ratio": t_res["test_distinct_ratio"],
            }
        out_cols[col] = {
            "status": "ok",
            "n_train": len(tr_sub),
            "n_test": len(te_sub),
            "n_train_companies": len(tr_cos),
            "n_test_companies": len(te_cos),
            "transforms": tr_results,
        }
    return {"status": "ok", "columns": out_cols}


def _evaluate_suite3_hazard2_view(rows_view, entity_master_rows, feasible_pool_overrides, np, sp_stats):
    """Suite 3: Hazard #2 MNAR `earnings_yield` mitigations, covariate prediction, US-only negative depth, and IPW company-mean comparison. Pure function."""
    tr_all, te_all, err_sp = _split_adhoc_folds(rows_view)
    if err_sp is not None:
        return err_sp

    def _in_ey_universe(r):
        return (_parse_float_opt(r.get("earnings_yield")) is not None) or (
            r.get("jurisdiction_exchange") == "TW" and _parse_float_opt(r.get("book_to_market")) is not None
        )

    xm_tr = [r for r in tr_all if _in_ey_universe(r)]
    xm_te = [r for r in te_all if _in_ey_universe(r)]
    xm_tr_cos = {r["entity_id"] for r in xm_tr}
    xm_te_cos = {r["entity_id"] for r in xm_te}

    # Covariate model predicting US negative earnings depth asinh(ey / 0.05) from shared cross-market vars
    cov_cols = ("real_2025_usd_mcap_fx", "book_to_market", "trailing_12m_div_yield", "lag1_w_gap", "lag1_m_direction")

    def _row_cov_vec(r):
        vals = [_parse_float_opt(r.get(c)) for c in cov_cols]
        if any(v is None for v in vals) or vals[0] <= 0.0:
            return None
        return [math.log10(vals[0]), math.asinh(vals[1]), vals[2], vals[3], vals[4]]

    cov_info = {"status": "insufficient_rows"}
    beta_cov = None
    mu_cov = None
    sd_cov = None
    us_neg_cov_tr = []
    us_neg_y_tr = []
    us_neg_cov_te = []
    us_neg_y_te = []
    for r in tr_all:
        ey = _parse_float_opt(r.get("earnings_yield"))
        if r.get("jurisdiction_exchange") == "US" and ey is not None and ey <= 0.0:
            v = _row_cov_vec(r)
            if v is not None:
                us_neg_cov_tr.append(v)
                us_neg_y_tr.append(math.asinh(ey / 0.05))
    for r in te_all:
        ey = _parse_float_opt(r.get("earnings_yield"))
        if r.get("jurisdiction_exchange") == "US" and ey is not None and ey <= 0.0:
            v = _row_cov_vec(r)
            if v is not None:
                us_neg_cov_te.append(v)
                us_neg_y_te.append(math.asinh(ey / 0.05))
    if len(us_neg_cov_tr) >= 10:
        Xc_tr = np.array(us_neg_cov_tr, dtype=np.float64)
        yc_tr = np.array(us_neg_y_tr, dtype=np.float64)
        mu_cov = Xc_tr.mean(axis=0)
        sd_cov = np.where(Xc_tr.std(axis=0) > 1e-12, Xc_tr.std(axis=0), 1.0)
        Z_cov_tr = np.hstack([np.ones((len(Xc_tr), 1), dtype=np.float64), (Xc_tr - mu_cov) / sd_cov])
        beta_cov = np.linalg.lstsq(Z_cov_tr, yc_tr, rcond=None)[0]
        pred_cov_tr = Z_cov_tr @ beta_cov
        denom_tr = float(np.sum((yc_tr - np.mean(yc_tr)) ** 2))
        r2_cov_tr = (1.0 - float(np.sum((yc_tr - pred_cov_tr) ** 2)) / denom_tr) if denom_tr > 1e-12 else 0.0
        cov_info = {"status": "ok", "n_train_us_neg": len(Xc_tr), "n_test_us_neg": len(us_neg_cov_te), "cov_r2_train": r2_cov_tr, "cov_r2_test": None, "cov_r_test": None}
        if len(us_neg_cov_te) >= 5:
            Xc_te = np.array(us_neg_cov_te, dtype=np.float64)
            yc_te = np.array(us_neg_y_te, dtype=np.float64)
            Z_cov_te = np.hstack([np.ones((len(Xc_te), 1), dtype=np.float64), (Xc_te - mu_cov) / sd_cov])
            pred_cov_te = Z_cov_te @ beta_cov
            denom_te = float(np.sum((yc_te - np.mean(yc_tr)) ** 2))
            if denom_te > 1e-12:
                cov_info["cov_r2_test"] = 1.0 - float(np.sum((yc_te - pred_cov_te) ** 2)) / denom_te
            if float(np.std(yc_te)) > 1e-12 and float(np.std(pred_cov_te)) > 1e-12:
                cov_info["cov_r_test"] = float(np.corrcoef(yc_te, pred_cov_te)[0, 1])

    cross_market_out = {"status": "insufficient_rows", "n_train": len(xm_tr), "n_test": len(xm_te)}
    pos_tr = np.array([float(_parse_float_opt(r.get("earnings_yield"))) for r in xm_tr if (_parse_float_opt(r.get("earnings_yield")) or 0.0) > 0.0], dtype=np.float64)
    neg_tr = np.array([float(_parse_float_opt(r.get("earnings_yield"))) for r in xm_tr if _parse_float_opt(r.get("earnings_yield")) is not None and float(_parse_float_opt(r.get("earnings_yield"))) <= 0.0], dtype=np.float64)
    if (
        len(xm_tr) >= 20
        and len(xm_te) >= 10
        and len(xm_tr_cos) >= 3
        and len(xm_te_cos) >= 2
        and not (xm_tr_cos & xm_te_cos)
        and len(pos_tr) >= 5
        and len(neg_tr) >= 2
    ):
        base = _fit_baseline_once(xm_tr, xm_te, np)
        p_med, p_scale = _robust_center_scale(pos_tr, np)
        n_med, n_scale = _robust_center_scale(neg_tr, np)

        def _neg_soft(vals):
            z = (vals - n_med) / n_scale
            return z / (1.0 + np.abs(z))

        n_mean_soft = float(np.mean(_neg_soft(neg_tr)))
        imp0_all_tr = np.array([float(_parse_float_opt(r.get("earnings_yield")) or 0.0) for r in xm_tr], dtype=np.float64)
        all_med, all_scale = _robust_center_scale(imp0_all_tr, np)

        def _build_xm(sub):
            is_tw = np.zeros(len(sub), dtype=np.float64)
            is_tw_imp = np.zeros(len(sub), dtype=np.float64)
            is_nonpos = np.zeros(len(sub), dtype=np.float64)
            ey_pos = np.zeros(len(sub), dtype=np.float64)
            neg_exc = np.zeros(len(sub), dtype=np.float64)
            imp0_soft = np.zeros(len(sub), dtype=np.float64)
            cov_imp_soft = np.zeros(len(sub), dtype=np.float64)

            for i, r in enumerate(sub):
                if r.get("jurisdiction_exchange") == "TW":
                    is_tw[i] = 1.0
                ey = _parse_float_opt(r.get("earnings_yield"))
                if ey is not None and ey > 0.0:
                    zp = (ey - p_med) / p_scale
                    ey_pos[i] = 1.0 + (zp / (1.0 + abs(zp)))
                    za = (ey - all_med) / all_scale
                    imp0_soft[i] = za / (1.0 + abs(za))
                    cov_imp_soft[i] = imp0_soft[i]
                elif ey is not None and ey <= 0.0:
                    is_nonpos[i] = 1.0
                    zn = (ey - n_med) / n_scale
                    neg_exc[i] = (zn / (1.0 + abs(zn))) - n_mean_soft
                    za = (ey - all_med) / all_scale
                    imp0_soft[i] = za / (1.0 + abs(za))
                    cov_imp_soft[i] = imp0_soft[i]
                else:
                    is_nonpos[i] = 1.0
                    is_tw_imp[i] = 1.0
                    za0 = (0.0 - all_med) / all_scale
                    imp0_soft[i] = za0 / (1.0 + abs(za0))
                    pred_ey = 0.0
                    if beta_cov is not None:
                        cvec = _row_cov_vec(r)
                        if cvec is not None:
                            zvec = (np.array(cvec, dtype=np.float64) - mu_cov) / sd_cov
                        else:
                            zvec = np.zeros(len(cov_cols), dtype=np.float64)
                        pred_asinh = min(0.0, float(beta_cov[0] + np.dot(beta_cov[1:], zvec)))
                        pred_ey = 0.05 * math.sinh(pred_asinh)
                    zac = (pred_ey - all_med) / all_scale
                    cov_imp_soft[i] = zac / (1.0 + abs(zac))
            return is_tw, is_tw_imp, is_nonpos, ey_pos, neg_exc, imp0_soft, cov_imp_soft

        tw_tr, twi_tr, np_tr, ep_tr, ne_tr, i0_tr, cv_tr = _build_xm(xm_tr)
        tw_te, twi_te, np_te, ep_te, ne_te, i0_te, cv_te = _build_xm(xm_te)

        r_neg_exc_is_tw = float(np.corrcoef(ne_tr, tw_tr)[0, 1]) if (np.std(ne_tr) > 1e-12 and np.std(tw_tr) > 1e-12) else 0.0
        r_nonpos_is_tw = float(np.corrcoef(np_tr, tw_tr)[0, 1]) if (np.std(np_tr) > 1e-12 and np.std(tw_tr) > 1e-12) else 0.0
        r_twimp_is_tw = float(np.corrcoef(twi_tr, tw_tr)[0, 1]) if (np.std(twi_tr) > 1e-12 and np.std(tw_tr) > 1e-12) else 0.0

        s_tw = _score_candidate_vs_baseline(base, tw_tr.reshape(-1, 1), tw_te.reshape(-1, 1), np)
        s_naive = _score_candidate_vs_baseline(base, np.column_stack([i0_tr, twi_tr]), np.column_stack([i0_te, twi_te]), np)
        s_sym = _score_candidate_vs_baseline(base, np.column_stack([ep_tr, np_tr]), np.column_stack([ep_te, np_te]), np)
        s_pw = _score_candidate_vs_baseline(base, np.column_stack([ep_tr, np_tr, ne_tr]), np.column_stack([ep_te, np_te, ne_te]), np)
        s_cov = _score_candidate_vs_baseline(base, np.column_stack([cv_tr, np_tr]), np.column_stack([cv_te, np_te]), np)

        # IPW-weighted company-mean score delta (piecewise vs symmetric) with Option 3a S05=161 pool
        by_co_pw = {}
        by_co_sym = {}
        by_co_base = {}
        for i, r in enumerate(xm_te):
            eid = r["entity_id"]
            by_co_pw.setdefault(eid, []).append(float(s_pw["sc_joint"][i]))
            by_co_sym.setdefault(eid, []).append(float(s_sym["sc_joint"][i]))
            by_co_base.setdefault(eid, []).append(float(base["sb_joint"][i]))
        ipw_map = compute_realized_stratum_ipw_weights(
            sorted(by_co_pw),
            entity_master_rows,
            side="train_company",
            feasible_pool_overrides=feasible_pool_overrides,
        )
        dp = ipw_map["draw_prob_by_company"]
        ipw_pw = compute_ipw_company_mean_score(by_co_pw, dp)
        ipw_sym = compute_ipw_company_mean_score(by_co_sym, dp)
        ipw_base = compute_ipw_company_mean_score(by_co_base, dp)

        cross_market_out = {
            "status": "ok",
            "n_train": len(xm_tr),
            "n_test": len(xm_te),
            "n_train_companies": len(xm_tr_cos),
            "n_test_companies": len(xm_te_cos),
            "correlations_with_is_tw_train": {
                "r_is_tw_imputed": r_twimp_is_tw,
                "r_is_nonpositive_earnings": r_nonpos_is_tw,
                "r_neg_ey_excess_centered": r_neg_exc_is_tw,
            },
            "methods": {
                "is_tw_only": {k: s_tw[k] for k in ("joint_gain", "m_gain", "w_gain")},
                "naive_tw_only_flag_imp0": {k: s_naive[k] for k in ("joint_gain", "m_gain", "w_gain")},
                "symmetric_ey_pos_plus_nonpos": {k: s_sym[k] for k in ("joint_gain", "m_gain", "w_gain")},
                "piecewise_centered_softsign": {k: s_pw[k] for k in ("joint_gain", "m_gain", "w_gain")},
                "covariate_imputed_tw_neg": {k: s_cov[k] for k in ("joint_gain", "m_gain", "w_gain")},
            },
            "ipw_company_mean_option3a": {
                "n_companies": int(ipw_pw["n_companies"]),
                "n_eff_kish": float(ipw_pw["n_eff_kish"]),
                "piecewise_minus_baseline_ipw": float(ipw_pw["ipw_company_mean_score"] - ipw_base["ipw_company_mean_score"]),
                "symmetric_minus_baseline_ipw": float(ipw_sym["ipw_company_mean_score"] - ipw_base["ipw_company_mean_score"]),
                "piecewise_minus_symmetric_ipw": float(ipw_pw["ipw_company_mean_score"] - ipw_sym["ipw_company_mean_score"]),
                "piecewise_minus_symmetric_equal_co": float(ipw_pw["equal_company_mean_score"] - ipw_sym["equal_company_mean_score"]),
            },
        }

    # US-only incremental negative earnings depth test
    us_tr = [r for r in tr_all if r.get("jurisdiction_exchange") == "US" and _parse_float_opt(r.get("earnings_yield")) is not None]
    us_te = [r for r in te_all if r.get("jurisdiction_exchange") == "US" and _parse_float_opt(r.get("earnings_yield")) is not None]
    us_tr_cos = {r["entity_id"] for r in us_tr}
    us_te_cos = {r["entity_id"] for r in us_te}
    us_pos_tr = np.array([float(_parse_float_opt(r.get("earnings_yield"))) for r in us_tr if float(_parse_float_opt(r.get("earnings_yield"))) > 0.0], dtype=np.float64)
    us_neg_tr = np.array([float(_parse_float_opt(r.get("earnings_yield"))) for r in us_tr if float(_parse_float_opt(r.get("earnings_yield"))) <= 0.0], dtype=np.float64)
    us_only_out = {"status": "insufficient_rows", "n_train": len(us_tr), "n_test": len(us_te), "n_train_companies": len(us_tr_cos), "n_test_companies": len(us_te_cos)}
    if (
        len(us_tr) >= 20
        and len(us_te) >= 10
        and len(us_tr_cos) >= 3
        and len(us_te_cos) >= 2
        and not (us_tr_cos & us_te_cos)
        and len(us_pos_tr) >= 3
        and len(us_neg_tr) >= 2
    ):
        u_base = _fit_baseline_once(us_tr, us_te, np)
        up_med, up_sc = _robust_center_scale(us_pos_tr, np)
        un_med, un_sc = _robust_center_scale(us_neg_tr, np)
        un_mean_s = float(np.mean(((us_neg_tr - un_med) / un_sc) / (1.0 + np.abs((us_neg_tr - un_med) / un_sc))))
        u_all_tr = np.array([float(_parse_float_opt(r.get("earnings_yield"))) for r in us_tr], dtype=np.float64)
        u_all_te = np.array([float(_parse_float_opt(r.get("earnings_yield"))) for r in us_te], dtype=np.float64)
        u_rs = apply_hazard3_transform("robust_softsign", u_all_tr, u_all_te, us_tr, us_te, np, sp_stats)

        def _u_vecs(sub):
            is_np = np.zeros(len(sub), dtype=np.float64)
            ep = np.zeros(len(sub), dtype=np.float64)
            nd = np.zeros(len(sub), dtype=np.float64)
            for i, r in enumerate(sub):
                ey = float(_parse_float_opt(r.get("earnings_yield")))
                if ey > 0.0:
                    zp = (ey - up_med) / up_sc
                    ep[i] = 1.0 + (zp / (1.0 + abs(zp)))
                else:
                    is_np[i] = 1.0
                    zn = (ey - un_med) / un_sc
                    nd[i] = (zn / (1.0 + abs(zn))) - un_mean_s
            return is_np, ep, nd

        unp_tr, uep_tr, und_tr = _u_vecs(us_tr)
        unp_te, uep_te, und_te = _u_vecs(us_te)
        s_u_np = _score_candidate_vs_baseline(u_base, unp_tr.reshape(-1, 1), unp_te.reshape(-1, 1), np)
        s_u_sym = _score_candidate_vs_baseline(u_base, np.column_stack([uep_tr, unp_tr]), np.column_stack([uep_te, unp_te]), np)
        s_u_full = _score_candidate_vs_baseline(u_base, np.column_stack([uep_tr, unp_tr, und_tr]), np.column_stack([uep_te, unp_te, und_te]), np)
        s_u_soft = _score_candidate_vs_baseline(u_base, u_rs["X_tr"], u_rs["X_te"], np)
        us_only_out = {
            "status": "ok",
            "n_train": len(us_tr),
            "n_test": len(us_te),
            "n_train_companies": len(us_tr_cos),
            "n_test_companies": len(us_te_cos),
            "is_nonpos": {k: s_u_np[k] for k in ("joint_gain", "m_gain", "w_gain")},
            "ey_pos_plus_is_nonpos": {k: s_u_sym[k] for k in ("joint_gain", "m_gain", "w_gain")},
            "ey_pos_plus_is_nonpos_plus_neg_depth": {k: s_u_full[k] for k in ("joint_gain", "m_gain", "w_gain")},
            "full_robust_softsign": {k: s_u_soft[k] for k in ("joint_gain", "m_gain", "w_gain")},
        }

    return {
        "status": "ok",
        "cross_market": cross_market_out,
        "us_only_negative_depth": us_only_out,
        "covariate_imputation_fit": cov_info,
    }


def _evaluate_suite4_hazard4_view(rows_view, macro_eco_stats, np):
    """Suite 4: Hazard #4 exact collinearity (`home_short_rate`, `home_10y_yield`, `home_yield_curve`) with within-economy z-scoring for one view. Pure function."""
    cols3 = ("home_short_rate", "home_10y_yield", "home_yield_curve")
    tr_all, te_all, err_sp = _split_adhoc_folds(rows_view)
    if err_sp is not None:
        return err_sp

    def _valid_eco(r):
        eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "")
        st = macro_eco_stats.get(eco, {})
        if not all(_parse_float_opt(r.get(c)) is not None and c in st for c in cols3):
            return None
        return eco

    tr_sub = [r for r in tr_all if _valid_eco(r) is not None]
    te_sub = [r for r in te_all if _valid_eco(r) is not None]
    tr_cos = {r["entity_id"] for r in tr_sub}
    te_cos = {r["entity_id"] for r in te_sub}
    if len(tr_sub) < 20 or len(te_sub) < 10 or len(tr_cos) < 3 or len(te_cos) < 2 or (tr_cos & te_cos):
        return {"status": "insufficient_rows", "n_train": len(tr_sub), "n_test": len(te_sub), "n_train_companies": len(tr_cos), "n_test_companies": len(te_cos)}

    base = _fit_baseline_once(tr_sub, te_sub, np)

    def _mat(sub, sel_cols):
        rows_m = []
        for r in sub:
            eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "")
            rows_m.append([
                (float(_parse_float_opt(r.get(c))) - macro_eco_stats[eco][c]["mean"]) / macro_eco_stats[eco][c]["sd"]
                for c in sel_cols
            ])
        return np.array(rows_m, dtype=np.float64)

    X3_tr = _mat(tr_sub, cols3)
    X3_te = _mat(te_sub, cols3)
    X2_tr = X3_tr[:, 1:]
    X2_te = X3_te[:, 1:]

    def _std_cols(M_tr, M_te):
        mu = M_tr.mean(axis=0)
        sd = np.where(M_tr.std(axis=0) > 1e-12, M_tr.std(axis=0), 1.0)
        return (M_tr - mu) / sd, (M_te - mu) / sd

    Z2_tr, _ = _std_cols(X2_tr, X2_te)
    Z3_tr, _ = _std_cols(X3_tr, X3_te)
    cond2 = float(np.linalg.cond(Z2_tr))
    cond3 = float(np.linalg.cond(Z3_tr))

    s2 = _score_candidate_vs_baseline(base, X2_tr, X2_te, np)
    s3 = _score_candidate_vs_baseline(base, X3_tr, X3_te, np)
    return {
        "status": "ok",
        "n_train": len(tr_sub),
        "n_test": len(te_sub),
        "n_train_companies": len(tr_cos),
        "n_test_companies": len(te_cos),
        "cond_2col_within_z": cond2 if math.isfinite(cond2) else 1e12,
        "cond_3col_within_z": cond3 if math.isfinite(cond3) else 1e12,
        "drop_home_short_rate_2col_within_z": {k: s2[k] for k in ("joint_gain", "m_gain", "w_gain")},
        "all_3col_within_z": {k: s3[k] for k in ("joint_gain", "m_gain", "w_gain")},
    }


def run_stage5_hazard_mitigation_diagnostics(
    *,
    data_dir,
    pipeline_dir,
    score_quadrants_arg="authorized",
):
    """Runs all 5 Stage 5 hazard-mitigation and multi-quadrant availability suites strictly within ledger-authorized bounds. Pure given files on disk."""
    np, sp_stats, _sp_opt, _mlp = _require_scientific_stack()
    data_p = Path(data_dir).resolve()
    pipe_p = Path(pipeline_dir).resolve()
    locks_p = data_p / "processed" / "locks"
    aligned_p = data_p / "processed" / "aligned_base"

    ledger_auth = inspect_authorized_open_quadrants(locks_p / "opening_ledger.tsv")
    score_quadrants = parse_score_quadrants_arg(score_quadrants_arg, ledger_auth["authorized_open"])

    g3_path = pipe_p / "gate1_parameters_v3.json"
    g3_doc = json.loads(g3_path.read_text(encoding="utf-8"))
    s05_ov = g3_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_p / "entity_master_v1.tsv",
        tier1_path=aligned_p / "aligned_tier1_train.tsv",
        tier2_path=aligned_p / "aligned_tier2_train.tsv",
        score_quadrants=score_quadrants,
        authorized_open=ledger_auth["authorized_open"],
    )

    macro_cols_needed = tuple(dict.fromkeys(HAZARD1_MACRO_COLS + ("home_short_rate", "home_10y_yield", "home_yield_curve")))
    macro_stats_by_cutoff = {}
    scored_quadrants_out = {}

    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        if cut_m not in macro_stats_by_cutoff:
            macro_stats_by_cutoff[cut_m] = build_precutoff_macro_economy_stats(
                aligned_p / "macro_monthly_panel.tsv",
                cutoff_month=cut_m,
                columns=macro_cols_needed,
            )
        m_stats = macro_stats_by_cutoff[cut_m]

        s1_views = {}
        s2_views = {}
        s3_views = {}
        s4_views = {}
        view_counts = {}
        for vkey in VIEW_KEYS:
            vrows = loaded["stored_views"][q_id][vkey]
            view_counts[vkey] = {
                "rows": len(vrows),
                "companies": len({r["entity_id"] for r in vrows}),
            }
            s1_views[vkey] = _evaluate_suite1_hazard1_view(vrows, m_stats, np)
            s2_views[vkey] = _evaluate_suite2_hazard3_view(vrows, np, sp_stats)
            s3_views[vkey] = _evaluate_suite3_hazard2_view(vrows, loaded["entity_master_rows"], feasible_pool_overrides, np, sp_stats)
            s4_views[vkey] = _evaluate_suite4_hazard4_view(vrows, m_stats, np)

        scored_quadrants_out[q_id] = {
            "cutoff_month": cut_m,
            "view_row_counts": view_counts,
            "suite1_hazard1_macro_deconfounding": s1_views,
            "suite2_hazard3_outlier_transforms": s2_views,
            "suite3_hazard2_earnings_yield_mnar": s3_views,
            "suite4_hazard4_yield_curve_collinearity": s4_views,
        }

    macro_debt_eco_pre18 = {
        c: sorted(iso for iso, mp in macro_stats_by_cutoff.get("2018-12", build_precutoff_macro_economy_stats(aligned_p / "macro_monthly_panel.tsv", cutoff_month="2018-12", columns=HAZARD1_MACRO_COLS)).items() if c in mp)
        for c in ("imf_gov_debt_gdp", "imf_gov_revenue_gdp", "imf_gov_balance_gdp", "bis_credit_priv_gdp_adj_a", "imf_priv_debt_gdp")
    }

    report = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope_boundaries_enforced": {
            "authorized_open_quadrants": ledger_auth["authorized_open"],
            "closed_open_quadrants": ledger_auth["closed_open"],
            "sealed_locked_test_quadrants": ledger_auth["sealed_locked_test"],
            "scored_open_quadrants": score_quadrants,
            "locked_test_rows_read": loaded["guard_counts"]["locked_test_rows_read"],
            "post_2018_value_rows_stored": loaded["guard_counts"]["post_2018_value_rows_stored"],
            "d02_v2_preregistration_created": False,
            "stage5_evaluate_value_executed": False,
            "predictive_model_designed": False,
        },
        "precutoff_2018_macro_panel_debt_coverage": {
            c: {"n_economies": len(isos), "economies": isos}
            for c, isos in macro_debt_eco_pre18.items()
        },
        "scored_authorized_quadrants": scored_quadrants_out,
        "suite5_all_quadrant_value_free_matrix": loaded["suite5_matrix"],
    }
    assert_no_private_identifiers(report)
    payload_str = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(payload_str) or "C:\\Users\\" in payload_str:
        raise LockViolationError("Personal home path leaked into serialized diagnostics payload")
    return report


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Hazard Benchmark: authorized_scored={sb['scored_open_quadrants']}, "
        f"closed_open={sb['closed_open_quadrants']}, locked_test_rows_read={sb['locked_test_rows_read']}, "
        f"post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        for vkey in VIEW_KEYS:
            vc = q_doc["view_row_counts"][vkey]
            print(f"  [{q_id} {vkey}] rows={vc['rows']}, cos={vc['companies']}")


def main(argv=None):
    """CLI entrypoint running Stage 5 hazard-mitigation benchmarks and writing deterministic JSON output."""
    parser = argparse.ArgumentParser(description="Run Stage 5 hazard-mitigation benchmarks across authorized open views and all-quadrant availability.")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data override.")
    parser.add_argument("--pipeline-dir", default="", help="Optional Data pipeline directory override.")
    parser.add_argument("--output-json", "--output", dest="output_json", default="", help="Output JSON path (defaults to processed/diagnostics/stage5_hazard_mitigation_diagnostics.json).")
    parser.add_argument("--score-quadrants", default="authorized", help="Quadrants to score ('authorized' default, or comma-separated authorized quadrant IDs).")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    pipeline_dir = Path(args.pipeline_dir).resolve() if args.pipeline_dir else paths["pipeline_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_hazard_mitigation_diagnostics.json")

    report = run_stage5_hazard_mitigation_diagnostics(
        data_dir=data_dir,
        pipeline_dir=pipeline_dir,
        score_quadrants_arg=args.score_quadrants,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _print_compact_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

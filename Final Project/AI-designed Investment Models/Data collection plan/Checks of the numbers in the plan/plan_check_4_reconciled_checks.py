"""Centralized, reusable, pure-function verification script for the fourth version of the data collection plan (revised against the 2026-12-10 revision proposal, second audit, helper inventory, and independent sanity checks).

Written by the AI (Gemini 4 Neon in Antigravity) on 2026-12-10, following `.claude/rules/Coding Standards for Any Language.md` (pure functions, bounded memory via fixed chunk sizes and strict input caps) and the student's centralized-segment convention: every check segment can be run in isolation via `--segments`, existing output files are retained by default unless the non-default `--overwrite` flag is supplied, and all random calculations use explicit seeds and are labeled SIMULATED. Nothing from any data provider is read or cited; all random data is SIMULATED and all test tables are MADE UP.

Segments available (`--segments`, comma-separated, or `all`):
  calendar-splits             Exact training-side and test-side buy-month counts, back-to-back period counts, and exact per-view score counts (18 / 27 / 28) across cutoffs (`2018-12` and `2022-12`) and window end `2026-11` (and `2025-12` for comparison).
  multi-macro-leakage         SIMULATED comparison of a clean 1-signal set vs. a bloated 1-signal + 10-noise set under raw company-split, placebo-set subtraction, and time-block validation.
  selection-tool-edge-cases   MADE-UP paired-difference tables run directly through `Data Downloads/Delegation tools/rows_equal_to_best.py` (testing best spread 0 vs. 0.003, unfixed exact tie, dearer-first exact tie showing `at_the_edge`, 5-decimal near-tie hijack bug vs. 12-decimal fixed-point fix, and equal-cost deduplicated exact-tie winner).
  verdict-overlap             Exact analytic calculation of overlap onset (in SEs) and overlap probability between "gain shown" and "no gain worth collecting".
  unsampled-stratum-coverage  SIMULATED comparison of DerSimonian-Laird (1.645 and fixed 2.06) vs. trapezoid 1D Grid-Bayes posterior predictive 90% intervals for HalfNormal (0.01, 0.05, 0.20, and data-scaled Gate-2 5x rule) and true HalfCauchy (0.05) across tau values 0.001..0.200, plus a 40,000-draw precision check with Monte Carlo SEs at tau=0.030 and 0.200.
  power-and-correlation       Exact power on one consistent footing (80% power normal vs. noncentral t, sample sizes at d=0.30/0.20/0.10, plus exact t-power at 0.45), effective sample size under rho, BH multi-test counts (144, 800, 1440, 2880), and allocation-exponent SE check.
  placebo-two-step            Exact hypergeometric Type I error over ALL attainable p-values (plus 4 reference levels) for 2,200 total copies (2,201 attainable p-values, k in {0, 5, 10}) and 1,439 total copies (1,438 attainable p-values where gcd(201,1440)=3, k=5), confirming max excess == 0.0000000, plus exact binomial power.
  sampling-and-data-rules     Exact binomial test-share variation (G1-05), exact Decimal ROUND_HALF_UP check vs. IEEE-754 float floor and banker's rounding (G1-05), minimum stratum sizes for exact draw vs. 95%-reliable ID-hash draw (G1-07), Batch-1 request/day math with and without retry/cross-source reserve (G1-08), ADR market-cap formula (Section 10), planted post-cutoff split invariance (Section 10), and common-unit FX/deflator double-deflation check (G1-21).
  self-test                   Deterministic pure-function accuracy, tolerance, boundary, error-path, real-tool, and retain/overwrite behavior tests with programmatic check counting (writes only to an ephemeral temporary folder that is cleaned up).

Usage:
    ~/Downloads/python_venv/.venv-3.14/bin/python -I -B plan_check_4_reconciled_checks.py --segments all [--output "<path>"] [--overwrite] [--seed 20261210]
    ~/Downloads/python_venv/.venv-3.14/bin/python -I -B plan_check_4_reconciled_checks.py --segments calendar-splits,placebo-two-step
    ~/Downloads/python_venv/.venv-3.14/bin/python -I -B plan_check_4_reconciled_checks.py --segments self-test

Exit codes: 0 success (or existing output retained); 1 self-test failure; 2 invalid arguments or resource cap exceeded.
"""
import argparse
from decimal import Decimal, ROUND_HALF_UP
import importlib.util
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import stats

MAX_REPS = 200_000
MAX_PLACEBOS = 50_000
MAX_GRID_POINTS = 500
MAX_STRATA = 100
MAX_CHUNK_SIZE = 10_000
MAX_3D_TENSOR_ELEMS = 5_000_000
SIM_CHUNK_SIZE = 10_000
BAYES_CHUNK_SIZE = 2_000
LOG10E = 1.0 / math.log(10.0)
ALL_DATA_SEGMENTS = (
    "calendar-splits",
    "multi-macro-leakage",
    "selection-tool-edge-cases",
    "verdict-overlap",
    "unsampled-stratum-coverage",
    "power-and-correlation",
    "placebo-two-step",
    "sampling-and-data-rules",
)
ALL_SEGMENTS = ALL_DATA_SEGMENTS + ("self-test",)


class CheckLimitError(ValueError):
    """Raised when an input argument exceeds resource bounds or is malformed."""


def ym_to_month_index(ym_text):
    """Converts 'YYYY-MM' into an integer month index. Pure function."""
    parts = ym_text.strip().split("-")
    if len(parts) != 2:
        raise CheckLimitError(f"Expected YYYY-MM date, got {ym_text!r}")
    year, month = int(parts[0]), int(parts[1])
    if not 1 <= month <= 12:
        raise CheckLimitError(f"Month out of 1..12 range in {ym_text!r}")
    return year * 12 + (month - 1)


def compute_horizon_counts(first_ym, end_ym, horizons):
    """Computes exact total months, buy months with sell <= end_ym, and end-to-end non-overlapping holding periods for each horizon h (months). Pure function."""
    total_months = ym_to_month_index(end_ym) - ym_to_month_index(first_ym) + 1
    if total_months <= 0:
        raise CheckLimitError(f"end_ym {end_ym} precedes first_ym {first_ym}")
    results = {}
    for h in horizons:
        if h < 1:
            raise CheckLimitError(f"Horizon must be >= 1, got {h}")
        buy_months = max(0, total_months - h)
        back_to_back = (total_months - 1) // h if total_months > h else 0
        results[h] = {"buy_months": buy_months, "back_to_back": back_to_back}
    return {"first_ym": first_ym, "end_ym": end_ym, "total_months": total_months, "horizons": results}


def compute_view_score_counts(horizons=(1, 12, 36, 60)):
    """Computes exact number of available (cutoff, quadrant, pass_or_horizon) scores for a two-cutoff view (2018-12 and 2022-12, window ending 2026-11). Pure function."""
    post_2018 = compute_horizon_counts("2019-01", "2026-11", horizons)["horizons"]
    post_2022 = compute_horizon_counts("2023-01", "2026-11", horizons)["horizons"]
    pre_2022 = compute_horizon_counts("2000-01", "2022-12", horizons)["horizons"]
    per_quad_2018 = 1 + sum(1 for h in horizons if post_2018[h]["buy_months"] > 0)
    per_post_quad_2022 = 1 + sum(1 for h in horizons if post_2022[h]["buy_months"] > 0)
    q2_2022_opt1 = 1 + sum(1 for h in horizons if pre_2022[h]["buy_months"] > 0)
    q2_2022_opt2 = per_post_quad_2022  # Option 2 excludes h=60 across 2022-12
    return {
        "two_quadrants_both_options": 2 * per_quad_2018 + 2 * per_post_quad_2022,
        "three_quadrants_opt2_excl_h60": 3 * per_quad_2018 + 2 * per_post_quad_2022 + q2_2022_opt2,
        "three_quadrants_opt1_incl_q2_h60": 3 * per_quad_2018 + 2 * per_post_quad_2022 + q2_2022_opt1,
    }


def round_half_up_product(share_text, size):
    """Exact Decimal ROUND_HALF_UP for `Decimal(str(share_text)) * Decimal(size)`, eliminating both banker's rounding and binary IEEE-754 half-integer underflow (e.g., float 0.35 * 90 = 31.499999999999996). Pure function."""
    if size < 0:
        raise CheckLimitError(f"Expected non-negative size, got {size}")
    p_dec = Decimal(str(share_text))
    if p_dec < Decimal("0") or p_dec > Decimal("1"):
        raise CheckLimitError(f"Expected share in [0, 1], got {share_text!r}")
    return int((p_dec * Decimal(size)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def compute_verdict_overlap_exact(se, true_gain, smallest_worth, bh_tests=144, fdr=0.10):
    """Computes exact overlap onset (in SEs) and exact probability that a normal estimate triggers both 'gain shown' and 'no gain worth collecting'. Pure function."""
    if se <= 0 or bh_tests < 1 or not (0.0 < fdr < 1.0):
        raise CheckLimitError("Invalid parameters for verdict overlap check")
    z95 = float(stats.norm.ppf(0.95))
    z_bh1 = float(stats.norm.ppf(1.0 - fdr / bh_tests))
    onset_floor_ses = 2.0 * z95
    onset_bh1_ses = z_bh1 + z95
    hi = smallest_worth - z95 * se
    lo_floor = z95 * se
    lo_bh1 = z_bh1 * se
    p_both_floor = max(0.0, float(stats.norm.cdf((hi - true_gain) / se) - stats.norm.cdf((lo_floor - true_gain) / se)))
    p_both_bh1 = max(0.0, float(stats.norm.cdf((hi - true_gain) / se) - stats.norm.cdf((lo_bh1 - true_gain) / se)))
    return {
        "z95": z95,
        "z_bh1": z_bh1,
        "onset_floor_ses": onset_floor_ses,
        "onset_bh1_ses": onset_bh1_ses,
        "p_both_floor": p_both_floor,
        "p_both_bh1": p_both_bh1,
    }


def compute_effective_n_and_power(n_companies, rho, bh_tests=144, fdr=0.10, power_target=0.80):
    """Computes exact effective sample size under uniform cross-company correlation rho, 80%-power detectable gains (normal and exact one-sample t for single test, plus BH rank-1 normal), and exact t-test power at 0.45 spreads. Pure function."""
    if n_companies < 2 or not (0.0 <= rho < 1.0) or bh_tests < 1 or not (0.0 < fdr < 1.0) or not (0.5 < power_target < 1.0):
        raise CheckLimitError("Invalid parameters for power calculation")
    n_eff = n_companies / (1.0 + (n_companies - 1.0) * rho)
    z95 = float(stats.norm.ppf(0.95))
    z_bh1 = float(stats.norm.ppf(1.0 - fdr / bh_tests))
    z_pow = float(stats.norm.ppf(power_target))
    k_single = (z95 + z_pow) ** 2
    k_bh1 = (z_bh1 + z_pow) ** 2
    df = n_companies - 1
    t_crit = float(stats.t.ppf(0.95, df))
    t_power_045 = float(1.0 - stats.nct.cdf(t_crit, df, 0.45 * math.sqrt(n_companies)))
    norm_power_045 = float(1.0 - stats.norm.cdf(z95 - 0.45 * math.sqrt(n_companies)))
    # Bracket and bisect exact t-test detectable gain at power_target (for rho=0)
    lo_d, hi_d = 0.0, 5.0
    while float(1.0 - stats.nct.cdf(t_crit, df, hi_d * math.sqrt(n_companies))) < power_target and hi_d < 1_000.0:
        hi_d *= 2.0
    for _ in range(50):
        mid = 0.5 * (lo_d + hi_d)
        pw = float(1.0 - stats.nct.cdf(t_crit, df, mid * math.sqrt(n_companies)))
        if pw < power_target:
            lo_d = mid
        else:
            hi_d = mid
    return {
        "n_companies": n_companies,
        "rho": rho,
        "n_eff": n_eff,
        "k_single": k_single,
        "k_bh1": k_bh1,
        "ratio_bh1_to_single": k_bh1 / k_single,
        "detectable_single_normal": math.sqrt(k_single / n_eff),
        "detectable_single_t_iid": hi_d,
        "detectable_bh1_normal": math.sqrt(k_bh1 / n_eff),
        "t_power_at_045_iid": t_power_045,
        "norm_power_at_045_iid": norm_power_045,
    }


def compute_sample_sizes_normal_vs_t(effects=(0.30, 0.20, 0.10), alpha=0.05, power_target=0.80):
    """Computes smallest whole-company sample size achieving power_target under one-sided alpha test for normal approximation vs. exact one-sample t test. Pure function."""
    if not (0.0 < alpha < 0.5) or not (0.5 < power_target < 1.0):
        raise CheckLimitError("Invalid alpha or power_target")
    z_a = float(stats.norm.ppf(1.0 - alpha))
    z_p = float(stats.norm.ppf(power_target))
    out = []
    for d in effects:
        if d <= 0.0 or d > 10.0:
            raise CheckLimitError(f"Effect size out of bounds: {d}")
        n_norm = int(math.ceil(((z_a + z_p) / d) ** 2))
        if n_norm > 100_000:
            raise CheckLimitError(f"Required sample size {n_norm} exceeds search bound 100,000 for effect {d}")
        n_t = max(2, n_norm)
        found = False
        while n_t <= 100_000:
            t_crit = float(stats.t.ppf(1.0 - alpha, n_t - 1))
            if float(stats.nct.sf(t_crit, n_t - 1, d * math.sqrt(n_t))) >= power_target:
                found = True
                break
            n_t += 1
        if not found:
            raise CheckLimitError(f"Exact t sample size exceeded search bound 100,000 for effect {d}")
        out.append({"effect": d, "n_normal": n_norm, "n_exact_t": n_t})
    return out


def compute_bh_placebo_requirements(test_counts, copies=2200, fdr=0.10, n_companies=30):
    """For each gate test count m, computes BH rank-1 p-limit, minimum copies for rank-1 reachability, minimum simultaneous rank reachable with `copies`, and 80%-power normal detectable gain at n_companies. Pure function."""
    if copies < 1 or copies > MAX_PLACEBOS or not (0.0 < fdr < 1.0) or n_companies < 2:
        raise CheckLimitError("Invalid parameters for BH placebo requirements")
    z_pow = float(stats.norm.ppf(0.80))
    min_p = 1.0 / (copies + 1.0)
    out = []
    for m in test_counts:
        if m < 1:
            raise CheckLimitError(f"test count must be >= 1, got {m}")
        p_rank1 = fdr / m
        copies_needed = math.ceil(1.0 / p_rank1) - 1
        min_rank_with_copies = math.ceil(min_p * m / fdr)
        z_bh1 = float(stats.norm.ppf(1.0 - p_rank1))
        d80 = (z_bh1 + z_pow) / math.sqrt(n_companies)
        out.append({
            "m": m,
            "p_rank1": p_rank1,
            "copies_needed_rank1": copies_needed,
            "min_rank_with_copies": min_rank_with_copies,
            "detectable_gain_n30_normal": d80,
        })
    return out


def compute_exact_two_step_placebo_all_attainable(n1, n2, k_max, p_trues, bh_cutoffs):
    """Exact hypergeometric Type I error over ALL attainable p-values (plus reference levels) and exact binomial power for the two-step placebo rule. Pure function."""
    if n1 < 1 or n2 < 0 or not (0 <= k_max <= n1) or (n1 + n2) > MAX_PLACEBOS:
        raise CheckLimitError("Placebo counts out of allowed bounds")
    n_tot = n1 + n2
    xs = np.arange(n_tot + 1)
    p_extend_given_x = stats.hypergeom.cdf(k_max, n_tot, xs, n1)
    # Exact attainable p-values: stage-2 X_total = X1 + X2 lies in 0..(k_max + n2); stage-1 stop X1 lies in (k_max+1)..n1
    attainable_ext = np.arange(1, k_max + n2 + 2) / float(n_tot + 1)
    attainable_stop = np.arange(k_max + 2, n1 + 2) / float(n1 + 1)
    attainable_only = np.unique(np.concatenate([attainable_ext, attainable_stop]))
    ref_levels = np.array([0.000694, 0.005, 0.05, 0.10])
    all_levels = np.unique(np.concatenate([attainable_only, ref_levels]))
    max_excess = -1.0
    level_probs = {}
    for a in all_levels:
        x_lim_ext = int(math.floor(a * (n_tot + 1) - 1.0 + 1e-12))
        prob_ext = float(p_extend_given_x[: max(0, x_lim_ext + 1)].sum() / (n_tot + 1)) if x_lim_ext >= 0 else 0.0
        x1_lim_stop = int(math.floor(a * (n1 + 1) - 1.0 + 1e-12))
        prob_stop = float((min(n1, x1_lim_stop) - k_max) / (n1 + 1)) if x1_lim_stop > k_max else 0.0
        p_rej = prob_ext + prob_stop
        excess = p_rej - float(a)
        if excess > max_excess:
            max_excess = excess
        for key in (0.000694, 0.005, 0.05, 0.10):
            if abs(float(a) - key) < 1e-9:
                level_probs[key] = p_rej
    power = {}
    for pt in p_trues:
        p_x1 = stats.binom.pmf(np.arange(k_max + 1), n1, pt)
        for name, cut in bh_cutoffs:
            x_lim_ext = int(math.floor(cut * (n_tot + 1) - 1.0 + 1e-12))
            x1_lim_stop = int(math.floor(cut * (n1 + 1) - 1.0 + 1e-12))
            p_ext_rej = 0.0
            for x1 in range(min(k_max, x_lim_ext) + 1):
                p_ext_rej += float(p_x1[x1] * stats.binom.cdf(x_lim_ext - x1, n2, pt))
            p_stp = float(stats.binom.cdf(x1_lim_stop, n1, pt) - stats.binom.cdf(k_max, n1, pt)) if x1_lim_stop > k_max else 0.0
            p_full = float(stats.binom.cdf(x_lim_ext, n_tot, pt)) if x_lim_ext >= 0 else 0.0
            power[(pt, name)] = {"two_step": p_ext_rej + p_stp, "uniform_full": p_full}
    return {
        "n1": n1,
        "n2": n2,
        "k_max": k_max,
        "num_attainable": int(len(attainable_only)),
        "num_total_checked": int(len(all_levels)),
        "max_type1_excess": max_excess,
        "level_probs": level_probs,
        "power": power,
    }


def simulate_dl_unsampled_coverage(s_vec, tau_true, multipliers, reps, seed, chunk_size=SIM_CHUNK_SIZE):
    """SIMULATED coverage of DerSimonian-Laird prediction intervals for an unsampled stratum under specified multipliers. Pure function with bounded memory."""
    if reps < 1 or reps > MAX_REPS or chunk_size < 1 or chunk_size > MAX_CHUNK_SIZE:
        raise CheckLimitError(f"reps or chunk_size out of allowed bounds")
    s_arr = np.asarray(s_vec, dtype=float)
    H = len(s_arr)
    if H < 3 or H > MAX_STRATA or np.any(s_arr <= 0):
        raise CheckLimitError(f"Need 3..{MAX_STRATA} strata with positive SEs")
    if chunk_size * H > MAX_3D_TENSOR_ELEMS:
        raise CheckLimitError(f"2D tensor size {chunk_size * H} exceeds MAX_3D_TENSOR_ELEMS ({MAX_3D_TENSOR_ELEMS})")
    rng = np.random.default_rng(seed)
    w0 = 1.0 / (s_arr ** 2)
    sum_w0 = float(w0.sum())
    c_const = sum_w0 - float((w0 ** 2).sum()) / sum_w0
    covered = {m: 0 for m in multipliers}
    zero_tau = 0
    done = 0
    while done < reps:
        batch = min(chunk_size, reps - done)
        true_h = rng.normal(0.02, tau_true, (batch, H))
        y = true_h + rng.normal(0.0, 1.0, (batch, H)) * s_arr[None, :]
        new_s = rng.normal(0.02, tau_true, batch)
        m0 = (y * w0[None, :]).sum(axis=1) / sum_w0
        q_stat = (w0[None, :] * ((y - m0[:, None]) ** 2)).sum(axis=1)
        tau2_hat = np.maximum(0.0, (q_stat - (H - 1.0)) / c_const)
        w = 1.0 / (tau2_hat[:, None] + (s_arr ** 2)[None, :])
        sum_w = w.sum(axis=1)
        m_hat = (y * w).sum(axis=1) / sum_w
        pred_sd = np.sqrt(tau2_hat + 1.0 / sum_w)
        abs_err = np.abs(new_s - m_hat)
        for mult in multipliers:
            covered[mult] += int((abs_err <= mult * pred_sd).sum())
        zero_tau += int((tau2_hat == 0.0).sum())
        done += batch
    return {"coverage": {m: covered[m] / reps for m in multipliers}, "zero_tau_share": zero_tau / reps}


def simulate_grid_bayes_unsampled_coverage(s_vec, tau_true, tau_prior_scale, grid_points, reps, seed, chunk_size=BAYES_CHUNK_SIZE, prior="halfnorm", grid_max=None):
    """SIMULATED coverage of a deterministic trapezoid 1D Grid-Bayes posterior predictive 90% interval (flat prior on m; HalfNormal or HalfCauchy prior on tau >= 0). Pure function with bounded memory."""
    if reps < 1 or reps > MAX_REPS or grid_points < 10 or grid_points > MAX_GRID_POINTS or tau_prior_scale <= 0 or chunk_size < 1 or chunk_size > MAX_CHUNK_SIZE:
        raise CheckLimitError("Invalid reps, grid_points, chunk_size, or tau_prior_scale")
    if prior not in ("halfnorm", "halfcauchy"):
        raise CheckLimitError(f"Unsupported prior: {prior!r}")
    s_arr = np.asarray(s_vec, dtype=float)
    H = len(s_arr)
    if H < 3 or H > MAX_STRATA or np.any(s_arr <= 0):
        raise CheckLimitError(f"Need 3..{MAX_STRATA} strata with positive SEs")
    if chunk_size * grid_points > MAX_3D_TENSOR_ELEMS:
        raise CheckLimitError(f"2D grid tensor size {chunk_size * grid_points} exceeds MAX_3D_TENSOR_ELEMS ({MAX_3D_TENSOR_ELEMS})")
    rng = np.random.default_rng(seed)
    upper = float(grid_max) if grid_max is not None else (5.0 * tau_prior_scale if prior == "halfnorm" else max(1.0, 20.0 * tau_prior_scale))
    tau_grid = np.linspace(0.0, upper, grid_points)
    trap_w = np.ones(grid_points, dtype=float)
    trap_w[0] = 0.5
    trap_w[-1] = 0.5
    if prior == "halfnorm":
        log_prior_tau = stats.halfnorm.logpdf(tau_grid, scale=tau_prior_scale) + np.log(trap_w)
    else:
        log_prior_tau = stats.halfcauchy.logpdf(tau_grid, scale=tau_prior_scale) + np.log(trap_w)
    s2 = s_arr ** 2
    var_gh = (tau_grid[:, None] ** 2) + s2[None, :]
    w_gh = 1.0 / var_gh
    sum_w = w_gh.sum(axis=1)
    pred_sd = np.sqrt((tau_grid ** 2) + 1.0 / sum_w)
    log_det_term = -0.5 * (np.log(var_gh).sum(axis=1) + np.log(sum_w))
    covered = 0
    done = 0
    while done < reps:
        batch = min(chunk_size, reps - done)
        true_h = rng.normal(0.02, tau_true, (batch, H))
        y = true_h + rng.normal(0.0, 1.0, (batch, H)) * s_arr[None, :]
        new_s = rng.normal(0.02, tau_true, batch)
        m_hat = (y @ w_gh.T) / sum_w[None, :]
        rss = ((y ** 2) @ w_gh.T) - sum_w[None, :] * (m_hat ** 2)
        log_post = log_prior_tau[None, :] + log_det_term[None, :] - 0.5 * rss
        log_post -= log_post.max(axis=1, keepdims=True)
        post_w = np.exp(log_post)
        post_w /= post_w.sum(axis=1, keepdims=True)
        z = (new_s[:, None] - m_hat) / pred_sd[None, :]
        cdf_val = (post_w * stats.norm.cdf(z)).sum(axis=1)
        covered += int(((cdf_val >= 0.05) & (cdf_val <= 0.95)).sum())
        done += batch
    return {"coverage_90": covered / reps}


def simulate_adaptive_grid_bayes_coverage(s_vec, tau_true, scale_mult, grid_points, reps, seed, chunk_size=1_000):
    """SIMULATED coverage of a data-scaled trapezoid 1D Grid-Bayes 90% interval (HalfNormal prior with scale = scale_mult * max(median(s_vec), tau_hat_DL) computed per draw from the observed strata). Pure function with bounded memory."""
    if reps < 1 or reps > MAX_REPS or grid_points < 10 or grid_points > MAX_GRID_POINTS or scale_mult <= 0 or chunk_size < 1 or chunk_size > MAX_CHUNK_SIZE:
        raise CheckLimitError("Invalid parameters for adaptive Grid-Bayes simulation")
    s_arr = np.asarray(s_vec, dtype=float)
    H = len(s_arr)
    if H < 3 or H > MAX_STRATA or np.any(s_arr <= 0):
        raise CheckLimitError(f"Need 3..{MAX_STRATA} strata with positive SEs")
    if chunk_size * grid_points * H > MAX_3D_TENSOR_ELEMS:
        raise CheckLimitError(f"3D tensor size {chunk_size * grid_points * H} exceeds MAX_3D_TENSOR_ELEMS ({MAX_3D_TENSOR_ELEMS})")
    s2 = s_arr ** 2
    s_med = float(np.median(s_arr))
    w0 = 1.0 / s2
    sum_w0 = float(w0.sum())
    c_const = sum_w0 - float((w0 ** 2).sum()) / sum_w0
    u_grid = np.linspace(0.0, 5.0, grid_points)
    trap_w = np.ones(grid_points, dtype=float)
    trap_w[0] = 0.5
    trap_w[-1] = 0.5
    log_prior_u = stats.halfnorm.logpdf(u_grid, scale=1.0) + np.log(trap_w)
    rng = np.random.default_rng(seed)
    covered = 0
    done = 0
    while done < reps:
        batch = min(chunk_size, reps - done)
        true_h = rng.normal(0.02, tau_true, (batch, H))
        y = true_h + rng.normal(0.0, 1.0, (batch, H)) * s_arr[None, :]
        new_s = rng.normal(0.02, tau_true, batch)
        m0 = (y * w0[None, :]).sum(axis=1) / sum_w0
        q_stat = (w0[None, :] * ((y - m0[:, None]) ** 2)).sum(axis=1)
        tau_hat_dl = np.sqrt(np.maximum(0.0, (q_stat - (H - 1.0)) / c_const))
        scales = scale_mult * np.maximum(s_med, tau_hat_dl)
        # Shape (batch, G, H) bounded by chunk_size=1000, G=80, H=12 (~7.7 MB float64)
        tau_bg = scales[:, None] * u_grid[None, :]
        var_bgh = (tau_bg[:, :, None] ** 2) + s2[None, None, :]
        w_bgh = 1.0 / var_bgh
        sum_w_bg = w_bgh.sum(axis=2)
        m_hat_bg = (w_bgh * y[:, None, :]).sum(axis=2) / sum_w_bg
        rss_bg = (w_bgh * ((y[:, None, :] - m_hat_bg[:, :, None]) ** 2)).sum(axis=2)
        log_det_bg = -0.5 * (np.log(var_bgh).sum(axis=2) + np.log(sum_w_bg))
        log_post = log_prior_u[None, :] + log_det_bg - 0.5 * rss_bg
        log_post -= log_post.max(axis=1, keepdims=True)
        post_w = np.exp(log_post)
        post_w /= post_w.sum(axis=1, keepdims=True)
        pred_sd_bg = np.sqrt((tau_bg ** 2) + 1.0 / sum_w_bg)
        z_bg = (new_s[:, None] - m_hat_bg) / pred_sd_bg
        cdf_val = (post_w * stats.norm.cdf(z_bg)).sum(axis=1)
        covered += int(((cdf_val >= 0.05) & (cdf_val <= 0.95)).sum())
        done += batch
    return {"coverage_90": covered / reps}


def simulate_multi_macro_set_selection(reps, seed, months=192, n_train=100, n_held=100, n_noise=10, placebo_draws=20):
    """SIMULATED comparison of a clean 1-signal set vs. a bloated (1-signal + n_noise AR(1) series) set under raw company-split, placebo-set subtraction, and time-block validation. Bounded memory (one dataset at a time). Pure function."""
    if (
        reps < 1 or reps > 2_000
        or months < 4 or months > 1_200 or (months % 2) != 0
        or n_train < 2 or n_train > 2_000
        or n_held < 2 or n_held > 2_000
        or n_noise < 1 or n_noise > 100
        or placebo_draws < 1 or placebo_draws > 500
    ):
        raise CheckLimitError("Parameters for multi-macro set selection out of allowed bounds")
    rng = np.random.default_rng(seed)

    def ar1(count, length, rho=0.95):
        out = np.empty((count, length))
        out[:, 0] = rng.standard_normal(count)
        shocks = rng.standard_normal((count, length)) * math.sqrt(1.0 - rho * rho)
        for step in range(1, length):
            out[:, step] = rho * out[:, step - 1] + shocks[:, step]
        return out

    def score_normal(vals, mu, var):
        return -0.5 * np.log10(2.0 * math.pi * var) - ((vals - mu) ** 2) / (2.0 * var) * LOG10E

    raw_wins = 0
    adj_wins = 0
    tb_wins = 0
    half_m = months // 2
    for _ in range(reps):
        common = ar1(1, months)[0]
        tr = common[None, :] + 2.0 * rng.standard_normal((n_train, months))
        he = common[None, :] + 2.0 * rng.standard_normal((n_held, months))
        sig = common + 0.5 * rng.standard_normal(months)
        noise = ar1(n_noise, months).T
        tr_month_mean = tr.mean(axis=0)
        base_co = float(score_normal(he, float(tr.mean()), float(tr.var())).mean())

        def eval_co(X):
            xc = np.column_stack([np.ones(months), X])
            beta, *_ = np.linalg.lstsq(xc, tr_month_mean, rcond=None)
            pred = xc @ beta
            var = float(((tr - pred[None, :]) ** 2).mean())
            return float(score_normal(he, pred[None, :], var).mean()) - base_co

        ev = np.vstack([tr, he])
        first, second = ev[:, :half_m], ev[:, half_m:]
        first_month_mean = first.mean(axis=0)

        def eval_tb(X):
            xc = np.column_stack([np.ones(months), X])
            beta, *_ = np.linalg.lstsq(xc[:half_m], first_month_mean, rcond=None)
            p1, p2 = xc[:half_m] @ beta, xc[half_m:] @ beta
            var = float(((first - p1[None, :]) ** 2).mean())
            return float(score_normal(second, p2[None, :], var).mean())

        s_clean = eval_co(sig[:, None])
        s_bloat = eval_co(np.column_stack([sig, noise]))
        p_clean = float(np.median([eval_co(ar1(1, months).T) for _ in range(placebo_draws)]))
        p_bloat = float(np.median([eval_co(ar1(1 + n_noise, months).T) for _ in range(placebo_draws)]))
        if s_bloat > s_clean:
            raw_wins += 1
        if (s_bloat - p_bloat) > (s_clean - p_clean):
            adj_wins += 1
        if eval_tb(np.column_stack([sig, noise])) > eval_tb(sig[:, None]):
            tb_wins += 1
    return {
        "reps": reps,
        "raw_company_split_bloated_win_share": raw_wins / reps,
        "placebo_subtracted_bloated_win_share": adj_wins / reps,
        "time_block_bloated_win_share": tb_wins / reps,
    }


def load_rows_equal_to_best_module():
    """Loads the repository's actual `rows_equal_to_best.py` module from relative path so selection checks call the real tool rather than a re-implementation."""
    tool_path = Path(__file__).resolve().parents[2] / "Data Downloads" / "Delegation tools" / "rows_equal_to_best.py"
    if not tool_path.is_file():
        raise CheckLimitError(f"rows_equal_to_best.py not found at {tool_path}")
    spec = importlib.util.spec_from_file_location("rows_equal_to_best", str(tool_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def evaluate_selection_tool_cases_real():
    """Runs MADE-UP paired-difference tables directly through the repository's real `rows_equal_to_best.py` (`comparisons_of_method_rows` + `result_of_entries` + `blocks_of_methods`)."""
    rtb = load_rows_equal_to_best_module()
    tables = {
        "best_spread_zero": [
            {"comparison": "g2", "method": "Set_A_best", "score": "0.00000", "spread_of_score": "0.00000", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_C_close", "score": "-0.00120", "spread_of_score": "0.00200", "cost_per_task": "60"},
            {"comparison": "g2", "method": "Set_B_worse", "score": "-0.00200", "spread_of_score": "0.00200", "cost_per_task": "50"},
        ],
        "best_spread_003": [
            {"comparison": "g2", "method": "Set_A_best", "score": "0.00000", "spread_of_score": "0.00300", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_C_close", "score": "-0.00120", "spread_of_score": "0.00200", "cost_per_task": "60"},
            {"comparison": "g2", "method": "Set_B_worse", "score": "-0.00200", "spread_of_score": "0.00200", "cost_per_task": "50"},
        ],
        "exact_tie_unfixed": [
            {"comparison": "g2", "method": "Set_A_best", "score": "0.00000", "spread_of_score": "0.00000", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_T_tied", "score": "0.00000", "spread_of_score": "0.00200", "cost_per_task": "90"},
            {"comparison": "g2", "method": "Set_D_far", "score": "-0.00180", "spread_of_score": "0.00200", "cost_per_task": "40"},
        ],
        "exact_tie_fixed": [
            {"comparison": "g2", "method": "Set_A_best", "score": "0.00000", "spread_of_score": "0.00000", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_T_tied", "score": "0.00000", "spread_of_score": "0.00000", "cost_per_task": "90"},
            {"comparison": "g2", "method": "Set_D_far", "score": "-0.00180", "spread_of_score": "0.00200", "cost_per_task": "40"},
        ],
        "exact_tie_cheapest_first": [
            {"comparison": "g2", "method": "Set_T_tied", "score": "0.000000000000", "spread_of_score": "0.000000000000", "cost_per_task": "90"},
            {"comparison": "g2", "method": "Set_A_best", "score": "0.000000000000", "spread_of_score": "0.000000000000", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_D_far", "score": "-0.001800000000", "spread_of_score": "0.002000000000", "cost_per_task": "40"},
        ],
        "near_tie_5dec_bug": [
            {"comparison": "g2", "method": "Set_A_best", "score": "0.00000", "spread_of_score": "0.00000", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_B_near", "score": "-0.00000", "spread_of_score": "0.00200", "cost_per_task": "90"},
            {"comparison": "g2", "method": "Set_D_far", "score": "-0.00180", "spread_of_score": "0.00200", "cost_per_task": "40"},
        ],
        "near_tie_12dec_fixed": [
            {"comparison": "g2", "method": "Set_A_best", "score": "0.000000000000", "spread_of_score": "0.000000000000", "cost_per_task": "100"},
            {"comparison": "g2", "method": "Set_B_near", "score": "-0.000000100000", "spread_of_score": "0.002000000000", "cost_per_task": "90"},
            {"comparison": "g2", "method": "Set_D_far", "score": "-0.001800000000", "spread_of_score": "0.002000000000", "cost_per_task": "40"},
        ],
        "equal_cost_tie_dedup": [
            {"comparison": "g2", "method": "Set_Z_2fam", "score": "0.000000000000", "spread_of_score": "0.000000000000", "cost_per_task": "90"},
            {"comparison": "g2", "method": "Set_D_far", "score": "-0.001800000000", "spread_of_score": "0.002000000000", "cost_per_task": "40"},
        ],
    }
    out = {}
    for key, rows in tables.items():
        _cmp, entries = rtb.comparisons_of_method_rows(rows, "tasks")[0]
        res = rtb.result_of_entries(entries, 0.5, "difference")
        printed = rtb.blocks_of_methods(rows, 0.5, "tasks", "difference")
        firm_line = next((line for line in printed if line.startswith("cheapest_equal_row_not_at_the_edge\t")), "")
        edge_line = next((line for line in printed if line.startswith("at_the_edge\t")), "")
        out[key] = {
            "best": res["best"]["row"][0],
            "cheapest": res["cheapest"]["row"][0],
            "cheapest_not_at_the_edge": None if res["cheapest_not_at_the_edge"] is None else res["cheapest_not_at_the_edge"]["row"][0],
            "judged": [(e["row"][0], e["score"], e["spread_above"], e["allowed_distance"], e["equal"]) for e in res["judged"]],
            "printed_cheapest_line": next(line for line in printed if line.startswith("cheapest_equal_row\t")),
            "printed_edge_line": edge_line,
            "printed_firm_line": firm_line,
        }
    return out


def compute_allocation_se_example(spreads, total_n=500):
    """Compares stratum SE = S_h / sqrt(n_h) under alpha=0 (n_h proportional to S_h) vs. equal-precision allocation (n_h proportional to S_h^2), equal costs. Pure function."""
    s = np.asarray(spreads, dtype=float)
    if len(s) < 2 or len(s) > MAX_STRATA or np.any(s <= 0) or total_n <= 0:
        raise CheckLimitError("Invalid spreads or total_n for allocation check")
    n_prop_s = total_n * s / s.sum()
    n_prop_s2 = total_n * (s ** 2) / (s ** 2).sum()
    return {
        "n_prop_s": n_prop_s.tolist(),
        "se_prop_s": (s / np.sqrt(n_prop_s)).tolist(),
        "n_prop_s2": n_prop_s2.tolist(),
        "se_prop_s2": (s / np.sqrt(n_prop_s2)).tolist(),
    }


def compute_sampling_and_data_checks():
    """Exact checks for hashed vs. stratified draw spread (G1-05), Decimal ROUND_HALF_UP vs. float floor (G1-05), minimum stratum size (G1-07), Batch-1 request days with and without 20-unit reserve (G1-08), ADR market cap formula (Section 10), post-cutoff split invariance (Section 10), and FX/deflator double-deflation check (G1-21). Pure function."""
    # G1-05: Binomial(60, 0.20)
    hash_draw = {
        "n_stratum": 60,
        "test_share": 0.20,
        "expected": 12.0,
        "p05": int(stats.binom.ppf(0.05, 60, 0.20)),
        "p95": int(stats.binom.ppf(0.95, 60, 0.20)),
        "prob_le_6": float(stats.binom.cdf(6, 60, 0.20)),
    }
    # G1-07: minimum stratum size for >=30 on smaller side (exact draw vs. Binomial ID-hash draw)
    min_stratum = {}
    min_stratum_hash = {}
    for p_str in ("0.10", "0.20", "0.25", "0.30", "0.50"):
        p = float(p_str)
        n_exact = math.ceil(30.0 / min(p, 1.0 - p))
        min_stratum[p] = n_exact
        p_both_at_exact = float(stats.binom.cdf(n_exact - 30, n_exact, p) - stats.binom.cdf(29, n_exact, p))
        p_test_lt_30_at_exact = float(stats.binom.cdf(29, n_exact, p))
        n_hash_95 = n_exact
        while n_hash_95 < 10_000:
            if float(stats.binom.cdf(n_hash_95 - 30, n_hash_95, p) - stats.binom.cdf(29, n_hash_95, p)) >= 0.95:
                break
            n_hash_95 += 1
        min_stratum_hash[p] = {
            "n_exact": n_exact,
            "exact_draw_test_count": round_half_up_product(p_str, n_exact),
            "hash_prob_test_lt_30_at_exact": p_test_lt_30_at_exact,
            "hash_prob_both_ge_30_at_exact": p_both_at_exact,
            "hash_min_for_95pct_both_ge_30": n_hash_95,
        }
    rounding_check = {
        "dec_half_up_035_x_90": round_half_up_product("0.35", 90),
        "buggy_float_floor_035_x_90": int(math.floor(0.35 * 90 + 0.5)),
        "dec_half_up_029_x_50": round_half_up_product("0.29", 50),
        "buggy_float_floor_029_x_50": int(math.floor(0.29 * 50 + 0.5)),
        "dec_half_up_050_x_5": round_half_up_product("0.50", 5),
        "py_bankers_2_5": round(2.5),
    }
    # G1-08: Batch 1 requests and days at 25 req/day (at 1 symbol/company: 730 base companies, 730 + 20 retry requests under Opt 1, 750 companies under Opt 2)
    batch1 = {}
    for companies in (730, 750):
        for req_per_sym in (1, 2, 3):
            total_req = companies * req_per_sym
            batch1[(companies, req_per_sym)] = {"requests": total_req, "days_at_25": math.ceil(total_req / 25.0), "companies_in_30d": (30 * 25) // req_per_sym}
    batch1_plus_retry = {}
    for req_per_sym in (1, 2, 3):
        total_req = 730 * req_per_sym + 20
        batch1_plus_retry[req_per_sym] = {"requests": total_req, "days_at_25": math.ceil(total_req / 25.0), "companies_in_30d": (30 * 25 - 20) // req_per_sym}
    # Section 10: ADR market cap: 1 ADR = r ordinary shares -> ordinary_price = adr_price / r
    adr_price, r_shares_per_adr, total_ordinary_shares = 50.0, 10.0, 1_000_000_000.0
    ordinary_price = adr_price / r_shares_per_adr
    correct_mcap = ordinary_price * total_ordinary_shares
    wrong_mcap = (adr_price * r_shares_per_adr) * total_ordinary_shares
    # Section 10: Planted 2-for-1 split AFTER T_cut
    raw_close_t, raw_close_t1, shares_t = 100.0, 110.0, 1_000_000.0
    split_after_cut = 2.0
    mcap_unadj_before = raw_close_t * shares_t
    mcap_unadj_after = raw_close_t * shares_t
    ratio_adj_before = math.log(raw_close_t1 / raw_close_t)
    ratio_adj_after = math.log((raw_close_t1 / split_after_cut) / (raw_close_t / split_after_cut))
    mcap_buggy_adj_after = (raw_close_t / split_after_cut) * shares_t
    # G1-21: Double-deflation check (10x local inflation + 10x FX depreciation, 1x USD inflation -> true constant real USD = 100.0)
    local_nominal_y1, period_fx_y1, base_fx_y0 = 1000.0, 10.0, 1.0
    home_cpi_ratio, common_cpi_ratio = 10.0, 1.0
    fx_chain = {
        "opt1_fx_then_common_deflator": (local_nominal_y1 / period_fx_y1) / common_cpi_ratio,
        "opt2a_home_deflator_then_base_fx": (local_nominal_y1 / home_cpi_ratio) / base_fx_y0,
        "buggy_fx_then_home_deflator": (local_nominal_y1 / period_fx_y1) / home_cpi_ratio,
    }
    return {
        "hash_draw": hash_draw,
        "min_stratum": min_stratum,
        "min_stratum_hash": min_stratum_hash,
        "rounding_check": rounding_check,
        "batch1": batch1,
        "batch1_plus_retry": batch1_plus_retry,
        "adr": {"ordinary_price": ordinary_price, "correct_mcap": correct_mcap, "wrong_mcap": wrong_mcap, "error_factor": wrong_mcap / correct_mcap},
        "split_guard": {
            "mcap_unadj_diff": abs(mcap_unadj_after - mcap_unadj_before),
            "target_log_ratio_diff": abs(ratio_adj_after - ratio_adj_before),
            "buggy_adj_mcap_ratio": mcap_buggy_adj_after / mcap_unadj_before,
        },
        "fx_chain": fx_chain,
    }


def write_output_with_policy(path, content, overwrite):
    """Writes `content` to `path` if absent or if `overwrite` is True; retains existing file otherwise. Returns 'written', 'retained', or 'overwritten'."""
    target = Path(path)
    if target.exists() and not overwrite:
        return "retained"
    existed = target.exists()
    target.write_text(content, encoding="utf-8")
    return "overwritten" if existed else "written"


def run_segment(name, seed, reps_coverage=50_000, reps_bayes=10_000, reps_macro=200):
    """Runs one named verification segment and returns its formatted output lines."""
    lines = []
    if name == "calendar-splits":
        lines.append("=== Segment: calendar-splits (EXACT calendar arithmetic, window ends 2026-11 = 971 mo from 1946-01) ===")
        cases = (
            ("Test: Bonus 2019-01 cutoff (train <= 2018-12), through 2026-11", "2019-01", "2026-11"),
            ("Test: Bonus 2019-01 cutoff (train <= 2018-12), through 2025-12", "2019-01", "2025-12"),
            ("Test: 2023-01 cutoff       (train <= 2022-12), through 2026-11", "2023-01", "2026-11"),
            ("Test: 2023-01 cutoff       (train <= 2022-12), through 2025-12", "2023-01", "2025-12"),
            ("Train (assumed 2000-01 prices): <= 2018-12", "2000-01", "2018-12"),
            ("Train (assumed 2000-01 prices): <= 2022-12", "2000-01", "2022-12"),
            ("Train (assumed 2009-01 facts):  <= 2018-12", "2009-01", "2018-12"),
            ("Train (assumed 2009-01 facts):  <= 2022-12", "2009-01", "2022-12"),
        )
        for label, first_ym, end_ym in cases:
            res = compute_horizon_counts(first_ym, end_ym, (1, 12, 36, 60))
            parts = " | ".join(f"h={h}: {d['buy_months']} buys ({d['back_to_back']} b2b)" for h, d in res["horizons"].items())
            lines.append(f"  {label:64s} ({res['total_months']:3d} mo) -> {parts}")
        vsc = compute_view_score_counts((1, 12, 36, 60))
        lines.append(
            f"  Exact per-view score counts (2 cutoffs, Tier 1 + h in {{1,12,36,60}}): "
            f"2 quadrants (Q3,Q4)={vsc['two_quadrants_both_options']}; "
            f"3 quadrants (Q2,Q3,Q4) Opt 2 (h=60 excl for 2022-12)={vsc['three_quadrants_opt2_excl_h60']}; "
            f"3 quadrants Opt 1 (h=60 kept in Q2(2022-12), 0 buys in Q3/Q4)={vsc['three_quadrants_opt1_incl_q2_h60']}"
        )
    elif name == "multi-macro-leakage":
        lines.append("=== Segment: multi-macro-leakage (SIMULATED, 192 months, 100 train / 100 held companies) ===")
        res = simulate_multi_macro_set_selection(reps_macro, seed)
        lines.append(f"  Share where bloated (1 signal + 10 noise AR(1)) beats clean (1 signal) across {res['reps']} SIMULATED datasets:")
        lines.append(f"    raw company-split:              {res['raw_company_split_bloated_win_share']:.3f}")
        lines.append(f"    placebo-subtracted comp-split:  {res['placebo_subtracted_bloated_win_share']:.3f}")
        lines.append(f"    time-block validation:          {res['time_block_bloated_win_share']:.3f}")
    elif name == "selection-tool-edge-cases":
        lines.append("=== Segment: selection-tool-edge-cases (MADE-UP tables run directly through real rows_equal_to_best.py) ===")
        res = evaluate_selection_tool_cases_real()
        for key in ("best_spread_zero", "best_spread_003", "exact_tie_unfixed", "exact_tie_fixed", "exact_tie_cheapest_first", "near_tie_5dec_bug", "near_tie_12dec_fixed", "equal_cost_tie_dedup"):
            item = res[key]
            detail = "; ".join(f"{n} (score {sc:+.7f}, spread {sp:.5f}, allowed {al:.5f}, equal={eq})" for n, sc, sp, al, eq in item["judged"])
            lines.append(f"  {key}: best={item['best']}, chosen_cheapest={item['cheapest']}, not_at_edge={item['cheapest_not_at_the_edge']} | {detail}")
            lines.append(f"    real tool printed: {item['printed_cheapest_line']} | {item['printed_edge_line']}" + (f" | {item['printed_firm_line']}" if item["printed_firm_line"] else ""))
    elif name == "verdict-overlap":
        lines.append("=== Segment: verdict-overlap (EXACT normal formula, 144 BH tests at 10% FDR) ===")
        res = compute_verdict_overlap_exact(se=0.0005, true_gain=0.0025, smallest_worth=0.0043)
        lines.append(f"  Overlap onset: noise-floor only = {res['onset_floor_ses']:.4f} SEs; BH rank-1 = {res['onset_bh1_ses']:.4f} SEs")
        lines.append(f"  At se=0.0005, true_gain=0.0025, smallest_worth=0.0043: P(both noise-floor & upper90<sw) = {res['p_both_floor']:.4f}; P(both BH-1 & upper90<sw) = {res['p_both_bh1']:.4f}")
    elif name == "unsampled-stratum-coverage":
        lines.append(f"=== Segment: unsampled-stratum-coverage (SIMULATED, H=12 unequal SEs 1x n=220 + 11x n=30; DL {reps_coverage} draws, trapezoid Grid-Bayes {reps_bayes} draws) ===")
        s_unequal = np.array([0.02 * math.sqrt(30.0 / 220.0)] + [0.02] * 11)
        for tau in (0.001, 0.005, 0.010, 0.030, 0.060, 0.100, 0.200):
            dl = simulate_dl_unsampled_coverage(s_unequal, tau, (1.6449, 2.06), reps_coverage, seed)
            hn01 = simulate_grid_bayes_unsampled_coverage(s_unequal, tau, 0.01, 80, reps_bayes, seed, prior="halfnorm")
            hn05 = simulate_grid_bayes_unsampled_coverage(s_unequal, tau, 0.05, 80, reps_bayes, seed, prior="halfnorm")
            hn20 = simulate_grid_bayes_unsampled_coverage(s_unequal, tau, 0.20, 80, reps_bayes, seed, prior="halfnorm")
            hnad = simulate_adaptive_grid_bayes_coverage(s_unequal, tau, 5.0, 80, reps_bayes, seed)
            hc05 = simulate_grid_bayes_unsampled_coverage(s_unequal, tau, 0.05, 200, reps_bayes, seed, prior="halfcauchy", grid_max=1.0)
            lines.append(
                f"  tau={tau:.3f} | P(tau_hat=0)={dl['zero_tau_share']:.3f} | DL(1.645)={dl['coverage'][1.6449]:.3f} | DL(2.06)={dl['coverage'][2.06]:.3f}"
                f" | HN(0.01)={hn01['coverage_90']:.3f} | HN(0.05)={hn05['coverage_90']:.3f} | HN(0.20)={hn20['coverage_90']:.3f} | HN_adapt(5x)={hnad['coverage_90']:.3f} | HC(0.05)={hc05['coverage_90']:.3f}"
            )
        prec_reps = 40_000
        lines.append(f"  High-precision SIMULATED check ({prec_reps} draws, MC SE ~0.0015..0.0016):")
        for tau in (0.030, 0.200):
            p_ad = simulate_adaptive_grid_bayes_coverage(s_unequal, tau, 5.0, 80, prec_reps, seed)["coverage_90"]
            p_hc = simulate_grid_bayes_unsampled_coverage(s_unequal, tau, 0.05, 200, prec_reps, seed, prior="halfcauchy", grid_max=1.0)["coverage_90"]
            se_ad = math.sqrt(p_ad * (1.0 - p_ad) / prec_reps)
            se_hc = math.sqrt(p_hc * (1.0 - p_hc) / prec_reps)
            lines.append(f"    tau={tau:.3f} -> HN_adapt(5x)={p_ad:.4f} (SE {se_ad:.4f}) | HC(0.05)={p_hc:.4f} (SE {se_hc:.4f})")
    elif name == "power-and-correlation":
        lines.append("=== Segment: power-and-correlation (EXACT formulas, 80% power, 10% BH FDR, sample-size footing & allocation-exponent check) ===")
        for n in (30, 200, 220, 12880):
            for rho in (0.0, 0.05):
                res = compute_effective_n_and_power(n, rho)
                extra = f" | t_iid(80%)={res['detectable_single_t_iid']:.3f} | t_pow@0.45={res['t_power_at_045_iid']:.4f} (norm {res['norm_power_at_045_iid']:.4f})" if (n == 30 and rho == 0.0) else ""
                lines.append(f"  n={n:5d}, rho={rho:.2f} -> n_eff={res['n_eff']:7.1f} | single-5% norm(80%)={res['detectable_single_normal']:.3f} | BH-1(144) norm(80%)={res['detectable_bh1_normal']:.3f} (ratio {res['ratio_bh1_to_single']:.2f}x){extra}")
        ss = compute_sample_sizes_normal_vs_t((0.30, 0.20, 0.10))
        lines.append("  Single-test 5% 80%-power sample sizes (normal vs exact t): " + ", ".join(f"d={r['effect']:.2f}->norm {r['n_normal']}/t {r['n_exact_t']}" for r in ss))
        lines.append("  BH multi-test placebo requirements (10% FDR, 2,200 fixed copies, n=30 normal 80% power):")
        for row in compute_bh_placebo_requirements((144, 800, 1440, 2880), copies=2200, fdr=0.10, n_companies=30):
            lines.append(f"    m={row['m']:4d} tests: BH-1 p<={row['p_rank1']:.6f} | copies needed for rank-1={row['copies_needed_rank1']:5d} | min rank w/ 2200 copies={row['min_rank_with_copies']:2d} | BH-1 d80(n=30)={row['detectable_gain_n30_normal']:.4f} spreads")
        alloc = compute_allocation_se_example((1.0, 4.0), total_n=500)
        lines.append(f"  Allocation exponent check (S=[1, 4], N_total=500, equal cost): n prop to S -> n={alloc['n_prop_s']}, SE={[round(x, 4) for x in alloc['se_prop_s']]} (unequal); n prop to S^2 -> n={[round(x, 2) for x in alloc['n_prop_s2']]}, SE={[round(x, 4) for x in alloc['se_prop_s2']]} (equal)")
    elif name == "placebo-two-step":
        lines.append("=== Segment: placebo-two-step (EXACT hypergeometric over ALL 2,201 attainable p-values + 4 ref levels & EXACT binomial power) ===")
        bh_cutoffs = [("BH-1", 0.10 / 144.0), ("BH-5", 5.0 * 0.10 / 144.0), ("BH-10", 10.0 * 0.10 / 144.0)]
        for k_max in (0, 5, 10):
            res = compute_exact_two_step_placebo_all_attainable(200, 2000, k_max, (0.001, 0.003), bh_cutoffs)
            lp = res["level_probs"]
            lines.append(f"  N_tot=2200, trigger X1 <= {k_max:2d} ({res['num_attainable']} attainable + {res['num_total_checked'] - res['num_attainable']} ref levels): max(P_H0(p<=a)-a) = {res['max_type1_excess']:+.7f} | P@0.000694={lp[0.000694]:.5f}, P@0.05={lp[0.05]:.5f}, P@0.10={lp[0.10]:.5f}")
            for (pt, cut_name), pvals in res["power"].items():
                lines.append(f"    true_p={pt:.3f} at {cut_name:5s}: two-step={pvals['two_step']:.4f} vs uniform-2200={pvals['uniform_full']:.4f}")
        res_1439 = compute_exact_two_step_placebo_all_attainable(200, 1239, 5, (0.003,), [("BH-10", 10.0 * 0.10 / 144.0)])
        lines.append(f"  N_tot=1439 (n1=200, n2=1239, gcd(201,1440)=3), trigger X1 <= 5 ({res_1439['num_attainable']} attainable): max(P_H0(p<=a)-a) = {res_1439['max_type1_excess']:+.7f}")
    elif name == "sampling-and-data-rules":
        lines.append("=== Segment: sampling-and-data-rules (EXACT binomial G1-05/G1-07, Decimal rounding, G1-08 request math, Section 10 ADR/split, & G1-21 FX/deflator invariance) ===")
        sd = compute_sampling_and_data_checks()
        hd = sd["hash_draw"]
        lines.append(f"  G1-05 Hash Binomial(60, 0.20): expected={hd['expected']:.0f}, 5th..95th=[{hd['p05']}, {hd['p95']}], P(X<=6)={hd['prob_le_6']:.4f}")
        lines.append("  G1-07 Min stratum size (exact draw ceil(30/min(p,1-p)) vs. ID-hash 95% reliability): " + "; ".join(
            f"p={p:.2f}->exact {d['n_exact']} (hash P(test<30)={d['hash_prob_test_lt_30_at_exact']:.4f}, P(both>=30)={d['hash_prob_both_ge_30_at_exact']:.4f}, hash95={d['hash_min_for_95pct_both_ge_30']})"
            for p, d in sd["min_stratum_hash"].items()
        ))
        rc = sd["rounding_check"]
        lines.append(f"  G1-05 Exact Decimal ROUND_HALF_UP check: Decimal(0.35*90)={rc['dec_half_up_035_x_90']} vs buggy float floor={rc['buggy_float_floor_035_x_90']}; Decimal(0.29*50)={rc['dec_half_up_029_x_50']} vs buggy float floor={rc['buggy_float_floor_029_x_50']}; Decimal(0.50*5)={rc['dec_half_up_050_x_5']} vs Python round(2.5)={rc['py_bankers_2_5']}")
        for (co, rps), vals in sd["batch1"].items():
            lines.append(f"  G1-08 Batch {co} companies (1 sym/co) x {rps} req/sym = {vals['requests']} requests ({vals['days_at_25']} days at 25/day; 30d covers {vals['companies_in_30d']} companies)")
        for rps, vals in sd["batch1_plus_retry"].items():
            lines.append(f"  G1-08 Opt1 retry: 730 companies (1 sym/co) x {rps} req/sym + 20 retry = {vals['requests']} requests ({vals['days_at_25']} days at 25/day; 30d covers {vals['companies_in_30d']} companies)")
        adr = sd["adr"]
        lines.append(f"  Section 10 ADR check (price=50, r=10 ord/ADR, 1e9 ord shares): ord_price={adr['ordinary_price']:.2f}, correct_mcap={adr['correct_mcap']:.0f}, wrong_mult_mcap={adr['wrong_mcap']:.0f} (error factor {adr['error_factor']:.0f}x = r^2)")
        sp = sd["split_guard"]
        lines.append(f"  Section 10 Post-cutoff 2-for-1 split check: unadj_mcap_diff={sp['mcap_unadj_diff']:.1e}, adj_target_log_ratio_diff={sp['target_log_ratio_diff']:.1e}, buggy_adj_price_x_unadj_shares_ratio={sp['buggy_adj_mcap_ratio']:.2f}")
        fx = sd["fx_chain"]
        lines.append(f"  G1-21 FX/deflator check (10x local CPI + 10x FX dep, 1x common CPI, true real=100): Opt1(FX->common CPI)={fx['opt1_fx_then_common_deflator']:.2f}, Opt2a(home CPI->base FX)={fx['opt2a_home_deflator_then_base_fx']:.2f}, buggy(FX->home CPI)={fx['buggy_fx_then_home_deflator']:.2f}")
    elif name == "self-test":
        lines.append("=== Segment: self-test (deterministic pure-function, error-path, real-tool, & retain/overwrite checks) ===")
        checks_passed = 0

        def check(cond, msg):
            nonlocal checks_passed
            if not cond:
                raise AssertionError(msg)
            checks_passed += 1

        def check_raises(exc_type, fn, msg):
            nonlocal checks_passed
            try:
                fn()
            except exc_type:
                checks_passed += 1
                return
            raise AssertionError(f"Expected {exc_type.__name__} for {msg}")

        c = compute_horizon_counts("2019-01", "2026-11", (1, 12, 36, 60))
        check(c["total_months"] == 95 and c["horizons"][60]["buy_months"] == 35 and c["horizons"][60]["back_to_back"] == 1, "2019-01..2026-11 counts")
        c2 = compute_horizon_counts("2023-01", "2026-11", (36, 60))
        check(c2["total_months"] == 47 and c2["horizons"][36]["buy_months"] == 11 and c2["horizons"][60]["buy_months"] == 0, "2023-01..2026-11 counts")
        vsc = compute_view_score_counts((1, 12, 36, 60))
        check(vsc["two_quadrants_both_options"] == 18 and vsc["three_quadrants_opt2_excl_h60"] == 27 and vsc["three_quadrants_opt1_incl_q2_h60"] == 28, "per-view score counts 18/27/28")
        check_raises(CheckLimitError, lambda: compute_horizon_counts("2026-02", "2026-01", (1,)), "reversed date window")
        check_raises(CheckLimitError, lambda: parse_segments("all,bogus"), "unknown segment with all")
        check("self-test" in parse_segments("all,self-test") and len(parse_segments("all,self-test")) == len(ALL_SEGMENTS), "all plus self-test parsing")
        vo = compute_verdict_overlap_exact(0.0005, 0.0025, 0.0043)
        check(abs(vo["onset_floor_ses"] - 3.2897) < 1e-3 and abs(vo["p_both_bh1"] - 0.9390) < 1e-3, "verdict overlap exact")
        for k_max in (0, 5, 10):
            p2 = compute_exact_two_step_placebo_all_attainable(200, 2000, k_max, (0.003,), [("BH-10", 10.0 * 0.10 / 144.0)])
            check(p2["num_attainable"] == 2201 and p2["max_type1_excess"] <= 1e-12, f"two-step valid & 2201 attainable at k={k_max}")
            if k_max == 10:
                check(abs(p2["power"][(0.003, "BH-10")]["two_step"] - p2["power"][(0.003, "BH-10")]["uniform_full"]) < 1e-4, "k=10 power recovery")
        p1439 = compute_exact_two_step_placebo_all_attainable(200, 1239, 5, (0.003,), [("BH-10", 10.0 * 0.10 / 144.0)])
        check(p1439["num_attainable"] == 1438 and p1439["max_type1_excess"] <= 1e-12, "two-step valid & 1438 attainable at N_tot=1439")
        sel = evaluate_selection_tool_cases_real()
        check(sel["best_spread_zero"]["cheapest"] == "Set_C_close", "real tool best_spread_zero")
        check(sel["best_spread_003"]["cheapest"] == "Set_B_worse", "real tool best_spread_003")
        check(sel["exact_tie_unfixed"]["cheapest"] == "Set_D_far", "real tool exact_tie_unfixed")
        check(sel["exact_tie_fixed"]["best"] == "Set_A_best" and sel["exact_tie_fixed"]["cheapest"] == "Set_T_tied" and sel["exact_tie_fixed"]["cheapest_not_at_the_edge"] == "Set_A_best", "real tool exact_tie_fixed edge behavior")
        check(sel["exact_tie_cheapest_first"]["best"] == "Set_T_tied" and sel["exact_tie_cheapest_first"]["cheapest"] == "Set_T_tied" and sel["exact_tie_cheapest_first"]["cheapest_not_at_the_edge"] is None, "real tool exact_tie_cheapest_first no edge override")
        check(sel["near_tie_5dec_bug"]["best"] == "Set_B_near" and sel["near_tie_5dec_bug"]["cheapest"] == "Set_D_far", "real tool near_tie_5dec_bug demonstrates 5-dec hijack")
        check(sel["near_tie_12dec_fixed"]["best"] == "Set_A_best" and sel["near_tie_12dec_fixed"]["cheapest"] == "Set_B_near" and sel["near_tie_12dec_fixed"]["cheapest_not_at_the_edge"] is None, "real tool near_tie_12dec_fixed prevents hijack")
        check(sel["equal_cost_tie_dedup"]["best"] == "Set_Z_2fam" and sel["equal_cost_tie_dedup"]["cheapest"] == "Set_Z_2fam" and sel["equal_cost_tie_dedup"]["cheapest_not_at_the_edge"] is None, "real tool equal_cost_tie_dedup keeps fewest-families winner")
        alloc = compute_allocation_se_example((1.0, 4.0), total_n=500)
        check(abs(alloc["se_prop_s"][0] - 0.1) < 1e-9 and abs(alloc["se_prop_s"][1] - 0.2) < 1e-9, "alpha=0 unequal SEs")
        check(abs(alloc["se_prop_s2"][0] - alloc["se_prop_s2"][1]) < 1e-9, "S^2 equal SEs")
        ss = compute_sample_sizes_normal_vs_t((0.30, 0.20, 0.10))
        check([(r["n_normal"], r["n_exact_t"]) for r in ss] == [(69, 71), (155, 156), (619, 620)], "normal vs exact t sample sizes")
        check_raises(CheckLimitError, lambda: compute_sample_sizes_normal_vs_t((0.001,)), "sample size over search bound")
        check_raises(CheckLimitError, lambda: simulate_adaptive_grid_bayes_coverage([0.02] * 50, 0.05, 5.0, 500, 1000, seed, chunk_size=1000), "3D tensor product cap exceeded")
        sd = compute_sampling_and_data_checks()
        check(sd["hash_draw"]["p05"] == 7 and sd["hash_draw"]["p95"] == 17 and abs(sd["hash_draw"]["prob_le_6"] - 0.0310) < 1e-3, "G1-05 hash binomial")
        check(sd["min_stratum"][0.20] == 150 and abs(sd["min_stratum_hash"][0.20]["hash_prob_test_lt_30_at_exact"] - 0.4675) < 1e-3 and sd["min_stratum_hash"][0.20]["hash_min_for_95pct_both_ge_30"] == 193, "G1-07 exact vs hash binomial")
        check(sd["rounding_check"]["dec_half_up_035_x_90"] == 32 and sd["rounding_check"]["buggy_float_floor_035_x_90"] == 31 and sd["rounding_check"]["dec_half_up_050_x_5"] == 3, "G1-05 exact Decimal ROUND_HALF_UP")
        check(sd["batch1"][(730, 2)]["days_at_25"] == 59 and sd["batch1_plus_retry"][2]["days_at_25"] == 60, "G1-08 request math")
        check(sd["adr"]["error_factor"] == 100.0 and sd["split_guard"]["mcap_unadj_diff"] == 0.0 and sd["split_guard"]["target_log_ratio_diff"] < 1e-15 and sd["split_guard"]["buggy_adj_mcap_ratio"] == 0.5, "Section 10 ADR and split invariance")
        check(sd["fx_chain"]["opt1_fx_then_common_deflator"] == 100.0 and sd["fx_chain"]["opt2a_home_deflator_then_base_fx"] == 100.0 and sd["fx_chain"]["buggy_fx_then_home_deflator"] == 10.0, "G1-21 FX/deflator check")
        gb_adapt = simulate_adaptive_grid_bayes_coverage([0.0074] + [0.02] * 11, 0.200, 5.0, 60, 4000, seed)
        check(gb_adapt["coverage_90"] >= 0.88, "adaptive HalfNormal Grid-Bayes large-tau coverage")
        hc_05 = simulate_grid_bayes_unsampled_coverage([0.0074] + [0.02] * 11, 0.200, 0.05, 120, 4000, seed, prior="halfcauchy", grid_max=1.0)
        check(hc_05["coverage_90"] >= 0.87, "true HalfCauchy(0.05) large-tau coverage")
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "out.txt"
            s1 = write_output_with_policy(target, "first\n", overwrite=False)
            s2 = write_output_with_policy(target, "second\n", overwrite=False)
            check(s1 == "written" and s2 == "retained" and target.read_text(encoding="utf-8") == "first\n", "retain policy")
            s3 = write_output_with_policy(target, "second\n", overwrite=True)
            check(s3 == "overwritten" and target.read_text(encoding="utf-8") == "second\n", "overwrite policy")
        lines.append(f"  All {checks_passed} executed self-test checks PASSED.")
    else:
        raise CheckLimitError(f"Unknown segment: {name!r}")
    return lines


def parse_segments(text):
    """Parses comma-separated segment names or 'all' into an ordered tuple of valid segment names. Pure function."""
    raw = [part.strip() for part in text.split(",") if part.strip()]
    if not raw:
        raise CheckLimitError("--segments must name at least one segment or 'all'")
    valid_tokens = set(ALL_SEGMENTS) | {"all"}
    unknown = [s for s in raw if s not in valid_tokens]
    if unknown:
        raise CheckLimitError(f"Unknown segment(s): {', '.join(unknown)}. Valid: {', '.join(ALL_SEGMENTS)}, all")
    expanded = []
    for token in raw:
        if token == "all":
            expanded.extend(ALL_DATA_SEGMENTS)
        else:
            expanded.append(token)
    return tuple(dict.fromkeys(expanded))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Centralized pure-function checks for Version 4 of the data collection plan. Retains existing output files by default unless --overwrite is passed.")
    parser.add_argument("--segments", default="all", help="Comma-separated segment names or 'all' (excludes self-test unless named).")
    parser.add_argument("--seed", type=int, default=20261210, help="Seed for all SIMULATED checks.")
    parser.add_argument("--output", default="", help="Optional path to save printed output. Existing file is retained unless --overwrite is passed.")
    parser.add_argument("--overwrite", action="store_true", help="Non-default flag allowing an existing --output file to be overwritten.")
    arguments = parser.parse_args(argv)
    try:
        segments = parse_segments(arguments.segments)
        if arguments.output and Path(arguments.output).exists() and not arguments.overwrite:
            print(f"retained\t{arguments.output}\t(existing output retained; pass --overwrite to recompute and replace)")
            return 0
        all_lines = []
        for idx, segment in enumerate(segments):
            if idx > 0:
                all_lines.append("")
            all_lines.extend(run_segment(segment, arguments.seed))
        rendered = "\n".join(all_lines) + "\n"
        if arguments.output:
            status = write_output_with_policy(arguments.output, rendered, overwrite=arguments.overwrite)
            print(f"{status}\t{arguments.output}")
        else:
            sys.stdout.write(rendered)
        return 0
    except CheckLimitError as exc:
        print(f"error\t{exc}", file=sys.stderr)
        return 2
    except AssertionError as exc:
        print(f"self_test_failed\t{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

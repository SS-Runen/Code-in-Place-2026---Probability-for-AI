"""Independent replication, byte-for-byte replay, and mathematical second-derivation suite validating Claude Fable 5.2's 2026-12-11 audit reports (Gemini 4 Neon in Antigravity).

Pure computational checks are separated from I/O drivers. All simulated calculations are explicitly labelled SIMULATED; zero individual stock prices or secrets are ever read or printed.
Run with Python 3.14.10 (-I -B) for full numpy/scipy verification.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import statistics
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
from scipy import integrate, optimize, special, stats


OTHER_DIR_REL = "2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)"
PROJECT_DIR_REL = "Final Project/AI-designed Investment Models"


def sha256_bytes(data):
    """Returns lowercase SHA-256 hex digest of bytes. Pure function."""
    return hashlib.sha256(data).hexdigest()


def independent_lower_order_stat_cdf(copies, rank, weight, share):
    """Independent second derivation of P(S <= share) for normal placebo gains by conditioning on the LOWER order statistic X_(k).

    Event: S = 1 - Phi(F) <= share  <=>  F = (1 - g) * X_(k) + g * X_(k+1) >= c, where c = Phi^{-1}(1 - share).
    Let U_(k) = Phi(X_(k)) ~ Beta(k, N - k + 1).
      - If U_(k) >= 1 - share, then X_(k) >= c so F >= c with probability 1; contributes P(U_(k) >= 1 - share) = Beta(N - k + 1, k).cdf(share).
      - If U_(k) = u < 1 - share (and g > 0), then F >= c <=> X_(k+1) >= w(u) = (c - (1 - g) * Phi^{-1}(u)) / g.
        Given U_(k) = u, the remaining N - k draws are i.i.d. Uniform(u, 1), so their minimum U_(k+1) exceeds Phi(w(u))
        with probability ((1 - Phi(w(u))) / (1 - u))^(N - k).
    Completely independent of the upper-order-statistic integral in side_calculations_of_the_report.py. Pure function.
    """
    if share <= 0.0:
        return 0.0
    if share >= 1.0:
        return 1.0
    if weight == 0.0 or rank == copies:
        return float(stats.beta(copies - rank + 1, rank).cdf(share))
    n_above = copies - rank
    p_tail = float(stats.beta(n_above + 1, rank).cdf(share))
    c_thresh = -float(special.ndtri(share))
    log_norm = float(special.betaln(rank, n_above + 1))

    def integrand(u):
        if u <= 0.0 or u >= 1.0 - share:
            return 0.0
        x_k = float(special.ndtri(u))
        w_req = (c_thresh - (1.0 - weight) * x_k) / weight
        log_surv_w = float(special.log_ndtr(-w_req))
        log_beta_pdf = (rank - 1) * math.log(u) + n_above * math.log1p(-u) - log_norm
        log_cond = n_above * (log_surv_w - math.log1p(-u))
        val = log_beta_pdf + log_cond
        if val < -740.0:
            return 0.0
        return math.exp(val)

    u_hi = 1.0 - share
    u_mode = (rank - 1) / (copies - 1) if copies > 1 else 0.5
    pts = [p for p in (u_mode, max(0.0, u_hi - 0.05), max(0.0, u_hi - 0.01)) if 0.0 < p < u_hi]
    extra, _ = integrate.quad(integrand, 0.0, u_hi, points=pts or None, limit=300, epsabs=1e-13, epsrel=1e-11)
    return min(1.0, max(0.0, p_tail + float(extra)))


def independent_floor_exceedance_normal(copies, quantile_frac_num=19, quantile_frac_den=20, lower_p=0.025, upper_p=0.975):
    """Computes mean, 2.5th, and 97.5th percentiles of exceedance share S via the independent lower-order-statistic derivation. Pure function."""
    pos_num = quantile_frac_num * (copies - 1)
    whole = pos_num // quantile_frac_den
    weight = (pos_num - whole * quantile_frac_den) / quantile_frac_den
    rank = whole + 1
    high_beta = stats.beta(copies - rank + 1, rank)
    low_beta = stats.beta(copies - rank, rank + 1) if weight > 0.0 else high_beta

    def cdf(s):
        return independent_lower_order_stat_cdf(copies, rank, weight, s)

    q_lo = float(optimize.brentq(lambda s: cdf(s) - lower_p, float(low_beta.ppf(lower_p)), float(high_beta.ppf(lower_p)), xtol=1e-13, rtol=1e-12))
    q_hi = float(optimize.brentq(lambda s: cdf(s) - upper_p, float(low_beta.ppf(upper_p)), float(high_beta.ppf(upper_p)), xtol=1e-13, rtol=1e-12))
    s_top = float(high_beta.ppf(1.0 - 1e-13))
    mean_val, _ = integrate.quad(lambda s: 1.0 - cdf(s), 0.0, s_top, limit=250, epsabs=1e-11, epsrel=1e-10)
    return {"copies": copies, "rank": rank, "weight": weight, "mean": float(mean_val), "p025": q_lo, "p975": q_hi}


def simulated_floor_exceedance_check(copies, draws=100_000, batch_size=5_000, seed=20261212):
    """SIMULATED independent Monte Carlo cross-check of floor exceedance distribution (bounded memory batches). Pure function."""
    rng = np.random.default_rng(seed)
    chunks = []
    remaining = draws
    while remaining > 0:
        b = min(batch_size, remaining)
        x = rng.standard_normal((b, copies))
        q95 = np.quantile(x, 0.95, axis=1)
        chunks.append(1.0 - stats.norm.cdf(q95))
        remaining -= b
    s = np.concatenate(chunks)
    return {
        "simulated_draws": draws,
        "mean": float(s.mean()),
        "p025": float(np.quantile(s, 0.025)),
        "p975": float(np.quantile(s, 0.975)),
    }


def load_module_from_path(name, path):
    """Loads a Python module by filesystem path without writing bytecode."""
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    prev = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = prev
    return mod


def audit_s9_historical_filer_drift(entity_master_path, submissions_zip_path, sample_limit=None):
    """Checks S-9 quantitatively: how many SEC-matched companies in entity_master_v1 changed domestic (10-K/10-Q) vs foreign (20-F/40-F/6-K) filer forms across 2018-12 or 2022-12, or listed after cutoff. Bounded streaming zip read."""
    by_cik = {}
    with open(entity_master_path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            cik = (row.get("sec_cik") or "").strip()
            if cik:
                by_cik[cik.zfill(10)] = row

    checked = 0
    switched_dom_fpi_post2018 = 0
    switched_dom_fpi_post2022 = 0
    had_2018_forms = 0
    had_2022_forms = 0
    domestic_forms = {"10-K", "10-Q", "10-K/A", "10-Q/A"}
    foreign_forms = {"20-F", "40-F", "6-K", "20-F/A", "40-F/A"}

    with zipfile.ZipFile(submissions_zip_path) as zf:
        for info in zf.infolist():
            name = info.filename
            if not (name.startswith("CIK") and name.endswith(".json") and "submissions" not in name):
                continue
            cik = name[3:-5]
            if cik not in by_cik:
                continue
            row = by_cik[cik]
            cur_dom = row.get("domestic_vs_foreign_filer", "")
            if cur_dom not in ("domestic", "foreign", "mixed_domestic_foreign"):
                continue
            data = json.loads(zf.read(info))
            rec = data.get("filings", {}).get("recent", {})
            forms = rec.get("form", [])
            fdates = rec.get("filingDate", [])
            pre18_dom = pre18_for = False
            pre22_dom = pre22_for = False
            for f, d in zip(forms, fdates):
                if not d or len(d) < 7:
                    continue
                ym = d[:7]
                is_d = f in domestic_forms
                is_f = f in foreign_forms
                if not (is_d or is_f):
                    continue
                if ym <= "2018-12":
                    pre18_dom = pre18_dom or is_d
                    pre18_for = pre18_for or is_f
                if ym <= "2022-12":
                    pre22_dom = pre22_dom or is_d
                    pre22_for = pre22_for or is_f
            checked += 1
            if pre18_dom or pre18_for:
                had_2018_forms += 1
                hist18 = "foreign" if (pre18_for and not pre18_dom) else ("domestic" if (pre18_dom and not pre18_for) else "mixed_domestic_foreign")
                if hist18 != cur_dom:
                    switched_dom_fpi_post2018 += 1
            if pre22_dom or pre22_for:
                had_2022_forms += 1
                hist22 = "foreign" if (pre22_for and not pre22_dom) else ("domestic" if (pre22_dom and not pre22_for) else "mixed_domestic_foreign")
                if hist22 != cur_dom:
                    switched_dom_fpi_post2022 += 1
            if sample_limit and checked >= sample_limit:
                break

    return {
        "sec_matched_entities_with_dom_or_fpi": checked,
        "entities_with_recent_filings_le_2018": had_2018_forms,
        "filer_status_mismatch_or_mixed_le_2018_vs_2026": switched_dom_fpi_post2018,
        "entities_with_recent_filings_le_2022": had_2022_forms,
        "filer_status_mismatch_or_mixed_le_2022_vs_2026": switched_dom_fpi_post2022,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--out-json", required=True)
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    other = root / OTHER_DIR_REL
    proj = root / PROJECT_DIR_REL
    checks_dir = proj / "Data collection plan" / "Checks of the numbers in the plan"
    py = sys.executable

    report = {"python_version": sys.version.split()[0], "numpy": np.__version__, "scipy": stats.scipy.__version__ if hasattr(stats, "scipy") else "installed"}

    # 1. Byte-for-byte replay of plan_check_1, 2a (raw & 1-char stream & mended), 2b, 3, 4
    replays = {}
    for prog, saved in (
        ("plan_check_1_formulas_and_skew_adjustments.py", "plan_check_1_formulas_and_skew_adjustments, output of the saved program.txt"),
        ("plan_check_2b_placebo_and_verdict_rules.py", "plan_check_2b_placebo_and_verdict_rules, output as printed in the session.txt"),
        ("plan_check_3_formulas_recomputed.py", "plan_check_3_formulas_recomputed, output as printed in the session.txt"),
        ("plan_check_4_reconciled_checks.py", "plan_check_4_reconciled_checks, output of the saved program.txt"),
    ):
        p = subprocess.run([py, "-I", "-B", str(checks_dir / prog)], cwd=str(root), capture_output=True)
        expected = (checks_dir / saved).read_bytes()
        replays[prog] = {
            "returncode": p.returncode,
            "stderr_bytes": len(p.stderr),
            "byte_identical_to_saved": p.stdout == expected,
            "stdout_sha256": sha256_bytes(p.stdout),
        }

    # plan_check_2a raw vs 1-char stream fix vs mended copy
    orig_2a_path = checks_dir / "plan_check_2a_precision_of_the_noise_floor.py"
    p_raw = subprocess.run([py, "-I", "-B", str(orig_2a_path)], cwd=str(root), capture_output=True)
    patched_src = orig_2a_path.read_text(encoding="utf-8").replace("false discoveries 10%:", "false discoveries 10%%:", 1)
    p_stream = subprocess.run([py, "-I", "-B", "-"], input=patched_src.encode("utf-8"), cwd=str(root), capture_output=True)
    mended_path = other / "mended plan_check_2a" / "plan_check_2a_mended.py"
    p_mended = subprocess.run([py, "-I", "-B", str(mended_path)], cwd=str(root), capture_output=True)
    other_stream_saved = (other / "replays" / "plan_check_2a with the one-character correction applied in a stream, output of 2026-12-11.txt").read_bytes()
    replays["plan_check_2a"] = {
        "raw_returncode": p_raw.returncode,
        "raw_part_a_matches_saved_prefix": p_raw.stdout in (checks_dir / "plan_check_2a_precision_of_the_noise_floor, output as printed in the session.txt").read_bytes(),
        "stream_fix_returncode": p_stream.returncode,
        "mended_returncode": p_mended.returncode,
        "stream_equals_mended_bytes": p_stream.stdout == p_mended.stdout,
        "stream_equals_other_saved_bytes": p_stream.stdout == other_stream_saved,
        "mended_sha256": sha256_bytes(p_mended.stdout),
    }
    report["plan_check_replays"] = replays

    # 2. Independent second derivation of 5.5 floor exceedance integral vs side_calculations_of_the_report.py + 100k SIMULATED MC
    side_mod = load_module_from_path("other_side_calc", other / "tools" / "side_calculations_of_the_report.py")
    floor_cross = {}
    for n_copies in (200, 1000, 2200):
        theirs = side_mod.floor_exceedance_for_normal_gains(n_copies, "0.95", 0.025, 0.975)
        ours = independent_floor_exceedance_normal(n_copies, 19, 20, 0.025, 0.975)
        mc = simulated_floor_exceedance_check(n_copies, draws=100_000, batch_size=2_500, seed=20261212 + n_copies)
        floor_cross[str(n_copies)] = {
            "other_model_upper_order_stat_integral": theirs,
            "our_independent_lower_order_stat_integral": ours,
            "max_abs_diff_between_derivations": max(
                abs(theirs["mean"] - ours["mean"]),
                abs(theirs["lower_percentile"] - ours["p025"]),
                abs(theirs["upper_percentile"] - ours["p975"]),
            ),
            "SIMULATED_independent_100k_mc": mc,
        }
    report["section_5_5_independent_second_derivation"] = floor_cross

    # 3. Replay split and draws under Python 3.14.10
    p_split314 = subprocess.run(
        [
            py, "-I", "-B", str(other / "tools" / "replay_split_and_draws.py"),
            "--pipeline-dir", str(proj / "Data pipeline"),
            "--catalog", str(proj / "Data Downloads/Pipeline data/processed/entity_catalog_unsplit.tsv"),
            "--parameters", str(proj / "Data pipeline/gate1_parameters_v1.json"),
            "--entity-master", str(proj / "Data Downloads/Pipeline data/processed/locks/entity_master_v1.tsv"),
            "--calendar-master", str(proj / "Data Downloads/Pipeline data/processed/locks/calendar_master_v1.tsv"),
            "--manifest", str(proj / "Data Downloads/Pipeline data/processed/locks/split_manifest_v1.json"),
            "--nested-order", str(proj / "Data Downloads/Pipeline data/processed/stage3_nested_draw_order_train.tsv"),
            "--batch", str(proj / "Data Downloads/Pipeline data/processed/stage3_batch1_train_sample.tsv"),
        ],
        cwd=str(root), capture_output=True, text=True,
    )
    report["replay_split_and_draws_3_14"] = {
        "returncode": p_split314.returncode,
        "matches_saved_3_14_output": p_split314.stdout == (other / "replays" / "replay of the split and draws under 3.14.10, output of 2026-12-11.txt").read_text(encoding="utf-8"),
        "tail": p_split314.stdout.strip().splitlines()[-3:],
    }

    # 4. Exact t detectable gain (5.2)
    p_dg = subprocess.run(
        [py, "-I", "-B", str(other / "tools" / "side_calculations_of_the_report.py"), "detectable-gain", "--companies", "5,30,60,240"],
        cwd=str(root), capture_output=True, text=True,
    )
    report["section_5_2_detectable_gain"] = p_dg.stdout.strip().splitlines()

    # 5. Section 5.6 coverage at drawn 26-stratum design (40,000 SIMULATED draws)
    p_cov = subprocess.run(
        [
            py, "-I", "-B", str(other / "tools" / "coverage_at_other_designs.py"),
            "--check-program", str(checks_dir / "plan_check_4_reconciled_checks.py"),
            "--design", "batch_1_as_drawn_26_strata=0.0141x4,0.02,0.049x21",
            "--taus", "0.010,0.030,0.060,0.200",
            "--draws", "40000",
            "--seed", "20261210",
        ],
        cwd=str(root), capture_output=True, text=True,
    )
    saved_cov = (other / "replays" / "coverage at the design as drawn, 40000 draws (SIMULATED), output of 2026-12-11.txt").read_text(encoding="utf-8")
    report["section_5_6_coverage_40k_SIMULATED"] = {
        "returncode": p_cov.returncode,
        "exact_match_to_saved": p_cov.stdout == saved_cov,
        "lines": p_cov.stdout.strip().splitlines(),
    }

    # 6. Section 5.7 & 5.8 simulated caveats (noise-series 300 & 3000, new-months 2000)
    p_ns3k = subprocess.run(
        [py, "-I", "-B", str(other / "tools" / "simulated_caveats_of_the_plan.py"), "noise-series", "--k-values", "20", "--draws", "3000", "--seed", "20261211"],
        cwd=str(root), capture_output=True, text=True,
    )
    p_nm = subprocess.run(
        [py, "-I", "-B", str(other / "tools" / "simulated_caveats_of_the_plan.py"), "new-months", "--effects", "0.0,0.1", "--replications", "2000", "--seed", "20261211"],
        cwd=str(root), capture_output=True, text=True,
    )
    p_wc10 = subprocess.run(
        [
            py, "-I", "-B", str(other / "tools" / "simulated_caveats_of_the_plan.py"),
            "worlds-of-part-c", "--check-program", str(mended_path.relative_to(root)),
            "--worlds", "10", "--seed", "20261211", "--placebo-series", "2000",
        ],
        cwd=str(root), capture_output=True, text=True,
    )
    report["section_5_7_noise_series_3000_SIMULATED"] = p_ns3k.stdout.strip().splitlines()
    report["section_5_8_new_months_2000_SIMULATED"] = p_nm.stdout.strip().splitlines()
    report["section_5_18_worlds_of_part_c_10_world_spotcheck_SIMULATED"] = {
        "returncode": p_wc10.returncode,
        "lines_head": p_wc10.stdout.strip().splitlines()[:6],
    }

    # 7. Quantitative S-9 audit against SEC submissions.zip
    report["s9_historical_filer_drift_audit"] = audit_s9_historical_filer_drift(
        proj / "Data Downloads/Pipeline data/processed/locks/entity_master_v1.tsv",
        proj / "Data Downloads/Pipeline data/raw/sec_bulk/submissions.zip",
    )

    out_path = Path(args.out_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("WROTE", out_path)
    print("2a stream==mended:", replays["plan_check_2a"]["stream_equals_mended_bytes"])
    for k, v in floor_cross.items():
        print(f"5.5 N={k} max_abs_diff_between_derivations={v['max_abs_diff_between_derivations']:.3e}")
    print("5.6 exact_match:", report["section_5_6_coverage_40k_SIMULATED"]["exact_match_to_saved"])
    print("S-9 audit:", report["s9_historical_filer_drift_audit"])


if __name__ == "__main__":
    main()

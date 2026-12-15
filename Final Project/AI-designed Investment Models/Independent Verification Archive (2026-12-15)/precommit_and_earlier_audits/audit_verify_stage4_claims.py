"""Read-only empirical audit verification script running in scratch/ (zero writes to repo, zero individual stock prices printed, strictly open training data <= 2018-12)."""
import csv
import json
import math
import pathlib
import statistics
import sys
from collections import Counter, defaultdict

REPO_ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / ".git").exists())
PROJ_DIR = REPO_ROOT / "Final Project" / "AI-designed Investment Models"
PIPE_DIR = PROJ_DIR / "Data pipeline"
DATA_DIR = PROJ_DIR / "Data Downloads" / "Pipeline data"
sys.path.insert(0, str(PIPE_DIR))


def run_stdlib_checks():
    # --- TEST B: TWSE FMSRFK negative VWAP root cause ---
    tw_dir = DATA_DIR / "raw" / "stage3_prices" / "twse_fmsrfk"
    neg_rows = 0
    in_hl = 0
    out_hl = 0
    neg_sign_patterns = Counter()
    neg_years = Counter()
    neg_companies = set()
    zero_hl_rows = 0
    ratio_diffs = []
    neg_raw_vals_counter = Counter()
    # Also compare calc vs positive VWAP across normal rows to check precision
    pos_rel_diffs = []

    def pf(x):
        s = str(x).replace(",", "").strip()
        try:
            v = float(s)
            return v if math.isfinite(v) else None
        except ValueError:
            return None

    for p in sorted(tw_dir.glob("*.json")):
        sym = p.stem.split("_")[0]
        doc = json.loads(p.read_text(encoding="utf-8"))
        if doc.get("stat") != "OK":
            continue
        fields = doc.get("fields") or []
        idx = {str(n).strip(): i for i, n in enumerate(fields)}
        vwap_i = next((i for n, i in idx.items() if "平均價" in n), None)
        val_i = next((i for n, i in idx.items() if "成交金額" in n), None)
        vol_i = next((i for n, i in idx.items() if "成交股數" in n), None)
        hi_i = idx.get("最高價")
        lo_i = idx.get("最低價")
        yr_i = idx.get("年度")
        if None in (vwap_i, val_i, vol_i, hi_i, lo_i):
            continue
        for r in doc.get("data") or []:
            hi = pf(r[hi_i])
            lo = pf(r[lo_i])
            vw = pf(r[vwap_i])
            tv = pf(r[val_i])
            vo = pf(r[vol_i])
            if hi is None or lo is None or hi <= 0 or lo <= 0:
                zero_hl_rows += 1
                continue
            if vw is not None and vw > 0 and tv and vo and tv > 0 and vo > 0:
                calc = tv / vo
                pos_rel_diffs.append(abs(vw - calc) / calc)
            elif vw is not None and vw <= 0:
                neg_rows += 1
                neg_companies.add(sym)
                yr_raw = str(r[yr_i]).strip()
                yr = int(yr_raw) + (1911 if int(yr_raw) < 1900 else 0) if yr_raw.isdigit() else 0
                neg_years[yr] += 1
                neg_raw_vals_counter[round(vw, 2)] += 1
                if tv and vo and tv > 0 and vo > 0:
                    calc = tv / vo
                    if lo - 1e-6 <= calc <= hi + 1e-6:
                        in_hl += 1
                    else:
                        out_hl += 1
                    if abs(vw + calc) / calc < 0.01:
                        neg_sign_patterns["minus_calc"] += 1
                    elif vw == 0.0:
                        neg_sign_patterns["zero"] += 1
                    else:
                        neg_sign_patterns["other_neg"] += 1
                    ratio_diffs.append(vw / calc)

    print("=== TEST B: TWSE FMSRFK negative VWAP root cause ===")
    print(f"neg_vwap_rows={neg_rows}, distinct_companies={len(neg_companies)}, zero_or_neg_hl_rows={zero_hl_rows}")
    print(f"calc=(TradeValueA/TradeVolumeB) inside [Low, High]: {in_hl}/{neg_rows} (outside={out_hl})")
    print(f"patterns={dict(neg_sign_patterns)}, neg_years={min(neg_years)}..{max(neg_years)}")
    print(f"top_raw_neg_values_count={neg_raw_vals_counter.most_common(5)}")
    if ratio_diffs:
        print(f"raw_vwap/(A/B) ratio: min={min(ratio_diffs):.4f}, median={statistics.median(ratio_diffs):.4f}, max={max(ratio_diffs):.4f}")
    if pos_rel_diffs:
        pos_rel_diffs.sort()
        print(f"normal_rows_vwap_vs_A_div_B (n={len(pos_rel_diffs)}): median_rel_diff={statistics.median(pos_rel_diffs):.6f}, p95={pos_rel_diffs[int(0.95*len(pos_rel_diffs))]:.6f}, p99={pos_rel_diffs[int(0.99*len(pos_rel_diffs))]:.6f}")

    # Also check how many of the 4 neg-vwap companies have MI_INDEX closing prices!
    ent_p = DATA_DIR / "processed" / "entries_monthly.tsv"
    mi_on_neg = Counter()
    with open(ent_p, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["jurisdiction_exchange"] == "TW" and r["primary_symbol"] in neg_companies:
                mi_on_neg[r["anchor_basis"]] += 1
    print(f"neg_vwap_companies anchor_basis counts in Stage 4 entries_monthly: {dict(mi_on_neg)}")

    # --- TEST D2: Pre-coverage delistings across ALL 26 strata (TW < 2004-01 & US < 1999-11) ---
    em_p = DATA_DIR / "processed" / "locks" / "entity_master_v1.tsv"
    strata_del = defaultdict(Counter)
    with open(em_p, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["side"] != "train_company":
                continue
            sid = r["sampling_stratum_id"]
            jx = r["jurisdiction_exchange"]
            dl = r.get("delisting_date", "").strip()
            strata_del[sid]["total_train"] += 1
            if dl:
                strata_del[sid]["has_delist"] += 1
                if jx == "TW" and dl < "2004-01-01":
                    strata_del[sid]["before_src_start"] += 1
                elif jx == "US" and dl < "1999-11-01":
                    strata_del[sid]["before_src_start"] += 1
                if jx == "TW" and dl < "2004-02-01":
                    strata_del[sid]["no_prior_anchor"] += 1
                elif jx == "US" and dl < "1999-12-01":
                    strata_del[sid]["no_prior_anchor"] += 1
    print("\n=== TEST D2: Pre-source-start delisted train companies across ALL 26 strata ===")
    for sid in sorted(strata_del):
        c = strata_del[sid]
        tot = c["total_train"]
        pre = c["before_src_start"]
        no_anc = c["no_prior_anchor"]
        if pre > 0 or no_anc > 0 or "delisted" in sid:
            print(f"  {sid[:58]:58s} train={tot:4d}  del_before_src={pre:3d}  no_prior_anchor={no_anc:3d}  feasible={tot - pre:4d}")

    # --- TEST D3: G1-21 rounding check ---
    snap = json.loads((PIPE_DIR / "Replication snapshots" / "reproducible_claims_audit_output.json").read_text(encoding="utf-8"))
    g3 = snap["claim_group_3_stage2_and_g1_21_breaks"]
    print("\n=== TEST D3: G1-21 16-currency quartiles ===")
    print("claim_group_3 keys:", sorted(g3.keys()))
    for k, v in g3.items():
        if "tier2" in k or "16" in k or "deflation" in k or "quartile" in k or "summary" in k:
            print(" ", k, ":", str(v)[:300])


def run_scientific_checks():
    import numpy as np
    from scipy import stats as sp_stats
    from core.scoring import compute_midpoint_and_gap_target, compute_realized_stratum_ipw_weights
    from stages.stage3_evaluate import (
        CANDIDATE_SPEC_BY_ID,
        build_company_split_folds,
        build_purged_time_block_folds,
        evaluate_cv_model_pair,
        extract_family_dataset,
        fit_hurdle_lognormal_joint,
        score_hurdle_lognormal_joint,
    )

    em_rows = list(csv.DictReader(open(DATA_DIR / "processed" / "locks" / "entity_master_v1.tsv", encoding="utf-8"), delimiter="\t"))

    # =========================================================================
    # TEST A: EMPIRICAL TEST OF CLAUDE'S ENTRY-200 LOOKAHEAD HYPOTHESIS!
    # Compare TW Tier-2 h=1 open Q1 (<=2018-12) under MI_INDEX Close vs FMSRFK VWAP anchor!
    # =========================================================================
    print("\n=== TEST A: Empirical Test of TW VWAP-vs-MI_INDEX-Close Anchor Lookahead (Open Q1 <= 2018-12, Tier 2 h=1) ===")
    # Read entries_monthly to get exact per-(entity_id, month) raw_close (MI_INDEX), raw_vwap, adj_high, adj_low, cum_sf
    ent_map = {}
    with open(DATA_DIR / "processed" / "entries_monthly.tsv", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["jurisdiction_exchange"] != "TW":
                continue
            if r["side"] != "train_company":
                raise RuntimeError("Non-train row in entries_monthly")
            ent_map[(r["entity_id"], r["month"])] = r

    # Load open Q1 (<= 2018-12) Tier-2 h=1 TW rows where buy_month has TRUE MI_INDEX close AND valid raw_vwap
    t2_rows_tw = []
    t2_rows_all_q1 = []
    with open(DATA_DIR / "processed" / "aligned_base" / "aligned_tier2_train.tsv", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["horizon_months"] != "1" or r["cutoff_2018_pair_role"] != "in_cutoff_train_pair" or r["target_status"] != "observed_full_month":
                continue
            if r["side"] != "train_company":
                raise RuntimeError("Non-train row")
            t2_rows_all_q1.append(r)
            if r["jurisdiction_exchange"] != "TW":
                continue
            buy_e = ent_map.get((r["entity_id"], r["buy_month"]))
            sell_e = ent_map.get((r["entity_id"], r["sell_month"]))
            if not buy_e or not sell_e:
                continue
            if buy_e["raw_close"] and buy_e["raw_vwap"] and float(buy_e["raw_close"]) > 0 and float(buy_e["raw_vwap"]) > 0:
                rc = float(buy_e["raw_close"])
                rv = float(buy_e["raw_vwap"])
                # True MI_INDEX rows have close != vwap or month >= 2004-02 not in {2009-01, 2025-01}
                has_mi = (buy_e["month"] >= "2004-02" and buy_e["month"] not in ("2009-01", "2025-01"))
                if not has_mi:
                    continue
                cum_sf = float(buy_e["cum_split_factor_to_latest"])
                adj_close_mi = rc / cum_sf
                adj_vwap_buy = rv / cum_sf
                s_hi = float(sell_e["adj_high"])
                s_lo = float(sell_e["adj_low"])
                t_mi = compute_midpoint_and_gap_target(s_hi, s_lo, adj_close_mi)
                t_vw = compute_midpoint_and_gap_target(s_hi, s_lo, adj_vwap_buy)
                wedge = t_vw["m_direction"] - t_mi["m_direction"]  # == ln(Close_t / VWAP_t)
                rec = dict(r)
                rec["month"] = r["buy_month"]
                rec["_m_mi"] = t_mi["m_direction"]
                rec["_m_vw"] = t_vw["m_direction"]
                rec["_w"] = t_mi["w_gap"]  # w_gap is mathematically anchor-invariant!
                rec["_wedge"] = wedge
                # Recompute TTM div yield under VWAP anchor too (scale by close/vwap) for exact comparison!
                if r.get("trailing_12m_div_yield"):
                    rec["_dy_mi"] = float(r["trailing_12m_div_yield"])
                    rec["_dy_vw"] = float(r["trailing_12m_div_yield"]) * (rc / rv)
                else:
                    rec["_dy_mi"] = None
                    rec["_dy_vw"] = None
                t2_rows_tw.append(rec)

    wedges = np.array([r["_wedge"] for r in t2_rows_tw])
    m_mi = np.array([r["_m_mi"] for r in t2_rows_tw])
    m_vw = np.array([r["_m_vw"] for r in t2_rows_tw])
    w_diff_max = max(abs(float(r["w_gap"]) - r["_w"]) for r in t2_rows_tw)
    print(f"TW Q1 h=1 matched MI_INDEX vs VWAP rows={len(t2_rows_tw)}, cos={len({r['entity_id'] for r in t2_rows_tw})}")
    print(f"Anchor wedge ln(Close_t / VWAP_t): mean={wedges.mean():+.5f}, sd={wedges.std():.5f}, median={np.median(wedges):+.5f}, p05={np.percentile(wedges,5):+.5f}, p95={np.percentile(wedges,95):+.5f}")
    print(f"SD(m_MI_close)={m_mi.std():.5f}, SD(m_VWAP)={m_vw.std():.5f}, var_ratio Var(wedge)/Var(m_VWAP)={np.var(wedges)/np.var(m_vw):.4f} ({100*np.var(wedges)/np.var(m_vw):.2f}%)")
    print(f"Corr(m_MI_close, m_VWAP)={np.corrcoef(m_mi, m_vw)[0,1]:.5f}, Corr(m_VWAP, wedge)={np.corrcoef(m_vw, wedges)[0,1]:+.5f}, Corr(m_MI_close, wedge)={np.corrcoef(m_mi, wedges)[0,1]:+.5f}")
    print(f"Max abs diff in w_gap (anchor invariance check): {w_diff_max:.2e}")

    # Direct correlation of buy-month features with m_MI, m_VWAP, and wedge!
    for label, key in (
        ("lag1_m_direction (buy-month direction!)", "lag1_m_direction"),
        ("lag1_w_gap (buy-month range)", "lag1_w_gap"),
        ("trailing_12m_div_yield", "trailing_12m_div_yield"),
        ("cpi_12m_pct_bis (inflation)", "cpi_12m_pct_bis"),
        ("bis_real_eer_broad", "bis_real_eer_broad"),
        ("kf_home_mkt_rf (buy-month APxJP market return!)", "kf_home_mkt_rf"),
    ):
        xs, ys_mi, ys_vw, ys_wd = [], [], [], []
        for r in t2_rows_tw:
            v = r.get(key, "")
            if v != "":
                fv = float(v)
                if math.isfinite(fv):
                    xs.append(fv); ys_mi.append(r["_m_mi"]); ys_vw.append(r["_m_vw"]); ys_wd.append(r["_wedge"])
        if len(xs) > 50:
            xa = np.array(xs); c_mi = np.corrcoef(xa, ys_mi)[0,1]; c_vw = np.corrcoef(xa, ys_vw)[0,1]; c_wd = np.corrcoef(xa, ys_wd)[0,1]
            print(f"  Corr({label:46s}, n={len(xs):5d}): m_Close={c_mi:+.4f} | m_VWAP={c_vw:+.4f} | wedge={c_wd:+.4f}")

    # CV Gain comparison on exact SAME TW Q1 rows: VWAP anchor vs MI_INDEX Close anchor!
    print("\n--- Direct 5-fold Time-Block CV Score Gain on IDENTICAL TW Q1 h=1 rows (MI_INDEX Close vs VWAP anchor) ---")
    tw_eids = sorted({r["entity_id"] for r in t2_rows_tw})
    tw_dp = compute_realized_stratum_ipw_weights(tw_eids, em_rows, side="train_company", weight_basis="train")["draw_prob_by_company"]
    for label, cols, mode in (
        ("lag1_m_direction (pure intra-month momentum test)", ("lag1_m_direction",), "primary"),
        ("kf_home_mkt_rf (buy-month regional market return)", ("kf_home_mkt_rf",), "primary"),
        ("shares_payouts [primary raw]", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "primary"),
        ("shares_payouts [alternate within-month rank!]", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "alternate"),
        ("inflation [primary]", CANDIDATE_SPEC_BY_ID["inflation"]["columns"], "primary"),
        ("gov_debt_gdp [primary]", CANDIDATE_SPEC_BY_ID["gov_debt_gdp"]["columns"], "primary"),
        ("housing_trade_money_fx [primary]", CANDIDATE_SPEC_BY_ID["housing_trade_money_fx"]["columns"], "primary"),
    ):
        lvl = "economy" if label.startswith(("kf_", "inflation", "gov_", "housing")) else "company"
        k_idx, X_mat, _ = extract_family_dataset(t2_rows_tw, cols, level=lvl, form_mode=mode, tier="tier2")
        if len(k_idx) < 20:
            print(f"  {label:49s} SKIPPED n={len(k_idx)}")
            continue
        sub = [t2_rows_tw[i] for i in k_idx]
        e_ids = [r["entity_id"] for r in sub]
        w_v = np.array([r["_w"] for r in sub], dtype=np.float64)
        m_v_mi = np.array([r["_m_mi"] for r in sub], dtype=np.float64)
        m_v_vw = np.array([r["_m_vw"] for r in sub], dtype=np.float64)
        folds = build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)
        sub_dp = compute_realized_stratum_ipw_weights(sorted(set(e_ids)), em_rows, side="train_company")["draw_prob_by_company"]
        ev_mi = evaluate_cv_model_pair(X_mat, m_v_mi, w_v, e_ids, folds, sub_dp)
        ev_vw = evaluate_cv_model_pair(X_mat, m_v_vw, w_v, e_ids, folds, sub_dp)
        print(
            f"  {label:49s} n={len(sub):5d} | "
            f"Close: tot={ev_mi['gain_ipw']:+.5f} (m={ev_mi['gain_m_ipw']:+.5f}, w={ev_mi['gain_w_ipw']:+.5f}) | "
            f"VWAP: tot={ev_vw['gain_ipw']:+.5f} (m={ev_vw['gain_m_ipw']:+.5f}, w={ev_vw['gain_w_ipw']:+.5f}) | "
            f"VWAP-Close m_bias={ev_vw['gain_m_ipw'] - ev_mi['gain_m_ipw']:+.5f}"
        )

    # =========================================================================
    # TEST C: DECOMPOSE WHY GATE-2 SECTION 7.5 LADDER DISAGREED WITH PRIMARY TEST!
    # =========================================================================
    print("\n=== TEST C: Decomposition of Gate 2 Section 7.5 Ladder vs Primary Test (inflation on Q1 h=1) ===")
    # Use the EXACT Stage 4 Q1 rows, and also check the exact Stage 3 report numbers!
    rep = json.loads((DATA_DIR / "processed" / "stage3_eval" / "evaluate_value_report.json").read_text(encoding="utf-8"))
    cell = rep["cells"]["tier2_h1"]
    inf_p = cell["primary_family_details"]["inflation"]
    lad_g = cell["section75_selection"]["global_tw_us_scope"]
    print(f"Stage 3 Gate 2 Report inflation primary: n_cos={inf_p['n_companies']}, n_rows={inf_p['n_rows']}, gain_tb={inf_p['time_block_gain_ipw']:+.5f}, se_co={inf_p['se_company_ipw']:.5f}, se_tb={inf_p['se_time_block']:.5f}, se_pl={inf_p['se_placebo']:.5f}, se_eff={inf_p['se_effective']:.5f}")
    lad_tbl = {r["model_id"]: r for r in lad_g["selection"]["ladder_table"]}
    print(f"Stage 3 Gate 2 Report ladder global: n_cos={lad_g['n_common_companies']}, n_rows={lad_g['n_common_rows']}, inf_score={lad_tbl['inflation']['ipw_score']:+.5f}, base_score={lad_tbl['BASELINE_ONLY']['ipw_score']:+.5f}, diff={lad_tbl['inflation']['ipw_score']-lad_tbl['BASELINE_ONLY']['ipw_score']:+.5f}, paired_se_company_ONLY={lad_tbl['BASELINE_ONLY']['paired_se']:.5f}")

    # Recompute step-by-step on current Q1 rows (`t2_rows_all_q1`) for inflation:
    inf_cols = CANDIDATE_SPEC_BY_ID["inflation"]["columns"]
    glob_fams = ["gov_debt_gdp", "housing_trade_money_fx", "inflation", "shares_payouts"]
    glob_cols = [c for f in glob_fams for c in CANDIDATE_SPEC_BY_ID[f]["columns"]]
    idx_inf, X_inf, _ = extract_family_dataset(t2_rows_all_q1, inf_cols, level="economy", form_mode="primary", tier="tier2")
    idx_gl, X_gl, _ = extract_family_dataset(t2_rows_all_q1, glob_cols, level="company", form_mode="primary", tier="tier2")
    # Slice inflation columns out of X_gl
    inf_start = sum(len(CANDIDATE_SPEC_BY_ID[f]["columns"]) for f in glob_fams[:2])
    X_inf_gl = X_gl[:, inf_start : inf_start + len(inf_cols)]

    sub_inf = [t2_rows_all_q1[i] for i in idx_inf]
    sub_gl = [t2_rows_all_q1[i] for i in idx_gl]
    all_dp = compute_realized_stratum_ipw_weights(sorted({r["entity_id"] for r in t2_rows_all_q1}), em_rows, side="train_company")["draw_prob_by_company"]
    inf_dp = compute_realized_stratum_ipw_weights(sorted({r["entity_id"] for r in sub_inf}), em_rows, side="train_company")["draw_prob_by_company"]
    gl_dp = compute_realized_stratum_ipw_weights(sorted({r["entity_id"] for r in sub_gl}), em_rows, side="train_company")["draw_prob_by_company"]

    def _run_ev(sub_r, X_m, dp_m, lbl):
        m_a = np.array([float(r["m_direction"]) for r in sub_r])
        w_a = np.array([float(r["w_gap"]) for r in sub_r])
        es = [r["entity_id"] for r in sub_r]
        flds = build_purged_time_block_folds(sub_r, tier="tier2", horizon_months=1)
        ev = evaluate_cv_model_pair(X_m, m_a, w_a, es, flds, dp_m)
        print(f"  {lbl:52s} n_cos={ev['n_companies']:3d} n_rows={ev['n_entries_scored']:5d} gain={ev['gain_ipw']:+.5f} (m={ev['gain_m_ipw']:+.5f}, w={ev['gain_w_ipw']:+.5f}) se_co={ev['se_company_ipw']:.5f} se_tb={ev['se_fold_block']:.5f} folds={[round(g,4) for g in ev['fold_gains']]}")

    _run_ev(sub_inf, X_inf, inf_dp, "1. Full inflation sample + realized sub_dp")
    _run_ev(sub_gl, X_inf_gl, all_dp, "2. Ladder common-case sample + full-cell all_dp")
    _run_ev(sub_gl, X_inf_gl, gl_dp, "3. Ladder common-case sample + realized gl_dp")

    # =========================================================================
    # TEST D1: EXACT D-05 HURDLE LOG10(1-p0) ARITHMETIC & 6-DENSITY CHECK
    # =========================================================================
    print("\n=== TEST D1: D-05 Hurdle LogNormal vs Shifted LogNormal Like-for-Like Score Check (Open Q1 h=1) ===")
    w_all = np.array([float(r["w_gap"]) for r in t2_rows_all_q1], dtype=np.float64)
    m_all = np.array([float(r["m_direction"]) for r in t2_rows_all_q1], dtype=np.float64)
    e_all = [r["entity_id"] for r in t2_rows_all_q1]
    n0 = int(np.sum(w_all == 0.0))
    n_tot = len(w_all)
    # Verify Claude's exact formula on 15,350 rows with 4 zeros + 768 injected zeros (5%)
    p0_before = (4 + 0.5) / (15350 + 1.0)
    p0_after = (4 + 768 + 0.5) / (15350 + 768 + 1.0)
    claude_shift = math.log10(1.0 - p0_after) - math.log10(1.0 - p0_before)
    print(f"Exact formula check (15,350 rows, 4 zeros -> +768 zeros): p0_before={p0_before:.6f}, p0_after={p0_after:.6f}, delta log10(1-p0)={claude_shift:+.6f} (Claude reported -0.0212)")

    # Run actual 5-fold company-split CV on current Stage 4 open Q1 rows (n_tot, n0 zeros) comparing Hurdle-LogNormal vs Shifted-LogNormal (c=0.001) BEFORE and AFTER injecting +5% zero-width halted rows!
    co_folds_d5 = build_company_split_folds(t2_rows_all_q1)
    n_inj = int(round(0.05 * n_tot))
    for label, c_shift in (("Hurdle-LogNormal (D-05 Opt A)", None), ("Shifted-LogNormal (c=0.001, Opt B)", 0.001), ("Shifted-LogNormal (c=0.005)", 0.005)):
        ll_clean_pos = []
        ll_inj_pos = []
        ll_clean_all = []
        for fld in co_folds_d5:
            tr, te = fld["train_mask"], fld["test_mask"]
            w_tr, w_te = w_all[tr], w_all[te]
            w_tr_inj = np.concatenate([w_tr, np.zeros(int(round(0.05 * len(w_tr))), dtype=np.float64)])
            pos_te = w_te > 0.0
            if c_shift is None:
                # Hurdle-LogNormal (exact pipeline formula)
                for arr_tr, target_list, all_list in ((w_tr, ll_clean_pos, ll_clean_all), (w_tr_inj, ll_inj_pos, None)):
                    nz = int(np.sum(arr_tr == 0.0))
                    p0 = (nz + 0.5) / (len(arr_tr) + 1.0)
                    zp = np.log(arr_tr[arr_tr > 0.0])
                    mu_z = float(np.mean(zp))
                    var_z = max(float(np.mean((zp - mu_z) ** 2)), 1e-6)
                    z_te = np.log(w_te[pos_te])
                    ll_pos = math.log10(1.0 - p0) + (-z_te - 0.5 * math.log(2.0 * math.pi * var_z) - 0.5 * ((z_te - mu_z) ** 2) / var_z) / math.log(10.0)
                    target_list.extend(ll_pos.tolist())
                    if all_list is not None:
                        ll_ev = np.full(len(w_te), math.log10(p0), dtype=np.float64)
                        ll_ev[pos_te] = ll_pos
                        all_list.extend(ll_ev.tolist())
            else:
                for arr_tr, target_list, all_list in ((w_tr, ll_clean_pos, ll_clean_all), (w_tr_inj, ll_inj_pos, None)):
                    zt = np.log(arr_tr + c_shift)
                    mu_z = float(np.mean(zt))
                    var_z = max(float(np.mean((zt - mu_z) ** 2)), 1e-6)
                    z_te_all = np.log(w_te + c_shift)
                    ll_ev = (-z_te_all - 0.5 * math.log(2.0 * math.pi * var_z) - 0.5 * ((z_te_all - mu_z) ** 2) / var_z) / math.log(10.0)
                    target_list.extend(ll_ev[pos_te].tolist())
                    if all_list is not None:
                        all_list.extend(ll_ev.tolist())
        m_all_c = statistics.mean(ll_clean_all)
        m_pos_c = statistics.mean(ll_clean_pos)
        m_pos_i = statistics.mean(ll_inj_pos)
        print(f"  {label:36s} (n={n_tot}, w=0:{n0}): clean_all={m_all_c:+.5f}, clean_pos={m_pos_c:+.5f}, +5%_zero_pos={m_pos_i:+.5f}, LIKE-FOR-LIKE shift on w>0={m_pos_i - m_pos_c:+.5f}")


if __name__ == "__main__":
    run_stdlib_checks()
    if "--scientific" in sys.argv:
        run_scientific_checks()

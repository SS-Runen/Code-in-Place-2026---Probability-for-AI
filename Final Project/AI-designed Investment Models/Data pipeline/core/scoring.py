"""Pure-function G1-19 scoring, invertible (m, w) target decomposition, IPW per-company mean log10 likelihood Score, realized partial-batch IPW weights, exact integer/Fraction BH/BY FDR, cheapest-within-50%-bound winner selection, and log-return percentage-point MAE/RMSE diagnostics.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Section 7.5 and Student Entry 163 finalized G1-19 specifications; hardened on 2026-12-11 following independent audit verification (identical-company-set guard, Plan line 521 exact tie-break order, dynamic realized-sample IPW weights for partial batches, and exact rational BH/BY multiple-testing step).
"""
from fractions import Fraction
import math

Z_50PCT_TWO_SIDED = 0.6744897501960817  # Phi^{-1}(0.75) for 50% paired-difference uncertainty band


def compute_midpoint_and_gap_target(adj_high, adj_low, adj_anchor):
    """Computes the invertible scale-free (m, w) target representation with |det J| = 1 using natural logarithms (ln).

    Definitions (all logs are natural logarithm `math.log` = ln; `adj_*` must be split-adjusted ONLY, never dividend-adjusted):
      y_high = ln(adj_high / adj_anchor)
      y_low  = ln(adj_low  / adj_anchor)
      m      = 0.5 * (y_high + y_low) = 0.5 * ln((adj_high * adj_low) / adj_anchor**2)   [scale-free directional return]
      w      = y_high - y_low         = ln(adj_high / adj_low) >= 0                      [scale-free high-low amplitude / gap]

    Because the linear map (y_high, y_low) -> (m, w) has Jacobian matrix [[0.5, 0.5], [1, -1]]
    whose determinant is -1 (|det J| = 1), any continuous joint density p(y_high, y_low) has the
    EXACT SAME joint log10 likelihood Score as p(m, w), while cleanly decomposing direction (m)
    from scale-, currency-, and split-invariant high-low amplitude (w >= 0). Pure function.
    """
    h, lo, a = float(adj_high), float(adj_low), float(adj_anchor)
    if not (math.isfinite(h) and math.isfinite(lo) and math.isfinite(a)) or h <= 0.0 or lo <= 0.0 or a <= 0.0 or lo > h:
        raise ValueError(f"Invalid positive envelope prices: low={lo}, high={h}, anchor={a}")
    y_high = math.log(h / a)
    y_low = math.log(lo / a)
    m = 0.5 * (y_high + y_low)
    w = y_high - y_low
    return {
        "y_high": y_high,
        "y_low": y_low,
        "m_direction": m,
        "w_gap": w,
        "abs_jacobian_det": 1.0,
        "log_base": "e",
    }


def invert_midpoint_and_gap_target(m_direction, w_gap):
    """Recovers (y_high, y_low) = (m + 0.5*w, m - 0.5*w) from (m_direction, w_gap). Pure function."""
    m, w = float(m_direction), float(w_gap)
    if not (math.isfinite(m) and math.isfinite(w)) or w < -1e-12:
        raise ValueError(f"Invalid finite (m_direction, w_gap) inputs: m={m!r}, w={w!r}")
    w_clamped = max(0.0, w)
    return m + 0.5 * w_clamped, m - 0.5 * w_clamped


def compute_realized_stratum_ipw_weights(
    observed_entity_ids,
    entity_master_rows,
    *,
    side="train_company",
    weight_basis="train",
    feasible_pool_overrides=None,
):
    """Computes realized stratum inclusion probabilities and IPW weights strictly from the companies ACTUALLY observed/scored (fixes partial-batch weight bias S-6 and clarifies N_h/n_h vs R_h/n_h per Section 5.11).

    `weight_basis`:
      - 'train' (default): w_i = R_h / n_obs_h (inverse realized draw probability within the stratum's `side` pool).
      - 'frame':           w_i = N_h / n_obs_h (weights directly to whole-frame stratum size N_h; differs from 'train' by <= 0.52% across the 26 strata due to half-up test rounding).
    `feasible_pool_overrides`: optional `{stratum_id: {"n_side_pool": int, "n_frame_total": int}}` overriding raw master counts when a feasible pre-source-date pool adjustment is explicitly requested.
    Returns realized `draw_prob_by_company`, `ipw_weight_by_company`, covered/missing strata lists, covered frame share, and an explicit scope notice whenever any stratum has zero observed companies. Pure function.
    """
    if weight_basis not in ("train", "frame"):
        raise ValueError(f"weight_basis must be 'train' or 'frame', got {weight_basis!r}")
    obs_set = {str(e) for e in observed_entity_ids}
    if not obs_set:
        raise ValueError("observed_entity_ids must be non-empty")

    by_id = {}
    stratum_side_counts = {}
    stratum_frame_counts = {}
    for row in entity_master_rows:
        eid = str(row["entity_id"])
        sid = str(row["sampling_stratum_id"])
        by_id[eid] = row
        stratum_frame_counts[sid] = stratum_frame_counts.get(sid, 0) + 1
        if row.get("side") == side:
            stratum_side_counts[sid] = stratum_side_counts.get(sid, 0) + 1

    obs_by_stratum = {}
    for eid in sorted(obs_set):
        if eid not in by_id:
            raise ValueError(f"Observed entity_id {eid!r} not found in entity_master_rows")
        row = by_id[eid]
        if row.get("side") != side:
            raise ValueError(f"Observed entity_id {eid!r} has side={row.get('side')!r}, expected {side!r}")
        sid = str(row["sampling_stratum_id"])
        obs_by_stratum.setdefault(sid, []).append(eid)

    all_strata = sorted(stratum_side_counts)
    covered_strata = sorted(obs_by_stratum)
    missing_strata = [s for s in all_strata if s not in obs_by_stratum]

    draw_prob_by_company = {}
    ipw_weight_by_company = {}
    stratum_details = {}
    effective_side_counts = dict(stratum_side_counts)
    effective_frame_counts = dict(stratum_frame_counts)
    overrides = {}
    if feasible_pool_overrides is not None:
        if not isinstance(feasible_pool_overrides, dict):
            raise ValueError(f"feasible_pool_overrides must be a dict, got {type(feasible_pool_overrides).__name__}")
        for sid, ov in feasible_pool_overrides.items():
            if sid not in effective_side_counts:
                raise ValueError(f"Unknown stratum_id in feasible_pool_overrides: {sid!r}")
            if not isinstance(ov, dict):
                raise ValueError(f"Override entry for {sid!r} must be a dict, got {type(ov).__name__}")
            overrides[sid] = ov
            if "n_side_pool" in ov:
                effective_side_counts[sid] = int(ov["n_side_pool"])
            if "n_frame_total" in ov:
                effective_frame_counts[sid] = int(ov["n_frame_total"])

    for sid in covered_strata:
        eids = obs_by_stratum[sid]
        n_obs = len(eids)
        r_h = effective_side_counts[sid]
        n_h = effective_frame_counts[sid]
        if r_h < n_obs or n_h < n_obs:
            raise ValueError(f"Stratum {sid!r} pool override (r_h={r_h}, n_h={n_h}) cannot be below n_observed={n_obs}")
        denom = float(r_h if weight_basis == "train" else n_h)
        p_realized = n_obs / denom
        w_realized = denom / n_obs
        for eid in eids:
            draw_prob_by_company[eid] = p_realized
            ipw_weight_by_company[eid] = w_realized
        stratum_details[sid] = {
            "n_observed": n_obs,
            "n_side_pool": r_h,
            "n_frame_total": n_h,
            "pool_overridden": sid in overrides,
            "realized_draw_prob": p_realized,
            "realized_ipw_weight": w_realized,
        }

    total_side = sum(effective_side_counts.values())
    covered_side = sum(effective_side_counts[s] for s in covered_strata)
    total_frame = sum(effective_frame_counts.values())
    covered_frame = sum(effective_frame_counts[s] for s in covered_strata)
    is_partial = len(missing_strata) > 0
    scope_statement = (
        f"Partial-frame estimate covering {len(covered_strata)}/{len(all_strata)} strata "
        f"({covered_side}/{total_side} {side} entities; {len(missing_strata)} strata unobserved and excluded from numerator/denominator)."
        if is_partial
        else f"Full-frame coverage across all {len(all_strata)} strata ({covered_side}/{total_side} {side} entities)."
    )
    return {
        "weight_basis": weight_basis,
        "side": side,
        "n_observed_companies": len(obs_set),
        "covered_strata": covered_strata,
        "missing_strata": missing_strata,
        "covered_side_entities": covered_side,
        "total_side_entities": total_side,
        "covered_frame_entities": covered_frame,
        "total_frame_entities": total_frame,
        "is_partial_frame": is_partial,
        "scope_statement": scope_statement,
        "draw_prob_by_company": draw_prob_by_company,
        "ipw_weight_by_company": ipw_weight_by_company,
        "stratum_details": stratum_details,
    }


def compute_ipw_company_mean_score(entry_log10_scores_by_company, draw_prob_by_company):
    """Computes IPW per-company mean log10 likelihood Score.

    Step 1: Within each company i, average entry log10 likelihood scores over observed months: s_i = mean_t(score_{i,t}).
    Step 2: Weight company means by inverse draw probability w_i = 1 / draw_prob_i:
            Score_IPW = sum_i(w_i * s_i) / sum_i(w_i).
    Also computes the Kish effective company count n_eff = (sum w_i)^2 / sum(w_i^2) (distinct from correlation design-effect n_eff) and equal-per-company mean.
    Pure function.
    """
    company_means = {}
    weights = {}
    for cid in sorted(entry_log10_scores_by_company):
        scores = entry_log10_scores_by_company[cid]
        if not scores:
            continue
        p = float(draw_prob_by_company[cid])
        if not math.isfinite(p) or p <= 0.0 or p > 1.0:
            raise ValueError(f"Invalid draw probability {p!r} for company {cid!r}")
        s_vals = [float(x) for x in scores]
        if not all(math.isfinite(x) for x in s_vals):
            raise ValueError(f"Non-finite log10 score for company {cid!r}")
        company_means[cid] = math.fsum(s_vals) / len(s_vals)
        weights[cid] = 1.0 / p
    if not company_means:
        raise ValueError("No scored companies provided")
    ordered_ids = sorted(company_means)
    w_sum = math.fsum(weights[c] for c in ordered_ids)
    w_sq_sum = math.fsum(weights[c] * weights[c] for c in ordered_ids)
    ipw_score = math.fsum(weights[c] * company_means[c] for c in ordered_ids) / w_sum
    equal_company_score = math.fsum(company_means[c] for c in ordered_ids) / len(ordered_ids)
    n_eff_kish = (w_sum * w_sum) / w_sq_sum
    return {
        "ipw_company_mean_score": ipw_score,
        "equal_company_mean_score": equal_company_score,
        "n_companies": len(company_means),
        "n_eff": n_eff_kish,
        "n_eff_kish": n_eff_kish,
        "company_means": company_means,
    }


def compute_paired_score_difference_se(company_means_candidate, company_means_best, draw_prob_by_company, *, require_identical_sets=True):
    """Computes IPW paired difference d = Score(candidate) - Score(best) and its company-clustered IPW standard error SE(d).

    Using identical company sets C (enforced by default via `require_identical_sets=True`):
      d_i = s_{cand,i} - s_{best,i}
      w_i = 1 / draw_prob_i,  W = sum_i w_i
      d_hat = sum_i (w_i * d_i) / W
      SE(d_hat) = sqrt( (n / (n - 1)) * sum_i (w_i / W)^2 * (d_i - d_hat)^2 )
    Pure function.
    """
    set_cand = set(company_means_candidate)
    set_best = set(company_means_best)
    if require_identical_sets and set_cand != set_best:
        only_cand = len(set_cand - set_best)
        only_best = len(set_best - set_cand)
        raise ValueError(
            f"Candidate and best models must be scored on identical company sets "
            f"(candidate-only={only_cand}, best-only={only_best}, shared={len(set_cand & set_best)})"
        )
    common = sorted(set_cand & set_best)
    n = len(common)
    if n < 2:
        raise ValueError(f"Need at least 2 common companies for paired SE, got {n}")
    diffs = [float(company_means_candidate[c]) - float(company_means_best[c]) for c in common]
    if not all(math.isfinite(d) for d in diffs):
        raise ValueError("Non-finite company mean score in compute_paired_score_difference_se")
    probs = [float(draw_prob_by_company[c]) for c in common]
    if not all(math.isfinite(p) and 0.0 < p <= 1.0 for p in probs):
        raise ValueError("Invalid draw probability in compute_paired_score_difference_se")
    weights = [1.0 / p for p in probs]
    w_sum = math.fsum(weights)
    d_hat = math.fsum(w * d for w, d in zip(weights, diffs)) / w_sum
    var_hat = (n / (n - 1.0)) * math.fsum(((w / w_sum) ** 2) * ((d - d_hat) ** 2) for w, d in zip(weights, diffs))
    return {"paired_diff": d_hat, "paired_se": math.sqrt(max(0.0, var_hat)), "n_common_companies": n}


def compute_paired_time_block_se(fold_scores_candidate, fold_scores_best):
    """Computes across-fold paired standard error across >= 2 time blocks: sqrt((1 / (K * (K - 1))) * sum((d_k - d_bar)^2)). Pure function."""
    cand_f = [float(x) for x in fold_scores_candidate]
    best_f = [float(x) for x in fold_scores_best]
    if not (all(math.isfinite(x) for x in cand_f) and all(math.isfinite(x) for x in best_f)):
        raise ValueError("Non-finite fold score in compute_paired_time_block_se")
    if len(cand_f) != len(best_f):
        raise ValueError(f"fold_scores length mismatch: {len(cand_f)} vs {len(best_f)}")
    k = len(cand_f)
    if k < 2:
        raise ValueError(f"Need at least 2 time-block folds for paired time-block SE, got {k}")
    diffs = [a - b for a, b in zip(cand_f, best_f)]
    d_bar = math.fsum(diffs) / k
    var_block = math.fsum((d - d_bar) ** 2 for d in diffs) / (k - 1)
    return {
        "paired_diff": d_bar,
        "paired_se_time_block": math.sqrt(max(0.0, var_block) / k),
        "n_blocks": k,
    }


def exact_placebo_p_le(exceedances_b, n_copies, numerator, denominator):
    """Evaluates (b + 1) / (N + 1) <= numerator / denominator strictly in exact rational Fractions. Pure function."""
    if int(n_copies) < 1 or int(denominator) < 1:
        raise ValueError(f"n_copies and denominator must be >= 1, got {n_copies}, {denominator}")
    return Fraction(int(exceedances_b) + 1, int(n_copies) + 1) <= Fraction(int(numerator), int(denominator))


def select_winner_cheapest_within_50pct_bound(
    candidate_records,
    draw_prob_by_company,
    z_bound=Z_50PCT_TWO_SIDED,
    *,
    use_time_block_se_floor=False,
):
    """Selects the winning model using the G1-19 cheapest-within-50%-bound ladder rule AND returns the strictly-highest-Score diagnostic separately.

    Each item in `candidate_records` is a dict with:
      - `model_id` (str)
      - `cost_rank` (float/int; lower is cheaper/simpler, e.g., collection cost / parameter count)
      - `company_means` (dict[entity_id -> mean log10 likelihood Score])
      - `n_families` (optional int, default 0; used as Plan line 521 exact-tie breaker after `cost_rank` and before alphabetical `model_id`)
      - `fold_ipw_scores` (optional list[float]; required when `use_time_block_se_floor=True` on economy-containing candidate sets so `paired_se = max(paired_se_company, paired_se_time_block)`)

    Enforces G1-19 identical-company-set invariant across ALL candidates (raises ValueError if any candidate's company set differs).
    Exact-tie precedence (Version 4 Section 7.5 line 521):
      - Selecting `best`: highest full-precision IPW Score -> lowest `cost_rank` -> fewest `n_families` -> alphabetical `model_id` (A before Z).
      - Selecting `winner` inside the 50% paired-difference tie band: lowest `cost_rank` -> fewest `n_families` -> highest IPW Score -> alphabetical `model_id`.
    Pure function.
    """
    if not candidate_records:
        raise ValueError("candidate_records must be non-empty")

    ref_company_set = set(candidate_records[0]["company_means"])
    if not ref_company_set:
        raise ValueError("company_means must be non-empty for every candidate")
    if len(candidate_records) >= 2 and len(ref_company_set) < 2:
        raise ValueError(f"Need at least 2 common companies to compare multiple candidates, got {len(ref_company_set)}")
    for idx, rec in enumerate(candidate_records[1:], start=1):
        cset = set(rec["company_means"])
        if cset != ref_company_set:
            raise ValueError(
                f"All candidates must be scored on identical company sets: candidate[{idx}] ({rec.get('model_id')!r}) "
                f"differs from candidate[0] ({candidate_records[0].get('model_id')!r}) "
                f"(shared={len(cset & ref_company_set)}, cand0_only={len(ref_company_set - cset)}, cand{idx}_only={len(cset - ref_company_set)})"
            )

    z_bound_f = float(z_bound)
    if not math.isfinite(z_bound_f) or z_bound_f < 0.0:
        raise ValueError(f"Invalid z_bound: {z_bound!r}")
    ref_company_ids = sorted(ref_company_set)
    ref_probs = [float(draw_prob_by_company[c]) for c in ref_company_ids]
    if not all(math.isfinite(p) and 0.0 < p <= 1.0 for p in ref_probs):
        raise ValueError("Invalid draw probability in select_winner_cheapest_within_50pct_bound")
    ref_weights = [1.0 / p for p in ref_probs]
    ref_w_sum = math.fsum(ref_weights)
    scored = []
    for rec in candidate_records:
        cmeans = rec["company_means"]
        cost_f = float(rec["cost_rank"])
        if not math.isfinite(cost_f):
            raise ValueError(f"Non-finite cost_rank for {rec.get('model_id')!r}")
        c_vals = [float(cmeans[c]) for c in ref_company_ids]
        if not all(math.isfinite(v) for v in c_vals):
            raise ValueError(f"Non-finite company mean score for {rec.get('model_id')!r}")
        fold_sc = [float(x) for x in rec.get("fold_ipw_scores", [])]
        if not all(math.isfinite(x) for x in fold_sc):
            raise ValueError(f"Non-finite fold_ipw_scores for {rec.get('model_id')!r}")
        ipw_score = math.fsum(w * v for w, v in zip(ref_weights, c_vals)) / ref_w_sum
        scored.append({
            "model_id": str(rec["model_id"]),
            "cost_rank": cost_f,
            "n_families": int(rec.get("n_families", 0)),
            "ipw_score": ipw_score,
            "company_means": cmeans,
            "fold_ipw_scores": fold_sc,
        })

    # Step 1: Strictly highest mean log10 likelihood Score (diagnostic only; Plan line 521 tie order: lowest cost -> fewest families -> alphabetical A..Z)
    best = min(scored, key=lambda r: (-r["ipw_score"], r["cost_rank"], r["n_families"], r["model_id"]))

    # Step 2-3: Evaluate 50% paired-difference tie band against `best` on identical company set
    ladder_rows = []
    tied = []
    for rec in scored:
        if rec["model_id"] == best["model_id"]:
            d_hat, se_co, se_tb, se_hat, inside = 0.0, 0.0, (0.0 if use_time_block_se_floor else None), 0.0, True
        else:
            pair = compute_paired_score_difference_se(
                rec["company_means"], best["company_means"], draw_prob_by_company, require_identical_sets=True
            )
            d_hat, se_co = pair["paired_diff"], pair["paired_se"]
            se_tb = None
            if use_time_block_se_floor:
                if len(rec["fold_ipw_scores"]) < 2 or len(best["fold_ipw_scores"]) < 2:
                    raise ValueError(
                        f"use_time_block_se_floor=True requires >= 2 fold_ipw_scores for {rec['model_id']!r} and {best['model_id']!r}"
                    )
                if len(best["fold_ipw_scores"]) != len(rec["fold_ipw_scores"]):
                    raise ValueError(
                        f"use_time_block_se_floor=True fold_ipw_scores length mismatch for {rec['model_id']!r} ({len(rec['fold_ipw_scores'])}) vs {best['model_id']!r} ({len(best['fold_ipw_scores'])})"
                    )
                se_tb = compute_paired_time_block_se(rec["fold_ipw_scores"], best["fold_ipw_scores"])["paired_se_time_block"]
                se_hat = max(se_co, se_tb)
            else:
                se_hat = se_co
            inside = abs(d_hat) <= float(z_bound) * se_hat
        row = {
            "model_id": rec["model_id"],
            "cost_rank": rec["cost_rank"],
            "n_families": rec["n_families"],
            "ipw_score": rec["ipw_score"],
            "paired_diff_vs_best": d_hat,
            "paired_se_company": se_co,
            "paired_se_time_block": se_tb,
            "paired_se": se_hat,
            "bound_50pct": float(z_bound) * se_hat,
            "inside_50pct_tie_band": inside,
        }
        ladder_rows.append(row)
        if inside:
            tied.append(row)

    # Step 4: Winner = cheapest inside the 50% tie band (ties broken by fewest families -> highest Score -> alphabetical)
    winner = min(tied, key=lambda r: (r["cost_rank"], r["n_families"], -r["ipw_score"], r["model_id"]))
    return {
        "winner_selection_rule": "cheapest_within_50pct_bound_ladder",
        "use_time_block_se_floor": bool(use_time_block_se_floor),
        "winner_model_id": winner["model_id"],
        "winner_ipw_score": winner["ipw_score"],
        "winner_cost_rank": winner["cost_rank"],
        "winner_n_families": winner["n_families"],
        "diagnostic_strictly_highest_model_id": best["model_id"],
        "diagnostic_strictly_highest_ipw_score": best["ipw_score"],
        "winner_differs_from_strictly_highest": winner["model_id"] != best["model_id"],
        "n_common_companies": len(ref_company_set),
        "z_bound": float(z_bound),
        "ladder_table": ladder_rows,
    }


def evaluate_bh_fdr_exact(exceedance_counts_by_test, n_placebo_copies, *, fdr_level_text="0.10", dependence_mode="bh"):
    """Exact rational/integer Benjamini-Hochberg ('bh') or Benjamini-Yekutieli ('by') step-up procedure over placebo p-values (b_i + 1) / (N_i + 1).

    `n_placebo_copies` may be either a single positive integer (shared across all tests) or a mapping `{test_id: int}` (supporting two-step placebo schedules where early-stopped tests use N1=200 and expanded tests use N_total).
    Eliminates all IEEE-754 floating-point tie failures (where double precision misjudges 80/5,340 exact ties at N_total = 10*m - 1) by comparing exact `Fraction` inequalities:
      Fraction(b_i + 1, N_i + 1) <= Fraction(rank, m) * Fraction(fdr_level_text) / harmonic_divisor
    where `harmonic_divisor = Fraction(1)` for 'bh' (assumes independence/PRDS) and `sum(Fraction(1, j) for j in 1..m)` for 'by' (valid under arbitrary dependence). Pure function.
    """
    if not exceedance_counts_by_test:
        raise ValueError("exceedance_counts_by_test must be non-empty")
    per_test_n = isinstance(n_placebo_copies, dict)
    if not per_test_n:
        n_copies_shared = int(n_placebo_copies)
        if n_copies_shared < 1:
            raise ValueError(f"n_placebo_copies must be >= 1, got {n_copies_shared}")
    if dependence_mode not in ("bh", "by"):
        raise ValueError(f"dependence_mode must be 'bh' or 'by', got {dependence_mode!r}")

    q_frac = Fraction(str(fdr_level_text))
    if q_frac <= 0 or q_frac > 1:
        raise ValueError(f"fdr_level_text must lie in (0, 1], got {fdr_level_text!r}")

    items = []
    n_used_by_test = {}
    for test_id, b_raw in exceedance_counts_by_test.items():
        if per_test_n:
            if test_id not in n_placebo_copies:
                raise ValueError(f"Missing n_placebo_copies entry for test_id {test_id!r}")
            n_i = int(n_placebo_copies[test_id])
            if n_i < 1:
                raise ValueError(f"n_placebo_copies[{test_id!r}] must be >= 1, got {n_i}")
        else:
            n_i = n_copies_shared
        b = int(b_raw)
        if b < 0 or b > n_i:
            raise ValueError(f"Exceedance count for {test_id!r} must lie in [0, {n_i}], got {b}")
        p_frac = Fraction(b + 1, n_i + 1)
        items.append((p_frac, str(test_id), b, n_i))
        n_used_by_test[str(test_id)] = n_i

    m = len(items)
    items.sort(key=lambda t: (t[0], t[1]))
    harmonic_divisor = Fraction(1) if dependence_mode == "bh" else sum(Fraction(1, j) for j in range(1, m + 1))

    max_passing_rank = 0
    rows = []
    for rank, (p_frac, test_id, b, n_i) in enumerate(items, start=1):
        thresh_frac = Fraction(rank, m) * q_frac / harmonic_divisor
        at_or_below = p_frac <= thresh_frac
        if at_or_below:
            max_passing_rank = rank
        rows.append({
            "test_id": test_id,
            "rank": rank,
            "exceedance_count_b": b,
            "n_placebo_copies": n_i,
            "p_value_exact": f"{p_frac.numerator}/{p_frac.denominator}",
            "p_value_float": float(p_frac),
            "threshold_exact": f"{thresh_frac.numerator}/{thresh_frac.denominator}",
            "threshold_float": float(thresh_frac),
            "p_le_threshold_exact": at_or_below,
        })

    for row in rows:
        row["rejected_step_up"] = row["rank"] <= max_passing_rank

    return {
        "dependence_mode": dependence_mode,
        "fdr_level_text": str(fdr_level_text),
        "n_tests_m": m,
        "n_placebo_copies": (n_used_by_test if per_test_n else n_copies_shared),
        "harmonic_divisor_float": float(harmonic_divisor),
        "max_passing_rank": max_passing_rank,
        "n_rejected": max_passing_rank,
        "rejected_test_ids": [r["test_id"] for r in rows if r["rejected_step_up"]],
        "rows": rows,
    }


def compute_log_return_mae_rmse_pct(predicted_values, actual_values):
    """Computes diagnostic plain MAE and RMSE in log-return percentage points (100 * |pred - actual|). Pure function."""
    preds = [float(x) for x in predicted_values]
    acts = [float(x) for x in actual_values]
    if len(preds) != len(acts) or not preds:
        raise ValueError("predicted_values and actual_values must be equal non-empty sequences")
    if not (all(math.isfinite(p) for p in preds) and all(math.isfinite(a) for a in acts)):
        raise ValueError("Non-finite prediction or actual value in compute_log_return_mae_rmse_pct")
    abs_errs = [abs(p - a) * 100.0 for p, a in zip(preds, acts)]
    sq_errs = [((p - a) * 100.0) ** 2 for p, a in zip(preds, acts)]
    return {
        "n_entries": len(preds),
        "mae_log_return_pct_pts": math.fsum(abs_errs) / len(abs_errs),
        "rmse_log_return_pct_pts": math.sqrt(math.fsum(sq_errs) / len(sq_errs)),
    }

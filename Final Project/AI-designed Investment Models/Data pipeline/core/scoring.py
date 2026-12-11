"""Pure-function G1-19 scoring, invertible (m, w) target decomposition, IPW per-company mean log10 likelihood Score, cheapest-within-50%-bound winner selection, and log-return percentage-point MAE/RMSE diagnostics.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Section 7.5 and Student Entry 163 finalized G1-19 specifications.
"""
import math

Z_50PCT_TWO_SIDED = 0.6744897501960817  # Phi^{-1}(0.75) for 50% paired-difference uncertainty band


def compute_midpoint_and_gap_target(adj_high, adj_low, adj_anchor):
    """Computes the invertible scale-free (m, w) target representation with |det J| = 1.

    Definitions:
      y_high = log(adj_high / adj_anchor)
      y_low  = log(adj_low  / adj_anchor)
      m      = 0.5 * (y_high + y_low) = 0.5 * log((adj_high * adj_low) / adj_anchor**2)   [scale-free directional return]
      w      = y_high - y_low         = log(adj_high / adj_low) >= 0                      [scale-free high-low amplitude / gap]

    Because the linear map (y_high, y_low) -> (m, w) has Jacobian matrix [[0.5, 0.5], [1, -1]]
    whose determinant is -1 (|det J| = 1), any continuous joint density p(y_high, y_low) has the
    EXACT SAME joint log10 likelihood Score as p(m, w), while cleanly decomposing direction (m)
    from scale-, currency-, and split-invariant high-low amplitude (w). Pure function.
    """
    h, lo, a = float(adj_high), float(adj_low), float(adj_anchor)
    if h <= 0.0 or lo <= 0.0 or a <= 0.0 or lo > h:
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
    }


def invert_midpoint_and_gap_target(m_direction, w_gap):
    """Recovers (y_high, y_low) = (m + 0.5*w, m - 0.5*w) from (m_direction, w_gap). Pure function."""
    m, w = float(m_direction), float(w_gap)
    if w < -1e-12:
        raise ValueError(f"w_gap must be non-negative, got {w!r}")
    w_clamped = max(0.0, w)
    return m + 0.5 * w_clamped, m - 0.5 * w_clamped


def compute_ipw_company_mean_score(entry_log10_scores_by_company, draw_prob_by_company):
    """Computes IPW per-company mean log10 likelihood Score.

    Step 1: Within each company i, average entry log10 likelihood scores over observed months: s_i = mean_t(score_{i,t}).
    Step 2: Weight company means by inverse draw probability w_i = 1 / draw_prob_i:
            Score_IPW = sum_i(w_i * s_i) / sum_i(w_i).
    Also computes the Kish effective company count n_eff = (sum w_i)^2 / sum(w_i^2) and equal-per-company mean.
    Pure function.
    """
    company_means = {}
    weights = {}
    for cid, scores in entry_log10_scores_by_company.items():
        if not scores:
            continue
        p = float(draw_prob_by_company[cid])
        if p <= 0.0 or p > 1.0:
            raise ValueError(f"Invalid draw probability {p!r} for company {cid!r}")
        company_means[cid] = sum(float(x) for x in scores) / len(scores)
        weights[cid] = 1.0 / p
    if not company_means:
        raise ValueError("No scored companies provided")
    w_sum = sum(weights.values())
    w_sq_sum = sum(w * w for w in weights.values())
    ipw_score = sum(weights[c] * company_means[c] for c in company_means) / w_sum
    equal_company_score = sum(company_means.values()) / len(company_means)
    n_eff = (w_sum * w_sum) / w_sq_sum
    return {
        "ipw_company_mean_score": ipw_score,
        "equal_company_mean_score": equal_company_score,
        "n_companies": len(company_means),
        "n_eff": n_eff,
        "company_means": company_means,
    }


def compute_paired_score_difference_se(company_means_candidate, company_means_best, draw_prob_by_company):
    """Computes IPW paired difference d = Score(candidate) - Score(best) and its company-clustered IPW standard error SE(d).

    Using identical company sets C:
      d_i = s_{cand,i} - s_{best,i}
      w_i = 1 / draw_prob_i,  W = sum_i w_i
      d_hat = sum_i (w_i * d_i) / W
      SE(d_hat) = sqrt( (n / (n - 1)) * sum_i (w_i / W)^2 * (d_i - d_hat)^2 )
    Pure function.
    """
    common = sorted(set(company_means_candidate) & set(company_means_best))
    n = len(common)
    if n < 2:
        raise ValueError(f"Need at least 2 common companies for paired SE, got {n}")
    diffs = [float(company_means_candidate[c]) - float(company_means_best[c]) for c in common]
    weights = [1.0 / float(draw_prob_by_company[c]) for c in common]
    w_sum = sum(weights)
    d_hat = sum(w * d for w, d in zip(weights, diffs)) / w_sum
    var_hat = (n / (n - 1.0)) * sum(((w / w_sum) ** 2) * ((d - d_hat) ** 2) for w, d in zip(weights, diffs))
    return {"paired_diff": d_hat, "paired_se": math.sqrt(max(0.0, var_hat)), "n_common_companies": n}


def select_winner_cheapest_within_50pct_bound(candidate_records, draw_prob_by_company, z_bound=Z_50PCT_TWO_SIDED):
    """Selects the winning model using the G1-19 cheapest-within-50%-bound ladder rule AND returns the strictly-highest-Score diagnostic separately.

    Each item in `candidate_records` is a dict with:
      - `model_id` (str)
      - `cost_rank` (float/int; lower is cheaper/simpler, e.g., collection cost / parameter count)
      - `company_means` (dict[entity_id -> mean log10 likelihood Score])

    Rule (G1-19):
      1. Identify `strictly_highest_score_model` with maximum IPW per-company mean log10 likelihood Score (diagnostic only).
      2. For every candidate i, compute paired difference d_i = Score(i) - Score(best) <= 0 and paired SE(d_i) on identical companies.
         (For `best` itself, d_best = 0 and SE(d_best) = 0, so it is always inside the band.)
      3. Candidate i is treated as tied with `best` iff |d_i| <= z_bound * SE(d_i) (where z_bound = 0.67448975 for 50% bound).
      4. Winner = candidate inside the tie band with minimum `cost_rank` (tie-broken by highest IPW Score, then model_id).
    Pure function.
    """
    if not candidate_records:
        raise ValueError("candidate_records must be non-empty")
    scored = []
    for rec in candidate_records:
        cmeans = rec["company_means"]
        weights = {c: 1.0 / float(draw_prob_by_company[c]) for c in cmeans}
        w_sum = sum(weights.values())
        ipw_score = sum(weights[c] * float(cmeans[c]) for c in cmeans) / w_sum
        scored.append({
            "model_id": str(rec["model_id"]),
            "cost_rank": float(rec["cost_rank"]),
            "ipw_score": ipw_score,
            "company_means": cmeans,
        })

    # Step 1: Strictly highest mean log10 likelihood Score (diagnostic only!)
    best = max(scored, key=lambda r: (r["ipw_score"], -r["cost_rank"], r["model_id"]))

    # Step 2-3: Evaluate 50% paired-difference tie band against `best`
    ladder_rows = []
    tied = []
    for rec in scored:
        if rec["model_id"] == best["model_id"]:
            d_hat, se_hat, inside = 0.0, 0.0, True
        else:
            pair = compute_paired_score_difference_se(rec["company_means"], best["company_means"], draw_prob_by_company)
            d_hat, se_hat = pair["paired_diff"], pair["paired_se"]
            inside = abs(d_hat) <= float(z_bound) * se_hat
        row = {
            "model_id": rec["model_id"],
            "cost_rank": rec["cost_rank"],
            "ipw_score": rec["ipw_score"],
            "paired_diff_vs_best": d_hat,
            "paired_se": se_hat,
            "bound_50pct": float(z_bound) * se_hat,
            "inside_50pct_tie_band": inside,
        }
        ladder_rows.append(row)
        if inside:
            tied.append(row)

    # Step 4: Winner = cheapest inside the 50% tie band
    winner = min(tied, key=lambda r: (r["cost_rank"], -r["ipw_score"], r["model_id"]))
    return {
        "winner_selection_rule": "cheapest_within_50pct_bound_ladder",
        "winner_model_id": winner["model_id"],
        "winner_ipw_score": winner["ipw_score"],
        "winner_cost_rank": winner["cost_rank"],
        "diagnostic_strictly_highest_model_id": best["model_id"],
        "diagnostic_strictly_highest_ipw_score": best["ipw_score"],
        "winner_differs_from_strictly_highest": winner["model_id"] != best["model_id"],
        "z_bound": float(z_bound),
        "ladder_table": ladder_rows,
    }


def compute_log_return_mae_rmse_pct(predicted_values, actual_values):
    """Computes diagnostic plain MAE and RMSE in log-return percentage points (100 * |pred - actual|). Pure function."""
    preds = [float(x) for x in predicted_values]
    acts = [float(x) for x in actual_values]
    if len(preds) != len(acts) or not preds:
        raise ValueError("predicted_values and actual_values must be equal non-empty sequences")
    abs_errs = [abs(p - a) * 100.0 for p, a in zip(preds, acts)]
    sq_errs = [((p - a) * 100.0) ** 2 for p, a in zip(preds, acts)]
    return {
        "n_entries": len(preds),
        "mae_log_return_pct_pts": sum(abs_errs) / len(abs_errs),
        "rmse_log_return_pct_pts": math.sqrt(sum(sq_errs) / len(sq_errs)),
    }

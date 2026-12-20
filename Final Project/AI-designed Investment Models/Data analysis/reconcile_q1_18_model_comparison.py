"""Reconciles open Q1_18 (<= 2018-12, Tier 1 [h = 0] and Tier 2 [h = 1]) evaluations across Stage 5 24-family `evaluate-value`, literal as-designed Cell 46 NN, finalized Student Cell 46 Abnormal-Value Gated NN (with merged Suite 10C OOF `is_TW` audit), fold-internal feature-selected best-practices Cell 46 NN, and AI Feature-Selected Causal Sequence all-tracks suite (including tabular nonlinear `fs_spline_ridge` & `fs_hgb` baselines and US-only SEC sibling tracks).

Written on 2026-12-20 (Gemini 4 Neon in Google Antigravity) per student authorization (Entry 307; extended for the 4-workspace reconciliation). Enforces strict `entity_universe_sha256` exact-match verification before every cross-workspace paired `SE_eff` and `G1-19` 50%-SE tie-band comparison (lexicographic `(model_complexity -> feature_count)`, excluding data collection cost) across Group A (Pooled TW+US) and Group B (US-only) under BOTH locked `D4c het` (primary) AND `homo_no_lag` (companion). Explicitly documents non-comparable boundaries (TW+US vs US-only; varying Stage 5 family complete-case universes; price/lag-containing vs zero-price information sets). Zero locked-test (`Q2`/`Q4`) or post-2018 (`Q3_*`, `2022`) reads; emits strictly aggregate public snapshot with zero private identifiers, zero `company_score_vec` arrays, and zero `/home/` paths.
"""
import argparse
import datetime
import json
import math
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1] / "Data pipeline"
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.paths import build_project_paths, find_repo_root
from core.scoring import select_winner_cheapest_within_50pct_bound
from core.stage5_hazard_mitigation_diagnostics import HOME_LEAK_RE
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import compute_paired_comparison_with_confidence

PRIMARY_SCALE_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
COMPANION_SCALE_HEAD = "homo_no_lag"
SCALE_HEADS = (PRIMARY_SCALE_HEAD, COMPANION_SCALE_HEAD)
VIEWS = ("tier1", "h1")
SPLITS = ("cs", "tb")

UNIFIED_COMPLEXITY_RANK = {
    "plain_ridge": 1,
    "literal_plain_ridge": 1,
    "bp_fs_plain_ridge": 1,
    "fs_linear_ridge": 1,
    "gated_linear": 2,
    "literal_gated_linear": 2,
    "bp_fs_gated_linear": 2,
    "fs_causal_ewma_ridge": 2,
    "bp_fs_cell46_tanh_16": 3,
    "fs_spline_ridge": 3,
    "fs_hgb": 4,
    "cell46_tanh_128": 4,
    "literal_tanh_128": 4,
    "bp_fs_cell46_tanh_128": 4,
    "literal_legacy_3layer": 5,
    "fs_causal_residual_gru": 5,
    "fs_causal_residual_transformer": 6,
}


def _reconstruct_paired_inputs(sh_d, np):
    """Builds anonymous synthetic paired keys (`u_00000`, ...) solely for exact paired `SE_eff` on verified identical `entity_universe_sha256` vectors. Pure function."""
    vecs = sh_d.get("company_score_vec")
    dpv = sh_d.get("draw_prob_vec")
    f_scores = sh_d.get("fold_ipw_scores")
    sha = sh_d.get("entity_universe_sha256")
    if not sha or not isinstance(vecs, list) or not isinstance(dpv, list) or len(vecs) != len(dpv) or not vecs:
        return None
    keys = [f"u_{i:05d}" for i in range(len(vecs))]
    co_map = {k: float(v) for k, v in zip(keys, vecs)}
    dp_map = {k: float(p) for k, p in zip(keys, dpv)}
    return {
        "sha": str(sha),
        "company_means": co_map,
        "draw_prob": dp_map,
        "fold_ipw_scores": [float(x) for x in (f_scores or [])],
    }


def _merge_cell46_suite10c_into_cs_split(sp_d, v_name, view_key, topo, suite10c_doc):
    """Returns shallow-copied CS split dict with targeted Suite 10C OOF `is_TW` audit merged when existing slot is None. Pure function."""
    if not isinstance(sp_d, dict) or sp_d.get("suite10c_is_tw_audit") is not None:
        return sp_d
    if not suite10c_doc or v_name != str(suite10c_doc.get("variant_name") or "joint_tw_us_primary"):
        return sp_d
    merged_val = (((suite10c_doc.get("views") or {}).get(view_key) or {}).get(topo) or {}).get("cs_suite10c_is_tw_audit")
    if merged_val is None:
        return sp_d
    out = dict(sp_d)
    out["suite10c_is_tw_audit"] = merged_val
    return out


def _collect_entries_for_group(cell46_doc, ai_doc, *, group_key, view_key, literal_doc=None, best_practices_doc=None, cell46_suite10c_doc=None):
    """Extracts candidate records for Group A (Pooled `TW+US`) or Group B (`US`-only) on `view_key` across all 4 isolated workspaces. Pure function."""
    entries = []
    if literal_doc:
        for v_name, v_doc in sorted(literal_doc.get("variants", {}).items()):
            q1 = v_doc.get("quadrants", {}).get("Q1_18", {})
            v_res = q1.get(view_key)
            if not isinstance(v_res, dict) or v_res.get("status") != "ok":
                continue
            mkt = str(v_res.get("market_subset") or "ALL").upper()
            if (group_key == "group_a_pooled_tw_us" and mkt != "ALL") or (group_key == "group_b_us_only" and mkt != "US"):
                continue
            n_feat = len(v_res.get("feature_columns") or v_res.get("validated_features") or [])
            info_tag = "cell46_literal_as_designed_unmitigated_no_prior_mw_non_price"
            for topo, t_res in sorted(v_res.get("topologies", {}).items()):
                entries.append({
                    "entry_id": f"cell46_lit::{v_name}::{topo}",
                    "workspace": "cell46_literal_as_designed",
                    "variant_or_track": v_name,
                    "topology": topo,
                    "info_set_tag": info_tag,
                    "complexity_rank": int(UNIFIED_COMPLEXITY_RANK.get(topo, 9)),
                    "feature_count_slot": max(1, n_feat),
                    "market_subset": mkt,
                    "n_rows": int(v_res.get("n_rows", 0)),
                    "n_companies": int(v_res.get("n_companies", 0)),
                    "splits": t_res.get("splits", {}),
                    "deciding_min_cs_tb": t_res.get("deciding_min_cs_tb", {}),
                })
    if cell46_doc:
        for v_name, v_doc in sorted(cell46_doc.get("variants", {}).items()):
            q1 = v_doc.get("quadrants", {}).get("Q1_18", {})
            v_res = q1.get(view_key)
            if not isinstance(v_res, dict) or v_res.get("status") != "ok":
                continue
            mkt = str(v_res.get("market_subset") or "ALL").upper()
            if (group_key == "group_a_pooled_tw_us" and mkt != "ALL") or (group_key == "group_b_us_only" and mkt != "US"):
                continue
            n_feat = len(v_res.get("validated_features") or [])
            info_tag = "cell46_no_prior_mw_non_price_selected_features"
            if "without_c1" in v_name:
                info_tag += "_no_c1"
            if "gaussian_mse" in v_name:
                info_tag += "_gaussian_mse_loss"
            if "post_softsign" in v_name:
                info_tag += "_post_softsign_gate"
            if "empirical_rank" in v_name:
                info_tag += "_empirical_rank_tail"
            for topo, t_res in sorted(v_res.get("topologies", {}).items()):
                sp_map = dict(t_res.get("splits", {}))
                if "cs" in sp_map:
                    sp_map["cs"] = _merge_cell46_suite10c_into_cs_split(sp_map["cs"], v_name, view_key, topo, cell46_suite10c_doc)
                entries.append({
                    "entry_id": f"cell46::{v_name}::{topo}",
                    "workspace": "cell46_abnormal_gated_nn",
                    "variant_or_track": v_name,
                    "topology": topo,
                    "info_set_tag": info_tag,
                    "complexity_rank": int(UNIFIED_COMPLEXITY_RANK.get(topo, 9)),
                    "feature_count_slot": max(1, n_feat),
                    "market_subset": mkt,
                    "n_rows": int(v_res.get("n_rows", 0)),
                    "n_companies": int(v_res.get("n_companies", 0)),
                    "splits": sp_map,
                    "deciding_min_cs_tb": t_res.get("deciding_min_cs_tb", {}),
                })
    if best_practices_doc:
        for t_name, t_doc in sorted(best_practices_doc.get("tracks", {}).items()):
            q1 = t_doc.get("quadrants", {}).get("Q1_18", {})
            v_res = q1.get(view_key)
            if not isinstance(v_res, dict) or v_res.get("status") != "ok":
                continue
            mkt = str(v_res.get("market_subset") or "ALL").upper()
            if (group_key == "group_a_pooled_tw_us" and mkt != "ALL") or (group_key == "group_b_us_only" and mkt != "US"):
                continue
            info_tag = f"cell46_bp_{t_name}"
            for topo, t_res in sorted(v_res.get("topologies", {}).items()):
                tb_sp = t_res.get("splits", {}).get("tb", {})
                cs_sp = t_res.get("splits", {}).get("cs", {})
                f_max = max(
                    int(tb_sp.get("max_selected_feature_count", 0) or 0),
                    int(cs_sp.get("max_selected_feature_count", 0) or 0),
                    1,
                )
                entries.append({
                    "entry_id": f"cell46_bp::{t_name}::{topo}",
                    "workspace": "cell46_best_practices_nn",
                    "variant_or_track": t_name,
                    "topology": topo,
                    "info_set_tag": info_tag,
                    "complexity_rank": int(UNIFIED_COMPLEXITY_RANK.get(topo, 9)),
                    "feature_count_slot": f_max,
                    "market_subset": mkt,
                    "n_rows": int(v_res.get("n_rows", 0)),
                    "n_companies": int(v_res.get("n_companies", 0)),
                    "splits": t_res.get("splits", {}),
                    "deciding_min_cs_tb": t_res.get("deciding_min_cs_tb", {}),
                })
    if ai_doc:
        for t_name, t_doc in sorted(ai_doc.get("tracks", {}).items()):
            q1 = t_doc.get("quadrants", {}).get("Q1_18", {})
            v_res = q1.get(view_key)
            if not isinstance(v_res, dict) or v_res.get("status") != "ok":
                continue
            mkt = str(v_res.get("market_subset") or "ALL").upper()
            if (group_key == "group_a_pooled_tw_us" and mkt != "ALL") or (group_key == "group_b_us_only" and mkt != "US"):
                continue
            info_tag = f"ai_{t_name}"
            for topo, t_res in sorted(v_res.get("topologies", {}).items()):
                tb_sp = t_res.get("splits", {}).get("tb", {})
                cs_sp = t_res.get("splits", {}).get("cs", {})
                f_max = max(
                    int(tb_sp.get("max_selected_feature_count", 0) or 0),
                    int(cs_sp.get("max_selected_feature_count", 0) or 0),
                    1,
                )
                entries.append({
                    "entry_id": f"ai_seq::{t_name}::{topo}",
                    "workspace": "ai_fs_sequence_model",
                    "variant_or_track": t_name,
                    "topology": topo,
                    "info_set_tag": info_tag,
                    "complexity_rank": int(UNIFIED_COMPLEXITY_RANK.get(topo, 9)),
                    "feature_count_slot": f_max,
                    "market_subset": mkt,
                    "n_rows": int(v_res.get("n_rows", 0)),
                    "n_companies": int(v_res.get("n_companies", 0)),
                    "splits": t_res.get("splits", {}),
                    "deciding_min_cs_tb": t_res.get("deciding_min_cs_tb", {}),
                })
    return entries


def _build_group_view_leaderboard(entries, *, group_key, view_key, np):
    """Builds exact universe-verified leaderboards and G1-19 tie-band winners for both `D4c het` and `homo` across `cs` and `tb`. Pure function."""
    rows_out = []
    for e in entries:
        row = {
            "entry_id": e["entry_id"],
            "workspace": e["workspace"],
            "variant_or_track": e["variant_or_track"],
            "topology": e["topology"],
            "info_set_tag": e["info_set_tag"],
            "complexity_rank": e["complexity_rank"],
            "feature_count_slot": e["feature_count_slot"],
            "n_rows": e["n_rows"],
            "n_companies": e["n_companies"],
            "splits": {},
            "deciding_min_cs_tb": e["deciding_min_cs_tb"],
        }
        for sp_k in SPLITS:
            sp_d = e["splits"].get(sp_k, {})
            if sp_d.get("status") != "ok":
                row["splits"][sp_k] = {"status": sp_d.get("status", "unavailable")}
                continue
            sh_out = {}
            for sh in SCALE_HEADS:
                sh_d = sp_d.get("scale_heads", {}).get(sh)
                if sh_d is None:
                    sh_out[sh] = None
                    continue
                sh_out[sh] = {
                    "ipw_score": sh_d.get("ipw_score"),
                    "ipw_m_score": sh_d.get("ipw_m_score"),
                    "ipw_w_score": sh_d.get("ipw_w_score"),
                    "null_base_ipw_score": sh_d.get("null_base_ipw_score"),
                    "delta_vs_null": sh_d.get("vs_null_baseline", {}).get("delta_ipw"),
                    "se_vs_null": sh_d.get("vs_null_baseline", {}).get("se_eff"),
                    "z_vs_null": sh_d.get("vs_null_baseline", {}).get("z_stat"),
                    "p_gt0_vs_null": sh_d.get("vs_null_baseline", {}).get("one_sided_conf_gt0"),
                    "subgroup_ipw_scores": sh_d.get("subgroup_ipw_scores"),
                    "subgroup_delta_vs_null": sh_d.get("subgroup_delta_vs_null"),
                    "calibration_pit": sh_d.get("calibration_pit"),
                    "w_rmse_pp": sh_d.get("w_rmse_pp"),
                    "entity_universe_sha256": sh_d.get("entity_universe_sha256"),
                }
            attr_src = sp_d.get("input_gradient_attribution") or sp_d.get("input_lag_gradient_attribution")
            s10_src = sp_d.get("suite10c_is_tw_audit") or sp_d.get("suite10c_prediction_is_tw_audit")
            row["splits"][sp_k] = {
                "status": "ok",
                "n_companies": sp_d.get("n_companies"),
                "m_mae_pp": sp_d.get("m_mae_pp"),
                "m_rmse_pp": sp_d.get("m_rmse_pp"),
                "w_mae_pp": sp_d.get("w_mae_pp"),
                "mean_gate_trigger_rate": sp_d.get("mean_gate_trigger_rate"),
                "mean_selected_feature_count": sp_d.get("mean_selected_feature_count"),
                "max_selected_feature_count": sp_d.get("max_selected_feature_count"),
                "het_minus_homo": sp_d.get("het_minus_homo"),
                "suite10c_audit": s10_src,
                "top5_input_gradients": attr_src[:5] if isinstance(attr_src, list) else None,
                "scale_heads": sh_out,
            }
        rows_out.append(row)

    # Exact entity-universe-verified G1-19 winner selection per (split, scale_head) grouped by exact SHA
    g1_19_by_split_scale = {}
    paired_vs_leader = {}
    for sp_k in SPLITS:
        g1_19_by_split_scale[sp_k] = {}
        paired_vs_leader[sp_k] = {}
        for sh in SCALE_HEADS:
            by_sha = {}
            for e in entries:
                sp_d = e["splits"].get(sp_k, {})
                if sp_d.get("status") != "ok":
                    continue
                sh_d = sp_d.get("scale_heads", {}).get(sh)
                if sh_d is None:
                    continue
                inp = _reconstruct_paired_inputs(sh_d, np)
                if inp is None:
                    continue
                by_sha.setdefault(inp["sha"], []).append((e, inp))

            if not by_sha:
                g1_19_by_split_scale[sp_k][sh] = {"status": "no_paired_vectors"}
                paired_vs_leader[sp_k][sh] = {}
                continue

            # Select largest matched universe SHA for primary paired leaderboard (report any mismatched SHAs explicitly!)
            ordered_shas = sorted(by_sha.items(), key=lambda kv: (-len(kv[1]), kv[0]))
            main_sha, main_items = ordered_shas[0]
            mismatched_shas = {sha: [x[0]["entry_id"] for x in items] for sha, items in ordered_shas[1:]}

            dp_ref = main_items[0][1]["draw_prob"]
            cand_recs = [
                {
                    "model_id": e["entry_id"],
                    "cost_rank": float(e["complexity_rank"]),
                    "n_families": int(e["feature_count_slot"]),
                    "company_means": inp["company_means"],
                    "fold_ipw_scores": inp["fold_ipw_scores"],
                }
                for e, inp in main_items
            ]
            use_tb_floor = bool(sp_k == "tb" and all(len(r["fold_ipw_scores"]) >= 2 for r in cand_recs))
            win_info = select_winner_cheapest_within_50pct_bound(cand_recs, dp_ref, use_time_block_se_floor=use_tb_floor) if len(cand_recs) >= 2 else {
                "winner_model_id": cand_recs[0]["model_id"],
                "note": "single_candidate_in_universe",
            }
            g1_19_by_split_scale[sp_k][sh] = {
                "status": "ok",
                "matched_entity_universe_sha256": main_sha,
                "n_matched_entities": len(dp_ref),
                "n_candidates_compared": len(cand_recs),
                "mismatched_universe_entries": mismatched_shas,
                "g1_19_result": win_info,
            }

            # Pair every matched entry vs the empirically highest raw IPW scorer on that exact universe
            best_e, best_inp = max(
                main_items,
                key=lambda pair: float(pair[0]["splits"][sp_k]["scale_heads"][sh]["ipw_score"]),
            )
            p_map = {"raw_leader_entry_id": best_e["entry_id"], "comparisons_candidate_minus_leader": {}}
            for e, inp in main_items:
                if e["entry_id"] == best_e["entry_id"]:
                    continue
                p_map["comparisons_candidate_minus_leader"][e["entry_id"]] = compute_paired_comparison_with_confidence(
                    inp["company_means"], best_inp["company_means"],
                    inp["fold_ipw_scores"], best_inp["fold_ipw_scores"],
                    dp_ref,
                )
            paired_vs_leader[sp_k][sh] = p_map

    # Also build pooled-model US subgroup summary inside Group A (clearly labeled non-paired subgroup slice)
    rows_out.sort(
        key=lambda r: -(
            float(r["deciding_min_cs_tb"][PRIMARY_SCALE_HEAD]["min_cs_tb_ipw_score"])
            if (r["deciding_min_cs_tb"].get(PRIMARY_SCALE_HEAD) or {}).get("min_cs_tb_ipw_score") is not None
            else -1e9
        )
    )
    return {
        "group": group_key,
        "view": view_key,
        "n_entries": len(rows_out),
        "leaderboard_sorted_by_min_cs_tb_d4c_het": rows_out,
        "g1_19_verified_universe_winners": g1_19_by_split_scale,
        "paired_vs_raw_leader": paired_vs_leader,
    }


def reconcile_q1_18_reports(cell46_doc, ai_doc, stage5_summary_doc, *, literal_doc=None, best_practices_doc=None, cell46_suite10c_doc=None):
    """Produces unified cross-workspace Q1_18 reconciliation strictly separating Group A (Pooled TW+US), Group B (US-only), and Stage 5 24-family complete-case screening across all 4 isolated candidate workspaces. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    groups = {}
    for g_key in ("group_a_pooled_tw_us", "group_b_us_only"):
        groups[g_key] = {}
        for v_key in VIEWS:
            ents = _collect_entries_for_group(
                cell46_doc,
                ai_doc,
                group_key=g_key,
                view_key=v_key,
                literal_doc=literal_doc,
                best_practices_doc=best_practices_doc,
                cell46_suite10c_doc=cell46_suite10c_doc,
            )
            groups[g_key][v_key] = _build_group_view_leaderboard(ents, group_key=g_key, view_key=v_key, np=np)

    # Extract AI empirical tabular NL winner (fs_spline_ridge vs fs_hgb) per track
    tabular_nl_winners = {}
    if ai_doc:
        for t_name, t_doc in sorted(ai_doc.get("tracks", {}).items()):
            tabular_nl_winners[t_name] = t_doc.get("empirical_tabular_nonlinear_winner")

    # Summarize Stage 5 24-family evaluate-value strictly as single-family complete-case screening (separate universe per family)
    s5_block = None
    if stage5_summary_doc:
        s5_block = {
            "option_selected": stage5_summary_doc.get("option_selected"),
            "m_primary_total": stage5_summary_doc.get("m_primary_total"),
            "n_total_placebo_target": stage5_summary_doc.get("n_total_placebo_target"),
            "halted_views": stage5_summary_doc.get("halted_views"),
            "unified_bh_primary_het": stage5_summary_doc.get("unified_bh_primary_het"),
            "unified_by_diagnostic_het": stage5_summary_doc.get("unified_by_diagnostic_het"),
            "unified_bh_primary_homo": stage5_summary_doc.get("unified_bh_primary_homo"),
            "unified_by_diagnostic_homo": stage5_summary_doc.get("unified_by_diagnostic_homo"),
            "g1_25_pretest_prior_scorecard": stage5_summary_doc.get("g1_25_pretest_prior_scorecard"),
            "verdict_table_count": len(stage5_summary_doc.get("verdict_table") or []),
            "verdict_table": stage5_summary_doc.get("verdict_table") or [],
            "controls_summary": stage5_summary_doc.get("controls_summary"),
            "g1_23_family_se_check": stage5_summary_doc.get("g1_23_family_se_check"),
        }

    report = {
        "schema_version": "q1_18_reconciled_model_comparison_v1",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cutoff_month": "2018-12",
        "quadrant": "Q1_18",
        "views_included": list(VIEWS),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "companion_scale_head": COMPANION_SCALE_HEAD,
        "is_tw_used_as_predictor_anywhere": False,
        "collection_cost_excluded_from_model_grading": True,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "incomparability_boundaries": [
            "Group A (Pooled TW+US) and Group B (US-only) use DIFFERENT entity universes and sample sizes and are NEVER paired directly.",
            "Pooled models' US subgroup IPW scores (`subgroup_ipw_scores.us`) are subgroup slices of models trained on TW+US, NOT US-only-trained models.",
            "Stage 5 24-family `evaluate-value` evaluates 1 family at a time on each family's complete-case company universe (varying `n_companies`); it is NOT paired directly against multi-feature candidate models.",
            "Within Group A (or Group B), paired `SE_eff` and `G1-19` winners are computed STRICTLY among entries sharing identical `entity_universe_sha256`.",
            "Information-set differences remain explicitly tagged: `all_causal` tracks include prior `lag1_w_gap`/`lag1_m_direction` and price-containing ratios; `non_price` tracks forbid ALL prior prices and price-containing ratios; both `cell46_abnormal_gated_nn` and `cell46_literal_as_designed` forbid ALL prior `(m, w)` inputs AND use pure non-price feature sets (8 Joint TW+US / 14 US-Adapted; zero `book_to_market` or `earnings_yield`).",
            "Cell 46 `gaussian_mse` loss ablation, `post_softsign` gate ablation, `empirical_rank` tail ablation, and `cell46_literal_as_designed` remain scored on the exact same Option 2A likelihood scale (`Student-t(m) + Hurdle-LogNormal(w)`) for apples-to-apples evaluation.",
        ],
        "ai_empirical_tabular_nonlinear_winners": tabular_nl_winners,
        "groups": groups,
        "stage5_24family_summary": s5_block,
    }
    assert_no_private_identifiers(report)
    serialized = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in reconciled report")
    return report


def run_self_test():
    """Verifies SIMULATED reconciliation with exact SHA matching, G1-19 tie-band selection, and SHA-mismatch separation. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    sha_pool = "a" * 64
    sha_us = "b" * 64
    sha_other = "c" * 64

    def _mk_split(val, sha, n, is_tb=False):
        vecs = [val + 0.002 * ((i % 5) - 2) for i in range(n)]
        dp = [1.0 / n] * n
        fs = [val + 0.001, val - 0.001, val] if is_tb else [val] * 5
        return {
            "status": "ok",
            "n_companies": n,
            "m_mae_pp": 5.0,
            "m_rmse_pp": 7.0,
            "w_mae_pp": 4.0,
            "het_minus_homo": {"delta_ipw": 0.05, "se_eff": 0.01, "z_stat": 5.0, "one_sided_conf_gt0": 1.0},
            "scale_heads": {
                PRIMARY_SCALE_HEAD: {
                    "ipw_score": val, "ipw_m_score": val * 0.5, "ipw_w_score": val * 0.5,
                    "null_base_ipw_score": 1.0,
                    "vs_null_baseline": {"delta_ipw": val - 1.0, "se_eff": 0.01, "z_stat": 2.0, "one_sided_conf_gt0": 0.97},
                    "subgroup_ipw_scores": {"tw": val, "us": val},
                    "subgroup_delta_vs_null": {"tw": val - 1.0, "us": val - 1.0},
                    "calibration_pit": {"m95_all": 0.95, "w95_all": 0.95},
                    "w_rmse_pp": 5.0,
                    "entity_universe_sha256": sha,
                    "company_score_vec": vecs,
                    "draw_prob_vec": dp,
                    "fold_ipw_scores": fs,
                },
                COMPANION_SCALE_HEAD: {
                    "ipw_score": val - 0.05, "ipw_m_score": (val - 0.05) * 0.5, "ipw_w_score": (val - 0.05) * 0.5,
                    "null_base_ipw_score": 0.95,
                    "vs_null_baseline": {"delta_ipw": val - 1.0, "se_eff": 0.01, "z_stat": 2.0, "one_sided_conf_gt0": 0.97},
                    "subgroup_ipw_scores": {"tw": val - 0.05, "us": val - 0.05},
                    "subgroup_delta_vs_null": {"tw": val - 1.0, "us": val - 1.0},
                    "calibration_pit": {"m95_all": 0.94, "w95_all": 0.94},
                    "w_rmse_pp": 5.2,
                    "entity_universe_sha256": sha,
                    "company_score_vec": [v - 0.05 for v in vecs],
                    "draw_prob_vec": dp,
                    "fold_ipw_scores": [f - 0.05 for f in fs],
                },
            },
        }

    c46_sim = {
        "variants": {
            "joint_tw_us_primary": {
                "quadrants": {"Q1_18": {"h1": {
                    "status": "ok", "market_subset": "ALL", "n_rows": 200, "n_companies": 10, "validated_features": ["f1", "f2"],
                    "topologies": {"plain_ridge": {"splits": {"cs": _mk_split(1.20, sha_pool, 10), "tb": _mk_split(1.18, sha_pool, 10, True)}, "deciding_min_cs_tb": {PRIMARY_SCALE_HEAD: {"min_cs_tb_ipw_score": 1.18, "min_cs_tb_delta_vs_null": 0.18}}}},
                }}}
            },
            "us_adapted_primary": {
                "quadrants": {"Q1_18": {"h1": {
                    "status": "ok", "market_subset": "US", "n_rows": 100, "n_companies": 5, "validated_features": ["f1"],
                    "topologies": {"plain_ridge": {"splits": {"cs": _mk_split(1.10, sha_us, 5), "tb": _mk_split(1.09, sha_us, 5, True)}, "deciding_min_cs_tb": {PRIMARY_SCALE_HEAD: {"min_cs_tb_ipw_score": 1.09, "min_cs_tb_delta_vs_null": 0.09}}}},
                }}}
            },
        }
    }
    ai_sim = {
        "tracks": {
            "pooled_all_causal_shared": {
                "empirical_tabular_nonlinear_winner": {PRIMARY_SCALE_HEAD: {"winner_model_id": "fs_hgb"}},
                "quadrants": {"Q1_18": {"h1": {
                    "status": "ok", "market_subset": "ALL", "n_rows": 200, "n_companies": 10,
                    "topologies": {
                        "fs_hgb": {"splits": {"cs": _mk_split(1.25, sha_pool, 10), "tb": _mk_split(1.24, sha_pool, 10, True)}, "deciding_min_cs_tb": {PRIMARY_SCALE_HEAD: {"min_cs_tb_ipw_score": 1.24, "min_cs_tb_delta_vs_null": 0.24}}},
                        "fs_spline_ridge": {"splits": {"cs": _mk_split(1.99, sha_other, 10), "tb": _mk_split(1.99, sha_other, 10, True)}, "deciding_min_cs_tb": {PRIMARY_SCALE_HEAD: {"min_cs_tb_ipw_score": 1.99, "min_cs_tb_delta_vs_null": 0.99}}},
                    },
                }}},
            }
        }
    }
    lit_sim = {
        "variants": {
            "joint_tw_us_literal": {
                "quadrants": {"Q1_18": {"h1": {
                    "status": "ok", "market_subset": "ALL", "n_rows": 200, "n_companies": 10, "feature_columns": ["f1", "f2"],
                    "topologies": {"literal_tanh_128": {"splits": {"cs": _mk_split(1.05, sha_pool, 10), "tb": _mk_split(1.04, sha_pool, 10, True)}, "deciding_min_cs_tb": {PRIMARY_SCALE_HEAD: {"min_cs_tb_ipw_score": 1.04, "min_cs_tb_delta_vs_null": 0.04}}}},
                }}}
            }
        }
    }
    bp_sim = {
        "tracks": {
            "pooled_non_price_shared": {
                "quadrants": {"Q1_18": {"h1": {
                    "status": "ok", "market_subset": "ALL", "n_rows": 200, "n_companies": 10,
                    "topologies": {"bp_fs_cell46_tanh_16": {"splits": {"cs": _mk_split(1.22, sha_pool, 10), "tb": _mk_split(1.21, sha_pool, 10, True)}, "deciding_min_cs_tb": {PRIMARY_SCALE_HEAD: {"min_cs_tb_ipw_score": 1.21, "min_cs_tb_delta_vs_null": 0.21}}}},
                }}}
            }
        }
    }
    s10_sim = {
        "variant_name": "joint_tw_us_primary",
        "views": {"h1": {"plain_ridge": {"cs_suite10c_is_tw_audit": {"status": "ok", "hgb_auc": 0.91}}}},
    }
    rep = reconcile_q1_18_reports(c46_sim, ai_sim, None, literal_doc=lit_sim, best_practices_doc=bp_sim, cell46_suite10c_doc=s10_sim)
    ga = rep["groups"]["group_a_pooled_tw_us"]["h1"]
    win = ga["g1_19_verified_universe_winners"]["tb"][PRIMARY_SCALE_HEAD]
    assert win["matched_entity_universe_sha256"] == sha_pool
    assert "ai_seq::pooled_all_causal_shared::fs_spline_ridge" in win["mismatched_universe_entries"][sha_other]
    assert win["g1_19_result"]["winner_model_id"] == "ai_seq::pooled_all_causal_shared::fs_hgb"
    lb_by_id = {r["entry_id"]: r for r in ga["leaderboard_sorted_by_min_cs_tb_d4c_het"]}
    assert "cell46_lit::joint_tw_us_literal::literal_tanh_128" in lb_by_id
    assert "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_16" in lb_by_id
    assert lb_by_id["cell46::joint_tw_us_primary::plain_ridge"]["splits"]["cs"]["suite10c_audit"]["hgb_auc"] == 0.91
    return {"status": "SIMULATED_SELF_TEST_PASSED", "group_a_tb_winner": win["g1_19_result"]["winner_model_id"], "n_group_a_entries": ga["n_entries"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Reconcile Q1_18 Stage 5, Cell 46, and AI sequence model evaluations.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--cell46-json", default=None)
    parser.add_argument("--cell46-suite10c-json", default=None)
    parser.add_argument("--literal-json", default=None)
    parser.add_argument("--best-practices-json", default=None)
    parser.add_argument("--ai-json", default=None)
    parser.add_argument("--stage5-summary-json", default=None)
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--public-summary-json", default=None)
    args = parser.parse_args(argv)

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, sort_keys=True))
        return 0
    if not args.run:
        parser.error("Specify --self-test or --run")

    root = find_repo_root(args.repo_root)
    paths = build_project_paths(root)
    c46_p = Path(args.cell46_json) if args.cell46_json else (paths["processed_dir"] / "model_preprocessed" / "cell46_abnormal_gated_nn" / "cell46_comparable_variants_q1_18.json")
    c46_s10_p = Path(args.cell46_suite10c_json) if args.cell46_suite10c_json else (paths["processed_dir"] / "model_preprocessed" / "cell46_abnormal_gated_nn" / "cell46_suite10c_is_tw_audit_q1_18.json")
    lit_p = Path(args.literal_json) if args.literal_json else (paths["processed_dir"] / "model_preprocessed" / "cell46_literal_as_designed" / "cell46_literal_q1_18.json")
    bp_p = Path(args.best_practices_json) if args.best_practices_json else (paths["processed_dir"] / "model_preprocessed" / "cell46_best_practices_nn" / "cell46_best_practices_all_tracks_q1_18.json")
    ai_p = Path(args.ai_json) if args.ai_json else (paths["processed_dir"] / "model_preprocessed" / "ai_fs_sequence_model" / "ai_fs_sequence_all_tracks_q1_18.json")
    s5_p = Path(args.stage5_summary_json) if args.stage5_summary_json else (paths["pipeline_dir"] / "Replication snapshots" / "stage5_evaluate_value_summary.json")
    out_p = Path(args.output_json) if args.output_json else (paths["processed_dir"] / "model_preprocessed" / "q1_18_reconciled_model_comparison.json")
    pub_p = Path(args.public_summary_json) if args.public_summary_json else (paths["pipeline_dir"] / "Replication snapshots" / "stage5_q1_18_model_comparison_summary.json")

    c46_doc = json.loads(c46_p.read_text(encoding="utf-8")) if c46_p.is_file() else None
    c46_s10_doc = json.loads(c46_s10_p.read_text(encoding="utf-8")) if c46_s10_p.is_file() else None
    lit_doc = json.loads(lit_p.read_text(encoding="utf-8")) if lit_p.is_file() else None
    bp_doc = json.loads(bp_p.read_text(encoding="utf-8")) if bp_p.is_file() else None
    ai_doc = json.loads(ai_p.read_text(encoding="utf-8")) if ai_p.is_file() else None
    s5_doc = json.loads(s5_p.read_text(encoding="utf-8")) if s5_p.is_file() else None
    if not any((c46_doc, lit_doc, bp_doc, ai_doc, s5_doc)):
        raise FileNotFoundError("No input Q1_18 report JSONs found to reconcile")

    rep = reconcile_q1_18_reports(
        c46_doc,
        ai_doc,
        s5_doc,
        literal_doc=lit_doc,
        best_practices_doc=bp_doc,
        cell46_suite10c_doc=c46_s10_doc,
    )
    txt = json.dumps(rep, indent=2, sort_keys=True) + "\n"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(txt, encoding="utf-8")
    pub_p.parent.mkdir(parents=True, exist_ok=True)
    pub_p.write_text(txt, encoding="utf-8")
    print(json.dumps({"status": "ok", "output_json": str(out_p.relative_to(root)), "public_summary_json": str(pub_p.relative_to(root))}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

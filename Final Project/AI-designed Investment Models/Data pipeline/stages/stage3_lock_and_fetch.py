"""Stage 3 Gate-1 locking (`lock-splits`), training-side stratified sampling (`draw-samples`), and resumable free-source Batch-1 collection (`fetch-batch-1`).

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.2, 4, 5.2, 6, 12, 13.2, 13.3, and 17, plus Student Entries 161 and 163.
"""
import csv
import datetime
import json
import math
import socket
import sys
import time
import urllib.parse
from pathlib import Path

from core.fetch_guard import (
    DEFAULT_MIN_FREE_DISK_GB,
    compute_wait_seconds_reusing_fetch_pages,
    detect_alpha_vantage_non_data_notice,
    detect_exhausted_allowance,
    fetch_url_bounded,
    load_fetch_pages_module,
    read_secret_at_runtime,
)
from core.indexes import (
    ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
    append_dataset_index_row,
    append_download_index_row,
    count_requests_in_utc_day,
    format_quota_window_refusal_message,
    inspect_source_quota_window,
    redact_url_secrets,
)
from core.locks import (
    LockViolationError,
    WINDOW_END_MONTH,
    WINDOW_START_MONTH,
    append_opening_ledger_row,
    assert_not_frozen_overwrite,
)
from core.registry import check_data_fetch_allowed, load_source_registry
from core.run_record import build_run_record_dict, sha256_file, write_error_run_record, write_run_record
from core.stratification import collapse_seven_dimension_strata, min_stratum_population_for_exact_split
from core.streams import canonical_sort_records, make_named_rng
from core.units import exact_decimal_round_half_up_count, format_safe_aggregate_summary

STAGE3_MAX_BYTES = 20_000_000
AV_DAILY_SAFE_CAP = 24  # Keeps 1-call safety margin beneath free 25 req/day limit


def _print_av_quota_window_dry_run_lines(quota_info, *, needed_calls=2):
    """Prints canonical zero-HTTP Alpha Vantage quota-window status lines for --dry-run inspection."""
    need = int(needed_calls)
    next_unlock = quota_info.get("next_2_calls_unlock_utc", "") if need >= 2 else quota_info.get("next_1_call_unlock_utc", "")
    print(f"av_utc_day_used\t{quota_info['utc_day_total_count']}")
    print(f"av_rolling_24h_used\t{quota_info['rolling_24h_total_count']}")
    print(f"av_rolling_24h_accepted\t{quota_info['rolling_24h_accepted_count']}")
    print(f"av_rolling_24h_quota_notices\t{quota_info['rolling_24h_quota_notices']}")
    print(f"av_daily_used_today\t{quota_info['effective_used']}")
    print(f"av_daily_remaining_today\t{quota_info['effective_remaining']}")
    print(f"av_window_status\t{quota_info['window_status']}")
    print(f"av_next_unlock_utc\t{next_unlock}")
    print(f"av_prior_utc_burst_unlock_utc\t{quota_info['prior_utc_burst_unlock_utc']}")
    print(f"av_remaining_after_prior_burst\t{quota_info['remaining_after_prior_burst']}")
    print(f"av_full_window_unlock_utc\t{quota_info['full_window_unlock_utc']}")
    print(f"av_ready_for_live_fetch\t{'yes' if quota_info['effective_remaining'] >= need else 'no'}")

ENTITY_MASTER_COLUMNS = (
    "entity_id",
    "jurisdiction_exchange",
    "exchange_group",
    "exchange_names",
    "home_economy_group",
    "primary_symbol",
    "all_symbols",
    "symbol_count",
    "issuer_name",
    "sec_cik",
    "match_method",
    "active_or_delisted",
    "ipo_date",
    "delisting_date",
    "listing_era",
    "sec_tagged_reporter",
    "domestic_vs_foreign_filer",
    "sec_size_class",
    "sic",
    "xbrl_currencies",
    "xbrl_first_fy",
    "xbrl_last_fy",
    "xbrl_n_fys",
    "anchor_ge80_count",
    "anchor_ge90_count",
    "is_very_complete_v1",
    "sampling_stratum_id",
    "model_stratum_id_2018",
    "model_stratum_id_2022",
    "side",
    "train_cv_fold",
)

CALENDAR_MASTER_COLUMNS = (
    "month",
    "year",
    "month_num",
    "in_equity_window_2000_on",
    "cutoff_2018_role",
    "cutoff_2022_role",
    "closed_until_precovid_selection",
    "twse_price_limit_regime",
    "asc842_regime",
    "m1_reg_d_break_flag",
)


def _check_gate1_config_present(config):
    """Verifies that a frozen gate1_parameters_v1.json config was explicitly passed via --config. Pure function."""
    decisions = config.get("decisions", {})
    if not isinstance(decisions, dict) or not decisions:
        return "requires --config pointing to frozen gate1_parameters_v1.json"
    if not config.get("frozen", False):
        return "gate1 config must have frozen=true (cannot lock splits from a draft config)"
    if "G1-05_locked_split" not in decisions or "G1-07_strata_and_very_complete_cut" not in decisions:
        return "gate1 config missing required G1-05_locked_split or G1-07_strata_and_very_complete_cut sections"
    return ""


def compute_is_very_complete_v1(row):
    """Evaluates approved G1-07 very_complete rule: sec_tagged_reporter=='yes' AND anchor_ge80_count >= 9 AND xbrl_n_fys >= 5. Pure function."""
    if str(row.get("sec_tagged_reporter", "")).strip().lower() != "yes":
        return False
    try:
        ge80 = int(row.get("anchor_ge80_count") or 0)
        nfys = int(row.get("xbrl_n_fys") or 0)
    except (TypeError, ValueError):
        return False
    return ge80 >= 9 and nfys >= 5


def build_cutoff_safe_model_stratum_id(row, cutoff_year):
    """Builds a v1 cutoff-oriented model_stratum_id(c) excluding full-window delisting and full-window completeness.

    AUDIT NOTE (S-9): `entity_master_v1.tsv` builds `exchange_group` and `domestic_vs_foreign_filer` from 2026
    listing/SEC snapshot columns (~1.31%-1.53% of SEC-matched issuers switched domestic/foreign filer forms across
    2018-12/2022-12 in submissions.zip). Downstream `align-entries` MUST recompute historical `domestic_vs_foreign_filer(c)`
    strictly from SEC filing dates <= cutoff before any cutoff model consumes `model_stratum_id(c)`. Pure function.
    """
    ex = str(row.get("exchange_group") or "unknown").strip() or "unknown"
    home = str(row.get("home_economy_group") or "unknown").strip() or "unknown"
    dom = str(row.get("domestic_vs_foreign_filer") or "unknown").strip() or "unknown"
    ipo = str(row.get("ipo_date") or "").strip()
    if len(ipo) >= 4 and ipo[:4].isdigit():
        ipo_yr = int(ipo[:4])
        if ipo_yr > cutoff_year:
            era = "post_cutoff_ipo"
        elif ipo_yr < 2000:
            era = "pre_2000"
        elif ipo_yr <= 2009:
            era = "2000_2009"
        else:
            era = "2010_to_cutoff"
    else:
        era = "unknown"
    first_fy_raw = str(row.get("xbrl_first_fy") or "").strip()
    sec_by_c = "yes" if (first_fy_raw.isdigit() and int(first_fy_raw) <= cutoff_year) else "no"
    return f"M{cutoff_year}|{ex}|{home}|sec={sec_by_c}|{era}|{dom}"


def build_locked_entity_master_rows(catalog_rows, *, master_seed, test_share_p=0.20, min_stratum_population=150, train_cv_folds=5):
    """Pure deterministic construction of the 26-stratum locked entity_master_v1 rows and stratum summary manifest.

    Uses independent named RNG streams (`entity_split` and `train_cv_fold`) and exact Decimal ROUND_HALF_UP counts.
    Guarantees every stratum meets `min_stratum_population` and holds >= 30 locked_test_company and >= 120 train_company at p=0.20.
    Pure function.
    """
    enriched = []
    for raw in canonical_sort_records(catalog_rows, ("entity_id",)):
        rec = dict(raw)
        rec["is_very_complete_v1"] = compute_is_very_complete_v1(rec)
        enriched.append(rec)

    strata = collapse_seven_dimension_strata(
        enriched,
        min_stratum_population=int(min_stratum_population),
        very_complete_flag_field="is_very_complete_v1",
    )

    by_id = {r["entity_id"]: r for r in enriched}
    split_rng = make_named_rng(str(master_seed), "entity_split")
    fold_rng = make_named_rng(str(master_seed), "train_cv_fold")

    stratum_summary = []
    final_rows = []
    for st in strata:
        sid = st["stratum_id"]
        eids = sorted(st["entity_ids"])
        n_total = len(eids)
        n_test = exact_decimal_round_half_up_count(test_share_p, n_total)
        n_train = n_total - n_test

        perm = list(eids)
        split_rng.shuffle(perm)
        test_ids = set(perm[:n_test])
        train_ids = sorted(eid for eid in eids if eid not in test_ids)

        train_perm = list(train_ids)
        fold_rng.shuffle(train_perm)
        fold_by_id = {}
        fold_counts = {str(k): 0 for k in range(1, int(train_cv_folds) + 1)}
        for idx, eid in enumerate(train_perm):
            fold = (idx % int(train_cv_folds)) + 1
            fold_by_id[eid] = str(fold)
            fold_counts[str(fold)] += 1

        ex_counts = {}
        for eid in eids:
            src = by_id[eid]
            jx = src.get("jurisdiction_exchange", "")
            ex_counts[jx] = ex_counts.get(jx, 0) + 1
            out = {col: src.get(col, "") for col in ENTITY_MASTER_COLUMNS}
            out["is_very_complete_v1"] = "yes" if src["is_very_complete_v1"] else "no"
            out["sampling_stratum_id"] = sid
            out["model_stratum_id_2018"] = build_cutoff_safe_model_stratum_id(src, 2018)
            out["model_stratum_id_2022"] = build_cutoff_safe_model_stratum_id(src, 2022)
            if eid in test_ids:
                out["side"] = "locked_test_company"
                out["train_cv_fold"] = ""
            else:
                out["side"] = "train_company"
                out["train_cv_fold"] = fold_by_id[eid]
            final_rows.append(out)

        stratum_summary.append({
            "stratum_id": sid,
            "rules": st["rules"],
            "n_total": n_total,
            "n_train": n_train,
            "n_locked_test": n_test,
            "actual_test_share": round(n_test / n_total, 6),
            "jurisdiction_counts": ex_counts,
            "train_cv_fold_counts": fold_counts,
        })

    final_rows = canonical_sort_records(final_rows, ("entity_id",))
    return final_rows, stratum_summary


def build_calendar_master_rows(start_month=WINDOW_START_MONTH, end_month=WINDOW_END_MONTH):
    """Builds the 971-row canonical calendar_master_v1 table (1946-01..2026-11) with cutoff roles and verified non-material regime flags. Pure function."""
    rows = []
    y0, m0 = int(start_month[:4]), int(start_month[5:7])
    y1, m1 = int(end_month[:4]), int(end_month[5:7])
    y, m = y0, m0
    while (y, m) <= (y1, m1):
        ym = f"{y:04d}-{m:02d}"
        rows.append({
            "month": ym,
            "year": str(y),
            "month_num": f"{m:02d}",
            "in_equity_window_2000_on": "yes" if ym >= "2000-01" else "no",
            "cutoff_2018_role": "in_cutoff_train_months" if ym <= "2018-12" else "future_post_cutoff_months",
            "cutoff_2022_role": "in_cutoff_train_months" if ym <= "2022-12" else "future_post_cutoff_months",
            "closed_until_precovid_selection": "yes" if "2019-01" <= ym <= "2022-12" else "no",
            "twse_price_limit_regime": "pct_7" if ym <= "2015-05" else "pct_10",
            "asc842_regime": "pre_asc842" if ym <= "2018-12" else "post_asc842",
            "m1_reg_d_break_flag": "pre_reg_d" if ym <= "2020-04" else "post_reg_d_m1_discontinuous_use_m2",
        })
        m += 1
        if m > 12:
            m = 1
            y += 1
    return rows


def build_stage3_train_sample_draws(
    entity_master_rows,
    *,
    master_seed,
    tw_train_per_stratum=60,
    us_vc_target=30,
    us_non_vc_per_stratum=5,
):
    """Pure deterministic Stage 3 training-side stratified nested-prefix draw generator (STRICTLY side=='train_company').

    Produces:
      1. `nested_order_rows`: EVERY training company across all strata with its deterministic `stratum_draw_rank` (1..N_train_h).
      2. `batch1_rows`: Prioritized Stage 3 free-only Batch-1 training sample:
         - Taiwan: `tw_train_per_stratum` (60) per TW stratum across all 4 TW strata (240 total, full multi-stratum power FREE!).
         - US: `us_vc_target` (30) from `S00_very_complete` plus `us_non_vc_per_stratum` across non-VC US strata (~20%+ exploration share) ordered deterministically for daily free AV quota resumes.
    Refuses immediately if any non-train company slips into the output. Pure function.
    """
    train_rows = [r for r in canonical_sort_records(entity_master_rows, ("entity_id",)) if r.get("side") == "train_company"]
    if not train_rows:
        raise ValueError("No train_company rows found in entity_master_rows")

    by_stratum = {}
    for r in train_rows:
        by_stratum.setdefault(r["sampling_stratum_id"], []).append(r)

    rng = make_named_rng(str(master_seed), "stage3_batch1_draw")
    nested_order_rows = []
    tw_draws = []
    us_vc_draws = []
    us_explore_draws = []

    for sid in sorted(by_stratum):
        members = list(by_stratum[sid])
        rng.shuffle(members)
        n_train_h = len(members)
        is_tw = all(m.get("jurisdiction_exchange") == "TW" for m in members)
        is_vc = sid == "S00_very_complete"
        if is_tw:
            n_target = min(int(tw_train_per_stratum), n_train_h)
            role = "tw_batch1_stratum_floor"
            explore_flag = "no" if "active" in sid else "yes"
        elif is_vc:
            n_target = min(int(us_vc_target), n_train_h)
            role = "us_very_complete_anchor"
            explore_flag = "no"
        else:
            n_target = min(int(us_non_vc_per_stratum), n_train_h)
            role = "us_exploration_stratum"
            explore_flag = "yes"

        draw_prob = n_target / float(n_train_h) if n_target > 0 else 0.0
        ipw = (1.0 / draw_prob) if draw_prob > 0.0 else 0.0

        for rank, m in enumerate(members, start=1):
            if m.get("side") != "train_company":
                raise LockViolationError(f"Non-train entity {m.get('entity_id')} entered Stage 3 draw!")
            nested_rec = {
                "entity_id": m["entity_id"],
                "jurisdiction_exchange": m["jurisdiction_exchange"],
                "primary_symbol": m["primary_symbol"],
                "sec_cik": m.get("sec_cik", ""),
                "active_or_delisted": m.get("active_or_delisted", ""),
                "ipo_date": m.get("ipo_date", ""),
                "delisting_date": m.get("delisting_date", ""),
                "sampling_stratum_id": sid,
                "side": m["side"],
                "train_cv_fold": m["train_cv_fold"],
                "stratum_train_n": str(n_train_h),
                "stratum_draw_rank": str(rank),
            }
            nested_order_rows.append(nested_rec)
            if rank <= n_target:
                b1 = dict(nested_rec)
                b1["batch1_role"] = role
                b1["exploration_flag"] = explore_flag
                b1["source_id"] = "twse_taiwan" if is_tw else "alpha_vantage"
                b1["stratum_batch1_n"] = str(n_target)
                b1["draw_probability"] = f"{draw_prob:.8f}"
                b1["ipw_weight"] = f"{ipw:.6f}"
                if is_tw:
                    tw_draws.append(b1)
                elif is_vc:
                    us_vc_draws.append(b1)
                else:
                    us_explore_draws.append(b1)

    # Interleave Taiwan strata round-robin by rank (so even a partial run covers all 4 TW strata evenly!)
    tw_draws.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    # Interleave US draws so every 5 US companies include 4 VC + 1 exploration (20% exploration even on Day 1!)
    us_vc_draws.sort(key=lambda r: int(r["stratum_draw_rank"]))
    us_explore_draws.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    us_interleaved = []
    iv, ie = 0, 0
    while iv < len(us_vc_draws) or ie < len(us_explore_draws):
        for _ in range(4):
            if iv < len(us_vc_draws):
                us_interleaved.append(us_vc_draws[iv])
                iv += 1
        if ie < len(us_explore_draws):
            us_interleaved.append(us_explore_draws[ie])
            ie += 1

    batch1_rows = []
    for p_rank, rec in enumerate(tw_draws + us_interleaved, start=1):
        rec["batch1_priority_rank"] = str(p_rank)
        batch1_rows.append(rec)
    return nested_order_rows, batch1_rows


def _write_tsv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(columns), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({c: r.get(c, "") for c in columns})


def run_lock_splits(paths, config, argv, confirm_fn=None):
    """Gate 1 `lock-splits`: freezes immutable entity_master_v1.tsv, calendar_master_v1.tsv, split_manifest_v1.json, and opening_ledger.tsv."""
    err = _check_gate1_config_present(config)
    if config.get("dry_run", False):
        print("segment\tlock-splits\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate1' if not err else err}")
        print("planned_outputs\tlocks/entity_master_v1.tsv, locks/calendar_master_v1.tsv, locks/split_manifest_v1.json, locks/opening_ledger.tsv")
        print("requests_sent\t0")
        return 0
    if err:
        print(f"refused\tlock-splits cannot run: {err}")
        return 2

    catalog_path = paths["processed_dir"] / "entity_catalog_unsplit.tsv"
    if not catalog_path.is_file():
        print(f"refused\tMissing Stage 1 unsplit catalog: {catalog_path}")
        return 2

    locks_dir = paths["processed_dir"] / "locks"
    entity_master_path = locks_dir / "entity_master_v1.tsv"
    calendar_master_path = locks_dir / "calendar_master_v1.tsv"
    manifest_path = locks_dir / "split_manifest_v1.json"
    ledger_path = locks_dir / "opening_ledger.tsv"

    # Unconditionally refuse overwriting frozen locks even under --overwrite!
    for frozen_target in (entity_master_path, calendar_master_path, manifest_path):
        if frozen_target.exists():
            try:
                assert_not_frozen_overwrite(frozen_target)
            except LockViolationError as exc:
                print(f"refused\t{exc}")
                return 2

    with open(catalog_path, encoding="utf-8", newline="") as fh:
        catalog_rows = list(csv.DictReader(fh, delimiter="\t"))

    g1_05 = config["decisions"]["G1-05_locked_split"]
    g1_07 = config["decisions"]["G1-07_strata_and_very_complete_cut"]
    master_seed = str(g1_05["master_seed"])
    test_share_p = float(g1_05["test_share_p"])
    k_folds = int(g1_05["train_cv_folds_K"])
    min_pop = int(g1_07["min_stratum_population"])
    required_floor = min_stratum_population_for_exact_split(test_share_p, min_per_side=30)
    if min_pop < required_floor:
        print(f"refused\tmin_stratum_population={min_pop} < required {required_floor} for p={test_share_p}")
        return 2

    entity_rows, stratum_summary = build_locked_entity_master_rows(
        catalog_rows,
        master_seed=master_seed,
        test_share_p=test_share_p,
        min_stratum_population=min_pop,
        train_cv_folds=k_folds,
    )
    calendar_rows = build_calendar_master_rows(WINDOW_START_MONTH, WINDOW_END_MONTH)

    locks_dir.mkdir(parents=True, exist_ok=True)
    _write_tsv(entity_master_path, ENTITY_MASTER_COLUMNS, entity_rows)
    _write_tsv(calendar_master_path, CALENDAR_MASTER_COLUMNS, calendar_rows)

    n_train = sum(1 for r in entity_rows if r["side"] == "train_company")
    n_test = sum(1 for r in entity_rows if r["side"] == "locked_test_company")
    n_vc = sum(1 for r in entity_rows if r["is_very_complete_v1"] == "yes")
    min_test_stratum = min(s["n_locked_test"] for s in stratum_summary)
    min_train_stratum = min(s["n_train"] for s in stratum_summary)

    g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    manifest = {
        "schema_version": "1.0",
        "frozen": True,
        "frozen_date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d"),
        "authorized_by_log_entries": config.get("authorized_by_log_entries", []),
        "master_seed": master_seed,
        "test_share_p": test_share_p,
        "train_cv_folds_K": k_folds,
        "min_stratum_population": min_pop,
        "n_total_entities": len(entity_rows),
        "n_train_companies": n_train,
        "n_locked_test_companies": n_test,
        "actual_global_test_share": round(n_test / len(entity_rows), 6),
        "n_very_complete_v1": n_vc,
        "n_strata": len(stratum_summary),
        "min_locked_test_in_any_stratum": min_test_stratum,
        "min_train_in_any_stratum": min_train_stratum,
        "n_calendar_months": len(calendar_rows),
        "sha256": {
            "entity_catalog_unsplit_tsv": sha256_file(catalog_path),
            "entity_master_v1_tsv": sha256_file(entity_master_path),
            "calendar_master_v1_tsv": sha256_file(calendar_master_path),
            "gate1_parameters_v1_json": sha256_file(g1_param_path) if g1_param_path.is_file() else "",
        },
        "strata": stratum_summary,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    append_opening_ledger_row(
        ledger_path,
        actor="AI (Gemini 4 Neon in Antigravity)",
        event_type="LOCK_CREATED_GATE1",
        artifact_version="v1",
        cutoff_or_scope=f"11681_entities_26_strata_p0.20_seed{master_seed}",
        authorized_by_log_entry="161, 163",
        notes=f"Froze entity_master_v1.tsv (train={n_train}, locked_test={n_test}, min_test_stratum={min_test_stratum}), calendar_master_v1.tsv (971 mo), and split_manifest_v1.json. Zero equity prices touched.",
    )

    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    for ds_name, ds_path, n_rows, notes in (
        ("entity_master_v1", entity_master_path, len(entity_rows), f"Frozen Gate 1 entity split master ({len(stratum_summary)} strata, train={n_train}, locked_test={n_test})"),
        ("calendar_master_v1", calendar_master_path, len(calendar_rows), "Frozen Gate 1 monthly calendar master (1946-01..2026-11) with cutoff and non-material regime flags"),
        ("split_manifest_v1", manifest_path, len(stratum_summary), "Frozen Gate 1 split manifest with stratum counts and SHA-256 lock hashes"),
    ):
        append_dataset_index_row(
            paths["dataset_index"],
            {
                "dataset_id": ds_name,
                "stage": "Gate 1 (lock-splits)",
                "relative_path": str(ds_path.relative_to(paths["repo_root"])),
                "row_count": str(n_rows),
                "sha256": sha256_file(ds_path),
                "fetch_date": today,
                "keeping_class": "keep",
                "notes": notes,
            },
        )

    rec = build_run_record_dict(
        segment="lock-splits",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(catalog_path,),
        output_paths=(entity_master_path, calendar_master_path, manifest_path),
        parameters_file=g1_param_path if g1_param_path.is_file() else None,
        summary={
            "n_total_entities": len(entity_rows),
            "n_train_companies": n_train,
            "n_locked_test_companies": n_test,
            "n_strata": len(stratum_summary),
            "min_locked_test_in_any_stratum": min_test_stratum,
            "min_train_in_any_stratum": min_train_stratum,
            "requests_sent": 0,
        },
    )
    write_run_record(paths["run_records_dir"] / "lock_splits_run_record.json", rec)
    print(format_safe_aggregate_summary({
        "segment": "lock-splits",
        "status": "FROZEN_V1",
        "n_total_entities": len(entity_rows),
        "n_train_companies": n_train,
        "n_locked_test_companies": n_test,
        "n_very_complete_v1": n_vc,
        "n_strata": len(stratum_summary),
        "min_locked_test_in_any_stratum": min_test_stratum,
        "min_train_in_any_stratum": min_train_stratum,
        "requests_sent": 0,
    }))
    return 0


def run_draw_samples(paths, config, argv, confirm_fn=None):
    """Stage 3 `draw-samples`: creates deterministic training-side nested-prefix draw order and free-only Batch-1 sample list (ZERO locked test entities)."""
    err = _check_gate1_config_present(config)
    if config.get("dry_run", False):
        print("segment\tdraw-samples\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate1' if not err else err}")
        print("planned_outputs\tstage3_nested_draw_order_train.tsv, stage3_batch1_train_sample.tsv")
        print("requests_sent\t0")
        return 0
    if err:
        print(f"refused\tdraw-samples cannot run: {err}")
        return 2

    entity_master_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    if not entity_master_path.is_file():
        print(f"refused\tMissing frozen entity_master_v1.tsv: run lock-splits first")
        return 2

    with open(entity_master_path, encoding="utf-8", newline="") as fh:
        master_rows = list(csv.DictReader(fh, delimiter="\t"))

    g1_05 = config["decisions"]["G1-05_locked_split"]
    g1_08 = config["decisions"].get("G1-08_batch1_free_only_design", {})
    master_seed = str(g1_05["master_seed"])
    tw_per_stratum = int(g1_08.get("tw_batch1_train_per_stratum", 60))

    nested_rows, batch1_rows = build_stage3_train_sample_draws(
        master_rows,
        master_seed=master_seed,
        tw_train_per_stratum=tw_per_stratum,
        us_vc_target=30,
        us_non_vc_per_stratum=5,
    )

    nested_cols = (
        "entity_id", "jurisdiction_exchange", "primary_symbol", "sec_cik", "active_or_delisted",
        "ipo_date", "delisting_date", "sampling_stratum_id", "side", "train_cv_fold",
        "stratum_train_n", "stratum_draw_rank",
    )
    batch1_cols = (
        "batch1_priority_rank", *nested_cols, "batch1_role", "exploration_flag",
        "source_id", "stratum_batch1_n", "draw_probability", "ipw_weight",
    )

    nested_path = paths["processed_dir"] / "stage3_nested_draw_order_train.tsv"
    batch1_path = paths["processed_dir"] / "stage3_batch1_train_sample.tsv"

    if nested_path.exists() and batch1_path.exists() and not config.get("overwrite", False):
        print(format_safe_aggregate_summary({
            "segment": "draw-samples",
            "status": "retained_existing",
            "n_nested_train_rows": len(nested_rows),
            "n_batch1_train_rows": len(batch1_rows),
            "requests_sent": 0,
        }))
        return 0

    _write_tsv(nested_path, nested_cols, nested_rows)
    _write_tsv(batch1_path, batch1_cols, batch1_rows)

    n_tw = sum(1 for r in batch1_rows if r["jurisdiction_exchange"] == "TW")
    n_us = sum(1 for r in batch1_rows if r["jurisdiction_exchange"] == "US")
    n_us_exp = sum(1 for r in batch1_rows if r["jurisdiction_exchange"] == "US" and r["exploration_flag"] == "yes")
    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    append_dataset_index_row(
        paths["dataset_index"],
        {
            "dataset_id": "stage3_nested_draw_order_train",
            "stage": "Stage 3 (draw-samples)",
            "relative_path": str(nested_path.relative_to(paths["repo_root"])),
            "row_count": str(len(nested_rows)),
            "sha256": sha256_file(nested_path),
            "fetch_date": today,
            "keeping_class": "keep",
            "notes": "Deterministic training-side nested-prefix permutation across all 9,344 train companies (0 locked test)",
        },
    )
    append_dataset_index_row(
        paths["dataset_index"],
        {
            "dataset_id": "stage3_batch1_train_sample",
            "stage": "Stage 3 (draw-samples)",
            "relative_path": str(batch1_path.relative_to(paths["repo_root"])),
            "row_count": str(len(batch1_rows)),
            "sha256": sha256_file(batch1_path),
            "fetch_date": today,
            "keeping_class": "keep",
            "notes": f"Stage 3 free-only Batch-1 training sample (TW={n_tw} across 4 strata, US={n_us} incl. {n_us_exp} exploration; 0 locked test)",
        },
    )

    g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    rec = build_run_record_dict(
        segment="draw-samples",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(entity_master_path,),
        output_paths=(nested_path, batch1_path),
        parameters_file=g1_param_path if g1_param_path.is_file() else None,
        summary={"n_nested_train": len(nested_rows), "n_batch1_tw": n_tw, "n_batch1_us": n_us, "n_locked_test_drawn": 0, "requests_sent": 0},
    )
    write_run_record(paths["run_records_dir"] / "draw_samples_run_record.json", rec)
    print(format_safe_aggregate_summary({
        "segment": "draw-samples",
        "status": "ok",
        "n_nested_train": len(nested_rows),
        "n_batch1_total": len(batch1_rows),
        "n_batch1_tw": n_tw,
        "n_batch1_us": n_us,
        "n_batch1_us_exploration": n_us_exp,
        "n_locked_test_drawn": 0,
        "requests_sent": 0,
    }))
    return 0


def detect_us_splits_needed_from_monthly_adjusted(
    adj_doc,
    *,
    nodiv_tol=0.002,
    div_tol=0.025,
    cum_tol=0.02,
):
    """Fail-closed detector deciding from Alpha Vantage `TIME_SERIES_MONTHLY_ADJUSTED` JSON alone whether a `SPLITS` API call is needed. Pure function."""
    if not isinstance(adj_doc, dict):
        return True, "invalid_payload_fetch_splits"
    if "Monthly Adjusted Time Series" not in adj_doc:
        if any(k in adj_doc for k in ("Error Message", "Note", "Information")):
            return False, "provider_error_or_notice_skip_splits"
        return True, "missing_monthly_series_fetch_splits"
    ts = adj_doc.get("Monthly Adjusted Time Series")
    if not isinstance(ts, dict):
        return True, "invalid_monthly_series_fetch_splits"
    if len(ts) == 0:
        return False, "empty_monthly_series_skip_splits"

    rows = []
    for dt_str, rec in sorted(ts.items()):
        if not isinstance(rec, dict):
            continue
        try:
            c = float(rec.get("4. close") or 0.0)
            ac = float(rec.get("5. adjusted close") or 0.0)
            div = float(rec.get("7. dividend amount") or 0.0)
        except (TypeError, ValueError):
            continue
        if math.isfinite(c) and math.isfinite(ac) and math.isfinite(div) and c > 0.0 and ac > 0.0 and div >= 0.0:
            rows.append((dt_str, c, ac, div))

    if len(rows) >= 1:
        _, last_c, last_ac, _ = rows[-1]
        if abs((last_ac / last_c) - 1.0) > float(cum_tol):
            return True, "terminal_bar_adj_close_mismatch"

    if len(rows) < 2:
        return False, "single_month_no_prior_bar"

    cum_div_factor = 1.0
    for i in range(1, len(rows)):
        _, cp, acp, _ = rows[i - 1]
        _, cc, acc, dc = rows[i]
        gross_fac = (acc / cc) / (acp / cp)
        if dc == 0.0:
            if abs(gross_fac - 1.0) > float(nodiv_tol):
                return True, "nodiv_factor_jump"
        else:
            df = (cc + dc) / cc
            cum_div_factor *= df
            if abs((gross_fac / df) - 1.0) > float(div_tol):
                return True, "div_month_factor_jump"

    actual_cum = (rows[-1][2] / rows[-1][1]) / (rows[0][2] / rows[0][1])
    if cum_div_factor > 0.0 and abs((actual_cum / cum_div_factor) - 1.0) > float(cum_tol):
        return True, "cumulative_factor_drift"
    return False, "verified_zero_split"


def resolve_adaptive_splits_from_monthly_file(adj_dest, spl_dest, sym):
    """Evaluates `adj_dest` in memory and writes an explicit verified empty `*_splits.json` when zero splits are proven, returning `(needs_splits_fetch, reason)`."""
    try:
        adj_doc = json.loads(Path(adj_dest).read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return True, "json_read_error_fetch_splits"
    needs_spl, reason = detect_us_splits_needed_from_monthly_adjusted(adj_doc)
    is_notice_only = isinstance(adj_doc, dict) and "Monthly Adjusted Time Series" not in adj_doc and any(
        k in adj_doc for k in ("Information", "Note")
    )
    if not needs_spl and not is_notice_only:
        Path(spl_dest).parent.mkdir(parents=True, exist_ok=True)
        Path(spl_dest).write_text(
            json.dumps({"symbol": str(sym).upper(), "data": [], "split_source": f"adaptive_{reason}"}, indent=2) + "\n",
            encoding="utf-8",
        )
    return needs_spl, reason


def _count_av_api_calls_on_date(download_index_path, date_prefix):
    """Counts Alpha Vantage /query? API requests logged in Download index.tsv on `date_prefix` (YYYY-MM-DD). Pure given file state."""
    p = Path(download_index_path)
    if not p.is_file():
        return 0
    count = 0
    with open(p, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if (
                row.get("source_id") == "alpha_vantage"
                and str(row.get("requested_at", "")).startswith(date_prefix)
                and "/query?" in str(row.get("redacted_url", ""))
            ):
                count += 1
    return count


def _year_bounds_for_tw_entity(row, start_year_floor=2004, end_year_cap=2026):
    """Computes inclusive [start_yr, end_yr] to fetch TWSE FMSRFK without wasting requests on pre-IPO or post-delisting years. Pure function."""
    s_yr = int(start_year_floor)
    e_yr = int(end_year_cap)
    ipo = str(row.get("ipo_date") or "").strip()
    if len(ipo) >= 4 and ipo[:4].isdigit():
        s_yr = max(s_yr, int(ipo[:4]))
    delist = str(row.get("delisting_date") or "").strip()
    if len(delist) >= 4 and delist[:4].isdigit():
        e_yr = min(e_yr, int(delist[:4]))
    if s_yr > e_yr:
        return []
    return list(range(s_yr, e_yr + 1))


def find_reused_primary_symbols(entity_master_rows):
    """Identifies `(jurisdiction_exchange, primary_symbol_upper)` keys shared by >1 legal issuer in `entity_master_rows` (e.g., 13 recycled US tickers including 5 cross-side pairs). Pure function."""
    grouped = {}
    for row in entity_master_rows:
        jx = str(row.get("jurisdiction_exchange", "")).strip().upper()
        sym = str(row.get("primary_symbol", "")).strip().upper()
        if not jx or not sym:
            continue
        grouped.setdefault((jx, sym), []).append(row)
    return {
        k: sorted(rows, key=lambda r: str(r.get("entity_id", "")))
        for k, rows in grouped.items()
        if len(rows) > 1
    }


def find_cross_side_symbol_collisions(entity_master_rows):
    """Identifies `(jurisdiction_exchange, symbol_upper)` keys appearing across >1 side (scanning BOTH `primary_symbol` and `all_symbols`). Pure function."""
    grouped = {}
    for row in entity_master_rows:
        jx = str(row.get("jurisdiction_exchange", "")).strip().upper()
        if not jx:
            continue
        for sym in _extract_row_symbols(row):
            grouped.setdefault((jx, sym), []).append(row)
    collisions = {}
    for k, rows in grouped.items():
        sides = {str(r.get("side", "")).strip() for r in rows if str(r.get("side", "")).strip()}
        if len(sides) > 1:
            unique_rows = {str(r.get("entity_id", "")): r for r in rows}
            collisions[k] = sorted(unique_rows.values(), key=lambda r: str(r.get("entity_id", "")))
    return collisions


def _extract_row_symbols(row):
    """Returns normalized non-empty uppercase symbols from both `primary_symbol` and `all_symbols`. Pure function."""
    syms = set()
    p = str(row.get("primary_symbol", "")).strip().upper()
    if p:
        syms.add(p)
    raw_all = str(row.get("all_symbols", "") or "")
    for sep in ("|", ",", ";"):
        raw_all = raw_all.replace(sep, " ")
    for tok in raw_all.split():
        cleaned = tok.strip().upper()
        if cleaned:
            syms.add(cleaned)
    return syms


def count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows):
    """Dynamically audits fetched TWSE FMSRFK and Alpha Vantage US price files on disk against frozen `entity_master_rows` (fixes S-4).

    Inspects BOTH `primary_symbol` and secondary `all_symbols` for every entity. If a symbol on disk maps to ANY `locked_test_company`
    (including recycled symbols shared across sides), it increments `locked_test_companies_touched`; symbols absent from `entity_master_rows`
    increment `unknown_symbols_on_disk`. Pure given directory state.
    """
    tw_sides_by_sym = {}
    us_sides_by_sym = {}
    for r in entity_master_rows:
        jx = str(r.get("jurisdiction_exchange", "")).strip().upper()
        side = str(r.get("side", "")).strip()
        target_map = tw_sides_by_sym if jx == "TW" else (us_sides_by_sym if jx == "US" else None)
        if target_map is None:
            continue
        for sym in _extract_row_symbols(r):
            target_map.setdefault(sym, set()).add(side)

    tw_syms = sorted({p.stem.split("_")[0].strip().upper() for p in Path(tw_fms_dir).glob("*.json")}) if Path(tw_fms_dir).is_dir() else []
    us_syms = sorted(
        {
            p.name.replace("_monthly_adj.json", "").replace("_splits.json", "").strip().upper()
            for p in Path(av_us_dir).glob("*.json")
            if p.name.endswith("_monthly_adj.json") or p.name.endswith("_splits.json")
        }
    ) if Path(av_us_dir).is_dir() else []

    locked_touched = 0
    unknown = 0
    unknown_list = []
    locked_list = []
    for sym in tw_syms:
        sides = tw_sides_by_sym.get(sym)
        if not sides:
            unknown += 1
            unknown_list.append(f"TW:{sym}")
        elif any(s != "train_company" for s in sides):
            locked_touched += 1
            locked_list.append(f"TW:{sym}")
    for sym in us_syms:
        sides = us_sides_by_sym.get(sym)
        if not sides:
            unknown += 1
            unknown_list.append(f"US:{sym}")
        elif any(s != "train_company" for s in sides):
            locked_touched += 1
            locked_list.append(f"US:{sym}")
    return {
        "tw_companies_on_disk": len(tw_syms),
        "us_companies_on_disk": len(us_syms),
        "locked_test_companies_touched": locked_touched,
        "unknown_symbols_on_disk": unknown,
        "locked_symbols_detected": locked_list,
        "unknown_symbols_detected": unknown_list,
    }


def select_train_entities_for_fetch(
    requested_entity_ids,
    *,
    jurisdiction_exchange,
    side_by_id,
    nested_train_rows,
    batch1_rows,
):
    """Selects explicitly requested `train_company` rows in exact caller order (`DEF-24`), failing closed on non-train or unknown entities. Pure function."""
    nested_by_id = {}
    for row in nested_train_rows or ():
        nested_by_id.setdefault(row["entity_id"], row)
    batch1_by_id = {}
    for row in batch1_rows or ():
        batch1_by_id.setdefault(row["entity_id"], row)

    selected = []
    seen_ids = set()
    for raw_eid in requested_entity_ids:
        eid = str(raw_eid or "").strip()
        if not eid or eid in seen_ids:
            continue
        seen_ids.add(eid)
        if side_by_id.get(eid) != "train_company":
            raise LockViolationError(f"Refused: entity {eid} is NOT train_company in frozen entity_master_v1.tsv")
        row = nested_by_id.get(eid)
        if row is None:
            row = batch1_by_id.get(eid)
        if row is None:
            raise ValueError(f"Requested train entity {eid!r} not found in stage3_nested_draw_order_train.tsv or stage3_batch1_train_sample.tsv")
        if row.get("side") != "train_company":
            raise LockViolationError(f"Refused: entity {eid} has non-train side={row.get('side')!r}")
        if row.get("jurisdiction_exchange") == jurisdiction_exchange:
            selected.append(row)
    return selected


def run_fetch_batch_1(paths, config, argv, confirm_fn=None):
    """Stage 3 `fetch-batch-1`: resumable, retain-by-default free-source price & split collector (TWSE TWT49U + FMSRFK, and daily-capped free Alpha Vantage US; STRICTLY train_company only, ZERO individual prices printed)."""
    err = _check_gate1_config_present(config)
    if config.get("dry_run", False):
        av_q = inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=AV_DAILY_SAFE_CAP,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
        print("segment\tfetch-batch-1\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate1' if not err else err}")
        print("planned_sources\ttwse_taiwan (TWT49U 2003..2026 + FMSRFK train draw), alpha_vantage (keep-private free <=24/day train draw)")
        _print_av_quota_window_dry_run_lines(av_q, needed_calls=2)
        print("requests_sent\t0")
        return 0
    if err:
        print(f"refused\tfetch-batch-1 cannot run: {err}")
        return 2

    raw_entities = config.get("entities")
    requested_entities = [raw_entities] if isinstance(raw_entities, str) else list(raw_entities or ())

    entity_master_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    batch1_path = paths["processed_dir"] / "stage3_batch1_train_sample.tsv"
    nested_train_path = paths["processed_dir"] / "stage3_nested_draw_order_train.tsv"
    has_source_manifest = batch1_path.is_file() or (bool(requested_entities) and nested_train_path.is_file())
    if not entity_master_path.is_file() or not has_source_manifest:
        print("refused\tMissing frozen entity_master_v1.tsv or training draw manifest (run lock-splits and draw-samples first)")
        return 2

    # Verify Source registry allows twse_taiwan and alpha_vantage
    registry = load_source_registry(paths["source_registry"])
    for sid in ("twse_taiwan", "alpha_vantage"):
        reasons = check_data_fetch_allowed(registry[sid], will_write_raw_to_disk=True)
        if reasons:
            print(f"refused\tSource {sid} blocked by registry: {'; '.join(reasons)}")
            return 2

    # Build authoritative train-only entity verification set from frozen lock
    with open(entity_master_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))
    side_by_id = {r["entity_id"]: r["side"] for r in entity_master_rows}
    if batch1_path.is_file():
        with open(batch1_path, encoding="utf-8", newline="") as fh:
            batch1_rows = list(csv.DictReader(fh, delimiter="\t"))
    else:
        batch1_rows = []
    if nested_train_path.is_file():
        with open(nested_train_path, encoding="utf-8", newline="") as fh:
            nested_train_rows = list(csv.DictReader(fh, delimiter="\t"))
    else:
        nested_train_rows = []

    for r in batch1_rows:
        if side_by_id.get(r["entity_id"]) != "train_company" or r.get("side") != "train_company":
            raise LockViolationError(f"Refused: entity {r['entity_id']} is NOT train_company in frozen entity_master_v1.tsv")

    if requested_entities:
        tw_rows_selected = select_train_entities_for_fetch(
            requested_entities,
            jurisdiction_exchange="TW",
            side_by_id=side_by_id,
            nested_train_rows=nested_train_rows,
            batch1_rows=batch1_rows,
        )
        us_rows_selected = select_train_entities_for_fetch(
            requested_entities,
            jurisdiction_exchange="US",
            side_by_id=side_by_id,
            nested_train_rows=nested_train_rows,
            batch1_rows=batch1_rows,
        )
    else:
        tw_rows_selected = None
        us_rows_selected = None

    source_filter = set(config.get("sources") or [])
    do_tw = (not source_filter) or ("twse_taiwan" in source_filter)
    do_us = (not source_filter) or ("alpha_vantage" in source_filter)

    max_tw_companies = int(config.get("max_tw_companies", 12))
    max_us_companies = int(config.get("max_us_companies", 9))
    tw_start_year = int(config.get("tw_start_year", 2004))
    max_bytes = int(config.get("max_bytes", STAGE3_MAX_BYTES))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    overwrite = bool(config.get("overwrite", False))

    fetch_pages_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    raw_stage3 = paths["raw_dir"] / "stage3_prices"
    tw_twt_dir = raw_stage3 / "twse_twt49u"
    tw_fms_dir = raw_stage3 / "twse_fmsrfk"
    av_us_dir = raw_stage3 / "av_us"
    reused_primary_symbols = find_reused_primary_symbols(entity_master_rows)
    cross_side_symbol_collisions = find_cross_side_symbol_collisions(entity_master_rows)

    for d in (tw_twt_dir, tw_fms_dir, av_us_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Pre-fetch fail-closed disk lock audit (checks both primary_symbol and all_symbols; refuses locked-test or unknown files BEFORE any request)
    pre_lock_audit = count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)
    if pre_lock_audit["locked_test_companies_touched"] > 0 or pre_lock_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(
            f"Refused pre-fetch: disk audit detected locked_test={pre_lock_audit['locked_test_companies_touched']} "
            f"({pre_lock_audit['locked_symbols_detected']}), unknown={pre_lock_audit['unknown_symbols_on_disk']} "
            f"({pre_lock_audit['unknown_symbols_detected']}) under {raw_stage3}"
        )

    last_by_host = {}
    requests_sent = 0
    tw_twt_fetched = 0
    tw_twt_retained = 0
    tw_fms_fetched = 0
    tw_fms_retained = 0
    tw_fms_ok_rows = 0
    tw_companies_processed = 0
    us_companies_fetched = 0
    us_companies_retained = 0
    us_skipped_reused_symbol_guard = 0
    us_av_calls_sent = 0
    av_stopped_quota = False
    av_server_quota_error = False
    av_server_http_error = False
    av_failure_category = ""
    av_failure_reason = ""
    av_quota_window_start = None
    last_fetch_error = ""
    offline_hit = ""

    def _paced_fetch(source_id, url, dest_path, min_pause, notes, secret_values=()):
        nonlocal requests_sent, offline_hit, last_fetch_error
        last_fetch_error = ""
        if dest_path.is_file() and dest_path.stat().st_size > 0 and not overwrite:
            return "retained", 200, dest_path.stat().st_size, False
        host = urllib.parse.urlsplit(url).netloc.lower()
        wait_s = compute_wait_seconds_reusing_fetch_pages(fetch_pages_mod, time.monotonic(), last_by_host.get(host), min_pause)
        if wait_s > 0.0:
            time.sleep(wait_s)
        res = fetch_url_bounded(
            url,
            dest_path,
            fetch_pages_module=fetch_pages_mod,
            max_bytes=max_bytes,
            min_free_disk_gb=min_free_gb,
            timeout_seconds=45,
            secret_values=secret_values,
        )
        err_msg = str(res.get("error") or res.get("host_refusal") or "")
        if res.get("http_status") == 0 and ("Temporary failure in name resolution" in err_msg or "gaierror" in err_msg):
            offline_hit = f"{source_id}: {err_msg}"
            last_fetch_error = err_msg
            return "offline", 0, 0, False
        last_by_host[host] = time.monotonic()
        requests_sent += 1
        exhausted = bool(res.get("allowance_exhausted"))
        notice_tag = " [QUOTA_NOTICE_DISCARDED]" if exhausted else ""
        if source_id == "alpha_vantage" and not exhausted and dest_path.is_file():
            notice_err = detect_alpha_vantage_non_data_notice(dest_path.read_bytes())
            if notice_err:
                dest_path.unlink(missing_ok=True)
                exhausted = True
                err_msg = notice_err
                notice_tag = " [QUOTA_NOTICE_DISCARDED]"
        if exhausted:
            last_fetch_error = err_msg or str(res.get("allowance_exhausted") or "Alpha Vantage quota notice")
        elif err_msg:
            last_fetch_error = err_msg
        err_tag = f" [ERROR:{last_fetch_error}]" if (last_fetch_error and not exhausted) else ""
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": source_id,
                "redacted_url": res.get("redacted_url") or redact_url_secrets(url),
                "http_status": str(res["http_status"]),
                "bytes": str(res["bytes"]) if dest_path.is_file() else "0",
                "sha256": res["sha256"] if dest_path.is_file() else "",
                "relative_path": str(dest_path.relative_to(paths["repo_root"])) if dest_path.is_file() else "",
                "event_kind": "stage3_batch1_fetch",
                "replaces_sha256": "",
                "notes": f"{notes}{notice_tag}{err_tag}",
            },
            secret_values=secret_values,
        )
        return "fetched", res["http_status"], res["bytes"], exhausted

    # Phase A: TWSE Full-Market Annual Ex-Rights / Splits (TWT49U 2003-05-05..2026-12-31; TWSE earliest date is ROC 92/05/05)
    tw_pause = max(2.0, float(registry["twse_taiwan"].get("min_pause_seconds") or 2.0))
    av_pause = max(1.5, float(registry["alpha_vantage"].get("min_pause_seconds") or 1.5))
    if do_tw:
        for yr in range(2003, 2027):
            dest = tw_twt_dir / f"twt49u_{yr}.json"
            if yr == 2003 and dest.is_file() and not overwrite:
                # If legacy 2003-01-01 error payload exists, save clean 2003-05-05 fetch beside it without violating PRE-2 retain-by-default
                try:
                    existing_doc = json.loads(dest.read_text(encoding="utf-8"))
                    if existing_doc.get("stat") != "OK":
                        dest = tw_twt_dir / "twt49u_2003_20030505.json"
                except Exception:
                    dest = tw_twt_dir / "twt49u_2003_20030505.json"
            start_dt = "20030505" if yr == 2003 else f"{yr}0101"
            url = f"https://www.twse.com.tw/rwd/zh/exRight/TWT49U?startDate={start_dt}&endDate={yr}1231&response=json"
            action, status, _, _ = _paced_fetch("twse_taiwan", url, dest, tw_pause, f"Stage 3 TWSE full-market TWT49U ex-rights/splits ({yr})")
            if action == "offline":
                print(f"stopped\toffline_dns_failure\t{offline_hit}")
                return 1
            if action == "retained":
                tw_twt_retained += 1
            elif status == 200:
                tw_twt_fetched += 1

        # Phase B: TWSE Drawn Training-Side Monthly Prices (FMSRFK)
        if tw_rows_selected is not None:
            tw_rows = tw_rows_selected
        else:
            tw_rows = [r for r in batch1_rows if r["jurisdiction_exchange"] == "TW"][:max_tw_companies]
        for row in tw_rows:
            code = row["primary_symbol"].strip()
            years = _year_bounds_for_tw_entity(row, start_year_floor=tw_start_year, end_year_cap=2026)
            for yr in years:
                dest = tw_fms_dir / f"{code}_{yr}.json"
                url = f"https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date={yr}0101&stockNo={urllib.parse.quote(code)}"
                action, status, _, _ = _paced_fetch(
                    "twse_taiwan",
                    url,
                    dest,
                    tw_pause,
                    f"Stage 3 TWSE train FMSRFK {row['entity_id']} ({yr})",
                )
                if action == "offline":
                    print(f"stopped\toffline_dns_failure\t{offline_hit}")
                    return 1
                if action == "retained":
                    tw_fms_retained += 1
                elif status == 200:
                    tw_fms_fetched += 1
                if dest.is_file():
                    try:
                        doc = json.loads(dest.read_text(encoding="utf-8"))
                        if doc.get("stat") == "OK" and isinstance(doc.get("data"), list):
                            tw_fms_ok_rows += len(doc["data"])
                    except Exception:
                        pass
            tw_companies_processed += 1

    # Phase C: Alpha Vantage Drawn Training-Side US Monthly Adjusted + Splits (free <= 24 API calls/rolling-24h guard!)
    adaptive_splits = bool(config.get("adaptive_splits", False))
    us_splits_calls_saved = 0
    us_provider_no_data_skipped = 0
    if do_us and max_us_companies > 0:
        av_quota_window_start = inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=AV_DAILY_SAFE_CAP,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
        av_remaining_live = av_quota_window_start["effective_remaining"]
        em_syms_by_eid = {
            str(em_r.get("entity_id") or "").strip(): _extract_row_symbols(em_r)
            for em_r in entity_master_rows
        }
        av_key = None
        if us_rows_selected is not None:
            us_rows = us_rows_selected
        else:
            us_rows = [r for r in batch1_rows if r["jurisdiction_exchange"] == "US"]
        fetched_this_run = 0
        for row in us_rows:
            sym = row["primary_symbol"].strip()
            eid_r = str(row.get("entity_id") or "").strip()
            row_syms = _extract_row_symbols(row) | em_syms_by_eid.get(eid_r, set())
            if ("US", sym.upper()) in reused_primary_symbols or any(("US", s) in cross_side_symbol_collisions for s in row_syms):
                # Fail-closed guard (D-10): never query Alpha Vantage by bare ticker when 2 legal issuers or cross-side all_symbols collide
                us_skipped_reused_symbol_guard += 1
                continue
            adj_dest = av_us_dir / f"{sym}_monthly_adj.json"
            spl_dest = av_us_dir / f"{sym}_splits.json"
            both_present = (
                adj_dest.is_file() and adj_dest.stat().st_size > 0
                and spl_dest.is_file() and spl_dest.stat().st_size > 0
                and not overwrite
            )
            if both_present:
                us_companies_retained += 1
                continue
            if fetched_this_run >= max_us_companies:
                break
            needed = (0 if (adj_dest.is_file() and adj_dest.stat().st_size > 0 and not overwrite) else 1) + (
                0 if (spl_dest.is_file() and spl_dest.stat().st_size > 0 and not overwrite) else 1
            )
            if av_remaining_live < needed:
                av_stopped_quota = True
                if us_av_calls_sent == 0 and us_companies_fetched == 0:
                    av_failure_category = "pre_flight_quota_window_blocked"
                    av_failure_reason = format_quota_window_refusal_message(
                        av_quota_window_start,
                        needed_calls=needed,
                        context="fetch-batch-1",
                    )
                break
            if av_key is None:
                av_key = read_secret_at_runtime(paths["secrets_dir"], registry["alpha_vantage"]["secret_file_name"])

            adj_url = f"https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol={urllib.parse.quote(sym)}&apikey={urllib.parse.quote(av_key)}"
            adj_action, adj_status, _, adj_exhausted = _paced_fetch(
                "alpha_vantage",
                adj_url,
                adj_dest,
                av_pause,
                f"Stage 3 AV train {row['entity_id']} (monthly_adj; keep-private)",
                secret_values=(av_key,),
            )
            if adj_action == "offline":
                print(f"stopped\toffline_dns_failure\t{offline_hit}")
                print(f"error\toffline_dns_failure\t{offline_hit}", file=sys.stderr)
                config["_last_error_reason"] = f"offline_dns_failure: {offline_hit}"
                return 1
            if adj_action == "fetched":
                av_remaining_live = max(0, av_remaining_live - 1)
                us_av_calls_sent += 1
            if adj_exhausted:
                av_stopped_quota = True
                av_server_quota_error = True
                av_failure_category = "server_quota_notice"
                av_failure_reason = (
                    f"fetch-batch-1 hit Alpha Vantage server quota notice on monthly_adj after {us_av_calls_sent} AV call(s) "
                    f"({us_companies_fetched} US companies completed): {last_fetch_error}"
                )
                break
            if adj_action == "fetched" and (adj_status != 200 or last_fetch_error or not adj_dest.is_file()):
                av_server_http_error = True
                av_failure_category = "server_http_error"
                av_failure_reason = f"fetch-batch-1 AV monthly_adj failed: status={adj_status} err={last_fetch_error or 'missing_file'}"
                break

            spl_cached = spl_dest.is_file() and spl_dest.stat().st_size > 0 and not overwrite
            fetch_spl_http = not spl_cached
            if adaptive_splits and fetch_spl_http and adj_dest.is_file():
                need_spl_http, spl_reason = resolve_adaptive_splits_from_monthly_file(adj_dest, spl_dest, sym)
                if not need_spl_http:
                    us_splits_calls_saved += 1
                    if spl_reason in ("provider_error_or_notice_skip_splits", "empty_monthly_series_skip_splits"):
                        us_provider_no_data_skipped += 1
                    fetch_spl_http = False

            if fetch_spl_http:
                spl_url = f"https://www.alphavantage.co/query?function=SPLITS&symbol={urllib.parse.quote(sym)}&apikey={urllib.parse.quote(av_key)}"
                spl_action, spl_status, _, spl_exhausted = _paced_fetch(
                    "alpha_vantage",
                    spl_url,
                    spl_dest,
                    av_pause,
                    f"Stage 3 AV train {row['entity_id']} (splits; keep-private)",
                    secret_values=(av_key,),
                )
                if spl_action == "offline":
                    print(f"stopped\toffline_dns_failure\t{offline_hit}")
                    print(f"error\toffline_dns_failure\t{offline_hit}", file=sys.stderr)
                    config["_last_error_reason"] = f"offline_dns_failure: {offline_hit}"
                    return 1
                if spl_action == "fetched":
                    av_remaining_live = max(0, av_remaining_live - 1)
                    us_av_calls_sent += 1
                if spl_exhausted:
                    av_stopped_quota = True
                    av_server_quota_error = True
                    av_failure_category = "server_quota_notice"
                    av_failure_reason = (
                        f"fetch-batch-1 hit Alpha Vantage server quota notice on splits after {us_av_calls_sent} AV call(s) "
                        f"({us_companies_fetched} US companies completed): {last_fetch_error}"
                    )
                    break
                if spl_action == "fetched" and (spl_status != 200 or last_fetch_error or not spl_dest.is_file()):
                    av_server_http_error = True
                    av_failure_category = "server_http_error"
                    av_failure_reason = f"fetch-batch-1 AV splits failed: status={spl_status} err={last_fetch_error or 'missing_file'}"
                    break

            fetched_this_run += 1
            us_companies_fetched += 1

    disk_lock_audit = count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)
    if disk_lock_audit["locked_test_companies_touched"] > 0 or disk_lock_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(
            f"Refused post-fetch: dynamic disk audit detected locked_test={disk_lock_audit['locked_test_companies_touched']} "
            f"({disk_lock_audit['locked_symbols_detected']}), unknown={disk_lock_audit['unknown_symbols_on_disk']} "
            f"({disk_lock_audit['unknown_symbols_detected']}) under {raw_stage3}"
        )

    master_seed = str(
        config.get("decisions", {}).get("G1-05_locked_split", {}).get("master_seed")
        or config.get("seed", "20261211")
    )
    av_quota_window_after = (
        inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=AV_DAILY_SAFE_CAP,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
        if do_us
        else None
    )
    b1_status = (
        "failed_av_server_quota_notice"
        if av_server_quota_error
        else (
            "failed_av_http_error"
            if av_server_http_error
            else (
                "refused_av_quota_window"
                if av_failure_category == "pre_flight_quota_window_blocked"
                else ("ok_quota_guarded" if av_stopped_quota else "ok")
            )
        )
    )
    summary = {
        "segment": "fetch-batch-1",
        "status": b1_status,
        "tw_twt49u_fetched": tw_twt_fetched,
        "tw_twt49u_retained": tw_twt_retained,
        "tw_companies_processed": tw_companies_processed,
        "tw_fmsrfk_files_fetched": tw_fms_fetched,
        "tw_fmsrfk_files_retained": tw_fms_retained,
        "tw_fmsrfk_monthly_rows_total": tw_fms_ok_rows,
        "us_companies_fetched_now": us_companies_fetched,
        "us_companies_retained": us_companies_retained,
        "us_skipped_reused_symbol_guard": us_skipped_reused_symbol_guard,
        "us_av_calls_sent_now": us_av_calls_sent,
        "us_splits_calls_saved": us_splits_calls_saved,
        "us_provider_no_data_skipped": us_provider_no_data_skipped,
        "adaptive_splits": adaptive_splits,
        "av_stopped_daily_cap": str(av_stopped_quota),
        "av_failure_category": av_failure_category,
        "av_failure_reason": av_failure_reason,
        "av_quota_window_after": av_quota_window_after,
        "locked_test_companies_touched": disk_lock_audit["locked_test_companies_touched"],
        "unknown_symbols_on_disk": disk_lock_audit["unknown_symbols_on_disk"],
        "dynamically_counted_tw_companies_on_disk": disk_lock_audit["tw_companies_on_disk"],
        "dynamically_counted_us_companies_on_disk": disk_lock_audit["us_companies_on_disk"],
        "requests_sent": requests_sent,
    }
    cfg_file_raw = str(config.get("_config_file") or "").strip()
    cfg_file_p = Path(cfg_file_raw) if cfg_file_raw else None
    if cfg_file_p is not None and cfg_file_p.is_file() and cfg_file_p.name.startswith("gate1_parameters_"):
        g1_param_path = cfg_file_p
    elif (paths["pipeline_dir"] / "gate1_parameters_v4.json").is_file():
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
    elif (paths["pipeline_dir"] / "gate1_parameters_v3.json").is_file():
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
    else:
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    rec = build_run_record_dict(
        segment="fetch-batch-1",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=tuple(p for p in (batch1_path, nested_train_path) if p.is_file()),
        output_paths=(),
        parameters_file=g1_param_path if g1_param_path.is_file() else None,
        summary=summary,
    )
    write_run_record(paths["run_records_dir"] / "fetch_batch_1_run_record.json", rec)
    print(format_safe_aggregate_summary({k: v for k, v in summary.items() if k != "av_quota_window_after"}))
    if b1_status in ("failed_av_server_quota_notice", "failed_av_http_error", "refused_av_quota_window"):
        fail_rc = 2 if av_failure_category == "pre_flight_quota_window_blocked" else 1
        tag = "refused" if fail_rc == 2 else "error"
        print(f"{tag}\t{av_failure_reason}", file=sys.stderr)
        config["_last_error_reason"] = av_failure_reason
        config["_last_error_category"] = av_failure_category
        config["_last_error_details"] = {
            "failure_category": av_failure_category,
            "av_quota_window": av_quota_window_after,
            "requests_sent": requests_sent,
            "us_av_calls_sent_now": us_av_calls_sent,
            "us_companies_fetched_now": us_companies_fetched,
        }
        if not config.get("_suppress_error_run_record", False):
            write_error_run_record(
                paths["run_records_dir"],
                segment="fetch-batch-1",
                argv=argv,
                seed_text=master_seed,
                repo_root=paths["repo_root"],
                exit_code=fail_rc,
                error_reason=av_failure_reason,
                parameters_file=g1_param_path if g1_param_path.is_file() else None,
                input_paths=tuple(p for p in (batch1_path, nested_train_path) if p.is_file()),
                extra_summary=config["_last_error_details"],
            )
            config["_error_record_written"] = True
        return fail_rc
    return 0


def _tw_roc_date_compact(raw_date):
    """Converts ROC `'113年05月30日'` or `'113/05/30'` into compact Gregorian `'20240530'` (or `''` if invalid). Pure function."""
    txt = str(raw_date or "").strip()
    if not txt:
        return ""
    for sep in ("年", "月", "日", "/"):
        txt = txt.replace(sep, "-")
    parts = [p.strip() for p in txt.split("-") if p.strip()]
    if len(parts) < 3 or not all(p.isdigit() for p in parts[:3]):
        return ""
    y_raw, m, d = int(parts[0]), int(parts[1]), int(parts[2])
    y = y_raw + (1911 if y_raw < 1900 else 0)
    if not (1990 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31):
        return ""
    return f"{y:04d}{m:02d}{d:02d}"


def fetch_twse_corporate_action_supplements(
    paths,
    *,
    open_tw_syms,
    locked_tw_syms=(),
    max_bytes=STAGE3_MAX_BYTES,
    min_free_disk_gb=DEFAULT_MIN_FREE_DISK_GB,
    overwrite=False,
    fetch_fn=None,
    sleep_fn=None,
):
    """Politely fetches TWSE full-market `TWTAUU` (`2011..2026`), full-market `TWTB8U` (`2004..2026`), and strictly open `train_company` `TWTAVUDetail` + `TWT49UDetail` JSONs (`>= 2.0s` pacing, retain-by-default, atomic JSON validation, ZERO AV/locked-test requests).

    Raises `LockViolationError` on any open/locked overlap. Aborts safely on offline DNS failures.
    """
    open_set = {str(s or "").strip().upper() for s in open_tw_syms if str(s or "").strip()}
    locked_set = {str(s or "").strip().upper() for s in locked_tw_syms if str(s or "").strip()}
    em_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    if em_path.is_file():
        with open(em_path, "r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                if str(row.get("jurisdiction_exchange") or "").strip().upper() == "TW" and str(row.get("side") or "").strip() == "locked_test_company":
                    sym_u = str(row.get("primary_symbol") or "").strip().upper()
                    if sym_u:
                        locked_set.add(sym_u)
    overlap = open_set & locked_set
    if overlap:
        raise LockViolationError(f"Refused TWSE corporate-action fetch: open_tw_syms overlaps locked_test_company: {sorted(overlap)[:5]}")

    registry = load_source_registry(paths["source_registry"])
    reasons = check_data_fetch_allowed(registry.get("twse_taiwan"), will_write_raw_to_disk=True)
    if reasons:
        raise LockViolationError(f"Refused TWSE fetch: {'; '.join(reasons)}")

    fp_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    tw_pause = max(2.0, float(registry["twse_taiwan"].get("min_pause_seconds") or 2.0))
    fetcher = fetch_fn or fetch_url_bounded
    sleeper = sleep_fn or time.sleep

    raw_s3 = paths["raw_dir"] / "stage3_prices"
    twtauu_dir = raw_s3 / "twse_twtauu"
    twtb8u_dir = raw_s3 / "twse_twtb8u"
    twtauu_det_dir = raw_s3 / "twse_twtauu_detail"
    twt49u_det_dir = raw_s3 / "twse_twt49u_detail"
    twt49u_dir = raw_s3 / "twse_twt49u"
    for d in (twtauu_dir, twtb8u_dir, twtauu_det_dir, twt49u_det_dir):
        d.mkdir(parents=True, exist_ok=True)

    last_ts = None
    stats = {
        "twtauu_fetched": 0,
        "twtauu_retained": 0,
        "twtb8u_fetched": 0,
        "twtb8u_retained": 0,
        "twtauu_detail_fetched": 0,
        "twtauu_detail_retained": 0,
        "twt49u_detail_fetched": 0,
        "twt49u_detail_retained": 0,
        "errors": 0,
        "requests_sent": 0,
        "offline_hit": "",
    }

    def _safe_tw_json_fetch(url, dest, note):
        nonlocal last_ts
        if dest.is_file() and dest.stat().st_size > 0 and not overwrite:
            return "retained"
        wait_s = compute_wait_seconds_reusing_fetch_pages(fp_mod, time.monotonic(), last_ts, tw_pause)
        if wait_s > 0.0:
            sleeper(wait_s)
        tmp = dest.parent / f".tmp_{dest.name}"
        res = fetcher(
            url,
            tmp,
            fetch_pages_module=fp_mod,
            max_bytes=max_bytes,
            min_free_disk_gb=min_free_disk_gb,
            timeout_seconds=45,
        )
        err_msg = str(res.get("error") or "")
        if res.get("http_status") == 0 and ("Temporary failure in name resolution" in err_msg or "gaierror" in err_msg):
            tmp.unlink(missing_ok=True)
            stats["offline_hit"] = err_msg
            return "offline"
        last_ts = time.monotonic()
        stats["requests_sent"] += 1
        valid_json = False
        if res.get("http_status") == 200 and tmp.is_file():
            try:
                doc = json.loads(tmp.read_text(encoding="utf-8"))
                valid_json = isinstance(doc, dict) and isinstance(doc.get("stat"), str)
            except Exception:
                valid_json = False
        if valid_json and not res.get("error"):
            tmp.replace(dest)
            rel_str = str(dest.relative_to(paths["repo_root"]))
            final_sha = res.get("sha256", "")
            final_bytes = res.get("bytes", 0)
        else:
            tmp.unlink(missing_ok=True)
            rel_str = ""
            final_sha = ""
            final_bytes = 0
            stats["errors"] += 1
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": "twse_taiwan",
                "redacted_url": res.get("redacted_url") or redact_url_secrets(url),
                "http_status": str(res.get("http_status", 0)),
                "bytes": str(final_bytes),
                "sha256": final_sha,
                "relative_path": rel_str,
                "event_kind": "stage3_twse_corp_action_supplement",
                "replaces_sha256": "",
                "notes": note if valid_json else f"{note} [INVALID_OR_ERROR_DISCARDED]",
            },
        )
        return "fetched" if valid_json else "error"

    # 1. Full-market TWTAUU annual payloads (2011..2026)
    for yr in range(2011, 2027):
        dest = twtauu_dir / f"twtauu_{yr}.json"
        url = f"https://www.twse.com.tw/exchangeReport/TWTAUU?startDate={yr}0101&endDate={yr}1231&response=json"
        act = _safe_tw_json_fetch(url, dest, f"Stage 3/4 TWSE full-market TWTAUU capital reductions ({yr})")
        if act == "offline":
            return stats
        if act == "retained":
            stats["twtauu_retained"] += 1
        elif act == "fetched":
            stats["twtauu_fetched"] += 1

    # 2. Full-market TWTB8U par-value changes (2004..2026)
    b8_dest = twtb8u_dir / "twtb8u_2004_2026.json"
    b8_url = "https://www.twse.com.tw/exchangeReport/TWTB8U?startDate=20040101&endDate=20261231&response=json"
    b8_act = _safe_tw_json_fetch(b8_url, b8_dest, "Stage 3/4 TWSE full-market TWTB8U par-value changes (2004-2026)")
    if b8_act == "offline":
        return stats
    if b8_act == "retained":
        stats["twtb8u_retained"] += 1
    elif b8_act == "fetched":
        stats["twtb8u_fetched"] += 1

    # 3. Open-train TWTAVUDetail breakdown strictly for open_set codes (ZERO locked_test queries)
    tauu_detail_seen = set()
    for p in sorted(twtauu_dir.glob("twtauu_*.json")):
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(doc, dict) or str(doc.get("stat") or "").upper() != "OK":
            continue
        flds = [str(x).strip() for x in (doc.get("fields") or [])]
        if "股票代號" not in flds:
            continue
        ci = flds.index("股票代號")
        det_i = flds.index("詳細資料") if "詳細資料" in flds else None
        for row in doc.get("data") or []:
            if not isinstance(row, list) or len(row) <= ci:
                continue
            code = str(row[ci]).strip().upper()
            if code not in open_set or code in locked_set:
                continue
            if det_i is None or det_i >= len(row):
                continue
            det_parts = [x.strip() for x in str(row[det_i] or "").split(",") if x.strip()]
            if len(det_parts) < 2 or not det_parts[1].isdigit():
                continue
            stk, fdate = det_parts[0].upper(), det_parts[1]
            if stk != code or stk not in open_set or stk in locked_set:
                continue
            if (stk, fdate) in tauu_detail_seen:
                continue
            tauu_detail_seen.add((stk, fdate))
            d_dest = twtauu_det_dir / f"{stk}_{fdate}.json"
            d_url = f"https://www.twse.com.tw/rwd/zh/reducation/TWTAVUDetail?STK_NO={urllib.parse.quote(stk)}&FILE_DATE={urllib.parse.quote(fdate)}&response=json"
            d_act = _safe_tw_json_fetch(d_url, d_dest, f"Stage 3/4 TWSE open-train TWTAVUDetail {stk} ({fdate})")
            if d_act == "offline":
                return stats
            if d_act == "retained":
                stats["twtauu_detail_retained"] += 1
            elif d_act == "fetched":
                stats["twtauu_detail_fetched"] += 1

    # 4. Open-train TWT49UDetail breakdown strictly for 2009+ open_set combined "權息" events
    qxi_seen = set()
    for p in sorted(twt49u_dir.glob("twt49u_*.json")):
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(doc, dict) or str(doc.get("stat") or "").upper() != "OK":
            continue
        flds = [str(x).strip() for x in (doc.get("fields") or [])]
        if "資料日期" not in flds or "股票代號" not in flds or "權/息" not in flds:
            continue
        di, ci, ki = flds.index("資料日期"), flds.index("股票代號"), flds.index("權/息")
        det_i = flds.index("詳細資料") if "詳細資料" in flds else None
        has_explicit_div = "息值" in flds
        if has_explicit_div:
            continue
        for row in doc.get("data") or []:
            if not isinstance(row, list) or len(row) <= max(di, ci, ki):
                continue
            if str(row[ki]).strip() != "權息":
                continue
            code = str(row[ci]).strip().upper()
            if code not in open_set or code in locked_set:
                continue
            t1_compact = ""
            if det_i is not None and det_i < len(row):
                det_parts = [x.strip() for x in str(row[det_i] or "").split(",") if x.strip()]
                if len(det_parts) >= 2 and det_parts[0].upper() == code and det_parts[1].isdigit():
                    t1_compact = det_parts[1]
            if not t1_compact:
                t1_compact = _tw_roc_date_compact(row[di])
            if not t1_compact or t1_compact < "20090101" or (code, t1_compact) in qxi_seen:
                continue
            qxi_seen.add((code, t1_compact))
            q_dest = twt49u_det_dir / f"{code}_{t1_compact}.json"
            q_url = f"https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO={urllib.parse.quote(code)}&T1={urllib.parse.quote(t1_compact)}&response=json"
            q_act = _safe_tw_json_fetch(q_url, q_dest, f"Stage 3/4 TWSE open-train TWT49UDetail 權息 {code} ({t1_compact})")
            if q_act == "offline":
                return stats
            if q_act == "retained":
                stats["twt49u_detail_retained"] += 1
            elif q_act == "fetched":
                stats["twt49u_detail_fetched"] += 1

    return stats

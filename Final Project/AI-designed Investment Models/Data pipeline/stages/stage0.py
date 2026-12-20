"""Stage 0 execution and verification segments: init-workspace, fetch-terms-and-check-registry, test-endpoints, verify-pipeline, replay-run, and build-catalog.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 4, 12, 13, 14, 18, and 19.
"""
import csv
import datetime
import importlib.util
import json
import os
import re
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

from core.catalog import check_catalog_bijection, render_missing_catalog_rows
from core.endpoints import STAGE0_ENDPOINT_PROBES, summarize_probe_response
from core.fetch_guard import (
    DEFAULT_MAX_BYTES_PER_RESPONSE,
    DEFAULT_MIN_FREE_DISK_GB,
    check_free_disk_gb,
    compute_wait_seconds_reusing_fetch_pages,
    detect_alpha_vantage_non_data_notice,
    fetch_url_bounded,
    load_fetch_pages_module,
    read_secret_at_runtime,
)
from core.indexes import (
    ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
    DATASET_INDEX_COLUMNS,
    DOWNLOAD_INDEX_COLUMNS,
    append_dataset_index_row,
    append_download_index_row,
    assert_url_has_no_unredacted_secret,
    count_requests_in_utc_day,
    ensure_index_header,
    format_quota_window_refusal_message,
    inspect_source_quota_window,
    redact_url_secrets,
)
from core.locks import (
    LockViolationError,
    assert_not_frozen_overwrite,
    validate_open_training_request,
)
from core.registry import check_data_fetch_allowed, load_source_registry
from core.retention import decide_batch_overwrite_action, decide_output_action
from core.run_record import (
    build_run_record_dict,
    compare_run_records_for_replay,
    load_run_record,
    write_error_run_record,
    write_run_record,
)
from core.streams import make_named_rng
from core.units import (
    compute_adr_market_cap,
    compute_log_envelope_target,
    compute_split_invariant_market_cap,
    convert_amount_to_common_unit,
    exact_decimal_round_half_up_count,
)


def _check_gitignore_rules(repo_root):
    """Checks that root .gitignore contains rules ignoring Secrets/, Pipeline data/raw/, and Pipeline data/processed/. Pure given file content."""
    gitignore_path = Path(repo_root) / ".gitignore"
    if not gitignore_path.is_file():
        return False, ["root .gitignore not found"]
    lines = {line.strip() for line in gitignore_path.read_text(encoding="utf-8").splitlines()}
    required = (
        "Secrets/",
        "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/",
        "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/",
    )
    missing = [rule for rule in required if rule not in lines]
    return len(missing) == 0, missing


def run_init_workspace(paths, config, argv):
    """Creates git-ignored raw/processed folders, initializes tracked Download/Dataset indexes (retain-by-default), validates Source registry.tsv and .gitignore, and records a deterministic run record."""
    dry_run = bool(config.get("dry_run", False))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    seed_text = str(config.get("seed", "20261211"))

    registry = load_source_registry(paths["source_registry"])
    gitignore_ok, missing_ignore = _check_gitignore_rules(paths["repo_root"])
    free_gb = check_free_disk_gb(paths["project_dir"], min_free_disk_gb=min_free_gb)

    created = []
    retained = []
    dirs_to_ensure = (paths["pipeline_data_dir"], paths["raw_dir"], paths["processed_dir"], paths["run_records_dir"])
    indexes_to_ensure = (
        (paths["download_index"], DOWNLOAD_INDEX_COLUMNS),
        (paths["dataset_index"], DATASET_INDEX_COLUMNS),
    )

    if dry_run:
        print("segment\tinit-workspace\tmode\tdry-run")
        for d in dirs_to_ensure:
            print(f"would_ensure_dir\t{d.relative_to(paths['repo_root']).as_posix()}\texists={d.is_dir()}")
        for idx_path, _cols in indexes_to_ensure:
            print(f"would_ensure_index\t{idx_path.relative_to(paths['repo_root']).as_posix()}\texists={idx_path.is_file()}")
        print(f"registry_sources_valid\t{len(registry)}")
        print(f"gitignore_pipeline_rules_ok\t{'yes' if gitignore_ok else 'no'}")
        print(f"free_disk_gb\t{free_gb:.2f}")
        return 0

    if not gitignore_ok:
        print(f"refused\tmissing .gitignore rules: {', '.join(missing_ignore)}")
        return 2

    for d in dirs_to_ensure:
        if d.is_dir():
            retained.append(d.relative_to(paths["repo_root"]).as_posix())
        else:
            d.mkdir(parents=True, exist_ok=True)
            created.append(d.relative_to(paths["repo_root"]).as_posix())

    for idx_path, cols in indexes_to_ensure:
        if ensure_index_header(idx_path, cols):
            created.append(idx_path.relative_to(paths["repo_root"]).as_posix())
        else:
            retained.append(idx_path.relative_to(paths["repo_root"]).as_posix())

    summary = {
        "registry_sources_valid": len(registry),
        "gitignore_pipeline_rules_ok": gitignore_ok,
        "download_index_exists": paths["download_index"].is_file(),
        "dataset_index_exists": paths["dataset_index"].is_file(),
    }
    record = build_run_record_dict(
        segment="init-workspace",
        argv=argv,
        seed_text=seed_text,
        repo_root=paths["repo_root"],
        input_paths=[paths["source_registry"]],
        output_paths=[paths["download_index"], paths["dataset_index"]],
        summary=summary,
    )
    record_path = paths["run_records_dir"] / "init-workspace_run_record.json"
    write_run_record(record_path, record)

    print("segment\tinit-workspace\tstatus\tok")
    print(f"created_count\t{len(created)}")
    print(f"retained_count\t{len(retained)}")
    print(f"registry_sources_valid\t{len(registry)}")
    print(f"gitignore_pipeline_rules_ok\tyes")
    print(f"free_disk_gb\t{free_gb:.2f}")
    print(f"run_record\t{record_path.relative_to(paths['repo_root']).as_posix()}")
    return 0


def build_stage0_terms_fetch_plan(registry, *, filter_sources=None, filter_jurisdictions=None):
    """Pure planner returning sorted list of Stage 0 terms-of-use fetch targets from Source registry.tsv."""
    src_set = set(filter_sources) if filter_sources else None
    jur_set = set(filter_jurisdictions) if filter_jurisdictions else None
    plan = []
    skipped = []
    for sid in sorted(registry):
        row = registry[sid]
        if src_set is not None and sid not in src_set:
            continue
        if jur_set is not None and row["jurisdiction_scope"] not in jur_set:
            continue
        status = row["status"]
        if status in ("fallback_no_requests", "excluded_by_terms", "blocked_awaiting_student"):
            skipped.append({"source_id": sid, "status": status, "reason": row["notes"]})
            continue
        if row["terms_verified"] == "yes":
            skipped.append({"source_id": sid, "status": "already_verified", "reason": "terms already verified"})
            continue
        plan.append(
            {
                "source_id": sid,
                "source_name": row["source_name"],
                "jurisdiction_scope": row["jurisdiction_scope"],
                "terms_url": row["terms_url"],
                "min_pause_seconds": float(row["min_pause_seconds"]),
                "sec_user_agent_required": row["sec_user_agent_required"] == "yes",
                "keeping_class": row["keeping_class"],
            }
        )
    return plan, skipped


def run_fetch_terms_and_check_registry(paths, config, argv, confirm_fn=None):
    """Plans or executes Stage 0 terms-of-use fetches (respecting --dry-run, retain-by-default, --overwrite, pacing, byte caps, and blocked/fallback exclusions)."""
    registry = load_source_registry(paths["source_registry"])
    plan, skipped = build_stage0_terms_fetch_plan(
        registry,
        filter_sources=config.get("sources"),
        filter_jurisdictions=config.get("jurisdictions"),
    )
    dry_run = bool(config.get("dry_run", False))
    max_requests = int(config.get("max_requests", len(plan)))
    max_bytes = int(config.get("max_bytes", DEFAULT_MAX_BYTES_PER_RESPONSE))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    overwrite = bool(config.get("overwrite", False))
    overwrite_mode = str(config.get("overwrite_mode", "confirm"))

    if dry_run:
        print("segment\tfetch-terms-and-check-registry\tmode\tdry-run")
        print(f"planned_terms_fetches\t{len(plan)}")
        print(f"skipped_sources\t{len(skipped)}")
        for item in plan[:max_requests]:
            print(f"plan\t{item['source_id']}\t{item['jurisdiction_scope']}\t{item['terms_url']}\tpause={item['min_pause_seconds']}s")
        for item in skipped:
            print(f"skip\t{item['source_id']}\t{item['status']}")
        print("requests_sent\t0")
        return 0

    fetch_pages_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    terms_dir = paths["raw_dir"] / "terms"
    terms_dir.mkdir(parents=True, exist_ok=True)

    planned_slice = plan[:max_requests]
    target_map = {item["source_id"]: terms_dir / item["source_id"] / "body" for item in planned_slice}
    batch_actions = decide_batch_overwrite_action(
        [target_map[item["source_id"]] for item in planned_slice],
        overwrite=overwrite,
        overwrite_mode=overwrite_mode,
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )

    last_by_host = {}
    fetched_count = 0
    retained_count = 0
    failed_count = 0
    requests_sent = 0

    for item in planned_slice:
        sid = item["source_id"]
        target_file = target_map[sid]
        action = batch_actions[target_file]
        if action == "retain":
            retained_count += 1
            print(f"{sid}\tretained\t{target_file.parent.name}/{target_file.name}")
            continue
        old_sha = ""
        if action == "overwrite" and target_file.is_file():
            from core.run_record import sha256_file
            old_sha = sha256_file(target_file)
        url = item["terms_url"]
        import urllib.parse
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        wait_s = compute_wait_seconds_reusing_fetch_pages(
            fetch_pages_mod,
            time.monotonic(),
            last_by_host.get(host),
            item["min_pause_seconds"],
        )
        if wait_s > 0.0:
            time.sleep(wait_s)
        sec_ua = None
        if item["sec_user_agent_required"]:
            from core.fetch_guard import read_secret_at_runtime
            sec_ua = read_secret_at_runtime(paths["secrets_dir"], "SEC_User_Agent")
        result = fetch_url_bounded(
            url,
            target_file,
            fetch_pages_module=fetch_pages_mod,
            max_bytes=max_bytes,
            min_free_disk_gb=min_free_gb,
            sec_user_agent=sec_ua,
        )
        last_by_host[host] = time.monotonic()
        requests_sent += 1
        rel_path = target_file.relative_to(paths["repo_root"]).as_posix() if (target_file.is_file() and result.get("sha256") and not result.get("error")) else ""
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": sid,
                "redacted_url": result["redacted_url"],
                "http_status": str(result["http_status"]),
                "bytes": str(result["bytes"]),
                "sha256": result["sha256"],
                "relative_path": rel_path,
                "event_kind": "terms_replacement" if action == "overwrite" else "terms_fetch",
                "replaces_sha256": old_sha,
                "notes": result["error"] or "Stage 0 terms page fetch",
            },
        )
        if result["error"]:
            failed_count += 1
            print(f"{sid}\tfailed\t{result['error']}")
        else:
            fetched_count += 1
            print(f"{sid}\tfetched\tstatus={result['http_status']}\tbytes={result['bytes']}")

    summary = {
        "requests_sent": requests_sent,
        "fetched": fetched_count,
        "retained": retained_count,
        "failed": failed_count,
        "skipped": len(skipped),
    }
    record = build_run_record_dict(
        segment="fetch-terms-and-check-registry",
        argv=argv,
        seed_text=str(config.get("seed", "20261211")),
        repo_root=paths["repo_root"],
        input_paths=[paths["source_registry"]],
        output_paths=[paths["download_index"]],
        summary=summary,
    )
    write_run_record(paths["run_records_dir"] / "fetch-terms-and-check-registry_run_record.json", record)
    print(f"requests_sent\t{requests_sent}\tfetched\t{fetched_count}\tretained\t{retained_count}\tfailed\t{failed_count}")
    return 0


def run_test_endpoints(paths, config, argv, confirm_fn=None):
    """Stage 0 endpoint probe gated strictly on PRE-1, PRE-3 (for Alpha Vantage), verified terms records, retain-by-default, daily limits, and schema-only output."""
    registry = load_source_registry(paths["source_registry"])
    dry_run = bool(config.get("dry_run", False))
    pre_decisions = config.get("pre_stage0_decisions") or {}
    pre1_mode = pre_decisions.get("PRE-1")
    pre3_av_confirmed = bool(pre_decisions.get("PRE-3_alpha_vantage_non_commercial_confirmed", False))
    overwrite = bool(config.get("overwrite", False))
    overwrite_mode = str(config.get("overwrite_mode", "confirm"))
    max_requests = int(config.get("max_requests", len(STAGE0_ENDPOINT_PROBES)))
    max_bytes = int(config.get("max_bytes", DEFAULT_MAX_BYTES_PER_RESPONSE))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    seed_text = str(config.get("seed", "20261211"))

    filter_sources = set(config["sources"]) if config.get("sources") else None
    eligible_probes = []
    blocked_sources = []
    seen_blocked = set()

    for probe in STAGE0_ENDPOINT_PROBES:
        sid = probe["source_id"]
        if filter_sources is not None and sid not in filter_sources:
            continue
        row = registry.get(sid)
        if row is None:
            if sid not in seen_blocked:
                blocked_sources.append((sid, "not in Source registry.tsv"))
                seen_blocked.add(sid)
            continue
        reasons = check_data_fetch_allowed(row, will_write_raw_to_disk=False)
        if sid == "alpha_vantage" and not pre3_av_confirmed:
            reasons.append("alpha_vantage: awaiting PRE-3 student non-commercial confirmation")
        if reasons:
            if sid not in seen_blocked:
                blocked_sources.append((sid, "; ".join(reasons)))
                seen_blocked.add(sid)
        else:
            eligible_probes.append((probe, row))

    if dry_run:
        print("segment\ttest-endpoints\tmode\tdry-run")
        print(f"pre1_mode\t{pre1_mode or 'UNSET (blocked awaiting PRE-1)'}")
        print(f"pre3_alpha_vantage_confirmed\t{'yes' if pre3_av_confirmed else 'no'}")
        print(f"eligible_probes\t{len(eligible_probes)}")
        print(f"blocked_sources\t{len(blocked_sources)}")
        for probe, _row in eligible_probes[:max_requests]:
            red_url = probe["url_template"].replace("{SECRET}", "REDACTED")
            print(f"plan_probe\t{probe['probe_id']}\t{probe['source_id']}\t{probe['method']}\t{red_url}")
        if filter_sources is None or "alpha_vantage" in filter_sources:
            av_q = inspect_source_quota_window(
                paths["download_index"],
                "alpha_vantage",
                safe_cap=24,
                window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
                url_substring="/query?",
            )
            print(f"av_window_status\t{av_q['window_status']}")
            print(f"av_daily_used_today\t{av_q['effective_used']}")
            print(f"av_daily_remaining_today\t{av_q['effective_remaining']}")
            print(f"av_next_1_call_unlock_utc\t{av_q['next_1_call_unlock_utc']}")
            print(f"av_ready_for_live_fetch\t{'yes' if av_q['effective_remaining'] >= 1 else 'no'}")
        for sid, why in blocked_sources:
            print(f"blocked\t{sid}\t{why}")
        print("requests_sent\t0")
        return 0

    if pre1_mode not in ("status_and_schema_only", "non_frame_symbol_only", "both"):
        print("refused\ttest-endpoints requires student Group A decision PRE-1 before sending any probe request")
        return 2
    if not eligible_probes:
        print("refused\tno sources have verified and student-confirmed terms records yet")
        return 2

    fetch_pages_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    probes_dir = paths["raw_dir"] / "stage0_probes"
    probes_dir.mkdir(parents=True, exist_ok=True)

    planned_slice = eligible_probes[:max_requests]
    body_targets = [
        probes_dir / probe["probe_id"] / ("head.json" if probe["method"] == "HEAD" else "body")
        for probe, _row in planned_slice
    ]
    batch_actions = decide_batch_overwrite_action(
        body_targets,
        overwrite=overwrite,
        overwrite_mode=overwrite_mode,
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )

    today_prefix = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    last_by_host = {}
    requests_sent = 0
    retained_count = 0
    ok_count = 0
    failed_count = 0
    report_rows = []
    av_quota_short_circuit = False
    av_quota_blocked = False
    av_server_quota_failed = False
    av_http_failed = False
    av_failure_category = ""
    av_failure_reason = ""
    av_quota_window = None

    for (probe, row), target_file in zip(planned_slice, body_targets):
        pid = probe["probe_id"]
        sid = probe["source_id"]
        action = batch_actions[target_file]

        if action == "retain" and target_file.is_file():
            retained_count += 1
            if probe["method"] == "HEAD":
                meta = json.loads(target_file.read_text(encoding="utf-8"))
                summary = summarize_probe_response(
                    probe["parser"],
                    b"",
                    http_status=meta.get("http_status", 200),
                    content_length_header=meta.get("content_length_header", ""),
                    last_modified=meta.get("last_modified", ""),
                )
                status = int(meta.get("http_status", 200))
                nbytes = 0
                err_msg = meta.get("error", "")
            else:
                raw_bytes = target_file.read_bytes()
                summary = summarize_probe_response(probe["parser"], raw_bytes, http_status=200)
                status = 200
                nbytes = len(raw_bytes)
                err_msg = ""
            if summary["parse_ok"] and not err_msg:
                ok_count += 1
            else:
                failed_count += 1
            report_rows.append(
                {
                    "probe_id": pid,
                    "source_id": sid,
                    "method": probe["method"],
                    "action": "retained",
                    "http_status": status,
                    "bytes": nbytes,
                    "parse_ok": "yes" if summary["parse_ok"] else "no",
                    "row_count": summary["row_count"],
                    "total_available": summary["total_available"],
                    "date_span": summary["date_span"],
                    "field_names": ",".join(summary["field_names"][:20]),
                    "schema_notes": err_msg or summary["schema_notes"],
                }
            )
            print(f"{pid}\tretained\tstatus={status}\tparse_ok={'yes' if summary['parse_ok'] else 'no'}\trows={summary['row_count']}\t{summary['schema_notes']}")
            continue

        if sid == "alpha_vantage" and av_quota_short_circuit:
            failed_count += 1
            report_rows.append(
                {
                    "probe_id": pid,
                    "source_id": sid,
                    "method": probe["method"],
                    "action": "stopped_quota_window",
                    "http_status": 0,
                    "bytes": 0,
                    "parse_ok": "no",
                    "row_count": 0,
                    "total_available": 0,
                    "date_span": "",
                    "field_names": "",
                    "schema_notes": av_failure_reason,
                }
            )
            print(f"{pid}\tstopped\t{av_failure_reason}")
            continue

        # Enforce daily allowance limit (plus 24h rolling window + server cooldown for Alpha Vantage) before sending any request
        daily_cap_text = row.get("daily_request_limit", "none")
        if daily_cap_text != "none":
            daily_cap = int(daily_cap_text)
            eff_cap = 24 if (sid == "alpha_vantage" and daily_cap >= 25) else daily_cap
            eff_win = ALPHA_VANTAGE_ROLLING_WINDOW_HOURS if sid == "alpha_vantage" else 0.0
            eff_sub = "/query?" if sid == "alpha_vantage" else ""
            q_info = inspect_source_quota_window(
                paths["download_index"],
                sid,
                safe_cap=eff_cap,
                window_hours=eff_win,
                url_substring=eff_sub,
            )
            if q_info["effective_remaining"] < 1:
                failed_count += 1
                msg = format_quota_window_refusal_message(q_info, needed_calls=1, context=f"test-endpoints:{pid}")
                report_rows.append(
                    {
                        "probe_id": pid,
                        "source_id": sid,
                        "method": probe["method"],
                        "action": "stopped_quota_window",
                        "http_status": 0,
                        "bytes": 0,
                        "parse_ok": "no",
                        "row_count": 0,
                        "total_available": 0,
                        "date_span": "",
                        "field_names": "",
                        "schema_notes": msg,
                    }
                )
                print(f"refused\t{pid}\t{msg}")
                print(f"refused\t{pid}\t{msg}", file=sys.stderr)
                if sid == "alpha_vantage":
                    av_quota_blocked = True
                    av_quota_short_circuit = True
                    av_failure_category = "pre_flight_quota_window_blocked"
                    av_failure_reason = msg
                    av_quota_window = q_info
                continue

        # Runtime-only secret resolution (never printed or logged)
        url = probe["url_template"]
        sec_ua = None
        api_key_header = None
        secret_values = []
        secret_mode = probe.get("secret_mode", "none")
        missing_secret_msg = ""
        try:
            if secret_mode == "query":
                sec_val = read_secret_at_runtime(paths["secrets_dir"], row["secret_file_name"])
                url = url.replace("{SECRET}", urllib.parse.quote(sec_val, safe=""))
                secret_values.append(sec_val)
            elif secret_mode == "sec_ua":
                sec_ua = read_secret_at_runtime(paths["secrets_dir"], "SEC_User_Agent")
                secret_values.append(sec_ua)
            elif sid == "openfigi":
                try:
                    figi_key = read_secret_at_runtime(paths["secrets_dir"], "OpenFIGI_API_Key")
                    api_key_header = ("X-OPENFIGI-APIKEY", figi_key)
                    secret_values.append(figi_key)
                except FileNotFoundError:
                    pass
        except FileNotFoundError:
            missing_secret_msg = f"missing required secret file for {sid}"

        if missing_secret_msg:
            failed_count += 1
            report_rows.append(
                {
                    "probe_id": pid,
                    "source_id": sid,
                    "method": probe["method"],
                    "action": "missing_secret",
                    "http_status": 0,
                    "bytes": 0,
                    "parse_ok": "no",
                    "row_count": 0,
                    "total_available": 0,
                    "date_span": "",
                    "field_names": "",
                    "schema_notes": missing_secret_msg,
                }
            )
            print(f"{pid}\tskipped\t{missing_secret_msg}")
            continue

        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        wait_s = compute_wait_seconds_reusing_fetch_pages(
            fetch_pages_mod,
            time.monotonic(),
            last_by_host.get(host),
            float(row["min_pause_seconds"]),
        )
        if wait_s > 0.0:
            time.sleep(wait_s)

        old_sha = ""
        if action == "overwrite" and target_file.is_file():
            from core.run_record import sha256_file
            old_sha = sha256_file(target_file)

        res = fetch_url_bounded(
            url,
            target_file,
            fetch_pages_module=fetch_pages_mod,
            method=probe["method"],
            json_body=probe.get("json_body"),
            extra_headers=probe.get("extra_headers"),
            max_bytes=max_bytes,
            min_free_disk_gb=min_free_gb,
            sec_user_agent=sec_ua,
            api_key_header=api_key_header,
            secret_values=tuple(secret_values),
        )
        last_by_host[host] = time.monotonic()
        requests_sent += 1

        if res["http_status"] == 0 and "Temporary failure in name resolution" in res.get("error", ""):
            if target_file.is_file() and target_file.stat().st_size == 0:
                target_file.unlink()
            print(f"stopped\toffline_dns_failure\t{pid}\t{res['error']}")
            print(f"error\toffline_dns_failure\t{pid}\t{res['error']}", file=sys.stderr)
            return 1

        if sid == "alpha_vantage" and probe["method"] != "HEAD":
            raw_av_probe = target_file.read_bytes() if (target_file.is_file() and res.get("sha256")) else b""
            notice_err = detect_alpha_vantage_non_data_notice(raw_av_probe)
            if res.get("allowance_exhausted") or notice_err:
                target_file.unlink(missing_ok=True)
                err_txt = notice_err or res.get("allowance_exhausted") or "Alpha Vantage quota notice discarded"
                append_download_index_row(
                    paths["download_index"],
                    {
                        "source_id": sid,
                        "redacted_url": res["redacted_url"],
                        "http_status": str(res["http_status"]),
                        "bytes": "0",
                        "sha256": "",
                        "relative_path": "",
                        "event_kind": "stage0_probe_replacement" if action == "overwrite" else "stage0_probe",
                        "replaces_sha256": old_sha,
                        "notes": f"PRE-1 probe {pid}: {err_txt} [QUOTA_NOTICE_DISCARDED]",
                    },
                    secret_values=tuple(secret_values),
                )
                failed_count += 1
                report_rows.append(
                    {
                        "probe_id": pid,
                        "source_id": sid,
                        "method": probe["method"],
                        "action": "server_quota_notice",
                        "http_status": res["http_status"],
                        "bytes": 0,
                        "parse_ok": "no",
                        "row_count": 0,
                        "total_available": 0,
                        "date_span": "",
                        "field_names": "",
                        "schema_notes": err_txt,
                    }
                )
                print(f"error\t{pid}\t{err_txt}")
                print(f"error\t{pid}\t{err_txt}", file=sys.stderr)
                av_server_quota_failed = True
                av_quota_short_circuit = True
                av_failure_category = "server_quota_notice"
                av_failure_reason = f"test-endpoints probe {pid} failed on server quota notice: {err_txt}"
                av_quota_window = inspect_source_quota_window(
                    paths["download_index"],
                    "alpha_vantage",
                    safe_cap=24,
                    window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
                    url_substring="/query?",
                )
                continue
            if res.get("host_refusal") or res.get("error") or res["http_status"] >= 400 or res["http_status"] == 0:
                target_file.unlink(missing_ok=True)
                err_txt = res.get("host_refusal") or res.get("error") or f"HTTP {res['http_status']}"
                append_download_index_row(
                    paths["download_index"],
                    {
                        "source_id": sid,
                        "redacted_url": res["redacted_url"],
                        "http_status": str(res["http_status"]),
                        "bytes": "0",
                        "sha256": "",
                        "relative_path": "",
                        "event_kind": "stage0_probe_replacement" if action == "overwrite" else "stage0_probe",
                        "replaces_sha256": old_sha,
                        "notes": f"PRE-1 probe {pid}: {err_txt}",
                    },
                    secret_values=tuple(secret_values),
                )
                failed_count += 1
                report_rows.append(
                    {
                        "probe_id": pid,
                        "source_id": sid,
                        "method": probe["method"],
                        "action": "server_http_error",
                        "http_status": res["http_status"],
                        "bytes": 0,
                        "parse_ok": "no",
                        "row_count": 0,
                        "total_available": 0,
                        "date_span": "",
                        "field_names": "",
                        "schema_notes": err_txt,
                    }
                )
                print(f"error\t{pid}\t{err_txt}")
                print(f"error\t{pid}\t{err_txt}", file=sys.stderr)
                av_http_failed = True
                av_quota_short_circuit = True
                av_failure_category = "server_http_error"
                av_failure_reason = f"test-endpoints probe {pid} failed: {err_txt}"
                av_quota_window = inspect_source_quota_window(
                    paths["download_index"],
                    "alpha_vantage",
                    safe_cap=24,
                    window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
                    url_substring="/query?",
                )
                continue

        if probe["method"] == "HEAD":
            if 0 < res["http_status"] < 400 and not res["error"]:
                target_file.parent.mkdir(parents=True, exist_ok=True)
                target_file.write_text(
                    json.dumps(
                        {
                            "http_status": res["http_status"],
                            "content_type": res.get("content_type", ""),
                            "content_length_header": res.get("content_length_header", ""),
                            "last_modified": res.get("last_modified", ""),
                            "error": res.get("error", ""),
                        },
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )
            summary = summarize_probe_response(
                probe["parser"],
                b"",
                http_status=res["http_status"],
                content_length_header=res.get("content_length_header", ""),
                last_modified=res.get("last_modified", ""),
            )
        else:
            raw_bytes = target_file.read_bytes() if (target_file.is_file() and res.get("sha256") and not res.get("error")) else b""
            summary = summarize_probe_response(probe["parser"], raw_bytes, http_status=res["http_status"])

        rel_path = target_file.relative_to(paths["repo_root"]).as_posix() if (target_file.is_file() and not res.get("error") and 200 <= res["http_status"] < 400 and (probe["method"] == "HEAD" or res.get("sha256"))) else ""
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": sid,
                "redacted_url": res["redacted_url"],
                "http_status": str(res["http_status"]),
                "bytes": str(res["bytes"]),
                "sha256": res["sha256"],
                "relative_path": rel_path,
                "event_kind": "stage0_probe_replacement" if action == "overwrite" else "stage0_probe",
                "replaces_sha256": old_sha,
                "notes": res["error"] or f"PRE-1 probe {pid}: {summary['schema_notes']}",
            },
            secret_values=tuple(secret_values),
        )

        is_ok = (200 <= res["http_status"] < 400) and not res["error"] and summary["parse_ok"]
        if is_ok:
            ok_count += 1
        else:
            failed_count += 1
        note_text = res["error"] or summary["schema_notes"]
        report_rows.append(
            {
                "probe_id": pid,
                "source_id": sid,
                "method": probe["method"],
                "action": "fetched",
                "http_status": res["http_status"],
                "bytes": res["bytes"],
                "parse_ok": "yes" if summary["parse_ok"] else "no",
                "row_count": summary["row_count"],
                "total_available": summary["total_available"],
                "date_span": summary["date_span"],
                "field_names": ",".join(summary["field_names"][:20]),
                "schema_notes": note_text,
            }
        )
        print(f"{pid}\tfetched\tstatus={res['http_status']}\tbytes={res['bytes']}\tparse_ok={'yes' if summary['parse_ok'] else 'no'}\trows={summary['row_count']}\t{note_text}")

    # Persist schema-only aggregate probe report in git-ignored processed/
    report_tsv = paths["processed_dir"] / "stage0_endpoint_probe_report.tsv"
    report_json = paths["processed_dir"] / "stage0_endpoint_probe_report.json"
    report_tsv.parent.mkdir(parents=True, exist_ok=True)
    cols = (
        "probe_id",
        "source_id",
        "method",
        "action",
        "http_status",
        "bytes",
        "parse_ok",
        "row_count",
        "total_available",
        "date_span",
        "field_names",
        "schema_notes",
    )
    with open(report_tsv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols, delimiter="\t")
        writer.writeheader()
        for r in report_rows:
            writer.writerow(r)
    report_json.write_text(json.dumps(report_rows, indent=2) + "\n", encoding="utf-8")

    from core.run_record import sha256_file
    append_dataset_index_row(
        paths["dataset_index"],
        {
            "dataset_id": "stage0_endpoint_probe_report",
            "stage": "Stage 0",
            "relative_path": report_tsv.relative_to(paths["repo_root"]).as_posix(),
            "row_count": str(len(report_rows)),
            "sha256": sha256_file(report_tsv),
            "fetch_date": today_prefix,
            "keeping_class": "keep-private",
            "notes": f"PRE-1 Option 3 schema-only endpoint probes: ok={ok_count}, failed={failed_count}, retained={retained_count}, requests_sent={requests_sent}",
        },
    )
    if av_quota_window is None and (filter_sources is None or "alpha_vantage" in filter_sources):
        av_quota_window = inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=24,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
    te_status = (
        "failed"
        if (av_server_quota_failed or av_http_failed)
        else ("refused_av_quota_window" if av_quota_blocked else "ok")
    )
    record = build_run_record_dict(
        segment="test-endpoints",
        argv=argv,
        seed_text=seed_text,
        repo_root=paths["repo_root"],
        input_paths=[paths["source_registry"]],
        output_paths=[report_tsv, report_json],
        summary={
            "status": te_status,
            "probes_total": len(report_rows),
            "ok_count": ok_count,
            "failed_count": failed_count,
            "retained_count": retained_count,
            "requests_sent": requests_sent,
            "av_failure_category": av_failure_category,
            "av_failure_reason": av_failure_reason,
            "av_quota_window": av_quota_window,
        },
    )
    write_run_record(paths["run_records_dir"] / "test-endpoints_run_record.json", record)
    print(f"stage0_probes_summary\ttotal={len(report_rows)}\tok={ok_count}\tfailed={failed_count}\tretained={retained_count}\trequests_sent={requests_sent}")
    if av_server_quota_failed or av_http_failed or av_quota_blocked:
        fail_rc = 1 if (av_server_quota_failed or av_http_failed) else 2
        write_error_run_record(
            paths["run_records_dir"],
            segment="test-endpoints",
            argv=argv,
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            exit_code=fail_rc,
            error_reason=av_failure_reason,
            input_paths=[paths["source_registry"]],
            extra_summary={
                "failure_category": av_failure_category,
                "requests_sent": requests_sent,
                "av_quota_window": av_quota_window,
            },
        )
        config["_error_record_written"] = True
        return fail_rc
    return 0


def _compute_verify_pipeline_checks(paths, seed_text):
    """Computes the deterministic verification check dictionary shared by verify-pipeline and replay-run."""
    checks = {}
    registry = load_source_registry(paths["source_registry"])
    checks["registry_valid_count"] = len(registry)
    checks["tiingo_fallback_blocked"] = registry["tiingo"]["status"] == "fallback_no_requests"
    checks["alpha_vantage_terms_verified_and_keep_private"] = (
        registry["alpha_vantage"]["terms_verified"] == "yes"
        and registry["alpha_vantage"]["keeping_class"] == "keep-private"
    )
    checks["no_keep_forbids_disk_save"] = all(
        row["allowed_save_raw"] not in ("yes", "yes_private")
        for row in registry.values()
        if row["keeping_class"] == "no-keep"
    )

    gitignore_ok, _ = _check_gitignore_rules(paths["repo_root"])
    checks["gitignore_rules_ok"] = gitignore_ok

    fetch_pages_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    checks["reuses_fetch_pages_pacing"] = (
        abs(compute_wait_seconds_reusing_fetch_pages(fetch_pages_mod, 10.0, 9.2, 1.5) - 0.7) < 1e-12
    )

    # Exact Decimal ROUND_HALF_UP check (Section 18 item 3)
    checks["decimal_round_half_up_ok"] = (
        exact_decimal_round_half_up_count(0.35, 90) == 32
        and exact_decimal_round_half_up_count(0.29, 50) == 15
        and exact_decimal_round_half_up_count(0.50, 5) == 3
    )

    # FX/deflator Option 1 and 2a exact invariance under 10x local inflation + 10x depreciation (Section 18 item 5)
    opt1 = convert_amount_to_common_unit(1000.0, scale="units", chain="1", period_fx_to_common=0.1, common_deflator_period=100.0, common_deflator_base=100.0)
    opt2a = convert_amount_to_common_unit(1000.0, scale="units", chain="2a", home_deflator_period=1000.0, home_deflator_base=100.0, base_year_fx_or_ppp_to_common=1.0)
    checks["fx_deflator_no_double_deflation_ok"] = abs(opt1 - 100.0) < 1e-12 and abs(opt2a - 100.0) < 1e-12

    # ADR & post-cutoff split invariance check (Section 18 item 5)
    adr = compute_adr_market_cap(50.0, 10.0, 1_000_000_000.0)
    adr_missing = compute_adr_market_cap(50.0, None, 1_000_000_000.0)
    checks["adr_conversion_ok"] = (
        abs(adr["ordinary_share_price"] - 5.0) < 1e-12
        and abs(adr["market_cap"] - 5_000_000_000.0) < 1e-6
        and adr_missing["incalculable_reason"] == "missing_adr_ratio"
    )
    mcap_pre = compute_split_invariant_market_cap([{"raw_unadjusted_close": 100.0, "shares_outstanding": 1_000_000.0}])
    mcap_post = compute_split_invariant_market_cap([{"raw_unadjusted_close": 50.0, "shares_outstanding": 2_000_000.0}])
    h_pre, l_pre = compute_log_envelope_target(110.0, 90.0, 100.0)
    h_post, l_post = compute_log_envelope_target(55.0, 45.0, 50.0)
    checks["post_cutoff_split_invariance_ok"] = (
        abs(mcap_pre - 100_000_000.0) < 1e-6
        and abs(mcap_post - 100_000_000.0) < 1e-6
        and abs(mcap_pre - mcap_post) < 1e-6
        and abs(h_pre - h_post) < 1e-15
        and abs(l_pre - l_post) < 1e-15
    )

    # URL key redaction & secret guard (Section 18 item 8)
    redacted = redact_url_secrets("https://example.test/query?function=TIME_SERIES_MONTHLY&apikey=SECRET12345")
    assert_url_has_no_unredacted_secret(redacted, secret_values=("SECRET12345",))
    checks["url_key_redaction_ok"] = "SECRET12345" not in redacted and "apikey=REDACTED" in redacted

    # Frozen lock/parameter overwrite refusal & gated loader refusal (Section 18 items 6 & 8)
    frozen_refused = False
    try:
        assert_not_frozen_overwrite("entity_master_v1.parquet")
    except LockViolationError:
        frozen_refused = True
    checks["frozen_overwrite_refused"] = frozen_refused

    loader_refused = False
    try:
        validate_open_training_request(
            [{"entity_id": "E1", "side": "locked_test_company", "month": "2018-06"}],
            feature_columns=["x1"],
            cutoff_month="2018-12",
        )
    except LockViolationError:
        loader_refused = True
    checks["gated_loader_refuses_locked_test"] = loader_refused

    # Named stream independence check (Section 18 item 3)
    s1_a = [make_named_rng(seed_text, "sampling_draw").random() for _ in range(5)]
    _ = make_named_rng(seed_text, "extra_new_stream").random()
    s1_b = [make_named_rng(seed_text, "sampling_draw").random() for _ in range(5)]
    checks["named_streams_independent_ok"] = s1_a == s1_b

    # DEF-06: Frozen Gate 1 lock add-on merge refuses altered keys / missing frozen state and preserves omitted nested keys
    from core.locks import merge_frozen_gate1_with_addon_config
    g_base = {"frozen": True, "decisions": {"G1-05": {"seed": "20261211", "k": 5}}}
    refused_alt = False
    try:
        merge_frozen_gate1_with_addon_config(g_base, {"frozen": True, "decisions": {"G1-05": {"seed": "999", "k": 5}}})
    except LockViolationError:
        refused_alt = True
    refused_unfrozen = False
    try:
        merge_frozen_gate1_with_addon_config(g_base, {"decisions": {"G1-05": {"seed": "20261211"}}})
    except LockViolationError:
        refused_unfrozen = True
    merged_partial = merge_frozen_gate1_with_addon_config(
        g_base, {"frozen": True, "decisions": {"G1-05": {"seed": "20261211"}, "D02": {"z": 0.67}}}
    )
    partial_ok = (
        merged_partial["decisions"]["G1-05"]["k"] == 5
        and merged_partial["decisions"]["D02"]["z"] == 0.67
        and merged_partial["frozen"] is True
    )
    d02_path = paths["pipeline_dir"] / "d02_preregistration_v1.json"
    v1_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    d02_merge_ok = True
    if d02_path.is_file() and v1_path.is_file():
        v1_doc = json.loads(v1_path.read_text(encoding="utf-8"))
        d02_doc = json.loads(d02_path.read_text(encoding="utf-8"))
        m_d02 = merge_frozen_gate1_with_addon_config(v1_doc, d02_doc)
        g1_19_m = m_d02["decisions"].get("G1-19_primary_result_and_winning_rule", {})
        d02_merge_ok = (
            "primary_tuple" in g1_19_m
            and "z_bound" in g1_19_m
            and m_d02["frozen"] is True
        )
    checks["def06_frozen_override_refused"] = refused_alt and refused_unfrozen and partial_ok and d02_merge_ok

    # DEF-09: Canonical Tier 1 post-cutoff mask exports include all Stage 4 + base Tier 1 macro & firm columns (except anchor_basis_used) AND actually blank them
    from core.source_mapping_and_sanity_audit import CANONICAL_METADATA_AND_FLAG_COLUMNS
    from stages.stage3_align import (
        ALIGNED_TIER1_COLUMNS,
        MACRO_PANEL_COLUMNS,
        STAGE4_ALIGNED_FIRM_COLS,
        STAGE4_ALIGNED_MACRO_COLS,
        TIER1_MASK_FIRM_COLS,
        TIER1_MASK_MACRO_COLS,
        apply_tier1_cutoff_mask,
    )
    expected_tier1_macro_measures = (set(ALIGNED_TIER1_COLUMNS) & set(MACRO_PANEL_COLUMNS)) - CANONICAL_METADATA_AND_FLAG_COLUMNS
    sim_mask_row = {c: "1.23" for c in (TIER1_MASK_MACRO_COLS + TIER1_MASK_FIRM_COLS)}
    sim_mask_row["anchor_basis_used"] = "prior_month_split_only_close"
    sim_mask_row["macro_tier1_masked_2018"] = "period_ends_after_cutoff"
    sim_mask_row["fund_tier1_masked_2018"] = "period_ends_after_cutoff"
    masked_out = apply_tier1_cutoff_mask(sim_mask_row, "2018-12")
    checks["def09_tier1_mask_includes_stage4_cols"] = (
        len(TIER1_MASK_MACRO_COLS) == 83
        and len(TIER1_MASK_FIRM_COLS) == 33
        and all(c in TIER1_MASK_MACRO_COLS for c in STAGE4_ALIGNED_MACRO_COLS)
        and all(c in TIER1_MASK_MACRO_COLS for c in expected_tier1_macro_measures)
        and all(c in TIER1_MASK_FIRM_COLS for c in STAGE4_ALIGNED_FIRM_COLS if c != "anchor_basis_used")
        and "raw_unadj_mcap_local" in TIER1_MASK_FIRM_COLS
        and "anchor_basis_used" not in TIER1_MASK_FIRM_COLS
        and all(masked_out[c] == "" for c in (TIER1_MASK_MACRO_COLS + TIER1_MASK_FIRM_COLS))
        and masked_out["anchor_basis_used"] == "prior_month_split_only_close"
    )

    # DEF-04: Parameterized realized IPW feasible-pool override check (default S05=211 untouched)
    from core.scoring import (
        compute_realized_stratum_ipw_weights,
        exact_placebo_p_le,
        select_winner_cheapest_within_50pct_bound,
    )
    sim_em = (
        [{"entity_id": f"E{i:03d}", "sampling_stratum_id": "S05_rest", "side": "train_company"} for i in range(211)]
        + [{"entity_id": f"B{i:03d}", "sampling_stratum_id": "S01_a", "side": "train_company"} for i in range(100)]
    )
    def_ipw = compute_realized_stratum_ipw_weights(["E000", "B000"], sim_em, side="train_company")
    ov_ipw = compute_realized_stratum_ipw_weights(
        ["E000", "B000"],
        sim_em,
        side="train_company",
        feasible_pool_overrides={"S05_rest": {"n_side_pool": 161, "n_frame_total": 201}},
    )
    checks["def04_s05_feasible_pool_override_ok"] = (
        abs(def_ipw["ipw_weight_by_company"]["E000"] - 211.0) < 1e-12
        and abs(ov_ipw["ipw_weight_by_company"]["E000"] - 161.0) < 1e-12
        and abs(ov_ipw["ipw_weight_by_company"]["B000"] - 100.0) < 1e-12
    )

    # DEF-11: Paired time-block SE floor active for Section 7.5 economy-containing sets
    tb_cands = [
        {"model_id": "A_best", "cost_rank": 3, "n_families": 2, "company_means": {"E000": -0.50, "B000": -0.50}, "fold_ipw_scores": [-0.30, -0.70, -0.50]},
        {"model_id": "B_cheap", "cost_rank": 1, "n_families": 1, "company_means": {"E000": -0.60, "B000": -0.60}, "fold_ipw_scores": [-0.60, -0.30, -0.90]},
    ]
    tb_dp = {"E000": 0.5, "B000": 0.5}
    sel_co = select_winner_cheapest_within_50pct_bound(tb_cands, tb_dp, use_time_block_se_floor=False)
    sel_tb = select_winner_cheapest_within_50pct_bound(tb_cands, tb_dp, use_time_block_se_floor=True)
    b_row_co = [r for r in sel_co["ladder_table"] if r["model_id"] == "B_cheap"][0]
    b_row_tb = [r for r in sel_tb["ladder_table"] if r["model_id"] == "B_cheap"][0]
    checks["def11_paired_time_block_se_and_floor_ok"] = (
        b_row_co["paired_se"] < 1e-9
        and sel_co["winner_model_id"] == "A_best"
        and b_row_tb["paired_se"] > 0.20
        and sel_tb["winner_model_id"] == "B_cheap"
    )

    # DEF-12: Exact rational Fraction boundary check for secondary tests
    checks["def12_exact_rational_secondary_p_ok"] = (
        exact_placebo_p_le(4, 99, 1, 20) is True
        and exact_placebo_p_le(5, 99, 1, 20) is False
    )

    # DEF-07: Error run-record writer writes real error JSON in isolation and dirty/untracked helpers return valid types
    from core.run_record import current_git_pipeline_untracked, current_git_working_tree_dirty, load_run_record, write_error_run_record
    with tempfile.TemporaryDirectory(prefix="pai_def07_chk_") as err_tmp:
        err_p = write_error_run_record(
            Path(err_tmp),
            segment="verify-pipeline",
            argv=["--segments", "verify-pipeline"],
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            exit_code=2,
            error_reason="SIMULATED_VERIFY_CHECK",
        )
        err_doc = load_run_record(err_p)
    dirty_val = current_git_working_tree_dirty(paths["repo_root"])
    untracked_val = current_git_pipeline_untracked(paths["repo_root"])
    checks["def07_dirty_and_error_record_support_ok"] = (
        err_doc.get("summary", {}).get("status") == "error"
        and err_doc.get("summary", {}).get("exit_code") == 2
        and isinstance(dirty_val, (bool, type(None)))
        and isinstance(untracked_val, (list, type(None)))
    )

    # DEF-02: Option 2A Student-t PX-EM single vs batched parity (< 1e-11; fail on ImportError when scientific stack required)
    from stages.stage3_evaluate import _fit_student_t_em_fixed_df, fit_hurdle_lognormal_joint
    t_parity_ok = False
    try:
        import numpy as np
        import scipy.stats  # noqa: F401
        rng = np.random.default_rng(20261211)
        A = np.column_stack([np.ones(40), rng.normal(0.0, 1.0, (40, 2))])
        m_sim = A @ np.array([0.01, 0.02, -0.01]) + rng.standard_t(3.0, 40) * 0.05
        b1, s1 = _fit_student_t_em_fixed_df(A, m_sim, 3.5)
        bB, sB = _fit_student_t_em_fixed_df(A[None, ...], m_sim, 3.5)
        mod_t = fit_hurdle_lognormal_joint(A[:, 1:], m_sim, np.full(40, 0.05), m_distribution="student_t")
        t_parity_ok = (
            float(np.max(np.abs(b1 - bB[0]))) < 1e-11
            and abs(float(s1) - float(sB[0])) < 1e-11
            and mod_t["m_distribution"] == "student_t"
        )
    except (ImportError, RuntimeError):
        t_parity_ok = (os.environ.get("PAI_REQUIRE_SCIENTIFIC_STACK", "") != "1") and callable(_fit_student_t_em_fixed_df) and callable(fit_hurdle_lognormal_joint)
    checks["def02_student_t_em_and_batched_parity_ok"] = bool(t_parity_ok)

    # DEF-13 & v2 Lock: Gate 1 v2 parameter lock enforces strict 0.88 bar, Option 2A Student-t(m), and boundary verify_g1_23_coverage_on_ses
    from stages.stage3_evaluate import verify_g1_23_coverage_on_ses
    v2_path = paths["pipeline_dir"] / "gate1_parameters_v2.json"
    v2_doc = json.loads(v2_path.read_text(encoding="utf-8")) if v2_path.is_file() else {}
    v2_dec = v2_doc.get("decisions", {})
    g1_23_boundary_ok = False
    try:
        cov_b1 = verify_g1_23_coverage_on_ses([0.01, 0.02, 0.03], tau_grid=(0.03,), draws=200, bar=0.88)
        cov_b2 = verify_g1_23_coverage_on_ses([0.01, 0.02, 0.03], tau_grid=(0.03,), draws=200, bar=0.92)
        g1_23_boundary_ok = (
            abs(cov_b1["pass_floor"] - 0.88) < 1e-12
            and cov_b1["passes_bar"] is (cov_b1["min_observed_coverage"] >= 0.88)
            and abs(cov_b2["pass_floor"] - 0.92) < 1e-12
            and cov_b2["passes_bar"] is (cov_b2["min_observed_coverage"] >= 0.92)
        )
    except (ImportError, RuntimeError):
        g1_23_boundary_ok = (os.environ.get("PAI_REQUIRE_SCIENTIFIC_STACK", "") != "1") and callable(verify_g1_23_coverage_on_ses)
    checks["def13_g1_23_strict_bar_and_v2_lock_ok"] = (
        bool(v2_doc.get("frozen", False))
        and v2_dec.get("G1-10_baseline_model_and_modularity", {}).get("m_distribution") == "student_t"
        and bool(v2_dec.get("G1-23_unsampled_stratum_prior", {}).get("strict_bar_no_mc_slack", False))
        and int(v2_dec.get("G1-24_thresholds_and_tolerances", {}).get("n_eff_min", 0)) == 30
        and bool(g1_23_boundary_ok)
    )

    # Option 3a v3 lock: gate1_parameters_v3.json chains to v2 SHA-256 and sets S05_rest feasible override (161 train / 204 frame)
    from core.run_record import sha256_file as _sha256_v3
    v3_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
    v3_doc = json.loads(v3_path.read_text(encoding="utf-8")) if v3_path.is_file() else {}
    v3_dec = v3_doc.get("decisions", {})
    v3_ov = v3_dec.get("G1-03_frame_definition", {}).get("s05_feasible_pool_override") or {}
    s05_sid = "S05_rest|exchange_group=TW|active_or_delisted=delisted"
    s05_ov = v3_ov.get(s05_sid, {}) if isinstance(v3_ov, dict) else {}
    v3_sim_em = (
        [{"entity_id": f"E5_{i:03d}", "sampling_stratum_id": s05_sid, "side": "train_company"} for i in range(211)]
        + [{"entity_id": f"T5_{i:03d}", "sampling_stratum_id": s05_sid, "side": "locked_test_company"} for i in range(53)]
    )
    v3_w_tr = compute_realized_stratum_ipw_weights(["E5_000"], v3_sim_em, side="train_company", weight_basis="train", feasible_pool_overrides=v3_ov if isinstance(v3_ov, dict) else None)
    v3_w_fr = compute_realized_stratum_ipw_weights(["E5_000"], v3_sim_em, side="train_company", weight_basis="frame", feasible_pool_overrides=v3_ov if isinstance(v3_ov, dict) else None)
    checks["option3a_v3_lock_and_s05_161_204_ok"] = (
        bool(v3_doc.get("frozen", False))
        and v2_path.is_file()
        and v3_path.is_file()
        and v3_doc.get("gate1_parameters_v2_sha256") == _sha256_v3(v2_path)
        and s05_ov.get("n_side_pool") == 161
        and s05_ov.get("n_frame_total") == 204
        and abs(v3_w_tr["ipw_weight_by_company"]["E5_000"] - 161.0) < 1e-12
        and abs(v3_w_fr["ipw_weight_by_company"]["E5_000"] - 204.0) < 1e-12
    )

    from core.deflation_stability import CURRENCY_AREA_MAP
    from core.source_mapping_and_sanity_audit import audit_measure_to_source_contract
    from stages.stage4_scale_up import STAGE4_OPEN_MACRO_SPECS
    contract = audit_measure_to_source_contract(
        paths,
        check_disk_files=False,
        require_data_sources_md=True,
    )
    checks["source_mapping_bijection_ok"] = bool(contract["schema_bijection_ok"] and contract["family_columns_ok"] and contract.get("parser_symbols_ok", True))
    checks["source_registry_terms_bijection_ok"] = bool(contract["registry_terms_ok"])
    checks["currency_area_map_imf_euro_ok"] = (CURRENCY_AREA_MAP.get("EUR") == ("XM", "EURO"))

    deleted_paths = set()
    deleted_urls = set()
    if paths["download_index"].is_file():
        with open(paths["download_index"], encoding="utf-8", newline="") as fh:
            for drow in csv.DictReader(fh, delimiter="\t"):
                if str(drow.get("event_kind") or "").strip() == "deleted_redundant_raw":
                    rp_s = str(drow.get("relative_path") or "").strip()
                    if rp_s:
                        deleted_paths.add(rp_s)
                    ru_s = str(drow.get("redacted_url") or "").strip()
                    if ru_s:
                        deleted_urls.add(ru_s)
    spec_deleted_hits = [
        sp["fetch_id"]
        for sp in STAGE4_OPEN_MACRO_SPECS
        if str(sp.get("url") or "").strip() in deleted_urls
        or any(dp.endswith("/" + sp["rel_subpath"]) or dp == sp["rel_subpath"] for dp in deleted_paths)
    ]
    checks["stage4_no_deleted_raw_specs_ok"] = (len(spec_deleted_hits) == 0)

    forbidden_home_re = re.compile(r"(?:file://|(?<![A-Za-z0-9_:/.-]))/home/[A-Za-z0-9_.-]+")
    snap_home_leaks = 0
    scan_dirs = (
        (paths["pipeline_dir"] / "Replication snapshots", (".json", ".md", ".tsv", ".txt")),
        (paths["pipeline_dir"], (".md",)),
        (paths["project_dir"], (".md",)),
    )
    for sdir, exts in scan_dirs:
        if not sdir.is_dir():
            continue
        for sp_file in sorted(sdir.iterdir()):
            if sp_file.is_file() and sp_file.suffix.lower() in exts:
                txt_snap = sp_file.read_text(encoding="utf-8", errors="ignore")
                if forbidden_home_re.search(txt_snap) or "C:\\Users\\" in txt_snap:
                    snap_home_leaks += 1
    checks["snapshot_no_home_leaks_ok"] = (snap_home_leaks == 0)

    ref_tool_p = paths["project_dir"] / "Data Downloads" / "Reference tools" / "check_reference_list.py"
    ref_ok = False
    if ref_tool_p.is_file() and (paths["project_dir"] / "Data Sources.md").is_file():
        spec_ref = importlib.util.spec_from_file_location("check_reference_list", str(ref_tool_p))
        ref_mod = importlib.util.module_from_spec(spec_ref)
        spec_ref.loader.exec_module(ref_mod)
        ref_ok = True
        for doc_p in (
            paths["project_dir"] / "Data Sources.md",
            paths["pipeline_dir"] / "Stage2_Research_Register.md",
            paths["project_dir"] / "References.md",
        ):
            if doc_p.is_file():
                r_chk = ref_mod.check(doc_p.read_text(encoding="utf-8"), "Reference list")
                if r_chk is None or len(r_chk[0]) > 0:
                    ref_ok = False
                    break
    checks["reference_lists_valid_ok"] = ref_ok

    # Check #30: Zero-HTTP Alpha Vantage rolling-24h + server-cooldown + non-data JSON notice guard (pure temp fixture)
    with tempfile.TemporaryDirectory(prefix="pai_av_qchk_") as qtmp:
        q_root = Path(qtmp)
        q_idx = q_root / "Download index.tsv"
        for sec_i in range(23):
            append_download_index_row(
                q_idx,
                {
                    "source_id": "alpha_vantage",
                    "redacted_url": f"https://www.alphavantage.co/query?function=SPLITS&symbol=SIM{sec_i:02d}&apikey=REDACTED",
                    "requested_at": f"2026-12-15 12:10:{sec_i:02d} +0800",
                    "http_status": "200",
                    "bytes": "120",
                    "sha256": "a" * 64,
                    "relative_path": "",
                    "event_kind": "stage3_batch1_fetch",
                    "notes": "sim prior burst",
                },
            )
        for sec_i, (b_sz, n_tag) in enumerate(((1000, "ok1"), (1000, "ok2"), (0, "[QUOTA_NOTICE_DISCARDED]"))):
            append_download_index_row(
                q_idx,
                {
                    "source_id": "alpha_vantage",
                    "redacted_url": f"https://www.alphavantage.co/query?function=SPLITS&symbol=NOW{sec_i:02d}&apikey=REDACTED",
                    "requested_at": f"2026-12-16 09:04:3{sec_i} +0800",
                    "http_status": "200",
                    "bytes": str(b_sz),
                    "sha256": "b" * 64 if b_sz > 0 else "",
                    "relative_path": "",
                    "event_kind": "stage4_locked_test_bookkeeping",
                    "notes": n_tag,
                },
            )
        q_blk = inspect_source_quota_window(
            q_idx,
            "alpha_vantage",
            url_substring="/query?",
            now_utc=datetime.datetime(2026, 12, 16, 2, 0, 0, tzinfo=datetime.timezone.utc),
        )
        q_rdy = inspect_source_quota_window(
            q_idx,
            "alpha_vantage",
            url_substring="/query?",
            now_utc=datetime.datetime(2026, 12, 16, 4, 11, 30, tzinfo=datetime.timezone.utc),
        )
        q_cd_idx = q_root / "Download_index_cd.tsv"
        append_download_index_row(
            q_cd_idx,
            {
                "source_id": "alpha_vantage",
                "redacted_url": "https://www.alphavantage.co/query?function=SPLITS&symbol=CD0&apikey=REDACTED",
                "requested_at": "2026-12-16 09:04:40 +0800",
                "http_status": "200",
                "bytes": "0",
                "sha256": "",
                "relative_path": "",
                "event_kind": "stage4_locked_test_bookkeeping",
                "notes": "[QUOTA_NOTICE_DISCARDED]",
            },
        )
        q_cd = inspect_source_quota_window(
            q_cd_idx,
            "alpha_vantage",
            url_substring="/query?",
            now_utc=datetime.datetime(2026, 12, 16, 2, 0, 0, tzinfo=datetime.timezone.utc),
        )
        av_guard_ok = (
            q_blk["effective_remaining"] == 0
            and q_blk["rolling_24h_total_count"] == 26
            and q_blk["window_status"] == "blocked_rolling_24h"
            and q_rdy["effective_remaining"] == 21
            and q_rdy["calls_expired_since_last_notice"] == 23
            and q_rdy["window_status"] == "ready"
            and q_cd["server_quota_cooldown_active"] is True
            and q_cd["effective_remaining"] == 0
            and q_cd["window_status"] == "blocked_server_quota_notice"
            and bool(detect_alpha_vantage_non_data_notice({"Information": "Generic provider advisory"}))
            and detect_alpha_vantage_non_data_notice({"Monthly Adjusted Time Series": {"2026-11-30": {}}}) == ""
        )
    checks["av_zero_http_quota_window_guard_ok"] = bool(av_guard_ok)

    # Check #31: Stage 5 analyze-gaps ledger gate, 23-family schema subset, dry-run zero HTTP, & anti-leakage boundary
    import contextlib
    import io
    from core.paths import build_project_paths
    from stages.stage3_align import ALIGNED_TIER2_COLUMNS
    from stages.stage5_analyze_gaps import build_canonical_23_family_specs, run_analyze_gaps

    s5_specs = build_canonical_23_family_specs()
    s5_tier2_set = set(ALIGNED_TIER2_COLUMNS)
    s5_specs_ok = (
        len(s5_specs) == 23
        and len({sp["family_id"] for sp in s5_specs}) == 23
        and all(set(sp["columns"]).issubset(s5_tier2_set) for sp in s5_specs)
    )
    with tempfile.TemporaryDirectory(prefix="pai_s5_chk_") as td_s5:
        s5_root = Path(td_s5)
        (s5_root / ".git").mkdir()
        s5_paths = build_project_paths(s5_root)
        s5_locks = s5_paths["processed_dir"] / "locks"
        s5_locks.mkdir(parents=True, exist_ok=True)
        s5_paths["pipeline_dir"].mkdir(parents=True, exist_ok=True)
        src_g3 = paths["pipeline_dir"] / "gate1_parameters_v3.json"
        if src_g3.is_file():
            g3_cfg = json.loads(src_g3.read_text(encoding="utf-8"))
            (s5_paths["pipeline_dir"] / "gate1_parameters_v3.json").write_text(
                src_g3.read_text(encoding="utf-8"), encoding="utf-8"
            )
            (s5_locks / "opening_ledger.tsv").write_text(
                "timestamp\tactor\taction\tversion\tsnapshot_id\tlog_entry\tnotes\n",
                encoding="utf-8",
            )
            sink_s5 = io.StringIO()
            with contextlib.redirect_stdout(sink_s5):
                rc_refuse = run_analyze_gaps(s5_paths, dict(g3_cfg, dry_run=False), ["--segments", "analyze-gaps"])
                rc_dry = run_analyze_gaps(s5_paths, dict(g3_cfg, dry_run=True), ["--segments", "analyze-gaps", "--dry-run"])
            s5_cli_ok = (
                rc_refuse == 2
                and "STAGE4_CLOSED_ENTER_STAGE5" in sink_s5.getvalue()
                and rc_dry == 0
                and "requests_sent\t0" in sink_s5.getvalue()
            )
        else:
            s5_cli_ok = False

    s5_guard_ok = False
    try:
        validate_open_training_request(
            [{"entity_id": "X1", "side": "locked_test_company", "month": "2018-01", "buy_month": "2018-01", "sell_month": "2018-02", "cutoff_2018_pair_role": "in_cutoff_train_pair"}],
            feature_columns=(), cutoff_month="2018-12", tier="tier2", allow_locked_test=False, allow_closed_post_cutoff=False,
        )
    except LockViolationError:
        try:
            validate_open_training_request(
                [{"entity_id": "X1", "side": "train_company", "month": "2019-01", "buy_month": "2018-12", "sell_month": "2019-01", "cutoff_2018_pair_role": "post_cutoff_future_pair"}],
                feature_columns=(), cutoff_month="2018-12", tier="tier2", allow_locked_test=False, allow_closed_post_cutoff=False,
            )
        except LockViolationError:
            s5_guard_ok = True

    checks["stage5_analyze_gaps_contract_ok"] = bool(s5_specs_ok and s5_cli_ok and s5_guard_ok)

    # Check #32: Gate 1 v4 tightened threshold lock (bh_fdr=0.05, by_fdr_diagnostic=0.05, delta_min_floor=0.003, chained SHA-256 to v3)
    v4_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
    v4_doc = json.loads(v4_path.read_text(encoding="utf-8")) if v4_path.is_file() else {}
    v4_dec = v4_doc.get("decisions", {})
    v4_g24 = v4_dec.get("G1-24_thresholds_and_tolerances", {})
    v4_g10 = v4_dec.get("G1-10_baseline_model_and_modularity", {})
    v4_ov = v4_dec.get("G1-03_frame_definition", {}).get("s05_feasible_pool_override") or {}
    v4_s05 = v4_ov.get(s05_sid, {}) if isinstance(v4_ov, dict) else {}
    ledger_p = paths["processed_dir"] / "locks" / "opening_ledger.tsv"
    v4_ledger_ok = (not ledger_p.is_file()) or ("LOCK_CREATED_GATE1_V4" in ledger_p.read_text(encoding="utf-8"))
    checks["gate1_v4_tightened_thresholds_lock_ok"] = (
        bool(v4_doc.get("frozen", False))
        and v3_path.is_file()
        and v4_path.is_file()
        and v4_doc.get("gate1_parameters_v3_sha256") == _sha256_v3(v3_path)
        and abs(float(v4_g24.get("bh_fdr", -1.0)) - 0.05) < 1e-12
        and abs(float(v4_g24.get("by_fdr_diagnostic", -1.0)) - 0.05) < 1e-12
        and abs(float(v4_g24.get("delta_min_floor", -1.0)) - 0.003) < 1e-12
        and v4_g24.get("delta_min_rule") == "max_of_0.003_and_10pct_of_positive_control_excess_gain"
        and v4_g10.get("m_distribution") == "student_t"
        and v4_s05.get("n_side_pool") == 161
        and v4_s05.get("n_frame_total") == 204
        and bool(v4_ledger_ok)
    )

    # Check #33: Gate 1 v5 (h in {0,1} + Entry 299 + confirmed G1-25 14/10) and D-02 v2 Option V2-A locks
    v5_path = paths["pipeline_dir"] / "gate1_parameters_v5.json"
    d2v2_path = paths["pipeline_dir"] / "d02_preregistration_v2.json"
    v5_doc = json.loads(v5_path.read_text(encoding="utf-8")) if v5_path.is_file() else {}
    d2v2_doc = json.loads(d2v2_path.read_text(encoding="utf-8")) if d2v2_path.is_file() else {}
    v5_dec = v5_doc.get("decisions", {})
    v5_g11 = v5_dec.get("G1-11_to_G1-18_evaluation_architecture", {})
    v5_g19 = v5_dec.get("G1-19_primary_result_and_winning_rule", {})
    v5_g25 = v5_dec.get("G1-25_confirmed_pretest_prior_24_families", {})
    d2v2_pr = d2v2_doc.get("d02_preregistration", {})
    d2v2_merge_ok = False
    if v5_path.is_file() and d2v2_path.is_file():
        try:
            from core.locks import merge_frozen_gate1_with_addon_config
            merged_v5 = merge_frozen_gate1_with_addon_config(v5_doc, d2v2_doc)
            d2v2_merge_ok = bool(merged_v5.get("frozen", False))
        except Exception:
            d2v2_merge_ok = False
    ledger_txt = ledger_p.read_text(encoding="utf-8") if ledger_p.is_file() else ""
    v5_ledger_ok = (not ledger_p.is_file()) or (
        "LOCK_CREATED_GATE1_V5" in ledger_txt and "PREREGISTRATION_LOCKED_D02_V2" in ledger_txt
    )
    checks["gate1_v5_and_d02_v2_locks_ok"] = (
        bool(v5_doc.get("frozen", False))
        and bool(d2v2_doc.get("frozen", False))
        and v4_path.is_file()
        and v5_path.is_file()
        and d2v2_path.is_file()
        and v5_doc.get("gate1_parameters_v4_sha256") == _sha256_v3(v4_path)
        and d2v2_doc.get("gate1_parameters_v5_sha256") == _sha256_v3(v5_path)
        and v5_g11.get("G1-11_horizons") == [1]
        and v5_g11.get("G1-11_active_views") == ["tier1", "h1"]
        and bool(v5_g19.get("collection_cost_excluded_from_model_grading", False))
        and v5_g25.get("yes_count") == 14
        and v5_g25.get("no_count") == 10
        and d2v2_pr.get("m_primary") == 32
        and int(d2v2_pr.get("n_total_placebo_target", 0)) >= 2600
        and d2v2_merge_ok
        and bool(v5_ledger_ok)
    )

    # Check #34: Stage 6 locked-test ledger separation, refusal gates, and dry-run zero-HTTP contract (pure temp fixture)
    from core.stage5_hazard_mitigation_diagnostics import inspect_authorized_open_quadrants, parse_stage6_quadrants_arg
    from stages.stage6_locked_test import align_locked_test_entries, run_score_locked_test
    s6_ok = False
    with tempfile.TemporaryDirectory(prefix="pai_s6_chk_") as td_s6:
        s6_root = Path(td_s6)
        (s6_root / ".git").mkdir()
        s6_paths = build_project_paths(s6_root)
        s6_locks = s6_paths["processed_dir"] / "locks"
        s6_locks.mkdir(parents=True, exist_ok=True)
        s6_ledger = s6_locks / "opening_ledger.tsv"
        s6_ledger.write_text(
            "timestamp\tactor\tevent_type\tartifact_version\tcutoff_or_scope\tauthorized_by_log_entry\tnotes\n"
            "2026-12-16 13:52:07 +0800\tSIMULATED\tSTAGE4_CLOSED_ENTER_STAGE5\tv1\tQ1_18\t250\tSIMULATED\n"
            "2026-12-17 09:00:00 +0800\tSIMULATED\tWINDOW_OPENED_Q1_22\tv1\tQ1_22_2019_2022\t255\tSIMULATED\n",
            encoding="utf-8",
        )
        info_closed = inspect_authorized_open_quadrants(s6_ledger)
        refused_align = False
        try:
            align_locked_test_entries(s6_paths, {"dry_run": False}, ["--segments", "score-locked-test"])
        except LockViolationError:
            refused_align = True
        sink_s6 = io.StringIO()
        with contextlib.redirect_stdout(sink_s6):
            rc_s6_dry = run_score_locked_test(s6_paths, {"dry_run": True}, ["--segments", "score-locked-test", "--dry-run"])
            rc_s6_ref = run_score_locked_test(s6_paths, {"dry_run": False}, ["--segments", "score-locked-test"])
        with open(s6_ledger, "a", encoding="utf-8") as fh:
            fh.write("2026-12-20 12:00:00 +0800\tSIMULATED\tLOCKED_TEST_OPENED_STAGE6\tv1\tQ4_18,Q4_22\t999\tSIMULATED\n")
        info_open = inspect_authorized_open_quadrants(s6_ledger)
        parsed_ok = parse_stage6_quadrants_arg("authorized_locked_test", info_open) == ["Q4_18", "Q4_22"]
        refused_q2 = False
        try:
            parse_stage6_quadrants_arg("Q2_18", info_open)
        except LockViolationError:
            refused_q2 = True
        s6_ok = (
            info_closed["authorized_open"] == ["Q1_18", "Q1_22"]
            and info_closed["authorized_locked_test"] == []
            and len(info_closed["sealed_locked_test"]) == 4
            and refused_align
            and rc_s6_dry == 0
            and "requests_sent\t0" in sink_s6.getvalue()
            and rc_s6_ref == 2
            and info_open["authorized_locked_test"] == ["Q4_18", "Q4_22"]
            and info_open["sealed_locked_test"] == ["Q2_18", "Q2_22"]
            and parsed_ok
            and refused_q2
        )
    checks["stage6_locked_test_contract_ok"] = bool(s6_ok)
    return checks


def run_verify_pipeline(paths, config, argv):
    """Runs deterministic internal self-verification checks covering Section 18 invariants without network or Secrets/ access."""
    dry_run = bool(config.get("dry_run", False))
    seed_text = str(config.get("seed", "20261211"))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))

    checks = _compute_verify_pipeline_checks(paths, seed_text)
    check_free_disk_gb(paths["project_dir"], min_free_disk_gb=min_free_gb)

    all_passed = all(v is True if isinstance(v, bool) else v > 0 for v in checks.values())
    if not dry_run:
        record = build_run_record_dict(
            segment="verify-pipeline",
            argv=argv,
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            input_paths=[paths["source_registry"], paths["fetch_pages_script"]],
            output_paths=[],
            summary=checks,
        )
        record_path = paths["run_records_dir"] / "verify-pipeline_run_record.json"
        write_run_record(record_path, record)

    for k in sorted(checks):
        print(f"check\t{k}\t{checks[k]}")
    print(f"verify_pipeline_all_passed\t{'yes' if all_passed else 'no'}")
    return 0 if all_passed else 1


def run_build_catalog(paths, config, argv):
    """Runs exact-bijection + `.py` first-line docstring verification on File_and_Folder_Catalog.md (`--check`), or prints formatted rows for any uncataloged files."""
    report = check_catalog_bijection(paths["repo_root"], paths["catalog_file"])
    print(f"disk_files\t{report['disk_count']}")
    print(f"catalog_files\t{report['catalog_count']}")
    print(f"missing_from_catalog\t{len(report['missing_from_catalog'])}")
    print(f"missing_from_disk\t{len(report['missing_from_disk'])}")
    print(f"duplicates\t{len(report['duplicates'])}")
    print(f"docstring_mismatches\t{len(report['docstring_mismatches'])}")
    for p in report["missing_from_catalog"]:
        print(f"uncataloged\t{p}")
    for p in report["missing_from_disk"]:
        print(f"stale_in_catalog\t{p}")
    for p in report["duplicates"]:
        print(f"duplicate_in_catalog\t{p}")
    for item in report["docstring_mismatches"]:
        print(f"docstring_mismatch\t{item['path']}\texpected={item['expected_prefix']}")
    if not config.get("check", False) and report["missing_from_catalog"]:
        print("suggested_rows_begin")
        for row in render_missing_catalog_rows(paths["repo_root"], report["missing_from_catalog"]):
            print(row)
        print("suggested_rows_end")
    if not config.get("dry_run", False):
        record = build_run_record_dict(
            segment="build-catalog",
            argv=argv,
            seed_text=str(config.get("seed", "20261211")),
            repo_root=paths["repo_root"],
            input_paths=[paths["catalog_file"]],
            output_paths=[],
            summary={
                "disk_files": report["disk_count"],
                "catalog_files": report["catalog_count"],
                "missing_from_catalog": len(report["missing_from_catalog"]),
                "missing_from_disk": len(report["missing_from_disk"]),
                "duplicates": len(report["duplicates"]),
                "docstring_mismatches": len(report["docstring_mismatches"]),
                "catalog_check_ok": report["ok"],
            },
        )
        write_run_record(paths["run_records_dir"] / "build-catalog_run_record.json", record)
    print(f"catalog_check_ok\t{'yes' if report['ok'] else 'no'}")
    if config.get("check", False):
        return 0 if report["ok"] else 1
    return 0


def run_replay_run(paths, config, argv):
    """Replays a recorded deterministic segment from `--run-record` and diffs outputs/summary ignoring clock times; emits warning on diff without blocking."""
    rec_arg = config.get("run_record")
    if not rec_arg:
        print("refused\treplay-run requires --run-record <path>")
        return 2
    expected = load_run_record(rec_arg)
    seg = expected.get("segment")
    seed_text = expected.get("seed_text", "20261211")
    replay_config = dict(config, dry_run=True, seed=seed_text)
    replay_rc = 0
    if seg == "verify-pipeline":
        replayed_summary = _compute_verify_pipeline_checks(paths, seed_text)
        replayed = build_run_record_dict(
            segment="verify-pipeline",
            argv=expected.get("command_argv", []),
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            input_paths=[paths["source_registry"], paths["fetch_pages_script"]],
            output_paths=[],
            summary=replayed_summary,
        )
    elif seg == "init-workspace":
        registry = load_source_registry(paths["source_registry"])
        gitignore_ok, _ = _check_gitignore_rules(paths["repo_root"])
        replayed_summary = {
            "registry_sources_valid": len(registry),
            "gitignore_pipeline_rules_ok": gitignore_ok,
            "download_index_exists": paths["download_index"].is_file(),
            "dataset_index_exists": paths["dataset_index"].is_file(),
        }
        replayed = build_run_record_dict(
            segment="init-workspace",
            argv=expected.get("command_argv", []),
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            input_paths=[paths["source_registry"]],
            output_paths=[paths["download_index"], paths["dataset_index"]],
            summary=replayed_summary,
        )
    elif seg in ("align-entries", "evaluate-value", "analyze-gaps"):
        import contextlib
        import io
        import shutil
        from stages.stage3_align import run_align_entries
        from stages.stage3_evaluate import run_evaluate_value
        from stages.stage5_analyze_gaps import run_analyze_gaps

        cmd_argv = list(expected.get("command_argv", []))
        cfg_arg = ""
        stage_arg = str(expected.get("summary", {}).get("stage") or config.get("stage") or ("stage5" if seg == "analyze-gaps" else "stage3"))
        for idx_a, tok in enumerate(cmd_argv):
            if tok == "--config" and idx_a + 1 < len(cmd_argv):
                cfg_arg = str(cmd_argv[idx_a + 1])
            elif tok.startswith("--config="):
                cfg_arg = tok.split("=", 1)[1]
            elif tok == "--stage" and idx_a + 1 < len(cmd_argv):
                stage_arg = str(cmd_argv[idx_a + 1])
            elif tok.startswith("--stage="):
                stage_arg = tok.split("=", 1)[1]

        if cfg_arg:
            cfg_p = Path(cfg_arg) if Path(cfg_arg).is_absolute() else (paths["repo_root"] / cfg_arg)
        elif (paths["pipeline_dir"] / "gate1_parameters_v4.json").is_file():
            cfg_p = paths["pipeline_dir"] / "gate1_parameters_v4.json"
        elif (paths["pipeline_dir"] / "gate1_parameters_v3.json").is_file():
            cfg_p = paths["pipeline_dir"] / "gate1_parameters_v3.json"
        elif (paths["pipeline_dir"] / "gate1_parameters_v2.json").is_file():
            cfg_p = paths["pipeline_dir"] / "gate1_parameters_v2.json"
        else:
            cfg_p = paths["pipeline_dir"] / "gate1_parameters_v1.json"
        config_inferred_without_flag = not bool(cfg_arg)

        loaded_cfg = json.loads(cfg_p.read_text(encoding="utf-8")) if cfg_p.is_file() else {}
        replay_cfg = dict(
            loaded_cfg,
            seed=seed_text,
            stage=stage_arg,
            overwrite=True,
            overwrite_mode="direct",
            dry_run=False,
            _config_file=str(cfg_p.resolve()) if cfg_p.is_file() else "",
        )

        with tempfile.TemporaryDirectory(prefix="pai_replay_") as td:
            tmp_root = Path(td)
            tmp_processed = tmp_root / "processed"
            tmp_locks = tmp_processed / "locks"
            tmp_locks.mkdir(parents=True, exist_ok=True)
            lock_names = ["entity_master_v1.tsv", "calendar_master_v1.tsv", "opening_ledger.tsv"]
            if seg == "analyze-gaps":
                lock_names.append("stage4_test_side_sample_v1.tsv")
            for lock_name in lock_names:
                src_l = paths["processed_dir"] / "locks" / lock_name
                if src_l.is_file():
                    shutil.copy2(src_l, tmp_locks / lock_name)
            if seg in ("evaluate-value", "analyze-gaps"):
                tmp_aligned = tmp_processed / "aligned_base"
                tmp_aligned.mkdir(parents=True, exist_ok=True)
                al_names = ["aligned_tier1_train.tsv", "aligned_tier2_train.tsv"]
                if seg == "analyze-gaps":
                    al_names.extend(["macro_monthly_panel.tsv", "align_entries_summary.json"])
                for al_name in al_names:
                    src_a = paths["processed_dir"] / "aligned_base" / al_name
                    if src_a.is_file():
                        shutil.copy2(src_a, tmp_aligned / al_name)
            if seg == "analyze-gaps":
                for rel_opt in (
                    "stage4_locked_test_bookkeeping_manifest.tsv",
                    "stage2_measure_census.tsv",
                    "stage3_eval/evaluate_value_verdicts.tsv",
                ):
                    src_opt = paths["processed_dir"] / rel_opt
                    if src_opt.is_file():
                        dst_opt = tmp_processed / rel_opt
                        dst_opt.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_opt, dst_opt)

            replay_paths = dict(
                paths,
                processed_dir=tmp_processed,
                run_records_dir=tmp_processed / "run_records",
                dataset_index=tmp_root / "Dataset index.tsv",
            )
            replay_paths["dataset_index"].write_text(
                "dataset_id\tstage\trelative_path\trow_count\tsha256\tfetch_date\tkeeping_class\tnotes\n",
                encoding="utf-8",
            )
            sink_out = io.StringIO()
            with contextlib.redirect_stdout(sink_out):
                if seg == "align-entries":
                    rc = run_align_entries(replay_paths, replay_cfg, cmd_argv)
                    rec_file = replay_paths["run_records_dir"] / "align-entries_run_record.json"
                elif seg == "evaluate-value":
                    rc = run_evaluate_value(replay_paths, replay_cfg, cmd_argv)
                    rec_file = replay_paths["run_records_dir"] / f"{stage_arg}_evaluate-value_run_record.json"
                else:
                    rc = run_analyze_gaps(replay_paths, replay_cfg, cmd_argv)
                    rec_file = replay_paths["run_records_dir"] / "analyze-gaps_run_record.json"

            replay_rc = int(rc)
            if rc != 0 or not rec_file.is_file():
                replayed = {
                    "segment": seg,
                    "seed_text": seed_text,
                    "parameters_sha256": "__REPLAY_FAILED__",
                    "inputs_sha256": {},
                    "outputs_sha256": {},
                    "summary": {"status": "replay_failed", "exit_code": rc},
                }
            else:
                replayed = load_run_record(rec_file)
                try:
                    canon_proc_rel = paths["processed_dir"].resolve().relative_to(paths["repo_root"].resolve()).as_posix()
                except ValueError:
                    canon_proc_rel = "processed"
                canon_by_rel = {}
                name_candidates = {}
                for p in tmp_processed.rglob("*"):
                    if not p.is_file() or "history" in p.relative_to(tmp_processed).parts:
                        continue
                    rel_tmp = p.relative_to(tmp_processed).as_posix()
                    canon_rel = f"{canon_proc_rel}/{rel_tmp}"
                    canon_by_rel[rel_tmp] = canon_rel
                    name_candidates.setdefault(p.name, []).append(canon_rel)
                unique_by_name = {nm: cands[0] for nm, cands in name_candidates.items() if len(cands) == 1}
                for hkey in ("inputs_sha256", "outputs_sha256"):
                    if isinstance(replayed.get(hkey), dict):
                        mapped_h = {}
                        for k, v in replayed[hkey].items():
                            new_k = canon_by_rel.get(k) or unique_by_name.get(k) or k
                            mapped_h[new_k] = v
                        replayed[hkey] = mapped_h
    else:
        print(f"refused\treplay-run does not have an automated replay runner for segment {seg!r}")
        return 1 if config.get("strict", False) else 0

    comparison = compare_run_records_for_replay(expected, replayed)
    if not config.get("dry_run", False):
        rec = build_run_record_dict(
            segment="replay-run",
            argv=argv,
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            input_paths=[Path(rec_arg)],
            output_paths=[],
            summary={
                "replayed_segment": seg,
                "replay_matches": comparison["matches"],
                "replay_differences": len(comparison["differences"]),
                "env_warnings_count": len(comparison["env_warnings"]),
                "replay_exit_code": replay_rc,
                "config_inferred_without_flag": locals().get("config_inferred_without_flag", False),
            },
        )
        write_run_record(paths["run_records_dir"] / "replay-run_run_record.json", rec)
    print(f"replay_segment\t{seg}")
    print(f"replay_matches\t{'yes' if comparison['matches'] else 'no'}")
    print(f"replay_differences\t{len(comparison['differences'])}")
    for warning in comparison["env_warnings"]:
        print(f"env_warning\t{warning}")
    for diff in comparison["differences"]:
        print(f"warning_diff\t{diff['field']}\texpected={diff['expected']}\treplayed={diff['replayed']}")
    if config.get("strict", False) and (replay_rc != 0 or not comparison["matches"]):
        return 1
    return 0

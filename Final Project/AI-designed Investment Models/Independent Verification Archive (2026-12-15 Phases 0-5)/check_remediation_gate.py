"""Deterministic gate checker for Phases 0-5 remediation loop state.

Verifies unit tests (with PAI_REQUIRE_SCIENTIFIC_STACK=1), reference checker + tests,
helper-agent parity checker, verify-pipeline, build-catalog --check, replay-run --strict,
verify_reproducible_claims, source_mapping_and_sanity_audit, privacy/path leak scans,
protected scarce-quota backup integrity, and optional clean-room verifier results before
marking or confirming any defect status as verified_done. Bounded memory.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PYTHON_BIN = Path(sys.executable)
REPO_ROOT = Path(__file__).resolve().parents[3]
MODEL_ROOT = REPO_ROOT / "Final Project" / "AI-designed Investment Models"
PIPE_ROOT = MODEL_ROOT / "Data pipeline"
DATA_ROOT = MODEL_ROOT / "Data Downloads" / "Pipeline data"
SCRATCH_ROOT = Path(os.environ.get("PAI_SCRATCH_ROOT", str(Path(__file__).resolve().parent)))
STATE_PATH = SCRATCH_ROOT / "remediation_loop_state.json"

FORBIDDEN_HOME_RE = re.compile(r"(?:file://|(?<![A-Za-z0-9_:/.-]))/home/[A-Za-z0-9_.-]+")


def run_cmd(cmd, *, cwd=REPO_ROOT, env_extra=None):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    res = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, check=False)
    return {
        "cmd": " ".join(str(x) for x in cmd),
        "returncode": res.returncode,
        "stdout_tail": "\n".join(res.stdout.splitlines()[-20:]),
        "stderr_tail": "\n".join(res.stderr.splitlines()[-20:]),
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def check_protected_backups() -> dict:
    pdir = DATA_ROOT / "processed" / "backups" / "PROTECTED_SCARCE_QUOTA_AND_UNIQUE_RAW"
    mpath = pdir / "protected_backup_manifest.json"
    if not mpath.is_file():
        return {"ok": False, "error": "missing protected_backup_manifest.json", "checked": 0}
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    entries = manifest.get("files") or manifest.get("entries") or []
    mismatches = []
    for entry in entries:
        rel = entry.get("protected_rel_to_protected_root") or entry.get("rel_path")
        expected_sha = entry.get("sha256")
        fp = pdir / rel
        if not fp.is_file() or sha256_file(fp) != expected_sha:
            mismatches.append(rel)
    return {"ok": len(entries) > 0 and not mismatches, "checked": len(entries), "mismatches": mismatches}


def scan_tracked_privacy_and_home_leaks() -> dict:
    candidates = [
        MODEL_ROOT / "Agent_Governance_and_Quality_Gates.md",
        MODEL_ROOT / "File_and_Folder_Catalog.md",
        MODEL_ROOT / "Data Sources.md",
        PIPE_ROOT / "Defect_Audit_and_Verification_Register.md",
        PIPE_ROOT / "Stage4_OptionE1_Mitigation_and_Status_Tracker.md",
        PIPE_ROOT / "G1_19_and_G1_21_Methodology_and_Assumption_Audit.md",
        PIPE_ROOT / "Stage2_Research_Register.md",
        PIPE_ROOT / "Verified_API_Endpoints_and_Docs.md",
        PIPE_ROOT / "Audit_098ce9c_Revalidation_and_Mitigation_Plan.md",
        PIPE_ROOT / "Source registry.tsv",
        MODEL_ROOT / "Data collection plan" / "Data collection plan, fourth version, proposed 2026-12-10.md",
        MODEL_ROOT / "Data collection plan" / "README.md",
        PIPE_ROOT / "Replication snapshots" / "REPLICATION_README.md",
        PIPE_ROOT / "Replication snapshots" / "pipeline_sanity_and_before_after_audit.json",
        PIPE_ROOT / "Replication snapshots" / "reproducible_claims_audit_output.json",
        PIPE_ROOT / "Replication snapshots" / "stage4_precollection_and_ablation_diagnostics.json",
        PIPE_ROOT / "Replication snapshots" / "run_records_digest.json",
    ]
    home_hits = {}
    for p in candidates:
        if not p.is_file():
            continue
        hits = []
        with open(p, encoding="utf-8", errors="replace") as fh:
            for lineno, line in enumerate(fh, 1):
                if FORBIDDEN_HOME_RE.search(line):
                    hits.append(lineno)
        if hits:
            home_hits[str(p.relative_to(REPO_ROOT))] = hits[:10]
    return {"ok": len(home_hits) == 0, "home_hits": home_hits}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic Phase 0-5 remediation gate checker.")
    parser.add_argument("--phase", default="all", help="Phase scope: 0.5, 1, 2, 3, 4, 5, or all")
    parser.add_argument("--run-tests", action="store_true", help="Run unittest suites with scientific stack required.")
    parser.add_argument("--run-pipeline-gates", action="store_true", help="Run verify-pipeline, build-catalog --check, replay-run --strict, reproducible claims, sanity audit.")
    parser.add_argument("--run-cleanroom", action="store_true", help="Run clean-room verifier if present.")
    parser.add_argument("--write-summary", default="", help="Optional JSON summary output path inside scratch.")
    args = parser.parse_args(argv)

    py = str(PYTHON_BIN if PYTHON_BIN.is_file() else Path(sys.executable))
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    results = {
        "phase_scope": args.phase,
        "protected_backups": check_protected_backups(),
        "privacy_home_scan": scan_tracked_privacy_and_home_leaks(),
        "commands": {},
    }

    if args.run_tests:
        results["commands"]["unittest_pipeline"] = run_cmd(
            [py, "-I", "-B", "-m", "unittest", "discover", "-s", str(PIPE_ROOT / "tests"), "-t", str(PIPE_ROOT)],
            env_extra={"PAI_REQUIRE_SCIENTIFIC_STACK": "1"},
        )
        results["commands"]["unittest_reftool"] = run_cmd(
            [py, "-I", "-B", "-m", "unittest", "discover", "-s", str(MODEL_ROOT / "Data Downloads" / "Reference tools"), "-p", "test_*.py"],
        )

    if args.run_pipeline_gates:
        results["commands"]["verify_pipeline"] = run_cmd(
            [py, "-I", "-B", str(PIPE_ROOT / "run_data_pipeline.py"), "--segments", "verify-pipeline"],
        )
        results["commands"]["build_catalog_check"] = run_cmd(
            [py, "-I", "-B", str(PIPE_ROOT / "run_data_pipeline.py"), "--segments", "build-catalog", "--check"],
        )
        for ref_tag, ref_path in (
            ("check_reference_list_data_sources", MODEL_ROOT / "Data Sources.md"),
            ("check_reference_list_stage2_register", PIPE_ROOT / "Stage2_Research_Register.md"),
            ("check_reference_list_references", MODEL_ROOT / "References.md"),
        ):
            results["commands"][ref_tag] = run_cmd(
                [py, "-I", "-B", str(MODEL_ROOT / "Data Downloads" / "Reference tools" / "check_reference_list.py"), str(ref_path)],
            )
        results["commands"]["check_helper_files"] = run_cmd(
            [py, "-I", "-B", str(MODEL_ROOT / "Data Downloads" / "Delegation tools" / "check_helper_files.py"),
             "--table", str(MODEL_ROOT / "Data Downloads" / "Delegation tools" / "Claude models on the Artificial Analysis pages fetched 2026-12-07.tsv"),
             "--elo-intervals", str(MODEL_ROOT / "Data Downloads" / "Delegation tools" / "AA-Briefcase Elo intervals of the Claude models, page fetched 2026-12-07.tsv"),
             "--kinds", str(MODEL_ROOT / "Data Downloads" / "Delegation tools" / "Kinds of work and their evaluations.tsv"),
             "--agents-folder", str(REPO_ROOT / ".claude" / "agents"),
             "--hooks-program", str(REPO_ROOT / ".claude" / "hooks" / "delegation_hooks.py"),
             "--other-evaluations", str(MODEL_ROOT / "Data Downloads" / "Delegation tools" / "LiveBench 2.0 overall per row, release 20261106, computed 2026-12-07.tsv")],
        )
        results["commands"]["replay_run_strict"] = run_cmd(
            [py, "-I", "-B", str(PIPE_ROOT / "run_data_pipeline.py"), "--segments", "replay-run", "--strict",
             "--run-record", str(DATA_ROOT / "processed" / "run_records" / "align-entries_run_record.json")],
        )
        results["commands"]["verify_reproducible_claims"] = run_cmd(
            [py, "-I", "-B", str(PIPE_ROOT / "verify_reproducible_claims.py"), "--verify-snapshot"],
        )
        results["commands"]["audit_all"] = run_cmd(
            [py, "-I", "-B", str(PIPE_ROOT / "core" / "source_mapping_and_sanity_audit.py"), "--audit-all"],
        )

    if args.run_cleanroom:
        cv_path = SCRATCH_ROOT / "phases0_5_verify" / "independent_phases0_5_verifier.py"
        if cv_path.is_file():
            results["commands"]["cleanroom_verifier"] = run_cmd([py, "-I", "-B", str(cv_path)])
        else:
            results["commands"]["cleanroom_verifier"] = {"cmd": str(cv_path), "returncode": 1, "stderr_tail": "missing verifier script"}

    counts_by_status = {}
    for d in state.get("defects", []):
        st = d.get("status", "unknown")
        counts_by_status[st] = counts_by_status.get(st, 0) + 1
    results["ledger_counts_by_status"] = counts_by_status

    cmd_failures = [k for k, v in results["commands"].items() if v.get("returncode") != 0]
    overall_ok = bool(results["protected_backups"]["ok"]) and bool(results["privacy_home_scan"]["ok"]) and not cmd_failures
    results["cmd_failures"] = cmd_failures
    results["overall_ok"] = overall_ok

    if args.write_summary:
        out_p = Path(args.write_summary).resolve()
        if not out_p.is_relative_to(SCRATCH_ROOT.resolve()):
            raise ValueError(f"Summary path must stay under scratch root: {out_p}")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"gate_overall_ok\t{overall_ok}\tprotected={results['protected_backups']['checked']}:{results['protected_backups']['ok']}\thome_ok={results['privacy_home_scan']['ok']}\tcmd_failures={cmd_failures}\tledger={counts_by_status}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

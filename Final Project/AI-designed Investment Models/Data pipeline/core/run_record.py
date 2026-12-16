"""Deterministic run-record JSON writer (excluding clock times from compared content) and replay-run comparator.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 12 and 18 item 2; hardened on 2026-12-11 to record git working-tree dirty state and Python -I/-B flags, and to archive every run immutably under history/ so reruns never overwrite prior run summaries.
"""
import datetime
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

CLOCK_FORMAT = "%Y-%m-%d %H:%M:%S %z"
ARCHIVE_STAMP_FORMAT = "%Y%m%dT%H%M%SZ"
HASH_CHUNK_BYTES = 65_536
MAX_RECORD_BYTES = 10_000_000


def sha256_file(path):
    """Streams a file in fixed-size chunks and returns its lowercase SHA-256 hex digest (bounded memory)."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(HASH_CHUNK_BYTES)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def current_git_commit(repo_root):
    """Returns current HEAD commit hash in `repo_root`, or 'unknown' if git is unavailable."""
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return "unknown"


def _current_git_tracked_dirty(repo_root):
    """Returns True if tracked files under `repo_root` have uncommitted changes (or None if git is unavailable)."""
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        if proc.returncode == 0:
            return bool(proc.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def current_git_pipeline_untracked(repo_root):
    """Returns sorted list of untracked files under `Data pipeline/` (or `.py` files across `repo_root` in standalone/test repos) via git, ignoring Secrets/. Pure git query."""
    root_path = Path(repo_root)
    rel_pipeline = Path("Final Project") / "AI-designed Investment Models" / "Data pipeline"
    scoped_pipeline = (root_path / rel_pipeline).is_dir()
    cmd = (
        ["git", "status", "--porcelain", "--untracked-files=all", "--", rel_pipeline.as_posix()]
        if scoped_pipeline
        else ["git", "status", "--porcelain", "--untracked-files=all"]
    )
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        if proc.returncode == 0:
            untracked = []
            for line in proc.stdout.splitlines():
                if line.startswith("?? "):
                    rel_item = line[3:].strip().strip('"')
                    if scoped_pipeline or rel_item.endswith(".py"):
                        untracked.append(rel_item)
            return sorted(untracked)
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def current_git_working_tree_dirty(repo_root):
    """Returns True if tracked files have uncommitted changes OR untracked pipeline `.py` files exist (or None if git is unavailable)."""
    tracked_dirty = _current_git_tracked_dirty(repo_root)
    if tracked_dirty is None:
        return None
    untracked_pipeline = current_git_pipeline_untracked(repo_root)
    has_untracked_py = bool(untracked_pipeline and any(p.endswith(".py") for p in untracked_pipeline))
    return bool(tracked_dirty or has_untracked_py)


def hash_pipeline_code_files(repo_root):
    """Computes a single deterministic SHA-256 digest over all sorted `.py` files under `Data pipeline/` (bounded streaming; excludes `__pycache__`, never touches Secrets/)."""
    pipeline_dir = Path(repo_root).resolve() / "Final Project" / "AI-designed Investment Models" / "Data pipeline"
    if not pipeline_dir.is_dir():
        return ""
    combined = hashlib.sha256()
    py_files = sorted(
        p for p in pipeline_dir.rglob("*.py")
        if p.is_file() and "__pycache__" not in p.parts
    )
    for p in py_files:
        rel = p.relative_to(pipeline_dir).as_posix()
        combined.update(f"{rel}\t{sha256_file(p)}\n".encode("utf-8"))
    return combined.hexdigest()


def build_run_record_dict(
    *,
    segment,
    argv,
    seed_text,
    repo_root,
    input_paths=(),
    output_paths=(),
    parameters_file=None,
    summary=None,
):
    """Builds a structured run-record dictionary holding command, arguments, seed, git commit & dirty status, Python version & isolation flags, and input/output SHA-256 hashes."""
    root = Path(repo_root).resolve()

    def hash_map(paths):
        result = {}
        for p in sorted(Path(x).resolve() for x in paths):
            if p.is_file():
                try:
                    rel = p.relative_to(root).as_posix()
                except ValueError:
                    rel = p.name
                result[rel] = sha256_file(p)
        return result

    untracked_pipeline = current_git_pipeline_untracked(root)
    tracked_dirty = _current_git_tracked_dirty(root)
    record = {
        "schema_version": "run_record_v2",
        "segment": segment,
        "recorded_at_clock_excluded_from_replay": datetime.datetime.now().astimezone().strftime(CLOCK_FORMAT),
        "command_argv": list(argv),
        "seed_text": str(seed_text),
        "git_commit": current_git_commit(root),
        "git_tracked_working_tree_dirty": tracked_dirty,
        "git_working_tree_dirty": current_git_working_tree_dirty(root),
        "git_untracked_pipeline_code": untracked_pipeline,
        "pipeline_code_sha256": hash_pipeline_code_files(root),
        "python_version": sys.version.split()[0],
        "python_isolated": bool(sys.flags.isolated),
        "python_dont_write_bytecode": bool(sys.flags.dont_write_bytecode),
        "platform": platform.platform(),
        "parameters_sha256": sha256_file(parameters_file) if parameters_file and Path(parameters_file).is_file() else "",
        "inputs_sha256": hash_map(input_paths),
        "outputs_sha256": hash_map(output_paths),
        "summary": summary if summary is not None else {},
    }
    return record


def write_run_record(record_path, record_dict, *, archive_history=True):
    """Writes `record_dict` deterministically as sorted-key JSON to `record_path` AND appends an immutable copy inside `history/` so later reruns never erase earlier run summaries (fixes S-3)."""
    path = Path(record_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record_dict, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")

    if archive_history:
        history_dir = path.parent / "history"
        history_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime(ARCHIVE_STAMP_FORMAT)
        short_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
        seq = 1
        while True:
            suffix = "" if seq == 1 else f"_{seq:02d}"
            hist_path = history_dir / f"{path.stem}_{stamp}_{short_hash}{suffix}{path.suffix}"
            if not hist_path.exists():
                hist_path.write_text(text, encoding="utf-8")
                break
            seq += 1
    return path


def write_error_run_record(
    run_records_dir,
    *,
    segment,
    argv,
    seed_text,
    repo_root,
    exit_code,
    error_reason,
    parameters_file=None,
    input_paths=(),
    extra_summary=None,
):
    """Writes a deterministic `<segment>_error_run_record.json` (plus `history/` copy) on any failed or refused segment execution without leaking secrets."""
    summary_payload = {
        "status": "error",
        "exit_code": int(exit_code),
        "error_reason": str(error_reason)[:500],
    }
    if isinstance(extra_summary, dict):
        for k, v in extra_summary.items():
            if k not in summary_payload:
                summary_payload[k] = v
    rec = build_run_record_dict(
        segment=segment,
        argv=argv,
        seed_text=seed_text,
        repo_root=repo_root,
        input_paths=input_paths,
        output_paths=(),
        parameters_file=parameters_file,
        summary=summary_payload,
    )
    out_path = Path(run_records_dir) / f"{segment}_error_run_record.json"
    return write_run_record(out_path, rec, archive_history=True)


def load_run_record(record_path):
    """Loads a run-record JSON file under MAX_RECORD_BYTES."""
    path = Path(record_path)
    if not path.is_file():
        raise FileNotFoundError(f"Run record not found: {path}")
    if path.stat().st_size > MAX_RECORD_BYTES:
        raise ValueError(f"Run record exceeds {MAX_RECORD_BYTES} bytes")
    return json.loads(path.read_text(encoding="utf-8"))


def compare_run_records_for_replay(expected_record, replayed_record):
    """Compares two run records strictly on outputs, inputs, parameters, and summary while ignoring wall-clock timestamps per Section 12. Pure function.

    Returns dict(matches, differences, env_warnings). Never blocks a run.
    """
    differences = []
    env_warnings = []
    for env_key in (
        "python_version",
        "python_isolated",
        "python_dont_write_bytecode",
        "platform",
        "git_commit",
        "git_working_tree_dirty",
        "git_untracked_pipeline_code",
        "pipeline_code_sha256",
    ):
        if expected_record.get(env_key) != replayed_record.get(env_key):
            env_warnings.append(f"{env_key} differs: expected={expected_record.get(env_key)!r}, replayed={replayed_record.get(env_key)!r}")
    for check_key in ("segment", "seed_text", "parameters_sha256", "inputs_sha256", "outputs_sha256", "summary"):
        if expected_record.get(check_key) != replayed_record.get(check_key):
            differences.append(
                {
                    "field": check_key,
                    "expected": expected_record.get(check_key),
                    "replayed": replayed_record.get(check_key),
                }
            )
    return {
        "matches": len(differences) == 0,
        "differences": differences,
        "env_warnings": env_warnings,
    }

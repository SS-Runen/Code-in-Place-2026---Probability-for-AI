"""Deterministic run-record JSON writer (excluding clock times from compared content) and replay-run comparator.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 12 and 18 item 2.
"""
import datetime
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

CLOCK_FORMAT = "%Y-%m-%d %H:%M:%S %z"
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
    """Builds a structured run-record dictionary holding command, arguments, seed, git commit, Python/platform versions, and input/output SHA-256 hashes."""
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

    record = {
        "schema_version": "run_record_v1",
        "segment": segment,
        "recorded_at_clock_excluded_from_replay": datetime.datetime.now().astimezone().strftime(CLOCK_FORMAT),
        "command_argv": list(argv),
        "seed_text": str(seed_text),
        "git_commit": current_git_commit(root),
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "parameters_sha256": sha256_file(parameters_file) if parameters_file and Path(parameters_file).is_file() else "",
        "inputs_sha256": hash_map(input_paths),
        "outputs_sha256": hash_map(output_paths),
        "summary": summary if summary is not None else {},
    }
    return record


def write_run_record(record_path, record_dict):
    """Writes `record_dict` deterministically as sorted-key JSON to `record_path`."""
    path = Path(record_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record_dict, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")
    return path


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
    for env_key in ("python_version", "platform", "git_commit"):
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

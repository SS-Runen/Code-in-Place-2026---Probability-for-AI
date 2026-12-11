"""Runtime repository-root discovery (via git, else nearest parent holding .git) and canonical project path resolution without hardcoded home paths.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 13.1 and 14.
"""
from pathlib import Path
import subprocess

PROJECT_REL_PATH = Path("Final Project") / "AI-designed Investment Models"
PIPELINE_REL_PATH = PROJECT_REL_PATH / "Data pipeline"
PIPELINE_DATA_REL_PATH = PROJECT_REL_PATH / "Data Downloads" / "Pipeline data"
FETCH_PAGES_REL_PATH = PROJECT_REL_PATH / "Data Downloads" / "Download tools" / "fetch_pages.py"
CATALOG_REL_PATH = PROJECT_REL_PATH / "File_and_Folder_Catalog.md"
SOURCE_REGISTRY_REL_PATH = PIPELINE_REL_PATH / "Source registry.tsv"
SECRETS_REL_PATH = PROJECT_REL_PATH / "Secrets"


def find_repo_root_by_parents(start_path):
    """Finds the nearest ancestor of start_path containing a .git directory or file; returns None if not found. Pure given filesystem state."""
    current = Path(start_path).resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    return None


def find_repo_root(start_path=None):
    """Finds the repository root at run time via `git rev-parse --show-toplevel`, falling back to the nearest parent holding `.git`."""
    anchor = Path(start_path).resolve() if start_path is not None else Path(__file__).resolve()
    if anchor.is_file():
        anchor = anchor.parent
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(anchor),
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        if completed.returncode == 0:
            candidate = Path(completed.stdout.strip())
            if candidate.is_dir():
                return candidate.resolve()
    except (OSError, subprocess.SubprocessError):
        pass
    parent_root = find_repo_root_by_parents(anchor)
    if parent_root is None:
        raise FileNotFoundError(f"Could not locate repository root from {anchor}")
    return parent_root


def build_project_paths(repo_root):
    """Returns a dictionary of canonical Paths under repo_root without touching Secrets/. Pure function."""
    root = Path(repo_root).resolve()
    project = root / PROJECT_REL_PATH
    pipeline = root / PIPELINE_REL_PATH
    pipeline_data = root / PIPELINE_DATA_REL_PATH
    return {
        "repo_root": root,
        "project_dir": project,
        "pipeline_dir": pipeline,
        "pipeline_data_dir": pipeline_data,
        "raw_dir": pipeline_data / "raw",
        "processed_dir": pipeline_data / "processed",
        "run_records_dir": pipeline_data / "processed" / "run_records",
        "download_index": pipeline_data / "Download index.tsv",
        "dataset_index": pipeline_data / "Dataset index.tsv",
        "source_registry": root / SOURCE_REGISTRY_REL_PATH,
        "catalog_file": root / CATALOG_REL_PATH,
        "fetch_pages_script": root / FETCH_PAGES_REL_PATH,
        "secrets_dir": root / SECRETS_REL_PATH,
    }


def is_path_within(candidate_path, allowed_parent):
    """Returns True iff resolved candidate_path lies strictly inside resolved allowed_parent. Pure given path resolution."""
    resolved_candidate = Path(candidate_path).resolve()
    resolved_parent = Path(allowed_parent).resolve()
    try:
        resolved_candidate.relative_to(resolved_parent)
    except ValueError:
        return False
    return resolved_candidate != resolved_parent

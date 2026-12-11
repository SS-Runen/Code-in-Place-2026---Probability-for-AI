"""Pure directory walker and exact-bijection verifier for File_and_Folder_Catalog.md excluding Secrets/ and git-ignored data caches.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 14 and 18 item 7.
"""
import ast
import re
from pathlib import Path

EXCLUDED_REL_DIRS = frozenset({
    "Final Project/AI-designed Investment Models/Secrets",
    "Final Project/AI-designed Investment Models/Data Downloads/Reference pages/Pages as fetched",
    "Final Project/AI-designed Investment Models/Data Downloads/Reference pages/Pages as text",
    "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw",
    "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed",
})

CATALOG_ROW_PATTERN = re.compile(r"^\|\s*`(Final Project/AI-designed Investment Models/[^`]+)`\s*\|\s*(.*?)\s*\|$", re.M)
MAX_PY_BYTES_FOR_DOCSTRING = 2_000_000


def first_docstring_line(py_path):
    """Extracts the first non-empty line of a Python module docstring via AST (never imports or executes the module); returns '' if absent."""
    path = Path(py_path)
    if path.stat().st_size > MAX_PY_BYTES_FOR_DOCSTRING:
        return ""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return ""
    doc = ast.get_docstring(tree)
    if not doc:
        return ""
    for line in doc.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


def collect_catalogable_files(repo_root):
    """Collects sorted repository-relative POSIX paths of all reusable non-excluded files under `Final Project/AI-designed Investment Models/`, never entering Secrets/ or git-ignored data folders."""
    root = Path(repo_root).resolve()
    project_dir = root / "Final Project" / "AI-designed Investment Models"
    found = []

    def walk(directory):
        for child in sorted(directory.iterdir()):
            if child.name == "__pycache__":
                continue
            rel = child.relative_to(root).as_posix()
            if rel in EXCLUDED_REL_DIRS:
                continue
            if child.is_dir():
                walk(child)
            elif child.is_file():
                found.append(rel)

    if project_dir.is_dir():
        walk(project_dir)
    return sorted(found)


def parse_catalog_entries(catalog_text):
    """Parses `File_and_Folder_Catalog.md` markdown table rows into dict[repo_rel_path, description] plus duplicate path list. Pure function."""
    entries = {}
    duplicates = []
    for match in CATALOG_ROW_PATTERN.finditer(catalog_text):
        rel_path = match.group(1).strip()
        desc = match.group(2).strip()
        if rel_path in entries:
            duplicates.append(rel_path)
        entries[rel_path] = desc
    return entries, duplicates


def _normalize_for_docstring_compare(text):
    """Removes inline markdown backticks and collapses whitespace for docstring-prefix comparison. Pure function."""
    return " ".join(text.replace("`", "").split())


def check_catalog_bijection(repo_root, catalog_path=None):
    """Checks exact bijection between disk files and `File_and_Folder_Catalog.md` plus `.py` first-line docstring fidelity.

    Returns dict(ok, disk_count, catalog_count, missing_from_catalog, missing_from_disk, duplicates, docstring_mismatches).
    """
    root = Path(repo_root).resolve()
    cat_path = Path(catalog_path).resolve() if catalog_path else root / "Final Project" / "AI-designed Investment Models" / "File_and_Folder_Catalog.md"
    if not cat_path.is_file():
        return {
            "ok": False,
            "disk_count": 0,
            "catalog_count": 0,
            "missing_from_catalog": [],
            "missing_from_disk": [cat_path.as_posix()],
            "duplicates": [],
            "docstring_mismatches": [],
        }
    disk_files = set(collect_catalogable_files(root))
    entries, duplicates = parse_catalog_entries(cat_path.read_text(encoding="utf-8"))
    cat_files = set(entries.keys())
    missing_from_catalog = sorted(disk_files - cat_files)
    missing_from_disk = sorted(cat_files - disk_files)

    docstring_mismatches = []
    for rel in sorted(disk_files & cat_files):
        if rel.endswith(".py"):
            expected_line = first_docstring_line(root / rel)
            if expected_line:
                norm_expected = _normalize_for_docstring_compare(expected_line)
                norm_actual = _normalize_for_docstring_compare(entries[rel])
                if not norm_actual.startswith(norm_expected):
                    docstring_mismatches.append({"path": rel, "expected_prefix": expected_line, "actual": entries[rel]})

    ok = (
        not missing_from_catalog
        and not missing_from_disk
        and not duplicates
        and not docstring_mismatches
    )
    return {
        "ok": ok,
        "disk_count": len(disk_files),
        "catalog_count": len(cat_files),
        "missing_from_catalog": missing_from_catalog,
        "missing_from_disk": missing_from_disk,
        "duplicates": duplicates,
        "docstring_mismatches": docstring_mismatches,
    }


def render_missing_catalog_rows(repo_root, missing_paths):
    """Generates ready-to-insert Markdown table rows for uncataloged files using first docstring lines for `.py` files."""
    root = Path(repo_root).resolve()
    rows = []
    for rel in sorted(missing_paths):
        if rel.endswith(".py"):
            doc = first_docstring_line(root / rel)
            desc = doc if doc else "Python module (no module docstring)."
        else:
            desc = f"Reusable project file ({Path(rel).suffix or 'file'})."
        rows.append(f"| `{rel}` | {desc} |")
    return rows

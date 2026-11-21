"""What is on disk: descriptions and fingerprints for the central script aggregate_comparison.py (2026-11-21).

This file holds no analysis. It reads no data value. It reads:
    - the record files that the split pipeline wrote ("split_files.csv", "originals.sha256", "build_info.json",
      "test_set_opening_log.csv", and the schema files, of which only the number of columns is used);
    - the size and the date of last change of files;
    - the bytes of files, only to hash them (SHA-256, in blocks of BLOCK bytes).
Hashing a test copy does not show any value of it to anyone: only the 64 characters of the hash are kept.

Memory: record files are read up to MAX_RECORDS lines, a fingerprint holds at most MAX_FILES entries (three short
texts per file), a schema file above MAX_SCHEMA_BYTES is not read, and files are hashed in blocks.
The functions that return lines are generators, so a description is printed line by line and never held whole.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
from typing import Iterator

BLOCK = 1 << 20                  # bytes read at a time when hashing
MAX_RECORDS = 100_000            # lines of a record file
MAX_FILES = 100_000              # files in one fingerprint
MAX_SCHEMA_BYTES = 50_000_000    # largest schema file that is read for its number of columns
GENERATED = ("training", "test (locked)", "row_maps", "units", "schemas")   # folders that a build creates
FINGERPRINT_COLUMNS = ("root", "path", "bytes", "sha256", "rows", "columns")


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def changed_at(path: Path) -> str:
    """Date and time of the last change of a file, to the minute, local time."""
    return dt.datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def software_line() -> str:
    """The versions of Python and of the three packages, in the form replication_check.py prints."""
    import numpy, pandas, scipy   # only to read their versions
    return f"software | python={sys.version.split()[0]} numpy={numpy.__version__} pandas={pandas.__version__} scipy={scipy.__version__}"


def read_records(splits: Path) -> list[dict]:
    """The lines of split_files.csv (one per generated file); an empty list if the file is absent."""
    path = splits / "split_files.csv"
    if not path.is_file():
        return []
    out = []
    with open(path, encoding="utf-8", newline="") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            if i >= MAX_RECORDS:
                raise SystemExit(f"STOP: more than {MAX_RECORDS} records in {path}")
            out.append(row)
    return out


def read_baseline(splits: Path) -> dict[str, str]:
    """{relative path of an original file: recorded SHA-256} from originals.sha256; empty if the file is absent."""
    path = splits / "originals.sha256"
    out = {}
    if path.is_file():
        with open(path, encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                if i >= MAX_RECORDS:
                    raise SystemExit(f"STOP: more than {MAX_RECORDS} lines in {path}")
                if line.strip():
                    digest, rel = line.rstrip("\n").split("  ", 1)
                    out[rel] = digest
    return out


def split_state(splits: Path) -> str:
    """One of three texts: 'copies present', 'records only' (record files without generated folders) or 'empty'."""
    if any((splits / name).is_dir() for name in GENERATED):
        return "copies present"
    return "records only" if (splits / "build_info.json").is_file() or (splits / "originals.sha256").is_file() else "empty"


def columns_of(splits: Path, record: dict) -> str:
    """Number of columns of a data copy, from its schema file; '' if there is no schema file or it is too large."""
    name = Path(record["path"]).name
    schema = splits / "schemas" / record["dataset"] / (name + ".schema.json")
    if not schema.is_file() or schema.stat().st_size > MAX_SCHEMA_BYTES:
        return ""
    return str(len(json.loads(schema.read_text(encoding="utf-8")).get("columns", [])))


def opened_datasets(splits: Path) -> list[str]:
    """Datasets that have a line in the opening log."""
    path = splits / "test_set_opening_log.csv"
    if not path.is_file():
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        return [row["dataset"] for i, row in enumerate(csv.DictReader(fh)) if i < MAX_RECORDS]


def lock_lines(splits: Path) -> Iterator[str]:
    """One line per built dataset: locked or opened."""
    info = splits / "build_info.json"
    if not info.is_file():
        yield "test sets | no build record"
        return
    opened = opened_datasets(splits)
    for name in json.loads(info.read_text(encoding="utf-8"))["datasets"]:
        yield f"test set | {name} | {'opened, log entries=' + str(opened.count(name)) if name in opened else 'locked'}"


def originals_lines(downloads: Path, splits: Path, with_hash: bool) -> Iterator[str]:
    """The original files: how many of the recorded ones are present, and with with_hash how many have the recorded SHA-256."""
    base = read_baseline(splits)
    if not downloads.is_dir():
        yield f"originals | folder absent | {downloads}"
        return
    present = [rel for rel in base if (downloads / rel).is_file()]
    size = sum((downloads / rel).stat().st_size for rel in present)
    yield f"originals | recorded in originals.sha256={len(base)} present={len(present)} absent={len(base) - len(present)} bytes of the present ones={size}"
    if with_hash:
        equal = sum(1 for rel in present if sha256_file(downloads / rel) == base[rel])
        yield f"originals | hashed now={len(present)} with the recorded SHA-256={equal} with another SHA-256={len(present) - equal}"


def copies_lines(splits: Path, with_hash: bool, per_file: bool, datasets: tuple[str, ...] = ()) -> Iterator[str]:
    """The generated files: per dataset and side the files, rows and bytes; per file (per_file) its characteristics."""
    records = [r for r in read_records(splits) if not datasets or r["dataset"] in datasets]
    yield f"split folder | {split_state(splits)} | generated files recorded={len(records)}"
    info = splits / "build_info.json"
    if info.is_file():
        yield f"split folder | built at={json.loads(info.read_text(encoding='utf-8'))['built_at']}"
    for dataset in sorted({r["dataset"] for r in records}):
        for side in ("training", "test"):
            rows = [r for r in records if r["dataset"] == dataset and r["role"] == "data copy" and r["split"] == side]
            there = [r for r in rows if (splits / r["path"]).is_file()]
            yield (f"data copies | {dataset} | {side} | files recorded={len(rows)} present={len(there)} rows={sum(int(r['rows']) for r in rows)} "
                   f"bytes recorded={sum(int(r['bytes']) for r in rows)} bytes on disk={sum((splits / r['path']).stat().st_size for r in there)}")
    wrong = 0
    for r in records:
        p = splits / r["path"]
        if not p.is_file():
            if per_file:
                yield f"file | {r['path']} | {r['role']} | absent | rows recorded={r['rows']} sha256 recorded={r['sha256']}"
            continue
        now = sha256_file(p) if with_hash else ""
        wrong += bool(now) and now != r["sha256"]
        if per_file:
            yield (f"file | {r['path']} | {r['role']} | rows={r['rows']} columns={columns_of(splits, r) if r['role'] == 'data copy' else ''} bytes={p.stat().st_size} "
                   f"changed={changed_at(p)} sha256 recorded={r['sha256']}" + (f" sha256 now={now} equal={'yes' if now == r['sha256'] else 'NO'}" if with_hash else ""))
    if with_hash:
        yield f"generated files | hashed now={sum(1 for r in records if (splits / r['path']).is_file())} with another SHA-256 than recorded={wrong}"


def outputs_lines(analysis: Path, scripts, with_hash: bool, per_file: bool) -> Iterator[str]:
    """The saved outputs of the analysis scripts (scripts: rows of replication_check.SCRIPTS)."""
    present = 0
    for folder, script, needed in scripts:
        saved = analysis / folder / (Path(script).stem + " output.txt")
        present += saved.is_file()
        if per_file:
            facts = f"bytes={saved.stat().st_size} changed={changed_at(saved)}" + (f" sha256={sha256_file(saved)}" if with_hash else "") if saved.is_file() else "no saved output"
            yield f"step | {folder}/{script} | reads={','.join(needed) if needed else 'no data'} | saved output: {facts}"
    yield f"analysis scripts | listed={len(scripts)} with a saved output={present}"


def fingerprint(roots: dict[str, Path]) -> dict[tuple[str, str], tuple[int, str]]:
    """{(root name, relative path): (bytes, SHA-256)} of every file under the given folders, cache folders left out."""
    out = {}
    for name, root in roots.items():
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                if len(out) >= MAX_FILES:
                    raise SystemExit(f"STOP: more than {MAX_FILES} files in the fingerprint")
                out[(name, p.relative_to(root).as_posix())] = (p.stat().st_size, sha256_file(p))
    return out


def compare_fingerprints(before: dict, after: dict) -> tuple[list, list, list]:
    """(keys only in after, keys only in before, keys with other bytes or SHA-256). Pure."""
    return sorted(set(after) - set(before)), sorted(set(before) - set(after)), sorted(k for k in set(before) & set(after) if tuple(before[k]) != tuple(after[k]))


def difference_lines(before: dict, after: dict, limit: int = 50) -> Iterator[str]:
    """The comparison of two fingerprints as lines: one total, then up to limit file names."""
    new, gone, changed = compare_fingerprints(before, after)
    yield f"fingerprints | files before={len(before)} after={len(after)} new={len(new)} gone={len(gone)} other content={len(changed)}"
    for label, keys in (("new", new), ("gone", gone), ("other content", changed)):
        for root, rel in keys[:limit]:
            yield f"    {label} | {root} | {rel}"


def write_fingerprint(path: Path, fp: dict, splits_root: str, splits: Path) -> int:
    """Write a fingerprint as a table; rows and columns are added for the data copies. Returns the number of lines."""
    known = {r["path"]: r for r in read_records(splits)}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(FINGERPRINT_COLUMNS)
        for (root, rel), (size, digest) in sorted(fp.items()):
            r = known.get(rel) if root == splits_root else None
            w.writerow([root, rel, size, digest, r["rows"] if r else "", columns_of(splits, r) if r and r["role"] == "data copy" else ""])
    return len(fp)


def read_fingerprint(path: Path) -> dict[tuple[str, str], tuple[int, str]]:
    """Read a table written by write_fingerprint."""
    out = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            if i >= MAX_FILES:
                raise SystemExit(f"STOP: more than {MAX_FILES} lines in {path}")
            out[(row["root"], row["path"])] = (int(row["bytes"]), row["sha256"])
    return out

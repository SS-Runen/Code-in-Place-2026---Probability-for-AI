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
import io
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


def only_record_of_originals(splits: Path) -> bool:
    """True if a split folder holds exactly one file, originals.sha256, and nothing else: the record that a request for extraction wrote before a build that then wrote nothing.

    Such a folder is not the project's set of record files (those are six files, build_info.json among them), so a build can go on in it.
    """
    return splits.is_dir() and [p.relative_to(splits).as_posix() for p in splits.rglob("*") if p.is_file()] == ["originals.sha256"]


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


def fingerprint(roots: dict[str, Path], left_out: tuple[tuple[str, str], ...] = ()) -> dict[tuple[str, str], tuple[int, str]]:
    """{(root name, relative path): (bytes, SHA-256)} of every file under the given folders, cache folders left out.

    left_out: (root name, relative path) of single files that are not hashed and not compared: the documents that no program writes
    (the student's order of 2026-11-23, decision record, entry 186: "The hash checks should always skip them.").
    """
    out, skipped = {}, set(left_out)
    for name, root in roots.items():
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and (name, p.relative_to(root).as_posix()) not in skipped:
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


def fingerprint_text(fp: dict, splits_root: str, splits: Path) -> str:
    """A fingerprint as the text of a table (at most MAX_FILES lines); rows and columns are added for the data copies, from the split's records."""
    known = {r["path"]: r for r in read_records(splits)}
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(FINGERPRINT_COLUMNS)
    for (root, rel), (size, digest) in sorted(fp.items()):
        r = known.get(rel) if root == splits_root else None
        w.writerow([root, rel, size, digest, r["rows"] if r else "", columns_of(splits, r) if r and r["role"] == "data copy" else ""])
    return out.getvalue()


def write_fingerprint(path: Path, fp: dict, splits_root: str, splits: Path) -> int:
    """Write a fingerprint as a table, over a file that exists; the caller decides whether that may be done (the central script asks the person first). Returns the number of lines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(fingerprint_text(fp, splits_root, splits))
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


# The list of hashes in force (added 2026-11-22; decision record, entries 173 to 175): a list in the form of sha256sum.
# A difference between a file and its listed SHA-256 is an incident that is reported with a warning. It stops nothing.

def hashes_of(root: Path, folders: tuple[str, ...], files: tuple[str, ...], left_out: tuple[str, ...] = ()) -> dict[str, str]:
    """{path from root: SHA-256} of every file under the named folders of root, and of the named files of root.

    Paths are written with forward slashes. Cache folders are left out, and so is every path that is one of left_out
    or lies under one of them. A folder or file that does not exist gives nothing.
    """
    out = {}
    for folder in folders:
        if not (root / folder).is_dir():
            continue
        for p in (root / folder).rglob("*"):
            rel = p.relative_to(root).as_posix()
            if p.is_file() and "__pycache__" not in p.parts and not any(rel == x or rel.startswith(x + "/") for x in left_out):
                if len(out) >= MAX_FILES:
                    raise SystemExit(f"STOP: more than {MAX_FILES} files under {root}")
                out[rel] = sha256_file(p)
    for name in files:
        if (root / name).is_file():
            out[name] = sha256_file(root / name)
    return out


# Commentary of this method: the documents under its checked folders that no program writes; they are edited directly, by the student or by the AI. Paths from the method folder.
# The student's orders (decision record, entries 181, 182 and 186): "The file checks should only apply to analysis steps, not to metadata or commentary." and "The hash checks should always skip them."
# A document that a script of the analysis writes is a result and is not named here. The unit test T25 checks that these four are all the documents under the checked folders which no program writes.
COMMENTARY = ("Central script/Idempotence checks.md", "Data pipeline/README.md", "Analysis/23 Band yardsticks/Published yardsticks and study documents.md", "Analysis/28 Program for the test rule/How the form of the second round was filled.md")


def left_out_under(folder: str, left_out: tuple[str, ...]) -> tuple[str, ...]:
    """Those of the left-out paths that lie under a folder, written from that folder. Pure."""
    return tuple(name[len(folder) + 1:] for name in left_out if name.startswith(folder + "/"))


def left_out_files(root: Path, left_out: tuple[str, ...]) -> list[str]:
    """The paths of left_out that are files under root, in the order given: the single files that hashes_of leaves out by name. A folder that is left out is not among them, and neither is a name that does not exist."""
    return [name for name in left_out if (root / name).is_file()]


def read_hash_list(path: Path) -> dict[str, str]:
    """{path: SHA-256} of a list in the form of sha256sum (SHA-256, two spaces, path). Lines that begin with # and empty lines are left out. A list that does not exist gives {}."""
    out = {}
    if path.is_file():
        with open(path, encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                if i >= MAX_RECORDS:
                    raise SystemExit(f"STOP: more than {MAX_RECORDS} lines in {path}")
                line = line.rstrip("\n")
                if line and not line.startswith("#"):
                    out[line[66:]] = line[:64]
    return out


def hash_list_text(heading: tuple[str, ...], hashes: dict[str, str]) -> str:
    """The text of a list of hashes: the heading lines as comments, then one line per file, in the order of the paths. Pure. The text holds no date."""
    return "".join(f"# {line}\n" for line in heading) + "".join(f"{hashes[path]}  {path}\n" for path in sorted(hashes))


def no_longer_checked(root: Path, absent: list[str]) -> list[str]:
    """Those of the listed paths which are not among the checked files now and which exist as files under root, in the order given.

    The list names such a file, and the rule of what is checked has left it out since the list was written. It is not gone, so it is not called absent. The other paths of absent are files that are gone.
    """
    return [path for path in absent if (root / path).is_file()]


def hash_incident_lines(listed: dict[str, str], now: dict[str, str], limit: int = 50, kept: tuple[str, ...] | list[str] = ()) -> Iterator[str]:
    """The comparison of files with a list of hashes as lines, for a person who is asked whether the list may be written anew: one line of totals, then at most limit files of each kind, each with the SHA-256 that is compared. Pure.

    kept: those of the listed paths that are not among now and that exist as files all the same (no_longer_checked). They are told apart from the paths that are gone; the line of totals counts them only where there is one.
    """
    other, absent, unlisted = hash_incidents(listed, now)
    gone, still = [path for path in absent if path not in kept], [path for path in absent if path in kept]
    yield f"files listed={len(listed)} with the listed SHA-256={len(listed) - len(other) - len(absent)} other content={len(other)} absent={len(gone)}" + (f" listed and no longer checked={len(still)}" if still else "") + f" | files not in the list={len(unlisted)}"
    for path in other[:limit]:
        yield f"other content | {path} | SHA-256 listed {listed[path]} | SHA-256 now {now[path]}"
    for path in gone[:limit]:
        yield f"listed and absent now | {path} | SHA-256 listed {listed[path]}"
    for path in still[:limit]:
        yield f"listed, and no longer among the checked files (the file exists) | {path} | SHA-256 listed {listed[path]}"
    for path in unlisted[:limit]:
        yield f"not in the list | {path} | SHA-256 now {now[path]}"


def fingerprint_incident_lines(recorded: dict, now: dict, limit: int = 50) -> Iterator[str]:
    """The comparison of two fingerprints as lines, for a person who is asked whether the record may be written anew: one line of totals, then at most limit files of each kind, each with the bytes and the SHA-256 that are compared. Pure."""
    new, gone, changed = compare_fingerprints(recorded, now)
    yield f"files recorded={len(recorded)} now={len(now)} new={len(new)} gone={len(gone)} other content={len(changed)}"
    for root, rel in changed[:limit]:
        yield f"other content | {root} | {rel} | recorded bytes={recorded[(root, rel)][0]} sha256={recorded[(root, rel)][1]} | now bytes={now[(root, rel)][0]} sha256={now[(root, rel)][1]}"
    for root, rel in gone[:limit]:
        yield f"recorded and gone now | {root} | {rel} | recorded bytes={recorded[(root, rel)][0]} sha256={recorded[(root, rel)][1]}"
    for root, rel in new[:limit]:
        yield f"not in the record | {root} | {rel} | now bytes={now[(root, rel)][0]} sha256={now[(root, rel)][1]}"


def hash_incidents(listed: dict[str, str], now: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    """(paths whose SHA-256 now is not the listed one, listed paths that are not among now, paths that are not listed), each sorted. Pure.

    A listed path that is not among now is a file that is gone, or a file that is no longer among the checked files; no_longer_checked tells the two apart.
    """
    return (sorted(p for p in listed if p in now and now[p] != listed[p]), sorted(p for p in listed if p not in now), sorted(p for p in now if p not in listed))

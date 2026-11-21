"""Compare a rebuilt split with the project's recorded split, file by file (2026-11-19).

For someone who downloaded the data themselves and rebuilt the training and test copies with split_pipeline.py.
The project cannot hand out its copies of the data (the providers' terms), but it publishes the SHA-256 of every
original file and of every generated file. Two files with the same SHA-256 hold the same bytes, so equal hashes
show that the rebuilt copies are the project's copies without anyone exchanging data.

Use:
    python -I -B compare_split_records.py "<folder with the project's records>" "<folder of your build>"
Both folders hold originals.sha256 and split_files.csv; the build folder also holds the generated files.

What is compared, for the datasets that the build contains:
    1. the generated files listed in the two split_files.csv: same paths, and per path the same side, role, number
       of rows, size and SHA-256;
    2. the generated files themselves: each is hashed again and compared with the project's recorded SHA-256;
    3. the original files: every file of the build's originals.sha256 that the project also recorded.
Prints counts and file names only. No data value is read as a value: files are only hashed, in blocks of BLOCK bytes.
Exit status 1 if anything differs.
"""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

BLOCK = 1 << 20          # bytes read at a time when hashing
MAX_RECORDS = 100_000    # lines of a record file that this script accepts
COMPARED = ("dataset", "source_file", "split", "role", "rows", "bytes", "sha256")


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def read_split_files(path: Path) -> dict[str, dict]:
    """{path of a generated file: its record} from a split_files.csv. Stops above MAX_RECORDS lines."""
    out = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            if i >= MAX_RECORDS:
                raise SystemExit(f"STOP: more than {MAX_RECORDS} records in {path}")
            out[row["path"]] = row
    return out


def read_baseline(path: Path) -> dict[str, str]:
    """{relative path of an original file: SHA-256} from an originals.sha256. Stops above MAX_RECORDS lines."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            if i >= MAX_RECORDS:
                raise SystemExit(f"STOP: more than {MAX_RECORDS} lines in {path}")
            if line.strip():
                digest, rel = line.rstrip("\n").split("  ", 1)
                out[rel] = digest
    return out


def compare_records(project: dict[str, dict], build: dict[str, dict]) -> tuple[list[str], list[str], list[str]]:
    """(paths only in the build, paths only in the project for the build's datasets, paths whose records differ). Pure."""
    datasets = {r["dataset"] for r in build.values()}
    project = {p: r for p, r in project.items() if r["dataset"] in datasets}
    only_build = sorted(set(build) - set(project))
    only_project = sorted(set(project) - set(build))
    different = sorted(p for p in set(build) & set(project) if any(build[p][c] != project[p][c] for c in COMPARED))
    return only_build, only_project, different


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit('use: python -I -B compare_split_records.py "<folder with the project\'s records>" "<folder of your build>"')
    project_dir, build_dir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if project_dir == build_dir:
        raise SystemExit("STOP: the two folders are the same folder")
    project, build = read_split_files(project_dir / "split_files.csv"), read_split_files(build_dir / "split_files.csv")
    datasets = sorted({r["dataset"] for r in build.values()})
    only_build, only_project, different = compare_records(project, build)
    print(f"datasets in the build | {len(datasets)} | {', '.join(datasets)}")
    print(f"generated files, records | in the build={len(build)} in the project for these datasets={len(build) - len(only_build) + len(only_project)} "
          f"only in the build={len(only_build)} only in the project={len(only_project)} records that differ={len(different)}")
    for name in (only_build + only_project + different)[:20]:
        print(f"    record differs or is missing | {name}")
    rehashed = [p for p in sorted(build) if p in project]
    wrong = [p for p in rehashed if not (build_dir / p).is_file() or sha256_file(build_dir / p) != project[p]["sha256"]]
    print(f"generated files, hashed again | files={len(rehashed)} with the project's SHA-256={len(rehashed) - len(wrong)} other content or missing={len(wrong)}")
    for name in wrong[:20]:
        print(f"    other content or missing | {name}")
    base_project, base_build = read_baseline(project_dir / "originals.sha256"), read_baseline(build_dir / "originals.sha256")
    shared = sorted(set(base_build) & set(base_project))
    other = [r for r in shared if base_build[r] != base_project[r]]
    unknown = sorted(set(base_build) - set(base_project))
    print(f"original files | in the build's baseline={len(base_build)} also recorded by the project={len(shared)} of them with the same SHA-256={len(shared) - len(other)} "
          f"with another SHA-256={len(other)} not recorded by the project={len(unknown)}")
    for name in (other + unknown)[:20]:
        print(f"    other content or not recorded by the project | {name}")
    data_copies = [p for p in rehashed if build[p]["role"] == "data copy"]
    print(f"data copies among the generated files | {len(data_copies)} | training={sum(1 for p in data_copies if build[p]['split'] == 'training')} test={sum(1 for p in data_copies if build[p]['split'] == 'test')}")
    failed = bool(only_build or only_project or different or wrong or other)
    print("result |", "DIFFERENT" if failed else "SAME")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

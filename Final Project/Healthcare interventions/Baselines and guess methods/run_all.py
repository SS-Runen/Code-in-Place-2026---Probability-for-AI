"""Run every calculation of this folder twice, and show that nothing outside this folder changed (2026-11-21).

    python -I -B run_all.py            runs each script twice and reports, for each: whether its printed text equals
                                       its saved output, whether the second run prints the same as the first, and
                                       whether the files of its folder are the same after the second run as after the first
    python -I -B run_all.py --write    the same, and the first run's printed text is saved as "<script> output.txt"
                                       (for the first time, or after an intended change of a script)

Why twice: a calculation must depend only on the training copies, the pipeline's saved results, the code and the
file earlier_trials.csv. If a second run printed another number or left another file, something else would decide
the numbers as well (the purpose is written out in "Central script/Idempotence checks.md" of the method folder).

Nothing outside this folder may change. Before the first run and after the last, every file of the analysis pipeline
(the folder "Comparison of Aggregate Health Metrics") and of "Data downloads" is fingerprinted by size and SHA-256,
with the pipeline's own function (disk_state.fingerprint of the central script; imported, not changed). The two
fingerprints must be equal. Hashing a test copy shows no value of it: only the 64 characters of the hash are kept.
Cache folders (__pycache__) are counted separately, because that fingerprint leaves them out; importing a module of
the pipeline must not create one there.

Script 7 reads the test copies of the two studies and therefore stops, with exit status 2 and a line that begins
with "not run |", while a test set is locked. That is reported as "not run" and is not counted as a difference
(added 2026-11-22). From the student's opening on it is run and compared like the others.

Exit status: 0 everything the same; 1 something differs or a script failed.
Memory: files are hashed in blocks; a script's printed text (some hundred lines) is held whole.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pipeline_access as pa

sys.path.insert(0, str(pa.METHOD / "Central script"))
import disk_state as ds

SCRIPTS = (("1 Baselines and weights", "baselines_and_weights.py"),
           ("2 Before-programme differences", "before_programme.py"),
           ("3 Earlier trials", "start_values_from_other_trials.py"),
           ("4 Per-person bars", "per_person_bars.py"),
           ("5 Weighted guess formula check (simulated)", "formula_check.py"),
           ("6 Baselines on the training copies", "baselines_on_training_copies.py"),
           ("7 Baselines scored on the test differences", "score_on_test_differences.py"))
OUTSIDE = {"method folder": pa.METHOD, "Data downloads": HERE.parent / "Data downloads"}


def run(folder: Path, script: str) -> tuple[int, str]:
    """(exit status, printed text) of one run of a script in its own folder, in a new Python process with -I -B."""
    done = subprocess.run([sys.executable, "-I", "-B", script], cwd=folder, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout + (("[error output]\n" + done.stderr) if done.stderr else "")


def cache_folders(root: Path) -> int:
    """The number of __pycache__ folders under root."""
    return sum(1 for p in root.rglob("__pycache__") if p.is_dir())


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run every calculation of this folder twice and compare.")
    ap.add_argument("--write", action="store_true", help="save the first run's printed text as the script's saved output")
    a = ap.parse_args(argv)

    before, caches_before = ds.fingerprint(OUTSIDE), cache_folders(pa.METHOD)
    print("outside this folder, before the runs | files fingerprinted |", len(before), "| cache folders in the method folder |", caches_before, flush=True)
    ok = True
    print("script | exit status, first run | printed text equal to the saved output | second run prints the same | files of its folder the same after the second run | the script's own line of checks")
    for folder_name, script in SCRIPTS:
        folder = HERE / folder_name
        saved_path = folder / (Path(script).stem + " output.txt")
        status, first = run(folder, script)
        if status == 2 and any(line.startswith("not run |") for line in first.splitlines()):
            print(f"{folder_name}/{script}", "| 2 | not run: a test set is locked | not run | not run | no line of checks", flush=True)
            continue
        after_first = ds.fingerprint({"folder": folder})
        status_second, second = run(folder, script)
        after_second = ds.fingerprint({"folder": folder})
        if a.write:
            saved_path.write_text(first, encoding="utf-8")
        saved = saved_path.read_text(encoding="utf-8") if saved_path.exists() else None
        new, gone, changed = ds.compare_fingerprints(after_first, after_second)
        same_files = not (new or gone or changed)
        checks = next((line for line in reversed(first.splitlines()) if line.startswith("checks |")), "no line of checks")
        good = status == 0 and status_second == 0 and saved == first and second == first and same_files and "failed=0" in checks
        ok = ok and good
        print(f"{folder_name}/{script}", "|", status, "|", "no saved output" if saved is None else ("yes" if saved == first else "NO"), "|", "yes" if second == first else "NO", "|", "yes" if same_files else "NO", "|", checks, flush=True)

    after, caches_after = ds.fingerprint(OUTSIDE), cache_folders(pa.METHOD)
    new, gone, changed = ds.compare_fingerprints(before, after)
    untouched = not (new or gone or changed) and caches_after == caches_before
    for line in ds.difference_lines(before, after):
        print("outside this folder, after the runs |", line.strip())
    print("outside this folder, after the runs | cache folders in the method folder |", caches_after, "| nothing changed, added or removed |", "yes" if untouched else "NO")
    print("result |", "everything the same" if ok and untouched else "SOMETHING DIFFERS")
    return 0 if ok and untouched else 1


if __name__ == "__main__":
    sys.exit(main())

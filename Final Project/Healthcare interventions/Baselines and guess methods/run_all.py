"""Run every calculation of this folder twice, and show that nothing outside this folder changed (2026-11-21).

    python -I -B run_all.py            runs each script twice and reports, for each: whether its printed text equals
                                       its saved output, whether the second run prints the same as the first, and
                                       whether the files of its folder are the same after the second run as after the first
    python -I -B run_all.py --write    the same, and the first run's printed text is saved as "<script> output.txt"
                                       (for the first time, or after an intended change of a script); a saved output that
                                       exists with other text is replaced only after the typed answer yes

Why twice: a calculation must depend only on the training copies, the pipeline's saved results, the code and the
file earlier_trials.csv. If a second run printed another number or left another file, something else would decide
the numbers as well (the purpose is written out in "Central script/Idempotence checks.md" of the method folder).

Nothing outside this folder may change. Before the first run and after the last, every file of the analysis pipeline
(the folder "Comparison of Aggregate Health Metrics") and of "Data downloads" is fingerprinted by size and SHA-256,
with the pipeline's own function (disk_state.fingerprint of the central script; imported, not changed). The two
fingerprints must be equal. Hashing a test copy shows no value of it: only the 64 characters of the hash are kept.
Cache folders (__pycache__) are counted separately, because that fingerprint leaves them out; importing a module of
the pipeline must not create one there. The documents that no program writes are left out of these fingerprints, and of the
comparison of a script's folder before and after its runs (the student's order of 2026-11-23, decision record, entry 186:
"The hash checks should always skip them."): the four of the pipeline (disk_state.COMMENTARY) and the one of this folder (hashes_in_force.COMMENTARY).

Script 7 reads the test copies of the two studies and therefore stops, with exit status 2 and a line that begins
with "not run |", while a test set is locked. That is reported as "not run" and is not counted as a difference
(added 2026-11-22). From the student's opening on it is run and compared like the others.

A hash mismatch warns and stops nothing (added 2026-11-22; decision record, entry 174). Before the runs, the files
of this folder that the list "Hashes in force.sha256" holds are compared with it (hashes_in_force.py; the list does not
hold README.md, the two lists and the document that no program writes: decision record, entries 181 and 182). For each file that has another SHA-256
than listed, a line that begins with "warning | hash mismatch" is printed. Then everything runs as it would have: the
warning changes no result line and no exit status. With no list, or no difference, nothing is printed. Where the comparison
itself cannot be made (a list that cannot be read, or that is beyond the limits), one warning line says so, and everything runs all the same.

Earlier output is overwritten only after the person's yes (added 2026-11-22; decision record, entry 176: "request
confirmation in case of actions that would overwrite previous output. Confirmation means the user must enter input to
approve or deny an action."). The scripts of this folder write their own tables and guess sheets anew when they run.
Before a script is started, a copy of the files of its folder is kept in a temporary folder outside the project. Where
the two runs have given an earlier file other content, the files are named and the person is asked: on yes the new
content stays; on no, and where no answer can be read, the earlier content is put back. So a script writes first and
a no undoes it; the scripts are not changed for this, and a script started by hand replaces its tables without a
question. Writing the same content again leads to no question. The question and its rules are in confirmation.py of
the pipeline (imported, not changed). A line that begins with "confirmation" shows that a question was put.

Exit status: 0 everything the same; 1 something differs or a script failed.
Memory: files are hashed in blocks; of a script's printed text (some hundred lines) and of its error output at most MAX_PRINTED characters each are read.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pipeline_access as pa
import hashes_in_force as hif
import confirmation          # of the pipeline: the question that the person answers by typing, and the guard against overwriting earlier output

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
OUTSIDE_LEFT_OUT = tuple(("method folder", name) for name in ds.COMMENTARY)   # the documents of the method that no program writes are not hashed (decision record, entry 186: "The hash checks should always skip them.")


MAX_PRINTED = 5_000_000      # characters of a script's printed text, and of its error output, that are read into memory


def run(folder: Path, script: str) -> tuple[int, str]:
    """(exit status, printed text) of one run of a script in its own folder, in a new Python process with -I -B.

    The printed text and the error output go to temporary files, of each of which at most MAX_PRINTED characters are read into memory (since 2026-11-22; until then both were held whole, whatever their length).
    A script that printed more is reported as failed: its status is given as 1 where it was 0, and a last line says that the text was cut.
    """
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as printed, tempfile.TemporaryFile(mode="w+", encoding="utf-8") as errors:
        status = subprocess.run([sys.executable, "-I", "-B", script], cwd=folder, stdin=subprocess.DEVNULL, stdout=printed, stderr=errors).returncode   # no input: its text is not shown while it runs, so it must not wait for an answer
        printed.seek(0)
        errors.seek(0)
        text, error_text = printed.read(MAX_PRINTED + 1), errors.read(MAX_PRINTED + 1)
    cut = len(text) > MAX_PRINTED or len(error_text) > MAX_PRINTED
    text = text[:MAX_PRINTED] + (("[error output]\n" + error_text[:MAX_PRINTED]) if error_text else "")
    if cut:
        return status or 1, text + f"\n[the text was cut here: the script printed more than the {MAX_PRINTED} characters that are read]\n"
    return status, text


def asked(folder_name: str, script: str, what: str, yes: str, no: str) -> bool:
    """Put the question of the guard to the person (confirmation.ask), after a line that names the script whose runs it is about."""
    print("earlier output |", f"{folder_name}/{script}", "| its two runs are done; a question follows before earlier content is lost", flush=True)
    return confirmation.ask(what, yes, no)


def cache_folders(root: Path) -> int:
    """The number of __pycache__ folders under root."""
    return sum(1 for p in root.rglob("__pycache__") if p.is_dir())


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run every calculation of this folder twice and compare.")
    ap.add_argument("--write", action="store_true", help="save the first run's printed text as the script's saved output")
    a = ap.parse_args(argv)

    try:
        warnings = hif.warning_lines()    # a file of this folder with another SHA-256 than the list of hashes in force names: a warning, and the runs go on
    except (Exception, SystemExit) as problem:      # the comparison itself could not be made (a list that cannot be read, or that is beyond the limits): that stops nothing either
        warnings = [f"warning | hash mismatch | the files of this folder could not be compared with the list of hashes in force ({type(problem).__name__}: {problem}) | the run goes on: a hash mismatch stops nothing | 'hashes_in_force.py' says what is wrong with the list"]
    for line in warnings:
        print(line, flush=True)
    before, caches_before = ds.fingerprint(OUTSIDE, OUTSIDE_LEFT_OUT), cache_folders(pa.METHOD)
    print("outside this folder, before the runs | files fingerprinted |", len(before), "| cache folders in the method folder |", caches_before, flush=True)
    ok = True
    print("script | exit status, first run | printed text equal to the saved output | second run prints the same | files of its folder the same after the second run | the script's own line of checks")
    for number, (folder_name, script) in enumerate(SCRIPTS, start=1):
        folder = HERE / folder_name
        saved_path = folder / (Path(script).stem + " output.txt")
        commentary = ds.left_out_under(folder_name, hif.COMMENTARY)      # the documents of this script's folder that no program writes: not hashed, not compared, not asked about
        folder_left_out = tuple(("folder", name) for name in commentary)

        def both_runs(folder=folder, script=script, folder_left_out=folder_left_out):
            """The two runs of one script, with the fingerprint of its folder after each; after a first run that says a test set is locked, no second run."""
            status, first = run(folder, script)
            if status == 2 and any(line.startswith("not run |") for line in first.splitlines()):
                return None
            after_first = ds.fingerprint({"folder": folder}, folder_left_out)
            status_second, second = run(folder, script)
            return status, first, after_first, status_second, second, ds.fingerprint({"folder": folder}, folder_left_out)

        with tempfile.TemporaryDirectory(prefix="earlier files ") as scratch:     # outside the project; the copy of the folder's files before the runs is kept there
            done, guard, names = confirmation.guarded(folder, Path(scratch) / f"{number}", f"{folder_name}/{script}", both_runs, question=lambda what, yes, no: asked(folder_name, script, what, yes, no), left_out=commentary)
        if done is None:
            print(f"{folder_name}/{script}", "| 2 | not run: a test set is locked | not run | not run | no line of checks", flush=True)
            continue
        status, first, after_first, status_second, second, after_second = done
        if a.write:
            print("saved output |", f"{folder_name}/{script}", "|", confirmation.write_text(saved_path, first, f"the saved output of {folder_name}/{script}"), flush=True)
        saved = saved_path.read_text(encoding="utf-8") if saved_path.exists() else None
        new, gone, changed = ds.compare_fingerprints(after_first, after_second)
        same_files = not (new or gone or changed)
        checks = next((line for line in reversed(first.splitlines()) if line.startswith("checks |")), "no line of checks")
        good = status == 0 and status_second == 0 and saved == first and second == first and same_files and "failed=0" in checks and guard == "nothing replaced"
        ok = ok and good
        print(f"{folder_name}/{script}", "|", status, "|", "no saved output" if saved is None else ("yes" if saved == first else "NO"), "|", "yes" if second == first else "NO", "|", "yes" if same_files else "NO", "|", checks,
              *([] if guard == "nothing replaced" else ["| EARLIER FILES GIVEN OTHER CONTENT BY THE RUNS:", len(names), "| the person's answer:", guard]), flush=True)

    after, caches_after = ds.fingerprint(OUTSIDE, OUTSIDE_LEFT_OUT), cache_folders(pa.METHOD)
    new, gone, changed = ds.compare_fingerprints(before, after)
    untouched = not (new or gone or changed) and caches_after == caches_before
    for line in ds.difference_lines(before, after):
        print("outside this folder, after the runs |", line.strip())
    print("outside this folder, after the runs | cache folders in the method folder |", caches_after, "| nothing changed, added or removed |", "yes" if untouched else "NO")
    print("result |", "everything the same" if ok and untouched else "SOMETHING DIFFERS")
    return 0 if ok and untouched else 1


if __name__ == "__main__":
    sys.exit(main())

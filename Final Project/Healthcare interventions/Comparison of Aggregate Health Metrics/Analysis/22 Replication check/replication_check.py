"""Rerun every analysis script and compare what it prints and writes with what is saved (2026-11-19).

Purpose: one command with which the student, a grader or another person's AI agent can test whether the saved
results of this project come out of the saved code and the training copies.

For each script in the table SCRIPTS:
    1. If a training copy the script needs is absent, the script is not run and is reported as NOT RUN.
    2. The script is run in its own folder, in a new Python process with the flags -I and -B, by the same Python
       that runs this file. What it prints goes to a temporary file outside the project.
    3. The printed text is compared, byte for byte, with the saved "<script name> output.txt" beside the script.
    4. Every file in the script's folder is hashed before and after the run. A script that rewrites one of its
       products (a table in a .md or .csv file) with other content is reported, with the file's name.
Result per script: SAME, DIFFERENT, NOT RUN or FAILED. Exit status 1 if any script is DIFFERENT or FAILED.

Limits of this check, stated so that it is not taken for more than it is:
    - It shows that code + training copies give the saved numbers again. It does not show that the method is right.
    - The scripts overwrite their own products. If a product comes out different, the earlier content is gone unless
      the folder is under version control. Run this in a clone or after a commit.
    - Scripts with redraws give the same numbers only with the same numpy version, because another version may draw
      other random numbers from the same seed. redraw_tolerance.py in this folder measures how far apart standard
      errors from other random numbers lie.
Memory: printed text is written to disk, never held whole; files are hashed in blocks of BLOCK bytes; lines are read
with a length limit of MAX_LINE bytes; a folder with more than MAX_FOLDER_FILES files stops the check.
The test copies are not read: no script in the table reads them, and this file opens no data file at all.
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYSIS = HERE.parent
TRAINING = ANALYSIS.parent / "Data splits" / "training"

BLOCK = 1 << 20            # bytes read at a time when hashing
MAX_LINE = 1_000_000       # longest line read when looking for the first difference
MAX_FOLDER_FILES = 1_000   # files in one analysis folder
TIMEOUT_SECONDS = 600      # longest run of one script
OWN_OUTPUT = "replication_check output.txt"   # this script's own saved output grows while it runs, so it is left out of the folder comparison

ILL, ORE = "illinois_wellness", "oregon_health_insurance"
SEVEN = ("uganda_hiv_retesting", "in_it_to_quit", "cares_philippines", "kenya_malaria_subsidy", "rand_hie_extract", ORE, "nhanes_2017_2018")
EIGHT = SEVEN + (ILL,)
BOTH = (ILL, ORE)

# (folder, script, training copies it reads). Not in the table: four modules that other scripts import and that are not
# run on their own ("03 Effectiveness measures/measures.py", "22 Replication check/adopted_jobs.py",
# "24 Test rule without categories/score_rule.py" and "27 Lines at 5 percent/threshold_rule.py"), this file,
# and the two tools of this folder that take arguments (compare_split_records.py and test_replication_tools.py).
SCRIPTS = (
    ("01 training descriptions", "describe_training.py", SEVEN),
    ("01 training descriptions", "recount_plain_text.py", SEVEN),
    ("02 Oregon column list", "make_oregon_column_list.py", (ORE,)),
    ("03 Effectiveness measures", "list_effectiveness_measures.py", EIGHT),
    ("03 Effectiveness measures", "recount_plain_text.py", EIGHT),
    ("04 Scoring amounts", "score_for_amounts_check.py", ()),
    ("05 Oregon spending cap", "spending_cap_check.py", (ORE,)),
    ("06 First guesses form check", "guess_form_check.py", ()),
    ("06 First guesses form check", "restated_guess_form_check.py", ()),
    ("07 Money bands", "money_bands.py", (ILL,)),
    ("08 Plain first comparison", "plain_comparison.py", BOTH),
    ("08 Plain first comparison", "recount_plain_text.py", BOTH),
    ("09 Oregon household size and weights", "oregon_size_and_weights.py", (ORE,)),
    ("09 Oregon household size and weights", "recount_plain_text.py", (ORE,)),
    ("10 Illinois missing values", "illinois_missing_values.py", (ILL,)),
    ("10 Illinois missing values", "recount_plain_text.py", (ILL,)),
    ("11 Chance check", "chance_check.py", BOTH),
    ("12 Per person or summary", "per_person_or_summary.py", BOTH),
    ("13 Story check", "story_check.py", BOTH),
    ("14 Reward gap and scoring", "reward_gap_and_scoring.py", (ILL,)),
    ("15 Draft test rule", "draft_test_rule.py", BOTH),
    ("16 Three questions on the draft", "three_questions.py", BOTH),
    ("17 Spread cannot be optimised from one difference", "one_difference.py", ()),
    ("18 Illinois revisions from the paper", "illinois_revisions.py", (ILL,)),
    ("19 Adopted versions", "adopted_versions.py", BOTH),
    ("20 How the adjustment and redraws work", "adjustment_and_redraws.py", BOTH),
    ("21 Method audit", "method_audit.py", BOTH),
    ("22 Replication check", "reference_results.py", BOTH),
    ("22 Replication check", "redraw_tolerance.py", BOTH),
    ("22 Replication check", "oregon_regression_version.py", BOTH),
    ("23 Band yardsticks", "band_yardsticks.py", BOTH),
    ("24 Test rule without categories", "test_score_rule.py", ()),
    ("24 Test rule without categories", "test_rule_without_categories.py", BOTH),
    ("25 Check of the description of the method", "test_description_check.py", ()),
    ("25 Check of the description of the method", "description_check.py", BOTH),
    ("26 Which group gives which number", "test_which_group.py", ()),
    ("26 Which group gives which number", "which_group.py", BOTH),
    ("27 Lines at 5 percent", "test_threshold_rule.py", ()),
    ("27 Lines at 5 percent", "thresholds.py", BOTH),
    ("28 Program for the test rule", "test_apply_test_rule.py", ()),
    ("28 Program for the test rule", "apply_test_rule.py", BOTH),   # without arguments: the rehearsal on the training copies
    ("29 Three-name households", "test_three_name_households.py", ()),
    ("29 Three-name households", "three_name_households.py", BOTH),   # also reads two record files of the split: the unit table and one row map (no outcome)
    ("30 Idempotence of the functions", "function_idempotence.py", BOTH),   # also hashes the training copies it reads
    ("31 Checks on the test side", "test_side_checks.py", BOTH),   # without arguments: the rehearsal on the training copies
    ("32 Group summaries of both copies", "test_group_summaries.py", ()),
    ("32 Group summaries of both copies", "group_summaries.py", BOTH),   # without arguments: the training copies; added 2026-11-23 (decision record, entries 198 and 199)
)


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def folder_state(folder: Path) -> dict[str, str]:
    """{file name: SHA-256} of the files directly in a folder, without this script's own saved output."""
    names = sorted(p.name for p in folder.iterdir() if p.is_file() and p.name != OWN_OUTPUT)
    if len(names) > MAX_FOLDER_FILES:
        raise SystemExit(f"STOP: more than {MAX_FOLDER_FILES} files in {folder.name}")
    return {n: sha256_file(folder / n) for n in names}


def changed_files(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """Names of files that are new, gone or have other content. Pure."""
    return sorted(n for n in set(before) | set(after) if before.get(n) != after.get(n))


def first_difference(a: Path, b: Path) -> int:
    """Number of the first line (from 1) in which two files differ; 0 if they are equal."""
    with open(a, "rb") as fa, open(b, "rb") as fb:
        n = 0
        while True:
            n += 1
            la, lb = fa.readline(MAX_LINE), fb.readline(MAX_LINE)
            if la != lb:
                return n
            if not la:
                return 0


def absent(needed: tuple[str, ...], training: Path) -> list[str]:
    """Names of the needed datasets that have no training folder."""
    return [d for d in needed if not (training / d).is_dir()]


def run_one(folder_name: str, script: str, needed: tuple[str, ...], scratch: Path, number: int) -> tuple[str, str]:
    """Run one script and compare. Returns (result, numbers)."""
    folder = ANALYSIS / folder_name
    gone = absent(needed, TRAINING)
    if gone:
        return "NOT RUN", "training copies absent=" + ",".join(gone)
    before = folder_state(folder)
    out_path, err_path = scratch / f"{number}.stdout.txt", scratch / f"{number}.stderr.txt"
    with open(out_path, "wb") as out, open(err_path, "wb") as err:
        try:
            status = subprocess.run([sys.executable, "-I", "-B", script], cwd=folder, stdout=out, stderr=err, timeout=TIMEOUT_SECONDS).returncode
        except subprocess.TimeoutExpired:
            return "FAILED", f"no end after {TIMEOUT_SECONDS} seconds"
    changed = changed_files(before, folder_state(folder))
    if status != 0:
        return "FAILED", f"exit status={status} bytes of error text={err_path.stat().st_size} files changed={len(changed)}"
    saved = folder / (Path(script).stem + " output.txt")
    if saved.exists():
        line = first_difference(saved, out_path)
        printed = f"printed text equal to saved output=yes bytes={out_path.stat().st_size}" if line == 0 else f"printed text equal to saved output=NO first different line={line}"
    else:
        line, printed = 0, "printed text=no saved output to compare with"
    files = f"files in its folder={len(before)} changed by the run={len(changed)}" + (" names=" + "; ".join(changed) if changed else "")
    return ("SAME" if line == 0 and not changed else "DIFFERENT"), printed + " | " + files


def main() -> int:
    import numpy, pandas, scipy   # only to print their versions; this file does no calculation with them
    print(f"software | python={sys.version.split()[0]} numpy={numpy.__version__} pandas={pandas.__version__} scipy={scipy.__version__}")
    present = sorted(p.name for p in TRAINING.iterdir() if p.is_dir()) if TRAINING.is_dir() else []
    print(f"training copies present | datasets={len(present)} | {', '.join(present) if present else 'none'}")
    counts = {"SAME": 0, "DIFFERENT": 0, "NOT RUN": 0, "FAILED": 0}
    with tempfile.TemporaryDirectory() as scratch:
        for number, (folder_name, script, needed) in enumerate(SCRIPTS, start=1):
            result, numbers = run_one(folder_name, script, needed, Path(scratch), number)
            counts[result] += 1
            print(f"{result} | {folder_name}/{script} | {numbers}", flush=True)
    print(f"scripts | listed={len(SCRIPTS)} same={counts['SAME']} different={counts['DIFFERENT']} not run={counts['NOT RUN']} failed={counts['FAILED']}")
    return 1 if counts["DIFFERENT"] or counts["FAILED"] else 0


if __name__ == "__main__":
    sys.exit(main())

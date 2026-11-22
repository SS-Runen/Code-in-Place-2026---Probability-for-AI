"""Read-only access to the analysis pipeline of the method "Comparison of Aggregate Health Metrics" (2026-11-21).

For the calculations of this folder, which support the student's second round of guesses. They are NOT part of the
analysis pipeline: no script of the pipeline calls them, the replication check does not list them, and they change
no file of the pipeline. By the student's order of 2026-11-21 (decision record, entry 152) they import the
pipeline's functions instead of copying or changing them, so that a baseline and the end-to-end analysis are
calculated by the same code.

What happens when this module is imported:
    - sys.dont_write_bytecode is set, so that importing a module of the pipeline writes no __pycache__ folder into
      the pipeline's folders (the scripts are also run with "python -I -B", which does the same);
    - the folders that hold the pipeline's modules are put on the import path.
It reads no data and prints nothing.

The modules of the pipeline that the scripts of this folder import, all unchanged:
    health_data            Data pipeline                                   load_training (training copies only), analysis_rng (seeded random numbers)
    adopted_jobs           Analysis/22 Replication check                   jobs, slope: the twelve comparisons in the adopted versions
    chance_check           Analysis/11 Chance check                        cell, combined, redraw, yes_no
    illinois_revisions     Analysis/18 Illinois revisions from the paper   differences, redraw_both
    band_yardsticks        Analysis/23 Band yardsticks                     one line per person the adopted comparison uses
    score_rule             Analysis/24 Test rule without categories        the curves of the two stories, and the score
    description_check      Analysis/25 Check of the description ...        null_source, null_redraws, chance_at_least: redraws in which there is no effect by construction
    threshold_rule         Analysis/27 Lines at 5 percent                  difference_line, gap_line, z_two_sided: the student's lines at 5 percent
    apply_test_rule        Analysis/28 Program for the test rule           read_guesses: the reader of the form of the second round. Scripts 1 to 6 call nothing that loads a test copy.
                                                                           Script 7 (added 2026-11-22, written before any test set was opened) calls side_results with the pipeline's
                                                                           test loader, which refuses the test copies until the student's opening of both studies is logged.
run_all.py also imports disk_state of the central script (fingerprint, compare_fingerprints, difference_lines), and
hashes_in_force.py imports it for hash_incident_lines (the lines that name the files which differ from a list of hashes).
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
METHOD = HERE.parent / "Comparison of Aggregate Health Metrics"
ANALYSIS = METHOD / "Analysis"
REFERENCE = ANALYSIS / "22 Replication check" / "reference_results.csv"
MODULE_FOLDERS = ("22 Replication check", "23 Band yardsticks", "24 Test rule without categories", "25 Check of the description of the method", "27 Lines at 5 percent", "28 Program for the test rule")

for _name in MODULE_FOLDERS:
    _path = str(ANALYSIS / _name)
    if _path not in sys.path:
        sys.path.insert(0, _path)
if str(METHOD / "Data pipeline") not in sys.path:
    sys.path.append(str(METHOD / "Data pipeline"))


def reference_rows() -> list[dict]:
    """The twelve training results as saved by the pipeline: row, study, outcome, unit, d (difference), s (standard error). Reads reference_results.csv only."""
    with open(REFERENCE, encoding="utf-8", newline="") as fh:
        rows = [{"row": int(line["row"]), "study": line["study"], "outcome": line["outcome"], "unit": line["unit_of_the_difference"],
                 "d": float(line["difference"]), "s": float(line["standard_error"])} for line in csv.DictReader(fh)]
    if [r["row"] for r in rows] != list(range(1, 13)):
        raise ValueError("reference_results.csv must hold the rows 1 to 12, in order")
    return rows


def saved_output(folder: str, name: str) -> list[str]:
    """The lines of a saved output of the pipeline (read only)."""
    return (ANALYSIS / folder / name).read_text(encoding="utf-8").splitlines()


def section(lines: list[str], start: str) -> list[str]:
    """The lines of a saved output between the heading that begins with `start` and the next heading ("=== "). Pure."""
    out, inside = [], False
    for line in lines:
        if line.startswith("=== "):
            if inside:
                break
            inside = line.startswith(start)
            continue
        if inside:
            out.append(line)
    if not out:
        raise ValueError(f"no lines under a heading that begins with {start!r}")
    return out

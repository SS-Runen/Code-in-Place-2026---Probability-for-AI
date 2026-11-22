"""Baselines 1 and 2 calculated on the training copies themselves, with the pipeline's own functions (2026-11-22).

Ordered by the student (decision record, entry 156): "the execution of the baseline calculations/guesses using the
same data as the main research pipeline without modifying the scripts of the research pipeline". Not part of the
analysis pipeline: this script imports the pipeline's functions and changes nothing there.

The other scripts of this folder take the twelve training differences d and their standard errors s from the table
that the pipeline saved (reference_results.csv). This script calculates them again from the training copies, by the
functions the pipeline uses, and then carries out the two baselines of the list of entry 151 on those numbers:
    baseline 1  "no effect": the student's own baseline (entry 150). There is no difference between the two study
                groups; chance alone moves the difference found, like a normal curve around zero.
    baseline 2  "the training difference carried over": the test copy will show about the training difference.

Parts:
    1. The data. Which training copies the twelve comparisons ask for (recorded while adopted_jobs.jobs runs), with
       their SHA-256 now and the SHA-256 recorded when the copies were built.
    2. The twelve differences and standard errors from those copies (adopted_jobs.jobs, difference and redraws with
       the project's own seeds), against reference_results.csv.
    3. Baseline 1 on the training copies: how many standard errors the difference lies from zero, and the chance,
       if there is no effect, of a difference at least this far from zero. Three ways: from the normal curve around
       zero; and counted among NULL_REDRAWS redraws in which there is no effect by construction, because both groups
       are drawn from one source: the control group only (the student's description of entry 128), or both groups
       pooled. The redraws are description_check.null_source and null_redraws with the pipeline's own seed purposes,
       so they are the redraws of folder 25, part 4.
    4. Both baselines as curves for the difference that the test copy will show, and the student's lines at 5 percent
       (entries 134 and 136): threshold_rule.difference_line and gap_line, against thresholds.csv.
       From this part on the curves and lines are calculated from d and s as the pipeline saved them, with six
       decimals, because that is what the pipeline's program for the test copies does (apply_test_rule reads
       reference_results.csv). Part 2 shows that the numbers calculated here equal the saved ones to six decimals.
       The lines calculated from the unrounded numbers are printed beside them: they differ in the sixth decimal.
    5. Guess sheets. For each baseline, and for the weighted guess with start value 0 (the AI's offer of entry 151,
       not adopted), one file in "guess sheets/" in the form of the second round of guesses: row, outcome, unit,
       centre, spread. Each file is read back with the pipeline's own reader, apply_test_rule.read_guesses.
       The student's form, second_round_guesses.csv in the pipeline, is not written to by this script. It reads the
       form's first three columns for the names of the outcomes and, since 2026-11-22 10:45, compares the form's
       numbers with the sheet "baseline 1 no effect" (check T8).
       When this script was written (2026-11-22, at about 07:35) the form was empty and no sheet was the student's
       guess.
       At 10:40 on the same day, before any test set was opened, the student decided that their baseline is their
       second-round guess, and the AI wrote the numbers of the sheet "baseline 1 no effect" into the form at the
       student's instruction (decision record, entries 161 and 162). The other six sheets are not the student's
       guesses.

Reads the training copies of the Illinois and Oregon studies only, through health_data. Their bytes are also hashed.
No test copy is read: of apply_test_rule only read_guesses is called. Prints group summaries only.
Seeded: a rerun gives the same numbers. Memory: redraws in batches of 100 (Illinois) or 50 (Oregon), as in folder 25.
"""
from __future__ import annotations

import csv
import hashlib
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa   # puts the pipeline's folders on the import path; writes nothing
import adopted_jobs as aj
import apply_test_rule as atr
import description_check as dc
import numpy as np
import threshold_rule as th

import guess_formulas as gf
import health_data as hd
import score_rule as sr

FORM = pa.ANALYSIS / "28 Program for the test rule" / "second_round_guesses.csv"
LINES = pa.ANALYSIS / "27 Lines at 5 percent" / "thresholds.csv"
SHEETS = HERE / "guess sheets"
WEIGHTS = (0.25, 0.5, 0.75)
BLOCK = 1 << 20
RESULTS = []


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def recorded_hashes() -> dict[tuple[str, str], str]:
    """{(dataset, file name): SHA-256 recorded at the build} of the training copies, from split_files.csv."""
    with open(hd.SPLITS / "split_files.csv", encoding="utf-8", newline="") as fh:
        return {(r["dataset"], Path(r["path"]).name): r["sha256"] for r in csv.DictReader(fh) if r["role"] == "data copy" and r["split"] == "training"}


def form_names(path: Path) -> list[tuple[int, str, str]]:
    """(row, outcome, unit) of the twelve lines of the form of the second round. Reads the first three columns only."""
    with open(path, encoding="utf-8", newline="") as fh:
        out = [(int(line["row"]), line["outcome"], line["unit"]) for line in csv.DictReader(fh)]
    if [row for row, _, _ in out] != list(range(1, 13)):
        raise ValueError("the form must hold the rows 1 to 12, in order")
    return out


def write_sheet(path: Path, names: list[tuple[int, str, str]], curves: dict[int, tuple[float, float]]) -> None:
    """One guess sheet in the form of the second round: row, outcome, unit, centre, spread (six decimals)."""
    with open(path, "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["row", "outcome", "unit", "centre", "spread"])
        for row, outcome, unit in names:
            out.writerow([row, outcome, unit, f(curves[row][0], 6), f(curves[row][1], 6)])


def main() -> int:
    form_before = sha256_file(FORM)
    asked = []

    def recording_load(dataset: str, name: str):
        asked.append((dataset, name))
        return hd.load_training(dataset, name)

    jobs = aj.jobs(recording_load)
    copies = sorted(set(asked))
    recorded = recorded_hashes()

    print("=== 1 the data: the training copies that the twelve comparisons ask for")
    print("dataset | training copy | SHA-256 now, first 16 characters | equal to the SHA-256 recorded when the copy was built")
    now = {c: sha256_file(hd.SPLITS / "training" / c[0] / c[1]) for c in copies}
    for c in copies:
        print(c[0], "|", c[1], "|", now[c][:16], "|", "yes" if now[c] == recorded.get(c) else "NO")

    print("=== 2 the twelve differences and standard errors, calculated from those copies with the pipeline's functions and seeds")
    print("row | outcome | version | persons: lever group, control group | units redrawn: lever group, control group | difference d, lever group minus control group | standard error s, 2000 redraws | d in standard errors | both equal reference_results.csv to 6 decimals")
    ref = {r["row"]: r for r in pa.reference_rows()}
    d, s = {}, {}
    for job in jobs:
        row = job["row"]
        d[row], s[row] = aj.difference(job), float(aj.redraws(job).std(ddof=1))
        same = f(d[row], 6) == f(ref[row]["d"], 6) and f(s[row], 6) == f(ref[row]["s"], 6)
        print(row, "|", job["label"], "|", job["version"], "|", job["persons"][0], job["persons"][1], "|", job["units"][0], job["units"][1], "|", f(d[row], 6), "|", f(s[row], 6), "|", f(d[row] / s[row], 2), "|", "yes" if same else "NO")

    print(f"=== 3 baseline 1, no effect, on the training copies: the chance of a difference at least as far from zero as the one found; {dc.NULL_REDRAWS} redraws per source")
    print("row | outcome | training difference | in standard errors | chance from the normal curve around zero, percent | redraws with both groups drawn from the control group only: count at least as far from zero, percent | redraws with both groups drawn from both groups pooled: count, percent")
    lines3 = {}
    for job in jobs:
        row = job["row"]
        z = d[row] / s[row]
        parts = []
        for source in dc.SOURCES:
            r = dc.null_redraws(dc.null_source(job, source), f"description check 2026-11-20, {source}, row {row}", dc.NULL_REDRAWS, dc.BATCH if row <= 6 else dc.OREGON_BATCH)
            parts.append(f"{int((np.abs(r) >= abs(d[row])).sum())} {f(100 * dc.share_at_least(r, d[row]), 3)}")
        lines3[row] = [f(d[row], 3), dc.f(z), f(100 * dc.chance_at_least(z), 3)] + parts
        print(row, "|", job["label"], "|", " | ".join(lines3[row]))

    print("=== 4 both baselines as curves for the difference the test copy will show, and the student's lines at 5 percent (from d and s as saved with six decimals, as the pipeline's program for the test copies takes them)")
    print("row | outcome | baseline 1, no effect: centre | spread | a test difference further from zero than this is passed in 5 percent of cases if there is no effect (difference line) | baseline 2, training difference carried over: centre | spread | gap line (score of effect minus score of no effect, reached in 5 percent of cases if there is no effect) | the same two lines from the unrounded d and s: difference line | gap line")
    curves = {"baseline 1 no effect": {}, "baseline 2 training difference carried over": {}}
    lines4, unrounded = {}, {}
    d_saved, s_saved = {row: ref[row]["d"] for row in ref}, {row: ref[row]["s"] for row in ref}
    for job in jobs:
        row = job["row"]
        st = sr.stories(d_saved[row], s_saved[row])
        curves["baseline 1 no effect"][row], curves["baseline 2 training difference carried over"][row] = st["no effect"], st["effect"]
        lines4[row] = (th.difference_line(s_saved[row]), th.gap_line(d_saved[row], s_saved[row]))
        unrounded[row] = (th.difference_line(s[row]), th.gap_line(d[row], s[row]))
        print(row, "|", job["label"], "|", f(st["no effect"][0], 6), "|", f(st["no effect"][1], 6), "|", f(lines4[row][0], 6), "|", f(st["effect"][0], 6), "|", f(st["effect"][1], 6), "|", f(lines4[row][1], 6), "|", f(unrounded[row][0], 7), "|", f(unrounded[row][1], 7))

    print("=== 5 guess sheets in the form of the second round (not the student's guesses), each read back with the pipeline's reader")
    names = form_names(FORM)
    study = {job["row"]: ("Illinois" if job["row"] <= 6 else "Oregon") for job in jobs}
    study_weight = {name: gf.rule_weight_study([d_saved[row] / s_saved[row] for row in d_saved if study[row] == name]) for name in ("Illinois", "Oregon")}
    for w in WEIGHTS:
        curves[f"weighted guess, start value 0, weight {w:g}"] = {row: gf.weighted_guess(0.0, w, d_saved[row], s_saved[row]) for row in d_saved}
    curves["weighted guess, start value 0, weight by the rule for one outcome"] = {row: gf.weighted_guess(0.0, gf.rule_weight_one_outcome(d_saved[row], s_saved[row]), d_saved[row], s_saved[row]) for row in d_saved}
    curves["weighted guess, start value 0, weight by the rule for the whole study"] = {row: gf.weighted_guess(0.0, study_weight[study[row]], d_saved[row], s_saved[row]) for row in d_saved}
    SHEETS.mkdir(exist_ok=True)
    print("sheet | lines | read back by apply_test_rule.read_guesses with the same centre and spread in every line | example, row 12: centre, spread")
    read_ok = 0
    for name, sheet in curves.items():
        path = SHEETS / (name + ".csv")
        write_sheet(path, names, sheet)
        back = atr.read_guesses(path)
        ok = back is not None and sorted(back) == list(range(1, 13)) and all(f(back[row][0], 6) == f(sheet[row][0], 6) and f(back[row][1], 6) == f(sheet[row][1], 6) for row in sheet)
        read_ok += ok
        print(name + ".csv", "|", len(sheet), "|", "yes" if ok else "NO", "|", f(sheet[12][0]), f(sheet[12][1]))

    print("=== 6 checks")
    same_data = sum(now[c] == recorded.get(c) for c in copies)
    report(same_data == len(copies) and len(copies) > 0, "T1", "every training copy that the comparisons read has the SHA-256 recorded when the copies were built: the data are those of the pipeline, unchanged", f"training copies={same_data} of {len(copies)}")
    equal = sum(f(d[row], 6) == f(ref[row]["d"], 6) and f(s[row], 6) == f(ref[row]["s"], 6) for row in d)
    report(equal == 12, "T2", "difference and standard error calculated here equal the pipeline's saved reference results to 6 decimals", f"outcomes={equal} of 12")
    saved3 = {}
    for text in pa.section(pa.saved_output("25 Check of the description of the method", "description_check output.txt"), "=== 4 "):
        parts = [p.strip() for p in text.split("|")]
        if parts[0].isdigit():
            saved3[int(parts[0])] = parts[2:]
    equal = sum(saved3.get(row) == lines3[row] for row in lines3)
    report(equal == 12 and len(saved3) == 12, "T3", "the chances of part 3 (normal curve, and the two counts among redraws) equal the pipeline's saved output of folder 25, part 4, character for character", f"outcomes={equal} of 12")
    with open(LINES, encoding="utf-8", newline="") as fh:
        stored = {int(line["row"]): line for line in csv.DictReader(fh)}
    equal = sum(f(lines4[row][0], 6) == stored[row]["line_test_difference"] and f(lines4[row][1], 6) == stored[row]["gap_line"] for row in lines4)
    report(equal == 12, "T4", "the two lines at 5 percent, calculated from d and s as saved with six decimals, equal thresholds.csv, the lines as the student set them, to 6 decimals", f"outcomes={equal} of 12")
    worst = max(max(abs(unrounded[row][0] - lines4[row][0]) / s_saved[row], abs(unrounded[row][1] - lines4[row][1])) for row in lines4)
    report(worst < 1e-5, "T4b", "the same lines calculated from the unrounded d and s differ from them by less than 0.00001 (difference line: of a standard error; gap line: of a score unit); the rounding of the saved table to six decimals is the whole difference", f"outcomes=12 largest difference={worst:.1e}")
    report(read_ok == len(curves), "T5", "every guess sheet is accepted by the pipeline's reader of the form and gives back the numbers written", f"sheets={read_ok} of {len(curves)}")
    report(sha256_file(FORM) == form_before, "T6", "the student's own form, second_round_guesses.csv, has the same SHA-256 after this run as before it: this script wrote nothing into it", f"sha256 {form_before}")
    in_form = atr.read_guesses(FORM)
    one = curves["baseline 1 no effect"]
    same_lines = 0 if in_form is None else sum(f(in_form[row][0], 6) == f(one[row][0], 6) and f(in_form[row][1], 6) == f(one[row][1], 6) for row in one)
    report(same_lines == 12, "T8", "the student's form, filled in on 2026-11-22 at the student's instruction (the student's baseline is the second-round guess), holds in every line the centre and the spread of the sheet baseline 1 no effect", f"lines equal={same_lines} of 12" + (" | the form holds no number" if in_form is None else ""))
    after = {c: sha256_file(hd.SPLITS / "training" / c[0] / c[1]) for c in copies}
    report(after == now, "T7", "the training copies have the same SHA-256 after all calculations as before", f"training copies={sum(after[c] == now[c] for c in copies)} of {len(copies)}")

    L = ["# Baselines 1 and 2, calculated on the training copies", "",
         "Made by `baselines_on_training_copies.py` on the training copies of the Illinois and Oregon studies, with functions imported from the analysis pipeline. No test copy was read. Nothing here is a result of the project. Six of the seven guess sheets are not the student's guesses; the sheet `baseline 1 no effect` holds the numbers that were written into the student's form on 2026-11-22, at the student's instruction (decision record, entries 161 and 162).", "",
         "## 1. Baseline 1, no effect: how far from zero is each training difference?", "",
         "\"Chance\" is the chance, if there is no effect, of a difference at least this far from zero. It is given three ways: from the normal curve around zero, and counted among 20,000 redraws in which both groups are drawn from the control group only, or from both groups pooled.", "",
         "| # | Outcome | Training difference d | Standard error s | d in standard errors | Chance, normal curve | Counted, control group only | Counted, both groups pooled |", "|---|---|---|---|---|---|---|---|"]
    for job in jobs:
        row = job["row"]
        a, b = lines3[row][3].split(), lines3[row][4].split()
        L.append(f"| {row} | {job['label']} | {d[row]:+.3f} | {s[row]:.3f} | {d[row] / s[row]:+.2f} | {lines3[row][2]}% | {int(a[0]):,} of {dc.NULL_REDRAWS:,} ({a[1]}%) | {int(b[0]):,} of {dc.NULL_REDRAWS:,} ({b[1]}%) |")
    L += ["", "## 2. Both baselines as curves for the test difference", "",
          "The difference line is the student's line at 5% for the test difference (entry 134): if there is no effect, a test difference lies further from zero than this in 5% of cases.", "",
          "| # | Outcome | Baseline 1: centre, spread | Difference line | Baseline 2: centre, spread | Gap line |", "|---|---|---|---|---|---|"]
    for job in jobs:
        row = job["row"]
        b1, b2 = curves["baseline 1 no effect"][row], curves["baseline 2 training difference carried over"][row]
        L.append(f"| {row} | {job['label']} | 0, {b1[1]:.3f} | {lines4[row][0]:.3f} | {b2[0]:+.3f}, {b2[1]:.3f} | {lines4[row][1]:.4f} |")
    L += ["", "## 3. Guess sheets", "",
          "Files in `guess sheets/`, each in the form of the second round of guesses (row, outcome, unit, centre, spread) and each accepted by the pipeline's reader of that form. They show what each baseline or weight would write into the form. This script does not write into the student's form in the pipeline. Since 2026-11-22 that form holds the numbers of `baseline 1 no effect.csv`: the student decided that their baseline is their second-round guess.", ""]
    L += [f"- `{name}.csv`" for name in curves]
    (HERE / "Baselines on the training copies.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())

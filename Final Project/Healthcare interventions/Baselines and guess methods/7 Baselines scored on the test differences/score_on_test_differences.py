"""Every baseline and guess sheet that was recorded before the test, scored on the differences of the test copies (2026-11-22).

Ordered by the student (decision record, entry 159: "Record the baseline results", then "check the research methods
and pipeline using the held-out test data"). This script was written and its hash recorded BEFORE a test set was
opened ("Recorded before the test.sha256" one folder up): which curves are scored, and how, was fixed without knowing
a number of the test side.

    python -I -B score_on_test_differences.py                it stops, without reading a test copy, while a test set of
                                                             the two studies is locked (exit status 2)
    python -I -B score_on_test_differences.py --rehearsal    the same steps on training data only, to show before the
                                                             opening that the script runs: D is then the difference of
                                                             the inner test part that the pipeline's own rehearsal
                                                             uses. ITS NUMBERS ARE NOT RESULTS, and it writes no table.

The student's form of the second round, second_round_guesses.csv in the pipeline, is not written here, and nothing is
chosen here: every curve that was on record is scored in the same way. When this script was first written (08:12) the
form was empty and no curve was the student's guess. At 10:40, still before any test set was opened, the student
decided that their baseline is their second-round guess; the form then received the numbers of the sheet
"baseline 1 no effect" (decision record, entries 161 and 162). The pipeline's own program scores the form; this
script scores that sheet among the seven. The other six sheets and the curves from other trials are not the
student's guesses.

What is scored. A curve is a normal curve for the test difference of one outcome: a centre and a spread.
    - the seven guess sheets of "6 Baselines on the training copies/guess sheets" (baseline 1, baseline 2, the
      weighted guess with start value 0 for three weights and for two rules of thumb); twelve curves each;
    - every line of "3 Earlier trials/start_values.csv" that holds a centre and a spread: the start values from other
      trials taken alone (baseline 3) and the weighted guesses built on them. They exist for the outcomes 1, 2, 3, 5,
      6, 11 and 12 only.
The first guess (baseline 4) is three chances per outcome and not a curve; by the student's decision of entry 128 it
is compared with the results in words and is not scored.

How. D = the difference found on the test copies, lever group minus control group, taken from the pipeline's own
function (apply_test_rule.side_results with the test loader and the seed text of the pipeline's test run, so the
same twelve numbers as the pipeline's saved output; check S2). For each curve and its outcome:
    D from the centre, in spreads      (D - centre) / spread; inside the middle 95 percent if within 1.959964
    score                              log10 of the height of the curve at D (score_rule.log10_height); higher is better
    score minus score of "no effect"   and minus score of "effect": the gap of the curve against each story of the
                                       accepted rule (score_rule.guess_score_gap), as the pipeline's program would
                                       print it for a guess written into the student's form
Each outcome by itself. Nothing is added up over outcomes (the student's decision of entry 128).

Checks, printed at the end:
    S1  the files scored have the SHA-256 that was recorded before the opening;
    S2  the twelve test differences used here are those of the pipeline's saved output of the test side;
    S3  the sheet "baseline 1" is the story "no effect" and the sheet "baseline 2" is the story "effect": their gaps
        against that story are zero, up to the six decimals of the sheets; and the gap of "baseline 2" against
        "no effect" is the gap that the pipeline's saved output prints;
    S4  the scores equal a second calculation with the library's normal curve (scipy.stats.norm.logpdf);
    S5  the student's form was not written to by this script: it has the same SHA-256 after the run as before.

Imports the pipeline's functions and changes no file of the pipeline (decision record, entry 152). Reads the test
copies of the two studies through the pipeline's loader, which refuses them until both openings are logged. Prints
and writes group numbers only. Seeded like the pipeline's test run. Memory: twelve comparisons of at most some ten
thousand numbers each; 2,000 redrawn differences for one outcome at a time (inside the pipeline's function).
Writes "scores_on_the_test_differences.csv" beside this file (replacing the earlier one).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa

import apply_test_rule as atr
import health_data as hd
import score_rule as sr
import threshold_rule as th
from scipy.stats import norm

SHEETS = HERE.parent / "6 Baselines on the training copies" / "guess sheets"
START_VALUES = HERE.parent / "3 Earlier trials" / "start_values.csv"
RECORDED = HERE.parent / "Recorded before the test.sha256"
PIPELINE_OUTPUT = pa.ANALYSIS / "28 Program for the test rule" / "apply_test_rule test side output.txt"
PIPELINE_REHEARSAL_OUTPUT = pa.ANALYSIS / "28 Program for the test rule" / "apply_test_rule output.txt"
FIRST_TABLE, SECOND_TABLE = "row | outcome | unit | units of this side", "row | outcome | score of no effect"   # the first words of the headings of the two tables of the pipeline's report
OUT = HERE / "scores_on_the_test_differences.csv"
RESULTS = []


def check(ok: bool, name: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {name} | {claim} | {numbers}")


def sha256(path: Path) -> str:
    """SHA-256 of a small file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def recorded_hashes(path: Path) -> dict[str, str]:
    """{path relative to the folder of the calculations: SHA-256} from the list written before the opening. Lines that begin with # are comments."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            digest, rel = line.split("  ", 1)
            out[rel] = digest
    return out


def scored(D: float, centre: float, spread: float, d: float, s: float) -> dict:
    """Every number reported for one curve and one outcome. Pure."""
    z = (D - centre) / spread
    return {"in spreads": z, "inside": abs(z) <= th.z_two_sided(), "score": sr.log10_height(D, centre, spread),
            "minus no effect": sr.guess_score_gap(D, centre, spread, d, s, "no effect"), "minus effect": sr.guess_score_gap(D, centre, spread, d, s, "effect")}


def pipeline_differences(path: Path) -> tuple[dict[int, str], dict[int, str]]:
    """({row: the test difference as the pipeline's saved output prints it}, {row: the gap as it prints it}). Reads the saved text only."""
    D, gaps, table = {}, {}, 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("row | outcome |") or line.startswith("==="):
            table = 1 if line.startswith(FIRST_TABLE) else 2 if line.startswith(SECOND_TABLE) else 0
            continue
        parts = line.split(" | ")
        if parts[0].isdigit() and table == 1:
            D[int(parts[0])] = parts[6]
        if parts[0].isdigit() and table == 2:
            gaps[int(parts[0])] = parts[4]
    return D, gaps


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Score the recorded baselines and guess sheets on the differences of the test copies.")
    ap.add_argument("--rehearsal", action="store_true", help="the same steps with the difference of the inner test part of the training copies; reads no test copy; NOT RESULTS")
    rehearsal = ap.parse_args(argv).rehearsal
    form_before = sha256(atr.GUESSES)
    ref = {r["row"]: r for r in pa.reference_rows()}
    if rehearsal:
        print("=== rehearsal on the training copies only. NOT RESULTS OF THE PROJECT: D is the difference of the inner test part of the pipeline's rehearsal; the curves and the stories are those built from the whole training copies")
        side = atr.side_results(atr.part_loader(atr.inner_masks(atr.INNER_PURPOSE), True), "rehearsal, inner test part")
        pipeline_output, name_of_side = PIPELINE_REHEARSAL_OUTPUT, "the inner test part"
    else:
        opened = set(hd.opening_log().dataset)
        closed = atr.locked(atr.DATASETS, opened)
        for name in atr.DATASETS:
            print("state |", name, "|", "locked" if name in closed else "opened")
        if closed:
            print("not run | no test copy was read | the baselines are scored only after the student has opened the test sets of both studies")
            return 2
        side = atr.side_results(hd.load_test, "test copies")
        pipeline_output, name_of_side = PIPELINE_OUTPUT, "the test copies"
    D = {row: side[row]["difference"] for row in side}

    print(f"=== 1 the differences of {name_of_side} that these scores use (from the pipeline's function; the pipeline's saved output is the result of record)")
    print("row | outcome | unit | training difference d | training standard error s | difference of this side D")
    for row in sorted(D):
        print(row, "|", ref[row]["outcome"], "|", ref[row]["unit"], "|", f(ref[row]["d"]), "|", f(ref[row]["s"]), "|", f(D[row]))

    lines = [["kind", "sheet_or_source", "where_in_the_source", "variant", "tau_in_standard_errors_of_the_start_value", "curve", "row", "outcome", "unit", "centre", "spread", "test_difference", "test_difference_from_the_centre_in_spreads",
              "inside_the_middle_95_percent", "score_log10_height", "score_minus_score_of_no_effect", "score_minus_score_of_effect"]]

    print("=== 2 the seven guess sheets recorded before the opening, each outcome by itself (the sheet baseline 1 holds the numbers of the student's form; the other six are not the student's guesses)")
    sheets = sorted(SHEETS.glob("*.csv"))
    by_sheet = {}
    for sheet in sheets:
        curves = atr.read_guesses(sheet)
        by_sheet[sheet.name] = {}
        print("sheet |", sheet.stem)
        print("row | outcome | centre | spread | test difference D | D from the centre, in spreads | inside the middle 95 percent | score (log10 height at D) | score minus score of no effect | score minus score of effect")
        for row in sorted(curves):
            centre, spread = curves[row]
            o = scored(D[row], centre, spread, ref[row]["d"], ref[row]["s"])
            by_sheet[sheet.name][row] = (centre, spread, o)
            print(row, "|", ref[row]["outcome"], "|", f(centre), "|", f(spread), "|", f(D[row]), "|", f(o["in spreads"], 2), "|", "yes" if o["inside"] else "no", "|", f(o["score"], 4), "|", f(o["minus no effect"], 4), "|", f(o["minus effect"], 4))
            lines.append(["guess sheet", sheet.stem, "", "", "", "", row, ref[row]["outcome"], ref[row]["unit"], f(centre, 6), f(spread, 6), f(D[row], 6), f(o["in spreads"], 4), "yes" if o["inside"] else "no", f(o["score"], 6), f(o["minus no effect"], 6), f(o["minus effect"], 6)])

    print("=== 3 the curves from other trials recorded before the opening (start values alone = baseline 3, and the weighted guesses built on them), each outcome by itself")
    print("row | outcome | source | where in the source | variant | tau, in standard errors of the start value | curve | centre | spread | test difference D | D from the centre, in spreads | inside the middle 95 percent | score (log10 height at D) | score minus score of no effect | score minus score of effect")
    from_trials = []
    with open(START_VALUES, encoding="utf-8", newline="") as fh:
        for line in csv.DictReader(fh):
            row = int(line["row"])
            try:
                centre, spread = float(line["centre"]), float(line["spread"])
            except ValueError:
                continue   # a start value without a published range has no spread, so it is no curve
            if not (math.isfinite(centre) and math.isfinite(spread) and spread > 0):
                continue
            o = scored(D[row], centre, spread, ref[row]["d"], ref[row]["s"])
            from_trials.append((row, centre, spread, o))
            print(row, "|", ref[row]["outcome"], "|", line["source"], "|", line["where_in_the_source"], "|", line["variant"], "|", line["tau_in_those_standard_errors"], "|", line["curve"], "|", f(centre), "|", f(spread), "|", f(D[row]), "|", f(o["in spreads"], 2), "|",
                  "yes" if o["inside"] else "no", "|", f(o["score"], 4), "|", f(o["minus no effect"], 4), "|", f(o["minus effect"], 4))
            lines.append(["curve from another trial", line["source"], line["where_in_the_source"], line["variant"], line["tau_in_those_standard_errors"], line["curve"], row, ref[row]["outcome"], ref[row]["unit"], f(centre, 6), f(spread, 6), f(D[row], 6),
                          f(o["in spreads"], 4), "yes" if o["inside"] else "no", f(o["score"], 6), f(o["minus no effect"], 6), f(o["minus effect"], 6)])
    print("curves from other trials scored |", len(from_trials), "| outcomes they exist for |", sorted({row for row, _, _, _ in from_trials}))

    with tempfile.TemporaryDirectory() as scratch:   # the rehearsal writes its table to a temporary folder and leaves nothing behind
        with open(Path(scratch) / OUT.name if rehearsal else OUT, "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerows(lines)
    print("table |", "written to a temporary folder and deleted (rehearsal)" if rehearsal else OUT.name, "| lines |", len(lines))

    print("=== 4 checks")
    recorded = recorded_hashes(RECORDED) if RECORDED.is_file() else {}
    inputs = sheets + [START_VALUES, Path(__file__).resolve()]
    equal = [recorded.get(p.relative_to(HERE.parent).as_posix()) == sha256(p) for p in inputs]
    check(len(sheets) == 7 and all(equal), "S1", "the seven guess sheets, the table of start values and this script have the SHA-256 recorded before the opening",
          f"files={len(inputs)} with the recorded SHA-256={sum(equal)} | list: {RECORDED.name} " + (f"sha256 {sha256(RECORDED)}" if RECORDED.is_file() else "does not exist"))

    printed, printed_gaps = pipeline_differences(pipeline_output) if pipeline_output.is_file() else ({}, {})
    same = [printed.get(row) == f(D[row]) for row in sorted(D)]
    check(len(printed) == 12 and all(same), "S2", f"the twelve differences used here equal those printed in the pipeline's saved output for {name_of_side}, to its three decimals", f"rows equal={sum(same)} of {len(D)} | {pipeline_output.name}" + ("" if printed else " | that saved output does not exist"))

    one, two = by_sheet["baseline 1 no effect.csv"], by_sheet["baseline 2 training difference carried over.csv"]
    worst_one, worst_two = max(abs(one[row][2]["minus no effect"]) for row in one), max(abs(two[row][2]["minus effect"]) for row in two)
    gap_same = [printed_gaps.get(row) == f(two[row][2]["minus no effect"], 4) for row in sorted(two)]
    if rehearsal:   # the pipeline's rehearsal builds its stories from four fifths of the training copy, so its gaps are other numbers; only their count is compared
        check(worst_one < 1e-5 and worst_two < 1e-5 and len(printed_gaps) == 12, "S3",
              "the sheet baseline 1 scores as the story no effect and the sheet baseline 2 as the story effect, up to the six decimals of the sheets; twelve gaps are read from the pipeline's saved output (their values are not compared in the rehearsal)",
              f"largest distance: baseline 1 from no effect={worst_one:.1e} baseline 2 from effect={worst_two:.1e} | gaps read from the pipeline's saved output={len(printed_gaps)}")
    else:
        check(worst_one < 1e-5 and worst_two < 1e-5 and len(printed_gaps) == 12 and all(gap_same), "S3",
              "the sheet baseline 1 scores as the story no effect and the sheet baseline 2 as the story effect, up to the six decimals of the sheets; the gap of baseline 2 against no effect equals the gap in the pipeline's saved output, to its four decimals",
              f"largest distance: baseline 1 from no effect={worst_one:.1e} baseline 2 from effect={worst_two:.1e} | gaps equal to the pipeline's={sum(gap_same)} of {len(two)}")

    second = [abs(o["score"] - float(norm.logpdf(D[row], centre, spread)) / math.log(10.0)) for name in by_sheet for row, (centre, spread, o) in by_sheet[name].items()] + [abs(o["score"] - float(norm.logpdf(D[row], centre, spread)) / math.log(10.0)) for row, centre, spread, o in from_trials]
    check(max(second) < 1e-9, "S4", "every score equals a second calculation with the library's normal curve", f"curves={len(second)} largest distance={max(second):.1e}")

    check(sha256(atr.GUESSES) == form_before, "S5", "the student's form of the second round has the same SHA-256 after this run as before it: this script wrote nothing into it", f"sha256 {form_before} | holds numbers={'no' if atr.read_guesses(atr.GUESSES) is None else 'yes'}")
    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())

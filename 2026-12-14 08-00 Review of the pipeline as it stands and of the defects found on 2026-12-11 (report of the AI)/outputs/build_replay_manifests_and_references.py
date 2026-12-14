"""Writes the manifests for the replay of the saved outputs of 2026-12-11, cuts the reference of each block out of the saved files, and writes the notes table with one row per saved output.

Written by a helper agent (`data-analyst`, Claude Fable 5.2) on 2026-12-14 from brief 5 of the review folder this file stands in. The manifests are read by `tools/replay_against_references.py` of the same review folder.

Use
  python -I -B build_replay_manifests_and_references.py --saved-folder OLDF --cut-references-dir DIR --manifest M.tsv --notes NOTES.tsv --error-output-manifest E.tsv --other-seeds-manifest C.tsv [--overwrite]

  --saved-folder          the folder of 2026-12-11 as git commit aa7bfba holds it (its `replays/` holds the 29 saved outputs). It is only read.
  --cut-references-dir    folder for the cut references `<label>.reference.txt` (created when missing).
  --manifest              part A (and, with another value of the placeholder {pipeline} and `--only`, part B): one row per command.
  --notes                 one row per saved output of `replays/`: `saved_output`, `labels`, `how_the_command_was_found`, `reference_line_range`, `no_command_found`.
  --error-output-manifest rows that print the error output (`<label>.stderr.txt`) of a finished replay with `cat`, so that the runner compares it byte for byte with the saved error output. Run after the replay, with {replays_new} = the replay's output folder.
  --other-seeds-manifest  part C (everything in it is SIMULATED): the simulated commands with the archived arguments at the seeds 20261214 and 777. The reference of each row is the archived output of the same command at the archived seed, so `identical` = `no` is expected there; the comparison only documents the first line that differs.
  Existing output files are kept and the program stops with exit code 3, unless --overwrite is given.

Placeholders that the manifests use (given to the runner with --define):
  {py314} {py310}  the two Python programs
  {oldf}           the saved folder of 2026-12-11 (absolute path)
  {checks}         the folder of the five check programs of the plan
  {plan}           the plan (one file)
  {pipeline}       the folder of the pipeline's programs that a command imports (the copy at commit 5572673 for part A, the copy at the current commit for part B)
  {data}           the folder `Pipeline data`
  {cut}            the folder of the cut references
  {replays_new}    (error-output manifest only) the output folder of the replay whose error outputs are compared

Working directory: the command `worlds-of-part-c` prints the path of the check program as it was typed, and the saved output holds it as a path relative to the repository root. That command therefore gets the same relative path, and every command must be started (runner: --working-dir) in a folder in which the name `2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)` resolves to the saved folder (a symbolic link).

How a reference is cut: several saved outputs are the outputs of more than one command, written one after the other by a shell loop: a heading line (`### ...` or `## ...`), the command's output, a line `exit N` written by the shell. The reference of one command is the lines after the heading up to the line before `exit N`. Three saved outputs of a single command end with such a line `exit 0` too; their reference is the file without that last line. The program checks this layout and stops when a saved file does not have it.

Bounds on memory: each saved output is read whole; the program refuses a saved output above 5,000,000 bytes.

The functions that compute are pure (they take values and return values). Reading and writing files and printing happen in `main` and in the functions under the heading "input and output".
"""

import argparse
import json
import os
import re
import sys

MAX_SAVED_BYTES = 5_000_000
FOLDER_NAME_OF_2026_12_11 = "2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)"
PY = ["{py314}", "-I", "-B"]
PY310 = ["{py310}", "-I", "-B"]
TOOLS = "{oldf}/tools/"
SIDE = PY + [TOOLS + "side_calculations_of_the_report.py"]
CAVEATS = PY + [TOOLS + "simulated_caveats_of_the_plan.py"]
COVERAGE = PY + [TOOLS + "coverage_at_other_designs.py", "--check-program", "{checks}/plan_check_4_reconciled_checks.py"]
CHECK_2A = "{checks}/plan_check_2a_precision_of_the_noise_floor.py"
STREAM = "{oldf}/replays/plan_check_2a with the one-character correction applied in a stream, output of 2026-12-11.txt"
SAVED_2A_OF_THE_SESSION = "{checks}/plan_check_2a_precision_of_the_noise_floor, output as printed in the session.txt"
SAVED_2B_OF_THE_SESSION = "{checks}/plan_check_2b_placebo_and_verdict_rules, output as printed in the session.txt"
CLAIM_TABLES = ["{oldf}/helper output, not yet checked/claims lines %s.tsv" % part for part in ("1 to 168", "169 to 382", "383 to 615", "616 to 822")]
CLAIM_TABLE_ARGUMENTS = [item for path in CLAIM_TABLES for item in ("--table", path)]
SPLIT_ARGUMENTS = ["--pipeline-dir", "{pipeline}", "--catalog", "{data}/processed/entity_catalog_unsplit.tsv", "--parameters", "{pipeline}/gate1_parameters_v1.json", "--entity-master", "{data}/processed/locks/entity_master_v1.tsv", "--calendar-master", "{data}/processed/locks/calendar_master_v1.tsv", "--manifest", "{data}/processed/locks/split_manifest_v1.json", "--nested-order", "{data}/processed/stage3_nested_draw_order_train.tsv", "--batch", "{data}/processed/stage3_batch1_train_sample.tsv"]
PERIOD_WINDOWS = ["test window of cutoff 2018-12=2019-01..2026-11", "test window of cutoff 2022-12=2023-01..2026-11", "closed months=2019-01..2022-12", "training months 2000-01 to 2018-12=2000-01..2018-12", "training months 2004-01 to 2018-12=2004-01..2018-12", "training months 2009-01 to 2018-12=2009-01..2018-12", "training months 2000-01 to 2022-12=2000-01..2022-12", "training months 2004-01 to 2022-12=2004-01..2022-12"]
DESIGN_AS_DRAWN = "batch_1_as_drawn_26_strata=0.0141x4,0.02,0.049x21"
NOISE_SERIES = ["noise-series", "--k-values", "1,5,10,20", "--months", "192", "--train", "100", "--held", "100", "--rho", "0.95", "--noise-sd", "2.0"]
NEW_MONTHS = ["new-months", "--effects", "0.0,0.1,0.3", "--replications", "2000", "--months", "96", "--companies", "60", "--rho", "0.9", "--shared-effect", "0.8", "--noise-sd", "1.5"]
WORLDS_CHECK_PROGRAM_AS_TYPED = FOLDER_NAME_OF_2026_12_11 + "/mended plan_check_2a/plan_check_2a_mended.py"
OTHER_SEEDS = (20261214, 777)

APPENDIX = "appendix of report 3 (from line 323)"
FIRST_LINE = "first line of the saved output"


def paired(first, first_lines, second_lines, share_positions=None, trials_first=None, trials_second=None):
    """The command `paired-numbers` of one block of the pair-by-pair output. Pure function."""
    argv = SIDE + ["paired-numbers", "--first", first, "--first-lines", first_lines, "--second", STREAM, "--second-lines", second_lines]
    if share_positions is not None:
        argv += ["--share-positions", share_positions, "--trials-first", str(trials_first), "--trials-second", str(trials_second)]
    return argv


# One entry per saved output of `replays/`, in the order of the file names. `layout`:
#   whole             one command; the reference is the saved file itself
#   whole_minus_exit  one command; the reference is the saved file without its last line `exit N`
#   blocks            several commands; `rows` in the order of the blocks
#   error_output      the saved error output of the command of `label_of_the_command`
#   none              no command found
# A row: label, argv (with placeholders; the text WORLDS_REFERENCES is replaced by the references read from the saved output), timeout in seconds, imports_pipeline.
SAVED_OUTPUTS = [
    {"file": "blind derivations set 1 against the saved output of check program 4 and the plan, output of 2026-12-11.tsv", "layout": "whole",
     "how": APPENDIX + ", last item (`values_against_printed_numbers.py --values <blind table> --text check4=<saved output of check program 4> --text plan=<the plan>`); the two names `check4` and `plan` stand in the column names of the saved output; the saved output of check program 4 was taken to be the file `plan_check_4_reconciled_checks, output of the saved program.txt` beside the check programs",
     "rows": [("blind_set_1", PY + [TOOLS + "values_against_printed_numbers.py", "--values", "{oldf}/helper output, not yet checked/blind derivations set 1.tsv", "--text", "check4={checks}/plan_check_4_reconciled_checks, output of the saved program.txt", "--text", "plan={plan}"], 600, False)]},
    {"file": "blind derivations set 2 against the saved output of check program 4 and the plan, output of 2026-12-11.tsv", "layout": "whole",
     "how": "as for set 1, with the table `blind derivations set 2.tsv`",
     "rows": [("blind_set_2", PY + [TOOLS + "values_against_printed_numbers.py", "--values", "{oldf}/helper output, not yet checked/blind derivations set 2.tsv", "--text", "check4={checks}/plan_check_4_reconciled_checks, output of the saved program.txt", "--text", "plan={plan}"], 600, False)]},
    {"file": "claims of the plan per section, output of 2026-12-11.txt", "layout": "whole_minus_exit",
     "how": APPENDIX + " (`claims-inventory --table <the four claim tables> --document <the plan>`); the four tables are the files `claims lines ... .tsv` of `helper output, not yet checked/`, given in the order of their line ranges",
     "rows": [("claims_per_section", SIDE + ["claims-inventory"] + CLAIM_TABLE_ARGUMENTS + ["--document", "{plan}"], 600, False)]},
    {"file": "closed-form brackets for part A of plan_check_2a, output of 2026-12-11.txt", "layout": "whole",
     "how": APPENDIX + " (`floor-precision-brackets --part-a-output <saved output of the mended copy> --lines 2-4 --simulated-floors 20000`); the " + FIRST_LINE + " names the file, the lines and the number of simulated floors",
     "rows": [("floor_precision_brackets", SIDE + ["floor-precision-brackets", "--part-a-output", "{oldf}/replays/plan_check_2a mended copy, output of 2026-12-11.txt", "--lines", "2-4", "--simulated-floors", "20000"], 600, False)]},
    {"file": "corrected run of plan_check_2a against the saved outputs of 2a and 2b, pair by pair (SIMULATED), output of 2026-12-11.txt", "layout": "blocks", "heading_prefix": "## ",
     "how": APPENDIX + " (`paired-numbers`, one command given in full); the first line of each block states both files, both line ranges, the share positions and the trials; lines 1 and 2 of the saved file (a sentence and an empty line), the `## ` headings, the lines `exit 0` and the empty lines between blocks were written by the shell and belong to no command",
     "rows": [
         ("paired_numbers_part_A", paired(SAVED_2A_OF_THE_SESSION, "3-5", "2-4"), 600, False),
         ("paired_numbers_part_B_30_and_170_companies", paired(SAVED_2B_OF_THE_SESSION, "5-10", "8-13", "2,3,4", 20000, 20000), 600, False),
         ("paired_numbers_part_B_620_companies", paired(SAVED_2B_OF_THE_SESSION, "11-13", "14-16", "2,3,4", 6000, 20000), 600, False),
         ("paired_numbers_part_C", paired(SAVED_2B_OF_THE_SESSION, "16-21", "19-24"), 600, False),
         ("paired_numbers_part_D", paired(SAVED_2B_OF_THE_SESSION, "25-27", "27-29", "3", 300, 300), 600, False)]},
    {"file": "coverage at other designs (SIMULATED), output of 2026-12-11.txt", "layout": "whole_minus_exit",
     "how": "the tool's usage text and the " + FIRST_LINE + " (10,000 draws, seed 20261210, multiplier 5.0; seven values of tau = the tool's default). The standard errors of two of the three designs stand in no document: `batch_1_as_drawn_26_strata` is the design of the appendix; for `plan_design_12_strata` and `four_taiwan_strata_of_60` candidates were run on 2026-12-14 (the design of check program 4, `[0.02 * sqrt(30/220)] + [0.02] * 11`, typed with 2, 3, 4 and 5 significant digits, and 12 times 0.02; four strata of 0.0141, 0.014 and 0.01414): of the 7 candidate commands only `0.0074,0.02x11` with `0.0141x4` printed the saved output byte for byte. That command is replayed; that it is the command of 2026-12-11 is an inference",
     "rows": [("coverage_at_three_designs_10000_draws", COVERAGE + ["--design", "plan_design_12_strata=0.0074,0.02x11", "--design", "four_taiwan_strata_of_60=0.0141x4", "--design", DESIGN_AS_DRAWN, "--draws", "10000", "--seed", "20261210"], 1800, False)]},
    {"file": "coverage at the design as drawn, 40000 draws (SIMULATED), output of 2026-12-11.txt", "layout": "whole_minus_exit",
     "how": APPENDIX + ", item 5.6 (the full command)",
     "rows": [("coverage_at_the_design_as_drawn_40000_draws", COVERAGE + ["--design", DESIGN_AS_DRAWN, "--taus", "0.010,0.030,0.060,0.200", "--draws", "40000", "--seed", "20261210"], 1800, False)]},
    {"file": "part C of plan_check_2a over 1000 simulated worlds (SIMULATED), error output of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "worlds_of_part_c_1000_worlds"},
    {"file": "part C of plan_check_2a over 1000 simulated worlds (SIMULATED), output of 2026-12-11.txt", "layout": "whole",
     "how": APPENDIX + ", item 5.18; the " + FIRST_LINE + " states the worlds, the placebo series, the seed, the path of the check program as typed (relative to the repository root) and the 18 references in their order, which this program reads from that line",
     "rows": [("worlds_of_part_c_1000_worlds", CAVEATS + ["worlds-of-part-c", "--check-program", WORLDS_CHECK_PROGRAM_AS_TYPED, "--worlds", "1000", "--seed", "20261211", "--placebo-series", "2000", "WORLDS_REFERENCES"], 3600, False)]},
    {"file": "plan_check_1_formulas_and_skew_adjustments, error output of the replay of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_1"},
    {"file": "plan_check_1_formulas_and_skew_adjustments, output of the replay of 2026-12-11.txt", "layout": "whole",
     "how": "README of the saved folder, section Replays (the five saved check programs of the plan, run again); the program takes no argument",
     "rows": [("plan_check_1", PY + ["{checks}/plan_check_1_formulas_and_skew_adjustments.py"], 600, False)]},
    {"file": "plan_check_2a mended copy, error output of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_2a_mended_copy"},
    {"file": "plan_check_2a mended copy, output of 2026-12-11.txt", "layout": "whole",
     "how": APPENDIX + " (`\"$PY\" -I -B \"$M\"`)",
     "rows": [("plan_check_2a_mended_copy", PY + ["{oldf}/mended plan_check_2a/plan_check_2a_mended.py"], 600, False)]},
    {"file": "plan_check_2a_precision_of_the_noise_floor, error output of the replay of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_2a_original"},
    {"file": "plan_check_2a_precision_of_the_noise_floor, output of the replay of 2026-12-11.txt", "layout": "whole",
     "how": "README of the saved folder, section Replays; the program takes no argument; the saved error output names the program by its absolute path in the project folder, and the program is started by that path",
     "rows": [("plan_check_2a_original", PY + [CHECK_2A], 600, False)]},
    {"file": "plan_check_2a with the one-character correction applied in a stream, error output of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_2a_corrected_in_a_stream"},
    {"file": "plan_check_2a with the one-character correction applied in a stream, output of 2026-12-11.txt", "layout": "whole",
     "how": APPENDIX + " (`sed '18s/false discoveries 10%:/false discoveries 10%%:/' \"$O\" | \"$PY\" -I -B -`); the pipe is started with `bash -c`, the file itself is not changed",
     "rows": [("plan_check_2a_corrected_in_a_stream", ["bash", "-c", "sed '18s/false discoveries 10%:/false discoveries 10%%:/' \"$1\" | \"$2\" -I -B -", "bash", CHECK_2A, "{py314}"], 600, False)]},
    {"file": "plan_check_2b_placebo_and_verdict_rules, error output of the replay of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_2b"},
    {"file": "plan_check_2b_placebo_and_verdict_rules, output of the replay of 2026-12-11.txt", "layout": "whole",
     "how": "README of the saved folder, section Replays; the program takes no argument",
     "rows": [("plan_check_2b", PY + ["{checks}/plan_check_2b_placebo_and_verdict_rules.py"], 600, False)]},
    {"file": "plan_check_3_formulas_recomputed, error output of the replay of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_3"},
    {"file": "plan_check_3_formulas_recomputed, output of the replay of 2026-12-11.txt", "layout": "whole",
     "how": "README of the saved folder, section Replays; the program takes no argument",
     "rows": [("plan_check_3", PY + ["{checks}/plan_check_3_formulas_recomputed.py"], 600, False)]},
    {"file": "plan_check_4_reconciled_checks, error output of the replay of 2026-12-11.txt", "layout": "error_output", "label_of_the_command": "plan_check_4_all_segments"},
    {"file": "plan_check_4_reconciled_checks, output of the replay of 2026-12-11.txt", "layout": "whole",
     "how": "README of the saved folder, section Replays, and the usage text of the check program (`--segments all`, which is also its default)",
     "rows": [("plan_check_4_all_segments", PY + ["{checks}/plan_check_4_reconciled_checks.py", "--segments", "all"], 1800, False)]},
    {"file": "plan_check_4_reconciled_checks self-test, output of the replay of 2026-12-11.txt", "layout": "whole",
     "how": "usage text of the check program (`--segments self-test`); the " + FIRST_LINE + " is the heading of that segment",
     "rows": [("plan_check_4_self_test", PY + ["{checks}/plan_check_4_reconciled_checks.py", "--segments", "self-test"], 1800, False)]},
    {"file": "replay of the G1-21 deflation audit function, output of 2026-12-11.txt", "layout": "none",
     "reason": "Report 3 (line 190) says the pipeline's function `run_full_g1_21_empirical_audit` was run on the Stage 2 files; the appendix names no command for it. The lines of the saved output (for example `== US deflators (name, latest month, ...`, `keys of a method record:`) are printed by no program of the saved folder, of its kept scratch folder or of the pipeline copy at commit 5572673 (searched with grep on 2026-12-14): the program that called the function and formatted its result was not kept. No program was written to imitate it"},
    {"file": "replay of the split and draws under 3.10.12, output of 2026-12-11.txt", "layout": "whole",
     "how": "usage text of `replay_split_and_draws.py` (eight named files), report 2 (line 11) and the file names of `Pipeline data/processed/` and of its `locks/`; `--parameters` is the file `gate1_parameters_v1.json` of the pipeline folder that is imported; Python 3.10.12 is `/usr/bin/python3`",
     "rows": [("split_and_draws_python_3_10", PY310 + [TOOLS + "replay_split_and_draws.py"] + SPLIT_ARGUMENTS, 1800, True)]},
    {"file": "replay of the split and draws under 3.14.10, output of 2026-12-11.txt", "layout": "whole",
     "how": "as under 3.10.12, with the Python of the project's environment (3.14.10)",
     "rows": [("split_and_draws_python_3_14", PY + [TOOLS + "replay_split_and_draws.py"] + SPLIT_ARGUMENTS, 1800, True)]},
    {"file": "side calculations of the report, output of 2026-12-11.txt", "layout": "blocks", "heading_prefix": "### ",
     "how": APPENDIX + " (items 2, 5.1 to 5.3, 5.9, 5.11) and the usage text of each part; the windows of `periods` (label, first and last month), the companies of `detectable-gain` and the numbers of tests of the two `bh-` parts are read off the rows of the saved block (the appendix shortens them with `…`; for `bh-harmonic-bound` it names 9,16,144 and the saved block has six rows); `winner-rule-simulation` at the tool's defaults, which are the datasets, companies and seed of the block's first line; the `### ` headings and the lines `exit 0` were written by the shell",
     "rows": [
         ("side_periods", SIDE + ["periods"] + [item for window in PERIOD_WINDOWS for item in ("--window", window)], 600, False),
         ("side_detectable_gain", SIDE + ["detectable-gain", "--companies", "5,30,60,240"], 600, False),
         ("side_bh_harmonic_bound", SIDE + ["bh-harmonic-bound", "--tests", "9,16,144,800,1440,2880"], 600, False),
         ("side_bh_float_ties", SIDE + ["bh-float-ties", "--tests", "144,800,1440,2880,16,9,14,37"], 600, False),
         ("side_winner_rule_simulation", SIDE + ["winner-rule-simulation", "--pipeline-dir", "{pipeline}", "--companies", "200", "--datasets", "4000", "--seed", "20261211", "--deltas", "0,0.5,1,2,3"], 1800, True),
         ("side_winner_rule_company_sets", SIDE + ["winner-rule-company-sets", "--pipeline-dir", "{pipeline}"], 600, True),
         ("side_training_share", SIDE + ["training-share", "--entity-master", "{data}/processed/locks/entity_master_v1.tsv", "--count-column", "is_very_complete_v1"], 600, False),
         ("side_claims_inventory", SIDE + ["claims-inventory"] + CLAIM_TABLE_ARGUMENTS, 600, False)]},
    {"file": "simulated caveats of the plan (SIMULATED), output of 2026-12-11.txt", "layout": "blocks", "heading_prefix": "### ",
     "how": APPENDIX + ", items 5.7 and 5.8; the first line of each block states every argument except the values of K (the tool's default 1,5,10,20 = the rows of the block) and the effects (0.0, 0.1 and 0.3 = the rows of the block); the `### ` headings and the lines `exit 0` were written by the shell",
     "rows": [
         ("caveats_run_1_noise_series_300_draws", CAVEATS + NOISE_SERIES + ["--draws", "300", "--seed", "20261211"], 1800, False),
         ("caveats_run_2_noise_series_3000_draws", CAVEATS + NOISE_SERIES + ["--draws", "3000", "--seed", "20261211"], 3600, False),
         ("caveats_run_3_noise_series_300_draws_seed_20261210", CAVEATS + NOISE_SERIES + ["--draws", "300", "--seed", "20261210"], 1800, False),
         ("caveats_run_4_new_months_2000_replications", CAVEATS + NEW_MONTHS + ["--seed", "20261211"], 1800, False),
         ("caveats_run_5_new_months_2000_replications_seed_20261210", CAVEATS + NEW_MONTHS + ["--seed", "20261210"], 1800, False)]},
]

# Part C: (label stem, label of the part A row whose command is rerun, the seeds).
OTHER_SEED_RUNS = [
    ("worlds_of_part_c_1000_worlds", "worlds_of_part_c_1000_worlds", (20261214,)),  # first, because it runs longest
    ("coverage_at_the_design_as_drawn_40000_draws", "coverage_at_the_design_as_drawn_40000_draws", OTHER_SEEDS),
    ("noise_series_3000_draws", "caveats_run_2_noise_series_3000_draws", OTHER_SEEDS),
    ("new_months_2000_replications", "caveats_run_4_new_months_2000_replications", OTHER_SEEDS),
    ("winner_rule_simulation_4000_datasets", "side_winner_rule_simulation", OTHER_SEEDS),
]


# ---------- pure functions ----------

def lines_of(text):
    """The lines of a text without their line feeds; a final line feed gives no extra empty line. Pure function."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    return lines


def block_ranges(lines, heading_prefix):
    """For a saved output made of blocks: a list of (heading line number, first line, last line), 1-based and inclusive, one per heading. The block ends at the line before the first `exit N` line after the heading. Raises ValueError when a heading has no `exit N` line before the next heading, or when a block is empty. Pure function."""
    heading_numbers = [number for number, line in enumerate(lines, start=1) if line.startswith(heading_prefix)]
    ranges = []
    for position, heading in enumerate(heading_numbers):
        limit = heading_numbers[position + 1] if position + 1 < len(heading_numbers) else len(lines) + 1
        exit_numbers = [number for number in range(heading + 1, limit) if re.fullmatch(r"exit -?\d+", lines[number - 1])]
        if not exit_numbers:
            raise ValueError("no line `exit N` after the heading on line %d" % heading)
        if exit_numbers[0] - 1 < heading + 1:
            raise ValueError("the block after the heading on line %d is empty" % heading)
        ranges.append((heading, heading + 1, exit_numbers[0] - 1))
    return ranges


def range_without_the_exit_line(lines):
    """(1, n - 1) for a saved output of n lines whose last line is `exit N`. Raises ValueError otherwise. Pure function."""
    if len(lines) < 2 or not re.fullmatch(r"exit -?\d+", lines[-1]):
        raise ValueError("the last line is not `exit N`")
    return 1, len(lines) - 1


def references_of_the_worlds_run(first_line):
    """The `NAME=VALUE` texts of the first line of the saved output of `worlds-of-part-c`, in their order. Pure function."""
    cells = first_line.split("\t")
    cell = [item for item in cells if item.startswith("references ")]
    if len(cell) != 1:
        raise ValueError("the first line has no single cell that begins with `references `")
    references = cell[0][len("references "):].split("; ")
    if not all(re.fullmatch(r"[A-Za-z_0-9]+=[-+0-9.eE]+", item) for item in references):
        raise ValueError("a reference of the first line is not NAME=VALUE")
    return references


def with_worlds_references(argv, references):
    """`argv` with the item WORLDS_REFERENCES replaced by `--reference R` for each reference. Pure function."""
    out = []
    for item in argv:
        if item == "WORLDS_REFERENCES":
            for reference in references:
                out += ["--reference", reference]
        else:
            out.append(item)
    return out


def with_seed(argv, seed):
    """`argv` with the value after `--seed` replaced. Raises ValueError when there is not exactly one `--seed`. Pure function."""
    if argv.count("--seed") != 1:
        raise ValueError("the command does not have exactly one --seed")
    position = argv.index("--seed")
    return argv[:position + 1] + [str(seed)] + argv[position + 2:]


def manifest_text(rows):
    """The text of a manifest from rows (label, argv, stdin_path, reference_path, timeout_seconds). Raises ValueError when a cell would hold a tab or a line feed. Pure function."""
    lines = ["label\targv_json\tstdin_path\treference_path\ttimeout_seconds"]
    for label, argv, stdin_path, reference_path, timeout_seconds in rows:
        cells = [label, json.dumps(argv, ensure_ascii=False), stdin_path, reference_path, str(timeout_seconds)]
        if any("\t" in cell or "\n" in cell for cell in cells):
            raise ValueError("a cell of the row %s holds a tab or a line feed" % label)
        lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"


def table_text(header, rows):
    """A tab-separated table; tabs and line feeds inside a cell become spaces. Pure function."""
    clean = lambda cell: str(cell).replace("\t", " ").replace("\n", " ")
    return "\n".join(["\t".join(header)] + ["\t".join(clean(cell) for cell in row) for row in rows]) + "\n"


def build(saved_texts):
    """From the texts of the saved outputs (file name -> text) returns a dictionary: `manifest_rows`, `error_rows`, `other_seed_rows` (rows of the three manifests), `notes_rows`, `cuts` (label -> text of the cut reference). Pure function."""
    manifest_rows, notes_rows, cuts, argv_by_label, reference_by_label = [], [], {}, {}, {}
    labels_by_file = {}
    for entry in SAVED_OUTPUTS:
        name = entry["file"]
        text = saved_texts[name]
        lines = lines_of(text)
        layout = entry["layout"]
        if layout in ("error_output", "none"):
            continue
        rows = entry["rows"]
        if layout == "whole":
            ranges = [(None, 1, len(lines))]
            range_note = "the whole file (lines 1-%d)" % len(lines)
        elif layout == "whole_minus_exit":
            first, last = range_without_the_exit_line(lines)
            ranges = [(None, first, last)]
            range_note = "lines %d-%d of %d (the last line, `%s`, was written by the shell)" % (first, last, len(lines), lines[-1])
        else:
            ranges = block_ranges(lines, entry["heading_prefix"])
            if len(ranges) != len(rows):
                raise ValueError("%s: %d blocks, %d rows" % (name, len(ranges), len(rows)))
            range_note = "; ".join("%s: lines %d-%d (heading on line %d)" % (row[0], first, last, heading) for row, (heading, first, last) in zip(rows, ranges))
        for (label, argv, timeout_seconds, imports_pipeline), (heading, first, last) in zip(rows, ranges):
            if "WORLDS_REFERENCES" in argv:
                argv = with_worlds_references(argv, references_of_the_worlds_run(lines[0]))
            if layout == "whole":
                reference_path = "{oldf}/replays/" + name
            else:
                cuts[label] = "".join(line + "\n" for line in lines[first - 1:last])
                reference_path = "{cut}/" + label + ".reference.txt"
            manifest_rows.append((label, argv, "", reference_path, timeout_seconds))
            argv_by_label[label] = argv
            reference_by_label[label] = reference_path
        labels_by_file[name] = [row[0] for row in rows]
        notes_rows.append([name, ", ".join(row[0] for row in rows), entry["how"], range_note, ""])
    error_rows = []
    for entry in SAVED_OUTPUTS:
        name = entry["file"]
        if entry["layout"] == "error_output":
            label = entry["label_of_the_command"]
            if label not in argv_by_label:
                raise ValueError("%s: no command with the label %s" % (name, label))
            error_label = "error_output_of_" + label
            error_rows.append((error_label, ["cat", "{replays_new}/" + label + ".stderr.txt"], "", "{oldf}/replays/" + name, 60))
            size = len(saved_texts[name].encode("utf-8"))
            lines = lines_of(saved_texts[name])
            notes_rows.append([name, "%s (in the error-output manifest; it prints the error output that the row %s of the replay manifest left)" % (error_label, label), "the saved error output of the command of the row %s (the file beside it with `output` in place of `error output` is that command's standard output)" % label, ("the whole file (lines 1-%d)" % len(lines)) if size else "the whole file, which is empty (0 bytes)", ""])
        elif entry["layout"] == "none":
            notes_rows.append([name, "", "", "", entry["reason"]])
    notes_rows.sort(key=lambda row: row[0])
    other_seed_rows = []
    for stem, source_label, seeds in OTHER_SEED_RUNS:
        for seed in seeds:
            other_seed_rows.append(("%s_seed_%d" % (stem, seed), with_seed(argv_by_label[source_label], seed), "", reference_by_label[source_label], 3600))
    pipeline_labels = [row[0] for entry in SAVED_OUTPUTS for row in entry.get("rows", []) if row[3]]
    return {"manifest_rows": manifest_rows, "error_rows": error_rows, "other_seed_rows": other_seed_rows, "notes_rows": notes_rows, "cuts": cuts, "pipeline_labels": pipeline_labels}


# ---------- input and output ----------

def read_saved(folder, name):
    """The text of one saved output; refuses a file above MAX_SAVED_BYTES."""
    path = os.path.join(folder, name)
    if os.path.getsize(path) > MAX_SAVED_BYTES:
        raise ValueError("saved output above %d bytes: %s" % (MAX_SAVED_BYTES, path))
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Writes the replay manifests, the cut references and the notes table for the saved outputs of 2026-12-11.")
    parser.add_argument("--saved-folder", required=True)
    parser.add_argument("--cut-references-dir", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--notes", required=True)
    parser.add_argument("--error-output-manifest", required=True)
    parser.add_argument("--other-seeds-manifest", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    replays = os.path.join(arguments.saved_folder, "replays")
    on_disk = sorted(os.listdir(replays))
    listed = sorted(entry["file"] for entry in SAVED_OUTPUTS)
    if on_disk != listed:
        print("saved_outputs_on_disk_and_listed_differ\tonly on disk: %s\tonly listed: %s" % (sorted(set(on_disk) - set(listed)), sorted(set(listed) - set(on_disk))), file=sys.stderr)
        return 2
    built = build({name: read_saved(replays, name) for name in listed})
    outputs = {
        arguments.manifest: manifest_text(built["manifest_rows"]),
        arguments.error_output_manifest: manifest_text(built["error_rows"]),
        arguments.other_seeds_manifest: manifest_text(built["other_seed_rows"]),
        arguments.notes: table_text(["saved_output", "labels", "how_the_command_was_found", "reference_line_range", "no_command_found"], built["notes_rows"]),
    }
    for label, text in built["cuts"].items():
        outputs[os.path.join(arguments.cut_references_dir, label + ".reference.txt")] = text
    existing = [path for path in outputs if os.path.lexists(path)]
    if existing and not arguments.overwrite:
        for path in existing:
            print("refused_to_overwrite\t%s" % path, file=sys.stderr)
        return 3
    os.makedirs(arguments.cut_references_dir, exist_ok=True)
    for path, text in outputs.items():
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    print("saved_outputs\t%d" % len(listed))
    print("saved_outputs_that_are_empty\t%d" % sum(1 for name in listed if os.path.getsize(os.path.join(replays, name)) == 0))
    print("saved_outputs_with_a_command\t%d" % sum(1 for entry in SAVED_OUTPUTS if entry["layout"] in ("whole", "whole_minus_exit", "blocks")))
    print("saved_error_outputs\t%d" % len(built["error_rows"]))
    print("saved_outputs_without_a_command\t%d" % sum(1 for entry in SAVED_OUTPUTS if entry["layout"] == "none"))
    print("rows_of_the_replay_manifest\t%d" % len(built["manifest_rows"]))
    print("rows_of_the_error_output_manifest\t%d" % len(built["error_rows"]))
    print("rows_of_the_other_seeds_manifest\t%d" % len(built["other_seed_rows"]))
    print("cut_references\t%d" % len(built["cuts"]))
    print("rows_that_import_the_pipeline\t%s" % ",".join(built["pipeline_labels"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env bash
# The commands of brief 5 (replay of the saved outputs of 2026-12-11; the same on the current pipeline; SIMULATED runs at other seeds; the table of numbers), in the order in which they were run on 2026-12-14.
#
# Written by a helper agent (`data-analyst`, Claude Fable 5.2) on 2026-12-14. On that day the steps were run one by one with these arguments and OUT = the folder this file stands in, with four differences in how they were started: step 5 was started before step 2 (both run about 21 minutes and ran at the same time), and step 4 while they ran; the progress lines of the runner (its standard error) were written to the scratch folder and those of steps 2, 4 and 5 copied here afterwards; step 1 was run a second time with --overwrite after the order of the rows of the other-seeds manifest had been changed (the longest row first); and before step 2 the same manifest was run once into the scratch folder with all rows but the long one, as a trial. The script as a whole was run once, as a test, with ONLY_QUICK=1 and OUT and WORK in scratch folders (see the helper's report); with the two long rows it was not run as a whole.
#
# Use:   bash "commands of brief 5 (replays and runs at other seeds).sh"
#   OUT=<folder>      where everything is written (default: the folder of this file). The runner never overwrites: a step whose results file exists is refused by the runner, and the script goes on.
#   WORK=<folder>     scratch folder for the cut references, the working directory with the symbolic link, and the rerun of the numbers table (default: the scratch folder of 2026-12-14, which a restart of the computer clears)
#   ONLY_QUICK=1      leaves out the two commands that run about 21 minutes each (`worlds-of-part-c` at the archived seed and at seed 20261214) and what depends on them
#
# It needs the copies that the main conversation made on 2026-12-14 in its scratch folder: the saved folder of 2026-12-11 as commit aa7bfba holds it (OLDF), and the pipeline's programs at commit 5572673 (OLD) and at the current commit (NEW). It writes nothing inside `Final Project/` and sends nothing to the internet. Everything under "part C" is SIMULATED.

set -u
REPO="/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI"
N="$REPO/2026-12-14 08-00 Review of the pipeline as it stands and of the defects found on 2026-12-11 (report of the AI)"
S="/tmp/claude-1000/s/201488495666/scratchpad"
NAME_OF_2026_12_11="2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)"
OLDF="$S/from_git_aa7bfba/$NAME_OF_2026_12_11"
OLD="$S/project_at_5572673/Final Project/AI-designed Investment Models/Data pipeline"
NEW="$S/project_at_HEAD/Final Project/AI-designed Investment Models/Data pipeline"
A="$REPO/Final Project/AI-designed Investment Models"
CHECKS="$A/Data collection plan/Checks of the numbers in the plan"
PLAN="$A/Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md"
DATA="$A/Data Downloads/Pipeline data"
PY314="$HOME/Downloads/python_venv/.venv-3.14/bin/python"
PY310="/usr/bin/python3"
PROGRAMS="$N/outputs"
RUNNER="$N/tools/replay_against_references.py"
OUT="${OUT:-$N/outputs}"
WORK="${WORK:-$S/brief_5}"
ONLY_QUICK="${ONLY_QUICK:-0}"
CUT="$WORK/cut_references"
WORKDIR="$WORK/workdir"
MANIFEST="$OUT/replay manifest for the saved outputs of 2026-12-11.tsv"
ERROR_MANIFEST="$OUT/replay manifest for the saved error outputs of 2026-12-11.tsv"
SEEDS_MANIFEST="$OUT/manifest of the runs at other seeds (SIMULATED).tsv"
SEEDS_DIR="$OUT/simulated claims at other seeds (SIMULATED)"
REPLAYS="$OUT/replays of 2026-12-14"
SAVED="$OLDF/replays"

ulimit -v 4000000
mkdir -p "$OUT" "$WORKDIR" "$WORK/part_D"
# The working directory: the saved output of `worlds-of-part-c` holds the path of the check program relative to the repository root, so the commands start in a folder in which that relative path leads to the saved folder.
[ -e "$WORKDIR/$NAME_OF_2026_12_11" ] || ln -s "$OLDF" "$WORKDIR/$NAME_OF_2026_12_11"

defines() {  # $1 = the pipeline folder that the commands import
  DEFINES=(--define "py314=$PY314" --define "py310=$PY310" --define "oldf=$OLDF" --define "checks=$CHECKS" --define "plan=$PLAN" --define "pipeline=$1" --define "data=$DATA" --define "cut=$CUT" --base-dir "$WORKDIR" --working-dir "$WORKDIR")
}
labels_without() {  # $1 = manifest, $2 = pattern of labels to leave out; prints the other labels, separated by commas
  cut -f1 "$1" | tail -n +2 | grep -v -E "$2" | paste -sd,
}

echo "== step 1: manifests, cut references and notes table"
timeout 120 "$PY314" -I -B "$PROGRAMS/build_replay_manifests_and_references.py" --saved-folder "$OLDF" --cut-references-dir "$CUT" --manifest "$MANIFEST" --notes "$OUT/replay manifest for the saved outputs of 2026-12-11, notes.tsv" --error-output-manifest "$ERROR_MANIFEST" --other-seeds-manifest "$SEEDS_MANIFEST"
echo "exit $?"

echo "== step 2 (part A): the replay on the pipeline's programs as they were (commit 5572673)"
defines "$OLD"
ONLY=()
[ "$ONLY_QUICK" = "1" ] && ONLY=(--only "$(labels_without "$MANIFEST" '^worlds_of_part_c')")
timeout 5400 "$PY314" -I -B "$RUNNER" --manifest "$MANIFEST" --output-dir "$REPLAYS" --results "$OUT/replay results of 2026-12-14.tsv" "${DEFINES[@]}" --jobs 3 "${ONLY[@]}" 2> "$OUT/replay results of 2026-12-14, progress lines of the runner.txt"
echo "exit $?"

echo "== step 3 (part A): the error outputs of step 2 against the saved error outputs"
ONLY=()
[ "$ONLY_QUICK" = "1" ] && ONLY=(--only "$(labels_without "$ERROR_MANIFEST" 'worlds_of_part_c')")
timeout 600 "$PY314" -I -B "$RUNNER" --manifest "$ERROR_MANIFEST" --output-dir "$OUT/replays of 2026-12-14, error outputs printed again for the comparison" --results "$OUT/replay results of 2026-12-14, error outputs.tsv" --define "oldf=$OLDF" --define "replays_new=$REPLAYS" --base-dir "$WORKDIR" --jobs 2 "${ONLY[@]}" 2> /dev/null
echo "exit $?"

echo "== step 4 (part B): the rows that import the pipeline's programs, on the programs as they are (current commit)"
defines "$NEW"
timeout 3000 "$PY314" -I -B "$RUNNER" --manifest "$MANIFEST" --output-dir "$OUT/replays of 2026-12-14 on the current pipeline" --results "$OUT/replay results of 2026-12-14 on the current pipeline.tsv" "${DEFINES[@]}" --jobs 2 --only "split_and_draws_python_3_10,split_and_draws_python_3_14,side_winner_rule_simulation,side_winner_rule_company_sets" 2> /dev/null
echo "exit $?"
DIFF_FILE="$OUT/differing lines of the replay on the current pipeline, side_winner_rule_company_sets (diff of saved block against new output).txt"
[ -e "$DIFF_FILE" ] || diff "$CUT/side_winner_rule_company_sets.reference.txt" "$OUT/replays of 2026-12-14 on the current pipeline/side_winner_rule_company_sets.stdout.txt" > "$DIFF_FILE"

echo "== step 5 (part C, SIMULATED): the simulated commands at the seeds 20261214 and 777"
defines "$OLD"
ONLY=()
[ "$ONLY_QUICK" = "1" ] && ONLY=(--only "$(labels_without "$SEEDS_MANIFEST" '^worlds_of_part_c')")
timeout 5400 "$PY314" -I -B "$RUNNER" --manifest "$SEEDS_MANIFEST" --output-dir "$SEEDS_DIR" --results "$OUT/results of the runs at other seeds (SIMULATED).tsv" "${DEFINES[@]}" --jobs 3 "${ONLY[@]}" 2> /dev/null
echo "exit $?"

echo "== step 6 (part C, SIMULATED): the table of the quantities at three seeds"
RUNS=(
  --run "coverage|$SAVED/coverage at the design as drawn, 40000 draws (SIMULATED), output of 2026-12-11.txt"
  --run "coverage|$SEEDS_DIR/coverage_at_the_design_as_drawn_40000_draws_seed_20261214.stdout.txt"
  --run "coverage|$SEEDS_DIR/coverage_at_the_design_as_drawn_40000_draws_seed_777.stdout.txt"
  --run "noise-series|$SAVED/simulated caveats of the plan (SIMULATED), output of 2026-12-11.txt|draws=3000"
  --run "noise-series|$SEEDS_DIR/noise_series_3000_draws_seed_20261214.stdout.txt"
  --run "noise-series|$SEEDS_DIR/noise_series_3000_draws_seed_777.stdout.txt"
  --run "new-months|$SAVED/simulated caveats of the plan (SIMULATED), output of 2026-12-11.txt|replications=2000;seed=20261211"
  --run "new-months|$SEEDS_DIR/new_months_2000_replications_seed_20261214.stdout.txt"
  --run "new-months|$SEEDS_DIR/new_months_2000_replications_seed_777.stdout.txt"
  --run "winner-rule-simulation|$SAVED/side calculations of the report, output of 2026-12-11.txt"
  --run "winner-rule-simulation|$SEEDS_DIR/winner_rule_simulation_4000_datasets_seed_20261214.stdout.txt"
  --run "winner-rule-simulation|$SEEDS_DIR/winner_rule_simulation_4000_datasets_seed_777.stdout.txt"
  --run "worlds-of-part-c|$SAVED/part C of plan_check_2a over 1000 simulated worlds (SIMULATED), output of 2026-12-11.txt"
)
[ "$ONLY_QUICK" = "1" ] || RUNS+=(--run "worlds-of-part-c|$SEEDS_DIR/worlds_of_part_c_1000_worlds_seed_20261214.stdout.txt")
timeout 120 "$PY314" -I -B "$PROGRAMS/tabulate_simulated_claims_by_seed.py" "${RUNS[@]}" --output "$OUT/simulated claims at three seeds (SIMULATED).tsv" > "$OUT/simulated claims at three seeds (SIMULATED), printed lines of the tabulating program.txt"
echo "exit $?"

echo "== step 7 (part D): the table of numbers, rerun without any skip pattern (the skip patterns of 2026-12-11 stand in no document), and the counts"
G="$OLDF/scratch folder of the session, kept (not deleted)/from_git"
H="$OLDF/helper output, not yet checked"
timeout 300 "$PY314" -I -B "$OLDF/tools/numbers_by_source.py" --document "$PLAN" --reference "check_1=$CHECKS/plan_check_1_formulas_and_skew_adjustments, output of the saved program.txt" --reference "check_2a=$CHECKS/plan_check_2a_precision_of_the_noise_floor, output as printed in the session.txt" --reference "check_2b=$CHECKS/plan_check_2b_placebo_and_verdict_rules, output as printed in the session.txt" --reference "check_3=$CHECKS/plan_check_3_formulas_recomputed, output as printed in the session.txt" --reference "check_4=$CHECKS/plan_check_4_reconciled_checks, output of the saved program.txt" --reference "third_version=$G/third_version.md" --reference "my_revision_proposal=$G/revision_proposal.md" --reference "my_second_audit=$G/second_audit.md" --inventory "$H/claims lines 1 to 168.tsv" --inventory "$H/claims lines 169 to 382.tsv" --inventory "$H/claims lines 383 to 615.tsv" --inventory "$H/claims lines 616 to 822.tsv" --output "$WORK/part_D/numbers of the accepted plan by source, rerun of 2026-12-14 without any skip pattern.tsv" --overwrite > "$OUT/numbers of the accepted plan by source, rerun of 2026-12-14 without any skip pattern, printed lines.txt"
echo "exit $?"
timeout 120 "$PY314" -I -B "$PROGRAMS/count_rows_of_a_numbers_by_source_table.py" --table "saved_table_of_2026-12-11=$OLDF/numbers of the accepted plan by source.tsv" --table "rerun_of_2026-12-14_without_any_skip_pattern=$WORK/part_D/numbers of the accepted plan by source, rerun of 2026-12-14 without any skip pattern.tsv" --compare "saved_table_of_2026-12-11,rerun_of_2026-12-14_without_any_skip_pattern" > "$OUT/counts of the table of numbers by source (part D), output of 2026-12-14.txt"
echo "exit $?"

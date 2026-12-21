# Working copy of the AI's Stage 6 guess-scoring program, saved when the usage limit was reached

Written by the AI (Claude Fable 5.2, main conversation in Claude Code) at 2026-12-20 21:13:06 +0800. This folder is untracked, is not part of the pipeline, and nothing in it is committed. The work it belongs to is NOT finished.

- `stage6_guess_scoring_and_confidence.py` (sha256 866597d87a5ccfde4b2a6c6ecd244df408db6e1e9c3f93dae27cc4025d7605a7): the edited working copy. The earlier version of the same program stands in the project at `Final Project/AI-designed Investment Models/Data pipeline/stages/stage6_guess_scoring_and_confidence.py` (sha256 4bd177b718e27383e84ab71dde911d4348a97bec9db0de91c4b2310c2d1632fc at the time above) and was not replaced. Edits in this copy: a correction of the saved company standard error and the exact coverage of the 95% intervals; a floating-point fix in the count of failure months; months without a published value are reported; the longest run of months above the reference; a block on the roster lock in the summary; section 12 of the report (text offered for the write-up) and the read-only flag `--compare-with-writeup`. It was run only in the scratchpad, on the saved Stage 6 result files, under Python 3.14.10 (exit 0). Its tests are not adapted yet and it was not run into the project.
- `scratch run output/`: the summary JSON, the report and the two figures of that scratch run. Section 12 of `report.md` holds the text offered for `Write-up Text.md`; none of it has been put into the write-up, and seven wording changes to it are still planned.
- `baseline_sha256_of_the_program_before_the_edits_after_the_blind_check.txt`: the hash of the program before these edits.

Not done: checking the helper-written test file `Data pipeline/tests/test_stage6_guess_scoring_and_confidence.py` (written against the earlier version; not checked by the AI), adapting and extending the tests, the run into the project, filling in the write-up, catalog rows, log entries.

## Addendum of the AI (Claude Fable 5.2, main conversation in Claude Code), written at 2026-12-21 06:04:54 +0800

The statements above describe 2026-12-20 and are partly out of date. Since then:

- The student defined a failure month on 2026-12-21 (log entry 327). The program no longer calls a month below the reference a failure month; it presents the months below the reference as an upper bound on the failure months.
- The program in the project (`Final Project/AI-designed Investment Models/Data pipeline/stages/stage6_guess_scoring_and_confidence.py`) is now the new version. Copies kept here, oldest first, each with the first 16 characters of its sha256:
  - `stage6_guess_scoring_and_confidence (earlier version, the one the helper's tests of 2026-12-20 were written against).py`: 4bd177b718e27383
  - `stage6_guess_scoring_and_confidence.py` (the working copy of 2026-12-20): 866597d87a5ccfde
  - `stage6_guess_scoring_and_confidence (version of 2026-12-21, with the student's definition of a failure month, before the tests were adapted).py`: 177e5ec2b63ff718
  - `stage6_guess_scoring_and_confidence (version of 2026-12-21 handed to the helper for the tests).py`: ec9846e4c6ef82a9
- `scratch run output/` is the output of the working copy of 2026-12-20 (old key names, old wording on failure months). It is superseded by the program's outputs in the project once those are written; do not quote from it.
- Whether the work is finished is recorded in the project's log (entries after 328), not here.

## Addendum written at 2026-12-21 07:29:09 +0800 (third usage limit; by the AI, Claude Fable 5.2)

- Program in the project folder: sha256 beginning b697dbb1d137654c (parts 1 to 5 applied); a copy is in this folder.
- Test file in the project folder: sha256 beginning 1b3dc78b47cc5f41, 5,453 lines, 186 tests (25 added on 2026-12-21 by helper program-writer, Claude Fable 5.2, effort high). My own rerun against the program b697dbb1: 184 lines ending in ok; last lines of the run: Ran 186 tests in 135.911s  FAILED (failures=2) . The 2 failing tests document two defects that part 6 corrects (a range whose two ends print alike; ledger stamps of another form).
- Part 6 (the file in this folder marked NOT yet applied): exact replacements, tried only on a scratch copy against the real saved result files (exit 0). After it is applied, the tests that pin the changed wording must be adapted, then all tests rerun.
- Not done: nothing run into the project folder (no JSON summary, no report, no figures), no edit of Write-up Text.md, no catalog row, no log entry of the AI after entry 328, nothing committed or pushed.

## Files to delete when the work is done (list of the AI, Claude Opus 5.5 in Claude Code, main conversation forked from the Fable 5.2 conversation; written at 2026-12-21 10:24:46 +0800)

The student ordered on 2026-12-21 that this backup be committed and that the paths of redundant files be noted so that they can be deleted later, when the work is done. This folder is committed in the same commit as the program and its tests. Nothing here is used by the pipeline, and nothing is deleted now: the student permits deletions by prompt only (log entries 175 and 179).

Every file of this folder is an earlier state of the guess-scoring work or a tool used to reach the present state. Git keeps all of them in its history from the backup commit on. The condition under which each becomes redundant:

| File in this folder | Redundant once |
| :- | :- |
| `stage6_guess_scoring_and_confidence (earlier version, the one the helper's tests of 2026-12-20 were written against).py` (sha256 4bd177b718e27383…) | already: later versions replace it |
| `stage6_guess_scoring_and_confidence.py` (working copy of 2026-12-20, sha256 866597d87a5ccfde…) | already: later versions replace it |
| `stage6_guess_scoring_and_confidence (version of 2026-12-21, with the student's definition of a failure month, before the tests were adapted).py` (sha256 177e5ec2b63ff718…) | already: later versions replace it |
| `stage6_guess_scoring_and_confidence (version of 2026-12-21 handed to the helper for the tests).py` (sha256 ec9846e4c6ef82a9…) | already: later versions replace it |
| `stage6_guess_scoring_and_confidence (sha256 b697dbb1d137654c, parts 1 to 5 applied, part 6 not).py` | the final program in `Final Project/AI-designed Investment Models/Data pipeline/stages/stage6_guess_scoring_and_confidence.py` is committed |
| `apply_program_edits_part5 (applied on 2026-12-21).py` | already: part 5 is applied |
| `apply_program_edits_part6 (NOT yet applied; saved at the third usage limit).py` | part 6 is applied to the program in the project and all tests pass |
| `baseline_sha256_of_the_program_before_the_edits_after_the_blind_check.txt` | already |
| `scratch run output/` (`summary.json`, `report.md`, `figs/`) | already: output of the working copy of 2026-12-20, with old key names and old wording on failure months; the program's outputs in the project replace it once written |
| `README.md` (this file) | the whole folder is deleted |

Outside the repository and not in git: `/tmp/claude-1000/s/201488495666/scratchpad/`, the scratchpad of the Fable 5.2 conversation (scratch runs run1 to run4, the trial of part 6, test outputs). It is temporary and is cleared by the system; nothing in it is needed, because the patches and the program are copied here.

# Check of the accepted plan against the audit, survey of Stage 3, and review of the claims that need computation (reports of the AI)

Written by the AI (Claude Fable 5.2, main conversation) at the student's two orders of 2026-12-11: the message that begins "I accepted a revision of the ... fourth version ... plan and another agent is implementing its "Stage 3" data collection.", and the message that begins "The other agent finished. Now, I require you to identify areas of the plan and revisions for which analysis and verdicts require numeric or deterministic analysis." A third word of the student, of 15:10:51 the same day (log entry 174), had me mend my check program `plan_check_2a` without changing a file that the other agent knows; what that added is marked "mend" below. Everything in this folder is a report or a tool of mine. Nothing here is a plan, a decision or a part of the pipeline. The folder is untracked, and I add nothing of it to git unless the student orders that by name.

The folder stands at the repository root and not inside `Final Project/AI-designed Investment Models/`, for one reason: the other tool's catalog check (`Data pipeline/core/catalog.py`) walks that project folder and requires that every file in it has a line in `File_and_Folder_Catalog.md`. A file of mine there would make that check fail.

I changed no file of the project folder except two records: the project log, to which I appended entries with the log tool (from entry 167 on; each entry names who wrote it), and the record of helper calls, which the hook writes. An earlier text of this file named only the second; that was incomplete. I created no file inside the project folder, stopped no program that I did not start, and read nothing inside a folder named `Secrets`. On the test side of the split I read only for bookkeeping (counts, identifiers, hashes, form), and I printed no price value.

## The three reports (read in this order)

| File | What it answers | State |
| :- | :- | :- |
| `1 Compliance of the accepted plan with the second audit.md` | Does the accepted plan meet my second audit of 2026-12-10? 49 places and 48 absent items, each with its verdict | finished |
| `2 Survey of Stage 3 from files on disk.md` | What did the other tool's Stage 3 leave on disk, what holds, what deviates (S-1 to S-13), and is waiting or periodic checking better | finished |
| `3 Claims of the plan that need numeric or deterministic analysis, and their review.md` | Which claims of the plan and of its revisions can only be decided by computing (472), how each area was checked, the verdicts, the sources read, my own mistakes, what was not checked, and the decisions that are the student's | finished; updated after the mend (sections 3, 5.5, 5.18, 8 to 11 and the appendix) |

## Other files

| File or folder | What it is |
| :- | :- |
| `numbers of the accepted plan by source.tsv` | Every number of the plan (1,351; 345 with three or more significant digits) with the saved outputs and earlier documents it stands in. Written by `tools/numbers_by_source.py` |
| `tools/` | Seven programs of mine, each with a test file `test_<name>.py` (109 tests pass; 72 before the mend). List below |
| `mended plan_check_2a/` | Mend. `plan_check_2a_mended.py`: a mended copy of the project's check program `Data collection plan/Checks of the numbers in the plan/plan_check_2a_precision_of_the_noise_floor.py`, which stops with an error at its line 18 and stays unchanged in the project folder (the plan, the plan folder's README and the catalog name it as preserved history). The copy is the same program written as functions; its default output is identical byte for byte to the original with the one faulty character corrected. `test_plan_check_2a_mended.py`: 22 tests (one of them runs only when `PLAN_CHECK_2A_REFERENCE` names the saved output of the corrected original). Both written by a helper; see the table of helpers below. All its data is SIMULATED |
| `replays/` | Saved outputs of program runs. List below |
| `helper output, not yet checked/` | Tables written by helper agents. The folder keeps its first name; what I checked of each table is said below |
| `monitor/` | Empty. No monitor loop was started, because the other tool had finished when the survey ran |
| `scratch folder of the session, kept (not deleted)/` | A copy of this session's temporary scratch folder, made on 2026-12-11 (66 files, 1.36 megabytes; compared with `diff -r`: identical). Why: by log entry 175 the student forbade deleting one-time-use files until explicit permission; that order went to the other tool, and applying it to my own files is my reading. The temporary folder is cleared by a restart of the computer, so the copy keeps: the helpers' own scratch scripts and run outputs (`blind_1`, `blind_2`, `claims_A` to `claims_D`, `items_check`, `places_job`, `mend_2a`), my copies of the four tool files as they were before the mend and two reruns (`mend_2a_before`), five texts printed from git (`from_git`), the texts of my log entries (`log_entries_2026-12-11`), an empty folder `tmp` and a file with this folder's name. Nothing in it is a result; the results are in the three reports and in `replays/`. I did not run the helpers' scratch scripts again |

### Tools

| Program | What it does | Tests |
| :- | :- | :- |
| `check_quotes_on_lines.py` | Checks that each quotation of a table stands on the line of a document that the table cites | 8 |
| `numbers_by_source.py` | Lists every number of a document and where else it stands | 17 |
| `replay_split_and_draws.py` | Recomputes the locked split, the calendar and the draws from the frozen inputs with the pipeline's functions, and counts in the files with code of its own | 9 |
| `coverage_at_other_designs.py` | SIMULATED coverage of the range for a stratum that was not sampled, for any design, with the functions of check program 4 | 4 |
| `values_against_printed_numbers.py` | Compares the values of a table with the numbers printed in text files | 7 |
| `simulated_caveats_of_the_plan.py` | Rebuilds the two simulations behind the plan's "68.4%" and "about 6x" (SIMULATED). Mend: its part `worlds-of-part-c` runs part C of the mended check program in many simulated worlds and prints how far each number moves between worlds (SIMULATED; written by the helper) | 23 (9 before the mend) |
| `side_calculations_of_the_report.py` | Ten small calculations that single sentences of report 3 rest on. Mend: `paired-numbers` sets the numbers of two text outputs side by side, with the difference in standard errors for shares; `floor-precision-brackets` computes the precision of a noise floor without simulation (closed-form brackets and a numerical integral for normal gains) | 41 (18 before the mend) |

Each program prints its usage with `--help`. Run them as `"$HOME/Downloads/python_venv/.venv-3.14/bin/python" -I -B <program>` under `ulimit -v 4000000` and `timeout`; `-B` keeps Python from writing a cache folder into the pipeline folder when a tool imports the pipeline's functions. The appendix of report 3 has the commands.

### Replays

- `plan_check_… output of the replay of 2026-12-11.txt` (and `… error output …`): the five saved check programs of the plan, run again. Programs 1, 2b, 3 and 4 are identical byte for byte to the saved outputs; program 2a prints its first part identically and then stops with an error.
- `replay of the split and draws under 3.14.10 …` and `… under 3.10.12 …`: 0 rows differ.
- `replay of the G1-21 deflation audit function …`: the pipeline's own function run on the Stage 2 files.
- `coverage at other designs (SIMULATED) …` (10,000 draws, three designs) and `coverage at the design as drawn, 40000 draws (SIMULATED) …`.
- `simulated caveats of the plan (SIMULATED) …`: five runs.
- `blind derivations set 1 against …` and `… set 2 against …`: each value of the blind derivations beside the printed numbers of the saved output of check program 4 and of the plan.
- `side calculations of the report …` and `claims of the plan per section …`.
- Mend: `plan_check_2a with the one-character correction applied in a stream, output …` (29 lines) and `… error output …` (empty): the project's file run to its end with `10%:` corrected to `10%%:` in a stream, the file itself unchanged. `plan_check_2a mended copy, output …` and `… error output …`: the mended copy's run; identical byte for byte.
- Mend: `corrected run of plan_check_2a against the saved outputs of 2a and 2b, pair by pair (SIMULATED) …`: five blocks; part A identical to the session's saved output (21 of 21 numbers); the other parts are a second run of the simulations of 2b with other random numbers.
- Mend: `closed-form brackets for part A of plan_check_2a …`: not simulated; the nine simulated values of part A beside the brackets and the values for normal gains.
- Mend: `part C of plan_check_2a over 1000 simulated worlds (SIMULATED) …` (48 lines; 1,266 seconds) and `… error output …` (empty).

### Helper tables and what I checked of them

| Table | Helper (model and effort named in the call; model it started on; effort at its end) | Checked |
| :- | :- | :- |
| `places verdicts.tsv`, `places evidence.tsv`, `items verdicts.tsv`, `items evidence.tsv` | `long-document-reader` (opus, high; claude-opus-5-5; high) | Every quotation stands on its line (115 and 70 quotations, 0 fail). The verdicts on numbers were decided by computation (report 3, section 7). The other verdicts rest on the helper's reading |
| `claims lines … .tsv` (four) | `long-document-reader` (opus, high; claude-opus-5-5; high) | Every quotation stands on its line (528 rows, 0 fail); all 345 strong numbers of the plan lie inside a quotation. The class and the way of checking of each row are the helper's judgement |
| `contradictions lines … .tsv` (four) | the same four calls | Every quotation on both sides stands on its line (20 rows, 0 fail). Each row judged by me (report 3, section 6) |
| `blind derivations set 1.tsv`, `blind derivations set 2.tsv` | `blind-checker` (fable, max; claude-fable-5-2; max) | Every value compared by program with the saved output of check program 4 and with the plan: none differs. The helpers' own scripts (in the session's scratch folder) were not run again by me |
| Mend, not a table: `mended plan_check_2a/plan_check_2a_mended.py`, its test file, and the part `worlds-of-part-c` of `tools/simulated_caveats_of_the_plan.py` with 14 tests | `program-writer` (fable, high; claude-fable-5-2; high), one call, 15:23:49 to 15:35:56 +0800 | I read the mended program in full and the change to the tool as a diff. I ran the program: output identical byte for byte to the original with the one character corrected in a stream, error output empty. Its tests: 22 pass with the reference, 21 pass and 1 is skipped without. The tool's 23 tests pass. Two older parts of the tool, run again, print what they printed before the helper's change. After the helper's work the project folder's status, the hash of the original program and the absence of cache folders were as before. Not repeated by me: the helper's measurement of peak memory |

The model and effort of each call are copied from `Final Project/AI-designed Investment Models/Record of helper agent calls, begun 2026-12-07.tsv` (lines of 2026-12-11).

## Where the audit is

The student had the audit files removed from the working folder. Git holds them at commit 1046694 (removed in 9fd4fb9). To print the audit:

```bash
git show "1046694:Final Project/AI-designed Investment Models/Data collection plan/Second audit of the revised fourth version, written 2026-12-10.md"
```

The audit judged an earlier text of the fourth version (715 lines, sha256 2efa18cd…, never in git). The accepted plan is a later text: 822 lines, sha256 b014716a22c71dcae11fce8716be18313da9b22c41d2440af3cd21f9f8e60692, in git since commit 3d476af, approved by the student according to log entry 149.

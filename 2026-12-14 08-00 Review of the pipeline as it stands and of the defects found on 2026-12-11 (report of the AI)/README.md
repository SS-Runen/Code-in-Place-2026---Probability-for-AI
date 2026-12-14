# Review of the pipeline as it stands and of the defects found on 2026-12-11 (reports of the AI)

Everything in this folder was written by the AI (Claude Fable 5.2, main conversation, effort max) and by helper agents it started, on 2026-12-14, at the student's orders of 07:57:23 +0800 (log entry 182) and of 12:50:23 +0800. The folder is untracked and is never added to git unless the student orders it by name. It lies outside the project folder on purpose: the other tool's catalog check counts every file inside the project folder, and the student asked that this report stay apart from the other tool's work. For it, no file of the project folder was changed except the log, through the log tool.

## Read these first

| File | What it is |
| :- | :- |
| `4 The defects of 2026-12-11, legitimate and resolved, judged at commit 098ce9c (final register).md` | **The answer to the order.** Every defect of my three reports of 2026-12-11: whether it was legitimate, and whether it is resolved in the present programs, with the check that shows it. Its section 9 says what happened after the state it judges (the evaluation ran; Gate 2 was reached) |
| `3 The data collection flow at commit 098ce9c, with what is done (final).md` | The stage map: which stages of the accepted plan are done, with the object that shows it; 14 observations on the flow; its section 5 says what happened after the commit (the evaluation ran, Gate 2 was reached, Stage 4 was ordered) |
| `1 …` and `2 … (interim).md` | **Superseded.** The state at 08:35 and 08:57 (commit 4605ade), kept as the record of what log entry 183 describes. Each carries a note at its top |

## The states that were compared

| Name | What | Where the copy is |
| :- | :- | :- |
| As found | commit 5572673, the programs my reports of 2026-12-11 looked at | scratch folder, see below |
| After the first fixes | commit 4605ade (the interim register judged this) | scratch folder |
| The uncommitted working tree | copied 13:00:36; superseded about 8 minutes later by the commit | scratch folder |
| **The state judged** | **commit 098ce9c** (2026-12-14 13:08:16 +0800; pushed at 13:24:08 by this checkout's record, not by me) | scratch folder |
| After the evaluation run | the working tree at about 13:29, for the replay of `evaluate-value` only | scratch folder |

The scratch folders lie under `/tmp/claude-1000/s/201488495666/scratchpad/` and may be gone after a restart of the computer. Each can be made again with `git archive <commit>`; no result of the reports exists only there. No copy holds anything of a folder `Secrets`.

## `tools/`: the programs (kept, reusable; none is needed by the project)

| Program | What it does | Tests |
| :- | :- | :- |
| `replay_against_references.py` | Runs saved commands again and compares each output with a saved reference, byte for byte | 28 pass |
| `defect_probes_of_the_code.py` | Probes of the pipeline's programs on SIMULATED inputs: the winner rule (company sets, ties, determinism across processes), the exact comparison of p-values, the run record, the count of test-side files | 42 pass |
| `defect_probes_of_the_data.py` | Probes of the data on disk by counts: realized weights, price fields and splits, filer status at a cutoff, the deflation tier, the download index | 57 pass |
| `defect_probes_of_the_aligned_tables.py` | Probes of the aligned tables that `align-entries` wrote: sides and window, raw rows against entries, the split-only adjustment, the targets, the timing of inputs, the flags, the filer status, statistics of the open part, run records, the dataset index. Written by a helper (`program-writer`) to brief 6; checked by me before use (file 4, section 5) | 57 pass |
| `probes_of_the_evaluation_outputs.py` | Reads the two output files of `evaluate-value`, the frozen parameters and the pre-registration file, and prints: the weights per stratum, the effective number of companies against the frozen floor, the gain of each family against its noise floor, the control of false discoveries recomputed with exact fractions, the verdicts outside the pre-registered tests, the comparison of sets, the simulated coverage check, and the pre-registration file's blocks against the frozen ones. Written by the main conversation | 18 pass |

Every program is run as `~/Downloads/python_venv/.venv-3.14/bin/python -I -B <program> --help`. They read the project's files and write nothing into the project folder. They print counts and aggregate statistics of training-side data; no price value, and no symbol or identifier of a test-side company.

## `outputs/`: what the programs printed

- `code probes on …`, `data probes with …`, `winner-determinism …`: one file per state and Python version. SIMULATED where the name says so.
- `replay of align-entries from commit 098ce9c …` and `replay of evaluate-value …`: the comparisons of replayed output files with those on disk (6 of 6 and 2 of 2 identical).
- `planted-file tests of the lock guard …`: SIMULATED files planted in a scratch copy; 4 refusals and 1 control run.
- `probes of the aligned tables …`: the output of the fourth program (1,591 lines; my second run gave the same lines) and its error output.
- `probes of the evaluation outputs of the run recorded at 2026-12-14 13-26-12 …`: the output of the fifth program (98 lines) and its error output (empty).
- From the morning: the inventory of the 212 findings of the three reports; their comparison with the other tool's register; the 35 replays of the saved outputs of 2026-12-11; the simulated claims at three seeds.
- Four small programs that helpers wrote in the morning lie inside `outputs/` (`build_replay_manifests_and_references.py`, `count_rows_of_a_numbers_by_source_table.py`, `tabulate_simulated_claims_by_seed.py`, `commands of brief 5 (replays and runs at other seeds).sh`). They made the tables beside them. They are kept because nothing is deleted without the student's word; whether they stay is the student's decision under the rule on one-time scripts.

## `briefs/`: what each helper was asked

Six briefs, complete on their own, as the delegation rule asks. Which helper ran on which model and effort is in file 4, section 11, copied from the record of helper calls.

## How the two replays and the planted-file tests were kept away from the project

They ran inside a sandbox (`bwrap`) in which the whole file system is read-only except the scratch folder, the folder `Secrets` is hidden, and there is no network. Before the first use I tested that a write into the repository fails there. The project's raw files were reached through links; every file the segments wrote landed in the scratch copy.

## What is not in this folder

- A review of the results of the evaluation run of 13:26:12 and of `stages/stage3_evaluate.py` as a whole. File 4, section 9 holds a first look at the results and says what it did not check.
- Anything on the other tool's Gate 2 report, its Gate 2 parameters and its Stage 4 program, all written after 13:28.
- Anything about test-side companies beyond counts.

In the project log the order of 12:50:23 is entry 198, this review is entry 199, and entry 200 corrects and sharpens its point on the anchor price (appended at 13:57:10, 13:57:17 and 14:01:01 +0800 through the log tool; the times are the tool's).

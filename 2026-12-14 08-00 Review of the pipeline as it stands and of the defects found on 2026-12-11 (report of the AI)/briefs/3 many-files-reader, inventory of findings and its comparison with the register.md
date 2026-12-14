# Brief 3 for `many-files-reader`: an inventory of the findings of three reports, compared with another tool's register

Written by the main conversation (Claude Fable 5.2) on 2026-12-14. You see nothing of that conversation; everything you need is here or in the files named here.

## Paths

- `REPO` = `/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI`
- `N` = `REPO/2026-12-14 08-00 Review of the pipeline as it stands and of the defects found on 2026-12-11 (report of the AI)` (you write your two deliverables into `N/outputs/` and nothing anywhere else in the repository)
- `G` = `/tmp/claude-1000/s/201488495666/scratchpad/from_git_aa7bfba` (copies of two folders as git commit aa7bfba holds them; read-only for you)
- The three reports (written by the main conversation, an AI, on 2026-12-11), in `G/2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/`:
  - `R1` = `1 Compliance of the accepted plan with the second audit.md` (40 lines)
  - `R2` = `2 Survey of Stage 3 from files on disk.md` (66 lines)
  - `R3` = `3 Claims of the plan that need numeric or deterministic analysis, and their review.md` (340 lines)
- The other AI tool's review of those reports, in `G/2026-12-11 19-47 Independent review and validation of Claude Fable 5.2 audit (Gemini 4 Neon)/`:
  - `REG` = `2_Structured_Verdict_and_Action_Register.tsv` (a header and 35 data rows; the first column `item_id` names each row; one row has fewer fields than the header: read it as it is and say so)
  - `RAT` = `2_Detailed_Verdicts_Rationale_and_Knock_On_Effects.md` (103 lines)
  - `LED` = `1_Replication_and_Verification_Ledger.md` (123 lines)
  - `README.md` (44 lines)
- A checking program you must run on your own tables before you report: `REPO/2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/tools/check_quotes_on_lines.py` (read its docstring; it takes `--document`, `--evidence`, `--id-column`, `--line-column`, `--quote-column`).
- Python: `~/Downloads/python_venv/.venv-3.14/bin/python -I -B`, under `ulimit -v 4000000` and `timeout`.

## The task

The three reports state defects, findings, mistakes, open questions and things that were not checked, about a data collection plan and a data pipeline. Another AI tool then reviewed the reports and wrote a register of 35 rows with a verdict for each item it took up. The student wants to know, for every single thing the three reports found, whether it was real and whether it is gone; so the first step is a complete list that does not depend on the other tool's selection, and a comparison of that list with the register.

### Deliverable 1: `N/outputs/Inventory of the findings of the three reports of 2026-12-11.tsv`

One row per finding. A finding is any statement of a report that says something is wrong, missing, unsupported, contradictory, imprecise, undone, undecided or owed: a defect of a program, a defect of a record, a number of the plan that does not hold or holds only in part, a slip in the plan's text, a statement of the plan with no saved output behind it, a requirement for later programs, a decision that is left to the student, a mistake of the reports' own author, a thing the report says it did not check. Statements that something holds are NOT findings, with one exception: where a report says a claim "holds" only with a restriction ("holds as about 69%", "holds in size"), the restriction is a finding.

Split compound statements: a paragraph that names three slips gives three rows. Do not merge findings from different sections even if they look related; do record in the column `same_matter_as` when two rows are about one matter (for example a finding in `R2` that `R3` takes up again).

Columns (tab-separated, no tabs inside cells, a header line):

1. `finding_id`: `F001`, `F002` … in the order report, then line.
2. `report`: `R1`, `R2` or `R3`.
3. `line`: the line number in that report on which the quoted piece stands (1-based, as `sed -n 'Np'` counts).
4. `own_label`: the label the report itself gives, if any (for example `S-4`, `5.9 Defect 1`, `5.3 Finding 2`, `Place 30`, `item qq`, `section 8, mistake 2`, `11, decision 3`); empty if none.
5. `kind`: one of `code` (a defect of a program), `record` (run records, logs, files that should exist), `data` (a property of data files or of weights and counts), `plan_text` (a slip, a contradiction or a gap in the plan's wording), `number` (a number or equation of the plan that does not hold, holds only in part, or has no saved output), `simulation` (a claim that rests on a simulated experiment), `calendar` (dates and regime flags), `process` (how the work was done: Python version, seeds, who decided), `decision` (left to the student), `requirement` (something later programs must do), `own_mistake` (a mistake of the reports' author), `not_checked`.
6. `what_is_wrong`: one plain sentence in your words, with the numbers the report gives (each number with what it counts).
7. `quote`: a piece copied character for character from the cited line, 30 to 200 characters long, that states the finding (it must stand on that line; the checking program will test this).
8. `same_matter_as`: the `finding_id`s of other rows about the same matter, separated by commas, or empty.

### Deliverable 2: `N/outputs/Findings of the three reports against the other tool's register.tsv`

Two parts in one table, told apart by the first column.

- Part `finding`: one row per row of deliverable 1: `part` = `finding`, `finding_id`, `register_items` (the `item_id`s of `REG` that take up this finding, separated by commas; empty if none), `covered` (`yes`: a register row is about this very finding; `in_part`: a register row touches the matter but not this point, say which point is left out in `note`; `no`: no register row, and `RAT` and `LED` do not take it up either; `text_only`: no register row, but `RAT` or `LED` takes it up, cite which and its line in `note`), `register_verdict` (the verdict cell of the register row or rows, copied), `note`.
- Part `register`: one row per data row of `REG`: `part` = `register`, `item_id`, `finding_ids` (the findings of deliverable 1 it takes up, or empty), `claim_faithful` (`yes`, `no` or `in_part`: does the register's column `other_model_claim` say what the report says? Compare numbers and wording with the report's line), `note` (for `no` and `in_part`: what differs, with the report's line number and the two numbers or wordings).

Also check and state in your report, with line numbers: every place where `REG`, `RAT`, `LED` or the other tool's `README.md` states a number about the three reports or about its own register (how many rows, how many items accepted, rejected, deferred) that does not agree with what you count in the files.

## Limits

- Read only the files named above and the rule files you already have. Do not read other folders of the repository, no folder named `Secrets`, no git command that changes anything, no internet. You do not need the plan or the pipeline's programs: this task is about what the reports and the register SAY, not about who is right. Do not judge whether a finding is correct.
- Write only the two deliverables (and trial files in `/tmp/claude-1000/s/201488495666/scratchpad/brief_3/`, which you create).

## Done looks like

1. Both tables exist, have the columns above, and every row has the same number of fields as its header (check by program and give the command).
2. `check_quotes_on_lines.py` was run on deliverable 1 once per report (filter the rows of one report into a trial file in your scratch folder, keep the columns) and reports every quote on its cited line; give the three commands and their summary lines. Rows that fail are corrected, not dropped.
3. Completeness check by you: every section heading of `R3` (lines that begin with `##` or `###`), every item `S-1` … `S-13` of `R2`, every numbered item of `R3` sections 8, 9 and 11, and every row or item of `R1` that the report itself calls not fully met, in part, absent or open, has at least one row in deliverable 1, or you say why it has none (for example a section that states only what holds). Give this as a short list in your report: label, number of rows.
4. Your report in the order of rule 10 of the rules for helpers: the result first (number of findings per report and per kind; number of findings by `covered`; number of register rows by `claim_faithful`; the disagreeing counts you found in the other tool's files); what you did; what you checked and how, with the commands; what you did not do or could not check; the files written.

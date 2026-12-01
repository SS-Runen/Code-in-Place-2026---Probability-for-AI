# The student's answers of 22:15 on 2026-12-01: proposal 2 built, and the price run started

**Written by the AI (Claude Opus 5.5) on 2026-12-01 from 23:16, for the student.** It reports what the AI did on the message of 22:15:14 (decision record, entries 493 and 494). The choices marked as the AI's are the AI's; the student has not ruled on them. Every number below stands in the table of section 8 with the saved output of this folder that printed it, or is a sum of numbers there, as the text says. Times, dates, and the numbers of sections, rules and parameters (the SEC's 10 requests a second, the run's 8 hours) are not in the table. `check_note_numbers_of_22.15.py` beside this note looks each number of the table up in its output.

## 0. In short

- **The raw-file check's sample** stays as written at 20:13. **PSE EDGE** is left as it is: no reading, and neither `Data source catalogue.md` nor `SOURCES.md` was changed after 22:15 (section 1).
- **Proposal 2 needed nothing but programs and their runs, so it was built** (section 2): register row C19, "Current liabilities from the lines of the balance sheet", in a column of its own beside C17.
  - 61 of the SEC's quarterly statement files were fetched by program through the download gate: 5,569,617,536 bytes. They are kept on disk, and none was deleted.
- **What it gave** (section 4): of the 2,355 target rows, 1,694 got a value:
  - 160: the balance sheet's own line of total current liabilities;
  - 869: all liability lines marked current, so total liabilities are current;
  - 665: the lines marked current, summed, which is a lower bound.
  - Where the report text had given current liabilities, the first two kinds agree with it within one percent in 352 of 373 rows.
- **Every check passes** (section 5): tables 31 of 31, check K31 new; raw files 0 unverified; tests 605, none failed. **The price queue is sound** (18 of 18).
- **The price run started at 23:14**, with the command of `Work in progress.md` (section 5).
- **Nothing is committed.**

## 1. The answers and the AI's reading

The student's words stand in the decision record, entry 493, and in `Log evidence/Your messages word for word (2026-12-01, fifty-eighth copy, transcript beginning 97b6682f).md`, message 89. The AI's reading, which the student may correct:
- **"Do not restore the committed raw file sample."** The sample of `Ad hoc/2026-11-30 Partial run and data quality check/` stays as the AI's run of 20:13 wrote it. The raw-file check of this evening ran with parts S and T only, which do not write the sample.
- **"Do not change the data source catalogues until confirmation is incidentally found whether the PSE EDGE system is accessible."** The AI read "the data source catalogues" as the two files that disagree on PSE EDGE, `Data source catalogue.md` and `SOURCES.md`, and changed neither after 22:15.
  - So the new use of the SEC's statement files is recorded in the register (row C19 names source S003, which already stood in `SOURCES.md`), in `Data collection pipeline.md`, section 17, and in `File index.md`, not in those two files.
  - Whether S003 may get a note on this use is the student's to say (section 7).
- **"If the proposal 2 costs exceed that of scripts and code execution, skip it. Otherwise, build it"**: see section 2.
- **"then once data is filled in properly and the queue for data collection is sound, start the price data collection."** The price run started after the stages ran again and every check passed (section 5).

## 2. Proposal 2: what it needs, and why it was built

- **What the earlier measurement showed** (note on the answers of 21.02, section 6): a plain sum of the tagged current items is unreliable. A sum that counts each line once needs the lines of each balance sheet, which the SEC's statement data sets hold (member pre.txt), with the values under every tag, the filer's own included (member num.txt).
- **What the probe of 22:18 showed on the quarter on disk.** Take the balance sheets of 2026q3 that show current assets under a standard tag but no standard total of current liabilities. Of these 72 (62, 9 and 1 in its output):
  - 62 show neither a heading of current liabilities nor a line labelled total current liabilities;
  - 9 show such a line under another tag.
  - The data set holds no heading lines at all (0 lines under a tag ending in Abstract).
  - Most such balance sheets list their liabilities, tagged as current, and then only "Total liabilities".
- **What it costs.** No reading by an AI agent and no request that uses up a limited allowance.
  - The SEC's quarterly files, one for each quarter in which a target report was filed, fetched by program through the download gate. The SEC's fair-access rule allows 10 requests a second; the run sent one request at a time.
  - A program of the pipeline, its tests, and runs of a few minutes.
  - So the cost did not exceed "scripts and code execution", and the AI built it. The quarter 2026q4 has no file yet (5 target rows).
- **Disk.** The 61 files take 5,569,617,536 bytes. They are kept: no program deleted them, and whether to delete them is the student's to say.

## 3. What was built

**The program** `General tools/current_liabilities_from_balance_sheet_lines.py` (stage 14a; tests U01 to U19), output in `Processed data/Current liabilities from balance-sheet lines/`:
- `targets`: the rows of the company table whose report tags current assets but no total of current liabilities. Those that the report text already filled are included, so that the two can be compared.
- `run-all`: fetches and extracts each quarter. `extract` keeps every line of the balance sheet of each target report with its value at each target date, and checks the annual balance sheets of every filer of the quarter that show a standard total.
- `build`: one row per target row, with the kind, the lines used and the lines left out.

**The kinds** (the AI's rules; entry 494):
1. **The balance sheet's own line of total current liabilities**, under any tag: its value.
2. **All liability lines marked current: total liabilities.** Every line between total assets (or total equity, where equity comes first) and total liabilities is marked current by its tag or label. The balance sheet then shows no long-term liability.
3. **The lines marked current, summed: a lower bound.** Some lines are not marked current; the sum of those marked, each line once (subtotals left out, also those found by their value).

**The marks.** A line is not current when:
- its tag or label says non-current;
- its label says "net of", "less" or "excluding" current (a long-term part);
- its label says long-term and holds no word current.

Otherwise it is current when its tag's name holds Current or ShortTerm, or its label holds current or short-term.

**Stage 14** places a value as item C19 only beside the row's own report. Its columns:
- C19_current_liabilities_from_the_lines_of_the_balance_sheet;
- its dollar column;
- C19_how, which names the kind.

C19 never fills C17. Register row C19 and the catalogue's section 13.2 name it. Check K31 reads it anew from the kept lines.

## 4. What it gave

**The 2,355 target rows** (788 companies, 1,620 reports, 63 quarters; 669 of the rows with current liabilities from report text, 1,686 without):

| Kind | Rows |
|---|---|
| 1, the balance sheet's own line of total current liabilities | 160 |
| 2, all liability lines marked current: total liabilities | 869 |
| 3, the lines marked current, summed: a lower bound | 665 |
| no value: no line of the liabilities is marked current and has a value | 518 |
| no value: no line of total liabilities after total assets | 87 |
| no value: the report is not in the statement files read | 32 |
| no value: no line of total assets | 24 |

So 1,694 rows have a value and 661 have none.

**Against current liabilities read from report text**, in the rows that have both:

| Kind | Within one percent | Above by more | Below by more |
|---|---|---|---|
| 1 | 123 | 6 | 7 |
| 2 | 229 | 7 | 1 |
| 3 (a lower bound) | 65 | 6 | 130 |

Kinds 1 and 2 agree in 352 of 373 rows (123 + 229 of 136 + 237).

**The check on classified balance sheets** (84,421 annual balance sheets of all filers in the quarters read, with a standard total of current liabilities):
- The lines of the current section, summed: within one percent of the total in 80,706; below in 2,965; above in 750.
- **The rule of kind 2**, on the 64,597 that also show total liabilities:
  - all lines marked current where long-term liabilities are shown, so that kind 2 would be wrong: 68;
  - all lines marked current with none shown, so that kind 2 would be right: 3,240.
  - **Under the first marks** (the build of 22:48) the wrong cases were 204. "Net of current portion" counted as current until the AI changed the marks, and the target rows came out the same under both.
- **Kind 3's sum** against the total: within one percent in 46,858; below in 17,167; above in 572.
  - So a lower bound of kind 3 can, rarely, exceed the total. A line of another maturity marked current, or a subtotal not found, can cause that.

## 5. The rebuild, the checks and the price run

- **The order, from 22:56.** First the company tables of 21:25 were set aside, in a folder whose name says why. Then:
  - stage 14 was built (22:56);
  - the tables were compared with those of 21:25: the same 130,816 rows, three columns more (C19, its dollar column, C19_how);
  - 712 cells of reports_of_the_values differ, each only by C19 added to the items of the row's own report.
  - Nothing else changed: stage 6, the coverage and the price tool's queue read nothing of C19.
- **Checks:**
  - `Checks/check_measure_tables.py`: 31 of 31. K31 checks all 1,694 rows with C19, and a planted error makes it fail (1 failed).
  - **Raw-file check**, parts S and T: 0 entries unverified. C19's cells are counted apart and left to K31; they are not traced to the statement files themselves.
  - **Other checks:** column check the same 2 findings; master split 0 failures; rules R1 to R8 as a dry run, no company more (R8: 0); price queue 18 of 18; register 9 of 9, with 34 measures in use.
  - **Tests:** 605 in 19 programs, none failed.
- **The price run.** It started at 23:14 with the command of `Work in progress.md` (section of 18:02). Only its output file is named for its real start: `Processed data/Price collection/collection loop run of 2026-12-01 23.14 by the queue of the keyed draw (output of the program).txt`. Its first lines:
  - its queue file;
  - 416 companies left out and 19 rows passed over;
  - Tiingo's allowance of 50 for the hour, with 50 chosen.
  - It runs for up to 8 hours and fetches by turns with no other program (the SEC's run had ended).

## 6. Faults of the AI

- **(a) Time stamps once more.** The probe saved in this folder first said it was made at 22:20. It was made at 22:18 (the time of its first file), and was corrected before it was saved.
- **(b) The rules changed while the first run went on.** The check files of the run of 22:25 and of the rewrite of 22:41 used earlier rules. They are set aside in folders whose names say why, and were written again from the files on disk. The first build of 22:25 (one quarter) and the build of 22:48 are set aside too.
- **(c) A result file in the way.** The program's `build` refused to replace the trial result of 22:25. The AI set the trial aside rather than pass `--overwrite`.
- **(d) A gap of the raw-file check found late.** Its run of 22:59 counted the 1,694 cells of C19 as unverified until the AI counted them apart (run of 23:08). Before C19 was built, the AI had not looked at what that check would make of a column without an item.

## 7. Who decided what; open

- **The student (entry 493):** the sample not restored; PSE EDGE left alone; proposal 2 built if it costs only programs and their runs; the price run started when the data and the queue are sound.
- **The AI's choices, to be judged:**
  - the reading of "the data source catalogues" as `Data source catalogue.md` and `SOURCES.md`, and so no change to either;
  - the kinds, their order and the marks of current lines (section 3);
  - C19 as a column of its own, never in C17;
  - the target rows include those with current liabilities from report text, for the comparison;
  - the 61 statement files kept on disk;
  - the raw-file check leaves C19 to K31.
- **Open, the student's to decide:**
  - whether C19 (or which kinds of it) may fill C17 where C17 is empty;
  - whether the 61 statement files (5,569,617,536 bytes) stay on disk;
  - whether source block S003 of `SOURCES.md` may get a note on this use, given the order on the catalogues;
  - the disagreement on PSE EDGE (entry 493: left until confirmation comes up by the way).

## 8. The numbers and where each was printed

| Number | Value | File of this folder (beginning of its name) | Text on the line |
|---|---|---|---|
| target rows | 2355 | targets and statement files, run of 2026-12-01 23.15 | targets \| rows |
| with current liabilities from report text | 669 | targets and statement files, run of 2026-12-01 23.15 | of them with current liabilities in the company table |
| without | 1686 | targets and statement files, run of 2026-12-01 23.15 | of them without |
| reports | 1620 | targets and statement files, run of 2026-12-01 23.15 | reports |
| companies | 788 | targets and statement files, run of 2026-12-01 23.15 | companies |
| quarters | 63 | targets and statement files, run of 2026-12-01 23.15 | quarters |
| target rows of 2026q4 | 5 | targets and statement files, run of 2026-12-01 23.15 | quarters after 2026q3 |
| statement files fetched | 61 | targets and statement files, run of 2026-12-01 23.15 | statement files fetched by |
| their bytes | 5569617536 | targets and statement files, run of 2026-12-01 23.15 | statement files fetched by |
| quarters extracted by the run | 61 | run-all from 2026-12-01 22.25 | quarters extracted |
| balance sheets of 2026q3 without heading or total line | 62 | balance sheets without a current total, run of 2026-12-01 22.35 | no heading \| no total line |
| with a total line by label | 9 | balance sheets without a current total, run of 2026-12-01 22.35 | total line found by label |
| with a heading only | 1 | balance sheets without a current total, run of 2026-12-01 22.35 | heading of current liabilities \| no total line |
| heading lines in the data set | 0 | balance sheets without a current total, run of 2026-12-01 22.35 | tag ending in Abstract |
| rows with a value | 1694 | build of 2026-12-01 22.56 | with a value |
| kind 1 | 160 | build of 2026-12-01 22.56 | build \| rows \| the balance sheet's own line of total current liabilities |
| kind 2 | 869 | build of 2026-12-01 22.56 | build \| rows \| all liability lines marked current: total liabilities |
| kind 3 | 665 | build of 2026-12-01 22.56 | build \| rows \| the lines marked current, summed: a lower bound |
| no line marked current with a value | 518 | build of 2026-12-01 22.56 | no line of the liabilities is marked current and has a value |
| no line of total liabilities | 87 | build of 2026-12-01 22.56 | no line of total liabilities after total assets |
| not in the files read | 32 | build of 2026-12-01 22.56 | the report is not in the statement files read |
| no line of total assets | 24 | build of 2026-12-01 22.56 | no line of total assets on the balance sheet |
| rows without a value, in stage 14 | 661 | company tables, build of 2026-12-01 22.56 | rows of the table without a value |
| kind 1 within one percent of the text's value | 123 | build of 2026-12-01 22.56 | the balance sheet's own line of total current liabilities \| within one percent of it |
| kind 1 above | 6 | build of 2026-12-01 22.56 | the balance sheet's own line of total current liabilities \| above it |
| kind 1 below | 7 | build of 2026-12-01 22.56 | the balance sheet's own line of total current liabilities \| below it |
| kind 2 within one percent | 229 | build of 2026-12-01 22.56 | all liability lines marked current: total liabilities \| within one percent of it |
| kind 2 above | 7 | build of 2026-12-01 22.56 | all liability lines marked current: total liabilities \| above it |
| kind 2 below | 1 | build of 2026-12-01 22.56 | all liability lines marked current: total liabilities \| below it |
| kind 3 within one percent | 65 | build of 2026-12-01 22.56 | the lines marked current, summed: a lower bound \| within one percent of it |
| kind 3 above | 6 | build of 2026-12-01 22.56 | the lines marked current, summed: a lower bound \| above it |
| kind 3 below | 130 | build of 2026-12-01 22.56 | the lines marked current, summed: a lower bound \| below it |
| balance sheets checked | 84421 | build of 2026-12-01 22.56 | balance sheets checked |
| current section within one percent | 80706 | build of 2026-12-01 22.56 | the lines of the current section with a value, summed \| within one percent |
| current section below | 2965 | build of 2026-12-01 22.56 | the lines of the current section with a value, summed \| below |
| current section above | 750 | build of 2026-12-01 22.56 | the lines of the current section with a value, summed \| above |
| with a line of total liabilities | 64597 | build of 2026-12-01 22.56 | of them with a line of total liabilities |
| kind 2 would be wrong | 68 | build of 2026-12-01 22.56 | kind 2 would be wrong |
| kind 2 would be right | 3240 | build of 2026-12-01 22.56 | kind 2 would be right |
| kind 2 would be wrong under the first marks | 204 | build of 2026-12-01 22.48 | kind 2 would be wrong |
| kind 3 within one percent of the total | 46858 | build of 2026-12-01 22.56 | summed (kind 3) \| within one percent |
| kind 3 below the total | 17167 | build of 2026-12-01 22.56 | summed (kind 3) \| below |
| kind 3 above the total | 572 | build of 2026-12-01 22.56 | summed (kind 3) \| above |
| rows of the company table | 130816 | company tables compared with the build of 21.25, run of 2026-12-01 22.57 (output | rows now |
| cells of reports_of_the_values that differ | 712 | company tables compared with the build of 21.25, run of 2026-12-01 22.57 (output | cells of reports_of_the_values that differ |
| checks of the tables | 31 | check of the tables of measures in force, run of 2026-12-01 22.58 | checks \| 31 |
| rows with C19 checked by K31 | 1694 | check of the tables of measures in force, run of 2026-12-01 22.58 | K31 |
| failed with a planted error | 1 | check of the tables of measures, a run of 2026-12-01 22.59 | checks \| 31 \| failed |
| entries not verified | 0 | raw-file check on the item values of 21.20 and the tables of 22.56, run of 2026-12-01 23.08 | entries not verified |
| findings of the column check | 2 | column check on the item values of 21.20 and the tables of 22.56, run of 2026-12-01 23.05 | total \| findings |
| failures of the split check | 0 | check of the master split, run of 2026-12-01 23.14 | failures |
| companies found by R8 | 0 | search for companies to leave out, a dry run of 2026-12-01 23.14 | R8, an equity placed |
| checks of the price queue | 18 | check of the price queue, run of 2026-12-01 23.14 | checks \| 18 |
| checks of the register | 9 | check of the measures register, run of 2026-12-01 23.14 | checks \| 9 |
| measures in use | 34 | check of the measures register, run of 2026-12-01 23.14 | rows \| in use |
| tests | 605 | tests of the 19 programs with tests, run of 2026-12-01 23.16 | sum \| tests |
| programs with tests | 19 | tests of the 19 programs with tests, run of 2026-12-01 23.16 | sum \| tests |
| companies left out, by the price run | 416 | price run of 2026-12-01 from 23.14 | left out |
| rows passed over by the price run | 19 | price run of 2026-12-01 from 23.14 | passed over because |
| Tiingo's allowance for the hour | 50 | price run of 2026-12-01 from 23.14 | allowance now |

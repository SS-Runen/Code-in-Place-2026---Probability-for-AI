# 2. The defects of my three reports of 2026-12-11: were they legitimate, and are they resolved (interim register, report of the AI)

> **Superseded.** Note added by the AI on 2026-12-14 13:28:09 +0800: this interim register judged commit 4605ade at 08:57 on 2026-12-14. It is kept unchanged below as the record of what log entry 183 describes. Most of its column "Resolved?" is out of date. The final register is file 4 of this folder (state of commit 098ce9c).

Written by the AI (Claude Fable 5.2, main conversation, effort max) on 2026-12-14 at the student's order of 07:57:23 +0800 (log entry 182). It is a report of mine, not a project record: untracked, never added to git unless the student orders it by name. No file of the project folder was changed for it (the log only, through the log tool).

**This register is interim.** The student's usage limit was reached while I was writing it. Every verdict below rests on a check that was run and whose output is on disk; what was not finished is listed in section 8. The stage map (what is done) is file 1 of this folder.

## 1. How a verdict was reached

- **Legitimate** means: I reproduced the defect on the state of the files in which I found it, and where it is an equation or a claim about a simulation, a second calculation confirmed it. **Resolved** means: a test, a calculation or a search shows it absent from the current files. A defect that cannot be shown absent is not called resolved.
- **The two states compared.** "Old" is the pipeline's programs at commit 5572673 (what my reports looked at). "Current" is commit 4605ade (HEAD on 2026-12-14; not pushed, by this checkout's record). Both were copied to a scratch folder and probed by the same programs.
- **The plan file is unchanged**: 822 lines, SHA-256 beginning `b014716a22c71dca`, last changed in commit 3d476af (2026-12-11 00:03:04). So every finding about the plan's text is still in the plan, word for word. I printed the lines 1, 3, 33, 195, 213, 242, 350, 351, 352, 354, 362 and 792 today to confirm.
- **Programs** (`tools/`, written by two `program-writer` helpers; their tests rerun by me under Python 3.14.10: 28, 42 and 57 tests pass): `replay_against_references.py`, `defect_probes_of_the_code.py`, `defect_probes_of_the_data.py`. I reran both probe programs on both states; my output is identical byte for byte to the helpers' saved output, except 4 lines that depend on random hash seeds.
- **Replays.** Of the 29 saved outputs of 2026-12-11 (as archived in commit aa7bfba), 28 have a command that the helper `data-analyst` reconstructed, in 35 labelled runs. I compared all 35 new outputs with the saved ones by `cmp`: 35 of 35 are identical byte for byte on the old pipeline. One saved output (the replay of the deflation audit function) has no recorded command; the data probe `deflation-tier2` covers it instead.
- **Blind second derivation** (`blind-checker`): 77 answers to seven problems, compared by me with my reports and saved outputs. All agree at the decimals my reports print. The brief was not fully blind in two places: problem 2 named the authors and year that another part of it asked for, and problem 5 listed four month counts that are answers of problem 7.
- **Other seeds** (all SIMULATED): the simulated claims were run again at seeds 20261214 and 777.

## 2. Result in short

| Verdict on "resolved" | Findings |
| :- | :- |
| Shown absent from the current programs | 5.9 Defect 1 (but see section 3), 5.9 Defect 2, 5.14 Finding 1 (the constants), S-4 (the constant) |
| Resolved as a function that no program calls yet | 5.3 Finding 2 (exact comparison), S-6 and 5.11 (realized weights) |
| Resolved in part | S-2, S-3, S-4 (the count), 5.14 Finding 2, Report 1 place 30 |
| Cannot be undone (a past event) | S-1, and the overwritten record of S-3 |
| Still present; a written requirement only | S-9, S-10 (two flags), S-12, S-13, 5.6 (rerun with real standard errors), C-X01, D-X04, D-X05 |
| Still present in the plan text (the plan is unchanged) | S-8, the three slips of section 6, `n_eff` (B-X07), the seven rows of Report 1, 5.12, the digits of line 213 |
| The student's decision, none recorded in the log | D-01 to D-09 (no Student entry after entry 173 names the seed or any of them) |
| Not resolved, and worse than recorded | S-11 (section 3 and 4) |
| Was a note or a consequence, not a defect | 5.2, 5.4, 5.5, 5.7, 5.8, the M2 point of S-10 |
| Not legitimate: my own mistake | 5.13 (search gap), "all 345", "in the log only" (section 6) |

Every finding that I tested was reproduced, except those three mistakes of mine.

## 3. A new defect that the fix of 5.9 introduced

The current `select_winner_cheapest_within_50pct_bound` (`core/scoring.py`, lines 226 and 243 to 245) builds a Python `set` of company names and sums the weighted scores in the order of that set. The order of a set of strings changes from one process to the next. The old function summed in the order of the dictionary it was given.

- **Under Python 3.10.12** (the version of all nine run records): one and the same SIMULATED input gave 20 different outputs in 20 fresh processes (scores differ by up to 10 units in the last place). In a search over 100 SIMULATED inputs with scores between −3 and 0, in which two candidates tie exactly by construction, two processes disagreed about a score in 100 of 100 inputs and about the winner in 97 of 100. The old function: 1 output, 0 disagreements. I confirmed it with code of my own: 12 processes, 12 different outputs.
- **Under Python 3.14.10**: 1 output in 20 processes, 0 disagreements for such inputs; 95 of 100 only for ill-conditioned inputs made to cancel. The cause is that `sum` of floats is plain left-to-right in 3.10 and compensated in 3.14.
- This breaks plan line 651 (nothing may depend on set order). No tracked file sorts that set or fixes the hash seed. No scoring has run yet, so no result is affected so far.

## 4. Register

### 4.1 Report 2 (survey of Stage 3)

| Finding | Legitimate? | Resolved? |
| :- | :- | :- |
| S-1: a Stage 3 run ended with an error and left no run record | Yes: reproduced by executing the modules of commit ff53bed (TypeError on an argument name) | Cannot be undone. The nine run record files on disk hold no record of that run |
| S-2: a run record named a commit although the program had edits not yet committed | Yes: reproduced the same way | In part. `run_record_v2` has a flag for a changed working tree. Probe: it is true for a changed tracked file anywhere in the repository, and false for an untracked pipeline file. Program files are not hashed |
| S-3: the fetch run record was overwritten | Yes: `fetch_batch_1_run_record.json` still says 0 requests sent; the download index has 165 Stage 3 rows | In part. A `history/` folder now keeps copies (2 files, both of `verify-pipeline`). The record of the run with 165 requests cannot be restored |
| S-4: `locked_test_companies_touched` was the constant 0 | Yes: 1 such source line in the old program | The constant is gone and a count exists. Limits (SIMULATED probe): a file under a test-side company's second symbol, or under a symbol in no row, is counted as unknown and raises no error; the count runs after the fetch. Real folders: 8 Taiwan and 9 US companies, 0 test-side, 0 unknown |
| S-5: the seed 20261211 is in no entry of the student | Yes: 0 Student entries name it (searched today) | No: decision D-01 |
| S-6: the recorded weights assume every drawn company has data | Yes: in 375 of 375 sample rows the weight is R/n; 17 companies have data; factors 3.75, 30 and 5; largest over smallest 8.0; 20 of 26 strata without data | A function for realized weights exists and equals R/f (largest difference 0.0). Only the verifier and tests call it. The sample file is unchanged |
| S-7: what the batch as drawn can detect | Yes: blind check, 8 of 8 values equal at 4 decimals | Not a fault of code: the limits are written in the methodology document, section 4 |
| S-8: Gate 1 changed the design; the plan file did not | Yes | No: the plan is unchanged; D-08 |
| S-9: exchange group and filer status are those of 2026 | Yes. Filer status measured: 81 of 5,616 companies (1.44%) differ at 2018-12 and 85 of 7,018 (1.21%) at 2022-12, with the older filing files included; 2,452 of 8,068 companies have no status at 2018-12 | No: the lock columns are unchanged; a written requirement for `align-entries` only. The other tool's 1.53% and 1.31% read recent filings only |
| S-10: three calendar events | Two yes (TWSE limit of October 2008; lease accounting). The M2 point was a note: the H.6 change of 2026-07-28 was applied back to the start of each series, so the fetched series has no step | Two flags are named in the methodology document only; no program holds `twse_oct2008` or `asc842_adopted_fy` |
| S-11: every run used the system Python 3.10.12 | Yes: 9 of 9 run records | No. The other tool's "verified parity" does not hold: its snapshot check says yes under 3.10.12 and NO under 3.14.10 (372 numeric leaves differ, largest 2.84e-13), and section 3 above |
| S-12: prices not adjusted for splits and dividends consistently | Yes: 156 dividend months in 2,140 US monthly rows; the ratio close to adjusted close changes in exactly those 156 months; 8 rows after 2026-11 | No: a written contract only. New: 1 of 6 US split events does not fit the direct reading of the split factor |
| S-13: no rule for highest price = lowest price | Yes as a gap; 0 of 3,568 rows on disk have it | No: D-05 |

### 4.2 Report 3 (claims that rest on numbers)

| Finding | Legitimate? | Resolved? |
| :- | :- | :- |
| 5.1 periods per horizon; the 61-month example on plan line 33 | Yes: blind check equal in all 12 cells | Limits documented; the slip is still on line 33 |
| 5.3 Finding 1: the number of primary tests is fixed nowhere | Yes: `m_primary` stands only in the plan, the draft and the frozen file, without a value | No: D-02 |
| 5.3 Finding 2: comparing with floats misjudges 80 of 5,340 (tests, rank) pairs | Yes: 80 of 5,340 reproduced | `evaluate_bh_fdr_exact` exists: 0 wrong in 553 pairs (all 80 among them); 8,000 SIMULATED families, 0 differences from an exact reference. No program calls it yet |
| 5.3 Finding 3: the 10% rule under dependence | Yes: blind check 28.29%, 33.81%, 55.50%; 7,992 copies against 1,439 | No: D-03 |
| 5.6 coverage 0.8870 at the batch as drawn (SIMULATED) | Yes: 0.8891 and 0.8893 at two other seeds (simulation standard error 0.0016) | The rerun with real standard errors is a written requirement; no gains exist yet |
| 5.7 "68.4%"; 5.8 "about 6x" (SIMULATED) | Yes: 0.687 and 0.690 at two other seeds (saved: 0.691); 5.5 to 6.8 times | Notes on digits; the plan is unchanged |
| 5.9 Defect 1: differing company sets were accepted | Yes: the old function accepted 500 of 500 subset cases and 500 of 500 overlap cases (SIMULATED) | Absent: the current function refused 2,000 of 2,000. See section 3 |
| 5.9 Defect 2: tie order and families ignored | Yes: old differs from the reference in the winner in 326 of 3,000 SIMULATED cases | Absent: 0 of 3,000, when the number of families is passed |
| 5.9 the lean toward the cheaper model | Yes: 0.7500, 0.5693, 0.3724, 0.0925, 0.0100 by blind check and at two seeds | D-04 |
| 5.10 the density for w | Yes: 0.0044, 0.0223, 0.0458 by blind check | D-05 |
| 5.11 training share; two meanings of `n_eff` | Yes: 0.797546 to 0.801724; 0 of 26 strata deviate | The methodology document says which meaning; the frozen file does not |
| 5.12 very complete stratum | Yes: 3,299 by the frozen rule; 145 or 420 by the plan's wording | Plan unchanged; the frozen rule governs |
| 5.14 Finding 1: four results were the literal 0.0 | Yes: 4 code lines in the old program | The values are computed now and labelled; the benchmark still compares the method with itself |
| 5.14 Finding 2: the frozen "0.59%-0.83%" | Yes: 16 currencies, 0.3773 to 2.1455, median 0.7368 | The methodology document is corrected; line 93 of the frozen file is not; Taiwan is unmeasured: D-06 |
| 5.17 numbers in no saved output | Yes: 345 strong numbers, 285 inside an inventory quotation, 60 not | My sentence "all 345" was false (section 6) |
| 5.18 plan line 213 holds the digits of one simulated world | Yes: replay identical byte for byte; at seed 20261214 the plan's digits again lie between the 39th and 58th percentile of 1,000 worlds | D-09 |

### 4.3 Report 1 and section 6 of Report 3

The seven rows not fully met, the three slips (lines 33, 350, 354) and the double use of `n_eff` (lines 351, 362) are all still in the plan, because the plan is unchanged. For place 30, new run records now state the two Python flags. The four pairs I left open (C-X01, D-X04, D-X05, D-X06) are still open.

## 5. Where the other tool's record of its review is wrong or incomplete

- Its README speaks of a 53-row register; the register has 35 rows. Row R2-S10 has 10 of 12 fields and no verdict.
- "Verified parity" between Python versions (R2-S11) is too strong (section 4.1, S-11).
- It has no row of its own for 5.4, 5.13, 5.15, 5.16, 5.17 and S-8.
- The helper's comparison found its statement of my findings faithful in 32 of 35 rows and in part in 3.
- It was right that my "all 345" was false.

## 6. My own mistakes

1. Report 3: "all 345 strong numbers lie inside a quotation of the inventory". False: 285 of 345.
2. Report 1: "The approval is in the log (entry 149) only." False when written: the plan folder's README and the catalog said so since commit 1046694.
3. Report 3, 5.13: "I did not find its derivation." It stood in the Gate 1 report, line 96, since commit a6baceb, before my entry. A search gap of mine.
4. Today: one `find` command excluded `Secrets` by a path test instead of `-prune`, so the folder's entry names were walked. Nothing was printed, opened or read. This breaks the letter of the rule on that folder.
5. Today: the blind brief was not blind in the two places named in section 1.

## 7. Decisions that are the student's (I choose none)

D-01 the seed; D-02 the list of primary tests; D-03 dependence; D-04 the lean; D-05 the density for w and the case highest = lowest; D-06 Taiwan's deflation tier; D-07 the 2025 base and the closed months; D-08 the plan file; D-09 line 213. New today: which Python version runs the pipeline; how the set order in the winner function is fixed (sorted keys, or an exact sum); a rule for ticker symbols used by two companies (13 US symbols; file 1).

## 8. What was not finished or not checked

- The final reports of the helpers `many-files-reader` and `data-analyst` had not arrived. Of their files I checked: all 212 quotations of the inventory stand on the lines they cite (by program); the 35 replays by `cmp`; the 21 cut references are whole-line blocks of their saved files. Not checked: the helper's mapping of my 212 findings to the other tool's rows, its table at three seeds, its four program files inside `outputs/`.
- This register was not compared row by row with the 212-row inventory, so a finding may be missing here.
- File 1 was not extended with section 3 above; no README of this folder was written.
- The blind checker's own cross-checks were not rerun. Why one split event differs was not examined. Nothing on the test side beyond counts was read.

## 9. Who did what

Copied from the record of helper calls: `program-writer` twice (started on claude-fable-5-2, effort at the end high); `blind-checker` (claude-fable-5-2, max); `many-files-reader` (started on claude-sonnet-5-5) and `data-analyst` (started on claude-fable-5-2), for which the record had no line `stopped` when this was written. The judgements, the reading of the code and the comparisons are the main conversation's.

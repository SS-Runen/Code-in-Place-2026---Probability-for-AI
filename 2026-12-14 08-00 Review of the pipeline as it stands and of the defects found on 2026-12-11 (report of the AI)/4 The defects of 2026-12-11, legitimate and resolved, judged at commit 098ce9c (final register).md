# 4. The defects of my three reports of 2026-12-11: were they legitimate, and are they resolved (final register, judged at commit 098ce9c; report of the AI)

Written by the AI (Claude Fable 5.2, main conversation, effort max) on 2026-12-14 at the student's orders of 07:57:23 +0800 (log entry 182) and of 12:50:23 +0800. It is a report of mine, not a project record: untracked, never added to git unless the student orders it by name. No file of the project folder was changed for it (the log only, through the log tool). It replaces file 2 of this folder, the interim register of 08:57, which judged commit 4605ade and is out of date in most of its "resolved" column. The stage map is file 3.

## 1. How a verdict was reached

- **Legitimate** means: I reproduced the defect on the state of the files in which I found it (commit 5572673), and where it is an equation or a claim about a simulation, a second calculation confirmed it. That part was done in the morning and is unchanged: 35 of 35 replays of my saved outputs identical byte for byte; a blind second derivation with 77 answers that all agree; the simulated claims run again at two other seeds.
- **Resolved** means: a test, a calculation or a search that I ran shows the defect absent from the current files. A defect that cannot be shown absent is not called resolved. Where the defect was a missing decision, "resolved" means that an entry of the student in the log decides it, and I name the entry.
- **The state judged:** the programs, plan and catalog of commit 098ce9c (2026-12-14 13:08:16 +0800; pushed at 13:24:08 by this checkout's record, not by me); the data files on disk between 13:08 and 13:30; the log up to entry 194. The commit was copied to a scratch folder and every command that writes was run there. What happened after that state is in section 9.
- **The other tool's fixes are treated as claims.** Each one below was tested by a program of mine or read in the code; the table says which.
- **Checks of today on commit 098ce9c** (outputs in `outputs/`; SIMULATED where the file name says so):
  1. My code probes and data probes, run again (both exit code 0).
  2. The winner function's determinism in 20 fresh processes, under Python 3.14.10 and under 3.10.12.
  3. The pipeline's own 45 tests (pass under 3.14.10; under 3.10.12, 42 pass and 3 are skipped), `verify-pipeline` (14 of 14), the catalog check (110 and 110), the three refusing stubs.
  4. **A replay of `align-entries`** from the committed programs with the project mounted read-only: 6 of 6 output files identical byte for byte to those on disk.
  5. **Planted-file tests of the lock guard**: a SIMULATED file named for a test-side Taiwan company, and one named for a symbol in no row, were put into a scratch copy of the price folder; `align-entries` and `fetch-batch-1` were run against each.
  6. The other tool's read-only snapshot check in the project folder: it answers yes under Python 3.14.10 and under 3.10.12.
  7. Probes of the aligned tables by a helper's program, checked by me before use (section 5).
  8. After the state judged: a replay of the first evaluation run and a first look at its output files with a program of mine (section 9).

## 2. Result in short

| Verdict at commit 098ce9c | Findings |
| :- | :- |
| **Shown absent** by a test or probe of mine | 5.9 Defect 1; 5.9 Defect 2; the set-order defect that the first fix of 5.9 had introduced; S-4 (the constant, the count and the missing guard); 5.14 Finding 1; S-11 (as far as outputs can show it); S-12, S-13 (months after 2026-11), S-9 (filer status), S-10 (the two flags): see section 5 |
| **Resolved by a decision of the student** in the log | S-5 = D-01 (entry 186); 5.3 Finding 3 = D-03 (186, 191); the lean of 5.9 = D-04 (186); 5.10 and the case w = 0 of S-13 = D-05 (191); 5.14 Finding 2 = D-06 (186); D-07 (186); S-8 = D-08 (the plan was updated by order of entry 184); 5.18 = D-09 (189); the reused symbols = D-10 (186); the Python version of S-11 (184) |
| **Mended in the plan's text**, and the new numbers checked | Lines 1 and 3 (in force), 33 (the 61-month example), 213 (the simulated digits), 242 ("every"), 350 (the very complete stratum), 351 and 362 (two meanings of `n_eff`), 354 (the shares), 793 (Python flags) |
| **Resolved in part** | S-2, S-3, S-6 with 5.11, S-9 (the exchange group), 5.3 Finding 2, 5.6, and the run records in general (section 4.4) |
| **Cannot be undone** (a past event) | S-1; the overwritten record of S-3 |
| **Still in the text, wording only** | Items i, j, t, nn, qq of Report 1; the pairs D-X04, D-X05, D-X06 of Report 3; line 93 of the frozen parameter file (a frozen file is not edited) |
| **Open at the state judged** | 5.3 Finding 1 = D-02. The student decided it at 13:22:47 (entry 195), after that state (section 9) |
| **New today, found by the probes** (not in the reports of 2026-12-11) | 3 Taiwan companies with price files have no entry, and the run's summary counts them as aligned; 189 raw rows are skipped without a counter; the Taiwan anchor is an average price and the US anchor a closing price, recorded in no decision (all three: section 5). After the state judged: the first evaluation results do not carry the label that the plan asks for below an effective number of 30 companies (section 9) |
| Was a note or a consequence, not a defect | 5.2, 5.4, 5.5, 5.7, 5.8, S-7, the M2 point of S-10 |
| **Not legitimate: my own mistake** | 5.13 (a search gap), "all 345", "in the log only" (section 7) |

Every finding that I tested in the morning was reproduced, except those three mistakes of mine. Of the defects in programs, none that I could test is still present at commit 098ce9c; what remains is listed under "resolved in part" and in section 6.

## 3. The set-order defect of my interim register is gone

My interim register (its section 3) reported that the first fix of 5.9 summed scores in the order of a Python set, so that under Python 3.10.12 one input gave 20 different outputs in 20 processes. At commit 098ce9c the function sorts the company names and sums with `math.fsum`, which does not depend on order. Measured today on SIMULATED inputs, under Python 3.14.10 and under 3.10.12 alike: 1 distinct output in 20 processes; and in the search for disagreements between 8 processes, 0 of 100 inputs with scores between −3 and 0 and 0 of 100 inputs with scores built to cancel showed a differing score, a differing highest model or a differing winner. (At the interim state: a differing score in 100 of 100 inputs of the first kind under 3.10.12, and in 95 of 100 inputs of the second kind under 3.14.10.)

## 4. Register

### 4.1 Report 2 (survey of Stage 3)

| Finding | Legitimate? | At commit 098ce9c |
| :- | :- | :- |
| S-1: a Stage 3 run ended with an error and left no run record | Yes: reproduced by executing the modules of commit ff53bed | **Cannot be undone.** In general a run that ends with an error still leaves no record: in my planted-file tests, 4 of 4 refused runs wrote none (the fifth, the control run, wrote one) |
| S-2: a run record named a commit although the program had edits not yet committed | Yes | **In part.** A record now lists untracked pipeline programs and carries one hash over all `.py` files of the pipeline (the real record of `align-entries` holds both). The flag `git_working_tree_dirty` itself stays False when the only change is an untracked pipeline file (my probe) |
| S-3: the fetch run record was overwritten | Yes | **In part.** Every run now also writes a copy into `history/` (23 files when I listed them; the three fetch runs of today are there with 228, 1,549 and 46 requests, which is the 1,823 rows that the download index has for 2026-12-14). The record of the run of 2026-12-11 with 165 requests cannot be restored |
| S-4: `locked_test_companies_touched` was the constant 0 | Yes | **Shown absent.** The constant is gone; the count reads every listed symbol; and a guard refuses. Planted-file tests: with a file of a test-side company, and with a file of a symbol in no row, `align-entries` and `fetch-batch-1` each stopped with `LockViolationError`, wrote no output file, and the control run without a planted file gave the 6 files identical to those on disk. Real folders: 0 test-side companies, 0 unknown symbols |
| S-5: the seed 20261211 is in no entry of the student | Yes | **Decided:** D-01, entry 186 |
| S-6: the recorded weights assume every drawn company has data | Yes | **In part.** The function for realized weights is now called by the evaluation program (4 places), which has not run on data. With today's data: 9 of 26 strata have companies with price files; the function's weights equal my own computation (largest difference 0.0). New: file 3, observation 1 (Taiwan's delisted stratum), and section 5 (3 of its 30 companies with files have no entry) |
| S-7: what the batch as drawn can detect | Yes (blind check) | Not a fault of code; the limits are written down |
| S-8: Gate 1 changed the design; the plan file did not | Yes | **Resolved:** the plan was updated in place (853 lines; lines 350 to 354 state the locked rules; section 20 records the decisions) |
| S-9: exchange group and filer status are those of 2026 | Yes: 81 of 5,616 companies (1.44%) differ at 2018-12 and 85 of 7,018 (1.21%) at 2022-12 (measured again today, same numbers) | **Filer status: resolved in `align-entries`**, which reads the status from filings up to each cutoff, recent and archived (section 5). **Exchange group: unchanged**; the program takes it from the entity master, which holds the listing of 2026 |
| S-10: three calendar events | Two yes; the M2 point was a note | **Resolved:** both flags are columns of the aligned tables (section 5) |
| S-11: every run used the system Python 3.10.12 | Yes: 9 of 9 run records then | **Decided** (entry 184: Python 3.14.X only) **and shown as far as outputs go:** the snapshot check answers yes under both versions (in the morning it answered NO under 3.14.10); the locks and draws of 2026-12-11, made under 3.10.12, are rebuilt under 3.14.10 with 0 differences. Of today's runs one was still under 3.10.12: the first fetch run (228 requests, 09:40:10); downloaded files do not depend on the Python version |
| S-12: prices not adjusted for splits and dividends consistently | Yes | **Resolved in `align-entries`:** see section 5 |
| S-13: no rule for highest price = lowest price | Yes as a gap | **Decided:** D-05, entry 191 (a probability for w = 0). The case occurs: 13 of 24,661 observed rows have w = 0 (section 5). Months after 2026-11 are dropped and counted (16) |

### 4.2 Report 3 (claims that rest on numbers)

| Finding | Legitimate? | At commit 098ce9c |
| :- | :- | :- |
| 5.1 periods per horizon; the example on plan line 33 | Yes | **Mended:** line 33 now says that 2010-11 to 2015-12 spans 61 months and that the 60-month end is 2015-11 (correct) |
| 5.3 Finding 1: the number of primary tests is fixed nowhere | Yes | **Open at this state** (D-02). The evaluation program refuses to run without it (I ran it: exit code 2). Decided later: section 9 |
| 5.3 Finding 2: comparing with floats misjudges 80 of 5,340 pairs | Yes | **In part.** The exact function is now called for the primary and the diagnostic verdict (`stage3_evaluate.py`, lines 1822, 1825, 2220, 2225). Two secondary verdicts compare a float p-value with a bar (lines 1876 and 1905). With the placebo counts of the later decision D-02 (200 copies in the first step, 2,200 in all) neither bar can be met exactly, so there the float comparison and the exact one agree (my arithmetic: a p-value is then k ÷ 201 or k ÷ 2,201 for a whole number k; 201 and 2,201 are odd, so no k makes it equal to 0.05 or to 0.10 divided by a whole number of tests) |
| 5.3 Finding 3: the 10% rule under dependence | Yes | **Decided:** D-03 (entries 186 and 191: Benjamini-Hochberg at 10% decides, Benjamini-Yekutieli is reported beside it) |
| 5.6 coverage 0.8870 at the batch as drawn (SIMULATED) | Yes | **In part:** a function for the rerun with real standard errors exists (`verify_g1_23_coverage_on_ses`); it has not run, because no gains exist yet |
| 5.7 "68.4%"; 5.8 "about 6x" (SIMULATED) | Yes, as notes on digits | **Mended:** line 351 now gives 5.5 to 6.8 times across seeds, which is what my runs at three seeds gave |
| 5.9 Defect 1: differing company sets were accepted | Yes: 500 of 500 and 500 of 500 accepted then | **Shown absent:** 2,000 of 2,000 SIMULATED cases with differing sets are refused; 500 of 500 cases with the same set in another dictionary order give the same result as in sorted order |
| 5.9 Defect 2: tie order and families ignored | Yes: 326 of 3,000 then | **Shown absent:** 0 of 3,000 SIMULATED cases differ from an exact reference (618 of them exact ties) |
| 5.9 the lean toward the cheaper model | Yes | **Decided:** D-04 (entry 186: the 50% band stays) |
| 5.10 the density for w | Yes | **Decided:** D-05 (entry 191). The program's formulas for it are correct as I read them (lines 223 to 343): a Normal density for m, a probability p0 for w = 0, and for w > 0 the log-normal density with its 1 ÷ w term, times 1 − p0. See file 3, observations 6 and 7 |
| 5.11 training share; two meanings of `n_eff` | Yes | **Mended:** lines 351 and 362 now name which meaning each uses |
| 5.12 very complete stratum | Yes | **Mended:** line 350 states the frozen rule (3,299 companies, 28.24% of 11,681; correct) |
| 5.14 Finding 1: four results were the literal 0.0 | Yes | **Shown absent** (since commit 4605ade). Not looked at again today beyond the snapshot check |
| 5.14 Finding 2: the frozen "0.59%-0.83%" | Yes: 16 currencies, 0.3773 to 2.1455, median 0.7368 (same today) | **Decided:** D-06 (entry 186). The plan (line 839) now gives the measured range. Line 93 of the frozen file still holds the old digits. One typed digit is off: file 3, observation 10 |
| 5.17 numbers in no saved output | In part: my sentence "all 345" was false | Section 7 |
| 5.18 plan line 213 holds the digits of one simulated world | Yes | **Decided** (D-09, entry 189) **and mended:** line 213 now gives ranges over 1,000 simulated worlds. I compared them with my saved outputs: +0.00045 to +0.00388 and +0.00330 to +0.02287 are the 5th and 95th percentiles at seed 20261211; both quantities are positive in 1,000 of 1,000 worlds at seeds 20261211 and 20261214. The digits are those of the one seed |

### 4.3 Report 1 and section 6 of Report 3

| Finding | At commit 098ce9c |
| :- | :- |
| The plan file did not say that it is in force (lines 1 and 3) | **Mended** |
| Place 30: `-B` without `-I` was allowed | **Mended:** line 793 requires Python 3.14.X with `-I -B` |
| Section 11.3: line 242 said "every" | **Mended** |
| Items i, j, t, nn, qq | Unchanged. Wording only, as Report 1 said; none changes a number or a rule |
| The three slips (lines 33, 350, 354) and `n_eff` (lines 351, 362) | **Mended**, numbers checked: 0.90^12 = 28.2%, 0.90^10 = 34.9%, 150 ÷ 750 = 20.0%, 150 ÷ 730 = 20.5% |
| C-X01: the attributes of the stratum for models differ between two places | The programs now build that stratum from the filer status at the cutoff (S-9) |
| D-X04, D-X05, D-X06 | Unchanged in the plan. They concern Stage 4 and later (the second view's refit; test-side downloads in Stage 4; a purge step for a source that is not used) |

### 4.4 Run records (S-1 to S-3 taken together)

Section 12, rule 1 of the plan asks that each run writes a record with the hash of every input file. At commit 098ce9c: 9 of the 13 segments with a program have a record on disk (10 since the evaluation ran at 13:26:12); the record of `align-entries` names 2 of its input files; a run that ends with an error leaves none. Details: file 3, section 2 and observations 3, 4 and 13.

## 5. The aligned tables: what the programs wrote, checked on the data

**Where the numbers come from.** The file `outputs/probes of the aligned tables on the data on disk on 2026-12-14 (training side only, counts and aggregate statistics), output.txt` (1,591 lines). The program `tools/defect_probes_of_the_aligned_tables.py` printed it; a helper wrote that program to my brief 6. Before using it I checked the helper's work: its 57 tests pass when I run them; I ran the program again on the real tables and got the same 1,591 lines; my search finds no call in it that writes, deletes, starts a process or reaches a network; my own check of the output against the entity master finds 0 entity identifiers and 0 issuer names; 17 tokens coincide with a symbol or a numeric code of the master, and they are the label words A, B and TW, four years and 10 counts. The tables did not change while the program ran (it compares their hashes at the start and at the end). "My own count" below means that I counted the thing a second time myself, from the raw files, without the helper's program.

The tables hold 25,078 entries (one company in one month), 25,078 rows of Tier 1 (the same month) and 100,312 rows of Tier 2 (25,078 for each of the horizons 1, 12, 36 and 60 months).

| What was checked | Result |
| :- | :- |
| Sides | 0 companies of the test side and 0 companies unknown to the entity master, in each of the four tables. Every row carries the training side. The three main tables hold the same 138 companies (117 Taiwan, 21 United States) |
| Window | 0 rows whose month (Tier 2: buy month) lies outside 1946-01 to 2026-11. In Tier 2, 11,023 rows have a sell month after 2026-11; all of them carry the status "sell month beyond the window" and none holds a target value |
| Raw rows against entries (the 189 rows of file 3, observation 2) | United States: 3,846 raw monthly rows − 16 after 2026-11 = 3,830 = the entries. Taiwan: 21,437 raw rows − 189 rows without a usable price = 21,248 = the entries. In both, 0 entries without a raw row and 0 usable raw rows without an entry. **The 189 rows are skipped without a message or a counter** (`stage3_align.py`, line 624) |
| What the 189 rows are (my own count agrees) | **184 are all the rows of 3 Taiwan companies** (14, 44 and 126 rows; their files run from 2011). In every one of them the highest and the lowest price are usable, but the source's field for the average price is a negative number. The same rows hold the month's turnover and the number of shares traded, both above 0, and turnover ÷ shares lies between the lowest and the highest price in 184 of 184 rows. The other 5 rows belong to 1 further company and have a highest or lowest price that is not above 0 |
| Consequence: 141 companies or 138 | **The 3 companies have price files and no entry at all.** The summary file of the run says 141 companies aligned, 120 of them Taiwan; log entries 188 and 190 say the same. The tables hold 138 and 117. All 3 are in Taiwan's stratum of delisted companies: 30 of its companies have price files, 27 have entries |
| S-12: adjustment for splits only | United States, 3,830 of 3,830 rows: the three raw prices equal the raw file; the cumulative split factor and the three adjusted prices equal a recomputation from the split events (largest relative difference 0.0000004). In 0 rows does the stored adjusted close equal the provider's adjusted close where the two can be told apart (in 1,678 rows they coincide). In all 484 rows of months with a dividend the stored value is the raw close ÷ the split factor, so dividends are not in the adjustment. 13 split events give 13 flagged rows; in 9 the split took effect inside the month, and these rows carry no target value. Taiwan: 415 rows with an ex-rights event in the month, 257 of them flagged the same way (9 + 257 = the 266 of the summary) |
| Targets | Tier 1: all 24,661 rows with an observed full month were recomputed from the entries by the frozen formulas; all four target columns agree within 0.0000014. Tier 2: 24,661, 23,184, 20,268 and 17,624 observed rows at the four horizons (85,737 together), all inside the same bound. No row with another status holds a target value. The anchor equals the adjusted close of the month before in 24,933 entries; the other 145 have no month before and an empty anchor. Rows with a gap w below 0: 0. **Rows with w = 0: 13 of the 24,661** (4 Taiwan, 9 United States) |
| The anchor price | All 21,248 Taiwan entries carry the anchor basis `prior_month_twse_split_only_vwap`, all 3,830 US entries `prior_month_split_only_close`. For Taiwan the anchor is the average price of the month before, weighted by volume, because the Taiwan files hold no closing price; the table's columns `raw_close` and `adj_close` hold that average for Taiwan (`stage3_align.py`, lines 682 and 690). For the United States it is the closing price. See below |
| Timing of inputs | Tier 2: in 0 of 100,312 rows does the period of an economy input end after the buy month, and in 0 of the 10,748 rows that have a company input does its period end after the buy month (longest distance: 18 months before). Tier 1: in 22,863 of 25,078 rows the period of the economy input ends later than the row's month (a yearly value stands for every month of its year, which is the student's alignment rule), and in 0 rows does it end after a cutoff |
| S-10: the two flags | Taiwan in 2008-10: 65 rows, 65 flagged, 0 flagged elsewhere. The lease-accounting flag: 21 of 21 US companies have an adoption year (2019: 14 companies, 2020: 3, 2022: 2, 2024: 2); in 0 rows does the flag disagree with that year |
| S-9: filer status at each cutoff | For 21 of 21 US companies the stored status equals a recomputation from the recent and the older filing lists (cutoff 2018-12: 17 known and equal, 4 unknown in both; cutoff 2022-12: 19 and 2). With the recent list alone 2 and 1 of them would be unknown, so the older lists are in fact used. For these 21 companies the status at the cutoffs does not differ from that of 2026 (0 and 0) |
| The numbers behind D-05 (open part: months up to 2018-12) | 15,350 rows (12,916 Taiwan, 2,434 United States) of 122 companies; 4 rows with w = 0. For w above 0: mean 0.1748, standard deviation 0.1236, skewness 2.877, excess kurtosis 19.43; the 5th, 25th, 50th, 75th, 95th and 99th percentile are 0.0490, 0.0942, 0.1454, 0.2191, 0.3977, 0.6224 (differences of natural logarithms). Log entry 190 gives the same numbers (its 50th and 75th percentile differ by 0.0001). The six scores of the density comparison cannot be run again (file 3, observation 5) |
| Run records | 36 files when the probe ran (13:37), 26 of them in `history/`. The 5 records of 2026-12-11 lack the newer fields. The record of `align-entries` names 2 input files and 6 output files |
| Dataset index | 36 rows for 17 files. All 17 files exist and have the SHA-256 of their last row; the 15 tables have the number of rows that their last row states |

**Three things in this table are new and matter beyond the old findings.**

1. **Three drawn companies were lost on the way, silently.** A company whose every row has an unusable average price leaves no entry, no message and no count, and the run's own summary still counts it as aligned. The three are not a random loss: they share whatever makes the source print a negative average price. The data to mend it is in the same rows (turnover ÷ shares traded). Whether to compute the average that way is a change of the pipeline and not mine to make.
2. **For Taiwan the anchor is an average price, for the United States a closing price, and no recorded decision chose either.** The anchor is the price that the direction m is measured from. The plan says that it is chosen at Gate 1, decision G1-10, among three options: the close of the month before, the open of the month, or the close of the month (lines 59 and 770). The frozen block G1-10, the draft of the Gate 1 decisions, the Gate 1 report and the student's entry 161 accept the baseline story and name none of the three (0 places each). The program takes the close of the month before for the United States and, for Taiwan, a fourth thing that the plan does not list: the average price of the month before. Its own docstring says so (line 592); nothing else does: 0 places in the plan and the catalog, no log entry before mine, and the frozen parameters only name a column `anchor_basis` as mandatory (line 100). In Tier 2 the anchor is the buy month's value of that column (line 2002), and the evaluation program has 0 lines that read `anchor_basis`, so both kinds of anchor go into one model. I had noted on 2026-12-10 (log entry 126, point 12) that the plan's text named the anchor price for Gate 1 while its Gate 1 row did not; the fourth version has it in that row (line 770), and the decision itself was still not recorded.

   What follows, by my reasoning and not tested: for a Taiwan pair at a horizon of 1 month, m compares next month's range with the average price of the buy month. The move from that average to the buy month's last price has already happened when the buy month ends, and it is part of m. An input dated in the buy month that goes with that month's price move can then earn a gain on Taiwan rows without telling anything about the time after the buy month. For the United States that part does not exist. Which price the direction is measured from is part of the quantity that is predicted, and that is the student's probability model.
3. **The gap w is 0 in 13 rows**, so the case that decision D-05 provides for does occur (4 of them in the open part).

## 6. What the other tool reported since entry 184, tested

| Claim (log entry) | Result |
| :- | :- |
| 228, 1,549 and 46 requests, all answered with status 200 (185, 188) | Confirmed: 1,823 rows in the download index for 2026-12-14, all Stage 3 rows with status 200, every saved file exists; 0 rows hold a key or a token |
| 141 companies: 120 Taiwan and 21 US; 0 on the test side (188, 190) | **True of the price files, not of the entries.** 141 companies have price files (my count from file names and the entity master), 0 of them on the test side. Entries exist for 138 (117 Taiwan, 21 US): section 5 |
| 12 companies delisted before 2004 among the first 42 of Taiwan's delisted stratum (188) | Confirmed (file 3, observation 1) |
| 25,078 entries; 16 rows dropped after 2026-11; 266 flags for a split inside the month; 24,661 and 85,737 observed rows (190) | Confirmed: the summary file holds these numbers and my replay reproduced all 6 files byte for byte; recounted from the tables in section 5. The same summary file overstates the companies aligned by 3 (row above) |
| 25,283 raw monthly rows, 21 of them with highest = lowest (190) | Confirmed by my data probe |
| The provider's adjusted close applied one reverse split twice (185) | My probe: 2 of 13 US split events do not fit the direct reading of the provider's adjusted close; a factor applied twice fits one of them within 5% and the other only within 20%. The alignment does not use that field |
| The snapshot check matches; 14 of 14; 110 of 110; 45 of 45 tests (190, 192) | Confirmed, all four, on commit 098ce9c |
| The density comparison on 15,350 rows (190) | The descriptive numbers: section 5. The six scores cannot be run again: no program or output of it is saved (file 3, observation 5) |
| The null calibration, 7 of 100 (192) | Cannot be run again: no program or output of it is saved. The statement "within 5% plus one standard error" is arithmetically true (the standard error of a share of 0.05 over 100 runs is 0.0218), and 100 runs cannot tell a rate of 5% from one of 9% |
| "Nothing committed" (192), then the commit by order of entry 193 | Confirmed: commit 098ce9c holds 20 files; none is in a folder `Secrets` or in my folder. It was pushed at 13:24:08: this checkout's record of the remote branch says "update by push" for that time. I pushed nothing |
| The Gate 2 numbers of entry 196: 15,350 rows, 122 companies, 6 of 26 strata, 228 back-to-back periods; the positive control's gain +0.03202 with 0 of 2,200 placebo copies above it; smallest gain worth collecting 0.003136; 12 verdicts "Cannot tell"; simulated coverage 0.92545 | They equal the report file, and the report file equals my replay byte for byte (section 9). **What they mean is not confirmed**, and the label that the plan asks for is missing (section 9, first look) |

Faults of its written record that are still there: its README speaks of a 53-row register and the register has 35 rows; row R2-S10 has 10 of 12 fields.

## 7. My own mistakes

1. Report 3: "all 345 strong numbers lie inside a quotation of the inventory". False: 285 of 345.
2. Report 1: "The approval is in the log (entry 149) only." False when written.
3. Report 3, 5.13: "I did not find its derivation." It stood in the Gate 1 report. A search gap of mine.
4. This morning: one `find` command excluded `Secrets` by a path test instead of `-prune`, so the folder's entry names were walked. Nothing was printed, opened or read.
5. This morning: the blind brief was not blind in two places.
6. My interim register and file 1 said "the plan file is unchanged" and "D-01 to D-09: none recorded". True at 08:57; out of date since entry 184. Log entry 183 describes that interim state.
7. This afternoon: my first copy of the working tree missed an untracked program, so the first test run failed on an import; and one probe run searched 27 program files where 28 existed. Both were repeated on the commit.
8. This afternoon: the first version of my program for the evaluation files compared the 6-decimal numbers of the verdict table with the full-precision numbers of the report at a tolerance of one part in a billion, and so printed that 12 of 12 rows differ. That was wrong. The comparison now rounds the report's number to the decimals that the table shows, a test covers it, and the saved output was replaced: 0 of 12 rows differ.
9. Until this afternoon file 3 and this register said that the 141 companies were aligned and that 189 raw rows were unexplained. 138 companies have entries, and the 189 rows are explained (section 5). Both files are corrected.
10. Files 3 and 4 and the README said "not pushed". That was true when written (about 13:10) and false from 13:24:08 on. Corrected.
11. The README said "8 minutes later" and "29 saved outputs" where "about 8 minutes" and "35 replays" are right. Corrected before anyone used them.
12. This afternoon: my first search of the frozen parameters for the anchor price was cut off after 6 lines of output, and on it I wrote into log entry 199 that the Taiwan anchor stands in 0 places of the frozen parameters. A full search shows 7 lines with the word: the frozen file names a column `anchor_basis` as mandatory (line 100) and says nothing on which price the anchor is. The substance holds (no record chooses an average price for Taiwan), and the fuller search found more: the plan leaves the anchor to a Gate 1 decision that names no option. A log entry is append-only, so the correction is a new entry.

## 8. Decisions that are the student's (I choose none)

- Whether Taiwan's frame is "listed at some time from 2004 on", and the weight that follows (file 3, observation 1).
- Whether the Normal density of m and the independence of m and w given the inputs are the student's model (file 3, observation 7).
- Whether a verdict per stratum may use a bar of 0.05 without a correction for the number of strata (file 3, observation 8).
- Whether the density comparison and the null calibration are to be saved as programs with outputs, so that they can be run again (file 3, observation 5).
- Whether a run that ends with an error should leave a record, and whether the record of `align-entries` should name all its input files (section 4.4).
- **New (section 5):** whether a Taiwan row whose average-price field is negative is kept by computing turnover ÷ shares traded, which would bring back the 3 companies; and whether every skipped row must be counted in the run's summary.
- **New (section 5):** which price the anchor is. The plan leaves it to Gate 1 among three options, and no recorded decision names one; the program uses the close of the month before for the United States and the average price of the month before for Taiwan. The anchor is part of the quantity that is predicted, and that is the student's probability model.
- **New (section 9):** whether the Gate 2 results carry the plan's label "not established for the frame" (the effective number of companies is below 30 for 12 of 12 families), and what follows from it for the collection of Stage 4.
- **New (section 9):** what "10% of the positive control" means: 10% of its gain (0.003202) or of its gain above the placebo centre (0.003136, which the program takes).
- **New (section 9):** whether a verdict outside the 12 pre-registered tests (on the alternate form, or per stratum) may read "Gain shown".
- **New (section 9):** whether a configuration file may stand in for blocks of the frozen parameters, as the pre-registration file does.
- What the Gate 2 results mean. By the course's rules that is the student's.

## 9. After the state judged

While I was writing this register the work went on. What the files show, in order of their times (all on 2026-12-14, +0800):

- **13:22:47, entry 195:** the student decided D-02: only Tier 2 at a horizon of 1 month is scored, on training data up to 2018-12; 12 measure families are the primary tests; 2,200 placebo copies. With that, no decision of the list D-01 to D-10 is open.
- **13:23:16:** the other tool wrote `d02_preregistration_v1.json` (SHA-256 begins `e3566efc17b1c8fb`) and changed the plan, `core/locks.py` and the catalog. **13:23:32:** it added one row to the opening ledger that names this file and its hash. The other three lock files are unchanged.
- **13:24:11:** it changed `stages/stage3_evaluate.py` (16 lines added, 1 removed against the commit) and `run_data_pipeline.py`. That is after the pre-registration was frozen and before any scoring.
- **13:26:12: `evaluate-value` ran on real data, once** (one run record, one copy in `history/`): Python 3.14.10; commit 098ce9c with a changed working tree; 1 cell (cutoff 2018-12, Tier 2, horizon 1 month); 12 rows of verdicts; 0 halted cells. The cell agrees with entry 195. The record lists the Tier 1 table among its 3 input files; by line 2193 of the program, rows are loaded only from the table of a cell's own tier, so Tier 1 was hashed and not scored (read in the code, not tested). The rule used for the smallest gain worth collecting is the frozen one (line 114 of `gate1_parameters_v1.json`: `10pct_of_positive_control`). The frozen text does not say 10% of which quantity; the program takes the positive control's `excess_gain` (lines 1787 to 1789). By the numbers of entry 196 that gives 0.003136, where 10% of its gain would give 0.003202.
- **13:28:35, entry 196:** the other tool reports the results and stops at Gate 2 for the student's decisions. It names a report file `Gate2_Stage3_Value_Evaluation_Report.md`, which I have not read. By the verdict file all 12 primary verdicts are "Cannot tell".
- **My replay of that run (13:30 to 13:32):** from a scratch copy of the programs as they stood at 13:29, with the project mounted read-only, the segment gave **both output files identical byte for byte to those on disk** (file `outputs/replay of evaluate-value …`); it took 92 seconds. The program files had not changed between the run and my copy (same hash over all program files in both run records).

**What this does and does not establish.** The results on disk are exactly what the present programs write from the aligned tables, the frozen parameters, the pre-registration file and the seed 20261211, and a second run gives the same bytes. It does not establish that the method is right or that any number of entry 196 means what the entry says: I have not reviewed the evaluation program beyond the lines named in file 3, and I have checked none of the gains, p-values or pooled probabilities. None of this work is committed: the programs that produced the Gate 2 results differ from commit 098ce9c.

### A first look at the Gate 2 files (not a review)

**Where the numbers come from.** The file `outputs/probes of the evaluation outputs of the run recorded at 2026-12-14 13-26-12 (aggregates of the open training part; no price value, no company identifier), output.txt` (98 lines). My program `tools/probes_of_the_evaluation_outputs.py` printed it (18 of 18 tests pass) from the report file, the verdict table, the frozen parameters, the pre-registration file and the text of the evaluation program. It reads and prints aggregates only. Everything below concerns the one cell that was scored: Tier 2, horizon 1 month, months up to 2018-12, training side. A "gain" is in score per entry (log10 of the probability density; higher is better). "Spread" is the report's `se_effective` of a gain.

1. **The headline numbers of entry 196 equal the report file** (the list is in section 6).
2. **The label for a thin sample is missing.** The frozen parameters set the smallest effective number of companies at 30 (`n_eff_min`, line 123), and the plan says that below 30 a result is labelled "not established for the frame" (line 362). The effective number is **below 30 for 12 of the 12 primary families**: 12.97 to 16.99 for eight of them and 29.07 to 29.13 for the other four (31.71 for the positive control). The evaluation program has 0 lines that read `n_eff_min` and 0 lines with the words "not established"; the report holds 0 such strings. Entry 196 does name the effective number of the four large families (29.1) and its cause; neither the entry nor the report applies the label.
3. **Why the effective number is so low.** Each company stands for all companies of its stratum that were not drawn. 16 companies of the very complete stratum each stand for 164.94 companies and carry 67.49% of the total weight; 1 company of another stratum stands for 182. From the weights of the 122 companies alone I recompute an effective number of 31.77 (the report gives 31.71 for the 120 companies of the positive control). It depends on the companies and their weights; more months per company do not raise it.
4. **8 of the 12 families rest on 13 to 17 companies**, below the frozen `n_min` of 30 (line 122): policy rates 17, private credit 17, size and valuation 15, profitability 15, long rates 14, income 14, investment 14, debt 13. The other 4 rest on 115 to 120.
5. **No family shows a gain.** The gain is above the family's own noise floor in 0 of 12 families; it is negative in 9 of 12, and negative after the placebo centre is subtracted in 7 of 12. Three company-level families have large negative gains with spreads of the same size: profitability −16.167 (spread 16.124), size and valuation −0.767 (spread 4.918), shares and payouts −0.233 (spread 0.222). A model scores like that when it gives almost no probability to some entries it was not fitted on. Entry 196 ascribes it to extreme values of the ratios. I did not trace it.
6. **"Cannot tell" was the only verdict this sample could give to a family without a clear gain.** A family is set aside when the upper end of its 90% range lies below the placebo centre plus the smallest gain worth collecting. That needs the smallest gain worth collecting to be about 2.49 spreads (plan, line 358). Here it is 0.0002 to 0.3447 spreads, and the upper end lies above that line for 12 of 12 families. So the twelve verdicts say that the sample is too small. They say nothing for or against any family.
7. **The control of false discoveries is computed correctly.** Recomputed with exact fractions from the counts of placebo copies: 0 of 12 rejected at the 10% level, by Benjamini-Hochberg and by Benjamini-Yekutieli, as the report says. The smallest p-value is 8/67 = 0.119.
8. **"Gain shown" appears 4 times outside the 12 pre-registered tests, always for shares and payouts.** Once on the family's alternate form, a rank within the month (gain above the placebo centre +0.01178; 0 of 2,200 copies above it; the bar used is 0.10 ÷ 12), and three times per stratum on the primary form, in Taiwan strata of 30, 30 and 24 companies, at a bar of 0.05 without a correction. 28 verdicts per stratum were given; if no family had any gain, up to 5% of 28 = 1.4 of them would still be expected to pass such a bar. Over all its 115 companies the same family has the gain −0.233 in the primary form, and the report marks it as depending on the form (1 of 12 families). These four verdicts are diagnostics outside the pre-registered tests; entry 196 reports them as discoveries.
9. **The comparison of sets of families ("ladder") does not agree with the primary tests, and I did not trace why.** Over Taiwan and the United States (11 sets, 114 companies, 13,743 rows that all sets share), the best set is inflation alone: +0.76748 against +0.75855 for the baseline, a difference of 0.00893 with a paired spread of 0.00411. The primary test of the same family gives a gain of +0.00026 with a spread of 0.00910 (120 companies, 15,117 rows). The two use different rows and different folds. For the US companies with SEC data, 69 sets are compared on 128 rows of 8 companies; the best lies 0.9 paired spreads above the baseline, and that family's primary gain is −0.02657.
10. **The coverage check is simulated, and labelled so.** 40,000 draws over 5 strata; the lowest coverage is 0.92545 against the frozen bar of 0.88. The program would also pass a coverage down to 0.875126 (the bar minus 3 simulation standard errors, line 1280); the frozen block names the bar alone (line 112). It made no difference in this run.
11. **The pre-registration file stands in for three blocks of the frozen parameters.** It holds 5 blocks under the names of frozen ones, and the program puts them in place of the frozen blocks (lines 2076 to 2089). 2 of the 5 are equal to the frozen blocks; 3 differ (13 frozen values are absent, 5 are new, 2 are worded differently). 12 of the 13 absent names occur in no program under `Data pipeline`. The thirteenth, `horizon_months`, occurs in 2 programs as a column of the tables and a field of the pre-registered cell; the frozen block that holds it (`primary_tuple`) is named in none. The 4 values that the evaluation does read from these blocks are unchanged. So nothing used in this run changed. The mechanism remains: a configuration file can replace frozen decisions while the frozen file and its hash stay the same.
12. **Entry 196 prints three extreme values**, each of one company in one month (the lowest operating margin, the highest book-to-market ratio, the highest dividend yield), on the training side. Whether the plan's rule against printing single values (line 687, written for price values) covers them is the student's reading.

### Later still (found at 13:50, 13:51 and 13:55)

- **13:24:08:** commit 098ce9c was pushed (this checkout's record of the remote branch). Not by me.
- **13:28:17:** the other tool wrote `Data pipeline/Gate2_Stage3_Value_Evaluation_Report.md` (16,287 bytes, untracked). I have not read it. One search of mine ran over it by program (five patterns on the Taiwan anchor price: 0 places).
- **13:47:00, entry 197:** the student ordered Stage 4: a wider collection of free data, at most 1 hour, Taiwan first, plus the free daily calls to Alpha Vantage for very complete US companies; the manifests and locks are frozen first; no step of Stage 5 and no paid route.
- **13:49:00:** the other tool wrote `gate2_parameters_v1.json` (frozen; it names the hashes of the Gate 1 file and of the pre-registration file) and `stages/stage4_scale_up.py` (810 lines), and changed `core/locks.py`, `run_data_pipeline.py` and the catalog. At 13:51 there was no new run record and no new raw file. I reviewed none of these files, and none is committed.
- **13:55:24 (my last look; the time is the clock's in the same command):** HEAD and this checkout's record of the remote branch stand at 098ce9c; the last log entry is 197; no file of the project folder is newer than 13:49; no pipeline process is running. So the collection of Stage 4 had not begun.

**What sections 5 and 9 mean for that collection** (my assessment; the decisions are the student's). The alignment program is unchanged against the commit. If the wider Taiwan data is aligned with it, every row with a negative average-price field is dropped again without a count, and whole companies with it: 3 of 120 in the first batch, all of them delisted companies. More companies of the very complete stratum raise the effective number most, because that stratum carries two thirds of the weight on 16 companies.

## 10. What was not checked

- `stages/stage3_evaluate.py` as a whole. I read the lines named in file 3 and in this file. The Gate 2 results got a first look (section 9) and no review: I recomputed the control of false discoveries, the weights and the effective numbers, and none of the gains, placebo distributions, spreads or pooled probabilities.
- The other tool's Gate 2 report (`Gate2_Stage3_Value_Evaluation_Report.md`), the Gate 2 parameters and the Stage 4 program: not read, apart from the names of fields and imports.
- Why the three Taiwan companies have a negative average-price field. I counted the rows; I did not look for the cause at the source.
- The helper's own scratch programs and its search of its output for identifiers. I made my own search instead (0 identifiers, 0 names).
- The blind checker's own cross-checks; the helper's mapping of my 212 findings to the other tool's rows (both left from the morning).
- Whether the sources would serve the same files again (no request was sent).
- Anything on the test side beyond counts.

## 11. Who did what

The helpers of the morning (copied from the record of helper calls): `program-writer` twice (model named: fable; started on claude-fable-5-2; effort at the end: high); `blind-checker` (fable; claude-fable-5-2; max); `many-files-reader` (sonnet; started on claude-sonnet-5-5) and `data-analyst` (fable; started on claude-fable-5-2), which I stopped; the record has no line `stopped` for these two. In the afternoon: one `program-writer` (model named: fable; started on claude-fable-5-2; called 13:07:03, stopped 13:40:15; effort at the end: high) wrote the program and the tests for the probes of section 5 and ran them. The judgements, the reading of the code, the replays, the planted-file tests, the comparisons, the second count of the raw Taiwan files and the program for the evaluation files with its tests (`tools/probes_of_the_evaluation_outputs.py`) are the main conversation's (Claude Fable 5.2). I wrote that last program myself instead of handing it to the helper, because its extraction steps already existed in this conversation and a brief could not have carried them more cheaply than writing them down.

---

Last revised by the AI on 2026-12-14 14:01:12 +0800 (the time was read from the clock by the command that wrote this line).

In the project log the order of 12:50:23 is entry 198, this review is entry 199, and entry 200 corrects and sharpens its point on the anchor price (appended at 13:57:10, 13:57:17 and 14:01:01 +0800 through the log tool; the times are the tool's).

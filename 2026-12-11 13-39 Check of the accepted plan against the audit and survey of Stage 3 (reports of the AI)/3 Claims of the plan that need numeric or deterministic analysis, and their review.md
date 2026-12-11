# Claims of the accepted plan that need numeric or deterministic analysis, and their review (report of the AI)

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-11 for the student. It is a report of mine, not a project record: untracked, never added to git unless the student orders it by name. No file of the project folder was changed for it, except two records: the project log, to which I appended entries with the log tool (from entry 167 on), and the record of helper calls, which the hook writes. An earlier text of this report named only the second of the two; that was incomplete. Updated on 2026-12-11 after the student's word of 15:10:51 on `plan_check_2a` (log entry 174): sections 3, 5.5, 5.18 (new), 8, 9, 10, 11 and the appendix. "The plan" is `Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md` (822 lines, SHA-256 `b014716a…e60692`). "The frozen file" is `Data pipeline/gate1_parameters_v1.json`. "This folder" is the folder that holds this report. Simulated data is labelled SIMULATED wherever it appears.

## 1. How I read the order

The student's order: “The other agent finished. Now, I require you to identify areas of the plan and revisions for which analysis and verdicts require numeric or deterministic analysis. Identify such claims in the plan, and review the plan along with its results. You may restart or revise the instructions and directions you gave to sub-agents.”

- **A claim that needs numeric or deterministic analysis** is one whose truth is decided by computing: arithmetic, a probability formula, a count of cases, a program test, a replay of a saved program, or a count in files. Reading cannot decide it.
- **"Revisions"** I took as three things: (i) the places of my second audit and of my revision proposal that the other tool mended, where the verdict "mended" rests on a number; (ii) the numbers that the other tool wrote into the plan when it revised it; (iii) the Gate 1 decisions that changed the plan in practice (the frozen file, the other tool's methodology document, log entries 161 to 166).
- **"Its results"** I took as what Stages 0 to 3 left on disk: the frozen parameters, the locked split, the draws, the first fetched files, the pipeline's code. File 2 holds the survey of the files; this file holds the claims and the numbers.

If one of these readings is wrong, the affected part is easy to name: (i) is section 7, (ii) and (iii) are section 5.

## 2. The claims: how many, of what kind, where

Four helpers each read one quarter of the plan and listed every such claim with its line and an exact quotation (tables `helper output, not yet checked/claims lines … .tsv`).

- 528 rows; 56 of them repeat a claim of an earlier line; **472 distinct claims**.
- By class (the reader's judgement): 279 rules that a program must follow, 117 numbers that follow from a formula or from arithmetic, 40 numbers from a simulation, 30 numbers measured from a file or a page, 6 thresholds whose stated reason is a computation.
- By the way they can be checked: 267 by a test of the program that carries the rule out, 64 by arithmetic, 39 by a probability formula, 38 by replaying the program the plan names, 31 by counting in files or pages, 24 by counting cases, 8 only by a new simulation (no program is named), 1 not at all.

Distinct claims per section of the plan (output `replays/claims of the plan per section, output of 2026-12-11.txt`):

| Section of the plan (first line) | Distinct claims | Rules | Formula or arithmetic | Simulation | Measured | Threshold with reason |
| :- | :- | :- | :- | :- | :- | :- |
| Head, before the first heading (1) | 44 | 22 | 14 | 7 | 0 | 1 |
| Context and working research question (29) | 2 | 0 | 2 | 0 | 0 | 0 |
| 0 Definitions (40) | 110 | 64 | 36 | 10 | 0 | 0 |
| 1 Evidence so far (240) | 27 | 0 | 6 | 0 | 21 | 0 |
| 2 Rules of the student (292) | 7 | 7 | 0 | 0 | 0 | 0 |
| 3 Deciding under uncertainty (309) | 49 | 16 | 21 | 8 | 0 | 4 |
| 4 Stages and gates (383) | 17 | 15 | 2 | 0 | 0 | 0 |
| 5 Sampling, strata, allocation (404) | 22 | 16 | 6 | 0 | 0 | 0 |
| 6 Metrics (454) | 2 | 1 | 1 | 0 | 0 | 0 |
| 7 Tests, skew adjustments, selection (469) | 45 | 33 | 1 | 10 | 0 | 1 |
| 8 Exploration (530) | 6 | 6 | 0 | 0 | 0 | 0 |
| 10 Units and comparable forms (576) | 33 | 27 | 5 | 1 | 0 | 0 |
| 11 Price sources and allowances (616) | 18 | 0 | 14 | 0 | 4 | 0 |
| 12 Reproduction (642) | 12 | 11 | 0 | 0 | 1 | 0 |
| 13 The pipeline (659) | 25 | 25 | 0 | 0 | 0 | 0 |
| 14 Helper files (704) | 4 | 3 | 0 | 0 | 1 | 0 |
| 16 Instructions against data (725) | 1 | 0 | 1 | 0 | 0 | 0 |
| 17 Open student decisions (742) | 15 | 10 | 3 | 1 | 1 | 0 |
| 18 Verification (788) | 29 | 19 | 5 | 3 | 2 | 0 |
| 19 First steps (814) | 4 | 4 | 0 | 0 | 0 | 0 |

Sections 9 and 15 hold no such claim. The densest areas are the definitions (section 0: the score, the placebo rule, the verdict rules), section 3 (thresholds and sample sizes), section 7 (tests and selection) and the head, which repeats their numbers.

**What I checked of the inventory.** Every quotation stands on the line it cites (0 of 528 fail; `tools/check_quotes_on_lines.py`). The plan holds 1,351 numbers, 345 of them with at least three significant digits ("strong"); all 345 lie inside a quotation of the inventory, so no strong number was missed (`tools/numbers_by_source.py`). **Not checked:** the class and the way of checking of each row are the readers' judgement; I used them for the counts above and did not judge all 472 again.

**What the 267 rule claims mean for now.** A rule can be tested only where a program carries it out. On disk are the programs of Stages 0 to 3 (census, lock, draws, first fetch) and the scoring functions; no program builds entries, fits a model, builds a placebo or scores anything yet (the winner function is called by tests only). So most rule claims cannot be decided today; section 5 covers those whose program exists.

## 3. How the claims were checked

1. **Replay of the saved check programs** and comparison byte for byte with the saved outputs: programs 1, 2b, 3 and 4 are identical; program 2a prints its first part identically and then stops with an error. With its one faulty character corrected in a stream it runs to its end, and a mended copy outside the project folder prints the same, byte for byte (section 8). Outputs in `replays/`.
2. **Numbers by source** (`numbers by source` table in this folder): for every number of the plan, in which saved output and which earlier document it stands.
3. **Two blind second derivations** by `blind-checker` helpers, which saw the problem statements and never the plan's answers: set 1 (141 values: calendar counts, score cells, false-discovery thresholds, copies, power, sample sizes, effective numbers, overlap of verdicts) and set 2 (132 rows: the two-stage placebo rule with a proof, binomial counts, rounding, request days, allocation, the change of variables of the score, weights). I compared their values by program with the saved output of check program 4 and with the plan (`tools/values_against_printed_numbers.py`, outputs in `replays/`): **no value differs.** Rows without a match at full decimals are extras the helpers added, values the texts print with fewer decimals, and the three numbers named in 5.17.
4. **Replay of the pipeline's own functions**: the split and the draws (file 2, section 1), the deflation audit (5.14), the winner function (5.9).
5. **New simulations where the plan names no program** (`tools/simulated_caveats_of_the_plan.py`, `tools/coverage_at_other_designs.py`), all SIMULATED.
6. **Small calculations** behind single sentences: `tools/side_calculations_of_the_report.py`, output `replays/side calculations of the report, output of 2026-12-11.txt`.
7. **Research into the published definition of a method** where a verdict depends on it (section 4).
8. **A second run of a simulation with other random numbers**, set beside the first pair by pair by program (`tools/side_calculations_of_the_report.py paired-numbers`), and **a run over many simulated worlds** where the saved program computes one world only (`tools/simulated_caveats_of_the_plan.py worlds-of-part-c`): 5.5 and 5.18, all SIMULATED.
9. **A calculation without simulation where a simulated number has one**: closed-form brackets and a numerical integral for the precision of the noise floor (`tools/side_calculations_of_the_report.py floor-precision-brackets`; 5.5).

## 4. Sources read for the methods and for the calendar facts

"Read" means I read the page itself in the built-in browser. "Search summary" means I have only the summary that the web search returned and did not open the document. "Memory" means not looked up today.

| Fact used | Source | How read |
| :- | :- | :- |
| M1 was redefined beginning with the observation of May 2020 (savings deposits moved into M1; M2 unchanged; applied back to May 2020 only) | Federal Reserve Board, H.6 release, Technical Q&As, `https://www.federalreserve.gov/releases/h6/h6_technical_qa.htm` | Read |
| A second change on that page, dated 2026-07-28: retirement balances (IRA and Keogh) are netted at the level of M2 instead of its components, applied back to the start of each series | the same page | Read |
| The Taiwan Stock Exchange raised the daily price limit from 7% to 10% on 2015-06-01; the page lists no other change of the general limit | Taiwan Stock Exchange, company history, `https://www.twse.com.tw/en/about/company/history.html` | Read |
| The down-limit in Taiwan was halved to 3.5% from 2008-10-13 and restored on 2008-10-27 | Central Bank of the Republic of China (Taiwan), Financial Stability Report (`https://www.cbc.gov.tw/en/dl-5986-6e3e2dbcbd1d42958becfc38a59f961b.html`); Taipei Times of 2008-10-18 and 2008-10-27 | Search summary. The summary gave "from 12 October"; that day was a Sunday, so the first trading day was 2008-10-13. Not opened |
| The lease standard (ASC 842) applied to public companies for fiscal years beginning after 2018-12-15; other entities later | Deloitte and PwC pages on ASU 2016-02 and ASU 2020-05 | Search summary. The Deloitte page asked for a sign-in; I did not go further |
| A range for the true effect in a new group uses a t quantile with (number of groups − 2) degrees of freedom | Higgins, Thompson and Spiegelhalter (2009), Journal of the Royal Statistical Society A 172, 137–159 (`https://pmc.ncbi.nlm.nih.gov/articles/pmid/19381330`) | Search summary of secondary sources |
| The Benjamini–Hochberg step holds the false-discovery rate under positive dependence between the tests; under any dependence the level must be divided by 1 + 1/2 + … + 1/m | Benjamini and Yekutieli (2001), Annals of Statistics 29(4), 1165–1188 (`https://projecteuclid.org/euclid.aos/1013699998`) | Search summary |
| A p-value from N random copies is (b + 1)/(N + 1), never 0 | Phipson and Smyth (2010), Statistical Applications in Genetics and Molecular Biology 9(1), article 39 (`https://www.degruyterbrill.com/document/doi/10.2202/1544-6115.1585`) | Search summary |
| A standardized difference above 0.1 as the sign of imbalance | Austin (2009), Statistics in Medicine 28, 3083–3107 (`https://pmc.ncbi.nlm.nih.gov/articles/PMC3472075`); the SAS documentation names Normand et al. (2001) and Mamdani et al. (2005) beside it | Search summary; the paper's own sentence was not read |
| The log score is a proper score; the effective number of units under unequal weights is (Σw)² ÷ Σw² | Gneiting and Raftery (2007); Kish | Memory |

## 5. Verdicts by area

Each area names the claim with its place, the check with its object, and the verdict. "Holds" means the number or rule is right as stated. Where a number holds and something still follows from it, that stands under "Follows".

### 5.1 Calendar counts and score cells (plan lines 148 to 167, 281; frozen G1-04, G1-11 to G1-18, G1-24)

- **Claims:** 971 months in the window 1946-01 to 2026-11; 323 months from 2000-01 to 2026-11; buy months and back-to-back holding periods of eight windows at horizons 1, 12, 36 and 60 months; 18, 27 or 28 scores per view.
- **Check:** blind set 1; lines 2 to 9 of the saved output of check program 4; the calendar file has 971 rows (file 2). **Holds**, every value.
- **Follows** (my table, `side calculations`, part `periods`): the frozen minimum of 3 back-to-back periods for a formal verdict (G1-24) leaves, on the test side, only the horizons of 1 and 12 months:

| Window | Months | h = 12 | h = 36 | h = 60 |
| :- | :- | :- | :- | :- |
| Test months of cutoff 2018-12 (2019-01 to 2026-11) | 95 | 7 periods | 2 | 1 |
| Test months of cutoff 2022-12 (2023-01 to 2026-11) | 47 | 3 | 1 | 0 |
| Training months 2000-01 to 2018-12 | 228 | 18 | 6 | 3 |
| Training months 2004-01 to 2018-12 | 180 | 14 | 4 | 2 |

  The Taiwan fetch starts in 2004 (the pipeline's default `--tw-start-year 2004`), so for Taiwan the 60-month horizon has 2 periods before the 2018-12 cutoff and is below the minimum; for a US company with prices from 2000-01 it has exactly 3. The fetched US files begin between 1999-12 and 2021-11 (9 training-side companies, month keys only).
- **Slip:** the example on plan line 33 (buy November 2010, sell December 2015) spans 61 months inside a range stated as 1 to 60.

### 5.2 Power and sample sizes (plan lines 22, 351; frozen G1-24 `n_min` 30)

- **Claims:** with 30 companies a one-sided test at 5% finds a gain of 0.4540 spreads between companies with probability 0.80 (exact t-test: 0.465); power at 0.45 spreads 0.7939 by the normal formula and 0.7769 exactly; 69 or 71, 155 or 156, 619 or 620 companies for gains of 0.3, 0.2, 0.1 (normal formula or exact t-test); with a false-discovery threshold at rank 1 the gain needed is 0.7373, 0.8223, 0.8493, 0.8800 for 144, 800, 1,440, 2,880 tests; 16.31, 3.197 and the ratio 2.64; effective numbers 12.2, 18.4, 20.0 under a correlation of 0.05.
- **Check:** blind set 1. **Holds**, every value. The helper noted that "normal approximation" has three readings; the plan's numbers are the z-test reading, and the ratio 2.64 is taken before rounding to whole companies.
- **Follows for the batch as drawn** (`side calculations`, part `detectable-gain`): 5 companies (21 of the 26 strata) find a gain of 1.11 spreads by the normal formula and 1.36 by the exact t-test; 30 companies 0.45 and 0.46; 60 companies (one Taiwan stratum) 0.32; 240 companies (all Taiwan) 0.16.

### 5.3 False discoveries and placebo copies (plan lines 21, 195, 196, 321, 356; frozen G1-22, G1-24)

- **Claims:** copies needed for rank 1 to pass: 1,439, 7,999, 14,399, 28,799 (10 × tests − 1); with 2,200 copies the smallest rank that can pass is 1, 4, 7, 14; the threshold of rank 10 of 144 tests is 0.00694.
- **Check:** blind set 1. **Holds.**
- **Finding 1, not frozen:** the frozen rule is `N_total >= 10 * m_primary - 1`, but neither the number of primary tests nor their list is frozen. Plan line 353 sets the number at Gate 2. It has to be logged before a family is scored, or the number of copies can be chosen after the fact.
- **Finding 2, exact ties:** with exactly 10 × m − 1 copies the smallest possible p-value equals the threshold of rank 1 exactly, and every threshold k × 0.10 ÷ m equals an attainable p-value. Whether such a tie passes is then decided by rounding in double precision: of the 5,340 pairs (tests, rank) for 144, 800, 1,440, 2,880, 16, 9, 14 and 37 tests, 80 come out as "not below or equal" although both sides are the same number (`side calculations`, part `bh-float-ties`; none at rank 1). The step must compare whole numbers (rank × copies against count × tests), or use one copy more. The pipeline holds no such code yet, so this is a requirement for the program to come and for its test.
- **Finding 3, an assumption that the plan does not name:** the Benjamini–Hochberg step holds the rate at 10% when the tests are independent or positively dependent. The tests here share companies and months, so they are dependent, and whether positively is not shown. With no assumption on dependence the guaranteed bound is 10% × (1 + 1/2 + … + 1/m): 28% for 9 tests, 34% for 16, 56% for 144 (part `bh-harmonic-bound`). Holding 10% under any dependence would divide the level by that sum, which multiplies the copies needed by it (about 8,000 instead of 1,439 for 144 tests). Options in section 11.

### 5.4 The two-stage placebo rule (plan lines 193 to 196, 356, 781; frozen `k_max` 10)

- **Claims:** stopping after the first stage and adding copies only for families that pass keeps the test valid; the probabilities of a false alarm (0.00045, 0.04934, 0.09950 and their neighbours); the power table.
- **Check:** blind set 2: a proof by nested events that the probability of a p-value at or below a is never above a, in all four settings; every value equals lines 67 to 90 of the saved output of check program 4. **Holds.**
- **Note:** the "99.99%" of line 195 is the ratio 0.9966 ÷ 0.9967 of two rounded numbers.

### 5.5 Verdict rules (plan lines 190, 351, 356 to 358)

- **Claims:** the old rule set a family with no gain aside in 5.88%, 4.01%, 4.25% of cases and the corrected rule in 78.43%, 79.80%, 80.17% (30, 170, 620 companies; SIMULATED); both verdicts can hold at once from 3.2897 and 4.8418 standard errors on, with probabilities 0.9743 and 0.9390 in the plan's example; the precision of the noise floor with 200 and 2,200 copies (2.8% to 9.0%; 4.2% to 6.0%; smallest p 0.00498).
- **Check:** replay of check programs 2b and 2a; blind set 1 for the overlap. **Holds.** The helper added that 3.2897 and 4.8418 are bounds that are approached and not reached. Lines 5, 8 and 11 of the saved output of 2b hold both sets of shares, so the two citations of the plan (lines 190 and 358) do not contradict each other.
- **Added after the mend of 2a (section 8), SIMULATED: a second run.** The corrected run of 2a repeats the simulations of 2b with other random numbers. Its false-discovery line prints the same two values as 2b (0.00069 and 8). In the second run a family with no gain is set aside by the old rule in 6.25%, 4.28% and 3.90% of cases (2b: 5.88%, 4.01%, 4.25%) and by the corrected rule in 77.99%, 79.64% and 79.50% (2b: 78.43%, 79.80%, 80.17%), with 30, 170 and 620 companies. Of the 27 shares of the nine lines, each set beside 2b's share, 21 have a standard error of the difference that is not zero; the largest difference is 2.30 such standard errors (the old rule at 170 companies when the gain equals the smallest gain worth collecting: 0.24% against 0.14%), the next are 1.96, 1.80 and 1.55. One of 21 beyond 2 standard errors is about what chance alone gives (21 × 0.046 = 0.96); the three shares of a line come from the same simulated studies, so the 21 are not independent. **The plan's rounded statements of line 190 hold in a second run.** The second decimal of each percentage is that of one run.
- **Added, not simulated: the precision of the noise floor (plan line 356).** A floor that is interpolated between two neighbouring sorted values lies between them, so the share above it lies between two Beta-distributed shares, whatever the distribution of the gains; for normal gains its distribution follows from one numerical integral (derivation in the docstrings of `floor_exceedance_brackets` and `probability_share_above_floor_at_most`; tested against the closed form at both ends and against a simulation). With 200 copies the true share above the estimated floor lies in 95% of cases between 2.76% and 8.96% (mean 5.45%); with 2,200 copies between 4.17% and 5.99% (mean 5.04%). The plan's 2.8%, 9.0%, 4.2% and 6.0% are these values rounded to one decimal, and its smallest p-values are 1/201 = 0.00498 and 1/2,201 = 0.00045. **Holds, now without simulation.** The nine simulated values of part A (20,000 simulated floors each) lie within 1.11 simulation standard errors of the computed values (`replays/closed-form brackets for part A of plan_check_2a, output of 2026-12-11.txt`).

### 5.6 The range for a stratum that was not sampled (plan lines 20, 359, 495, 782, 800; frozen G1-23: adaptive rule, bar 0.88, 40,000 draws)

- **Claims:** the adaptive rule covers in 0.898 to 1.000 of cases (10,000 draws) and 0.8951 at its lowest with 40,000 draws, for the plan's design of 12 strata; the simpler rule covers as little as 0.769.
- **Check:** replay of check program 4 (identical); my runs with the same functions at other designs (`tools/coverage_at_other_designs.py`, SIMULATED):

| Design (SIMULATED) | Adaptive rule, lowest coverage | Simple rule with 1.6449 | Simple rule with the t quantile (Higgins and others) |
| :- | :- | :- | :- |
| The plan's 12 strata, 10,000 draws | 0.8976 | 0.7743 | 0.8022 |
| The 4 Taiwan strata of 60, 10,000 draws | 0.9352 | 0.7634 | 0.8999 |
| The batch as drawn, 26 strata (4 of 60, 1 of 30, 21 of 5), 10,000 draws | 0.8875 | 0.7910 | 0.8006 |
| The batch as drawn, 40,000 draws (the frozen number), four values of the spread between strata | 0.8870 (Monte Carlo standard error 0.0016) | 0.7865 | 0.7973 |

- **Verdict:** the plan's numbers hold. For the design that was actually drawn the frozen rule passes its bar of 0.88 narrowly (0.8870) in this preview, and the published t-quantile interval would not. **Limit:** the preview assumes the plan's spread between companies (0.02 × √30 per company); the run with the real standard errors, which plan line 495 requires before Gate 2, is still owed.

### 5.7 Selecting sets that hold economy-level series (plan lines 19, 516, 779; frozen G1-20 Option 3)

- **Claims:** a set with 1 real and 10 no-information series beats the clean set in 2.5% of SIMULATED datasets under validation by blocks of time and in 100% under validation by company (check program 4: identical on replay). 20 no-information series take up 68.4% of the most that any month-level series can give (no program named; my log entry 104).
- **Check of the 68.4%:** `tools/simulated_caveats_of_the_plan.py noise-series` rebuilds that simulation (SIMULATED): 0.708 and 0.687 with 300 draws and two seeds, 0.691 (95% interval 0.687 to 0.695) with 3,000 draws. **Holds as "about 69%"; the digit after the 8 is not supported.** Under validation by blocks of time the same 20 series lose 0.042 score per entry, which supports the frozen choice that time blocks decide such sets.

### 5.8 Months drawn anew (plan line 351: "about 6x"; my log entry 105)

- **Check:** `simulated_caveats_of_the_plan.py new-months` (SIMULATED, 2,000 replications, two seeds): the spread of the estimated gain over replications is 5.2 to 6.9 times the spread that resampling companies shows, when the months are drawn anew; it is 0.98 to 1.05 times with one fixed path of months. **Holds in size; the second digit moves with the seed and the effect.** The effective number of companies is then 1.3 to 2.3 of 60: resampling companies alone understates the uncertainty of anything that all companies share in a month.

### 5.9 The winner rule (plan lines 23, 521, 523; frozen G1-19; `core/scoring.py`)

- **The rule:** among the models whose score lies within 0.67448975 standard errors of the paired difference to the highest score, the cheapest wins.
- **What it does, in numbers** (my derivation; `side calculations`, part `winner-rule-simulation`, run with the pipeline's own function, SIMULATED, 4,000 datasets of 200 companies): with two candidates, a cheaper model that is truly worse by 0, 0.5, 1, 2, 3 standard errors is named winner with probability 0.7500, 0.5693, 0.3724, 0.0925, 0.0100 (simulated 0.7428, 0.5595, 0.3633, 0.0907, 0.0100). So the rule leans toward the cheaper model on purpose, and the size of the lean is now known: a model one standard error worse wins in 37% of cases.
- **Defect 1, company sets:** G1-19 says the comparison is made on identical companies. The function compares on the companies the two candidates share and scores each candidate on its own companies. In a made-up case (part `winner-rule-company-sets`) a cheap model that is worse on both shared companies (−1.60 against −0.95) is named both highest and winner because it has four easy companies of its own. With one shared company the function raises an error; with two it raises none. It should refuse candidates whose company sets differ.
- **Defect 2, ties:** for an exact tie of the highest score the function takes the lower cost and then the name that sorts last; plan line 521 orders lowest cost, fewest families, alphabetical name. The step "fewest families" is absent.
- **Scope:** no program calls the function yet except its tests.

### 5.10 The score on the pair (m, w) (plan lines 46, 590; frozen G1-19; `core/scoring.py`)

- **Claim:** the score of the joint density is the same in the coordinates (log high over anchor, log low over anchor) and (m, w). **Check:** blind set 2: the Jacobian has determinant −1, so the two scores are identical. **Holds.**
- **Follows, four points the plan and the frozen file do not state:**
  1. The two separate scores for m and for w (a frozen diagnostic) add up to the joint score only if the model takes m and w as independent.
  2. w cannot be negative. A normal density on (m, w) puts the share Φ(−mean of w ÷ spread of w) on impossible values. A density that is confined to w ≥ 0 scores higher by −log10 of the remaining share: 0.0044, 0.0223, 0.0458 score per entry for shares of 1%, 5%, 10%. The first equals the plan's own example of the smallest gain worth collecting (0.0043), so the choice of the density family can outweigh a measure family.
  3. The logarithm is the natural one in the code; the frozen text says "log". Another base shifts every model's score by the same amount (−2 × log10 of the factor), so differences between models are safe, and a guess stated as an absolute score is not unless the base is fixed.
  4. A month whose highest and lowest price are equal gives w = 0 (0 such months in the 3,568 fetched training-side rows; file 2, S-13). No rule covers it.
- The anchor must be the split-adjusted close; Alpha Vantage's adjusted close also removes dividends (file 2, S-12).

### 5.11 Weights and effective numbers (plan lines 351, 362; frozen G1-19, G1-24 `n_eff_min` 30; the sample file)

- **Check:** blind set 2 (two-phase sampling) and the split file (`side calculations`, part `training-share`).
- The recorded weight is training-side count ÷ batch count of the stratum. For a statement about the whole frame the weight is stratum size ÷ batch count. The two give the same weighted mean only when the training share is the same in every stratum; it runs from 0.797546 to 0.801724 over the 26 strata (20% rounded half up), so the weights differ by at most 0.52% relative to each other. **Negligible, but not equal.**
- For a part of the batch that has been fetched so far, neither is right (file 2, S-6: off by factors of 30, 3.75 and 5).
- `n_eff` stands for two different quantities in the plan (line 351: n ÷ (1 + (n − 1) × 0.05), which never exceeds 20; line 362: (Σw)² ÷ Σw²). The frozen `n_eff_min` of 30 can only be the second, which is also what `core/scoring.py` computes; the frozen file does not say so.

### 5.12 The split, the draws, and the counts behind them (plan lines 120, 435; frozen G1-05, G1-07)

- The split and draws are reproduced exactly (file 2, section 1: 0 rows differ in 11,681). The binomial numbers of the alternative draw by identifier (mean 12 of 60; 7 to 17; P(test side below 30) = 0.4675 at 150 companies) and the rounding examples hold (blind set 2); they no longer apply, because the exact stratified draw was frozen and 0 of 26 strata deviate from 20% rounded half up.
- **The very complete stratum:** the frozen rule (tagged reporter, at least 9 of 12 anchor items present in at least 80% of fiscal years, at least 5 fiscal years) gives 3,299 companies; my recomputation from the three columns agrees in all 11,681 rows. The plan's two wordings would have given 145 companies (line 350: every item in at least 90% of fiscal years) or 420 (line 766 read as 11 of 12 items). So the frozen rule is far looser than the plan's text: a company can lack 3 of the 12 items. The plan's reason on line 350 also computes with 10 items where it names 12 (0.9^10 = 34.9%; with 12 it is 28.2%).

### 5.13 Requests and days (plan lines 352 to 354, 618 to 632; frozen G1-08)

- The plan's day counts (30, 59, 88 days and their neighbours) hold (blind set 2). They describe the old batch of 730 or 750 companies and no longer apply.
- On 2026-12-11 the download index holds 23 Alpha Vantage calls, below the allowance of 25 (file 2). The frozen "at most 35 US companies in 72 hours" is consistent with (3 × 25 − 5) ÷ 2; the file does not say how it was computed, and I did not find its derivation.

### 5.14 The deflation benchmark (frozen G1-21; `core/deflation_stability.py`; the other tool's methodology document)

- **Check:** I ran `run_full_g1_21_empirical_audit` on the Stage 2 files (`replays/replay of the G1-21 deflation audit function …`). **Every number of the document's two tables that I compared is reproduced** (12 currency rows; the US deflator table; M1 from 4,856.4 to 16,312.5 billion in May 2020, +235.9%).
- **Finding 1, circular benchmark:** the "0.0% / 0.0%" error of the chosen method is not measured. The benchmark firm's value is defined as growing exactly with the local price index, and the record of the chosen method is written as constants in the code. The benchmark shows what each method holds constant; it cannot show that the chosen method is the more accurate one.
- **Finding 2, the error of the Taiwan tier is understated:** the frozen file says the interpolated annual index was "cross-validated 0.59%-0.83%" against the monthly index, and the document calls that a median over 17 economies. Recomputed: 16 currencies have a value; the 12-month spread runs from 0.38% (CHF) to 2.15% (INR) with median 0.74%; 0.59% and 0.83% are the values of two rows (CAD, CNY). For Taiwan itself, the only currency that uses this tier, no measurement exists, because the monthly index is what is missing there.
- **Questions that are the student's** (section 11): the base year 2025 and the fixed 2025 exchange rate lie after the 2018-12 cutoff; the benchmark used economy series through 2026-10, inside the months that G1-11 to G1-18 keep closed.

### 5.15 Calendar flags (the calendar file; sources in section 4)

- Taiwan's limit 7% to 10% on 2015-06-01: **flag correct.** M1 from May 2020: **flag correct.**
- Not represented: the halved down-limit of October 2008 (by a search summary only: from Monday 2008-10-13 to Friday 2008-10-24; the weekdays are computed, the dates are the summary's), which bounds the lowest price of that month for every Taiwan stock; and the change of 2026-07-28 to the components of M2.
- `asc842_regime` switches at 2019-01 for every company; the exact date depends on the company's fiscal year and filer status (file 2, S-10).

### 5.16 Reproduction rules that a program can check today (plan section 12; file 2)

- One run record per run: **not met** for the lock run (file 2, S-1 to S-3). Python 3.14.10: the pipeline ran under 3.10.12, with the same split under both (S-11). Seed recorded by the student: the seed stands in no log entry (S-5).

### 5.17 Numbers of the plan that stand in no saved check output

Of the 345 strong numbers, 108 occurrences (25 distinct values) stand in no saved output of the five check programs: 12 are years, 3 are names (SHA-256, IEEE-754, Python 3.14), 4 are provider figures carried from the third version (49,617; 110,707; 6,080; 2,052), and 6 are computed: 323 months, 16.31, 3.197 and 0.00694 (all four confirmed by the blind derivation), 68.4 (5.7) and 99.99 (5.4).

### 5.18 The placebo centre in one simulated world and in many (plan lines 212 to 214)

Added on 2026-12-11 after the mend of `plan_check_2a` (section 8). Everything here is SIMULATED.

- **Claims of plan line 213** (from part C of `plan_check_2b`): series without information gained in 94% of 2,000 cases under validation by company with a straight-line model (centre +0.0012, floor +0.0078 score per entry) and in 100% with a 12-bin model (centre +0.0054, floor +0.0123; "month-tag ceiling" 0.0390, the gain of the common part itself); under validation by blocks of time the centre was −0.0016; resampling companies gave a spread of 0.00017, about 16 times narrower than the spread 0.00266 across the 2,000 series. **Claims of line 214** (part D): families without a company-specific effect scored +0.0210 on average, the same as their placebo centre, and exceeded their floor in 6.0% of 300 repetitions.
- **What part C is.** ONE simulated world per run: one common month-level series and one pair of company panels (100 + 100 companies, 192 months), and in that world 2,000 placebo series. The "2,000 cases" are 2,000 series in one world, not 2,000 worlds. Part D is different: each of its 300 repetitions draws its own world.
- **Check 1, a second world:** the corrected run of 2a (third column of the table). Part D in that run: floor exceeded in 6.3% of 300 repetitions (2b: 6.0%; the difference is 0.15 standard errors), mean gain +0.01873 against a mean placebo centre of +0.01880 (2b: +0.02100 against +0.02104).
- **Check 2, 1,000 worlds:** `tools/simulated_caveats_of_the_plan.py worlds-of-part-c` calls the function of part C of the mended copy once per world, each world with a random stream of its own (seed 20261211, 2,000 placebo series per world, 1,266 seconds). Output: `replays/part C of plan_check_2a over 1000 simulated worlds (SIMULATED), output of 2026-12-11.txt`.

| Quantity (score per entry, unless a share or a ratio) | Plan line 213: the world of 2b | The second world | Median over the 1,000 worlds | 5th to 95th percentile over the 1,000 worlds | Share of the 1,000 worlds with a value at or below the plan's |
| :- | :- | :- | :- | :- | :- |
| Placebo centre, by company, straight line | +0.00118 | +0.00264 | +0.00141 | +0.00045 to +0.00388 | 39.3% |
| Noise floor, by company, straight line | +0.00779 | +0.01638 | +0.00908 | +0.00330 to +0.02287 | 39.8% |
| Share of the 2,000 placebo series with a gain above zero, by company, straight line | 0.944 | 0.965 | 0.953 | 0.9065 to 0.976 (smallest 0.8125) | 33.2% |
| Placebo centre, by company, 12 bins | +0.00541 | +0.00892 | +0.00554 | +0.00251 to +0.01150 | 48.2% |
| Noise floor, by company, 12 bins | +0.01229 | +0.02180 | +0.01340 | +0.00560 to +0.02975 | 44.0% |
| Share with a gain above zero, by company, 12 bins | 1.000 | 1.000 | 1.000 | 0.9995 to 1.000 (smallest 0.9975) | not asked |
| Gain of the common part itself | +0.03898 | not printed by 2a | +0.03747 | +0.01973 to +0.06875 | 55.2% |
| Placebo centre, by blocks of time | −0.00159 | −0.00019 | −0.00156 | −0.00742 to +0.00017 (75th percentile −0.00057) | 49.5% |
| Spread of one placebo series' gain from resampling companies | 0.00017 | 0.00072 | 0.00022 | 0.00002 to 0.00064 | 38.9% |
| Spread of the gains across the 2,000 placebo series | 0.00266 | 0.00556 | 0.00307 | 0.00111 to 0.00757 | 39.7% |
| The second spread divided by the first | 15.6 ("about 16") | 7.7 | 13.0 | 4.6 to 133.5 (smallest 1.97, largest 1,727) | 57.9% (at 16) |

- **Verdict on line 213, in kind: holds.** In every one of the 1,000 worlds at least 81% of the series without information gained under validation by company with the straight-line model, and at least 99.75% with 12 bins. In every world the spread across series was larger than the spread from resampling companies, by a factor of at least 1.97. Under validation by blocks of time the centre was negative up to the 75th percentile of the worlds and positive at the 95th. A series that truly follows the common part beat at least 99.95% of the placebo series in every world (straight-line model).
- **Verdict on line 213, its digits: those of one world.** The world of 2b lies near the middle of the 1,000 (between the 33% and the 58% point for the ten quantities asked); the second world lies high (between the 77% and the 97% point for the eight quantities asked). Between the 5th and the 95th percentile of the worlds the centre and the floor differ by factors of about 5 to 9. Measured against the gain of the common part in the same world they are steadier: the centre is 3.9% of it with the straight-line model (5th to 95th percentile 2.0% to 6.3%) and 14.8% with 12 bins (12.0% to 17.5%); the floor is 24.5% (14.8% to 35.6%) and 36.0% (26.7% to 45.6%).
- **Verdict on line 214: holds** in the second run (above).
- **The digits steer no computation that I found.** None of the nine values of lines 213 and 214 stands in the frozen file, and no program, JSON file or table under `Data pipeline/` holds 0.00266 or 0.0078 (text search for these two). In the plan they illustrate why the placebo centre is subtracted; the centre and the floor of the real analysis are computed on the real data.
- **Limits of part C, seen in its code** (the helper named them; I confirmed each in the mended copy): the "spread from resampling companies" resamples the held-out companies only, for the first placebo series only, with the fit on the training companies held fixed, so it leaves out the variation from the training side and from the months; when that spread is near zero the ratio becomes very large (largest 1,727). In part D a placebo copy permutes all 120 companies, so on average one company per copy keeps its own series. The whole program draws from one shared generator, so every later part depends on the draws of the earlier parts; that is why the corrected 2a and 2b give different numbers from the same seed.
- **Not done:** the share of worlds with a negative centre under blocks of time was not asked of the program (it lies between 75% and 95%). Part D was not run over more than the two sets of 300 repetitions. Other sizes of the world (months, companies, persistence) were not varied.
- **The student's decision:** section 11, item 9.

## 6. The 20 rows of possible contradictions

Listed by the four readers (16 distinct pairs; quotations exact on both sides). My judgement:

| Rows | Lines | Judgement |
| :- | :- | :- |
| A-X02 | 33, 64 | Slip: the example spans 61 months, the bound is 60 |
| B-X04 | 350 | Slip: 12 items named, 10 used in the arithmetic |
| B-X09 | 354, 352 | Slip: 150 of 750 is 20%, 150 of 730 is 20.5%; moot since the batch changed |
| B-X07 | 351, 362 | One symbol for two quantities (5.11) |
| B-X05 | 350, 766 | Two different rules; the frozen G1-07 rule is a third and governs (5.12) |
| A-X01, B-X06 | 21, 321, 196 | Settled by the frozen G1-22: primary tests only, secondary cells apart |
| A-X03 | 61, 806 | Settled by the frozen G1-13: such inputs are masked |
| D-X07 | 782, 800 | Settled by the frozen G1-23 Option 2 |
| B-X08 | 358, 190 | No contradiction (5.5) |
| B-X01 to B-X03, D-X01 to D-X03 | 266, 267, 275, 688 | No contradiction: a provider's limit beside the pipeline's own slower pacing; the plan does not say that these are two things |
| C-X01 | 409, 417 | Open: the attributes of the stratum for models differ between the two places (see file 2, S-9) |
| D-X04 | 806, 159 | Open: the second view refits on pairs that the loader refuses |
| D-X05 | 685, 395 | Open: only the final scoring program may read the test side, yet Stage 4 downloads and checks test-side files |
| D-X06 | 687, 638 | Open, moot while Tiingo is not used: a purge step against "no other program deletes" |

## 7. The revisions

**(i) Places of my second audit whose mending rests on a number** (file 1 has all 49 places):

| Place | What was mended | Decided by | Verdict |
| :- | :- | :- | :- |
| 2 | Rank-1 gains 0.822, 0.849, 0.880; ranks 4, 7, 14 with 2,200 copies | blind set 1 | holds |
| 4 | P(test side below 30) = 0.4675 at 150 companies; the guarantee only for the exact draw | blind set 2 | holds |
| 5 | Exact ties broken at full precision before the tool is called | reading of `core/scoring.py` | the plan is mended; the code differs from it (5.9) |
| 6 | Coverage bar and draws as the student's choice; pass at bar − 3 standard errors | replay and new runs | holds (5.6) |
| 13 | `k_max` with the options 5 and 10 | blind set 2 | holds (5.4) |
| 18 | 12,880 = 0.80 × 16,100; correlation 0.05 as an assumption; "about 6x" | blind set 1; new simulation | holds (5.2, 5.8) |
| 22 | Decimal rounding half up; exchange rate and purchasing-power rate as separate options | blind set 2; split replay | rounding holds; the options were replaced by the three-tier deflation at Gate 1 |
| 27 | 18, 27, 28 scores | blind set 1 | holds |

**(ii) Numbers the other tool wrote in while revising:** 16.31, 3.197 and 0.00694 stood in no saved output and are confirmed (5.17); the tables of the two-stage rule and of the coverage hold on replay (5.4, 5.6); 99.99% is a ratio of rounded numbers; 68.4% and "about 6x" came from two simulations of mine that were never saved, and are now reproducible (5.7, 5.8).

**(iii) What Gate 1 changed:** the very complete rule (5.12), the batch design (5.2, 5.6, 5.11 and file 2, S-6 and S-7), the winner rule (5.9), the score target (5.10), the three-tier deflation (5.14), the copies rule without its number of tests (5.3), the thresholds (5.1, 5.11). None of these stands in the plan file (file 2, S-8).

## 8. My own mistakes, found in this work

1. My second audit cited wrong line numbers for its item aa (lines 3 and 5 are right).
2. `plan_check_2a` (my program of 2026-12-07) prints its first part and then stops with exit code 1: its line 18 holds `10%:` inside a string that is formatted with `%`. My first description of this (in this report as it stood at 14:53) was incomplete in two ways: the stop was already documented in the README of the plan folder (its line 29), and `plan_check_2b`, written the same day, is the corrected and revised rerun of the remainder, so the project never lacked a number. **Mended on 2026-12-11 at the student's word of 15:10:51 (log entry 174), without touching the project file**, which the plan, that README and the catalog name as preserved history. (i) The original with the one character corrected in a stream runs to its end (exit 0, 29 lines; `replays/plan_check_2a with the one-character correction applied in a stream, output of 2026-12-11.txt`); its first part is identical to the session's saved output. (ii) `mended plan_check_2a/plan_check_2a_mended.py` is the same program written as functions that receive what they use, with tests; written by the helper `program-writer` (model named fable, effort high; started on claude-fable-5-2; effort at the end high; call `a35f61cc5397611ff`, 15:23:49 to 15:35:56 +0800, copied from the record of helper calls). I ran it: its default output is identical byte for byte to (i), and its 22 tests pass. **What the corrected run shows (all SIMULATED; `replays/corrected run of plan_check_2a against the saved outputs of 2a and 2b, pair by pair (SIMULATED), output of 2026-12-11.txt`):** the shares of the verdict rules (plan line 190) agree with those of 2b within simulation error (27 pairs of shares; largest difference 2.30 standard errors). The numbers of plan line 213 belong to ONE simulated world; in the second world they were about twice as large (placebo centre +0.00264 against +0.00118 score per entry; floor +0.01638 against +0.00779; the spread across series was 7.7 times the spread from resampling companies, against 15.6), while the statements in kind held in both worlds. Plan line 214 held (6.3% against 6.0% of 300 repetitions). **Part A without simulation (plan line 356; `replays/closed-form brackets for part A of plan_check_2a, output of 2026-12-11.txt`):** for normal gains the true share above the estimated floor lies in 95% of cases between 2.76% and 8.96% with 200 copies and between 4.17% and 5.99% with 2,200, which confirms the plan's 2.8%, 9.0%, 4.2% and 6.0%; the nine simulated values of part A lie within 1.11 simulation standard errors of these. A run of part C over 1,000 simulated worlds shows where the two worlds lie: the world of 2b near the middle, the second world high (5.18).
3. The simulations behind my log entries 104 and 105 (68.4%; 6.3x and 6.1x) were run inline and not saved, against the rule that programs write every number. They are saved now, and their last digits turned out not to be supported.
4. In this work: a pattern in `numbers_by_source.py` matched wrongly (its test found it; fixed before use); one run of `side_calculations_of_the_report.py training-share` named a column that does not exist and stopped (run again with the right name).
5. The check programs 2a and 2b of 2026-12-07 are flat scripts that draw from one generator at module level, although the coding standards of this repository (in git since 2026-11-19) ask for pure functions whenever possible. I read only 2a and 2b for this; whether check programs 1 and 3 have the same form I did not check. The mended copy is written as functions.
6. In the mend: my first rule for finding the numbers of a line took a piece "2" out of "2.5th percentile"; a test case showed it, and the rule was corrected before the comparison was saved. One of my new tests asserted a refusal where the function is right to answer (a single placebo copy is its own floor); the test was wrong and was replaced. A text search with a bounded-repetition pattern over the plan's long lines ran past its time limit; I stopped it (my own task) and read the lines directly.

## 9. What was not checked

- The 267 rule claims whose program does not exist yet (section 2), and the class of each inventory row.
- The verdicts of file 1 that rest on reading only.
- Parts of the pipeline's code that I did not read: `core/stratification.py`, `core/locks.py`, `core/units.py`, `run_data_pipeline.py` beyond its arguments, most of `tests/test_data_pipeline.py`; lines 660 to 870 of check program 4.
- The papers of section 4 marked "search summary" or "memory".
- The coverage of the frozen range rule with real standard errors (no gains exist yet).
- Anything on the test side beyond bookkeeping counts. I printed no price.
- For the mend of `plan_check_2a`: the helper's measurement of peak memory (about 350 megabytes for the default run of the mended copy) was not repeated by me. The numerical integral of 5.5 has no blind second derivation; it rests on three checks of its own: it equals the closed form at both ends of the weight, it agrees with a simulation of 6,000 samples at 20 copies, and at 200, 1,000 and 2,200 copies its values lie inside the closed-form brackets and within 1.11 simulation standard errors of the nine values that part A of the check program simulated. What 5.18 names as not done.

## 10. Who did what

- Main conversation (Claude Fable 5.2, effort max): the derivations of 5.3, 5.9, 5.10 and 5.11, the judgements of sections 5 to 7, the research, and the seven tools of `tools/` with their tests (72 tests passed at 14:53: 8, 17, 9, 4, 7, 9 and 18; after the mend 109 pass: 8, 17, 9, 4, 7, 23 and 41, where 14 of the 23 are the helper's, see below). By the delegation rule a program task that a brief can state completely goes to the helper `program-writer` (Fable 5.2 at effort high), which is equal in accuracy and costs less per task. I wrote these myself because each rested on files read in this conversation; that costs more tokens than the rule's first choice, not accuracy. In the mend I added two parts to `side_calculations_of_the_report.py` myself: `paired-numbers` (8 tests), which a brief could have stated and which therefore belonged to the helper by the rule (again a cost in tokens, not in accuracy), and `floor-precision-brackets` (15 tests), which holds a derivation in probability and is the main conversation's own kind of work.
- `program-writer` (model named fable, effort high; started on claude-fable-5-2; effort at the end high), one call (`a35f61cc5397611ff`, 15:23:49 to 15:35:56 +0800): the mended copy of `plan_check_2a` with its test file (22 tests), and the part `worlds-of-part-c` of `tools/simulated_caveats_of_the_plan.py` with 14 tests. Checked by me: the mended program read in full; its default output identical byte for byte to the original with the one character corrected in a stream, error output empty; its tests run with the reference (22 pass) and without it (21 pass, 1 skipped); the change to the tool read as a diff (one line of the old file replaced, the rest added); the tool's 23 tests pass; two older parts of the tool (`noise-series` with 300 draws, `new-months` with 2,000 replications) rerun, with output identical to the output saved before the helper's change; the status of the project folder, the hash of the original program and the absence of cache folders checked after the helper's work. Not repeated by me: its measurement of peak memory.
- `long-document-reader` (model named opus, effort high; started on claude-opus-5-5; effort at the end high), six calls: the two comparisons of file 1 and the four claim inventories (calls `a07fad78b3ef08456`, `aef3fd3249e268958`, `afb594b5a6a5b8495`, `a86294cb53993c9ba`, 13:59:26 to 14:09:57 +0800). Checked: every quotation by program; verdicts as said in section 2.
- `blind-checker` (model named fable, effort max; started on claude-fable-5-2; effort at the end max), two calls (`abaa6069b796731fd`, 14:09:06 to 14:28:37; `a52a0e67fe5d6ebbf`, 14:09:06 to 14:33:50 +0800). Checked: every value compared by program with the saved output and the plan; their own scripts report 152 and 188 internal checks without a failure (not rerun by me).
- Copied from the record of helper calls; the model each helper started on is the one of its definition.

## 11. Decisions that are the student's

I state what each option does and choose none.

1. **The seed.** `20261211` is frozen and used; no log entry records it as the student's. Confirming it in the log makes the record complete; leaving it changes nothing in the data.
2. **The primary tests.** Their list and number can be logged now or at Gate 2; logging before any family is scored is what keeps the false-discovery rate honest.
3. **Dependence between tests (5.3).** (a) Keep the 10% rule and state that it assumes positive dependence. (b) Divide the level by 1 + 1/2 + … + 1/m: valid under any dependence, about 5.6 times the copies for 144 tests, fewer discoveries. (c) Report both.
4. **The lean of the winner rule (5.9).** Keep it knowing the numbers, or narrow the band; the band is the student's own convention from the delegation rule.
5. **The density for w (5.10).** Part of the probability model: a normal density on (m, w) with its share on impossible values; a density confined to w ≥ 0; or the first with the second as a reported comparison. And the base of the logarithm, if the guess is stated as an absolute score.
6. **Taiwan's deflation tier (5.14).** Accept it with the measured range of 0.38% to 2.15% from other currencies, or have a monthly Taiwanese price index fetched to measure it for Taiwan.
7. **The 2025 base and the closed months (5.14).** Whether one constant per currency taken from 2025 counts as an input after the cutoff, and whether economy series of 2019 to 2022 may be analysed before the selection on earlier months is finished. Ratios, growth rates and ranks inside one currency are not affected by the constant.
8. **The plan file.** Whether the plan is brought in line with what Gate 1 changed (its head, the very complete rule, the batch, the deflation), and by whom.
9. **`plan_check_2a`.** Settled by the student's word of 2026-12-11 15:10:51 (log entry 174): mended outside the project folder (section 8, item 2). Open in its place: whether plan line 213 keeps the digits of one simulated world, gets ranges over many simulated worlds, or is worded in kind only. The plan file is not mine to change.

Things that are not choices but needs, for whoever writes the next programs: whole-number comparison in the false-discovery step (5.3); refusal of differing company sets and the plan's tie order in the winner function (5.9); weights from the companies actually used (5.11); the split-adjusted anchor and a rule for w = 0 (5.10); a run record per run (5.16); the coverage run with real standard errors before Gate 2 (5.6).

## Appendix: commands that reproduce the numbers

All from the repository root, with `PY="$HOME/Downloads/python_venv/.venv-3.14/bin/python"`, `F=` this folder, `A="Final Project/AI-designed Investment Models"`, under `ulimit -v 4000000` and `timeout`. `-B` keeps Python from writing a cache folder into the pipeline folder.

- Tests of the seven tools: `"$PY" -I -B "$F/tools/test_<name>.py"` for each.
- The mend (section 8, 5.5, 5.18), with `O=` the project's file `$A/Data collection plan/Checks of the numbers in the plan/plan_check_2a_precision_of_the_noise_floor.py`, `M="$F/mended plan_check_2a/plan_check_2a_mended.py"` and `S=` the saved output of the stream run in `replays/`:
  - the original with its one character corrected in a stream, the file itself unchanged: `sed '18s/false discoveries 10%:/false discoveries 10%%:/' "$O" | "$PY" -I -B -` (about 21 seconds);
  - the mended copy: `"$PY" -I -B "$M"`, compared with `cmp`; its tests: `PLAN_CHECK_2A_REFERENCE="$S" "$PY" -I -B "$F/mended plan_check_2a/test_plan_check_2a_mended.py"`;
  - pair by pair: `… side_calculations_of_the_report.py paired-numbers --first "<saved output of 2b>" --first-lines 5-10 --second "$S" --second-lines 8-13 --share-positions 2,3,4 --trials-first 20000 --trials-second 20000`; the files, lines and trials of all five blocks stand in the first line of each block of the saved output;
  - 5.5: `… side_calculations_of_the_report.py floor-precision-brackets --part-a-output "<saved output of the mended copy>" --lines 2-4 --simulated-floors 20000`;
  - 5.18: `"$PY" -I -B "$F/tools/simulated_caveats_of_the_plan.py" worlds-of-part-c --check-program "$M" --worlds 1000 --seed 20261211 --placebo-series 2000 --reference NAME=VALUE …` (the 18 references stand in the first line of the saved output; about 21 minutes).
- Section 2: `"$PY" -I -B "$F/tools/side_calculations_of_the_report.py" claims-inventory --table <the four claim tables> --document <the plan>`.
- 5.1: `… periods --window "LABEL=2019-01..2026-11" …`. 5.2: `… detectable-gain --companies 5,30,60,240`. 5.3: `… bh-float-ties --tests 144,800,1440,2880,16,9,14,37` and `… bh-harmonic-bound --tests 9,16,144`.
- 5.6: `"$PY" -I -B "$F/tools/coverage_at_other_designs.py" --check-program "$A/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py" --design "batch_1_as_drawn_26_strata=0.0141x4,0.02,0.049x21" --taus "0.010,0.030,0.060,0.200" --draws 40000 --seed 20261210`.
- 5.7 and 5.8: `"$PY" -I -B "$F/tools/simulated_caveats_of_the_plan.py" noise-series …` and `… new-months …` (the exact arguments stand in the first line of each block of the saved output).
- 5.9: `… side_calculations_of_the_report.py winner-rule-simulation --pipeline-dir "$A/Data pipeline"` and `… winner-rule-company-sets --pipeline-dir "$A/Data pipeline"`.
- 5.11 and 5.12: `… training-share --entity-master "$A/Data Downloads/Pipeline data/processed/locks/entity_master_v1.tsv" --count-column is_very_complete_v1` (counts of companies only). The counts 145 and 420 of 5.12 come from one `awk` line over the columns `sec_tagged_reporter` and `anchor_ge90_count` of the same file (12 of 12, and at least 11 of 12).
- Blind derivations against the texts: `"$PY" -I -B "$F/tools/values_against_printed_numbers.py" --values "<blind table>" --text "check4=<saved output of check program 4>" --text "plan=<the plan>"`.

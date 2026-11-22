# Methods and replication guide (healthcare variant)

Final project, Probability for AI. Written by the AI (Claude) on 2026-11-19 at the student's request (decision record, entries 117 and 118).

**Where this file lies.** Since 2026-11-21 this guide lies in the folder `Healthcare interventions/Comparison of Aggregate Health Metrics/`, which holds everything of this analysis method: the central script `aggregate_comparison.py`, the folders `Analysis`, `Data pipeline`, `Data splits` and `Central script`, and the note on data left out. Paths in this guide are written from that folder. The decision record (`AI use and decision record.md`), `AI-NOTES.md`, `SOURCES.md`, `requirements.txt`, `Analysis methods.md` and the folder `Data downloads` lie one folder up, in `Healthcare interventions/`. The move changed no result (section 8).

**What this file is for.** Another person, with or without an AI agent, should be able to repeat every number of this project's training analysis and then say "the same" or "not the same". The file lists the variables, the calculations, the assumptions, the data pipeline, the steps to repeat the work, and the numbers to compare with.

**Who decided what.** The student decided the question, the twelve outcomes, the bands, the version of each comparison, that the test score uses the difference itself and not a category (entry 126), that the gaps of the twelve outcomes are not combined (entry 128), that the redraws stay as the scripts make them (entry 130), and that households with three names on the lottery list are left out of the Oregon comparisons (entry 138). The student accepted the rule for the test sets in entry 130 and set lines at 5% for a clear result in entry 134, after having set none in entry 128. The AI wrote all code and filled gaps in the method; the student confirmed those gap-fills with cautions attached (entry 116). Numbers in brackets such as "(entry 86)" point to `AI use and decision record.md` in this folder.

**State of the project on 2026-11-20.**

- The training copies have been analysed. Until 2026-11-22, 10:51, no test set had been opened.
- **The test sets of the two studies were opened on 2026-11-22 at 10:51, and the accepted rule was applied to them** (decision record, entries 159 to 163). The student decided the opening and ordered the AI to carry it out. The results are in section 11. The test sets of the seven datasets that no result uses stay locked.
- **A repeat from a fresh clone of the repository was tested on 2026-11-22** (decision record, entries 169 to 171; section 8). One defect it showed was repaired in the central script: the tests of the pipeline need all nine datasets and are no longer started where one is absent (section 7.6). A file for reviewers lies one folder up: `../README.md`.
- **State on 2026-11-22, before the opening** (decision record, entries 159 to 162). The student ordered a last check of the methods against the goals, the run of the whole pipeline, and then the opening of the test sets of the two studies. The check, the repairs it led to and the runs are in entry 160 and in section 8. The student decided that their own baseline, "no effect", is their second-round guess, and the AI wrote it into the form at the student's instruction (section 9). The commit that holds this sentence was made before any test set was opened: `Data splits/test_set_opening_log.csv` in that commit holds its heading and no opening.
- **One central script runs every part of this method** (since 2026-11-21, decision record, entries 146 to 149): `aggregate_comparison.py`, described in section 7.6. The commands of sections 7.2 and 7.3 still work as written.
- **Data left out.** In the Oregon study, households with three names on the lottery list are left out of outcomes 7 to 12, on the training copy and on a test copy alike, by the student's decision (entries 138, 140 and 142). No data file was changed. A note for reviewers, with the reasons, the counts and what difference it makes, is `Data left out of the analysis.md` in this folder.
- The student decided on 2026-11-20 that the test score uses the difference itself, not three categories (entry 126). The AI wrote the rule for scoring on the test sets as a draft. On the same day the student decided that the twelve gaps are not combined, that no line for a clear result was set at that point, that the bands are neither tested nor adjusted, and that the first guesses are compared with the results in words (entry 128), **and then accepted the rule** and decided that the redraws stay as the scripts make them (entry 130; section 9). The student then set lines at 5% for a clear result (entry 134), and the AI wrote the program that applies the rule and rehearsed it on the training copies only (entry 135). The student decided that a result counts as clear only when both lines are crossed (entry 136), and that households with three names on the lottery list are left out of rows 7 to 12 (entry 138); the reference results of rows 7 to 12, the lines and every number that follows from them were calculated again (entry 139).
- All data is real. No data is simulated. Random numbers are used in two ways, each labelled where it happens: to redraw real rows for the standard errors, and, in `Analysis/14 Reward gap and scoring/`, `Analysis/24 Test rule without categories/`, `Analysis/25 Check of the description of the method/`, `Analysis/26 Which group gives which number/`, `Analysis/27 Lines at 5 percent/` and `Analysis/28 Program for the test rule/`, as simulated values that test a rule, a formula or a program. The simulated values are not saved.

**What other people can get.** The code, the saved outputs, the hash records and this guide were first committed to git on 2026-11-19 (decision record, entry 120). The state before the test sets were opened is commit `bed51a9` (2026-11-22, 10:50). The results on the test copies, their saved outputs and the documents that describe them were committed on 2026-11-22 at the student's order of entry 169, after a repeat from a fresh clone of the repository had been tested (section 8). Not committed are the data itself, the paper and the report the student downloaded, and the report notebook that the AI wrote in entry 168 (the student's order). `../README.md`, one folder up, tells a reviewer where each thing is and what is not in the repository. Publishing (a push to GitHub) is the student's step; the AI pushes nothing, and it did not check on 2026-11-22 whether the repository on GitHub can be read by others.

## Contents

1. What is compared
2. The variables
3. The calculations
4. Reference results
5. Assumptions, and what the checks found
6. The data pipeline in short
7. How to repeat the work
8. What was tested about this guide
9. What is open, and limits
10. Notes for an AI agent that helps with a repeat
11. Results on the test copies (2026-11-22)

## 1. What is compared

The goal, in the student's words (entry 107): "determining whether rewards for good health habits improve health metrics". The question uses two studies in which chance decided who was offered something (entries 54 and 95).

| | Illinois Workplace Wellness Study | Oregon Health Insurance Experiment |
|---|---|---|
| What chance decided | Whether an employee was eligible for a wellness programme with paid rewards | Whether a household was drawn in a lottery |
| What the lever group was offered | A health screening and an online health questionnaire, then wellness activities, with money for completing them ($50 to $350 for a full first year, by sub-group) and paid time off | The chance to apply for public health insurance (Medicaid) |
| What the control group got | No programme. It was invited to the later screenings and surveys | Nothing |
| Who is in the data | 4,834 employees of one university campus: 3,300 eligible, 1,534 control | 74,922 people on the lottery list; 20,745 of them were contacted for an in-person interview |
| What the comparison can show | The effect of **being offered** a rewarded programme | The effect of **being offered** coverage |

Neither study measures a punishment for a habit. Illinois does not isolate the reward: the eligible were offered the whole programme. Oregon tests coverage, not a reward (entry 95).

**The quantity.** For each of twelve outcomes, one number is calculated:

```
difference = (average or share in the lever group) − (average or share in the control group)
```

The direction is always lever group minus control group. People are compared by the group chance put them in, whether or not they took part. In the training copies, 56.2% of the eligible in Illinois completed the first step of the programme, and being drawn in Oregon raised the share ever on Medicaid by 23.8 percentage points.

## 2. The variables

### 2.1 Independent variable: the lever

The independent variable is the yes-or-no column that says which group chance put a person in. The project calls it the "lever". It is the only input of the student's model (entry 89). The project did not calculate it; it is used as stored.

| Study | Column | Where it is | Stored values | Set by |
|---|---|---|---|---|
| Illinois | `treat` | In each of the six files | 1 = eligible for the programme, 0 = control | The study, by chance, balanced within groups of job class, sex, age, salary and race |
| Oregon | `treatment` | `oregonhie_descriptive_vars.csv`; joined to the interview file on `person_id` | 1 = drawn in the lottery, 0 = not drawn | The lottery. The chance of being drawn depended on how many household members were on the list (`numhh_list`) |

### 2.2 Dependent variables: the twelve outcomes

All twelve have equal standing (entry 60). "Points" means percentage points. The rows used are counts of the training copies; for rows 7 to 12 they are the rows of households with one or two names on the lottery list (section 2.4).

| # | Study | Outcome | Unit | Training copy | Column | How the value is obtained | Rows used: lever, control |
|---|---|---|---|---|---|---|---|
| 1 | Illinois | Systolic blood pressure at the 2017 screening | mm Hg | `biometrics.csv` | `systolic_2017` | As stored | 1,131, 477 |
| 2 | Illinois | High blood pressure (130/80 or above) at the 2017 screening | points | `biometrics.csv` | `high_bp_2017` | As stored (0 or 100) | 1,131, 477 |
| 3 | Illinois | Average monthly medical spending, August 2016 to July 2017 | dollars a month | `claims.csv` | `spend_0816_0717` | As stored | 1,717, 802 |
| 4 | Illinois | Any medical spending, same months | points | `claims.csv` | `nonzero_spend_0816_0717` | Stored 0 or 1, multiplied by 100 | 1,717, 802 |
| 5 | Illinois | Any visit to a primary-care doctor, same months | points | `claims.csv` | `pcp_any_visits_0816_0717` | As stored (0 or 100) | 1,717, 802 |
| 6 | Illinois | Current smoker in the 2017 survey | points | `online_surveys.csv` | `cursmk_0717` | Stored 0 or 1, multiplied by 100 | 1,928, 919 |
| 7 | Oregon | Systolic blood pressure at the interview (average of three readings) | mm Hg | `oregonhie_inperson_vars.csv` | `bp_sar_inp` | As stored | 5,022, 4,665 |
| 8 | Oregon | High blood pressure (130/80 or above) at the interview | points | same | calculated | 100 if `bp_sar_inp` ≥ 130 or `bp_dar_inp` ≥ 80, else 0; only where both readings exist | 5,022, 4,665 |
| 9 | Oregon | Out-of-pocket medical spending in the 12 months before the interview | dollars a year | same | `tot_med_spend_other_inp` | As stored | 5,023, 4,660 |
| 10 | Oregon | Any out-of-pocket medical spending | points | same | `any_oop_spending_inp` | Stored 0 or 1, multiplied by 100 | 5,025, 4,665 |
| 11 | Oregon | Got all needed medical care | points | same | `needmet_med_inp` | Stored 0 or 1, multiplied by 100 | 5,034, 4,675 |
| 12 | Oregon | Cholesterol checked in the last 12 months | points | same | `chl_chk_inp` | Stored 0 or 1, multiplied by 100 | 4,679, 4,371 |

Notes on single outcomes:

- **Rows 2 and 8 use the same cut-off**, 130/80 (entry 59). The Illinois column is the study's own. In the training copy it equals the rule "systolic ≥ 130 or diastolic ≥ 80" in all 1,608 rows that have both readings. For Oregon the project calculates the flag with that rule.
- **Row 9** is the sum of what the person reported paying out of pocket for doctor visits, emergency care, outpatient surgery, hospital stays, prescription drugs and other services. The file's label for the column is "Total medical spending". According to the codebook, an answer given as a range was set to its midpoint and "more than $1000" was set to $1000, so the average is a lower bound (entries 58 and 62).
- **Rows 3 to 5** exist for the employees in one health plan, about two thirds of all. **Rows 1 and 2** exist only for people who came to the 2017 screening. **Row 6** exists only for people who answered the 2017 survey. **Rows 7 to 12** exist only for people who completed the interview.

### 2.3 Other columns that enter the calculation

| Column | Training copy | Used for | Rows |
|---|---|---|---|
| `spend_0715_0716` | `claims.csv` | Earlier value of outcome 3 (average monthly spending, July 2015 to July 2016) | 3 |
| `nonzero_spend_0715_0716` | `claims.csv` | Earlier value of outcome 4 (stored 0 or 1) | 4 |
| `pcp_any_visits_1015_0716` | `claims.csv` | Earlier value of outcome 5 (October 2015 to July 2016; stored 0 or 100) | 5 |
| `cursmk_0716` | `online_surveys.csv` | Earlier value of outcome 6 (2016 survey; stored 0 or 1) | 6 |
| `covg_0816_0717` | `claims.csv` | Weight: share of the months August 2016 to July 2017 with health coverage (between 1/12 and 1) | 3 |
| `weight_total_inp` | `oregonhie_inperson_vars.csv` | Survey weight of the interview | 7 to 12 |
| `person_id` | both Oregon files | Joins the interview file to the descriptive file, one row to one row | 7 to 12 |
| `household_id` | `oregonhie_descriptive_vars.csv` | The unit that was drawn; the unit of the redraws | 7 to 12 |
| `numhh_list` | `oregonhie_descriptive_vars.csv` | Number of household members on the lottery list (1, 2 or 3); comparisons are made inside the values 1 and 2, and rows with the value 3 are not used (section 2.4) | 7 to 12 |
| `bp_dar_inp` | `oregonhie_inperson_vars.csv` | Diastolic blood pressure, for the flag of outcome 8 | 8 |

The Illinois blood pressure outcomes have no earlier value that could be used: the control group was not screened in 2016.

### 2.4 Rules that hold for every outcome

- **Which rows.** A row is used if every column that the outcome's calculation needs is filled: the outcome, and where they apply the earlier value and the weight. No value is filled in for a missing one.
- **Yes-or-no columns** are put on the scale 0 and 100, so that an average is a share in percent and a difference is in percentage points. This holds for the earlier values of rows 4 to 6 too, so the slopes of section 4.1 are on that scale for both values.
- **Number type.** Every value is turned into a 64-bit decimal number before anything is multiplied or summed. Several columns are stored as 32-bit numbers, among them the Oregon weights, the Illinois spending columns and the Oregon identifiers `person_id` and `household_id` (whole numbers small enough to be stored exactly).
- **No other column is used.** Age, sex and other characteristics do not enter. Neither do the Illinois assignment strata (section 5, C6).
- **Illinois files stand alone.** The six Illinois files cannot be linked to each other and list people in different orders. Each outcome is calculated inside its own file.
- **Names for the loader.** `health_data.load_training("illinois_wellness", file)` and `health_data.load_training("oregon_health_insurance", file)` give the training copies named in sections 2.2 and 2.3. In the three Illinois copies used here and in the Oregon descriptive copy, every row has a lever value of 0 or 1.
- **Oregon households.** A household's group and list size are the `treatment` and `numhh_list` of its members. In the training copy no household has two values of either.
- **Oregon: households with three names on the list are left out** (student, entries 138 and 142; note for reviewers: `Data left out of the analysis.md`). A row whose `numhh_list` is 3 is not used in rows 7 to 12. In the training copy these are, among the rows with a value and a weight, 13 persons of 6 drawn households and 2 persons of 1 not-drawn household (12 and 2 persons for row 11). The rows stay in the training copy and in the downloaded files: they are left out where the comparisons are put together (`adopted_jobs.jobs`), so the same rule holds for any copy the calculation is given. On the test side the interview file holds 12 persons of 4 drawn three-name households and no not-drawn one, so no difference could be calculated inside that size on a test copy in any case; this was counted from the split's unit table and row map, which hold no outcome, without reading the test copy (`Analysis/29 Three-name households/`, entry 141). Scripts written before the decision that build the Oregon comparison themselves (`Analysis/09` to `Analysis/21`) still include these households; their Oregon numbers differ a little from the reference results (decision record, entry 139).
- **Oregon join.** All 16,466 rows of the interview training copy find their row in the descriptive training copy. All 16,466 have a weight; 5,569 weights are exactly 0, and none of those rows has an outcome value.

## 3. The calculations

Three versions are used. Which outcome gets which version was decided by the student (entries 75 to 86, 103 and 116).

| Rows | Version | Why this version |
|---|---|---|
| 1, 2 | Plain difference | No earlier value exists for the control group |
| 3 to 6 | Adjusted for the earlier value; row 3 also weighted by months of coverage | The file holds the same measure from before the programme (entry 103). Average spending is measured with less noise for people with more covered months (entry 81) |
| 7 to 12 | Survey weights, inside each household size; households with three names on the list left out | The provider's guide requires weights and household size (entry 86). The student left the three-name households out (entry 138) |

### 3.1 Plain difference (rows 1 and 2)

```
difference = average of the outcome over the lever rows − average over the control rows
```

### 3.2 Adjusted for the earlier value (rows 3 to 6)

Plain words: if one group already had higher values before the programme, part of a later difference is not caused by the programme. The adjustment removes the part that the earlier difference predicts. It fits one straight line through both groups,

```
later value = start + change × lever + slope × earlier value
```

by least squares. The reported number is `change`. The same number comes out of the following sums, which is how the code calculates it. `y` is the later value, `x` the earlier value, `w` the weight (1 for rows 4 to 6; `covg_0816_0717` for row 3), `g` the group (1 = lever, 0 = control):

```
for each group g:
    W_g    = sum of w
    ybar_g = sum of w·y / W_g
    xbar_g = sum of w·x / W_g
    Sxy_g  = sum of w·x·y − (sum of w·x) · (sum of w·y) / W_g
    Sxx_g  = sum of w·x·x − (sum of w·x)² / W_g

slope               = (Sxy_1 + Sxy_0) / (Sxx_1 + Sxx_0)
adjusted difference = (ybar_1 − ybar_0) − slope × (xbar_1 − xbar_0)
```

The slope is one number for both groups, fitted inside the groups. For row 3 the one weight per person is used for the later and for the earlier value.

### 3.3 Survey weights, inside each household size (rows 7 to 12)

Plain words: a household with two names on the list was more likely to be drawn than a household with one. So drawn and not-drawn people are compared only with people of the same list size, and the comparisons of the list sizes are then combined. Two list sizes are used, one name and two names; households with three names are left out (section 2.4). The survey weight makes the people who were interviewed stand for all who were sampled.

`y` is the outcome, `w` the weight `weight_total_inp`, `c` the list size (1 or 2), `g` the group:

```
for each list size c and each group g:
    A_cg = sum of w·y over the rows
    B_cg = sum of w   over the rows

difference_c = A_c1 / B_c1 − A_c0 / B_c0
difference   = sum over c of difference_c × (B_c1 + B_c0)  /  sum over c of (B_c1 + B_c0)
```

Each list size counts by its share of all summed weights.

### 3.4 The standard error, by redraws

Plain words: the standard error says how far a difference would move if the same study were run on other people. It is measured by drawing new sets of people from the people at hand, many times, and recalculating the difference each time. The spread of those recalculated differences is the standard error. (The usual name of this method is the bootstrap. It is not on the course's list of taught tools.)

The settings were chosen by the AI and confirmed by the student (entries 104, 106 and 116).

- **2,000 redraws** per outcome.
- **What is drawn.** Illinois: persons. Oregon: households, because a household was drawn or not as a whole.
- **Where.** Inside each study group, so both group sizes stay as they are. In Oregon also inside each list size.
- **How.** With replacement: a unit can be drawn more than once. As many units are drawn as the group has.
- **What is recalculated.** The whole calculation of section 3.1, 3.2 or 3.3. For rows 3 to 6 the slope is fitted again on every redraw. For rows 7 to 12 the weights that combine the list sizes are those of the redraw.
- **Standard error** = standard deviation of the 2,000 recalculated differences, with 1,999 in the denominator.

**Two other ways of redrawing, calculated for comparison only (decision record, entries 128 and 129).** The student's own description of the method names redraws "from the control group". `Analysis/25 Check of the description of the method/` therefore calculates the spread of each difference twice more: with both groups drawn from the units of the control group only, and with both groups drawn from all units pooled. Both build "no effect" in. Neither replaces the way above, and the reference results are unchanged. **The student decided to keep the way above, each group redrawn from itself (entry 130).**

**Why this method, what it assumes, and why each group is redrawn from itself** (asked by the student in entry 130; numbers in `Analysis/26 Which group gives which number/`).

*Why redraws.* The student ordered a check of how far chance could move each difference (entry 84) and named no method. The AI chose redraws (entry 85) and recorded the choice, not its reasons. The reasons below were written on 2026-11-20, after the fact.

1. One method fits all twelve comparisons. They are calculated in three ways (sections 3.1 to 3.3). A formula for the standard error exists for each way, but it is a different formula each time (section 4.2 names them). A redraw only repeats the calculation that gave the difference, whatever it is.
2. It needs no assumption about the shape of the persons' values. Spending is far from a normal curve: 42.8% of the Oregon rows and 10.4% of the Illinois rows are exactly zero, and a few values are very large (entry 92). A yes-or-no outcome holds only 0 and 100.
3. It can follow how the studies drew people. In Oregon whole households were drawn, inside list sizes, so whole households are redrawn, inside list sizes.
4. It gives all 2,000 recalculated differences, not only their spread. That made it possible to check the student's story that a difference follows a normal curve (section 5, D4).
5. It can be checked against the formulas, and was: the two agree within 4.2% for every outcome (section 4.2).

Against it: it is not on the course's list of taught tools, it adds a chance error of its own (about 1.6% of each standard error with 2,000 redraws), and it needs a seed to be repeatable.

*What the redraws assume* (section 5 gives what each check found).

- The persons (Illinois) or households (Oregon) in the training copy stand for the people the study could have drawn: drawing again from them is taken as a stand-in for drawing new people (D2). This is the core of the method, and it cannot be checked from the data. It is weakest where few units carry much of a number: 26 of 2,519 persons hold 17.7% of the Illinois dollars (C3).
- Units do not influence each other (D1; not checked).
- Group sizes are fixed numbers, and in Oregon the numbers of households per list size and group (D5).
- The weights are taken as given (A3).
- Rows without a value are left out before the redraws, so the standard error holds no uncertainty about who has a value (B1 to B3).
- The groups used for the random assignment in Illinois are not used (C6).
- Every cell that is redrawn holds many units. (Until 2026-11-20 the Oregon comparison held a cell with a single not-drawn household, which cannot vary in a redraw: the households with three names on the list. They are left out since entry 138, section 5, C5. The smallest of the four Oregon cells now holds 517 households.)
- 2,000 redraws are enough (D3).

The redraws do not assume that a difference follows a normal curve. That is the student's story, and it was checked on the redrawn differences (D4). They also do not assume that the offer has no effect.

*Why each group is redrawn from itself, and not both from the control group.*

1. A difference is made of two numbers, one from each group. Each would come out differently with other people, and by how much depends on that group's own values and size. So the standard error has a part from each group. Folder 26 measures each part as the spread of the difference when only that group is redrawn (20,000 redraws). For Illinois blood pressure the parts are 0.403 mm Hg (lever group, 1,131 persons) and 0.691 (control group, 477 persons). The root of the sum of their squares is 0.800; redrawing both groups gives 0.801. Over the twelve outcomes that root is 98.7% to 101.6% of the spread with both groups redrawn.
2. Drawing both groups from the control group keeps the control group's part and replaces the lever group's part by one calculated from the control group's values. That is right only if the offer changes nothing about the values, their spread included. It is the story "no effect", built into the measurement. The standard error is also used where "no effect" cannot be taken for granted: for the 95% range, for the difference in standard errors, and for the story "effect".
3. In numbers: the lever group's part from the control group's units is between 77.1% (row 3, Illinois spending: 24.19 against 31.37 dollars) and 109.7% (row 1: 0.442 against 0.403 mm Hg) of the part from its own units. The standard error as a whole then moves by −10.6% to +5.0% (folder 25).
4. The control group is the smaller group in Illinois, and it already gives 54.4% to 74.6% of the squared standard error there (52.0% to 56.8% in Oregon). Drawing both groups from it would leave the lever group's values out of the standard error altogether.

*Which group gives which number.*

| Number | From the lever group | From the control group | From both groups together | From no group |
|---|---|---|---|---|
| Difference on the training copy, which is also the centre of the story "effect" (section 9) | Its average or share (rows 3 to 6: its later and its earlier average; rows 7 to 12: its weighted average per list size) | The same, from its own rows | | |
| Rows 3 to 6: the slope | | | One slope, fitted inside both groups | |
| Rows 7 to 12: the shares of the list sizes | | | The summed weights of both groups | |
| Standard error | Its part: its own units, redrawn from itself | Its part: its own units, redrawn from itself | Both groups are redrawn in the same redraw | 2,000 redraws, seeded |
| Centre of the story "no effect" | | | | Zero, because the story says so |
| Spread of "no effect": 2 standard errors | | | The standard error | The 2: the test copy holds about a quarter as many units |
| Spread of "effect": √5 standard errors | | | The standard error | The √5: 4 for the test copy plus 1 for the training difference's own uncertainty |
| Difference on a test copy | Its rows of the test copy | Its rows of the test copy | Slope and shares, calculated again on the test rows | |
| Spread between people, reported beside a result | | | All rows used, both groups together, training copy (folder 23) | |

No curve is fitted to the values of persons in either group. The only normal curves of the test rule are the two for the difference. The numbers of each group for all twelve outcomes are in `Analysis/26 Which group gives which number/Which group gives which number.md`.

The exact order of the random draws matters only for getting the same digits as the project. With `rng = numpy.random.default_rng(seed number)` (section 3.6):

```
repeat 20 times (each time 100 redraws):
    Illinois:  i1 = rng.integers(0, n1, size=(100, n1))      # positions in the lever group
               i0 = rng.integers(0, n0, size=(100, n0))      # positions in the control group
    Oregon:    for list size 1, then 2:
                   i1 = rng.integers(0, h1, size=(100, h1))  # positions among the drawn households of that size
                   i0 = rng.integers(0, h0, size=(100, h0))  # positions among the not-drawn households of that size
               (all four tables of positions are drawn before any difference is calculated)
    each of the 100 lines of positions gives one recalculated difference
```

Order of units inside a group: Illinois, the order of the rows in the training copy after the unused rows are removed. Oregon, ascending `household_id` among the households that have at least one used row. For Oregon the code first sums `w·y` and `w` per household and then draws households.

### 3.5 Difference in standard errors, band and category

```
difference in standard errors = difference / standard error
```

The student set a band for "about the same" for each outcome (entries 68 to 72): 5 mm Hg for blood pressure, 5 points for every yes-or-no outcome, $58.30 a month for Illinois spending and $61.32 a year for Oregon spending. The two dollar bands are 10% of an overall average: $583.04, the weighted average of the 2,579 Illinois training rows with a value, and $613.20, the average printed in the Oregon codebook for the whole sample.

**Bands are reference lines only (decision record, entries 123 to 126).** On 2026-11-20 the student asked whether the bands can be set by a better method, or are needed at all. `Analysis/23 Band yardsticks/` holds what the training copies offer (level, spread between people, what the test set can tell apart, who was reached, gaps between known groups, and the twelve differences stated without a band) and what the studies' documents and published guidance say. The student then decided that the test score uses the difference itself, not a category (entry 126). No band was changed. The bands and the category stay in the reference results as reference lines; no score is calculated from a category. The student also decided that the bands are neither tested nor adjusted (entry 128). The rule without categories, written by the AI as a draft, is in `Analysis/24 Test rule without categories/` and in the decision record ("Parts 6 to 10, second version"); the student accepted it in entry 130.

```
category = "same"    if the difference lies inside the band, the edges included
           "lower"   if it lies below −band
           "higher"  if it lies above +band
```

### 3.6 Seeds

A seed is the number that fixes which random numbers a program draws. Every random step of the project names its purpose, and the seed number follows from the purpose text:

```
seed number = first 16 hexadecimal digits of SHA-256("healthcare-interventions-analysis-v1|" + purpose), read as a whole number
```

| # | Purpose text | Seed number |
|---|---|---|
| 1 | `chance check 2026-11-19, row 1, plain` | 5043459260513509529 |
| 2 | `chance check 2026-11-19, row 2, plain` | 14642264317693943576 |
| 3 | `illinois revisions 2026-11-19, row 3` | 8307405914003110983 |
| 4 | `illinois revisions 2026-11-19, row 4` | 15353710785264855219 |
| 5 | `illinois revisions 2026-11-19, row 5` | 9044528701919660870 |
| 6 | `illinois revisions 2026-11-19, row 6` | 9125528717316148000 |
| 7 | `adopted versions 2026-11-20, row 7, weighted, within household size, households with 1 or 2 names on the list` | 11167581995012509969 |
| 8 | `adopted versions 2026-11-20, row 8, weighted, within household size, households with 1 or 2 names on the list` | 7324033171403026638 |
| 9 | `adopted versions 2026-11-20, row 9, weighted, within household size, households with 1 or 2 names on the list` | 13027166990321412780 |
| 10 | `adopted versions 2026-11-20, row 10, weighted, within household size, households with 1 or 2 names on the list` | 11747452425088918169 |
| 11 | `adopted versions 2026-11-20, row 11, weighted, within household size, households with 1 or 2 names on the list` | 12480909123053138094 |
| 12 | `adopted versions 2026-11-20, row 12, weighted, within household size, households with 1 or 2 names on the list` | 8950103328137921362 |

### 3.7 Where the code is

| What | File in `Analysis/` | Functions |
|---|---|---|
| Rows 1, 2 and 7 to 12: values, cells, difference, redraws | `11 Chance check/chance_check.py` | `build_jobs`, `oregon_table`, `cell`, `combined`, `redraw`, `yes_no` |
| Rows 3 to 6: values, adjusted difference, redraws | `18 Illinois revisions from the paper/illinois_revisions.py` | `adjusted_jobs`, `sums`, `differences`, `redraw_both` |
| The twelve results in one table, state of 2026-11-19 (its rows 7 to 12 include the three-name households) | `19 Adopted versions/adopted_versions.py` | |
| The twelve comparisons as data for every later script, with the rule that leaves out three-name households | `22 Replication check/adopted_jobs.py` | `jobs`, `oregon_layout`, `difference`, `redraws`, `slope` |
| The twelve results with more decimals, as a file a program can read | `22 Replication check/reference_results.py`, which writes `reference_results.csv` | |
| Numbers a band could be tied to (it sets no band and changes no result) | `23 Band yardsticks/band_yardsticks.py` | `illinois_tables`, `oregon_tables`, `take_up`, `h_change` |
| Rule for the test set without categories (accepted by the student, entry 130): the formulas, and their tests | `24 Test rule without categories/score_rule.py`, `test_score_rule.py` | `log10_height`, `stories`, `gap`, `joint_gap`, `expected_gap`, `chance_gap_above_zero`, `guess_score_gap` |
| What that rule predicts, and checks of its assumptions on the training copies | `24 Test rule without categories/test_rule_without_categories.py` | `quarter_redraws`, `illinois_block`, `oregon_block`, `redraw_illinois`, `redraw_oregon` |
| The student's description of the method beside the scripts: three ways of redrawing, the chance under "no effect", and what a 5% line could tell (it sets no rule and changes no result); and its tests | `25 Check of the description of the method/description_check.py`, `test_description_check.py` | `null_source`, `null_redraws`, `chance_at_least`, `chance_beyond_line`, `share_at_least` |
| Which group gives which number of a difference and of its standard error (it sets no rule and changes no result); and its tests | `26 Which group gives which number/which_group.py`, `test_which_group.py` | `cell_numbers`, `line_numbers`, `part_redraws`, `places`, `root_of_squares`, `share_of_square` |
| The lines at 5% set by the student: the formulas, their tests, and the twelve outcomes' lines saved as `thresholds.csv` | `27 Lines at 5 percent/threshold_rule.py`, `test_threshold_rule.py`, `thresholds.py` | `difference_line`, `chance_difference`, `gap_parabola`, `gap_region`, `gap_line`, `chance_gap_at_least`, `clear_region`, `chances_of_crossing` |
| The program that applies the accepted rule to one side of the split (rehearsal on the training copies; the test side only after the student has opened it); and its tests | `28 Program for the test rule/apply_test_rule.py`, `test_apply_test_rule.py` | `usable`, `side_results`, `outcome_report`, `inner_masks`, `part_loader`, `read_guesses`, `test_run` |
| Households with three names on the lottery list: how many there are on each side, and what including them does on the training copy (it sets no rule and changes no result); and its tests. It reads two record files of the split, the unit table and one row map, which hold no outcome | `29 Three-name households/three_name_households.py`, `test_three_name_households.py` | `design_counts`, `substituted_differences`, `clustered` |
| Idempotence of the functions behind the twelve results: each called twice, same output bit for bit, input and files unchanged, order of calls without effect (it sets no rule and changes no result) | `30 Idempotence of the functions/function_idempotence.py` | `repeat_check`, `same`, `arrays_of`, `digest` |
| Checks of the program and of the method on the rows of one side of the split (added 2026-11-22, entry 160; rehearsal on the training copies; the test side only after the student's opening): a second calculation of the twelve differences with other formulas, the program called twice and in reverse order, the loader, the hashes and identifiers of the test copies, and three tables of numbers without a verdict (it sets no rule and changes no result) | `31 Checks on the test side/test_side_checks.py` | `second_calculation`, `lever_coefficient`, `combined_over_sizes`, `reversed_results`, `factor_from_counts`, `checks` |
| Reading the data, and the seeds | `Data pipeline/health_data.py` | `load_training`, `analysis_seed`, `analysis_rng` |
| The central script: maps a request to the code above and holds no analysis; its helper for describing and hashing files; their tests | `aggregate_comparison.py`, `Central script/disk_state.py`, `Central script/test_aggregate_comparison.py`, `Central script/test_central_script_sandbox.py` (these four are not in `Analysis/`) | `select`, `scope`, `run_scripts`, `rebuild_and_compare`, `idempotence`; `fingerprint`, `compare_fingerprints`, `copies_lines` |

## 4. Reference results

### 4.1 The twelve results on the training copies

From `Analysis/22 Replication check/reference_results.csv`. Rows 7 to 12 are the results without households that have three names on the lottery list (student, entry 138; calculated on 2026-11-20). The first six lines of section 1 of `Analysis/19 Adopted versions/adopted_versions output.txt` show rows 1 to 6 with fewer decimals; its rows 7 to 12 still include the three-name households.

| # | Outcome | Persons: lever, control | Units redrawn: lever, control | Difference | Standard error | In standard errors | Slope | Category |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 1,131, 477 | 1,131, 477 | −0.915247 | 0.793022 | −1.1541 | | same |
| 2 | Illinois high blood pressure, points | 1,131, 477 | 1,131, 477 | −0.270257 | 2.703435 | −0.1000 | | same |
| 3 | Illinois monthly spending, dollars | 1,717, 802 | 1,717, 802 | +21.197301 | 47.629110 | +0.4450 | 0.669294 | same |
| 4 | Illinois any spending, points | 1,717, 802 | 1,717, 802 | −0.464697 | 1.126984 | −0.4123 | 0.353353 | same |
| 5 | Illinois any primary-care visit, points | 1,717, 802 | 1,717, 802 | +0.773182 | 1.890570 | +0.4090 | 0.329530 | same |
| 6 | Illinois current smoker, points | 1,928, 919 | 1,928, 919 | −0.950033 | 0.535176 | −1.7752 | 0.841018 | same |
| 7 | Oregon systolic blood pressure, mm Hg | 5,022, 4,665 | 4,388, 4,285 households | +0.091874 | 0.374288 | +0.2455 | | same |
| 8 | Oregon high blood pressure, points | 5,022, 4,665 | 4,388, 4,285 households | −0.522367 | 1.140839 | −0.4579 | | same |
| 9 | Oregon out-of-pocket spending, dollars a year | 5,023, 4,660 | 4,391, 4,280 households | −68.787061 | 43.389921 | −1.5853 | | lower |
| 10 | Oregon any out-of-pocket spending, points | 5,025, 4,665 | 4,392, 4,284 households | −3.727850 | 1.114295 | −3.3455 | | same |
| 11 | Oregon got all needed care, points | 5,034, 4,675 | 4,398, 4,294 households | +3.417405 | 1.069148 | +3.1964 | | same |
| 12 | Oregon cholesterol checked, points | 4,679, 4,371 | 4,117, 4,026 households | +4.087716 | 1.025337 | +3.9867 | | same |

**The same results without a category** (decision of entry 126). From `Analysis/23 Band yardsticks/band_yardsticks output.txt`, parts 1 and 5. The 95% range is the difference plus and minus 1.959964 standard errors (the number usually rounded to 1.96). The spread between people is the standard deviation of the outcome over the rows used, all study groups together and with the weights of the comparison; it has no chance error from redraws.

| # | Outcome | 95% range of the difference | In standard errors | Spread between people | Difference in spreads between people |
|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | −2.47 to 0.64 | −1.15 | 14.00 | −0.065 |
| 2 | Illinois high blood pressure, points | −5.57 to 5.03 | −0.10 | 50.00 | −0.005 |
| 3 | Illinois monthly spending, dollars | −72.15 to 114.55 | 0.45 | 1404.15 | 0.015 |
| 4 | Illinois any spending, points | −2.67 to 1.74 | −0.41 | 29.36 | −0.016 |
| 5 | Illinois any primary-care visit, points | −2.93 to 4.48 | 0.41 | 48.23 | 0.016 |
| 6 | Illinois current smoker, points | −2.00 to 0.10 | −1.78 | 23.63 | −0.040 |
| 7 | Oregon systolic blood pressure, mm Hg | −0.64 to 0.83 | 0.25 | 16.42 | 0.006 |
| 8 | Oregon high blood pressure, points | −2.76 to 1.71 | −0.46 | 48.43 | −0.011 |
| 9 | Oregon out-of-pocket spending, dollars a year | −153.83 to 16.26 | −1.59 | 2080.56 | −0.033 |
| 10 | Oregon any out-of-pocket spending, points | −5.91 to −1.54 | −3.35 | 49.46 | −0.075 |
| 11 | Oregon got all needed care, points | 1.32 to 5.51 | 3.20 | 48.36 | 0.071 |
| 12 | Oregon cholesterol checked, points | 2.08 to 6.10 | 3.99 | 45.22 | 0.090 |

These are numbers of the training copies. The AI reports them without saying what they mean; what they mean is the student's decision.

### 4.2 Numbers in between, for finding where a different result comes from

**Rows 1 and 2, group averages** (`Analysis/08 Plain first comparison/`): systolic 123.74 in the lever group and 124.66 in the control group; high blood pressure 50.04% and 50.31%.

**Rows 3 to 6** (`Analysis/20 How the adjustment and redraws work/`):

| # | Earlier average: lever, control | Later average: lever, control | Plain difference | Slope | Start | Adjusted difference |
|---|---|---|---|---|---|---|
| 3 | 475.227, 505.679 | 586.112, 585.296 | +0.816 | 0.6693 | 246.848 | +21.197 |
| 4 | 88.701, 89.152 | 90.274, 90.898 | −0.624 | 0.3534 | 59.396 | −0.465 |
| 5 | 31.159, 34.539 | 36.692, 37.032 | −0.341 | 0.3295 | 25.651 | +0.773 |
| 6 | 5.498, 6.746 | 5.290, 7.291 | −2.000 | 0.8410 | 1.617 | −0.950 |

Check for row 3: 0.816 − 0.6693 × (475.227 − 505.679) = 0.816 + 20.381 = 21.197.

**Rows 7 to 12, by list size** (`Analysis/09 Oregon household size and weights/` and folder 20):

| # | Rows, size 1: drawn, not drawn | Rows, size 2 | Rows, size 3 (left out) | Households per size: (drawn, not drawn); the third is left out | Weighted difference, size 1 | Size 2 |
|---|---|---|---|---|---|---|
| 7 | 3,594, 3,758 | 1,428, 907 | 13, 2 | (3,594, 3,758), (794, 527), (6, 1) | +0.07 | +0.17 |
| 8 | 3,594, 3,758 | 1,428, 907 | 13, 2 | (3,594, 3,758), (794, 527), (6, 1) | −0.96 | +0.82 |
| 9 | 3,597, 3,751 | 1,426, 909 | 13, 2 | (3,597, 3,751), (794, 529), (6, 1) | −120.01 | +87.09 |
| 10 | 3,598, 3,755 | 1,427, 910 | 13, 2 | (3,598, 3,755), (794, 529), (6, 1) | −4.90 | −0.16 |
| 11 | 3,604, 3,765 | 1,430, 910 | 12, 2 | (3,604, 3,765), (794, 529), (6, 1) | +4.30 | +0.72 |
| 12 | 3,338, 3,509 | 1,341, 862 | 13, 2 | (3,338, 3,509), (779, 517), (6, 1) | +3.50 | +5.86 |

Size 3 is not used in the comparison (student, entry 138; section 2.4). Its counts are shown so that the rows left out can be checked. The weighted differences of sizes 1 and 2 are those of folders 09 and 20; they do not depend on size 3.

**Standard errors from formulas, without redraws**, for comparison:

| # | From the redraws | From a formula | Formula used |
|---|---|---|---|
| 1 | 0.793 | 0.80 | Square root of (variance of group 1 / its size + variance of group 0 / its size) |
| 2 | 2.703 | 2.73 | same |
| 3 | 47.629 | 46.795 | Textbook formula for a fitted line |
| 4 | 1.127 | 1.143 | same |
| 5 | 1.891 | 1.969 | same |
| 6 | 0.535 | 0.531 | same |
| 7 | 0.374 | 0.376 | One weighted line with an indicator variable for list size, households treated as units |
| 8 | 1.141 | 1.098 | same |
| 9 | 43.390 | 43.496 | same |
| 10 | 1.114 | 1.110 | same |
| 11 | 1.069 | 1.080 | same |
| 12 | 1.025 | 1.042 | same |

Sources: `Analysis/11 Chance check/` (rows 1 and 2; its output prints twice the standard error), folder 20 (rows 3 to 6), `Analysis/22 Replication check/oregon_regression_version.py` (rows 7 to 12). For rows 7 to 12 the formula belongs to a slightly different calculation, whose differences are +0.09, −0.53, −69.17, −3.74, +3.42 and +4.08 (section 5, C4).

### 4.3 How close a repeat must be

| Number | A repeat agrees if | Why |
|---|---|---|
| Counts of persons and units | Equal | No rounding and no chance is involved |
| Difference, slope | Within 0.0001 of the reference | A difference uses no random number. Sums taken in another order differ only far beyond the sixth decimal |
| Category | Equal | It follows from the difference and the band |
| Standard error, same seed, same order of draws, numpy 2.5.4 | Equal to the six decimals shown | Seeded: on the student's computer every rerun gave the same digits |
| Standard error, other random numbers (another seed, program or numpy version) | Within 8% of the reference | See below |
| Difference in standard errors | Follows from the two numbers above | |

**How the 8% was found** (`Analysis/22 Replication check/redraw_tolerance.py`). A spread estimated from 2,000 draws is itself uncertain by about 1.6% (formula: 1 / √(2 × 1,999)). Two such estimates differ by about 2.2%. The script recalculated every standard error with 20 other seeds, 240 in all: 189 were within 3% of the reference, 232 within 5%, 239 within 7%, all 240 within 8%; the largest distance was 7.21% (row 8: its reference value is 1.141, and the 20 others range from 1.059 to 1.137). Before the Oregon rows were calculated again without three-name households (entry 139), the rule was 7%, with a largest distance of 6.71% (row 5). A standard error more than 10% away from the reference is therefore a real disagreement and not chance.

With the 20 other seeds, the differences in standard errors of rows 10, 11 and 12 ranged from −3.29 to −3.47, +3.07 to +3.27 and +3.84 to +4.03. Row 6 ranged from −1.75 to −1.83. All other rows stayed between −1.62 and +0.47.

## 5. Assumptions, and what the checks found

Each line names an assumption, who made it, and what a check on the training copies found. "Not supported" means the data speak against it or cannot support it. The checks are in `Analysis/`, in the folder named.

### A. About the studies (taken from the providers' documents)

| # | Assumption | Check | Found |
|---|---|---|---|
| A1 | Illinois: chance alone decided who was eligible | Starting characteristics by group, among rows with a value (folder 10) | Shares of men, of two age groups and of white employees differ by at most 2.4 points between the groups |
| A2 | Oregon: the draw was random given the number of names on the list | Share drawn by list size, whole file, before the split (download manifest) | 34.5%, 57.2% and 88.6% for 1, 2 and 3 names. This fits the provider's statement. It cannot prove it |
| A3 | Oregon: the survey weights correct for who was sampled and reached | None. The weights are used as supplied | Not checked |

### B. About which rows are used

| # | Assumption | Check | Found |
|---|---|---|---|
| B1 | Rows with a value are comparable between the groups | Share of each group with a value (folder 10) | Blood pressure 42.7% of the eligible, 39.1% of the control group. Claims 66.8% and 66.4%. Survey 72.6% and 75.9% |
| B2 | Illinois blood pressure: coming to the 2017 screening did not depend on blood pressure | Bounds if the extra attendees among the eligible had the highest or the lowest values (folder 21, part 4; 97 rows trimmed) | **Not supported, cannot be checked.** The systolic difference could lie between −3.28 and +1.26 mm Hg, the high-blood-pressure difference between −4.96 and +4.42 points, before chance |
| B3 | Illinois smoking: answering the 2017 survey did not depend on group and earlier smoking | Share answering, by group and earlier smoking (folder 21, part 5) | **Not supported.** 60.9% of 174 eligible earlier smokers answered, against 72.9% of 85 control earlier smokers. Earlier non-smokers: 73.4% and 76.1% |
| B4 | Rows 3 to 6: leaving out rows without an earlier value changes little | Count | 2,519 of 2,579 claims rows have both values; all 2,847 survey rows do |

### C. About the calculation

| # | Assumption or choice | By | Check | Found |
|---|---|---|---|---|
| C1 | One straight line with one slope describes how the later value follows the earlier one | AI, confirmed (116) | For the yes-or-no outcomes: compare people with the same earlier answer (folder 21, part 2). For spending: one slope per group (part 3) | Differences −0.46, +0.71 and −0.92 against −0.46, +0.77 and −0.95. Spending +22.91 against +21.20 |
| C2 | Row 3: the weight of the later months is used for the earlier value too | AI | None | Not checked. The study's paper says its spending comparisons are weighted by covered months; it does not say more in the part the AI read |
| C3 | Row 3: extreme dollar values are kept | AI, confirmed with a caution (116) | Values capped at the 99th percentile (folder 21, part 3) | 26 of 2,519 people hold 17.7% of the later dollars. Capped: +21.33, standard error 34.34, against +21.20 and 47.63 |
| C4 | Oregon: list sizes are combined by their share of the summed weights. The provider's guide names "indicator variables or another approach" | Student chose "weighted, within size" (86); the combining rule is the AI's | One weighted line with indicator variables (folder 22) | Differences within 0.01 standard errors of the adopted ones; standard errors between 96% and 102% of the adopted ones (both versions without three-name households) |
| C5 | Oregon: households with three names on the list are left out of rows 7 to 12. Until 2026-11-20 they were a cell of their own, which held one not-drawn household (AI, confirmed in entry 116) | Student (entry 138) | The six differences with and without them (decision record, entry 139). An earlier check joined them to the two-name households (folder 21, part 6) | With them: +0.085, −0.476, −68.40, −3.801, +3.391 and +4.028. Without them: +0.092, −0.522, −68.79, −3.728, +3.417 and +4.088. Including them shifts the six differences by −0.065 to +0.040 standard errors. By a formula without random numbers, leaving them out changes the six standard errors by +0.02% to +0.06% (folder 29, part 3); the reference standard errors moved by −2.6% to +2.2%, because their redraws use other random numbers. With them, the comparison inside that size rests on one not-drawn household, and no standard error of the project measures how far the result depends on which household that is: with each not-drawn two-name household put in its place in turn, the difference moves with a spread of 0.039 to 0.054 standard errors (folder 29, part 4; the two-name households stand in for three-name ones, an assumption of the AI) |
| C6 | Illinois: the groups used for the random assignment (strata) are left out | AI. Not chosen by the student (116) | One constant per stratum, 69 strata (folder 21, part 1) | Rows 1 to 5 become −0.59, +0.86, +25.91, −0.44 and +0.45; standard errors between 6.9% smaller (row 1) and 3.5% larger (row 5). The survey file has no stratum number, so row 6 cannot be checked |
| C7 | A share is compared in points, not as a ratio or as odds | Student's guesses and bands are in points (66 to 72) | Folder 12 | For row 6 the same change is −2.0 points, −27.4% of the control share, or an odds ratio of 0.71 (plain version) |
| C8 | A fallback: if one of the two remaining household sizes lacks one of the two study groups in a copy, that size is left out and the other one stands alone | AI (entry 135); the student answered for the three-name size by leaving it out altogether (entry 138) | Made-up tables with such a size (folder 28, tests T2 and T3) | Not expected to happen: on the whole lottery list the test side holds 754 not-drawn and 1,007 drawn two-name households, and in the interview file 227 and 324 (folder 29, part 1). On the training copies nothing is left out by the fallback |

### D. About the standard error

| # | Assumption | Check | Found |
|---|---|---|---|
| D1 | Persons (Illinois) and households (Oregon) do not influence each other | None | Not checked |
| D2 | The people in the training copy stand for the people the study could have drawn | None; this is what the redraws rest on | Not checked |
| D3 | 2,000 redraws are enough | Other seeds (folder 22); formulas without redraws (section 4.2) | Section 4.3. Formula and redraws differ by at most 4.2% (row 5: 1.969 against 1.891) |
| D4 | The difference follows a normal curve (the student's story, entry 91) | Shape of the 2,000 redrawn differences (folders 13 and 19, which include the three-name households in rows 7 to 12) | Between 94.2% and 95.6% of them lie within 1.96 standard errors; the skew is between −0.10 and +0.10 |
| D5 | Group sizes are fixed numbers | None | By design of the redraws |
| D6 | Each study group is redrawn from itself (section 3.4; chosen by the AI in entry 85, and part of the method the student confirmed in entry 116). The student's description of 2026-11-20 names the control group as the source | Both groups drawn from the control group only, and from all units pooled; 20,000 redraws each (folder 25) | The spread from the control group only is 89.4% to 105.0% of the reference standard error, the spread from pooled units 95.7% to 106.4%. Largest gap: Illinois monthly spending, 42.56 and 50.70 dollars against 47.63. **Kept by the student's decision of entry 130: each group from itself.** The standard error split by group is in folder 26 (section 3.4) |
| D7 | If there is no effect, the difference of a test copy follows a normal curve around zero with a spread of 2 standard errors (the story "no effect"; the lines at 5% rest on it) | 20,000 redraws of a quarter of the units per outcome, moved to centre zero (folder 27, part 4) | The difference line is crossed in 4.2% to 6.1% of them and the gap line in 4.5% to 5.8%; 5.0% is expected. The Oregon in-person test copy holds 26% as many rows as the training copy, which gives a factor of 1.96 instead of 2 |

### E. About what the numbers can mean

- **E1.** A difference is the effect of being offered, not of taking part. A per-participant figure needs one more assumption (that the offer changes nothing for those who do not take part) and divides by 0.562 (Illinois) or 0.238 (Oregon). It is not among the twelve results.
- **E2.** The twelve standard errors are each for one outcome alone. Looking at twelve outcomes at once makes a large value by chance more likely. The first draft of the rule named levels for this (1.96 for one outcome, 2.87 for twelve); the accepted rule held no line until the student set lines at 5% in entry 134 (section 9). With these lines and no effect in any outcome, at least one of the twelve difference lines is crossed in 44.1% of cases, at least one gap line in 45.1%, and at least one of the 24 lines in 58.0% (folder 27, part 6). With the student's rule that both lines must be crossed (entry 136), at least one of the twelve results comes out clear by chance in 27.0% of cases. Nothing is done about this so far; whether anything is done is the student's decision. If each of the twelve were checked against a 5% line, at least one would cross it by chance in 44.1% of cases when there is no effect in any of them (46.0% if the twelve were separate pieces of evidence; folder 25).
- **E3.** A small difference in standard errors does not show that there is no effect. Folder 21, part 7 lists the smallest true difference that each outcome would usually show.
- **E4.** The whole sample of every dataset was seen in aggregate before the split, in documents and in download checks (download manifest, "Numbers computed from whole files before the split"). For Illinois the numbers computed were group sizes only. In the study's paper and codebooks the AI also saw statements about the whole Illinois sample, and in the Oregon codebook whole-sample figures of the spending column; it did not pass them on to the student (decision record, entries 58, 100 and 102).

## 6. The data pipeline in short

The full description is `Data pipeline/README.md`. This is the summary.

**Purpose.** Make a training copy and a test copy of every data file, keep the originals unchanged, and make every step repeatable and checkable.

**Steps.**

1. `baseline`: the SHA-256 of every original file is written to `Data splits/originals.sha256` (386 files: the data of nine datasets with their documentation, code and archives, and one paper).
2. `build`: for each dataset the unit of every row is found, every unit is put on a side, and the copies are written with their row maps, unit tables and column descriptions (schemas). The SHA-256 of all 159 generated files goes into `Data splits/split_files.csv`.
3. `verify`: 162 checks. The originals are unchanged; the two copies together equal the original, cell by cell; no unit is on both sides; the split comes out again from the originals.

**The rule that puts a unit on a side.** It uses no random number and no outcome value.

1. A unit is the smallest group of rows that must stay together. A stratum is a group of units inside which the test share is fixed.
2. For every unit: key = SHA-256 of the text `healthcare-interventions-split-v1|<dataset name>|<unit id>`.
3. Inside each stratum the units are sorted by key. The first n/5 units, rounded half up, are test units. The rest are training units.
4. Every row goes to the side of its unit.

| | Illinois (`illinois_wellness`) | Oregon (`oregon_health_insurance`) |
|---|---|---|
| Unit | The row number; the files have no identifier | The household; the lottery drew households |
| Unit id text | `row 1`, `row 2`, … | `household <household_id as a whole number>` |
| Strata | None | Lottery result × number of names on the list (six strata) |
| Units: training, test | 3,867, 967 | 53,107, 13,278 |
| Files | Six; the same row numbers are test rows in each | Nine; a person's rows follow the household in every file |
| Rows of the copies used here: training, test | 3,867, 967 per file | Descriptive file 59,937, 14,985. Interview file 16,466, 4,279 |

Worked example: `healthcare-interventions-split-v1|illinois_wellness|row 1` has a key that starts with `d6e59dd7`. Of the 4,834 Illinois keys the 967 smallest are test units; the largest of them starts with `33b8a419`. So row 1 is a training row. The first test rows are rows 8, 9, 11 and 13.

**What a copy is.** A CSV file of the stored values of the Stata file: codes, not labels; a missing number is an empty field; no column added or removed. `health_data.load_training` reads it back with the stored number types, which restores every value exactly (check S2).

**What "locked" means.** The test copies sit in `Data splits/test (locked)`. `health_data.load_test` refuses a dataset until `open_test_set.py` has logged its opening, which is the student's decision and happens once. The lock is a rule with a tripwire, not a technical barrier: the files can be read by any program, and the originals hold the test rows too. The rule that makes it real: analysis code reads data only through `health_data`, and never opens `Data downloads`. On 2026-11-19 the opening log is empty.

**How it was tested.** 162 checks in `verify`; 62 recomputations of the split by separate code without pandas; 29 kinds of deliberate damage in a sandbox, all detected; 24 tests of the functions; 58 numbers of the documents compared with the files. The saved outputs are in `Data pipeline/records/`.

**One thing to know about Illinois.** The six files list people in different orders. The test rows of one file are therefore other people than the test rows of another file. Each file has a test set of its own.

## 7. How to repeat the work

There are three ways, from the quickest to the most independent. Sections 7.2 and 7.3 use the project's code. Section 7.4 uses your own.

### 7.1 What you need

**The data.** The project may not hand out the data. Each person downloads it and accepts the providers' terms personally. An AI agent must not accept terms for a person.

| | Illinois | Oregon |
|---|---|---|
| Where | https://github.com/reifjulian/illinois-wellness-data, at commit `d94e43c3df1d1a40355a8c1834a6558e7829210f` (dated 2023-10-11 according to GitHub's record, read through a fetch tool) | https://www.nber.org/research/data/oregon-health-insurance-experiment-data (public use files; needs a sign-in) |
| Terms | CC0 1.0, plus the repository's terms: do not investigate specific research subjects; report an identity found by accident; cite Jones, Molitor and Reif (2019); the six files are not to be linked | NBER terms: no identifying or contacting subjects, no commercial use, cite the data |
| Files needed | The six files in `data/stata/` | The eight files in `OHIE_Public_Use_Files/OHIE_Data/` and `oregon_voting_vars.dta` |

The proof that you hold the same data is the SHA-256 of each file:

| File | SHA-256 |
|---|---|
| `biometrics.dta` | `21c76b0664b9eb7127377c3bcf0957775d68198da0d4ff2a2675606a12863249` |
| `claims.dta` | `562ce223972867c06cd935c6910c5d578336d401810e6b1e7526da1eb4e85bfc` |
| `firm_admin.dta` | `7fa930c7d31dfc29fd0581841ba871dcf8fdc4ba908bb24e11c2318c1b1e69f1` |
| `marathon.dta` | `6beeb469eb4396b8e270b120462f04ed93e9d45516f8ebf04f9184cf9fcf377d` |
| `online_surveys.dta` | `1f199567e241002d446ee6d960308abadf0ef16b48de7f916935fde9bbc5a07f` |
| `participation.dta` | `6f29edda06a350d43a00047c5a28952ebe532a3138fc306a2e8e1f0a7a135671` |
| `oregonhie_descriptive_vars.dta` | `bc6167f6afbc26c80a70586d5793e37d0981780eb3e3e3c412f2f9bf305f08e8` |
| `oregonhie_ed_vars.dta` | `ac3af32d2a983c13780fbb55ef0bcb682059389912743903a23d3e79bf29e540` |
| `oregonhie_inperson_vars.dta` | `8fdbf73626b7208430613783a8f4bb334cd58c377bb6f21cbbbe75b790e3669c` |
| `oregonhie_patterns_vars.dta` | `639ec851fc86c77a27400bcd80bea10d9c6cf74f347252d23af79538af0fe3ae` |
| `oregonhie_stateprograms_vars.dta` | `cf0503b6a62358460d7bd3429de21ee7d1abc8b7bc5d659c38cb5cd4145465cf` |
| `oregonhie_survey0m_vars.dta` | `5d06cc1bb112a6187fe9d974999777912c4c526c26f66c069fca1141ba292d2e` |
| `oregonhie_survey12m_vars.dta` | `ed8eef8aa578167998eb9361e2ebb19615a02183d5b816ca157e105222e8b235` |
| `oregonhie_survey6m_vars.dta` | `4f57d317f6f131353be01558c399cbba984df8e4d68fc293a9edee875a632490` |
| `oregon_voting_vars.dta` | `a84ece38a1dad772d28890bb4928a294e035b64040a6e31c5db6117dfd0976ee` |

The twelve results use four of these files: `biometrics`, `claims`, `online_surveys` and the two Oregon files `descriptive` and `inperson`. The pipeline needs all fifteen, because it splits a dataset as a whole.

**The software.** Python 3.14.10 with numpy 2.5.4, pandas 3.1.1 and scipy 1.18.1 (`../requirements.txt`, one folder up), on Linux. Nothing else outside Python's standard library is used. Other versions were not tried. The pipeline reads the labels of the Stata files through internals of pandas 3.1.1, and another numpy version may draw other random numbers from the same seed.

**The code.** This repository. Publishing it is the student's step (see the top of this file).

In all commands, `python` stands for that Python. The flag `-I` stops Python from importing code from the current folder or the data folders; `-B` stops it from writing cache files.

### 7.2 Rebuild the copies and compare them with the project's

Tested in a sandbox on 2026-11-19 with exactly these fifteen files, and on 2026-11-22 in a fresh clone of the repository (section 8).

1. In your clone, rename the folder `Healthcare interventions/Comparison of Aggregate Health Metrics/Data splits` to `Data splits (project records)`. It holds the project's hash records. The pipeline never overwrites, so it needs an empty place.
2. Put the fifteen files at these places under `Healthcare interventions/Data downloads/`, and nothing else beside them:
   - `Illinois Workplace Wellness Study (GitHub)/reifjulian-illinois-wellness-data-d94e43c/data/stata/` (six files)
   - `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/` (eight files)
   - `oregon_puf/OHIE_Public_Use_Files/OHIE_QJPS_Voting_Replication_Data_Code/Data/` (`oregon_voting_vars.dta`)
3. From inside `Healthcare interventions/Comparison of Aggregate Health Metrics/Data pipeline`, run these four commands. (Or, from inside `Healthcare interventions/Comparison of Aggregate Health Metrics`, run the one command `python -I -B aggregate_comparison.py extract --only illinois_wellness,oregon_health_insurance`, which runs the baseline, the build with its checks, and the comparison; section 7.6.)

```bash
python -I -B split_pipeline.py baseline
```

```bash
python -I -B split_pipeline.py build --only illinois_wellness,oregon_health_insurance
```

```bash
python -I -B split_pipeline.py verify
```

```bash
python -I -B "../Analysis/22 Replication check/compare_split_records.py" "../Data splits (project records)" "../Data splits"
```

What you should see: `baseline | created | files=15`; the build and `verify` each end with `checks | total=63 passed=63 failed=0`; the comparison ends with `result | SAME` after reporting 62 generated files with the project's SHA-256 and 15 original files with the same SHA-256. The build takes under a minute and about 300 MB of memory.

If other files lie in the downloads folder, a check may fail. A zip file named `illinois-wellness-data.zip` is compared with the hash of the student's download, and a zip made by GitHub on another day may hold the same files in other bytes. Extra data files without a known place stop the build.

### 7.3 Run the project's scripts again

From inside `Healthcare interventions/Comparison of Aggregate Health Metrics`:

```bash
python -I -B "Analysis/22 Replication check/replication_check.py"
```

It runs each of the 45 analysis scripts in a new process and compares what the script prints, byte for byte, with the output saved beside it. It also reports any file that a script rewrote with other content. One line per script: `SAME`, `DIFFERENT`, `NOT RUN` or `FAILED`.

What you should see with the two datasets of section 7.2: `scripts | listed=45 same=41 different=0 not run=4 failed=0` (45 scripts since 2026-11-22, when step 31 was added; 44 before). The four scripts that are not run are in the folders `01 training descriptions` and `03 Effectiveness measures`; they read the seven datasets that the question does not use. With all nine datasets: `same=45`. The same run through the central script is `python -I -B aggregate_comparison.py analysis` (section 7.6). The run takes about two minutes.

Two warnings. The scripts overwrite their own tables, so run this in a clone or after a commit. And the scripts with redraws print the same digits only with the same numpy version.

### 7.6 The central script

Added on 2026-11-21 (decision record, entries 146 to 149). `aggregate_comparison.py` lies in `Healthcare interventions/Comparison of Aggregate Health Metrics`. It is a controller: it maps a request to the scripts described above, starts each in its own folder in a new Python process with `-I -B`, and holds no analysis. Run it from inside that folder.

| Command (after `python -I -B aggregate_comparison.py`) | What it does |
|---|---|
| (nothing) or `status` | Describes what is on disk and runs nothing: original files present, copies per dataset and side with files, rows and bytes, which test sets are locked, saved outputs. `--files` gives one line per file with rows, columns, size, date and recorded SHA-256; `--hash` hashes the files now and compares. |
| `verify` | The data integrity checks of `split_pipeline.py verify`. |
| `extract` | Training and test copies from the downloads. Where copies exist it describes them and skips: the pipeline never overwrites. Where nothing exists it runs the baseline and the build, and compares with `Data splits (project records)` if that folder exists. `--rebuild-into <new folder outside the project>` builds a second time there and compares file by file. `--only` names datasets. |
| `pipeline-tests --sandbox <new folder>` | The tests of the pipeline code. They need all nine datasets, as downloaded files and as copies: two of the three tools copy four small datasets (`uganda_hiv_retesting`, `in_it_to_quit`, `nhanes_2017_2018`, `rand_hie_extract`) into the sandbox and damage them there, and the third compares the numbers of the pipeline's documents for every dataset. Where a dataset is absent, as in a repeat with the two datasets of section 7.2, the segment starts nothing, names the absent datasets in one line that begins with `decision`, and ends with status 2 (since 2026-11-22; until then the three tools stopped there with a Python error). The tests do not delete the sandbox: it holds copies of original data, test rows included, so delete it when you are done. |
| `analysis` | Runs the analysis scripts and compares, as `replication_check.py` does. `--list` lists the steps; `--steps 22,27/thresholds.py`, `--from 22 --to 28` and `--group adopted` (steps 22, 27, 28: the chain behind the present results) or `--group functions` (step 30) choose steps. |
| `idempotence` | `verify`; a second build of the datasets in use in a temporary folder, compared by SHA-256 with the copies and then deleted; the scripts twice (`--runs`); since 2026-11-22 also the programs of the test side twice, compared with their saved outputs, but only when the test sets of the datasets in use are opened and those saved outputs exist (otherwise one line says that the test side was not run); and a comparison of size and SHA-256 of every file of the method and of the downloads after each part with the state before. Purpose, scope and rules: `Central script/Idempotence checks.md`. |
| `fingerprint` | Compares the data files (downloads and split folder) with the record `Central script/records/data file characteristics.csv`: path, bytes, SHA-256, and rows and columns of the copies. `--write` makes the record. With only the two datasets of section 7.2 this comparison ends with status 1, and that is expected: the record describes the student's disk with all nine datasets, so the files of the seven other datasets are reported as gone (468 lines in the test of 2026-11-22) and the six record files of the split folder as other content. The proof for a repeat is the comparison of section 7.2, not this one. |
| `all` | `status`, `pipeline-tests` if `--sandbox` is given, `idempotence`. Under twelve minutes on the student's computer with all nine datasets present (2026-11-21). With only the two datasets of section 7.2, give no `--sandbox`: in the test of 2026-11-22 the run then ended with status 0 in 6 minutes. With `--sandbox` it ended with status 2 there, because the tests of the pipeline were not run. |
| `open-test-set`, `final-test` | For the student only (section 10, note 8). `open-test-set` refuses without the typed flag `--student-decision`; `final-test` stops by itself while a test set is locked. Since 2026-11-22 `final-test` runs two programs on the test copies, in this order: the accepted rule (`Analysis/28 Program for the test rule/apply_test_rule.py --side test`) and the checks of the test side (`Analysis/31 Checks on the test side/test_side_checks.py --side test`). `final-test --write` saves what each prints beside it (`apply_test_rule test side output.txt`, `test_side_checks test side output.txt`) and refuses to replace a saved output unless `--replace` is given. Without `--write` the printed text is compared with the saved output and `SAME` or `DIFFERENT` is printed; the lines that begin with the words `opening logged` are left out of the comparison, because they hold the time and the reason of an opening and differ for another person's opening. |

The script list is not repeated in the central script: it is the table `SCRIPTS` of `replication_check.py`. A new script is one new line there. Exit status 0 means that nothing differed; 1 that something differed or failed; 2 that the script decided not to run, with the reason in a line that begins with `decision |`. In `all`, a part that differed or failed decides the status (1) also when another part was not run (since 2026-11-22; before, the highest number counted).

### 7.4 Recalculate with your own code

This is the strongest test, because it does not trust the project's code.

1. Get training copies: either by section 7.2, or by programming the rule of section 6 yourself.
2. Program sections 2 and 3 without reading the project's scripts.
3. Compare your twelve results with section 4.1 or with `reference_results.csv`, by the rules of section 4.3.

Stata, R or any other program can be used. In that case the standard errors will come from other random numbers, and the 8% rule applies.

### 7.5 What counts as "not the same", and what to send

| What you find | What it means |
|---|---|
| A file has another SHA-256 than in section 7.1 | You hold other data than the project. Nothing further can be compared |
| The hashes of the originals agree and `compare_split_records.py` says `DIFFERENT` | The split does not come out again. This would be a fault of the pipeline or of its description |
| `replication_check.py` says `DIFFERENT` with the software of section 7.1 | A saved result does not come out of the saved code. This would be a fault of the project |
| Your own difference is more than 0.0001 away | Either section 2 or 3 of this guide describes the calculation wrongly, or the project's code does something else than it says. Section 4.2 helps to find the step |
| Your own standard error is more than 10% away | The same, for section 3.4 |
| The numbers agree and you judge an assumption of section 5 to be wrong | The numbers stand; what they can mean is in question. Section 5 marks the assumptions the project itself found unsupported |

Please send the student the step, the command, the lines that differ and your software versions. Send only numbers over groups of people, never a row of the data.

## 8. What was tested about this guide

All on 2026-11-19, on the student's computer. The saved outputs are in `Analysis/22 Replication check/`. The first two tests were repeated on 2026-11-20, after the scripts of `23 Band yardsticks`, `24 Test rule without categories`, `25 Check of the description of the method` `26 Which group gives which number`, `27 Lines at 5 percent`, `28 Program for the test rule` and `29 Three-name households` had been added to the table of scripts: all 43 scripts ended as `SAME`, and the rehearsal in a sandbox passed 6 of 6 tests. The saved outputs are those of 2026-11-20.

- **Every analysis script was run again** by `replication_check.py`: every script that has a saved output printed it again, and no script changed a file (`replication_check output.txt`). One script, `02 Oregon column list/make_oregon_column_list.py`, has no saved output; it is compared by the table it writes.
- **The steps of sections 7.2 and 7.3 were rehearsed in a sandbox** that held only the fifteen data files, the code and the project's hash records (`test_replication_tools.py`, 6 of 6 tests passed). The rebuilt copies had the recorded SHA-256 in 62 of 62 files. Then two deliberate damages were applied in the sandbox: one changed digit in a saved output, and one changed value in a training copy. Both were reported. The sandbox was deleted afterwards.
- **The split rule was programmed a second time** for Illinois, with nothing but a hash function: all 4,834 sides equal the stored table.
- **The standard errors were recalculated with 240 other seeds** (section 4.3).
- **The Oregon results were recalculated in the standard-software version** (section 5, C4).

- **A second AI agent recalculated the twelve results from this guide alone** (section 7.4). It was a model of another size (Claude Sonnet), started by the project's AI. It was given sections 2 and 3 without section 3.7, with no reference result, and was told not to open the Analysis folder. It wrote its own code and read the training copies through the loader. The project's AI compared its file with `reference_results.csv`: all 96 fields (counts, differences, slopes, standard errors and categories of the twelve rows) are equal, digit for digit. The agent listed the points where it had to guess; four of them led to additions in section 2.4 (the scale of the earlier values, the number type, the group of a household, the stored type of the identifiers). Limits of this test: the agent ran on the same computer with the same Python and numpy, it saw the counts of section 2.2, and its code and report are not kept in the project. For rows 7 to 12 this was the version that included the three-name households.
- **A second AI agent recalculated rows 7 to 12 from sections 2 and 3 of this guide alone, after the three-name households had been left out** (2026-11-20, decision record, entry 139). It was a Claude Sonnet model started by the project's AI, told to read sections 2 and 3 without section 3.7 and no file of the Analysis folder, and given no result. All 48 fields of its six rows (rows used, units redrawn, difference, standard error, difference in standard errors, seed number) equal `reference_results.csv`, digit for digit. The project's AI ran the agent's script again and got the same numbers. The agent named ten places where it had to choose and one sentence of section 3.4 that was out of date; that sentence was corrected, and the names for the loader were added to section 2.4. Limits: same computer, same Python and numpy; it saw the counts of section 2.2; its code is not kept in the project.
- **A second AI agent recalculated the split of the standard error by group** for rows 1, 3 and 9 (2026-11-20, decision record, entry 131). It was a Claude Sonnet model started by the project's AI, given a written description of the three comparisons and of four ways of redrawing, and told not to open the Analysis folder. Its three differences equal the reference to 3 decimals, its counts of units are equal, and its twelve spreads differ from those of `which_group.py` by at most 2.0% (row 3, both groups redrawn: 46.11 against 47.04). The project's AI ran the agent's script again and got the numbers the agent had reported. Limits: same computer, same Python and numpy; nine of the twelve rows were not recalculated; row 9 was recalculated in the version that included the three-name households; its code is not kept in the project.
- **A second AI agent recalculated the lines at 5%** (2026-11-20, decision record, entry 135). It was a Claude Sonnet model started by the project's AI, given the twelve pairs d and s, the two curves and the definition of the two lines, and told to read no project file. Its twelve difference lines, gap lines, edges and crossing chances agree with `thresholds.csv` and with `thresholds output.txt` to the digits it reported (4 or 5 decimals). The project's AI ran the agent's script again and got the same numbers. After the Oregon rows had been calculated again (entry 139), the project's AI gave the agent's script the six new pairs: it gives the new lines of `thresholds.csv` to the digits it prints. Limits: same computer, same Python, numpy and scipy; its code is not kept in the project.
- **The move into the method folder and the central script were tested on 2026-11-21** (decision record, entries 147 and 149). Size and SHA-256 of 684 files were taken before the move: 679 had the same SHA-256 at the new place and 5 were the files of code edited for the new place of `Data downloads`. `verify`, the number check of the pipeline README and the replication check printed, byte for byte, the same text after the move as before. The record `Central script/records/data file characteristics.csv` (386 original files and 166 files of the split folder, written from the hashes taken before the move) was compared with the files after all runs: 552 of 552 equal. Run directly, `replication_check.py` ended with 44 of 44 scripts `SAME` (step 30 added). Run through the central script (`all`): 162 of 162 checks; a second build of the two datasets in use gave 62 of 62 generated files with the project's SHA-256; both runs of the 44 scripts ended `SAME`; 688 files were unchanged after each of the four parts; and the result lines equalled those of the direct run (`Central script/records/all output 2026-11-21.txt`). The function checks of step 30 passed 9 of 9, the tests of the central script on made-up tables 15 of 15, its sandbox test 10 of 10 (`Central script/test_central_script_sandbox output.txt`), and the rehearsal of sections 7.2 and 7.3 in the new layout 6 of 6.

- **The last check before the opening, 2026-11-22** (decision record, entry 160). A second AI agent (Claude Sonnet, started by the project's AI, told nothing of the project's AI's own findings, forbidden to read a test copy) reviewed the code that runs on the test copies against the written rule, with its own calculations on made-up tables and on the training copies. It found no place where the calculation departs from the rule: its own calculation of the twelve differences agrees with `reference_results.csv` (12 of 12, to 0.00001) and its formulas for the two lines with `thresholds.csv` (12 of 12). It found three defects of robustness in `apply_test_rule.py`, which were repaired (section 9). Its scripts are not kept in the project. Then, with step 31 and the changes to the central script in place: `aggregate_comparison.py all` with a sandbox ended with exit status 0 (`verify` 162 of 162; second build 62 of 62 files with the project's SHA-256; both runs of the 45 scripts `SAME`; 693 of 693 files unchanged after each of the four parts; the test side reported as not run because the test sets were locked; `Central script/records/all output 2026-11-22 before the opening.txt`). The tests of the pipeline detected 29 of 29 deliberate damages; the replication check started by hand ended with 45 of 45 `SAME`; the rehearsal of sections 7.2 and 7.3 passed 6 of 6; the tests of the central script passed 17 of 17 on made-up tables and 10 of 10 in a sandbox; the tests of `apply_test_rule.py` passed 12 of 12; the rehearsal of step 31 passed 7 of 7. The fingerprint comparison found all 552 recorded data files unchanged and one file that is not recorded, a report the student downloaded on 2026-11-21 and ordered to be kept in `Data downloads` (entries 154 and 159).

- **After the opening, 2026-11-22** (decision record, entries 163 and 164; the results are in section 11). The run on the test copies printed its saved output again in every repeat: `final-test` three more times after the run that saved it, and twice inside `aggregate_comparison.py all`. That run of `all` with a sandbox ended with exit status 0: the tests of the pipeline passed (29 of 29 deliberate damages detected; the loader refuses the 7 datasets without an opening and reads the 2 that have one); `verify` 162 of 162; second build 62 of 62 files with the project's SHA-256; both runs of the 45 scripts `SAME`; both runs of the two programs of the test side `SAME`; 697 of 697 files unchanged after each of the six parts (`Central script/records/all output 2026-11-22 after the opening.txt`). The replication check started by hand ended with 45 of 45 `SAME`; the rehearsal of sections 7.2 and 7.3 passed 6 of 6; the tests of the central script passed 17 of 17 on made-up tables and 10 of 10 in a sandbox; the tests of `apply_test_rule.py` passed 12 of 12. Of the 51 files whose SHA-256 was listed before the opening (`Baselines and guess methods/Recorded before the test.sha256`), 50 were unchanged after all of this; the one with other content is the log of openings, which the opening wrote. The fingerprint comparison with the record of 2026-11-21 reports two differences and therefore ends with status 1: the report the student keeps in `Data downloads`, which is not recorded, and the log of openings. The record was left as it is, so that a person who starts with locked test sets finds their own log equal to it. This paragraph was written after those runs. Two more changes to the method folder followed at 12:28 on the same day, both for the student's confirmation of the spread of the second-round guess (entry 165): one sentence in section 9 of this guide, and two changed lines in the note on the form. Since then the note is the second of the 51 listed files with other content; the form itself is unchanged (SHA-256 `5389f80d65bdfbc5162d1af83f28e39ebd4fb0ea1a32e201f99e9f167c792926`). After these changes steps 28 and 31 and the run on the test copies were compared with their saved outputs again: all `SAME`.

- **A repeat from a fresh clone of the repository, 2026-11-22** (decision record, entries 169 to 171). The student ordered the commit of everything that a person needs who clones the repository to check and repeat the work. To find out what that is, the project's AI cloned the repository (commit `bed51a9`) into a new folder outside the project, on the student's computer, copied into the clone the files that were to be committed, put copies of the fifteen data files of section 7.1 at the places of section 7.2, and followed this guide. The clone held no copy of the split and no file that git does not track. What it printed:
  - Section 7.2 (`extract` for the two studies): 63 of 63 checks; 62 of 62 generated files with the project's SHA-256; 15 of 15 original files with the same SHA-256; `result | SAME`.
  - Section 7.3: `scripts | listed=45 same=41 different=0 not run=4 failed=0`. `verify`: 63 of 63.
  - Section 11.8: while the clone's test sets were locked, `final-test` read no test copy and ended with status 2. After an opening in the clone's own log (its reason says that it is a rehearsal; the project's log was not touched), `final-test` printed `SAME` for both programs, and the checks of the test side passed 10 of 10.
  - `Baselines and guess methods/run_all.py`: 7 of 7 scripts the same in both runs, 43 of 43 checks.
  - The tests of the central script: 19 of 19 on made-up tables and 10 of 10 in a sandbox. The rehearsal of sections 7.2 and 7.3 in a sandbox: 6 of 6. Each printed its saved output byte for byte.
  - `all` without a sandbox: status 0 in 6 minutes; both runs of the scripts with 41 `SAME` and 4 not run, both runs on the test copies `SAME`, 235 of 235 files unchanged after each part.
  - Git in the clone showed no tracked file of `Analysis`, `Data pipeline`, `Central script` or `Baselines and guess methods` as changed by the runs, and no cache folder was left.

  **One defect was found and repaired.** With only the two datasets, `all --sandbox` had ended with status 1: the three test tools of the pipeline need datasets that the clone did not hold, and they stopped with a Python error. Section 7.6 now says what they need; the central script names the absent datasets in one line and starts nothing; and `all` lets a part that failed decide before a part that was not run (two new tests, T18 and T19 of `Central script/test_aggregate_comparison.py`). After the repair `aggregate_comparison.py all` with a sandbox was run in the project, with all nine datasets: status 0 in 9 minutes. Its 490 lines of results (every line of a check, of a script and of a total) are those of the record of the run after the opening, with 699 files in place of 697 and with one measured number that differs from run to run: the peak memory of a `verify` run, 383 MB against 386 MB (the limit is 1,024 MB).

  **The central script is one of the 51 files whose SHA-256 was listed before the test.** 48 of the 51 have the listed SHA-256 now; the three with other content are the log of openings, the note on the form and the central script. The functions of the central script that run and compare the test side are as in commit `bed51a9`, and `final-test` printed `SAME` for both programs after the change.

  Limits: the same computer, the same Python and packages; the data files were copies of the student's downloads, not new downloads; a repeat with all nine datasets was not made from a clone. The clone, with its copies of the data, was a scratch folder and is not kept.

Not tested: another computer, another operating system, another version of Python or of the packages, and the two download addresses of section 7.1 after the student's first download.

## 9. What is open, and limits

- **Results on test data exist since 2026-11-22 (section 11).** The rest of this point is the history of the rule. Method on a test copy, confirmed by the student (entry 116): the same calculation, with the slope fitted on the test rows. The AI wrote the rule for scoring as a draft. Its first version scored three categories (decision record, "Draft of a completed story"; numbers in `Analysis/15 Draft test rule/` and `Analysis/19 Adopted versions/`). After the student's decision of entry 126 the AI rewrote it to score the test difference itself (same section, "Parts 6 to 10, second version"; numbers in `Analysis/24 Test rule without categories/`). By the student's decisions of entry 128 the gaps of the twelve outcomes are not combined and the first guesses are compared with the results in words; no line for a clear result was set at that point (lines at 5% followed in entry 134, below). **The student accepted the second version on 2026-11-20 (entry 130)**, after the AI's check of the student's own description of the method (entry 129; `Analysis/25 Check of the description of the method/`), and decided that the redraws stay as the scripts make them. The accepted rule in short: for each outcome, with d the training difference and s its standard error, the story "no effect" is a normal curve around 0 with a spread of 2 s for the test difference, and the story "effect" a normal curve around d with a spread of √5 s; the score of a curve is log10 of its height at the test difference; the gap is the score of "effect" minus the score of "no effect". The rule is not part of this guide's reference results. Open on 2026-11-22, before the opening: the opening of the test sets and the run on them, which the student ordered in entry 159; both were carried out at 10:51 on that day (section 11). Open after it: what the results mean, which is the student's to say. (The rule for a household size without one of the two groups is the fallback of section 5, C8; the student's second round of guesses was made on 2026-11-22, see below.)
- **The lines at 5%** (decision of the student, entry 134; formulas and gap-fills by the AI, entry 135; `Analysis/27 Lines at 5 percent/`). "By chance" is read as: if the story "no effect" is true. Two lines per outcome, both for the difference D found in a test copy, both fixed before any test set is opened and saved in `thresholds.csv`:

  ```
  z = 1.959964                                   (a normal curve holds 5% beyond z spreads, both sides together)
  difference line = z × 2 × s                    D counts as beyond the line if |D| > difference line
  gap(D) = log10 height of the curve of "effect" at D − log10 height of the curve of "no effect" at D
         = lowest + a × (D − vertex)² / ln 10    with a = [1/(2 s)² − 1/(5 s²)] / 2 and vertex = −4 d
  gap line = the gap g for which  P(gap ≥ g) = 5%  if D follows the curve of "no effect"
  ```

  The gap line has no closed formula unless d = 0; it is found by halving (`threshold_rule.gap_line`). Because the gap is a parabola in D, a gap line is also a pair of edges for D. They are not the edges of the difference line: the gap line listens to the direction of the training difference. For ten outcomes it is in practice reached on the side of the training difference only, at 3.29 to 3.30 training standard errors from zero (the difference line lies at 3.92). The twelve gap lines lie between +0.12 and +0.54. If "no effect" is true, each line is crossed in 5% of cases and at least one of the two in 6.1% to 7.5%. For the training copy's own difference the line is z × s; rows 10, 11 and 12 lie beyond it. **By the student's decision of entry 136 a result counts as clear only when both lines are crossed**; the program prints both lines and that verdict. Both lines are crossed where D lies at or beyond two edges (`threshold_rule.clear_region`): on the side of the training difference the edge is the difference line, on the other side the far edge of the gap line. If "no effect" is true, a clear result comes up in 2.50% to 3.90% of cases per outcome: 2.50% on the side of the training difference, and on the other side 0.00% to 0.05% for ten outcomes, 1.40% for row 2 and 0.38% for row 7 (`thresholds.py`, part 7).
- **The program for the test copies** (`Analysis/28 Program for the test rule/apply_test_rule.py`, entry 135). `python -I -B apply_test_rule.py` runs a rehearsal on the training copies only: it repeats the reference results, and it runs the whole procedure on an inner split of the training copies, whose numbers are not results. `python -I -B apply_test_rule.py --side test` is the run on the locked test copies. It stops without reading them until both datasets have a line in the opening log, which only the student writes, with `Data pipeline/open_test_set.py`. It reads d and s from `reference_results.csv` and the lines from `thresholds.csv`, and prints the SHA-256 of both and of the guesses file. Three repairs were made on 2026-11-22, before any test set was opened, after a review of this program by a second AI agent (decision record, entry 160): the guesses file is read before any test copy, so that a faulty guesses file stops the run before the test copies are read (before, it was read after the whole calculation and a fault in it would have lost the report); an outcome whose standard error on the side is zero is reported with `nan` instead of stopping the report with a division by zero; and the text at the top of the file says where the inner split of the rehearsal differs from the project's own split of Illinois. None of them alters a number of a run that went through before: the rehearsal prints its saved output byte for byte. To run the same calculation on other rows, `chance_check.build_jobs`, `chance_check.oregon_table`, `illinois_revisions.adjusted_jobs` and `adopted_jobs.jobs` take the loader as a parameter since 2026-11-20; its default is the loader of the training copies, and no earlier output changed.
- **Household sizes that are left out.** Households with three names on the lottery list are left out of rows 7 to 12 by the student's decision of entry 138, on the training copies and on a test copy alike (section 2.4). The student confirmed in entry 142 that they are left out of both sides. The program prints the households it left out. On the test side the interview file holds no not-drawn three-name household (section 2.4), so a study group is missing in that size in any case. A fallback by the AI remains (section 5, C8): a remaining household size that lacks one of the two study groups in a copy is left out as well.
- **The bands are reference lines only** (section 3.5; decision record, entries 125 and 126). The student decided that the test score uses the difference itself. By entry 128 the bands are neither tested nor adjusted. Whether a band is shown beside a result in the writeup, and with which value, is not decided.
- **The student's second round of guesses was made on 2026-11-22, before any test set was opened** (decision record, entries 161 and 162). It is the student's own baseline of entry 150: no difference between the two groups, each outcome by itself, a normal curve for chance. Written into the form `Analysis/28 Program for the test rule/second_round_guesses.csv` it is centre 0 and spread 2 s for every outcome, which is the curve of the story "no effect". The AI wrote the numbers at the student's instruction. The baseline's words name no number for the spread; the 2 s is the size of chance alone for a test copy under the accepted rule. The student confirmed that spread on 2026-11-22 at 12:27, after the opening and after seeing the results (entry 165); the number had been in the form since 10:44 and was not changed. `Analysis/28 Program for the test rule/How the form of the second round was filled.md` says where each number comes from, and marks the three outcomes (10, 11 and 12) whose training difference lies beyond the student's 5% line for a training copy's own difference. Because the student's curve is the curve of "no effect", the program prints a gap of 0 between the two, and between the student's curve and "effect" the gap of the rule with the sign turned.
- **Numbers that rest on very few people.** The tracked files were reviewed for such numbers on 2026-11-19 (decision record, entry 122, which lists all places). The main ones: `Analysis/09 Oregon household size and weights/` shows differences for the Oregon cell of three-name households, in which one group has fewer than 5 people, and for three yes-or-no outcomes the number of those people who answered yes can be worked out from the printed difference. `Analysis/01 training descriptions/` prints the smallest and the largest value of 72 columns; of these 144 values, 23 are held by exactly one training row and 104 by 20 or more rows. `Analysis/05 Oregon spending cap/`, `Analysis/09` and `Analysis/13 Story check/` each print a largest value or its share. Section 4.2 of this guide gives the sizes of the three-name cell. **The student decided on 2026-11-20 that no numbers are withheld from the published files (entry 123)**, so all of these places stay as they are. The line of `SOURCES.md` on the writeup (only numbers over groups of people go in) was not changed by that decision.
- **A misreading of a Stata file by pandas would not be detected**, because the copies are compared with what pandas reads. Two partial cross-checks exist (`Data pipeline/README.md`, section 10).
- **The reference standard errors carry their own chance error** of about 1.6% each (section 4.3).
- **Methods outside the course's list.** The redraws, the adjustment for the earlier value, the survey weights and the bounds by trimming were not taught in the course. They are explained in plain words in sections 3 and 5. Which of them the two-page writeup can hold is the student's decision. Redraws from the control group only or from pooled units, and a check against a 5% line (folder 25), are not on the course's list either; they were calculated for comparison and are not part of the method.
- **Platform.** The commands are written for a Unix shell. One test script of the pipeline (`test_pipeline_functions.py`) uses a module that exists only on Unix. Nothing was tried on Windows or macOS.

## 10. Notes for an AI agent that helps with a repeat

1. The person accepts the data providers' terms. You do not create accounts, sign in or accept terms.
2. Read data only through `health_data.load_training` or `health_data.iter_training`. Do not open `Data downloads` or `Data splits/test (locked)` from analysis code. The unit tables and row maps in `Data splits` are records of the split and hold no data value; `Analysis/29` reads two of them to count households.
3. Print and report only numbers over groups of people: averages, shares, counts of groups. Never print a row, and never a value of a single person.
4. Do not try to link the six Illinois files to each other, and do not try to find out who a person is.
5. Run Python with `-I -B`. Install nothing without asking the person.
6. Take every random number from a named seed, so that your own run can be repeated.
7. Report a difference as you find it, with the command and the lines. Do not change code or settings until the numbers match.
8. Do not run `apply_test_rule.py --side test` or `aggregate_comparison.py final-test`, do not run `aggregate_comparison.py open-test-set --student-decision`, and do not write into `Data splits/test_set_opening_log.csv`, unless the person you help has decided the opening and tells you in their own words to carry it out. Opening a test set is the person's own decision, made once. (In this project the student decided it on 2026-11-22 and ordered the project's AI to type the commands; the log of openings says so in its reason, and the student's words are in entry 159 of the decision record.)
9. The decision record, the catalogue and the manifest name what the project's AI saw of whole-sample figures. If you see such a figure in a codebook or a paper, say so in your report.

## 11. Results on the test copies (2026-11-22)

Written by the AI on 2026-11-22 from the saved outputs of the run (decision record, entries 159 to 163). The numbers are what the programs printed. **What they mean is the student's decision and is not written here.**

### 11.1 What happened, in order

| Time on 2026-11-22 | What |
|---|---|
| 07:49 | The student ordered a last check of the methods against the goals, the run of the whole pipeline, and then the opening: "I permit you to view the test set and to check the research methods and pipeline using the held-out test data." (entry 159) |
| 07:54 to 08:44 | The check, the repairs and additions it led to, and the whole pipeline run with every test set locked (entry 160; section 8) |
| 10:40 | The student decided that their own baseline, "no effect", is their second-round guess, and that everything is committed before the opening (entry 161) |
| 10:44 | The AI wrote that guess into the form, at the student's instruction (entry 162; section 9) |
| 10:50 | Commit `bed51a9`: the state before the opening. In it the log of openings holds its heading and no opening |
| 10:51 | The AI opened the test sets of `illinois_wellness` and `oregon_health_insurance` at the student's order (`aggregate_comparison.py open-test-set`, twice). The log says who decided and who typed. The test sets of the seven datasets that no result uses stay locked |
| 10:51 | `aggregate_comparison.py final-test --write`: the accepted rule (`Analysis/28 Program for the test rule/apply_test_rule.py --side test`) and the checks fixed in advance (`Analysis/31 Checks on the test side/test_side_checks.py --side test`), on the test copies. What they printed is saved beside them as `apply_test_rule test side output.txt` and `test_side_checks test side output.txt` |

The reference results d and s, the two lines per outcome and the form of guesses that this run used have the SHA-256 printed at the top of the saved output; they are the files of commit `bed51a9`.

### 11.2 The twelve differences on the test copies

D is the difference on the test copy, lever group minus control group, by the same calculation as on the training copy (for rows 3 to 6 the slope is fitted on the test rows; for rows 7 to 12 the shares of the household sizes are those of the test rows). Its standard error comes from 2,000 seeded redraws of the test units.

| # | Outcome | Units on the test side: lever group, control group | Training difference d | Training standard error s | Test difference D | Standard error of D | 95% range of D | D in its own standard errors |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 278, 118 | −0.915 | 0.793 | −1.555 | 1.576 | −4.645 to +1.535 | −0.99 |
| 2 | Illinois high blood pressure, points | 278, 118 | −0.270 | 2.703 | −2.286 | 5.429 | −12.927 to +8.354 | −0.42 |
| 3 | Illinois monthly spending, dollars | 433, 213 | +21.197 | 47.629 | +65.027 | 82.786 | −97.229 to +227.284 | +0.79 |
| 4 | Illinois any spending, points | 433, 213 | −0.465 | 1.127 | +0.862 | 2.033 | −3.122 to +4.847 | +0.42 |
| 5 | Illinois any primary-care visit, points | 432, 213 | +0.773 | 1.891 | −3.101 | 3.817 | −10.582 to +4.380 | −0.81 |
| 6 | Illinois current smoker, points | 482, 237 | −0.950 | 0.535 | −1.188 | 1.308 | −3.751 to +1.375 | −0.91 |
| 7 | Oregon systolic blood pressure, mm Hg | 1169, 1058 | +0.092 | 0.374 | −0.412 | 0.768 | −1.917 to +1.093 | −0.54 |
| 8 | Oregon high blood pressure, points | 1169, 1058 | −0.522 | 1.141 | −5.465 | 2.224 | −9.823 to −1.106 | −2.46 |
| 9 | Oregon out-of-pocket spending, dollars a year | 1167, 1060 | −68.787 | 43.390 | −42.883 | 79.999 | −199.678 to +113.912 | −0.54 |
| 10 | Oregon any out-of-pocket spending, points | 1167, 1060 | −3.728 | 1.114 | −3.309 | 2.161 | −7.545 to +0.926 | −1.53 |
| 11 | Oregon got all needed care, points | 1169, 1062 | +3.417 | 1.069 | +0.075 | 2.105 | −4.052 to +4.201 | +0.04 |
| 12 | Oregon cholesterol checked, points | 1091, 1000 | +4.088 | 1.025 | +1.498 | 2.110 | −2.639 to +5.634 | +0.71 |

### 11.3 The accepted rule applied: scores, gap, the two lines at 5%

Score = log10 of the height of a story's curve at D. Gap = score of "effect" minus score of "no effect". Both chances are calculated on the curve of the story "no effect" (spread 2 s). A result counts as clear only when both lines are crossed (the student's decision of entry 136).

| # | Outcome | Score of "no effect" | Score of "effect" | Gap | Chance, if "no effect", of a difference at least this far from zero | Difference line | D beyond it | Chance, if "no effect", of a gap at least this large | Gap line | Gap at or above it | Clear result: both lines crossed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | −0.8082 | −0.6761 | +0.1320 | 32.684% | 3.109 | no | 16.342% | +0.3410 | no | no |
| 2 | Illinois high blood pressure, points | −1.1709 | −1.2046 | −0.0338 | 67.240% | 10.597 | no | 54.153% | +0.1228 | no | no |
| 3 | Illinois monthly spending, dollars | −2.4792 | −2.4632 | +0.0160 | 49.483% | 186.703 | no | 25.431% | +0.1883 | no | no |
| 4 | Illinois any spending, points | −0.7838 | −0.8607 | −0.0769 | 70.205% | 4.418 | no | 75.159% | +0.1805 | no | no |
| 5 | Illinois any primary-care visit, points | −1.1228 | −1.2075 | −0.0848 | 41.214% | 7.411 | no | 99.875% | +0.1797 | no | no |
| 6 | Illinois current smoker, points | −0.6960 | −0.4856 | +0.2104 | 26.712% | 2.098 | no | 13.356% | +0.4394 | no | no |
| 7 | Oregon systolic blood pressure, mm Hg | −0.3392 | −0.4006 | −0.0614 | 58.187% | 1.467 | no | 95.777% | +0.1438 | no | no |
| 8 | Oregon high blood pressure, points | −2.0029 | −1.6208 | +0.3821 | 1.662% | 4.472 | yes | 0.832% | +0.1913 | yes | **yes** |
| 9 | Oregon out-of-pocket spending, dollars a year | −2.3905 | −2.4014 | −0.0109 | 62.120% | 170.085 | no | 31.060% | +0.4129 | no | no |
| 10 | Oregon any out-of-pocket spending, points | −1.2260 | −0.8017 | +0.4243 | 13.755% | 4.368 | no | 6.878% | +0.5389 | no | no |
| 11 | Oregon got all needed care, points | −0.7294 | −1.2021 | −0.4727 | 97.207% | 4.191 | no | 48.603% | +0.5387 | no | no |
| 12 | Oregon cholesterol checked, points | −0.8268 | −1.0365 | −0.2097 | 46.511% | 4.019 | no | 23.256% | +0.5179 | no | no |

The program's last column says "yes" for outcome 8 and "no" for the other 11.

Household sizes: by the student's decision households with three names on the lottery list are left out of rows 7 to 12. On the test side the program left out, in each of these six rows, 1 drawn household of that size and no not-drawn one. No further household size had to be left out.

### 11.4 The student's second-round guess

The student's curve is centre 0 and spread 2 s for every outcome (section 9). It is the curve of the story "no effect", so its score minus the score of "no effect" is 0.0000 in all twelve rows, and its score minus the score of "effect" is the gap of section 11.3 with the sign turned:

| # | Outcome | Centre | Spread | Score of the student's curve minus score of "no effect" | minus score of "effect" |
|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 0.000 | 1.586 | 0.0000 | −0.1320 |
| 2 | Illinois high blood pressure, points | 0.000 | 5.407 | 0.0000 | +0.0338 |
| 3 | Illinois monthly spending, dollars | 0.000 | 95.258 | 0.0000 | −0.0160 |
| 4 | Illinois any spending, points | 0.000 | 2.254 | 0.0000 | +0.0769 |
| 5 | Illinois any primary-care visit, points | 0.000 | 3.781 | 0.0000 | +0.0848 |
| 6 | Illinois current smoker, points | 0.000 | 1.070 | 0.0000 | −0.2104 |
| 7 | Oregon systolic blood pressure, mm Hg | 0.000 | 0.749 | 0.0000 | +0.0614 |
| 8 | Oregon high blood pressure, points | 0.000 | 2.282 | 0.0000 | −0.3821 |
| 9 | Oregon out-of-pocket spending, dollars a year | 0.000 | 86.780 | 0.0000 | +0.0109 |
| 10 | Oregon any out-of-pocket spending, points | 0.000 | 2.229 | 0.0000 | −0.4243 |
| 11 | Oregon got all needed care, points | 0.000 | 2.138 | 0.0000 | +0.4727 |
| 12 | Oregon cholesterol checked, points | 0.000 | 2.051 | 0.0000 | +0.2097 |

### 11.5 The checks on the test copies that were fixed in advance

`Analysis/31 Checks on the test side/test_side_checks test side output.txt`: 10 of 10 checks passed. In short:

- **A second calculation with other formulas** (plain averages; a weighted least-squares fit for rows 3 to 6; persons summed per household size for rows 7 to 12) gives the program's twelve test differences; the largest distance is 1.85e-13. The same second calculation gives the reference results on the training copies.
- **The program's function, called a second time and with the outcomes in reverse order,** gives the same output bit for bit; the global random state of numpy is untouched.
- **The loader** gives the same tables on a second call.
- **The five test copies that the comparisons read** have the SHA-256 recorded at the build before and after all calls, the recorded number of rows, and the columns and stored types of their training copies.
- **No Oregon person and no Oregon household is on both sides,** and every interviewed person of the test side is in the descriptive file of the test side. (Illinois has no identifier column; `verify` checks its units on the split's row maps.)
- **Three-name households:** the program names 1 drawn and 0 not-drawn households of that size per row; the split's row map records 4 drawn and 0 not-drawn ones for the test side of the interview file.
- **Every reported number is finite**, and every standard error is above zero.

Numbers without a verdict, printed for the student to read. The first table sets the spread measured on the test side beside the factor 2 of the accepted rule. The verdicts of section 11.3 use 2 s, not the measured standard error.

| # | Outcome | Units, training side: lever, control | Units, test side: lever, control | Factor from the counts of units alone | Training standard error s | Standard error measured on the test side | Measured, in training standard errors | The rule's factor |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 1131, 477 | 278, 118 | 2.012 | 0.793 | 1.576 | 1.988 | 2.0 |
| 2 | Illinois high blood pressure, points | 1131, 477 | 278, 118 | 2.012 | 2.703 | 5.429 | 2.008 | 2.0 |
| 3 | Illinois monthly spending, dollars | 1717, 802 | 433, 213 | 1.957 | 47.629 | 82.786 | 1.738 | 2.0 |
| 4 | Illinois any spending, points | 1717, 802 | 433, 213 | 1.957 | 1.127 | 2.033 | 1.804 | 2.0 |
| 5 | Illinois any primary-care visit, points | 1717, 802 | 432, 213 | 1.958 | 1.891 | 3.817 | 2.019 | 2.0 |
| 6 | Illinois current smoker, points | 1928, 919 | 482, 237 | 1.979 | 0.535 | 1.308 | 2.443 | 2.0 |
| 7 | Oregon systolic blood pressure, mm Hg | 4388, 4285 | 1169, 1058 | 1.976 | 0.374 | 0.768 | 2.052 | 2.0 |
| 8 | Oregon high blood pressure, points | 4388, 4285 | 1169, 1058 | 1.976 | 1.141 | 2.224 | 1.949 | 2.0 |
| 9 | Oregon out-of-pocket spending, dollars a year | 4391, 4280 | 1167, 1060 | 1.975 | 43.390 | 79.999 | 1.844 | 2.0 |
| 10 | Oregon any out-of-pocket spending, points | 4392, 4284 | 1167, 1060 | 1.976 | 1.114 | 2.161 | 1.939 | 2.0 |
| 11 | Oregon got all needed care, points | 4398, 4294 | 1169, 1062 | 1.976 | 1.069 | 2.105 | 1.969 | 2.0 |
| 12 | Oregon cholesterol checked, points | 4117, 4026 | 1091, 1000 | 1.975 | 1.025 | 2.110 | 2.058 | 2.0 |

| # | Outcome | Share of the 2,000 redrawn test differences within 1.959964 standard errors of D (a normal curve: 95.0%) | Skew (a normal curve: 0) | D in spreads of "no effect", D / (2 s) | Inside the middle 95% of "no effect" | D from the centre of "effect" in its spreads, (D − d) / (√5 s) | Inside the middle 95% of "effect" |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 95.2% | 0.01 | −0.98 | yes | −0.36 | yes |
| 2 | Illinois high blood pressure, points | 95.0% | 0.02 | −0.42 | yes | −0.33 | yes |
| 3 | Illinois monthly spending, dollars | 94.9% | 0.00 | +0.68 | yes | +0.41 | yes |
| 4 | Illinois any spending, points | 94.7% | 0.10 | +0.38 | yes | +0.53 | yes |
| 5 | Illinois any primary-care visit, points | 95.3% | −0.10 | −0.82 | yes | −0.92 | yes |
| 6 | Illinois current smoker, points | 95.8% | −0.12 | −1.11 | yes | −0.20 | yes |
| 7 | Oregon systolic blood pressure, mm Hg | 94.8% | −0.02 | −0.55 | yes | −0.60 | yes |
| 8 | Oregon high blood pressure, points | 95.2% | −0.08 | −2.39 | no | −1.94 | yes |
| 9 | Oregon out-of-pocket spending, dollars a year | 94.8% | −0.26 | −0.49 | yes | +0.27 | yes |
| 10 | Oregon any out-of-pocket spending, points | 95.0% | 0.06 | −1.48 | yes | +0.17 | yes |
| 11 | Oregon got all needed care, points | 95.3% | −0.05 | +0.04 | yes | −1.40 | yes |
| 12 | Oregon cholesterol checked, points | 95.2% | −0.00 | +0.73 | yes | −1.13 | yes |

### 11.6 A second AI agent recalculated the twelve test differences

Done on 2026-11-22 after the opening (decision record, entry 163). The agent was a Claude Sonnet model started by the project's AI. It was told to read sections 2 and 3 of this guide without section 3.7 and the first lines of `Data pipeline/health_data.py`, to read the test copies through the loader, and to open no other file of the project. It was given no result. It wrote its own code.

- **Differences:** all twelve equal the program's to six decimals.
- **Units:** equal in 12 of 12 rows.
- **Standard errors,** from the agent's own seeds: between 96.0% and 103.6% of the program's.
- The project's AI ran the agent's script again and got the numbers the agent had reported.
- The agent named ten places where it had to choose: its seeds; the scale of the stored yes-or-no values, which it looked up in the test copies; rows with missing values; rows with a weight of zero; how the two Oregon files are joined; and the order of its draws.

Limits: same computer, same Python and numpy; the agent's code is not kept in the project.

### 11.7 The baselines recorded before the test, scored on these differences

This is not part of the method. `Baselines and guess methods/7 Baselines scored on the test differences/` scores every curve that was on record before the opening on the twelve test differences, each outcome by itself and with nothing added up: the seven guess sheets, of which the sheet "baseline 1" holds the numbers of the student's guess, and 76 curves from other trials for the outcomes 1, 2, 3, 5, 6, 11 and 12. Its 5 checks passed; among them, that the files it scores have the SHA-256 recorded before the opening, and that its twelve test differences are those of section 11.2.

### 11.8 How another person can repeat the test side

1. Repeat the training side first (section 7). Your split must give the project's SHA-256 for every generated file.
2. Opening a test set is your own decision, made once (section 10, note 8): `python -I -B aggregate_comparison.py open-test-set --dataset illinois_wellness --reason "<your reason>" --student-decision`, and the same for `oregon_health_insurance`.
3. `python -I -B aggregate_comparison.py final-test`. You should see two lines that begin with `SAME`: what the two programs print for you is compared with the project's saved outputs, and the lines that hold the time and the reason of an opening are left out of the comparison.
4. With your own code: sections 2 and 3 on the test copies, loaded with `health_data.load_test`; compare with section 11.2 by the rules of section 4.3.

Steps 1 to 3 were followed on 2026-11-22 in a fresh clone of the repository (section 8): with the clone's own opening, `final-test` printed two lines that begin with `SAME`.

### 11.9 Facts written down before the opening that bear on reading these numbers

None of these is a conclusion. All were in the record before any test set was opened (entry 160, point 3).

- **Twelve outcomes, each with its own lines at 5%.** If "no effect" is true for all twelve, at least one clear result comes up in 27.66% of cases if the twelve were separate pieces of evidence, and in 27.01% with the correlations measured inside the files (`Analysis/27 Lines at 5 percent/thresholds output.txt`, part 6). The twelve gaps are not combined (the student's decision of entry 128).
- **What a test copy can show.** If the true difference equals the training difference, a clear result comes up in 3.6% to 14.2% of cases for the outcomes 1 to 9, and in 38.7%, 35.9% and 51.3% for the outcomes 10, 11 and 12 (same output, part 7).
- **Outcomes of one file are not separate pieces of evidence.** In redraws of the training copy the difference of the blood pressure average and the difference of the share with high blood pressure moved together with a correlation of about 0.7, in Illinois (rows 1 and 2) and in Oregon (rows 7 and 8) (decision record, part 8 of the rule).
- **The verdict uses the story's spread, 2 s,** not the standard error measured on the test side. Section 11.5 shows both.
- **The first guesses** of the student (entries 64 and 66) are compared with the results in words, by the student (entry 128). That comparison is not made here.

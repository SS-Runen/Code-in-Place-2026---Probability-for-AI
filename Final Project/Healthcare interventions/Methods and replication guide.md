# Methods and replication guide (healthcare variant)

Final project, Probability for AI. Written by the AI (Claude) on 2026-11-19 at the student's request (decision record, entries 117 and 118).

**What this file is for.** Another person, with or without an AI agent, should be able to repeat every number of this project's training analysis and then say "the same" or "not the same". The file lists the variables, the calculations, the assumptions, the data pipeline, the steps to repeat the work, and the numbers to compare with.

**Who decided what.** The student decided the question, the twelve outcomes, the bands and the version of each comparison. The AI wrote all code and filled gaps in the method; the student confirmed those gap-fills with cautions attached (entry 116). Numbers in brackets such as "(entry 86)" point to `AI use and decision record.md` in this folder.

**State of the project on 2026-11-19.**

- The training copies have been analysed. No test set has been opened.
- The rule for scoring on the test sets is a draft by the AI. The student has not accepted it (section 9).
- All data is real. Nothing is simulated.

**What other people can get.** The code, the saved outputs, the hash records and this guide were committed to git on 2026-11-19 (decision record, entry 120). The data itself is never committed. Other people can follow section 7 once the student has published that commit; publishing is the student's step, and the AI did not check whether the repository on GitHub can be read by others.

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

All twelve have equal standing (entry 60). "Points" means percentage points. The rows with a value are counts of the training copies.

| # | Study | Outcome | Unit | Training copy | Column | How the value is obtained | Rows used: lever, control |
|---|---|---|---|---|---|---|---|
| 1 | Illinois | Systolic blood pressure at the 2017 screening | mm Hg | `biometrics.csv` | `systolic_2017` | As stored | 1,131, 477 |
| 2 | Illinois | High blood pressure (130/80 or above) at the 2017 screening | points | `biometrics.csv` | `high_bp_2017` | As stored (0 or 100) | 1,131, 477 |
| 3 | Illinois | Average monthly medical spending, August 2016 to July 2017 | dollars a month | `claims.csv` | `spend_0816_0717` | As stored | 1,717, 802 |
| 4 | Illinois | Any medical spending, same months | points | `claims.csv` | `nonzero_spend_0816_0717` | Stored 0 or 1, multiplied by 100 | 1,717, 802 |
| 5 | Illinois | Any visit to a primary-care doctor, same months | points | `claims.csv` | `pcp_any_visits_0816_0717` | As stored (0 or 100) | 1,717, 802 |
| 6 | Illinois | Current smoker in the 2017 survey | points | `online_surveys.csv` | `cursmk_0717` | Stored 0 or 1, multiplied by 100 | 1,928, 919 |
| 7 | Oregon | Systolic blood pressure at the interview (average of three readings) | mm Hg | `oregonhie_inperson_vars.csv` | `bp_sar_inp` | As stored | 5,035, 4,667 |
| 8 | Oregon | High blood pressure (130/80 or above) at the interview | points | same | calculated | 100 if `bp_sar_inp` ≥ 130 or `bp_dar_inp` ≥ 80, else 0; only where both readings exist | 5,035, 4,667 |
| 9 | Oregon | Out-of-pocket medical spending in the 12 months before the interview | dollars a year | same | `tot_med_spend_other_inp` | As stored | 5,036, 4,662 |
| 10 | Oregon | Any out-of-pocket medical spending | points | same | `any_oop_spending_inp` | Stored 0 or 1, multiplied by 100 | 5,038, 4,667 |
| 11 | Oregon | Got all needed medical care | points | same | `needmet_med_inp` | Stored 0 or 1, multiplied by 100 | 5,046, 4,677 |
| 12 | Oregon | Cholesterol checked in the last 12 months | points | same | `chl_chk_inp` | Stored 0 or 1, multiplied by 100 | 4,692, 4,373 |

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
| `numhh_list` | `oregonhie_descriptive_vars.csv` | Number of household members on the lottery list (1, 2 or 3); comparisons are made inside each value | 7 to 12 |
| `bp_dar_inp` | `oregonhie_inperson_vars.csv` | Diastolic blood pressure, for the flag of outcome 8 | 8 |

The Illinois blood pressure outcomes have no earlier value that could be used: the control group was not screened in 2016.

### 2.4 Rules that hold for every outcome

- **Which rows.** A row is used if every column that the outcome's calculation needs is filled: the outcome, and where they apply the earlier value and the weight. No value is filled in for a missing one.
- **Yes-or-no columns** are put on the scale 0 and 100, so that an average is a share in percent and a difference is in percentage points. This holds for the earlier values of rows 4 to 6 too, so the slopes of section 4.1 are on that scale for both values.
- **Number type.** Every value is turned into a 64-bit decimal number before anything is multiplied or summed. Several columns are stored as 32-bit numbers, among them the Oregon weights, the Illinois spending columns and the Oregon identifiers `person_id` and `household_id` (whole numbers small enough to be stored exactly).
- **No other column is used.** Age, sex and other characteristics do not enter. Neither do the Illinois assignment strata (section 5, C6).
- **Illinois files stand alone.** The six Illinois files cannot be linked to each other and list people in different orders. Each outcome is calculated inside its own file.
- **Oregon households.** A household's group and list size are the `treatment` and `numhh_list` of its members. In the training copy no household has two values of either.
- **Oregon join.** All 16,466 rows of the interview training copy find their row in the descriptive training copy. All 16,466 have a weight; 5,569 weights are exactly 0, and none of those rows has an outcome value.

## 3. The calculations

Three versions are used. Which outcome gets which version was decided by the student (entries 75 to 86, 103 and 116).

| Rows | Version | Why this version |
|---|---|---|
| 1, 2 | Plain difference | No earlier value exists for the control group |
| 3 to 6 | Adjusted for the earlier value; row 3 also weighted by months of coverage | The file holds the same measure from before the programme (entry 103). Average spending is measured with less noise for people with more covered months (entry 81) |
| 7 to 12 | Survey weights, inside each household size | The provider's guide requires both (entry 86) |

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

Plain words: a household with two names on the list was more likely to be drawn than a household with one. So drawn and not-drawn people are compared only with people of the same list size, and the three comparisons are then combined. The survey weight makes the people who were interviewed stand for all who were sampled.

`y` is the outcome, `w` the weight `weight_total_inp`, `c` the list size (1, 2, 3), `g` the group:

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

The exact order of the random draws matters only for getting the same digits as the project. With `rng = numpy.random.default_rng(seed number)` (section 3.6):

```
repeat 20 times (each time 100 redraws):
    Illinois:  i1 = rng.integers(0, n1, size=(100, n1))      # positions in the lever group
               i0 = rng.integers(0, n0, size=(100, n0))      # positions in the control group
    Oregon:    for list size 1, then 2, then 3:
                   i1 = rng.integers(0, h1, size=(100, h1))  # positions among the drawn households of that size
                   i0 = rng.integers(0, h0, size=(100, h0))  # positions among the not-drawn households of that size
               (all six tables of positions are drawn before any difference is calculated)
    each of the 100 lines of positions gives one recalculated difference
```

Order of units inside a group: Illinois, the order of the rows in the training copy after the unused rows are removed. Oregon, ascending `household_id` among the households that have at least one used row. For Oregon the code first sums `w·y` and `w` per household and then draws households.

### 3.5 Difference in standard errors, band and category

```
difference in standard errors = difference / standard error
```

The student set a band for "about the same" for each outcome (entries 68 to 72): 5 mm Hg for blood pressure, 5 points for every yes-or-no outcome, $58.30 a month for Illinois spending and $61.32 a year for Oregon spending. The two dollar bands are 10% of an overall average: $583.04, the weighted average of the 2,579 Illinois training rows with a value, and $613.20, the average printed in the Oregon codebook for the whole sample.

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
| 7 | `chance check 2026-11-19, row 7, weighted, within household size` | 17460299911506033122 |
| 8 | `chance check 2026-11-19, row 8, weighted, within household size` | 2682432738122522775 |
| 9 | `chance check 2026-11-19, row 9, weighted, within household size` | 12914250318779328464 |
| 10 | `chance check 2026-11-19, row 10, weighted, within household size` | 14279870344186500395 |
| 11 | `chance check 2026-11-19, row 11, weighted, within household size` | 17714329258677704453 |
| 12 | `chance check 2026-11-19, row 12, weighted, within household size` | 15366619813884359792 |

### 3.7 Where the code is

| What | File in `Analysis/` | Functions |
|---|---|---|
| Rows 1, 2 and 7 to 12: values, cells, difference, redraws | `11 Chance check/chance_check.py` | `build_jobs`, `oregon_table`, `cell`, `combined`, `redraw`, `yes_no` |
| Rows 3 to 6: values, adjusted difference, redraws | `18 Illinois revisions from the paper/illinois_revisions.py` | `adjusted_jobs`, `sums`, `differences`, `redraw_both` |
| The twelve results in one table | `19 Adopted versions/adopted_versions.py` | |
| The twelve results with more decimals, as a file a program can read | `22 Replication check/reference_results.py`, which writes `reference_results.csv` | |
| Reading the data, and the seeds | `Data pipeline/health_data.py` | `load_training`, `analysis_seed`, `analysis_rng` |

## 4. Reference results

### 4.1 The twelve results on the training copies

From `Analysis/22 Replication check/reference_results.csv`. The first twelve lines of section 1 of `Analysis/19 Adopted versions/adopted_versions output.txt` show the same numbers with fewer decimals.

| # | Outcome | Persons: lever, control | Units redrawn: lever, control | Difference | Standard error | In standard errors | Slope | Category |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 1,131, 477 | 1,131, 477 | −0.915247 | 0.793022 | −1.1541 | | same |
| 2 | Illinois high blood pressure, points | 1,131, 477 | 1,131, 477 | −0.270257 | 2.703435 | −0.1000 | | same |
| 3 | Illinois monthly spending, dollars | 1,717, 802 | 1,717, 802 | +21.197301 | 47.629110 | +0.4450 | 0.669294 | same |
| 4 | Illinois any spending, points | 1,717, 802 | 1,717, 802 | −0.464697 | 1.126984 | −0.4123 | 0.353353 | same |
| 5 | Illinois any primary-care visit, points | 1,717, 802 | 1,717, 802 | +0.773182 | 1.890570 | +0.4090 | 0.329530 | same |
| 6 | Illinois current smoker, points | 1,928, 919 | 1,928, 919 | −0.950033 | 0.535176 | −1.7752 | 0.841018 | same |
| 7 | Oregon systolic blood pressure, mm Hg | 5,035, 4,667 | 4,394, 4,286 households | +0.085063 | 0.378675 | +0.2246 | | same |
| 8 | Oregon high blood pressure, points | 5,035, 4,667 | 4,394, 4,286 households | −0.476258 | 1.124120 | −0.4237 | | same |
| 9 | Oregon out-of-pocket spending, dollars a year | 5,036, 4,662 | 4,397, 4,281 households | −68.398909 | 43.718346 | −1.5645 | | lower |
| 10 | Oregon any out-of-pocket spending, points | 5,038, 4,667 | 4,398, 4,285 households | −3.800574 | 1.090553 | −3.4850 | | same |
| 11 | Oregon got all needed care, points | 5,046, 4,677 | 4,404, 4,295 households | +3.391116 | 1.074613 | +3.1557 | | same |
| 12 | Oregon cholesterol checked, points | 4,692, 4,373 | 4,123, 4,027 households | +4.028299 | 1.052487 | +3.8274 | | same |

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

| # | Rows, size 1: drawn, not drawn | Rows, size 2 | Rows, size 3 | Households per size: (drawn, not drawn) | Weighted difference, size 1 | Size 2 |
|---|---|---|---|---|---|---|
| 7 | 3,594, 3,758 | 1,428, 907 | 13, 2 | (3,594, 3,758), (794, 527), (6, 1) | +0.07 | +0.17 |
| 8 | 3,594, 3,758 | 1,428, 907 | 13, 2 | (3,594, 3,758), (794, 527), (6, 1) | −0.96 | +0.82 |
| 9 | 3,597, 3,751 | 1,426, 909 | 13, 2 | (3,597, 3,751), (794, 529), (6, 1) | −120.01 | +87.09 |
| 10 | 3,598, 3,755 | 1,427, 910 | 13, 2 | (3,598, 3,755), (794, 529), (6, 1) | −4.90 | −0.16 |
| 11 | 3,604, 3,765 | 1,430, 910 | 12, 2 | (3,604, 3,765), (794, 529), (6, 1) | +4.30 | +0.72 |
| 12 | 3,338, 3,509 | 1,341, 862 | 13, 2 | (3,338, 3,509), (779, 517), (6, 1) | +3.50 | +5.86 |

The differences of size 3 are left out of this table, because that cell holds two not-drawn people (section 9).

**Standard errors from formulas, without redraws**, for comparison:

| # | From the redraws | From a formula | Formula used |
|---|---|---|---|
| 1 | 0.793 | 0.80 | Square root of (variance of group 1 / its size + variance of group 0 / its size) |
| 2 | 2.703 | 2.73 | same |
| 3 | 47.629 | 46.795 | Textbook formula for a fitted line |
| 4 | 1.127 | 1.143 | same |
| 5 | 1.891 | 1.969 | same |
| 6 | 0.535 | 0.531 | same |
| 7 | 0.379 | 0.376 | One weighted line with indicator variables for list size, households treated as units |
| 8 | 1.124 | 1.098 | same |
| 9 | 43.718 | 43.471 | same |
| 10 | 1.091 | 1.110 | same |
| 11 | 1.075 | 1.079 | same |
| 12 | 1.052 | 1.042 | same |

Sources: `Analysis/11 Chance check/` (rows 1 and 2; its output prints twice the standard error), folder 20 (rows 3 to 6), `Analysis/22 Replication check/oregon_regression_version.py` (rows 7 to 12). For rows 7 to 12 the formula belongs to a slightly different calculation, whose differences are +0.09, −0.51, −69.00, −3.77, +3.41 and +4.06 (section 5, C4).

### 4.3 How close a repeat must be

| Number | A repeat agrees if | Why |
|---|---|---|
| Counts of persons and units | Equal | No rounding and no chance is involved |
| Difference, slope | Within 0.0001 of the reference | A difference uses no random number. Sums taken in another order differ only far beyond the sixth decimal |
| Category | Equal | It follows from the difference and the band |
| Standard error, same seed, same order of draws, numpy 2.5.4 | Equal to the six decimals shown | Seeded: on the student's computer every rerun gave the same digits |
| Standard error, other random numbers (another seed, program or numpy version) | Within 7% of the reference | See below |
| Difference in standard errors | Follows from the two numbers above | |

**How the 7% was found** (`Analysis/22 Replication check/redraw_tolerance.py`). A spread estimated from 2,000 draws is itself uncertain by about 1.6% (formula: 1 / √(2 × 1,999)). Two such estimates differ by about 2.2%. The script recalculated every standard error with 20 other seeds, 240 in all: 198 were within 3% of the reference, 234 within 5%, all 240 within 7%; the largest distance was 6.71% (row 5: its reference value is 1.891, and the 20 others range from 1.890 to 2.017). A standard error more than 10% away from the reference is therefore a real disagreement and not chance.

With the 20 other seeds, the differences in standard errors of rows 10, 11 and 12 ranged from −3.35 to −3.52, +3.06 to +3.23 and +3.74 to +4.02. Row 6 ranged from −1.75 to −1.83. All other rows stayed between −1.64 and +0.47.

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
| C4 | Oregon: list sizes are combined by their share of the summed weights. The provider's guide names "indicator variables or another approach" | Student chose "weighted, within size" (86); the combining rule is the AI's | One weighted line with indicator variables (folder 22) | Differences within 0.03 standard errors of the adopted ones; standard errors between 98% and 102% of the adopted ones |
| C5 | Oregon: the three-name households stay a cell of their own, although it holds one not-drawn household | AI, confirmed (116) | Three-name households joined to two-name households (folder 21, part 6) | Largest change: −69.06 against −68.40 dollars |
| C6 | Illinois: the groups used for the random assignment (strata) are left out | AI. Not chosen by the student (116) | One constant per stratum, 69 strata (folder 21, part 1) | Rows 1 to 5 become −0.59, +0.86, +25.91, −0.44 and +0.45; standard errors between 6.9% smaller (row 1) and 3.5% larger (row 5). The survey file has no stratum number, so row 6 cannot be checked |
| C7 | A share is compared in points, not as a ratio or as odds | Student's guesses and bands are in points (66 to 72) | Folder 12 | For row 6 the same change is −2.0 points, −27.4% of the control share, or an odds ratio of 0.71 (plain version) |

### D. About the standard error

| # | Assumption | Check | Found |
|---|---|---|---|
| D1 | Persons (Illinois) and households (Oregon) do not influence each other | None | Not checked |
| D2 | The people in the training copy stand for the people the study could have drawn | None; this is what the redraws rest on | Not checked |
| D3 | 2,000 redraws are enough | Other seeds (folder 22); formulas without redraws (section 4.2) | Section 4.3. Formula and redraws differ by at most 4.2% (row 5: 1.969 against 1.891) |
| D4 | The difference follows a normal curve (the student's story, entry 91) | Shape of the 2,000 redrawn differences (folders 13 and 19) | Between 94.2% and 95.6% of them lie within 1.96 standard errors; the skew is between −0.10 and +0.10 |
| D5 | Group sizes are fixed numbers | None | By design of the redraws |

### E. About what the numbers can mean

- **E1.** A difference is the effect of being offered, not of taking part. A per-participant figure needs one more assumption (that the offer changes nothing for those who do not take part) and divides by 0.562 (Illinois) or 0.238 (Oregon). It is not among the twelve results.
- **E2.** The twelve standard errors are each for one outcome alone. Looking at twelve outcomes at once makes a large value by chance more likely. The draft of section 9 names levels for this; they are not accepted.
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

**The software.** Python 3.14.10 with numpy 2.5.4, pandas 3.1.1 and scipy 1.18.1 (`requirements.txt`), on Linux. Nothing else outside Python's standard library is used. Other versions were not tried. The pipeline reads the labels of the Stata files through internals of pandas 3.1.1, and another numpy version may draw other random numbers from the same seed.

**The code.** This repository, once the student has published the Analysis folder (see the top of this file).

In all commands, `python` stands for that Python. The flag `-I` stops Python from importing code from the current folder or the data folders; `-B` stops it from writing cache files.

### 7.2 Rebuild the copies and compare them with the project's

Tested in a sandbox on 2026-11-19 with exactly these fifteen files (section 8).

1. In your clone, rename the folder `Healthcare interventions/Data splits` to `Data splits (project records)`. It holds the project's hash records. The pipeline never overwrites, so it needs an empty place.
2. Put the fifteen files at these places under `Healthcare interventions/Data downloads/`, and nothing else beside them:
   - `Illinois Workplace Wellness Study (GitHub)/reifjulian-illinois-wellness-data-d94e43c/data/stata/` (six files)
   - `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/` (eight files)
   - `oregon_puf/OHIE_Public_Use_Files/OHIE_QJPS_Voting_Replication_Data_Code/Data/` (`oregon_voting_vars.dta`)
3. From inside `Healthcare interventions/Data pipeline`, run these four commands.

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

From inside `Healthcare interventions`:

```bash
python -I -B "Analysis/22 Replication check/replication_check.py"
```

It runs each of the 30 analysis scripts in a new process and compares what the script prints, byte for byte, with the output saved beside it. It also reports any file that a script rewrote with other content. One line per script: `SAME`, `DIFFERENT`, `NOT RUN` or `FAILED`.

What you should see with the two datasets of section 7.2: `scripts | listed=30 same=26 different=0 not run=4 failed=0`. The four scripts that are not run are in the folders `01 training descriptions` and `03 Effectiveness measures`; they read the seven datasets that the question does not use. With all nine datasets: `same=30`. The run takes about one minute.

Two warnings. The scripts overwrite their own tables, so run this in a clone or after a commit. And the scripts with redraws print the same digits only with the same numpy version.

### 7.4 Recalculate with your own code

This is the strongest test, because it does not trust the project's code.

1. Get training copies: either by section 7.2, or by programming the rule of section 6 yourself.
2. Program sections 2 and 3 without reading the project's scripts.
3. Compare your twelve results with section 4.1 or with `reference_results.csv`, by the rules of section 4.3.

Stata, R or any other program can be used. In that case the standard errors will come from other random numbers, and the 7% rule applies.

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

All on 2026-11-19, on the student's computer. The saved outputs are in `Analysis/22 Replication check/`.

- **Every analysis script was run again** by `replication_check.py`: every script printed its saved output again, and no script changed a file (`replication_check output.txt`).
- **The steps of sections 7.2 and 7.3 were rehearsed in a sandbox** that held only the fifteen data files, the code and the project's hash records (`test_replication_tools.py`, 6 of 6 tests passed). The rebuilt copies had the recorded SHA-256 in 62 of 62 files. Then two deliberate damages were applied in the sandbox: one changed digit in a saved output, and one changed value in a training copy. Both were reported. The sandbox was deleted afterwards.
- **The split rule was programmed a second time** for Illinois, with nothing but a hash function: all 4,834 sides equal the stored table.
- **The standard errors were recalculated with 240 other seeds** (section 4.3).
- **The Oregon results were recalculated in the standard-software version** (section 5, C4).

- **A second AI agent recalculated the twelve results from this guide alone** (section 7.4). It was a model of another size (Claude Sonnet), started by the project's AI. It was given sections 2 and 3 without section 3.7, with no reference result, and was told not to open the Analysis folder. It wrote its own code and read the training copies through the loader. The project's AI compared its file with `reference_results.csv`: all 96 fields (counts, differences, slopes, standard errors and categories of the twelve rows) are equal, digit for digit. The agent listed the points where it had to guess; four of them led to additions in section 2.4 (the scale of the earlier values, the number type, the group of a household, the stored type of the identifiers). Limits of this test: the agent ran on the same computer with the same Python and numpy, it saw the counts of section 2.2, and its code and report are not kept in the project.

Not tested: another computer, another operating system, another version of Python or of the packages, and the two download addresses of section 7.1 after the student's first download.

## 9. What is open, and limits

- **No result on test data exists.** Method on a test copy, confirmed by the student (entry 116): the same calculation, with the slope fitted on the test rows. The rule for scoring is a draft by the AI (decision record, "Draft of a completed story"; numbers in `Analysis/15 Draft test rule/` and `Analysis/19 Adopted versions/`). It is not accepted and is not part of this guide's reference results.
- **The student's second round of guesses is not made yet.** It comes before any test set is opened. A request to people who repeat the work before then: please do not send the student any number of the test rows. (This request is the AI's suggestion; the student has not ruled on it.)
- **Numbers that rest on very few people.** Some saved outputs hold such numbers. The Oregon cell of three-name households has 13 drawn and 2 not-drawn rows in the training copy, and `Analysis/09 Oregon household size and weights/` shows differences for it. Other saved outputs print a smallest or a largest value of a column, which is a value of a single person; examples are in `Analysis/01 training descriptions/`, `Analysis/05 Oregon spending cap/` and `Analysis/13 Story check/`. The AI has not gone through all saved outputs for such numbers. The project's rule for the writeup is that only numbers over groups of people go in. Whether these outputs are published with the code is the student's decision, and it is open.
- **A misreading of a Stata file by pandas would not be detected**, because the copies are compared with what pandas reads. Two partial cross-checks exist (`Data pipeline/README.md`, section 10).
- **The reference standard errors carry their own chance error** of about 1.6% each (section 4.3).
- **Methods outside the course's list.** The redraws, the adjustment for the earlier value, the survey weights and the bounds by trimming were not taught in the course. They are explained in plain words in sections 3 and 5. Which of them the two-page writeup can hold is the student's decision.
- **Platform.** The commands are written for a Unix shell. One test script of the pipeline (`test_pipeline_functions.py`) uses a module that exists only on Unix. Nothing was tried on Windows or macOS.

## 10. Notes for an AI agent that helps with a repeat

1. The person accepts the data providers' terms. You do not create accounts, sign in or accept terms.
2. Read data only through `health_data.load_training` or `health_data.iter_training`. Do not open `Data downloads` or `Data splits/test (locked)` from analysis code.
3. Print and report only numbers over groups of people: averages, shares, counts of groups. Never print a row, and never a value of a single person.
4. Do not try to link the six Illinois files to each other, and do not try to find out who a person is.
5. Run Python with `-I -B`. Install nothing without asking the person.
6. Take every random number from a named seed, so that your own run can be repeated.
7. Report a difference as you find it, with the command and the lines. Do not change code or settings until the numbers match.
8. The decision record, the catalogue and the manifest name what the project's AI saw of whole-sample figures. If you see such a figure in a codebook or a paper, say so in your report.

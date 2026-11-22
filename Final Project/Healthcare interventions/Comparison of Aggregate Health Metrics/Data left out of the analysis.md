# Data left out of the analysis (healthcare variant)

Final project, Probability for AI. Written by the AI (Claude) on 2026-11-20 at the student's order (decision record, entry 142): a reviewer should know which data the results do not use, without reading code and without running anything. The student decided what is left out. The AI wrote this note and the code that applies the rule. Numbers in brackets such as "(entry 138)" point to `AI use and decision record.md`, which lies one folder up, in `Healthcare interventions/`. Since 2026-11-21 this note lies in the folder of the analysis method it belongs to; paths in it are written from that folder.

## In short

- **One group of households is left out by a decision of the student:** in the Oregon study, households with three names on the lottery list. They are left out of all six Oregon results (outcomes 7 to 12), on the training copy and on the test copy alike.
- **Nothing is left out of the six Illinois results (outcomes 1 to 6) by a decision.**
- **Apart from that decision, a row is unused only where a value it needs is missing** (section 5).
- **No data file was changed.** The households are still in the downloaded files and in the training and test copies. They are left out at the moment the comparisons are calculated.
- **The test sets of the two studies were opened on 2026-11-22**, by the student's decision (decision record, entries 159 to 163). The program applied the same rule to the test copies: in each of the six Oregon rows it left out 1 drawn household with three names on the list, and no not-drawn one (`Methods and replication guide.md`, section 11). This note was written while the test sets were locked; where it says below that the test copy was not read, that holds for the time of writing (2026-11-20).

## 1. What is left out, and who decided it

In the Oregon study, people signed up for a lottery by household. The column `numhh_list` says how many members of a household were on the list: one, two or three. A row of the Oregon interview file is **not used** if that number is three.

The student decided this on 2026-11-20, in three steps (entries 138, 140 and 142). The AI had raised the question (entry 135) and counted the households (entry 141).

## 2. Why

The Oregon comparison is made inside each household size: households that were drawn in the lottery are compared with households that were not drawn and had the same number of names on the list, because that number changed the chance of being drawn. The comparisons of the household sizes are then combined.

- **On the test side there is nothing to compare.** The interview file holds four drawn three-name households on the test side and no not-drawn one (section 3). So no difference between the two study groups can be calculated inside that household size.
- **On the training side the comparison would rest on one household.** There is exactly one not-drawn three-name household. The standard errors of this project cannot measure how much a result depends on which single household that is (section 4).
- **The student's words.** "Its effect seems uncertain to me, so I want to remove that uncertainty from the training data." (entry 138) "If there is no way to have such households in both the "drawn" or test group and in the control group, leave those households out of both." (entry 142)

## 3. How many households and persons this concerns

| Three-name households | Drawn in the lottery | Not drawn |
|---|---|---|
| Whole lottery list, training side | 38 households | 5 households |
| Whole lottery list, test side | 10 households | 1 household |
| Interview file, training side | 12 households (33 persons) | 1 household (3 persons) |
| Interview file, test side | 4 households (12 persons) | none |
| Training copy, with a value and a weight: the rows that are left out | 6 households (13 persons) | 1 household (2 persons) |

The six Oregon outcomes come from the interview file. For outcome 11 the last line is 12 and 2 persons.

The counts for the test side come from two record files that the split pipeline wrote when it built the split. One lists each household with its stratum and its side. The other lists each row of the interview file with its household, its stratum and its side. Neither holds an outcome. **The test copy was not read.** Whether the 12 persons on the test side have values is therefore not known.

For comparison, the households that stay in. On the training side the interview file holds 5,898 drawn and 6,523 not-drawn one-name households, and 1,171 drawn and 878 not-drawn two-name households. On the test side it holds 1,538 and 1,656, and 324 and 227.

## 4. What difference it makes on the training copy

Difference = drawn group minus not-drawn group. "With them" is the result as it was until the decision.

| # | Outcome | With them | Without them (the result now) | Change, in standard errors |
|---|---|---|---|---|
| 7 | Oregon systolic blood pressure, mm Hg | +0.085 | +0.092 | +0.018 |
| 8 | Oregon high blood pressure, points | −0.476 | −0.522 | −0.040 |
| 9 | Oregon out-of-pocket spending, dollars a year | −68.399 | −68.787 | −0.009 |
| 10 | Oregon any out-of-pocket spending, points | −3.801 | −3.728 | +0.065 |
| 11 | Oregon got all needed care, points | +3.391 | +3.417 | +0.025 |
| 12 | Oregon cholesterol checked, points | +4.028 | +4.088 | +0.058 |

- **Standard errors by a formula.** By a formula without random numbers, the six standard errors change by +0.02% to +0.06% when the households are left out.
- **Standard errors of the reference results.** They come from 2,000 redraws. They moved by −2.6% to +2.2%, because the redraws use other random numbers once a household size is gone (entry 139).
- **A chance error that no standard error shows.** With the households in, put each not-drawn two-name household of the training copy in the place of the one not-drawn three-name household. The result then moves with a spread of 0.039 to 0.054 standard errors. This rests on an assumption of the AI: that not-drawn two-name households can stand in for three-name ones.

## 5. Rows that are unused because a value is missing

This is not a decision about particular people. It is the general rule of the calculation: a row is used if it has the outcome value and every other value the calculation needs (`Methods and replication guide.md`, section 2.4). No missing value is filled in.

| # | Outcome | Training copy | Rows in the copy | With the outcome value and its weight | Also with the earlier value | Left out by the decision | Used |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | `biometrics.csv` | 3,867 | 1,608 | not needed | 0 | 1,608 |
| 2 | Illinois high blood pressure, points | `biometrics.csv` | 3,867 | 1,608 | not needed | 0 | 1,608 |
| 3 | Illinois monthly spending, dollars | `claims.csv` | 3,867 | 2,579 | 2,519 | 0 | 2,519 |
| 4 | Illinois any spending, points | `claims.csv` | 3,867 | 2,579 | 2,519 | 0 | 2,519 |
| 5 | Illinois any primary-care visit, points | `claims.csv` | 3,867 | 2,579 | 2,519 | 0 | 2,519 |
| 6 | Illinois current smoker, points | `online_surveys.csv` | 3,867 | 2,847 | 2,847 | 0 | 2,847 |
| 7 | Oregon systolic blood pressure, mm Hg | `oregonhie_inperson_vars.csv` | 16,466 | 9,702 | not needed | 15 | 9,687 |
| 8 | Oregon high blood pressure, points | `oregonhie_inperson_vars.csv` | 16,466 | 9,702 | not needed | 15 | 9,687 |
| 9 | Oregon out-of-pocket spending, dollars a year | `oregonhie_inperson_vars.csv` | 16,466 | 9,698 | not needed | 15 | 9,683 |
| 10 | Oregon any out-of-pocket spending, points | `oregonhie_inperson_vars.csv` | 16,466 | 9,705 | not needed | 15 | 9,690 |
| 11 | Oregon got all needed care, points | `oregonhie_inperson_vars.csv` | 16,466 | 9,723 | not needed | 14 | 9,709 |
| 12 | Oregon cholesterol checked, points | `oregonhie_inperson_vars.csv` | 16,466 | 9,065 | not needed | 15 | 9,050 |

- **Why so many rows have no value.** The Illinois blood pressure values exist only for people who came to the 2017 screening, the Illinois spending values only for employees in one health plan, and the smoking answer only for people who answered the 2017 survey. The Oregon outcomes exist only for people who completed the interview; 5,569 rows of the Oregon training copy have a weight of zero and no outcome value.
- **Who has a value differs somewhat between the study groups.** The guide gives the shares and what was checked (section 5, B1 to B4).
- **The earlier value** is needed for outcomes 3 to 6, which are adjusted for the value before the programme. 60 rows of the claims file have a later value and no earlier one.

## 6. How a reviewer can see that the rule was applied, without reading code

- `Analysis/22 Replication check/reference_results.csv` names the version of outcomes 7 to 12 as "weighted, within household size, households with 1 or 2 names on the list", and gives the persons and households used. `reference_results output.txt` in the same folder ends with the households and persons left out for each outcome.
- `Analysis/28 Program for the test rule/apply_test_rule output.txt` shows what the program prints: for each Oregon outcome one line that begins with "left out by decision", with the household size and the number of households. When the program is run on the test copies, it prints the same lines for the test side.
- `Analysis/29 Three-name households/Three-name households.md` holds the counts and the comparison of section 4. Its saved output holds the numbers of sections 3, 4 and 5 of this note, with two exceptions: the change of the reference standard errors is from entry 139, and the count of weights of zero is from the guide (section 2.4).
- `Methods and replication guide.md` describes the rule in sections 2.4, 3.3, 4.1, 4.2 and 5 (C5 and C8).

The rule itself is one line in one file: `EXCLUDED_HOUSEHOLD_SIZES = (3,)` in `Analysis/22 Replication check/adopted_jobs.py`. Every result calculated since the decision takes its comparisons from that file.

## 7. Places in this project that still include these households

- **The analysis folders `Analysis/01` to `Analysis/21`** were written on 2026-11-19, before the decision. Where one of them shows a number from the Oregon data, the three-name households are in it. This concerns the folders 01, 02, 03, 05, 08, 09, 11, 12, 13, 15, 16, 19, 20 and 21. They are kept as the record of their steps. Where they show the Oregon comparison in the version used now (survey weights, inside household sizes), their differences deviate from the present ones by the amounts of section 4.
- **Entries of the decision record before entry 139** quote such numbers.
- **`Analysis/19 Adopted versions`** carries a note that says so, in its script and in its table file.

## 8. One more rule, which is not expected to act

If one of the two remaining household sizes had no household of one study group in a copy, the program would leave that size out too and say so in its output (a fallback written by the AI, entry 135). With the counts of section 3 this is not expected to happen.

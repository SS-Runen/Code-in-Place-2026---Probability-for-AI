# Households with three names on the lottery list

Made by `three_name_households.py`, for the student's questions of entry 140 of the decision record. It sets no rule and changes no result. The test copy was not read: the test side is counted from the split's record files, which hold no outcome.

**How many there are.** "Interview file" counts persons who are in the file; whether a person on the test side has a value and a weight for an outcome is not known.

| Names on the list | Lottery result | Whole list: households, training side | test side | Interview file, training side: persons, households | Interview file, test side: persons, households |
|---|---|---|---|---|---|
| 1 | drawn | 15,863 | 3,966 | 5,898, 5,898 | 1,538, 1,538 |
| 1 | not drawn | 30,159 | 7,540 | 6,523, 6,523 | 1,656, 1,656 |
| 2 | drawn | 4,028 | 1,007 | 2,293, 1,171 | 631, 324 |
| 2 | not drawn | 3,014 | 754 | 1,716, 878 | 442, 227 |
| 3 | drawn | 38 | 10 | 33, 12 | 12, 4 |
| 3 | not drawn | 5 | 1 | 3, 1 | 0, 0 |

**What including them does on the training copy.** The shift is the difference with them minus the difference without them. "Formula" is a standard error without random numbers. The last two columns replace the one not-drawn three-name household by every not-drawn two-name household in turn; this is a chance error that no standard error of the project sees.

| # | Outcome | Without them | With them | Shift in standard errors | Formula standard error: change when they are left out | Spread of the difference over the substituted households, in standard errors | Smallest to largest, in standard errors |
|---|---|---|---|---|---|---|---|
| 7 | Oregon systolic blood pressure, mm Hg | +0.092 | +0.085 | -0.018 | +0.05% | 0.052 | -0.267 to +0.117 |
| 8 | Oregon high blood pressure, points | -0.522 | -0.476 | +0.040 | +0.04% | 0.052 | -0.159 to +0.041 |
| 9 | Oregon out-of-pocket spending, dollars a year | -68.787 | -68.399 | +0.009 | +0.06% | 0.039 | -0.360 to +0.013 |
| 10 | Oregon any out-of-pocket spending, points | -3.728 | -3.801 | -0.065 | +0.02% | 0.054 | -0.060 to +0.169 |
| 11 | Oregon got all needed care, points | +3.417 | +3.391 | -0.025 | +0.05% | 0.050 | -0.024 to +0.146 |
| 12 | Oregon cholesterol checked, points | +4.088 | +4.028 | -0.058 | +0.04% | 0.054 | -0.121 to +0.086 |

**Rows of the training copies, per outcome.** A row is used if it has the outcome value and every other value the calculation needs, and is not left out by the student's decision.

| # | Outcome | Training copy | Rows in the copy | With the outcome value and its weight | Also with the earlier value | Left out by decision | Used |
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

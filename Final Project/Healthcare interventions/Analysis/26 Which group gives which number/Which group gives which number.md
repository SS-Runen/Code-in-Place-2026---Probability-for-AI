# Which group gives which number

Made by `which_group.py` from the training copies, for the student's questions of entry 130 of the decision record. It sets no rule and changes no result. No test copy was read.

**The numbers behind each difference.** Difference = lever group minus control group. "Level" (rows 7 to 12) is a group's weighted average per household size, combined by the household sizes' shares of the summed weights of both groups.

| # | Outcome | From the lever group | From the control group | From both groups together | Difference |
|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | average 123.74 | average 124.66 | nothing | -0.92 |
| 2 | Illinois high blood pressure, points | average 50.04 | average 50.31 | nothing | -0.27 |
| 3 | Illinois monthly spending, dollars | later average 586.11, earlier average 475.23 | later average 585.30, earlier average 505.68 | slope 0.669 | +21.20 |
| 4 | Illinois any spending, points | later average 90.27, earlier average 88.70 | later average 90.90, earlier average 89.15 | slope 0.353 | -0.46 |
| 5 | Illinois any primary-care visit, points | later average 36.69, earlier average 31.16 | later average 37.03, earlier average 34.54 | slope 0.330 | +0.77 |
| 6 | Illinois current smoker, points | later average 5.29, earlier average 5.50 | later average 7.29, earlier average 6.75 | slope 0.841 | -0.95 |
| 7 | Oregon systolic blood pressure, mm Hg | level 119.10 | level 119.01 | shares of the household sizes 1 and 2: 75.28%, 24.72% | +0.09 |
| 8 | Oregon high blood pressure, points | level 37.29 | level 37.81 | shares of the household sizes 1 and 2: 75.28%, 24.72% | -0.52 |
| 9 | Oregon out-of-pocket spending, dollars a year | level 564.49 | level 633.28 | shares of the household sizes 1 and 2: 75.27%, 24.73% | -68.79 |
| 10 | Oregon any out-of-pocket spending, points | level 55.37 | level 59.10 | shares of the household sizes 1 and 2: 75.26%, 24.74% | -3.73 |
| 11 | Oregon got all needed care, points | level 64.50 | level 61.09 | shares of the household sizes 1 and 2: 75.30%, 24.70% | +3.42 |
| 12 | Oregon cholesterol checked, points | level 30.72 | level 26.63 | shares of the household sizes 1 and 2: 74.97%, 25.03% | +4.09 |

**The standard error, split by group** (20,000 redraws per column; the reference standard error rests on 2,000). A group's part is the spread of the difference when only that group is redrawn, from its own units. "From the control group's units" fills the lever group's place with units drawn from the control group, which is what the way "control group only" does.

| # | Outcome | Reference standard error | Lever group's part | Control group's part | Root of the two squares | Share of the squared standard error from the lever group | Lever group's part from the control group's units | Standard error by the way "control group only" (folder 25) |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 0.793 | 0.403 | 0.691 | 0.800 | 25.4% | 0.442 (109.7% of its own part) | 0.815 |
| 2 | Illinois high blood pressure, points | 2.703 | 1.499 | 2.276 | 2.725 | 30.2% | 1.473 (98.3% of its own part) | 2.724 |
| 3 | Illinois monthly spending, dollars | 47.629 | 31.369 | 34.256 | 46.449 | 45.6% | 24.189 (77.1% of its own part) | 42.564 |
| 4 | Illinois any spending, points | 1.127 | 0.659 | 0.927 | 1.137 | 33.5% | 0.630 (95.6% of its own part) | 1.124 |
| 5 | Illinois any primary-care visit, points | 1.891 | 1.116 | 1.625 | 1.971 | 32.0% | 1.114 (99.8% of its own part) | 1.973 |
| 6 | Illinois current smoker, points | 0.535 | 0.308 | 0.428 | 0.527 | 34.1% | 0.302 (98.1% of its own part) | 0.535 |
| 7 | Oregon systolic blood pressure, mm Hg | 0.374 | 0.247 | 0.284 | 0.376 | 43.2% | 0.271 (109.5% of its own part) | 0.393 |
| 8 | Oregon high blood pressure, points | 1.141 | 0.728 | 0.815 | 1.093 | 44.4% | 0.779 (107.1% of its own part) | 1.117 |
| 9 | Oregon out-of-pocket spending, dollars a year | 43.390 | 29.466 | 32.164 | 43.621 | 45.6% | 31.193 (105.9% of its own part) | 44.925 |
| 10 | Oregon any out-of-pocket spending, points | 1.114 | 0.755 | 0.809 | 1.106 | 46.5% | 0.777 (103.0% of its own part) | 1.130 |
| 11 | Oregon got all needed care, points | 1.069 | 0.724 | 0.803 | 1.081 | 44.9% | 0.775 (107.0% of its own part) | 1.110 |
| 12 | Oregon cholesterol checked, points | 1.025 | 0.721 | 0.751 | 1.042 | 48.0% | 0.732 (101.4% of its own part) | 1.051 |

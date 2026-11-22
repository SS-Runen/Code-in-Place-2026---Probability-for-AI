# Bars for a per-person model: the same prediction for everyone, and one prediction per study group

Made by `per_person_bars.py` on 2026-11-21 on the training copies, on the persons each adopted comparison uses and with its weights. No test copy was read. These bars are for the two methods the student plans (W6 notes, cells 25 and 26); neither method exists yet, and the definitions below are the AI's gap-fills. Nothing here is a result of the project.

RMSE: square root of the weighted average squared distance between a person's value and the prediction. "5 folds": each fifth of the units is predicted from the other four fifths. The last three columns set the bar "own group" against the bar "everyone": below zero in an RMSE column, or above zero in the score column, means that the group averages predict better.

| # | Outcome | Unit | Persons | RMSE, everyone (5 folds) | RMSE, own group (5 folds) | RMSE, own group minus everyone, percent (5 folds) | The same, fitted and scored on the same persons | Score per person, own group minus everyone (5 folds) |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | mm Hg | 1,608 | 14.0361 | 14.0338 | -0.0169 | -0.0446 | +0.000164 |
| 2 | Illinois high blood pressure, points | percentage points | 1,608 | 50.0323 | 50.0492 | +0.0338 | -0.0003 | -0.000147 |
| 3 | Illinois monthly spending, dollars | dollars a month | 2,519 | 1404.4501 | 1404.6462 | +0.0140 | -0.0000 | -0.019046 |
| 4 | Illinois any spending, points | percentage points | 2,519 | 29.3698 | 29.3840 | +0.0485 | -0.0049 | -0.001021 |
| 5 | Illinois any primary-care visit, points | percentage points | 2,519 | 48.2383 | 48.2830 | +0.0927 | -0.0005 | -0.000458 |
| 6 | Illinois current smoker, points | percentage points | 2,847 | 23.6354 | 23.6348 | -0.0025 | -0.0783 | +0.000614 |
| 7 | Oregon systolic blood pressure, mm Hg | mm Hg | 9,687 | 16.4252 | 16.4272 | +0.0122 | -0.0000 | -0.000032 |
| 8 | Oregon high blood pressure, points | percentage points | 9,687 | 48.4479 | 48.4646 | +0.0344 | -0.0058 | -0.000171 |
| 9 | Oregon out-of-pocket spending, dollars a year | dollars a year | 9,683 | 2080.8205 | 2080.5584 | -0.0126 | -0.0164 | +0.000806 |
| 10 | Oregon any out-of-pocket spending, points | percentage points | 9,690 | 49.4598 | 49.4359 | -0.0484 | -0.0771 | +0.000217 |
| 11 | Oregon got all needed care, points | percentage points | 9,709 | 48.3635 | 48.3319 | -0.0654 | -0.0810 | +0.000312 |
| 12 | Oregon cholesterol checked, points | percentage points | 9,050 | 45.2307 | 45.2017 | -0.0641 | -0.0823 | +0.000419 |

Oregon, inside each number of names on the lottery list, as the adopted comparison is made (5 folds). The bar "list size" ignores the offer; the bar "own group and list size" adds it:

| # | Outcome | RMSE, list size | RMSE, own group and list size | Difference, percent | Score per person, difference |
|---|---|---|---|---|---|
| 7 | Oregon systolic blood pressure, mm Hg | 16.4214 | 16.4247 | +0.0203 | -0.000173 |
| 8 | Oregon high blood pressure, points | 48.3245 | 48.3565 | +0.0662 | -0.000348 |
| 9 | Oregon out-of-pocket spending, dollars a year | 2080.3943 | 2079.8351 | -0.0269 | +0.008742 |
| 10 | Oregon any out-of-pocket spending, points | 49.4654 | 49.4388 | -0.0538 | +0.000249 |
| 11 | Oregon got all needed care, points | 48.2636 | 48.2508 | -0.0266 | +0.000078 |
| 12 | Oregon cholesterol checked, points | 45.1603 | 45.1262 | -0.0754 | +0.000553 |

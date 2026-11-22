# Baselines 1 and 2, calculated on the training copies

Made by `baselines_on_training_copies.py` on the training copies of the Illinois and Oregon studies, with functions imported from the analysis pipeline. No test copy was read. Nothing here is a result of the project. Six of the seven guess sheets are not the student's guesses; the sheet `baseline 1 no effect` holds the numbers that were written into the student's form on 2026-11-22, at the student's instruction (decision record, entries 161 and 162).

## 1. Baseline 1, no effect: how far from zero is each training difference?

"Chance" is the chance, if there is no effect, of a difference at least this far from zero. It is given three ways: from the normal curve around zero, and counted among 20,000 redraws in which both groups are drawn from the control group only, or from both groups pooled.

| # | Outcome | Training difference d | Standard error s | d in standard errors | Chance, normal curve | Counted, control group only | Counted, both groups pooled |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | -0.915 | 0.793 | -1.15 | 24.845% | 5,238 of 20,000 (26.190%) | 4,694 of 20,000 (23.470%) |
| 2 | Illinois high blood pressure, points | -0.270 | 2.703 | -0.10 | 92.037% | 18,362 of 20,000 (91.810%) | 18,372 of 20,000 (91.860%) |
| 3 | Illinois monthly spending, dollars | +21.197 | 47.629 | +0.45 | 65.628% | 12,295 of 20,000 (61.475%) | 13,402 of 20,000 (67.010%) |
| 4 | Illinois any spending, points | -0.465 | 1.127 | -0.41 | 68.009% | 13,709 of 20,000 (68.545%) | 13,868 of 20,000 (69.340%) |
| 5 | Illinois any primary-care visit, points | +0.773 | 1.891 | +0.41 | 68.256% | 13,874 of 20,000 (69.370%) | 13,909 of 20,000 (69.545%) |
| 6 | Illinois current smoker, points | -0.950 | 0.535 | -1.78 | 7.587% | 1,562 of 20,000 (7.810%) | 1,283 of 20,000 (6.415%) |
| 7 | Oregon systolic blood pressure, mm Hg | +0.092 | 0.374 | +0.25 | 80.610% | 16,262 of 20,000 (81.310%) | 16,145 of 20,000 (80.725%) |
| 8 | Oregon high blood pressure, points | -0.522 | 1.141 | -0.46 | 64.704% | 12,822 of 20,000 (64.110%) | 12,667 of 20,000 (63.335%) |
| 9 | Oregon out-of-pocket spending, dollars a year | -68.787 | 43.390 | -1.59 | 11.289% | 2,502 of 20,000 (12.510%) | 2,366 of 20,000 (11.830%) |
| 10 | Oregon any out-of-pocket spending, points | -3.728 | 1.114 | -3.35 | 0.082% | 25 of 20,000 (0.125%) | 14 of 20,000 (0.070%) |
| 11 | Oregon got all needed care, points | +3.417 | 1.069 | +3.20 | 0.139% | 31 of 20,000 (0.155%) | 38 of 20,000 (0.190%) |
| 12 | Oregon cholesterol checked, points | +4.088 | 1.025 | +3.99 | 0.007% | 1 of 20,000 (0.005%) | 1 of 20,000 (0.005%) |

## 2. Both baselines as curves for the test difference

The difference line is the student's line at 5% for the test difference (entry 134): if there is no effect, a test difference lies further from zero than this in 5% of cases.

| # | Outcome | Baseline 1: centre, spread | Difference line | Baseline 2: centre, spread | Gap line |
|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 0, 1.586 | 3.109 | -0.915, 1.773 | 0.3410 |
| 2 | Illinois high blood pressure, points | 0, 5.407 | 10.597 | -0.270, 6.045 | 0.1228 |
| 3 | Illinois monthly spending, dollars | 0, 95.258 | 186.703 | +21.197, 106.502 | 0.1883 |
| 4 | Illinois any spending, points | 0, 2.254 | 4.418 | -0.465, 2.520 | 0.1805 |
| 5 | Illinois any primary-care visit, points | 0, 3.781 | 7.411 | +0.773, 4.227 | 0.1797 |
| 6 | Illinois current smoker, points | 0, 1.070 | 2.098 | -0.950, 1.197 | 0.4394 |
| 7 | Oregon systolic blood pressure, mm Hg | 0, 0.749 | 1.467 | +0.092, 0.837 | 0.1438 |
| 8 | Oregon high blood pressure, points | 0, 2.282 | 4.472 | -0.522, 2.551 | 0.1913 |
| 9 | Oregon out-of-pocket spending, dollars a year | 0, 86.780 | 170.085 | -68.787, 97.023 | 0.4129 |
| 10 | Oregon any out-of-pocket spending, points | 0, 2.229 | 4.368 | -3.728, 2.492 | 0.5389 |
| 11 | Oregon got all needed care, points | 0, 2.138 | 4.191 | +3.417, 2.391 | 0.5387 |
| 12 | Oregon cholesterol checked, points | 0, 2.051 | 4.019 | +4.088, 2.293 | 0.5179 |

## 3. Guess sheets

Files in `guess sheets/`, each in the form of the second round of guesses (row, outcome, unit, centre, spread) and each accepted by the pipeline's reader of that form. They show what each baseline or weight would write into the form. This script does not write into the student's form in the pipeline. Since 2026-11-22 that form holds the numbers of `baseline 1 no effect.csv`: the student decided that their baseline is their second-round guess.

- `baseline 1 no effect.csv`
- `baseline 2 training difference carried over.csv`
- `weighted guess, start value 0, weight 0.25.csv`
- `weighted guess, start value 0, weight 0.5.csv`
- `weighted guess, start value 0, weight 0.75.csv`
- `weighted guess, start value 0, weight by the rule for one outcome.csv`
- `weighted guess, start value 0, weight by the rule for the whole study.csv`

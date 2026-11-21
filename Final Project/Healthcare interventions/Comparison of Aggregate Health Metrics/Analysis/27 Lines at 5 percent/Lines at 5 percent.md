# Lines at 5 percent

Made by `thresholds.py` from the training results, at the student's order of entry 134 of the decision record. The lines are set by that order; the numbers are saved in `thresholds.csv`. By the student's decision of entry 136 a result counts as clear only when both lines are crossed (last table). No test copy was read.

"By chance" means: if the story "no effect" of the accepted rule is true. d = training difference, s = its standard error. The test difference is the difference that will be found in the locked test copy.

**The two lines for each outcome.** A test difference further from zero than the difference line would occur by chance in fewer than 5% of cases. A gap at or above the gap line would occur by chance in fewer than 5% of cases. The gap depends on the test difference alone, so the gap line is also given as two edges for the test difference.

| # | Outcome | Unit | d | s | Difference line for the test copy (1.96 x 2 x s) | Gap line | Gap line reached where the test difference is | Line for the training copy's own difference (1.96 x s) | Training difference beyond it |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | mm Hg | -0.92 | 0.793 | ±3.11 | +0.341 | at or below -2.61, or at or above +9.93 | ±1.55 | no |
| 2 | Illinois high blood pressure, points | points | -0.27 | 2.703 | ±10.60 | +0.123 | at or below -9.72, or at or above +11.89 | ±5.30 | no |
| 3 | Illinois monthly spending, dollars | dollars a month | +21.20 | 47.629 | ±186.70 | +0.188 | at or below -326.55, or at or above +156.97 | ±93.35 | no |
| 4 | Illinois any spending, points | points | -0.46 | 1.127 | ±4.42 | +0.180 | at or below -3.72, or at or above +7.44 | ±2.21 | no |
| 5 | Illinois any primary-care visit, points | points | +0.77 | 1.891 | ±7.41 | +0.180 | at or below -12.42, or at or above +6.24 | ±3.71 | no |
| 6 | Illinois current smoker, points | points | -0.95 | 0.535 | ±2.10 | +0.439 | at or below -1.76, or at or above +9.36 | ±1.05 | no |
| 7 | Oregon systolic blood pressure, mm Hg | mm Hg | +0.09 | 0.374 | ±1.47 | +0.144 | at or below -2.00, or at or above +1.26 | ±0.73 | no |
| 8 | Oregon high blood pressure, points | points | -0.52 | 1.141 | ±4.47 | +0.191 | at or below -3.76, or at or above +7.94 | ±2.24 | no |
| 9 | Oregon out-of-pocket spending, dollars a year | dollars a year | -68.79 | 43.390 | ±170.09 | +0.413 | at or below -142.74, or at or above +693.04 | ±85.04 | no |
| 10 | Oregon any out-of-pocket spending, points | points | -3.73 | 1.114 | ±4.37 | +0.539 | at or below -3.67, or at or above +33.49 | ±2.18 | yes |
| 11 | Oregon got all needed care, points | points | +3.42 | 1.069 | ±4.19 | +0.539 | at or below -30.86, or at or above +3.52 | ±2.10 | yes |
| 12 | Oregon cholesterol checked, points | points | +4.09 | 1.025 | ±4.02 | +0.518 | at or below -36.07, or at or above +3.37 | ±2.01 | yes |

**How often the lines are crossed**, in percent, from exact formulas. "Check" is the share among 20,000 redraws of a quarter of the units, moved to centre zero.

| # | Outcome | No effect: difference line (check) | No effect: gap line (check) | No effect: at least one of the two | True difference = training difference: difference line, gap line | Story "effect": difference line, gap line |
|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 5.0 (5.2) | 5.0 (5.5) | 7.5 | 8.9, 14.3 | 12.0, 17.0 |
| 2 | Illinois high blood pressure, points | 5.0 (5.1) | 5.0 (4.9) | 6.1 | 5.0, 5.2 | 8.0, 8.1 |
| 3 | Illinois monthly spending, dollars | 5.0 (4.5) | 5.0 (4.8) | 7.5 | 5.6, 7.7 | 8.6, 10.2 |
| 4 | Illinois any spending, points | 5.0 (5.3) | 5.0 (5.3) | 7.5 | 5.5, 7.5 | 8.5, 9.9 |
| 5 | Illinois any primary-care visit, points | 5.0 (6.1) | 5.0 (5.8) | 7.4 | 5.5, 7.4 | 8.5, 9.9 |
| 6 | Illinois current smoker, points | 5.0 (4.7) | 5.0 (5.2) | 7.5 | 14.4, 22.4 | 17.4, 24.9 |
| 7 | Oregon systolic blood pressure, mm Hg | 5.0 (5.3) | 5.0 (5.2) | 7.1 | 5.2, 6.2 | 8.1, 8.8 |
| 8 | Oregon high blood pressure, points | 5.0 (4.2) | 5.0 (4.5) | 7.5 | 5.6, 7.8 | 8.6, 10.3 |
| 9 | Oregon out-of-pocket spending, dollars a year | 5.0 (5.2) | 5.0 (5.2) | 7.5 | 12.5, 19.7 | 15.5, 22.3 |
| 10 | Oregon any out-of-pocket spending, points | 5.0 (4.6) | 5.0 (4.7) | 7.5 | 38.7, 51.1 | 39.9, 51.0 |
| 11 | Oregon got all needed care, points | 5.0 (5.2) | 5.0 (5.2) | 7.5 | 35.9, 48.1 | 37.4, 48.3 |
| 12 | Oregon cholesterol checked, points | 5.0 (5.3) | 5.0 (5.3) | 7.5 | 51.3, 63.6 | 51.2, 62.2 |

**A clear result: both lines crossed** (the student's rule of entry 136). The two lines together leave two edges for the test difference. "Other side" is the side opposite to the training difference.

| # | Outcome | A result is clear if the test difference is | Chance of a clear result if no effect: side of the training difference | other side | Chance of a clear result if the true difference equals the training difference | if the story "effect" is true |
|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | at or below -3.11, or at or above +9.93 | 2.50% | 0.00% | 8.3% | 10.8% |
| 2 | Illinois high blood pressure, points | at or below -10.60, or at or above +11.89 | 2.50% | 1.40% | 4.0% | 6.6% |
| 3 | Illinois monthly spending, dollars | at or below -326.55, or at or above +186.70 | 2.50% | 0.03% | 4.1% | 6.1% |
| 4 | Illinois any spending, points | at or below -4.42, or at or above +7.44 | 2.50% | 0.05% | 4.0% | 5.9% |
| 5 | Illinois any primary-care visit, points | at or below -12.42, or at or above +7.41 | 2.50% | 0.05% | 4.0% | 5.9% |
| 6 | Illinois current smoker, points | at or below -2.10, or at or above +9.36 | 2.50% | 0.00% | 14.2% | 16.9% |
| 7 | Oregon systolic blood pressure, mm Hg | at or below -2.00, or at or above +1.47 | 2.50% | 0.38% | 3.6% | 5.6% |
| 8 | Oregon high blood pressure, points | at or below -4.47, or at or above +7.94 | 2.50% | 0.03% | 4.2% | 6.1% |
| 9 | Oregon out-of-pocket spending, dollars a year | at or below -170.09, or at or above +693.04 | 2.50% | 0.00% | 12.2% | 14.8% |
| 10 | Oregon any out-of-pocket spending, points | at or below -4.37, or at or above +33.49 | 2.50% | 0.00% | 38.7% | 39.9% |
| 11 | Oregon got all needed care, points | at or below -30.86, or at or above +4.19 | 2.50% | 0.00% | 35.9% | 37.3% |
| 12 | Oregon cholesterol checked, points | at or below -36.07, or at or above +4.02 | 2.50% | 0.00% | 51.3% | 51.2% |

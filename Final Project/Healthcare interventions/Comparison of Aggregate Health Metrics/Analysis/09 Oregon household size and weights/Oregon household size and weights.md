# Oregon: household size and survey weights

Made by `oregon_size_and_weights.py` on the training copies. Difference = drawn minus not drawn. No test copy was read.

| # | Outcome | Plain | Within household size | Weighted | Weighted, within size | Band | Category in each version |
|---|---|---|---|---|---|---|---|
| 7 | Systolic blood pressure, mm Hg | +0.03 | +0.15 | +0.02 | +0.09 | 5 | same, same, same, same |
| 8 | High blood pressure, percent | -1.44 | -0.71 | -1.05 | -0.48 | 5 | same, same, same, same |
| 9 | Out-of-pocket spending, dollars a year | -106.04 | -95.70 | -75.90 | -68.40 | 61.32 | lower, lower, lower, lower |
| 10 | Any out-of-pocket spending, percent | -4.30 | -4.15 | -3.92 | -3.80 | 5 | same, same, same, same |
| 11 | Got all needed care, percent | +3.96 | +3.29 | +3.92 | +3.39 | 5 | same, same, same, same |
| 12 | Cholesterol checked, percent | +3.86 | +4.36 | +3.61 | +4.03 | 5 | same, same, same, same |

## Inside each household size

| # | Household size on the list | Rows drawn | Rows not drawn | Difference | Weighted difference |
|---|---|---|---|---|---|
| 7 | 1 | 3,594 | 3,758 | +0.04 | +0.07 |
| 7 | 2 | 1,428 | 907 | +0.55 | +0.17 |
| 7 | 3 | 13 | 2 | -3.62 | -4.54 |
| 8 | 1 | 3,594 | 3,758 | -1.02 | -0.96 |
| 8 | 2 | 1,428 | 907 | +0.08 | +0.82 |
| 8 | 3 | 13 | 2 | +30.77 | +30.81 |
| 9 | 1 | 3,597 | 3,751 | -135.05 | -120.01 |
| 9 | 2 | 1,426 | 909 | +26.09 | +87.09 |
| 9 | 3 | 13 | 2 | +225.38 | +194.82 |
| 10 | 1 | 3,598 | 3,755 | -5.10 | -4.90 |
| 10 | 2 | 1,427 | 910 | -0.86 | -0.16 |
| 10 | 3 | 13 | 2 | -53.85 | -53.15 |
| 11 | 1 | 3,604 | 3,765 | +3.96 | +4.30 |
| 11 | 2 | 1,430 | 910 | +1.30 | +0.72 |
| 11 | 3 | 12 | 2 | -16.67 | -15.79 |
| 12 | 1 | 3,338 | 3,509 | +4.36 | +3.50 |
| 12 | 2 | 1,341 | 862 | +4.64 | +5.86 |
| 12 | 3 | 13 | 2 | -34.62 | -33.53 |

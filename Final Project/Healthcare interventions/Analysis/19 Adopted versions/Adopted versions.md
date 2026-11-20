# The twelve differences in the adopted versions

Made by `adopted_versions.py` on the training copies. Difference = lever group minus control group. No test copy was read.

**State of 2026-11-19.** Rows 7 to 12 include the households with three names on the lottery list. Since the student's decision of entry 138 (2026-11-20) the reference results leave them out; the current numbers are in `22 Replication check/reference_results.csv`.

| # | Outcome | Version | Difference | Standard error | In standard errors | 95% of redraws | Band | Falls in |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | plain | -0.92 | 0.79 | -1.15 | -2.51 to +0.64 | 5 | same |
| 2 | Illinois high blood pressure, points | plain | -0.27 | 2.70 | -0.10 | -5.50 to +5.04 | 5 | same |
| 3 | Illinois monthly spending, dollars | adjusted for the value before, weighted by months of coverage | +21.20 | 47.63 | +0.45 | -67.55 to +115.64 | 58.3 | same |
| 4 | Illinois any spending, points | adjusted for the value before | -0.46 | 1.13 | -0.41 | -2.61 to +1.85 | 5 | same |
| 5 | Illinois any primary-care visit, points | adjusted for the value before | +0.77 | 1.89 | +0.41 | -2.99 to +4.31 | 5 | same |
| 6 | Illinois current smoker, points | adjusted for the value before | -0.95 | 0.54 | -1.78 | -2.02 to +0.05 | 5 | same |
| 7 | Oregon systolic blood pressure, mm Hg | weighted, within household size | +0.09 | 0.38 | +0.22 | -0.65 to +0.82 | 5 | same |
| 8 | Oregon high blood pressure, points | weighted, within household size | -0.48 | 1.12 | -0.42 | -2.78 to +1.73 | 5 | same |
| 9 | Oregon out-of-pocket spending, dollars a year | weighted, within household size | -68.40 | 43.72 | -1.56 | -154.16 to +16.73 | 61.32 | lower |
| 10 | Oregon any out-of-pocket spending, points | weighted, within household size | -3.80 | 1.09 | -3.48 | -5.87 to -1.59 | 5 | same |
| 11 | Oregon got all needed care, points | weighted, within household size | +3.39 | 1.07 | +3.16 | +1.30 to +5.55 | 5 | same |
| 12 | Oregon cholesterol checked, points | weighted, within household size | +4.03 | 1.05 | +3.83 | +1.98 to +6.12 | 5 | same |

## What the draft test rule would predict for the locked test set

A draft by the AI, not accepted by the student. "Effect": normal curve around the training difference, spread √5 standard errors. "No effect": around 0, spread 2 standard errors.

| # | Outcome | Predicted 95% range of the test difference | Story "effect": lower / same / higher | Story "no effect": lower / same / higher |
|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | -4.39 to +2.56 | 1.1% / 98.9% / 0.0% | 0.1% / 99.8% / 0.1% |
| 2 | Illinois high blood pressure, points | -12.12 to +11.58 | 21.7% / 59.1% / 19.2% | 17.8% / 64.5% / 17.8% |
| 3 | Illinois monthly spending, dollars | -187.55 to +229.94 | 22.8% / 40.9% / 36.4% | 27.0% / 45.9% / 27.0% |
| 4 | Illinois any spending, points | -5.40 to +4.47 | 3.6% / 94.9% / 1.5% | 1.3% / 97.3% / 1.3% |
| 5 | Illinois any primary-care visit, points | -7.51 to +9.06 | 8.6% / 75.5% / 15.9% | 9.3% / 81.4% / 9.3% |
| 6 | Illinois current smoker, points | -3.30 to +1.40 | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% |
| 7 | Oregon systolic blood pressure, mm Hg | -1.57 to +1.74 | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% |
| 8 | Oregon high blood pressure, points | -5.40 to +4.45 | 3.6% / 94.9% / 1.5% | 1.3% / 97.4% / 1.3% |
| 9 | Oregon out-of-pocket spending, dollars a year | -260.00 to +123.21 | 52.9% / 37.9% / 9.2% | 24.2% / 51.7% / 24.2% |
| 10 | Oregon any out-of-pocket spending, points | -8.58 to +0.98 | 31.1% / 68.8% / 0.0% | 1.1% / 97.8% / 1.1% |
| 11 | Oregon got all needed care, points | -1.32 to +8.10 | 0.0% / 74.8% / 25.2% | 1.0% / 98.0% / 1.0% |
| 12 | Oregon cholesterol checked, points | -0.58 to +8.64 | 0.0% / 66.0% / 34.0% | 0.9% / 98.2% / 0.9% |

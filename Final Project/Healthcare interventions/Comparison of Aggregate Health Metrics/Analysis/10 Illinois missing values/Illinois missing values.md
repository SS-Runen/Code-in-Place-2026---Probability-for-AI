# Illinois: missing values

Made by `illinois_missing_values.py` on the training copies. Difference = eligible minus control. No test copy was read.

## 1. Share of each group with a value

| # | Outcome | Eligible: rows with a value of all rows | Control: rows with a value of all rows | Difference, points |
|---|---|---|---|---|
| 1 | Systolic blood pressure, mm Hg | 1,131 of 2,646 (42.7%) | 477 of 1,221 (39.1%) | +3.7 |
| 2 | High blood pressure, percent | 1,131 of 2,646 (42.7%) | 477 of 1,221 (39.1%) | +3.7 |
| 3 | Monthly spending, dollars | 1,763 of 2,638 (66.8%) | 816 of 1,229 (66.4%) | +0.4 |
| 4 | Any spending, percent | 1,763 of 2,638 (66.8%) | 816 of 1,229 (66.4%) | +0.4 |
| 5 | Any primary-care visit, percent | 1,763 of 2,638 (66.8%) | 816 of 1,229 (66.4%) | +0.4 |
| 6 | Current smoker, percent | 1,928 of 2,656 (72.6%) | 919 of 1,211 (75.9%) | -3.3 |

## 2. Starting characteristics among rows with a value (percent)

| File and outcome | Characteristic | Eligible | Control | Difference, points |
|---|---|---|---|---|
| `biometrics.csv`, `systolic_2017` | `male` | 38.7 | 40.9 | -2.2 |
| `biometrics.csv`, `systolic_2017` | `age50` | 31.3 | 31.0 | +0.3 |
| `biometrics.csv`, `systolic_2017` | `age37_49` | 37.5 | 38.6 | -1.1 |
| `biometrics.csv`, `systolic_2017` | `white` | 83.5 | 83.4 | +0.0 |
| `claims.csv`, `spend_0816_0717` | `male` | 43.4 | 44.4 | -1.0 |
| `claims.csv`, `spend_0816_0717` | `age50` | 31.8 | 33.2 | -1.4 |
| `claims.csv`, `spend_0816_0717` | `age37_49` | 36.1 | 34.9 | +1.1 |
| `claims.csv`, `spend_0816_0717` | `white` | 84.5 | 84.3 | +0.2 |
| `online_surveys.csv`, `cursmk_0717` | `male` | 39.3 | 41.7 | -2.4 |
| `online_surveys.csv`, `cursmk_0717` | `age50` | 31.0 | 32.1 | -1.1 |
| `online_surveys.csv`, `cursmk_0717` | `age37_49` | 33.7 | 34.9 | -1.2 |
| `online_surveys.csv`, `cursmk_0717` | `white` | 84.2 | 84.4 | -0.2 |

## 3. The same measure before the programme

| # | Outcome | Rows with a before value: eligible, control | Before, among rows with a follow-up value: difference (rows) | Change from before to after, among rows with both: difference (rows) |
|---|---|---|---|---|
| 1 | Systolic blood pressure, mm Hg | 1,530, 0 | cannot be calculated: one group has no row with both values | cannot be calculated: one group has no row with both values |
| 2 | High blood pressure, percent | 1,530, 0 | cannot be calculated: one group has no row with both values | cannot be calculated: one group has no row with both values |
| 3 | Monthly spending, dollars | 1,749, 818 | -41.01 (1,717 and 802) | -9.93 (1,717 and 802) |
| 4 | Any spending, percent | 1,749, 818 | -0.45 (1,717 and 802) | -0.17 (1,717 and 802) |
| 5 | Any primary-care visit, percent | 1,747, 817 | -3.38 (1,717 and 802) | +3.04 (1,717 and 802) |
| 6 | Current smoker, percent | 2,655, 1,211 | -1.25 (1,928 and 919) | -0.75 (1,928 and 919) |

## 4. Monthly spending weighted by the share of months with coverage

Eligible $582.73, control $583.72, difference -1.00 dollars a month (1,763 and 816 rows). Unweighted difference: -51.62.

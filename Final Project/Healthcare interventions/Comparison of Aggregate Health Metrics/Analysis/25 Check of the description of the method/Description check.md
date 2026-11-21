# The description of the method beside the scripts, in numbers

Made by `description_check.py` from the training copies, for the student's question of entry 128 of the decision record. It sets no rule. No test copy was read.

**Three ways of redrawing.** "Each group from itself" is what the scripts do; its spread is the standard error of the reference results. "Control group only" is what the student's description says. "Both groups pooled" draws both groups from all units together. The last two build "no effect" in.

| # | Outcome | Spread, each group from itself (2,000 redraws) | Spread, control group only (20,000 redraws) | Spread, both groups pooled (20,000 redraws) |
|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 0.793 | 0.815 (102.8%) | 0.772 (97.3%) |
| 2 | Illinois high blood pressure, points | 2.703 | 2.724 (100.8%) | 2.714 (100.4%) |
| 3 | Illinois monthly spending, dollars | 47.629 | 42.564 (89.4%) | 50.699 (106.4%) |
| 4 | Illinois any spending, points | 1.127 | 1.124 (99.7%) | 1.171 (103.9%) |
| 5 | Illinois any primary-care visit, points | 1.891 | 1.973 (104.4%) | 1.958 (103.6%) |
| 6 | Illinois current smoker, points | 0.535 | 0.535 (99.9%) | 0.514 (96.1%) |
| 7 | Oregon systolic blood pressure, mm Hg | 0.374 | 0.393 (105.0%) | 0.377 (100.8%) |
| 8 | Oregon high blood pressure, points | 1.141 | 1.117 (97.9%) | 1.092 (95.7%) |
| 9 | Oregon out-of-pocket spending, dollars a year | 43.390 | 44.925 (103.5%) | 44.435 (102.4%) |
| 10 | Oregon any out-of-pocket spending, points | 1.114 | 1.130 (101.4%) | 1.103 (99.0%) |
| 11 | Oregon got all needed care, points | 1.069 | 1.110 (103.9%) | 1.090 (101.9%) |
| 12 | Oregon cholesterol checked, points | 1.025 | 1.051 (102.5%) | 1.050 (102.5%) |

**The chance, if there is no effect, of a difference at least as far from zero as the training difference**, and what a line at 5% could tell on a locked test set (the test set's standard error taken as twice the training one).

| # | Outcome | Training difference in standard errors | Chance from the normal curve | Counted among redraws from the control group only | Counted among redraws from both groups pooled | Test set: chance of crossing the 5% line if the true difference equals the training difference | Test set: the same if the story "effect" of the draft is true |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | -1.15 | 24.84% | 5,238 of 20,000 (26.19%) | 4,694 of 20,000 (23.47%) | 8.9% | 12.0% |
| 2 | Illinois high blood pressure, points | -0.10 | 92.04% | 18,362 of 20,000 (91.81%) | 18,372 of 20,000 (91.86%) | 5.0% | 8.0% |
| 3 | Illinois monthly spending, dollars | +0.45 | 65.63% | 12,295 of 20,000 (61.48%) | 13,402 of 20,000 (67.01%) | 5.6% | 8.6% |
| 4 | Illinois any spending, points | -0.41 | 68.01% | 13,709 of 20,000 (68.55%) | 13,868 of 20,000 (69.34%) | 5.5% | 8.5% |
| 5 | Illinois any primary-care visit, points | +0.41 | 68.26% | 13,874 of 20,000 (69.37%) | 13,909 of 20,000 (69.55%) | 5.5% | 8.5% |
| 6 | Illinois current smoker, points | -1.78 | 7.59% | 1,562 of 20,000 (7.81%) | 1,283 of 20,000 (6.42%) | 14.4% | 17.4% |
| 7 | Oregon systolic blood pressure, mm Hg | +0.25 | 80.61% | 16,262 of 20,000 (81.31%) | 16,145 of 20,000 (80.73%) | 5.2% | 8.1% |
| 8 | Oregon high blood pressure, points | -0.46 | 64.70% | 12,822 of 20,000 (64.11%) | 12,667 of 20,000 (63.33%) | 5.6% | 8.6% |
| 9 | Oregon out-of-pocket spending, dollars a year | -1.59 | 11.29% | 2,502 of 20,000 (12.51%) | 2,366 of 20,000 (11.83%) | 12.5% | 15.5% |
| 10 | Oregon any out-of-pocket spending, points | -3.35 | 0.08% | 25 of 20,000 (0.12%) | 14 of 20,000 (0.07%) | 38.7% | 39.9% |
| 11 | Oregon got all needed care, points | +3.20 | 0.14% | 31 of 20,000 (0.15%) | 38 of 20,000 (0.19%) | 35.9% | 37.4% |
| 12 | Oregon cholesterol checked, points | +3.99 | 0.01% | 1 of 20,000 (0.01%) | 1 of 20,000 (0.01%) | 51.3% | 51.2% |

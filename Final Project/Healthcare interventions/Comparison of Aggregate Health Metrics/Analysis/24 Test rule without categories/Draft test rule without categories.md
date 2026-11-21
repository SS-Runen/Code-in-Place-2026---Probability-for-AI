# Test rule without categories (accepted by the student on 2026-11-20)

Made by `test_rule_without_categories.py` from the training copies. The AI wrote the rule as a draft; the student accepted it on 2026-11-20 (decision record, entry 130). The file keeps the name "Draft test rule without categories.md", under which the student accepted it. Rows 1 to 6 of the table are unchanged since then. Rows 7 to 12 were calculated again on 2026-11-20 without households that have three names on the lottery list (student, entry 138): their training differences and standard errors changed a little, the formulas did not. No test copy was read.

**What the accepted rule holds, after the student's decisions of entry 128 of the decision record:** the twelve gaps are not combined into a total, and the first guesses are compared with the results in words. No line for a clear result was set at that time; the student set lines at 5% in entry 134 (`27 Lines at 5 percent/`). The sums and joint gaps in this script's saved output (parts 3 and 5) were calculated for the AI's offer of entry 127 and are not part of the rule. The standard error behind each spread comes from redraws of both study groups, each from itself; the student decided to keep these redraws (entry 130).

Story "no effect": the test difference follows a normal curve around 0. Story "effect": around the training difference. The gap is the score of "effect" minus the score of "no effect" (log10 of the heights of the two curves at the test difference); +1 means 10 times as likely under "effect".

| # | Outcome | Training difference | Story "no effect": spread | Story "effect": centre, spread | Expected gap if "no effect" is true | Expected gap if "effect" is true | Gap points to the true story: "no effect" true / "effect" true | Smallest sensible spread of a guess |
|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | -0.92 | 1.59 | -0.92, 1.77 | -0.063 | +0.078 | 68.4% / 53.5% | 1.59 |
| 2 | Illinois high blood pressure, points | -0.27 | 5.41 | -0.27, 6.05 | -0.005 | +0.006 | 71.0% / 34.6% | 5.41 |
| 3 | Illinois monthly spending, dollars | +21.20 | 95.26 | +21.20, 106.50 | -0.014 | +0.017 | 70.3% / 39.2% | 95.26 |
| 4 | Illinois any spending, points | -0.46 | 2.25 | -0.46, 2.52 | -0.012 | +0.015 | 70.5% / 38.5% | 2.25 |
| 5 | Illinois any primary-care visit, points | +0.77 | 3.78 | +0.77, 4.23 | -0.012 | +0.015 | 70.5% / 38.4% | 3.78 |
| 6 | Illinois current smoker, points | -0.95 | 1.07 | -0.95, 1.20 | -0.142 | +0.177 | 71.1% / 61.6% | 1.07 |
| 7 | Oregon systolic blood pressure, mm Hg | +0.09 | 0.75 | +0.09, 0.84 | -0.008 | +0.009 | 71.2% / 35.6% | 0.75 |
| 8 | Oregon high blood pressure, points | -0.52 | 2.28 | -0.52, 2.55 | -0.014 | +0.017 | 70.2% / 39.5% | 2.28 |
| 9 | Oregon out-of-pocket spending, dollars a year | -68.79 | 86.78 | -68.79, 97.02 | -0.114 | +0.142 | 70.1% / 59.3% | 86.78 |
| 10 | Oregon any out-of-pocket spending, points | -3.73 | 2.23 | -3.73, 2.49 | -0.491 | +0.613 | 80.6% / 76.5% | 2.23 |
| 11 | Oregon got all needed care, points | +3.42 | 2.14 | +3.42, 2.39 | -0.449 | +0.560 | 79.7% / 75.3% | 2.14 |
| 12 | Oregon cholesterol checked, points | +4.09 | 2.05 | +4.09, 2.29 | -0.695 | +0.869 | 84.2% / 81.2% | 2.05 |

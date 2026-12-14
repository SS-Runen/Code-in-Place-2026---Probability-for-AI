# Brief 4 for `blind-checker`: seven derivations from their statements alone

Written by the main conversation (Claude Fable 5.2) on 2026-12-14. This is a blind second derivation: you get the statements and the form of the answers wanted, and nothing else. Derive every answer yourself and compute it by program.

## Limits

- Read no file of this repository except the rule files you already have, and nothing under `/tmp/claude-1000/s/201488495666/scratchpad/` except a folder `blind_check_brief_4/` that you create there for your own trial code. Run no git command. No internet.
- Python: `~/Downloads/python_venv/.venv-3.14/bin/python -I -B`, under `ulimit -v 4000000` and `timeout`. numpy 2.5.4 and scipy 1.18.1 are installed. Use exact arithmetic (`fractions.Fraction`, integers) where a problem can be done exactly.
- Where you use a simulation as a cross-check, label it SIMULATED, name the seed and the number of draws, and give the Monte Carlo standard error. The answers themselves are to be derived, not simulated, unless you say that a derivation was not possible and why.
- If a statement is ambiguous, do not guess silently: answer for each reading you find reasonable, and say which reading each answer belongs to.

## The problems

**Problem 1 (detectable gain).** A quantity is measured on n independent companies; its values are normally distributed with unknown mean μ and standard deviation σ. The standardized gain is μ / σ. A one-sided test of "μ ≤ 0" at level 0.05 is run. Find the smallest standardized gain at which the test rejects with probability 0.80, for n = 5, 30, 60, 240, in two versions: (a) σ is known (a z-test on the mean of the n values); (b) σ is estimated from the same n values (the one-sample t-test). Give each of the 8 answers with 4 decimals.

**Problem 2 (false discoveries under dependence).** The step-up procedure of Benjamini and Hochberg (1995) is run at level q = 0.10 on m p-values. Nothing is assumed about the dependence between the p-values.
(a) State the upper bound of the false discovery rate that is guaranteed in this situation for every joint distribution of the p-values and every number of true null hypotheses, as a formula in q and m, with the source of the result (authors, year, number of the theorem if you know it). Give its value in percent with 2 decimals for m = 9, 16, 144.
(b) A placebo p-value is (b + 1) / (N + 1), where N is the number of placebo copies and b the number of copies whose statistic is at least as large as the real one. Find the smallest N at which a p-value can be small enough to be rejected when it is the only p-value at or below its threshold (that is, at the threshold of rank 1), for m = 9, 16, 144: (i) for the Benjamini-Hochberg procedure at q = 0.10; (ii) for the procedure of Benjamini and Yekutieli (2001) that keeps the false discovery rate at q = 0.10 under any dependence. Whole numbers, computed exactly.

**Problem 3 (the cheaper model).** Two candidate models, "dear" and "cheap", are scored on the same companies. D is the estimated difference: score of cheap minus score of dear. D is normally distributed with standard deviation s (known) and mean −δ·s, with δ ≥ 0: in truth the cheap model is worse by δ standard errors. The winner is chosen by this rule: the model with the higher estimated score is "best"; the other model is "inside the band" if |D| ≤ 0.67448975 · s; the winner is the cheapest model among "best" and those inside the band. Find the probability that the cheap model is named winner, for δ = 0, 0.5, 1, 2, 3. 4 decimals each.

**Problem 4 (density on impossible values).** A model gives a probability density to a quantity that cannot be negative, and that density puts the share u of its probability on negative values. A second model uses the same density cut off at zero and rescaled so that it integrates to 1. The score of a model on an observation is log10 of the density it gives to the observed value. The observed value is not negative. By how much is the second model's score higher than the first model's, for u = 0.01, 0.05, 0.10? 4 decimals each.

**Problem 5 (back-to-back holding periods).** A window holds M consecutive calendar months. A holding period with horizon h buys in a month t and sells in month t + h; both months must lie inside the window. (a) How many months t of the window can be buy months? (b) Holding periods are back-to-back when each one buys in the month in which the one before it sold. What is the largest number of back-to-back holding periods that fit into the window? Answer (a) and (b) for M = 95, 47, 228, 180 and h = 1, 12, 36, 60: 32 whole numbers.

**Problem 6 (precision of an estimated floor).** N independent values are drawn from the standard normal distribution. The floor F is their 0.95 quantile as `numpy.quantile(values, 0.95)` computes it by default: with the values sorted ascending and counted from 0, the position is 0.95 · (N − 1), and F is the linear interpolation between the two sorted values next to that position. The true share above the floor is S = P(Z > F) for a new, independent standard normal Z; S is random because F is. For N = 200, 1000 and 2200 find the mean of S and its 2.5th and 97.5th percentiles. Give each of the 9 answers in percent with 2 decimals, and say how you bounded the numerical error.

**Problem 7 (four small computations).** Whole numbers or the stated decimals.
(a) The number of calendar months, both end months included, of each of these six windows: 1946-01 to 2026-11; 2000-01 to 2026-11; 2019-01 to 2026-11; 2023-01 to 2026-11; 2000-01 to 2018-12; 2004-01 to 2018-12.
(b) A holding period buys in 2010-11 and sells in 2015-12. Its horizon h is the whole number with: sell month = buy month + h months. Find h.
(c) 0.9 to the power 10 and 0.9 to the power 12, 4 decimals each.
(d) 150 divided by 730, and 150 divided by 750, each in percent with 2 decimals.

## The form of your answer

Your report, in the order of rule 10 of the rules for helpers. Put the answers first, as one tab-separated table inside a code block with the header `problem	quantity	value` and one row per answer. `problem` is `1` … `7`; `quantity` names the answer in a fixed form: for problem 1 `a_n5`, `a_n30`, `a_n60`, `a_n240`, `b_n5` …; for problem 2 `a_m9_percent`, `a_m16_percent`, `a_m144_percent`, `b_i_m9`, `b_i_m16`, `b_i_m144`, `b_ii_m9`, `b_ii_m16`, `b_ii_m144`; for problem 3 `delta_0`, `delta_0.5`, `delta_1`, `delta_2`, `delta_3`; for problem 4 `u_0.01`, `u_0.05`, `u_0.10`; for problem 5 `a_M95_h1` … and `b_M95_h1` … (all 32); for problem 6 `N200_mean_percent`, `N200_p2.5_percent`, `N200_p97.5_percent` and the same for `N1000` and `N2200`; for problem 7 `a_1946-01_2026-11` and so on for the six windows, `b_h`, `c_0.9^10`, `c_0.9^12`, `d_150_of_730_percent`, `d_150_of_750_percent`. `value` is a plain number. If you answer for two readings of a statement, add a suffix to `quantity` and explain it below the table.

Then, for every problem: the derivation in a few lines (the formula you used and why it is the right one), the code you ran, and the cross-check you made (a second method, or a simulation labelled SIMULATED). Then what you could not derive or check.

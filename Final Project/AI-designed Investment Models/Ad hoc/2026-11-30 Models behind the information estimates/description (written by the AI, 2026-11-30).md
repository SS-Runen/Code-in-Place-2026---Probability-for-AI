# The models behind the information estimates: what was computed, with equations, data sources and assumptions

Written by the AI (Claude Fable 5.2) on 2026-11-30, at the student's order of 10:28 (decision record, entry 423). Nobody but the AI has checked it.

It describes calculations that the AI made on 2026-11-27 and 2026-11-30 to judge what the data collection keeps or loses when it is narrowed or ordered. It holds no new analysis and decides nothing. The models, the outcomes, the features and the function F are the AI's choices; what the student ordered, permitted or decided is in section 9. None of the numbers is a finding of the project: they were made to steer the collection.

Every number here was printed by a program of the project. `Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py` computes or reads each one again (section 11).

Equations are written as plain text in boxes, with the same letters as the programs' own comments, so that each term can be found in the code. `Σ` is a sum, `·` a product, `√` a square root, `x[e,t]` the value of x for economy e and year t.

## 0. Answers in short

### 0.1 Your recollection against the files

Right in its main point, not right in three of its details.

| Your words | What the files show |
|---|---|
| “Recall that you used small "models" to calculate information gain from keeping certain strata.” | **Right in the main.** Two small models were written as equations, and each gives a number for what a group of companies adds. Model 1 (27 Nov): how precisely a slope between an economy measure and a profit outcome can be estimated from a set of home economies, the "tiers" (section 3). Model 2 (27 Nov, in use now): which share of the differences between companies lies between the levels of five company features; it orders the price queue (section 4). |
| “you used currently available company data” | **Right.** Profit by fiscal year from the tagged facts on disk, the company list, the key of stock symbols and World Bank series. Wherever an outcome is used, only the training side of the master split is used. |
| “stratified it” | **Partly.** For these estimates the data were grouped: by home economy and year, by tier, and by the levels of five features. No stratified sample was made for them. Stratified draws exist elsewhere in the project: the master split (strata: industry division; one company in five to the test side), which you decided on 2026-11-25 and whose training side the estimates use; and four samples of 36 reports each, drawn on 2026-11-26 from 9 strata of length and layout to test the methods that read values from report texts (section 7). |
| “randomly sampled from the strata” | **Not for these estimates.** Nothing was drawn from the groups. Both models are formulas applied to every training-side company that has the data. Three draws were proposed or designed and never made (section 7). What is random or keyed in the work is listed in section 7 too. |
| “and fit a simple model to predict prices” | **No.** No model predicted the price of a stock. The fitted models are straight lines and group means for profit outcomes: the percent of companies whose profit rose in a year, and a company's share of years with a profit above zero. The report of 27 Nov says: "No price outcome could be used: prices are on disk for 7 symbols." Prices touch this work at two edges only: a first look at the return of the whole U.S. market by quarter (section 2, row E1), and an outcome O3 of the queue (the share of years in which a company's adjusted price rose), which no weight on disk used up to the queue build of 10:02 today (section 4.6). |
| “Based on differences in accuracy scores per strata, you measured how much each strata contributes to accuracy.” | **No accuracy was measured for any group.** What was computed for groups is (a) the share of the information on a slope that a set of tiers keeps, by formula (section 3.6), and (b) the share of an outcome's variance that lies between the levels of a feature (section 4.2). Neither is the accuracy of a prediction. Predictions were scored in one side exploration only, on ways to treat a missing measure (section 5.1); its groups were ways of filling a value, not strata. |

**Where the parts of your recollection may come from.** This is the AI's guess from the files; only you know what you had in mind. Four separate pieces of work hold the parts.

1. **The AI's recap in chat at 08:30 today** (asked for in entry 406). Its section on strata and draws named the levels of the five features "strata", called the variance share of a feature its "information gain", and named one option that was not started: a learning curve, "the first k companies of the order against k random ones, scored by log10 likelihood". Drawing at random, fitting and comparing scores are the parts of that option. The recap is in the session transcript and in no file of the project.
2. **The tests of the text-search methods on 2026-11-26** (entries 261, 269, 280, 281, 293, 301). There, samples were drawn from strata by a keyed hash, and methods were scored for accuracy: how often a method read the same value from a report as a whole-document read by a helper agent. The strata were groups of report length and layout. Those tests judged how values are read from report texts; they say nothing about what a group of companies adds to a prediction.
3. **Three draws within strata that were proposed or designed and never made** (section 7).
4. **The exploration of missing measures on 2026-11-27** (section 5.1), where a fitted line made predictions that were scored.

### 0.2 The two models in a few lines

**Model 1, information on a slope (the tiers).** Unit: one home economy in one year. Outcome p: the percent of the economy's training-side companies whose profit was higher than the year before. Measure x: GDP growth of that economy and year. The model is a line with a level for each economy, `p = a[e] + b · x + noise`, and the noise has two parts: one that all companies of an economy and year share (variance T2) and the sampling noise of a percent (variance V1 / n). The "information" of a set of economies is the Fisher information on the slope b; its inverse square root is the standard error that b would have. A set that keeps 83 percent of the information gives a standard error 1 / √0.83 = 1.10 times as wide.

**Model 2, variance shares and the function F (the price queue).** Unit: one company. Outcomes: its share of fiscal years with a profit above zero, and its share of year pairs in which profit rose. For each of five features the model splits the variance of the outcome into a part between the feature's levels and a part within them. The mean share between levels is the feature's weight w. F adds up, over all levels of all features, how far the companies taken so far have narrowed down the level's effect. The queue takes next the company that raises F most per symbol to fetch.

**Scores.** Fisher information and the standard error of a slope (model 1); the expected gain in log10 likelihood from knowing a measure (model 1, "score view"); shares of variance, F and percent of F (model 2). Section 6 sets them side by side.

### 0.3 What you decided, in one paragraph

You permitted the analysis and the use of models with equations (entry 379), ordered tiers D and E out of coverage (entry 385), kept tier C (entry 387), limited coverage to the processed companies with a profit figure (entry 394), ordered the mechanisms that became the price queue (entry 396), had the price loop go on in December (entry 409) and widened the tier rule (entry 413). You did not rule on any model, outcome, feature or weight. Section 9 has your words.

## 1. How this description was made

- Read today: the programs (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` and `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/missing_data_and_pick.py`; `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`; `General tools/price_collection.py`), the two reports of 2026-11-27, section 5 of `Data collection pipeline.md`, and the entries of the decision record named in section 9.
- Run again today, with nothing replaced: the number check of the report of 27 Nov (130 checks, none failed); the command `information` of the tier program (it prints, then refuses to replace its tables); the command `weights` of the price tool (it prints, then refuses to replace its table). The three printed outputs are in this folder.
- Copied into this folder: the queue's two small tables as they stood at the build of 10:02, because the running price loop writes them anew.
- A helper agent (Sonnet 5.5, effort "max") read the decision record and the reports for what was done and decided. Taken from its report, each after the AI had read the place itself: the stratified samples of reports of 2026-11-26; the words of your order of entry 368 and of your request of entry 406 that name strata; the count of 66 and 18 slopes in row E1; and two places where earlier statements of the AI do not fit each other (section 8, points 6 and 7).
- Read from the session transcript: the AI's recap in chat of 08:30 today, which no file of the project held. A copy is now in this folder: `Ad hoc/2026-11-30 Models behind the information estimates/the AI's recap in chat of 2026-11-30 08.30 (copy from the session transcript).md`.

## 2. What was done, in order

All on 2026-11-27 unless a date is given. "Prices" means share prices of single companies.

| | Where | The question | Outcome that was modelled | Prices used | Anything random |
|---|---|---|---|---|---|
| E1 | Report of the scope folder, section 2.3 (decision record, entry 372) | Do outcomes move with the economy measures at all? 84 plain least-squares slopes | (1) Percent of an economy's companies whose profit rose, or that had a profit, by year: 66 slopes; (2) the excess return of the whole U.S. market by quarter (Kenneth French's file), 64 quarters: 18 slopes | No company's price. A market-wide return in (2) | No |
| E2 | Report of the folder on the Philippines, missing economy data, progress and cost, section 5 (entry 382) | What is lost when tiers of home economies are left out? | Percent of an economy's companies whose profit rose, by year | No | No |
| E3 | Same report, section 13 (entry 388) | How can a model be told that a measure is missing? | The same percent | No | Yes: 20,000 simulated cells from a seeded generator; x hidden in a keyed 30 percent of real cells |
| E4 | Same report, section 14 (entry 388) | Can companies be picked so that cost falls and little information is lost? | The same percent (by formula) | No | No; "nothing was drawn" |
| E5 | `General tools/price_collection.py`; `Data collection pipeline.md`, section 5 (entry 397; repaired in entries 404 and 410) | In which order should prices be fetched under the providers' limits? | A company's share of years with a profit above zero (O1); its share of year pairs in which profit rose (O2); from 200 training companies with prices on, its share of years in which the adjusted price rose (O3) | O3 only; in no table on disk up to 10:02 on 2026-11-30 | Ties and the comparison order by a keyed hash; nothing drawn |

E2 and E5 are the two models. E1 was a first look with plain least-squares slopes. E3 and E4 are short calculations built on the line of E2 (section 5).

## 3. Model 1: information on a slope between an economy measure and a profit outcome

Program: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` (commands `information` and `leverage`). Report: section 5.3 of `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`.

### 3.1 The quantities

| Symbol | Definition, as computed |
|---|---|
| company | a registrant of the SEC with a company number, on the training side of the master split, with profit by fiscal year in the profit table and a home economy |
| e | home economy of a company. Rule of the AI: if the company reports its profit in another currency than the U.S. dollar, the economy of that currency (for the euro: the country of the business address if it is a member of the euro area, else "euro area, member not known"); otherwise, and for a currency that the rule's list does not hold, the country of the business address; none if that address is a place of registration such as the Cayman Islands, or not known |
| t | a calendar year from 2011 to 2025: the year in which a fiscal year ends |
| pair | one company in one year t for which the profit table holds its profit of the fiscal year that ends in t and of the fiscal year that ended in t − 1, both in the same currency |
| n[e,t] | number of pairs of economy e in year t |
| r[e,t] | number of those pairs in which the profit of t is above the profit of t − 1 |
| p[e,t] | 100 · r[e,t] / n[e,t]: the percent of pairs with a higher profit |
| cell | one economy in one year with at least one pair |
| x[e,t] | the economy measure of e in t. In every number of this section: GDP growth in percent a year, World Bank indicator NY.GDP.MKTP.KD.ZG. The table of the program also holds household consumption growth, consumer price inflation and the change of the unemployment rate |
| P | 100 · (Σ r) / (Σ n) over all cells: the pooled percent |
| V1 | P · (100 − P): the variance of a single pair's outcome on the percent scale (a pair counts 100 or 0) |
| T2 | variance of what moves all companies of one cell together and is not explained by x ("tau squared") |
| tier | the tier of the home economy in the table of 2026-11-27 13:21 (A to E by the economy series on disk and read; rule in `Collection coverage.md`) |

### 3.2 The model

```
p[e,t] = a[e] + b · x[e,t] + u[e,t] + s[e,t]

a[e]     the economy's own level (one free number for each economy)
b        the slope: points of p for each unit of x, the same for all economies
u[e,t]   what the companies of a cell share and x does not explain:   mean 0, variance T2
s[e,t]   sampling noise of a percent made of n pairs:                 mean 0, variance V1 / n[e,t]
u and s are independent of each other and from cell to cell

variance of p[e,t] around its line:   T2 + V1 / n[e,t]
weight of a cell:                     w[e,t] = 1 / ( T2 + V1 / n[e,t] )
```

In words: a large cell is not a precise cell without limit. Its sampling noise V1 / n shrinks with n, but the shared part T2 stays. So the weight of a cell cannot pass 1 / T2 however many companies it holds.

### 3.3 The information, the standard error and the share a set keeps

```
xbar[e] = ( Σ over t of w[e,t] · x[e,t] ) / ( Σ over t of w[e,t] )            weighted mean of x in economy e

I(S)    = Σ over the economies e of the set S, Σ over t of   w[e,t] · ( x[e,t] − xbar[e] )²

se(b)   = 1 / √I(S)                    the standard error the slope would have from the set S
kept(S) = 100 · I(S) / I(all)          percent of the information of the full set
```

I is the Fisher information on b in this model with T2 and V1 taken as known; it equals 1 over the variance of the weighted least-squares estimate of b. Three things follow from the formula.

- I does not use p. It depends on which cells exist, on their sizes n and on how far x moves within each economy. It says how well the data could pin down a slope, not whether there is one.
- With a level for each economy, I is a sum over economies. The information of a tier is the sum of the terms of its economies, so in this form each tier's part can be read off exactly.
- An economy with one cell, or whose x never moves, adds nothing, however many companies it has.

A second form also gives each year its own level g[t], so that what all economies share in a year (2020, for one) is not credited to x:

```
p[e,t] = a[e] + g[t] + b · x[e,t] + u[e,t] + s[e,t]

I2(S) = 1 / ( the entry for b of the inverse of X' W X )
X: one row for each cell; columns: x, one 0/1 column for each economy, one 0/1 column for each year but the first.   W: the weights w[e,t] on the diagonal.
```

In this form one economy alone has no information (its x cannot be told from its years), and the parts of the tiers no longer add up exactly.

### 3.4 The derivative: what one more company adds

```
information of one cell:      i(n) = d² / ( T2 + V1 / n ) = d² · n / ( T2 · n + V1 ),      d = x[e,t] − xbar[e]
its derivative:               di/dn = d² · V1 / ( T2 · n + V1 )²
weight against the largest:   w(n) / (1 / T2) = n / ( n + V1 / T2 ),   one half at n = V1 / T2
```

The gain from one more pair falls with the square of the cell's size. The formula holds xbar[e] fixed while n changes. It is a derivative of the kind that your permission of entry 379 names (“the derivative of a chosen analysis or scoring method w.r.t. a feature given a snippet of data”): here, of the information with respect to the number of pairs in a cell. It gives the effect of adding or removing companies without running any pipeline. Section 3.7 has a second one, of the score with respect to the variance of a measure.

### 3.5 How T2 was estimated, and the estimates

```
cells with n of 20 or more, of economies that have two or more such cells:   m cells in G economies
bhat = Σ (x − mean of x in the economy) · (p − mean of p in the economy) / Σ (x − mean of x in the economy)²        plain least squares
RSS  = Σ ( (p − mean of p in the economy) − bhat · (x − mean of x in the economy) )²
T2   = max( 0,  RSS / (m − G − 1)  −  mean of V1 / n over the cells with n of 20 or more )
```

The residual variance of the line estimates T2 plus the mean sampling variance; the second is taken off.

| Quantity | Value | From |
|---|---|---|
| companies with profit by fiscal year and a home economy; of them on the training side | 15,304; 12,244 | company table of 27 Nov |
| cells with at least one pair; pairs | 725; 81,453 | training side |
| P; V1 | 51.31 percent; 2,498.3 | all 725 cells |
| cells with GDP growth; economies | 696; 64 | World Bank series |
| pairs in those cells; of them United States | 81,194; 68,770 (84.7 percent) | |
| cells with 20 or more pairs | 133 in 14 economies; 132 of them, in 13 economies, enter the residuals | Australia has one such cell |
| residual variance; mean of V1 / n | 61.351; 52.925 | |
| T2; its root | 8.43; 2.90 points | |
| n at which a cell has half of its largest weight, V1 / T2 | 296 pairs | |
| slope with economy levels, all cells of 20 or more pairs | 0.179 (plain standard error 0.200) | |
| United States alone, 15 yearly cells | slope 1.573 (0.490); T2 8.20; mean pairs a year 4,585 | |
| I of the full set; standard error of b | 46.10; 0.147 | economy levels free |
| I2 of the full set; standard error of b | 23.02; 0.208 | economy and year levels free |
| United States alone: I; standard error of b | 4.05; 0.497 | the plain regression gave 0.490 |

One imprecision of the estimator, found today: the program takes the mean of V1 / n over all 133 cells, while the residuals come from 132. With the mean over the same 132 cells T2 would be 8.85 instead of 8.43. The program's table already holds every result for half and for twice T2, so the difference lies inside what was shown.

**What one more pair adds** (T2 = 8.43; d² set to 2.605, the variance of U.S. GDP growth over the 15 years):

| Pairs in the cell | Weight, percent of the largest possible | Gain in information from one more pair |
|---|---|---|
| 5 | 1.66 | 0.0010083 |
| 20 | 6.32 | 0.0009150 |
| 100 | 25.22 | 0.0005830 |
| 1,000 | 77.13 | 0.0000545 |
| 4,500 | 93.82 | 0.0000040 |

### 3.6 The comparison of sets ("ablation")

Nothing was removed and nothing was drawn. For each set of tiers the formula of section 3.3 was applied to the cells of that set. Left number: economy levels free (I). Right number: economy and year levels free (I2). Percent of the full set, tiers as they stood on 2026-11-27.

| Set | Cells; economies | Every cell | GDP growth held within its 5th and 95th percentile (−3.47 and 8.26) | Cells with 5 or more pairs | Cells with 20 or more pairs |
|---|---|---|---|---|---|
| Tiers A to E | 696; 64 | 100; 100 | 100; 100 | 100; 100 | 100; 100 |
| Tiers A to D | 658; 59 | 99.6; 99.0 | 99.4; 98.3 | 99.7; 99.2 | 100; 100 |
| Tiers A to C | 516; 38 | 82.9; 71.3 | 95.5; 92.0 | 99.7; 99.2 | 100; 100 |
| Tiers A and B | 474; 35 | 75.6; 59.6 | 84.5; 71.3 | 90.8; 82.5 | 90.7; 83.2 |
| Tier A | 259; 19 | 54.1; 43.1 | 55.3; 39.4 | 65.6; 60.2 | 69.0; 63.9 |
| United States only | 15; 1 | 8.8; 0 | 15.9; 0 | 10.8; 0 | 14.2; 0 |

The three columns to the right exist because the first cannot be taken alone: the 15 cells that give most hold 52.98 percent of all information, and two of them are Macao in 2020 (GDP growth −54.40 percent, 2 pairs) and in 2023 (+75.31 percent, 1 pair). A line through such values is an assumption that the data cannot test.

This table is the nearest thing in the work to a measure of what each group contributes. It differs from your recollection in what is measured: the precision with which a slope could be estimated, by formula, and not the accuracy of predictions made with and without a group.

### 3.7 The score view: expected gain in log10 likelihood

By your rule on words, a score is a log10 likelihood (“"Score" means log10 likelihood, and higher is better.”). Under the model, the gain in that score from knowing x can be written down.

```
σ² = T2 + V1 / n                                         noise variance of one cell

x known:        p is Normal with mean a + b · x          and variance σ²
x not known:    p is Normal with mean a + b · mean(x)    and variance σ² + b² · var(x)

G = expected log10 density with x  −  expected log10 density without x  =  ½ · log10( 1 + b² · var(x) / σ² )

dG / d var(x) = b² / ( 2 · ln 10 · ( σ² + b² · var(x) ) )
```

G is the mutual information between the measure and the outcome under the model, in units of log10. Of all the quantities in this document it is the only one that is an "information gain" in the sense of a fall in entropy.

Values used, all of the United States on the training side: b = 1.573; var(x) = 2.605 (GDP growth over the 15 years); T2 = 8.20 (the U.S. cells' own estimate); n = 4,585 (mean pairs a year); so V1 / n = 0.545, σ² = 8.746 and b² · var(x) = 6.449. Result: G = 0.1199 for one yearly cell, which is a likelihood 1.318 times as high on average, or 0.398 bits. Derivative: 0.03538 per squared point of variance of the measure.

### 3.8 Where each term comes from

| Term | File and column | Program that reads it |
|---|---|---|
| company, training side | `Data splits/master/units.csv`, columns unit and side | `scope_of_collection.py`, function company_rows |
| profit of a fiscal year, its currency | `Processed data/Company profit/profit by company and year.tsv`, columns company_number, fiscal_year_end, profit, unit | function profit_cells (pairs, r, n) |
| business address | `Processed data/Company list/companies.tsv`, column country_of_business_address; else the cover page's country in `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/company features.tsv` | function company_rows |
| reporting currency | the most frequent unit of the company's rows in the profit table | function company_rows |
| home economy e | computed from the two rows above by function home_economy; stored in `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/companies - home economy and completeness.tsv`, column home_economy | functions read_companies and companies_with_tier |
| tier | `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economies - companies, series on disk, sources read, tier.tsv`, column tier | function companies_with_tier |
| x, GDP growth | `Data downloads/World Bank/data NY.GDP.MKTP.KD.ZG 1990-2025.json`; the economy's code through `Data downloads/World Bank/countries.json` | `General tools/economy_files.py`; function yearly_measures |
| n, r, p, P, V1, T2, I, I2 | computed; tables `ablation - information on a slope by set.tsv`, `ablation - what one more company adds to a cell.tsv`, `ablation - information on the slope of GDP growth, with extreme values and small cells taken out.tsv` and `ablation - the cells that give most information on the slope of GDP growth.tsv` in the folder of the report | `ablation_by_tier.py` |

### 3.9 Assumptions

1. **A straight line with one slope for all economies.** The data do not support one slope: 1.573 (0.490) for the United States alone, 0.179 (0.200) within economies over all cells of 20 or more pairs.
2. **Cells are independent** once the economy's level (and, in the second form, the year's level) is taken out. Years of one economy follow each other, so this is not true exactly.
3. **Pairs within a cell are independent** given what the cell shares, and a pair's variance is the same everywhere (V1 from the pooled percent).
4. **T2 is the same for every economy and year**, and T2 and V1 are known. They are estimates (T2: 8.43 from all cells, 8.20 from the United States alone); the information does not carry their uncertainty.
5. **x is the right measure for the company and has no error.** The link of a company to an economy is an address or a reporting currency, not where it earns its revenue. A fiscal year that ends in year t is matched with the calendar year t.
6. **Normal distributions** for the noise, in the information and in the score view. p is a percent between 0 and 100.
7. **The outcome is a direction, not a size:** whether profit rose, in money of the day. Where prices rise, profit in money of the day rises more often.
8. **Information is of use only if there is a slope.** I says how precisely b could be estimated if the model held. It does not say that knowing x improves a prediction.
9. **Extreme values of x count with their square.** Hence the columns with x held within its 5th and 95th percentile and with small cells left out.
10. **Only companies with two fiscal years in a row in the tagged facts enter**, and only the training side (your rule of entry 144).

## 4. Model 2: which company feature tells most, and the order of the price queue

Program: `General tools/price_collection.py` (commands `weights` and `queue`). Description: section 5 of `Data collection pipeline.md`. It changes nobody's coverage: every covered company with a symbol that the provider serves is in the queue. It decides the order, which matters because the free plan allows 500 different symbols a month.

### 4.1 The quantities

| Symbol | Definition, as computed |
|---|---|
| company i | a covered company (table of the coverage tool). The weights use the training side only; the order ranks companies of both sides by their features, and no outcome of a test-side company is read |
| O1[i] | (fiscal years 2010 to 2025 with a profit above zero) / (fiscal years 2010 to 2025 with a profit figure); needs 3 or more fiscal years |
| O2[i] | (years t with profit of t above profit of t − 1) / (years t for which both exist); needs 3 or more such pairs. Unlike model 1 it does not test that the two years have the same currency |
| O3[i] | (calendar years 2011 to 2025 whose last adjusted month-end price is above that of the year before) / (such years with both prices); needs 3 or more; only from a price file whose dates fit the company's rows of the key. It joins the weights when 200 or more training companies have it |
| feature d | one of five: home economy; industry division; size (largest total assets in U.S. dollars, in 5 groups, or "not on file"); kind (banks and lenders, insurers, other finance, all other companies, no code); listing (current ticker, ended stock only, no symbol) |
| level l | one value of a feature, such as "Japan" or "mining" |
| m[i] | number of the company's fiscal years with profit and a listed price (the fiscal-year end lies within the trading dates of one of its symbols) |
| rho | correlation between the fiscal years of one company for "profit above zero": the share between companies of the variance of the yearly 0/1 values |
| c[i] | effective count of the company: m[i] / (1 + (m[i] − 1) · rho); 0 if m[i] is 0 |

### 4.2 Shares of variance: the weights

For one feature d and one outcome y (O1, O2 or O3):

```
y[i] = mean + a[d, l(i)] + e[i]

a[d, l]   effect of level l of feature d:       mean 0, variance T2_d
e[i]      what is the company's own:            mean 0, variance V_d

One-way analysis of variance over the L levels, level l holding n_l companies, N companies in all:

MSB  = Σ over l of  n_l · ( mean of y in l − mean of y )²  / ( L − 1 )
MSW  = Σ over l, Σ over i in l of  ( y[i] − mean of y in l )²  / ( N − L )
n0   = ( N − Σ over l of n_l² / N ) / ( L − 1 )

T2_d = max( 0, ( MSB − MSW ) / n0 )          V_d = MSW

share[d, y] = T2_d / ( T2_d + V_d )          the part of the outcome's variance that lies between the levels of d
w_d         = mean of share[d, y] over the outcomes y in use
```

rho is the same share with the company as the group and the 0/1 value "profit above zero" of each fiscal year as y.

In words: if companies of the same size group have alike outcomes and the size groups differ, size has a large share. A feature with a share near 0 tells little about the outcome, and filling its levels evenly gains little.

### 4.3 The function F and the gain of a company

```
N[d, l](S) = Σ of c[i] over the companies i of the set S that have level l of feature d          effective number in the level

F(S) = Σ over the features d, Σ over the levels l of     w_d · N[d, l](S) / ( N[d, l](S) + h_d ),          h_d = ( 1 − w_d ) / w_d

gain of company i, given the set S taken before it:
Δ[i](S) = Σ over d of   w_d · ( ( N + c[i] ) / ( N + c[i] + h_d )  −  N / ( N + h_d ) ),          N = N[d, l(i)](S)

order: take next the company with the largest Δ[i](S) / cost[i],     cost[i] = number of its symbols still to fetch, at least 1
```

Where F comes from: set the outcome's variance to 1. Before any company of a level is seen, the level's effect has variance w_d. After N independent companies of that level, each with its own variance 1 − w_d, the effect's variance is w_d · h_d / (N + h_d). The fall is w_d · N / (N + h_d). F is the sum of these falls over all levels of all features. It grows with every company and grows less the more a level is already filled; h_d is the effective number at which a level has given half of what it can.

Why c[i] and not m[i]: the years of one company are alike. With rho = 0.5642, 16 years count as 1.691 independent companies, and no number of years counts as more than 1 / rho = 1.772.

The companies whose prices are already on disk are the starting set S. Ties go by a keyed hash of the company number. After every 100 new price files the running loop measures the weights anew and orders the rest again.

**A correction of the AI's wording.** Section 5 of `Data collection pipeline.md` says that every stretch of the queue from its start "is then a best set for its number of symbols". That is more than is shown. The order is greedy: each step takes the largest gain per symbol. No proof is given that a stretch is the best possible set, and none is claimed here. What is known for the simplest case: for a function that never falls, whose gains fall as the set grows, and with a limit K on the number of items, the greedy set reaches at least 1 − ((K − 1) / K)^K of the best possible value, which tends to (e − 1) / e, about 63 percent, as K grows ([Nemhauser et al., 1978](https://doi.org/10.1007/BF01588971); the AI read the abstract at the publisher's page on 2026-11-30, not the article, which is behind a paywall; `SOURCES.md`, S080). F is of that kind. The queue differs from that case in two ways: a company can cost more than one symbol, and the weights are measured anew while the queue is worked through. So the 63 percent is a guide to how far a greedy order can fall short in the worst case, not a bound proved for this queue.

### 4.4 The estimates

**Weights in the table on disk** (queue build of 10:02 on 2026-11-30; copy in this folder). Training companies: 10,452 with O1, 9,228 with O2. rho = 0.5642 from 11,621 companies.

| Feature | Levels | Share between levels, O1 | Share, O2 | Weight w | Half point h |
|---|---|---|---|---|---|
| Home economy | 57; 54 | 0.0500 | 0.0198 | 0.0349 | 27.65 |
| Industry division | 11 | 0.1364 | 0.0525 | 0.0945 | 9.58 |
| Size | 5 | 0.3746 | 0.0976 | 0.2361 | 3.24 |
| Kind | 5 | 0.2379 | 0.1017 | 0.1698 | 4.89 |
| Listing | 3 | 0.1014 | 0.0201 | 0.0608 | 15.45 |

Size tells most about a company's profit outcomes, and the home economy least. The queue still spreads over economies, because the few levels of size and kind are filled after a handful of companies and a new economy keeps adding.

**The gain of one company with 16 years** (c = 1.691) that joins a level already holding N effective companies:

| Feature | N = 0 | N = 5 | N = 50 | N = 500 |
|---|---|---|---|---|
| Home economy | 0.002011 | 0.001455 | 0.000265 | 0.000006 |
| Size | 0.081034 | 0.015800 | 0.000442 | 0.000005 |

**The queue against a keyed random order of the same companies** (build of 10:02: 16,171 covered companies, 8,814 with a symbol in the key, 244 with prices on disk, 8,319 to fetch with 10,075 symbols):

| Symbols from the start | This queue: companies; home economies; outside the United States; percent of F | Keyed random order: the same |
|---|---|---|
| 100 | 100; 40; 86; 66.4 | 87; 10; 21; 56.4 |
| 500 | 444; 47; 359; 90.6 | 410; 20; 68; 71.7 |
| 1,000 | 841; 47; 619; 96.5 | 814; 25; 144; 79.2 |
| 2,500 | 2,158; 47; 1,126; 99.5 | 2,059; 36; 352; 87.9 |

The percent of F measures the queue by the function it was built to raise. It shows that the order does what it was told to do. It is not evidence that predictions made from the first 500 symbols are better than from 500 random ones; that was not tested.

### 4.5 Where each term comes from

| Term | File and column |
|---|---|
| covered company | `Processed data/Collection coverage/companies.tsv`, column covered |
| side, home economy, industry division, kind, listing, m[i] | `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/companies - home economy and completeness.tsv`, columns side, home_economy, industry_division, kind, listing, years_with_profit_and_price (written on 2026-11-27 from the company list, the master split, the profit table and the key) |
| size | the same table, column largest_total_assets; for companies that do not report in dollars and are "not on file" there: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/sizes in U.S. dollars of companies that report in another currency.tsv`. Behind both: `Processed data/Essential items/size by company.tsv` |
| profit by fiscal year (O1, O2, rho) | `Processed data/Company profit/profit by company and year.tsv` |
| symbols and trading dates | `Processed data/Ticker to company key/key.tsv`; the provider's list `Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv` |
| adjusted month-end prices (O3) | the price files in `Data downloads/Tiingo/` (column adjClose) and `Data downloads/Alpha Vantage/` (column adjusted close) |
| weights, rho | `Processed data/Price collection/feature weights.tsv` |
| the order, gain per symbol, percent of F | `Processed data/Price collection/price queue.tsv` and `Processed data/Price collection/queue - what a stretch from the start holds.tsv` |

### 4.6 The price outcome O3: about to enter

Up to the queue build of 10:02 today no weight on disk used a price: 179 training companies had O3, and it joins from 200. The batch of 10:30 brought the number to 208. The table on disk is still that of 10:02. Printed by the command `weights` at 10:37, with nothing written, the weights would now be:

| Feature | Share between levels, O3 (208 companies) | Weight w with O1, O2 and O3 | Half point h |
|---|---|---|---|
| Home economy | 0.1909 (41 levels) | 0.0869 | 10.51 |
| Industry division | 0.0000 (10 levels) | 0.0630 | 14.87 |
| Size | 0.2266 (5 levels) | 0.2329 | 3.29 |
| Kind | 0.1579 (5 levels) | 0.1659 | 5.03 |
| Listing | 0.0000 (2 levels) | 0.0405 | 23.69 |

The running loop will measure the weights in this way at its next re-ordering. Two cautions belong to these numbers. The 208 companies are those that the queue fetched first, chosen to be unlike each other; 167 of them have a home economy other than the United States and 41 the United States (counted at 10:59 by `count_price_outcome_by_home_economy.py` of this folder). They are not a random part of the covered companies. And 208 companies over 41 home economies are about 5 to a level, so the share of 0.1909 is a rough number; the two shares of 0.0000 are estimates that fell below zero and were set to zero.

### 4.7 Assumptions

1. **Each feature on its own.** The five features are treated one by one and added. What two features tell jointly (size and kind, for one) is counted twice; what only their combination tells is not counted.
2. **Profit outcomes stand in for price** as long as O3 is out. Every price fetched up to the batch of 10:30 on 2026-11-30 was ordered by weights from profit outcomes alone.
3. **Every outcome counts the same** in w_d, although O3 rests on about 200 companies and O1 on more than 10,000.
4. **Every level counts the same** in F, whether 5,000 companies have it or 5. This is what makes the queue spread, and it follows your order's words “as diverse as possible”; it is the AI's reading of them.
5. **One rho for all companies**, measured for "profit above zero" and used for every outcome.
6. **The variance shares are known.** They are estimates by the method of moments, set to 0 where they fall below 0.
7. **Levels are what the tables say:** "not on file" and "no code" are levels of their own. The home economy is an address or a currency.
8. **F is about differences between groups of companies.** For a relation between a company's own figures and its price every company counts alike, and F does not describe that.
9. **A percent of F is not a percent of accuracy.**

## 5. The two short calculations built on the line of model 1

### 5.1 A missing measure: four ways, scored (report of 27 Nov, section 13)

Program: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/missing_data_and_pick.py`, command `missing`. This is the one place in the work where a fitted model made predictions that were then scored.

```
line fitted by least squares on the cells whose x is known:     y = α + β · x + noise,   noise variance σ²
xm, vx: mean and variance of the known x

prediction for a cell whose x is hidden (mean; variance):
  zero              α                       ; σ²
  mean              α + β · xm              ; σ²
  flag              α + β · xm + δ          ; σ²                    δ = mean of y in half of the hidden cells − ( α + β · xm )
  flag and spread   α + β · xm + δ          ; σ² + β² · vx

scores on the other half of the hidden cells:
  mean error                      mean of ( predicted mean − y )
  inside the 90 percent interval  percent of cells with | y − predicted mean | ≤ 1.645 · √variance
  score                           mean of log10 of the Normal density of y at the predicted mean and variance
```

y is the percent of companies whose profit rose and x is GDP growth, as in model 1. Part 1 used 20,000 simulated cells made from the line of the United States (slope 1.573, noise 2.958 points) with x hidden at random or more often where it is low. Part 2 used the 133 real training cells of 20 or more pairs with x hidden in a keyed 30 percent, 20 of them predicted. In the simulated cells the flag with the wider variance had the best score (−1.1997 against −1.5498 for zero when x is hidden at random); on the real cells all ways scored between −1.5115 and −1.4986 and could not be told apart. No stratum and no price is in it.

### 5.2 Picking (report of 27 Nov, section 14)

Command `pick` of the same program. Two formulas, no draw.

```
United States capped at c pairs a year:      the information of section 3.3 with n[US, t] replaced by min( n[US, t], c )

relation at the level of single companies:   standard error with N_kept companies / standard error with N_all = √( N_all / N_kept )
```

With GDP growth held within its 5th and 95th percentile, 500 pairs a year (10.9 percent of the U.S. pairs) keep 94.1 percent of the information with economy levels free and 98.1 percent with year levels free too. For relations at the level of companies every company counts the same: all 923 covered companies outside the United States with 500 of the United States give a standard error 2.04 times that of the 5,904. The report ends: "The size of the cut and the strata are the student's choices; nothing was drawn." You then planned to keep the U.S. companies processed so far (entry 390), and no cut was made.

## 6. The scores side by side

| Score | Formula | Unit | Larger means | It is not |
|---|---|---|---|---|
| Information on a slope, I | Σ w · (x − xbar)² | 1 / (points per unit of x)² | the slope could be estimated more precisely | a measure of fit or of prediction accuracy |
| Standard error of the slope | 1 / √I | points of p per unit of x | less precise | |
| Share of the information kept | 100 · I(S) / I(all) | percent | the set loses less precision on the slope | a share of accuracy |
| Gain from one more pair | d² · V1 / (T2 · n + V1)² | information per pair | a further company of that cell adds more | |
| Expected gain in log10 likelihood, G | ½ · log10(1 + b² · var(x) / σ²) | log10 units for each cell | knowing the measure raises the likelihood more; it is the mutual information under the model | measured on held-out data: it is computed from the fitted line |
| Share of variance between levels | T2_d / (T2_d + V_d) | between 0 and 1 | the feature's levels differ more in the outcome | an effect size of a single level |
| F | Σ w_d · N / (N + h_d) | units of the outcome's variance, summed over levels | the levels of the features are filled further | accuracy; nor comparable between two sets of weights |
| Mean log10 predictive density (section 5.1 only) | mean of log10 Normal density | log10 units for each cell | predictions are sharper and better calibrated | used for any stratum or tier |

## 7. What is random or keyed, and what was never drawn

| Item | What it is | Who decided |
|---|---|---|
| The master split | each company's side by the ascending SHA-256 hash of the seed text, the split's name, the stratum and the unit; strata are the 11 industry divisions; one in five of each stratum to the test side | you (entries 33, 126, 127, 143, 153); made by the AI (entry 157) |
| Four samples of reports for the tests of the text-search methods (2026-11-26) | 36 reports each, 4 from each of 9 strata (three groups of length by three of layout), by a SHA-256 hash of a key text and the company number: the development reports (entry 269), the fresh reports of the first test (entry 280), of the second (entry 291) and of the third (entry 300). The tables of scores in `Ad hoc/2026-11-26 Search methods/` are by method, statement item and kind of failure; the AI found none by stratum | the tests were your orders (entries 261, 279, 288, 299); the strata and the draw were the AI's |
| Ties in the queue; the comparison order | a keyed hash of the company number | the AI |
| Simulated cells; hidden values (section 5.1) | a seeded generator; a keyed hash of economy and year | the AI |

Designed or named, and never run:

- **A capped list of U.S. companies** (report of the scope folder, section 5): "drawn by the keyed order within strata of industry division, size and listing state". Proposed as an option. Not drawn.
- **A draw within strata of industry and size** (report of 27 Nov, section 14): named as losing less than a draw by chance "where the strata differ; by how much is not computed". Not drawn.
- **The sample for the correctness check** (stage 11 of `Data collection pipeline.md`): strata from what is known before any check, allocation in proportion to the square root of the values, a keyed draw. The program exists; nothing is drawn; the choices are yours.
- **A learning curve on the training side** (the AI's recap in chat of 08:30 on 2026-11-30): the first k companies of the queue against k random ones, each scored by the log10 likelihood of a fitted model. Named as an option. Not started. Of everything in the project it is the nearest to the procedure you remember, and it would measure what model 2 only assumes.

## 8. Limits that hold today

1. **The tiers of section 3 are those of 2026-11-27.** On 2026-11-30 the tier rule was widened (entry 413) and 27 economies came into tiers B and C. The shares of section 3.6 were not computed again. Adding cells cannot lower the information, so today's tiers A to C keep at least the shares shown for "tiers A to C"; by how much more is not computed.
2. **No estimate uses a relation between a company's own figures and its price.** Both models are about groups: economies and years, or levels of features.
3. **The price outcome is about to change the queue's weights** (section 4.6), on 208 companies that the queue itself chose.
4. **The company table behind the queue's features is of 2026-11-27 13:21.**
5. **T2 by a slightly uneven estimator** (section 3.5); **O2 without the test on the currency** (section 4.1).
6. **An earlier statement of the AI was too wide.** Entry 382 of the decision record says of the work of section 3 that "no model was built". The report of the same entry sets up the statistical model of section 3.2. What was not built is a model of the project that predicts profit or price.
7. **Another was too wide.** Section 14 of the report of 27 Nov says "No relation with a price was tested". That holds for the prices of single companies. The first look of the same morning (row E1) had related the return of the whole U.S. market by quarter to U.S. measures.
8. **A third was too strong.** The words "a best set" in section 5 of `Data collection pipeline.md` (section 4.3 here).

## 9. What you ordered, permitted or decided, and what the AI chose

Your words, from the decision record:

| Entry (2026-11-27 unless said) | Your words | What it was |
|---|---|---|
| 144 (2026-11-25) | “Model parameters and hyper-parameters should be set based on training set data then applied to the test set.” | the rule behind "training side only" |
| 126, 127, 143 (2026-11-25) | “By company”; “Industry division”; “One in five”; “No minimum” | the master split: unit, strata, test share |
| 379, at 12:50 | “If it would be helpful for deciding a data collection method, you may analyze how much diversity, variance, and potentially informative data features or measures would be lost when removing companies based on data tier. I permit you to run numeric or pogrammatic analysis using subsets of current data to judge the effects of omitting or "ablating" data. I also permit you to perform numeric analysis by setting up models, describing them with equations, and using those equations to reduce the need for full analysis pipelines in attempting to calculate information gain or loss (e.g. the derivative of a chosen analysis or scoring method w.r.t. a feature given a snippet of data) from excluding business information.” | the permission for model 1 |
| 385, at 14:38 | “Remove jurisdictions and companies that meet provide information that is as informative as tier D, E, or lower. I want to exclude them from data collection coverage.” | decision after the report of section 3 |
| 387, at 15:03 | “I will not drop jurisdictions with tier C data.” | decision |
| 387, at 15:03 | “Explore ways to impute missing economic data or to fill them in such that a model can be "informed" numerically that the economic data is missing or unavailable instead of treating it as an arbitrary numeric value like zero.” | the order behind section 5.1 |
| 387, at 15:03 | “Given the cost of reads, is there a way to intelligently pick which companies and jurisdictions to read and pass through the pipeline to reduce pipeline cost without losing significant information that helps predict or inform about profitability and share price?” | the question behind section 5.2 |
| 390, at 15:25 | “My plan now is to limit the analysis and data collection to companies that have been processed so far and which meet the criteria for tier C or higher. I also plan to keep the US companies analyzed so far in the list of business whose data should be filled in if needed.” | plan; no cut of the United States |
| 394, at 15:59 | “Yes, the 16,103” | coverage limited to the processed companies with a profit figure |
| 396, at 16:09 | “Based on the limits, implement a separate set of mechanisms in to ensure that the companies targeted for data collection are as diverse as possible and that the information or feature data collected has as much of a measurable effect as possible on profitability and price of publicly traded stock. Make efficient, proportionate, and targeted good use of the AI tokens and the information gathering rate limits.” | the order behind model 2 |
| 409 (2026-11-30) | “Yes, continue” | the price loop goes on in December |
| 413 (2026-11-30) | “Yes, widen” | the IMF's yearly debt series may stand in for the BIS's in tiers B and C |

Chosen by the AI and not ruled by you: the outcomes (profit rose; profit above zero; price rose), GDP growth as the measure, the line with economy levels, the estimator of T2 and its floor of 20 pairs, the five features and their groups, the mean of the shares as the weight, rho, the effective count, the function F, the greedy order, the threshold of 200 companies for O3 and of 3 periods for an outcome.

## 10. Files

| File | What it holds |
|---|---|
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md` | sections 5, 13 and 14: model 1 and the two short calculations |
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` | model 1; its top comment has the equations |
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/missing_data_and_pick.py` | sections 5.1 and 5.2 |
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/check_report_numbers.py` | recomputes the report's numbers |
| `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md` | section 2.3: the first looks; sections 4 and 5: ways of narrowing |
| `General tools/price_collection.py` | model 2; its top comment has the equations |
| `Data collection pipeline.md` | section 5: the queue in words |
| `Processed data/Price collection/feature weights.tsv` | the weights in force |
| `Processed data/Price collection/queue - what a stretch from the start holds.tsv` | the queue against a keyed random order |
| `Checks/check_price_queue.py` | recounts the queue without loading the tool |
| `Collection coverage.md` | the tier rule and the coverage in force |
| `AI use and decision record.md` | entries 372, 379, 382, 385, 387, 388, 390, 394, 396, 397, 404, 409, 410, 413 and 423; the work for this description is entered as 424 to 426 |

In this folder: this description; `check_description_numbers.py`; the copies of the queue's two tables as they stood at 10:02; `count_price_outcome_by_home_economy.py`; four printed outputs of today; the copy of the AI's recap in chat of 08:30.

## 11. How to repeat and check

From the folder of the variant, with the project's Python:

```
"Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py"
"Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py" --plant-error "T2 and its root"
"Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/check_report_numbers.py"
```

The first prints one line for each number of this description with the value stated, the value computed and "pass" or "FAIL". The second shows that a wrong stated value is caught. The check reads the copies of the queue's tables in this folder, and says in a line of its own whether the tables in `Processed data/Price collection/` still equal them; they will differ once the price loop has re-ordered the queue.

## Reference

Nemhauser, G. L., Wolsey, L. A., & Fisher, M. L. (1978). An analysis of approximations for maximizing submodular set functions—I. *Mathematical Programming, 14*, 265–294. [https://doi.org/10.1007/BF01588971](https://doi.org/10.1007/BF01588971)

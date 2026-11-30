# The models behind the information estimates: how the AI estimated what collecting a company's data adds, with equations, data sources and assumptions

Written by the AI (Claude Fable 5.2) on 2026-11-30. The first version was written at the student's order of 10:28 (decision record, entry 423). This version was written at the student's order of 15:13 (entry 441): it is now the one full explanation of every way in which the AI estimated what a company adds to the data. Nobody but the AI has checked it.

It describes calculations that the AI made from 2026-11-27 to 2026-11-30 to judge what the data collection keeps or loses when it is narrowed or ordered. It decides nothing. The models, the outcomes, the features and the functions are the AI's choices; what the student ordered, permitted or decided is in section 11. None of the numbers is a finding of the project about companies or prices: they were made to steer the collection. No estimate was tested against the accuracy of a prediction, because no model of prices has been fitted.

Every number here was printed by a program of the project. `Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py` computes or reads each one again (section 13).

Equations are written as plain text in boxes, with the same letters as the programs' own comments, so that each term can be found in the code. `Σ` is a sum, `·` a product, `√` a square root, `x[e,t]` the value of x for economy e and year t. In section 7, `x'` is the row x laid across, so that `x' A x` is the sum of the entries `A[a,b]` over all pairs of positions a and b at which x holds a 1.

**What changed in this version.**

- **New:** the words of section 0.1; the five estimates in one table (section 0.2) and what each steered (section 0.3); sections 6 and 7, on the estimates that until now were explained only in the options note and in the keyed-draw note of 2026-11-30; their rows in sections 2 and 8 to 12.
- **Brought up to date:** section 4. The price queue no longer orders the fetch, the price outcome has entered its weights, and two properties of its order were found in the morning.
- **Words made exact:** "level" has one meaning now (section 0.1). The constants of the line of section 3, which the first version called "economy levels" and "year levels", are called constants. "Score" stands only for a log10 likelihood.
- **Numbers of sections:** sections 0 to 5 keep their numbers. What were sections 6 to 11 are now sections 8 to 13. Within section 0, the check of the recollection moved from 0.1 to 0.5 and the paragraph on the student's decisions from 0.3 to 0.4.
- **No number of the first version changed.** The first version is in git (commit c6cbf8a).

## 0. Answers in short

### 0.1 Words used here

The student asked what a "level" is (entry 441). The answer is the row in bold type. The other rows are the words that a level is defined with, and the words that the earlier texts used in more than one sense.

| Word | What it means in this document | Example |
|---|---|---|
| company | a registrant of the SEC with a company number | |
| served company | a covered company with a stock symbol that one of the two price providers serves for the company's trading dates | |
| feature | a property that sorts the companies into groups, every company into exactly one group | the five of the price tool: home economy, industry division, size, kind, listing. The keyed draw adds the band of years |
| business measure | a ratio from a company's statements for one fiscal year (a measure of `Measures catalogue.md`). An economy measure is a yearly figure of an economy | return on assets; GDP growth |
| fifth | one of five groups into which the companies are sorted by a business measure, at four cut points. Companies without a value form a sixth group, "no value" | the 1st fifth of return on assets holds the companies whose median return on assets lies below the first cut point (section 7.1) |
| **level** | **one group of a feature, or one fifth (or the group "no value") of a business measure. Every company has exactly one level of each feature and of each business measure** | "US" is a level of home economy, "mining" of industry division, "below 10 million" of size, "1st fifth" of return on assets. In the keyed draw a company has ten levels, and the companies of its calculation hold 98 different levels (section 7.1) |
| effect of a level | in a model, the one unknown number that belongs to a level: how far the outcome of that level's companies lies from what the rest of the model gives. Estimates 2 and 5 are about how tightly such numbers could be estimated. No effect was computed as a number: estimate 2 uses only how much the effects of a feature vary, and estimate 5 uses no outcome | b[l] in section 7.2 |
| constant | a number that a model adds for every unit of one group | section 3: one for each economy, a[e], and in the second form one for each year, g[t]. In the words of this table, a[e] is a constant plus the effect of the level e of the feature home economy |
| stratum | one group of units within which a set number of units is drawn | the 11 industry divisions of the master split; the 9 groups of length and layout of the report samples of 2026-11-26 |
| combination of levels | the companies that share one level of each of several features | the options note calls the companies with equal levels of the five features and an equal number of symbols a "group", its program a "cell" |
| cell | in section 3 only: one home economy in one calendar year | |
| set S; stretch | S: any set of companies whose data are taken. A stretch: the companies from the start of an order whose symbols fit into a number of symbols | |
| outcome | what a model is to explain | section 3: the percent of an economy's companies whose profit rose; section 4: O1, O2 and O3 |
| information | five different quantities carry this name (section 0.2). Each belongs to a model and says how tightly something could be estimated if the model held. None is an accuracy measured on data | |
| estimate | one of those five quantities | a heading of the student's notebook `W6 Alignment. Beyond PAI.ipynb`, as read on 2026-11-30, calls them "Measures of Information Gained by Adding a Company to the Data Set"; here "measure" is kept for business measures and economy measures |
| score | only a log10 likelihood, by the student's rule (quoted in section 3.7) | the options note and its program call the rank of section 6.2 a "percentile score" |

**The word "level" in the earlier texts.** In the first version of this document, in the options note, in the keyed-draw note and in the head of the draw's tool, the word stood for four different things:

1. a group of a feature or of a business measure, as in the table;
2. a constant of the line of section 3 ("a level for each economy", "economy levels free", "economy and year levels free"). The tables of the programs and the two notes keep these names in their column heads; they mean a constant for each economy, and a constant for each economy and each year;
3. in "a relation at the level of single companies": a relation between figures of single companies;
4. in "the variance of the predicted level of a company" (the head of the draw's tool until this version, and the keyed-draw note): the value that the model gives for a company.

In this document only the first meaning is left.

**The word "strata" in the earlier texts.** The student's order of entry 431 speaks of “variance across strata and measures”. The AI read "strata" as the groups of company features, and its texts on the keyed draw (the keyed-draw note, the answer of 14:36, `Data collection pipeline.md` and `File index.md`) then say "six strata" for the six features themselves. By the meaning in the table, the six are features with 74 levels, and no set number of companies is drawn within any of them: every company has a chance of its own (section 7.4).

### 0.2 The five estimates in one table

What a company adds was estimated in five ways. They are not five views of one quantity. Each belongs to a model of its own and answers another question, and they do not agree on which order of the fetch holds most (section 7.5).

| | Estimate | What the "information" of a set S of companies is | What one more company adds | Outcome data it uses | What it was used for | Section |
|---|---|---|---|---|---|---|
| 1 | Information on a slope | I(S) = Σ over the cells (home economy, year) of S of w · (x − xbar)², with w = 1 / (T2 + V1 / n): the Fisher information on the slope of a line between an economy measure x and a company outcome. 1 / √I is the standard error that the slope would have | through its pairs of fiscal years: one more pair in a cell of n pairs adds d² · V1 / (T2 · n + V1)², with d = x − xbar | whether profit rose from one fiscal year to the next, training side, for T2 and V1. The information itself reads only the sizes of the cells and x | the report of 2026-11-27 that the student had before deciding on tiers; comparisons of sets and of orders on 2026-11-30. Never the order of a fetch | 3 |
| 2 | F of the price queue | F(S) = Σ over five features d and their levels l of w_d · N / (N + h_d): summed over all levels, the part of the outcome's variance by which the companies of S narrow down the level's effect | Δ = Σ over the five features of w_d · ((N + c) / (N + c + h_d) − N / (N + h_d)), with c its count of years, at most 1.77 | O1 and O2 from profit, and from 11:36 on 2026-11-30 O3 from prices; training side, for the weights w_d | the order of the price fetch from 16:29 on 2026-11-27 to 12:39 on 2026-11-30 | 4 |
| 3 | Volume for a price outcome | Σ over the companies of S of c_price = m / (1 + (m − 1) · rho_price): the company-years of S, counted as independent ones | c_price, whatever the set | whether the adjusted price rose in a year, training side, for rho_price | comparisons of sets and of orders only | 6.1 |
| 4 | Spread of a business measure | Σ over the companies of S of (r − mean of r)², with r the company's percentile rank on the measure: what the precision of a line between the measure and an outcome grows with | n / (n + 1) · (r − mean of r)², with n the companies before it; not computed for single companies | none | comparisons of sets and of orders only | 6.2 |
| 5 | Information in bits of the keyed draw | information(S) = (log2 det M(S) − log2 det L) / 2: by how many bits the outcomes of S would reduce the uncertainty about the effects of all 98 levels together | log2(1 + h) / 2 bits, with h = x' M(S)^-1 x its leverage | none | the order of the price fetch since 13:40 on 2026-11-30, through the chances of the keyed draw | 7 |

Two more quantities belong to these: the expected gain in log10 likelihood G of section 3.7 (estimate 1 seen as a score), and the loss of section 7.3 (estimate 5 seen from the company whose value is to be estimated).

### 0.3 What steered the collection, and what is in use now

1. **Coverage, 2026-11-27.** Estimate 1 was in the report that the student had before deciding which tiers of home economies stay covered (entries 382, 385 and 387). It ordered nothing.
2. **The price fetch until 12:39 on 2026-11-30.** Estimate 2 ordered it: 400 requests, after which 382 companies had prices.
3. **The price fetch since 13:40 on 2026-11-30.** Estimate 5 orders it, through the chances of the keyed draw, for the 568 symbols that could still be fetched: the rest of November's allowance on that day, and the run of eight hours that the student starts at 16:00 on 2026-12-01, with which the price fetch ends (entry 431).
4. **Estimates 3 and 4** were used only to compare sets and orders.
5. **In use now:** estimate 5, at power 1. The queue of section 4 is kept as the description of how the first 382 companies were chosen.

### 0.4 What you decided, in one paragraph

You permitted the analysis and the use of models with equations (entry 379), ordered tiers D and E out of coverage (entry 385), kept tier C (entry 387), limited coverage to the processed companies with a profit figure (entry 394), ordered the mechanisms that became the price queue (entry 396), had the price loop go on in December (entry 409) and widened the tier rule (entry 413). On 2026-11-30 you asked by which criteria companies are selected (entry 427), had options drafted (entry 429), chose none of them and ordered instead that the collection end with one run of eight hours on 2026-12-01 in an order that keeps variance across strata and measures (entry 431), and had the running loop paused and the seed text of the master split used (entry 433). You did not rule on any model, outcome, feature, weight, ridge or power. Section 11 has your words.

### 0.5 Your recollection of 10:28 against the files

This is the check that the first version of this document was written for (entry 423). "Today" in it is the morning of 2026-11-30; where the state has changed since, the text says so.

Right in its main point, not right in three of its details.

| Your words | What the files show |
|---|---|
| “Recall that you used small "models" to calculate information gain from keeping certain strata.” | **Right in the main.** Two small models were written as equations, and each gives a number for what a group of companies adds. Model 1 (27 Nov): how precisely a slope between an economy measure and a profit outcome can be estimated from a set of home economies, the "tiers" (section 3). Model 2 (27 Nov; it ordered the price fetch until 12:39 on 2026-11-30): which share of the differences between companies lies between the levels of five company features; it ordered the price queue (section 4). |
| “you used currently available company data” | **Right.** Profit by fiscal year from the tagged facts on disk, the company list, the key of stock symbols and World Bank series. Wherever an outcome is used, only the training side of the master split is used. |
| “stratified it” | **Partly.** For these estimates the data were grouped: by home economy and year, by tier, and by the levels of five features. No stratified sample was made for them. Stratified draws exist elsewhere in the project: the master split (strata: industry division; one company in five to the test side), which you decided on 2026-11-25 and whose training side the estimates use; and four samples of 36 reports each, drawn on 2026-11-26 from 9 strata of length and layout to test the methods that read values from report texts (section 9). |
| “randomly sampled from the strata” | **Not for these estimates.** Nothing was drawn from the groups. Both models are formulas applied to every training-side company that has the data. Three draws were proposed or designed and never made (section 9). What is random or keyed in the work is listed in section 9 too. Since 13:40 on 2026-11-30 a draw of companies exists: the keyed draw of section 7. It draws with a chance for each company, not from strata. |
| “and fit a simple model to predict prices” | **No.** No model predicted the price of a stock. The fitted models are straight lines and group means for profit outcomes: the percent of companies whose profit rose in a year, and a company's share of years with a profit above zero. The report of 27 Nov says: "No price outcome could be used: prices are on disk for 7 symbols." Prices touch this work at three edges only: a first look at the return of the whole U.S. market by quarter (section 2, row E1); an outcome O3 of the queue (the share of years in which a company's adjusted price rose), which no weight on disk used up to the queue build of 10:02 on 2026-11-30 (section 4.6); and the yearly direction of the price behind estimate 3 (section 6.1). |
| “Based on differences in accuracy scores per strata, you measured how much each strata contributes to accuracy.” | **No accuracy was measured for any group.** What was computed for groups is (a) the share of the information on a slope that a set of tiers keeps, by formula (section 3.6), and (b) the share of an outcome's variance that lies between the levels of a feature (section 4.2). Neither is the accuracy of a prediction. Predictions were compared with outcomes in one side exploration only, on ways to treat a missing measure (section 5.1); its groups were ways of filling a value, not strata. |

**Where the parts of your recollection may come from.** This is the AI's guess from the files; only you know what you had in mind. Four separate pieces of work hold the parts.

1. **The AI's recap in chat at 08:30 on 2026-11-30** (asked for in entry 406). Its section on strata and draws named the levels of the five features "strata", called the variance share of a feature its "information gain", and named one option that was not started: a learning curve, "the first k companies of the order against k random ones, scored by log10 likelihood". Drawing at random, fitting and comparing scores are the parts of that option. The recap is in the session transcript; a copy is in this folder.
2. **The tests of the text-search methods on 2026-11-26** (entries 261, 269, 280, 281, 293, 301). There, samples were drawn from strata by a keyed hash, and methods were judged for accuracy: how often a method read the same value from a report as a whole-document read by a helper agent. The strata were groups of report length and layout. Those tests judged how values are read from report texts; they say nothing about what a group of companies adds to a prediction.
3. **Three draws within strata that were proposed or designed and never made** (section 9).
4. **The exploration of missing measures on 2026-11-27** (section 5.1), where a fitted line made predictions that were compared with outcomes.

## 1. How this description was made

**The first version (10:28 to 11:00 on 2026-11-30).**

- Read: the programs (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` and `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/missing_data_and_pick.py`; `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`; `General tools/price_collection.py`), the two reports of 2026-11-27, section 5 of `Data collection pipeline.md`, and the entries of the decision record named in section 11.
- Run again, with nothing replaced: the number check of the report of 27 Nov (130 checks, none failed); the command `information` of the tier program (it prints, then refuses to replace its tables); the command `weights` of the price tool (it prints, then refuses to replace its table). The three printed outputs are in this folder.
- Copied into this folder: the queue's two small tables as they stood at the build of 10:02, because the running price loop writes them anew.
- A helper agent (Sonnet 5.5, effort "max") read the decision record and the reports for what was done and decided. Taken from its report, each after the AI had read the place itself: the stratified samples of reports of 2026-11-26; the words of your order of entry 368 and of your request of entry 406 that name strata; the count of 66 and 18 slopes in row E1; and two places where earlier statements of the AI do not fit each other (section 10, points 6 and 7).
- Read from the session transcript: the AI's recap in chat of 08:30, which no file of the project held. A copy is in this folder: `Ad hoc/2026-11-30 Models behind the information estimates/the AI's recap in chat of 2026-11-30 08.30 (copy from the session transcript).md`.

**This version (from 15:13 on 2026-11-30).**

- Read again: the options note, the keyed-draw note and the answer of 14:36 (section 12 names them); the head and the code of `General tools/price_draw.py`; the comparison program of the keyed draw and the helper functions of the options program; sections 5 and 6 of `Data collection pipeline.md`.
- Computed for this version by the check script, with no table written: the levels of each feature and business measure, the combinations of levels, the three example companies of section 7.5, what one more company adds shown on one company, how the estimate rates companies with a missing measure, the leverages at the 382 given alone, and how many companies the draw is expected to take in the United States. The check also computes the chances and the leverages at the expected end anew. Everything else in sections 6 and 7 was computed by the programs of the two notes and is read from their tables and printed outputs.
- Copied into this folder: the queue's weights as they stood at 13:24, when the loop on the queue as built had ended.
- No helper agent.

## 2. What was done, in order

Rows E1 to E5 are of 2026-11-27, rows E6 to E8 of 2026-11-30. "Prices" means share prices of single companies.

| | Where | The question | Outcome that was modelled | Prices used | Anything random |
|---|---|---|---|---|---|
| E1 | Report of the scope folder, section 2.3 (decision record, entry 372) | Do outcomes move with the economy measures at all? 84 plain least-squares slopes | (1) Percent of an economy's companies whose profit rose, or that had a profit, by year: 66 slopes; (2) the excess return of the whole U.S. market by quarter (Kenneth French's file), 64 quarters: 18 slopes | No company's price. A market-wide return in (2) | No |
| E2 | Report of the folder on the Philippines, missing economy data, progress and cost, section 5 (entry 382) | What is lost when tiers of home economies are left out? | Percent of an economy's companies whose profit rose, by year | No | No |
| E3 | Same report, section 13 (entry 388) | How can a model be told that a measure is missing? | The same percent | No | Yes: 20,000 simulated cells from a seeded generator; x hidden in a keyed 30 percent of real cells |
| E4 | Same report, section 14 (entry 388) | Can companies be picked so that cost falls and little information is lost? | The same percent (by formula) | No | No; "nothing was drawn" |
| E5 | `General tools/price_collection.py`; `Data collection pipeline.md`, section 5 (entry 397; repaired in entries 404 and 410) | In which order should prices be fetched under the providers' limits? | A company's share of years with a profit above zero (O1); its share of year pairs in which profit rose (O2); from 200 training companies with prices on, its share of years in which the adjusted price rose (O3) | O3 only; in no table on disk up to 10:02 on 2026-11-30, in the weights from 11:36 | Ties and the comparison order by a keyed hash; nothing drawn |
| E6 | The options note (entry 430) | What can a covered company add, and which companies should get a price first? | O1, O2 and O3, between levels and between fifths of business measures; the yearly direction of the price, for rho_price; through estimate 1, the percent of companies whose profit rose | Yes: the price files of the training-side companies that had prices | 2,000 random deals of the price outcome from a seeded generator; example orders by a keyed hash; nothing drawn for the pipeline |
| E7 | `General tools/price_draw.py`; the keyed-draw note (entries 434 and 435) | In which order are the last 568 symbols fetched, so that variance over features and business measures is kept and the order has a random element? | None | Only through estimate 3, in the comparison of orders | Yes: the order is a draw by keyed fractions; 30 other seed texts in the comparison |
| E8 | The answer of 14:36 (entry 440) | How sure are the comparisons between powers of the draw, and how unlike a random set are the companies that had prices? | None | No | 200 other seed texts; 200 sets of 382 companies by a keyed hash |

The five estimates are in four of these rows: estimate 1 in E2, estimate 2 in E5, estimates 3 and 4 in E6, estimate 5 in E7. E1 was a first look with plain least-squares slopes. E3 and E4 are short calculations built on the line of E2 (section 5). E8 measured how sure comparisons made with estimate 5 are.

## 3. Estimate 1 (model 1): information on a slope between an economy measure and a profit outcome

Program: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` (commands `information` and `leverage`). Report: section 5.3 of `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`.

**In a few lines.** Unit: one home economy in one year. Outcome p: the percent of the economy's training-side companies whose profit was higher than the year before. Measure x: GDP growth of that economy and year. The model is a line with a constant for each economy, `p = a[e] + b · x + noise`, and the noise has two parts: one that all companies of an economy and year share (variance T2) and the sampling noise of a percent (variance V1 / n). The "information" of a set of economies is the Fisher information on the slope b; its inverse square root is the standard error that b would have. A set that keeps 83 percent of the information gives a standard error 1 / √0.83 = 1.10 times as wide.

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

a[e]     the economy's own constant (one free number for each economy: the height of its line)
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
- With a constant for each economy, I is a sum over economies. The information of a tier is the sum of the terms of its economies, so in this form each tier's part can be read off exactly.
- An economy with one cell, or whose x never moves, adds nothing, however many companies it has.

A second form also gives each year its own constant g[t], so that what all economies share in a year (2020, for one) is not credited to x:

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

The gain from one more pair falls with the square of the cell's size. The formula holds xbar[e] fixed while n changes. A company adds to this estimate through its pairs of fiscal years: one pair to the cell of its home economy in each year for which it has two fiscal years in a row. The formula is a derivative of the kind that your permission of entry 379 names (“the derivative of a chosen analysis or scoring method w.r.t. a feature given a snippet of data”): here, of the information with respect to the number of pairs in a cell. It gives the effect of adding or removing companies without running any pipeline. Section 3.7 has a second one, of the score with respect to the variance of a measure.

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
| slope with a constant for each economy, all cells of 20 or more pairs | 0.179 (plain standard error 0.200) | |
| United States alone, 15 yearly cells | slope 1.573 (0.490); T2 8.20; mean pairs a year 4,585 | |
| I of the full set; standard error of b | 46.10; 0.147 | a constant for each economy |
| I2 of the full set; standard error of b | 23.02; 0.208 | a constant for each economy and each year |
| United States alone: I; standard error of b | 4.05; 0.497 | the plain regression gave 0.490 |

One imprecision of the estimator, found on 2026-11-30: the program takes the mean of V1 / n over all 133 cells, while the residuals come from 132. With the mean over the same 132 cells T2 would be 8.85 instead of 8.43. The program's table already holds every result for half and for twice T2, so the difference lies inside what was shown.

**What one more pair adds** (T2 = 8.43; d² set to 2.605, the variance of U.S. GDP growth over the 15 years):

| Pairs in the cell | Weight, percent of the largest possible | Gain in information from one more pair |
|---|---|---|
| 5 | 1.66 | 0.0010083 |
| 20 | 6.32 | 0.0009150 |
| 100 | 25.22 | 0.0005830 |
| 1,000 | 77.13 | 0.0000545 |
| 4,500 | 93.82 | 0.0000040 |

### 3.6 The comparison of sets ("ablation")

Nothing was removed and nothing was drawn. For each set of tiers the formula of section 3.3 was applied to the cells of that set. Left number: a constant for each economy (I). Right number: a constant for each economy and each year (I2). Percent of the full set, tiers as they stood on 2026-11-27.

| Set | Cells; economies | Every cell | GDP growth held within its 5th and 95th percentile (−3.47 and 8.26) | Cells with 5 or more pairs | Cells with 20 or more pairs |
|---|---|---|---|---|---|
| Tiers A to E | 696; 64 | 100; 100 | 100; 100 | 100; 100 | 100; 100 |
| Tiers A to D | 658; 59 | 99.6; 99.0 | 99.4; 98.3 | 99.7; 99.2 | 100; 100 |
| Tiers A to C | 516; 38 | 82.9; 71.3 | 95.5; 92.0 | 99.7; 99.2 | 100; 100 |
| Tiers A and B | 474; 35 | 75.6; 59.6 | 84.5; 71.3 | 90.8; 82.5 | 90.7; 83.2 |
| Tier A | 259; 19 | 54.1; 43.1 | 55.3; 39.4 | 65.6; 60.2 | 69.0; 63.9 |
| United States only | 15; 1 | 8.8; 0 | 15.9; 0 | 10.8; 0 | 14.2; 0 |

The three columns to the right exist because the first cannot be taken alone: the 15 cells that give most hold 52.98 percent of all information, and two of them are Macao in 2020 (GDP growth −54.40 percent, 2 pairs) and in 2023 (+75.31 percent, 1 pair). A line through such values is an assumption that the data cannot test.

This table is the nearest thing in the work of 2026-11-27 to a measure of what each group contributes. It differs from your recollection in what is measured: the precision with which a slope could be estimated, by formula, and not the accuracy of predictions made with and without a group.

### 3.7 The score view: expected gain in log10 likelihood

By your rule on words, a score is a log10 likelihood (“"Score" means log10 likelihood, and higher is better.”). Under the model, the gain in that score from knowing x can be written down.

```
σ² = T2 + V1 / n                                         noise variance of one cell

x known:        p is Normal with mean a + b · x          and variance σ²
x not known:    p is Normal with mean a + b · mean(x)    and variance σ² + b² · var(x)

G = expected log10 density with x  −  expected log10 density without x  =  ½ · log10( 1 + b² · var(x) / σ² )

dG / d var(x) = b² / ( 2 · ln 10 · ( σ² + b² · var(x) ) )
```

G is the mutual information between the measure and the outcome under the model, in units of log10. Two quantities of this document are an "information gain" in the sense of a fall in entropy: G, and the information in bits of section 7.3. Each holds only under its own model.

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
2. **Cells are independent** once the economy's constant (and, in the second form, the year's constant) is taken out. Years of one economy follow each other, so this is not true exactly.
3. **Pairs within a cell are independent** given what the cell shares, and a pair's variance is the same everywhere (V1 from the pooled percent).
4. **T2 is the same for every economy and year**, and T2 and V1 are known. They are estimates (T2: 8.43 from all cells, 8.20 from the United States alone); the information does not carry their uncertainty.
5. **x is the right measure for the company and has no error.** The link of a company to an economy is an address or a reporting currency, not where it earns its revenue. A fiscal year that ends in year t is matched with the calendar year t.
6. **Normal distributions** for the noise, in the information and in the score view. p is a percent between 0 and 100.
7. **The outcome is a direction, not a size:** whether profit rose, in money of the day. Where prices rise, profit in money of the day rises more often.
8. **Information is of use only if there is a slope.** I says how precisely b could be estimated if the model held. It does not say that knowing x improves a prediction.
9. **Extreme values of x count with their square.** Hence the columns with x held within its 5th and 95th percentile and with small cells left out.
10. **Only companies with two fiscal years in a row in the tagged facts enter**, and only the training side (your rule of entry 144).

## 4. Estimate 2 (model 2): which company feature tells most, and the order of the price queue

Program: `General tools/price_collection.py` (commands `weights` and `queue`). Description: section 5 of `Data collection pipeline.md`. It changes nobody's coverage: every covered company with a symbol that the provider serves is in the queue. It decides the order, which matters because the free plan allows 500 different symbols a month.

**In a few lines.** Unit: one company. Outcomes: its share of fiscal years with a profit above zero, its share of year pairs in which profit rose, and later its share of years in which its adjusted price rose. For each of five features the model splits the variance of the outcome into a part between the feature's levels and a part within them. The mean share between levels is the feature's weight w. F adds up, over all levels of all features, how far the companies taken so far have narrowed down the level's effect. The queue takes next the company that raises F most per symbol to fetch.

**State.** This order was the order of the price fetch from 16:29 on 2026-11-27 to 12:39 on 2026-11-30. Of the 400 requests of that time, 350 went to the first provider in the order of the queue and 50 to the second provider, which took current symbols from further down the queue. Since 13:40 on 2026-11-30 the fetch follows the keyed draw (section 7). The queue is kept as the description of how the first 382 companies with prices were chosen, and as one of the orders compared in section 7.5.

### 4.1 The quantities

| Symbol | Definition, as computed |
|---|---|
| company i | a covered company (table of the coverage tool). The weights use the training side only; the order ranks companies of both sides by their features, and no outcome of a test-side company is read |
| O1[i] | (fiscal years 2010 to 2025 with a profit above zero) / (fiscal years 2010 to 2025 with a profit figure); needs 3 or more fiscal years |
| O2[i] | (years t with profit of t above profit of t − 1) / (years t for which both exist); needs 3 or more such pairs. Unlike model 1 it does not test that the two years have the same currency |
| O3[i] | (calendar years 2011 to 2025 whose last adjusted month-end price is above that of the year before) / (such years with both prices); needs 3 or more; only from a price file whose dates fit the company's rows of the key. It joins the weights when 200 or more training companies have it |
| feature d | one of five: home economy; industry division; size (largest total assets in U.S. dollars, in 5 groups, or "not on file"); kind (banks and lenders, insurers, other finance, all other companies, no code); listing (current ticker, ended stock only, no symbol) |
| level l | one group of a feature, such as "Japan" or "mining" (section 0.1) |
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

The companies whose prices are already on disk are the starting set S. Ties go by a keyed hash of the company number. After every 100 new price files the running loop measured the weights anew and ordered the rest again.

**A correction of the AI's wording.** Section 5 of `Data collection pipeline.md` says that every stretch of the queue from its start "is then a best set for its number of symbols". That is more than is shown. The order is greedy: each step takes the largest gain per symbol. No proof is given that a stretch is the best possible set, and none is claimed here. What is known for the simplest case: for a function that never falls, whose gains fall as the set grows, and with a limit K on the number of items, the greedy set reaches at least 1 − ((K − 1) / K)^K of the best possible value, which tends to (e − 1) / e, about 63 percent, as K grows ([Nemhauser et al., 1978](https://doi.org/10.1007/BF01588971); the AI read the abstract at the publisher's page on 2026-11-30, not the article, which is behind a paywall; `SOURCES.md`, S080). F is of that kind. The queue differs from that case in two ways: a company can cost more than one symbol, and the weights are measured anew while the queue is worked through. So the 63 percent is a guide to how far a greedy order can fall short in the worst case, not a bound proved for this queue.

### 4.4 The estimates

**Weights at the queue build of 10:02 on 2026-11-30** (copy of the table in this folder). Training companies: 10,452 with O1, 9,228 with O2. rho = 0.5642 from 11,621 companies.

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

### 4.6 The price outcome O3: how it entered the weights

Up to the queue build of 10:02 on 2026-11-30 no weight on disk used a price: 179 training companies had O3, and it joins from 200. The batch of 10:30 brought the number to 208. Printed by the command `weights` at 10:37, with nothing written, the weights would then have been:

| Feature | Share between levels, O3 (208 companies) | Weight w with O1, O2 and O3 | Half point h |
|---|---|---|---|
| Home economy | 0.1909 (41 levels) | 0.0869 | 10.51 |
| Industry division | 0.0000 (10 levels) | 0.0630 | 14.87 |
| Size | 0.2266 (5 levels) | 0.2329 | 3.29 |
| Kind | 0.1579 (5 levels) | 0.1659 | 5.03 |
| Listing | 0.0000 (2 levels) | 0.0405 | 23.69 |

O3 entered the weights at the loop's re-ordering of 11:36, with 239 training companies, and the loop measured the weights once more when it ended at 13:24, with 267 training companies. The weight of 10:02 beside the later ones (copies of the three tables: two in this folder, that of 11:36 in the folder of the options note):

| Feature | Weight at 10:02 (O1 and O2) | Share of O3 between levels at 11:36 | Weight at 11:36 | Share of O3 between levels at 13:24 | Weight at 13:24 | Half point at 13:24 |
|---|---|---|---|---|---|---|
| Home economy | 0.0349 | 0.1594 | 0.0764 | 0.1143 | 0.0614 | 15.29 |
| Industry division | 0.0945 | 0.0000 | 0.0630 | 0.0000 | 0.0630 | 14.87 |
| Size | 0.2361 | 0.2288 | 0.2337 | 0.2237 | 0.2320 | 3.31 |
| Kind | 0.1698 | 0.1811 | 0.1736 | 0.1837 | 0.1744 | 4.73 |
| Listing | 0.0608 | 0.0000 | 0.0405 | 0.0000 | 0.0405 | 23.69 |

So the batch of 12:36 on 2026-11-30 was ordered with the weights of 11:36, and every batch before it with weights from profit outcomes alone.

Two cautions belong to the shares of O3. The companies behind them are those that the queue fetched first, chosen to be unlike each other. Of the 208 companies behind the table of 10:37, 167 of them have a home economy other than the United States and 41 the United States (counted at 10:59 by `count_price_outcome_by_home_economy.py` of this folder). They are not a random part of the covered companies. And 208 companies over 41 home economies are about 5 to a level, so the share of 0.1909 is a rough number; the shares of 0.0000 are estimates that fell below zero and were set to zero. How rough shows in what followed: the share of O3 between the home economies went from 0.1909 (208 companies) to 0.1594 (239) and 0.1143 (267) as companies came in.

### 4.7 Assumptions, and two properties of the order found on 2026-11-30

1. **Each feature on its own.** The five features are treated one by one and added. What two features tell jointly (size and kind, for one) is counted twice; what only their combination tells is not counted.
2. **Profit outcomes stood in for price** as long as O3 was out. Every price fetched up to the batch of 11:33 on 2026-11-30 was ordered by weights from profit outcomes alone.
3. **Every outcome counts the same** in w_d, although O3 rests on 239 and then 267 companies and O1 on more than 10,000.
4. **Every level counts the same** in F, whether 5,000 companies have it or 5. This is what makes the queue spread, and it follows your order's words “as diverse as possible”; it is the AI's reading of them.
5. **One rho for all companies**, measured for "profit above zero" and used for every outcome.
6. **The variance shares are known.** They are estimates by the method of moments, set to 0 where they fall below 0.
7. **Levels are what the tables say:** "not on file" and "no code" are levels of their own. The home economy is an address or a currency.
8. **F is about differences between groups of companies.** For a relation between a company's own figures and its price every company counts alike, and F does not describe that.
9. **A percent of F is not a percent of accuracy.**
10. **Within a combination of levels the order is a pick by years, not a draw** (found by the options run of 11:50). Companies with equal levels of the five features and an equal number of symbols to fetch are taken by their count of years, and by the keyed hash only among equal counts. The companies to fetch fell into 868 such combinations, of which 425 hold two or more companies. In the queue as built the companies stood in the order of the keyed hash in 589 of 868 combinations; with every company counted once they do in all 868. One effect: 18.7 percent of the companies in its next 500 symbols were ended listings, against 31.8 percent of all companies to fetch.
11. **The count of years is measured on profit, not on prices.** rho = 0.5642 is the share between companies of the yearly 0 or 1 "profit above zero". For the yearly direction of the price the share is far smaller (section 6.1), so a company's years of prices are less alike than the count assumes.

## 5. The two short calculations built on the line of model 1

### 5.1 A missing measure: four ways, compared with outcomes (report of 27 Nov, section 13)

Program: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/missing_data_and_pick.py`, command `missing`. This is the one place in the work where a fitted model made predictions that were then compared with outcomes.

```
line fitted by least squares on the cells whose x is known:     y = α + β · x + noise,   noise variance σ²
xm, vx: mean and variance of the known x

prediction for a cell whose x is hidden (mean; variance):
  zero              α                       ; σ²
  mean              α + β · xm              ; σ²
  flag              α + β · xm + δ          ; σ²                    δ = mean of y in half of the hidden cells − ( α + β · xm )
  flag and spread   α + β · xm + δ          ; σ² + β² · vx

computed on the other half of the hidden cells:
  mean error                      mean of ( predicted mean − y )
  inside the 90 percent interval  percent of cells with | y − predicted mean | ≤ 1.645 · √variance
  score                           mean of log10 of the Normal density of y at the predicted mean and variance
```

y is the percent of companies whose profit rose and x is GDP growth, as in model 1. Part 1 used 20,000 simulated cells made from the line of the United States (slope 1.573, noise 2.958 points) with x hidden at random or more often where it is low. Part 2 used the 133 real training cells of 20 or more pairs with x hidden in a keyed 30 percent, 20 of them predicted. In the simulated cells the flag with the wider variance had the best score (−1.1997 against −1.5498 for zero when x is hidden at random); on the real cells all ways scored between −1.5115 and −1.4986 and could not be told apart. No stratum and no price is in it.

### 5.2 Picking (report of 27 Nov, section 14)

Command `pick` of the same program. Two formulas, no draw.

```
United States capped at c pairs a year:           the information of section 3.3 with n[US, t] replaced by min( n[US, t], c )

relation between figures of single companies:     standard error with N_kept companies / standard error with N_all = √( N_all / N_kept )
```

With GDP growth held within its 5th and 95th percentile, 500 pairs a year (10.9 percent of the U.S. pairs) keep 94.1 percent of the information with a constant for each economy, and 98.1 percent with a constant for each year too. For a relation between figures of single companies every company counts the same: all 923 covered companies outside the United States with 500 of the United States give a standard error 2.04 times that of the 5,904. The report ends: "The size of the cut and the strata are the student's choices; nothing was drawn." You then planned to keep the U.S. companies processed so far (entry 390), and no cut was made.

## 6. Estimates 3 and 4: the years of a company's prices, and the spread of a business measure

Program: `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py` (run of 11:50 on 2026-11-30). Three of its functions are used again by `Ad hoc/2026-11-30 Keyed draw for the last price fetch/compare_orders.py` (run of 13:39). Note: section 2 of the options note, which speaks of three "kinds" of what a company adds: its kind 1 is estimate 1, its kind 2 is estimate 3, and its kind 3 are estimates 2 and 4.

Neither estimate ever ordered a fetch. Both were made to see what an order holds that was built by another estimate.

### 6.1 Estimate 3: volume for a price outcome

**The question.** For a relation between a company's own figures and its price, every company with a price beside its profit adds, and so does each of its years. How much do the years of one company add, when they are alike?

```
z[i,t]     = 1 if the last adjusted price of company i in calendar year t is above that of the year before, else 0        (years 2011 to 2025 with both prices)
rho_price  = the share of the variance of z that lies between companies        (the analysis of variance of section 4.2, with the company as the group)

c_price[i] = m[i] / ( 1 + ( m[i] − 1 ) · rho_price )        what the m[i] years of a company are worth, in companies with one year
volume(S)  = Σ over the companies i of S of c_price[i]

one more company adds c_price[i], whatever the set
```

m[i] is the count of section 4.1: the company's fiscal years with profit beside a listed price. The formula is that of c[i] in section 4.1 with another rho. It follows from the variance of a mean of m values of which any two have the correlation rho: σ² · (1 + (m − 1) · rho) / m, which is the variance of a mean of m / (1 + (m − 1) · rho) independent values.

**The estimates.** At the options run of 11:50, the price files on disk gave 239 training-side companies with 2,552 company-years: rho_price = 0.0596 (and 0.0793 between calendar years, when the calendar year is taken as the group).

| years of a company | worth in companies, by the price data (rho_price 0.0596) | worth in companies, by the queue's count (rho 0.5642) |
|---|---|---|
| 3 | 2.68 | 1.41 |
| 15 | 8.18 | 1.69 |
| any number, at most | 16.8 | 1.77 |

At the comparison run of 13:39, with 267 training-side companies, the share was 0.0546; the volumes of section 7.5 use that value.

**How the price outcome differs between levels.** The same run asked whether the features, and the fifths of three business measures, separate the price outcome O3 among the 239 companies. Each share between levels was set beside 2,000 random deals, in which the companies' outcomes are dealt to the companies in a random order:

| Levels of | Levels | Share of O3 between the levels | Share that 5 percent of the random deals reach or pass | Part of the random deals at or above the share |
|---|---|---|---|---|
| home economy | 41 | 0.1594 | 0.0791 | 0.0000 |
| industry division | 10 | 0.0000 | 0.0418 | 1.0000 |
| size | 5 | 0.2288 | 0.0258 | 0.0000 |
| kind | 5 | 0.1811 | 0.0440 | 0.0000 |
| listing | 2 | 0.0000 | 0.0338 | 1.0000 |
| fifths of return on assets | 6 | 0.2088 | 0.0314 | 0.0000 |
| fifths of equity against total assets | 6 | 0.0703 | 0.0317 | 0.0020 |
| fifths of free cash flow against total assets | 6 | 0.1387 | 0.0308 | 0.0000 |

Beside the queue's weights (section 4.6), this is the one place where an outcome from prices was set against levels, and the only one with business measures. It says that the shares are not chance among these 239 companies. It does not say that they hold for all served companies: the 239 were chosen by the queue.

**Assumptions.**

1. Any two years of a company are alike to the same degree, and that degree is the same for every company.
2. rho_price is measured on companies that the queue chose, not on a random part of the served companies.
3. The outcome is a direction: whether the price rose in a year.
4. m is counted from fiscal years with profit beside a listed price by the trading dates of the key, not from fetched prices.
5. The volume says how many company-years a set holds. It makes no difference between companies of equal m: a company adds the same wherever it is.

### 6.2 Estimate 4: the spread of a business measure

**The question.** How well could a straight line between a business measure and an outcome be estimated from the companies of a set?

```
r[i]   = the percentile rank of company i on the measure: the share of the served training-side companies whose median of the measure is at or below that of company i        (between 0 and 1)
SS(S)  = Σ over the companies i of S of ( r[i] − mean of r over S )²

for a line  y = α + β · r + noise  with the same noise variance σ² for every company:   variance of the estimate of β = σ² / SS(S)

one more company with rank r adds  n / ( n + 1 ) · ( r − mean of r over S )²  to SS, with n the number of companies of S before it
```

So for a straight line the companies at the two ends of a measure add most, and a company at the mean adds nothing. The programs did not compute this for single companies. They report SS(S) divided by the number of companies of S, the mean squared deviation, which says how spread the companies of a set are and not how many they are; for ranks spread evenly between 0 and 1 it is 1 / 12 = 0.0833. Section 7.5 gives it as a percent of the same number over the 8,166 served companies of section 7.1.

**The estimates.** Over all companies to fetch at the run of 11:50 the mean squared deviation was 0.0841, 0.0847 and 0.0842 for return on assets, equity against total assets and free cash flow against total assets. The measures are medians over a company's fiscal years 2010 to 2025, as in section 7.1.

**Assumptions.** A straight line in the rank; the same noise for every company; the rank is taken among the served training-side companies, so it does not depend on the size of extreme values.

## 7. Estimate 5: information over features and business measures (the keyed draw)

Program: `General tools/price_draw.py` (commands `capacity` and `build`); its head holds the definitions. Notes: the keyed-draw note and the answer of 14:36 (section 12). It changes nobody's coverage. It gives the order in which the last 568 symbols are fetched.

**In a few lines.** Unit: one company. No outcome. A company is described by its ten levels: one of each of six features and of each of four business measures. The model gives every level an effect and adds the effects up. The information of a set is how much the outcomes of its companies would tell about all effects together, in bits. A company whose levels are thin in the set adds much, a company whose levels are already full adds little. Every company still to fetch gets a chance in proportion to what it adds for each symbol it costs, and the order of the fetch is a draw with these chances.

### 7.1 The quantities

| Symbol | Definition, as computed |
|---|---|
| given | the served companies that had prices on disk when the order was built, at 13:40 on 2026-11-30: 382 |
| frame | the served companies then still to fetch that have at least one fiscal year with profit beside a listed price: 7,784. Only these get a chance |
| everyone served | the given and the frame together: 8,166 companies. 397 more served companies were still to fetch and have no such year; they stand last in the order, and with them the served companies are 8,563 |
| feature | one of six: the five of section 4.1, and the band of years: m[i] in the bands 1 to 2, 3 to 5, 6 to 10, 11 or more |
| business measure | one of four: return on assets (C14), return on equity (C15), equity against total assets (C16), free cash flow against total assets (C13 divided by C02, where C02 is above zero). For a company, the median over its fiscal years 2010 to 2025 of the yearly values in the table of company measures |
| cut points | for each business measure, the values at the 20th, 40th, 60th and 80th percent of the sorted medians of the served companies of the training side that have a value |
| level | one group of a feature, or one fifth of a business measure by its cut points, or "no value" for a company without a value (section 0.1) |
| x[i] | the row of company i: 99 positions. Position 0 is for a constant, the others are one for each level. x[i] holds a 1 at position 0 and at the positions of the company's ten levels, and 0 elsewhere |
| L | a table of 99 rows and 99 columns with 8 on the diagonal (RIDGE), 0.01 at the constant, and 0 elsewhere |
| cost[i] | the number of the company's symbols still to fetch (the tool's head and the notes write c for it) |
| u[i] | the keyed fraction of the company, a number from 0 up to 1 (section 7.4) |

**The levels.** The numbers are served companies in each level, and in brackets the given among them. The cut points come from the 6,789 served companies of the training side; 6,711, 6,722, 6,711 and 5,879 of them have a value of the four measures. The values are ratios, so that 0.05 is 5 percent.

| Feature or business measure | Levels | The levels: served companies in each (of them given) |
|---|---|---|
| home economy | 48 | US 6,678 (65); CN 350 (19); CA 311 (18); IL 122 (10); GB 112 (14); HK 78 (12); SG 65 (11); BR 37 (11); and 40 more, of which 15 hold fewer than 5 served companies and 7 hold one |
| industry division | 10 | manufacturing 2,973 (76); finance, insurance, real estate 1,924 (81); services 1,525 (50); transport and utilities 578 (45); mining 462 (26); retail trade 358 (24); wholesale trade 158 (19); construction 95 (20); no code 55 (23); farming, forestry, fishing 38 (18) |
| size | 5 | 100 million to 1 billion 2,698 (77); 1 to 10 billion 2,506 (77); 10 billion or more 1,158 (67); 10 to 100 million 1,120 (58); below 10 million 684 (103) |
| kind | 5 | all other companies 6,187 (278); other finance 981 (29); banks and lenders 769 (32); insurers 174 (20); no code 55 (23) |
| listing | 2 | current ticker 5,641 (301); ended stock only 2,525 (81) |
| band of years | 4 | 11 years or more 3,094 (127); 6 to 10 years 2,108 (147); 3 to 5 years 1,671 (74); 1 to 2 years 1,293 (34) |
| return on assets | 6 | cut points −0.3152, −0.0187, 0.0123, 0.0469; 1st fifth 1,613 (48); 2nd fifth 1,609 (79); 3rd fifth 1,604 (60); 4th fifth 1,666 (106); 5th fifth 1,662 (86); no value 12 (3) |
| return on equity | 6 | cut points −0.2771, 0.0004, 0.0787, 0.1535; 1st fifth 1,631 (50); 2nd fifth 1,637 (70); 3rd fifth 1,655 (73); 4th fifth 1,647 (98); 5th fifth 1,592 (89); no value 4 (2) |
| equity against total assets | 6 | cut points 0.0832, 0.2925, 0.4785, 0.6697; 1st fifth 1,598 (46); 2nd fifth 1,608 (82); 3rd fifth 1,646 (102); 4th fifth 1,614 (79); 5th fifth 1,688 (71); no value 12 (2) |
| free cash flow against total assets | 6 | cut points −0.2365, −0.0143, 0.0209, 0.0624; 1st fifth 1,413 (44); 2nd fifth 1,402 (76); 3rd fifth 1,451 (65); 4th fifth 1,439 (82); 5th fifth 1,467 (64); no value 994 (51) |

Together these are 98 different levels: 74 levels of the six features and 24 of the four business measures. The 382 given companies hold every one of them.

**Levels are taken one by one, not in combinations.** A draw of a set number of companies within every combination of levels is not possible with these numbers. By the numbers of levels, the five features of the price tool have 24,000 possible combinations and the six features 96,000. The 8,166 companies fall into 603 and 1,127 of them, and 287 and 574 of those hold a single company. With the four business measures the companies fall into 5,216 combinations, 4,290 of which hold a single company.

### 7.2 The model

```
y[i] = b[0] + Σ over the ten levels l of company i of b[l] + e[i]        which is   x[i]' b + e[i]

b[0]     a constant
b[l]     the effect of level l: one unknown number for each of the 98 levels
e[i]     what is the company's own:   mean 0, the same variance σ² for every company, independent from company to company, Normal

before any outcome is seen:   every b[l] is Normal with mean 0 and variance σ² / 8, independent from level to level;   b[0] has the variance σ² / 0.01
```

y stands for no outcome in particular, and no outcome enters the calculation. The model says what a set of companies could tell about the b's for any outcome that follows it.

Once the outcomes of a set S are seen, the b's have the covariance σ² · M(S)^-1, with

```
M(S) = L + Σ over the companies i of S of x[i] x[i]'
```

x[i] x[i]' is the table that holds a 1 wherever both positions hold a 1 in x[i]. So on its diagonal M(S) counts the companies of S in each level, plus 8; off the diagonal it counts the companies of S that have both levels.

### 7.3 Information, loss and leverage, and what one more company adds

```
information(S) = ( log2 det M(S) − log2 det L ) / 2                              bits
loss(S)        = mean over the 8,166 served companies j of   x[j]' M(S)^-1 x[j]
leverage of company i at the set S:     h[i](S) = x[i]' M(S)^-1 x[i]
```

- **Information** is the mutual information between b and the outcomes of S under the model: by how many bits the outcomes of S reduce the uncertainty about the constant and the 98 effects, all together. It grows when S holds more levels and holds them more evenly.
- **Loss.** σ² · x[j]' M(S)^-1 x[j] is the variance with which S lets the value x[j]' b be estimated: the value that the model gives for company j before its own noise. The loss is that variance, in units of σ², averaged over all 8,166 served companies. Lower is better. It says how well the set lets the model's value be estimated for a company like most of those that are served.
- **Leverage** is the same variance for one company at one set. It is large when the company's levels are thin in the set and small when they are already full.

What one more company adds follows from these definitions:

```
information( S with i ) − information(S) = log2( 1 + h[i](S) ) / 2
loss(S) − loss( S with i )               = ( mean over j of ( x[j]' M(S)^-1 x[i] )² ) / ( 1 + h[i](S) )
```

Shown on one company (the third example company of section 7.5) joining the 382 given: its leverage at that set is 0.3274; the information rises from 77.9506 to 78.1548 bits, by 0.20428, which is log2(1.3274) / 2; the loss falls by 0.0005023, by the direct calculation and by the formula alike. A company's leverage, and with it the bits that it adds, can only fall as the set grows.

**How this estimate is related to F.** For one feature alone and without the constant, M(S) holds only its diagonal, 8 + N[l], and the fall of the variance of a level's effect is N[l] / (N[l] + 8) of what it was: the term of F in section 4.3 with a half point of 8. A half point of 8 belongs to a weight of 1 / 9 = 0.1111; the mean of the queue's five weights was 0.1174 at 11:36 and 0.1143 at 13:24, with half points of 7.51 and 7.75, and the AI took 8. Estimate 5 differs from F in six ways: all features are in one model, so what two features share is not counted twice; every feature has the same weight; every company counts once, and its years are a feature instead of a count; four business measures are added; the logarithm of a determinant takes the place of the sum of the falls; and no outcome is used.

### 7.4 From the estimate to an order: chance and place

```
chance of company i of the frame:     p[i] = min( 1, s · ( h[i] / cost[i] )^POWER ),        POWER = 1

h[i] is taken at the set that the draw is expected to end with:     M = L + Σ over the given of x x' + Σ over the frame of p[i] · x[i] x[i]'
s is set so that the expected symbols, Σ over the frame of p[i] · cost[i], are the symbols that can still be fetched: 568
the two steps are repeated, each time going half of the way, until no chance moves by more than 0.00001

keyed fraction:     u[i] = the first 13 hexadecimal digits of SHA-256( "<seed text>|price draw of 2026-11-30|<company number>" ), read as a number and divided by 16^13
place:              u[i] / p[i]            the order of the fetch is the order of the places, the smallest first
```

- **Why the place is u / p.** A company stands before a point t of the order when its place u / p is below t, that is when u is below t · p. The keyed fractions are spread evenly between 0 and 1, so the chance of that is t · p, or 1 if t · p is above 1. So every stretch from the start is a draw in which each company's chance is in proportion to p, and a fetch that stops early is still such a draw.
- **Why the leverage is taken at the expected end.** What a company adds depends on which other companies are in. The chances are therefore worked out at the set that the draw itself is expected to give, in turns with the leverages, until they stand still: 16 rounds.
- **POWER 1** makes a company's chance proportional to its leverage for each symbol it costs. For a small leverage the bits that a company adds are close to h / (2 · ln 2), so this is close to "in proportion to the bits it adds per symbol": for the largest leverage of the frame the company adds 0.153 bits against 0.171 by that rule of thumb, for the smallest 0.016 by both.
- **The seed text** is that of the master split (`Data splits/Split register.md`), by your order (“Use the old seed text for the new draw method.”). The keyed fraction of a company is fixed by it. It is random in one sense only: it has no relation to any property of a company.
- **The stretch** takes the companies from the start as long as their symbols fit into 568 different symbols.

### 7.5 The estimates

**The chances** (state of 13:40, 568 symbols, POWER 1). They lie between 0.0033 and 0.3811, with a median of 0.0619, and add up to 514.5 expected companies. The 6,613 companies of the frame in the United States have a mean chance of 0.0603 and the 1,171 elsewhere 0.0987. Because the United States holds so many, 398.9 of the expected companies are there. The stretch of the order as written holds 522 companies, 418 of the training side and 104 of the test side. If every request is answered, 904 companies have prices at the end: 10.6 percent of the served companies.

**A symbol can be listed for two companies** (found when the loop of 2026-11-30 had ended; decision record, entry 443). In the queue of the draw, 37 symbols are each to be fetched for two companies, 74 companies in all. The chances count such a symbol once for each of the two companies, and the stretch counts it once. When the symbol is fetched for one of them, the price tool counts the file for the other too. So 5 companies that stand outside the stretch as written get prices with it, and up to 909 companies, not 904, have prices at its end; 3 of the 5 had prices when the loop of 2026-11-30 ended. These companies come into the data by another company's draw and not by their own chance. One file holds the prices of one company, so one company of such a pair carries prices that are not its own unless the tool's test by dates removes them. What that test let through is in entry 443; it is a fault of the price table and not of an estimate.

**What a single company adds.** At the set that the draw is expected to end with, the leverages of the frame's companies lie between 0.0221 and 0.2367, with a median of 0.0374. So one company adds between 0.016 and 0.153 bits, 0.026 at the median. At the 382 given alone, before the draw adds anything, the leverages lie between 0.0562 and 0.3385, which is 0.039 to 0.210 bits.

Three companies of the training side as examples. The number in brackets is the served companies in the level:

| Company number | Which | Its ten levels | Symbols to fetch | Leverage | Bits it adds | Chance |
|---|---|---|---|---|---|---|
| 1506251 | smallest leverage | US (6,678); manufacturing (2,973); 100 million to 1 billion (2,698); all other companies (6,187); current ticker (5,641); 6 to 10 years (2,108); return on assets 1st fifth (1,613); return on equity 1st fifth (1,631); equity against total assets 5th fifth (1,688); free cash flow against total assets 1st fifth (1,413) | 1 | 0.0221 | 0.016 | 0.0394 |
| 701811 | at the middle of the order by leverage | US (6,678); services (1,525); 1 to 10 billion (2,506); all other companies (6,187); ended stock only (2,525); 1 to 2 years (1,293); return on assets 5th fifth (1,662); return on equity 4th fifth (1,647); equity against total assets 4th fifth (1,614); free cash flow against total assets 4th fifth (1,439) | 1 | 0.0374 | 0.026 | 0.0668 |
| 1376986 | largest leverage | US (6,678); transport and utilities (578); 10 billion or more (1,158); all other companies (6,187); current ticker (5,641); 11 years or more (3,094); return on assets 4th fifth (1,666); return on equity no value (4); equity against total assets no value (12); free cash flow against total assets 3rd fifth (1,451) | 2 | 0.2367 | 0.153 | 0.2114 |

The third company costs two symbols, so its chance is lower than its leverage alone would give.

**The companies that this estimate rates highest are companies with a missing measure.** "No value" is a level like any other, and for three of the measures it is a rare one. The 10 companies of the frame without a value of return on assets, return on equity or equity against total assets are the 10 companies with the largest leverages: between 0.1587 and 0.2367, where no other company is above 0.1384. Their chances lie between 0.1140 and 0.3811; the mean chance of all other companies is 0.0659. The effect on the draw is small, because they are few: their chances add up to 2.44 companies, and 1 of them is in the stretch as written.

**What each order would hold, by four of the five estimates.** Each row is the 382 given companies with the stretch of 568 symbols that the order would fetch (comparison run of 13:39). Everyone served: 169.68 bits, loss 0.00762. The given alone: 77.95 bits (45.9 percent), loss 0.12374 (16.24 times). Estimates 1 and 3 are percents of all 8,563 served companies, estimates 4 and 5 of the 8,166 of section 7.1; estimate 1 holds GDP growth within its 5th and 95th percentile. F was not computed in this run.

| Order | Companies in the stretch | With the 382 given | Estimate 5: information, bits | Percent of everyone served | Loss | Times that of everyone served | Estimate 1, percent: a constant for each economy | Estimate 1, percent: a constant for each economy and each year | Estimate 3: volume, percent | Estimate 4, percent of the spread among the 8,166: return on assets | return on equity | equity against total assets | free cash flow against total assets |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| keyed draw, power 0 | 469 | 851 | 100.15 | 59.0 | 0.04748 | 6.23 | 39.8 | 43.0 | 10.6 | 99.8 | 95.1 | 92.4 | 93.8 |
| keyed draw, power 0.5 | 499 | 881 | 101.85 | 60.0 | 0.04533 | 5.95 | 41.2 | 44.7 | 10.8 | 101.0 | 96.0 | 94.4 | 94.4 |
| keyed draw, power 1 | 522 | 904 | 103.37 | 60.9 | 0.04395 | 5.77 | 41.9 | 45.2 | 10.9 | 101.1 | 95.4 | 95.0 | 94.0 |
| keyed draw, power 2 | 541 | 923 | 105.93 | 62.4 | 0.04268 | 5.60 | 44.2 | 49.4 | 10.8 | 101.8 | 94.3 | 95.5 | 93.0 |
| keyed draw, power 4 | 553 | 935 | 108.68 | 64.1 | 0.04171 | 5.48 | 46.8 | 54.5 | 10.5 | 102.7 | 96.1 | 95.4 | 93.1 |
| largest information per symbol at every step (no draw) | 556 | 938 | 112.17 | 66.1 | 0.04278 | 5.62 | 50.2 | 58.5 | 9.8 | 100.0 | 97.8 | 95.7 | 97.0 |
| the price queue as built (five features and the count of years) | 469 | 851 | 107.23 | 63.2 | 0.05995 | 7.87 | 55.2 | 66.1 | 10.3 | 98.9 | 93.9 | 85.8 | 96.0 |
| the price queue with every company counted once | 478 | 860 | 108.05 | 63.7 | 0.05840 | 7.67 | 52.2 | 63.1 | 9.3 | 97.6 | 96.0 | 87.2 | 95.4 |

"Keyed draw, power 0" is a draw with the same chance for every company. "Keyed draw, power 1" is the order in use. The estimates do not agree on which order holds most:

- by the information in bits, the order that takes the largest information at every step, which has no random element;
- by the loss, the keyed draw at power 4, and the two queues are last;
- by estimate 1, the price queue as built, which took most of its companies outside the United States;
- by estimate 3, all orders are close together, between 9.3 and 10.9 percent: the volume follows how many company-years are fetched, hardly which;
- by estimate 4, the keyed draw at power 4 for return on assets and the order without a draw for the three other measures; the two queues keep least of the spread of equity against total assets (85.8 and 87.2 percent).

**How sure the comparisons between the powers are.** The draw was repeated with 200 other seed texts, the same seed text for each power (run of 14:30). Each set is the 382 given and the stretch of 568 symbols:

| Comparison | Seed texts in which the first has more information | Mean gain, bits | Standard deviation | Smallest gain | Gain, percent | Seed texts in which the first has the lower loss | Mean fall of the loss | Standard deviation | Smallest fall | Fall, percent |
|---|---|---|---|---|---|---|---|---|---|---|
| power 1 against power 0 | 200 of 200 | 3.48 | 0.44 | 2.66 | 3.5 | 200 of 200 | 0.00368 | 0.00064 | 0.00244 | 7.7 |
| power 2 against power 1 | 200 of 200 | 2.47 | 0.28 | 1.58 | 2.4 | 200 of 200 | 0.00157 | 0.00031 | 0.00087 | 3.6 |
| power 2 against power 0 | 200 of 200 | 5.95 | 0.49 | 4.85 | 6.0 | 200 of 200 | 0.00525 | 0.00073 | 0.00367 | 11.0 |

No seed text went the other way. With none of 200 doing so, the share of all seed texts that would is below 1.49 percent with 95 percent confidence (100 · (1 − 0.05^(1/200)); the table of the run rounds it to 1.5). A single draw at power 1 lies between 102.67 and 104.00 bits in 95 of 100 cases, at power 2 between 105.31 and 106.38. This confidence is about the luck of the draw inside the model. It says nothing about whether the model is the right one.

**Other yardsticks.** The same stretches (50 seed texts) were measured again with a ridge of 2, with a ridge of 32, with the measures cut into tenths, and with the six features alone. Under each of the four, the order of the powers 0, 1 and 2 held in 50 of 50 seed texts, for the information and for the loss. The sizes did not hold: the share of everyone's information that the power 1 draw keeps was between 50.6 and 69.8 percent, against 60.9 with the tool's own yardstick. A percent of information kept is a property of the yardstick as much as of the draw.

**The 382 given companies are not like a random set.** 200 sets of 382 companies were taken from all 8,166 with the same chance for each company:

| Set | Information, bits | Loss | Random sets with at least this information | Random sets with a loss at least this high |
|---|---|---|---|---|
| the companies given at 13:40 on 2026-11-30 | 77.95 | 0.12374 | 0 | 0 |
| random sets of the same number from all served companies: mean | 61.53 | 0.09928 |  |  |
| random sets: standard deviation | 0.67 | 0.00130 |  |  |
| random sets: largest information, and largest loss | 63.25 | 0.10389 |  |  |

The given companies are spread over rare levels far more than a random set, and they leave the common levels thin. The distance between the shares of the levels among the given and among all 8,166 (half the sum of the absolute differences of the shares: 0 for the same shares, 1 for no level in common) is 0.648 for the home economy, where the 200 random sets have a mean of 0.050 and a largest value of 0.083. For nine of the ten features and business measures the distance lies above the largest of the random sets; for free cash flow against total assets it lies just inside (0.077 against a largest of 0.078). The given are 42 percent of the 904 companies that have prices at the end, and they were not drawn.

### 7.6 Where each term comes from

| Term | File and column | Function of `General tools/price_draw.py` |
|---|---|---|
| covered and served companies, prices on disk, symbols still to fetch, the five features, m[i], the side | the price tool's own view of the files on disk (section 4.5) | frame_and_given, through the price tool's functions covered_companies, files_on_disk and units_of |
| band of years | from m[i] | year_band |
| business measures | `Processed data/Tables of measures/company measures by fiscal year.tsv`, columns company_number, fiscal_year_end, C14_return_on_assets, C15_return_on_equity, C16_equity_against_total_assets, C13_free_cash_flow, C02_total_assets | medians_of_the_measures |
| cut points, fifths | computed from the medians of the served companies of the training side | cut_points, fifth_of, prepared |
| levels, positions, rows | computed | levels_of, positions, row_of |
| L, M, its inverse and the logarithm of its determinant | computed | ridge_matrix, add_rows, invert |
| information, loss, leverage | computed | information_and_loss, leverage |
| chance | computed | chances, scale_for |
| seed text | `Data splits/Split register.md`, the line of the split named master | seed_text_of_the_master_split |
| keyed fraction, place, stretch | computed | keyed_fraction, order_of, stretch |
| the order as written at 13:40 | `Processed data/Price collection/price queue of the keyed draw.tsv`, columns chance_at_the_symbols_planned, keyed_fraction, place_in_the_draw_keyed_fraction_divided_by_chance, in_the_stretch_planned; a copy is in git in the folder of the keyed-draw note | command build |

### 7.7 Assumptions

1. **The effects of the levels add up.** What only a combination of levels tells is not in the model.
2. **One outcome value for each company, with the same noise for every company.** A company's years enter as a feature, the band of years, and not as more observations. Estimate 3 counts them in the other way.
3. **Every level's effect has the same variance before any data, σ² / 8,** whether the level is a home economy or a fifth of return on equity. The 8 comes from the mean weight of estimate 2 (section 7.3); nothing was fitted for this estimate.
4. **Normal distributions** for the noise and for the effects. Only with them is the information of section 7.3 a mutual information.
5. **"No value" is a level like any other.** It makes the companies with a missing measure the ones that add most by this estimate (section 7.5).
6. **The fifths of a measure have no order in the model.** The 1st fifth is no nearer to the 2nd than to the 5th. A straight line on the measure is the subject of estimate 4.
7. **No outcome is used,** so the estimate cannot know which features or measures matter for prices. The one piece of evidence that they separate a price outcome is the table of section 6.1, from 239 companies that the queue chose.
8. **The given companies count as certain,** and the chances are worked out at the expected end. The stretch has a fixed number of symbols, so a company's chance to be in it is close to the stated chance, not equal to it. A company that shares its symbol with another company has a higher chance to end with prices than its stated chance (section 7.5).
9. **The home economy is an address or a currency** (section 3.9, point 5), and the measures are medians of the table of measures as it stands; open rulings on measures can change them.
10. **Information and loss are not accuracy.** They are exact only for the model of section 7.2. No model of prices has been fitted, so the AI can give no confidence that more of this information makes a model of prices more accurate.

## 8. The quantities side by side

| Quantity | Formula | Unit | Larger means | It is not |
|---|---|---|---|---|
| Information on a slope, I (estimate 1) | Σ w · (x − xbar)² | 1 / (points per unit of x)² | the slope could be estimated more precisely | a measure of fit or of prediction accuracy |
| Standard error of the slope | 1 / √I | points of p per unit of x | less precise | |
| Share of the information kept | 100 · I(S) / I(all) | percent | the set loses less precision on the slope | a share of accuracy |
| Gain from one more pair | d² · V1 / (T2 · n + V1)² | information per pair | a further company of that cell adds more | |
| Expected gain in log10 likelihood, G | ½ · log10(1 + b² · var(x) / σ²) | log10 units for each cell | knowing the measure raises the likelihood more; it is the mutual information under the model | measured on held-out data: it is computed from the fitted line |
| Share of variance between levels | T2_d / (T2_d + V_d) | between 0 and 1 | the feature's levels differ more in the outcome | an effect of a single level |
| F (estimate 2) | Σ w_d · N / (N + h_d) | units of the outcome's variance, summed over levels | the levels of the features are filled further | accuracy; nor comparable between two sets of weights |
| Mean log10 predictive density (section 5.1 only) | mean of log10 Normal density | log10 units for each cell | predictions are sharper and better calibrated | used for any stratum or tier |
| Volume for a price outcome (estimate 3) | Σ m / (1 + (m − 1) · rho_price) | companies with one year | the set holds more independent company-years | a statement on which companies add most |
| Spread of a business measure (estimate 4) | Σ (r − mean of r)², reported divided by the number of companies of the set | squared rank | a line on that measure could be estimated more precisely | a count: as reported it does not grow with more companies |
| Information in bits (estimate 5) | (log2 det M(S) − log2 det L) / 2 | bits | the effects of the 98 levels could be estimated more tightly, all together | accuracy; nor the same number under another ridge or with other levels |
| Loss | mean of x' M(S)^-1 x over the served companies | units of the noise variance | less precise: the model's value for a company like most served ones is estimated less tightly | a prediction error measured on data |
| Leverage | x' M(S)^-1 x | units of the noise variance | the company's levels are thinner in the set, and it adds more | |
| Chance | min(1, s · (h / cost)^POWER) | between 0 and 1 | the company is more likely to stand early in the order | a share of the information |

## 9. What is random or keyed, and what was never drawn

| Item | What it is | Who decided |
|---|---|---|
| The master split | each company's side by the ascending SHA-256 hash of the seed text, the split's name, the stratum and the unit; strata are the 11 industry divisions; one in five of each stratum to the test side | you (entries 33, 126, 127, 143, 153); made by the AI (entry 157) |
| Four samples of reports for the tests of the text-search methods (2026-11-26) | 36 reports each, 4 from each of 9 strata (three groups of length by three of layout), by a SHA-256 hash of a key text and the company number: the development reports (entry 269), the fresh reports of the first test (entry 280), of the second (entry 291) and of the third (entry 300). The tables of results in `Ad hoc/2026-11-26 Search methods/` are by method, statement item and kind of failure; the AI found none by stratum | the tests were your orders (entries 261, 279, 288, 299); the strata and the draw were the AI's |
| Ties in the queue; the comparison order | a keyed hash of the company number | the AI |
| Simulated cells; hidden values (section 5.1) | a seeded generator; a keyed hash of economy and year | the AI |
| The keyed draw of the price fetch (2026-11-30 13:40; section 7.4) | a draw of companies with a chance for each; the place is the keyed fraction divided by the chance; the key is the seed text of the master split, the name of the draw and the company number | a random element and the seed text: you (entries 431 and 433); the chances, the features, the measures, the ridge and the power: the AI |
| Random deals of the price outcome (section 6.1); example orders of the options note | a seeded generator; a keyed hash with a key text of that note | the AI |
| Other seed texts and random sets (section 7.5) | 30 seed texts in the comparison of 13:39, 200 in the run of 14:30; 200 sets of 382 companies by a keyed hash | the AI |

Designed or named, and never run:

- **A capped list of U.S. companies** (report of the scope folder, section 5): "drawn by the keyed order within strata of industry division, size and listing state". Proposed as an option. Not drawn.
- **A draw within strata of industry and size** (report of 27 Nov, section 14): named as losing less than a draw by chance "where the strata differ; by how much is not computed". Not drawn.
- **The sample for the correctness check** (stage 11 of `Data collection pipeline.md`): strata from what is known before any check, allocation in proportion to the square root of the values, a keyed draw. The program exists; nothing is drawn; the choices are yours.
- **A learning curve on the training side** (the AI's recap in chat of 08:30 on 2026-11-30): the first k companies of the queue against k random ones, each scored by the log10 likelihood of a fitted model. Named as an option. Not started. Of everything in the project it is the nearest to the procedure you remembered at 10:28, and it would measure what the estimates only assume.
- **The orders P1 to P3 of the options note:** computed as orders to compare, and used for no fetch.

## 10. Limits that hold now

1. **The tiers of section 3 are those of 2026-11-27.** On 2026-11-30 the tier rule was widened (entry 413) and 27 economies came into tiers B and C. The shares of section 3.6 were not computed again. Adding cells cannot lower the information, so the tiers A to C as widened keep at least the shares shown for "tiers A to C"; by how much more is not computed.
2. **No estimate uses a relation between a company's own figures and its price.** Estimates 1, 2 and 5 are about groups: economies and years, or levels. Estimate 3 counts the company-years that such a relation could use, and estimate 4 is about a line on one measure; neither models the relation.
3. **The price outcome entered the queue's weights on companies that the queue itself chose,** and its shares moved as companies came in (section 4.6).
4. **The company table behind the features is of 2026-11-27 13:21.**
5. **T2 by a slightly uneven estimator** (section 3.5); **O2 without the test on the currency** (section 4.1).
6. **An earlier statement of the AI was too wide.** Entry 382 of the decision record says of the work of section 3 that "no model was built". The report of the same entry sets up the statistical model of section 3.2. What was not built is a model of the project that predicts profit or price.
7. **Another was too wide.** Section 14 of the report of 27 Nov says "No relation with a price was tested". That holds for the prices of single companies. The first look of the same morning (row E1) had related the return of the whole U.S. market by quarter to U.S. measures.
8. **A third was too strong.** The words "a best set" in section 5 of `Data collection pipeline.md` (section 4.3 here).
9. **None of the five estimates was tested against the accuracy of a prediction.** Each says how tightly something could be estimated if its model held.
10. **The estimates do not agree** on which order of the fetch holds most (section 7.5), and a percent of one is not a percent of another.
11. **The companies with prices are two parts made in different ways:** 382 picked by the queue of section 4 (under four builds of it, by the times in the fetch log; the answer of 14:36, section 2), and those drawn since 13:40. The first part is far from a random set (section 7.5) and stays in the data.
12. **Estimate 5 rates companies with a missing measure highest** (section 7.5).
13. **The numbers of sections 6 and 7 describe the moments of their runs** (11:50, 13:39, 13:40 and 14:30 on 2026-11-30). Every batch fetched since moves the state.
14. **In the price table one price file can give rows to two companies** (decision record, entry 443). It is named here because every estimate counts such a company as a company with prices. Which rows are another company's prices was worked out in `Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md` (entry 445: 9 companies, and 102 covered companies that the provider cannot serve with their own prices); the student then chose the rule that only a company's own row counts (entry 446), and the price table built at 17:41 on 2026-11-30 no longer holds those rows (entry 447). The price tool, and with it every count of companies with prices in this document, still uses the earlier test.

## 11. What you ordered, permitted or decided, and what the AI chose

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
| 409 (2026-11-30) | “Yes, continue” | the price loop goes on in December; superseded by entry 431 |
| 413 (2026-11-30) | “Yes, widen” | the IMF's yearly debt series may stand in for the BIS's in tiers B and C |
| 427 (2026-11-30, at 11:02) | “I want to see how the pipeline selects companies and whether it selects based on business or company measures to maximize the information gained from having that company or business information in the data to be used during analysis.” | the question behind the options note and estimates 3 and 4 |
| 429 (2026-11-30, at 11:14) | “Yes, draft options” | the order for the options note |
| 431 (2026-11-30, at 12:16) | “I want to restrict company or business information collection further to the information that can be collected by running the data collection pipeline for one eight-hour stretch tomorrow, Dec. 01, 2026. Given the plausible number of companies for which data could be collected, optimize the company data collection order to preserve as much variance across strata and measures. My presumption is that randomization and maximization of variance will reduce the loss in accuracy from reducing the number of companies whose data is analyzed for this final project.” | the order behind estimate 5 and the keyed draw |
| 433 (2026-11-30, at 13:23) | “Use the old seed text for the new draw method.” | decision on the seed text |
| 433 (2026-11-30, at 13:23) | “I permit you to skip checking my presumption that "randomization and maximization of variance will reduce the loss in accuracy from reducing the number of companies whose data is analyzed for this final project" based on currently known information and information you gather as you work.” | permission; the presumption is not tested on outcomes |
| 439 (2026-11-30, at 14:26) | “Will the new selection methods increase information gain despite the limitations and existing biases of the collected fully processed data?” and “How did you quantify the information a power 1 versus power 2 keyed draw would retain?” | the questions behind the repeated draws of section 7.5 |
| 441 (2026-11-30, at 15:13) | “What is a "level" as used in your response and in these documents?” | the question behind section 0.1 |
| 441 (2026-11-30, at 15:13) | “Update the description of the models behind information estimates. If you created another description or another helper file has a more complete and truthful explanation of how the information gained from collecting data about a company was calculated, update that helper file instead and consolidate explanations of how information gain was estimated.” | the order for this version |

Chosen by the AI and not ruled by you:

- **Estimate 1:** the outcome (profit rose), GDP growth as the measure, the line with a constant for each economy, the estimator of T2 and its floor of 20 pairs.
- **Estimate 2:** the outcomes (profit above zero; profit rose; price rose), the five features and their groups, the mean of the shares as the weight, rho, the effective count, the function F, the greedy order, the threshold of 200 companies for O3 and of 3 periods for an outcome.
- **Estimates 3 and 4:** the yearly direction of the price as the outcome behind rho_price, the percentile rank, the three business measures of the options note.
- **Estimate 5:** the six features and the four business measures, their medians over 2010 to 2025, the fifths and "no value" as a level, the ridge of 8 and of 0.01 for the constant, the power of 1, the chances worked out at the expected end, the place as the keyed fraction divided by the chance.

## 12. Files

| File | What it holds |
|---|---|
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md` | sections 5, 13 and 14: model 1 and the two short calculations |
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` | model 1; its top comment has the equations |
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/missing_data_and_pick.py` | sections 5.1 and 5.2 |
| `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/check_report_numbers.py` | recomputes the report's numbers |
| `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md` | section 2.3: the first looks; sections 4 and 5: ways of narrowing |
| `General tools/price_collection.py` | model 2; its top comment has the equations |
| `Data collection pipeline.md` | section 5: the queue in words; section 6: the steps of the price fetch, a short list of the five estimates, and who decided what |
| `Processed data/Price collection/feature weights.tsv` | the queue's weights as last measured |
| `Processed data/Price collection/queue - what a stretch from the start holds.tsv` | the queue against a keyed random order |
| `Checks/check_price_queue.py` | recounts the queue without loading the tool |
| `Collection coverage.md` | the tier rule and the coverage in force |
| `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/note (written by the AI, 2026-11-30).md` | the options note: what a covered company can add, options on coverage and on the order of the fetch; estimates 3 and 4 in its section 2 |
| `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py` | the program of that note, with its printed output of 11:50 and nine tables |
| `General tools/price_draw.py` | estimate 5 and the keyed draw; its head has the definitions. `General tools/test_price_draw.py` holds its tests |
| `Ad hoc/2026-11-30 Keyed draw for the last price fetch/note (written by the AI, 2026-11-30).md` | the keyed-draw note: what can still be fetched, how the order is made, what each order keeps, why the power is 1, the steps of the run of 2026-12-01 |
| `Ad hoc/2026-11-30 Keyed draw for the last price fetch/compare_orders.py` | the comparison of orders, with its printed output of 13:39 and two tables |
| `Ad hoc/2026-11-30 Keyed draw for the last price fetch/answer on how the spread was measured (written by the AI, 2026-11-30).md` | the answer of 14:36: a check of four statements of the student, the repeated draws, the other yardsticks, the given companies against random sets |
| `Ad hoc/2026-11-30 Keyed draw for the last price fetch/repeated_draws_and_other_measures.py` | the program of that answer, with its printed output of 14:30 and five tables |
| `AI use and decision record.md` | entries 372, 379, 382, 385, 387, 388, 390, 394, 396, 397, 404, 409, 410, 413, 423 to 435 and 439 to 443; the work for the first version is entered as 424 to 426, the work for this version as 442, and what was found when the loop of 2026-11-30 had ended as 443 |

In this folder: this description; `check_description_numbers.py` and the printed output of its runs of the afternoon of 2026-11-30; the copies of the queue's two tables as they stood at 10:02 and of its weights as they stood at 13:24; `count_price_outcome_by_home_economy.py`; four printed outputs of the morning of 2026-11-30; the copy of the AI's recap in chat of 08:30.

**One explanation, and where the shorter ones are.** This document is the full explanation of all five estimates. The options note, the keyed-draw note and the answer of 14:36 keep the text of their hour and each has a check of its own; a line at the head of each points here. `Data collection pipeline.md` holds the short list (its section 6.2) and the steps of the fetch.

## 13. How to repeat and check

From the folder of the variant, with the project's Python:

```
"Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py"
"Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py" --plant-error "T2 and its root"
"Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py" --plant-error-in-rows
"Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py" --print-rows
"Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/check_report_numbers.py"
```

The first prints one line for each number of this description with the value stated, the value computed and "pass" or "FAIL". The second shows that a wrong stated value is caught, the third that a changed row of a table is caught. The fourth prints the rows of the tables that the check builds from the programs' tables and from the state of 13:40. The check needs the downloaded and processed data, which are not in git. It reads the copies of the queue's tables in this folder, and says in a line of its own whether the two tables of 10:02 in `Processed data/Price collection/` still equal their copies; they differ since the price loop has re-ordered the queue. For section 7 it puts the state of 13:40 on 2026-11-30 together again from the copy of the queue of the keyed draw; it refuses if that is no longer possible from the files on disk.

## Reference

Nemhauser, G. L., Wolsey, L. A., & Fisher, M. L. (1978). An analysis of approximations for maximizing submodular set functions—I. *Mathematical Programming, 14*, 265–294. [https://doi.org/10.1007/BF01588971](https://doi.org/10.1007/BF01588971)

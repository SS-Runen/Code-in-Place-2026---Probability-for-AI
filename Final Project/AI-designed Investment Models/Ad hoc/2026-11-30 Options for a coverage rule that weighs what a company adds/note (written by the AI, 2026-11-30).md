# Options for a rule on coverage that weighs what a company adds

**Written by the AI (Claude Fable 5.2) on 2026-11-30. A draft for the student to decide on. Nothing in the pipeline was changed: the coverage table, the price queue and the running price loop are as they were, no company was removed, and nothing was drawn for the pipeline.**

**Added in the afternoon of 2026-11-30 (decision record, entry 441).** The one full explanation of how the AI estimated what a company adds is now `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`; its section 0.1 fixes one meaning for each word. This note keeps its text of the morning. Read with it: this note's kinds 1, 2 and 3 are that document's estimate 1, estimate 3, and estimates 2 and 4. "Economy levels free" means a constant for each economy in the line of estimate 1, and "economy and year levels free" a constant for each economy and each year. Everywhere else in this note a level is one group of a feature or one fifth of a business measure. The "percentile score" of this note is called a percentile rank there, because the student's rule keeps "score" for a log10 likelihood.

The student's order is entry 429 of `AI use and decision record.md`: “Yes, draft options”, the answer to the AI's question "Do you want options for a coverage rule that weighs what a company adds?". It follows the student's question of entry 427, whether the pipeline “selects based on business or company measures to maximize the information gained from having that company or business information in the data to be used during analysis.”

Every number below was printed by `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py` in its run of 11:50 on 2026-11-30, or is recomputed by the check beside it. The run stands between two batches of the price loop (11:33 and 12:36): 356 price files were on disk. Where a number uses an outcome (profit, price), it uses the training side only (decision record, entry 144).

## 0. In short

1. **Where a rule on coverage can still save something.** For the 16,171 covered companies the company data are processed already (profit, the other items, the tables of measures). A stricter rule would only take data away that are on disk. The scarce resource is the price fetch: 8,563 covered companies have a symbol that a provider serves, 344 of them have prices on disk, and the other 8,219 need 9,975 symbols. That is 20 months at the first provider's 500 symbols a month, or about 8 with the second provider too. So "which companies" is, in practice, the question "which companies get a price first, and how far does the fetch go".
2. **What a company adds depends on the relation one wants to estimate.** For a relation with an economy measure, a company adds through the fiscal years it gives to its home economy: one more pair of fiscal years in a cell of 5 pairs adds about 250 times what it adds in a cell of 4,500, the size of a United States cell. For a relation between a company's own figures and its price, every company with a price beside its profit adds, and its years add: by the price files on disk a company with 15 years is worth 8.18 companies with one year, not the 1.69 that the queue's count gives. These two pull in opposite directions: an order that spreads over home economies takes mostly companies outside the United States, and its companies have fewer years (a mean of 5.69 in the next 500 symbols of option P1, against 8.30 over all companies to fetch).
3. **What the queue does now.** It weighs the spread over five company features and a small count of years; it uses no business measure. Its next 500 symbols hold 407 companies in 40 home economies, 86 percent of them outside the United States (16 percent of all companies to fetch are). With the 344 companies that have prices now, they carry 51.5 percent of the information on a slope on an economy measure and 9.1 percent of the volume for a price outcome. A random order of the same length gives 34.5 and 9.4. So the order matters much for the first kind and little for the second.
4. **Two things found in the queue as built.** Within a group of companies with equal features it takes the companies with the most years first, which is a pick, not a draw: 18.7 percent of the companies in its next 500 symbols are ended listings, against 31.8 percent of all companies to fetch. And its count of years (at most 1.77 companies for any number of years) comes from the yearly sign of profit, not from prices.
5. **Do business measures help to choose?** They separate the outcomes: among the 239 training-side companies with prices on disk, the fifths of return on assets hold 0.2088 of the variance of the price outcome and those of free cash flow against total assets 0.1387, both far above what random deals give, and about as much as the queue's strongest features (size 0.2288, kind 0.1811). But the queue's order already spreads the companies almost evenly over these fifths, and making the spread even on purpose changes the other numbers very little. A larger gain would need more companies from the lowest and highest fifths, which rests on assumptions that the prices on disk cannot test yet.
6. **The options** are in sections 4 to 6. The AI's recommendation (section 7): keep the covered list and add a table that marks what each company can add (option A1); in the price queue count every company once, so that within a group the order is a draw by a keyed hash (option P1); decide separately how far the fetch goes (section 6). The choice is the student's.

## 1. How this was made

- **Program:** `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py`, command `run`. It loads `General tools/price_collection.py` (the queue's own functions), the tier program `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` and through it the scope program of 2026-11-27, by their paths. It reads tables and price files and changes none of them. It writes nine tables into its own folder.
- **Run:** started at 11:50 and ended at 11:51 on 2026-11-30; printed output in `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/run of 2026-11-30 11.50 (output of the program).txt`. The queue's weights were those of the table that the price loop wrote at 11:36, the first with the price outcome in it; a copy stands beside the note. Earlier runs of the same day are kept in subfolders whose names say why they are superseded.
- **State of the data at the run:** 16,171 covered companies; 356 price files; 8,563 covered companies with a symbol that a provider serves for their trading dates ("served" below): 344 with prices on disk and 8,219 to fetch. 102 more have a symbol only outside the provider's list and 149 have a listed symbol and no prices of their own.
- **Check:** `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/check_note_numbers.py` builds every table row of this note from the run's tables, reads the other numbers from the run's printed lines, and recomputes with its own lines what does not depend on the price files of the moment.
- **Words used here.** A *stretch* is the companies from the start of an order whose symbols fit into a number of symbols. *Years* of a company are its fiscal years with a profit figure and a listed price, by the trading dates of the symbol key (not by fetched prices). A *group* is the set of companies with the same levels of the queue's five features (home economy, industry division, size, kind, listing) and the same number of symbols still to fetch. O1 is the share of a company's fiscal years with a profit above zero, O2 the share of pairs of fiscal years in which profit rose, O3 the share of calendar years in which the adjusted year-end price rose.

## 2. What a company adds: three kinds, and how each is measured

**Kind 1: to a relation between an economy measure and a company outcome.** The measure is the information on a slope of the tier analysis of 2026-11-27 (equations and assumptions: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 3). A cell is a home economy in a calendar year; n is its number of training-side pairs of fiscal years; x is GDP growth.

```
I(S) = sum over the cells of S of  w * (x - mean of x in the economy)^2,   w = 1 / (T2 + V1 / n)
one more pair in a cell adds  (x - mean)^2 * V1 / (T2 * n + V1)^2
```

In this run T2 = 8.426 and V1 = 2498.3. A pair in a cell of 5 pairs adds about 250 times what a pair adds in a cell of 4,500 pairs. The United States has 6,946 of the 8,563 served companies (81 percent). So for this kind a company from a small home economy adds far more than one more company of the United States. The numbers below hold GDP growth within its 5th and 95th percentile (-3.47 and 8.26), so that single extreme years do not carry the result; they are given with the economy levels free, and with the economy and year levels free.

**Kind 2: to a relation between a company's own figures and its price.** It needs a price beside the profit: a served symbol and at least one year. Every such company adds, and more years add more. How much more depends on how alike the years of one company are. With rho the share of the variance of a yearly 0 or 1 that lies between companies, m years are worth

```
c = m / (1 + (m - 1) * rho)   companies with one year
```

The queue uses rho = 0.5642, measured on the yearly 0 or 1 "profit above zero". For the yearly 0 or 1 "price rose", the price files on disk give 0.0596 between companies and 0.0793 between calendar years (239 training-side companies, 2,552 company-years; for the yearly change of the logarithm of the price 0.0614 and 0.0316). A company's years of price changes are much less alike than its years of profit sign:

| years of a company | worth in companies, by the price data (rho 0.0596) | worth in companies, by the queue (rho 0.5642) |
|---|---|---|
| 3 | 2.68 | 1.41 |
| 15 | 8.18 | 1.69 |
| any number, at most | 16.8 | 1.77 |

"Volume for a price outcome" below is the sum of c with rho 0.0596, as a percent of the sum over all served companies (44,347). The 344 companies with prices now have 1,931 of it (4.4 percent), and 3,009 of the 71,231 years (4.2 percent). They carry 24.0 and 28.1 percent of the information of kind 1 of all served companies, which fits how they were chosen: by the queue, for their spread over its features, the home economy among them.

**Kind 3: to the spread over groups and over business measures.** The queue's function F rewards a spread over the levels of its five features (description of 2026-11-30, section 4). New here: three business measures, each as the median over a company's fiscal years 2010 to 2025: return on assets, equity against total assets, free cash flow against total assets. Each is cut into fifths at the values of the served training-side companies, and each company gets a percentile score between 0 and 1. The information on a straight-line relation between a measure and an outcome grows with the sum of the squared deviations of that score, if every company has the same noise. A score spread evenly between 0 and 1 has a mean squared deviation of 0.0833.

## 3. What each covered company can add

| an operating business | two fiscal years of profit in a row | a served symbol and a year (profit beside a listed price) | companies | training side | test side | with all six other items in tagged facts | outside the United States |
|---|---|---|---|---|---|---|---|
| yes | yes | yes | 7,504 | 5,944 | 1,560 | 6,844 | 1,399 |
| yes | yes | no | 6,188 | 5,002 | 1,186 | 4,591 | 1,139 |
| yes | no | yes | 59 | 55 | 4 | 18 | 9 |
| yes | no | no | 1,164 | 918 | 246 | 93 | 254 |
| no | yes | yes | 344 | 269 | 75 | 131 | 67 |
| no | yes | no | 488 | 393 | 95 | 66 | 69 |
| no | no | yes | 259 | 211 | 48 | 2 | 13 |
| no | no | no | 165 | 132 | 33 | 3 | 18 |

- "No operating business" means a shell company formed to buy a business, or a commodity pool or trust holding one asset: 1,256 covered companies. Their profit is not that of a business, and the price of such a trust follows its asset.
- "Two fiscal years of profit in a row" (in the same currency) is what a change of profit needs: 14,524 covered companies have it, 1,647 do not.
- 13,692 covered companies are an operating business with two fiscal years in a row. The other 2,479 are not (424 of them fail both tests): 927 of the 2,479 were read from report text, 869 have a symbol in the key, 780 are served, and their symbols still to fetch are 1,043.
- The rule in force looks at none of these three marks (`Collection coverage.md`, section 5, point 8).

## 4. Options on who is covered

| set | companies | home economies | no operating business | training pairs in cells with GDP growth | information of kind 1, percent of the widest set, economy levels free | the same, economy and year levels free | percent of the covered set, economy levels free | the same, economy and year levels free |
|---|---|---|---|---|---|---|---|---|
| every company with a home economy and profit by fiscal year (no rule on tiers) | 15,304 | 71 | 1,259 | 81,194 | 100.0 | 100.0 | 101.7 | 104.2 |
| the rule in force | 16,171 | 64 | 1,256 | 81,063 | 98.3 | 95.9 | 100.0 | 100.0 |
| covered and an operating business | 14,915 | 64 | 0 | 78,062 | 96.4 | 93.4 | 98.1 | 97.4 |
| covered and two fiscal years of profit in a row | 14,524 | 63 | 832 | 81,063 | 98.3 | 95.9 | 100.0 | 100.0 |
| covered, an operating business and two fiscal years of profit in a row | 13,692 | 63 | 0 | 78,062 | 96.4 | 93.4 | 98.1 | 97.4 |
| covered and 5 or more fiscal years of profit | 10,123 | 54 | 344 | 74,117 | 93.1 | 87.6 | 94.7 | 91.3 |
| covered and a symbol that a provider serves | 8,563 | 49 | 623 | 56,248 | 79.2 | 71.9 | 80.6 | 74.9 |

**A0. Keep the rule in force.** 16,171 companies. Nothing changes.

**A1. Keep the list and add a table of marks.** One new table beside the coverage table with the three marks of section 3 for every covered company (and, if wanted, the number of years and of other items). Every analysis then names the set it uses, and the price queue can use the marks (section 5). No data are lost and the covered list stays fixed. In the programs: a new command in `General tools/collection_coverage.py` (or a small tool of its own) that writes the table from the coverage table, the company table and the profit table; a check; a paragraph in `Collection coverage.md`.

**A2. Narrow the list to operating businesses with two fiscal years in a row.** 13,692 companies; 2,479 leave. The information of kind 1 falls to 98.1 and 97.4 percent of the covered set, all of it from the companies that are no operating business. Nothing is saved on the profit side, where the data exist; on the price side 1,043 symbols are freed, which is 2.1 months' worth at 500 symbols a month. In the programs: two more conditions in the function `company_covered`, the option `--covered-set-may-change`, and the item values, the tables of measures and the price queue built anew for the smaller list. The risk: data that are on disk and could serve a later question (for example about companies with a single report) leave the tables.

**A3. Widen the list.** 5,146 of the 21,317 companies of the list are outside coverage:

| reason in the coverage table | companies | with a fiscal year of profit in the profit table | with two in a row | with a symbol in the key | with a current ticker | with a year (profit beside a listed price) | no operating business | home economies with the most companies |
|---|---|---|---|---|---|---|---|---|
| no home economy | 2,966 | 262 | 214 | 326 | 235 | 173 | 111 | none |
| tagged facts, no profit by fiscal year | 1,378 | 0 | 0 | 407 | 329 | 0 | 413 | US 1199, CN 65, CA 45, HK 13, GB 9, IL 5, SG 5, IE 4 |
| report text, waiting for an agent read | 722 | 0 | 0 | 49 | 5 | 0 | 0 | US 542, CA 60, CN 43, HK 11, IL 8, GB 7, NL 5, AU 4 |
| home economy in tier E | 56 | 53 | 51 | 30 | 23 | 29 | 2 | TW 38, PR 14, VI 2, JG 1, GU 1 |
| statement files only, no profit figure | 10 | 0 | 0 | 2 | 1 | 0 | 0 | US 7, CA 1, MX 1, CN 1 |
| report text read by an agent, no profit figure | 7 | 0 | 0 | 1 | 1 | 0 | 0 | US 3, CA 3, JP 1 |
| home economy in tier D | 7 | 7 | 7 | 4 | 3 | 2 | 1 | MO 5, ME 1, AM 1 |

Little would be gained. The 722 companies that wait for an agent read would each cost a read, and only 49 of them have a symbol in the key, so they add almost nothing of kind 2. For kind 1 they add nothing as it is measured here, because the measure reads pairs of fiscal years from the profit table of tagged facts, where these companies have no row; and of the 927 covered companies that were read from report text, 826 have one row in the table of measures from report text and 101 have more than one, so most reads give no pair either. The 1,378 with tagged facts and no profit by fiscal year have 407 symbols, but no profit figure to set beside a price; why they have none was not looked into here. Of the 2,966 without a home economy, 173 have a year; they could serve relations of kind 2, which need no home economy, and no relation with an economy measure. Taiwan (38) and Puerto Rico (14) are the student's open ruling on tiers.

## 5. Options on which companies get a price first

Each order below is for the 8,219 companies still to fetch, with the 344 that have prices taken as given. The first table is the next 500 symbols (one month at the first provider's free plan), the second the next 2,500 (five months). The rows P0 to P3 are the options; the rows below them are contrasts that show what moves the numbers. All companies to fetch: 8,219 in 41 home economies, 1,338 outside the United States, 31.8 percent ended listings, 69.1 percent with 5 or more years (mean 8.30), 68,222 years, mean O1 0.514, and 1,134 with more than one symbol to fetch.

Next 500 symbols:

| order | companies | home economies (with 5 or more companies) | outside the United States | ended listings, percent | with 5 or more years, percent | years in the stretch | with the 344: information of kind 1, percent of all served, economy levels free | the same, economy and year levels free | with the 344: volume for a price outcome, percent of all served | F, percent of all to fetch | mean O1 of its training companies |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0 the queue as built | 407 | 40 (22) | 348 | 18.7 | 72.5 | 3,277 | 51.5 | 63.1 | 9.1 | 90.6 | 0.524 |
| P1 every company counted once | 415 | 40 (22) | 359 | 28.0 | 54.2 | 2,363 | 47.6 | 58.0 | 8.1 | 90.1 | 0.515 |
| P2 P1 and fifths of three business measures (measured weights) | 413 | 40 (22) | 354 | 25.4 | 54.7 | 2,418 | 47.7 | 58.5 | 8.2 | 89.8 | 0.498 |
| P2 with each measure at the mean of the five weights | 414 | 40 (22) | 355 | 25.1 | 54.6 | 2,426 | 47.9 | 58.5 | 8.2 | 89.7 | 0.495 |
| P3 draw within home economy and listing (square root) | 370 | 40 (19) | 229 | 32.2 | 66.2 | 2,671 | 40.3 | 45.9 | 8.3 | 77.1 | 0.498 |
| P1 with more years likelier within a group | 415 | 40 (22) | 359 | 28.0 | 57.1 | 2,451 | 47.9 | 58.5 | 8.2 | 90.2 | 0.517 |
| P0 with years counted by the price data's own share | 378 | 40 (22) | 297 | 11.4 | 87.0 | 4,012 | 52.5 | 62.3 | 9.8 | 89.5 | 0.566 |
| P0 with the weights of 10:02 | 425 | 40 (22) | 335 | 20.5 | 73.6 | 3,497 | 51.2 | 61.8 | 9.4 | 90.7 | 0.538 |
| random order | 410 | 18 (4) | 69 | 32.2 | 72.2 | 3,572 | 34.5 | 34.5 | 9.4 | 65.6 | 0.503 |
| chance in proportion to years | 397 | 18 (5) | 58 | 18.1 | 94.0 | 4,914 | 37.0 | 35.4 | 10.7 | 65.2 | 0.598 |
| fifths of three business measures only | 496 | 18 (7) | 88 | 36.7 | 58.1 | 3,371 | 33.9 | 33.3 | 9.1 | 60.1 | 0.456 |

Next 2,500 symbols:

| order | companies | home economies (with 5 or more companies) | outside the United States | ended listings, percent | with 5 or more years, percent | years in the stretch | with the 344: information of kind 1, percent of all served, economy levels free | the same, economy and year levels free | with the 344: volume for a price outcome, percent of all served | F, percent of all to fetch | mean O1 of its training companies |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0 the queue as built | 2,147 | 40 (22) | 1,063 | 28.4 | 78.6 | 19,695 | 90.7 | 94.4 | 32.0 | 99.6 | 0.569 |
| P1 every company counted once | 2,149 | 40 (22) | 1,076 | 33.8 | 66.5 | 16,302 | 89.0 | 93.5 | 28.3 | 99.5 | 0.548 |
| P2 P1 and fifths of three business measures (measured weights) | 2,172 | 40 (22) | 1,081 | 33.5 | 64.2 | 16,012 | 89.0 | 93.4 | 27.9 | 99.5 | 0.527 |
| P2 with each measure at the mean of the five weights | 2,172 | 40 (22) | 1,081 | 33.3 | 64.4 | 16,062 | 88.9 | 93.3 | 27.9 | 99.5 | 0.526 |
| P3 draw within home economy and listing (square root) | 1,977 | 40 (22) | 982 | 32.4 | 67.0 | 15,110 | 86.8 | 90.8 | 26.4 | 95.1 | 0.492 |
| P1 with more years likelier within a group | 2,149 | 40 (22) | 1,076 | 33.8 | 69.4 | 17,096 | 89.2 | 93.6 | 29.1 | 99.5 | 0.549 |
| P0 with years counted by the price data's own share | 2,127 | 40 (22) | 975 | 21.3 | 85.6 | 22,775 | 91.6 | 94.0 | 34.9 | 99.5 | 0.595 |
| P0 with the weights of 10:02 | 2,146 | 40 (22) | 1,059 | 28.5 | 78.7 | 19,706 | 90.7 | 94.4 | 32.0 | 99.6 | 0.570 |
| random order | 2,030 | 26 (12) | 306 | 31.9 | 73.6 | 18,018 | 54.8 | 49.1 | 29.5 | 82.9 | 0.508 |
| chance in proportion to years | 1,992 | 26 (10) | 226 | 20.9 | 92.9 | 24,219 | 55.8 | 49.3 | 35.8 | 80.0 | 0.599 |
| fifths of three business measures only | 2,488 | 25 (15) | 378 | 36.1 | 64.2 | 19,356 | 55.5 | 50.2 | 31.7 | 76.9 | 0.493 |

What the contrasts show:

- **The spread over home economies decides kind 1.** Every order that spreads over the features (P0 to P3) reaches 40 home economies in the next 500 symbols and about 87 to 91 percent of the information of kind 1 after 2,500. The random order and the order by years reach 18 home economies in the next 500 symbols and 26 after 2,500, and about 55 percent of that information.
- **The volume for a price outcome depends mostly on how many symbols are fetched,** and less on the order: after 2,500 symbols it lies between 26.4 and 35.8 percent for every order in the table.
- **The order hardly depends on the weights.** With the weights of 10:02 (before the price outcome joined them: home economy 0.0349, industry division 0.0945, size 0.2361, kind 0.1698, listing 0.0608) instead of those in force (0.0764, 0.0630, 0.2337, 0.1736, 0.0405; rho 0.5642 in both), the queue holds nearly the same companies:

| next symbols | companies, queue as built | companies, weights of 10:02 | of them also in the queue as built | companies, every company counted once | of them also in the queue as built |
|---|---|---|---|---|---|
| 500 | 407 | 425 | 372 | 415 | 306 |
| 1,000 | 820 | 822 | 797 | 824 | 670 |
| 2,500 | 2,147 | 2,146 | 2,140 | 2,149 | 1,808 |

**P0. The queue as built.** Largest gain of F per symbol; within a group the company with more years first. It gives the most of both kinds of information among the options. Its weak point is the pick by years: a company that stopped trading early is taken late, so ended listings are 18.7 percent of the next 500 symbols (31.8 percent of all to fetch) and the mean O1 is 0.524 and 0.569 (0.514 of all to fetch). The companies stand in the order of the keyed hash in 589 of the 868 groups only. A distribution of price changes estimated from such a stretch describes long-lived companies more than all companies, and listing status alone does not repair that, because the pick by years happens inside each listing status too.

**P1. Every company counted once.** The same function F, with the count 1 for every company that has a year (0 for the 397 served companies that have none; their 422 symbols come last, as now). Within a group the order is then the keyed hash alone: in all 868 groups (425 of them have two or more companies, with 7,776 of the 8,219 companies). The stretch is a stratified draw: within a group every company has the same chance, and the chance is the part of the group that the stretch holds. Ended listings are 28.0 and 33.8 percent, the mean O1 0.515 and 0.548. The cost against P0: information of kind 1 of 47.6 against 51.5 percent after 500 symbols and 89.0 against 90.7 after 2,500; volume for a price outcome of 8.1 against 9.1 and 28.3 against 32.0; and fewer companies with 5 or more years (54.2 against 72.5 percent, 66.5 against 78.6), which matters for holding periods of several years. In the programs: one line in the function `units_of` of `General tools/price_collection.py` (the count), the queue's tables built anew, `Checks/check_price_queue.py` brought in step. The running loop holds the program as it was at 08:22, so the change takes effect when the loop is started again, for example at the start for December.

**P2. P1 and the fifths of three business measures as further features.** The direct form of choosing by business measures. With the measured weights (return on assets 0.4077, equity against total assets 0.1054, free cash flow against total assets 0.2685) or with one common weight, the result is nearly the same as P1: the smallest fifth of each measure is somewhat fuller (table in section 5.1), and the information of both kinds moves by half a point or less. In the programs: three more features in `covered_companies` and FEATURES, which makes the queue depend on the table of measures, and so on rulings on measures that are still open (capital expenditure, the measure of free cash flow).

**P3. A draw with chances set beforehand.** Strata of home economy and listing; from a stratum of N companies a stretch takes a number in proportion to the square root of N, by a keyed hash. Every company's chance is known before the draw. It reaches 40 home economies too, keeps ended listings (32.2 percent) and the mean O1 (0.498) close to all companies to fetch, and gives less of kind 1 early (40.3 percent after 500 symbols, 86.8 after 2,500) and fewer companies per symbol (370 against 415), because it does not prefer companies with one symbol. In the programs: a new command that writes the order with each company's chance in a column, and a seed text that the student gives.

**Shown as contrasts, not proposed.** Counting years by the price data's own share (0.0596) raises the volume by less than a tenth and pushes ended listings down to 11.4 percent of the next 500 symbols. A chance in proportion to years gives the most volume (10.7 and 35.8 percent) and loses the spread over home economies. Letting more years be likelier within a group of P1 adds under one point of volume. A floor on years (table in section 6) removes ended listings in the same way as the pick by years.

### 5.1 Do business measures help to choose?

How much of each outcome's variance lies between the fifths of a measure (training side; the same calculation as the queue's weights for its five features; a sixth level holds the companies without a value):

| measure | share for O1 (10,452 companies) | share for O2 (9,228 companies) | share for O3 (239 companies) | mean O3 in the 1st to 5th fifth |
|---|---|---|---|---|
| return on assets | 0.8406 | 0.1736 | 0.2088 | 0.353, 0.374, 0.505, 0.588, 0.532 |
| equity against total assets | 0.2042 | 0.0416 | 0.0703 | 0.402, 0.518, 0.563, 0.474, 0.426 |
| free cash flow against total assets | 0.5273 | 0.1395 | 0.1387 | 0.325, 0.414, 0.457, 0.555, 0.586 |

The share of return on assets for O1 is large by construction: a company whose profit is mostly above zero has a median return on assets above zero. It says nothing about prices. The shares for O3 do. They rest on 239 companies, so each was set against chance: the outcomes were dealt to the companies at random 2,000 times.

| levels of | levels | share of O3 between the levels | share that 5 percent of the random deals reach or pass | part of the random deals at or above the share |
|---|---|---|---|---|
| home economy | 41 | 0.1594 | 0.0791 | 0.0000 |
| industry division | 10 | 0.0000 | 0.0418 | 1.0000 |
| size | 5 | 0.2288 | 0.0258 | 0.0000 |
| kind | 5 | 0.1811 | 0.0440 | 0.0000 |
| listing | 2 | 0.0000 | 0.0338 | 1.0000 |
| fifths of return on assets | 6 | 0.2088 | 0.0314 | 0.0000 |
| fifths of equity against total assets | 6 | 0.0703 | 0.0317 | 0.0020 |
| fifths of free cash flow against total assets | 6 | 0.1387 | 0.0308 | 0.0000 |

So, among the companies with prices on disk, return on assets and free cash flow against total assets separate the price outcome about as strongly as size and kind, and not by chance. Three cautions: the 239 companies were chosen by the queue (192 of them are outside the United States); the features overlap (a large company tends to have a higher return on assets), and no joint model was fitted; and the mean O3 does not rise in a straight line over the fifths.

How evenly each order spreads the companies over the fifths (smallest fifth of return on assets, equity against total assets, free cash flow against total assets; and the mean squared deviation of the percentile score, where 0.0833 is an even spread):

| order | next symbols | companies in the smallest fifth of each measure | mean squared deviation of the percentile score of each measure |
|---|---|---|---|
| P0 the queue as built | 500 | 63, 64, 42 | 0.0851, 0.0741, 0.0872 |
| P1 every company counted once | 500 | 66, 72, 42 | 0.0833, 0.0776, 0.0867 |
| P2 P1 and fifths of three business measures (measured weights) | 500 | 70, 72, 55 | 0.0863, 0.0844, 0.0917 |
| random order | 500 | 69, 73, 66 | 0.0870, 0.0801, 0.0831 |
| P0 the queue as built | 1,000 | 127, 115, 104 | 0.0831, 0.0722, 0.0815 |
| P1 every company counted once | 1,000 | 133, 127, 96 | 0.0828, 0.0740, 0.0826 |
| P2 P1 and fifths of three business measures (measured weights) | 1,000 | 155, 156, 118 | 0.0844, 0.0831, 0.0858 |
| random order | 1,000 | 151, 150, 141 | 0.0843, 0.0792, 0.0812 |
| P0 the queue as built | 2,500 | 344, 318, 311 | 0.0821, 0.0779, 0.0785 |
| P1 every company counted once | 2,500 | 363, 402, 317 | 0.0832, 0.0813, 0.0800 |
| P2 P1 and fifths of three business measures (measured weights) | 2,500 | 408, 410, 354 | 0.0831, 0.0858, 0.0831 |
| random order | 2,500 | 398, 376, 348 | 0.0817, 0.0797, 0.0820 |

Over all companies to fetch the mean squared deviation is 0.0841, 0.0847 and 0.0842. Every order is close to the even spread; P2 makes the fifths more equal and changes the spread little. Filling the fifths equally gives about the even spread, not more. Only taking more companies from the ends raises the information on a straight line: a stretch from the lowest and highest fifth alone has a mean squared deviation of 0.1633, which is 1.96 times the even spread, and taking those two fifths twice as often as the others gives 0.1062, which is 1.27 times. That gain holds only if the relation is a straight line and the noise is the same in every fifth. The means of O3 by fifth above do not look like a straight line, and the noise by fifth cannot be measured well on 239 companies. Companies with prices on disk now, by fifth (1st to 5th, then no value):

| measure | 1st fifth | 2nd fifth | 3rd fifth | 4th fifth | 5th fifth | no value |
|---|---|---|---|---|---|---|
| return on assets | 42 | 71 | 50 | 99 | 79 | 3 |
| equity against total assets | 39 | 73 | 92 | 70 | 68 | 2 |
| free cash flow against total assets | 35 | 69 | 61 | 73 | 58 | 48 |

The cut points come from the served training-side companies with a value: 6,711 of the 8,465 served companies with a return on assets (15,102 covered companies have one), the same 6,711 of 8,465 for equity against total assets (15,067 covered), and 5,879 of the 7,426 with free cash flow against total assets (12,097 covered).

## 6. How far the fetch goes

How the two kinds of information grow along the order (with the 344 companies that have prices now; percent of all served companies):

| order | next symbols | months at 500 symbols a month | companies | information of kind 1, economy levels free | the same, economy and year levels free | volume for a price outcome | years |
|---|---|---|---|---|---|---|---|
| P0 the queue as built | 500 | 1 | 407 | 51.5 | 63.1 | 9.1 | 8.8 |
| P0 the queue as built | 1,000 | 2 | 820 | 67.8 | 77.2 | 14.3 | 14.0 |
| P0 the queue as built | 2,500 | 5 | 2,147 | 90.7 | 94.4 | 32.0 | 31.9 |
| P1 every company counted once | 500 | 1 | 415 | 47.6 | 58.0 | 8.1 | 7.5 |
| P1 every company counted once | 1,000 | 2 | 824 | 64.3 | 75.7 | 12.8 | 12.1 |
| P1 every company counted once | 2,500 | 5 | 2,149 | 89.0 | 93.5 | 28.3 | 27.1 |

The information of kind 1 reaches about nine tenths after five months. The volume for a price outcome grows about in step with the symbols, so it is complete only when every symbol is fetched, after 20 months. Two other ways to state a stopping point:

**A cap on the United States** (all 1,617 served companies outside the United States kept; of the 6,946 of the United States n kept by a draw; expected values, nothing drawn). The standard error of a relation of kind 2 over all served companies grows with the square root of the cut.

| companies of the United States kept | companies | expected symbols still to fetch | months at 500 symbols a month | months with the second provider too (approximate) | information of kind 1 kept, percent, economy levels free | the same, economy and year levels free | standard error of a relation of kind 2, times that of all served companies |
|---|---|---|---|---|---|---|---|
| 500 | 2,117 | 2,358 | 5 | 2 | 89.8 | 97.1 | 2.01 |
| 1,000 | 2,617 | 2,949 | 6 | 3 | 93.5 | 98.3 | 1.81 |
| 2,000 | 3,617 | 4,132 | 9 | 4 | 96.7 | 99.2 | 1.54 |
| 4,000 | 5,617 | 6,499 | 13 | 6 | 98.9 | 99.7 | 1.23 |
| 6,946 | 8,563 | 9,984 | 20 | 8 | 100.0 | 100.0 | 1.00 |

The orders P0 to P2 already do this in effect: they take the companies outside the United States early and those of the United States later, so a cap is the same as a stopping point.

**A least number of years** (served companies with at least that many years; "operating businesses only" leaves out the companies of section 3 that are none):

| years, at least | operating businesses only | companies | home economies | ended listings, percent | years | symbols still to fetch | months at 500 symbols a month | months with the second provider too (approximate) | standard error of a relation of kind 2, times that of all served companies |
|---|---|---|---|---|---|---|---|---|---|
| 1 | no | 8,166 | 48 | 30.9 | 71,231 | 9,557 | 20 | 8 | 1.02 |
| 2 | no | 7,477 | 48 | 29.3 | 70,542 | 8,691 | 18 | 7 | 1.07 |
| 3 | no | 6,873 | 47 | 27.6 | 69,334 | 8,015 | 17 | 7 | 1.12 |
| 5 | no | 5,954 | 45 | 24.4 | 66,087 | 6,973 | 14 | 6 | 1.20 |
| 6 | no | 5,202 | 45 | 22.5 | 62,327 | 6,108 | 13 | 5 | 1.28 |
| 1 | yes | 7,563 | 48 | 28.8 | 69,493 | 8,735 | 18 | 7 | 1.06 |
| 2 | yes | 7,176 | 48 | 28.6 | 69,106 | 8,312 | 17 | 7 | 1.09 |
| 3 | yes | 6,699 | 47 | 27.7 | 68,152 | 7,803 | 16 | 7 | 1.13 |
| 5 | yes | 5,847 | 45 | 24.7 | 65,130 | 6,855 | 14 | 6 | 1.21 |
| 6 | yes | 5,117 | 45 | 22.7 | 61,480 | 6,019 | 13 | 5 | 1.29 |

A floor on years saves months and removes ended listings (30.9 percent at one year, 22.5 at six), which is the pick by years of P0 in another form. Putting the 603 served companies that are no operating business last frees 822 symbols without that effect.

**A fact on record, not a proposal:** the limit of 500 symbols a month is that of the first provider's free plan. The paid plan as read on 2026-11-27 (decision record, entry 393) allows 110,650 different symbols a month for 30 U.S. dollars a month. With it the order of the fetch would not matter after the first month. Whether to buy it is the student's decision; the AI buys nothing.

## 7. The AI's recommendation, and what stays the student's

Marked as the AI's view. The student decides.

1. **Covered list: A1.** Keep the 16,171 and add the table of marks. Selection on the profit side saves nothing, and the marks let every analysis say which companies it uses (for example operating businesses with two fiscal years in a row: 13,692).
2. **Price order: P1.** It turns each stretch into a draw within groups, at a cost that the tables state: 4 to 5 points of the information of kind 1 after 500 symbols and under 2 after 2,500, a little more than a tenth of the volume for a price outcome, and fewer long-lived companies early. The AI's reasons: the research goals ask for probability distributions of price movements, and a stretch picked by years describes companies that lasted; and when the companies of a group that have prices are a random part of the group, a later test can compare ways of dividing a number of symbols over the groups by drawing again from the fetched companies, which it cannot do after a pick by years. P0 is the better choice if the student prefers more long-lived companies early, for holding periods of several years, and accepts the pick by years. P3 is the better choice if every company's chance must be set before the draw.
3. **Business measures in the order: not now (P2 stays open).** The numbers show that they matter for the price outcome and that the order already spreads them almost evenly. P2 would tie the queue to measures whose rulings are open. Taking more companies from the ends of a measure should wait until prices of a few hundred randomly drawn companies can show the noise by fifth.
4. **How far: the student's call on months or money.** The tables of section 6 give the cost of each stopping point.

Still the student's to say, and not decided here: which of A0 to A3 and P0 to P3; whether companies that are no operating business stay in analyses and in the price fetch; the seed text if P3 is chosen; whether the count of years should follow prices or profit if P0 stays; whether a learning curve on the training side is run (asked after entry 426, not answered, not started).

## 8. Limits

1. **Kind 1 is measured on profit, with one economy measure.** The information on a slope uses pairs of fiscal years of profit and GDP growth. It shows how well a set of companies is spread over economies and years. Another economy measure, or a price outcome, would give other numbers. The estimator of T2 has the imprecision named in the description of 2026-11-30 (section 3).
2. **Everything about prices rests on 239 training-side companies that the queue chose,** 192 of them outside the United States: the share of 0.0596 between companies, the shares of O3 between levels, and the comparison with random deals. The comparison says that the shares are not chance among these companies. It does not say that they hold for all served companies.
3. **F is a rule of thumb, not a measured accuracy.** No model predicted a price, here or before. A percent of F is not a percent of accuracy.
4. **Years come from the symbol key,** not from fetched prices. A company can have fewer years of prices than the key suggests.
5. **The cap on the United States is in expected values,** and months are approximate: 500 symbols a month at the first provider, and for symbols that are current in the key 25 requests a day at the second.
6. **The orders are examples.** Where an order uses a hash, the key text is this program's own. Nothing was drawn for the pipeline; a real draw needs the student's seed text.
7. **The business measures are medians over 2010 to 2025** from the table of measures as it stands; open rulings on measures (capital expenditure, share count) can change them. The cut points use the training side only; the fifth of a test-side company is found from its own measure values, which are features, not outcomes.
8. **The state moves.** The price loop keeps fetching along P0. The numbers are those of 11:50 on 2026-11-30.

## 9. Files, and how to repeat

All in `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/`:

- `options_for_coverage.py`: the program. `run` refuses to replace its tables unless `--overwrite` is given; `--compare-weights-table` names the second table of weights.
- `run of 2026-11-30 11.50 (output of the program).txt`: the printed output of the run.
- Nine tables of that run: `rules - what each rule on coverage keeps.tsv`, `what a covered company can add - counts.tsv`, `outside coverage - companies by the reason in the coverage table.tsv`, `price side - what each least number of years keeps.tsv`, `cap - the United States cut to n served companies (expected values).tsv`, `orders - what the first symbols hold under each order.tsv` (eleven orders at 500, 1,000 and 2,500 symbols, with more columns than shown here), `variance shares - how much of each outcome lies between the fifths of each measure.tsv`, `price outcome against chance - shares between levels and random deals.tsv`, `prices on disk now - companies by fifth of each measure.tsv`.
- `feature weights as they stood at the run of 2026-11-30 11.50 (copy of the table in force, written by the price loop at 11.36).tsv`: the weights the run used.
- `check_note_numbers.py`: the check of this note; `--plant-error NAME` and `--plant-error-in-rows` show that it can fail. Its printed output is kept in the file whose name begins with `check of the note`.
- `run of 2026-11-30 11.50 (error output of the program, empty).txt`: the run printed no error.
- Four subfolders with the earlier runs of the day, each named with the reason it is superseded.

To repeat, from the variant folder (the tables depend on the price files on disk at the time):

```
/home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py" run --overwrite --compare-weights-table "Ad hoc/2026-11-30 Models behind the information estimates/feature weights as they stood at the queue build of 2026-11-30 10.02 (copy).tsv"
/home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/check_note_numbers.py"
```

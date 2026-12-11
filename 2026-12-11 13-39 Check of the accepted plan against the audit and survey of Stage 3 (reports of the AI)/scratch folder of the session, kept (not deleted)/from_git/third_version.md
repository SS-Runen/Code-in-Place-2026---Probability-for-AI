# Plan: data collection for the investment-models project (third version)

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-07 for the student's approval. It replaces the second version of the same day. Nothing in it is carried out yet.

**What changed since the second version**, at the student's word (the words given when the second version was returned at 20:30:42, the message of 20:37:41, two answers to my questions, and the Alpha Vantage terms file, all on 2026-12-07):

1. All definitions stand in section 0, before anything uses them.
2. The rule on the locked test set says exactly what is forbidden and what is allowed (0.2).
3. My rule for "no gain" was faulty and is replaced; placebo measures are defined by how they are built (0.3).
4. The price source changes. Tiingo's terms of use, updated on 2026-12-03, do not let a free-plan user save its data or train models on it. The student chose to look for another source. Section 11 reports what the terms of each candidate say; Alpha Vantage is the provisional source.
5. The counts I took from Tiingo's ticker list are struck from the plan (1.5).
6. Units: how measures in different currencies, scales and period lengths are made comparable (section 10).
7. Reproduction: how every number can be produced again, by fixed steps, without breaking a source's terms (section 12).
8. The student's additions of 20:37:41 are taken in: both of my readings were confirmed; the running list is the student's; libraries may be installed; the name and address for the SEC were given.

## 0. Definitions

Each word has one meaning. Later sections use these words without repeating them.

### 0.1 Data words

- **Entry**: one record of one stock for one month, holding that month's highest and lowest price.
- **Window**: 1946-01 to 2025-12 (960 months; the student's cap).
- **Measure**: one economic or business quantity. **Measure family**: measures that describe the same thing (for example all measures of inflation). An **economy-level** measure has one value per jurisdiction and period; a **company-level** measure has one value per company and period.
- **Jurisdiction**: a country, a zone (for example the euro area), or a division inside a country (for example a US state).
- **Company**: all stocks and symbols of one issuer. It is the unit that is drawn, split and resampled.
- **Frame**: every stock row of the price source's lists: the population that conclusions are meant for (the student confirmed this reading of "generally applicable").
- **Stratum**: a group of the frame defined from list data and availability counts (0.2). **Cell**: one measure family in one stratum and period.
- **Gate**: a point where work stops, numbers are shown, and the student decides.

### 0.2 The locked test set: what is forbidden and what is allowed

- **Side**: every company is on the training side or on the test side. The **split rule** is the program, with a recorded seed, that puts companies on sides at random inside strata (the student's design, notebook cell 39). The locked test set is everything about test-side companies.
- **Value**: a number that says what happened to a company (a price, a traded volume, a reported fact), or anything computed from such numbers (a mean, a distribution, a correlation, a rank among companies, a score).
- **List data**: what lists say about a company without a value: identifier, name, exchange, kind of security, currency, first and last date, industry code, place.
- **Availability count**: whether and how often something exists (a filing, a reported item, a month of prices), without its value.
- **Bookkeeping read**: reading files to give them identifiers, to count, sort and index them, and to check their form (complete, readable, no duplicate, dates in order, unit present, hash equal).

**The rule in one sentence: no value of a company is analysed unless that company is on the training side for good.**

The student's permission (words given at 20:30:42): “I permit analysis of the training set to guide the implementation of stratified randomized sampling. I also permit reading information about the test set provided that such reads are limited to indexing and data quality checks (length counts, assigning data to IDs or indexes for tracking, data sorting, etc.) that do not train a model nor factor into the updates made to the weights and parameters of predictive models.”

| Action | Before the split rule is fixed | Training side, after | Test side, after |
| :- | :- | :- | :- |
| Read list data, count availability, define strata | allowed, for all companies | allowed | allowed |
| Download, turn into entries by the fixed program, index, hash, check form | no price is downloaded yet | allowed | allowed as bookkeeping reads, with the same program and the same parameters |
| Analyse values: plots, means, distributions, correlations, gains, placebo tests | forbidden | allowed; it may guide the strata, the allocation and the folds of the random draws | forbidden until the student orders the test |
| Choose or change measures, forms, thresholds, models, parameters | from list data and counts only | allowed, and logged | never from anything seen on the test side |
| Fit constants (scaling, reference groups for ranks, limits for outliers) | not yet | allowed, then frozen | applied unchanged, never fitted |
| A defect that the fixed rules do not cover | not yet | a new rule, logged | the work stops and the student decides |
| Score models | not yet | on held-out training-side companies | once, at the student's order, after model, parameters and guess are fixed |

**What my earlier sentence forbade, and its fault.** It forbade (1) analysing any price value before the split rule exists and (2) letting any number from test-side companies into a decision. Its words "every count" also forbade the bookkeeping counts that the student allows and, read literally, the census of the frame. The table above replaces it.

**Three points where I take the stricter reading; the student can loosen each.**
1. After the split, availability counts of test-side companies are bookkeeping and steer no decision. Nothing is lost: sides are drawn at random inside strata, so training-side counts estimate test-side counts without bias.
2. A rank or a standard score among companies takes training-side companies as its reference group, also when it is computed for a test-side company.
3. A check that compares two sources' values for one test-side company counts as a quality check only when it reports pass or fail against a tolerance fixed beforehand.

**My reading of the permission's first sentence, to correct if wrong.** Training-side analysis may guide which characteristics define strata, how many companies each stratum gets, and how folds are formed. A stratum must stay computable for every company from list data and availability counts, because a test-side company's values cannot be analysed to place it.

**Two ways to split, for Gate 1.** (a) One step: strata from list data and counts; one stratified random draw over the frame. (b) Two steps: a first random part of every stratum goes to the training side for good; the rest is a reserve that is treated like a test set; after training-side analysis has shown which list characteristics matter, the reserve is split by a stratified random draw. (b) uses the permission fully and costs one more guarded set.

### 0.3 Evidence words

- **Score** of a model on an entry: log10 of the probability density the model gave to what was observed. A model's score on a set is the mean over its entries. Higher is better. Which function of the month's highest and lowest price is predicted is part of the student's probability model (Gate 1).
- **Gain** of a measure family in a population (a stratum or the frame): the score of a model with the family minus the score of the same model without it, on entries of companies that neither model was fitted on. It is one unknown number; its unit is score per entry.
- **Estimated gain**: the same difference from the sampled companies: first the mean per company, then the weighted mean over companies.
- **Spread between companies**: the standard deviation of the per-company gains.
- **Spread of an estimate**: its standard error: how far the estimate would move if other companies (for economy-level families also other months) had been drawn. With n companies it is about the spread between companies divided by √n.
- **Range** of a gain at 50% or 90%: from the 25th to the 75th (5th to the 95th) percentile of the estimated gain when companies are resampled. Ranges built this way hold the true gain in about 50% (90%) of repetitions; section 18 checks that before they are trusted. For an economy-level family the range uses the widest of three spreads: from resampling companies, from resampling blocks of months, and of the family's placebo gains.
- **Placebo measure**: a copy of a real family built by a program so that it keeps the family's shape (number of series, distribution, persistence over time, gaps) and has, by construction, no tie to the entry it is attached to. It is not chosen from real measures believed to be useless; a belief can be wrong. Two builds:
  - *Reassigned between companies* (company-level families): every company receives the whole series of another company of its stratum, by a random permutation with a recorded seed. What all companies share in a month survives; the tie between a company and its own values is broken. So this placebo answers: what does the company's own value add beyond what is common to all?
  - *Simulated with the same persistence* (economy-level families; labelled simulated): random series from a seeded generator that is independent of all data, built to have the same persistence and the same missing months as the real series, and tied to each other as the family's series are.
  - A real series shifted in time is not used for the floor, as the second version proposed: prices may run ahead of the economy, so a shifted series is not known to carry nothing.
- **Negative control**: a real measure that research says is weak. It is a warning sign only, not a placebo.
- **Placebo gains**: the estimated gains of the N placebo copies of one family in one population, each computed exactly like the real family's. **Placebo centre**: their median. **Noise floor**: their 95th percentile, so 5% of no-information copies score higher.
- **Smallest gain worth collecting**: a number in score per entry that the student sets before any family is scored (3.4).
- **Probability worth collecting**: the probability that a family's gain exceeds the placebo centre by more than the smallest gain worth collecting, from the pooled estimate (7.3) and its spread.

**Two collections of numbers that must not be mixed.** The placebo gains are many numbers, one per placebo copy; the noise floor is their 95th percentile. The range of a real family's gain describes where that one gain plausibly lies. The second version compared the ends of the second with plus and minus the floor of the first. It did not mean that 90% of gain values lie below the 95th percentile of gain values.

**The verdicts.**

| What the numbers show | Verdict | What follows |
| :- | :- | :- |
| The estimated gain is above the noise floor, and the family passes the control of false discoveries at the gate | gain shown | funded if its probability worth collecting reaches the bar of its cost (3.4) |
| The upper end of the 90% range is below the placebo centre plus the smallest gain worth collecting | no gain worth collecting | set aside, with an entry in the register (section 8) |
| Neither | cannot tell | exploration list, ranked by the upper end of the range |

**Why the rule of the second version was faulty.** It asked that the 90% range lie inside plus and minus the noise floor. The range of a real family is about as wide as the band between minus and plus the floor, so it almost never fits, however much data there is. In a simulation a family with no gain at all received that verdict in shares of 0.0588, 0.0401 and 0.0425 of cases (about 6%, 4% and 4%) with 30, 170 and 620 companies. The corrected rule gives it in 78%, 80% and 80% of cases when the smallest gain worth collecting is 2.49 spreads of the estimate, and gives it wrongly in 5% of cases when the true gain equals that smallest gain. It also treated the floor as centred on zero, which it is not (below).

**Why the placebo centre matters** (simulated data, 192 months, 100 training-side and 100 held-out companies in the same months):
- Economy-level series with no tie to prices gained in 94% of 2,000 cases under validation by company with a straight-line model (centre +0.0012, floor +0.0078 score per entry) and in all cases with a flexible model of 12 bins (centre +0.0054, floor +0.0123). The most that any month-level series could give there was 0.0390. Under validation by blocks of time the centre was −0.0016. Resampling companies gave a spread of 0.00017 for one such series; the spread across the 2,000 series was 0.00266, about 16 times larger.
- Company-level families whose company-specific part had no effect scored +0.0210 on average, the same as their placebo centre (+0.0210), and rose above their floor in 6.0% of 300 repetitions. With a small company-specific effect they rose above it in all 300.

**A made-up example** (numbers invented to show the rule): estimated gain 0.0060; placebo centre 0.0011; noise floor 0.0078; 90% range 0.0020 to 0.0100; smallest gain worth collecting 0.0043. The gain is below the floor, so no gain is shown. The upper end 0.0100 is above 0.0011 + 0.0043 = 0.0054, so the family is not set aside. Verdict: cannot tell.

### 0.4 Unit words

- **Value as published**: the number as the source gives it. It is never changed.
- **Unit record**: for every series: kind of quantity (amount of money, ratio or share, rate per period, index, count), currency, scale (units, thousands, millions), flow over a period or level at a date, the period's start and end, price basis (current prices, or constant prices of a base year), seasonal adjustment, and for company facts the accounting standard.
- **Comparable form**: a form whose number means the same in every jurisdiction and period: a ratio of two amounts in the same currency and period, a growth rate of one series, a rate in percent per year, a difference of two rates, or a rank or standard score inside a reference group.
- **Common unit**: for the few measures that must stay amounts (size): one currency at constant prices of one base year, reached by a recorded chain of conversions.
- **Reference group**: the companies inside which a rank or standard score is taken; always training-side companies.

### 0.5 Source words

- **Terms record**: for every source, what its terms say on: saving the data; how long; training models on it; what may be published; showing it to an AI tool; the notice to print; the limits on requests. With the address of the terms and the date read.
- **Keeping class**: *keep* (raw files may stay and may be committed), *keep-private* (raw files may stay on this computer and are never committed), *no-keep* (nothing from the source may be saved).
- **Allowance**: the number of requests or symbols a source grants per period.

## Context

The student asked for a plan that finds which measures of economic and business performance are as complete, accurate and precise as possible for as many jurisdictions and companies and as long a period as possible, mapped to entries; for a flexible pipeline run from one script; and for the timing, tests, metrics and criteria that decide where collection effort goes before many tokens are spent. The student named two difficulties. First: data is needed to judge which data is worth collecting. Second: the first batch will come from companies and jurisdictions with very complete data, so any value found there is skewed toward them; decisions must be made under uncertainty and incomplete data; and measures that the first data calls uninformative must still be explored efficiently.

The plan answers with a ladder (cheap counts first, a designed sample second, large collection last), a sample drawn by design so that results can be weighted back to the frame, three verdicts instead of two, and a fixed share of every batch spent against the current belief. Approval starts Stages 0 to 2 and stops at Gate 1.

## 1. Evidence so far

### 1.1 Price sources: what their terms say, as I read them on 2026-12-07

These are first readings by me in the built-in browser and from the file the student attached, in plan mode, so without fetch records. I am not a lawyer. The delegation rule sends answers from one long document against stated criteria to the helper `long-document-reader`; Stage 0 repeats each reading that way, with a record, before a source is used.

| Source | What its terms allow | What it offers | Status |
| :- | :- | :- | :- |
| Alpha Vantage (terms of service, 4 pages, no date on the document; documentation and support pages) | Personal, non-commercial use, which the terms say includes investment analysis and research. No clause on saving data, on deleting it, or on training models. Use counts as commercial when the user acts for a firm, lets others reach the information in a commercial activity, or is employed by or affiliated with a financial adviser, bank, money manager or broker-dealer | Monthly open, high, low, close and volume per symbol, for more than 25 years by its documentation; a monthly series with adjusted close and dividend; listing files of active and of delisted symbols (dates after 2010-01-01 can be asked for); daily prices in full length for paid keys only. Free key: 25 requests a day. The support page offers unlimited requests to verified open-source or educational projects | Provisional price source. Its values stay out of the repository |
| Tiingo (terms of use, last updated 2026-12-03; pricing page; price documentation) | Free plan: no Tiingo data and nothing computed from it may be saved; no right to train predictive models. Power plan (30 US dollars a month, or 300 a year): saving while the plan is active; predictive models for the user's own internal purposes; all Tiingo data deleted when the plan ends; results that cannot give the data back may be kept. On every plan: a model trained on the data and its outputs may not be made available to third parties; using the data to confirm another price dataset is listed as prohibited; showing the data to an AI tool needs a provider that does not train on the user's inputs. Exceptions only for accounts from 250 US dollars a month | 49,617 US and Chinese stocks; more than 30 years of price history by its pricing page. Power: 110,707 symbols a month, 10,000 requests an hour, 100,000 a day, 40 GB a month. Free: 500 symbols a month, 50 requests an hour, 1,000 a day, 1 GB. Fundamentals through the API: not on the free plan, an add-on with a price on request on Power | Fallback only (the student's choice) |
| Yahoo Finance (help page on exchanges and data providers) | No redistribution; data for information only. Its main terms were not read: the student declined that address in the browser pane | Not examined | Not usable until its terms are read |
| Google Finance (disclaimer page) | No copying, downloading or storing of its data without prior written consent | Not examined | Out, unless Google consents in writing |
| PSE EDGE (disclaimer page of the Philippine Stock Exchange) | Single pages may be downloaded, viewed or printed for personal, non-commercial use. Storing contents in an electronic retrieval system, or making a derivative work, needs the exchange's prior written consent (the page names an address for requests). Nothing may be obtained by means the website does not intentionally offer. One sentence can also be read as forbidding storage only when contents pass to a third person; I take the stricter reading | Disclosures and reports of Philippine listed companies; its price data was not examined. I opened it in the built-in browser only; whether a script reaches it was not tested | Usable only with the exchange's written consent |

Not read today, for the recorded review of Stage 0 (named from memory): the quarterly price ranges printed in annual reports filed with the SEC; open data of stock exchanges (Taiwan, Brazil, Japan and Korea come to mind); Stooq; Finnhub (a key is on hand; its price candles are marked premium); Nasdaq Data Link.

### 1.2 Other facts measured on 2026-12-07 (read-only requests, nothing saved; each is fetched again with a record in Stage 0)

| Finding | Set and unit |
| :- | :- |
| Alpha Vantage's listing file of active symbols (the documentation's demo key): 8,501 stocks and 6,080 exchange-traded funds, under six exchange names of the United States; earliest listing date 1962-01-02 | rows of that file |
| Alpha Vantage's listing file of delisted symbols, as counted by a program of the earlier variant on 2026-11-25 (its output is in git at f1b663c): 7,599 stocks and 2,052 exchange-traded funds; 49 of the stocks were delisted before 2010; earliest delisting date 1997-04-01 | rows of that file |
| FRED with the student's key: version 2 returns all observations of all series of one release in pages; the key goes in a request header; at most 2 requests a second; every series carries a copyright field. Terms: series owned by third parties need the owner's permission for other than personal use; a notice must stand on the application | documentation and terms pages |
| SEC data APIs: no key; they hold only facts that use a standard taxonomy and apply to the entire filing entity; tagged facts were first required in 2009; the address of a frame names the unit of measure, so a census in US dollars alone misses companies that report in another currency; two bulk files (all company facts; all filing histories) are rebuilt nightly | documentation page, last updated 2025-04-08 by its own line |
| The PDF on EDGAR APIs that the student attached (22 pages, all read): APIs for filers only; no data retrieval | the PDF |
| DBnomics: one address form for all its providers (94, as I noted the count earlier today; I did not find that output again in the transcript, so Stage 0 measures it anew); a series record without observations carries no first or last period | one request |
| Answered a plain script: DBnomics, World Bank, IMF (api.imf.org), OECD, BIS bulk files, Eurostat, ECB, BLS, US Treasury, GLEIF | one request each |
| Free disk 27 GB of 99 GB. Present in the project's Python 3.14.10: pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, requests, httpx. Absent: pyarrow, duckdb, openpyxl, xlrd, lxml, pyreadstat | this computer |

### 1.3 Verified earlier, or only remembered

Recorded on 2026-11-30 in the earlier variant's file in git at f1b663c: SEC at most 10 requests a second with a declared User-Agent. From my own knowledge, not checked in this session: tagged schedules (EX-27) in filings of about 1993 to 2001; no free machine-readable company fundamentals before 1993; long-run research compilations (Jordà-Schularick-Taylor, Global Macro Database, Penn World Table, Ken French library, Goyal-Welch); every statement in section 9 on what research found.

### 1.4 What this means

1. With Alpha Vantage, entries can exist for about the last 25 years: roughly 312 of the window's 960 months if they begin in 2000. No source that allows keeping was found today for earlier months.
2. The frame is then the stocks of the two listing files: 8,501 active and 7,599 delisted, about 16,100 stock rows, all on US exchanges. Other jurisdictions enter through the home economies of foreign companies listed in the United States, until a source for other exchanges passes the review.
3. Survivors: 49 of the 7,599 delisted stocks (0.6%) ended before 2010. Months before 2010 hold almost only companies that lived to 2010 or later.
4. The region where complete company measures can exist (tagged SEC facts, from 2009 on) is measured in Stage 1 by joining the SEC's company list. Its share of the frame is the size of the skew the student described.
5. The binding limit is the free allowance: 25 requests a day, 750 in 30 days. The whole frame would take about 21 months, unless Alpha Vantage verifies the project as educational.

### 1.5 Struck from the plan

The second version held counts that I had taken from Tiingo's public ticker list before I had read its terms. Read strictly, a free-plan user may not keep such counts. They are not repeated here, and nothing in this plan rests on them. They remain in the conversation's transcript, which I cannot change.

## 2. Rules of the student that shape the plan

- Split by company, stratified at random (notebook cell 39). Missing values stay missing with a flag (cell 43). A measure is mapped to every month its period covers, whatever its publication date (cell 44); the pipeline stores a publication date where a source states one, as a value only. The time between predictions is one month to five years (cell 37). Small, interpretable models are preferred when they do as well (cell 46). Measures are adjusted for changes that are not material, such as accounting rules and reporting currency (cell 40).
- The locked test set: section 0.2.
- The question, the guess, the probability model, the test set and the meaning of results are the student's; at each gate I offer options. The question in the student's final wording is asked at Gate 1, before any value test.
- Accuracy first, then cost: the order of the delegation rule is also the order of the selection rules here.
- Confirmed by the student (20:37:41): "generally applicable" means applicable to the frame; "implement the delegation methods" means following the delegation rule for who does the work and using its selection program for data decisions.
- “Leave the running list to me. I will generalize when the project is finished.” My reading: I add nothing to the running list from now on; the log stays complete so that the list can be written from it.
- “I authorize the installation of libraries necessary for the pipeline as long as they are compatible with Python 3.14.X.” Each install is named beforehand with package, version and source, goes into the project's Python environment only, and is logged.
- The price route: the student chose to look for another price source than Tiingo, and named Yahoo Finance, PSE EDGE and Google Finance as candidates, also by way of the built-in browser or the student's own help.
- “Adjust the plan so that the calculations, criteria, and other analysis methods can be reproduced perfectly and, when possible, deterministically without violating terms.” Section 12.
- Cell 41 of the draft says that no control was implemented for what makes company data available. This plan adds a measurement of the observable part (7.3). Whether the draft's sentence changes is the student's.

## 3. Deciding under uncertainty and incomplete data

### 3.1 The strategy in seven rules

1. **Commit late and in steps.** Work is cut where the cost of the next step jumps: list data (a few hundred requests), then sampled prices (bound by the allowance), then full collection. A gate stands before each jump.
2. **Every unknown is a range, not a number.** A stratum without data keeps a wide range. It is treated neither as "no gain" nor as "the same as the very complete companies".
3. **Sample by design.** Companies are drawn at random inside strata, with the draw probability recorded, so every result can be weighted back to the frame. The stratum with very complete data is over-sampled on purpose; every other stratum gets a minimum.
4. **Three verdicts, not two** (0.3). Only "no gain worth collecting" sets a family aside. "Cannot tell" is a reason to explore, if exploring is cheap.
5. **Permission first, accuracy second, then value per cost.** A source whose terms do not allow what the project does with it is out, however good or cheap. A source or measure that fails the accuracy filter is out, however cheap. Among sets of families whose score is equal to the best by the student's bound, the cheapest to collect is chosen.
6. **A fixed share of every batch works against the current belief** (section 8).
7. **Guards against fooling ourselves.** Rules are logged before the numbers are seen; placebo measures set the floor; a measure that must work checks that the test can find a gain; a family found in one set of companies is confirmed on other companies before expensive collection; everything tried is counted; and at each gate my earlier forecasts are checked: calibrated, overconfident or underconfident.

### 3.2 Why this strategy and not another

| Alternative | Why not |
| :- | :- |
| Rank families by their estimated gain | With 20 families that all have no real gain, the largest estimate is 1.87 spreads of the estimate on average, and it passes a one-sided 5% test in 64% of cases (computed for independent normal estimates: 1 − 0.95^20 = 0.64) |
| Compare each gain with zero | A measure with no tie to prices does not score zero: the placebo centres of 0.3 show it. Zero is the wrong yardstick |
| A significance test alone | A thin stratum can never pass, so families would be dropped for lack of data, which is the skew itself. It also ignores cost |
| A full model of the expected value of information | It needs an exchange rate between score and cost and prior ranges that neither of us can state now. I keep its logic in simple form: fund when the probability of value exceeds cost divided by value |
| An automatic allocation rule (a bandit algorithm) | Built for many cheap rounds. Here there are a few batches, and the decisions are the student's |

### 3.3 How the checkpoints were set

- Gate 1 stands after everything that touches no price value, so that the price source, the split rule and the thresholds are decided with the strata sizes in view and before any price is seen.
- Gate 2 stands after the first batch, the first amount of evidence that gives every stratum its minimum.
- Gate 3 stands after each further batch: forecasts are checked against what was found, then widen or stop.
- Inside a stage the work stops by itself on a refusal by a host, a term that forbids the step, a failed accuracy filter, a reached budget, or a contradiction I cannot reconcile.

### 3.4 Thresholds and where each number comes from

Every value is a proposal until the student sets it. Those that depend on measured spreads are computed after the first batch and shown first.

| Threshold | Proposal | Where it comes from | What a change does |
| :- | :- | :- | :- |
| Very complete stratum | SEC reporters on US exchanges with the anchor items present in at least 90% of fiscal years | Complete cases: 10 measures each present for 90% of entries leave 35% of entries complete if the gaps are independent; 97.8% each is needed for 80%. The cut is set after the census histogram | Higher: cleaner comparisons, smaller and more skewed stratum |
| Least companies per stratum or probe | 30 | With 30 companies a gain of 0.45 spreads between companies is found with probability 0.78 (one-sided test at 5%). To find a gain with probability 0.80, a gain of 0.3 spreads needs 71 companies, 0.2 needs 156, 0.1 needs 620 | Lower: more strata, only large gains detectable |
| First batch | 750 symbols: 220 for the very complete stratum, 12 strata of 30, 5 probes of 30, 20 for repeats | 30 days of 25 requests. 220 companies find a gain of 0.17 spreads between companies with probability 0.80 | A larger allowance changes the sizes, not the design (11.2) |
| Exploration share | 20% | Five probes of 30 in 750 | Section 8 |
| Equal to the best | inside the range that holds 50% of the probability (0.6745 spreads of the estimate), on paired differences | The student's convention in the delegation rule. Pairing is my choice: all sets are scored on the same entries | Unpaired ranges call more sets equal, so cheaper sets win more often |
| Placebo copies | at least 200 per family and stratum; 2,000 more for a family whose gain is above all 200 | Simulated: with 200 copies the true share of no-information measures above the estimated floor lay between 2.8% and 9.0% in 95% of cases; with 2,200 between 4.2% and 6.0%. And 144 tests at one gate need p values down to 0.0007; 200 copies reach only 0.005 | Fewer: a floor that is itself noisy |
| Noise floor | 95th percentile of the family's placebo gains | One false alarm in twenty per family, measured on this data instead of assumed | Lower percentile: more families pass |
| False discoveries over all tests of a gate | 10% (Benjamini-Hochberg) | Convention; needed because many families are tested at once | The student's |
| Smallest gain worth collecting | the student's choice among: (a) a share, 5% or 10%, of the gain of the positive control in the same stratum; (b) 0.0043 score per entry, which is 1% more probability per entry; (c) none | A value judgement. A family with no gain can be set aside with probability 0.80 only when this number is at least 2.49 spreads of the estimate: 0.45, 0.19 and 0.10 spreads between companies with 30, 170 and 620 companies | Smaller: fewer families are ever set aside. (c): none is; all that are not shown stay "cannot tell" |
| Probability worth collecting needed to fund | 0.75 for a cell under 1% of the stage's budget, 0.90 up to 10%, 0.95 above, with confirmation on other companies | Fund when the probability exceeds cost divided by value. 0.75 means the whole 50% range lies above the bar. The three steps are my judgement | An exchange rate between score and cost from the student would replace the steps |
| Statement about the frame | effective number of companies after weighting at least 30 | (sum of weights)² ÷ sum of squared weights | Below it: "not established for the frame" |
| Unequal groups | standardized difference above 0.1 between very complete companies and the frame | Convention, from memory, to be verified | Flags which characteristics need weights |
| My forecasts | the 50% and 90% ranges should hold about 50% and 90% of the gains found later | The course's meaning of calibrated | Overconfident: all ranges are widened |

### 3.5 What I am not confident about

- How large gains are. Until the first batch gives spreads, sample sizes are formulas, not numbers.
- The funding steps, the exploration share and my proposals for the smallest gain worth collecting are judgement, not derived optima.
- Normal ranges with prices that have heavy tails. Resampling does not need the assumption; section 18 checks the ranges on simulated data first.
- Whether simulated placebo series match real economy-level series closely enough. The builder is tested on persistence; what it cannot match is said in the report.
- Weighting back to the frame assumes that what makes data complete is explained by what the lists show. That cannot be verified.
- Months before 2010 hold survivors. Weights cannot bring back companies that are not on the list.
- My readings of terms are a layperson's readings. A provider may read its terms otherwise.
- Whether Alpha Vantage serves prices of delisted symbols, how its monthly high and low treat a split inside the month, and how fast a verified educational key may ask: unknown until tested.
- What research found (section 9) is not verified against the sources.
- The derivations were checked by me with simulations. No second, blind derivation was made, because a helper call writes to the record of helper calls and plan mode forbids that. I offer one after approval.

## 4. Stages and gates (the timing)

| Stage | What happens | Cost and who |
| :- | :- | :- |
| 0 Records, foundations, source review | Records (section 19). Folders; core modules, the one main script, the catalog program, the source registry with a terms record for every source. The review of price sources with records: every terms document saved as text and read by `long-document-reader` against the criteria of 0.5; my readings of 1.1 checked against it. One test request per key (status only), only for sources whose terms record is written, and none to Tiingo while it is a fallback | One `program-writer` task; its measured token use is the basis for forecasting later modules |
| 1 Census of the frame | Alpha Vantage's two listing files (2 requests with the student's key, saved). SEC company list, filing histories and quarterly filing indexes 1993 to 2025 (streamed, counted; raw index files deleted after processing). The join of symbols to SEC companies. Strata sizes. A survivorship gauge: companies that filed an annual report in a year against those with a listing row for that year. No price is fetched | Programs; a few hundred requests |
| 2 Census of measures | FRED releases in bulk; DBnomics lists and values for other jurisdictions and zones; BIS bulk files; long-run compilations; availability of about 12 anchor items in SEC facts at year ends 2009 to 2025, in every unit of measure; the register of measure families with what research found, each source fetched and read; the unit record of every series | Programs; `many-files-reader` for the research register; modules built: static files, FRED, SEC, DBnomics |
| **Gate 1** | Shown: the review of price sources; the frame by stratum; entries possible by year; the survivorship gauge; per measure the months covered, first month, jurisdictions; companies with each anchor item by year; cost of each candidate in requests, bytes and days. The student decides: the question in final wording; the price source; the split (0.2); the frame (which rows count); what to do with months before 2010; strata and the first allocation; measure families and jurisdictions of the pilot; the baseline story, the predicted form of the price range, and the horizons; validation by company, by blocks of time, or both; the thresholds of 3.4 | Stop |
| 3 First batch, training side only | The designed sample of section 5: monthly prices, company facts, alignment into entries; then the tests of section 7 | The price module is built now; 30 days of 25 requests on the free key |
| **Gate 2** | Verdicts per family and stratum; the classes of 7.4; the selection of 7.5; forecasts for what is not sampled yet. The student funds cells and sets the next allocation | Stop |
| 4 Scale-up | Collectors only for funded cells; the SEC bulk facts file read as a stream; the test-side sample downloaded and checked as bookkeeping | By budget |
| 5 Gaps, biases, widening | Gap and bias analysis; search for further machine-readable sources for the gaps; second value analysis; **Gate 3**: forecasts against findings, then widen or stop | Analysis folder |

Approval of this plan takes Alpha Vantage as the provisional price source for Stages 1 and 2, which ask it for two list files and for no price. Those two requests with the student's key are made only after the student has said that the commercial-use criteria of its terms do not apply to them (section 17); until then Stage 1 runs on the SEC's lists alone. The price source of Stage 3 is the student's decision at Gate 1.

Where this differs from the student's own outline (given as opinion): list counts come before the first collection; the first batch is a random draw inside the very complete stratum plus small draws from the rest of the frame, instead of the most complete companies alone; and a value test comes before the widening.

## 5. The sample after the split is fixed

- Strata from list data and availability counts: exchange; active or delisted; period of listing (before 2000, 2000 to 2009, 2010 on); SEC reporter with tagged facts or not; domestic or foreign filer; home economy group; size class as the SEC files it.
- The very complete stratum is defined by a rule on census counts (3.4), and companies are drawn at random inside it. Picking the most complete companies by hand would add a second selection that no weight can undo.
- First batch, proposal: 220 symbols for the very complete stratum, 12 other strata of 30, 5 probes of 30, 20 for repeats. The draw is made by a program with a recorded seed; each company's draw probability is stored; the weight is one over that probability.
- Later batches: symbols go to strata in proportion to stratum size times measured spread, divided by the square root of the cost per company, with the minimum of 30 kept. This minimises the spread of a frame-wide mean for a fixed budget (checked against a search over all allocations in an illustration with assumed spreads).
- The test side gets a sample by the same design, downloaded before the final test (Stage 4). Until the student's order it is touched by bookkeeping reads only.

## 6. Metrics

Counted on training-side entries inside the window unless said otherwise.

- Completeness: months covered per measure and jurisdiction or company (of 960); first and last month; longest gap; share of entries with a value; share of entries complete for a set of measures; entries and usable measures by start year.
- Accuracy: share of values that agree between two sources, shown first as the distribution of relative differences; accounting identities and unit checks; size of revisions where vintages exist.
- Precision: native frequency; digits as published; whether the period of validity is known exactly.
- Skew: share of the frame's stock-months covered by evidence (strata with at least 30 sampled companies); sample share against frame share per stratum; effective number of companies after weighting; the survivorship gauge; shares of entries by jurisdiction, sector and decade; whether a missing value goes with exchange, sector or period.
- Value: the gain and its placebo centre and floor, per stratum and weighted to the frame; the spread between strata; the range for a stratum not yet sampled.
- Cost: requests, bytes, days under an allowance, tokens (from the application's usage report where it gives them, else marked unknown).

## 7. Tests and selection rules

### 7.1 Filters (each must pass)
- Permission: the terms record allows saving, modelling and the planned publication of results.
- Accuracy: a named producing institution or a documented compilation; agreement with a second source where one exists and both sources' terms allow the comparison; identities and units pass; the period of validity is known for every value.

### 7.2 The value test
- Gain per company on held-out training-side folds, with its placebo centre, noise floor and range (0.3).
- Last month's price range as a measure for next month's range is the positive control: the test must show its gain.
- Gain by decade (stability) and the gain from the missing-value flag alone.
- With a split by company, training-side and held-out companies share the same months, so any month-level series can act as a tag of the month (the simulation in 0.3). The matched placebo measures this instead of arguing about it. Validation by blocks of time removes it at the price of fewer independent months. The choice is the student's at Gate 1.

### 7.3 Adjusting for the skew of the first data
1. **Weights.** Every frame-wide number uses the draw weights; the unweighted number stands beside it.
2. **Pooling across strata.** Each stratum's true gain is taken as drawn from a common distribution with a mean and a spread between strata; an estimate from a thin stratum is pulled toward the mean in proportion to its noise. In a simulation the top 5% of raw estimates averaged 0.140 while their true gains averaged 0.052; the pooled values averaged 0.052.
3. **Range for a stratum not sampled.** It uses the spread between strata as well as the spread of the mean. In a simulation the range of the mean alone held a new stratum's gain in 48% of cases where 90% was claimed; the wider range held it in 90%.
4. **Transfer test.** A whole stratum is held out; the gain found on the rest is compared with the gain in it.
5. **Balance table.** Very complete companies against the frame on everything the lists show.
6. **Replay tests, which need no new data.** Survivor replay: on months from 2010 on, where delisted stocks exist, gains are estimated again after removing companies that later ended; the change estimates what survivorship does to gains before 2010. Completeness replay: in the very complete stratum, measures are hidden in the pattern of the other strata; the change shows how much of a difference between strata is missing data.
7. **Mapping test.** For companies whose home economy is not the United States: the home economy's measures against the US measures, as two competing mappings.

### 7.4 Classes of a measure family at a gate
- General: gain shown in the very complete stratum and frame-wide, no change of sign between strata.
- Local: gain shown only in the very complete stratum; elsewhere cannot tell. Next target: the same family in the other strata, if one batch can settle it by the sample-size formula; else kept as local with the caveat.
- Mixed: gains of opposite sign between strata. The family stays and enters with the stratum as a second input.
- Set aside: no gain worth collecting, everywhere. It goes to the register of section 8.
- Unknown: cannot tell anywhere. It goes to the exploration list.

### 7.5 Selection
- Before values exist (Gate 1): rank by frame entries covered per unit of cost, after the filters.
- With values (Gate 2 on): for the candidate sets of families, a table of the paired score difference to the best set, its spread and the collection cost goes to the existing program `Data Downloads/Delegation tools/rows_equal_to_best.py methods --around difference --level 0.5`, which names the sets equal to the best and the cheapest of them. This is the delegation method applied to data.
- Budget: the exploration share by section 8; the rest in order of pooled gain times frame entries covered, per unit of cost.
- Stop: widening ends when the best remaining cell is equal to no gain under the student's bound, or a budget ends.

## 8. Exploration against the current belief

- Share: 20% of each batch's symbols and at most 20% of the analysis tasks.
- What is explored, by rule and in this order: (1) strata with fewer than 30 companies; (2) cells ranked by the upper end of their range instead of the middle; (3) for each family set aside or local, one opposite specification from a list logged in advance: another horizon (1, 12, 36, 60 months), another comparable form (change over one to five years, a ratio, a deviation from trend, a rank), another population, an interaction with sector or debt, another mapping; (4) the negative controls: if raw growth of output "works" here, suspect a tag of the month before a discovery; (5) expensive families by probes of 30 companies. Off-balance-sheet items and revenue by region are not in the SEC's data APIs, which hold only facts for the entire entity, so they need the filings' detailed data; a probe measures feasibility, completeness and cost per company before anything is built.
- Cheap first: economy-level measures cost few requests, so they are collected broadly in Stage 2 and exploring them costs analysis only.
- Register of what was set aside: what was tried, on which set, the range found, what that rules out in plain terms (for example "no gain larger than 0.45 spreads between companies"), and the condition for re-entry (a new stratum, period or source). Its count feeds the control of false discoveries.
- Yield: decisions changed per unit of exploration. After two gates without a changed decision the share falls to 10%; it does not fall further while a stratum has fewer than 30 companies.

## 9. Measure families in the first scope

What research is said to have found comes from the student's saved document (another model's answer) and my memory. None of it is verified; Stage 2 fetches the sources before a statement guides a decision.

| Family | Level | Comparable forms to collect | Said by research | Source and cost |
| :- | :- | :- | :- | :- |
| Policy and short interest rates | economy | level, change | surprises move prices; short yields among the few lasting predictors | FRED; BIS policy rates; cheap |
| Long rates and the slope of the yield curve | economy | long minus short | priced risk | FRED, OECD, IMF; cheap |
| Inflation | economy | 12-month change, surprise proxy | priced; negative for surprises | FRED, IMF, BIS; cheap |
| Credit spreads | economy | corporate minus government yield | strong for index and cross-section | FRED, after the copyright field is read; cheap |
| Private and household credit | economy | ratio to output; change over 3 to 5 years | lower returns and crash risk 1 to 3 years after booms | BIS credit files; cheap |
| Government debt to output | economy | level, change | moderate, long horizons | FRED, IMF, compilations; cheap |
| Income, consumption, profit share | economy | real disposable income in ratios, profit share | weak in levels, stronger in ratios | FRED; cheap |
| Output and labour | economy | real growth, industrial production, unemployment | weak in levels: the negative control | FRED; cheap |
| Housing, trade, money, exchange rates | economy | starts, balance to output, growth of aggregates, rates | some releases move prices | FRED, BIS; cheap |
| Size and valuation | company | size rank; book equity and earnings against market value | strong in the cross-section | SEC facts and entries; medium |
| Profitability | company | margins; income and cash from operations against assets | strong in the cross-section | SEC; medium |
| Investment | company | capital expenditure and research spending against assets; asset growth | strong in the cross-section | SEC; medium |
| Debt | company | debt against assets, interest cover | conditional | SEC; medium |
| Shares issued and payouts | company | change in shares, payouts against income | strong in the cross-section | SEC; medium |
| Off-balance-sheet items, revenue by region | company | commitments, leases and guarantees against assets; shares of revenue by region | unknown to me | filings' detailed data; expensive, probe first |
| Past price range | entry | last months' range and its change | the positive control | the entries; free |

A company can map to several jurisdictions: home economy, place of listing, state. Which mapping feeds the entries is a documented rule the student chooses at Gate 1.

## 10. Units and comparable forms

The aim: a difference between jurisdictions or companies must come from the economy or the business, never from the unit a number happens to be printed in.

1. **Keep what was published.** Every value is stored as published, with its unit record (0.4). Conversions are derived columns with the recipe beside them; nothing is overwritten.
2. **Prefer comparable forms to conversions.** A ratio of two amounts in the same currency and period (a margin, debt against assets, credit against output) is free of currency, scale and, nearly, of inflation. So is a growth rate, a rate in percent per year, a difference of rates, and a rank inside a reference group. Fewer conversion steps mean fewer sources of error; an exchange rate adds noise of its own.
3. **Convert only where an amount must stay an amount** (size). The chain is: scale to units; currency by the exchange rate of the same period (the average for a flow, the end of period for a level); constant prices by a deflator with a fixed base year. Each converted value carries the rate, its source and its date.
4. **Check that the unit does not drive the result.**

| Difference | How it is handled | How it is checked |
| :- | :- | :- |
| Currency of amounts | ratios need no conversion; amounts go to the common unit by the chain above | invariance test: one jurisdiction's amounts multiplied by a constant must leave every comparable form unchanged |
| Scale (units, thousands, millions) | read from the unit record, brought to units | jumps by a factor of 1,000 or 1,000,000 inside a series are flagged |
| Inflation | growth in real terms (deflated by the home economy's price index) or relative to the home economy's nominal growth | a change of base year must leave growth unchanged; dates of currency redenomination are flagged |
| Period length (quarter, half-year, year, year to date) | flows brought to twelve trailing months from each fact's start and end date; levels taken at period end | the quarters of a year must sum to the year |
| Fiscal years that end in different months | mapped to calendar months by the period covered (the student's rule, cell 44) | counts of months covered per fiscal year |
| Index base years | changes are used, never levels | as for inflation |
| Rates stated per month or per year, in percent or in fractions | one definition, computed by the pipeline from levels | range check per series |
| Seasonal adjustment | 12-month changes; adjusted and unadjusted series are never mixed inside one family and jurisdiction | flag in the unit record |
| Definitions (national against harmonised unemployment; US, international and Chinese accounting standards) | one compiler per family across jurisdictions where one exists; a table of matching concepts; known differences are flagged, not hidden | gains per stratum, the completeness replay and the mapping test of 7.3 |
| Numbers per share, and splits | totals and ratios instead of numbers per share; months with a split inside are flagged | the ratio of adjusted to unadjusted close must be steady inside a month |
| Price currency differs from reporting currency (foreign companies listed in the United States) | ratios inside the statements need nothing; a ratio of a statement amount to a market value converts the statement side at the period's rate | marked in the table; invariance test |
| Entries in different currencies and price levels | the predicted quantity is in a form free of units, for example the log of highest over lowest price; which form is the student's model decision | none needed for a ratio inside one month |

5. **Inside a model.** Inputs are standardised with constants fitted on the training side. A test changes the unit of one input and requires the gain to stay the same. Each verdict is computed for more than one comparable form (ratio, rank, converted amount); a verdict that changes with the form is reported as depending on the form.
6. **What units cannot repair.** A difference in definitions or accounting rules is a difference in meaning. It stays flagged in the unit record, and a family that behaves differently by jurisdiction is reported as mixed (7.4), not forced into one number.

The census of SEC facts asks for every unit of measure, so that companies reporting in another currency than the US dollar are counted.

## 11. Price sources and allowances

### 11.1 The route
The student chose another price source than Tiingo. By the readings of 1.1 the only candidate whose terms allow saving and modelling for personal research is Alpha Vantage. Yahoo Finance, Google Finance and PSE EDGE do not, as read today; PSE EDGE and Google would need written consent, and Yahoo's main terms are unread. Stage 0 repeats the readings with records and reviews the further candidates of 1.1. Gate 1 decides.

### 11.2 What a larger allowance changes, by stage

| Stage | Free key (25 requests a day) | Unlimited key for a verified educational project, or a paid plan |
| :- | :- | :- |
| 0, 1, 2 | no difference: two list requests in all | no difference |
| 3 First batch | 750 symbols in 30 days; 220 companies in the very complete stratum find a gain of 0.17 spreads between companies; other strata find 0.45 | all of the roughly 16,100 stock rows, in days if the key's rate allows (not known until tested); if four fifths of them went to the training side (the share is the student's decision at Gate 1), about 12,900 stock rows would find a gain of 0.02 spreads between companies (companies are fewer than rows where one issuer has several rows; Stage 1 counts them); thin strata are thin only where the frame is thin |
| 4 Scale-up and the test-side sample | 750 symbols for every further month; the whole frame in about 21 months | done with the first batch |
| 5 Widening | each new draw costs days | each new draw is free |

Alpha Vantage's paid plans were not read today (their prices, their limits, and whether their terms differ); Stage 0 reads them.

So the stages that gain most are 4 (scale-up and the test side) and 3 (the first batch). With an unlimited key the design of section 5 stays and its sizes change: the first analysis uses a drawn sample, and the companies outside it become the set on which findings are confirmed.

### 11.3 A paid Tiingo plan, should the student return to it
The student asked which stages would gain most. By its terms as read today the answer has two parts. First, the free plan cannot serve any stage that saves or models prices, so a paid plan would be a condition for Stages 3 to 5, not a speed-up. Second, with a paid plan the gains are those of the right-hand column above, with these costs: every price and every entry is deleted when the plan ends, so all analysis of entries must fall inside the paid months, or the data is fetched again in a later paid month; trained models and their outputs stay with the student and may not be made available to others; results may be kept and shared only where they cannot give prices back; Tiingo prices may not be used to confirm another price dataset; and my reading of Tiingo data needs the student's Claude account to be set not to train on conversations. The pipeline would treat Tiingo as a source of the keeping class *keep-private* with a purge step.

## 12. Reproduction within the terms of each source

1. **Programs write every number.** A reported number comes from a program run, never from typing. Each run writes a run record: the command and its parameters, the seed text, the git commit of the programs, the versions of Python and of every library, and the hash of every input file.
2. **What may be kept decides how a number is reproduced** (the keeping class of 0.5).
   - *keep*: the raw file stays, with its hash. The number is reproduced exactly from disk, by anyone who has the file.
   - *keep-private* (price values): the raw file stays on this computer and is never committed. The number is reproduced exactly here. Someone who clones the repository fetches the files with their own key and compares row counts and hashes with the index; where the provider has changed its data since, the difference is reported.
   - *no-keep*: the program reads the source into memory, writes nothing, and prints only what the terms allow. The recipe is recorded; the result is not. Such a number is reproducible only as long as the source serves the same content, and the report says so. No source of this class is planned.
3. **Fixed steps, same result.** One seed text per run; every random step (the draws, the placebo copies, the resampling, the folds) takes its own named stream derived from the seed, so adding a step does not shift the others. Inputs are sorted by key before any draw or fit. Nothing depends on the order of a set, a dictionary or a folder. Runs whose outputs are compared bit for bit use one thread for numeric libraries. Clock times are never part of compared content.
4. **Where exact equality cannot be had** (another computer, another library version), the comparison uses a stated tolerance, and the run record shows which versions differ.
5. **Replay.** `run_data_pipeline.py --replay <run record>` runs a stage again from the recorded inputs and compares the outputs. A difference is a warning with a report; it never blocks a run.
6. **Sources that revise their data** (FRED, the SEC's nightly bulk files): the processed table keeps the date of the fetch. A new fetch reproduces a number only up to the revisions, and the report says which.
7. **Criteria are data too.** Thresholds, the list of opposite specifications, the strata rule and the split rule are written to a parameters file and logged before the numbers they judge are computed; the run record holds the hash of that file.

## 13. The pipeline

Folders under `Final Project/AI-designed Investment Models/`:

- `Data pipeline/` (tracked): `run_data_pipeline.py`, the one script whose `main()` parses arguments and calls the rest; `core/` (repository root found at run time, registry, download index, bounded and paced fetch, keys, sides, units, retention, periods, table writers, budgets, seeded streams, run records); `sources/`, one module per API shape (static files, FRED, SEC EDGAR, DBnomics first; Alpha Vantage and OpenFIGI at Stage 3; SDMX for IMF, OECD, ECB, Eurostat, and World Bank, BLS, BEA only if a gate funds them); `stages/` (key check, plan, census, draw, fetch, process, align, verify, replay, catalog); `Source registry.tsv`; `tests/` with made-up fixtures labelled "simulated".
- `Data analysis/` (tracked programs, apart from the pipeline): coverage, agreement, skew, units, value tests with the placebo builders, replay tests, the register of what was set aside.
- `Data Downloads/Pipeline data/`: `raw/` and `processed/` (ignored by git), `Download index.tsv` (every request: address with any key replaced, time read from the clock, status, bytes, SHA-256, path or "deleted after processing") and `Dataset index.tsv` (every processed table and the downloads it was made from).

Every source module has the same four functions: plan the requests without fetching, fetch, process into long tables (source, series, kind and code of the entity, period start and end, value as published, the unit record, publication date if stated, status flag), verify. Planning, parsing, mapping periods to months, converting units, aligning and verifying are pure functions; the clock, the network and the disk are touched only by the fetch and write functions. One module runs alone with `--sources`, or all run end to end.

Arguments, for a person or an AI, also readable from a JSON file: sources, stages, measures, jurisdictions, entities, start and end month (refused outside the window), frequency, limits on requests and bytes, least free disk, the seed text, a dry run that prints the request plan, and `--delete-raw-after-processing`.

- **The registry** holds for every source its terms record, keeping class and allowance. The fetch step refuses a source without a terms record, and refuses to write raw files for a source of the class *no-keep*.
- **Sides.** The table of sides is written once by the split rule. Programs that analyse values load through one reader that returns training-side companies only. A reader for the test side exists only in the final scoring program and asks for the student's typed order.
- **No value on the terminal.** No program prints a price provider's value or a series of one security; programs print counts and statistics over many companies. This serves the lock, the providers' terms and the transcript alike.
- **Deleting raw files**: off by default; only for datasets the registry marks as read-once, only inside `raw/`, only after the processed table passed its checks; the index line stays, and the APA entry goes on naming the original address. No other program deletes anything.
- **Bounds**: responses streamed to disk in chunks under a byte cap; archives read member by member; tables written in parts; pacing per host from the registry (FRED 1 a second, SEC 2 a second, Alpha Vantage 25 a day counted across runs); one run per host at a time; a refusal is recorded and never worked around. An answer that reports a used-up allowance is recognised and not stored as data.
- **Keys and the SEC declaration**: keys are read from `Secrets/` at the moment of a request, sent in a header where the provider documents one, never printed or recorded; an address that carries a key is recorded with the key replaced. The name and address the student gave for the SEC go into a file in `Secrets/` and are sent to SEC hosts only; they appear in no tracked file, log entry or index.
- **Sources that only a browser reaches** (the student named this possibility): such a source gets a module whose fetch step is done by hand in the built-in browser, by the AI or by the student, and only where the terms record allows saving. Each page read is saved as text with the same index line (address, time read from the clock, bytes, hash), so that every later step is the same program as for other sources. A bot check or a sign-in is never worked around: the student is told and decides. Where a script reaches the same content, the script is used.
- **Libraries**: the standard library and what is installed. A further library is installed only when a module needs it, under the student's permission of 20:37:41.

Reused, not rewritten: the fetch rules of `Data Downloads/Download tools/fetch_pages.py` (`seconds_still_to_wait`, redirect limit, record line), `find_passages.py`, `Reference tools/check_reference_list.py`, `Record tools/add_log_entry.py` and `student_messages.py`, `Delegation tools/rows_equal_to_best.py`. The earlier variant's programs in git at f1b663c (`download_gate.py`, `price_collection.py`, `split_tool.py`, `collection_coverage.py`, `exchange_rates.py`, `resolve_non_material_changes.py` and others) are read as references for solved problems; no earlier file is restored.

## 14. Helper files

- `File_and_Folder_Catalog.md`: written by the catalog stage. It finds the repository root at run time (git, else the nearest parent holding `.git`), writes every path relative to that root, takes each description from the file's first docstring line or a small table for other files, and its check mode fails when a reusable file has no line or a line has no file. Run at the end of every task.
- `Data Sources.md`: APA entries written from the registry and the download index, checked with `check_reference_list.py`; it holds the terms record of each source.
- `Delegation tools`: left where it is and listed in the catalog. A move would change the six helper files, two lines of the rule file, nine lines of the README and two test paths, with no gain in accuracy.

## 15. Who does what (the delegation rule)

Fetching, counting, converting, drawing samples, building placebo copies: programs. Finding passages: `find_passages.py`. Facts from sources: fetched and read. Answers from one long document against stated criteria, such as a terms document: `long-document-reader` (opus, high). Pipeline and analysis programs with tests: `program-writer` (fable, high), one complete brief per module, built only when a gate funds it. Analysis tasks on training-side data: `data-analyst` (fable, high). The research register from many pages: `many-files-reader` (sonnet, max). Reasoning and the steering of the stages: the main conversation; a second derivation by `blind-checker` (fable, max) where a gate decision rests on a derivation. Every helper report is checked against files before use. No helper was started for this plan: plan mode forbids the record that the hook writes for every helper call. So today's readings of terms were made by me, and Stage 0 has them done again by the helper.

## 16. Points where instructions and data pull apart

One needed the student's choice and has it: the plan's price side rested on a free plan whose terms forbid saving its data; the student chose another source. The others, none irreconcilable:

- The cap begins in 1946; with a source that may be kept, entries begin about 2000. Earlier months would need a paid or printed source.
- A window as wide as possible against results that apply to the whole frame: months before 2010 are survivors' months. Options at Gate 1: analyse from 2010 on; use earlier months with the flag and the survivor replay.
- As many jurisdictions as possible: the listing files cover US exchanges; other jurisdictions enter through home economies and through economy measures, until another source passes the review.
- Very complete first against generally applicable: answered by sections 5 and 7.3; what stays unanswerable is said in 3.5.
- Value analysis needs prices; the locked test set comes first.
- Market indexes and published research rest on prices of all companies, also of the test side. Default: used only with this caveat stated; the student may exclude them.
- Earlier rule "no program deletes on its own" and the read-once deletion: reconciled by the explicit argument and the registry mark.
- Reproducing perfectly against terms that forbid keeping: reconciled by the keeping classes of section 12; where a source forbids keeping, the recipe is kept and the limit is said.

## 17. Needed from the student

- Corrections, if any, of three readings: the permission's first sentence and my three stricter points (0.2); that I add nothing more to the running list (section 2).
- Alpha Vantage: whether the commercial-use criteria of its terms apply to the student (employment by or affiliation with a financial adviser, bank, money manager or broker-dealer is one of them); and whether to ask Alpha Vantage to verify the project as educational. I can draft that message; sending it is the student's.
- PSE EDGE: whether to ask the exchange for written consent. I can draft the request.
- Yahoo Finance: its main terms are unread because the address was declined; open or allow it, or leave Yahoo out.
- The earlier variant's files in the repository's history hold tables that name symbols with the first and last dates of price files of the providers of that time. By their column names they hold no price values; I read column names of 70 of 94 tables, not their rows. Whether that history is checked against the providers' terms is the student's call.
- At Gate 1: the decisions listed in section 4.

## 18. Verification

- Tests of every module pass under Python 3.14.10 (`-I -B`) and, for standard-library modules, under 3.10.12; fixtures are made up and labelled.
- `run_data_pipeline.py --dry-run` prints the request plan and fetches nothing; a second run of a finished stage fetches nothing new; `--replay` of a finished stage reports no difference.
- Each number of section 1.2 is reproduced by the census stage with a line in the download index.
- The draw is reproduced from its seed; the weights of a stratum sum to the stratum's size; adding a random step leaves the other streams unchanged.
- The analysis programs are first run on simulated data with a planted gain and with none, labelled simulated: the planted gain is found; no-information families rise above their floor in about 5% of cases; the corrected "no gain" rule sets aside about 80% of them at the design size and about 5% of families whose gain equals the smallest gain worth collecting; the wider range holds a new stratum in about 90% of cases.
- The placebo builders: copies have the persistence of the original within a stated tolerance and no correlation with it on average; a reassigned copy keeps every series intact.
- Units: multiplying one jurisdiction's amounts by a constant leaves every comparable form and every gain unchanged; a planted jump by a factor of 1,000 is flagged.
- The side reader refuses a test-side company; a planted test-side identifier in a training request is refused.
- `rows_equal_to_best.py methods` gives the hand-computed answer on a small made-up table of sets.
- The catalog check passes; `check_reference_list.py` passes on `Data Sources.md`; `check_helper_files.py` still prints `helpers_compared 6 agreeing 6`.
- Planted faults: a key inside an address, a response over the byte cap, a start month before 1946, a delete request outside `raw/`, a fetch for a source without a terms record, a printed price value are each refused or caught by a test.
- Before any commit: nothing else staged, staged files scanned for keys, addresses and the home path. Nothing is pushed without the student's word.

## 19. First steps after approval

1. `Record tools/student_messages.py` gets a small change with tests, so that it also sees words the student gives when a plan is returned and answers typed into a question dialog. Then the log entries: the student's messages since 17:16:38, my findings, the mistakes found (the "no gain" rule, the sentence on the test set, the unread terms), and this plan's rules, so that they are logged before any number is seen. Memory notes. Nothing is added to the running list.
2. The file for the SEC declaration in `Secrets/`.
3. Stage 0: the brief to `program-writer`; the review of price sources with records; catalog and registry written.
4. Key check; the census runs of Stages 1 and 2.
5. Gate 1 report with the numbers and the options. Stop.

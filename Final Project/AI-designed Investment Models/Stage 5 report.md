# Stage 5 report: what the search found, and the decisions that are yours

Written by the AI (Claude Fable 5.2) on 2026-11-25 at 17:46, on the student's order of 17:44 (decision record, entry 120). Nobody but the AI has checked it. It closes the approved plan (version 3).

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

How to read it:

- **It reports and lays out options. It recommends none.** The question, the guess, the model, what is locked away, and what results mean are the student's.
- **Checked numbers.** A number followed by an id such as [T1] is computed again by `Checks/check_stage5_report.py`. Numbers quoted from the two catalogues carry a pointer to their own check there.
- **Limits.** No measure was related to a share price. No model, simulation, split, score or ranking exists. The counts of section 4 come from one quarter of SEC filings and one list of tickers; they are not the final list of companies.

## 1. Your rulings in force

| Subject | Ruling | Entry |
|---|---|---|
| Who directs | You direct the analysis; the AI does limited, incomplete analysis | 34 |
| Forms of the question | "How much", "Price per profit", "Strategy contest" | 15 |
| Companies | U.S.-listed, broad, and other countries; free sources | 15 |
| Start | Companies from 2010 on; the gap before 2010 is accepted | 96 |
| What makes a measure appropriate | measures what is meant; available for the companies and years; comparable across industries and countries | 61 |
| Government debt | whole-government gross debt; BIS and IMF kept as two columns, never combined | 76, 100 |
| Private debt | three definitions kept, each tracked by source | 63 |
| Share pay and buybacks | share-pay expense as one measure; all buybacks as one measure of total cost | 76 |
| Company cash flows | one fiscal year and the last four quarters | 62 |
| Real wages | median and mean kept; PCE price index | 63, 77 |
| Spending by category | monthly tables where possible | 77 |
| Household income abroad | Europe and the OECD | 76 |
| Dropped | research spending; revenue by geography; all seven measures of the Gemini report | 87, 90, 107 |
| Strike or add | none | 96 |
| Profit (row added by the AI at 22:12 on 2026-11-25; ruled after this report) | "Define profit for a period as profits after all deductions for the period are applied." Measures needed for it are essential; a company whose profit cannot be calculated from disclosed figures is removed from all data sets. Details: `Measures catalogue.md`, section 2.3 | 189, 190 |

## 2. What was found, by kind of data

| Kind of data | Source that was sampled | What it gives | What is missing |
|---|---|---|---|
| Company statements with filing dates | SEC statement files and interfaces | tagged items for about 6,000 companies a quarter, each with its filing date; from 2009, broadly mid-2011 | one idea can sit under several tags; banks and insurers were not looked at |
| Share prices, dividends, splits | Tiingo and Alpha Vantage, free keys | month-end prices, including tickers that ended | reused symbols return the wrong company; terms of use for publishing derived numbers unread |
| Shares and market value | SEC tags; price times shares | share counts per filing | **no ready key from an ended ticker to an SEC company number** |
| Industry, country, leaving dates | SEC files and the index of all filings | an industry code on 97% of filings; forms that mark leaving an exchange | bankruptcies not searched |
| U.S. economy | FRED, BEA monthly file | monthly and quarterly series back to 1947 or 1959 | FRED answers only in the browser, not to scripts |
| Other countries' economy | World Bank, BIS, IMF, Eurostat, OECD | yearly series for 100 to 200 countries; quarterly debt for 42 | publication dates of past values; household income outside Europe and the OECD |
| Exchange rates | BIS, World Bank | yearly averages, about 180 to 190 areas complete for 2010 to 2024 | monthly values not fetched |
| Market return, risk-free rate | Kenneth French's library | monthly, United States | other countries |
| Companies outside the U.S. | SEC foreign filers; European filings index; Philippine exchange site | about 100 foreign annual reports a quarter at the SEC; European filings from about 2021 | Philippine statements are documents, not data; Japan and Korea need a key |

Details and counts: `Measures catalogue.md`, `Rulings on measures and what followed.md`, `Data source catalogue.md` (sections 7 to 11).

## 3. The gaps that matter most

1. **Ended tickers cannot yet be tied to company statements.** Of the Tiingo tickers that ended since 2010, 3.7% appear in the SEC's current ticker list (catalogue, check D18), and a match there may be another company. Until a key exists, companies that ended drop out of any table that needs both a price and a statement. That would leave a set of survivors.
2. **Different clocks.** Prices are monthly, statements quarterly, most country series yearly.
3. **A short common window:** 202 [T40] months from January 2010 to October 2026, which is 16.8 [T45] years.
4. **Today's figures only** for series outside the United States: what was known on a past date is not stored in the sources read.
5. **No link from a company to the countries it depends on,** since revenue by geography is dropped; a company gets the indicators of its country of listing or reporting.

## 4. Counts for the choice of what is locked away

These counts describe candidates. They decide nothing.

### 4.1 Companies, by labels that could serve as strata

From the SEC's statement file for the third quarter of 2026: 6,008 [T1] companies filed in that quarter.

| By industry division (first two digits of the industry code) | Companies |
|---|---|
| Manufacturing | 2,106 [T2] |
| Finance, insurance, real estate | 1,591 [T3] |
| Services | 1,019 [T4] |
| Transport and utilities | 391 [T6] |
| Mining | 261 [T5] |
| Retail trade | 234 [T7] |
| Wholesale trade | 117 [T8] |
| Construction | 72 [T9] |
| Farming, forestry, fishing | 32 [T10] |
| No code | 185 [T12] |

| By the SEC's size category of the filer | Companies |
|---|---|
| Large accelerated filer | 2,056 [T20] |
| Accelerated filer | 743 [T21] |
| Non-accelerated filer | 3,170 [T23] |
| None stated | 39 [T25] |

| By other labels | Companies |
|---|---|
| Business address in the United States or not stated | 5,579 [T15] |
| Business address outside the United States | 429 [T14] |
| Fiscal year ends in December | 4,871 [T16], which is 81.1 [T17] % |

- **Small groups:** farming has 32 [T10] companies and construction 72 [T9]. With a test share of one in five, farming would put about six companies on the test side.
- **Finance is the second largest group,** and the catalogue has no measures made for banks and insurers.
- **One quarter is not the population.** Companies that ended before mid-2026 are not in this file; the full list needs all quarters since 2010.

### 4.2 Price histories, by length

From Tiingo's list: 42,899 [T30] U.S.-dollar stock tickers have prices inside January 2010 to October 2026; 19,281 [T31] of them ended in that time and 23,618 [T32] still run.

| Length of price history inside the window | Tickers |
|---|---|
| at least 1 year | 35,984 [T33] |
| at least 3 years | 28,496 [T34] |
| at least 5 years | 23,870 [T35] |
| at least 10 years | 12,686 [T36] |

A ticker is not a company: one company can have several, and a symbol can be reused.

### 4.3 Time

| Holding period H | Periods of that length that fit into the window without overlap |
|---|---|
| 1 year | 16 [T41] |
| 3 years | 5 [T42] |
| 5 years | 3 [T43] |

- A fifth of the window is 40 [T44] months.
- A textbook read for the plan (Hyndman and Athanasopoulos) says the test set should ideally be at least as long as the longest horizon. With H of 5 years that is 60 months of the 202 [T40], and it leaves two periods of 5 years for training that do not overlap.

## 5. The lock: three ways, with what each costs

You approved one master split (entry 33). Still yours: the unit, the share, the strata, and when it is opened.

| Lock by | What it means | What it tests | Cost, from the counts above |
|---|---|---|---|
| Company | all rows of a company are on one side | a company the model never saw, in years it did see | small industry groups get few test companies |
| Time | test rows lie after a cut date | a period the model never saw, for companies it did see | with long holding periods, few periods remain for training |
| Both | test rows are test companies after the cut date | a new company in a new period | the fewest rows of the three |

Rows whose holding period crosses a cut date belong to neither side and would be left out and counted.

## 6. Two issues laid out, not decided

1. **AI tools have read the market's past.** In the "Strategy contest", an AI tool that designs a strategy was trained on text up to some date. A test period before that date is not unseen by the tool, even if it is locked away from you. Only data after the latest training date of every tool is new to all of them, and that stretch is short.
2. **Overlapping periods are not independent.** The course's score multiplies likelihoods, which assumes independent observations (W3). Five-year price changes measured every month overlap almost entirely, and companies' prices move together on the same dates. Counting such rows as independent would make a model look more certain than it is.

## 7. Decisions that are yours

In the order in which later steps depend on them. The AI recommends none.

1. **The key for ended companies:** whether the AI tries to build one (by company name, from the SEC's records and Alpha Vantage's list), or ended companies are left out and the result is stated as covering survivors only.
2. **Holding periods H,** given the table of 4.3.
3. **What "price change" includes:** dividends or not.
4. **The lock:** unit, test share, strata, minimum companies per stratum (sections 4 and 5).
5. **Countries beyond the United States:** which tier of the catalogue's section 9.8, if any.
6. **Banks and insurers:** kept with the current measures, kept apart, or left out.
7. **Room on the disk** if all quarterly statement files are wanted: 7.5 GB are free, and the total size of about 67 files was not added up.
8. **Your reading of two sentences:** whether "drivers or share price" in your goal means "of"; and what "comparable training data" means (the AI's proposed meaning is in plan version 3, section 6).
9. **The guess and the model.** Not proposed here.

## 8. What was not done

- The plan's full check sheet for each source, and its rule of two sources per kind of data.
- Terms of use for most sources; whether numbers derived from Tiingo's free plan may be published.
- A key from tickers to companies; a list of all companies since 2010; counts per stratum over all quarters.
- Any relation between a measure and a price; any model, simulation, split, score or ranking.

## 9. Your rulings on this report

Added at 18:03 (decision record, entries 126 and 127).

| Point | Your ruling | What follows |
|---|---|---|
| Companies that ended | Try to build a key by name | First trial in `Data source catalogue.md`, section 12 |
| Holding periods | 1 month, 3 months, 1, 2, 3, 4 and 5 years | Table below |
| "Price change" | Price change only; dividends are left out. **Changed at 18:07:57: both are tracked, see section 10** | |
| The lock: unit | By company | All rows of a company are on one side |
| The lock: strata | Industry division | Ten groups; counts in section 4.1 |
| Companies outside the U.S. | All companies with enough disclosures and comparable financial reports; U.S. dollars as the baseline, adjusted for inflation; watch for changes that come from converting units | Open inside it: what counts as "enough" and "comparable"; which exchange rate and which price index |
| Banks and insurers | Decide later | Open |
| The goal's wording | "drivers of share price" | The misquote of entry 39 is settled: your sentence means "of" |

**Holding periods you chose, against the 202 [T40] months of the window:**

| Holding period | Periods that fit without overlap |
|---|---|
| 1 month | 202 [T40] |
| 3 months | 67 [T46] |
| 1 year | 16 [T41] |
| 2 years | 8 [T47] |
| 3 years | 5 [T42] |
| 4 years | 4 [T48] |
| 5 years | 3 [T43] |

**Three facts that bear on these rulings:**

- **Price change without dividends** leaves out part of what an owner received. Two companies with the same total return but different dividend habits will show different price changes.
- **A lock by company** tests companies the model never saw, in years it did see. It does not test a period the model never saw. The first of the two issues of section 6 (AI tools have read past markets) is not addressed by this lock.
- **Converting to U.S. dollars** puts exchange-rate moves into every figure of a foreign company. A profit that is flat in its own currency changes in dollars when the rate changes. Your caution names this; how it is handled is open.

**Still open after these rulings:** the test share; the minimum number of companies per industry division; when the test set is opened; banks and insurers; "enough disclosures" and "comparable reports"; room on the disk; the meaning of "comparable training data"; the guess and the model.

## 10. Change of 18:07:57: prices with and without dividends

Added at 18:08 (decision record, entries 130 and 131).

**Your ruling:** both are tracked: the price change, and the price change with dividends taken into account. You will judge the usefulness of the models or simulations and the confidence they have in their predictions.

**Does this change the AI's questions or next steps?**

- **Next steps: no.** Nothing built so far depends on the choice. The key for ended companies, the list of companies and the lock are the same for both outcomes.
- **Data: no new source.** The Tiingo files on disk hold, for each month, the price as traded, a price adjusted for splits and dividends, the cash dividend and the split factor. The second outcome comes straight from the adjusted price. The first needs a price adjusted for splits only, which the files do not hold as a column; it would be computed from the traded price and the split factors. That is one small calculation to add, with a check.
- **Questions: two are added, one fact falls away.**
  1. **Which outcome is scored.** "Track" can mean that both are scored, each on its own, or that one is scored and the other is kept beside it. The two move almost together, so their two scores are not two independent pieces of evidence and are not to be added.
  2. **How confidence is stated.** To judge a model's confidence it must state one: a distribution for the price change, not a single number. That fits the course's "score" (the log10 likelihood of what happened) and its words "calibrated", "overconfident" and "underconfident". A model that gives only a number cannot be judged on confidence.
  - The fact of section 9 that a price change without dividends leaves out part of what an owner received no longer describes a gap, since both are tracked.
- **"Usefulness" is yours to define.** The AI proposes no measure of it. One fact: usefulness can only be judged against something, for example a simple baseline that every model must beat.

**Ruled at 18:09:27 (entry 133): both outcomes are scored, each on its own.** Every model or simulation then gets two scores, one per outcome, reported side by side under their own names. They are not added and not averaged, because the two outcomes are not independent.

**Unchanged and still open:** the test share; the minimum number of companies per industry division; when the test set is opened; banks and insurers; "enough disclosures" and "comparable reports"; the guess and the model.

**Changed at 18:09:42 (decision record, entry 136).** You wrote, while the AI was working: "Don't try to quantify usefulness. Just make sure model or simulation predictions can be measured. Model confidence is a nice-to-have and data that could provide it should be retained in the pipeline." What this changes above:

- **Usefulness:** the AI builds and proposes no measure of it. The sentence above about a baseline stays as a fact only.
- **Predictions must be measurable.** Every model or simulation must give, for each company, date, holding period and outcome, a prediction that can be set against what happened.
- **Confidence is welcome, not required.** The second question above ("how confidence is stated") is no longer a condition. What a model gives about its own confidence (a spread, a range, a probability) is kept beside its prediction and not thrown away.
- **One consequence to know:** a prediction that is a single number can be measured by its error, for example the root of the mean squared error, which you allowed in your order on other scores (entry 29). It cannot get the course's "score", the log10 likelihood, because that needs a probability. So a model without stated confidence can be compared with others on error, not on the course's score.

**Ruled at 18:10:58 (decision record, entry 138): models state distributions where possible.** A model or simulation is to state a distribution for each prediction, or to put out data from which one can be worked out and analysed (for example many simulated outcomes, or a spread around its prediction), whenever that is possible. Such output is kept in the pipeline. A model that cannot do this is still measured by its error.

## 11. The AI's questions after the rulings

Asked at 18:11 on your request (decision record, entry 139). In the order in which later steps depend on them. The AI recommends no answer.

**Needed before any data is locked away**

1. **The test share.** Which share of the companies of each industry division goes to the test side.
2. **Small divisions.** The minimum number of companies a division must have on each side, and what happens to a division below it (merged with another, or left out). Farming has 32 [T10] companies in one quarter.
3. **Banks and insurers.** In with the current measures, a group apart, or out. Finance is 1,591 [T3] of 6,008 [T1] companies.
4. **Opening.** Who opens the test set and at what point; the AI's reading is: only you, once, after all models to be compared are fixed.

**Needed before companies outside the United States are added**

5. **"Enough disclosures" and "comparable financial reports":** what a company must report to count, and under which accounting rules.
6. **The dollar baseline:** which exchange rate (the period's average, or the rate at the period's end) and which price index for inflation.

**Needed before the list of companies is built**

7. **The full key by name:** whether the AI fetches the SEC's index for every quarter since 2010 and matches all ended stocks, and how doubtful matches are treated (left out, or kept with a mark).
8. **Room on the disk** for all quarterly statement files, or reading them one at a time as streams and keeping only the items needed.

**About the AI's limits**

9. **Relating measures to prices.** You permit the AI limited, incomplete analysis and no full pipeline (entry 34). Does that still hold now that the plan is complete, and what is the next piece of work you permit: the split tool, the loader, a first table of companies and outcomes, or none yet?
10. **"Comparable training data".** The AI's proposed meaning: taken from the master training side and from the same processed tables; subsets and further processing allowed and declared. Confirm, or state yours.
11. **Evidence for other data.** You do not rule out a search for other data "if there is evidence that they could be beneficial or necessary" (entry 58): what counts as such evidence, and who judges it.

**Small points**

12. Three files wait unopened in the waiting folder (a duplicate and two partial files); may they be deleted.
13. The AI added `nyu.edu` to the hosts it downloads from; keep or undo.

**Not asked:** your guess and your model. They are yours to state when you choose; the AI proposes neither.

## 12. Your answers to the questions of section 11

Added at 18:26 (decision record, entries 143 to 146).

| Question | Your ruling |
|---|---|
| 1. Test share | one in five of each industry division |
| 2. Small divisions | no minimum; no division is merged or left out for its size |
| 3. Banks and insurers | decide later |
| 4. The test set | the AI may view it and run tests on it; nothing measured on it may influence what is done on the training side; parameters and hyper-parameters are set on training data and then applied to the test set |
| 5. Companies outside the U.S. | any with open machine-readable statements |
| 6. The dollar baseline | the period's average exchange rate; the U.S. PCE price index |
| 7. The full key by name | build it; doubtful matches are left out |
| 8. Statement files | read as streams; keep the items needed |
| 9. The AI's limit | it holds; permitted next: the key and list of companies, the split tool, the loader |
| 10. "Comparable training data" | the AI's proposed meaning is confirmed |
| 11. Evidence for other data | the AI may search when a gap blocks a step, and reports afterwards |
| 12. Waiting files | deleted |
| 13. The host nyu.edu | kept |

**Two facts that bear on these rulings:**

- **With no minimum, a small division has few test companies:** one in five of farming's 32 [T10] is about six. A result for such a division rests on few companies and will say so.
- **A test set that is read more than once is no longer unseen in the strict sense.** Your rule guards against it by forbidding any influence on the training side; the loader will record every reading so that this can be checked afterwards.


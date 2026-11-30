# Are changes of code necessary after the data check? What each finding needs, traced to its stage

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's question of 20:01 (decision record, entries 457 and 458): "Are any code changes necessary based on your checks and the errors or discrepancies you found?" and "Check if code changes are necessary to the upstream or earlier steps in the data pipeline, too." It is the AI's analysis. **Nothing was changed:** no program, no table, no rule. Every change named below is the student's to order.

Every number in the two tables was printed by `causes_upstream.py` or `weights_with_corrected_pairs.py` of this folder; `check_answer_numbers.py` builds the rows from the saved outputs and requires that this file holds them word for word.

## 0. In short

- **For the run of 2026-12-01: no change is necessary.** The price tool keeps limits that are stricter than the provider's page, and the order of the run is a fixed file.
- **Two things in the tables are wrong now** (findings 1 and 2): one value read from a report, and five cells that hold counts in a column of amounts. No measure built so far uses either.
- **Three rules need a change before the tables are analysed** (findings 3, 4 and 5): stages 4 and 6 choose a value without regard to its currency or to the filing of the row's other items, and the function that turns profits into outcomes pairs the wrong years for about one pair in a hundred and compares across currencies.
- **Nothing already done needs to be done again.** The two faults of finding 5 moved the weights that ordered the earlier fetch by 0.0013 at most.
- **One definition is the student's to rule** (finding 6): return on equity is above zero for a company with a loss and with equity below zero.

## 1. How "necessary" is read

A change is called **necessary** where, without it, a table holds a wrong value or a later step computes a wrong result. It is called **advisable** where the counts point to a cause but do not prove that a given row is wrong. A point is called **the student's ruling** where no program is at fault and a definition decides. These three words are the AI's reading of the question.

## 2. The findings, traced to their stage

| No. | Where it comes from | What the programs found |
|---|---|---|
| 1 | Stage 9, an agent's answer | The equity of company 794929 for 2018 is -753,598 in the table. The report's own lines give -69,208 and -6,151, which add to -75,359; the report prints the sum as "(75,3598)". |
| 2 | Stage 6, `unit_fits` | 5 values of the item C08 (purchase obligations) carry a unit that is no currency (aircraft, item, Decimal). They are counts, and they stand in a column of amounts. |
| 3 | Stages 4 and 6, the rule of choice | 698 rows of 366 companies have items in more than one currency. In 349 of them one currency has a fact for every money item (the U.S. dollar in 305); in 344 none has; 5 carry only a unit that is no currency. In 364 rows an item has facts in two currencies filed on the same day. |
| 3 | Stage 14, the four ratios | Of the 233 ratio cells that are empty because their two inputs are in different currencies, 137 would be filled if one currency were taken for both inputs; 96 would not. |
| 3 | Stages 4 and 6, from year to year | 155 companies have their profit in more than one currency over their years, and 150 their total assets. 173 of 102,059 pairs of consecutive years hold two profits in different currencies (149 companies). |
| 4 | Stage 6, the rule of choice | Total assets and equity come from filings of different days in 4,870 of 117,386 rows. Of the 201 rows in which equity is above total assets, 126 are such rows. For physical assets: 1,753 of 99,279 rows, and 184 of the 352 rows in which physical assets are above total assets. |
| 5 | `profit_outcomes` in `General tools/price_collection.py` | 704 companies have two fiscal year ends in one calendar year. The function files a profit under that calendar year, so 1,111 fiscal years are replaced by a later one, and 922 of 102,059 pairs (741 companies) are not two fiscal years that follow each other. |
| 5 | The same function | It compares two profits without a look at their currency: 135 pairs in 117 companies of the training side. The outcome of 115 of them changes, or falls below three pairs, when such pairs are left out. |
| 5 | Effect on single companies, training side | With both faults corrected, the share of years with a profit above zero differs for 306 of 10,452 companies, and the share of year pairs in which profit rose for 569 of 9,180. |
| 5 | Effect on the weights that ordered the fetch until 12:39 | home economy 0.0618 to 0.0617; industry division 0.0670 to 0.0663; size 0.2310 to 0.2297; kind 0.1621 to 0.1615; listing 0.0405 to 0.0402; rho 0.5642 to 0.5645. |
| 6 | Stage 14, return on equity | The ratio is built for 127,763 rows; 27,695 of them have equity below zero, and in 23,576 of those the profit is below zero as well, so that the ratio is above zero. |
| 6 | Stage 14, total assets | Total assets are exactly zero in 1,221 rows and below zero in 10. Return on assets is built on total assets below zero in 8 rows, equity against total assets in 10. |

### Finding 1: one wrong value. A correction is necessary; the way to make it is a small change

- The table `company values from report text.tsv` holds the number as a spot-check agent read it. The report's balance sheet prints the closing equity with a comma in the wrong place, and the same line gives the year before, which is the opening equity of the lines above it. The sum of the report's own lines differs from the table's value by a factor of ten.
- The checks of stage 9 look at the form of an answer and at whether its number stands in the row it cites. The digits of this answer do stand there. Those checks cannot see that the print is irregular.
- **What the AI would change:** (a) a small table of corrections with the reason for each, which stage 14 applies and names in a column, so that an agent's answer file stays as it was written; (b) in the form check, a mark for every number that the report prints otherwise than plain or with a comma before each group of three digits. The data check found 4 such numbers among 7,166: this one, which is wrong; one printed with blanks inside ("3,0 66 , 767"); one with a blank between the groups ("12 905"); and one followed by a decimal part ("32,231.0"). The AI reads the last three as right.
- The value is the student's to rule: the AI reads the sum of the lines as the right number and has not written it anywhere.
- The company is on the test side of the master split. The value is an input read from a report, not an outcome.

### Finding 2: five cells. A change in stage 6 is necessary, and small

- `unit_fits` in `General tools/find_item_values.py` takes as money every unit that is no ratio, not shares and not a pure number. So a commitment tagged as a number of aircraft stands in the column of purchase obligations as if it were an amount.
- **What the AI would change:** take as money only a unit of three capital letters. Stages 6 and 14 are then run again.
- No measure is built from purchase obligations yet (their use waits for a ruling), so no computed number is wrong today.

### Finding 3: currency. A rule in stages 4 and 6 is necessary before the levels or the year-to-year changes are analysed

- **The cause.** For each item and fiscal year, stages 4 and 6 take the value of the annual report that was filed first, in whatever currency that fact is. Where one report gives a value in two currencies, the one that stands first in the SEC's file is kept. Nothing ties the choice for one item to the choice for another, or the choice for one year to the next.
- **What is right in the tables today.** Stage 14 leaves a ratio empty when its two inputs are in different currencies, and writes "more than one currency among the items" into the column notes. No ratio is wrong.
- **What is not safe.** The level cells of such a row stand side by side in different currencies while the column currency names one. And a company's values can change currency from one year to the next, which no column of the company table shows; the item table has the unit of every value.
- **What the AI would change:** one currency for a company, chosen by a rule that the student sets (for example the currency in which most of the company's values stand, or the U.S. dollar where every item has it), applied in stages 4 and 6; a value that exists only in another currency is kept with its unit and marked. Then stages 4, 6 and 14 are run again.
- **Without touching stages 4 and 6:** stage 14 could write the currency of each money item into the company table, and an analysis could then leave out what does not fit. That repairs nothing but makes the mix visible.

### Finding 4: values of one row from different filings. A change is advisable

- Stage 6 chooses each item on its own. For most rows all items come from the annual report of that year. Where an item was first tagged in a later report, its value is the figure that the later report gives for the earlier year, which can be a restated one.
- The counts show an association, not a proof for any single row: rows that break a relation which a consistent balance sheet keeps (equity not above total assets, physical assets not above total assets) are far more often rows of this kind than rows in general.
- **What the AI would change:** in stage 6, take for each fiscal year the annual report filed first for that year and read every item from it; take a value from a later report only where the first lacks the item, and mark it. A lighter step is a column in stage 14 that says whether the inputs of a ratio come from one filing.

### Finding 5: the function that makes outcomes from profits. A correction is necessary before any analysis uses such outcomes; nothing done so far needs redoing

- `profit_outcomes` files a profit under the calendar year of its fiscal year end. A fiscal year of 52 or 53 weeks can end on January 1 and again on December 31 of the same calendar year; the first of the two is then replaced, and "this year against the year before" compares two fiscal years that do not follow each other. It also compares two profits without a look at their currency.
- **Used so far only for the order of the fetch.** The function gives two of the outcomes behind the weights of the price queue. With both faults corrected the weights move as the last row of finding 5 shows. The keyed draw, which orders the run of 2026-12-01, uses no outcome.
- **The same way of filing a year** is in three one-off programs of the earlier estimates: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/tier_c.py`, `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` and `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py`. `General tools/price_draw.py` uses the calendar year of a fiscal year end only to keep the years 2010 to 2025; it pairs no years. Their results stand in the notes as they were computed. The AI has not computed them again; the size of the effect on them is not measured.
- **What the AI would change:** pair two fiscal year ends only if they lie 350 to 380 days apart and their profits are in one currency, in one function that every later program uses.

### Finding 6: two definitions. The student's ruling

- **Return on equity with equity below zero.** A loss divided by equity below zero gives a ratio above zero. The builder's rule leaves a ratio empty only where the divisor is zero or missing. The keyed draw used fifths of this ratio as one of its four business measures, so such companies stand among those with a high return on equity there.
- **Total assets below zero** are a filer's error in a handful of rows; the same rule builds ratios on them.
- A rule such as "a ratio is built only on a divisor above zero" is a change of a measure's definition, not a repair of a fault.

## 3. Checked, and no change is needed

| What | Result |
|---|---|
| Stage 4, profit figures calculated from several facts | 113 figures of covered companies; facts with the stated difference or product stand in the SEC's file for 113; not found: 0. |
| Keys of the profit, item, company, economy and price tables | A key that stands twice: 0 in 5 tables. |
| Price table, two symbols of one company | 2,692 pairs of company and month stand under two symbols, in 25 companies. |
| Stage 13, answers without prices | The provider's list has 109,422 rows and 0 without dates; FNGR and LFC both stand there with dates, so a rule that reads the list could not have left them out. |
| Stage 13, the monthly limit of 1 GB | 507 files with 10,872,539 bytes in November: 1.0 percent of the limit. |

- **Limits and clocks of the price tool:** the tool counts the hour and the day over the last 3,600 and 86,400 seconds and the month on three clocks; each is at least as strict as the provider's page (`API rules of the data sources.md`, section 3.3).
- **A request without an answer** (DBnomics on 2026-11-30): `General tools/fetch_economy_series.py` counts it as failed and asks again on the next run; it does not take it as "no such series".
- **Two dates in one cell** (company 1125536): the report itself has both. The company adopted the liquidation basis of accounting on 2010-01-29; its statements of flows end that day and its statement of net assets is of 2010-01-31. A later reader of the column period_end has to expect two dates in this one row.
- **The two providers' dates of a month:** the price table has the column month; an analysis joins by it.
- **Two symbols of one company in one month** (the third row above): no fault of the table, whose unit is the pair of company and symbol. An analysis by company has to choose one symbol or it counts those months twice.
- **Known and unchanged:** the price tool does not yet apply the rule that only a company's own price file counts (decision record, entries 446 and 447). That is the student's to decide after the run.

## 4. Why nothing has to change before the run of 2026-12-01, and what a change costs afterwards

- The run reads the queue of the keyed draw, a file written at 13:40 on 2026-11-30 that is not built anew. No finding above touches a request.
- A change to stage 4 or 6 gives another company table. The checks of the notes of 2026-11-30 on the keyed draw compute the draw's levels and chances anew from that table; they would no longer find the numbers of the notes unless the tables in force today are kept under a name that says so and the checks read those.
- Machine time: stage 6 took 247 seconds today and stage 14 took 19; stage 4 was not timed today.
- The order the AI would propose, if the student wants the changes: after the run, findings 2, 3 and 4 together in stages 4 and 6 (one new run of the three stages), finding 1 with it in stage 14, finding 5 when the first program that uses an outcome is written.

## 5. Limits of this answer

- Which change is necessary is the AI's judgement by the reading of section 1.
- **Not examined for causes:** the programs of stages 1 to 3 (the list of companies, the ties of ended stocks to companies by name, the home economy), of stage 5 and of stages 7 and 8, beyond what the lookups of the data check covered.
- **Finding 4 rests on an association.** The AI did not read single rows to see why equity is above total assets.
- **Test side.** The counts by side in the outputs are counts of rows. During the data check the AI read lines of the reports of two test-side companies (794929 and 1391723) to see how a number is printed; no outcome was computed from them. The outcomes of finding 5 are of the training side only.
- **Finding 6** was not asked for in so many words; it came up when the divisors were counted.

## 6. Files

In `Ad hoc/2026-11-30 Partial run and data quality check/`: `causes_upstream.py` and its output of the third run (the first two runs are kept, each named with what it lacked); `weights_with_corrected_pairs.py` and its output; `check_answer_numbers.py`.

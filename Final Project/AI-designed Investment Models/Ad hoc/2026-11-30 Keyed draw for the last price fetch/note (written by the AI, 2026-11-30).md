# The keyed draw: the order of the last price fetch

**Written by the AI (Claude Fable 5.2) on 2026-11-30.** It answers the student's orders of 12:16 and 13:23 (decision record, entries 431 and 433): the price fetch ends after one run of eight hours on 2026-12-01, and the AI is to “optimize the company data collection order to preserve as much variance across strata and measures”. The choices in the order (which strata and measures, the ridge, the power) are the AI's; the student has not ruled on them.

**Added in the afternoon of 2026-11-30 (decision record, entry 441).** The one full explanation of how the AI estimated what a company adds is now `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`; its section 7 covers section 2 of this note, and its section 0.1 fixes one meaning for each word. This note keeps its text as it was written. Read with it: what this note calls strata are six features of a company (home economy, industry division, size, kind, listing, band of years). A level is one group of a feature or one fifth of a business measure, and a company has ten of them. "The variance of the predicted level of a company" in section 2 means the variance of the value that the model gives for a company. "Economy levels free" in the tables means a constant for each economy in the line of the information on a slope.

Every number below was printed by `General tools/price_draw.py` or by `Ad hoc/2026-11-30 Keyed draw for the last price fetch/compare_orders.py`, or is computed anew by the check beside this note. The numbers describe the state at which the order was built, at 13:40: 382 covered companies had prices on disk.

## 0. In short

1. **What can still be fetched: 568 symbols.** 143 today, the rest of November's allowance at the first provider; and in the run of eight hours from 16:00 on 2026-12-01, 400 at the first provider and 25 at the second. In the order now in use that is 522 companies. With the 382 that had prices, 904 companies have prices at the end if every request is answered: 10.6 percent of the 8,563 covered companies that a provider serves.
2. **The order is a draw.** Every company still to fetch has a chance in proportion to what it adds, per symbol, to the spread over strata and measures, given the companies that already have prices. Its place in the order is its keyed fraction divided by its chance; the key is the seed text of the master split, as the student said (“Use the old seed text for the new draw method.”).
3. **What it keeps.** Against a draw with the same chance for every company, it keeps 3.5 percent more information on strata and measures and has a loss that is 7.8 percent lower (means of 30 draws). Against the price queue as built, its loss is lower by 27 percent and its information lower by 3.6 percent, and it keeps less of the information on a relation with an economy measure (41.9 and 45.2 percent against 55.2 and 66.1). The reason is in the companies that already have prices: the queue as built chose most of them outside the United States, so the draw now fills the United States, where most served companies are.
4. **The power is 1.** A higher power keeps more information and makes the chances so unequal that little of a draw is left (section 4). At power 1 the chances lie between 0.0033 and 0.3811.
5. **The pause worked, and today's rest is fetched by the new order.** The loop was stopped at 13:24 without a loss (decision record, entry 434). The new loop began at 13:40.
6. **For the run of 2026-12-01 at 16:00** the steps are in section 6 and in `Work in progress.md`. The queue of the draw must not be built anew before that run.

## 1. What can still be fetched

- **Today.** At 13:28 the first provider had 143 symbols left of its 500 for November. A run from 13:45 was played through with the price tool's own limit functions: three batches (50, 50, 43). The real run began at 13:40.
- **On 2026-12-01 from 16:00, for eight hours.** Played through in the same way: 8 batches of 50 at the first provider (the first at 16:00:00, the last at 23:20:35), so 400 symbols, and one batch of 25 at the second provider. The printed lines are in `Ad hoc/2026-11-30 Keyed draw for the last price fetch/capacity of the run of 2026-12-01 from 16.00, played through at 13.43 on 2026-11-30 (output of the program).txt`.
- **Why 16:00.** The price tool counts a provider's month on three clocks (UTC, U.S. Eastern, U.S. Pacific), because it does not know which one the provider uses, and lets the largest count bind. December begins on all three at 16:00 by this computer's clock. A run that begins earlier on that day waits for 16:01 at the first provider, because November's 500 are then used up.
- **Together: 568 symbols.** The chances of the draw were computed for this number.

## 2. How the order is made

The tool is `General tools/price_draw.py`; its head gives the definitions in full. In short:

- **Given** are the covered companies that have prices on disk (382 when the order was built). The **frame** are the covered companies with a symbol that a provider serves, a symbol still to fetch, and at least one fiscal year with profit beside a listed price: 7,784 companies. 397 more companies to fetch have no such year; they stand last. The queue file has 8,181 rows.
- **Strata:** the five features of the price queue (home economy, industry division, size, kind, listing) and the band of a company's years (1 to 2, 3 to 5, 6 to 10, 11 or more fiscal years with profit beside a listed price).
- **Measures:** return on assets, return on equity, equity against total assets, free cash flow against total assets, each as the median over a company's fiscal years 2010 to 2025, cut into fifths at the values of the served training-side companies. A company without a value has a level of its own.
- **A company's row** x has a 1 for the constant and for each of its levels. A set S of companies gives the matrix M(S) = L + the sum of x x' over S, with L holding the ridge 8 on its diagonal.

```
information(S) = ( log2 det M(S) - log2 det L ) / 2          bits
loss(S)        = mean over all served companies j of  x_j' M(S)^-1 x_j
leverage of a company at a set:   h = x' M^-1 x              (the information grows by log2(1 + h) / 2 when it joins)
chance of a company of the frame: p = min(1, s * (h / c)^power),   c = its symbols still to fetch
place in the order:               u / p,   u = keyed fraction from SHA-256 of "<seed text>|price draw of 2026-11-30|<company number>"
```

- **Information** is what the outcomes of S would tell about a linear relation between an outcome and the levels, if every company had the same noise and the level effects had one eighth of the noise's variance. It grows when S holds more levels and holds them more evenly: it is the measure of the variance kept over strata and measures together.
- **Loss** is the variance of the predicted level of a company, in units of the noise variance, averaged over all served companies. It is the measure of what is lost in accuracy for a company like those in the data. With every served company in, it is 0.00762; with the 382 given companies alone, 0.12374.
- **The chance.** h is taken at the set that the draw is expected to give (the given companies, and every company of the frame weighted with its chance), and s is set so that the expected symbols are the 568. The two steps are repeated until the chances stand still; that took 16 rounds. The expected number of companies is 514.5.
- **No outcome is used:** not profit as an outcome, not prices. The fifths use the measures as features. The cut points come from the training side (decision record, entry 144).
- **An early stop keeps the design:** a shorter stretch from the start is a draw in which every chance is lower in about the same proportion.

## 3. What each order keeps

Each row is the 382 given companies with the stretch of 568 symbols that the order would fetch. "Information of a slope" is the information on a slope on GDP growth and "volume" the volume for a price outcome, both as in the options note of the morning (`Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/note (written by the AI, 2026-11-30).md`, section 2); they use the training side only. Everyone served: 169.68 bits. The given companies alone: 77.95 bits.

| order | companies in the stretch | training / test side | outside the United States in the stretch | ended listings, percent of the stretch | years in the stretch | companies with the given | home economies with the given (with 5 or more) | information, bits | percent of everyone served | loss | times that of everyone served | information of a slope, percent, economy levels free | the same, economy and year levels free | volume, percent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| keyed draw, power 0 (the same chance for all) | 469 | 379 / 90 | 71 | 30.3 | 4,175 | 851 | 48 (31) | 100.15 | 59.0 | 0.04748 | 6.23 | 39.8 | 43.0 | 10.6 |
| keyed draw, power 0.5 | 499 | 407 / 92 | 93 | 31.5 | 4,232 | 881 | 48 (31) | 101.85 | 60.0 | 0.04533 | 5.95 | 41.2 | 44.7 | 10.8 |
| keyed draw, power 1 (the order in use) | 522 | 418 / 104 | 113 | 32.0 | 4,285 | 904 | 48 (31) | 103.37 | 60.9 | 0.04395 | 5.77 | 41.9 | 45.2 | 10.9 |
| keyed draw, power 2 | 541 | 432 / 109 | 164 | 31.6 | 4,178 | 923 | 48 (31) | 105.93 | 62.4 | 0.04268 | 5.60 | 44.2 | 49.4 | 10.8 |
| keyed draw, power 4 | 553 | 452 / 101 | 240 | 30.6 | 3,861 | 935 | 48 (31) | 108.68 | 64.1 | 0.04171 | 5.48 | 46.8 | 54.5 | 10.5 |
| largest information at every step (no draw) | 556 | 440 / 116 | 362 | 29.1 | 3,216 | 938 | 48 (33) | 112.17 | 66.1 | 0.04278 | 5.62 | 50.2 | 58.5 | 9.8 |
| the price queue as built | 469 | 373 / 96 | 378 | 19.8 | 3,784 | 851 | 48 (33) | 107.23 | 63.2 | 0.05995 | 7.87 | 55.2 | 66.1 | 10.3 |
| the price queue with every company counted once | 478 | 385 / 93 | 388 | 29.3 | 2,918 | 860 | 48 (33) | 108.05 | 63.7 | 0.05840 | 7.67 | 52.2 | 63.1 | 9.3 |

How much of the variance of each measure's percentile score the set keeps, as a percent of that of all served companies, and how full its emptiest fifth is:

| order | return on assets | return on equity | equity against total assets | free cash flow against total assets | companies in the smallest fifth of the four measures | home economies present |
|---|---|---|---|---|---|---|
| keyed draw, power 0 (the same chance for all) | 99.8 | 95.1 | 92.4 | 93.8 | 146, 134, 138, 115 | 48 of 48 |
| keyed draw, power 0.5 | 101.0 | 96.0 | 94.4 | 94.4 | 154, 141, 150, 117 | 48 of 48 |
| keyed draw, power 1 (the order in use) | 101.1 | 95.4 | 95.0 | 94.0 | 157, 136, 154, 115 | 48 of 48 |
| keyed draw, power 2 | 101.8 | 94.3 | 95.5 | 93.0 | 160, 134, 157, 113 | 48 of 48 |
| keyed draw, power 4 | 102.7 | 96.1 | 95.4 | 93.1 | 150, 143, 168, 117 | 48 of 48 |
| largest information at every step (no draw) | 100.0 | 97.8 | 95.7 | 97.0 | 156, 159, 176, 136 | 48 of 48 |
| the price queue as built | 98.9 | 93.9 | 85.8 | 96.0 | 126, 131, 118, 110 | 48 of 48 |
| the price queue with every company counted once | 97.6 | 96.0 | 87.2 | 95.4 | 123, 134, 125, 111 | 48 of 48 |

A single draw varies little. The same chances with 30 other seed texts (for the comparison only), and the draw with the seed text of the master split:

| power | information, bits, mean of 30 | standard deviation | loss, mean of 30 | standard deviation | companies in the stretch, mean | outside the United States, mean | information of the draw with the master split's seed text | its loss |
|---|---|---|---|---|---|---|---|---|
| 0 | 99.93 | 0.53 | 0.04746 | 0.00080 | 463.8 | 70.2 | 100.15 | 0.04748 |
| 0.5 | 101.84 | 0.39 | 0.04520 | 0.00055 | 495.4 | 92.0 | 101.85 | 0.04533 |
| 1 | 103.38 | 0.34 | 0.04378 | 0.00044 | 515.1 | 115.7 | 103.37 | 0.04395 |
| 2 | 105.77 | 0.31 | 0.04226 | 0.00035 | 536.5 | 159.4 | 105.93 | 0.04268 |
| 4 | 108.71 | 0.17 | 0.04132 | 0.00022 | 551.6 | 234.8 | 108.68 | 0.04171 |

Read together:

- **Every order keeps every level** of every stratum, because the 382 given companies already hold all 48 home economies. The orders differ in how evenly the levels are filled.
- **The two queues without a draw fill the home economies most evenly and the United States least.** They keep the most information on a relation with an economy measure and have the highest loss, because most served companies are in the United States and would be predicted from few companies there.
- **The keyed draw lowers the loss and keeps the measures' variance best,** in particular that of equity against total assets (95.0 percent against 85.8 for the queue as built).
- **A higher power moves the draw toward the order with the largest information.** Information rises and loss falls up to power 4; the order without a draw has more information still and a loss no lower than the draws at power 2 and 4.

## 4. How unequal the chances are, and why the power is 1

The chances of the 7,784 companies of the frame at each power (computed anew by the check). The design effect is the factor by which a mean over all companies, weighted with one over the chance, is less precise than under equal chances.

| power | smallest chance | 5th percentile | median | 95th percentile | largest | chances below 0.005 | chances above 0.5 | design effect of the weights | mean chance, United States | mean chance, elsewhere | mean chance, one symbol | mean chance, more symbols |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.0145 | 0.0411 | 0.0627 | 0.0860 | 0.1624 | 0 | 0 | 1.05 | 0.0608 | 0.0790 | 0.0662 | 0.0473 |
| 1 | 0.0033 | 0.0267 | 0.0619 | 0.1133 | 0.3811 | 2 | 0 | 1.20 | 0.0603 | 0.0987 | 0.0708 | 0.0376 |
| 2 | 0.0002 | 0.0105 | 0.0552 | 0.1643 | 1.0000 | 102 | 9 | 2.19 | 0.0569 | 0.1369 | 0.0763 | 0.0246 |
| 4 | 0.0000 | 0.0015 | 0.0386 | 0.2368 | 1.0000 | 728 | 113 | 102.89 | 0.0480 | 0.1999 | 0.0804 | 0.0138 |

The AI chose power 1, for three reasons. At power 1 a company's chance is in proportion to what it adds per symbol, which needs no further number to be set. Nine tenths of the chances lie between 0.0267 and 0.1133, so every company of the frame can be drawn and the weights cost little (design effect 1.20). And it already takes most of the fall in loss that the higher powers give. Power 2 would keep about 2.5 percent more information (105.93 against 103.37 bits) with a design effect of 2.19. At power 4 the draw is a pick in all but name: 728 companies have a chance below 0.005. If the student prefers power 2 for the run of 2026-12-01, the queue can be built anew for it before that run; today's 143 symbols then stay drawn at power 1.

## 5. The student's presumption

The presumption is that “randomization and maximization of variance will reduce the loss in accuracy from reducing the number of companies whose data is analyzed for this final project”. The student permitted the AI to skip a check of it (entry 433), and no test on outcomes was made. What the numbers gathered here say, inside the model of section 2:

- Giving more chance to the companies that add more variance lowers the loss: 0.04378 at power 1 against 0.04746 with the same chance for all.
- Spreading without a draw and without regard to where the companies are does not: the queue as built has the highest loss in the table.
- The largest information without a draw has a loss of 0.04278, no lower than the draws at power 2 and 4.

So within this model the two parts of the presumption work together. The limit of that statement: the loss is computed from features, for a linear relation with the same noise for every company. No price entered it.

## 6. What was done today, and what the session of 2026-12-01 has to do

Done today (decision record, entries 434 and 435):

- The loop was paused at 13:24 with the stop file; nothing was lost.
- `General tools/price_draw.py` was written and tested (19 tests), and `General tools/price_collection.py` got two options (41 tests pass): `--queue-file` and `--second-provider-takes-next`.
- The queue of the draw was written at 13:40: `Processed data/Price collection/price queue of the keyed draw.tsv` (its SHA-256 begins 54c93d2452c5ca14). The price queue as built was not changed.
- A loop was started at 13:40 on that queue for today's 143 symbols, with the first provider only.

For the session that the student prompts at 16:00 on 2026-12-01, from the variant folder:

1. Check that no loop is running and that no file named STOP lies in `Processed data/Price collection/`.
2. Do not build the queue of the draw anew. Today's symbols and tomorrow's are one draw.
3. Start the run in the background, with a limit of time a little above eight hours:

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw.tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

4. The first lines of the output must name the queue of the keyed draw and show a batch of 50 at the first provider. The last batch begins at about 23:21.
5. When the run has ended: build the price tool's own queue anew (`General tools/price_collection.py queue --overwrite`, so that `Checks/check_price_queue.py` describes the files on disk), set the price tables aside and build them anew (`General tools/build_measure_tables.py prices`), run `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`, and write the result into the decision record. No further loop is started: the price fetch ends with this run (entry 431).

With `--second-provider-takes-next` the second provider takes the next current symbols of the queue, the first provider passes over them because they are then on disk, and both together fetch one unbroken stretch from the start.

## 7. Limits

1. **Information and loss are model quantities.** They use the levels of strata and measures and no outcome. They say what a set of companies can tell under a linear relation with equal noise, not what a fitted model of prices will reach.
2. **The 382 given companies were chosen by the price queue as built, not drawn.** In any weighting they count as certain. The chances of the draw apply to the 7,784 companies of the frame.
3. **A stated chance is that of a draw whose size varies.** The stretch has a fixed number of symbols, so a company's chance to be in it is close to the stated one, not equal to it. If requests fail or the run is shorter, the stretch is shorter and every chance lower in about the same proportion.
4. **The second provider serves current symbols only.** A symbol that it does not serve is fetched by the first provider in its turn.
5. **The choices are the AI's:** the six strata, the four measures, the ridge of 8, the power of 1. The measures are medians over 2010 to 2025 of the table of measures as it stands; open rulings on measures can change them.
6. **Companies that are no operating business are in the frame** at their own chances; the student has not ruled on them.
7. **The comparison describes 13:40.** Each batch fetched since then moves the state; the check beside this note puts the state of 13:40 together again from the queue file.

## 8. Files

- `General tools/price_draw.py`: the tool (commands `capacity` and `build`); `General tools/test_price_draw.py`: its tests.
- `Processed data/Price collection/price queue of the keyed draw.tsv`: the order, with the chance, the keyed fraction and the place of every company.
- In `Ad hoc/2026-11-30 Keyed draw for the last price fetch/`: `compare_orders.py` with its printed output of 13:39 and its two tables (`orders of the last fetch - what each would hold.tsv`, `keyed draw - how much a single draw varies.tsv`); `build of the queue of the draw, 2026-11-30 13.40 (output of the program).txt`; the played-through capacity; `check_note_numbers.py`, the check of this note; and a subfolder with the comparison for 543 symbols, superseded when the second provider's 25 symbols were added to the plan.

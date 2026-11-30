# How the spread over strata and measures was measured, and what the keyed draw can be said to gain

**Written by the AI (Claude Fable 5.2) on 2026-11-30**, in answer to the student's message of 14:26 (decision record, entry 439). It checks four statements of the student against the code of `General tools/price_draw.py` and answers two questions.

**Added in the afternoon of 2026-11-30 (decision record, entry 441).** The one full explanation of how the AI estimated what a company adds is now `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`; its section 7 covers the keyed draw, and its section 0.1 fixes one meaning for each word. This answer keeps its text of 14:36. Read with it: the "six strata" of this answer are six features of a company (home economy, industry division, size, kind, listing, band of years). A level is one group of a feature or one fifth of a business measure, and a company has ten of them. A "yardstick" is one way of computing the information in bits and the loss: the tool's own, or one with another ridge, with tenths, or with the features alone.

Every number was printed by `Ad hoc/2026-11-30 Keyed draw for the last price fetch/repeated_draws_and_other_measures.py` (run of 14:30) or by the programs of the keyed-draw note, or is computed anew by the check beside this answer. All numbers describe the state at which the order was built, at 13:40: 382 companies had prices (the "given" companies) and 7,784 were still to fetch (the "frame").

## 0. In short

1. **Your understanding is right about the data and their problems, and not right about the calculation.** No average by stratum was taken, and no variance inside a stratum was compared. What is compared with and without a company is one number for the whole set, its information over all strata and measures together.
2. **The existing data are far from a random set, as you suspect.** None of 200 random sets of 382 served companies came near the 382 given companies, in either direction: the given companies hold more information than any random set, and predict a typical company worse than any random set.
3. **Question 1.** Against a draw with the same chance for every company, the new method raised the information and lowered the loss in 200 of 200 repeated draws, under five different yardsticks. Against the old queue it lowers the loss and keeps less information. Whether either makes price models more accurate is not measured, and I cannot give a confidence for it.
4. **Question 2.** By the information in bits and the loss of the set that each power's draw ends with, on the draw itself and on 200 repeated draws with other seed texts. Power 2 kept 2.47 bits more than power 1 on average, in 200 of 200 draws.

## 1. The four statements, one by one

**“I assume you used the data on companies that was already collected.”**
Yes, with one precision. The draw uses the company data that are processed for every covered company: the strata and the measures of all 8,166 served companies that have a year, the 7,784 of the frame and the 382 given. It does not use them only for the companies that have prices. Prices themselves are not used at all; a price file matters only for whether a company counts as given.

**“There are problems with the existing data: I do not know how truly random and informative that data is across measures and the methods to keep the data diverse and varied were not cleanly applied to documented data subsets nor were they applied uniformly to all existing data.”**
Correct, and section 2 puts numbers on it. The 382 given companies were picked by a rule, not drawn, and the rule changed while they were fetched.

**“You took the per-strata average values of the measures given current fully processed company data for which all business-related measures could be computed.”**
No. No average was taken, and a company did not need every measure.

- A company has one level in each of six strata (home economy, industry division, size, kind, listing, band of years).
- For each of four measures it has the fifth in which its own median over 2010 to 2025 lies. The cut points of the fifths come from the served training-side companies.
- A company without a value of a measure gets a level of its own, "no value". In the frame that is 943 companies for free cash flow against total assets, and 9, 2 and 10 for the three others; among the given 51, and 3, 2 and 2.
- The company's row x has a 1 for a constant and for each of its ten levels, and 0 elsewhere: 99 positions in all. Only these rows enter the calculation.

**“For each company, you analyzed the change to the computed variance of the data set in the strata with and without the company's measures.”**
Close in idea, different in what is computed. Three differences:

- **What is compared is one number for the whole set**, not a variance inside a stratum. With M(S) = L + the sum of x x' over the companies of S (L holds the ridge of 8), information(S) = (log2 det M(S) - log2 det L) / 2 bits. Adding a company with row x raises it by log2(1 + h) / 2, where h = x' M^-1 x is the company's leverage.
- **The comparison is made at the set the draw is expected to end with**, not at the set collected so far: the 382 given companies and every company of the frame weighted with its chance. Chances and leverages are computed in turns until they stand still.
- **The variance in it is that of what can be estimated, not that of the measures' values.** The inverse of M is, up to the noise variance, the covariance of the estimated effects of the levels. More information means that these estimates are tighter, all of them together.

How much one company adds: at that set the leverages of the frame's companies lie between 0.0221 and 0.2367, with a median of 0.0374. So one company adds between 0.016 and 0.153 bits, 0.026 at the median. A company's chance is in proportion to its leverage divided by its symbols still to fetch.

## 2. How the existing data came about, and how unlike a random set they are

**Not one method.** Before the pause the fetch log holds 400 requests in nine batches: 350 by the first provider and 50 by the second provider. By the times of the builds, four builds of the price queue ordered them: the first queue with two faults (the batches of 2026-11-27), the repaired queue (08:22 to 09:26), the queue for the widened coverage (10:30 and 11:33) and the queue whose weights included the price outcome (12:36). The second provider followed another rule, far down the queue. No table says which build ordered which batch; it can only be told from the times.

| batch began | provider | requests | ranks of the queue then in force |
|---|---|---|---|
| 2026-11-27 16:29 | first | 50 | 5 to 54 |
| 2026-11-27 17:24 | second | 25 | 483 to 507 |
| 2026-11-27 17:34 | first | 50 | 55 to 104 |
| 2026-11-30 08:22 | first | 50 | 122 to 171 |
| 2026-11-30 08:25 | second | 25 | 358 to 528 |
| 2026-11-30 09:26 | first | 50 | 172 to 221 |
| 2026-11-30 10:30 | first | 50 | 245 to 294 |
| 2026-11-30 11:33 | first | 50 | 295 to 344 |
| 2026-11-30 12:36 | first | 50 | 345 to 382 |
| 2026-11-30 13:40 | first | 50 | 1 to 40 |

The last row is the first batch by the keyed draw. From it on, the subset is documented: the queue of the draw marks the stretch planned, and a list names the 382 given companies.

**Not like a random set.** 200 sets of 382 companies were taken from all 8,166 served companies with the same chance for each, and measured with the same yardstick:

| set | information, bits | loss | random sets with at least this information | random sets with a loss at least this high |
|---|---|---|---|---|
| the companies given at 13:40 on 2026-11-30 | 77.95 | 0.12374 | 0 | 0 |
| random sets of the same number from all served companies: mean | 61.53 | 0.09928 |  |  |
| random sets: standard deviation | 0.67 | 0.00130 |  |  |
| random sets: largest information, and largest loss | 63.25 | 0.10389 |  |  |

The given companies are spread over rare levels far more than a random set (more information), and they leave the common levels thin (higher loss). With none of 200 random sets reaching either value, fewer than 1.5 percent of random sets would, with 95 percent confidence.

**Where the difference lies.** For each stratum and measure, the distance between the given companies' shares of the levels and those of all served companies (0: the same shares; 1: no level in common), beside the same distance for the 200 random sets:

| stratum or measure | distance, given against all served | random sets, mean | random sets, largest | level most over its share | level most under its share |
|---|---|---|---|---|---|
| home economy | 0.648 | 0.050 | 0.083 | SG (11 of 382 given, 65 of 8166 served; 3.6 times its share) | US (65 of 382 given, 6678 of 8166 served; 0.21 times its share) |
| industry division | 0.245 | 0.047 | 0.091 | no code (23 of 382 given, 55 of 8166 served; 8.9 times its share) | manufacturing (76 of 382 given, 2973 of 8166 served; 0.55 times its share) |
| size | 0.234 | 0.037 | 0.080 | below 10 million (103 of 382 given, 684 of 8166 served; 3.2 times its share) | 100 million to 1 billion (77 of 382 given, 2698 of 8166 served; 0.61 times its share) |
| kind | 0.085 | 0.026 | 0.061 | no code (23 of 382 given, 55 of 8166 served; 8.9 times its share) | other finance (29 of 382 given, 981 of 8166 served; 0.63 times its share) |
| listing | 0.097 | 0.017 | 0.047 | current ticker (301 of 382 given, 5641 of 8166 served; 1.1 times its share) | ended stock only (81 of 382 given, 2525 of 8166 served; 0.69 times its share) |
| years | 0.127 | 0.032 | 0.080 | 6 to 10 years (147 of 382 given, 2108 of 8166 served; 1.5 times its share) | 1 to 2 years (34 of 382 given, 1293 of 8166 served; 0.56 times its share) |
| return on assets | 0.111 | 0.039 | 0.096 | 4th fifth (106 of 382 given, 1666 of 8166 served; 1.4 times its share) | 1st fifth (48 of 382 given, 1613 of 8166 served; 0.64 times its share) |
| return on equity | 0.098 | 0.041 | 0.082 | 4th fifth (98 of 382 given, 1647 of 8166 served; 1.3 times its share) | 1st fifth (50 of 382 given, 1631 of 8166 served; 0.66 times its share) |
| equity against total assets | 0.096 | 0.042 | 0.083 | 3rd fifth (102 of 382 given, 1646 of 8166 served; 1.3 times its share) | 1st fifth (46 of 382 given, 1598 of 8166 served; 0.62 times its share) |
| free cash flow against total assets | 0.077 | 0.044 | 0.078 | 4th fifth (82 of 382 given, 1439 of 8166 served; 1.2 times its share) | 1st fifth (44 of 382 given, 1413 of 8166 served; 0.67 times its share) |

The strata are far off: the given companies are 65 of the United States among 382, where the served companies are 6,678 among 8,166. The measures are off by less, and in one direction: the lowest fifth of every measure has about two thirds of its share. For free cash flow against total assets the distance (0.077) lies just inside what random sets show (largest 0.078); for the nine others it lies outside.

## 3. Question 1

“Will the new selection methods increase information gain despite the limitations and existing biases of the collected fully processed data?”

The answer depends on what the new method is compared with, and on which information is meant.

**Against a draw with the same chance for every company: yes, inside the model, with high confidence.** The draw was repeated with 200 other seed texts, the same seed text for each power. Each row is the 382 given companies and the stretch of 568 symbols:

| power | quantity | mean | standard deviation | smallest | 2.5 percent lie below | 97.5 percent lie below | largest | mean against everyone served | the draw with the master split's seed text |
|---|---|---|---|---|---|---|---|---|---|
| 0 | information in bits | 99.87 | 0.50 | 98.12 | 98.77 | 100.72 | 100.93 | 58.9 percent | 100.15 |
| 0 | loss | 0.04749 | 0.00074 | 0.04614 | 0.04629 | 0.04910 | 0.05053 | 6.23 times | 0.04748 |
| 1 | information in bits | 103.35 | 0.36 | 102.30 | 102.67 | 104.00 | 104.68 | 60.9 percent | 103.37 |
| 1 | loss | 0.04381 | 0.00040 | 0.04280 | 0.04313 | 0.04461 | 0.04519 | 5.75 times | 0.04395 |
| 2 | information in bits | 105.82 | 0.28 | 104.76 | 105.31 | 106.38 | 106.55 | 62.4 percent | 105.93 |
| 2 | loss | 0.04224 | 0.00027 | 0.04141 | 0.04172 | 0.04280 | 0.04298 | 5.55 times | 0.04268 |

Seed text by seed text:

| comparison | seed texts in which the first has more information | mean gain, bits | standard deviation | smallest gain | gain, percent | seed texts in which the first has the lower loss | mean fall of the loss | standard deviation | smallest fall | fall, percent |
|---|---|---|---|---|---|---|---|---|---|---|
| power 1 against power 0 | 200 of 200 | 3.48 | 0.44 | 2.66 | 3.5 | 200 of 200 | 0.00368 | 0.00064 | 0.00244 | 7.7 |
| power 2 against power 1 | 200 of 200 | 2.47 | 0.28 | 1.58 | 2.4 | 200 of 200 | 0.00157 | 0.00031 | 0.00087 | 3.6 |
| power 2 against power 0 | 200 of 200 | 5.95 | 0.49 | 4.85 | 6.0 | 200 of 200 | 0.00525 | 0.00073 | 0.00367 | 11.0 |

No seed text went the other way. So, with 95 percent confidence, fewer than 1.5 percent of all seed texts would. That confidence is about the luck of the draw, inside the model. It says nothing about whether the model is the right one.

**The existing biases do not undo this, for two reasons.** The levels of the frame's companies come from company data that are complete for every covered company, so they are not coloured by which companies happen to have prices. And the chances are computed with the 382 given companies already counted, so the draw fills what they left thin: it takes mostly companies of the United States, where the given companies have 0.21 times their share.

**The biases stay in the data all the same.** The 382 are 42 percent of the 904 companies that have prices at the end, and they were not drawn. The draw changes what is added, not what is there.

**Against the old queue: it depends on which information.** From the keyed-draw note, section 3: the keyed draw has a loss of 0.04395 against 0.05995 for the queue as built, and 103.37 bits against 107.23; of the information on a relation with an economy measure it keeps 41.9 and 45.2 percent against 55.2 and 66.1. If the models you fit lean on differences between home economies, the old queue's choice served them better. If they are to predict for a company like most of those in the data, the draw serves them better.

**Does the result depend on my yardstick? Not in its direction.** The same stretches (50 seed texts) were measured again with another ridge, with the measures cut into tenths, and with the six strata alone. The chances stayed those of the tool.

| yardstick | power | information, bits, mean | percent of everyone served | loss, mean | times that of everyone served | more information and lower loss than power 0 | more information and lower loss than power 1 |
|---|---|---|---|---|---|---|---|
| the same with ridge 2 | 0 | 161.15 | 68.0 | 0.05475 | 6.05 |  |  |
| the same with ridge 2 | 1 | 165.51 | 69.8 | 0.04977 | 5.50 | 50 and 50 of 50 |  |
| the same with ridge 2 | 2 | 168.62 | 71.2 | 0.04755 | 5.25 | 50 and 50 of 50 | 50 and 50 of 50 |
| the same with ridge 32 | 0 | 55.74 | 48.5 | 0.03618 | 5.98 |  |  |
| the same with ridge 32 | 1 | 58.11 | 50.6 | 0.03408 | 5.63 | 50 and 50 of 50 |  |
| the same with ridge 32 | 2 | 59.61 | 51.9 | 0.03332 | 5.51 | 50 and 50 of 50 | 50 and 50 of 50 |
| the measures cut into tenths instead of fifths, ridge 8 | 0 | 124.75 | 55.2 | 0.06977 | 6.97 |  |  |
| the measures cut into tenths instead of fifths, ridge 8 | 1 | 129.11 | 57.1 | 0.06479 | 6.47 | 50 and 50 of 50 |  |
| the measures cut into tenths instead of fifths, ridge 8 | 2 | 131.85 | 58.4 | 0.06282 | 6.28 | 50 and 50 of 50 | 50 and 50 of 50 |
| the six strata alone, ridge 8 | 0 | 65.95 | 61.2 | 0.02741 | 5.06 |  |  |
| the six strata alone, ridge 8 | 1 | 68.14 | 63.2 | 0.02534 | 4.68 | 50 and 50 of 50 |  |
| the six strata alone, ridge 8 | 2 | 69.74 | 64.7 | 0.02451 | 4.53 | 50 and 50 of 50 | 50 and 50 of 50 |

The order of the powers held in every seed text under every yardstick. The sizes did not: the share of everyone's information that the power 1 draw keeps is 60.9 percent with my yardstick and between 50.6 and 69.8 percent with the others. A percent of information kept is a property of the yardstick as much as of the draw.

**What is not shown, and what I cannot put a number on.**

- **That more of this information means more accurate price models.** No model of prices has been fitted. The information and the loss are exact only for a linear relation between an outcome and the levels, with the same noise for every company. I have no measurement of how far real price changes are from that, so I give no confidence for a gain in accuracy.
- **That these strata and measures are the ones that matter for prices.** The one piece of evidence is from the morning: among 239 companies with prices, size, kind, home economy, return on assets and free cash flow against total assets each separated a price outcome beyond what 2,000 random deals gave. Those 239 companies were chosen by the old queue, so that evidence carries the bias you describe.
- **What the frame leaves out.** Everything here is about the 8,166 served companies. Companies outside coverage, or without a symbol that a provider serves, are not described by any of it.

**One way to see how much the 382 matter**, not done: fit each model twice, once on all companies with prices and once on the drawn companies alone, each weighted with one over its chance. If the two agree, the picked companies do not drive the result.

## 4. Question 2

“How did you quantify the information a power 1 versus power 2 keyed draw would retain?”

In six steps, the same for both powers:

1. **The chances** of the 7,784 companies of the frame were computed at that power, with the 382 given companies counted in and the 568 symbols as the budget.
2. **The order** was formed with the seed text of the master split, and the stretch that fits 568 symbols was taken.
3. **The set measured** was the 382 given companies and that stretch.
4. **Two numbers were computed for it:** the information in bits and the loss of section 1. "Retained" is the information as a percent of what all 8,166 served companies would give, 169.68 bits. Power 1: 103.37 bits, 60.9 percent, loss 0.04395. Power 2: 105.93 bits, 62.4 percent, loss 0.04268.
5. **One draw can be lucky, so the draw was repeated.** For the note, with 30 other seed texts; for this answer, with 200, the same seed text for both powers. Power 2 kept more information in 200 of 200 draws, by 2.47 bits on average (standard deviation 0.28, smallest gain 1.58), which is 2.4 percent; its loss was lower in 200 of 200, by 3.6 percent. A single draw at power 1 lies between 102.67 and 104.00 bits in 95 of 100 cases, at power 2 between 105.31 and 106.38: the two ranges do not overlap.
6. **The price of the higher power was measured beside it:** how unequal the chances become. The factor by which a weighted mean over all companies loses precision is 1.20 at power 1 and 2.19 at power 2 (keyed-draw note, section 4).

So the comparison is sure in its direction and small in its size: 2.4 percent more information and 3.6 percent less loss, against chances that are much more unequal. That it is small is why I chose power 1; that choice is a judgement, and the numbers do not make it for you.

## 5. Files

In `Ad hoc/2026-11-30 Keyed draw for the last price fetch/`:

- `repeated_draws_and_other_measures.py`, its printed output `repeated draws, run of 2026-11-30 14.30 (output of the program).txt`, and its five tables: `repeated draws - information and loss at each power.tsv`, `repeated draws - one power against another, seed text by seed text.tsv`, `other yardsticks - the same stretches measured in other ways.tsv`, `companies given - against random sets of the same number.tsv`, `companies given - how their levels differ from all served companies.tsv`.
- `check_answer_numbers.py`: the check of this answer.
- `note (written by the AI, 2026-11-30).md`: the keyed-draw note that sections 3 and 4 cite.

The definitions in full are at the head of `General tools/price_draw.py`.

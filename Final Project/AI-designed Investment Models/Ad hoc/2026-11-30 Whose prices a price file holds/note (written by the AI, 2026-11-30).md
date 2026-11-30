# Whose prices a price file holds: what the files show, and a rule to choose

**Written by the AI (Claude Fable 5.2) on 2026-11-30. A proposal for the student to decide on. Nothing in the pipeline was changed: the price tool, the price tables and the queue of the keyed draw are as they were, and nothing was fetched.**

**Added at 17:44 on 2026-11-30.** The student chose the rule R1 of section 6, “Own row only” (decision record, entry 446). It was carried out in the program that builds the price table and in its check (entry 447): the price tables built at 17:41 hold 64,043 months for 507 companies, the numbers that section 6 gives for R1, and the nine pairs of section 2 have no rows. The price tool, the queue of the keyed draw and the run of 2026-12-01 were left as they were. The text below is the proposal as it was written before that choice.

The student's order is entry 444 of `AI use and decision record.md`: “Yes, work it out”, the answer to the AI's question "Shall I work out which price rows are another company's and propose a rule?". It follows the fault of entry 443: one price file gives rows to two companies in the price table.

Every number below was printed by `Ad hoc/2026-11-30 Whose prices a price file holds/whose_prices.py` in its run of 16:38 on 2026-11-30, or is counted from its tables by the check beside it. The numbers describe the price files on disk after the loop of 2026-11-30 had ended, and the price tables as built at 15:50.

## 0. In short

1. **A price file of the first provider holds one row of that provider's list of symbols, and it is always the newest one.** The list has a row for every security that ever used a symbol. All 498 of the 498 files that hold prices fit the row with the latest last date, by their first and their last date. So whose prices a file holds can be read from the list before a request is made.
2. **Nine companies carry prices that are not their own:** 9 pairs of company and symbol, 589 months, which is 0.9 percent of the 64,632 months of the price table. In six of them the file is that of another company of the project, in one that of a fund, and in two that of a stock which the files on disk do not name (section 2). Entry 443 had found six of the nine.
3. **Why the price tool let them through.** It asks whether the dates of the file share a day with the company's trading dates. A newer holder's file often reaches back into the older holder's time, and then the two share days.
4. **The rule that the AI proposes:** a file counts for a company with trading dates only if the row that the provider answers with is the company's own row, which is the row with the company's two trading dates. On the files on disk this removes the nine pairs and nothing else.
5. **The fetch is hardly touched.** Of the 425 symbols left for the run of 2026-12-01, 6 are not the asked company's own; 5 bring prices that count for no company of the project. The AI proposes to leave the queue of the keyed draw and that run as they are.
6. **What the files on disk cannot show** is in section 5: whether a current symbol of the SEC's list is the security that the provider answers with, and whether an ended stock was tied to the right company by its name.
7. **The choice is the student's** (sections 6 and 7).

## 1. How a provider answers a symbol

**The first provider's list** (`Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv`) has 109,422 rows for 107,002 symbols. A row is one security: a first date, a last date, an exchange and a kind (stock or fund). 2,323 symbols have two or more rows, because the symbol passed from one security to another. The latest last date in the list is 2026-11-24.

**The row that the price tool looks at** is, for every symbol, the row of a U.S.-dollar stock with the latest last date. It then asks whether that row's dates share a day with the company's trading dates in the key.

**The answered row,** as this note calls it, is the row with the latest last date of any kind. A file fits a row if its first row of prices lies within 31 days after the row's first date (after 1990-01-01 if the row began earlier, because prices were asked for from that day) and its last row of prices lies within 31 days of the row's last date.

- The first provider's folder holds 500 files; 498 hold prices.
- 498 of the 498 fit the answered row. For 465 of them the list has one row for the symbol; for 33 symbols it has two or more, and the file fits the newest in every case.
- The first row of prices lies at most 30 days after the row's first date and the last one at most 30 days from the row's last date. No file fits another row; and because every file begins and ends with the answered row, none holds the prices of two rows.
- One answered row is a fund and not a stock (PULS).

**The second provider** gives no list of this kind. Its 49 files can only be judged by their own dates.

## 2. The pairs of the price table

The price table has rows for pairs of company and symbol: 559 pairs are listed, and the table holds 64,632 months.

**A company's own row.** A row of the key with trading dates is an ended stock, tied to a company by its name. For such a row the company's own row of the provider's list is the row with the same two dates. That row exists, with exactly the same dates, for 145 of 145 rows of the key with trading dates among the pairs. A row of the key without trading dates is a current symbol of the SEC's list; for it the answered row counts as the company's own.

**The first provider: 507 pairs with a file that holds prices.**

- For 491 the answered row is the company's own. 488 of them have rows in the price table.
- For 16 pairs the answered row is another holder's. 8 get none of its months, because the file shares no day with their trading dates; 8 get rows.
- A second way of judging was set beside the first: does the file lie within the company's trading dates, with 31 days of slack at each end? The two ways agree on all 507.

**The second provider: 52 pairs.** For 48 the file lies within the trading dates: 47 current symbols, and one ended stock whose file is its own (TCAP: the file runs from 2007-03-30 to 2018-08-02, the trading dates from 2007-02-22 to 2018-08-02). For 4 it does not; one of the 4 has rows in the price table (HIVE).

**The 9 pairs that get rows which are not their own.** Together 589 months, in 9 companies, 7 of the training side and 2 of the test side:

| Symbol | Provider | The company that has the rows | Side | Its trading dates in the key | The dates of the file | Whose file it is, by the provider's list | Months | The request |
|---|---|---|---|---|---|---|---|---|
| AMTD | first | 1173431 TD AMERITRADE HOLDING CORP | training | 1997-03-04 to 2020-10-07 | 2019-08-30 to 2026-11-30 | company 1769731 AMTD IDEA GROUP | 15 | 2026-11-30 08:23, by the price queue as built |
| CHAA | first | 1838293 Catcha Investment Corp | training | 2021-04-05 to 2024-07-01 | 2017-10-31 to 2026-05-29 | a stock that the files on disk do not name | 41 | 2026-11-30 09:27, by the price queue as built |
| CZOOF | first | 1859639 Cazoo Group Ltd | test | 2020-12-18 to 2024-05-21 | 2023-01-31 to 2026-11-30 | a stock that the files on disk do not name | 17 | 2026-11-30 11:33, by the price queue as built |
| DCM | first | 1166141 NTT DOCOMO INC | training | 2002-03-01 to 2026-10-19 | 1995-08-31 to 2026-11-30 | company 102109 UNIVERSAL SAFETY PRODUCTS, INC. | 192 | 2026-11-27 17:36, by the price queue as built |
| ECHO | first | 1426945 Echo Global Logistics, Inc. | training | 2009-10-02 to 2026-06-23 | 2008-01-31 to 2026-11-30 | company 1415404 EchoStar CORP | 192 | 2026-11-30 13:41, by the queue of the keyed draw |
| HCC | first | 888919 HCC INSURANCE HOLDINGS INC/DE/ | training | 1992-10-28 to 2017-07-03 | 2017-04-28 to 2026-11-30 | company 1691303 WARRIOR MET COAL, INC. | 4 | 2026-11-30 15:47, by the queue of the keyed draw |
| HIVE | second | 1372414 AEROHIVE NETWORKS, INC | training | 2014-03-28 to 2019-08-20 | 2018-02-28 to 2026-11-27 | company 1720424 HIVE Digital Technologies Ltd. | 19 | 2026-11-30 08:25, by the price queue as built |
| HZN | first | 1637655 Horizon Global Corp | test | 2015-07-01 to 2023-02-07 | 1990-01-31 to 2026-11-30 | company 1130464 BLACK HILLS CORP /SD/ | 93 | 2026-11-30 13:43, by the queue of the keyed draw |
| PULS | first | 96763 PULSE ELECTRONICS CORP | training | 1972-06-01 to 2019-07-02 | 2018-04-30 to 2026-11-30 | a fund, by the provider's list | 16 | 2026-11-30 14:44, by the queue of the keyed draw |

How sure each of the nine is:

- **Six pairs, 515 months: the file is that of another company of the project.** That company has the symbol as a current symbol in the SEC's list, and the file is its row.
- **One pair, 16 months: the file is a fund's.** The price tool did not see that row, because it reads only the rows of U.S.-dollar stocks.
- **Two pairs, 58 months: the file is another row of the list, and no file on disk says whose.** For CHAA and CZOOF the answered row is an over-the-counter stock. It may be another company, or the same company's stock on another market after its listing ended. The files on disk cannot tell, so the AI gives no likelihood for either.

## 3. Why the test by dates let them through

A symbol that passes to a new holder keeps one file at the provider: that of the new holder, with the new holder's whole history. That history can share days with the old holder's trading dates in three ways, and all three are in the table above:

- **The new holder's history begins before the old holder's last trading date.** HZN: the file begins in 1990, and Horizon Global traded from 2015 to 2023. AMTD, HIVE: 15 and 19 months of the file lie before the old holder's last trading date.
- **The key's last trading date is late.** The key takes its trading dates from the second provider's list of delisted stocks. For three of the nine that list gives a last trading date years after the company's last quarter with a report in the SEC's index: ECHO, 2026-06-23 against 2021Q4; DCM, 2026-10-19 against 2017Q2; HCC, 2017-07-03 against 2015Q3.
- **The newest row is of a kind that the price tool does not read.** PULS: the tool saw the stock's row, which fits the company, and the provider answered with the fund's.

The price table then writes rows for every month of the file that lies within the old holder's trading dates. Those months are the new holder's prices.

## 4. The fetch by the queue of the keyed draw

The same test can be made before a request, because the answered row is known from the list. For every company and symbol that the queue of the keyed draw lists as to fetch (9,962 pairs, 9,925 symbols):

| Part of the queue | Symbols | Of use to the company asked for | Of use to another company only | Cannot be told | Of use to nobody | Companies none of whose symbols is their own | Of them with an ended listing |
|---|---|---|---|---|---|---|---|
| the whole queue of the draw as written at 13:40 on 2026-11-30 | 9,925 | 9,842 | 0 | 1 | 82 | 97 | 97 |
| the stretch planned (568 symbols) | 568 | 559 | 3 | 0 | 6 | 8 | 8 |
| of the stretch: fetched on 2026-11-30 | 143 | 140 | 2 | 0 | 1 | 3 | 3 |
| of the stretch: left for the run of 2026-12-01 | 425 | 419 | 1 | 0 | 5 | 5 | 5 |

A symbol is of use to the company asked for if the answered row is that company's own; of use to another company only if it is the own row of another covered company; of use to nobody otherwise.

**The 9 requests of the stretch that are not the asked company's own:**

| Rank | Symbol | The company asked for | Its trading dates in the key | The answered row | The request is | The answered row shares a day with the trading dates | State |
|---|---|---|---|---|---|---|---|
| 35 | HZN | 1637655 Horizon Global Corp | 2015-07-01 to 2023-02-07 | 1984-09-07 to 2026-11-24, NYSE, Stock | of use to another company only | yes | fetched on 2026-11-30 |
| 44 | PULS | 96763 PULSE ELECTRONICS CORP | 1972-06-01 to 2019-07-02 | 2018-04-10 to 2026-11-24, NYSE, ETF | of use to nobody | yes | fetched on 2026-11-30 |
| 110 | HCC | 888919 HCC INSURANCE HOLDINGS INC/DE/ | 1992-10-28 to 2017-07-03 | 2017-04-10 to 2026-11-24, NYSE, Stock | of use to another company only | yes | fetched on 2026-11-30 |
| 194 | API | 1680966 Agora Holdings, Inc. | 1991-02-12 to 2020-08-21 | 2020-06-26 to 2026-11-24, NASDAQ, Stock | of use to another company only | yes | left for 2026-12-01 |
| 245 | ORLA | 1680056 Orla Mining Ltd. | 2020-12-22 to 2022-12-30 | 2017-10-03 to 2026-07-31, AMEX, Stock | of use to nobody | yes | left for 2026-12-01 |
| 304 | EMC | 790070 EMC CORP | 1988-12-16 to 2016-09-15 | 2023-05-15 to 2026-11-24, NYSE, ETF | of use to nobody | no | left for 2026-12-01 |
| 339 | RATE | 1518222 Bankrate, Inc. | 2011-06-17 to 2017-11-08 | 2022-07-06 to 2025-08-22, NYSE ARCA, ETF | of use to nobody | no | left for 2026-12-01 |
| 497 | DRAM | 27093 U.S. GOLD CORP. | 1992-03-17 to 2017-07-03 | 2026-04-02 to 2026-11-24, BATS, ETF | of use to nobody | no | left for 2026-12-01 |
| 514 | CAB | 1267130 CABELAS INC | 2004-07-06 to 2017-09-28 | 2007-08-16 to 2019-03-01, LSE, Stock | of use to nobody | yes | left for 2026-12-01 |

- **For the run of 2026-12-01:** 6 of the 425 symbols are not the asked company's own. 5 bring a file that counts for no company of the project, which is 1.2 percent of the run, and 1 brings the file of another covered company. Under the test of today, 3 of the 6 files would give the asked company rows that are not its own (API, ORLA, CAB), because they share a day with its trading dates.
- **In the whole queue** 117 pairs are another holder's. For 69 of them the answered row shares a day with the company's trading dates, so the test of today would write rows; for 48 it shares none. For 60 pairs the answered row is a fund, which the price tool does not look at.
- **The two ways of judging** agree on 9,959 of the 9,962 pairs. The three others stand outside the stretch planned; in two of them a newer row lies wholly inside the older company's trading dates, so that only the test by the list sees it.

**The covered companies.** The price tool counts 8,565 covered companies as served by the first provider. 8,463 of them have a symbol whose answered row is their own. The other 102 companies are all companies whose stock has ended; 92 of them have a fiscal year with profit beside a listed price, so they stood in the frame of the keyed draw or among the companies given. Of the 2,692 served companies with an ended stock only, 2,590 have their own row answered.

## 5. What the files on disk cannot show

1. **Whether a current symbol is the security that the provider answers with.** A current symbol has no trading dates in the key; it rests on the SEC's list, which ties a symbol to a company. Of the 559 pairs of the price table, 372 pairs at the first provider and 47 at the second are of this kind. One thing can be compared: the exchange. For 359 of the 372 pairs the exchange of the SEC's list is that of the answered row; for 13 it differs, in 8 of them as NYSE against NYSE American or Arca. Neither provider's files hold a company name, so a name cannot be compared.
2. **Current symbols whose answered row has ended.** For three pairs with rows (NTZ, TRLEF and WSKEF) the answered row ended between 54 and 76 days before the latest date of the list. Each of these symbols has one row in the list, so no other holder is known, and the pairs are counted as the company's own. Among all current symbols of the covered companies, 26 with one row in the list and 1 with two or more rows are of this kind; 439 current symbols are not in the list at all.
3. **Whether an ended stock was tied to the right company.** The key ties an ended stock to a company by its name, and `File index.md` says of these ties that they are not verified. The dates of the key and of the provider's list agree in 145 of 145 cases, but both describe the stock; that agreement says nothing about the company.
4. **Whether a removed file was the company's own after all.** The rule of section 6 removes a file when the answered row is not the row with the company's trading dates. If the key's trading dates are wrong, or the company's stock went on at another market, the file may still be its own. CHAA and CZOOF (58 months) and, in the queue, ORLA are of this kind. How many there are cannot be counted without names.
5. **Reused symbols at the second provider** can be seen only after the request, by the dates of the file.

## 6. Options

What each rule leaves in the price table as it stands (559 pairs listed, 545 with rows):

| Rule | Pairs with rows | Companies with rows | Training and test side | Of them with ended symbols only | Months | Companies that lose all rows | Months that leave |
|---|---|---|---|---|---|---|---|
| as now: the dates of the file share a day with the company's trading dates in the key | 545 | 516 | 414 and 102 | 123 | 64,632 | 0 | 0 |
| only a company's own row counts | 536 | 507 | 407 and 100 | 114 | 64,043 | 9 | 589 |
| only a company's own row counts, and only current symbols (no ended stock tied by its name) | 416 | 393 | 322 and 71 | 0 | 51,545 | 123 | 13,087 |

**R0. Leave the rule as it is.** Nine companies keep 589 months that are not their own, and the run of 2026-12-01 adds three more such companies. Whoever analyses prices has to leave them out by a list.

**R1. Only a company's own row counts.** For a row of the key with trading dates: at the first provider the answered row must have the company's two trading dates; at the second provider, which gives no list, the file must lie within the trading dates with 31 days of slack. A current symbol counts as now. It removes the nine pairs and no other pair. What it would change in the programs:

- `General tools/build_measure_tables.py`, command `prices`: one more condition where a pair gets its rows (the function `pair_overlap`), and the provider's list read for every kind of row.
- `Checks/check_measure_tables.py`: the same condition, written a second time, so that the check still recounts the table without the tool; and a test with a planted error.
- The price tables built anew, with the tables of 15:50 set aside under a name that says superseded.
- Not needed for the price table, and proposed for after the run of 2026-12-01: the same rule in `General tools/price_collection.py`, where it decides which companies count as served and as having prices on disk. That changes counts which the checks of four notes of 2026-11-30 use to put the state of 13:40 together again, so those checks have to be given the test of that day.

**R2. R1, and no ended stock at all.** It removes every company that has prices only through an ended stock tied by its name: 123 companies and 13,087 months. Nothing of this kind is then unverified, and every company in the price table still trades, which bends any result toward companies that survived.

**Where the rule is applied.**

- **In the price table only (the AI's proposal for now).** The run of 2026-12-01 goes on as planned. It spends 5 of its 425 requests on files that count for nobody.
- **Also in the fetch, before the run.** The five requests would go to the next companies of the order instead. For that the price tool has to be changed and tested before 16:00 on 2026-12-01, and the companies whose own row is not answered would leave the order of the draw, which was built with them in the frame.

## 7. The AI's proposal

R1, applied where the price table is built, with its check; the queue of the keyed draw and the run of 2026-12-01 left as they are; the same rule in the price tool after that run.

The reasons: the six pairs with a known other holder and the fund are wrong beyond doubt; the two unnamed pairs cannot be shown to be right, and a series of another company does more harm in a model than a missing one. The cost is small and known: 9 of 516 companies and 589 of 64,632 months. What stays unverified under R1 is section 5.

## 8. Files

In `Ad hoc/2026-11-30 Whose prices a price file holds/`:

- `whose_prices.py`: the program; its head says what each test does. Printed output: `run of 2026-11-30 16.38 (output of the program).txt`.
- Six tables: `files - which row of the provider's list each price file holds.tsv`; `pairs - whose prices each pair of company and symbol holds.tsv`; `rules - what each rule leaves in the price table.tsv`; `queue of the draw - what each request can bring.tsv`; `queue of the draw - counts.tsv`; `covered companies that the price tool counts as served and that have no symbol of their own at the first provider.tsv`.
- `price files by company and symbol as built at 15.50 on 2026-11-30 (copy; the table is built anew after every fetch).tsv`: the pairs table that the program read.
- `check_note_numbers.py`: the check of this note. It builds the rows of the four tables above from the program's tables, reads the other numbers from the printed output, and computes two results anew with lines of its own: which row each file holds, and which pairs get rows that are not their own.

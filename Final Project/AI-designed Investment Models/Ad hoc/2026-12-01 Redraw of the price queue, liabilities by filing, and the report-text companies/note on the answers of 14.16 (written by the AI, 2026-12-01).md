# The student's answers of 14:16 on 2026-12-01, and what followed

**Written by the AI (Claude Opus 5.5) on 2026-12-01, for the student.** It reports what the AI did on the answers of 14:16:44 (decision record, entries 477 and 478), what it found, and what is open. The choices marked as the AI's are the AI's; the student has not ruled on them. Every number below stands in the table of section 10 with the saved output of this folder that printed it, or is a sum or difference of numbers there, as the text says; `check_note_numbers.py` beside this note looks each number of the table up in its output.

## 0. In short

- **The queue of the run of 16:00 is unchanged.** A redraw on today's files was measured: it would change 6 of the 391 companies that the run can fetch, and keep 0.13 bits more (103.43 against 103.30). Over 30 other keys, the two designs differ by 0.02 bits on average (103.42 against 103.40), while single draws spread by 0.34 bits (standard deviation). The AI took that as no benefit (section 2).
- **Firms without current or non-current liabilities** (section 3). 24,187 of the 130,921 fiscal years of the company table have total liabilities but neither part. 19,932 of them (9,499 + 8,481 + 1,952) are banks and lenders, other finance companies and insurers, whose balance sheets usually show no split into current and non-current; the reports of 22,361 of the 24,187 tag no current section at all. 2,663 companies (1,051 + 963 + 290 + 185 + 174) have neither part in any year. None of the 927 companies read from report text had either part before today.
- **What could fill more** is prepared, not applied (section 4).
- **The reports of the 927 companies read from report text were read again** at the SEC for their liabilities, in the order of the estimated contribution to information gain, from 14:29 to 15:16, with no request failed (section 5). The table from report text now has current liabilities for 277 of them and non-current liabilities for 200 (none before), and total liabilities for 538 (535 before). 632 of the 1,243 values read again have no known scale and stand as printed numbers only.
- **Sources** (section 6). Every value already named its filing in the tables of stages 4 and 6. Now the company table also lists every report of a row whose values come from more than one report (31,884 rows). A calculated value names the filings of its inputs.
- **Two faults of the AI** were found and fixed: numbers with a decimal part kept only 6 significant digits, and a scale taken from outside a value's balance sheet (section 5).
- **Nothing is committed** after 0c0980b.

## 1. The answers

The student's words stand in the decision record, entry 477, and in `Log evidence/Your messages word for word (2026-12-01, fifty-third copy, transcript beginning 97b6682f).md`, message 81. The AI's reading of them is written in the same entry.

## 2. The queue of the run of 16:00

The student's words: “if there is benefit to reordering or redrawing the queue before the 14:00 run, do it now before starting the frequency-constrained parts of data collection.” The AI read "the 14:00 run" as the run of 16:00. No other run is planned, and the message came at 14:16.

- **What the run can fetch.** 425 symbols: 400 at the first provider in 8 batches, 25 at the second. This was played through at 14:20 with the price tool's own limit functions, without a request.
- **What changed since the draw of 2026-11-30.** The queue has 8,181 companies. 134 of them have prices on disk now; 8,047 are still to fetch, the same companies as in a draw on today's files (7,650 in the frame and 397 without a fiscal year beside a listed price). 358 of the 7,650 have another fifth of a business measure now; no company has another feature or band of years.
- **The redraw measured.** It uses the same seed text, so every company keeps its keyed fraction and only the chances move.

| | the queue of the run | a redraw on the files of 14:20 |
|---|---|---|
| companies in the stretch of 425 symbols | 391 | 391 |
| in both stretches | 385 | 385 |
| information of the companies with prices and the stretch, bits | 103.30 | 103.43 |
| loss (lower is better) | 0.04385 | 0.04373 |
| mean information over 30 other keys, bits (standard deviation) | 103.40 (0.34) | 103.42 (0.35) |
| mean loss over 30 other keys (standard deviation) | 0.04368 (0.00043) | 0.04364 (0.00041) |

- **The AI's judgement.** The gain lies within the spread of single draws. A redraw would also split the draw of 2026-11-30, whose first 134 companies were fetched at its chances, into two designs with different chances. So the AI kept the queue; this is the AI's choice. After the run the AI will measure again, as the student's answer asks ("redraw the queue after the run if the order needs to be changed or recalculated").

## 3. Firms without current or non-current liabilities

The student's words: “If you ever see a firm without current liabilities or long-term liabilities, inform me and prepare to adapt the pipeline to calculate as much of the liabilities information as possible, especially for filings with strange formats or formats different from the US SEC.” The counts are on the tables in force at 14:20 (item values of 13:42, company table of 13:53).

**Fiscal years of the company table by what they hold** (130,921 in all):

| holds | fiscal years |
|---|---|
| total (H03), current (C17) and non-current (C18) liabilities | 94,342 |
| total liabilities only | 24,187 |
| none of the three | 11,821 |
| current liabilities only | 297 |
| total and current liabilities | 178 |
| total and non-current liabilities | 94 |
| non-current liabilities only | 2 |

**Why, group by group:**

1. **Total only (24,187 fiscal years).** Banks and lenders 9,499, other finance 8,481, insurers 1,952, all other companies 3,569, no code 686. A bank's or an insurer's balance sheet usually lists liabilities by kind or by liquidity, with no total of current liabilities. This rests on the AI's knowledge, not checked against the texts in this work: the SEC's rules for the balance sheets of banks and insurers (Regulation S-X, articles 9 and 7) name no current total, and IAS 1.60 allows an order by liquidity. Such filings hold no such total to read. Among all other companies, the largest groups are services (1,252), manufacturing (1,016), mining (388) and construction (380). Counted in the SEC's file on disk: the reports of 22,361 of the 24,187 rows tag neither current assets nor current liabilities for any date; 1,826 tag a current section (395 of them current liabilities, 1,431 current assets only).
2. **Companies with neither part in any year:** 2,663 (banks and lenders 1,051, other finance 963, all other companies 290, no code 185, insurers 174). The 290 of all other companies are mostly in services (129), manufacturing (53), mining (33) and construction (33).
3. **Total and current, no non-current (178).** In every one of them the total as tagged is smaller than current liabilities as tagged, so stage 6 calculates no non-current part: the result would be below zero. The tag of total liabilities there probably holds a part, not the total. The AI did not look at the filings.
4. **Total and non-current, no current (94).** These rows could be filled now as total less non-current (option A of section 4).
5. **Current liabilities without a total (297).** 131 lack equity and 162 lack total assets, so the total cannot be calculated from the row.
6. **No total assets (11,821 rows with none of the three, and 12,312 rows without total assets in all: 7,856 + 181 + 3,871 + 404).** 8,037 of the 12,312 (7,856 with a profit, 181 without) are the company's first fiscal year in the table. The likely reason, from the AI's knowledge and not checked here: an annual report shows income statements for one year more than balance sheets (three against two, for most filers), and the report of the year before is often not in the SEC's tagged facts. 4,275 are later years (3,871 with a profit, 404 without).
7. **Filings under the international standards (ifrs-full).** 682 rows with a total only and 71 with a total and non-current liabilities, no current.
8. **The 927 companies read from report text.** Before today, the table from report text had no column for current or non-current liabilities. Total liabilities stood there for 535 of them, calculated as total assets less equity; 392 had none. Section 5 is the reading that changes this.

## 4. What could fill more of them (prepared, not applied)

The AI changed no rule of calculation in this work. The options, with the rows each would fill on the tables of 14:20:

| | Option | Rows it would fill | What it needs | What it costs or risks |
|---|---|---|---|---|
| A | current liabilities = total less non-current where a row has both and no current (the mirror of the rule for non-current) | 94 | one rule in `General tools/find_item_values.py`, its test, a rerun of stages 6 and 14 | the same kind of calculation as the one the student kept |
| B | a flag that says "not shown by the firm" (a balance sheet without a current section) apart from "not found" | 22,361 of the 24,187: their report tags neither current assets nor current liabilities, for any date | one flag column; stage 6 notes whether the report tags a current section | none to the values; it separates an undefined value from a missing one, as the student's message of 12:48 permits |
| C | the rows whose report tags a current section but which got no current liabilities | 395 whose report tags current liabilities for some date, and 1,431 whose report tags current assets only | a look at why stage 6 found no value for the row's date (another date, another unit, a tag of the year before only) | reading time; it may show a gap in stage 6's reading |
| D | the 178 rows whose total is smaller than current liabilities: mark the total as doubtful, or read the filings | 178 | a rule, or a reading of up to 178 filings | reading the filings costs requests to the SEC and reading time |
| E | the rows of all other companies with a total only: read the balance sheet's text for a row "total current liabilities" (the reader of section 5) | up to 3,569 fiscal years, among them those of the 290 companies that never show current liabilities | a list of the reports, the order of section 7, the reader | up to one request to the SEC for each report; a sample first would show how many hold such a row |
| F | banks and insurers: approximate the parts from the notes on maturities | up to 19,932 | many more tags or a reading of the notes | the split would be the AI's construction, not the firm's; not proposed without the student's word |
| G | first years without a balance sheet: read the year before from an older report's text | up to 8,037 | a fetch of reports from before the tagged facts | many requests to the SEC |

## 5. The reports of the 927 companies read again

The student's words: “Yes, add them to the queue as well. If they do not need information from the limited pricing API calls, don't waste API calls on them.”

- **How "API calls" was read.** As the calls to the price providers: no company was added to the price queue or moved in it. None of the 927 has prices on disk or a place in the stretch of the run of 16:00. 75 have a row later in the price queue, all at ranks 7,785 to 8,177, among the 397 companies without a fiscal year beside a listed price; 852 have no row in it. Their liabilities can therefore count only in models without a price outcome, unless prices are fetched for them later. The price fetch ends with the run of 16:00 (entry 431).
- **The order** (`order of the reading of liabilities from report text, 2026-12-01.tsv`): the 75 of the price queue first (the 15 without total liabilities, then 60), then the 852 (377 without total liabilities, then 475). Within each group, by the bits of estimate 5, from 0.4743 down to 0.3421. If "API calls" also meant the SEC's requests, the first 75 of the order are the companies that could still get prices.
- **The run.** One report as a check at 14:29 (the minute the gate's manifest records), then 926 from 14:29:42 to 15:16:10, one request every 3 seconds or more, through the download gate with the SEC contact as its User-Agent. No request failed: 927 reports read (10-K 682, 20-F 116, 10-Q 114, 40-F 15), 2,070,299,996 bytes in all, the largest 62,666,618. Each was deleted through the gate after its reading (entry 189). Each is the same report as the text run's (section 6).
- **What was read.** Total liabilities for 667 companies, current liabilities for 606, non-current liabilities for 118; 539, 524 and 83 of them inside the balance sheet that balances. 867 companies have at least one of the three, 60 none.
- **Placed in the table from report text: 768 companies.** 761 because their total assets read again were printed as the same number as the text run's, 7 because the two agree in units within rounding. Not placed: 75 whose total assets read again match no year of the text run, and 24 with no total assets read again. 1,243 values placed (total 592, current 550, non-current 101). 611 of them have a level in units. 632 stand as printed numbers only, in the long table: no words on the scale were found for their row, and the row was not in the same balance sheet as total assets with a known scale.
- **The table from report text now.** Total liabilities as read for 283 companies; current liabilities for 277; non-current liabilities read for 51 and calculated as total less current for 149. Companies with total liabilities, read or calculated: 538 (535 before). With current liabilities: 277 (none before). With non-current liabilities: 200 (none before).
- **Marks of doubt.** In 21 rows, total liabilities as read differ by more than 0.5 percent from total assets less equity; in 2 rows they differ by as much from current plus non-current liabilities as read. The notes of those rows say so. No sample of the values read again was compared with the reports by a reader this time.
- **Two faults of the AI, fixed before this section was written.** (1) The reader wrote a number with a decimal part with 6 significant digits. The raw-file check of 15:19 found 2 values read again that do not stand in the report as printed (650,959,325.56 stored as 650,959,000). The reader now keeps every digit, and its choice gives the digits back from the row's text (34 candidate rows). (2) The AI found the second fault while tracing the first, not by a check. In the build of 15:16, a value without words on the scale took the scale of the text run's total assets even where the two did not stand in the same balance sheet: 71 values took a scale so. Since the build of 15:30, such a value has no level. The tables of 15:16 and the first choice are kept under names that say why.
- **The checks on the build of 15:30.** The raw-file check of 15:32 leaves 0 entries unverified: 8,349 numbers of report text, the values read again among them, stand in the text of the company's report as printed. The table check passes 26 of 26. The column check shows the same 2 findings as at 13:54: one cell of company 1125536 holds two dates, explained on 2026-11-30.

## 6. Sources of each value

The student's words: “This is not a problem at the moment as long as all data sources are recorded and attributed. If several data sources need to be listed for certain values, do it.”

- **What was recorded before.** Every value of stages 4 and 6 names the filing it was read from (the column report of the profit table and of the item values). A value read by FALLBACK names the other filing.
- **What is new in stage 6.** A calculated value whose input was read from another filing names that filing by its accession number in its note. The rerun of 14:33 changed the note of 2,833 values and nothing else in the 2,092,935 rows. Stage 6 ran once more at 14:50, after the AI corrected a time in a comment of the program, so that the code hash in the run's record matches the program; its rows are the same as those of 14:33 (0 rows differ). The search of stage 6b on it adds no company.
- **What is new in stage 14.** The company table has a last column, reports_of_the_values. Where the values of a row name more than one report, it lists every report with its date filed and the ids of the values it gave, the earliest filed first. Empty means that every value of the row names the report in the column report. In the build of 15:30 it is filled in 31,884 rows of 10,761 companies, most of them rows with an item read by FALLBACK from another filing. No other cell of the table changed against the build of 13:53.
- **The table from report text** names the report read again in the column report_read_again. The values of the text run of 2026-11-26 come from one report a company, listed in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/reports to run.tsv`. For each of the 927 companies, the report read again is the same report as the text run's (927 of 927 by `compare_reports_with_the_text_run.py`).

## 7. Modular pieces for a targeted collection

The student's words: “The data pipeline functions should be modularized and flexible enough to accommodate such targeted data collection or augmentation.” A collection that completes some items for some companies now needs a list, an order and a fetch, and no new program (`Data collection pipeline.md`, section 12.1):

- **The order:** `General tools/order_by_information_gain.py` (10 tests). It sorts by price state, values missing, the bits of estimate 5 and a keyed fraction. It reads the price queue and changes nothing in it.
- **The fetch of reports:** `General tools/read_values_from_report_text.py run` and `choose` with `--output-folder`, so that a reading again writes its own tables and leaves the earlier ones as they are (54 tests). The reader now also reads the three totals of liabilities.
- **The builder** places values read again by the total assets they share with a row (section 5; 51 tests).
- **Tests:** 545 tests of the 17 test programs pass on the final code.

## 8. Who decided what

- **The student:** the mask with None stays; the training and test subsets are the same for all models; the calculated liabilities stay; the reports of the 927 companies are fetched again, in the order of the estimated contribution to information gain, without spending calls of the price providers on them; the queue is redrawn if there is benefit; every source of a value is recorded, several where needed.
- **The AI's choices, to be judged:**
  - keeping the queue (section 2);
  - starting the SEC fetch at 14:29, once its order was final and before the records and the work on sources, so that it would end before the price run (section 5);
  - the keys of the order and the reading of "don't waste API calls on them" as the price providers' calls (section 5);
  - placing values read again by the total assets they share with a row, also within rounding (section 5);
  - the new columns of the table from report text and the wider column missing there (section 5);
  - the column reports_of_the_values and the filing numbers in the stage-6 notes (section 6);
  - reporting the options of section 4 without applying any.

## 9. Open for the student

1. Which options of section 4, if any.
2. The liabilities read again without a known scale (section 5).
3. After the run of 16:00: whether the order needs a redraw, measured again on the files of then.

## 10. The numbers and where each was printed

| Number | Value | File of this folder (beginning of its name) | Text on the line |
|---|---|---|---|
| symbols at the first provider in the run of 16:00 | 400 | capacity of the run of 2026-12-01 from 16.00 | Tiingo \| run from 2026-12-01 16:00:00 |
| batches at the first provider | 8 | capacity of the run of 2026-12-01 from 16.00 | Tiingo \| run from 2026-12-01 16:00:00 |
| symbols at the second provider | 25 | capacity of the run of 2026-12-01 from 16.00 | Alpha Vantage \| run from |
| companies of the queue | 8181 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | queue \| rows |
| with prices on disk now | 134 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | given now |
| still to fetch | 8047 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | still to fetch now |
| in the frame now | 7650 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | frame |
| to fetch without a year | 397 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | to fetch without a year |
| with another level now | 358 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | with at least one other level now |
| symbols of the stretch | 425 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | the queue of the run \| symbols |
| companies of the queue's stretch | 391 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | the queue of the run \| symbols |
| companies of the redraw's stretch | 391 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | a redraw on the files now |
| in both stretches | 385 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | companies in both stretches |
| only in one stretch | 6 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | only in the queue's |
| information, the queue | 103.30 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | the queue of the run |
| loss, the queue | 0.04385 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | the queue of the run |
| information, the redraw | 103.43 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | a redraw on the files now |
| loss, the redraw | 0.04373 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | a redraw on the files now |
| mean information over 30 keys, the queue's chances | 103.40 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | queue's chances |
| its standard deviation | 0.34 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | queue's chances |
| mean loss, the queue's chances | 0.04368 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | queue's chances |
| its standard deviation | 0.00043 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | queue's chances |
| mean information over 30 keys, the chances now | 103.42 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | chances now |
| its standard deviation | 0.35 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | chances now |
| mean loss, the chances now | 0.04364 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | chances now |
| its standard deviation | 0.00041 | comparison of the queue with a redraw, run of 2026-12-01 14.20 (output | chances now |
| rows of the company table | 130921 | rows without current or non-current liabilities | rows of the company table |
| with all three | 94342 | rows without current or non-current liabilities | rows by what they hold \| H03 + C17 + C18 |
| total only | 24187 | rows without current or non-current liabilities | rows by what they hold \| H03 |
| none of the three | 11821 | rows without current or non-current liabilities | rows by what they hold \| none of the three |
| current only | 297 | rows without current or non-current liabilities | rows by what they hold \| C17 |
| total and current | 178 | rows without current or non-current liabilities | rows by what they hold \| H03 + C17 |
| total and non-current | 94 | rows without current or non-current liabilities | rows by what they hold \| H03 + C18 |
| non-current only | 2 | rows without current or non-current liabilities | rows by what they hold \| C18 |
| total only, banks and lenders | 9499 | rows without current or non-current liabilities | rows by kind \| banks and lenders \| H03 |
| total only, other finance | 8481 | rows without current or non-current liabilities | rows by kind \| other finance \| H03 |
| total only, insurers | 1952 | rows without current or non-current liabilities | rows by kind \| insurers \| H03 |
| total only, all other companies | 3569 | rows without current or non-current liabilities | rows by kind \| all other companies \| H03 |
| total only, no code | 686 | rows without current or non-current liabilities | rows by kind \| no code \| H03 |
| companies with neither part, banks and lenders | 1051 | rows without current or non-current liabilities | banks and lenders \| no row with C17 \| no row with C18 |
| companies with neither part, other finance | 963 | rows without current or non-current liabilities | other finance \| no row with C17 \| no row with C18 |
| companies with neither part, all other companies | 290 | rows without current or non-current liabilities | all other companies \| no row with C17 \| no row with C18 |
| companies with neither part, no code | 185 | rows without current or non-current liabilities | no code \| no row with C17 \| no row with C18 |
| companies with neither part, insurers | 174 | rows without current or non-current liabilities | insurers \| no row with C17 \| no row with C18 |
| ifrs-full, total only | 682 | rows without current or non-current liabilities | ifrs-full \| H03 \| |
| ifrs-full, total and non-current | 71 | rows without current or non-current liabilities | ifrs-full \| H03 + C18 |
| companies of the table from report text | 927 | rows without current or non-current liabilities | table from report text |
| with total liabilities | 535 | rows without current or non-current liabilities | companies with total liabilities in some row |
| without | 392 | rows without current or non-current liabilities | table from report text |
| total below current | 178 | why liabilities are missing | H03 less C17 below zero |
| current without a total, no equity | 131 | why liabilities are missing | C17 without H03 \| has total assets \| no equity |
| current without a total, no total assets | 162 | why liabilities are missing | C17 without H03 \| no total assets \| has equity |
| first year, with a profit | 7856 | why liabilities are missing | the company's first fiscal year in the table \| with a profit |
| first year, without a profit | 181 | why liabilities are missing | the company's first fiscal year in the table \| without a profit |
| later year, with a profit | 3871 | why liabilities are missing | a later fiscal year \| with a profit |
| later year, without a profit | 404 | why liabilities are missing | a later fiscal year \| without a profit |
| total only, all other companies, services | 1252 | why liabilities are missing | all other companies \| services |
| total only, all other companies, manufacturing | 1016 | why liabilities are missing | all other companies \| manufacturing |
| total only, all other companies, mining | 388 | why liabilities are missing | all other companies \| mining |
| total only, all other companies, construction | 380 | why liabilities are missing | all other companies \| construction |
| companies of all other companies without C17, services | 129 | why liabilities are missing | industry divisions \| services |
| companies of all other companies without C17, manufacturing | 53 | why liabilities are missing | industry divisions \| manufacturing |
| companies of all other companies without C17, mining | 33 | why liabilities are missing | industry divisions \| mining |
| companies of all other companies without C17, construction | 33 | why liabilities are missing | industry divisions \| construction |
| reports with no current section | 22361 | balance sheets with and without a current section, run of | all kinds \| the row's report tags no current section |
| reports with a current section | 1826 | balance sheets with and without a current section, run of | all kinds \| the row's report tags a current section |
| of them tagging current liabilities | 395 | balance sheets with and without a current section, run of | those that tag current liabilities |
| of them tagging current assets only | 1431 | balance sheets with and without a current section, run of | those that tag current assets only |
| item values compared | 2092935 | item values of 13.42 and 14.33 compared | rows \| compared |
| notes changed | 2833 | item values of 13.42 and 14.33 compared | rows that differ \| calculated liabilities |
| other rows changed | 0 | item values of 13.42 and 14.33 compared | other rows |
| rows that differ between the runs of 14.33 and 14.50 | 0 | item values of 14.33 and 14.50 compared | rows that differ \| calculated liabilities 0 |
| companies the search adds | 0 | search for companies to leave out, run of 2026-12-01 14.56 | rows to add |
| tests of the ordering tool | 10 | unit tests of the general tools, run of | test_order_by_information_gain.py |
| tests of the reader | 54 | unit tests of the general tools, run of | test_read_values_from_report_text.py |
| tests of the builder | 51 | unit tests of the general tools, run of | test_build_measure_tables.py |
| tests in all | 545 | unit tests of the general tools, run of | all programs |
| companies read again from the text run's own report | 927 | reports read again and those of the text run | with the same report |
| companies of the price queue in the order | 75 | groups of the order | companies with a rank in the price queue |
| their smallest rank | 7785 | groups of the order | smallest rank |
| their largest rank | 8177 | groups of the order | largest rank |
| in the price queue, without total liabilities | 15 | groups of the order | later in the price queue \| values missing 3 |
| in the price queue, with total liabilities | 60 | groups of the order | later in the price queue \| values missing 2 |
| no row in the price queue, without total liabilities | 377 | groups of the order | no row in the price queue \| values missing 3 |
| no row in the price queue, with total liabilities | 475 | groups of the order | no row in the price queue \| values missing 2 |
| no row in the price queue | 852 | order of the reading of liabilities, run of | no row in the price queue |
| largest bits of the order | 0.4743 | order of the reading of liabilities, run of | largest |
| smallest bits of the order | 0.3421 | order of the reading of liabilities, run of | smallest |
| companies without prices on disk or in the stretch | 0 | order of the reading of liabilities, run of | prices on disk 0 \| in the stretch of the next price run 0 |
| reports asked for after the check | 926 | reading again of the 927 reports | companies asked for |
| reports read | 927 | counts of the reading again, run of 2026-12-01 15.30 | read 927 |
| 10-K | 682 | counts of the reading again, run of 2026-12-01 15.30 | 10-K |
| 20-F | 116 | counts of the reading again, run of 2026-12-01 15.30 | 20-F |
| 10-Q | 114 | counts of the reading again, run of 2026-12-01 15.30 | 10-Q |
| 40-F | 15 | counts of the reading again, run of 2026-12-01 15.30 | 40-F |
| bytes in all | 2070299996 | counts of the reading again, run of 2026-12-01 15.30 | bytes in all |
| largest report | 62666618 | counts of the reading again, run of 2026-12-01 15.30 | largest |
| total liabilities read | 667 | counts of the reading again, run of 2026-12-01 15.30 | item \| total_liabilities |
| of them inside the balance sheet that balances | 539 | counts of the reading again, run of 2026-12-01 15.30 | item \| total_liabilities |
| current liabilities read | 606 | counts of the reading again, run of 2026-12-01 15.30 | item \| current_liabilities |
| of them inside the balance sheet that balances | 524 | counts of the reading again, run of 2026-12-01 15.30 | item \| current_liabilities |
| non-current liabilities read | 118 | counts of the reading again, run of 2026-12-01 15.30 | item \| noncurrent_liabilities |
| of them inside the balance sheet that balances | 83 | counts of the reading again, run of 2026-12-01 15.30 | item \| noncurrent_liabilities |
| companies with a liability total read | 867 | counts of the reading again, run of 2026-12-01 15.30 | companies with a liability total chosen |
| without | 60 | counts of the reading again, run of 2026-12-01 15.30 | companies with a liability total chosen |
| companies placed | 768 | counts of the reading again, run of 2026-12-01 15.30 | placed by the builder \| companies placed \| |
| placed by the same printed number | 761 | counts of the reading again, run of 2026-12-01 15.30 | by the same printed number |
| placed within rounding | 7 | counts of the reading again, run of 2026-12-01 15.30 | rounded differently |
| not placed, no year matches | 75 | counts of the reading again, run of 2026-12-01 15.30 | match no year |
| not placed, no total assets read again | 24 | counts of the reading again, run of 2026-12-01 15.30 | no total assets read again |
| values placed | 1243 | counts of the reading again, run of 2026-12-01 15.30 | values read again |
| total liabilities placed | 592 | counts of the reading again, run of 2026-12-01 15.30 | values placed \| total_liabilities |
| current liabilities placed | 550 | counts of the reading again, run of 2026-12-01 15.30 | values placed \| current_liabilities |
| non-current liabilities placed | 101 | counts of the reading again, run of 2026-12-01 15.30 | values placed \| noncurrent_liabilities |
| with a level in units | 611 | counts of the reading again, run of 2026-12-01 15.30 | with a level in units |
| as printed only | 632 | counts of the reading again, run of 2026-12-01 15.30 | without a known scale |
| total liabilities as read | 283 | counts of the reading again, run of 2026-12-01 15.30 | H03_total_liabilities_as_read |
| current liabilities as read | 277 | counts of the reading again, run of 2026-12-01 15.30 | C17_current_liabilities_as_read |
| non-current liabilities as read | 51 | counts of the reading again, run of 2026-12-01 15.30 | C18_noncurrent_liabilities_as_read |
| non-current calculated as total less current | 149 | counts of the reading again, run of 2026-12-01 15.30 | C18_noncurrent_liabilities_calculated_as_total_less_current |
| companies with total liabilities now | 538 | counts of the reading again, run of 2026-12-01 15.30 | with total liabilities, read or calculated |
| with current liabilities now | 277 | counts of the reading again, run of 2026-12-01 15.30 | with current liabilities |
| with non-current liabilities now | 200 | counts of the reading again, run of 2026-12-01 15.30 | with non-current liabilities, read or calculated |
| rows whose total differs from assets less equity | 21 | counts of the reading again, run of 2026-12-01 15.30 | differ from total assets less equity |
| rows whose total differs from the parts | 2 | counts of the reading again, run of 2026-12-01 15.30 | differ from current plus non-current |
| values not found as printed by the raw-file check of 15:19 | 2 | raw-file check on the tables of 14.50 and 15.16, a superseded run | NOT VERIFIED |
| candidate rows whose digits were given back | 34 | choice of the rows read again, run of 2026-12-01 15.29 | given back with every digit |
| values of the build of 15:16 that took a scale from outside their balance sheet | 71 | scales of the values read again in the build of 15.16 | not both chosen inside |
| entries not verified by the raw-file check of 15:32 | 0 | raw-file check on the tables of 14.50 and 15.30 | entries not verified |
| numbers of report text found as printed | 8349 | raw-file check on the tables of 14.50 and 15.30 | the number stands in the text of the company's report |
| checks of the tables passed | 26 | check of the tables of measures in force, run of 2026-12-01 15.30 | checks |
| findings of the column check | 2 | column check on the tables of 14.50 and 15.30 | total \| findings |
| rows naming more than one report in the company table | 31884 | counts of the reading again, run of 2026-12-01 15.30 | rows whose values name more than one report |
| of companies | 10761 | counts of the reading again, run of 2026-12-01 15.30 | rows whose values name more than one report |

# Companies left out of the collection, one corrected value, and two questions answered

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's message of 20:48 (decision record, entries 459 and 460). It holds what the AI checked, what it changed at the student's order, and its answers to the two questions of that message. The rules of removal are the student's; how each is read is the AI's and is stated in entry 459.

Every number in the tables was printed by a program; `check_note_numbers.py` of this folder builds the rows from the saved outputs and requires that this note holds them word for word.

## 0. In short

- **The pipeline converts no currency of a company's values.** Its one conversion turns a company's largest total assets into U.S. dollars, for the size of a company. It cannot reconcile a company whose reporting currency changes.
- **So 159 companies left the list of targets:** the 155 whose profit stands in more than one currency over their fiscal years, and 4 with a purchase obligation tagged as a count. The coverage went from 16,171 to 16,012 companies.
- **They stay out.** A list in git names them; the coverage reads it at every build; every stage that spends requests or tokens reads the coverage. A program finds new such companies after stages 4 and 6.
- **The run of 2026-12-01 needs another queue file,** named in section 5: the queue of the keyed draw with the rows of these companies left out and nothing else changed.
- **269 further companies mix currencies in another way.** They were counted and not removed; that is the student's to say.
- **The misprinted value is corrected** in a way that a new run keeps: stage 14 reads a table of corrections. A plain change of the table would have been undone by the next run.
- **Both questions: yes.** Neither change was made; sections 7 and 8 say what each would be, with counts.

## 1. What the pipeline converts: the check that the order asks for

- **Exchange rates are on disk:** the BIS's rates against the U.S. dollar by the year and by the month. Stage 14 writes them into the table of economy measures as series of their own.
- **One conversion exists.** `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py`, command sizes, divides the largest total assets of a company that reports in another currency by the yearly average rate (875 companies, 865 converted). The result is used only for the size of a company, a feature of the price queue and of the keyed draw.
- **Stages 4, 6 and 14 convert nothing.** A value stands in the currency of the fact it was read from. The four ratios of stage 14 are free of the currency where both inputs are in one currency; levels such as profit or total assets are not, also for a company that reports in one foreign currency throughout.
- **So the pipeline cannot convert or reconcile** the records of a company whose reporting currency changes. A conversion could be built from the rates on disk without a request, but it needs rules that the student has not set (which rate for a flow and which for a balance), and the order rules out a method that costs more than a correction after the fact. None was built.

## 2. Who left the list of targets

| Rule or count | Companies |
|---|---|
| R1, the profit stands in more than one currency over the fiscal years | 155 companies |
| R2, a purchase obligation is tagged in a unit that is no currency | 4 companies |
| The list `Companies left out of the collection.tsv` | 159 companies |
| The 155 companies of R1 | 127 on the training side, 28 on the test side; 25 home economies, most of them in CA 52, CN 29, US 14, GB 9, AU 9, FR 5, IL 4, AR 3; 22 have a price file on disk (26 files), and their 3,026 months left the price table |
| The 4 companies of R2 | Matson, Inc. (3453): 2013-12-31: 2.00 item; ALASKA AIR GROUP, INC. (766421): 2022-12-31: 240.00 aircraft; 2023-12-31: 204.00 aircraft; AIR METHODS CORP (816159): 2010-12-31: 37.00 Decimal; Aircastle LTD (1362988): 2011-12-31: 1.00 Aircraft |
| Companies of the list that are not covered now | 159 of 159 |
| Counted and NOT removed: another item changes currency over the years | 124 companies |
| Counted and NOT removed: the values of one fiscal year are in more than one currency | 266 companies |
| Counted and NOT removed: another item in a unit that is no currency | 0 companies |
| Counted and NOT removed, in all (a company can be in two of the three counts) | 269 companies |

- **R1** is the AI's reading of "companies that change their financial information reporting currency across the available data windows", with the student's count of 155: the profit by fiscal year of stage 4 stands in more than one currency over the company's fiscal years.
- **R2.** The five values are counts under a tag whose name says "minimum quantity required". Nothing on disk gives a price for an aircraft or says what "item" and "Decimal" count, so they cannot be turned into amounts.
- **A lighter way for R2,** not taken because the order says to remove the companies: to leave only these five values out and keep the four companies. If the student prefers it, the four rows are taken out of the list and the tag is taken out of the family of purchase obligations.
- **The counted companies stay in the list of targets.** For them stage 14 leaves a ratio empty where its two inputs are in different currencies, so no ratio is wrong; their levels stand side by side in different currencies. They are listed in `Processed data/Companies left out/companies that mix currencies otherwise (counted for the student, not left out).tsv`.
- **To put a company back:** take its row out of `Companies left out of the collection.tsv` and build the coverage anew. No program takes a row out.
- **Nothing downloaded was deleted.** The 26 price files of 22 of these companies are still on disk; the price table no longer reads them.

## 3. How the pipeline keeps them out

- **The list:** `Companies left out of the collection.tsv` at the top of the variant, one row for each company with its rule and the evidence. It is meant to be in git, so that a copy of the repository starts with it.
- **Stage 6b, a program:** `General tools/find_companies_to_leave_out.py`. Its command find reads the profit table of stage 4 and the item table of stage 6, prints what the two rules find, and with `--write` adds the companies that are new. It only ever adds: after a company has left the coverage, stage 6 no longer reads it, so rule R2 could not find it a second time; without a list that is kept it would come back.
- **The coverage:** `General tools/collection_coverage.py build` reads the list. A listed company is not covered, and the column reason of the coverage table names the rule. A build that changes the covered set is still refused unless the option that says the student ordered it is given.
- **Requests and tokens.** The stages that spend them are 7 (reports from the SEC), 9 (agent reads) and 13 (prices). Each reads the coverage and passes over what is outside. Stage 6b and stages 4 and 6 read the SEC's bulk file on disk and cost neither.
- **In a run from the start:** stage 4, then stage 6b (rule R1 needs only the profit table), then the coverage, then stage 6, then stage 6b again (rule R2 needs the item table), and the coverage once more if the list grew.

## 4. What changed in the tables

| Table | Before | Now | Change |
|---|---|---|---|
| Covered companies (stage 3) | 16,171 | 16,012 | 159 leave, 0 enter |
| Item values (stage 6): companies with a value; rows | 15,244; 1,891,314 | 15,085; 1,870,450 | 159 companies and 20,864 rows fewer |
| Company measures by fiscal year (stage 14): companies; rows | 15,244; 130,959 | 15,085; 129,341 | 159 companies and 1,618 rows fewer |
| Month-end prices (stage 14): companies with a row; pairs of company and symbol; months | 507; 559; 64,043 | 485; 533; 61,017 | 22 companies and 3,026 months fewer |
| Corrections of values from report text (stage 14) | none | 1 in the table of corrections | 1 value written with the corrected number; 0 corrections without a value to correct |

- The tables of before are kept in folders of `Processed data/` whose names say that they are superseded and why. Nothing was deleted.
- The 64 covered home economies are the same as before, so the tables of economy measures were not built again.
- The profit table of stage 4 holds every company, covered or not, as before. Rule R1 reads it; if these companies were taken out of it, the rule could no longer find them.
- The price tool's own queue and weights were built anew for the new coverage.

## 5. The run of 2026-12-01

| What | Count |
|---|---|
| Rows of the queue of the keyed draw | 8,181; 106 are of companies left out (4 of them inside the stretch that was planned); 8,075 are kept |
| The first 425 symbols still to fetch | before: they reach rank 522, 391 companies, 1 symbol for a company left out; now: rank 523, 391 companies, 0 symbols for a company left out |
| Symbols still to fetch in the whole queue | 9,782 before, 9,654 now |

- **The loop reads the queue file it is given and does not look at the coverage.** The queue of the keyed draw was therefore written a second time without the rows of the companies left out: `Processed data/Price collection/price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv`. Order, ranks and chances are those of 13:40; the queue was not built anew. The first file stays as it is.
- **The command of the run names this file now:**

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **Not tried:** a dry run of the tool's command fetch on the new file. The app's permission system refused that command, and the AI did not go around it. What was checked instead: the price tool's own function that picks the next symbols reads the new file and gives the counts of the table above, and the tool's 41 tests pass.
- The companies of one more rank are reached, because one request no longer goes to a company left out.

## 6. The corrected value

- **What:** the equity of company 794929 at the end of 2018, in `company values from report text.tsv`: -75,359 in place of -753,598. The report prints "(75,3598)"; its own lines above give an opening equity of (69,208) and a loss of (6,151).
- **How:** a row in `Corrections to values from report text.tsv` at the top of the variant. Stage 14 applies it at every run and writes into the column notes what was read, what it was corrected to, and why. The agent's answer file is as it was written.
- **On the student's assumption** that a new run would not bring the error back: stage 14 builds this table anew from the answer files at every run, so a change made only in the table would have been lost. With the table of corrections it holds.
- **A guard:** the correction applies only while the run still holds the number that was read. If the answer file ever holds another number, the correction is counted as not applied and the value is left as the run gives it.
- The ratio of equity to total assets of that row is now -27.29 where it was ten times that.

## 7. Question: can profits be listed under the year in which they were accrued?

**Yes.** The profit table already lists each profit under the end date of its fiscal year, a day and not a year. Only `profit_outcomes` of the price tool and three one-off programs cut that day down to its calendar year.

| Way of naming a fiscal year | What happens in the profit table of the covered companies |
|---|---|
| Covered companies with a profit by fiscal year; fiscal years in the profit table | 15,085; 127,531 |
| (a) The calendar year of the fiscal year end, as now | 1,112 fiscal years share their year with another of the same company (692 companies); 946 of 110,500 pairs "this year against the year before" are not two fiscal years that follow each other |
| (b) The calendar year in which most days of the fiscal year lie | 722 fiscal years share their year (506 companies); 649 of 111,068 pairs are not two fiscal years that follow each other |
| (c) No calendar year: a fiscal year against the one that ends 350 to 380 days before it | 110,493 pairs |
| Two fiscal year ends of one company that follow each other in the table | 1 to 10 days apart: 122 (88 companies); 11 to 349 days apart: 1,086 (503 companies); 350 to 380 days: 110,493; 381 to 760 days: 535; more than 760 days: 210 |

- **Naming a fiscal year by the calendar year in which most of its days lie** (row b) is what "the year in which the profit was accrued" asks for: a fiscal year that ends on 2011-01-01 belongs to 2010. It removes a third of the clashes, not all.
- **The clashes that stay are not a matter of naming.** In 1,208 places two fiscal year ends of one company lie less than 350 days apart. Either one fiscal year stands under two end dates a few days apart, because two filings date a year of 52 or 53 weeks differently, or two periods of twelve months overlap after a company changed its fiscal year. Stage 4 keeps both as fiscal years.
- **What the change would be:** stage 4 writes the first day of each period beside its last; fiscal year ends of one company that lie within ten days of each other become one fiscal year; of two overlapping periods one is kept by a rule that the student sets; a column gives the calendar year in which most days lie; and a fiscal year is compared only with the one that ends 350 to 380 days before it, in one currency. Stages 4, 6 and 14 would be run again.
- **Not changed.** The message asks whether it can be done.

## 8. Question: can assets and equity from filings of different days be aligned?

**Yes.** Both values are of the same day, the fiscal year end. What differs is the filing in which stage 6 found each: it takes, item by item, the value of the annual report filed first. The SEC's file names the filing of every fact, so both values can be taken from one filing.

| What | Count, in the tables after the removal |
|---|---|
| Equity and total assets: rows in one currency; rows where equity is above total assets | 116,623; 201 |
| Equity: rows whose two values come from filings of different days; of them with equity above total assets | 4,829; 126 |
| Equity: of those rows, one filing holds both values; no filing holds both | 2,698; 2,131 |
| Equity: where one filing holds both, they are the table's two values; at least one differs | 2,148; 550 |
| Equity: rows with equity above total assets for which one filing holds both; of them no longer above when both are taken from that filing | 74; 68 |
| Physical assets and total assets: rows in one currency; rows where physical assets is above total assets | 98,653; 349 |
| Physical assets: rows whose two values come from filings of different days; of them with physical assets above total assets | 1,740; 184 |
| Physical assets: of those rows, one filing holds both values; no filing holds both | 1,638; 102 |
| Physical assets: where one filing holds both, they are the table's two values; at least one differs | 965; 673 |
| Physical assets: rows with physical assets above total assets for which one filing holds both; of them no longer above when both are taken from that filing | 179; 165 |

- **Where one filing holds both values, taking both from it removes the impossible relation in 68 of 74 rows for equity and in 165 of 179 rows for physical assets.** That is strong evidence that the mix of filings causes these rows.
- **Where no filing holds both** (2,131 rows for equity), the two values cannot be aligned this way; such a row could be marked.
- **What the change would be:** in stage 6, choose for each fiscal year the annual report filed first for that year and read every item from it; take a value from a later filing only where the first lacks the item, and mark it. Stages 6 and 14 would be run again.
- **Not changed.** The message asks whether there is a way.

## 9. Checks

| Check | Result |
|---|---|
| Column check on the tables in force after the removal | 121 tables, 3,567,261 rows; findings 2 (the cell with two dates, counted twice); faults in the price table 0 |
| Lookup in the raw files after the removal | item values 1,870,450; profit figures 131,171; economy values 200,040; key rows 14,381; values corrected by the table of corrections 1; entries not verified 0 |

- The project's own checks on the tables after the removal: `Checks/check_measure_tables.py` 14 of 14, `Checks/check_price_queue.py` 18 of 18.
- Tests: `General tools/test_find_companies_to_leave_out.py` 11 (new), `General tools/test_collection_coverage.py` 32 (2 new), `General tools/test_build_measure_tables.py` 31 (3 new), `General tools/test_price_collection.py` 41, `General tools/test_price_draw.py` 19, `General tools/test_find_item_values.py` 16; none failed, and each new set reports a planted error.
- No row of a company of the list stands in the tables in force, in the price tool's queue or in the new queue of the draw (counted by program; nine tables).
- **Checks of today's earlier notes.** Those notes describe the tables before the removal, and their checks compute from the tables in force. After the removal: the check of the description of the information estimates refuses to run (it can no longer put the state of 13:40 together: 105 companies of the queue's copy are neither given nor in the frame now); the two checks of the notes on the keyed draw stop with an error at a company that is no longer covered; the check of the note on options for a coverage rule fails 8 of its 150 checks. Still passing: the check of the note on whose prices a file holds (50 of 50), the check of the draw from files in git (7 of 7), the checks of the data check and of the answer on code changes (25 and 17 rows), and the check of the API rules. The notes' numbers were right for the tables they describe, which are kept; to run those four checks again they would have to read the kept tables. That needs the student's word. The output of all nine runs is in this folder.

## 10. Not done, and the student's to decide

1. **The 269 companies that mix currencies otherwise.** Remove them too, or keep them.
2. **The two changes of sections 7 and 8.**
3. **Rule R2:** the four companies, or only their five values.
4. **The 26 price files** of 22 companies left out are on disk. The AI deletes none of them.
5. **The price tool** still counts a company as having prices by its own test of shared days (decision record, entry 447); unchanged.
6. **Nothing is committed.** The list and the table of corrections are meant to be in git; so are the programs.

## 11. Files

- At the top of the variant: `Companies left out of the collection.tsv`, `Corrections to values from report text.tsv`.
- Programs: `General tools/find_companies_to_leave_out.py` with `General tools/test_find_companies_to_leave_out.py`; changed: `General tools/collection_coverage.py`, `General tools/build_measure_tables.py` and their tests.
- In this folder: `follow_up.py` (commands queue, years, filings, left) with its saved outputs; copies of the outputs of the pipeline's programs before and after; the outputs of the two data checks on the tables after the removal; `check_note_numbers.py`.
- Under `Processed data/` (not in git): the tables built anew, the tables of before under names that say so, the new queue file, and the table of the 269 companies.

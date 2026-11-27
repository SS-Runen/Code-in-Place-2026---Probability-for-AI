# Facts for the design of a sampled correctness check of the extractions

Written by the AI (Claude Opus 5.5) on 2026-11-27 as the brief's fact sheet for a helper agent. Every number below was printed by a program of this folder on 2026-11-27 (`company_features.py`, `economy_coverage.py`, `summary_tables.py`, `sampling_frame.py`, `agent_launches_from_transcripts.py`) or stands in a record file named beside it. Nothing here is the student's text; nothing was decided by the student beyond the rulings cited.

## 1. The student's goal for this work (2026-11-27, quoted)

"I want to perform an analysis that checks the correctness of the extractions from a sample of data." The student asked to: deduce the order and the method version under which companies were processed, without redoing the review per company, "to decide how to sample companies across time, extraction method applied, and business characteristics"; find "what characteristics could affect company data extraction quality (measure definitions, measures that describe the business, document type, 'filing' or 'disclosure' type, data source, etc.)"; and "Develop a method to sample companies that picks samples from strata organized based on data features or characteristics that might have an effect on data extraction quality."

## 2. The project in one paragraph

Variant "Evaluation of AI-designed Investment Models": relate share-price changes over holding periods of one month to five years (window January 2010 to December 2025) to company profitability and to economic indicators of the company's jurisdiction. The measures are listed in `Measures register (readable view).md` (variant folder). Company items read so far: net income (profit), total assets, equity, cash from operations, capital expenditure, physical assets, revenue, interest or investment income, total liabilities and equity (helper). The master split (`Data splits/Split register.md`): 21,317 companies by company number, stratified by industry division, one in five on the test side (4,264 test, 17,053 training). The student's rule on the test side (decision record, entry 144): the test set may be viewed and tested against; nothing measured on it may influence the training side.

## 3. The extraction products (units = one extracted value)

From `sampling frame - units.tsv` (one row per value) and `sampling frame - strata counts.tsv` (counts per stratum), both in this folder.

| Product | What | Units | Companies | Method versions |
|---|---|---|---|---|
| tagged_profit | profit per company and fiscal year from the SEC company facts file (`Processed data/Company profit/profit by company and year.tsv`), by a cascade of methods | 131,288 | 15,572 | one run of one program (record.json: code SHA-256 69cd3f03…, written 2026-11-25 20:06); the column "method" says which of nine methods gave the value: 1 net income 117,015; 2 profit including minority owners 6,221; 3 international standards 6,111; 4 available to common shareholders 1,729; 6, 7, 8, 9 together 212 |
| program_accepted | values read from report text that programs accepted without an agent: agreement of methods (6,970) and the identity rule (69) | 7,039 | 1,475 | one run (`accepted values.tsv` 12:59:45 on 2026-11-26; its "second writing" is identical byte for byte) |
| agent_spot_check | one line per item read by a Sonnet 5.5 helper agent from one report each (`.../spot checks/answers/<company>.tsv`) | 5,475 | 1,013 | four versions, see section 4 |
| pattern_reader | the first text reader's picks (`Processed data/Values from report text/chosen values.tsv`) | 16,361 | 2,011 | several runs kept as superseded files; the current file was written 2026-11-26 03:42; whether this product is still in use is not settled |

Statuses of the agent lines: found 4,086, not disclosed 1,265, unclear 124. The text path holds 2,013 companies without tagged facts; 1,869 reports were run by the programs; 1,823 of them had items left open and got a spot-check request; 1,013 requests are answered (lines 1 to 1,013 of the fixed order file `order of the spot checks.txt`, without a gap). The run is paused at the student's order.

## 4. Versions of the agent spot checks (from the session transcripts, by program)

The program `agent_launches_from_transcripts.py` read every helper-agent launch in the two session transcripts that ran the spot checks; `company features.tsv` ties each answer file to the last launch for that company before the file's time (all 1,013 tied).

| Version | Task file the prompt names | Effort passed with the call | Lines of the order file | Companies | Answer lines | When (2026-11-26/27) |
|---|---|---|---|---|---|---|
| v1 | `task for a spot check.md` | not given (the documented default is medium; the record does not show the level) | 1 to 50 | 42 | 228 | 13:09 to 13:15 |
| v2 | `task for a spot check (one company at a time, no limit on the search).md` | not given | 2 to 238 (8 of lines 1 to 50 were run again after a faulty form) | 196 | 1,061 | 13:19 to 14:30 |
| v3a | `task for a spot check (one company at a time, with search hits).md`; search-hit files written 15:14 to 15:21 | high (one company, line 477, max) | 239 to 878 | 640 (639 at high, 1 at max) | 3,455 | 15:33 to 22:33 |
| v3b | the same task file; prompt reworded to give the company number for N | high | 879 to 1,013 | 135 | 731 | 22:36 to 07:37 |

The fixed order is a random-looking order of unknown rule (earlier test: rank correlation with company number −0.004; not sorted by a SHA-256 key under ten salts used in the project). Since each version took a contiguous block of lines, the versions fell on random-looking subsets of the companies. 33 answer files were rewritten by the same agent after a faulty form (cell counts or item lists); the rewrites pass the program form check.

## 5. Features available per company and per value

In `company features.tsv` (one row per company, 21,317 rows) and in the frame:

- **Report form of the text** (text path): 10-K, 10-Q, 20-F, 40-F. Agent lines: 10-K 3,558; 10-Q 651; 20-F 1,007; 40-F 259.
- **Report size** (bytes as fetched; small < 300,000; medium < 1,000,000; large): agent lines large 3,350, medium 1,307, small 818.
- **Country of the address** (company list; for the text path the cover page, found by a pattern checked by eye on 60 sampled companies: 54 right, 1 not confirmable, 5 without a country, none wrong): agent lines United States 3,427, other country 1,388, unknown 660.
- **Reporting currency** (agent lines only): USD 3,516, other 779, none or unclear 1,180.
- **Item** and **status** (found, not disclosed, unclear).
- **Period of the value**: agent lines with a period end before 2010: 1,510; 2010–2011: 1,823; later: 1,053; unknown 1,089.
- **Industry division and size category**: known only for companies in the SEC statement files; **every company of the text path has neither** ("no code").
- **Side of the master split**: agent lines training 4,371, test 1,104.
- For tagged_profit: method, form (10-K 114,832; 20-F 11,879; 40-F 1,542; amendments and transition reports 3,035), currency (USD 124,783; other 6,505), fiscal year, industry division, country group.

## 6. What is known about accuracy so far (the agent assignment guide, section 12; decision record, entry 349)

- In 12 annual reports with tagged figures (not the project's own reports), Sonnet 5.5 and Opus 5.5 read 96 tagged items with no wrong number; differences were in items that the report does not print as one plain line.
- Of the numbers in the project's own answers on disk (training side, counted 2026-11-26 16:05): reference reads 1,002 of 1,019 and spot checks 1,412 of 1,419 stand in the row the answer cites; none is absent from its report. This does not show that the row is the right line, or that sign, scale, period and status are right.
- Not measured: how often a reader picks the wrong line in the project's own reports; whether effort changes answers.

## 7. Costs and constraints for the check

- A spot-check read by Sonnet 5.5 at high effort took mostly 65,000 to 92,000 tokens; one at max effort 161,462 tokens. A whole-report read in the guide's test: Sonnet 5.5 at xhigh 0.77 USD and 88 seconds, Opus 5.5 at xhigh 1.39 USD and 83 seconds (the tool's figures).
- The guide's rules: one agent at a time for reading reports; agents download nothing; the form of an answer and whether its number stands in the cited row are checked by program; a value that matters is read a second time independently, for a sample by another model; disagreements are read again; records are never handed to an agent.
- The texts of the 1,869 reports of the run are on disk (`.../run on the remaining reports/texts/<company>.txt`). The filings behind the tagged facts are not on disk; checking a tagged value against its filing needs a fetch through the download gate (one at a time).
- The student decides sample sizes, the seed text and whether the test side is sampled.

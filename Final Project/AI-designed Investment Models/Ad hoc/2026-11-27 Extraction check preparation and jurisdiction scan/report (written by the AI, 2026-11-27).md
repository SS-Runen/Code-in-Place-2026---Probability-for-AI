# Extraction check preparation and jurisdiction scan

Written by the AI at the student's order of 2026-11-27: sections 0 to 4, 6 and 7 by Claude Opus 5.5 (the session's model from the student's switch at 07:36:51 on 2026-11-27), sections 5 and 8 by Claude Fable 5.2 (the session's model from the student's switch at 08:49:23). It is the AI's analysis, not the student's text and not a result of the project. Nothing here was decided by the student unless an entry of the decision record is cited for it. Every number was printed by a program of this folder on 2026-11-27 and is checked again by `check_report_numbers.py` (with a planted-error mode); sources marked **M** are the AI's memory and were not read at a source today.

**The order (quoted in part):** pause the extraction after the next company; refresh how jobs are delegated; "Do an initial scan of what jurisdictions data is accessible either on this repository or from known sources"; prepare "an analysis that checks the correctness of the extractions from a sample of data": deduce the processing order and version without reviewing companies one by one, find the characteristics that could affect extraction quality, "Develop a method to sample companies that picks samples from strata", and describe how diverse, complete and well suited the data are to the goals (cells 36 to 39 of `W6 Alignment. Beyond PAI.ipynb`).

## 0. State of the extraction (paused)

- Line 1,013 of the fixed order (company 1279740) was processed; its answer passes the form check (1,013 answer files, 0 faults, 1 warning). No agent was started after it. The next line would be 1,014 (company 1316854).
- **"Added to the master split" did not happen and does not happen in this flow.** The master split (`Data splits/master/units.csv`, `Data splits/Split register.md`) is the company-to-side table of 2026-11-25 18:55 (21,317 companies; 1279740 is on the test side). No extracted value of any company stands in `Data splits/`, and `merge_spot_checks.py` has never been run, so the spot-check answers stand only in `answers/`. The student's word for this: the master split is the master training and test data.

## 1. How the jobs of this order were assigned (the agent assignment guide, refreshed)

The guide (`2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md`, section 2.2) was read again in full. Applied here:

| Job | Kind (guide) | Who did it |
|---|---|---|
| Counting, joins, reading the transcripts, file times, coverage tables | D and H: a program | the AI's own programs in this folder |
| Timeline of method changes from the project's records | B: knowledge work over many documents | a helper agent, Sonnet 5.5 at maximum effort, one output file, every point with file and line |
| Design of the stratified sampling method | E: design of methods, statistics | a helper agent, Fable 5.2 at maximum effort (the guide's first choice; Fable's weekly limit was 8% used) |
| This report, the log entries, the file index | G: records | the AI only |

When the jobs were assigned, the session's own model was Opus 5.5, which the guide names as the fallback for kind E and F; the AI therefore handed the design (kind E) to Fable and kept the programs and the checks. The student switched the session to Fable 5.2 at 08:49:23, while the design agent was still at work; the check of the design (section 5.1) and sections 5 and 8 were done after that switch.

## 2. Jurisdictions and economic data

### 2.1 What links a company to a jurisdiction now

- The student's ruling (measure E08; `Rulings on measures and what followed.md`, sections 24 and 26): "a company gets the indicators of its country of listing or reporting". Revenue by geography was dropped (D03), so no file says where a company earns its income.
- What exists per company: the country of the business address in the company list (`Processed data/Company list/companies.tsv`), known for the 16,903 companies that appear in the SEC statement files; blank for 4,414. For the text path, the AI's program read the country from the cover page ("Address of principal executive offices"): found for 1,668 of the 1,869 reports of the run. The pattern was checked by eye on two keyed samples of 30: of 55 countries assigned, 54 right, 1 not confirmable from the text shown, none wrong; 5 got no country.
- **An address is not where the income is.** A company with offices in Nevada and plants in Vietnam, or one registered in the Cayman Islands, gets the address's indicators. Company 1279740, the last one processed, is incorporated in Nevada with offices in Ho Chi Minh City (its cover page, row 20).

### 2.2 What is on disk, by country (`economic data on disk by country.tsv`, `economy_coverage.py`)

Tiers (the AI's thresholds): **monthly** = United States (BEA monthly accounts on disk); **quarterly** = a BIS series with at least 48 of the 64 quarters 2010 to 2025 (credit to government, private sector, households, firms; debt service ratio); **yearly** = World Bank yearly indicators with at least 12 of 16 years (14 indicators: GDP, growth, GDP per person, income per person, household and government consumption, prices, real interest rate, private credit, central-government debt, exchange rate, unemployment); **none**.

| Companies | Monthly | Quarterly | Yearly only | None | No country known |
|---|---|---|---|---|---|
| All 21,317 | 14,982 | 3,191 | 334 | 64 | 2,746 |
| Text run, 1,869 | 1,253 | 393 | 19 | 3 | 201 |
| Answered spot checks, 1,013 | 680 | 214 | 10 | 1 | 108 |

- **The quarterly tier is credit only.** Outside the United States, the series on disk for income, spending, wages and private GDP (E03 to E07) do not exist: E04 has data-set descriptions only (Eurostat, 23 European areas listed), E03, E05 and E07 were read in the browser and are not on disk, E06 is the U.S. file of the BEA. For other countries only the World Bank's yearly series cover GDP, prices, jobs and spending.
- **Not in any file on disk:** Taiwan (41 companies; not a World Bank country, not in the BIS credit files; exchange rates only), Jersey, the British Virgin Islands and a few small places.
- **Publication dates** (what was known on a date) exist only for the United States (ALFRED, read in the browser, not on disk; `Data source catalogue.md`, section 9.5).
- **No processed table exists for any economy measure** (`Measures register.tsv`, rows E01 to E08): everything above is raw downloads.

### 2.3 Beyond the disk: plausible sources (M, not checked today)

From the AI's memory: OECD members (38) and its "key partners" (Brazil, China, India, Indonesia, South Africa) have monthly or quarterly national accounts, prices, jobs and rates through the OECD's data service; Eurostat covers the European Union quarterly; the IMF publishes yearly series for about 190 countries (the project read the IMF's yearly government-debt series in the browser: 194 countries, `Rulings…`, section 28); DBnomics, which the download gate reaches (`Rulings…`, section 6), republishes IMF, OECD, Eurostat and BIS series. Places where companies register while doing business elsewhere (Cayman Islands, Bermuda, British Virgin Islands, Jersey and the like) have little such data, and their figures would not describe the business anyway.

Counted by these memory groups (`country_groups_from_memory.py`):

| Address country | All companies | Text run | Answered |
|---|---|---|---|
| United States | 14,982 | 1,253 | 680 |
| Other OECD member (M) | 1,795 | 247 | 131 |
| OECD key partner (M) | 974 | 115 | 65 |
| Hong Kong | 219 | 22 | 11 |
| Taiwan | 41 | 0 | 0 |
| Place of registration of companies doing business elsewhere (M) | 248 | 10 | 6 |
| Other European Union member (M) | 15 | 2 | 0 |
| Other country | 297 | 19 | 12 |
| No country known | 2,746 | 201 | 108 |

### 2.4 Were extractions wasted for lack of economic data?

- **By the address, few.** Of the 1,013 companies answered by spot checks, 1 is in a country with no series on disk and 10 have yearly series only; 6 more have a registration address (M). 108 have no country known yet. Under the reading "country of listing", every company that reports to the SEC has U.S. indicators.
- **The larger risk is on the price side, not the economy side** (the AI's reading of the counts below). The text path is mostly companies that stopped reporting early: of its 2,013 companies, 1,515 filed their last periodic report in 2010 or 2011, and only 153 have a stock symbol in the ticker key (`Processed data/Ticker to company key/key.tsv`). Of the 1,013 answered, 757 last reported in 2010 or 2011 and 84 have a symbol in the key. Across all companies the share with a symbol is 9,633 of 21,317, and among companies with profit years 8,967 of 15,572. Without a symbol, no price change can be attached to a company's values; holding periods of one month to five years after a 2010 report need prices of companies that mostly ended, which the free price sources tried so far mostly lack (`Data source catalogue.md`, sections 7 and 8). Whether other symbols exist for these companies was not searched.

## 3. Processing order and method versions, deduced without reviewing companies

### 3.1 Programs over tagged facts and statement files

- Each current table of the tagged facts was written by one run of its program, one company at a time in a fixed order (ascending company number, or the row order of the company list), reading the company facts file as a stream (the helper agent's timeline, section 2.1, with the program lines). Earlier runs are kept beside them under names that say "superseded". The per-year profit table of the second profit run is identical byte for byte to the first run's (`cmp`), so its 131,288 values come from one version.
- A record naming the program by SHA-256 stands beside five folders only (company list, ticker key, company profit, commitments, essential items; listed by `find`). The tables made later in `Processed data/Essential items/` (physical assets and capital expenditure, size, revenue), the statement-file tables, the joined statement files, the pattern reader's values and the profit text search have none; for them the file time and the decision record are the only marks of version (timeline, gap G7).
- Within one table every company was processed by the same code; the order of companies inside a run does not change the result of these programs (the AI's reading of their design; not tested here).
- A ruling made after a table was written is not in it: cash from operations including discontinued operations (entry 302) is applied in the independent reader and in the agents' instructions, not in the tagged-fact tables, the statement-file tables or the pattern reader (entry 303; timeline, row 39). The same item can therefore follow two definitions across products.

### 3.2 The text path

- **The pattern reader** (`Processed data/Values from report text/chosen values.tsv`, 16,361 picks for 2,011 companies) is its second full run (02:01 to 03:42 on 2026-11-26); in a keyed sample of 15 companies, 10 of 120 picks were judged wrong (entry 258). Whether its picks are used is not settled.
- **Program readers on the 1,869 reports of the run:** one run each (`answers of the methods.tsv` 12:57 and `answers of the independent reader.tsv` 12:59 on 2026-11-26); the values accepted without an agent (`accepted values.tsv`, 6,970 values; its "second writing" is identical byte for byte) and the identity rule (69 values, 13:09) come from those runs. In the tests on fresh training-side reports the two-reader rule accepted 131 items with 1 different from the reference reads (second test) and 117 with 1 different (third test, of a changed reader; entries 293, 301). The reader was changed once more for the ruling on cash from operations (entry 303); that version made the run's accepted values and was not tested on fresh reports.
- **Agent spot checks:** the order is the fixed order file (index = line number; 1,823 lines; its drawing rule is not on record, see 3.3). Each answer file was tied by program to the agent launch that wrote it, from the two session transcripts (`agent_launches_from_transcripts.py`; all 1,013 tied). That gives four versions by task file and effort, with no gap and no review:

| Version | Task file | Effort passed | Lines | Companies | Answer lines |
|---|---|---|---|---|---|
| v1 | `task for a spot check.md` | not given | 1 to 50 | 42 | 228 |
| v2 | `… (one company at a time, no limit on the search).md` | not given | 2 to 238 | 196 | 1,061 |
| v3a | `… (one company at a time, with search hits).md` | high (line 477 max) | 239 to 878 | 640 | 3,455 |
| v3b | the same; the prompt names the company number for N | high | 879 to 1,013 | 135 | 731 |

- **Finer: 15 prompt versions** (`spot-check prompt versions by line.tsv`, written by `prompt_versions_by_line.py`; the prompt texts in `prompt templates of agent launches.tsv`). What changed, by the AI's comparison of the prompt texts and the rulings of the decision record:

| Lines | What the prompt or the files said then | Effort passed |
|---|---|---|
| 1 to 30 | first task file; Read, Grep and Write tools; pilot of 10, then a batch of 20 at once | not given |
| 31 to 50 | the same, plus "exactly 10 tab-separated cells"; a batch of 20 at once | not given |
| 2, 20, 31, 34 (run again) | second task file; no limit on how much of the report is read | not given |
| 3, 11, 38, 39 (run again) and 51 to 113 | a whole read is permitted where proportionate to what the programs left open (entry 317) | not given |
| 114 to 170 | item names only from the request's headings | not given |
| 171 to 191 | "9 tabs per line" | not given |
| 192 | "proportionate" means no thousands more rows of schedules, exhibits or parent-only statements; answer not disclosed or unclear (entry 324) | not given |
| 193 to 238 | an item not found is never left out | not given |
| 239 to 246 | third task file; Read and Write only; the search hits in their first writing as a map; an interim rule for bank revenue (entry 336) | high |
| 247 to 253 | search hits written again with the exact list of answer lines (entries 342, 343); the student's ruling on bank revenue in force (entry 344) | high |
| 254 to 874 | the same files, a shorter prompt (line 477 at max) | high |
| 875 to 878 | the line number given for N | high |
| 879 to 1,013 | the company number given for N | high |

- The 8 companies of lines 1 to 50 with a faulty form were run again by new agents under the second task file (transcripts; entries 316 and 318). The helper agent's timeline says "the same agents" (its row 45); that is wrong. Effort "not given" means the level is not on record (the documented default is medium; guide, section 6). The AI's progress files said "high" for the stretch run one company at a time; the transcripts show that is wrong for lines 1 to 238 (corrected in that file, section 9, and in the decision record).
- **Other launches found in the transcripts** that are not spot checks of the run: 108 spot checks of method tests on the training sample (08:10 to 09:10), 34 of the third test on fresh reports (10:02) and 147 reference reads, all without an effort setting.
- **The same deduction works for any later run** as long as the transcripts are kept: the programs need only the transcript files and the order file.

### 3.3 What is not known (the helper agent's timeline, section 3, and the AI's checks)

- The rule that drew the fixed order (an earlier test found no relation to company number and no SHA-256 key under ten salts). Because each version took a block of lines of a random-looking order, the versions fell on random-looking subsets of the companies; that makes versions comparable, but it is not proof.
- The text of the task and instruction files as they stood for lines 239 to 246, and of several programs as they stood for earlier outputs (gaps G3 and G6); hashes are kept only for the versions frozen for the three tests.
- No table of the project ties a value to the version that made it (gap G8); `company features.tsv` of this folder now does so for the spot checks (columns producing_launch_version, producing_launch_effort, producing_launch_time).
- Gaps that the transcripts close: the effort passed with every agent call (G1), the prompts (G2), which writing of the search hits lines 239 to 246 used (G4: the first; they were launched 15:04 to 15:08, before the second writing of 15:21), which lines of 1 to 50 ran as a group (G10: 1 to 30 and 31 to 50). The tokens per company (G9) are in the transcripts as well and were not extracted.

## 4. Features that may change the quality of an extraction

The AI's list, each with what is on disk to stratify by (counts in `sampling frame - strata counts.tsv`):

1. **Product and version:** tagged facts (profit by a cascade of nine methods), program-accepted text values, agent spot checks in four versions, the pattern reader. Program-accepted values were never read by an agent.
2. **The item and its definition:** balance totals; profit and cash; revenue and interest (the bank-revenue ruling, entry 344, makes "not disclosed" legitimate for banks and similar); physical assets and capital expenditure (sign as printed in text against positive tagged values; what counts as capital expenditure in mining and exploration companies).
3. **Status:** found 4,086, not disclosed 1,265, unclear 124 agent lines. In v3 at effort high (lines 239 to 1,013), "not disclosed" outnumbers "found" for interest or investment income (340 against 254) and nearly equals it for physical assets (236 against 243).
4. **The report form:** 10-K, 10-Q, 20-F, 40-F; a 40-F often keeps its statements in an exhibit that the text does not hold (all-unclear answers).
5. **Currency and standards:** of the 4,086 found agent lines, 756 are in a currency other than USD (CAD 290, EUR 129, RMB 65, …) and 17 name none or "unclear"; international standards change line names (profit method 3: 6,111 values).
6. **Country of the address** (United States, other, unknown).
7. **Report size** (bytes): small, medium, large.
8. **Period of the value:** 1,510 agent lines are for a period ending before 2010 (reports filed in 2010 about 2009).
9. **Kind of company:** banks, insurers, funds, trusts, holding companies, combined filings of several registrants. For the text path the kind is unknown by code: none of its 2,013 companies has an industry code.
10. **Effort and wording of the agent prompt** (v1 and v2 without an effort setting).

## 5. Sampling method (a helper agent's design, checked by the AI; options only, nothing decided)

**Files.** `sampling design for the correctness check (by a helper agent, Fable 5.2).md` (the design: 10 sections and 3 appendices) and `allocation_and_draw.py` (the program that prints every count, allocation and precision figure of the design and that would make the draw). The helper agent was given the two fact sheets of this folder. The second one (the addendum) was sent after the student asked whether the designer had been told how the order and the versions are known; the helper then wrote the program anew and wrote the design once, after it.

### 5.1 What the AI checked, and what it did not check

- The program file has the SHA-256 that the design names (first 16 of 64: 42e8714fb005b147).
- The program's own tests: 55, none failed; with its planted error the planted test fails.
- The AI ran the dry runs again: sizes A, B and C on the training side, size B on the test side and on both sides together, and seven other set-ups of size B (the run cut by the 4 versions and by the 15 prompt versions, a cut of the order after line 510, and four ways to bring in the use for the goal). Every figure of sections 5.3 and 5.4 was printed in those runs, and the design's tables show the same figures. `check_report_numbers.py` repeats twelve of these runs and compares.
- The AI counted again, with its own code and from the source files instead of the helper's frame, the counts that the strata rest on (companies with an agent answer by side and by price symbol; companies with program-accepted values only; the companies of lines 239 to 246; tagged values by side and price symbol; the profit values by method and by fiscal year; the texts above 9,000 rows). All are the same as the design's.
- The allocation of size B (160 reads over six groups, then over their form strata) worked out by hand from the rule as the design states it gives the design's numbers.
- The simulation of the design's section 6.4 was run again for size B at a correlation of 0.1 (1,000 repetitions, the program's fixed seed for the simulation): the same figures as the design's row. The cases at correlations 0 and 0.3 and those of size A were not run again.
- **No sample was drawn.** The program writes only when it is given a seed text and a new path. The folder and the project hold no sample file (a search of every file of the repository changed since 07:40 on 2026-11-27, which is before the helper was started). The helper says that it tested the writing path once, with a dummy seed text, into the session's scratchpad and deleted that file.
- **Not checked:** the program's 1,899 lines one by one (the AI read its imports, its file operations and its main function); the statements that the design marks with a double dagger (from the helper's memory); the helper's judgements. The precision figures assume a correlation of 0.1 between the values of one company; the one measurement on disk is 0.097, from 15 companies of another product (the pattern reader).

### 5.2 The method in short

1. **Two paths, because a check costs differently.** Text path (agent spot checks, program-accepted values, pattern-reader picks): one report text holds every value of a company, so the company is drawn, and one second read checks all its values in all three products. Tagged path (profit per company and fiscal year): every value needs its own filing fetched, so single values are drawn.
2. **Two judgements for every line:** faithful to the rule that its reader had, and fit for use under the definitions in force now. Without the two, a later ruling (bank revenue; cash from operations) would be counted as a reading error.
3. **Strata only from what is known before any check.** Text path: the group of the company (for a company with an agent answer, the stretch of the run that wrote the answer; or "program-accepted values only"), whether the company has a price symbol in the ticker key, and the report form. Tagged path: method, form and period, cut by the price symbol. A feature of a single value (item, status, currency, period) cannot be a stratum of a company sample; such features are reported as groups with their own estimate.
4. **Allocation.** Between groups in proportion to the square root of their number of values (between equal shares, which are best for comparing groups, and shares in proportion, which are best for the whole). Inside a group in proportion to the companies of its form strata, at least 2 per stratum. A group of at most 8 companies is read whole.
5. **Estimation.** The weighted share of wrong lines, with the variance taken between companies, and exact (Clopper-Pearson) intervals on an effective sample size with a floor on the assumed correlation. On simulated errors, size B, correlation 0.1, this interval held the true rate in 96.6% to 99.9% of the repetitions; "estimate plus or minus 1.96 standard errors" held it in 69.6% to 93.0%.
6. **The check.** A second reader of another model reads the whole report without the first answer and without the programs' picks. Programs compare field by field. Every difference gets a third look that does not know which answer is whose.
7. **The draw.** Inside a stratum the units are ordered by the SHA-256 of "seed text|draw name|stratum|unit", the construction of `General tools/split_tool.py`. The seed text is the student's. A larger size holds the smaller one.

### 5.3 The choices that are the student's, with what follows from each

Numbers are for the training side unless a row says otherwise. "Half-width" is half the width of a 95% interval in percentage points, if 5% of the lines are wrong. Of the 1,352 training-side companies with an agent answer (795) or with program-accepted values only (557), 100 have a price symbol in the ticker key (67 and 33).

**The size.**

| Size | Report texts to read (of them in strata read whole) | Tagged filings to fetch and read | All agent lines: half-width | All tagged values: half-width | Reads times 1.39 USD | Hours at 83 seconds a read, one after the other |
|---|---|---|---|---|---|---|
| A | 166 (106) | 60 | 3.8 | 8.2 | 231 | 3.8 |
| B | 266 (106) | 150 | 2.1 | 4.4 | 370 | 6.1 |
| C | 506 (106) | 300 | 1.2 | 3.0 | 703 | 11.7 |

The USD and hour figures multiply the reads by what one whole-report read by Opus 5.5 at effort xhigh cost in the guide's small test (reports below 9,000 text rows, in another harness; guide, section 12). They show an order of size and no more. The cost of a tagged read (a fetch through the download gate and a read of the income statement) is not measured.

**How the spot-check run is cut (size B).**

| Cut | Strata of the text path (of them sampled) | Report texts to read | What follows |
|---|---|---|---|
| The 4 versions | 21 (11) | 260 | Fewest strata. The 6 training-side companies answered under the interim rule for bank revenue (lines 239 to 246) are expected to give 0.6 reads, so the answers made under that rule may not be seen. |
| The 6 rule epochs (the helper's grouping of the 15 prompt versions; used for the design's tables) | 24 (12) | 266 | Every boundary at which a rule of substance changed is a stratum; the companies of lines 239 to 246 are read whole. The grouping is a judgement of the helper. |
| The 15 prompt versions | 35 (13) | 277 | No grouping by judgement. The prompt versions with at most 8 companies are read whole; the large ones get fewer reads each. |
| Epochs, with a cut of the order after line 510 (where the run stopped at the usage limit) | 28 (15) | 266 | Both halves of the long stretch are read in proportion; the half-width for all agent lines stays 2.1. |

**The use for the research goal (size B).** A value can serve the goal only if its company can get prices. The price symbol comes from today's ticker key, which was built in part by matching names; a company without a symbol today may get one.

| Option | Report texts to read (of them in strata read whole) | Of the 67 companies with an agent answer and a price symbol, expected among the reads | Half-width for their agent lines |
|---|---|---|---|
| The price symbol is only reported | 166 (6) | 9.2 | 9.5 |
| The price symbol cuts the strata | 170 (10) | 13.0 | 8.4 |
| The same, and a company with a symbol is twice as likely to be drawn | 170 (10) | 19.0 | 6.1 |
| The companies with a symbol are read whole, on top of the reads drawn at random (used for the design's tables) | 266 (106) | all 67, and all 33 with program-accepted values only | none: all are read |
| Only companies with a symbol are in the frame | 100 (4) | all 67, and all 33 | none: all are read. Nothing is learned about the other 1,252 companies, and the versions cannot be compared. |

The economy tier of the address country and the year of the last periodic report are reported as groups in every option; the design does not cut strata by them.

**The side of the master split.** Training side only; or the test side as its own sample (73 report texts, 32 of them in strata read whole, and 39 tagged filings under size B); or both sides as one population (332 report texts and 189 tagged filings); or the test side later, with the same seed text. Under the student's rule (entry 144) a figure measured on the test side may be reported and may not lead to a change that touches the training side.

**The second reader and the third look.** Which model and effort reads (the first readers were Sonnet 5.5 agents and programs; the guide asks for another model for a second read; its test ran whole-report reads by Sonnet 5.5 and Opus 5.5, not by Fable 5.2). Whether the second reader gets the search-hit file, which is a map that can lead two readers to the same wrong place: for every text, for the long ones only, or never. How the 67 texts above 9,000 rows (of 1,869) are read. Who gives the third look: another configuration, the AI's main session, or the student.

**The seed text and the draw name,** written into the decision record before the program is run with them.

**Rulings that a sample cannot settle** (design, section 5.5): whether the profit values of method 4 (net income available to common shareholders: 1,729 values) and of methods 6 to 9 (substitutes and calculated values: 212 values; no value of method 5 exists) count as profit; whether the 9,213 values with a fiscal year end before 2010 and the 951 with one after 2025 are in.

**Outside the sample.** The 124 lines answered "unclear" (in 38 companies) and the 32 companies whose answer file was written again after a faulty form could each get a look of their own.

**Not built yet,** and needed before any check: one instruction file for the second reader with the definitions in force now; the comparing program; the estimating program (two functions of `allocation_and_draw.py` can be imported for it); the fetch of filings for the tagged path.

### 5.4 What a check of these sizes can and cannot show

- It measures how often an extracted value is wrong. Values that were missed are counted only in the sampled reports, as a by-product.
- **No size detects a difference of a few points between two versions.** Under size B, with v3a at 5%, v1 must be at 18.1% or more to be told apart with a power of 80% (21.7% with the level divided by the 6 pairs of versions). The versions also differ in several things at once, and they fell on companies by an order whose rule is not known.
- The second reader is no truth: two readers can agree on a wrong value. A small keyed subsample of agreeing lines, looked at by the third reader, can bound that and cannot remove it.
- What is known so far, as differences from a whole-report reference read (for the pattern reader: the AI's own judgement), and not as error rates of the kind this check would give: 2 of 248 program-accepted values differed in the second and third test together (0.8%; exact 95% interval 0.1% to 2.9%); 7 of 207 items of the spot checks of the third test (3.4%; 1.4% to 6.8%); 10 of 120 pattern-reader picks were judged wrong (8.3%; 4.1% to 14.8%). The version of the program readers that made the run's accepted values was not tested on fresh reports (section 3.2).

### 5.5 The helper's own judgements (not adopted by the AI; the student decides)

The design marks each as "My judgement". Those that bear on a choice above: that reading whole the companies with a price symbol serves both the quality of the methods and the use for the goal; one configuration for all second reads, with Opus 5.5 at xhigh named as the one that the guide's test ran on whole reports; that the search-hit file is not given to the second reader; that companies with pattern-reader picks only are not read; that a test-side sample, if drawn, is held back until the methods are fixed from the training-side findings; that whether methods 4 and 5 to 9 count as profit is a ruling and not a question for a sample; that the economy tier and the last report should not restrict the frame. The AI passes these on as the helper's and recommends none of them.

## 6. Diversity and fit to the research goals

The goals (W6 notebook, cells 36 to 39): relate price movements over one month to five years to a company's measurable profitability and to economic indicators of the countries where it earns income; fit distributions; simulate; stratified training and test sets; measures robust to "non-material" changes.

| Feature | All companies | With profit years (tagged facts) | Text path | Answered spot checks |
|---|---|---|---|---|
| Companies | 21,317 | 15,572 | 2,013 | 1,013 |
| Industry code known | 16,827 | 15,378 | 0 | 0 |
| Address country United States | 14,982 | 12,523 | 1,253 | 680 |
| Address country elsewhere | 3,589 | 2,964 | 415 | 225 |
| Last periodic report in 2010–2011 | 2,177 | 81 | 1,515 | 757 |
| Last periodic report in 2021 or later | 11,926 | 9,807 | 50 | 31 |
| Stock symbol in the ticker key | 9,633 | 8,967 | 153 | 84 |
| Test side of the master split | 4,264 | 3,117 | 401 | 218 |

- **Sectors:** the companies with profit years spread over all ten industry divisions (manufacturing 4,975; finance, insurance and real estate 3,746; services 3,121; mining 1,146; transport and utilities 1,079; retail 691; wholesale 356; construction 149; farming 100; public administration 15; no code 194). The text path cannot be placed in a sector from the files on disk.
- **Size:** the SEC size categories are known for the companies in the statement files only (large accelerated 3,594 of those with profit years; non-accelerated 6,914; smaller reporting 2,758).
- **Time:** profit from tagged facts covers each fiscal year from 2010 to 2025 for 6,331 (2025) to 8,374 (2011) companies; the text path covers one report per company, mostly about 2009 to 2011.
- **Ended companies are in:** 2,177 companies stopped reporting in 2010 or 2011; this is the survivor-free set the student chose (entry 15), but their prices are the weak point (2.4).
- **Measures:** of the measures in use, only profit exists as values per company and year. The other company items exist as counts and states (which company has them in tagged facts), or as one year from report text; the built ratios (return on assets and equity, free cash flow, the bank and insurer columns), the price outcomes and every economy measure are not built (`Measures register (readable view).md`).

## 7. Completeness against the goals

| Needed for the goal | On disk now |
|---|---|
| Month-end prices, 2010 to 2025, for the companies (P01, P02) | 7 symbols; the fetch is not ordered; 9,633 companies have a symbol in the key |
| Profit per company and year (C01) | 131,288 company-years for 15,572 companies; one report per company for the text path |
| Other company items per year (C02 to C10) | counts and states only; the values are in the downloaded company facts file and can be read by program when a measures table is ordered (open point of the register) |
| Ratios and bank and insurer columns (C13 to C16, B01 to B03, I01) | not built |
| Economy measures per jurisdiction (E01 to E08) | raw downloads only (section 2.2) |
| Link company to jurisdiction (E08) | address country for 16,903 companies; cover-page country for 1,668 reports of the text run |
| Flows over the last four quarters | not built |
| Training and test sets | the company-to-side table only; no table copied yet |

## 8. The helper agents, facts for the next decisions, and open points

### 8.1 The two helper agents (guide, section 2.2; logged in the decision record)

| Output | Agent | Size of the job, as the tool reported it | What the AI checked |
|---|---|---|---|
| `version timeline of the extraction methods (by a helper agent).md` | Sonnet 5.5, effort max | 597,773 tokens, 153 tool uses, about 29 minutes | The points used in section 3 and in the addendum were checked against the decision record and the transcripts. One sentence is wrong (its row 45, "the same agents"; section 3.2). Its gaps G1, G2, G4 and G10 are closed by the transcripts (section 3.3). The rest of its 56 rows was not checked row by row. |
| `sampling design for the correctness check (by a helper agent, Fable 5.2).md` and `allocation_and_draw.py` | Fable 5.2, effort max | 788,141 tokens, 104 tool uses, about 83 minutes | Section 5.1. |

### 8.2 Facts for the decision whether the spot-check run goes on (no recommendation)

- 810 lines of the fixed order have no answer. The next is line 1,014 (company 1316854).
- 58 of these 810 companies have a price symbol in the ticker key. Of the 1,013 companies answered so far, 84 have one.
- The tokens and the time that the run used per company are in the transcripts and were not extracted (timeline, gap G9).

### 8.3 Open points for the student (nothing is started)

1. **The correctness check:** whether it is made now, and the choices of section 5.3 (size, cut of the run, use for the goal, side, second reader and third look, seed text). What is not built yet is listed there.
2. **The spot-check run:** whether it resumes at line 1,014, given 8.2 and section 2.4.
3. **The merge of the spot-check answers into a table:** `merge_spot_checks.py` has never been run. Before a merge, the table of the earlier revenue answers that are to be read as legitimate missing items has to be rebuilt (ruling of entry 344), and the sign of capital expenditure differs between the text values (negative, as printed) and the tagged values (positive); how the two are brought to one convention is not ruled.
4. **The pattern reader:** whether its picks are used at all (10 of 120 judged wrong in the AI's sample, entry 258).
5. **Rulings on what a value is:** profit methods 4 and 6 to 9; fiscal years that end before 2010 or after 2025; for equity, the readers took the total including non-controlling interests where both totals are printed, which is the AI's rule for reading and was not ruled.
6. **The economy side:** which sources beyond the disk are verified and fetched (section 2.3 is from the AI's memory); the link of a company to a jurisdiction is the address (measure E08), and an address is not where the income is.
7. **The price side:** 9,633 of the 21,317 companies have a symbol in the ticker key, and 153 of the 2,013 companies of the text path. Whether other symbols or price sources for companies that ended are searched is open.
8. **Not known and not found:** the rule that drew the fixed order of the spot checks.

### 8.4 How to repeat the numbers

From this folder, with the Python of the project's environment started as `python -I -B`:

- `check_report_numbers.py --variant "<the variant's folder>"` recomputes the numbers of this report (189 checks, none failed at the last run; 57 of them compare figures printed by 12 dry runs of the helper's program; about one minute); `--plant-error "<name of a check>"` shows that a check can fail (tried with one number and one printed figure: each run ended with exactly that check failed).
- `allocation_and_draw.py --side training --option B` prints the design's tables for one set-up as a dry run. It draws nothing unless it is given both `--seed-text` and `--write-sample` with a path that does not exist.

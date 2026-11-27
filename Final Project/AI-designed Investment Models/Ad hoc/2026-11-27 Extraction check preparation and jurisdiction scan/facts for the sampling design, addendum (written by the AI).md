# Addendum to the facts for the sampling design

Written by the AI (Claude Opus 5.5) on 2026-11-27, after the student asked whether the designer of the strata was told how the order of processing is known, where the method changed between companies processed before and after, the order of processing, and the measures needed to analyse the businesses and the economic data that affect profitability and could help predict prices. Part of this was not in the first fact sheet because the AI found it after the design job started. Sources: the helper agent's timeline `version timeline of the extraction methods (by a helper agent).md` in this folder (its points used here were checked by the AI against the decision record; one of its sentences, row 45, "the same agents asked to write them again", is wrong: entries 316 and 318 and the transcripts say the 8 redo reports were run by new agents), the transcript tables of this folder, and the decision record (DR) entries named.

## A. How the order and the version of each company are known

- **Order of processing, by path** (timeline, section 2): tagged facts are read one company at a time in ascending company number (profit, commitments) or in the row order of the company list (essential items, revenue, physical assets and capital expenditure), each table in one run of its program; the statement files quarter by quarter; the text path in the order of its pick tables (ascending company number) for fetching and for the two program readers; the agent spot checks in the fixed order file, one line after the other (line = index), with a redo of a faulty file before the next line.
- **Order across paths:** a company's items come from tagged facts first, the statement files second, and only for the 2,013 companies in neither from the text of one report (programs first, then an agent for the items the programs left open).
- **How the version of each spot-check answer is known:** the program `agent_launches_from_transcripts.py` lists every agent launch in the session transcripts (time, model, effort passed, prompt text with the company number replaced, the task file the prompt names); each answer file is tied to the last launch for its company before the file's time (`company features.tsv`, columns producing_launch_version, producing_launch_effort, producing_launch_time; all 1,013 tied). `spot-check prompt versions by line.tsv` (written by `prompt_versions_by_line.py`) gives the lines of each prompt version; `prompt templates of agent launches.tsv` gives the prompt texts.

## B. Where the method changed between companies (spot checks; every boundary is a line of the order file)

| Lines | Prompt and files (the AI's comparison of the prompt texts; rules from the DR) | Effort passed |
|---|---|---|
| 1 to 30 | first task file; Read, Grep and Write tools; pilot of 10, then a batch of 20 at once | not given |
| 31 to 50 | the same, plus "exactly 10 tab-separated cells"; a batch of 20 at once | not given |
| 2, 20, 31, 34 (run again by new agents) | second task file; no limit on how much of the report is read | not given |
| 3, 11, 38, 39 (run again by new agents) and 51 to 113 | a whole read is permitted where proportionate to what the programs left open (DR 317) | not given |
| 114 to 170 | item names only from the request's headings | not given |
| 171 to 191 | "9 tabs per line" | not given |
| 192 | "proportionate" means: no thousands more rows of schedules, exhibits or parent-only statements for one item; answer not disclosed or unclear (DR 324) | not given |
| 193 to 238 | an item not found is never left out | not given |
| 239 to 246 | third task file; Read and Write only; the search-hit file in its first writing (without the list of answer lines) as a map; an interim rule for bank revenue (answer unclear, totals in the note) (DR 336) | high |
| 247 to 253 | search hits written again with the exact list of answer lines (DR 342, 343); the student's ruling on bank revenue in force: a missing total revenue of a bank, lender, insurer, fund or trust is a legitimate "not disclosed" (DR 344); lines 1 to 246 were answered before this ruling | high |
| 254 to 874 | the same files; a shorter prompt (line 477 at effort max) | high |
| 875 to 878 | the line number given for N | high |
| 879 to 1,013 | the company number given for N | high |

The run was paused for a review after line 238 (14:31 to 15:04) and stopped once at the usage limit after line 510 (17:27 to 19:42).

## C. Rulings that reach some products and not others

- **Cash from operations** (DR 302, 10:46 on 2026-11-26): where a statement shows a line for continuing operations and a total including discontinued operations, the total. Applied to the independent reader and to the agents' instruction files (so to all spot checks, which began at 13:09) and to the program readers of the run; **not** applied to the tagged-fact tables, the statement-file tables or the pattern reader (`chosen values.tsv`), all made before the ruling (DR 303; timeline, row 39).
- **Bank revenue** (DR 344): see lines 247 on above; a table of the earlier revenue answers to be read as legitimate missing items exists and must be rebuilt before any merge.
- **A dash for the latest period** is written as found 0 with a note (DR 342).
- **Capital expenditure:** the text reads give the sign as printed (negative); tagged values are positive (guide, section 12).
- **Equity:** where a total including non-controlling interests and one for the owners are both printed, the readers take the total including them (the AI's rule for reading, not ruled by the student); **net income:** the part attributable to the owners first (DR 191).

## D. What is known of the accuracy of the program products

- **Program-accepted values of the run** (two readers agree): in the second test on 36 fresh training-side reports the rule accepted 131 items, 1 different from the reference reads; in the third test (the changed reader) 117, 1 different (DR 293, 301). After the third test the reader was changed again for the ruling on cash from operations (DR 303); that version, which made the run's accepted values, was not tested on fresh reports.
- **Pattern reader, second run:** in a keyed sample of 15 companies, 10 of 120 picks were judged wrong: 0 of 77 near a balance sheet that balances, 2 of 10 under the fitting heading, 6 of 20 elsewhere in the report, 2 of 13 share counts (DR 258; timeline, row 30).
- **Tagged profit:** the table of profit per company and fiscal year of the second run is identical byte for byte to the first run's (compared by `cmp` on 2026-11-27); the second run only added the table of profit for other periods (timeline, rows 7 and 8). So the 131,288 values come from one version. Method 1 (net income) gave 117,015 of them.

## E. What the research goal needs, and which products serve it

The goal (W6 notebook, cells 36 to 39): relate share-price changes over one month to five years to measured profitability and to economic indicators of the jurisdictions where a business earns its income; the window is January 2010 to December 2025 (DR 308).

| Needed | Measures (register) | Served by |
|---|---|---|
| Profitability and size of the business | C01 net income; C02 total assets; C03 equity; C04 cash from operations; C07 capital expenditure; C10 shares; built: C13 free cash flow, C14 return on assets, C15 return on equity, C16 equity against assets; banks B01 to B03, insurers I01 | tagged facts (profit values per year; other items as counts only so far); text path: one report per company (C01 to C04, C07, revenue C11, physical assets C12, helpers H01 and H02) |
| Not read from text at all | C05 share pay, C06 buybacks, C08 purchase obligations, C09 lease liabilities | tag counts only (C10 shares: tag counts, and 1,673 cover-page picks of the pattern reader, product pattern_reader, "cover of the report"; not asked of the spot checks) |
| Economy of the jurisdiction | E01 government debt, E02 private debt, E03 to E07 (U.S. income, private GDP, spending, wages; household income outside the U.S.), E08 the link company to country | raw downloads only; by the address country: `economic data on disk by country.tsv` (tier monthly = U.S.; quarterly = BIS credit series; yearly = World Bank; none) |
| Price outcome | P01, P02 (month-end prices) | 7 symbols on disk; a company can get prices only if it has a symbol in `Processed data/Ticker to company key/key.tsv` (column company_number) |

**Use for the goal, per company** (counts printed by `summary_tables.py` and `check_report_numbers.py`): of the 1,013 companies answered by spot checks, 84 have a symbol in the ticker key and 757 filed their last periodic report in 2010 or 2011; of the 2,013 text-path companies, 153 and 1,515. By the economy tier of the address country, the 1,013 answered: monthly 680, quarterly 214, yearly 10, none 1, no country known 108. The columns needed for such a variable per company: `company features.tsv` (country_in_company_list, country_on_cover_page, last_quarter), the economy table above (tier by country), and the ticker key.

## F. What the student asked the design to consider (the AI's reading of the question)

The strata (or the weights, or which units are eligible) should reflect not only the features that change the quality of an extraction (product, version, item, status, form, currency, size, period, country) but also (1) the boundaries in B, where the method changed between companies processed before and after; (2) the order of processing; and (3) whether a value can serve the goal: the measure it feeds, whether the company has a price symbol, and the economy tier of its jurisdiction. Which of these become strata, which become weights or eligibility rules, and which are only reported, is for the design to set out as options with their consequences; the student decides.

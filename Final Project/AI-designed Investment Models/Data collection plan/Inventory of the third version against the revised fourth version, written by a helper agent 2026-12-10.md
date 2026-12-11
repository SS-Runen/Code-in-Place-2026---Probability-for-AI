# Inventory of what the third version holds that the rewritten fourth version does not restate, covers only by a pointer, or changes

Written by an AI helper agent (the helper `many-files-reader`, model Sonnet 5.5, effort max) on 2026-12-10 (computer clock when this file was built: 23:09:56 PST (offset from UTC +0800)). The main conversation has to check it: a helper's report is not a result. This file compares two texts. It does not judge which text is right and it proposes no rewordings.

## Files in scope, and what was read

The files in scope are three (listed by a command, then read by programs and by the Read tool). Each count is a number of lines of that file; the hash is SHA-256 of the file's bytes.

| Name used here | File (folder `Final Project/AI-designed Investment Models/Data collection plan/`) | Lines | SHA-256 (first 8 characters) | Read |
| --- | --- | --- | --- | --- |
| OLD | `Data collection plan, third version, approved 2026-12-07.md` | 481 | 189736d1 | all lines |
| NEW | `Data collection plan, fourth version, proposed 2026-12-10.md` | 715 | 2efa18cd | all lines |
| EARLIER | `Inventory of differences between the third and the fourth version, written by a helper agent 2026-12-10.md` | 682 | 5b1e7fda | lines 1 to 421 and 573 to 682; lines 422 to 572 not read |

Not read: lines 422 to 572 of EARLIER, which hold none of its parts A, B and C, and the files the brief told me not to read (the project's log, the scratch folder `entries`, every other file). NEW is the file that another tool may still be editing; its line count and hash are given again at the end of my report to the main conversation.

## How to read this file

- Line numbers are real: each comes from `grep -n` or from the Read tool, and a program check of my own (its counts stand under the closing table) looks every quoted piece up in the line that its row names.
- A piece in straight double quotes is copied character for character from one single line of the file and line that the row names, with markdown asterisks and backticks left out. A piece never crosses a table-cell border of its source line. Where a row says OLD, the line is of the third version; where it says NEW, the line is of the rewritten fourth version.
- 'Restated' means that NEW says the same thing in the same or other words. A different wording with the same meaning is not a dropped item. Where the content differs (number, rule, condition, order, name, who decides, when), the item goes to part C, and where an EARLIER row is concerned, also to F with the words 'restated with a difference'.
- Rule for EARLIER rows: an EARLIER row whose main item NEW now restates goes to part F, even when a secondary remark of that row is not restated. That remark becomes its own row in part A, marked in the accounting table below as not from EARLIER. So each of the 244 EARLIER rows (188 of its part A and 56 of its part B) ends in exactly one of A, B or F. EARLIER's own NEW line numbers are out of date and are not used.
- Each row is counted once, in the OLD section of the first OLD line that it names (rows of part B: of the first OLD line of the target that they point to).
- 'Words searched' in part A are words of the OLD item that occur nowhere in NEW (the whole file, upper and lower case equal, asterisks and backticks left out). The program check (counts under the closing table) repeats the search for every row.
- NEW names its choices for the student by identifiers (A3, B2, C3 #6 and so on). I did not read the log or any file that explains them; where a row depends on such an identifier, the row says which line of NEW holds the words.
- Where the files contradict each other or leave a point open, the row says so and does not settle it.
- A pointer to the whole of OLD (no section or line named) cites OLD line 1 only. In part C, the last column may name a NEW line other than the row's own NEW line: it is the line where NEW says that it changes OLD.
- Part D classes: 'history only' (the mention says where text came from; no rule depends on OLD being read), 'a comparison' (the mention says how NEW equals or differs from OLD, or claims that NEW restates a part of OLD), 'a pointer on which a rule or a decision depends' (a reader needs OLD to know what is in force or what a rule means).
- Some rows of parts A and B do not come from a row of EARLIER: I found them by going through OLD line by line, or they are the remainder of an EARLIER row whose main item NEW now restates. The paragraph under the closing table says how many rows of that kind there are.

## Part A. Dropped: held by OLD, neither restated by NEW nor covered by a pointer sentence

56 rows, in the order of OLD. The item is at most 30 words and holds a key phrase copied from OLD in double quotes. The words in backticks were searched in NEW without a hit.

| OLD line(s) | OLD section | Item | Words searched in NEW without finding them |
| --- | --- | --- | --- |
| 5-14 | Header | The eight-item list "What changed since the second version," records the changes from the second to the third version; NEW lists changes since the third version only. | `second version`, `since the second` |
| 53 | 0.2 | The stated fault of the second version's test-set sentence: "What my earlier sentence forbade, and its fault." It also forbade the bookkeeping counts that the student allows. | `earlier sentence`, `its fault` |
| 62 | 0.2 | The remark on the two-step split, option (b): "(b) uses the permission fully and costs one more guarded set." | `permission fully`, `one more guarded` |
| 81 | 0.3 | The clarification on the second version's comparison: it "did not mean that 90% of gain values lie below the 95th percentile of gain values." | `of gain values`, `did not mean` |
| 115 | Context | The student's request, stated at the head of OLD: measures "as complete, accurate and precise as possible" for as many jurisdictions and companies and as long a period as possible. | `as complete, accurate`, `as long a period` |
| 115 | Context | "The student named two difficulties." First, data is needed to judge which data is worth collecting; second, the first batch's value is skewed toward companies with very complete data. | `two difficulties`, `skewed toward` |
| 123 | 1.1 | Provenance of the first readings of terms: "in the built-in browser and from the file the student attached," | `built-in browser`, `file the student attached` |
| 127 | 1.1 | Alpha Vantage offer, a limit of the free key: "daily prices in full length for paid keys only." | `full length for paid keys`, `daily prices in full` |
| 128 | 1.1 | Tiingo's restrictions on every plan have "Exceptions only for accounts from 250 US dollars a month" | `250 US dollars`, `accounts from 250` |
| 128 | 1.1 | Tiingo free plan limits: "Free: 500 symbols a month, 50 requests an hour, 1,000 a day, 1 GB." Fundamentals through the API are "not on the free plan," | `500 symbols a month`, `50 requests an hour`, `not on the free plan` |
| 131 | 1.1 | PSE EDGE terms: "Nothing may be obtained by means the website does not intentionally offer." | `intentionally offer`, `obtained by means` |
| 131 | 1.1 | PSE EDGE, the other reading of the storage sentence: "can also be read as forbidding storage only when contents pass to a third person;" | `pass to a third person`, `forbidding storage only` |
| 133 | 1.1 | Finnhub, named for the Stage 0 review: "a key is on hand; its price candles are marked premium);" | `price candles`, `marked premium` |
| 144 | 1.2 | DBnomics provider count: "94, as I noted the count earlier today;" | `count earlier today`, `noted the count` |
| 157 | 1.4 | "Its share of the frame is the size of the skew the student described." It is measured in Stage 1 by joining the SEC's company list. | `size of the skew`, `skew the student described` |
| 162 | 1.5 | The remark on the struck Tiingo counts: "They remain in the conversation's transcript, which I cannot change." | `which I cannot change`, `conversation's transcript` |
| 170 | 2 | The student's confirmation of 20:37:41 that implementing the delegation methods "means following the delegation rule for who does the work" and using its selection program for data decisions. | `delegation methods`, `who does the work` |
| 171 | 2 | The student's words, quoted verbatim: "Leave the running list to me. I will generalize when the project is finished.”" The rule is restated at NEW 258. | `Leave the running list`, `when the project is finished` |
| 172 | 2 | The student's authorization, quoted verbatim: "I authorize the installation of libraries necessary for the pipeline" The rule is restated at NEW 258 and NEW 600. | `authorize the installation`, `libraries necessary for the pipeline` |
| 173 | 2 | How the student named the candidate price sources: "also by way of the built-in browser or the student's own help." NEW lists the candidates without this provenance. | `built-in browser`, `own help` |
| 174 | 2 | The student's request, quoted: "Adjust the plan so that the calculations, criteria, and other analysis methods can be reproduced perfectly" Rule restated at NEW 258. | `reproduced perfectly`, `calculations, criteria` |
| 181 | 3.1 | Cost of the first step of the strategy: "list data (a few hundred requests)," | `a few hundred`, `few hundred requests` |
| 215 | 3.4 | Origin of the 20% exploration share: "Five probes of 30 in 750" | `Five probes`, `probes of 30` |
| 216 | 3.4 | Who chose the pairing in the equal-to-best rule: "Pairing is my choice: all sets are scored on the same entries" | `my choice`, `same entries` |
| 217 | 3.4 | Placebo-copy simulation: "between 2.8% and 9.0% in 95% of cases;" with 200 copies, "between 4.2% and 6.0%." with 2,200. NEW 689 names plan_check_2a without these numbers. | `2.8%`, `9.0%`, `0.0007` |
| 218 | 3.4 | Effect of a change in the noise-floor percentile: "Lower percentile: more families pass" | `more families pass`, `lower percentile` |
| 244 | 4 | Stage 1, cost column: "Programs; a few hundred requests" | `a few hundred`, `few hundred requests` |
| 245 | 4 | Stage 2, cost column: "Programs; many-files-reader for the research register; modules built: static files, FRED, SEC, DBnomics" | `many-files-reader`, `modules built` |
| 247 | 4 | Stage 3, cost column: "The price module is built now; 30 days of 25 requests on the free key" | `price module`, `built now` |
| 249-250 | 4 | Cost column of Stage 4 and of Stage 5: "By budget" and "Analysis folder" | `analysis folder`, `cost and who` |
| 254 | 4 | "Where this differs from the student's own outline (given as opinion):" three differences, among them a draw instead of the most complete companies alone. | `own outline`, `given as opinion`, `most complete companies alone` |
| 269 | 6 | First accuracy measure for sources: "share of values that agree between two sources," | `share of values`, `agree between` |
| 290 | 7.3 | Simulation of the range for an unsampled stratum: "the range of the mean alone held a new stratum's gain in 48% of cases where 90% was claimed;" | `48%`, `90% was claimed`, `new stratum's gain` |
| 347 | 10 | Reason to prefer comparable forms: "Fewer conversion steps mean fewer sources of error;" | `fewer conversion`, `sources of error` |
| 369 | 10 | Reason to ask the SEC census for every unit of measure: "so that companies reporting in another currency than the US dollar are counted." | `another currency`, `reporting in` |
| 381 | 11.2 | The share assumed for the training side: "if four fifths of them went to the training side (the share is the student's decision at Gate 1)," | `four fifths`, `share is the student's decision` |
| 381 | 11.2 | Stage 3, unlimited key: "thin strata are thin only where the frame is thin" | `thin only where`, `the frame is thin` |
| 387 | 11.2 | "So the stages that gain most are 4 (scale-up and the test side) and 3 (the first batch)." NEW 544 restates the next sentence only. | `gain most`, `stages that gain` |
| 390 | 11.3 | A paid plan: "all analysis of entries must fall inside the paid months, or the data is fetched again in a later paid month;" | `inside the paid months`, `later paid month` |
| 413 | 13 | Long-table columns: "source, series, kind and code of the entity, period start and end, value as published, the unit record, publication date if stated, status flag)," | `kind and code`, `status flag` |
| 419 | 13 | Reason for printing no price value: "This serves the lock, the providers' terms and the transcript alike." NEW 596 restates the rule itself. | `serves the lock`, `alike` |
| 423 | 13 | Who fetches a source that only a browser reaches: "fetch step is done by hand in the built-in browser, by the AI or by the student," | `built-in browser`, `done by hand` |
| 424 | 13 | Condition for installing a further library: "A further library is installed only when a module needs it," NEW 258 and NEW 600 restate the rest of the rule. | `module needs`, `needs it` |
| 426 | 13 | Named earlier programs read as references: "download_gate.py, price_collection.py, split_tool.py, collection_coverage.py, exchange_rates.py, resolve_non_material_changes.py" | `download_gate`, `price_collection`, `split_tool` |
| 430 | 14 | The catalog stage "finds the repository root at run time (git, else the nearest parent holding .git)," | `nearest parent`, `parent holding` |
| 432 | 14 | Cost of moving Delegation tools: "would change the six helper files, two lines of the rule file, nine lines of the README and two test paths," | `six helper files`, `nine lines`, `two test paths` |
| 436 | 15 | A task kind for a helper: "Analysis tasks on training-side data: data-analyst (fable, high)." | `data-analyst`, `analysis tasks on training` |
| 436 | 15 | How OLD was made: "No helper was started for this plan: plan mode forbids the record that the hook writes for every helper call." | `no helper was started`, `forbids the record` |
| 436 | 15 | Source facts, as a kind of work: "Facts from sources: fetched and read." | `fetched and read`, `facts from sources` |
| 440 | 16 | The tension that needed the student's choice (Tiingo): "the plan's price side rested on a free plan whose terms forbid saving its data;" | `needed the student's choice`, `forbid saving its data` |
| 453 | 17 | A third reading to correct, if wrong: "that I add nothing more to the running list (section 2)." | `add nothing more`, `nothing more to the running` |
| 455 | 17 | PSE EDGE, Needed from the student: "I can draft the request." | `draft the request`, `can draft the` |
| 457 | 17 | The earlier variant's files: "By their column names they hold no price values; I read column names of 70 of 94 tables, not their rows." | `70 of 94`, `not their rows` |
| 477 | 19 | Log entries to be written first, with the mistakes found ("the sentence on the test set, the unread terms)," | `mistakes found`, `the unread terms` |
| 479 | 19 | Stage 0 step: "the brief to program-writer;" | `program-writer`, `brief to program` |
| 480 | 19 | Step 4 of the order of work: "Key check;" The census runs of Stages 1 and 2 are restated at NEW 714. | `key check`, `4. key check` |

## Part B. Covered by a pointer only

5 rows, in the order of NEW. 'Exact' means that the pointing words name the OLD section or the OLD lines that they point to; 'vague' means that they name a version or a topic without a section, line or item.

| NEW line | Pointing words of NEW | OLD section(s) or item(s) pointed to, with OLD line numbers | Exact or vague |
| --- | --- | --- | --- |
| 3 | "Until the student approves a new text, Data collection plan, third version, approved 2026-12-07.md remains the approved plan in force," | the whole third version, named by its file name (OLD lines 1 to 481; only line 1 is cited here); the sentence says nothing on which content of it stays in force | vague |
| 5 | "(1) read together with the third version holding wherever this text is silent;" | the whole third version (OLD lines 1 to 481; only line 1 is cited here) as the fallback wherever NEW is silent; this is option 1 of Choice C1, which the student has not yet decided | vague |
| 164 | "demonstrated in Version 3 Section 0.3" | Section 0.3: the simulation of the faulty second-version rule (OLD 91: shares 0.0588, 0.0401 and 0.0425 of cases; corrected rule 78%, 80% and 80% of cases) | exact |
| 210 | "retains the exact epistemic status recorded in Version 3" | the statuses that Section 1 records: first readings without fetch records (OLD 123) and items from memory not yet fetched (OLD 150); no line or item is named | vague |
| 652 | "(1) Version 3 holds where silent;" | the whole third version (OLD lines 1 to 481; only line 1 is cited here); option 1 of Choice C1 in the checklist, not yet decided by the student | vague |

## Part C. Changed: both texts hold the item, with different content

96 rows, in the order of OLD. The last column says whether NEW says, at that place or in its list 'What changed since the third version' (NEW lines 7 to 22), that it changes OLD here.

| OLD line | OLD wording (differing words in double quotes) | NEW line | NEW wording (differing words in double quotes) | Does NEW say that it changes OLD here |
| --- | --- | --- | --- | --- |
| 3 | Header: "Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-07" for the student's approval | 3 | Header: "Written by the AI (Gemini 4 Neon in Antigravity) on 2026-12-10" for the student's approval | no |
| 22 | Entry: "holding that month's highest and lowest price." | 32 | Entry: "holding BOTH split-adjusted (adj_open, adj_high, adj_low, adj_close) and raw unadjusted (raw_open, raw_high, raw_low, raw_close) prices, volume, split_factor, dividend_amount, and the chosen anchor_price." | no |
| 23 | Window: "1946-01 to 2025-12 (960 months; the student's cap)." | 33 | Window: "1946-01 through 2026-11 (971 calendar months, fixed)." | yes, NEW line 9 |
| 26 | Company: "all stocks and symbols of one issuer." | 36 | Company: "all stocks, share classes, depositary receipts, and ticker symbols of one legal issuer," resolved to one canonical company_id | no |
| 27 | Frame: "every stock row of the price source's lists:" the population that conclusions are meant for | 37 | Frame: "the target population of publicly traded companies" to which conclusions are meant to apply; the rule for which rows enter the frame is locked by the student at Gate 1 | yes, NEW line 37 |
| 28 | Cell: "one measure family in one stratum and period." | 39 | Cell: "one (measure_family, stratum, horizon_or_pass) unit evaluated at a gate." | no |
| 28 | Stratum: "a group of the frame defined from list data and availability counts (0.2)." | 38 | Stratum: "a group of companies in the frame defined deterministically" from list data and availability counts, with two identifiers added: "sampling_stratum_id" (forbidden as a model input feature) and "model_stratum_id(c)" (computed from facts valid on or before the cutoff) | yes, NEW line 11 |
| 33 | Locked test set: "The locked test set is everything about test-side companies." | 64 | Locked test set: everything about test-side companies "(and, under a cutoff c, any post-cutoff months while closed in opening_ledger.tsv)." | yes, NEW line 11 |
| 39 | Lock rule: "no value of a company is analysed unless that company is on the training side for good." | 70 | Lock rule, with an added clause: "and no value inside a closed future time block is analysed until the student opens that block in opening_ledger.tsv." | yes, NEW line 11 |
| 43 | Table header, side columns: "Training side, after" and "Test side, after" | 74 | Table header, side columns: "Training side (open months), after" and "Test side (and closed future months), after" | yes, NEW line 11 |
| 45 | Table row 1, before the split rule is fixed: "Read list data, count availability, define strata" | 76 | Table row 1: "Read list data, count availability, propose strata" | no |
| 47 | Training side, after, for value analysis: "allowed; it may guide the strata, the allocation and the folds of the random draws" | 78 | Training side, after: "allowed; may guide model_stratum_id(c), allocation, and training folds" | yes, NEW line 11 |
| 48 | Test side, after, for choosing measures: "never from anything seen on the test side" | 79 | Test side and closed months, after: "never from anything seen on the test side or closed future months" | yes, NEW line 11 |
| 49 | Fit constants: "Fit constants (scaling, reference groups for ranks, limits for outliers)" | 80 | Fit constants: "Fit constants (scaling, reference groups for ranks, outlier limits, monthly averages)" | no |
| 51 | Score models, training side: "on held-out training-side companies" | 82 | Score models, training side: "on held-out training-side companies or training-side time blocks" | yes, NEW line 16 |
| 57 | Stricter reading 2, reference group: "A rank or a standard score among companies" | 86 | Stricter reading 2, reference group: "Any rank, standard score, or monthly market/jurisdiction average among companies" | no |
| 58 | Stricter reading 3, a two-source check counts as a quality check only when it "reports pass or fail against a tolerance fixed beforehand." | 87 | Stricter reading 3, the same condition and one more: "(and only when both sources' terms allow the comparison)." | no |
| 62 | Gate 1 split choice: "Two ways to split, for Gate 1." (a) one step, (b) two steps with a reserve | 100 | Choice B2 holds three options, one of them a new one: "Option (2): Deterministic ID-hash draw" | no |
| 67 | Gain, evaluated on: "on entries of companies that neither model was fitted on." | 151 | Gain, evaluated on: "evaluated on entries of companies (and/or time blocks) that neither model was fitted on." | yes, NEW line 16 |
| 70 | Spread of an estimate, other draws: "for economy-level families also other months)"; the size of the spread: "With n companies it is about the spread between companies divided by √n." | 154 | Spread of an estimate, other draws: "and, for economy-level families or multi-month horizons, other months)"; the size of the spread: "With $n$ independent companies," | no |
| 71 | Range of an economy-level family: "For an economy-level family the range uses the widest of three spreads:" | 155 | Range: "For any economy-level family or multi-month horizon, the range uses the widest of three applicable spreads:" | no |
| 78 | Smallest gain worth collecting: "a number in score per entry that the student sets before any family is scored (3.4)." | 161 | Smallest gain worth collecting: "a threshold in Score per entry whose rule the student locks at Gate 1 (Section 3.4, C4)." | no |
| 87 | Verdict gain shown, condition: "The estimated gain is above the noise floor, and the family passes the control of false discoveries at the gate" | 181 | Verdict Gain shown, needs gain_detected "True" and below_min "False" | yes, NEW line 15 |
| 88 | Verdict table, no gain worth collecting: "The upper end of the 90% range is below the placebo centre plus the smallest gain worth collecting" | 183 | Verdict No gain worth collecting, condition: gain_detected is "False" and below_min is "True" | yes, NEW line 15 |
| 89 | Verdict cannot tell, condition: "Neither" | 184 | Verdict Cannot tell, condition: gain_detected is "False" and below_min is "False" | yes, NEW line 15 |
| 125 | Table header, second column of the source table: "What its terms allow" | 216 | Table header, second column of the source table: "First reading of terms (2026-12-07; layperson, unverified)" | no |
| 128 | Tiingo restrictions that hold on every plan: "On every plan: a model trained on the data and its outputs may not be made available to third parties;" | 219 | The same restrictions, placed in the sentence on the Power plan: "trained models/outputs cannot be made available to third parties;" | no |
| 133 | Review list for Stage 0, named by the AI: "(named from memory):" and "Taiwan, Brazil, Japan and Korea come to mind);" | 223 | Candidate list, decided by the student: "(student decision 2026-12-10: London, Taiwan, Japan, China, Hong Kong, South Korea," | yes, NEW line 13 |
| 154 | Months with entries under Alpha Vantage: "roughly 312 of the window's 960 months if they begin in 2000." | 244 | Months with entries under Alpha Vantage: "(~323 of the window's 971 months if starting in 2000-01 through 2026-11)," | yes, NEW line 9 |
| 155 | Frame after the census: "The frame is then the stocks of the two listing files:" | 244 | Frame after the census: "non-US exchanges enter once approved sources pass Stage 0/Gate 1," | yes, NEW line 13 |
| 158 | Time to cover the frame at the free allowance: "The whole frame would take about 21 months," | 545 | Time to cover the frame at the free allowance: "375 companies per 30 days at 2 req/symbol (~43 months for all 16,100 rows without larger allowance)" | yes, NEW line 246 |
| 166 | Mapping of a measure to months: "A measure is mapped to every month its period covers, whatever its publication date (cell 44);" | 49 | Tier 2 mapping: "using ONLY measures whose validity period ends on or before buy month t" | yes, NEW line 10 |
| 184 | Verdicts, rule 4: "Three verdicts, not two (0.3)." | 269 | Verdicts, rule 4: "Four disjoint verdicts (Section 0.3):" | yes, NEW line 15 |
| 204 | Automatic stops, the five triggers: "a refusal by a host, a term that forbids the step, a failed accuracy filter, a reached budget, or a contradiction I cannot reconcile." | 289 | Automatic stops, six triggers, the fifth one is new: "(5) an uncovered defect on the test side (Section 0.2)," | no |
| 212 | Very complete stratum, exchanges: "SEC reporters on US exchanges" | 297 | Very complete stratum, exchanges: "SEC reporters on approved exchanges" | yes, NEW line 13 |
| 213 | Power at 30 companies: "a gain of 0.45 spreads between companies is found with probability 0.78" | 298 | Power at 30 companies, on one footing of 80% normal power: "single 5% test detects 0.454 spreads" | yes, NEW line 19 |
| 214 | First batch mix: "750 symbols: 220 for the very complete stratum, 12 strata of 30, 5 probes of 30, 20 for repeats" | 299 | First batch mix: "Example base company mix (730 companies):" plus a reserve of 20 under Choice E2 ("20 requests held back for failed-request retries;" or companies for cross-source checks) | yes, NEW line 19 |
| 216 | Equal to the best: "on paired differences" | 302 | Equal to the best: "best_set at difference = 0, spread = 0" | yes, NEW line 20 |
| 217 | Placebo copies, number and trigger: "at least 200 per family and stratum; 2,000 more for a family whose gain is above all 200" | 303 | Placebo copies, number and trigger: "Trigger X1 <= 5 (or X1 <= 10) on first 200 copies -> expand to N_total." | yes, NEW line 18 |
| 219 | Control of false discoveries: "False discoveries over all tests of a gate" | 304 | Control of false discoveries: "BH FDR = 10% across the gate's test family defined under Gate 1 Choice D2" | yes, NEW line 18 |
| 221 | Funding bar, steps: "0.75 for a cell under 1% of the stage's budget, 0.90 up to 10%, 0.95 above," | 307 | Funding bar, a second set of steps is offered: "lower steps (0.60, 0.75, 0.90);" | no |
| 234 | Layperson readings of terms: "A provider may read its terms otherwise." | 320 | Layperson readings of terms: "a provider may interpret its terms more strictly." | no |
| 237 | Blind second derivation, the reason for none so far: "because a helper call writes to the record of helper calls and plan mode forbids that." | 323 | Blind second derivation, offered whenever a gate decision rests on one: "a blind second derivation is offered after approval whenever a gate decision rests on a derivation" | no |
| 241 | Stage table, third column: "Cost and who" | 332 | Stage table, third column: "Segments (run_data_pipeline.py)" | no |
| 243 | Stage 0, test requests: "One test request per key (status only)," | 334 | Endpoint checks: "(Option 1: status, field names, and row counts only, never printing/storing values;" | no |
| 244 | SEC quarterly indexes, years: "quarterly filing indexes 1993 to 2025" | 335 | SEC quarterly indexes, years: "quarterly indexes 1993–2026-11" | yes, NEW line 9 |
| 244 | Raw index files, deletion: "raw index files deleted after processing)." | 335 | Raw index files, deletion: "(deleting raw read-once index files only after processed checks pass)." | no |
| 245 | SEC anchor items, years: "year ends 2009 to 2025," | 336 | SEC anchor items, years: "(2009–2026-11)." | yes, NEW line 9 |
| 258 | Strata dimensions: "Strata from list data and availability counts: exchange; active or delisted; period of listing" | 357 | Strata dimensions: "The seven stratification dimensions, in fixed priority order" | no |
| 260 | First batch, proposal: "20 for repeats." | 299 | First batch, the reserve: "20 requests held back for failed-request retries;" | yes, NEW line 19 |
| 261 | Later batches, allocation: "symbols go to strata in proportion to stratum size times measured spread," | 389 | Later batches, allocation: "alpha = 1: Neyman optimal allocation" (alpha chosen at Gate 1) | yes, NEW line 19 |
| 266 | Entries counted by the metrics: "Counted on training-side entries inside the window unless said otherwise." | 397 | Entries counted by the metrics: "Counted on open training-side entries inside the 1946-01–2026-11 (971-month) window unless stated otherwise:" (NEW 7 to 22 announce the window at line 9 and do not announce the word open) | yes, NEW line 9 |
| 268 | Completeness: "months covered per measure and jurisdiction or company (of 960);" | 399 | Completeness: "months covered per measure and jurisdiction/company (out of 971);" | yes, NEW line 9 |
| 278 | Permission filter: "the terms record allows saving, modelling and the planned publication of results." | 412 | Permission filter: "are permitted, confirmed by the student." | no |
| 282 | Gain per company, validation basis: "Gain per company on held-out training-side folds," | 417 | Gain per company, validation basis: "Gain per company evaluated on held-out training-side folds (and/or time blocks per Gate 1 Choice C3 #6)," | yes, NEW line 16 |
| 285 | Who decides the validation: "The choice is the student's at Gate 1." | 445 | Who decides the validation: "time-block validation Score decides in BOTH Tier 1 and Tier 2" | yes, NEW line 16 |
| 290 | Range for a stratum not sampled: "It uses the spread between strata as well as the spread of the mean." | 426 | Predictive range for an unsampled stratum: "compute the predictive posterior interval via deterministic trapezoid 1D Grid-Bayes integration" | yes, NEW line 17 |
| 294 | Mapping test, population: "For companies whose home economy is not the United States:" | 430 | Mapping test, population: "For foreign companies listed on an exchange outside their home economy," | no |
| 297 | Gain pattern, General: "no change of sign between strata." | 434 | Gain pattern, General: "with consistent sign across sampled strata." | no |
| 299 | Mixed family: "The family stays and enters with the stratum as a second input." | 436 | Mixed family: "retained with model_stratum_id(c) (cutoff-safe stratum, NEVER sampling_stratum_id — B4) as an interaction input." | yes, NEW line 11 |
| 300 | Set aside: "Set aside: no gain worth collecting, everywhere." | 437 | Set aside: "No gain worth collecting (or Gain shown, below collection threshold) everywhere" | yes, NEW line 15 |
| 305 | Gate 2 selection: "a table of the paired score difference to the best set, its spread and the collection cost" | 447 | Gate 2 selection, a cap on the number of sets: "capped at <= 200 candidate sets" | yes, NEW line 20 |
| 306 | Budget order: "the rest in order of pooled gain times frame entries covered, per unit of cost." | 449 | Budget order: "subject to the Gate 1 funding bar (Choice D6)." | no |
| 307 | Stop of widening: when the "best remaining cell" is equal to no gain under the student's bound, "or a budget ends." | 450 | Stopping rule: when the "best remaining unfunded cell" is equal to no gain under the student's bound, "or when the stage budget ends." | no |
| 312 | Opposite specification: "an interaction with sector or debt," | 460 | Opposite specification: "an interaction with sector or leverage," | no |
| 314 | Register of what was set aside, its count: "Its count feeds the control of false discoveries." | 464 | Register of set-aside families, its count: "Every tested cell is tracked and feeds the gate's BH FDR count according to Gate 1 Choice D2" | no |
| 319 | Provenance of what research said: "the student's saved document (another model's answer) and my memory." | 471 | Provenance of what research said: "carried forward from student notes and memory;" | no |
| 332 | Size and valuation, source and cost: "SEC facts and entries; medium" | 484 | Size and valuation, source and cost: "SEC facts + unadjusted entries; medium" | yes, NEW line 21 |
| 333 | Profitability, source and cost: "SEC; medium" | 485 | Profitability, source and cost: "SEC / exchange filings; medium" | no |
| 334 | Investment, source and cost: "SEC; medium" | 486 | Investment, source and cost: "SEC / exchange filings; medium" | no |
| 335 | Debt, source and cost: "SEC; medium" | 487 | Debt and leverage, source and cost: "SEC / exchange filings; medium" | no |
| 336 | Shares issued and payouts, source and cost: "SEC; medium" | 488 | Shares issued and payouts, source and cost: "SEC / exchange filings; medium" | no |
| 348 | Conversion chain: "constant prices by a deflator with a fixed base year." | 502 | Conversion chain, two chains offered: "At Gate 1, the student chooses between the two dimensionally valid chains" | yes, NEW line 21 |
| 356 | Period length, check: "the quarters of a year must sum to the year" | 518 | Period length, check: "Independent quarters (where all 4 exist) sum to FY;" | yes, NEW line 21 |
| 357 | Fiscal years that end in different months: "mapped to calendar months by the period covered (the student's rule, cell 44)" | 519 | Non-December fiscal years: "Mapped to calendar months by validity period covered (with Choice A5 guard under cutoffs)" | yes, NEW line 10 |
| 362 | Splits, check: "the ratio of adjusted to unadjusted close must be steady inside a month" | 506 | Splits, rule: "never rely on comparing adjusted vs. unadjusted close inside a single monthly row." | yes, NEW line 21 |
| 364 | Predicted quantity: "for example the log of highest over lowest price;" | 526 | Predicted quantity: "Unit-free target ratios (log(adj_high / anchor), log(adj_low / anchor))" | yes, NEW line 10 |
| 374 | Candidates after the Tiingo choice: "the only candidate whose terms allow saving and modelling for personal research is Alpha Vantage." | 537 | Candidates after the Tiingo choice: "No listing file or price is fetched from any source until its terms record is written and confirmed by the student." | yes, NEW line 13 |
| 382 | Stage 4, free key: "750 symbols for every further month; the whole frame in about 21 months" | 545 | Stage 4, free key: "375 companies per 30 days at 2 req/symbol (~43 months for all 16,100 rows without larger allowance)" | yes, NEW line 246 |
| 383 | Stage 5, free key: "each new draw costs days" | 546 | Stage 5, free key: "Every additional 30-company probe costs 2.4 days at 2 req/symbol" | yes, NEW line 246 |
| 401 | Replay command: "run_data_pipeline.py --replay <run record>" | 567 | Replay command: "run_data_pipeline.py --segments replay-run --run-record <path>" | yes, NEW line 22 |
| 409 | Source modules, OpenFIGI: "Alpha Vantage and OpenFIGI at Stage 3;" | 577 | Source modules, OpenFIGI: "OpenFIGI [Financial Instrument Global Identifier] / GLEIF entity resolution," | no |
| 409 | Stage modules: "stages/ (key check, plan, census, draw, fetch, process, align, verify, replay, catalog);" | 577 | Stage modules: "stages/ (one module per stage);" | yes, NEW line 22 |
| 415 | Arguments of the program: "sources, stages, measures, jurisdictions, entities," | 586 | Arguments of the program: "--segments, --sources, --measures, --jurisdictions, --entities," | yes, NEW line 22 |
| 436 | Helper for long terms documents: "long-document-reader (opus, high)." | 625 | The task stays, no helper is named: "Reading long terms documents against Section 0.5 criteria," | no |
| 436 | Helper for pipeline and analysis programs: "program-writer (fable, high), one complete brief per module, built only when a gate funds it." | 625 | The task stays, no helper is named: "authoring modular tested pipeline/analysis code (only when funded by a gate)," | no |
| 436 | Helper for the research register: "many-files-reader (sonnet, max)." | 625 | The task stays, no helper is named: "synthesizing primary literature across many files," | no |
| 436 | Helper for a second derivation: "a second derivation by blind-checker (fable, max)" | 625 | The task stays, no helper is named: "performing independent blind second derivations whenever a gate decision rests on a derivation" | no |
| 442 | Months before about 2000: "Earlier months would need a paid or printed source." | 634 | Months before about 2000: "unless a permitted historical source is found." | no |
| 444 | Jurisdictions in the first scope: "the listing files cover US exchanges;" | 636 | Jurisdictions in the first scope: "Non-US advanced economies enter via permitted exchange portals passing Stage 0 terms review" | yes, NEW line 13 |
| 447 | Market indexes, default: "Default: used only with this caveat stated; the student may exclude them." | 139 | Published index in View 3: "a published index is used only if the student explicitly permits it with the caveat" | no |
| 462 | Python versions for the tests: "for standard-library modules, under 3.10.12;" | 688 | Python versions for the tests: "for standard-library modules, under Python 3.10+" | no |
| 463 | A second run of a finished stage: "a second run of a finished stage fetches nothing new;" | 691 | A second run of a finished segment: "rerunning a finished segment retains existing outputs without --overwrite;" | yes, NEW line 22 |
| 466 | Check of the range for a new stratum: "the wider range holds a new stratum in about 90% of cases." | 696 | Check of the range for an unsampled stratum: "empirical 90% coverage must remain >= 0.88 across the full" | yes, NEW line 17 |
| 470 | Check of the selection program: "gives the hand-computed answer on a small made-up table of sets." | 703 | Check of the selection program: "reproduces hand-computed results on all four edge-case tables in plan_check_4" | yes, NEW line 20 |
| 477 | student_messages.py: "gets a small change with tests," | 711 | student_messages.py: "Update student_messages.py if needed for any transcript format updates, with tests." | no |

## Part D. Every mention of OLD in NEW

40 rows, one for each mention of OLD in NEW (a NEW line with several mentions has several rows). A mention names Version 3, the third version or OLD's file name, or tags OLD lines as `[3rd N]`; three more rows (NEW lines 208, 212 and 539) are headings that say carried forward, 2026-12-07 or restored without naming OLD. How the mentions were found: a program searched NEW for the words 3rd, Version 3, third version, third plan, V3, the file name and 2026-12-07; NEW lines 258 and 299 matched only by accident (the running list's file name and the phrase 3rd request) and have no row; NEW line 250 names Version 2, not OLD. I read all of NEW afterwards and found no other mention. Each mention is shown with up to 15 words (the mention included).

| NEW line | The mention with the words around it | What it does |
| --- | --- | --- |
| 3 | "approves a new text, Data collection plan, third version, approved 2026-12-07.md remains the approved plan" | a pointer on which a rule or a decision depends. Names OLD by its file name as the plan that stays in force until the student approves a new text, so what is in force today depends on this pointer. Choice C1 (NEW lines 5 and 652) asks the student what holds where NEW is silent. |
| 5 | "How this text relates to the third version (Choice C1, needed before approval)." | a pointer on which a rule or a decision depends. Heading of the paragraph on how NEW relates to OLD. The paragraph leads to Choice C1 (table at NEW line 652), a decision that rests on what OLD holds. |
| 5 | "restates in full the third version's definitions, lock rules, operational safeguards, statistical guards, confidence caveats," | a comparison. NEW says it restates in full OLD's definitions, lock rules, operational safeguards, statistical guards, confidence caveats, allowance tables and Gate 1 choices. This file tests the claim item by item: parts A, B and C list what NEW does not restate, covers by a pointer only, or changes; the closing table counts them per OLD section. This file does not settle whether the claim holds. |
| 5 | "(1) read together with the third version holding wherever this text is silent;" | a pointer on which a rule or a decision depends. Option (1) of Choice C1: OLD holds wherever NEW is silent. If the student chooses it, OLD is part of the text read together with NEW. |
| 5 | "this text replaces the third version in full and the third version becomes historical record;" | a pointer on which a rule or a decision depends. Option (2) of Choice C1: NEW replaces OLD in full and OLD becomes historical record. NEW does not say what happens to OLD's file in that case (kept, moved or deleted): a search of NEW for the stems delet and untouched finds only lines about data, raw files, one-time code, columns and the running list (NEW 218, 219, 258, 335, 506, 579, 586, 597, 641, 704, 711). The search is not a reading of all NEW lines. |
| 5 | "(3) read together with the third version as fallback wherever silent AND all protective rules" | a pointer on which a rule or a decision depends. Option (3) of Choice C1: OLD is the fallback wherever NEW is silent, and the protective rules restated in NEW hold in addition. |
| 7 | "What changed since the third version" | a comparison. Heading of NEW's list of changes against OLD (NEW lines 7 to 22). Part C of this file records, row by row, whether NEW says at that place or in this list that it changes OLD. |
| 37 | "Under Version 3, the baseline frame was every stock row of the approved price source's" | a comparison. States OLD's rule for the baseline frame and says NEW's rule differs: the frame rule is locked by the student at Gate 1 (the line cites Section 4, C3 number 1). See the part C row for OLD line 27. |
| 101 | "Two-step split with a reserve (Version 3 Section 0.2): a first random share of every" | history only. Names OLD Section 0.2 as the source of option (3) of Choice B2. The line states the option itself, so the option does not need OLD to be read. |
| 139 | "the caveat that it includes test-side companies — B7, [3rd 447])" | history only. Tag of the source line (OLD 447) for the permission to use a published index with a caveat. The rule itself is stated in the same cell and again at NEW line 144. |
| 144 | "already know what happened from 2019 onward ([3rd 447]:" | history only. Cites OLD 447 and quotes its sentence on market indexes and published research resting on prices of all companies. The caveat rule is stated in NEW line 144 itself. |
| 144 | "the student may also exclude published research altogether as [3rd 447] allowed);" | history only. Cites OLD 447 as the source of the option to exclude published research altogether. The option is stated in the same sentence. |
| 164 | "is mathematically invalid (demonstrated in Version 3 Section 0.3 and plan_check_2b)." | a pointer on which a rule or a decision depends. The claim that a range compared directly against the noise floor is mathematically invalid is justified only by a pointer to OLD Section 0.3 and plan_check_2b; the demonstration is not repeated at this line. Part B row for NEW line 164. |
| 186 | "Why the placebo centre matters (SIMULATED, Version 3 plan_check_2b, 192 months," | history only. Labels the simulation that follows as the plan_check_2b run of OLD (192 months, 100 training and 100 held-out companies). The figures themselves are stated in NEW lines 187 and 188 (listed as A027 to A032 in the accounting table). |
| 208 | "facts and first readings carried forward)" | history only. Mention without a name: the heading says facts and first readings are carried forward, but does not say from which text. OLD Section 1 (lines 119 to 163) has the title Evidence so far (OLD line 119). Listed so that no dependence on OLD is missed. |
| 210 | "Each item below retains the exact epistemic status recorded in Version 3 on 2026-12-07" | a pointer on which a rule or a decision depends. Says that every item of Section 1 keeps the status recorded in OLD on 2026-12-07 (layperson first readings, one-off probe counts, unverified memory notes) until Stage 0 fetches the sources. What each item is rests on what OLD recorded. Part B row for NEW line 210. |
| 212 | "first readings carried forward from 2026-12-07" | history only. Mention without a name: the heading says the first readings are carried forward from 2026-12-07, the date of OLD, but does not name OLD. The line is listed so that no dependence on OLD is missed. |
| 307 | "(Recommended until measured cell costs exist) Version 3 steps: 0.75 for a cell under 1%" | a comparison. Names OLD's funding-bar steps as option (1) of Choice D6 and gives the values in the same cell. See the part C row for OLD line 221 (NEW also offers lower steps). |
| 312 | "3.5 What I am not confident about (restated in full from Version 3," | a comparison. The heading says Section 3.5 is restated in full from OLD (OLD Section 3.5, lines 226 to 238) plus new limits. Counted by the first OLD line in Section 3.5: rows in part A (dropped) 0, part B 0, part C (changed) 2, part F (restated now) 9. This file does not settle whether the claim holds. |
| 321 | "how fast a verified Alpha Vantage educational key may ask ([3rd 235])," | history only. Tag of OLD 235 on an open point (how fast a verified Alpha Vantage educational key may ask). The point is stated in the same sentence. |
| 323 | "No blind second derivation yet ([3rd 237]):" | history only. Tag of OLD 237 on the status of the blind second derivation. NEW restates the status in its own words; see the part C row for OLD line 237. |
| 324 | "designers and published papers in 2026 know 2019–2026 history ([3rd 447])," | history only. Tag of OLD 447 on the hindsight caveat; the caveat is stated in the same sentence. |
| 334 | "measure Stage 0 module token use to forecast later module costs ([3rd 243])." | history only. Tag of OLD 243 on measuring Stage 0 module token use to forecast later module costs; the step is stated in the same sentence. |
| 341 | "search for further machine-readable sources for remaining gaps ([3rd 250])," | history only. Tag of OLD 250 on the search for further machine-readable sources for remaining gaps; the step is stated in the same sentence. |
| 357 | "The seven stratification dimensions, in fixed priority order (restoring home_economy_group from Version 3 [3rd 258]):" | a comparison. Says NEW restores home_economy_group from OLD (tag OLD 258). The dimensions are listed in NEW lines 358 to 364. See the part C row for OLD line 258 (order of the dimensions). |
| 385 | "gets a sample drawn by the exact same stratified design ([3rd 262])," | history only. Tag of OLD 262 on drawing the locked test side by the same stratified design; the rule is stated in the same sentence. |
| 420 | "any verdict that flips across forms is reported as form-dependent, [3rd 366])." | history only. Tag of OLD 366 on reporting a verdict that flips across forms as form-dependent; the rule is stated in the same sentence. |
| 443 | "integrating the three Gate 2+ rules of Version 3 Section 7.5:" | a comparison. Says NEW integrates the three Gate 2+ rules of OLD Section 7.5 (set selection, cost-weighted budget ordering, stopping rule). Counted by the first OLD line in Section 7.5 (lines 303 to 308): rows in part A 0, part B 0, part C 3, part F 1. This file does not settle whether the claim holds. |
| 539 | "11.2 What a larger allowance changes, by stage (restored & updated" | history only. Mention without a name: the heading says the section is restored and updated, but it does not say from which text. OLD Section 11.2 (lines 376 to 388) has the same title. Listed so that no dependence on OLD is missed. |
| 552 | "Restated from Version 3 Section 11.3: Tiingo's free plan forbids saving data and training predictive" | a comparison. Says the paragraph restates OLD Section 11.3 (lines 389 to 391). Counted by the first OLD line in that section: rows in part A 1, part B 0, part C 0, part F 3. This file does not settle whether the claim holds. |
| 558 | "Every safeguard from Version 3 Section 12 is retained explicitly in full:" | a comparison. Says every safeguard of OLD Section 12 (lines 392 to 404) is retained explicitly in full. Counted by the first OLD line in Section 12: rows in part A 0, part B 0, part C 1, part F 6. This file does not settle whether the claim holds. |
| 599 | "where a script reaches the same content, the script is used ([3rd 423])." | history only. Tag of OLD 423 on the rule that a script is used where it reaches the same content; the rule is stated in the same sentence. |
| 639 | "Cutoff testing vs. 2026 hindsight ([3rd 447]):" | history only. Tag of OLD 447 on the hindsight caveat; the caveat is stated in the same item. |
| 652 | "(1) Version 3 holds where silent;" | a pointer on which a rule or a decision depends. Option (1) of Choice C1 in the Section 17 table: OLD holds where NEW is silent. The same choice is described at NEW line 5. |
| 652 | "(2) Version 4 stands completely alone (Version 3 becomes history);" | a pointer on which a rule or a decision depends. Option (2) of Choice C1: NEW stands alone and OLD becomes history. |
| 652 | "(3) Version 3 fallback where silent + all C2 safeguards already restated here" | a pointer on which a rule or a decision depends. Option (3) of Choice C1: OLD is the fallback where NEW is silent, with the safeguards of NEW (row C2) restated in NEW. |
| 674 | "(1) narrow definition + [3rd 447] caveat (with option to exclude published research" | history only. Tag of OLD 447 inside option (1) of Choice B6; the caveat is described in NEW line 144. |
| 679 | "(1) (Recommended now) Version 3 steps (0.75 / 0.90 / 0.95);" | a comparison. Names OLD's funding-bar steps as option (1) of Choice D6 and gives the values in the same cell. See the part C row for OLD line 221. |
| 689 | "Historical Version 3 checks preserved: plan_check_1_formulas_and_skew_adjustments.py" | history only. Lists the check programs of the third version (plan_check_1, 2a, 2b, 3) as preserved; no rule of NEW is stated here. |
| 711 | "Log approved rules before seeing any data ([3rd 477]):" | history only. Tag of OLD 477 on logging the approved rules before any data number is fetched or viewed; the step is stated in the same item. |

## Part E. Dangling inside NEW

### E1. A reference to a section number, a numbered item, a choice identifier or a table that NEW does not hold

| NEW line | The reference | Why it dangles |
| --- | --- | --- |
| 11 | "fixed calendar (calendar_master.parquet)," | No other line of NEW uses the name calendar_master.parquet. NEW 93 and 337 name the file calendar_master_v1.parquet and NEW 33 speaks of calendar_master. |
| 133 | "(Choices A3, A4, A6, A8, A9, A10, B6, B7, B8):" | A9, B7 and B8 are called Choices, but Section 17 (titled complete checklist) holds no row for them. NEW 138, 139 and 145 hold a rule that carries each label, without options for the student. |
| 291 | "(C4, D1, D2, D4, D6, D8, E1, E2)" | D4 has no row in Section 17 and labels no text in Section 3.4 (NEW 291 to 310). D4 occurs only here and at NEW 323. |
| 415 | "(D7 d, g)" | D7 is not a row of Section 17 and NEW holds no table or list called D7. NEW cites D7 by letter: a (NEW 686, 692), b and c (686, 693), d and g (415), h (622, 625). No line cites rows e or f. |
| 440 | "D9, G5, G6)" | G6 occurs only in this heading and labels no text of Section 7.5. D9 labels an item at NEW 444 and G5 one at NEW 447. |
| 573 | "C2 d–h, j, n, o," | Range of C2 rows. No line of NEW cites C2 row d or C2 row o; the rows e, f, g, h, j and n are cited at NEW 592 to 602. See the row for NEW 652. |
| 583 | "(F1, F2, F3)" | F3 occurs only in headings (NEW 573 and 583) and labels no rule. F1 labels the rule at NEW 587 and F2 the rule at NEW 590. |
| 652 | "all C2 safeguards already restated here" | C2 is not a row of Section 17 and NEW holds no table or list called C2. NEW cites C2 by the letter of a row (b at NEW 289, i at 556, e to h and j at 592 to 599, n at 602, m at 626, p at 705, q at 709) and holds the rules that carry those letters, but no list says which rows C2 has. |
| 682 | "(C3 #4–#10)" | NEW holds no numbered list C3 #1 to #10: the Section 17 tables have two rows of that family, C3-1 (NEW 663, the frame definition that NEW 37 and 337 call C3 #1) and this row. The numbers occur as tags at NEW 16, 37, 50, 245, 337, 417, 430, 442, 444, 445, 492, 496, 502, 635 and 697, and this cell lists its items without numbers. A search of NEW for each tag finds no place for C3 #2, #3 and #9. |

How E1 was made: a program (`scan_ids.py`) listed every choice or fix identifier of NEW (a letter A to G with a number, S17-n, C3-n, C3 #n) with the lines where it occurs and whether it is the first cell of a row of the Section 17 tables (NEW 646 to 683). A second program (`scan_sections.py`) checked every 'Section n' reference of NEW (96 places) against the headings of NEW, and all 96 point to a heading that NEW holds. A third check read the 12 places of the form identifier plus 'Option n' and found each option in the row of that choice. I read by hand the places where an identifier has no row in Section 17.

Identifiers without a row in Section 17 that label a rule at the place where NEW states the rule are not listed as rows, because the rule is held at the label: A2 (NEW 107), A7 (129, 342), A9 (138; see the row for NEW 133), A11 (131, 308), B1 (335), B4 (349, 436, 701), B7 (139; see the row for NEW 133), B8 (145, 338; see the row for NEW 133), B9 (340, 382, 385), D3 (172), D9 (444), E3 (505, 507), E5 (506), E7 (510), E9 (335), F2 (590), F4 and F5 (688), G5 (447).

Pointers that leave NEW are not counted in E1: notebook cells (NEW 64: cell 39; NEW 256: cells 36 to 46), log entries (NEW 3, 16, 42, 49, 91) and the names of files outside NEW. I did not check them, because the brief allowed the three files only.

### E2. A term that NEW uses in a rule without defining it anywhere in NEW

| NEW line | The term | Why it dangles |
| --- | --- | --- |
| 82 | "after model, parameters, and final guess are fixed" | A guess is a condition of the final test (also NEW 258, 337, 341 and 675) but no sentence of NEW says what a guess is or what it holds. |
| 144 | "requiring publication dates in the research register);" | The research register is where publication dates are kept (also built at NEW 336). No sentence says what it holds or whether it is the same as the Source registry.tsv of NEW 577. |
| 337 | "(7) pilot measure families/jurisdictions & pre-value ranking rule" | Pilot families and jurisdictions are chosen at Gate 1 (also NEW 682). NEW does not say what makes a family or jurisdiction a pilot, how many there are, or what is piloted. |
| 337 | "(8) baseline probability model (story & parameters)," | A probability model with a story and parameters is the student's decision (also NEW 258 and 682). NEW does not say what a story is or what it must hold. |
| 445 | "preventing multi-macro month-tagging while avoiding the" | Month-tagging is a failure that the rule prevents (also NEW 16, 159, 187, 419 and 461). No sentence says what it is; NEW 16 shows its effect in a simulation. |
| 448 | "best_entry() selects max on (score, spread_below)," | The rule rests on the inside of an outside program (rows_equal_to_best.py): best_entry(), spread_below and spread_above (NEW 448). NEW says what best_entry() does in this sentence but does not define the two fields, and the program is not part of NEW. |

How E2 was made: a program listed the capitalised abbreviations of NEW with the line of their first use, and another listed the identifiers in backticks that occur once. I also searched NEW for words that rules use and that I took to be terms of art (among them survivor replay, set-aside register, read-once, Local, pilot, guess, story, register, month-tag, feasibility probe), and read the Section 0 definitions (NEW 26 to 207). I did not keep a count of the searches. A term counts as defined when a sentence, an expansion in brackets or a table row of NEW says what it is. This is a search and not a line-by-line reading of all 715 lines of NEW, so the list may miss terms.

Terms that I looked at and did not list because NEW gives an expansion or a gloss: BH (NEW 170), SE (154), UCB (459), SMD (310), DL (17), CV (89), ADR (507), Winsorizing (56), survivor replay (429), Local (435), keeping class (203), very complete (297), survivorship gauge (335), X1 and k_max (167 to 169), n_eff (309). Read-once (NEW 335, 597, 641, 704) is glossed only by use; I did not list it.

### E3. A count that NEW states about its own content and that its content does not match

| NEW line | The count | Why it does not match |
| --- | --- | --- |
| 91 | "consists of four immutable files written and frozen ONLY" | NEW 92 to 95 list four files (entity_master.parquet, calendar_master_v1.parquet, split_manifest_v1.json, opening_ledger.tsv). NEW 337 says lock-splits writes and freezes those four and a fifth item, a pre-logged parameters file, which is not one of the four. NEW 569 describes a JSON or TSV parameters file in other words; NEW does not say whether it is the same file. |
| 682 | "(C3 #4–#10)" | The range names seven numbers (4 to 10) and the cell lists nine items separated by semicolons. NEW 337 and NEW 50 attach C3 #4, #5, #6, #7, #8 and #10 to items of the cell; the first two items (final question wording, approved price sources) carry no number from the range. |

How E3 was made: a program (`scan_counts.py`) listed 174 places of NEW where a number word or a number stands before a noun that counts items. A second program (`check_new_counts.py`) compared the counts that refer to a list, a table or a segment list of NEW with that list, and recomputed the arithmetic that NEW states. It ran 23 comparisons: 21 agree and 2 differ (the two rows above). The 21 that agree: the 32 cells of the calendar table (NEW 118 to 125: months minus horizon, and the floor of (months minus 1) over horizon), 971 months of the window (NEW 33), the 15 segments of Section 4 against the 15 of NEW 585 in the same order (NEW 330 says 1-to-1), 7 rules of Section 3.1, 8 items of the list of changes, 9 points of Section 16, 9 items of Section 18, 5 items of Section 19, 3 stricter readings (NEW 84), 4 files of the Common Locked Core as numbered at NEW 92 to 95, 7 stratification dimensions, 9 fields of the unit record, 5 constraints of NEW 552, 6 rows of Group A, 4 rows of the verdict table, and the arithmetic of NEW 299 (730 companies), NEW 545 (about 43 months), NEW 546 (2.4 days), NEW 168 (2,201 p-values), NEW 170 (10 times m minus 1) and NEW 297 (34.9% and 80%).

Counts that I could not decide from NEW alone and did not list as rows: up to 18 to 27 scores of a view (NEW 146; no derivation is given); the three Gate 2+ rules of NEW 443 against the five numbered items at NEW 444 to 450 (the three may be set selection, items 1 to 3, budget ordering, item 4, and the stopping rule, item 5; NEW does not say); all four edge-case tables in plan_check_4 (NEW 703; NEW names two of them, exact_tie_fixed and exact_tie_unfixed, and the program is not one of the three files); 25 self-test checks (NEW 690) and about 12 anchor items (NEW 297 and 336; NEW does not list them); both 2026-12-10 audits (NEW 7).

## Part F. Restated now: rows of EARLIER's parts A and B that the rewritten NEW restates

211 rows, in the order of EARLIER (part A, then part B). The quoted piece is at most 20 words of the NEW line named.

| OLD line(s) | Row of EARLIER (part, line of that row in EARLIER) | NEW line | Piece of that NEW line | Same content or restated with a difference |
| --- | --- | --- | --- | --- |
| 27 | part A, EARLIER line 32 | 37 | "the student confirmed this reading of" | restated with a difference |
| 33 | part A, EARLIER line 33 | 64 | "(the student's design, notebook cell 39)." | same content |
| 34 | part A, EARLIER line 34 | 65 | "a number that says what happened to a company (a price, a traded volume, a" | same content |
| 35 | part A, EARLIER line 35 | 66 | "what exchange or registry lists say about a company without a value: identifier," | same content |
| 36 | part A, EARLIER line 36 | 67 | "whether and how often something exists (a filing, a reported item, a" | same content |
| 41 | part A, EARLIER line 37 | 72 | "I permit analysis of the training set to guide the implementation of stratified randomized sampling. I also permit reading information" | same content |
| 50 | part A, EARLIER line 38 | 81 | "A defect that the fixed rules do not" | same content |
| 55-56 | part A, EARLIER line 40 | 85 | "availability counts of test-side companies are bookkeeping only and steer no decision." | same content |
| 58 | part A, EARLIER line 41 | 87 | "counts as a bookkeeping quality check only when it reports pass or fail against a" | restated with a difference |
| 60 | part A, EARLIER line 42 | 89 | "Training-side value analysis may guide which list/availability characteristics define sampling strata or allocation weights and how training cross-validation" | same content |
| 62 | part A, EARLIER line 43 | 101 | "Two-step split with a reserve (Version 3 Section 0.2): a first random share of every stratum goes to train_company for" | restated with a difference |
| 66 | part A, EARLIER line 44 | 150 | "A model's Score on a set is the mean over its entries." | same content |
| 68 | part A, EARLIER line 45 | 152 | "first the mean per company, then the inverse-probability weighted mean over companies." | same content |
| 70 | part A, EARLIER line 46 | 154 | "With $n$ independent companies, it is approximately $\text{spread between companies} / \sqrt{n}$." | restated with a difference |
| 71 | part A, EARLIER line 47 | 155 | "from the 25th to the 75th (or 5th to the 95th) percentile of the estimated gain when companies are resampled." | same content |
| 71 | part A, EARLIER line 48 | 155 | "Ranges built this way hold the true gain in about 50% (90%) of repetitions (checked" | same content |
| 71 | part A, EARLIER line 49 | 155 | "the range uses the widest of three applicable spreads:" | restated with a difference |
| 72 | part A, EARLIER line 50 | 156 | "A placebo is never chosen from real measures believed to be useless" | same content |
| 75 | part A, EARLIER line 51 | 156 | "a real series shifted in time is never used for the floor" | same content |
| 76 | part A, EARLIER line 52 | 159 | "a real measure that literature suggests is weak (for" | same content |
| 77 | part A, EARLIER line 53 | 160 | "the estimated gains of the $N$ placebo copies of one family in one population, each" | same content |
| 81 | part A, EARLIER line 54 | 164 | "Two collections of numbers that must never be mixed:" | same content |
| 91 | part A, EARLIER line 56 | 694 | "the no gain worth collecting rule sets aside ~80% of null families at design size and ~5% of families at" | same content |
| 93 | part A, EARLIER line 57 | 186 | "192 months, 100 training / 100 held-out companies in the same months):" | same content |
| 94 | part A, EARLIER line 58 | 187 | "No-information economy-level series gained in 94% of 2,000 cases under company-split validation with a linear model" | same content |
| 94 | part A, EARLIER line 59 | 187 | "(centre +0.0012, floor +0.0078 Score/entry) and in 100% of cases with a 12-bin model (centre +0.0054, floor +0.0123;" | same content |
| 94 | part A, EARLIER line 60 | 187 | "Under time-block validation the centre was −0.0016. Company resampling alone gave a spread of 0.00017," | same content |
| 95 | part A, EARLIER line 61 | 188 | "exceeded their floor in 6.0% of 300 repetitions; with" | same content |
| 95 | part A, EARLIER line 62 | 188 | "with a small true company-specific effect they exceeded it in all 300." | same content |
| 97 | part A, EARLIER line 63 | 190 | "Made-up example: estimated gain 0.0060, placebo centre 0.0011, noise floor 0.0078, 90% range [0.0020, 0.0100]," | same content |
| 117 | part A, EARLIER line 66 | 266 | "Cut work where cost jumps (free list counts -> sampled Batch 1 -> scaled collection)," | same content |
| 154 | part A, EARLIER line 67 | 244 | "~323 of the window's 971 months if starting in 2000-01 through 2026-11)," | restated with a difference |
| 158 | part A, EARLIER line 69 | 545 | "375 companies per 30 days at 2 req/symbol (~43 months for all 16,100 rows without larger allowance)" | restated with a difference |
| 166 | part A, EARLIER line 71 | 256 | "Stratified random company split (cell 39); missing values remain missing with flags (cell 43);" | same content |
| 166 | part A, EARLIER line 72 | 256 | "small, interpretable models are preferred when they do as well (cell" | same content |
| 166 | part A, EARLIER line 73 | 256 | "measures are adjusted for changes that are not material, such as accounting rules and reporting currency (cell 40);" | same content |
| 168 | part A, EARLIER line 74 | 258 | "remain the student's with options offered at every decision point;" | same content |
| 169 | part A, EARLIER line 75 | 270 | "Permission first, accuracy second, then value per cost:" | same content |
| 175 | part A, EARLIER line 81 | 256 | "whether the draft's sentence in cell 41 changes is the student's decision)." | same content |
| 182 | part A, EARLIER line 82 | 267 | "Unsampled strata carry wide predictive ranges rather than assumed zeros or assumed equality with very complete companies." | same content |
| 183 | part A, EARLIER line 83 | 268 | "oversample the very complete stratum while guaranteeing a floor in every other sampled stratum." | same content |
| 184 | part A, EARLIER line 84 | 269 | "Four disjoint verdicts (Section 0.3):" | restated with a difference |
| 193 | part A, EARLIER line 85 | 278 | "the maximum averages 1.87 SEs and passes a one-sided 5% test in 64% of cases" | same content |
| 194 | part A, EARLIER line 86 | 279 | "zero is the wrong yardstick" | same content |
| 195 | part A, EARLIER line 87 | 280 | "Thin strata lack power, causing skew toward already-complete strata," | same content |
| 196 | part A, EARLIER line 88 | 281 | "simplified here to funding when P(worth collecting) exceeds the cost-calibrated bar (or a student exchange rate if" | same content |
| 197 | part A, EARLIER line 89 | 282 | "Designed for many cheap rounds; here there are few batches and the student makes gate decisions" | same content |
| 202 | part A, EARLIER line 90 | 287 | "After Batch 1 (first evidence with every sampled stratum at its minimum)," | same content |
| 204 | part A, EARLIER line 91 | 289 | "Work halts immediately inside any stage upon:" | restated with a difference |
| 212 | part A, EARLIER line 92 | 297 | "10 independent items at 90% yield 34.9% complete cases (97.8% each needed for 80%," | same content |
| 213 | part A, EARLIER line 93 | 298 | "0.30 spreads needs 69 normal (71 exact t), 0.20 needs 155 normal (156 exact t)," | same content |
| 214 | part A, EARLIER line 94 | 299 | "At n = 220, rho = 0: 0.168 spreads single-5%" | same content |
| 216 | part A, EARLIER line 95 | 302 | "Unpaired ranges widen intervals and favor cheaper sets" | same content |
| 218 | part A, EARLIER line 97 | 304 | "1-in-20 per-family false alarm measured empirically; BH" | same content |
| 220 | part A, EARLIER line 98 | 305 | "A no-gain family is set aside with 80% probability only when delta_min >= 2.49" | same content |
| 221 | part A, EARLIER line 99 | 307 | "Judgement rule approximating P(worth) > cost / value; 0.75 places the entire 50% range above the bar" | same content |
| 223 | part A, EARLIER line 100 | 310 | "Standard balance flag (from memory, verified in Stage 2);" | same content |
| 224 | part A, EARLIER line 101 | 310 | "50% and 90% forecast ranges should hold ~50% and ~90% of later-measured gains" | same content |
| 228 | part A, EARLIER line 102 | 314 | "Until Batch 1 provides empirical spreads, every sample-size calculation is a formula rather than a forecast of actual power." | same content |
| 229 | part A, EARLIER line 103 | 315 | "principled judgements, not derived mathematical optima." | same content |
| 230 | part A, EARLIER line 104 | 316 | "resampling avoids Gaussian assumptions, and Section 18 tests range coverage on simulated data first." | same content |
| 231 | part A, EARLIER line 105 | 317 | "but may miss higher-order regime dynamics; any mismatch is reported." | same content |
| 232 | part A, EARLIER line 106 | 318 | "Inverse-probability weighting back to the frame assumes that what drives data completeness" | same content |
| 233 | part A, EARLIER line 107 | 319 | "weights cannot reconstruct companies missing from delisted records." | same content |
| 234 | part A, EARLIER line 108 | 320 | "a provider may interpret its terms more strictly." | restated with a difference |
| 235 | part A, EARLIER line 109 | 321 | "how fast a verified Alpha Vantage educational key may ask" | same content |
| 237 | part A, EARLIER line 110 | 323 | "a blind second derivation is offered after approval whenever a gate decision rests on a derivation" | restated with a difference |
| 243 | part A, EARLIER line 111 | 334 | "have a long-document reader check every clause against Section 0.5 and" | same content |
| 243 | part A, EARLIER line 112 | 334 | "at most one test request per key / endpoint," | restated with a difference |
| 243 | part A, EARLIER line 113 | 334 | "measure Stage 0 module token use to forecast later module costs" | same content |
| 244 | part A, EARLIER line 114 | 335 | "Stream SEC company lists, filing histories, and quarterly indexes 1993–2026-11 (deleting raw read-once index files only after processed checks pass)." | restated with a difference |
| 244 | part A, EARLIER line 115 | 335 | "survivorship gauge (count of companies filing an annual report in each year vs. companies with a listing row in that" | same content |
| 245 | part A, EARLIER line 118 | 336 | "Count availability of ~12 SEC anchor items across every reporting unit of measure" | restated with a difference |
| 246 | part A, EARLIER line 119 | 337 | "entries possible by year;" | same content |
| 246 | part A, EARLIER line 120 | 337 | "exact frame rows (C3 #1);" | same content |
| 246 | part A, EARLIER line 121 | 337 | "pre-2010 policy (C3 #4);" | same content |
| 246 | part A, EARLIER line 122 | 337 | "strata rule, very_complete histogram cut, MIN_STRATUM_POPULATION (B5), Batch-1 size/days (E1), and" | same content |
| 246 | part A, EARLIER line 123 | 337 | "pilot measure families/jurisdictions & pre-value ranking rule" | same content |
| 246 | part A, EARLIER line 124 | 337 | "validation design (company-split / time-block / both — C3 #6) and" | same content |
| 248 | part A, EARLIER line 126 | 339 | "family classes (Section 7.4)," | same content |
| 250 | part A, EARLIER line 128 | 341 | "search for further machine-readable sources for remaining gaps" | same content |
| 252 | part A, EARLIER line 129 | 335 | "until Alpha Vantage confirmation, run on SEC lists alone" | same content |
| 261 | part A, EARLIER line 131 | 389 | "Neyman optimal allocation minimizing the variance of the frame-wide weighted" | restated with a difference |
| 271 | part A, EARLIER line 132 | 402 | "sample share vs. frame share per stratum;" | same content |
| 271 | part A, EARLIER line 133 | 402 | "correlation of missingness flags with exchange, sector, or era." | same content |
| 279 | part A, EARLIER line 134 | 413 | "cross-source agreement within tolerance where a permitted second source exists;" | same content |
| 283 | part A, EARLIER line 135 | 418 | "the test MUST show its gain;" | same content |
| 284 | part A, EARLIER line 136 | 420 | "Gain computed by decade (temporal stability)," | same content |
| 289 | part A, EARLIER line 137 | 425 | "the top 5% of raw estimates averaged 0.140 vs. true 0.052, while pooled estimates averaged 0.052)." | same content |
| 298 | part A, EARLIER line 139 | 435 | "next target is the same family in other strata if one batch can settle it, else kept as Local with" | same content |
| 304 | part A, EARLIER line 140 | 442 | "Rank candidate measure families and jurisdictions by frame entries covered per unit of collection cost," | same content |
| 312 | part A, EARLIER line 141 | 460 | "another comparable form such as 1–5 year change/ratio/deviation-from-trend/rank, another" | restated with a difference |
| 312 | part A, EARLIER line 142 | 461 | "if raw output growth passes, investigate month-tagging/leakage first);" | same content |
| 312 | part A, EARLIER line 143 | 462 | "absent from whole-entity SEC XBRL APIs)" | same content |
| 313 | part A, EARLIER line 144 | 463 | "Macro/economy series require very few requests and are collected broadly in Stage 2," | same content |
| 319 | part A, EARLIER line 145 | 471 | "carried forward from student notes and memory; none is verified until Stage 2 fetches and reads primary sources." | restated with a difference |
| 340 | part A, EARLIER line 146 | 492 | "Which mapping feeds canonical entries is a documented rule chosen by the student at Gate 1 (C3 #7)." | same content |
| 344 | part A, EARLIER line 147 | 498 | "any difference between jurisdictions or companies reflects the underlying business or economy, never the reporting unit, split convention, or currency." | same content |
| 355 | part A, EARLIER line 148 | 517 | "Real growth via home-economy price index or excess over nominal growth" | same content |
| 357 | part A, EARLIER line 149 | 519 | "Mapped to calendar months by validity period covered (with Choice A5 guard under cutoffs)" | restated with a difference |
| 358 | part A, EARLIER line 150 | 520 | "Changes used, never raw levels" | same content |
| 359 | part A, EARLIER line 151 | 521 | "One canonical rate formula computed from levels" | same content |
| 360 | part A, EARLIER line 152 | 522 | "12-month changes; adjusted and unadjusted never mixed within one family & jurisdiction" | same content |
| 361 | part A, EARLIER line 153 | 523 | "Single cross-jurisdiction compiler where available; concept crosswalk; differences flagged in unit record, never hidden" | same content |
| 363 | part A, EARLIER line 154 | 525 | "statement/market-cap ratios convert flow numerators at period-average FX and balance-sheet stock numerators at period-end FX" | same content |
| 366 | part A, EARLIER line 155 | 528 | "A unit-scaling test changes one input's unit and verifies identical Score and Gain." | same content |
| 366 | part A, EARLIER line 156 | 420 | "any verdict that flips across forms is reported as form-dependent," | same content |
| 374 | part A, EARLIER line 157 | 221 | "No copying, downloading, or storing without prior written consent" | restated with a difference |
| 380 | part A, EARLIER line 158 | 543 | "No difference: 2 listing requests total (after non-commercial confirmation)" | same content |
| 381 | part A, EARLIER line 159 | 544 | "with n = 12,880 (rho = 0), single-5% detects 0.022 spreads (0.036 BH-1)," | same content |
| 381 | part A, EARLIER line 161 | 544 | "Full US frame (~16,100 stock rows before deduplication) plus approved non-US frames in days if rate-limit permits;" | same content |
| 382 | part A, EARLIER line 163 | 545 | "375 companies per 30 days at 2 req/symbol (~43 months for all 16,100 rows without larger allowance)" | restated with a difference |
| 383 | part A, EARLIER line 164 | 546 | "Every additional 30-company probe costs 2.4 days at 2 req/symbol" | restated with a difference |
| 385 | part A, EARLIER line 165 | 548 | "Alpha Vantage paid-tier pricing, rate limits, and any terms differences are read with records in Stage 0.)" | same content |
| 390 | part A, EARLIER line 167 | 552 | "would be a prerequisite rather than a speedup." | same content |
| 390 | part A, EARLIER line 169 | 552 | "AI access requires an AI account configured not to train on user inputs." | same content |
| 390 | part A, EARLIER line 170 | 552 | "trained models and their outputs cannot be made available to third" | same content |
| 409 | part A, EARLIER line 171 | 577 | "sources/ (modular adapters: static files, FRED, SEC EDGAR, DBnomics, OpenFIGI [Financial Instrument Global Identifier] / GLEIF entity resolution, and terms-confirmed" | restated with a difference |
| 411 | part A, EARLIER line 172 | 579 | "Download index.tsv (URL with any key redacted, wall-clock timestamp, HTTP status, bytes, SHA-256, relative path or" | same content |
| 415 | part A, EARLIER line 173 | 586 | "--end-month (refused outside 1946-01–2026-11)," | same content |
| 415 | part A, EARLIER line 174 | 586 | "--delete-raw-after-processing (off by default)." | same content |
| 417 | part A, EARLIER line 175 | 594 | "refuses to write raw files for any no-keep source." | same content |
| 420 | part A, EARLIER line 176 | 597 | "--delete-raw-after-processing is off by default and permitted ONLY for datasets explicitly marked read-once in Source registry.tsv, ONLY inside Data Downloads/Pipeline" | same content |
| 420 | part A, EARLIER line 177 | 597 | "the Download index.tsv line and APA citation remain." | same content |
| 421 | part A, EARLIER line 178 | 598 | "per-host pacing comes from the registry (FRED <= 1 req/s, SEC <= 2 req/s, Alpha Vantage 25/day tracked across runs);" | same content |
| 421 | part A, EARLIER line 179 | 598 | "one run per host at a" | same content |
| 421 | part A, EARLIER line 180 | 598 | "exhausted-allowance responses are recognized and never stored as data." | same content |
| 422 | part A, EARLIER line 181 | 599 | "sent in headers where supported, never printed or logged, and redacted from any recorded URL." | same content |
| 422 | part A, EARLIER line 182 | 599 | "are sent to SEC hosts only, and appear in zero tracked files, logs, or indexes." | same content |
| 423 | part A, EARLIER line 183 | 599 | "CAPTCHAs, bot checks, and sign-in gates are never bypassed" | same content |
| 423 | part A, EARLIER line 184 | 599 | "where a script reaches the same content, the script is used" | same content |
| 426 | part A, EARLIER line 185 | 605 | "fetch_pages.py (pacing helper seconds_still_to_wait, redirect limits, hash/record format)," | same content |
| 426 | part A, EARLIER line 186 | 610 | "consulted only as design references; no earlier file is restored." | same content |
| 430 | part A, EARLIER line 188 | 616 | "its check mode fails whenever a reusable file is uncataloged or a cataloged path is missing;" | same content |
| 431 | part A, EARLIER line 189 | 617 | "validated with check_reference_list.py, holding every source's terms record." | same content |
| 436 | part A, EARLIER line 191 | 624 | "All rote, numeric, and repeatable operations — fetching, pacing, hashing, counting, unit conversion, stratified drawing, placebo generation, resampling, verification tests," | same content |
| 436 | part A, EARLIER line 192 | 625 | "Reading long terms documents against Section 0.5 criteria," | restated with a difference |
| 436 | part A, EARLIER line 193 | 625 | "authoring modular tested pipeline/analysis code (only when funded by a" | restated with a difference |
| 436 | part A, EARLIER line 195 | 625 | "synthesizing primary literature across many files," | restated with a difference |
| 436 | part A, EARLIER line 196 | 625 | "performing independent blind second derivations whenever a gate decision rests on a derivation" | restated with a difference |
| 442 | part A, EARLIER line 199 | 634 | "Earlier months stay in the calendar as explicitly missing (source_unavailable) unless a permitted historical source is found." | restated with a difference |
| 443 | part A, EARLIER line 200 | 635 | "Gate 1 chooses between analyzing from 2010-01 onward vs. including pre-2010 months with explicit flags and survivor replay (C3 #4)." | same content |
| 445 | part A, EARLIER line 201 | 637 | "Answered by stratified sampling, inverse-probability weighting, hierarchical pooling, unsampled-stratum predictive intervals," | same content |
| 446 | part A, EARLIER line 202 | 638 | "Resolved by locking sides at Gate 1 before Batch 1 downloads any" | same content |
| 447 | part A, EARLIER line 203 | 144 | "Market indexes and published research rest on prices of all companies, also of the test" | same content |
| 448 | part A, EARLIER line 204 | 641 | "Reconciled by --delete-raw-after-processing (off by default, raw/ only, read-once registry tag only, post-check only)." | same content |
| 449 | part A, EARLIER line 205 | 564 | "reproducible only while the source serves identical content" | same content |
| 453 | part A, EARLIER line 206 | 657 | "Confirm or loosen the 3 stricter lock readings and the reading of the permission's first sentence in Section 0.2" | same content |
| 463 | part A, EARLIER line 207 | 691 | "run_data_pipeline.py --dry-run prints the request plan and fetches nothing;" | same content |
| 463 | part A, EARLIER line 208 | 691 | "--segments replay-run reports zero diff on a completed stage;" | same content |
| 465 | part A, EARLIER line 209 | 692 | "Every stratified draw reproduces identically from its seed; stratum weights sum exactly to stratum population $N_h$; adding a new named" | same content |
| 466 | part A, EARLIER line 210 | 694 | "no-information families exceed their noise floor in ~5% of cases;" | same content |
| 467 | part A, EARLIER line 211 | 695 | "Placebo builders produce copies matching original persistence within tolerance, near-zero average correlation with real series," | same content |
| 467 | part A, EARLIER line 212 | 695 | "and intact company series under reassignment." | same content |
| 471 | part A, EARLIER line 213 | 703 | "check_helper_files.py prints helpers_compared 6 agreeing 6." | same content |
| 472 | part A, EARLIER line 214 | 704 | "month < 1946-01 or > 2026-11, delete request outside raw/ or without read-once tag," | same content |
| 473 | part A, EARLIER line 215 | 705 | "verify nothing else is staged, scan all staged files for API keys," | same content |
| 478 | part A, EARLIER line 217 | 712 | "Place the student's declared SEC User-Agent name and address inside Secrets/ (git-ignored, sent to SEC hosts only)." | same content |
| 102 | part B, EARLIER line 229 | 195 | "kind of quantity (amount of money, ratio/share, rate per period, index, count)," | same content |
| 101 | part B, EARLIER line 230 | 194 | "the exact number as the source gives it. Never overwritten." | same content |
| 103 | part B, EARLIER line 231 | 196 | "a representation with the same meaning across jurisdictions and periods" | same content |
| 104 | part B, EARLIER line 232 | 197 | "one currency at constant prices of one fixed base year, produced by a recorded conversion chain" | same content |
| 109 | part B, EARLIER line 233 | 202 | "what its terms allow regarding: saving raw data, retention duration, training predictive models, publishing results, sharing with an AI tool," | same content |
| 110 | part B, EARLIER line 234 | 203 | "keep (raw files stay on disk and may be committed), keep-private (raw files stay on this computer only and are" | same content |
| 111 | part B, EARLIER line 235 | 204 | "the request, symbol, or bandwidth cap granted per time period." | same content |
| 123 | part B, EARLIER line 236 | 214 | "layperson readings, no fetch records yet)." | same content |
| 127 | part B, EARLIER line 237 | 218 | "no clause forbidding saving, requiring deletion, or forbidding model training." | same content |
| 127 | part B, EARLIER line 238 | 218 | "(4-page Terms of Service (ToS), undated; docs & support pages)" | same content |
| 128 | part B, EARLIER line 239 | 219 | "AI viewing requires non-training provider terms" | restated with a difference |
| 128 | part B, EARLIER line 240 | 219 | "49,617 US & Chinese stocks, >30 yrs history; Power: 110,707 symbols/mo, 10k req/hr, 100k/day, 40 GB/mo; fundamentals add-on priced on" | same content |
| 129 | part B, EARLIER line 241 | 220 | "No redistribution; informational use. Main terms unread (address declined in browser pane on 2026-12-07)" | same content |
| 130 | part B, EARLIER line 242 | 221 | "No copying, downloading, or storing without prior written consent" | same content |
| 131 | part B, EARLIER line 243 | 222 | "Single-page personal viewing/printing; electronic retrieval storage or derivative works require prior written consent (stricter reading taken)" | same content |
| 133 | part B, EARLIER line 244 | 223 | "(student decision 2026-12-10: London, Taiwan, Japan, China, Hong Kong, South Korea, plus Stooq, Finnhub, Nasdaq Data Link, SEC annual-report quarterly" | restated with a difference |
| 139 | part B, EARLIER line 245 | 229 | "Alpha Vantage active listing file (demo key): 8,501 stocks and 6,080 exchange-traded funds (ETFs) across six US exchange names; earliest" | same content |
| 140 | part B, EARLIER line 246 | 230 | "7,599 stocks and 2,052 ETFs; 49 stocks (0.6%) delisted before 2010; earliest delisting date 1997-04-01" | same content |
| 141 | part B, EARLIER line 247 | 231 | "FRED v2 API: paginated release observations; key in header; <= 2 req/s; per-series copyright field;" | same content |
| 142 | part B, EARLIER line 248 | 232 | "SEC EDGAR data APIs: no key; declared User-Agent required (<= 10 req/s per 2026-11-30 check in git f1b663c);" | same content |
| 142 | part B, EARLIER line 249 | 232 | "docs page (dated 2025-04-08)" | same content |
| 143 | part B, EARLIER line 250 | 233 | "Student's attached EDGAR APIs PDF (22 pages, read): filer-submission APIs only, no data retrieval" | same content |
| 144 | part B, EARLIER line 251 | 234 | "DBnomics: unified endpoint across providers (count re-measured in Stage 0); metadata without observations omits start/end period" | same content |
| 146 | part B, EARLIER line 252 | 236 | "Local machine (2026-12-07): 27 GB free of 99 GB; project Python 3.14.10 had pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, requests," | same content |
| 150 | part B, EARLIER line 253 | 240 | "From memory (not yet fetched/verified in Stage 0–2): tagged EX-27 financial data schedules in SEC filings (~1993–2001); absence of free" | same content |
| 291 | part B, EARLIER line 254 | 427 | "Hold out one sampled stratum at a time and test whether the gain estimated on the remaining strata predicts it" | same content |
| 292 | part B, EARLIER line 255 | 428 | "Compare the very complete stratum against the full frame on all list and availability variables" | same content |
| 293 | part B, EARLIER line 256 | 429 | "Survivor replay (on 2010+ data where delistings exist, re-estimate gains after dropping companies that later delist to quantify pre-2010 survivorship" | same content |
| 294 | part B, EARLIER line 257 | 430 | "For foreign companies listed on an exchange outside their home economy, compare home-economy macro measures against listing-exchange economy measures" | restated with a difference |
| 323 | part B, EARLIER line 258 | 475 | "surprises move prices; short yields among lasting predictors" | same content |
| 324 | part B, EARLIER line 259 | 476 | "long minus short" | same content |
| 325 | part B, EARLIER line 260 | 477 | "12-month change, surprise proxy" | same content |
| 326 | part B, EARLIER line 261 | 478 | "corporate minus government yield" | same content |
| 327 | part B, EARLIER line 262 | 479 | "ratio to GDP; 3–5 yr change" | same content |
| 328 | part B, EARLIER line 263 | 480 | "moderate, long horizons" | same content |
| 329 | part B, EARLIER line 264 | 481 | "weak in levels, stronger in" | same content |
| 330 | part B, EARLIER line 265 | 482 | "real growth, industrial production, unemployment" | same content |
| 331 | part B, EARLIER line 266 | 483 | "starts, trade balance/GDP, money growth, FX" | same content |
| 332 | part B, EARLIER line 267 | 484 | "SEC facts + unadjusted entries;" | restated with a difference |
| 333 | part B, EARLIER line 268 | 485 | "SEC / exchange filings; medium" | restated with a difference |
| 334 | part B, EARLIER line 269 | 486 | "SEC / exchange filings; medium" | restated with a difference |
| 335 | part B, EARLIER line 270 | 487 | "debt / assets; interest coverage" | restated with a difference |
| 336 | part B, EARLIER line 271 | 488 | "net share issuance; payouts / income" | restated with a difference |
| 337 | part B, EARLIER line 272 | 489 | "unknown until probed" | same content |
| 338 | part B, EARLIER line 273 | 490 | "lagged monthly price range & change" | same content |
| 395-398 | part B, EARLIER line 274 | 562 | "keep: raw files stay on disk and may be committed with hashes; anyone with the repository reproduces outputs" | same content |
| 399 | part B, EARLIER line 275 | 565 | "nothing depends on dict/set/filesystem iteration order; bit-exact comparisons run single-threaded for numeric libraries; clock times are never part of compared" | same content |
| 400 | part B, EARLIER line 276 | 566 | "Where exact bit equality is impossible (different OS, hardware, or library version), comparisons use a pre-stated numerical tolerance," | same content |
| 401 | part B, EARLIER line 277 | 567 | "a replay difference emits a warning and report and never blocks a run." | restated with a difference |
| 402 | part B, EARLIER line 278 | 568 | "For revising providers (FRED, nightly SEC bulk files), processed tables carry the fetch date;" | same content |
| 403 | part B, EARLIER line 279 | 569 | "Thresholds, opposite specifications, strata rules, and split rules are stored in a JSON/TSV parameters file" | same content |
| 454 | part B, EARLIER line 280 | 655 | "Confirm whether commercial-use criteria (including employment/affiliation with a financial adviser, bank, money manager, or broker-dealer) apply to the student" | same content |
| 456 | part B, EARLIER line 282 | 656 | "whether to open/allow Yahoo Finance's main terms page or exclude Yahoo;" | same content |

## Closing table

Items per OLD section. The numbers are counts of rows of parts A, B, C and F of this file; each row is counted in the section of its first OLD line. 'Header' is lines 1 to 19 of OLD (title, the eight-item list of changes since the second version, and the introduction of section 0), a block that the brief's list of sections does not name.

| OLD section | OLD lines | Items in A | Items in B | Items in C | Items in F |
| --- | --- | --- | --- | --- | --- |
| Header | 1-19 | 1 | 3 | 1 | 0 |
| 0.1 | 20-30 | 0 | 0 | 6 | 1 |
| 0.2 | 31-63 | 2 | 0 | 11 | 10 |
| 0.3 | 64-98 | 1 | 1 | 7 | 19 |
| 0.4 | 99-106 | 0 | 0 | 0 | 4 |
| 0.5 | 107-112 | 0 | 0 | 0 | 3 |
| Context | 113-118 | 2 | 0 | 0 | 1 |
| 1.1 | 119-134 | 7 | 1 | 3 | 9 |
| 1.2 | 135-147 | 1 | 0 | 0 | 8 |
| 1.3 | 148-151 | 0 | 0 | 0 | 1 |
| 1.4 | 152-159 | 1 | 0 | 3 | 2 |
| 1.5 | 160-163 | 1 | 0 | 0 | 0 |
| 2 | 164-176 | 5 | 0 | 1 | 6 |
| 3.1 | 177-188 | 1 | 0 | 1 | 3 |
| 3.2 | 189-198 | 0 | 0 | 0 | 5 |
| 3.3 | 199-205 | 0 | 0 | 1 | 2 |
| 3.4 | 206-225 | 4 | 0 | 7 | 9 |
| 3.5 | 226-238 | 0 | 0 | 2 | 9 |
| 4 | 239-255 | 5 | 0 | 5 | 15 |
| 5 | 256-263 | 0 | 0 | 3 | 1 |
| 6 | 264-274 | 1 | 0 | 2 | 2 |
| 7.1 | 275-280 | 0 | 0 | 1 | 1 |
| 7.2 | 281-286 | 0 | 0 | 2 | 2 |
| 7.3 | 287-295 | 1 | 0 | 2 | 5 |
| 7.4 | 296-302 | 0 | 0 | 3 | 1 |
| 7.5 | 303-308 | 0 | 0 | 3 | 1 |
| 8 | 309-316 | 0 | 0 | 2 | 4 |
| 9 | 317-341 | 0 | 0 | 6 | 18 |
| 10 | 342-370 | 2 | 0 | 5 | 10 |
| 11.1 | 371-375 | 0 | 0 | 1 | 1 |
| 11.2 | 376-388 | 3 | 0 | 2 | 6 |
| 11.3 | 389-391 | 1 | 0 | 0 | 3 |
| 12 | 392-404 | 0 | 0 | 1 | 6 |
| 13 | 405-427 | 5 | 0 | 3 | 16 |
| 14 | 428-433 | 2 | 0 | 0 | 2 |
| 15 | 434-437 | 3 | 0 | 4 | 5 |
| 16 | 438-450 | 1 | 0 | 3 | 7 |
| 17 | 451-459 | 3 | 0 | 0 | 3 |
| 18 | 460-474 | 0 | 0 | 4 | 9 |
| 19 | 475-481 | 3 | 0 | 1 | 1 |
| Total | 1-481 | 56 | 5 | 96 | 211 |

Where the 244 rows of EARLIER went (counted in the set of EARLIER's rows of parts A and B; one destination for each row): 211 in F, 31 in A, 2 in B; together 244. By EARLIER part: part A (188 rows) went 158 to F, 29 to A, 1 to B; part B (56 rows) went 53 to F, 2 to A, 1 to B.

Rows that do not come from an EARLIER row: 25 of the 56 rows of part A and 3 of the 5 rows of part B (found by going through OLD in order, or remainders of an EARLIER row whose main item is in F). Of the 96 rows of part C, 36 belong to a row of part F that says 'restated with a difference' (and so to an EARLIER row) and 60 do not; parts D and E have no EARLIER counterpart; every row of part F comes from an EARLIER row.

<!--BEGIN CHECK COUNTS-->
Counts of the program check (`checker.py`, run on 2026-12-10 at 23:09:56 PST (offset from UTC +0800); it parses the tables of this file and reads the three source files; it does not read the data files of the program that wrote this file):

| Check | Items checked | Items failed |
| --- | --- | --- |
| title lines: AI helper agent, date, check by the main conversation | 1 | 0 |
| part A: pieces found in the OLD line(s) of the row | 59 | 0 |
| part B: pieces found in the NEW line of the row | 5 | 0 |
| part C: pieces of the OLD wording found in the OLD line | 100 | 0 |
| part C: pieces of the NEW wording found in the NEW line | 105 | 0 |
| part D: pieces found in the NEW line | 40 | 0 |
| part E1: pieces found in the NEW line | 9 | 0 |
| part E2: pieces found in the NEW line | 6 | 0 |
| part E3: pieces found in the NEW line | 2 | 0 |
| part F: pieces found in the NEW line | 211 | 0 |
| all quoted pieces of the deliverable | 537 | 0 |
| word limits (A item 30, D piece 15, E piece 10, F piece 20) | 324 | 0 |
| part A: backticked search words absent from the whole of NEW | 118 | 0 |
| part A: rows with at least two search words | 56 | 0 |
| part C: last column is no or yes with a NEW line inside NEW | 96 | 0 |
| part F: status words, EARLIER lines, first cell of EARLIER, a row in C for each difference | 211 | 0 |
| accounting of the 244 EARLIER rows: ids, EARLIER lines, destination matches the tables | 244 | 0 |
| closing table: rows equal the counts recomputed from parts A, B, C and F | 41 | 0 |
| OLD lines that no row cites: table equals the recomputed set, classes plausible | 220 | 0 |

Rows of the parts, counted in the tables of this file: A 56, B 5, C 96, D 40, E1 9, E2 6, E3 2, F 211.
Failures in all: 0.
Source files at the time of the check: OLD 481 lines, SHA-256 189736d1; NEW 715 lines, SHA-256 2efa18cd; EARLIER 682 lines, SHA-256 5b1e7fda.
The check proves that each quoted piece lies inside one line of the file named, that the search words are absent from NEW, and that the counts agree between the tables. It does not prove that a row's judgement (restated, dropped, changed) is right: those judgements rest on my reading and the main conversation has to check them.
<!--END CHECK COUNTS-->

## Accounting of the 244 rows of EARLIER

One line for each row of EARLIER's part A (A001 to A188, EARLIER lines 31 to 218) and part B (B001 to B056, EARLIER lines 228 to 283). 'Where' names the row of this file: for F the NEW line of the F row, for A the OLD line(s) and the first words of the item, for B the NEW line and the OLD line(s).

| EARLIER row | Line in EARLIER | Destination | Where |
| --- | --- | --- | --- |
| A001 | 31 | A | A row, OLD 5-14, item begins: The eight-item list "What changed since |
| A002 | 32 | F | F row, NEW line 37, OLD 27 |
| A003 | 33 | F | F row, NEW line 64, OLD 33 |
| A004 | 34 | F | F row, NEW line 65, OLD 34 |
| A005 | 35 | F | F row, NEW line 66, OLD 35 |
| A006 | 36 | F | F row, NEW line 67, OLD 36 |
| A007 | 37 | F | F row, NEW line 72, OLD 41 |
| A008 | 38 | F | F row, NEW line 81, OLD 50 |
| A009 | 39 | A | A row, OLD 53, item begins: The stated fault of the second |
| A010 | 40 | F | F row, NEW line 85, OLD 55-56 |
| A011 | 41 | F | F row, NEW line 87, OLD 58 |
| A012 | 42 | F | F row, NEW line 89, OLD 60 |
| A013 | 43 | F | F row, NEW line 101, OLD 62 |
| A014 | 44 | F | F row, NEW line 150, OLD 66 |
| A015 | 45 | F | F row, NEW line 152, OLD 68 |
| A016 | 46 | F | F row, NEW line 154, OLD 70 |
| A017 | 47 | F | F row, NEW line 155, OLD 71 |
| A018 | 48 | F | F row, NEW line 155, OLD 71 |
| A019 | 49 | F | F row, NEW line 155, OLD 71 |
| A020 | 50 | F | F row, NEW line 156, OLD 72 |
| A021 | 51 | F | F row, NEW line 156, OLD 75 |
| A022 | 52 | F | F row, NEW line 159, OLD 76 |
| A023 | 53 | F | F row, NEW line 160, OLD 77 |
| A024 | 54 | F | F row, NEW line 164, OLD 81 |
| A025 | 55 | B | B row, NEW line 164, OLD 91 |
| A026 | 56 | F | F row, NEW line 694, OLD 91 |
| A027 | 57 | F | F row, NEW line 186, OLD 93 |
| A028 | 58 | F | F row, NEW line 187, OLD 94 |
| A029 | 59 | F | F row, NEW line 187, OLD 94 |
| A030 | 60 | F | F row, NEW line 187, OLD 94 |
| A031 | 61 | F | F row, NEW line 188, OLD 95 |
| A032 | 62 | F | F row, NEW line 188, OLD 95 |
| A033 | 63 | F | F row, NEW line 190, OLD 97 |
| A034 | 64 | A | A row, OLD 115, item begins: The student's request, stated at the |
| A035 | 65 | A | A row, OLD 115, item begins: "The student named two difficulties." First, |
| A036 | 66 | F | F row, NEW line 266, OLD 117 |
| A037 | 67 | F | F row, NEW line 244, OLD 154 |
| A038 | 68 | A | A row, OLD 157, item begins: "Its share of the frame is |
| A039 | 69 | F | F row, NEW line 545, OLD 158 |
| A040 | 70 | A | A row, OLD 162, item begins: The remark on the struck Tiingo |
| A041 | 71 | F | F row, NEW line 256, OLD 166 |
| A042 | 72 | F | F row, NEW line 256, OLD 166 |
| A043 | 73 | F | F row, NEW line 256, OLD 166 |
| A044 | 74 | F | F row, NEW line 258, OLD 168 |
| A045 | 75 | F | F row, NEW line 270, OLD 169 |
| A046 | 76 | A | A row, OLD 170, item begins: The student's confirmation of 20:37:41 that |
| A047 | 77 | A | A row, OLD 171, item begins: The student's words, quoted verbatim: "Leave |
| A048 | 78 | A | A row, OLD 172, item begins: The student's authorization, quoted verbatim: "I |
| A049 | 79 | A | A row, OLD 173, item begins: How the student named the candidate |
| A050 | 80 | A | A row, OLD 174, item begins: The student's request, quoted: "Adjust the |
| A051 | 81 | F | F row, NEW line 256, OLD 175 |
| A052 | 82 | F | F row, NEW line 267, OLD 182 |
| A053 | 83 | F | F row, NEW line 268, OLD 183 |
| A054 | 84 | F | F row, NEW line 269, OLD 184 |
| A055 | 85 | F | F row, NEW line 278, OLD 193 |
| A056 | 86 | F | F row, NEW line 279, OLD 194 |
| A057 | 87 | F | F row, NEW line 280, OLD 195 |
| A058 | 88 | F | F row, NEW line 281, OLD 196 |
| A059 | 89 | F | F row, NEW line 282, OLD 197 |
| A060 | 90 | F | F row, NEW line 287, OLD 202 |
| A061 | 91 | F | F row, NEW line 289, OLD 204 |
| A062 | 92 | F | F row, NEW line 297, OLD 212 |
| A063 | 93 | F | F row, NEW line 298, OLD 213 |
| A064 | 94 | F | F row, NEW line 299, OLD 214 |
| A065 | 95 | F | F row, NEW line 302, OLD 216 |
| A066 | 96 | A | A row, OLD 217, item begins: Placebo-copy simulation: "between 2.8% and 9.0% |
| A067 | 97 | F | F row, NEW line 304, OLD 218 |
| A068 | 98 | F | F row, NEW line 305, OLD 220 |
| A069 | 99 | F | F row, NEW line 307, OLD 221 |
| A070 | 100 | F | F row, NEW line 310, OLD 223 |
| A071 | 101 | F | F row, NEW line 310, OLD 224 |
| A072 | 102 | F | F row, NEW line 314, OLD 228 |
| A073 | 103 | F | F row, NEW line 315, OLD 229 |
| A074 | 104 | F | F row, NEW line 316, OLD 230 |
| A075 | 105 | F | F row, NEW line 317, OLD 231 |
| A076 | 106 | F | F row, NEW line 318, OLD 232 |
| A077 | 107 | F | F row, NEW line 319, OLD 233 |
| A078 | 108 | F | F row, NEW line 320, OLD 234 |
| A079 | 109 | F | F row, NEW line 321, OLD 235 |
| A080 | 110 | F | F row, NEW line 323, OLD 237 |
| A081 | 111 | F | F row, NEW line 334, OLD 243 |
| A082 | 112 | F | F row, NEW line 334, OLD 243 |
| A083 | 113 | F | F row, NEW line 334, OLD 243 |
| A084 | 114 | F | F row, NEW line 335, OLD 244 |
| A085 | 115 | F | F row, NEW line 335, OLD 244 |
| A086 | 116 | A | A row, OLD 244, item begins: Stage 1, cost column: "Programs; a |
| A087 | 117 | A | A row, OLD 245, item begins: Stage 2, cost column: "Programs; many-files-reader |
| A088 | 118 | F | F row, NEW line 336, OLD 245 |
| A089 | 119 | F | F row, NEW line 337, OLD 246 |
| A090 | 120 | F | F row, NEW line 337, OLD 246 |
| A091 | 121 | F | F row, NEW line 337, OLD 246 |
| A092 | 122 | F | F row, NEW line 337, OLD 246 |
| A093 | 123 | F | F row, NEW line 337, OLD 246 |
| A094 | 124 | F | F row, NEW line 337, OLD 246 |
| A095 | 125 | A | A row, OLD 247, item begins: Stage 3, cost column: "The price |
| A096 | 126 | F | F row, NEW line 339, OLD 248 |
| A097 | 127 | A | A row, OLD 249-250, item begins: Cost column of Stage 4 and |
| A098 | 128 | F | F row, NEW line 341, OLD 250 |
| A099 | 129 | F | F row, NEW line 335, OLD 252 |
| A100 | 130 | A | A row, OLD 254, item begins: "Where this differs from the student's |
| A101 | 131 | F | F row, NEW line 389, OLD 261 |
| A102 | 132 | F | F row, NEW line 402, OLD 271 |
| A103 | 133 | F | F row, NEW line 402, OLD 271 |
| A104 | 134 | F | F row, NEW line 413, OLD 279 |
| A105 | 135 | F | F row, NEW line 418, OLD 283 |
| A106 | 136 | F | F row, NEW line 420, OLD 284 |
| A107 | 137 | F | F row, NEW line 425, OLD 289 |
| A108 | 138 | A | A row, OLD 290, item begins: Simulation of the range for an |
| A109 | 139 | F | F row, NEW line 435, OLD 298 |
| A110 | 140 | F | F row, NEW line 442, OLD 304 |
| A111 | 141 | F | F row, NEW line 460, OLD 312 |
| A112 | 142 | F | F row, NEW line 461, OLD 312 |
| A113 | 143 | F | F row, NEW line 462, OLD 312 |
| A114 | 144 | F | F row, NEW line 463, OLD 313 |
| A115 | 145 | F | F row, NEW line 471, OLD 319 |
| A116 | 146 | F | F row, NEW line 492, OLD 340 |
| A117 | 147 | F | F row, NEW line 498, OLD 344 |
| A118 | 148 | F | F row, NEW line 517, OLD 355 |
| A119 | 149 | F | F row, NEW line 519, OLD 357 |
| A120 | 150 | F | F row, NEW line 520, OLD 358 |
| A121 | 151 | F | F row, NEW line 521, OLD 359 |
| A122 | 152 | F | F row, NEW line 522, OLD 360 |
| A123 | 153 | F | F row, NEW line 523, OLD 361 |
| A124 | 154 | F | F row, NEW line 525, OLD 363 |
| A125 | 155 | F | F row, NEW line 528, OLD 366 |
| A126 | 156 | F | F row, NEW line 420, OLD 366 |
| A127 | 157 | F | F row, NEW line 221, OLD 374 |
| A128 | 158 | F | F row, NEW line 543, OLD 380 |
| A129 | 159 | F | F row, NEW line 544, OLD 381 |
| A130 | 160 | A | A row, OLD 381, item begins: The share assumed for the training |
| A131 | 161 | F | F row, NEW line 544, OLD 381 |
| A132 | 162 | A | A row, OLD 381, item begins: Stage 3, unlimited key: "thin strata |
| A133 | 163 | F | F row, NEW line 545, OLD 382 |
| A134 | 164 | F | F row, NEW line 546, OLD 383 |
| A135 | 165 | F | F row, NEW line 548, OLD 385 |
| A136 | 166 | A | A row, OLD 387, item begins: "So the stages that gain most |
| A137 | 167 | F | F row, NEW line 552, OLD 390 |
| A138 | 168 | A | A row, OLD 390, item begins: A paid plan: "all analysis of |
| A139 | 169 | F | F row, NEW line 552, OLD 390 |
| A140 | 170 | F | F row, NEW line 552, OLD 390 |
| A141 | 171 | F | F row, NEW line 577, OLD 409 |
| A142 | 172 | F | F row, NEW line 579, OLD 411 |
| A143 | 173 | F | F row, NEW line 586, OLD 415 |
| A144 | 174 | F | F row, NEW line 586, OLD 415 |
| A145 | 175 | F | F row, NEW line 594, OLD 417 |
| A146 | 176 | F | F row, NEW line 597, OLD 420 |
| A147 | 177 | F | F row, NEW line 597, OLD 420 |
| A148 | 178 | F | F row, NEW line 598, OLD 421 |
| A149 | 179 | F | F row, NEW line 598, OLD 421 |
| A150 | 180 | F | F row, NEW line 598, OLD 421 |
| A151 | 181 | F | F row, NEW line 599, OLD 422 |
| A152 | 182 | F | F row, NEW line 599, OLD 422 |
| A153 | 183 | F | F row, NEW line 599, OLD 423 |
| A154 | 184 | F | F row, NEW line 599, OLD 423 |
| A155 | 185 | F | F row, NEW line 605, OLD 426 |
| A156 | 186 | F | F row, NEW line 610, OLD 426 |
| A157 | 187 | A | A row, OLD 430, item begins: The catalog stage "finds the repository |
| A158 | 188 | F | F row, NEW line 616, OLD 430 |
| A159 | 189 | F | F row, NEW line 617, OLD 431 |
| A160 | 190 | A | A row, OLD 432, item begins: Cost of moving Delegation tools: "would |
| A161 | 191 | F | F row, NEW line 624, OLD 436 |
| A162 | 192 | F | F row, NEW line 625, OLD 436 |
| A163 | 193 | F | F row, NEW line 625, OLD 436 |
| A164 | 194 | A | A row, OLD 436, item begins: A task kind for a helper: |
| A165 | 195 | F | F row, NEW line 625, OLD 436 |
| A166 | 196 | F | F row, NEW line 625, OLD 436 |
| A167 | 197 | A | A row, OLD 436, item begins: How OLD was made: "No helper |
| A168 | 198 | A | A row, OLD 440, item begins: The tension that needed the student's |
| A169 | 199 | F | F row, NEW line 634, OLD 442 |
| A170 | 200 | F | F row, NEW line 635, OLD 443 |
| A171 | 201 | F | F row, NEW line 637, OLD 445 |
| A172 | 202 | F | F row, NEW line 638, OLD 446 |
| A173 | 203 | F | F row, NEW line 144, OLD 447 |
| A174 | 204 | F | F row, NEW line 641, OLD 448 |
| A175 | 205 | F | F row, NEW line 564, OLD 449 |
| A176 | 206 | F | F row, NEW line 657, OLD 453 |
| A177 | 207 | F | F row, NEW line 691, OLD 463 |
| A178 | 208 | F | F row, NEW line 691, OLD 463 |
| A179 | 209 | F | F row, NEW line 692, OLD 465 |
| A180 | 210 | F | F row, NEW line 694, OLD 466 |
| A181 | 211 | F | F row, NEW line 695, OLD 467 |
| A182 | 212 | F | F row, NEW line 695, OLD 467 |
| A183 | 213 | F | F row, NEW line 703, OLD 471 |
| A184 | 214 | F | F row, NEW line 704, OLD 472 |
| A185 | 215 | F | F row, NEW line 705, OLD 473 |
| A186 | 216 | A | A row, OLD 477, item begins: Log entries to be written first, |
| A187 | 217 | F | F row, NEW line 712, OLD 478 |
| A188 | 218 | A | A row, OLD 479, item begins: Stage 0 step: "the brief to |
| B001 | 228 | B | B row, NEW line 3, OLD 1 |
| B002 | 229 | F | F row, NEW line 195, OLD 102 |
| B003 | 230 | F | F row, NEW line 194, OLD 101 |
| B004 | 231 | F | F row, NEW line 196, OLD 103 |
| B005 | 232 | F | F row, NEW line 197, OLD 104 |
| B006 | 233 | F | F row, NEW line 202, OLD 109 |
| B007 | 234 | F | F row, NEW line 203, OLD 110 |
| B008 | 235 | F | F row, NEW line 204, OLD 111 |
| B009 | 236 | F | F row, NEW line 214, OLD 123 |
| B010 | 237 | F | F row, NEW line 218, OLD 127 |
| B011 | 238 | F | F row, NEW line 218, OLD 127 |
| B012 | 239 | F | F row, NEW line 219, OLD 128 |
| B013 | 240 | F | F row, NEW line 219, OLD 128 |
| B014 | 241 | F | F row, NEW line 220, OLD 129 |
| B015 | 242 | F | F row, NEW line 221, OLD 130 |
| B016 | 243 | F | F row, NEW line 222, OLD 131 |
| B017 | 244 | F | F row, NEW line 223, OLD 133 |
| B018 | 245 | F | F row, NEW line 229, OLD 139 |
| B019 | 246 | F | F row, NEW line 230, OLD 140 |
| B020 | 247 | F | F row, NEW line 231, OLD 141 |
| B021 | 248 | F | F row, NEW line 232, OLD 142 |
| B022 | 249 | F | F row, NEW line 232, OLD 142 |
| B023 | 250 | F | F row, NEW line 233, OLD 143 |
| B024 | 251 | F | F row, NEW line 234, OLD 144 |
| B025 | 252 | F | F row, NEW line 236, OLD 146 |
| B026 | 253 | F | F row, NEW line 240, OLD 150 |
| B027 | 254 | F | F row, NEW line 427, OLD 291 |
| B028 | 255 | F | F row, NEW line 428, OLD 292 |
| B029 | 256 | F | F row, NEW line 429, OLD 293 |
| B030 | 257 | F | F row, NEW line 430, OLD 294 |
| B031 | 258 | F | F row, NEW line 475, OLD 323 |
| B032 | 259 | F | F row, NEW line 476, OLD 324 |
| B033 | 260 | F | F row, NEW line 477, OLD 325 |
| B034 | 261 | F | F row, NEW line 478, OLD 326 |
| B035 | 262 | F | F row, NEW line 479, OLD 327 |
| B036 | 263 | F | F row, NEW line 480, OLD 328 |
| B037 | 264 | F | F row, NEW line 481, OLD 329 |
| B038 | 265 | F | F row, NEW line 482, OLD 330 |
| B039 | 266 | F | F row, NEW line 483, OLD 331 |
| B040 | 267 | F | F row, NEW line 484, OLD 332 |
| B041 | 268 | F | F row, NEW line 485, OLD 333 |
| B042 | 269 | F | F row, NEW line 486, OLD 334 |
| B043 | 270 | F | F row, NEW line 487, OLD 335 |
| B044 | 271 | F | F row, NEW line 488, OLD 336 |
| B045 | 272 | F | F row, NEW line 489, OLD 337 |
| B046 | 273 | F | F row, NEW line 490, OLD 338 |
| B047 | 274 | F | F row, NEW line 562, OLD 395-398 |
| B048 | 275 | F | F row, NEW line 565, OLD 399 |
| B049 | 276 | F | F row, NEW line 566, OLD 400 |
| B050 | 277 | F | F row, NEW line 567, OLD 401 |
| B051 | 278 | F | F row, NEW line 568, OLD 402 |
| B052 | 279 | F | F row, NEW line 569, OLD 403 |
| B053 | 280 | F | F row, NEW line 655, OLD 454 |
| B054 | 281 | A | A row, OLD 455, item begins: PSE EDGE, Needed from the student: |
| B055 | 282 | F | F row, NEW line 656, OLD 456 |
| B056 | 283 | A | A row, OLD 457, item begins: The earlier variant's files: "By their |

## OLD line numbers that no row of A, B, C or F cites

220 of the 481 lines of OLD are cited by no row of A, B, C or F: 169 blank or heading lines, 51 lines restated in NEW at the line given, 0 not checked. Consecutive lines with the same class inside one OLD section are given as a range.

| OLD line(s) | OLD section | Class |
| --- | --- | --- |
| 2 | Header | blank or heading |
| 4 | Header | blank or heading |
| 15-17 | Header | blank or heading |
| 18 | Header | restated in NEW at line 28 |
| 19 | Header | blank or heading |
| 20-21 | 0.1 | blank or heading |
| 24 | 0.1 | restated in NEW at line 34 |
| 25 | 0.1 | restated in NEW at line 35 |
| 29 | 0.1 | restated in NEW at line 40 |
| 30 | 0.1 | blank or heading |
| 31-32 | 0.2 | blank or heading |
| 37 | 0.2 | restated in NEW at line 68 |
| 38 | 0.2 | blank or heading |
| 40 | 0.2 | blank or heading |
| 42 | 0.2 | blank or heading |
| 44 | 0.2 | blank or heading |
| 46 | 0.2 | restated in NEW at line 77 |
| 52 | 0.2 | blank or heading |
| 54 | 0.2 | blank or heading |
| 59 | 0.2 | blank or heading |
| 61 | 0.2 | blank or heading |
| 63 | 0.2 | blank or heading |
| 64-65 | 0.3 | blank or heading |
| 69 | 0.3 | restated in NEW at line 153 |
| 73 | 0.3 | restated in NEW at line 157 |
| 74 | 0.3 | restated in NEW at line 158 |
| 79 | 0.3 | restated in NEW at line 162 |
| 80 | 0.3 | blank or heading |
| 82-86 | 0.3 | blank or heading |
| 90 | 0.3 | blank or heading |
| 92 | 0.3 | blank or heading |
| 96 | 0.3 | blank or heading |
| 98 | 0.3 | blank or heading |
| 99-100 | 0.4 | blank or heading |
| 105 | 0.4 | restated in NEW at line 198 |
| 106 | 0.4 | blank or heading |
| 107-108 | 0.5 | blank or heading |
| 112 | 0.5 | blank or heading |
| 113-114 | Context | blank or heading |
| 116 | Context | blank or heading |
| 118 | Context | blank or heading |
| 119-122 | 1.1 | blank or heading |
| 124 | 1.1 | blank or heading |
| 126 | 1.1 | blank or heading |
| 132 | 1.1 | blank or heading |
| 134 | 1.1 | blank or heading |
| 135-136 | 1.2 | blank or heading |
| 137 | 1.2 | restated in NEW at line 227 |
| 138 | 1.2 | blank or heading |
| 145 | 1.2 | restated in NEW at line 235 |
| 147 | 1.2 | blank or heading |
| 148-149 | 1.3 | blank or heading |
| 151 | 1.3 | blank or heading |
| 152-153 | 1.4 | blank or heading |
| 156 | 1.4 | restated in NEW at line 245 |
| 159 | 1.4 | blank or heading |
| 160-161 | 1.5 | blank or heading |
| 163 | 1.5 | blank or heading |
| 164-165 | 2 | blank or heading |
| 167 | 2 | restated in NEW at line 64 |
| 176 | 2 | blank or heading |
| 177-180 | 3.1 | blank or heading |
| 185 | 3.1 | restated in NEW at line 270 |
| 186 | 3.1 | restated in NEW at line 271 |
| 187 | 3.1 | restated in NEW at line 272 |
| 188 | 3.1 | blank or heading |
| 189-190 | 3.2 | blank or heading |
| 191 | 3.2 | restated in NEW at line 276 |
| 192 | 3.2 | blank or heading |
| 198 | 3.2 | blank or heading |
| 199-200 | 3.3 | blank or heading |
| 201 | 3.3 | restated in NEW at line 286 |
| 203 | 3.3 | restated in NEW at line 288 |
| 205 | 3.3 | blank or heading |
| 206-207 | 3.4 | blank or heading |
| 208 | 3.4 | restated in NEW at line 293 |
| 209 | 3.4 | blank or heading |
| 210 | 3.4 | restated in NEW at line 295 |
| 211 | 3.4 | blank or heading |
| 222 | 3.4 | restated in NEW at line 309 |
| 225 | 3.4 | blank or heading |
| 226-227 | 3.5 | blank or heading |
| 236 | 3.5 | restated in NEW at line 322 |
| 238 | 3.5 | blank or heading |
| 239-240 | 4 | blank or heading |
| 242 | 4 | blank or heading |
| 251 | 4 | blank or heading |
| 253 | 4 | blank or heading |
| 255 | 4 | blank or heading |
| 256-257 | 5 | blank or heading |
| 259 | 5 | restated in NEW at line 384 |
| 262 | 5 | restated in NEW at line 385 |
| 263 | 5 | blank or heading |
| 264-265 | 6 | blank or heading |
| 267 | 6 | blank or heading |
| 270 | 6 | restated in NEW at line 401 |
| 272 | 6 | restated in NEW at line 403 |
| 273 | 6 | restated in NEW at line 404 |
| 274 | 6 | blank or heading |
| 275-277 | 7.1 | blank or heading |
| 280 | 7.1 | blank or heading |
| 281 | 7.2 | blank or heading |
| 286 | 7.2 | blank or heading |
| 287 | 7.3 | blank or heading |
| 288 | 7.3 | restated in NEW at line 424 |
| 295 | 7.3 | blank or heading |
| 296 | 7.4 | blank or heading |
| 301 | 7.4 | restated in NEW at line 438 |
| 302 | 7.4 | blank or heading |
| 303 | 7.5 | blank or heading |
| 308 | 7.5 | blank or heading |
| 309-310 | 8 | blank or heading |
| 311 | 8 | restated in NEW at line 456 |
| 315 | 8 | restated in NEW at line 465 |
| 316 | 8 | blank or heading |
| 317-318 | 9 | blank or heading |
| 320 | 9 | blank or heading |
| 321 | 9 | restated in NEW at line 473 |
| 322 | 9 | blank or heading |
| 339 | 9 | blank or heading |
| 341 | 9 | blank or heading |
| 342-343 | 10 | blank or heading |
| 345 | 10 | blank or heading |
| 346 | 10 | restated in NEW at line 500 |
| 349 | 10 | restated in NEW at line 511 |
| 350 | 10 | blank or heading |
| 351 | 10 | restated in NEW at line 513 |
| 352 | 10 | blank or heading |
| 353 | 10 | restated in NEW at line 515 |
| 354 | 10 | restated in NEW at line 516 |
| 365 | 10 | blank or heading |
| 367 | 10 | restated in NEW at line 523 |
| 368 | 10 | blank or heading |
| 370 | 10 | blank or heading |
| 371-373 | 11.1 | blank or heading |
| 375 | 11.1 | blank or heading |
| 376-377 | 11.2 | blank or heading |
| 378 | 11.2 | restated in NEW at line 541 |
| 379 | 11.2 | blank or heading |
| 384 | 11.2 | blank or heading |
| 386 | 11.2 | blank or heading |
| 388 | 11.2 | blank or heading |
| 389 | 11.3 | blank or heading |
| 391 | 11.3 | blank or heading |
| 392-393 | 12 | blank or heading |
| 394 | 12 | restated in NEW at line 560 |
| 404 | 12 | blank or heading |
| 405-406 | 13 | blank or heading |
| 407 | 13 | restated in NEW at line 575 |
| 408 | 13 | blank or heading |
| 410 | 13 | restated in NEW at line 578 |
| 412 | 13 | blank or heading |
| 414 | 13 | blank or heading |
| 416 | 13 | blank or heading |
| 418 | 13 | restated in NEW at line 595 |
| 425 | 13 | blank or heading |
| 427 | 13 | blank or heading |
| 428-429 | 14 | blank or heading |
| 433 | 14 | blank or heading |
| 434-435 | 15 | blank or heading |
| 437 | 15 | blank or heading |
| 438-439 | 16 | blank or heading |
| 441 | 16 | blank or heading |
| 450 | 16 | blank or heading |
| 451-452 | 17 | blank or heading |
| 458 | 17 | restated in NEW at line 337 |
| 459 | 17 | blank or heading |
| 460-461 | 18 | blank or heading |
| 464 | 18 | restated in NEW at line 225,691 |
| 468 | 18 | restated in NEW at line 698 |
| 469 | 18 | restated in NEW at line 702 |
| 474 | 18 | blank or heading |
| 475-476 | 19 | blank or heading |
| 481 | 19 | restated in NEW at line 715 |


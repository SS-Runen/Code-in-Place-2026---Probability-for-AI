# Inventory of differences: Data collection plan, third version (OLD) to fourth version (NEW)

**Written by an AI helper agent** (helper type `many-files-reader`, model Sonnet 5.5; the reasoning effort shown to the helper was max) on **2026-12-10** (date read from the computer's clock with the `date` command at the end of the work: 2026-12-10 19:53:49 +0800; the offset +0800 is the one that `ls -l --time-style=full-iso` shows for the plan files). **The main conversation has to check this file before anything in it is used.** It is a comparison only. It does not say which version is right and proposes no rewording.

## Result in numbers

- Files in scope: 2 (OLD and NEW). Files not read: none of the two.
- Part A, dropped: 188 items. Part B, carried forward by reference only: 56 items. Part C, changed: 119 items. Part D, dangling or unclear in NEW: 6 references to missing section numbers, 20 terms without a definition, 9 counts or numbers that do not match. Part E, new in NEW: 93 items.
- The notes with the open points come after part E; the closing table (items per OLD section) and the record of the program check are at the end of this file.

## Scope and method

- Files in scope: **2**, listed with `ls -l` of the plan folder (which also holds `README.md` and the folder `Checks of the numbers in the plan`, both outside the brief) and counted with `wc -l`. **Not read: none of the two.** States of the files when listed at the end of the work (`ls -l --time-style=full-iso`, `wc -l`, `sha256sum`): OLD last modified 2026-12-07 21:45:33 +0800, 481 lines, SHA-256 189736d11e1bab85d8dfca3f5e61fb2691eb947608be5c42b19a509c99dfe9c2; NEW last modified 2026-12-10 18:32:32 +0800, 373 lines, SHA-256 4732a67f3f3f390ac1cbf3c441bf20924a7489baaa436fa39f8e9ac9dd117956. Both times are earlier than 18:45, the clock reading that I noted at the start of my work, so I take both files to be unchanged while I read them (I did not hash them at the start). The line numbers below refer to these states. Both were read in full, in portions: OLD lines 1-481, NEW lines 1-373. The other two entries of the folder were not read.
- OLD = `Final Project/AI-designed Investment Models/Data collection plan/Data collection plan, third version, approved 2026-12-07.md` (481 lines). NEW = the same folder, `Data collection plan, fourth version, proposed 2026-12-10.md` (373 lines).
- Line numbers are those of the Read tool and `grep -n`, counted from 1 in the file named in the column header. "OLD line" counts in OLD, "NEW line" counts in NEW.
- A piece of text in straight double quotes is an exact piece of the cited line(s), with markdown bold marks and backticks removed and curly quotes made straight. Text in single quotes or without quotes is my own wording. A program run at the end of the work checked every double-quoted piece against the cited lines, checked that every word in backticks in the last column of part A has no match in NEW (plain-text, case-insensitive search), and checked the limit of 30 words per item in part A. Its result is at the end of this file.
- **Rules I used for the parts, the same way everywhere.**
  - **A** holds an item that NEW neither restates nor covers by a sentence that points to Version 3. A row can also name the dropped part of an item that NEW does restate in a changed form; that changed form then has its own row in C.
  - **B** holds content that NEW does not restate but covers by a pointer sentence. NEW line 106 names "Version 3 sections 1.1–1.3", so every item of OLD 1.1, 1.2 and 1.3 that NEW's bullets (lines 108-113) do not restate is in B, even where that sentence speaks of "facts measured on 2026-12-07" and the OLD item is a reading, a to-do list or a statement "only remembered". The pointer cell says so.
  - **C** holds an item present in both with different content (a number, rule, order, name, who decides, or when).
  - A reason without a rule or number (for example "fewer conversion steps mean fewer sources of error") is not listed. A reason that carries a number is listed.
  - A different wording with the same meaning is in no part.
- OLD section codes in the tables: Header = OLD lines 1-14 (before section 0); Context = the section "Context" (lines 113-117).

---

## A. Dropped (in OLD; not restated in NEW; not covered by a pointer sentence)

| OLD line(s) | OLD section | Item (at most 30 words, close to OLD's wording) | Words searched in NEW without finding them |
| :- | :- | :- | :- |
| 5-14 | Header | The eight-item list "What changed since the second version" (record of the changes from the second to the third version). | `second version`, `since the second`. Nearest in NEW: lines 5-19 record only the changes from the third version. |
| 27 | 0.1 | Frame: "the student confirmed this reading of" 'generally applicable' (the population that conclusions are meant for); also stated at OLD 170. | `generally applicable`, `confirmed this reading`. Nearest in NEW: line 43 labels US-only results 'US-Exchange Sub-Frame'. |
| 33 | 0.2 | Source of the split design: "(the student's design, notebook cell 39)". | `notebook`, `cell 39`. Nearest in NEW: line 49 names the student's choice 'Option 1'. |
| 34 | 0.2 | Definition of Value: "a number that says what happened to a company (a price, a traded volume, a reported fact)" or anything computed from such numbers. | `what happened`, `traded volume`, `a rank among`. Nearest in NEW: lines 67 and 70 use 'value' without defining it. |
| 35 | 0.2 | Definition of List data: "what lists say about a company without a value" (identifier, name, exchange, kind of security, currency, dates, industry code, place). | `without a value`, `industry code`, `kind of security`. Nearest in NEW: lines 44 and 189 use 'list data' undefined; line 51 lists fields of entity_master. |
| 36 | 0.2 | Definition of Availability count: "whether and how often something exists" (a filing, a reported item, a month of prices), "without its value". | `how often`, `reported item`, `month of prices`. Nearest in NEW: line 44 uses 'availability counts' undefined. |
| 41 | 0.2 | The student's permission as quoted: "I permit analysis of the training set to guide the implementation of stratified randomized sampling." | `I permit`, `analysis of the training set`, `stratified randomized`. Nearest in NEW: line 70 restates only the bookkeeping-read half, in other words. |
| 50 | 0.2 | Table row "A defect that the fixed rules do not cover": training side "a new rule, logged"; test side "the work stops and the student decides". | `defect`, `not cover`, `a new rule`. |
| 53 | 0.2 | Stated fault of the second version's sentence on the test set: "What my earlier sentence forbade, and its fault." | `earlier sentence`, `its fault`, `every count`. |
| 55-56 | 0.2 | Stricter reading 1, which "the student can loosen each": "availability counts of test-side companies are bookkeeping and steer no decision". | `steer`, `loosen`, `stricter`. |
| 58 | 0.2 | Stricter reading 3: a two-source check on a test-side company is a quality check "only when it reports pass or fail against a tolerance fixed beforehand". | `pass or fail`, `fixed beforehand`, `quality check`. |
| 60 | 0.2 | Reading "to correct if wrong": training-side analysis "may guide which characteristics define strata, how many companies each stratum gets, and how folds are formed". | `to correct if wrong`, `how folds are formed`, `how many companies each stratum gets`. Nearest in NEW: line 190 (strata by fixed rule from list data), line 194 (allocation by S_h), line 51 (folds by hash). |
| 62 | 0.2 | "Two ways to split, for Gate 1": (a) one step, (b) two steps with a reserve; "(b) uses the permission fully and costs one more guarded set". | `Two ways to split`, `one more guarded set`, `two steps`. Nearest in NEW: lines 49-51 describe one hashed split and name neither (a) nor (b). |
| 66 | 0.3 | Score on a set: "A model's score on a set is the mean over its entries." | `mean over`, `score on a set`. Nearest in NEW: line 75 defines Score on an entry only. |
| 68 | 0.3 | Estimated gain: "first the mean per company, then the weighted mean over companies". | `weighted mean`, `mean per company`. Nearest in NEW: lines 77, 88 and 228 use 'estimated gain' without this definition. |
| 70 | 0.3 | Spread of an estimate: "its standard error"; "With n companies it is about the spread between companies divided by √n." | `standard error`, `spread of an estimate`, `√n`. |
| 71 | 0.3 | Range of a gain: "from the 25th to the 75th (5th to the 95th) percentile of the estimated gain when companies are resampled". | `25th`, `75th`, `when companies are resampled`. Nearest in NEW: line 83 uses the 95th percentile for the noise floor only. |
| 71 | 0.3 | Ranges "hold the true gain in about 50% (90%) of repetitions; section 18 checks that before they are trusted". | `of repetitions`, `before they are trusted`. |
| 71 | 0.3 | For an economy-level family "the range uses the widest of three spreads": resampling companies, resampling blocks of months, placebo gains. | `widest of three`, `resampling blocks`. Nearest in NEW: lines 78 and 152 report an across-time-block spread; no 'widest' rule. |
| 72 | 0.3 | A placebo has "by construction, no tie to the entry"; "It is not chosen from real measures believed to be useless; a belief can be wrong." | `by construction`, `believed to be useless`, `a belief can be wrong`. Nearest in NEW: lines 80-82 define the builds only. |
| 75 | 0.3 | "A real series shifted in time is not used for the floor": "prices may run ahead of the economy". | `shifted`, `run ahead`. |
| 76 | 0.3 | Negative control: "a real measure that research says is weak. It is a warning sign only, not a placebo." | `warning sign`, `research says`, `not a placebo`. Nearest in NEW: lines 220, 263 and 271 use the term; line 220 gives an example. |
| 77 | 0.3 | Placebo gains: "the estimated gains of the N placebo copies of one family in one population"; noise floor "so 5% of no-information copies score higher". | `placebo gains`, `no-information`, `score higher`. |
| 81 | 0.3 | "Two collections of numbers that must not be mixed": placebo gains versus "the range of a real family's gain". | `must not be mixed`, `plausibly lies`, `compared the ends`. |
| 91 | 0.3 | Faulty rule's simulation: a no-gain family got the verdict in "0.0588, 0.0401 and 0.0425" of cases; corrected rule "78%, 80% and 80% of cases" at 2.49 spreads. | `0.0588`, `2.49`, `78%`. |
| 91 | 0.3 | Corrected rule "gives it wrongly in 5% of cases when the true gain equals that smallest gain"; the second version "treated the floor as centred on zero". | `wrongly`, `centred on zero`. |
| 93 | 0.3 | Setting of the placebo-centre simulations: "simulated data, 192 months, 100 training-side and 100 held-out companies in the same months". | `192 months`, `100 training-side`, `100 held-out`. Nearest in NEW: line 152 cites another simulation (entry 105) and gives no setting for it. |
| 94 | 0.3 | Simulated month-level series "gained in 94% of 2,000 cases" (floor +0.0078); the most any series gave "0.0390"; spread "0.00266, about 16 times larger". | `94%`, `0.0390`, `0.00266`, `0.0078`. Nearest in NEW: line 152 cites another simulation ('6.1–6.3x farther'). |
| 94 | 0.3 | Placebo centre and floor of the same simulation: "centre +0.0012, floor +0.0078 score per entry" (straight-line model); "centre +0.0054, floor +0.0123" (flexible model). | `0.0012`, `0.0123`, `0.0054`. |
| 94 | 0.3 | Same simulation: under validation "by blocks of time the centre was −0.0016"; "Resampling companies gave a spread of 0.00017 for one such series". | `0.00017`, `0.0016`. |
| 95 | 0.3 | Company-level families with no company-specific effect "scored +0.0210 on average" and "rose above their floor in 6.0% of 300 repetitions". | `0.0210`, `6.0%`, `300 repetitions`. |
| 95 | 0.3 | Same simulation, with a small company-specific effect: "they rose above it in all 300". | `in all 300`. |
| 97 | 0.3 | "A made-up example" of the verdict rule, with "numbers invented to show the rule" (estimated gain 0.0060, verdict cannot tell). | `made-up example`, `numbers invented`, `0.0060`. Nearest in NEW: line 88 gives the exact formula, no worked example. |
| 115 | Context | The student's request: "as complete, accurate and precise as possible for as many jurisdictions and companies and as long a period as possible". | `as complete, accurate`, `as long a period`, `many tokens`. |
| 115 | Context | "The student named two difficulties": data is needed to judge which data to collect; the first data is "skewed toward them". | `two difficulties`, `skewed toward`. |
| 117 | Context | "The plan answers with a ladder (cheap counts first, a designed sample second, large collection last)". | `cheap counts first`, `designed sample second`, `large collection last`. Nearest in NEW: line 249 uses 'candidate-set ladder' for something else. |
| 154 | 1.4 | "roughly 312 of the window's 960 months if they begin in 2000. No source that allows keeping was found today for earlier months." | `312`, `allows keeping`, `earlier months`. Nearest in NEW: line 335 gives '2000–2026+' for Alpha Vantage US. |
| 157 | 1.4 | The share of the frame where complete company measures can exist: "Its share of the frame is the size of the skew the student described". | `size of the skew`, `the skew the student described`. Nearest in NEW: lines 170 and 205 name a survivorship gauge and a balance table. |
| 158 | 1.4 | "The binding limit is the free allowance: 25 requests a day, 750 in 30 days. The whole frame would take about 21 months". | `binding limit`, `21 months`, `750 in 30 days`. |
| 162 | 1.5 | Counts taken from Tiingo's list: "They remain in the conversation's transcript, which I cannot change." | `which I cannot change`, `ticker list`. Nearest in NEW: line 109 'No Tiingo ticker-list counts appear anywhere in this plan.' |
| 166 | 2 | Pointers to the student's notebook cells: "(notebook cell 39)" and cells 37, 40, 43, 44, 46. | `cell 37`, `cell 40`, `cell 43`, `cell 44`, `cell 46`. |
| 166 | 2 | "Small, interpretable models are preferred when they do as well (cell 46)." | `interpretable`, `do as well`. |
| 166 | 2 | "Measures are adjusted for changes that are not material, such as accounting rules and reporting currency (cell 40)." | `not material`, `reporting currency`. Nearest in NEW: lines 284-285 (currency conversion, accounting-standard flags). |
| 168 | 2 | The student's decisions stay theirs, "at each gate I offer options". | `offer options`, `at each gate`. |
| 169 | 2 | "Accuracy first, then cost: the order of the delegation rule is also the order of the selection rules here." | `order of the delegation rule`, `order of the selection rules`. Nearest in NEW: line 141 ('Permission first, accuracy second, then value per cost') and line 248 ('accuracy first, then cheapest, via rows_equal_to_best.py') give the order; neither names the delegation rule as its source. Line 333 names the rule file only for helper delegation. |
| 170 | 2 | Student's confirmation: "implement the delegation methods" means "following the delegation rule for who does the work and using its selection program for data decisions". | `implement the delegation methods`, `who does the work`. Nearest in NEW: line 333 names the delegation rule file; lines 248-251 use the selection program. |
| 171 | 2 | The student's words, quoted: "Leave the running list to me. I will generalize when the project is finished." | `Leave the running list`, `generalize when the project`. Nearest in NEW: line 129 'Running list left to the student (entry 52)' restates the rule without the quotation. |
| 172 | 2 | The student's words, quoted: "I authorize the installation of libraries necessary for the pipeline as long as they are compatible with Python 3.14.X." | `I authorize the installation`, `compatible with Python 3.14`. Nearest in NEW: line 113 names pyarrow and duckdb as authorized (entry 52). |
| 173 | 2 | "named Yahoo Finance, PSE EDGE and Google Finance as candidates, also by way of the built-in browser or the student's own help". | `Google`, `built-in browser`, `own help`. Nearest in NEW: line 348 names PSE EDGE and Yahoo Finance as open items only. |
| 174 | 2 | The student's request, quoted: "Adjust the plan so that the calculations, criteria, and other analysis methods can be reproduced perfectly and, when possible, deterministically without violating terms." | `reproduced perfectly`, `without violating terms`. Nearest in NEW: line 299 says reproducibility is verified by a replay segment. |
| 175 | 2 | "Cell 41 of the draft says that no control was implemented for what makes company data available"; "Whether the draft's sentence changes is the student's." | `cell 41`, `the draft`, `what makes company data available`. |
| 182 | 3.1 | Rule 2: a stratum without data "is treated neither as" 'no gain' nor as 'the same as the very complete companies'. | `treated neither`, `the same as the very complete`. |
| 183 | 3.1 | Rule 3: "The stratum with very complete data is over-sampled on purpose; every other stratum gets a minimum." | `over-sampled`, `on purpose`. Nearest in NEW: line 153 gives about 200 companies to the very complete stratum and 30 to each other stratum. |
| 184 | 3.1 | Rule 4: "is a reason to explore, if exploring is cheap" (for 'cannot tell'). | `reason to explore`, `if exploring is cheap`. Nearest in NEW: line 95 puts 'cannot tell' on an exploration list. |
| 193 | 3.2 | Why not ranking by estimated gain: "the largest estimate is 1.87 spreads of the estimate on average"; passes a one-sided 5% test "in 64% of cases". | `1.87`, `64%`, `0.95^20`. |
| 194 | 3.2 | Why not comparing with zero: "A measure with no tie to prices does not score zero"; "Zero is the wrong yardstick". | `does not score zero`, `wrong yardstick`. Nearest in NEW: line 77 uses excess gain over the placebo centre. |
| 195 | 3.2 | Why not a significance test alone: "A thin stratum can never pass, so families would be dropped for lack of data, which is the skew itself." | `can never pass`, `for lack of data`, `significance test`. |
| 196 | 3.2 | Why not a full expected-value-of-information model; kept in simple form: "fund when the probability of value exceeds cost divided by value". | `expected value of information`, `cost divided by value`. Nearest in NEW: line 160 gives a funding bar. |
| 197 | 3.2 | Why not a bandit: "Built for many cheap rounds. Here there are a few batches, and the decisions are the student's". | `bandit`, `many cheap rounds`, `a few batches`. Nearest in NEW: line 262 labels its own rule 'UCB exploration'. |
| 202 | 3.3 | Gate 2 "stands after the first batch, the first amount of evidence that gives every stratum its minimum". | `first amount of evidence`, `gives every stratum its minimum`. |
| 204 | 3.3 | Automatic stops: "a refusal by a host, a term that forbids the step, a failed accuracy filter, a reached budget, or a contradiction I cannot reconcile". | `refusal by a host`, `stops by itself`, `cannot reconcile`. Nearest in NEW: line 255 stops widening when the budget ends; line 363 tests refusals. |
| 212 | 3.4 | Very complete stratum: "10 measures each present for 90% of entries leave 35% of entries complete if the gaps are independent"; "97.8% each is needed for 80%". | `97.8%`, `35% of entries`, `more skewed stratum`. Nearest in NEW: line 151 says missingness is correlated, not independent. |
| 213 | 3.4 | Least companies: "a gain of 0.3 spreads needs 71 companies, 0.2 needs 156, 0.1 needs 620"; "Lower: more strata, only large gains detectable". | `71 companies`, `only large gains detectable`. |
| 214 | 3.4 | First batch: "220 companies find a gain of 0.17 spreads between companies with probability 0.80"; "30 days of 25 requests". | `0.17`, `30 days`, `with probability 0.80`. Nearest in NEW: line 152 uses 220 only as an illustration for n_eff. |
| 216 | 3.4 | Equal to the best: "Pairing is my choice: all sets are scored on the same entries"; "Unpaired ranges call more sets equal, so cheaper sets win more often". | `Pairing is my choice`, `Unpaired ranges`, `cheaper sets win more often`. |
| 217 | 3.4 | Placebo copies: "between 2.8% and 9.0% in 95% of cases"; with 2,200 "between 4.2% and 6.0%"; "200 copies reach only 0.005"; "Fewer: a floor that is itself noisy". | `2.8%`, `9.0%`, `4.2%`, `0.0007`, `itself noisy`. |
| 218 | 3.4 | Noise floor: "One false alarm in twenty per family, measured on this data instead of assumed"; "Lower percentile: more families pass". | `false alarm in twenty`, `more families pass`. |
| 220 | 3.4 | Smallest gain: set aside with probability 0.80 "only when this number is at least 2.49 spreads of the estimate"; "Smaller: fewer families are ever set aside." | `2.49`, `0.19`, `fewer families are ever set aside`. |
| 221 | 3.4 | Funding bar: "0.75 means the whole 50% range lies above the bar"; "An exchange rate between score and cost from the student would replace the steps". | `whole 50% range`, `would replace the steps`, `exchange rate`. |
| 223 | 3.4 | Unequal groups threshold: "Convention, from memory, to be verified"; "Flags which characteristics need weights". | `from memory`, `to be verified`, `need weights`. |
| 224 | 3.4 | My forecasts: "Overconfident: all ranges are widened". | `ranges are widened`, `all ranges`. Nearest in NEW: line 76 defines calibration of models; line 176 'widen or freeze' has another meaning. |
| 228 | 3.5 | "How large gains are. Until the first batch gives spreads, sample sizes are formulas, not numbers." | `formulas, not numbers`, `how large gains are`. |
| 229 | 3.5 | "The funding steps, the exploration share and my proposals for the smallest gain worth collecting are judgement, not derived optima." | `derived optima`, `not derived`. |
| 230 | 3.5 | "Normal ranges with prices that have heavy tails. Resampling does not need the assumption". | `heavy tails`, `does not need the assumption`. Nearest in NEW: line 158 uses a 50% normal bound. |
| 231 | 3.5 | "Whether simulated placebo series match real economy-level series closely enough"; "what it cannot match is said in the report". | `closely enough`, `what it cannot match`. |
| 232 | 3.5 | "Weighting back to the frame assumes that what makes data complete is explained by what the lists show. That cannot be verified." | `cannot be verified`, `what the lists show`. |
| 233 | 3.5 | "Weights cannot bring back companies that are not on the list." | `cannot bring back`, `not on the list`. Nearest in NEW: lines 108 and 335 flag pre-2010 survivorship. |
| 234 | 3.5 | "My readings of terms are a layperson's readings. A provider may read its terms otherwise." | `layperson`, `read its terms otherwise`. |
| 235 | 3.5 | Alpha Vantage unknown: "how fast a verified educational key may ask: unknown until tested". | `how fast`, `may ask`, `unknown until tested`. Nearest in NEW: lines 108 and 291 plan tests of splits and delisted coverage only. |
| 237 | 3.5 | "No second, blind derivation was made, because a helper call writes to the record of helper calls and plan mode forbids that. I offer one after approval." | `blind derivation`, `plan mode`, `I offer one`. Nearest in NEW: line 3 'no subagent'. |
| 243 | 4 | Stage 0: each terms document "saved as text and read by long-document-reader against the criteria of 0.5"; "my readings of 1.1 checked against it". | `saved as text`, `long-document-reader`, `criteria of 0.5`. Nearest in NEW: line 169 'recorded terms-of-use + feasibility reviews', no reader named. |
| 243 | 4 | Stage 0: "One test request per key (status only), only for sources whose terms record is written, and none to Tiingo while it is a fallback". | `status only`, `one test request`, `none to Tiingo`. Nearest in NEW: line 169 lists the segment key-check without this rule. |
| 243 | 4 | Stage 0, cost column: "One program-writer task; its measured token use is the basis for forecasting later modules". | `program-writer`, `token use`, `forecasting later modules`. |
| 244 | 4 | Stage 1: SEC "quarterly filing indexes 1993 to 2025 (streamed, counted; raw index files deleted after processing)". | `quarterly filing indexes`, `1993`, `raw index files`. |
| 244 | 4 | Stage 1 survivorship gauge: "companies that filed an annual report in a year against those with a listing row for that year". | `filed an annual report`, `listing row for that year`. Nearest in NEW: lines 170, 172 and 205 use 'survivorship gauge' without a definition. |
| 244 | 4 | Stage 1, cost column: "Programs; a few hundred requests". | `a few hundred`. |
| 245 | 4 | Stage 2, cost column: "Programs; many-files-reader for the research register; modules built: static files, FRED, SEC, DBnomics". | `many-files-reader`, `modules built`. |
| 245 | 4 | Stage 2: "availability of about 12 anchor items in SEC facts at year ends 2009 to 2025, in every unit of measure"; "long-run compilations". | `about 12`, `year ends`, `long-run`. Nearest in NEW: line 171 'anchor availability across all reporting currencies'. |
| 246 | 4 | Gate 1 shows "entries possible by year" and "companies with each anchor item by year". | `entries possible`, `each anchor item`. Nearest in NEW: line 172 lists other things to show ('measure coverage by decade/jurisdiction'). |
| 246 | 4 | Gate 1, the student decides "the frame (which rows count)". | `which rows count`. Nearest in NEW: line 43 defines the frame; line 172 does not list it as a decision. |
| 246 | 4 | Gate 1, the student decides "what to do with months before 2010". | `what to do with`, `months before`. Nearest in NEW: line 335 flags pre-2010 survivorship; no decision is named. |
| 246 | 4 | Gate 1, the student decides "strata and the first allocation". | `first allocation`. Nearest in NEW: line 190 fixes the strata by rule; line 174 lets the student set the next allocation at Gate 2. |
| 246 | 4 | Gate 1, the student decides "measure families and jurisdictions of the pilot". | `of the pilot`, `pilot`. |
| 246 | 4 | Gate 1, the student decides "validation by company, by blocks of time, or both". | `blocks of time`. Nearest in NEW: lines 62 and 221 (purged time-blocks inside views); line 71 (primary view). |
| 247 | 4 | Stage 3, cost column: "The price module is built now; 30 days of 25 requests on the free key". | `price module`, `30 days`. Nearest in NEW: line 153 'under a 750-symbol/month allowance'. |
| 248 | 4 | Gate 2 shows "the classes of 7.4". | `classes of 7.4`, `the classes of`. |
| 249-250 | 4 | Cost column of Stage 4 and Stage 5: "By budget" and "Analysis folder". | `Analysis folder`, `Cost and who`. Nearest in NEW: line 254 uses 'budget tier' for another thing; NEW's stage table has no cost column. |
| 250 | 4 | Stage 5: "search for further machine-readable sources for the gaps; second value analysis". | `further machine-readable`, `second value analysis`. |
| 252 | 4 | Alpha Vantage requests wait for the student's commercial-use answer; "until then Stage 1 runs on the SEC's lists alone". | `SEC's lists alone`, `two requests`. Nearest in NEW: lines 108, 291 and 348 make Alpha Vantage 'subject to student confirming' non-commercial status. |
| 254 | 4 | "Where this differs from the student's own outline (given as opinion)": a draw instead of "the most complete companies alone". | `student's own outline`, `given as opinion`, `most complete companies alone`. |
| 261 | 5 | The allocation rule "minimises the spread of a frame-wide mean for a fixed budget (checked against a search over all allocations in an illustration with assumed spreads)". | `search over all allocations`, `assumed spreads`, `illustration`. Nearest in NEW: lines 192-194 give a different rule; no such check is stated. |
| 271 | 6 | Skew metrics: "sample share against frame share per stratum"; "shares of entries by jurisdiction, sector and decade". | `sample share`, `sector and decade`. |
| 271 | 6 | Skew metric: "whether a missing value goes with exchange, sector or period". | `missing value goes`, `goes with`. |
| 279 | 7.1 | Accuracy filter: "agreement with a second source where one exists and both sources' terms allow the comparison". | `agreement with a second source`, `where one exists`. Nearest in NEW: line 203 has this as a metric; the filter at line 216 omits it. |
| 283 | 7.2 | Positive control: "the test must show its gain". | `must show its gain`, `last month's price range`. Nearest in NEW: lines 143 and 220 name positive controls without this rule. |
| 284 | 7.2 | "Gain by decade (stability)". | `stability`, `gain by decade`. Nearest in NEW: line 172 'measure coverage by decade' is another thing. |
| 289 | 7.3 | Pooling simulation: "the top 5% of raw estimates averaged 0.140 while their true gains averaged 0.052; the pooled values averaged 0.052". | `0.140`, `0.052`, `top 5%`. |
| 290 | 7.3 | Range simulation: "the range of the mean alone held a new stratum's gain in 48% of cases where 90% was claimed; the wider range held it in 90%". | `48%`, `90% was claimed`, `new stratum's gain`. Nearest in NEW: line 231 gives other coverage numbers for its Grid-Bayes interval. |
| 298 | 7.4 | Local class: "Next target: the same family in the other strata, if one batch can settle it by the sample-size formula; else kept as local with the caveat." | `sample-size formula`, `kept as local`, `if one batch can settle it`. Nearest in NEW: line 237 'prioritize testing in other strata'. |
| 304 | 7.5 | "Before values exist (Gate 1): rank by frame entries covered per unit of cost, after the filters." | `frame entries covered`, `per unit of cost`, `Before values exist`. |
| 312 | 8 | Opposite specifications include "another comparable form (change over one to five years, a ratio, a deviation from trend, a rank), another population". | `deviation from trend`, `another population`, `change over one to five years`. |
| 312 | 8 | Negative controls: "if raw growth of output" 'works' here, "suspect a tag of the month before a discovery". | `suspect a tag`, `before a discovery`. Nearest in NEW: lines 220 and 263 name negative controls with no such reading. |
| 312 | 8 | Off-balance-sheet items and revenue by region "are not in the SEC's data APIs, which hold only facts for the entire entity". | `data APIs`, `entire entity`, `only facts`. Nearest in NEW: lines 262 and 271 call these 'expensive filing disclosures' and 'probe'. |
| 313 | 8 | "Cheap first: economy-level measures cost few requests, so they are collected broadly in Stage 2 and exploring them costs analysis only." | `Cheap first`, `collected broadly`, `costs analysis only`. |
| 319 | 9 | Provenance of the research statements: "the student's saved document (another model's answer) and my memory". | `saved document`, `another model's answer`, `my memory`. Nearest in NEW: line 271 says only that statements stay unverified until Stage 2. |
| 340 | 9 | "A company can map to several jurisdictions: home economy, place of listing, state." "Which mapping feeds the entries is a documented rule the student chooses at Gate 1." | `home economy`, `place of listing`, `feeds the entries`, `documented rule`, `chooses at Gate 1`. Nearest in NEW: lines 232 and 263 name a home-vs-listing mapping test and exploration. |
| 344 | 10 | The aim: "a difference between jurisdictions or companies must come from the economy or the business, never from the unit a number happens to be printed in." | `never from the unit`, `happens to be printed`. |
| 355 | 10 | Inflation row: "or relative to the home economy's nominal growth"; "dates of currency redenomination are flagged". | `redenomination`, `nominal growth`. |
| 357 | 10 | Fiscal-years row, check: "counts of months covered per fiscal year". | `months covered per fiscal year`, `fiscal years that end`. Nearest in NEW: line 283 handles 52/53-week years; line 151 mentions fiscal years in a threshold. |
| 358 | 10 | Index-base-years row: "changes are used, never levels". | `never levels`, `Index base years`. |
| 359 | 10 | Rates-per-month-or-year row: "one definition, computed by the pipeline from levels"; check "range check per series". | `computed by the pipeline from levels`, `range check per series`. |
| 360 | 10 | Seasonal-adjustment row: "12-month changes". | `12-month changes`. Nearest in NEW: line 285 keeps the rule never to mix adjusted and unadjusted series. |
| 361 | 10 | Definitions row: "one compiler per family across jurisdictions where one exists; a table of matching concepts". | `one compiler`, `matching concepts`, `harmonised`. |
| 363 | 10 | Price-currency row: "a ratio of a statement amount to a market value converts the statement side at the period's rate". | `statement side`, `period's rate`. Nearest in NEW: line 282 treats ADR ratios instead. |
| 366 | 10 | Item 5: "A test changes the unit of one input and requires the gain to stay the same." | `unit of one input`, `requires the gain`. Nearest in NEW: line 284 tests rescaling one jurisdiction's currency. |
| 366 | 10 | Item 5: "Each verdict is computed for more than one comparable form"; one that changes "is reported as depending on the form". | `more than one comparable form`, `depending on the form`. |
| 374 | 11.1 | "Yahoo Finance, Google Finance and PSE EDGE do not, as read today" (allow saving and modelling); "PSE EDGE and Google would need written consent". | `Google`, `as read today`. Nearest in NEW: line 348 lists PSE EDGE consent and Yahoo terms as open items only. |
| 380 | 11.2 | Stage 0, 1, 2 row: "no difference: two list requests in all". | `two list requests`, `no difference`. |
| 381 | 11.2 | Stage 3 row, unlimited key: "about 12,900 stock rows would find a gain of 0.02 spreads between companies"; free key: "other strata find 0.45". | `12,900`, `0.02 spreads`, `other strata find`. |
| 381 | 11.2 | "if four fifths of them went to the training side (the share is the student's decision at Gate 1)". | `four fifths`, `the share is the student's decision`. Nearest in NEW: no line states the share of companies on the training or the locked side, or who sets it. |
| 381 | 11.2 | Stage 3 row, unlimited key: "all of the roughly 16,100 stock rows, in days if the key's rate allows (not known until tested)". | `16,100`, `in days if the key's rate allows`. |
| 381 | 11.2 | Stage 3 row, unlimited key: "thin strata are thin only where the frame is thin". | `thin only where the frame is thin`. |
| 382 | 11.2 | Stage 4 row: "750 symbols for every further month; the whole frame in about 21 months"; unlimited key "done with the first batch". | `further month`, `21 months`, `done with the first batch`. |
| 383 | 11.2 | Stage 5 row: free key "each new draw costs days"; unlimited key "each new draw is free". | `each new draw`, `costs days`. |
| 385 | 11.2 | "Alpha Vantage's paid plans were not read today (their prices, their limits, and whether their terms differ); Stage 0 reads them." | `paid plans`, `not read today`. Nearest in NEW: line 291 reviews whether daily history 'requires an educational/paid key'. |
| 387 | 11.2 | "the stages that gain most are 4 (scale-up and the test side) and 3 (the first batch)"; outside companies "become the set on which findings are confirmed". | `gain most`, `become the set on which`. |
| 390 | 11.3 | "a paid plan would be a condition for Stages 3 to 5, not a speed-up". | `condition for Stages 3 to 5`, `not a speed-up`. |
| 390 | 11.3 | With a paid plan "all analysis of entries must fall inside the paid months, or the data is fetched again in a later paid month". | `inside the paid months`, `later paid month`. Nearest in NEW: lines 109 and 291 mention 'mandatory purge on cancellation'. |
| 390 | 11.3 | "my reading of Tiingo data needs the student's Claude account to be set not to train on conversations". | `Claude account`, `not to train`. |
| 390 | 11.3 | "trained models and their outputs stay with the student and may not be made available to others"; results kept "only where they cannot give prices back". | `made available to others`, `give prices back`. Nearest in NEW: line 109 'no cross-source confirmation use' is the only other Tiingo restriction restated. |
| 409 | 13 | Sources modules: "SDMX for IMF, OECD, ECB, Eurostat, and World Bank, BLS, BEA only if a gate funds them". | `SDMX`, `only if a gate funds them`. Nearest in NEW: line 171 fetches these sources in Stage 2; line 314 names no module for them. |
| 411 | 13 | Download index fields: "address with any key replaced, time read from the clock, status, bytes, SHA-256, path or" 'deleted after processing'. | `address with any key replaced`, `time read from the clock`. Nearest in NEW: line 325 names the index only; lines 108 and 110 record a SHA-256 for fetched terms documents. |
| 415 | 13 | Arguments include "start and end month (refused outside the window)", "limits on requests and bytes", "least free disk", "a dry run that prints the request plan". | `refused outside`, `limits on requests`, `least free disk`, `dry run`. |
| 415 | 13 | Argument "--delete-raw-after-processing" (the rules for deleting raw files are in OLD 420). | `delete-raw`, `after-processing`. Nearest in NEW: line 312 lists --overwrite and its refusal cases; line 128 deletes temporary code only. |
| 417 | 13 | The fetch step "refuses to write raw files for a source of the class no-keep". | `refuses to write raw files`, `class no-keep`. Nearest in NEW: line 100 'No source may be fetched without a verified terms record'. |
| 420 | 13 | "Deleting raw files: off by default; only for datasets the registry marks as read-once, only inside raw/, only after the processed table passed its checks". | `read-once`, `Deleting raw files`, `only inside`. Nearest in NEW: line 128 deletes temporary code only; line 312 refuses --overwrite on locked files. |
| 420 | 13 | Deleting raw files: "the index line stays, and the APA entry goes on naming the original address". | `APA entry`, `index line stays`, `naming the original address`. |
| 421 | 13 | "pacing per host from the registry (FRED 1 a second, SEC 2 a second, Alpha Vantage 25 a day counted across runs)". | `pacing`, `FRED 1 a second`, `counted across runs`. Nearest in NEW: line 313 'bounded chunked/paced fetcher' without rates. |
| 421 | 13 | "one run per host at a time; a refusal is recorded and never worked around". | `one run per host`, `never worked around`. |
| 421 | 13 | "An answer that reports a used-up allowance is recognised and not stored as data." | `used-up allowance`, `recognised`. |
| 422 | 13 | Keys "sent in a header where the provider documents one"; "an address that carries a key is recorded with the key replaced". | `where the provider documents one`, `recorded with the key replaced`. Nearest in NEW: line 111 FRED key in header; line 313 Secrets reader; line 363 key-in-URL refusal. |
| 422 | 13 | "The name and address the student gave for the SEC go into a file in Secrets/ and are sent to SEC hosts only". | `name and address`, `SEC hosts`, `User-Agent`. |
| 423 | 13 | "Sources that only a browser reaches": fetch "done by hand in the built-in browser"; "A bot check or a sign-in is never worked around". | `only a browser reaches`, `bot check`, `built-in browser`. |
| 423 | 13 | Browser-only sources: "Where a script reaches the same content, the script is used." | `script reaches`, `the script is used`. |
| 426 | 13 | "Reused, not rewritten": "fetch_pages.py (seconds_still_to_wait, redirect limit, record line)" and find_passages.py. | `Reused, not rewritten`, `fetch_pages.py`, `seconds_still_to_wait`. Nearest in NEW: line 332 names three other reused tools; line 158 names rows_equal_to_best.py. |
| 426 | 13 | The earlier variant's programs in git at f1b663c "are read as references for solved problems; no earlier file is restored". | `read as references`, `no earlier file is restored`, `solved problems`. Nearest in NEW: line 348 uses f1b663c only for an audit of tables. |
| 430 | 14 | Catalog finds the root "at run time (git, else the nearest parent holding .git)"; description from "the file's first docstring line". | `nearest parent`, `first docstring`. Nearest in NEW: line 332 says only that the catalog segment generates and verifies the file. |
| 430 | 14 | Catalog "check mode fails when a reusable file has no line or a line has no file"; "Run at the end of every task." | `check mode`, `end of every task`. |
| 431 | 14 | Data Sources.md: "it holds the terms record of each source". | `holds the terms record`. Nearest in NEW: line 313 puts terms enforcement in the source registry; line 332 generates the file from registry and index. |
| 432 | 14 | Delegation tools stay where they are: "A move would change the six helper files, two lines of the rule file, nine lines of the README and two test paths". | `six helper files`, `nine lines`, `two test paths`. |
| 436 | 15 | "Fetching, counting, converting, drawing samples, building placebo copies: programs. Finding passages: find_passages.py. Facts from sources: fetched and read." | `Finding passages`, `Facts from sources`, `drawing samples`. Nearest in NEW: line 333 says only that the delegation rule file governs helper delegation in Claude Code; line 271 has the words 'fetched and read' for literature statements only. |
| 436 | 15 | "Answers from one long document against stated criteria, such as a terms document: long-document-reader (opus, high)." | `long-document-reader`, `one long document`. |
| 436 | 15 | "Pipeline and analysis programs with tests: program-writer (fable, high), one complete brief per module, built only when a gate funds it." | `program-writer`, `one complete brief per module`, `only when a gate funds it`. |
| 436 | 15 | "Analysis tasks on training-side data: data-analyst (fable, high)." | `data-analyst`, `training-side data`. |
| 436 | 15 | "The research register from many pages: many-files-reader (sonnet, max)." | `many-files-reader`, `from many pages`. |
| 436 | 15 | "a second derivation by blind-checker (fable, max) where a gate decision rests on a derivation"; "Every helper report is checked against files before use." | `blind-checker`, `checked against files`. |
| 436 | 15 | "No helper was started for this plan: plan mode forbids the record that the hook writes"; "Stage 0 has them done again by the helper." | `No helper was started`, `readings of terms were made by me`, `done again by the helper`. Nearest in NEW: line 3 'no subagent'. |
| 440 | 16 | "One needed the student's choice and has it": the free plan whose terms "forbid saving its data"; "the student chose another source". | `needed the student's choice`, `forbid saving its data`. Nearest in NEW: line 109 states the Tiingo terms; line 334 begins 'Reconciled tensions' with four other items. |
| 442 | 16 | "Earlier months would need a paid or printed source." | `paid or printed`, `printed source`. Nearest in NEW: line 335 relies on 'verified permitted sources'. |
| 443 | 16 | "Options at Gate 1: analyse from 2010 on; use earlier months with the flag and the survivor replay." | `analyse from 2010`, `Options at Gate 1`. Nearest in NEW: line 335 states one course ('pre-2010 survivorship flagged and quantified by survivor replay'). |
| 445 | 16 | "Very complete first against generally applicable: answered by sections 5 and 7.3; what stays unanswerable is said in 3.5." | `unanswerable`, `Very complete first`. |
| 446 | 16 | "Value analysis needs prices; the locked test set comes first." | `needs prices`, `comes first`. |
| 447 | 16 | "Market indexes and published research rest on prices of all companies, also of the test side. Default: used only with this caveat stated; the student may exclude them." | `Market indexes`, `published research`, `may exclude them`. |
| 448 | 16 | The rule 'no program deletes on its own' and the read-once deletion: "reconciled by the explicit argument and the registry mark". | `deletes on its own`, `registry mark`, `explicit argument`. |
| 449 | 16 | "where a source forbids keeping, the recipe is kept and the limit is said." | `the recipe is kept`, `the limit is said`. Nearest in NEW: line 299 names the keeping classes only. |
| 453 | 17 | "Corrections, if any, of three readings: the permission's first sentence and my three stricter points (0.2); that I add nothing more to the running list". | `three readings`, `stricter points`, `nothing more to the running list`. |
| 463 | 18 | "--dry-run prints the request plan and fetches nothing". | `dry-run`, `prints the request plan`. |
| 463 | 18 | "--replay of a finished stage reports no difference". | `--replay`, `reports no difference`. Nearest in NEW: line 299 describes a replay segment; section 18 lists no replay test. |
| 465 | 18 | "The draw is reproduced from its seed; the weights of a stratum sum to the stratum's size; adding a random step leaves the other streams unchanged." | `reproduced from its seed`, `sum to the stratum's size`, `random step`. Nearest in NEW: line 359 tests that adding companies leaves sides and folds unchanged. |
| 466 | 18 | "sets aside about 80% of them at the design size"; "about 5% of families whose gain equals the smallest gain worth collecting". | `about 80%`, `at the design size`. Nearest in NEW: line 361 has other simulated checks (4-verdict table, Grid-Bayes interval). |
| 467 | 18 | Placebo builders: "copies have the persistence of the original within a stated tolerance and no correlation with it on average". | `persistence of the original`, `stated tolerance`, `no correlation with it`. |
| 467 | 18 | "a reassigned copy keeps every series intact". | `keeps every series intact`, `reassigned copy`. Nearest in NEW: line 80 defines the reassigned placebo; no test of it. |
| 471 | 18 | "check_helper_files.py still prints helpers_compared 6 agreeing 6". | `check_helper_files`, `helpers_compared`. |
| 472 | 18 | Planted faults: "a start month before 1946, a delete request outside raw/". | `start month before 1946`, `outside raw`. Nearest in NEW: line 363 lists other planted refusals. |
| 473 | 18 | Before any commit: "nothing else staged". | `nothing else staged`, `staged`. |
| 477 | 19 | Log entries first: "the mistakes found"; "so that they are logged before any number is seen. Memory notes." | `mistakes found`, `Memory notes`, `logged before any number`. Nearest in NEW: line 129 'all actions logged via Record tools/add_log_entry.py'; line 143 'pre-registered parameters file'. |
| 478 | 19 | "The file for the SEC declaration in Secrets/." | `SEC declaration`, `User-Agent`. |
| 479 | 19 | "Stage 0: the brief to program-writer; the review of price sources with records; catalog and registry written." | `the brief to`, `program-writer`. Nearest in NEW: lines 370-371 build and review in Stage 0 without a named writer. |

---

## B. Carried forward by reference only (NEW has a pointer sentence; NEW does not restate the OLD content)

Pointer sentences found in NEW: the command `grep -n -i -E` for "Version 3", "third version", "carried forward", "carries forward", "preserves", "same open items", "unchanged from" and "replaces" matched NEW lines 3, 5, 83, 99, 100, 104, 106, 183, 229, 232, 244, 271, 293, 299, 311 and 348 (re-run at the end of the work). Lines 3, 99, 100, 104 and 106 (one pointer: the heading and its first sentence), 232, 271, 299 and 348 point to OLD content; their rows follow. Lines 83, 183, 229 and 244 describe or replace OLD content (see parts C and D; line 244 says NEW "Replaces" three rules of Version 3). Lines 5, 293 and 311 match only the words "third version" (heading of the change list), "preserves" (daily granularity) and "replaces" (outputs) and are unrelated. Line 333 does not match the pattern; it names the rule file `.claude/rules/Delegation of work.md`, not OLD, so OLD section 15 is in part A (and in C).

| NEW line | NEW sentence (shortened) | OLD section and item it points to, with what only OLD holds | Pointer exact or vague |
| :- | :- | :- | :- |
| 3 | "It supersedes" the third version "upon approval"; "the approved third version remains untouched beside this file". | [Header] (OLD 1-3) The whole third version. The sentence does not say which of its content NEW takes over; the 'carried forward' pointers below lead back into this file. | vague: names the whole file, says nothing on which content stays in force. |
| 99 | "carried forward from Version 3" (for Unit record, with a storage rule and section 10 rules). | [0.4] (OLD 102) Unit record fields: "kind of quantity (amount of money, ratio or share, rate per period, index, count)"; "for company facts the accounting standard". | exact as to the term 'Unit record'; no section number; the field list is not restated and NEW's '9-field' (lines 277, 320) is not tied to it. |
| 99 | "carried forward from Version 3" (for Value as published). | [0.4] (OLD 101) Value as published: "the number as the source gives it. It is never changed." | exact as to the term; no section number. |
| 99 | "carried forward from Version 3" (for Comparable form). | [0.4] (OLD 103) Comparable form: "a form whose number means the same in every jurisdiction and period"; examples "a ratio of two amounts in the same currency and period, a growth rate of one series, a rate in percent per year, a difference of two rates, or a rank or standard score inside a reference group". NEW 277 gives a shorter list of unit-free forms. | exact as to the term; no section number. |
| 99 | "carried forward from Version 3" (for Common unit). | [0.4] (OLD 104) Common unit: "one currency at constant prices of one base year, reached by a recorded chain of conversions". | exact as to the term; NEW 284 describes a conversion chain but does not use the term. |
| 100 | "carried forward unchanged from Version 3" (Terms record). | [0.5] (OLD 109) Terms record: "saving the data; how long; training models on it; what may be published; showing it to an AI tool; the notice to print; the limits on requests". | exact as to the term; no section number. |
| 100 | "carried forward unchanged from Version 3" (Keeping class: keep, keep-private, no-keep). | [0.5] (OLD 110) Meanings: "raw files may stay and may be committed"; "raw files may stay on this computer and are never committed"; "nothing from the source may be saved". NEW names the three classes only. | exact as to the term. |
| 100 | "carried forward unchanged from Version 3" (Allowance). | [0.5] (OLD 111) Allowance: "the number of requests or symbols a source grants per period". | exact as to the term. |
| 106 | "All pre-existing facts measured on 2026-12-07 (Version 3 sections 1.1–1.3)" "are carried forward and will be re-verified with recorded fetch hashes in Stage 0". | [1.1] (OLD 123) Status of the readings: "I am not a lawyer"; first readings "without fetch records". | exact at section level (names 1.1–1.3). Scope check: the sentence says 'facts measured'; this OLD item is a statement of uncertainty. |
| 106 | same sentence | [1.1] (OLD 127) Alpha Vantage row, not in NEW 108: "No clause on saving data, on deleting it, or on training models"; commercial use if the user "is employed by or affiliated with a financial adviser, bank, money manager or broker-dealer"; "daily prices in full length for paid keys only"; "Its values stay out of the repository". | exact at section level. Scope check: the OLD row is a reading of terms, not a measured fact. |
| 106 | same sentence | [1.1] (OLD 127) Alpha Vantage row, further details not in NEW 108: "terms of service, 4 pages, no date on the document"; "for more than 25 years by its documentation"; "dates after 2010-01-01 can be asked for". NEW 108 restates the free key of 25 requests a day, the educational unlimited-key program and non-commercial use. | exact at section level. |
| 106 | same sentence | [1.1] (OLD 128) Tiingo row, not in NEW 109: "showing the data to an AI tool needs a provider that does not train on the user's inputs"; "Exceptions only for accounts from 250 US dollars a month"; "49,617 US and Chinese stocks"; "Power: 110,707 symbols a month, 10,000 requests an hour, 100,000 a day, 40 GB a month". | exact at section level. Scope check: reading of terms and counts from Tiingo's list; OLD 162 says such counts may not be kept. |
| 106 | same sentence | [1.1] (OLD 128) Tiingo row, further details not in NEW 109: "more than 30 years of price history by its pricing page"; "Free: 500 symbols a month, 50 requests an hour, 1,000 a day, 1 GB"; "Fundamentals through the API: not on the free plan, an add-on with a price on request on Power"; "results that cannot give the data back may be kept". NEW 109 restates the Power plan price, the purge on cancellation and the ban on cross-source confirmation. | exact at section level. |
| 106 | same sentence | [1.1] (OLD 129) Yahoo Finance row: "No redistribution; data for information only"; "the student declined that address in the browser pane". NEW 348 restates only the open item. | exact at section level. |
| 106 | same sentence | [1.1] (OLD 130) Google Finance row: "No copying, downloading or storing of its data without prior written consent"; "Out, unless Google consents in writing". NEW names Google nowhere. | exact at section level. |
| 106 | same sentence | [1.1] (OLD 131) PSE EDGE row: "needs the exchange's prior written consent"; "I take the stricter reading"; "whether a script reaches it was not tested". NEW 348 restates only the open item. | exact at section level. |
| 106 | same sentence | [1.1] (OLD 133) Review list for Stage 0: "the quarterly price ranges printed in annual reports filed with the SEC"; "Taiwan, Brazil, Japan and Korea come to mind"; "Finnhub (a key is on hand; its price candles are marked premium)"; "Nasdaq Data Link". NEW 112, 169, 291-292 list Stooq, Finnhub and other exchanges. | exact at section level. Scope check: a list of sources not read, not a fact. |
| 106 | same sentence | [1.2] (OLD 139) Active listing file: "6,080 exchange-traded funds, under six exchange names of the United States; earliest listing date 1962-01-02". NEW 108 restates '~8,501 stocks'. | exact at section level. |
| 106 | same sentence | [1.2] (OLD 140) Delisted file: "2,052 exchange-traded funds"; "earliest delisting date 1997-04-01"; counted "by a program of the earlier variant on 2026-11-25". NEW 108 restates '~7,599 stocks' and '49 delisted before 2010'. | exact at section level. |
| 106 | same sentence | [1.2] (OLD 141) FRED, not in NEW 111: "version 2 returns all observations of all series of one release in pages"; "at most 2 requests a second"; "series owned by third parties need the owner's permission for other than personal use". | exact at section level. |
| 106 | same sentence | [1.2] (OLD 142) SEC data APIs, not in NEW 110: "no key"; "they hold only facts that use a standard taxonomy and apply to the entire filing entity"; "the address of a frame names the unit of measure". | exact at section level. |
| 106 | same sentence | [1.2] (OLD 142) SEC documentation page: "last updated 2025-04-08 by its own line". NEW 110 restates 'tagged XBRL facts begin 2009' and the nightly bulk files. | exact at section level. |
| 106 | same sentence | [1.2] (OLD 143) The attached EDGAR PDF: "APIs for filers only; no data retrieval". Nothing of it is in NEW. | exact at section level. |
| 106 | same sentence | [1.2] (OLD 144) DBnomics, not in NEW: "one address form for all its providers (94, as I noted the count earlier today"; "so Stage 0 measures it anew"; "a series record without observations carries no first or last period". | exact at section level. Scope check: OLD marks the count 94 as not found again. |
| 106 | same sentence | [1.2] (OLD 146) Computer: "Free disk 27 GB of 99 GB"; present "pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, requests, httpx". NEW 113 restates 27 GB and changes the library status (see C). | exact at section level. |
| 106 | same sentence | [1.3] (OLD 150) "SEC at most 10 requests a second with a declared User-Agent"; "tagged schedules (EX-27) in filings of about 1993 to 2001"; "no free machine-readable company fundamentals before 1993"; "long-run research compilations (Jordà-Schularick-Taylor, Global Macro Database, Penn World Table, Ken French library, Goyal-Welch)". | exact at section level; status mismatch: OLD says "not checked in this session" while NEW's heading (line 104) says 'verified facts'. |
| 232 | "carried forward from Version 3 section 7.3 (items 4–7)" (transfer test, balance table, survivor replay, completeness replay, home-vs-listing jurisdiction mapping test). | [7.3] (OLD 291) Item 4, Transfer test: "A whole stratum is held out; the gain found on the rest is compared with the gain in it." | exact (names section and items). |
| 232 | same sentence | [7.3] (OLD 292) Item 5, Balance table: "Very complete companies against the frame on everything the lists show." NEW 205 holds a flag rule only. | exact. |
| 232 | same sentence | [7.3] (OLD 293) Item 6, Replay tests: "Survivor replay: on months from 2010 on, where delisted stocks exist, gains are estimated again after removing companies that later ended"; "Completeness replay: in the very complete stratum, measures are hidden in the pattern of the other strata". | exact. |
| 232 | same sentence | [7.3] (OLD 294) Item 7, Mapping test: "the home economy's measures against the US measures, as two competing mappings". NEW renames it 'home-vs-listing jurisdiction mapping test'. | exact; name and scope differ (see D). |
| 271 | "Carries forward the 16 families from Version 3 section 9". | [9] (OLD 323) Policy and short interest rates: "level, change"; "surprises move prices; short yields among the few lasting predictors"; "FRED; BIS policy rates; cheap". | exact (names section and count). Columns Level, Comparable forms, Said by research, Source and cost are not named. |
| 271 | same sentence | [9] (OLD 324) Long rates and slope: "long minus short"; "priced risk"; "FRED, OECD, IMF; cheap". | exact. |
| 271 | same sentence | [9] (OLD 325) Inflation: "12-month change, surprise proxy"; "priced; negative for surprises"; "FRED, IMF, BIS; cheap". | exact. |
| 271 | same sentence | [9] (OLD 326) Credit spreads: "corporate minus government yield"; "strong for index and cross-section"; "FRED, after the copyright field is read; cheap". | exact. |
| 271 | same sentence | [9] (OLD 327) Private and household credit: "ratio to output; change over 3 to 5 years"; "lower returns and crash risk 1 to 3 years after booms"; "BIS credit files; cheap". | exact. |
| 271 | same sentence | [9] (OLD 328) Government debt to output: "level, change"; "moderate, long horizons"; "FRED, IMF, compilations; cheap". | exact. |
| 271 | same sentence | [9] (OLD 329) Income, consumption, profit share: "real disposable income in ratios, profit share"; "weak in levels, stronger in ratios"; "FRED; cheap". | exact. |
| 271 | same sentence | [9] (OLD 330) Output and labour: "real growth, industrial production, unemployment"; "weak in levels: the negative control"; "FRED; cheap". | exact. |
| 271 | same sentence | [9] (OLD 331) Housing, trade, money, exchange rates: "starts, balance to output, growth of aggregates, rates"; "some releases move prices"; "FRED, BIS; cheap". | exact. |
| 271 | same sentence | [9] (OLD 332) Size and valuation: "size rank; book equity and earnings against market value"; "strong in the cross-section"; "SEC facts and entries; medium". | exact. |
| 271 | same sentence | [9] (OLD 333) Profitability: "margins; income and cash from operations against assets"; "strong in the cross-section"; "SEC; medium". | exact. |
| 271 | same sentence | [9] (OLD 334) Investment: "capital expenditure and research spending against assets; asset growth"; "strong in the cross-section"; "SEC; medium". | exact. |
| 271 | same sentence | [9] (OLD 335) Debt: "debt against assets, interest cover"; "conditional"; "SEC; medium". NEW names it 'corporate debt'. | exact; name differs. |
| 271 | same sentence | [9] (OLD 336) Shares issued and payouts: "change in shares, payouts against income"; "strong in the cross-section"; "SEC; medium". | exact. |
| 271 | same sentence | [9] (OLD 337) Off-balance-sheet items, revenue by region: "commitments, leases and guarantees against assets; shares of revenue by region"; "unknown to me"; "filings' detailed data; expensive, probe first". | exact. |
| 271 | same sentence | [9] (OLD 338) Past price range: "last months' range and its change"; "the positive control"; "the entries; free". NEW names it 'lagged price envelope/volatility [positive control]'. | exact; name differs. |
| 299 | "Preserves Version 3 section 12 verbatim in spirit" | [12] (OLD 395-398) Item 2, reproduction by keeping class: "the raw file stays, with its hash"; clone-side steps "fetches the files with their own key and compares row counts and hashes with the index"; "No source of this class is planned." | exact as to section; vague as to extent ('in spirit' leaves open which wording stays). |
| 299 | same sentence | [12] (OLD 399) Item 3: "Nothing depends on the order of a set, a dictionary or a folder."; "Clock times are never part of compared content."; "One seed text per run". | vague, as in the first row for this sentence. |
| 299 | same sentence | [12] (OLD 400) Item 4: "the comparison uses a stated tolerance, and the run record shows which versions differ". | vague, as in the first row for this sentence. |
| 299 | same sentence | [12] (OLD 401) Item 5: "A difference is a warning with a report; it never blocks a run." | vague, as in the first row for this sentence. |
| 299 | same sentence | [12] (OLD 402) Item 6, sources that revise their data: "the processed table keeps the date of the fetch"; "A new fetch reproduces a number only up to the revisions, and the report says which." NEW 299 says 'reports upstream data revisions transparently', which restates the last part only. | vague, as in the first row for this sentence. |
| 299 | same sentence | [12] (OLD 403) Item 7: "Thresholds, the list of opposite specifications, the strata rule and the split rule are written to a parameters file and logged before the numbers they judge are computed"; "the run record holds the hash of that file". NEW 299 lists parameters_hash in the run manifest and NEW 143 says 'pre-registered parameters file + hash'; neither lists what goes into the file. | vague, as in the first row for this sentence. |
| 348 | "(same open items from Version 3 section 17)" | [17] (OLD 454) Alpha Vantage: "employment by or affiliation with a financial adviser, bank, money manager or broker-dealer is one of them"; "I can draft that message; sending it is the student's." | exact (names section 17). |
| 348 | same sentence | [17] (OLD 455) PSE EDGE: "I can draft the request." | exact. |
| 348 | same sentence | [17] (OLD 456) Yahoo Finance: "its main terms are unread because the address was declined"; "or leave Yahoo out". | exact. |
| 348 | same sentence | [17] (OLD 457) Earlier variant's files: "By their column names they hold no price values; I read column names of 70 of 94 tables, not their rows." | exact. |

---

## C. Changed (present in both; the content differs)

Each row starts the OLD cell with the OLD section code in square brackets. A row that spans several OLD sections names each code, separated by semicolons, and counts once in each of them in the closing table. A cell shows a shortened wording; a piece in straight double quotes is exact. No row says which wording is right.

| OLD line | OLD wording (shortened) | NEW line | NEW wording (shortened) |
| :- | :- | :- | :- |
| 3 | [Header] "Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-07"; "It replaces the second version of the same day." | 3 | "Written by the AI (Gemini 4 Neon in Antigravity; no subagent) on 2026-12-10"; "It supersedes" the third version "upon approval"; the approved third version "remains untouched beside this file". |
| 22 | [0.1] Entry: "one record of one stock for one month, holding that month's highest and lowest price". | 29 | Entry: "one record of one stock for one completed calendar month, holding split-adjusted and raw open, high, low, close, volume, split_factor, dividend_amount" plus an anchor price and target status flags. |
| 23 | [0.1] Window: "1946-01 to 2025-12 (960 months; the student's cap)". | 30 | Window: "1946-01 to 2026-11 (971 completed calendar months as of 2026-12-10; advancing to 2026-12 = 972 months after 2026-12-31)". |
| 24 | [0.1] "a company-level measure has one value per company and period". | 40 | "a company-level measure has one value per canonical company and period". |
| 26 | [0.1] Company: "all stocks and symbols of one issuer". | 42 | Company: "one canonical business entity uniting all of its stocks, share classes, ADRs, dual listings, and renamed/delisted tickers, resolved in Stage 1 before any split". |
| 27 | [0.1] Frame: "every stock row of the price source's lists". | 43 | "every deduplicated company listed on the price sources that pass Stage 0 terms-of-use review"; US-only results are "labeled as the US-Exchange Sub-Frame". |
| 28 | [0.1] Stratum: a group of the frame defined from list data and availability counts (0.2). Cell: "one measure family in one stratum and period". | 44 | Stratum: "via a deterministic collapsing hierarchy (section 5)". Cell: "one measure family in one stratum, tier, and horizon". |
| 29 | [0.1] Gate: "a point where work stops, numbers are shown, and the student decides". | 45 | Gate: "a point where automated work stops, verified numbers are shown, and the student decides". |
| 33 | [0.2] Split rule: "the program, with a recorded seed, that puts companies on sides at random inside strata". | 51 | "ID-hashed deterministic random keys computed once from (master_seed, company_id)"; side "stratified inside strata". |
| 37 | [0.2] Bookkeeping read: reading files "to give them identifiers, to count, sort and index them, and to check their form (complete, readable, no duplicate, dates in order, unit present, hash equal)". | 70 | Bookkeeping reads: "downloading, formatting into entries, hashing, schema checks, count/index verification"; permitted on locked companies "using the exact same frozen program and parameters". |
| 39 | [0.2] The rule in one sentence: "no value of a company is analysed unless that company is on the training side for good." | 67 | "no value of a locked_test_company, and no value inside a closed future time block, is ever analysed until the student's explicit order opens that quadrant in opening_ledger.tsv for frozen models." |
| 43-51 | [0.2] Table of seven actions with the columns 'Before the split rule is fixed', 'Training side, after' and 'Test side, after'. | 49-71 | The phases are not tabulated: the metadata files are built "before any price value is read" (49); the rule at 67; bookkeeping reads at 70; views at 57-62. |
| 47 | [0.2] Analyse values on the training side: "it may guide the strata, the allocation and the folds of the random draws". | 44, 51 | Strata "defined strictly from list data and availability counts" (44); folds by key: "train_cv_fold (1..K, for train_company only)" (51). |
| 48 | [0.2] Choose or change measures, thresholds, models: "allowed, and logged"; "never from anything seen on the test side". | 64, 143 | "new_to_development (companies and months excluded from feature selection and model design)" (64); "pre-registered parameters file + hash" (143). |
| 49, 366 | [0.2;10] Constants: "allowed, then frozen" and "applied unchanged, never fitted"; "Inputs are standardised with constants fitted on the training side". | 70 | Constants "fitted strictly inside active Quadrant 1" (train_company and sell month on or before the cutoff) and "applied unchanged elsewhere". |
| 51 | [0.2] Score models: "once, at the student's order, after model, parameters and guess are fixed". | 177 | The final step "requires explicit typed student order", opens locked quadrants once, "scoring all frozen models across pre-registered Option 1 views" for both Q1 regimes. |
| 57, 105 | [0.2;0.4] Reference group: "takes training-side companies as its reference group"; "always training-side companies". | 99 | "Reference group (always active Quadrant 1 training companies)". |
| 66 | [0.3] Score: the form is open: "Which function of the month's highest and lowest price is predicted is part of the student's probability model (Gate 1)". | 33, 75 | The form is fixed: "unit-free buy-to-sell relative price envelope (log(L_{t+h} / P_t), log(H_{t+h} / P_t))" (33); Score is "log10 of the probability density the model assigns to the observed target envelope (on observed_full_month entries only)" (75). |
| 67 | [0.3] Gain: score of a model with the family minus the same model without it, "on entries of companies that neither model was fitted on"; "its unit is score per entry". | 77 | "raw Gain is the Score of a model with a measure family minus the Score of the same baseline model without it on held-out entries"; "all cross-stratum pooling and priority rankings use excess gain, never raw gain". |
| 69 | [0.3] Spread between companies: "the standard deviation of the per-company gains". | 78 | "standard deviation of per-company gains (for fixed observed months)" next to an across-time-block spread, both "reported for both economy-level and company-level families". |
| 73 | [0.3] Reassigned placebo answers: "what does the company's own value add beyond what is common to all?" | 80 | It "tests what a company's own values add beyond the monthly stratum average". |
| 74 | [0.3] Simulated placebo: a generator "independent of all data" with "the same missing months as the real series". | 82 | "seeded random series matching the real family's persistence, cross-series correlation, and missingness pattern". |
| 78 | [0.3] Smallest gain worth collecting: "a number in score per entry that the student sets before any family is scored (3.4)". | 84 | "set by the student at Gate 1 before viewing any price values (options in 3.4)". |
| 79 | [0.3] Probability worth collecting: "the probability that a family's gain exceeds the placebo centre by more than the smallest gain worth collecting". | 160 | The term is not defined in 0.3; the funding bar is written "P(excess_gain > delta_min) >= max(0.50, cost_share_tier)". |
| 83-89, 117, 184 | [0.3;Context;3.1] Three verdicts: "three verdicts instead of two"; "Three verdicts, not two (0.3)". Only the verdict 'no gain worth collecting' sets a family aside (OLD 184). | 86-95, 140, 239 | "Four mutually exclusive verdicts (0.3)" (140). 'Gain shown, too small to collect' is also "set aside in register with exact effect range (not funded from main budget)" (93). Two classes: "Set aside (too small) or Set aside (no gain worth collecting)" (239). |
| 87-88 | [0.3] 'gain shown' needs the estimated gain above the noise floor and a pass of the false-discovery control; 'no gain worth collecting' needs "The upper end of the 90% range is below the placebo centre plus the smallest gain worth collecting" and no other condition. | 88, 94 | "Let shown = (estimated_gain > noise_floor) AND (passes 10% BH FDR at this gate) and below_min = (upper_90_bound < placebo_centre + delta_min)." 'No gain worth collecting' needs shown False and below_min True. |
| 127 | [1.1] Alpha Vantage: "daily prices in full length for paid keys only". | 291 | Stage 0 tests "whether daily full history requires an educational/paid key". |
| 139-140 | [1.2] Listing files, exact counts: 8,501 stocks and 6,080 exchange-traded funds active; 7,599 stocks and 2,052 exchange-traded funds delisted; "49 of the stocks were delisted before 2010". | 108 | "Active listing ~8,501 stocks, delisted ~7,599 stocks"; "only 49 delisted before 2010". Exchange-traded funds are not named. |
| 145 | [1.2] "Answered a plain script: DBnomics, World Bank, IMF (api.imf.org), OECD, BIS bulk files, Eurostat, ECB, BLS, US Treasury, GLEIF"; set and unit: "one request each". | 111 | "Macro APIs answering plain scripts (2026-12-07)": "DBnomics, World Bank, IMF, OECD, BIS bulk files, Eurostat, ECB, BLS, US Treasury, GLEIF". NEW 111 also lists FRED v2 first (OLD gives FRED a row of its own, OLD 141); it has neither the IMF address 'api.imf.org' nor the unit 'one request each'. |
| 146 | [1.2] Libraries in Python 3.14.10: "Absent: pyarrow, duckdb, openpyxl, xlrd, lxml, pyreadstat". | 113 | "pyarrow and duckdb authorized for installation into the project venv once logged with version and source (entry 52)"; also names a system Python 3.10.12. |
| 154 | [1.4] "entries can exist for about the last 25 years: roughly 312 of the window's 960 months if they begin in 2000". | 335 | "equity price history spans whatever verified permitted sources cover", 2000 to 2026 and later for Alpha Vantage US, plus each permitted non-US exchange. |
| 155, 444 | [1.4;16] The frame is "about 16,100 stock rows, all on US exchanges"; "other jurisdictions enter through home economies and through economy measures, until another source passes the review". | 43, 112 | Frame spans US exchanges and permitted non-US exchanges; "Permitted non-US advanced-economy stock exchanges (new in Version 4, student decision of 2026-12-10)". |
| 156 | [1.4] "49 of the 7,599 delisted stocks (0.6%) ended before 2010". | 108 | "only 49 delisted before 2010", with no percentage. |
| 166 | [2] "Split by company, stratified at random". | 124 | "Option 1 Master Company Index + Calendar Table + Multi-Split Manifest + Opening Ledger" with two Quadrant-1 regimes; the split is by company and by time. |
| 166 | [2] "Missing values stay missing with a flag". | 123 | "explicit two-reason missingness/incalculable flags, zero default imputation, and downstream model-specific preprocessing hooks". |
| 166 | [2] "A measure is mapped to every month its period covers, whatever its publication date (cell 44)". | 32-33 | Tier 1: "every measure whose validity period covers month t is attached to month t". Tier 2: "inputs for buy month t are restricted to measures whose validity period ends on or before month t". |
| 166 | [2] "The time between predictions is one month to five years (cell 37)". | 33 | Tier 2 "h in {1, 12, 36, 60} months, spanning 1 month to 5 years"; Tier 1 is h = 0. |
| 172, 424 | [2;13] Libraries: "Each install is named beforehand with package, version and source, goes into the project's Python environment only, and is logged"; "installed only when a module needs it". | 113 | Two libraries are named: "pyarrow and duckdb authorized for installation into the project venv once logged with version and source (entry 52)". |
| 181 | [3.1] Rule 1: work is cut where the cost of the next step jumps; "A gate stands before each jump." | 137 | "Gate 1 after list/entity/measure censuses; Gate 2 after Batch 1; Gate 3 after scale-up/widening; final single opening of locked test set". |
| 182 | [3.1] Rule 2: "Every unknown is a range, not a number." | 138 | "Every unknown is a calibrated range, not a point", with 1D Grid-Bayes intervals for unsampled strata. |
| 186 | [3.1] Rule 6: "A fixed share of every batch works against the current belief (section 8)." | 142 | "Dedicated exploration share against initial completeness skew (section 8), separated cleanly between symbol-collection exploration and specification exploration". |
| 187 | [3.1] Rule 7 guards include "a family found in one set of companies is confirmed on other companies before expensive collection; everything tried is counted". | 143 | "pre-registered parameters file + hash; 2,200 uniform placebos; out-of-time validation + placebo-set subtraction"; the two quoted OLD guards are not in this bullet (see lines 157, 160). |
| 203, 250 | [3.3;4] Gate 3 "stands after each further batch"; Stage 5: "Gate 3: forecasts against findings, then widen or stop". | 137, 176 | "Gate 3 after scale-up/widening"; Stage 5 and Gate 3 are one row: "widen or freeze all candidate models and record final guesses before opening locked test quadrants". |
| 208 | [3.4] "Every value is a proposal until the student sets it. Those that depend on measured spreads are computed after the first batch and shown first." | 147 | "Every threshold below is a proposal until the student locks it at Gate 1". |
| 212 | [3.4] Very complete: "SEC reporters on US exchanges with the anchor items present in at least 90% of fiscal years". | 151 | "Filers with anchor items present in at least 90% of fiscal years"; "Missingness across filing items is correlated (not independent 0.9^10), and models use missingness flags rather than complete-case deletion". |
| 213 | [3.4] "With 30 companies a gain of 0.45 spreads between companies is found with probability 0.78 (one-sided test at 5%)". | 152 | "Single-test 5% observed-month power = 0.78 at 0.45 spreads between companies (n = 30)"; "30 companies (counted in canonical company_ids, NOT ticker symbols)". |
| 214, 260 | [3.4;5] First batch: "750 symbols: 220 for the very complete stratum, 12 strata of 30, 5 probes of 30, 20 for repeats". | 153 | "~200 companies very complete + 12 other strata of 30 companies + 5 exploration probes of 30 companies + 20 companies reserved for cross-source accuracy checks". |
| 215, 311 | [3.4;8] Exploration share: "20% of each batch's symbols and at most 20% of the analysis tasks". | 154, 263 | "20% of each batch's company collection budget (floor 10% while any stratum has < 30 companies), plus a separate 20% analysis budget for specification/horizon exploration"; "20% of local analysis compute, zero extra API calls". |
| 217 | [3.4] Placebo copies: "at least 200 per family and stratum; 2,000 more for a family whose gain is above all 200". | 156 | "2,200 uniform per family, stratum, and horizon (or exact-conservative two-step 200 + 2,000 triggered when X1 <= 10 if CPU-bound)". |
| 219 | [3.4] "False discoveries over all tests of a gate". | 157 | "10% Benjamini-Hochberg across all (family, stratum, horizon) tests at a gate". |
| 221 | [3.4] Funding bar: "0.75 for a cell under 1% of the stage's budget, 0.90 up to 10%, 0.95 above, with confirmation on other companies". | 160 | "explicit proposal 0.60 (< 1% budget)"; "0.90 (> 10%, requiring held-out confirmation)"; the rule is "max(0.50, cost_share_tier)". |
| 222 | [3.4] "effective number of companies after weighting at least 30". | 161 | "n_eff = (sum w)^2 / sum w^2 >= 30, AND every included exchange sub-frame meets its minimum". |
| 223 | [3.4] "standardized difference above 0.1 between very complete companies and the frame". | 205 | "balance table (standardized difference > 0.1 flag) comparing very_complete companies against each sub-frame". |
| 224 | [3.4] My forecasts: "the 50% and 90% ranges should hold about 50% and 90% of the gains found later". | 76 | Calibration: "a model's predicted 50% and 90% intervals should contain about 50% and 90% of held-out outcomes". |
| 243 | [4] Stage 0: "The review of price sources with records". | 169 | "recorded terms-of-use + feasibility reviews for US sources" and for permitted non-US exchanges (London, Taiwan, Japan, China, Hong Kong, South Korea). |
| 244 | [4] Stage 1: "Alpha Vantage's two listing files (2 requests with the student's key, saved)"; "The join of symbols to SEC companies." | 170 | "Fetch listing files (active + delisted) from every Stage 0 approved price source"; "Run OpenFIGI + GLEIF + SEC CIK + exchange ID entity resolution FIRST". |
| 245 | [4] Stage 2: "FRED releases in bulk; DBnomics lists and values for other jurisdictions and zones; BIS bulk files; long-run compilations". | 171 | "Fetch macro releases (FRED v2, DBnomics, BIS, IMF, World Bank, OECD, Eurostat, ECB, BLS, BEA)". |
| 246 | [4] Gate 1, the student decides: "the question in final wording; the price source; the split (0.2)"; "the baseline story, the predicted form of the price range, and the horizons"; "the thresholds of 3.4". Ten items in all. | 172 | "Student locks: final wording if any edits remain, approved price source(s) per jurisdiction, primary locked-test view under Option 1, daily vs. monthly preference, Gate 1 thresholds of section 3.2, baseline probability model (its story and parameters), and guess before looking". Seven items. |
| 246 | [4] Gate 1 shows: the price-source review; the frame by stratum; the survivorship gauge; "cost of each candidate in requests, bytes and days". | 172 | "Show Stage 0–2 reports (terms records, global vs. US sub-frame strata sizes, multi-symbol/company counts, survivorship gauge, measure coverage by decade/jurisdiction, exact costs)". |
| 247 | [4] Stage 3: "The designed sample of section 5: monthly prices, company facts, alignment into entries; then the tests of section 7". | 173 | "Fetch prices, splits, dividends, share counts/ADR ratios, and company fundamentals for Batch 1 training companies only"; tests "strictly inside Q1_pre_covid (<= 2018-12) first". |
| 248 | [4] Gate 2: "Verdicts per family and stratum; the classes of 7.4; the selection of 7.5; forecasts for what is not sampled yet". | 174 | Adds calibration and "Q1_pre_covid diagnostics"; the student "funds Stage 4 cells, sets next allocation, and decides whether to open" the 2019 to 2022 block. |
| 249, 262 | [4;5] Stage 4: "the test-side sample downloaded and checked as bookkeeping"; "The test side gets a sample by the same design". | 175 | The locked companies are downloaded "strictly as bookkeeping reads (hash/schema/completeness checks only; zero value analysis)"; no sample or design is named for the locked side. |
| 252 | [4] Alpha Vantage: "Those two requests with the student's key are made only after the student has said that the commercial-use criteria of its terms do not apply to them". | 291 | "Alpha Vantage remains provisional for US listings (subject to student confirming non-commercial status". The lines say nothing on which requests wait for it. |
| 258 | [5] Strata: seven attributes, among them "home economy group" and "SEC reporter with tagged facts or not". | 183-190 | "Deterministic 7-dimension collapsing rule" with six listed levels; "a stratum is subdivided along the next attribute only if every resulting child stratum has at least MIN_STRATUM_POPULATION = 60 companies". |
| 258 | [5] The full list of seven attributes: "exchange; active or delisted; period of listing (before 2000, 2000 to 2009, 2010 on); SEC reporter with tagged facts or not; domestic or foreign filer; home economy group; size class as the SEC files it". | 184-189 | "jurisdiction_exchange_group (US exchanges vs. each permitted non-US exchange group: UK/LSE, Japan/JPX, Taiwan/TWSE, Hong Kong/HKEX, China/SSE-SZSE, South Korea/KRX, other foreign ADRs)"; "reporting_completeness_class (very_complete vs. partial_or_non_tagged)"; "active_or_delisted (active vs. delisted)"; "listing_era (pre_2000, 2000_2009, 2010_onward)"; "domestic_or_foreign_filer"; "size_class (SEC filer size / exchange market-cap tier from list data where available)". NEW has no attribute named home economy. |
| 261 | [5] Later batches: "symbols go to strata in proportion to stratum size times measured spread, divided by the square root of the cost per company, with the minimum of 30 kept". | 192-194 | "proportionally to N_h^alpha * S_h / sqrt(c_h) with alpha = 0.5"; "subject to a hard floor of 30 companies per stratum". |
| 266 | [6] "Counted on training-side entries inside the window unless said otherwise." | 200 | "Computed strictly on active Quadrant-1 training entries unless marked as bookkeeping". |
| 268 | [6] Completeness: "months covered per measure and jurisdiction or company (of 960)"; "entries and usable measures by start year". | 202 | "months covered (of 971 through 2026-11)"; "joint completeness by start decade"; separate rates of the missingness and incalculable flags. |
| 269 | [6] Accuracy: "share of values that agree between two sources, shown first as the distribution of relative differences". | 203 | "cross-source relative-difference distribution (only where both sources' terms allow comparison), split/dividend continuity checks". |
| 271 | [6] Skew: "share of the frame's stock-months covered by evidence (strata with at least 30 sampled companies)". | 205 | "share of global frame and each exchange sub-frame covered by strata with >= 30 companies". |
| 272 | [6] Value: "per stratum and weighted to the frame; the spread between strata; the range for a stratum not yet sampled". | 206 | "excess gain (above placebo centre), 2,200-placebo noise floor, BH-adjusted p-value"; no 'spread between strata' item is listed. |
| 273 | [6] Cost: "tokens (from the application's usage report where it gives them, else marked unknown)". | 207 | "compute runtime, and AI tokens where reported". |
| 278 | [7.1] Permission: "the terms record allows saving, modelling and the planned publication of results". | 215 | "verified terms record allows saving (keep or keep-private), probabilistic modelling, and planned reporting". |
| 279 | [7.1] Accuracy: "identities and units pass; the period of validity is known for every value". | 216 | "passes unit/split/accounting checks (section 10); exact period validity recorded for every value". |
| 282 | [7.2] "Gain per company on held-out training-side folds". | 220-221 | Tier 2: "expanding-window walk-forward folds across held-out Quadrant-1 companies". Tier 1: "evaluated both by held-out companies" and "by purged time-blocks inside Quadrant 1". |
| 283 | [7.2] "Last month's price range as a measure for next month's range is the positive control". | 143, 220 | "Positive control: lagged realized return volatility / prior price envelope predicting next envelope width & uncertainty" (220); Tier 1 and Tier 2 have different controls: "positive control (past price return/envelope volatility for Tier 1 and lagged volatility/momentum for Tier 2)" (143). |
| 284 | [7.2] "the gain from the missing-value flag alone". | 223 | "test Score gain of the missingness flags alone (missing_historical vs. missing_not_yet_released_at_fetch_date)". |
| 285 | [7.2] "The matched placebo measures this instead of arguing about it."; validation by company or by blocks of time: "The choice is the student's at Gate 1." | 12, 220-221 | "compare multi-family sets out-of-time (Tier 2) and with placebo-set subtraction (Tier 1)"; Tier 2 uses walk-forward folds, Tier 1 uses both companies and time-blocks. |
| 288 | [7.3] "Every frame-wide number uses the draw weights; the unweighted number stands beside it." | 227 | "Horvitz-Thompson draw weights reported beside unweighted numbers (per exchange sub-frame and globally)". |
| 289 | [7.3] "Each stratum's true gain is taken as drawn from a common distribution with a mean and a spread between strata". | 228 | "subtract each stratum's own placebo centre FIRST", then pool the excess gains across strata. |
| 290 | [7.3] Range for a stratum not sampled: "It uses the spread between strata as well as the spread of the mean." | 229-231 | "1D Grid-Bayes posterior predictive 90% range for unsampled strata (replaces fragile fixed multiplier)". |
| 297 | [7.4] General: "gain shown in the very complete stratum and frame-wide, no change of sign between strata". | 236 | "gain shown & worth collecting in very_complete and frame-wide (n_eff >= 30), consistent sign across strata, explicitly tagged with which exchange sub-frames are covered". |
| 298 | [7.4] Local: "gain shown only in the very complete stratum; elsewhere cannot tell". | 237 | "gain shown & worth collecting only in very_complete (or one jurisdiction)". |
| 299 | [7.4] Mixed: "The family stays and enters with the stratum as a second input." | 238 | "retained with stratum/jurisdiction interaction". |
| 300 | [7.4] Set aside: "no gain worth collecting, everywhere". | 239 | "Set aside (too small) or Set aside (no gain worth collecting)", both "recorded in register (section 8)". |
| 305 | [7.5] "rows_equal_to_best.py methods --around difference --level 0.5", an existing program call. | 251 | "either add a clean --around paired mode (tested alongside existing tests)"; or "format the methods table with best row strictly (0, 0), deterministic tie-breaking, and patched decimal preservation". |
| 306 | [7.5] Budget: "the rest in order of pooled gain times frame entries covered, per unit of cost". | 254 | "allocate main-budget companies using the multi-stratum compromise rule (N_h^0.5 * S_h / sqrt(c_h), floor 30/stratum) rather than longevity-weighted entries / cost". |
| 307 | [7.5] Stop: "widening ends when the best remaining cell is equal to no gain under the student's bound, or a budget ends". | 255 | "Stop widening when no eligible cell remains above delta_min or budget ends". |
| 312 | [8] What is explored, "by rule and in this order": "(1) strata with fewer than 30 companies; (2) cells ranked by the upper end of their range instead of the middle"; (3) opposite specification, (4) negative controls, (5) probes of 30. One list of five. | 262-263 | Two budgets. Company-collection exploration is "allocated in order to (a) under-sampled strata" and cells by upper 90% range, then feasibility probes (262). Specification exploration covers "remaining horizons (60m where covered)" and other specifications (263). |
| 314 | [8] Register: "the condition for re-entry (a new stratum, period or source)"; "Its count feeds the control of false discoveries." | 264 | "re-entry triggers (new exchange/jurisdiction, new horizon, or new source)"; "All re-entries count toward BH FDR." |
| 315 | [8] Yield: "After two gates without a changed decision the share falls to 10%". | 265 | "exploration share steps down from 20% to 10% only after two consecutive value-based gates (Gate 2 and Gate 3+)". |
| 346 | [10] "Conversions are derived columns with the recipe beside them; nothing is overwritten." | 284 | "recording FX source, rate, date, and deflator ID in series_metadata.parquet". |
| 347 | [10] Rule 2: "So is a growth rate, a rate in percent per year, a difference of rates, and a rank inside a reference group."; a ratio is "free of currency, scale and, nearly, of inflation", with the examples "a margin, debt against assets, credit against output". | 277 | "Comparable unit-free forms (ratios in the same currency/period, growth rates, rates in %/year, spreads, cross-sectional ranks fitted on active Q1) are preferred over monetary conversions." NEW has 'spreads' where OLD has 'a difference of rates', and 'cross-sectional ranks fitted on active Q1' where OLD has 'a rank inside a reference group'; it gives none of OLD's examples and does not say 'free of inflation'. |
| 348 | [10] "Convert only where an amount must stay an amount (size)". | 284 | Adds "PPP FX (World Bank / Penn World Table constant international dollars) for cross-jurisdiction real macro quantities (GDP per capita, real disposable income)"; deflator "US CPI-U (fixed base year, e.g., 2015 = 100)". |
| 354 | [10] Scale: "jumps by a factor of 1,000 or 1,000,000 inside a series are flagged". | 283 | "planted 1,000x scale-jump detector". |
| 356 | [10] Period length: "the quarters of a year must sum to the year". | 283 | "Apply the Q1+Q2+Q3+Q4 = FY sum check only when all four standalone quarters are reported". |
| 361 | [10] Definitions: "gains per stratum, the completeness replay and the mapping test of 7.3"; "US, international and Chinese accounting standards". | 285 | "test cross-standard differences via per-stratum gains and mapping tests (7.3)"; flags GAAP, IFRS, Chinese, Japanese and Korean standards. |
| 362 | [10] Splits: "months with a split inside are flagged"; check: "the ratio of adjusted to unadjusted close must be steady inside a month". | 281 | "Read explicit split events (SPLITS endpoint / exchange corporate actions / daily OHLCV adjustment factors)"; "Never rely on intra-month adj_close / close checks on monthly-only bars." |
| 364 | [10] The predicted quantity is "a form free of units, for example the log of highest over lowest price"; which form is the student's model decision. | 7 | "Replaced the volatility-only log(high/low) example with unit-free buy-to-sell relative price envelopes". |
| 374 | [11.1] "the only candidate whose terms allow saving and modelling for personal research is Alpha Vantage". | 291 | "Finnhub, Stooq, SEC historical filing tables, and Tiingo Power (fallback only, keep-private with mandatory purge on cancellation) are evaluated with recorded terms in Stage 0". |
| 387 | [11.2] "With an unlimited key the design of section 5 stays and its sizes change". | 153 | "Larger allowance (verified Alpha Vantage educational key or open non-US exchange bulk files) scales batch sizes directly without changing the stratified design (section 11)". |
| 394 | [12] Run record: "the command and its parameters, the seed text, the git commit of the programs, the versions of Python and of every library, and the hash of every input file". | 299 | "recorded run manifest (command, parameters_hash, seed, git_commit, python_and_library_versions, input_file_hashes)". |
| 401 | [12] "run_data_pipeline.py --replay <run record>". | 299 | "run_data_pipeline.py --segments replay --run-record <path> verifies reproducibility and reports upstream data revisions transparently". |
| 409 | [13] "stages/ (key check, plan, census, draw, fetch, process, align, verify, replay, catalog)"; OpenFIGI "at Stage 3". | 314-315 | "segments/: isolated runnable segment implementations covering both collection"; "openfigi_gleif (built in Stage 1, not Stage 3!)". |
| 409 | [13] core/: "repository root found at run time, registry, download index, bounded and paced fetch, keys, sides, units, retention, periods, table writers, budgets, seeded streams, run records". | 313 | "repo-root discovery, source registry & terms enforcement, download index, bounded chunked/paced fetcher, Secrets/ reader (never printed/logged)"; units, retention, periods and budgets are not named. |
| 410 | [13] Data analysis: "coverage, agreement, skew, units, value tests with the placebo builders, replay tests, the register of what was set aside". | 317 | "coverage, skew, accuracy, Tier 1 & Tier 2 value tests, 2,200-placebo builders, 1D Grid-Bayes pooling, calibration diagnostics, replay tests, set-aside register, and locked-test final scorer". |
| 413 | [13] "process into long tables (source, series, kind and code of the entity, period start and end, value as published, the unit record, publication date if stated, status flag)". | 321 | "compact canonical long table (source, series_id, entity_id, period_start, period_end, value_as_published, publication_date, missing_reason, incalculable_reason, fetch_date)"; the unit record is stored apart (320). |
| 413 | [13] "One module runs alone with --sources, or all run end to end". | 308 | "or end-to-end (--segments all-stage-N)"; isolation is by segment. |
| 418, 469 | [13;18] "Programs that analyse values load through one reader that returns training-side companies only"; "The side reader refuses a test-side company". | 359 | "the active Quadrant-1 loader refuses any locked_test_company ID, any sell_month > T_cut, and any future-looking list feature". |
| 436 | [15] "Reasoning and the steering of the stages: the main conversation". | 333 | "pipeline code, tests, and verification gates have zero dependency on assistant-specific .claude/ hooks or model-specific subagent files"; the delegation rule file "continues to govern helper delegation within Claude Code sessions". |
| 458 | [17] "At Gate 1: the decisions listed in section 4." | 349 | "At Gate 1 (before reading any price values): thresholds of section 3.2, baseline probability model (its story and parameters), and guess before looking". |
| 462 | [18] "Tests of every module pass under Python 3.14.10 (-I -B) and, for standard-library modules, under 3.10.12". | 355 | "under both Python 3.10+ and 3.14 (-B)". |
| 463 | [18] "a second run of a finished stage fetches nothing new". | 358 | "running any segment twice without --overwrite retains the existing file untouched". |
| 464 | [18] "Each number of section 1.2 is reproduced by the census stage with a line in the download index." | 106 | "will be re-verified with recorded fetch hashes in Stage 0". |
| 466 | [18] "the wider range holds a new stratum in about 90% of cases". | 361 | "1D Grid-Bayes 90% unsampled-stratum interval does not collapse at small tau under unequal SEs". |
| 470 | [18] "rows_equal_to_best.py methods gives the hand-computed answer on a small made-up table of sets". | 361 | "rows_equal_to_best.py handles paired differences, ties, and full decimals cleanly". |
| 473 | [18] "staged files scanned for keys, addresses and the home path". | 363 | "pre-commit scan for keys, home paths, and emails". |
| 477 | [19] Record tools/student_messages.py "gets a small change with tests, so that it also sees words the student gives when a plan is returned and answers typed into a question dialog". | 332 | "can optionally be generalized with tests to parse both Claude Code and Antigravity transcripts". |
| 479-480 | [19] Steps 3 and 4: Stage 0 with the brief to program-writer; "Key check; the census runs of Stages 1 and 2." | 370-372 | Steps 2 to 4: build the pipeline and tests; run Stage 0 review; run Stage 1 and Stage 2, "touching zero price values". |

---

## D. Dangling or unclear in NEW (checked inside NEW; nothing is settled)

### D1. References in NEW to section numbers that NEW itself lacks

NEW has these section numbers: 0.1 to 0.3 and a joint heading "0.4 Unit words & 0.5 Source words" (NEW 97); 1; 2; 3.1 and 3.2; 4 to 6; 7.1 to 7.5; 8 to 13; "14–16" as one heading (NEW 330); 17 to 19. A scan of NEW for "section N", "(N)" and "in N" found these references that do not resolve inside NEW. References that resolve (for example 0.1, 0.3, 7.3, 7.5, 10, 13, 18 at NEW lines 7 to 19) are not listed.

| NEW line | The reference | Why |
| :- | :- | :- |
| 15 | "Power & sample-size honesty (3.4, 11.2)": the number 3.4 | NEW has the sections 3.1 and 3.2 only (NEW 135, 145). The number 3.4 is that of OLD's heading "Thresholds and where each number comes from" (OLD 206). The matching content stands in NEW's section 3.2 (NEW 152). |
| 15 | "Power & sample-size honesty (3.4, 11.2)": the number 11.2 | NEW's section 11 has no subsections (NEW 289-293). The number 11.2 is that of OLD's heading "What a larger allowance changes, by stage" (OLD 376). |
| 16 | "Placebo copies (3.4)" | Same as the first row: NEW has no section 3.4 (NEW 135, 145). The content stands in NEW 156 and NEW 83. |
| 84 | "options in 3.4" | NEW has no section 3.4 (NEW 135, 145). The options for delta_min stand in NEW 159. |
| 153 | "scales batch sizes directly without changing the stratified design (section 11)" | NEW's section 11 exists (NEW 289) but holds price sources, non-US exchanges and granularity (NEW 291-293); it has nothing on how a larger allowance scales batch sizes. OLD's 11.2 has the table that does (OLD 378-383). |
| 106 | "Version 3 sections 1.1–1.3" | NEW lines 99, 100, 106, 232, 271, 299 and 348 point into Version 3 by section number. NEW has no sections 1.1 to 1.3 (its section 1 has no subsections: NEW 104). Such pointers resolve only while OLD stays available. NEW line 3 says OLD "remains untouched beside this file" and also that NEW "supersedes" it (NEW 3). |

### D2. Terms used in NEW without a definition in NEW

| NEW line | The term | Why |
| :- | :- | :- |
| 16 | "the X1 == 0 trigger"; "X1 <= 10" | X1 is not defined in NEW. OLD does not use the symbol; it says "2,000 more for a family whose gain is above all 200" (OLD 217). |
| 86, 152 | "fixing Finding 3's overlap bug"; "Critical caveat (Finding 5)" | NEW numbers audit findings (3 and 5) but never lists them. NEW line 3 names only log entries of the audits. |
| 31, 33, 49 | "Option 3"; "Option B"; "Option 1" | The options are named as chosen; the other options of each set are not stated in NEW. |
| 59, 61, 70 | "Q4 primary"; "Q3 secondary"; "Q2 + Q4"; "active Quadrant 1" | NEW says "four quadrants" (NEW 49) but never lists them. Reading lines 59, 61 and 70 together gives Q1 = train_company with sell month on or before the cutoff, Q2 = locked_test_company on or before it, Q3 = train_company after it, Q4 = locked_test_company after it. That reading is mine, not NEW's. |
| 88 | "upper_90_bound" | Not defined in NEW. OLD 71 defines a range of a gain at 50% or 90% by resampling companies; NEW 229 gives only a posterior predictive 90% range for unsampled strata. |
| 277, 320 | "9-field unit record" | NEW names no nine fields. OLD 102 lists the items of a unit record: kind of quantity, currency, scale, flow or level, the period's start and end, price basis, seasonal adjustment, accounting standard; that makes nine only if start and end count as two (my count; neither file counts). NEW names "deflator ID, FX basis, and accounting standard" beside the 9-field record (NEW 320). |
| 170, 172, 205 | "measure survivorship gauge"; "survivorship gauge" | Used without a definition in NEW. OLD 244 defines it: companies that filed an annual report in a year against those with a listing row for that year. |
| 151, 171 | "anchor items"; "anchor availability" | Not defined in NEW. OLD uses "anchor items" (OLD 212, 245, 246) and says "about 12 anchor items" (OLD 245) without listing them. |
| 143, 220 | "positive control"; "Negative control: raw domestic headline GDP growth level" | Used at NEW 143, 220, 263 and 271 and defined nowhere in NEW. OLD defines the negative control as "a real measure that research says is weak" (OLD 76). |
| 160 | "max(0.50, cost_share_tier)" | cost_share_tier is not defined in either file. The same line gives 0.60, 0.75 and 0.90 by budget share. |
| 194, 254 | "N_h^alpha * S_h / sqrt(c_h)" | N_h and c_h are not defined in NEW (S_h is: NEW 193). OLD says in words "stratum size" and "the cost per company" (OLD 261). |
| 14, 230 | "unequal stratum SEs"; "tau^2 + s_h^2" | s_h is not defined; NEW says "unequal SEs" (NEW 231) and describes tau only as "true between-stratum spread" (NEW 14). |
| 265 | "(Gate 2 and Gate 3+)" | Gate 3+ is not defined. NEW's stage table has one Gate 3 (NEW 176); OLD has a Gate 3 "after each further batch" (OLD 203). |
| 262 | "(UCB exploration)" | The abbreviation UCB is not expanded in NEW. |
| 17, 254 | "longevity-weighted entries / cost" | NEW names this as the rule replaced. The word longevity occurs in no line of OLD; OLD says "frame entries covered per unit of cost" (OLD 304) and "pooled gain times frame entries covered, per unit of cost" (OLD 306). |
| 14, 229, 231 | "fixed multiplier / oracle normal interval"; "fixed DerSimonian-Laird multiplier 2.06" | NEW names OLD's range method this way. OLD says only that it "uses the spread between strata as well as the spread of the mean" (OLD 290); the words multiplier, oracle and DerSimonian occur in no line of OLD. |
| 183, 190 | "resolving Version 3's 1,700-cell ambiguity"; "(not 1,700)" | The number 1,700 occurs in no line of OLD. OLD 258 lists seven strata attributes without a count of cells. NEW 184-189 give 8, 2, 2, 3 and (implied) 2 levels for five attributes (product 192; my count) and no level count for size_class, so the 1,700 cannot be rebuilt from NEW's text alone. |
| 149 | "plan_check_4 + plan_check_1..3" | The scripts plan_check_1..3 are named nowhere else in NEW. The folder of the checks was outside this task and was not read. |
| 51 | "(master_seed, company_id)" | master_seed is not defined: NEW does not say where it is recorded or who sets it. |
| 53 | "94, 7, 2, 1 back-to-back non-overlapping periods" | 'Periods' is not defined. The counts equal floor(94 / h) for h = 1, 12, 36, 60 (my arithmetic check), that is chained buy-to-sell stretches of h months inside the 95-month block. |

### D3. Self-stated counts or numbers that do not match

| NEW line | The count or number | Why |
| :- | :- | :- |
| 183 | "Deterministic 7-dimension collapsing rule" | NEW 184-189 list six attributes. OLD 258 lists seven, with "home economy group" as its own item (OLD 258). |
| 17, 194 | "alpha in [0, 0.5]" | NEW says alpha is "adjustable in [0, 1] at Gate 1" (NEW 194). |
| 17 | "candidate-set ladder (< 1,000 rows)" | NEW says "<= 200 sets, well below rows_equal_to_best.py's 1,000-row cap" (NEW 249): two bounds (200 sets for the ladder, 1,000 rows for the program). The change list gives 1,000 as the ladder's bound. |
| 17, 244 | "unified the three overlapping Gate 2 rules"; "Replaces the three unintegrated rules of Version 3" | OLD's 7.5 has four bullets: "Before values exist (Gate 1)", "With values (Gate 2 on)", "Budget", "Stop" (OLD 304-307). NEW does not say which three rules it means. |
| 153 | "~200 companies very complete + 12 other strata of 30 companies + 5 exploration probes of 30 companies + 20 companies reserved for cross-source accuracy checks" | The parts add up to 730 (200 + 360 + 150 + 20) against "Example under a 750-symbol/month allowance" in the same line (NEW 153). OLD 214 has 220 + 12 x 30 + 5 x 30 + 20 = 750 (OLD 214). NEW says the sizes are "adjusted once multi-symbol-per-company ratio is measured in Stage 1" (NEW 153). |
| 83, 152 | "for BH FDR across 144+ tests"; "BH rank-1 across 144 tests" | The number 144 is not derived in NEW. NEW counts "across all (family, stratum, horizon) tests at a gate" (NEW 157); OLD also states "144 tests at one gate" (OLD 217) without a derivation. |
| 152 | "(3.197+0.842)^2 / 30 = 16.31 / 30" | The expression evaluates to 0.544; the stated "0.74 spreads" (NEW 152) equals its square root (0.737; my computation). No square root is shown. |
| 176, 177, 315 | "analyze-gaps"; "score-locked-test"; "catalog" | analyze-gaps (NEW 176) and score-locked-test (NEW 177) are named in the stage table but not in the list of segments at NEW 315. catalog is in the list at NEW 315 (and NEW 332) but in no row of the stage table. |
| 357 | "passes all 10 assertions" | Could not be checked: the script and its saved output were outside the task and were not read. |

---

## E. New in NEW (no counterpart in OLD)

One line per item, in the order of NEW. Where an item also changes a rule of OLD, the change is in part C and the new element is named here only if OLD has nothing like it. A piece in straight double quotes is exact.

| NEW line | New item |
| :- | :- |
| 3 | Provenance: the plan "incorporates" decisions of 2026-12-10 "(log entries 62 to 113)", reconciled audit findings and counter-audit findings (entries 64, 109, 90 to 92, 104 to 106); and a pointer to the folder file "Data collection plan/README.md". |
| 5-19 | The list "What changed since the third version" with seven numbered changes (item 5 has five sub-bullets). OLD's list at lines 5-14 recorded the changes since the second version (part A). |
| 8, 315 | A "pure-function preprocess-model segment allows model-specific transforms downstream, always fitted strictly on active training data". |
| 29 | Buy-month anchor price: "buy-month anchor price P_t (midpoint (L_t + H_t) / 2 or month-end close C_t, selected at Gate 1)". |
| 29, 293 | Entries from daily data: "monthly entries are aggregated deterministically from daily bars". |
| 30 | Partial months: "flagged target_partial_month_excluded and never included in monthly target scoring". |
| 30 | Reports from 2026: "Economic and business reports published in 2026 that cover periods ending in 2025 or completed 2026 months are included". |
| 31 | Two-tier targets: "Two-tier targets (Option 3, student decision of 2026-12-10)". |
| 32 | Tier 1: "unit-free monthly relative price envelope (log(L_t / P_{t-1}), log(H_t / P_{t-1}))" with strict period-covered alignment. |
| 34 | Probabilistic scope: both tiers "do not optimize trading-execution rules or buy-sell timing strategies"; a separate "buy-sell timing evaluation pass (log entry 87)" is kept apart. |
| 36 | Missingness reason 1: "input value does not exist or was never reported for a completed past period". |
| 37 | Missingness reason 2: "unavailable solely because the report for that period (e.g., 2026 annual or Q4 filings) was not yet published as of the recorded fetch date". |
| 38 | Incalculable reason: "derived comparable form cannot be computed cleanly (e.g., zero_denominator, negative_book_equity, missing_adr_ratio, missing_share_class_count, unresolved_split)". |
| 39 | Target status values: "observed_full_month", "target_unobserved_future", "target_partial_month_excluded", "target_delisted_during_hold". |
| 43 | Sub-frame term: "Any result computed on US-exchange listings alone is explicitly labeled as the US-Exchange Sub-Frame". |
| 49 | Two Quadrant-1 regimes: "Q1_pre_covid up to 2018-12, bonus cutoff 2019-01 onward; and Q1_through_2022 up to 2022-12, cutoff 2023-01 onward". |
| 51 | entity_master.parquet: "one row per canonical company (company_id)" with list-only metadata and ID-hashed keys; later additions "never changes any existing company's side or fold". |
| 52 | calendar_master.parquet: "one row per calendar month (1946-01 to 2026-11)" with era block IDs and completion status. |
| 53 | Pre-COVID cutoff counts: "yields 94 (h=1), 83 (h=12), 59 (h=36), and 35 (h=60) future test buy months". |
| 54 | Through-2022 cutoff counts: "yields 46 (h=1), 35 (h=12), 11 (h=36), and 0 (h=60) future test buy months". |
| 55 | split_manifest.json: "pure-function rules mapping (company_side, buy_month, sell_month, h, regime) to roles (fit, score, embargo_excluded, not_used)". |
| 59 | View 1 (A1, static two-way): "Unadapted forward prediction". |
| 60 | View 2 (A2, walk-forward two-way): "Adaptive forward prediction". |
| 61 | View 3 (B, cross-sectional, demeaned): "Within-regime cross-sectional ranking". |
| 62 | View 4 (A3, purged time-blocks, Tier 1): "Stationary structural explanation (Tier 1 only)". |
| 64 | opening_ledger.tsv "(append-only, never overwritten)" and two tags on every Score: new_to_fit and new_to_development. |
| 65 | Development hygiene: features for the pre-COVID family "are completed and frozen first" while the later block stays closed. |
| 69 | Forbidden model inputs: active_or_delisted and last_list_date "may be used for stratification and survivorship diagnostics ONLY". |
| 71 | One primary view: "the student designates ONE primary locked-test view" at Gate 1. |
| 77 | Excess gain: "Excess gain is estimated gain - stratum placebo centre". |
| 78 | Across-time-block spread: "uncertainty across held-out blocks of months (reflecting common temporal shocks)". |
| 81 | Company-level aggregate test: "compute each company-level family's monthly cross-sectional average and test it as an economy-level series out-of-time". |
| 83 | Conservative option: "triggering +2,000 whenever X1 <= 10 in the first 200 is strictly conservative". |
| 88 | Overlap claim for the two verdict conditions: "93.90% overlap in the audit setting". |
| 108 | Fetch record of 2026-12-10: "docs page fetched 2026-12-10, SHA-256 a2af47ec..."; and "separate SPLITS and DIVIDENDS functions exist on the docs page". |
| 110 | SEC rule facts: "foreign private issuers filing under 240.13a-16 (20-F/6-K) are exempt from 10-Q". |
| 112 | Status of the non-US exchanges: "Stage 0 performs a recorded terms-of-use and feasibility review for each before any price download". |
| 119 | Course rules in the plan: "plain-English explanations after each step; never invent data and label simulated data". |
| 121 | Locked-in choice: Option 3 with "no trading-execution timing optimizer". |
| 122 | Locked-in choice: Option B alignment, "ignoring publication date". |
| 123 | Locked-in choice: window cap extended to completed 2026-11 "with explicit two-reason missingness/incalculable flags". |
| 124 | Locked-in choice: Option 1 supporting both Quadrant-1 regimes. |
| 125 | Locked-in choice: "Dedicated exploration share retained for low-gain/uncertain strata and measures". |
| 126 | Locked-in choice: "Advanced-economy stock exchanges permitted (London, Taiwan, Japan, China, Hong Kong, South Korea, etc.), permission-first". |
| 127 | Locked-in choice: centralized script with "safe-by-default retention of existing outputs, and explicit non-default --overwrite flag". |
| 128 | Locked-in choice: "no one-time scripts (use generalizable reusable tools; delete any temporary code immediately after use)". |
| 129 | "all actions logged via Record tools/add_log_entry.py". |
| 152 | New-months caveat: "common temporal shocks reduce effective n substantially"; example "n = 220 drops to n_eff = 18.4". |
| 155 | Primary horizon screening: "Screen 1m, 12m, and 36m (plus Tier 1 h=0) upfront in Batch 1". |
| 158 | Contract for rows_equal_to_best.py: "best row carries (0, 0) (or new --around paired mode), explicit tie-breaker, full decimals preserved". |
| 167 | Stage table column "Centralized --segments" with a segment list per stage. |
| 174 | Gate 2 decision: the student "decides whether to open" the later block "for Q1_through_2022 training comparisons". |
| 177 | Final stage: "Single locked-test evaluation" (requires an explicit typed student order). |
| 190 | Result of the collapsing rule: "roughly 10 to 18 strata (not 1,700)". |
| 193 | Composite spread: "Define each stratum's composite spread S_h explicitly as the median across active non-set-aside measure families of the stratum's per-company excess-gain spread". |
| 194 | Allocation exponent: "power/square-root compromise" with alpha adjustable at Gate 1. |
| 206 | Metric: "empirical coverage of predicted 50% and 90% target intervals". |
| 222 | "Separate aggregate test for company-level families". |
| 223 | Sub-scores: "sub-scores separately once opened". |
| 230 | Prior: "HalfNormal(tau_prior_scale) prior on tau >= 0 (default tau_prior_scale = 0.05 Score/entry". |
| 231 | Grid and simulated coverage: "Integrate deterministically over an 80-point grid on tau"; "1D Grid-Bayes achieves 0.988 (tau=0.005), 0.937 (tau=0.010), 0.890 (tau=0.030), and 0.884 (tau=0.060)". |
| 246-247 | Steps A and B of the unified selection: "Keep only sources/measures passing section 7.1"; "Assign one of the 4 mutually exclusive verdicts". |
| 249 | Candidate-set ladder: "bounded deterministic candidate-set ladder". |
| 250 | Placebo-set subtraction check: "reduces bloated 1-signal+10-noise win rate from 1.000 to 0.000 across 200 simulated datasets". |
| 271 | Market-value ratios: "strictly follow section 10's share-class and ADR ratio rules". |
| 281 | Dividends: "Track cash dividends separately so models can test price-return envelopes vs. total-return envelopes cleanly". |
| 282 | Multi-class and ADR market value: "Compute company market cap by summing price_class * shares_class across all share classes of canonical company_id". |
| 283 | Derived fourth quarter: "mark SEC 10-K minus 9m YTD Q3 explicitly as derived_q4"; 52/53-week years by "exact day-count factor 365.25 / days". |
| 292 | Non-US sources: "TWSE open API, JPX/EDINET v2, KRX/DART, HKEX, LSE, Stooq, Alpha Vantage/Finnhub international coverage". |
| 293 | "Daily vs. monthly granularity" as a decision per exchange. |
| 310 | Retain by default: "retains existing valid data/outputs if found". |
| 311 | "Passing the explicit non-default flag --overwrite regenerates and replaces outputs only for the explicitly requested --segments". |
| 312 | Hard safety lock: "--overwrite is strictly refused (exit code 2) on append-only records". |
| 314 | Per-exchange modules: "one module per Gate-1-approved non-US exchange source". |
| 321 | Storage: "observations.parquet (partitioned by source / year)". |
| 322 | Storage: "entries_monthly.parquet (partitioned by exchange / year)". |
| 323 | Storage: "aligned_base/ (immutable canonical aligned Tier 1 & Tier 2 tables with explicit missing/incalculable flags and zero imputation)". |
| 324 | Storage: "downstream model-specific preprocessing outputs produced by the pure-function preprocess-model segment". |
| 326 | "Coding standards compliance: all code adheres strictly to .claude/rules/Coding Standards for Any Language.md". |
| 332 | "Record tools/add_log_entry.py remains the sole append-only log writer". |
| 333 | "any terminal or AI assistant can run and verify the exact same segments deterministically". |
| 336 | Tension: "Ignoring publication dates vs. forward investing". |
| 337 | Tension: "Pre-COVID (<= 2018-12) vs. Through-2022 (<= 2022-12) training". |
| 338 | Tension: "2026 right-censoring vs. non-imputation". |
| 344 | Needed from the student: "Approval of this fourth version (or requested edits)". |
| 346-347 | Two quick specs for Gate 1: "Designate ONE primary locked-test view under Option 1"; "Preferred price granularity target for Stage 0 source selection". |
| 357 | "passes all 10 assertions and reproduces plan_check_4_reconciled_checks, output of the saved program.txt byte for byte". |
| 358 | Retain and overwrite test: "passing --overwrite against an append-only log, opening_ledger.tsv, or locked entity_master.parquet exits with code 2 and changes nothing". |
| 359 | "dual share classes, ADRs, and recycled tickers resolve to one company_id before splitting". |
| 360 | "zero training pairs cross T_cut (sell <= T_cut < buy_test) under both 2018-12 and 2022-12 cutoffs". |
| 361 | "placebo-set subtraction and time-block validation reject bloated multi-macro noise sets". |
| 362 | "missing ADR ratio sets incalculable_reason rather than corrupting market cap". |
| 363 | "bounded chunked memory under ulimit -v 4000000". |

---

## Notes: open points and contradictions that I did not settle

Each note names the lines. None of them says which version is right.

1. **Status of the carried-forward facts.** NEW 104 is headed "verified facts carried forward", and NEW 106 says all pre-existing facts "will be re-verified with recorded fetch hashes in Stage 0". OLD 1.1 describes itself as "first readings by me in the built-in browser and from the file the student attached, in plan mode, so without fetch records" (OLD 123), and OLD 1.3 says its items are "From my own knowledge, not checked in this session" (OLD 150). The word 'verified' in NEW's heading and the status that OLD gave these items differ; the pointer at NEW 106 covers both.
2. **Pointers into OLD.** The carried-forward content (parts B) is reachable only through section numbers of Version 3 (NEW 99, 100, 106, 232, 271, 299, 348). NEW 3 says OLD "remains untouched beside this file" and also that NEW "supersedes" it; the plan does not say whether OLD stays in force for the pointed-to parts after approval.
3. **NEW's descriptions of OLD that OLD's text does not contain.** "1,700-cell ambiguity" (NEW 183, 190), "fixed multiplier / oracle normal interval" and "DerSimonian-Laird" (NEW 14, 229, 231), "longevity-weighted entries / cost" (NEW 17, 254), "three overlapping Gate 2 rules" (NEW 17, 244). Each of these terms or numbers occurs in no line of OLD (`grep -n -i -F` on OLD at the end of the work, no match for: 1,700; 1700; multiplier; oracle; DerSimonian; longevity; overlapping; unintegrated; Gate 2 rules; ambiguity). They may come from the audit entries named at NEW 3, which were outside this task.
4. **Horizons of the first batch.** NEW 155 says "Screen 1m, 12m, and 36m (plus Tier 1 h=0) upfront in Batch 1" with 60m "included on pre-2019 training windows". NEW 173 says Stage 3 runs "Tier 1 (h=0) and Tier 2 (h in {1, 12, 36, 60}) value tests". NEW 263 lists "remaining horizons (60m where covered)" under specification exploration. NEW does not say which of the three governs Stage 3.
5. **Uncertainties.** OLD 3.5 (OLD 226-237) is a list of what the author was not confident about; part A lists its items one by one. NEW has no such section. Caveats appear in other places: a column "Derivation & Honest Caveat" (NEW 149), "Critical caveat (Finding 5)" (NEW 152), "untested" (NEW 108), "not yet reviewed" (NEW 112). NEW does not say whether the list of OLD 3.5 is dropped on purpose.
6. **The split at Gate 1.** OLD lists "the split (0.2)" among the student's Gate 1 decisions (OLD 246) and offers two ways to split (OLD 62). NEW fixes `company_side` by ID-hashed keys in Stage 1 (NEW 51, 170) and lists no split decision at Gate 1 (NEW 172), while NEW 312 refers to locked-split files "once locked at Gate 1".
7. **The student's permission and the stricter readings.** The permission is quoted only in OLD 41, and the three stricter readings and the reading "to correct if wrong" only in OLD 55-60. NEW 67 and 70 restate the rule and the bookkeeping reads in other words. Whether the earlier permission and readings stay as the basis is not stated in NEW.
8. **Who does the work.** OLD 15 (OLD 436) assigns tasks to named helpers and models (part A lists them). NEW 333 says the pipeline has "zero dependency" on assistant-specific hooks and subagent files and that the delegation rule file "continues to govern helper delegation within Claude Code sessions". NEW does not say whether OLD's assignments still apply.
9. **Files I did not read.** `Data collection plan/README.md` (NEW 3), the folder `Checks of the numbers in the plan` (the scripts and outputs named at NEW 11, 149, 357), the log entries named at NEW 3, and all other repository files. Statements of NEW that rest on them (for example "passes all 10 assertions", the simulated coverages at NEW 231, the exact hypergeometric check at NEW 83 and 156) were not checked. I recomputed only the arithmetic listed in the section 'Program check' at the end of this file.
10. **A number that both files give and I could not reproduce.** Power 0.78 at 0.45 spreads between companies with n = 30 at a one-sided 5% level (OLD 213; NEW 152). A one-sided one-sample t test with n = 30 (noncentral t, 29 degrees of freedom) gives 0.777, which rounds to 0.78, and a normal approximation gives 0.794 (my computations, listed in the section 'Program check'); neither file names the test. This is not a difference between the versions.
11. **Remarks 'Nearest in NEW' in part A.** They are my reading of where the closest text stands; 97 of the 188 rows of part A carry one. A separate run of the program checked two things about them: the 41 single-quoted fragments in them occur somewhere in NEW (40 do; the one that does not, 'widest' in the row for OLD 71, is a deliberate statement that NEW has no such rule), and every line number in them lies inside NEW (1 to 373). It did not check that a fragment stands on the line that the remark cites, and I have not re-read every remark against NEW since writing it.

---

## Closing table: items per OLD section

Every OLD section stands in this table (40 rows). A items are counted by the section code in the second column of part A; B items by the code at the start of the third column of part B (the OLD section the pointer leads to); C items by the code or codes at the start of the OLD cell of part C.

| OLD section | OLD lines | A items | B items | C items |
| :- | :- | -: | -: | -: |
| Header | 1-14 | 1 | 1 | 1 |
| 0.1 | 20-29 | 1 | 0 | 7 |
| 0.2 | 31-62 | 11 | 0 | 9 |
| 0.3 | 64-97 | 20 | 0 | 9 |
| 0.4 | 99-105 | 0 | 4 | 1 |
| 0.5 | 107-111 | 0 | 3 | 0 |
| Context | 113-117 | 3 | 0 | 1 |
| 1.1 | 121-133 | 0 | 9 | 1 |
| 1.2 | 135-146 | 0 | 8 | 3 |
| 1.3 | 148-150 | 0 | 1 | 0 |
| 1.4 | 152-158 | 3 | 0 | 3 |
| 1.5 | 160-162 | 1 | 0 | 0 |
| 2 | 164-175 | 11 | 0 | 5 |
| 3.1 | 179-187 | 3 | 0 | 5 |
| 3.2 | 189-197 | 5 | 0 | 0 |
| 3.3 | 199-204 | 2 | 0 | 1 |
| 3.4 | 206-224 | 10 | 0 | 11 |
| 3.5 | 226-237 | 9 | 0 | 0 |
| 4 | 239-254 | 20 | 0 | 10 |
| 5 | 256-262 | 1 | 0 | 5 |
| 6 | 264-273 | 2 | 0 | 6 |
| 7.1 | 277-279 | 1 | 0 | 2 |
| 7.2 | 281-285 | 2 | 0 | 4 |
| 7.3 | 287-294 | 2 | 4 | 3 |
| 7.4 | 296-301 | 1 | 0 | 4 |
| 7.5 | 303-307 | 1 | 0 | 3 |
| 8 | 309-315 | 4 | 0 | 4 |
| 9 | 317-340 | 2 | 16 | 0 |
| 10 | 342-369 | 10 | 0 | 9 |
| 11.1 | 373-374 | 1 | 0 | 1 |
| 11.2 | 376-387 | 9 | 0 | 1 |
| 11.3 | 389-390 | 4 | 0 | 0 |
| 12 | 392-403 | 0 | 6 | 2 |
| 13 | 405-426 | 16 | 0 | 7 |
| 14 | 428-432 | 4 | 0 | 0 |
| 15 | 434-436 | 7 | 0 | 1 |
| 16 | 438-449 | 8 | 0 | 1 |
| 17 | 451-458 | 1 | 4 | 1 |
| 18 | 460-473 | 9 | 0 | 7 |
| 19 | 475-481 | 3 | 0 | 2 |
| **Sum of the cells** |  | 188 | 56 | 130 |

Rows in the parts: A 188, B 56, C 119. Sum of the cells: A 188, B 56, C 130. The sum for C exceeds the number of rows because 10 C rows name several OLD sections (their OLD line cells: 49, 366; 57, 105; 83-89, 117, 184; 155, 444; 172, 424; 203, 250; 214, 260; 215, 311; 249, 262; 418, 469); of these rows, 1 names three sections and 9 name two each. A row that names several sections counts once in each. B rows with several codes: none.
Sections with no item in A, B or C: none.

---

## Program check (run at the end of the work)

The checks below were run by a Python program on this file and on the two plan files (interpreter `~/Downloads/python_venv/.venv-3.14/bin/python -I -B` under `ulimit -v 4000000` and `timeout`; the program text was fed through standard input, so no program file was written). They find wrong quotations, wrong line numbers and missing lines. They cannot show that no item is missing, and they say nothing about whether an item is in the right part.
- Rows read: A 188, B 56, C 119, D1 6, D2 20, D3 9, E 93.
- Double-quoted pieces checked against the cited lines (after removing markdown marks, straightening quotes, ignoring case and spacing): 902 in the tables, 25 in the notes (the notes were checked against the whole of either file, not against a line). Not found: 0.
- Part A: 188 items, each at most 30 words; 455 search words in backticks, none of them found in NEW (plain-text search, ignoring case). Every OLD line number of part A lies inside the OLD section named in its second column (line ranges in the closing table).
- Remarks 'Nearest in NEW' in part A: 97 rows carry one; 41 single-quoted fragments in them were searched in the whole of NEW (40 found; not found: 'widest', which is a deliberate statement that NEW has no such rule); every line number in them lies inside NEW (1 to 374). Whether a fragment stands on the line that the remark cites was not checked.
- Coverage audit of OLD by line: 302 lines of OLD are content lines (not empty, not a heading, not a table header or separator); 285 of them are cited by at least one row of A, B or C (in the OLD line column of A and C, or in an (OLD n) mark of B). The other 17 lines stand in the table below with the NEW line that says the same; the program checked that the quoted phrase stands on that NEW line; that the phrase means the same is my reading.
- Audit of OLD by piece: the program cut every content line of OLD into pieces (at sentence ends, semicolons and table-cell borders; pieces of fewer than 4 words dropped) and listed the pieces that share no run of 4 consecutive words with any double-quoted piece of an OLD cell of A, C or B. 290 pieces on 173 lines are in that list now. The first run of this check listed 308 pieces; I read all 308 and compared each with NEW (the best-matching NEW line found by word overlap and, for the doubtful ones, a `grep -n -i -F` on NEW). Rows added or changed in the last stage of the work because of the two audits: OLD lines 93, 94, 95, 127, 128, 142, 145, 169, 258, 340, 347, 381, 402, 403, 420, 423. I judged the pieces still listed to be restated in NEW with the same meaning, to sit inside an item that a row already covers, or to be a heading, a reason or an introduction. A piece can be wrongly judged, and the check cannot see a sentence whose words a row happens to quote.
- Errors reported by the program at the end of the work: 0.
- Arithmetic recomputed by the program (my computations, as numbers):
  - months 1946-01 to 2026-11 inclusive = 971 (NEW 30 says 971); blocks 2019-01 to 2026-11 = 95 and 2023-01 to 2026-11 = 47 months (NEW 53, 54 say 95 and 47); block minus h for h = 1, 12, 36, 60: [94, 83, 59, 35] and [46, 35, 11, 0] (NEW 53, 54 state 94, 83, 59, 35 and 46, 35, 11, 0); floor(94 / h) = [94, 7, 2, 1] and floor(46 / h) = [46, 3, 1, 0] (NEW 53, 54 state 94, 7, 2, 1 and 46, 3, 1, 0); the parentheses 'through 2025-12 alone' give [83, 72, 48, 24] and [35, 24, 0, 0] (as stated).
  - 1 / 2201 = 0.000454 (NEW 156 states p down to 0.00045); n_eff = 220 / (1 + 219 x 0.05) = 18.41 (NEW 152 states 18.4).
  - (3.197 + 0.842)^2 = 16.3135; divided by 30 = 0.5438; its square root = 0.7374 (NEW 152 shows the expression with 16.31 / 30 and states 0.74 spreads); (3.197 + 0.842)^2 divided by (z95 + z80)^2 = 2.639 (NEW 152 states 2.64x); the standard normal quantile at 1 - 0.1 / 144 = 3.1970 (the 3.197 of NEW 152) and at 0.80 = 0.8416 (the 0.842).
  - OLD 214: 220 + 12 x 30 + 5 x 30 + 20 = 750; NEW 153: 200 + 12 x 30 + 5 x 30 + 20 = 730; the product of the level counts 8, 2, 2, 3, 2 read from NEW 184-189 = 192.
  - Power at 0.45 spreads between companies, n = 30, one-sided 5% level (OLD 213; NEW 152 state 0.78): normal approximation 0.7939; one-sided one-sample t test (noncentral t, 29 degrees of freedom) 0.7769.
- Not checked by the program: the remarks 'Nearest in NEW' in part A (beyond what is said above and in note 11), the wording of the 'why' cells that carry no quotation, the readings in the table below, and the classification itself (which item is in which part). Those are my reading and the main conversation has to check them.

### OLD lines that no row cites, and where NEW says the same (my reading)

| OLD line | OLD text (start) | Reading | NEW line(s) | Phrase of NEW that the program found on those lines |
| :- | :- | :- | :- | :- |
| 18 | Each word has one meaning. Later sections use these words without repeating them. | Same two sentences. | 25 | "each word has one meaning. later sections use these words without repeating them." |
| 25 | - Jurisdiction: a country, a zone (for example the euro area), or a division inside a c... | Jurisdiction is defined with the same three kinds and the same two examples. | 41 | "a country, economic zone (e.g., euro area), or sub-national division (e.g., us state)" |
| 167 | - The locked test set: section 0.2. | A pointer to OLD 0.2 only; the rule itself is in parts A and C under 0.2. | - | - |
| 185 | 5. Permission first, accuracy second, then value per cost. A source whose terms do not ... | Rule 5 of OLD 3.1 has three sentences. NEW keeps the heading (141); the permission filter, the accuracy filter and the step 'cheapest among the equal sets' stand in 7.1 and 7.5 (Steps A and C). The words 'however good or cheap' and 'however cheap' are not in NEW. | 141, 215, 216, 246, 251 | "permission first, accuracy second, then value per cost"; "verified terms record allows saving"; "passes unit/split/accounting checks"; "keep only sources/measures passing section 7.1"; "step 2 chooses the cheapest collection cost among those equal sets only" |
| 201 | - Gate 1 stands after everything that touches no price value, so that the price source,... | The order (Gate 1 after the stages that touch no price value) stands in NEW's stage list and at line 49; the sentence that gives the reason is not in NEW. | 49, 172, 372 | "before any price value is read"; "strata sizes"; "touching zero price values" |
| 236 | - What research found (section 9) is not verified against the sources. | Same meaning: literature statements stay unverified until fetched and read. | 271 | "all literature statements remain marked unverified until fetched and read in stage 2" |
| 259 | - The very complete stratum is defined by a rule on census counts (3.4), and companies ... | NEW 139 says sampling is by design and never hand-picked, and NEW 151 defines the stratum by a rule. OLD's reason (a second selection that no weight can undo) is not in NEW. | 139, 151 | "never hand-picked"; "very complete stratum" |
| 270 | - Precision: native frequency; digits as published; whether the period of validity is k... | Same three attributes of precision; NEW adds the examples of frequencies. | 204 | "published digits, exact validity window" |
| 301 | - Unknown: cannot tell anywhere. It goes to the exploration list. | Same verdict and same destination. | 240 | "unknown: cannot tell everywhere → exploration list" |
| 349 | 4. Check that the unit does not drive the result. | Heading of rule 4 of OLD 10; the table below it (lines 351-358) is in parts A and C. | - | - |
| 353 | / Currency of amounts / ratios need no conversion; amounts go to the common unit by the... | The invariance test is stated at NEW 284 (and again at NEW 362). | 284 | "currency-rescaling invariance test (multiplying one jurisdiction's currency by a constant leaves every unit-free comparable form and gain unchanged)" |
| 367 | 6. What units cannot repair. A difference in definitions or accounting rules is a diffe... | NEW 285 flags accounting standards in the metadata and reports mixed-sign families as Mixed. NEW's definition of Mixed differs from OLD's (see the C row for OLD 299). | 285 | "flag gaap / ifrs / chinese / japanese / korean accounting standards in series_metadata.parquet"; "mixed-sign families reported as mixed (7.4)" |
| 369 | The census of SEC facts asks for every unit of measure, so that companies reporting in ... | NEW 171 says the census covers all reporting currencies. | 171 | "across all reporting currencies" |
| 407 | Folders under Final Project/AI-designed Investment Models/: | Same sentence. | 305 | "folders under final project/ai-designed investment models/:" |
| 419 | - No value on the terminal. No program prints a price provider's value or a series of o... | NEW 363 lists the ban as a check. OLD also says that programs print counts and statistics over many companies, and gives the reason. | 363 | "no printed individual price values" |
| 468 | - Units: multiplying one jurisdiction's amounts by a constant leaves every comparable f... | Same test and same planted jump. | 362 | "currency rescaling leaves all comparable forms and gains unchanged; planted 1,000x scale jump is flagged." |
| 481 | 5. Gate 1 report with the numbers and the options. Stop. | Same step. | 373 | "present gate 1 report with measured counts, costs, and options. stop." |

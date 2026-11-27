Written by a helper agent (Claude Fable 5.2, effort max) on 2026-11-27; a proposal; the student decides.

# Sampling design for a correctness check of the extracted company values

## 0. How to read this document

- **What it is.** A proposal by a helper agent for a sampled check of the values that the project has extracted. Nothing in it was decided by the student. Where a choice is the student's, the options are set out with what follows from each. No report was read, no value was checked and no sample of the project was drawn for it (section 8.2 tells of one test of the program's writing path with a dummy seed text).
- **What it rests on.** The fact sheet `facts for the sampling design (written by the AI).md` and its addendum `facts for the sampling design, addendum (written by the AI).md` (both in this folder), the frame `sampling frame - units.tsv`, `company features.tsv`, `spot-check prompt versions by line.tsv`, `economic data on disk by country.tsv`, the ticker key `Processed data/Ticker to company key/key.tsv`, and the project's documents named where they are used. The addendum's points (how order and version are known; the boundaries inside the spot-check run; rulings that reach some products only; what is known of accuracy; what the research goal needs) are built in. Section 4 turns them into options. The program was first written before the addendum and written anew after it; this document was written once, after it.
- **Numbers.** Every number was printed by `allocation_and_draw.py` (this folder) in one of the dry runs listed in section 10. There are three exceptions, each marked where it stands. A dagger (†) marks a number copied from the fact sheet, its addendum, the decision record or another project document named beside it; it was not computed here. A double dagger (‡) marks a statement from the helper agent's memory that was not checked at a source. Numbers that only name something are not marked: a line of the order file, an entry of the decision record, a section, a date, a model name, the confidence level and the error rates assumed for planning. Results on simulated errors carry the word "simulated".
- **Judgements** of the helper agent are marked "My judgement".
- **Words.** A *value* is one row of the frame, one extracted value; when it is compared with a second reading it is also called a *line*. A *read* is one second, independent reading of one report text (text path) or of one filing (tagged path). *Read whole* means that every company of a stratum is read. *Drawn at random* means taken by the keyed order of section 8. A *domain* is a group of values that is reported without being a stratum. *Effective lines* is the number of independent lines that would give the same precision as the clustered sample. *Half-width* is half the width of a 95% interval, in percentage points.
- **The set-up used for the tables.** Training side of the master split; the spot-check run cut into six rule epochs; the companies of the text path that have a price symbol read whole; three sizes A, B and C. This set-up is a way to show numbers and no decision. Section 5.7 puts the other set-ups beside it, and section 5.8 the test side.

## 1. The proposal in short

1. **Two paths, because a check costs differently.** In the text path (agent spot checks, program-accepted values, pattern-reader picks) one report text per company holds every value, so the sampling unit is the company, and one read checks all values of the company in all three products. In the tagged path (profit per company and fiscal year) every value needs its own filing fetched, so the sampling unit is the value.
2. **Two judgements per line.** Faithful to the rule its reader had, and fit for use under the definitions in force now. Rulings reached some products and not others; without the two judgements a ruling would be counted as a reading error (section 2.1).
3. **Strata from features known before any check.** Text path: the path group of the company (the rule epoch of its agent answer, or "accepted only"), whether it has a price symbol, and the report form. Tagged path: method, form and period, cut by the price symbol. Features of single values (item, status, currency, period) cannot be strata of a company sample; they are reported as domains (section 4).
4. **What can serve the research goal is read first.** Of the 1,352 training-side companies with an agent answer or with program-accepted values only, 100 have a price symbol in the ticker key. In the set-up of the tables these 100 are read whole, so that the text values that can be tied to a price today carry no sampling error. The student can instead only report this feature, cut strata by it, or restrict the frame to it (section 4.4).
5. **Three sizes.** On the training side: A reads 166 report texts (106 in strata read whole, 60 drawn at random) and 60 tagged filings; B reads 266 and 150; C reads 506 and 300 (section 5).
6. **What the sizes can show.** For all agent lines together the half-width at an error rate of 5% is 3.8 points (A), 2.1 (B) and 1.2 (C), under an assumed correlation of 0.1 between values of one company. Differences between versions are detected only when large: under B, a version at 5% can be told from v1 only if v1 is at about 18% to 21% or more (section 5.4). The eight companies answered under the interim rule for bank revenue (six of them on the training side) are read whole in every size.
7. **Estimation.** Weighted ratio of wrong lines to lines, with the variance taken between companies; Clopper-Pearson intervals on an effective sample size, with a floor on the assumed correlation. On simulated errors this interval held the true rate in at least 96.6% of the repetitions of every case under size B and in at least 98.2% under size A, where the plain rule "estimate plus or minus 1.96 standard errors" held it in 33.4% to 93.2% (section 6.4).
8. **The check.** A second reader of another model than the first reads the whole report without seeing the first answer or the programs' picks; programs compare; differences are settled by a third look that does not know which answer is whose (section 7).
9. **The draw.** Keyed order by SHA-256 of a seed text that the student chooses, as for the master split. A larger size holds the smaller one. The program draws only with a seed text and a new output path (section 8).

## 2. (a) What counts as a correct value

### 2.1 Two judgements for every line

Rulings and rules reached some products and not others (addendum, part C). "Correct" therefore has two meanings, and the check records both for every line:

- **Faithful to the rule its reader had.** The value is what the report prints for the item, as the instruction file or the program defined the item when the value was made. A line that fails here is a *reading error*.
- **Fit for use under the definitions in force now.** The value is what the project would take today under `Measures register (readable view).md` and the rulings of the decision record. A line that is faithful and not fit was made before a ruling; it is no reading error and is counted apart, as *overtaken by a ruling*.

The second reader works under the definitions in force now. For a line made under an older rule, the comparing program first asks whether the first answer is what the older rule gives (for bank revenue: a total of interest income, or "unclear" with the totals in the note; for cash from operations: the line for continuing operations). If so, the line is faithful and overtaken; otherwise it goes to the third look of section 7.

The two rules that changed, with the lines they touch:

| lines of the order file | companies | revenue lines with the status found | not disclosed | unclear | all revenue lines |
|---|---|---|---|---|---|
| lines 1 to 238: no rule yet | 238 | 134 | 29 | 6 | 169 |
| lines 239 to 246: interim rule | 8 | 6 | 1 | 0 | 7 |
| lines 247 and later: ruling in force | 767 | 415 | 147 | 12 | 574 |

The ruling on the revenue of banks, lenders, insurers, funds and trusts (entry 344) was in force from line 247 of the order file; lines 239 to 246 had the interim rule of entry 336 ("unclear", totals in the note); lines 1 to 238 had no rule. The 169 revenue lines of lines 1 to 238 and the 7 of lines 239 to 246 are judged twice in the sense above. The addendum says that a table of the earlier revenue answers to be read as legitimate missing items exists and must be rebuilt before any merge†; the check does not replace that rebuilding.

| product | values of cash from operations | ruling of entry 302 applied when the value was made (addendum, part C) |
|---|---|---|
| agent_spot_check | 559 | yes (in the instruction files of every spot check) |
| program_accepted | 866 | yes (the program readers of the run) |
| pattern_reader | 1,861 | no (made before the ruling) |
| tagged_profit | 0 | no value of this item in the frame |

The ruling on cash from operations (entry 302: where a statement shows a line for continuing operations and a total that includes discontinued operations, the total) is applied in the agents' instruction files and in the program readers of the run, and not in the pattern reader†. The 1,861 pattern-reader picks of cash from operations are therefore judged twice.

### 2.2 Item by item

The definitions are those of `Measures register (readable view).md` and of `Ad hoc/2026-11-26 Search methods/instructions for a spot check.md` with the files added to it for the run. "Latest period" means the latest balance sheet date and the latest period of the flows; in a quarterly report it means three months for revenue, interest income and net income, and the period that the cash flow statement shows for the two cash flow items. The source of a value is the company's own primary statement (consolidated, of the registrant). It is not a table of selected data, a quarterly table, a pro forma table, the statements of an acquired business, of guarantor subsidiaries or of the parent alone.

| Item of the frame | Measure of the register | A value is correct when it is | Rules that decide doubtful cases | Errors to expect (my judgement) |
|---|---|---|---|---|
| total_assets | C02, in use | the balance sheet's total of all assets at the latest balance sheet date | none | another column (earlier year); the total of a parent-only or guarantor table; scale |
| total_liabilities_and_equity | H01, helper | the closing total of the balance sheet (liabilities plus equity) at the same date | a balance sheet in net-assets form prints no such line: "not disclosed". The identity rule of the programs sets it equal to an accepted total of assets | a value given where no closing line is printed; scale |
| equity | C03, in use | total equity (or deficit) at the same date | where a total including non-controlling interests and one for the owners are both printed: the total including them (the AI's rule for reading, not ruled by the student†) | the owners' part taken; sign of a deficit |
| physical_assets | C12, used by a rule | property, plant and equipment and the like, net, as one balance sheet line | only parts and no total: "not disclosed" | a part line (land); a figure from a note; a gross figure |
| revenue | C11, used by a rule | total revenue or net sales of the latest period | banks, lenders, insurers, funds, trusts and similar businesses without a line of total revenue: "not disclosed", nothing worked out from other lines (entry 344); section 2.1 for the lines made before | a part line; year-to-date instead of three months; a bank's interest income taken as revenue |
| interest_or_investment_income | H02, helper | a line of interest, investment or dividend income of the latest period, if the income statement shows one | none ruled; a sum line, a net line or a mixed line are the doubtful cases of the third test† | "found" against "not disclosed" for the same report by two readers |
| net_income | C01, in use | the bottom line of the income statement for the latest period ("profits after all deductions for the period", the student's words†) | where a total and a part attributable to the owners are both shown: the owners' part (entry 191†) | the total taken; a line "from continuing operations"; sign of a loss; another period |
| cash_from_operations | C04, in use | net cash provided by or used in operating activities, latest period of the cash flow statement | a line for continuing operations beside a total including discontinued operations: the total (entry 302); section 2.1 for the pattern reader | the line for continuing operations; sign; in a quarterly report the period is the one the cash flow statement shows, not the three months of the income statement |
| capital_expenditure | C07, in use | cash paid for property, plant and equipment and the like, latest period | several such lines: the main one. The text reads give the sign as printed (negative), the tagged values are positive†: a difference of convention, not an error | another line (proceeds of a sale); the smaller of two lines; sign |
| shares (pattern reader only) | C10, in use | the number of shares outstanding stated on the cover page | which count and date is not ruled† | a number from running text; scale |
| profit (tagged path) | C01, in use | the profit after all deductions of the fiscal year that ends on the stated date, as the named filing prints it in its consolidated income statement, in the stated currency | a fiscal year is a fact of 350† to 380† days from an annual report†; the value of the filing filed first is taken†; the method (1 to 9) says which tag or calculation gave it | another line than the bottom line attributable to the owners (methods 2 and 4 where minority owners or preferred dividends exist; methods 6 to 9 are substitutes or calculations); a later restated figure; a wrong fiscal year end; currency |

A dash or "nil" printed for the latest period is a found value of 0 with a note (entry 342†).

### 2.3 What is compared, product by product

| Product | Fields that make the value | Compared with the second read |
|---|---|---|
| agent_spot_check | status; number as printed; sign; scale; currency; period end; months; row (where it stands) | status; then, for "found", the amount (number, sign, scale), the currency, the period end and the months. The row is evidence of the place, not part of the value |
| program_accepted | number (with a minus sign where printed so), scale ("not stated" where the program found no scale words), year, row | amount with "not stated" read as units, as the project's scoring does†; the year against the year of the period end. Currency and months are not in the product: the second read supplies them, and a number that fits another column (nine months, an earlier year) is a period error |
| pattern_reader | number as printed, scale, value in units, year of the column, a currency note where words were found, how the pick was chosen | value in units; year; the currency note against the currency read |
| tagged_profit | profit, unit (currency), method, fiscal year end, date filed, form | the amount after rounding to the precision of the print; currency; fiscal year end and length; which line of the statement the amount is |

Signs follow each product's own convention: the agents give "negative" for a number in brackets or with a minus sign and for a line named loss, deficit or cash used†; the programs keep the sign as printed. A line that differs from the second read only by this convention is recorded as "convention" and is no error.

### 2.4 The kinds of error to record

A line can carry more than one kind; all are recorded, and one is named first by this order.

1. **Status.** "found" where the report does not disclose the item; "not disclosed" where it does; "unclear" where the definitions give an answer.
2. **Wrong statement or line (row).** Another table than the primary statement, or another line than the definition's (a part line, a line for continuing operations, the total instead of the owners' part).
3. **Period or column.** The right line, another column: an earlier year, year-to-date instead of three months, a cumulative column; a wrong period end or number of months.
4. **Number.** The digits differ from the print in the right line and column.
5. **Scale.** Units, thousands, millions or billions wrong or missing.
6. **Sign.** Wrong under the product's own convention.
7. **Currency.** Wrong, or missing where the report states one.

Recorded beside these and not counted as errors of the value: a wrong row number with a right value ("citation"); a difference of convention (sign of capital expenditure); a line overtaken by a ruling (section 2.1); and a case in which both readings are defensible under the definitions. The last kind goes to the student as a question about the definition, because the meaning of a measure is the student's to say.

### 2.5 What the frame does not hold

The frame holds values that were extracted, and the agents' lines "not disclosed" and "unclear". It does not hold an item that a program did not pick. The check therefore measures how often an extracted value is wrong. It does not measure how many values were missed, except as a by-product: the second reader answers all nine items of every sampled report, so a count of missed items in the sampled reports comes at no extra read.

## 3. (b) The sampling unit and the stages

### 3.1 The text path: the company is the unit, and one read serves three products

| product | values | companies |
|---|---|---|
| agent_spot_check | 5,475 | 1,013 |
| pattern_reader | 16,361 | 2,011 |
| program_accepted | 7,039 | 1,475 |
| tagged_profit | 131,288 | 15,572 |
| all four products | 160,163 | 17,583 |
| the three text products together | 28,875 | 2,011 |

The 2,011 companies of the text path have one report text each; the texts of the 1,869 reports of the run are on disk†. A second reader who reads that text can answer every item at once, so the cost is per report and not per value. The design therefore draws companies and takes every value that the three text products hold for a drawn company. Drawing single lines would cost a read per line and would waste what the same read shows about the other lines.

A company belongs to one *path group*, by which products hold values for it:

- an agent group: the company has an agent answer (1,013 companies). 788 of them also have program-accepted values; all have pattern-reader picks.
- "accepted only": program-accepted values and no agent answer (687 companies: the reports whose open items wait for an agent, and those that had no open item).
- "pattern only, in run": pattern-reader picks only, report in the run (167 companies).
- "pattern only, sample report": the 144 reports of the method tests, which are outside the run and already have whole-report reference reads†.

### 3.2 The tagged path: the value is the unit

A tagged profit value belongs to the filing that was filed first for its fiscal year†. The filings are not on disk; each has to be fetched through the download gate, one at a time†. Two values of one company come from two filings, so a second value of the same company costs as much as a value of another company, and values of one company are likely to be wrong together (the same tagging habit of the filer). Clusters would cost the same and tell less. The design therefore draws values one by one within strata. Under size B the expected number of pairs of drawn values from one company is 0.69 over all strata (table of section 5.5), so the drawn values behave as independent.

My judgement: the error rate per value is the right target for the tagged path, because a company-year is the row that a model of price changes would use. If the student wants the share of companies with at least one wrong year instead, every year of a drawn company would have to be checked, at one filing each.

### 3.3 The stages

1. **Program checks on every value, at no read.** The project has programs that check the form of an answer, that the number stands in the cited row, that total assets equals total liabilities and equity, and that a statement has one period end (decision record, entries 316 and 330†). They can run on every value. They find copy errors and broken forms. They do not show that the line is the right one.
2. **The draw** (section 8): companies in the text path, values in the tagged path.
3. **The second read** (section 7): one report text per drawn company; one fetched filing per drawn tagged value.
4. **Comparison by program**, field by field (section 2.3), with the kind of every difference (section 2.4).
5. **The third look** at every difference, blind to which answer is whose.
6. **Estimation** (section 6).

### 3.4 Values of one company are correlated

A wrong statement (parent-only instead of consolidated), a wrong column, a missed scale word or a missed currency makes several lines of one report wrong together. A wrong line for one item does not. How strong the correlation is for the agents' answers is not measured. The one measurement on disk is the AI's judgement of the pattern reader's picks in a keyed sample of 15 companies† (decision record, entry 258):

| product | companies named | companies found in the frame | lines | wrong lines as given | companies with a wrong line | share wrong (percent) | correlation within a company (analysis of variance) |
|---|---|---|---|---|---|---|---|
| pattern_reader | 15 | 15 | 120 | 10 | 7 | 8.3 | 0.097 |

The estimate rests on 15 companies and is very uncertain. The planning figures of section 5 assume a correlation of 0.1 and show 0 and 0.3 beside it. The check itself will give a better estimate (section 6.3).

What is known of the accuracy of the products so far, with exact intervals:

| what was counted (counts from the records named in the text) | differing or wrong | of | percent | lower end of the 95% interval (percent) | upper end (percent) |
|---|---|---|---|---|---|
| values accepted by the two-reader rule that differ from the reference read, second test | 1 | 131 | 0.8 | 0.0 | 4.2 |
| the same, third test | 1 | 117 | 0.9 | 0.0 | 4.7 |
| the same, both tests together | 2 | 248 | 0.8 | 0.1 | 2.9 |
| picks of the pattern reader judged wrong, sample of 15 companies | 10 | 120 | 8.3 | 4.1 | 14.8 |
| items of the spot checks that differ from the reference read, third test | 7 | 207 | 3.4 | 1.4 | 6.8 |

The counts are those of the addendum (part D) and of the decision record (entries 258, 293, 301)†; the program computed the percentages and the intervals. They are differences from a whole-report reference read (the reference reads and the spot checks were both made by Sonnet helper agents†), and the AI's own judgement for the pattern reader. They are no error rates of the kind this check would give. They say which planning column is the likely one: near 1% for program-accepted values, a few percent for the agents' lines, near 10% for the pattern reader. The version of the program readers that made the run's accepted values was not tested on fresh reports†.

### 3.5 The order of processing, and how it is known

- **Tagged facts**: one run of one program per table, one company at a time in ascending company number or in the row order of the company list†; the 131,288 profit values come from one version†. By the AI's reading of the programs' design the order of the companies inside a run does not change a value (not tested)†. The company number stands for the age of the registrant, since lower numbers are older registrants‡.
- **Program readers of the text path**: in ascending company number†, one run each†.
- **Agent spot checks**: in the fixed order file, one line after the other, a faulty file run again before the next line†. The rule that made the order file is not known†. The program `agent_launches_from_transcripts.py` tied each answer to the launch that wrote it†, and `spot-check prompt versions by line.tsv` gives the lines of each prompt version†. From these two, `allocation_and_draw.py` assigns every answer on disk to the prompt version that wrote it:

| companies with an agent answer | tied to a prompt version | of them not settled by the launch time (the latest version that lists the line was taken) |
|---|---|---|
| 1,013 | 1,013 | 0 |

## 4. (c) The strata

### 4.1 The features, why each may change the quality of an extraction, and the part each plays

A feature can be a **stratum** only if it is known for the sampling unit before any check and does not come from the answer that is to be checked. In the text path the unit is the company, so features of single lines cannot be strata; they are **domains**, reported with their own estimate. Counts for every feature are in appendix A; the precision that the sizes give for each domain is in section 5.4.

| Feature | Why it may change the quality | Known for | Part in the set-up of the tables |
|---|---|---|---|
| Product | four different ways of extracting: tags by a cascade of methods; two programs that agree; an agent; fixed patterns | value | the two paths; path groups in the text path |
| Version or method | spot checks: the task file, the tools, the effort, the search hits and the rules changed along the order file (section 4.2). Tagged profit: a cascade of methods, of which 2 and 4 read another line than net income attributable to the owners, and 6 to 9 read a substitute or calculate the value (the frame holds no value of method 5). Pattern reader: how a pick was chosen (in the AI's sample of 15 companies, 0 of 77† picks near a balancing balance sheet were judged wrong, 2 of 10† under the fitting heading and 6 of 20† elsewhere) | company (spot checks), value (others) | stratum: rule epoch (text path), method (tagged path). Domain: how a pattern pick was chosen |
| Item and item group | the definition is plain for the balance totals and doubtful for interest income, physical assets and capital expenditure, where the report may print no single line; the rulings touch revenue and cash from operations | value | domain; every item of a drawn company is read |
| Measure fed | says whether a wrong value can reach a measure of the goal: measures in use (C01 to C04, C07, C10), used by a rule (C11, C12), helpers (H01, H02) | value | domain; a weight if the student wants one (section 6.6) |
| Status | "not disclosed" and "unclear" are judgements about the whole statement; a false "not disclosed" removes a value, a false "found" invents one | value (agent lines) | domain |
| Report form | a 10-Q has three-month and year-to-date columns; a 20-F or 40-F follows other standards, other line names, often another currency, and a 40-F may keep its statements in an exhibit that the text does not hold† | company (text), value (tagged) | stratum, merged where a cell is small (sections 4.5, 4.6) |
| Currency | a missed currency makes every amount of a report wrong in use; correlated with the form | value; taken from the answer itself for agent lines | domain. Not a stratum: for agent lines it is part of the answer to be checked |
| Country group | correlated with form and currency; "unknown" means that no country was found on the cover page, and for the 144 sample reports that none was looked up | company | domain |
| Report size | a long report has more tables that look like the statements; a short one often reports in whole dollars with dashes | company (text) | domain; the expected make-up of the reads is in section 5.2 |
| Period | tagged values of the first years of tagging may differ from the print more often‡; in the text path most agent lines with a period end lie before 2012 (1,510 end before 2010 and 1,823 in 2010 or 2011, appendix A) | value (tagged); from the answer for agent lines | stratum for the largest tagged cell; domain elsewhere. For agent lines the period bucket of the frame is part of the answer to be checked; the filing date of the report is the clean feature |
| Side of the master split | no reason to expect a difference; it matters for what may be done with a finding (section 8.3) | company | chosen with `--side` |
| Processing order | only if something drifted along a run; the boundaries where a rule changed are the rule epochs | company (spot checks) | the epochs; a further cut on request (section 4.3) |
| Use for the goal: price symbol, economy tier, last report | does not change the quality; it says whether a value can enter the analysis at all | company | stratum read whole for the price symbol; domain for the two others (section 4.4) |

### 4.2 Where the method changed between companies: three ways to cut the spot-check run

The addendum (part B) lists the boundaries. The program finds the same 15 prompt versions in the table of prompt versions and ties every answer to one of them:

| prompt version (lines of the order file) | task file | effort passed | launches | companies whose answer on disk it wrote | training side | test side | agent lines | companies with a price symbol | rule epoch | version |
|---|---|---|---|---|---|---|---|---|---|---|
| p01 lines 1-30 | v1 first task file | (not given) | 30 | 26 | 22 | 4 | 135 | 1 | e1 first task file | v1 |
| p02 lines 31-50 | v1 first task file | (not given) | 20 | 16 | 13 | 3 | 93 | 1 | e1 first task file | v1 |
| p03 lines 31 | v2 one at a time, no limit | (not given) | 1 | 1 | 1 | 0 | 3 | 1 | e2 second task file | v2 |
| p04 lines 2, 20, 34 | v2 one at a time, no limit | (not given) | 3 | 3 | 3 | 0 | 23 | 0 | e2 second task file | v2 |
| p05 lines 3, 11, 38-39, 51-113 | v2 one at a time, no limit | (not given) | 67 | 67 | 51 | 16 | 355 | 5 | e2 second task file | v2 |
| p06 lines 114-170 | v2 one at a time, no limit | (not given) | 57 | 57 | 42 | 15 | 319 | 4 | e2 second task file | v2 |
| p07 lines 171-191 | v2 one at a time, no limit | (not given) | 21 | 21 | 17 | 4 | 99 | 0 | e2 second task file | v2 |
| p08 lines 192 | v2 one at a time, no limit | (not given) | 1 | 1 | 1 | 0 | 8 | 0 | e3 second task file, proportion rule | v2 |
| p09 lines 193-238 | v2 one at a time, no limit | (not given) | 46 | 46 | 34 | 12 | 254 | 4 | e3 second task file, proportion rule | v2 |
| p10 lines 239-242 | v3 with search hits | high | 4 | 4 | 2 | 2 | 26 | 0 | e4 third task file, interim bank rule | v3a |
| p11 lines 243-246 | v3 with search hits | high | 4 | 4 | 4 | 0 | 24 | 0 | e4 third task file, interim bank rule | v3a |
| p12 lines 247-253 | v3 with search hits | high | 7 | 7 | 6 | 1 | 39 | 2 | e5 third task file, bank ruling | v3a |
| p13 lines 254-874 | v3 with search hits | high, max | 621 | 621 | 501 | 120 | 3,344 | 52 | e5 third task file, bank ruling | v3a |
| p14 lines 875-878 | v3 with search hits | high | 4 | 4 | 3 | 1 | 22 | 2 | e5 third task file, bank ruling | v3a |
| p15 lines 879-1013 | v3 with search hits | high | 135 | 135 | 95 | 40 | 731 | 12 | e6 third task file, company number for N | v3b |
| all prompt versions |  |  | 1,021 | 1,013 | 795 | 218 | 5,475 | 84 |  |  |

The eight lines run again (2, 3, 11, 20, 31, 34, 38, 39) belong to the prompt versions that wrote the answer on disk. Lines 254 to 874 include line 477, which ran at effort max†.

Not every boundary changed what an agent takes as the value. Four changed only the form of the answer ("exactly 10 tab-separated cells", item names from the request's headings, "9 tabs per line", an item not found is never left out†), and two only the way the prompt gives the company number (from line 875 and from line 879†). **My judgement:** the boundaries of substance are those of the table below, which I call rule epochs; the grouping is mine, from the addendum's description of what changed†. The boundary at line 879 is kept as an epoch (e6) although only the wording changed there, because the first fact sheet counts it as a version (v3b).

| rule epoch | lowest line | highest line | companies | training side | test side | agent lines | companies with a price symbol |
|---|---|---|---|---|---|---|---|
| e1 first task file | 1 | 50 | 42 | 35 | 7 | 228 | 2 |
| e2 second task file | 2 | 191 | 149 | 114 | 35 | 799 | 10 |
| e3 second task file, proportion rule | 192 | 238 | 47 | 35 | 12 | 262 | 4 |
| e4 third task file, interim bank rule | 239 | 246 | 8 | 6 | 2 | 50 | 0 |
| e5 third task file, bank ruling | 247 | 878 | 632 | 510 | 122 | 3,405 | 56 |
| e6 third task file, company number for N | 879 | 1,013 | 135 | 95 | 40 | 731 | 12 |

- e1: first task file; Read, Grep and Write tools; a guide of about 1,200† rows read; batches of 20†.
- e2: second task file; one company at a time; no limit on how much is read†.
- e3: the same, with the meaning of "proportionate" (no thousands more rows for one item; answer "not disclosed" or "unclear", entry 324†).
- e4: third task file; Read and Write only; effort high; the search-hit file in its first writing; the interim rule for bank revenue (entry 336†).
- e5: the search hits written again; the ruling on bank revenue in force (entry 344†).
- e6: the same files; the prompt gives the company number for N†.

The options, with what follows from each (numbers for size B on the training side are in section 5.7):

| Cut (`--agent-strata`) | Groups | What follows |
|---|---|---|
| `versions` | v1, v2, v3a, v3b, as in the first fact sheet | fewest strata. The proportion rule (e3) and the interim rule (e4) are not strata: the six training-side companies of e4 are expected to give 0.6 companies read, so the only answers made under the interim rule may not be seen at all |
| `epochs` (used for the tables) | e1 to e6 | every boundary of substance is a stratum; e4 is read whole (6 companies on the training side, 8 on both sides); 24 strata instead of 21 |
| `prompts` | the 15 prompt versions | every prompt version is a stratum, and the seven with at most 8 companies are read whole, among them the companies of lines 875 to 878, whose prompt gave the line number where the company number belongs†; 35 strata; 277 reads instead of 266; the large versions get fewer reads each |

A group of at most 8 companies is read whole in every cut (`--read-whole-up-to`).

### 4.3 The order of processing: options

Inside a prompt version every agent got the same prompt text†, each in a launch of its own, and the order file looks random†. A drift inside a version is therefore not to be expected, and a draw at random spreads over the lines in expectation. The run had two interruptions: the pause for the review after line 238 and the stop at the usage limit after line 510†. The first is a boundary of the epochs; the second lies inside e5.

| stretch of the run | lowest line | highest line | companies | training side | test side | agent lines | companies with a price symbol |
|---|---|---|---|---|---|---|---|
| lines 1 to 238 | 1 | 238 | 238 | 184 | 54 | 1,289 | 16 |
| lines 239 to 510 | 239 | 510 | 272 | 216 | 56 | 1,426 | 21 |
| lines 511 and later | 511 | 1,013 | 503 | 395 | 108 | 2,760 | 47 |

| Option | What follows |
|---|---|
| The order is only recorded (used for the tables) | the line of the order file stands in the sample file for every drawn company; a trend can be looked at afterwards. The three stretches above are reported as domains (section 5.4) |
| A cut after a line (`--order-breaks 510`) | e5 becomes two groups of strata, lines to 510 and lines from 511; 28 strata instead of 24 at the same number of reads; both halves are sure to be read in proportion; the half-widths for the whole stay the same to the first decimal (section 5.7) |

For the tagged path and the program readers the order is the company number. The program reports thirds of the companies by company number as a domain (sections 5.4 and 5.5). My judgement: a stratum is not needed there, because one version of one program made each table.

### 4.4 Whether a value can serve the research goal: options

The goal relates price changes to profitability and to economic indicators of a company's jurisdiction, in the window January 2010 to December 2025†. A value can serve it only if the company can get prices and economy data and if the item feeds a measure. The program counts three features of the company and one of the value:

- **price symbol**: the company's number stands in the ticker key;
- **economy tier** of the address country: monthly, quarterly, yearly, none, or no country known (tiers of `economic data on disk by country.tsv`);
- **last periodic report in 2010 or 2011**: the company stopped reporting early in the window;
- **measure fed** by the item (section 4.1).

| group of companies | side | companies | with a price symbol | economy tier of the address country: monthly | quarterly | yearly | none | no country known | last periodic report in 2010 or 2011 | with a price symbol and economy data on disk |
|---|---|---|---|---|---|---|---|---|---|---|
| agent | training | 795 | 67 | 537 | 165 | 5 | 0 | 88 | 598 | 59 |
| agent | test | 218 | 17 | 143 | 49 | 5 | 1 | 20 | 159 | 17 |
| agent | both sides | 1,013 | 84 | 680 | 214 | 10 | 1 | 108 | 757 | 76 |
| accepted only | training | 557 | 33 | 406 | 86 | 5 | 2 | 58 | 452 | 31 |
| accepted only | test | 130 | 6 | 89 | 31 | 3 | 0 | 7 | 96 | 6 |
| accepted only | both sides | 687 | 39 | 495 | 117 | 8 | 2 | 65 | 548 | 37 |
| pattern only, in run | training | 132 | 19 | 59 | 50 | 1 | 0 | 22 | 71 | 13 |
| pattern only, in run | test | 35 | 3 | 19 | 12 | 0 | 0 | 4 | 18 | 1 |
| pattern only, in run | both sides | 167 | 22 | 78 | 62 | 1 | 0 | 26 | 89 | 14 |
| pattern only, sample report | training | 127 | 8 | 0 | 0 | 0 | 0 | 127 | 105 | 0 |
| pattern only, sample report | test | 17 | 0 | 0 | 0 | 0 | 0 | 17 | 15 | 0 |
| pattern only, sample report | both sides | 144 | 8 | 0 | 0 | 0 | 0 | 144 | 120 | 0 |
| tagged profit | training | 12,455 | 7,121 | 10,002 | 2,118 | 217 | 49 | 69 | 65 | 7,034 |
| tagged profit | test | 3,117 | 1,846 | 2,521 | 506 | 63 | 11 | 16 | 16 | 1,827 |
| tagged profit | both sides | 15,572 | 8,967 | 12,523 | 2,624 | 280 | 60 | 85 | 81 | 8,861 |

| group of companies | product counted | side | values | values of companies with a price symbol | values of a measure in use | values of a measure in use of companies with a price symbol |
|---|---|---|---|---|---|---|
| agent | agent_spot_check | training | 4,371 | 414 | 2,291 | 222 |
| agent | agent_spot_check | test | 1,104 | 97 | 564 | 49 |
| agent | agent_spot_check | both sides | 5,475 | 511 | 2,855 | 271 |
| accepted only | program_accepted | training | 2,756 | 192 | 1,651 | 118 |
| accepted only | program_accepted | test | 641 | 26 | 381 | 13 |
| accepted only | program_accepted | both sides | 3,397 | 218 | 2,032 | 131 |
| pattern only, in run | pattern_reader | training | 1,026 | 148 | 657 | 90 |
| pattern only, in run | pattern_reader | test | 275 | 27 | 171 | 17 |
| pattern only, in run | pattern_reader | both sides | 1,301 | 175 | 828 | 107 |
| pattern only, sample report | pattern_reader | training | 1,017 | 60 | 657 | 39 |
| pattern only, sample report | pattern_reader | test | 131 | 0 | 85 | 0 |
| pattern only, sample report | pattern_reader | both sides | 1,148 | 60 | 742 | 39 |
| tagged profit | tagged_profit | training | 104,430 | 71,408 | 104,430 | 71,408 |
| tagged profit | tagged_profit | test | 26,858 | 19,064 | 26,858 | 19,064 |
| tagged profit | tagged_profit | both sides | 131,288 | 90,472 | 131,288 | 90,472 |

Three things stand out. First, the price symbol is the binding feature in the text path: 67 of the 795 training-side companies with an agent answer have one, and 84 of 1,013 on both sides. Second, by the address few companies lack economy data: among the 1,013 answered companies 1 is in the tier "none" and 108 have no country known, which is a gap of the lookup and not of the data. Third, in the tagged path 7,121 of 12,455 training-side companies have a symbol, and they hold 71,408 of the 104,430 values.

The ticker key is not final for this purpose. Its record says that of the delisted stocks from 2010 on, 3,302† were tied to no company and 133† to several by the name rule, and the fetch of all prices is not ordered†. A company without a symbol today may get one.

| Option (`--goal`) | What it does | What follows (size B, training side) |
|---|---|---|
| `ignore` | the features are only reported | 166 reads. About 9 of the 67 agent companies with a price symbol are expected among them (55 lines), so the half-width for the values that can serve the goal is 9.5 points at 5% |
| `strata` | the price symbol cuts the strata of both paths; inside a stratum of the tagged path the two parts are sampled in proportion to their values; `--symbol-weight 2` makes a company or value with a symbol twice as likely | 170 reads; 13 such companies expected with weight 1 and 19 with weight 2 (half-width 8.4 and 6.1 points) |
| `whole` (used for the tables) | as `strata`, and in the text path the companies with a price symbol of the agent groups and of "accepted only" are read whole, on top of the reads drawn at random | 266 reads, of which 106 in strata read whole (the 100 companies with a symbol and the 6 of e4). The 414 agent lines and 381 accepted values of companies with a symbol carry no sampling error. The other companies are sampled as before |
| `eligible` | only companies with a price symbol are in the frame of both paths | 100 reads: all 67 companies with an agent answer and all 33 of "accepted only". Nothing is learned about the other companies, so differences between versions or epochs cannot be judged (v1 would rest on 2 companies), and a company that gets a symbol later is unchecked. In the tagged path the 150 values are drawn from the 71,408 of companies with a symbol |

**My judgement:** `whole` is the one setting that serves both aims the student named, the quality of the methods and the use for the goal, and it does so for 100 more reads than `ignore`. It is still the student's choice, and it rests on today's ticker key.

The economy tier and the last report are reported as domains. My judgement: neither should restrict the frame, because "no country known" is a gap of the lookup, and because a company that stopped reporting in 2010 or 2011 can still have prices for part of the window.

A weight is a third way to bring the goal in; it does not change the draw and is described in section 6.6.

### 4.5 The strata of the text path in the set-up of the tables, and the cells that were merged

Groups are the path groups of section 3.1, with the agent companies cut by rule epoch, and the agent groups and "accepted only" cut by the price symbol. A group that is not read whole is cut by report form under one rule (`merge_forms` in the program, `--min-stratum-companies`, 12 in the tables):

1. 20-F and 40-F are always one stratum (on the training side no 40-F cell has more than 16 companies, appendix B; both are annual reports of filers from outside the United States‡).
2. A 10-Q cell below 12 companies joins the 10-K cell.
3. If the cell of 20-F and 40-F, or the cell of 10-K and 10-Q together, is still below 12, the whole group is one stratum "all forms".

On the training side, among the companies without a price symbol, this merges the forms of e1 (24 companies with form 10-K, 6 with 10-Q and 3 with 20-F), of e3 (25, 5 and 3) and of e6 (64 with 10-K, 12 with 10-Q, 8 with 20-F and 2 with 40-F), and keeps three form strata for e2, e5 and "accepted only". The cells and where each went are in appendix B. The strata:

| stratum | companies | agent_spot_check values | program_accepted values | pattern_reader values | small report | medium | large | address in the United States | in another country | country unknown | companies with a price symbol |
|---|---|---|---|---|---|---|---|---|---|---|---|
| agent e1 first task file, no price symbol / all forms | 33 | 180 | 117 | 264 | 4 | 12 | 17 | 25 | 6 | 2 | 0 |
| agent e1 first task file, with a price symbol / all forms | 2 | 18 | 0 | 17 | 0 | 0 | 2 | 0 | 2 | 0 | 2 |
| agent e2 second task file, no price symbol / 10-K | 76 | 362 | 322 | 615 | 10 | 19 | 47 | 65 | 5 | 6 | 0 |
| agent e2 second task file, no price symbol / 10-Q | 12 | 62 | 46 | 89 | 3 | 7 | 2 | 9 | 2 | 1 | 0 |
| agent e2 second task file, no price symbol / 20-F or 40-F | 17 | 128 | 25 | 145 | 0 | 2 | 15 | 1 | 9 | 7 | 0 |
| agent e2 second task file, with a price symbol / all forms | 9 | 55 | 26 | 74 | 0 | 1 | 8 | 4 | 4 | 1 | 9 |
| agent e3 second task file, proportion rule, no price symbol / all forms | 33 | 188 | 109 | 270 | 5 | 8 | 20 | 26 | 7 | 0 | 0 |
| agent e3 second task file, proportion rule, with a price symbol / all forms | 2 | 2 | 16 | 19 | 0 | 0 | 2 | 1 | 0 | 1 | 2 |
| agent e4 third task file, interim bank rule, no price symbol / all forms | 6 | 42 | 12 | 46 | 2 | 1 | 3 | 3 | 3 | 0 | 0 |
| agent e5 third task file, bank ruling, no price symbol / 10-K | 336 | 1,682 | 1,342 | 2,706 | 41 | 93 | 202 | 265 | 42 | 29 | 0 |
| agent e5 third task file, bank ruling, no price symbol / 10-Q | 52 | 259 | 209 | 414 | 23 | 19 | 10 | 38 | 7 | 7 | 0 |
| agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | 77 | 573 | 120 | 636 | 0 | 3 | 74 | 3 | 56 | 18 | 0 |
| agent e5 third task file, bank ruling, with a price symbol / all forms | 45 | 290 | 115 | 356 | 1 | 11 | 33 | 32 | 8 | 5 | 45 |
| agent e6 third task file, company number for N, no price symbol / all forms | 86 | 481 | 293 | 712 | 11 | 19 | 56 | 60 | 16 | 10 | 0 |
| agent e6 third task file, company number for N, with a price symbol / all forms | 9 | 49 | 32 | 81 | 0 | 0 | 9 | 5 | 3 | 1 | 9 |
| accepted only, no price symbol / 10-K | 410 | 0 | 2,103 | 3,414 | 49 | 121 | 240 | 326 | 42 | 42 | 0 |
| accepted only, no price symbol / 10-Q | 64 | 0 | 276 | 494 | 23 | 31 | 10 | 49 | 11 | 4 | 0 |
| accepted only, no price symbol / 20-F or 40-F | 50 | 0 | 185 | 427 | 0 | 7 | 43 | 1 | 39 | 10 | 0 |
| accepted only, with a price symbol / all forms | 33 | 0 | 192 | 301 | 0 | 3 | 30 | 30 | 1 | 2 | 33 |
| pattern only, in run / 10-K or 10-Q | 70 | 0 | 0 | 521 | 10 | 20 | 40 | 59 | 4 | 7 | 7 |
| pattern only, in run / 20-F or 40-F | 62 | 0 | 0 | 505 | 0 | 1 | 61 | 0 | 47 | 15 | 12 |
| pattern only, sample report / 10-K | 88 | 0 | 0 | 693 | 9 | 26 | 53 | 0 | 0 | 88 | 5 |
| pattern only, sample report / 10-Q | 18 | 0 | 0 | 139 | 4 | 11 | 3 | 0 | 0 | 18 | 1 |
| pattern only, sample report / 20-F or 40-F | 21 | 0 | 0 | 185 | 0 | 0 | 21 | 0 | 0 | 21 | 2 |

Every stratum of the agent groups and of "accepted only" has at least 12 companies or is read whole. The two smallest sampled strata, the 10-Q stratum of e2 (12 companies) and the 20-F or 40-F stratum of e2 (17), get 2 to 9 reads depending on the size; their own intervals are wide (section 5.3), and they are there to keep the forms in proportion.

The companies with pattern-reader picks only get no read unless the student asks (`--pattern-only-reads`). My judgement: whether that product is still in use is not settled†, the 144 sample reports already have reference reads†, and the pattern reader's picks of every drawn company are checked by the same read anyway (2,201 pattern-reader lines under size B).

### 4.6 The strata of the tagged path, and the cells that were merged

Cells are method group (1, 2, 3, 4, 5 to 9) by form group (10-K; 20-F or 40-F; amendment, transition report or other form) by period group (fiscal year end to 2011; 2012 to 2020; 2021 to 2026). The full list of cells is in appendix C. The merges are fixed in the program (`tagged_stratum`):

- Methods 5 to 9 are one stratum whatever the form and period (169 values on the training side, 212 on both†). They are the substitutes and the calculated values.
- Amendments and transition reports of methods 1 to 4 are one stratum (2,391 values): a value whose first filing is an amendment may be a restated one.
- Methods 3 and 4 are one stratum each; method 2 is cut by form; method 1 with form 20-F or 40-F is one stratum.
- Only the largest cell, method 1 with form 10-K, is cut by period.

That gives 10 strata. With `--goal strata` or `whole` each is cut in two by the price symbol (20 strata), and the number of a stratum is shared between its two parts in proportion to their values, at least 2 each.

## 5. (d) Allocation

### 5.1 The rule

- **Sizes.** A, B and C stand for 60, 160 and 400 report texts drawn at random and 60, 150 and 300 tagged filings, on the training side. For the test side or for both sides together the numbers are scaled by the number of companies (text path) or values (tagged path). Strata that are read whole come on top. Any other numbers can be given with `--text-reads` and `--tagged-reads`.
- **Between groups: square roots.** A group's share of the reads drawn at random is in proportion to the square root of the number of its own values (agent lines for an agent group, accepted values for "accepted only"). Equal shares would be best for comparing groups and shares in proportion to the values best for the rate of the whole; the square root lies between (`--power` 0, 1 or 0.5; section 5.7 shows all three).
- **Inside a group**: in proportion to the companies of its form strata, at least 2 per stratum, never more than the stratum holds.
- **Tagged path**: the same rule over the 10 strata, at least 4 values per stratum.
- Whole numbers by largest remainders.

### 5.2 Sizes A, B and C: reads per stratum of the text path (training side)

| stratum | how it is read | companies | reports to read: A | B | C | expected agent_spot_check lines: A | B | C | expected program_accepted lines: A | B | C |
|---|---|---|---|---|---|---|---|---|---|---|---|
| agent e1 first task file, no price symbol / all forms | drawn at random | 33 | 4 | 12 | 31 | 22 | 65 | 169 | 14 | 43 | 110 |
| agent e1 first task file, with a price symbol / all forms | read whole | 2 | 2 | 2 | 2 | 18 | 18 | 18 | 0 | 0 | 0 |
| agent e2 second task file, no price symbol / 10-K | drawn at random | 76 | 6 | 16 | 39 | 29 | 76 | 186 | 25 | 68 | 165 |
| agent e2 second task file, no price symbol / 10-Q | drawn at random | 12 | 2 | 2 | 6 | 10 | 10 | 31 | 8 | 8 | 23 |
| agent e2 second task file, no price symbol / 20-F or 40-F | drawn at random | 17 | 2 | 4 | 9 | 15 | 30 | 68 | 3 | 6 | 13 |
| agent e2 second task file, with a price symbol / all forms | read whole | 9 | 9 | 9 | 9 | 55 | 55 | 55 | 26 | 26 | 26 |
| agent e3 second task file, proportion rule, no price symbol / all forms | drawn at random | 33 | 5 | 13 | 32 | 28 | 74 | 182 | 17 | 43 | 106 |
| agent e3 second task file, proportion rule, with a price symbol / all forms | read whole | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 16 | 16 | 16 |
| agent e4 third task file, interim bank rule, no price symbol / all forms | read whole | 6 | 6 | 6 | 6 | 42 | 42 | 42 | 12 | 12 | 12 |
| agent e5 third task file, bank ruling, no price symbol / 10-K | drawn at random | 336 | 12 | 33 | 84 | 60 | 165 | 420 | 48 | 132 | 336 |
| agent e5 third task file, bank ruling, no price symbol / 10-Q | drawn at random | 52 | 2 | 5 | 13 | 10 | 25 | 65 | 8 | 20 | 52 |
| agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | drawn at random | 77 | 3 | 8 | 19 | 22 | 60 | 141 | 5 | 12 | 30 |
| agent e5 third task file, bank ruling, with a price symbol / all forms | read whole | 45 | 45 | 45 | 45 | 290 | 290 | 290 | 115 | 115 | 115 |
| agent e6 third task file, company number for N, no price symbol / all forms | drawn at random | 86 | 7 | 20 | 51 | 39 | 112 | 285 | 24 | 68 | 174 |
| agent e6 third task file, company number for N, with a price symbol / all forms | read whole | 9 | 9 | 9 | 9 | 49 | 49 | 49 | 32 | 32 | 32 |
| accepted only, no price symbol / 10-K | drawn at random | 410 | 13 | 37 | 91 | 0 | 0 | 0 | 67 | 190 | 467 |
| accepted only, no price symbol / 10-Q | drawn at random | 64 | 2 | 6 | 14 | 0 | 0 | 0 | 9 | 26 | 60 |
| accepted only, no price symbol / 20-F or 40-F | drawn at random | 50 | 2 | 4 | 11 | 0 | 0 | 0 | 7 | 15 | 41 |
| accepted only, with a price symbol / all forms | read whole | 33 | 33 | 33 | 33 | 0 | 0 | 0 | 192 | 192 | 192 |
| pattern only, in run / 10-K or 10-Q | not read | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pattern only, in run / 20-F or 40-F | not read | 62 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pattern only, sample report / 10-K | not read | 88 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pattern only, sample report / 10-Q | not read | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pattern only, sample report / 20-F or 40-F | not read | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all strata |  | 1,611 | 166 | 266 | 506 | 692 | 1,074 | 2,004 | 627 | 1,023 | 1,969 |

The expected make-up of the 266 companies of size B by features that are no strata:

| feature | value | companies in the strata | expected among the companies read |
|---|---|---|---|
| size_bucket | small | 195 | 24.4 |
| size_bucket | medium | 415 | 59.2 |
| size_bucket | large | 1,001 | 182.4 |
| country_group | United States | 1,002 | 187.8 |
| country_group | other country | 314 | 51.7 |
| country_group | unknown | 295 | 26.5 |
| report_form | 10-K | 1,169 | 198.5 |
| report_form | 10-Q | 174 | 21.9 |
| report_form | 20-F | 225 | 37.7 |
| report_form | 40-F | 43 | 7.9 |
| side | training | 1,611 | 266.0 |
| side | test | 0 | 0.0 |
| price symbol | a symbol in the ticker key | 127 | 100.0 |
| price symbol | no symbol in the ticker key | 1,484 | 166.0 |
| economy tier | monthly | 1,002 | 187.8 |
| economy tier | quarterly | 301 | 50.4 |
| economy tier | yearly | 11 | 1.2 |
| economy tier | none | 2 | 0.2 |
| economy tier | no country known | 295 | 26.5 |
| last periodic report | 2010 or 2011 | 1,226 | 188.3 |
| last periodic report | 2012 or later | 385 | 77.7 |

### 5.3 Expected precision per stratum

For each stratum the tables give the expected lines of the group's own product, the design effect at a correlation of 0.1, the effective lines (with the correction for the share of the stratum that is read), the half-width of a 95% Clopper-Pearson interval when the error rate is 2%, 5% or 10%, and the upper end of the interval if no error is found. The program also prints the half-width at 1%.

Size A:

| stratum | product | values in the stratum | reports to read | expected lines | design effect | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|---|
| agent e1 first task file, no price symbol / all forms | agent_spot_check | 180 | 4 | 22 | 1.56 | 16 | 12.0 | 14.3 | 17.3 | 20.7 |
| agent e1 first task file, with a price symbol / all forms | agent_spot_check | 18 | 2 | 18 | 1.80 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e2 second task file, no price symbol / 10-K | agent_spot_check | 362 | 6 | 29 | 1.52 | 20 | 10.0 | 12.2 | 15.1 | 16.5 |
| agent e2 second task file, no price symbol / 10-Q | agent_spot_check | 62 | 2 | 10 | 1.56 | 8 | 20.0 | 22.0 | 24.9 | 37.1 |
| agent e2 second task file, no price symbol / 20-F or 40-F | agent_spot_check | 128 | 2 | 15 | 1.71 | 10 | 17.0 | 19.1 | 22.1 | 30.9 |
| agent e2 second task file, with a price symbol / all forms | agent_spot_check | 55 | 9 | 55 | 1.60 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e3 second task file, proportion rule, no price symbol / all forms | agent_spot_check | 188 | 5 | 28 | 1.60 | 21 | 9.8 | 12.0 | 14.8 | 16.1 |
| agent e3 second task file, proportion rule, with a price symbol / all forms | agent_spot_check | 2 | 2 | 2 | 1.00 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e4 third task file, interim bank rule, no price symbol / all forms | agent_spot_check | 42 | 6 | 42 | 1.64 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e5 third task file, bank ruling, no price symbol / 10-K | agent_spot_check | 1,682 | 12 | 60 | 1.53 | 41 | 6.1 | 8.1 | 10.3 | 8.7 |
| agent e5 third task file, bank ruling, no price symbol / 10-Q | agent_spot_check | 259 | 2 | 10 | 1.49 | 7 | 22.0 | 23.9 | 26.8 | 41.3 |
| agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | agent_spot_check | 573 | 3 | 22 | 1.70 | 14 | 13.5 | 15.7 | 18.7 | 23.6 |
| agent e5 third task file, bank ruling, with a price symbol / all forms | agent_spot_check | 290 | 45 | 290 | 1.66 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e6 third task file, company number for N, no price symbol / all forms | agent_spot_check | 481 | 7 | 39 | 1.57 | 27 | 8.1 | 10.3 | 12.9 | 12.7 |
| agent e6 third task file, company number for N, with a price symbol / all forms | agent_spot_check | 49 | 9 | 49 | 1.58 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| accepted only, no price symbol / 10-K | program_accepted | 2,103 | 13 | 67 | 1.51 | 46 | 5.6 | 7.6 | 9.7 | 7.8 |
| accepted only, no price symbol / 10-Q | program_accepted | 276 | 2 | 9 | 1.44 | 6 | 23.8 | 25.6 | 28.4 | 45.0 |
| accepted only, no price symbol / 20-F or 40-F | program_accepted | 185 | 2 | 7 | 1.41 | 5 | 25.7 | 27.4 | 30.1 | 49.0 |
| accepted only, with a price symbol / all forms | program_accepted | 192 | 33 | 192 | 1.56 | all read | 0.0 | 0.0 | 0.0 | 0.0 |

Size B:

| stratum | product | values in the stratum | reports to read | expected lines | design effect | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|---|
| agent e1 first task file, no price symbol / all forms | agent_spot_check | 180 | 12 | 65 | 1.56 | 66 | 4.4 | 6.1 | 8.0 | 5.4 |
| agent e1 first task file, with a price symbol / all forms | agent_spot_check | 18 | 2 | 18 | 1.80 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e2 second task file, no price symbol / 10-K | agent_spot_check | 362 | 16 | 76 | 1.52 | 63 | 4.5 | 6.2 | 8.1 | 5.6 |
| agent e2 second task file, no price symbol / 10-Q | agent_spot_check | 62 | 2 | 10 | 1.56 | 8 | 20.0 | 22.0 | 24.9 | 37.1 |
| agent e2 second task file, no price symbol / 20-F or 40-F | agent_spot_check | 128 | 4 | 30 | 1.71 | 23 | 9.1 | 11.3 | 14.1 | 14.8 |
| agent e2 second task file, with a price symbol / all forms | agent_spot_check | 55 | 9 | 55 | 1.60 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e3 second task file, proportion rule, no price symbol / all forms | agent_spot_check | 188 | 13 | 74 | 1.60 | 76 | 4.0 | 5.6 | 7.4 | 4.7 |
| agent e3 second task file, proportion rule, with a price symbol / all forms | agent_spot_check | 2 | 2 | 2 | 1.00 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e4 third task file, interim bank rule, no price symbol / all forms | agent_spot_check | 42 | 6 | 42 | 1.64 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e5 third task file, bank ruling, no price symbol / 10-K | agent_spot_check | 1,682 | 33 | 165 | 1.53 | 120 | 3.0 | 4.4 | 5.8 | 3.0 |
| agent e5 third task file, bank ruling, no price symbol / 10-Q | agent_spot_check | 259 | 5 | 25 | 1.49 | 18 | 10.8 | 13.0 | 15.9 | 18.1 |
| agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | agent_spot_check | 573 | 8 | 60 | 1.70 | 39 | 6.3 | 8.3 | 10.6 | 9.0 |
| agent e5 third task file, bank ruling, with a price symbol / all forms | agent_spot_check | 290 | 45 | 290 | 1.66 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e6 third task file, company number for N, no price symbol / all forms | agent_spot_check | 481 | 20 | 112 | 1.57 | 93 | 3.6 | 5.0 | 6.6 | 3.9 |
| agent e6 third task file, company number for N, with a price symbol / all forms | agent_spot_check | 49 | 9 | 49 | 1.58 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| accepted only, no price symbol / 10-K | program_accepted | 2,103 | 37 | 190 | 1.51 | 138 | 2.8 | 4.0 | 5.4 | 2.6 |
| accepted only, no price symbol / 10-Q | program_accepted | 276 | 6 | 26 | 1.44 | 20 | 10.2 | 12.5 | 15.3 | 17.0 |
| accepted only, no price symbol / 20-F or 40-F | program_accepted | 185 | 4 | 15 | 1.41 | 11 | 15.4 | 17.5 | 20.6 | 27.6 |
| accepted only, with a price symbol / all forms | program_accepted | 192 | 33 | 192 | 1.56 | all read | 0.0 | 0.0 | 0.0 | 0.0 |

Size C:

| stratum | product | values in the stratum | reports to read | expected lines | design effect | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|---|
| agent e1 first task file, no price symbol / all forms | agent_spot_check | 180 | 31 | 169 | 1.56 | 1,786 | 0.7 | 1.0 | 1.4 | 0.2 |
| agent e1 first task file, with a price symbol / all forms | agent_spot_check | 18 | 2 | 18 | 1.80 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e2 second task file, no price symbol / 10-K | agent_spot_check | 362 | 39 | 186 | 1.52 | 251 | 2.0 | 2.9 | 3.9 | 1.5 |
| agent e2 second task file, no price symbol / 10-Q | agent_spot_check | 62 | 6 | 31 | 1.56 | 40 | 6.2 | 8.2 | 10.5 | 8.9 |
| agent e2 second task file, no price symbol / 20-F or 40-F | agent_spot_check | 128 | 9 | 68 | 1.71 | 84 | 3.8 | 5.3 | 7.0 | 4.3 |
| agent e2 second task file, with a price symbol / all forms | agent_spot_check | 55 | 9 | 55 | 1.60 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e3 second task file, proportion rule, no price symbol / all forms | agent_spot_check | 188 | 32 | 182 | 1.60 | 3,760 | 0.5 | 0.7 | 1.0 | 0.1 |
| agent e3 second task file, proportion rule, with a price symbol / all forms | agent_spot_check | 2 | 2 | 2 | 1.00 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e4 third task file, interim bank rule, no price symbol / all forms | agent_spot_check | 42 | 6 | 42 | 1.64 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e5 third task file, bank ruling, no price symbol / 10-K | agent_spot_check | 1,682 | 84 | 420 | 1.53 | 367 | 1.6 | 2.4 | 3.2 | 1.0 |
| agent e5 third task file, bank ruling, no price symbol / 10-Q | agent_spot_check | 259 | 13 | 65 | 1.49 | 58 | 4.8 | 6.6 | 8.5 | 6.2 |
| agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | agent_spot_check | 573 | 19 | 141 | 1.70 | 111 | 3.2 | 4.6 | 6.0 | 3.3 |
| agent e5 third task file, bank ruling, with a price symbol / all forms | agent_spot_check | 290 | 45 | 290 | 1.66 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent e6 third task file, company number for N, no price symbol / all forms | agent_spot_check | 481 | 51 | 285 | 1.57 | 445 | 1.4 | 2.1 | 2.9 | 0.8 |
| agent e6 third task file, company number for N, with a price symbol / all forms | agent_spot_check | 49 | 9 | 49 | 1.58 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| accepted only, no price symbol / 10-K | program_accepted | 2,103 | 91 | 467 | 1.51 | 397 | 1.5 | 2.3 | 3.1 | 0.9 |
| accepted only, no price symbol / 10-Q | program_accepted | 276 | 14 | 60 | 1.44 | 54 | 5.1 | 6.9 | 8.9 | 6.7 |
| accepted only, no price symbol / 20-F or 40-F | program_accepted | 185 | 11 | 41 | 1.41 | 37 | 6.5 | 8.5 | 10.9 | 9.5 |
| accepted only, with a price symbol / all forms | program_accepted | 192 | 33 | 192 | 1.56 | all read | 0.0 | 0.0 | 0.0 | 0.0 |

A single form stratum with 2 to 8 reads says little on its own, in every size. The strata are there to control the make-up of the sample; statements are made for groups and for the whole:

| product | group of companies | A: expected lines | half-width at 2% | at 5% | at 10% | upper bound if no error is found | B: expected lines | half-width at 2% | at 5% | at 10% | upper bound if no error is found | C: expected lines | half-width at 2% | at 5% | at 10% | upper bound if no error is found |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agent_spot_check | agent e1 first task file | 40 | 10.4 | 12.7 | 15.6 | 17.5 | 83 | 3.9 | 5.5 | 7.2 | 4.5 | 187 | 0.6 | 0.9 | 1.3 | 0.2 |
| agent_spot_check | agent e2 second task file | 109 | 5.9 | 7.8 | 10.0 | 8.2 | 172 | 3.2 | 4.5 | 6.0 | 3.2 | 340 | 1.4 | 2.1 | 2.9 | 0.8 |
| agent_spot_check | agent e3 second task file, proportion rule | 30 | 9.6 | 11.9 | 14.7 | 15.8 | 76 | 4.0 | 5.5 | 7.3 | 4.6 | 184 | 0.5 | 0.7 | 1.0 | 0.1 |
| agent_spot_check | agent e4 third task file, interim bank rule | 42 | 0.0 | 0.0 | 0.0 | 0.0 | 42 | 0.0 | 0.0 | 0.0 | 0.0 | 42 | 0.0 | 0.0 | 0.0 | 0.0 |
| agent_spot_check | agent e5 third task file, bank ruling | 382 | 4.0 | 5.6 | 7.4 | 4.7 | 540 | 2.1 | 3.1 | 4.2 | 1.7 | 917 | 1.2 | 1.7 | 2.4 | 0.6 |
| agent_spot_check | agent e6 third task file, company number for N | 88 | 7.1 | 9.2 | 11.6 | 10.6 | 161 | 3.2 | 4.5 | 6.0 | 3.2 | 334 | 1.3 | 1.9 | 2.6 | 0.7 |
| agent_spot_check | all companies with an agent answer | 692 | 2.6 | 3.8 | 5.1 | 2.4 | 1,074 | 1.4 | 2.1 | 2.9 | 0.8 | 2,004 | 0.8 | 1.2 | 1.6 | 0.3 |
| program_accepted | accepted only | 275 | 4.4 | 6.1 | 8.0 | 5.5 | 422 | 2.3 | 3.3 | 4.5 | 1.9 | 760 | 1.3 | 1.9 | 2.6 | 0.7 |
| program_accepted | companies with an agent answer | 352 | 3.4 | 4.8 | 6.3 | 3.6 | 600 | 1.8 | 2.7 | 3.6 | 1.2 | 1,209 | 0.9 | 1.4 | 2.0 | 0.4 |
| program_accepted | whole product | 627 | 2.6 | 3.7 | 5.0 | 2.3 | 1,023 | 1.4 | 2.1 | 2.8 | 0.8 | 1,969 | 0.8 | 1.2 | 1.6 | 0.3 |
| pattern_reader | whole product | 1,383 | 1.8 | 2.7 | 3.7 | 1.3 | 2,201 | 1.0 | 1.5 | 2.1 | 0.4 | 4,160 | 0.6 | 0.9 | 1.2 | 0.1 |

A half-width of 0.0 means that every stratum with such values is read whole ("all read" in the other tables), so that no sampling error is left. The pattern reader's whole product covers 84.4% of its values on the training side; the rest belongs to companies with pattern-reader picks only.

How the assumed correlation changes these figures, for size B:

| product | group of companies | correlation within a company | expected lines | effective lines without the population correction | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) | the same bound, a company counted as one line (percent) |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_spot_check | all companies with an agent answer | 0.0 | 1,074 | 607 | 705 | 1.1 | 1.7 | 2.3 | 0.5 | 3.4 |
| agent_spot_check | all companies with an agent answer | 0.1 | 1,074 | 388 | 451 | 1.4 | 2.1 | 2.9 | 0.8 | 3.4 |
| agent_spot_check | all companies with an agent answer | 0.3 | 1,074 | 225 | 262 | 1.9 | 2.8 | 3.8 | 1.4 | 3.4 |
| program_accepted | accepted only | 0.0 | 422 | 264 | 292 | 1.8 | 2.7 | 3.6 | 1.3 | 7.3 |
| program_accepted | accepted only | 0.1 | 422 | 176 | 195 | 2.3 | 3.3 | 4.5 | 1.9 | 7.3 |
| program_accepted | accepted only | 0.3 | 422 | 106 | 117 | 3.1 | 4.4 | 5.8 | 3.1 | 7.3 |
| program_accepted | whole product | 0.0 | 1,023 | 617 | 695 | 1.1 | 1.7 | 2.3 | 0.5 | 3.0 |
| program_accepted | whole product | 0.1 | 1,023 | 418 | 471 | 1.4 | 2.1 | 2.8 | 0.8 | 3.0 |
| program_accepted | whole product | 0.3 | 1,023 | 254 | 286 | 1.8 | 2.7 | 3.6 | 1.3 | 3.0 |
| pattern_reader | whole product | 0.0 | 2,201 | 1,281 | 1,448 | 0.8 | 1.2 | 1.6 | 0.3 | 2.1 |
| pattern_reader | whole product | 0.1 | 2,201 | 731 | 827 | 1.0 | 1.5 | 2.1 | 0.4 | 2.1 |
| pattern_reader | whole product | 0.3 | 2,201 | 393 | 445 | 1.4 | 2.1 | 2.9 | 0.8 | 2.1 |

The last column is the bound that needs no assumption about the correlation: every company counted as a single line.

### 5.4 What each size can and cannot detect

**Each version and each rule epoch on its own.** Size A:

| cut | group | companies on the training side | expected companies read | expected lines | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|
| version | v1 | 35 | 6.0 | 40 | 19 | 10.4 | 12.7 | 15.6 | 17.5 |
| version | v2 | 149 | 26.0 | 139 | 62 | 4.6 | 6.3 | 8.2 | 5.8 |
| version | v3a | 516 | 68.0 | 424 | 79 | 4.0 | 5.5 | 7.2 | 4.6 |
| version | v3b | 95 | 16.0 | 88 | 33 | 7.1 | 9.2 | 11.6 | 10.6 |
| rule epoch | e1 first task file | 35 | 6.0 | 40 | 19 | 10.4 | 12.7 | 15.6 | 17.5 |
| rule epoch | e2 second task file | 114 | 19.0 | 109 | 43 | 5.9 | 7.8 | 10.0 | 8.2 |
| rule epoch | e3 second task file, proportion rule | 35 | 7.0 | 30 | 21 | 9.6 | 11.9 | 14.7 | 15.8 |
| rule epoch | e4 third task file, interim bank rule | 6 | 6.0 | 42 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| rule epoch | e5 third task file, bank ruling | 510 | 62.0 | 382 | 76 | 4.0 | 5.6 | 7.4 | 4.7 |
| rule epoch | e6 third task file, company number for N | 95 | 16.0 | 88 | 33 | 7.1 | 9.2 | 11.6 | 10.6 |

Size B:

| cut | group | companies on the training side | expected companies read | expected lines | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|
| version | v1 | 35 | 14.0 | 83 | 80 | 3.9 | 5.5 | 7.2 | 4.5 |
| version | v2 | 149 | 46.0 | 248 | 171 | 2.5 | 3.6 | 4.8 | 2.1 |
| version | v3a | 516 | 97.0 | 582 | 227 | 2.1 | 3.1 | 4.1 | 1.6 |
| version | v3b | 95 | 29.0 | 161 | 112 | 3.2 | 4.5 | 6.0 | 3.2 |
| rule epoch | e1 first task file | 35 | 14.0 | 83 | 80 | 3.9 | 5.5 | 7.2 | 4.5 |
| rule epoch | e2 second task file | 114 | 31.0 | 172 | 113 | 3.2 | 4.5 | 6.0 | 3.2 |
| rule epoch | e3 second task file, proportion rule | 35 | 15.0 | 76 | 78 | 4.0 | 5.5 | 7.3 | 4.6 |
| rule epoch | e4 third task file, interim bank rule | 6 | 6.0 | 42 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| rule epoch | e5 third task file, bank ruling | 510 | 91.0 | 540 | 221 | 2.1 | 3.1 | 4.2 | 1.7 |
| rule epoch | e6 third task file, company number for N | 95 | 29.0 | 161 | 112 | 3.2 | 4.5 | 6.0 | 3.2 |

Size C:

| cut | group | companies on the training side | expected companies read | expected lines | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|
| version | v1 | 35 | 33.0 | 187 | 2,161 | 0.6 | 0.9 | 1.3 | 0.2 |
| version | v2 | 149 | 97.0 | 524 | 772 | 1.1 | 1.6 | 2.2 | 0.5 |
| version | v3a | 516 | 167.0 | 959 | 684 | 1.1 | 1.7 | 2.3 | 0.5 |
| version | v3b | 95 | 60.0 | 334 | 541 | 1.3 | 1.9 | 2.6 | 0.7 |
| rule epoch | e1 first task file | 35 | 33.0 | 187 | 2,161 | 0.6 | 0.9 | 1.3 | 0.2 |
| rule epoch | e2 second task file | 114 | 63.0 | 340 | 453 | 1.4 | 2.1 | 2.9 | 0.8 |
| rule epoch | e3 second task file, proportion rule | 35 | 34.0 | 184 | 3,840 | 0.5 | 0.7 | 1.0 | 0.1 |
| rule epoch | e4 third task file, interim bank rule | 6 | 6.0 | 42 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| rule epoch | e5 third task file, bank ruling | 510 | 161.0 | 917 | 664 | 1.2 | 1.7 | 2.4 | 0.6 |
| rule epoch | e6 third task file, company number for N | 95 | 60.0 | 334 | 541 | 1.3 | 1.9 | 2.6 | 0.7 |

Size A cannot say much about v1 or e1 (6 companies, half-width 12.7 points at 5%). Size B bounds every version within 3.1 to 5.5 points at 5%. Size C reads almost all companies of e1 and e3 (33 of 35 and 34 of 35), so their sampling error nearly vanishes; what remains is the error of the second reader. With no error found, size B bounds the rate of v1 at 4.5% and that of v3a at 1.6%.

**Differences between versions** (two-sided test of two shares, power 80%, effective lines without the population correction, because a comparison is about the method and not about the values on disk; normal approximation, rough where few errors are expected). Size A:

| pair | the one with more effective lines (held at the base rate) | its effective lines | the other | its effective lines | detectable rate of the other if the base is 2% (percent) | if 5% | if 10% | if 5%, with the level divided by the number of pairs |
|---|---|---|---|---|---|---|---|---|
| v1 against v2 | v2 | 55 | v1 | 17 | 25.5 | 32.3 | 41.4 | 40.4 |
| v1 against v3a | v3a | 75 | v1 | 17 | 23.3 | 30.3 | 39.6 | 37.4 |
| v1 against v3b | v3b | 30 | v1 | 17 | 31.7 | 37.9 | 46.5 | 48.4 |
| v2 against v3a | v3a | 75 | v2 | 55 | 15.6 | 21.3 | 29.3 | 26.8 |
| v2 against v3b | v2 | 55 | v3b | 30 | 21.0 | 27.1 | 35.5 | 34.2 |
| v3a against v3b | v3a | 75 | v3b | 30 | 18.8 | 25.1 | 33.6 | 31.3 |

Size B:

| pair | the one with more effective lines (held at the base rate) | its effective lines | the other | its effective lines | detectable rate of the other if the base is 2% (percent) | if 5% | if 10% | if 5%, with the level divided by the number of pairs |
|---|---|---|---|---|---|---|---|---|
| v1 against v2 | v2 | 128 | v1 | 49 | 13.6 | 19.5 | 27.6 | 23.8 |
| v1 against v3a | v3a | 202 | v1 | 49 | 12.1 | 18.1 | 26.2 | 21.7 |
| v1 against v3b | v3b | 84 | v1 | 49 | 15.5 | 21.4 | 29.4 | 26.6 |
| v2 against v3a | v3a | 202 | v2 | 128 | 9.0 | 14.1 | 21.3 | 16.9 |
| v2 against v3b | v2 | 128 | v3b | 84 | 11.5 | 17.0 | 24.6 | 20.8 |
| v3a against v3b | v3a | 202 | v3b | 84 | 10.1 | 15.5 | 23.0 | 18.6 |

Size C:

| pair | the one with more effective lines (held at the base rate) | its effective lines | the other | its effective lines | detectable rate of the other if the base is 2% (percent) | if 5% | if 10% | if 5%, with the level divided by the number of pairs |
|---|---|---|---|---|---|---|---|---|
| v1 against v2 | v2 | 306 | v1 | 118 | 8.3 | 13.4 | 20.6 | 15.8 |
| v1 against v3a | v3a | 496 | v1 | 118 | 7.6 | 12.6 | 19.8 | 14.7 |
| v1 against v3b | v3b | 207 | v1 | 118 | 9.1 | 14.2 | 21.5 | 17.0 |
| v2 against v3a | v3a | 496 | v2 | 306 | 5.9 | 10.3 | 16.9 | 11.8 |
| v2 against v3b | v2 | 306 | v3b | 207 | 7.1 | 11.9 | 18.7 | 13.9 |
| v3a against v3b | v3a | 496 | v3b | 207 | 6.4 | 11.1 | 17.8 | 12.8 |

Read: under size B, with v3a held at 5%, v1 must be at 18.1% or more to be told apart with a power of 80%; with the level divided by the 6 pairs, at 21.7%. Between v3a and v3b, which differ only in the wording of the prompt, the detectable rate under size B is 15.5% against 5%, and under size C 11.1%. **No size can detect a difference of a few points between two versions.** The reason is the small number of companies in v1 (35 on the training side) and v3b (95), and the clustering. Two further limits hold for every comparison of versions: they differ in several things at once (task file, tools, effort, search hits, rules), and they were not assigned by a known random rule†. A comparison that could detect small differences would read the same reports under two versions; that is an experiment of its own and no part of this check.

**Differences between rule epochs**, size B:

| pair | the one with more effective lines (held at the base rate) | its effective lines | the other | its effective lines | detectable rate of the other if the base is 5% (percent) | the same with the level divided by the number of pairs |
|---|---|---|---|---|---|---|
| e1 first task file against e2 second task file | e2 second task file | 87 | e1 first task file | 49 | 21.2 | 28.7 |
| e1 first task file against e3 second task file, proportion rule | e1 first task file | 49 | e3 second task file, proportion rule | 47 | 25.2 | 35.4 |
| e1 first task file against e4 third task file, interim bank rule | e1 first task file | 49 | e4 third task file, interim bank rule | 26 | 29.3 | 40.7 |
| e1 first task file against e5 third task file, bank ruling | e5 third task file, bank ruling | 196 | e1 first task file | 49 | 18.2 | 23.5 |
| e1 first task file against e6 third task file, company number for N | e6 third task file, company number for N | 84 | e1 first task file | 49 | 21.4 | 29.1 |
| e2 second task file against e3 second task file, proportion rule | e2 second task file | 87 | e3 second task file, proportion rule | 47 | 21.3 | 29.0 |
| e2 second task file against e4 third task file, interim bank rule | e2 second task file | 87 | e4 third task file, interim bank rule | 26 | 25.5 | 34.3 |
| e2 second task file against e5 third task file, bank ruling | e5 third task file, bank ruling | 196 | e2 second task file | 87 | 15.4 | 19.9 |
| e2 second task file against e6 third task file, company number for N | e2 second task file | 87 | e6 third task file, company number for N | 84 | 18.7 | 25.5 |
| e3 second task file, proportion rule against e4 third task file, interim bank rule | e3 second task file, proportion rule | 47 | e4 third task file, interim bank rule | 26 | 29.6 | 41.1 |
| e3 second task file, proportion rule against e5 third task file, bank ruling | e5 third task file, bank ruling | 196 | e3 second task file, proportion rule | 47 | 18.3 | 23.7 |
| e3 second task file, proportion rule against e6 third task file, company number for N | e6 third task file, company number for N | 84 | e3 second task file, proportion rule | 47 | 21.5 | 29.3 |
| e4 third task file, interim bank rule against e5 third task file, bank ruling | e5 third task file, bank ruling | 196 | e4 third task file, interim bank rule | 26 | 22.6 | 29.2 |
| e4 third task file, interim bank rule against e6 third task file, company number for N | e6 third task file, company number for N | 84 | e4 third task file, interim bank rule | 26 | 25.7 | 34.6 |
| e5 third task file, bank ruling against e6 third task file, company number for N | e5 third task file, bank ruling | 196 | e6 third task file, company number for N | 84 | 15.6 | 20.1 |

**Differences along the order of the run**, size B:

| pair | the one with more effective lines (held at the base rate) | its effective lines | the other | its effective lines | detectable rate of the other if the base is 2% (percent) | if 5% | if 10% | if 5%, with the level divided by the number of pairs |
|---|---|---|---|---|---|---|---|---|
| lines 1 to 238 against lines 239 to 510 | lines 1 to 238 | 171 | lines 239 to 510 | 83 | 10.6 | 16.0 | 23.6 | 18.1 |
| lines 1 to 238 against lines 511 and later | lines 511 and later | 180 | lines 1 to 238 | 171 | 8.7 | 13.7 | 20.7 | 15.4 |
| lines 239 to 510 against lines 511 and later | lines 511 and later | 180 | lines 239 to 510 | 83 | 10.4 | 15.9 | 23.4 | 17.9 |

**Domains**, size B (a selection; the program prints all):

| product | feature | value of the feature | values on the training side | companies with such values | expected companies with such values among those read | expected lines | percent of the values in strata with a sample | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agent_spot_check | status | found | 3,268 | 765 | 178.3 | 817 | 100.0 | 368 | 1.6 | 2.4 | 3.2 | 1.0 |
| agent_spot_check | status | not disclosed | 987 | 493 | 112.6 | 219 | 100.0 | 129 | 2.9 | 4.2 | 5.6 | 2.8 |
| agent_spot_check | status | unclear | 116 | 30 | 10.7 | 38 | 100.0 | 12 | 14.9 | 17.1 | 20.2 | 26.7 |
| agent_spot_check | item_group | balance totals | 1,100 | 395 | 103.5 | 291 | 100.0 | 155 | 2.6 | 3.8 | 5.0 | 2.3 |
| agent_spot_check | item_group | physical assets and capital expenditure | 1,077 | 637 | 151.2 | 257 | 100.0 | 159 | 2.6 | 3.7 | 5.0 | 2.3 |
| agent_spot_check | item_group | profit and cash | 980 | 615 | 145.9 | 236 | 100.0 | 146 | 2.7 | 3.9 | 5.2 | 2.5 |
| agent_spot_check | item_group | revenue and interest | 1,214 | 731 | 173.0 | 290 | 100.0 | 179 | 2.4 | 3.5 | 4.7 | 2.0 |
| agent_spot_check | measure fed | helper, no measure (H01, H02) | 989 | 670 | 158.3 | 244 | 100.0 | 151 | 2.7 | 3.8 | 5.1 | 2.4 |
| agent_spot_check | measure fed | measure in use (C01 to C04, C07, C10) | 2,291 | 731 | 171.9 | 566 | 100.0 | 292 | 1.8 | 2.7 | 3.6 | 1.3 |
| agent_spot_check | measure fed | used by a rule (C11, C12) | 1,091 | 696 | 165.3 | 263 | 100.0 | 162 | 2.5 | 3.7 | 4.9 | 2.2 |
| agent_spot_check | currency_group | (none) | 953 | 428 | 92.4 | 209 | 100.0 | 112 | 3.2 | 4.5 | 6.0 | 3.2 |
| agent_spot_check | currency_group | USD | 2,799 | 683 | 155.0 | 683 | 100.0 | 325 | 1.7 | 2.5 | 3.4 | 1.1 |
| agent_spot_check | currency_group | other | 619 | 87 | 24.1 | 182 | 100.0 | 66 | 4.4 | 6.1 | 8.0 | 5.4 |
| agent_spot_check | period_bucket | (unknown) | 877 | 398 | 83.3 | 185 | 100.0 | 101 | 3.4 | 4.8 | 6.3 | 3.6 |
| agent_spot_check | period_bucket | 2010-2011 | 1,425 | 354 | 69.2 | 286 | 100.0 | 157 | 2.6 | 3.8 | 5.0 | 2.3 |
| agent_spot_check | period_bucket | 2012-2015 | 557 | 93 | 22.7 | 149 | 100.0 | 60 | 4.7 | 6.4 | 8.4 | 5.9 |
| agent_spot_check | period_bucket | 2016-2020 | 254 | 44 | 23.5 | 145 | 100.0 | 44 | 5.8 | 7.7 | 9.9 | 8.0 |
| agent_spot_check | period_bucket | 2021-2026 | 14 | 4 | 0.4 | 1 | 100.0 | 1 | 48.5 | 48.7 | 49.0 | 96.6 |
| agent_spot_check | period_bucket | before 2010 | 1,244 | 278 | 64.9 | 308 | 100.0 | 141 | 2.8 | 4.0 | 5.3 | 2.6 |
| agent_spot_check | report_form | 10-K | 2,907 | 573 | 130.5 | 679 | 100.0 | 301 | 1.8 | 2.6 | 3.6 | 1.2 |
| agent_spot_check | report_form | 10-Q | 454 | 88 | 14.9 | 81 | 100.0 | 45 | 5.7 | 7.6 | 9.8 | 7.9 |
| agent_spot_check | report_form | 20-F | 800 | 110 | 32.7 | 247 | 100.0 | 84 | 3.8 | 5.3 | 7.0 | 4.3 |
| agent_spot_check | report_form | 40-F | 210 | 24 | 7.9 | 67 | 100.0 | 22 | 9.5 | 11.7 | 14.5 | 15.5 |
| agent_spot_check | size_bucket | large | 2,746 | 500 | 126.3 | 730 | 100.0 | 290 | 1.8 | 2.7 | 3.6 | 1.3 |
| agent_spot_check | size_bucket | medium | 1,003 | 195 | 41.8 | 231 | 100.0 | 104 | 3.3 | 4.7 | 6.2 | 3.5 |
| agent_spot_check | size_bucket | small | 622 | 100 | 17.8 | 112 | 100.0 | 58 | 4.8 | 6.6 | 8.5 | 6.2 |
| agent_spot_check | country_group | United States | 2,753 | 537 | 123.7 | 662 | 100.0 | 290 | 1.8 | 2.7 | 3.6 | 1.3 |
| agent_spot_check | country_group | other country | 1,081 | 170 | 42.8 | 298 | 100.0 | 111 | 3.2 | 4.5 | 6.0 | 3.3 |
| agent_spot_check | country_group | unknown | 537 | 88 | 19.5 | 114 | 100.0 | 50 | 5.3 | 7.1 | 9.2 | 7.1 |
| agent_spot_check | price symbol | a symbol in the ticker key | 414 | 67 | 67.0 | 414 | 100.0 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| agent_spot_check | price symbol | no symbol in the ticker key | 3,957 | 728 | 119.0 | 660 | 100.0 | 370 | 1.6 | 2.4 | 3.2 | 1.0 |
| agent_spot_check | economy tier | monthly | 2,753 | 537 | 123.7 | 662 | 100.0 | 290 | 1.8 | 2.7 | 3.6 | 1.3 |
| agent_spot_check | economy tier | no country known | 537 | 88 | 19.5 | 114 | 100.0 | 50 | 5.3 | 7.1 | 9.2 | 7.1 |
| agent_spot_check | economy tier | quarterly | 1,062 | 165 | 42.0 | 295 | 100.0 | 110 | 3.2 | 4.6 | 6.1 | 3.3 |
| agent_spot_check | economy tier | yearly | 19 | 5 | 0.7 | 3 | 100.0 | 2 | 43.6 | 44.2 | 45.2 | 86.2 |
| agent_spot_check | last periodic report | 2010 or 2011 | 2,972 | 598 | 124.9 | 628 | 100.0 | 303 | 1.8 | 2.6 | 3.5 | 1.2 |
| agent_spot_check | last periodic report | 2012 or later | 1,399 | 197 | 61.1 | 446 | 100.0 | 148 | 2.7 | 3.9 | 5.2 | 2.5 |
| agent_spot_check | stretch of the run | lines 1 to 238 | 995 | 184 | 60.0 | 331 | 100.0 | 235 | 2.0 | 3.0 | 4.0 | 1.6 |
| agent_spot_check | stretch of the run | lines 239 to 510 | 1,156 | 216 | 42.1 | 245 | 100.0 | 94 | 3.5 | 5.0 | 6.6 | 3.9 |
| agent_spot_check | stretch of the run | lines 511 and later | 2,220 | 395 | 83.9 | 497 | 100.0 | 206 | 2.2 | 3.2 | 4.3 | 1.8 |
| agent_spot_check | values accepted by programs for the same report | no | 1,665 | 185 | 53.0 | 477 | 100.0 | 162 | 2.5 | 3.7 | 4.9 | 2.3 |
| agent_spot_check | values accepted by programs for the same report | yes | 2,706 | 610 | 133.0 | 597 | 100.0 | 290 | 1.8 | 2.7 | 3.6 | 1.3 |
| program_accepted | version_or_method | agreement of methods | 5,482 | 1,167 | 213.0 | 1,012 | 100.0 | 467 | 1.4 | 2.1 | 2.8 | 0.8 |
| program_accepted | version_or_method | identity rule | 58 | 58 | 10.3 | 10 | 100.0 | 7 | 21.1 | 23.0 | 25.9 | 39.4 |
| program_accepted | item_group | balance totals | 2,511 | 882 | 158.9 | 452 | 100.0 | 263 | 1.9 | 2.8 | 3.8 | 1.4 |
| program_accepted | item_group | physical assets and capital expenditure | 1,053 | 714 | 135.3 | 201 | 100.0 | 125 | 3.0 | 4.3 | 5.7 | 2.9 |
| program_accepted | item_group | profit and cash | 1,210 | 836 | 156.2 | 229 | 100.0 | 144 | 2.7 | 3.9 | 5.2 | 2.5 |
| program_accepted | item_group | revenue and interest | 766 | 624 | 116.6 | 140 | 100.0 | 92 | 3.6 | 5.0 | 6.6 | 3.9 |
| program_accepted | measure fed | helper, no measure (H01, H02) | 1,196 | 925 | 169.2 | 224 | 100.0 | 144 | 2.7 | 3.9 | 5.2 | 2.5 |
| program_accepted | measure fed | measure in use (C01 to C04, C07, C10) | 3,335 | 1,130 | 207.3 | 619 | 100.0 | 335 | 1.7 | 2.5 | 3.4 | 1.1 |
| program_accepted | measure fed | used by a rule (C11, C12) | 1,009 | 776 | 140.7 | 179 | 100.0 | 120 | 3.0 | 4.4 | 5.8 | 3.0 |
| program_accepted | report_form | 10-K | 4,535 | 916 | 173.3 | 867 | 100.0 | 385 | 1.6 | 2.3 | 3.1 | 1.0 |
| program_accepted | report_form | 10-Q | 621 | 142 | 19.4 | 87 | 100.0 | 53 | 5.1 | 6.9 | 8.9 | 6.7 |
| program_accepted | report_form | 20-F | 378 | 106 | 19.0 | 65 | 100.0 | 32 | 7.3 | 9.4 | 11.9 | 11.1 |
| program_accepted | report_form | 40-F | 6 | 3 | 1.3 | 4 | 100.0 | 3 | 36.0 | 37.2 | 38.9 | 70.4 |
| program_accepted | price symbol | a symbol in the ticker key | 381 | 75 | 75.0 | 381 | 100.0 | all read | 0.0 | 0.0 | 0.0 | 0.0 |
| program_accepted | price symbol | no symbol in the ticker key | 5,159 | 1,092 | 138.0 | 642 | 100.0 | 408 | 1.5 | 2.2 | 3.0 | 0.9 |
| program_accepted | third of the companies by company number | first third | 2,000 | 380 | 72.5 | 392 | 100.0 | 168 | 2.5 | 3.6 | 4.8 | 2.2 |
| program_accepted | third of the companies by company number | middle third | 1,982 | 398 | 77.1 | 380 | 100.0 | 169 | 2.5 | 3.6 | 4.8 | 2.2 |
| program_accepted | third of the companies by company number | last third | 1,558 | 389 | 63.4 | 251 | 100.0 | 134 | 2.8 | 4.1 | 5.5 | 2.7 |
| pattern_reader | version_or_method | cover of the report | 1,340 | 1,340 | 225.3 | 225 | 84.8 | 148 | 2.7 | 3.9 | 5.2 | 2.5 |
| pattern_reader | version_or_method | first row anywhere | 1,172 | 571 | 104.4 | 220 | 79.4 | 111 | 3.2 | 4.5 | 6.0 | 3.3 |
| pattern_reader | version_or_method | first row under the fitting heading | 2,360 | 587 | 105.7 | 416 | 78.4 | 182 | 2.4 | 3.5 | 4.6 | 2.0 |
| pattern_reader | version_or_method | near the balance sheet that balances | 8,251 | 1,212 | 195.1 | 1,340 | 86.8 | 558 | 1.3 | 1.9 | 2.6 | 0.7 |
| pattern_reader | measure fed | helper, no measure (H01, H02) | 2,084 | 1,416 | 231.0 | 359 | 84.5 | 218 | 2.1 | 3.1 | 4.2 | 1.7 |
| pattern_reader | measure fed | measure in use (C01 to C04, C07, C10) | 8,458 | 1,610 | 265.9 | 1,405 | 84.5 | 644 | 1.2 | 1.8 | 2.4 | 0.6 |
| pattern_reader | measure fed | used by a rule (C11, C12) | 2,581 | 1,505 | 251.5 | 437 | 84.2 | 264 | 1.9 | 2.8 | 3.8 | 1.4 |
| pattern_reader | price symbol | a symbol in the ticker key | 1,056 | 127 | 100.0 | 848 | 80.3 | all read in the strata with a sample | 0.0 | 0.0 | 0.0 | 0.0 |
| pattern_reader | price symbol | no symbol in the ticker key | 12,067 | 1,484 | 166.0 | 1,353 | 84.8 | 705 | 1.1 | 1.7 | 2.3 | 0.5 |

The lines "unclear" are few (116 on the training side in 30 companies); the guide asks that every answer "unclear" be looked at again anyway†, which is a census of 38 companies on both sides (appendix A) and no part of the sample. Under size B the sample is too small for a statement on 40-F reports (22 effective agent lines), on the tier "yearly" (2) and on the identity rule (7).

### 5.5 The tagged path

| stratum of method, form and period | values on the training side | of them of companies with a price symbol | A: filings to fetch and read | of them for companies with a price symbol | half-width at 2% | at 5% | at 10% | upper bound if no error is found | B: filings to fetch and read | of them for companies with a price symbol | half-width at 2% | at 5% | at 10% | upper bound if no error is found | C: filings to fetch and read | of them for companies with a price symbol | half-width at 2% | at 5% | at 10% | upper bound if no error is found |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| method 1 / 10-K / fiscal year end to 2011 | 16,169 | 8,621 | 8 | 4 | 20.0 | 22.0 | 24.9 | 37.1 | 23 | 12 | 9.1 | 11.4 | 14.1 | 14.8 | 46 | 25 | 5.6 | 7.5 | 9.7 | 7.7 |
| method 1 / 10-K / fiscal year end 2012 to 2020 | 45,597 | 29,187 | 13 | 8 | 14.0 | 16.2 | 19.3 | 24.8 | 38 | 24 | 6.4 | 8.4 | 10.7 | 9.2 | 78 | 50 | 4.0 | 5.5 | 7.3 | 4.6 |
| method 1 / 10-K / fiscal year end 2021 to 2026 | 23,743 | 19,901 | 10 | 8 | 17.1 | 19.2 | 22.2 | 31.1 | 28 | 23 | 7.9 | 10.1 | 12.7 | 12.4 | 56 | 47 | 4.9 | 6.7 | 8.7 | 6.4 |
| method 1 / 20-F or 40-F / all periods | 5,631 | 4,592 | 5 | 3 | 30.3 | 31.8 | 34.1 | 58.5 | 13 | 11 | 14.0 | 16.2 | 19.3 | 24.8 | 27 | 22 | 8.1 | 10.3 | 12.9 | 12.7 |
| method 2 / 10-K / all periods | 4,384 | 2,886 | 4 | 2 | 32.8 | 34.2 | 36.2 | 63.7 | 12 | 8 | 14.8 | 17.0 | 20.1 | 26.4 | 24 | 16 | 8.8 | 11.0 | 13.8 | 14.2 |
| method 2 / 20-F or 40-F / all periods | 440 | 359 | 4 | 2 | 36.9 | 38.0 | 39.7 | 72.3 | 4 | 2 | 36.9 | 38.0 | 39.7 | 72.3 | 8 | 6 | 20.0 | 22.0 | 24.9 | 37.1 |
| method 3 / 10-K, 20-F or 40-F / all periods | 4,564 | 3,863 | 4 | 2 | 37.9 | 39.0 | 40.6 | 74.4 | 12 | 10 | 14.8 | 17.0 | 20.1 | 26.4 | 25 | 21 | 8.6 | 10.8 | 13.4 | 13.7 |
| method 4 / 10-K, 20-F or 40-F / all periods | 1,342 | 927 | 4 | 2 | 33.5 | 34.8 | 36.8 | 65.1 | 7 | 5 | 21.8 | 23.7 | 26.6 | 40.9 | 13 | 9 | 13.9 | 16.1 | 19.1 | 24.5 |
| methods 5 to 9 / all forms / all periods | 169 | 78 | 4 | 2 | 30.8 | 32.3 | 34.5 | 59.6 | 4 | 2 | 30.8 | 32.3 | 34.5 | 59.6 | 5 | 2 | 27.0 | 28.7 | 31.2 | 51.7 |
| methods 1 to 4 / amendment, transition report or other form / all periods | 2,391 | 994 | 4 | 2 | 31.6 | 33.0 | 35.2 | 61.2 | 9 | 4 | 18.3 | 20.4 | 23.4 | 33.6 | 18 | 7 | 10.9 | 13.2 | 16.1 | 18.5 |
| all strata, weighted by their values | 104,430 |  | 60 |  | 6.2 | 8.2 | 10.4 | 8.8 | 150 |  | 3.1 | 4.4 | 5.8 | 3.1 | 300 |  | 2.0 | 3.0 | 4.0 | 1.5 |
| for comparison: the same number of filings shared in proportion to the values | 104,430 |  | 60 |  | 4.7 | 6.4 | 8.4 | 6.0 | 150 |  | 2.7 | 3.8 | 5.1 | 2.4 | 300 |  | 1.8 | 2.6 | 3.6 | 1.2 |

The square-root rule costs precision for the whole (half-width 4.4 points at 5% under size B, against 3.8 for shares in proportion to the values) and buys reads in the small strata where the definition is in doubt. Even so, methods 5 to 9 get 4 to 5 values. **My judgement:** whether methods 5 to 9 count as profit is a ruling on 169 values (training side), not something a sample should settle; the same holds for method 4 (net income available to common shareholders) wherever preferred dividends exist.

Domains under size B (where fewer than one value is expected, the half-width of 50.0 points says that nothing can be said):

| feature | value of the feature | values on the training side | expected sampled values | effective lines | half-width at 2% (points) | at 5% | at 10% | upper bound if no error is found (percent) |
|---|---|---|---|---|---|---|---|---|
| method group | 1 | 93,166 | 109.6 | 97 | 3.5 | 4.9 | 6.5 | 3.7 |
| method group | 2 | 4,922 | 16.4 | 14 | 13.0 | 15.2 | 18.3 | 22.7 |
| method group | 3 | 4,818 | 13.0 | 13 | 14.0 | 16.2 | 19.3 | 24.9 |
| method group | 4 | 1,355 | 7.0 | 7 | 21.7 | 23.6 | 26.5 | 40.7 |
| method group | 5 to 9 | 169 | 4.0 | 4 | 30.8 | 32.3 | 34.5 | 59.6 |
| form group | 10-K | 91,370 | 111.5 | 95 | 3.5 | 5.0 | 6.5 | 3.8 |
| form group | 20-F or 40-F | 10,663 | 29.3 | 27 | 8.2 | 10.4 | 13.0 | 12.9 |
| form group | amendment, transition report or other form | 2,397 | 9.2 | 9 | 18.2 | 20.3 | 23.3 | 33.5 |
| period_bucket | 2010-2011 | 12,602 | 23.5 | 20 | 10.2 | 12.4 | 15.3 | 16.9 |
| period_bucket | 2012-2015 | 25,415 | 31.4 | 24 | 9.0 | 11.2 | 13.9 | 14.5 |
| period_bucket | 2016-2020 | 29,297 | 36.5 | 28 | 7.9 | 10.1 | 12.7 | 12.3 |
| period_bucket | 2021-2026 | 29,863 | 45.1 | 40 | 6.2 | 8.2 | 10.5 | 8.9 |
| period_bucket | before 2010 | 7,253 | 13.5 | 12 | 15.3 | 17.4 | 20.5 | 27.3 |
| fiscal year end and the window | fiscal year end 2010 to 2025 | 96,409 | 135.4 | 106 | 3.3 | 4.7 | 6.2 | 3.4 |
| fiscal year end and the window | fiscal year end after 2025 | 768 | 1.0 | 1 | 49.0 | 49.1 | 49.3 | 97.8 |
| fiscal year end and the window | fiscal year end before 2010 | 7,253 | 13.5 | 12 | 15.3 | 17.4 | 20.5 | 27.3 |
| currency_group | USD | 99,266 | 135.6 | 108 | 3.2 | 4.6 | 6.1 | 3.3 |
| currency_group | other | 5,164 | 14.4 | 13 | 14.2 | 16.4 | 19.5 | 25.2 |
| country_group | United States | 87,123 | 111.6 | 92 | 3.6 | 5.0 | 6.6 | 3.9 |
| country_group | other country | 17,101 | 37.9 | 28 | 7.9 | 10.0 | 12.6 | 12.3 |
| country_group | unknown | 206 | 0.5 | 0 | 50.0 | 50.0 | 50.0 | 100.0 |
| industry class | every other division | 81,705 | 118.3 | 92 | 3.6 | 5.0 | 6.6 | 3.9 |
| industry class | finance, insurance, real estate | 22,725 | 31.7 | 25 | 8.6 | 10.8 | 13.5 | 13.7 |
| price symbol | a symbol in the ticker key | 71,408 | 101.0 | 80 | 3.9 | 5.5 | 7.2 | 4.5 |
| price symbol | no symbol in the ticker key | 33,022 | 49.0 | 37 | 6.5 | 8.5 | 10.8 | 9.4 |
| economy tier | monthly | 87,123 | 111.6 | 92 | 3.6 | 5.0 | 6.6 | 3.9 |
| economy tier | no country known | 206 | 0.5 | 0 | 50.0 | 50.0 | 50.0 | 100.0 |
| economy tier | none | 323 | 0.7 | 1 | 50.0 | 50.0 | 50.0 | 99.9 |
| economy tier | quarterly | 15,302 | 34.1 | 26 | 8.5 | 10.7 | 13.3 | 13.4 |
| economy tier | yearly | 1,476 | 3.1 | 2 | 41.6 | 42.3 | 43.5 | 82.0 |
| last periodic report | 2010 or 2011 | 189 | 0.3 | 0 | 50.0 | 50.0 | 50.0 | 100.0 |
| last periodic report | 2012 or later | 104,241 | 149.7 | 117 | 3.1 | 4.4 | 5.8 | 3.1 |
| third of the companies by company number | first third | 46,816 | 64.2 | 51 | 5.2 | 7.0 | 9.1 | 6.9 |
| third of the companies by company number | middle third | 35,889 | 52.7 | 40 | 6.2 | 8.2 | 10.5 | 8.9 |
| third of the companies by company number | last third | 21,725 | 33.1 | 26 | 8.3 | 10.5 | 13.1 | 13.1 |

The window: 768 training-side values have a fiscal year end after 2025 and 7,253 before 2010. Whether they serve the goal follows from the ruling on the window (entry 308†); the check reports them apart.

### 5.6 Cost

| option | report texts to read in all (of them in strata read whole) | expected characters to read (millions) | hours at 83† seconds a read, one after the other | reads times 1.39† USD | tagged filings to fetch and read | expected lines to compare: agent_spot_check | program_accepted | pattern_reader | lines expected to differ if 2% are wrong (agent / accepted / pattern) | if 5% | if 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 166 (106) | 56.9 | 3.8 | 231 | 60 | 692 | 627 | 1,383 | 14 / 13 / 28 | 35 / 31 / 69 | 69 / 63 / 138 |
| B | 266 (106) | 83.1 | 6.1 | 370 | 150 | 1,074 | 1,023 | 2,201 | 21 / 20 / 44 | 54 / 51 / 110 | 107 / 102 / 220 |
| C | 506 (106) | 145.6 | 11.7 | 703 | 300 | 2,004 | 1,969 | 4,160 | 40 / 39 / 83 | 100 / 98 / 208 | 200 / 197 / 416 |

- The hours and the USD figure multiply the reads by the figures of the guide's test for one whole-report read by Opus 5.5 at effort xhigh (83† seconds, 1.39† USD; Sonnet 5.5 at xhigh: 88† seconds, 0.77† USD). That test read reports below 9,000 text rows†, in another harness. The figures show an order of size and no more. The companies with a price symbol have longer texts than the others (table below).
- A tagged read is a fetch through the download gate, one at a time†, and a reading of the income statement; its cost is not measured.
- The third look is per differing line and reads a few rows around two cited places; its number is in the last three columns.

The texts of the run:

| texts | median rows | highest rows | texts above 9,000 rows | median characters | mean characters | highest characters | all characters (millions) |
|---|---|---|---|---|---|---|---|
| 1,869 | 2,014 | 23,168 | 67 | 218,644 | 269,966 | 2,382,084 | 504.6 |

| stratum | companies | companies with a text length on file | mean rows of a text | mean characters of a text | reports to read | expected characters to read (millions) | texts above 9,000 rows in the stratum | expected such texts among the reports to read |
|---|---|---|---|---|---|---|---|---|
| agent e1 first task file, no price symbol / all forms | 33 | 33 | 4,042 | 338,490 | 12 | 4.1 | 5 | 1.8 |
| agent e1 first task file, with a price symbol / all forms | 2 | 2 | 11,437 | 1,037,396 | 2 | 2.1 | 1 | 1.0 |
| agent e2 second task file, no price symbol / 10-K | 76 | 76 | 3,110 | 257,629 | 16 | 4.1 | 3 | 0.6 |
| agent e2 second task file, no price symbol / 10-Q | 12 | 12 | 1,116 | 78,829 | 2 | 0.2 | 0 | 0.0 |
| agent e2 second task file, no price symbol / 20-F or 40-F | 17 | 17 | 5,404 | 532,339 | 4 | 2.1 | 1 | 0.2 |
| agent e2 second task file, with a price symbol / all forms | 9 | 9 | 3,388 | 373,427 | 9 | 3.4 | 0 | 0.0 |
| agent e3 second task file, proportion rule, no price symbol / all forms | 33 | 33 | 2,932 | 259,361 | 13 | 3.4 | 0 | 0.0 |
| agent e3 second task file, proportion rule, with a price symbol / all forms | 2 | 2 | 5,019 | 305,826 | 2 | 0.6 | 0 | 0.0 |
| agent e4 third task file, interim bank rule, no price symbol / all forms | 6 | 6 | 2,379 | 222,007 | 6 | 1.3 | 0 | 0.0 |
| agent e5 third task file, bank ruling, no price symbol / 10-K | 336 | 336 | 2,512 | 239,992 | 33 | 7.9 | 3 | 0.3 |
| agent e5 third task file, bank ruling, no price symbol / 10-Q | 52 | 52 | 820 | 66,888 | 5 | 0.3 | 0 | 0.0 |
| agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | 77 | 77 | 5,472 | 512,210 | 8 | 4.1 | 8 | 0.8 |
| agent e5 third task file, bank ruling, with a price symbol / all forms | 45 | 45 | 4,034 | 372,703 | 45 | 16.8 | 2 | 2.0 |
| agent e6 third task file, company number for N, no price symbol / all forms | 86 | 86 | 2,851 | 264,060 | 20 | 5.3 | 3 | 0.7 |
| agent e6 third task file, company number for N, with a price symbol / all forms | 9 | 9 | 6,245 | 547,541 | 9 | 4.9 | 1 | 1.0 |
| accepted only, no price symbol / 10-K | 410 | 410 | 2,272 | 225,167 | 37 | 8.3 | 0 | 0.0 |
| accepted only, no price symbol / 10-Q | 64 | 64 | 869 | 63,420 | 6 | 0.4 | 0 | 0.0 |
| accepted only, no price symbol / 20-F or 40-F | 50 | 50 | 3,768 | 427,128 | 4 | 1.7 | 2 | 0.2 |
| accepted only, with a price symbol / all forms | 33 | 33 | 4,079 | 367,987 | 33 | 12.1 | 0 | 0.0 |
| pattern only, in run / 10-K or 10-Q | 70 | 70 | 2,663 | 228,416 | 0 | 0.0 | 2 | 0.0 |
| pattern only, in run / 20-F or 40-F | 62 | 62 | 6,213 | 571,361 | 0 | 0.0 | 17 | 0.0 |
| pattern only, sample report / 10-K | 88 | 0 |  |  | 0 |  |  |  |
| pattern only, sample report / 10-Q | 18 | 0 |  |  | 0 |  |  |  |
| pattern only, sample report / 20-F or 40-F | 21 | 0 |  |  | 0 |  |  |  |
| all strata with a text length | 1,484 | 1,484 |  |  | 266 | 83.1 | 48 | 8.7 |

67 of the 1,869 texts are longer than 9,000 rows, 8.7 of them expected among the 266 reads of size B. Section 7.2 says what to do with them.

### 5.7 The other set-ups side by side (size B, training side)

| set-up | text strata (of them sampled) | report texts to read (of them in strata read whole) | agent lines, all: half-width at 5% | accepted values, all: half-width at 5% | v1: half-width at 5% | v2 | v3a | v3b | epoch e4: expected companies read | epoch e4: effective lines | agent companies with a price symbol: expected read | their agent lines: half-width at 5% | tagged strata | tagged values, all: half-width at 5% | tagged values of companies with a price symbol: expected sampled | their half-width at 5% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference: rule epochs; companies with a price symbol read whole (`--agent-strata epochs --goal whole`) | 24 (12) | 266 (106) | 2.1 | 2.1 | 5.5 | 3.6 | 3.1 | 4.5 | 6.0 | all read | 67.0 | all read | 20 | 4.4 | 101 | 5.5 |
| the four versions instead of the six epochs (`--agent-strata versions`) | 21 (11) | 260 (100) | 2.1 | 2.0 | 5.1 | 4.1 | 3.0 | 4.4 | 0.6 | 3 | 67.0 | all read | 20 | 4.4 | 101 | 5.5 |
| the fifteen prompt versions (`--agent-strata prompts`) | 35 (13) | 277 (117) | 2.2 | 2.2 | 4.5 | 2.8 | 3.2 | 4.9 | 6.0 | all read | 67.0 | all read | 20 | 4.4 | 101 | 5.5 |
| epochs, with a cut of the order file after line 510 (`--order-breaks 510`) | 28 (15) | 266 (106) | 2.1 | 2.1 | 5.5 | 3.6 | 3.1 | 4.5 | 6.0 | all read | 67.0 | all read | 20 | 4.4 | 101 | 5.5 |
| use for the goal only reported (`--goal ignore`) | 20 (14) | 166 (6) | 2.4 | 2.3 | 6.1 | 4.0 | 3.4 | 4.9 | 6.0 | all read | 9.2 | 9.5 | 10 | 4.4 | 102 | 5.4 |
| the price symbol cuts the strata, nothing read whole for it (`--goal strata`) | 25 (17) | 170 (10) | 2.3 | 2.3 | 5.5 | 4.0 | 3.4 | 5.1 | 6.0 | all read | 13.0 | 8.4 | 20 | 4.4 | 101 | 5.5 |
| the same, companies with a price symbol twice as likely (`--goal strata --symbol-weight 2`) | 25 (17) | 170 (10) | 2.4 | 2.3 | 5.9 | 4.1 | 3.4 | 5.2 | 6.0 | all read | 19.0 | 6.1 | 20 | 4.7 | 117 | 4.9 |
| only companies with a price symbol in the frame (`--goal eligible`) | 9 (5) | 100 (4) | all read | all read | all read | all read | all read | all read | none in the frame | none in the frame | 67.0 | all read | 10 | 4.4 | 150 | 4.4 |
| the four versions and the goal only reported (`--agent-strata versions --goal ignore`) | 18 (13) | 160 (0) | 2.3 | 2.2 | 5.7 | 4.7 | 3.3 | 4.8 | 0.6 | 3 | 9.1 | 9.2 | 10 | 4.4 | 102 | 5.4 |
| reference with equal shares for the groups (`--power 0`) | 24 (12) | 266 (106) | 2.8 | 2.8 | 1.8 | 3.0 | 4.3 | 3.6 | 6.0 | all read | 67.0 | all read | 20 | 6.8 | 101 | 8.2 |
| reference with shares in proportion to the values (`--power 1`) | 24 (12) | 266 (106) | 2.1 | 1.9 | 12.7 | 5.3 | 2.6 | 6.4 | 6.0 | all read | 67.0 | all read | 20 | 4.0 | 99 | 5.0 |
| reference plus 20 reads for companies with pattern-reader picks only (`--pattern-only-reads 20`) | 24 (14) | 286 (106) | 2.1 | 2.1 | 5.5 | 3.6 | 3.1 | 4.5 | 6.0 | all read | 67.0 | all read | 20 | 4.4 | 101 | 5.5 |

Read with the options of sections 4.2 to 4.4. The tagged columns are the same in most rows because the cut of the spot-check run does not touch the tagged path.

### 5.8 The sides

| set-up | text strata (of them sampled) | report texts to read (of them in strata read whole) | agent lines, all: half-width at 5% | accepted values, all: half-width at 5% | v1: half-width at 5% | v2 | v3a | v3b | epoch e4: expected companies read | epoch e4: effective lines | agent companies with a price symbol: expected read | their agent lines: half-width at 5% | tagged strata | tagged values, all: half-width at 5% | tagged values of companies with a price symbol: expected sampled | their half-width at 5% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| option A, training side | 24 (12) | 166 (106) | 3.8 | 3.7 | 12.7 | 6.3 | 5.5 | 9.2 | 6.0 | all read | 67.0 | all read | 20 | 8.2 | 35 | 10.5 |
| option A, test side (the same sampling effort, scaled) | 19 (8) | 47 (32) | 8.1 | 7.3 | all read | 13.2 | 14.0 | 21.2 | 2.0 | all read | 17.0 | all read | 20 | 18.6 | 11 | 23.3 |
| option A, both sides as one population | 26 (14) | 206 (131) | 3.4 | 3.2 | 11.4 | 5.9 | 5.0 | 7.1 | 8.0 | all read | 84.0 | all read | 20 | 6.8 | 48 | 8.3 |
| option B, training side | 24 (12) | 266 (106) | 2.1 | 2.1 | 5.5 | 3.6 | 3.1 | 4.5 | 6.0 | all read | 67.0 | all read | 20 | 4.4 | 101 | 5.5 |
| option B, test side | 19 (9) | 73 (32) | 4.2 | 4.0 | all read | 6.8 | 6.9 | 10.0 | 2.0 | all read | 17.0 | all read | 20 | 9.8 | 26 | 12.1 |
| option B, both sides as one population | 26 (14) | 332 (131) | 1.9 | 1.8 | 4.9 | 3.2 | 2.8 | 4.0 | 8.0 | all read | 84.0 | all read | 20 | 3.8 | 132 | 4.7 |
| option C, training side | 24 (12) | 506 (106) | 1.2 | 1.2 | 0.9 | 1.6 | 1.7 | 1.9 | 6.0 | all read | 67.0 | all read | 20 | 3.0 | 205 | 3.6 |
| option C, test side | 19 (9) | 135 (32) | 2.3 | 2.2 | all read | 3.0 | 3.8 | 4.2 | 2.0 | all read | 17.0 | all read | 20 | 6.7 | 50 | 8.3 |
| option C, both sides as one population | 26 (14) | 634 (131) | 1.0 | 1.0 | 1.0 | 1.4 | 1.5 | 1.8 | 8.0 | all read | 84.0 | all read | 20 | 2.6 | 260 | 3.2 |

The same sampling effort on the test side costs about a quarter of the training side's reads. Section 8.3 says what a draw on the test side would mean under the student's rule.

## 6. (e) Estimation

### 6.1 The error rate of a stratum and the weighted rate

For a domain (a product, a version, an item group), let stratum h hold N_h companies of which n_h are read; let company i have m_hi lines of the domain, of which y_hi are wrong (under one of the two judgements of section 2.1).

```
rate of one stratum        r_h = sum_i y_hi / sum_i m_hi
weighted rate              R   = sum_h (N_h / n_h) sum_i y_hi  /  sum_h (N_h / n_h) sum_i m_hi
residual of a company      e_hi = y_hi - R * m_hi
variance of R              v(R) = [ sum_h N_h^2 (1 - n_h/N_h) s_h^2 / n_h ] / [ sum_h (N_h / n_h) sum_i m_hi ]^2
                           with s_h^2 the variance of the e_hi among the n_h companies read in stratum h
```

A stratum read whole adds nothing to the variance. A company without a line of the domain enters with m = 0 and y = 0. In the tagged path the same formulas hold with single values as the units (m = 1). Two read companies per stratum are the least for s_h^2; that is why the allocation gives at least 2.

The same estimator gives the share of companies with at least one wrong line (y = 0 or 1 per company, m = 1), which needs no assumption about clustering at all.

### 6.2 Intervals that suit small counts

With error rates of a few percent and tens to a few hundred lines, "estimate plus or minus 1.96 standard errors" fails: it has no width when no error is found, and it is too narrow when few are found (section 6.4 shows how much). The proposal:

- **One stratum or the whole, some lines wrong.** The Clopper-Pearson interval, computed on an effective sample size instead of the number of lines: `n_eff = R (1 - R) / v(R)`, reduced by the factor (t of the lines / t of the companies' degrees of freedom) squared, with `x_eff = R * n_eff` wrong lines. This is the method of Korn and Graubard for survey data‡. Clopper-Pearson is chosen because it never covers less than it says for independent trials‡; the Wilson interval is narrower and can cover less near zero‡.
- **A floor.** With few wrong lines v(R) is itself badly estimated. The effective size is therefore never taken larger than the sample's structure gives under a correlation rho_floor (`floor_effective_size` in the program), with rho_floor the larger of 0.1 and the correlation estimated from all companies read for the product (section 6.3).
- **No line wrong.** The upper end is `1 - 0.025^(1/n_eff)`, with `n_eff` under rho_floor. Beside it the bound with every company counted as one line is given, which needs no assumption.
- **A stratum read whole.** No interval; the count is the count. What remains is the error of the second reader (section 7.4).

### 6.3 Clustering by company

The design handles it in four places: companies are the units of the draw; the variance is taken between companies (section 6.1); the effective size carries the design effect `1 + rho (b - 1)`, where b is the size-weighted mean number of lines per company; and the share of companies with a wrong line is reported beside the share of lines. After the check, rho is estimated by the one-way analysis of variance over the companies read (`anova_icc` in the program), per product, and replaces the planning value in later planning.

### 6.4 A coverage test on simulated errors

The program put simulated errors on the real numbers of agent lines per company (each company with its own error probability from a beta distribution with the stated mean and correlation), drew companies at random as size A or B allocates them, and counted how often an interval held the true rate of the simulated population. 1,000 repetitions per case; a case is one group of companies (all agent lines, or one of the four versions) at one error rate (2% or 5%; for size B with a correlation of 0.1 or 0.3 also 10%).

| kind of data | option (training side) | correlation within a company put in | correlation used as the floor of the interval | cases (groups times error rates) | lowest share of intervals that hold the true rate (percent) | highest | for comparison, estimate plus or minus 1.96 standard errors: lowest share (percent) | highest | all agent lines at an error rate of 5%: share that hold the true rate (percent) | their mean half-width (points) | planned half-width (points) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| simulated | B | 0.0 | 0 | 10 | 95.8 | 99.1 | 74.4 | 93.2 | 95.8 | 1.73 | 1.7 |
| simulated | B | 0.0 | 0.1 | 10 | 98.8 | 100.0 | 74.4 | 93.2 | 98.8 | 2.12 | 1.7 |
| simulated | B | 0.0 | 0.1 or the estimate from all companies read, whichever is larger | 10 | 98.8 | 100.0 | 74.4 | 93.2 | 98.8 | 2.12 | 1.7 |
| simulated | B | 0.0 | 1 | 10 | 100.0 | 100.0 | 74.4 | 93.2 | 100.0 | 4.64 | 1.7 |
| simulated | B | 0.1 | 0 | 15 | 93.4 | 98.2 | 69.6 | 93.0 | 93.7 | 2.11 | 2.1 |
| simulated | B | 0.1 | 0.1 | 15 | 96.5 | 99.8 | 69.6 | 93.0 | 96.7 | 2.24 | 2.1 |
| simulated | B | 0.1 | 0.1 or the estimate from all companies read, whichever is larger | 15 | 96.6 | 99.9 | 69.6 | 93.0 | 97.3 | 2.27 | 2.1 |
| simulated | B | 0.1 | 1 | 15 | 100.0 | 100.0 | 69.6 | 93.0 | 100.0 | 4.66 | 2.1 |
| simulated | B | 0.3 | 0 | 15 | 89.0 | 95.9 | 63.6 | 93.0 | 92.4 | 2.60 | 2.8 |
| simulated | B | 0.3 | 0.1 | 15 | 93.0 | 99.0 | 63.6 | 93.0 | 93.8 | 2.64 | 2.8 |
| simulated | B | 0.3 | 0.1 or the estimate from all companies read, whichever is larger | 15 | 97.2 | 99.6 | 63.6 | 93.0 | 97.4 | 2.91 | 2.8 |
| simulated | B | 0.3 | 1 | 15 | 99.8 | 100.0 | 63.6 | 93.0 | 99.8 | 4.59 | 2.8 |
| simulated | A | 0.1 | 0 | 10 | 94.5 | 99.3 | 34.4 | 87.6 | 94.5 | 3.71 | 3.8 |
| simulated | A | 0.1 | 0.1 | 10 | 98.4 | 99.8 | 34.4 | 87.6 | 98.4 | 4.07 | 3.8 |
| simulated | A | 0.1 | 0.1 or the estimate from all companies read, whichever is larger | 10 | 98.5 | 99.8 | 34.4 | 87.6 | 98.5 | 4.16 | 3.8 |
| simulated | A | 0.1 | 1 | 10 | 100.0 | 100.0 | 34.4 | 87.6 | 100.0 | 8.59 | 3.8 |
| simulated | A | 0.3 | 0 | 10 | 89.8 | 99.4 | 33.4 | 81.1 | 90.3 | 4.44 | 5.1 |
| simulated | A | 0.3 | 0.1 | 10 | 96.0 | 99.7 | 33.4 | 81.1 | 96.0 | 4.65 | 5.1 |
| simulated | A | 0.3 | 0.1 or the estimate from all companies read, whichever is larger | 10 | 98.2 | 99.8 | 33.4 | 81.1 | 98.2 | 5.32 | 5.1 |
| simulated | A | 0.3 | 1 | 10 | 99.9 | 100.0 | 33.4 | 81.1 | 99.9 | 8.43 | 5.1 |

- The plain rule holds the true rate far less often than 95% when counts are small: as little as 33.4% (size A) and 63.6% (size B).
- With the floor of section 6.2 (the larger of 0.1 and the estimate from all companies read) the interval held the true rate in 96.6% to 100.0% of the repetitions under size B and in 98.2% to 99.8% under size A. It is on the safe side: it is wider than needed when the true correlation is small.
- A fixed floor of 0.1 is enough when the true correlation is at most 0.1 (96.5% or more) and falls a little short when it is 0.3 (93.0% in the worst case).
- No floor (0) falls short in several cases (down to 89.0%).
- A floor of 1 held the true rate in 99.8% or more of the repetitions and is about twice as wide.
- The planned half-widths of section 5 are close to the mean half-widths of the simulation when the correlation put in is the one assumed: for all agent lines at 5% under size B, 2.1 points planned against 2.27 with the floor. When the correlation put in is 0, the interval with the floor is wider than planned (2.12 against 1.7).

These are results on simulated errors under one model of clustering. They show that the interval rule behaves as intended under that model; they say nothing about the true error rates.

### 6.5 Differences between versions, epochs and other groups

For two groups that share no stratum (two versions, two epochs) the difference of the weighted rates has the variance `v(R_1) + v(R_2)`. For two domains that cut across the strata (two statuses, two item groups) the difference is estimated in one piece, with the residual of a company taken for the difference itself. With enough wrong lines in both groups, the interval is the difference plus or minus t times the square root of that sum, with the companies' degrees of freedom. With few wrong lines, my judgement is to compare the shares of companies with at least one wrong line by Fisher's exact test‡, which is valid under clustering at the price of power. Six pairs of versions or fifteen pairs of epochs are many comparisons; the tables of section 5.4 show the level divided by the number of pairs beside the plain level.

### 6.6 Weights for the goal

Three different things are called weights; they should not be mixed.

1. **Design weights** N_h / n_h undo the unequal chances of the draw. They are part of the estimator (section 6.1) and are not a choice.
2. **Allocation weights** shift reads toward a group before the draw (`--power`, `--symbol-weight`).
3. **Weights of use** u for a value say how much a wrong value matters for the goal. The weighted rate is then `sum(w u y) / sum(w u m)`, with w the design weight. With u = 1 for the values of a measure in use of companies with a price symbol and u = 0 otherwise, it is the error rate of the values that can enter the analysis today; its precision is that of the matching domain (section 5.4: read whole under `whole`). Any other weights of use (for example by the number of fiscal years or of months with prices that a value can inform) are the student's to set, and they can be set after the draw, because they do not change it.

## 7. (f) The check itself

### 7.1 Who reads

- The first readers were Sonnet 5.5 helper agents for the spot checks† and programs for the other products. The guide's rule is that for a sample the second read comes from another model†.
- **My judgement:** one configuration for all second reads, also for reports whose values came from programs only, so that differences between strata are not mixed with differences between second readers. Opus 5.5 at effort xhigh is the configuration that the guide's test ran on whole reports†; Fable 5.2 was not tested as a reader†. The student or the AI's main session chooses.
- One agent at a time; agents download nothing; no record is handed to an agent† (the guide's rules).

### 7.2 What the second reader is given, and what not

Given:

1. The report text of the company (numbered rows).
2. One instruction file that states the definitions in force now: the item table of `instructions for a spot check.md` and the points of the added files that change what counts (the value comes from the primary statement; when to answer "not disclosed"; the proportion rule; the ruling on bank revenue; the ruling on cash from operations). It has to be written as one file for the check, so that the reader needs no history. Writing it is not part of this job.
3. All nine items, for every report. Not only the items that were open: the reader must not learn which items the programs settled, and the same read has to cover the program-accepted values and the pattern-reader picks of the report. If the student wants the share counts of the pattern reader checked, the number of shares on the cover is a tenth item.
4. The answer form of the spot checks (ten columns).

Not given:

- the first answer file, the request file (it holds the programs' picks), the accepted values, the pattern reader's picks;
- the search-hit file. **My judgement:** the answers of e4 to e6 were made with it as a map, and a second reader led by the same map can repeat a wrong place. The price is a longer read. The option is to give it for the long texts only;
- the stratum, the version, or anything about why the company was drawn;
- files of other companies.

How much is read: the whole text from the first row to the last, as in a reference read, for texts up to 9,000 rows†. For the longer ones (67 of the 1,869 texts of the run) the options are a whole read in pieces at a higher cost, or a read led by the search-hit file. The mode is recorded per report, so that results can be split by it.

For a tagged value the reader is given the fetched filing as text and is asked for the bottom lines of the consolidated income statement of every fiscal year shown: net income, the part attributable to the owners, the amount available to common shareholders, with scale, currency, period end and months. The reader is not given the tagged value, the method or the fiscal year that was drawn.

### 7.3 What programs check

- The form of every answer of the second reader, with the existing form check†.
- That every number of the second reader stands in the row it cites†.
- The comparison of section 2.3, field by field, and the kind of every difference by the rules of section 2.4 (same digits and another scale: scale; the first number standing in the second reader's row in another column: period or column; and so on). The program prints the two cited rows side by side for the third look.
- The older-rule test of section 2.1 for the lines made before a ruling.

### 7.4 How a difference is settled

1. Every line on which the two readings differ gets a third look that is limited to the rows the two answers cite and a few rows around them. The two answers are shown as A and B in an order set by the key of section 8, so that the third reader does not know which is the first answer.
2. The third reader is a third configuration, or a person: the AI's main session reading the printed rows, or the student.
3. Outcomes: the first answer is right; the second is right; both are defensible under the definitions; neither is right. Only "the second is right" and "neither" count as errors of the extracted value. "Both defensible" is listed for the student (section 2.4).
4. A line that the third look cannot settle is "not settled"; the error rate is then given twice, once with these lines as right and once as wrong.

Two readers that agree can both be wrong in the same way. To bound that, a small keyed subsample of agreeing lines can be looked at by the third reader. As an example of what such a look can show: 60 agreeing lines with none found wrong bound the share of jointly wrong lines at 6.0%, and 150 lines at 2.4%.

### 7.5 What is recorded

Per read: company or filing; SHA-256 of the text read and of the instruction file; model, effort, tokens, time; whether the text was read whole. Per line: the unit of the frame; stratum and weight from the sample file; every field of both answers; the comparison per field; the kinds of difference; the outcome of the third look and who made it; the two judgements of section 2.1; the marks "citation", "convention", "overtaken by a ruling", "both defensible", "not settled". The records are written by programs from the answer files.

## 8. (g) The draw

### 8.1 The key

Inside a stratum the units are put in the ascending order of

```
SHA-256( "<seed text>|<draw name>|<stratum>|<unit>" )
```

and the first n are taken. The unit is the company number in the text path and the unit id of the frame in the tagged path. This is the construction of `General tools/split_tool.py` (`order_key`), with the draw name in the place of the split name. No random generator and no clock is used.

- **The seed text is the student's.** It should be written into the decision record before the program is run with it, and not changed after a look at what it draws.
- **A dry run never uses the seed text** and never shows which units a seed would draw. The program writes only when it is given both `--seed-text` and `--write-sample` with a path that does not exist; it creates the file with exclusive creation and replaces nothing.
- **A larger size holds the smaller one.** The order inside a stratum does not depend on n, and in the tables of this document the number of every stratum grows from A to B to C (checked for all strata of both paths). With the same seed text, inputs and set-up, the units of size A are therefore among those of size B, and those of B among those of C. A check can start with A and be widened without losing a read. For other numbers the allocation table of the program shows whether every stratum grows; rounding by largest remainders can in rare cases lower one stratum by one when the total grows. If the student wants to widen after seeing results, the rule for widening should be fixed before the first read.

### 8.2 Keeping the draw reproducible

- The sample file begins with lines of provenance: the SHA-256 of the program, of the frame, of the features, of the table of prompt versions, of the economy table and of the ticker key; the seed text; the draw name; every setting; the numbers drawn. Below the header it has one row per value: stratum, number of units in the stratum, number drawn, weight, rank and key, the columns of the frame, and for the text path the line of the order file, the prompt version and the rule epoch, and for both paths the price symbol, the economy tier, the last report and the measure fed.
- `--verify-sample` builds the table again from the same arguments and compares it line by line with the file.
- The draw changes if any input file changes, because strata, counts and labels come from them. A draw should therefore be made once, on files whose hashes are on record, and the reads should start from the sample file and not from a new run.

I tested the writing path once with a seed text that says it is a test ("TEST ONLY, not the student's seed text (program test by the helper agent)"), into the session's scratchpad. A separate scratch program checked by brute force that the file held exactly the units with the smallest keys in all 24 text strata and all 20 tagged strata of size A (104,430 tagged values keyed), that a second writing to the same path was refused, and that the verification found the file identical. I then deleted the file. It was no sample of the project, no number in this document comes from it, and no company of it was looked at.

### 8.3 The test side: the options, nothing decided

The student's rule (decision record, entry 144†): the test set may be viewed and tested against, and nothing measured on it may influence what is done on the training side.

| Option | What is drawn | What follows |
|---|---|---|
| Training side only (`--side training`) | the tables of this document | Findings can be used to change instructions, programs and rules; changes found on the training side and then applied to both sides are within the rule. The test side is not seen. It is expected to be alike, since the master split is a keyed split and every company of the text path stood in one stratum of it† |
| The test side as its own sample (`--side test`) | the same set-up at the same effort: 73 reads of report texts (32 of them in strata read whole) and 39 tagged filings under size B | Gives an error rate for the test-side values. Under the rule it may be reported and may not lead to a change of method that touches the training side. If it is drawn, my judgement is to hold it back until the methods are fixed from the training-side findings |
| Both sides as one population (`--side pooled`) | 332 reads and 189 tagged filings under size B | The most precise figure for all values. Every change made after it would rest in part on test-side measurements, which the rule forbids, unless no change follows from the check |
| Later | nothing now | The test side can be drawn with the same seed text at any later time; the training-side draw does not depend on it |

## 9. (h) Limits and open points

**Limits of the design**

1. **Versions are compared across different companies.** The rule that made the order file is not known†; that the versions fell on like companies is an assumption that the features on disk support (the make-up by form, size and country can be compared) and cannot prove.
2. **A version differs in several things at once**, and the effort of the first 238 lines is not on record†. A difference between versions cannot be put down to one cause.
3. **The rule epochs are my grouping** of the addendum's boundaries. Another grouping gives other strata; `--agent-strata prompts` avoids the grouping at the price of more strata.
4. **The second reader is no truth.** The check measures differences that a third look confirms. Two readers can agree on a wrong value; section 7.4 can bound that and cannot remove it.
5. **Only extracted values are in the frame** (section 2.5). Missed values are counted only in the sampled reports.
6. **The planning figures assume a correlation of 0.1** between values of one company. The only measurement is 0.097 from 15 companies of another product. If the truth is 0.3, the half-widths are larger (section 5.3), and the interval rule of section 6.2 still holds on simulated errors.
7. **The price symbol comes from today's ticker key**, built by name matching for delisted stocks (section 4.4). Reading whole the companies that have a symbol today does not cover a company that gets one later.
8. **The economy tier is by address**, and an address is not where the income is†.
9. **The tagged path needs fetches**, one at a time through the gate†, on a disk with little room†. From 2019‡ to 2021‡ the SEC phased in a format in which the tag sits in the printed page itself‡; for such filings a check of the number against the print shows little, and the check of the line, the period and the currency is what remains. I did not check this at a source.
10. **The texts above 9,000 rows** (67 of 1,869) need a decision on how they are read (section 7.2).
11. **What is not built**: the instruction file for the second reader, the comparing program, the estimation program (the functions `estimate_rate` and `rate_interval` of `allocation_and_draw.py` can be imported), and the fetch of filings for the tagged path.

**Open points for the student** (nothing is decided or started)

1. Whether to check at all now, and which products: the pattern reader's picks are checked as a by-product; companies with such picks only are not read unless asked.
2. The size: A, B, C or own numbers.
3. The side: training, test, both, or the test side later (section 8.3).
4. The cut of the spot-check run: versions, epochs or prompts (section 4.2); a further cut along the order (section 4.3).
5. The use for the goal: ignore, strata, whole or eligible; a weight of use (sections 4.4 and 6.6).
6. The second reader's model and effort; whether the search-hit file is given for long texts; who makes the third look (section 7).
7. The seed text and the draw name (section 8).
8. Whether methods 4 and 5 to 9 of the profit table count as profit, and whether values with a fiscal year end before 2010 or after 2025 are in (section 5.5).
9. Whether the 124 lines "unclear" and the 32 companies whose answer file was written again after a faulty form get a look of their own outside the sample:

| companies with an agent answer | of them with an answer file written again |
|---|---|
| 1,013 | 32 |

## 10. The runs behind the numbers

All runs are dry runs of `allocation_and_draw.py` with the Python of the project's environment, started as `python -I -B`. `H` is this folder and `T` is `Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts written.tsv` of the variant. Each run also had `--texts-written T`. The outputs were kept in the session's scratchpad and are not in the project; any run can be repeated.

| Run | Arguments after `allocation_and_draw.py` |
|---|---|
| sizes A, B, C on the training side | `--side training --option A` (and `B`, `C`), each with `--usd-per-read 1.39 --seconds-per-read 83`; the run for B also with `--strata-counts "H/sampling frame - strata counts.tsv"`, `--known-counts` (the counts of section 3.4 and the two examples of section 7.4) and `--icc-companies`, `--icc-errors` (the 15 companies of the sample of entry 258 and their judged picks) |
| sides | `--side test --option B`, `--side pooled --option B`; `--side test` and `--side pooled` with `--option A` and `--option C` and `--summary-only` |
| cuts of the spot-check run | `--side training --option B --agent-strata versions`; the same with `prompts`; `--side training --option B --order-breaks 510` |
| use for the goal | `--side training --option B --goal ignore`; `--goal strata`; `--goal strata --symbol-weight 2 --summary-only`; `--goal eligible`; `--agent-strata versions --goal ignore --summary-only` |
| allocation rule and extra reads | `--side training --option B --power 0 --summary-only`; `--power 1 --summary-only`; `--pattern-only-reads 20 --summary-only` |
| simulated errors | `--side training --option B --summary-only --simulate-coverage 1000 --simulate-rates 0.02,0.05,0.10 --simulate-rhos 0.1`; the same with `--simulate-rhos 0.3`; with `--simulate-rates 0.02,0.05 --simulate-rhos 0.0`; and `--side training --option A --summary-only --simulate-coverage 1000 --simulate-rates 0.02,0.05 --simulate-rhos 0.1,0.3` |
| the program's own tests | `--self-test` (55 tests, none failed); `--self-test --plant-error` (the planted test failed, as it must) |

The program file as it stood for these runs has the SHA-256 42e8714fb005b1474d92333198e2190d579ca4110f6ad573b152e4bb1fd4959a (worked out when this document was put together, with a hash command and not by the program itself).

The settings of the run for size B on the training side, with the hashes of the files read:

| label | value |
|---|---|
| frame | sampling frame - units.tsv |
| frame, SHA-256 (first 16 of 64) | cfebc3289d7640c5 |
| frame, rows read | 160,163 |
| company features | company features.tsv |
| company features, SHA-256 (first 16 of 64) | 05fcb0dde9b72827 |
| companies in the features | 21,317 |
| prompt versions | spot-check prompt versions by line.tsv |
| prompt versions, SHA-256 (first 16 of 64) | 0ce8bdf101c3cf5c |
| prompt versions in the table | 15 |
| economy table | economic data on disk by country.tsv |
| economy table, SHA-256 (first 16 of 64) | 796b63ab40e0462f |
| countries in the economy table | 89 |
| ticker key | key.tsv |
| ticker key, SHA-256 (first 16 of 64) | 304223b7a2e3e087 |
| rows of the ticker key | 14,381 |
| companies with a symbol in the ticker key | 11,049 |
| companies of the text path in the frame | 2,011 |
| rows of the frame that contradict an earlier row of the same company (side, form, size, country or version) | 0 |
| side | training |
| option | B (training side: 160 report texts drawn at random and 150 tagged filings) |
| cut of the spot-check run | epochs |
| breaks along the order file | none |
| use for the research goal | whole |
| weight of a sampled stratum of companies with a price symbol | 1.0 |
| an agent group is read whole up to this many companies | 8 |
| companies in the scope of the text budget on this side (agent groups and accepted only, before any rule by the price symbol) | 1,352 |
| the same on the training side | 1,352 |
| report texts to draw at random on this side | 160 |
| report texts in strata read whole, on top | 106 |
| report texts to read in all | 266 |
| extra reads for pattern only, in run | 0 |
| tagged values on this side (before any rule by the price symbol) | 104,430 |
| tagged values on the training side | 104,430 |
| tagged filings to fetch and read on this side | 150 |
| least companies in a form cell before it is merged | 12 |
| power of the allocation | 0.5 |
| correlation within a company assumed for planning | 0.1 |
| least companies per sampled text stratum | 2 |
| sampled text strata that share the budget | 12 |
| budget below the least per stratum | no |
| least values per tagged stratum of method, form and period | 4 |
| least values per part when such a stratum is cut in two by the price symbol | 2 |
| confidence level of every interval (percent) | 95 |

The counts that the program made from the frame were compared with `sampling frame - strata counts.tsv`:

| lines in the file | lines counted here | lines with the same two counts | lines that differ or are in one only |
|---|---|---|---|
| 439 | 439 | 439 | 0 |

## Appendix A. Values and companies by product and feature (all sides)

Printed by the program from the frame. The 30 rows of product by single item are left out here; the program prints them.

| feature | product | value of the feature | values | companies |
|---|---|---|---|---|
| version_or_method | agent_spot_check | v1 effort (not given) | 228 | 42 |
| version_or_method | agent_spot_check | v2 effort (not given) | 1,061 | 196 |
| version_or_method | agent_spot_check | v3a effort high | 3,452 | 639 |
| version_or_method | agent_spot_check | v3a effort max | 3 | 1 |
| version_or_method | agent_spot_check | v3b effort high | 731 | 135 |
| version_or_method | pattern_reader | cover of the report | 1,673 | 1,673 |
| version_or_method | pattern_reader | first row anywhere | 1,509 | 726 |
| version_or_method | pattern_reader | first row under the fitting heading | 2,874 | 714 |
| version_or_method | pattern_reader | near the balance sheet that balances | 10,305 | 1,520 |
| version_or_method | program_accepted | agreement of methods | 6,970 | 1,475 |
| version_or_method | program_accepted | identity rule | 69 | 69 |
| version_or_method | tagged_profit | 1 read: net income | 117,015 | 14,330 |
| version_or_method | tagged_profit | 2 read: profit including minority owners | 6,221 | 1,549 |
| version_or_method | tagged_profit | 3 read: profit under international standards | 6,111 | 953 |
| version_or_method | tagged_profit | 4 read: net income available to common shareholders | 1,729 | 415 |
| version_or_method | tagged_profit | 6 read: income from continuing operations | 95 | 40 |
| version_or_method | tagged_profit | 7 calculated: income before tax minus income tax | 85 | 35 |
| version_or_method | tagged_profit | 8 calculated: comprehensive income minus other comprehensive income | 5 | 2 |
| version_or_method | tagged_profit | 9 calculated: earnings per share times average shares | 27 | 17 |
| item_group | agent_spot_check | balance totals | 1,339 | 484 |
| item_group | agent_spot_check | physical assets and capital expenditure | 1,367 | 815 |
| item_group | agent_spot_check | profit and cash | 1,225 | 773 |
| item_group | agent_spot_check | revenue and interest | 1,544 | 937 |
| item_group | pattern_reader | balance totals | 5,248 | 1,959 |
| item_group | pattern_reader | other items | 1,673 | 1,673 |
| item_group | pattern_reader | physical assets and capital expenditure | 2,798 | 1,535 |
| item_group | pattern_reader | profit and cash | 3,857 | 2,001 |
| item_group | pattern_reader | revenue and interest | 2,785 | 1,882 |
| item_group | program_accepted | balance totals | 3,235 | 1,137 |
| item_group | program_accepted | physical assets and capital expenditure | 1,325 | 907 |
| item_group | program_accepted | profit and cash | 1,528 | 1,053 |
| item_group | program_accepted | revenue and interest | 951 | 779 |
| item_group | tagged_profit | profit and cash | 131,288 | 15,572 |
| measure fed | agent_spot_check | helper, no measure (H01, H02) | 1,236 | 851 |
| measure fed | agent_spot_check | measure in use (C01 to C04, C07, C10) | 2,855 | 927 |
| measure fed | agent_spot_check | used by a rule (C11, C12) | 1,384 | 887 |
| measure fed | pattern_reader | helper, no measure (H01, H02) | 2,594 | 1,773 |
| measure fed | pattern_reader | measure in use (C01 to C04, C07, C10) | 10,548 | 2,010 |
| measure fed | pattern_reader | used by a rule (C11, C12) | 3,219 | 1,878 |
| measure fed | program_accepted | helper, no measure (H01, H02) | 1,527 | 1,192 |
| measure fed | program_accepted | measure in use (C01 to C04, C07, C10) | 4,242 | 1,427 |
| measure fed | program_accepted | used by a rule (C11, C12) | 1,270 | 979 |
| measure fed | tagged_profit | measure in use (C01 to C04, C07, C10) | 131,288 | 15,572 |
| status | agent_spot_check | found | 4,086 | 975 |
| status | agent_spot_check | not disclosed | 1,265 | 631 |
| status | agent_spot_check | unclear | 124 | 38 |
| status | pattern_reader | found | 16,361 | 2,011 |
| status | program_accepted | found | 7,039 | 1,475 |
| status | tagged_profit | found | 131,288 | 15,572 |
| currency class | agent_spot_check | (none) | 1,180 | 536 |
| currency class | agent_spot_check | USD | 3,516 | 870 |
| currency class | agent_spot_check | other | 779 | 112 |
| currency class | pattern_reader | a currency note kept | 1,582 | 303 |
| currency class | pattern_reader | no currency note | 14,779 | 2,002 |
| currency class | program_accepted | (not read) | 7,039 | 1,475 |
| currency class | tagged_profit | USD | 124,783 | 14,785 |
| currency class | tagged_profit | other | 6,505 | 940 |
| report_form | agent_spot_check | 10-K | 3,558 | 713 |
| report_form | agent_spot_check | 10-Q | 651 | 127 |
| report_form | agent_spot_check | 20-F | 1,007 | 143 |
| report_form | agent_spot_check | 40-F | 259 | 30 |
| report_form | pattern_reader | 10-K | 11,682 | 1,431 |
| report_form | pattern_reader | 10-Q | 1,862 | 239 |
| report_form | pattern_reader | 20-F | 2,391 | 287 |
| report_form | pattern_reader | 40-F | 426 | 54 |
| report_form | program_accepted | 10-K | 5,624 | 1,129 |
| report_form | program_accepted | 10-Q | 857 | 196 |
| report_form | program_accepted | 20-F | 547 | 146 |
| report_form | program_accepted | 40-F | 11 | 4 |
| report_form | tagged_profit | 10-K | 114,832 | 13,698 |
| report_form | tagged_profit | 10-K/A | 1,991 | 897 |
| report_form | tagged_profit | 10-KT | 123 | 64 |
| report_form | tagged_profit | 10-KT/A | 5 | 3 |
| report_form | tagged_profit | 20-F | 11,879 | 1,740 |
| report_form | tagged_profit | 20-F/A | 824 | 311 |
| report_form | tagged_profit | 40-F | 1,542 | 256 |
| report_form | tagged_profit | 40-F/A | 92 | 47 |
| size_bucket | agent_spot_check | large | 3,350 | 621 |
| size_bucket | agent_spot_check | medium | 1,307 | 255 |
| size_bucket | agent_spot_check | small | 818 | 137 |
| size_bucket | pattern_reader | large | 10,734 | 1,234 |
| size_bucket | pattern_reader | medium | 3,963 | 524 |
| size_bucket | pattern_reader | small | 1,664 | 253 |
| size_bucket | program_accepted | large | 4,367 | 852 |
| size_bucket | program_accepted | medium | 1,966 | 409 |
| size_bucket | program_accepted | small | 706 | 214 |
| size_bucket | tagged_profit | (unknown) | 131,288 | 15,572 |
| country_group | agent_spot_check | United States | 3,427 | 680 |
| country_group | agent_spot_check | other country | 1,388 | 225 |
| country_group | agent_spot_check | unknown | 660 | 108 |
| country_group | pattern_reader | United States | 10,165 | 1,253 |
| country_group | pattern_reader | other country | 3,451 | 415 |
| country_group | pattern_reader | unknown | 2,745 | 343 |
| country_group | program_accepted | United States | 5,149 | 1,064 |
| country_group | program_accepted | other country | 1,223 | 274 |
| country_group | program_accepted | unknown | 667 | 137 |
| country_group | tagged_profit | United States | 109,356 | 12,523 |
| country_group | tagged_profit | other country | 21,678 | 2,964 |
| country_group | tagged_profit | unknown | 254 | 85 |
| period_bucket | agent_spot_check | (unknown) | 1,089 | 502 |
| period_bucket | agent_spot_check | 2010-2011 | 1,823 | 451 |
| period_bucket | agent_spot_check | 2012-2015 | 678 | 115 |
| period_bucket | agent_spot_check | 2016-2020 | 361 | 64 |
| period_bucket | agent_spot_check | 2021-2026 | 14 | 4 |
| period_bucket | agent_spot_check | before 2010 | 1,510 | 351 |
| period_bucket | pattern_reader | (unknown) | 3,349 | 1,794 |
| period_bucket | pattern_reader | 2010-2011 | 5,636 | 864 |
| period_bucket | pattern_reader | 2012-2015 | 1,322 | 242 |
| period_bucket | pattern_reader | 2016-2020 | 719 | 141 |
| period_bucket | pattern_reader | 2021-2026 | 67 | 16 |
| period_bucket | pattern_reader | before 2010 | 5,268 | 804 |
| period_bucket | program_accepted | (unknown) | 327 | 171 |
| period_bucket | program_accepted | 2010-2011 | 3,208 | 660 |
| period_bucket | program_accepted | 2012-2015 | 416 | 130 |
| period_bucket | program_accepted | 2016-2020 | 233 | 72 |
| period_bucket | program_accepted | 2021-2026 | 25 | 7 |
| period_bucket | program_accepted | before 2010 | 2,830 | 566 |
| period_bucket | tagged_profit | 2010-2011 | 15,848 | 8,451 |
| period_bucket | tagged_profit | 2012-2015 | 31,953 | 9,969 |
| period_bucket | tagged_profit | 2016-2020 | 36,803 | 9,689 |
| period_bucket | tagged_profit | 2021-2026 | 37,471 | 9,331 |
| period_bucket | tagged_profit | before 2010 | 9,213 | 4,800 |
| side | agent_spot_check | test | 1,104 | 218 |
| side | agent_spot_check | training | 4,371 | 795 |
| side | pattern_reader | test | 3,238 | 400 |
| side | pattern_reader | training | 13,123 | 1,611 |
| side | program_accepted | test | 1,499 | 308 |
| side | program_accepted | training | 5,540 | 1,167 |
| side | tagged_profit | test | 26,858 | 3,117 |
| side | tagged_profit | training | 104,430 | 12,455 |
| industry_division | tagged_profit | construction | 1,358 | 149 |
| industry_division | tagged_profit | farming, forestry, fishing | 755 | 100 |
| industry_division | tagged_profit | finance, insurance, real estate | 28,657 | 3,746 |
| industry_division | tagged_profit | manufacturing | 46,107 | 4,975 |
| industry_division | tagged_profit | mining | 9,801 | 1,146 |
| industry_division | tagged_profit | no code | 795 | 194 |
| industry_division | tagged_profit | public administration and other | 73 | 15 |
| industry_division | tagged_profit | retail trade | 6,107 | 691 |
| industry_division | tagged_profit | services | 24,301 | 3,121 |
| industry_division | tagged_profit | transport and utilities | 10,248 | 1,079 |
| industry_division | tagged_profit | wholesale trade | 3,086 | 356 |

## Appendix B. Form cells of the text path and the stratum each goes to (training side)

| group | report form | companies | stratum | how the stratum is read |
|---|---|---|---|---|
| agent e1 first task file, no price symbol | 10-K | 24 | agent e1 first task file, no price symbol / all forms | sampled |
| agent e1 first task file, no price symbol | 10-Q | 6 | agent e1 first task file, no price symbol / all forms | sampled |
| agent e1 first task file, no price symbol | 20-F | 3 | agent e1 first task file, no price symbol / all forms | sampled |
| agent e1 first task file, with a price symbol | 20-F | 2 | agent e1 first task file, with a price symbol / all forms | read whole |
| agent e2 second task file, no price symbol | 10-K | 76 | agent e2 second task file, no price symbol / 10-K | sampled |
| agent e2 second task file, no price symbol | 10-Q | 12 | agent e2 second task file, no price symbol / 10-Q | sampled |
| agent e2 second task file, no price symbol | 20-F | 12 | agent e2 second task file, no price symbol / 20-F or 40-F | sampled |
| agent e2 second task file, no price symbol | 40-F | 5 | agent e2 second task file, no price symbol / 20-F or 40-F | sampled |
| agent e2 second task file, with a price symbol | 10-K | 5 | agent e2 second task file, with a price symbol / all forms | read whole |
| agent e2 second task file, with a price symbol | 20-F | 4 | agent e2 second task file, with a price symbol / all forms | read whole |
| agent e3 second task file, proportion rule, no price symbol | 10-K | 25 | agent e3 second task file, proportion rule, no price symbol / all forms | sampled |
| agent e3 second task file, proportion rule, no price symbol | 10-Q | 5 | agent e3 second task file, proportion rule, no price symbol / all forms | sampled |
| agent e3 second task file, proportion rule, no price symbol | 20-F | 3 | agent e3 second task file, proportion rule, no price symbol / all forms | sampled |
| agent e3 second task file, proportion rule, with a price symbol | 10-K | 2 | agent e3 second task file, proportion rule, with a price symbol / all forms | read whole |
| agent e4 third task file, interim bank rule, no price symbol | 10-K | 4 | agent e4 third task file, interim bank rule, no price symbol / all forms | read whole |
| agent e4 third task file, interim bank rule, no price symbol | 20-F | 2 | agent e4 third task file, interim bank rule, no price symbol / all forms | read whole |
| agent e5 third task file, bank ruling, no price symbol | 10-K | 336 | agent e5 third task file, bank ruling, no price symbol / 10-K | sampled |
| agent e5 third task file, bank ruling, no price symbol | 10-Q | 52 | agent e5 third task file, bank ruling, no price symbol / 10-Q | sampled |
| agent e5 third task file, bank ruling, no price symbol | 20-F | 65 | agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | sampled |
| agent e5 third task file, bank ruling, no price symbol | 40-F | 12 | agent e5 third task file, bank ruling, no price symbol / 20-F or 40-F | sampled |
| agent e5 third task file, bank ruling, with a price symbol | 10-K | 32 | agent e5 third task file, bank ruling, with a price symbol / all forms | read whole |
| agent e5 third task file, bank ruling, with a price symbol | 20-F | 8 | agent e5 third task file, bank ruling, with a price symbol / all forms | read whole |
| agent e5 third task file, bank ruling, with a price symbol | 40-F | 5 | agent e5 third task file, bank ruling, with a price symbol / all forms | read whole |
| agent e6 third task file, company number for N, no price symbol | 10-K | 64 | agent e6 third task file, company number for N, no price symbol / all forms | sampled |
| agent e6 third task file, company number for N, no price symbol | 10-Q | 12 | agent e6 third task file, company number for N, no price symbol / all forms | sampled |
| agent e6 third task file, company number for N, no price symbol | 20-F | 8 | agent e6 third task file, company number for N, no price symbol / all forms | sampled |
| agent e6 third task file, company number for N, no price symbol | 40-F | 2 | agent e6 third task file, company number for N, no price symbol / all forms | sampled |
| agent e6 third task file, company number for N, with a price symbol | 10-K | 5 | agent e6 third task file, company number for N, with a price symbol / all forms | read whole |
| agent e6 third task file, company number for N, with a price symbol | 10-Q | 1 | agent e6 third task file, company number for N, with a price symbol / all forms | read whole |
| agent e6 third task file, company number for N, with a price symbol | 20-F | 3 | agent e6 third task file, company number for N, with a price symbol / all forms | read whole |
| accepted only, no price symbol | 10-K | 410 | accepted only, no price symbol / 10-K | sampled |
| accepted only, no price symbol | 10-Q | 64 | accepted only, no price symbol / 10-Q | sampled |
| accepted only, no price symbol | 20-F | 50 | accepted only, no price symbol / 20-F or 40-F | sampled |
| accepted only, with a price symbol | 10-K | 31 | accepted only, with a price symbol / all forms | read whole |
| accepted only, with a price symbol | 10-Q | 1 | accepted only, with a price symbol / all forms | read whole |
| accepted only, with a price symbol | 20-F | 1 | accepted only, with a price symbol / all forms | read whole |
| pattern only, in run | 10-K | 67 | pattern only, in run / 10-K or 10-Q | read only if extra reads are asked for |
| pattern only, in run | 10-Q | 3 | pattern only, in run / 10-K or 10-Q | read only if extra reads are asked for |
| pattern only, in run | 20-F | 46 | pattern only, in run / 20-F or 40-F | read only if extra reads are asked for |
| pattern only, in run | 40-F | 16 | pattern only, in run / 20-F or 40-F | read only if extra reads are asked for |
| pattern only, sample report | 10-K | 88 | pattern only, sample report / 10-K | read only if extra reads are asked for |
| pattern only, sample report | 10-Q | 18 | pattern only, sample report / 10-Q | read only if extra reads are asked for |
| pattern only, sample report | 20-F | 18 | pattern only, sample report / 20-F or 40-F | read only if extra reads are asked for |
| pattern only, sample report | 40-F | 3 | pattern only, sample report / 20-F or 40-F | read only if extra reads are asked for |

## Appendix C. Cells of the tagged path and the stratum each goes to

| method group | form group | period group | values on both sides | companies on both sides | values on the chosen side | companies on the chosen side | stratum |
|---|---|---|---|---|---|---|---|
| 1 | 10-K | 2012 to 2020 | 57,283 | 10,717 | 45,597 | 8,555 | method 1 / 10-K / fiscal year end 2012 to 2020 |
| 1 | 10-K | 2021 to 2026 | 29,779 | 7,618 | 23,743 | 6,076 | method 1 / 10-K / fiscal year end 2021 to 2026 |
| 1 | 10-K | to 2011 | 20,357 | 7,067 | 16,169 | 5,622 | method 1 / 10-K / fiscal year end to 2011 |
| 1 | 20-F or 40-F | 2012 to 2020 | 3,249 | 716 | 2,588 | 581 | method 1 / 20-F or 40-F / all periods |
| 1 | 20-F or 40-F | 2021 to 2026 | 2,984 | 738 | 2,408 | 593 | method 1 / 20-F or 40-F / all periods |
| 1 | 20-F or 40-F | to 2011 | 812 | 269 | 635 | 214 | method 1 / 20-F or 40-F / all periods |
| 1 | amendment, transition report or other form | 2012 to 2020 | 906 | 704 | 735 | 567 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 1 | amendment, transition report or other form | 2021 to 2026 | 146 | 111 | 125 | 92 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 1 | amendment, transition report or other form | to 2011 | 1,499 | 606 | 1,166 | 488 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 2 | 10-K | 2012 to 2020 | 2,796 | 833 | 2,244 | 675 | method 2 / 10-K / all periods |
| 2 | 10-K | 2021 to 2026 | 1,252 | 420 | 965 | 320 | method 2 / 10-K / all periods |
| 2 | 10-K | to 2011 | 1,481 | 657 | 1,175 | 531 | method 2 / 10-K / all periods |
| 2 | 20-F or 40-F | 2012 to 2020 | 262 | 83 | 213 | 67 | method 2 / 20-F or 40-F / all periods |
| 2 | 20-F or 40-F | 2021 to 2026 | 224 | 80 | 178 | 61 | method 2 / 20-F or 40-F / all periods |
| 2 | 20-F or 40-F | to 2011 | 53 | 26 | 49 | 23 | method 2 / 20-F or 40-F / all periods |
| 2 | amendment, transition report or other form | 2012 to 2020 | 31 | 25 | 22 | 18 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 2 | amendment, transition report or other form | 2021 to 2026 | 2 | 2 | 2 | 2 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 2 | amendment, transition report or other form | to 2011 | 120 | 47 | 74 | 33 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 3 | 10-K | 2012 to 2020 | 5 | 1 | 0 | 0 | method 3 / 10-K, 20-F or 40-F / all periods |
| 3 | 10-K | 2021 to 2026 | 4 | 2 | 2 | 1 | method 3 / 10-K, 20-F or 40-F / all periods |
| 3 | 20-F or 40-F | 2012 to 2020 | 2,864 | 755 | 2,246 | 597 | method 3 / 10-K, 20-F or 40-F / all periods |
| 3 | 20-F or 40-F | 2021 to 2026 | 2,934 | 785 | 2,316 | 628 | method 3 / 10-K, 20-F or 40-F / all periods |
| 3 | amendment, transition report or other form | 2012 to 2020 | 246 | 106 | 201 | 88 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 3 | amendment, transition report or other form | 2021 to 2026 | 58 | 38 | 53 | 35 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 4 | 10-K | 2012 to 2020 | 982 | 299 | 763 | 236 | method 4 / 10-K, 20-F or 40-F / all periods |
| 4 | 10-K | 2021 to 2026 | 66 | 27 | 51 | 19 | method 4 / 10-K, 20-F or 40-F / all periods |
| 4 | 10-K | to 2011 | 637 | 289 | 507 | 227 | method 4 / 10-K, 20-F or 40-F / all periods |
| 4 | 20-F or 40-F | 2012 to 2020 | 13 | 6 | 9 | 4 | method 4 / 10-K, 20-F or 40-F / all periods |
| 4 | 20-F or 40-F | 2021 to 2026 | 2 | 1 | 2 | 1 | method 4 / 10-K, 20-F or 40-F / all periods |
| 4 | 20-F or 40-F | to 2011 | 13 | 6 | 10 | 5 | method 4 / 10-K, 20-F or 40-F / all periods |
| 4 | amendment, transition report or other form | 2012 to 2020 | 5 | 5 | 3 | 3 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 4 | amendment, transition report or other form | to 2011 | 11 | 6 | 10 | 5 | methods 1 to 4 / amendment, transition report or other form / all periods |
| 5 to 9 | 10-K | 2012 to 2020 | 102 | 51 | 83 | 43 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | 10-K | 2021 to 2026 | 18 | 11 | 16 | 9 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | 10-K | to 2011 | 70 | 37 | 55 | 31 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | 20-F or 40-F | 2012 to 2020 | 9 | 5 | 7 | 3 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | 20-F or 40-F | to 2011 | 2 | 1 | 2 | 1 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | amendment, transition report or other form | 2012 to 2020 | 3 | 3 | 1 | 1 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | amendment, transition report or other form | 2021 to 2026 | 2 | 1 | 2 | 1 | methods 5 to 9 / all forms / all periods |
| 5 to 9 | amendment, transition report or other form | to 2011 | 6 | 5 | 3 | 3 | methods 5 to 9 / all forms / all periods |

## Sources named from memory (‡)

None of these was read for this job; authors, years and titles are from the helper agent's memory and may be inexact.

- Clopper, C. J., and Pearson, E. S. (1934), on the exact interval for a binomial share, Biometrika.
- Korn, E. L., and Graubard, B. I. (1998), on intervals for small shares estimated from survey data, Survey Methodology.
- Brown, L. D., Cai, T. T., and DasGupta, A. (2001), on interval estimation for a binomial proportion, Statistical Science (the comparison of the Wilson and Clopper-Pearson intervals).
- Kish, L. (1965), Survey Sampling (the design effect of a cluster sample).
- Cochran, W. G. (1977), Sampling Techniques (stratified samples and ratio estimators).
- Bankier, M. D. (1988), on power allocations between strata, The American Statistician.
- Fisher's exact test, and the one-way analysis-of-variance estimate of an intra-cluster correlation: textbook methods.
- That lower SEC company numbers belong to older registrants, that 40-F is the annual report form of certain Canadian filers and 20-F that of other foreign private issuers, and the years of the phase-in of tags inside the printed page: the helper agent's general knowledge.

# Collection coverage: the tiers of economies, and which companies data collection covers

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-27; written anew at 16:06 of the same day after the student's decision of 15:59 (decision record, entry 394). This is the one file that lists and explains the tiers. Changed on 2026-11-30 after the student's decision of 09:57 (entry 413): the IMF's yearly debt series may stand in for the BIS's quarterly one in tiers B and C. Sections 2 to 5, 7 and 8 were brought up to date, and the numbers are those of the build of 10:01 on that day.

**Who decided what.**

- The **tiers** and the **home economy** of a company are definitions of the AI (2026-11-27). The student has not ruled on them; the student has used them.
- **Which tiers are covered** is the student's order (entry 385): “Remove jurisdictions and companies that meet provide information that is as informative as tier D, E, or lower. I want to exclude them from data collection coverage.” Tier C stays (entry 387): “I will not drop jurisdictions with tier C data.”
- **That only companies processed so far are covered** is the student's plan (entry 390): “My plan now is to limit the analysis and data collection to companies that have been processed so far and which meet the criteria for tier C or higher. I also plan to keep the US companies analyzed so far in the list of business whose data should be filled in if needed.” The student made it the rule of the coverage table at 15:59 (entry 394), in answer to the AI's question whether to limit the table to the 16,103 processed companies that have a profit figure: “Yes, the 16,103”
- **That the IMF's yearly debt series may stand in for the BIS's quarterly one** is the student's decision of 2026-11-30 (entry 413). The AI had asked whether a yearly IMF debt series may stand in for the BIS quarterly one in the tier rule; the answer: “Yes, widen” Which series count and how many periods are enough (section 2) is the AI's reading; the student had the table of what would enter before them when deciding.
- What **"processed"** and **"profit figure"** mean (section 3) is the AI's reading. The student had it before them when deciding.
- That companies without a home economy count as "lower" is the AI's reading of the words "or lower".

Numbers marked [V..] are recomputed by `Checks/check_collection_coverage.py` from the tables in `Processed data/Collection coverage/` and from the files they are built from.

## 1. The home economy of a company

The economy whose measures are attached to a company:

- the country of the currency in which the company reports its tagged profit, if that currency is not the U.S. dollar (for the euro: the address country if it is a member of the euro area, otherwise the euro area as a whole, code XM);
- otherwise the country of the company's address;
- none, if no address is known or the address is only a place of registration (Cayman Islands, Bermuda, British Virgin Islands and the like).

An address or a currency does not say where a company earns its income (measure E08 of the register; revenue by geography was dropped, entry 107).

## 2. The tiers

A tier says how well the measures of an economy are known for 2010 to 2025. The rule is the function `tier_of` in `General tools/collection_coverage.py`.

| Tier | What is known | What is missing |
|---|---|---|
| A | The BIS series of government debt and of private debt on disk for 48 or more of the 64 quarters. Household income, output and consumer spending by the quarter or finer. Consumer prices by the month. Publication-date editions for output and for prices. The United States is in A through its own monthly accounts on disk. | nothing the rule asks for |
| B | A series of private debt: the BIS's by the quarter or, where the BIS has none, the IMF's two debt series by the year (see below). Output and consumer spending by the quarter or finer. Consumer prices by the month. | household income by the quarter; for some, publication dates or the government debt series; for 15 economies, debt by the quarter |
| C | A series of private debt: the BIS's by the quarter or, where the BIS has none, the IMF's two debt series by the year. Consumer prices by the month. | output or consumer spending by the quarter; for 12 economies, debt by the quarter |
| D | Yearly World Bank series only (10 or more of the 14 indicators on disk have 12 or more of the 16 years). | every series finer than a year in the lists read, or a debt series that the rule accepts |
| E | Less than that. | |
| none | The company has no home economy. | everything |

"By the quarter or finer" means: the economy has a series in the lists of areas that are on disk in `Data downloads/DBnomics/` (BIS, OECD, IMF, Eurostat; source S077). A list says that a series exists, not from which period. The measures behind the families are those of `Measures register.tsv`: government debt E01, private debt E02, household income E03 and E04, output E05, consumer spending E06, wages E07.

**The IMF's series in place of the BIS's (since 2026-11-30; entry 413).** For an economy without the BIS's quarterly series of private debt, the rule looks at the IMF's files on disk (`Data downloads/IMF/`, source S079) and counts the periods of 2010 to 2025 that have a value:

- the two debt series by the year: government debt of the World Economic Outlook (actual years only) and private debt of the Global Debt Database, each with 12 or more years;
- for tier B also: real GDP and real private consumption in the IMF's quarterly accounts, each with 48 or more of the 64 quarters, and the IMF's consumer price index with 144 or more of the 192 months;
- for tier C: the consumer price index with 144 or more months.

Tier A is unchanged, and so is every economy that has the BIS's series. The table economies.tsv names in its column debt_series_behind_the_tier which series stands behind a tier, and holds the five counts. 27 economies have their tier in this way: 15 in tier B and 12 in tier C.

## 3. The student's rule

**A company is covered if all three hold:**

1. its home economy is in tier A, B or C (entries 385 and 387; tiers B and C as widened by entry 413);
2. it was processed when the list was limited, on 2026-11-27 at 15:59 (entry 394);
3. it has a profit figure (entry 394).

**What the two words mean** (the AI's reading; the functions `group_of`, `has_profit_figure` and `company_covered` in `General tools/collection_coverage.py`):

| Group of a company | Processed | Has a profit figure |
|---|---|---|
| Its profit by fiscal year is in the profit table | yes | yes |
| Report text, read by an agent | yes | if the agent found a net income, or the two program readers accepted one |
| Report text, no request to an agent was written | yes | if the two program readers accepted a net income |
| Tagged facts read, no profit by fiscal year found | yes | no |
| Statement files only | yes | no |
| Report text, waiting for an agent read | no | |
| No data on any path | no | |

Condition 3 follows row C01 of `Measures register.tsv`: a company without profit goes on the list of companies left out.

**An economy is covered** if its tier is A, B or C and it has a covered company.

**What "outside coverage" does:**

- The collection programs pass these companies and economies over: no agent read, no fetch of prices, no fetch of economy series for them.
- Nothing is deleted. The list of companies, the processed tables and the master split stay as they are, and what was already collected for these companies stays on disk (entry 234: a dropped company stays on record).
- The table that the programs read is `Processed data/Collection coverage/companies.tsv`, column covered; for economies it is the file economies.tsv beside it, column covered. The column tier_covered in both says what the tier alone would allow.
- **The list is fixed.** It is the state of the files at the build of 2026-11-30, 10:01, which the student's decision of entry 413 allowed: 68 companies entered and none left. Condition 2 still means the state of 2026-11-27, 15:59. A new build that would change the set of covered companies is refused, unless the option `--covered-set-may-change` is given. A company comes into coverage only by a new word of the student, followed by such a build.
- **No agent read is needed any more.** Every request without an answer is of a company outside coverage (section 4). The run stays paused (entry 363), and its program finds nothing to read.

## 4. The numbers

| Tier | Tier covered | Home economies with a company | Of them with a covered company | Companies | Covered |
|---|---|---|---|---|---|
| A | yes | 22 | 21 [V12] | 16,424 | 14,505 [V13] |
| B | yes | 31 | 30 | 875 | 797 [V14] |
| C | yes | 15 | 13 | 989 | 869 [V15] |
| D | no | 3 | | 7 | 0 |
| E | no | 5 | | 56 | 0 |
| none | no | | | 2,966 | 0 |

- **Covered:** 16,171 [V01] companies in 64 [V02] home economies. Of them 15,244 [V16] have their profit by fiscal year in the profit table, 890 [V17] are of the report-text path and were read by an agent, and 37 [V18] are of that path without a request. The 927 [V19] of the report-text path have their profit figure in the files of the run, from one report each. 68 of the covered companies, in 24 economies, entered on 2026-11-30 (entry 413): 38 in tier B and 30 in tier C.
- **Sides of the master split:** 12,924 [V23] of the covered companies are on the training side and 3,247 [V24] on the test side.
- **Not covered:** 5,146 [V03] companies.
  - Outside tiers A to C: 3,029 [V05]. These are 63 [V06] in 8 [V07] economies of tiers D and E, and 2,966 [V08] without a home economy.
  - In tiers A to C, which hold 18,288 [V04] companies: 2,117 [V09]. Of them 722 [V10] waited for an agent read, and 1,395 [V11] were processed without a profit figure (1,378 with tagged facts and no profit by fiscal year, 10 with statement files only, 7 of the report-text path whose answer holds no net income).
- **Stock symbols:** 8,814 [V20] covered companies have a symbol in the key. Only for them can a price be fetched.
- **For the price side:** 5,921 [V28] covered companies have 5 or more fiscal years with profit and a listed price and are operating businesses.
- **Requests of the report-text path:** 810 [V21] have no agent answer; 0 [V22] of them are of a covered company.

**Covered economies** (covered companies in brackets):

- Tier A: United States (13,203); Canada (695); United Kingdom (180); Japan (70); Australia (57); Ireland (54); Germany (41); Greece (39); Netherlands (33); France (23); the euro area as a whole (19); Chile (17); Spain (13); Sweden (13); Belgium (12); Italy (11); Denmark (12); Finland (5); Norway (4); Hungary (3); Czechia (1).
- Tier B: Hong Kong (192); Israel (180); Singapore (110); Brazil (63); Switzerland (48); Mexico (32); Luxembourg (29); India (20); South Korea (19); Argentina (19); South Africa (17); Colombia (9); Peru (7); Cyprus (6); Dominican Republic (7); Indonesia (7); Philippines (8); New Zealand (4); Thailand (5); Türkiye (5); Slovak Republic (1); Ukraine (1); Albania (1); Bulgaria (1); Costa Rica (1); Ecuador (1); Latvia (1); Malta (1); Nigeria (1); Romania (1).
- Tier C: China (775); Malaysia (55); United Arab Emirates (12); the Russian Federation (9); Georgia (3); Uruguay (4); Viet Nam (2); Kazakhstan (3); Tanzania (2); Barbados (1); Jordan (1); Cambodia (1); Lebanon (1).

Of these, 14 economies of tier B (Peru to Romania in the list, without Indonesia, New Zealand, Thailand and Türkiye) and 10 of tier C (all but China, Malaysia and the Russian Federation) have their tier through the IMF's yearly debt series.

**Economies outside coverage:**

- Tiers A to C without a covered company: Portugal (tier A; its one company waited for an agent read), El Salvador (tier B), Grenada and Moldova (tier C). None of the 5 companies of the four was processed with a profit figure.
- Tier D: Macao (5), Armenia (1), Montenegro (1). The IMF's Global Debt Database holds no private debt series for them.
- Tier E: Taiwan (38), Puerto Rico (14), U.S. Virgin Islands (2), Guam (1), the Channel Islands (1). The IMF's files hold no quarterly accounts, no consumer prices and no private debt for them.

## 5. Things the student may want to know before relying on the table

1. **Three economies would move from tier B to tier A** (South Korea, Mexico, Colombia): the OECD's quarterly accounts by sector hold their household income (`Data source catalogue.md`, section 16.5). That list is not on disk as a file, so the table does not have it. It changes no coverage.
2. **Taiwan is outside; the Philippines is covered since 2026-11-30.** The BIS publishes no debt series for either. The IMF's files give the Philippines yearly debt, quarterly accounts and monthly prices (tier B; its 8 companies are covered). For Taiwan the IMF's files hold the yearly government debt only. Official national series were found for both by helper agents (`Data source catalogue.md`, sections 16.2 and 16.4); none is fetched. Taiwan has 38 companies, 11 of them with 5 or more fiscal years of profit and a listed price.
3. **Puerto Rico, the U.S. Virgin Islands and Guam** use the U.S. dollar and have no series under their own codes (17 companies together). Whether they are read with the series of the United States is not ruled; under the rule as it stands they are outside.
4. **Companies without a home economy** are 2,966. 2,024 of them have no data on any path; 268 have profit by fiscal year.
5. **The companies that waited for an agent read** (722) are not a random part of the list. Each has one report on the report-text path, and 538 [V29] of these reports were filed in 2010 or 2011. Leaving them out leaves out companies that filed without tagged facts in those years.
6. **A covered company is not a complete company.** The values of the company items other than profit are in no table, prices are on disk for 4 companies, and no table of economy measures exists. What is missing and how long it takes: `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/note (written by the AI, 2026-11-27).md`, sections 3 to 5. (State of 2026-11-27, 16:06. Since the evening of that day the other items and the tables of measures exist; see `Work in progress.md`.)
7. **Added 2026-11-30: the IMF's data portal and the wider tier rule** (the student's permission of 09:25 and decision of 09:57; decision record, entries 411 and 413). The AI's note `Ad hoc/2026-11-30 IMF data for the gaps of the economies/note (written by the AI, 2026-11-30).md` describes the state before the decision.
   - **What entered.** 27 economies got tier B or C through the IMF's yearly debt series, 24 of them with a covered company. 68 companies entered: 54 on the training side and 14 on the test side; 65 with their profit by fiscal year in the profit table and 3 of the report-text path. 17 of the 68 have profit, 5 or more years of a listed price and an operating business.
   - **What the new economies lack.** A debt series by the quarter (all 24). Household income by the quarter (23 of them). Real GDP by the quarter in the IMF's files (6 of them: the United Arab Emirates, Barbados, Cambodia, Lebanon, Tanzania, Viet Nam). A model has to be told where a measure is missing (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`, section 13).
   - **The AI's assessment before the decision** was that the gain in precision is small (17 more companies on 5,904 for a relation between a company's own figures and its price). The student decided to widen.
   - **For the 40 economies covered before,** the IMF's files fill the IMF's columns of E01 and E02 and add quarterly output and private consumption; they do not fill household income, spending by category or wages.
8. **Added 2026-11-30 at 11:05: coverage is decided by what data exist, not by what a company adds** (the student's question of 11:02; decision record, entries 427 and 428). None of the three conditions of section 3 looks at the size of a measure of the business or weighs what a company would add to an analysis: the first rests on what is known of the company's economy, the second on whether the company had been processed, the third on whether a profit figure exists. The rule also does not look at how many fiscal years a company has, how many of the other items it has, whether it has a stock symbol, or how many companies of its economy and industry are already covered. The one step that ranks companies by an objective of the kind of information is the order of the price fetch (`Data collection pipeline.md`, section 5): it orders the covered companies and does not change who is covered. Its equations and assumptions: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 4.
9. **Added 2026-11-30 at 12:04: options for a rule that weighs what a company adds, drafted and not decided** (decision record, entries 429 and 430). The AI's note `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/note (written by the AI, 2026-11-30).md` gives options on who is covered (keep the rule; keep it and add a table that marks for every company whether it is an operating business, has two fiscal years of profit in a row, and has a served symbol with a fiscal year of profit beside a listed price; narrow the list to operating businesses with two fiscal years of profit in a row, 13,692 companies; widen the list) and on which companies get a price first. Its main finding for this document: for the 16,171 covered companies the company data are processed, so a stricter rule would save nothing on that side; the price fetch is where choosing companies saves a scarce resource. The rule of section 3 stays as it is until the student decides.
10. **Added 2026-11-30 at 13:47: the price fetch ends with one run of eight hours on 2026-12-01** (the student's orders of 12:16 and 13:23; decision record, entries 431, 433 and 435). Who is covered does not change. What changes is how many covered companies get prices: 382 had them when the last order was built, and the stretch that can still be fetched holds 522 more, so 904 of the 8,563 companies that a provider serves if every request is answered. Which companies these are is decided by a keyed draw (`Ad hoc/2026-11-30 Keyed draw for the last price fetch/note (written by the AI, 2026-11-30).md`). An analysis that needs prices can use only these companies; the tables of company measures still hold all covered companies.

## 6. Tier C: what an analysis would still need

This section is about the three economies that were in tier C before 2026-11-30. Since then 12 more economies are in tier C through the IMF's yearly debt series (section 2); the IMF's files hold no quarterly accounts for them, or too few quarters.

Before 2026-11-30 tier C was China, Malaysia and the Russian Federation: 952 companies, 839 of them covered; 779 with profit by fiscal year, 229 with 5 or more fiscal years of profit and a listed price. Program: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/tier_c.py`.

**Company measures.** Nothing beyond what every tier needs. Their profit comes from the same tagged facts. The values of the other company items need the one program that is not built yet for any tier. No agent read is needed for them.

**Economy measures by the year: on disk.** For all three, the BIS series of government debt and of private debt have all 64 quarters, and the World Bank's yearly series are on disk, among them GDP and household consumption in constant 2015 U.S. dollars (15 or 16 of the 16 years). Two gaps: for China, GNI per person has 1 year of 16 and the World Bank's central government debt none (the BIS series stands in for debt).

**Economy measures by the quarter: partly missing.**

| Economy | Missing in the lists on disk | What the research found (catalogue, sections 16.4 and 16.5) | Still missing after that |
|---|---|---|---|
| China | output, consumer spending | the IMF's quarterly accounts have real GDP; the statistics office publishes growth rates by the quarter, and household income per person as a sum from January | consumer spending by the quarter |
| Malaysia | output, consumer spending, household income | the IMF's quarterly accounts and the official open-data interface have real GDP and household consumption from 2015 Q1 | both before 2015; household income (yearly only) |
| Russian Federation | consumer spending, household income | not researched | both |

Filling the first column of gaps is a fetch of a few series by program, not an extraction by agents.

**Fetched on 2026-11-27 under the student's permission of entry 387** (`General tools/fetch_economy_series.py`; the IMF's quarterly accounts, file in `Data downloads/IMF/`, read with the function sdmx_series of `General tools/economy_files.py`): of the 64 quarters of 2010 to 2025, real GDP has a value in 60 for China and for the Russian Federation (from 2011 Q1) and in 44 for Malaysia (from 2015 Q1); GDP at current prices in 64, 64 and 44; real household consumption in 60 for the Russian Federation (from 2011 Q1), in 44 for Malaysia and in none for China. (Corrected on 2026-11-27 at 15:46: this line first gave 64 quarters of GDP for China and the Russian Federation without saying that the count was of GDP at current prices; decision record, entry 392.) The counts are printed by `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/target_list.py`, command economies. The tier table was not built again with them; by the rule Malaysia and the Russian Federation would then be in tier B.

**Units common to the whole data set.**

- **Cheapest: measures without a currency.** Growth rates, ratios (profit to assets, debt to GDP) and directions (profit rose or fell) are the same in any currency. The first looks of 2026-11-27 used only such measures.
- **Where a level is needed** (size, magnitudes across companies): convert with **one fixed exchange rate per currency**, the student's idea. The yearly average of 2015 fits, because the World Bank's series on disk are in constant 2015 U.S. dollars: 6.2854 yuan, 3.9111 ringgit, 61.3392 roubles to the dollar (BIS, on disk).
- **Why a fixed rate and not each year's rate.** A fixed rate multiplies every year of a company by the same number, so growth and direction stay as in the company's own currency. Each year's rate mixes the currency's swings into the company's figures. On the training side, for the 680 [V25] covered companies that report in another currency, the direction of profit from one fiscal year to the next is the other way round in dollars at each year's rate in 114 [V26] of 3,975 [V27] pairs (2.87 percent; counted before the limit of entry 394, which does not change it, because each of these companies has its profit in the profit table); for the companies of China in 21 of 1,191. The rouble moved by 12.51 percent a year on average against the dollar, and by 59.05 percent in its largest year.
- **What a fixed rate does not do.** It does not take inflation out: a rouble of 2010 and a rouble of 2025 are converted alike. To compare levels over many years, the value is first put into the prices of one year with the economy's price index, then converted at the fixed rate. That is what "constant 2015 U.S. dollars" means.
- **What cannot be computed.** A quarterly value cannot be made from a yearly one without inventing data (the course's rule: never invent data). What can be computed from published figures: an index of output from published growth rates, chained from any base value. Since the measures are growth rates, the base value does not matter.

## 7. How the table is built, and its checks

- `General tools/collection_coverage.py build --overwrite` writes `Processed data/Collection coverage/` (economies.tsv, companies.tsv, record.json with the inputs' hashes and a fingerprint of the list of covered companies). Its inputs are the table of companies with their home economy and the table of readings, both written by programs of `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/` and `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/`; the files of the report-text run in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/` (the fixed order of requests, the answer files, the table of accepted values); and the BIS and World Bank files on disk. Since 2026-11-30 also the IMF's files, counted by the function imf_by_economy of `Ad hoc/2026-11-30 IMF data for the gaps of the economies/imf_coverage.py`.
- The build refuses to change the set of covered companies unless `--covered-set-may-change` is given. The build of 16:03 on 2026-11-27 was made with that option at the student's decision of entry 394: 2,102 companies left the set and none entered. The build of 10:01 on 2026-11-30 was made with it at the student's decision of entry 413: 68 companies entered and none left.
- `General tools/collection_coverage.py show` prints the counts.
- The table as it stood before, with every company of tiers A to C covered (built at 14:44), was kept in the folder Processed data/Collection coverage, all companies of tiers A to C, built 14.44 (superseded 2026-11-27)/ until it was moved into the user's trash on 2026-12-02 at the student's order (decision record, entry 515). The table of 2026-11-27, 16:03, with 16,103 covered companies in 40 economies, is kept in `Processed data/Collection coverage, as limited on 2026-11-27 16.03 with 16,103 companies (superseded 2026-11-30, widened by the student's decision of 09.57)/`.
- Tests: `General tools/test_collection_coverage.py` (30 tests of the tier rule, the groups and the rule on companies, with a planted-error mode).
- The numbers of this file: `Checks/check_collection_coverage.py`.

## 8. How the rule came about (2026-11-27 and 2026-11-30)

| Time | Entry | What |
|---|---|---|
| 14:38 | 385 | the student took tiers D and E "or lower" out of coverage |
| 15:03 | 387 | the student kept tier C |
| 15:25 | 390 | the student stated the plan to limit analysis and collection to the companies processed so far; the AI counted what that means |
| 15:59 | 394 | the student made the plan the rule, with the AI's reading of it: the 16,103 processed companies that have a profit figure |
| 2026-11-30, 09:25 | 411 | the student permitted the IMF's data portal as a source and a wider coverage where the data meet the requirements |
| 2026-11-30, 09:57 | 413 | the student allowed the IMF's yearly debt series in place of the BIS's quarterly one in tiers B and C: 68 companies of 24 economies entered, and 16,171 companies in 64 economies are covered |

## 9. Companies left out by a list (added 2026-11-30 at 21:24; decision record, entries 459 and 460)

- **The rule has a fourth condition since 2026-11-30:** a company is covered if its home economy is in tier A, B or C, it was processed when the list was limited, it has a profit figure, **and it does not stand in `Companies left out of the collection.tsv`**. The student ordered it at 20:48 on 2026-11-30 (entry 459).
- **Who stands in the list:** 155 companies whose profit by fiscal year stands in more than one currency over their fiscal years (rule R1), and 4 with a purchase obligation tagged in a unit that is no currency (rule R2). `General tools/find_companies_to_leave_out.py` finds them and adds them; no program takes a row out.
- **The numbers now:** 16,012 covered companies (16,171 before; 159 left, none entered) in the same 64 home economies. In the coverage table the reason of a listed company begins "left out at the student's order (entry 459)" and names its rule.
- **Not left out:** 269 companies that mix currencies in another way. Whether they leave is the student's to say.
- **To put a company back:** take its row out of the list and run `General tools/collection_coverage.py build --overwrite --covered-set-may-change`; then stages 6 and 14.
- **The numbers of sections 3 and 4 above are those of the build of 10:01 on 2026-11-30.** The tables of that build are kept in `Processed data/` under a name that says so.

## 10. Six more companies left out; the companies of the list taken out of the master split (added 2026-11-30 at 22:48; decision record, entries 461 and 462)

- **The list has 165 rows since 22:27 on 2026-11-30:** 156 by rule R1, 4 by rule R2, and 5 by a third rule, R3: the money values of the company's fiscal years (the profit or another item) stand in more than one currency in another way than R1. The student ordered at 21:42 (entry 461): "remove the companies that use more than one currency over fiscal years from the possibility of being considered for data collection or augmentation."
- **Why six and not the 269 of section 9.** The 269 were counted on tables in which the items of one fiscal year could come from several annual reports. Since 22:36 stage 6 reads every value of a fiscal year from one report in one currency (`Data collection pipeline.md`, section 9). Counted on those tables, five companies have fiscal years in two currencies beside those of rule R1, and one more company falls under rule R1 because the report filed first for one of its fiscal years tags the profit in another currency than its other reports.
- **The numbers now:** 16,006 covered companies (16,012 before; 6 left, none entered) in the same 64 home economies. In the coverage table the reason of a listed company begins "left out at the student's order (entries 459 and 461)" and names its rule.
- **Out of the master split too.** `General tools/find_companies_to_leave_out.py take-out --overwrite` took the 165 companies out of `Processed data/Company list/companies.tsv` (21,152 rows now) and out of `Data splits/master/units.csv` (21,152 units in force, 4,235 on the test side). No side was drawn again: every company that stays has the side of the draw of 2026-11-25, and `General tools/split_tool.py check --split-name master` builds the units file of the draw again from the units in force and `Data splits/master/units taken out.csv`, with its SHA-256. A copy of a table for a model (`General tools/split_tool.py copy`) holds no row of a company that was taken out.
- **What still holds a row of a listed company, and why:** the coverage table (the row says "not covered" and names the rule: it is the mark that the company was dropped); the list itself with its evidence; `Data splits/master/units taken out.csv` with the side each had; the files as downloaded (the student's rule of entry 234: source files of a dropped company need not be removed; the 27 price files of 23 listed companies are named in `Processed data/Companies left out/`); tables kept from earlier builds under names that say superseded; and the key from stock symbols to companies, which says who held a symbol when (the price table is built for covered companies only).
- **To put a company back:** take its row out of the list, build the coverage anew, and run stages 4, 6 and 14. Its unit of the master split would have to be put back by hand from `Data splits/master/units taken out.csv`, with the side that stands there; no program does that.
- **Counted, not left out:** 136 covered companies with at least one value that their report states only in another currency than its row's; stage 6 sets such a value aside (259 values) and the company's other values stay. And 5 covered companies have no row in the tables of measures because every one of their fiscal year ends was left out by stage 6 (equity above total assets in each); none has a symbol in the key.

## 11. 128 more companies left out under three rules more (added 2026-12-01 at 08:26; decision record, entries 465 and 466)

- **The list has 293 rows since 07:57 on 2026-12-01:** 156 by rule R1, 4 by R2, 5 by R3, 127 by a fourth rule, R4, and 1 by a sixth, R6. The student answered at 07:22 (entry 465): “Remove the company if there are financial data values that cannot be converted into one universal measure by the pipeline.”
- **R4:** an annual report states a money value only in another currency than the currency of its row, and no other filing of the company states the item in the row's currency. Stage 6 sets such a value aside, because the pipeline converts no currency. These are the companies that section 10 names as "counted, not left out"; they were 136 then and are 127 now, because since this morning an item that another filing states in the row's currency is read there. For 81 of the 127 the values set aside are totals of commitments only. **R5:** a money item other than a purchase obligation in a unit that is no currency; no company has one. **R6:** every fiscal year end of the company was left out by stage 6, so that it has no row; one company (Kaskad Corp.).
- **How the AI read the sentence, and what it did not read into it:** `Data collection pipeline.md`, section 10.2. A company that reports every value in one currency other than the U.S. dollar stays.
- **The numbers now:** 15,878 covered companies (16,006 before; 128 left, none entered) in the same 64 home economies. In the coverage table the reason of a listed company begins "left out at the student's order (entries 459, 461 and 465)" and names its rule.
- **Out of the master split too:** `Processed data/Company list/companies.tsv` has 21,024 rows, and `Data splits/master/units.csv` 21,024 units in force (4,205 on the test side). 293 units stand in `Data splits/master/units taken out.csv` with the side they had (234 training, 59 test). No side was drawn again.
- **No covered company is without a row now.** Of the five of section 10, four have rows again: stage 6 corrects an equity that stands above total assets from the balance sheet of the same report. The fifth is the company of rule R6.
- **To put a company back:** as in section 10. To put all companies of rule R4 back, take out every row of the list whose rule begins R4.
- **The source files of the listed companies were not removed.** 41 price files of 36 listed companies are on disk and are named in `Processed data/Companies left out/price files on disk of the 293 companies left out by 07.57 on 2026-12-01 (source files marked as dropped; none was deleted).tsv`.

## 12. 292 companies put back under the student's answers of 12:47 (added 2026-12-01 at 13:45 by Claude Opus 5.5; decision record, entries 474 to 476)

- **The answers (entry 474), in the student's words:** when a value cannot be converted, “Only the value” leaves, with a flag; the companies of rules R1 and R3 come back “Only if they have no other defects and if the values they hold can be converted.” Since then rules R2, R4 and R5 flag a value and take no company out; R1 and R3 take a company out only if a money value of it cannot be converted into U.S. dollars; R6 is unchanged (`Data collection pipeline.md`, section 11.2).
- **The review of the 293 listed companies** (`General tools/find_companies_to_leave_out.py review`, run of 12:58; table `Processed data/Companies left out/review of the list under the rules of 2026-12-01 12.47, run of 2026-12-01 12.58.tsv`): 292 put back (156 of rule R1, 4 of R2, 5 of R3, 127 of R4); 160 of them hold values in two currencies, every one of which can be converted, and 132 hold values in one currency. One company stays listed: Kaskad Corp. (1680228), rule R6, no fiscal year end with values that can be true together.
- **The numbers now:** the list has 1 row; 16,170 covered companies (15,878 before; 292 entered, none left) in the same 64 home economies. `Processed data/Company list/companies.tsv` has 21,316 rows, and `Data splits/master/units.csv` 21,316 units in force (4,264 on the test side). The 292 units were put back with the side they were drawn and are recorded in `Data splits/master/units put back.csv`; the units file of the draw still checks (`General tools/split_tool.py check --split-name master`, 0 failures).
- **To put a company back** since 12:58: `General tools/find_companies_to_leave_out.py review --write`, then `put-back --overwrite` with the review table; it takes the company out of the list, writes the list of companies of stage 1 anew and puts the unit back into the master split. Then the coverage, stages 4, 6 and 14, as section 11.4 of `Data collection pipeline.md` says. Section 10's sentence that no program puts a unit back is overtaken.
- **The numbers of sections 3, 4 and 9 to 11 above are those of their day.**

# Open questions before the presentation to models is built

Written by the AI (Claude Fable 5.2) on 2026-12-02 at 18:04 (a time that the writing program read from the clock), for the student's answer of 17:57:02 (decision record, entry 539): “Wait. Check for uncertainties and open questions, tell me what you need or what is unknown, then let me resolve all open questions first.”

> **Added on 2026-12-02 at 18:53 (a time that the writing program read from the clock): five of these questions are answered and the release calendars are read. Section 8 at the end says what is answered, what the calendars show and what is still open; where it differs from the sections before it, section 8 holds.**

> **Added on 2026-12-02 at 20:32 (a time that the writing program read from the clock; decision record, entry 553): your rule on aligning economic data replaces my reading of entry 537. Read section 10 first: a value belongs to the period it measures and a model may read it for that period, whenever it was published. Sections 8.3 to 8.5 and 9 were written under the reading that is now replaced.**

Nothing of the plan is built, and no release calendar has been read. Every count below is of the training side of the master split unless its sentence says otherwise; the programs that counted them stand in this folder with their printed outputs. Where a point says "my proposal", it is a proposal and not a decision.

## 0. What is settled

| Point | Your decision | Entry |
|---|---|---|
| Which period of an economy series applies to a company's month (D2) | “Latest known by then”: the latest period that had ended, and whose publication delay had passed, by the end of the month | 537 |
| Which fiscal year of a company applies to a month (D1) | the latest fiscal year whose report was filed by the end of the month, at most 24 months old; “Models must be able to tell how old fiscal year metrics are.” | 539 |
| How the publication delays are set | from the release calendars of the sources, kept on disk and entered as sources with address and file name; you download where a source refuses me | 539 |
| Building | wait until the open questions are resolved | 539 |

## 1. What I need from you before I can read the release calendars

**Q1. How may a release calendar that is a web page be kept on disk?**
- **What blocks:** the download gate accepts no web page. Its verdict reads "a web page can hold scripts; web pages are kept as extracted text only". That rule carries out your condition of entry 18 for downloads.
- **Options:**
  - (a) I read each page in the built-in browser and keep the text of the page, without any markup, as a text file, with the address, the day and the SHA-256 of the file in `SOURCES.md`. The file would hold what I extracted, so it passes through my reading; for a long page I would keep the rows of the data sets we use and say that the file is an excerpt.
  - (b) You save each page as a PDF and I pass it through the gate's screening, as with the files you downloaded for the Philippines.
  - (c) The gate gets a new rule that keeps a web page as text after it has removed every script and tag. That changes a safety rule of the gate, so it needs your order.
- **Where a calendar exists as a plain file** (some agencies offer their schedule as a calendar file), the gate can take it as it is.

**Q2. Which calendars, and who fetches them?** The pages I would read, one for each source of a series that the economy table holds. The addresses are from my memory and are not confirmed; I would confirm each on the site.

| Source | For which series | Page I would look for | Known obstacle |
|---|---|---|---|
| BIS | E01 and E02 by the quarter; consumer prices, policy rates, exchange rates | the BIS's release calendar of statistics | none known; stats.bis.org answered the gate |
| BEA | E03, E05 (United States), E06, the PCE price index of E07 | the BEA's release schedule | none known |
| BLS | the weekly earnings of E07 | the BLS's schedule of the release "Usual Weekly Earnings" | not tried; the copy of the series on disk came through DBnomics |
| IMF | E01 by the year (World Economic Outlook), E02 by the year (Global Debt Database), E05 by the quarter | the publication dates of the Outlook's editions; the update notes of the database; the data portal's notes on its quarterly accounts | the IMF's DataMapper refused the gate; its interface for programs answered it |
| World Bank | E02 by the year | the update notes of the World Development Indicators | none known |
| OECD | E04 (household dashboard, sector accounts), E05 outside the United States | the OECD's calendar of statistical releases | the OECD's site refused a second request on 2026-11-25 |
| Eurostat | E04 (sector accounts by the quarter) | Eurostat's release calendar | not tried |
| National Bureau of Statistics of China | E04 for China | its release calendar | its host is not on the gate's list of trusted hosts |

- The app may ask you to allow each site in the built-in browser.
- If a site refuses me, I name the page and you download it, as you offered.

**Q3. Should measured delays replace a calendar where the files on disk already show them?**
- **What the files show.** The OECD's dated editions on disk (384 files, monthly editions of 2010-01 to 2025-12) state when each value first appeared. Counted over all areas of those files, for periods that were new in that span:
  - GDP volume by the quarter, 2,009 quarters: the first value appeared 3 months after the end of the quarter in the median; within 4 months for 97.7% of the quarters; the areas' medians run from 2 to 4 months.
  - Household consumption volume by the quarter, 2,006 quarters: 3 months in the median; within 4 months for 97.4%.
  - Consumer prices by the month, 6,001 months: 2 months in the median; within 2 months for 99.4%.
  - An edition is a monthly snapshot, so each delay is known to the month.
- **The question:** for these three kinds of series, use the measured delay (and which share of periods must it cover: the median, or 97% and more?), or the calendar all the same?

## 2. Open points on the delays themselves

**Q4. A calendar states coming release days, not past ones.** A delay taken from today's calendar assumes that the source published on the same rhythm from 2010 on. Past release days exist for some sources only (the BEA and the BLS keep earlier schedules; FRED's archive holds real publication days of U.S. series but refuses the gate). Do you accept today's schedule for all years, or do you want past schedules where a source keeps them?

**Q5. Sources without a calendar.** The IMF's quarterly accounts arrive as each country reports; the World Bank updates its yearly indicators a few times a year. Where no calendar gives a delay, what one download shows is a bound: the newest value in the file was published by the day of the download (for example: the IMF's quarterly GDP, 153 days after the end of its newest quarter in the median series; the World Bank's yearly series, 329 days). Use that bound as the delay, or keep such a series away from models?

**Q6. From days to months.** The rule works on month ends. A value released on the 26th of the month after its period is known by the end of that month: a delay of 1 month. A release that slips into the next month (the U.S. releases of late 2025 did) would then be used one month too early. Add a margin of one month to every delay, or take each calendar at its word?

**Q7. Should an economy value have a largest age, as company values have 24 months?** Some copies on disk stop early: for 9 of the 28 groups of series, every series' newest value was older than three periods of its rhythm on the day of the download (among them the weekly earnings of E07, which end in 2024-Q4, and the household income series of Eurostat; the question dialog of 17:57 said 8, which was a miscount of mine). Under "latest known by then" such a series hands out an ever older value for later months. My proposal: every economy value comes with its age in months, as company values do, and you set a largest age or none.

**Q8. Fiscal years without a stated rule.** For Hong Kong, Singapore and Thailand the IMF's file names a fiscal year (April to March, or October to September) and not the calendar year under which it is filed. My proposal: for "had ended by then", take the later of the two possible ends, so that no value is used early.

**Q9. The series kept beside the measures** (consumer prices, policy rates, exchange rates, unemployment, wages; 108,378 rows of the economy table, which has no sides). They are not measures of the register. May a model read them? If yes, they need delays too.

## 3. Open points on company values

**Q10. How a model is told the age of company values.** My proposal for the mechanism you asked for: beside the values of each company-month, three numbers that are never empty when a fiscal year applies: the months from the fiscal year end to the end of the month; the days from the day the report was filed to the end of the month; and the fiscal year end itself. For each economy value likewise the months from the end of its period. Is that the mechanism you mean, or do you want it in another form (for example as columns of the table of keys only)?

**Q11. Values that were read from a later filing.** By your ruling of entry 465, an item that a row's report lacks is read from another filing of the company. 25,340 of the 104,230 rows (24.3%) hold at least one value from a filing that was filed later than the row's own report: 38,528 values, 364 days later in the median. Such a value was not public when the row's report was filed. Options:
- (a) by value: a value is handed to a model only from the month in which its own filing was filed (the table of item values names that day for every value); before that its cell is empty with a mask;
- (b) by row, by the row's own report: simple, and a model would see those 38,528 values up to a year before they were public;
- (c) by row, by the last filing: nothing is seen early, and a row with such a value applies about a year later.

**Q12. Rows that can never apply.** 9,816 rows (9.4%) were filed more than 24 months after their fiscal year end; with your limit of 24 months they never apply to any month. 49 rows have a day filed before their fiscal year end, and 1 has none. My proposal: the 9,816 stay in the tables and simply never apply; the 49 and the 1 never apply either, and a column says why. Is that right, or should the 49 be looked into first?

**Q13. One home economy for all years.** A company's home economy was worked out once, from what it reports now. 131 of the 12,190 companies have rows in more than one stated currency, so for some earlier years the home economy may be another one. Keep one home economy for all years, or work it out for each row?

## 4. Stage 16 against "known by then" (found while I checked; I built these columns today)

Stage 16 was built before you decided on "latest known by then". Measured against that rule, some of its columns hold information from after the row's own report.

**Q14. The base year 2017 lies inside the window.** A level "at the prices and the exchange rate of 2017" of a year before 2017 is worked out with the consumer prices and the exchange rate of 2017. Beside the level as reported, it shows a model how prices and the exchange rate moved up to 2017. Options:
- (a) a base year before the window, 2009: every factor then uses only prices and rates up to the row's own date; one setting changes and step 16-company-forms runs again (about two minutes);
- (b) 2017 stays, and models are not given the adjusted level and the reported level together;
- (c) 2017 stays as it is.

**Q15. Columns that use later reports.**

| Column | What later information it holds |
|---|---|
| the share counts "on the basis of a later report" | every later split, because later reports restate the count |
| the estimated lease liability before the rule, and total liabilities with operating leases | the company's own lease ratio comes from its first report under the rule (2019 or later); the median ratio comes from all training-side companies of all years |
| the state "before its first report" of each accounting rule, against "no report with its tags" | whether the company will use the rule's tags later |

Known on the day of the row's report, and so in line with the rule: the levels (once Q14 is settled), flows per 365 days, the change from the year before inside one report, the totals without leases of a row under the rule, the flags against the row before, and the list of figures that this report restates.

Options: (a) models may not read the three kinds of columns above, and the legend marks them as written with hindsight; (b) I build forms "as known by then" for them (share counts on the basis of the latest report filed by the month; states as far as reports filed by then show; no estimate, or one with a ratio that was known by then); (c) they stay as they are.

## 5. Layout: my proposals for D3, D4 and D5

- **Q16 (D3).** Both forms of a measure side by side, as reported and adjusted; each model's own record says which it reads.
- **Q17 (D4).** The economy table as one copy for both sides, read through the loader without a side.
- **Q18 (D5).** For company values a table of keys: one row for each company-month with a price, with the fiscal year end that applies and the ages of Q10. For economy values no table: the rule and a small table of delays, one row for each group of series, kept in git like the other settings files.
- **Q19.** The first copies under `Data splits/master/` would be made by the split tool, the locked test copies among them. The split tool reads no packed table, so the price table would be copied unpacked. I make no copy before your word.

## 6. Limits that stay under "latest known by then"

- The values are those of the files on disk, as revised by late November 2026. The rule fixes when a value counts as known, not which revision a model sees. You chose this knowingly; first-published values exist on disk only for the three kinds of series of Q3.
- The price outcomes are unchanged.

## 7. Checked, and not open

- All 713 companies with a price have rows in the company table, so no company-month depends on the table of values read from report text.
- Of the 83,875 company-months with a price from 2010-01 to 2025-12, 74.5% have a fiscal year that applies under your rule (filed by the end of the month and at most 24 months old); 1.7% have only an older one, and 23.8% have none filed by then.
- The economy table with periods states the first and the last day of every period.

## 8. Added on 2026-12-02 at 18:53: your answers, the check of your assumption, the calendars read, and what is still open

The time in this heading was read from the clock by the program that wrote the section. Decision record, entries 541 to 547. Nothing is built. The sections above are left as they were written; where this section differs, this section holds.

### 8.1 Answered since this list was written

| Question | Your words | Entry |
|---|---|---|
| Q1, how a web page is kept on disk | “Keep extracted text” | 541 |
| Q3, measured delays | “Measured delays may replace a calendar. I assume you were right in claiming that "The OECD's dated editions on disk already show real delays for 2010 to 2025, counted over all their areas."” | 542 |
| Q6, a margin for late releases | “Enforce the yearly limits as they are (24 months maximum age of the economic or periodic measures versus the measure they are to be matched or paired with). For periods or windows below a year in length, you may give all measures a margin of one month for late releases.” | 543 |
| Q7, a largest age for economy values | 24 months, by the words of the row above, and for series of every rhythm: “Yes, all rhythms” | 543, 546 |
| Q9, the series kept beside the measures | “Models may read the series kept beside the measures (consumer prices, policy rates and the like) as long as it is included in the training data by the pipeline.” | 544 |

Three readings of mine that you have not confirmed:

- **R1.** The age of an economy value is counted to the end of the month of the price outcome with which it is paired, as for company values (D1), and not to the company's fiscal year.
- **R2.** “included in the training data by the pipeline” means: included in the tables that the pipeline prepares for models. The economy table holds no company, so it has no training side of its own. The test-set rule stays as it is.
- **R3.** You permitted the margin of one month and did not order it. I would use it for every series by the quarter or the month, and for no series by the year.

> **Added on 2026-12-02 at 19:25 (a time that the writing program read from the clock; decision record, entry 549): R1 is confirmed.** Your words: “Yes, price month”. The age of an economy value is counted to the end of the month of the price outcome with which it is paired. R2 and R3 are still unconfirmed, so point N8 of section 8.5 is now about those two only.

What the largest age does with a series by the year: a value that comes out d months after its year can be handed out for 25 − d months, from the month of its release to 24 months after its year. With 10 months that is 15 months, and the next year's value arrives 12 months after the one before it, so no month is left without a value.

### 8.2 Your assumption about the OECD's dated editions (entry 545)

**The sentence holds as far as the files go.** Program and printed output: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/check_what_the_oecd_editions_on_disk_cover.py`, output of 18.18 beside it.

- For each of the three measures on disk (GDP volume, household consumption volume, consumer prices) the 384 files hold 192 monthly editions, from 2010-01 to 2025-12, with no month missing.
- Counted periods end in every year from 2010 to 2025.
- The counts pool every area of the files.

**What the sentence did not say:**

- **Areas.** The files hold the 38 area codes that the project asked for (34 economies and 4 codes of the euro area), and 3 of the 22 measures of the OECD's data set. My plan's section 2.2 (c) said that hourly earnings are on disk and that the areas are OECD members; both were wrong (the plan now has a note).
- **Your companies.** The 713 training-side companies with a price lie in 46 home economies. For GDP volume, 31 of the 46 have an area of their own in the files; they hold 74,249 of the 83,875 training-side company-months with a price from 2010-01 to 2025-12 (88.5%). For consumer prices by the month it is 31 home economies and 76,932 of the same 83,875 company-months (91.7%).
- **What is measured.** The whole months until the OECD's monthly edition held the value. It is not the delay of the national release, nor of the BIS, IMF or BEA files from which the economy table's values come. I compared none of these. The files name an edition by its month and state no day.
- **One delay does not fit every area.** The smallest delay that covers at least 95% of an area's counted periods:

| Measure (areas with at least 8 counted periods) | 2 months | 3 months | 4 months | 5 months | longer |
|---|---|---|---|---|---|
| GDP volume by the quarter (36 areas) | 3 areas | 20 | 8 | 3 (Ireland, Luxembourg, Russia) | Greece 16 months, India 20 months |
| Household consumption volume by the quarter (36 areas) | 2 areas | 13 | 15 | 4 (euro area of 20, Ireland, Luxembourg, Russia) | Greece 18 months, India 20 months |
| Consumer prices by the month (35 areas) | 33 areas | 2 | none | none | none |

### 8.3 What the release calendars show (entry 547)

I read 12 pages of 8 sources in the built-in browser and kept an excerpt of each as text in `Pages kept as extracted text/`; `Pages kept as extracted text/List of pages kept.tsv` lists the files, and `SOURCES.md` has a block for each page (S101 to S111). For every file a script inside the page computed the SHA-256 of the text, and the keeping tool compared it with the text on disk: the twelve pairs are equal. A delay below is in whole months, from the month in which a period ends to the month of its release. Program and printed output: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`, output of 18.47 beside it.

| Source (block of the sources file) | Series | Delay in whole months | What it rests on |
|---|---|---|---|
| BIS (S101) | credit to the non-financial sector: E01 and E02 by the quarter | 6 | 13 past releases, quarters 2023-Q1 to 2026-Q1; 156 to 171 days |
| BIS (S101) | consumer prices by the month | 1 | 32 past releases, months 2024-03 to 2026-10 |
| BIS (S101) | policy rates; bilateral exchange rates | 1 in 31 of 32 past first releases, 0 in one | months 2024-03 to 2026-10 |
| BEA (S102) | personal income and outlays by the month: E03, E06, the price index of E07 | 1 in 18 of 24 months, 2 in 4, 3 in 2 | the schedules of 2025 and 2026 |
| BEA (S102) | first estimate of GDP by the quarter: E05 for the United States | 1 in 6 of 8 quarters, 2 in one, 3 in one | the same two schedules |
| BLS (S103) | usual weekly earnings by the quarter: E07 | 1 | 5 releases, 1 past and 4 to come; 20 or 21 days |
| IMF (S104, S105) | World Economic Outlook: E01 by the year | 4 (report of spring) or 10 (report of autumn) | the 17 years 2010 to 2026: a report in April in 16 of them, in October in 15 |
| IMF (S106) | Global Debt Database: E02 by the year | not known; more than 11 | on 2026-12-02 the page's indicators ended in 2024; it states no day of an update |
| World Bank (S107) | yearly national accounts in the World Development Indicators | 7 for 11 of 14 data years, 6 for 3 | data years 2010 to 2023 |
| OECD (S108, S109) | household income by the quarter: E04 from the household dashboard | 5 | stated for 1 release (2026-11-16, second quarter of 2026); assumed by me for the 3 other days of 2026 |
| OECD (S108, S109) | GDP growth by the quarter | 2 | stated for 1 release, assumed for 3 |
| OECD (S108, S109) | inflation by the month | 2 | stated for 1 release, assumed for 11 |
| Eurostat (S110) | sector accounts of households by the quarter: E04 | 4 | 1 release (2026-10-02, second quarter of 2026; 94 days) |
| National Bureau of Statistics of China (S111) | quarterly report on households' income: E04 for China | 1 | the 4 releases of the calendar of 2026; 15 to 19 days |

- The World Bank's page names monetary indicators, to which domestic credit to the private sector (E02 from the World Bank) belongs, together with the July update only in the six years 2012 to 2017.
- One address answered with the HTTP status 403 and was not read: the World Bank's release notes since January 2025. I did not try to get it another way.

### 8.4 Where that leaves the 1,811 series of the economy table

| Basis of a delay | Groups of series (measure, source, rhythm) | Series |
|---|---|---|
| a kept calendar | 15: E01 and E02 of the BIS; E01 of the IMF by the year; E02 of the World Bank; E03, E05, E06 and the price index of E07 of the BEA; the weekly earnings of E07; E04 of Eurostat, of China and of the OECD's dashboard by the quarter; the BIS series kept beside the measures | 663 |
| the OECD's dated editions (measured) | 1: E05 of the OECD by the quarter | 117 |
| my assumption only | 1: the dashboard's household consumption by the quarter, kept beside the measures; I assume it comes out with the dashboard's income | 31 |
| none | 11: see N3 below | 1,000 |

### 8.5 Still open

New points, from the check and the reading. I give options and no recommendation.

- **N1. Which share of the periods a measured delay must cover** (the rest of Q3).
  - Counted over the 2,009 quarters of GDP volume of all areas of the files: a delay of 3 months covers 84.3%, 4 months 97.7%, 6 months 99.2%.
  - By area the delays differ (table of 8.2). Greece and India have long delays for a part of their quarters; I did not look into why.
  - Options: (a) one delay for all areas; (b) a delay for each area; (c) no fixed delay where the editions hold the period: a period counts as known from the month of the first edition that holds it, and a fixed delay is used only for periods before 2010 and for areas outside the files.
- **N2. The 15 home economies outside the editions.** They hold 9,626 of the 83,875 training-side company-months with a price (11.5%): China, Argentina, Hong Kong, Singapore, Malaysia, the Philippines, Peru, Cyprus, Uruguay, Malta, the United Arab Emirates, Kazakhstan, Vietnam, Jordan and Thailand. Options: (a) the delay of the other areas; (b) the bound that one download shows; (c) no value of these series for these economies.
- **N3. The 1,000 series in 11 groups without a calendar or a measured delay:**
  - the IMF's quarterly GDP, which stands for E05 outside the United States (107 series, and 49 more in the copy that DBnomics holds);
  - the IMF's Global Debt Database for E02 by the year (63 series; N6);
  - the OECD's quarterly sector accounts for E04 (90 series) and its dashboard by the year (20 series);
  - kept beside the measures: the IMF's series by the month (65), by the quarter (202) and by the year (188), and its household consumption in the copy of DBnomics (45); the OECD's series by the year (128, of which 97 are average annual wages); the World Bank's quarterly public sector debt (43).
  - Options for each group: (a) the bound that one download shows (Q5); (b) for the IMF's quarterly GDP, the delay measured for the same economy in the OECD's editions, where the economy is among them; (c) kept away from models; (d) you name or download a calendar.
- **N4. Past years** (Q4 as it now stands). The kept pages show past releases only for 2023 to 2026 (BIS), 2025 and 2026 (BEA) and 2026 (OECD, Eurostat, China). The BLS's page links to schedules of earlier years, and China's bureau lists a calendar for each year back to 2017 at least; I did not read them. Options: (a) today's rhythm stands for 2010 to 2022; (b) I read the earlier schedules where a source keeps them.
- **N5. Three releases of the BEA that came later than the delay with its margin.** Personal income and outlays of September 2025 (released on 2025-12-05) and of October 2025 (2026-01-22), and the first estimate of GDP of the third quarter of 2025 (2025-12-23): each 3 months after its period. With a delay of 1 month and a margin of 1 month a model would be handed each of these three values one month before it was out. Options: (a) an exception that names these periods; (b) a delay of 3 months for every series of the BEA; (c) left as it is and named among the limits.
- **N6. The IMF's Global Debt Database** (63 series of E02, and 104 series kept beside the measures). Known from the file of 2026-11-30 and the page of 2026-12-02: a value comes out more than 11 months and at most 23 months after its year. The page names a file "2025 Global Debt Monitor", which may state its day. Options: (a) you download that file, or tell me to fetch it through the download gate; (b) the delay is set at 23 months, and with the largest age of 24 months a value is then handed out for 2 months only; (c) these series are kept away from models.
- **N7. Which report of the World Economic Outlook counts** (64 series of E01 by the year). The report of spring comes 4 months after the year and the report of autumn 10 months. The page does not say in which of them an economy's value of the year before stops being an estimate; the file on disk is of the autumn of 2026. Options: (a) 10 months; (b) 4 months.
- **N8. The readings R1 to R3** of section 8.1.
- **N9. The World Bank's release notes since January 2025.** Options: (a) you open the link to the new release notes on the World Bank's help-desk page (S107) and save them as a PDF for the gate; (b) the World Bank's updates are taken as read up to December 2024.
- **N10. The kept pages.** (a) The folder `Pages kept as extracted text/` is my choice. (b) Each kept file is an excerpt that I chose; each says what it leaves out. (c) Whether these files are committed: they are text from other organisations' pages, not code and not data sets.

Of the nineteen questions above, still open as they were: **Q8** (fiscal years without a stated rule), **Q10 to Q13** (company values), **Q14 and Q15** (stage 16 against "known by then"), **Q16 to Q19** (layout and first copies). Q2 is carried out: I read the pages of the eight sources and fetched all but the one that answered 403. Q4 is N4 now, and Q5 is N3 and N6.

## 9. Added on 2026-12-02 at 19:45: N3 to N10 written anew, each with what is missing

The time in this heading was read from the clock by the program that wrote the section. Decision record, entries 550 and 551. You asked what is missing in each open point, what is to be decided and what the options mean, with units, the reason for the question, and where its context stands. This section replaces the wording of N3 to N10 in section 8.5; the counts are the ones made before your message of 19:41:24, and I verified nothing further. Nothing is built.

### 9.1 Words and units used here

- **Period:** the stretch of time that a value measures: a month, a quarter or a year.
- **Known-from month:** the calendar month in which a value was first published. Under your rule “Latest known by then” (entry 537) a model is handed a value for a company's month only if the known-from month of the value is that month or an earlier one.
- **Delay:** whole calendar months from the month in which a period ends to the known-from month. A quarter that ends in March and is published on 18 September has a delay of 6 months. Every delay below is in this unit; days are named as days.
- **Margin:** one more month added to a fixed delay of a period shorter than a year (entry 543).
- **Age:** whole months from the end of a value's period to the end of the price month with which it is paired (entry 549). The largest age is 24 months (entries 543 and 546).
- **Series:** one run of values of one economy from one source, for example the consumer price index of Canada in the BIS's file. The economy table holds 1,811.
- **Group of series:** the series of one measure from one source in one rhythm, for example "E05, IMF, by the quarter". There are 28 groups.
- **Company-month:** one company in one month with a price. Every count of company-months is of the training side, from 2010-01 to 2025-12: 83,875 in all, of 713 companies.
- **Stale:** the copy of a series on disk ends more than three of its periods before the day it was downloaded.

### 9.2 What your answers on N1 and N2 settle, as I read them (entry 550)

Together they give an order of evidence for the known-from month of a value:

1. **A dated first publication of that very period is on disk** (the first OECD edition that holds it): the value counts as known from that month. No fixed delay and no margin, because the month is real.
2. **No date for the period, but a release calendar of its source shows a rhythm:** the end of the period plus that delay, plus the margin if the period is shorter than a year.
3. **Neither:** the bounds that can be worked out from the release itself. On disk that is the day of the download: the newest value of a series was public by then.
4. **Not even that** (a stale copy): nothing can be said.

Step 1 is your answer on N1; step 3 is your answer on N2; step 2 is your order of entry 539. N3 to N7 below ask what holds on steps 2 to 4.

**One reading I put to you.** You wrote: “If quarterly data comes a quarter late, its information should be aligned with the quarter it was meant to measure.” I read it so: a value stays tied to the quarter it measures (a model is told that quarter and the value's age), and a model may be handed the value only from its known-from month. Example: the value of January to March is first published in June. By my reading a model may use it for June and later months, and is told that it measures January to March. The other reading is that a model may use it for January to March themselves, before it was published; that would undo your answer of entry 537.

### 9.3 The points

**N3. Which known-from month holds for a series that has neither a release calendar nor a dated edition?**

- **In one sentence:** for 1,000 of the 1,811 series the only thing I know about publication is the day on which their file was downloaded, and I need a rule for the month from which their values may be handed to a model.
- **Why I ask:** too early a month shows a model a number before it was public. Too late a month makes every value older than it need be, and under the largest age of 24 months a late value is handed out for fewer months.
- **What is missing:** the publication days of past values of these series. Their files state periods and values, no publication day. I found no release calendar for them: the IMF passes on national figures as each country sends them, and I found no calendar for the OECD's quarterly sector accounts, its dashboard by the year and its average annual wages, or for the World Bank's quarterly public sector debt.
- **What one download does show.** Unit: whole months from the month in which the newest period of a series ends to the month of the download. The newest value was public by the day of the download, so its delay was at most that many months.

| Group (measure, source, rhythm) | Series | Stale | Upper bound of the series that are not stale: fastest, middle, slowest |
|---|---|---|---|
| E05, IMF, quarter (whole GDP at constant prices) | 107 | 59 | 2, 5, 8 months |
| E05, IMF in the copy of DBnomics, quarter | 49 | 49 | none |
| E02, IMF, year (private debt, Global Debt Database; N6) | 63 | 1 | 23, 23, 35 months |
| E04, OECD quarterly sector accounts, quarter | 90 | 82 | 8, 8, 8 months |
| E04, OECD household dashboard, year | 20 | 1 | 11, 11, 23 months |
| beside the measures: IMF, month (unemployment, wages) | 65 | 61 | 2, 3, 3 months |
| beside the measures: IMF, quarter (unemployment, consumption, wages) | 202 | 127 | 2, 5, 8 months |
| beside the measures: IMF, year (unemployment, household and corporate debt, wages) | 188 | 26 | 11, 23, 35 months |
| beside the measures: IMF in the copy of DBnomics, quarter (household consumption) | 45 | 45 | none |
| beside the measures: OECD, year (average annual wages, dashboard consumption) | 128 | 0 | 11, 23, 35 months |
| beside the measures: World Bank quarterly public sector debt, quarter | 43 | 43 | none |

- **How much hangs on it for the measures** (of the 83,875 company-months):
  - E02: nothing hangs on this group alone. Every economy with the IMF's yearly private debt also has a series of the BIS or of the World Bank, and those have a calendar.
  - E05: for 13 home economies with 8,767 company-months (10.5%) the IMF's series is the only quarterly GDP. Their bounds: Thailand 2 months; China, Jordan, Peru and Uruguay 5; Malaysia and the Philippines 8; stale: Singapore, the euro area as a home economy, Cyprus, Malta, Kazakhstan, and Hong Kong, which has only the copy of DBnomics.
  - E04: for 3 home economies (Colombia, Korea, Mexico) with 2,745 company-months (3.3%) household income comes only from groups without a calendar.
- **What you would decide:**
  - (1) Whether your answer on N2 holds for these series too. Then each series takes its own upper bound from the download as its delay.
  - (2) What holds for the 494 stale series, for which the download shows nothing: (a) no value of them is handed to models; (b) they take the bound of the middle series of their group; (c) I look for the release calendar of the national office for the economies that weigh most. I hold China's already: its quarterly figures come out 1 month after the quarter (S111).
- **An option of the earlier wording that I withdraw:** "the delay measured for the same economy in the OECD's editions". Of the 13 home economies above only the euro area is among the areas of the edition files, so it would help one of them.
- **Context:** section 8.4; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/count_what_the_groups_without_a_delay_hold.py` with its printed output of 19.41 beside it.

**N4. May a rhythm read from calendars of 2023 to 2027 be used for 2010 to 2022?**

- **In one sentence:** the kept calendars state real release days for recent periods only; for earlier periods I would have to assume that each source published with the same delay then.
- **Why I ask:** the company-months begin in 2010-01. The BIS's calendar, for example, shows 6 months for its credit series in each of the 13 quarters 2023-Q1 to 2026-Q1, and nothing for the 52 quarters 2010-Q1 to 2022-Q4. If the BIS published more slowly in 2012, a model would be handed a value before it was out.
- **What is missing:** release days of the earlier years. Where they may stand: the BLS's page links to schedules of earlier years; China's bureau lists a calendar for each year back to 2017 at least; the BEA's pages that I read hold 2025, 2026 and 2027; the BIS's calendar begins in 2022-09.
- **Unit:** delay in whole months.
- **Not touched by this point:** GDP volume, household consumption volume and consumer prices of the areas in the OECD's edition files. They are dated for 2010 to 2025 (N1).
- **What you would decide:** (a) today's rhythm stands for every earlier year, with the margin for periods shorter than a year; (b) I first read the earlier schedules where a source keeps them, and (a) holds only where none exists.
- **Context:** section 8.3, whose last column says for which periods each delay was read; `SOURCES.md`, S101 to S111.

**N5. Three values of the BEA came out later than "1 month plus 1 month of margin". What holds for them?**

- **In one sentence:** the BEA's usual delay is 1 month, but three releases of late 2025 came 3 months after their period, so the fixed rule would hand each of the three to a model one month before it existed.
- **Which three:** personal income and outlays of September 2025 (released on 2025-12-05) and of October 2025 (2026-01-22), and the first estimate of GDP of the third quarter of 2025 (2025-12-23).
- **Why I ask:** it is a case on disk in which a fixed delay breaks your rule. The same may have happened in earlier years whose schedules I did not read; that is N4.
- **What is missing:** nothing. The real days stand in the kept schedules.
- **Unit:** whole months; the days named are release days.
- **What you would decide:** (a) where a kept schedule states the real release day of a period, the period counts as known from the month of that day, and the fixed delay holds for every other period; this treats a past row of a calendar like an edition, in line with your answer on N1; (b) a delay of 3 months for every series of the BEA in every year, which is never early and makes every value 2 months older than its usual release allows; (c) the fixed rule stays, and the three early values are named among the limits.
- **Series touched:** E03 (2 series), E05 for the United States (8), E06 (134) and E07 (3: the price index of the BEA and the two series of real earnings that are computed with it).
- **Context:** section 8.3, the two rows of the BEA; S102; the kept files in `Pages kept as extracted text/BEA/`.

**N6. When does the IMF's Global Debt Database publish the values of a year?**

- **In one sentence:** I know only that a year's values come out between 12 and 23 months after the year ends, and I need either the real date or your choice within that range.
- **How I know the range:** the file fetched on 2026-11-30 holds 2024 as its newest year, so the values of 2024 were out 23 months after December 2024 at the latest. The page still ended in 2024 on 2026-12-02, so the values of 2025 can come out in December 2026 at the earliest, which is 12 months after December 2025.
- **Why I ask:** with the largest age of 24 months, a value published d months after its year is handed out for 25 − d months: for 13 months if d is 12, and for 2 months if d is 23. The choice decides whether this series is of use at all.
- **Series touched:** E02 by the year from the IMF (63 series: debt securities and loans of the private sector as a share of GDP, one of the three definitions of private debt that you keep apart), and 104 series kept beside the measures (household debt and corporate debt).
- **What is missing:** the day of an update. The page states none (S106). It names a file "2025 Global Debt Monitor", a PDF, which may state when it came out.
- **Unit:** whole months from December of the data's year to the month of publication.
- **What you would decide:** (a) you download that PDF, or allow me to fetch it through the download gate, which screens PDFs, so that I can read its date; (b) 23 months, the latest that the files allow; (c) this definition of private debt is not handed to models.
- **Not touched by this point:** E02 of the BIS (6 months) and of the World Bank (7 months).
- **Context:** S106; section 8.3; `Measures register (readable view).md`, measure E02.

**N7. In which of its two yearly reports does the IMF first give a year's government debt as a reported figure?**

- **In one sentence:** the World Economic Outlook database comes out in April and in October, and I do not know whether a year's value is a reported figure already in the April after it (4 months) or only in the October after it (10 months).
- **Why I ask:** the economy table keeps reported years only and leaves the IMF's forecasts out. The file on disk is the edition of October 2026. I hold no April edition, so I cannot tell whether the debt of 2025 was a reported figure in April 2026 or still an estimate.
- **Series touched:** E01 by the year from the IMF, 64 series.
- **What is missing:** an April edition of the database, to see which years it marks as estimates; or a statement of the IMF on it.
- **Unit:** whole months from December of the data's year.
- **What you would decide:** (a) October, 10 months: never early; (b) April, 4 months: earlier, at the risk that the figure was then an estimate; (c) I try to fetch one April edition through the download gate and compare. That is a new request to a source the pipeline already uses; I would read `API rules of the data sources.md` first and use the stage's own program.
- **Not touched by this point:** E01 by the quarter from the BIS (39 series, 6 months).
- **Context:** S104 and S105; section 8.3.

**N8. Two readings of your words that I still need confirmed.** R1 is confirmed (entry 549).

- **R2.** Your words: “as long as it is included in the training data by the pipeline”. Why I ask: the economy table holds no company, so it cannot be cut into a training side and a test side as the company tables are; it would be one table that both sides read (Q17). I read your condition so: a model may read such a series only from the tables that the pipeline prepares for models. If you meant that the series must lie in the training copies only, I need to know from where a company-month of the test side gets its economy values.
- **R3.** Your words: “you may give all measures a margin of one month for late releases”. Why I ask: "may" leaves it to me. Unit: one calendar month, added to a fixed delay. After your answer on N1 I would add it only where a fixed delay is used (steps 2 and 3 of section 9.2), not where an edition gives the real month. What you would decide: (a) so; (b) no margin anywhere; (c) you name the series that get it.
- **Context:** section 8.1; entries 543 and 544.

**N9. Do you want the World Bank's notes on its updates of 2025 and 2026 read?**

- **In one sentence:** the list of updates that I could read ends in December 2024, and the page with the newer notes answered my browser with the HTTP status 403.
- **Why I ask:** your rule is that I name a page that refuses me. The notes would add two years to a delay that is read for the 14 data years 2010 to 2023 already (an update in July for 11 of them, in June for 3), so they change little.
- **What is missing:** the notes since January 2025.
- **What you would decide:** (a) you open the link to the new release notes on the World Bank's help-desk page (S107) and save them as a PDF for the download gate; (b) nothing more is read.
- **Context:** S107; section 8.3.

**N10. Three things about the kept pages that are yours to rule.**

- **(a) The folder.** I put them into `Pages kept as extracted text/` at the top of the variant, because only the download gate may write into `Data downloads/` (`Folder guide.md`, rule 2). Keep it, or name another place.
- **(b) Excerpts.** Each kept file holds the rows on the series we use, not the whole page, and says what it leaves out. Keep excerpts, or should I keep the whole visible text of each page?
- **(c) Git.** Your rule for commits is code and helper files and no data files (entries 498 and 507). These 12 text files and their list are neither clearly. They are small (the folder takes 111,586 bytes), and a copy of the repository cannot read the same state of a page again, so without them the delays cannot be checked. Commit them with the next commit, or leave them out.
- **Context:** `Folder guide.md`, the section added today; `Pages kept as extracted text/List of pages kept.tsv`.

### 9.4 The eleven earlier questions in the same form

| Question | What I am asking | What is missing | Where it stands |
|---|---|---|---|
| Q8 | For Hong Kong, Singapore and Thailand the IMF's file says that the debt year is a fiscal year and does not say whether "2020" is the year that begins or the year that ends in 2020. Which end do I take? Your words on N2 may answer it: the bounds that can be worked out, which is the later of the two ends | the rule by which the IMF files such a year | section 2 |
| Q10 | In which form a model is told how old company values are: three numbers beside each company-month, or columns of the table of keys only | nothing; a choice | section 3 |
| Q11 | 38,528 values in 25,340 of the 104,230 training-side rows were read from a filing later than the row's own report. May a model have such a value from the month of the row's own report, or only from the month of the later filing | nothing; a choice | section 3 |
| Q12 | 9,816 rows were filed more than 24 months after their year and can never apply. 49 rows have a filing day before the end of their year, which should not happen: look into them, or let them never apply | nothing for the 9,816; for the 49 the cause is not known | section 3 |
| Q13 | A company's home economy was worked out once, from what it reports now; 131 of 12,190 companies changed their currency. One home economy for all years, or one for each year | a rule for the home economy of an earlier year | section 3 |
| Q14 | Whether the base year of the adjusted levels moves from 2017 to a year before 2010, so that no level holds prices and exchange rates from after its own date | nothing; a choice and a rerun of about two minutes | section 4 |
| Q15 | Whether three kinds of columns that use later reports are kept from models, built anew as known by then, or left | nothing; a choice | section 4 |
| Q16 to Q19 | The layout: both forms of a measure side by side; one economy table for both sides; a table of keys; and your word before the first copies, the locked test copies among them, are made | nothing; choices | section 5 |

## 10. Added on 2026-12-02 at 20:32: your rule on aligning economic data, and what it changes in this list

The time in this heading was read from the clock by the program that wrote the section. Decision record, entries 553 and 554. Nothing is built. Sections 8.3 to 8.5 and 9 were written under my reading that a value is handed to a model only from the month in which it was published. Your message of 20:15:44 replaces that reading; where those sections differ from this one, this one holds.

### 10.1 The rule, in your words

- “The data should be aligned and readable to a model for the period it is reporting on or measuring. Economic data published on any date should still be aligned with the date it is reporting about. I am prepared to ignore the effect of businesses' knowledge of economic reports in exchange for aligning economic reports and making them readable for models such that the latest economic data valid for a period is known to the model regardless of when the data was published. That is the rule I intended for all economic data alignment and visibility compared to the business information.”
- “If the known-from month of a series is a separate data point for models to read, the known-from should be the month the series was published.”
- “For a first-quarter value published in June, a model may use it for the quarter it was valid for, i.e., the quarter a report refers to or declares it covered is the quarter a model may use it for.”

### 10.2 How I would carry it out (my reading; correct me)

1. **Tied to its period.** Every economy value keeps the first and the last day of the period that it measures.
2. **Readable for that period.** Whatever stretch of time a model looks at (the month of a price, or the fiscal year of the company values it reads), it may read the economy values whose periods cover that stretch, whenever they were published. The value is the one in the files on disk, as last revised.
3. **No gate.** No publication delay, no margin and no order of evidence decides what a model may read. As a gate, sections 8.3 to 8.5 and 9 no longer hold.
4. **The known-from month is a data point beside the value.** It is the month in which the value of that very period was published, entered only where a schedule, a calendar, a news archive or a dated edition states it. Elsewhere it is empty with a mask. No rhythm is assumed.
5. **Not read for a month:** a period that begins after that month.
6. **Company values are not touched.** For a company's month the latest fiscal year whose report was filed by the end of the month applies, at most 24 months old, and a model is told its age (entry 539).

### 10.3 What your message settles

| Point | Your answer | What follows |
|---|---|---|
| D2 of the plan; the question of the box | the period that the value measures | my reading of entry 537 is replaced |
| N3, series without a calendar or an edition | no longer a question of what a model may read | such a series has an empty known-from month |
| N4, earlier years | “Do not assume any rhythm. Read older schedules and align data as precisely as possible.” | read so far and not yet read: section 10.5 |
| N5, late releases of the BEA | “make the economic information "known" or accessible and aligned with the period it measured” | their known-from month is the real one |
| N6, Global Debt Database | you download; the link is in section 10.4 | its date gives one known-from month |
| N7, World Economic Outlook | October: “the most holistic or complete measure possible” | the known-from month of a year's debt is that of the autumn report |
| N8, reading R2 | “Training data refers to the tables the models will process or ingest to train and make predictions.” | confirmed; R3, the margin, falls away, because nothing is gated |
| N9, World Bank | nothing to download | the address I had remembered was wrong; the right one loads and is read (entry 554) |
| N10, the kept pages | kept and committed | commits 4b5d739 and 1980f7d, not pushed |

### 10.4 The link you asked for

- **IMF, Global Debt Database:** the file "2025 Global Debt Monitor": https://www.imf.org/external/datamapper/GDD/2025%20Global%20Debt%20Monitor.pdf . I read this address on the database's page (S106) and did not open the file. What I need from it: the day on which it came out. That day is the known-from month of the values of 2024. The page names no file for earlier years.
- **World Bank:** none.

### 10.5 What is read about real publication days, and what is not

| Source | What its pages give | Periods | Block of the sources file |
|---|---|---|---|
| BLS | the real day of each release of the usual weekly earnings | 68 releases, fourth quarter of 2009 to third quarter of 2026 | S112 |
| BEA | the day in the column Published of each release named Personal Income and Outlays | 200 rows, months 2010-01 to 2026-09 | S114 |
| China's statistics bureau | the days of the monthly report on consumer prices and of the quarterly report on income | calendars of 2017 to 2026 | S111, S113 |
| World Bank | the day of the update that brought a year's national accounts | data years 2010 to 2025 | S107, S115 |
| IMF | the day of each report of the World Economic Outlook | 2010 to 2026 | S105 |
| OECD's dated editions on disk | the month of the first edition that holds a period (your answer on N1) | 2010 to 2025, three measures, 38 area codes | entry 545 |
| BIS | the day of each release since its calendar begins | releases from 2022-09 on | S101 |

Not read yet: the BEA's archive for the first estimates of GDP; the earlier releases of the OECD, of Eurostat and of the BIS; China's calendars before 2017 (those of 2015 and 2016 show no row for the quarterly report on income under my filter).

### 10.6 What your rule leaves open, or raises anew

- **A1. What a model reads when a series has no value for the period of the month.**
  - **In one sentence:** some series end before the month a model looks at, and I need to know whether the model then gets an older value or nothing.
  - **Example:** the IMF's yearly private debt ends in 2024, so for a month of 2025 there is no value of 2025.
  - **Why I ask:** before this message you set a largest age of 24 months for economy values (entries 543, 546 and 549). Under your rule on aligning, that limit can only apply here.
  - **Unit:** whole months from the end of the older value's period to the end of the month.
  - **What you would decide:** (a) the latest earlier value is read if its period ended at most 24 months before the end of the month, and the model is told its period and its age; (b) nothing is read: the place is empty with a mask.
- **A2. A value of a period also holds what happened later inside that period.**
  - **In one sentence:** a model that looks at March and reads the value of the whole year reads a figure that also measures April to December.
  - **Why I name it:** your message accepts that a figure is published after its period. This is a second effect of the same rule, and it is largest for series by the year (up to 11 months after the month; up to 2 for series by the quarter). The outcomes of the price table are price changes after the month.
  - **What you would decide:** (a) it is part of the rule; (b) a value by the year is read only for months from the end of its year on.
- **A3. Whether you want the known-from month as a data point.** You wrote “If”. I read your order to read the older schedules as a yes.
- **A4. Q8 weighs more now.** To align a value I need its true period. For Hong Kong, Singapore and Thailand the IMF's file says that the debt year is a fiscal year and does not say whether "2020" begins or ends in 2020. What you would decide: (a) the year that ends in the named year; (b) the year that begins in it; (c) these values are not handed to models until the rule is found.
- **Unchanged:** Q10 to Q13 (company values), Q14 and Q15 (stage 16), Q16 to Q19 (layout).

### 10.7 Added on 2026-12-02 at 20:44: A1 is decided, and the Global Debt Database is dated (entries 556 to 558)

The time in this heading was read from the clock by the program that wrote it.

- **A1 is decided.** Your words: “Yes, up to 24 months”. When a series has no value for the period that covers the month a model looks at, the model may read the latest earlier value if its period ended at most 24 months before the end of that month, and it is told the period and the age of that value. If there is none, the place is empty with a mask.
- **The IMF's Global Debt Database is dated** by your rule of evidence (entry 557): the month in which a year's values came out is taken from an official document of the IMF that refers to the update and bears a day. Five blogs of the IMF do so; I read them and kept one line of each (S116).

| Values of the year | Published in | Whole months after December of that year | Document |
|---|---|---|---|
| 2020 | December 2021 | 12 | the IMF's blog of 2021-12-15 |
| 2021 | December 2022 | 12 | the IMF's blog of 2022-12-12 |
| 2022 | September 2023 | 9 | the IMF's blog of 2023-09-13 |
| 2023 | December 2024 | 12 | the IMF's blog of 2024-12-02 |
| 2024 | September 2025 | 9 | the IMF's blog of 2025-09-17; the file "2025 Global Debt Monitor" bears September 2025 by your reading |

- For the values of 2019 and of earlier years I have no such document; I did not look further.
- The range of 12 to 23 months that I gave for this database in sections 8 and 9 was the bound that one download allows. For these five years the real figure is 9 or 12 months.
- **Still open:** A2 (a value of a period also measures what came later inside it), A3 (whether the known-from month is wanted as a data point), A4 (the fiscal years of Hong Kong, Singapore and Thailand), and Q10 to Q19.

## 11. Added on 2026-12-02 at 21:25: your rulings of 21:06 to 21:09, what I did at your two orders, and what is left

The time in this heading was read from the clock by the program that wrote the section. Decision record, entries 559 to 562. Nothing of the presentation to models is built yet.

### 11.1 Your general rule (entry 561)

“Alignment of economic and business information is more important than restricting model knowledge to the knowledge accessible to economic and business entities. That is my general rule. Remember it and write it down if needed.” It stands in the rule section of the decision record and in my memory.

### 11.2 Settled by your message of 21:06:52 and its postscript

| Point | Your ruling | Entry |
|---|---|---|
| A2 | a value of a year may be read for months inside that year | 560 |
| A3 | the known-from month is a data point, masked or marked as missing where it cannot be given a well-sourced value | 559 |
| Q10 | the age of company values is told by three numbers beside each company-month; for each economy value the months from the end of its period | 559 |
| Q11 | by row, by the row's own report; values read from a later filing come with the row | 559 |
| Q12 | the 9,816 rows filed more than 24 months after their fiscal year end stay in the tables and never apply | 559 |
| Q13 | the home economy is worked out for each row; it holds until a newer one is known | 559 |
| Q14 | the base year 2017 stays | 559 |
| Q15 | the columns may stay; estimates are replaced by a flag for absent or unknown | 559 |
| Q16 (D3) | both forms of a measure side by side, in separate columns | 559 |
| Q17 (D4) | one economy table for both sides, read without a side | 559 |
| Q18 (D5) | accepted: the keys as a table | 559 |
| Q19 | the split tool may read and make the copies, as long as no model can use test data for training | 559 |
| limits of section 6 | I may request, download and search for more on economy measures and jurisdictions; company information only without heavy and repeated actions for each company | 559 |

### 11.3 What I did at your two orders (entry 562)

- **No estimate of the lease liability.** Stage 16 no longer estimates the operating lease liability of a year before the lease rule. A new column says for each row whether that liability is stated, absent because the row lies before the rule, or unknown. Of the 104,230 training-side rows: absent 65,849, stated 28,689, unknown 9,692. The data check of stage 16 passes 11 of 11. Details: `Data collection pipeline.md`, section 20.8.
- **A home economy for each row.** A new step, stage 17, works it out from the row's own currency and from the business address that the company's filings stated by the day the row's report was filed. Both are on disk; nothing was downloaded. Of the 104,230 training-side rows, 3,356 have another home economy than their company has in the company table; 679 of the 12,190 training-side companies have more than one home economy over their rows; 14 rows have none. Details: `Data collection pipeline.md`, section 22.
- **Not spoken of by you, kept as my proposal:** the 49 rows with a day filed before their fiscal year end and the one row without a day never apply, and a column says why.

### 11.4 Still open

- **C1. Which fiscal year a company's month reads.** This is the one answer I need before I write the table of keys.
  - **Example:** a company's fiscal year 2019 ends on 2019-12-31, and its report is filed on 2020-02-20.
  - **(a) As you decided in entry 539:** a month reads the latest fiscal year whose report was filed by the end of the month. June 2020 reads fiscal 2019, and June 2019 reads fiscal 2018.
  - **(b) By the time window alone:** a month reads the fiscal year that it lies in. June 2019 reads fiscal 2019, eight months before that report was filed.
  - **Why I ask:** your general rule puts alignment first, which speaks for (b). Your acceptance of the three ages (Q10) and of the rows that never apply (Q12) rests on (a).
  - **Unit:** the ages of Q10 are whole months from the fiscal year end to the end of the month, and days from the day filed; under (b) both would be below zero for most months.
- **Q8. The fiscal years of Hong Kong, Singapore and Thailand in the IMF's debt series.** I read the IMF's page of frequently asked questions on the World Economic Outlook (S117). It does not say under which calendar year a fiscal year is filed; it points to the notes for each country and to the statistical appendix. I would read the statistical appendix next, a PDF that I would fetch through the download gate under your permission of 21:06.
- **From before:** whether a dash in a statement column is a stated zero; whether the outcomes on the price side get a form in real terms; whether the four folders that the pipeline program set aside today are deleted; what else is committed.

### 11.5 The build, in the order I would do it

1. The table of publication months: for each economy value the month in which it was published, from the OECD's dated editions and from the kept pages; empty with a mask elsewhere.
2. The economy table for models: each value with its period, its publication month and the mask of that month.
3. The table of keys for company rows, after your answer on C1: for each company-month the fiscal year that applies, the three ages, and the home economy of that row.
4. The copies under the folder of the master split, made by the split tool: the company table, the adjusted table, the price table and the table of keys, the locked test copies among them.
5. The loader function that hands a model values, masks, periods, ages and publication months, with the rule for a missing period (the latest earlier value up to 24 months old), and its tests.
6. The steps and checks in the pipeline program, and the documents.

## 12. Added on 2026-12-02 at 22:40: your answer on the fiscal year, your three orders of 21:56, what I did, and what I need from you (entries 563 to 565)

### 12.1 Settled: which fiscal year a company's month reads (C1 of section 11.4)

You answered “Fiscal year 2019” (entry 563). I read it with your rule of entries 553 and 561: a company's month reads the fiscal year that the month lies in, whenever the report on that year was filed. I built it as stage 18. The table `Processed data/Keys for models/fiscal year that each company-month reads.tsv` has one row for each company and month with a price. It names the fiscal year end that applies, the three ages you accepted in entry 559, and the home economy of that row. `Data collection pipeline.md`, section 23, gives the rule and the counts.

Counts on the training side, in company-months (one company in one month in which it has a price; 80,219 in all): 69,303 lie in a fiscal year of the company's rows; 2,962 read the latest earlier fiscal year; 7,954 read none.

### 12.2 Five points of that table that are my reading, for you to confirm or change

Each is a line of `Presentation settings.tsv` or a sentence in the program's text. The unit of every count below is the training-side company-month.

- **K1. A row whose report was filed more than 24 months after its fiscal year end.** Asked: may a month read such a row? Why I ask: in entry 559 you ruled that such rows never apply, because the data is stale after two years. That was under the rule that a month reads the latest fiscal year filed by then, where a late report reached the month long after the year it describes. Under your rule of entry 563 a month reads the year it lies in; a late report then describes its own months as exactly as a report filed on time. Nothing is missing; it is a choice. Set now: "applies". Under "applies", 1,744 company-months read such a row. Under "never applies" those months read an earlier fiscal year up to 24 months old or none; how many would go which way is not counted. Example: a report on the fiscal year 2012 (ending 2012-12-31) filed in March 2015. Under "applies" the month June 2012 reads the values of fiscal year 2012. Under "never applies" June 2012 reads fiscal year 2011 if the company has that row, else none.
- **K2. A row whose day filed lies before its fiscal year end.** Asked: may a month read it? Why: its dates do not fit together, so one of them is wrong. Set now: "never applies" (my proposal of entry 559, on which you did not speak). It concerns 2 training-side rows of companies that have a price. Under "applies" the months inside those two fiscal years would read them.
- **K3. A month that lies in no fiscal year of the company's rows.** Asked: may it read the latest earlier fiscal year, and up to what age? Why: your number of 24 months (entries 539 and 559) was given for the age of company values in general; that it also applies here is my reading. Set now: 24 months. With it 2,962 company-months read an earlier year, and 887 read none because the latest earlier year is older. Example: a company with rows for the calendar years 2014 and 2016 and none for 2015. June 2015 lies in no row and reads fiscal year 2014, which ended 6 months before. The other option: such months read none.
- **K4. Two rows cover the same month** (a change of the fiscal year end leaves a short period beside a full year). Asked: which one is read? Set now: the one that ends first; a column counts the others. It concerns 362 company-months. Other options: the one that ends last, or the longer period. I have no evidence that favours one.
- **K5. The ages are signed.** Not a question, a note: for a month inside its fiscal year the months from the fiscal year end are zero or below (June 2019 in a year that ends in December 2019: -6). The days from the day filed are below zero where the report was filed after the end of the month, which holds for 69,964 of the 72,265 company-months with a fiscal year. A model can so tell a value that was public from one that was not.

### 12.3 A word I used wrongly

In my answers and in entries 540 to 562 I called 83,875 rows "company-months". They are rows of the price table, one for each symbol of a company and month. 3,824 training-side company-months have more than one symbol. The distinct training-side company-months are 80,219.

### 12.4 The IMF file for Q8: refused, please download it

Q8 asks which twelve months a "year" covers in the IMF's debt series for Hong Kong, Singapore and Thailand, whose governments do not close their books in December. The IMF's FAQ page does not say. The online statistical appendix of the October 2026 World Economic Outlook lists the fiscal years by country. I started one fetch through the download gate. The site answered HTTP 403 (Forbidden), and by rule 8 of section 1 of `API rules of the data sources.md` I tried no other way.

- **The file:** https://www.imf.org/-/media/Files/Publications/WEO/2026/october/English/statsappendix.ashx (the link "Online Statistical Appendix" on the IMF's page of the October 2026 World Economic Outlook; a PDF).
- **What I do with it:** you tell me where the downloaded file lies, in any folder. I take it in with `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/take_in_student_files.py`, which copies it, has the gate screen it and leaves your file as it is. Then I read the fiscal years of the three economies in it.

### 12.5 The folders set aside: what each was for

You ordered them retained (entry 564). All four lie under `Processed data/` and hold outputs of stage 16 that a later run replaced.

- **"Non-material changes, set aside on 2026-12-02 17.27 before step 16-comparatives ..."** (41,572,748 bytes): the three tables of comparatives of the first run of stage 16. Byte for byte the same as the tables in force; only the record differs. Use: none beyond proof that the second run gave the same.
- **"... 17.27 before step 16-company-forms ..."** (186,998,230 bytes): the first run's adjusted company table, 129 columns, without the column that names the parts not found for B04. Use: to see what the table was before that column was added.
- **"... 17.27 before step 16-economy-forms ..."** (43,032,114 bytes): the first run's economy table with periods, 18 columns, without the column on how a period is known.
- **"... 21.14 before step 16-company-forms ..."** (137,450,134 bytes): the adjusted company table of the run of 17:27 to 17:34, 130 columns. It is the only copy that still holds the estimates of the lease liability which you ordered out in entry 559. Use: to compare the estimates with what reports later stated, should you want that.

Tonight's runs for the rule on dashes set seven more folders aside, between 22:18 and 22:27 (`File index.md` lists them). I delete none of them.

Added at 22:42 (entry 566): an eighth folder was set aside at 22:42, when I built the company tables once more after adding a paragraph to the program's description text. Its tables are byte for byte the same as those in force. With your four there are twelve folders set aside.

### 12.6 Your ruling on dashes: what is built, and what is not

Built (entry 565; `Data collection pipeline.md`, section 24): a zero that a report prints as a dash stays a zero only where a sum of the same balance sheet confirms it with values not read from a dash. Otherwise the cell is empty. Every such zero is listed with its verdict in `Processed data/Tables of measures/zeros read from a dash in report text, each with its verdict.tsv`.

- **Company table, both sides together:** 54 zeros were read from a dash; 43 are confirmed and stay; 1 is refuted by a sum; 10 have no sum to test them. Nine of the 130,816 rows changed.
- **Table of values from report text:** of the liabilities read again, 15 were zeros read from a dash; 2 stay.

Not built, and yours to say whether I go on:

- **D1. The 182 other zeros of the table of values from report text.** That table holds the values of the companies whose data path is the report text (4,818 values, which make the 563 rows of the table of measures from report text); the table of keys does not read it. 138 of the zeros were answered by agents on 2026-11-26 and 44 by the two program readers. Missing: the tables do not record whether the report prints a dash or a digit. The rows of those reports are on disk as numbered text, so a program can find that out without a download. For 56 of the 182 (total assets, equity, the closing line of the balance sheet) sums can then test a dash. For the other 126 (revenue 55, capital expenditure 28, cash from operations 14, interest or investment income 14, physical assets 8, net income 7) no sum exists; there an agent would have to read each row in its report and say whether the dash is a nil amount. If I go on: a program for the printing and the sums, then a reading of up to 126 rows by an agent, with the answers kept in a table. If I do not: those zeros stay as they are, and I mark the table as not yet under your ruling.
- **D2. The 23 dashes without a sum** (10 in the company table, in 8 rows; 13 in the table from report text). Reading their reports could settle them. For the 10 the report texts are not on disk: up to 8 reports would be fetched from the SEC by the reader program, one for each row. If I do not, they stay empty, which is what your ruling says for an ambiguous dash.

### 12.7 The build, in the order I would go on

The table of publication months; the economy table for models; the copies by the split tool; the loader function and its tests; steps, checks and documents. Nothing of this is built.

## 13. Added on 2026-12-02 at 23:55: your orders of 22:53 to 23:51, what is done, and what waits for you (entries 567 to 571)

### 13.1 D1 of section 12.6 is done by program

All 182 zeros were found in the report texts on disk. 27 are written with a digit 0 and stay. 155 are printed as a dash: 11 are confirmed by a sum and stay zero, 144 are unknown values now, as you ruled at 22:55. `Dashes not resolved.tsv` lists every dash that was not taken as zero: 168 lines for both sides together (11 of the company table, 13 of the liabilities read again, 144 of the text run). `Data collection pipeline.md`, section 25, has the counts by item.

What it costs: 50 revenue values, 25 of capital expenditure, 12 of interest or investment income, 11 of cash from operations and 7 of net income were 0 and are empty now. Most are probably true zeros of companies without the activity. D2 of section 12.6 is the same question for all 168 now: they stay unknown unless you order a reading of their reports.

### 13.2 Q8: what the IMF's appendix says, and what it does not say

You downloaded the file; I took it in and kept the lines that matter (`Pages kept as extracted text/IMF/World Economic Outlook of October 2026, online statistical appendix, the lines on the reporting periods of Hong Kong, Singapore and Thailand (kept on 2026-12-02 at 23.06).txt`).

- **It says:** government finance data follow a fiscal year of April to March for Hong Kong and for Singapore, and of October to September for Thailand. Their national accounts follow the calendar year.
- **It does not say,** in the places I searched: under which year of the database such a fiscal year is filed. For India our own data file states the rule (the year April 2000 to March 2001 stands under 2000); for these three it states none.
- **One hint, not a rule:** the appendix calls Singapore's year whose budget was carried out through the end of 2025 "FY2025", and the year of the budget of February 2026 "FY2026". That names the fiscal year by the calendar year in which it begins.

So the choice A4 of section 10.6 is still yours. It concerns the yearly values of measure E01 from the IMF for the three economies. Units: the period that a value named by a year is aligned with.

- **(a) the fiscal year that ends in the named year.** Example: Thailand's value named 2020 would be aligned with October 2019 to September 2020.
- **(b) the fiscal year that begins in the named year,** as the file states for India and as the hint for Singapore suggests. Example: Hong Kong's value named 2020 would be aligned with April 2020 to March 2021.
- **(c) no change:** the values keep the days of the calendar year, with the remark in the table that they may be off by months. This is the state now.

### 13.3 Still open from section 12.2

K1 to K4 of the table of keys are my readings until you rule; K1 goes against the letter of your ruling of entry 559.

### 13.4 Where the work stands

Committed and pushed at your order of 23:51 (entry 571), without the files that a program writes again. The next piece of the build is the table of publication months; nothing of it is begun. `Work in progress.md` ends with the steps to resume.

# Plan: how company values and economy measures reach a model

Written by the AI (Claude Fable 5.2) on 2026-12-02, for the student's order of 16:37:43 that day (decision record, entry 533): "Plan how company values and economic metrics can be presented to models. If it is possible to keep them in separate tables while still allowing models to know the economic metric associated with the company or business information and the time window for the economic measure, that is an acceptable solution."

This is a plan. Nothing in it is built. Every rule in it is the AI's proposal, and the choices of section 5 are the student's. The AI recommends none of the options.

> **Added on 2026-12-02 at 18:05 (a time that the writing program read from the clock; decision record, entries 537 and 539). Decided since this plan was written:** D2 is option (b), in the student's words “Latest known by then” (entry 537). D1 is the latest fiscal year whose report was filed by the end of the month, at most 24 months old, and models must be told how old the company values are (entry 539). The publication delays are to be taken from the sources' release calendars, kept on disk as sources (entry 539). Building waits until the open questions are resolved: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`. The text below is left as it was written.

> **Added on 2026-12-02 at 18:53 (a time that the writing program read from the clock; decision record, entries 541 to 547). A correction, and more decisions.** **Correction:** section 2.2 (c) below says that the OECD's dated editions on disk hold hourly earnings and are of OECD members. Both are wrong. The 384 files hold three measures (GDP volume, household consumption volume, consumer prices); of hourly earnings only a list of series is on disk. The files hold the 38 area codes that the project asked for, among them economies that are not members of the OECD. Section 6 says that what the editions hold was not counted; it is counted now (entry 545). **Decided since:** a web page is kept as extracted text (entry 541); a measured delay may replace a release calendar (entry 542); an economy value has a largest age of 24 months for series of every rhythm, and a series by the quarter or the month may get one month of margin on its delay (entries 543 and 546); models may read the series kept beside the measures if the pipeline includes them in the data it hands to models (entry 544). The release calendars are read and kept (entry 547). Section 8 of the list of open questions in this folder says what is still open. The text below is left as it was written.

> **Added on 2026-12-02 at 20:32 (a time that the writing program read from the clock; decision record, entry 553). The rule for economy values is another one than the notes above say.** Your words: “The data should be aligned and readable to a model for the period it is reporting on or measuring. Economic data published on any date should still be aligned with the date it is reporting about. I am prepared to ignore the effect of businesses' knowledge of economic reports in exchange for aligning economic reports and making them readable for models such that the latest economic data valid for a period is known to the model regardless of when the data was published. That is the rule I intended for all economic data alignment and visibility compared to the business information.” So decision D2 is the rule that section 2.2 calls (a): a value belongs to the period that it measures and a model may read it for that period, whenever it was published. The first note above says that D2 is option (b); that was my reading of your answer of entry 537, and it is replaced. A publication delay, a margin or a release calendar decides nothing about what a model may read. The month of publication is, in your words, a data point of its own: “If the known-from month of a series is a separate data point for models to read, the known-from should be the month the series was published.” Company values are not touched: the rule of D1 stands. Section 10 of the list of open questions in this folder says what follows. The text below is left as it was written.

## 0. Short answer

- **Yes, the tables can stay apart.** A model gets three kinds of tables: company values by fiscal year, price outcomes by month, and economy measures by period. No table of company values holds a column of an economy measure.
- **Two keys tie them together:** the company's home economy (already a column of the company table) and time.
- **The time window of every economy value is written beside it:** the first and the last day of its period, in the table that stage 16 of the pipeline writes since today (`Processed data/Non-material changes/economy measures with their periods and changes.tsv`).
- **One small table is still missing:** for each company and month, which fiscal year of the company and which period of each economy series may be used. That table, or a loader function that works it out, is the "join" that the AI's note of 2026-12-02 called not built yet. It holds only keys, never values, so no value is copied and no missing value can turn into a zero on the way.

## 1. What exists today

| Table | One row is | Keys | Rows | Where |
|---|---|---|---|---|
| Company measures | a company's fiscal year | company_number, fiscal_year_end | 130,816 (both sides of the master split together) | `Processed data/Tables of measures/company measures by fiscal year.tsv` |
| Company measures, adjusted | the same row, in forms adjusted for non-material changes | the same two keys | 130,816 | `Processed data/Non-material changes/company measures adjusted for non-material changes.tsv` (stage 16, new today) |
| Price outcomes | a company's month | company_number, month | 105,901 (both sides together) | `Processed data/Tables of measures/month-end prices and price changes.tsv.gz` |
| Economy measures | one value of one series for one period | economy, measure, source, series, frequency, period | 200,040 | `Processed data/Tables of measures/economy measures.tsv` |
| Economy measures with periods | the same row with period_first_day, period_last_day, the kind of series, the change from a year before, and the day the file was downloaded | the same six keys | 200,040 | `Processed data/Non-material changes/economy measures with their periods and changes.tsv` (stage 16, new today) |

Facts that the plan rests on:

- **The link from a company to an economy exists.** Every row of the company table has the column home_economy. The companies of the training side of that table lie in 61 home economies.
- **Economy series differ in number and rhythm.** Among the rows of E01 to E07 of the economy table, an economy has between 3 and 164 series, and the median economy has 11; the United States has the 164. Of those rows, 4,974 are yearly, 54,288 quarterly and 32,400 monthly. So one wide table with a column for every series would be mostly empty.
- **The split is by company, not by time** (the student's choice; notebook, cell 38). The economy tables hold no company, so they belong to neither side. A training company and a test company of one economy share the same economy values for the same month.
- **No copy for models exists yet.** `Data splits/master/` holds the list of sides and no copy of a table. The folder guide's rules 4 and 5 say that a model reads only copies made by `General tools/split_tool.py`, through `General tools/data_loader.py`.
- **The loader already keeps a missing value apart from a zero:** an empty cell becomes None with a mask of False (`numbers_with_a_mask`).

## 2. The proposed presentation

### 2.1 Tables a model reads

1. **Company values** (training copy and test copy): the company table, and beside it the adjusted table of stage 16. The two are joined by company_number and fiscal_year_end. Which form of a measure a model uses is choice D3.
2. **Price outcomes** (training copy and test copy): the price table. It would be copied as a plain table, because the split tool does not read packed files.
3. **Economy measures with periods** (one table for both sides): each row carries its own time window (period_first_day, period_last_day), its series, its unit and kind, and the day its file was downloaded. Where the table lives is choice D4.
4. **The applicable rows** (new; training copy and test copy): one row per company and month of the price table, with keys only:
   - company_number, month, home_economy;
   - fiscal_year_end_that_applies: the company row that a model may use for that month, by the rule of choice D1, or empty if none applies;
   - months_since_that_fiscal_year_end and days_since_its_report_was_filed, so that a model knows how old the company values are.

### 2.2 How a model learns which economy value belongs to a company's month

The applicable-rows table gives the home economy and the month. The economy value of a series for that month is then found by a rule, not stored. The rule is choice D2; three candidates:

- **(a) The period that holds the month.** For a month, the value of that month; for a quarterly series, the quarter that holds it; for a yearly series, the year. This is the rule the AI used when it counted complete months on 2026-12-02. Its weakness: most such values were published after the month. A model would use a number that nobody knew at the time.
- **(b) The latest period that had ended, and whose usual publication delay had passed, by the end of the month.** The delay would be a setting per frequency or per source, for example a number of months after the period's last day. The value handed to a model then carries its age (the months between the period's last day and the month). Its weakness: the tables hold today's revised values, not the values first published; and the publication delays of the sources have not been read at the sources.
- **(c) As (b), with first-published values where the files hold them.** For GDP, household consumption, consumer prices and hourly earnings of OECD members, 384 files of the OECD's dated editions are on disk (`Data downloads/DBnomics/`); no program reads them yet. For every other series only one edition is on disk, and earlier editions would need new downloads.

Under each rule, the loader would hand a model, for one company-month:

- the company values of the applicable fiscal year, each as a number or None, with a mask;
- for each economy series the model asked for: the value or None, a mask, the first and the last day of the period used, and the age of the value in months;
- the price outcomes of the month, each as a number or None, with a mask.

### 2.3 Missing values

- **A missing economy value stays missing.** If the rule finds no period for a series (the series does not exist for the economy, starts later, or has a gap), the loader gives None and a mask of False. It never gives 0. A stated zero in the economy table, such as a policy rate of 0, stays the number 0 with a mask of True.
- **A missing company row stays missing.** A month for which no fiscal year applies has an empty key; the loader gives None for every company value.
- **No fill is done by the loader.** What a model does with a gap (leave the company-month out, or fill and pass the mask as a further input) is the model's choice and is written in the model's own record, as the loader's text already says.

### 2.4 The test-set rule

- The applicable-rows table and the copies of the company and price tables are split by company, like every other copy.
- The economy table is one table for both sides. Reading it shows nothing about a test company's outcome. A parameter that a model fits to economy values together with company values or outcomes (a scale, a mean, a weight) must still be fitted on training-side company-months only, because the choice of which months count comes from the companies.
- The loader's list of test-side readings stays as it is: every reading of a test copy is recorded.

## 3. What this plan does not decide

- Which measures and which series a model uses, and in which form. Stage 16 offers adjusted forms; it removes no column.
- How a model treats a gap.
- Which of the two government-debt columns and of the three private-debt definitions a model reads (they stay apart, by the student's rules of 2026-11-25 and 2026-11-30).
- Holding periods and outcomes: the price table already holds the student's seven holding periods and both outcomes.

## 4. Steps to build, after the student's decisions

1. A program in `General tools/` that writes the applicable-rows table from the price table and the company table, with tests on made-up tables (the rule of D1 as a setting).
2. `General tools/split_tool.py copy` for the company table, the adjusted table, the price table (unpacked) and the applicable-rows table; the split tool's check counts the rows of both copies.
3. The economy table with periods made readable through the loader, in the way of D4.
4. A loader function that returns, for a company-month and a list of series, the values, masks, periods and ages of section 2.2, by the rule of D2; tests on made-up tables, among them: a missing series gives None and never 0; under rule (b) no value of a period that ends after the month is ever returned.
5. Steps of `General tools/run_pipeline.py` for 1 to 3, and a check that recounts the applicable rows.
6. The documents: `Data collection pipeline.md`, `Folder guide.md`, `File index.md`.

## 5. Decisions for the student

| # | Decision | Options | What it changes |
|---|---|---|---|
| D1 | Which fiscal year applies to a month | the latest fiscal year whose report was filed by the end of the month, if that year ended at most 24 months before (the rule of the count of complete months); the same with another limit of age; the fiscal year whose own period holds the month | how many company-months have company values, and whether a model sees figures before they were public |
| D2 | Which period of an economy series applies to a month | (a), (b) or (c) of section 2.2; for (b) and (c) also the delays | whether a model sees economy values before they were published; how many months have a value at the start of a series |
| D3 | Which form of a company measure models read | as reported; adjusted (stage 16); both side by side | whether exchange rates, inflation, the lease rule, the length of the fiscal year and splits move a model's inputs |
| D4 | Where the economy table lives for models | one shared folder that the loader reads without a side; or the same table copied into both side folders | only the folder layout and one loader function; the values are the same |
| D5 | Whether the applicable-rows table is written as a table, or worked out by the loader at each reading | a table (checkable by a program, one more file to keep in step); the loader (no file, the rule lives in code only) | where a reviewer looks to see which rows a model used |

## 6. Limits

- The counts of section 1 come from the tables of 2026-12-01 and 2026-12-02 and from the two tables that stage 16 wrote today.
- The publication delays that rule (b) needs were not read at any source.
- The OECD's dated editions on disk were counted as files (384); what they hold for each economy and month was not counted.
- The plan was not tried on data: no table of it exists.

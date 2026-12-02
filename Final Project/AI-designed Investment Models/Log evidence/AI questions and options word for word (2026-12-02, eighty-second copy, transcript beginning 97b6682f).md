# The AI's questions and options, word for word and in the order shown (2026-12-02, eighty-second copy, transcript beginning 97b6682f)

Written by the script `General tools/extract_log_evidence.py` from the session transcript `97b6682f-ae4a-407c-b30f-d36e98536ea0.jsonl`. Not edited by hand. The dialog also offers a free-text answer ("Other") with every question.

## Set of questions 1: asked at 2026-12-01 08:43:31 (transcript line 37360)

### Question 1 (short name "Details"; one option may be chosen)

~~~~text
I said a commitment total 'enters no measure'; that was too loose. Your register lists commitments off the balance sheet as item C08 (one of your ten items, built from every family of commitments), yet only purchase obligations have a column in the tables and no measure is built from any family. Which values in another currency count as 'details that do not affect a measure'?
~~~~

Option 1, label:

~~~~text
All but purchase obligations (Recommended)
~~~~

Option 1, description:

~~~~text
Details are helper and candidate items (total liabilities, owners' equity beside equity, wide-net candidates) plus commitment totals of every family except purchase obligations: disputes, guarantees, lending commitments and so on. None of these has a column in the tables. 80 companies come back, General Electric among them; 8 with a purchase obligation in another currency stay out.
~~~~

Option 2, label:

~~~~text
Only non-register items
~~~~

Option 2, description:

~~~~text
Details are only what the register does not hold as a measure or item in use: total liabilities, owners' equity beside equity, wide-net candidates. Every commitment total counts as a value of your item C08. 4 companies come back; General Electric stays out.
~~~~

Option 3, label:

~~~~text
All commitment totals
~~~~

Option 3, description:

~~~~text
Details also include purchase obligations, because no measure is built from any commitment total. 88 companies come back. The four companies you removed for obligations stated in aircraft counts stay out unless you say otherwise.
~~~~

## Set of questions 2: asked at 2026-12-02 16:29:25 (transcript line 56289)

### Question 1 (short name "Heavy tasks"; one option may be chosen)

~~~~text
Which collection tasks count as "heavy" and should be blocked along with price data? For reference, these are the files the download gate has accepted so far, counted per source folder in `Data downloads/Download manifest.md`: SEC report texts, 14,614 files totalling 46,048 MB, the largest 76 MB. SEC quarterly statement data sets, 194 files totalling 16,908 MB, 42 of them over 100 MB each. SEC company facts, 1 file of 1,429 MB. All other sources together are under 900 MB, with no file over 37 MB. Price files were 901 Tiingo files totalling 17.2 MB.
~~~~

Option 1, label:

~~~~text
SEC bulk and text fetches
~~~~

Option 1, description:

~~~~text
Block these pipeline fetch steps: statement-files, statement-files-for-c19 and the six report-text readings. The download gate would also refuse any single file over 100 MB, decimal (100,000,000 bytes).
~~~~

Option 2, label:

~~~~text
Files over a size bound
~~~~

Option 2, description:

~~~~text
The gate refuses any single file over 100 MB, decimal (100,000,000 bytes), from any source. Many small files, such as the report texts, stay allowed.
~~~~

Option 3, label:

~~~~text
Every pipeline fetch step
~~~~

Option 3, description:

~~~~text
All fetch steps of run_pipeline.py are blocked: the SEC steps, the six readings and economy-series. Single files fetched by hand through the gate stay allowed.
~~~~

### Question 2 (short name "Opening"; one option may be chosen)

~~~~text
How should heavy collection be opened again once it is blocked?
~~~~

Option 1, label:

~~~~text
Its own settings file
~~~~

Option 1, description:

~~~~text
A new file, `Heavy collection settings.tsv`, closed by default and opened only by you. The price switch stays separate.
~~~~

Option 2, label:

~~~~text
The price settings file
~~~~

Option 2, description:

~~~~text
One state row in `Price collection settings.tsv` opens or closes prices and heavy tasks together.
~~~~

## Set of questions 3: asked at 2026-12-02 17:51:46 (transcript line 58222)

### Question 1 (short name "Delays"; one option may be chosen)

~~~~text
"Latest known by then" needs a publication delay for each economy series. I did not read the delays at the sources. One download only shows bounds: the newest value in a file was published by the day of the download. Counted from the last day of the newest period to the download day: BEA monthly series 56 days; BIS monthly series 27 days; BIS quarterly debt 239 days (the next quarter had ended 148 days before and was not in the file); IMF quarterly GDP 153 days; IMF yearly debt outlook 334 days; IMF yearly private debt 699 days; World Bank yearly 329 days. For 8 of the 28 groups of series the copy on disk is older than three periods and shows nothing. How should the delays be set?
~~~~

Option 1, label:

~~~~text
Upper bound per group
~~~~

Option 1, description:

~~~~text
For each group of series (measure, source, rhythm) the delay is the age its newest value had at the download, rounded up to whole months: BEA monthly 2, BIS quarterly 8, IMF quarterly 6, IMF yearly outlook 11, IMF yearly private debt 23. A group whose copy on disk is stale gets the largest delay measured for its rhythm (monthly 3, quarterly 9, yearly 23). No value is used earlier than the files prove it was published; values are older than strictly needed.
~~~~

Option 2, label:

~~~~text
Read release calendars
~~~~

Option 2, description:

~~~~text
I read each source's release calendar on the web first and set each delay from what the source itself states. This sends requests to the sources' pages and takes longer; the delays would then rest on the sources, not on one download.
~~~~

Option 3, label:

~~~~text
One delay per rhythm
~~~~

Option 3, description:

~~~~text
Monthly series 3 months, quarterly 9 months, yearly 23 months for every source: the largest age measured for each rhythm. The simplest rule, with the oldest values.
~~~~

### Question 2 (short name "Company year"; one option may be chosen)

~~~~text
For a company's month, which fiscal year of the company may a model use (decision D1 of the plan)? Measured on the training side, among the 83,875 company-months with a price from 2010-01 to 2025-12 (713 companies): in 62.5% the newest fiscal year whose report was filed by the end of the month had ended at most 12 months before; in 11.6% it had ended 13 to 18 months before; in 0.4%, 19 to 24 months; in 1.7%, more than 24 months; and in 23.8% no fiscal year of the company had been filed by then.
~~~~

Option 1, label:

~~~~text
Filed by then, max 24 months
~~~~

Option 1, description:

~~~~text
The latest fiscal year whose report was filed by the end of the month, if that year ended at most 24 months before. 74.5% of those training-side company-months get company values. This is the rule the count of complete months used on 2026-12-02.
~~~~

Option 2, label:

~~~~text
Filed by then, any age
~~~~

Option 2, description:

~~~~text
The same without an age limit: 76.2% of those training-side company-months get company values, 1.7 percentage points of them from a fiscal year that ended more than 24 months before.
~~~~

Option 3, label:

~~~~text
Filed by then, max 12 months
~~~~

Option 3, description:

~~~~text
The same with a limit of 12 months: 62.5% of those training-side company-months get company values.
~~~~

Option 4, label:

~~~~text
The year that holds the month
~~~~

Option 4, description:

~~~~text
The fiscal year whose own period holds the month, though its report was filed later. More months get values, and a model would use figures before they were public. I did not count how many months.
~~~~

### Question 3 (short name "Build"; one option may be chosen)

~~~~text
Should I build the presentation now with these answers? Building means: a program that writes a table of keys (for each company and month, which fiscal year and which economy periods apply); the first copies of tables under `Data splits/master/` made by the split tool, including the locked test copies; a loader function that hands a model values, masks, periods and ages; tests; steps in run_pipeline.py; and the documents. For the three layout points of the plan I would use: both forms of a measure side by side, as reported and adjusted (D3); the economy table as one copy shared by both sides (D4); the keys as a table (D5).
~~~~

Option 1, label:

~~~~text
Build it now
~~~~

Option 1, description:

~~~~text
I build it with the answers above and the three layout points as stated, run it, check it, and report. Nothing is committed without your order.
~~~~

Option 2, label:

~~~~text
Wait
~~~~

Option 2, description:

~~~~text
I record the answers in the plan and the decision record and build nothing until you say so.
~~~~

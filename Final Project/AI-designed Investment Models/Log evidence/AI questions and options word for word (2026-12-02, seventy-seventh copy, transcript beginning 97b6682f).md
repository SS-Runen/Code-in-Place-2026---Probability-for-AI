# The AI's questions and options, word for word and in the order shown (2026-12-02, seventy-seventh copy, transcript beginning 97b6682f)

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

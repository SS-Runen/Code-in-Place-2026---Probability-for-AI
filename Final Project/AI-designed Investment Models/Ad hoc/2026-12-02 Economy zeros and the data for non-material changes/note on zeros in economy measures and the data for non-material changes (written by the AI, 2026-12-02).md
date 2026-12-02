# Zeros in the economy measures, and the data for non-material changes

Written by the AI (Claude Opus 5.5) on 2026-12-02 at 16:00, for the student's questions of 15:40:25 (decision record, entry 522). The counts come from `count_economy_zeros_and_data_on_disk.py` in this folder; its output of 15:59 is saved beside it, and the codes Z1 to D3 below name its lines. Nothing in the pipeline or the tables was changed for this note, and no request was sent. As the student's rule of entry 522 asks, each number below names its set and its unit in its own sentence.

## 1. Can the models tell an economy value that is truly zero from one that was not found?

**Yes, for the economy measures in use (E01 to E07), in the tables as they stand.**

- **A value not found is never written as 0.**
  - The readers of the economy files (`General tools/economy_files.py`, and the BIS reader of `General tools/build_measure_tables.py`) keep only numbers. They leave out each marker by which a source says it has no value: the BIS's "NaN" or empty cell, the World Bank's null, DBnomics's "NA", and an observation of an IMF file whose value is absent or not a number. The long table holds no cell that is not a number, NaN included (Z1).
  - A value computed from others is not written when one of its inputs is missing:
    - a year from its quarters is None unless all four quarters have a value (`General tools/economy_files.py`, function yearly_mean_of_quarters);
    - a real value from a nominal value and a price index is kept only for the periods that have both (`General tools/build_measure_tables.py`, function made_real).
  - So a value not found is a missing row of `Processed data/Tables of measures/economy measures.tsv`, and an empty cell in the two tables of debt measures in columns (Z3):
    - 148 of the 4,200 cells of E01 from the BIS by the quarter;
    - 30 of the 1,660 cells of E01 from the IMF by the year;
    - 116 of the 1,660 cells of E02 from the IMF by the year;
    - 235 of the 1,660 cells of E02 from the World Bank by the year.
- **No value of E01 to E07 is 0.** None of the 91,662 rows of E01 to E07 in the long table holds 0, and none of their cells in the tables in columns does (Z1, Z3). So, in the tables as they stand, every economy value that a model can see is either a number other than 0 or not found.
- **What a model sees.** `General tools/data_loader.py` turns an empty cell into None with mask False, and a 0 into 0.0 with mask True. The program that will join each company-month to the values of its home economy for the models is not written yet. It must turn a missing row into None, never into 0, as the AI's count of complete months of 2026-12-02 did.

**The series kept beside the measures hold 169 zeros** among their 108,378 rows of the long table (measure code S; Z1, Z2). No measure uses these series now.

- **145 of the zeros are month-end policy rates of five central banks**, as the BIS gives them, in percent a year:
  - the euro area: every one of the 76 months from 2016-03 to 2022-06;
  - Sweden: 32 of the 91 months from 2014-10 to 2022-04;
  - Switzerland: every one of the 17 months from 2025-06 to 2026-10;
  - Norway: every one of the 16 months from 2020-05 to 2021-08;
  - Japan: every one of the 4 months from 2006-03 to 2006-06.

  The AI recalls that those banks held their rates at 0 in those stretches (Switzerland from June 2025). It did not check this against a source in this session. If a measure ever uses these series, a 0 there is a true zero.
- **The other 24 zeros are the 24 quarters from 2010-Q1 to 2015-Q4 of the World Bank's quarterly public-sector debt series for Israel** (DP.DOD.DECT.CR.GG.Z1), all 0 in percent of GDP. In the same years, E01 gives Israel's government debt as 63.2% to 69.4% of GDP from the IMF (6 yearly values) and 63.3% to 71.8% of GDP from the BIS (24 quarterly values) (Z4).
  - So there the source writes 0 for a value that it does not have, and no program can tell that from the file alone.
  - The series is not a column of E01, as the student ruled. If it ever becomes one, these 24 zeros must be read as not found.

## 2. Can the non-material changes be adjusted for without downloads for each business?

**Yes.** None of the 16 kinds of non-material change in section 4 of the note of 13:05 needs a download for each company. That note is `Ad hoc/2026-12-02 Data assessment, zeros, complete months, non-material changes/note on the data, zeros, complete months and non-material changes (written by the AI, 2026-12-02).md`. The data that each kind needs are on disk now, except the earlier editions of economy series for kind 14.

| Kind (numbered as in that note) | Data it needs | On disk now | Download, if any |
|---|---|---|---|
| 1 and 2: the reporting currency; exchange rates | exchange rates by the month | the BIS's file of exchange rates of all areas, in `Data downloads/BIS/`; the dollar columns of the company table already use it | none |
| 3: inflation | a consumer price index for each home economy | the BIS's index for 49 of the 64 covered economies, for every month from 2010-01 to 2025-12 (D1). The other 15 covered economies hold 29 of the 15,755 covered companies, counted over the training and test sides together (D1). The IMF's consumer price file of 2026-11-30, on disk, holds a series for each of those 15 (D2); their months were not counted, and no program reads that file yet | none |
| 4: the lease rule of 2019 | each company's operating lease liability, its future minimum lease payments before 2019, and a discount rate | the SEC's file of tagged facts, `Data downloads/SEC company facts/companyfacts.zip`. Counted by the tag catalogue as companies of the list of companies (training and test sides together) that use the tag in annual reports (D3): OperatingLeaseLiability by 6,587; OperatingLeasesFutureMinimumPaymentsDue by 6,986; OperatingLeaseWeightedAverageDiscountRatePercent, each company's own discount rate after the rule, by 5,996 | none if each company's own rate is used; one series if a market rate is used instead |
| 5, 6, 7 and 9: rules of 2018 to 2023; a switch between U.S. and international standards; switches of tags or methods | the tag and the method of each value | the SEC's file of tagged facts and the statement files on disk | none |
| 8: restatements | the prior-year columns of later reports | the SEC's file of tagged facts, which holds the values of every report with the date on which it was filed | none |
| 10: a change of fiscal year | the start and end of each period | the profit tables in `Processed data/Company profit/` | none |
| 11: share splits | split factors | the price files on disk, for the 893 companies with a row in the price table (713 on the training side, 180 on the test side) | none |
| 12 and 13: dividends; scales of report text | — | — | none |
| 14: revisions of economy series | earlier editions of the series | the OECD's dated editions in `Data downloads/DBnomics/` (GDP, household consumption, consumer prices), not read yet | for the other series, their sources' archives of earlier editions, such as FRED's ALFRED for the U.S. series: one download for each series or edition, none for each company. Their number was not counted. They are needed only if a model may use only what was known at the time |
| 15: a new reference year of real series | one edition of each series | the series as fetched | none now; all series fetched again together when a source changes its reference year |
| 16: breaks in debt series | whether the IMF's and the World Bank's series mark breaks | not checked | perhaps the sources' notes on their series |

**What each adjustment would do to the models.**

- **The non-material part removed, with data on disk.** Each of these is a new form of a measure, which waits for the student's consultation:
  - dollar levels at one fixed exchange rate (kind 2);
  - real levels (kind 3);
  - share counts adjusted for splits (kind 11);
  - flows per day (kind 10);
  - changes over time taken within the restated columns of one report (kinds 5 and 8).
- **Estimated, not removed.** A total of liabilities with operating leases before 2019 (kind 4) would be an estimate from undiscounted future payments and a discount rate, not a reported value.
- **Only marked.** For these the data hold no conversion: a switch between U.S. and international standards (kind 7), the other rules of 2018 to 2023 (kind 6), and switches of tags or methods (kind 9). A flag lets a model see the switch instead of reading it as a change of the business; it does not make the values on its two sides comparable.
- **The test set stays apart.** An adjustment with a parameter set from the data takes that parameter from the training side only (decision record, entry 144). One example is a discount rate pooled over companies, for a company that states none of its own. The exchange rates, price indexes and split factors come from outside sources, and nothing is fitted to set them.

**What waits for the student:** which of these to make. Each is a new measure, a new form of a measure, or a change of a program, and by the student's rule a new measure is built only after the student is consulted.

## 3. Limits

- The counts of section 1 are of the economy tables built on 2026-11-30 at 10:27 (`Processed data/Tables of measures/run of economies 2026-11-30 10.27 (output of the program).txt`).
- The stretches of zero policy rates are judged from the AI's recall, not from a source read in this session.
- The IMF's consumer price series for the 15 covered economies without the BIS's index may have gaps; their months were not counted.
- The number of downloads for kind 14 was not counted.

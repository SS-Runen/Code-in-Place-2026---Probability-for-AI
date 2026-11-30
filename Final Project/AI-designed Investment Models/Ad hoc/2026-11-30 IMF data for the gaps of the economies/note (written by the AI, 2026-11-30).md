# What the IMF's data portal holds for the home economies: the gaps it fills, the gaps it leaves, and what a wider coverage would add

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 09:25 (decision record, entries 411 and 412). It is the AI's analysis and nothing in it is decided. The thresholds ("enough") and the choice of series are the AI's. The student has not read or ruled on this note.

**Added at 10:08 on the same day.** After the AI reported these findings, the student decided that the IMF's yearly debt series may stand in for the BIS's quarterly one in tiers B and C (decision record, entry 413). The coverage was then widened to 16,171 companies in 64 economies (entry 414; `Collection coverage.md`). This note and its table describe the state before that decision; the words "covered" and "outside coverage" in them mean the coverage of 2026-11-27.

Numbers marked [N..] are counted anew by `check_imf_coverage.py` (9 checks, with a planted-error mode). The other numbers are printed by `imf_coverage.py`; its output is the file `run of 2026-11-30 09.44 (output of the program).txt` in this folder, and its table is `IMF series by home economy.tsv` (76 home economies).

## 0. Answers in short

1. **Debt: yes.** The IMF's column of E01 (general government gross debt, World Economic Outlook) has 12 or more actual years for all 40 covered economies [N01]. The IMF's column of E02 (debt securities and loans of the private sector, Global Debt Database) has them for 39 [N02]; the euro area as a whole is not in that data set. Both columns are now in the table of economy measures.
2. **Output and spending by the quarter: mostly.** Real GDP has 48 or more of the 64 quarters for 38 covered economies [N03], real private consumption for 37 [N04]. Missing: Hong Kong (its series are listed without any value), Malaysia (44 quarters, from 2015), and China for consumption (no series). China's real GDP has 60 quarters [N09].
3. **Household income, spending by category, wages: no.** The portal has no data set of household accounts (E04) and none of consumer spending by category (E06). A wage rate has enough periods for 4 of the 40 covered economies (E07). Compensation of employees by the quarter has enough for none.
4. **Wider coverage: not under the tier rule as it stands.** Every economy outside coverage lacks the BIS's quarterly series of private debt, which tiers B and C ask for, and the IMF's debt series are by the year. Portugal is in tier A already; its one company was not processed.
5. **If a yearly debt series of the IMF were accepted in place of the BIS's quarterly one** (a change of the tier rule, which is the student's):
   - 16 economies [N05] would have output and spending by the quarter, prices by the month and both debt series by the year: 15 of tiers D and E, and Portugal. They hold 47 companies; 38 are processed with a profit figure [N08]; 10 have profit, 5 or more years of a listed price and an operating business.
   - 12 more economies [N06] would have prices by the month and both debt series, but not both quarterly series: 37 companies, 30 processed with a profit figure, 7 of the last kind.
   - 8 economies [N07] have neither: Taiwan (38 companies), Puerto Rico (14), Macao (5), the U.S. Virgin Islands (2), Armenia, Montenegro, Guam and the Channel Islands. The IMF's interface has no quarterly accounts, no consumer prices and no private debt for Taiwan.

## 1. What was read

- **The portal** (data.imf.org, read in the built-in browser): 117 data sets, 8 of them under the topic National accounts: the national economic accounts by the quarter and by the year, the World Economic Outlook, four regional outlooks, and quarterly GDP of country groups.
- **The interface for programs** (api.imf.org, through the download gate): its list names 233 data flows, editions of earlier months included.
- **Files fetched:** 26 of the 27 files in `Data downloads/IMF/` are of 2026-11-30: the list of data flows, structures and code lists, four small lists of series keys, and six data files (government debt of the World Economic Outlook; the whole Global Debt Database; two files of the quarterly accounts; consumer prices by the month; wage rates and unemployment rates).

## 2. The gaps of the covered economies, one by one

| Gap (measure) | IMF data set and series | Covered economies with enough | Note |
|---|---|---|---|
| E01, the IMF's column | World Economic Outlook, `GGXWDG_NGDP`, by the year | 40 of 40 | years after the economy's latest actual year are projections and are left out; for an economy that reports by fiscal year the first year of "FY2024/25" is taken |
| E02, the IMF's column | Global Debt Database, `F3T4_PS_POGDP_PT`, by the year, to 2024 | 39 of 40 | not the euro area as a whole; the register's name PVD_LS is the code of the IMF's DataMapper |
| Output by the quarter | quarterly accounts, `B1GQ` at constant prices | 38 of 40 | not Hong Kong, Malaysia; for many European economies the series end in 2025-Q1 |
| Consumer spending by the quarter | quarterly accounts, `P3_S14`, `P3_S1M` or `P3_PS` at constant prices | 37 of 40 | not China, Hong Kong, Malaysia |
| Consumer prices by the month | consumer price index, all items | 36 of 40 | not Argentina, Australia, New Zealand, the euro area; the table of measures has the BIS's series for all 40 |
| E04 household income | none | | no data set of household accounts |
| E06 spending by category | none | | |
| E07 wages | labor statistics, wage rate | 4 of 40 | |
| Unemployment rate (no measure of the register) | labor statistics | 39 of 40 with a series | |
| Publication-date editions | editions of the World Economic Outlook (2025 October, 2026 April) and of the monthly data sets (2026 January to May) | | too few to cover 2010 to 2025 |

Tier C in detail: China has real GDP for 60 quarters and no quarterly consumption; Malaysia has both for 44 quarters (from 2015); the Russian Federation has both for 60 (from 2011). That is what the file of 2026-11-27 already showed.

## 3. What a wider coverage would add (the AI's assessment, asked for by the permission's condition)

- **Companies.** Tiers D and E hold 36 companies with profit, 5 or more years of a listed price and an operating business (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`, section 5). The 28 economies of point 5 above hold 17 of them.
- **Information on a relation between an economy's measures and its companies.** That report found that tiers D and E together carry between 0 and 4.5 percent of it (between 0 and 8.0 percent with a level for each year), once extreme values are not trusted. The 28 economies are a part of that.
- **Information on a relation between a company's own figures and its price.** Every company counts alike: 17 more companies on 5,904 lower a standard error to 0.99856 of its value.
- **Cost.** Their economy series are in the files already fetched. Their company items come by program. Their prices would take requests of the scarce quota: 31 of their companies have a symbol.
- **The AI's reading:** the gain in precision is small on both kinds of relation, and the cost is small too. The larger effect of the IMF's data is on the 40 economies already covered (points 1 and 2).

## 4. What was added to the pipeline on 2026-11-30

- `General tools/fetch_economy_series.py`: six fetches from the IMF's interface (all on disk).
- `General tools/build_measure_tables.py`, command economies: the IMF's columns of E01 and E02; real GDP by the quarter (E05, marked as not private); and as supporting series private consumption by the quarter, debt of households and of non-financial corporations, the unemployment rate and the wage rate. The table has 153,022 rows.
- `Checks/check_measure_tables.py`: checks K10 and K11.

## 5. Limits

- "Enough" is three quarters of the window, after the tier rule's 48 of 64 quarters. Another threshold gives other counts.
- A series counts by its number of periods; breaks, revisions and definitions inside a series were not looked at.
- The IMF's terms of use were not read; each data file names the IMF's terms page in its line LICENSE.
- The household income of the OECD's quarterly sector accounts, national sources, and the sources found on 2026-11-27 for Taiwan and the Philippines are outside this scan.

## 6. How to repeat

`python -I -B "imf_coverage.py" show` prints the counts; `build` writes the table (it refuses to replace it without `--overwrite`). `python -I -B "check_imf_coverage.py"` counts nine of the numbers anew. Since the coverage was widened, `show` groups the economies by the coverage in force and so prints other groups than this note; the table and the record in this folder are of 09:44, and the check counts against the coverage tables of 2026-11-27, which are kept. The fetches are lines of `General tools/fetch_economy_series.py`; the structures, code lists and lists of series keys were fetched by single calls of the download gate; the download manifest lists each of them with its address (source IMF, files named with the date 2026-11-30).

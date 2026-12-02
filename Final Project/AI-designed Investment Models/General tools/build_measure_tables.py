#!/usr/bin/env python3
"""Tables of measures (stage 14 of `Data collection pipeline.md`): company measures by fiscal year, values read from report text, month-end prices with price changes, and economy measures.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 16:25 (decision record, entry 398): "Find the values of other company items, prices, and all remaining economy series and tables of measures."
The measures and their ids are those of `Measures register.tsv`. Every rule below that the register does not state is the AI's and is written out; the student has not ruled on it. No open ruling of the register is decided here:
a measure that waits for a ruling is either not built (P03 to P05, the use of purchase obligations) or its candidates stand side by side (the share counts, the three candidates of E05). A missing value is an empty cell, never a zero.
Only covered companies and covered economies are written (`Processed data/Collection coverage/companies.tsv`). Tables go to `Processed data/Tables of measures/`; a table is replaced only with --overwrite.

Command companies
  `company measures by fiscal year.tsv`: one row per covered company and fiscal year end that has a profit (`Processed data/Company profit/profit by company and year.tsv`) or an item value
  (`Processed data/Company item values/item values by company and fiscal year.tsv.gz`; which tag stands behind a value is in that table, not here). Built columns:
      C13 = C04 - C07   (only where both have a value in one currency; C07 as tagged, see the column notes for a negative C07; no zero is put in for a missing C07)
      C14 = C01 / C02,  C15 = C01 / C03,  C16 = C03 / C02        (only where both values are in one currency and the divisor is not zero; C03 by the reading rule of the register)
      B_net_interest_income = the tagged value, else interest and dividend income less interest expense (the column beside it says which)
      B01 = (non-interest expense - amortization of intangibles, where that is tagged) / (net interest income + non-interest income);  B02 = net interest income / C02;  B03 = deposits / C02;  I01 = claims and benefits / premiums earned
      The B and I columns are computed wherever their items are tagged, whatever the kind of company; the column kind says which companies are banks, lenders and insurers.
      missing: the ids among C01 to C07, C11 and C12 without a value. shows_physical_assets_in_any_filing: from `Processed data/Essential items/physical assets and capital expenditure by company.tsv`, for the zero rule of C07, which is not applied here.
      Since 2026-11-30 (the student's orders of 21:42; decision record, entry 461):
      Each row carries the period in which its profit was accrued, as the filing states it: period_start (the first day), fiscal_year_end (the last day), year_of_accrual (the calendar year in which most days of the period lie)
      and days_in_the_year_of_accrual; fiscal_year_before names the fiscal year end of the company's period that this period follows, with the days between the two (0: it begins on the day after), and days_shared_with_another_period
      marks a period that overlaps another listed period of the company (`find_company_profit.py` explains the columns). A row without a profit has the first day of its year facts as period_start, and no fiscal year before.
      Each row is read from one annual report: the columns report and date_filed name it (`find_item_values.py` explains how the report is chosen). C13 to C16, the B columns and I01 are built only from two values of one report
      in one currency; where the profit was read from another report than the items (a row that stage 6 corrected by reading another report), C14, C15 and no other measure of profit and an item is built, and the column notes says so.
      A fiscal year end that stage 6 left out because no annual report states values for it that can be true together (`fiscal years corrected or left out.tsv` beside the table of item values) gets no row, with or without a profit.
      Since 2026-12-01 (the student's answer of 07:22; decision record, entry 465: "Yes, replace missing information with information from other data sources if it appears they are reporting about the same company,
      jurisdiction, and time window.") stage 6 reads an item that the row's report lacks from another filing of the company that states the same main values for the same day and period (`find_item_values.py`, FALLBACK).
      Such a value keeps the number of the filing it was read from in the table of item values, and its note says that it was read there; here it counts as a value of the row's report: a measure is built from it and
      a value of the row's report, the columns report and date_filed name the row's report, and the column notes lists the items that were read from another filing.
      Since 2026-12-01 (Claude Opus 5.5, at the student's ruling of 08:46 and answers of 12:47 and 12:48; decision record, entries 470 and 474):
      Total liabilities (H03) is a measure, and current liabilities (C17) and non-current liabilities (C18) are columns too; stage 6 calculates a total that the report does not tag (`find_item_values.py`).
      Every money level also stands in U.S. dollars, the universal unit of the ruling of entry 470, in a column named like the level with "_usd" at its end: a value at a date at the end-of-month rate nearest to
      the fiscal year end, a value of a period (the profit and the other flows) at the average rates of its months weighted by days (`exchange_rates.py`; the BIS's rates by the month on disk). A total of
      commitments counts as a value at the fiscal year end. C13_free_cash_flow_usd is C13 converted at the rates of the period of cash from operations. Ratios need no dollar column: they are free of the unit.
      Flags (entry 474: a missing value is flagged and is never a zero): an empty cell means no value; the column missing lists the ids among C01 to C07, C11, C12, H03, C17 and C18 without a value;
      values_calculated lists the items whose value stage 4 or 6 calculated rather than read; values_not_convertible names each value that the report states in a unit or currency that could not be converted
      into the row's currency (stage 6 set it aside; the item has no value in this row); levels_without_a_dollar_value lists the items that have a value in the row's currency but no rate into U.S. dollars.
      Sources (added 2026-12-01 at the student's answer of 14:16:44; decision record, entry 477: "as long as all data sources are recorded and attributed. If several data sources need to be listed for certain values, do it."):
      reports_of_the_values, the last column, is filled where the values of a row name more than one report. It lists every report with its date filed and the ids of the values it gave, the earliest filed first:
      "<report> (filed <date>): <ids>; ...". The profit (C01) names its report in the profit table. An item names the report of its row of item values; for a value that stage 6 read by FALLBACK, that is the filing it was read from.
      Empty: every value of the row names the report of the column report. A calculated value names the row's report; its note in the table of item values names the filings of its inputs where they are other filings.
      Added 2026-12-01 by Claude Opus 5.5 at the student's order of the afternoon (decision record, entry 479: "Attempt all options to fill in liability information using a synthesis of options A to G"):
      current_section_tagged_in_the_report (option B): whether the row's report tags current liabilities, current assets only, or no current section (stage 6's `current section of each report.tsv`; section_of_the_row).
      Where it says "no current section tagged", C17 and C18 are missing because the balance sheet, as tagged, shows no split, not because a value was not found; the column missing still lists them.
      B04_liabilities_due_on_demand_or_within_a_year_approximated and B05_liabilities_due_after_a_year_approximated_as_total_less_b04 (option F), with their dollar columns: the split that stage 6 approximates for a balance sheet
      without a current section from deposits, time deposits due within a year, short-term borrowings and debt due within a year (`find_item_values.py`, with_the_split_approximated). They are the AI's construction;
      the firm states no such split, and they never fill C17 or C18. Until 2026-12-01 at 21:07 they were named C17_current_liabilities_approximated_from_maturities and
      C18_noncurrent_liabilities_approximated_as_total_less_that; the student permitted renaming them as measures of banks and lenders of their own, register rows B04 and B05 (decision record, entries 490 and 491).
      C19_current_liabilities_from_the_lines_of_the_balance_sheet, its dollar column and C19_how (added 2026-12-01 by Claude Opus 5.5 at the student's order of 22:15, entry 493: proposal 2, "build it"): for the rows
      whose report tags current assets but no total of current liabilities, the value that `current_liabilities_from_balance_sheet_lines.py` finds on the lines of the report's balance sheet in the SEC's financial
      statement data sets (LINES_TABLE), placed only where that table names the row's own report (with_lines_value). C19_how names the kind: the balance sheet's own line of total current liabilities; all liability
      lines marked current, so that total liabilities are current; or the lines marked current, summed, which is a lower bound. C19 never fills C17; a row may hold both (C17 read from report text).
      Options A and D change values of C17 and H03 in stage 6; their methods there say so, and values_calculated lists them.
      Values read from report text for rows of this table (added 2026-12-01 by Claude Opus 5.5 at the student's orders of the evening, entries 482 and 483: "start filling using data already on disk"; options C, E
      and G): READINGS_TABLE names each reading of `read_values_from_report_text.py` (its folder), the table of picks it read (company, fiscal year end, address of the report) and the tie that joins a report to its
      row: "net income" (the printed net income times exactly one scale is the row's profit, in the column of the row's year: a first fiscal year whose balance sheet no tagged filing states) or "total assets" (the
      printed total assets times exactly one scale is the row's total assets: a balance sheet that tags no current liabilities). Only the empty cells of C02, C03, H03, C17 and C18 are filled, only from the balance
      sheet that balances, each in the scale of its own words, or of the tie (see values_for_the_row); total, current and non-current liabilities are then worked out as stage 6 does. Such a value names the report
      read, its note says how it was tied, and it counts as a value of the row's own report when a measure is built (as a value that stage 6 read from another filing). The column values_read_from_report_text
      lists them. A reading whose chosen values are not written yet (still running) places nothing.
  `company values from report text.tsv`: for the covered companies whose data path is the report text, every value of the text run (`Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/`):
      the values the two program readers accepted and the agents' answers with the status found, with number, sign, scale, currency, period end and months as recorded. value_in_units is filled only where the scale is known.
      A revenue answer listed as a legitimate missing item (decision record, entry 344) keeps its row without a value.
      Since 2026-11-30 (the student's order of 20:48; decision record, entry 459) a value named in `Corrections to values from report text.tsv` is written with the corrected number, and its column note says what was read and why
      it was corrected. The files of the text run stay as they were written; the correction is applied here at every run, so a new run does not bring the earlier number back. A correction applies only while the run still holds
      the number that the correction says was read; otherwise it is counted as not applied and the value is left as the run gives it.
  `company measures from report text.tsv`: one row per such company and year as the text run names it (column year_as_named_in_the_text_run: for an agent's answer the calendar year of the period end, for an accepted value the year
      the program readers give). Since 2026-11-30 (entry 461) the row also says when its flows were accrued: period_start_by_the_months is the first day of the period, worked out from the period end and the months of the flows,
      and year_of_accrual is the calendar year in which most days of that period lie; both are filled only where the row's flows have one period end and one number of months, and are empty otherwise (the months of the accepted
      values are not recorded). Levels are in units and filled only where the scale is known. A ratio is built where both numbers have a known scale, or where neither has
      (it then assumes that both are printed in one scale; the column scale_basis says so). The flows of a row may cover fewer than 12 months (column months_of_the_flows); for the accepted values the months are not recorded.
      C13 is given only under its stated assumption: C13_if_capital_expenditure_is_its_absolute_value = C04 - |C07| (the sign of capital expenditure in the text answers is an open point).
      Liabilities read again (added 2026-12-01 at the student's answer of 14:16:44; decision record, entry 477: "Yes, add them to the queue as well"): the report of each such company was fetched again and its total liabilities,
      total current liabilities and total non-current liabilities were read by `read_values_from_report_text.py` (folder LIABILITIES_READ_AGAIN). A company's three values join the year of the text run whose total assets were
      printed as the same number as the total assets read again, so that they come from the same balance sheet and column (values_read_again); the long table lists them with the source "read again on 2026-12-01" and the report.
      Columns: H03_total_liabilities_as_read, C17_current_liabilities_as_read, C18_noncurrent_liabilities_as_read (levels in units where the scale is known); C18_noncurrent_liabilities_calculated_as_total_less_current where
      no non-current total was read (the rule of stage 6); report_read_again, the accession number of the report. H03_total_liabilities_calculated_as_total_assets_less_equity stays as it was. Since then the column missing
      also lists H03 (neither read nor calculated), C17 (not read) and C18 (neither read nor calculated), and the notes name a row where total liabilities as read differ by more than 0.5 percent from total assets less
      equity, or from current plus non-current liabilities as read.
  `zeros read from a dash in report text, each with its verdict.tsv` (added 2026-12-02 by Claude Fable 5.2 at the student's order; decision record, entries 564 and 565): the reader reads a dash that stands
      alone in a row of a statement as the number 0. Such a 0 is taken as a value, in the company table and among the liabilities read again, only where a sum of the same balance sheet confirms it with values
      that were not themselves read from a dash (dash_verdicts); otherwise it is a value not found: the cell stays empty and nothing is worked out from it. A zero printed with a digit is taken as before.
      The table has one row for each such zero of both tables: the company and its side, the table and the fiscal year end or year, the column or item, the reading and the report, the year of the column read,
      how the number is printed, the verdict, whether it is taken as zero, the sum that decided, and the kept text of the row.
      The values of the text run answered by agents or accepted by the two program readers (since 2026-12-02, entries 567 and 568; text_run_dashes): a zero among them is looked up in the row of the report that
      it names, in the report texts on disk. Printed with a digit it stays. Printed as a dash it stays only where a sum of the same company and year confirms it; otherwise its number is taken out and the row
      keeps a note. An item without any sum (revenue, capital expenditure, cash from operations, interest or investment income, net income) has no program that could say what its dash means: it is treated as
      not found. Without the report texts on disk every zero of the text run counts as printed in a way that is not known and is treated like a dash.
Command unresolved-dashes (added 2026-12-02, entry 568): writes `Dashes not resolved.tsv` in the variant folder, the helper file that keeps track of every dash that was not taken as zero (the student's words:
      "keep track in an appropriate helper file or new file of which dashes you could not resolve"), from the table above. The check of the tables compares the two.
      Scales from other rows of the same report (added 2026-12-01, entry 479; scales_from_other_rows): a printed number without words on its scale gets the scale of the same row read by the reader of 2026-12-01 or by
      an agent (E1), else of another row of the same statement within 150 rows (E2), else of the other numbers of a sum that holds on the same balance sheet in printed numbers (E4). Its level in units is then filled,
      the long table's column scale names the scale and its note says where it came from, and the column levels_with_the_scale_of_another_row of the table by company and year lists such levels. A value without such
      evidence keeps no level. The checks of the rule against values of known scale are in `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/`.
      Changed on 2026-12-01 at 17:35 (entry 484): E1 and E2 above compared the reader's positions, counted anew in each document of a report, with the rows of the text run, counted on through the documents; the two
      agree only in a report's first document. Since then the build takes the scale of a value without its own from the table of `find_scales_in_report_text.py` (scales_from_the_texts), which works in the rows of
      the texts kept on disk and takes a scale only where every word on the scale and every scale read for another row of the same statement agree (kind C), or where words state whole currency units (kind U);
      then E4 alone, on the values' own scales. The functions' E1 and E2 are kept and tested but no longer called by the build.
      For a ratio, a scale taken from another row does not count as the row's own (entry 480): such a value beside a value without any scale gives the ratio from the printed numbers, as before the rule,
      and the notes of the row name the ratio; two values with scales, their own or taken, give the ratio in units.

Command prices
  `month-end prices and price changes.tsv.gz`: one row per covered company, symbol of the project's key and month-end from 2009-12 to 2025-11, from the price files of Tiingo and, for a symbol without one, of Alpha Vantage.
      A holding period of H months (1, 3, 6, 12, 24, 36, 60) starts at the row's month-end and ends H month-ends later, not after 2025-12.
      P02_Hm = adjusted price at the end / adjusted price at the start - 1    (prices adjusted by the provider for dividends and splits)
      P01_Hm = price as traded at the end x the split factors of the months in between / price as traded at the start - 1    (Tiingo only: Alpha Vantage's monthly file has no split factor)
      P01 is written for a symbol only if its file passes this test in every month without a dividend: adjusted price ratio = price ratio x split factor (to one part in a million). The test's counts are in the second table.
      A company gets a symbol's months only inside the trading dates of the key (a month of margin on each side), so that a symbol used by two companies is not mixed.
      A file whose dates do not overlap the key's trading dates gives no row: both providers answer a symbol that was later given to another company with the later holder's prices (seen on 2026-11-27 for MON and DOLE at Tiingo). The file is tested against all rows of the key that the company has for the symbol (pair_overlap): a company can have an ended row with trading dates and a current row without.
      Since 2026-11-30 a file gives rows only if it is also the company's own (own_file). This is the student's rule of 2026-11-30 (decision record, entry 446: only a company's own row counts). The reason: a symbol that passed to another security keeps one file at the provider,
      that of the newest holder with its whole history, and that history can share days with an older holder's trading dates. Under the test by shared days alone, nine companies carried 589 months of another holder's prices
      (`Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`).
      For a company whose rows of the key for the symbol all have trading dates (an ended stock): at Tiingo, the row of the provider's list of symbols with the latest last date, of any kind and currency, must have the two trading dates of one of those rows (to OWN_DAYS days);
      at Alpha Vantage, which gives no such list, the file's dates must lie within the trading dates of one of those rows (WITHIN_DAYS days of slack at each end). A row of the key without trading dates (a current symbol of the SEC's list) sets no bound; such a pair is not checked, as before.
  `price files by company and symbol.tsv`: the file, its first and last date, the key's trading dates, the months in the window, the counts of the split test, whether the file's dates overlap the key's trading dates, and whether the file is the company's own.
  P03 to P05 (market value and price per profit) are not built: the share count and its date are not ruled.

Command economies
  `economy measures.tsv`: one row per measure, source, economy, series and period (from 2000 on), for the covered home economies. Sources are never combined in one column: each row names its source and series.
      E01 BIS credit to general government; E02 BIS credit to the private non-financial sector and the World Bank's domestic credit to the private sector; E03 the BEA's real disposable personal income, total and per person;
      E04 household income outside the United States (OECD household dashboard, Eurostat sector accounts, China's NBS); E05 the three U.S. candidates from the BEA's quarterly file, with the two differences "GDP less government" computed and marked;
      E05 outside the United States: whole GDP by the quarter (OECD, IMF), marked as not private: what stands for private GDP there is not ruled; E06 the BEA's monthly real consumer spending by major type of product;
      E07 the two BLS weekly earnings series, the PCE price index by the quarter (mean of its three months) and the earnings made real with it (nominal x 100 / index).
      S (supporting series, no measure of the register): consumer prices, policy rates and exchange rates of the BIS, real household consumption (OECD, IMF), average annual wages (OECD).
      Added 2026-11-30 (decision record, entry 411), from the IMF's own interface (data sets of data.imf.org), each as a source of its own beside the others, never combined with them:
        E01 the IMF's column: general government gross debt, percent of GDP (World Economic Outlook, GGXWDG_NGDP, by the year). Only years up to the economy's "latest actual annual data" in the file are written; later years are projections.
        E02 the IMF's column: debt securities and loans of the private sector, percent of GDP (Global Debt Database, the interface's code F3T4_PS_POGDP_PT; the register names it PVD_LS, its code in the IMF's DataMapper).
        E05 outside the United States: whole GDP at constant prices by the quarter (national economic accounts, B1GQ), marked as not private.
        S: private consumption at constant prices by the quarter (P3_S14, P3_S1M or P3_PS, whichever the economy reports; the series code says which); debt of households and of non-financial corporations (Global Debt Database);
           the unemployment rate and the wage rate index (labor statistics; the wage rate exists for few economies).
      Not in the table: the OECD's publication-date editions (384 files on disk, one per page; they add the date of publication as a further dimension).
  `economy measures - what is on disk.tsv`: for each measure, source and economy: series, observations, first and last period.

Command columns (added 2026-11-30 at the student's rule of 10:10; decision record, entry 415: a series that stands in for another stays in its own column, so that an analysis or a model can tell which measure covers a quarter and which a year)
  `economy measures - columns (measure, source and frequency).tsv`: the list of the columns of the long table: every measure, source and frequency, what it is, its unit, and how many covered economies have it.
  `debt measures in columns, by the quarter.tsv` and `debt measures in columns, by the year.tsv`: E01 and E02 with one column per source, one table per frequency. The BIS's columns are by the quarter; the IMF's and the World Bank's by the year.
      An empty cell means that the source has no value for that economy and period. No value is moved between columns: for an economy whose tier rests on the IMF's yearly series, the BIS's columns stay empty.
Bounds: tables are read and written row by row; the profit table (about 10 MB) and one economy file at a time are held in memory; a price file is at most 5 MB. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import gzip
import hashlib
import importlib.util
import io
import itertools
import json
import re
import sys
import time
import xml.etree.ElementTree as ElementTree
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
OUT = PROJECT / "Processed data" / "Tables of measures"
DOWNLOADS = PROJECT / "Data downloads"
COVERAGE = PROJECT / "Processed data" / "Collection coverage" / "companies.tsv"
COMPANIES = PROJECT / "Ad hoc" / "2026-11-27 Philippines, missing economy data, progress and cost" / "companies - home economy and completeness.tsv"
PROFIT_TABLE = PROJECT / "Processed data" / "Company profit" / "profit by company and year.tsv"
ITEM_VALUES = PROJECT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz"
PHYSICAL = PROJECT / "Processed data" / "Essential items" / "physical assets and capital expenditure by company.tsv"
TEXT_RUN = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "spot checks"
KEY_TABLE = PROJECT / "Processed data" / "Ticker to company key" / "key.tsv"
CORRECTIONS = PROJECT / "Corrections to values from report text.tsv"   # the student's corrections of single values of the text run (decision record, entry 459); an absent file is no correction
CORRECTED_NOTE = "corrected from "
# The two notes with which stage 6 marks a value that it read from another filing than the row's report (FALLBACK_NOTE and FALLBACK_NOTE_OTHER_FORM of `find_item_values.py`; a test holds the two programs to the same texts).
FROM_ANOTHER_FILING = ("read from another annual report that states the same values as the row's report", "read from a filing of another form that states the same values as the row's report")
FIRST_MONTH, LAST_MONTH = "2009-12", "2025-12"
HOLDING_MONTHS = (1, 3, 6, 12, 24, 36, 60)
FIRST_ECONOMY_YEAR = 2000
MAX_ROWS = 5_000_000
SCALES = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
LEVELS = (("C02_total_assets", "C02"), ("C03_equity", "C03"), ("C03_equity_of_the_owners", "C03_owners"), ("C04_cash_from_operations", "C04"), ("C05_share_pay", "C05"), ("C06_buybacks", "C06"), ("C07_capital_expenditure", "C07"),
          ("C07_candidate_of_the_wide_net", "C07_wide_net"), ("C08_purchase_obligations_total", "C08 total: purchase obligations"), ("C09_operating_lease_liability", "C09_operating_lease_liability"),
          ("C09_lease_liabilities_international", "C09_lease_liabilities_international"), ("C09_finance_lease_liability", "C09_finance_lease_liability"), ("C09_future_minimum_operating_lease_payments", "C09_future_minimum_operating_lease_payments"),
          ("C10_shares_balance_sheet", "C10_balance_sheet_count"), ("C10_shares_cover_page", "C10_cover_page_count"), ("C10_shares_weighted_average_basic", "C10_weighted_average_basic"), ("C10_shares_weighted_average_diluted", "C10_weighted_average_diluted"),
          ("C10_shares_issued", "C10_issued"), ("C11_revenue", "C11"), ("C11_candidate_of_the_wide_net", "C11_wide_net"), ("C12_physical_assets", "C12"), ("H03_total_liabilities", "H03"), ("B_net_interest_income_as_tagged", "B_net_interest_income"),
          ("B_interest_income", "B_interest_income"), ("B_interest_expense", "B_interest_expense"), ("B_noninterest_income", "B_noninterest_income"), ("B_noninterest_expense", "B_noninterest_expense"),
          ("B_amortization_of_intangibles", "B_amortization_of_intangibles"), ("B_deposits", "B_deposits"), ("I_premiums_earned", "I_premiums_earned"), ("I_claims_and_benefits", "I_claims_and_benefits"),
          ("C17_current_liabilities", "C17"), ("C18_noncurrent_liabilities", "C18"),
          ("B04_liabilities_due_on_demand_or_within_a_year_approximated", "B04"), ("B05_liabilities_due_after_a_year_approximated_as_total_less_b04", "B05"),   # these two added 2026-12-01 (entry 479, option F)
          ("C19_current_liabilities_from_the_lines_of_the_balance_sheet", "C19"))   # added 2026-12-01 (entry 493, proposal 2)
MISSING_IDS = (("C02", "C02"), ("C03", "C03"), ("C04", "C04"), ("C05", "C05"), ("C06", "C06"), ("C07", "C07"), ("C11", "C11"), ("C12", "C12"), ("H03", "H03"), ("C17", "C17"), ("C18", "C18"))
BUILT = ("C13_free_cash_flow", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets", "B_net_interest_income", "B_net_interest_income_how", "B01_efficiency_ratio", "B01_amortization_of_intangibles_taken_out",
         "B02_net_interest_income_against_total_assets", "B03_deposits_against_total_assets", "I01_claims_against_premiums")
PERIOD_COLUMNS = ("period_start", "year_of_accrual", "days_in_the_year_of_accrual", "fiscal_year_before", "days_between_the_fiscal_year_before_and_this_period", "days_shared_with_another_period", "report", "date_filed")
LEFT_OUT_NAME = "fiscal years corrected or left out.tsv"   # written by stage 6 beside the table of item values; an outcome that begins with "left out" gives the fiscal year end no row here
COMPANY_COLUMNS = ("company_number", "side", "home_economy", "tier", "kind", "industry_division", "fiscal_year_end") + PERIOD_COLUMNS + ("currency", "C01_net_income", "C01_method") + tuple(column for column, _item in LEVELS[:15]) + ("C10_cover_page_count_date",) + tuple(column for column, _item in LEVELS[15:]) + BUILT + ("shows_physical_assets_in_any_filing", "missing", "notes")
TEXT_ITEMS = (("C01_net_income", "net_income"), ("C02_total_assets", "total_assets"), ("C03_equity", "equity"), ("C04_cash_from_operations", "cash_from_operations"), ("C07_capital_expenditure_as_read", "capital_expenditure"), ("C11_revenue", "revenue"), ("C12_physical_assets", "physical_assets"))
TEXT_LIABILITY_COLUMNS = ("H03_total_liabilities_as_read", "C17_current_liabilities_as_read", "C18_noncurrent_liabilities_as_read", "C18_noncurrent_liabilities_calculated_as_total_less_current", "report_read_again")   # added 2026-12-01 (entry 477)
TEXT_COLUMNS = ("company_number", "side", "home_economy", "tier", "kind", "year_as_named_in_the_text_run", "period_end", "months_of_the_flows", "period_start_by_the_months", "year_of_accrual", "currency", "scale_basis", "levels_with_the_scale_of_another_row") + tuple(column for column, _item in TEXT_ITEMS) + ("H03_total_liabilities_calculated_as_total_assets_less_equity",) + TEXT_LIABILITY_COLUMNS + ("C13_if_capital_expenditure_is_its_absolute_value", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets", "missing", "notes")
SCALES_TABLE = PROJECT / "Processed data" / "Values from report text" / "scales found in the report texts.tsv"   # written by `find_scales_in_report_text.py` (entry 484); an absent table gives no scale but E4
LINES_TABLE = PROJECT / "Processed data" / "Current liabilities from balance-sheet lines" / "current liabilities from the lines of the balance sheet.tsv"   # written by `current_liabilities_from_balance_sheet_lines.py build` (C19, entry 493); an absent table fills nothing
LIABILITIES_READ_AGAIN = PROJECT / "Processed data" / "Values from report text" / "liabilities read again on 2026-12-01"   # the folder of `read_values_from_report_text.py run` and `choose` for the reading of 2026-12-01 (entry 477); an absent folder adds nothing
READ_AGAIN_ITEMS = ("total_liabilities", "current_liabilities", "noncurrent_liabilities")
READ_AGAIN_SOURCE = "read again on 2026-12-01 by read_values_from_report_text.py"
NEAR_THE_BALANCE_SHEET = "near the balance sheet that balances"   # the text with which `read_values_from_report_text.py choose` marks a row taken inside the balance sheet whose total assets equal its closing line
DIFFERENCE_TO_NOTE = 0.005   # a share: two figures of liabilities that should agree and differ by more than this are named in the notes of the row
FLOWS = ("net_income", "cash_from_operations", "capital_expenditure", "revenue")


def load(name: str):
    """Another program of this folder as a module."""
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


PERIODS = load("find_company_profit")   # for year_of_accrual: the one definition of the year in which a period was accrued
EXCHANGE = load("exchange_rates")         # the BIS's rates by the month and the conversion through the U.S. dollar (2026-12-01)
SHARE_ITEMS = ("C10_balance_sheet_count", "C10_cover_page_count", "C10_weighted_average_basic", "C10_weighted_average_diluted", "C10_issued")
MONEY_LEVELS = tuple((column, item) for column, item in LEVELS if item not in SHARE_ITEMS)
DOLLAR_COLUMNS = ("C01_net_income_usd",) + tuple(f"{column}_usd" for column, _item in MONEY_LEVELS) + ("C13_free_cash_flow_usd",)
FLAG_COLUMNS = ("values_calculated", "values_not_convertible", "levels_without_a_dollar_value")
SOURCE_COLUMNS = ("reports_of_the_values",)   # added 2026-12-01 (entry 477); see the program's text
SECTION_COLUMNS = ("current_section_tagged_in_the_report",)   # added 2026-12-01 (entry 479, option B); see the program's text
C19_COLUMNS = ("C19_how",)   # added 2026-12-01 (entry 493); see the program's text
SECTIONS_NAME = "current section of each report.tsv"   # written by stage 6 beside the table of item values (find_item_values.SECTIONS_NAME)
COMPANY_COLUMNS = COMPANY_COLUMNS + DOLLAR_COLUMNS + FLAG_COLUMNS + ("values_read_from_report_text",) + SECTION_COLUMNS + C19_COLUMNS + SOURCE_COLUMNS   # reports_of_the_values stays the last column; values_read_from_report_text added 2026-12-01 (entry 484)
SET_ASIDE_NAME = "values in another unit than the row's currency.tsv"   # written by stage 6 beside the table of item values: the values that could not be converted into the row's currency


def read_table(path: Path, delimiter: str = "\t"):
    """The rows of a table as dictionaries, one at a time; more than MAX_ROWS rows is an error."""
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def packed_writer(path: Path):
    """(the file objects to close in their order, a csv writer) for a gzip table whose bytes do not depend on the time of writing."""
    raw = open(path, "wb")
    packed = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0)
    text = io.TextIOWrapper(packed, encoding="utf-8", newline="")
    return (text, packed, raw), csv.writer(text, delimiter="\t", lineterminator="\n")


def ratio(numerator: float | None, denominator: float | None) -> float | None:
    """numerator / denominator; None if one of them is missing or the denominator is zero. Pure."""
    return None if numerator is None or denominator is None or denominator == 0 else numerator / denominator


def money(value: float | None) -> str:
    return "" if value is None else f"{value:.2f}"


def share(value: float | None) -> str:
    return "" if value is None else f"{value:.6f}"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def refuse(paths: list[Path], overwrite: bool) -> bool:
    if any(path.exists() for path in paths) and not overwrite:
        print("refused | the output tables exist; pass --overwrite to replace them")
        return True
    return False


def covered_companies() -> dict[str, dict]:
    """{company number: side, home economy, tier, data path, kind, industry division} of the covered companies."""
    companies = {row["company_number"]: {"side": row["side"], "home_economy": row["home_economy"], "tier": row["tier"], "data_path": row["data_path"], "kind": "", "industry_division": ""} for row in read_table(COVERAGE) if row["covered"] == "yes"}
    for row in read_table(COMPANIES):
        if row["company_number"] in companies:
            companies[row["company_number"]].update(kind=row["kind"], industry_division=row["industry_division"])
    return companies


# ---------------------------------------------------------------- companies

def first_day_of(period_end: str, months: int) -> str:
    """The first day of a period of `months` months that ends on `period_end`: the day after the same day of the month `months` months earlier
    (after that month's last day where period_end is the last day of its month or that month is shorter). Pure."""
    end = dt.date.fromisoformat(period_end)
    year, month = divmod(end.year * 12 + end.month - 1 - months, 12)
    month += 1
    last = calendar.monthrange(year, month)[1]
    day = last if end.day == calendar.monthrange(end.year, end.month)[1] else min(end.day, last)
    return (dt.date(year, month, day) + dt.timedelta(days=1)).isoformat()


def from_another_filing(found: tuple) -> bool:
    """Whether an item value (in its form with a note at index 3) was read by stage 6 from another filing than the row's report. Pure."""
    return len(found) > 3 and any(text in found[3] for text in FROM_ANOTHER_FILING)


def row_source(profit: tuple | None, items: dict[str, tuple]) -> dict[str, str]:
    """The columns period_start, year_of_accrual, days_in_the_year_of_accrual, report and date_filed of one company and fiscal year end. Pure.
    profit and items as for company_row, in their long forms; `fiscal_year_end` is not known here, so the two columns of the year are filled by the caller's function `with_the_year`.
    A value that stage 6 read from another filing than the row's report does not name the row's report and is passed over."""
    statement_items = {item: found for item, found in items.items() if item != "C10_cover_page_count" and len(found) > 6 and not from_another_filing(found)}
    reports = sorted({(found[4], found[6]) for found in statement_items.values()}, key=lambda pair: (pair[1], pair[0]))
    starts = sorted({found[5] for found in statement_items.values() if found[5]})
    row = dict.fromkeys(("period_start", "report", "date_filed"), "")
    if profit is not None and len(profit) > 5:
        row.update(period_start=profit[4], report=profit[3], date_filed=profit[5])
    elif starts:
        row["period_start"] = starts[0]
    if reports:
        row.update(report=reports[0][0], date_filed=reports[0][1])
    return row


def company_row(profit: tuple | None, items: dict[str, tuple]) -> dict[str, str]:
    """The measure columns of one company and fiscal year end. Pure.
    profit: (value, unit, method) or its long form (value, unit, method, report, first day of the period, date filed), or None.
    items: {item of the item-values table: (value, unit, method, note) or its long form (value, unit, method, note, report, first day of the period or '', date filed)}.
    A measure of two values is built only where both are in one unit and were read from one report; a value in the short form counts as read from the report ''.
    A value that stage 6 read from another filing because the row's report lacks the item (from_another_filing) counts as read from the row's report, which is the one report of the row's other items."""
    value = lambda item: items[item][0] if item in items else None
    unit = lambda item: items[item][1] if item in items else None
    own_reports = sorted({found[4] if len(found) > 4 else "" for item, found in items.items() if item != "C10_cover_page_count" and not from_another_filing(found)})
    report_of = lambda found: own_reports[0] if from_another_filing(found) and len(own_reports) == 1 else (found[4] if len(found) > 4 else "")
    report = lambda item: report_of(items[item]) if item in items else None
    one = lambda *names: len({unit(name) for name in names}) == 1 and len({report(name) for name in names}) == 1   # the items named are in one unit and from one report
    c01, c01_unit = (profit[0], profit[1]) if profit else (None, None)
    c01_report = (profit[3] if len(profit) > 3 else "") if profit else None
    with_profit = lambda name: c01_unit == unit(name) and c01_report == report(name)
    row = {"C01_net_income": money(c01), "C01_method": profit[2] if profit else ""}
    for column, item in LEVELS:
        row[column] = money(value(item))
    row["C10_cover_page_count_date"] = items["C10_cover_page_count"][3].replace("date of the count: ", "") if "C10_cover_page_count" in items else ""
    c02, c03, c04, c07 = value("C02"), value("C03"), value("C04"), value("C07")
    row["C13_free_cash_flow"] = money(c04 - c07) if c04 is not None and c07 is not None and one("C04", "C07") else ""
    row["C14_return_on_assets"] = share(ratio(c01, c02)) if with_profit("C02") else ""
    row["C15_return_on_equity"] = share(ratio(c01, c03)) if with_profit("C03") else ""
    row["C16_equity_against_total_assets"] = share(ratio(c03, c02)) if one("C03", "C02") else ""
    interest, how, interest_unit, interest_report = value("B_net_interest_income"), "as tagged", unit("B_net_interest_income"), report("B_net_interest_income")
    if interest is None and value("B_interest_income") is not None and value("B_interest_expense") is not None and one("B_interest_income", "B_interest_expense"):
        interest, how, interest_unit, interest_report = value("B_interest_income") - value("B_interest_expense"), "calculated: interest and dividend income less interest expense", unit("B_interest_income"), report("B_interest_income")
    with_interest = lambda name: interest_unit == unit(name) and interest_report == report(name)
    row["B_net_interest_income"], row["B_net_interest_income_how"] = money(interest), how if interest is not None else ""
    other_income, expense, amortization = value("B_noninterest_income"), value("B_noninterest_expense"), value("B_amortization_of_intangibles")
    efficiency = None
    if interest is not None and other_income is not None and expense is not None and with_interest("B_noninterest_income") and with_interest("B_noninterest_expense"):
        efficiency = ratio(expense - (amortization if amortization is not None and with_interest("B_amortization_of_intangibles") else 0.0), interest + other_income)
    row["B01_efficiency_ratio"] = share(efficiency)
    row["B01_amortization_of_intangibles_taken_out"] = "" if efficiency is None else ("yes" if amortization is not None and with_interest("B_amortization_of_intangibles") else "no: not tagged")
    row["B02_net_interest_income_against_total_assets"] = share(ratio(interest, c02)) if with_interest("C02") else ""
    row["B03_deposits_against_total_assets"] = share(ratio(value("B_deposits"), c02)) if one("B_deposits", "C02") else ""
    row["I01_claims_against_premiums"] = share(ratio(value("I_claims_and_benefits"), value("I_premiums_earned"))) if one("I_claims_and_benefits", "I_premiums_earned") else ""
    money_units = sorted({found[1] for item, found in items.items() if found[1] != "shares"} | ({c01_unit} if c01_unit else set()))
    row["currency"] = c01_unit or unit("C02") or (money_units[0] if money_units else "")
    row["missing"] = " ".join((["C01"] if c01 is None else []) + [name for name, item in MISSING_IDS if value(item) is None])
    notes = []
    if c07 is not None and c07 < 0:
        notes.append("C07 is negative as tagged (cash paid is expected above zero) and C13 uses the value as tagged")
    if "C07" in items and items["C07"][2].startswith("largest"):
        notes.append("C07 is the largest of the other tags of its family (it may be a part of the spending)")
    if len(money_units) > 1:
        notes.append("more than one currency among the items: " + ", ".join(money_units))
    item_reports = sorted({report(item) for item in items if item != "C10_cover_page_count"})
    if len(item_reports) > 1:
        notes.append(f"the items were read from {len(item_reports)} annual reports")
    if profit and item_reports and c01_report not in item_reports:
        notes.append("the profit was read from another annual report than the items: no measure is built from the profit and an item")
    elsewhere = sorted(item for item, found in items.items() if from_another_filing(found))
    if elsewhere:
        notes.append("read from another filing that states the same values as the row's report: " + ", ".join(elsewhere))
    if profit and len(profit) > 4:
        other_starts = sorted({f"{item} {found[5]}" for item, found in items.items() if len(found) > 5 and found[5] and found[5] != profit[4]})
        if other_starts:
            notes.append("a year fact of this row begins on another day than the profit's period: " + ", ".join(other_starts))
    row["notes"] = "; ".join(notes)
    return row


def in_dollars(rates: dict, value: float, unit: str, end: str, first_day: str = "") -> float | None:
    """A value in U.S. dollars: at the end-of-month rate nearest to `end` for a value at a date, at the day-weighted average rates of the months of its period for a value of a period; None where the rates hold
    no rate for its unit and time, or the unit is no currency. Pure."""
    if unit == "USD":
        return value
    try:
        found = EXCHANGE.convert(rates, value, unit, "USD", end, first_day)
    except ValueError:   # a period that ends before it begins: no rate can be found for it
        return None
    return None if found is None else found[0]


def reports_of_the_values(profit: tuple | None, items: dict[str, tuple]) -> str:
    """The column reports_of_the_values of one company and fiscal year end (added 2026-12-01, entry 477). Pure.
    Where the values of the row name more than one report: every report with its date filed and the ids of the values it gave, the earliest filed first, as "<report> (filed <date>): <ids>; ...".
    The profit (C01) names its report in the profit table; an item names the report of its row of item values (for a value that stage 6 read by FALLBACK, the filing it was read from). '' where all name one report."""
    by_report: dict[tuple[str, str], list[str]] = defaultdict(list)
    if profit is not None and len(profit) > 5 and profit[3]:
        by_report[(profit[5], profit[3])].append("C01")
    for item, found in sorted(items.items()):
        if len(found) > 6 and found[4]:
            by_report[(found[6], found[4])].append(item)
    if len(by_report) <= 1:
        return ""
    return "; ".join(f"{report} (filed {filed}): {', '.join(ids)}" for (filed, report), ids in sorted(by_report.items()))


def with_lines_value(items: dict[str, tuple], from_lines: dict | None, own_report: str) -> tuple[dict[str, tuple], str]:
    """(items, outcome) for C19 (entry 493): the items with C19 added from a row of LINES_TABLE that has a kind and a value and names the row's own report (the report that the row names without C19); else the items
    unchanged. The added value has the long form of an item (value, unit, method = its kind, note, report, '', date filed). outcome: 'placed | <kind>', 'not placed: the row names another report', or ''. Pure."""
    if from_lines is None or not from_lines.get("kind") or not from_lines.get("value"):
        return items, ""
    if from_lines["report"] != own_report:
        return items, "not placed: the row names another report"
    found = (float(from_lines["value"]), from_lines["currency"], from_lines["kind"], from_lines["note"], from_lines["report"], "", from_lines["date_filed"])
    return {**items, "C19": found}, f"placed | {from_lines['kind']}"


def section_of_the_row(company: str, report: str, items: dict[str, tuple], sections: dict[tuple[str, str], str]) -> str:
    """The column current_section_tagged_in_the_report (added 2026-12-01, entry 479, option B). Pure. The state that stage 6 wrote for the row's report (the column report); where that report has none (the profit was
    read from a report that names no item value), the state of the report of the row's total assets, else of its total liabilities. '' where no report of the row has a state."""
    if (company, report) in sections:
        return sections[(company, report)]
    for item in ("C02", "H03"):
        found = items.get(item)
        if found is not None and len(found) > 4 and (company, found[4]) in sections:
            return sections[(company, found[4])]
    return ""


def dollar_and_flag_columns(profit: tuple | None, items: dict[str, tuple], end: str, rates: dict, set_aside: tuple | list = (), built: dict | None = None) -> dict[str, str]:
    """The columns of DOLLAR_COLUMNS and FLAG_COLUMNS of one company and fiscal year end (see the program's text). Pure.
    profit and items as for company_row (a short form has no first day, and counts as a value at the date); set_aside: texts of the values that stage 6 could not convert for this row;
    built: the row of company_row, for C13 and the period of cash from operations."""
    row: dict[str, str] = {}
    lacking: list[str] = []
    if profit:
        dollars = in_dollars(rates, profit[0], profit[1], end, profit[4] if len(profit) > 4 else "")
        row["C01_net_income_usd"] = money(dollars)
        lacking += [] if dollars is not None else ["C01"]
    else:
        row["C01_net_income_usd"] = ""
    for column, item in MONEY_LEVELS:
        found = items.get(item)
        if found is None:
            row[f"{column}_usd"] = ""
            continue
        first = found[5] if len(found) > 5 and not item.startswith("C08 total: ") else ""
        dollars = in_dollars(rates, found[0], found[1], end, first)
        row[f"{column}_usd"] = money(dollars)
        lacking += [] if dollars is not None else [item]
    c13 = (built or {}).get("C13_free_cash_flow", "")
    c04 = items.get("C04")
    row["C13_free_cash_flow_usd"] = money(in_dollars(rates, float(c13), c04[1], end, c04[5] if len(c04) > 5 else "")) if c13 and c04 else ""
    calculated = sorted(item for item, found in items.items() if len(found) > 2 and str(found[2]).startswith("calculated"))
    row["values_calculated"] = " ".join((["C01"] if profit and "calculated" in str(profit[2]) else []) + calculated)
    row["values_not_convertible"] = "; ".join(set_aside)
    row["levels_without_a_dollar_value"] = " ".join(lacking)
    return row


def text_number(text: str, sign: str = "") -> float | None:
    """A number as the text run writes it ('1,234.5', '-62'), with the sign word of an agent's answer. Pure."""
    try:
        number = float(text.replace(",", "").strip())
    except ValueError:
        return None
    return -number if sign.strip() == "negative" else number


def apply_corrections(rows: list[dict], corrections: list[dict]) -> list[str]:
    """Puts the corrected number into every value that a correction names, in place, and returns the corrections that found no value to correct (as 'company item year period end'). Pure but for the change of `rows`.

    A correction names a value by company_number, item, year and period_end, and gives number_as_read and corrected_number. It applies only to a value whose number is number_as_read:
    if the text run holds another number by now, the correction no longer describes what is on disk and is left unapplied."""
    unmatched = []
    for correction in corrections:
        was_read, now = float(correction["number_as_read"]), float(correction["corrected_number"])
        matches = [row for row in rows if row["company_number"] == correction["company_number"] and row["item"] == correction["item"] and row["year"] == correction["year"] and row["period_end"] == correction["period_end"] and row["number"] == was_read]
        for row in matches:
            row["number"] = now
            row["note"] = f"{CORRECTED_NOTE}{correction['number_as_read']} to {correction['corrected_number']} ({correction['decided_in']}): {correction['reason']}"
        if not matches:
            unmatched.append(f"{correction['company_number']} {correction['item']} {correction['year']} {correction['period_end']}")
    return unmatched


def text_values(folder: Path, wanted: set[str], corrections: list[dict] | None = None) -> list[dict]:
    """Every value of the text run for the companies wanted: the accepted values and the agents' answers with the status found, read as `merge_spot_checks.py` reads them.
    `corrections`: the rows of the table of corrections; a corrected value carries a note that begins with CORRECTED_NOTE. A correction that finds no value is passed over here; `apply_corrections` returns such corrections to a caller that asks."""
    legitimate = {(row["company"], row["item"]) for row in read_table(folder / "revenue answers read as a legitimate missing item (entry 344).tsv")}
    rows = []
    for row in read_table(folder / "accepted values.tsv"):
        if row["cik"] in wanted:
            rows.append({"company_number": row["cik"], "item": row["item"], "source": "accepted by the two program readers", "number": text_number(row["number"]), "scale": row["scale"].strip().lower(), "currency": "", "period_end": "", "year": row["year"], "months": "", "note": "",
                         "row": int(row["row"]) if row.get("row", "").strip().isdigit() else None})   # the row of the report (counted from 1), kept since 2026-12-01 for scales_from_other_rows
    for path in sorted((folder / "answers").glob("*.tsv"), key=lambda item: item.stem):
        if path.stem not in wanted:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                row = {key: (value or "") for key, value in row.items() if key}
                if row.get("status") == "found" and row.get("number_as_printed", "").strip():
                    rows.append({"company_number": path.stem, "item": row.get("item", ""), "source": "spot check by an agent", "number": text_number(row["number_as_printed"], row.get("sign", "")), "scale": row.get("scale", "").strip().lower(),
                                 "currency": row.get("currency", "").strip(), "period_end": row.get("period_end", "").strip(), "year": row.get("period_end", "")[:4], "months": row.get("months", "").strip(), "note": "",
                                 "row": int(row["row"]) if row.get("row", "").strip().isdigit() else None})
    apply_corrections(rows, corrections or [])
    for row in rows:
        row["value_in_units"] = None if row["number"] is None or row["scale"] not in SCALES else row["number"] * SCALES[row["scale"]]
        if (row["company_number"], row["item"]) in legitimate:
            row.update(number=None, value_in_units=None, note="read as a legitimate missing item (decision record, entry 344): no value")
    return rows


def values_read_again(chosen: list[dict], reports: dict[str, str], text_run: list[dict]) -> tuple[list[dict], dict[str, int], list[dict]]:
    """Rows in the form of text_values for the liability totals read again on 2026-12-01 (entry 477), each placed in the row of the text run whose total assets it shares, counts of what was placed, and the zeros
    read from a dash, each with its verdict (since 2026-12-02, entry 564; see the comment above dash_verdicts further down). Pure.
    A dash here: a liability total whose number 0 the report prints as a dash (or whose printing the kept text does not show) is placed only where a sum confirms it. The sums are formed in printed numbers, with a
    tolerance of half a printed unit, among the rows of the same report that were chosen inside the balance sheet that balances, for the same year of the column as its total assets, and only where their own words
    on the scale do not differ; a row outside that balance sheet has no sum to test it.
    chosen: the rows of the chosen values of the reading again (columns of `read_values_from_report_text.py choose`); reports: {company: accession number of the report read again}; text_run: the rows of text_values.
    A company's liabilities join the year of the text run whose total assets were printed as the same number as the total assets read again (the same balance sheet and column), or, where both scales are known, have the same
    value in units to within half of the coarser unit (one printed in thousands, the other in full; added after a preview of the first 215 companies at 14:40, where 10 were not placed for that reason). Where both scales are
    known and differ, or no year or more than one year matches, nothing is placed and the count says why.
    The scale of a value placed: its own, where the reader found words on the scale for its row. Else, only where the row and the total assets read again were both chosen inside the balance sheet that balances (the same
    statement): the scale of the total assets read again, or that of the text run's total assets where they were printed as the same number. Otherwise the value stands as printed, with no level in units.
    (Changed on 2026-12-01, entry 478: before, a row without words on the scale took the scale of the text run's total assets wherever it stood. In the build of 15:16, 71 values took a scale so although the value
    and the total assets read again were not both chosen inside the balance sheet that balances; whether each of those scales was right was not checked. A scale of another table can be wrong by a factor of a thousand or a million.)"""
    by_company: dict[str, dict[str, dict]] = defaultdict(dict)
    for row in chosen:
        by_company[row["cik"]][row["item"]] = row
    assets_of: dict[str, list[dict]] = defaultdict(list)
    for row in text_run:
        if row["item"] == "total_assets" and row["number"] is not None:
            assets_of[row["company_number"]].append(row)
    placed, counts, dashes = [], Counter(), []
    for company, items in sorted(by_company.items()):
        wanted = [item for item in READ_AGAIN_ITEMS if item in items]
        if not wanted:
            counts["companies read again without a liability total"] += 1
            continue
        if "total_assets" not in items:
            counts["companies with a liability total read again but no total assets read again: not placed"] += 1
            continue
        printed = text_number(items["total_assets"]["number_as_printed"])
        scale = items["total_assets"]["scale"].strip().lower()

        def agrees(row: dict) -> bool:
            """The same total assets: printed as the same number (in no other known scale), or, where both scales are known, the same value in units to within half of the coarser unit (one figure rounded to thousands, the other printed in full)."""
            if printed is None:
                return False
            if row["number"] == printed and (scale not in SCALES or row["scale"] not in SCALES or row["scale"] == scale):
                return True
            return scale in SCALES and row["scale"] in SCALES and abs(printed * SCALES[scale] - row["number"] * SCALES[row["scale"]]) <= max(SCALES[scale], SCALES[row["scale"]]) / 2

        years = sorted({row["year"] for row in assets_of.get(company, []) if agrees(row)})
        if len(years) != 1:
            counts["companies whose total assets read again match " + ("no year" if not years else "more than one year") + " of the text run: not placed"] += 1
            continue
        anchor = next(row for row in assets_of[company] if row["year"] == years[0] and agrees(row))
        counts["companies placed by the same printed number" if anchor["number"] == printed else "companies placed by the same value in units, rounded differently"] += 1
        counts["companies placed"] += 1
        sheet = {column: items[name] for name, column in PLACED_ITEMS if name in items and items[name].get("how_chosen") == NEAR_THE_BALANCE_SHEET
                 and items[name].get("year_of_the_column", "") == items["total_assets"].get("year_of_the_column", "") and text_number(items[name]["number_as_printed"]) is not None}
        if len({row["scale"].strip().lower() for row in sheet.values() if row["scale"].strip().lower() in SCALES}) > 1:
            sheet = {}   # the rows state different scales: their printed numbers are not summed
        item_of_column = {column: name for name, column in PLACED_ITEMS}
        printing = {column: PRINTED_WITH_DIGITS if text_number(row["number_as_printed"]) != 0 else how_the_number_is_printed(item_of_column[column], row, place_of_the_number(row)) for column, row in sheet.items()}
        from_a_dash = {column for column, how in printing.items() if how != PRINTED_WITH_DIGITS}
        judged = dash_verdicts(from_a_dash, {column: text_number(row["number_as_printed"]) for column, row in sheet.items() if column not in from_a_dash}, 0.5)
        for item in wanted:
            dash_note = ""
            if text_number(items[item]["number_as_printed"]) == 0:
                column = dict(PLACED_ITEMS)[item]
                how_printed = printing.get(column) or how_the_number_is_printed(item, items[item], place_of_the_number(items[item]))
                if how_printed != PRINTED_WITH_DIGITS:
                    verdict, the_sum = judged.get(column, (DASH_NOT_TESTED, ""))
                    dashes.append({"company_number": company, "year": years[0], "item": item, "report": reports.get(company, ""), "how_the_number_is_printed": how_printed, "verdict": verdict, "the_sum_that_decided": the_sum,
                                   "year_of_the_column_read": items[item].get("year_of_the_column", ""), "row_as_kept": items[item].get("row", "")})
                    if verdict != DASH_CONFIRMED:
                        counts["values read from a dash that no sum confirms: not placed (entry 564)"] += 1
                        continue
                    dash_note = f"the report prints {how_printed}, taken as zero because a sum confirms it: {the_sum}"
            own_scale = items[item]["scale"].strip().lower()
            same_statement = items[item].get("how_chosen") == NEAR_THE_BALANCE_SHEET and items["total_assets"].get("how_chosen") == NEAR_THE_BALANCE_SHEET
            if own_scale in SCALES:
                used, note = own_scale, ""
            elif same_statement and scale in SCALES:
                used, note = scale, "the scale of the total assets read again is taken: the reader found no words on the scale for this row, which stands in the same balance sheet"
            elif same_statement and anchor["number"] == printed and anchor["scale"] in SCALES:
                used, note = anchor["scale"], "the scale of the row's total assets is taken: the reader found no words on the scale for this row, which stands in the same balance sheet as total assets printed as the same number"
            else:   # since the change of entry 478: a row outside that balance sheet, or total assets matched only within rounding, gives no scale; the value stands as printed, without a level
                used, note = own_scale or "not stated", ""
            counts["values placed | with a level in units" if used in SCALES else "values placed | without a known scale (printed number only)"] += 1
            placed.append({"company_number": company, "item": item, "source": f"{READ_AGAIN_SOURCE} (report {reports.get(company, 'not named')})", "number": text_number(items[item]["number_as_printed"]), "scale": used,
                           "currency": items[item].get("currency_note", ""), "period_end": "", "year": years[0], "months": "", "note": "; ".join(part for part in (note, dash_note) if part), "report": reports.get(company, ""), "row_text": items[item].get("row", ""),
                           "value_in_units": None if used not in SCALES or text_number(items[item]["number_as_printed"]) is None else text_number(items[item]["number_as_printed"]) * SCALES[used]})
            counts[f"values placed | {item}"] += 1
    return placed, dict(counts), dashes


STATEMENT_SPAN = 150   # rows: the span within which `read_values_from_report_text.choose` looks for the closing line of a balance sheet; here the span of "the same statement"
STATEMENT_OF = {"total_assets": "BS", "total_liabilities_and_equity": "BS", "equity": "BS", "physical_assets": "BS", "total_liabilities": "BS", "current_liabilities": "BS", "noncurrent_liabilities": "BS",
                "net_income": "IS", "revenue": "IS", "interest_or_investment_income": "IS", "cash_from_operations": "CF", "capital_expenditure": "CF"}   # the statement of each item, as in the reader's ITEMS
ID_OF_TEXT_ITEM = {"net_income": "C01", "total_assets": "C02", "equity": "C03", "cash_from_operations": "C04", "capital_expenditure": "C07", "revenue": "C11", "physical_assets": "C12", "total_liabilities": "H03",
                   "current_liabilities": "C17", "noncurrent_liabilities": "C18", "total_liabilities_and_equity": "H01", "interest_or_investment_income": "H02"}
BALANCES = (("total_assets", ("total_liabilities", "equity")), ("total_liabilities", ("current_liabilities", "noncurrent_liabilities")))   # sums that hold on one balance sheet, for E4
SCALE_FROM_ANOTHER_ROW = "the scale ({scale}) is that of {how}; the row itself states none (added 2026-12-01, entry 479)"


def one_scale(scales) -> str | None:
    """The scale if all the scales given that are known are one and the same; None if none is known or two differ. Pure."""
    known = {scale for scale in scales if scale in SCALES}
    return known.pop() if len(known) == 1 else None


def scales_from_other_rows(values: list[dict], candidates: list[dict], answers: list[dict]) -> tuple[list[dict], Counter]:
    """The values of the report text, with a scale and a level in units for a printed number that has no scale of its own where another row of the same report gives one, and counts. Pure.
    (Added 2026-12-01 by Claude Opus 5.5 at the student's questions of the afternoon, decision record, entry 479: "Can they be scaled to compare properly with other items in the data set?")
    values: the rows of text_values and values_read_again (a text-run value carries its row of the report, counted from 1, under "row"; a value read again carries its row's text under "row_text");
    candidates: the candidate rows of the reading of 2026-12-01 (`read_values_from_report_text.py`; position counted from 0, so that row = position + 1, as seen in every case compared on 2026-12-01);
    answers: the agents' answers of the text run, each {"company_number", "row", "item", "scale"}.
    The evidence, in this order; the first that gives one scale is taken, and every reading it rests on must agree:
      E1 the same row of the report read with words on the scale (by the reader of 2026-12-01, or by an agent);
      E2 another row of the same statement: the same document, a statement heading of the item's kind (balance sheet, income statement, cash flows), at most STATEMENT_SPAN rows away, read with words on the scale;
      E4 the balance of one balance sheet in printed numbers (total liabilities plus equity equal total assets, or current plus non-current liabilities equal total liabilities, to 2 printed units), the other numbers
         of the sum with known scales that agree (their own scales, not those given here).
    Measured on 2026-12-01 on the values whose scale is known (`Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/count_values_without_a_scale.py`): E2 agreed in 4,966 of 4,966
    values and E4 in 17 of 17. A test of the same amount elsewhere in the report (E3 there) differed in 7 of 42 and is not used. A value that no evidence scales keeps no level."""
    by_company: dict[str, list[dict]] = defaultdict(list)
    for row in candidates:
        if row["item"] != "shares":
            by_company[row["cik"]].append(row)
    agents: dict[str, list[dict]] = defaultdict(list)
    for answer in answers:
        if answer["scale"] in SCALES and answer["row"] is not None:
            agents[answer["company_number"]].append(answer)
    by_year: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
    for value in values:
        if value["number"] is not None:
            by_year[(value["company_number"], value["year"])].setdefault(value["item"], value)
    counts, result = Counter(), []
    for value in values:
        if value["number"] is None or value["scale"] in SCALES:
            result.append(value)
            continue
        company, item = value["company_number"], value["item"]
        rows_of_company = by_company.get(company, [])
        if value.get("row"):
            documents = sorted({c["document"] for c in rows_of_company if int(c["position"]) == value["row"] - 1 and c["item"] == item})
            spots = [(document, value["row"] - 1) for document in documents] or [("", value["row"] - 1)]
        elif value.get("row_text"):
            spots = sorted({(c["document"], int(c["position"])) for c in rows_of_company if c["item"] == item and c["row"] == value["row_text"]})
        else:
            spots = []
        found, how = None, ""
        if spots:
            same = [(c["scale"], "the reader of 2026-12-01") for c in rows_of_company if c["item"] == item and any(int(c["position"]) == position and (not document or c["document"] == document) for document, position in spots)]
            same += [(answer["scale"], "an agent") for answer in agents.get(company, []) if any(answer["row"] == position + 1 for _document, position in spots)]
            found = one_scale(scale for scale, _by in same)
            how = f"the same row of the report as read by {' and '.join(sorted({by for scale, by in same if scale == found}))} (E1)" if found else ""
            if found is None:
                near = []
                for document, position in spots:
                    near += [(c["scale"], "the reader of 2026-12-01") for c in rows_of_company if (not document or c["document"] == document) and abs(int(c["position"]) - position) <= STATEMENT_SPAN and c["heading"] == STATEMENT_OF.get(item)]
                    near += [(answer["scale"], "an agent") for answer in agents.get(company, []) if abs(answer["row"] - 1 - position) <= STATEMENT_SPAN and STATEMENT_OF.get(answer["item"]) == STATEMENT_OF.get(item)]
                found = one_scale(scale for scale, _by in near)
                how = f"another row of the same statement as read by {' and '.join(sorted({by for scale, by in near if scale == found}))} (E2)" if found else ""
        if found is None:
            row = by_year[(company, value["year"])]
            for whole, parts in BALANCES:
                members = (whole,) + parts
                if item not in members or not all(name in row for name in members):
                    continue
                if abs(row[whole]["number"] - sum(row[name]["number"] for name in parts)) <= 2:
                    found = one_scale(row[name]["scale"] for name in members if name != item and not row[name].get("scale_from_another_row"))   # own scales only (as validated), also where the table of scales gave one
                    if found and any(row[name]["scale"] != found for name in members if name != item and row[name].get("scale_from_another_row")):
                        found = None   # a scale taken for another number of the sum differs: the numbers of a sum that holds share one scale, so the evidence conflicts (2026-12-01, entry 484)
                    if found:
                        how = "the other numbers of a sum of the same balance sheet, which hold in the printed numbers (E4)"
                        break
        counts[f"values without a scale of their own | {'given the scale of ' + how.split(' (E')[0].split(' as read by')[0] + ' (E' + how.split(' (E')[1] if found else 'no scale from another row'}"] += 1
        if found is None:
            result.append(value)
            continue
        result.append({**value, "scale": found, "value_in_units": value["number"] * SCALES[found], "scale_from_another_row": True, "scale_stated": value["scale"],
                       "note": "; ".join(part for part in (value["note"], SCALE_FROM_ANOTHER_ROW.format(scale=found, how=how)) if part)})
    return result, counts


SCALE_FROM_THE_TEXT = "the scale ({scale}) is that of its statement in the report's text, where every word on the scale and every scale read for another row agree ({evidence}, find_scales_in_report_text.py); the row itself states none (2026-12-01, entry 484)"
# Values read from report text for rows of the company table (added 2026-12-01 by Claude Opus 5.5, entry 484; options C, E and G of the AI's note on the answers of 14.16). READINGS_TABLE names each reading
# (a folder of `read_values_from_report_text.py`), the table of picks it read (company, fiscal year end, address), and the tie by which a report is joined to its row of the company table.
READINGS_TABLE = PROJECT / "Processed data" / "Values from report text" / "readings for the company table.tsv"
PLACED_ITEMS = (("total_assets", "C02"), ("equity", "C03"), ("total_liabilities", "H03"), ("current_liabilities", "C17"), ("noncurrent_liabilities", "C18"))
TIES = {"net income": ("net_income", "C01"), "total assets": ("total_assets", "C02")}
TEXT_PLACED_NOTE = "read from the text of a report that states the same {tie} as the row"   # such a value counts as a value of the row's report when a measure is built (FROM_ANOTHER_FILING)
FROM_ANOTHER_FILING = FROM_ANOTHER_FILING + ("read from the text of a report that states the same",)
TEXT_COLUMNS_OF_THE_COMPANY_TABLE = ("values_read_from_report_text",)


def tie_scale(printed: float | None, own_scale: str, target: float | None) -> str | None:
    """The one scale s for which the printed number times s is the row's value (to half of the printed unit, or 0.1 percent of the value); a scale stated for the printed row must be that one. Pure."""
    if printed is None or target is None:
        return None
    fits = [scale for scale, factor in SCALES.items() if abs(printed * factor - target) <= max(factor / 2, abs(target) * 0.001)]
    if len(fits) != 1 or (own_scale in SCALES and own_scale != fits[0]):
        return None
    return fits[0]


def readings_for_the_company_table() -> tuple[dict[tuple[str, str], tuple], list[dict]]:
    """({(company, fiscal year end): (tie, {item: chosen row}, report, date filed, folder)}, [what was read of each reading]) from READINGS_TABLE (added 2026-12-01, entry 484).
    A row of READINGS_TABLE: folder (under `Processed data/Values from report text/`), picks (a table of picks with cik, fiscal_year_end and address, relative to the variant folder), tie (a key of TIES).
    A pick joins the report read for it (outcome "read" in the folder's table of reports read) to its row; a folder whose chosen values have a column report (a reading of several reports of one company) is joined
    by company and report, else by company. The first reading of the table that joins a row is the one used. An absent table gives nothing."""
    placements: dict[tuple[str, str], tuple] = {}
    read: list[dict] = []
    if not READINGS_TABLE.is_file():
        return placements, read
    for reading in read_table(READINGS_TABLE):
        folder = READINGS_TABLE.parent / reading["folder"]
        chosen_path, reports_path, picks_path = folder / "chosen values.tsv", folder / "reports read.tsv", PROJECT / reading["picks"]
        if not (chosen_path.is_file() and reports_path.is_file() and picks_path.is_file()):
            read.append({"folder": reading["folder"], "used": "no: a table of the reading is missing (it may still be running)"})
            continue
        reports = {row["address"]: row for row in read_table(reports_path) if row["outcome"] == "read"}
        with open(chosen_path, encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")
            per_report = "report" in (reader.fieldnames or [])
            chosen: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
            for row in reader:
                chosen[(row["cik"], row["report"] if per_report else "")][row["item"]] = row
        joined = 0
        for pick in read_table(picks_path):
            report_read = reports.get(pick["address"])
            accession = pick["address"].rsplit("/", 1)[-1].removesuffix(".txt")
            items = chosen.get((pick["cik"], accession if per_report else ""))
            if report_read is None or items is None or (pick["cik"], pick["fiscal_year_end"]) in placements:
                continue
            placements[(pick["cik"], pick["fiscal_year_end"])] = (reading["tie"], items, accession, report_read.get("date_filed", ""), reading["folder"])
            joined += 1
        read.append({"folder": reading["folder"], "picks": reading["picks"], "tie": reading["tie"], "reports read": len(reports), "rows joined": joined, "chosen values sha256": sha256_of(chosen_path)})
    return placements, read


OWN_YEAR_VERDICT = "placed by the column of the row's own year"   # added 2026-12-01 at 21:10 (entry 491); see values_for_the_row


def columns_of(chosen_row: dict) -> dict[str, str]:
    """{year of a column: the number printed in it} of a chosen row of a reading (its columns numbers and years), after the reference to a note that `choose` dropped (column
    first_number_dropped_as_a_reference_to_a_note); {} where the numbers are fewer than the years of the headings or a year stands twice. Pure. Added 2026-12-01 at 21:10 (entry 491)."""
    numbers, years = chosen_row.get("numbers", "").split(), chosen_row.get("years", "").split()
    if chosen_row.get("first_number_dropped_as_a_reference_to_a_note") == "yes":
        numbers = numbers[1:]
    if not years or len(numbers) < len(years) or len(set(years)) != len(years):
        return {}
    return dict(zip(years, numbers))


def own_year_of_the_row(end: str) -> str:
    """The year that a column heading names for the balance sheet of a fiscal year ending on `end`, where that is certain: the year of the end for an end in April to December; "" for an end in January to March,
    which a company may name by the year of its end or by the year before (the rule of the net income tie allows both). Pure. Added 2026-12-01 at 21:10 (entry 491)."""
    return end[:4] if end[5:7] >= "04" else ""


# ---- A dash in a column of a statement (added 2026-12-02 by Claude Fable 5.2 at the student's order of 21:56:36, decision record, entry 564: "If it is possible to infer whether a dash means zero, not applicable to
# the business, etc., infer the correct treatment agentically, using scripts and code, or both methods. When the meaning of a dash is ambiguous, treat it as a value that is not found or unknown.")
# The reader (`read_values_from_report_text.py`, tokens_in) reads a dash that stands alone in a row as the number 0. Since this change such a 0 is taken as a value only where a sum of the balance sheet confirms it
# with values that were not themselves read from a dash; otherwise it counts as a value not found: the cell stays empty, and no other value is worked out from it. A zero printed with digits is a stated zero and is
# taken as before. A zero whose printing the kept text of the row does not show is treated like a dash. The table DASHES_NAME lists every such zero with its verdict. The rule and its sums are the AI's.
READER = load("read_values_from_report_text")   # the reader's patterns of the items and its tokens, so that the kept text of a row is read again exactly as the reader read it; loading it fetches nothing
PRINTED_AS_A_DASH, PRINTED_WITH_DIGITS, PRINTING_NOT_KNOWN = "a dash", "digits", "not known: the kept text of the row does not give its numbers again"
DASH_CONFIRMED, DASH_NOT_ZERO, DASH_NOT_TESTED = "zero: a sum confirms it", "not zero by a sum: treated as not found", "no sum to test it: treated as not found"
DASHES_NAME = "zeros read from a dash in report text, each with its verdict.tsv"
DASH_COLUMNS = ["company_number", "side", "table", "fiscal_year_end_or_year", "column_or_item", "reading", "report", "year_of_the_column_read", "how_the_number_is_printed", "verdict", "taken_as_zero", "the_sum_that_decided", "row_as_kept"]
BALANCE_NAMES = {"C02": "total assets", "C03": "equity", "H03": "total liabilities", "C17": "current liabilities", "C18": "non-current liabilities",
                 "LE": "total liabilities and equity (the closing line)", "C12": "physical assets"}   # the last two only for the values of the text run (text_run_dashes)
# The zeros of the text run (added 2026-12-02 at the student's words of 22:53:50 and of the message after them; decision record, entries 567 and 568: "If you can work through them with scripts, work through them."
# and "If you cannot work through what a dash means, treat it as an unknown value but keep track in an appropriate helper file or new file of which dashes you could not resolve in a token-efficient way.")
TEXTS_OF_THE_RUN = TEXT_RUN.parent / "texts"   # the texts of the reports of the run of 2026-11-26, one file for each company, every row with its number (not in git)
NO_SUM_FOR_THE_ITEM = "no sum exists for this item: treated as not found"
TEXT_RUN_COLUMNS = {"total_assets": "C02", "equity": "C03", "total_liabilities": "H03", "current_liabilities": "C17", "noncurrent_liabilities": "C18", "total_liabilities_and_equity": "LE", "physical_assets": "C12"}
UNRESOLVED = PROJECT / "Dashes not resolved.tsv"   # the helper file that keeps track of the dashes a program could not resolve; written by the command unresolved-dashes from DASHES_NAME
UNRESOLVED_COLUMNS = ["company_number", "side", "table", "fiscal_year_end_or_year", "column_or_item", "reading", "report_or_text_row", "how_the_number_is_printed", "why_not_resolved", "row_as_kept"]


def place_of_the_number(chosen_row: dict, column_year: str = "") -> int | None:
    """The place (counted from 0) in the column numbers of a chosen row of the number that is taken from it: for the column that `choose` read, the place that its column how_the_column_was_picked names
    ("first number ..." or "number N; ..."); for the column of a year (column_year), the place of that year among the years of the headings. A reference to a note that `choose` dropped stands before both.
    None where the row does not say which number was taken. Pure."""
    offset = 1 if chosen_row.get("first_number_dropped_as_a_reference_to_a_note") == "yes" else 0
    if column_year:
        return chosen_row.get("years", "").split().index(column_year) + offset if column_year in columns_of(chosen_row) else None
    how = chosen_row.get("how_the_column_was_picked", "")
    if how.startswith("first number"):
        return offset
    named = re.match(r"number (\d+)", how)
    return int(named.group(1)) - 1 + offset if named else None


def how_the_number_is_printed(item: str, chosen_row: dict, place: int | None) -> str:
    """Whether the number at `place` of a chosen row is printed as a dash that stands alone (PRINTED_AS_A_DASH) or with digits (PRINTED_WITH_DIGITS), read again from the kept text of the row (its column row, at most
    300 characters) with the reader's own pattern of the item and its own tokens. PRINTING_NOT_KNOWN where the text does not give the row's stored numbers again up to that place: a row cut at 300 characters, a row
    without kept text, an item without a pattern, no place. Pure."""
    pattern = READER.ITEMS.get(item, ("", None))[1]
    kept, stored = chosen_row.get("row", ""), chosen_row.get("numbers", "").split()
    match = pattern.match(kept) if pattern is not None and kept else None
    if match is None or place is None or place >= len(stored):
        return PRINTING_NOT_KNOWN
    cleaned, tokens = READER.tokens_in(kept[match.end():])
    if place >= len(tokens) or any(text_number(stored[index]) != value for index, (value, _start) in enumerate(tokens[:place + 1])):
        return PRINTING_NOT_KNOWN
    token = READER.TOKEN.match(cleaned, tokens[place][1])
    return PRINTED_AS_A_DASH if token is not None and token.group(0).strip() in ("-", "\u2013", "\u2014") else PRINTED_WITH_DIGITS


def dash_verdicts(dashes: set[str], known: dict[str, float], tolerance: float) -> dict[str, tuple[str, str]]:
    """{column: (verdict, the sum that decided)} for the columns of one balance sheet whose number is read from a dash (dashes; columns C02, C03, H03, C17, C18), judged with the values that are known otherwise
    (known: {column: value}, all in one unit; no value read from a dash among them). Pure. The sums:
      total assets = total liabilities + equity;   total liabilities = current liabilities + non-current liabilities;
      liabilities are not negative, so total liabilities are at least one known part of them, total assets are at least an equity above zero, and a part of total liabilities that are zero is zero.
      For the values of the text run two more columns are judged (added 2026-12-02, entry 568): LE, the closing line of the balance sheet (total liabilities and equity), which equals total assets; and C12,
      physical assets, which are a part of total assets, so that they are zero where total assets are zero. No sum can refute a dash for physical assets.
    A dash is DASH_CONFIRMED where such a sum gives a value of at most `tolerance` in size (half of the printed unit, as the caller passes it), DASH_NOT_ZERO where it gives a larger one, and DASH_NOT_TESTED where
    no sum can be formed. A confirmed dash counts as a known zero for the sums of the other dashes. Total liabilities that are neither known nor read from a dash (or read from a dash that a sum refuted) are worked
    out from the known values, as stage 6 works them out, only to test their parts. A balance sheet may hold temporary equity between liabilities and equity; then total assets less equity is larger than total
    liabilities, and a dash for total liabilities is not confirmed although it may be right: it is then treated as a value not found, which is the careful side."""
    known, verdicts = dict(known), {}
    shown = lambda column: f"{BALANCE_NAMES[column]} {known[column]:.15g}"
    while True:
        before = (len(known), len(verdicts))
        if "C02" not in known and ("C02" not in dashes or "C02" in verdicts) and "LE" in known:
            known["C02"] = known["LE"]   # the closing line of a balance sheet is its total assets
        if "H03" not in known and ("H03" not in dashes or "H03" in verdicts):
            if "C02" in known and "C03" in known:
                known["H03"] = known["C02"] - known["C03"]
            elif "C17" in known and "C18" in known:
                known["H03"] = known["C17"] + known["C18"]
        for column in sorted(dashes - set(verdicts)):
            value, the_sum = None, ""
            have = lambda *columns: all(name in known for name in columns)
            if column == "H03":
                if have("C02", "C03"):
                    value, the_sum = known["C02"] - known["C03"], f"{shown('C02')} less {shown('C03')}"
                elif have("C17", "C18"):
                    value, the_sum = known["C17"] + known["C18"], f"{shown('C17')} plus {shown('C18')}"
                else:
                    part = next((name for name in ("C17", "C18") if name in known and known[name] > tolerance), None)
                    if part is not None:
                        value, the_sum = known[part], f"{shown(part)} alone; total liabilities are at least a part of them"
            elif column in ("C17", "C18"):
                other = "C18" if column == "C17" else "C17"
                if have("H03", other):
                    value, the_sum = known["H03"] - known[other], f"{shown('H03')} less {shown(other)}"
                elif "H03" in known and abs(known["H03"]) <= tolerance:
                    value, the_sum = 0.0, f"{shown('H03')}; a part of total liabilities that are zero is zero"
            elif column == "C03":
                if have("C02", "H03"):
                    value, the_sum = known["C02"] - known["H03"], f"{shown('C02')} less {shown('H03')}"
            elif column in ("C02", "LE"):
                other = "LE" if column == "C02" else "C02"
                if other in known:
                    value, the_sum = known[other], f"{shown(other)}; total assets and the closing line of a balance sheet are equal"
                elif have("H03", "C03"):
                    value, the_sum = known["H03"] + known["C03"], f"{shown('H03')} plus {shown('C03')}"
                elif "C03" in known and known["C03"] > tolerance:
                    value, the_sum = known["C03"], f"{shown('C03')} alone; {BALANCE_NAMES[column]} are at least an equity above zero, liabilities being not negative"
            elif column == "C12":
                if "C02" in known and abs(known["C02"]) <= tolerance:
                    value, the_sum = 0.0, f"{shown('C02')}; a part of total assets that are zero is zero"
            if value is None:
                continue
            if abs(value) <= tolerance:
                verdicts[column], known[column] = (DASH_CONFIRMED, the_sum + f" gives {value:.15g}"), 0.0
            else:
                verdicts[column] = (DASH_NOT_ZERO, the_sum + f" gives {value:.15g}")
        if (len(known), len(verdicts)) == before:
            break
    for column in dashes - set(verdicts):
        verdicts[column] = (DASH_NOT_TESTED, "")
    return verdicts


def rows_of_the_texts(folder: Path, wanted: dict[str, set[int]]) -> dict[tuple[str, int], str]:
    """{(company, number of the row): the text of that row} for the rows wanted of the report texts of the run of 2026-11-26 (one file `<company>.txt` for each company; a row is its number, a tab and its text).
    A file or a row that is not there gives no entry. Reads the files of the companies wanted row by row and keeps only the rows wanted."""
    found: dict[tuple[str, int], str] = {}
    for company, numbers in sorted(wanted.items()):
        path = folder / f"{company}.txt"
        if not numbers or not path.is_file():
            continue
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                head, tab, rest = line.partition("\t")
                if tab and head.isdigit() and int(head) in numbers:
                    found[(company, int(head))] = rest.rstrip("\n")
    return found


def how_a_zero_of_the_text_run_is_printed(item: str, row_text: str | None) -> str:
    """How the row of a report prints the zero that the text run took from it: PRINTED_AS_A_DASH where every zero among the numbers of the row is a dash that stands alone, PRINTED_WITH_DIGITS where every one is
    written with a digit, PRINTING_NOT_KNOWN where the row prints both, prints no zero, or is not on disk. The numbers are the reader's own tokens, taken after the name of the item where the reader's pattern of
    the item fits the beginning of the row, else from the whole row (an agent may have named a row with another wording). The text run does not record which column of the row it read. Pure."""
    if not row_text:
        return PRINTING_NOT_KNOWN
    pattern = READER.ITEMS.get(item, ("", None))[1]
    match = pattern.match(row_text) if pattern is not None else None
    cleaned, tokens = READER.tokens_in(row_text[match.end():] if match else row_text)
    marks = {PRINTED_AS_A_DASH if READER.TOKEN.match(cleaned, place).group(0).strip() in ("-", "\u2013", "\u2014") else PRINTED_WITH_DIGITS for value, place in tokens if value == 0}
    return next(iter(marks)) if len(marks) == 1 else PRINTING_NOT_KNOWN


def text_run_dashes(values: list[dict], texts: dict[tuple[str, int], str]) -> tuple[list[dict], list[dict]]:
    """(the values of the table from report text with every zero of the text run judged, [those zeros that a report prints as a dash, each with its verdict]). Pure: the rows given are not changed.
    values: the rows of text_values and values_read_again (after the scales); texts: {(company, row number): the text of that row of the report} from rows_of_the_texts.
    A value of the text run (answered by an agent or accepted by the two program readers) whose number is 0 is looked up in the row of the report that it names (how_a_zero_of_the_text_run_is_printed). Printed
    with a digit, it is a stated zero and stays. Printed as a dash, or in a way that is not known, it is judged like the dashes of the company table (dash_verdicts) with the other values of the same company
    and year as the known values: the values printed with digits, and the liabilities read again that values_read_again placed. It stays a zero only where a sum confirms it. Otherwise its number is taken
    out (the row stays, with a note and the mark number_taken_out_as_a_dash, so that text_row still reads the period, the months and the currency that the text run recorded for it), which the tables read as a
    value not found: where a sum refutes it, where no sum can be formed, and for an item that has no sum at all (revenue, capital expenditure, cash
    from operations, interest or investment income, net income), verdict NO_SUM_FOR_THE_ITEM.
    Amounts for the sums: the levels in units where every value of the company and year that is not zero has one (tolerance: half of the coarsest scale among them); else the printed numbers where none has a
    level and all state the same scale (tolerance 0.5); else only the zeros printed with digits are known. Of two values of one item the first is used, as the table of measures uses it."""
    groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    for index, row in enumerate(values):
        groups[(row["company_number"], row["year"])].append(index)
    result = [dict(row) for row in values]
    dashes: list[dict] = []
    for (company, year), indexes in groups.items():
        printing = {index: how_a_zero_of_the_text_run_is_printed(values[index]["item"], texts.get((company, values[index].get("row"))))
                    for index in indexes if values[index]["number"] == 0 and not values[index]["source"].startswith(READ_AGAIN_SOURCE)}
        candidates = [index for index, how in printing.items() if how != PRINTED_WITH_DIGITS]
        if not candidates:
            continue
        others = [values[index] for index in indexes if index not in candidates and values[index]["number"] is not None and values[index]["item"] in TEXT_RUN_COLUMNS]
        not_zero = [row for row in others if row["number"] != 0]
        if all(row["value_in_units"] is not None for row in not_zero):
            amount, tolerance = (lambda row: row["value_in_units"] if row["number"] != 0 else 0.0), max([SCALES[row["scale"]] for row in not_zero if row["scale"] in SCALES] or [1.0]) / 2
        elif all(row["value_in_units"] is None for row in not_zero) and len({row["scale"] for row in not_zero}) == 1:
            amount, tolerance = (lambda row: row["number"]), 0.5
        else:
            amount, tolerance, others = (lambda row: 0.0), 0.5, [row for row in others if row["number"] == 0]
        known: dict[str, float] = {}
        for row in others:
            known.setdefault(TEXT_RUN_COLUMNS[row["item"]], amount(row))
        columns = {TEXT_RUN_COLUMNS[values[index]["item"]] for index in candidates if values[index]["item"] in TEXT_RUN_COLUMNS}
        judged = dash_verdicts(columns - set(known), known, tolerance)
        for index in candidates:
            row, column = values[index], TEXT_RUN_COLUMNS.get(values[index]["item"])
            verdict, the_sum = (NO_SUM_FOR_THE_ITEM, "") if column is None else judged.get(column, (DASH_NOT_TESTED, ""))
            where = f"row {row['row']} of the report's text" if row.get("row") is not None else "no row recorded"
            dashes.append({"company_number": company, "year": year, "item": row["item"], "source": row["source"], "where": where, "how_the_number_is_printed": printing[index], "verdict": verdict,
                           "the_sum_that_decided": the_sum, "row_as_kept": (texts.get((company, row.get("row"))) or "")[:300]})
            said = f"the report prints {printing[index]} ({where})"
            if verdict == DASH_CONFIRMED:
                result[index]["note"] = "; ".join(part for part in (row["note"], f"{said}, taken as zero because a sum confirms it: {the_sum}") if part)
            else:
                result[index].update(number=None, value_in_units=None, number_taken_out_as_a_dash=True, note="; ".join(part for part in (row["note"], f"{said}; {verdict} (decision record, entries 564, 567 and 568): no value") if part))
    return result, dashes


def unresolved_dashes(rows: list[dict]) -> list[dict]:
    """The rows of the helper file UNRESOLVED from the rows of the table DASHES_NAME: every zero read from a dash that was not taken as zero, in the order of that table, with the verdict as the reason. Pure."""
    return [{"company_number": row["company_number"], "side": row["side"], "table": row["table"], "fiscal_year_end_or_year": row["fiscal_year_end_or_year"], "column_or_item": row["column_or_item"], "reading": row["reading"],
             "report_or_text_row": row["report"], "how_the_number_is_printed": row["how_the_number_is_printed"], "why_not_resolved": row["verdict"], "row_as_kept": row["row_as_kept"]} for row in rows if row["taken_as_zero"] != "yes"]


def values_for_the_row(tie: str, chosen: dict[str, dict], row_items: dict[str, tuple], profit: tuple | None, end: str, report: str, date_filed: str, folder: str) -> tuple[dict[str, tuple], str]:
    """The first two parts of values_and_dashes_for_the_row (the values to place and the verdict), for callers that do not list the dashes. Pure."""
    return values_and_dashes_for_the_row(tie, chosen, row_items, profit, end, report, date_filed, folder)[:2]


def values_and_dashes_for_the_row(tie: str, chosen: dict[str, dict], row_items: dict[str, tuple], profit: tuple | None, end: str, report: str, date_filed: str, folder: str) -> tuple[dict[str, tuple], str, list[dict]]:
    """({item: value in the long form of company_row} to place into an empty cell of the row, verdict, [the zeros read from a dash, each with its verdict]) for one report read from text and its row of the company
    table. Pure. A dash (since 2026-12-02, entry 564; see the comment above dash_verdicts): a number 0 that the report prints as a dash, or whose printing the kept text does not show, is placed only where a sum
    confirms it, with the row's own values and the values that the report prints with digits as the known values and half of the balance sheet's printed unit as the tolerance; otherwise it is not placed, and
    nothing is worked out from it. Each list entry: column, item, how_the_number_is_printed, verdict, the_sum_that_decided, year_of_the_column_read, row_as_kept.
    chosen: {item of the reader: its chosen row}; row_items: the row's values of stage 6 in their long form; profit: the row's profit (value, unit, method, report, first day, date filed) or None.
    The tie (TIES) joins the report to the row: the printed number of the tie's item times exactly one scale is the row's value (tie_scale), and, for net income, the column read is that of the row's fiscal
    year (where the headings name a year). The balance sheet must balance (the reader's choice "near the balance sheet that balances"). A value's scale: its own words; else that of the tie where the tie is the
    balance sheet's total assets; else, for a tie by net income, the equity tied to the row's own equity where the row has one, else the scale of the income statement (the two statements of a report shared
    their scale in 543 of 543 rows of the report text measured on 2026-12-01). Only empty cells are filled; then total liabilities, current and non-current liabilities are worked out as stage 6 does.
    The column of the row's own year (added 2026-12-01 at 21:10 by Claude Opus 5.5, at the student's answer of 21:02:33, decision record, entry 490: "Only do it for files that are already on disk"): where the
    column that `choose` read (the latest year) does not tie, the column whose heading names the row's own year (own_year_of_the_row; ends in January to March are left out) is tried by the same tie, from the
    numbers of every column that the chosen rows keep on disk; nothing is fetched. Then the balance sheet must balance in that column too, and every value placed is taken from that column of its own row; the
    verdict says OWN_YEAR_VERDICT and each value's method and note name the column."""
    item_of_tie, column_of_tie = TIES[tie]
    tie_row = chosen.get(item_of_tie)
    if tie_row is None:
        return {}, f"no {tie} read", []
    target = (profit[0] if profit else None) if column_of_tie == "C01" else (row_items[column_of_tie][0] if column_of_tie in row_items else None)
    unit = (profit[1] if profit else None) if column_of_tie == "C01" else (row_items[column_of_tie][1] if column_of_tie in row_items else None)
    year = tie_row.get("year_of_the_column", "")
    latest_fits = not (tie == "net income" and year and year not in ({end[:4], str(int(end[:4]) - 1)} if end[5:7] <= "03" else {end[:4]}))
    scale_of_tie = tie_scale(text_number(tie_row["number_as_printed"]), tie_row.get("scale", ""), target) if latest_fits else None
    column_year = ""   # "": the column that `choose` read; else the year of the column of the row's own year
    if scale_of_tie is None:
        own_year = own_year_of_the_row(end)
        own_number = columns_of(tie_row).get(own_year) if own_year and own_year != year else None
        own_scale = tie_scale(text_number(own_number), tie_row.get("scale", ""), target) if own_number is not None else None
        if own_scale is None:
            return {}, "the column read is of another year" if not latest_fits else f"not tied by {tie}", []
        scale_of_tie, column_year = own_scale, own_year
    if chosen.get("total_assets", {}).get("how_chosen") != NEAR_THE_BALANCE_SHEET:
        return {}, f"tied by {tie}, but no balance sheet that balances", []
    if column_year and not (columns_of(chosen["total_assets"]).get(column_year) is not None
                            and columns_of(chosen["total_assets"]).get(column_year) == columns_of(chosen.get("total_liabilities_and_equity", {})).get(column_year)):
        return {}, f"tied by {tie} in the column of the row's own year, but the balance sheet does not balance in that column", []
    printed_of = lambda found: found["number_as_printed"] if not column_year else columns_of(found).get(column_year)
    in_the_column = f", in the column of {column_year} (the row's own year, not the report's latest)" if column_year else ""
    balance_scale, how_balance = None, ""
    if tie == "total assets":
        balance_scale, how_balance = scale_of_tie, "the scale of total assets, tied to the row's total assets"
    else:
        equity_row = chosen.get("equity")
        if "C03" in row_items and equity_row is not None and equity_row.get("how_chosen") == NEAR_THE_BALANCE_SHEET and printed_of(equity_row) is not None:
            balance_scale = tie_scale(text_number(printed_of(equity_row)), equity_row.get("scale", ""), row_items["C03"][0])
            how_balance = "the scale of equity, tied to the row's own equity" if balance_scale else ""
        if balance_scale is None and chosen["total_assets"].get("scale", "") in SCALES:
            balance_scale, how_balance = chosen["total_assets"]["scale"], "words on the scale of the balance sheet"
        if balance_scale is None:
            balance_scale, how_balance = scale_of_tie, "the scale of the income statement, tied to the row's profit (the two statements of a report shared their scale in 543 of 543 rows measured)"
    placed: dict[str, tuple] = {}
    note = TEXT_PLACED_NOTE.format(tie=tie) + f" ({folder}, report {report}{in_the_column}); "
    candidates: dict[str, tuple[str, dict, str, str]] = {}   # column: (item, chosen row, printed number, the row's own words on the scale)
    for item, column in PLACED_ITEMS:
        found = chosen.get(item)
        printed = printed_of(found) if found is not None else None
        if column in row_items or found is None or found.get("how_chosen") != NEAR_THE_BALANCE_SHEET or printed is None or text_number(printed) is None:
            continue
        own = found.get("scale", "")
        if own in SCALES and own != balance_scale:
            continue   # words on its own row name another scale than the balance sheet's: not placed
        candidates[column] = (item, found, printed, own)
    printing = {column: PRINTED_WITH_DIGITS if text_number(printed) != 0 else how_the_number_is_printed(item, found, place_of_the_number(found, column_year)) for column, (item, found, printed, _own) in candidates.items()}
    from_a_dash = {column for column, how in printing.items() if how != PRINTED_WITH_DIGITS}
    known = {column: row_items[column][0] for column in BALANCE_NAMES if column in row_items}
    known.update({column: text_number(printed) * SCALES[balance_scale] for column, (_item, _found, printed, _own) in candidates.items() if column not in from_a_dash})
    judged = dash_verdicts(from_a_dash, known, max(SCALES[balance_scale] / 2, 0.5))
    dashes: list[dict] = []
    for column, (item, found, printed, own) in candidates.items():
        how_scaled = f"printed {printed}, scale {balance_scale} ({'its own words' if own in SCALES else how_balance})"
        if column in from_a_dash:
            dashes.append({"column": column, "item": item, "how_the_number_is_printed": printing[column], "verdict": judged[column][0], "the_sum_that_decided": judged[column][1],
                           "year_of_the_column_read": column_year or found.get("year_of_the_column", ""), "row_as_kept": found.get("row", "")})
            if judged[column][0] != DASH_CONFIRMED:
                continue   # a dash that no sum confirms is a value not found (entry 564): the cell stays empty
            how_scaled += f"; the report prints {printing[column]}, taken as zero because a sum confirms it: {judged[column][1]}"
        placed[column] = (text_number(printed) * SCALES[balance_scale], unit, f"read from the report's text: {item.replace('_', ' ')}" + (f", the column of {column_year}" if column_year else ""),
                          note + how_scaled, report, "", date_filed)
    have = lambda column: placed.get(column) or row_items.get(column)
    worked = lambda value, method: (value, unit, method, note + "worked out from the values placed and the row's own, as stage 6 works them out", report, "", date_filed)
    if not have("H03") and have("C02") and have("C03") and ("C02" in placed or "C03" in placed) and have("C02")[0] - have("C03")[0] >= -0.5:
        placed["H03"] = worked(have("C02")[0] - have("C03")[0], "calculated: total assets less total equity, of values read from the report's text")
    if not have("C18") and have("H03") and have("C17") and ("H03" in placed or "C17" in placed) and have("H03")[0] - have("C17")[0] >= -0.5:
        placed["C18"] = worked(have("H03")[0] - have("C17")[0], "calculated: total liabilities less current liabilities, of values read from the report's text")
    if not have("C17") and have("H03") and have("C18") and ("H03" in placed or "C18" in placed) and have("H03")[0] - have("C18")[0] >= -0.5:
        placed["C17"] = worked(have("H03")[0] - have("C18")[0], "calculated: total liabilities less non-current liabilities, of values read from the report's text")
    if not placed:
        return placed, f"tied by {tie}, " + ("nothing placed, only a dash that no sum confirms" if dashes else "nothing to fill") + (" in the column of the row's own year" if column_year else ""), dashes
    return placed, (OWN_YEAR_VERDICT if column_year else "placed") + ": " + " ".join(sorted(placed)), dashes


def scales_from_the_texts(values: list[dict], table: list[dict]) -> tuple[list[dict], Counter]:
    """The values of the report text, with the scale that the table of `find_scales_in_report_text.py` found for a value without a scale of its own (added 2026-12-01, entry 484), and counts. Pure.
    A row of the table names a value by company, item, year and printed number; only a row with a scale found counts. A value with a scale of its own is left as it is."""
    found = {(row["company_number"], row["item"], row["year"], row["number_as_printed"]): row for row in table if row["scale_found"] in SCALES}
    counts, result = Counter(), []
    for value in values:
        if value["number"] is None or value["scale"] in SCALES:
            result.append(value)
            continue
        row = found.get((value["company_number"], value["item"], value["year"], f"{value['number']:.15g}"))
        if row is None:
            counts["values without a scale of their own | no scale in the table of the texts"] += 1
            result.append(value)
            continue
        counts[f"values without a scale of their own | given the scale of the table of the texts ({row['evidence']}) | {row['scale_found']}"] += 1
        result.append({**value, "scale": row["scale_found"], "value_in_units": value["number"] * SCALES[row["scale_found"]], "scale_from_another_row": True, "scale_stated": value["scale"],
                       "note": "; ".join(part for part in (value["note"], SCALE_FROM_THE_TEXT.format(scale=row["scale_found"], evidence=row["evidence"])) if part)})
    return result, counts


def text_row(values: dict[str, dict]) -> dict[str, str]:
    """The measure columns of one company and year from the text run. Pure. values: {item: its row of text_values}; a row with number None counts as no value.
    A row whose number was taken out because the report prints a dash that no sum confirms (text_run_dashes; mark number_taken_out_as_a_dash) gives no value either, but the period end, the months and the
    currency that the text run recorded for it still count for the row's period, months and currency: the report states that period, only the meaning of the dash is not known (added 2026-12-02, entry 570)."""
    held = {item: row for item, row in values.items() if row["number"] is not None}
    dated = {item: row for item, row in values.items() if row["number"] is not None or row.get("number_taken_out_as_a_dash")}
    level = lambda item: held[item]["value_in_units"] if item in held else None
    printed = lambda item: held[item]["number"] if item in held else None
    known = {item for item in held if held[item]["value_in_units"] is not None}
    as_printed: list[str] = []

    def of_two(first: str, second: str, combine, name: str = "") -> float | None:
        """`combine` of two items where both scales are known (in units) or neither row states its own (as printed: one scale is assumed). A scale taken from another row (scales_from_other_rows) does not
        count as the row's own here: until 2026-12-01 such a pair was built as printed, and it still is where the other value has no scale at all (changed 2026-12-01 at 16:26, entry 480, after the first
        build with those scales left 26 more rows without return on assets than before). `name` is listed in the notes where a ratio of a row with some known scales is built as printed."""
        if first in known and second in known:
            return combine(level(first), level(second))
        own_unknown = lambda item: item not in known or held[item].get("scale_from_another_row", False)
        stated = lambda item: held[item].get("scale_stated", held[item]["scale"])
        if first in held and second in held and own_unknown(first) and own_unknown(second) and stated(first) == stated(second):
            as_printed.append(name)
            return combine(printed(first), printed(second))
        return None

    row = {column: money(level(item)) for column, item in TEXT_ITEMS}
    row["C13_if_capital_expenditure_is_its_absolute_value"] = money(level("cash_from_operations") - abs(level("capital_expenditure"))) if {"cash_from_operations", "capital_expenditure"} <= known else ""
    row["H03_total_liabilities_calculated_as_total_assets_less_equity"] = money(level("total_assets") - level("equity")) if {"total_assets", "equity"} <= known else ""   # 2026-12-01, entry 474; the AI's rule
    row["H03_total_liabilities_as_read"], row["C17_current_liabilities_as_read"], row["C18_noncurrent_liabilities_as_read"] = (money(level(item)) for item in READ_AGAIN_ITEMS)   # 2026-12-01, entry 477
    row["C18_noncurrent_liabilities_calculated_as_total_less_current"] = money(level("total_liabilities") - level("current_liabilities")) if "noncurrent_liabilities" not in known and {"total_liabilities", "current_liabilities"} <= known else ""   # the rule of stage 6 for C18
    row["report_read_again"] = " ".join(sorted({held[item]["report"] for item in held if held[item].get("report")}))
    row["C14_return_on_assets"] = share(of_two("net_income", "total_assets", ratio, "C14"))
    row["C15_return_on_equity"] = share(of_two("net_income", "equity", ratio, "C15"))
    row["C16_equity_against_total_assets"] = share(of_two("equity", "total_assets", ratio, "C16"))
    row["scale_basis"] = "" if not held else ("in units: every scale is known" if len(known) == len(held) else ("as printed: no scale is stated, the levels are left empty and a ratio assumes one scale" if not known else "mixed: some scales are known, some are not stated"))
    row["levels_with_the_scale_of_another_row"] = " ".join(sorted(ID_OF_TEXT_ITEM.get(item, item) for item in held if held[item].get("scale_from_another_row")))   # 2026-12-01, entry 479
    row["months_of_the_flows"] = " ".join(sorted({dated[item]["months"] or "not recorded" for item in FLOWS if item in dated}))
    periods = {(dated[item]["period_end"], dated[item]["months"]) for item in FLOWS if item in dated}
    row["period_start_by_the_months"] = row["year_of_accrual"] = ""
    if len(periods) == 1:
        (flow_end, flow_months), = periods
        if flow_end and flow_months.isdigit() and int(flow_months) > 0:
            row["period_start_by_the_months"] = first_day_of(flow_end, int(flow_months))
            row["year_of_accrual"] = str(PERIODS.year_of_accrual(row["period_start_by_the_months"], flow_end)[0])
    row["currency"] = " ".join(sorted({dated[item]["currency"] for item in dated if dated[item]["currency"]}))
    row["period_end"] = " ".join(sorted({dated[item]["period_end"] for item in dated if dated[item]["period_end"]}))
    lacking_liabilities = (["H03"] if not row["H03_total_liabilities_as_read"] and not row["H03_total_liabilities_calculated_as_total_assets_less_equity"] else []) + (["C17"] if not row["C17_current_liabilities_as_read"] else []) + \
        (["C18"] if not row["C18_noncurrent_liabilities_as_read"] and not row["C18_noncurrent_liabilities_calculated_as_total_less_current"] else [])
    row["missing"] = " ".join([column[:3] for column, item in TEXT_ITEMS if item not in held] + lacking_liabilities)   # H03, C17 and C18 since 2026-12-01 (entry 477), as in the table by fiscal year
    notes = sorted({row["note"] for row in values.values() if row["note"]})
    if any(held[item]["months"] not in ("", "12") for item in FLOWS if item in held):
        notes.append("a flow of this row covers fewer or more than 12 months")
    differs = lambda first, second: abs(first - second) > DIFFERENCE_TO_NOTE * max(abs(first), abs(second), 1.0)
    if {"total_liabilities", "total_assets", "equity"} <= known and differs(level("total_liabilities"), level("total_assets") - level("equity")):
        notes.append("total liabilities as read differ from total assets less equity by more than 0.5 percent (a non-controlling interest or temporary equity, or a misread)")
    if {"total_liabilities", "current_liabilities", "noncurrent_liabilities"} <= known and differs(level("total_liabilities"), level("current_liabilities") + level("noncurrent_liabilities")):
        notes.append("total liabilities as read differ from current plus non-current liabilities as read by more than 0.5 percent")
    if known and as_printed:   # a row with some known scales whose ratio was built from printed numbers (2026-12-01, entry 480); in a row without any known scale the column scale_basis says so
        notes.append("built from the printed numbers, assuming that both stand in one scale: " + " ".join(as_printed))
    row["notes"] = "; ".join(notes)
    return row


def command_companies(arguments: argparse.Namespace) -> int:
    main_table, text_long, text_wide, dash_table = OUT / "company measures by fiscal year.tsv", OUT / "company values from report text.tsv", OUT / "company measures from report text.tsv", OUT / DASHES_NAME
    if refuse([main_table, text_long, text_wide, dash_table], arguments.overwrite):
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    companies = covered_companies()
    profit: dict[str, dict[str, tuple]] = defaultdict(dict)
    relations: dict[tuple[str, str], tuple[str, str, str]] = {}
    for row in read_table(PROFIT_TABLE):
        if row["company_number"] in companies:
            profit[row["company_number"]][row["fiscal_year_end"]] = (float(row["profit"]), row["unit"], row["method"], row["report"], row["period_start"], row["date_filed"])
            relations[(row["company_number"], row["fiscal_year_end"])] = (row["fiscal_year_before"], row["days_between_the_fiscal_year_before_and_this_period"], row["days_shared_with_another_period"])
    outcomes_file = ITEM_VALUES.parent / LEFT_OUT_NAME
    left_out = {(row["company_number"], row["fiscal_year_end"]) for row in read_table(outcomes_file) if row["outcome"].startswith("left out")} if outcomes_file.is_file() else set()
    placements, readings_read = readings_for_the_company_table()   # values read from report text for rows of the company table (entry 484); an absent table places nothing
    placed_counts: Counter = Counter()
    dash_rows: list[dict] = []   # every zero read from a dash, with its verdict (entry 564); written to DASHES_NAME
    sections_file = ITEM_VALUES.parent / SECTIONS_NAME   # option B (entry 479); an absent file leaves the column empty
    sections = {(row["company_number"], row["report"]): row["current_section"] for row in read_table(sections_file)} if sections_file.is_file() else {}
    lines_values = {(row["company_number"], row["fiscal_year_end"]): row for row in read_table(LINES_TABLE)} if LINES_TABLE.is_file() else {}   # C19 (entry 493)
    lines_counts: Counter = Counter()
    rates = EXCHANGE.load()
    set_aside_file = ITEM_VALUES.parent / SET_ASIDE_NAME
    not_convertible: dict[tuple[str, str], list[str]] = defaultdict(list)
    for set_aside_row in (read_table(set_aside_file) if set_aside_file.is_file() else ()):
        not_convertible[(set_aside_row["company_number"], set_aside_row["fiscal_year_end"])].append(f"{set_aside_row['item']}: {set_aside_row['value']} {set_aside_row['unit']}")
    counts_of_rows = defaultdict(int)
    physical = {row["company_number"]: "yes" if int(row["physical_period_ends_not_zero"] or 0) > 0 or int(row["wear_period_ends_not_zero"] or 0) > 0 else "no" for row in read_table(PHYSICAL)}
    filled, rows_written, with_row, in_the_table = defaultdict(int), 0, set(), set()   # with_row: the companies that were handled; in_the_table: those of them with at least one row written
    with open(main_table, "w", encoding="utf-8", newline="") as handle, gzip.open(ITEM_VALUES, "rt", encoding="utf-8", newline="") as source:
        writer = csv.DictWriter(handle, COMPANY_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()

        def write_company(company: str, by_end: dict[str, dict[str, tuple]]) -> None:
            nonlocal rows_written
            about = companies[company]
            for end in sorted(set(by_end) | set(profit.get(company, {}))):
                if (company, end) in left_out:
                    counts_of_rows["fiscal year ends that got no row because stage 6 left them out"] += 1
                    counts_of_rows["of those, fiscal year ends with a profit in the profit table"] += end in profit.get(company, {})
                    continue
                items_of_the_row, placed = by_end.get(end, {}), {}
                if (company, end) in placements:
                    tie, chosen_items, report, date_filed, folder = placements[(company, end)]
                    placed, verdict, dashes_of_the_row = values_and_dashes_for_the_row(tie, chosen_items, items_of_the_row, profit.get(company, {}).get(end), end, report, date_filed, folder)
                    dash_rows.extend({"company_number": company, "side": about["side"], "table": main_table.name, "fiscal_year_end_or_year": end, "column_or_item": f"{dash['column']} ({dash['item']})", "reading": folder, "report": report,
                                      "year_of_the_column_read": dash["year_of_the_column_read"], "how_the_number_is_printed": dash["how_the_number_is_printed"], "verdict": dash["verdict"],
                                      "taken_as_zero": "yes" if dash["verdict"] == DASH_CONFIRMED else "no", "the_sum_that_decided": dash["the_sum_that_decided"], "row_as_kept": dash["row_as_kept"]} for dash in dashes_of_the_row)
                    placed_counts[f"{folder} | {verdict.split(':')[0]}"] += 1
                    for column in placed:
                        placed_counts[f"{folder} | values placed | {column}"] += 1
                    items_of_the_row = {**items_of_the_row, **placed}
                if (company, end) in lines_values:   # C19 (entry 493): only beside the row's own report
                    items_of_the_row, outcome = with_lines_value(items_of_the_row, lines_values[(company, end)], row_source(profit.get(company, {}).get(end), items_of_the_row)["report"])
                    lines_counts[outcome or "rows of the table without a value"] += 1
                row = company_row(profit.get(company, {}).get(end), items_of_the_row)
                row.update(row_source(profit.get(company, {}).get(end), items_of_the_row))
                row.update(dollar_and_flag_columns(profit.get(company, {}).get(end), items_of_the_row, end, rates, not_convertible.get((company, end), ()), row))
                row["values_read_from_report_text"] = " ".join(sorted(placed))
                for flag in FLAG_COLUMNS:
                    counts_of_rows[f"rows with a flag in {flag}"] += row[flag] != ""
                row["reports_of_the_values"] = reports_of_the_values(profit.get(company, {}).get(end), items_of_the_row)
                counts_of_rows["rows whose values name more than one report (column reports_of_the_values)"] += row["reports_of_the_values"] != ""
                row["C19_how"] = items_of_the_row["C19"][2] if "C19" in items_of_the_row else ""
                row["current_section_tagged_in_the_report"] = section_of_the_row(company, row["report"], by_end.get(end, {}), sections)   # the sections of stage 6's reports, not of a report read from text
                counts_of_rows[f"rows by the current section tagged in their report | {row['current_section_tagged_in_the_report'] or '(no report of stage 6 named)'}"] += 1
                row["year_of_accrual"], row["days_in_the_year_of_accrual"] = PERIODS.year_of_accrual(row["period_start"], end) if row["period_start"] else ("", "")
                row["fiscal_year_before"], row["days_between_the_fiscal_year_before_and_this_period"], row["days_shared_with_another_period"] = relations.get((company, end), ("", "", ""))
                counts_of_rows["rows with a period (a first day and a last day)"] += row["period_start"] != ""
                counts_of_rows["rows with a fiscal year before"] += row["fiscal_year_before"] != ""
                counts_of_rows["rows whose period shares days with another listed period of the company"] += row["days_shared_with_another_period"] not in ("", "0")
                counts_of_rows["rows whose profit was read from another annual report than the items"] += "the profit was read from another annual report" in row["notes"]
                counts_of_rows["rows whose items were read from more than one annual report"] += "annual reports" in row["notes"] and "the items were read from" in row["notes"]
                counts_of_rows["rows with an item read from another filing that states the same values as the row's report"] += "read from another filing that states the same values" in row["notes"]
                counts_of_rows["rows in which a year fact begins on another day than the profit's period"] += "begins on another day" in row["notes"]
                row.update(company_number=company, side=about["side"], home_economy=about["home_economy"], tier=about["tier"], kind=about["kind"], industry_division=about["industry_division"], fiscal_year_end=end,
                           shows_physical_assets_in_any_filing=physical.get(company, "no tagged facts"))
                writer.writerow(row)
                rows_written += 1
                in_the_table.add(company)
                for column in ("C01_net_income", "C02_total_assets", "C03_equity", "C04_cash_from_operations", "C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C11_revenue", "C12_physical_assets",
                               "H03_total_liabilities", "C17_current_liabilities", "C18_noncurrent_liabilities", "B04_liabilities_due_on_demand_or_within_a_year_approximated", "B05_liabilities_due_after_a_year_approximated_as_total_less_b04",
                               "C19_current_liabilities_from_the_lines_of_the_balance_sheet", "C19_current_liabilities_from_the_lines_of_the_balance_sheet_usd",
                               "C01_net_income_usd", "C02_total_assets_usd", "H03_total_liabilities_usd") + BUILT[:4] + BUILT[6:7] + BUILT[8:]:
                    filled[column] += row[column] != ""
            with_row.add(company)

        for company, group in itertools.groupby(csv.DictReader(source, delimiter="\t"), key=lambda row: row["company_number"]):
            by_end: dict[str, dict[str, tuple]] = defaultdict(dict)
            for row in group:
                by_end[row["fiscal_year_end"]][row["item"]] = (float(row["value"]), row["unit"], row["method"], row["note"], row["report"], row["period_start"], row["date_filed"])
            if company in companies:
                write_company(company, by_end)
        for company in sorted(set(profit) - with_row, key=int):
            write_company(company, {})
    wanted = {company for company, about in companies.items() if about["data_path"] == "report text"}
    corrections = list(read_table(CORRECTIONS)) if CORRECTIONS.is_file() else []
    values = text_values(TEXT_RUN, wanted, corrections)
    corrected_values = sum(1 for row in values if row["note"].startswith(CORRECTED_NOTE))
    not_applied = [f"{c['company_number']} {c['item']} {c['year']} {c['period_end']}" for c in corrections
                   if not any(row["company_number"] == c["company_number"] and row["item"] == c["item"] and row["year"] == c["year"] and row["period_end"] == c["period_end"] and row["note"].startswith(CORRECTED_NOTE) for row in values)]
    read_again_counts: dict[str, int] = {}
    read_again_inputs = [LIABILITIES_READ_AGAIN / "chosen values.tsv", LIABILITIES_READ_AGAIN / "reports read.tsv"]
    if all(path.is_file() for path in read_again_inputs):   # the liabilities read again on 2026-12-01 (entry 477)
        with open(read_again_inputs[0], encoding="utf-8", newline="") as handle:
            chosen = [row for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\") if row["cik"] in wanted]
        reports_again = {row["cik"]: row["address"].rsplit("/", 1)[-1].removesuffix(".txt") for row in read_table(read_again_inputs[1]) if row["outcome"] == "read"}
        read_again, read_again_counts, read_again_dashes = values_read_again(chosen, reports_again, values)
        values = values + read_again
        dash_rows.extend({"company_number": dash["company_number"], "side": companies[dash["company_number"]]["side"], "table": text_long.name, "fiscal_year_end_or_year": dash["year"], "column_or_item": dash["item"],
                          "reading": LIABILITIES_READ_AGAIN.name, "report": dash["report"], "year_of_the_column_read": dash["year_of_the_column_read"], "how_the_number_is_printed": dash["how_the_number_is_printed"],
                          "verdict": dash["verdict"], "taken_as_zero": "yes" if dash["verdict"] == DASH_CONFIRMED else "no", "the_sum_that_decided": dash["the_sum_that_decided"], "row_as_kept": dash["row_as_kept"]} for dash in read_again_dashes)
    # Since 2026-12-01 at 17:35 (entry 484): the scales of the table that `find_scales_in_report_text.py` writes from the texts on disk, in the rows of the texts; then only E4 of scales_from_other_rows. Its E1 and E2
    # compared the reader's positions (counted anew in each document of a report) with the rows of the texts (counted on through the documents), which agree only in a report's first document.
    scale_counts: Counter = Counter()
    if SCALES_TABLE.is_file():
        values, scale_counts = scales_from_the_texts(values, list(read_table(SCALES_TABLE)))
    values, balance_counts = scales_from_other_rows(values, [], [])
    # The zeros of the text run that a report prints as a dash (entries 567 and 568): judged after the scales, because the sums use the levels in units.
    rows_wanted: dict[str, set[int]] = defaultdict(set)
    for row in values:
        if row["number"] == 0 and row.get("row") is not None and not row["source"].startswith(READ_AGAIN_SOURCE):
            rows_wanted[row["company_number"]].add(row["row"])
    zeros_of_the_text_run = sum(1 for row in values if row["number"] == 0 and not row["source"].startswith(READ_AGAIN_SOURCE))
    values, text_run_dash_rows = text_run_dashes(values, rows_of_the_texts(TEXTS_OF_THE_RUN, rows_wanted))
    dash_rows.extend({"company_number": dash["company_number"], "side": companies[dash["company_number"]]["side"], "table": text_long.name, "fiscal_year_end_or_year": dash["year"], "column_or_item": dash["item"],
                      "reading": dash["source"], "report": dash["where"], "year_of_the_column_read": dash["year"], "how_the_number_is_printed": dash["how_the_number_is_printed"],
                      "verdict": dash["verdict"], "taken_as_zero": "yes" if dash["verdict"] == DASH_CONFIRMED else "no", "the_sum_that_decided": dash["the_sum_that_decided"], "row_as_kept": dash["row_as_kept"]} for dash in text_run_dash_rows)
    scale_counts.update({label.replace("values without a scale of their own | ", "after the table | "): count for label, count in balance_counts.items()})
    with open(text_long, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["company_number", "side", "home_economy", "kind", "item", "source", "number_with_its_sign", "scale", "value_in_units", "currency", "period_end", "year", "months", "note"])
        for row in values:
            about = companies[row["company_number"]]
            writer.writerow([row["company_number"], about["side"], about["home_economy"], about["kind"], row["item"], row["source"], "" if row["number"] is None else f"{row['number']:.15g}",
                             row["scale"], money(row["value_in_units"]), row["currency"], row["period_end"], row["year"], row["months"], row["note"]])
    by_company_year: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
    twice = 0
    for row in values:  # the accepted values come first: of two values of one item the accepted one is kept
        twice += row["item"] in by_company_year[(row["company_number"], row["year"])]
        by_company_year[(row["company_number"], row["year"])].setdefault(row["item"], row)
    text_filled = defaultdict(int)
    with open(text_wide, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, TEXT_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for (company, year), items in sorted(by_company_year.items(), key=lambda item: (int(item[0][0]), item[0][1])):
            about, row = companies[company], text_row(items)
            row.update(company_number=company, side=about["side"], home_economy=about["home_economy"], tier=about["tier"], kind=about["kind"], year_as_named_in_the_text_run=year)
            writer.writerow(row)
            for column in ("C01_net_income", "C02_total_assets", "C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets", "year_of_accrual", "H03_total_liabilities_calculated_as_total_assets_less_equity", "levels_with_the_scale_of_another_row") + TEXT_LIABILITY_COLUMNS[:4]:
                text_filled[column] += row[column] != ""
    dash_rows.sort(key=lambda row: (row["table"], int(row["company_number"]), row["fiscal_year_end_or_year"], row["column_or_item"]))
    with open(dash_table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, DASH_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(dash_rows)
    dash_counts = Counter(f"{row['table']} | {row['verdict']}" for row in dash_rows)
    dash_counts.update(f"{row['table']} | printed as | {row['how_the_number_is_printed']}" for row in dash_rows)
    dash_counts.update(f"{row['table']} | all zeros read from a dash" for row in dash_rows)
    dash_counts[f"{text_long.name} | zeros of the text run (answered by an agent or accepted by the two program readers) | all"] = zeros_of_the_text_run
    dash_counts[f"{text_long.name} | zeros of the text run (answered by an agent or accepted by the two program readers) | printed with a digit: a stated zero"] = zeros_of_the_text_run - len(text_run_dash_rows)
    record = {"what": "company measures; see the program's text", "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "code_sha256": sha256_of(Path(__file__)), "exchange_rate_files": rates["files"], "covered companies": len(companies), "rows of the table by fiscal year": rows_written,
              "companies in the table by fiscal year": len(in_the_table), "covered companies whose fiscal year ends were all left out by stage 6 (no row)": len(with_row - in_the_table), "rows with a value, by column": dict(filled), "rows by what their period and report are": dict(counts_of_rows), "companies whose data path is the report text": len(wanted), "values of the text run for them": len(values),
              "items with an accepted value and an agent's answer (the accepted one is used)": twice, "rows of the table from report text": len(by_company_year), "companies in the table from report text": len({company for company, _year in by_company_year}),
              "rows from report text with a value, by column": dict(text_filled), "corrections in the table of corrections": len(corrections), "values written with a corrected number": corrected_values,
              "corrections that found no value to correct (the company is not covered, or the run holds another number)": not_applied,
              "liabilities read again on 2026-12-01 (entry 477)": read_again_counts, "scales from other rows of the same report (entry 479)": dict(scale_counts),
              "values read from report text for rows of the company table (entry 484)": dict(placed_counts), "readings for the company table": readings_read,
              "current liabilities from the lines of the balance sheet, C19 (entry 493)": dict(lines_counts),
              "zeros read from a dash in report text, by table and verdict, both sides together (entry 564)": dict(sorted(dash_counts.items())),
              "inputs": [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for path in (COVERAGE, COMPANIES, PROFIT_TABLE, ITEM_VALUES, PHYSICAL) + ((outcomes_file,) if outcomes_file.is_file() else ()) + ((set_aside_file,) if set_aside_file.is_file() else ()) + ((CORRECTIONS,) if CORRECTIONS.is_file() else ())
                         + ((sections_file,) if sections_file.is_file() else ()) + (tuple(read_again_inputs) if read_again_counts else ()) + ((SCALES_TABLE,) if SCALES_TABLE.is_file() else ()) + ((LINES_TABLE,) if LINES_TABLE.is_file() else ())]}
    (OUT / "record of the company tables.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"companies | covered {len(companies)} | in the table by fiscal year {len(in_the_table)} | rows {rows_written} | whose data path is the report text {len(wanted)} | in the table from report text {record['companies in the table from report text']} | rows {len(by_company_year)}")
    for label, count in read_again_counts.items():
        print(f"liabilities read again on 2026-12-01 | {label} | {count}")
    for label, count in sorted(scale_counts.items()):
        print(f"scales from other rows of the same report | {label} | {count}")
    for label, count in sorted(placed_counts.items()):
        print(f"values read from report text for the company table | {label} | {count}")
    for label, count in sorted(lines_counts.items()):
        print(f"current liabilities from the lines of the balance sheet (C19) | {label} | {count}")
    for label, count in sorted(dash_counts.items()):
        print(f"zeros read from a dash in report text, both sides together | {label} | {count}")
    print(f"companies | covered, in neither table | {len(set(companies) - in_the_table - {company for company, _year in by_company_year})} | of them, companies whose fiscal year ends were all left out by stage 6 | {len(with_row - in_the_table)}")
    for column, count in filled.items():
        print(f"fiscal years with a value | {column} | {count}")
    for label, count in counts_of_rows.items():
        print(f"fiscal years | {label} | {count}")
    for column, count in text_filled.items():
        print(f"rows from report text with a value | {column} | {count}")
    print(f"report text | values {len(values)} | items with an accepted value and an agent's answer {twice}")
    print(f"report text | corrections in the table of corrections {len(corrections)} | values written with a corrected number {corrected_values} | corrections that found no value to correct {len(not_applied)}" + (f" | {'; '.join(not_applied)}" if not_applied else ""))
    return 0


# ---------------------------------------------------------------- prices

def month_index(month: str) -> int:
    """'2010-03' (or a date that starts so) as a count of months. Pure."""
    return int(month[:4]) * 12 + int(month[5:7]) - 1


def month_of(index: int) -> str:
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def stated_number(text: str | None) -> float | None:
    """The number of a cell of a price file; None for an empty cell. Pure. (Added 2026-12-02 by Claude Fable 5.2 at the student's ruling of 16:37:43, decision record, entry 533: a zero stands only where a source
    states it. Until then an empty dividend cell was read as 0 and an empty split factor as 1; in the price files on disk on 2026-12-02 no such cell was empty, so no value of the price table came from that rule.)"""
    return None if text is None or text.strip() == "" else float(text)


def monthly_prices(path: Path, provider: str) -> dict[int, dict]:
    """{month index: date, close (as traded), adjusted, dividend, split} for the last row of each calendar month of a price file; split is None for Alpha Vantage, whose monthly file has no split factor.
    A dividend or a split factor whose cell is empty is None (see stated_number): it is not stated, which is not the same as a dividend of 0 or a factor of 1."""
    if path.stat().st_size > 5_000_000:
        raise ValueError(f"{path.name} is larger than 5 MB")
    months: dict[int, dict] = {}
    for row in read_table(path, ","):
        try:
            if provider == "Tiingo":
                entry = {"date": row["date"][:10], "close": float(row["close"]), "adjusted": float(row["adjClose"]), "dividend": stated_number(row["divCash"]), "split": stated_number(row["splitFactor"])}
            else:
                entry = {"date": row["timestamp"][:10], "close": float(row["close"]), "adjusted": float(row["adjusted close"]), "dividend": stated_number(row["dividend amount"]), "split": None}
            index = month_index(entry["date"])
        except (KeyError, ValueError, TypeError):
            continue
        if index not in months or entry["date"] > months[index]["date"]:
            months[index] = entry
    return months


def split_test(months: dict[int, dict]) -> tuple[int, int]:
    """(months that agree, months that disagree) with: adjusted price ratio = price ratio x split factor, over the months with a stated dividend of 0 whose month before is in the file. Pure.
    A month whose dividend or split factor is not stated is not tested."""
    agree = disagree = 0
    for index, now in months.items():
        before = months.get(index - 1)
        if before is None or now["split"] is None or now["dividend"] is None or now["dividend"] != 0 or min(before["close"], before["adjusted"], now["close"], now["adjusted"]) <= 0:
            continue
        if abs((now["adjusted"] / before["adjusted"]) / (now["close"] * now["split"] / before["close"]) - 1) <= 1e-6:
            agree += 1
        else:
            disagree += 1
    return agree, disagree


def price_changes(months: dict[int, dict], start: int, holding: int, with_split: bool) -> tuple[float | None, float | None]:
    """(P01, P02) of the holding period of `holding` months that starts at the end of month `start`. Pure.
    P02 needs both month-ends; P01 needs every month-end in between as well (for the split factors) and is built only with `with_split`."""
    first, last = months.get(start), months.get(start + holding)
    if first is None or last is None:
        return None, None
    with_dividends = last["adjusted"] / first["adjusted"] - 1 if first["adjusted"] > 0 else None
    factor = 1.0 if with_split and first["close"] > 0 else None
    for index in range(start + 1, start + holding + 1):
        if factor is None:
            break
        factor = None if index not in months or months[index]["split"] is None else factor * months[index]["split"]
    return (None if factor is None else last["close"] * factor / first["close"] - 1), with_dividends


def inside(date: str, first: str, last: str, margin_days: int = 31) -> bool:
    """Whether a date lies inside the trading dates of the key, with a margin; an empty trading date sets no bound. Pure."""
    day = dt.date.fromisoformat(date)
    return (not first or day >= dt.date.fromisoformat(first) - dt.timedelta(days=margin_days)) and (not last or day <= dt.date.fromisoformat(last) + dt.timedelta(days=margin_days))


def pair_overlap(first_date: str, last_date: str, key_spans: list[tuple[str, str]]) -> str:
    """Whether the dates of a price file can be those of a company under a symbol, by ALL of the company's rows of the key for that symbol (a company can have two: an ended one with trading dates and a current one without). Pure.
    'yes' if the file shares a day with a row that has a trading date; else 'not checked: the key has no trading date' if one of the rows has none; else 'no'.
    Until 2026-11-27 18:20 only the first row of the key was tested, so company 1413855 (AIFU: an ended row until 2025-05-20 and a current row) got no price row although the file holds its prices from 2025-05 on."""
    dated = [(first, last) for first, last in key_spans if first or last]
    if any((not last or first_date <= last) and (not first or last_date >= first) for first, last in dated):
        return "yes"
    return "not checked: the key has no trading date" if len(dated) < len(key_spans) else "no"


def inside_any(date: str, key_spans: list[tuple[str, str]]) -> bool:
    """Whether a date lies inside the trading dates of one of the rows of the key (see inside; a row without dates sets no bound). Pure."""
    return any(inside(date, first, last) for first, last in key_spans)


OWN_DAYS = 7        # the key's trading dates (from the second provider's list of delisted stocks) and the dates of the same stock's row in the first provider's list may differ by this many days; on 2026-11-30 they were equal in 145 of 145 cases
WITHIN_DAYS = 31    # slack at each end when a file's dates are asked to lie within the trading dates: a month-end row of prices can lie this far from a first or a last trading date
OWN_NOT_CHECKED = "not checked: the key has no trading date"
OWN_BY_THE_LIST = "yes: the provider's newest row for the symbol has the key's trading dates"
OWN_BY_THE_DATES = "yes: the file lies within the key's trading dates"
NOT_OWN_BY_THE_LIST = "no: the provider's newest row for the symbol is another holder's"
NOT_OWN_BY_THE_DATES = "no: the file does not lie within the key's trading dates"
NOT_OWN = (NOT_OWN_BY_THE_LIST, NOT_OWN_BY_THE_DATES)   # the verdicts of own_file that give no row; the verdict "not checked" also begins with the letters n and o, so a verdict is never tested by how it begins


def rows_of_the_provider_list(path: Path) -> dict[str, list[tuple[str, str, str, str]]]:
    """{symbol: [(first date, last date, kind, currency)]} for every row of the first provider's list of symbols that has both dates: one row for every security that has used the symbol, of any kind (stock, fund) and currency.
    Bounds: about 110,000 rows of four short texts, read once."""
    found: dict[str, list[tuple[str, str, str, str]]] = defaultdict(list)
    for row in read_table(path, ","):
        if row.get("startDate") and row.get("endDate"):
            found[row["ticker"].upper()].append((row["startDate"], row["endDate"], row.get("assetType") or "", row.get("priceCurrency") or ""))
    return found


def answered_row(rows: list[tuple]) -> tuple | None:
    """The row of the provider's list that the first provider answers a symbol with: the one with the latest last date (of two with the same last date, the one that began later); None for no row. Pure.
    Seen on 2026-11-30: all 498 price files of that provider that hold prices fit this row by their first and their last date, 33 of them for a symbol with two or more rows."""
    return max(rows, key=lambda row: (row[1], row[0])) if rows else None


def days_apart(first: str, second: str) -> int:
    """Days between two dates of the form 2018-06-08, without a sign. Pure."""
    return abs((dt.date.fromisoformat(second) - dt.date.fromisoformat(first)).days)


def own_file(provider: str, first_date: str, last_date: str, key_spans: list[tuple[str, str]], list_rows: list[tuple]) -> str:
    """Whether a price file is the company's own under a symbol, by ALL of the company's rows of the key for that symbol. Pure. The student's rule of 2026-11-30 (decision record, entry 446): only a company's own row counts.
    provider: the folder of the file. first_date, last_date: of the file's rows of prices. key_spans: (first trading date, last trading date) of each row of the key. list_rows: the rows of the first provider's list for the symbol (rows_of_the_provider_list).
    OWN_NOT_CHECKED if one of the rows of the key lacks a trading date: a current symbol of the SEC's list sets no bound.
    Otherwise, at Tiingo and for a symbol that its list holds: OWN_BY_THE_LIST if the answered row has the two trading dates of one of the rows of the key, to OWN_DAYS days; else NOT_OWN_BY_THE_LIST.
    At another provider, or for a symbol that the list does not hold: OWN_BY_THE_DATES if the file begins no more than WITHIN_DAYS days before the first trading date of one of the rows of the key and ends no more than WITHIN_DAYS days after its last trading date; else NOT_OWN_BY_THE_DATES."""
    if any(not first or not last for first, last in key_spans):
        return OWN_NOT_CHECKED
    answered = answered_row(list_rows) if provider == "Tiingo" else None
    if answered is not None:
        return OWN_BY_THE_LIST if any(days_apart(first, answered[0]) <= OWN_DAYS and days_apart(last, answered[1]) <= OWN_DAYS for first, last in key_spans) else NOT_OWN_BY_THE_LIST
    within = lambda first, last: (dt.date.fromisoformat(first) - dt.date.fromisoformat(first_date)).days <= WITHIN_DAYS and (dt.date.fromisoformat(last_date) - dt.date.fromisoformat(last)).days <= WITHIN_DAYS
    return OWN_BY_THE_DATES if any(within(first, last) for first, last in key_spans) else NOT_OWN_BY_THE_DATES


def command_prices(arguments: argparse.Namespace) -> int:
    table_file, files_file = OUT / "month-end prices and price changes.tsv.gz", OUT / "price files by company and symbol.tsv"
    if refuse([table_file, files_file], arguments.overwrite):
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    tool, companies = load("price_collection"), covered_companies()
    on_disk = {symbol: (path, path.parent.name) for symbol, path in tool.files_on_disk().items()}  # the price tool's own choice of the file of a symbol: Tiingo's before Alpha Vantage's, unless Tiingo's holds no row of prices; the folder's name is the provider's
    first_start, last_end = month_index(FIRST_MONTH), month_index(LAST_MONTH)
    listed = rows_of_the_provider_list(tool.PROVIDER_LIST)  # every row of the first provider's list of symbols, of any kind: the price tool itself keeps only one row of a U.S.-dollar stock per symbol
    closing, writer = packed_writer(table_file)
    counts = defaultdict(int)
    pairs, with_rows = set(), set()
    with open(files_file, "w", encoding="utf-8", newline="") as handle:
        files_writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        files_writer.writerow(["company_number", "side", "symbol", "provider", "file", "first_date_in_the_file", "last_date_in_the_file", "key_first_trading_date", "key_last_trading_date", "months_in_the_window", "split_test_months_that_agree",
                               "split_test_months_that_disagree", "P01_written", "file_overlaps_the_key_trading_dates", "the_file_is_the_company_s_own"])
        writer.writerow(["company_number", "side", "symbol", "provider", "month", "date", "price_as_traded", "adjusted_price", "dividend_cash", "split_factor"] + [f"P01_{months}m" for months in HOLDING_MONTHS] + [f"P02_{months}m" for months in HOLDING_MONTHS])
        key_rows: dict[tuple[str, str], list[dict]] = defaultdict(list)  # every row of the key of a pair of covered company and symbol on disk, in the key's order
        for key in read_table(KEY_TABLE):
            company, symbol = key["company_number"], tool.safe(key["symbol"]).upper()
            if company in companies and symbol in on_disk:
                key_rows[(company, symbol)].append(key)
        for (company, symbol), rows_of_the_key in key_rows.items():
            key = rows_of_the_key[0]
            key_spans = [((row.get("first_trading_date") or "").strip(), (row.get("last_trading_date") or "").strip()) for row in rows_of_the_key]
            pairs.add((company, symbol))
            path, provider = on_disk[symbol]
            months = monthly_prices(path, provider)
            if not months:
                counts["files without a row of prices"] += 1
                continue
            agree, disagree = split_test(months)
            with_split = provider == "Tiingo" and disagree == 0
            first_date, last_date = months[min(months)]["date"], months[max(months)]["date"]
            first_key, last_key = ("; ".join(first or "no date" for first, _last in key_spans), "; ".join(last or "no date" for _first, last in key_spans)) if len(key_spans) > 1 else key_spans[0]  # a pair with two rows of the key shows both, in the key's order
            overlap = pair_overlap(first_date, last_date, key_spans)
            own = own_file(provider, first_date, last_date, key_spans, listed.get(key["symbol"].upper(), []))
            written = 0
            for start in (range(first_start, last_end) if overlap != "no" and own not in NOT_OWN else ()):  # no row from a file whose dates do not overlap the key's trading dates, and none from a file that is not the company's own: both hold another holder of the symbol
                now = months.get(start)
                if now is None or not inside_any(now["date"], key_spans):
                    continue
                first_set, second_set = [], []
                for holding in HOLDING_MONTHS:
                    end = months.get(start + holding)
                    usable = start + holding <= last_end and end is not None and inside_any(end["date"], key_spans)
                    without, with_dividends = price_changes(months, start, holding, with_split) if usable else (None, None)
                    first_set.append(share(without))
                    second_set.append(share(with_dividends))
                writer.writerow([company, companies[company]["side"], key["symbol"], provider, month_of(start), now["date"], f"{now['close']:.6f}", f"{now['adjusted']:.6f}", "" if now["dividend"] is None else f"{now['dividend']:.6f}", "" if now["split"] is None else f"{now['split']:.6f}"] + first_set + second_set)
                written += 1
            files_writer.writerow([company, companies[company]["side"], key["symbol"], provider, path.name, first_date, last_date, first_key, last_key, written, agree, disagree, "yes" if with_split else "no", overlap, own])
            with_rows.update([company] if written else [])
            counts["company and symbol pairs"] += 1
            counts[f"pairs with a file of {provider}"] += 1
            counts["rows"] += written
            counts["pairs with rows"] += written > 0
            counts["pairs with P01 written"] += with_split
            counts["pairs whose Tiingo file fails the split test in a month"] += provider == "Tiingo" and disagree > 0
            counts["split test: months that agree"] += agree
            counts["split test: months that disagree"] += disagree
            counts["pairs whose file does not overlap the key's trading dates"] += overlap == "no"
            counts["pairs whose file is not the company's own (no row)"] += own in NOT_OWN
            counts["of them: pairs whose file shares a day with the key's trading dates (they had rows until the rule of 2026-11-30)"] += own in NOT_OWN and overlap != "no"
            counts["pairs not checked because the key has no trading date (current symbols)"] += own == OWN_NOT_CHECKED
    for handle in closing:
        handle.close()
    counts["covered companies with a price file under one of their symbols (the file may hold another holder's prices)"] = len({company for company, _symbol in pairs})
    counts["covered companies with a row in the price table"] = len(with_rows)
    (OUT / "record of the price tables.json").write_text(json.dumps({"what": "month-end prices and price changes; see the program's text", "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "code_sha256": sha256_of(Path(__file__)), "price files on disk": len(on_disk),
                                                                     "rule on whose prices a file holds": "only a company's own row counts (function own_file; decision record, entry 446)",
                                                                     "inputs": [{"file": str(path.relative_to(PROJECT)), "sha256": sha256_of(path)} for path in (tool.PROVIDER_LIST, KEY_TABLE)], "counts": dict(counts)}, indent=1), encoding="utf-8")
    print(f"prices | price files on disk {len(on_disk)}")
    for label, count in counts.items():
        print(f"prices | {label} | {count}")
    return 0


# ---------------------------------------------------------------- economies

def economy_of(code: str, two_letters: dict[str, str]) -> str | None:
    """The project's economy code (two letters, XM for the euro area) of an area code of a source, or None for an area the project has no code for. Pure. two_letters: {three-letter code: two-letter code}."""
    code = code.strip().upper()
    if code in ("XM", "EA20", "G163"):  # G163 is the IMF's code of the euro area ("Euro Area (EA)" in its list of areas)
        return "XM"
    if code in ("EL", "UK"):
        return {"EL": "GR", "UK": "GB"}[code]
    return code if len(code) == 2 else two_letters.get(code)


def frequency_of(period: str) -> str:
    return "year" if len(period) == 4 else ("quarter" if "-Q" in period else "month")


def long_values(path: Path, columns: tuple[str, ...]) -> dict[tuple, dict[str, float]]:
    """{the values of `columns`: {period: value}} of a BIS file in the long form (one row per observation, columns TIME_PERIOD and OBS_VALUE)."""
    values: dict[tuple, dict[str, float]] = defaultdict(dict)
    for row in read_table(path, ","):
        if row.get("OBS_VALUE", "") not in ("", "NaN"):
            values[tuple(row.get(column, "") for column in columns)][row["TIME_PERIOD"]] = float(row["OBS_VALUE"])
    return values


def bea_quarterly_values(path: Path, codes: set[str]) -> dict[str, dict[str, float]]:
    """{series code: {'YYYY-Qn': value}} from the BEA's quarterly flat file (lines code,1947Q1,"244,142")."""
    values: dict[str, dict[str, float]] = {code: {} for code in codes}
    with open(path, encoding="utf-8", newline="") as handle:
        for number, cells in enumerate(csv.reader(handle)):
            if number > MAX_ROWS:
                raise ValueError("the file has more rows than MAX_ROWS")
            if len(cells) == 3 and cells[0] in values and len(cells[1]) == 6 and cells[1][4] == "Q":
                values[cells[0]][f"{cells[1][:4]}-Q{cells[1][5]}"] = float(cells[2].replace(",", ""))
    return values


def quarterly_mean(monthly: dict[str, float]) -> dict[str, float]:
    """{'YYYY-Qn': mean of the three months} for the quarters whose three months all have a value. Pure."""
    result = {}
    for year in sorted({period[:4] for period in monthly}):
        for quarter in range(1, 5):
            months = [monthly.get(f"{year}-{month:02d}") for month in range(3 * quarter - 2, 3 * quarter + 1)]
            if all(value is not None for value in months):
                result[f"{year}-Q{quarter}"] = sum(months) / 3
    return result


def made_real(nominal: dict[str, float], index: dict[str, float]) -> dict[str, float]:
    """{period: nominal x 100 / price index} for the periods with both. Pure."""
    return {period: value * 100 / index[period] for period, value in nominal.items() if index.get(period)}


def actual_only(values: dict[str, float], latest_actual: str) -> dict[str, float]:
    """The values of the periods up to `latest_actual` (text of the same form as the periods); nothing if no latest actual period is stated. Pure.
    For the World Economic Outlook, whose series run on into projections: a projection must not stand in the table as a value."""
    return {period: value for period, value in values.items() if latest_actual and period <= latest_actual}


def plain_period(period: str) -> str:
    """A month as the IMF writes it (2010-M01) in the form of the other sources (2010-01); every other period unchanged. Pure."""
    return period.replace("-M", "-") if len(period) == 8 and period[4:6] == "-M" else period


def first_year_in(text: str | None) -> str:
    """The first run of four digits in a text: '2025' gives '2025', 'FY2024/25' gives '2024'; '' if there is none. Pure.
    The World Economic Outlook writes the latest actual year of an economy that reports by fiscal year as FY2024/25 (29 areas in the file of 2026-11-30, among them India, Singapore, Hong Kong, Thailand and South Africa).
    Under which calendar year the file stores such a fiscal year differs by economy, so the first of the two years is taken: no projection can then pass as an actual value, at the price of one actual year for some economies.
    (The first build of 2026-11-30 took the first four characters, 'FY20', and so kept every year of these economies, projections included; `Checks/check_measure_tables.py`, check K11, found it.)"""
    found = re.search(r"\d{4}", text or "")
    return found.group(0) if found else ""


def imf_latest_actual_years(path: Path) -> dict[str, str]:
    """{area code: the year that a World Economic Outlook file of the IMF's interface names as the area's latest actual annual data (see first_year_in)}, read from the group lines of the file."""
    data = path.read_bytes()
    if len(data) > 200_000_000 or b"<!DOCTYPE" in data or b"<!ENTITY" in data:  # as the reader of `economy_files.py`: a file that declares a document type or entities is not parsed
        raise ValueError("the file is too large or declares a document type or entities; not read")
    found = {}
    for element in ElementTree.fromstring(data).iter():
        if element.tag.rsplit("}", 1)[-1] == "Group" and element.get("COUNTRY") and first_year_in(element.get("LATEST_ACTUAL_ANNUAL_DATA")):
            found[element.get("COUNTRY")] = first_year_in(element.get("LATEST_ACTUAL_ANNUAL_DATA"))
    return found


IMF_DEBT_SERIES = {"F3T4_PS_POGDP_PT": ("E02", "debt securities and loans of the private sector, percent of GDP (IMF Global Debt Database; the register's PVD_LS)"),
                   "F3T4_S14_POGDP_PT": ("S", "debt securities and loans of households, percent of GDP (IMF Global Debt Database)"),
                   "F3T4_S11_POGDP_PT": ("S", "debt securities and loans of non-financial corporations, percent of GDP (IMF Global Debt Database)")}
IMF_QUARTERLY_SERIES = {"B1GQ": ("E05", "whole GDP at constant prices in the currency of the economy (NOT private GDP: what stands for it outside the United States is not ruled)"),
                        "P3_S14": ("S", "final consumption of households at constant prices in the currency of the economy"),
                        "P3_S1M": ("S", "final consumption of households and non-profit institutions serving them, at constant prices in the currency of the economy"),
                        "P3_PS": ("S", "final consumption of the private sector at constant prices in the currency of the economy")}
IMF_LABOR_SERIES = {("U", "PT"): ("unemployment rate", "percent"), ("WR", "IX"): ("wage rate, index", "index")}


def imf_series(folder: Path, files):
    """Yields the series of the IMF's own interface that are on disk, in the form of `economy_series`. A series without a value (the interface lists some, as for Hong Kong's quarterly accounts) yields nothing."""
    for path in sorted(folder.glob("WEO general government gross debt as a share of GDP_ all areas_ by the year (*.xml")):
        actual = imf_latest_actual_years(path)
        for series in files.sdmx_series(path):
            area = series["dimensions"].get("COUNTRY", "")
            yield ("E01", "general government gross debt, percent of GDP (IMF World Economic Outlook; years after the economy's latest actual year in the file are projections and are left out)", "IMF", "percent of GDP", path.name, area, "GGXWDG_NGDP",
                   actual_only(series["values"], actual.get(area, "")))
    for path in sorted(folder.glob("Global Debt Database_ all series_ all areas_ by the year (*.xml")):
        for series in files.sdmx_series(path):
            indicator = series["dimensions"].get("INDICATOR", "")
            if indicator in IMF_DEBT_SERIES:
                yield (*IMF_DEBT_SERIES[indicator], "IMF", "percent of GDP", path.name, series["dimensions"].get("COUNTRY", ""), indicator, series["values"])
    for pattern in ("quarterly accounts_ all areas_ GDP and household consumption (*.xml", "quarterly accounts_ all areas_ private consumption and compensation of employees (*.xml"):
        for path in sorted(folder.glob(pattern)):
            for series in files.sdmx_series(path):
                about = series["dimensions"]
                if about.get("PRICE_TYPE") == "Q" and about.get("TYPE_OF_TRANSFORMATION") == "XDC" and about.get("INDICATOR") in IMF_QUARTERLY_SERIES and series["values"]:
                    measure, what = IMF_QUARTERLY_SERIES[about["INDICATOR"]]
                    adjusted = "seasonally adjusted" if about.get("S_ADJUSTMENT") == "SA" else "not seasonally adjusted"
                    yield (measure, f"{what}, {adjusted} (IMF national economic accounts by the quarter)", "IMF", "the currency of the economy", path.name, about.get("COUNTRY", ""), f"{about['INDICATOR']}.Q.{about.get('S_ADJUSTMENT', '')}.XDC", series["values"])
    for path in sorted(folder.glob("labor statistics_ wage rates and unemployment rate_ all areas from 2009 (*.xml")):
        for series in files.sdmx_series(path):
            about = series["dimensions"]
            kind = IMF_LABOR_SERIES.get((about.get("INDICATOR"), about.get("TYPE_OF_TRANSFORMATION")))
            if kind and series["values"]:
                yield ("S", f"{kind[0]} (IMF labor statistics)", "IMF", kind[1], path.name, about.get("COUNTRY", ""), f"{about['INDICATOR']}.{about['TYPE_OF_TRANSFORMATION']}.{about.get('FREQUENCY', '')}", {plain_period(period): value for period, value in series["values"].items()})


def economy_series(downloads: Path):
    """Yields (measure, what it is, source, unit, file name, area code of the source, series, {period: value}) for every series of the table, file by file."""
    files = load("economy_files")
    bis, bea, bank, pages = downloads / "BIS", downloads / "BEA", downloads / "World Bank", downloads / "DBnomics"
    yield from imf_series(downloads / "IMF", files)
    for measure, what, name in (("E01", "credit to general government, percent of GDP (nominal value, adjusted for breaks)", "total credit_ general government nominal_ all countries.csv"),
                                ("E02", "credit to the private non-financial sector, percent of GDP (market value, adjusted for breaks)", "total credit_ private non-financial_ all countries.csv")):
        for area, values in files.bis_values(bis / name, "BORROWERS_CTY").items():
            yield measure, what, "BIS", "percent of GDP", name, area, f"total credit, {area}", values
    name = "data FS.AST.PRVT.GD.ZS 1990-2025.json"
    for area, values in files.world_bank_values(bank / name).items():
        yield "E02", "domestic credit to the private sector, percent of GDP", "World Bank", "percent of GDP", name, area, "FS.AST.PRVT.GD.ZS", values
    # Added 2026-11-30 (decision record, entries 417 and 422): government debt by the quarter from the World Bank's quarterly public sector debt, for economies without the BIS's series.
    # It is written as a supporting series with a source of its own, not as a column of E01: E01 is ruled as the BIS's and the IMF's columns, and whether this becomes a third one is the student's ruling.
    for path in sorted(bank.glob("quarterly public sector debt_ general government gross debt as a share of GDP_ all areas_ by the quarter (*.json")):
        by_area: dict[str, dict[str, float]] = defaultdict(dict)
        for row in files.read_json(path)[1] or []:
            if row.get("value") is not None and row.get("countryiso3code") and len(row.get("date") or "") == 6 and row["date"][4] == "Q":
                by_area[row["countryiso3code"]][f"{row['date'][:4]}-Q{row['date'][5]}"] = float(row["value"])
        for area, values in sorted(by_area.items()):
            yield ("S", "gross debt of general government, percent of GDP, by the quarter (World Bank quarterly public sector debt; not a column of E01 as ruled)", "World Bank, quarterly public sector debt", "percent of GDP", path.name, area,
                   "DP.DOD.DECT.CR.GG.Z1", values)
    with open(bea / "SeriesRegister.txt", encoding="utf-8", newline="") as handle:
        labels = {cells[0]: (cells[1], cells[2], cells[5]) for cells in csv.reader(handle) if len(cells) >= 6}
    by_product = sorted(code for code, (_label, _metric, tables) in labels.items() if "T20806:" in tables)
    by_function = sorted(code for code, (_label, _metric, tables) in labels.items() if "T20506:" in tables and code not in by_product)
    monthly = files.bea_monthly_values(bea / "NipaDataM.txt", {"A067RX", "A229RX", "DPCERG", *by_product, *by_function})
    yield "E03", "real disposable personal income, chained dollars, millions at an annual rate", "BEA", "millions of chained dollars", "NipaDataM.txt", "US", "A067RX", monthly["A067RX"]
    yield "E03", "real disposable personal income per person, chained dollars", "BEA", "chained dollars", "NipaDataM.txt", "US", "A229RX", monthly["A229RX"]
    for kind, codes in (("by major type of product (the BEA's table 2.8.6)", by_product), ("by function (the BEA's table 2.5.6)", by_function)):
        for code in codes:
            yield "E06", f"real consumer spending {kind}: {labels[code][0]} ({labels[code][1]})", "BEA", labels[code][1], "NipaDataM.txt", "US", code, monthly[code]
    quarterly = bea_quarterly_values(bea / "NipaDataQ.txt", {"LB000003", "A195RX", "A191RC", "A191RX", "A822RC", "A822RX"})
    for code, what in (("LB000003", "candidate 1: real final sales to private domestic purchasers"), ("A195RX", "candidate 2: real gross value added of business"), ("A191RC", "candidate 3, part: GDP, current dollars"), ("A191RX", "candidate 3, part: GDP, chained dollars"),
                       ("A822RC", "candidate 3, part: government consumption and investment, current dollars"), ("A822RX", "candidate 3, part: government consumption and investment, chained dollars")):
        yield "E05", f"{what} (millions at an annual rate)", "BEA", "millions of dollars", "NipaDataQ.txt", "US", code, quarterly[code]
    for whole, part, what in (("A191RC", "A822RC", "candidate 3, computed: GDP less government consumption and investment, current dollars"),
                              ("A191RX", "A822RX", "candidate 3, computed: GDP less government consumption and investment, chained dollars (chained dollars do not add up: an approximation)")):
        yield "E05", what, "BEA, computed here", "millions of dollars", "NipaDataQ.txt", "US", f"{whole} - {part}", {period: value - quarterly[part][period] for period, value in quarterly[whole].items() if period in quarterly[part]}
    index = quarterly_mean(monthly["DPCERG"])
    yield "E07", "PCE price index, mean of the three months of the quarter", "BEA, computed here", "index", "NipaDataM.txt", "US", "DPCERG, by the quarter", index
    for path in sorted(pages.glob("series values BLS le LEU*.json")):
        for series in files.dbnomics_series(path):
            yield "E07", "usual weekly earnings as the BLS states them (the name of the series is in the file)", "BLS, as DBnomics holds it", "dollars a week", path.name, "US", series["code"], series["values"]
            yield "E07", "the same earnings made real: nominal x 100 / PCE price index of the quarter", "BLS and BEA, computed here", "dollars a week at the prices of the index's base year", path.name, "US", f"{series['code']} made real with DPCERG", made_real(series["values"], index)
    for measure, what, source, unit, pattern, area_dimension, fixed_area in (
            ("E04", "real gross disposable income of households per person (OECD household dashboard)", "OECD, as DBnomics holds it", "index", "series values OECD household dashboard real gross disposable income per person page *.json", "REF_AREA", ""),
            ("E04", "gross disposable income of households and non-profit institutions serving them, received (Eurostat sector accounts)", "Eurostat, as DBnomics holds it", "see the series code", "series values Eurostat gross disposable income of households and NPISH by the quarter page *.json", "geo", ""),
            ("E04", "gross disposable income of households and non-profit institutions serving them, by the quarter (OECD quarterly accounts by institutional sector; added 2026-11-30, entry 417)", "OECD quarterly sector accounts, as DBnomics holds them", "see the series code",
             "series values OECD quarterly accounts by sector gross disposable income of households and NPISH page *.json", "REF_AREA", ""),
            ("E04", "disposable income per person in China, as the National Bureau of Statistics states it (the name of the series is in the file)", "NBS of China, as DBnomics holds it", "yuan", "series values NBS China disposable income per person by the quarter page *.json", "", "CN"),
            ("E05", "outside the United States: whole GDP, chain-linked volume (NOT private GDP: what stands for it is not ruled)", "OECD, as DBnomics holds it", "index", "series values OECD quarterly accounts GDP chain-linked volume page *.json", "REF_AREA", ""),
            ("E05", "outside the United States: whole real GDP in the currency of the economy (NOT private GDP: what stands for it is not ruled)", "IMF, as DBnomics holds it", "millions of the economy's currency", "series values IMF IFS real GDP by the quarter page *.json", "REF_AREA", ""),
            ("S", "real household consumption per person (OECD household dashboard)", "OECD, as DBnomics holds it", "index", "series values OECD household dashboard real consumption per person page *.json", "REF_AREA", ""),
            ("S", "real household consumption in the currency of the economy", "IMF, as DBnomics holds it", "millions of the economy's currency", "series values IMF IFS real household consumption by the quarter page *.json", "REF_AREA", ""),
            ("S", "average annual wages (OECD)", "OECD, as DBnomics holds it", "see the series code", "series values OECD average annual wages page *.json", "REF_AREA", "")):
        for path in sorted(pages.glob(pattern)):
            for series in files.dbnomics_series(path):
                yield measure, what, source, unit, path.name, fixed_area or series["dimensions"].get(area_dimension, ""), series["code"], series["values"]
    for what, unit, pattern, columns in (("consumer prices, index", "index", "consumer prices by the month index all areas (*.csv", ("REF_AREA", "UNIT_MEASURE")),
                                         ("central bank policy rate, end of the month", "percent a year", "policy rates by the month all areas (*.csv", ("REF_AREA",)),
                                         ("exchange rate, units of the currency for one U.S. dollar, average of the month", "units of the currency for one U.S. dollar", "exchange rates by the month average all areas (*.csv", ("REF_AREA", "CURRENCY", "COLLECTION")),
                                         ("exchange rate, units of the currency for one U.S. dollar, end of the month", "units of the currency for one U.S. dollar", "exchange rates by the month end of month all areas (*.csv", ("REF_AREA", "CURRENCY", "COLLECTION"))):
        for path in sorted(bis.glob(pattern)):
            for key, values in long_values(path, columns).items():
                yield "S", what, "BIS", unit, path.name, key[0], " ".join(key), values


def command_economies(arguments: argparse.Namespace) -> int:
    table_file, summary_file = OUT / "economy measures.tsv", OUT / "economy measures - what is on disk.tsv"
    if refuse([table_file, summary_file], arguments.overwrite):
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    economies = {row["home_economy"] for row in read_table(COVERAGE) if row["covered"] == "yes"}
    two_letters = {about["iso3"]: code for code, about in load("economy_files").world_bank_countries(DOWNLOADS / "World Bank" / "countries.json").items()}
    summary: dict[tuple, list] = {}
    rows = left_out = 0
    with open(table_file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["measure", "what_it_is", "economy", "area_code_of_the_source", "source", "series", "frequency", "period", "value", "unit", "file"])
        for measure, what, source, unit, name, area, series, values in (stored_series() if getattr(arguments, "from_store", False) else economy_series(DOWNLOADS)):
            economy = economy_of(area, two_letters)
            if economy not in economies:
                left_out += 1
                continue
            kept = {period: value for period, value in values.items() if period[:4].isdigit() and int(period[:4]) >= FIRST_ECONOMY_YEAR}
            for period in sorted(kept):
                writer.writerow([measure, what, economy, area, source, series, frequency_of(period), period, f"{kept[period]:.6f}", unit, name])
            rows += len(kept)
            if kept:
                entry = summary.setdefault((measure, source, what, economy), [0, 0, min(kept), max(kept)])
                entry[0], entry[1], entry[2], entry[3] = entry[0] + 1, entry[1] + len(kept), min(entry[2], min(kept)), max(entry[3], max(kept))
    with open(summary_file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["measure", "source", "what_it_is", "economy", "series", "observations", "first_period", "last_period"])
        for (measure, source, what, economy), entry in sorted(summary.items()):
            writer.writerow([measure, source, what, economy] + entry)
    by_measure: dict[tuple, set] = defaultdict(set)
    for (measure, source, _what, economy) in summary:
        by_measure[(measure, source)].add(economy)
    (OUT / "record of the economy tables.json").write_text(json.dumps({"what": "economy measures; see the program's text", "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "code_sha256": sha256_of(Path(__file__)), "covered economies": sorted(economies), "rows": rows,
                                                                       "series of areas that are not covered economies (left out)": left_out, "covered economies with a value, by measure and source": {f"{measure} | {source}": sorted(found) for (measure, source), found in sorted(by_measure.items())}}, indent=1), encoding="utf-8")
    print(f"economies | covered {len(economies)} | rows {rows} | series of areas that are not covered economies, left out {left_out}")
    for (measure, source), found in sorted(by_measure.items()):
        print(f"economies | {measure} | {source} | covered economies with a value {len(found)} | without {' '.join(sorted(economies - found)) or 'none'}")
    return 0


STORE = PROJECT / "Processed data" / "Economy series"
STORE_TABLE = STORE / "extracted series, all areas, from 2000 (packed).tsv.gz"
STORE_COLUMNS = ["measure", "what_it_is", "source", "unit", "file", "area_code_of_the_source", "series", "period", "value"]


def grouped_series(rows):
    """From the rows of the store (one per observation; the observations of a series stand one after another), the series in the form of `economy_series`:
    (measure, what it is, source, unit, file, area, series, {period: value}). Pure for a given sequence of rows."""
    key, values = None, {}
    for row in rows:
        now = tuple(row[name] for name in STORE_COLUMNS[:7])
        if now != key:
            if key is not None:
                yield (*key, values)
            key, values = now, {}
        values[row["period"]] = float(row["value"])
    if key is not None:
        yield (*key, values)


def stored_series():
    """The series of the store on disk, one at a time."""
    with gzip.open(STORE_TABLE, "rt", encoding="utf-8", newline="") as handle:
        yield from grouped_series(csv.DictReader(handle, delimiter="\t"))


def from_the_window(values: dict[str, float]) -> dict[str, float]:
    """The values of the periods from FIRST_ECONOMY_YEAR on, in the order of the periods. Pure."""
    return {period: values[period] for period in sorted(values) if period[:4].isdigit() and int(period[:4]) >= FIRST_ECONOMY_YEAR}


def command_extract(arguments: argparse.Namespace) -> int:
    """Writes the store of extracted economy series (added 2026-11-30 at the student's word "Yes, build it"; decision record, entry 419): every series that `economy_series` reads from the raw files, for ALL areas
    (so that a later change of coverage needs no raw file), from FIRST_ECONOMY_YEAR on, one row per observation, each value written so that it reads back as the same number. A record lists every raw file read, with size and SHA-256.
    Then the store is read again and compared, series by series, with a second reading of the raw files. With the store, `economies --from-store` builds the economy table without the raw files,
    so that a raw file can be retired by the download gate once the student has said yes to the files named. This command deletes nothing."""
    record_file = STORE / "record.json"
    if refuse([STORE_TABLE, record_file], arguments.overwrite):
        return 2
    STORE.mkdir(parents=True, exist_ok=True)
    files, series_written, rows = set(), 0, 0
    with gzip.open(STORE_TABLE, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(STORE_COLUMNS)
        for *about, values in economy_series(DOWNLOADS):
            kept = from_the_window(values)
            if kept:
                files.add(about[4])
                series_written, rows = series_written + 1, rows + len(kept)
                writer.writerows([*about, period, repr(value)] for period, value in kept.items())
    stored, differing = stored_series(), 0
    for *about, values in economy_series(DOWNLOADS):
        kept = from_the_window(values)
        if kept:
            differing += next(stored, None) != (*[str(part) for part in about], kept)
    differing += next(stored, None) is not None
    raw = {}
    for name in sorted(files):
        for folder in sorted(DOWNLOADS.iterdir()):
            if (folder / name).is_file():
                raw[f"{folder.name}/{name}"] = {"bytes": (folder / name).stat().st_size, "sha256": sha256_of(folder / name)}
    record_file.write_text(json.dumps({"what": "extracted economy series, all areas, from the first year below on; see the program's text", "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "code_sha256": sha256_of(Path(__file__)),
                                       "first_year": FIRST_ECONOMY_YEAR, "series": series_written, "rows": rows, "series_that_differ_from_a_second_reading_of_the_raw_files": differing, "raw_files_read": raw}, indent=1), encoding="utf-8")
    print(f"extract | series {series_written} | rows {rows} | raw files read {len(raw)} | their bytes {sum(entry['bytes'] for entry in raw.values())} | bytes of the store {STORE_TABLE.stat().st_size} | series that differ from a second reading of the raw files {differing}")
    return 0 if differing == 0 else 1


def column_name(measure: str, source: str, frequency: str) -> str:
    """The name of a column of a wide table of economy measures: the measure, the source, and what one value covers ("E02 | IMF | by the year"). Pure.
    The student's rule of 2026-11-30 (decision record, entry 415): where a series of one source stands in for a series of another, as the IMF's yearly debt series do for the BIS's quarterly ones,
    the two stay in separate columns, so that an analysis or a model can find out which measure covers a quarter and which a year. So a source keeps its own column, and so does a frequency."""
    return f"{measure} | {source} | by the {frequency}"


def wide_rows(cells: dict[tuple[str, str], dict[str, str]]) -> tuple[list[str], list[list[str]]]:
    """(header, rows) of a wide table from {(economy, period): {column name: value}}: one row per economy and period, one column per name, an empty cell where a column has no value. Pure.
    A value is never moved from one column to another, and an empty cell is never filled."""
    names = sorted({name for values in cells.values() for name in values})
    return ["economy", "period"] + names, [[economy, period] + [cells[(economy, period)].get(name, "") for name in names] for economy, period in sorted(cells)]


def command_columns(arguments: argparse.Namespace) -> int:
    """From the long table of economy measures: (1) the list of its columns, that is every measure, source and frequency with what it is, its unit and the covered economies that have it;
    (2) the two debt measures (E01, E02) in columns, one table for each frequency, so that a yearly series shares neither a column nor a table with a quarterly one."""
    legend_file = OUT / "economy measures - columns (measure, source and frequency).tsv"
    wide_files = {frequency: OUT / f"debt measures in columns, by the {frequency}.tsv" for frequency in ("quarter", "year")}
    if refuse([legend_file, *wide_files.values()], arguments.overwrite):
        return 2
    legend: dict[tuple, list] = {}
    cells: dict[str, dict] = {frequency: defaultdict(dict) for frequency in wide_files}
    collisions = 0
    for row in read_table(OUT / "economy measures.tsv"):
        entry = legend.setdefault((row["measure"], row["source"], row["frequency"], row["what_it_is"], row["unit"]), [set(), set(), row["period"], row["period"], 0])
        entry[0].add(row["economy"])
        entry[1].add((row["economy"], row["series"]))
        entry[2], entry[3], entry[4] = min(entry[2], row["period"]), max(entry[3], row["period"]), entry[4] + 1
        if row["measure"] in ("E01", "E02") and row["frequency"] in cells:
            cell = cells[row["frequency"]][(row["economy"], row["period"])]
            name = column_name(row["measure"], row["source"], row["frequency"])
            collisions += name in cell
            cell[name] = row["value"]
    with open(legend_file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["column", "measure", "source", "one_value_covers", "what_it_is", "unit", "covered_economies_with_a_value", "series", "observations", "first_period", "last_period"])
        for (measure, source, frequency, what, unit), entry in sorted(legend.items()):
            writer.writerow([column_name(measure, source, frequency), measure, source, f"a {frequency}", what, unit, len(entry[0]), len(entry[1]), entry[4], entry[2], entry[3]])
    for frequency, path in wide_files.items():
        header, rows = wide_rows(cells[frequency])
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
        print(f"columns | debt measures by the {frequency} | rows {len(rows)} | economies {len({row[0] for row in rows})} | columns: {'; '.join(header[2:])}")
    print(f"columns | list of columns | rows {len(legend)} | two series of one column for the same economy and period in the debt tables {collisions}")
    return 0


def command_unresolved_dashes(arguments: argparse.Namespace) -> int:
    """Writes the helper file UNRESOLVED from the table DASHES_NAME of the last build of the company tables: the dashes that were not taken as zero. A file that already holds exactly these rows is left as it
    is; one that holds other rows is replaced only with --overwrite (set the earlier file aside first; the program deletes and moves nothing)."""
    table = OUT / DASHES_NAME
    if not table.is_file():
        print(f"refused | {table.name} is not there; run the command companies first")
        return 2
    rows = unresolved_dashes(list(read_table(table)))
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, UNRESOLVED_COLUMNS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    by_table = Counter(row["table"] for row in rows)
    counts = " | ".join(f"{name} {count}" for name, count in sorted(by_table.items()))
    if UNRESOLVED.is_file() and UNRESOLVED.read_text(encoding="utf-8") == buffer.getvalue():
        print(f"unresolved dashes | {UNRESOLVED.name} already holds these rows | rows {len(rows)} | {counts}")
        return 0
    if UNRESOLVED.exists() and not arguments.overwrite:
        print(f"refused | {UNRESOLVED.name} exists and holds other rows; pass --overwrite to replace it")
        return 2
    UNRESOLVED.write_text(buffer.getvalue(), encoding="utf-8")
    print(f"unresolved dashes | written {UNRESOLVED.name} | rows {len(rows)} | {counts}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("companies", "prices", "economies", "columns", "extract", "unresolved-dashes"):
        sub = commands.add_parser(name)
        sub.add_argument("--overwrite", action="store_true", help="replace this command's own tables; only the person running the program decides this")
        if name == "economies":
            sub.add_argument("--from-store", action="store_true", help="build from the store of extracted series (command extract) and not from the raw files")
    arguments = parser.parse_args(argv)
    return {"companies": command_companies, "prices": command_prices, "economies": command_economies, "columns": command_columns, "extract": command_extract,
            "unresolved-dashes": command_unresolved_dashes}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""The data collection pipeline of the variant in one program: every stage and every check by name, the prerequisites of each, and the main method that runs the pipeline
end to end, from the raw files on disk to the tables of measures, followed by the checks.

Written by the AI (Claude Opus 5.5) on 2026-12-02 at the student's order of 10:37:31 (decision record, entry 509). It calls the existing programs of the stages and checks,
each as a process of its own, in the order of `Data collection pipeline.md` (section 19, which describes this program), and changes none of them.
Changed by the AI on 2026-12-02 at the student's order of 15:40:25 (decision record, entry 522: "revise the pipeline so I can "open" price data collection in the future"):
the fetch step prices is no longer closed in this code. It runs only while `Price collection settings.tsv` (in git) says state open, with --hours H; the queue, the providers
and the rule of the second provider come from that file; a step may have a time limit of its own (the price loop gets H hours and one hour more). Section 19.9 describes it.
At the student's answer of 16:08:13 (entry 525, "Yes, add the guard") the rules by which that file is read were moved, unchanged, into `General tools/price_collection_switch.py`,
which `General tools/price_collection.py` reads too; this program loads that module and keeps its names for the functions.
At the student's message of 16:27:58 and answers of entry 530 (entries 529 and 530): list and status also print the state of heavy collection (`Heavy collection settings.tsv`,
read by the same module), and the messages for missing inputs say which downloads the gate refuses while either file does not say open.
At the student's authorization of 16:37:43 (entries 533 and 534; Claude Fable 5.2): stage 16, three steps at the end of `all` (16-comparatives, 16-company-forms, 16-economy-forms) and the check
non-material-changes: forms of the measures in which known non-material changes are taken out, estimated or flagged (`Data collection pipeline.md`, section 20). They write new tables and change none.

Commands (run from any folder; paths are taken relative to the variant folder):
  list                      every step and check in the order of a run: what it runs, what it needs, what it writes
  status [STEP ...]         for each step: whether its prerequisites are present and whether its outputs exist; nothing is run
  run STEP [STEP ...]       run the steps named, in the order of the pipeline (a stage number such as 14 names all its steps)
  check [CHECK ...]         run checks by name; without a name, the data checks (group "data") and the tests; "documents" runs the checks of documents
  fetch STEP [STEP ...]     run fetch steps, which send requests to outside sources; only with --allow-requests. The step prices runs only while
                            `Price collection settings.tsv` says state open, and only with --hours H
  all                       the main method: every local step in order, then the data checks and the tests
Options:
  --set-aside               before a step runs, move its existing outputs into a folder beside theirs whose name says when and before which step they were set aside;
                            nothing is deleted. Without it, a step whose outputs exist (and were not written earlier in the same run) is not run.
  --keep-going              after a step fails, go on with the later steps whose prerequisites are present; the run still ends with a failure
  --from STEP, --to STEP    the part of the order of `all` from one step to another (both included)
  --dry-run                 say what would run, what is missing and what would be set aside; run, move and write nothing. The outputs of earlier steps of the
                            same dry run count as written, as they would be in a real run
  --allow-requests          permit the steps of the command fetch; they read the keys or the SEC contact from `Keys (never commit)/`, which is never printed
  --hours H                 for the fetch step prices only: the price loop ends when its next batch would start later than H hours from now; its time limit is
                            H hours and one hour more, whatever --step-timeout says
  --memory-gb N             the cap on the address space of each program (default 4), as the project's rule on bounded memory asks
  --step-timeout SECONDS    the time limit of each program (default 3600), except a step with a time limit of its own

What it does on an error (exit codes):
  2   a prerequisite is missing: the message names each missing input, what it is, and how to obtain it (the step that writes it, the fetch and its address from
      `Data downloads/Download manifest.md` with the command of the download gate, or that it is a file of the computer that made the data, which git does not hold).
      A check whose prerequisites are missing is not run, with the same message; the checks after it still run
  3   a program ended with an error, or went past its time limit: the message names the step, the command and the last lines the program printed
  4   a program ended without an error but wrote an empty or missing output (some programs do so when an input is absent, or when they refuse to replace a file)
  5   outputs exist that this run did not write: the message lists them and names --set-aside
  6   a check failed (the checks after it still run); this code comes before code 2 of a check that was not run
  7   a fetch step was asked for without --allow-requests, or is closed by the student's decision: the step prices is closed while `Price collection settings.tsv`
      does not say state open, or is absent, or holds a setting that is not valid (the message names it)
  70  an unexpected error of this program; the message names it and the report of the run keeps its traceback
  130 stopped by the person running it
Every run writes the output of each program, and a report of the run, into `Processed data/Pipeline runs/<date and time> <command>/`. A check that writes a file again (the
column check writes its profile of every column) runs after a copy of the earlier file is kept in that folder.
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import glob
import importlib.util
import resource
import shlex
import shutil
import subprocess
import sys
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path

VARIANT = Path(__file__).resolve().parent.parent
TOOLS = "General tools"
PYTHON = sys.executable
CONTACT = "Keys (never commit)/sec contact header.txt"
MANIFEST = "Data downloads/Download manifest.md"
RUNS = "Processed data/Pipeline runs"
EXIT = {"ok": 0, "prerequisite": 2, "failed": 3, "empty": 4, "outputs exist": 5, "check failed": 6, "refused": 7, "unexpected": 70, "stopped": 130}


class PipelineError(Exception):
    """An error with a message meant for the person running the pipeline, and its exit code."""

    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Need:
    """An input of a step. path is relative to the variant folder and may hold * or ?; required False means the step runs without it and the report says what its output lacks."""
    path: str
    what: str
    how: str
    required: bool = True


@dataclass(frozen=True)
class Step:
    """One run of one program. argv: the program and its arguments, relative to the variant folder; {zip} and {quarter} are filled for each statement file on disk.
    writes: outputs that must be present and hold a row after the step; also_writes: outputs that are only set aside before it (records and side tables)."""
    id: str
    stage: str
    title: str
    argv: tuple
    needs: tuple = ()
    writes: tuple = ()
    also_writes: tuple = ()
    kind: str = "local"            # local | fetch | closed | check
    per_statement_file: bool = False
    group: str = ""                # for checks: data | tests | documents | records
    note: str = ""
    skip_without: tuple = ()       # required needs whose absence makes the end-to-end run skip the step with a message, instead of stopping
    time_limit: int = 0            # seconds; 0 = the run's --step-timeout (added 2026-12-02 for the price loop, entry 522)


# ---------------------------------------------------------------- inputs that do not come from a step of this program
STATEMENT_ZIPS = "Data downloads/SEC financial statement data sets/20??q?.zip"
COMPANYFACTS = "Data downloads/SEC company facts/companyfacts.zip"
FETCH_RAW = "a downloaded file, not in git: fetch it again through `General tools/download_gate.py` (the address of each file is in `Data downloads/Download manifest.md`)"
IN_GIT = "a file in git: check out the repository again"
PRICE_HOSTS_CLOSED = ("; the download gate sends no request for price information to a price provider (Tiingo, Alpha Vantage) while `Price collection settings.tsv` does not "
                      "say state open (decision record, entries 527 and 529); the providers' lists of symbols pass")
HEAVY_CLOSED = ("; while `Heavy collection settings.tsv` does not say state open, the download gate takes no file larger than its row largest file while closed "
                "(100,000,000 bytes as written; decision record, entry 530), from any source")
NOT_IN_GIT = "a file of the computer that made the data, which git does not hold"

RAW = {
    "statement files": Need(STATEMENT_ZIPS, "the SEC's quarterly financial statement data sets", FETCH_RAW + "; or run the fetch step statement-files" + HEAVY_CLOSED),
    "full index": Need("Data downloads/SEC full index/full-index * form.gz", "the SEC's full index of filings by quarter", FETCH_RAW),
    "company facts": Need(COMPANYFACTS, "the SEC's file of all tagged company facts", FETCH_RAW + " (about 1.4 GB; read as a stream, never unpacked)" + HEAVY_CLOSED),
    "tickers": Need("Data downloads/SEC company lists/company_tickers_exchange.json", "the SEC's list of current symbols", FETCH_RAW),
    "delisted": Need("Data downloads/Alpha Vantage/listing status delisted (second request).csv", "Alpha Vantage's list of delisted stocks", FETCH_RAW + " (it needs a key of Alpha Vantage)"),
    "tiingo list": Need("Data downloads/Tiingo/supported_tickers.zip (unpacked)/supported_tickers.csv", "Tiingo's list of symbols, unpacked", FETCH_RAW + ", then unpack it with `General tools/download_gate.py unpack`"),
    "tiingo prices": Need("Data downloads/Tiingo/monthly prices *.csv", "Tiingo's month-end price files",
                          FETCH_RAW + "; or run the fetch step prices, which runs only while `Price collection settings.tsv` says state open (closed since the student's decision of entry 431)" + PRICE_HOSTS_CLOSED),
    "alpha vantage prices": Need("Data downloads/Alpha Vantage/monthly prices *.csv", "Alpha Vantage's month-end price files",
                                 FETCH_RAW + "; or run the fetch step prices, which runs only while `Price collection settings.tsv` says state open (closed since the student's decision of entry 431)" + PRICE_HOSTS_CLOSED),
    "exchange rates": Need("Data downloads/BIS/exchange rates by the month * all areas (*).csv", "the BIS's exchange rates by the month", FETCH_RAW + "; or run the fetch step economy-series"),
    "imf": Need("Data downloads/IMF/*", "the IMF's files of economy series", FETCH_RAW + "; or run the fetch step economy-series"),
    "economy files": Need("Data downloads/DBnomics/*", "the economy series held by DBnomics", FETCH_RAW + "; or run the fetch step economy-series"),
    "bea": Need("Data downloads/BEA/*", "the BEA's files of U.S. accounts", FETCH_RAW + "; or run the fetch step economy-series"),
    "countries": Need("Data downloads/World Bank/countries.json", "the World Bank's list of countries", FETCH_RAW),
    "consumer prices": Need("Data downloads/BIS/consumer prices by the month index all areas (*).csv", "the BIS's consumer price indexes by the month", FETCH_RAW + "; or run the fetch step economy-series"),
    "imf consumer prices": Need("Data downloads/IMF/consumer price index_ all items_ all areas_ by the month from 2009 (*).xml", "the IMF's consumer price indexes by the month",
                                FETCH_RAW + "; or run the fetch step economy-series. Without it a currency or an economy whose area has no index of the BIS gets no level at the prices of the base year and no real change", required=False),
}
GIT = {
    "register": Need("Companies left out of the collection.tsv", "the register of companies left out (stage 6b)", IN_GIT),
    "corrections": Need("Corrections to values from report text.tsv", "the student's corrections of single values read from report text", IN_GIT),
    "home economies": Need("Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/companies - home economy and completeness.tsv", "the home economy of each company (stage 3, 2026-11-27)", IN_GIT),
    "sources read": Need("Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/sources read by program (all areas).tsv", "the sources of economy series read by program", IN_GIT),
    "imf program": Need("Ad hoc/2026-11-30 IMF data for the gaps of the economies/imf_coverage.py", "the program that counts the IMF's series on disk", IN_GIT),
    "text run": Need("Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/accepted values.tsv", "the report-text run of 2026-11-26 (requests, answers, accepted values)", IN_GIT),
    "sizes": Need("Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/sizes in U.S. dollars of companies that report in another currency.tsv", "sizes of companies that report in another currency", IN_GIT),
    "scope program": Need("Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py", "the program of stage 3 that the price tool loads", IN_GIT),
    "readings table": Need("Processed data/Values from report text/readings for the company table.tsv", "the table that names the readings at the SEC placed into the company table", IN_GIT + " (since commit ca6db9d)", required=False),
    "non-material settings": Need("Non-material changes settings.tsv", "the settings of stage 16 (base year, tolerances, a missing month of a price index)", IN_GIT),
    "presentation settings": Need("Presentation settings.tsv", "the settings of the table of keys (the largest age of an earlier fiscal year; which rows may be read)", IN_GIT),
}
LOCAL_ONLY = {
    "texts": Need("Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/*.txt", "the report texts of 2026-11-26",
                  NOT_IN_GIT + "; write them again by fetching the reports with `Ad hoc/2026-11-26 Search methods/fetch_remaining_and_write_texts.py` (2,013 reports at the SEC), or copy them"),
    "first years read": Need("Processed data/Values from report text/first years read on 2026-12-01/chosen values.tsv", "the values of the reading of first years at the SEC (2026-12-01)",
                             NOT_IN_GIT + "; run the fetch step reading-first-years. Without it the company table lacks the values of that reading", required=False),
    "current liabilities read": Need("Processed data/Values from report text/current liabilities read on 2026-12-01/chosen values.tsv", "the values of the reading of option C at the SEC (2026-12-01)",
                                     NOT_IN_GIT + "; run the fetch step reading-option-c. Without it the company table lacks the values of that reading", required=False),
    "liabilities read again": Need("Processed data/Values from report text/liabilities read again on 2026-12-01/chosen values.tsv", "the liabilities read again at the SEC (2026-12-01)",
                                   NOT_IN_GIT + "; run the fetch step reading-liabilities-again. Without it the table of report text lacks those liabilities", required=False),
    "profit classes": Need("Processed data/Company profit/Text search/companies by class.tsv", "the classes of the profit text search of 2026-11-25",
                           NOT_IN_GIT + "; no program writes it (it was put together on 2026-11-25 from the printed output of `Ad hoc/2026-11-25 Profit search/classify_text_search_results.py`, "
                           "the results of the text search and the AI's reading of 128 reports). No table of measures reads the output of the step that needs it"),
    "fetch log": Need("Processed data/Price collection/fetch log.tsv", "the price tool's log of requests", IN_GIT + " (since commit ca6db9d). Without it the queue cannot tell which symbols a provider gave up", required=False),
}


def made_by(step_id: str, path: str, what: str) -> Need:
    return Need(path, what, f"written by the step {step_id}: run it first (`run {step_id}`)")


P = "Processed data"
LABELS = f"{P}/SEC filer labels/20??q?.tsv"
COMPANY_LIST = f"{P}/Company list/companies.tsv"
KEY = f"{P}/Ticker to company key/key.tsv"
COVERAGE = f"{P}/Collection coverage/companies.tsv"
TAGS = f"{P}/Commitments/commitment tags.tsv"
CATALOGUE = f"{P}/Commitments/tag catalogue.tsv"
ITEMS = f"{P}/Essential items/items by company.tsv"
REVENUE = f"{P}/Essential items/revenue by company.tsv"
PHYSICAL = f"{P}/Essential items/physical assets and capital expenditure by company.tsv"
PROFIT = f"{P}/Company profit/profit by company and year.tsv"
ITEM_VALUES = f"{P}/Company item values/item values by company and fiscal year.tsv.gz"
SCALES = f"{P}/Values from report text/scales found in the report texts.tsv"
STORE = f"{P}/Economy series/extracted series, all areas, from 2000 (packed).tsv.gz"
TABLES = f"{P}/Tables of measures"
COMPANY_TABLE = f"{TABLES}/company measures by fiscal year.tsv"
C19 = f"{P}/Current liabilities from balance-sheet lines"
QUEUE = f"{P}/Price collection"
NON_MATERIAL = f"{P}/Non-material changes"   # stage 16 (added 2026-12-02 at the student's authorization of 16:37:43; decision record, entries 533 and 534)
YEAR_PAIRS = f"{NON_MATERIAL}/values of each report for its own year and the year before.tsv.gz"
LEASE_ITEMS = f"{NON_MATERIAL}/lease items of each report.tsv.gz"
RULE_TAGS = f"{NON_MATERIAL}/first fiscal year with the tags of an accounting rule.tsv"
ADJUSTED = f"{NON_MATERIAL}/company measures adjusted for non-material changes.tsv"
ECONOMY_PERIODS = f"{NON_MATERIAL}/economy measures with their periods and changes.tsv"
HOME_FOLDER = f"{P}/Home economy of each row"   # stage 17 (added 2026-12-02 at the student's order; decision record, entry 559)
HOME_BY_ROW = f"{HOME_FOLDER}/home economy of each row.tsv"
KEYS_FOLDER = f"{P}/Keys for models"   # stage 18 (added 2026-12-02 after the student's answer of entry 563)
KEYS = f"{KEYS_FOLDER}/fiscal year that each company-month reads.tsv"

STEPS: list[Step] = [
    Step("1-labels", "1", "SEC filer labels from the statement files", (f"{TOOLS}/build_company_list.py", "labels"),
         needs=(RAW["statement files"],), writes=(f"{P}/SEC filer labels/{{quarter}}.tsv",),
         note="its outputs are the label tables of the statement files on disk; the label table of a quarter whose statement file is no longer on disk (2010q2 to 2011q2 on the "
              "computer that made the data) cannot be written again, so it is never set aside, and the list of companies reads it where it stands"),
    Step("1-companies", "1", "list of companies", (f"{TOOLS}/build_company_list.py", "companies"),
         needs=(RAW["full index"], made_by("1-labels", LABELS, "the SEC filer labels"), GIT["register"]), writes=(COMPANY_LIST,), also_writes=(f"{COMPANY_LIST} record.json",)),
    Step("1-key", "1", "key from stock symbols to companies", (f"{TOOLS}/build_company_list.py", "key"),
         needs=(made_by("1-companies", COMPANY_LIST, "the list of companies"), RAW["tickers"], RAW["delisted"]), writes=(KEY,), also_writes=(f"{KEY} record.json",)),
    Step("3-coverage", "3", "coverage: which companies and economies the collection covers", (f"{TOOLS}/collection_coverage.py", "build", "--overwrite"),
         needs=(GIT["home economies"], GIT["sources read"], GIT["imf program"], GIT["text run"], GIT["register"], RAW["imf"]),
         writes=(COVERAGE, f"{P}/Collection coverage/economies.tsv"), also_writes=(f"{P}/Collection coverage/record.json",),
         note="the program refuses to build while its folder holds any file, its saved outputs included, unless it is given --overwrite; this program gives it --overwrite only after it "
              "has set the program's three tables aside or found none, so the option replaces nothing that was not set aside. The program also refuses a build that changes the covered "
              "set unless the student orders it (its option --covered-set-may-change); this program never passes that option, and when it has set the earlier table aside it compares "
              "the covered sets itself and stops if they differ"),
    Step("5-commitment-facts", "5", "facts whose tag may name a commitment", (f"{TOOLS}/find_commitment_facts.py",),
         needs=(RAW["company facts"], made_by("1-companies", COMPANY_LIST, "the list of companies")),
         writes=(CATALOGUE, f"{P}/Commitments/candidate facts.tsv.gz"), also_writes=(f"{P}/Commitments/record.json",)),
    Step("5-commitment-tags", "5", "commitment tags chosen by rules", (f"{TOOLS}/choose_commitment_tags.py",),
         needs=(made_by("5-commitment-facts", CATALOGUE, "the catalogue of tags"),), writes=(TAGS,), also_writes=(f"{P}/Commitments/tags in the wide net not chosen.tsv",)),
    Step("5-essential-items", "5", "which essential items each company has", (f"{TOOLS}/find_essential_items.py",),
         needs=(RAW["company facts"], made_by("1-companies", COMPANY_LIST, "the list of companies")), writes=(ITEMS,), also_writes=(f"{P}/Essential items/record.json",)),
    Step("5-revenue", "5", "income lines of each company", (f"{TOOLS}/find_revenue.py",),
         needs=(RAW["company facts"], made_by("1-companies", COMPANY_LIST, "the list of companies")), writes=(REVENUE,)),
    Step("5-physical-assets", "5", "physical assets and capital expenditure of each company", (f"{TOOLS}/find_physical_assets_and_capex.py",),
         needs=(RAW["company facts"], made_by("1-companies", COMPANY_LIST, "the list of companies")), writes=(PHYSICAL,)),
    Step("4-profit", "4", "profit by fiscal year", (f"{TOOLS}/find_company_profit.py",),
         needs=(RAW["company facts"], made_by("1-companies", COMPANY_LIST, "the list of companies"), GIT["register"]),
         writes=(PROFIT, f"{P}/Company profit/companies and profit.tsv"), also_writes=(f"{P}/Company profit/profit for other periods.tsv", f"{P}/Company profit/record.json")),
    Step("5-states", "5", "state of each company for each essential item", (f"{TOOLS}/sort_companies_by_essential_items.py",),
         needs=(made_by("5-essential-items", ITEMS, "the essential items"), made_by("5-revenue", REVENUE, "the income lines"),
                made_by("5-physical-assets", PHYSICAL, "the physical assets"), made_by("4-profit", PROFIT, "the profit table"), LOCAL_ONLY["profit classes"]),
         writes=(f"{P}/Essential items/states by company.tsv",), also_writes=(f"{P}/Essential items/companies left out (list only, nothing was cut).tsv",),
         skip_without=(LOCAL_ONLY["profit classes"].path,),
         note="skipped by the end-to-end run when the classes of the profit text search are absent: no program writes them, and no table of measures reads this step's output"),
    Step("6-item-values", "6", "values of the other company items by fiscal year", (f"{TOOLS}/find_item_values.py",),
         needs=(RAW["company facts"], made_by("3-coverage", COVERAGE, "the coverage"), made_by("5-commitment-tags", TAGS, "the commitment tags"), RAW["exchange rates"]),
         writes=(ITEM_VALUES, f"{P}/Company item values/companies and items.tsv", f"{P}/Company item values/current section of each report.tsv"),
         also_writes=(f"{P}/Company item values/items.tsv", f"{P}/Company item values/fiscal years corrected or left out.tsv",
                      f"{P}/Company item values/values in another unit than the row's currency.tsv", f"{P}/Company item values/record.json")),
    Step("scales", "14", "scales of values read from report text, from the texts", (f"{TOOLS}/find_scales_in_report_text.py", "--write"),
         needs=(LOCAL_ONLY["texts"], GIT["text run"]), writes=(SCALES,)),
    Step("14-economy-store", "14", "store of extracted economy series", (f"{TOOLS}/build_measure_tables.py", "extract"),
         needs=(RAW["economy files"], RAW["imf"], RAW["bea"], RAW["exchange rates"]), writes=(STORE,), also_writes=(f"{P}/Economy series/record.json",)),
    Step("14-economy-measures", "14", "economy measures", (f"{TOOLS}/build_measure_tables.py", "economies"),
         needs=(made_by("14-economy-store", STORE, "the store of economy series"), made_by("3-coverage", COVERAGE, "the coverage"), RAW["countries"]),
         writes=(f"{TABLES}/economy measures.tsv",), also_writes=(f"{TABLES}/economy measures - what is on disk.tsv", f"{TABLES}/record of the economy tables.json")),
    Step("14-economy-columns", "14", "economy measures in columns", (f"{TOOLS}/build_measure_tables.py", "columns"),
         needs=(made_by("14-economy-measures", f"{TABLES}/economy measures.tsv", "the economy measures"),),
         writes=(f"{TABLES}/economy measures - columns (measure, source and frequency).tsv", f"{TABLES}/debt measures in columns, by the quarter.tsv", f"{TABLES}/debt measures in columns, by the year.tsv")),
    Step("14-company-tables", "14", "company tables (a first build, without C19)", (f"{TOOLS}/build_measure_tables.py", "companies"),
         needs=(made_by("3-coverage", COVERAGE, "the coverage"), made_by("4-profit", PROFIT, "the profit table"), made_by("6-item-values", ITEM_VALUES, "the item values"),
                made_by("5-physical-assets", PHYSICAL, "the physical assets"), made_by("1-key", KEY, "the key"), GIT["home economies"], GIT["text run"], GIT["corrections"],
                Need(SCALES, "the scales of values read from report text", "written by the step scales; without it a value read from report text gets no scale from the texts", required=False),
                GIT["readings table"], LOCAL_ONLY["first years read"], LOCAL_ONLY["current liabilities read"], LOCAL_ONLY["liabilities read again"], RAW["exchange rates"],
                Need("Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/*.txt", "the report texts of 2026-11-26, for how a zero of the text run is printed",
                     NOT_IN_GIT + "; without them every zero of the text run counts as printed in a way that is not known and is treated like a dash (entry 568)", required=False)),
         writes=(COMPANY_TABLE, f"{TABLES}/company measures from report text.tsv"), also_writes=(f"{TABLES}/company values from report text.tsv", f"{TABLES}/record of the company tables.json", f"{TABLES}/zeros read from a dash in report text, each with its verdict.tsv")),
    Step("5-statement-files", "5", "items of each statement file", (f"{TOOLS}/extract_from_statement_files.py", "extract", "--zip", "{zip}", "--quarter", "{quarter}"),
         needs=(RAW["statement files"],), per_statement_file=True,
         writes=(f"{P}/Statement files/filings {{quarter}}.tsv", f"{P}/Statement files/tags by class {{quarter}}.tsv"),
         also_writes=(f"{P}/Statement files/first lines of income statements {{quarter}}.tsv", f"{P}/Statement files/labelled items {{quarter}}.tsv.gz")),
    Step("5-statement-files-joined", "5", "the statement files joined by company", (f"{TOOLS}/join_statement_files.py",),
         needs=(made_by("5-statement-files", f"{P}/Statement files/filings 20??q?.tsv", "the items of the statement files"), made_by("1-companies", COMPANY_LIST, "the list of companies")),
         writes=(f"{P}/Statement files joined/states by company.tsv", f"{P}/Statement files joined/items by company.tsv"),
         also_writes=(f"{P}/Statement files joined/further registrants matched by name.tsv",)),
    Step("14a-targets", "14a", "rows that need C19", (f"{TOOLS}/current_liabilities_from_balance_sheet_lines.py", "targets"),
         needs=(made_by("14-company-tables", COMPANY_TABLE, "the company table"),), writes=(f"{C19}/targets.tsv",)),
    Step("14a-lines", "14a", "balance-sheet lines of the target reports in each statement file",
         (f"{TOOLS}/current_liabilities_from_balance_sheet_lines.py", "extract", "--zip", "{zip}", "--quarter", "{quarter}"),
         needs=(RAW["statement files"], made_by("14a-targets", f"{C19}/targets.tsv", "the targets of C19")), per_statement_file=True,
         also_writes=(f"{C19}/filings {{quarter}}.tsv", f"{C19}/lines {{quarter}}.tsv", f"{C19}/check {{quarter}}.tsv")),
    Step("14a-build", "14a", "C19, current liabilities from the lines of the balance sheet", (f"{TOOLS}/current_liabilities_from_balance_sheet_lines.py", "build"),
         needs=(made_by("14a-targets", f"{C19}/targets.tsv", "the targets of C19"), made_by("14a-lines", f"{C19}/lines 20??q?.tsv", "the lines of the statement files")),
         writes=(f"{C19}/current liabilities from the lines of the balance sheet.tsv",), also_writes=(f"{C19}/record of the build.json",)),
    Step("14-company-tables-with-c19", "14", "company tables (built again, with C19)", (f"{TOOLS}/build_measure_tables.py", "companies", "--overwrite"),
         needs=(made_by("14-company-tables", COMPANY_TABLE, "the first build of the company table"), made_by("14a-build", f"{C19}/current liabilities from the lines of the balance sheet.tsv", "C19")),
         writes=(COMPANY_TABLE, f"{TABLES}/company measures from report text.tsv"), also_writes=(f"{TABLES}/company values from report text.tsv", f"{TABLES}/record of the company tables.json", f"{TABLES}/zeros read from a dash in report text, each with its verdict.tsv"),
         note="replaces only the first build of the same run; outputs of another run are set aside first (--set-aside) or the step is not run"),
    Step("14-prices", "14", "month-end prices and price changes", (f"{TOOLS}/build_measure_tables.py", "prices"),
         needs=(made_by("1-key", KEY, "the key"), made_by("3-coverage", COVERAGE, "the coverage"), RAW["tiingo prices"], RAW["alpha vantage prices"], RAW["tiingo list"]),
         writes=(f"{TABLES}/month-end prices and price changes.tsv.gz", f"{TABLES}/price files by company and symbol.tsv"), also_writes=(f"{TABLES}/record of the price tables.json",)),
    Step("13-price-queue", "13", "the price tool's weights and queue", (f"{TOOLS}/price_collection.py", "queue", "--overwrite"),
         needs=(made_by("3-coverage", COVERAGE, "the coverage"), made_by("4-profit", PROFIT, "the profit table"), made_by("1-key", KEY, "the key"), GIT["home economies"], GIT["sizes"],
                GIT["scope program"], RAW["tiingo list"], LOCAL_ONLY["fetch log"]),
         writes=(f"{QUEUE}/price queue.tsv", f"{QUEUE}/feature weights.tsv"),
         also_writes=(f"{QUEUE}/queue - what a stretch from the start holds.tsv", f"{QUEUE}/symbols without prices of their company.tsv"),
         note="while the price collection is closed (`Price collection settings.tsv`; closed since entry 431), the queue describes what a fetch would still take"),
    # Stage 16 (added 2026-12-02 by Claude Fable 5.2 at the student's authorization of 16:37:43; decision record, entries 533 and 534): forms of the measures in which known non-material changes are taken
    # out, estimated or flagged. The three steps write new tables beside the tables of measures and change none of them. `Data collection pipeline.md`, section 20, describes them.
    Step("16-comparatives", "16", "what each row's own annual report states for its year and the year before; the lease items of each report; the first annual report with the tags of an accounting rule",
         (f"{TOOLS}/comparatives_from_reports.py",),
         needs=(RAW["company facts"], made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table")),
         writes=(YEAR_PAIRS, LEASE_ITEMS, RULE_TAGS), also_writes=(f"{NON_MATERIAL}/record of the comparatives.json",)),
    Step("16-company-forms", "16", "company measures adjusted for non-material changes", (f"{TOOLS}/resolve_non_material_changes.py", "companies"),
         needs=(made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"), made_by("6-item-values", ITEM_VALUES, "the item values"), made_by("16-comparatives", YEAR_PAIRS, "the values of the year before as each report states them"),
                made_by("16-comparatives", LEASE_ITEMS, "the lease items of each report"), made_by("16-comparatives", RULE_TAGS, "the first annual reports with the tags of an accounting rule"),
                GIT["non-material settings"], RAW["exchange rates"], RAW["consumer prices"], RAW["imf consumer prices"]),
         writes=(ADJUSTED,), also_writes=(f"{NON_MATERIAL}/columns of the adjusted company table.tsv", f"{NON_MATERIAL}/record of the adjusted company table.json"),
         note="no value is estimated here: the lease liability of a year before the lease rule is marked as absent (the student's order of entry 559)"),
    Step("16-economy-forms", "16", "economy measures with the days of their periods, the day of their download, and their changes from a year before", (f"{TOOLS}/resolve_non_material_changes.py", "economies"),
         needs=(made_by("14-economy-measures", f"{TABLES}/economy measures.tsv", "the economy measures"), GIT["non-material settings"], RAW["exchange rates"], RAW["consumer prices"], RAW["imf consumer prices"],
                Need("Data downloads/Download manifest.md", "the download manifest (the day each file was downloaded)", NOT_IN_GIT + "; without it a file without a date in its name gets no day of download", required=False)),
         writes=(ECONOMY_PERIODS,), also_writes=(f"{NON_MATERIAL}/record of the economy table with periods and changes.json",)),
    Step("17-home-economy", "17", "the home economy of each row of the company table, from the row's own currency and the address stated by the day its report was filed", (f"{TOOLS}/home_economy_by_row.py", "build"),
         needs=(made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"), made_by("1-labels", LABELS, "the SEC filer labels")),
         writes=(HOME_BY_ROW,), also_writes=(f"{HOME_FOLDER}/record of the home economy of each row.json",),
         note="downloads nothing; the column home_economy of the company table stays as it is (the student's order of entry 559)"),
    Step("18-keys", "18", "the table of keys for models: which fiscal year of a company each company-month with a price reads, the three ages, and the home economy of that row", (f"{TOOLS}/keys_for_models.py", "build"),
         needs=(made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"), made_by("14-prices", f"{TABLES}/month-end prices and price changes.tsv.gz", "the price table"),
                made_by("17-home-economy", HOME_BY_ROW, "the home economy of each row"), GIT["presentation settings"]),
         writes=(KEYS,), also_writes=(f"{KEYS_FOLDER}/record of the keys.json",),
         note="keys and ages only, no value of a measure; a month reads the fiscal year it lies in (the student's answer of entry 563)"),
    Step("14-unresolved-dashes", "14", "the helper file of the dashes that were not taken as zero", (f"{TOOLS}/build_measure_tables.py", "unresolved-dashes", "--overwrite"),
         needs=(made_by("14-company-tables-with-c19", f"{TABLES}/zeros read from a dash in report text, each with its verdict.tsv", "the zeros read from a dash, each with its verdict"),), kind="by name",
         note="only by name, after a build of the company tables changed which dashes are not resolved (check tables, K32, says so); it replaces `Dashes not resolved.tsv`, a helper file that git is meant to hold"),
    Step("6b-take-out", "6b", "apply the register to the list of companies and the units of the master split", (f"{TOOLS}/find_companies_to_leave_out.py", "take-out", "--overwrite"),
         needs=(GIT["register"], made_by("1-companies", COMPANY_LIST, "the list of companies")), kind="by name",
         note="only by name, after the student adds companies to the register; it changes `Data splits/master/units.csv`, which git holds"),
]

SEC_FETCH_NEEDS = (Need(CONTACT, "the SEC contact (one line 'User-Agent: <name> <e-mail>')", "write it yourself; it is never committed and never printed"),)
READINGS = (
    ("reading-first-years", "the first years read from report text (option G, 2,835 reports)", "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the first years to read from report text, 2026-12-01.tsv",
     "first years read on 2026-12-01", "first years", "479", ()),
    ("reading-option-c", "current liabilities read from report text (option C, 1,397 reports)", "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the reports of option C to read from report text, 2026-12-01.tsv",
     "current liabilities read on 2026-12-01", "current liabilities", "482", ("--per-report", "--retry-not-fetched")),
    ("reading-liabilities-again", "liabilities read again for the 927 companies read from report text", "Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/order of the reading of liabilities from report text, 2026-12-01.tsv",
     "liabilities read again on 2026-12-01", "liabilities read again", "477", ()),
    ("reading-trial-c", "trial of option C (25 reports)", "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option C.tsv",
     "trial of option C on 2026-12-01", "trial of option C", "479", ()),
    ("reading-trial-e", "trial of option E (25 reports)", "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option E.tsv",
     "trial of option E on 2026-12-01", "trial of option E", "479", ()),
    ("reading-trial-g", "trial of option G (25 reports)", "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option G.tsv",
     "trial of option G on 2026-12-01", "trial of option G", "479", ()),
)
FETCHES: list[Step] = [
    Step("statement-files", "5", "fetch the SEC's quarterly statement files that are not on disk, and extract them",
         (f"{TOOLS}/extract_from_statement_files.py", "run-all", "--contact-file", CONTACT), needs=SEC_FETCH_NEEDS, kind="fetch",
         note="the files stay on disk (stage 14a reads them); the earlier runs deleted them after reading. 42 of the 194 quarterly files accepted so far are larger than "
              "100,000,000 bytes; while `Heavy collection settings.tsv` does not say open, the gate refuses those (entry 530)"),
    Step("statement-files-for-c19", "14a", "fetch the statement files of the quarters that C19 needs",
         (f"{TOOLS}/current_liabilities_from_balance_sheet_lines.py", "run-all", "--contact-file", CONTACT, "--last", "2026q3"),
         needs=SEC_FETCH_NEEDS + (made_by("14a-targets", f"{C19}/targets.tsv", "the targets of C19"),), kind="fetch",
         note="quarterly files larger than 100,000,000 bytes are refused by the gate while `Heavy collection settings.tsv` does not say open (entry 530)"),
    Step("economy-series", "12", "fetch the economy series of the program's list that are not on disk", (f"{TOOLS}/fetch_economy_series.py", "fetch"), kind="fetch",
         note="several sources refuse scripts; the program's list names the ones it can fetch"),
] + [
    Step(reading_id, "14", f"fetch and read at the SEC: {title}",
         (f"{TOOLS}/read_values_from_report_text.py", "run", *extra, "--picks", picks, "--contact-file", CONTACT, "--output-folder", f"{P}/Values from report text/{folder}",
          "--file-prefix", prefix, "--order-entry", entry, "--seconds", "3"),
         needs=SEC_FETCH_NEEDS + (Need(picks, "the picks of the reading", IN_GIT),), kind="fetch",
         note=f"then run `{TOOLS}/read_values_from_report_text.py choose --output-folder \"{P}/Values from report text/{folder}\"` to choose the values")
    for reading_id, title, picks, folder, prefix, entry, extra in READINGS
] + [
    Step("prices", "13", "fetch month-end prices", (f"{TOOLS}/price_collection.py", "collect"), kind="fetch",
         note="runs only while `Price collection settings.tsv` says state open (closed since the student's decision of entry 431), and only with --hours H; the queue, the providers "
              "and the rule of the second provider come from that file. Afterwards: `run 14-prices 13-price-queue --set-aside`, then `check price-queue raw-files-prices columns`"),
]

# ---------------------------------------------------------------- the switch of the price collection (added 2026-12-02 at the student's order of 15:40:25, decision record, entry 522)
# The rules by which `Price collection settings.tsv` is read live in `General tools/price_collection_switch.py` since the student's answer of 16:08:13 (entry 525), so that
# `General tools/price_collection.py` reads the file by the same rules; they were moved there from this program without a change of what they do.


def load_sibling(name: str):
    """A program of this folder, loaded by its path (under `python -I` the folder is not on the module path); loaded once per process."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


SWITCH = load_sibling("price_collection_switch")
PRICE_STEP = "prices"
PRICE_SETTINGS = SWITCH.SETTINGS_FILE
PRICE_KEY_FILES = SWITCH.KEY_FILES
OWN_QUEUE = f"{QUEUE}/price queue.tsv"
PRICE_TIME_MARGIN = 3600   # seconds beyond --hours: the last batch starts before the hours are over and may end after them
read_price_settings, price_settings = SWITCH.read_price_settings, SWITCH.price_settings
price_collection_state, price_state_text = SWITCH.price_collection_state, SWITCH.price_state_text


def price_refusal(settings: dict[str, str], problems: list[str]) -> str:
    """The message when the fetch step prices is asked for while the collection is closed. Pure."""
    how = (f"To open it: in `{PRICE_SETTINGS}`, write open in the column value of the row state, and who opened it with the entry of the decision record in its column set by; "
           f"check the rows queue, providers and second provider takes next; then run `fetch prices --allow-requests --hours H`, after reading `API rules of the data sources.md`. "
           f"No request was sent.")
    if problems:
        return f"the fetch step prices is refused: `{PRICE_SETTINGS}` " + "; ".join(problems) + f". Until the file is valid, the price collection counts as closed. {how}"
    return f"the fetch step prices is closed: `{PRICE_SETTINGS}` says state closed (set by: {settings.get('state set by') or 'not said'}). {how}"


def price_fetch_step(base: Step, settings: dict[str, str], hours: float) -> Step:
    """The fetch step prices as it runs, from the settings of an open price collection and the hours given. Pure.
    With the price tool's own queue the loop measures its weights and orders its queue anew after every 100 new price files (so it needs what step 13-price-queue needs);
    with any other queue the queue is passed as --queue-file and its order stays fixed."""
    providers = [name.strip() for name in settings["providers"].split(",")]
    queue = settings["queue"]
    argv = [f"{TOOLS}/price_collection.py", "collect", "--hours", format(hours, "g"), "--providers", ",".join(providers)]
    if queue != OWN_QUEUE:
        argv += ["--queue-file", queue]
    if settings["second provider takes next"] == "yes":
        argv.append("--second-provider-takes-next")
    queue_how = ("written by the step 13-price-queue: run it first (`run 13-price-queue`)" if queue == OWN_QUEUE else
                 "a queue in the form of the price tool's queue; the queue of the keyed draw is written by `General tools/price_draw.py build --symbols N --write --overwrite`")
    needs = [Need(queue, "the queue that the price loop reads (setting queue)", queue_how)]
    needs += [Need(PRICE_KEY_FILES[name], f"the key of {name}", "write it yourself, as `API rules of the data sources.md` says; it is never committed and never printed") for name in providers]
    needs += [Need(f"{TOOLS}/download_gate.py", "the download gate, which sends each request", IN_GIT), GIT["register"], LOCAL_ONLY["fetch log"]]
    if queue == OWN_QUEUE:
        needs += [made_by("3-coverage", COVERAGE, "the coverage"), made_by("4-profit", PROFIT, "the profit table"), made_by("1-key", KEY, "the key"), GIT["home economies"], GIT["sizes"],
                  GIT["scope program"], RAW["tiingo list"]]
    return Step(base.id, base.stage, base.title, tuple(argv), needs=tuple(needs), kind="fetch", note=base.note, time_limit=int(hours * 3600) + PRICE_TIME_MARGIN)

ADHOC_QC = "Ad hoc/2026-11-30 Partial run and data quality check"
ECONOMY = f"{TABLES}/economy measures.tsv"
PRICES = f"{TABLES}/month-end prices and price changes.tsv.gz"
PRICE_PAIRS = f"{TABLES}/price files by company and symbol.tsv"
TEXT_VALUES = f"{TABLES}/company values from report text.tsv"
C19_RESULT = f"{C19}/current liabilities from the lines of the balance sheet.tsv"
CHECKS: list[Step] = [
    Step("tables", "14", "the item values and tables of measures against what they were built from", ("Checks/check_measure_tables.py",), kind="check", group="data",
         needs=(made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"), made_by("6-item-values", ITEM_VALUES, "the item values"), made_by("4-profit", PROFIT, "the profit table"),
                made_by("14-economy-measures", ECONOMY, "the economy measures"), made_by("14-economy-columns", f"{TABLES}/debt measures in columns, by the quarter.tsv", "the debt measures in columns"),
                made_by("14-prices", PRICES, "the price table"), made_by("14a-build", C19_RESULT, "C19"), GIT["register"], RAW["exchange rates"], RAW["imf"], RAW["bea"], RAW["tiingo list"])),
    Step("non-material-changes", "16", "the tables of stage 16 against the tables and files they were built from", ("Checks/check_non_material_changes.py",), kind="check", group="data",
         needs=(made_by("16-company-forms", ADJUSTED, "the adjusted company table"), made_by("16-economy-forms", ECONOMY_PERIODS, "the economy table with periods and changes"),
                made_by("16-comparatives", YEAR_PAIRS, "the values of the year before as each report states them"), made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"),
                made_by("14-economy-measures", ECONOMY, "the economy measures"), GIT["non-material settings"], RAW["exchange rates"], RAW["consumer prices"])),
    Step("price-queue", "13", "the price tool's queue against its tables", ("Checks/check_price_queue.py",), kind="check", group="data",
         needs=(made_by("13-price-queue", f"{QUEUE}/price queue.tsv", "the price queue"), made_by("3-coverage", COVERAGE, "the coverage"), made_by("1-key", KEY, "the key"),
                GIT["home economies"], RAW["tiingo list"])),
    Step("register", "—", "the measures register", ("Checks/check_measures_register.py",), kind="check", group="data",
         needs=(Need("Measures register.tsv", "the measures register", IN_GIT),)),
    Step("split", "2", "the master split", (f"{TOOLS}/split_tool.py", "check", "--split-name", "master"), kind="check", group="data",
         needs=(Need("Data splits/master/units.csv", "the units of the master split", IN_GIT),)),
    Step("leave-out", "6b", "the search for companies to leave out under rules R1 to R8, as a dry run", (f"{TOOLS}/find_companies_to_leave_out.py", "find"), kind="check", group="data",
         needs=(GIT["register"], made_by("1-companies", COMPANY_LIST, "the list of companies"), made_by("4-profit", PROFIT, "the profit table"), made_by("6-item-values", ITEM_VALUES, "the item values"),
                made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"), made_by("14-company-tables-with-c19", TEXT_VALUES, "the values read from report text")),
         note="writes nothing; a company it finds that is not in the register is for the student to rule on"),
    Step("raw-files", "7", "every item value, profit and text value looked up in its raw file (parts S and T)", (f"{ADHOC_QC}/verify_against_raw_files.py", "--parts", "S,T"),
         kind="check", group="data",
         needs=(made_by("6-item-values", ITEM_VALUES, "the item values"), made_by("4-profit", PROFIT, "the profit table"), made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"),
                made_by("14-company-tables-with-c19", TEXT_VALUES, "the values read from report text"), RAW["company facts"], LOCAL_ONLY["texts"]),
         note="with all five parts it would write its sample anew; it is run here without that"),
    Step("raw-files-economy-and-key", "7", "economy values and the key looked up in their raw files (parts E and K)", (f"{ADHOC_QC}/verify_against_raw_files.py", "--parts", "E,K"),
         kind="check", group="data",
         needs=(made_by("14-economy-measures", ECONOMY, "the economy measures"), made_by("1-key", KEY, "the key"), RAW["tickers"], RAW["delisted"], RAW["economy files"], RAW["imf"], RAW["bea"],
                RAW["exchange rates"], RAW["countries"])),
    Step("raw-files-prices", "7", "a sample of price rows traced to their files (part P)", (f"{ADHOC_QC}/verify_against_raw_files.py", "--parts", "P"), kind="check", group="data",
         needs=(made_by("14-prices", PRICES, "the price table"), made_by("14-prices", PRICE_PAIRS, "the price files by company and symbol"), RAW["tiingo prices"], RAW["alpha vantage prices"])),
    Step("columns", "7", "columns out of line, price files, and ratios and price changes computed again", (f"{ADHOC_QC}/check_columns.py",), kind="check", group="data",
         needs=(made_by("14-company-tables-with-c19", COMPANY_TABLE, "the company table"), made_by("14-prices", PRICES, "the price table"), RAW["tiingo prices"], RAW["alpha vantage prices"]),
         also_writes=(f"{ADHOC_QC}/columns of every table.tsv",),
         note="writes its profile of every column beside itself, into a file that git holds; this program first keeps a copy of the earlier profile in the folder of the run"),
    Step("helper-files", "15", "the records and helper files", (f"{TOOLS}/check_helper_files.py",), kind="check", group="records",
         needs=(Need("File index.md", "the index of the files of the variant", IN_GIT),)),
    Step("api-rules", "—", "the API rules of the data sources", ("Checks/check_api_rules.py",), kind="check", group="documents",
         needs=(Need("API rules of the data sources.md", "the API rules of the data sources", IN_GIT),)),
] + [
    Step(name.removeprefix("check_").removesuffix(".py").replace("_", "-"), "—", f"the numbers of a document ({name})", (f"Checks/{name}",), kind="check", group="documents",
         note="a check of a document of its date; a failure can mean that the document describes an earlier state")
    for name in ("check_banks_and_insurers.py", "check_collection_coverage.py", "check_coverage_and_spreads.py", "check_essential_items.py", "check_item_overlap.py",
                 "check_measures_catalogue.py", "check_profit_text_search.py", "check_rulings_follow_up.py", "check_stage4_sources.py", "check_stage5_report.py", "check_values_from_report_text.py")
]


# ---------------------------------------------------------------- pure helpers

def present(root: Path, path: str) -> bool:
    """Whether an input is there: a file with at least one byte, a folder with at least one file, or a pattern with at least one such match. Pure in effect (reads the disk only)."""
    matches = glob.glob(str(root / path)) if any(char in path for char in "*?[") else [str(root / path)]
    for match in matches:
        target = Path(match)
        if target.is_file() and target.stat().st_size > 0:
            return True
        if target.is_dir() and any(child.is_file() for child in target.rglob("*")):
            return True
    return False


def has_a_row(root: Path, path: str) -> bool:
    """Whether an output holds data: a table (.tsv) with a line after its heading, a packed table of more than 100 bytes, or any other file with at least one byte."""
    target = root / path
    if not target.is_file():
        return False
    if path.endswith(".tsv"):
        with open(target, encoding="utf-8", errors="replace") as handle:
            return handle.readline() != "" and handle.readline() != ""
    return target.stat().st_size > (100 if path.endswith(".gz") else 0)


def is_pattern(path: str) -> bool:
    return any(char in path for char in "*?[")


def existing_paths(root: Path, paths: list[str]) -> list[str]:
    """The outputs among paths that exist; a pattern counts for each file it matches. Paths relative to root."""
    found = []
    for path in paths:
        if is_pattern(path):
            found += sorted(str(Path(match).relative_to(root)) for match in glob.glob(str(root / path)) if Path(match).is_file())
        elif (root / path).exists():
            found.append(path)
    return found


def without_data(root: Path, paths: list[str]) -> list[str]:
    """The outputs among paths that hold no data; a pattern is empty when no file it matches holds data."""
    empty = []
    for path in paths:
        matches = [str(Path(match).relative_to(root)) for match in glob.glob(str(root / path))] if is_pattern(path) else [path]
        if not any(has_a_row(root, match) for match in matches):
            empty.append(path)
    return empty


def statement_quarters(root: Path) -> list[tuple[str, str]]:
    """(path of the zip relative to the variant folder, quarter) for every statement file on disk, in order."""
    return [(str(Path(match).relative_to(root)), Path(match).stem) for match in sorted(glob.glob(str(root / STATEMENT_ZIPS)))]


def by_quarter(paths: list[str], quarters: list[str]) -> list[str]:
    """An output named by quarter ({quarter}) becomes one output for each quarter given; other outputs stay as they are. Pure."""
    filled = []
    for path in paths:
        filled += [path.replace("{quarter}", quarter) for quarter in quarters] if "{quarter}" in path else [path]
    return filled


def expanded(step: Step, root: Path) -> list[tuple[list[str], list[str], list[str]]]:
    """The runs of a step: (arguments, outputs to check, outputs to set aside). A step per statement file gives one run for each statement file on disk; a step run once
    whose outputs are named by quarter has one output for each statement file on disk. Pure in effect."""
    if not step.per_statement_file:
        quarters = [quarter for _zip, quarter in statement_quarters(root)]
        return [(list(step.argv), by_quarter(list(step.writes), quarters), by_quarter(list(step.writes) + list(step.also_writes), quarters))]
    runs = []
    for zip_path, quarter in statement_quarters(root):
        fill = lambda text: text.replace("{zip}", zip_path).replace("{quarter}", quarter)
        runs.append(([fill(part) for part in step.argv], [fill(path) for path in step.writes], [fill(path) for path in step.writes + step.also_writes]))
    return runs


def manifest_addresses(root: Path, path: str, limit: int = 2) -> tuple[int, list[str], bool]:
    """(rows of the manifest for files under path, up to limit addresses, whether a row says the student downloaded it by hand). path may be a file, a folder or a pattern."""
    manifest = root / MANIFEST
    if not manifest.is_file():
        return 0, [], False
    prefix = path.removeprefix("Data downloads/")
    stem = prefix.split("*")[0].split("?")[0]
    count, addresses, by_hand = 0, [], False
    with open(manifest, encoding="utf-8") as handle:
        for line in handle:
            cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
            if len(cells) < 11 or not cells[0].isdigit():
                continue
            name = cells[1].strip("`")
            if name == prefix or (stem and name.startswith(stem)):
                count += 1
                by_hand = by_hand or "downloaded it in their own browser" in cells[8]
                if len(addresses) < limit and cells[4] not in addresses:
                    addresses.append(cells[4])
    return count, addresses, by_hand


def how_to_get(root: Path, need: Need) -> str:
    """The message for a missing input: what it is, how to obtain it, and, for a downloaded file, its addresses from the manifest and the command of the gate."""
    text = f"{need.path} ({need.what}): {need.how}"
    if need.path.startswith("Data downloads/"):
        count, addresses, by_hand = manifest_addresses(root, need.path)
        if count:
            source = need.path.split("/")[1]
            text += f". The manifest has {count} row(s) for it"
            if by_hand:
                text += "; some were downloaded by hand in a browser, which no program can repeat"
            for address in addresses:
                text += f"; for example: python -I -B \"{TOOLS}/download_gate.py\" fetch --url \"{address}\" --source \"{source}\"{gate_options(address)}"
    return text


def gate_options(address: str) -> str:
    """The options of the download gate that a host needs, as `API rules of the data sources.md` (item 3 and 4) gives them: the SEC's contact as its User-Agent, read from its
    file at the time of the command; the first price provider's key as a header from its file; the second's key put into the address for the request alone; no request for
    the size at a service that counts every request. The files are named, never read here. Pure."""
    if "sec.gov" in address:
        return ' --contact "$(cut -d\' \' -f2- \'Keys (never commit)/sec contact header.txt\')"'
    if "tiingo.com" in address:
        return ' --auth-header-file "Keys (never commit)/tiingo auth header.txt" --skip-size-request'
    if "alphavantage.co" in address:
        return ' --key-in-address-file "Keys (never commit)/alpha vantage key.txt" --skip-size-request'
    return ""


def missing_needs(root: Path, step: Step, assumed: tuple | set = ()) -> tuple[list[Need], list[Need]]:
    """(required needs that are absent, optional needs that are absent). assumed: outputs (paths relative to root) that a dry run takes as written by an earlier step of
    the same run; a need that one of them matches counts as present."""
    absent = [need for need in step.needs if not present(root, need.path) and not any(fnmatch.fnmatch(path, need.path) for path in assumed)]
    return [need for need in absent if need.required], [need for need in absent if not need.required]


def set_aside_folder(output: Path, stamp: str, step_id: str) -> Path:
    """The folder beside an output's folder into which it is set aside. Pure."""
    return output.parent.parent / f"{output.parent.name}, set aside on {stamp} before step {step_id} of run_pipeline.py"


def writes_path(step: Step, path: str) -> bool:
    """Whether a step writes a path (or a path that a pattern of a need matches). Pure."""
    return any(path == pattern or fnmatch.fnmatch(path, pattern.replace("{quarter}", "*")) for pattern in step.writes + step.also_writes)


def order_problems(steps: list[Step]) -> list[str]:
    """Steps that need an input that only a later step of the order writes (a fault of the order). Pure."""
    problems = []
    for index, step in enumerate(steps):
        for need in step.needs:
            writers = [position for position, other in enumerate(steps) if other is not step and writes_path(other, need.path)]
            if writers and min(writers) > index:
                problems.append(f"{step.id} needs {need.path}, which only a later step writes")
    return problems


def covered_set(path: Path) -> set[str]:
    """The companies marked covered in a table of the coverage."""
    with open(path, encoding="utf-8", newline="") as handle:
        return {row["company_number"] for row in csv.DictReader(handle, delimiter="\t") if row.get("covered") == "yes"}


def guard_of_the_coverage(run: "Run", step: Step) -> None:
    """The coverage program refuses a build that changes the covered set unless the student orders it. When this program has set the earlier table aside, the program
    cannot compare; so this program compares the covered sets itself and stops the run if they differ."""
    earlier = set_aside_folder(run.root / COVERAGE, run.stamp, step.id) / Path(COVERAGE).name
    if run.dry_run or not earlier.is_file() or not (run.root / COVERAGE).is_file():
        return
    before, after = covered_set(earlier), covered_set(run.root / COVERAGE)
    if before != after:
        raise PipelineError(f"step {step.id}: the set of covered companies changed ({len(before - after)} leave, {len(after - before)} enter). The coverage program refuses such a change "
                            f"unless the student orders it, so this run stops here. The earlier table is in {earlier.parent.relative_to(run.root)}; to keep the student's list, move it back.",
                            EXIT["failed"])


# ---------------------------------------------------------------- the runner

@dataclass
class Run:
    root: Path
    folder: Path
    stamp: str
    set_aside: bool = False
    dry_run: bool = False
    memory_bytes: int = 4 * 1024 ** 3
    timeout: int = 3600
    written: set = field(default_factory=set)
    assumed: set = field(default_factory=set)   # a dry run: the outputs (relative paths) that its earlier steps would write
    report: list = field(default_factory=list)
    report_failed: bool = False

    def record(self, text: str) -> None:
        """Keeps text in the report of the run, written to disk at once, so that a run stopped from outside still leaves its report. A dry run writes nothing."""
        self.report.append(text)
        if self.dry_run or self.report_failed:
            return
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            with open(self.folder / "report of the run.txt", "a", encoding="utf-8") as handle:
                handle.write(text + "\n")
        except OSError as error:
            self.report_failed = True
            print(f"warning | the report of the run could not be written ({error}); the run goes on and prints its lines here only", flush=True)

    def say(self, line: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} | {line}"
        print(line, flush=True)
        self.record(line)


def limit_memory(limit: int):
    """The cap on the address space of a program: the soft limit is set to the cap, kept below a hard limit that the shell may have set already (a process may lower it, not raise it)."""
    def apply() -> None:
        _soft, hard = resource.getrlimit(resource.RLIMIT_AS)
        cap = limit if hard == resource.RLIM_INFINITY else min(limit, hard)
        resource.setrlimit(resource.RLIMIT_AS, (cap, hard))
    return apply


def time_limit_of(run: Run, step: Step) -> int:
    """The time limit of a step's program in seconds: its own, if it has one, otherwise the run's (--step-timeout). Pure."""
    return step.time_limit or run.timeout


def run_program(run: Run, step: Step, argv: list[str], number: int) -> tuple[int, str]:
    """Runs one program; returns (exit code, its last lines). Its whole output is kept in the folder of the run."""
    command = [PYTHON, "-I", "-B", *argv]
    log = run.folder / f"{number:03d} {step.id} (output of {Path(argv[0]).name}).txt"
    run.folder.mkdir(parents=True, exist_ok=True)
    limit = time_limit_of(run, step)
    try:
        with open(log, "w", encoding="utf-8") as handle:
            result = subprocess.run(command, cwd=run.root, stdout=handle, stderr=subprocess.STDOUT, timeout=limit, preexec_fn=limit_memory(run.memory_bytes))
        code = result.returncode
    except subprocess.TimeoutExpired:
        code = -9
        with open(log, "a", encoding="utf-8") as handle:
            handle.write(f"\nstopped by run_pipeline.py: the time limit of {limit} seconds was reached\n")
    lines = [line for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
    return code, " // ".join(lines[-3:])[:700]


def run_step(run: Run, step: Step, number: int, skip_allowed: bool = False) -> str:
    """Runs a step (all its runs); returns 'done', 'skipped' or raises PipelineError. A dry run takes the outputs of its earlier steps as written."""
    required, optional = missing_needs(run.root, step, run.assumed)
    if required and skip_allowed and all(need.path in step.skip_without for need in required):
        run.say(f"skipped | {step.id} | {step.title} | missing: " + "; ".join(how_to_get(run.root, need) for need in required))
        return "skipped"
    if required:
        raise PipelineError(f"step {step.id} ({step.title}) cannot run: its prerequisites are missing:\n  - " + "\n  - ".join(how_to_get(run.root, need) for need in required), EXIT["prerequisite"])
    for need in optional:
        run.say(f"warning | {step.id} | absent, the step runs without it: {how_to_get(run.root, need)}")
    runs = expanded(step, run.root)
    if not runs:
        raise PipelineError(f"step {step.id} ({step.title}) has nothing to run: no statement file is on disk ({STATEMENT_ZIPS})", EXIT["prerequisite"])
    existing = sorted({path for _argv, _check, outputs in runs for path in existing_paths(run.root, outputs)
                       if str((run.root / path).resolve()) not in run.written and path not in run.assumed})
    if existing:
        if not run.set_aside:
            raise PipelineError(f"step {step.id} ({step.title}) would replace outputs that this run did not write; nothing was run. Run again with --set-aside to move them "
                                f"aside into a folder beside theirs (nothing is deleted), or move them yourself. The outputs:\n  - " + "\n  - ".join(existing[:20])
                                + (f"\n  - ... and {len(existing) - 20} more" if len(existing) > 20 else ""), EXIT["outputs exist"])
        for path in existing:
            source = run.root / path
            target = set_aside_folder(source, run.stamp, step.id) / source.name
            if run.dry_run:
                run.say(f"would set aside | {path} -> {target.relative_to(run.root)}")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                raise PipelineError(f"step {step.id}: cannot set aside {path}: {target.relative_to(run.root)} exists already", EXIT["outputs exist"])
            shutil.move(str(source), str(target))
        if not run.dry_run:
            run.say(f"set aside | {step.id} | {len(existing)} file(s) into folders named '..., set aside on {run.stamp} before step {step.id} of run_pipeline.py'")
    for index, (argv, check, outputs) in enumerate(runs, start=1):
        label = f"{step.id}" + (f" {index} of {len(runs)}" if len(runs) > 1 else "")
        if run.dry_run:
            run.say(f"would run | {label} | " + " ".join(shlex.quote(part) for part in argv))
            run.assumed.update(outputs)
            continue
        start = time.time()
        code, last = run_program(run, step, argv, number * 1000 + index if len(runs) > 1 else number)
        seconds = time.time() - start
        if code != 0:
            reason = f"the time limit of {time_limit_of(run, step)} seconds was reached" if code == -9 else f"exit code {code}"
            raise PipelineError(f"step {label} ({step.title}) failed: {reason}.\n  command: " + " ".join(shlex.quote(part) for part in argv)
                                + f"\n  its last lines: {last}\n  its whole output: {run.folder.relative_to(run.root)}", EXIT["failed"])
        empty = without_data(run.root, check)
        if empty:
            raise PipelineError(f"step {label} ({step.title}) ended without an error but wrote no data to: " + "; ".join(empty)
                                + f". Some programs do so when an input is empty or absent, or when they refuse to replace a file.\n  its last lines: {last}"
                                + f"\n  its whole output: {run.folder.relative_to(run.root)}", EXIT["empty"])
        for path in existing_paths(run.root, outputs):
            run.written.add(str((run.root / path).resolve()))
        if len(runs) == 1 or index == len(runs) or index % 10 == 0:
            run.say(f"done | {label} | {seconds:.0f} s | {last[-200:]}")
    if step.id == "3-coverage":
        guard_of_the_coverage(run, step)
    return "done"


def guarded(run: Run, step: Step, number: int, skip_allowed: bool = False) -> str:
    """run_step, with an unexpected error turned into a message that names the step."""
    try:
        return run_step(run, step, number, skip_allowed)
    except PipelineError:
        raise
    except KeyboardInterrupt:
        raise
    except Exception as error:
        run.record(traceback.format_exc())
        raise PipelineError(f"step {step.id} ({step.title}): unexpected error in run_pipeline.py: {type(error).__name__}: {error}. The traceback is in the report of the run.",
                            EXIT["unexpected"]) from error


def copy_name(path: str, check_id: str) -> str:
    """The name of the copy of a file that a check writes again, kept in the folder of the run. Pure."""
    name = Path(path).name
    suffix = Path(path).suffix
    return f"{name[:len(name) - len(suffix)]} (as it stood before the check {check_id}){suffix}"


def run_check(run: Run, check: Step, number: int) -> str:
    """Runs a check; returns 'passed', 'FAILED', 'not run' (a prerequisite is missing) or 'would run' (a dry run). Before a check that writes a file again, a copy of the
    file as it stood is kept in the folder of the run."""
    required, _optional = missing_needs(run.root, check, run.assumed)
    if required:
        run.say(f"not run | check {check.id} | its prerequisites are missing:\n  - " + "\n  - ".join(how_to_get(run.root, need) for need in required))
        return "not run"
    if run.dry_run:
        run.say(f"would check | {check.id} | " + " ".join(shlex.quote(part) for part in check.argv))
        return "would run"
    for path in existing_paths(run.root, list(check.also_writes)):
        run.folder.mkdir(parents=True, exist_ok=True)
        copy = run.folder / copy_name(path, check.id)
        shutil.copy2(run.root / path, copy)
        run.say(f"kept | check {check.id} writes {path} again; the earlier file is copied to {copy.relative_to(run.root)}")
    start = time.time()
    code, last = run_program(run, check, list(check.argv), number)
    outcome = "passed" if code == 0 else "FAILED"
    run.say(f"{outcome} | check {check.id} | {time.time() - start:.0f} s | " + (last[-300:] if code == 0 else f"exit code {code} | its last lines: {last} | its whole output: {run.folder.relative_to(run.root)}"))
    return outcome


def checks_code(outcomes: dict[str, str]) -> int:
    """The exit code of a set of checks: a failed check first, then a check that could not run. Pure."""
    if "FAILED" in outcomes.values():
        return EXIT["check failed"]
    return EXIT["prerequisite"] if "not run" in outcomes.values() else EXIT["ok"]


def checks_summary(outcomes: dict[str, str]) -> str:
    """One line on a set of checks. Pure."""
    failed = [name for name, outcome in outcomes.items() if outcome == "FAILED"]
    not_run = [name for name, outcome in outcomes.items() if outcome == "not run"]
    return f"checks {len(outcomes)} | failed {len(failed)} {failed} | not run {len(not_run)} {not_run}"


def test_programs(root: Path) -> list[Step]:
    return [Step(f"test:{path.stem.removeprefix('test_')}", "—", f"the tests of {path.stem.removeprefix('test_')}.py", (str(path.relative_to(root)),), kind="check", group="tests")
            for path in sorted((root / TOOLS).glob("test_*.py"))]


def all_checks(root: Path) -> list[Step]:
    return CHECKS + test_programs(root)


def chosen_checks(root: Path, names: list[str]) -> list[Step]:
    """Checks by name or by group (data, tests, records, documents); without names, the data checks and the tests."""
    checks = all_checks(root)
    if not names:
        return [check for check in checks if check.group in ("data", "tests")]
    chosen = []
    for name in names:
        found = [check for check in checks if check.id == name or check.group == name or (name == "tests" and check.group == "tests")]
        if not found:
            raise PipelineError(f"no check or group named '{name}'. Checks: " + ", ".join(check.id for check in checks) + ". Groups: data, tests, records, documents", EXIT["prerequisite"])
        chosen += [check for check in found if check not in chosen]
    return chosen


def steps_by_name(names: list[str], steps: list[Step]) -> list[Step]:
    """Steps named by id or by stage number, in the order of the pipeline."""
    chosen = []
    for name in names:
        found = [step for step in steps if step.id == name or step.stage == name]
        if not found:
            raise PipelineError(f"no step named '{name}'. Steps: " + ", ".join(step.id for step in steps), EXIT["prerequisite"])
        chosen += found
    return [step for step in steps if step in chosen]


def end_to_end(run: Run, steps: list[Step], keep_going: bool) -> int:
    """The main method: every local step in order, then the data checks and the tests. Returns the exit code."""
    failures, skipped = [], []
    for number, step in enumerate(steps, start=1):
        try:
            if guarded(run, step, number, skip_allowed=True) == "skipped":
                skipped.append(step.id)
        except PipelineError as error:
            run.say(f"ERROR | {error}")
            failures.append((step.id, error.code))
            if not keep_going:
                return error.code
    checks = chosen_checks(run.root, [])
    outcomes = {check.id: run_check(run, check, number) for number, check in enumerate(checks, start=900)}
    run.say(f"end | steps {len(steps)} | failed {len(failures)} | skipped {len(skipped)} {skipped} | {checks_summary(outcomes)}")
    if failures:
        return failures[0][1]
    return checks_code(outcomes)


def command_list(root: Path) -> int:
    for number, step in enumerate(STEPS, start=1):
        print(f"{number:2d} | {step.id} | stage {step.stage} | {step.kind} | {step.title} | runs: {' '.join(step.argv)}" + (" (for each statement file on disk)" if step.per_statement_file else ""))
        for need in step.needs:
            print(f"     needs{'' if need.required else ' (optional)'} | {need.path} | {need.what}")
        for path in step.writes + step.also_writes:
            print(f"     writes | {path}")
        if step.note:
            print(f"     note | {step.note}")
    for step in FETCHES:
        state = f" | price collection: {price_state_text(*price_settings(root))}" if step.id == PRICE_STEP else ""
        print(f"fetch | {step.id} | stage {step.stage} | {step.kind} | {step.title} | runs: {' '.join(step.argv)}" + state + (f" | note: {step.note}" if step.note else ""))
    for check in all_checks(root):
        print(f"check | {check.id} | group {check.group} | {check.title} | runs: {' '.join(check.argv)}" + (f" | note: {check.note}" if check.note else ""))
        for need in check.needs:
            print(f"     needs{'' if need.required else ' (optional)'} | {need.path} | {need.what}")
        for path in check.also_writes:
            print(f"     writes again (a copy of the earlier file is kept in the folder of the run) | {path}")
    print(f"heavy collection | {SWITCH.heavy_state_text(*SWITCH.heavy_settings(root))}")
    problems = order_problems([step for step in STEPS if step.kind == "local"])
    print("order | " + ("no step needs an input that only a later step writes" if not problems else "PROBLEMS: " + "; ".join(problems)))
    return EXIT["ok"]


def command_status(root: Path, names: list[str]) -> int:
    steps = steps_by_name(names, STEPS) if names else STEPS
    ready = 0
    for step in steps:
        required, optional = missing_needs(root, step)
        outputs = [path for _argv, _check, paths in expanded(step, root) for path in paths]
        there = len(existing_paths(root, outputs))
        outputs = [path for path in outputs if not is_pattern(path)] + existing_paths(root, [path for path in outputs if is_pattern(path)])
        state = "ready" if not required else ("skipped by the end-to-end run" if all(need.path in step.skip_without for need in required) else "MISSING PREREQUISITES")
        ready += not required
        print(f"{step.id} | {state} | outputs present {there} of {len(outputs)}")
        for need in required:
            print(f"     missing | {how_to_get(root, need)}")
        for need in optional:
            print(f"     absent (optional) | {how_to_get(root, need)}")
    print(f"status | steps {len(steps)} | with every required prerequisite {ready}")
    print(f"price collection | {price_state_text(*price_settings(root))}")
    print(f"heavy collection | {SWITCH.heavy_state_text(*SWITCH.heavy_settings(root))}")
    return EXIT["ok"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=("list", "status", "run", "check", "fetch", "all"))
    parser.add_argument("names", nargs="*", help="steps, stages, checks or groups")
    parser.add_argument("--set-aside", action="store_true")
    parser.add_argument("--keep-going", action="store_true")
    parser.add_argument("--from", dest="start")
    parser.add_argument("--to", dest="end")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--allow-requests", action="store_true")
    parser.add_argument("--hours", type=float, default=None, help="for the fetch step prices: the hours the price loop may take")
    parser.add_argument("--memory-gb", type=float, default=4.0)
    parser.add_argument("--step-timeout", type=int, default=3600)
    parser.add_argument("--root", default=str(VARIANT), help="another variant folder, only for the tests of this program")
    arguments = parser.parse_args(argv)
    root = Path(arguments.root).resolve()
    stamp = time.strftime("%Y-%m-%d %H.%M")
    name = f"{stamp} {arguments.command}{' ' + ' '.join(arguments.names) if arguments.names else ''}"[:200]
    folder, number = root / RUNS / name, 2
    while folder.exists():   # a run in the same minute with the same command gets a folder of its own
        folder, number = root / RUNS / f"{name} ({number})", number + 1
    run = Run(root=root, folder=folder, stamp=stamp, set_aside=arguments.set_aside, dry_run=arguments.dry_run, memory_bytes=int(arguments.memory_gb * 1024 ** 3),
              timeout=arguments.step_timeout)
    try:
        if arguments.command == "list":
            return command_list(root)
        if arguments.command == "status":
            return command_status(root, arguments.names)
        if arguments.command == "check":
            checks = chosen_checks(root, arguments.names)
            outcomes = {check.id: run_check(run, check, number) for number, check in enumerate(checks, start=1)}
            run.say(f"end | {checks_summary(outcomes)}")
            return checks_code(outcomes)
        if arguments.command == "fetch":
            if not arguments.names:
                raise PipelineError("name the fetch steps to run: " + ", ".join(step.id for step in FETCHES), EXIT["refused"])
            steps = steps_by_name(arguments.names, FETCHES)
            open_settings = None
            for step in steps:
                if step.kind == "closed":
                    raise PipelineError(f"the fetch step {step.id} is closed: {step.note}", EXIT["refused"])
                if step.id == PRICE_STEP:
                    settings, problems = price_settings(root)
                    if price_collection_state(settings, problems) != "open":
                        raise PipelineError(price_refusal(settings, problems), EXIT["refused"])
                    open_settings = settings
            if not arguments.allow_requests:
                raise PipelineError("the fetch steps send requests to outside sources; run them only with --allow-requests, after reading `API rules of the data sources.md`", EXIT["refused"])
            if open_settings is not None:
                if arguments.hours is None or not 0 < arguments.hours < float("inf"):
                    raise PipelineError("the fetch step prices needs --hours H, a number above 0: the price loop ends when its next batch would start later than H hours from now. "
                                        "No request was sent.", EXIT["prerequisite"])
                steps = [price_fetch_step(step, open_settings, arguments.hours) if step.id == PRICE_STEP else step for step in steps]
                run.say(f"price collection | open (set by: {open_settings.get('state set by')}) | queue {open_settings['queue']} | providers {open_settings['providers']} | "
                        f"second provider takes next {open_settings['second provider takes next']} | hours {arguments.hours:g} | time limit {int(arguments.hours * 3600) + PRICE_TIME_MARGIN} seconds")
            for number, step in enumerate(steps, start=1):
                guarded(run, step, number)
            run.say(f"end | fetch steps {len(steps)} | {'dry run, nothing was run' if run.dry_run else 'done'}")
            if open_settings is not None and not run.dry_run:
                run.say("next | after the price fetch: `run 14-prices 13-price-queue --set-aside`, then `check price-queue raw-files-prices columns`; "
                        f"the collection stays open until `{PRICE_SETTINGS}` says state closed again")
            return EXIT["ok"]
        local = [step for step in STEPS if step.kind == "local"]
        if arguments.command == "run":
            if not arguments.names:
                raise PipelineError("name the steps to run, or use the command all", EXIT["prerequisite"])
            steps = steps_by_name(arguments.names, STEPS)
            for number, step in enumerate(steps, start=1):
                guarded(run, step, number)
            run.say(f"end | steps {len(steps)} | done")
            return EXIT["ok"]
        ids = [step.id for step in local]
        for option, value in (("--from", arguments.start), ("--to", arguments.end)):
            if value is not None and value not in ids:
                raise PipelineError(f"{option} {value}: no such step of the end-to-end run. Its steps: " + ", ".join(ids), EXIT["prerequisite"])
        first = ids.index(arguments.start) if arguments.start else 0
        last = ids.index(arguments.end) if arguments.end else len(ids) - 1
        if first > last:
            raise PipelineError(f"--from {arguments.start} comes after --to {arguments.end} in the order of the run", EXIT["prerequisite"])
        return end_to_end(run, local[first:last + 1], arguments.keep_going)
    except PipelineError as error:
        run.say(f"ERROR | {error}")
        return error.code
    except KeyboardInterrupt:
        run.say("STOPPED by the person running it; the step in progress may have left partial outputs (see the folder of the run)")
        return EXIT["stopped"]
    except Exception as error:   # an unexpected error of this program: report it with its type and keep the traceback in the report of the run
        run.say(f"UNEXPECTED ERROR in run_pipeline.py: {type(error).__name__}: {error}. The traceback is in the report of the run.")
        run.record(traceback.format_exc())
        return EXIT["unexpected"]


if __name__ == "__main__":
    sys.exit(main())

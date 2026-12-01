#!/usr/bin/env python3
"""Tests of `current_liabilities_from_balance_sheet_lines.py` on made-up inputs (SIMULATED; no value comes from a downloaded file). Written by the AI (Claude Opus 5.5) on 2026-12-01 (decision record, entry 493).
U01 to U17 and U19 test the pure functions; U18 runs the commands targets, extract and build on a made-up statement file and company table in a temporary folder.
Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
"""
import contextlib
import csv
import io
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import current_liabilities_from_balance_sheet_lines as C  # noqa: E402

PLANT = "--plant-error" in sys.argv


def line(number, tag, label, value="", taxonomy="us-gaap", negating="0"):
    """One made-up line of a balance sheet."""
    return {"line": str(number), "tag": tag, "taxonomy": taxonomy, "label": label, "negating": negating, "value": value}


ASSETS = line(10, "Assets", "Total assets", "1000")
KIND_1 = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "TotalCurrentLiabilities", "Total current liabilities", "300", "own"), line(14, "Liabilities", "Total liabilities", "300")]
DISCONTINUED = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "Xyz", "Total current liabilities of discontinued operations", "40", "own"),
                line(14, "Liabilities", "Total liabilities", "140")]
KIND_2 = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "AccruedLiabilitiesCurrent", "Accrued liabilities", "50"),
          line(14, "AccountsPayableCurrent", "Accounts payable - related party", ""), line(15, "Liabilities", "Total liabilities", "300")]
KIND_3 = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "LongTermDebtNoncurrent", "Long-term debt", "400"), line(14, "Liabilities", "Total liabilities", "500")]
RUNNING = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "AccruedLiabilitiesCurrent", "Accrued liabilities", "50"),
           line(14, "CurrentLiabilitiesBeforeFunds", "Current liabilities before funds payable", "150", "own"), line(15, "FundsPayable", "Funds payable", "70", "own"), line(16, "Liabilities", "Total liabilities", "220")]
EQUITY_FIRST = [line(10, "Assets", "Total assets", "150", "ifrs"), line(11, "IssuedCapital", "Share capital", "10", "ifrs"), line(12, "RetainedEarnings", "Retained earnings", "90", "ifrs"),
                line(13, "Equity", "Total equity", "100", "ifrs"), line(14, "NoncurrentLeaseLiabilities", "Lease liabilities", "20", "ifrs"), line(15, "TradeAndOtherCurrentPayables", "Trade and other payables", "30", "ifrs"),
                line(16, "Liabilities", "Total liabilities", "50", "ifrs")]
NO_TOTAL = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "StockholdersEquity", "Total stockholders' equity", "900")]
NO_VALUE = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", ""), line(13, "LongTermDebtNoncurrent", "Long-term debt", "400"), line(14, "Liabilities", "Total liabilities", "500")]
CLASSIFIED = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(13, "AccruedLiabilitiesCurrent", "Accrued liabilities", "50"), line(14, "LiabilitiesCurrent", "Total current liabilities", "150"),
              line(15, "LongTermDebtNoncurrent", "Long-term debt", "400"), line(16, "Liabilities", "Total liabilities", "550")]
ONLY_CURRENT = [ASSETS, line(12, "AccountsPayableCurrent", "Accounts payable", "100"), line(14, "LiabilitiesCurrent", "Total current liabilities", "100"), line(16, "Liabilities", "Total liabilities", "100")]


def end_to_end() -> tuple:
    """targets, extract and build on a made-up company table and statement file; returns what the result table holds for the target report, and the number of check rows."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        C.OUT, C.TABLE = folder / "out", folder / "company measures by fiscal year.tsv"
        with open(C.TABLE, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(["company_number", "fiscal_year_end", "report", "date_filed", "currency", "C17_current_liabilities", "current_section_tagged_in_the_report"])
            writer.writerow(["11", "2011-12-31", "A-1", "2012-03-01", "USD", "", C.TARGET_SECTION])
            writer.writerow(["11", "2010-12-31", "A-1", "2012-03-01", "USD", "", C.TARGET_SECTION])     # the year before, from the same report
            writer.writerow(["12", "2011-12-31", "Z-9", "2012-03-01", "USD", "", "current liabilities tagged"])   # not a target
        archive_path = folder / "2012q1.zip"
        with zipfile.ZipFile(archive_path, "w") as archive:
            archive.writestr("sub.txt", "adsh\tcik\tform\tperiod\tfiled\nA-1\t11\t10-K\t20111231\t20120301\nB-2\t13\t10-K\t20111231\t20120302\nQ-3\t14\t10-Q\t20120331\t20120401\n")
            archive.writestr("pre.txt", "adsh\treport\tline\tstmt\tinpth\trfile\ttag\tversion\tplabel\tnegating\n"
                                        "A-1\t2\t1\tBS\t0\tH\tAssets\tus-gaap/2011\tTotal assets\t0\n"
                                        "A-1\t2\t2\tBS\t0\tH\tAccountsPayableCurrent\tus-gaap/2011\tAccounts payable\t0\n"
                                        "A-1\t2\t3\tBS\t0\tH\tDueToOfficerCurrent\tA-1\tDue to officer\t0\n"
                                        "A-1\t2\t4\tBS\t0\tH\tLiabilities\tus-gaap/2011\tTotal liabilities\t0\n"
                                        "A-1\t3\t1\tBS\t1\tH\tAssets\tus-gaap/2011\tTotal assets\t0\n"
                                        "B-2\t2\t1\tBS\t0\tH\tAssets\tus-gaap/2011\tTotal assets\t0\n"
                                        "B-2\t2\t2\tBS\t0\tH\tAccountsPayableCurrent\tus-gaap/2011\tAccounts payable\t0\n"
                                        "B-2\t2\t3\tBS\t0\tH\tLiabilitiesCurrent\tus-gaap/2011\tTotal current liabilities\t0\n"
                                        "B-2\t2\t4\tBS\t0\tH\tLongTermDebtNoncurrent\tus-gaap/2011\tLong-term debt\t0\n"
                                        "B-2\t2\t5\tBS\t0\tH\tLiabilities\tus-gaap/2011\tTotal liabilities\t0\n")
            archive.writestr("num.txt", "adsh\ttag\tversion\tddate\tqtrs\tuom\tsegments\tcoreg\tvalue\tfootnote\n"
                                        "A-1\tAssets\tus-gaap/2011\t20111231\t0\tUSD\t\t\t1000\t\n"
                                        "A-1\tAccountsPayableCurrent\tus-gaap/2011\t20111231\t0\tUSD\t\t\t60\t\n"
                                        "A-1\tAccountsPayableCurrent\tus-gaap/2011\t20111231\t0\tUSD\tRelatedParty=Yes;\t\t999\t\n"
                                        "A-1\tDueToOfficerCurrent\tA-1\t20111231\t0\tUSD\t\t\t40\t\n"
                                        "A-1\tLiabilities\tus-gaap/2011\t20111231\t0\tUSD\t\t\t100\t\n"
                                        "A-1\tLiabilities\tus-gaap/2011\t20111231\t0\tUSD\t\tSub Inc\t555\t\n"
                                        "A-1\tAssets\tus-gaap/2011\t20101231\t0\tUSD\t\t\t900\t\n"
                                        "A-1\tAccountsPayableCurrent\tus-gaap/2011\t20101231\t0\tUSD\t\t\t30\t\n"
                                        "A-1\tLiabilities\tus-gaap/2011\t20101231\t0\tUSD\t\t\t70\t\n"
                                        "B-2\tAssets\tus-gaap/2011\t20111231\t0\tUSD\t\t\t500\t\n"
                                        "B-2\tAccountsPayableCurrent\tus-gaap/2011\t20111231\t0\tUSD\t\t\t20\t\n"
                                        "B-2\tLiabilitiesCurrent\tus-gaap/2011\t20111231\t0\tUSD\t\t\t20\t\n"
                                        "B-2\tLongTermDebtNoncurrent\tus-gaap/2011\t20111231\t0\tUSD\t\t\t80\t\n"
                                        "B-2\tLiabilities\tus-gaap/2011\t20111231\t0\tUSD\t\t\t100\t\n")
        with contextlib.redirect_stdout(io.StringIO()):
            C.command_targets(None)
            C.command_extract(type("A", (), {"zip": str(archive_path), "quarter": "2012q1"})())
            C.command_build(type("A", (), {"overwrite": False})())
        with open(C.OUT / C.RESULT_NAME, encoding="utf-8", newline="") as handle:
            result = {(row["fiscal_year_end"], row["kind"], row["value"]) for row in csv.DictReader(handle, delimiter="\t")}
        with open(C.OUT / "check 2012q1.tsv", encoding="utf-8", newline="") as handle:
            checks = [(row["report"], row["all_lines_marked_current"], row["long_term_liabilities_shown"]) for row in csv.DictReader(handle, delimiter="\t")]
        return result, checks


kind = lambda lines: C.kind_of_the_sheet(lines)[:2]
CASES = [
    ("U01", "the quarter of a date filed", (C.quarter_of("2012-03-30"), C.quarter_of("2012-12-31"), C.quarter_of("")), ("2012q1", "2012q4", "")),
    ("U02", "a standard taxonomy by its version, a filer's own tag by its accession number", (C.taxonomy_of("us-gaap/2026"), C.taxonomy_of("0001104659-26-111390")), ("us-gaap", "own")),
    ("U03", "marked current by the tag's name, or else by the label; non-current never",
     tuple(C.is_marked_current(tag, label) for tag, label in (("AccountsPayableCurrent", "Accounts payable"), ("LongTermDebtNoncurrent", "Long-term debt"), ("ShorttermBorrowings", "Liabilities to banks"),
                                                              ("DueToRelatedParties", "Due to related parties"), ("NotesPayableRelatedParty", "Notes payable, current portion"),
                                                              ("Xyz", "Current portion of long-term debt"), ("Xyz", "Non-current lease liability"), ("OtherLiabilities", "Other liabilities"))),
     (True, False, True, False, True, True, False, False)),
    ("U19", "not current: a long-term part net of or less its current portion, by label or by the tag's name; a label that says long-term and nothing current, whatever the tag; still current: a current portion of long-term debt",
     tuple(C.is_marked_current(tag, label) for tag, label in (("LongTermNotesPayable", "Notes payable, net of current portion"), ("LoansPayableToBank", "Bank loan, less current maturities"),
                                                              ("LongTermContractAcquisitionCostsPayableNetOfCurrentPortion", "Long-term contract acquisition costs payable"),
                                                              ("DueToRelatedPartiesCurrent", "Long-term advances from related party"), ("LongTermDebtCurrent", "Current portion of long-term debt"),
                                                              ("Xyz", "Long-term debt, current portion"), ("LongTermDebtExcludingCurrentMaturities", "Long-term debt"))),
     (False, False, False, False, True, True, False)),
    ("U04", "a subtotal by its label", (C.is_subtotal("Total accounts payable"), C.is_subtotal("Accounts payable, total"), C.is_subtotal("Accounts payable")), (True, True, False)),
    ("U05", "a negated label shows the negative of the value", (C.shown(5.0, "1"), C.shown(5.0, "0")), (-5.0, 5.0)),
    ("U06", "kind 1: a line labelled total current liabilities under the filer's own tag", kind(KIND_1), (C.KINDS[0], 300.0)),
    ("U07", "kind 1 is not taken from a total of discontinued operations; its line is marked current by its label, so the sheet is kind 2", kind(DISCONTINUED), (C.KINDS[1], 140.0)),
    ("U08", "kind 2: all lines marked current, one without a value of its own (a dimension); the value is total liabilities", kind(KIND_2), (C.KINDS[1], 300.0)),
    ("U09", "kind 2's note: the lines with a value sum to 150, one line without a value", C.kind_of_the_sheet(KIND_2)[4], "total liabilities 300.00; the lines with a value sum to 150.00; 1 line(s) without a value of their own at the date"),
    ("U10", "kind 3: a long-term line is left out; the lower bound is the current line", C.kind_of_the_sheet(KIND_3)[:4], (C.KINDS[2], 100.0, ["AccountsPayableCurrent (Accounts payable)"], ["LongTermDebtNoncurrent (Long-term debt)"])),
    ("U11", "a subtotal without the word total is found by its value and not summed", kind(RUNNING), (C.KINDS[2], 150.0)),
    ("U12", "equity shown first: the liabilities start after total equity", C.kind_of_the_sheet(EQUITY_FIRST)[:4], (C.KINDS[2], 30.0, ["TradeAndOtherCurrentPayables (Trade and other payables)"], ["NoncurrentLeaseLiabilities (Lease liabilities)"])),
    ("U13", "no line of total liabilities: no value", C.kind_of_the_sheet(NO_TOTAL)[::4], ("", "no line of total liabilities after total assets on the balance sheet")),
    ("U14", "no line marked current with a value: no value", (C.kind_of_the_sheet(NO_VALUE)[0], C.kind_of_the_sheet(NO_VALUE)[4]), ("", "no line of the liabilities is marked current and has a value")),
    ("U15", "the check of a classified sheet: two lines to the total sum to it; not all lines marked; long-term liabilities shown",
     {key: C.check_of_the_sheet(CLASSIFIED)[key] for key in ("lines_to_the_total", "sum_of_the_lines_to_the_total", "all_lines_marked_current", "long_term_liabilities_shown", "sum_of_the_lines_marked_current")},
     {"lines_to_the_total": "2", "sum_of_the_lines_to_the_total": "150.00", "all_lines_marked_current": "no", "long_term_liabilities_shown": "yes", "sum_of_the_lines_marked_current": "150.00"}),
    ("U16", "the check of a sheet with current liabilities only: all lines marked, no long-term liabilities; a sheet without a standard total is not checked",
     ({key: C.check_of_the_sheet(ONLY_CURRENT)[key] for key in ("all_lines_marked_current", "long_term_liabilities_shown")}, C.check_of_the_sheet(KIND_2)), ({"all_lines_marked_current": "yes", "long_term_liabilities_shown": "no"}, None)),
    ("U17", "the balance sheet of a filing: the lowest report number that holds total assets",
     C.main_sheet({"7": [(1, "Assets", "us-gaap", "Total assets", "0")], "4": [(1, "Cash", "us-gaap", "Cash", "0")], "5": [(1, "Xyz", "own", "Total assets", "0")]}), "5"),
    ("U18", "targets, extract and build end to end: two fiscal years of one report, kind 2 at both dates (the own-tag line valued in 2011, without a value in 2010; the segment and co-registrant values left out); the checked filing B-2",
     end_to_end(), ({("2011-12-31", C.KINDS[1], "100.00"), ("2010-12-31", C.KINDS[1], "70.00")}, [("B-2", "no", "yes")])),
]
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 5:
        expected = (C.KINDS[1], 300.0)
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)

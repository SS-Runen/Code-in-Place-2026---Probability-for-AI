#!/usr/bin/env python3
"""Tests of `price_collection.py` on made-up inputs (SIMULATED; no value comes from a downloaded file, no request is made). Written by the AI (Claude Fable 5.2) on 2026-11-27.

The fetch loop is run against a stand-in for the download gate that writes a small made-up price file into a temporary folder; the real gate, the real key and the real folders are not touched.
Prints labels and data only. With `--plant-error` one expected value is made wrong, to show that the tests can fail.
Added 2026-12-02 by the AI (Claude Opus 5.5) at the student's answer "Yes, add the guard" (decision record, entry 525): the tests of fetching read a made-up
`Price collection settings.tsv` in the temporary folder that says open; T44 to T47 test the switch (closed, absent, closed during a run). The variant's own settings file is not read.
"""
import calendar
import contextlib
import io
import itertools
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price_collection as P  # noqa: E402

PLANT = "--plant-error" in sys.argv
WEIGHTS = {"economy": 0.2, "industry": 0.05}
SETTINGS_TEXT = ("setting\tvalue\tallowed values\twhat the value does\tset by\nstate\topen\t\t\tthe tests (made up)\nqueue\tProcessed data/Price collection/price queue.tsv\t\t\t\n"
                 "second provider takes next\tno\t\t\t\nproviders\tTiingo,Alpha Vantage\t\t\t\n")   # a made-up switch that says open (added 2026-12-02, entry 525)


def unit(identifier: str, economy: str, industry: str, count: float = 1.0, cost: int = 1) -> dict:
    return {"id": identifier, "levels": (economy, industry), "count": count, "cost": cost}


def plain_greedy(units: list[dict], weights: dict) -> list[str]:
    """The same rule without the heap: at each step every remaining unit is evaluated anew."""
    left, taken, filled = list(units), [], {}
    while left:
        best = max(left, key=lambda item: (P.gain(item["levels"], item["count"], filled, weights) / item["cost"], -P.keyed_fraction(item["id"])))
        left.remove(best)
        taken.append(best["id"])
        for feature, level in zip(weights, best["levels"]):
            filled[(feature, level)] = filled.get((feature, level), 0.0) + best["count"]
    return taken


MADE_UP = [unit(f"{index}", economy, industry, count, cost) for index, (economy, industry, count, cost) in enumerate(itertools.product(("US", "US", "US", "CN", "JP"), ("making", "finance"), (1.0, 1.8), (1, 2)))]
between, within = P.variance_components({"a": [1.0, 1.0], "b": [3.0, 3.0]})
flat = P.variance_components({"a": [1.0, 3.0], "b": [1.0, 3.0]})
now = time.mktime((2026, 11, 27, 16, 0, 0, 0, 0, -1))
requests = [(now - 60, "AAA", True), (now - 7200, "BBB", True), (now - 40 * 86400, "CCC", True), (now - 100, "AAA", False)]
order = [found["id"] for found, _gain in P.greedy_order([unit("u1", "US", "making"), unit("u2", "US", "making"), unit("c1", "CN", "making")], WEIGHTS)]
with_cost = [found["id"] for found, _gain in P.greedy_order([unit("two", "JP", "finance", cost=2), unit("one", "JP", "finance", cost=1)], WEIGHTS)]
after = [found["id"] for found, _gain in P.greedy_order([unit("u9", "US", "making"), unit("c9", "CN", "making")], WEIGHTS, already=[unit("x", "CN", "making", 5.0)])]

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    prices = root / "monthly prices ZZZ 1990-01-01 to 2026-11-27.csv"
    prices.write_text("date,close,adjClose\n" + "".join(f"{year}-{month:02d}-28,1,{value}\n" for year, values in ((2010, (5, 10)), (2011, (11, 12)), (2012, (9, 8)), (2013, (20, 30)), (2014, (31, 29))) for month, value in zip((6, 12), values)), encoding="utf-8")
    outcome = P.price_outcome(prices)
    short = root / "monthly prices YYY 1990-01-01 to 2026-11-27.csv"
    short.write_text("date,close,adjClose\n2010-12-31,1,1\n2011-12-30,1,2\n", encoding="utf-8")
    too_short = P.price_outcome(short)

    # the fetch loop against a stand-in gate, in a made-up project folder
    downloads, out = root / "Data downloads", root / "Processed data" / "Price collection"
    (downloads / "Tiingo").mkdir(parents=True)
    out.mkdir(parents=True)
    (downloads / "Tiingo" / "monthly prices OLD 1990-01-01 to 2026-11-01.csv").write_text("date,close,adjClose\n", encoding="utf-8")
    header = root / "header.txt"
    header.write_text("Authorization: made-up\n", encoding="utf-8")
    stand_in = root / "stand_in_gate.py"
    stand_in.write_text(
        "import sys\nfrom pathlib import Path\n"
        "arguments = sys.argv[1:]\nname = arguments[arguments.index('--name') + 1]\nsource = arguments[arguments.index('--source') + 1]\n"
        "assert ('--auth-header-file' in arguments) != ('--key-in-address-file' in arguments) and '--skip-size-request' in arguments\n"
        "assert ('KEY_FROM_FILE' in arguments[arguments.index('--url') + 1]) == ('--key-in-address-file' in arguments)\n"
        f"folder = Path({str(downloads)!r}) / source\n"
        "folder.mkdir(parents=True, exist_ok=True)\n"
        f"settings = Path({str(root / 'Price collection settings.tsv')!r})\n"
        "if ' CLOSER ' in name:  # the made-up switch is closed while this request is answered, as if the student closed it during a run\n"
        "    settings.write_text(settings.read_text(encoding='utf-8').replace('state\\topen', 'state\\tclosed'), encoding='utf-8')\n"
        "if ' BAD ' in name:\n    print('refused | made-up failure')\n    sys.exit(3)\n"
        "content = 'date,close,adjClose\\n'\n"
        "if source == 'Alpha Vantage':\n"
        "    content = '{\"Information\": \"made-up note on the daily limit\"}' if ' LIM ' in name else '{\"Error Message\": \"made-up\"}' if ' NOS ' in name else 'timestamp,open,high,low,close,adjusted close,volume,dividend amount\\n2020-01-31,1,1,1,1,1,1,0\\n'\n"
        "if source == 'Tiingo' and ' TLIM ' in name:\n    content = 'Error: You have run over your monthly allocation of symbols.'\n"
        "(folder / name).write_text(content, encoding='utf-8')\nprint(f'accepted | {source}/{name} | 20 bytes | sha256 made-up')\n", encoding="utf-8")
    queue_rows = [{"rank": 1, "company_number": "1", "state": "to fetch", "symbols_to_fetch": "OLD, NEW1", "symbols_to_fetch_so_far": 2, "percent_of_F_so_far": ""},
                  {"rank": 2, "company_number": "2", "state": "to fetch", "symbols_to_fetch": "BAD", "symbols_to_fetch_so_far": 3, "percent_of_F_so_far": ""},
                  {"rank": 3, "company_number": "3", "state": "to fetch", "symbols_to_fetch": "NEW2, NEW3", "symbols_to_fetch_so_far": 5, "percent_of_F_so_far": "100.00"}]
    saved = (P.OUT, P.DOWNLOADS, P.TIINGO_HEADER_FILE, P.LIMITS)
    P.OUT, P.DOWNLOADS, P.TIINGO_HEADER_FILE = out, downloads, header
    saved_settings_folder, P.SETTINGS_FOLDER = P.SETTINGS_FOLDER, root
    switch_file = root / "Price collection settings.tsv"
    switch_file.write_text(SETTINGS_TEXT, encoding="utf-8")
    P.write_table(out / "price queue.tsv", queue_rows, False)
    dry = P.main(["fetch", "--max-requests", "5", "--gate", str(stand_in)])
    after_dry = sorted(path.name for path in (downloads / "Tiingo").iterdir()), (out / "fetch log.tsv").exists()
    ran = P.main(["fetch", "--max-requests", "3", "--run", "--pause", "0", "--gate", str(stand_in)])
    log_rows = list(P.table(out / "fetch log.tsv"))
    fetched = sorted(path.name.split(" ")[2] for path in (downloads / "Tiingo").iterdir())
    P.LIMITS = {**saved[3], "Tiingo": (4, 50, 1000)}  # OLD, NEW1 and NEW2 count as this month's symbols (BAD too, by the stricter reading): nothing is left
    capped = P.main(["fetch", "--max-requests", "5", "--run", "--pause", "0", "--gate", str(stand_in)])
    log_after_cap = len(list(P.table(out / "fetch log.tsv")))
    span_found, span_empty = P.file_span(prices), P.file_span(downloads / "Tiingo" / "monthly prices OLD 1990-01-01 to 2026-11-01.csv")
    no_row_file = root / "an empty answer.csv"
    no_row_file.write_text("[]", encoding="utf-8")
    rows_found = (P.holds_a_row(prices), P.holds_a_row(no_row_file), P.holds_a_row(downloads / "Tiingo" / "monthly prices OLD 1990-01-01 to 2026-11-01.csv"))
    # the second provider: the first symbol is left to Tiingo (one new symbol is still free there this month); a symbol that is not current in the key is passed over, also where its company has a current listing (ENDED2 beside GOOD); the batch ends at the note on the limit
    key_file = root / "key.txt"
    key_file.write_text("made-up\n", encoding="utf-8")
    saved_key, P.ALPHA_VANTAGE_KEY_FILE = P.ALPHA_VANTAGE_KEY_FILE, key_file
    P.LIMITS = {"Tiingo": (5, 50, 1000), "Alpha Vantage": (None, None, 25)}
    second_rows = [{"rank": rank, "company_number": str(rank), "state": "to fetch", "listing": "current ticker", "symbols_to_fetch": symbols, P.CURRENT_COLUMN: current, "symbols_to_fetch_so_far": rank, "percent_of_F_so_far": ""}
                   for rank, (symbols, current) in enumerate((("AAA", "AAA"), ("ENDED", ""), ("NOS", "NOS"), ("ENDED2, GOOD", "GOOD"), ("LIM", "LIM"), ("LATER", "LATER")), start=1)]
    P.write_table(out / "price queue.tsv", second_rows, True)
    second = P.main(["fetch", "--max-requests", "9", "--run", "--pause", "0", "--provider", "Alpha Vantage", "--gate", str(stand_in)])
    second_log = [(row["symbol"], row["outcome"]) for row in P.table(out / "fetch log.tsv") if row["provider"] == "Alpha Vantage"]
    second_files = sorted(P.files_on_disk("Alpha Vantage"))
    again = P.provider_plan("Alpha Vantage", second_rows)
    # the paced loop: one batch at Tiingo takes the one symbol that is still free this month, then nothing is left inside the limits and the loop ends without waiting
    P.LIMITS = {"Tiingo": (5, 50, 1000), "Alpha Vantage": (None, None, 3)}
    loop = P.main(["collect", "--hours", "0", "--no-rebuild", "--pause", "0", "--gate", str(stand_in)])
    loop_log = [(row["provider"], row["symbol"], row["outcome"]) for row in P.table(out / "fetch log.tsv")][-1]
    # a note on a limit from the first provider (the stand-in writes one for the symbol TLIM): it is logged as "limit", it is no price file, the batch ends before the next symbol, and the symbol stays wanted;
    # a second request on the same day gets a file name of its own, because the first answer is kept under the usual name
    P.LIMITS = {"Tiingo": (50, 50, 1000), "Alpha Vantage": (None, None, 3)}
    limit_rows = [{"rank": 1, "company_number": "1", "state": "to fetch", "symbols_to_fetch": "TLIM, AFTER", "symbols_to_fetch_so_far": 2, "percent_of_F_so_far": ""}]
    P.write_table(out / "price queue.tsv", limit_rows, True)
    limited = P.main(["fetch", "--max-requests", "5", "--run", "--pause", "0", "--gate", str(stand_in)])
    limit_log = [(row["symbol"], row["outcome"]) for row in P.table(out / "fetch log.tsv")][-1]
    limit_state = ("TLIM" in P.files_on_disk("Tiingo"), [symbol for _rank, _company, symbol in P.provider_plan("Tiingo", limit_rows)])
    time.sleep(1.1)
    limited_again = P.main(["fetch", "--max-requests", "5", "--run", "--pause", "0", "--gate", str(stand_in)])
    limit_files = len(list((downloads / "Tiingo").glob("monthly prices TLIM *")))
    # the switch (added 2026-12-02, entry 525): no request while the made-up `Price collection settings.tsv` does not say open
    P.write_table(out / "price queue.tsv", [{"rank": 1, "company_number": "1", "state": "to fetch", "symbols_to_fetch": "CLOSER, AFTER1", "symbols_to_fetch_so_far": 2, "percent_of_F_so_far": ""}], True)
    rows_before, files_before = len(list(P.table(out / "fetch log.tsv"))), sorted(path.name for path in (downloads / "Tiingo").iterdir())
    switch_file.write_text(SETTINGS_TEXT.replace("state\topen", "state\tclosed"), encoding="utf-8")
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        closed_fetch = P.main(["fetch", "--max-requests", "5", "--run", "--pause", "0", "--gate", str(stand_in)])
        closed_collect = P.main(["collect", "--hours", "0", "--no-rebuild", "--pause", "0", "--gate", str(stand_in)])
        closed_dry = P.main(["fetch", "--max-requests", "5", "--gate", str(stand_in)])
    closed_printed = printed.getvalue()
    after_closed = (len(list(P.table(out / "fetch log.tsv"))) - rows_before, sorted(path.name for path in (downloads / "Tiingo").iterdir()) == files_before)
    switch_file.unlink()
    with contextlib.redirect_stdout(io.StringIO()):
        absent_collect = P.main(["collect", "--hours", "0", "--no-rebuild", "--pause", "0", "--gate", str(stand_in)])
        absent_fetch = P.main(["fetch", "--max-requests", "5", "--run", "--pause", "0", "--gate", str(stand_in)])
    after_absent = len(list(P.table(out / "fetch log.tsv"))) - rows_before
    switch_file.write_text(SETTINGS_TEXT, encoding="utf-8")
    open_reason = P.collection_closed()
    closing = P.main(["fetch", "--max-requests", "5", "--run", "--pause", "0", "--gate", str(stand_in)])
    closing_log = [(row["symbol"], row["outcome"]) for row in P.table(out / "fetch log.tsv")][rows_before:]
    closed_reason = P.collection_closed()
    P.SETTINGS_FOLDER = saved_settings_folder
    P.OUT, P.DOWNLOADS, P.TIINGO_HEADER_FILE, P.LIMITS = saved
    P.ALPHA_VANTAGE_KEY_FILE = saved_key
    made_up_prices = root / "monthly prices QQQ whole history fetched 2026-11-27 16.00.00.csv"
    made_up_prices.write_text("timestamp,open,high,low,close,adjusted close,volume,dividend amount\n2011-12-30,1,1,1,9,4.5,10,0\n2010-12-31,1,1,1,8,4.0,10,0\nnot a date,1,1,1,x,x,1,0\n", encoding="utf-8")
    second_format = P.month_end_prices(made_up_prices)

AT = calendar.timegm  # moments built from dates in UTC, so that the tests of the month do not depend on the time zone of the computer
NOVEMBER = [(AT((2026, 11, 10, 12, 0, 0)), "AAA", True), (AT((2026, 11, 20, 12, 0, 0)), "BBB", True), (AT((2026, 11, 30, 23, 30, 0)), "CCC", True)]
TOO_EARLY = NOVEMBER + [(AT((2026, 12, 1, 0, 10, 0)), "DDD", True)]  # asked for when December had begun on the UTC clock only


def company(identifier: str, at_provider: list[str], other: tuple = (), key_spans: dict | None = None, symbols: list[str] | None = None) -> dict:
    """A made-up company in the form of `covered_companies`."""
    return {"id": identifier, "side": "training", "home_economy": "US", "industry_division": "making", "size": "s", "kind": "k", "listing": "l", "periods": 3, "symbols": list(at_provider) + list(other) if symbols is None else symbols,
            "at_provider": list(at_provider), "other_holder_at_provider": list(other), "current_symbols": [], "key_spans": key_spans or {}, "provider_spans": {}}


SPANS = {"HELD": ("2015-01-30", "2020-12-31"), "LATER": ("2021-03-31", "2022-12-30"), "EMPTY": None}
GROUPS = P.units_of([company("done", ["HELD"], key_spans={"HELD": [("2014-06-01", "2019-01-01")]}), company("todo", ["HELD", "NEW"], key_spans={"HELD": [("", "")], "NEW": [("", "")]}),
                     company("other dates", ["LATER"], key_spans={"LATER": [("2000-10-18", "2018-06-08")]}), company("empty file", ["EMPTY"], key_spans={"EMPTY": [("", "")]}),
                     company("list only for others", [], other=("GONE",), key_spans={"GONE": [("2001-01-01", "2005-01-01")]}), company("outside the list", [], symbols=["ELSE"]), company("no symbol", [], symbols=[]),
                     company("two rows", ["LATER"], key_spans={"LATER": [("2000-10-18", "2018-06-08"), ("", "")]})], 0.5, SPANS)
CURRENT_AND_EMPTY = {**company("empty file, current symbol", ["EMPTY"], key_spans={"EMPTY": [("", "")]}), "current_symbols": ["EMPTY"]}
OPEN_AT_SECOND = ([(found["id"], found["missing"]) for found in P.units_of([CURRENT_AND_EMPTY], 0.5, SPANS)[1]], [found["id"] for found in P.units_of([CURRENT_AND_EMPTY], 0.5, SPANS, {"EMPTY"})[3]])
FLAGGED = P.unserved_rows([(found, "made-up state") for group in GROUPS for found in group], {"HELD": Path("Tiingo/h.csv"), "LATER": Path("Tiingo/l.csv"), "EMPTY": Path("Tiingo/e.csv")}, SPANS)

CASES = [
    ("T31", "whose prices a file holds: spans that share a day fit; an empty date sets no bound; a row of the key without dates fits every span; no span fits nothing; no row of the key fits nothing",
     (P.spans_overlap("2021-03-16", "2022-12-23", "2000-10-18", "2018-06-08"), P.spans_overlap("2025-05-20", "2026-11-24", "2007-11-01", "2025-05-20"), P.spans_overlap("2021-01-01", "", "", "2020-12-31"), P.spans_overlap("", "", "2001-01-01", "2002-01-01"),
      P.holds_the_company(("2021-03-31", "2022-12-30"), [("2000-10-18", "2018-06-08")]), P.holds_the_company(("2025-05-30", "2026-11-30"), [("2007-11-01", "2025-05-20"), ("", "")]), P.holds_the_company(None, [("", "")]), P.holds_the_company(("2021-03-31", "2022-12-30"), [])),
     (False, True, False, True, False, True, False, False)),
    ("T32", "companies split by whose prices the files hold: prices on disk (also by a second row of the key without dates); to fetch, with the symbol that is missing; a symbol only outside the list; without prices of their own (other dates, an empty file, the list holds the symbol only for others); a company without a symbol is in no list",
     ([found["id"] for found in GROUPS[0]], [(found["id"], found["missing"]) for found in GROUPS[1]], [found["id"] for found in GROUPS[2]], [found["id"] for found in GROUPS[3]]),
     (["done", "two rows"], [("todo", ["NEW"])], ["outside the list"], ["other dates", "empty file", "list only for others"])),
    ("T33", "the flag for prices that are not the company's: one row per pair with its reason, none for a symbol that is held or still to fetch",
     [(row["company_number"], row["symbol"], "other dates" if "other dates" in row["reason"] else "no row" if "no row of prices" in row["reason"] else "not asked" if row["reason"].startswith("not asked for") else "?", row["file_on_disk"]) for row in FLAGGED],
     [("other dates", "LATER", "other dates", "Tiingo/l.csv"), ("empty file", "EMPTY", "no row", "Tiingo/e.csv"), ("list only for others", "GONE", "not asked", "")]),
    ("T36", "a current symbol whose file holds no row of prices is still to fetch (the second provider is open for it); once the second provider gave it up, the company is without prices of its own",
     OPEN_AT_SECOND, ([("empty file, current symbol", ["EMPTY"])], ["empty file, current symbol"])),
    ("T37", "a line after the first one: a file of prices holds a row; a file with the two characters [] and a file with a header only hold none", rows_found, (True, False, False)),
    ("T34", "dates of a price file:first and last date of its rows of prices; none for a file with a header only", (span_found, span_empty), (("2010-06-28", "2014-12-28"), None)),
    ("T35", "second provider, the rule alone: only symbols of the column of current symbols, each once, none on disk, none reserved for the first provider; a row without the column gives nothing",
     P.symbols_for_second_provider([{"rank": 1, "company_number": "1", "symbols_to_fetch": "OLD1, CUR1", P.CURRENT_COLUMN: "CUR1"}, {"rank": 2, "company_number": "2", "symbols_to_fetch": "CUR1, CUR2, CUR3, CUR4", P.CURRENT_COLUMN: "CUR1, CUR2, CUR3, CUR4"},
                                    {"rank": 3, "company_number": "3", "symbols_to_fetch": "OLD3"}], {"CUR2"}, {"CUR3"}), [("1", "1", "CUR1"), ("2", "2", "CUR4")]),
    ("T01","variance between two groups that differ and have no spread inside", (round(between, 9), round(within, 9)), (2.0, 0.0)),
    ("T02", "no variance between groups with equal means", round(flat[0], 9), 0.0),
    ("T03", "share between the groups", round(P.share_between({"a": [0.0, 2.0], "b": [4.0, 6.0]}), 6), round(7.0 / 9.0, 6)),
    ("T04", "effective count: one period counts 1; no correlation counts every period; full correlation counts 1; no period counts 0",
     (P.effective_count(1, 0.5), P.effective_count(10, 0.0), P.effective_count(10, 1.0), P.effective_count(0, 0.5), round(P.effective_count(15, 0.5), 6)), (1.0, 10.0, 1.0, 0.0, 1.875)),
    ("T05", "half point of a weight", (P.half_point(0.2), P.half_point(0.5)), (4.0, 1.0)),
    ("T06", "the gain falls as a level fills", P.gain(("US", "making"), 1.0, {}, WEIGHTS) > P.gain(("US", "making"), 1.0, {("economy", "US"): 3.0, ("industry", "making"): 3.0}, WEIGHTS) > 0, True),
    ("T07", "the gain of the first company equals F of that company alone", round(P.gain(("US", "making"), 1.0, {}, WEIGHTS), 12), round(P.objective([unit("a", "US", "making")], WEIGHTS), 12)),
    ("T08", "an empty level is taken before a second company of a filled one", order.index("c1") < max(order.index("u1"), order.index("u2")), True),
    ("T09", "of two equal companies the one that costs fewer symbols comes first", with_cost, ["one", "two"]),
    ("T10", "the lazy order equals the order that evaluates every company at every step", [found["id"] for found, _gain in P.greedy_order(MADE_UP, WEIGHTS)], plain_greedy(MADE_UP, WEIGHTS)),
    ("T11", "companies already fetched fill their levels before the first choice", after, ["u9", "c9"]),
    ("T12", "F of the whole does not depend on the order", round(P.objective(MADE_UP, WEIGHTS), 12), round(P.objective(list(reversed(MADE_UP)), WEIGHTS), 12)),
    ("T13", "allowance: the month counts different symbols of this calendar month, answered or not", P.allowance(now, requests, (500, 50, 1000)), {"new symbols this month": 498, "requests this hour": 48, "requests today": 997, "requests now": 48}),
    ("T14", "allowance: each limit can be the one that binds; never below zero", (P.allowance(now, requests, (2, 50, 1000))["requests now"], P.allowance(now, requests, (500, 2, 1000))["requests now"], P.allowance(now, requests, (500, 50, 3))["requests now"],
                                                                                 P.allowance(now, requests, (None, None, 25))["requests now"]), (0, 0, 0, 22)),
    ("T15", "months for a number of symbols", (P.months_for(0, 500), P.months_for(500, 500), P.months_for(501, 500), P.months_for(10369, 500)), (0, 1, 2, 21)),
    ("T16", "price outcome: share of years whose last adjusted price rose (2011 up, 2012 down, 2013 up, 2014 down)", outcome, 0.5),
    ("T17", "price outcome: none with fewer than three year-to-year steps", too_short, None),
    ("T18", "size bucket", (P.size_bucket("5e6"), P.size_bucket("1e10"), P.size_bucket(""), P.size_bucket("x")), ("below 10 million", "10 billion or more", "not on file", "not on file")),
    ("T19", "dry run: exit 0, no file fetched, no log written", (dry, after_dry), (0, (["monthly prices OLD 1990-01-01 to 2026-11-01.csv"], False))),
    ("T20", "run of at most 3 requests: a symbol on disk is not asked for again; a failed request is logged and the run goes on",
     (ran, [(row["symbol"], row["outcome"]) for row in log_rows], fetched), (0, [("NEW1", "accepted"), ("BAD", "failed"), ("NEW2", "accepted")], ["NEW1", "NEW2", "OLD"])),
    ("T21", "a run with the month's symbols used up makes no request", (capped, log_after_cap), (0, 3)),
    ("T22", "second provider: the symbol Tiingo can still take and the symbols that are not current in the key are passed over (also the ended symbol of a company with a current listing); an answer without prices is not a price file; the batch ends at the note on the limit",
     (second, second_log, second_files), (0, [("NOS", "no such symbol"), ("GOOD", "accepted"), ("LIM", "limit")], ["GOOD"])),
    ("T25", "second provider: a symbol it does not know is not asked for again", [symbol for _rank, _company, symbol in again], ["LIM", "LATER"]),
    ("T26", "kind of an answer of the second provider", (P.answer_kind("timestamp,open,high,low,close,adjusted close,volume,dividend amount\n"), P.answer_kind(' {\n "Error Message": "x"}'), P.answer_kind('{"Information": "x"}'), P.answer_kind('{"Note": "x"}'), P.answer_kind("<html>")),
     ("prices", "no such symbol", "limit", "limit", "other")),
    ("T27", "seconds until requests are free under a moving window", (P.seconds_until_free(1000.0, [100.0, 200.0, 300.0], 3, 3, 3600.0), P.seconds_until_free(1000.0, [100.0, 200.0, 300.0], 3, 1, 3600.0), P.seconds_until_free(1000.0, [100.0, 200.0, 300.0], 5, 2, 3600.0),
                                                                    P.seconds_until_free(5000.0, [100.0, 200.0, 300.0], 3, 3, 3600.0)), (2900.0, 2700.0, 0.0, 0.0)),
    ("T28", "seconds until the next batch: none when nothing is wanted; a whole batch waits for the hour to clear; a daily limit alone",
     (P.seconds_until_batch(now, requests, (500, 50, 1000), 0), P.seconds_until_batch(now, requests, (500, 50, 1000), 500), P.seconds_until_batch(now, requests, (None, None, 25), 3),
      P.seconds_until_batch(now, requests, (None, None, 3), 3)), (None, 3540.0, 0.0, 86400.0 - 60.0)),
    ("T38", "a month's symbols on every clock by which a provider may count (UTC, Eastern, Pacific), limit 3: none left on 30 November; none while one clock still shows November; all 3 once December has begun on all three; a request made in between counts in the month of each clock",
     tuple(P.allowance(moment, history, (3, None, None))["new symbols this month"] for moment, history in ((AT((2026, 11, 30, 23, 45, 0)), NOVEMBER), (AT((2026, 12, 1, 0, 30, 0)), NOVEMBER), (AT((2026, 12, 1, 6, 0, 0)), NOVEMBER),
                                                                                                             (AT((2026, 12, 1, 8, 30, 0)), NOVEMBER), (AT((2026, 12, 1, 8, 30, 0)), TOO_EARLY))), (0, 0, 0, 3, 2)),
    ("T39", "the wait when a month's symbols are used up: until the new month has begun on the last clock that is used up, and a minute more; no wait once it has begun on all; the month after December is January of the next year; the month of a moment on the Eastern clock",
     (P.seconds_until_batch(AT((2026, 11, 30, 23, 45, 0)), NOVEMBER, (3, 50, 1000), 5), P.seconds_until_batch(AT((2026, 12, 1, 6, 0, 0)), NOVEMBER, (3, 50, 1000), 5), P.seconds_until_batch(AT((2026, 12, 1, 8, 30, 0)), NOVEMBER, (3, 50, 1000), 5),
      P.next_month_start(AT((2026, 12, 31, 23, 0, 0)), 0) == AT((2027, 1, 1, 0, 0, 0)), P.next_month_start(AT((2026, 12, 31, 23, 0, 0)), -8) == AT((2027, 1, 1, 8, 0, 0)), P.month_label(AT((2026, 12, 1, 3, 0, 0)), -5)),
     (8 * 3600.0 + 15 * 60.0 + 60.0, 2 * 3600.0 + 60.0, 0.0, True, True, "2026-11")),
    ("T40", "kind of an answer of the first provider: its price table; its empty answer; a note on a limit; anything else",
     (P.tiingo_answer_kind("date,close,high,low,open,volume,adjClose\n2015-10-30,1,1,1,1,1,1\n"), P.tiingo_answer_kind("[]"), P.tiingo_answer_kind('{"detail":"Error: You have run over your monthly request allocation."}'), P.tiingo_answer_kind("<html>")),
     ("prices", "empty", "limit", "other")),
    ("T41", "a note on a limit from the first provider: logged as limit; no price file; the batch ends before the next symbol; the symbol stays wanted; a second request on the same day gets a file name of its own",
     (limited, limit_log, limit_state, limited_again, limit_files), (0, ("TLIM", "limit"), (False, ["TLIM", "AFTER"]), 0, 2)),
    ("T29", "the paced loop ends by itself when nothing is left inside the limits, after taking what was free", (loop, loop_log), (0, ("Tiingo", "AAA", "accepted"))),
    ("T30", "prices of the second provider's form are read; a row without a number is left out", second_format, [("2011-12-30", 4.5), ("2010-12-31", 4.0)]),
    ("T24", "symbols wanted: in the order of the queue, each once, none that is on disk",
     P.symbols_wanted([{"rank": 1, "company_number": "1", "symbols_to_fetch": "AAA, BBB"}, {"rank": 2, "company_number": "2", "symbols_to_fetch": "BBB, CCC"}, {"rank": 3, "company_number": "3", "symbols_to_fetch": ""}], {"AAA"}),
     [("1", "1", "BBB"), ("2", "2", "CCC")]),
    ("T23", "keyed fraction: the same text gives the same number in [0, 1)", (P.keyed_fraction("a") == P.keyed_fraction("a"), 0 <= P.keyed_fraction("a") < 1, P.keyed_fraction("a") != P.keyed_fraction("b")), (True, True, True)),
]
# added 2026-11-30 (decision record, entry 461): the outcomes read each fiscal year under the period in which it was accrued, and pair a fiscal year only with its fiscal year before, in one currency
with tempfile.TemporaryDirectory() as profit_folder:
    made_up = Path(profit_folder) / "profit.tsv"
    line = lambda company, end, profit, unit, accrued, before: f"{company}\t{end}\t{profit}\t{unit}\t{accrued}\t{before}\n"
    made_up.write_text("company_number\tfiscal_year_end\tprofit\tunit\tyear_of_accrual\tfiscal_year_before\n"
                       + line("1", "2010-12-31", "5", "USD", "2010", "") + line("1", "2011-01-01", "-1", "USD", "2010", "") + line("1", "2011-12-31", "6", "USD", "2011", "2010-12-31") + line("1", "2012-12-31", "7", "USD", "2012", "2011-12-31")
                       + line("1", "2013-12-31", "8", "USD", "2013", "2012-12-31") + line("1", "2015-12-31", "1", "USD", "2015", "") + line("1", "2010-01-02", "9", "USD", "2009", "")
                       + line("2", "2011-12-31", "1", "CAD", "2011", "") + line("2", "2012-12-31", "2", "USD", "2012", "2011-12-31") + line("2", "2013-12-31", "3", "USD", "2013", "2012-12-31") + line("2", "2014-12-31", "4", "USD", "2014", "2013-12-31")
                       + line("3", "2012-12-31", "2", "USD", "2012", ""), encoding="utf-8")
    true_table, P.PROFIT_TABLE = P.PROFIT_TABLE, made_up
    try:
        outcomes = P.profit_outcomes({"1", "2"})
    finally:
        P.PROFIT_TABLE = true_table
with tempfile.TemporaryDirectory() as list_folder:
    made_up_queue, made_up_list = Path(list_folder) / "queue.tsv", Path(list_folder) / "left out.tsv"
    made_up_queue.write_text("rank\tcompany_number\tsymbols_to_fetch\tstate\n1\t1\tAAA\tto fetch\n2\t2\tBBB\tto fetch\n3\t3\tCCC\tprices on disk\n4\t4\tDDD\tto fetch\n", encoding="utf-8")
    made_up_list.write_text("company_number\trule\n2\tR1 made up\n", encoding="utf-8")
    true_list = P.LEFT_OUT
    try:
        P.LEFT_OUT = made_up_list
        with_list = [row["company_number"] for row in P.rows_to_fetch(made_up_queue)]
        P.LEFT_OUT = Path(list_folder) / "no such list.tsv"
        without_list = [row["company_number"] for row in P.rows_to_fetch(made_up_queue)]
    finally:
        P.LEFT_OUT = true_list
CASES.append(("T43", "rows to fetch: only rows whose state is to fetch, and none of a company that stands in the list of companies left out; without a list no row is passed over", (with_list, without_list), (["1", "4"], ["1", "2", "4"])))
# the switch of the price collection (added 2026-12-02 at the student's answer "Yes, add the guard", decision record, entry 525)
CASES.append(("T44", "a settings file that says closed: fetch --run and collect are refused (code 2) and say why; fetch without --run is a dry run (code 0) and says that --run would be refused; "
                     "no request is logged and no file is written",
              (closed_fetch, closed_collect, closed_dry, "refused | the price collection is closed (set by: the tests (made up)" in closed_printed,
               "with --run the command is refused" in closed_printed, after_closed), (2, 2, 0, True, True, (0, True))))
CASES.append(("T45", "an absent settings file counts as closed: collect and fetch --run are refused (code 2), and no request is logged", (absent_collect, absent_fetch, after_absent), (2, 2, 0)))
CASES.append(("T46", "the switch closed during a run: the request being answered ends, the next one is not sent (the file is read before every request), and the command ends without an error",
              (open_reason, closing, closing_log), (None, 0, [("CLOSER", "accepted")])))
CASES.append(("T47", "the reason given once the file says closed names who set it", (closed_reason or "").startswith("closed (set by: the tests (made up)"), True))
CASES.append(("T42", "profit outcomes: two fiscal years that end in one calendar year both count; a fiscal year accrued before the window does not; a pair is a fiscal year and its fiscal year before, never two years with a gap between them, "
                     "and never two currencies; a company that was not asked for is not read",
              (outcomes[0], outcomes[1], outcomes[2]), ({"1": 5 / 6, "2": 1.0}, {"1": 1.0}, {"1": [1.0, 0.0, 1.0, 1.0, 1.0, 1.0], "2": [1.0, 1.0, 1.0, 1.0]})))
failed = 0
for index, (identifier, what, got, expected) in enumerate(CASES):
    if PLANT and index == 8:
        expected = ["two", "one"]
    ok = got == expected
    failed += not ok
    print(f"{identifier} | {what} | {got!r} | {expected!r} | {'pass' if ok else 'FAIL'}")
print(f"tests | {len(CASES)} | failed | {failed}")
sys.exit(1 if failed else 0)

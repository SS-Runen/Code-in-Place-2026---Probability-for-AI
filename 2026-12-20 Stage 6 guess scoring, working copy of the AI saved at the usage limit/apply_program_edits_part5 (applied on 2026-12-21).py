"""Editing aid of the AI (scratch): applies exact replacements to the guess-scoring program, part 5 (the defects that the adapted tests of 2026-12-21 exposed: one crash on an existing output file that is not the program's JSON, and texts that did not follow their numbers). Every old text must occur exactly once, else nothing is written."""
import io
import sys

path = sys.argv[1]
text = io.open(path, encoding="utf-8").read()
applied = []


def sub(old, new, label):
    global text
    n = text.count(old)
    if n != 1:
        raise SystemExit("NOT_APPLIED %s: old text occurs %d times" % (label, n))
    text = text.replace(old, new)
    applied.append(label)


# --- A. new pure helpers, before the renderers ---
sub(r'''

def _render_short_answers(summary):
    """Section 0 of the report''', r'''

def close_to_nominal(coverage, nominal=0.95, tolerance=0.02):
    """True when a coverage lies within `tolerance` of `nominal`, both ends included. The distance is rounded to 9 decimals before the comparison, so that two coverages at the same printed distance on either side of `nominal` are decided alike (in binary floating point abs(0.93 - 0.95) comes out below 0.02 and abs(0.97 - 0.95) above it). False for None. Pure."""
    return coverage is not None and round(abs(float(coverage) - nominal), 9) <= tolerance


def _cells_of_new_companies(summary):
    """The evaluation cells of new companies (sets Q2 and Q4) of the base steps, primary Taiwan subset, primary spread model. Returns (those cells, those of them whose Kish effective company count is below the pre-test bar, the bar). Pure."""
    bar = float(summary["parameters"]["n_eff_min_for_frame"])
    cells = [c for c in summary["cells"] if c["set_kind"] in ("Q2", "Q4") and c["tw_test_subset"] == "tw_test_a" and c["head"] == PRIMARY_HEAD and c["step_id"] in BASE_STEPS]
    return cells, [c for c in cells if float(c["n_eff_kish"]) < bar], bar


def _time_blocks(summary):
    """The numbers of time blocks that the saved paired comparisons rest on, ascending, read from the summary's rows on the time-block interval; an empty list when the summary names none. Pure."""
    return sorted({int(c["n_time_blocks"]) for c in (summary.get("calibration_of_the_time_block_interval") or []) if c.get("n_time_blocks") is not None})


def _counted_years_text(summary, train_cutoff_month):
    """Text of the calendar years of the counted months of the later-years sets (Q3, Q4) whose models were trained up to `train_cutoff_month`, read from the rows of `months_below_reference`: "2019 to 2026", or the one year when first and last agree; None when no such row has counted months. Pure."""
    rows = [r for r in summary["months_below_reference"] if r["train_cutoff_month"] == train_cutoff_month and r["set_kind"] in ("Q3", "Q4") and r.get("first_month") and r.get("last_month")]
    if not rows:
        return None
    first, last = min(str(r["first_month"]) for r in rows)[:4], max(str(r["last_month"]) for r in rows)[:4]
    return first if first == last else "%s to %s" % (first, last)


def _years_note(summary, train_cutoff_month):
    """`_counted_years_text` as a note in parentheses with a leading space, " (years 2023 to 2026)"; empty text when there is none. Pure."""
    years = _counted_years_text(summary, train_cutoff_month)
    return (" (years %s)" % years) if years else ""


def _primary_slot_months(summary, head):
    """First and last counted month over the rows of `months_below_reference` of the primary slot under one spread model, as (first, last); None when no such row has counted months. Pure."""
    rows = [r for r in summary["months_below_reference"] if r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == PRIMARY_SLOT["view"] and r["group"] == PRIMARY_SLOT["group"] and r["head"] == head and r.get("first_month") and r.get("last_month")]
    if not rows:
        return None
    return min(str(r["first_month"]) for r in rows), max(str(r["last_month"]) for r in rows)


def _render_short_answers(summary):
    """Section 0 of the report''', "A helpers")

# --- B. section 0: the Kish count is called below the bar only when it is; cutoff and months from the summary ---
sub(r'''predictions made in %s to %s, each for the following month; models frozen on data up to 2018-12; Taiwan and US pooled. It holds %d companies (%d Taiwan + %d US), %d company-months and %d months. Its Kish effective company count is %s, below the pre-test bar of %d, so every statement about it carries the label \"not established for the frame\" (the frame is the population of listed companies that the sample was drawn from). [4]" % (fm["first_month"], fm["last_month"], cell["n_companies"], cell["n_tw"], cell["n_us"], cell["n_rows"], fm["n_months"], f_num(cell["n_eff_kish"], 2), int(summary["parameters"]["n_eff_min_for_frame"])))''', r'''%s; models frozen on data up to %s; Taiwan and US pooled. It holds %d companies (%d Taiwan + %d US), %d company-months and %d months. Its Kish effective company count is %s, %s (the frame is the population of listed companies that the sample was drawn from). [4]" % (("predictions made in %s to %s, each for the following month" % (fm["first_month"], fm["last_month"])) if fm.get("first_month") and fm.get("last_month") else "each prediction made for the following month", cell["model_cutoff"], cell["n_companies"], cell["n_tw"], cell["n_us"], cell["n_rows"], fm["n_months"], f_num(cell["n_eff_kish"], 2), ("below the pre-test bar of %d, so every statement about it carries the label \"not established for the frame\"" if float(cell["n_eff_kish"]) < float(summary["parameters"]["n_eff_min_for_frame"]) else "which reaches the pre-test bar of %d for statements about the frame") % int(summary["parameters"]["n_eff_min_for_frame"])))''', "B section 0 Kish bar")

# --- C, D. "close to calibrated" decided alike on both sides of 95% ---
sub(r'''            close = abs(a["coverage_m95"] - 0.95) <= 0.02 and abs(a["coverage_w95"] - 0.95) <= 0.02''', r'''            close = close_to_nominal(a["coverage_m95"]) and close_to_nominal(a["coverage_w95"])''', "C close to calibrated, answers")
sub(r'''    if a.get("coverage_m95") is not None and a.get("coverage_w95") is not None and abs(a["coverage_m95"] - 0.95) <= 0.02 and abs(a["coverage_w95"] - 0.95) <= 0.02:''', r'''    if close_to_nominal(a.get("coverage_m95")) and close_to_nominal(a.get("coverage_w95")):''', "D close to calibrated, write-up")
sub(r'''        if a.get("coverage_w95_us") is not None and a["coverage_w95_us"] < 0.93:''', r'''        if a.get("coverage_w95_us") is not None and a["coverage_w95_us"] < 0.95 and not close_to_nominal(a["coverage_w95_us"]):''', "D2 US coverage")

# --- E. section 2.2: the conclusion only for models that carry the largest penalty and predict a constant ---
sub(r'''        with_largest = [r for r in network if r["best_hparams"]["l2_weight_decay"] == largest]
''', r'''        with_largest = [r for r in network if r["best_hparams"]["l2_weight_decay"] == largest]
        n_both = sum(1 for r in with_largest if r["predictions_constant_on_training_rows"])
''', "E1 n_both")
sub(r''' (of the %d constant predictors, %d are models of the student's network). So for these models the inner validation on the training data preferred shrinking the network to a constant over using the inputs." % (f_num(largest, 2), len(with_largest), len(network), sum(1 for r in with_largest if r["predictions_constant_on_training_rows"]), len(with_largest), len(const), sum(1 for r in const if str(r["entry_key"]).endswith("cell46_tanh_128"))))''', r''' (of the %d constant predictors, %d are models of the student's network).%s" % (f_num(largest, 2), len(with_largest), len(network), n_both, len(with_largest), len(const), sum(1 for r in const if str(r["entry_key"]).endswith("cell46_tanh_128")), (" So for %s the inner validation on the training data preferred shrinking the network to a constant over using the inputs." % ("these models" if n_both == len(with_largest) else "the %d of them that predict a constant" % n_both)) if n_both else ""))''', "E2 conclusion of 2.2")

# --- F. section 3: years, the hash check and the cells below the bar from the summary ---
sub(r'''    L = ["## 3. Which numbers can be compared with which", ""]
''', r'''    L = ["## 3. Which numbers can be compared with which", ""]
    new_cells, below_new, _ = _cells_of_new_companies(summary)
    hashes_equal = bool((summary["consistency_checks"].get("rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets") or {}).get("passes"))
''', "F1 section 3 inputs")
sub(r'''"Steps S7 and S8 score both on the same 2023 to 2026 rows (row-key hashes equal: section 9). Scores of the 2018 model on 2019 to 2026 are not comparable with scores of the 2022 model on 2023 to 2026."''', r'''"Steps S7 and S8 score both on the same rows after 2022-12%s; %s. Scores of the 2018 model on its rows after 2018-12%s are not comparable with scores of the 2022 model on the rows after 2022-12." % (_years_note(summary, "2022-12"), "row-key hashes equal: section 9" if hashes_equal else "the check of the row-key hashes in section 9 does not pass", _years_note(summary, "2018-12"))''', "F2 section 3 years")
sub(r'''"Too few effective companies to generalize to all listed companies; this holds for every cell of new companies in this test."]''', r'''"Too few effective companies to generalize to all listed companies; %s." % (("this holds for every cell of new companies in this test" if len(below_new) == len(new_cells) else "this holds for %d of the %d cells of new companies in this test" % (len(below_new), len(new_cells))) if below_new else "no cell of new companies in this test lies below that count")]''', "F3 section 3 cells below the bar")

# --- G. section 4: number of time blocks from the summary ---
sub(r'''    L = ["## 4. Scores in comparable terms", ""]
''', r'''    L = ["## 4. Scores in comparable terms", ""]
    blocks = _time_blocks(summary)
    blocks_between = ("%s blocks of months" % " or ".join(str(b) for b in blocks)) if blocks else "blocks of months"
    blocks_df = ("%s blocks, so %s" % (" or ".join(str(b) for b in blocks), " or ".join(str(b - 1) for b in blocks))) if blocks else "the number of blocks minus 1"
''', "G0 section 4 blocks")
sub(r'''one from the spread between 5 blocks of months. Here each gets a Student-t reference with its own degrees of freedom (company standard error: the effective number of weighted terms minus 1; time-block standard error: 5 blocks, so 4), and the less certain''', r'''one from the spread between " + blocks_between + ". Here each gets a Student-t reference with its own degrees of freedom (company standard error: the effective number of weighted terms minus 1; time-block standard error: " + blocks_df + "), and the less certain''', "G1 section 4 blocks text")

# --- H. section 4: months and cutoff of the primary result from the summary ---
sub(r'''        L.append("**The primary result: new companies, predictions made in 2019 to 2026 for the following month, models frozen at 2018-12, Taiwan + US. Spread model: %s.''', r'''        months_span = _primary_slot_months(summary, head)
        L.append("**The primary result: new companies, %s, models frozen at %s, Taiwan + US. Spread model: %s.''', "H1 section 4 primary line")
sub(r'''% (HEAD_PLAIN[head], board["reference"],''', r'''% (("predictions made from %s to %s, each for the following month" % months_span) if months_span else "each prediction made for the following month", cell["model_cutoff"], HEAD_PLAIN[head], board["reference"],''', "H2 section 4 primary args")

# --- I. years of the rows after the second cutoff from the summary ---
sub(r'''are the 2023 to 2026 rows of a set of the first cutoff, scored with the models frozen at 2018-12.)")''', r'''are the rows after 2022-12%s of a set of the first cutoff, scored with the models frozen at 2018-12.)" % _years_note(summary, "2022-12"))''', "I1 section 4.2 note")
sub(r'''"The 2018-12 models on the 2023 to 2026 rows alone (slices of the sets above, so no new evidence; shown because the student asked how the models trained before COVID do in the latest years):")''', r'''"The 2018-12 models on the rows after 2022-12%s alone (slices of the sets above, so no new evidence; shown because the student asked how the models trained before COVID do in the latest years):" % _years_note(summary, "2022-12"))''', "I2 section 5.1 slices")
sub(r'''on identical 2023 to 2026 rows, one month ahead, primary Taiwan subset:")''', r'''on identical rows after 2022-12%s, one month ahead, primary Taiwan subset:" % _years_note(summary, "2022-12"))''', "I3 section 6.4")

# --- J. section 5.2: number of entries and months from the summary ---
sub(r'''    L.append("All six entries on the primary result (predictions made in 2019 to 2026 for the following month, new companies, Taiwan + US):")''', r'''    months_span = _primary_slot_months(summary, PRIMARY_HEAD)
    L.append("Entries on the primary result: %d (%snew companies, Taiwan + US):" % (len({r["entry_key"] for r in summary["months_below_reference"] if r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == "h1" and r["group"] == PRIMARY_SLOT["group"]}), ("predictions made from %s to %s, each for the following month; " % months_span) if months_span else ""))''', "J section 5.2 entries")

# --- K. sizes of the two fixed sets from the constants ---
sub(r'''(among 8 or 14 measures, one can look useful or correlated in a month by chance alone). The saved files hold no such result. %sWhether such an analysis is run on the opened test rows, how \"useful\" and \"highly correlated\" are measured, and which thresholds apply are the student's decisions." % economy)''', r'''(among %d or %d measures, one can look useful or correlated in a month by chance alone). The saved files hold no such result. %sWhether such an analysis is run on the opened test rows, how \"useful\" and \"highly correlated\" are measured, and which thresholds apply are the student's decisions." % (len(FIXED8_FEATURES), len(FIXED8_FEATURES | FIXED14_EXTRA_FEATURES), economy))''', "K sizes of the fixed sets")

# --- L. heading 5.3: number of families from the summary ---
sub(r'''    L.append("### 5.3 Guess: the Yes/No prior over 24 measure families (training data only)")
    L.append("")
    card = summary["pretest_family_prior_scorecard_training_data_only"]
''', r'''    card = summary["pretest_family_prior_scorecard_training_data_only"]
    L.append("### 5.3 Guess: the Yes/No prior over %smeasure families (training data only)" % (("%s " % card.get("total_families")) if card.get("total_families") is not None else ""))
    L.append("")
''', "L heading 5.3")

# --- M. section 6.2: the reading of the two parts of the gain only when the numbers say so ---
sub(r'''        if a and b and c:
            L.append("On the primary result the same two-layer network scores''', r'''        if a and b and c:
            w_part, m_part = b.get("gain_w_part_primary_head"), b.get("gain_m_part_primary_head")
            parts = ("The gain of that last entry lies in the width of the range (`w`: %s) and not in where the range lies (`m`: %s)." if (w_part is not None and m_part is not None and w_part > 0.0 >= m_part) else "The two parts of that last entry's gain are: width of the range (`w`) %s, place of the range (`m`) %s.") % (f_gain(w_part), f_gain(m_part))
            L.append("On the primary result the same two-layer network scores''', "M1 section 6.2 parts")
sub(r''' The gain of that last entry lies in the width of the range (`w`: %s) and not in where the range lies (`m`: %s). These three share one cell, so the scores are directly comparable." % (''', r''' %s These three share one cell, so the scores are directly comparable." % (''', "M2 section 6.2 format")
sub(r'''f_pct(b["inference"].get("conf_gain_above_zero")), f_gain(b["gain_w_part_primary_head"]), f_gain(b["gain_m_part_primary_head"])))''', r'''f_pct(b["inference"].get("conf_gain_above_zero")), parts))''', "M3 section 6.2 args")

# --- N. section 8: cells, weights, years and blocks from the summary ---
sub(r'''    new_cells = [c for c in summary["cells"] if c["set_kind"] in ("Q2", "Q4") and c["tw_test_subset"] == "tw_test_a" and c["head"] == PRIMARY_HEAD and c["step_id"] in BASE_STEPS]
    if new_cells:
        bar = float(summary["parameters"]["n_eff_min_for_frame"])
        below = [c for c in new_cells if float(c["n_eff_kish"]) < bar]
''', r'''    new_cells, below, bar = _cells_of_new_companies(summary)
    blocks = _time_blocks(summary)
    blocks_text = " or ".join(str(b) for b in blocks)
    if new_cells:
''', "N1 section 8 cells")
sub(r'''        lim.append("**The pooled result is mostly a US result.** In the Taiwan + US cells of new companies the US companies (%d to %d of them) carry %s to %s of the weight, because each stands for many undrawn US companies. A pooled gain is therefore decided by a handful of US companies, although most companies in the data are Taiwanese." % (min(c["n_us"] for c in pooled), max(c["n_us"] for c in pooled), f_pct(min(c["us_weight_share"] for c in pooled)), f_pct(max(c["us_weight_share"] for c in pooled))))
    lim.append("**One stretch of history.** The later-years sets cover one sequence of months (2019 or 2023 to 2026), cut into 5 time blocks; shocks common to all companies of a month are only partly covered by 5 blocks.")
''', r'''        heavier = all(c["n_us"] > 0 and c["n_tw"] > 0 and c["us_weight_share"] / c["n_us"] > (1.0 - c["us_weight_share"]) / c["n_tw"] for c in pooled)
        numbers = "In the Taiwan + US cells of new companies the US companies (%s of them, beside %s Taiwan companies) carry %s of the weight%s." % (_range_text([c["n_us"] for c in pooled]), _range_text([c["n_tw"] for c in pooled]), _range_text([c["us_weight_share"] for c in pooled], f_pct), ", because each of them stands for more undrawn companies than a Taiwan company does (a company's weight is one over its probability of being drawn)" if heavier else "")
        if min(c["us_weight_share"] for c in pooled) > 0.5:
            lim.append("**The pooled result is mostly a US result.** %s%s" % (numbers, " A pooled gain is therefore decided mostly by the US companies, although they are the smaller part of the companies of these cells." if all(c["n_us"] < c["n_tw"] for c in pooled) else ""))
        else:
            lim.append("**Weight of the US companies in the pooled result.** %s" % numbers)
    years = [y for y in (_counted_years_text(summary, "2018-12"), _counted_years_text(summary, "2022-12")) if y]
    lim.append("**One stretch of history.** The later-years sets cover one sequence of months%s, cut into %s; shocks common to all companies of a month are only partly covered by %s." % ((" (%s)" % " or ".join(years)) if years else "", ("%s time blocks" % blocks_text) if blocks else "time blocks", ("%s blocks" % blocks_text) if blocks else "these blocks"))
''', "N2 section 8 pooled weights and history")
sub(r'''which the time-block standard error covers with only 5 blocks; how far that moves the true probabilities was not measured.")''', r'''which the time-block standard error covers with " + ((("only %s blocks" if max(blocks) <= 10 else "%s blocks") % blocks_text) if blocks else "its blocks") + "; how far that moves the true probabilities was not measured.")''', "N3 section 8 blocks")

# --- O. section 9: the sentences on the interpreter follow the check ---
sub(r'''    L.append("The roster lock records that the live run used Python %s with %s. The project's rule asks for Python 3.14.X. Nothing in the saved files shows a wrong number because of this; whether the scores reproduce under Python 3.14 was not tested." % (interp.get("python_version"), ", ".join("%s %s" % (k, v) for k, v in sorted((interp.get("library_versions") or {}).items())) or "library versions not recorded"))
''', r'''    libs = ", ".join("%s %s" % (k, v) for k, v in sorted((interp.get("library_versions") or {}).items())) or "library versions not recorded"
    others_failing = [name for name, c in summary["consistency_checks"].items() if not c.get("passes") and name != "interpreter_of_the_live_run_as_recorded_in_the_roster_lock"]
    if interp.get("passes"):
        L.append("The roster lock records that the live run used Python %s with %s. That meets the project's rule, which asks for Python 3.14.X." % (interp.get("python_version"), libs))
    elif interp.get("python_version"):
        L.append("The roster lock records that the live run used Python %s with %s. The project's rule asks for Python 3.14.X. %s whether the scores reproduce under Python 3.14 was not tested." % (interp.get("python_version"), libs, "The other checks of this section pass, and none of them could show a difference that the interpreter caused;" if not others_failing else "Whether the interpreter changed a number cannot be said from the saved files;"))
    else:
        L.append("The roster lock records no Python version for the live run (%s). The project's rule asks for Python 3.14.X; whether the run met it cannot be said from the saved files." % libs)
''', "O section 9 interpreter")

# --- P. write-up, "The test": the lock sentence needs its numbers and the order of the stamps ---
sub(r'''and len({t.split(" ")[2] for t in stamps}) == 1:
        day, _, zone = lock_time.split(" ")
        clock = lambda t: t.split(" ")[1]
        sentences.append("The %d models trained on data up to %s and the pipeline's %d program and parameter files were frozen on %s by recording their hashes in a lock file (the opening ledger records the lock at %s, time zone %s). The locked data were opened after that, step by step, between %s and %s of the same day; the set of the primary result was opened at %s." % (rl.get("n_model_fingerprints") or 0, rl.get("train_cutoff_month"), rl.get("n_files_in_the_code_manifest") or 0, day, clock(lock_time), zone, clock(openings[0]), clock(openings[-1]), clock(primary_open)))
''', r'''and len({t.split(" ")[2] for t in stamps}) == 1 and all(re.fullmatch(r"\d{2}:\d{2}:\d{2}", t.split(" ")[1]) for t in stamps):
        day, _, zone = lock_time.split(" ")
        clock = lambda t: t.split(" ")[1]
        n_models, n_files = rl.get("n_model_fingerprints") or 0, rl.get("n_files_in_the_code_manifest") or 0
        frozen = []
        if n_models:
            frozen.append(("The %d models trained on data up to %s" % (n_models, rl["train_cutoff_month"])) if rl.get("train_cutoff_month") else "The %d models of the roster" % n_models)
        if n_files:
            frozen.append("the pipeline's %d program and parameter files" % n_files)
        subject = " and ".join(frozen) if frozen else "The roster"
        sentences.append("%s %s frozen on %s by recording their hashes in a lock file (the opening ledger records the lock at %s, time zone %s)." % (subject[0].upper() + subject[1:], "were" if frozen else "was", day, clock(lock_time), zone))
        if clock(lock_time) < clock(openings[0]):
            sentences.append("The locked data were opened after that,%s between %s and %s of the same day; the set of the primary result was opened at %s." % (" step by step," if clock(openings[0]) < clock(openings[-1]) else "", clock(openings[0]), clock(openings[-1]), clock(primary_open)))
        else:
            sentences.append("By the stamps of the opening ledger the locked data were opened between %s and %s of the same day, which is not after the lock; the set of the primary result was opened at %s." % (clock(openings[0]), clock(openings[-1]), clock(primary_open)))
''', "P1 write-up lock sentence")
sub(r'''companies of the test side; predictions made from %s to %s, each for the following month; models frozen on data up to %s; companies listed in Taiwan and in the US together. It holds %s companies (%d Taiwan, %d US), %s company-months and %d months." % (fa["first_month"], fa["last_month"], cell["model_cutoff"],''', r'''companies of the test side; %s; models frozen on data up to %s; companies listed in Taiwan and in the US together. It holds %s companies (%d Taiwan, %d US), %s company-months and %d months." % (("predictions made from %s to %s, each for the following month" % (fa["first_month"], fa["last_month"])) if fa.get("first_month") and fa.get("last_month") else "each prediction made for the following month", cell["model_cutoff"],''', "P2 write-up months of the primary result")

# --- Q. write-up, second guess: "both shares are above" only when there are two shares above ---
sub(r'''    if sa == sb == GUESS_STATUS_UNDECIDED:
        sentences.append("Both shares are above %s, and each''', r'''    shares = (fa.get("share_below_reference"), fb.get("share_below_reference"))
    if None in shares:
        sentences.append("Where no month could be counted, the saved results give no upper bound and say nothing about this guess (in setting 1: \"%s\"; in setting 2: \"%s\")." % (sa, sb))
    elif sa == sb == GUESS_STATUS_UNDECIDED and min(shares) > summary["parameters"]["guessed_max_failure_share"]:
        sentences.append("Both shares are above %s, and each''', "Q write-up second guess")

# --- R. main: an existing file at the JSON path that is not this program's JSON is other content, not a crash ---
sub(r'''

def same_bytes_on_disk(path, data):''', r'''

def parse_saved_summary(data):
    """Parses the bytes of a saved JSON summary. Returns (the object without its key "generated_at_utc", the value of that key); (None, None) when the bytes are not UTF-8 text, not JSON, or JSON that is not an object: such a file holds content other than this program's summary. Pure."""
    try:
        saved = json.loads(data.decode("utf-8"))
    except ValueError:
        return None, None
    if not isinstance(saved, dict):
        return None, None
    saved = dict(saved)
    saved_time = saved.pop("generated_at_utc", None)
    return saved, saved_time


def same_bytes_on_disk(path, data):''', "R0 parse helper")
sub(r'''        saved = json.loads(read_bounded(args.out_json)[0].decode("utf-8"))
        saved.pop("generated_at_utc", None)
        same = canonical_json(saved) == canonical_json(json.loads(canonical_json(summary)))''', r'''        saved, _ = parse_saved_summary(read_bounded(args.out_json)[0])
        same = saved is not None and canonical_json(saved) == canonical_json(json.loads(canonical_json(summary)))''', "R1 main check")
sub(r'''        saved = json.loads(read_bounded(json_path)[0].decode("utf-8"))
        saved_time = saved.pop("generated_at_utc", None)
        if canonical_json(saved) == canonical_json(json.loads(canonical_json(summary))):''', r'''        saved, saved_time = parse_saved_summary(read_bounded(json_path)[0])
        if saved is not None and saved_time is not None and canonical_json(saved) == canonical_json(json.loads(canonical_json(summary))):''', "R2 main write")

# --- S. consistency checks: a check that checked nothing does not pass; the ledger check also compares the time stamps ---
sub(r'''    checks["score_minus_null_ref_equals_paired_gain"] = {"n_checked": n, "max_abs_difference": worst, "passes": worst < ARITHMETIC_TOL}''', r'''    checks["score_minus_null_ref_equals_paired_gain"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}''', "S1")
sub(r'''    checks["m_part_plus_w_part_equals_score"] = {"n_checked": n, "max_abs_difference": worst, "passes": worst < ARITHMETIC_TOL}''', r'''    checks["m_part_plus_w_part_equals_score"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}''', "S2")
sub(r'''"max_abs_difference_z": worst_z, "passes": worst_se < ARITHMETIC_TOL and worst_z < 1e-6}''', r'''"max_abs_difference_z": worst_z, "passes": n > 0 and worst_se < ARITHMETIC_TOL and worst_z < 1e-6}''', "S3")
sub(r'''    checks["companion_head_two_references_are_the_same"] = {"n_checked": n, "max_abs_difference": worst, "passes": worst < ARITHMETIC_TOL}''', r'''    checks["companion_head_two_references_are_the_same"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}''', "S4")
sub(r'''"n_cells_with_more_than_one_universe": len(multi), "passes": len(multi) == 0}''', r'''"n_cells_with_more_than_one_universe": len(multi), "passes": len(cells) > 0 and len(multi) == 0}''', "S5")
sub(r'''    checks["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"] = {"events_found": sum(p is not None for p in positions), "events_wanted": len(wanted), "passes": bool(in_order), "times": times}''', r'''    instants = []
    for event in wanted:
        try:
            instants.append(datetime.datetime.strptime(str(times.get(event)), "%Y-%m-%d %H:%M:%S %z"))
        except ValueError:
            instants.append(None)
    stamps_in_order = "not compared (a stamp is missing or not of the form YYYY-MM-DD HH:MM:SS +ZZZZ)" if any(i is None for i in instants) else all(earlier <= later for earlier, later in zip(instants, instants[1:]))
    checks["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"] = {"events_found": sum(p is not None for p in positions), "events_wanted": len(wanted), "time_stamps_in_the_same_order": stamps_in_order, "passes": bool(in_order) and stamps_in_order is not False, "times": times}''', "S6 ledger stamps")
sub(r'''    """Consistency checks on the saved result files (arithmetic and bookkeeping). They can show an inconsistency; they cannot show that the scoring was right. Returns a dict of counts and maxima. Pure."""''', r'''    """Consistency checks on the saved result files (arithmetic and bookkeeping). They can show an inconsistency; they cannot show that the scoring was right. A check that found nothing to check does not pass. The check on the opening ledger asks that the lock and the eight openings stand in the wanted order in the file and, where every time stamp has the form "YYYY-MM-DD HH:MM:SS +ZZZZ", that the stamps follow the same order. Returns a dict of counts and maxima. Pure."""''', "S7 docstring")

# --- T. leaderboards: a cell without any paired gain raises nothing ---
sub(r'''        best_gain = max(g for g in gains if g is not None)''', r'''        best_gain = max((g for g in gains if g is not None), default=None)''', "T1")
sub(r'''"share_of_best_gain_in_cell": (gain / best_gain) if (gain is not None and best_gain > 0) else None''', r'''"share_of_best_gain_in_cell": (gain / best_gain) if (gain is not None and best_gain is not None and best_gain > 0) else None''', "T2")

io.open(path, "w", encoding="utf-8").write(text)
print("APPLIED %d: %s" % (len(applied), "; ".join(applied)))

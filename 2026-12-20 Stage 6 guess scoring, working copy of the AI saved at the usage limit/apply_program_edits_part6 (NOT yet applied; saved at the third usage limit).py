"""Editing aid of the AI (scratch): applies exact replacements to the guess-scoring program, part 6 (found while proofreading the report against the scoring code on 2026-12-21: the sets that the shares of the baseline audit and of the 95% intervals are counted in; the reading of the baseline audit, whose rows repeat one value per economy and month; percent texts that rounded to 0.0% or 100.0%; one caption; one sentence on the blind check). Every old text must occur exactly once, else nothing is written."""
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


# --- A. percent text: a printed 0.0% or 100.0% is exactly 0 or 1 ---
sub(r'''def f_pct(x, digits=1):
    """Percent text of a share between 0 and 1, or "n/a". Pure."""
    return "n/a" if x is None else ("%." + str(digits) + "f%%") % (100.0 * x)
''', r'''def f_pct(x, digits=1):
    """Percent text of a share between 0 and 1, or "n/a". A share strictly between 0 and 1 that would be printed as 0 or as 100 percent is written as "<0.1%" or ">99.9%" (with `digits` decimals), so that a printed 0.0% or 100.0% always stands for exactly 0 or exactly 1. Pure."""
    if x is None:
        return "n/a"
    shown = ("%." + str(digits) + "f") % (100.0 * x)
    if 0.0 < x < 1.0 and float(shown) <= 0.0:
        return ("<%." + str(digits) + "f%%") % (10.0 ** -digits)
    if 0.0 < x < 1.0 and float(shown) >= 100.0:
        return (">%." + str(digits) + "f%%") % (100.0 - 10.0 ** -digits)
    return shown + "%"
''', "A f_pct")

# --- B. new pure helpers ---
sub(r'''

def _render_short_answers(summary):
    """Section 0 of the report''', r'''

def _us_rows_at_most(cell, months_row):
    """Upper bound of the number of rows of US companies in an evaluation cell: a company holds at most one row per month, so the bound is (number of US companies) x (number of months of the set), the months being the counted months plus the months without a published value of `months_row`; never above the cell's number of rows. Returns (bound, number of months); (None, None) when a number is missing. Pure."""
    if not cell or not months_row or cell.get("n_us") is None or not cell.get("n_rows"):
        return None, None
    months = int(months_row.get("n_months") or 0) + int(months_row.get("n_months_without_a_published_value") or 0)
    if months <= 0:
        return None, None
    return min(int(cell["n_rows"]), int(cell["n_us"]) * months), months


def _mostly_taiwan_rows(cell, us_rows):
    """True when the bound `us_rows` shows that fewer than half of the cell's rows can be rows of US companies and the cell holds Taiwan companies. Pure."""
    return us_rows is not None and bool(cell) and (cell.get("n_tw") or 0) > 0 and 2 * us_rows < int(cell["n_rows"])


def _confidence_word(coverage):
    """What the coverage of a 95% interval points to: "overconfidence" when it lies below 95% and is not close to it (`close_to_nominal`), "underconfidence" when it lies above and is not close, None when it is close or missing. Pure."""
    if coverage is None or close_to_nominal(coverage):
        return None
    return "overconfidence" if coverage < 0.95 else "underconfidence"


def _confidence_clause(coverage_m, coverage_w, m_name, w_name):
    """Clause on what two coverages of 95% intervals point to, such as "overconfidence about `w`"; None when both are close to 95% or missing. Pure."""
    words = [(word, name) for word, name in ((_confidence_word(coverage_m), m_name), (_confidence_word(coverage_w), w_name)) if word]
    if not words:
        return None
    if len(words) == 2 and words[0][0] == words[1][0]:
        return "%s about %s and %s" % (words[0][0], words[0][1], words[1][1])
    return " and ".join("%s about %s" % pair for pair in words)


def _render_short_answers(summary):
    """Section 0 of the report''', "B helpers")

# --- C. section 0, point 7: the baseline audit with its set and its reading; sizes from the constants; coverage with its set ---
sub(r'''r["eval_label"] == "Q4_18" and r["share_of_rows_beyond_3_sd"] is not None], key=lambda r: -r["share_of_rows_beyond_3_sd"])[:3]''', r'''r["eval_label"] == (cell or {}).get("eval_label") and r["share_of_rows_beyond_3_sd"] is not None], key=lambda r: -r["share_of_rows_beyond_3_sd"])[:3]''', "C1 eval label of the primary cell")
sub(r'''        parts7 = ["The model assumes that each measure stays normally distributed around a stable baseline. Share of the rows of the primary result that lie more than 3 baseline standard deviations from the baseline mean: %s (about 0.27%% would be expected under the assumption; the largest share is about %d times that).%s" % ("; ".join("`%s` %s" % (r["feature"], f_pct(r["share_of_rows_beyond_3_sd"])) for r in far), int(round(ratio)), (" For %s the assumption does not hold on these rows (a share of at least 10 times the expected one)." % " and ".join("`%s`" % r["feature"] for r in far if r["share_of_rows_beyond_3_sd"] >= 0.027)) if ratio >= 10.0 else "")]''', r'''        us_rows, _ = _us_rows_at_most(cell, fail[PRIMARY_HEAD])
        parts7 = ["The model takes each measure as normally distributed around a stable baseline. Share of the company-months of the primary result in which a measure lies more than 3 baseline standard deviations from its baseline mean (counted without weights among the company-months that have a value of the measure): %s. Independent draws from a normal distribution around the baseline would give about 0.27%%; the largest share is %s times that. These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations%s; the shares show how far a series moved from its baseline in the months of the test and are not a significance test (section 6.1)." % ("; ".join("`%s` %s" % (r["feature"], f_pct(r["share_of_rows_beyond_3_sd"])) for r in far), ("about %d" % int(round(ratio))) if ratio >= 10.0 else f_num(ratio, 1), ", and most of them belong to companies listed in Taiwan" if _mostly_taiwan_rows(cell, us_rows) else "")]''', "C2 baseline audit in the short answers")
sub(r'''(8 measures, one month ahead; the gate's two thresholds were chosen by the fit)%s" % (_range_text(gate, f_pct), ''', r'''(%d measures, one month ahead; the gate's two thresholds were chosen by the fit)%s" % (_range_text(gate, f_pct), len(FIXED8_FEATURES), ''', "C3 number of fixed measures")
sub(r'''            parts7.append("%s %s of the observed `m` and %s of the observed `w` fell inside its 95%% intervals (US companies alone: %s and %s)." % ("Its stated uncertainty is close to calibrated on the primary result:" if close else "Coverage of its stated uncertainty on the primary result:", f_pct(a["coverage_m95"]), f_pct(a["coverage_w95"]), f_pct(a["coverage_m95_us"]), f_pct(a["coverage_w95_us"])))''', r'''            us_part = ""
            if a.get("coverage_m95_us") is not None and a.get("coverage_w95_us") is not None:
                us_clause = _confidence_clause(a["coverage_m95_us"], a["coverage_w95_us"], "`m`", "`w`")
                us_part = " For the US companies alone%s: %s and %s%s." % ((", which carry %s of the weight in the score" % f_pct(cell["us_weight_share"])) if cell and cell.get("us_weight_share") is not None else "", f_pct(a["coverage_m95_us"]), f_pct(a["coverage_w95_us"]), (", which points to %s for them" % us_clause) if us_clause else "")
            parts7.append("Its stated uncertainty on the primary result, counted over company-months without weights: %s of the observed `m` and %s of the observed `w` fell inside its 95%% intervals, %s.%s" % (f_pct(a["coverage_m95"]), f_pct(a["coverage_w95"]), "which is close to calibrated" if close else "which points to %s" % _confidence_clause(a["coverage_m95"], a["coverage_w95"], "`m`", "`w`"), us_part))''', "C4 coverage in the short answers")

# --- D. section 6.1: what a share is counted in, and how it can be read ---
sub(r'''    L.append("The saved audit covers the economy-level measures, which were standardized with their own mean and standard deviation of the baseline window (2004-01 up to the training cutoff, inside each economy). If the assumption held on the evaluation rows, about 0.27% of them would lie more than 3 standard deviations from the baseline mean. Observed (one month ahead, primary Taiwan subset; only measures with more than 1% are listed):")
''', r'''    cell = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    us_rows, months = _us_rows_at_most(cell, _first(summary["months_below_reference"], entry_key=FIXED8, step_id=PRIMARY_SLOT["step_id"], view="h1", head=PRIMARY_HEAD))
    L.append("The saved audit covers the economy-level measures, which were standardized with their own mean and standard deviation of the baseline window (2004-01 up to the training cutoff, inside each home economy). The table gives the share of the rows (company-months) of an evaluation set whose standardized value lies more than 3 baseline standard deviations from the baseline mean, counted without weights among the rows that have a value of the measure (column \"Rows\"); one month ahead, primary Taiwan subset; only measures with more than 1% are listed. Independent draws from a normal distribution with exactly that mean and standard deviation would give about 0.27%.")
    L.append("")
    L.append("How to read a share (the AI's reading): each of these measures has one value per home economy and month (the annual measures of the IMF one per home economy and year), which all companies of that economy share, so the rows are not independent observations. A share says in how large a part of the company-months a series lay outside its baseline range, and a large share can rest on few distinct values. The audit shows how far a series moved from its baseline after the baseline window; it is not a significance test. The student assumes the normal distribution for periods of economic and business stability, and the model's gate is meant for the values outside it; the audit does not say which months were stable." + ((" The rows of the %d fixed measures mix the companies listed in Taiwan and in the US, and most of them belong to companies listed in Taiwan: on the primary result at most %d of the %d rows can belong to the %d US-listed companies (one row per company and month, %d months). The rows of the %d fixed measures belong to US-listed companies only." % (len(FIXED8_FEATURES), us_rows, cell["n_rows"], cell["n_us"], months, len(FIXED8_FEATURES | FIXED14_EXTRA_FEATURES))) if _mostly_taiwan_rows(cell, us_rows) else ""))
''', "D section 6.1 lead-in")
sub(r'''"Measure", "Share of rows beyond 3 baseline SD", "99th percentile of the absolute standardized value", "Rows"]''', r'''"Measure", "Share of rows beyond 3 baseline SD", "99th percentile of the absolute standardized value", "Rows (with a value of the measure)"]''', "D2 column name")

# --- E. section 6.3: what each column is counted in ---
sub(r'''    L.append("Share of observed values inside each model's own 95% interval (calibrated: 95%; lower means overconfident, higher underconfident), primary result:")
''', r'''    cell_63 = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    L.append("Calibration, point errors and direction skill on the primary result, under the primary spread model. \"Inside 95%% interval\": the share of company-months, counted without weights, in which the observed value lay inside the central 95%% interval of the model's own predictive distribution (for `w` among the company-months with a positive `w`); calibrated is 95%%, lower means overconfident, higher underconfident.%s Mean absolute errors: the absolute difference between the observed value and the predicted centre (for `w` the predicted median), in log points x 100, averaged inside each company and then over the companies with the weights of the score. Direction skill: the area under the ROC curve of the model's probability that `m` is above zero, over company-months without weights." % ((" The columns by market are given because the US companies carry %s of the weight in the score, while a count without weights is dominated by the more numerous Taiwan companies (%d of %d)." % (f_pct(cell_63["us_weight_share"]), cell_63["n_tw"], cell_63["n_companies"])) if cell_63 and cell_63.get("us_weight_share") is not None and (cell_63.get("n_tw") or 0) > (cell_63.get("n_us") or 0) else ""))
''', "E section 6.3 lead-in")

# --- F. section 9.1: what the blind check's values are used for ---
sub(r'''; the values it reported are held as reference numbers in this program's unit tests.")''', r'''; the values it reported are held as reference numbers in this program's unit tests and are compared there with this program's functions wherever it has a function for the same quantity. For the effective number of months the helper also derived an exact small-sample form, for which this program has no function: it uses the large-sample form `n (1 - r) / (1 + r)`, only for a positive autocorrelation `r`, where that form is the smaller of the two and so gives the wider interval.")''', "F blind check sentence")

# --- G. caption of figure 1 in the report ---
sub(r'''An interval that crosses the zero line shows no gain.")''', r'''An interval that crosses the zero line leaves open whether the true gain is above or below zero.")''', "G figure 1 caption")

# --- H. text offered for the write-up, paragraph on the model ---
sub(r'''    far = sorted([r for r in summary["inputs_far_outside_their_baseline"] if r["entry_key"] == FIXED8 and r["view"] == "h1" and r["eval_label"] == cell["eval_label"] and r["share_of_rows_beyond_3_sd"] is not None], key=lambda r: -r["share_of_rows_beyond_3_sd"])[:2]
''', r'''    audit_rows = [r for r in summary["inputs_far_outside_their_baseline"] if r["entry_key"] == FIXED8 and r["view"] == "h1" and r["eval_label"] == cell["eval_label"]]
    audited = [r for r in audit_rows if r["share_of_rows_beyond_3_sd"] is not None]
    far = sorted([r for r in audited if r["share_of_rows_beyond_3_sd"] >= 0.027], key=lambda r: -r["share_of_rows_beyond_3_sd"])
    us_rows, _ = _us_rows_at_most(cell, fa)
''', "H1 audited measures")
sub(r'''    if far:
        sentences.append("%son the rows of the primary result, %s lay more than 3 baseline standard deviations from the baseline mean; a normal distribution around the baseline expects 0.27%% of the rows there." % ("The baseline that my model treats as normal did not describe the later years: " if min(r["share_of_rows_beyond_3_sd"] for r in far) >= 0.027 else "A check of the baseline that my model treats as normal: ", " and ".join("%s in %s of the rows" % (FEATURE_PLAIN.get(r["feature"], r["feature"]).split(",")[0], f_pct(r["share_of_rows_beyond_3_sd"])) for r in far)))
''', r'''    if audited:
        lead = "My model takes each measure as normally distributed, in stable periods, around its mean in a baseline period (2004-01 to %s). Among the company-months of the primary result that have a value of the measure, counted without weights," % cell["model_cutoff"]
        expected = "Independent draws from a normal distribution around the baseline would give 0.27%."
        if far:
            named = [(FEATURE_PLAIN.get(r["feature"], r["feature"]).split(",")[0], f_pct(r["share_of_rows_beyond_3_sd"])) for r in far]
            listed = ("%s lay more than 3 baseline standard deviations from its baseline mean in %s" % named[0]) + "".join(", %s in %s" % pair for pair in named[1:-1]) + ((" and %s in %s" % named[-1]) if len(named) > 1 else "")
            others = [r["share_of_rows_beyond_3_sd"] for r in audited if r["share_of_rows_beyond_3_sd"] < 0.027]
            rest = ""
            if others and len(audited) == len(audit_rows):
                rest = ("; for my other economy-level measure that share was %s" % f_pct(others[0])) if len(others) == 1 else ("; for my other %d economy-level measures that share was at most %s" % (len(others), f_pct(max(others))))
            sentences.append("%s %s%s. %s" % (lead, listed, rest, expected))
        else:
            sentences.append("%s none of my %d economy-level measures lay more than 3 baseline standard deviations from its baseline mean in more than %s. %s" % (lead, len(audited), f_pct(max(r["share_of_rows_beyond_3_sd"] for r in audited)), expected))
        sentences.append("These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations%s." % (("; at most %s of the %s company-months belong to the %d US-listed companies, so the shares mostly describe the economy-level series of the companies listed in Taiwan" % (_thousands(us_rows), _thousands(cell["n_rows"]), cell["n_us"])) if _mostly_taiwan_rows(cell, us_rows) else ""))
''', "H2 baseline sentences of the write-up")
sub(r'''        sentences.append("In cross-validation on the training data, the part of my model that marks a company-month as abnormal did so for %s of the held-out company-months%s" % (_range_text(gate, f_pct), ", so the fitted model treated \"abnormal\" as a usual state and not as an exception." if min(gate) >= 0.5 else "."))''', r'''        sentences.append("In cross-validation on the training data, the part of my model that marks a company-month as abnormal did so for %s of the held-out company-months, with the two thresholds that the fit chose.%s" % (_range_text(gate, f_pct), " In the fitted model, \"abnormal\" was therefore the usual state and not an exception." if min(gate) >= 0.5 else ""))''', "H2b gate sentence of the write-up")
sub(r'''    if close_to_nominal(a.get("coverage_m95")) and close_to_nominal(a.get("coverage_w95")):
        s = "The network's own statement of uncertainty was close to calibrated on the primary result: %s of the observed $m$ and %s of the observed $w$ of all company-months fell inside its 95%% intervals" % (f_pct(a["coverage_m95"]), f_pct(a["coverage_w95"]))
        if a.get("coverage_w95_us") is not None and a["coverage_w95_us"] < 0.95 and not close_to_nominal(a["coverage_w95_us"]):
            s += "; for the %d US companies alone %s of the observed $w$ did, which points to overconfidence there" % (cell["n_us"], f_pct(a["coverage_w95_us"]))
        sentences.append(s + ".")
''', r'''    if a.get("coverage_m95") is not None and a.get("coverage_w95") is not None:
        sentences.append("The network's own statement of uncertainty: counted over the company-months of the primary result without weights, %s of the observed $m$ and %s of the observed $w$ fell inside its 95%% intervals, %s." % (f_pct(a["coverage_m95"]), f_pct(a["coverage_w95"]), "which is close to calibrated" if close_to_nominal(a["coverage_m95"]) and close_to_nominal(a["coverage_w95"]) else "which points to %s" % _confidence_clause(a["coverage_m95"], a["coverage_w95"], "$m$", "$w$")))
        if a.get("coverage_m95_us") is not None and a.get("coverage_w95_us") is not None and (cell.get("n_us") or 0) > 0:
            us_clause = _confidence_clause(a["coverage_m95_us"], a["coverage_w95_us"], "$m$", "$w$")
            sentences.append("For the %d US companies alone%s, %s of the observed $m$ and %s of the observed $w$ did%s." % (cell["n_us"], (", which carry %s of the weight in the score" % f_pct(cell["us_weight_share"])) if cell.get("us_weight_share") is not None else "", f_pct(a["coverage_m95_us"]), f_pct(a["coverage_w95_us"]), (", which points to %s for them" % us_clause) if us_clause else ""))
''', "H3 coverage sentences of the write-up")

# --- I. text offered for the write-up, "The test": which companies the primary result counts ---
sub(r'''It holds %s companies (%d Taiwan, %d US), %s company-months and %d months." % (''', r'''It holds %s companies (%d Taiwan, %d US), %s company-months and %d months; a company of the test side is counted when it has at least one scored company-month in these months." % (''', "I companies counted in the primary result")

# --- K. a range whose two ends are written alike is written once (found by the helper's test of section 8) ---
sub(r'''    """Text of the range of a list of values: "n/a" when empty, the one value when all are equal, else "smallest to largest"; `fmt` turns a value into text. Pure."""
    present = [v for v in values if v is not None]
    if not present:
        return "n/a"
    low, high = min(present), max(present)
    return fmt(low) if low == high else "%s to %s" % (fmt(low), fmt(high))
''', r'''    """Text of the range of a list of values: "n/a" when empty, one text when `fmt` writes the smallest and the largest value alike (equal values, or values that differ only in digits that `fmt` does not print), else "smallest to largest"; `fmt` turns a value into text. Pure."""
    present = [v for v in values if v is not None]
    if not present:
        return "n/a"
    low, high = fmt(min(present)), fmt(max(present))
    return low if low == high else "%s to %s" % (low, high)
''', "K range text")
sub(r'''the Kish effective company count runs from %s to %s; the bar fixed before the test is %d: %s." % (len(new_cells), f_num(min(c["n_eff_kish"] for c in new_cells), 1), f_num(max(c["n_eff_kish"] for c in new_cells), 1), int(bar), tail))''', r'''the Kish effective company count %s; the bar fixed before the test is %d: %s." % (len(new_cells), ("runs from %s" if f_num(min(c["n_eff_kish"] for c in new_cells), 1) != f_num(max(c["n_eff_kish"] for c in new_cells), 1) else "is %s") % _range_text([c["n_eff_kish"] for c in new_cells], lambda v: f_num(v, 1)), int(bar), tail))''', "K2 Kish range in section 8")

# --- L. the ledger check compares only stamps of exactly the stated form (found by the helper's test: the date library also reads other forms) ---
sub(r'''        try:
            instants.append(datetime.datetime.strptime(str(times.get(event)), "%Y-%m-%d %H:%M:%S %z"))
        except ValueError:
            instants.append(None)
''', r'''        stamp = str(times.get(event))
        try:
            instants.append(datetime.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S %z") if re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}", stamp) else None)
        except ValueError:
            instants.append(None)
''', "L ledger stamps of exactly the stated form")

# --- M. section 3, row on S7 and S8: "on the same rows" is stated as fact only when the hash check passes (the helper's point b) ---
sub(r'''"Steps S7 and S8 score both on the same rows after 2022-12%s; %s. Scores of the 2018 model on its rows after 2018-12%s are not comparable with scores of the 2022 model on the rows after 2022-12." % (_years_note(summary, "2022-12"), "row-key hashes equal: section 9" if hashes_equal else "the check of the row-key hashes in section 9 does not pass", _years_note(summary, "2018-12"))''', r'''"Steps S7 and S8 %s both on the same rows after 2022-12%s; %s. Scores of the 2018 model on its rows after 2018-12%s are not comparable with scores of the 2022 model on the rows after 2022-12." % ("score" if hashes_equal else "are meant to score", _years_note(summary, "2022-12"), "row-key hashes equal: section 9" if hashes_equal else "the check of the row-key hashes in section 9 does not pass, so that the rows are the same is not confirmed", _years_note(summary, "2018-12"))''', "M section 3 row on S7 and S8")

io.open(path, "w", encoding="utf-8").write(text)
print("APPLIED %d: %s" % (len(applied), "; ".join(applied)))

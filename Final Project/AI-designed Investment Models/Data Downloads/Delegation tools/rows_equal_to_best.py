"""Names, for a kind of work or for a set of methods, the rows whose score is treated as equal to the best score, and then the cheapest of those rows. A "row" is one model at one effort level (for example "Fable 5.2 high") or, in a table of methods, one method (for example "BM25 search, then the model reads").

Written by the AI (Claude Fable 5.2) on 2026-12-07. It carries out the rule that the student set on 2026-12-07 (recorded in the log `Log of analysis and data processing decisions, begun 2026-12-07.md`, two folders up). The option `--other-evaluations` (an evaluation that comes from a table beside the table of models), the label `cheapest_equal_row_among_those_with_a_cost`, the line `main_row ... not listed by this evaluation` and the column `cheapest_equal_row_among_those_with_a_cost` of the output table were added by the helper agent `program-writer` (Claude Fable 5.2 at effort high) on 2026-12-07 from a brief of the main conversation.

Changed on 2026-12-21: the option `--leave-out-model` of the command `kinds` (the paragraph LEAVING MODELS OUT below, the label `rows_left_out`, and the functions rows_without_models, check_models_to_leave_out, line_of_rows_left_out and names_of_evaluations_of_rows) was added by the helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21. It carries out the student's rule of 2026-12-21 (log entry 331): Claude Fable 5.2 stays in every table of the delegation and is left out only while its usage allowance is exhausted. Before this option, the rows of that model were left out on 2026-12-21 with an `awk` filter on copies of the three input tables. Without the option, what the program prints and writes is unchanged.

THE ORDER OF THE TWO STEPS (the student's instruction of 2026-12-07). Step 1 looks at scores only: it keeps the rows whose score is treated as equal to the best score (points 1 to 4 below). The cost is not read in step 1, so a low cost can never make a row eligible. Step 2 looks at cost only, and only among the rows that step 1 kept (point 5). A row outside the range of step 1 is never chosen, however cheap it is.

The rule in the program's terms; the parts that the student's words leave open are marked "AI's choice" and can be changed by an argument:

1. BEST SCORE. The best score is the highest score on the evaluation that is most appropriate for the kind of work. When several evaluations are equally applicable, each score is first made comparable (AI's choice of the method: the standard score, which is the score minus the mean of the table's rows on that evaluation, divided by the population standard deviation of the table's rows on it), and a row's combined score is the mean of its standard scores, every evaluation counting the same.
2. EQUAL SCORES. Scores are taken as normally distributed. A row is treated as equal to the best row when its score lies inside the range around the best score that holds LEVEL of the probability of a normal distribution centred on the best score. LEVEL is 0.50 by the student's rule. In a formula: score >= best - z * spread, where z is the point for which a standard normal distribution has the probability LEVEL between -z and z (0.6745 for 0.50).
3. SPREAD (AI's choice, because the pages give no spread for a share). For a score that is a share p between 0 and 1 over n tasks, `--spread tasks` (the default) takes sqrt(p * (1 - p) / n). With the measured share taken for the true one, that is the largest standard error a mean over n tasks of values between 0 and 1 can have when the n tasks are a random sample of tasks. `--spread attempts` takes sqrt(p * (1 - p) / (n * k)) with k attempts per task, the largest standard error that repeating the same tasks alone can cause. The spread that is really there lies between the two; it cannot be computed from the pages, which give no results per task. At a share of exactly 0 or 1 both formulas give 0, which understates the uncertainty of a measured share. For the Elo rating of AA-Briefcase the spread comes from the 95% interval that the page gives: the distance from the rating to the interval's lower end, divided by 1.96, for the best row; the distance to the upper end for the other row under `--around difference`. A table of methods may state a spread itself (a standard error taken from the source); it is then used as it stands. An evaluation of the table of other evaluations (`--other-evaluations`) states one spread per row, on the scale of its score; that one spread is used as it stands for both values of `--spread`, on the lower and on the upper side.
4. AROUND WHAT. `--around best` (the default; it follows the student's sentence that the real highest score is normally distributed around the highest score): only the spread of the best row counts. `--around difference`: a row is equal when best - score <= z * sqrt(spread of the best ** 2 + spread of the row ** 2). This treats both scores as uncertain, as if each row had been measured on its own draw of tasks, and calls more rows equal. When several rows share the highest score, the largest of their spreads is taken.
5. CHEAPEST. Among the rows treated as equal, and among those only, the cheapest row is the one with the lowest cost per task in US dollars on the same evaluation, as the table gives it: the cost of the tokens that a task of that evaluation consumed, at list prices. This is the student's correction of 2026-12-07: "cheapest" is about the cost of the tokens a task consumes, not the number of tokens and not the price per token. For several evaluations it is the mean of their costs per task. A tie in cost goes to the higher score. In a table of methods and in the table of other evaluations a cost may be missing; when two or more rows are equal and one of them has no cost, the program says that step 2 is not decided, and names beside it the cheapest of the equal rows that have a cost. That second name is not the result of step 2: a row without a cost could be cheaper.

What the rule cannot see: all rows of the table of models ran the same tasks, so a comparison task by task could tell smaller differences apart than the spread of point 3; the pages give no results per task. The benchmark tasks are not the project's tasks. The costs are those of Artificial Analysis' runs at list prices, not the cost of a subscription, and they hold no cost of handing work to a helper and of checking its report.

Usage (tested with Python 3.10 and 3.14; `-I` keeps Python from loading code from the working folder, `-B` writes no cache files):

    python -I -B rows_equal_to_best.py kinds --table "<table of models.tsv>" --elo-intervals "<table of Elo intervals.tsv>" --kinds "<kinds of work.tsv>" [--other-evaluations "<table of other evaluations.tsv>"] [--level 0.5] [--spread tasks|attempts] [--around best|difference] [--main-model "Claude Fable 5.2" --main-effort max] [--leave-out-model "<model>" ...] [--output "<new table.tsv>"]
    python -I -B rows_equal_to_best.py evaluations "<name> [+ <name> ...]" --table "<table of models.tsv>" [--elo-intervals "<table.tsv>"] [--other-evaluations "<table.tsv>"] [the same options except --output]
    python -I -B rows_equal_to_best.py methods "<table of methods.tsv>" [--level 0.5] [--spread tasks|attempts] [--around best|difference]
    python -I -B rows_equal_to_best.py band --best 0.588 --tasks 51 [--attempts 1] [--other 0.510] [--level 0.5]
    python -I -B rows_equal_to_best.py names [--other-evaluations "<table of other evaluations.tsv>"]

`kinds` prints one block per kind of work of the kinds file (columns kind_of_work, evaluations, helper; several evaluations are joined by " + "; other columns are not read). `evaluations` prints one block for the evaluations named. `methods` prints one block per comparison of a table of methods with the columns comparison, method, score, cost_per_task (a number in one unit per comparison; may be empty), optionally cost_unit (a text such as "US dollars per question", the same on every line of a comparison that has a cost), and either spread_of_score (a standard error on the scale of the score) or tasks (the score is then a share between 0 and 1) with attempts (empty means 1); other columns are not read. `band` prints the range for one share that is typed in. `names` prints the names of the evaluations this program knows; with `--other-evaluations` it prints after them one line per evaluation of that table (name, label, the words "from the table of other evaluations", the count of its rows). `--main-model` and `--main-effort` add a line that says whether the main conversation's row is among the equal rows. `--output` also writes the blocks of `kinds` as one table; the program refuses to write when that file exists. `--leave-out-model` (for `kinds` only) is described in the paragraph LEAVING MODELS OUT below.

THE TABLE OF OTHER EVALUATIONS (`--other-evaluations`, for `kinds`, `evaluations` and `names`). It brings in evaluations that the table of models does not hold. It is tab-separated with the columns evaluation (the name; not empty, without "+", and none of the names this program has itself), label, unit_of_the_score (label and unit are the same on every line of one evaluation), model, effort, score (a finite number), spread_of_score (a finite number that is not negative, on the scale of the score; never empty), cost_per_task_usd (a number that is not negative, or empty when no cost is given); other columns are not read. One line is one row of the table of models for one evaluation; a (model, effort) stands at most once per evaluation. `livebench_rows.py` (in this folder) writes a table of this form. Such an evaluation is named in the kinds file or in the command `evaluations` like the others. It may list only some rows of the table of models: only the listed rows are compared, in the order of the table of models, and a listed row that the table of models lacks stops the program. It cannot be combined with another evaluation by " + ", because its rows are not all rows of the table of models, so standard scores over the same rows cannot be formed. Its label and unit are printed as the table gives them, and the score of a row is printed and written exactly as its text stands in the table ("84.2" stays "84.2"); the computed numbers (spread, half width, equal_from, margin) keep their formats.

LEAVING MODELS OUT (`--leave-out-model NAME`, for `kinds` only; it may be given more than once, once per model). Before step 1, every row whose column model holds NAME, compared as the text stands (no spaces stripped), is dropped from the table of models, from the table of Elo intervals and from the table of other evaluations, as if copies of the tables had been filtered by hand before the program read them; the rows that are kept stay in their order and are read exactly as without the option. All three tables hold the model's name in the column model. It is meant for a model that cannot be used for a while, for example Claude Fable 5.2 while its usage allowance is exhausted. The program stops, prints nothing on the standard output and writes no file when NAME is given twice, when NAME is the model of `--main-model`, when the table of models has no row of NAME (a guard against a typing mistake), when no row of the table of models is kept, and when a kind of work names an evaluation of the table of other evaluations all of whose rows are rows of the models left out. Before the first block it prints one line per model left out, in the order of the call (label rows_left_out): the model, then the number of rows left out of the table of models, of the table of Elo intervals and of the table of other evaluations; "not given" stands in place of the number for a table that the call does not give. The table that `--output` writes has the same columns as without the option and does not name the models left out: the line rows_left_out says it, and the name chosen for the output file should say it too (the program does not check that name).

Printed lines are a label, then data, separated by tabs. Labels: rows_left_out (only with `--leave-out-model`, before the first block), kind, evaluations, comparison, settings, best_row, equal_rows (cheapest first, rows without a cost last), cheapest_equal_row (the row, or "not decided: no cost is given for ..." when two or more rows are equal and one of them has no cost), cheapest_equal_row_among_those_with_a_cost (only directly after a cheapest_equal_row that is not decided: the cheapest of the equal rows that have a cost, or "none" when no equal row has a cost), at_the_edge (rows whose distance to the limit is smaller than the rounding of their score as the table writes it, so that a further decimal could decide), cheapest_equal_row_not_at_the_edge (only when the cheapest equal row is at the edge), main_row (for an evaluation of the table of other evaluations that does not list the main row: the row's name and "not listed by this evaluation"), cheapest_under_other_settings.

The table of `kinds --output`, where it does not hold a row's name or number: the column cheapest_equal_row holds "not decided" when step 2 is not decided (two or more rows are equal to the best and at least one of them has no cost); its_score and its_cost_per_task_usd are then empty. The column cheapest_equal_row_among_those_with_a_cost holds the cheapest of the equal rows that have a cost: for a decided kind that is the cheapest equal row itself, and it is empty when no equal row has a cost. The column main_row_is_equal_to_best holds "yes", "no", or "not listed" when the table of models has the main row but the evaluation of the kind does not list it, so that the evaluation says nothing about that row; main_row_cost_per_task_usd is empty when the main row is not listed or has no cost. Each of the three columns cheapest_equal_row_if_... holds "not decided" when step 2 is not decided under that setting.

Exit codes: 0 done; 2 stopped (a file is missing or has other columns than expected, an unknown name, a line of the table of other evaluations that cannot be used, an output file that exists, a model to leave out that cannot be left out as the paragraph LEAVING MODELS OUT says).

Memory: the tables are read whole and are refused above MOST_ROWS_READ rows; nothing else grows with the input.
"""
import argparse
import csv
import math
import statistics
import sys
from pathlib import Path

MOST_ROWS_READ = 1_000
Z_OF_95_PERCENT = statistics.NormalDist().inv_cdf(0.975)
# name: (label, kind of score, score column, cost column, tasks, attempts per task).
# Tasks and attempts are those of the table "Intelligence Index evaluation suite" on the methodology page of Artificial Analysis as fetched on 2026-12-07.
EVALUATIONS = {
    "terminal_bench_4_1": ("Terminal-Bench 4.1", "share", "terminal_bench_4_1", "cost_per_task_terminal_bench_4_1_usd", 66, 3),
    "frontiercode_2_0": ("FrontierCode-AA 2.0", "share", "frontiercode_2_0", "cost_per_task_frontiercode_2_0_usd", 132, 3),
    "terminal_bench_science": ("Terminal-Bench-Science 0.1", "share", "terminal_bench_science", "cost_per_task_terminal_bench_science_usd", 70, 3),
    "critpt_v2_hard": ("CritPt v2 (hard subset)", "share", "critpt_v2_hard", "cost_per_task_critpt_v2_hard_usd", 40, 5),
    "hle_diamond": ("HLE-Diamond", "share", "hle_diamond", "cost_per_task_hle_diamond_usd", 1000, 1),
    "gdp_pdf": ("GDP.pdf (all-pass)", "share", "gdp_pdf", "cost_per_task_gdp_pdf_usd", 100, 5),
    "automationbench": ("AutomationBench-AA", "share", "automationbench", "cost_per_task_automationbench_usd", 657, 1),
    "omniscience_accuracy": ("AA-Omniscience v1.1 (accuracy)", "share", "omniscience_accuracy", "cost_per_task_omniscience_usd", 3000, 1),
    "briefcase_elo": ("AA-Briefcase v1.1 (Elo)", "elo", "briefcase_elo", "cost_per_task_briefcase_usd", 91, 1),
}
ALL_SETTINGS = (("best", "tasks"), ("best", "attempts"), ("difference", "tasks"), ("difference", "attempts"))
COLUMNS_OF_OTHER_EVALUATIONS = ("evaluation", "label", "unit_of_the_score", "model", "effort", "score", "spread_of_score", "cost_per_task_usd")


class Stopped(Exception):
    """Raised with the reason when the input cannot be used."""


def z_of_level(level):
    """Returns the point z for which a standard normal distribution has the probability `level` between -z and z. Pure function."""
    if not 0.0 < level < 1.0:
        raise Stopped("the level must lie between 0 and 1")
    return statistics.NormalDist().inv_cdf(0.5 + level / 2.0)


def spread_of_share(share, tasks, attempts, spread):
    """Returns sqrt(p(1-p)/n) for `spread` "tasks" and sqrt(p(1-p)/(n*k)) for "attempts". Pure function."""
    if spread not in ("tasks", "attempts"):
        raise Stopped(f"unknown value of --spread: {spread}")
    if not 0.0 <= share <= 1.0:
        raise Stopped(f"a share must lie between 0 and 1, found {share}")
    if tasks < 1 or attempts < 1:
        raise Stopped("tasks and attempts must be 1 or more")
    count = tasks * attempts if spread == "attempts" else tasks
    return math.sqrt(share * (1.0 - share) / count)


def number_of_text(text, what):
    """Returns the finite number that a text holds, or stops with `what` in the reason. Pure function."""
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise Stopped(f"{what} is no number: {text!r}") from None
    if not math.isfinite(value):
        raise Stopped(f"{what} is not a finite number: {text!r}")
    return value


def whole_number_of_text(text, what):
    """Returns the whole number that a text holds, or stops with `what` in the reason. Pure function."""
    try:
        return int(text)
    except (TypeError, ValueError):
        raise Stopped(f"{what} is no whole number: {text!r}") from None


def step_of_text(text):
    """Returns the rounding step of a number as it is written: 0.001 for "0.616", 0.1 for "1779.1", 1 for "51". Pure function."""
    stripped = text.strip()
    return 10.0 ** -len(stripped.partition(".")[2]) if "." in stripped else 1.0


def label_of_row(row_key):
    """Returns the short name of a row, for example "Fable 5.2 high". Pure function."""
    return f"{row_key[0].replace('Claude ', '')} {row_key[1]}".strip()


def other_evaluations_of_rows(rows):
    """Returns {evaluation name: {"label": text, "unit": text, "rows": {(model, effort): {"score_text": the score as it stands in the table, "score": number, "spread": number, "cost": number or None}}}} from the rows of a table of other evaluations (columns COLUMNS_OF_OTHER_EVALUATIONS), evaluations and rows in the table's order. Stops when a name is empty, contains "+" or is a name of EVALUATIONS, when label or unit differ between the lines of one evaluation, when a (model, effort) stands twice in one evaluation, when a score is no finite number, when a spread is empty, no finite number or negative, and when a cost is given and is no finite number or negative. Pure function."""
    evaluations = {}
    for row in rows:
        name = (row.get("evaluation") or "").strip()
        if not name:
            raise Stopped("a line of the table of other evaluations names no evaluation")
        if "+" in name:
            raise Stopped(f"the table of other evaluations has an evaluation name that contains '+': {name}")
        if name in EVALUATIONS:
            raise Stopped(f"the table of other evaluations names an evaluation that this program has itself: {name}")
        label, unit = (row.get("label") or "").strip(), (row.get("unit_of_the_score") or "").strip()
        evaluation = evaluations.setdefault(name, {"label": label, "unit": unit, "rows": {}})
        if evaluation["label"] != label:
            raise Stopped(f"the table of other evaluations gives the evaluation {name} different labels: {evaluation['label']!r} and {label!r}")
        if evaluation["unit"] != unit:
            raise Stopped(f"the table of other evaluations gives the evaluation {name} different units of the score: {evaluation['unit']!r} and {unit!r}")
        key = (row.get("model") or "", row.get("effort") or "")
        who = f"{label_of_row(key)} on the evaluation {name}"
        if key in evaluation["rows"]:
            raise Stopped(f"the table of other evaluations has two lines for {who}")
        score_text = (row.get("score") or "").strip()
        score = number_of_text(score_text, f"the score of {who}")
        spread_text = (row.get("spread_of_score") or "").strip()
        if not spread_text:
            raise Stopped(f"the spread of {who} is empty")
        own_spread = number_of_text(spread_text, f"the spread of {who}")
        if own_spread < 0:
            raise Stopped(f"the spread of {who} is negative")
        cost_text = (row.get("cost_per_task_usd") or "").strip()
        cost = number_of_text(cost_text, f"the cost of {who}") if cost_text else None
        if cost is not None and cost < 0:
            raise Stopped(f"the cost of {who} is negative")
        evaluation["rows"][key] = {"score_text": score_text, "score": score, "spread": own_spread, "cost": cost}
    return evaluations


def entries_of_evaluation(rows, name, spread, elo_intervals, other_evaluations=None):
    """Returns one entry per row of the table of models for one evaluation: the row's key, score, spread on the lower and on the upper side, cost per task, and the rounding step of the score. For an evaluation of `other_evaluations` (what other_evaluations_of_rows returns) the entries are the rows that the evaluation lists, in the order of the table of models; the one spread that the table states is taken for the lower and the upper side and for both values of `spread`; the cost is None when none is given; and each entry carries one more field, score_text, the score as it stands in the table. A listed row that the table of models lacks stops. Pure function."""
    if other_evaluations and name in other_evaluations:
        listed = other_evaluations[name]["rows"]
        entries = []
        for row in rows:
            key = (row.get("model") or "", row.get("effort") or "")
            if key in listed:
                given = listed[key]
                entries.append({"row": key, "score": given["score"], "spread_below": given["spread"], "spread_above": given["spread"], "cost": given["cost"], "step": step_of_text(given["score_text"]), "score_text": given["score_text"]})
        found = {entry["row"] for entry in entries}
        lacking = [label_of_row(key) for key in listed if key not in found]
        if lacking:
            raise Stopped(f"the evaluation {name} lists rows that the table of models lacks: {'; '.join(lacking)}")
        return entries
    if name not in EVALUATIONS:
        raise Stopped(f"unknown evaluation: {name}")
    _label, kind, score_column, cost_column, tasks, attempts = EVALUATIONS[name]
    entries = []
    for row in rows:
        key = (row.get("model") or "", row.get("effort") or "")
        score = number_of_text(row.get(score_column), f"{score_column} of {label_of_row(key)}")
        cost = number_of_text(row.get(cost_column), f"{cost_column} of {label_of_row(key)}")
        if kind == "share":
            below = above = spread_of_share(score, tasks, attempts, spread)
        else:
            if key not in elo_intervals:
                raise Stopped(f"the table of Elo intervals has no line for {label_of_row(key)}")
            elo, distance_below, distance_above = elo_intervals[key]
            if abs(elo - score) > 0.051:
                raise Stopped(f"the Elo of {label_of_row(key)} differs between the two tables: {score} and {elo}")
            below, above = distance_below / Z_OF_95_PERCENT, distance_above / Z_OF_95_PERCENT
        entries.append({"row": key, "score": score, "spread_below": below, "spread_above": above, "cost": cost, "step": step_of_text(row[score_column])})
    if not entries:
        raise Stopped("the table of models has no rows")
    return entries


def standard_scores(entries):
    """Returns the entries with score, spreads and rounding step divided by the population standard deviation of the scores, the score counted from the mean. Pure function."""
    scores = [entry["score"] for entry in entries]
    mean = statistics.fmean(scores)
    deviation = statistics.pstdev(scores)
    if deviation == 0.0:
        raise Stopped("all rows have the same score on one evaluation, so no standard score can be formed")
    return [{**entry, "score": (entry["score"] - mean) / deviation, "spread_below": entry["spread_below"] / deviation, "spread_above": entry["spread_above"] / deviation, "step": entry["step"] / deviation} for entry in entries]


def combined_entries(entries_per_evaluation):
    """Returns one entry per row for one or several evaluations. One evaluation: its entries unchanged. Several: the mean of the standard scores, the spread of that mean with the evaluations taken as independent (the root of the sum of the squared spreads, divided by the number of evaluations), the mean cost and the mean rounding step. Several evaluations of which one comes from the table of other evaluations (its entries carry the field score_text) stop. Pure function."""
    if len(entries_per_evaluation) == 1:
        return [dict(entry) for entry in entries_per_evaluation[0]]
    if any("score_text" in entry for entries in entries_per_evaluation for entry in entries):
        raise Stopped("an evaluation of the table of other evaluations cannot be combined with another evaluation: its rows are not all rows of the table of models, so standard scores over the same rows cannot be formed")
    if len({len(entries) for entries in entries_per_evaluation}) != 1:
        raise Stopped("the evaluations do not list the same rows in the same order")
    standardized = [standard_scores(entries) for entries in entries_per_evaluation]
    count = len(standardized)
    combined = []
    for position in range(len(standardized[0])):
        parts = [entries[position] for entries in standardized]
        if len({part["row"] for part in parts}) != 1:
            raise Stopped("the evaluations do not list the same rows in the same order")
        combined.append({"row": parts[0]["row"], "score": sum(part["score"] for part in parts) / count, "spread_below": math.sqrt(sum(part["spread_below"] ** 2 for part in parts)) / count, "spread_above": math.sqrt(sum(part["spread_above"] ** 2 for part in parts)) / count, "cost": sum(part["cost"] for part in parts) / count, "step": sum(part["step"] for part in parts) / count})
    return combined


def best_entry(entries):
    """Returns the entry with the highest score. When several entries share the highest score, the one with the largest spread is taken, so that the range around the best score is the widest that any of them gives; of those, the first in the order given. The cost is not read. Pure function."""
    return max(entries, key=lambda entry: (entry["score"], entry["spread_below"]))


def judged_entries(entries, level, around):
    """STEP 1 of the rule, by scores alone: returns the best entry and every entry with three more fields: allowed_distance (how far below the best score a row may lie and still count as equal), margin (allowed_distance minus the row's distance) and equal (margin is not negative). This function reads the fields score, spread_below and spread_above only; it never reads the cost, so the cost cannot make a row equal or not equal. Pure function."""
    if around not in ("best", "difference"):
        raise Stopped(f"unknown value of --around: {around}")
    if not entries:
        raise Stopped("there are no rows to compare")
    z = z_of_level(level)
    best = best_entry(entries)
    judged = []
    for entry in entries:
        spread = best["spread_below"] if around == "best" else math.sqrt(best["spread_below"] ** 2 + entry["spread_above"] ** 2)
        margin = z * spread - (best["score"] - entry["score"])
        judged.append({**entry, "allowed_distance": z * spread, "margin": margin, "equal": margin >= -1e-12})
    return best, judged


def cheapest_entry(entries):
    """STEP 2 of the rule: returns the entry with the lowest cost among the entries given; of equal costs the one with the higher score. It is called only with entries that step 1 judged equal to the best. Pure function."""
    return min(entries, key=lambda entry: (entry["cost"], -entry["score"], entry["row"]))


def result_of_entries(entries, level, around):
    """Returns the result for the entries of one comparison. The order is fixed: step 1 (judged_entries) decides by scores alone which rows are equal to the best; step 2 (cheapest_entry) then compares costs among those rows only. Fields: best, judged (all rows), equal (cheapest first, rows without a cost last), cheapest (None when two or more rows are equal and one of them has no cost), cheapest_with_cost (the cheapest of the equal rows that have a cost, None when no equal row has one; when step 2 is decided and the chosen row has a cost it is that row), without_cost (the equal rows that have no cost), edge (rows whose margin is smaller than the rounding step of their score), cheapest_not_at_the_edge (set only when the cheapest row is at the edge). Pure function."""
    best, judged = judged_entries(entries, level, around)
    equal = sorted((entry for entry in judged if entry["equal"]), key=lambda entry: (entry["cost"] is None, 0.0 if entry["cost"] is None else entry["cost"], -entry["score"], entry["row"]))
    without_cost = [entry for entry in equal if entry["cost"] is None]
    cheapest = equal[0] if len(equal) == 1 else (None if without_cost else cheapest_entry(equal))
    with_cost = [entry for entry in equal if entry["cost"] is not None]
    cheapest_with_cost = cheapest_entry(with_cost) if with_cost else None
    edge = [entry for entry in judged if entry["row"] != best["row"] and abs(entry["margin"]) < entry["step"]]
    rows_at_the_edge = {entry["row"] for entry in edge}
    cheapest_not_at_the_edge = None
    if cheapest is not None and cheapest["row"] in rows_at_the_edge:
        cheapest_not_at_the_edge = cheapest_entry([entry for entry in equal if entry["row"] not in rows_at_the_edge])
    return {"best": best, "judged": judged, "equal": equal, "without_cost": without_cost, "cheapest": cheapest, "cheapest_with_cost": cheapest_with_cost, "edge": edge, "cheapest_not_at_the_edge": cheapest_not_at_the_edge}


def comparisons_of_method_rows(method_rows, spread):
    """Returns [(comparison, entries)] in the table's order from the rows of a table of methods. Pure function."""
    comparisons = {}
    for row in method_rows:
        comparison = (row.get("comparison") or "").strip()
        method = (row.get("method") or "").strip()
        if not method:
            raise Stopped("a line of the table of methods names no method")
        score_text = (row.get("score") or "").strip()
        score = number_of_text(score_text, f"the score of {method}")
        spread_text = (row.get("spread_of_score") or "").strip()
        if spread_text:
            own_spread = number_of_text(spread_text, f"the spread of {method}")
            if own_spread < 0:
                raise Stopped(f"the spread of {method} is negative")
        else:
            tasks_text = (row.get("tasks") or "").strip()
            if not tasks_text:
                raise Stopped(f"{method}: neither spread_of_score nor tasks is given")
            attempts_text = (row.get("attempts") or "").strip()
            own_spread = spread_of_share(score, whole_number_of_text(tasks_text, f"tasks of {method}"), whole_number_of_text(attempts_text, f"attempts of {method}") if attempts_text else 1, spread)
        cost_text = (row.get("cost_per_task") or "").strip()
        cost = number_of_text(cost_text, f"the cost of {method}") if cost_text else None
        if cost is not None and cost < 0:
            raise Stopped(f"the cost of {method} is negative")
        entries = comparisons.setdefault(comparison, [])
        if any(entry["row"] == (method, "") for entry in entries):
            raise Stopped(f"the method {method} stands twice in the comparison {comparison!r}")
        entries.append({"row": (method, ""), "score": score, "spread_below": own_spread, "spread_above": own_spread, "cost": cost, "step": step_of_text(score_text)})
    return list(comparisons.items())


def cost_units_of_method_rows(method_rows):
    """Returns {comparison: cost unit} from the rows of a table of methods; the unit is "" when the table names none. Stops when the lines of one comparison that have a cost name different units. Pure function."""
    units = {}
    for row in method_rows:
        comparison = (row.get("comparison") or "").strip()
        units.setdefault(comparison, None)
        if (row.get("cost_per_task") or "").strip():
            unit = (row.get("cost_unit") or "").strip()
            if units[comparison] is not None and units[comparison] != unit:
                raise Stopped(f"the comparison {comparison!r} gives costs in different units: {units[comparison]!r} and {unit!r}")
            units[comparison] = unit
    return {comparison: unit or "" for comparison, unit in units.items()}


def text_of_cost(cost, unit=None):
    """Returns a cost as text: "$9.635" for a cost in US dollars of the table of models (`unit` None), the number followed by the unit for a table of methods. Pure function."""
    if cost is None:
        return "(no cost given)"
    return f"${cost:.3f}" if unit is None else f"{cost:g} {unit}".strip()


def text_of_score(entry, decimals):
    """Returns the score of an entry as it is printed and written: the text as it stands in the table of other evaluations when the entry carries one (the field score_text), otherwise the number with `decimals` decimals. Pure function."""
    return entry["score_text"] if entry.get("score_text") is not None else f"{entry['score']:.{decimals}f}"


def lines_of_result(result, decimals, level, around, main_row, other_results, cost_unit=None, rows_not_listed=()):
    """Returns the printed lines (label and data, joined by tabs) of one result. `decimals` is the number of decimals with which scores are printed (an entry that carries its score as text is printed with that text); `cost_unit` is None for costs in US dollars of the table of models; `rows_not_listed` holds the keys of the rows that the table of models has and that the evaluation does not list. Pure function."""
    z = z_of_level(level)
    best = result["best"]

    def shown(cost):
        return text_of_cost(cost, cost_unit)

    lines = [f"best_row\t{label_of_row(best['row'])}\tscore {text_of_score(best, decimals)}\tspread {best['spread_below']:.4f}\thalf_width {z * best['spread_below']:.4f}" + (f"\tequal_from {best['score'] - z * best['spread_below']:.4f}" if around == "best" else "") + f"\tcost_per_task {shown(best['cost'])}"]
    lines.append(f"equal_rows\t{len(result['equal'])}\t" + "; ".join(f"{label_of_row(entry['row'])} {text_of_score(entry, decimals)} {shown(entry['cost'])}" for entry in result["equal"]))
    cheapest = result["cheapest"]
    if cheapest is None:
        lines.append("cheapest_equal_row\tnot decided: no cost is given for " + "; ".join(label_of_row(entry["row"]) for entry in result["without_cost"]))
        with_cost = result["cheapest_with_cost"]
        lines.append("cheapest_equal_row_among_those_with_a_cost\t" + ("none" if with_cost is None else f"{label_of_row(with_cost['row'])}\tscore {text_of_score(with_cost, decimals)}\tcost_per_task {shown(with_cost['cost'])}"))
    else:
        lines.append(f"cheapest_equal_row\t{label_of_row(cheapest['row'])}\tscore {text_of_score(cheapest, decimals)}\tcost_per_task {shown(cheapest['cost'])}")
    lines.append("at_the_edge\t" + ("; ".join(f"{label_of_row(entry['row'])} ({'equal' if entry['equal'] else 'not equal'}, margin {entry['margin']:+.5f})" for entry in result["edge"]) or "none"))
    firm = result["cheapest_not_at_the_edge"]
    if firm is not None:
        lines.append(f"cheapest_equal_row_not_at_the_edge\t{label_of_row(firm['row'])}\tscore {text_of_score(firm, decimals)}\tcost_per_task {shown(firm['cost'])}")
    if main_row is not None:
        found = [entry for entry in result["judged"] if entry["row"] == main_row]
        if found:
            lines.append(f"main_row\t{label_of_row(main_row)}\tscore {text_of_score(found[0], decimals)}\tequal_to_best {'yes' if found[0]['equal'] else 'no'}\tcost_per_task {shown(found[0]['cost'])}")
        elif main_row in rows_not_listed:
            lines.append(f"main_row\t{label_of_row(main_row)}\tnot listed by this evaluation")
        else:
            raise Stopped(f"the table has no row {label_of_row(main_row)}")
    if other_results:
        lines.append("cheapest_under_other_settings\t" + "\t".join(f"around {other_around}, spread {other_spread}: {'not decided' if other['cheapest'] is None else label_of_row(other['cheapest']['row'])} ({len(other['equal'])} equal)" for (other_around, other_spread), other in other_results))
    return lines


def table_rows(path, needed_columns, what):
    """Reads a tab-separated table of at most MOST_ROWS_READ rows and returns its rows as dictionaries."""
    file_path = Path(path)
    if not file_path.is_file():
        raise Stopped(f"{what} is no file: {path}")
    rows = []
    with open(file_path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = [column for column in needed_columns if column not in (reader.fieldnames or [])]
        if missing:
            raise Stopped(f"{what} lacks the columns: {', '.join(missing)}")
        for row in reader:
            rows.append(row)
            if len(rows) > MOST_ROWS_READ:
                raise Stopped(f"{what} has more than {MOST_ROWS_READ} rows")
    return rows


def elo_intervals_of_rows(rows):
    """Returns {(model, effort): (Elo, distance to the lower end, distance to the upper end)} from the rows of the table of Elo intervals. Pure function."""
    intervals = {}
    for row in rows:
        who = f"{row.get('model')} {row.get('effort')}"
        values = (number_of_text(row.get("briefcase_elo"), f"the Elo of {who}"), number_of_text(row.get("interval_95_below_elo_points"), f"the lower distance of {who}"), number_of_text(row.get("interval_95_above_elo_points"), f"the upper distance of {who}"))
        if values[1] <= 0 or values[2] <= 0:
            raise Stopped(f"the table of Elo intervals has a distance that is not positive for {who}")
        intervals[(row["model"], row["effort"])] = values
    return intervals


def names_of_text(text, other_evaluations=None):
    """Returns the evaluation names of a text such as "critpt_v2_hard + hle_diamond". `other_evaluations` (what other_evaluations_of_rows returns) holds the evaluations that come from the table of other evaluations; such a name is known too, and it stops when it is joined to another name by "+". Pure function."""
    names = [part.strip() for part in text.split("+") if part.strip()]
    if not names:
        raise Stopped("no evaluation is named")
    known = list(EVALUATIONS) + list(other_evaluations or {})
    unknown = [name for name in names if name not in known]
    if unknown:
        raise Stopped(f"unknown evaluation: {', '.join(unknown)} (known: {', '.join(known)})")
    if len(set(names)) != len(names):
        raise Stopped("an evaluation is named twice")
    from_the_other_table = [name for name in names if name not in EVALUATIONS]
    if len(names) > 1 and from_the_other_table:
        raise Stopped(f"the evaluation {', '.join(from_the_other_table)} comes from the table of other evaluations and cannot be combined with another evaluation by ' + ': its rows are not all rows of the table of models, so standard scores over the same rows cannot be formed")
    return names


def rows_without_models(rows, models):
    """Returns (the rows whose column model holds none of the names in `models`, in their order; {name: the number of rows whose column model holds that name}, one key per name of `models`). A name is compared with the column as the text stands, without stripping spaces, as the other functions of this program read the column. The rows are the dictionaries that table_rows returns from the table of models, the table of Elo intervals or the table of other evaluations; all three hold the model's name in the column model. The rows that are kept are the same objects, not copies. Pure function."""
    names = set(models)
    kept = [row for row in rows if (row.get("model") or "") not in names]
    counts = {name: 0 for name in models}
    for row in rows:
        name = row.get("model") or ""
        if name in counts:
            counts[name] += 1
    return kept, counts


def check_models_to_leave_out(models, counts_in_the_table_of_models, main_row):
    """Stops when a model of `models` (the names given to --leave-out-model, in the order of the call) is named twice, when the model of `main_row` (a (model, effort) or None) is one of them, or when a model has no row in the table of models (`counts_in_the_table_of_models` is the count that rows_without_models returns for the table of models); the last is a guard against a typing mistake. Returns None otherwise. Pure function."""
    twice = sorted({name for name in models if models.count(name) > 1})
    if twice:
        raise Stopped(f"--leave-out-model names a model twice: {'; '.join(twice)}")
    if main_row is not None and main_row[0] in models:
        raise Stopped(f"--main-model names a model that --leave-out-model leaves out: {main_row[0]}")
    unknown = [name for name in models if counts_in_the_table_of_models.get(name, 0) == 0]
    if unknown:
        raise Stopped(f"the table of models has no row of the model to leave out: {'; '.join(unknown)}")


def names_of_evaluations_of_rows(rows):
    """Returns the set of the names in the column evaluation of the rows of a table of other evaluations, stripped of spaces as other_evaluations_of_rows strips them; empty names are left out. Pure function."""
    return {name for name in ((row.get("evaluation") or "").strip() for row in rows) if name}


def line_of_rows_left_out(model, in_the_table_of_models, in_the_elo_intervals, in_the_other_evaluations):
    """Returns the printed line rows_left_out of one model: the model, then the number of rows left out of each of the three tables. A number that is None stands for a table that the call does not give and is printed as "not given". Pure function."""
    def shown(count):
        return "not given" if count is None else str(count)

    return f"rows_left_out\t{model}\ttable_of_models {in_the_table_of_models}\telo_intervals {shown(in_the_elo_intervals)}\tother_evaluations {shown(in_the_other_evaluations)}"


def blocks_of_kinds(kinds, rows, level, spread, around, main_row, elo_intervals, other_evaluations=None):
    """Returns the printed lines of all kinds and the lines of the output table. Each kind is (kind of work, text of evaluations, helper). `other_evaluations` is what other_evaluations_of_rows returns, or None. Pure function."""
    printed, table = [], []
    for kind, evaluations_text, helper in kinds:
        names = names_of_text(evaluations_text, other_evaluations)
        combined = len(names) > 1
        from_the_other_table = not combined and names[0] not in EVALUATIONS
        is_elo = not combined and not from_the_other_table and EVALUATIONS[names[0]][1] == "elo"
        decimals = 1 if is_elo else 3
        unit = other_evaluations[names[0]]["unit"] if from_the_other_table else ("mean of standard scores" if combined else ("Elo points" if is_elo else "share between 0 and 1"))
        labels = other_evaluations[names[0]]["label"] if from_the_other_table else " + ".join(EVALUATIONS[name][0] for name in names)
        result = result_of_entries(combined_entries([entries_of_evaluation(rows, name, spread, elo_intervals, other_evaluations) for name in names]), level, around)
        others = [((other_around, other_spread), result_of_entries(combined_entries([entries_of_evaluation(rows, name, other_spread, elo_intervals, other_evaluations) for name in names]), level, other_around)) for other_around, other_spread in ALL_SETTINGS if (other_around, other_spread) != (around, spread)]
        rows_not_listed = {(row.get("model") or "", row.get("effort") or "") for row in rows} - {entry["row"] for entry in result["judged"]}
        printed.append(f"kind\t{kind}\thelper {helper}")
        printed.append(f"evaluations\t{labels}\tunit of the score: {unit}")
        printed.append(f"settings\tlevel {level:g}\tz {z_of_level(level):.4f}\tspread {spread}\taround {around}")
        printed.extend(lines_of_result(result, decimals, level, around, main_row, others, None, rows_not_listed))
        printed.append("")
        best, cheapest, firm, with_cost = result["best"], result["cheapest"], result["cheapest_not_at_the_edge"], result["cheapest_with_cost"]
        # `main` is None when no main row is named, and also when the main row is named and the evaluation does not list it (lines_of_result has stopped before this line when the table of models lacks the main row).
        main = next((entry for entry in result["judged"] if entry["row"] == main_row), None) if main_row is not None else None
        table.append([kind, labels, helper, label_of_row(best["row"]), text_of_score(best, decimals), f"{z_of_level(level) * best['spread_below']:.4f}", str(len(result["equal"])), "; ".join(f"{label_of_row(entry['row'])} {text_of_score(entry, decimals)} {text_of_cost(entry['cost'])}" for entry in result["equal"]), "not decided" if cheapest is None else label_of_row(cheapest["row"]), "" if cheapest is None else text_of_score(cheapest, decimals), "" if cheapest is None or cheapest["cost"] is None else f"{cheapest['cost']:.3f}", "" if with_cost is None else label_of_row(with_cost["row"]), "; ".join(label_of_row(entry["row"]) for entry in result["edge"]) or "none", "" if firm is None else label_of_row(firm["row"]), "" if main_row is None else label_of_row(main_row), "" if main_row is None else ("not listed" if main is None else ("yes" if main["equal"] else "no")), "" if main is None or main["cost"] is None else f"{main['cost']:.3f}"] + ["not decided" if other["cheapest"] is None else label_of_row(other["cheapest"]["row"]) for _setting, other in others])
    return printed, table


def blocks_of_methods(method_rows, level, spread, around):
    """Returns the printed lines of all comparisons of a table of methods. Pure function."""
    printed = []
    units = cost_units_of_method_rows(method_rows)
    for comparison, entries in comparisons_of_method_rows(method_rows, spread):
        others = []
        for other_around, other_spread in ALL_SETTINGS:
            if (other_around, other_spread) != (around, spread):
                other_entries = dict(comparisons_of_method_rows(method_rows, other_spread))[comparison]
                others.append(((other_around, other_spread), result_of_entries(other_entries, level, other_around)))
        printed.append(f"comparison\t{comparison}")
        printed.append(f"settings\tlevel {level:g}\tz {z_of_level(level):.4f}\tspread {spread}\taround {around}")
        printed.extend(lines_of_result(result_of_entries(entries, level, around), 3, level, around, None, others, units[comparison]))
        printed.append("")
    return printed


def main(argv=None):
    parser = argparse.ArgumentParser(description="Names the rows whose score is treated as equal to the best score, and then the cheapest of them.")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("kinds", "evaluations", "methods"):
        sub = commands.add_parser(command)
        if command == "evaluations":
            sub.add_argument("names")
        if command == "methods":
            sub.add_argument("methods_table")
        if command == "kinds":
            sub.add_argument("--kinds", required=True)
            sub.add_argument("--output")
            sub.add_argument("--leave-out-model", action="append", metavar="NAME")
        if command != "methods":
            sub.add_argument("--table", required=True)
            sub.add_argument("--elo-intervals")
            sub.add_argument("--other-evaluations")
            sub.add_argument("--main-model")
            sub.add_argument("--main-effort")
        sub.add_argument("--level", type=float, default=0.5)
        sub.add_argument("--spread", choices=("tasks", "attempts"), default="tasks")
        sub.add_argument("--around", choices=("best", "difference"), default="best")
    band = commands.add_parser("band")
    band.add_argument("--best", type=float, required=True)
    band.add_argument("--tasks", type=int, required=True)
    band.add_argument("--attempts", type=int, default=1)
    band.add_argument("--other", type=float)
    band.add_argument("--level", type=float, default=0.5)
    commands.add_parser("names").add_argument("--other-evaluations")
    arguments = parser.parse_args(argv)
    try:
        # The models of --leave-out-model (command kinds only); an empty list leaves every step below as it was before the option existed.
        leave_out = list(getattr(arguments, "leave_out_model", None) or [])
        other_evaluations, other_counts, other_names_before = None, None, set()
        if getattr(arguments, "other_evaluations", None) is not None:
            other_rows = table_rows(arguments.other_evaluations, COLUMNS_OF_OTHER_EVALUATIONS, "the table of other evaluations")
            if leave_out:
                other_names_before = names_of_evaluations_of_rows(other_rows)
                other_rows, other_counts = rows_without_models(other_rows, leave_out)
            other_evaluations = other_evaluations_of_rows(other_rows)
        if arguments.command == "names":
            for name, (label, kind, _score, _cost, tasks, attempts) in EVALUATIONS.items():
                print(f"{name}\t{label}\t{kind}\ttasks {tasks}\tattempts per task {attempts}")
            for name, evaluation in (other_evaluations or {}).items():
                print(f"{name}\t{evaluation['label']}\tfrom the table of other evaluations\trows {len(evaluation['rows'])}")
            return 0
        if arguments.command == "band":
            z = z_of_level(arguments.level)
            print(f"settings\tlevel {arguments.level:g}\tz {z:.4f}")
            for spread in ("tasks", "attempts") if arguments.attempts > 1 else ("tasks",):
                spread_of_best = spread_of_share(arguments.best, arguments.tasks, arguments.attempts, spread)
                print(f"spread {spread}\tbest {arguments.best:.4f}\tspread {spread_of_best:.4f}\thalf_width {z * spread_of_best:.4f}\tequal_from {arguments.best - z * spread_of_best:.4f}")
                if arguments.other is not None:
                    spread_of_other = spread_of_share(arguments.other, arguments.tasks, arguments.attempts, spread)
                    allowed_difference = z * math.sqrt(spread_of_best ** 2 + spread_of_other ** 2)
                    distance = arguments.best - arguments.other
                    print(f"spread {spread}\tother {arguments.other:.4f}\tdistance {distance:.4f}\taround best: {'equal' if distance <= z * spread_of_best + 1e-12 else 'not equal'}\taround difference: {'equal' if distance <= allowed_difference + 1e-12 else 'not equal'} (allowed {allowed_difference:.4f})")
            return 0
        if arguments.command == "methods":
            method_rows = table_rows(arguments.methods_table, ("comparison", "method", "score", "cost_per_task"), "the table of methods")
            if not method_rows:
                raise Stopped("the table of methods has no rows")
            for line in blocks_of_methods(method_rows, arguments.level, arguments.spread, arguments.around):
                print(line)
            return 0
        if (arguments.main_model is None) != (arguments.main_effort is None):
            raise Stopped("--main-model and --main-effort go together")
        main_row = None if arguments.main_model is None else (arguments.main_model, arguments.main_effort)
        rows = table_rows(arguments.table, ("model", "effort"), "the table of models")
        model_counts = None
        if leave_out:
            rows, model_counts = rows_without_models(rows, leave_out)
            check_models_to_leave_out(leave_out, model_counts, main_row)
            if not rows:
                raise Stopped("no row of the table of models is kept once the models are left out")
        elo_rows = None if arguments.elo_intervals is None else table_rows(arguments.elo_intervals, ("model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points"), "the table of Elo intervals")
        elo_counts = None
        if leave_out and elo_rows is not None:
            elo_rows, elo_counts = rows_without_models(elo_rows, leave_out)
        elo_intervals = {} if elo_rows is None else elo_intervals_of_rows(elo_rows)
        if arguments.command == "evaluations":
            kinds = [("(evaluations named in the call)", arguments.names, "none")]
        else:
            kinds = [(row["kind_of_work"], row["evaluations"], row["helper"]) for row in table_rows(arguments.kinds, ("kind_of_work", "evaluations", "helper"), "the kinds file")]
            if not kinds:
                raise Stopped("the kinds file has no rows")
        if leave_out and other_counts is not None:
            # An evaluation of the table of other evaluations whose rows were all left out is no longer in other_evaluations; a kind that names it would stop below as "unknown evaluation", which would hide the reason.
            named = {part.strip() for _kind, evaluations_text, _helper in kinds for part in (evaluations_text or "").split("+")}
            emptied = sorted((other_names_before - set(other_evaluations)) & named)
            if emptied:
                raise Stopped(f"every row of the evaluation {', '.join(emptied)} of the table of other evaluations is a row of a model left out, and the kinds file names that evaluation")
        left_out_lines = [line_of_rows_left_out(name, model_counts[name], None if elo_counts is None else elo_counts[name], None if other_counts is None else other_counts[name]) for name in leave_out]
        printed, table = blocks_of_kinds(kinds, rows, arguments.level, arguments.spread, arguments.around, main_row, elo_intervals, other_evaluations)
        output = getattr(arguments, "output", None)
        if output is not None:
            if Path(output).exists():
                raise Stopped(f"the output file exists; this program does not overwrite: {output}")
            other_columns = [f"cheapest_equal_row_if_around_{other_around}_spread_{other_spread}" for other_around, other_spread in ALL_SETTINGS if (other_around, other_spread) != (arguments.around, arguments.spread)]
            with open(output, "x", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
                writer.writerow(["kind_of_work", "evaluations", "helper", "best_row", "best_score", "half_width_of_the_range", "count_of_equal_rows", "equal_rows_cheapest_first_with_score_and_cost_per_task_usd", "cheapest_equal_row", "its_score", "its_cost_per_task_usd", "cheapest_equal_row_among_those_with_a_cost", "rows_at_the_edge", "cheapest_equal_row_not_at_the_edge", "main_row", "main_row_is_equal_to_best", "main_row_cost_per_task_usd"] + other_columns)
                writer.writerows(table)
        for line in left_out_lines + printed:
            print(line)
        if output is not None:
            print(f"lines_written\t{len(table)}\t{Path(output).name}")
        return 0
    except Stopped as reason:
        print(f"stopped\t{reason}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

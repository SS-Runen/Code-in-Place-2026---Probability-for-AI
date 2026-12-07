"""Turns the files that the benchmark LiveBench 2.0 publishes for one release into two tables for the delegation tools of this folder: a table of the overall score per row (model and effort) that `rows_equal_to_best.py` reads with `--other-evaluations`, and a table of methods that `rows_equal_to_best.py methods` reads.

Written by the helper agent `program-writer` (Claude Fable 5.2 at effort high) on 2026-12-07 from a brief of the main conversation. What LiveBench's files mean (the next paragraph) was given by that brief, which says it was established from the site's methodology page and program code; this program does not check it.

WHAT THE SITE'S FILES HOLD.
- table.csv, comma-separated, header `model,<suite column>,...`: one line per model; each suite column holds the model's mean task score for that suite, from 0 to 100.
- categories.json: an object. Every key except `_overall_weights` is a suite's name; its value is a list of column names of table.csv, and this program needs exactly one column per suite. `_overall_weights` (may be absent) maps suite names to weights; a suite without a weight counts 1.
- cost.csv, comma-separated: one line per model; for each suite column `<column>` the cost in US dollars of the model's whole run of that suite, and in `nq_<column>` the number of tasks of the suite. Other columns are not read.
- The site's overall score of a model is sum(weight * suite score) / sum(weight) over the suites; the site's code rounds it to two decimals. The site's "cost per task across suites" is the total cost over the suites divided by the total number of tasks over the suites.

THE ROWS TABLE (`--rows`) is written by hand. It is tab-separated with the columns livebench_model, model, effort, overall_stated_on_the_site, spread_stand_in_from_livebench_model, where_it_stands. Each line names one row (model and effort) of the delegation rule's table of models, and says in where_it_stands where the effort and a stated overall come from.

WHAT IS COMPUTED for a line WITH a livebench_model (s_c the suite score, w_c the weight, n_c the task count, cost_c the cost of the suite c):
1. overall = sum(w_c * s_c) / sum(w_c), written with two decimals.
2. When overall_stated_on_the_site is not empty: the computed overall, rounded to as many decimals as the stated text has, must equal the stated number; otherwise the program stops and names both numbers.
3. spread of the overall in points = 100 * sqrt(sum(w_c ** 2 * p_c * (1 - p_c) / n_c)) / sum(w_c), with p_c = s_c / 100, written with four decimals. Meaning: each suite score is a mean of n_c task scores between 0 and 100; sqrt(p * (1 - p) / n) is the largest standard error such a mean can have when the measured mean is taken for the true one and the tasks are a random sample of tasks; the suites are taken as independent. This is the AI's choice of a spread, because the site gives none. At a suite score of exactly 0 or 100 the suite adds nothing to the spread, which understates the uncertainty there.
4. total cost = sum of cost_c; tasks counted = sum of n_c; cost_per_task_usd = total cost / tasks counted (the site's definition); cost_per_task_weighted_as_the_score_usd = sum(w_c * cost_c / n_c) / sum(w_c). The three amounts are written with four decimals.

For a line WITHOUT a livebench_model (the site states this row's overall only in words) the score is overall_stated_on_the_site, written exactly as the text stands ("84.2" stays "84.2"), and the spread is the spread of the line whose livebench_model the column spread_stand_in_from_livebench_model names. That spread is a stand-in: it was formed from another row's suite scores. The cost fields, the suite scores and the task counts of such a line stay empty, because no file gives them.

The calculation runs in binary floating point (sums with math.fsum) and the numbers are written with Python's formatting, which rounds the binary value correctly to the decimals written; a binary value that lies exactly half-way between two written numbers goes to the one with the even last digit (72.5 is written "72" with no decimal), which may differ from the rounding of the site's code in that one case.

Usage (tested with Python 3.10 and 3.14; standard library only; `-I` keeps Python from loading code from the working folder, `-B` writes no cache files):

    python -I -B livebench_rows.py --release 20261106 --table-csv "<table.csv>" --categories-json "<categories.json>" --cost-csv "<cost.csv>" --rows "<rows table.tsv>" --output-evaluations "<new table.tsv>" --output-methods "<new table.tsv>"

OUTPUT 1 (`--output-evaluations`), tab-separated, one line per line of the rows table, in its order. Columns: evaluation (always "livebench_2_0_overall"), label ("LiveBench 2.0, overall (release <release>)"), unit_of_the_score ("points from 0 to 100"), model, effort, score, spread_of_score, how_the_spread_was_formed ("from the suite scores and task counts", or "stand-in: the spread of <livebench_model>, because no suite scores are published for this row"), cost_per_task_usd, tasks_counted_in_the_cost, total_cost_of_the_run_usd, cost_per_task_weighted_as_the_score_usd, livebench_model, one column suite_score_<column> per suite column in the order of categories.json (the score as its text stands in table.csv), weights_of_the_suites (a text such as "long_agentic 2; reasoning 1; coding 1.5", every suite column named with its weight; the same on every line, because the weights belong to the release), tasks_of_the_suites (the same form with the task counts; empty on a line without a livebench_model), where_it_stands (copied from the rows table).

OUTPUT 2 (`--output-methods`), tab-separated, with the columns comparison, method, score, cost_per_task, cost_unit, spread_of_score, tasks, attempts. For each suite, in the order of categories.json, one comparison "LiveBench 2.0 release <release>, suite <suite name> alone (<n_c> tasks)" with one line per line of the rows table that has a livebench_model: method is the row's short name (the model's name without a leading "Claude ", a space, the effort, for example "Fable 5.2 xhigh"), score is s_c / 100 with three decimals (a share between 0 and 1), cost_per_task is cost_c / n_c with four decimals, cost_unit is "US dollars per task", spread_of_score is empty, tasks is n_c, attempts is 1. Then one comparison "LiveBench 2.0 release <release>, overall (the site's weighted mean of the suites)" with one line per line of the rows table: score and spread_of_score as in output 1, cost_per_task the cost_per_task_usd of output 1 (empty when there is none), cost_unit "US dollars per task" on the lines that have a cost and empty on the others, tasks and attempts empty.

The program refuses to write when either output file exists. It checks both before it writes, so that nothing is written unless both can be written, and it opens both for exclusive creation. It deletes and changes no file.

IT STOPS, and writes nothing, when: an input is no file or has more than MOST_BYTES_OF_AN_INPUT bytes; a table has more than MOST_LINES_OF_A_TABLE lines; a table lacks a column that is needed or names a needed column twice; the release is empty; either output file exists, both outputs are one file, or the folder of an output is no folder; categories.json is no JSON object, names a key twice, names no suite, lists for a suite another number of columns than one, names one column for two suites, or holds a weight that is no finite number above 0 or that names a suite that does not exist; a column of categories.json is missing in table.csv, or it or its `nq_` column is missing in cost.csv; the rows table has no lines; a line of it has no model or no effort; a (model, effort), a livebench_model, or a short name stands twice in it; a livebench_model is missing in table.csv or cost.csv or stands twice there; a score cell is empty or no number from 0 to 100; a cost cell is empty, no number or negative; a task count is no whole number of at least 1; two lines of the rows table have different task counts for a suite; a stated overall is no plain decimal number from 0 to 100 or disagrees with the computed one; a line with a livebench_model also names a spread stand-in; a line without a livebench_model lacks the stated overall or the stand-in, or its stand-in is not the livebench_model of a line of the rows table.

Printed lines are a label, a tab, then data:

    release           the release as given
    weights           every suite column with its weight
    tasks             every suite column with its task count
    row               once per line of the rows table: the short name, "overall" and the score, "spread" and the spread, "cost_per_task_usd" and the cost or "(no cost given)"; on a line without a livebench_model also "spread_is_a_stand_in_from" and the livebench_model it comes from
    stated_overall    once per line that has a stated overall and suite scores: the short name, "stated" and the stated text, "computed" and the overall with two decimals, "computed_rounded_as_stated" and the overall rounded to the decimals of the stated text, "agrees yes"
    lines_written     once per output: the count of lines without the header, and the file's name

Exit codes: 0 done; 2 stopped, with `stopped<tab>reason` on standard error.

Memory: each input file is refused above MOST_BYTES_OF_AN_INPUT (5,000,000) bytes and each table above MOST_LINES_OF_A_TABLE (10,000) lines. categories.json and the rows table are read whole within those limits; of table.csv and cost.csv only the lines of the models that the rows table names are kept, and they are read line by line. Nothing else grows with the input.
"""
import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

MOST_BYTES_OF_AN_INPUT = 5_000_000
MOST_LINES_OF_A_TABLE = 10_000
EVALUATION = "livebench_2_0_overall"
UNIT_OF_THE_SCORE = "points from 0 to 100"
COST_UNIT = "US dollars per task"
COLUMNS_OF_THE_ROWS_TABLE = ("livebench_model", "model", "effort", "overall_stated_on_the_site", "spread_stand_in_from_livebench_model", "where_it_stands")
COLUMNS_OF_THE_METHODS = ("comparison", "method", "score", "cost_per_task", "cost_unit", "spread_of_score", "tasks", "attempts")
NUMBER_PATTERN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
PLAIN_DECIMAL_PATTERN = re.compile(r"[0-9]+(?:\.[0-9]+)?")
WHOLE_NUMBER_PATTERN = re.compile(r"[0-9]+(?:\.0+)?")


class Stopped(Exception):
    """Raised with the reason when the input cannot be used."""


def number_of_cell(text, what):
    """Returns the finite number that a cell of a table holds, or stops with `what` in the reason. An empty cell stops. Pure function."""
    stripped = (text or "").strip()
    if not stripped:
        raise Stopped(f"{what} is empty")
    if not NUMBER_PATTERN.fullmatch(stripped):
        raise Stopped(f"{what} is no number: {stripped!r}")
    value = float(stripped)
    if not math.isfinite(value):
        raise Stopped(f"{what} is not a finite number: {stripped!r}")
    return value


def task_count_of_cell(text, what):
    """Returns the whole number of at least 1 that a cell holds ("25", also "25.0"), or stops with `what` in the reason. Pure function."""
    stripped = (text or "").strip()
    if not WHOLE_NUMBER_PATTERN.fullmatch(stripped) or int(stripped.partition(".")[0]) < 1:
        raise Stopped(f"{what} is no whole number of at least 1: {stripped!r}")
    return int(stripped.partition(".")[0])


def short_name_of_row(model, effort):
    """Returns the short name of a row: the model's name without a leading "Claude ", a space, the effort; for example "Fable 5.2 xhigh". Pure function."""
    return f"{model[len('Claude '):] if model.startswith('Claude ') else model} {effort}"


def object_without_repeated_keys(pairs):
    """Returns the pairs of one JSON object as a dictionary in their order, or stops when a key stands twice. Pure function."""
    keys = [key for key, _value in pairs]
    repeated = sorted({key for key in keys if keys.count(key) > 1})
    if repeated:
        raise Stopped(f"categories.json names a key twice: {', '.join(repeated)}")
    return dict(pairs)


def suites_of_categories(categories):
    """Returns [(suite name, column of table.csv, weight)] in the order of categories.json, from its parsed content. A suite without a weight counts 1. Stops as the module's docstring says. Pure function."""
    if not isinstance(categories, dict):
        raise Stopped("categories.json holds no object")
    weights = categories.get("_overall_weights", {})
    if not isinstance(weights, dict):
        raise Stopped("_overall_weights of categories.json is no object")
    suites = []
    for suite, columns in categories.items():
        if suite == "_overall_weights":
            continue
        if not isinstance(columns, list) or len(columns) != 1 or not isinstance(columns[0], str) or not columns[0].strip():
            raise Stopped(f"the suite {suite!r} of categories.json lists another number of columns than one: {columns!r}")
        if any(columns[0] == column for _suite, column, _weight in suites):
            raise Stopped(f"categories.json names the column {columns[0]!r} for two suites")
        suites.append((suite, columns[0], 1.0))
    if not suites:
        raise Stopped("categories.json names no suite")
    names = [suite for suite, _column, _weight in suites]
    for suite, weight in weights.items():
        if suite not in names:
            raise Stopped(f"a weight of categories.json names a suite that does not exist: {suite!r}")
        try:
            usable = not isinstance(weight, bool) and isinstance(weight, (int, float)) and math.isfinite(weight) and weight > 0
        except OverflowError:
            usable = False
        if not usable:
            raise Stopped(f"the weight of the suite {suite!r} in categories.json is no finite number above 0: {weight!r}")
    return [(suite, column, float(weights.get(suite, 1.0))) for suite, column, _weight in suites]


def text_of_suite_values(suites, values):
    """Returns a text such as "long_agentic 2; reasoning 1; coding 1.5": every suite column with its value. Pure function."""
    return "; ".join(f"{column} {value:g}" for (_suite, column, _weight), value in zip(suites, values))


def lines_by_model(lines, what):
    """Returns {model: line} from the kept lines of table.csv or cost.csv, or stops when a model stands twice. Pure function."""
    by_model = {}
    for line in lines:
        model = (line.get("model") or "").strip()
        if model in by_model:
            raise Stopped(f"{what} has two lines for the model {model}")
        by_model[model] = line
    return by_model


def records_of_rows(row_lines, suites, score_lines, cost_lines):
    """Returns one record (a dictionary of texts and numbers) per line of the rows table, in its order, computed as the module's docstring says. `suites` is what suites_of_categories returns; `score_lines` and `cost_lines` are the lines of table.csv and cost.csv (dictionaries by column name) of the models that the rows table names. Stops as the module's docstring says. Pure function."""
    if not row_lines:
        raise Stopped("the rows table has no lines")
    scores_by_model, costs_by_model = lines_by_model(score_lines, "table.csv"), lines_by_model(cost_lines, "cost.csv")
    weights = [weight for _suite, _column, weight in suites]
    sum_of_weights = math.fsum(weights)
    records, by_livebench_model, seen_rows, seen_short_names = [], {}, set(), set()
    counts_of_the_first, first_livebench_model = None, None
    for line in row_lines:
        livebench_model = (line.get("livebench_model") or "").strip()
        model, effort = (line.get("model") or "").strip(), (line.get("effort") or "").strip()
        stated = (line.get("overall_stated_on_the_site") or "").strip()
        stand_in = (line.get("spread_stand_in_from_livebench_model") or "").strip()
        if not model or not effort:
            raise Stopped(f"a line of the rows table has no model or no effort: model {model!r}, effort {effort!r}")
        short_name = short_name_of_row(model, effort)
        if (model, effort) in seen_rows:
            raise Stopped(f"the rows table names the row {model} {effort} twice")
        if short_name in seen_short_names:
            raise Stopped(f"two lines of the rows table have the short name {short_name}")
        seen_rows.add((model, effort))
        seen_short_names.add(short_name)
        if stated and (not PLAIN_DECIMAL_PATTERN.fullmatch(stated) or not 0.0 <= float(stated) <= 100.0):
            raise Stopped(f"the stated overall of {short_name} is no plain decimal number from 0 to 100: {stated!r}")
        record = {"model": model, "effort": effort, "short_name": short_name, "livebench_model": livebench_model, "stated": stated, "stand_in": stand_in, "where_it_stands": line.get("where_it_stands") or "", "score_texts": None, "scores": None, "costs": None, "counts": None, "cost_per_task": "", "tasks_counted": "", "total_cost": "", "weighted_cost": "", "rounded_as_stated": ""}
        if livebench_model:
            if livebench_model in by_livebench_model:
                raise Stopped(f"the rows table names the livebench_model {livebench_model} twice")
            if stand_in:
                raise Stopped(f"the line of {livebench_model} in the rows table has suite scores of its own and names a spread stand-in as well: {stand_in}")
            if livebench_model not in scores_by_model:
                raise Stopped(f"table.csv has no line for the model {livebench_model}")
            if livebench_model not in costs_by_model:
                raise Stopped(f"cost.csv has no line for the model {livebench_model}")
            score_texts, scores, costs, counts = [], [], [], []
            for _suite, column, _weight in suites:
                score = number_of_cell(scores_by_model[livebench_model].get(column), f"the score of {livebench_model} in the column {column} of table.csv")
                if not 0.0 <= score <= 100.0:
                    raise Stopped(f"the score of {livebench_model} in the column {column} of table.csv is no number from 0 to 100: {score}")
                cost = number_of_cell(costs_by_model[livebench_model].get(column), f"the cost of {livebench_model} in the column {column} of cost.csv")
                if cost < 0:
                    raise Stopped(f"the cost of {livebench_model} in the column {column} of cost.csv is negative: {cost}")
                score_texts.append(scores_by_model[livebench_model][column].strip())
                scores.append(score)
                costs.append(cost)
                counts.append(task_count_of_cell(costs_by_model[livebench_model].get(f"nq_{column}"), f"the task count of {livebench_model} in the column nq_{column} of cost.csv"))
            if counts_of_the_first is None:
                counts_of_the_first, first_livebench_model = counts, livebench_model
            for (_suite, column, _weight), count, count_of_the_first in zip(suites, counts, counts_of_the_first):
                if count != count_of_the_first:
                    raise Stopped(f"two lines of the rows table have different task counts for the suite column {column}: {count_of_the_first} for {first_livebench_model}, {count} for {livebench_model}")
            overall = math.fsum(weight * score for weight, score in zip(weights, scores)) / sum_of_weights
            if stated:
                decimals = len(stated.partition(".")[2])
                rounded = f"{overall:.{decimals}f}"
                if float(rounded) != float(stated):
                    raise Stopped(f"the overall of {livebench_model} differs: computed from the suite scores {overall:.2f}, rounded to {decimals} decimals {rounded}; stated in the rows table {stated}")
                record["rounded_as_stated"] = rounded
            spread = 100.0 * math.sqrt(math.fsum(weight ** 2 * (score / 100.0) * (1.0 - score / 100.0) / count for weight, score, count in zip(weights, scores, counts))) / sum_of_weights
            total_cost, tasks_counted = math.fsum(costs), sum(counts)
            record.update({"score_texts": score_texts, "scores": scores, "costs": costs, "counts": counts, "score": f"{overall:.2f}", "spread": f"{spread:.4f}", "how": "from the suite scores and task counts", "cost_per_task": f"{total_cost / tasks_counted:.4f}", "tasks_counted": str(tasks_counted), "total_cost": f"{total_cost:.4f}", "weighted_cost": f"{math.fsum(weight * cost / count for weight, cost, count in zip(weights, costs, counts)) / sum_of_weights:.4f}"})
            by_livebench_model[livebench_model] = record
        else:
            if not stated:
                raise Stopped(f"the line of {short_name} in the rows table has neither a livebench_model nor a stated overall")
            if not stand_in:
                raise Stopped(f"the line of {short_name} in the rows table has no livebench_model and names no spread stand-in")
            record.update({"score": stated, "spread": None, "how": f"stand-in: the spread of {stand_in}, because no suite scores are published for this row"})
        records.append(record)
    for record in records:
        if not record["livebench_model"]:
            if record["stand_in"] not in by_livebench_model:
                raise Stopped(f"the spread stand-in of {record['short_name']} is not the livebench_model of a line of the rows table: {record['stand_in']}")
            record["spread"] = by_livebench_model[record["stand_in"]]["spread"]
    return records


def task_counts_of_records(records):
    """Returns the task counts per suite, which are the same on every record that has suite scores. Pure function."""
    return next(record["counts"] for record in records if record["counts"] is not None)


def evaluation_table(release, suites, records):
    """Returns the header and the lines of output 1. Pure function."""
    header = ["evaluation", "label", "unit_of_the_score", "model", "effort", "score", "spread_of_score", "how_the_spread_was_formed", "cost_per_task_usd", "tasks_counted_in_the_cost", "total_cost_of_the_run_usd", "cost_per_task_weighted_as_the_score_usd", "livebench_model"] + [f"suite_score_{column}" for _suite, column, _weight in suites] + ["weights_of_the_suites", "tasks_of_the_suites", "where_it_stands"]
    weights_text = text_of_suite_values(suites, [weight for _suite, _column, weight in suites])
    lines = []
    for record in records:
        has_suites = record["counts"] is not None
        lines.append([EVALUATION, f"LiveBench 2.0, overall (release {release})", UNIT_OF_THE_SCORE, record["model"], record["effort"], record["score"], record["spread"], record["how"], record["cost_per_task"], record["tasks_counted"], record["total_cost"], record["weighted_cost"], record["livebench_model"]] + (record["score_texts"] if has_suites else ["" for _suite in suites]) + [weights_text, text_of_suite_values(suites, record["counts"]) if has_suites else "", record["where_it_stands"]])
    return header, lines


def methods_table(release, suites, records):
    """Returns the header and the lines of output 2. Pure function."""
    counts = task_counts_of_records(records)
    lines = []
    for position, (suite, _column, _weight) in enumerate(suites):
        for record in records:
            if record["counts"] is not None:
                lines.append([f"LiveBench 2.0 release {release}, suite {suite} alone ({counts[position]} tasks)", record["short_name"], f"{record['scores'][position] / 100.0:.3f}", f"{record['costs'][position] / record['counts'][position]:.4f}", COST_UNIT, "", str(record["counts"][position]), "1"])
    for record in records:
        lines.append([f"LiveBench 2.0 release {release}, overall (the site's weighted mean of the suites)", record["short_name"], record["score"], record["cost_per_task"], COST_UNIT if record["cost_per_task"] else "", record["spread"], "", ""])
    return list(COLUMNS_OF_THE_METHODS), lines


def printed_lines(release, suites, records):
    """Returns the printed lines before the lines `lines_written`. Pure function."""
    lines = [f"release\t{release}", "weights\t" + text_of_suite_values(suites, [weight for _suite, _column, weight in suites]), "tasks\t" + text_of_suite_values(suites, task_counts_of_records(records))]
    for record in records:
        lines.append(f"row\t{record['short_name']}\toverall {record['score']}\tspread {record['spread']}\tcost_per_task_usd {record['cost_per_task'] or '(no cost given)'}" + ("" if record["livebench_model"] else f"\tspread_is_a_stand_in_from {record['stand_in']}"))
    for record in records:
        if record["livebench_model"] and record["stated"]:
            lines.append(f"stated_overall\t{record['short_name']}\tstated {record['stated']}\tcomputed {record['score']}\tcomputed_rounded_as_stated {record['rounded_as_stated']}\tagrees yes")
    return lines


def checked_input(path, what):
    """Returns the path of an input file, or stops when it is no file or has more than MOST_BYTES_OF_AN_INPUT bytes."""
    file_path = Path(path)
    if not file_path.is_file():
        raise Stopped(f"{what} is no file: {path}")
    if file_path.stat().st_size > MOST_BYTES_OF_AN_INPUT:
        raise Stopped(f"{what} has more than {MOST_BYTES_OF_AN_INPUT} bytes")
    return file_path


def table_lines(path, what, delimiter, needed_columns, models_kept=None):
    """Reads a delimited table of at most MOST_LINES_OF_A_TABLE lines, line by line, and returns its lines as dictionaries; with `models_kept`, only the lines whose column model is one of them."""
    file_path = checked_input(path, what)
    lines, count = [], 0
    try:
        with open(file_path, encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter=delimiter)
            names = reader.fieldnames or []
            missing = [column for column in needed_columns if column not in names]
            if missing:
                raise Stopped(f"{what} lacks the columns: {', '.join(missing)}")
            repeated = [column for column in needed_columns if names.count(column) > 1]
            if repeated:
                raise Stopped(f"{what} names a column twice: {', '.join(repeated)}")
            for line in reader:
                count += 1
                if count > MOST_LINES_OF_A_TABLE:
                    raise Stopped(f"{what} has more than {MOST_LINES_OF_A_TABLE} lines")
                if models_kept is None or (line.get("model") or "").strip() in models_kept:
                    lines.append(line)
    except (UnicodeDecodeError, csv.Error) as error:
        raise Stopped(f"{what} cannot be read as a table: {error}") from None
    return lines


def categories_of_file(path):
    """Reads categories.json (at most MOST_BYTES_OF_AN_INPUT bytes) and returns its parsed content."""
    file_path = checked_input(path, "categories.json")
    try:
        return json.loads(file_path.read_text(encoding="utf-8"), object_pairs_hook=object_without_repeated_keys)
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        raise Stopped(f"categories.json cannot be read as JSON: {error}") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Writes the overall score of LiveBench 2.0 per row of the table of models, and a table of methods, from the files of one release.")
    parser.add_argument("--release", required=True)
    parser.add_argument("--table-csv", required=True)
    parser.add_argument("--categories-json", required=True)
    parser.add_argument("--cost-csv", required=True)
    parser.add_argument("--rows", required=True)
    parser.add_argument("--output-evaluations", required=True)
    parser.add_argument("--output-methods", required=True)
    arguments = parser.parse_args(argv)
    try:
        release = arguments.release.strip()
        if not release or any(ord(character) < 32 for character in release):
            raise Stopped(f"the release is empty or holds a control character: {arguments.release!r}")
        outputs = [Path(arguments.output_evaluations), Path(arguments.output_methods)]
        for output in outputs:
            if output.exists() or output.is_symlink():
                raise Stopped(f"the output file exists; this program does not overwrite: {output}")
        if outputs[0].resolve() == outputs[1].resolve():
            raise Stopped(f"the two outputs are one file: {outputs[0]}")
        for output in outputs:
            if not output.resolve().parent.is_dir():
                raise Stopped(f"the folder of the output file is no folder: {output}")
        for path, what in ((arguments.table_csv, "table.csv"), (arguments.categories_json, "categories.json"), (arguments.cost_csv, "cost.csv"), (arguments.rows, "the rows table")):
            checked_input(path, what)
        suites = suites_of_categories(categories_of_file(arguments.categories_json))
        columns = [column for _suite, column, _weight in suites]
        row_lines = table_lines(arguments.rows, "the rows table", "\t", COLUMNS_OF_THE_ROWS_TABLE)
        models_kept = {(line.get("livebench_model") or "").strip() for line in row_lines} - {""}
        score_lines = table_lines(arguments.table_csv, "table.csv", ",", ["model"] + columns, models_kept)
        cost_lines = table_lines(arguments.cost_csv, "cost.csv", ",", ["model"] + columns + [f"nq_{column}" for column in columns], models_kept)
        records = records_of_rows(row_lines, suites, score_lines, cost_lines)
        tables = [evaluation_table(release, suites, records), methods_table(release, suites, records)]
        written = []
        try:
            for output, (header, lines) in zip(outputs, tables):
                with open(output, "x", encoding="utf-8", newline="") as handle:
                    writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
                    writer.writerow(header)
                    writer.writerows(lines)
                written.append(output.name)
        except OSError as error:
            raise Stopped(f"an output file could not be written: {error}; written before that: {', '.join(written) or 'nothing'}") from None
        for line in printed_lines(release, suites, records):
            print(line)
        for output, (_header, lines) in zip(outputs, tables):
            print(f"lines_written\t{len(lines)}\t{output.name}")
        return 0
    except Stopped as reason:
        print(f"stopped\t{reason}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

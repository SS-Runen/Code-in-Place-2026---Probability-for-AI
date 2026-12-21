"""Builds one table of the Claude models, at every effort level that the Artificial Analysis model pages carry, from the data embedded in those pages.

Written by the AI (Claude Fable 5.2) on 2026-12-07 for its side task on delegating work to agents and scripts. Every number in the table is read from the pages as fetched; the program computes only what the header of each computed column says.

Usage:

    python -I -B claude_models_from_aa_pages.py --tool-folder "<folder that holds aa_embedded_data.py>" --output "<table.tsv>" [--costs-from-earlier-table "<table of models that this program wrote earlier.tsv>"] [--tasks-of-evaluation <evaluation>=<number of tasks> ...] "<body of a model page>" ["<body>" ...]

It refuses to write when the output file exists. It prints the number of rows and, for each score column, the rows that no other row beats on both score and cost (see the column list below).

Columns read from the page: model, effort, default_effort (the effort that the page gives as the release's default), release_date, intelligence_index, the scores of the nine evaluations of the Intelligence Index v5.0.2 as the page names them, omniscience_net (the page's field "omniscience"), prices in US dollars per 1,000,000 tokens, context_window_tokens, index_cost_per_task_usd (the page's "intelligenceIndexCostPerTask.cost.total"), index_cost_total_usd, index_output_tokens_per_task, index_seconds_per_task.

Columns computed here:
- cost_per_task_<evaluation>_usd = the page's "weightedCostPerTask" of that evaluation divided by the evaluation's weight in the Intelligence Index v5.0.2 (the weights are those of the methodology page fetched on 2026-12-07; AA-Omniscience has 15%). The page does not say how "weightedCostPerTask" is formed; that it is weight times cost per task is this program's reading, supported by one fact: for each model the nine values add up to the page's total cost per task. The program checks that sum and stops when it differs by more than 0.01.
- half_width_95_at_most_<evaluation> = 1.96 * sqrt(p * (1 - p) / n), with p the score and n the number of tasks or questions of the evaluation. For a score that is a mean over tasks of values between 0 and 1 this is the largest value the half-width of a 95% interval can take when tasks are a random sample of n; repeats of a task make it smaller, never larger. It says nothing about paired comparisons of two models on the same tasks, which can resolve smaller differences.

Memory: each body is at most 40,000,000 bytes (the tool refuses larger ones); the table has one row per model and effort.

Changed on 2026-12-21 by the helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21, so that the program reads the model pages fetched on 2026-12-21 as well as those fetched on 2026-12-07. On the pages of 2026-12-21 two score fields are spelled with other letter case (`frontiercode20` for `frontierCode20`, `automationbenchPartialScore` for `automationBenchPartialScore`), and the pages carry the Intelligence Index v5.1, in which FrontierPhysics replaced CritPt v2 (Hard Subset) at the same weight of 10% (methodology page fetched on 2026-12-21, section "Version History"); the cost breakdown of those pages lists the slug `frontierphysics` and no `critpt-v2-hard`, while the CritPt score field `critptAgenticHard` is still on the pages. The changes:
- Score fields (the fields of SCORE_FIELD_AND_TASKS): a field is read under its exact name; when that name is absent, under the one key of the model object that equals it apart from letter case (compared with str.casefold). When one model object holds two or more different keys that equal the name apart from letter case (the exact name counted among them), the program stops with exit code 3, writes no table, and prints one line `stopped` that names the field. For each evaluation read under another spelling it prints one line `score_field_read_under_other_spelling<TAB><evaluation><TAB><spelling on the page>` (one line per evaluation and spelling, over all pages read). A field that is absent in every spelling gives an empty cell, as before. All other fields (prices, the index, the cost breakdown, the Elo rating) are read by their exact names, as before.
- Sum check: it adds up all the weighted costs that the page's cost breakdown lists, whatever their number and slugs. Before this change it added them only when exactly nine of them were numbers; it did not look at the slugs, so on the pages of 2026-12-21 it added the nine listed values, FrontierPhysics among them, and the check passed. The check is still reported through the same means: the program stops with exit code 3 and one line `stopped` saying that the weighted costs of the row do not add up to the total cost per task; that line now gives the number of weighted costs listed instead of the word "nine". It stops when the list is empty, when a listed weighted cost or the total is no finite number, or when the sum differs from the total by more than 0.01. The cost columns are still those of the nine evaluations of WEIGHT_AND_SLUG with the weights of v5.0.2 (the eight evaluations that v5.0.2 and v5.1 share have the same weight in both); an evaluation that the page lists under another slug (FrontierPhysics on the pages of 2026-12-21) enters the sum check only and gets no column.
- Option --costs-from-earlier-table FILE: FILE is a table of models that this program wrote earlier. A cost per task that is empty for a row (model, effort) is copied from the same row and column of FILE only when every score column of that evaluation (SCORE_COLUMNS_OF_EVALUATION; for AA-Omniscience the three columns omniscience_accuracy, omniscience_hallucination_rate and omniscience_net) is non-empty and the same text in both tables. The order of the main conversation reads such equal scores as the same run of the evaluation and so the same cost. Two empty scores are not taken as equal. A cost that the page gives is never replaced, and an empty cost of FILE is not copied. With the option, one column cost_source_<evaluation> per evaluation of WEIGHT_AND_SLUG is appended after all other columns, in the order of WEIGHT_AND_SLUG; its value is `page` (the page gives the cost), `earlier table` (copied from FILE) or empty (neither). The name of FILE (its last path part) is printed in one line `costs_from_earlier_table`, and one line `cost_source` per evaluation counts the rows of each source. The program stops with exit code 2, before it reads any page and without writing, when FILE lacks a column that the comparison needs (model, effort, and the score and cost columns of the nine evaluations), when a line of FILE has another number of fields than its header, when FILE lists one row (model, effort) twice, or when FILE has more than MOST_BYTES_OF_EARLIER_TABLE bytes. Without the option the table is the same, byte for byte, as the one the program wrote before this change.
- Two facts found while this change was made and not acted upon, because the order did not cover them: (1) the methodology page fetched on 2026-12-21 states that AutomationBench-AA v1.5 runs 100 tasks three times, while SCORE_FIELD_AND_TASKS still counts the 657 tasks of v5.0.2, so half_width_95_at_most_automationbench is computed with n = 657 for those pages too; (2) between the pages fetched on 2026-12-07 and on 2026-12-21, the cost per task that the page gives changed in 27 cells whose score stayed the same text: FrontierCode-AA 2.0 in 6 rows (Claude Opus 5.5 max and the five rows of Claude Haiku 5.5), Terminal-Bench 4.1 and Terminal-Bench-Science in 10 rows each (the five rows of Claude Opus 5.5 and the five of Claude Haiku 5.5), and AutomationBench in 1 row (Claude Haiku 5.5 high); the prices per token on the pages did not change. So on these pages an equal score did not always come with an equal cost, and a cost copied from an earlier table is the cost that table shows, which need not be the cost the page would show now.

Changed on 2026-12-21 by the main conversation (Claude Opus 5.5, effort max), a change of a few lines: option --tasks-of-evaluation NAME=N (it may be given more than once) sets the number of tasks n of the evaluation NAME (a key of SCORE_FIELD_AND_TASKS) for the column half_width_95_at_most_NAME; without it, n is the number in SCORE_FIELD_AND_TASKS, so that the tables written from the pages of 2026-12-07 do not change. The reason is fact (1) above: the methodology page fetched on 2026-12-21 states 100 tasks, each run three times, for AutomationBench-AA v1.5 (657 tasks, one run, on the page of 2026-12-07), so the table of the pages of 2026-12-21 is written with --tasks-of-evaluation automationbench=100. The three runs of a task are not counted as tasks, as for the other evaluations with repeats. The program refuses (exit 2, nothing written) a name that is not a key of SCORE_FIELD_AND_TASKS, a number that is not a whole number of at least 1, and a name given twice; it prints one line tasks_of_evaluation NAME N for each name given.
"""
import argparse
import importlib.util
import math
import sys
from pathlib import Path

WEIGHT_AND_SLUG = {"briefcase": (0.15, "aa-briefcase"), "automationbench": (0.05, "automationbench-aa"), "gdp_pdf": (0.05, "gdp-pdf"), "frontiercode_2_0": (0.15, "frontiercode-2-0"), "terminal_bench_4_1": (0.10, "terminalbench-4-1"), "terminal_bench_science": (0.15, "terminal-bench-science"), "critpt_v2_hard": (0.10, "critpt-v2-hard"), "omniscience": (0.15, "omniscience"), "hle_diamond": (0.10, "hle-diamond")}
SCORE_FIELD_AND_TASKS = {"terminal_bench_4_1": ("terminalBench41", 66), "frontiercode_2_0": ("frontierCode20", 132), "terminal_bench_science": ("terminalBenchScience", 70), "critpt_v2_hard": ("critptAgenticHard", 40), "hle_diamond": ("hleDiamond", 1000), "gdp_pdf": ("gdpPdfAllPass", 100), "automationbench": ("automationBenchPartialScore", 657), "omniscience_accuracy": ("omniscienceAccuracy", 3000)}
EFFORT_ORDER = {"max": 0, "xhigh": 1, "high": 2, "medium": 3, "low": 4}
MODEL_ORDER = {"Claude Fable 5.2": 0, "Claude Opus 5.5": 1, "Claude Sonnet 5.5": 2, "Claude Haiku 5.5": 3}
# The score columns of the table that belong to each evaluation of WEIGHT_AND_SLUG. With --costs-from-earlier-table, a cost is copied only when all of them are non-empty and equal in both tables.
SCORE_COLUMNS_OF_EVALUATION = {"briefcase": ("briefcase_elo",), "automationbench": ("automationbench",), "gdp_pdf": ("gdp_pdf",), "frontiercode_2_0": ("frontiercode_2_0",), "terminal_bench_4_1": ("terminal_bench_4_1",), "terminal_bench_science": ("terminal_bench_science",), "critpt_v2_hard": ("critpt_v2_hard",), "omniscience": ("omniscience_accuracy", "omniscience_hallucination_rate", "omniscience_net"), "hle_diamond": ("hle_diamond",)}
MOST_BYTES_OF_EARLIER_TABLE = 10_000_000
SOURCE_PAGE = "page"
SOURCE_EARLIER_TABLE = "earlier table"


def rounded(value, digits):
    """Returns the number rounded for the table, or "" when the page has no number. Pure function."""
    return "" if not isinstance(value, (int, float)) or isinstance(value, bool) else f"{value:.{digits}f}"


def half_width_at_most(score, tasks):
    """Returns 1.96 * sqrt(p(1-p)/n), or None when the score is no number between 0 and 1. Pure function."""
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not 0 <= score <= 1:
        return None
    return 1.96 * math.sqrt(score * (1 - score) / tasks)


def is_finite_number(value):
    """Returns True for an int or float that is finite and no bool. Pure function."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def score_field_key(model, field):
    """Returns the key under which the model object holds the score field `field`: the exact name when it is the only key equal to `field` apart from letter case, else the one such key; None when there is none. Raises ValueError, naming the field, when two or more different keys equal `field` apart from letter case. Pure function."""
    spellings = sorted(key for key in model if isinstance(key, str) and key.casefold() == field.casefold())
    if len(spellings) > 1:
        raise ValueError(f"two or more spellings of the score field {field} on one model object\t{', '.join(spellings)}")
    return spellings[0] if spellings else None


def sum_of_listed_weighted_costs(evaluations):
    """Returns (sum, count): the sum of the weightedCostPerTask values of all objects that the cost breakdown lists, or None when the list holds no object or a value is no finite number; and the number of objects listed. Pure function."""
    values = [item.get("weightedCostPerTask") for item in (evaluations if isinstance(evaluations, list) else []) if isinstance(item, dict)]
    return (sum(values) if values and all(is_finite_number(value) for value in values) else None), len(values)


def sum_check_passes(sum_of_weighted_costs, total):
    """Returns True when both are finite numbers that differ by at most 0.01. Pure function."""
    return is_finite_number(sum_of_weighted_costs) and is_finite_number(total) and abs(sum_of_weighted_costs - total) <= 0.01


def task_counts_from_options(texts):
    """Returns the number of tasks of each evaluation of SCORE_FIELD_AND_TASKS, with the numbers that the texts NAME=N set in place of the defaults, and the list of (NAME, N) given. Raises ValueError for a text without "=", a NAME that is not a key of SCORE_FIELD_AND_TASKS, an N that is not a whole number of at least 1 written with digits only, and a NAME given twice. Pure function."""
    counts = {name: tasks for name, (_field, tasks) in SCORE_FIELD_AND_TASKS.items()}
    given = []
    for text in texts:
        name, sign, number = text.partition("=")
        if not sign:
            raise ValueError(f"--tasks-of-evaluation needs NAME=N\t{text}")
        if name not in SCORE_FIELD_AND_TASKS:
            raise ValueError(f"--tasks-of-evaluation names no evaluation of the table\t{name}")
        if not (number.isascii() and number.isdigit()) or int(number) < 1:
            raise ValueError(f"--tasks-of-evaluation needs a whole number of at least 1\t{text}")
        if name in [item[0] for item in given]:
            raise ValueError(f"--tasks-of-evaluation names one evaluation twice\t{name}")
        counts[name] = int(number)
        given.append((name, int(number)))
    return counts, given


def row_of_model(model, at, task_counts=None):
    """Returns the table row (a dictionary) of one embedded model object. `at` is the function value_at_path of the tool. Keys that begin with "_" are not written: "_other_spellings" lists (evaluation, key on the page) for each score field read under another spelling. Raises ValueError when a score field has two or more spellings. `task_counts` maps each evaluation of SCORE_FIELD_AND_TASKS to its number of tasks (default: the numbers of SCORE_FIELD_AND_TASKS). Pure function."""
    task_counts = task_counts if task_counts is not None else {name: tasks for name, (_field, tasks) in SCORE_FIELD_AND_TASKS.items()}
    keys = {name: score_field_key(model, field) for name, (field, _tasks) in SCORE_FIELD_AND_TASKS.items()}
    row = {"model": at(model, "release.name"), "effort": at(model, "effort.label"), "default_effort": at(model, "release.defaultEffort.label"), "release_date": at(model, "releaseDate"), "intelligence_index": rounded(model.get("intelligenceIndex"), 2)}
    for name in SCORE_FIELD_AND_TASKS:
        row[name] = rounded(model.get(keys[name]) if keys[name] is not None else None, 3)
    row["omniscience_hallucination_rate"] = rounded(model.get("omniscienceHallucinationRate"), 3)
    row["omniscience_net"] = rounded(model.get("omniscience"), 2)
    row["briefcase_elo"] = rounded(at(model, "briefcaseBreakdown.overall.elo"), 1)
    row["price_input_usd_per_million_tokens"] = rounded(model.get("price1mInputTokens"), 2)
    row["price_output_usd_per_million_tokens"] = rounded(model.get("price1mOutputTokens"), 2)
    row["price_cache_hit_usd_per_million_tokens"] = rounded(model.get("cacheHitPrice"), 2)
    row["context_window_tokens"] = at(model, "contextWindowTokens")
    total = at(model, "intelligenceIndexCostPerTask.cost.total")
    row["index_cost_per_task_usd"] = rounded(total, 3)
    row["index_cost_total_usd"] = rounded(at(model, "intelligenceIndexCost.total"), 0)
    row["index_output_tokens_per_task"] = rounded(at(model, "intelligenceIndexOutputTokensPerTask.output"), 0)
    row["index_seconds_per_task"] = rounded(model.get("intelligenceIndexTimePerTask"), 0)
    listed = at(model, "intelligenceIndexCostPerTask.evaluations")
    weighted = {item.get("slug"): item.get("weightedCostPerTask") for item in (listed or []) if isinstance(item, dict)}
    row["_sum_of_weighted_costs"], row["_count_of_weighted_costs"] = sum_of_listed_weighted_costs(listed)
    row["_total_cost_per_task"] = total
    for name, (weight, slug) in WEIGHT_AND_SLUG.items():
        value = weighted.get(slug)
        row[f"cost_per_task_{name}_usd"] = rounded(value / weight, 3) if isinstance(value, (int, float)) else ""
    for name in SCORE_FIELD_AND_TASKS:
        row[f"half_width_95_at_most_{name}"] = rounded(half_width_at_most(model.get(keys[name]) if keys[name] is not None else None, task_counts[name]), 3)
    row["_other_spellings"] = [(name, keys[name]) for name, (field, _tasks) in SCORE_FIELD_AND_TASKS.items() if keys[name] is not None and keys[name] != field]
    return row


def columns_needed_from_earlier_table():
    """Returns the columns that a table given with --costs-from-earlier-table must have. Pure function."""
    needed = ["model", "effort"]
    for name in WEIGHT_AND_SLUG:
        needed.extend(SCORE_COLUMNS_OF_EVALUATION[name])
        needed.append(f"cost_per_task_{name}_usd")
    return needed


def rows_of_earlier_table(text):
    """Returns the rows of a table of models that this program wrote earlier, as a dictionary from (model, effort) to a dictionary from column to text. Raises ValueError when the table has no header, lacks a column that the comparison needs, has a line with another number of fields than its header, or lists one (model, effort) twice. Pure function."""
    lines = [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if not lines:
        raise ValueError("the earlier table has no header")
    header = lines[0].split("\t")
    missing = [column for column in columns_needed_from_earlier_table() if column not in header]
    if missing:
        raise ValueError(f"the earlier table lacks columns needed for the comparison\t{', '.join(missing)}")
    rows = {}
    for number, line in enumerate(lines[1:], start=2):
        fields = line.split("\t")
        if len(fields) != len(header):
            raise ValueError(f"a line of the earlier table has another number of fields than its header\tline {number}\tfields {len(fields)}\theader {len(header)}")
        row = dict(zip(header, fields))
        key = (row["model"], row["effort"])
        if key in rows:
            raise ValueError(f"the earlier table lists one row twice\t{key[0]}\t{key[1]}")
        rows[key] = row
    return rows


def with_costs_from_earlier_table(shown, earlier_rows):
    """Returns a copy of one table row in which each empty cost per task is copied from the same row (model, effort) of the earlier table when all score columns of that evaluation are non-empty and the same text in both, with the columns cost_source_<evaluation> appended after all others. Pure function."""
    result = dict(shown)
    earlier = earlier_rows.get((str(shown["model"]), str(shown["effort"])))
    for name in WEIGHT_AND_SLUG:
        cost_column = f"cost_per_task_{name}_usd"
        if str(shown[cost_column]) != "":
            result[f"cost_source_{name}"] = SOURCE_PAGE
            continue
        same_scores = earlier is not None and all(str(shown[column]) != "" and str(shown[column]) == earlier[column] for column in SCORE_COLUMNS_OF_EVALUATION[name])
        if same_scores and earlier[cost_column] != "":
            result[cost_column] = earlier[cost_column]
            result[f"cost_source_{name}"] = SOURCE_EARLIER_TABLE
        else:
            result[f"cost_source_{name}"] = ""
    return result


def rows_not_beaten(rows, score_column, cost_column):
    """Returns the rows for which no other row has a score at least as high and a cost at least as low with one of the two strictly better. Rows without both numbers are left out. Pure function."""
    usable = [(float(row[score_column]), float(row[cost_column]), row) for row in rows if row.get(score_column) not in ("", None) and row.get(cost_column) not in ("", None)]
    kept = []
    for score, cost, row in usable:
        if not any(other_score >= score and other_cost <= cost and (other_score > score or other_cost < cost) for other_score, other_cost, _ in usable):
            kept.append((cost, score, row))
    return [row for _cost, _score, row in sorted(kept, key=lambda item: (item[0], item[1]))]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Writes one table of the Claude models from Artificial Analysis model pages. Never overwrites.")
    parser.add_argument("--tool-folder", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--costs-from-earlier-table", default=None)
    parser.add_argument("--tasks-of-evaluation", action="append", default=[])
    parser.add_argument("bodies", nargs="+")
    arguments = parser.parse_args(argv)
    output = Path(arguments.output)
    if output.exists():
        print(f"stopped\tthe output file exists\t{output.name}", file=sys.stderr)
        return 2
    try:
        task_counts, tasks_given = task_counts_from_options(arguments.tasks_of_evaluation)
    except ValueError as problem:
        print(f"stopped\t{problem}", file=sys.stderr)
        return 2
    earlier_rows = None
    if arguments.costs_from_earlier_table is not None:
        earlier_path = Path(arguments.costs_from_earlier_table)
        if earlier_path.stat().st_size > MOST_BYTES_OF_EARLIER_TABLE:
            print(f"stopped\tthe earlier table has more than {MOST_BYTES_OF_EARLIER_TABLE} bytes\t{earlier_path.name}", file=sys.stderr)
            return 2
        try:
            earlier_rows = rows_of_earlier_table(earlier_path.read_text(encoding="utf-8"))
        except ValueError as problem:
            print(f"stopped\t{problem}", file=sys.stderr)
            return 2
    specification = importlib.util.spec_from_file_location("aa_embedded_data", Path(arguments.tool_folder) / "aa_embedded_data.py")
    tool = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(tool)

    rows = {}
    other_spellings = set()
    for body in arguments.bodies:
        body_path = Path(body)
        if body_path.stat().st_size > tool.MOST_BYTES_READ:
            print(f"stopped\tthe body has more than {tool.MOST_BYTES_READ} bytes\t{body}", file=sys.stderr)
            return 2
        joined = tool.joined_text_of_page(body_path.read_text(encoding="utf-8", errors="replace"))
        for name, _start, models in tool.named_arrays(joined):
            if name != "initialModels":
                continue
            for model in models:
                if tool.value_at_path(model, "creator.name") != "Anthropic":
                    continue
                try:
                    row = row_of_model(model, tool.value_at_path, task_counts)
                except ValueError as problem:
                    print(f"stopped\t{problem}", file=sys.stderr)
                    return 3
                other_spellings.update(row["_other_spellings"])
                key = (row["model"], row["effort"])
                shown = {column: value for column, value in row.items() if not column.startswith("_")}
                if key in rows and rows[key][1] != shown:
                    print(f"stopped\ttwo pages give different numbers for {key}", file=sys.stderr)
                    return 3
                if not sum_check_passes(row["_sum_of_weighted_costs"], row["_total_cost_per_task"]):
                    print(f"stopped\tthe weighted costs that the page lists for {key} ({row['_count_of_weighted_costs']} of them) do not add up to the total cost per task", file=sys.stderr)
                    return 3
                rows[key] = (row, shown)
            break
    ordered = [shown for _key, (_row, shown) in sorted(rows.items(), key=lambda item: (MODEL_ORDER.get(item[0][0], 9), EFFORT_ORDER.get(item[0][1], 9)))]
    if not ordered:
        print("stopped\tno Claude model was found", file=sys.stderr)
        return 3
    if earlier_rows is not None:
        ordered = [with_costs_from_earlier_table(shown, earlier_rows) for shown in ordered]
    columns = list(ordered[0].keys())
    with open(output, "x", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(columns) + "\n")
        for shown in ordered:
            handle.write("\t".join(str(shown[column]) for column in columns) + "\n")
    print(f"rows_written\t{len(ordered)}\tcolumns\t{len(columns)}")
    evaluation_order = list(SCORE_FIELD_AND_TASKS)
    for evaluation, spelling in sorted(other_spellings, key=lambda item: (evaluation_order.index(item[0]), item[1])):
        print(f"score_field_read_under_other_spelling\t{evaluation}\t{spelling}")
    for name, number in tasks_given:
        print(f"tasks_of_evaluation\t{name}\t{number}")
    if earlier_rows is not None:
        print(f"costs_from_earlier_table\t{Path(arguments.costs_from_earlier_table).name}")
        for name in WEIGHT_AND_SLUG:
            sources = [shown[f"cost_source_{name}"] for shown in ordered]
            print(f"cost_source\t{name}\t{SOURCE_PAGE}\t{sources.count(SOURCE_PAGE)}\t{SOURCE_EARLIER_TABLE}\t{sources.count(SOURCE_EARLIER_TABLE)}\tempty\t{sources.count('')}")
    pairs = [("intelligence_index", "index_cost_per_task_usd"), ("terminal_bench_4_1", "cost_per_task_terminal_bench_4_1_usd"), ("frontiercode_2_0", "cost_per_task_frontiercode_2_0_usd"), ("terminal_bench_science", "cost_per_task_terminal_bench_science_usd"), ("critpt_v2_hard", "cost_per_task_critpt_v2_hard_usd"), ("hle_diamond", "cost_per_task_hle_diamond_usd"), ("gdp_pdf", "cost_per_task_gdp_pdf_usd"), ("automationbench", "cost_per_task_automationbench_usd"), ("omniscience_accuracy", "cost_per_task_omniscience_usd"), ("omniscience_net", "cost_per_task_omniscience_usd"), ("briefcase_elo", "cost_per_task_briefcase_usd")]
    for score_column, cost_column in pairs:
        kept = rows_not_beaten(ordered, score_column, cost_column)
        print(f"not_beaten\t{score_column}\tby {cost_column}\t" + " | ".join(f"{row['model'].replace('Claude ', '')} {row['effort']}: {row[score_column]} at {row[cost_column]}" for row in kept))
    return 0


if __name__ == "__main__":
    sys.exit(main())

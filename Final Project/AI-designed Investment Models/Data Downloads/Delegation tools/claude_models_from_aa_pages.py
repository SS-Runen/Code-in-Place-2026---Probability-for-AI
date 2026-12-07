"""Builds one table of the Claude models, at every effort level that the Artificial Analysis model pages carry, from the data embedded in those pages.

Written by the AI (Claude Fable 5.2) on 2026-12-07 for its side task on delegating work to agents and scripts. Every number in the table is read from the pages as fetched; the program computes only what the header of each computed column says.

Usage:

    python -I -B claude_models_from_aa_pages.py --tool-folder "<folder that holds aa_embedded_data.py>" --output "<table.tsv>" "<body of a model page>" ["<body>" ...]

It refuses to write when the output file exists. It prints the number of rows and, for each score column, the rows that no other row beats on both score and cost (see the column list below).

Columns read from the page: model, effort, default_effort (the effort that the page gives as the release's default), release_date, intelligence_index, the scores of the nine evaluations of the Intelligence Index v5.0.2 as the page names them, omniscience_net (the page's field "omniscience"), prices in US dollars per 1,000,000 tokens, context_window_tokens, index_cost_per_task_usd (the page's "intelligenceIndexCostPerTask.cost.total"), index_cost_total_usd, index_output_tokens_per_task, index_seconds_per_task.

Columns computed here:
- cost_per_task_<evaluation>_usd = the page's "weightedCostPerTask" of that evaluation divided by the evaluation's weight in the Intelligence Index v5.0.2 (the weights are those of the methodology page fetched on 2026-12-07; AA-Omniscience has 15%). The page does not say how "weightedCostPerTask" is formed; that it is weight times cost per task is this program's reading, supported by one fact: for each model the nine values add up to the page's total cost per task. The program checks that sum and stops when it differs by more than 0.01.
- half_width_95_at_most_<evaluation> = 1.96 * sqrt(p * (1 - p) / n), with p the score and n the number of tasks or questions of the evaluation. For a score that is a mean over tasks of values between 0 and 1 this is the largest value the half-width of a 95% interval can take when tasks are a random sample of n; repeats of a task make it smaller, never larger. It says nothing about paired comparisons of two models on the same tasks, which can resolve smaller differences.

Memory: each body is at most 40,000,000 bytes (the tool refuses larger ones); the table has one row per model and effort.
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


def rounded(value, digits):
    """Returns the number rounded for the table, or "" when the page has no number. Pure function."""
    return "" if not isinstance(value, (int, float)) or isinstance(value, bool) else f"{value:.{digits}f}"


def half_width_at_most(score, tasks):
    """Returns 1.96 * sqrt(p(1-p)/n), or None when the score is no number between 0 and 1. Pure function."""
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not 0 <= score <= 1:
        return None
    return 1.96 * math.sqrt(score * (1 - score) / tasks)


def row_of_model(model, at):
    """Returns the table row (a dictionary) of one embedded model object. `at` is the function value_at_path of the tool. Pure function."""
    row = {"model": at(model, "release.name"), "effort": at(model, "effort.label"), "default_effort": at(model, "release.defaultEffort.label"), "release_date": at(model, "releaseDate"), "intelligence_index": rounded(model.get("intelligenceIndex"), 2)}
    for name, (field, _tasks) in SCORE_FIELD_AND_TASKS.items():
        row[name] = rounded(model.get(field), 3)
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
    weighted = {item.get("slug"): item.get("weightedCostPerTask") for item in (at(model, "intelligenceIndexCostPerTask.evaluations") or []) if isinstance(item, dict)}
    numbers = [value for value in weighted.values() if isinstance(value, (int, float))]
    row["_sum_of_weighted_costs"] = sum(numbers) if len(numbers) == len(WEIGHT_AND_SLUG) else None
    row["_total_cost_per_task"] = total
    for name, (weight, slug) in WEIGHT_AND_SLUG.items():
        value = weighted.get(slug)
        row[f"cost_per_task_{name}_usd"] = rounded(value / weight, 3) if isinstance(value, (int, float)) else ""
    for name, (field, tasks) in SCORE_FIELD_AND_TASKS.items():
        row[f"half_width_95_at_most_{name}"] = rounded(half_width_at_most(model.get(field), tasks), 3)
    return row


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
    parser.add_argument("bodies", nargs="+")
    arguments = parser.parse_args(argv)
    output = Path(arguments.output)
    if output.exists():
        print(f"stopped\tthe output file exists\t{output.name}", file=sys.stderr)
        return 2
    specification = importlib.util.spec_from_file_location("aa_embedded_data", Path(arguments.tool_folder) / "aa_embedded_data.py")
    tool = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(tool)

    rows = {}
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
                row = row_of_model(model, tool.value_at_path)
                key = (row["model"], row["effort"])
                shown = {column: value for column, value in row.items() if not column.startswith("_")}
                if key in rows and rows[key][1] != shown:
                    print(f"stopped\ttwo pages give different numbers for {key}", file=sys.stderr)
                    return 3
                if row["_sum_of_weighted_costs"] is None or abs(row["_sum_of_weighted_costs"] - row["_total_cost_per_task"]) > 0.01:
                    print(f"stopped\tthe nine weighted costs of {key} do not add up to the total cost per task", file=sys.stderr)
                    return 3
                rows[key] = (row, shown)
            break
    ordered = [shown for _key, (_row, shown) in sorted(rows.items(), key=lambda item: (MODEL_ORDER.get(item[0][0], 9), EFFORT_ORDER.get(item[0][1], 9)))]
    if not ordered:
        print("stopped\tno Claude model was found", file=sys.stderr)
        return 3
    columns = list(ordered[0].keys())
    with open(output, "x", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(columns) + "\n")
        for shown in ordered:
            handle.write("\t".join(str(shown[column]) for column in columns) + "\n")
    print(f"rows_written\t{len(ordered)}\tcolumns\t{len(columns)}")
    pairs = [("intelligence_index", "index_cost_per_task_usd"), ("terminal_bench_4_1", "cost_per_task_terminal_bench_4_1_usd"), ("frontiercode_2_0", "cost_per_task_frontiercode_2_0_usd"), ("terminal_bench_science", "cost_per_task_terminal_bench_science_usd"), ("critpt_v2_hard", "cost_per_task_critpt_v2_hard_usd"), ("hle_diamond", "cost_per_task_hle_diamond_usd"), ("gdp_pdf", "cost_per_task_gdp_pdf_usd"), ("automationbench", "cost_per_task_automationbench_usd"), ("omniscience_accuracy", "cost_per_task_omniscience_usd"), ("omniscience_net", "cost_per_task_omniscience_usd"), ("briefcase_elo", "cost_per_task_briefcase_usd")]
    for score_column, cost_column in pairs:
        kept = rows_not_beaten(ordered, score_column, cost_column)
        print(f"not_beaten\t{score_column}\tby {cost_column}\t" + " | ".join(f"{row['model'].replace('Claude ', '')} {row['effort']}: {row[score_column]} at {row[cost_column]}" for row in kept))
    return 0


if __name__ == "__main__":
    sys.exit(main())

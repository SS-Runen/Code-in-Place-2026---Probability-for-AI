"""Compares the helper definition files of Claude Code (the files `.claude/agents/*.md`; Claude Code calls a helper a subagent) with the rows that `rows_equal_to_best.py` chooses for the kinds of work. It is run after the table of models was fetched anew, after the kinds file changed, or after the student changed a parameter of the rule, so that no helper file keeps a model or an effort that the rule no longer chooses.

Written by the AI (Claude Fable 5.2) on 2026-12-07 at the student's order (entry 15 of the log `Log of analysis and data processing decisions, begun 2026-12-07.md`, two folders up). The argument `--other-evaluations` was added by the helper agent `program-writer` (Claude Fable 5.2 at effort high) on 2026-12-07 from a brief of the main conversation.

What is compared. For every line of the kinds file whose helper is not "none", the program computes the chosen row with the functions of `rows_equal_to_best.py` (the file beside this one): step 1 keeps the rows whose score is treated as equal to the best score, step 2 takes the cheapest of them. The chosen row is the cheapest equal row; when that row is at the edge of the range (its distance to the limit is smaller than the rounding of its score, so a further decimal could decide), the chosen row is the cheapest equal row that is not at the edge (AI's choice, as in the rule file). The helper file must then hold `effort:` with the row's effort and `model:` with the model's identifier.

A kind of work may be judged by an evaluation that comes from a table beside the table of models (`--other-evaluations`; the table's columns and what holds for such an evaluation are described in the docstring of `rows_equal_to_best.py`, whose function reads it). Such an evaluation lists only some rows of the table of models and may give no cost for a row. When two or more rows are equal to the best and one of them has no cost, step 2 is not decided, and for a kind that has a helper this program stops with exit code 2: it names no expected row then. A kind whose helper is "none" or empty is skipped before its evaluation is looked up, so its evaluation may be undecided, or unknown, without stopping the program.

The identifier is built from the model's name in the table (AI's assumption): "Claude Fable 5.2" gives `claude-fable-5-2`, that is lower case with every space and every point replaced by a hyphen. A name of another form stops the program. A helper file that names only a family word (for example `opus`) counts as differing, because a family word does not fix the version.

The helper files are read with the function `definitions_in_folder` of the hooks program (`.claude/hooks/delegation_hooks.py`), so that this check and the hook that refuses a call read a helper file in the same way.

Usage (tested with Python 3.10 and 3.14):

    python -I -B check_helper_files.py --table "<table of models.tsv>" --elo-intervals "<table of Elo intervals.tsv>" --kinds "<kinds of work.tsv>" --agents-folder "<.claude/agents>" --hooks-program "<.claude/hooks/delegation_hooks.py>" [--other-evaluations "<table of other evaluations.tsv>"] [--level 0.5] [--spread tasks|attempts] [--around best|difference]

Printed lines are a label, then data, separated by tabs:

    settings                    level, spread, around
    helper                      the helper's name, the kind of work, the chosen row, the model and effort expected, the model and effort of the file, "agrees yes" or "agrees no", the file
    helper_file_without_kind    a helper file in the folder that no line of the kinds file names (it is not compared)
    helpers_compared            how many helpers were compared and how many agree

Exit codes: 0 every helper of the kinds file agrees; 1 at least one differs, has no definition file, or is declared by two files; 2 stopped (a file is missing or has other columns than expected, an unknown evaluation, a line of the table of other evaluations that cannot be used, step 2 of the rule not decided for a kind that has a helper, a model name of another form).

Memory: the tables are read whole and refused above 1,000 rows by `rows_equal_to_best.py`; the hooks program reads at most 500 helper files, each in its first 50,000 bytes.
"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path

MODEL_NAME_PATTERN = re.compile(r"Claude [A-Za-z]+ [0-9]+(\.[0-9]+)*")


class Stopped(Exception):
    """Raised with the reason when the input cannot be used."""


def module_of_file(path, name):
    """Loads a Python file as a module and returns it."""
    file_path = Path(path)
    if not file_path.is_file():
        raise Stopped(f"the program is no file: {path}")
    specification = importlib.util.spec_from_file_location(name, file_path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def model_identifier_of_name(name):
    """Returns the identifier under which a helper file names a model of the table: "Claude Fable 5.2" gives "claude-fable-5-2". The whole name must have the form, so a name with a line break at its end stops too. Pure function."""
    if not MODEL_NAME_PATTERN.fullmatch(name):
        raise Stopped(f"the model name has another form than \"Claude <word> <number>\": {name!r}")
    return name.lower().replace(" ", "-").replace(".", "-")


def chosen_row_of_kind(tool, rows, evaluations_text, level, spread, around, elo_intervals, other_evaluations=None):
    """Returns the key (model name, effort) of the row that the rule chooses for one kind of work: the cheapest equal row, or the cheapest equal row not at the edge when the cheapest one is at the edge. `tool` is the module rows_equal_to_best. `other_evaluations` is what the tool's function other_evaluations_of_rows returns from the table of other evaluations; when it is None or empty the tool's functions are called as they were before that table existed. Pure function."""
    if other_evaluations:
        names = tool.names_of_text(evaluations_text, other_evaluations)
        entries_per_evaluation = [tool.entries_of_evaluation(rows, name, spread, elo_intervals, other_evaluations) for name in names]
    else:
        names = tool.names_of_text(evaluations_text)
        entries_per_evaluation = [tool.entries_of_evaluation(rows, name, spread, elo_intervals) for name in names]
    result = tool.result_of_entries(tool.combined_entries(entries_per_evaluation), level, around)
    chosen = result["cheapest_not_at_the_edge"] if result["cheapest_not_at_the_edge"] is not None else result["cheapest"]
    if chosen is None:
        raise Stopped(f"step 2 of the rule is not decided for the evaluations {evaluations_text}: an equal row has no cost")
    return chosen["row"]


def lines_of_comparison(expected, definitions):
    """Returns the printed lines, the count of helpers compared and the count that agree. `expected` holds one (helper, kind, label of the chosen row, model identifier, effort) per helper of the kinds file; `definitions` is what the hooks program reads from the helper files. Pure function."""
    lines, agreeing = [], 0
    for helper, kind, label, model, effort in expected:
        definition = definitions.get(helper)
        if definition is None:
            found, agrees, file_name = "no definition file", False, ""
        elif definition["ambiguous"]:
            found, agrees, file_name = "two definition files declare this name", False, definition["file"]
        else:
            found = f"file has model {definition['model'] or '(none)'}, effort {definition['effort'] or '(none)'}"
            agrees, file_name = (definition["model"], definition["effort"]) == (model, effort), definition["file"]
        agreeing += agrees
        lines.append(f"helper\t{helper}\tkind: {kind}\tchosen_row {label}\texpected model {model}, effort {effort}\t{found}\tagrees {'yes' if agrees else 'no'}\t{file_name}")
    named = {helper for helper, _kind, _label, _model, _effort in expected}
    for name in sorted(definitions):
        if name not in named:
            lines.append(f"helper_file_without_kind\t{name}\t{definitions[name]['file']}")
    lines.append(f"helpers_compared\t{len(expected)}\tagreeing\t{agreeing}")
    return lines, len(expected), agreeing


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compares the helper definition files with the rows that the rule chooses.")
    parser.add_argument("--table", required=True)
    parser.add_argument("--elo-intervals")
    parser.add_argument("--kinds", required=True)
    parser.add_argument("--agents-folder", required=True)
    parser.add_argument("--hooks-program", required=True)
    parser.add_argument("--other-evaluations")
    parser.add_argument("--level", type=float, default=0.5)
    parser.add_argument("--spread", choices=("tasks", "attempts"), default="tasks")
    parser.add_argument("--around", choices=("best", "difference"), default="best")
    arguments = parser.parse_args(argv)
    try:
        tool = module_of_file(Path(__file__).resolve().with_name("rows_equal_to_best.py"), "rows_equal_to_best")
        hooks = module_of_file(arguments.hooks_program, "delegation_hooks")
        try:
            rows = tool.table_rows(arguments.table, ("model", "effort"), "the table of models")
            elo_intervals = {} if arguments.elo_intervals is None else tool.elo_intervals_of_rows(tool.table_rows(arguments.elo_intervals, ("model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points"), "the table of Elo intervals"))
            other_evaluations = None if arguments.other_evaluations is None else tool.other_evaluations_of_rows(tool.table_rows(arguments.other_evaluations, tool.COLUMNS_OF_OTHER_EVALUATIONS, "the table of other evaluations"))
            kinds = tool.table_rows(arguments.kinds, ("kind_of_work", "evaluations", "helper"), "the kinds file")
            if not kinds:
                raise Stopped("the kinds file has no rows")
            expected = []
            for kind in kinds:
                helper = (kind["helper"] or "").strip()
                if helper in ("", "none"):
                    continue
                if any(helper == other for other, _kind, _label, _model, _effort in expected):
                    raise Stopped(f"the kinds file names the helper {helper} for two kinds of work")
                row = chosen_row_of_kind(tool, rows, kind["evaluations"], arguments.level, arguments.spread, arguments.around, elo_intervals, other_evaluations)
                expected.append((helper, kind["kind_of_work"], tool.label_of_row(row), model_identifier_of_name(row[0]), row[1]))
        except tool.Stopped as reason:
            raise Stopped(str(reason))
        if not Path(arguments.agents_folder).is_dir():
            raise Stopped(f"the folder of the helper files is no folder: {arguments.agents_folder}")
        lines, compared, agreeing = lines_of_comparison(expected, hooks.definitions_in_folder(arguments.agents_folder))
        print(f"settings\tlevel {arguments.level:g}\tspread {arguments.spread}\taround {arguments.around}")
        for line in lines:
            print(line)
        return 0 if agreeing == compared else 1
    except Stopped as reason:
        print(f"stopped\t{reason}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

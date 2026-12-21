"""Tests of claude_models_from_aa_pages.py.

Written by the helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21, together with the change of that program on the same day.

Run, from any folder:

    python -I -B test_claude_models_from_aa_pages.py

Every page and every earlier table in these tests is SIMULATED: made-up model objects in the form that the program reads from the pages of Artificial Analysis (a JSON array "initialModels" inside text pieces of self.__next_f.push([1,"..."]) calls), and made-up tables in the form that the program writes. No number in them comes from Artificial Analysis. The program's tool aa_embedded_data.py is loaded from the folder "Download tools" beside this folder, as the program itself does it with --tool-folder.

The expected table of the made-up model (GOLDEN_ROW) was calculated by hand before the tests were first run; the calculation stands in the comments beside it. ORIGINAL_COLUMNS is the header of the table that the program wrote before the change of 2026-12-21 (copied from the table of 2026-12-07 in this folder).

The tests write only inside temporary folders that Python creates and removes again.
"""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_FOLDER = HERE.parent / "Download tools"


def module_of(path, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


program = module_of(HERE / "claude_models_from_aa_pages.py", "claude_models_from_aa_pages")

# The header that the program wrote before the change of 2026-12-21 (41 columns), as it stands in "Claude models on the Artificial Analysis pages fetched 2026-12-07.tsv".
ORIGINAL_COLUMNS = ["model", "effort", "default_effort", "release_date", "intelligence_index", "terminal_bench_4_1", "frontiercode_2_0", "terminal_bench_science", "critpt_v2_hard", "hle_diamond", "gdp_pdf", "automationbench", "omniscience_accuracy", "omniscience_hallucination_rate", "omniscience_net", "briefcase_elo", "price_input_usd_per_million_tokens", "price_output_usd_per_million_tokens", "price_cache_hit_usd_per_million_tokens", "context_window_tokens", "index_cost_per_task_usd", "index_cost_total_usd", "index_output_tokens_per_task", "index_seconds_per_task", "cost_per_task_briefcase_usd", "cost_per_task_automationbench_usd", "cost_per_task_gdp_pdf_usd", "cost_per_task_frontiercode_2_0_usd", "cost_per_task_terminal_bench_4_1_usd", "cost_per_task_terminal_bench_science_usd", "cost_per_task_critpt_v2_hard_usd", "cost_per_task_omniscience_usd", "cost_per_task_hle_diamond_usd", "half_width_95_at_most_terminal_bench_4_1", "half_width_95_at_most_frontiercode_2_0", "half_width_95_at_most_terminal_bench_science", "half_width_95_at_most_critpt_v2_hard", "half_width_95_at_most_hle_diamond", "half_width_95_at_most_gdp_pdf", "half_width_95_at_most_automationbench", "half_width_95_at_most_omniscience_accuracy"]
EVALUATIONS = ["briefcase", "automationbench", "gdp_pdf", "frontiercode_2_0", "terminal_bench_4_1", "terminal_bench_science", "critpt_v2_hard", "omniscience", "hle_diamond"]
SOURCE_COLUMNS = [f"cost_source_{name}" for name in EVALUATIONS]

# SIMULATED made-up score fields of a model object, under the spellings of the pages of 2026-12-07.
SIMULATED_SCORES = {"terminalBench41": 0.5, "frontierCode20": 0.4, "terminalBenchScience": 0.3, "critptAgenticHard": 0.6, "hleDiamond": 0.7, "gdpPdfAllPass": 0.2, "automationBenchPartialScore": 0.45, "omniscienceAccuracy": 0.6}
# SIMULATED made-up weighted costs per task (US dollars) of the nine evaluations of the Intelligence Index v5.0.2, by slug: weight times a made-up cost per task, multiplied by hand:
# briefcase 0.15 * 2.0 = 0.3; automationbench 0.05 * 0.4 = 0.02; gdp-pdf 0.05 * 0.6 = 0.03; frontiercode 0.15 * 1.2 = 0.18; terminalbench-4-1 0.10 * 3.0 = 0.3;
# terminal-bench-science 0.15 * 0.8 = 0.12; critpt 0.10 * 0.5 = 0.05; omniscience 0.15 * 0.02 = 0.003; hle-diamond 0.10 * 0.1 = 0.01. Their sum is 1.013.
SIMULATED_WEIGHTED_V502 = {"aa-briefcase": 0.3, "automationbench-aa": 0.02, "gdp-pdf": 0.03, "frontiercode-2-0": 0.18, "terminalbench-4-1": 0.3, "terminal-bench-science": 0.12, "critpt-v2-hard": 0.05, "omniscience": 0.003, "hle-diamond": 0.01}
# SIMULATED: the same with critpt-v2-hard replaced by a made-up frontierphysics value of 0.07 (sum 1.033), as on a page of the Intelligence Index v5.1.
SIMULATED_WEIGHTED_V51 = {**{slug: value for slug, value in SIMULATED_WEIGHTED_V502.items() if slug != "critpt-v2-hard"}, "frontierphysics": 0.07}

# The row that the program must write for simulated_model() with the default arguments, calculated by hand:
# scores rounded to 3 decimals; intelligence index 50.0 and omniscience net 40.0 to 2; Elo 1500.0 to 1; prices to 2; total 1.013 to 3; the other index numbers to 0.
# costs per task = weighted cost / weight: 0.3/0.15 = 2.000, 0.02/0.05 = 0.400, 0.03/0.05 = 0.600, 0.18/0.15 = 1.200, 0.3/0.10 = 3.000, 0.12/0.15 = 0.800, 0.05/0.10 = 0.500, 0.003/0.15 = 0.020, 0.01/0.10 = 0.100.
# half-widths 1.96 * sqrt(p (1 - p) / n): Terminal-Bench 4.1 p 0.5 n 66: sqrt(0.0037879) = 0.061546, * 1.96 = 0.1206; FrontierCode p 0.4 n 132: sqrt(0.0018182) = 0.042640, 0.0836;
# Terminal-Bench-Science p 0.3 n 70: sqrt(0.003) = 0.054772, 0.1074; CritPt p 0.6 n 40: sqrt(0.006) = 0.077460, 0.1518; HLE-Diamond p 0.7 n 1000: sqrt(0.00021) = 0.014491, 0.0284;
# GDP.pdf p 0.2 n 100: 0.04 * 1.96 = 0.0784; AutomationBench p 0.45 n 657: sqrt(0.00037671) = 0.019409, 0.0380; Omniscience accuracy p 0.6 n 3000: sqrt(0.00008) = 0.0089443, 0.0175.
GOLDEN_ROW = dict(zip(ORIGINAL_COLUMNS, ["Claude Made-up 1.0", "high", "high", "2099-01-01", "50.00", "0.500", "0.400", "0.300", "0.600", "0.700", "0.200", "0.450", "0.600", "0.500", "40.00", "1500.0", "1.00", "5.00", "0.10", "200000", "1.013", "1000", "12345", "600", "2.000", "0.400", "0.600", "1.200", "3.000", "0.800", "0.500", "0.020", "0.100", "0.121", "0.084", "0.107", "0.152", "0.028", "0.078", "0.038", "0.018"]))
LABELS_AND_FIELD_COUNTS = {"rows_written": 4, "score_field_read_under_other_spelling": 3, "costs_from_earlier_table": 2, "cost_source": 8, "not_beaten": 4}


def simulated_model(name="Claude Made-up 1.0", effort="high", scores=None, without=(), extra=None, weighted=None, total=None, hallucination_rate=0.5):
    """Returns a SIMULATED model object. `without` removes score fields, `extra` adds fields (for example other spellings), `weighted` replaces the cost breakdown, `total` the total cost per task (default: the sum of the breakdown)."""
    fields = dict(SIMULATED_SCORES if scores is None else scores)
    for field in without:
        fields.pop(field, None)
    fields.update(extra or {})
    weighted = dict(SIMULATED_WEIGHTED_V502 if weighted is None else weighted)
    if total is None:
        total = 1.013 if weighted == SIMULATED_WEIGHTED_V502 else sum(value for value in weighted.values() if isinstance(value, (int, float)))
    return {"creator": {"name": "Anthropic"}, "release": {"name": name, "defaultEffort": {"label": "high"}}, "effort": {"label": effort}, "releaseDate": "2099-01-01", "intelligenceIndex": 50.0, **fields, "omniscienceHallucinationRate": hallucination_rate, "omniscience": 40.0, "briefcaseBreakdown": {"overall": {"elo": 1500.0}}, "price1mInputTokens": 1.0, "price1mOutputTokens": 5.0, "cacheHitPrice": 0.1, "contextWindowTokens": 200000, "intelligenceIndexCostPerTask": {"cost": {"total": total}, "evaluations": [{"slug": slug, "weightedCostPerTask": value} for slug, value in weighted.items()]}, "intelligenceIndexCost": {"total": 1000.0}, "intelligenceIndexOutputTokensPerTask": {"output": 12345.0}, "intelligenceIndexTimePerTask": 600.0}


def page_body(models):
    """Returns a SIMULATED page body: the JSON text, written without spaces as on the real pages, split into two self.__next_f.push pieces, with one model of another maker that the program must skip."""
    others = [{"creator": {"name": "Made-up Maker"}, "release": {"name": "Other 1"}, "effort": {"label": "high"}}]
    joined = json.dumps({"props": {"initialModels": models + others, "otherArray": [{"x": 1}]}}, separators=(",", ":"))
    half = len(joined) // 2
    return "<html><body>" + "".join(f"<script>self.__next_f.push([1,{json.dumps(piece)}])</script>" for piece in (joined[:half], joined[half:])) + "</body></html>"


def table_text(rows, columns=ORIGINAL_COLUMNS):
    """Returns a SIMULATED table in the form that the program writes."""
    return "\t".join(columns) + "\n" + "".join("\t".join(row[column] for column in columns) + "\n" for row in rows)


def golden(**changes):
    """Returns a copy of GOLDEN_ROW with some cells changed."""
    return {**GOLDEN_ROW, **changes}


def read_table(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    assert lines[-1] == ""
    header = lines[0].split("\t")
    return header, [dict(zip(header, line.split("\t"))) for line in lines[1:-1]]


class Case(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.folder = Path(self.temporary.name)
        self.pages = 0

    def tearDown(self):
        self.temporary.cleanup()

    def page(self, models):
        self.pages += 1
        path = self.folder / f"page {self.pages}" / "body"
        path.parent.mkdir()
        path.write_text(page_body(models), encoding="utf-8")
        return str(path)

    def earlier(self, rows, columns=ORIGINAL_COLUMNS, name="earlier table of models.tsv", text=None):
        path = self.folder / name
        path.write_text(table_text(rows, columns) if text is None else text, encoding="utf-8")
        return str(path)

    def run_program(self, bodies, output="table.tsv", earlier=None, extra=()):
        arguments = ["--tool-folder", str(TOOL_FOLDER), "--output", str(self.folder / output)]
        if earlier is not None:
            arguments += ["--costs-from-earlier-table", earlier]
        arguments += list(extra)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = program.main(arguments + list(bodies))
        return code, out.getvalue(), err.getvalue()

    def assert_refused(self, code, out, err, output="table.tsv", expected_code=None, words=()):
        self.assertNotEqual(code, 0)
        if expected_code is not None:
            self.assertEqual(code, expected_code)
        self.assertFalse((self.folder / output).exists(), "a refusal must write no table")
        self.assertEqual(out, "")
        lines = err.splitlines()
        self.assertEqual(len(lines), 1, err)
        self.assertTrue(lines[0].startswith("stopped\t"), lines[0])
        for word in words:
            self.assertIn(word, lines[0])


class WithoutTheOption(Case):
    def test_table_of_one_made_up_model_is_the_hand_calculated_one(self):
        code, out, err = self.run_program([self.page([simulated_model()])])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual((self.folder / "table.tsv").read_text(encoding="utf-8"), table_text([GOLDEN_ROW]))
        self.assertEqual(out.splitlines()[0], "rows_written\t1\tcolumns\t41")

    def test_header_is_the_original_one_and_has_no_source_columns(self):
        code, _out, _err = self.run_program([self.page([simulated_model(), simulated_model(effort="low")])])
        header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual(header, ORIGINAL_COLUMNS)
        self.assertEqual([row["effort"] for row in rows], ["high", "low"])


class ScoreFields(Case):
    def test_exact_name(self):
        code, out, _err = self.run_program([self.page([simulated_model()])])
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual((rows[0]["frontiercode_2_0"], rows[0]["automationbench"]), ("0.400", "0.450"))
        self.assertEqual((rows[0]["half_width_95_at_most_frontiercode_2_0"], rows[0]["half_width_95_at_most_automationbench"]), ("0.084", "0.038"))
        self.assertNotIn("score_field_read_under_other_spelling", out)

    def test_other_letter_case(self):
        other = {"frontiercode20": 0.4, "automationbenchPartialScore": 0.45}
        models = [simulated_model(without=("frontierCode20", "automationBenchPartialScore"), extra=other), simulated_model(effort="low", without=("frontierCode20", "automationBenchPartialScore"), extra=other)]
        code, out, err = self.run_program([self.page(models)])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual((self.folder / "table.tsv").read_text(encoding="utf-8"), table_text([GOLDEN_ROW, golden(effort="low")]))
        spelling_lines = [line for line in out.splitlines() if line.startswith("score_field_read_under_other_spelling")]
        self.assertEqual(spelling_lines, ["score_field_read_under_other_spelling\tfrontiercode_2_0\tfrontiercode20", "score_field_read_under_other_spelling\tautomationbench\tautomationbenchPartialScore"])

    def test_two_spellings_refused_and_nothing_written(self):
        code, out, err = self.run_program([self.page([simulated_model(extra={"frontiercode20": 0.4})])])
        self.assert_refused(code, out, err, expected_code=3, words=("frontierCode20",))

    def test_two_other_spellings_without_the_exact_one_refused(self):
        model = simulated_model(without=("frontierCode20",), extra={"frontiercode20": 0.4, "FRONTIERCODE20": 0.4})
        code, out, err = self.run_program([self.page([simulated_model(effort="low"), model])])
        self.assert_refused(code, out, err, expected_code=3, words=("frontierCode20",))

    def test_missing_field_gives_an_empty_cell(self):
        code, out, err = self.run_program([self.page([simulated_model(without=("frontierCode20",))])])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual((self.folder / "table.tsv").read_text(encoding="utf-8"), table_text([golden(frontiercode_2_0="", half_width_95_at_most_frontiercode_2_0="")]))
        self.assertNotIn("score_field_read_under_other_spelling", out)


class SumCheck(Case):
    def test_another_set_of_ten_evaluations_passes(self):
        weighted = {**SIMULATED_WEIGHTED_V51, "made-up-eleventh": 0.004}
        code, _out, err = self.run_program([self.page([simulated_model(weighted=weighted)])])
        self.assertEqual((code, err), (0, ""))
        header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(header, ORIGINAL_COLUMNS)
        self.assertEqual(rows[0]["cost_per_task_critpt_v2_hard_usd"], "")
        self.assertEqual(rows[0]["cost_per_task_briefcase_usd"], "2.000")
        # 1.013 - 0.05 + 0.07 + 0.004 = 1.037
        self.assertEqual(rows[0]["index_cost_per_task_usd"], "1.037")

    def test_three_evaluations_pass(self):
        weighted = {"aa-briefcase": 0.3, "omniscience": 0.003, "made-up-other": 0.2}
        code, _out, err = self.run_program([self.page([simulated_model(weighted=weighted)])])
        self.assertEqual((code, err), (0, ""))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual([rows[0][f"cost_per_task_{name}_usd"] for name in EVALUATIONS], ["2.000", "", "", "", "", "", "", "0.020", ""])

    def test_sum_that_differs_from_the_total_stops(self):
        weighted = {**SIMULATED_WEIGHTED_V51, "made-up-eleventh": 0.004}
        code, out, err = self.run_program([self.page([simulated_model(weighted=weighted, total=1.037 + 0.02)])])
        self.assert_refused(code, out, err, expected_code=3, words=("do not add up to the total cost per task", "(10 of them)"))

    def test_difference_within_0_01_passes(self):
        code, _out, err = self.run_program([self.page([simulated_model(weighted=SIMULATED_WEIGHTED_V51, total=1.033 + 0.009)])])
        self.assertEqual((code, err), (0, ""))

    def test_listed_value_that_is_no_number_stops(self):
        weighted = {**SIMULATED_WEIGHTED_V51, "made-up-eleventh": None}
        code, out, err = self.run_program([self.page([simulated_model(weighted=weighted, total=1.033)])])
        self.assert_refused(code, out, err, expected_code=3, words=("do not add up",))

    def test_empty_list_stops(self):
        code, out, err = self.run_program([self.page([simulated_model(weighted={}, total=0.0)])])
        self.assert_refused(code, out, err, expected_code=3, words=("do not add up",))


class CostsFromEarlierTable(Case):
    def new_page(self, **arguments):
        """A page in the form of 2026-12-21: CritPt is not in the cost breakdown, FrontierPhysics is."""
        return self.page([simulated_model(weighted=SIMULATED_WEIGHTED_V51, **arguments)])

    def test_cost_carried_when_the_scores_are_equal(self):
        code, _out, err = self.run_program([self.new_page()], earlier=self.earlier([GOLDEN_ROW]))
        self.assertEqual((code, err), (0, ""))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual((rows[0]["cost_per_task_critpt_v2_hard_usd"], rows[0]["cost_source_critpt_v2_hard"]), ("0.500", "earlier table"))

    def test_cost_not_carried_when_the_scores_differ(self):
        code, _out, _err = self.run_program([self.new_page(scores={**SIMULATED_SCORES, "critptAgenticHard": 0.61})], earlier=self.earlier([GOLDEN_ROW]))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual((rows[0]["critpt_v2_hard"], rows[0]["cost_per_task_critpt_v2_hard_usd"], rows[0]["cost_source_critpt_v2_hard"]), ("0.610", "", ""))

    def test_cost_not_carried_when_the_row_is_missing_from_the_earlier_table(self):
        code, _out, _err = self.run_program([self.new_page(effort="medium")], earlier=self.earlier([GOLDEN_ROW, golden(model="Claude Made-up 2.0", effort="medium")]))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual((rows[0]["cost_per_task_critpt_v2_hard_usd"], rows[0]["cost_source_critpt_v2_hard"]), ("", ""))

    def test_source_columns(self):
        code, _out, _err = self.run_program([self.new_page(), self.page([simulated_model(effort="low")])], earlier=self.earlier([GOLDEN_ROW]))
        header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual(header, ORIGINAL_COLUMNS + SOURCE_COLUMNS)
        self.assertEqual([row[column] for row in rows for column in SOURCE_COLUMNS], ["page"] * 6 + ["earlier table", "page", "page"] + ["page"] * 9)
        self.assertEqual({column: rows[0][column] for column in ORIGINAL_COLUMNS}, golden(index_cost_per_task_usd="1.033"))

    def test_cost_on_the_page_is_never_replaced(self):
        code, _out, _err = self.run_program([self.page([simulated_model()])], earlier=self.earlier([golden(cost_per_task_critpt_v2_hard_usd="9.999")]))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual((rows[0]["cost_per_task_critpt_v2_hard_usd"], rows[0]["cost_source_critpt_v2_hard"]), ("0.500", "page"))

    def test_two_empty_scores_are_not_equal_scores(self):
        earlier = self.earlier([golden(critpt_v2_hard="", half_width_95_at_most_critpt_v2_hard="")])
        code, _out, _err = self.run_program([self.new_page(without=("critptAgenticHard",))], earlier=earlier)
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual((rows[0]["critpt_v2_hard"], rows[0]["cost_per_task_critpt_v2_hard_usd"], rows[0]["cost_source_critpt_v2_hard"]), ("", "", ""))

    def test_empty_cost_of_the_earlier_table_is_not_carried(self):
        code, _out, _err = self.run_program([self.new_page()], earlier=self.earlier([golden(cost_per_task_critpt_v2_hard_usd="")]))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(code, 0)
        self.assertEqual((rows[0]["cost_per_task_critpt_v2_hard_usd"], rows[0]["cost_source_critpt_v2_hard"]), ("", ""))

    def test_omniscience_needs_all_three_of_its_scores_equal(self):
        weighted = {slug: value for slug, value in SIMULATED_WEIGHTED_V502.items() if slug != "omniscience"}
        for rate, expected in ((0.5, ("0.020", "earlier table")), (0.51, ("", ""))):
            with self.subTest(hallucination_rate=rate):
                output = f"table {rate}.tsv"
                code, _out, _err = self.run_program([self.page([simulated_model(weighted=weighted, hallucination_rate=rate)])], output=output, earlier=self.earlier([GOLDEN_ROW]))
                _header, rows = read_table(self.folder / output)
                self.assertEqual(code, 0)
                self.assertEqual((rows[0]["cost_per_task_omniscience_usd"], rows[0]["cost_source_omniscience"]), expected)

    def test_refused_when_the_earlier_table_lacks_a_column(self):
        for missing in ("critpt_v2_hard", "cost_per_task_critpt_v2_hard_usd", "omniscience_hallucination_rate", "effort"):
            with self.subTest(missing=missing):
                columns = [column for column in ORIGINAL_COLUMNS if column != missing]
                earlier = self.earlier([GOLDEN_ROW], columns=columns, name=f"without {missing}.tsv")
                # The body does not exist: the refusal must come before any page is read.
                code, out, err = self.run_program([str(self.folder / "no such page" / "body")], earlier=earlier)
                self.assert_refused(code, out, err, expected_code=2, words=("lacks columns", missing))

    def test_refused_when_the_earlier_table_lists_a_row_twice(self):
        code, out, err = self.run_program([self.new_page()], earlier=self.earlier([GOLDEN_ROW, GOLDEN_ROW]))
        self.assert_refused(code, out, err, expected_code=2, words=("twice",))

    def test_refused_when_a_line_has_another_number_of_fields(self):
        text = table_text([GOLDEN_ROW]) + "Claude Made-up 1.0\tlow\n"
        code, out, err = self.run_program([self.new_page()], earlier=self.earlier([], text=text))
        self.assert_refused(code, out, err, expected_code=2, words=("number of fields",))

    def test_name_of_the_earlier_table_is_printed_and_in_no_cell(self):
        name = "made-up earlier table 42.tsv"
        code, out, _err = self.run_program([self.new_page()], earlier=self.earlier([GOLDEN_ROW], name=name))
        self.assertEqual(code, 0)
        self.assertIn(f"costs_from_earlier_table\t{name}\n", out)
        self.assertNotIn(str(self.folder), out)
        self.assertNotIn(name, (self.folder / "table.tsv").read_text(encoding="utf-8"))

    def test_count_of_each_source_is_printed(self):
        code, out, _err = self.run_program([self.new_page(), self.new_page(effort="low", scores={**SIMULATED_SCORES, "critptAgenticHard": 0.9})], earlier=self.earlier([GOLDEN_ROW, golden(effort="low")]))
        self.assertEqual(code, 0)
        self.assertIn("cost_source\tcritpt_v2_hard\tpage\t0\tearlier table\t1\tempty\t1\n", out)
        self.assertIn("cost_source\tbriefcase\tpage\t2\tearlier table\t0\tempty\t0\n", out)


class OutputAndPrintedLines(Case):
    def test_refuses_to_overwrite_an_existing_output(self):
        (self.folder / "table.tsv").write_text("kept", encoding="utf-8")
        code, out, err = self.run_program([self.page([simulated_model()])])
        self.assertEqual(code, 2)
        self.assertEqual((self.folder / "table.tsv").read_text(encoding="utf-8"), "kept")
        self.assertEqual((out, err), ("", "stopped\tthe output file exists\ttable.tsv\n"))

    def test_two_pages_that_agree_give_one_row(self):
        code, out, err = self.run_program([self.page([simulated_model()]), self.page([simulated_model()])])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual((self.folder / "table.tsv").read_text(encoding="utf-8"), table_text([GOLDEN_ROW]))

    def test_two_pages_that_disagree_stop(self):
        code, out, err = self.run_program([self.page([simulated_model()]), self.page([simulated_model(scores={**SIMULATED_SCORES, "hleDiamond": 0.71})])])
        self.assert_refused(code, out, err, expected_code=3, words=("two pages give different numbers",))

    def test_printed_lines_are_labels_and_data(self):
        other = {"frontiercode20": 0.4}
        code, out, err = self.run_program([self.page([simulated_model(weighted=SIMULATED_WEIGHTED_V51, without=("frontierCode20",), extra=other), simulated_model(effort="low")])], earlier=self.earlier([GOLDEN_ROW]))
        self.assertEqual((code, err), (0, ""))
        labels = []
        for line in out.splitlines():
            fields = line.split("\t")
            self.assertIn(fields[0], LABELS_AND_FIELD_COUNTS, line)
            self.assertEqual(len(fields), LABELS_AND_FIELD_COUNTS[fields[0]], line)
            labels.append(fields[0])
        self.assertEqual(labels, ["rows_written", "score_field_read_under_other_spelling", "costs_from_earlier_table"] + ["cost_source"] * 9 + ["not_beaten"] * 11)



class TaskCounts(Case):
    """Option --tasks-of-evaluation NAME=N, added on 2026-12-21 by the main conversation (Claude Opus 5.5, effort max)."""

    def test_without_the_option_the_counts_are_those_of_the_list(self):
        counts, given = program.task_counts_from_options([])
        self.assertEqual(counts, {name: tasks for name, (_field, tasks) in program.SCORE_FIELD_AND_TASKS.items()})
        self.assertEqual(given, [])

    def test_count_given_changes_only_that_half_width(self):
        # By hand: AutomationBench p 0.45, n 100: sqrt(0.45 * 0.55 / 100) = sqrt(0.002475) = 0.049749, * 1.96 = 0.0975, written 0.098 (with n 657 it is 0.038, as in GOLDEN_ROW).
        code, out, err = self.run_program([self.page([simulated_model()])], extra=["--tasks-of-evaluation", "automationbench=100"])
        self.assertEqual((code, err), (0, ""))
        header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(header, ORIGINAL_COLUMNS)
        self.assertEqual(rows, [golden(half_width_95_at_most_automationbench="0.098")])
        self.assertIn("tasks_of_evaluation\tautomationbench\t100", out.splitlines())

    def test_two_counts_given_are_printed_in_the_order_given(self):
        # By hand: HLE-Diamond p 0.7, n 500: sqrt(0.21 / 500) = sqrt(0.00042) = 0.020494, * 1.96 = 0.0402, written 0.040.
        code, out, err = self.run_program([self.page([simulated_model()])], extra=["--tasks-of-evaluation", "hle_diamond=500", "--tasks-of-evaluation", "automationbench=100"])
        self.assertEqual((code, err), (0, ""))
        _header, rows = read_table(self.folder / "table.tsv")
        self.assertEqual(rows, [golden(half_width_95_at_most_automationbench="0.098", half_width_95_at_most_hle_diamond="0.040")])
        printed = [line for line in out.splitlines() if line.startswith("tasks_of_evaluation\t")]
        self.assertEqual(printed, ["tasks_of_evaluation\thle_diamond\t500", "tasks_of_evaluation\tautomationbench\t100"])

    def test_refused_texts_write_nothing(self):
        for text, words in [("automationbench", ("needs NAME=N",)), ("nothing=100", ("names no evaluation", "nothing")), ("automationbench=0", ("whole number",)), ("automationbench=-5", ("whole number",)), ("automationbench=1.5", ("whole number",)), ("automationbench=abc", ("whole number",)), ("automationbench=", ("whole number",)), ("automationbench=\uff11\uff10\uff10", ("whole number",))]:
            with self.subTest(text=text):
                code, out, err = self.run_program([self.page([simulated_model()])], extra=["--tasks-of-evaluation", text])
                self.assert_refused(code, out, err, expected_code=2, words=words)

    def test_one_evaluation_named_twice_is_refused(self):
        code, out, err = self.run_program([self.page([simulated_model()])], extra=["--tasks-of-evaluation", "automationbench=100", "--tasks-of-evaluation", "automationbench=100"])
        self.assert_refused(code, out, err, expected_code=2, words=("twice", "automationbench"))


if __name__ == "__main__":
    unittest.main(verbosity=2)

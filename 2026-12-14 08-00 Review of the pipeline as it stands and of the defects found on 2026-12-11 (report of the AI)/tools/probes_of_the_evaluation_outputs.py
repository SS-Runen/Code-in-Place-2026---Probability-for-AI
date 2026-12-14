#!/usr/bin/env python3
"""Probes of the outputs of the pipeline segment `evaluate-value`: reads the evaluation report (JSON), the verdict table (TSV), the frozen Gate 1 parameters (JSON) and the configuration the run was given (JSON), and prints labelled counts and aggregate statistics that can be compared with what a log entry says about the run and with the rules of the plan.

Written by the AI (Claude Fable 5.2, main conversation, effort max) on 2026-12-14 for the review in this folder. It belongs to the AI's review, not to the project's pipeline, and imports nothing from the pipeline.

What it does and does not do
- It reads four files, and a fifth (the evaluation program) only to count lines that hold given words. It writes nothing.
- It prints names of measure families and of strata, counts, and statistics over many companies as the report holds them (gains, spreads, p-values). It prints no price value and no identifier, symbol or name of a company; the report file itself holds none of these in the fields read here.
- It recomputes, from the counts of placebo copies in the report: every p-value as the exact fraction (b + 1) / (N + 1); the Benjamini-Hochberg and the Benjamini-Yekutieli step-up counts with exact fractions; the Kish effective number for equal numbers of rows per company; the multiple of the Monte Carlo standard error by which a pass floor lies below its bar.
- It does not judge whether the method of the evaluation is right.

Run (the files are named by arguments; nothing is searched for):
    python -I -B probes_of_the_evaluation_outputs.py --report R.json --verdicts V.tsv --gate1 G.json --config C.json [--program P.py]

Output: one line per fact, fields separated by tabs, the first field a label. A table starts with a line `columns` that names its fields.
"""

import argparse
import csv
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

LARGEST_INPUT_BYTES = 64 * 1024 * 1024  # an input larger than this is refused, so that memory stays bounded
HASH_CHUNK_BYTES = 1024 * 1024


def sha256_and_size_of_file(path):
    """Returns (hex digest, number of bytes) of a file, read in chunks of fixed size."""
    digest = hashlib.sha256()
    size = 0
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(HASH_CHUNK_BYTES)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def flatten_leaves(value, prefix=""):
    """Returns a dict from the path of every leaf of a nested dict to the leaf. A list counts as a leaf. Pure."""
    if isinstance(value, dict):
        leaves = {}
        for key in sorted(value):
            leaves.update(flatten_leaves(value[key], prefix + "/" + str(key)))
        return leaves
    return {prefix: value}


def find_values_of_key(value, wanted_key):
    """Returns every value stored under the key `wanted_key` anywhere in a nested structure of dicts and lists, in a fixed order. Pure."""
    found = []
    if isinstance(value, dict):
        for key in sorted(value):
            if key == wanted_key:
                found.append(value[key])
            found.extend(find_values_of_key(value[key], wanted_key))
    elif isinstance(value, list):
        for item in value:
            found.extend(find_values_of_key(item, wanted_key))
    return found


def count_string_leaves_containing(value, needle_lowercase):
    """Counts the strings (values and keys) anywhere in a nested structure that contain the given lower-case text. Pure."""
    if isinstance(value, dict):
        return sum((1 if needle_lowercase in str(key).lower() else 0) + count_string_leaves_containing(item, needle_lowercase) for key, item in value.items())
    if isinstance(value, list):
        return sum(count_string_leaves_containing(item, needle_lowercase) for item in value)
    if isinstance(value, str):
        return 1 if needle_lowercase in value.lower() else 0
    return 0


def compare_decision_blocks(frozen_decisions, config_decisions):
    """Compares each block of decisions of a run configuration with the block of the same name in the frozen parameters.

    Returns one dict per block of the configuration, in sorted order: the name; whether the frozen file has it; whether the two are equal; and the sorted paths of leaves that the frozen block has and the configuration's copy lacks, that only the copy has, and that differ. Pure.
    """
    rows = []
    for name in sorted(config_decisions):
        if name not in frozen_decisions:
            rows.append({"block": name, "in_frozen": False, "equal": False, "missing_in_config": [], "only_in_config": sorted(flatten_leaves(config_decisions[name])), "changed": []})
            continue
        frozen_leaves = flatten_leaves(frozen_decisions[name])
        config_leaves = flatten_leaves(config_decisions[name])
        rows.append({
            "block": name,
            "in_frozen": True,
            "equal": frozen_decisions[name] == config_decisions[name],
            "missing_in_config": sorted(set(frozen_leaves) - set(config_leaves)),
            "only_in_config": sorted(set(config_leaves) - set(frozen_leaves)),
            "changed": sorted(path for path in set(frozen_leaves) & set(config_leaves) if frozen_leaves[path] != config_leaves[path]),
        })
    return rows


def kish_effective_number(weights):
    """Kish effective number (sum of weights) squared divided by the sum of squared weights. Returns 0.0 for no weights. Pure."""
    total = math.fsum(weights)
    squares = math.fsum(weight * weight for weight in weights)
    return (total * total / squares) if squares > 0 else 0.0


def stratum_weight_rows(stratum_details):
    """From {stratum: {n_observed, n_side_pool}} returns (rows, total of the pools, companies observed, Kish number if every company had one unit).

    A row is (stratum, n_observed, n_side_pool, weight per company = pool / observed, share of the total weight in percent). Pure.
    """
    total_pool = sum(int(detail["n_side_pool"]) for detail in stratum_details.values())
    rows = []
    weights = []
    for stratum in sorted(stratum_details):
        observed = int(stratum_details[stratum]["n_observed"])
        pool = int(stratum_details[stratum]["n_side_pool"])
        weight = pool / observed if observed > 0 else float("nan")
        rows.append((stratum, observed, pool, weight, 100.0 * pool / total_pool if total_pool else float("nan")))
        weights.extend([weight] * observed)
    return rows, total_pool, len(weights), kish_effective_number(weights)


def p_value_fraction(exceedances, copies):
    """The exact placebo p-value (b + 1) / (N + 1) for b exceedances among N copies. Pure."""
    return Fraction(int(exceedances) + 1, int(copies) + 1)


def step_up_rejections(p_values, level, with_harmonic_divisor):
    """Number of tests that the step-up rule rejects: the largest rank k (p-values sorted ascending) with p_(k) <= k * level / (m * c), where c = 1 for Benjamini-Hochberg and c = 1 + 1/2 + ... + 1/m for Benjamini-Yekutieli. All arithmetic in exact fractions. Pure."""
    ordered = sorted(Fraction(p) for p in p_values)
    count = len(ordered)
    if count == 0:
        return 0
    divisor = sum(Fraction(1, rank) for rank in range(1, count + 1)) if with_harmonic_divisor else Fraction(1)
    largest_passing_rank = 0
    for rank, p_value in enumerate(ordered, start=1):
        if p_value <= Fraction(rank) * Fraction(level) / (count * divisor):
            largest_passing_rank = rank
    return largest_passing_rank


def multiple_of_standard_error_below_bar(bar, floor, draws):
    """Returns k such that floor = bar - k * sqrt(bar * (1 - bar) / draws). Pure."""
    standard_error = math.sqrt(bar * (1.0 - bar) / draws)
    return (bar - floor) / standard_error


def short_stratum(stratum_id):
    """The part of a stratum's name before the first '|' (for example 'S02_rest'), so that lines stay short. Pure."""
    return str(stratum_id).split("|", 1)[0]


def lines_for_cell(cell_key, cell, frozen_thresholds):
    """Builds the output lines (lists of fields) for one cell of the evaluation report. Pure."""
    lines = []
    delta_min = float(cell["delta_min"])
    m_primary = int(cell["m_primary"])
    load = cell.get("load_meta", {})
    lines.append(["cell", cell_key, "tier", cell.get("tier"), "horizon_months", cell.get("horizon_months"), "cutoff_month", cell.get("cutoff_month"), "status", cell.get("status"), "m_primary", m_primary, "n_total_placebo_target", cell.get("n_total_placebo_target")])
    lines.append(["cell_flags", cell_key, "positive_control_passed", cell.get("positive_control_passed"), "formal_verdict_allowed", cell.get("formal_verdict_allowed"), "delta_min", f"{delta_min:.6f}", "delta_min_source", cell.get("delta_min_source")])
    lines.append(["rows_loaded", cell_key, "observed_full_month_rows", load.get("observed_full_month_rows"), "total_in_cutoff_rows", load.get("total_in_cutoff_rows"), "delisted_during_hold_count", load.get("delisted_during_hold_count"), "back_to_back_periods", cell.get("back_to_back_periods")])

    scope = cell.get("ipw_train_scope", {})
    weight_rows, total_pool, observed_companies, kish_equal = stratum_weight_rows(scope.get("stratum_details", {}))
    lines.append(["scope", cell_key, "covered_strata", len(scope.get("covered_strata", [])), "missing_strata", len(scope.get("missing_strata", [])), "observed_companies", observed_companies, "side_pool_of_covered_strata", total_pool, "side_total", scope.get("total_side_entities"), "weight_basis", scope.get("weight_basis")])
    lines.append(["columns", "weight", "cell", "stratum", "n_observed", "n_side_pool", "weight_per_company", "share_of_total_weight_percent"])
    for stratum, observed, pool, weight, share in weight_rows:
        lines.append(["weight", cell_key, short_stratum(stratum), observed, pool, f"{weight:.2f}", f"{share:.2f}"])
    lines.append(["kish_effective_number_if_every_company_had_equal_rows", cell_key, f"{kish_equal:.2f}"])

    positive = cell.get("positive_control", {})
    positive_placebo = positive.get("placebo", {})
    if positive:
        lines.append(["positive_control", cell_key, "n_companies", positive.get("n_companies"), "n_rows", positive.get("n_rows"), "n_eff_kish", f"{float(positive.get('n_eff_kish', float('nan'))):.2f}", "gain", f"{float(positive['gain_deciding_ipw']):+.5f}", "excess_gain", f"{float(positive['excess_gain']):+.5f}", "se_effective", f"{float(positive['se_effective']):.5f}", "exceedances", positive_placebo.get("exceedances_b"), "copies", positive_placebo.get("n_copies_used"), "ten_percent_of_gain", f"{0.1 * float(positive['gain_deciding_ipw']):.6f}", "ten_percent_of_excess_gain", f"{0.1 * float(positive['excess_gain']):.6f}"])
    for name in sorted(cell.get("negative_controls", {})):
        control = cell["negative_controls"][name]
        lines.append(["negative_control", cell_key, name, "n_companies", control.get("n_companies"), "gain", f"{float(control['gain_deciding_ipw']):+.5f}", "excess_gain", f"{float(control['excess_gain']):+.5f}", "p_float", f"{float(control['placebo']['exact_p_float']):.4f}", "company_split_gain", f"{float(control['company_split_gain_ipw']):+.5f}", "time_block_gain", f"{float(control['time_block_gain_ipw']):+.5f}"])

    details = cell.get("primary_family_details", {})
    verdicts = cell.get("verdict_table", {})
    n_eff_min = frozen_thresholds.get("n_eff_min")
    n_min = frozen_thresholds.get("n_min")
    lines.append(["columns", "family", "cell", "family", "level", "n_companies", "n_strata", "n_eff_kish", "validation_mode", "gain", "placebo_centre", "noise_floor_95", "excess_gain", "se_effective", "exceedances", "copies", "p_exact", "p_float", "delta_min_over_se", "upper_90_bound", "centre_plus_delta_min", "verdict_primary", "verdict_diagnostic"])
    p_values = []
    counts = {"gain_negative": 0, "excess_negative": 0, "n_eff_below_min": 0, "companies_below_n_min": 0, "upper_90_above_set_aside_bar": 0, "gain_above_noise_floor": 0}
    largest_ratio = 0.0
    for family in sorted(details):
        detail = details[family]
        placebo = detail.get("placebo", {})
        p_exact = p_value_fraction(placebo["exceedances_b"], placebo["n_copies_used"])
        p_values.append(p_exact)
        gain = float(detail["gain_deciding_ipw"])
        centre = float(placebo["placebo_centre"])
        floor = float(placebo["noise_floor_95"])
        excess = float(detail["excess_gain"])
        spread = float(detail["se_effective"])
        n_eff = float(detail.get("n_eff_kish", float("nan")))
        verdict = verdicts.get(family, {})
        upper = verdict.get("upper_90_bound")
        ratio = delta_min / spread if spread > 0 else float("nan")
        largest_ratio = max(largest_ratio, ratio)
        counts["gain_negative"] += gain < 0
        counts["excess_negative"] += excess < 0
        counts["gain_above_noise_floor"] += gain > floor
        if n_eff_min is not None:
            counts["n_eff_below_min"] += n_eff < float(n_eff_min)
        if n_min is not None:
            counts["companies_below_n_min"] += int(detail["n_companies"]) < int(n_min)
        if upper is not None:
            counts["upper_90_above_set_aside_bar"] += float(upper) > centre + delta_min
        lines.append(["family", cell_key, family, detail.get("level"), detail.get("n_companies"), len(detail.get("covered_strata", [])), f"{n_eff:.2f}", detail.get("deciding_validation_mode"), f"{gain:+.5f}", f"{centre:+.5f}", f"{floor:+.5f}", f"{excess:+.5f}", f"{spread:.5f}", placebo.get("exceedances_b"), placebo.get("n_copies_used"), str(p_exact), f"{float(p_exact):.6f}", f"{ratio:.4f}", "" if upper is None else f"{float(upper):+.5f}", f"{centre + delta_min:+.5f}", verdict.get("verdict_bh_primary"), verdict.get("verdict_by_diagnostic")])
    family_count = len(details)
    lines.append(["families", cell_key, "count", family_count, "frozen_n_eff_min", n_eff_min, "with_n_eff_kish_below_it", counts["n_eff_below_min"], "frozen_n_min", n_min, "with_fewer_companies_than_it", counts["companies_below_n_min"]])
    lines.append(["families_gains", cell_key, "gain_negative", counts["gain_negative"], "excess_gain_negative", counts["excess_negative"], "gain_above_own_noise_floor", counts["gain_above_noise_floor"], "upper_90_bound_above_centre_plus_delta_min", counts["upper_90_above_set_aside_bar"], "largest_delta_min_over_se", f"{largest_ratio:.4f}"])
    level = Fraction(str(cell.get("bh_primary_summary", {}).get("fdr_level_text", "0.10")))
    lines.append(["step_up_recomputed", cell_key, "level", str(level), "tests", len(p_values), "smallest_p", str(min(p_values)) if p_values else "", "benjamini_hochberg_rejected", step_up_rejections(p_values, level, False), "report_says", cell.get("bh_primary_summary", {}).get("n_rejected"), "benjamini_yekutieli_rejected", step_up_rejections(p_values, level, True), "report_says_diagnostic", cell.get("by_diagnostic_summary", {}).get("n_rejected")])
    label_counts = {}
    for family in sorted(verdicts):
        label = verdicts[family].get("verdict_bh_primary")
        label_counts[label] = label_counts.get(label, 0) + 1
    lines.append(["primary_verdict_labels", cell_key] + [field for label in sorted(label_counts, key=str) for field in (label, label_counts[label])])

    alternates = cell.get("alternate_form_details", {})
    if alternates:
        bar = level / m_primary
        lines.append(["columns", "alternate_form", "cell", "family", "n_companies", "gain", "excess_gain", "exceedances", "copies", "p_exact", "p_at_most_level_over_m_primary", "verdict"])
        shown = 0
        shown_with_p_above_bar = 0
        for family in sorted(alternates):
            detail = alternates[family]
            placebo = detail.get("placebo", {})
            p_exact = p_value_fraction(placebo["exceedances_b"], placebo["n_copies_used"])
            label = verdicts.get(family, {}).get("alternate_form_verdict")
            shown += label == "Gain shown"
            shown_with_p_above_bar += (label == "Gain shown") and (p_exact > bar)
            lines.append(["alternate_form", cell_key, family, detail.get("n_companies"), f"{float(detail['gain_deciding_ipw']):+.5f}", f"{float(detail['excess_gain']):+.5f}", placebo.get("exceedances_b"), placebo.get("n_copies_used"), str(p_exact), p_exact <= bar, label])
        lines.append(["alternate_forms", cell_key, "count", len(alternates), "bar_level_over_m_primary", str(bar), "labelled_gain_shown", shown, "of_these_with_p_above_the_bar", shown_with_p_above_bar])

    stratum_labels = {}
    stratum_labels_at_n_min = {}
    stratum_total = 0
    for family in sorted(verdicts):
        for item in verdicts[family].get("stratum_verdicts", []):
            stratum_total += 1
            label = item.get("verdict")
            stratum_labels[label] = stratum_labels.get(label, 0) + 1
            if item.get("meets_n_min_30"):
                stratum_labels_at_n_min[label] = stratum_labels_at_n_min.get(label, 0) + 1
            if label == "Gain shown":
                lines.append(["stratum_gain_shown", cell_key, family, short_stratum(item.get("stratum_id")), "n_companies", item.get("n_companies"), "excess_gain", f"{float(item.get('excess_gain')):+.5f}"])
    lines.append(["stratum_verdicts", cell_key, "count", stratum_total, "five_percent_of_count", f"{0.05 * stratum_total:.2f}"] + [field for label in sorted(stratum_labels, key=str) for field in (label, stratum_labels[label])])
    lines.append(["stratum_verdicts_with_at_least_30_companies", cell_key] + [field for label in sorted(stratum_labels_at_n_min, key=str) for field in (label, stratum_labels_at_n_min[label])])

    for scope_name in sorted(cell.get("section75_selection", {})):
        ladder = cell["section75_selection"][scope_name]
        selection = ladder.get("selection", {})
        baseline = next((row for row in selection.get("ladder_table", []) if row.get("model_id") == "BASELINE_ONLY"), None)
        winner = selection.get("winner_model_id")
        fields = ["ladder", cell_key, scope_name, "status", ladder.get("status"), "n_common_companies", ladder.get("n_common_companies"), "n_common_rows", ladder.get("n_common_rows"), "n_sets_evaluated", ladder.get("n_sets_evaluated"), "winner", winner, "winner_score", "" if selection.get("winner_ipw_score") is None else f"{float(selection['winner_ipw_score']):+.5f}", "highest", selection.get("diagnostic_strictly_highest_model_id")]
        if baseline is not None:
            fields += ["baseline_score", f"{float(baseline['ipw_score']):+.5f}", "baseline_minus_highest", f"{float(baseline['paired_diff_vs_best']):+.5f}", "paired_se", f"{float(baseline['paired_se']):.5f}"]
        lines.append(fields)
        if winner in details:
            lines.append(["ladder_winner_in_its_primary_test", cell_key, scope_name, winner, "n_companies", details[winner].get("n_companies"), "n_rows", details[winner].get("n_rows"), "gain", f"{float(details[winner]['gain_deciding_ipw']):+.5f}", "se_effective", f"{float(details[winner]['se_effective']):.5f}"])
    return lines


def lines_for_coverage_checks(report):
    """Output lines for the simulated coverage checks of the report. Pure."""
    lines = []
    for cell_key in sorted(report.get("g1_23_real_se_coverage_checks") or {}):
        check = report["g1_23_real_se_coverage_checks"][cell_key]
        if not isinstance(check, dict) or "target_bar" not in check or "pass_floor" not in check or not check.get("draws"):
            lines.append(["coverage_check", cell_key, "status", (check or {}).get("status") if isinstance(check, dict) else None])
            continue
        multiple = multiple_of_standard_error_below_bar(float(check["target_bar"]), float(check["pass_floor"]), int(check["draws"]))
        lines.append(["coverage_check", cell_key, "status", check.get("status"), "draws", check.get("draws"), "n_strata", check.get("n_strata"), "target_bar", check.get("target_bar"), "pass_floor", f"{float(check['pass_floor']):.6f}", "standard_errors_below_the_bar", f"{multiple:.3f}", "min_observed_coverage", check.get("min_observed_coverage"), "at_least_bar", float(check.get("min_observed_coverage", float("nan"))) >= float(check["target_bar"]), "passes_bar_by_report", check.get("passes_bar")])
    return lines


def text_equals_value_at_its_own_decimals(text, value):
    """True when a number written as text (for example '0.003579') equals `value` rounded to the number of decimals that the text shows. Pure."""
    text = str(text).strip()
    decimals = len(text.split(".", 1)[1]) if "." in text and "e" not in text.lower() else 0
    return abs(float(text) - float(value)) <= 0.5 * 10.0 ** (-decimals) + 1e-12 * max(1.0, abs(float(value)))


def lines_for_verdict_table(verdict_rows, report_cells):
    """Output lines that compare the verdict table (TSV rows as dicts) with the report: number of rows, labels, and whether each row's gain, excess gain and spread equal the report's numbers rounded to the decimals the table shows. Pure."""
    lines = [["verdict_table", "rows", len(verdict_rows)]]
    labels = {}
    differing = 0
    for row in verdict_rows:
        labels[row.get("verdict_bh_primary")] = labels.get(row.get("verdict_bh_primary"), 0) + 1
        detail = report_cells.get(row.get("cell_key"), {}).get("primary_family_details", {}).get(row.get("family_id"))
        if detail is None:
            differing += 1
            continue
        for column, value in (("gain_deciding_ipw", detail["gain_deciding_ipw"]), ("excess_gain", detail["excess_gain"]), ("se_effective", detail["se_effective"])):
            if not text_equals_value_at_its_own_decimals(row[column], value):
                differing += 1
                break
    lines.append(["verdict_table_labels"] + [field for label in sorted(labels, key=str) for field in (label, labels[label])])
    lines.append(["verdict_table_rows_differing_from_the_report", differing])
    return lines


def lines_for_decision_blocks(frozen, config, frozen_sha256):
    """Output lines for the comparison of the configuration's decision blocks with the frozen ones. Pure."""
    named = str(config.get("gate1_parameters_v1_sha256") or "")
    lines = [["frozen_file_hash", "config_names", named[:16], "file_has", frozen_sha256[:16], "equal", named == frozen_sha256]]
    rows = compare_decision_blocks(frozen.get("decisions", {}), config.get("decisions", {}))
    lines.append(["decision_blocks", "in_frozen_file", len(frozen.get("decisions", {})), "in_config", len(rows), "of_these_equal_to_frozen", sum(1 for row in rows if row["equal"]), "differing", sum(1 for row in rows if row["in_frozen"] and not row["equal"]), "only_in_config", sum(1 for row in rows if not row["in_frozen"])])
    for row in rows:
        lines.append(["decision_block", row["block"], "in_frozen", row["in_frozen"], "equal", row["equal"], "leaves_missing_in_config", len(row["missing_in_config"]), "leaves_only_in_config", len(row["only_in_config"]), "leaves_changed", len(row["changed"])])
        for kind in ("missing_in_config", "only_in_config", "changed"):
            for path in row[kind]:
                lines.append(["decision_leaf", row["block"], kind, path])
    return lines


def count_lines_containing(path, needles_lowercase):
    """Counts, for each lower-case text, the lines of a text file that contain it. Reads line by line."""
    counts = {needle: 0 for needle in needles_lowercase}
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            lowered = line.lower()
            for needle in needles_lowercase:
                if needle in lowered:
                    counts[needle] += 1
    return counts


def load_json_bounded(path):
    """Loads a JSON file after checking that it is not larger than LARGEST_INPUT_BYTES."""
    size = Path(path).stat().st_size
    if size > LARGEST_INPUT_BYTES:
        raise ValueError(f"input larger than {LARGEST_INPUT_BYTES} bytes: {size}")
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def load_tsv_rows_bounded(path):
    """Loads a tab-separated table with a header line as a list of dicts, after the same size check."""
    size = Path(path).stat().st_size
    if size > LARGEST_INPUT_BYTES:
        raise ValueError(f"input larger than {LARGEST_INPUT_BYTES} bytes: {size}")
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only probes of the outputs of the pipeline segment evaluate-value. Prints counts and aggregate statistics; no price value and no identifier of a company.")
    parser.add_argument("--report", required=True, help="evaluate_value_report.json")
    parser.add_argument("--verdicts", required=True, help="evaluate_value_verdicts.tsv")
    parser.add_argument("--gate1", required=True, help="the frozen Gate 1 parameters (JSON)")
    parser.add_argument("--config", required=True, help="the configuration the run was given (JSON), for example the pre-registration file")
    parser.add_argument("--program", help="the evaluation program; only lines that hold given words are counted")
    args = parser.parse_args(argv)

    roles = [("report", args.report), ("verdicts", args.verdicts), ("gate1", args.gate1), ("config", args.config)] + ([("program", args.program)] if args.program else [])
    before = {role: sha256_and_size_of_file(path) for role, path in roles}
    out = sys.stdout
    out.write("columns\tinput\trole\tbytes\tsha256\n")
    for role, _path in roles:
        out.write(f"input\t{role}\t{before[role][1]}\t{before[role][0]}\n")

    report = load_json_bounded(args.report)
    verdict_rows = load_tsv_rows_bounded(args.verdicts)
    frozen = load_json_bounded(args.gate1)
    config = load_json_bounded(args.config)

    def first_or_none(values):
        return values[0] if values else None

    frozen_thresholds = {"n_eff_min": first_or_none(find_values_of_key(frozen.get("decisions", {}), "n_eff_min")), "n_min": first_or_none(find_values_of_key(frozen.get("decisions", {}), "n_min"))}
    lines = [["report", "segment", report.get("segment"), "stage", report.get("stage"), "cutoff_month", report.get("cutoff_month"), "cells", len(report.get("cells", {})), "halted_cells", len(report.get("halted_cells") or []), "m_primary_total", report.get("m_primary_total"), "n_total_placebo_target", report.get("n_total_placebo_target")]]
    pre_registration = config.get("d02_preregistration") or {}
    for test in pre_registration.get("primary_tests", []):
        lines.append(["pre_registered_cell", "tier", test.get("tier"), "horizon_months", test.get("horizon_months"), "families", len(test.get("families", []))])
    for cell_key in sorted(report.get("cells", {})):
        cell = report["cells"][cell_key]
        lines.extend(lines_for_cell(cell_key, cell, frozen_thresholds))
        registered = [test for test in pre_registration.get("primary_tests", []) if f"{test.get('tier')}_h{test.get('horizon_months')}" == cell_key]
        if registered:
            lines.append(["families_scored_equal_the_pre_registered_list", cell_key, sorted(registered[0].get("families", [])) == sorted(cell.get("primary_family_details", {}))])
    lines.extend(lines_for_coverage_checks(report))
    lines.extend(lines_for_verdict_table(verdict_rows, report.get("cells", {})))
    lines.append(["strings_in_the_report_containing", "not established", count_string_leaves_containing(report, "not established"), "partial-frame", count_string_leaves_containing(report, "partial-frame")])
    lines.extend(lines_for_decision_blocks(frozen, config, before["gate1"][0]))
    if args.program:
        counted = count_lines_containing(args.program, ["n_eff_min", "not established", "n_eff_kish"])
        lines.append(["lines_of_the_program_containing"] + [field for needle in sorted(counted) for field in (needle, counted[needle])])
    for fields in lines:
        out.write("\t".join("" if field is None else str(field) for field in fields) + "\n")

    after = {role: sha256_and_size_of_file(path) for role, path in roles}
    out.write(f"inputs_unchanged_during_the_run\t{'yes' if after == before else 'NO'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

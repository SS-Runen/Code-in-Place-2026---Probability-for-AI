"""Replays the locked company split and the Stage 3 training-side draws from the frozen parameters, compares them with the files on disk, and checks the split's counts with code of its own. Prints labels and counts only: never an identifier, never a value of a company.

Written by the AI (Claude Fable 5.2) on 2026-12-11 for the check of Stage 3. It reads; it writes nothing. It is a bookkeeping read in the sense of the plan: identifiers, sides, strata and counts.

Part A uses the pipeline's own pure functions (imported from --pipeline-dir, never copied): equality there shows that the files on disk are what the committed rule gives for the frozen seed. Part B uses none of the pipeline's functions: it counts in the files on disk whether every stratum holds exactly the half-up rounded share of test companies, whether folds are balanced, and whether the draw files hold training-side companies only with the recorded probabilities.

Usage:
  python -I -B replay_split_and_draws.py --pipeline-dir DIR --catalog F --parameters F --entity-master F --calendar-master F --manifest F --nested-order F --batch F
Exit code 0: every comparison equal. 1: at least one differs. 2: a file is missing or too large.
"""
import argparse
import csv
import hashlib
import importlib
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

MAX_FILE_BYTES = 200_000_000


def read_tsv_rows(path):
    """Reads a tab-separated file with a header into a list of dicts (a missing field becomes ''). Refuses files above MAX_FILE_BYTES."""
    if os.path.getsize(path) > MAX_FILE_BYTES:
        raise ValueError(f"file above {MAX_FILE_BYTES} bytes: {path}")
    with open(path, encoding="utf-8", newline="") as handle:
        return [{key: ("" if value is None else value) for key, value in row.items()} for row in csv.DictReader(handle, delimiter="\t")]


def sha256_of_file(path):
    """SHA-256 of a file, read in chunks of 1 MiB."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1_048_576), b""):
            digest.update(chunk)
    return digest.hexdigest()


def half_up_count(share_text, size):
    """Exact decimal product share * size, rounded half up to an integer. Pure function."""
    return int((Decimal(str(share_text)) * Decimal(int(size))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def count_differing_rows(rows_a, rows_b, columns):
    """Number of positions at which two lists of dicts differ in one of the columns (None counts as ''), plus the difference of their lengths. Pure function."""
    differing = abs(len(rows_a) - len(rows_b))
    for row_a, row_b in zip(rows_a, rows_b):
        if any(str(row_a.get(col) if row_a.get(col) is not None else "") != str(row_b.get(col) if row_b.get(col) is not None else "") for col in columns):
            differing += 1
    return differing


def split_counts_by_stratum(entity_rows):
    """Per sampling stratum: companies, test-side companies, training-side companies, and the fold counts of the training side. Pure function."""
    out = {}
    for row in entity_rows:
        entry = out.setdefault(row["sampling_stratum_id"], {"n": 0, "test": 0, "train": 0, "other_side": 0, "folds": {}, "test_with_fold": 0})
        entry["n"] += 1
        if row["side"] == "locked_test_company":
            entry["test"] += 1
            if row.get("train_cv_fold", ""):
                entry["test_with_fold"] += 1
        elif row["side"] == "train_company":
            entry["train"] += 1
            entry["folds"][row.get("train_cv_fold", "")] = entry["folds"].get(row.get("train_cv_fold", ""), 0) + 1
        else:
            entry["other_side"] += 1
    return out


def independent_split_checks(entity_rows, share_text, folds_k, min_population):
    """Checks of the split that use none of the pipeline's functions. Returns a list of (label, value, passed). Pure function."""
    by_stratum = split_counts_by_stratum(entity_rows)
    ids = [row["entity_id"] for row in entity_rows]
    wrong_test_count = sum(1 for entry in by_stratum.values() if entry["test"] != half_up_count(share_text, entry["n"]))
    unbalanced_folds = sum(1 for entry in by_stratum.values() if set(entry["folds"]) != {str(k) for k in range(1, folds_k + 1)} or max(entry["folds"].values()) - min(entry["folds"].values()) > 1)
    n_test = sum(entry["test"] for entry in by_stratum.values())
    n_train = sum(entry["train"] for entry in by_stratum.values())
    return [
        ("companies_in_the_split_file", len(entity_rows), True),
        ("duplicate_entity_ids", len(ids) - len(set(ids)), len(ids) == len(set(ids))),
        ("rows_with_a_side_other_than_the_two", sum(entry["other_side"] for entry in by_stratum.values()), all(entry["other_side"] == 0 for entry in by_stratum.values())),
        ("strata", len(by_stratum), True),
        ("training_side_companies", n_train, True),
        ("test_side_companies", n_test, True),
        ("test_share_of_all_companies", f"{n_test / max(1, len(entity_rows)):.6f}", True),
        ("strata_whose_test_count_is_not_the_half_up_rounded_share", wrong_test_count, wrong_test_count == 0),
        ("smallest_stratum_population", min(entry["n"] for entry in by_stratum.values()), min(entry["n"] for entry in by_stratum.values()) >= min_population),
        ("smallest_test_count_in_a_stratum", min(entry["test"] for entry in by_stratum.values()), min(entry["test"] for entry in by_stratum.values()) >= 30),
        ("smallest_training_count_in_a_stratum", min(entry["train"] for entry in by_stratum.values()), min(entry["train"] for entry in by_stratum.values()) >= 30),
        ("strata_with_unbalanced_or_missing_folds", unbalanced_folds, unbalanced_folds == 0),
        ("test_side_rows_that_carry_a_fold", sum(entry["test_with_fold"] for entry in by_stratum.values()), all(entry["test_with_fold"] == 0 for entry in by_stratum.values())),
    ]


def independent_draw_checks(entity_rows, nested_rows, batch_rows):
    """Checks of the draw files that use none of the pipeline's functions. Returns a list of (label, value, passed). Pure function."""
    side_by_id = {row["entity_id"]: row["side"] for row in entity_rows}
    stratum_by_id = {row["entity_id"]: row["sampling_stratum_id"] for row in entity_rows}
    train_by_stratum = {}
    for row in entity_rows:
        if row["side"] == "train_company":
            train_by_stratum[row["sampling_stratum_id"]] = train_by_stratum.get(row["sampling_stratum_id"], 0) + 1
    nested_not_train = sum(1 for row in nested_rows if side_by_id.get(row["entity_id"]) != "train_company")
    batch_not_train = sum(1 for row in batch_rows if side_by_id.get(row["entity_id"]) != "train_company")
    nested_ids = [row["entity_id"] for row in nested_rows]
    ranks_by_stratum = {}
    for row in nested_rows:
        ranks_by_stratum.setdefault(row["sampling_stratum_id"], []).append(int(row["stratum_draw_rank"]))
    bad_rank_strata = sum(1 for sid, ranks in ranks_by_stratum.items() if sorted(ranks) != list(range(1, train_by_stratum.get(sid, 0) + 1)))
    wrong_stratum = sum(1 for row in nested_rows if stratum_by_id.get(row["entity_id"]) != row["sampling_stratum_id"])
    batch_by_stratum = {}
    for row in batch_rows:
        batch_by_stratum.setdefault(row["sampling_stratum_id"], []).append(row)
    wrong_probability = 0
    not_a_prefix = 0
    for sid, rows in batch_by_stratum.items():
        n_target = len(rows)
        if sorted(int(row["stratum_draw_rank"]) for row in rows) != list(range(1, n_target + 1)):
            not_a_prefix += 1
        for row in rows:
            if int(row["stratum_batch1_n"]) != n_target or f"{n_target / train_by_stratum[sid]:.8f}" != row["draw_probability"]:
                wrong_probability += 1
    sizes = sorted(len(rows) for rows in batch_by_stratum.values())
    return [
        ("rows_of_the_nested_order", len(nested_rows), len(nested_rows) == sum(train_by_stratum.values()) and len(set(nested_ids)) == len(nested_ids)),
        ("nested_order_rows_not_on_the_training_side", nested_not_train, nested_not_train == 0),
        ("nested_order_rows_with_another_stratum_than_the_split_file", wrong_stratum, wrong_stratum == 0),
        ("strata_whose_ranks_are_not_1_to_the_training_count", bad_rank_strata, bad_rank_strata == 0),
        ("rows_of_the_batch", len(batch_rows), True),
        ("batch_rows_not_on_the_training_side", batch_not_train, batch_not_train == 0),
        ("strata_in_the_batch", len(batch_by_stratum), True),
        ("strata_of_the_split_without_a_batch_row", len(train_by_stratum) - len(batch_by_stratum), True),
        ("batch_strata_that_are_not_the_first_ranks_of_their_stratum", not_a_prefix, not_a_prefix == 0),
        ("batch_rows_whose_probability_is_not_batch_count_over_training_count", wrong_probability, wrong_probability == 0),
        ("smallest_batch_count_in_a_stratum", sizes[0] if sizes else 0, True),
        ("batch_strata_with_fewer_than_30_companies", sum(1 for size in sizes if size < 30), True),
        ("largest_batch_count_in_a_stratum", sizes[-1] if sizes else 0, True),
    ]


def replay_with_pipeline_functions(pipeline_dir, catalog_rows, parameters, entity_rows, calendar_rows, manifest, nested_rows, batch_rows):
    """Recomputes the split, the calendar and the draws with the pipeline's own pure functions and compares them with the rows read from disk. Returns a list of (label, value, passed)."""
    sys.path.insert(0, str(pipeline_dir))
    stage3 = importlib.import_module("stages.stage3_lock_and_fetch")
    g1_05 = parameters["decisions"]["G1-05_locked_split"]
    g1_07 = parameters["decisions"]["G1-07_strata_and_very_complete_cut"]
    g1_08 = parameters["decisions"].get("G1-08_batch1_free_only_design", {})
    new_entity_rows, new_summary = stage3.build_locked_entity_master_rows(
        catalog_rows,
        master_seed=str(g1_05["master_seed"]),
        test_share_p=float(g1_05["test_share_p"]),
        min_stratum_population=int(g1_07["min_stratum_population"]),
        train_cv_folds=int(g1_05["train_cv_folds_K"]),
    )
    new_calendar_rows = stage3.build_calendar_master_rows(stage3.WINDOW_START_MONTH, stage3.WINDOW_END_MONTH)
    new_nested, new_batch = stage3.build_stage3_train_sample_draws(
        entity_rows,
        master_seed=str(g1_05["master_seed"]),
        tw_train_per_stratum=int(g1_08.get("tw_batch1_train_per_stratum", 60)),
        us_vc_target=30,
        us_non_vc_per_stratum=5,
    )
    entity_diff = count_differing_rows(new_entity_rows, entity_rows, stage3.ENTITY_MASTER_COLUMNS)
    side_diff = count_differing_rows(new_entity_rows, entity_rows, ("entity_id", "side", "sampling_stratum_id", "train_cv_fold"))
    calendar_diff = count_differing_rows(new_calendar_rows, calendar_rows, stage3.CALENDAR_MASTER_COLUMNS)
    nested_columns = tuple(nested_rows[0].keys()) if nested_rows else ()
    batch_columns = tuple(batch_rows[0].keys()) if batch_rows else ()
    nested_diff = count_differing_rows(new_nested, nested_rows, nested_columns)
    batch_diff = count_differing_rows(new_batch, batch_rows, batch_columns)
    summary_by_id = {entry["stratum_id"]: (entry["n_total"], entry["n_train"], entry["n_locked_test"]) for entry in new_summary}
    manifest_by_id = {entry["stratum_id"]: (entry["n_total"], entry["n_train"], entry["n_locked_test"]) for entry in manifest.get("strata", [])}
    return [
        ("replay_rows_of_the_split_that_differ_in_any_column", entity_diff, entity_diff == 0),
        ("replay_rows_of_the_split_that_differ_in_id_side_stratum_or_fold", side_diff, side_diff == 0),
        ("replay_columns_of_the_split_compared", len(stage3.ENTITY_MASTER_COLUMNS), True),
        ("replay_rows_of_the_calendar_that_differ", calendar_diff, calendar_diff == 0),
        ("replay_rows_of_the_nested_order_that_differ", nested_diff, nested_diff == 0),
        ("replay_rows_of_the_batch_that_differ", batch_diff, batch_diff == 0),
        ("replay_strata_counts_equal_to_the_manifest", int(summary_by_id == manifest_by_id), summary_by_id == manifest_by_id),
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("pipeline-dir", "catalog", "parameters", "entity-master", "calendar-master", "manifest", "nested-order", "batch"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args(argv)
    try:
        catalog_rows = read_tsv_rows(args.catalog)
        entity_rows = read_tsv_rows(args.entity_master)
        calendar_rows = read_tsv_rows(args.calendar_master)
        nested_rows = read_tsv_rows(args.nested_order)
        batch_rows = read_tsv_rows(args.batch)
        with open(args.parameters, encoding="utf-8") as handle:
            parameters = json.load(handle)
        with open(args.manifest, encoding="utf-8") as handle:
            manifest = json.load(handle)
    except (OSError, ValueError) as error:
        print(f"refused\t{error}")
        return 2
    g1_05 = parameters["decisions"]["G1-05_locked_split"]
    g1_07 = parameters["decisions"]["G1-07_strata_and_very_complete_cut"]
    results = [("python_version", ".".join(str(part) for part in sys.version_info[:3]), True), ("rows_of_the_catalog_before_the_split", len(catalog_rows), True)]
    hashes = manifest.get("sha256", {})
    for label, path, key in (("catalog", args.catalog, "entity_catalog_unsplit_tsv"), ("split_file", args.entity_master, "entity_master_v1_tsv"), ("calendar_file", args.calendar_master, "calendar_master_v1_tsv"), ("parameters_file", args.parameters, "gate1_parameters_v1_json")):
        equal = sha256_of_file(path) == hashes.get(key, "")
        results.append((f"sha256_of_the_{label}_equals_the_manifest", int(equal), equal))
    results += independent_split_checks(entity_rows, str(g1_05["test_share_p"]), int(g1_05["train_cv_folds_K"]), int(g1_07["min_stratum_population"]))
    results += independent_draw_checks(entity_rows, nested_rows, batch_rows)
    results += replay_with_pipeline_functions(args.pipeline_dir, catalog_rows, parameters, entity_rows, calendar_rows, manifest, nested_rows, batch_rows)
    failed = 0
    for label, value, passed in results:
        print(f"{label}\t{value}\t{'ok' if passed else 'DIFFERS'}")
        failed += 0 if passed else 1
    print(f"comparisons_that_differ\t{failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

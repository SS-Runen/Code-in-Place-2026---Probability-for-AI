"""Tests of replay_split_and_draws.py on made-up rows (simulated; no project file is read). Written by the AI (Claude Fable 5.2) on 2026-12-11."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay_split_and_draws as tool


def made_up_entity_rows(n_per_stratum=(150, 155), test_counts=(30, 31), folds_k=5):
    """Simulated split rows: stratum S1 with 150 companies and S2 with 155; the first test_counts[i] of each are test-side."""
    rows = []
    for index, (size, n_test) in enumerate(zip(n_per_stratum, test_counts), start=1):
        train_seen = 0
        for position in range(size):
            row = {"entity_id": f"S{index}-{position:04d}", "sampling_stratum_id": f"S{index}"}
            if position < n_test:
                row.update(side="locked_test_company", train_cv_fold="")
            else:
                row.update(side="train_company", train_cv_fold=str(train_seen % folds_k + 1))
                train_seen += 1
            rows.append(row)
    return rows


def results_as_dict(results):
    return {label: (value, passed) for label, value, passed in results}


class HalfUpCount(unittest.TestCase):
    def test_exact_decimal_cases(self):
        self.assertEqual(tool.half_up_count("0.35", 90), 32)
        self.assertEqual(tool.half_up_count("0.29", 50), 15)
        self.assertEqual(tool.half_up_count("0.50", 5), 3)
        self.assertEqual(tool.half_up_count("0.2", 152), 30)
        self.assertEqual(tool.half_up_count("0.2", 153), 31)


class DifferingRows(unittest.TestCase):
    def test_counts_changed_rows_and_length_difference(self):
        a = [{"x": "1", "y": "a"}, {"x": "2", "y": "b"}]
        self.assertEqual(tool.count_differing_rows(a, [dict(r) for r in a], ("x", "y")), 0)
        self.assertEqual(tool.count_differing_rows(a, [{"x": "1", "y": "a"}, {"x": "2", "y": "c"}], ("x", "y")), 1)
        self.assertEqual(tool.count_differing_rows(a, [{"x": "1", "y": "a"}, {"x": "2", "y": "c"}], ("x",)), 0)
        self.assertEqual(tool.count_differing_rows(a, a[:1], ("x", "y")), 1)
        self.assertEqual(tool.count_differing_rows([{"x": None}], [{"x": ""}], ("x",)), 0)


class IndependentSplitChecks(unittest.TestCase):
    def test_a_correct_split_passes(self):
        results = results_as_dict(tool.independent_split_checks(made_up_entity_rows(), "0.2", 5, 150))
        self.assertTrue(all(passed for _value, passed in results.values()))
        self.assertEqual(results["test_side_companies"][0], 61)
        self.assertEqual(results["smallest_test_count_in_a_stratum"][0], 30)

    def test_a_wrong_test_count_is_found(self):
        results = results_as_dict(tool.independent_split_checks(made_up_entity_rows(test_counts=(30, 30)), "0.2", 5, 150))
        self.assertEqual(results["strata_whose_test_count_is_not_the_half_up_rounded_share"], (1, False))

    def test_a_duplicate_and_a_third_side_are_found(self):
        rows = made_up_entity_rows()
        rows[0] = dict(rows[1])
        rows[5]["side"] = "reserve"
        results = results_as_dict(tool.independent_split_checks(rows, "0.2", 5, 150))
        self.assertFalse(results["duplicate_entity_ids"][1])
        self.assertFalse(results["rows_with_a_side_other_than_the_two"][1])

    def test_a_test_side_fold_is_found(self):
        rows = made_up_entity_rows()
        rows[0]["train_cv_fold"] = "1"
        results = results_as_dict(tool.independent_split_checks(rows, "0.2", 5, 150))
        self.assertEqual(results["test_side_rows_that_carry_a_fold"], (1, False))


class IndependentDrawChecks(unittest.TestCase):
    def build(self, batch_per_stratum=5):
        entity_rows = made_up_entity_rows()
        nested, batch = [], []
        for sid in ("S1", "S2"):
            members = [row for row in entity_rows if row["sampling_stratum_id"] == sid and row["side"] == "train_company"]
            for rank, row in enumerate(members, start=1):
                record = {"entity_id": row["entity_id"], "sampling_stratum_id": sid, "stratum_draw_rank": str(rank)}
                nested.append(record)
                if rank <= batch_per_stratum:
                    batch.append(dict(record, stratum_batch1_n=str(batch_per_stratum), draw_probability=f"{batch_per_stratum / len(members):.8f}"))
        return entity_rows, nested, batch

    def test_correct_draw_files_pass(self):
        results = results_as_dict(tool.independent_draw_checks(*self.build()))
        self.assertTrue(all(passed for _value, passed in results.values()))
        self.assertEqual(results["batch_strata_with_fewer_than_30_companies"][0], 2)

    def test_a_test_side_company_in_the_batch_is_found(self):
        entity_rows, nested, batch = self.build()
        batch[0] = dict(batch[0], entity_id="S1-0000")
        results = results_as_dict(tool.independent_draw_checks(entity_rows, nested, batch))
        self.assertEqual(results["batch_rows_not_on_the_training_side"], (1, False))

    def test_a_wrong_probability_and_a_gap_in_the_ranks_are_found(self):
        entity_rows, nested, batch = self.build()
        batch[0] = dict(batch[0], draw_probability="0.50000000")
        batch[1] = dict(batch[1], stratum_draw_rank="9")
        results = results_as_dict(tool.independent_draw_checks(entity_rows, nested, batch))
        self.assertFalse(results["batch_rows_whose_probability_is_not_batch_count_over_training_count"][1])
        self.assertFalse(results["batch_strata_that_are_not_the_first_ranks_of_their_stratum"][1])


if __name__ == "__main__":
    unittest.main()

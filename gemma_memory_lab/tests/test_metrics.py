import unittest

from gemma_memory_lab.metrics import paired_comparison, summarize


def row(qid, score=None, baseline=None, group="h1", status="ok", **extra):
    result = {"qid": qid, "score": score, "group_id": group, "status": status, **extra}
    if baseline is not None:
        result["baseline_score"] = baseline
    return result


class MetricsTests(unittest.TestCase):
    def test_failures_unknown_judgments_and_missing_rows_remain_denominator(self):
        rows = [row("ok", 1), row("failed", status="error"),
                row("unknown", label="UNKNOWN"), row("truncated", 1, status="incomplete")]
        result = summarize(rows, planned_n=5)
        self.assertEqual(result["operational_score"], 0.2)
        self.assertEqual(result["successful_score"], 1.0)
        self.assertEqual(result["planned_n"], 5)
        self.assertEqual(result["judged_n"], 1)
        self.assertEqual(result["missing_n"], 1)
        self.assertEqual(result["status_counts"], {
            "ok": 1, "error": 1, "judge_error": 1, "incomplete": 1, "missing": 1,
        })
        self.assertFalse(result["complete"])
        self.assertFalse(result["evaluation_valid"])

    def test_full_valid_binary_scores_reconcile_with_paired_changes(self):
        rows = [row("a", 1, 0, "h1"), row("b", 1, 0, "h1"),
                row("c", 0, 1, "h2"), row("d", 1, 1, "h2")]
        summary = summarize(rows)
        pair = summary["paired"]
        self.assertTrue(summary["evaluation_valid"])
        self.assertEqual(pair["fixes"], 2)
        self.assertEqual(pair["regressions"], 1)
        self.assertEqual(pair["net_correct"], 1)
        self.assertAlmostEqual(pair["delta"], pair["net_correct"] / pair["paired_n"])
        self.assertAlmostEqual(pair["candidate_score"] - pair["baseline_score"], pair["delta"])

    def test_rubric_scores_are_supported_without_claiming_binary_fixes(self):
        rows = [row("a", 0.5, 0.0, "h1"), row("b", 0.0, 1.0, "h2")]
        pair = paired_comparison(rows, bootstrap_samples=200, seed=1)
        self.assertAlmostEqual(pair["delta"], -0.25)
        self.assertFalse(pair["binary"])
        self.assertIsNone(pair["fixes"])
        self.assertIsNone(pair["net_correct"])
        self.assertEqual(pair["improved"], 1)
        self.assertEqual(pair["worsened"], 1)

    def test_incomplete_pairs_are_explicit_and_not_a_complete_gain(self):
        rows = [row("a", 1, 0, "h1"), row("b", 1, group="h2"),
                row("c", baseline=1, group="h2", status="error")]
        pair = paired_comparison(rows, planned_n=4)
        self.assertEqual(pair["paired_n"], 1)
        self.assertEqual(pair["missing_pair_n"], 3)
        self.assertEqual(pair["unrepresented_n"], 1)
        self.assertEqual(set(pair["missing_pair_qids"]), {"b", "c"})
        self.assertFalse(pair["evaluation_valid"])
        self.assertIsNone(pair["ci95"])

    def test_correlation_group_is_bootstrap_unit_not_question(self):
        # Identical improvements within a history must move together. Resampling
        # two histories admits all-win and all-loss samples, unlike treating 200
        # near-duplicate questions as independent evidence.
        rows = [row(f"a{i}", 1, 0, "h1") for i in range(100)]
        rows += [row(f"b{i}", 0, 1, "h2") for i in range(100)]
        pair = paired_comparison(rows, bootstrap_samples=2000, seed=17)
        self.assertEqual(pair["source_groups"], 2)
        self.assertEqual(pair["ci95"], [-1.0, 1.0])
        self.assertEqual(pair, paired_comparison(rows, bootstrap_samples=2000, seed=17))

    def test_one_source_group_cannot_produce_inferential_interval(self):
        pair = paired_comparison([row("a", 1, 0), row("b", 1, 0)])
        self.assertIsNone(pair["ci95"])
        self.assertTrue(any("Fewer than two" in warning for warning in pair["warnings"]))

    def test_campaign_scores_are_not_silently_reused_as_matched_baseline(self):
        result = paired_comparison([row("a", 1, campaign_score=0)])
        self.assertFalse(result["available"])
        self.assertEqual(result["paired_n"], 0)

    def test_bad_or_contradictory_scores_invalidate_evaluation(self):
        for value in (float("nan"), float("inf"), -1, 1.01, "1"):
            with self.subTest(value=value):
                result = summarize([row("bad", value)])
                self.assertFalse(result["evaluation_valid"])
                self.assertEqual(result["operational_score"], 0)
        result = summarize([row("contradiction", 0, label="CORRECT")])
        self.assertFalse(result["evaluation_valid"])

    def test_duplicate_outputs_or_impossible_planned_count_are_errors(self):
        with self.assertRaises(ValueError):
            summarize([row("same", 1), row("same", 0)])
        with self.assertRaises(ValueError):
            summarize([row("a", 1), row("b", 0)], planned_n=1)

    def test_categories_are_diagnostics_and_keep_failed_questions(self):
        result = summarize([row("a", 1, question_type="temporal"),
                            row("b", status="error", question_type="temporal")])
        self.assertEqual(result["category_usage"], "diagnostic_only")
        self.assertEqual(result["by_question_type"]["temporal"]["operational_score"], 0.5)
        self.assertEqual(result["by_question_type"]["temporal"]["planned_n"], 2)

    def test_empty_run_is_not_valid(self):
        result = summarize([])
        self.assertIsNone(result["operational_score"])
        self.assertFalse(result["evaluation_valid"])


if __name__ == "__main__":
    unittest.main()

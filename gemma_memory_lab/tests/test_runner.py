"""End-to-end runner checks with actual files, BM25, and fake model transport."""
from __future__ import annotations

from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from gemma_memory_lab import runner
from gemma_memory_lab.config import require_independent_judge
from gemma_memory_lab.judging import fill
from gemma_memory_lab.transport import InvalidResponseError


class FakeModels:
    def __init__(self, inference_failure=None, judge_failure=None):
        self.inference_failure = inference_failure
        self.judge_failure = judge_failure
        self.calls = []

    def factory(self, endpoint):
        owner = self

        class Client:
            def chat(self, messages, response_json=False):
                model = endpoint.model_name
                owner.calls.append({"model": model, "messages": deepcopy(messages)})
                text = messages[-1]["content"]
                if model == "fixture-judge":
                    if owner.judge_failure and owner.judge_failure in text:
                        raise InvalidResponseError("Fixture judge failure")
                    content = '{"label": "CORRECT"}'
                else:
                    payload = json.loads(text)
                    if owner.inference_failure and owner.inference_failure in payload["question"]:
                        raise InvalidResponseError("Fixture incomplete generation")
                    content = "A piano."
                return {"content": content, "model": model, "finish_reason": "stop", "usage": {}}
        return Client()


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.banks = self.root / "banks"
        self.banks.mkdir()
        self.questions_path = self.root / "questions.json"
        self.questions = [
            {"qid": "q1", "bank_key": "history", "group_id": "person-1",
             "question": "Which instrument do I own?", "gold": "GOLD_ONLY_SENTINEL",
             "question_type": "CATEGORY_ONLY_SENTINEL", "campaign_answer": "A piano.",
             "campaign_score": 0.2345},
            {"qid": "q2", "bank_key": "history", "group_id": "person-1",
             "question": "Which instrument do I own? fail-case", "gold": "piano",
             "question_type": "single-session", "campaign_answer": "A piano."},
        ]
        self.write_questions()
        self.bank = [{"id": "source-piano", "memory": "I own a piano.",
                      "metadata": {"session": "s1", "session_date": "2026-01-01", "subtype": "turn_raw"}}]
        (self.banks / "history_bank.json").write_text(json.dumps(self.bank))
        self.config = {
            "objective": "verified_answer_correctness", "judge": "judge", "workers": 1,
            "evaluation_provenance": "synthetic_offline_test",
            "harness": {"retrieval": "bm25"}, "cache_dir": str(self.root / "cache"),
            "models": {
                "gemma": {"base_url_env": "RUNNER_TEST_GEMMA_URL", "model": "fixture-gemma-4b",
                          "revision": "fixture-r1", "kind": "gemma4b", "checkpoint": "fixture-only"},
                "judge": {"base_url_env": "RUNNER_TEST_JUDGE_URL", "model": "fixture-judge",
                          "revision": "fixture-judge-r1", "kind": "judge"},
            },
        }
        self.env = patch.dict(os.environ, {"RUNNER_TEST_GEMMA_URL": "http://localhost:9001/v1",
                                          "RUNNER_TEST_JUDGE_URL": "http://localhost:9002/v1"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def write_questions(self):
        self.questions_path.write_text(json.dumps(self.questions))

    def run_case(self, out_name="candidate", models=None, **kwargs):
        models = models or FakeModels()
        with patch.object(runner, "ChatClient", side_effect=models.factory), redirect_stdout(io.StringIO()):
            summary = runner.run_experiment(
                self.config, self.questions_path, self.banks, self.root / out_name,
                "gemma", kwargs.pop("variant", "direct"), **kwargs)
        return summary, models

    def rows(self, out_name):
        return runner.read_rows(self.root / out_name / "rows.jsonl")

    def test_happy_path_evaluates_every_question_without_gold_inference_leakage(self):
        summary, models = self.run_case()
        self.assertEqual(summary["planned_n"], 2)
        self.assertEqual(summary["successful_n"], 2)
        self.assertEqual(summary["operational_score"], 1.0)
        self.assertTrue(summary["evaluation_valid"])
        inference = json.dumps([c for c in models.calls if c["model"] != "fixture-judge"])
        self.assertNotIn("GOLD_ONLY_SENTINEL", inference)
        self.assertNotIn("CATEGORY_ONLY_SENTINEL", inference)
        self.assertNotIn("0.2345", inference)
        judges = json.dumps([c for c in models.calls if c["model"] == "fixture-judge"])
        self.assertIn("GOLD_ONLY_SENTINEL", judges)
        self.assertEqual({r["qid"] for r in self.rows("candidate")}, {"q1", "q2"})

    def test_failed_inference_keeps_full_denominator_and_invalidates_run(self):
        summary, _ = self.run_case(models=FakeModels(inference_failure="fail-case"))
        self.assertEqual(summary["planned_n"], 2)
        self.assertEqual(summary["observed_n"], 2)
        self.assertEqual(summary["operational_score"], 0.5)
        self.assertEqual(summary["successful_score"], 1.0)
        self.assertFalse(summary["evaluation_valid"])
        self.assertEqual(summary["status_counts"], {"error": 1, "ok": 1})

    def test_failed_judge_keeps_answer_but_not_a_successful_score(self):
        summary, _ = self.run_case(models=FakeModels(judge_failure="fail-case"))
        rows = {r["qid"]: r for r in self.rows("candidate")}
        self.assertEqual(rows["q2"]["answer"], "A piano.")
        self.assertEqual(rows["q2"]["status"], "judge_error")
        self.assertIsNone(rows["q2"]["score"])
        self.assertEqual(summary["operational_score"], 0.5)
        self.assertFalse(summary["evaluation_valid"])

    def test_stored_baseline_is_rejudged_with_same_current_protocol(self):
        self.config["stored_generation"] = {
            "reader_model": "fixture-gemma-4b", "reader_revision": "fixture-r1",
            "source_manifest_sha256": "a" * 64}
        baseline_summary, baseline_models = self.run_case("baseline", variant="stored_campaign")
        self.assertTrue(all(c["model"] == "fixture-judge" for c in baseline_models.calls))
        self.assertTrue(baseline_summary["evaluation_valid"])
        summary, _ = self.run_case(baseline_path=self.root / "baseline" / "rows.jsonl")
        self.assertTrue(summary["paired"]["complete"])
        self.assertEqual(summary["paired"]["paired_n"], 2)
        self.assertEqual(summary["paired"]["delta"], 0)
        self.assertTrue(all(r["baseline_score"] == 1 for r in self.rows("candidate")))

    def test_historical_reader_not_proven_by_cli_argument(self):
        self.run_case("baseline", variant="stored_campaign")
        with self.assertRaisesRegex(ValueError, "historical reader"):
            self.run_case(baseline_path=self.root / "baseline" / "rows.jsonl")

    def test_reader_drift_is_rejected_before_scoring(self):
        self.run_case("baseline")
        self.config["models"]["another"] = dict(self.config["models"]["gemma"], model="new-reader")
        with self.assertRaisesRegex(ValueError, "reader condition"):
            self.run_case(reader_name="another", baseline_path=self.root / "baseline" / "rows.jsonl")

    def test_unverified_revision_cannot_be_scored(self):
        self.config["models"]["gemma"]["revision"] = "unverified"
        with self.assertRaisesRegex(ValueError, "before scoring"):
            self.run_case()

    def test_declared_large_model_cannot_be_the_small_candidate(self):
        self.config["models"]["gemma"]["model"] = "fixture-gemma-31b-it"
        with self.assertRaisesRegex(ValueError, "31B"):
            self.run_case()

    def test_incomplete_writes_cannot_qualify_even_when_reader_succeeds(self):
        (self.banks / "build_manifest.json").write_text(json.dumps({
            "histories": {"history": {"extraction_failures": 1}}}))
        summary, _ = self.run_case()
        self.assertEqual(summary["planned_n"], 2)
        self.assertEqual(summary["writer_failed_banks"], 1)
        self.assertFalse(summary["evaluation_valid"])

    def test_rejected_split_cannot_silently_omit_questions(self):
        split = self.root / "split.json"
        split.write_text(json.dumps({"dev": ["q1"], "holdout": []}))
        with self.assertRaisesRegex(ValueError, "omits"):
            runner.select_questions(self.questions, split, "dev")

    def test_dialogue_menu_cannot_relabel_plain_banks(self):
        with self.assertRaisesRegex(ValueError, "link bank"):
            self.run_case(settings_override={"expand_dialogue": True})

    def test_menu_keeps_leaders_separate_and_refuses_cross_reader_pairs(self):
        from gemma_memory_lab.cli import main, compare
        from types import SimpleNamespace
        self.config["models"]["fixed"] = dict(self.config["models"]["gemma"],
                                               kind="reader", model="fixture-fixed")
        cfg, menu, split = (self.root / name for name in ("local.json", "menu.json", "split.json"))
        cfg.write_text(json.dumps(self.config))
        menu.write_text(json.dumps([{"id": name, "variant": "direct", "core": "gemma", "reader": name}
                                    for name in ("fixed", "gemma")]))
        split.write_text(json.dumps({"dev": ["q1", "q2"], "holdout": []}))
        out = self.root / "matrix"
        with patch.object(runner, "ChatClient", side_effect=FakeModels().factory), redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as exit_status:
                main(["campaign", "--config", str(cfg), "--questions", str(self.questions_path),
                      "--banks", str(self.banks), "--split", str(split), "--menu", str(menu),
                      "--out", str(out), "--repeats", "1"])
            self.assertEqual(exit_status.exception.code, 0)
        board = json.loads((out / "leaderboard.json").read_text())
        self.assertEqual(board["best_by_reader"], {"fixed": "fixed", "gemma": "gemma"})
        with self.assertRaisesRegex(ValueError, "reader"):
            compare(SimpleNamespace(candidate=out / "fixed/repeat-1", baseline=out / "gemma/repeat-1"))

    def test_baseline_protocol_drift_is_rejected_before_model_calls(self):
        self.run_case("baseline", variant="stored_campaign")
        prompt = self.root / "different_judge.txt"
        prompt.write_text("Different protocol: {question} {gold} {answer}")
        self.config["judge_prompt_file"] = str(prompt)
        models = FakeModels()
        with self.assertRaises(ValueError):
            self.run_case(models=models, baseline_path=self.root / "baseline" / "rows.jsonl")
        self.assertEqual(models.calls, [])

    def test_baseline_evaluation_target_drift_is_rejected(self):
        self.run_case("baseline", variant="stored_campaign")
        self.questions[0]["gold"] = "A changed reference answer"
        self.write_questions()
        models = FakeModels()
        with self.assertRaises(ValueError):
            self.run_case(models=models, baseline_path=self.root / "baseline" / "rows.jsonl")
        self.assertEqual(models.calls, [])

    def test_fresh_output_and_identity_checked_resume(self):
        first, _ = self.run_case()
        with self.assertRaises(ValueError):
            self.run_case()
        models = FakeModels()
        resumed, _ = self.run_case(models=models, resume=True)
        self.assertEqual(models.calls, [])
        self.assertEqual(first["operational_score"], resumed["operational_score"])
        self.assertEqual(len(self.rows("candidate")), 2)
        with self.assertRaises(ValueError):
            self.run_case(resume=True, settings_override={"direct_k": 17})

    def test_changed_source_bank_cannot_resume_old_run(self):
        self.run_case()
        self.bank[0]["memory"] = "I own a guitar."
        (self.banks / "history_bank.json").write_text(json.dumps(self.bank))
        with self.assertRaises(ValueError):
            self.run_case(resume=True)

    def test_same_reader_and_judge_model_are_rejected(self):
        self.config["models"]["judge"]["model"] = "openai/fixture-gemma-4b"
        with self.assertRaises(ValueError):
            require_independent_judge(self.config, "gemma", "gemma", "judge")

    def test_judge_template_does_not_rewrite_placeholders_inside_inserted_data(self):
        text = fill("Question: {question}\nGold: {gold}\nAnswer: {answer}", {
            "question": "Which literal token {gold} was used?", "gold": "GOLD_ONLY",
            "answer": "It contained {question}.",
        })
        self.assertIn("Which literal token {gold} was used?", text)
        self.assertIn("It contained {question}.", text)
        self.assertEqual(text.count("GOLD_ONLY"), 1)

    def test_split_rejects_overlapping_question_ids(self):
        split = self.root / "split.json"
        split.write_text(json.dumps({"dev": ["q1"], "holdout": ["q1", "q2"]}))
        with self.assertRaises(ValueError):
            runner.select_questions(self.questions, split, "holdout")

    def test_split_rejects_shared_source_group_across_partitions(self):
        split = self.root / "split.json"
        split.write_text(json.dumps({"dev": ["q1"], "holdout": ["q2"]}))
        with self.assertRaises(ValueError):
            runner.select_questions(self.questions, split, "holdout")


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from mnemo_luna.evaluation import ARMS, comparison_plan, compare_grades, run_comparison, validate_panel
from mnemo_luna.memory import Memory
from mnemo_luna.transport import APIError, Completion, digest


def panel_fixture():
    return {
        "schema_version": 1, "name": "fixture", "split": "synthetic-development",
        "histories": [{"user_id": "u", "sessions": [{"session_id": "scope", "reported_at": "2026-12-15",
            "messages": [
                {"role": "assistant", "speaker": "Assistant", "content": "You could use PostgreSQL."},
                {"role": "user", "speaker": "Joo", "content": "Only for the analytics service."},
                {"role": "user", "speaker": "Joo", "content": "If the migration passes, use that."},
            ]}]}],
        "questions": [{"qid": "q1", "user_id": "u", "question": "Should PostgreSQL be used for every service?",
                       "evaluation": {"gold": "GOLD_CANARY_DO_NOT_SEND",
                                      "rubric": [{"id": "r1", "text": "RUBRIC_CANARY_DO_NOT_SEND"}]}}],
    }


class RecordingClient:
    """Fixture transport records attempted requests; it is not a real model."""

    def __init__(self, *, fail_extract=False, fail_answers=(), fail_distill=False):
        self.receipts, self.calls = [], []
        self.fail_extract, self.fail_answers, self.fail_distill = fail_extract, set(fail_answers), fail_distill
        self.answers = 0

    def complete(self, cfg, messages, *, stage, json_mode=False):
        self.calls.append({"stage": stage, "model": cfg.model, "messages": deepcopy(messages), "json_mode": json_mode})
        receipt = {"stage": stage, "status": "ok", "http_requests": 1,
                   "requested_model": cfg.model, "returned_model": cfg.model,
                   "provider": "test-fixture", "request_sha256": digest(messages)}
        self.receipts.append(receipt)
        if stage == "extract":
            if self.fail_extract:
                receipt["status"] = "failed"
                raise APIError("Private failure detail must not appear in exported exception text")
            conversation = json.loads(messages[1]["content"].split("\nConversation:\n", 1)[1])
            turns = conversation["transcript"]
            payload = {"entities": [], "facts": [{
                "id": "f1", "text": "PostgreSQL is conditionally requested for the analytics service.",
                "subject": None, "predicate": "requests", "object_text": "PostgreSQL", "object_entity": None,
                "kind": "instruction", "status": "planned", "negated": False, "event_id": None,
                "event_time": {"expression": None, "anchor": "unknown"}, "quantity": None,
                "speech_act": "request", "links": [],
                "evidence": [{"source_id": turns[-1]["id"], "quote": turns[-1]["content"]}],
                "qualifiers": [{"kind": "scope", "text": "Only analytics.",
                                "evidence": [{"source_id": turns[1]["id"], "quote": turns[1]["content"]}]}],
                "context_evidence": [{"source_id": turns[0]["id"], "quote": turns[0]["content"]}],
            }], "summary": {"text": "", "evidence": []}}
            text = json.dumps(payload)
        else:
            source = re.search(r"\[([^\[\]\n]*::turn:[^\[\]\n]+)\]", messages[1]["content"])
            sid = source.group(1) if source else "scope::turn:t2"
            if stage == "distill":
                if self.fail_distill:
                    text = "{}"
                else:
                    text = json.dumps({"brief": f"Use PostgreSQL only for analytics. [{sid}]",
                                       "source_ids": [sid], "uncertainties": []})
            else:
                self.answers += 1
                if self.answers in self.fail_answers:
                    receipt["status"] = "failed"
                    raise APIError("Private failure detail must not appear in exported exception text")
                text = f"Only analytics, conditional on migration. [{sid}]"
        return Completion(text, receipt)


def read_rows(directory):
    return [json.loads(line) for line in (Path(directory) / "answers.jsonl").read_text().splitlines()]


def grade_document(rows, *, kind="binary"):
    grades = []
    for row in rows:
        grade = {key: row[key] for key in ("row_id", "qid", "repeat", "arm", "output_sha256")}
        grade.update({"label": "CORRECT"} if kind == "binary" else {"scores": {"r1": 1.0}})
        grades.append(grade)
    return {"schema_version": 1,
            "protocol": {"id": "frozen-test", "kind": kind, "model": "independent-fixture",
                         "prompt_sha256": "a" * 64}, "rows": grades}


class PairedEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.destination = Path(self.temp.name) / "new_run"
        self.config = {"embeddings": {"enabled": False}, "storage": {"path": "/private/not-used.sqlite3"},
                       "extractor": {"api_key_file": "/private/key-do-not-export"}}

    def compare(self, rows, document):
        manifest = json.loads((self.destination / "manifest.json").read_text())
        return compare_grades(rows, document, manifest=manifest)

    def test_prepare_only_uses_no_model_or_credentials_and_omits_secret_paths(self):
        with patch("mnemo_luna.evaluation.Memory", side_effect=AssertionError("No runtime needed")):
            plan = comparison_plan(self.config, panel_fixture(), repeats=3)
        self.assertEqual(plan["planned_answer_rows"], 6)
        self.assertEqual(plan["sessions"], 1)
        self.assertFalse(self.destination.exists())
        exported = json.dumps(plan)
        self.assertNotIn("key-do-not-export", exported)
        self.assertNotIn("not-used.sqlite3", exported)
        self.assertNotIn("GOLD_CANARY", exported)
        self.assertNotIn("RUBRIC_CANARY", exported)

    def test_plan_hash_distinguishes_grades_from_inference_input(self):
        panel = panel_fixture()
        first = comparison_plan(self.config, panel)
        panel["questions"][0]["evaluation"]["gold"] = "CHANGED_ONLY_LABEL"
        second = comparison_plan(self.config, panel)
        self.assertNotEqual(first["panel_sha256"], second["panel_sha256"])
        self.assertEqual(first["inference_panel_sha256"], second["inference_panel_sha256"])

    def test_one_write_and_frozen_bundle_across_counterbalanced_repeats(self):
        client = RecordingClient()
        calls = []
        original = Memory.search
        def tracked(memory, *args, **kwargs):
            calls.append((args, kwargs))
            return original(memory, *args, **kwargs)
        with patch.object(Memory, "search", tracked):
            summary = run_comparison(self.config, panel_fixture(), self.destination, repeats=3, client=client)
        rows = read_rows(self.destination)
        self.assertEqual(summary["answer_rows"], 6)
        self.assertEqual(summary["generation_requests"], 7)
        self.assertEqual([call["stage"] for call in client.calls].count("extract"), 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len({row["evidence_sha256"] for row in rows}), 1)
        self.assertEqual({row["result"]["evidence_hash"] for row in rows}, {rows[0]["evidence_sha256"]})
        first = [row["arm"] for row in rows if row["repeat"] == 0]
        second = [row["arm"] for row in rows if row["repeat"] == 1]
        self.assertEqual(first, list(reversed(second)))
        for row in rows:
            self.assertEqual(row["generation_requests"], 1)
            self.assertEqual(row["embedding_requests"], 0)
            self.assertEqual("Speech act:" in row["result"]["context"], row["statement_annotations"])
        sent = json.dumps(client.calls)
        self.assertNotIn("GOLD_CANARY", sent)
        self.assertNotIn("RUBRIC_CANARY", sent)
        self.assertIn("GOLD_CANARY", (self.destination / "evaluation.json").read_text())
        self.assertEqual(summary["judge_requests"], 0)
        self.assertFalse(summary["accuracy_verified"])

    def test_distillation_keeps_exact_two_generation_boundary_per_row(self):
        client = RecordingClient()
        summary = run_comparison(self.config, panel_fixture(), self.destination, repeats=2, distill=True, client=client)
        self.assertEqual(summary["generation_requests"], 9)
        rows = read_rows(self.destination)
        self.assertTrue(all(row["generation_requests"] == 2 for row in rows))
        self.assertEqual([c["stage"] for c in client.calls].count("distill"), 4)
        for row in rows:
                self.assertEqual("Speech act:" in row["result"]["reader_context"],
                             row["statement_annotations"])

    def test_existing_output_directory_is_never_overwritten(self):
        self.destination.mkdir()
        (self.destination / "keep.txt").write_text("keep")
        client = RecordingClient()
        with self.assertRaises(FileExistsError):
            run_comparison(self.config, panel_fixture(), self.destination, client=client)
        self.assertEqual(client.calls, [])
        self.assertEqual((self.destination / "keep.txt").read_text(), "keep")

    def test_reader_failure_retains_planned_rows_without_retry(self):
        client = RecordingClient(fail_answers={1})
        summary = run_comparison(self.config, panel_fixture(), self.destination, repeats=2, client=client)
        rows = read_rows(self.destination)
        self.assertEqual(summary["failed_answer_rows"], 1)
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(client.calls), 5)
        self.assertIsNone(rows[0]["answer"])
        self.assertEqual(rows[0]["error_type"], "APIError")
        self.assertNotIn("Private failure detail", (self.destination / "answers.jsonl").read_text())

    def test_extraction_failure_is_labeled_raw_fallback(self):
        client = RecordingClient(fail_extract=True)
        summary = run_comparison(self.config, panel_fixture(), self.destination, repeats=1, client=client)
        rows = read_rows(self.destination)
        self.assertEqual(summary["extraction_failures"], 1)
        self.assertEqual(summary["raw_fallback_rows"], 2)
        self.assertEqual(len(client.calls), 3)
        self.assertTrue(all(row["degraded_extraction"] and row["raw_fallback_used"] for row in rows))
        self.assertTrue(all(row["extraction_failures"][0]["session_id"] == "scope" for row in rows))

    def test_bad_distiller_does_not_trigger_reader_or_skip_rows(self):
        client = RecordingClient(fail_distill=True)
        summary = run_comparison(self.config, panel_fixture(), self.destination, repeats=2, distill=True, client=client)
        self.assertEqual(summary["failed_answer_rows"], 4)
        self.assertEqual(summary["generation_requests"], 5)
        self.assertEqual([c["stage"] for c in client.calls].count("answer"), 0)

    def test_retrieval_failure_still_emits_all_planned_rows(self):
        client = RecordingClient()
        with patch.object(Memory, "search", side_effect=ValueError("private retrieval body")):
            summary = run_comparison(self.config, panel_fixture(), self.destination, repeats=2, client=client)
        rows = read_rows(self.destination)
        self.assertEqual(summary["failed_answer_rows"], 4)
        self.assertEqual(len(client.calls), 1)
        self.assertTrue(all(row["error_stage"] == "retrieval" for row in rows))
        self.assertTrue(all(row["evidence_sha256"] is None for row in rows))

    def test_knowledge_cutoff_precedes_frozen_retrieval(self):
        panel = panel_fixture()
        panel["questions"][0]["as_of"] = "2026-12-14"
        client = RecordingClient(fail_extract=True)
        summary = run_comparison(self.config, panel, self.destination, repeats=1, client=client)
        rows = read_rows(self.destination)
        self.assertEqual(summary["generation_requests"], 1)
        self.assertTrue(all(not row["degraded_extraction"] and not row["raw_fallback_used"] for row in rows))
        self.assertTrue(all(row["result"]["citation_status"] == "no_evidence" for row in rows))

    def test_strict_panel_validation_rejects_labels_outside_offline_field(self):
        mutations = [
            lambda p: p.update(schema_version=True),
            lambda p: p["questions"][0].update(gold="LEAK"),
            lambda p: p["questions"][0].update(ability="temporal"),
            lambda p: p["histories"][0]["sessions"][0]["messages"][0].update(gold="LEAK"),
            lambda p: p["questions"].append(deepcopy(p["questions"][0])),
            lambda p: p["questions"][0].update(user_id="missing"),
            lambda p: p["histories"][0]["sessions"][0].update(reported_at="yesterday"),
            lambda p: p["questions"][0]["evaluation"]["rubric"].append({"id": "r1", "text": "duplicate"}),
        ]
        for mutate in mutations:
            panel = panel_fixture()
            mutate(panel)
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                validate_panel(panel)

    def test_validation_does_not_mutate_panel_or_duplicate_captions(self):
        panel = panel_fixture()
        panel["histories"][0]["sessions"][0]["messages"][0]["caption"] = "A screen displaying PostgreSQL."
        original = deepcopy(panel)
        first = validate_panel(panel)
        second = validate_panel(first)
        self.assertEqual(panel, original)
        self.assertEqual(first, second)
        self.assertEqual(first["histories"][0]["sessions"][0]["messages"][0]["content"].count("A screen displaying PostgreSQL."), 1)

    def test_grade_import_pairs_exact_outputs_and_reports_missing_grades(self):
        run_comparison(self.config, panel_fixture(), self.destination, repeats=2, client=RecordingClient())
        rows = read_rows(self.destination)
        document = grade_document(rows)
        document["rows"] = document["rows"][:-1]
        summary = self.compare(rows, document)
        self.assertEqual(summary["planned_rows"], 4)
        self.assertEqual(summary["missing_grades"], 1)
        self.assertFalse(summary["complete_operational_panel"])
        self.assertFalse(summary["winner_certified"])
        for arm in ARMS:
            self.assertEqual(summary["arms"][arm]["rows"], 2)

    def test_grade_identity_mismatch_and_duplicates_are_errors(self):
        run_comparison(self.config, panel_fixture(), self.destination, repeats=1, client=RecordingClient())
        rows = read_rows(self.destination)
        first = grade_document(rows)
        first["rows"][0]["output_sha256"] = "b" * 64
        with self.assertRaisesRegex(ValueError, "identity"):
            self.compare(rows, first)
        duplicate = grade_document(rows)
        duplicate["rows"].append(deepcopy(duplicate["rows"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.compare(rows, duplicate)

    def test_invalid_grade_counts_zero_but_failure_cannot_be_graded_correct(self):
        run_comparison(self.config, panel_fixture(), self.destination, repeats=1, client=RecordingClient(fail_answers={1}))
        rows = read_rows(self.destination)
        document = grade_document(rows)
        document["rows"][1]["label"] = {"malformed": "CORRECT"}
        summary = self.compare(rows, document)
        self.assertEqual(summary["invalid_grades"], 1)
        self.assertEqual(summary["failed_rows"], 1)
        self.assertTrue(all(summary["arms"][arm]["score"] == 0 for arm in ARMS))

    def test_rubric_grades_keep_fractional_criterion_metric_separate(self):
        panel = panel_fixture()
        panel["questions"][0]["evaluation"]["rubric"].append({"id": "r2", "text": "Another condition"})
        run_comparison(self.config, panel, self.destination, repeats=1, client=RecordingClient())
        rows = read_rows(self.destination)
        document = grade_document(rows, kind="rubric")
        for grade in document["rows"]:
            grade["scores"] = {"r1": 1.0, "r2": 0.5}
        summary = self.compare(rows, document)
        self.assertEqual(summary["metric"], "macro_question_rubric_mean")
        self.assertTrue(all(summary["arms"][arm]["score"] == 0.75 for arm in ARMS))
        del document["rows"][0]["scores"]["r2"]
        self.assertEqual(self.compare(rows, document)["invalid_grades"], 1)

    def test_removing_an_entire_pair_cannot_shrink_planned_denominator(self):
        panel = panel_fixture()
        panel["questions"].append({**deepcopy(panel["questions"][0]), "qid": "q2"})
        run_comparison(self.config, panel, self.destination, repeats=1, client=RecordingClient())
        rows = [row for row in read_rows(self.destination) if row["qid"] == "q1"]
        with self.assertRaisesRegex(ValueError, "incomplete.*manifest"):
            self.compare(rows, grade_document(rows))

    def test_different_evidence_cannot_be_presented_as_a_matched_pair(self):
        run_comparison(self.config, panel_fixture(), self.destination, repeats=1, client=RecordingClient())
        rows = read_rows(self.destination)
        rows[1]["evidence_sha256"] = "c" * 64
        with self.assertRaisesRegex(ValueError, "same frozen evidence"):
            self.compare(rows, grade_document(rows))

    def test_different_runs_cannot_be_silently_combined(self):
        run_comparison(self.config, panel_fixture(), self.destination, repeats=1, client=RecordingClient())
        other = Path(self.temp.name) / "other_run"
        run_comparison(self.config, panel_fixture(), other, repeats=1, client=RecordingClient())
        rows = read_rows(self.destination)
        rows[1] = read_rows(other)[1]
        with self.assertRaisesRegex(ValueError, "frozen manifest"):
            self.compare(rows, grade_document(rows))

    def test_rubric_criterion_subset_cannot_rewrite_frozen_expectations(self):
        panel = panel_fixture()
        panel["questions"][0]["evaluation"]["rubric"].append({"id": "r2", "text": "Second requirement"})
        run_comparison(self.config, panel, self.destination, repeats=1, client=RecordingClient())
        rows = read_rows(self.destination)
        for row in rows:
            row["rubric_criterion_ids"] = ["r1"]
        with self.assertRaisesRegex(ValueError, "frozen manifest"):
            self.compare(rows, grade_document(rows, kind="rubric"))

    def test_example_panel_is_valid_with_eight_synthetic_questions(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "semantic_panel.json"
        panel = validate_panel(json.loads(path.read_text()))
        self.assertEqual(len(panel["questions"]), 8)
        self.assertTrue(all(question["evaluation"].get("gold") for question in panel["questions"]))


if __name__ == "__main__":
    unittest.main()

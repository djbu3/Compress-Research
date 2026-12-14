import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

from gemma_memory_lab.data import (
    DataError, GroupingWarning, load_bank, load_questions, make_split, public_question,
)


def question(qid="q1", group="history1", **extra):
    return {"qid": qid, "question": "What changed?", "bank_key": f"bank_{group}", "group_id": group, **extra}


class DataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, content):
        path = self.root / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_json_and_jsonl_preserve_reference_fields_for_evaluator(self):
        rows = [question(gold="guitar", campaign_answer="piano"), question("q2", "history2", gold=["a", "b"])]
        first = load_questions(self.write("qs.json", json.dumps(rows)))
        second = load_questions(self.write("qs.jsonl", "\n".join(json.dumps(r) for r in rows)))
        self.assertEqual(first, second)
        self.assertEqual(first[0]["gold"], "guitar")

    def test_public_boundary_excludes_all_evaluation_and_cached_answer_fields(self):
        row = question(gold="secret", evidence=["secret span"], has_answer=True,
                       question_type="multi-session", ability="count", category=2,
                       campaign_answer="secret", campaign_score=1, baseline_score=1,
                       campaign_brief_annotated="secret", question_date="2026-12-14")
        public = public_question(row)
        self.assertEqual(set(public), {"qid", "question", "bank_key", "group_id", "question_date"})
        self.assertNotIn("secret", json.dumps(public))
        self.assertIn("gold", row)

    def test_missing_question_or_bank_is_error_not_exclusion(self):
        for bad in (question(question=""), question(bank_key=None), question(bank_key="../private")):
            with self.subTest(bad=bad):
                with self.assertRaises(DataError):
                    load_questions(self.write("bad.json", json.dumps([question("good"), bad])))

    def test_duplicate_question_identity_is_rejected(self):
        with self.assertRaises(DataError):
            load_questions(self.write("duplicate.json", json.dumps([question(), question()])))

    def test_bank_group_fallback_is_disclosed(self):
        row = question()
        del row["group_id"]
        with self.assertWarns(GroupingWarning):
            loaded = load_questions(self.write("fallback.json", json.dumps([row])))
        self.assertEqual(loaded[0]["group_id"], "bank_history1")
        self.assertEqual(loaded[0]["grouping_provenance"], "bank_key_fallback")

    def test_malformed_jsonl_and_empty_input_fail(self):
        for content in ("", json.dumps(question()) + "\n{broken}"):
            with self.assertRaises(DataError):
                load_questions(self.write("invalid.jsonl", content))

    def test_source_groups_cannot_cross_split_and_hash_is_order_stable(self):
        rows = [question("a", "h1"), question("a_abs", "h1"),
                question("b", "h2"), question("c", "h3"), question("d", "h4")]
        first = make_split(rows, seed=7)
        second = make_split(list(reversed(rows)), seed=7)
        self.assertEqual(first, second)
        self.assertEqual(set(first["dev"]) | set(first["holdout"]), {r["qid"] for r in rows})
        self.assertFalse(set(first["dev"]) & set(first["holdout"]))
        self.assertEqual("a" in first["dev"], "a_abs" in first["dev"])
        self.assertEqual(first["provenance"], "retrospective")
        self.assertEqual(first["generalization_status"], "not_established_by_split_generation")
        changed = [dict(r) for r in rows]
        changed[0]["gold"] = "changed reference"
        self.assertNotEqual(first["data_sha256"], make_split(changed, seed=7)["data_sha256"])

    def test_single_group_cannot_be_presented_as_holdout(self):
        with self.assertRaises(DataError):
            make_split([question(), question("q2")])

    def test_exact_shared_bank_cannot_cross_declared_source_groups(self):
        with self.assertRaises(DataError):
            make_split([question("a", "h1", bank_key="same"),
                        question("b", "h2", bank_key="same")])

    def test_bank_loader_uses_exact_safe_files_and_normalizer(self):
        bank = [{"memory": "A source fact.", "metadata": {"session": "S1"}}]
        self.write("b_bank.json", json.dumps(bank))
        normalizer = Mock(return_value=[{"id": "normalized"}])
        module = types.ModuleType("gemma_memory_lab.semantics")
        module.normalize_bank = normalizer
        with patch.dict(sys.modules, {"gemma_memory_lab.semantics": module}):
            self.assertEqual(load_bank(self.root, "b"), [{"id": "normalized"}])
        normalizer.assert_called_once_with(bank)

    def test_path_traversal_and_symlink_escape_are_rejected(self):
        for key in ("../private", "/tmp/private", "..", "a/b", "a\\b"):
            with self.subTest(key=key), self.assertRaises(DataError):
                load_bank(self.root, key)
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside) / "outside.json"
            secret.write_text("[]", encoding="utf-8")
            (self.root / "escape_bank.json").symlink_to(secret)
            with self.assertRaises(DataError):
                load_bank(self.root, "escape")


if __name__ == "__main__":
    unittest.main()

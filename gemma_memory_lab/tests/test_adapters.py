"""Dataset adapters must preserve source content without importing gold labels."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from gemma_memory_lab.adapters import locomo, longmemeval
from gemma_memory_lab.data import DataError, load_questions, make_split, public_question
from gemma_memory_lab.metrics import summarize


def lme_question(qid, sessions, dates=None, **extra):
    return {
        "question_id": qid,
        "question": "Which item was mentioned?",
        "question_type": "multi-session",
        "question_date": "2026-12-14",
        "answer": "PRIVATE_REFERENCE_" + qid,
        "haystack_sessions": sessions,
        "haystack_dates": dates or ["2026-11-01"] * len(sessions),
        "haystack_session_ids": [f"{qid}-s{i}" for i in range(len(sessions))],
        "answer_session_ids": ["PRIVATE_ANSWER_SESSION"],
        **extra,
    }


def session(text, marked=True):
    return [{"role": "user", "content": text, "has_answer": marked,
             "gold": "PRIVATE_TURN_ANNOTATION"}]


class AdapterTests(unittest.TestCase):
    def locomo_fixture(self):
        return [{
            "sample_id": "conv-26",
            "conversation": {
                "speaker_a": "Jo", "speaker_b": "Lee",
                "session_10_date_time": "10 November 2026",
                "session_10": [{"speaker": "Lee", "dia_id": "D10:1", "text": "A later remark."}],
                "session_2_date_time": "2 November 2026",
                "session_2": [{"speaker": "Jo", "dia_id": "D2:1", "text": "Here is my poster.",
                               "blip_caption": "A poster reads 'Nothing is Impossible'.",
                               "img_url": "https://example.invalid/poster.png",
                               "has_answer": True, "gold": "PRIVATE_TURN_ANNOTATION"}],
            },
            "observation": {"secret": "PRIVATE_OBSERVATION_NOT_A_SOURCE_TURN"},
            "event_summary": {"secret": "PRIVATE_EVENT_GOLD"},
            "qa": [
                {"question": "What is on the poster?", "answer": f"PRIVATE_REFERENCE_{i}",
                 "category": i, "evidence": ["PRIVATE_EVIDENCE_ID"]}
                for i in range(1, 7)
            ],
        }]

    def test_locomo_source_turns_keep_captions_but_exclude_annotations(self):
        source = self.locomo_fixture()
        before = copy.deepcopy(source)
        corpus, questions, audit = locomo(source)
        serialized = json.dumps(corpus)
        self.assertIn("Nothing is Impossible", serialized)
        self.assertIn("Here is my poster.", serialized)
        self.assertNotIn("PRIVATE_", serialized)
        self.assertNotIn("has_answer", serialized)
        self.assertNotIn('"evidence"', serialized)
        self.assertNotIn('"qa"', serialized)
        turns = corpus["histories"][0]["sessions"][0]["turns"]
        self.assertEqual(turns[0]["id"], "D2:1")
        self.assertEqual(turns[0]["speaker"], "Jo")
        self.assertEqual(questions[0]["gold"], "PRIVATE_REFERENCE_1")
        self.assertEqual(source, before)

    def test_locomo_counts_and_original_question_indices_are_explicit(self):
        corpus, questions, audit = locomo(self.locomo_fixture())
        self.assertEqual(len(corpus["histories"]), 1)
        self.assertEqual(len(questions), 4)
        self.assertEqual(audit["excluded_questions"], 2)
        self.assertEqual(len(questions) + audit["excluded_questions"], 6)
        self.assertEqual([q["qid"] for q in questions], [f"conv-26:{i}" for i in range(4)])
        self.assertEqual([s["session_id"] for s in corpus["histories"][0]["sessions"]],
                         ["session_2", "session_10"])
        self.assertEqual({q["question_type"] for q in questions}, {"1", "2", "3", "4"})
        self.assertEqual({q["group_id"] for q in questions}, {"conv-26"})

    def test_identical_question_texts_across_conversations_keep_distinct_ids(self):
        first = self.locomo_fixture()[0]
        second = copy.deepcopy(first)
        second["sample_id"] = "conv-30"
        _, questions, audit = locomo([first, second])
        self.assertEqual(len({q["qid"] for q in questions}), 8)
        self.assertEqual(len(questions), 8)
        self.assertEqual(audit["excluded_questions"], 4)
        split = make_split(questions)
        self.assertEqual(len(split["groups"]), 2)
        self.assertEqual(len(split["dev"]) + len(split["holdout"]), 8)

    def test_lme_source_turns_exclude_gold_and_turn_level_evidence_flags(self):
        raw = [lme_question("case", [session("I bought a guitar.")])]
        original = copy.deepcopy(raw)
        corpus, questions, audit = longmemeval(raw)
        serialized = json.dumps(corpus)
        self.assertIn("I bought a guitar.", serialized)
        self.assertNotIn("PRIVATE_", serialized)
        self.assertNotIn("has_answer", serialized)
        self.assertNotIn("answer_session_ids", serialized)
        self.assertEqual(questions[0]["question_date"], "2026-12-14")
        self.assertEqual(questions[0]["gold"], "PRIVATE_REFERENCE_case")
        self.assertNotIn("PRIVATE_", json.dumps(public_question(questions[0])))
        self.assertEqual(audit["excluded_questions"], 0)
        self.assertEqual(raw, original)

    def test_lme_shared_sources_form_transitive_groups_even_when_labels_differ(self):
        raw = [
            lme_question("a", [session("Shared first source.")]),
            lme_question("a_abs", [session("Shared first source.", marked=False),
                                   session("Shared second source.")]),
            lme_question("b", [session("Shared second source.", marked=False)]),
            lme_question("independent", [session("Entirely separate history.")]),
        ]
        _, questions, audit = longmemeval(raw)
        groups = {q["qid"]: q["group_id"] for q in questions}
        self.assertEqual(groups["a"], groups["a_abs"])
        self.assertEqual(groups["a"], groups["b"])
        self.assertNotEqual(groups["a"], groups["independent"])
        self.assertEqual(audit["source_groups"], 2)
        self.assertEqual({q["qid"] for q in questions}, {"a", "a_abs", "b", "independent"})
        self.assertEqual(len(questions), len(raw))
        split = make_split(questions)
        self.assertEqual("a" in split["dev"], "a_abs" in split["dev"])
        self.assertEqual("a" in split["dev"], "b" in split["dev"])
        _, reversed_questions, _ = longmemeval(list(reversed(raw)))
        self.assertEqual(groups, {q["qid"]: q["group_id"] for q in reversed_questions})

    def test_lme_mismatched_dates_or_ids_are_not_silently_zipped_away(self):
        valid = lme_question("q", [session("First."), session("Second.")])
        for field in ("haystack_dates", "haystack_session_ids"):
            invalid = copy.deepcopy(valid)
            invalid[field] = invalid[field][:1]
            with self.subTest(field=field), self.assertRaises(ValueError):
                longmemeval([invalid])

    def test_duplicate_dataset_ids_fail_at_question_loading_boundary(self):
        raw = [lme_question("same", [session("One.")]),
               lme_question("same", [session("Two.")])]
        _, questions, _ = longmemeval(raw)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "questions.json"
            path.write_text(json.dumps(questions), encoding="utf-8")
            with self.assertRaises(DataError):
                load_questions(path)

    def test_all_converted_questions_remain_in_failed_run_denominator(self):
        raw = [lme_question("a", [session("A.")]),
               lme_question("b_abs", [session("B.")]),
               lme_question("c", [session("C.")])]
        _, questions, audit = longmemeval(raw)
        rows = [{"qid": questions[0]["qid"], "score": 1, "status": "ok"},
                {"qid": questions[1]["qid"], "score": None, "status": "error"}]
        result = summarize(rows, planned_n=len(questions))
        self.assertEqual(result["planned_n"], 3)
        self.assertEqual(result["operational_score"], 1 / 3)
        self.assertEqual(result["missing_n"], 1)
        self.assertFalse(result["evaluation_valid"])
        self.assertEqual(audit["excluded_questions"], 0)


if __name__ == "__main__":
    unittest.main()

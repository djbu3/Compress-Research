import json
import unittest

from gemma_memory_lab.adapters import beam, longmemeval
from gemma_memory_lab.pipeline import render_items
from gemma_memory_lab.semantics import annotate_item
from gemma_memory_lab.writer import build_memory


class SourceBoundaryTests(unittest.TestCase):
    def test_labelled_repeated_ids_and_future_reports_never_reach_bank(self):
        q = {"question_id": "case_abs", "question_date": "2023/05/30 (Tue) 14:00",
             "question": "What changed?", "answer": "GOLD",
             "haystack_dates": ["2023/05/30 (Tue) " + t for t in ("12:00", "16:00", "13:00")],
             "haystack_session_ids": ["answer_SECRET"] * 3,
             "haystack_sessions": [[{"role": "user", "content": t, "has_answer": True}]
                                   for t in ("first", "FUTURE", "second")]}
        sources, questions, report = longmemeval([q])
        self.assertEqual(report["post_question_sessions_removed"], 1)
        self.assertEqual(questions[0]["qid"], "case_abs")
        bank = build_memory(sources)["banks"][questions[0]["bank_key"]]
        self.assertEqual([it["memory"] for it in bank], ["first", "second"])
        self.assertEqual([it["metadata"]["session"] for it in bank], ["s0", "s2"])
        payload = json.dumps(render_items(bank))
        for marker in ("FUTURE", "answer_SECRET", "case_abs", "has_answer", "GOLD"):
            self.assertNotIn(marker, payload)
        q["haystack_dates"][0] = "unknown"
        with self.assertRaises(ValueError):
            longmemeval([q])

    def test_native_time_anchors_retain_periods(self):
        for value in ("2023/05/30 (Tue) 14:00", "2:00 pm on 30 May, 2023", "May-30-2023"):
            item = {"memory": "I plan to go tomorrow. I was there last month.",
                    "metadata": {"session_date": value}}
            a, b = annotate_item(item)["metadata"]["temporal_annotations"]
            self.assertEqual(a["start"], "2023-05-31")
            self.assertEqual((b["start"], b["end"]), ("2023-04-01", "2023-04-30"))

    def test_beam_exchange_uses_only_sources(self):
        batch = {"turns": [[{"role": "user", "id": 3, "time_anchor": "May-30-2023",
                             "content": "I moved.", "question_type": "SECRET"}]]}
        probes = {"SECRET": [{"question": "Where?", "rubric": ["HIDDEN"], "source_chat_ids": [3]}]}
        doc, questions, _ = beam([batch], probes)
        self.assertNotIn("SECRET", json.dumps(doc))
        self.assertNotIn("HIDDEN", json.dumps(doc))
        self.assertNotIn("SECRET", questions[0]["qid"])
        self.assertEqual(questions[0]["rubric"], ["HIDDEN"])

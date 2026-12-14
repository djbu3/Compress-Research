import json
import unittest

from gemma_memory_lab.adapters import beam, longmemeval
from gemma_memory_lab.diagnostics import labels, measure, summarize_links
from gemma_memory_lab.pipeline import render_items
from gemma_memory_lab.semantics import annotate_item
from gemma_memory_lab.writer import build_memory


class SourceBoundaryTests(unittest.TestCase):
    def test_longmemeval_opaque_occurrences_and_clock_cutoff(self):
        session = [{"role": "user", "content": "Yesterday I left.", "has_answer": True}]
        raw = [{"question_id": "PRIVATE_abs", "question": "When?", "answer": "PRIVATE_GOLD",
                "question_date": "2023/05/30 (Tue) 17:10",
                "haystack_dates": ["2023/05/30 (Tue) 17:11", "2023/05/28 (Sun) 17:11",
                                  "2023/05/30 (Tue) 17:10"],
                "haystack_session_ids": ["answer_PRIVATE"] * 3,
                "haystack_sessions": [[{"role": "user", "content": "FUTURE"}], session, session]}]
        doc, qs, audit = longmemeval(raw)
        self.assertEqual(qs[0]["qid"], "PRIVATE_abs")
        self.assertEqual(audit["post_question_sessions_removed"], 1)
        self.assertEqual(audit["affected_questions"], 1)
        bank = build_memory(doc)["banks"][qs[0]["bank_key"]]
        self.assertEqual([r["metadata"]["session"] for r in bank], ["s1", "s2"])
        self.assertNotEqual(bank[0]["id"], bank[1]["id"])
        payload = json.dumps(render_items(bank))
        for token in ("FUTURE", "answer_", "has_answer", "PRIVATE"):
            self.assertNotIn(token, payload)
        self.assertEqual(labels("longmemeval", raw, qs)["PRIVATE_abs"], {("s1", "0"), ("s2", "0")})
        raw[0]["haystack_dates"][1] = "unknown"
        with self.assertRaises(ValueError):
            longmemeval(raw)

    def test_native_wall_times_preserve_report_and_event_day(self):
        for time, day in (("1:56 pm on 8 May, 2023", "2023-05-07"),
                          ("2023/05/30 (Tue) 17:11", "2023-05-29"),
                          ("April-01-2024", "2024-03-31")):
            item = {"memory": "Yesterday I left.", "metadata": {"session_date": time}}
            md = annotate_item(item)["metadata"]
            self.assertEqual(md["session_date"], time)
            self.assertEqual(md["temporal_annotations"][0]["start"], day)

    def test_beam_read_only_annotations_and_nested_links(self):
        chat = [{"turns": [[{"id": 5, "role": "user", "question_type": "PRIVATE_type",
                            "content": "I left."}]]}]
        probes = {"PRIVATE_ability": [{"question": "When?", "rubric": ["PRIVATE_criterion"],
                                      "source_chat_ids": {"a": [5], "b": [6]}}]}
        doc, qs, _ = beam(chat, probes)
        self.assertNotIn("PRIVATE", json.dumps(doc))
        self.assertEqual(qs[0]["rubric"], ["PRIVATE_criterion"])
        refs = labels("beam", (chat, probes), qs)[qs[0]["qid"]]
        self.assertEqual(refs, {(None, "5"), (None, "6")})
        bank = build_memory(doc)["banks"][qs[0]["bank_key"]]
        self.assertEqual(measure(refs, "beam", bank, {})["status"], "source_gap")

    def test_conditional_denominator_never_counts_absent_or_malformed_refs(self):
        raw = [{"qa": [{"evidence": ["D1:1; D2:1"]}, {"evidence": ["D"]}, {"evidence": []}]}]
        refs = labels("locomo", raw, [])
        self.assertEqual(refs["conversation-0:0"], {(None, "D1:1"), (None, "D2:1")})
        rows = [measure(r, "locomo", [], {}) for r in refs.values()]
        report = summarize_links(rows)
        self.assertEqual(report["planned"], 3)
        self.assertEqual(report["status"], {"unmarked": 1, "malformed": 1, "source_gap": 1})
        self.assertEqual(report["arms"], {})


class ExposureTests(unittest.TestCase):
    def test_changed_ids_and_whitespace_still_overlap(self):
        from tools.audit_sources import audit, inventory

        def sample(group, text):
            return {"histories": [{"group_id": group, "sessions": [
                {"turns": [{"text": text, "speaker": group}]}]}]}

        ref = inventory(sample("old", "Went to the park."))
        candidate = inventory(sample("new", "went to  THE PARK."))
        self.assertEqual(audit(candidate, [ref])["shared_session_texts"], 1)
        self.assertEqual(audit(candidate, [ref])["shared_group_ids"], 0)
        with self.assertRaises(ValueError):
            inventory(sample("old", "missing"), {"unavailable"})

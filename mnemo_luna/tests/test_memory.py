import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import httpx

from mnemo_luna import Config, Memory
from mnemo_luna.demo import MESSAGES, QUESTION, extraction_fixture
from mnemo_luna.memory import DistillationError, ExtractionError
from mnemo_luna.store import StoreError
from mnemo_luna.transport import ChatClient


class MemoryIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"OPENROUTER_API_KEY": "unit-test-placeholder"})
        self.env.start()
        self.requests = []
        self.response_transform = None
        self.fact_transform = None
        self.bad_distill = False
        self.answer_text = "Three notebooks on 2026-12-14. [demo::turn:d3]"
        self.memory = Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}},
                             client=ChatClient(transport=httpx.MockTransport(self.handler)))

    def tearDown(self):
        self.memory.close()
        self.env.stop()

    def handler(self, request):
        body = json.loads(request.content)
        self.requests.append(body)
        system = body["messages"][0]["content"]
        if system.startswith("Extract"):
            conversation = json.loads(body["messages"][1]["content"].split("\nConversation:\n", 1)[1])
            prefix = conversation["transcript"][0]["id"].rsplit(":", 1)[0] + ":"
            payload = extraction_fixture(prefix)
            if self.fact_transform:
                payload = self.fact_transform(payload)
            content = json.dumps(payload)
        elif system.startswith("Prepare"):
            content = json.dumps({"brief": "Three notebooks, corrected from two. [demo::turn:d3]",
                                  "source_ids": ["invented" if self.bad_distill else "demo::turn:d3"],
                                  "uncertainties": []})
        else:
            content = self.answer_text
        data = {"id": "fake-response", "model": body["model"], "provider": "fixture",
                "choices": [{"finish_reason": "stop", "message": {"content": content}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
        if self.response_transform:
            data = self.response_transform(data)
        return httpx.Response(200, json=data)

    def add(self, sid="demo", when="2026-12-15", **kwargs):
        return self.memory.add(MESSAGES, "u", when, sid, **kwargs)

    def test_one_write_then_one_reader_call_without_distill(self):
        add = self.add()
        result = self.memory.answer(QUESTION, "u", distill=False)
        self.assertEqual(add["generation_requests"], 1)
        self.assertEqual(result["generation_requests"], 1)
        self.assertEqual([r["model"] for r in self.requests], ["openai/gpt-6-luna", "openai/gpt-4o-mini"])
        self.assertEqual(result["citation_status"], "references_present")
        self.assertEqual(len(self.memory.store.receipts("u")), 2)

    def test_optional_distill_adds_exactly_one_luna_call(self):
        self.add()
        result = self.memory.answer(QUESTION, "u", distill=True)
        self.assertEqual(result["generation_requests"], 2)
        self.assertEqual([r["model"] for r in self.requests],
                         ["openai/gpt-6-luna", "openai/gpt-6-luna", "openai/gpt-4o-mini"])
        distill_input = self.requests[1]["messages"][1]["content"]
        self.assertIn("Event time: 2026-12-14", distill_input)
        self.assertIn("corrects", distill_input)
        reader_input = self.requests[2]["messages"][1]["content"]
        for message in MESSAGES:
            self.assertIn(message["content"], reader_input)
        self.assertIn("Original retrieved sources", result["reader_context"])

    def test_invalid_distill_stops_before_reader_without_retry(self):
        self.add()
        self.bad_distill = True
        with self.assertRaises(DistillationError):
            self.memory.answer(QUESTION, "u", distill=True)
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(self.memory.store.receipts("u")[-1]["status"], "invalid_output")

    def test_idempotent_ingestion_reuses_memory_without_generation(self):
        self.add()
        again = self.add()
        self.assertTrue(again["reused"])
        self.assertEqual(again["generation_requests"], 0)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(len(self.memory.store.sessions("u")), 1)

    def test_changed_source_same_id_is_an_error(self):
        self.add()
        messages = copy.deepcopy(MESSAGES)
        messages[0]["content"] += " Extra."
        with self.assertRaises(StoreError):
            self.memory.add(messages, "u", "2026-12-15", "demo")
        self.assertEqual(len(self.requests), 1)

    def test_changed_extractor_identity_does_not_silently_reuse_old_run(self):
        self.add()
        self.memory.config.extractor.revision = "different-revision"
        with self.assertRaises(StoreError):
            self.add()
        self.assertEqual(len(self.requests), 1)

    def test_identical_text_in_separate_sessions_is_preserved(self):
        self.add("s1")
        self.add("s2")
        sessions = self.memory.store.sessions("u")
        self.assertEqual(len(sessions), 2)
        ids = [f["id"] for s in sessions for f in s["facts"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(self.requests), 2)

    def test_users_never_share_stored_facts(self):
        self.add()
        result = self.memory.answer(QUESTION, "another-user")
        self.assertEqual(result["generation_requests"], 0)
        self.assertNotIn("three notebooks", result["context"])

    def test_benchmark_metadata_never_enters_extraction(self):
        messages = copy.deepcopy(MESSAGES)
        messages[0].update(gold="EVAL_GOLD_CANARY", has_answer=True,
                           metadata={"reference": "PRIVATE_EVAL_CANARY"})
        self.memory.add(messages, "u", "2026-12-15", "demo")
        sent = json.dumps(self.requests)
        self.assertNotIn("EVAL_GOLD_CANARY", sent)
        self.assertNotIn("PRIVATE_EVAL_CANARY", sent)

    def test_invalid_quote_fails_one_call_and_keeps_raw_without_cache(self):
        def invalid(payload):
            payload["facts"][0]["evidence"][0]["source_id"] = "nonexistent"
            return payload
        self.fact_transform = invalid
        with self.assertRaises(ExtractionError):
            self.add()
        self.assertEqual(len(self.requests), 1)
        saved = self.memory.store.sessions("u")[0]
        self.assertEqual(saved["extraction_status"], "failed")
        self.assertEqual(saved["facts"], [])
        self.assertEqual(saved["turns"][0]["content"], MESSAGES[0]["content"])
        self.assertEqual(self.memory.store.db.execute("SELECT COUNT(*) FROM cache").fetchone()[0], 0)
        with self.assertRaises(StoreError):
            self.add()
        self.assertEqual(len(self.requests), 1)
        self.fact_transform = None
        self.add(retry_failed=True)
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(self.memory.store.sessions("u")[0]["extraction_status"], "ready")

    def test_malformed_extraction_json_not_repaired_by_another_call(self):
        def invalid(data):
            data["choices"][0]["message"]["content"] = '{"facts":'
            return data
        self.response_transform = invalid
        with self.assertRaises(ExtractionError):
            self.add()
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(self.memory.store.sessions("u")[0]["extraction_status"], "failed")

    def test_truncated_generation_not_accepted_as_extraction(self):
        def truncated(data):
            data["choices"][0]["finish_reason"] = "length"
            return data
        self.response_transform = truncated
        with self.assertRaises(ExtractionError):
            self.add()
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(self.memory.store.receipts("u")[0]["status"], "failed")

    def test_raw_import_can_be_promoted_by_one_extraction(self):
        self.memory.import_raw(MESSAGES, "u", "2026-12-15", "demo")
        self.assertEqual(len(self.requests), 0)
        self.assertIn("Correction:", self.memory.build_context(QUESTION, "u"))
        self.add()
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(len(self.memory.store.sessions("u")[0]["facts"]), 3)

    def test_missing_date_is_unknown_and_excluded_by_cutoff(self):
        self.add(when=None)
        stored = self.memory.store.sessions("u")[0]
        self.assertIsNone(stored["reported_at"])
        self.assertIsNone(stored["facts"][0]["event_time"]["start"])
        result = self.memory.answer(QUESTION, "u", as_of="2026-12-31")
        self.assertEqual(result["generation_requests"], 0)
        self.assertEqual(len(self.requests), 1)

    def test_future_report_never_reenters_through_sources(self):
        self.add()
        result = self.memory.answer(QUESTION, "u", as_of="2026-12-14", distill=True)
        self.assertEqual(result["generation_requests"], 0)
        self.assertEqual(result["trace"]["excluded_future_sessions"], ["demo"])
        self.assertNotIn("Correction:", result["context"])

    def test_empty_store_does_not_call_a_model(self):
        result = self.memory.answer(QUESTION, "u", distill=True)
        self.assertEqual(result["generation_requests"], 0)
        self.assertEqual(self.requests, [])

    def test_read_only_retrieval_does_not_generate(self):
        self.add()
        self.memory.search(QUESTION, "u")
        self.memory.build_context(QUESTION, "u")
        self.assertEqual(len(self.requests), 1)

    def test_unknown_reader_citation_flagged_without_retry(self):
        self.add()
        self.answer_text = "Three notebooks. [invented]"
        result = self.memory.answer(QUESTION, "u")
        self.assertEqual(result["citation_status"], "invalid_ids")
        self.assertEqual(result["invalid_citations"], ["invented"])
        self.assertEqual(len(self.requests), 2)

    def test_state_time_and_quantity_survive_reload(self):
        with tempfile.TemporaryDirectory() as td:
            config = {"storage": {"path": str(Path(td) / "memory.sqlite3")}, "embeddings": {"enabled": False}}
            with Memory(config, client=self.memory.client) as first:
                first.add(MESSAGES, "u", "2026-12-15", "demo")
            with Memory(config, client=self.memory.client) as second:
                again = second.add(MESSAGES, "u", "2026-12-15", "demo")
                self.assertTrue(again["reused"])
                saved = second.store.sessions("u")[0]
                self.assertEqual(saved["facts"][1]["quantity"]["value"], "3")
                self.assertEqual(saved["facts"][2]["event_time"]["precision"], "month")
                self.assertEqual(saved["facts"][2]["event_time"]["end"], "2027-01-31")
        self.assertEqual(len(self.requests), 1)

    def test_pending_session_requires_explicit_recovery(self):
        self.add()
        self.memory.store.db.execute("UPDATE sessions SET status='pending'")
        self.memory.store.db.commit()
        with self.assertRaises(StoreError):
            self.add(retry_failed=True)
        self.memory.store.recover_pending("u", "demo")
        # Cached validated extraction can complete after an interrupted write without another API call.
        recovered = self.add(retry_failed=True)
        self.assertEqual(recovered["generation_requests"], 0)
        self.assertEqual(len(self.requests), 1)

    def test_unknown_config_field_and_string_boolean_are_errors(self):
        with self.assertRaises(ValueError):
            Config.from_dict({"retrieval": {"distill_k": 160}})
        with self.assertRaises(ValueError):
            Config.from_dict({"use_distill": "false"})


if __name__ == "__main__":
    unittest.main()

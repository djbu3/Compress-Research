from copy import deepcopy
import json
import unittest

from gemma_memory_lab.writer import build_memory


class FakeClient:
    def __init__(self, produce):
        self.produce, self.calls = produce, []

    def chat(self, messages, response_json=False):
        self.calls.append(deepcopy(messages))
        assert response_json is True
        payload = json.loads(messages[1]["content"])
        data = self.produce(payload)
        if isinstance(data, Exception):
            raise data
        return {"content": json.dumps(data), "model": "test-gemma-4b",
                "finish_reason": "stop", "usage": {"prompt_tokens": 1}}


def source_doc():
    return {"histories": [{"bank_key": "history-1", "group_id": "source-group-1",
                           "sessions": [{"session_id": "S1", "date": "2026-12-14",
                                         "turns": [{"id": "t1", "speaker": "Joo", "role": "user",
                                                    "text": "I own a piano.",
                                                    "caption": "A piano beside a red chair."}]}]}]}


def fact_from(source, **extra):
    return {"text": source["text"], "source_ids": [source["id"]],
            "quotes": [{"source_id": source["id"], "text": source["text"]}],
            "subject": "Joo", "source_speaker": source["speaker"],
            "status": "reported", **extra}


class MemoryWriterTests(unittest.TestCase):
    def test_raw_mode_retains_sources_and_does_not_claim_extraction(self):
        document = source_doc()
        original = deepcopy(document)
        result = build_memory(document)
        self.assertEqual(document, original)
        self.assertEqual([item["memory"] for item in result["banks"]["history-1"]],
                         ["I own a piano.", "A piano beside a red chair."])
        self.assertEqual(result["reports"]["mode"], "raw")
        self.assertFalse(result["reports"]["extraction_requested"])
        self.assertIsNone(result["reports"]["extraction_complete"])
        self.assertEqual(result["reports"]["histories"]["history-1"]["sessions"][0]["status"],
                         "source_only_requested")

    def test_bank_key_cannot_escape_output_directory(self):
        for key in ("../outside", "/tmp/outside", "a\\outside", "..", "", "a\x00b"):
            document = source_doc()
            document["histories"][0]["bank_key"] = key
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "safe filename"):
                build_memory(document)

    def test_good_fact_preserves_sources_semantics_and_provenance(self):
        document = source_doc()
        original = deepcopy(document)
        client = FakeClient(lambda p: {"facts": [fact_from(p["sources"][0], entity_id="piano-1")],
                                       "summary": "Joo owns a piano."})
        result = build_memory(document, client)
        bank = result["banks"]["history-1"]
        self.assertEqual(document, original)
        self.assertEqual([item["memory"] for item in bank[:2]],
                         ["I own a piano.", "A piano beside a red chair."])
        self.assertEqual(bank[2]["metadata"]["entity_id"], "piano-1")
        self.assertEqual(bank[2]["metadata"]["source_item_ids"], [bank[0]["id"]])
        self.assertEqual(bank[2]["metadata"]["source_refs"][0]["turn_id"], "t1")
        self.assertEqual(bank[3]["metadata"]["grounding_status"], "unverified_derived_summary")
        self.assertTrue(result["reports"]["extraction_complete"])
        self.assertEqual(result["reports"]["histories"]["history-1"]["sessions"][0]
                         ["extraction_response"]["model"], "test-gemma-4b")

    def test_bad_citation_keeps_all_sources_and_reports_failed_session(self):
        client = FakeClient(lambda p: {"facts": [{"text": "Owns a guitar", "source_ids": ["missing"],
                                                  "quotes": [{"source_id": "missing", "text": "guitar"}]}],
                                       "summary": "Untrusted summary"})
        result = build_memory(source_doc(), client)
        self.assertEqual(len(result["banks"]["history-1"]), 2)
        self.assertFalse(result["reports"]["extraction_complete"])
        self.assertEqual(result["reports"]["totals"]["extraction_failures"], 1)
        self.assertTrue(result["reports"]["source_bank_usable"])

    def test_false_quote_is_not_repaired_by_first_turn(self):
        def produce(payload):
            fact = fact_from(payload["sources"][0])
            fact["quotes"][0]["text"] = "I own a guitar."
            return {"facts": [fact]}
        result = build_memory(source_doc(), FakeClient(produce))
        self.assertEqual(result["reports"]["totals"]["fact_items"], 0)
        self.assertEqual(result["reports"]["totals"]["source_items"], 2)

    def test_caption_is_separate_and_available_to_extractor(self):
        def produce(payload):
            self.assertEqual(payload["sources"][1]["speaker"], "supplied_image_caption")
            return {"facts": [fact_from(payload["sources"][1])]}
        result = build_memory(source_doc(), FakeClient(produce))
        bank = result["banks"]["history-1"]
        self.assertEqual(bank[1]["metadata"]["subtype"], "caption_raw")
        self.assertEqual(bank[2]["metadata"]["source_item_ids"], [bank[1]["id"]])

    def test_repeated_turn_ids_in_different_sessions_have_unique_global_ids(self):
        document = source_doc()
        later = deepcopy(document["histories"][0]["sessions"][0])
        later["session_id"] = "S2"
        document["histories"][0]["sessions"].append(later)
        client = FakeClient(lambda p: {"facts": []})
        first = build_memory(document, client)
        second = build_memory(document, FakeClient(lambda p: {"facts": []}))
        bank = first["banks"]["history-1"]
        self.assertEqual(len({item["id"] for item in bank}), 4)
        self.assertEqual(first["banks"], second["banks"])

    def test_no_benchmark_labels_enter_model_payload(self):
        document = source_doc()
        document["gold"] = "GOLD_SENTINEL"
        document["histories"][0]["question"] = "QUESTION_SENTINEL"
        turn = document["histories"][0]["sessions"][0]["turns"][0]
        turn["has_answer"] = "ANSWER_LABEL_SENTINEL"
        client = FakeClient(lambda p: {"facts": []})
        build_memory(document, client)
        rendered = json.dumps(client.calls)
        self.assertNotIn("GOLD_SENTINEL", rendered)
        self.assertNotIn("QUESTION_SENTINEL", rendered)
        self.assertNotIn("ANSWER_LABEL_SENTINEL", rendered)

    def test_supersedes_is_recorded_but_never_applied(self):
        client = FakeClient(lambda p: {"facts": [fact_from(p["sources"][0], supersedes="unknown-prior")]})
        result = build_memory(source_doc(), client)
        fact = result["banks"]["history-1"][2]
        self.assertFalse(fact["metadata"]["supersession_applied"])
        self.assertEqual(fact["metadata"]["unverified_supersedes"], "unknown-prior")
        self.assertEqual(fact["metadata"]["subtype"], "atomic_fact")

    def test_transport_error_is_explicit_without_exception_body(self):
        client = FakeClient(lambda p: RuntimeError("DO_NOT_LOG_CREDENTIAL_SENTINEL"))
        result = build_memory(source_doc(), client)
        self.assertEqual(len(result["banks"]["history-1"]), 2)
        self.assertNotIn("DO_NOT_LOG_CREDENTIAL_SENTINEL", json.dumps(result))
        self.assertEqual(result["reports"]["extraction_failures"][0]["error_type"], "RuntimeError")

    def test_invalid_source_schema_fails_before_any_api_call(self):
        document = source_doc()
        turns = document["histories"][0]["sessions"][0]["turns"]
        turns.append(deepcopy(turns[0]))
        client = FakeClient(lambda p: {"facts": []})
        with self.assertRaisesRegex(ValueError, "Turn IDs"):
            build_memory(document, client)
        self.assertEqual(client.calls, [])


if __name__ == "__main__":
    unittest.main()

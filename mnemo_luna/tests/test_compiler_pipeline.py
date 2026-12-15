"""Integration of the opt-in historical writer and the two reader paths, all offline."""
from __future__ import annotations

import json
from threading import Event
import unittest

from mnemo_luna import Config, Memory
from mnemo_luna.brief import structured_brief
from mnemo_luna.memory import DistillationError, _brief
from mnemo_luna.transport import APIError, Completion


def config(**switches):
    return {"pipeline": switches, "storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}


def writer_config(history="previous", **options):
    return config(partial_validation=True, span_sources=True, history=history, **options)


def session(sid, text, date="2026-12-14"):
    return {"session_id": sid, "reported_at": date,
            "messages": [{"role": "user", "speaker": "Joo", "content": text,
                          "dia_id": "d:1", "gold": "FORBIDDEN_LABEL", "has_answer": True}]}


def conversation(prompt):
    return json.loads(prompt.split("\nConversation:\n", 1)[1])


def writer_reply(body):
    current = body["current"][0]
    history = body["earlier_context"]
    fact = {"id": "f1", "text": current["text"], "kind": "state", "speech_act": "assertion",
            "status": "reported", "negated": False, "subject": None, "predicate": "reports",
            "object_text": "", "object_entity": None, "quantity": None, "event_id": None,
            "event_time": {"expression": None, "anchor": "unknown"}, "links": [],
            "evidence": [{"span_id": current["id"]}],
            "historical_span_ids": [history[0]["id"]] if history else []}
    return {"entities": [], "facts": [fact], "summary": {"text": "", "evidence": []}}


class Client:
    """A per-worker simulated transport. Each attempted request produces one receipt."""

    def __init__(self, respond):
        self.respond = respond
        self.receipts = []
        self.calls = []

    def complete(self, cfg, messages, *, stage, json_mode=False):
        prompt = messages[-1]["content"]
        self.calls.append((stage, prompt, json_mode))
        receipt = {"stage": stage, "http_requests": 1, "status": "ok"}
        self.receipts.append(receipt)
        try:
            result = self.respond(stage, prompt)
        except APIError:
            receipt["status"] = "failed"
            raise
        return Completion(result if isinstance(result, str) else json.dumps(result), receipt)


class WriterIntegration(unittest.TestCase):
    def test_parallel_completion_order_cannot_change_context_or_observation_order(self):
        # Force B to complete its model response before A without sleeping.
        b_replied = Event()
        completed = []
        clients = []

        def reply(stage, prompt):
            body = conversation(prompt)
            sid = body["current"][0]["source_id"].split("::")[0]
            if sid == "A" and not b_replied.wait(5):
                raise AssertionError("Writer jobs are accidentally serialized")
            completed.append(sid)
            if sid == "B":
                b_replied.set()
            return writer_reply(body)

        def factory():
            client = Client(reply)
            clients.append(client)
            return client

        rows = [session("A", "Old setting. Second sentence."),
                session("B", "I changed it.", "2026-12-15")]
        with Memory(writer_config(compiler=True), client=Client(self.fail)) as memory:
            results = memory.add_many(rows, "owner", workers=2, client_factory=factory)
            self.assertEqual(completed, ["B", "A"])
            self.assertEqual([r["session"] for r in results], ["A", "B"])
            self.assertEqual([r["generation_requests"] for r in results], [1, 1])
            self.assertEqual(len(clients), 2)
            self.assertEqual([len(c.receipts) for c in clients], [1, 1])
            self.assertEqual(memory.client.receipts, [])
            self.assertEqual(len(memory.store.receipts("owner")), 2)
            saved = memory.store.sessions("owner")
            self.assertEqual([s["session_id"] for s in saved], ["A", "B"])
            self.assertEqual(saved[0]["provenance"]["history_source_ids"], [])
            self.assertEqual(saved[1]["provenance"]["history_source_ids"], ["A::turn:d%3A1"])
            new = saved[1]["facts"][0]
            self.assertEqual(new["source_ids"], ["B::turn:d%3A1"])
            self.assertEqual(new["historical_evidence"], [
                {"source_id": "A::turn:d%3A1", "quote": "Old setting. "}])
            bundle = memory.search("changed", "owner", limit=1)
            self.assertEqual(bundle["trace"]["historical_context_source_ids"], ["A::turn:d%3A1"])
            self.assertEqual(len(bundle["facts"]), 1)
            self.assertNotIn("changed", memory.build_context("setting", "owner", as_of="2026-12-14"))
            reused = memory.add_many(rows, "owner", workers=2, client_factory=factory)
            self.assertTrue(all(r["reused"] and not r["generation_requests"] for r in reused))
            self.assertEqual(len(completed), 2)

    def test_prompt_catalog_omits_foreign_future_undated_and_label_data(self):
        for mode in ("previous", "retrieve"):
            with self.subTest(mode=mode):
                client = Client(lambda stage, prompt: writer_reply(conversation(prompt)))
                with Memory(writer_config(mode), client=client) as memory:
                    memory.import_raw("redis OTHER_USER", "other", "2026-11-01", "A")
                    rows = [session("A", "redis 어제.\n  두 번째!"),
                            session("U", "redis UNDATED", None),
                            session("F", "redis FUTURE_DATE", "2027-05-02"),
                            session("B", "redis CURRENT"),
                            session("C", "redis LATER_POSITION")]
                    memory.add_many(rows, "owner")
                    stage, prompt, json_mode = client.calls[3]
                    self.assertEqual((stage, json_mode), ("extract", True))
                    body = conversation(prompt)
                    history = body["earlier_context"]
                    self.assertEqual("".join(s["text"] for s in history), rows[0]["messages"][0]["content"])
                    self.assertEqual({s["source_id"] for s in history}, {"A::turn:d%3A1"})
                    self.assertEqual(body["current"][0]["text"], "redis CURRENT")
                    self.assertEqual(history[0]["speaker"], "Joo")
                    self.assertEqual(history[0]["role"], "user")
                    self.assertIn("span_id", prompt)
                    self.assertNotIn("FORBIDDEN_LABEL", prompt)
                    self.assertNotRegex(prompt, "FUTURE_DATE|LATER_POSITION|OTHER_USER|UNDATED")

    def test_historical_reference_in_main_evidence_cannot_create_a_new_fact(self):
        def wrong(stage, prompt):
            body = conversation(prompt)
            response = writer_reply(body)
            response["facts"][0]["evidence"][0]["span_id"] = body["earlier_context"][0]["id"]
            return response

        with Memory(writer_config(), client=Client(wrong)) as memory:
            memory.import_raw("The older order.", "owner", "2026-12-13", "old")
            result = memory.add("A new order.", "owner", "2026-12-14", "new")
            self.assertEqual((result["status"], result["facts"], result["generation_requests"]),
                             ("raw", 0, 1))
            saved = memory.store.sessions("owner")[-1]
            self.assertEqual(saved["extraction_status"], "failed")
            self.assertEqual(saved["turns"][0]["content"], "A new order.")
            self.assertEqual(saved["facts"], [])
            self.assertEqual(len(memory.store.receipts("owner")), 1)

    def test_malformed_response_does_not_prevent_next_independent_extraction(self):
        def reply(stage, prompt):
            body = conversation(prompt)
            return "{" if body["current"][0]["text"] == "First" else writer_reply(body)

        with Memory(writer_config(), client=Client(reply)) as memory:
            rows = [session("A", "First"), session("B", "Second")]
            results = memory.add_many(rows, "owner")
            self.assertEqual([r["status"] for r in results], ["failed", "full"])
            self.assertEqual(results[0]["error_type"], "JSONDecodeError")
            self.assertEqual(results[0]["generation_requests"], 1)
            self.assertEqual([r["status"] for r in memory.store.receipts("owner")], ["invalid_output", "ok"])
            self.assertEqual(memory.store.sessions("owner")[1]["facts"][0]["historical_evidence"][0]["quote"],
                             "First")
            again = memory.add_many(rows + [session("C", "Third")], "owner")
            self.assertEqual([r["generation_requests"] for r in again], [0, 0, 1])
            self.assertEqual(again[0]["status"], "failed")
            self.assertEqual(len(memory.client.calls), 3)

    def test_invalid_batch_and_configuration_never_call_a_model(self):
        for options in ({"history": "previous"}, {"span_sources": True}, {"history_k": True},
                        {"refocus": "true"}, {"history": "future"}, {"compiler": 1}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                Config.from_dict(config(**options))
        with Memory(writer_config(), client=Client(self.fail)) as memory:
            row = session("A", "First")
            for rows, workers in (([row, row], 1), ([row], False), ([row], 2),
                                  ([row, session("B", "Second", date="bad-date")], 1)):
                with self.assertRaises(ValueError):
                    memory.add_many(rows, "owner", workers=workers)
            self.assertEqual(memory.store.sessions("owner"), [])
            self.assertEqual(memory.client.calls, [])


class BriefIntegration(unittest.TestCase):
    def test_demo_respects_span_format(self):
        from mnemo_luna.demo import FixtureClient, MESSAGES
        with Memory(writer_config(compiler=True, lexical=True), client=FixtureClient()) as memory:
            result = memory.add(MESSAGES, "demo", "2026-12-15", "demo")
            self.assertEqual((result["status"], result["facts"], result["generation_requests"]),
                             ("full", 3, 0))

    query = "Which book?"
    source = "A::turn:t0"
    other = "A::turn:t1"

    def valid(self):
        return {"task": "recall", "direct": [{"claim": "Read a book", "source_ids": [self.source]}],
                "related": [{"claim": "Second book", "source_ids": [self.other]}],
                "conflicts": [], "missing": ["Publication year"]}

    def reader(self, brief, **switches):
        def reply(stage, prompt):
            if stage == "distill":
                if isinstance(brief, Exception):
                    raise brief
                return brief
            return f"Book [source IDs: {self.source}; {self.other}]"

        memory = Memory(config(**switches), client=Client(reply))
        self.addCleanup(memory.close)
        memory.import_raw([{"content": "I read a book."}, {"content": "Another book."}],
                          "owner", "2026-04-01", "A")
        return memory

    def test_structured_brief_and_refocus_keep_two_calls_and_source_appendix(self):
        payload = self.valid()
        memory = self.reader(payload, structured_brief=True, refocus=True, normalize_citations=True)
        result = memory.answer(self.query, "owner", distill=True)
        self.assertEqual((result["distillation_status"], result["citation_status"]), ("valid", "references_present"))
        self.assertEqual(result["brief"]["structured"], payload)
        self.assertEqual(result["brief"]["source_ids"], [self.source, self.other])
        self.assertEqual(result["generation_requests"], 2)
        self.assertEqual([(stage, mode) for stage, _, mode in memory.client.calls],
                         [("distill", True), ("answer", False)])
        for term in ("Direct support", "Related evidence only", "Publication year", "I read a book."):
            self.assertIn(term, result["reader_context"])
        self.assertTrue(memory.client.calls[-1][1].endswith(self.query))
        self.assertEqual(memory.answer(self.query, "owner", distill=False)["generation_requests"], 1)
        self.assertEqual(memory.answer(self.query, "other", distill=True)["generation_requests"], 0)
        self.assertEqual(len(memory.client.calls), 3)

    def test_invalid_brief_is_never_forwarded_and_never_retried(self):
        bad = self.valid()
        bad["direct"] = [{"claim": "UNSUPPORTED_CLAIM", "source_ids": ["other::turn:t1"]}]
        bad_plan = {**self.valid(), "calculations":[{"operation":"date_difference",
                                                    "left":"missing", "right":"invalid"}]}
        for value in (bad, "{invalid JSON", bad_plan):
            with self.subTest(value=value):
                memory = self.reader(value, structured_brief=True, direct_on_invalid_brief=True)
                result = memory.answer(self.query, "owner", distill=True)
                self.assertIsNone(result["brief"])
                self.assertEqual(result["distillation_status"], "invalid_brief_direct")
                self.assertEqual(result["reader_context"], result["context"])
                self.assertNotIn("UNSUPPORTED_CLAIM", memory.client.calls[1][1])
                self.assertEqual(result["generation_requests"], 2)
                self.assertEqual(result["receipts"][0]["status"], "invalid_output")
        strict = self.reader(bad, structured_brief=True)
        with self.assertRaises(DistillationError):
            strict.answer(self.query, "owner", distill=True)
        self.assertEqual(len(strict.client.calls), 1)

    def test_transport_failure_does_not_trigger_content_fallback(self):
        memory = self.reader(APIError("offline"), structured_brief=True, direct_on_invalid_brief=True)
        with self.assertRaises(APIError):
            memory.answer(self.query, "owner", distill=True)
        self.assertEqual(len(memory.client.calls), 1)
        self.assertEqual(memory.store.receipts("owner")[0]["status"], "failed")

    def test_structured_records_reject_unsupported_or_embedded_sources(self):
        base = self.valid()
        known = {self.source, self.other}
        for overrides in ({"direct": [{"claim": "A", "source_ids": []}]},
                          {"direct": [{"claim": "A [other::turn:t1]", "source_ids": [self.source]}]},
                          {"missing": ["Not available [other::turn:t1]"]},
                          {"direct": [], "related": [], "missing": []},
                          {"conflicts": [{"claim": "B", "source_ids": ["A::fact:f1"]}]}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                structured_brief({**base, **overrides}, known)

    def test_legacy_normalization_keeps_membership_and_declaration_checks(self):
        ids = [self.source, self.other]
        payload = {"brief": f"Both books [Source IDs: {self.source}; {self.other}]",
                   "source_ids": ids, "uncertainties": []}
        with self.assertRaises(DistillationError):
            _brief(payload, set(ids), normalize=False)
        for invalid in ({"source_ids": [self.source]}, {"brief": f"[{self.source}; other::turn:x]"},
                        {"uncertainties": ["Missing [source ID: wrong::turn:t0]"]}):
            with self.assertRaises(DistillationError):
                _brief({**payload, **invalid}, set(ids), normalize=True)
        memory = self.reader(payload, normalize_citations=True)
        result = memory.answer(self.query, "owner", distill=True)
        self.assertEqual(result["brief"], payload)
        self.assertEqual(result["citation_status"], "references_present")


if __name__ == "__main__":
    unittest.main()

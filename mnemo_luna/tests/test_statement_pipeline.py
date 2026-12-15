"""Production-path regressions for source-backed semantics, not model accuracy."""
from copy import deepcopy
import json
import unittest

from mnemo_luna import Config, Memory
from mnemo_luna.context import render_context, render_statement_annotations
from mnemo_luna.retrieval import build_items, retrieve
from mnemo_luna.schema import validate_extraction
from mnemo_luna.transport import Completion, digest
from test_statement_schema import statement_fixture


def session_fixture():
    turns, payload = statement_fixture()
    extracted = validate_extraction(payload, turns, "scope", "2026-12-15")
    return {"session_id": "scope", "reported_at": "2026-12-15", "turns": turns, **extracted}


class RecordedClient:
    """Fixed outputs with HTTP-shaped receipts; never a model-quality score."""
    def __init__(self):
        self.receipts, self.calls = [], []

    def complete(self, cfg, messages, *, stage, json_mode=False):
        self.calls.append({"stage": stage, "messages": deepcopy(messages), "model": cfg.model})
        if stage == "extract":
            _, payload = statement_fixture()
            text = json.dumps(payload)
        elif stage == "distill":
            # Intentionally omit conditions/scope: the source-linked appendix
            # must still preserve them for the reader.
            text = json.dumps({"brief": "Use PostgreSQL. [scope::turn:t2]",
                               "source_ids": ["scope::turn:t2"], "uncertainties": []})
        else:
            text = "Only for analytics, if the migration passes. [scope::turn:t2]"
        receipt = {"stage": stage, "status": "mocked", "http_requests": 1,
                   "requested_model": cfg.model, "request_sha256": digest(messages)}
        self.receipts.append(receipt)
        return Completion(text, receipt)


class StatementPipelineTests(unittest.TestCase):
    def bundle(self):
        return {**retrieve([session_fixture()], "conditionally", k=1, neighbor_turns=0), "user_id": "u"}

    def test_recovery_includes_antecedent_and_scope_without_neighbors(self):
        bundle = self.bundle()
        self.assertEqual(len(bundle["items"]), 1)
        self.assertEqual([s["id"] for s in bundle["sources"]],
                         ["scope::turn:t0", "scope::turn:t1", "scope::turn:t2"])
        self.assertEqual(len(bundle["facts"]), 1)
        self.assertEqual(bundle["trace"]["neighbor_source_ids"], [])
        self.assertEqual(bundle["trace"]["statement_context_source_ids"],
                         ["scope::turn:t0", "scope::turn:t1", "scope::turn:t2"])
        self.assertFalse(bundle["trace"]["evidence_exhaustive"])

    def test_new_annotations_do_not_change_search_text_or_ranking(self):
        session = session_fixture()
        legacy = deepcopy(session)
        for fact in legacy["facts"]:
            for key in ("speech_act", "qualifiers", "context_evidence", "context_source_ids", "reporters"):
                fact.pop(key, None)
        self.assertEqual(build_items([session]), build_items([legacy]))
        before = retrieve([legacy], "conditionally", k=1, neighbor_turns=0)
        after = retrieve([session], "conditionally", k=1, neighbor_turns=0)
        self.assertEqual(before["items"], after["items"])
        self.assertEqual(len(before["sources"]), 1)
        self.assertEqual(len(after["sources"]), 3)

    def test_rendering_arms_have_same_original_dialogue(self):
        bundle = self.bundle()
        frozen = deepcopy(bundle)
        control = render_context(bundle, "Which database?", include_statement_annotations=False)
        treatment = render_context(bundle, "Which database?", include_statement_annotations=True)
        marker = "## Original source dialogue"
        self.assertEqual(control.split(marker)[1], treatment.split(marker)[1])
        self.assertNotIn("Speech act:", control)
        self.assertIn("Speech act: request", treatment)
        self.assertIn("Scope: Only the analytics service.", treatment)
        self.assertIn("Condition: The migration must pass.", treatment)
        self.assertIn("Required interpretation context [scope::turn:t0]", treatment)
        self.assertEqual(bundle, frozen)

    def test_main_reporter_stays_user_when_context_speaker_is_assistant(self):
        text = render_statement_annotations(self.bundle())
        reporter_line = next(line for line in text.splitlines() if "Reported by:" in line)
        self.assertIn("Joo (role: user)", reporter_line)
        self.assertNotIn("Assistant", reporter_line)

    def test_missing_context_fails_in_both_rendering_arms(self):
        bundle = self.bundle()
        bundle["sources"] = [s for s in bundle["sources"] if s["id"] != "scope::turn:t0"]
        for mode in (False, True):
            with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, "missing context"):
                render_context(bundle, "Which database?", include_statement_annotations=mode)

    def test_modified_context_quote_fails_before_model_call(self):
        bundle = self.bundle()
        bundle["sources"][0]["content"] = "Different text."
        client = RecordedClient()
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}, client=client) as memory:
            with self.assertRaisesRegex(ValueError, "context quote"):
                memory.answer_bundle("Which database?", bundle, "u")
        self.assertEqual(client.calls, [])

    def test_context_source_from_another_session_is_rejected(self):
        session = session_fixture()
        other = deepcopy(session)
        other["session_id"] = "future"
        other["reported_at"] = "2026-12-16"
        session["facts"][0]["context_source_ids"].append("future::turn:t0")
        with self.assertRaisesRegex(ValueError, "missing context"):
            retrieve([session, other], "conditionally", k=1, as_of="2026-12-15")

    def test_cutoff_excludes_entire_future_claim_and_context(self):
        session = session_fixture()
        bundle = retrieve([session], "PostgreSQL", as_of="2026-12-14")
        self.assertEqual(bundle["facts"], [])
        self.assertEqual(bundle["sources"], [])
        self.assertEqual(bundle["trace"]["excluded_future_sessions"], ["scope"])

    def test_one_extraction_then_one_reader_with_no_semantic_model_step(self):
        client = RecordedClient()
        session = session_fixture()
        messages = [{"role": t["role"], "speaker": t["speaker"], "content": t["content"]}
                    for t in session["turns"]]
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}, client=client) as memory:
            written = memory.add(messages, "u", "2026-12-15", "scope")
            result = memory.answer("Where is PostgreSQL requested?", "u", distill=False)
        self.assertEqual(written["generation_requests"], 1)
        self.assertEqual(result["generation_requests"], 1)
        self.assertEqual([c["stage"] for c in client.calls], ["extract", "answer"])
        self.assertIn("Speech act: request", result["reader_context"])

    def test_distill_omission_does_not_erase_source_qualifications(self):
        client = RecordedClient()
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}, client=client) as memory:
            result = memory.answer_bundle("Which database?", self.bundle(), "u", distill=True)
        self.assertEqual(result["generation_requests"], 2)
        self.assertEqual([c["stage"] for c in client.calls], ["distill", "answer"])
        self.assertEqual([c["model"] for c in client.calls], ["openai/gpt-6-luna", "openai/gpt-4o-mini"])
        self.assertIn("Scope: Only the analytics service.", result["reader_context"])
        self.assertIn("Condition: The migration must pass.", result["reader_context"])
        self.assertIn("You could use PostgreSQL.", result["reader_context"])
        self.assertIn("Original retrieved sources", result["reader_context"])

    def test_matched_bundle_api_does_not_retrieve_or_rewrite_evidence(self):
        client, bundle = RecordedClient(), self.bundle()
        frozen = deepcopy(bundle)
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}, client=client) as memory:
            memory._retrieve = lambda *a, **k: self.fail("Unexpected retrieval")
            control = memory.answer_bundle("Which database?", bundle, "u", statement_annotations=False)
            treatment = memory.answer_bundle("Which database?", bundle, "u", statement_annotations=True)
        self.assertEqual(control["evidence_hash"], treatment["evidence_hash"])
        self.assertEqual(control["generation_requests"], 1)
        self.assertEqual(treatment["generation_requests"], 1)
        self.assertEqual(client.calls[0]["messages"][0], client.calls[1]["messages"][0])
        self.assertEqual(bundle, frozen)

    def test_distill_arms_keep_the_same_fact_scaffold_and_sources(self):
        bundle, client = self.bundle(), RecordedClient()
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}, client=client) as memory:
            control = memory.answer_bundle("Which database?", bundle, "u", distill=True, statement_annotations=False)
            treatment = memory.answer_bundle("Which database?", bundle, "u", distill=True, statement_annotations=True)
        for result in (control, treatment):
            self.assertIn(bundle["facts"][0]["text"], result["reader_context"])
            self.assertIn("status: planned", result["reader_context"])
            self.assertEqual(result["generation_requests"], 2)
        marker = "## Original retrieved sources"
        self.assertEqual(control["reader_context"].split(marker)[1], treatment["reader_context"].split(marker)[1])
        self.assertNotIn("Speech act:", control["reader_context"])
        self.assertIn("Speech act: request", treatment["reader_context"])
        self.assertEqual(control["evidence_hash"], treatment["evidence_hash"])

    def test_configuration_and_method_toggles_are_strict(self):
        with self.assertRaisesRegex(ValueError, "statement_annotations"):
            Config.from_dict({"statement_annotations": "false"})
        client = RecordedClient()
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False},
                     "statement_annotations": False}, client=client) as memory:
            result = memory.answer_bundle("Which database?", self.bundle(), "u")
            self.assertFalse(result["statement_annotations"])
            self.assertNotIn("Speech act:", result["reader_context"])
            with self.assertRaises(ValueError):
                memory.answer_bundle("Which database?", self.bundle(), "u", statement_annotations="false")

    def test_prepared_evidence_cannot_cross_user_scope(self):
        client = RecordedClient()
        with Memory({"storage": {"path": ":memory:"}, "embeddings": {"enabled": False}}, client=client) as memory:
            memory.import_raw("Alice uses PostgreSQL.", "alice", "2026-12-15", "alice-session")
            bundle = memory.search("PostgreSQL", "alice")
            self.assertEqual(bundle["user_id"], "alice")
            with self.assertRaisesRegex(ValueError, "user scope"):
                memory.answer_bundle("Which database?", bundle, "bob")
            bundle.pop("user_id")
            with self.assertRaisesRegex(ValueError, "user scope"):
                memory.answer_bundle("Which database?", bundle, "alice")
        self.assertEqual(client.calls, [])

    def test_temporal_expression_can_come_from_accepted_antecedent(self):
        turns, payload = statement_fixture()
        turns[0]["content"] = "You could use PostgreSQL tomorrow."
        fact = payload["facts"][0]
        fact["context_evidence"] = [{"source_id": turns[0]["id"], "quote": turns[0]["content"]}]
        fact["event_time"] = {"expression": "tomorrow", "anchor": "report_date",
                              "program": {"kind": "shift", "canonical": "tomorrow", "offset": 1, "unit": "day"}}
        normalized = validate_extraction(payload, turns, "scope", "2026-12-15")
        actual = normalized["facts"][0]
        self.assertEqual(actual["event_time"]["start"], "2026-12-16")
        self.assertEqual(actual["reporters"][0]["speaker"], "Joo")
        self.assertEqual(actual["status"], "planned")
        bundle = retrieve([{"session_id": "scope", "reported_at": "2026-12-15",
                            "turns": turns, **normalized}], "conditionally", k=1, neighbor_turns=0)
        self.assertIn("scope::turn:t0", [s["id"] for s in bundle["sources"]])
        self.assertIn("2026-12-16", render_context(bundle, "When?"))


if __name__ == "__main__":
    unittest.main()

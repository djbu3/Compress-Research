"""Inference-boundary and evidence-flow integration checks with fake models.

These tests check executable behavior, not semantic accuracy of a language model.
"""
from __future__ import annotations

from copy import deepcopy
import json
import unittest

from gemma_memory_lab.pipeline import Pipeline


class ScriptedClient:
    def __init__(self, outputs, name="fixture-model"):
        self.outputs = list(outputs)
        self.name = name
        self.calls = []

    def chat(self, messages, response_json=False):
        self.calls.append({"messages": deepcopy(messages), "response_json": response_json})
        if not self.outputs:
            raise AssertionError("Unexpected model call")
        output = self.outputs.pop(0)
        if callable(output):
            output = output(messages, response_json)
        if isinstance(output, Exception):
            raise output
        return {"content": json.dumps(output) if isinstance(output, (dict, list)) else output,
                "model": self.name, "finish_reason": "stop", "usage": {}}


class ScriptedRetriever:
    def __init__(self, mapping):
        self.mapping = mapping
        self.calls = []

    def search(self, query, k):
        self.calls.append((query, k))
        return list(self.mapping.get(query, []))[:k]


def item(identifier, text, **metadata):
    return {"id": identifier, "memory": text,
            "metadata": {"session": "s1", "session_date": "2026-12-14",
                         "subtype": "turn_raw", **metadata}}


def public(question="Which instruments do I own?"):
    return {"qid": "question-1", "question": question, "bank_key": "history-1",
            "group_id": "history-1", "question_date": "2026-12-14"}


def row(source, entity, status="reported", include=True, claim=None):
    return {"entity_id": entity, "event_id": "mention-" + entity,
            "claim": claim or source["memory"], "source_ids": [source["id"]],
            "quotes": [{"source_id": source["id"], "text": source["memory"]}],
            "status": status, "include": include, "in_scope": True}


def count_ledger(rows, completeness="supported"):
    return {"operation": "count", "count_by": "entity_id", "expected_status": ["reported"],
            "completeness": completeness, "conflicts": [], "missing_queries": [], "rows": rows}


class PipelineTests(unittest.TestCase):
    def test_rejects_evaluation_fields_before_any_model_call(self):
        for field in ("gold", "rubric", "question_type", "category", "campaign_answer", "campaign_brief"):
            with self.subTest(field=field):
                core, reader = ScriptedClient([]), ScriptedClient([])
                pipe = Pipeline(core, reader, ScriptedRetriever({}), [])
                with self.assertRaises(ValueError):
                    pipe.run({**public(), field: "EVALUATOR_ONLY"}, "direct")
                self.assertEqual(core.calls + reader.calls, [])

    def test_q0_keeps_original_evidence_when_decomposition_drifts(self):
        question = public()
        bank = [item("piano", "I own a piano."), item("trip", "I visited Kyoto.")]
        retriever = ScriptedRetriever({question["question"]: [0], "travel plans": [1]})
        core = ScriptedClient([{"queries": ["travel plans"]}])
        reader = ScriptedClient(["A piano."])
        result = Pipeline(core, reader, retriever, bank).run(question, "q0")
        self.assertEqual(result["answer"], "A piano.")
        self.assertEqual(result["trace"]["queries"][0], question["question"])
        self.assertEqual(result["trace"]["retrieved_ids"], ["piano", "trip"])
        payload = json.loads(reader.calls[0]["messages"][1]["content"])
        self.assertEqual({x["id"] for x in payload["evidence"]}, {"piano", "trip"})

    def test_invalid_decomposition_is_a_failed_case_without_reader_fallback(self):
        question = public()
        bank = [item("piano", "I own a piano.")]
        for output in ({"queries": []}, {"queries": ["valid", 3]}, ["not-an-object"], "not-json"):
            with self.subTest(output=output):
                core, reader = ScriptedClient([output]), ScriptedClient([])
                pipe = Pipeline(core, reader, ScriptedRetriever({question["question"]: [0]}), bank)
                with self.assertRaises((ValueError, RuntimeError)):
                    pipe.run(question, "q0")
                self.assertEqual(reader.calls, [])

    def test_only_source_metadata_is_rendered(self):
        question = public()
        bank = [item("piano", "I own a piano.", gold="GOLD_ONLY_SENTINEL",
                     question_type="CATEGORY_ONLY_SENTINEL", campaign_score="SCORE_ONLY_SENTINEL")]
        reader = ScriptedClient(["A piano."])
        Pipeline(ScriptedClient([]), reader, ScriptedRetriever({question["question"]: [0]}), bank).run(
            question, "direct")
        sent = json.dumps(reader.calls)
        for marker in ("GOLD_ONLY_SENTINEL", "CATEGORY_ONLY_SENTINEL", "SCORE_ONLY_SENTINEL"):
            self.assertNotIn(marker, sent)

    def test_combined_generates_a_current_brief_and_preserves_raw_evidence(self):
        question = public()
        bank = [item("piano", "I own a piano.")]
        core = ScriptedClient(["Derived brief: owns piano [piano].", {"queries": ["instrument ownership"]}])
        reader = ScriptedClient(["A piano."])
        retriever = ScriptedRetriever({question["question"]: [0], "instrument ownership": [0]})
        result = Pipeline(core, reader, retriever, bank).run(question, "combined")
        self.assertEqual([x["stage"] for x in result["trace"]["calls"]], ["distill", "decompose", "answer"])
        payload = json.loads(reader.calls[0]["messages"][1]["content"])
        self.assertEqual(payload["derived_brief"], "Derived brief: owns piano [piano].")
        self.assertEqual(len(payload["evidence"]), 1)

    def test_validated_count_requires_explicit_semantic_verifier_call(self):
        question = public("How many of the mentioned instruments do I own?")
        bank = [item("piano", "I own a piano."), item("guitar", "I own a guitar."),
                item("plan", "I am considering selling the guitar.")]
        ledger = count_ledger([row(bank[0], "piano"), row(bank[1], "guitar"),
                               row(bank[2], "guitar", status="planned", include=False)])
        core = ScriptedClient([{"queries": ["inventory"]}, ledger,
                               {"approved": True, "issues": [], "missing_queries": []}])
        reader = ScriptedClient(["Two: piano and guitar."])
        result = Pipeline(core, reader, ScriptedRetriever({question["question"]: [0, 1, 2],
                                                           "inventory": [0, 1, 2]}), bank).run(question, "ledger")
        self.assertEqual(result["trace"]["computation"]["value"], 2)
        self.assertEqual([x["stage"] for x in result["trace"]["calls"]],
                         ["decompose", "ledger", "verify", "answer"])
        verifier_payload = json.loads(core.calls[2]["messages"][1]["content"])
        self.assertFalse(verifier_payload["ledger"]["structural_validation"]["semantic_entailment_verified"])
        self.assertEqual(result["trace"]["computation"]["support_level"], "structural_only")

    def test_matching_quote_does_not_override_semantic_rejection(self):
        question = public("Did I sell my guitar?")
        source = item("plan", "I am considering selling the guitar.")
        # Quote exists and schema is valid, but the claimed completion is unsupported.
        ledger = {"operation": "lookup", "expected_status": ["completed"],
                  "completeness": "supported", "conflicts": [],
                  "rows": [row(source, "guitar", status="completed", claim="The guitar was sold.")]}
        core = ScriptedClient([{"queries": ["guitar sale"]}, ledger,
                               {"approved": False, "issues": ["Plan is not a completed sale"], "missing_queries": []}])
        reader = ScriptedClient(["The evidence records only a plan; completion is unknown."])
        result = Pipeline(core, reader, ScriptedRetriever({question["question"]: [0],
                                                           "guitar sale": [0]}), [source]).run(question, "ledger")
        self.assertFalse(result["trace"]["computation"]["supported"])
        payload = json.loads(reader.calls[0]["messages"][1]["content"])
        self.assertFalse(payload["checked_computation"]["supported"])

    def test_fabricated_quote_fails_before_semantic_verification_or_answer(self):
        question = public()
        source = item("piano", "I own a piano.")
        ledger = count_ledger([row(source, "piano")])
        ledger["rows"][0]["quotes"][0]["text"] = "I own three pianos."
        core = ScriptedClient([{"queries": ["inventory"]}, ledger])
        reader = ScriptedClient([])
        with self.assertRaises(ValueError):
            Pipeline(core, reader, ScriptedRetriever({question["question"]: [0], "inventory": [0]}),
                     [source]).run(question, "ledger")
        self.assertEqual(len(core.calls), 2)
        self.assertEqual(reader.calls, [])

    def test_repair_retrieval_expands_explicit_sources_of_newly_found_claims(self):
        question = public()
        bank = [item("piano", "I own a piano."),
                item("guitar_fact", "User owns a guitar.", subtype="atomic_fact", source_item_ids=["guitar_raw"]),
                item("guitar_raw", "I also own a guitar.")]
        first = count_ledger([row(bank[0], "piano")], completeness="incomplete")
        second = count_ledger([row(bank[0], "piano"), row(bank[2], "guitar")])

        def require_source(messages, json_mode):
            payload = json.loads(messages[1]["content"])
            self.assertIn("guitar_raw", {x["id"] for x in payload["evidence"]})
            return second

        core = ScriptedClient([{"queries": ["inventory"]}, first,
                               {"approved": False, "issues": ["Missing guitar source"],
                                "missing_queries": ["guitar status"]}, require_source,
                               {"approved": True, "issues": [], "missing_queries": []}])
        retriever = ScriptedRetriever({question["question"]: [0], "inventory": [0], "guitar status": [1]})
        result = Pipeline(core, ScriptedClient(["Two instruments."]), retriever, bank,
                          {"expand_sources": True, "repair_rounds": 1}).run(question, "ledger")
        self.assertEqual(result["trace"]["computation"]["value"], 2)
        self.assertIn("guitar_raw", result["trace"]["retrieved_ids"])


if __name__ == "__main__":
    unittest.main()

"""Integration checks for the typed program writer, retrieval and context."""
import copy
import unittest

from mnemo_luna.schema import validate_extraction, normalize_turns, ExtractionError
from mnemo_luna.context import render_context, render_temporal_annotations
from mnemo_luna.retrieval import retrieve
from mnemo_luna.demo import extraction_fixture, MESSAGES


class TemporalIntegrationTests(unittest.TestCase):
    def test_multilingual_source_and_extractor(self):
        turns = normalize_turns([{"speaker": "Joo", "content": "어제 I ate pizza."}], "demo")
        payload = extraction_fixture()
        fact = copy.deepcopy(payload["facts"][0])
        fact.update(text="Joo ate pizza yesterday.", predicate="ate", object_entity=None,
                    object_text="pizza", quantity=None, links=[],
                    evidence=[{"source_id": turns[0]["id"], "quote": turns[0]["content"]}],
                    event_time={"expression": "어제", "anchor": "report_date",
                                "program": {"kind": "shift", "canonical": "yesterday", "offset": -1, "unit": "day"}})
        payload.update(facts=[fact], summary={"text": "", "evidence": []},
                       entities=[payload["entities"][0]])
        result = validate_extraction(payload, turns, "demo", "2026-12-15")
        event = result["facts"][0]["event_time"]
        self.assertEqual(event["start"], "2026-12-14")
        self.assertEqual(event["canonical_expression"], "yesterday")
        self.assertEqual(event["expression"], "어제")
        self.assertEqual(event["resolution_method"], "typed_program")
        bundle = retrieve([{"session_id": "demo", "reported_at": "2026-12-15",
                            "turns": turns, **result}], "pizza", k=1, neighbor_turns=0)
        self.assertIn("2026-12-14", render_context(bundle, "pizza"))
        self.assertIn("typed operation", render_temporal_annotations(bundle))

    def test_explicit_local_fact_dependency_retrieves_anchor(self):
        turns = normalize_turns([{"speaker": "Joo", "content": "면접 이틀 전 Seoul trip."},
                                 {"speaker": "Joo", "content": "Interview: 2026-12-18."}], "demo")
        payload = extraction_fixture()
        a, b = copy.deepcopy(payload["facts"][:2])
        for i, f in enumerate((a, b)):
            f.update(object_entity=None, quantity=None, links=[], event_id=None,
                     status="planned", evidence=[{"source_id": turns[i]["id"], "quote": turns[i]["content"]}])
        a.update(text="Seoul trip", predicate="visit", object_text="Seoul",
                 event_time={"expression": "면접 이틀 전", "anchor": "fact", "anchor_fact_id": "f2",
                             "program": {"kind": "shift", "canonical": "two days before interview", "offset": -2, "unit": "day"}})
        b.update(text="Interview", predicate="interview", object_text="Interview",
                 event_time={"expression": "2026-12-18", "anchor": "unknown",
                             "program": {"kind": "absolute", "canonical": "December 18 2026", "year": 2026, "month": 12, "day": 18}})
        payload.update(facts=[a, b], summary={"text": "", "evidence": []},
                       entities=[payload["entities"][0]])
        result = validate_extraction(payload, turns, "demo", "2026-12-15")
        event = result["facts"][0]["event_time"]
        self.assertEqual(event["anchor_fact_id"], "demo::fact:f2")
        self.assertEqual(event["start"], "2026-12-16")
        bundle = retrieve([{"session_id": "demo", "reported_at": "2026-12-15",
                            "turns": turns, **result}], "Seoul", k=1, neighbor_turns=0)
        self.assertEqual(len(bundle["facts"]), 2)
        self.assertEqual(len(bundle["sources"]), 2)
        self.assertIn("anchor fact: demo::fact:f2", render_context(bundle, "Seoul"))

    def test_fixture_now_exercises_typed_programs(self):
        result = validate_extraction(extraction_fixture(), normalize_turns(MESSAGES, "demo"), "demo", "2026-12-15")
        self.assertEqual(result["facts"][0]["event_time"]["resolution_method"], "typed_program")
        self.assertEqual(result["facts"][2]["event_time"]["start"], "2027-01-01")
        self.assertEqual(result["facts"][2]["event_time"]["end"], "2027-01-31")

    def test_program_without_source_expression_fails(self):
        payload = extraction_fixture()
        payload["facts"][0]["event_time"]["expression"] = None
        with self.assertRaises(ExtractionError):
            validate_extraction(payload, normalize_turns(MESSAGES, "demo"), "demo", "2026-12-15")


if __name__ == "__main__":
    unittest.main()

"""Writer normalization and recovery with original, deliberately broken records."""
from copy import deepcopy
import json
import unittest

from mnemo_luna.demo import MESSAGES, extraction_fixture
from mnemo_luna.recovery import recover_extraction, span_catalog, span_schema
from mnemo_luna.schema import ExtractionError, extraction_schema, normalize_turns, validate_extraction


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.turns = normalize_turns(MESSAGES, "demo")
        self.payload = extraction_fixture()
        self.facts = self.payload["facts"]

    def recover(self, **kwargs):
        return recover_extraction(self.payload, self.turns, "demo", "2026-12-15", **kwargs)

    def test_unaltered_source_and_legacy_parity(self):
        before = deepcopy(self.payload)
        expected = validate_extraction(before, self.turns, "demo", "2026-12-15")
        out = self.recover()
        self.assertEqual(out.pop("recovery")["status"], "full")
        for fact in out["facts"]:
            self.assertEqual(fact.pop("historical_evidence"), [])
            self.assertEqual(fact.pop("unresolved_references"), [])
        self.assertEqual(out, expected)
        self.assertEqual(self.payload, before)

    def test_summary_typo_does_not_remove_facts(self):
        self.payload["summary"]["evidence"][0]["quote"] += "."
        out = self.recover()
        self.assertEqual(len(out["facts"]), 3)
        self.assertEqual(out["summary"]["text"], "")
        self.assertEqual(out["recovery"]["status"], "partial")
        self.assertEqual(out["recovery"]["quarantined"][0]["reason"], "quote_mismatch")

    def test_unrelated_fact_does_not_erase_purchase_correction(self):
        self.facts[-1]["evidence"][0]["quote"] = "private invalid quote"
        out = self.recover()
        self.assertEqual([f["quantity"]["value"] for f in out["facts"]], ["2", "3"])
        self.assertEqual(out["facts"][1]["links"][0]["target_fact_id"], "demo::fact:f1")
        self.assertFalse(out["summary"]["text"])
        self.assertEqual(out["recovery"]["facts_rejected"], 1)
        self.assertNotIn("private invalid quote", json.dumps(out))

    def test_unknown_source_quarantines_transitive_dependents(self):
        self.facts[0]["evidence"][0]["source_id"] = "foreign::turn:d1"
        self.facts[-1]["event_time"].update(anchor="fact", anchor_fact_id="f2")
        out = self.recover()
        self.assertEqual(out["facts"], [])
        self.assertEqual(out["entities"], [])
        self.assertEqual(out["recovery"]["status"], "raw")
        self.assertEqual(out["recovery"]["facts_rejected"], 3)

    def test_bad_qualifier_or_antecedent_never_turns_into_unconditional_fact(self):
        for field in ("qualifiers", "context_evidence"):
            with self.subTest(field=field):
                bad = [{"source_id": "demo::turn:d1", "quote": "not stated here"}]
                self.payload = extraction_fixture()
                self.payload["facts"][0][field] = bad if field == "context_evidence" else [
                    {"kind": "condition", "text": "if confirmed", "evidence": bad}]
                out = self.recover()
                self.assertEqual([f["id"] for f in out["facts"]], ["demo::fact:f3"])
                self.assertEqual(out["facts"][0]["status"], "planned")

    def test_invalid_name_only_removes_dependent_facts(self):
        self.payload["entities"][1]["name"] = "nonexistent item"
        out = self.recover()
        self.assertEqual([f["id"] for f in out["facts"]], ["demo::fact:f3"])
        self.assertEqual(len(out["entities"]), 1)

    def test_bad_alias_is_quarantined(self):
        self.payload["entities"][0]["aliases"] = ["unobserved nickname"]
        out = self.recover()
        self.assertEqual(len(out["facts"]), 3)
        self.assertEqual(out["entities"][0]["aliases"], [])
        self.assertEqual(out["recovery"]["quarantined"], [
            {"component": "alias", "index": 0, "reason": "unattested_alias", "alias_index": 0}])

    def test_canonical_name_with_literal_alias_is_supported(self):
        self.payload["entities"][0].update(name="Joo K.", aliases=["Joo", "JJ"])
        out = self.recover()
        self.assertEqual(out["entities"][0]["aliases"], ["Joo"])
        self.assertEqual(out["facts"][0]["subject_name"], "Joo K.")

    def test_attached_korean_case_particles_retain_exact_surface_form(self):
        self.turns = normalize_turns("어제 서울에서 Redis의 설정을 바꿨어요.", "demo")
        self.payload["entities"] = [
            {"id": str(i), "name": name, "kind": "other", "aliases": []}
            for i, name in enumerate(["서울", "Redis", "서", "Red", "edis", "서울에"])]
        self.payload.update(facts=[], summary={"text": "", "evidence": []})
        self.payload["facts"] = [{
            **self.facts[0], "text": "Changed Redis settings in Seoul.", "predicate": "changed",
            "subject": "0", "object_entity": "1", "quantity": None, "object_text": "settings",
            "event_time": {"expression": "어제", "anchor": "report_date"},
            "evidence": [{"source_id": "demo::turn:t0", "quote": self.turns[0]["content"]}]}]
        out = self.recover()
        self.assertEqual([(e["name"], e["aliases"]) for e in out["entities"]],
                         [("서울", ["서울에서"]), ("Redis", ["Redis의"])])
        self.assertEqual(len(out["facts"]), 1)

    def test_conflicting_duplicate_ids_are_never_bound(self):
        for component in ("entities", "facts"):
            with self.subTest(component=component):
                self.payload = extraction_fixture()
                rows = self.payload[component]
                rows.append(deepcopy(rows[-1]))
                out = self.recover()
                self.assertEqual(len(out["facts"]), 1 if component == "entities" else 2)
                self.assertEqual(out["recovery"]["status"], "partial")

    def test_correction_cycle_only_removes_cycle_and_dependents(self):
        self.facts[0]["links"] = [{"relation": "corrects", "target_fact_id": "f2",
                                  "evidence": self.facts[0]["evidence"]}]
        out = self.recover()
        self.assertEqual([f["id"] for f in out["facts"]], ["demo::fact:f3"])
        self.assertEqual([r["reason"] for r in out["recovery"]["quarantined"] if r["component"] == "fact"],
                         ["cycle", "cycle"])

    def test_anchor_cycle_is_not_a_valid_dependency(self):
        self.facts[0]["event_time"].update(anchor="fact", anchor_fact_id="f2")
        self.facts[1]["event_time"].update(anchor="fact", anchor_fact_id="f1")
        self.assertEqual([f["id"] for f in self.recover()["facts"]], ["demo::fact:f3"])

    def test_reciprocal_same_event_is_legal(self):
        for fact, target in zip(self.facts, ["f2", "f1"]):
            fact["links"] = [{"relation": "same_event", "target_fact_id": target, "evidence": fact["evidence"]}]
        self.assertEqual(self.recover()["recovery"]["status"], "full")

    def test_local_schema_errors_do_not_destroy_unrelated_claims(self):
        self.facts[2]["negated"] = "false"
        self.payload["summary"] = None
        out = self.recover()
        self.assertEqual(out["recovery"]["facts_accepted"], 2)
        self.assertEqual(out["recovery"]["facts_rejected"], 1)
        self.assertEqual(len(out["recovery"]["quarantined"]), 2)

    def test_temporal_expression_must_belong_to_its_local_sources(self):
        self.facts[2]["event_time"]["expression"] = "yesterday"
        out = self.recover()
        self.assertEqual(len(out["facts"]), 2)
        self.assertEqual(out["recovery"]["quarantined"][0]["reason"], "unsupported_time")

    def test_unknown_payload_never_accepted_as_empty_success(self):
        for payload in (None, {}, [], {"unknown": "DO NOT LOG"}):
            self.payload = payload
            out = self.recover()
            self.assertEqual(out["recovery"]["status"], "raw")
            self.assertNotIn("DO NOT LOG", json.dumps(out))


class SpanTests(unittest.TestCase):
    def setUp(self):
        self.turns = normalize_turns(MESSAGES, "demo")
        old = normalize_turns([{"speaker": "Jon", "content": "The older order is completed."}], "old")
        self.history = [{**old[0], "session_id": "old", "reported_at": "2026-12-01"}]
        self.payload = extraction_fixture()
        self.facts = self.payload["facts"]
        for fact, number in zip(self.facts, [0, 2, 3]):
            fact["evidence"] = [{"span_id": span_catalog(self.turns)[number]["id"]}]
        self.facts[1]["links"][0]["evidence"] = deepcopy(self.facts[1]["evidence"])
        self.payload["summary"]["evidence"] = self.facts[1]["evidence"] + self.facts[2]["evidence"]

    def recover(self):
        return recover_extraction(self.payload, self.turns, "demo", "2026-12-15",
                                  history=self.history, require_spans=True)

    def test_span_schema_does_not_change_legacy_schema(self):
        before = extraction_schema()
        schema = span_schema()
        self.assertEqual(set(schema["$defs"]["Evidence"]["properties"]), {"span_id"})
        self.assertIn("historical_span_ids", schema["$defs"]["Fact"]["properties"])
        self.assertEqual(before, extraction_schema())

    def test_exact_unicode_and_punctuation_with_repeated_occurrences(self):
        text = "  Hi. Hi.\r\n\n서울에서 시험!\tHow's $1.50?\n"
        turns = normalize_turns([{"content": text, "dia_id": "a#2"}], "s#1")
        spans = span_catalog(turns)
        self.assertEqual("".join(row["text"] for row in spans), text)
        self.assertEqual(len({row["id"] for row in spans}), len(spans))
        self.assertIn("%23", spans[0]["id"])
        self.assertTrue(all(row["source_id"] == turns[0]["id"] for row in spans))
        self.assertEqual(spans, span_catalog(deepcopy(turns)))

    def test_span_ids_reconstruct_exact_quotes_everywhere(self):
        self.facts[1].update(
            qualifiers=[{"kind": "scope", "text": "notebooks", "evidence": [{"span_id": "demo::turn:d3#1"}]}],
            context_evidence=[{"span_id": "demo::turn:d2#1"}],
            historical_span_ids=["old::turn:t0#1"], unresolved_references=["order"])
        out = self.recover()
        self.assertEqual(out["recovery"]["status"], "full")
        f = out["facts"][1]
        self.assertEqual(f["source_ids"], ["demo::turn:d3"])
        self.assertEqual(f["reporters"][0]["speaker"], "Joo")
        self.assertEqual(f["qualifiers"][0]["evidence"], f["evidence"])
        self.assertEqual(f["links"][0]["evidence"], f["evidence"])
        self.assertEqual(f["context_evidence"][0]["quote"], "Two notebooks?")
        self.assertEqual(f["historical_evidence"], [
            {"source_id": "old::turn:t0", "quote": "The older order is completed."}])
        self.assertEqual(f["unresolved_references"], ["order"])
        self.assertEqual("".join(e["quote"] for e in out["summary"]["evidence"]), MESSAGES[2]["content"])

    def test_prior_turn_can_never_support_a_new_assertion(self):
        self.facts[2]["evidence"] = [{"span_id": "old::turn:t0#1"}]
        self.assertEqual(self.recover()["recovery"]["facts_rejected"], 1)

    def test_wrong_history_ids_and_invented_spans_are_rejected(self):
        self.facts[0]["historical_span_ids"] = ["demo::turn:d1#1"]
        self.facts[2]["evidence"] = [{"span_id": "demo::turn:d3#9"}]
        self.assertEqual(self.recover()["recovery"]["status"], "raw")

    def test_future_or_mismatched_scope_never_available(self):
        for changes in ({"reported_at": "2027-01-01"}, {"session_id": "wrong"}, {"session_id": "demo"}):
            old = self.history[0]
            self.history = [{**old, **changes}]
            with self.assertRaises(ExtractionError):
                self.recover()
            self.history = [old]

    def test_span_and_legacy_quote_mix_rejected_when_spans_required(self):
        self.facts[2]["evidence"] = extraction_fixture()["facts"][2]["evidence"]
        out = self.recover()
        self.assertEqual(out["recovery"]["facts_rejected"], 1)
        self.assertEqual(out["recovery"]["quarantined"][0]["reason"], "expected_span")

    def test_span_cannot_override_source(self):
        self.facts[2]["evidence"][0].update(quote="forged")
        self.assertEqual(self.recover()["recovery"]["facts_rejected"], 1)


if __name__ == "__main__":
    unittest.main()

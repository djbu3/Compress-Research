from copy import deepcopy
import json
import unittest

from mnemo_luna.schema import ExtractionError, extraction_schema, normalize_turns, scoped_id, validate_extraction


def fixture():
    turns = normalize_turns([
        {"role": "user", "speaker": "Joo", "content": "I bought two books last month.", "dia_id": "D1:1"},
        {"role": "assistant", "content": "Do you mean three books?", "dia_id": "D1:2"},
        {"role": "user", "speaker": "Joo", "content": "Actually, three books, not two. I may sell one next month.", "dia_id": "D1:3"},
    ], "S1")
    evidence = {"source_id": turns[0]["id"], "quote": "I bought two books last month."}
    payload = {
        "entities": [{"id": "joo", "name": "Joo", "kind": "person", "aliases": []}],
        "facts": [{
            "id": "f1", "text": "Joo bought two books last month.", "subject": "joo",
            "predicate": "bought", "object_text": "books", "object_entity": None,
            "kind": "event", "status": "completed", "negated": False, "event_id": "purchase",
            "event_time": {"expression": "last month", "anchor": "report_date"}, "quantity": {"value": "2", "unit": "books"},
            "evidence": [evidence], "links": [],
        }],
        "summary": {"text": "Joo discussed a book purchase and corrected its quantity.",
                    "evidence": [evidence, {"source_id": turns[2]["id"], "quote": "Actually, three books, not two."}]},
    }
    return turns, payload


class TurnTests(unittest.TestCase):
    def test_string_and_whitelisted_fields(self):
        actual = normalize_turns("Hi", "s")
        self.assertEqual(actual[0], {"id": "s::turn:t0", "dia_id": "t0", "role": "user", "speaker": "User", "content": "Hi", "position": 0})
        actual = normalize_turns([{"content": "No labels", "has_answer": True, "gold": "secret", "question": "hidden", "metadata": {"future": "do not forward"}}], "s")
        self.assertNotIn("secret", json.dumps(actual))
        self.assertEqual(set(actual[0]), {"id", "dia_id", "role", "speaker", "content", "position"})

    def test_duplicate_dialogue_id_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            normalize_turns([{"content": "A", "dia_id": "d"}, {"content": "B", "dia_id": "d"}], "s")

    def test_distinct_namespaces_and_exact_text(self):
        first = normalize_turns([{"content": "I still own 2 guitars.", "dia_id": "D1:3"}], "s:1")[0]
        second = normalize_turns([{"content": first["content"], "dia_id": first["dia_id"]}], "s:2")[0]
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual(first["content"], "I still own 2 guitars.")
        self.assertNotEqual(scoped_id("s", "fact", "x"), scoped_id("s", "turn", "x"))
        self.assertNotEqual(scoped_id("s::fact:x", "turn", "t"), scoped_id("s", "turn", "x::fact:t"))

    def test_captions_kept_but_images_not_invented(self):
        turn = normalize_turns([{"content": "Here is the shirt.", "blip_caption": "The shirt says Nothing is Impossible."}], "s")[0]
        self.assertIn("Nothing is Impossible", turn["content"])
        with self.assertRaises(ValueError):
            normalize_turns([{"content": [{"type": "image_url", "image_url": {"url": "image.png"}}]}], "s")

    def test_text_parts_preserved(self):
        turn = normalize_turns([{"role": "assistant", "content": [{"type": "text", "text": "A"}, {"type": "text", "text": "B"}]}], "s")[0]
        self.assertEqual(turn["content"], "A\nB")
        self.assertEqual(turn["speaker"], "Assistant")


class ExtractionTests(unittest.TestCase):
    def test_source_links_and_temporal_precision(self):
        turns, payload = fixture()
        original = deepcopy(payload)
        result = validate_extraction(payload, turns, "S1", "2024-03-31")
        fact = result["facts"][0]
        self.assertEqual(fact["id"], "S1::fact:f1")
        self.assertEqual(fact["subject"], "S1::entity:joo")
        self.assertEqual(fact["subject_name"], "Joo")
        self.assertEqual(fact["event_id"], "S1::event:purchase")
        self.assertEqual(fact["source_ids"], [turns[0]["id"]])
        self.assertEqual(fact["reported_at"], "2024-03-31")
        self.assertEqual((fact["event_time"]["start"], fact["event_time"]["end"]), ("2024-02-01", "2024-02-29"))
        self.assertEqual(payload, original)

    def test_unknown_source_cannot_fall_back_to_first_turn(self):
        turns, payload = fixture()
        payload["facts"][0]["evidence"][0]["source_id"] = "unknown"
        with self.assertRaisesRegex(ExtractionError, "unknown source"):
            validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_quote_must_be_exact_in_correct_source(self):
        for replacement in ("I bought three books last month.", "I bought TWO books last month.", " "):
            turns, payload = fixture()
            payload["facts"][0]["evidence"][0]["quote"] = replacement
            with self.subTest(replacement=replacement), self.assertRaises(ExtractionError):
                validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_time_expression_must_be_in_cited_span(self):
        turns, payload = fixture()
        payload["facts"][0]["event_time"]["expression"] = "next month"
        # The phrase exists elsewhere in the session, but not in this fact's evidence.
        with self.assertRaisesRegex(ExtractionError, "literal span"):
            validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_correction_links_preserve_both_versions(self):
        turns, payload = fixture()
        new_fact = deepcopy(payload["facts"][0])
        new_fact.update(id="f2", text="Joo corrected the purchase to three books.", quantity={"value": "3", "unit": "books"}, event_time={"expression": None, "anchor": "unknown"})
        quote = {"source_id": turns[2]["id"], "quote": "Actually, three books, not two."}
        new_fact["evidence"] = [quote]
        new_fact["links"] = [{"relation": "corrects", "target_fact_id": "f1", "evidence": [quote]}]
        payload["facts"].append(new_fact)
        result = validate_extraction(payload, turns, "S1", "2024-03-31")
        self.assertEqual([f["quantity"]["value"] for f in result["facts"]], ["2", "3"])
        self.assertEqual(result["facts"][1]["links"][0]["target_fact_id"], "S1::fact:f1")
        self.assertNotIn("current", result["facts"][0])
        self.assertNotIn("superseded", result["facts"][0])

    def test_same_slot_never_generates_update_cards(self):
        turns, payload = fixture()
        second = deepcopy(payload["facts"][0])
        second.update(id="f2", predicate="considering_sale", status="planned", quantity={"value": "1", "unit": "books"}, event_time={"expression": "next month", "anchor": "report_date"}, text="Joo may sell one book next month.")
        second["evidence"] = [{"source_id": turns[2]["id"], "quote": "I may sell one next month."}]
        payload["facts"].append(second)
        result = validate_extraction(payload, turns, "S1", "2024-03-31")
        self.assertEqual(len(result["facts"]), 2)
        self.assertTrue(all(not f["links"] for f in result["facts"]))
        self.assertEqual(result["facts"][1]["status"], "planned")

    def test_speaker_is_not_forced_to_be_fact_subject(self):
        turns, payload = fixture()
        payload["facts"][0]["evidence"] = [{"source_id": turns[1]["id"], "quote": "Do you mean three books?"}]
        payload["facts"][0]["event_time"] = {"expression": None, "anchor": "unknown"}
        payload["facts"][0]["status"] = "uncertain"
        result = validate_extraction(payload, turns, "S1", "2024-03-31")
        self.assertEqual(turns[1]["speaker"], "Assistant")
        self.assertEqual(result["facts"][0]["subject_name"], "Joo")

    def test_source_link_validity_does_not_pretend_to_verify_truth(self):
        turns, payload = fixture()
        payload["facts"][0]["text"] = "This intentionally unsupported paraphrase is not a fact check."
        result = validate_extraction(payload, turns, "S1", "2024-03-31")
        self.assertEqual(result["facts"][0]["text"], payload["facts"][0]["text"])

    def test_historical_relative_quote_does_not_use_current_report_anchor(self):
        turns, payload = fixture()
        messages = [{"speaker": "Joo", "content": 'I read her 2020-01-01 diary: "Yesterday I moved to Paris."'}]
        turns = normalize_turns(messages, "S1")
        payload["facts"][0].update(
            text="The diary reported a move to Paris yesterday.", subject=None,
            predicate="reported_move", object_text="Paris", quantity=None,
            event_time={"expression": "Yesterday", "anchor": "unknown"},
            evidence=[{"source_id": turns[0]["id"], "quote": turns[0]["content"]}],
        )
        payload["summary"] = {"text": "", "evidence": []}
        actual = validate_extraction(payload, turns, "S1", "2025-06-01")["facts"][0]
        self.assertEqual(actual["reported_at"], "2025-06-01")
        self.assertEqual(actual["event_time"]["anchor_scope"], "unknown")
        self.assertIsNone(actual["event_time"]["anchor"])
        self.assertIsNone(actual["event_time"]["start"])

    def test_current_relative_statement_uses_declared_report_anchor(self):
        turns, payload = fixture()
        turns[0]["content"] = "Joo bought two books yesterday."
        payload["facts"][0]["evidence"][0]["quote"] = turns[0]["content"]
        payload["facts"][0]["event_time"] = {"expression": "yesterday", "anchor": "report_date"}
        payload["summary"] = {"text": "", "evidence": []}
        actual = validate_extraction(payload, turns, "S1", "2025-06-01")["facts"][0]
        self.assertEqual(actual["event_time"]["start"], "2025-05-31")
        self.assertEqual(actual["event_time"]["anchor_scope"], "report_date")

    def test_absolute_date_does_not_require_declared_relative_anchor(self):
        turns, payload = fixture()
        turns[0]["content"] = "Joo bought two books on 2020-01-01."
        payload["facts"][0]["evidence"][0]["quote"] = turns[0]["content"]
        payload["facts"][0]["event_time"] = {"expression": "2020-01-01", "anchor": "unknown"}
        payload["summary"] = {"text": "", "evidence": []}
        actual = validate_extraction(payload, turns, "S1", "2025-06-01")["facts"][0]
        self.assertEqual(actual["event_time"]["start"], "2020-01-01")
        self.assertEqual(actual["reported_at"], "2025-06-01")

    def test_relative_anchor_is_required_not_guessed(self):
        turns, payload = fixture()
        del payload["facts"][0]["event_time"]["anchor"]
        with self.assertRaises(ExtractionError):
            validate_extraction(payload, turns, "S1", "2025-06-01")

    def test_bad_entities_references_and_extra_fields_rejected(self):
        changes = [
            lambda p: p["facts"][0].update(subject="missing"),
            lambda p: p["facts"][0].update(object_entity="missing"),
            lambda p: p["facts"][0].update(hidden_reasoning="guess"),
            lambda p: p["facts"][0].update(negated="false"),
            lambda p: p["entities"][0].update(aliases=["Nonexistent Person"]),
            lambda p: p["entities"][0].update(name="Nonexistent Person"),
            lambda p: p["facts"][0].update(quantity={"value": 2, "unit": "books"}),
            lambda p: p["facts"][0].update(quantity={"value": "2", "unit": " "}),
        ]
        for mutate in changes:
            turns, payload = fixture()
            mutate(payload)
            with self.subTest(mutate=mutate), self.assertRaises(ExtractionError):
                validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_equal_entity_names_are_not_identity_proof(self):
        turns, payload = fixture()
        payload["entities"].append({"id": "other_joo", "name": "Joo", "kind": "person", "aliases": []})
        result = validate_extraction(payload, turns, "S1", "2024-03-31")
        self.assertEqual(len(result["entities"]), 2)
        self.assertNotEqual(result["entities"][0]["id"], result["entities"][1]["id"])
        other_turns = normalize_turns([{"speaker": "Joo", "content": "I bought two books last month."}], "S2")
        other_payload = deepcopy(payload)
        other_payload["facts"][0]["evidence"] = [{"source_id": other_turns[0]["id"], "quote": other_turns[0]["content"]}]
        other_payload["summary"] = {"text": "", "evidence": []}
        other_result = validate_extraction(other_payload, other_turns, "S2", "2024-04-01")
        self.assertNotEqual(result["entities"][0]["id"], other_result["entities"][0]["id"])

    def test_duplicate_ids_rejected(self):
        for field in ("facts", "entities"):
            turns, payload = fixture()
            payload[field].append(deepcopy(payload[field][0]))
            with self.subTest(field=field), self.assertRaisesRegex(ExtractionError, "duplicate"):
                validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_links_require_known_nonself_targets_and_real_quotes(self):
        turns, payload = fixture()
        quote = deepcopy(payload["facts"][0]["evidence"])
        for target in ("missing", "f1"):
            candidate = deepcopy(payload)
            candidate["facts"][0]["links"] = [{"relation": "corrects", "target_fact_id": target, "evidence": quote}]
            with self.subTest(target=target), self.assertRaises(ExtractionError):
                validate_extraction(candidate, turns, "S1", "2024-03-31")
        payload["facts"].append({**deepcopy(payload["facts"][0]), "id": "f2"})
        payload["facts"][0]["links"] = [{"relation": "corrects", "target_fact_id": "f2", "evidence": quote}]
        payload["facts"][1]["links"] = [{"relation": "corrects", "target_fact_id": "f1", "evidence": quote}]
        with self.assertRaisesRegex(ExtractionError, "cycle"):
            validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_summary_cannot_invent_citations(self):
        turns, payload = fixture()
        payload["summary"]["evidence"] = []
        with self.assertRaisesRegex(ExtractionError, "summary needs"):
            validate_extraction(payload, turns, "S1", "2024-03-31")

    def test_valid_empty_result_and_unknown_time(self):
        turns, _ = fixture()
        result = validate_extraction({"entities": [], "facts": [], "summary": {"text": "", "evidence": []}}, turns, "S1", None)
        self.assertEqual(result["facts"], [])
        self.assertTrue(result["warnings"])
        turns, payload = fixture()
        result = validate_extraction(payload, turns, "S1", None)
        self.assertIsNone(result["facts"][0]["reported_at"])
        self.assertIsNone(result["facts"][0]["event_time"]["start"])

    def test_schema_is_strict_and_json_serializable(self):
        schema = extraction_schema()
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["required"]), {"entities", "facts", "summary"})
        self.assertFalse(schema["$defs"]["Fact"]["additionalProperties"])
        self.assertIn("null", json.dumps(schema["$defs"]["EventTime"]))

    def test_failure_message_does_not_echo_private_content(self):
        turns, payload = fixture()
        payload["facts"][0]["negated"] = "private sentinel"
        with self.assertRaises(ExtractionError) as caught:
            validate_extraction(payload, turns, "S1", "2024-03-31")
        self.assertNotIn("private sentinel", str(caught.exception))


if __name__ == "__main__":
    unittest.main()

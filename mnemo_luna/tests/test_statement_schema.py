"""Source-linkage tests for statement semantics; these do not verify model meaning."""

from copy import deepcopy
import unittest

from mnemo_luna.schema import ExtractionError, extraction_schema, normalize_turns, validate_extraction


def statement_fixture():
    turns = normalize_turns([
        {"role": "assistant", "speaker": "Assistant", "content": "You could use PostgreSQL."},
        {"role": "user", "speaker": "Joo", "content": "Only for the analytics service."},
        {"role": "user", "speaker": "Joo", "content": "If the migration passes, use that."},
    ], "scope")
    payload = {
        "entities": [{"id": "joo", "name": "Joo", "kind": "person", "aliases": []}],
        "facts": [{
            "id": "f1", "text": "Joo conditionally requests PostgreSQL for analytics.",
            "subject": "joo", "predicate": "requests", "object_text": "PostgreSQL",
            "object_entity": None, "kind": "instruction", "status": "planned",
            "negated": False, "event_id": None,
            "event_time": {"expression": None, "anchor": "unknown"},
            "quantity": None,
            "evidence": [{"source_id": turns[2]["id"], "quote": turns[2]["content"]}],
            "links": [],
            "speech_act": "request",
            "qualifiers": [
                {"kind": "condition", "text": "The migration must pass.",
                 "evidence": [{"source_id": turns[2]["id"], "quote": "If the migration passes"}]},
                {"kind": "scope", "text": "Only the analytics service.",
                 "evidence": [{"source_id": turns[1]["id"], "quote": turns[1]["content"]}]},
            ],
            "context_evidence": [{"source_id": turns[0]["id"], "quote": turns[0]["content"]}],
        }],
        "summary": {"text": "", "evidence": []},
    }
    return turns, payload


def validate(turns, payload):
    return validate_extraction(payload, turns, "scope", "2026-12-15")


class StatementSchemaTests(unittest.TestCase):
    def test_scoped_conditional_request_preserves_all_three_sources(self):
        turns, payload = statement_fixture()
        original = deepcopy(payload)
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["speech_act"], "request")
        self.assertEqual(actual["status"], "planned")
        self.assertFalse(actual["negated"])
        self.assertEqual(actual["source_ids"], [turns[2]["id"]])
        self.assertEqual(actual["context_source_ids"], [turns[2]["id"], turns[1]["id"], turns[0]["id"]])
        self.assertEqual(actual["qualifiers"][0]["source_ids"], [turns[2]["id"]])
        self.assertEqual(actual["qualifiers"][1]["source_ids"], [turns[1]["id"]])
        self.assertEqual(actual["context_evidence"], payload["facts"][0]["context_evidence"])
        self.assertEqual(payload, original)
        self.assertNotIn("current_state", actual)
        self.assertNotIn("condition_satisfied", actual)

    def test_antecedent_reporter_does_not_become_claim_reporter(self):
        turns, payload = statement_fixture()
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["reporters"], [{"source_id": turns[2]["id"], "speaker": "Joo", "role": "user"}])
        self.assertNotIn(turns[0]["id"], actual["source_ids"])
        self.assertIn(turns[0]["id"], actual["context_source_ids"])

    def test_recommendation_can_concern_someone_other_than_its_speaker(self):
        turns, payload = statement_fixture()
        fact = payload["facts"][0]
        fact.update(
            text="Assistant recommends PostgreSQL to Joo.", speech_act="recommendation",
            status="reported", qualifiers=[], context_evidence=[],
            evidence=[{"source_id": turns[0]["id"], "quote": turns[0]["content"]}],
        )
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["subject_name"], "Joo")
        self.assertEqual(actual["reporters"], [{"source_id": turns[0]["id"], "speaker": "Assistant", "role": "assistant"}])
        self.assertEqual(actual["speech_act"], "recommendation")
        self.assertEqual(actual["status"], "reported")
        self.assertNotIn("adopted", actual)

    def test_legacy_fields_default_to_unknown_without_inferring_speech_act(self):
        turns, payload = statement_fixture()
        for key in ("speech_act", "qualifiers", "context_evidence"):
            del payload["facts"][0][key]
        payload["facts"][0]["kind"] = "preference"
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["speech_act"], "unknown")
        self.assertEqual(actual["qualifiers"], [])
        self.assertEqual(actual["context_evidence"], [])
        self.assertEqual(actual["context_source_ids"], [])
        self.assertEqual(actual["reporters"][0]["speaker"], "Joo")

    def test_multilingual_conditions_retain_original_quotes(self):
        turns, payload = statement_fixture()
        turns[0]["content"] = "PostgreSQL을 써보세요."
        turns[1]["content"] = "분석 서비스에서만요."
        turns[2]["content"] = "마이그레이션이 성공하면 그걸 사용하세요."
        fact = payload["facts"][0]
        fact["evidence"] = [{"source_id": turns[2]["id"], "quote": turns[2]["content"]}]
        fact["qualifiers"][0]["evidence"] = [{"source_id": turns[2]["id"], "quote": "마이그레이션이 성공하면"}]
        fact["qualifiers"][1]["evidence"] = [{"source_id": turns[1]["id"], "quote": "분석 서비스에서만요."}]
        fact["context_evidence"] = [{"source_id": turns[0]["id"], "quote": "PostgreSQL을 써보세요."}]
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["qualifiers"][0]["evidence"][0]["quote"], "마이그레이션이 성공하면")
        self.assertEqual(actual["context_evidence"][0]["quote"], "PostgreSQL을 써보세요.")
        self.assertEqual(len(actual["context_source_ids"]), 3)

    def test_quoted_attribution_does_not_replace_actual_source_speaker(self):
        turns, payload = statement_fixture()
        turns[2]["content"] = 'Bob said "PostgreSQL is required"; I have not agreed.'
        fact = payload["facts"][0]
        fact.update(
            speech_act="assertion", status="reported", context_evidence=[],
            evidence=[{"source_id": turns[2]["id"], "quote": turns[2]["content"]}],
            qualifiers=[{"kind": "attribution", "text": "This requirement is attributed to Bob.",
                         "evidence": [{"source_id": turns[2]["id"], "quote": 'Bob said "PostgreSQL is required"'}]}],
        )
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["reporters"][0]["speaker"], "Joo")
        self.assertEqual(actual["qualifiers"][0]["kind"], "attribution")

    def test_context_ids_deduplicate_without_collapsing_source_occurrences(self):
        turns, payload = statement_fixture()
        turns[1]["content"] = turns[0]["content"]
        fact = payload["facts"][0]
        fact["qualifiers"] = []
        fact["context_evidence"] = [
            {"source_id": turns[0]["id"], "quote": turns[0]["content"]},
            {"source_id": turns[0]["id"], "quote": "PostgreSQL"},
            {"source_id": turns[1]["id"], "quote": turns[1]["content"]},
        ]
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["context_source_ids"], [turns[0]["id"], turns[1]["id"]])
        self.assertEqual(len(actual["context_evidence"]), 3)

    def test_multiple_main_sources_derive_multiple_reporters(self):
        turns, payload = statement_fixture()
        payload["facts"][0]["evidence"].extend([
            {"source_id": turns[0]["id"], "quote": turns[0]["content"]},
            {"source_id": turns[2]["id"], "quote": "use that"},
        ])
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["reporters"], [
            {"source_id": turns[2]["id"], "speaker": "Joo", "role": "user"},
            {"source_id": turns[0]["id"], "speaker": "Assistant", "role": "assistant"},
        ])

    def test_qualifier_cannot_quote_a_different_turn(self):
        turns, payload = statement_fixture()
        payload["facts"][0]["qualifiers"][0]["evidence"] = [
            {"source_id": turns[0]["id"], "quote": turns[2]["content"]}
        ]
        with self.assertRaisesRegex(ExtractionError, "exact span"):
            validate(turns, payload)

    def test_missing_or_foreign_sources_fail_without_fallback(self):
        for field in ("qualifier", "context"):
            for source_id in ("missing", "another::turn:t0"):
                turns, payload = statement_fixture()
                target = (payload["facts"][0]["qualifiers"][0]["evidence"]
                          if field == "qualifier" else payload["facts"][0]["context_evidence"])
                target[0]["source_id"] = source_id
                with self.subTest(field=field, source_id=source_id), self.assertRaisesRegex(ExtractionError, "unknown source"):
                    validate(turns, payload)

    def test_context_quote_must_be_exact_and_nonblank(self):
        for quote in ("You could use MySQL.", " ", "postgresql"):
            turns, payload = statement_fixture()
            payload["facts"][0]["context_evidence"][0]["quote"] = quote
            with self.subTest(quote=quote), self.assertRaises(ExtractionError):
                validate(turns, payload)

    def test_qualifier_requires_nonblank_text_and_nonempty_evidence(self):
        for replacement in ({"text": " "}, {"evidence": []}, {"kind": "verified_state"}):
            turns, payload = statement_fixture()
            payload["facts"][0]["qualifiers"][0].update(replacement)
            with self.subTest(replacement=replacement), self.assertRaises(ExtractionError):
                validate(turns, payload)

    def test_model_cannot_submit_derived_reporters_or_context_ids(self):
        changes = (
            {"reporters": [{"source_id": "scope::turn:t2", "speaker": "Someone Else", "role": "system"}]},
            {"context_source_ids": ["scope::turn:t0"]},
            {"speech_act": "completed"},
            {"speech_act": None},
            {"context_evidence": None},
            {"qualifiers": None},
        )
        for change in changes:
            turns, payload = statement_fixture()
            payload["facts"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ExtractionError):
                validate(turns, payload)

    def test_model_cannot_submit_derived_qualifier_source_ids(self):
        turns, payload = statement_fixture()
        payload["facts"][0]["qualifiers"][0]["source_ids"] = [turns[2]["id"]]
        with self.assertRaises(ExtractionError):
            validate(turns, payload)

    def test_linkage_validation_does_not_claim_semantic_verification(self):
        turns, payload = statement_fixture()
        # Intentionally false interpretation paired with an actual quote. The
        # validator can check linkage, not whether this paraphrase is entailed.
        payload["facts"][0]["qualifiers"][0]["text"] = "An intentionally unsupported interpretation."
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual(actual["qualifiers"][0]["text"], "An intentionally unsupported interpretation.")
        self.assertNotIn("verified", actual["qualifiers"][0])

    def test_speech_act_does_not_change_negation_or_event_status(self):
        turns, payload = statement_fixture()
        payload["facts"][0].update(speech_act="question", status="uncertain", negated=True)
        actual = validate(turns, payload)["facts"][0]
        self.assertEqual((actual["speech_act"], actual["status"], actual["negated"]), ("question", "uncertain", True))

    def test_new_fields_are_optional_but_strict_in_public_schema(self):
        schema = extraction_schema()
        fact = schema["$defs"]["Fact"]
        self.assertFalse(fact["additionalProperties"])
        self.assertTrue({"speech_act", "qualifiers", "context_evidence"}.isdisjoint(fact["required"]))
        self.assertEqual(fact["properties"]["speech_act"]["default"], "unknown")
        self.assertNotIn("reporters", fact["properties"])
        self.assertNotIn("context_source_ids", fact["properties"])
        self.assertFalse(schema["$defs"]["StatementQualifier"]["additionalProperties"])


if __name__ == "__main__":
    unittest.main()

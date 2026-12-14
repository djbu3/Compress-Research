"""Judges must use explicit protocols and reject malformed success labels."""

import json
from pathlib import Path
import tempfile
import unittest

from gemma_memory_lab.judging import fill, judge_answer, load_protocol
from gemma_memory_lab.transport import InvalidResponseError


class RecordingClient:
    """Strict signature rejects unexpected API kwargs without any network."""

    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.calls = []

    def chat(self, messages, response_json=False):
        self.calls.append({"messages": messages, "response_json": response_json})
        output = self.outputs.pop(0)
        return {"content": output if isinstance(output, str) else json.dumps(output),
                "usage": {"prompt_tokens": 3, "completion_tokens": 2}}


class JudgingTests(unittest.TestCase):
    def setUp(self):
        self.protocol = load_protocol({})
        self.question = {"qid": "q", "question": "What did Jo buy?", "gold": "guitar"}

    def test_binary_labels_and_exact_calls(self):
        for label, score in (("CORRECT", 1.0), (" wrong ", 0.0)):
            client = RecordingClient([{"label": label}])
            result = judge_answer(client, self.question, "A guitar.", self.protocol)
            self.assertEqual(result["score"], score)
            self.assertEqual(result["label"], label.strip().upper())
            self.assertEqual(result["calls"], [{"prompt_tokens": 3, "completion_tokens": 2}])
            self.assertEqual(len(client.calls), 1)
            self.assertTrue(client.calls[0]["response_json"])
            self.assertEqual(len(client.calls[0]["messages"]), 1)
            self.assertEqual(set(client.calls[0]["messages"][0]), {"role", "content"})
            self.assertEqual(client.calls[0]["messages"][0]["role"], "user")

    def test_only_requested_evaluation_fields_enter_judge_prompt(self):
        question = {**self.question, "campaign_answer": "SECRET_CAMPAIGN",
                    "question_type": "SECRET_CATEGORY", "evidence": ["SECRET_EVIDENCE_LABEL"],
                    "has_answer": "SECRET_FLAG", "baseline_score": "SECRET_SCORE"}
        client = RecordingClient([{"label": "CORRECT"}])
        judge_answer(client, question, "A guitar.", self.protocol)
        prompt = client.calls[0]["messages"][0]["content"]
        self.assertIn("What did Jo buy?", prompt)
        self.assertIn("guitar", prompt)
        self.assertNotIn("SECRET_", prompt)

    def test_invalid_binary_labels_cannot_become_a_correct_answer(self):
        for label in ("UNKNOWN", "CORRECT and WRONG", "", None, True, 1, ["CORRECT"]):
            with self.subTest(label=label):
                client = RecordingClient([{"label": label}])
                with self.assertRaises(ValueError):
                    judge_answer(client, self.question, "A guitar.", self.protocol)

    def test_non_json_or_non_object_judgments_fail(self):
        for output in ("CORRECT", "First I reasoned, then {\"label\":\"CORRECT\"}",
                       ["CORRECT"], {"label": "CORRECT", "score": float("nan")}):
            with self.subTest(output=output):
                with self.assertRaises((ValueError, InvalidResponseError)):
                    judge_answer(RecordingClient([output]), self.question, "A guitar.", self.protocol)

    def test_rubric_exact_allowed_scores_and_per_criterion_mean(self):
        question = {"question": "Summarize the events.",
                    "rubric": ["Mention the acquisition.", {"criterion": "Keep the date."},
                               {"nugget": "Avoid an unsupported sale."}],
                    "gold": "IGNORED_BINARY_GOLD"}
        client = RecordingClient([{"score": 0, "reason": "Missing."},
                                  {"score": 0.5, "reason": "Partial."},
                                  {"score": 1.0, "reason": "Complete."}])
        result = judge_answer(client, question, "An event happened.", self.protocol)
        self.assertEqual(result["score"], 0.5)
        self.assertEqual([r["score"] for r in result["criteria"]], [0.0, 0.5, 1.0])
        self.assertEqual(len(client.calls), 3)
        for call in client.calls:
            self.assertTrue(call["response_json"])
            self.assertNotIn("IGNORED_BINARY_GOLD", call["messages"][0]["content"])

    def test_invalid_rubric_scores_fail_instead_of_rounding_or_clipping(self):
        question = {"question": "What happened?", "rubric": ["The item is accurate."]}
        for score in (-1, 0.25, 0.75, 2, True, False, "1", None, [1]):
            with self.subTest(score=score):
                with self.assertRaises(ValueError):
                    judge_answer(RecordingClient([{"score": score}]), question,
                                 "The item.", self.protocol)

    def test_invalid_rubric_entries_are_explicit_schema_errors(self):
        for rubric in ([], "a criterion", [""], [{}], [42], [None]):
            with self.subTest(rubric=rubric):
                with self.assertRaises(ValueError):
                    judge_answer(RecordingClient([]), {"question": "Q", "rubric": rubric},
                                 "An answer.", self.protocol)

    def test_empty_answer_scores_zero_without_a_judge_call(self):
        client = RecordingClient([])
        result = judge_answer(client, self.question, "   ", self.protocol)
        self.assertEqual(result["score"], 0.0)
        self.assertEqual(result["label"], "WRONG")
        self.assertEqual(client.calls, [])

    def test_missing_gold_requires_explicit_evaluation_reference(self):
        with self.assertRaises(ValueError):
            judge_answer(RecordingClient([]), {"question": "Q"}, "An answer.", self.protocol)

    def test_canonical_binary_template_fields_and_no_recursive_substitution(self):
        template = "Question: {question}\nGold: {gold_answer}\nGenerated: {generated_answer}"
        values = {"question": "Literally {gold_answer}", "gold_answer": "guitar",
                  "generated_answer": "An answer containing {question}."}
        expected = "Question: Literally {gold_answer}\nGold: guitar\nGenerated: An answer containing {question}."
        self.assertEqual(fill(template, values), expected)
        client = RecordingClient([{"label": "CORRECT"}])
        protocol = {**self.protocol, "binary": template}
        judge_answer(client, self.question, "A guitar.", protocol)
        self.assertEqual(client.calls[0]["messages"][0]["content"],
                         "Question: What did Jo buy?\nGold: guitar\nGenerated: A guitar.")

    def test_canonical_beam_fields_and_escaped_literal_json_braces(self):
        template = ('Question: {question}\nResponse: {llm_response}\nCriterion: {nugget}\n'
                    'Return {{"score": 1, "reason": "..."}}')
        protocol = {**self.protocol, "rubric": template}
        client = RecordingClient([{"score": 1}])
        judge_answer(client, {"question": "Q?", "rubric": ["C."]},
                     "Keep literal {{value}} and {nugget}.", protocol)
        actual = client.calls[0]["messages"][0]["content"]
        self.assertIn('Return {"score": 1, "reason": "..."}', actual)
        self.assertIn("Keep literal {{value}} and {nugget}.", actual)
        self.assertIn("Criterion: C.", actual)

    def test_escaped_named_placeholder_remains_literal_template_text(self):
        self.assertEqual(fill("Literal {{question}} / {question}", {"question": "Q"}),
                         "Literal {question} / Q")

    def test_protocol_identity_binds_actual_prompt_file_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "binary.txt"
            rubric = Path(directory) / "rubric.txt"
            binary.write_text("Question {question}, gold {gold_answer}, generated {generated_answer}", encoding="utf-8")
            rubric.write_text("Criterion {nugget}, response {llm_response}", encoding="utf-8")
            config = {"judge_prompt_file": str(binary), "beam_judge_prompt_file": str(rubric),
                      "judge_protocol": "canonical-local-copy"}
            first = load_protocol(config)
            self.assertEqual(first["binary"], binary.read_text())
            self.assertEqual(first["rubric"], rubric.read_text())
            self.assertEqual(first["name"], "canonical-local-copy")
            self.assertEqual(first, load_protocol(config))
            binary.write_text(binary.read_text() + "\n", encoding="utf-8")
            self.assertNotEqual(first["hash"], load_protocol(config)["hash"])


if __name__ == "__main__":
    unittest.main()

import json
import unittest

from gemma_memory_lab.pipeline import Pipeline
from test_pipeline import ScriptedClient, ScriptedRetriever, item, public


def proposal(ids, status="completed", corrects=None):
    return {"events": [{"source_ids": ids, "status": status, "corrects": corrects}]}


def verdict(ids, queries=None):
    return {"approved": queries is None, "issues": [] if queries is None else ["unsupported"],
            "missing_queries": queries or [], "support_ids": ids}


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.bank = [item("first", "I own a piano."), item("second", "I own a violin."),
                     item("plan", "I might sell the piano."),
                     item("card", "BAD_UPDATE", subtype="profile_update", source_item_ids=["first", "second"]),
                     item("repair", "Correction, I had only borrowed that violin.")]
        self.q = public()
        self.retriever = ScriptedRetriever({self.q["question"]: [2, 3], "check violin": [4]})

    def run_review(self, core, reader):
        return Pipeline(core, reader, self.retriever, self.bank).run(self.q, "review")

    def test_binding_and_targeted_repair_do_not_discard_the_first_sources(self):
        events = proposal(["first", "second"], "reported")
        revised = proposal(["first"], "reported")
        revised["events"].append({"source_ids": ["repair"], "status": "correction", "corrects": "second"})
        core = ScriptedClient([events, verdict([], ["check violin"]), revised, verdict(["first", "repair"])])
        reader = ScriptedClient(["piano and violin", "piano"])
        result = self.run_review(core, reader)
        self.assertEqual(result["answer"], "piano")
        self.assertNotIn("BAD_UPDATE", json.dumps(core.calls + reader.calls))
        self.assertIn("repair", result["trace"]["retrieved_ids"])
        self.assertIn("first", result["trace"]["retrieved_ids"])
        self.assertEqual(len(result["trace"]["review_attempts"]), 2)
        self.assertNotIn("piano and violin", json.dumps(reader.calls[-1]))
        self.assertNotIn("events", json.loads(core.calls[-1]["messages"][-1]["content"]))

    def test_unsupported_completion_is_withheld(self):
        result = self.run_review(ScriptedClient([proposal(["plan"], "planned"), verdict([], [])]),
                                 ScriptedClient(["I sold it."]))
        self.assertEqual(result["answer"], "I don't have enough evidence to answer.")
        self.assertEqual(result["trace"]["decision"], "withheld")
        self.assertEqual(result["trace"]["review_attempts"][0]["draft"], "I sold it.")

    def test_external_future_bank_stops_before_retrieval(self):
        self.bank[-1]["metadata"]["session_date"] = "2027-01-01"
        with self.assertRaisesRegex(ValueError, "as-of"):
            self.run_review(ScriptedClient([]), ScriptedClient([]))
        self.assertFalse(self.retriever.calls)

    def test_fabricated_correction_target_or_non_source_support_is_invalid(self):
        for outline in (proposal(["plan"], "correction"), proposal(["plan"], "correction", "plan"),
                        proposal(["plan"], "correction", "card"), proposal(["card"]),
                        proposal(["plan"], "planned", "first")):
            reader = ScriptedClient([])
            with self.assertRaises(ValueError):
                self.run_review(ScriptedClient([outline]), reader)
            self.assertFalse(reader.calls)
        for result in (verdict(["card"]), verdict([]), dict(verdict(["first"]), issues=["uncertain"])):
            with self.assertRaises(ValueError):
                self.run_review(ScriptedClient([proposal(["first"]), result]), ScriptedClient(["piano"]))

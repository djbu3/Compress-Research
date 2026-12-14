from __future__ import annotations

import unittest

from mnemo_luna.context import render_context
from mnemo_luna.retrieval import retrieve

from test_retrieval import fact, session


class ContextTests(unittest.TestCase):
    def test_both_clocks_status_quantity_and_quote_are_visible(self):
        s = session(reported_at="2024-06-01", contents=["I plan to buy two guitars next month."])
        f = fact(s)
        f["status"] = "planned"
        f["event_time"] = {"expression": "next month", "start": "2024-07-01", "end": "2024-07-31",
                           "precision": "month", "ambiguous": False}
        s["facts"] = [f]
        output = render_context(retrieve([s], "guitars"), "What will Joo buy?")
        self.assertIn("reported: 2024-06-01", output)
        self.assertIn("2024-07-01 to 2024-07-31 (precision: month)", output)
        self.assertIn("status: planned", output)
        self.assertIn("Quantity: 2 guitars", output)
        self.assertIn(s["turns"][0]["content"], output)
        self.assertIn("[s1::turn:t0]", output)
        self.assertNotIn("LAST = current", output)

    def test_unknown_event_time_is_not_report_time(self):
        s = session(reported_at="2024-06-01")
        s["facts"] = [fact(s)]
        output = render_context(retrieve([s], "guitars"), "When?")
        self.assertIn("Event time: unknown (precision: unknown)", output)
        self.assertIn("reported: 2024-06-01", output)

    def test_time_candidates_are_not_rendered_as_resolved_facts(self):
        s = session(contents=["I bought it last Friday."])
        f = fact(s)
        f["event_time"] = {"expression": "last Friday", "start": None, "end": None,
                           "precision": "unknown", "ambiguous": True,
                           "candidates": ["2024-05-31", "2024-05-24"],
                           "note": "The speaker's weekday convention is unspecified."}
        s["facts"] = [f]
        output = render_context(retrieve([s], "bought"), "When?")
        self.assertIn("Event time: unknown", output)
        self.assertIn("illustrative possibilities, not resolved", output)
        self.assertIn("weekday convention is unspecified", output)

    def test_same_name_does_not_merge_entities_across_sessions(self):
        a, b = session("one"), session("two")
        a["facts"], b["facts"] = [fact(a)], [fact(b)]
        output = render_context(retrieve([a, b], "guitars"), "What happened?")
        self.assertIn("entity one::entity:e1", output)
        self.assertIn("entity two::entity:e1", output)
        self.assertEqual(output.count("### Joo | session"), 2)

    def test_negation_and_distinct_values_are_not_collapsed(self):
        s = session(contents=["I own the red guitar.", "I do not own the blue guitar."])
        a, b = fact(s, "a", turn=0), fact(s, "b", turn=1)
        b["negated"] = True
        s["facts"] = [a, b]
        output = render_context(retrieve([s], "guitar"), "Which guitars?")
        self.assertIn("I own the red guitar.", output)
        self.assertIn("I do not own the blue guitar.", output)
        self.assertIn("negated: yes", output)
        self.assertIn("negated: no", output)

    def test_original_speakers_and_multiline_content_survive(self):
        s = session(contents=["Alex owns a guitar.\nDo not confuse that with my piano.", "Acknowledged."])
        s["turns"][1]["speaker"] = "Assistant"
        s["turns"][1]["role"] = "assistant"
        output = render_context(retrieve([s], "guitar"), "Who owns it?")
        self.assertIn("Joo (role: user)", output)
        self.assertIn("Assistant (role: assistant)", output)
        self.assertIn("guitar.\\nDo not confuse", output)

    def test_long_source_is_not_silently_truncated(self):
        content = "guitar " + "z" * 15000 + " END-MARKER"
        s = session(contents=[content])
        output = render_context(retrieve([s], "guitar"), "What?")
        self.assertIn("END-MARKER", output)
        self.assertIn("z" * 15000, output)

    def test_explicit_link_is_shown_without_deleting_prior_fact(self):
        s = session(contents=["The price was 50.", "Correction: the price was 70."])
        old, new = fact(s, "old", turn=0), fact(s, "new", turn=1)
        new["links"] = [{"relation": "corrects", "target_fact_id": old["id"],
                         "source_ids": new["source_ids"], "evidence": new["evidence"]}]
        s["facts"] = [old, new]
        output = render_context(retrieve([s], "price"), "What price?")
        self.assertIn("Explicit extracted relation: corrects fact s1::fact:old", output)
        self.assertNotIn("[s1::fact:old]", output)
        self.assertIn("The price was 50.", output)
        self.assertIn("Correction: the price was 70.", output)

    def test_missing_support_fails_closed(self):
        s = session()
        s["facts"] = [fact(s)]
        bundle = retrieve([s], "guitars")
        bundle["sources"] = []
        with self.assertRaisesRegex(ValueError, "missing supporting"):
            render_context(bundle, "What?")

    def test_empty_retrieval_does_not_assert_zero(self):
        output = render_context(retrieve([session()], "xylophone"), "How many?")
        self.assertIn("No matching source dialogue", output)
        self.assertIn("does not establish that an event never happened", output)
        self.assertIn("not a complete inventory", output)


if __name__ == "__main__":
    unittest.main()

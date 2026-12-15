"""Cited calendar comparisons over synthetic conversations using real validation and retrieval."""
import unittest
from types import SimpleNamespace
import json
from mnemo_luna import Memory

from mnemo_luna.calendar_tools import render_calculations
from mnemo_luna.retrieval import retrieve
from mnemo_luna.schema import normalize_turns, validate_extraction


def bundle(*expressions):
    turns = normalize_turns([
        {"speaker": "Joo", "content": f"Joo was born on {expr}." if i == 0 else f"Joo arrived {expr}."}
        for i, expr in enumerate(expressions)], "S")
    facts = []
    for i, (expr, turn) in enumerate(zip(expressions, turns)):
        time = {"expression": expr, "anchor": "unknown"}
        if expr == "two days later":
            time.update(anchor="fact", anchor_fact_id=f"f{i-1}",
                        program={"kind": "shift", "unit": "day", "offset": 2, "canonical": expr})
        facts.append({
            "id": f"f{i}", "text": turn["content"], "subject": "joo",
            "predicate": "born" if i == 0 else "arrived", "object_entity": None,
            "object_text": "", "kind": "event", "speech_act": "assertion",
            "status": "completed", "negated": False, "event_id": None, "event_time": time,
            "quantity": None, "evidence": [{"source_id": turn["id"], "quote": turn["content"]}],
            "links": [],
        })
    payload = {"entities": [{"id": "joo", "kind": "person", "name": "Joo", "aliases": []}],
               "facts": facts, "summary": {"text": "", "evidence": []}}
    when = "2026-12-15"
    normalized = validate_extraction(payload, turns, "S", when)
    return retrieve([{"session_id": "S", "reported_at": when, "turns": turns, **normalized}], "Joo")


def plan(operation, left=0, right=1):
    return {"operation": operation, "left": f"S::fact:f{left}", "right": f"S::fact:f{right}"}


class CalendarToolsTests(unittest.TestCase):
    def test_distillation_includes_verified_calculation_in_existing_reader_call(self):
        class Chat:
            def __init__(self):
                self.receipts = []
            def complete(self, config, messages, *, stage, json_mode=False):
                receipt = {"stage": stage, "http_requests": 1}
                self.receipts.append(receipt)
                value = json.dumps({"task":"calculation", "related":[], "missing":[], "conflicts":[],
                         "direct":[{"claim":"dates given","source_ids":["S::turn:t0","S::turn:t1"]}],
                         "calculations":[plan("date_difference")]}) if stage=="distill" else "2 days [S::turn:t1]"
                return SimpleNamespace(receipt=receipt, text=value)
        with Memory({"storage":{"path":":memory:"}, "pipeline":{"structured_brief":True}},
                    client=Chat()) as m:
            b = {**bundle("2024-02-28","2024-03-01"), "user_id":"joo"}
            answer = m.answer_bundle("How many days?", b, "joo", distill=True)
            self.assertIn("2 elapsed days", answer["reader_context"])
            self.assertIn("[S::turn:t0]", answer["brief"]["calendar_results"])
            self.assertEqual(2, answer["generation_requests"])

    def test_signed_elapsed_days_and_partial_order(self):
        data = bundle("March 2024", "June 2024")
        text = render_calculations([plan("date_difference"), plan("date_difference", 1, 0),
                                    plan("date_compare"), plan("date_compare", 1, 0)], data)
        self.assertIn("62 to 121 elapsed days", text)
        self.assertIn("-121 to -62 elapsed days", text)
        self.assertIn("= before", text)
        self.assertIn("= after", text)
        self.assertIn("[S::turn:t0]", text)
        self.assertIn("[S::turn:t1]", text)

    def test_window_comparisons_do_not_assert_occurrence_order(self):
        data = bundle("2024", "2024-02-29", "2024-02-29", "2025")
        for row, result in [(plan("window_contains"), "yes"), (plan("window_contains", 1, 0), "no"),
                            (plan("window_overlap"), "yes"), (plan("window_overlap", 0, 3), "no"),
                            (plan("date_compare"), "unknown"), (plan("date_compare", 1, 2), "same day"),
                            (plan("age_at_event"), "unknown")]:
            with self.subTest(row=row):
                self.assertIn("= " + result, render_calculations([row], data))

    def test_age_at_event_needs_explicit_birth_and_shared_local_subject(self):
        data = bundle("2000-02-29", "2023-02-28", "2023-03-01", "2023")
        for i, years in ((1, "22"), (2, "23"), (3, "22 to 23")):
            result = render_calculations([plan("age_at_event", 0, i)], data)
            self.assertIn("= " + years + " completed years", result)
            self.assertIn("March 1", result)
        self.assertIn("= unknown", render_calculations([plan("age_at_event", 1, 2)], data))
        data["facts"][1]["subject"] = "S::entity:other"
        self.assertIn("= unknown", render_calculations([plan("age_at_event")], data))

    def test_dependency_source_recovered_and_checked(self):
        data = bundle("2024-02-28", "two days later", "2024-03-05")
        plans = [plan("date_difference", 1, 2)]
        result = render_calculations(plans, data)
        self.assertIn("= 4 elapsed days", result)
        for n in range(3):
            self.assertIn(f"[S::turn:t{n}]", result)
        data["facts"][0]["status"] = "planned"
        self.assertIn("= unknown", render_calculations(plans, data))
        data["facts"].pop(0)
        with self.assertRaises(ValueError):
            render_calculations(plans, data)

    def test_unresolved_or_unsafe_facts_do_not_produce_numeric_results(self):
        plans = [plan("date_difference")]
        self.assertIn("= unknown", render_calculations(plans, bundle("며칠 전", "2024")))
        for changes in ({"status": "planned"}, {"status": "uncertain"}, {"negated": True},
                        {"speech_act": "question"}, {"unresolved_references": ["it"]},
                        {"qualifiers": [{"kind": "condition", "text": "if it works"}]}):
            with self.subTest(changes=changes):
                data = bundle("2024-01-01", "2024-01-02")
                data["facts"][0].update(changes)
                self.assertIn("= unknown", render_calculations(plans, data))
        for relation in ("contradicts", "corrects"):
            data = bundle("2024-01-01", "2024-01-02", "2024-01-03")
            data["facts"][2]["links"].append({"relation": relation, "target_fact_id": "S::fact:f1"})
            self.assertIn("= unknown", render_calculations(plans, data))

    def test_bad_plan_or_unsupported_sources_fail_closed(self):
        data = bundle("2024-01-01", "2024-01-02")
        self.assertEqual("", render_calculations([], data))
        valid = plan("date_difference")
        for plans in (None, {}, [None], [plan("evaluate")], [plan("date_compare", 0, 0)],
                      [plan("window_overlap", 0, 99)], [dict(valid, left=11)], [dict(valid, offset=1)],
                      [dict(valid, right="2024-01-02")], [dict(valid, right="S::turn:t1")]):
            with self.subTest(plans=plans), self.assertRaises(ValueError):
                render_calculations(plans, data)
        data["trace"]["knowledge_cutoff"] = "2025-01-01"
        with self.assertRaises(ValueError):
            render_calculations([valid], data)
        data["trace"]["knowledge_cutoff"] = None
        data["sources"].pop()
        with self.assertRaises(ValueError):
            render_calculations([valid], data)

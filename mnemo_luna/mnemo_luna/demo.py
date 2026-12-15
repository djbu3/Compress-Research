"""Small invented example. Offline mode uses a labeled extraction fixture, not a model."""
from __future__ import annotations

import json

from .transport import Completion, digest

MESSAGES = [
    {"dia_id": "d1", "role": "user", "speaker": "Joo",
     "content": "I bought two notebooks yesterday."},
    {"dia_id": "d2", "role": "assistant", "speaker": "Assistant", "content": "Two notebooks?"},
    {"dia_id": "d3", "role": "user", "speaker": "Joo",
     "content": "Correction: I bought three notebooks yesterday, not two. I am considering buying a pen next month."},
]
QUESTION = "How many notebooks did Joo buy, and when?"


def extraction_fixture(source_prefix="demo::turn:"):
    facts = []
    for fid, amount, dia, text in (
        ("f1", "2", "d1", "Joo reported buying two notebooks yesterday."),
        ("f2", "3", "d3", "Joo corrected the notebook purchase to three notebooks yesterday."),
    ):
        fact = {"id": fid, "text": text, "subject": "e1", "predicate": "bought",
                "object_text": "notebooks", "object_entity": "e2", "kind": "event",
                "status": "completed", "negated": False, "event_id": "purchase1",
                "event_time": {"expression": "yesterday", "anchor": "report_date",
                               "program": {"kind": "shift", "canonical": "yesterday", "offset": -1, "unit": "day"}}, "quantity": {"value": amount, "unit": "notebooks"},
                "speech_act": "assertion", "qualifiers": [], "context_evidence": [],
                "evidence": [{"source_id": source_prefix + dia,
                              "quote": MESSAGES[0 if dia == "d1" else 2]["content"]}], "links": []}
        if fid == "f2":
            fact["links"] = [{"relation": "corrects", "target_fact_id": "f1",
                              "evidence": [{"source_id": source_prefix + "d3",
                                            "quote": "Correction: I bought three notebooks yesterday, not two."}]}]
        facts.append(fact)
    facts.append({"id": "f3", "text": "Joo is considering buying a pen next month.", "subject": "e1",
                  "predicate": "considering_buying", "object_text": "a pen", "object_entity": None,
                  "kind": "event", "status": "planned", "negated": False, "event_id": "plan1",
                  "speech_act": "assertion", "qualifiers": [], "context_evidence": [],
                  "event_time": {"expression": "next month", "anchor": "report_date",
                                 "program": {"kind": "period", "canonical": "next month", "offset": 1, "unit": "month"}}, "quantity": None,
                  "evidence": [{"source_id": source_prefix + "d3",
                                "quote": "I am considering buying a pen next month."}], "links": []})
    return {"entities": [{"id": "e1", "name": "Joo", "kind": "person", "aliases": []},
                         {"id": "e2", "name": "notebooks", "kind": "object", "aliases": []}],
            "facts": facts,
            "summary": {"text": "Joo corrected the notebook purchase quantity from two to three; the pen purchase is only a plan.",
                        "evidence": [{"source_id": source_prefix + "d3", "quote": MESSAGES[2]["content"]}]}}


class FixtureClient:
    def __init__(self):
        self.receipts = []

    def complete(self, cfg, messages, *, stage, json_mode=False):
        if stage != "extract":
            raise RuntimeError("Offline fixture supports extraction only; it cannot simulate model quality")
        receipt = {"stage": stage, "status": "offline_fixture", "http_requests": 0,
                   "requested_model": "fixture-not-a-model", "request_sha256": digest(messages)}
        self.receipts.append(receipt)
        payload = extraction_fixture()
        if '"earlier_context":' in messages[-1]["content"]:
            # Use the same source format as the configured writer. The final
            # dialogue turn contains two distinct statements in this fixture.
            def ref(turn, number):
                return {"span_id": f"demo::turn:{turn}#{number}"}
            original, correction, plan = payload["facts"]
            original["evidence"] = [ref("d1", 1)]
            correction["evidence"] = [ref("d3", 1)]
            correction["links"][0]["evidence"] = [ref("d3", 1)]
            plan["evidence"] = [ref("d3", 2)]
            payload["summary"]["evidence"] = [ref("d3", 1), ref("d3", 2)]
        return Completion(json.dumps(payload), receipt)

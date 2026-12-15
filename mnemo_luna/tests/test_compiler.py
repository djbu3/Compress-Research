"""Offline, label-free compiler tests. No model answers or benchmark data."""
from copy import deepcopy
import json
import random
import unittest

from mnemo_luna import Memory
from mnemo_luna.compiler import render_compiled
from mnemo_luna.transport import Completion
from mnemo_luna.demo import MESSAGES, extraction_fixture
from mnemo_luna.retrieval import build_items, retrieve
from mnemo_luna.schema import normalize_turns, validate_extraction


def _session(key, *texts, date="2026-01-01", role="user"):
    return dict(session_id=key, turns=normalize_turns([
        {"content": text, "role": role} for text in texts
    ], key), reported_at=date, facts=[])


def _claim(session, text, *, speech_act="assertion", kind="state", value=None,
           unit="minutes", scope=None, condition=None):
    sid = session["session_id"]
    source = session["turns"][0]
    entry = {"source_id": source["id"], "quote": source["content"]}
    qualifiers = [dict(kind=k, text=v, evidence=[entry], source_ids=[source["id"]])
                  for k, v in (("scope", scope), ("condition", condition)) if v]
    claim = dict(id=sid + "::fact:f1", text=text, kind=kind, speech_act=speech_act,
                 quantity={"value": value, "unit": unit} if value else None,
                 source_ids=[source["id"]], evidence=[entry], status="completed",
                 negated=False, subject=sid + "::entity:e1", subject_name="Redis",
                 predicate="ttl", qualifiers=qualifiers, links=[])
    session["facts"].append(claim)
    return claim


class CompilerTests(unittest.TestCase):
    def test_default_is_legacy_and_does_not_rewrite_store(self):
        s = _session("a", "Unrelated")
        _claim(s, "Use it", condition="Visualizations")
        before = deepcopy(s)
        self.assertEqual(retrieve([s], "Visualizations"), retrieve([s], "Visualizations", compiler=False))
        self.assertEqual(retrieve([s], "Visualizations")["sources"], [])
        self.assertEqual(render_compiled(retrieve([s], "Use it")), "")
        self.assertTrue(retrieve([s], "Visualizations", compiler=True)["facts"])
        self.assertEqual(s, before)
        with self.assertRaises(ValueError):
            retrieve([s], "x", compiler="false")

    def test_raw_backfill_preserves_source_ids_and_prefers_new_sessions(self):
        records = [_session("a", "caching caching", "caching caching", "caching"),
                   _session("b", "caching in another session with more details")]
        base = retrieve(records, "caching", k=3, neighbor_turns=0)
        result = retrieve(records, "caching", k=3, neighbor_turns=0, compiler=True)
        self.assertEqual(len(result["items"]), 3)
        self.assertEqual(result["trace"]["compiler_new_sessions"], ["b"])
        self.assertEqual(len(result["trace"]["compiler_added_ids"]), 1)
        self.assertEqual(len(result["trace"]["compiler_redundant_ids"]), 1)
        self.assertTrue({s["id"] for s in base["sources"]} < {s["id"] for s in result["sources"]})
        self.assertFalse(result["trace"]["evidence_exhaustive"])

    def test_raw_backfill_preserves_random_ranked_sources_including_neighbors(self):
        rng = random.Random(20261215)
        sessions = [_session(str(i), *[" ".join(rng.choices(["apples", "lemons", "pears"], k=j + 1))
                                     for j in range(8)]) for i in range(7)]
        for k in (1, 2, 7, 11, 40, 200):
            for query in ("apples", "missing", "lemons pears"):
                control = retrieve(sessions, query, k=k)
                result = retrieve(sessions, query, k=k, compiler=True)
                self.assertEqual(len(result["items"]), len(control["items"]))
                self.assertTrue({s["id"] for s in control["sources"]} <= {s["id"] for s in result["sources"]})

    def test_backfill_cannot_add_a_session_based_only_on_a_question_word(self):
        records = [_session("a", "caching caching", "caching caching", "caching"),
                   _session("b", "what" + " details" * 100),
                   _session("c", "unrelated details"), _session("d", "other details")]
        self.assertEqual({s["session_id"] for s in retrieve(records, "what caching", k=3)["sources"]}, {"a"})
        result = retrieve(records, "what caching", k=3, neighbor_turns=0, compiler=True)
        self.assertEqual(result["trace"]["compiler_new_sessions"], [])
        self.assertNotIn("b", {s["session_id"] for s in result["sources"]})

    def test_instruction_trigger_is_support_even_outside_ranked_results(self):
        s = _session("a", "For plots export files")
        instruction = _claim(s, "Export files", speech_act="instruction",
                             kind="instruction", condition="When plotting")
        top = _session("b", "plotting " * 20)
        result = retrieve([s, top], "plotting", k=1, compiler=True)
        self.assertEqual(result["items"][0]["session_id"], "b")
        self.assertEqual(result["trace"]["compiler_instruction_ids"], [instruction["id"]])
        self.assertEqual(len(result["facts"]), 1)
        self.assertIn("condition=When plotting", render_compiled(result))
        self.assertIn("a::turn:t0", render_compiled(result))
        self.assertEqual(len([i for i in build_items([s], compiler=True) if i["kind"] == "qualifier"]), 1)

    def test_no_instruction_promotion_for_assistant_attributed_or_irrelevant_rules(self):
        s = _session("a", "Export diagrams", role="assistant")
        t = _session("b", "Someone requested files")
        u = _session("c", "Include an example")
        for record in (s, t, u):
            _claim(record, "Export files", speech_act="instruction",
                   kind="instruction", condition="When plotting" if record is not u else "For travel")
        q = deepcopy(t["facts"][0]["qualifiers"][0])
        q.update(kind="attribution", text="Someone")
        t["facts"][0]["qualifiers"].append(q)
        bundle = retrieve([s, t, u], "plotting", compiler=True)
        self.assertEqual(bundle["trace"]["compiler_instruction_ids"], [])
        self.assertNotIn("User instruction candidates", render_compiled(bundle))

    def test_scope_property_group_requires_compatible_reports(self):
        s = _session("s1", "Original 15 minutes for recent translations")
        t = _session("s2", "Changed to 1200 seconds", date="2026-01-02")
        _claim(s, "Original 15 minutes", value="15", scope="Recent translations")
        new = _claim(t, "Changed to 1200 seconds", value="1200", unit="seconds",
                     scope="recent translations")
        records = [s, t]
        for index, kwargs in enumerate([
            {"scope": "Authentication"}, {"condition": "Only for VIP requests"},
            {"scope": None}, {"unit": "months"}, {"speech_act": "request"}, {"kind": "event"},
            {"negated": True}, {"status": "planned"}, {"subject_name": "Other"},
            {"predicate": "average_latency"}, {"unresolved_references": ["it"]},
        ]):
            other = _session(f"z{index}", "Other claim")
            f = _claim(other, "Other claim", scope=kwargs.pop("scope", "Recent translations"),
                       value="25", unit=kwargs.pop("unit", "minutes"), condition=kwargs.pop("condition", None))
            f.update(kwargs)
            records.append(other)
        result = retrieve(records, "Original", k=1, compiler=True)
        self.assertEqual(result["trace"]["compiler_property_peers"], [new["id"]])
        self.assertEqual(len(result["facts"]), 2)
        rendered = render_compiled(result)
        self.assertIn("Candidate reports", rendered)
        self.assertIn("900 seconds", rendered)
        self.assertIn("1200 seconds", rendered)
        self.assertNotIn("Other claim", rendered)
        self.assertNotIn("corrects", rendered)
        filtered = retrieve(records, "Original", k=1, compiler=True, as_of="2026-01-01")
        self.assertEqual(filtered["trace"]["compiler_property_peers"], [])
        self.assertNotIn("1200 seconds", str(filtered["sources"]))

    def test_historical_context_never_promotes_unrelated_claims_or_neighbors(self):
        s = _session("history", "A plain antecedent", "Nearby text")
        t = _session("new", "I restored it")
        _claim(s, "An unrelated claim")
        current = _claim(t, "restoredbinding")
        current.update(historical_evidence=[dict(source_id=s["turns"][0]["id"], quote="antecedent")],
                       unresolved_references=["it"])
        for mode in (False, True):
            result = retrieve([s, t], "restoredbinding", k=1, compiler=mode)
            self.assertEqual([f["id"] for f in result["facts"]], [current["id"]])
            self.assertEqual(result["facts"][0]["source_ids"], ["new::turn:t0"])
            self.assertEqual(result["trace"]["historical_context_source_ids"], ["history::turn:t0"])
            self.assertEqual(result["trace"]["neighbor_source_ids"], [])
            self.assertEqual(len(result["sources"]), 2)
            rendered = render_compiled(result)
            self.assertIn("antecedent", rendered)
            self.assertIn("Unresolved references", rendered)
            result["sources"][0]["content"] = "Changed"
            with self.assertRaises(ValueError):
                render_compiled(result)

    def test_ineligible_or_modified_history_stops_before_embedding(self):
        prior = _session("before", "Old")
        s = _session("current", "Now")
        f = _claim(s, "Current")
        f["historical_evidence"] = [{"source_id": "before::turn:t0", "quote": "Old"}]
        class FailEmbed:
            def embed(self, texts):
                raise AssertionError("Invalid history must fail before embedding")
        for sessions in ([s, prior], [s], [dict(prior, reported_at="2027-01-01"), s]):
            with self.assertRaises(ValueError):
                retrieve(sessions, "Current", embedder=FailEmbed())
        with self.assertRaises(ValueError):
            retrieve([dict(prior, reported_at="2027-01-01"), s], "Current",
                     as_of="2026-01-02", embedder=FailEmbed())
        f["historical_evidence"][0]["quote"] = "Missing"
        with self.assertRaises(ValueError):
            retrieve([prior, s], "Current", embedder=FailEmbed())

    def test_history_requires_a_single_history_and_known_eligible_antecedents(self):
        s = _session("old", "reference")
        t = _session("now", "it")
        f = _claim(t, "it")
        f["historical_evidence"] = [{"source_id": "old::turn:t0", "quote": "reference"}]
        for label in ("user_id", "history_id"):
            with self.assertRaisesRegex(ValueError, "single user history"):
                retrieve([{**s, label: "A"}, {**t, label: "B"}], "it", compiler=True)
        with self.assertRaisesRegex(ValueError, "unknown or later report"):
            retrieve([dict(s, reported_at=None), t], "it", compiler=True)
        t["provenance"] = {"history_source_ids": []}
        with self.assertRaisesRegex(ValueError, "outside the writer"):
            retrieve([s, t], "it", compiler=True)

    def test_explicit_correction_survives_independent_of_luna_brief(self):
        turns = normalize_turns(MESSAGES, "demo")
        session = {"session_id": "demo", "turns": turns, "reported_at": "2026-12-15",
                   **validate_extraction(extraction_fixture(), turns, "demo", "2026-12-15")}
        result = retrieve([session], "notebooks", k=1, compiler=True)
        rendered = render_compiled(result)
        self.assertIn("demo::fact:f2 corrects demo::fact:f1 [demo::turn:d3]", rendered)
        result["facts"][1]["links"][0]["evidence"][0]["quote"] = "Unsupported"
        with self.assertRaises(ValueError):
            render_compiled(result)


    def test_production_reader_retains_link_when_brief_omits_it(self):
        class Writer:
            def __init__(self):
                self.calls, self.receipts = [], []

            def complete(self, cfg, messages, *, stage, json_mode=False):
                self.calls.append((stage, messages[-1]["content"]))
                receipt = {"stage": stage, "http_requests": 0, "status": "synthetic"}
                self.receipts.append(receipt)
                if stage == "extract":
                    return Completion(json.dumps(extraction_fixture()), receipt)
                if stage == "distill":
                    return Completion(json.dumps({"brief": "Purchase [demo::turn:d1]",
                                                  "source_ids": ["demo::turn:d1"],
                                                  "uncertainties": []}), receipt)
                return Completion("Synthetic answer [demo::turn:d3]", receipt)

        client = Writer()
        config = {"pipeline": {"compiler": True}, "storage": {"path": ":memory:"},
                  "embeddings": {"enabled": False}}
        with Memory(config, client=client) as memory:
            memory.add(MESSAGES, "owner", "2026-12-15", "demo")
            result = memory.answer("How many notebooks?", "owner", distill=True)
        self.assertEqual([stage for stage, _ in client.calls], ["extract", "distill", "answer"])
        self.assertNotIn("corrects", result["brief"]["brief"])
        for stage, body in client.calls[1:]:
            self.assertIn("demo::fact:f2 corrects demo::fact:f1 [demo::turn:d3]", body, stage)


if __name__ == "__main__":
    unittest.main()

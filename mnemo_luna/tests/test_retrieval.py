from __future__ import annotations

import copy
import unittest

from mnemo_luna.retrieval import BM25, build_items, retrieve, tokenize


def session(sid="s1", reported_at="2024-06-01", contents=None):
    contents = contents or ["Joo bought two guitars."]
    return {
        "session_id": sid, "reported_at": reported_at,
        "turns": [{"id": f"{sid}::turn:t{i}", "dia_id": f"t{i}", "role": "user",
                   "speaker": "Joo", "content": content, "position": i}
                  for i, content in enumerate(contents)],
        "entities": [], "facts": [], "summary": {"text": "", "source_ids": [], "evidence": []},
        "warnings": [],
    }


def fact(s, fid="f1", text=None, turn=0, event_id=None):
    source = s["turns"][turn]
    return {
        "id": f"{s['session_id']}::fact:{fid}", "text": text or source["content"],
        "subject": f"{s['session_id']}::entity:e1", "subject_name": "Joo",
        "object_entity": None, "object_name": None, "object_text": "guitars",
        "predicate": "bought", "kind": "event", "status": "completed", "negated": False,
        "event_id": event_id,
        "event_time": {"expression": None, "start": None, "end": None,
                       "precision": "unknown", "ambiguous": False},
        "quantity": {"value": "2", "unit": "guitars"},
        "evidence": [{"source_id": source["id"], "quote": source["content"]}],
        "source_ids": [source["id"]], "reported_at": s["reported_at"], "links": [],
    }


class RecordingEmbedder:
    def __init__(self):
        self.calls = []

    def embed(self, texts):
        self.calls.append(list(texts))
        return [[1.0, 0.0] if "cat" in text.lower() or "feline" in text.lower() else [0.0, 1.0]
                for text in texts]


class RetrievalTests(unittest.TestCase):
    def test_unicode_and_negation_are_indexed(self):
        tokens = tokenize("Joo는 서울에서 안 샀다. never bought 4-5.")
        self.assertIn("서울에서", tokens)
        self.assertIn("never", tokens)
        self.assertIn("4-5", tokens)
        scores = BM25(["서울에서 살아요", "부산에서 살아요"]).score("서울에서")
        self.assertGreater(scores[0], 0)
        self.assertEqual(scores[1], 0)

    def test_no_sparse_match_is_not_arbitrary_evidence(self):
        bundle = retrieve([session()], "xylophone", neighbor_turns=0)
        self.assertEqual(bundle["items"], [])
        self.assertEqual(bundle["sources"], [])
        self.assertFalse(bundle["trace"]["evidence_exhaustive"])

    def test_fact_and_query_view_are_one_ranked_unit(self):
        s = session()
        s["facts"] = [fact(s)]
        views = build_items([s])
        fact_views = [row for row in views if row.get("fact_id")]
        self.assertEqual(len(fact_views), 2)
        self.assertEqual(len({row["canonical_id"] for row in fact_views}), 1)
        bundle = retrieve([s], "Joo bought guitars", k=20, neighbor_turns=0)
        self.assertEqual(len([row for row in bundle["items"] if row.get("fact_id")]), 1)
        self.assertEqual(len(bundle["facts"]), 1)
        self.assertNotIn("fact_query", [row["kind"] for row in bundle["items"]])

    def test_identical_text_in_two_sessions_is_not_one_occurrence(self):
        first, second = session("s1"), session("s2", "2024-06-02")
        first["facts"], second["facts"] = [fact(first)], [fact(second)]
        bundle = retrieve([first, second], "Joo bought guitars", k=20, neighbor_turns=0)
        self.assertEqual(len(bundle["facts"]), 2)
        self.assertEqual({row["session_id"] for row in bundle["sources"]}, {"s1", "s2"})

    def test_aliases_enrich_only_explicit_local_entity_search(self):
        s = session()
        f = fact(s)
        s["facts"] = [f]
        s["entities"] = [{"id": f["subject"], "name": "Joo", "aliases": ["kw4nu6"]}]
        bundle = retrieve([s], "kw4nu6", k=1, neighbor_turns=0)
        self.assertEqual([row["id"] for row in bundle["facts"]], [f["id"]])

    def test_cutoff_filters_before_indexing_and_embeddings(self):
        earlier = session("past", "2024-06-01", ["A cat meeting is planned for July."])
        later = session("future", "2024-06-03", ["FORBIDDEN future cat report about an event in May."])
        unknown = session("unknown", None, ["FORBIDDEN unknown cat report."])
        earlier["facts"] = [fact(earlier)]
        earlier["facts"][0]["status"] = "planned"
        earlier["facts"][0]["event_time"] = {"start": "2024-07-01", "end": "2024-07-31", "precision": "month"}
        embedding = RecordingEmbedder()
        bundle = retrieve([earlier, later, unknown], "feline", embedder=embedding, as_of="2024-06-02")
        self.assertFalse(any("FORBIDDEN" in value for call in embedding.calls for value in call))
        self.assertEqual(bundle["trace"]["excluded_future_sessions"], ["future"])
        self.assertEqual(bundle["trace"]["excluded_unknown_date_sessions"], ["unknown"])
        self.assertEqual({row["session_id"] for row in bundle["sources"]}, {"past"})
        self.assertEqual(bundle["facts"][0]["event_time"]["start"], "2024-07-01")

    def test_neighbors_do_not_cross_sessions_or_expand_recursively(self):
        s = session(contents=["outer left", "immediate left", "needle", "immediate right", "outer right"])
        other = session("s2", contents=["different session"])
        bundle = retrieve([s, other], "needle", k=1, neighbor_turns=1)
        self.assertEqual([row["position"] for row in bundle["sources"]], [1, 2, 3])
        self.assertEqual(bundle["trace"]["source_count"], 3)
        self.assertEqual(len(bundle["trace"]["neighbor_source_ids"]), 2)

    def test_explicit_corrections_expand_in_both_directions_and_preserve_old(self):
        s = session(contents=["The antique guitar cost 50.", "Correction: the replacement cost 70."])
        old = fact(s, "old", turn=0)
        new = fact(s, "new", turn=1)
        new["links"] = [{"relation": "corrects", "target_fact_id": old["id"],
                         "evidence": new["evidence"], "source_ids": new["source_ids"]}]
        s["facts"] = [old, new]
        for query in ("antique", "replacement"):
            with self.subTest(query=query):
                bundle = retrieve([s], query, k=1, neighbor_turns=0)
                self.assertEqual({row["id"] for row in bundle["facts"]}, {old["id"], new["id"]})
                self.assertEqual({row["content"] for row in bundle["sources"]}, {t["content"] for t in s["turns"]})
                self.assertIn("50", next(row["text"] for row in bundle["facts"] if row["id"] == old["id"]))

    def test_link_cycles_terminate_and_recover_relation_source(self):
        s = session(contents=["redtoken", "bluetoken", "Those two reports conflict."])
        a, b = fact(s, "a", turn=0), fact(s, "b", turn=1)
        relation_source = s["turns"][2]
        a["links"] = [{"relation": "contradicts", "target_fact_id": b["id"],
                       "source_ids": [relation_source["id"]],
                       "evidence": [{"source_id": relation_source["id"], "quote": relation_source["content"]}]}]
        b["links"] = [{"relation": "contradicts", "target_fact_id": a["id"],
                       "source_ids": [relation_source["id"]], "evidence": a["links"][0]["evidence"]}]
        s["facts"] = [a, b]
        bundle = retrieve([s], "redtoken", k=1, neighbor_turns=0)
        self.assertEqual(len(bundle["facts"]), 2)
        self.assertEqual(len(bundle["sources"]), 3)

    def test_event_expansion_uses_session_and_event_identity(self):
        first = session(contents=["needle event start", "the same event ended"])
        unrelated = session("s2", contents=["a different event"])
        first["facts"] = [fact(first, "a", turn=0, event_id="event:1"), fact(first, "b", turn=1, event_id="event:1")]
        unrelated["facts"] = [fact(unrelated, "c", event_id="event:1")]
        bundle = retrieve([first, unrelated], "needle", k=1, neighbor_turns=0)
        self.assertEqual({row["id"] for row in bundle["facts"]}, {f["id"] for f in first["facts"]})
        self.assertNotIn(unrelated["facts"][0]["id"], bundle["trace"]["event_peer_fact_ids"])

    def test_missing_link_cannot_reintroduce_a_future_source(self):
        first = session(contents=["needle in the old report"])
        future = session("future", "2025-01-01", ["FUTURE should never appear"])
        a, b = fact(first), fact(future)
        a["links"] = [{"relation": "same_event", "target_fact_id": b["id"],
                       "source_ids": b["source_ids"], "evidence": b["evidence"]}]
        first["facts"], future["facts"] = [a], [b]
        bundle = retrieve([first, future], "needle", k=1, neighbor_turns=0, as_of="2024-12-31")
        self.assertEqual(bundle["facts"][0]["links"], [])
        self.assertTrue(bundle["warnings"])
        self.assertNotIn("FUTURE", str(bundle["sources"]))

    def test_dense_search_can_recall_without_keyword_overlap(self):
        s = session(contents=["I have a cat.", "I repair engines."])
        embedding = RecordingEmbedder()
        bundle = retrieve([s], "feline", embedder=embedding, k=1, neighbor_turns=0)
        self.assertEqual(bundle["trace"]["sparse_candidates"], 0)
        self.assertGreater(bundle["trace"]["dense_candidates"], 0)
        self.assertTrue(any("cat" in row["content"] for row in bundle["sources"]))
        self.assertEqual(embedding.calls[-1], ["feline"])

    def test_bad_dense_response_is_an_error_not_a_silent_sparse_fallback(self):
        class Broken:
            def embed(self, texts):
                return [[float("nan"), 0] for _ in texts]
        with self.assertRaisesRegex(ValueError, "non-finite"):
            retrieve([session()], "guitars", embedder=Broken())

    def test_invalid_source_identity_is_rejected(self):
        s = session()
        s["facts"] = [fact(s)]
        s["facts"][0]["source_ids"] = ["fake:first-turn"]
        with self.assertRaisesRegex(ValueError, "valid source"):
            build_items([s])
        with self.assertRaisesRegex(ValueError, "Duplicate session"):
            build_items([session(), session()])

    def test_empty_store_uses_no_embedding_request(self):
        embedding = RecordingEmbedder()
        bundle = retrieve([], "hello", embedder=embedding)
        self.assertEqual(embedding.calls, [])
        self.assertEqual(bundle["sources"], [])

    def test_bad_control_values_are_not_silently_accepted(self):
        for kwargs in ({"k": 0}, {"neighbor_turns": -1}, {"as_of": "2024-99-01"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                retrieve([session()], "question", **kwargs)
        with self.assertRaises(ValueError):
            retrieve([session()], " ")

    def test_retrieval_does_not_mutate_stored_facts(self):
        s = session()
        s["facts"] = [fact(s)]
        original = copy.deepcopy(s)
        retrieve([s], "guitars", k=4)
        self.assertEqual(s, original)


if __name__ == "__main__":
    unittest.main()

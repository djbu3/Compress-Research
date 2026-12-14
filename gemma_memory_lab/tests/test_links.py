import json
import unittest

from gemma_memory_lab.links import build_links, expand_links
from gemma_memory_lab.pipeline import Pipeline
from gemma_memory_lab.writer import build_memory
from test_pipeline import ScriptedClient, ScriptedRetriever, public


def fixture():
    texts = ["I own a piano.", "Do you still play it?", "Yesterday I bought a violin.",
             "I'll sell it tomorrow.", "Correction, I might keep it."]
    history = {"bank_key": "a", "group_id": "g", "sessions": [
        {"session_id": "1", "date": "1:56 pm on 8 May, 2023", "turns": [
            {"id": str(i), "speaker": "A", "text": text, "caption": "instrument" if i == 2 else None}
            for i, text in enumerate(texts)]},
        {"session_id": "2", "turns": [{"id": "0", "text": "Unrelated."}]}]}
    return build_memory({"histories": [history]})["banks"]["a"]


class LinkTests(unittest.TestCase):
    def test_one_hop_does_not_merge_events_or_cross_sessions(self):
        raw = fixture()
        bank = build_links(raw)
        self.assertEqual([i["memory"] for i in raw], [i["memory"] for i in bank])
        self.assertNotIn("dialogue_links", raw[0]["metadata"])
        self.assertEqual(set(expand_links(bank, [2])), {1, 2, 3, 4})
        self.assertEqual(set(expand_links(bank, [3])), {1, 2, 3, 4})
        self.assertEqual(expand_links(bank, [6]), [6])
        self.assertEqual(bank[2]["metadata"]["temporal_annotations"][0]["start"], "2023-05-07")
        self.assertEqual(bank[4]["metadata"]["temporal_annotations"][0]["start"], "2023-05-09")

    def test_card_removal_keeps_linked_facts_in_fresh_brief(self):
        bank = build_links(fixture())
        bank.append({"id": "card", "memory": "BAD_REPLACEMENT", "metadata": {
            "subtype": "profile_update", "source_item_ids": [bank[0]["id"], bank[2]["id"]]}})
        q = public()
        q.pop("question_date")  # This mixed fixture has no history-wide cutoff.
        core, reader = ScriptedClient(["two mentions"]), ScriptedClient(["uncertain"])
        result = Pipeline(core, reader, ScriptedRetriever({q["question"]: [7]}), bank,
                          {"remove_profile_updates": True, "expand_dialogue": True}).run(q, "brief")
        trace = result["trace"]
        self.assertEqual(trace["brief_seed_ids"], ["card"])
        self.assertNotIn("card", trace["brief_source_ids"])
        self.assertTrue({bank[0]["id"], bank[2]["id"]}.issubset(trace["brief_source_ids"]))
        self.assertNotIn("BAD_REPLACEMENT", json.dumps(core.calls))

    def test_invalid_links_fail_closed(self):
        bank = build_links(fixture())
        for ref in ("missing", bank[-1]["id"], bank[5]["id"]):
            bank[0]["metadata"]["dialogue_links"] = [ref]
            with self.assertRaises(ValueError):
                expand_links(bank, [0])

    def test_named_speaker_and_linked_reply_are_retrievable_without_mutating_text(self):
        from gemma_memory_lab.retrieval import Retriever
        bank = build_links(fixture())
        self.assertEqual(Retriever(bank, mode="bm25").search("A", 10).count(6), 0)
        self.assertIn(3, Retriever(bank, mode="speaker").search("A", 10))
        self.assertEqual(Retriever(bank, mode="bm25").search("violin", 5), [2])
        result = Retriever(bank, mode="dialogue").search("violin", 5)
        self.assertEqual(result[0], 2)
        self.assertEqual(set(result), {1, 2, 3, 4})
        self.assertEqual(bank[2]["memory"], "Yesterday I bought a violin.")
        with self.assertRaisesRegex(ValueError, "link"):
            Retriever(fixture(), mode="dialogue")
        self.assertEqual(Retriever([], mode="dialogue").search("violin", 5), [])

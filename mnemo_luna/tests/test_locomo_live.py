"""Exercise the complete paired runner with mock completions, no external traffic."""
import json
from dataclasses import replace
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from mnemo_luna import Config
from mnemo_luna.locomo_live import JUDGE_FILE, plan, run, summarize
from mnemo_luna.transport import Completion


def dataset():
    return [{"user_id": "conv-41",
             "sessions": [{"session_id":"S1", "reported_at":"2026-01-01",
                           "messages":[{"content":"Redis setting was changed.", "dia_id":"D1:1"}]},
                          {"session_id":"S2", "reported_at":"2026-01-02",
                           "messages":[{"content":"Redis setting now twenty.", "dia_id":"D2:1"}]}],
             "questions":[{"qid":"conv-41:1", "question":"Which Redis setting?", "category":4,
                           "gold":"PRIVATE_EXPECTED", "evidence":["EVALUATION_ONLY"]}]}]


class LiveExperiment(TestCase):
    def setUp(self):
        self.cfg = Config.from_dict({"use_distill":True, "pipeline": {
            "compiler":True, "partial_validation":True, "span_sources":True,
            "history":"retrieve", "structured_brief":True, "direct_on_invalid_brief":True,
            "refocus":True}, "embeddings":{"enabled":False}})
        self.data = dataset()
        self.template = JUDGE_FILE.read_text(encoding="utf-8")
        self.calls = []
        self.respond_invalid = False
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.destination = Path(temp.name)

    def factory(self):
        parent = self

        class Fake:
            def __init__(self):
                self.receipts = []

            def complete(self, cfg, messages, *, stage, json_mode=False):
                prompt = messages[-1]["content"]
                parent.calls.append((stage, prompt))
                if stage == "judge":
                    reply = {"label":"MALFORMED" if parent.respond_invalid else "CORRECT"}
                elif stage == "answer":
                    reply = "twenty [S2::turn:D2%3A1]"
                elif stage == "distill":
                    if "competing reports" in prompt:
                        reply = {"task":"recall", "related":[], "missing":[], "conflicts":[],
                                 "direct":[{"claim":"new setting","source_ids":["S2::turn:D2%3A1"]}]}
                    else:
                        reply = {"brief":"setting [S2::turn:D2%3A1]",
                                 "source_ids":["S2::turn:D2%3A1"], "uncertainties":[]}
                else:
                    inputs = json.loads(prompt.split("\nConversation:\n", 1)[1])
                    if "current" in inputs:
                        refs = [{"span_id":inputs["current"][0]["id"]}]
                    else:
                        refs = [{"source_id":inputs["transcript"][0]["id"],
                                 "quote":inputs["transcript"][0]["content"]}]
                    reply = {"entities":[], "facts":[], "summary":{"text":"Redis setting", "evidence":refs}}
                receipt = {"stage":stage, "http_requests":1}
                self.receipts.append(receipt)
                return Completion(json.dumps(reply) if json_mode else reply, receipt)

        return Fake()

    def arguments(self):
        return self.data,self.cfg,["strict","recovery","complete"],3,self.cfg.reader,self.template

    def test_actual_runner_reuses_writers_and_never_exposes_gold_outside_judge(self):
        r = run(*self.arguments(), self.destination, 2, factory=self.factory)
        self.assertEqual(r["planned_rows"],9)
        self.assertFalse(r["degraded"])
        self.assertEqual(r["overall"]["results"]["complete"]["median_accuracy"], 1)
        for stage, count in (("extract",4), ("distill",9), ("answer",9), ("judge",3)):
            self.assertEqual(sum(k == stage for k,p in self.calls), count)
        for stage, prompt in self.calls:
            self.assertEqual(stage == "judge","PRIVATE_EXPECTED" in prompt)
            self.assertNotIn("EVALUATION_ONLY",prompt)
            if stage == "extract":
                self.assertNotIn("Which Redis setting?",prompt)
        self.calls.clear()
        self.assertEqual(r, run(*self.arguments(),self.destination,2,factory=self.factory))
        self.assertFalse(self.calls)
        self.data[0]["questions"][0]["gold"] = "changed"
        with self.assertRaisesRegex(ValueError, "Manifest changed"):
            run(*self.arguments(),self.destination,2,factory=self.factory)

    def test_parallel_dense_run_covers_live_switches_and_diagnostic_contrast(self):
        cfg = replace(self.cfg, embeddings=replace(self.cfg.embeddings, enabled=True, dims=2),
                      pipeline=replace(self.cfg.pipeline, lexical=True))
        def embed(encoder, texts):
            return [[1., float(len(t))] for t in texts]
        with patch("mnemo_luna.locomo_live.CachedEmbedder.embed", embed):
            report = run(self.data, cfg, ["strict","lexical","no_history","complete"],
                         1, cfg.reader, self.template, self.destination, 2, factory=self.factory)
        self.assertEqual(report["overall"]["matched"]["complete_vs_no_history"]["median_delta"], 0)
        self.assertEqual(len(report["overall"]["matched"]), 6)
        self.assertTrue(all(v["raw_only"] == 0 for v in report["writers"]["conv-41"].values()))
        # strict and lexical share all writer calls. Both span writers share the first session.
        self.assertEqual(sum(stage == "extract" for stage, _ in self.calls),5)

    def test_invalid_grades_count_zero_and_mask_no_rows(self):
        self.respond_invalid = True
        r = run(*self.arguments(),self.destination,2,factory=self.factory)
        self.assertTrue(r["degraded"])
        self.assertEqual(r["overall"]["results"]["complete"]["median_accuracy"],0)
        with self.assertRaisesRegex(ValueError,"Missing or duplicate"):
            summarize([],plan(*self.arguments()),self.data)

    def test_empty_or_duplicate_arms_rejected(self):
        for arms in ([],["strict"],["complete","complete"]):
            with self.assertRaises(ValueError):
                plan(self.data,self.cfg,arms,1,self.cfg.reader,self.template)

    def test_no_history_control_changes_one_flag_only(self):
        arms = ["strict", "no_history", "complete"]
        manifest = plan(self.data,self.cfg,arms,3,self.cfg.reader,self.template)
        variants = manifest["pipelines"]
        self.assertEqual({**variants["complete"], "history":"off"}, variants["no_history"])
        self.assertEqual(6, manifest["writer_request_upper_bound"])

"""Offline regression suite. No model calls."""
import json
from pathlib import Path
import tempfile
from contextlib import chdir
import unittest

import prepare
import qa
import scorer

DATA = json.loads(Path("data_manifest.json").read_text())


class DataTests(unittest.TestCase):
    def test_release_views(self):
        split = json.loads(Path("split_manifest.json").read_text())
        self.assertEqual(split["dev"][0],"conv-41")
        self.assertEqual(len(split["eval"]),7)
        self.assertEqual(len(set(split["dev"]+split["eval"])),10)
        self.assertTrue(split["retrospective"])
        for row in DATA["conversations"]:
            conv = row["sample_id"]
            payload = Path(f"inputs/{conv}.json").read_bytes()
            self.assertEqual(prepare.sha(payload),row["inputs_sha256"])
            history = json.loads(payload)
            self.assertEqual([s["session"] for s in history],list(range(1,len(history)+1)))
            self.assertFalse(row["timestamp_inversions"])
            for s in history:
                self.assertEqual(set(s), {"session", "date", "turns"})
                for t in s["turns"]:
                    self.assertEqual(set(t), {"speaker","text","dia_id"})
        conv26 = next(c for c in DATA["conversations"] if c["sample_id"]=="conv-26")
        self.assertEqual(conv26["orphan_timestamps"],list(range(20,36)))

    def test_full_score_adapter(self):
        qas = []
        for c in DATA["conversations"]:
            payload = Path(f"offline/{c['sample_id']}.json").read_bytes()
            self.assertEqual(prepare.sha(payload),c["offline_sha256"])
            qas.extend(json.loads(payload))
        self.assertEqual(len(qas),1986)
        self.assertEqual(sum("answer" not in q for q in qas),444)
        self.assertTrue(all("answer" in q or q["category"] == 5 for q in qas))
        self.assertEqual(sum(type(q.get("answer")) == int for q in qas),6)
        values = scorer.score_many(qas,["not mentioned"] * len(qas))
        self.assertEqual(sum(v for v,q in zip(values,qas) if q["category"]==5),446)
        self.assertTrue(all(0 <= v <= 1 for v in values))

    def test_category_rules(self):
        cases = [
            ({"category":1, "answer":"radio, newspaper"}, "radio", 0.5),
            ({"category":2, "answer":1990}, "1990", 1),
            ({"category":3, "answer":"the dogs; unrelated"}, "dog", 1),
            ({"category":4, "answer":"cat and dog"}, "cat", 2/3),
            ({"category":5, "adversarial_answer":"red"}, "red", 0),
            ({"category":5}, "Not mentioned", 1),
            ({"category":5, "answer":"red"}, "no information available", 1),
        ]
        for row,pred,expected in cases:
            self.assertAlmostEqual(scorer.score(row,pred),expected)
        with self.assertRaises(KeyError):
            scorer.score({"category":4},"red")

    def test_qa_untrusted_text(self):
        expected = Path("handoff.md").read_text().split("### P6 —",1)[1].split("```text\n",1)[1].split("\n```",1)[0]
        self.assertEqual(qa.P6,expected)
        self.assertIn("MEMORY:\n$question{question}\n\nQUESTION:\n???",qa.prompt("$question{question}", "???"))
        self.assertEqual(qa.parse('```json\n{"answer":4}\n```'),"4")
        malformed = qa.request("ignored", lambda *args:dict(text="bad JSON",error=None))
        self.assertEqual(malformed["prediction"],"")
        self.assertTrue(malformed["error"])
        self.assertEqual(scorer.score({"category":5},malformed["prediction"]),0)

    def test_endpoint_only_and_resume(self):
        # Strictly synthetic. Exercise on-disk format, firewall and recovery without GPU.
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            d = Path("fake/c/B_B")
            d.mkdir(parents=True)
            def write(obj, path):
                Path(path).parent.mkdir(parents=True,exist_ok=True)
                Path(path).write_text(json.dumps(obj))
                return prepare.sha(Path(path).read_bytes())
            h = write([dict(question=f"Question {i}",answer="CANARY",evidence=["SECRET"],category=4) for i in range(4)],
                      "offline/c.json")
            write(dict(conversations=[dict(sample_id="c",sessions=[dict(session=1),dict(session=2)],offline_sha256=h)]),
                  "data_manifest.json")
            write(dict(memory="SECRET"), d/"001.json")
            seen = []
            def fake(p,n,kind):
                seen.append(p)
                return dict(text='{"answer":"unknown"}',in_tokens=0,out_tokens=0,seconds=0,error=None)
            args = ("fake","c","B","B",2,fake)
            with self.assertRaises(RuntimeError):
                qa.run(*args)
            self.assertEqual(len(seen),0)
            write(dict(memory="ENDPOINT"),d/"002.json")
            self.assertEqual(qa.run(*args)["new_requests"],4)
            self.assertEqual(qa.run(*args)["new_requests"],0)
            self.assertEqual(len(seen),4)
            for p in seen:
                self.assertNotIn("SECRET",p)
                self.assertNotIn("CANARY",p)
                self.assertIn("ENDPOINT",p)
                self.assertEqual(p.count("Question "),1)
            results = Path("qa/fake/c/B_B.jsonl")
            results.write_text("".join(results.read_text().splitlines(keepends=True)[:2]))
            self.assertEqual(qa.run(*args)["new_requests"],2)
            write(dict(memory="CHANGED"),d/"002.json")
            with self.assertRaises(ValueError):
                qa.run(*args)


if __name__ == "__main__":
    unittest.main()

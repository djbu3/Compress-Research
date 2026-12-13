"""Synthetic QA pipeline tests. Never connect to a model endpoint."""
from contextlib import chdir
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import prepare
import qa
import qa_batch
import qa_summary


def write(obj,path):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj))
    return prepare.sha(path.read_bytes())


class BatchTests(unittest.TestCase):
    def test_verified_pipeline_and_uncertainty(self):
        with TemporaryDirectory() as tmp, chdir(tmp):
            info = []
            paths = []
            for conv,n in [("c1",2),("c2",1)]:
                h = write([dict(question="question",answer="hidden",category=4)]*n+
                          [dict(question="other",adversarial_answer="hidden",category=5)],f"offline/{conv}.json")
                info.append(dict(sample_id=conv,sessions=[dict(session=1)],offline_sha256=h,qa=n+1))
                for arm in ("A","B"):
                    path = f"run/{conv}/{arm}_B/001.json"
                    write(dict(memory=conv+arm),path)
                    paths.append(path)
            write(dict(eval=["c1","c2"]), "split_manifest.json")
            write(dict(conversations=info),"data_manifest.json")
            Path("run/c1/INCOMPLETE_B").mkdir()
            def fake(p,n,kind):
                self.assertNotIn("hidden",p)
                if "c2A" in p:
                    raise RuntimeError("deliberate failure")
                answer = "not mentioned" if "other" in p else "hidden" if "c1A" in p else "wrong"
                return dict(text=json.dumps(dict(answer=answer)),in_tokens=0,out_tokens=0,seconds=0,error=None)
            root = Path("run")
            report = qa_batch.batch(root,"eval",2,fake)
            self.assertEqual(len(report["skipped"]),1)
            self.assertEqual(report["new_requests"],10)
            self.assertEqual(report["new_errors"],2)
            self.assertEqual(qa_batch.batch(root,"eval",2,fake)["new_requests"],0)
            table,pairs,diffs = qa_summary.report(root,"eval")
            a = next(r for r in table if r["arm"]=="A" and r["metric"]=="qa14")
            self.assertEqual(a["macro"],.5)
            self.assertAlmostEqual(a["micro"],2/3)
            ab = next(r for r in pairs if r["arm"]=="A" and r["metric"]=="qa14")
            self.assertEqual(ab["mean_pp"],50.0)
            self.assertEqual(ab["lo95_pp"],0.0)
            self.assertEqual(ab["hi95_pp"],100.0)
            self.assertEqual(ab["qa14_2pp"],"MEETS_QA_MARGIN")
            self.assertTrue(all(r["metric"]!="cat3" for r in table))
            out = Path("qa/run/c1/A_B.jsonl")
            rows = [json.loads(line) for line in out.read_text().splitlines()]
            rows[0]["score"] = -1
            out.write_text("".join(json.dumps(r)+"\n" for r in rows))
            with self.assertRaises(ValueError):
                qa_summary.report(root,"eval")

    def test_missing_pair(self):
        self.assertEqual(qa_summary.interval([0.3]),(None,None))
        self.assertEqual(qa_summary.interval([]),(None,None))

    def test_abstention_safety(self):
        bad = [
            {"text":"not mentioned"},
            {"text":"x","error":"length"},
            {"text":'{"answer":"not mentioned"}',"error":"length"},
            {"text":'{"answer":null}'},
            {"text":'{"answer":[]}'},
            {"text":'{"answer":true}'},
            {"text":""},
            {"text":None}
        ]
        for obj in bad:
            result = qa.request("example",lambda *a:obj)
            self.assertTrue(result["error"])
            self.assertEqual(result["prediction"],"")


if __name__ == "__main__":
    unittest.main()

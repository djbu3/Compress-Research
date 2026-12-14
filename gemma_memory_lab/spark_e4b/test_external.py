"""Structural checks for BEAM evaluation. No answer generation."""
import unittest
import numpy as np
from external_score import summarize,KEYS
from independent import sessions,fingerprints
from contrast_head import train,infer,fit,apply
from latent_score import ridge


class Independent(unittest.TestCase):
    def test_heads(self):
        rng=np.random.default_rng(46)
        x={k:rng.normal(size=(22,19)) for k in ("recall","apply","empty_recall","empty_apply")}
        z={k:rng.normal(size=(6,19)) for k in x}
        y={k:rng.integers(0,2,size=22) for k in ("recall","apply")}
        p=fit(x["recall"],y["recall"])
        np.testing.assert_allclose(np.clip(apply(p,z["recall"]),0,1),ridge(x["recall"],y["recall"],z["recall"]))
        left=infer(train(x,y),z)
        right=infer(train(x,{k:1-v for k,v in y.items()}),z)
        for k,v in left.items():
            np.testing.assert_allclose(v,-right[k],atol=1e-9)
        tied=infer(train(x,dict(recall=y["recall"],apply=y["recall"])),z)
        np.testing.assert_allclose(tied["difference"],0)

    def test_annotation_stripping(self):
        pair=[dict(content="A",role="user",time_anchor="2024-01-01",id=7,question_type="never"),
              dict(content="B",role="assistant",time_anchor="2024-01-01",id=8,answer="never")]
        result=sessions([pair])
        self.assertNotIn("never",str(result))
        self.assertEqual(len(result),1)
        self.assertEqual(fingerprints(result),fingerprints(sessions([[dict(t,content=t["content"].lower()+" ") for t in pair]])))
        with self.assertRaises(AssertionError):
            sessions([pair[::-1]])

    def test_invalid_criterion_and_full_denominator(self):
        ts=[dict(qid=str(i),group_id=str(i//20)) for i in range(160)]
        s=dict(recall=[1,.5,None,0]*40,apply=[0,1,1,0]*40)
        table={k:{u:np.full(160,z) for u in (*KEYS,"pooled")} for k,z in [("recall",.25),("apply",.5)]}
        table["apply"]["pooled"]=table["recall"]["pooled"]
        choices={k:np.ones(160,dtype=bool) for k in KEYS}
        q=summarize(ts,table,choices,s)
        self.assertEqual(q["mixed"],80)
        self.assertEqual(q["recall_only"],40)
        self.assertEqual(q["apply_only"],40)
        self.assertEqual(len(q["groups"]),8)
        row=q["answers"]["layer30"]["vs_recall"]
        self.assertEqual(row["n"],160)
        self.assertEqual(row["paired_n"],120)
        self.assertEqual(row["fixes"],40)
        self.assertEqual(row["regressions"],40)
        self.assertFalse(row["complete"])
        old=q["answers"]["recall"]
        self.assertEqual(old["partial_vs_recall"]["mean"],.375)
        self.assertEqual(old["vs_apply"]["correct"],40)
        self.assertEqual(old["vs_apply"]["failed"],40)


if __name__=="__main__":
    unittest.main()

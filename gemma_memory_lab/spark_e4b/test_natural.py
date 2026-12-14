"""Protocol tests using invented examples only. These never produce benchmark numbers."""
import unittest
from datetime import date
from intent import forms,USE,READ
from intent_score import contrast,inputs,policies
from date_validity import resolve
from readout import SYSTEM
from evaluate import grade_inputs


class Natural(unittest.TestCase):
    def test_same_records(self):
        v=dict(question="What might I like?",date=None)
        s="My favorite food was cake.\n\nQuestion: "+v["question"]
        p=forms(v,s)
        self.assertEqual(p["recall"],[READ,s])
        self.assertEqual(p["apply"],[USE,s])
        self.assertEqual(p["empty_recall"][1],p["empty_apply"][1])
        self.assertNotIn("cake",p["empty_recall"][1])
        self.assertEqual(p,forms(dict(v,gold="x",rubric="z",question_type="x"),s))

    def test_route_and_role(self):
        q=[dict(question="I like hiking. Any suggestions?",date=None),dict(question="Where did we hike?",date=None)]
        ans={k:[dict(status="ok",text=k)]*2 for k in ("recall","apply")}
        a=inputs(q,ans)
        self.assertTrue(all(x[0]==SYSTEM for x in a))
        self.assertEqual(a,inputs([dict(x,question_type="cue",gold="wrong") for x in q],ans))
        self.assertEqual(policies(q,ans,False)["rule"],[1,0])

    def test_effect_sign(self):
        scores=dict(recall=[0,1],apply=[1,0],empty_recall=[0,0],empty_apply=[1,0])
        r=contrast(scores,[0],[dict(group_id="A")]*2)
        self.assertEqual(r["cue_advantage"]["improvement"],2)
        self.assertEqual(r["record_interaction"]["improvement"],1)
        self.assertIsNone(r["record_interaction"]["ci95"])

    def test_calendar(self):
        self.assertEqual(resolve("The Tuesday before 1March, 2024.")[0],date(2024,2,27))
        self.assertEqual(resolve("The monday before 1 January 2020")[0],date(2019,12,30))
        with self.assertRaises(ValueError):
            resolve("The Monday before 1 January 2024")

    def test_criterion_blinding(self):
        q=[dict(question="A request")]
        a=[dict(text="An answer",status="ok")]
        req,idx=grade_inputs(q,[dict(rubric=["criterion"],question_type="private_label")],a)
        self.assertEqual(idx,[[0]])
        self.assertNotIn("private_label",req[0][1])
        self.assertIn("criterion",req[0][1])


if __name__=="__main__":
    unittest.main()

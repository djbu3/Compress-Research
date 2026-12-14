"""Algebraic and data-separation checks for the intervention reports."""
import unittest
from fork_tokens import split
import numpy as np
from context_score import select,rank,PREDICTORS
from contrast_risk import components
from divergence_score import details,SITES,KINDS


class Response(unittest.TestCase):
    def test_partition(self):
        errors=components([.2,.8],[.2,.2],[0,1],[1,0])
        np.testing.assert_allclose(errors["difference"],[.25,.04])
        np.testing.assert_allclose(errors["mean"],[.09,0.])
        np.testing.assert_allclose(errors["total"],[.34,.04])

    def test_divergence(self):
        self.assertEqual(split([7,8],[7,9]),([7],(8,9)))
        self.assertEqual(split([7,8],[7]),([7],(8,106)))
        self.assertEqual(split([9,1],[10,1]),([],(9,10)))
        self.assertIsNone(split([7],[7]))

    def test_ranking(self):
        q=rank([1,0,1,0],[2,2,4,1],["a","a","b","c"])
        self.assertEqual(q,dict(pairs=1,within_auc=.5))
        ts=[dict(qid=str(i),group_id="g") for i in range(4)]
        scores=dict(a=[1,0,1,0],b=[0,1,1,0])
        p=dict(a={k:np.zeros(4) for k in PREDICTORS},b={k:np.ones(4) for k in PREDICTORS})
        p["b"]["layer30"]=np.array([-1,1,0,0])
        p["b"]["pooled"]=np.zeros(4)
        for v in p.values(): v["no_records"]=v["pooled"]
        out=select(ts,list(range(4)),scores,p,("a","b"))
        self.assertEqual(out["policies"]["layer30"]["vs_original"]["correct"],3)
        self.assertEqual(out["policies"]["layer30"]["same_question_auc"],1)
        self.assertEqual(out["policies"]["confidence"]["distinguish_change_auc"],.5)

    def test_bidirectional(self):
        def measurement(m):
            return dict(margin=m,original=[x<0 for x in m],other=[x>0 for x in m])
        row=dict(prefix=0,stop=False,base=measurement([-1,-1]))
        for layer in SITES:
            row[layer]=dict(norm=[2,2],empty_norm=[1,1],cosine=[0,0])
            for k in KINDS:
                row[layer][k]=measurement([1,-1] if k=="matched" else [-1,-1])
        v=details({0:row},[0],[dict(group_id="a")],dict(recall=[0],apply=[1]))
        self.assertEqual(v["directions"],2)
        for z in v["layers"].values():
            self.assertEqual(z["edits"]["matched"]["better_donor_top"],1)
            self.assertEqual(z["edits"]["matched"]["worse_donor_top"],0)
            self.assertAlmostEqual(z["comparisons"]["matched_vs_scaled"]["preferred"]["improvement"],.5)
            self.assertEqual(z["mean_relative_norm"],.5)


if __name__=="__main__":
    unittest.main()

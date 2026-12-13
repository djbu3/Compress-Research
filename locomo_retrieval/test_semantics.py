"""Small deterministic tests of evidence gating, conflict, alternative coverage and budgets."""
from evaluate import compare,map_witness,clauses,score_at,qualify
from diagnosis import minimum
from sensitivity import costs
import numpy as np,unittest
class Semantics(unittest.TestCase):
    def test_eligibility(self):
        q=dict(kind='positive',first=2,paths=[dict(first=2,atoms=[1,2]),dict(first=6,atoms=[3])])
        self.assertFalse(qualify(q,1))
        self.assertTrue(qualify(q,2))
        self.assertEqual(clauses(q,5),[[1,2]])
        self.assertEqual(clauses(q,6),[[1,2],[3]])
        self.assertFalse(qualify(dict(kind='excluded',first=None),2))
        self.assertFalse(qualify(dict(kind='negative',first=1,benchmark={'adversarial_answer':'Not mentioned'}),2))
    def test_joint(self):
        routes=[[0,1],[2]]
        row=score_at(dict(qid=3,kind='positive',benchmark={'category':2},first=1),routes,
             {0:([[2,4]],[]),1:([[1]],[]),2:([[5]],[])},
             np.array([1,2,0,4,3]),np.array([0,1,2,4,5]),np.zeros(5),np.zeros(5))
        self.assertEqual(row['start'],{'0':[5,None],'1':[3,None],'2':[4,None]})
        self.assertEqual(row['status'],'EMMEEEMMMEE')
        self.assertEqual(row['fraction'][2],0.5)
    def test_conflict(self):
        when={1:(1,3),2:(4,99)}
        self.assertEqual(compare([[1]],when,2),('E',1.,1,0))
        self.assertEqual(compare([[1]],when,3),('C',0.,1,1))
        self.assertEqual(compare([[1],[2]],when,4),('E',1.,1,1))
    def test_membership(self):
        ev={5:[(13,(5,4),False),(1,(5,),True)]}
        self.assertNotIn(13,map_witness([4,5],ev))
        self.assertNotIn(13,map_witness([5,2],ev))
        self.assertEqual(map_witness([5,2,4,5],ev)[13][0],[[1,3]])
        self.assertEqual(map_witness([5,2,4,5],ev)[1][1],[[1],[4]])
    def test_minimum(self):
        x={'0':([[1],[2,3]],[]),'1':([[2,3],[4]],[]),'2':([[5]],[])}
        self.assertEqual(minimum([[0,1],[2]],x),1)
        self.assertEqual(costs([[0,1],[2]],x,[20,5,7,21,55]),12)
        self.assertEqual(minimum([[0,1]],x),2)
        self.assertIsNone(minimum([[3,1]],x))
if __name__=='__main__':unittest.main()

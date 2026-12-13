import unittest
from ce_policies import edge_list,ranking,packet,promotion
from ce_prepare import adjacent
from retriever import records

class Tests(unittest.TestCase):
    def setUp(self):
        self.d=dict(one=[1,3,5,0,2,4],pair=[[0,1],[1,2],[2,3],[4,5]],q='query',
            incident=[[[0,1],[1,2]],[[2,3]],[[4,5]],[[0,1]],[[1,2],[2,3]],[[4,5]]],
            cells={str(k):[str(k)+'\n',[0,k,0,1]] for k in range(6)})
        self.ce=dict(logits=[5,2,1,0,0,0,2,9,0,3],length=[10]*6+[20]*4)
    def test_packets(self):
        self.assertEqual(len(edge_list(self.d)),4)
        inp=packet(self.d)
        self.assertEqual(set(inp),{'q','one','pair','text'})
        self.assertEqual(inp['text'][inp['one'][0]],'1\n')
        self.assertEqual(inp['pair'][1],[1,2])
    def test_lift(self):
        self.assertEqual(promotion('Lift',10,2),-3.5)
        self.assertEqual(promotion('Lift',5,3),-.5)
        self.assertEqual(promotion('Lift',0,8),6.5)
        self.assertEqual(ranking(self.d,'Lift1',self.ce),([2,1,0,3,5,4],3,50))
        self.assertEqual(ranking(self.d,'Lift6',self.ce)[1:],(10,140))
        self.assertEqual(ranking(self.d,'Single3',self.ce),([1,3,5,0,2,4],3,30))
    def test_pair_order(self):
        self.assertEqual(ranking(self.d,'Pair4',self.ce),([1,2,4,5,0,3],4,80))
        self.ce['logits']=[1]*10
        self.assertEqual(ranking(self.d,'Single6',self.ce)[0],list(range(6)))
        self.assertEqual(ranking(self.d,'Pair4',self.ce)[0],list(range(6)))
    def test_neighbors(self):
        h=[('today',[('user','Hi'),('assistant','Response')]),('today',[('user','More')])]
        rows=list(records(h,'turn',None))
        self.assertEqual(list(adjacent(rows,1)),[(0,1)])
        self.assertEqual(list(adjacent(rows,2)),[])

if __name__=='__main__':unittest.main()

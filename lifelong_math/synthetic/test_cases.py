import unittest
from itertools import combinations
from pool import *

class Tests(unittest.TestCase):
    def test_exact(self):
        from exact import storage,dynamic
        storage();dynamic()

    def test_no_future_information(self):
        a,x,count,p=demand(17,Config(drift=0))
        b,y,h,q=demand(17,Config(drift=1))
        np.testing.assert_array_equal(x,y)
        np.testing.assert_array_equal(h,count)
        for k in a:np.testing.assert_array_equal(a[k],b[k])
        self.assertFalse(np.allclose(p,q))

    def test_independent_set_replay(self):
        cfg=Config(n=6,k=3)
        r,t,ranking,price=schema(17,cfg)
        w=objective_matrix(cfg,r,t,ranking,price)
        checked=0
        feasible_options=[]
        for l in range(len(r)+1):
            for ids in combinations(range(len(r)),l):
                if sum(price[i] for i in ids)>cfg.storage or sum(j>=cfg.n for j in ids)>cfg.work:continue
                feasible_options.append(sum(1<<j for j in ids))
                idx=int(np.where(w.masks==feasible_options[-1])[0][0])
                original=set().union(*(set(np.where(r[i])[0]) for i in ids))
                for j,rank in enumerate(ranking):
                    target=set(np.where(t[j])[0])
                    payload=set();spent=0
                    for i in rank:
                        if i not in ids:continue
                        if spent+price[i]>cfg.retrieval:break
                        spent+=price[i];payload.update(np.where(r[i])[0])
                    self.assertEqual(w.full[idx,j],target<=original)
                    self.assertEqual(w.hit[idx,j],target<=payload)
                    self.assertAlmostEqual(w.frac[idx,j],len(target&payload)/cfg.k)
                    self.assertEqual(w.returned[idx,j],spent)
                    checked+=1
        self.assertEqual(list(w.masks),sorted(feasible_options))
        print('independent query-state checks',checked)

    def test_complementary_pair(self):
        c=Config(n=6,storage=4,retrieval=4,work=0)
        a,b,rank,cost=schema(17,c);w=objective_matrix(c,a,b,rank,cost)
        target=w.hit[:,0].astype(float)
        self.assertEqual(target[greedy(w,target,1)],0)
        self.assertEqual(target[greedy(w,target,2)],1)
        self.assertEqual(target[exact(w,target)],1)

    def test_retrieval_nonmonotone(self):
        c=Config(n=6,storage=6,retrieval=4)
        a,b,rank,cost=schema(17,c)
        rank[0]=[2,0,1,3,4,5,6,7,8]
        w=objective_matrix(c,a,b,rank,cost)
        self.assertTrue(w.hit[w.masks==3,0].item())
        self.assertFalse(w.hit[w.masks==7,0].item())
        self.assertTrue(w.full[w.masks==7,0].item())

    def test_temporal_relation_and_deletion(self):
        c=Config(n=6)
        a,b,rank,cost=schema(17,c)
        self.assertEqual(set(np.where(b[0])[0]),{0,1})
        self.assertEqual(set(np.where(b[1])[0]),{0,2})
        w=objective_matrix(c,a,b,rank,cost)
        # Same actor, wrong timestamp fails. Different actor, correct timestamp also fails.
        self.assertEqual(w.full[w.masks==3,0].item(),True)
        for m in [0,1,2,5,9]:self.assertFalse(w.full[w.masks==m,0].item())

    def test_profiles(self):
        coef=fit()
        for label,c in settings():
            x=experiment(17,label,c,coef);d=x['estimate']
            for weights in [*d.values(),x['future']]:
                self.assertAlmostEqual(sum(weights),1)
                self.assertGreaterEqual(min(weights),0)
            for m in x['measurements']:
                self.assertLessEqual(m['work'],c.work)
                self.assertLessEqual(m['storage'],c.storage)
                self.assertLessEqual(m['return_cost'],c.retrieval+1e-9)
                self.assertLessEqual(m['utility'],m['stored']+1e-9)
                self.assertLessEqual(m['all_retrieved'],m['full']+1e-9)

if __name__=='__main__':unittest.main(verbosity=2)

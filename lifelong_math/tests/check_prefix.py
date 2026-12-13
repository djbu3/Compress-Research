import unittest
from envstudy import *
from pgf import *
from lineage import reliability
class PGF(unittest.TestCase):
    def test_rank(self):
        rng=np.random.default_rng(971)
        for _ in range(60):
            n=7;order=rng.permutation(n).tolist();gs=rng.integers(0,4,n);x=rng.integers(1,162,n);w=set(rng.choice(n,3,replace=False))
            for p in [.1,.5,.75]:
                a,z=risks(order,w,gs,x,p)
                for name,part,m in [('independent',range(n),n),('shared',gs,4)]:
                    truth=np.zeros(10)
                    for b in itertools.product([0,1],repeat=m):
                        ids=[i for i in order if b[part[i]]]
                        if w<=set(ids):
                            j=max(ids.index(i) for i in w)+1
                            truth+=np.array([True]+[j<=k for k in K]+[sum(x[ids[:j]])<=t for t in B])*p**sum(b)*(1-p)**(m-sum(b))
                    np.testing.assert_allclose(truth,z[name],atol=1e-10)
    def test_signed(self):
        item=(0,0,0,0,[[1,2],[3]],{1:([(0,1),(2,)],[(4,)]),2:([(1,3)],[]),3:([(0,),(1,4)],[(2,3)])})
        for part in [[0,1,2,3,4],[0,0,1,1,2],[0,1,1,2,2]]:
            for p in [.1,.25,.5,.75]:
                ans=0;m=1+max(part)
                for b in itertools.product([0,1],repeat=m):
                    t={i for i,x in enumerate(part) if b[x]};checks={i: any(t>=set(k) for k in pos) and not any(t>=set(k) for k in neg) for i,(pos,neg) in item[-1].items()}
                    ans+=p**sum(b)*(1-p)**(m-sum(b))*int(any(all(checks[i] for i in g) for g in item[4]))
                self.assertAlmostEqual(ans,reliability(item,part,[p])[0])
if __name__=='__main__':unittest.main()

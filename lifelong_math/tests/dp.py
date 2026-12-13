import unittest,random
from envstudy import *
from admit import *
from replay import stream
from lineage import reliability
class Check(unittest.TestCase):
    def test_dp(self):
        L=stream('41','event')[0][1][:4]+stream('41','event')[1][1][:4]
        for m in ['linear','joint','signed']:
            for c in (33,61,104,150):
                lines,v=dp(L,c,m)
                best=0
                for p in range(2**len(L)):
                    ii=[k for k in range(len(L)) if (p>>k)&1];Z=[L[k] for k in ii]
                    if tokens(pack(Z))>c:continue
                    value=sum(map(benefit,Z))
                    if m!='linear':value+=sum(.5*min(benefit(L[i]),benefit(L[i-1]))*((1-2*jacc(L[i],L[i-1])) if m=='signed' else 1) for i in ii if i-1 in ii and date(L[i])==date(L[i-1]))
                    best=max(best,value)
                self.assertAlmostEqual(best,v)
    def test_dnf(self):
        it=(0,0,0,0,[[1,2],[3]],{1:([(0,)],[]),2:([(1,)],[]),3:([(2,)],[(1,)])})
        self.assertAlmostEqual(reliability(it,[0,1,2],[.5])[0],.5)
        self.assertAlmostEqual(reliability(it,[0,0,1],[.5])[0],.75)
        self.assertAlmostEqual(reliability(it,[0,1,1],[.5])[0],.25)
    def test_prefix(self):
        for a in ['raw','event','atom']:
            for h in ['26','41']:
                z=memory.unpack(endpoints(h,a)['memory'])
                self.assertEqual(z,restore(prefix(z)))
if __name__=='__main__':unittest.main()

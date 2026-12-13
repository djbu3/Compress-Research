from boolean import *
import unittest
class Test(unittest.TestCase):
    def test_bruteforce(self):
        item=(0,0,0,0,[[1,2],[3]],{1:([(0,1),(2,)],[(4,)]),2:([(1,3)],[]),3:([(0,),(1,4)],[(2,3)])})
        rng=np.random.default_rng(555)
        for _ in range(100):
            order=rng.permutation(7).tolist();cost=list(map(int,rng.integers(1,154,7)));p=rng.random();part=rng.integers(0,5,7).tolist()
            result=delivery(item,part,order,cost,p);ans=np.zeros(10)
            for bits in itertools.product([0,1],repeat=5):
                row=[i for i in order if bits[part[i]]]
                sizes=np.cumsum([cost[i] for i in row])
                for j,n in enumerate([len(row)]+K+list(sizes.searchsorted(B,side='right'))):
                    S=set(row[:n]);atoms={a:any(S>=set(t) for t in pos) and not any(S>=set(t) for t in neg) for a,(pos,neg) in item[-1].items()}
                    if any(all(atoms[a] for a in g) for g in item[4]):ans[j]+=p**sum(bits)*(1-p)**(5-sum(bits))
            np.testing.assert_allclose(ans,result,atol=1e-10)
if __name__=='__main__':unittest.main()

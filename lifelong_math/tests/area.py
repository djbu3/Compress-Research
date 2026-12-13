"""Test integrated inequalities, full budget identity, explicit non-monotonic point."""
from pgf import *
def run():
    rng=np.random.default_rng(2971);rows=[]
    for case in range(2000):
        n=int(rng.integers(1,26));w=rng.integers(1,32,n).tolist()
        group=rng.integers(0,10,n);g=collections.Counter()
        for a,b in zip(group,w):g[a]+=b
        V=int(rng.integers(1,64));W=sum(w);H=V+W
        p=rng.choice([.1,.25,.5,.75]);r=rng.integers(1,6)
        keys=set(rng.integers(0,10,r));d=len(keys);F=sum(g[k] for k in keys)
        bs=list(range(H+1));I=cdf(w,V,bs,p);X=cdf(list(g.values()),V,bs,p)
        J=cdf([c for k,c in g.items() if k not in keys],V+F,bs,p)
        assert (X-J>=-1e-10).all() and (np.cumsum(X-I)>=-1e-10).all()
        A=(p**d-p**r)*(1+H-V-p*W)-p**d*(1-p)*F
        actual=sum(p**d*J-p**r*I)
        assert abs(A-actual)<1e-8 and abs(sum(J-X)+(1-p)*F)<1e-8
        rows.append(dict(id=case,p=p,r=r,d=d,V=V,W=W,F=F,H=H,A=A,err=abs(A-actual),point_negative=int(min(X-I)<-1e-6),point_positive=int(max(X-I)>1e-6)))
    table('tables/area.csv',rows)
    print('passed',len(rows),'max error',max(r['err'] for r in rows),'both signs',sum(r['point_negative']*r['point_positive'] for r in rows))
if __name__=='__main__':run()

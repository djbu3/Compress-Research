from posterior import *
r=np.random.default_rng(672)
for _ in range(100):
    n=7
    c=r.integers(1,12,n)
    mass=r.dirichlet(np.ones(8));routes=[(z,tuple(r.choice(n,size=int(r.integers(1,4)),replace=False))) for z in mass]
    budget=int(r.integers(1,30))
    recovered=lambda s:sum(p for p,g in routes if s.issuperset(g))
    allsets=[{i for i in range(n) if (m>>i)&1} for m in range(1<<n)]
    best=max(recovered(s) for s in allsets if sum(c[k] for k in s)<=budget)
    assert np.isclose(recovered(exact(routes,c,budget)),best)
print('exact 100/100')

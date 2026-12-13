from scorer import *
import itertools,random
from dataclasses import replace
def gate():
    for i in range(4):
        seed,c=synth.split('id',i)
        w=obs,gold,qs=synth.world(seed,c)
        assert w==synth.world(seed,c)
        for key in ('form','vocab','implicit','order'):
            c1=replace(c,**{key:1-getattr(c,key) if key!='order' else 0})
            assert synth.world(seed,c1)[1]==gold
        known=set(chain.from_iterable(gold))
        db=policy.index(known)
        for x,a,rel,t,s,g,cat in qs:
            assert policy.execute(db,(a,rel,t,s))==g
            assert all(z in known for z in g)
        oracle=measure('gold',w,None,None)['scores']
        assert all(oracle[k]==1 for k in ('exact','full','tight','pair','join','recall','prec','extract'))
        assert all(z[0]==z[1] for z in facts(obs,gold,None)[3])
        assert len(qs)==42
        h=policy.Rules()
        original=facts(obs,gold,h)
        assert original[:3]==facts(obs,[()]*len(obs),h)[:3]
        for j in range(1,len(obs)+1):
            assert facts(obs[:j],gold[:j],h)[3]==original[3][:j]
        # date/negation swaps, deletion, reversal, wrong order and illegal stop
        for f in known:
            a,r,b,t,s=f
            for alt in [(a,r,b,1-t,s),(a,r,b,t,(1+s)%3),(b,r,a,t,s)]:
                assert alt!=f and f not in {alt}
            assert f not in (known-{f})
        p0=[q[5] for q in qs];lim=cap(qs,[(f,cost(policy.render(f))) for f in known])
        for fn in [lambda a,r,b,t,s:(b,r,a,t,s),lambda a,r,b,t,s:(a,r,b,1-t,s),lambda a,r,b,t,s:(a,r,b,t,(s+1)%3),None]:
            bad=[((fn(*g[0]),) if fn else ())+g[1:] for g in p0]
            m=score("fake",set(),bad,[[1]*len(b) for b in bad],qs,lim,True)["scores"]
            assert m['exact']==m['tight']==m['pair']==m['b80']==0
        rawdocs,y,cc,ll=raw(w)
        rr=[]
        for j in range(0,20,2):
            g,d=[p[5] for p in qs[j:j+2]]
            assert sorted(policy.tokens(qs[j][0]))==sorted(policy.tokens(qs[j+1][0]))
            assert set(g)!=set(d)
            assert policy.execute(db,(g[0][0],qs[j][2]+(2,2),qs[j][3],0))==()
            support=[k for k,v in enumerate(y) if v in g+d]
            outcomes=[10**7]*3
            for fl in product((0,1),repeat=len(support)):
                chosen=[t for t,u in zip(support,fl) if u]
                have={y[t] for t in chosen}
                for j0,p in enumerate([g,d,g+d]):
                    if set(p)<=have:outcomes[j0]=min(outcomes[j0],sum(cc[t] for t in chosen))
            assert tuple(outcomes)==ll[j]
            lead=list(dict.fromkeys([y.index(f) for f in g+d]+list(range(len(y)))))
            assert cost(''.join(rawdocs[t] for t in lead))==sum(cc)
            rr.extend([lead,lead])
        rr+=[list(range(len(y)))]*(len(qs)-len(rr))
        f=flat('common',w,rr)['scores']
        assert f['tight']==.5 and f['pair']==0 and f['mirror']==.5
        paths=[q[5] for q in qs]
        dual=[g+paths[k^1] if k<20 else g for k,g in enumerate(paths)]
        d=score('both',known,dual,[[cost(policy.render(f)) for f in p] for p in dual],qs,cap(qs,[(f,cost(policy.render(f))) for f in known]),True)['scores']
        assert d['mirror']==0 and d['pair']==0 and d['full']==1
        print(i,'oracle',oracle['exact'],'blind',f['mirror'],'both',d['mirror'],'hand',measure('hand',w,h,h)['scores']['exact'])
if __name__=='__main__':gate()

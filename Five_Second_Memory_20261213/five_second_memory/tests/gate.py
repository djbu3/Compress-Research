from bench import *
from itertools import combinations
import inspect
def repeat():
    sessions,g=inputs(1101,'town')
    left,_=encode(sessions,'atomic',False);right,trace=encode(sessions,'atomic',True)
    assert left==right
    for j in range(1,13):
        assert encode(sessions[:j],'atomic')[1]['steps']==trace['steps'][:j]
    assert not any('make(' in inspect.getsource(mod) or '._questions' in inspect.getsource(mod) for mod in (store,rank))
    for k in ('atomic','event','raw','swap','flip','assert','omit','latest','blank'):
        docs,info=encode(sessions,k);by=witnesses(docs)
        true=set(chain.from_iterable(sessions))
        anyhit=lambda ps:any(all(f in by for f in path) for path in ps)
        per=[(cat,int(anyhit(p))) for t,cat,p,a in g]
        good=sum(t[1] for t in per);print(k,len(set(by)&true),len(set(by)-true),good,info['tokens'],info['bytes'])
        if k in ['atomic','event','raw']:assert set(by)==true and good==40
        elif k in ['swap','blank']:assert good==0
        elif k=='flip':assert all(not s for c,s in per if c=='multi')
        elif k=='latest':assert all(not s for c,s in per if c=='time')
        elif k=='assert':assert len(set(by)-true)>0 and all(f not in by for f in true if f[4]!='confirmed')
        elif k=='omit':assert all(not v for (t,c,p,a),(_,v) in zip(g,per) if any(f[1]=='mentor' for f in p[0]))
    for variant in ('plain','paraphrase'):
        src=inputs(1101,'town',variant)
        for m in ['bm25','ppr','knap','schema','neighbor']:
            a=run_one(1101,'town','atomic',m,variant);b=run_one(1101,'town','atomic',m,variant)
            assert a['items']==b['items']
            assert all(u['spent']<=80 for u in a['items'])
            swap=run_one(1101,'town','atomic',m,variant,source=(src[0],[(t,CATS[3-CATS.index(c)],[[src[0][0][0]]],'X') for t,c,p,y in src[1]]))
            assert [u['top'] for u in a['items']]==[u['top'] for u in swap['items']]
            for row in a['items']:
                sub=[right[i] for i in row['top']];pos=0;z=''
                for s in sub:
                    if store.count(z+s)>80:break
                    z+=s;pos+=1
                assert store.count(z)==row['spent']
                paths=src[1][row['i']][2]
                assert row['b80']==any(all(v in witnesses(sub[:pos]) for v in path) for path in paths)
def boundary():
    def cheat(k,q,v,I,t):
        I.c[:]=1
        return rank.ix(v)
    try:run_one(1101,'town','atomic','cheat',engine=cheat)
    except AssertionError:pass
    else:raise AssertionError('mutable token accounting')
    import types,controls
    I=types.SimpleNamespace(when=np.array(['A','B','C']))
    assert list(rank.baseline('pair',None,np.array([9,0,2]),I,None))==[0,2,1]
    for v in ['plain','paraphrase']:
        result=run(block('tiny'),'atomic','grammar',v,engine=controls.evaluate)
        show(result)
def exact():
    rng=np.random.default_rng(723)
    for _ in range(128):
        n=7;cost=rng.integers(1,10,n);B=int(rng.integers(6,18));v=rng.random(n)
        order=rank.knapsack(v,cost,B)
        options=[{j for j in range(n) if m&(1<<j)} for m in range(1<<n)]
        charge=lambda z:sum(cost[j] for j in z)
        score=lambda z:sum(v[j] for j in z)
        assert abs(max(score(z) for z in options if charge(z)<=B)-score(order[np.cumsum(cost[order])<=B]))<1e-7
        by={j:{int(a) for a in rng.integers(n,size=2)} for j in range(5)}
        paths=[[0,1,2],[3,4]]
        oracle=min(charge(z) for z in options if any(all(z&by[f] for f in route) for route in paths))
        assert reference(by,paths,cost)[0]==oracle
    print('128 knapsack + 128 route enumeration checks passed')
if __name__=='__main__':repeat();exact();boundary()

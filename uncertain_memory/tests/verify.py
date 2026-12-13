"""Control replays and invariants using only previously saved text and predictions."""
from external import *
from forks import constrained,forks
from stopping import optimal
from coding import encode,decode
import itertools
def named():
    y=read('natural/key.json')
    rv={d['id']:1-d['first_child'] for d in y}
    refs=[('Nora','Owen','parent',-1,0) if rv[f'n{i:02d}']==0 else ('Owen','Nora','parent',-1,0) for i in range(1,73)]
    L=read('results/policy.json');cache=read('results/external_states.json.gz')
    c=0;d=[]
    for i,(k,vis,rep,inputs,pack) in enumerate(make_messages()):
        packets=[[(j,'name',('Nora','Owen')[v^inputs[j].key]) for j,a,v in z] for z in pack]
        saved=cache[i]
        assert (saved['method'],saved['vis'],saved['rep'])==(k,vis,rep)
        mapping=next(s for s in saved['traces'] if s['policy']=='packed')
        w=Case(inputs,packets,refs,[])
        for key in ARMS+['gap']:
            z=play(w,key,L,detail=True,price=False)
            assert z['trace']['raw1']==mapping['raw1']
            d.append(dict(method=k,vis=vis,rep=rep,policy=key,exact=z['exact'],avgbytes=z['avgbytes']))
            c+=1
    table('results/named_control.csv',d);print('named notice equivalence',c)
def other():
    # Same visible input under opposite assignment of the two badges.
    from dataclasses import replace
    a=synthetic(9952).initial[0];b=replace(a,key=a.key^1)
    assert start([a],'always')==start([b],'always')
    for k in ('map','packed','raw','factor','defer','both'):
        ou=[]
        for o in (a,b):
            data=start([o],k)
            ou.append(materialize(step(data,k,1,[(0,'badge',0)])))
        assert ou[0]!=ou[1]
        assert materialize(step(start([a],k),k,1,[(0,'name',a.x)]))==materialize(step(start([b],k),k,1,[(0,'name',a.x)]))
    assert start([a],'packed')!=start([b],'packed')
    # Prefix cannot know future receipt quality or contents.
    for seed in range(9000,9064):
        assert synthetic(seed).initial==synthetic(seed,'bad').initial==synthetic(seed,'silent').initial
    # Degree and alternative check on every fork. Both outgoing and incoming agree on the requested role.
    for seed in range(24000,24128):
        w=forks(seed,'base')
        for root,rr in w.questions:
            pool={root}
            for r in rr:
                for x in pool:
                    assert sum(a==x and k==r for a,b,k,_,_ in w.truth)==1
                    assert sum(b==x and k==r for a,b,k,_,_ in w.truth)==1
                pool={b if a in pool else a for a,b,k,_,_ in w.truth if k==r and (a in pool or b in pool)}
            assert len(pool)==8
    # Early discount and late cutoff.
    assert optimal(.62,[.18,.18,.225,.315],.96,.02)[0]==4
    assert optimal(.62,[.03,.03,.0375,.0525],.96,.02)[0]==0
    assert optimal(.62,[.6,.01,0,0],.96,.02)[0]==1
    assert optimal(.90,[.2,.2,.2,.2],.55,.0)[0]==0
    # Regression tests for a table that initially reversed selector bits.
    for v in [[0,None,1],[1,None,0],[],[None,0,1,0,None,1]]:assert decode(encode(v),len(v))==v
    print('indistinguishable states, chronology, forks, stopping and decoder passed')
    d=[read(f) for f in Path('qwen').glob('*/*.json')]
    assert len(d)==1080 and all(hashlib.sha256(r['prompt'].encode()).hexdigest()==r['sha'] and len(r['logp'])==r['outputs'] for r in d)
    print(len(d),'prompt digests',sum(r['inputs'] for r in d),'input',sum(r['outputs'] for r in d),'output')
if __name__=='__main__':other();named()

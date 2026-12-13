"""Private evaluator. No test-stage entry point exists in this module."""
from pathlib import Path
from time import perf_counter as now
from itertools import chain
import csv,sys,json,resource,hashlib
import numpy as np
import bench,world,store,beat
import codecs_impl as C
HERE=Path('packing')
PLAN={r['id']:r for r in csv.DictReader((HERE/'plan.tsv').open(),delimiter='\t')}
mean=lambda x: float(np.mean(x))
def writer(mode,S):
    state=b'';steps=[];seen=[]
    store.count.cache_clear()
    for session in S:
        visible=list(map(world.render,session))
        t=now();state=C.update(mode,state,visible);ms=(now()-t)*1000
        # Assertions and token accounting outside the causal writer.
        seen.extend(session)
        assert C.recover(mode,state)==(seen if mode in ('sentences','allrows') else list(dict.fromkeys(seen)))
        text=state[:1].decode()+store.plain(state[1:]) if mode=='minbyte' else store.plain(state)
        steps.append(dict(bytes=len(state),tokens=store.count(text),utf8=len(text.encode()),sha=bench.sha(state),write_ms=ms))
    return state,steps
def audit(mode,access,facts):
    docs=access.docs
    decoded=[C.interpret(mode,s) for s in docs]
    assert set(chain.from_iterable(decoded))==set(facts)
    assert sum(map(len,decoded))==len(facts)
    return {f:{j} for j,g in enumerate(decoded) for f in g}
def check(mode,access,order,cost,paths,z):
    prices=np.cumsum(cost[order])
    for b in bench.B:
        end=int(prices.searchsorted(b,side='right'))
        text=''.join(access.docs[i] for i in order[:end])
        assert store.count(text)==(int(prices[end-1]) if end else 0)
        if b==80:
            by=set(C.interpret(mode,text))
            assert z['b80']==any(set(p)<=by for p in paths)
    if mode in ('event','timeline','slab','split'):
        # With unchanged atomic grammar, bundles charge additive token costs.
        assert all(z['floor']>=sumcost for sumcost in [min(sum(store.count(world.render(f)+'\n') for f in set(p)) for p in paths)])
def once(seed,family,condition,quick):
    cv=condition if condition in (*C.CODES,'sentences','minbyte','allrows') else 'table'
    S,g=bench.inputs(seed,family)
    blob,steps=writer(cv,S)
    t=now();facts=list(dict.fromkeys(C.recover(cv,blob)));reload_ms=1000*(now()-t)
    t=now();access=C.Access(condition,facts);index_ms=1000*(now()-t)
    by=audit(condition,access,facts)
    cost=access.cost.copy();cost.setflags(write=False)
    result={k:steps[-1][k] for k in ('tokens','bytes','utf8')}
    result.update(steps=steps,seed=seed,family=family,records=len(access.docs),pres=1.,
        reload_ms=reload_ms,index_ms=index_ms,update_ms=mean([r['write_ms'] for r in steps]))
    items=[];elapsed=0
    for variant in ('plain','paraphrase'):
        for j,(q,cat,paths,_) in enumerate(g[:3] if quick else g):
            if variant=='paraphrase':q=world.rephrase(q,seed+j)
            t=now();order=access.rank(q)
            # Rank plus actual serialization of 80-token prefix in memory.
            n=int(np.cumsum(cost[order]).searchsorted(80,side='right'))
            prefix=''.join(access.docs[i] for i in order[:n])
            elapsed+=now()-t
            z=bench.grade(order,paths,by,cost)
            z.update(cat=cat,wording=variant,q=j,order=order.tolist(),render_sha=bench.sha(prefix))
            lb,lbk=bench.reference(by,paths,cost)
            z.update(floor=lb,oracle=int(lb<=80),mink=lbk)
            assert z['full'] and lb<=z['need'] and lbk<=z['size']
            check(condition,access,order,cost,paths,z)
            items.append(z)
    result.update(search_ms=1000*elapsed/len(items),items=items)
    for metric in ('full','b80','b48','b128','b256','k1','k3','k5','k10','k20','oracle','frac','spent','floor'):
        result[metric]=mean([r[metric] for r in items])
    for k in (*bench.CATS,'plain','paraphrase'):
        sub=[r for r in items if k in (r['cat'],r['wording'])]
        if sub:result[k]=mean([r['b80'] for r in sub])
    return result
def compare(stage,p):
    t=now();quick=stage=='smoke'
    block=bench.block('tiny') if quick else bench.block('dev') if stage=='dev' else bench.block('rep',int(stage[-1]))
    rows={}
    for key in ('ref','method'):
        rows[key]=[once(s,f,p[key],quick) for s,f in block]
    metric=p['metric']
    for x,y in zip(rows['ref'],rows['method']):
        for a,b in zip(x['items'],y['items'],strict=True):
            assert (a['wording'],a['q'])==(b['wording'],b['q'])
            if p['id']<='P10':assert a==b
            if p['id']=='P14':assert all(b['b'+str(i)]>=a['b'+str(i)] for i in bench.B)
            if p['id'] in ('P13','P16','P18'):assert b['floor']>=a['floor']
    def score(k,m):return mean([v[m] for v in rows[k]])
    if quick and metric not in rows['ref'][0]:metric='b80'
    value=lambda k:score(k,metric)
    b,a=value('ref'),value('method')
    words=[score('method',x)-score('ref',x) for x in ('plain','paraphrase')]
    cost=metric in ('bytes','tokens','utf8')
    delta=100*(a-b)/(b if cost else 1.)
    goal=float(p['target'])
    ok=bool(delta>=goal-1e-9 if goal>=0 else delta<=goal+1e-9)
    if metric=='b80':ok&=min(words)>=-.01000001
    dt=[y['b80']-x['b80'] for x,y in zip(rows['ref'],rows['method'])]
    summary=dict(**p,stage=stage,refs=b,observed=a,delta=delta,pass_screen=ok,
        plain_pp=100*words[0],paraphrase_pp=100*words[1],b80_pp=100*mean(dt),
        paired_se_pp=100*beat.effect(dt)['se'],stage_seeds=','.join(str(s) for s,f in block),
        elapsed_s=now()-t,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(p['id'],round(delta,3),ok,round(summary['elapsed_s'],3))
    return dict(summary=summary,**rows)
def cases():
    # Recover exact late repeats, independent dates, negation and role direction.
    x=('Lia','mentor','Jo','2031-06-12','confirmed')
    y=('Lia','visits','Jo','2031-06-14','denied')
    z=('Lia','visits','Jo','2031-06-15','possible')
    seq=[[x],[y,z,x]]
    for mode in (*C.CODES,'sentences','allrows','minbyte'):
        blob,_=writer(mode,seq)
        assert C.recover(mode,blob)[0]==x
    # A prefix cannot reach a second record in a 3-member unit whose final member does not fit.
    arr=[[x],[y],[z]];docs=[C.show('table',g) for g in arr];cost=list(map(store.count,docs))
    assert sum(cost)==store.count(''.join(docs))
    assert sum(cost[:2])<sum(cost)
    assert set(C.interpret('table',''.join(docs[:2])))=={x,y}
def main():
    stage,key=sys.argv[1:]
    assert stage in ('dev','smoke','rep0','rep1','rep2')
    if stage=='smoke':cases()
    for p in (PLAN.values() if stage=='smoke' else [PLAN[key]]):
        run=compare(stage,p)
        bench.writegz(HERE/stage/(p['id']+'.gz'),run)
if __name__=='__main__':main()

"""Exact online accumulation and held-out scoring. Only deployment APIs receive the observations."""
from time import perf_counter as now
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import chain,product
from pathlib import Path
import json,statistics,zlib
import synth,policy
from tokenizers import Tokenizer
T=Tokenizer.from_file(str(next(Path('..').glob('Five_Second*/five_second_memory/assets/tokenizer.json'))))
@lru_cache(50000)
def cost(x):return len(T.encode(x,add_special_tokens=False).ids)
mean=statistics.fmean
def avg(a):return mean(a) if a else None
def costs(paths,records):
    # Reports each entail just their own proposition, min independent costs are exact.
    cheapest={}
    for fact,price in records:cheapest[fact]=min(cheapest.get(fact,10**6),price)
    return [sum(cheapest[z] for z in set(p)) for p in paths]
def cap(q,prices):
    out=[]
    for i in range(0,20,2):
        a,b=q[i][5],q[i+1][5]
        c,d,u=costs([a,b,a+b],prices)
        assert max(c,d)<u
        out.extend([(c,d,u)]*2)
    return out
def score(tag,pool,runs,charges,queries,limits,committed):
    details=[]
    for i,(out,prices,q) in enumerate(zip(runs,charges,queries,strict=True)):
        text,a,rels,t,s,g,cat=q
        m=len(g)
        assert len(out)==len(prices)
        support=set();need=0
        for f,k in zip(out,prices):
            need+=k;support.add(f)
            if set(g)<=support:break
        if not set(g)<=support:need=10**7
        z=dict(i=i,cat=cat,hop=m,full=int(set(g)<=pool),exact=int(tuple(out if committed else out[:m])==g),
               ordered=int(tuple(out[:m])==g),match=int(len(out)>0 and out[0]==g[0]),need=need,
               b48=int(need<=48),b80=int(need<=80),b128=int(need<=128),expected=g,got=out[:max(m,3)])
        if i<20:
            c,d,u=limits[i]
            z.update(union=u,lo=max(c,d),tight=int(need<u))
        details.append(z)
    summary={k:mean(x[k] for x in details) for k in ['full','exact','ordered','match','b48','b80','b128']}
    summary.update(pair=mean(details[i]['exact']*details[i+1]['exact'] for i in range(0,20,2)),tight=mean(z['tight'] for z in details[:20]),
                   union=mean(z['union'] for z in details[:20]),low=mean(z['lo'] for z in details[:20]))
    for cat in ['mirror','status','family','update']:
        summary[cat]=avg([d['exact'] for d in details if d['cat']==cat])
    for k in range(1,4):summary['hop'+str(k)]=avg([d['exact'] for d in details if d['hop']==k])
    return dict(key=tag,scores=summary,items=details)
def facts(obs,gold,writer):
    state='';hist=set();steps=[];out=[];work=0.
    for (t,lines),truth in zip(obs,gold,strict=True):
        tic=now()
        if writer is None:rows=list(truth)
        else:rows=[(a,r,b,t,s) for a,r,b,s in writer.write(list(lines))]
        state=policy.append(state,rows);blob=policy.payload(state);work+=now()-tic
        out+=rows;hist.update(truth);seen=set(policy.unpack(state))
        steps.append([len(hist),len(hist&seen),len(seen-hist),len(blob),cost(state)])
    tic=now();fs=policy.unpack(zlib.decompress(blob).decode());db=policy.index(fs);load=now()-tic
    return state,db,out,steps,1000*work,1000*load
def endpoint(z):return z[0],z[2]
def measure(key,world,writer,reader):
    obs,gold,queries=world
    state,db,out,steps,write,load=facts(obs,gold,writer)
    known=list(dict.fromkeys(chain.from_iterable(gold)))
    truth=set(known);pred=policy.unpack(state);pool=set(pred)
    alltrue=list(chain.from_iterable(gold))
    assert len(out)==len(alltrue)
    targets=[u[1:5] for u in queries];paths=[u[5] for u in queries]
    t=now()
    y=reader.ask([u[0] for u in queries]) if reader is not None else targets
    emitted=[policy.execute(db,p) for p in y]
    charge=[[cost(policy.render(z)) for z in outp] for outp in emitted]
    search=1000*(now()-t)/len(queries)
    limits=cap(queries,[(f,cost(policy.render(f))) for f in known])
    z=score(key,pool,emitted,charge,queries,limits,True)
    program=[int(a==b) for a,b in zip(y,targets)]
    graph=policy.index(known)
    read=[int(policy.execute(graph,p)==g) for p,g in zip(y,paths)]
    withplan=[policy.execute(db,p) for p in targets]
    m=z['scores']
    conflicting={k for k,n in Counter((a,r,t,s) for a,r,b,t,s in pred).items() if n>1}
    m.update(clean=mean(set(g)<=pool and all((a,r,t,s) not in conflicting for a,r,b,t,s in g) for g in paths),
        joined=mean(u[:2]==g[:2] for u,g in zip(withplan,paths) if len(g)>=2),
        collisions=len(conflicting))
    m.update(write_ms=write,load_ms=load,search_ms=search,tokens=cost(state),bytes=len(policy.payload(state)),rows=len(pool),
          prec=len(truth&pool)/len(pool),recall=len(truth&pool)/len(truth),extract=mean(a==b for a,b in zip(out,alltrue)),
          bind=mean(endpoint(a)==endpoint(b) for a,b in zip(out,alltrue)),
          rel=mean(a[1]==b[1] for a,b in zip(out,alltrue)),mode=mean(a[4]==b[4] for a,b in zip(out,alltrue)),
          join=mean(set(g[:2])<=pool for g in paths if len(g)>=2),program=mean(program),
          graph_only=mean(read),query_only=mean(u==g for u,g in zip(withplan,paths)),
          reversal=mean(p[1]==u[1] for p,u in zip(y[:20],targets[:20])),
          retention=mean(k[1]/k[0] for k in steps))
    for i,row in enumerate(z['items']):
        row.update(program=program[i],parsed=y[i],gold_query=int(withplan[i]==paths[i]),gold_graph=read[i])
    z.update(steps=steps,written=out,state=state)
    return z
def raw(world):
    obs,gold,q=world
    docs=[synth.DATES[t]+' '+x+'\n' for t,lines in obs for x in lines]
    labels=list(chain.from_iterable(gold));prices=list(map(cost,docs));limits=cap(q,list(zip(labels,prices)))
    return docs,labels,prices,limits
def flat(key,w,ranks):
    docs,y,c,limits=raw(w)
    assert all(sorted(o)==list(range(len(y))) for o in ranks)
    res=score(key,set(y),[[y[j] for j in order] for order in ranks],[[c[j] for j in order] for order in ranks],w[2],limits,False)
    res['scores'].update(tokens=cost(''.join(docs)),bytes=len(policy.payload(''.join(docs))),recall=1.)
    res['positions']=[list(map(int,x)) for x in ranks]
    return res

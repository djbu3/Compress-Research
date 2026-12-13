"""Structural truth defined solely by accepted model changes. Never reads a question or gold label."""
import itertools, resource,time
from collections import defaultdict
from screen import HERE,stream,snapshots
from lib import table,group,dump

def views(r,kind,status):
    full=snapshots(r);out=defaultdict(dict)
    for t,o,v in full:
        assert t not in out[o]
        state={}
        for k,a in v.items():
            values={(val,s) if status else val for val,s,c in a if kind=='carry' or c[-1]==t}
            if values:state[k]=values
        out[o][t]=state
    return out

def assignments(state,k):
    for fields in itertools.combinations(sorted(state),k):
        for values in itertools.product(*(sorted(state[f]) for f in fields)):
            yield tuple(zip(fields,values))

def audit(obj,k):
    observed=defaultdict(set);times=defaultdict(set)
    truth=set();pairs=set()
    for t,s in obj.items():
        for f,values in s.items():
            observed[f].update(values)
            for v in values:times[f,v].add(t)
        truth.update(assignments(s,k));pairs.update(assignments(s,2))
    latest=set(assignments(obj[max(obj)],k))
    candidates=pair_ok=0
    independent_example=pair_example=order_example=None
    for a in assignments(observed,k):
        matched=bool(set.intersection(*(times[z] for z in a)))
        pair=all(x in pairs for x in itertools.combinations(a,2))
        assert matched==(a in truth)
        assert not matched or pair
        if k==2:assert pair==matched
        candidates+=1;pair_ok+=pair
        if not matched and not independent_example:independent_example=a
        if not matched and pair and not pair_example:pair_example=a
        if matched and a not in latest and not order_example:order_example=a
    assert latest<=truth
    return dict(versions=len(obj),fields=len(observed),true=len(truth),independent=candidates,
                pair=pair_ok,latest=len(latest),fields_extra=candidates-len(truth),
                pairs_extra=pair_ok-len(truth),lost=len(truth)-len(latest)),[
                    ('fields_extra',independent_example),('pairs_extra',pair_example),('lost',order_example)]

def fixtures():
    # Every unary and every binary conjunction holds. Four triples are false.
    p={i:{f:{v} for f,v in zip('abc',s)} for i,s in enumerate(['000','011','101','110'])}
    assert audit(p,3)[0]['pairs_extra']==4 and audit(p,2)[0]['pairs_extra']==0
    q={0:{'a':{'x'},'b':{'y'}},1:{'a':{'w','z'},'b':{'u'}}}
    x=audit(q,2)[0]
    assert x['true']==3 and x['lost']==1 and x['fields_extra']==3
    r=[[[0],'p','a','value','old'],[[1],'p','b','filled','new'],[[2],'p','a','value','new']]
    assert len(views(r,'carry',True)['p'][1])==2 and len(views(r,'patch',True)['p'][1])==1
    assert audit(views(r,'carry',True)['p'],2)[0]['true']==2
    assert audit(views(r,'carry',False)['p'],2)[0]['true']==1

def main():
    t0=time.process_time();start=time.perf_counter()
    fixtures();A=[];examples={}
    for i,h,r,p in stream():
        for kind in ['carry','patch']:
            for status in [False,True]:
                for o,d in views(r,kind,status).items():
                    for k in [2,3]:
                        row,eg=audit(d,k)
                        A.append(dict(id=i,object=o,kind=kind,status=int(status),k=k,**row))
                        for label,a in eg:
                            if a:
                                tag=f'{kind}_{int(status)}_{k}_{label}'
                                if tag not in examples:
                                    examples[tag]=dict(id=i,object=o,assignment=a,history={
                                        t:{f:sorted(v) for f,v in s.items()} for t,s in d.items()})
    table(HERE/'objects.csv',A);dump(HERE/'examples.json',examples)
    B=[]
    for (kind,status,k),items in group(A,'kind status k').items():
        C=group(items,'id')
        totals={t:sum(x[t] for x in items) for t in
            'versions true independent pair latest fields_extra pairs_extra lost'.split()}
        freq={t+'_hist':sum(any(x[t] for x in xs) for xs in C.values())
              for t in 'true independent fields_extra pairs_extra lost'.split()}
        freq.update(objects=len(items),multi=sum(x['versions']>=2 for x in items),
              varied=sum(x['independent']>=2 for x in items),
              eligible=sum(x['fields']>=k for x in items))
        B.append(dict(kind=kind,status=status,k=k,**totals,**freq))
    table(HERE/'joins.csv',B)
    print('ok',len(A),'object trials',len(B),'conditions',round(time.perf_counter()-start,3),
          'wall',round(time.process_time()-t0,3),'cpu s',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'peak KiB')
if __name__=='__main__':main()

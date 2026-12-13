"""Check the interval mechanism and exact pair closure of every observed object."""
import time,resource,itertools
from collections import defaultdict
from bindings import views,audit
from screen import HERE,stream
from lib import table,dump,group

def maximal(neighbors):
    # Bron-Kerbosch with deterministic pivot. Vertices use (field,value).
    def step(current,possible,rejected):
        if not possible and not rejected:
            yield current
            return
        u=max(sorted(possible|rejected),key=lambda v:len(possible&neighbors[v]))
        for v in sorted(possible-neighbors[u]):
            yield from step(current+[v],possible&neighbors[v],rejected&neighbors[v])
            possible.remove(v);rejected.add(v)
    yield from step([],set(neighbors),set())

def test(h):
    when=defaultdict(set)
    for idx,t in enumerate(sorted(h)):
        for f,values in h[t].items():
            for v in values:when[f,v].add(idx)
    repeated={k for k,T in when.items() if len(T)<max(T)-min(T)+1}
    adj={k:{l for l in when if l[0]!=k[0] and when[k]&when[l]} for k in when}
    cliques=list(maximal(adj))
    failures=[x for x in cliques if not set.intersection(*(when[u] for u in x))]
    assert all(any(v in repeated for v in q) and len(q)>=3 for q in failures)
    def bad3(c):
        return any(not set.intersection(*(when[u] for u in tri))
                   for tri in itertools.combinations(c,3))
    return dict(objects=1,versions=len(h),keys=len(when),repeating_keys=len(repeated),
                reentry=int(bool(repeated)),multi=int(len(h)>1),
                wide=int(any(len(c)>=3 for c in cliques)),
                wide_reentry=int(bool(repeated) and any(len(c)>=3 for c in cliques)),
                potential=int(any(len(c)>=3 and set(c)&repeated for c in cliques)),
                cliques=len(cliques),wide_cliques=sum(len(c)>=3 for c in cliques),
                exposed_cliques=sum(len(c)>=3 and bool(set(c)&repeated) for c in cliques),
                failures=len(failures),failed_objects=int(bool(failures)),
                failed_triples=int(any(bad3(c) for c in failures)),
                max_width=max(map(len,cliques))),failures

def stress():
    rows=[]
    for n in range(6):
        for flips in itertools.product(range(3),repeat=n):
            states=['000'];v=[0]*3
            for i in flips:v[i]^=1;states.append(''.join(map(str,v)))
            h={j:{a:{b} for a,b in enumerate(v)} for j,v in enumerate(states)}
            r,f=test(h)
            assert r['failures']==audit(h,3)[0]['pairs_extra']
            rows.append(dict(edits=n,sequence='-'.join(states),**r))
    table(HERE/'walks.csv',rows)
    return len(rows)

def main():
    tic=time.perf_counter();cpu=time.process_time()
    n=stress();out=[];examples=[]
    for i,h,r,p in stream():
        for kind in ['carry','patch']:
            for flag in [False,True]:
                for obj,H in views(r,kind,flag).items():
                    z,f=test(H)
                    assert bool(z['failed_triples'])==bool(audit(H,3)[0]['pairs_extra'])
                    out.append(dict(id=i,object=obj,kind=kind,status=int(flag),**z))
                    if f:examples.append(dict(id=i,object=obj,kind=kind,status=int(flag),cliques=f))
    table(HERE/'runs.csv',out)
    B=[]
    for (kind,status),a in group(out,'kind status').items():
        B.append(dict(kind=kind,status=status,**{k:sum(q[k] for q in a) for k in a[0]
                            if k not in ['kind','status','id','object','max_width']},
                      max_width=max(q['max_width'] for q in a)))
    table(HERE/'closure.csv',B);dump(HERE/'false_cliques.json',examples)
    print('ok',n,'binary walks',len(out),'objects × conditions',time.perf_counter()-tic,
          'wall',time.process_time()-cpu,'cpu',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'KiB')
if __name__=='__main__':main()

"""Pure no-label ranking. Run from the transfer directory."""
from stream import *
from admission import *
import numpy as np
import re,math,sys
from functools import lru_cache
K=(1,3,5,10,20);B=(128,256,512,1000)
def words(x):return Counter(terms(x))
def features(texts,question):
    query=list(dict.fromkeys(terms(question)))
    counts=[words(t) for t in texts]
    sizes=np.array([sum(c.values()) for c in counts])
    tf=np.array([[c[w] for w in query] for c in counts],dtype='f8').reshape(len(texts),len(query))
    return sizes,tf
def score(length,tf):
    if len(length)==0:return np.array([],dtype=int)
    n=len(length);df=(tf>0).sum(axis=0)
    idf=np.log1p((n-df+.5)/(df+.5));d=1.5*(.25+.75*length/max(1.,length.mean()))
    parts=(tf*2.5/(tf+d[:,None]))*idf[None,:]
    vals=np.zeros(n)
    for i in range(parts.shape[1]):vals+=parts[:,i]
    return np.argsort(-vals,kind='stable')
def trace(sel,data,ftrs):
    # Features of unselected records are discarded before scoring. All corpus statistics are rebuilt.
    m,tf=ftrs
    begin=time.perf_counter_ns()
    rank=score(m[sel],tf[sel])
    idx=sel[rank]
    spent=np.cumsum(data[0][idx])
    cuts=[min(len(idx),k) for k in K]+spent.searchsorted(B,side='right').tolist()
    p=idx[:max(cuts)+1].tolist()
    ncost=[int(spent[k-1]) if k else 0 for k in cuts]
    latency=time.perf_counter_ns()-begin
    return [len(sel),int(data[1][sel].sum()),int(data[2][sel].sum()),p,cuts,ncost,latency]
def size_word_stream(blocks,codec):
    return [serial(t) if codec=='individual' or i==0 else serial(t).replace(b':',b';',1) for s in blocks for i,t in enumerate(s)]
def run(split,nseeds):
    import resource
    verify(SOURCE,SOURCE_SHA)
    st=time.perf_counter()
    with SOURCE.open('rb') as src:
        for z,item in enumerate(spans(split)):
            case=item['case'];out=Path(f'runs/ranked/{case}.json')
            if out.exists() and json.loads(out.read_text())['nseeds']==nseeds:continue
            s=Path(f'runs/shape/{case}.json');deadline=time.perf_counter()+60
            while not s.exists():
                if time.perf_counter()>deadline:raise RuntimeError(s)
                time.sleep(.5)
            shape=json.loads(s.read_text());row=read(src,item)
            blocks,_=schedule(row)
            msgs=[v for g in blocks for v in g]
            assert hashlib.sha256(b''.join(map(serial,msgs))).hexdigest()==shape['hash']
            sizes=shape['blocks'];total=len(msgs)
            data=tuple(np.asarray(shape[k]) for k in ('length','cost','size'))
            b=time.perf_counter_ns()
            tape=[threshold_stream(sizes,seed,case) for seed in SEEDS[:nseeds]]
            tape_ns=time.perf_counter_ns()-b
            caps={};cap_ns={}
            for unit in ('message','session'):
                for cap in BUDGETS:
                    key=unit+str(cap);b=time.perf_counter_ns()
                    caps[key]=bounded(shape['cost'],sizes,unit=='session',cap)
                    cap_ns[key]=time.perf_counter_ns()-b
            # Query introduced only after every admission decision is finalized.
            b=time.perf_counter_ns()
            ftrs=features(msgs,row['question'])
            feature_ns=time.perf_counter_ns()-b
            results={'full':trace(np.arange(total),data,ftrs)}
            rate_counts={}
            for ci,t in enumerate(tape):
                for k in MODES:
                    for p in P:
                        q=k+':'+str(p)+':'+str(ci)
                        sel=np.flatnonzero(t[k]<p)
                        results[q]=trace(sel,data,ftrs)
                        rate_counts[q]=[] if not sizes else [int(x) for x in np.add.reduceat((t[k]<p).astype('i'),np.r_[0,np.cumsum(sizes)[:-1]].astype(int))]
            for key,v in caps.items():
                results[key]=trace(np.array(v[-1][1],dtype=int),data,ftrs)
                assert results[key][1]==v[-1][0]
            dump(out,dict(case=case,nseeds=nseeds,feature_ns=feature_ns,tape_ns=tape_ns,cap_ns=cap_ns,counts=rate_counts,caps=caps,results=results))
            if z%25==0:print(split,z,case,round(time.perf_counter()-st,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('complete',time.perf_counter()-st)
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else len(SEEDS))

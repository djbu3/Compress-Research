"""Roundoff sensitivity. Repeat chronological indexing using only immediately preceding vectors, never using an offline cache."""
from deployment import reindex
from retrieve import init,enc,search,unpack,BUDGETS,K
from support import *
import numpy as np
def replay(c):
    path=Path('rank',c)
    q=read('queries/'+c+'.json')
    vs=np.stack([enc([x])[0] for x in q])
    prior=cache=None
    dest=Path('causal');dest.mkdir(exist_ok=True)
    allrows=[];diffs=[]
    from segment import count
    for s,m in zip(read('states/'+c+'.json'),read(path/'manifest.json')['states'],strict=True):
        run,arm,k=s['key'].split('/')
        if run in ('policy','paired'):continue
        if prior!=(run,arm):cache={};assert k=='001'
        prior=(run,arm)
        buf,cache,n,_=reindex(s['memory'],cache)
        texts,keys=unpack(buf)
        sizes=np.asarray([count(v+'\n') for v in texts])
        assert len(buf)==m['total_bytes']
        old=np.load(path/f"{m['index']}.npz")
        a=old['order'];b=old['stops']
        mat=vs@keys.T
        changed=0;flips=0;worst=None
        if m['endpoint']:
            saved=unpack((path/(m['key'].replace('/','-')+'.index')).read_bytes())
            assert texts==saved[0]
            worst=float(abs(saved[1]-keys).max()) if len(keys) else 0
        # Use an identical matrix-vector path to avoid extra batch arithmetic differences.
        for j,v in enumerate(vs):
            r,stop,spend=search(v,keys,sizes)
            if np.array_equal(r,a[j]) and np.array_equal(stop,b[j]):continue
            changed+=1
            cuts=[]
            for d in K:
                if set(a[j,:d])!=set(r[:d]):cuts.append('k'+str(d))
            for i,d in enumerate(BUDGETS):
                if set(r[:stop[i]])!=set(a[j,:b[j,i]]):cuts.append('b'+str(d))
            if cuts:
                flips+=1
                diffs.append(dict(conv=c,key=m['key'],qid=j,cuts=cuts,rank=r.tolist(),bounds=stop.tolist(),
                    kcost=np.r_[0,spend][np.minimum(len(texts),K)].tolist(),bspent=np.r_[0,spend][stop].tolist()))
        allrows.append(dict(conv=c,key=m['key'],digest=sha(buf),endpoint=m['endpoint'],same_bytes=int(sha(buf)==m['hash']),
                        queries=len(q),order_changed=changed,prefix_changed=flips,max_abs_delta=worst))
    emit(dest/(c+'.json'),diffs)
    table(dest/(c+'.csv'),allrows)
    print(c,len(allrows),sum(x['queries'] for x in allrows),sum(x['order_changed'] for x in allrows),len(diffs),max(x['max_abs_delta'] or 0 for x in allrows))
if __name__=='__main__':
    init();enc(['warmup'])
    for c in sorted(Path('states').glob('conv-*.json'),reverse=True):replay(c.stem)

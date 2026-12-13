"""Replay incremental indexing and actual online retrieval from the counted state, without cache or labels."""
import numpy as np,sys
from retrieve import init,enc,packed,unpack,search,DIM,BUDGETS
from segment import chunks,tok,split
from support import *
def load_index(p):
    a=timer()
    texts,keys=unpack(p.read_bytes())
    units=np.array([len(tok.encode(t+'\n',add_special_tokens=False).ids) for t in texts],np.int32)
    return (texts,keys,units),(timer()-a)/1e6
def retrieve(q,index):
    texts,keys,units=index
    a=timer();v=enc([q])[0];b=timer()
    positions,limits,_=search(v,keys,units)
    n=min(len(positions),max(20,int(limits[-1])))
    payload=[texts[j] for j in positions[:n]]
    d=timer()
    return payload,positions,limits,(b-a)/1e6,(d-b)/1e6,(d-a)/1e6
def reindex(text,prev):
    """Retain a vector only when the exact passage is also in the immediately preceding state."""
    split.cache_clear()
    pieces=chunks(text)
    texts=[s.strip() for s in pieces]
    missing=list(dict.fromkeys(t for t in texts if t not in prev))
    missing.sort(key=len)
    curr={t:prev[t] for t in texts if t in prev}
    a=timer()
    for start in range(0,len(missing),32):
        lines=missing[start:start+32]
        z=enc(lines).astype('<f2')
        for t,v in zip(lines,z):curr[t]=v.copy()
    b=timer()
    buf=packed(text.encode(),[len(t.encode()) for t in pieces],np.asarray([curr[t] for t in texts]).reshape(-1,DIM))
    return buf,curr,len(missing),(b-a)*1e-9
def replay(c):
    p=Path('rank',c);manifest=read(p/'manifest.json')
    states=read('states/'+c+'.json');qs=read('queries/'+c+'.json')
    log=[];times=[];cache={};prior=None
    for state,m in zip(states,manifest['states'],strict=True):
        run,arm,k=state['key'].split('/')
        if run in ('policy','paired'):continue
        if prior!=(run,arm):cache={};assert k=='001'
        start=timer();buf,cache,n,duration=reindex(state['memory'],cache)
        row=dict(c=c,key=m['key'],new_vectors=n,bytes=len(buf),embedding_s=duration,
                 update_s=(timer()-start)*1e-9,load_ms=None,byte_identical=sha(buf)==m['hash'])
        assert row['bytes']==m['total_bytes']
        log.append(row);prior=(run,arm)
        if m['endpoint']:
            # The saved index is canonical. Fresh embedding batches may differ in FP16 roundoff.
            index,row['load_ms']=load_index(p/(m['key'].replace('/','-')+'.index'))
            z=np.load(p/f"{m['index']}.npz");order=z['order'];stops=z['stops']
            for i,q in enumerate(qs):
                payload,r,limits,enc_ms,rank_ms,t_ms=retrieve(q,index)
                assert np.array_equal(order[i],r) and np.array_equal(stops[i],limits)
                times.append(dict(c=c,key=m['key'],qid=i,encode_ms=enc_ms,search_ms=rank_ms,total_ms=t_ms))
    table('deployment/'+c+'.csv',log);table('deployment/'+c+'_queries.csv',times)
    print(c,len(log),len(times),round(sum(x['update_s'] for x in log),3),np.round(np.percentile([x['total_ms'] for x in times],[50,95]),3))
if __name__=='__main__':
    init();enc(['warmup'])
    if len(sys.argv)>1 and sys.argv[1].endswith('.index'):
        idx,load=load_index(Path(sys.argv[1]))
        payload,r,b,*t=retrieve(sys.argv[2],idx)
        print(json.dumps(dict(load_ms=load,query_ms=t[-1],ranks=r[:20].tolist(),passages=payload[:20]),indent=1))
    else:
        for p in sorted(Path('rank').glob('conv-*')):replay(p.name)

"""Replay three existing LoCoMo writers with their exact stored records and unchanged singleton embeddings."""
from core import *
from common import read,DEV,TEST
import contextlib
from policies import shortlist,flatten
from codec import snapshot_bytes,restore
import memory
W=Path(os.environ['WRITER_LOSS'])
P=Path(os.environ['ORIGIN'])
ARMS={'E0':'event','Atomic':'atom','Raw':'raw'}

def gzread(path):
    with gzip.open(path,'rt') as f:return [json.loads(x) for x in f]

def replay(h,key):
    # Reference hashes check replay only. The update builder never receives the trace or QA.
    def append(state,lines):
        return memory.pack(memory.unpack(state)+lines)
    timeline=gzread(W/f'traces/{h}/{key}.jsonl.gz')
    state=''; tot=0.
    with contextlib.chdir(P):
        for (session,lines,_),prior in zip(memory.stream(h,ARMS[key]),timeline,strict=True):
            assert session==prior['t'] and digest(state)==prior['prior']
            t=clock()
            state=append(state,lines)
            tot+=ms(t)
            assert digest(state)==prior['sha']
    blob=snapshot_bytes(state)
    assert restore(blob)==(state,b'') and len(blob)==timeline[-1]['packed']
    docs=tuple(memory.passages(memory.unpack(state)))
    assert docs==tuple(read(P/f'snap/{h}/{ARMS[key]}_all.json')['records'])
    costs=tuple(memory.tokens(x+'\n') for x in docs)
    assert memory.tokens(state)==timeline[-1]['tokens']
    return docs,costs,dict(h=h,key=key,updates=len(timeline),state_hash=digest(state),tokens=timeline[-1]['tokens'],utf8=len(state.encode()),packed=len(blob),replay_ms=tot)

def matrix(h,dev,key,docs,qs,base):
    arm='raw' if key=='Raw' else ARMS[key]+'_all'
    t=clock()
    if base=='bm25':
        ix=spans.invindex(docs)
        init=ms(t);t=clock()
        scores=spans.lexical(ix,qs)
        return scores,0,init,ms(t)
    if base=='dense':
        with np.load(P/f'emb/{dev}/{h}/e5.npz') as f:
            emb=f[arm+'__one'];q=f['Q'][:len(qs)]
        assert tuple(read(P/f'snap/{h}/{arm}.json')['records'])==docs and emb.shape==(len(docs),384) and emb.dtype.itemsize==2
        init=ms(t);t=clock()
        return q@emb.astype('f').T,emb.nbytes,init,ms(t)
    if base=='pair':
        gs=spans.groups(docs,'pair')
        pairs=[spans.visible(docs,p,'pair') for p in gs]
        ix=spans.invindex(pairs)
        with np.load(P/f'emb/{dev}/{h}/ext.npz') as f:z=f[arm+'__pair'][:len(qs)]
        assert tuple(read(P/f'snap/{h}/{arm}.json')['records'])==docs and z.shape==(len(qs),len(gs))
        init=ms(t);t=clock()
        scores=spans.lexical(ix,qs)
        top=spans.order(scores)[:,:32]
        ranks=flatten(spans.order(shortlist(z,top,scores)),gs,len(docs))
        return ranks,0,init,ms(t)
    raise ValueError(base)

def rank_all(h,dev,key,docs,costs,qs,extra):
    result={}
    for base in ['dense','pair','bm25']:
        scores,nbytes,init,metric=matrix(h,dev,key,docs,qs,base)
        stats=dict(rank=base,key_bytes=nbytes,index_ms=init,total_score_ms=metric)
        if base=='pair':
            result[base]=scores,dict(stats,extra_index_ms=0.,score_times=[])
            continue
        configs={'':Identity,'_policy':extra}
        if base=='bm25':configs.update({'_'+k:v for k,v in BASELINES.items() if k!='bm25'})
        for name,cls in configs.items():
            t=clock()
            obj=cls(docs);setup=ms(t)
            z=[ranked(obj,q,costs,scores[j]) for j,q in enumerate(qs)]
            result[base+name]=np.stack([r for r,m in z]),dict(stats,extra_index_ms=setup,score_times=[m for r,m in z])
    return result

def grade(h,key,docs,costs,qs,ranks):
    import views,judge
    items=[r for r in views.cases(h,key,docs) if r[0]<len(qs)]
    panel=judge.panel(h)
    for j,q in enumerate(qs):assert panel[j]['benchmark']['question']==q
    graded={}
    for method,(order,stat) in ranks.items():
        t=clock()
        scores=judge.answers(items,order,np.array(costs))
        elapsed=ms(t)
        check=False
        if method in ('dense','pair'):
            f=W/f'out/{method}/{h}/{key}.gz'
            if f.exists():
                ref={x[0]:x for x in gzread(f)[1:]}
                for r in scores:
                    a=ref[r[0]]
                    assert a[4]==r[4] and a[7]==r[7] and a[-1]==order[r[0],:len(a[-1])].tolist(),(h,key,method,r[0])
                check=True
        rows=[]
        for r in scores:
            qid=r[0]
            assert set(r[4])<=set('EMC') and len(r[4])==len(CUTS)
            rows.append(dict(q=qid,kind=r[1],category=r[2],status=r[4],fraction=r[5],prefix=r[6],spent=r[7],positions=order[qid,:max(r[6])].tolist()))
        graded[method]=dict(**stat,audit_ms=elapsed,exact_replay=check,items=rows)
    return graded

def process(h,key,x):
    dev='test' if x.final else 'dev'
    t=clock()
    docs,costs,record=replay(h,key)
    record['source_ms']=ms(t)
    qs=read(P/f'frozen/queries/conv-{h}.json')
    if x.smoke:qs=qs[:6]
    ranks=rank_all(h,dev,key,docs,costs,qs,x.cls)
    record['nq']=len(qs)
    record['methods']=grade(h,key,docs,costs,qs,ranks)
    record['elapsed_ms']=ms(t)
    return record

if __name__=='__main__':
    x=options('locomo')
    check()
    log=Log('locomo',x)
    done={(r['h'],r['key']) for r in log.previous}
    histories=TEST if x.final else DEV[:1] if x.smoke else DEV
    for h in histories:
        for key in ARMS:
            if (h,key) not in done:
                rec=process(h,key,x)
                log.save(rec)
                print(h,key,'queries',rec['nq'],'elapsed_ms',round(rec['elapsed_ms'],1),flush=True)
    assert len(log.previous)==len(ARMS)*len(histories)
    log.finish()

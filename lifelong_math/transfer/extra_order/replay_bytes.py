"""Verify the reranker uses only boundary-coded retained bytes on a real-data slice."""
from evaluate import *
from live import pack_group
from stream import length,TOKENIZER,Tokenizer,serial,verify,SOURCE,SOURCE_SHA,TOKENIZER_SHA,schedule,spans,read
from admission import threshold_stream
verify(SOURCE,SOURCE_SHA);verify(TOKENIZER,TOKENIZER_SHA)
tok=Tokenizer.from_file(str(TOKENIZER));rows=[]
with SOURCE.open('rb') as src:
    for span in itertools.islice(spans('test'),8):
        j=span['case']
        shape=load(f'runs/shape/{j}.json');order=load(f'runs/pointwise/{j}.json')
        sessions=np.repeat(np.arange(len(shape['blocks'])),shape['blocks']).tolist()
        row=read(src,span);blocks,_=schedule(row)
        text=[m for block in blocks for m in block]
        mask=threshold_stream(shape['blocks'],3721,j)['session']
        for p in (.5,1.):
            keep=mask<p
            state=b''.join(pack_group(block,True) for s,block in enumerate(blocks) if keep[sessions.index(s)])
            original=b''.join(serial(t) for i,t in enumerate(text) if keep[i])
            nt=length(tok,state.decode());by=len(state)
            assert by==len(original)==sum(c for i,c in enumerate(shape['size']) if keep[i])
            assert nt==length(tok,original.decode())==sum(c for i,c in enumerate(shape['cost']) if keep[i])
            t=time.perf_counter()
            first,second=deploy(state,row['question'])
            elapsed=1e3*(time.perf_counter()-t)
            for got,expected in [(first,order),(second,round_robin(order,sessions))]:
                assert got==[text[i] for i in expected if keep[i]]
                idx=[i for i in expected if keep[i]]
                c=np.cumsum([shape['length'][i] for i in idx])
                for b in B:
                    k=c.searchsorted(b,side='right')
                    assert length(tok,''.join(got[:k]))==(c[k-1] if k else 0)
            rows.append(dict(case=j,p=p,n=len(first),tokens=nt,bytes=by,elapsed_ms=elapsed))
save('replay_bytes',rows)
print('Verified',len(rows),'complete states and both orders using the original question only')

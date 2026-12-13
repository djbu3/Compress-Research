"""Use the previous frozen projection and tokenizer. Read labels only in a separate scoring pass."""
from pathlib import Path
import sys,os,json,time,hashlib
from collections import Counter
from tokenizers import Tokenizer
from datetime import datetime
OLD=Path(os.environ.get('LME_CACHE',Path.home()/'locomo_discovery/generalization')).resolve()
sys.path.insert(0,str(OLD))
from projection import spans,SOURCE,TOKENIZER,SOURCE_SHA,TOKENIZER_SHA,verify
from retriever import terms
def serial(msg):
    b=msg.encode()
    return str(len(b)).encode()+b':'+b
def decode(payload):
    v=memoryview(payload);i=0
    while i<len(v):
        k=payload.index(b':',i);n=int(v[i:k]);i=k+1+n
        assert i<=len(v)
        yield bytes(v[k+1:i]).decode()
    assert i==len(v)
def schedule(row):
    """External evaluation clock. Stage a source-only prefix. No question contents enter this function."""
    seen=[]
    cutoff=row['question_date']
    for j,(date,s) in enumerate(zip(row['haystack_dates'],row['haystack_sessions'],strict=True)):
        if date<=cutoff:
            turn=tuple(f"{date} {t['role']}| {t['content']}\n" for t in s)
            seen.append((date,j,turn))
    seen.sort(key=lambda a:a[0])
    return tuple(r[2] for r in seen),[r[1] for r in seen]
def read(src,item):
    src.seek(item['start'])
    return json.loads(src.read(item['size']))
def dump(p,data):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    temp=p.with_suffix('.tmp.'+str(os.getpid()));temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')));temp.replace(p)
def length(tok,text):return len(tok.encode(text,add_special_tokens=False).ids)
def collect(split):
    import resource
    verify(SOURCE,SOURCE_SHA);verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER));st=time.perf_counter()
    with SOURCE.open('rb') as src:
        for z,item in enumerate(spans(split)):
            j=item['case'];p=Path(f'runs/shape/{j}.json')
            if p.exists():continue
            row=read(src,item)
            sessions,offline_order=schedule(row)
            # Each charge or lexical statistic is a pure function of its own arriving record.
            text=[t for session in sessions for t in session]
            t=time.perf_counter()
            lens=[length(tok,m) for m in text]
            tok_s=time.perf_counter()-t
            t=time.perf_counter()
            blobs=[serial(m) for m in text]
            raw=b''.join(blobs)
            assert list(decode(raw))==text
            cost=[n+len(str(len(m.encode())))+1 for n,m in zip(lens,text)]
            nbytes=list(map(len,blobs))
            sz=[len(x) for x in sessions]
            t_pack=time.perf_counter()-t
            # Validate the whole serialization in a deterministic sample. Run more checks in replay.
            if z<3 or z%29==0:
                assert length(tok,raw.decode())==sum(cost)
                assert length(tok,''.join(text))==sum(lens)
                chosen=blobs[2::11]+blobs[1::9]
                cc=cost[2::11]+cost[1::9]
                assert length(tok,b''.join(chosen).decode())==sum(cc)
            data=dict(case=j,length=lens,size=nbytes,cost=cost,blocks=sz,tok_s=tok_s,pack_s=t_pack,hash=hashlib.sha256(raw).hexdigest())
            dump(f'runs/order/{j}.json',dict(order=offline_order,release_size=[len(s) for s in row['haystack_sessions']]))
            dump(p,data)
            if z<3 or z%25==0:print(split,z+1,j,len(text),sum(cost),round(time.perf_counter()-st,3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('finished',split,time.perf_counter()-st)
if __name__=='__main__':collect(sys.argv[1])

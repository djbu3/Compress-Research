"""End-to-end independent replay on actual byte strings. Consume last retained bytes and incoming block only."""
from rank import *
from retriever import BM25,Record
from time import perf_counter_ns as now
from analytic import save
import itertools

def pack_group(session,slotted):
    rows=[]
    for i,t in enumerate(session):
        r=serial(t) if not slotted or i==0 else serial(t).replace(b':',b';',1)
        rows.append(r)
    return b''.join(rows)
def unpack_state(payload):
    messages=[];groups=[];offset=0
    while offset<len(payload):
        start=offset
        while payload[offset:offset+1].isdigit():offset+=1
        first=payload[offset]==58
        assert payload[offset] in (58,59)
        n=int(payload[start:offset]);offset+=1
        messages.append(payload[offset:offset+n].decode());offset+=n
        if first:groups.append(start)
    assert offset==len(payload)
    return messages,groups
def trim(old,s,cap,slotted,tok):
    payload=old
    for unit in ([s] if slotted else ([v] for v in s)):
        piece=pack_group(unit,slotted);cost=length(tok,piece.decode())
        if cost>cap:continue
        _,groups=unpack_state(payload)
        tot=length(tok,payload.decode())
        start=0
        for n in groups[1:]+[len(payload)]:
            if cost+tot<=cap:break
            tot-=length(tok,payload[start:n].decode())
            start=n
        payload=payload[start:]+piece
    return payload
def cold(blob,q,tok):
    begin=now()
    text,_=unpack_state(blob)
    arr=[Record(0,0,0,1,'',x) for x in text]
    idx=BM25(arr,((i,) for i in range(len(text))))
    open_ns=now()-begin
    begin=now()
    weight=idx.score(q);rank=sorted(range(len(text)),key=weight.__getitem__,reverse=True)
    delivery='';seen=0
    for v in rank:
        proposed=delivery+text[v]
        if length(tok,proposed)>256:break
        delivery=proposed;seen+=1
    fetch_ns=now()-begin
    return delivery,open_ns,fetch_ns,seen
def replay(s,case,mode,tok):
    rng=np.random.default_rng([SEEDS[0],case])
    update_times=[];mem=b''
    for block in s:
        b=now()
        if mode=='full':mem+=pack_group(block,False)
        elif mode.endswith('1000') or mode.endswith('6000'):
            mem=trim(mem,block,int(mode[-4:]),mode.startswith('session'),tok)
        else:
            # Same combination of random choices as the tape recorded in rank.py
            n=len(block);v=rng.random(n);pos=classes(n,rng)[mode]
            mem+=pack_group([m for i,m in enumerate(block) if v[pos[i]]<.5],False)
        update_times.append(now()-b)
    return mem,update_times
def run():
    verify(SOURCE,SOURCE_SHA);verify(TOKENIZER,TOKENIZER_SHA);tok=Tokenizer.from_file(str(TOKENIZER))
    rows=[];st=time.perf_counter()
    with SOURCE.open('rb') as src:
        for i,span in enumerate(itertools.islice(spans('test'),16)):
            j=span['case'];ranked=loadr(j)
            row=read(src,span);s,_=schedule(row)
            alltext=[t for block in s for t in block]
            modes=['full',*MODES]
            if i<8:modes+=['message1000','session1000','message6000','session6000']
            for mode in modes:
                blob,ms=replay(s,j,mode,tok)
                y,open_ns,fetch_ns,n=cold(blob,row['question'],tok)
                key=mode+':0.5:0' if mode in MODES else mode
                nr,nt,nb,idx,cuts,spent,ns=ranked[key]
                assert len(blob)==nb and length(tok,blob.decode())==nt
                assert y==''.join(alltext[a] for a in idx[:cuts[-3]]) and n==cuts[-3],(j,key)
                for size,t in zip(cuts,spent):assert length(tok,''.join(alltext[a] for a in idx[:size]))==t
                rows.append(dict(case=j,arm=mode,sessions=len(s),n=nr,tokens=nt,bytes=nb,updates_ms=sum(ms)/1e6,open_ms=open_ns/1e6,fresh_query_ms=fetch_ns/1e6,
                                 digest=hashlib.sha256(blob).hexdigest(),prefix=hashlib.sha256(y.encode()).hexdigest()))
            save('live',rows)
            print(j,len(rows),round(time.perf_counter()-st,3))
def loadr(j):return json.loads(Path(f'runs/ranked/{j}.json').read_text())['results']
if __name__=='__main__':run()

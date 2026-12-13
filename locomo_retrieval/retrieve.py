"""Matched dense retrieval. The only inputs are the experimental states, plain question strings and shared models."""
from support import *
from segment import count
import torch,numpy as np,struct,os,sys,statistics
from transformers import AutoTokenizer,AutoModel
HEADER='<4sIII';DIM=384;BUDGETS=[64,128,256,512,1000];K=[1,3,5,10,20]
def packed(raw,lens,keys):
    assert sum(lens)==len(raw)
    return struct.pack(HEADER,b'MLM1',DIM,len(lens),len(raw))+raw+np.array(lens,dtype='<u4').cumsum(dtype='<u4').tobytes()+np.asarray(keys,dtype='<f2').tobytes()
def unpack(obj):
    magic,dim,n,length=struct.unpack(HEADER,obj[:16]);assert magic==b'MLM1' and dim==DIM
    ends=np.frombuffer(obj,dtype='<u4',offset=16+length,count=n)
    records=[obj[16+int(a):16+int(b)].decode().strip() for a,b in zip([0]+ends.tolist(),ends)]
    keys=np.frombuffer(obj,dtype='<f2',offset=16+length+4*n).reshape(n,dim).astype('f')
    assert len(obj)==16+length+772*n
    return records,keys
def search(query,keys,cost):
    scores=keys@query
    rank=np.argsort(-scores,kind='stable')
    spend=np.cumsum(cost[rank])
    stops=spend.searchsorted(BUDGETS,side='right')
    return rank,stops,spend
def init():
    global tokenizer,encoder
    torch.set_num_threads(1);torch.manual_seed(17)
    model=Path(os.environ.get('MINILM','../MEMORY_RESEARCH/.local/models/all-MiniLM-L6-v2'))
    for line in Path('embedding.sha256').read_text().splitlines():
        h,p=line.split(maxsplit=1);assert h==sha((model/Path(p).name).read_bytes())
    tokenizer=AutoTokenizer.from_pretrained(model,local_files_only=True)
    encoder=AutoModel.from_pretrained(model,local_files_only=True).eval()
@torch.inference_mode()
def enc(lines):
    x=tokenizer(lines,return_tensors='pt',padding=True,truncation=False)
    assert x.input_ids.size(1)<=256
    h=encoder(**x).last_hidden_state
    z=(h*x.attention_mask.unsqueeze(-1)).sum(1)/x.attention_mask.sum(1,keepdim=True)
    return torch.nn.functional.normalize(z,p=2,dim=1).numpy()
def run(p):
    t0=timer();c=p.stem;out=Path('rank',c);out.mkdir(exist_ok=True,parents=True)
    part=read(p);recs=part['records']
    qs=read('queries/'+c+'.json')
    units=np.array(part['units'],dtype=np.int32)
    start=timer()
    vecs=np.empty((len(recs),DIM),np.float16)
    ordered=sorted(range(len(recs)),key=lambda i:len(recs[i]))
    for first in range(0,len(recs),32):
        ids=ordered[first:first+32];vecs[ids]=enc([recs[i] for i in ids])
    docs_s=(timer()-start)*1e-9
    queries=[];enc_us=[]
    for q in qs:
        t=timer();queries.append(enc([q])[0]);enc_us.append((timer()-t)/1000)
    rows=[];payloads=read('states/'+p.name)
    # Cache only exact duplicate states for research, count the entire deployed index on each row.
    digestkey={};group_end={};seen={}
    for state in part['rows']:
        group_end[state['run'],state['arm']]=state['key']
    for state,rawstate in zip(part['rows'],payloads,strict=True):
        assert state['key']==rawstate['key']
        ids=state['ids'];digest=state['digest'];key=state['key']
        raw=rawstate['memory'].encode()
        begin=timer();buffer=packed(raw,state['lens'],vecs[ids]);saved=sha(buffer)
        recs_here,keys=unpack(buffer)
        assert recs_here==[recs[j] for j in ids] and sha(raw)==digest
        sizes=units[ids]
        pack_us=(timer()-begin)/1000
        ending=group_end[state['run'],state['arm']]==key
        if ending:(out/(key.replace('/','-')+'.index')).write_bytes(buffer)
        if digest not in seen:
            i=len(seen);seen[digest]=i
            order=np.empty((len(qs),len(ids)),np.uint16);stops=np.empty((len(qs),len(BUDGETS)),np.uint16)
            spent=np.empty((len(qs),len(BUDGETS)),np.uint16);kcost=np.empty((len(qs),len(K)),np.uint16)
            timing=np.empty(len(qs),np.float32)
            for j,v in enumerate(queries):
                ts=timer();r,b,m=search(v,keys,sizes);timing[j]=(timer()-ts)/1000
                order[j]=r;stops[j]=b
                spent[j]=np.r_[0,m][b];kcost[j]=np.r_[0,m][np.minimum(len(ids),K)]
            assert (spent<=np.array(BUDGETS)).all()
            np.savez_compressed(out/f'{i}.npz',order=order,stops=stops,spend=spent,kcost=kcost,us=timing)
            digestkey[digest]=[float(np.median(timing)),float(np.quantile(timing,.95))]
        rows.append(dict(key=key,index=seen[digest],hash=saved,digest=digest,endpoint=ending,
            text_bytes=len(raw),tokens=state['tokens'],text_tokens=state['text_tokens'],n=len(ids),key_bytes=768*len(ids),meta_bytes=16+4*len(ids),
            total_bytes=len(buffer),pack_us=pack_us,search50_us=digestkey[digest][0],search95_us=digestkey[digest][1]))
    emit(out/'manifest.json',dict(states=rows,queries_hash=sha(Path('queries',p.name).read_bytes()),doc_unique=len(recs),doc_seconds=docs_s,encode_us=enc_us,elapsed=(timer()-t0)*1e-9))
    print(c,len(rows),len(seen),len(recs),len(qs),round(docs_s,2),'doc s',np.round(np.quantile(enc_us,[.5,.95]),1),'question us',round((timer()-t0)*1e-9,2),'s')
if __name__=='__main__':
    init();enc(['warmup'])
    for p in sorted(Path('parts').glob('conv-*.json')):run(p)

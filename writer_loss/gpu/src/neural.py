"""Offline GPU measurements. Reads only original question strings and actual deployed passages."""
from spans import *
import torch,transformers
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification
torch.set_num_threads(2);torch.manual_seed(17)
def load(name):
    t0=now()
    model=(AutoModel if name in ['mini','e5'] else AutoModelForSequenceClassification).from_pretrained(name,local_files_only=True,dtype=torch.float16,attn_implementation='sdpa').eval().cuda()
    tok=AutoTokenizer.from_pretrained(name,local_files_only=True)
    log('loaded',name,now()-t0)
    return tok,model
@torch.inference_mode()
def forward(obj,data,pair=False):
    tok,model=obj
    start=now();n=len(data)
    output=np.zeros((n,1 if pair else 384),'f');order=sorted(range(n),key=lambda i:sum(map(len,data[i])) if pair else len(data[i]))
    torch.cuda.reset_peak_memory_stats()
    seq=0;maxlen=0;compute=0
    for lo in range(0,n,192):
        take=order[lo:lo+192]
        batch=[data[i] for i in take]
        args=tuple(list(g) for g in zip(*batch)) if pair else (batch,)
        z=tok(*args,padding=True,truncation=False,return_tensors='pt')
        maxlen=max(maxlen,z.input_ids.shape[1]);assert maxlen<=512,maxlen
        seq+=int(z.attention_mask.sum());z=z.to('cuda')
        torch.cuda.synchronize();start_net=now()
        out=model(**z)
        if pair:r=out.logits
        else:
            mask=z.attention_mask.unsqueeze(-1);r=torch.nn.functional.normalize((out.last_hidden_state.float()*mask).sum(1)/mask.sum(1),p=2,dim=-1)
        output[take]=r.float().cpu().numpy()
        compute+=now()-start_net
    assert np.isfinite(output).all()
    return output,dict(n=n,tokens=seq,seconds=now()-start,compute=compute,peak=torch.cuda.max_memory_allocated(),max_length=maxlen)
def prep(path):
    data=read(path);return data,Path('emb',path.parent.name,path.stem),sha(path.read_bytes())
def score(job,modelnames,regimes):
    t0=now();paths=sorted(Path('jobs',job).glob('*.json'))
    assert paths
    for name in modelnames:
        isce=name in ('ce','bge')
        obj=load(name)
        for p in paths:
            data,folder,digest=prep(p)
            report=folder/(name+'.json')
            if report.exists() and read(report)['digest']==digest:continue
            qs=data['qs'];arms=data['arms'];results={};fields={}
            if not isce:
                Q,usage=forward(obj,[(('query: ' if name=='e5' else '')+q) for q in qs])
                results['Q']=Q;fields['Q']=usage
                for arm,it in arms.items():
                    xs=it['records']
                    for kind in (['one']+(['pair','block','window4'] if arm in regimes else [])):
                        units=xs if kind=='one' else [visible(xs,g,kind) for g in groups(xs,kind)]
                        docs,cost=forward(obj,[('passage: ' if name=='e5' else '')+u for u in units])
                        key=arm+'__'+kind
                        results[key]=docs.astype('f2');fields[key]=cost
            else:
                mini=np.load(folder/'mini.npz')
                for arm,it in arms.items():
                    if arm not in regimes:continue
                    xs=it['records'];n=len(xs)
                    dense=mini['Q']@mini[arm+'__one'].astype('f').T
                    lex=lexical(invindex(xs),qs)
                    union=norm(dense)+norm(lex)
                    # All methods get the same shortlist for paired reranker comparisons.
                    for typ,matrix in [('hy',union),('den',dense),('lex',lex)]:
                        if name=='bge' and typ!='hy':continue
                        candidates=order(matrix)[:,:min(32,n)]
                        results[arm+'__'+typ]=candidates.astype('i2')
                    # Cache the union so measured cost can be attributed by exact selected pair counts.
                    top=[r for k,r in results.items() if k in [arm+'__'+a for a in ('hy','den','lex')]]
                    seed=[sorted(set(map(int,vs))) for vs in np.concatenate(top,axis=1)]
                    idx=[(j,i) for j,g in enumerate(seed) for i in g]
                    pairs=groups(xs,'pair')
                    z=mini[arm+'__pair'].astype('f')
                    pair_scores=mini['Q']@z.T
                    pairtop=order(pair_scores)[:,:32];results[arm+'__pairtop']=pairtop.astype('i2')
                    support={a:[] for a in range(n)}
                    for e,g in enumerate(pairs):
                        for a in g:support[a].append(e)
                    pairidx=[]
                    for j,row in enumerate(results[arm+'__hy']):
                        windows=set(int(y) for y in pairtop[j])
                        for a in row:windows.update(support[a])
                        pairidx.extend((j,e) for e in sorted(windows))
                    for key,s,t in [('one',xs,idx),('pair',[visible(xs,g,'pair') for g in pairs],pairidx)]:
                        inp=[(qs[j],s[i]) for j,i in t]
                        score,cost=forward(obj,inp,True);out=np.full((len(qs),len(s)),-1e4,'f')
                        for (j,i),v in zip(t,score[:,0]):out[j,i]=v
                        results[arm+'__'+key]=out;fields[arm+'__'+key]=cost
                    log('progress',name,p.stem,arm,len(idx),len(pairidx),round(now()-t0,2))
            npfile(folder/(name+'.npz'),**results)
            emit(report,dict(digest=digest,stats=fields))
            log('completed',name,p.stem,round(now()-t0,3),max(x['peak'] for x in fields.values()))
        del obj;torch.cuda.empty_cache()
    log('WALL',now()-t0)
if __name__=='__main__':
    print(torch.__version__,transformers.__version__)
    score(sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(','))

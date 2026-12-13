"""Single-key substitution, keeping query and every competing vector fixed. Diagnostics only."""
from envstudy import *
def picks(h,a):
    s=endpoints(h,a);x=s['records'];d=spans.dates(x);g=spans.groups(x,'pair')
    lookup={k:i for i,k in enumerate(g)};out=[]
    for i,kind,cat,first,paths,atoms in reviewed(s):
        if kind!='positive':continue
        relevant={r for pos,neg in atoms.values() for group in pos for r in group}
        for k,(pos,neg) in atoms.items():
            choices=sorted(t[0] for t in pos if len(t)==1)
            if neg or not choices:continue
            j=choices[0];l=j+1 if j+1<len(x) and d[j+1]==d[j] else j-1
            if l<0 or d[l]!=d[j]:continue
            p=lookup[tuple(sorted([l,j]))]
            rand=min((abs(len(t)-len(x[l])),sha(str(k)+'/'+str(r)),r) for r,t in enumerate(x) if d[r]!=d[j])[2]
            out.append(dict(h=h,arm=a,q=i,fact=k,cat=cat,target=j,real=l,other=rand,key=p,companion=int(l in relevant),first=first))
    return x,out
def unit(z):return z/(np.linalg.norm(z,axis=-1,keepdims=True)+1.e-10)
def evaluate(h,a,model):
    x,items=picks(h,a);z=np.load(D/'emb'/('dev' if h in DEV else 'test')/h/(model+'.npz'))
    tag=('raw' if a=='raw' else a+'_all')+'__'
    docs=unit(z[tag+'one'].astype('f'));keys=unit(z[tag+'pair'].astype('f'));qs=unit(z['Q'])
    base=qs@docs.T;out=[]
    for r in items:
        j,b,u,p,i=[r[t] for t in ['target','real','other','key','q']]
        q=qs[i];row=base[i];s=float(row[j]);t=float(row[b]);c=float(docs[j]@docs[b])
        def rank(y):
            return 1+np.count_nonzero(row>y)-int(s>y)+np.count_nonzero(row[:j]==y)
        ref=rank(s);mid=float(unit(docs[j]+docs[b])@q);expected=(s+t)/math.sqrt(2+2*c)
        assert abs(mid-expected)<.00002
        values=dict(centroid=mid,context=float(keys[p]@q),random=float(unit(docs[j]+docs[u])@q))
        info=dict(**r,model=model,angle=c,s=s,t=t,initial=ref)
        for m,v in values.items():
            info[m+'_score']=v-s;info[m+'_worse']=int(rank(v)>ref);info[m+'_rank']=rank(v)-ref;info[m+'_rr']=1/rank(v)-1/ref;info[m+'_5']=int(rank(v)<=5)-int(ref<=5)
        out.append(info)
    return out
def reduce(rs):
    rows=[]
    for (model,a,cond),g in group(rs,'model arm companion').items():
        H=group(g,'h')
        ms=[k for k in rs[0] if k.startswith(('context_','centroid_','random_','local_','swap_','masked_')) or k=='angle']
        r=dict(model=model,arm=a,companion=cond,n=len(g),histories=len(H))
        for field in ms:
            per=[np.mean([float(s[field]) for s in d]) for d in H.values()];r[field]=np.mean(per)
            if field.endswith('_rr') or field.endswith('_score'):
                ci=boot(per);r[field+'_lo']=ci['lo'];r[field+'_hi']=ci['hi']
        rows.append(r)
    return rows
def probe(cohort):
    import torch,transformers
    torch.set_num_threads(1);torch.manual_seed(971)
    base=Path(os.environ.get('MLM',str(Path.home()/'MEMORY_RESEARCH/.local/models/all-MiniLM-L6-v2')))
    assert sha((base/'model.safetensors').read_bytes())=='53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db'
    tok=transformers.AutoTokenizer.from_pretrained(base,local_files_only=True)
    mod=transformers.AutoModel.from_pretrained(base,local_files_only=True).eval()
    print(torch.__version__,transformers.__version__);out=[];stats=[]
    @torch.inference_mode()
    def encode(texts,bounds):
        data=tok(texts,return_offsets_mapping=True,padding=True,return_tensors='pt',truncation=False)
        spans=data.pop('offset_mapping');real=data.attention_mask[:,:,None]
        mask=((spans[:,:,0]>=torch.tensor([b[0] for b in bounds])[:,None])&(spans[:,:,1]<=torch.tensor([b[1] for b in bounds])[:,None])&(spans[:,:,1]>spans[:,:,0]))[:,:,None]
        assert mask.sum(1).min()>0 and data.input_ids.shape[1]<=512
        states=mod(**data).last_hidden_state
        return unit((states*real).sum(1).numpy()),unit((states*mask).sum(1).numpy()),int(real.sum())
    for h in ids(cohort):
        for a in ['raw','event','atom']:
            x,u=picks(h,a);t0=now();u=sorted(u,key=lambda r:sha('probe971/'+str(r)))[:24]
            texts=[];bounds=[]
            for r in u:
                j,b,i=r['target'],r['real'],r['q']
                for y in [qs(h)[i],x[j]]:texts.append(y);bounds.append((0,len(y)))
                for k in [b,r['other']]:
                    if b<j:txt=x[k]+'\n'+x[j];lo=len(x[k])+1
                    else:txt=x[j]+'\n'+x[k];lo=0
                    texts.append(txt);bounds.append((lo,lo+len(x[j])))
            vs=[];hs=[];n=0
            for i in range(0,len(texts),24):
                m,t,k=encode(texts[i:i+24],bounds[i:i+24]);vs.append(m);hs.append(t);n+=k
            full,local=np.vstack(vs),np.vstack(hs);stats.append(dict(h=h,arm=a,wall=now()-t0,seq=len(texts),tokens=n,model_batches=len(vs)))
            for l,r in enumerate(u):
                i=4*l;q,ori,b,z=full[i:i+4];s=q@ori;f,real,wrong=local[i+1:i+4]
                out.append(dict(**r,model='mini_fp32',context_score=q@b-s,swap_score=q@z-s,local_score=q@(real-f),masked_score=q@(wrong-f),local_rotate=1-real@f,swap_rotate=1-wrong@f,local_difference=q@(real-wrong),context_difference=q@(b-z)))
            log(h,a,len(out),n)
            table(f'tables/{cohort}/cpu_probe.csv',out);table(f'tables/{cohort}/cpu_cost.csv',stats)
    table(f'tables/{cohort}/cpu_summary.csv',reduce(out))
if __name__=='__main__':
    cohort=sys.argv[1]
    if sys.argv[2]=='cpu':probe(cohort)
    else:
        vals=[]
        for h in ids(cohort):
            for a in ['raw','event','atom']:
                for model in ['mini','e5']:vals+=evaluate(h,a,model)
            log(h,len(vals))
        table(f'tables/{cohort}/geometry.csv',vals);table(f'tables/{cohort}/geometry_summary.csv',reduce(vals))

"""Zero-fit, prefix-only interventions. No future messages or labels read here."""
from lib9 import *
from views import variants,cue
import os,resource,hashlib
t0=now()
import torch
from transformers import AutoModel,AutoTokenizer
d=Path(os.environ.get('MINILM',Path.home()/'MEMORY_RESEARCH/.local/models/all-MiniLM-L6-v2'))
print(torch.__version__,{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in d.glob('*') if p.is_file()})
tok=AutoTokenizer.from_pretrained(d,local_files_only=True)
model=AutoModel.from_pretrained(d,local_files_only=True).eval()
t=now()
cache={}
def embed(xs):
    missing=list(dict.fromkeys(x for x in xs if x not in cache))
    if missing:
        u=tok(missing,return_tensors='pt',padding=True)
        with torch.no_grad():
            h=model(**u,output_hidden_states=True).hidden_states
            a=u.attention_mask.unsqueeze(-1)
            z=torch.stack([torch.nn.functional.normalize((h[l]*a).sum(1)) for l in [3,6]],dim=1).numpy()
            cache.update(zip(missing,z))
    return np.stack([cache[x] for x in xs])
r=[]
for key,h in read('writers.json').items():
    if not key.endswith('n'):continue
    x=variants(h,True)
    E=embed(h);F=embed([x['raw']]+[x[f'del{i}'] for i in range(len(h))])
    sim=E[:,1]@E[:,1].T
    for i,u in enumerate(h):
        w=u.partition(': ')[2]
        r.append(dict(id=key,pos=i,recency=i,length=cost(u.encode()),cue=cue(u),speaker=int(u.startswith('User:')),
                    number=int(bool(re.search(r'\d|\bone|\btwo|\bthree|\bfour|\bfive|\bsix',w,re.I))),
                    name=len(re.findall(r'\b[A-Z][a-z]+',w[1:])),
                    modality=len(re.findall(r"\b(?:no|if|not|would|can|could|change|instead|different|actually)\b",w,re.I)),
                    temporal=len(re.findall(r'\b(?:today|tomorrow|earlier|later|morning|pm|am)\b|\d:\d',w,re.I)),
                    adjacent=sim[i,i+1] if i+1<len(h) else sim[i,i-1],
                    centrality=sim[i].mean(),novelty=1-np.delete(sim[i],i).max(),
                    middle=1-F[0,0]@F[i+1,0],last=1-F[0,1]@F[i+1,1]))
table('results/features.csv',r)
print('turns',len(r),'texts',len(cache),'total_s',now()-t0,'excluding_load_s',now()-t,'peak_KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

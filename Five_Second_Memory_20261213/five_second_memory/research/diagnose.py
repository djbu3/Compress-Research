"""No model calls. Additional paired decompositions of archived scores."""
from bench import *
import csv,collections
def save(file,rows):
    with open(Path('tables')/(file+'.csv'),'w') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
def items(k):
    return {(r['seed'],z['i']):z for p in range(6) for r in gz('scores/hidden/%s_%s.gz'%(p,k.replace(':','-')))['rows'] for z in r['items']}
ks='posterior:linear-list posterior:linear-mass posterior:linear-exact posterior:linear-greedy net:linear posterior:hidden-bits net:hidden route:defer route:clock bm25 pack:column pack:typed pack:typedday pack:event pack:split'.split()
d={k:items(k) for k in ks}
out=[]
for a,b in [(ks[0],ks[i]) for i in (1,2,3,4)]+[(ks[i],ks[i+1]) for i in (5,7,9,11,13)]:
    for category in ('all',*CATS):
        rr=[(u,d[b][i]) for i,u in d[a].items() if category in ('all',u['cat'])]
        assert all(u['cat']==v['cat'] for u,v in rr)
        gain=sum(u['b80']>v['b80'] for u,v in rr);loss=sum(u['b80']<v['b80'] for u,v in rr)
        out.append(dict(policy=a,reference=b,stratum=category,n=len(rr),gains=gain,losses=loss,net=gain-loss,
        equal_top20=sum(u['top']==v['top'] for u,v in rr),equal_need=sum(u['need']==v['need'] for u,v in rr),equal_first=sum(u['top'][0]==v['top'][0] for u,v in rr)))
        if category=='all' or b in ('net:linear','posterior:linear-exact','route:clock'):print(a,b,category,*list(out[-1].values())[4:])
save('interventions',out)
# Within-budget differences in completion under the saved rankings. Do not infer probabilities from retrieval grades.
curves=[]
for b in range(1,257):
    scores={k:sum(z['need']<=b for z in f.values()) for k,f in d.items()}
    curves.append(dict(budget=b,**scores))
save('cutoffs',curves)
# Fold scores across histories before correlation. No training or searches here.
K='bm25 ppr knap mmr_0.5 tfidf pair content prf_5_0.2 neighbor_2 lookup random cover'.split()
def gate(k,var):
    f=Path(f'scores/grid/gate_{var}_{k}.gz')
    return gz(f if f.exists() else f'scores/baselines/gate_atomic_{k}_{var}.gz')['mean']
all_scores={}
for k in K:
    rg=[gate(k,v) for v in ['plain','paraphrase']]
    rr=[s['mean'] for p in range(3) for s in gz(f'scores/rep/{p}/{k}.gz')['views'].values()]
    rh=[gz(f'scores/hidden/{p}_{k}.gz')['mean'] for p in range(6)]
    all_scores[k]=[rg,rr,rh]
def ranks(x):
    v=np.round(np.array(x),10)
    return np.array([np.sum(v<z)+.5*(np.sum(v==z)+1) for z in v])
results=[]
for metric in 'pres full b48 b80 b128 b256 one multi time open frac k1 k3 k5 k10 k20 oracle tokens bytes search'.split():
    ranks3=[ranks([np.mean([s[metric] for s in all_scores[k][i]]) for k in K]) for i in range(3)]
    scores=[np.corrcoef(x,y)[0,1] if x.std()*y.std()>0 else '' for i,x in enumerate(ranks3) for y in ranks3[i+1:]]
    results.append(dict(metric=metric,gate_rep=scores[0],gate_final=scores[1],rep_final=scores[2]))
save('agreement',results)

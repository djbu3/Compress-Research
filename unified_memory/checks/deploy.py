"""Recreate every message from its designated user state, request and permitted ranking cache."""
from retrieval import *
from service import inspect,request,create,change_state
from setup10 import histories
P=read('results/packets.json.gz')
Q=read('queries.json');L=read('lookup.json');X=read('contexts.json')
R=read('results/ranks.json.gz')
H=histories()
def eligible(m):
    return dict(raw='raw',event='event',atom='atom',atomv='factor',graph='factor',versions='factor',
                raw_bm='raw',raw_ce='raw',event_ce='event',atom_ce='atom',route='joint',unified='joint',
                event_route='event_source',recent='raw',source_recent_ce='raw')[m]
def rebuild(m,b,r,q):
    d=decode(b)
    if m in d:return text(d[m])
    if m=='unified':return inspect(b)
    if m in ['route','event_route']:
        tag='versions' if m=='route' else 'event'
        order=route(d,q,{k:r[k] for k in ['raw',tag]},tag)
        return pack_context(d['raw'],order,192)[0]
    if m=='recent':return pack_context(d['raw'],reversed(range(len(d['raw']))),192)[0]
    if m=='source_recent_ce':
        k=len(d['raw']);v=rank([1/(3+r['raw']['ce'].index(i))+(1/(k-i+2) if i>=k-4 else 0) for i in range(k)])
        return pack_context(d['raw'],v,192)[0]
    u=m.split('_')[0];return pack_context(d[u],r[u][m.split('_')[1]],192)[0]
totals=defaultdict(list)
for i,q in Q.items():
    for m,k in L[i].items():
        h=q['history'];b=bytes.fromhex(P[h][eligible(m)])
        t=now();s=rebuild(m,b,R[i],q['turn']);totals[m].append(1000*(now()-t))
        assert 'Earlier memory\n'+s+'\nNew request\n'+q['turn']==X[k]
    for u in R[i]:
        # Recompute lexical lists from this view, without user labels.
        h=q['history'];b=bytes.fromhex(P[h][eligible(u)])
        xs=decode(b)[u]
        bare=[re.sub(r'\[[0-9 ,]+\] *','',x) for x in xs]
        gs=pairs(xs);docs=[text(bare[j] for j in a) for a in gs]
        ids=rank(bm(docs,q['turn']));v=R[i][u];assert v['shortlist']==ids[:32]
        assert v['ce']==dedup(j for t in [ids[j] for j in rank(v['logits'])]+ids[32:] for j in gs[t])
print('Reconstructed',sum(map(len,totals.values())),'prompts plus',len(R)*4,'retrieval orders')
for m,v in totals.items():print(m,round(avg(v),4),'ms to decode and deliver')
# Checked against the exact logged packet inputs, includes gate regression on live state.
b=create('source',['User: Book the vet visit Tuesday.'],'')
b,s=change_state(b,'User: Switch to Sunday.','EDIT|Tuesday|Sunday|0');assert s=='commit'
assert 'Tuesday -> Sunday' in request(b,'User: When is it?')[1]['content']
b,s=change_state(b,'User: Switch again to Monday.','EDIT|Sunday|Monday|0');assert s=='commit'
assert 'Sunday -> Monday' in inspect(b)
n,s=change_state(b,'User: Which one?','ASK|–|–|0');assert n==b and s=='defer'

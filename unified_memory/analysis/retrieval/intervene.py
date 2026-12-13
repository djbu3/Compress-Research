"""Reader-facing interventions using only the raw + factorized packet and cached scores."""
from retrieval import refs,pack_context,rank,read,decode,dump,Path,re,np
def interventions(d,q,r,B=192):
    # Query q already determines the cached rank vectors supplied in r.
    xs=d['raw'];n=len(xs);base=np.zeros(n)
    for j,k in enumerate(r['raw']['ce']):base[k]=1/(3+j)
    for j in range(max(n-4,0),n):base[j]+=1/(n-j+2)
    scores={k:np.zeros(n) for k in ['current','divide','once','rescale']}
    total=0.
    for j,k in enumerate(r['versions']['ce'][:6]):
        desc=d['versions'][k];ids=[x for x in refs(desc) if x<n]
        if not ids:continue
        t=int(re.search(r' @(\d+): ',desc)[1])
        w=1/(3+j);total+=w
        if t in ids:scores['current'][t]+=w
        scores['divide'][ids]+=w/len(ids)
        scores['once'][ids]=np.maximum(scores['once'][ids],w)
        scores['rescale'][ids]+=w
    if total:scores['rescale']*=total/scores['rescale'].sum()
    return {name:pack_context(xs,rank(base+v),B)[0] for name,v in scores.items()}
if __name__=='__main__':
    root=Path('analysis/retrieval')
    Q=read('queries.json');P=read('results/packets.json.gz');R=read('results/ranks.json.gz')
    d={h:decode(bytes.fromhex(p['joint'])) for h,p in P.items()}
    out={i:interventions(d[q['history']],q['turn'],R[i]) for i,q in Q.items()}
    assert len(out)==108 and all(len(x)==4 for x in out.values())
    dump(root/'contexts.json',out)
    print('Packed',len(out),'requests for',list(next(iter(out.values()))))

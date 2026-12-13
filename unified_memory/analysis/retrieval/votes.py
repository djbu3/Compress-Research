from retrieval import *
import time,resource
start=now();cpu=time.process_time()
root=Path('analysis/retrieval')
G=read('data/gold.json');Q=read('queries.json')
P=read('results/packets.json.gz');R=read('results/ranks.json.gz')
data={h:decode(bytes.fromhex(p['joint']))|decode(bytes.fromhex(p['atom']))|decode(bytes.fromhex(p['event'])) for h,p in P.items()}
details=[]
for i,q in Q.items():
    if i not in G or G[i]['mode']=='ASK':continue
    h=q['history'];d=data[h];n=len(d['raw']);r=R[i];xs=d['raw']
    base=np.zeros(n)
    for j,k in enumerate(r['raw']['ce']):base[k]=1/(3+j)
    for j in range(max(n-4,0),n):base[j]+=1/(n-j+2)
    for kind in ['versions','event','atom']:
        E=[];cur=[]
        for k in r[kind]['ce'][:6]:
            val=d[kind][k]
            turns=[x for x in refs(val) if x<n]
            E.append(turns)
            if kind=='versions':
                t=int(re.search(r' @(\d+): ',val)[1])
                cur.append([x for x in turns if x==t])
        controls=['raw','normal','once','divide']+(['current','rescale','earliest','latest'] if kind=='versions' else [])
        for ctrl in controls:
            e=cur if ctrl=='current' else E
            if ctrl in ('earliest','latest'):
                e=[([min(g) if ctrl=='earliest' else max(g)] if g else []) for g in E]
            vot=np.zeros(n)
            for j,ids in enumerate(e):
                w=1/(3+j)
                if ctrl=='raw' or not ids:continue
                if ctrl=='once':vot[ids]=np.maximum(vot[ids],w)
                else:vot[ids]+=w/len(ids) if ctrl=='divide' else w
            if ctrl=='rescale' and vot.sum()>0:
                vot*=sum(1/(3+j) for j,g in enumerate(E) if g)/vot.sum()
            for b in [96,192]:
                out,ids=pack_context(xs,rank(base+vot),b)
                seen=set(ids);paths=[set(a) for a in G[i]['paths']]
                details.append(dict(id=i,h=h,B=b,kind=kind,control=ctrl,contain=int(any(p<=seen for p in paths)),
                     prefix=int(any(set(ids[:len(p)])==p for p in paths)),ids=' '.join(map(str,ids)),
                     edges=sum(map(len,e)),distinct=len(set(sum(e,[]))),mass=float(vot.sum()),peak=float(vot.max())))
table(root/'vote_cases.csv',details)
orig={(r['id'],int(r['B']),r['m']):r for r in rows(root/'details.csv')}
for r in details:
    if r['control'] in ['normal','raw']:
        name='source_recent_ce' if r['control']=='raw' else 'route' if r['kind']=='versions' else r['kind']+'_route'
        assert r['ids']==orig[r['id'],r['B'],name]['ids']
a={(x['id'],x['B'],x['kind'],x['control']):x for x in details}
summary=[]
for (kind,B,ctrl),chunk in group(details,'kind B control').items():
    out=dict(kind=kind,B=B,control=ctrl,n=len(chunk),hits=sum(r['contain'] for r in chunk),prefix=sum(r['prefix'] for r in chunk),
             **means(chunk,'edges distinct mass peak'))
    for base in ['normal','raw']:
        dif=[avg(r['contain']-a[r['id'],B,kind,base]['contain'] for r in group_rows) for group_rows in group(chunk,'h').values()]
        out.update({base+'_'+k:v for k,v in interval(dif).items()})
    summary.append(out)
    print(kind,B,ctrl,out['hits'],out['prefix'],*(round(out[k],3) for k in 'edges distinct mass peak normal_delta normal_lo normal_hi'.split()))
table(root/'vote_summary.csv',summary)
print('wall s',now()-start,'cpu s',time.process_time()-cpu,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

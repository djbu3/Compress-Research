"""Summarize saved grades. Per-history pairing on LoCoMo, per item on MuSiQue."""
import csv
from collections import defaultdict
from core import *
CATEGORIES={1:'multi',2:'temporal',3:'open',4:'single'}
def avg(a):return float(np.mean(a))
def partition(rows,key):
    out=defaultdict(list)
    for r in rows:out[r[key]].append(r)
    return out
def save(dest,rows):
    if not rows:return
    with open(dest,'w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=rows[0])
        w.writeheader();w.writerows(rows)

def paired(matrix,units,key,methods,query,rows):
    if not methods:return
    indexes=np.random.default_rng(200617).integers(0,len(units),(10000,len(units)))
    for base in methods:
        if base==query or (query=='dense_policy' and base!='dense'):continue
        if base in ('source_order','random','dense_policy'):continue
        x=matrix[query]-matrix[base]
        effect=x.mean(0)*100
        lo,hi=np.quantile(x[indexes].mean(1)*100,[.025,.975],axis=0)
        se=x.std(0,ddof=1)*100/len(x)**.5 if len(x)>1 else np.zeros(len(effect))
        for j,cut in enumerate(CUTS):
            rows.append(dict(key=key,policy=query,base=base,n=len(x),metric=cut,delta=effect[j],lo=lo[j],hi=hi[j],se=se[j],z=effect[j]/se[j] if se[j] else '',win=int((x[:,j]>0).sum()),lost=int((x[:,j]<0).sum())))

def locomo(records,split):
    out=[];delta=[];timing=[]
    specs={'E0':'event_all','Raw':'raw_all','Atomic':'atom_all'}
    if split=='dev':
        with open('assets/pair_dev.csv') as f:prior={(x['arm'],x['cut']):x for x in csv.DictReader(f)}
    for key,r in partition(records,'key').items():
        units=[x['h'] for x in r]
        methods=r[0]['methods'].keys()
        groups={}
        for name in methods:
            m=[x['methods'][name] for x in r]
            # All reported times are synchronous local process times with archived model outputs.
            timing.append(dict(memory=key,method=name,total_questions=sum(x['nq'] for x in r),tokens=avg([x['tokens'] for x in r]),bytes=avg([x['packed']+z['key_bytes'] for x,z in zip(r,m)]),cached_replay_ms=sum(x['replay_ms'] for x in r),updates=sum(x['updates'] for x in r),index_ms=avg([z['index_ms']+z['extra_index_ms'] for z in m]),rank_ms=(sum(z['total_score_ms']+sum(z['score_times']) for z in m)/sum(x['nq'] for x in r)),reference_verified=sum(z['exact_replay'] for z in m)))
            for cat in ['all','foil',*CATEGORIES.values()]:
                sample=[[d for d in z['items'] if (d['kind']=='negative' if cat=='foil' else d['kind']=='positive' and (cat=='all' or CATEGORIES[d['category']]==cat))] for z in m]
                sample=[a for a in sample if a]
                if not sample:continue
                X=[np.asarray([[int(s=='E') for s in d['status']] for d in a],float) for a in sample]
                mean=np.stack([v.mean(0) for v in X])
                if cat=='all':
                    assert len(mean)==len(units)
                    groups[name]=mean
                row=dict(memory=key,method=name,category=cat,histories=len(X),n=sum(map(len,X)),**dict(zip(CUTS,mean.mean(0)*100)))
                if split=='dev' and name=='pair' and cat=='all':
                    for k in CUTS:assert np.isclose(row[k],float(prior[specs[key],k]['rate']),atol=1e-8,rtol=0), (key,k,row[k],prior[specs[key],k]['rate'])
                out.append(row)
                if cat=='all':print(key,name,row['n'],*(round(row[k],2) for k in ['full','k5','b256','b512']))
        for query in ['bm25_policy','dense_policy']:paired(groups,units,key,methods,query,delta)
    return out,delta,timing

def musique(records,split):
    out=[];delta=[];timing=[]
    methods=records[0]['methods'].keys()
    use=sorted(set(r['support'] for r in records))
    group={}
    for k in methods:
        for count in ['all',*use]:
            a=[r for r in records if count=='all' or r['support']==count]
            matrix=np.array([[1]+r['methods'][k]['complete'] for r in a],float)
            hits=np.array([[1]+[v/r['support'] for v in r['methods'][k]['hits']] for r in a],float)
            if count=='all':group[k]=matrix
            opt={f'fits{b}':100*avg([r['gold_cost']<=b for r in a]) for b in B}
            out.append(dict(method=k,marked=count,n=len(a),**dict(zip(CUTS,100*matrix.mean(0))),**{f'frac_{m}':v for m,v in zip(CUTS,100*hits.mean(0))},**opt))
        if k not in ('random','source_order'):
            v=[r['methods'][k] for r in records]
            setup=[w['bm25_index_ms']+w['extra_index_ms'] for w in v]
            lat=[w['bm25_score_ms']+w['extra_score_ms'] for w in v]
            timing.append(dict(method=k,n=len(records),tokens=avg([r['tokens'] for r in records]),bytes=avg([r['bytes'] for r in records]),prepare_ms=avg([r['prepare_ms'] for r in records]),index_ms=avg(setup),rank_ms=avg(lat),median_ms=np.median(lat),p95_ms=np.quantile(lat,.95)))
        print(k,len(records),*(round(v,2) for v in (100*group[k].mean(0))[[0,3,7,8]]))
    print('decomposition disagreements',sum(not r['matches_decomposition'] for r in records),'duplicate pools',sum(r['unique']<r['n'] for r in records))
    paired(group,records,'music',methods,'policy',delta)
    return out,delta,timing

def run(a):
    split='final' if a.final else 'dev' if a.development else 'smoke'
    stem=f'outputs/{a.dataset}.{split}'
    records=[json.loads(s) for s in Path(stem+'.jsonl').read_text().splitlines()]
    if a.final:assert len(records)==(256 if a.dataset=='musique' else 21)
    rows,paired_rows,timing=(locomo if a.dataset=='locomo' else musique)(records,split)
    for tag,g in [('summary',rows),('paired',paired_rows),('timing',timing)]:save(stem+'.'+tag+'.csv',g)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dataset',choices=['locomo','musique'])
    choice=p.add_mutually_exclusive_group(required=True)
    for k in ('development','smoke','final'):choice.add_argument('--'+k,action='store_true')
    run(p.parse_args())

from summarize import *
from collections import Counter
def compare(gold=None):
    records=[];policies=['V0','V1','V2','V3']
    for path in sorted(Path('verifier').glob('conv-*/*.json')):
        o=load(path);d=load(o['src'])
        for i,x in o['reference'].items():
            if gold is not None:x=gold[(d['conv'],d['session'],i)]
            if x is None or 'U' in ''.join(x[:3]):continue
            ids=d['pool'][i]['claimed'];isvalid=all(set(z)=={'Y'} for z in x[:3])
            for v in policies:
                edges=o[v]['edges'].get(i,[])
                used=i in o[v]['selected']
                r=dict(conv=d['conv'],session=d['session'],id=i,policy=v,valid=isvalid,admitted_all=len(edges)==len(ids),admitted_any=bool(edges),selected=used,unsupported=x[0]=='N',tp=0,fp=0,tn=0,fn=0,labels=x)
                for j,s,u in zip(ids,x[1],x[2]):
                    truth=x[0]+s+u=='YYY'
                    r[('t' if (j in edges)==truth else 'f')+('p' if j in edges else 'n')]+=1
                records.append(r)
    out=[]
    for v in policies:
        rows=[r for r in records if r['policy']==v]
        def get(g):
            bad=sum(not r['valid'] for r in g); n=len(g)
            fp=sum(r['admitted_all'] and not r['valid'] for r in g)
            fn=sum(not r['admitted_all'] and r['valid'] for r in g)
            selected=sum(r['selected'] for r in g);unsafe=sum(r['selected'] and r['unsupported'] for r in g)
            edges={k:sum(r[k] for r in g) for k in ['tp','fp','tn','fn']}
            def div(x,y):return x/y if y else None
            return dict(n=n,invalid=bad,admitted_all=n-bad-fn+fp,invalid_admitted=fp,bad_accept=div(fp,bad),invalid_share=div(fp,n-bad-fn+fp),valid_reject=div(fn,n-bad),selected=selected,unsupported_selected=unsafe,unsupported_rate=div(unsafe,selected),**edges,edge_fp=div(edges['fp'],edges['fp']+edges['tn']),edge_precision=div(edges['tp'],edges['tp']+edges['fp']))
        metrics=get(rows);groups={c:[r for r in rows if r['conv']==c] for c in sorted(set(r['conv'] for r in rows))}
        sims=[get(sum((groups[c] for c in sample),[])) for sample in itertools.product(groups, repeat=len(groups))]
        for k in ['bad_accept','invalid_share','valid_reject','edge_fp','edge_precision','unsupported_rate']:
            vals=[m[k] for m in sims if m[k] is not None]
            metrics[k+'_lo']=np.percentile(vals,2.5) if vals else None
            metrics[k+'_hi']=np.percentile(vals,97.5) if vals else None
        out.append(dict(policy=v,**metrics))
    name='expert/' if gold else 'verifier/'
    write(name+'compared.csv',records);write(name+'metrics.csv',out)
    for m in out:print(name,m['policy'],*[m[k] for k in ('n','invalid','admitted_all','invalid_admitted','selected','unsupported_selected','tp','fp','tn','fn')])
if __name__=='__main__':
    compare()
    if Path('expert/labels.json').exists():
        labels=load('expert/labels.json')
        compare({tuple(v):labels[k] for k,v in load('expert/key.json').items()})

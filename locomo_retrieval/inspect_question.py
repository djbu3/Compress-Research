"""Offline evidence viewer, no model loads. All references use one-based displayed passage numbers."""
from evaluate import *
from argparse import ArgumentParser
def explain(c,key,i,mode='review',cut='k5'):
    rec=next(r for r in rows(c,mode) if r['key']==key)
    ref=read('audit/sets/'+c+'.json')
    item=ref['panel'][i]
    p=read('parts/'+c+'.json')
    stored=next(m for m in p['rows'] if m['key']==key)
    texts=[p['records'][n] for n in stored['ids']]
    z=np.load(Path('rank',c,str(rec['index'])+'.npz'))
    order=[int(j)+1 for j in z['order'][i]]
    at={r:t+1 for t,r in enumerate(order)}
    k=METRICS.index(cut)
    n=len(order) if k==0 else min(K[k-1],len(order)) if k<=5 else int(z['stops'][i,k-6])
    ev=next((x for x in rec['results'] if x['q']==i),None)
    turn={t['dia_id']:dict(date=s['date'],**t) for s in read('audit/source/'+c+'.json') for t in s['turns']}
    evidence=[]
    if ev:
        for a in sorted(set(itertools.chain.from_iterable(ev['routes']))):
            entry={'atom':a,'text':ref['atoms'][a]}
            for typ,groups in zip(['support','incompatible'],rec['evidence'].get(str(a),[[],[]])):
                entry[typ]=[dict(visible=all(at[s]<=n for s in g),spans=[dict(line=s,rank=at[s],text=texts[s-1]) for s in g]) for g in groups]
            evidence.append(entry)
    return dict(conv=c,key=key,mode=mode,qid=i,item=item,
                cited_sources={d:turn.get(d) for d in sorted(set(item['benchmark']['evidence'])|{d for path in item['paths'] for src in path['sources'] for d in src})},
                verdict=ev['status'][k] if ev else 'not eligible',fraction=ev['fraction'][k] if ev else None,cut=cut,judgment=ev,evidence=evidence,
                retrieved=[dict(rank=j+1,line=s,text=texts[s-1]) for j,s in enumerate(order[:n])])
if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('conv');parser.add_argument('key');parser.add_argument('qid',type=int)
    parser.add_argument('--mode',choices=['sample','review','auto'],default='review')
    parser.add_argument('--cut',choices=METRICS,default='k5')
    args=parser.parse_args()
    print(json.dumps(explain(args.conv,args.key,args.qid,args.mode,args.cut),indent=2,ensure_ascii=False))

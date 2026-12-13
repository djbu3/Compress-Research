"""Score all changed prefixes under strictly incremental indexing. One difference per query and cut."""
from costing import csvrows
from metrics import *
def run(mode):
    changes=[];summary=[]
    for c in MAIN+SPLIT['dev']:
        data=csvrows('causal/'+c+'.csv')
        deltas=read('causal/'+c+'.json')
        earlier=collections.defaultdict(list)
        for d in deltas:earlier[d['key']].append(d)
        diff=collections.Counter()
        for m in ['review','auto'] if mode=='both' else ['review']:
            for r in rows(c,m):
                if r['key'] not in earlier:continue
                answers={q['q']:q for q in r['results']}
                for item in earlier[r['key']]:
                    if item['qid'] not in answers:continue
                    q=answers[item['qid']];claim={'qid':q['q'],'kind':q['kind'],'benchmark':dict(category=q['category']),'first':q['first']}
                    ev={int(k):v for k,v in r['evidence'].items()}
                    alt=score_at(claim,q['routes'],ev,*[np.array(item[k]) for k in ['rank','bounds','kcost','bspent']])
                    for i,cut in enumerate(METRICS):
                        if q['status'][i]!=alt['status'][i] or q['fraction'][i]!=alt['fraction'][i]:
                            assert cut in item['cuts']
                            diff[m+'_affected']+=1
                            diff[m+'_flipped']+=q['status'][i]!=alt['status'][i]
                            changes.append(dict(conv=c,key=r['key'],mode=m,cut=cut,q=q['q'],kind=q['kind'],old=q['status'][i],new=alt['status'][i],fraction_old=q['fraction'][i],fraction_new=alt['fraction'][i]))
        summary.append(dict(conv=c,states=len(data),**{k:sum(int(r[k]) for r in data) for k in ('queries','same_bytes','order_changed','prefix_changed')},
                            max_abs_delta=max(float(r['max_abs_delta'] or 0) for r in data),
                            **{m+'_'+t:diff[m+'_'+t] for m in ('review','auto') for t in ('affected','flipped')}))
    totals={k:(max if k=='max_abs_delta' else sum)(r[k] for r in summary) for k in list(summary[0])[1:]}
    table('tables/causal.csv',summary+[dict(conv='total',**totals)])
    emit('tables/causal_changed.json',changes)
    print(totals)
if __name__=='__main__':run(sys.argv[1])

"""Post-retrieval diagnostic from the frozen reviewer spans. No new retrieval."""
from metrics import *
def minimum(paths,ev):
    # Exact smallest union of visible supporting groups, for uncontested paths.
    def solve(path):
        combos={frozenset()}
        for a in path:
            pos,neg=ev.get(str(a),[[],[]])
            if neg or not pos:return set()
            ways={old.union(g) for g in pos for old in combos}
            combos=set()
            for g in sorted(ways,key=len):
                if not any(kept<=g for kept in combos):combos.add(g)
        return combos
    pool=set().union(*(solve(p) for p in paths))
    return min(map(len,pool),default=None)
def diagnostic():
    out=[];cases=[];allrows=[]
    for c in MAIN:
        ref=read('audit/sets/'+c+'.json')
        for r in rows(c,'review'):
            arm=r['key'].split('/')[1]
            for q in r['results']:
                if q['kind']!='positive':continue
                n=minimum(q['routes'],r['evidence'])
                assert bool(n)==(q['status'][0]=='E')
                info=dict(arm=arm,conv=c,qid=q['q'],category=q['category'],min_records=n,full=q['status'][0],routes=len(q['routes']),
                    multi=int(all(len(p)>1 for p in q['routes'])))
                for k,limit in enumerate(K,1):info['k'+str(limit)]=q['status'][k]
                allrows.append(info)
    for by,g in grouped(allrows,['arm']):
        for k in K:
            so=[r for r in g if r['full']=='E'];fail=[r for r in so if r[f'k{k}']!='E']
            out.append(dict(**by,k=k,n=len(g),stored=len(so),single=sum(r['min_records']==1 for r in so),
                stored_missed=len(fail),could_fit=sum(r['min_records']<=k for r in fail),more_required=sum(r['min_records']>k for r in fail)))
    table('tables/review/min_records.csv',allrows);table('tables/review/depth.csv',out)
    for r in out:
        if r['k'] in (1,5,20):print(*r.values())
if __name__=='__main__':diagnostic()

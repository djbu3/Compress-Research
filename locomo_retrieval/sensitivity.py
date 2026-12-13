"""Post hoc diagnostics. Never enter construction, indexing or live search."""
from metrics import *
from costing import csvrows

def cautions():
    def tsv(name):
        return list(csv.DictReader(open('checks/'+name+'.tsv'),delimiter='\t'))
    items=[(r['history'],int(r['qid']),r['assessment']=='direct') for r in tsv('positive_B/judgments')]
    items+=[(r['conversation'],int(r['qid']),r['source_support']==r['answer_sufficiency']=='Y') for r in tsv('positive_C/decisions')]
    items+=[(r['conv'],int(r['qid']),r['decision']=='adequate') for r in tsv('dev_exclusions/cases') if r['set']=='positive']
    assert len(items)==100 and len({(c,i) for c,i,_ in items})==100
    print('Independent reference audit',collections.Counter(z for _,_,z in items))
    return {(c,i) for c,i,v in items if not v}
def costs(paths,ev,units):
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
    pool=set().union(*(solve(path) for path in paths))
    return min((sum(units[i-1] for i in group) for group in pool),default=None)
def check():
    flagged=cautions()
    ss=[];foils=[];width=[]
    for c in MAIN:
        panel=read('audit/sets/'+c+'.json')['panel']
        parts=read('parts/'+c+'.json')
        states=list(rows(c,'review'))
        base={q['q']:q for r in states if r['key'].startswith('raw') for q in r['results']}
        for row in states:
            a=row['key'].split('/')[1]
            indices=next(x['ids'] for x in parts['rows'] if x['key']==row['key'])
            charges=[parts['units'][x] for x in indices]
            pos=[q for q in row['results'] if q['kind']=='positive']
            required={q['q']:costs(q['routes'],row['evidence'],charges) for q in pos}
            for q in pos:assert (q['status'][0]=='E')==(required[q['q']] is not None)
            for j,m in enumerate(METRICS):
                neg=[q for q in row['results'] if q['kind']=='negative']
                foils.append(dict(conv=c,arm=a,cut=m,n=len(neg),raw_present=sum(base[q['q']]['status'][0]=='E' for q in neg),
                    yes=sum(q['status'][j]=='E' for q in neg),conflict=sum(q['status'][j]=='C' for q in neg),
                    unsupported_by_raw=sum(q['status'][j]=='E' and base[q['q']]['status'][0]!='E' for q in neg)))
                if j>5:
                    fail=[q for q in pos if q['status'][0]=='E' and q['status'][j]!='E']
                    width.append(dict(conv=c,arm=a,cut=m,fail=len(fail),fit=sum(required[q['q']]<=B[j-6] for q in fail)))
                for sample,subset in [('no_open',[q for q in pos if q['category']!=3]),
                        ('omit_flagged',[q for q in pos if (c,q['q']) not in flagged]),
                        ('raw_complete',[q for q in pos if base[q['q']]['status'][0]=='E']),
                        ('every_ordinary',pos),('ignore_conflict',pos),('first_route',pos)]:
                    n=len(subset)
                    if sample=='every_ordinary':n+=sum(q['kind']=='excluded' for q in panel)
                    def passes(q):
                        if sample=='ignore_conflict':return int(q['positive'][j])
                        if sample=='first_route':
                            k=len(indices) if j==0 else K[j-1] if j<=5 else q['b_counts'][j-6]
                            def allhere(uid):
                                good,bad=q['start'][str(uid)]
                                return good!=None and good<=k and (bad==None or bad>k)
                            return all(allhere(t) for t in q['routes'][0])
                        return q['status'][j]=='E'
                    ok=sum(passes(q) for q in subset)
                    ss.append(dict(sample=sample,conv=c,arm=a,cut=m,n=n,complete=ok,rate=pc(ok,n)))
    dest=Path('tables/review')
    table(dest/'sensitivity_by_history.csv',ss);table(dest/'foil_by_history.csv',foils)
    p=[]
    for by,g in grouped(ss,['sample','arm','cut']):
        p.append(dict(**by,n=sum(s['n'] for s in g),complete=sum(s['complete'] for s in g),rate=avg(g,'rate')))
    table(dest/'sensitivity.csv',p)
    for inrows,cols,filename in [(foils,'n raw_present yes conflict unsupported_by_raw','foils'),(width,'fail fit','budget_fit')]:
        table(dest/(filename+'.csv'),[dict(**by,**{k:sum(r[k] for r in g) for k in cols.split()}) for by,g in grouped(inrows,['arm','cut'])])
    for r in csvrows(dest/'budget_fit.csv'):
        if r['cut']=='b256':print(r)
    for r in csvrows(dest/'foils.csv'):
        if r['cut']=='full':print(r)
if __name__=='__main__':check()

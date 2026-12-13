"""Observational cost frontier and abstention delivery. Do not call records false answers."""
from score import recover
from analytic import *
def readcsv(name):
    with open('runs/'+name+'.csv') as f:return list(csv.DictReader(f))
def frontier():
    rows=[]
    for (arm,p),cases in group([v for v in readcsv('test_charges') if int(v['eligible'])],'arm p'):
        rows.append(dict(arm=arm,p=p,n=len(cases),**{k:statistics.fmean(float(q[k]) for q in cases) for k in ('tokens','bytes','rank_ms')}))
    scores={(a['arm'],a['p'],a['cut']):a for a in readcsv('test_summary')}
    for row in rows:
        row.update({k:float(scores[row['arm'],row['p'],k]['marked']) for k in ('full','k5','t256')})
    for row in rows:
        for keys in [('tokens',),('tokens','bytes','rank_ms')]:
            def dominates(x,y):
                gains=[y[k]-x[k] for k in keys]+[x[k]-y[k] for k in ('full','t256')]
                return min(gains)>=0 and max(gains)>0
            row['frontier_'+str(len(keys)+2)+'d']=int(not any(dominates(r,row) for r in rows))
    save('frontier',rows)
    print('Frontier',[(r['arm'],r['p']) for r in rows if r['frontier_3d']])
    print('Positive costs',rows[0])
def abstention():
    diag=[]
    for j,lab,x,status in classified('test'):
        if status!='abstain':continue
        for label,res in load(f'runs/ranked/{j}.json')['results'].items():
            arm,p,idx=recover(label)
            diag.append(dict(case=j,arm=arm,p=p,seed=idx,returned=int(res[4][6]>0),delivered=res[5][6]))
    save('abstention',diag)
    save('abstention_summary',[dict(arm=k,p=p,n=len(set(v['case'] for v in rows)),**means(rows,'returned delivered'))
        for (k,p),rows in group(diag,'arm p')])
if __name__=='__main__':frontier();abstention()

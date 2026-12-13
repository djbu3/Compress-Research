from pool import *
from exact import table
import collections

def summary(split):
    rows=[];cost=[];error=[];files=sorted((F/split).glob('*.json'))
    expected={'pilot':8,'holdout':64,'debug':1}
    assert len(files)==expected[split]
    for file in files:
        raw=json.loads(file.read_text())
        actual=hashlib.sha256(Path('pool.py').read_bytes()+Path('LOCK.md').read_bytes()).hexdigest()
        assert actual==raw['version']
        for row in raw['rows']:
            seed=row['seed'];label=row['setting'];key=dict(seed=seed,setting=label)
            for result in row['measurements']:rows.append(dict(**key,**{"input_"+k:v for k,v in row["params"].items()},**result))
            cost.append(dict(**key,**{k:row[k] for k in ['n_options','schema_ms','ridge_ms','pool_ms','selection_ms','wall_ms']}))
            for m,y in row['estimate'].items():
                delta=np.array(y)-np.array(row['future'])
                error.append(dict(**key,method=m,total_variation=float(np.abs(delta).sum()/2),l2_squared=float((delta**2).sum())))
    table(split+'_outcomes',rows);table(split+'_timings',cost);table(split+'_estimation',error)
    ix=collections.defaultdict(list)
    for r in rows:ix[r['setting'],r['method']].append(r)
    def arr(label,m,key='utility'):
        return np.array([r[key] for r in ix[label,m]])
    measures=['storage','work','return_cost','full','partial_full','stored','all_retrieved','partial','utility','regret','select_ms']
    avg=[dict(setting=l,method=m,n=len(g),**{k:arr(l,m,k).mean() for k in measures}) for (l,m),g in ix.items()]
    table(split+'_means',avg)
    diffs=[]; index=np.random.default_rng(701).integers(len(files),size=(5000,len(files)))
    tests=[('mix','exact_fraction'),('greedy_two','greedy_one'),('mix','exact_store'),
           ('mix','exact_atoms'),('mix','coverage'),('mix','greedy_one'),('mix','greedy_two'),
           ('oracle','mix'),('ridge','uniform'),('ridge','history'),('ridge','public'),('ridge','mix'),
           ('coverage','atoms_greedy'),('exact_store','coverage'),('greedy_two','coverage')]
    for l,_ in settings():
        for a,b in tests:
            for k in ['utility','stored','all_retrieved','full','storage','return_cost']:
                d=arr(l,a,k)-arr(l,b,k)
                lo,hi=np.quantile(d[index].mean(axis=1),[.025,.975])
                diffs.append(dict(setting=l,left=a,right=b,outcome=k,n=len(d),mean=d.mean(),lo=lo,hi=hi,
                                  wins=(d>1e-10).sum(),ties=(abs(d)<=1e-10).sum(),losses=(d< -1e-10).sum()))
    table(split+'_delta',diffs)
    print('values by estimator at base')
    for r in avg:
        if r['setting']=='base':print(r['method'],*(round(r[k],4) for k in ['stored','utility','regret','storage','select_ms']))
    print('primary contrasts')
    for r in diffs:
        if (r['outcome']=='utility' and
           ((r['setting']=='alpha_1.0' and r['right'] in ['exact_fraction','greedy_one']) or
            (r['setting']=='retrieval_3' and r['right']=='exact_store') or
            (r['setting']=='base' and (r['right']=='exact_atoms' or r['left']=='ridge')))):
            print(r['setting'],r['left'],r['right'],*[round(float(r[k]),5) for k in ['mean','lo','hi','wins','ties','losses']])
    print('cases, decisions',len(cost),len(rows))
if __name__=='__main__':summary(sys.argv[1])

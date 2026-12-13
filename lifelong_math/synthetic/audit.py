"""Secondary confidence summaries for LoCoMo inequality audit. Conditional on fixed scenario construction."""
from pool import *
from exact import table
import csv
rows=list(csv.DictReader((F/'natural'/'test_scenarios.csv').open()))
u=sorted(set(v['h'] for v in rows)); assert len(u)==7
rng=np.random.default_rng(701).integers(7,size=(5000,7))
out=[]
for name in ('all','block','scatter'):
    for field in ['price','positive','rank','conflict_fallback']:
        per_h=[]
        for h in u:
            r=[t for t in rows if t['h']==h and name in ('all',t['selection'])]
            per_h.append(sum(int(v[field]) for v in r)/sum(int(v['pair_actions']) for v in r))
        a=np.array(per_h);lo,hi=np.quantile(a[rng].mean(1),[.025,.975])
        out.append(dict(layout=name,method=field,pruned=a.mean(),lo=lo,hi=hi,**{'h'+i:j for i,j in zip(u,a)}))
table('natural/uncertainty',out)
print('history bootstrap',out[2])
timing=list(csv.DictReader((F/'holdout_timings.csv').open()))
print('full pool options',min(int(r['n_options']) for r in timing),max(int(r['n_options']) for r in timing),sum(int(r['n_options']) for r in timing))
print('mean construction ms',np.mean([float(r['pool_ms']) for r in timing]))
for name in ('pilot','holdout'):
    rows=list(csv.DictReader((F/(name+'_outcomes.csv')).open()))
    print(name,len(rows))

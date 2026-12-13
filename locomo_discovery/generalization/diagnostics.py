"""Post-hoc descriptions of strict-prefix losses and an audit mismatch. No retraining."""
import json
import csv
from collections import Counter
from projection import ROOT,SOURCE,read_case,spans
from score import table
folder=ROOT/'runs'/'test'
with (folder/'per_query.csv').open() as f:
    r={(int(x['case']),x['policy'],x['method']):x for x in csv.DictReader(f) if x['budget']=='t256'}
rows=[]
for p,m in [('turn','Prior'),('chunk96','BM25'),('turn','Spread'),('turn','Forward'),('turn','Window')]:
    counts=Counter()
    for i,p0,m0 in r:
        if p0!='turn' or m0!='BM25':continue
        raw=r[i,p0,m0]
        trial=r[i,p,m]
        counts[(int(raw['empty']),int(trial['empty']),int(trial['all'])-int(raw['all']),int(trial['marked_all'])-int(raw['marked_all']))]+=1
    assert sum(counts.values())==459
    for (raw_empty,trial_empty,session_delta,marked_delta),count in sorted(counts.items()):
        rows.append(dict(policy=p,method=m,base_empty=raw_empty,trial_empty=trial_empty,session_delta=session_delta,marked_delta=marked_delta,n=count))
    print(p,m,'vs turn BM25',counts)
table(folder/'prefix_changes.csv',rows)
gold={x['case']:x for x in map(json.loads,(ROOT/'offline/test.jsonl').read_text().splitlines())}
ix={x['case']:x for x in spans('test')}
with SOURCE.open('rb') as stream:
    history,_=read_case(stream,ix[483])
    targets=gold[483]['targets']
    evidence=gold[483]['marked']
    print('case 483','targets',targets,'marked',evidence)
    hits=[(s,t,d) for s,(d,session) in enumerate(history) for t,(_,text) in enumerate(session) if 'Alex' in text and 'Germany' in text]
    print('same case Germany and Alex locations',hits)

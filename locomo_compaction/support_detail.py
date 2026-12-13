"""Age and type breakdown for the fixed independent panel."""
from summarize import *
from collections import defaultdict,Counter
fact=rows=None
records=[r for r in csv.DictReader(open('blind/eval/fact_audit.csv')) if r['endpoint']=='True']
ages={(p.stem,i['id']):i['stratum'] for p in Path('ledger').glob('conv-??.json') for i in load(p)}
groups=defaultdict(Counter)
for r in records:
    key=(r['track'],r['arm'])
    for tag in [ages[r['conv'],r['fact_id']]]+r['flags'].split('|')+['all']:
        if tag:groups[key+(tag,)][r['label']]+=1
out=[]
for (t,a,k),g in sorted(groups.items()):
    out.append(dict(track=t,arm=a,subset=k,n=sum(g.values()),recovered=g['E'],partial=g['P'],contradiction=g['C'],uncertain=g['U'],absent=g['A']))
write('eval/fact_subsets.csv',out)
for d in out:
    if d['subset'] in ['early','middle','late','all']:print(*d.values())
claims=list(csv.DictReader(open('blind/eval/claim_audit.csv')))
print('reverse',Counter(r['label'] for r in claims))
for r in claims:
    if r['label']=='N':print(r['track'],r['arm'],r['conv'],r['sample'],r['claim'],r['reason'])

"""No reader scores. All evidence ratings are task-specific, including ambiguity."""
from measure import agreement
from lib import *
agreement()
d=rows('results/support.csv');m=read('results/mask_map.json')
raw=read('results/write.json.gz');drop=read('results/rejected.json')
data=[]
for (k,),z in group(d,'method').items():
    for panel in ['all','positive','revision','transfer','ambiguous','resolved']:
        a=[x for x in z if panel=='all' or panel==x['kind'] or panel=='transfer' and x['id'][0]=='t' or panel=='positive' and x['kind']!='ambiguous']
        r=dict(memory=k,subset=panel,n=len(a))
        for grade in ['sufficient','partial','absent','distorted']:r[grade]=sum(x['grade']==grade for x in a)
        if k in ('event','atom'):
            r.update(delivered=sum(x['short']=='sufficient' for x in a),lost=sum(x['grade']=='sufficient' and x['short']!='sufficient' for x in a),rescue=sum(x['grade']!='sufficient' and x['short']=='sufficient' for x in a))
        data.append(r)
        if panel in ['all','positive']:print(r)
table('results/preservation.csv',data)
print('incremental losses',Counter(r['stage'] for r in rows('data/recover.csv')))
print('changes',sum(len([x for x in r['text'].splitlines() if x.strip()]) for k,r in raw.items() if k.startswith('updates/')),sum(map(len,drop.values())),sum(bool(x) for x in drop.values()))
Y=[]
for k in ['event','atom','updates']:
    a=[z for z in rows('results/writer.csv') if z['method']==k]
    Y.append(dict(writer=k,count=len(a),inputs=sum(int(z['inputs']) for z in a),outputs=sum(int(z['outputs']) for z in a),elapsed=sum(float(z['ms']) for z in a)/1e3))
table('results/writer_totals.csv',Y)
print(Y)

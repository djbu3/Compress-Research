"""Post-hoc blinded review. Primary keys and outcomes stay frozen."""
from lib import *
import random
rng=random.Random(2324)
Y=rows('results/large_cases.csv');H=read('inputs.json');Q=read('queries.json')
z=[x for x in Y if x['method'] in ['raw','raw_ce','unified'] and x['kind']!='clarified' and x['content']=='1']
pairs=group(z,'id path')
def tag(x):return 'exact' if int(x['joint']) else 'contains' if int(x['contain']) else 'other'
vs=group([dict(p=p,cls=tag(t[0])) for p,t in pairs.items()],'cls')
chosen=[x['p'] for k,t in vs.items() for x in rng.sample(t,len(t) if k==('other',) else min(len(t),16))]
rng.shuffle(chosen)
out={};key=[]
for n,(i,p) in enumerate(chosen):
    t=pairs[i,p];x=t[0];k=f'p{n:02d}'
    out[k]=dict(history=H[x['h']],incoming=Q[i]['turn'],operation=x['op'],prior=x['old'],replacement=x['new'],turns=json.loads(p))
    key.append(dict(sample=k,id=i,path=p,cls=tag(x),methods=' '.join(y['method'] for y in t)))
dump('data/paths_blind.json',out)
table('results/paths_map.csv',key)
print(Counter(r['cls'] for r in key))

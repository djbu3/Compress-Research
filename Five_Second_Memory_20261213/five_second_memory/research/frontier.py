"""Observed Pareto sets. Compare within access class. Avoid combining shared weights with per-state size."""
import csv
from pathlib import Path
def rows(f):return list(csv.DictReader(open(f)))
data=rows('tables/hidden.csv')
nets={a['key']:a for a in rows('neural/models.csv') if a['seed']=='810' and a['lr']=='0.035'}
def role(k):
    if k.startswith('posterior:'):return 'program',k.split(':')[1].split('-')[0]
    if k.startswith('net:'):return 'program',k.split(':')[1]
    if k in ['base:latest','random','lookup']:return 'control',None
    if k.startswith('pack:') or k.startswith('base:') or k=='bm25':return 'BM25 format',None
    if k in ['ppr','neighbor_2','pair']:return 'structured edges',None
    return 'text',None
out=[]
for r in data:
    k=r['method'];group,name=role(k)
    if not name:shared=0
    else:shared=int(nets[name]['parameter_bytes'])+int(nets[name]['vocabulary_bytes'])
    for g in [group]+(['text','structured edges'] if k=='bm25' else []):
        out.append(dict(group=g,key=k,shared_arrays_and_vocab_bytes=shared,**{t:float(r[t]) for t in 'bytes tokens pres b80 search write index'.split()}))
def better(u,v,c):
    delta=[(u[m]-v[m])*(1 if m in ('pres','b80') else -1) for m in c]
    return min(delta)>=-1e-10 and max(delta)>1e-10
for v in out:
    for label,c in [('quality','bytes tokens pres b80 shared_arrays_and_vocab_bytes'),('warm','bytes tokens pres b80 shared_arrays_and_vocab_bytes search'),('allcost','bytes tokens pres b80 shared_arrays_and_vocab_bytes search write index')]:
        v[label]=not any(better(u,v,c.split()) for u in out if v['group']==u['group'])
with open('tables/frontier.csv','w') as f:
    w=csv.DictWriter(f,out[0]);w.writeheader();w.writerows(out)
for group in ['program','BM25 format','text']:
    for k in ('quality','warm'):print(group,k,', '.join(u['key'] for u in out if u['group']==group and u[k]))

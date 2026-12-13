"""Enumerate every paired cost contrast, identical history weighting."""
from lib import rows,table,interval
from screen import HERE
A=rows(HERE/'summary.csv')
out=[]
def record(label,code,name,base,r):
    verdict='saving' if r['hi']<0 else 'larger' if r['lo']>0 else 'inconclusive'
    out.append(dict(test=label,codec=code,method=name,baseline=base,**r,verdict=verdict))
for r in A:
    if r['method']==r['baseline']: continue
    record('packet',r['codec'],r['method'],r['baseline'],{k:float(r[k]) for k in ['delta','lo','hi']})
def paired(matrix,a,b,key):
    ids=sorted(set(i for i,k in matrix if k==a))
    assert len(ids)==58
    record(key,c,a,b,interval([matrix[i,a]-matrix[i,b] for i in ids]))
for c in ['plain','z','br']:
    pk={(z['id'],z['method']):float(z['bytes']) for z in rows(HERE/'packets.csv') if z['codec']==c}
    paired(pk,'both_columns','source','additional source cost')
    paired(pk,'both_columns','joint','joint codec')
    paired(pk,'both_columns','both_split','joint codec')
    for s in ['0','1']:
        g={(z['id'],z['kind']):float(z['bytes']) for z in rows(HERE/'graphs.csv') if z['codec']==c and z['source']==s}
        for a,b in [('P','D'),('P','I'),('C','I')]:paired(g,a,b,'graph, source='+s)
table(HERE/'verdicts.csv',out)
print(len(out),'paired contrasts')

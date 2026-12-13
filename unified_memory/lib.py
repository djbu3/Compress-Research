from pathlib import Path
from collections import Counter,defaultdict
import csv,math,json,statistics,time,zlib,re,gzip
import numpy as np
from functools import lru_cache
now=time.perf_counter
def read(p):
    with (gzip.open(p,'rt') if str(p).endswith('.gz') else open(p)) as f:return json.load(f)
def rows(p):
    with open(p) as f:return list(csv.DictReader(f))
def enc(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def dump(p,x):
    data=enc(x)
    if str(p).endswith('.gz'):data=gzip.compress(data,mtime=0)
    temp=Path(str(p)+'.tmp');temp.write_bytes(data);temp.replace(p)
def table(p,x):
    x=list(x);ks=list(dict.fromkeys(k for r in x for k in r))
    with open(p,'w') as f:
        w=csv.DictWriter(f,ks,lineterminator='\n');w.writeheader();w.writerows(x)
def avg(x):
    v=[float(i) for i in x if i is not None and i!='']
    return statistics.fmean(v) if v else None
def group(a,k):
    d=defaultdict(list)
    for r in a:d[tuple(r[j] for j in k.split())].append(r)
    return d
def means(a,keys):return {k:avg(x.get(k) for x in a) for k in keys.split()}
def interval(x):
    a=np.array(x,dtype=float)
    rng=np.random.default_rng(86171)
    v=np.percentile(a[rng.integers(len(a),size=(10000,len(a)))].mean(1),[2.5,97.5])
    return dict(delta=float(a.mean()),lo=float(v[0]),hi=float(v[1]))
def reliability(p,y):
    p=np.asarray(p,dtype=float);y=np.asarray(y,dtype=int)
    assert min(p)>=0 and max(p)<=1
    bins=np.minimum((10*p).astype(int),9)
    q=np.bincount(bins,weights=p-y)
    # Mann-Whitney AUC with half ties
    idx=p.argsort(); Ys=y[idx];start=np.r_[0,np.nonzero(np.diff(p[idx]))[0]+1]
    pos=np.add.reduceat(Ys,start);neg=np.add.reduceat(1-Ys,start)
    au=float(np.dot(pos,np.cumsum(neg)-.5*neg)/(pos.sum()*neg.sum())) if 0<sum(y)<len(y) else None
    return dict(n=len(y),prevalence=float(y.mean()),forecast=float(p.mean()),brier=float(((p-y)**2).mean()),ece=float(abs(q).sum()/len(y)),auc=au)
@lru_cache(1)
def tokenizer():
    from tokenizers import Tokenizer
    return Tokenizer.from_file('../Five_Second_Memory_20261213/five_second_memory/assets/tokenizer.json')
@lru_cache(50000)
def cost(b):return len(tokenizer().encode(b.decode(),add_special_tokens=False).ids)

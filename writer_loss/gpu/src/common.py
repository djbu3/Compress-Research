from pathlib import Path
from time import perf_counter as now
import os,sys,hashlib,json,collections,csv,re,itertools,math,gzip,resource
import numpy as np
BASE=Path(os.environ.get('BASE','../locomo_retrieval'))
DEV=['26','30']; TEST=['42','43','44','47','48','49','50']
K=[1,3,5,10,20]; B=[128,256,512,1000]; CUTS=['full']+['k'+str(i) for i in K]+['b'+str(i) for i in B]
def read(p):return json.loads(Path(p).read_text())
def sha(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def emit(p,data):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);q=p.with_suffix('.tmp')
    q.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')));q.replace(p)
def table(path,rs):
    r=list(rs)
    if not r:return
    p=Path(path);p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def readcsv(p):return list(csv.DictReader(open(p)))
def group(g,key):
    out=collections.defaultdict(list)
    for r in g:out[tuple(r[k] for k in key.split())].append(r)
    return out
def norm(x):return (x-x.mean(axis=-1,keepdims=True))/(1e-7+x.std(axis=-1,keepdims=True))
def ids(n):return ['41'] if n=='pilot' else DEV if n=='dev' else TEST if n=='test' else n.split(',')
def log(*x):print(*x,'rss MiB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),flush=True)
def words(s):return re.findall('[a-z0-9]+',s.lower())
def npfile(path,**values):
    p=Path(path);p.parent.mkdir(exist_ok=True,parents=True);q=p.with_suffix('.tmp')
    with q.open('wb') as f:np.savez_compressed(f,**values)
    q.replace(p)

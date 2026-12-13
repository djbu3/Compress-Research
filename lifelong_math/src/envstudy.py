from common import *
import contextlib
ROOT=Path.cwd()
D=Path(os.environ['DISCOVERY'])
import memory,judge,spans,store
def state(h,arm):
    return read(D/'snap'/h/(arm+'.json'))
def qs(h):return read(BASE/'queries'/('conv-'+h+'.json'))
def reviewed(s):
    with contextlib.chdir(D):
        return judge.cases(s)
def endpoints(h,n):
    return state(h,n+'_all')
def rates(x):return np.round(np.array(x)*100,4)
def boot(x):
    x=np.asarray(x);rng=np.random.default_rng(971)
    draws=x[rng.integers(0,len(x),size=(20000,len(x)))].mean(1)
    return dict(mean=float(x.mean()),lo=float(np.percentile(draws,2.5)),hi=float(np.percentile(draws,97.5)),wins=int((x>1e-8).sum()),ties=int((abs(x)<1e-8).sum()),n=len(x))
def pct(x):return np.mean(x)*100 if len(x) else 0.
def dumpgz(path,rows):
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.tmp')
    with gzip.open(tmp,'wt',compresslevel=1) as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(path)
def gzrows(path):
    with gzip.open(path,'rt') as f:return list(map(json.loads,f))

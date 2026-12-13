"""Common timeline, rank dispatch and reproducibility checks. Offline use only."""
import argparse, gzip, json, os, hashlib, sys, importlib, platform, time, resource
from pathlib import Path
import numpy as np
import spans
from common import K,B,CUTS
from controls import Identity,Coverage,LexicalFeedback,LexicalGraph,validate
from navigation import Clock,Morphology
from smoketest import check
BASELINES={'bm25':Identity,'coverage':Coverage,'feedback':LexicalFeedback,'lexical_graph':LexicalGraph}
BASELINES.update(clock=Clock,morphology=Morphology)
def clock():return time.perf_counter_ns()
def ms(start):return (clock()-start)*1e-6

def digest(x):
    return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()

def dump(x):return json.dumps(x,separators=(',',':'),allow_nan=False,sort_keys=True,ensure_ascii=False)
def hashfile(f):
    with open(f,'rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()

def configs():
    files={str(p):hashfile(p) for p in sorted(Path('.').glob('*.py'))}
    files.update({p:hashfile(p) for p in ['run','timed','PLAN.md']})
    return dict(files=files,replay_hash=hashfile(Path(os.environ['WRITER_LOSS'])/'MANIFEST.sha256'),python=platform.python_version(),numpy=np.__version__,metrics=CUTS)
def options(dataset):
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--smoke',action='store_true')
    g.add_argument('--final',action='store_true')
    if dataset=='locomo':g.add_argument('--development',action='store_true')
    ap.add_argument('--resume',action='store_true')
    ap.add_argument('--policy',default='reserved',help='Module defining a Policy(records) with .rank(question,costs,scores)')
    if dataset=='musique':ap.add_argument('--size',type=int,default=2,choices=[2,8,32])
    x=ap.parse_args()
    if not x.policy.isidentifier() or not Path(x.policy+'.py').is_file():ap.error('Policy must be a transfer module')
    if x.final:
        freeze=json.loads(Path('freeze.json').read_text())
        if freeze['config']!=configs() or freeze['policy']!=x.policy:raise SystemExit("Mismatch with frozen transfer protocol")
    if x.resume and not x.final:ap.error('Only final results are resumable')
    x.cls=importlib.import_module(x.policy).Policy
    return x

def ranked(obj,question,costs,scores):
    # A caller sees an immutable snapshot of the one current question's relevance scores.
    one=np.array(scores,dtype=np.float32,copy=True)
    assert one.shape==(len(costs),) and np.isfinite(one).all()
    one.setflags(write=False)
    t=clock()
    res=obj.rank(question,costs,one)
    elapsed=ms(t)
    return validate(res,len(costs)),elapsed

def dump_row(path,x):
    with open(path,'at') as f:
        f.write(dump(x)+'\n')
        f.flush()

class Log:
    def __init__(self,name,x):
        self.path=Path('outputs')/(name+('.final' if x.final else '.smoke' if x.smoke else '.dev')+'.jsonl')
        self.path.parent.mkdir(exist_ok=True)
        self.previous=[]
        self.start=clock()
        if x.resume:
            if not self.path.exists():raise SystemExit('No prior run')
            self.previous=[json.loads(r) for r in self.path.read_text().splitlines()]
        elif x.final:
            with self.path.open('x'):pass
        else:
            self.path.write_text('')
    def save(self,r):
        dump_row(self.path,r)
        self.previous.append(r)
    def finish(self):
        print(self.path,'entries',len(self.previous),'elapsed_ms',round(ms(self.start),2),'peak_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--freeze',required=True)
    x=ap.parse_args()
    assert Path(x.freeze+'.py').is_file()
    assert Path('plan.sha256').read_text().split()[0]==hashfile('PLAN.md')
    with open('freeze.json','x') as f:f.write(dump(dict(policy=x.freeze,config=configs()))+'\n')
    print('Frozen',hashfile('freeze.json'))

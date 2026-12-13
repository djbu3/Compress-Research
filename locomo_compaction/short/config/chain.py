import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import time,sys,json,argparse,threading,collections
from concurrent.futures import ThreadPoolExecutor,Future
from pathlib import Path
from common import sha,count,infer,dump
from construct import update
lock=threading.Lock()
jobs={}
def backend(salt):
    def run(prompt,limit,kind):
        key=(salt,sha(prompt),limit,kind)
        with lock:
            hit=key in jobs;f=jobs.setdefault(key,Future())
        if not hit:f.set_result(infer(prompt,limit,kind))
        return dict(f.result(),shared=hit)
    return run
def chain(folder,c,a,tr,horizon=None):
    path=Path(folder)/c/(a+'_'+tr)
    prev=''
    sessions=json.loads(Path('inputs',c+'.json').read_text())[:horizon]
    for session in sessions:
        k=session['session'];p=path/f'{k:03}.json'
        if p.exists():
            log=json.loads(p.read_text());assert log['previous_hash']==sha(prev)
        else:
            s=time.time()
            log=update(a,tr,prev,session,backend((c,k,sha(prev))))
            log.update(started=s,ended=time.time(),conv=c)
            dump(p,log)
            print(c,a,tr,k,log['tokens'],round(log['seconds'],2),len(log['calls']),log['errors'],log.get('lossy'),flush=True)
            if any(r['error'] and ('ConnectionError' in r['error'] or 'Timeout' in r['error']) for r in log['calls']):
                raise RuntimeError('transport failure, check saved error')
        prev=log['memory']
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder');ap.add_argument('cohort')
    ap.add_argument('--arms',default='B1,B2,JS,C2');ap.add_argument('--tracks',default='B,F')
    ap.add_argument('--workers',type=int,default=32);ap.add_argument('--horizon',type=int)
    args=ap.parse_args()
    split=json.load(open('split_manifest.json'))
    if args.cohort=='eval': assert Path('frozen_evaluation_manifest.json').is_file()
    cs=split.get(args.cohort,args.cohort.split(','))
    start=time.time()
    with ThreadPoolExecutor(args.workers) as pool:
        runs=[pool.submit(chain,args.folder,c,a,tr,args.horizon) for c in cs for a in args.arms.split(',') for tr in args.tracks.split(',')]
        for j in runs:j.result()
    info=dict(start=start,seconds=time.time()-start,argv=sys.argv,unique_calls=len(jobs))
    with open('wall.jsonl','a') as f:f.write(json.dumps(info)+'\n')
    print(info)

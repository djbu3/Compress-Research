"""Merge the five sources of development contrasts. Preserve units and distinguish shared jobs."""
import json,csv,statistics
from pathlib import Path
from collections import Counter
def lines(f):return list(map(json.loads,Path(f).read_text().splitlines()))
out=[]
def add(key,method,base,hyp,seed,metric,target,x,y,units,runtime,basis,peak,conclusion,nxt):
    out.append(dict(id=key,hypothesis=hyp,method=method,reference=base,seeds=seed,metric=metric,target=target,score=x,baseline=y,delta=float(x)-float(y),unit=units,seconds=runtime,scope=basis,rss_KiB=peak,conclusion=conclusion,next=nxt))
for a in lines('logs/dev.jsonl'):
    k=a['prediction'].rstrip('-')
    assert k in 'multi one b80 b48 b128 b256 open time frac k5 k3'.split()
    add(a['id'],a['method'],a['baseline'],a['hypothesis'],'2000-2003'+(' / train 810' if a['id'].startswith('posterior') else ''),k,('-' if a['prediction'].endswith('-') else '+')+'2 pp',a['score']*100,a['base']*100,'%',a['runtime_s'],'warm candidate, reference cached',a['peak_KiB'],a['conclusion'],a['next'])
for a in lines('neural/ledger.jsonl'):
    add(a['id'],a['method'],a['baseline'],a['hypothesis'],'2000-2003 / train '+str(a['seed']),a['metric'],str(a['expected_pp'])+' pp',a['score']*100,a['baseline_score']*100,'%',a['runtime_s'],'candidate command, reference cached',a['peak_kib'],a['conclusion'],a['next'])
for a in csv.DictReader(open('packing/dev.csv')):
    k=a['metric'];u=k in ('bytes','tokens','utf8');v=1 if u else 100
    add(a['id'],a['method'],a['ref'],a['hypothesis'],a['stage_seeds'],k,a['target']+(' % relative' if u else ' pp'),v*float(a['observed']),v*float(a['refs']),k if u else '%',float(a['wall_s']),'command, see packing logs for sharing',a['peak_KiB'],a['conclusion'],a['next'])
for a in json.loads(Path('order/dev.json').read_text()):
    add(a['id'],a['method'],a['baseline'],a['hypothesis'],'2000-2003 / train 810',a['field'],a['target']+' see order/LOCK',a['score'],a['base'],'records' if a['id']=='O08' else '%',a['shared_s'],'all 14 in one shared job',a['peak'],'supported' if a['passes'] else 'missed',a['next'])
assert len(out)==len(set(a['id'] for a in out))==121
with open('LEDGER.csv','w') as f:
    w=csv.DictWriter(f,out[0]);w.writeheader();w.writerows(out)
for k in set(a['scope'] for a in out):
    v=[a for a in out if a['scope']==k];x=[a['seconds'] for a in v]
    print(k,len(v),statistics.median(x),max(x),sum(t<=5 for t in x),Counter(a['conclusion'] for a in v))
for stage in ['dev','rep']:
    j=[a['wall'] for a in lines('logs/jobs.jsonl') if a['stage']==stage]
    print(stage,len(j),statistics.median(j),max(j))

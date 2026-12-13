"""Aggregate the completed private replication files. No graph or retrieval imports."""
from pathlib import Path
import csv, statistics as stats, json, gzip

root = Path(__file__).parent
metrics = ('b48','b80','b128','b256','k1','k3','k5','k10','k20','full','frac',
           'one','multi','time','open','plain','paraphrase','oracle','spent','floor',
           'tokens','bytes','utf8','index_ms','search_ms','update_ms','reload_ms')
def summarize(job):
    pairs=[]
    for part in range(3):
        data = json.loads(gzip.decompress((root / f'rep{part}' / (job+'.gz')).read_bytes()))
        pairs.extend(zip(data['ref'], data['method'], strict=True))
    assert len({a['seed'] for a,b in pairs if a['seed']==b['seed']})==len(pairs)==12
    for k in metrics:
        baseline, method = zip(*[(a[k], b[k]) for a,b in pairs])
        d=[b-a for a,b in zip(baseline,method)]
        se=stats.stdev(d)/len(d)**.5
        yield dict(id=job,metric=k,ref=stats.mean(baseline),method=stats.mean(method),
                   difference=stats.mean(d),paired_se=se,z=stats.mean(d)/se if se else 'constant',
                   up=sum(v>0 for v in d),down=sum(v<0 for v in d),n=len(d))
if __name__=='__main__':
    rows=[row for job in ['P12','P14'] for row in summarize(job)]
    with (root/'replication.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

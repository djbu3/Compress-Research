"""Cost and paired controls for the added experiment. Scores are read offline."""
import json,csv,statistics,gzip,random
from collections import defaultdict, Counter
from score import table,quant
from ce_policies import ARMS,edge_list,base
from ce_apply import outdir


def costs():
    total_tokens=0
    count=0
    clipped=[]
    with gzip.open(base/'lme_results.jsonl.gz','rt') as stream,(base/'candidates.jsonl').open() as src:
        for d in map(json.loads,src):
            r=json.loads(next(stream))
            total_tokens+=sum(r['length'])
            count+=len(r['length'])
            for i,length in enumerate(r['length']):
                if length==512:
                    if i<96:
                        affected=[m for m in ARMS if m not in ['BM25'] and not m.startswith('Pair')
                                  and i<int(m.lstrip('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'))]
                        loc=[d['one'][i]]
                    else:
                        loc=list(edge_list(d)[i-96])
                        affected=[m for m in ARMS if m.startswith('Pair') and i-96<int(m[4:])]
                        for m in ('Lift10','Lift32','Max32'):
                            if any(loc in gs for gs in d['incident'][:int(m[-2:])]):affected.append(m)
                    clipped.append(dict(case=d['case'],indices=loc,arms=affected))
        stats=json.loads(next(stream))['stats']
        assert total_tokens==stats['tokens'] and count==stats['n']
    print('At 512 CE tokens',clipped)
    data=defaultdict(list)
    with (outdir/'traces.jsonl').open() as fp:
        for row in map(json.loads,fp):
            assert set(row['methods'])==set(ARMS)
            for m,r in row['methods'].items():
                n=r['ce_calls']
                size=r['ce_tokens']
                assert 0<=size<=512*n
                if m.endswith('10'):assert n<=30
                elif m in ('Max32','Lift32'):assert n<=96
                elif m=='BM25':assert n==0
                else:assert n==int(m[-2:])
                assert all(cost<=int(p[1:]) for p,(_,cost) in r['points'].items() if p.startswith('t'))
                data[m].append((n,size))
    out=[]
    for m in ARMS:
        assert len(data[m])==488
        c,t=zip(*data[m])
        out.append(dict(method=m,n=len(c),mean_calls=statistics.fmean(c),max_calls=max(c),total_calls=sum(c),
                        mean_ce_tokens=statistics.fmean(t),p95_ce_tokens=quant(t,.95),total_ce_tokens=sum(t)))
    table(outdir/'ce_costs.csv',out)


def paired():
    groups=defaultdict(dict)
    with (outdir/'per_query.csv').open() as fp:
        for r in csv.DictReader(fp):
            groups[r['method'],r['budget']][int(r['case'])]=r
    out=[]
    for test,controls in [('Lift10',['Single10','Single30','Pair30']),
                          ('Lift32',['Single32','Single96','Pair32','Pair96','Max32'])]:
        for p in ('k5','t256','t1000'):
            main=groups[test,p]
            for control in controls:
                ref=groups[control,p]
                assert main.keys()==ref.keys() and len(main)==459
                for stat in ('all','partial','marked_all'):
                    d=[float(main[i][stat])-float(ref[i][stat]) for i in sorted(main)]
                    rng=random.Random(17)
                    draws=[statistics.fmean(rng.choices(d,k=len(d))) for _ in range(2000)]
                    out.append(dict(test=test,control=control,budget=p,metric=stat,n=len(d),delta=statistics.fmean(d),
                                    wins=sum(x>0 for x in d),losses=sum(x<0 for x in d),
                                    lower=quant(draws,.025),upper=quant(draws,.975)))
    table(outdir/'ce_paired.csv',out)
    print('Paired rows',len(out))


if __name__=='__main__':costs();paired()

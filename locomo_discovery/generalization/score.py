"""Offline evidence scorer, reading positions, timing and labels only."""
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import random
import statistics
from datetime import datetime
from math import ceil
from projection import ROOT, writejson

def date(text):
    return datetime.strptime(text,'%Y/%m/%d (%a) %H:%M')


def mean(x):
    return statistics.fmean(x) if x else None


def quant(x, frac):
    return sorted(x)[max(0,ceil(frac*len(x))-1)] if x else None


def metrics(loc, n, targets, marks):
    present=Counter((s,t) for s,t,_,_ in loc[:n])
    turns={(s,t) for s,t,_,parts in loc[:n] if present[s,t]==parts}
    sessions={s for s,_ in present}
    return dict(all=int(targets<=sessions),partial=len(targets & sessions)/len(targets),
                any=int(bool(targets & sessions)),marked_all=int(marks<=turns),
                marked_partial=len(marks & turns)/len(marks),
                joint=int(targets<=sessions and marks<=turns),empty=int(n==0))


def table(path,rows):
    with path.open('w') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})


def summary(split, suffix=''):
    folder=ROOT/'runs'/(split+suffix)
    gold={r['case']:r for r in map(json.loads,(ROOT/'offline'/f'{split}.jsonl').open())}
    cells=defaultdict(list)
    costs=defaultdict(list)
    strata=defaultdict(list)
    age=defaultdict(list)
    data=[]
    samples=[]
    seen=set()
    dimensions='all partial any marked_all marked_partial joint empty n tokens'.split()
    with (folder/'traces.jsonl').open() as f:
        for line in f:
            row=json.loads(line)
            case=row['case']
            key=(row['policy'],case)
            assert key not in seen
            seen.add(key)
            r=gold[case]
            targets=set(r['targets'])
            marked=set(map(tuple,r['marked']))
            for method,retrieval in row['methods'].items():
                times={k:retrieval[k] for k in ('index_s','rank_s','serialize_s')}
                times.update({k:row[k] for k in ('load_s','make_s','records','bytes')})
                costs[row['policy'],method].append(times)
                if r['abstain']:continue
                assert marked and targets
                oldest=max(r['sessions']-1-s for s in targets)
                cohort='0-9' if oldest<10 else ('10-24' if oldest<25 else '25+')
                future=any(date(d)>date(r['question_date']) for d in r['target_dates'])
                complete_marks={s for s,t in marked}==targets
                for point,(n,tokens) in retrieval['points'].items():
                    if point.startswith('t'): assert tokens<=int(point[1:])
                    ev=metrics(retrieval['loc'],n,targets,marked)
                    entry=dict(case=case,policy=row['policy'],method=method,budget=point,
                               n=n,tokens=tokens,oldest=oldest,category=r['category'],gold=len(targets),
                               future=int(future),marks_complete=int(complete_marks),**ev)
                    cells[row['policy'],method,point].append(entry)
                    data.append(entry)
                    if point in ('t256','t1000','k5'):
                        for typ,val in [('oldest',cohort),('category',r['category']),('sessions','1' if len(targets)==1 else '2+'),
                                        ('time','future' if future else 'ordered'),('marks','complete' if complete_marks else 'gap')]:
                            strata[row['policy'],method,point,typ,val].append(entry)
                        hit={s for s,_,_,_ in retrieval['loc'][:n]}
                        for s in targets:
                            lag=r['sessions']-1-s
                            bucket='0-9' if lag<10 else ('10-24' if lag<25 else '25+')
                            age[row['policy'],method,point,bucket].append(int(s in hit))
    policies={p for p,_ in seen}
    assert seen=={(p,i) for p in policies for i in gold}
    summary=[]
    for (policy,m,p),items in sorted(cells.items()):
        assert len(items)==sum(not r['abstain'] for r in gold.values())
        summary.append(dict(policy=policy,method=m,budget=p,queries=len(items),
                            **{k:mean([v[k] for v in items]) for k in dimensions}))
        if p in ('t256','k5','t1000'):
            print(policy,m,p,*(round(summary[-1][k],4) for k in ('all','partial','marked_all','empty','tokens')))
    table(folder/'per_query.csv',data)
    table(folder/'summary.csv',summary)
    table(folder/'strata.csv',[dict(policy=pol,method=m,budget=p,kind=typ,level=val,queries=len(items),
                                       **{k:mean([v[k] for v in items]) for k in dimensions})
                                  for (pol,m,p,typ,val),items in sorted(strata.items())])
    table(folder/'age.csv',[dict(policy=pol,method=m,budget=p,lag=b,targets=len(items),recall=mean(items))
                              for (pol,m,p,b),items in sorted(age.items())])
    duration=[]
    for (pol,m),items in sorted(costs.items()):
        out=dict(policy=pol,method=m,count=len(items))
        for k in items[0]:
            vals=[v[k] for v in items]
            out[k+'_mean']=mean(vals)
            out[k+'_p95']=quant(vals,.95)
        duration.append(out)
    table(folder/'costs.csv',duration)
    if split=='test':
        pairs=[]
        for (pol,m,p),items in sorted(cells.items()):
            if m=='BM25':continue
            base={d['case']:d for d in cells[pol,'BM25',p]}
            for score in ('all','partial','marked_all'):
                diffs=[z[score]-base[z['case']][score] for z in items]
                res=dict(policy=pol,method=m,budget=p,metric=score,n=len(diffs),
                         delta=mean(diffs),wins=sum(z>0 for z in diffs),losses=sum(z<0 for z in diffs),
                         lower=None,upper=None)
                if p in ('t256','k5','t1000'):
                    rng=random.Random(17)
                    draws=[mean(rng.choices(diffs,k=len(diffs))) for _ in range(2000)]
                    res['lower']=quant(draws,.025)
                    res['upper']=quant(draws,.975)
                pairs.append(res)
        table(folder/'paired.csv',pairs)
    print('elapsed and counts in',folder)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('split',choices=['dev','test'])
    p.add_argument('--suffix',default='')
    a=p.parse_args()
    summary(a.split,a.suffix)

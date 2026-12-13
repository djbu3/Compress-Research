"""Supplementary paired diagnostics. Each specified pair uses the same eligible questions."""
import collections
import csv
import statistics
from pathlib import Path
from random import Random
from retriever import CONTROLS,POLICIES
from projection import ROOT
from score import quant,table

folder=ROOT/'runs'/'test'
data=collections.defaultdict(dict)
with (folder/'per_query.csv').open() as f:
    for r in csv.DictReader(f):
        if r['budget'] in ('t256','k5','t1000'):
            data[r['policy'],r['method'],r['budget']][int(r['case'])]=r
pairs=[(p1,m1,p2,m2) for p1 in POLICIES for p2 in [p1]
       for m1 in ('Spread','Forward') for m2 in ('Prior','Window')]
pairs+=[('chunk96',m,'turn',m) for m in CONTROLS]
pairs+=[('turn','Prior','turn','Window'),('chunk96','Prior','chunk96','Window')]
rows=[]
for p1,m1,p2,m2 in pairs:
    for budget in ('t256','k5','t1000'):
        src=data[p1,m1,budget]
        ref=data[p2,m2,budget]
        assert src.keys()==ref.keys() and len(src)==459
        for metric in ('all','marked_all'):
            diffs=[int(src[i][metric])-int(ref[i][metric]) for i in sorted(src)]
            rng=Random(17)
            draws=[statistics.fmean(rng.choices(diffs,k=len(diffs))) for _ in range(2000)]
            rows.append(dict(policy=p1,method=m1,base_policy=p2,base_method=m2,budget=budget,
                             metric=metric,n=len(diffs),wins=diffs.count(1),losses=diffs.count(-1),
                             delta=statistics.fmean(diffs),lower=quant(draws,.025),upper=quant(draws,.975)))
table(folder/'secondary_pairs.csv',rows)
print(len(rows),'paired comparisons')

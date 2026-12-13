"""Verify cached pair tail is long enough to cover the diversity-first pass."""
import gzip,json
from ce_policies import base
from endpoints import out,ordered

report=[]
with (base/'candidates.jsonl').open() as src,gzip.open(base/'lme_results.jsonl.gz','rt') as scores,(out/'traces.jsonl').open() as tr:
    for d,t in zip(map(json.loads,src),map(json.loads,tr),strict=True):
        gs=ordered(d,json.loads(next(scores)))
        first={}
        for group in gs:
            s=d['cells'][str(group[0])][1][0]
            first.setdefault(s,group)
        first_ids=[i for g in first.values() for i in g]
        assert d['case']==t['case']
        selected=t['methods']['OnePerSession']['ranked']
        assert selected==first_ids[:len(selected)]
        report.append(len(first_ids))
assert len(report)==488
print('All first-pass prefixes including overflow match, minimum distinct first-pass records',min(report))

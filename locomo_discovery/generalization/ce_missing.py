"""Find pair candidates whose higher singleton cannot be determined from cached BM25 ranks."""
import gzip,json
from collections import Counter
from ce_policies import base,edge_list
from projection import writejson
counts=Counter()
missing={}
with (base/'candidates.jsonl').open() as f,gzip.open(base/'lme_results.jsonl.gz','rt') as sc:
    for d in map(json.loads,f):
        scores=json.loads(next(sc))['logits']
        pairs=[tuple(g) for g in d['pair']]
        score={p:v for p,v in zip(edge_list(d),scores[96:])}
        order=sorted(pairs[:32],key=lambda g:(-score[g],g))+pairs[32:]
        singles={i:j for j,i in enumerate(d['one'])}
        seen=set()
        for j,g in enumerate(order):
            if len(g)==2 and not set(g)&set(singles):
                counts['not_cached']+=1
                if len(seen)<=20:
                    counts['top20']+=1
                    missing.setdefault(d['case'],[]).append(g)
                if len(seen)<=5:counts['top5']+=1
                if len(seen)<=2:counts['top2']+=1
            else:seen.add(min(g,key=lambda i:singles.get(i,999)))
print(counts,len(missing),'affected histories')
writejson(base/'unknown_order.json',missing)

"""Frozen cross-encoder ranking and exact input accounting without labels."""
from dataclasses import dataclass
from pathlib import Path
from math import isfinite
import gzip,json
from projection import ROOT,put
from ce_prepare import base

ARMS=('BM25','Single10','Single30','Single32','Single96','Pair30','Pair32','Pair96','Lift10','Lift32','Max32')
AUDIT=('BM25','Single32','Single96','Pair32','Pair96','Lift10','Lift32')


def edge_list(d):
    return list(dict.fromkeys(tuple(g) for g in (d['pair']+[g for gs in d['incident'] for g in gs])))


def packet(d):
    groups=edge_list(d)
    ids=sorted(set(d['one'])|{i for g in groups for i in g})
    lookup={i:k for k,i in enumerate(ids)}
    return dict(q=d['q'],text=[d['cells'][str(i)][0] for i in ids],
                one=[lookup[i] for i in d['one']],pair=[[lookup[i] for i in g] for g in groups])


def export():
    n=0
    with (base/'candidates.jsonl').open() as fp, gzip.open(base/'lme_inputs.jsonl.gz','xt',
              encoding='utf-8',compresslevel=2) as out:
        for d in map(json.loads,fp):
            assert d['case']==12+n
            p=packet(d)
            assert len(p['one'])==96 and 96<=len(p['pair'])<=160
            put(out,p)
            n+=1
    assert n==488
    print(n,'shortlist packets')


def promotion(kind,p,v):
    if kind=='Max':return v
    assert kind=='Lift'
    return v-1.5-min(4.,max(0.,p-v))


def dedup(sequence):
    return list(dict.fromkeys(sequence))


def ranking(d,arm,ce):
    doc=d['one']
    pairs=[tuple(g) for g in d['pair']]
    scored=edge_list(d)
    lengths=ce['length']
    logits=ce['logits']
    assert len(logits)==len(lengths)==len(doc)+len(scored)
    assert all(isfinite(s) and abs(s)<1000 for s in logits)
    pidx={g:j+len(doc) for j,g in enumerate(scored)}
    use=set()
    if arm=='BM25':order=doc.copy()
    elif arm.startswith('Pair'):
        n=int(arm[4:])
        use.update(pidx[g] for g in pairs[:n])
        ranked=sorted(pairs[:n],key=lambda g:(-logits[pidx[g]],g))
        order=dedup(i for g in ranked+pairs[n:] for i in g)
    else:
        kind=arm.rstrip('0123456789')
        n=int(arm[len(kind):])
        assert kind in ('Single','Lift','Max')
        scores={i:logits[j] for j,i in enumerate(doc[:n])}
        use.update(range(n))
        if kind!='Single':
            for j,i in enumerate(doc[:n]):
                for left,right in d['incident'][j]:
                    idx=pidx[left,right]
                    use.add(idx)
                    assert i in (left,right)
                    other=right if i==left else left
                    proposal=promotion(kind,logits[j],logits[idx])
                    scores[other]=max(scores.get(other,-1e4),proposal)
        order=dedup(sorted(scores,key=lambda i:(-scores[i],i))+doc)
    assert len(order)>=len(doc)
    return order,len(use),sum(lengths[i] for i in use)


if __name__=='__main__':export()

"""Exploratory emitter ablation at fixed cached Pair32 scores."""
import csv
import json
import gzip
import time
import random
import statistics
from collections import defaultdict
from tokenizers import Tokenizer
from ce_policies import base,edge_list,dedup
from ce_apply import PrefixCache,outdir as original
from endpoint_recover import out
from projection import ROOT, TOKENIZER,TOKENIZER_SHA,verify,put
from retriever import Record,prefix_trace
from score import metrics,quant,table

arms=('Both','First','Second','HigherBM25','OnePerSession')


def ordered(d,scores):
    gs=[tuple(g) for g in d['pair']]
    candidates=edge_list(d)
    assert candidates[:96]==gs and len(gs)==96 and len(set(gs))==96
    score={g:v for g,v in zip(candidates,scores['logits'][96:],strict=True)}
    return sorted(gs[:32],key=lambda g:(-score[g],g))+gs[32:]


def emit(groups,method,session,lex):
    if method=='OnePerSession':
        seen=set()
        chosen=[]
        skipped=[]
        for g in groups:
            s=session[g[0]]
            assert all(session[i]==s for i in g)
            (skipped if s in seen else chosen).append(g)
            seen.add(s)
        groups=chosen+skipped
    order=[]
    for g in groups:
        if method=='First':order.append(g[0])
        elif method=='Second':order.append(g[-1])
        elif method=='HigherBM25':
            if len(g)>1 and all(i not in lex for i in g):
                # Never infer a winner for an uncached, unused tail. The caller must
                # demonstrate that every requested cutoff and overflow is covered.
                break
            order.append(min(g,key=lambda i:(lex.get(i,10**9),i)))
        elif method in ('Both','OnePerSession'):order.extend(g)
        else:raise ValueError(method)
    return dedup(order)


def self_test():
    gs=[(3,4),(2,3),(0,),(1,2),(5,6)]
    sessions={0:0,1:1,2:1,3:1,4:1,5:2,6:2}
    ranks={k:v for v,k in enumerate([3,1,2,5])}
    assert emit(gs,'Both',sessions,ranks)==[3,4,2,0,1,5,6]
    assert emit(gs,'First',sessions,ranks)==[3,2,0,1,5]
    assert emit(gs,'Second',sessions,ranks)==[4,3,0,2,6]
    assert emit(gs,'HigherBM25',sessions,ranks)==[3,0,1,5]
    assert emit(gs,'OnePerSession',sessions,ranks)==[3,4,0,5,6,2,1]
    assert emit([(1,2)],'HigherBM25',sessions,{1:4,2:4})==[1]


def generate():
    self_test()
    print('Emitter checks passed',flush=True)
    verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER))
    supplement=json.loads((out/'supplement.json').read_text())
    max_n=0
    checks=0
    start=time.perf_counter()
    with (base/'candidates.jsonl').open() as src, gzip.open(base/'lme_results.jsonl.gz','rt') as cache, (original/'traces.jsonl').open() as old, (out/'traces.jsonl').open('x') as fp:
        for j,(d,ref) in enumerate(zip(map(json.loads,src),map(json.loads,old),strict=True),1):
            i=d['case']
            assert i==ref['case']==j+11
            scored=json.loads(next(cache))
            gs=ordered(d,scored)
            cells={int(k):Record(*loc,'',s) for k,(s,loc) in d['cells'].items()}
            session={k:r.s for k,r in cells.items()}
            lex={k:v for v,k in enumerate(d['one']+supplement.get(str(i),[]))}
            tok_cache=PrefixCache(tok)
            result={}
            for m in arms:
                order=emit(gs,m,session,lex)
                assert len(order)==len(set(order)) and len(order)>20,(i,m,len(order))
                ranked=[cells[k] for k in order]
                r=prefix_trace(ranked,list(range(len(order))),tok_cache)
                r['ranked']=[order[z] for z in r['ranked']]
                n=max(v[0] for v in r['points'].values())
                assert n<len(order) and n+1==len(r['ranked']),(i,m,n,len(order))
                max_n=max(max_n,n)
                if m=='Both':
                    prev=ref['methods']['Pair32']
                    assert prev['ranked']==r['ranked'] and prev['points']==r['points']
                    assert prev['t256_sha']==r['t256_sha'] and prev['loc']==list(map(list,r['loc']))
                    checks+=1
                for p,(n,cost) in r['points'].items():
                    if p[0]=='k':assert n==int(p[1:])
                    if p[0]=='t':
                        assert cost<=int(p[1:])
                        assert len(tok_cache.encode(''.join(cells[k].text for k in order[:n+1])).ids)>int(p[1:])
                result[m]=r
            put(fp,dict(case=i,methods=result))
            if j%100==0:print(j,'cases',round(time.perf_counter()-start,2),'s',flush=True)
        stats=json.loads(next(cache))['stats']
        verify(base/'lme_inputs.jsonl.gz',stats['input_sha'])
        assert not cache.read().strip()
        assert checks==488
    print('All Pair32 baselines reproduced',checks,'max kept records',max_n,flush=True)


def score():
    with (ROOT/'offline'/'test.jsonl').open() as f:
        labels={r['case']:r for r in map(json.loads,f) if not r['abstain']}
    cells=defaultdict(list)
    data=[]
    with (out/'traces.jsonl').open() as f:
        for row in map(json.loads,f):
            i=row['case']
            if i not in labels:continue
            targets=set(labels[i]['targets'])
            marks=set(map(tuple,labels[i]['marked']))
            for m,r in row['methods'].items():
                for point,(n,tokens) in r['points'].items():
                    ev=metrics(r['loc'],n,targets,marks)
                    sessions={loc[0] for loc in r['loc'][:n]}
                    item=dict(case=i,method=m,budget=point,gold=len(targets),distinct=len(sessions),n=n,tokens=tokens,**ev)
                    data.append(item)
                    for z in ('all','one' if len(targets)==1 else 'multi'):
                        cells[m,point,z].append(item)
    assert len(data)==len(arms)*9*459
    table(out/'per_query.csv',data)
    sm=[]
    differences=[]
    for (m,p,z),items in sorted(cells.items()):
        assert len(items)=={'all':459,'one':165,'multi':294}[z]
        metrics_out=['all','partial','any','marked_all','marked_partial','joint','distinct','n','tokens','empty']
        sm.append(dict(method=m,budget=p,targets=z,queries=len(items),**{k:statistics.fmean(r[k] for r in items) for k in metrics_out}))
        if m=='Both' or p!='t256':continue
        ref={v['case']:v for v in cells['Both',p,z]}
        for metric in ['all','marked_all','distinct']:
            d=[r[metric]-ref[r['case']][metric] for r in items]
            rng=random.Random(17)
            draws=[statistics.fmean(rng.choices(d,k=len(d))) for j in range(2000)]
            differences.append(dict(method=m,budget=p,targets=z,metric=metric,n=len(items),delta=statistics.fmean(d),
                                    wins=sum(v>0 for v in d),losses=sum(v<0 for v in d),
                                    lower=quant(draws,.025),upper=quant(draws,.975)))
    table(out/'summary.csv',sm)
    table(out/'paired.csv',differences)
    print('Scored',len(data),'query outcomes',flush=True)


if __name__=='__main__':
    generate()
    score()

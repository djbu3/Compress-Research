"""Recompute lexical shortlists from question-independent chunk96 indexes, no labels."""
from pathlib import Path
import json
from tokenizers import Tokenizer
import time
from projection import ROOT,SOURCE,SOURCE_SHA,TOKENIZER,TOKENIZER_SHA,verify,spans,read_case,put
from retriever import records,Corpus
base=ROOT/'ce_transfer'


def indices(scores,n=96):
    return sorted(range(len(scores)),key=scores.__getitem__,reverse=True)[:n]


def adjacent(rows,anchor):
    for i in (anchor-1,anchor+1):
        if 0<=i<len(rows) and rows[i].s==rows[anchor].s:
            yield tuple(sorted((anchor,i)))


def make(history,q,tok):
    start=time.perf_counter()
    rows=list(records(history,'chunk96',tok))
    make_s=time.perf_counter()-start
    db=Corpus(rows)
    start=time.perf_counter()
    one=indices(db.single.score(q))
    one_s=time.perf_counter()-start
    start=time.perf_counter()
    pair=[db.window.groups[i] for i in indices(db.window.score(q))]
    pair_s=time.perf_counter()-start
    incident=[list(adjacent(rows,i)) for i in one[:32]]
    needed=set(one)
    for g in pair:needed.update(g)
    for gs in incident:
        for g in gs:needed.update(g)
    return dict(q=q,one=one,pair=pair,incident=incident,
                cells={i:[rows[i].text,rows[i].loc] for i in sorted(needed)},
                make_s=make_s,single_index_s=db.single_time,pair_index_s=db.window_time,
                single_rank_s=one_s,pair_rank_s=pair_s)


def prepare():
    verify(SOURCE,SOURCE_SHA)
    verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER))
    start=time.perf_counter()
    path=base/'candidates.jsonl'
    n=0
    with SOURCE.open('rb') as stream,path.open('x') as out:
        for span in spans('test'):
            history,q=read_case(stream,span)
            candidate=make(history,q,tok)
            put(out,dict(case=span['case'],**candidate))
            n+=1
            if n%25==0:print(n,round(time.perf_counter()-start,2),flush=True)
    assert n==488
    print('done',n,time.perf_counter()-start,flush=True)


if __name__=='__main__':prepare()

"""Score application to unlabelled deployed shortlists, with orthogonal exact Qwen budgeting."""
import json,gzip,hashlib,sys,time
from types import SimpleNamespace
from tokenizers import Tokenizer
from projection import ROOT,TOKENIZER,TOKENIZER_SHA,verify,put,writejson
from retriever import prefix_trace,Record
from ce_policies import ARMS,base,ranking

outdir=ROOT/'runs'/'test_ce'
clock=time.perf_counter


class PrefixCache:
    def __init__(self,tok):
        self.tok=tok
        self.cache={}
    def encode(self,text,add_special_tokens=False):
        if text not in self.cache:
            n=len(self.tok.encode(text,add_special_tokens=False).ids)
            self.cache[text]=SimpleNamespace(ids=range(n))
        return self.cache[text]


def results():
    with gzip.open(base/'lme_results.jsonl.gz','rt') as f:
        for i in range(488):yield json.loads(next(f))
        stats=json.loads(next(f))['stats']
        assert not f.read().strip()
        assert stats['cases']==488
        verify(base/'lme_inputs.jsonl.gz',stats['input_sha'])
        verify(ROOT/'lme.py',stats['script'])
        writejson(base/'gpu.json',stats)


def traces():
    with (ROOT/'runs/test/traces.jsonl').open() as f:
        yield from (r for r in map(json.loads,f) if r['policy']=='chunk96')


def apply():
    verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER))
    outdir.mkdir(exist_ok=True)
    st=clock()
    with (base/'candidates.jsonl').open() as inp, (outdir/'traces.jsonl').open('x') as out:
        for n,(d,ce,old) in enumerate(zip(map(json.loads,inp),results(),traces(),strict=True),1):
            assert d['case']==old['case']==n+11
            manifest={k:old[k] for k in ('case','policy','bytes','load_s','records')}
            manifest.update(make_s=d['make_s'],methods={})
            cells={int(i):Record(*loc,'',body) for i,(body,loc) in d['cells'].items()}
            cache=PrefixCache(tok)
            for m in ARMS:
                unit='pair' if m.startswith('Pair') else 'single'
                t=clock()
                order,calls,bert=ranking(d,m,ce)
                rank=d[unit+'_rank_s']+clock()-t
                t=clock()
                rows=[cells[i] for i in order]
                result=prefix_trace(rows,list(range(len(order))),cache)
                result['ranked']=[order[j] for j in result['ranked']]
                assert len(result['ranked'])<len(order)
                assert calls<=96
                if m=='BM25':
                    for k in ('points','ranked','t256_sha'):
                        assert old['methods'][m][k]==result[k],(k,d['case'])
                    assert old['methods'][m]['loc']==list(map(list,result['loc']))
                result.update(index_s=d[unit+'_index_s'],rank_s=rank,serialize_s=clock()-t,
                              ce_calls=calls,ce_tokens=bert)
                manifest['methods'][m]=result
            put(out,manifest)
            if n%50==0:print(n,round(clock()-st,2),flush=True)
        print(n,round(clock()-st,2),flush=True)


if __name__=='__main__':apply()

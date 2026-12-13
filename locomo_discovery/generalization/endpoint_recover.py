"""Rebuild only missing lexical information. No neural model or scoring labels."""
import json
from tokenizers import Tokenizer
from ce_policies import base
from ce_prepare import make
from projection import ROOT,sha,SOURCE,TOKENIZER,SOURCE_SHA,TOKENIZER_SHA,verify,spans,read_case,writejson
from retriever import records,Corpus

out=ROOT/'runs'/'endpoints'
out.mkdir(exist_ok=True)


def run():
    verify(SOURCE,SOURCE_SHA)
    verify(TOKENIZER,TOKENIZER_SHA)
    ix={s['case']:s for s in spans('test')}
    need=set(map(int,json.loads((base/'unknown_order.json').read_text())))
    tok=Tokenizer.from_file(str(TOKENIZER))
    extra={}
    with (base/'candidates.jsonl').open() as f,SOURCE.open('rb') as stream:
        for row in map(json.loads,f):
            i=row['case']
            if i not in need:continue
            h,q=read_case(stream,ix[i])
            assert q==row['q']
            rows=list(records(h,'chunk96',tok))
            db=Corpus(rows)
            singles=db.single.score(q)
            ranked=sorted(range(len(singles)),key=lambda k:(-singles[k],k))
            assert ranked[:96]==row['one']
            for k,(txt,loc) in row['cells'].items():
                assert (txt,tuple(loc))==(rows[int(k)].text,rows[int(k)].loc)
            extra[i]=[j for j in ranked[96:] if str(j) in row['cells']]
            if len(extra)%10==0:print(len(extra),flush=True)
    assert set(extra)==need
    writejson(out/'supplement.json',extra)
    print('Recovered exact lexical ranks on',len(extra),'histories',flush=True)


if __name__=='__main__':run()

"""On personal Spark, read only compressed questions + shortlists and emit aligned CE scores."""
from pathlib import Path
import gzip
import hashlib
import json
import math
import sys
import time
start=time.perf_counter()
import torch
import transformers
from transformers import AutoTokenizer,AutoModelForSequenceClassification
clock=time.perf_counter
count=0
BLOCK=24
BATCH=192
MODEL_HASH='821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae'
TOK_HASH='d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_time():
    if clock()-start>258:raise TimeoutError('Stop before five-minute ceiling')


def cases(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:
        for row in map(json.loads,f):
            assert set(row)=={'q','text','one','pair'}
            assert isinstance(row['q'],str) and all(isinstance(v,str) for v in row['text'])
            assert len(row['one'])==96 and len(row['pair'])<=160
            docs=[row['text'][i] for i in row['one']]
            docs+=[''.join(row['text'][i] for i in group) for group in row['pair']]
            yield row['q'],docs


def put(f,value):
    print(json.dumps(value,separators=(',',':'),allow_nan=False),file=f)


@torch.inference_mode()
def main():
    inp=Path('lme_inputs.jsonl.gz')
    out=Path('lme_results.jsonl.gz')
    assert digest('ce/model.safetensors')==MODEL_HASH
    assert digest('ce/tokenizer.json')==TOK_HASH
    assert not out.exists()
    stats=dict(input_sha=digest(inp),weights=MODEL_HASH,tokenizer=TOK_HASH,script=digest(__file__),
               torch=torch.__version__,transformers=transformers.__version__,device=torch.cuda.get_device_name(0),
               dtype='float16',attention='sdpa',batch=BATCH,block=BLOCK,seed=17,n=0,cases=0,
               tokens=0,padded_tokens=0,max_untruncated=0,clipped=0,forward_s=0.,tokenize_s=0.,batches=0)
    torch.manual_seed(17)
    torch.set_num_threads(2)
    t=clock()
    tok=AutoTokenizer.from_pretrained('ce',local_files_only=True)
    model=AutoModelForSequenceClassification.from_pretrained('ce',local_files_only=True,dtype=torch.float16,
                                                       attn_implementation='sdpa').eval().cuda()
    torch.cuda.synchronize()
    stats['load_s']=clock()-t
    torch.cuda.reset_peak_memory_stats()
    print('ready',stats['device'],round(clock()-start,3),flush=True)
    it=iter(cases(inp))
    import itertools
    with gzip.open(out,'xt',encoding='utf-8',compresslevel=3) as f:
        while block:=list(itertools.islice(it,BLOCK)):
            check_time()
            offset=[]
            pairs=[]
            for q,docs in block:
                offset.append((len(pairs),len(docs)))
                pairs.extend((q,d) for d in docs)
            t=clock()
            qs,ds=zip(*pairs)
            encoded=tok(list(qs),list(ds),padding=False,truncation=False)
            items=[{k:v[i] for k,v in encoded.items()} for i in range(len(pairs))]
            raw_lengths=[len(x['input_ids']) for x in items]
            for j,n in enumerate(raw_lengths):
                if n>512:
                    items[j]=dict(tok(*pairs[j],truncation='only_second',max_length=512))
                    stats['clipped']+=1
            stats['max_untruncated']=max(max(raw_lengths),stats['max_untruncated'])
            lengths=[len(x['input_ids']) for x in items]
            stats['tokens']+=sum(lengths)
            stats['n']+=len(lengths)
            order=sorted(range(len(items)),key=lengths.__getitem__)
            scores=[None]*len(items)
            stats['tokenize_s']+=clock()-t
            for i in range(0,len(order),BATCH):
                check_time()
                take=order[i:i+BATCH]
                batch=tok.pad([items[j] for j in take],padding=True,return_tensors='pt')
                assert batch.input_ids.shape[1]<=512
                stats['padded_tokens']+=batch.input_ids.numel()
                stats['batches']+=1
                batch=batch.to('cuda')
                torch.cuda.synchronize()
                t=clock()
                logits=model(**batch).logits.flatten().float().cpu().tolist()
                stats['forward_s']+=clock()-t
                for j,s in zip(take,logits,strict=True):
                    assert math.isfinite(s)
                    scores[j]=s
            for beg,n in offset:
                put(f,dict(logits=scores[beg:beg+n],length=lengths[beg:beg+n]))
                stats['cases']+=1
            print('cases',stats['cases'],'scores',stats['n'],'elapsed',round(clock()-start,2),flush=True)
        assert stats['cases']==488
        stats['peak_bytes']=torch.cuda.max_memory_allocated()
        stats['elapsed_s']=clock()-start
        put(f,dict(stats=stats))
    print(json.dumps(stats),flush=True)


if __name__=='__main__':main()

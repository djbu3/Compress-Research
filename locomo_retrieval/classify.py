from support import *
from labels import LABELS,messages,verdict
import time,math,sys,collections,os
def work():
    t0=timer()
    from vllm import LLM,SamplingParams
    import vllm,torch
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained('judge',local_files_only=True)
    classes=[tok.encode(x,add_special_tokens=False) for x in LABELS]
    assert all(len(z)==1 for z in classes)
    class_ids=[z[0] for z in classes]
    print('Versions',torch.__version__,vllm.__version__,class_ids)
    llm=LLM(model='/work/judge',tensor_parallel_size=1,enable_prefix_caching=True,generation_config='vllm',
        max_model_len=1536,max_num_batched_tokens=8192,max_num_seqs=128,kv_cache_memory_bytes=6442450944,
        gpu_memory_utilization=.28,seed=17,disable_log_stats=True)
    sampler=SamplingParams(temperature=0,max_tokens=1,seed=17,allowed_token_ids=class_ids,logprobs=3)
    def prompt(claim,texts):
        x=tok.apply_chat_template(messages(claim,texts),tokenize=False,add_generation_prompt=True,enable_thinking=False)
        return x
    def label_batch(rows):
        out=llm.generate([r[3] for r in rows],sampling_params=sampler,use_tqdm=False)
        assert len(out)==len(rows)
        for (a,group,digest,s),res in zip(rows,out):
            r=res.outputs[0];lp=r.logprobs[0]
            assert len(r.token_ids)==1 and r.token_ids[0] in class_ids
            logits=[lp[i].logprob if i in lp else -100 for i in class_ids]
            probs=[math.exp(v-max(logits)) for v in logits]
            probs=[round(v/sum(probs),7) for v in probs]
            assert probs[class_ids.index(r.token_ids[0])]>=max(probs)-1e-5,(r,lp)
            yield dict(a=a,group=group,key=digest,in_tokens=len(res.prompt_token_ids),cached=getattr(res,'num_cached_tokens',None),choice=LABELS[class_ids.index(r.token_ids[0])],p=probs,v=verdict(probs))
    dst=Path('decisions');dst.mkdir(exist_ok=True)
    print('INIT',round((timer()-t0)*1e-9,1))
    for c in sys.argv[1:]:
        p=Path('tasks',c+'.json');cases=read('candidates/'+c+'.json')
        assert cases['digest']==sha(p.read_bytes())
        task=read(p);file=dst/(c+'.jsonl')
        cache={r['key']:r for r in map(json.loads,file.read_text().splitlines())} if file.exists() else {}
        begin=time.monotonic()
        pending=[];n=0;hit=0;num_in=0;prefix=0
        with file.open('a',buffering=1) as out:
            def flush():
                nonlocal n,num_in,prefix
                for res in label_batch(pending):
                    out.write(json.dumps(res,separators=(',',':'))+'\n');n+=1
                    num_in+=res['in_tokens'];prefix+=res['cached'] or 0
                pending.clear()
                print('PROGRESS',c,n,num_in,prefix,round(time.monotonic()-begin,2),time.time(),flush=True)
            for j,groups in enumerate(cases['groups']):
                for group in groups:
                    s=prompt(task['atoms'][j],[task['records'][z] for z in group])
                    digest=sha(s.encode())
                    if digest in cache:
                        assert cache[digest]['a']==j and cache[digest]['group']==group
                        hit+=1;continue
                    pending.append((j,group,digest,s))
                if len(pending)>=480:flush()
            if pending:flush()
        info=dict(c=c,elapsed=time.monotonic()-begin,new=n,cache_hits=hit,num_in=num_in,prefix=prefix,digest=sha(file.read_bytes()))
        print('COMPLETE',info,flush=True)
        with (dst/'times.jsonl').open('a') as f:f.write(json.dumps(info)+'\n')
    print('WALL',round((timer()-t0)*1e-9,3))
if __name__=='__main__':work()

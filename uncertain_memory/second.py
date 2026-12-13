"""Offline GPU worker. Input includes text and opaque IDs only."""
from pathlib import Path
import json,hashlib,re,resource,time
def read(f):return json.loads(Path(f).read_text())
def log(**d):print(json.dumps(d),flush=True)
def main():
    tic=time.monotonic()
    from vllm import LLM,SamplingParams
    import vllm,torch
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained('/model',local_files_only=True)
    llm=LLM(model='/model',max_model_len=4096,tensor_parallel_size=1,enable_prefix_caching=True,generation_config='vllm',max_num_batched_tokens=8192,max_num_seqs=48,kv_cache_memory_bytes=6442450944,gpu_memory_utilization=.25,seed=17,disable_log_stats=True)
    log(init=time.monotonic()-tic,torch=torch.__version__,vllm=vllm.__version__)
    prompts=read('prompt.json')
    rows=read('second.json')
    for task in ('slots','prose_slots','confirm_old'):
        queue=[];out=Path('qwen')/task;out.mkdir(parents=True,exist_ok=True)
        for z in rows:
            i=z['id']
            if task=='prose_slots' and not i.startswith('n'):continue
            if task=='confirm_old' and not i.startswith('c'):continue
            d=out/(i+'.json')
            text=z['text']
            if task=='prose_slots':text=read('qwen/event/'+i+'.json')['text']
            sys=prompts['structured'] if task=='confirm_old' else Path('revised.txt').read_text().strip()
            if task!='event':
                names=sorted(re.findall('@([A-Za-z]+)',z['text']))
                assert len(names)==2
                sys+=' The target pair in alphabetical order is '+' and '.join(names)+'.'
            x=tok.apply_chat_template([{'role':'system','content':sys},{'role':'user','content':text}],tokenize=False,add_generation_prompt=True)
            digest=hashlib.sha256(x.encode()).hexdigest()
            if d.exists():assert read(d)['sha']==digest;continue
            queue.append((d,x,digest))
        args=SamplingParams(temperature=0,seed=17,max_tokens=640 if task=='event' else 72,logprobs=1)
        for j in range(0,len(queue),48):
            b=queue[j:j+48];start=time.monotonic()
            results=llm.generate([x for _,x,_ in b],args,use_tqdm=False);elapsed=time.monotonic()-start
            for (d,x,digest),r in zip(b,results,strict=True):
                g=r.outputs[0]
                a=dict(sha=digest,prompt=x,text=g.text,finish=g.finish_reason,inputs=len(r.prompt_token_ids),outputs=len(g.token_ids),batch_s=elapsed,batch_n=len(b),cached=r.num_cached_tokens,logp=[p[t].logprob for t,p in zip(g.token_ids,g.logprobs)])
                temp=d.with_suffix('.tmp');temp.write_text(json.dumps(a,ensure_ascii=False));temp.replace(d)
            log(task=task,start=j,count=len(b),wall=elapsed)
    log(total=time.monotonic()-tic,parent_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main()

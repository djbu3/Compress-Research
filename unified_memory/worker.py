"""All model calls are offline. No gold labels, no conversation IDs in prompts."""
import os,time,json,sys,resource,hashlib
from pathlib import Path
def get(p):return json.loads(Path(p).read_text())
def log(**d):print(json.dumps(d),flush=True)
def main():
    tic=time.monotonic()
    import torch,vllm
    from vllm import LLM,SamplingParams
    from transformers import AutoTokenizer
    task=sys.argv[1];big=task=='large'
    model=os.getenv('MODEL','/model')
    tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
    N=32 if big else 48
    kwargs=dict(enforce_eager=True,language_model_only=True) if big else {}
    llm=LLM(model=model,max_model_len=4096,tensor_parallel_size=1,enable_prefix_caching=True,generation_config='vllm',max_num_batched_tokens=8192,max_num_seqs=N,kv_cache_memory_bytes=6442450944,gpu_memory_utilization=.35 if big else .25,seed=17,disable_log_stats=True,**kwargs)
    log(init=time.monotonic()-tic,torch=torch.__version__,vllm=vllm.__version__,task=task)
    P=get('prompts.json')
    def run(d,sysmsg,items,cap):
        out=Path(task)/d;out.mkdir(parents=True,exist_ok=True)
        q=[]
        for k,x in items.items():
            f=out/(k+'.json')
            msg=tok.apply_chat_template([dict(role='system',content=P[sysmsg]),dict(role='user',content=x)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
            sha=hashlib.sha256(msg.encode()).hexdigest()
            if f.exists():assert get(f)['sha']==sha;continue
            q.append((f,msg,sha))
        sp=SamplingParams(seed=17,temperature=0,max_tokens=cap,logprobs=1)
        for j in range(0,len(q),N):
            b=q[j:j+N];s=time.monotonic();results=llm.generate([x for f,x,sha in b],sp,use_tqdm=False);elapsed=time.monotonic()-s
            for (f,x,sha),r in zip(b,results,strict=True):
                g=r.outputs[0]
                a=dict(sha=sha,prompt=x,text=g.text,finish=g.finish_reason,inputs=len(r.prompt_token_ids),outputs=len(g.token_ids),batch_s=elapsed,batch_n=len(b),cached=r.num_cached_tokens,logp=[p[t].logprob for t,p in zip(g.token_ids,g.logprobs)])
                tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(a,ensure_ascii=False));tmp.replace(f)
            log(tag=d,j=j,n=len(b),s=elapsed)
    if task=='write':
        for d in ['event','atom','updates']:run(d,d,get('inputs.json'),1024)
    else:run('read','reader',get('contexts.json'),64)
    if task=='small' and Path('extra.json').exists():run('extra','reader',get('extra.json'),64)
    if task=='small' and Path('post.json').exists():
        from journal import make_post
        calls,_=make_post(lambda k:get('small/read/'+k+'.json')['text'],get('contexts.json'),get('lookup.json'),get('post.json'))
        run('post','reader',calls,64)
    log(total=time.monotonic()-tic,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main()

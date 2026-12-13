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
    from views import variants
    p=read('prompts2.json')
    def execute(rows,task,cap):
        queue=[];out=Path('cache2')/task;out.mkdir(parents=True,exist_ok=True)
        for i,system,text in rows:
            d=out/(i+'.json')
            x=tok.apply_chat_template([{'role':'system','content':p[system]},{'role':'user','content':text}],tokenize=False,add_generation_prompt=True)
            digest=hashlib.sha256(x.encode()).hexdigest()
            if d.exists():assert read(d)['sha']==digest;continue
            queue.append((d,x,digest))
        args=SamplingParams(temperature=0,seed=17,max_tokens=cap,logprobs=1)
        for j in range(0,len(queue),48):
            b=queue[j:j+48];start=time.monotonic()
            results=llm.generate([x for _,x,_ in b],args,use_tqdm=False);elapsed=time.monotonic()-start
            for (d,x,digest),r in zip(b,results,strict=True):
                g=r.outputs[0]
                a=dict(sha=digest,prompt=x,text=g.text,finish=g.finish_reason,inputs=len(r.prompt_token_ids),outputs=len(g.token_ids),batch_s=elapsed,batch_n=len(b),cached=r.num_cached_tokens,logp=[p[t].logprob for t,p in zip(g.token_ids,g.logprobs)])
                temp=d.with_suffix('.tmp');temp.write_text(json.dumps(a,ensure_ascii=False));temp.replace(d)
            log(task=task,start=j,count=len(b),wall=elapsed)
    w=read('writers.json')
    systems=['atom','event','graph','journal']
    initial=read('initial.json')
    for m in systems:
        rows=[]
        for j,h in w.items():
            if not j.endswith('n'):continue
            f=j[:3]+'f'
            assert h==w[f][:len(h)]
            extra='\n'.join(w[f][len(h):])
            x='Prior memory\n'+initial[m+'/'+j]+'\nNew dialogue\n'+extra
            rows.append((f,m,x))
        execute(rows,'again_'+m,640)
    queue=[];base=[]
    for i,r in read('incoming.json').items():
        j=r['prefix']
        views=variants(w[j])
        for s in systems:views[s]=read('cache/'+s+'/'+j+'.json')['text']
        if j.endswith('f'):
            for s in systems:views['again_'+s]=read('cache2/again_'+s+'/'+j+'.json')['text']
        for k,v in views.items():
            memory='\n'.join([v]+r['extra'])
            x='Earlier memory\n'+memory+'\nIncoming turn\n'+r['turn']
            queue.append((i+'_'+k,'examples',x))
            if k.startswith('again_'):base.append((i+'_'+k,'resolve',x))
    execute(base,'resolve',36)
    execute(queue,'examples',36)
    log(total=time.monotonic()-tic,parent_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main()

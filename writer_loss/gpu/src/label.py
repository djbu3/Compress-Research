"""Single-token loss verifier. Real jobs get only the current report, incoming dialogue and candidate."""
import hashlib,json,math,time,sys,os,resource
from pathlib import Path
from transformers import AutoTokenizer
from vllm import LLM,SamplingParams
import torch,vllm
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def read(f):return json.loads(Path(f).read_text())
def msg(turn):return turn['speaker']+': '+turn['text']
from rubric import SYS,ATOM,FACT,controls
def rows(task):
    q=task['turns'];e='\n'.join(task['event'])
    if 'facts' in task:
        for i,f in enumerate(task['facts']):yield 'fact',i,FACT,'Report:\n'+e+'\nRequired fact: '+f['text']
        return
    for i,t in enumerate(q):
        yield 'raw',i,SYS,'Report:\n'+e+'\nPrevious turns:\n'+'\n'.join(map(msg,q[max(0,i-2):i]))+'\nTarget utterance:\n'+msg(t)
    body='Source dialogue:\n'+'\n'.join(map(msg,q))+'\nReport:\n'+e
    for i,t in enumerate(task['atom']):yield 'atom',i,ATOM,body+'\nProposed sentence:\n'+t
def run():
    t0=time.monotonic()
    tok=AutoTokenizer.from_pretrained('/judge',local_files_only=True)
    llm=LLM(model='/judge',enforce_eager=True,tensor_parallel_size=1,enable_prefix_caching=True,generation_config='vllm',max_model_len=4096,max_num_batched_tokens=8192,max_num_seqs=128,kv_cache_memory_bytes=6442450944,gpu_memory_utilization=.28,seed=17,disable_log_stats=True)
    print('INIT',torch.__version__,vllm.__version__,time.monotonic()-t0,flush=True)
    names=sys.argv[1:]
    if os.path.exists('queue_real') and names==['seed','control','transfer']:
        names=['raw']+names+['atom']
    for work in names:
        name='real' if work in ['raw','atom'] else work
        tasks=read('jobs/'+name+'.json')
        for kind in ([work] if work in ['raw','atom'] else ['raw','atom'] if name=='real' else ['fact']):
            lab='MEN' if name=='real' else 'ME'
            ids=[tok.encode(ch,add_special_tokens=False) for ch in 'ABC'[:len(lab)]];assert all(len(v)==1 for v in ids)
            ids=[i[0] for i in ids];params=SamplingParams(temperature=0,max_tokens=1,seed=17,allowed_token_ids=ids,logprobs=len(ids))
            system={'raw':SYS,'atom':ATOM,'fact':FACT}[kind]
            check=controls(kind)
            pr=[tok.apply_chat_template([dict(role='system',content=system),dict(role='user',content=u+'\nLabel:')],tokenize=False,enable_thinking=False,add_generation_prompt=True) for u,w in check]
            res=llm.generate(pr,params,use_tqdm=False)
            expect=''.join(w for u,w in check)
            got=''.join(lab[ids.index(z.outputs[0].token_ids[0])] for z in res)
            print('CHECK',name,kind,expect,got,sum(len(z.prompt_token_ids) for z in res),flush=True)
            if len(set(got))<len(lab) or sum(i!=j for i,j in zip(got,expect))>1:
                print('REJECT',kind,flush=True);continue
            dst=Path(f'labels/{name}_{kind}.jsonl');cache={x['sha']:x for x in map(json.loads,dst.open())} if dst.exists() else {}
            t=time.monotonic();stats=[];queue=[]
            with dst.open('a',buffering=1) as file:
                def flush():
                    if not queue:return
                    start=time.monotonic();res=llm.generate([v[3] for v in queue],params,use_tqdm=False)
                    dur=time.monotonic()-start
                    for (ident,i,h,s),r in zip(queue,res,strict=True):
                        o=r.outputs[0];lp=o.logprobs[0]
                        z=[lp[j].logprob if j in lp else -100 for j in ids]
                        probs=[math.exp(k-max(z)) for k in z];p=[round(v/sum(probs),7) for v in probs]
                        code=lab[ids.index(o.token_ids[0])]
                        item=dict(id=ident,i=i,sha=h,p=p,y=code,n=len(r.prompt_token_ids),cached=r.num_cached_tokens or 0,batch_s=dur,batch_n=len(queue))
                        file.write(json.dumps(item)+'\n');stats.append(item)
                    print('BATCH',name,kind,len(stats),round(time.monotonic()-t,2),flush=True)
                    from collections import Counter
                    cnt=Counter(v['y'] for v in stats)
                    print('LABELS',kind,dict(cnt),flush=True)
                    if len(stats)>=400 and max(cnt.values())>.985*len(stats):
                        raise RuntimeError('collapsed labels')
                    queue.clear()
                for task in tasks:
                    for k,i,system,text in rows(task):
                        if k!=kind:continue
                        s=tok.apply_chat_template([dict(role='system',content=system),dict(role='user',content=text+'\nLabel:')],tokenize=False,enable_thinking=False,add_generation_prompt=True)
                        h=digest(task['id']+'/'+str(i)+'/'+s)
                        if h not in cache:queue.append((task['id'],i,h,s))
                    if len(queue)>=420:flush()
                flush()
            print('DONE',name,kind,len(stats),sum(r['n'] for r in stats),sum(r['cached'] for r in stats),time.monotonic()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    print('WALL',time.monotonic()-t0)
if __name__=='__main__':run()

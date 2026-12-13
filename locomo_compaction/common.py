from grammar import grammar
import hashlib,json,time,threading,requests
from pathlib import Path
from tokenizers import Tokenizer
tok=Tokenizer.from_file("tokenizer.json")
def count(s): return len(tok.encode(s,add_special_tokens=False).ids)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def dump(p,v):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False));tmp.replace(p)
local=threading.local()
def infer(prompt,max_tokens,kind):
    t=time.perf_counter()
    d=dict(kind=kind,prompt_sha256=sha(prompt),max_tokens=max_tokens,in_tokens=0,out_tokens=0,error=None,text='')
    try:
        if count(prompt)+max_tokens>32720: raise ValueError('context overflow')
        if not hasattr(local,'s'):local.s=requests.Session()
        fmt=grammar(kind,prompt)
        extra={} if not fmt else dict(structured_outputs=dict(regex=fmt))
        d['grammar']=fmt
        r=local.s.post('http://127.0.0.1:18723/v1/chat/completions',headers={'Connection':'close'},json=dict(
            model='local',messages=[dict(role='user',content=prompt)],temperature=0,seed=17,max_tokens=max_tokens,**extra),timeout=600)
        if not r.ok:raise ValueError(r.text[:500])
        obj=r.json();msg=obj['choices'][0];u=obj['usage']
        d.update(in_tokens=u['prompt_tokens'],out_tokens=u['completion_tokens'],usage=u,text=msg['message']['content'],finish=msg['finish_reason'])
        if d['finish']!='stop':d['error']=d['finish']
    except Exception as e:d['error']=repr(e)
    d['seconds']=time.perf_counter()-t
    return d

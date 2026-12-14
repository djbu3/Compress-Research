"""Private paired residual editing on observed continuations, without correctness labels."""
from pathlib import Path
import json
import torch
from latent_base import load,checksum,PARENT
from latent_forward import tokenize,pack,logits
from fork_tokens import split
from jobs import get

SITES=(24,36)
KINDS=("matched","empty","rotated","scaled")


def probe(model,tok,tokens,w,choices,site=None,change=None):
    args,loc=pack(tok,tokens)
    acts={}
    handles=[]
    def register(k):
        def edit(module,inputs,h):
            if k==site:
                new=h.clone()
                new[loc]=(h[loc].float()+change).to(h.dtype)
                return new
            acts[k]=h[loc].float()
        return edit
    for k in (SITES if site is None else (site,)):
        handles.append(model.layers[k-1].register_forward_hook(register(k)))
    try:
        last=model(**args).last_hidden_state[loc]
    finally:
        for handle in handles:
            handle.remove()
    z=logits(last,w)
    ids=torch.tensor(choices,device=w.device)
    m=z.gather(1,ids)
    best=z.argmax(-1)
    assert torch.isfinite(m).all()
    return dict(margin=(m[:,1]-m[:,0]).tolist(),original=(best==ids[:,0]).tolist(),
                other=(best==ids[:,1]).tolist()),acts


def diffs(x):
    return x.reshape(-1,2,x.shape[1]).flip(1).reshape_as(x)-x


def run(model,tok,w,items):
    choices=[pair for i,rows,prefix,xy in items for pair in (xy,xy[::-1])]
    full=[r+prefix for i,rows,prefix,xy in items for r in rows[:2]]
    empty=[r+prefix for i,rows,prefix,xy in items for r in rows[2:]]
    assert max(map(len,full+empty))<model.config.max_position_embeddings
    base,h=probe(model,tok,full,w,choices)
    vacant,b=probe(model,tok,empty,w,choices)
    info={"base":base,"vacant":vacant}
    for k in SITES:
        d,e=diffs(h[k]),diffs(b[k])
        dn=d.norm(dim=1)
        en=e.norm(dim=1)
        assert dn.min()>0 and en.min()>0
        info[str(k)]=dict(norm=dn.tolist(),empty_norm=en.tolist(),
                   cosine=((d*e).sum(1)/(dn*en)).tolist())
        for kind,delta in zip(KINDS,(d,e,torch.roll(e,713,-1),e*(dn/en)[:,None]),strict=True):
            info[str(k)][kind]=probe(model,tok,full,w,choices,k,delta)[0]
    return dict(rows=[[i,len(prefix),106 in xy] for i,rows,prefix,xy in items],info=info)


def save(path,obj):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj,allow_nan=False))
    tmp.replace(path)


@torch.inference_mode()
def main():
    torch.manual_seed(17)
    tok,model,w,_=load()
    manifest=dict(model=PARENT,sites=list(SITES),conditions=list(KINDS),seed=17,
              files={p:checksum(Path(p)) for p in ("natural.inputs","latent_base.py","latent_forward.py",
                                                     "divergence_forward.py","fork_tokens.py","jobs.py")},
              tokenizer=checksum(Path("/model/tokenizer.json")),template=checksum(Path("/model/chat_template.jinja")))
    items=[]
    identical=[]
    for i,v in enumerate(get("natural.inputs")):
        rows=tokenize(tok,v["inputs"])
        parts=split(*[tok.encode(t,add_special_tokens=False) for t in v["texts"]])
        if parts is None:
            identical.append(i)
        else:
            items.append((i,rows,*parts))
    items.sort(key=lambda item:max(map(len,item[1]))+len(item[2]))
    file=Path("divergence.result")
    if file.exists():
        obj=get(file)
        assert obj["manifest"]==manifest and obj["identical"]==identical
    else:
        obj=dict(manifest=manifest,identical=identical,batches=[])
    done=sum(len(s["rows"]) for s in obj["batches"])
    print("ready",done,len(items),len(identical),flush=True)
    while done<len(items):
        take=items[done:done+4]
        while len(take)>1 and 2*len(take)*(max(map(len,take[-1][1]))+len(take[-1][2]))>4096:
            take=take[:-1]
        obj["batches"].append(run(model,tok,w,take))
        done+=len(take)
        save(file,obj)
        print("paired",done,len(items),flush=True)
    obj["complete"]=True
    save(file,obj)


if __name__=="__main__":
    main()

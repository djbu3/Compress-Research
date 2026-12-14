"""Run only on the private compute host. No reference labels or evaluations are loaded."""
from pathlib import Path
import json
import numpy as np
import torch
from latent_base import load,checksum,PARENT
from jobs import sha,get

DEPTHS=(1,6,12,18,24,30,36,40,42)
SITES=(12,24,36)
KINDS=("matched","transported","rotated")


def tokenize(tok,items):
    out=[]
    for (s,u),digest in items:
        chat=[{"role":"system","content":s},{"role":"user","content":u}]
        ids=tok.apply_chat_template(chat,tokenize=True,return_dict=False,
                         add_generation_prompt=True,enable_thinking=False)
        assert sha(json.dumps(ids))==digest
        out.append(ids)
    return out


def pack(tok,rows):
    n=max(map(len,rows))
    x=torch.full((len(rows),n),tok.pad_token_id,dtype=torch.long)
    mask=torch.zeros_like(x)
    for i,r in enumerate(rows):
        x[i,:len(r)]=torch.tensor(r)
        mask[i,:len(r)]=1
    lengths=mask.sum(1).cuda()-1
    return {"input_ids":x.cuda(),"attention_mask":mask.cuda(),"use_cache":False},(
           torch.arange(len(rows),device="cuda"),lengths)


def logits(x,w):
    value=torch.nn.functional.linear(x,w).float()
    return 30*torch.tanh(value/30)


def confidence(x,w,ids):
    z=logits(x,w)
    p=z.log_softmax(-1)
    top=z.topk(2,dim=-1)
    binary=30*torch.tanh((x.float()@w[ids].float().T)/30)
    return torch.stack([p.max(-1).values.exp(),top.values[:,0]-top.values[:,1],
              -(p.exp()*p).sum(-1),binary[:,0]-binary[:,1],top.indices[:,0].float()],dim=1)


def forward(model,args,loc):
    snapshots=[]
    def record(module,inputs,h):
        snapshots.append(h[loc].float())
    handles=[model.layers[k-1].register_forward_hook(record) for k in DEPTHS]
    try:
        out=model(**args).last_hidden_state[loc]
    finally:
        for handle in handles:
            handle.remove()
    assert len(snapshots)==len(DEPTHS)
    return out,torch.stack(snapshots,dim=1)


def intervene(model,args,loc,layer,kind):
    def change(module,inputs,h):
        pos=h[loc].float().reshape(-1,4,h.size(-1))
        # Row order within each quartet is 00 01 10 11, independent of polarity.
        if kind=="matched":
            target=pos[:,[2,3,0,1]]
        else:
            delta=pos[:,[3,2,1,0]]-pos[:,[1,0,3,2]]
            if kind=="rotated":
                delta=torch.roll(delta,713,-1)
            target=pos+delta
        new=h.clone()
        new[loc]=target.flatten(0,1).to(h.dtype)
        return new
    handle=model.layers[layer-1].register_forward_hook(change)
    try:
        return model(**args).last_hidden_state[loc]
    finally:
        handle.remove()


def save(name,**arrays):
    assert all(np.isfinite(x).all() for x in arrays.values())
    path=Path(name+".npz")
    tmp=Path(name+".tmp")
    with tmp.open("wb") as f:
        np.savez(f,**arrays)
    tmp.replace(path)
    print("saved",name,flush=True)


def probe(name,tokens,tok,model,w,ids):
    n=len(tokens)
    states=np.empty((n,len(DEPTHS),2560),np.float16)
    norms=np.empty((n,len(DEPTHS)),np.float32)
    metrics=np.empty((n,5),np.float32)
    order=sorted(range(n),key=lambda i:len(tokens[i]))
    done=0
    while done<n:
        idx=order[done:done+16]
        while len(idx)>1 and len(tokens[idx[-1]])*len(idx)>4096:
            idx=idx[:-1]
        args,loc=pack(tok,[tokens[i] for i in idx])
        last,h=forward(model,args,loc)
        norm=h.norm(dim=2,keepdim=True)
        states[idx]=(h/norm).half().cpu().numpy()
        norms[idx]=norm[:,:,0].cpu().numpy()
        metrics[idx]=confidence(last,w,ids).cpu().numpy()
        done+=len(idx)
        if done%16==0 or done==n:
            print(name,done,n,flush=True)
    save(name,state=states,norm=norms,metrics=metrics,length=np.asarray(list(map(len,tokens))))


def patch(tokens,tok,model,w,ids):
    # Each run of four blocks starts with two containing just one device.
    idx=[i for i in range(len(tokens)) if (i//8//2)%2==0]
    assert len(idx)==256
    rows=[]
    for start in range(0,len(idx),16):
        args,loc=pack(tok,[tokens[i] for i in idx[start:start+16]])
        base=model(**args).last_hidden_state[loc]
        values=[confidence(base,w,ids)[:,3]]
        for layer in SITES:
            for kind in KINDS:
                x=intervene(model,args,loc,layer,kind)
                z=30*torch.tanh((x.float()@w[ids].float().T)/30)
                values.append(z[:,0]-z[:,1])
        rows.append(torch.stack(values,dim=1).cpu().numpy())
        print("patched",start+16,len(idx),flush=True)
    save("patch",margin=np.concatenate(rows),index=np.asarray(idx))


@torch.inference_mode()
def main():
    torch.manual_seed(17)
    tok,model,w,ids=load()
    assert ids==[26915,7018] and len(model.layers)==42 and w.shape==(262144,2560)
    files=("operation","polarity","chrono","recall","apply")
    start=dict(model=PARENT,seed=17,binary_rows=ids,layers=DEPTHS,sites=SITES,conditions=KINDS,
          worker=checksum(Path(__file__)),base=checksum(Path("latent_base.py")),
          tokenizer=checksum(Path("/model/tokenizer.json")),template=checksum(Path("/model/chat_template.jinja")),
          inputs={k:checksum(Path(k+".inputs")) for k in files})
    record=Path("manifest.json")
    if record.exists():
        assert get(record)==json.loads(json.dumps(start))
    else:
        record.write_text(json.dumps(start,indent=2))
    for k in files:
        tokens=tokenize(tok,get(k+".inputs"))
        if not Path(k+".npz").exists():
            probe(k,tokens,tok,model,w,ids)
        if k=="polarity" and not Path("patch.npz").exists():
            patch(tokens,tok,model,w,ids)
    Path("artifacts.json").write_text(json.dumps({n:checksum(Path(n+".npz")) for n in (*files,"patch")}))


if __name__=="__main__":
    main()

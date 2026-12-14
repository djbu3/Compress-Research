"""Three separate supervised YES/NO readouts on the identical frozen Gemma features."""
import json
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from pair_base import load,hidden,logits,checksum,PARENT
from jobs import get

STEPS=32
LR=.001


def gap(x,w,d):
    z=logits(x.flatten(0,1),w,d)
    return (z[:,0]-z[:,1]).reshape(x.shape[:2])


def train(x,w,y,kind):
    if kind=="question":
        x,y=x[:,:1],y[:,:1]
    else:
        x=x[:,1:]
    d=torch.zeros_like(w[0],requires_grad=True)
    opt=torch.optim.AdamW([d],lr=LR,weight_decay=.01)
    for _ in range(STEPS):
        g=gap(x,w,d)
        if kind=="rank":
            valid=y.unsqueeze(2)>y.unsqueeze(1)
            assert valid.any()
            loss=F.softplus(-(g.unsqueeze(2)-g.unsqueeze(1))[valid]).mean()
        else:
            loss=F.binary_cross_entropy_with_logits(g,y)
        loss=loss+.1*d.square().sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return d.detach()


def main():
    torch.manual_seed(17)
    tok,model,w,ids=load()
    assert ids==[26915,7018]
    receipt=dict(parent=PARENT,rows=ids,seed=17,lr=LR,steps=STEPS,role="post-answer reliability",
        files={},inputs={k:checksum(Path(k)) for k in ("fit.inputs","fit.labels","test.inputs")})
    x=hidden(tok,model,get("fit.inputs")).reshape(80,5,-1)
    y=torch.tensor(get("fit.labels"),device=w.device,dtype=torch.float32)
    assert y.shape==(80,4) and torch.all((y==0)|(y==1))
    heads={"base":torch.zeros_like(w[0])}
    for key in ("question","ce","rank"):
        path=Path("readout-"+key+".safetensors")
        if not path.exists():
            delta=train(x,w,y,key)
            save_file({"delta":delta.cpu().contiguous()},str(path),
                 metadata={"parent":PARENT,"rows":json.dumps(ids),"transform":"YES+=delta,NO-=delta"})
        heads[key]=load_file(str(path))["delta"].to(w.device)
        receipt["files"][key]=dict(file=path.name,sha256=checksum(path),size=path.stat().st_size)
    dest=Path("readout_receipt.json")
    dest.write_text(json.dumps(receipt,indent=2)+"\n")
    # Inference for the transfer examples begins only after all updates are frozen.
    z=hidden(tok,model,get("test.inputs")).reshape(160,5,-1)
    values={}
    for name,d in heads.items():
        g=gap(z,w,d)
        assert torch.isfinite(g).all()
        values[name]=g.tolist()
    Path("test.decision").write_text(json.dumps(dict(receipt_sha=checksum(dest),gaps=values)))


if __name__=="__main__":
    main()

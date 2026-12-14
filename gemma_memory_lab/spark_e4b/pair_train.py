"""Rank-one supervised role update. Compare CE with and without complementary consistency."""
from pathlib import Path
import json
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from pair_base import load,hidden,logits,checksum,PARENT
from jobs import get,sha


def objective(x,w,d,y,paired):
    z=logits(x,w,d)
    loss=F.cross_entropy(z,1-y)+.1*d.square().sum()
    if paired:
        p=z.softmax(dim=1)[:,0].reshape(-1,2)
        loss=loss+(p.sum(dim=1)-1).square().mean()
    return loss


def fit(x,w,labels,paired):
    y=torch.as_tensor(labels,device=w.device)
    delta=torch.zeros_like(w[0],requires_grad=True)
    opt=torch.optim.AdamW([delta],lr=.001,weight_decay=.01)
    for step in range(32):
        loss=objective(x,w,delta,y,paired)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return delta.detach()


def main():
    torch.manual_seed(17)
    tok,model,w,ids=load()
    assert ids==[26915,7018]
    output={"parent":PARENT,"role":"binary YES/NO only","rows":ids,"files":{},
            "train_seed":720385,"n_train":len(get("train.inputs")),
            "train_sha":sha(Path("train.inputs").read_text()),
            "train_label_sha":sha(Path("train.labels").read_text())}
    heads={"base":torch.zeros_like(w[0])}
    x=None
    for mode in ("ce","paired"):
        path=Path("event-"+mode+".safetensors")
        if not path.exists():
            if x is None:
                x=hidden(tok,model,get("train.inputs"))
            delta=fit(x,w,get("train.labels"),mode=="paired")
            save_file({"delta":delta.cpu().contiguous()},str(path),
                      metadata={"parent":PARENT,"rows":json.dumps(ids),"transform":"YES+=delta,NO-=delta"})
        heads[mode]=load_file(str(path))["delta"].to(w.device)
        output["files"][mode]=dict(file=path.name,sha256=checksum(path),size=path.stat().st_size)
    Path("pair_receipt.json").write_text(json.dumps(output,indent=2)+"\n")
    for name in ["fresh","transfer"]:
        target=Path(name+".decision")
        if target.exists():
            continue
        inputs=get(name+".inputs")
        x=hidden(tok,model,inputs)
        scores={}
        for mode,d in heads.items():
            z=logits(x,w,d)
            z=z[:,0]-z[:,1]
            assert torch.isfinite(z).all()
            scores[mode]=torch.sign(z).int().tolist()
        target.write_text(json.dumps({"input_sha":sha(Path(name+".inputs").read_text()),
                                     "receipt_sha":checksum(Path("pair_receipt.json")),
                                     "signs":scores}))
        print("saved",name,len(inputs),flush=True)


if __name__=="__main__":
    main()

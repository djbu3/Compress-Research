"""Supervised rank-one update of the A/B rows of Gemma's output projection.
Train on generated counterfactuals only. The language model stays frozen.
"""
import hashlib
import json
from pathlib import Path

import torch
import torch.nn.functional as F
from safetensors.torch import save_file, load_file
from transformers import AutoTokenizer, Gemma4ForConditionalGeneration
from jobs import sha, get
from preference import supervised

MODEL="/model"
CHECKPOINT=Path("e4b-choice.safetensors")
PARENT="google/gemma-4-E4B-it@4ecc2ba63bcac23ba4a767fc87025b1450f84c9c"


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def load():
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    model, info=Gemma4ForConditionalGeneration.from_pretrained(
        MODEL,device_map="cuda",dtype=torch.bfloat16,local_files_only=True,
        attn_implementation="sdpa",output_loading_info=True)
    for k in ("unexpected_keys","missing_keys","mismatched_keys","error_msgs"):
        if info.get(k):
            raise ValueError((k,str(info[k])[:300]))
    model.eval().requires_grad_(False)
    assert model.config.text_config.final_logit_softcapping==30.
    choices=[tok.encode(x,add_special_tokens=False) for x in ("A","B")]
    assert all(len(c)==1 for c in choices)
    ids=[x[0] for x in choices]
    w=model.lm_head.weight[ids].float()
    print("Gemma ready",ids,w.shape,flush=True)
    return tok,model.model.language_model,w,ids


@torch.no_grad()
def hidden(tok,model,inputs):
    tokens=[tok.apply_chat_template(
        [{"role":"system","content":s},{"role":"user","content":u}],
        add_generation_prompt=True,enable_thinking=False,tokenize=True,return_dict=False)
        for s,u in inputs]
    assert max(map(len,tokens))<model.config.max_position_embeddings
    indices=sorted(range(len(tokens)),key=lambda i:len(tokens[i]))
    features=[None]*len(indices)
    done=0
    while done<len(indices):
        batch=indices[done:done+8]
        # Batch shape is a device constraint only. No record is shortened.
        while len(batch)>1 and len(tokens[batch[-1]])*len(batch)>4096:
            batch=batch[:-1]
        n=len(tokens[batch[-1]])
        x=torch.full((len(batch),n),tok.pad_token_id,dtype=torch.long)
        mask=torch.zeros_like(x)
        for j,i in enumerate(batch):
            x[j,:len(tokens[i])]=torch.tensor(tokens[i])
            mask[j,:len(tokens[i])]=1
        state=model(input_ids=x.cuda(),attention_mask=mask.cuda(),use_cache=False).last_hidden_state
        rows=state[torch.arange(len(batch)),mask.sum(1)-1].float().cpu()
        del state
        for i,y in zip(batch,rows,strict=True):
            features[i]=y
        done+=len(batch)
        if done%32==0 or done==len(indices):
            print("features",done,len(indices),flush=True)
    return torch.stack(features).cuda()


def logits(x,w,delta):
    correction=(x@delta).unsqueeze(1)
    projected=x@w.T+torch.cat((correction,-correction),dim=1)
    return 30*torch.tanh(projected/30)


def fit(features,w,ids):
    # Two complementary output rows. Every source appears in both option orders.
    delta=torch.zeros_like(w[0],requires_grad=True)
    y=torch.arange(len(features),device=w.device)%2
    opt=torch.optim.AdamW([delta],lr=.001,weight_decay=.01)
    for _ in range(32):
        loss=F.cross_entropy(logits(features,w,delta),y)+.1*delta.square().sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
    save_file({"delta":delta.detach().cpu().contiguous()},str(CHECKPOINT),
              metadata={"parent":PARENT,"rows":json.dumps(ids),"transform":"A+=delta,B-=delta"})
    return delta.detach()


def decisions(features,w,delta):
    out=logits(features,w,delta)
    margin=(out[:,0]-out[:,1]).reshape(-1,2)
    return (margin[:,0]-margin[:,1]).detach().cpu()


def main():
    torch.manual_seed(17)
    tok,model,w,ids=load()
    train,seen=supervised(41079,16)
    if not CHECKPOINT.exists():
        x=hidden(tok,model,train)
        fit(x,w,ids)
    delta=load_file(str(CHECKPOINT))["delta"].to(w.device)
    checksum_id=checksum(CHECKPOINT)
    print("checkpoint",checksum_id,flush=True)
    def margins(x):
        return {k:decisions(x,w,d) for k,d in [("base",torch.zeros_like(delta)),("sft",delta)]}
    for step,seed,n,transfer in [("probe",715,16,False),("shift",90139,16,True)]:
        dest=Path(step+".accuracy")
        if dest.exists():
            continue
        inputs,ids_set=supervised(seed,n,transfer)
        assert not (seen & ids_set)
        values=margins(hidden(tok,model,inputs))
        # Tied scores get no credit in the labelled offline diagnostic.
        flags={k:(m>0).int().tolist() for k,m in values.items()}
        report={"parent":PARENT,"checkpoint":checksum_id,"seed":seed,"n":len(inputs)//2,
                "train_sha":sha(json.dumps(train)),"train_count":len(train),
                "correct":{k:sum(v) for k,v in flags.items()},
                "ties":{k:int((m==0).sum()) for k,m in values.items()},
                "fixes":sum(a<b for a,b in zip(*flags.values())),
                "losses":sum(a>b for a,b in zip(*flags.values()))}
        dest.write_text(json.dumps(report,indent=2)+"\n")
        print(step,report,flush=True)
    for src in sorted(Path(".").glob("*.choices")):
        dest=src.with_suffix(".decision")
        if dest.exists():
            continue
        inputs=get(src)["inputs"]
        values=margins(hidden(tok,model,inputs))
        info={"parent":PARENT,"checkpoint":checksum_id,"input_sha":checksum(src),
              "margin":{k:m.tolist() for k,m in values.items()}}
        dest.write_text(json.dumps(info))
        print(src,"done",flush=True)


if __name__=="__main__":
    main()

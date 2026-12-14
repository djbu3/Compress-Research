"""Greedy selection from a fixed global lexicon using the pinned Gemma output rows."""
from pathlib import Path
import json
import torch
from jobs import get
from name_base import load,hidden,checksum,PARENT


def main():
    torch.manual_seed(17)
    vocab=get("vocab.json")
    tok,model,w,ids=load()
    seq=[tok.encode(y,add_special_tokens=False) for y in vocab]
    # With distinct first tokens, a trie forces every later choice including EOS.
    assert len(set(ids))==len(vocab) and [s[0] for s in seq]==ids
    assert all(tok.decode(t)==y for t,y in zip(seq,vocab,strict=True))
    x=hidden(tok,model,get("names.inputs"))
    z=30*torch.tanh((x@w.T)/30)
    assert torch.isfinite(z).all()
    top=z.topk(2,dim=1)
    winners=torch.where(top.values[:,0]==top.values[:,1],-1,top.indices[:,0])
    receipt=dict(parent=PARENT,seed=17,rows=ids,names=len(vocab),token_lengths=list(map(len,seq)),
                 input_sha=checksum(Path("names.inputs")),vocab_sha=checksum(Path("vocab.json")),
                 template_sha=checksum(Path("/model/chat_template.jinja")))
    Path("names.decision").write_text(json.dumps(dict(receipt=receipt,winners=winners.tolist())))


if __name__=="__main__":
    main()

"""Blind forward passes for the natural ablation. No training or scores on this host."""
from pathlib import Path
import json
import torch
from latent_base import checksum,load,PARENT
from latent_forward import probe,DEPTHS,tokenize
from jobs import sha,get


@torch.inference_mode()
def main():
    torch.manual_seed(17)
    tok,model,w,ids=load()
    names=("recall","apply","empty_recall","empty_apply")
    receipt=dict(model=PARENT,layers=list(DEPTHS),binary_rows=ids,seed=17,
                 tokenizer=checksum(Path("/model/tokenizer.json")),template=checksum(Path("/model/chat_template.jinja")),
                 files={p:checksum(Path(p)) for p in ("external_forward.py","latent_forward.py","latent_base.py","jobs.py")},
                 inputs={},outputs={})
    for name in names:
        path=Path(name+".inputs")
        receipt["inputs"][name]=checksum(path)
        items=get(path)
        if name.startswith("empty_"):
            # These newly constructed controls were never presented to vLLM.
            assert all(h is None for p,h in items)
            tokens=[tok.apply_chat_template([{"role":"system","content":s},{"role":"user","content":u}],
                           add_generation_prompt=True,enable_thinking=False,tokenize=True,return_dict=False)
                    for (s,u),_ in items]
            receipt[name+"_tokens"]=sha(json.dumps(tokens))
        else:
            tokens=tokenize(tok,items)
        assert max(map(len,tokens))<model.config.max_position_embeddings
        probe(name,tokens,tok,model,w,ids)
        receipt["outputs"][name]=checksum(Path(name+".npz"))
    Path("external.json").write_text(json.dumps(receipt,indent=2))


if __name__=="__main__":
    main()

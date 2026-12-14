"""Local evaluation of complementary role training. No labels come from model inference."""
import hashlib
import json
from pathlib import Path
from collections import Counter
import numpy as np
from jobs import get
from mechanism_score import interval


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def summarize(signs,labels,per_block):
    gold=np.asarray(labels).reshape(-1,2,2)*2-1
    assert np.all(gold[:,:,0]==-gold[:,:,1])
    results={}
    pairs={}
    for mode,s in signs.items():
        pred=np.array(s).reshape(gold.shape)
        assert np.isin(pred,[-1,0,1]).all()
        right=pred==gold
        exact=right.all(axis=1).astype(int)
        results[mode]=dict(scenes=len(exact),outputs=pred.size,
            ties=int((pred==0).sum()),event_items=int(right[:,:,0].sum()),
            state_items=int(right[:,:,1].sum()),event_exact=int(exact[:,0].sum()),
            state_exact=int(exact[:,1].sum()),pairs=len(exact)*2,
            inconsistent_or_tied=int(((pred.sum(axis=2)!=0)|(pred==0).any(axis=2)).sum()))
        pairs[mode]=exact
    effects={}
    for mode,old in [("ce","base"),("paired","base"),("paired","ce")]:
        for idx,name in enumerate(("event","state")):
            effects[mode+"-"+old+"/"+name]=pairs[mode][:,idx]-pairs[old][:,idx]
    for mode in signs:
        effects[mode+"_state-base_complement"]=pairs[mode][:,1]-pairs["base"][:,0]
    return dict(scores=results,paired={k:dict(fixes=int((v>0).sum()),losses=int((v<0).sum()),
                **interval(v.reshape(-1,per_block).mean(axis=1))) for k,v in effects.items()})


def run(root):
    receipt=root/"pair_receipt.json"
    info=get(receipt)
    assert info["train_sha"]==digest(root/"train.inputs")
    assert info["train_label_sha"]==digest(root/"train.labels")
    assert info["rows"]==[26915,7018]
    out={"receipt":info}
    for name,per_block in (("fresh",8),("transfer",4)):
        r=get(root/(name+".decision"))
        assert r["input_sha"]==digest(root/(name+".inputs"))
        assert r["receipt_sha"]==digest(receipt)
        out[name]=summarize(r["signs"],get(root/(name+".labels")),per_block)
        out[name]["source_sha"]=r["input_sha"]
        out[name]["evaluation_sha"]=digest(root/(name+".labels"))
    return out


if __name__=="__main__":
    print(json.dumps(run(Path("pair")),indent=2))

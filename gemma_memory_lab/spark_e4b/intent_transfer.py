"""A separate transfer panel. Verify all three persisted updates without changing them."""
from pathlib import Path
import json
import torch
from safetensors.torch import load_file
from pair_base import load,hidden,checksum,PARENT
from readout_train import gap
from jobs import get


def main():
    torch.manual_seed(17)
    receipt=get("readout_receipt.json")
    tok,model,w,ids=load()
    assert ids==receipt["rows"] and receipt["parent"]==PARENT
    heads={"base":torch.zeros_like(w[0])}
    for key,f in receipt["files"].items():
        assert checksum(Path(f["file"]))==f["sha256"]
        if key!="question":
            heads[key]=load_file(f["file"])["delta"].to(w.device)
    inputs=get("intent.inputs")
    assert len(inputs)==320
    x=hidden(tok,model,inputs).reshape(160,2,-1)
    gaps={}
    for name,d in heads.items():
        z=gap(x,w,d)
        assert torch.isfinite(z).all()
        gaps[name]=z.tolist()
    Path("intent.decision").write_text(json.dumps(dict(input_sha=checksum(Path("intent.inputs")),
                  receipt_sha=checksum(Path("readout_receipt.json")),gaps=gaps)))


if __name__=="__main__":
    main()

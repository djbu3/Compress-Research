"""Apply all three frozen decision rules to the same Gemma-generated natural candidates."""
import json
from pathlib import Path
import torch
from safetensors.torch import load_file
from pair_base import load,hidden,logits,checksum
from jobs import sha,get


def main():
    torch.manual_seed(17)
    tok,model,w,ids=load()
    inputs=get("natural.inputs")
    receipt=get("pair_receipt.json")
    assert ids==receipt["rows"] and len(inputs)==202
    x=hidden(tok,model,inputs)
    heads={"base":torch.zeros_like(w[0])}
    for mode,obj in receipt["files"].items():
        assert checksum(Path(obj["file"]))==obj["sha256"]
        heads[mode]=load_file(obj["file"])["delta"].to(w.device)
    values={}
    for mode,d in heads.items():
        v=logits(x,w,d)
        assert torch.isfinite(v).all()
        values[mode]=torch.sign(v[:,0]-v[:,1]).int().tolist()
    Path("natural.decision").write_text(json.dumps({
        "input_sha":sha(Path("natural.inputs").read_text()),
        "receipt_sha":checksum(Path("pair_receipt.json")),"signs":values}))


if __name__=="__main__":
    main()

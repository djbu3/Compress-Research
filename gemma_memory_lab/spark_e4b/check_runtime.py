"""Verify a private local Gemma installation, offline, against the pinned receipt."""
from pathlib import Path
from hashlib import file_digest
from math import prod
import argparse
import json
import struct


def verify(folder,receipt):
    for name,expected in receipt["hashes"].items():
        with (folder/name).open("rb") as f:
            if file_digest(f,"sha256").hexdigest()!=expected:
                raise ValueError(f"Checkpoint changed: {name}")
    cfg=json.loads((folder/"config.json").read_text())
    with (folder/"model.safetensors").open("rb") as f:
        hdr=json.loads(f.read(struct.unpack("<Q",f.read(8))[0]))
    weights=[(k,x) for k,x in hdr.items() if k!="__metadata__"]
    assert set(x['dtype'] for _,x in weights)=={'BF16'}
    assert cfg['architectures']==['Gemma4ForConditionalGeneration']
    print(receipt["model"],receipt["revision"])
    print("BF16 elements",sum(prod(x['shape']) for _,x in weights))
    print("language model",sum(prod(x['shape']) for k,x in weights if k.startswith("model.language_model.")))
    for k in ("num_hidden_layers","hidden_size","hidden_size_per_layer_input","vocab_size","max_position_embeddings"):
        print(k,cfg["text_config"][k])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    args=p.parse_args()
    verify(args.folder,json.loads(Path(__file__).with_name("receipt.json").read_text()))

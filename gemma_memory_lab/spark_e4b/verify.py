"""Verify the locally staged checkpoint against the public repository revision."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request


def verify(folder, model, revision, names):
    url=f"https://huggingface.co/api/models/{model}/revision/{revision}?blobs=true"
    with urllib.request.urlopen(url, timeout=60) as f:
        remote=json.load(f)
    assert remote["sha"] == revision and remote["id"] == model
    expected={x['rfilename']:x for x in remote["siblings"]}
    hashes={}
    for name in names:
        info=expected[name]
        path=folder/name
        assert path.stat().st_size == info["size"]
        sha=hashlib.sha256()
        git=hashlib.sha1(f"blob {info['size']}\0".encode())
        with path.open("rb") as f:
            for piece in iter(lambda:f.read(1<<22),b""):
                sha.update(piece)
                if "lfs" not in info:
                    git.update(piece)
        if "lfs" in info:
            assert sha.hexdigest()==info["lfs"]["sha256"], name
        else:
            assert git.hexdigest()==info["blobId"], name
        hashes[name]=sha.hexdigest()
    return dict(model=model,revision=revision,hashes=hashes)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("model")
    p.add_argument("revision")
    args=p.parse_args()
    names=sorted(x.name for x in args.folder.iterdir()
                 if x.suffix in {".safetensors",".json",".jinja",".txt"} and x.name!="README.txt")
    assert "config.json" in names and "tokenizer.json" in names and any(n.endswith(".safetensors") for n in names)
    print(json.dumps(verify(args.folder,args.model,args.revision,names),indent=2))

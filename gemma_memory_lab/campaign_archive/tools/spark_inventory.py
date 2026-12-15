"""Read-only inventory of the two campaign roots and the two other model snapshots.
Run on the authorized Spark. Writes no hostnames, account names or absolute paths.
"""
import hashlib
import json
from pathlib import Path
import sys

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(8*1024**2),b""):
            h.update(block)
    return h.hexdigest()

def inventory():
    home=Path.home()
    study=home/"gemma4lab_1214_1411"
    judge=home/".cache/huggingface/hub/models--nvidia--Qwen3.8-27B-NVFP4/snapshots/482ca0f3832238542f8f5295dde86b5f22711d80"
    for key,root in (("spark",study),("precursor",home/"gemma_lab_20261214"),
                     ("reader",home/"locomo_1213/model"),("judge",judge)):
        if not root.is_dir():
            raise FileNotFoundError(key)
        for path in sorted(root.rglob("*")):
            if path.is_file():
                if path.is_symlink() and key!="judge":
                    raise ValueError("Inspect unexpected link separately")
                rel=path.relative_to(root).as_posix()
                if key in ("reader","judge") and path.suffix not in (".safetensors",".json",".txt",".jinja",".model",".md"):
                    continue
                stat=path.stat()
                digest=sha(path)
                if stat.st_size!=path.stat().st_size or stat.st_mtime_ns!=path.stat().st_mtime_ns:
                    raise ValueError("Changed during read")
                yield [key,rel,stat.st_size,digest]

if __name__=="__main__":
    for row in inventory():
        print(json.dumps(row),flush=True)

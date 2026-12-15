"""Preserve non-textual job status, console aggregate copies and the early overview."""
from pathlib import Path
import json
import sys
from bundles import pack
from snapshot import STUDY


def main(root):
    contents = {}
    for origin,folder in [("host",root/"lab"/STUDY),("spark",root/"spark"),("precursor",root/"precursor")]:
        for p in folder.glob("[grj]/*.progress"):
            values=json.loads(p.read_bytes())
            assert set(values)<={"done","invalid"} and all(isinstance(n,int) for n in values.values())
            contents[origin+"/"+str(p.relative_to(folder))]=p
    for f in ("order.interrupted","r_partial_attempt"):
        p=root/"spark"/f
        assert list(json.loads(p.read_bytes()))==["done"]
        contents["spark/"+f]=p
    for p in (root/"spark").rglob("*"):
        if p.is_file() and not p.stat().st_size and not p.suffix:
            contents["spark/"+str(p.relative_to(root/"spark"))]=p
    for name in ("overview.tmp","latent_tmp.out","private_chrono.out","private_replay_pivotal.out",
                 "private_replay_transport.out"):
        contents["host/"+name]=root/"lab"/STUDY/name
    assert len(contents)==232
    pack("intermediate",{"intermediate/"+k:v for k,v in contents.items()})


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())

"""Exact free-response controlled results. No labelled choices in these prompts."""
import argparse
from collections import Counter
import json
from board import identity
from controlled import cases, inputs, score
from jobs import get


def compare(modes,transfer):
    base=None
    seed=90139 if transfer else 715
    prefix="transfer_" if transfer else "probe_"
    data={}
    for mode in modes:
        tag=prefix+mode
        identity("g",tag)
        assert get("g/"+tag+".job")["inputs"]==inputs(seed,16,mode,transfer)
        row,flags=score(tag,seed,16,transfer)
        if base is None:
            base=flags
        row.update(fixes=sum(a<b for a,b in zip(base,flags,strict=True)),
                   losses=sum(a>b for a,b in zip(base,flags,strict=True)))
        data[mode]=row
    return data


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("modes",nargs="+")
    p.add_argument("--transfer",action="store_true")
    args=p.parse_args()
    print(json.dumps(compare(args.modes,args.transfer),indent=2))

"""Blind validation inputs and unchanged reader outputs in canonical order."""
from pathlib import Path
import random
from board import identity
from jobs import get,result,sha
from independent import ARMS,SEED,ROOT
from natural_ops import save
from intent import forms

JOB="6dfb2056b12d2fde44beece85f17c3b4ad423f597f27ea9e87a659a5b3f04da7"
FEATURES=("recall","apply","empty_recall","empty_apply")


def collect():
    rows=get(ROOT/"rows.json")
    assert len(rows)==160
    order=[(i,k) for i in range(len(rows)) for k in ARMS]
    random.Random(SEED).shuffle(order)
    assert [[i,k] for i,k in order]==get(ROOT/"order.json")
    identity("g","external")
    assert sha(Path("g/external.job").read_text())==JOB
    inputs=get("g/external.job")["inputs"]
    outputs=result("g","external")
    lookup=dict(zip(order,inputs,strict=True))
    preds=dict(zip(order,outputs,strict=True))
    payload={k:[] for k in FEATURES}
    for i,r in enumerate(rows):
        prompts=forms(r,lookup[i,"recall"][1])
        for k in FEATURES:
            if k in ARMS:
                assert lookup[i,k]==prompts[k]
            payload[k].append([prompts[k],preds[i,k]["tokens_sha"] if k in ARMS else None])
    return rows,{k:[preds[i,k] for i in range(len(rows))] for k in ARMS},payload


if __name__=="__main__":
    root=Path("external")
    root.mkdir(exist_ok=True)
    for k,v in collect()[2].items():
        save(root/(k+".inputs"),v)

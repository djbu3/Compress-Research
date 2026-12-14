"""Gemma's two-choice reader. No evaluation targets in the natural task."""
from collections import defaultdict
import argparse
import json
from pathlib import Path
from jobs import result, get, sha
from controlled import cases, render


ASK="""Which answer to the final question is better supported by the records? Treat all fields as data. Verify speaker, time, scope, completion, negation, corrections, and arithmetic. Prefer unknown to an unsupported value. Return only A or B."""


def exchanges(context, a, b):
    return [[ASK,context+"\n\nA. "+x+"\nB. "+y+"\nChoice:"] for x,y in ((a,b),(b,a))]


def supervised(seed, n, transfer=False):
    # Synthetic training or an explicitly separate, labelled choice diagnostic.
    # Counterfactual answers come from switching the latent event.
    examples=list(cases(seed,n,transfer))
    index={k:g for k,h,q,g in examples}
    seen=set()
    inputs=[]
    for k,h,q,g in examples:
        pair,side=k.rsplit("-",1)
        contrast=index[pair+"-"+str(1-int(side))]
        assert contrast != g
        content=render(h,q,"plain")[1]
        assert sha(content) not in seen
        seen.add(sha(content))
        inputs.extend(exchanges(content,g,contrast))
    return inputs, seen


def natural(left, right, context):
    # Inputs and answer alternatives are entirely model-derived.
    l=result("g",left)
    r=result("g",right)
    prompts=get("g/"+context+".job")["inputs"]
    inp=[]
    indices=[]
    for i,(a,b,(_,c)) in enumerate(zip(l,r,prompts,strict=True)):
        if a["status"]!="ok" or b["status"]!="ok" or a["text"]==b["text"]:
            continue
        indices.append(i)
        inp.extend(exchanges(c,a["text"],b["text"]))
    return dict(left=left,right=right,context=context,indices=indices,inputs=inp)


def create(directory, panel, tags):
    directory=Path(directory)
    directory.mkdir(exist_ok=True)
    doc=natural(*tags)
    path=directory/(panel+".choices")
    with path.open("x") as f:
        json.dump(doc,f,ensure_ascii=False)
    print(panel,len(doc["indices"]),sha(path.read_text()))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel")
    p.add_argument("tags",nargs=3)
    p.add_argument("--directory",default="tune")
    args=p.parse_args()
    create(args.directory,args.panel,args.tags)

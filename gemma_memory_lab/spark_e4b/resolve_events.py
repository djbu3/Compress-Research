"""Event identity, quantity and relevance are separate operations on public records."""
import argparse
from collections import Counter,defaultdict
from statistics import mean
import random
import re
import json
from discovery import SYS,INT,stories,domains,grounded,prompts
from discovery_score import parse
from execute import answer,integer
from jobs import submit,result,get
from board import identity
from mechanism_score import interval


def factors(lines,question):
    days,places=domains(lines)
    who=re.search(r"did (\w+) actually",question)[1]
    history="\n".join(lines)+"\n"
    out={"mention":[SYS+" Output one pair per line as the day number followed by one depot name. "
                    "Do not filter. Include every proposed, hoped-for, uncompleted or completed depot mention.",
                    history+"Transcribe every date and depot combination discussed, including plans."],
         "word":[*prompts(lines,question)["inventory"]],
         "direct":[SYS+INT,history+question]}
    for d,place in sorted(grounded(lines)):
        anchor=f"at the {place} depot on July {d}"
        out[d,place,"applicable"]=[SYS+" Reply YES or NO only.",
                               history+f"Did {who} actually drop off boxes {anchor}?"]
        out[d,place,"amount"]=[SYS+INT,history+f"How many boxes were mentioned {anchor}, "
                                 "regardless of who spoke or whether the delivery happened?"]
        out[d,place,"joint"]=prompts(lines,question)[d,place]
    return out


def plan(n=32):
    data=stories(n,431025)
    seq=[]
    for i,c in enumerate(data):
        inputs=factors(c.messages,c.question)
        seq.extend((i,k,v) for k,v in inputs.items())
    random.Random(431026).shuffle(seq)
    assert len({tuple(p) for i,k,p in seq})==len(seq)==n*4*21
    return data,seq


def labels(c):
    idx=0
    out={}
    for k,ref in enumerate(c.registry):
        idx+=1+int(k%2 and c.mode.startswith("elliptical"))
        line=c.messages[idx-1]
        unit=re.search(r"(one|\d+) box",line)[1]
        qty=int(unit) if unit!="one" else 1
        kind="positive" if c.weight[ref] else "plan" if "hoped" in line else "other"
        assert not c.weight[ref] or qty==c.weight[ref]
        out[ref]=kind,qty
    return out


def score(role):
    data,seq=plan(4 if role=="luna" else 32)
    ps=[v for i,k,v in seq]
    if role=="luna":
        from luna import suite
        from luna_score import answers
        assert ps==suite("factors")
        rows=answers("factors")
    else:
        identity("g","factors")
        assert get("g/factors.job")=={"seed":17,"inputs":ps}
        rows=result("g","factors")
    by=defaultdict(dict)
    for (i,k,p),r in zip(seq,rows,strict=True):
        by[i][k]=r
    cells=defaultdict(Counter)
    diagnostic=defaultdict(Counter)
    effects=defaultdict(lambda:defaultdict(list))
    for i,c in enumerate(data):
        v=by[i]
        keys=grounded(c.messages)
        assert keys==set(c.registry)
        days,sites=domains(c.messages)
        roster={k:parse(v[k],{(d,a) for d in days for a in sites})[0] for k in ("mention","word")}
        for k,x in roster.items():
            diagnostic[k].update(n=1,exact=int(x==keys),invalid=int(x is None))
        joint={}
        separated={}
        for (d,p),(kind,qty) in labels(c).items():
            key=d,p
            a=answer(v[d,p,"applicable"])
            b=integer(v[d,p,"amount"])
            j=integer(v[d,p,"joint"])
            joint[key]=j
            factored=(b if a=="YES" else 0) if a in ("YES","NO") and b is not None else None
            separated[key]=factored
            diagnostic[kind].update(n=1,joint_correct=int(j==c.weight[key]),
                included_word=int(key in (roster["word"] or set())),included_mention=int(key in (roster["mention"] or set())),
                eligible_correct=int(a==("YES" if kind=="positive" else "NO")),amount_correct=int(b==qty),
                separated_correct=int(factored==c.weight[key]))
        def total(values,group):
            return sum(values[k] for k in group) if group is not None and all(values.get(k) is not None for k in group) else None
        outputs=dict(direct=integer(v["direct"]),joint=total(joint,keys),separate=total(separated,keys),
                     word=total(separated,roster["word"]),mention=total(separated,roster["mention"]))
        hit={k:int(x==sum(c.weight.values())) for k,x in outputs.items()}
        for k,x in outputs.items():
            for section in ("all",c.mode,"many" if c.multiple else "one","matched" if c.block<4 else "rest"):
                cells[section+"/"+k].update(n=1,correct=hit[k],invalid=int(x is None),
                    fixes=int(hit[k]>hit["direct"]),losses=int(hit[k]<hit["direct"]))
        for k in ("direct","joint","word","mention"):
            effects["separate-"+k][c.block].append(hit["separate"]-hit[k])
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),cells=cells,diagnostics=diagnostic,
           effects={k:dict(interval([mean(z) for z in v.values()]),fixes=sum(z.count(1) for z in v.values()),
                    losses=sum(z.count(-1) for z in v.values())) for k,v in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",choices=["g","luna"])
    args=p.parse_args()
    if args.score:
        print(json.dumps(score(args.score),indent=2))
    else:
        submit("g","factors",[v for i,k,v in plan()[1]])

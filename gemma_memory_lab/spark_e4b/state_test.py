"""Matched binary questions about observed actions and inferred remaining states."""
from collections import defaultdict,Counter
from statistics import mean
import argparse
import json
import re
import random
from jobs import submit
from setscope import generate,SYSTEM
from setscope_score import names
from execute import answer
from revision_score import collect
from mechanism_score import interval

SEED=350761


def queries(c):
    source,q=c.prompts["state"][1].rsplit("\n",1)
    pair=re.search(r"\(([a-z]+) and ([a-z]+)\)",source).groups()
    def test(label):
        if q.startswith("Which items"):
            return q.replace("Which items were","Was the "+label)
        return q.replace("Which lessons were","Was the "+label+" lesson")
    def ask(question,form):
        return [SYSTEM+" "+form,source+"\n"+question]
    both=" For each of "+pair[0]+" and "+pair[1]+", in this order, give YES or NO."
    fmt="Reply with two YES or NO decisions, separated by a comma."
    typed="Reply only with "+pair[0]+", "+pair[1]+", both separated by a comma, or NONE."
    return {"typed":ask(q,typed),
            "event_joint":ask(c.prompts["action"][1].splitlines()[-1]+both,fmt),
            "state_joint":ask(q+both,fmt),
            "event_0":c.prompts["first"],"event_1":c.prompts["second"],
            "state_0":ask(test(pair[0]),"Reply YES or NO only."),
            "state_1":ask(test(pair[1]),"Reply YES or NO only.")}


def make():
    trials=generate(seed=SEED,n=12)
    data=[(i,k,p) for i,c in enumerate(trials) for k,p in queries(c).items()]
    random.Random(SEED+1).shuffle(data)
    assert len({tuple(p) for i,k,p in data})==len(data)
    return trials,data


def predict(source,rows):
    pair=re.search(r"\(([a-z]+) and ([a-z]+)\)",source).groups()
    out={"typed":names(rows["typed"],frozenset(pair))}
    for task,accept in [("event","NO"),("state","YES")]:
        joint=[x.strip() for x in answer(rows[task+"_joint"]).split(",")]
        separate=[answer(rows[task+"_"+str(i)]) for i in range(2)]
        for method,v in (("joint",joint),("separate",separate)):
            good=len(v)==2 and set(v)<={"YES","NO"}
            out[task+"_"+method]=frozenset(x for x,z in zip(pair,v,strict=True) if z==accept) if good else None
    return out


def score(role):
    trials,data=make()
    if role=="luna":
        data=[x for x in data if x[0]//8 in (0,2,5,7)]
    from jobs import get,result
    from board import identity
    prompts=[p for _,_,p in data]
    if role=="luna":
        from luna import suite
        from luna_score import answers
        assert prompts==suite("states")
        rows=answers("states")
    else:
        identity(role,"states")
        assert get("g/states.job")=={"seed":17,"inputs":prompts}
        rows=result(role,"states")
    grouped=defaultdict(dict)
    for (i,k,p),r in zip(data,rows,strict=True):
        grouped[i][k]=r
    summary=defaultdict(Counter)
    effects=defaultdict(lambda:defaultdict(list))
    detector=Counter()
    for i,v in sorted(grouped.items()):
        c=trials[i]
        predicted=predict(c.prompts["state"][1],v)
        gold=frozenset(c.names)-c.moved
        hits={k:int(y==gold) for k,y in predicted.items()}
        detected=predicted["typed"] is None or predicted["typed"]!=predicted["event_separate"]
        detector.update(n=1,errors=1-hits["typed"],flagged=int(detected),
                        caught=int(detected and not hits["typed"]),
                        false_alarm=int(detected and hits["typed"]))
        for k,h in hits.items():
            for category in ("all",c.overlap,c.domain,c.representation):
                summary[category+"/"+k].update(n=1,correct=h,invalid=int(predicted[k] is None),
                    fixes=int(h>hits["typed"]),losses=int(h<hits["typed"]))
            for other in ("typed","state_separate","event_joint","state_joint"):
                effects[k+" vs "+other][c.block].append(h-hits[other])
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),groups=summary,
                detector=detector,effects={k:interval([mean(x) for i,x in sorted(v.items())])
                                            for k,v in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",choices=["luna","g"])
    args=p.parse_args()
    if args.score:
        print(json.dumps(score(args.score),indent=2))
    else:
        submit("g","states",[p for i,k,p in make()[1]])

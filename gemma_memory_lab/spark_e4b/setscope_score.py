"""Free responses and compositional set execution on the frozen transfer."""
from collections import Counter,defaultdict
from statistics import mean
import argparse
import json
import re
from board import identity
from jobs import get,result
from execute import answer
from mechanism_score import interval
from scope_score import forecast
from setscope import generate,inputs,plan


def names(row,universe):
    s=answer(row).casefold()
    if s=="none":
        return frozenset()
    parts=[x.strip() for x in s.split(",")]
    v=frozenset(parts)
    return v if v<=universe and len(v)==len(parts) else None


def execute(source,replies):
    # Parse the inventory from the public report, not the outcome annotation.
    pair=re.search(r"\(([a-z]+) and ([a-z]+)\)",source).groups()
    items=frozenset(pair)
    output={k:names(replies[k],items) for k in ("state","action","scope")}
    chosen=output["action"]
    output["complement"]=None if chosen is None else items-chosen
    votes=[answer(replies[k]) for k in ("first","second")]
    output["binary"]=None
    if all(s in {"YES","NO"} for s in votes):
        output["binary"]=frozenset(x for x,v in zip(pair,votes,strict=True) if v=="NO")
    return output


def collect_sets(role):
    identity(role,"setscope")
    cases=generate()
    assert get(f"{role}/setscope.job")=={"inputs":inputs(cases),"seed":17}
    values=defaultdict(dict)
    for (i,m),r in zip(plan(cases),result(role,"setscope"),strict=True):
        values[i][m]=r
    out=[]
    for i,c in enumerate(cases):
        source=c.prompts["state"][1].rsplit("\n",1)[0]
        predictions=execute(source,values[i])
        final=frozenset(c.names)-c.moved
        fail=sum(z["status"]!="ok" for z in values[i].values())
        correct={m:int(x==(c.moved if m=="action" else final)) for m,x in predictions.items()}
        out.append((c,predictions,correct,fail))
    return out


def summarize(role):
    groups=defaultdict(lambda:defaultdict(Counter))
    paired=defaultdict(lambda:defaultdict(list))
    conditions=defaultdict(Counter)
    totals=Counter()
    samples=[]
    for c,predictions,correct,fail in collect_sets(role):
        totals.update(n=1,outputs=5,worker_failures=fail)
        y=correct["state"]
        if c.overlap=="near":
            samples.append((c.block,c.axis,1-y))
        if c.overlap in ("near","far"):
            for name in ("all",c.representation,c.domain):
                paired["excess_near_penalty/"+name][c.block].append(
                    (y-correct["action"])*(2 if c.overlap=="far" else -2))
            if correct["action"]:
                conditions[c.overlap].update(n=1, state_correct=y,empty_error=int(predictions["state"]==frozenset()),
                                             same_as_action=int(predictions["state"]==c.moved))
        for k,hit in correct.items():
            for label in ("all",c.overlap,c.representation,c.domain,c.axis+"/"+c.overlap):
                groups[label][k].update(n=1,correct=hit,invalid=int(predictions[k] is None),
                                       fixes=int(hit>y),losses=int(hit<y))
                paired[k+"-state/"+label][c.block].append(hit-y)
    return dict(total=totals,groups=groups,if_action_correct=conditions,forecast=forecast(samples),
                effects={k:interval([mean(v) for i,v in sorted(d.items())]) for k,d in paired.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","r"])
    print(json.dumps(summarize(p.parse_args().role),indent=2))

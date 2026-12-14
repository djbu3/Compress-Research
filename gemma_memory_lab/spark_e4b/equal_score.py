"""Test whether equal-answer partitions reveal dependence on the number of operands."""
import json
import argparse
from collections import Counter,defaultdict
from statistics import mean
from mechanism_score import interval
from revision_score import collect
from execute import integer,answer
from equal_total import make,public


def decisions(source,replies):
    start,fees=public(source)
    used=integer(replies["used"])
    votes=[answer(replies[str(i)]) for i in range(3)]
    ok=all(v in {"YES","NO"} for v in votes)
    bits=tuple(v=="YES" for v in votes) if ok else None
    out={"balance":integer(replies["balance"]),"used":used,
         "subtract":start-used if used is not None else None,
         "binary":start-sum(x for x,b in zip(fees,bits,strict=True) if b) if ok else None}
    if "clean" in replies:
        out["clean"]=integer(replies["clean"])
    return out,bits


def score(role):
    name="partition" if role=="g" else "partition_screen"
    cases=make(name)
    rows=collect(role,cases,name)
    groups=defaultdict(Counter)
    by=defaultdict(dict)
    context={}
    for c,r in zip(cases,rows,strict=True):
        by[c.block,c.size][c.task]=r
        if c.task=="balance":
            context[c.block,c.size]=c
    evidence=defaultdict(dict)
    errors=defaultdict(Counter)
    for key,d in by.items():
        c=context[key]
        out,bits=decisions(c.prompt,d)
        total=sum(a for a,b in zip(c.charges,c.applies,strict=True) if b)
        hits={k:int(val==(total if k=="used" else c.initial-total)) for k,val in out.items()}
        valid=out["balance"] is not None
        evidence[c.block][c.size]=hits
        if c.size in (1,2):
            assert total==max(c.charges)
        for m,hit in hits.items():
            labels=[str(c.size),c.axis]
            if m!="clean":
                labels.append("all")
            for cat in labels:
                groups[cat+"/"+m].update(n=1,correct=hit,invalid=int(out[m] is None),
                    fixes=int(hit>hits["balance"]),losses=int(hit<hits["balance"]))
        err=errors[str(c.size)]
        err.update(cases=1,exact_mask=int(bits==c.applies),invalid_mask=int(bits is None),
                   right_total_wrong_set=int(bits!=c.applies and hits["binary"]),
                   balance_wrong_mask_right=int(not hits["balance"] and bits==c.applies),
                   unchanged_error=int(not hits["balance"] and out["balance"]==c.initial))
    effects=defaultdict(list)
    for i,d in sorted(evidence.items()):
        assert set(d)=={0,1,2,3}
        gap={k:d[1][k]-d[2][k] for k in d[1]}
        for name,v in gap.items():
            effects["one_minus_two/"+name].append(v)
        for m in ("clean","used","binary"):
            effects["extra_drop_vs/"+m].append(gap["balance"]-gap[m])
        for method in ("binary","subtract"):
            effects[method+"-balance"].append(mean(x[method]-x["balance"] for x in d.values()))
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),groups=groups,
                diagnostic=errors,effects={k:interval(v) for k,v in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["luna","g"])
    print(json.dumps(score(p.parse_args().role),indent=2))

"""Exploratory after the primary scoring. Never alters a registered answer."""
from collections import Counter,defaultdict
import json
import re
from jobs import result
from scope_score import collect_scope
from scope_test import make,plan
from report_swap import generate
from execute import integer
from board import identity


def balances():
    data=collect_scope("g")
    groups=defaultdict(Counter)
    texts={i:r["text"] for (i,m),r in zip(plan(make()),result("g","scope"),strict=True) if m=="balance"}
    for i,(c,v,s,f) in enumerate(data):
        x=v["balance"]
        k=c.overlap
        if s["balance"]:
            error="correct"
        elif x is None:
            error="invalid"
        elif x==c.initial:
            error="unchanged"
        elif x==v["sum"]:
            error="same_as_subtotal_answer"
        elif c.initial-x in c.amounts:
            error="single_debit"
        elif c.initial-x==sum(c.amounts):
            error="double"
        else:
            error="other"
        groups[k][error]+=1
        if x is None:
            # Only an explicit trailing result to an equation is recoverable.
            m=re.search(r"=\s*(\d+)\s*[.!*]*$",texts[i])
            if m:
                target=c.initial-sum(a for a,yes in zip(c.amounts,c.applies,strict=True) if yes)
                groups[k]["equation"]+=1
                groups[k]["correct_equation"]+=int(int(m[1])==target)
    return groups


def swaps():
    identity("g","swap")
    out=defaultdict(Counter)
    seen=defaultdict(dict)
    for c,r in zip(generate(),result("g","swap"),strict=True):
        seen[c.block,c.axis,c.layout,c.aligned][c.task]=(c,integer(r))
    for (_,axis,layout,aligned),values in seen.items():
        c,y=values["balance"]
        a,fee=values["fee"]
        initial=int(re.search(r"is (\d+) points",c.prompt[1])[1])
        correct=int(y==c.gold())
        hit=int(fee is not None and initial-fee==c.gold())
        d=out[axis+"/"+layout+"/"+("shared" if layout=="project" else "aligned" if aligned else "crossed")]
        d.update(n=1,direct=correct,fee_then_subtract=hit,fixes=int(hit>correct),losses=int(hit<correct))
        if "report" in values:
            meta,b=values["report"]
            if fee==a.gold() and b==meta.gold():
                d.update(both_probes_right=1,still_wrong=1-correct,
                         other_charge=int(y==initial-c.other))
    return out


if __name__=="__main__":
    print(json.dumps(dict(scope=balances(),swaps=swaps()),indent=2))

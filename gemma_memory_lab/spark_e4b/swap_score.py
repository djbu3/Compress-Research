"""Paired metadata swap analysis. Projection answers reused, never duplicated as samples."""
import argparse
from collections import Counter,defaultdict
import json
from jobs import get,result
from board import identity
from report_swap import generate
from execute import integer
from mechanism_score import interval


def summarize(role):
    cases=generate()
    identity(role,"swap")
    assert get(f"{role}/swap.job")=={"seed":17,"inputs":[c.prompt for c in cases]}
    rows=result(role,"swap")
    scores=defaultdict(Counter)
    pairs=defaultdict(dict)
    for c,r in zip(cases,rows,strict=True):
        v=integer(r)
        hit=int(v==c.gold())
        place="shared" if c.layout=="project" else ("aligned" if c.aligned else "crossed")
        key="/".join((c.axis,c.task,c.layout,place))
        scores[key].update(n=1,correct=hit,invalid=int(v is None))
        if not hit:
            alt=c.total-c.other if c.task=="balance" else (c.other if c.gold()==c.amount else c.amount)
            if v is None:
                k="unparsed"
            elif v==alt:
                k="other_event"
            elif c.task=="balance" and v==c.total-c.amount-c.other:
                k="double"
            else:
                k="other"
            scores[key][k]+=1
        pairs[c.block,c.axis,c.task][c.layout,c.aligned]=(v,hit)
    contrasts=defaultdict(list)
    tracking=defaultdict(Counter)
    for (i,axis,task),d in sorted(pairs.items()):
        prefix=axis+"/"+task+"/"
        effects={}
        for layout in ("log","event_first"):
            a,x=d[layout,True]
            b,y=d[layout,False]
            effects[layout]=x-y
            contrasts[prefix+layout+"/aligned-crossed"].append(x-y)
            tracking[prefix+layout].update(n=1,both_correct=x*y,valid=int(None not in (a,b)),
                        changed=int(a!=b and None not in (a,b)),fixes=int(x<y),losses=int(x>y))
            if task!="report":
                for aligned,label in ((True,"aligned"),(False,"crossed")):
                    contrasts[prefix+"project-"+layout+"/"+label].append(d["project",True][1]-d[layout,aligned][1])
        contrasts[prefix+"change_in_penalty/log-event_first"].append(effects["log"]-effects["event_first"])
        for aligned,label in ((True,"aligned"),(False,"crossed")):
            contrasts[prefix+"event_first-log/"+label].append(d["event_first",aligned][1]-d["log",aligned][1])
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),groups=scores,tracking=tracking,
                effects={k:dict(fixes=v.count(1),losses=v.count(-1),**interval(v))
                         if "change_in_penalty" not in k else interval(v) for k,v in contrasts.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","r"])
    print(json.dumps(summarize(p.parse_args().role),indent=2))

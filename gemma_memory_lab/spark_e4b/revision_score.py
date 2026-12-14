"""Exact set, executed total and direct-answer scores with paired error attribution."""
from collections import Counter,defaultdict
from statistics import mean
import argparse
import json
from jobs import get,result
from board import identity
from luna_score import answers
from mechanism_score import interval
from revisions import amount_map,answer,make


def collect(role,cases,name):
    if role=="luna":
        from luna import suite
        assert [c.prompt for c in cases]==suite(name)
        rows=answers(name)
    else:
        identity(role,name)
        assert get(f"{role}/{name}.job")=={"seed":17,"inputs":[c.prompt for c in cases]}
        rows=result(role,name)
    return rows


def summarize(cases,rows):
    stats=defaultdict(Counter)
    effects=defaultdict(dict)
    data={}
    for c,r in zip(cases,rows,strict=True):
        fees=amount_map(c.prompt)
        assert len(fees)==12
        total=lambda ids:sum(fees[k] for k in ids) if ids is not None else None
        gold=total(c.gold)
        old=total(c.obsolete)
        assert gold!=old
        x=answer(c.prompt,c.task,r)
        outcomes=[(c.task,x,gold,old)] if c.task=="sum" else [
            ("codes",x,c.gold,c.obsolete),("execute",total(x),gold,old)]
        for task,val,target,other in outcomes:
            label=c.layout+"/"+c.history+"/"+task
            ok=int(val==target)
            data[c.block,label]=val,ok
            stats[label].update(n=1,correct=ok,invalid=int(val is None),
                                exact_opposite=int(val==other))
    twins=defaultdict(Counter)
    def compare(i,left,right):
        a,b=data[i,left][1],data[i,right][1]
        effects[left+" vs "+right][i]=a-b
    for i in sorted({c.block for c in cases}):
        for task in ("sum","codes","execute"):
            for rep in ("arrival","grouped"):
                aligned=rep+"/aligned/"+task
                crossed=rep+"/crossed/"+task
                compare(i,aligned,crossed)
                a,x=data[i,aligned]
                b,y=data[i,crossed]
                twins[rep+"/"+task].update(n=1,changed=int(a!=b and None not in (a,b)),
                         both_valid=int(None not in (a,b)),both_correct=x*y)
                for h in ("aligned","crossed"):
                    full=rep+"/"+h+"/"+task
                    compare(i,"folded/shared/"+task,full)
                    compare(i,"folded/shared/execute",rep+"/"+h+"/sum")
                    if rep=="grouped":
                        compare(i,full,"arrival/"+h+"/"+task)
        for prefix in ("arrival/aligned","arrival/crossed","grouped/aligned","grouped/crossed","folded/shared"):
            compare(i,prefix+"/execute",prefix+"/sum")
    out={}
    for name,values in effects.items():
        delta=list(values.values())
        out[name]=dict(fixes=delta.count(1),losses=delta.count(-1),**interval(delta))
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),groups=stats,twins=twins,paired=out)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["luna","g"])
    args=p.parse_args()
    cases=make()
    print(json.dumps(summarize(cases,collect(args.role,cases,"revisions")),indent=2))

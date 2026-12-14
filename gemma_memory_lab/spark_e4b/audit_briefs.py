"""Structural audit of simple numeric citations. Does not score entailment."""
import json
import re
from jobs import get,result


def audit(v,b):
    refs=re.findall(r"\[([\d, ]+)\]",b["text"])
    group={int(w) for m in refs for w in re.findall(r"\d+",m)}
    return len(group),len(group-set(v["arms"]["linked"]))


def report():
    data=get("dev.json")
    ts=get("dev_targets.json")
    briefs=result("g","dev_distill_linked_0")
    out={}
    for name in ("locomo","longmemeval"):
        pairs=[audit(v,b) for v,b,t in zip(data,briefs,ts,strict=True) if t["benchmark"]==name]
        out[name]={"n":len(pairs),"with_numeric_citations":sum(n>0 for n,_ in pairs),
                   "with_unknown_citations":sum(f>0 for _,f in pairs),
                   "distinct_within_item":sum(n for n,_ in pairs),
                   "unavailable":sum(f for _,f in pairs)}
    return out


if __name__=="__main__":
    print(json.dumps(report(),indent=2))

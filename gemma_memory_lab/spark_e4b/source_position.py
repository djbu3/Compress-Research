"""An exploratory, paired lexical test. This diagnostic never reads natural references."""
from collections import Counter,defaultdict
from statistics import mean
import json
from transport_score import collect,sources
from jobs import get
from witnesses import terms


def contents(text,row):
    body=text.rsplit("\n\nQuestion: ",1)[0]
    chunks=body.split("\nConversation reported ")
    assert not chunks[0] and len(chunks)==row["sessions"]+1
    return [s.split("\n",1)[1].rstrip("\n") for s in chunks[1:]]


def effect(sections,question,a,b):
    exclude=set(terms(question))
    loc=defaultdict(set)
    for i,text in enumerate(sections):
        for w in set(terms(text))-exclude:
            loc[w].add(i)
    rank={w:(2*next(iter(s))/(len(sections)-1))-1 for w,s in loc.items() if len(s)==1}
    def matches(s):
        return set(terms(s))&rank.keys()
    def position(h):
        return mean(rank[w] for w in sorted(h)) if h else 0.
    x,y=matches(a),matches(b)
    pull=(position(x)-position(y))/2
    return dict(pull=pull,both=bool(x and y),any=bool(x or y),changed=x!=y)


def main():
    rows,pred=collect()
    ix=get("transport_indices.json")
    public=get("g/transport.job")["inputs"]
    inputs={(i,k):p[1] for (i,k),p in zip(ix,public,strict=True)}
    ids=[(x["benchmark"],x["group_id"]) for x in get("transport_targets.json")]
    out={}
    for b in ("locomo","longmemeval"):
        hist=Counter()
        stats=defaultdict(list)
        for i,(suite,gid) in enumerate(ids):
            row=rows[i]
            if suite!=b or row["split"]!="test":
                continue
            a=contents(inputs[i,"first"],row)
            assert a==contents(inputs[i,"last"],row)[::-1]
            args=[pred[k][i] for k in ("first","last")]
            assert all(v["status"]=="ok" for v in args)
            r=effect(a,row["question"],*(v["text"] for v in args))
            hist.update(n=1,any=int(r["any"]),both=int(r["both"]),changed=int(r["changed"]),
                        tail=int(r["pull"]>1e-9),front=int(r["pull"]< -1e-9))
            for key in ("all","any","both","changed",row["family"]):
                if r.get(key,True):
                    stats[key].append((gid,r["pull"]))
        result={}
        for k,x in stats.items():
            s=sources([v for g,v in x],[g for g,v in x])
            result[k]=dict(n=len(x),mean_shift=s["improvement"],groups=s["groups"],ci95=s["ci95"])
        out[b]=dict(histogram=hist,results=result)
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()

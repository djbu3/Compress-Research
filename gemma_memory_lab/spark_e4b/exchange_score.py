"""Cross-model forecast with exact same-evidence interventions."""
from collections import Counter,defaultdict
import argparse
import json
from jobs import get,result
from board import identity
from operation_score import discrimination
from mechanism_score import interval
from exchange import plan,ORDER


def name(w,row):
    value=row.get("text","").strip(" .*\n").lower()
    return {k.lower():k for k in (*w.names,"UNKNOWN")}.get(value) if row["status"]=="ok" else None


def table(cases,by,indices):
    out={}
    for task in cases[0].truth():
        cell=Counter()
        pairs=defaultdict(list)
        for i in indices:
            w=cases[i]
            truth=w.truth()
            v=by[i,task]
            right={k:int(v[k]==truth[task]) for k in ORDER}
            c,a,b,s=(v[k] for k in ORDER)
            mis=1-right["chrono"]
            cell.update(n=1,invalid=sum(x is None for x in v.values()),
                        unknown_only=int(s=="UNKNOWN"),correct_only_as_seen=int(s==("UNKNOWN" if task=="previous" else truth["recent"])),
                        stable_wrong=int(a==b and a is not None and a!=truth[task]),
                        all_same_wrong=int(a==b==c and a is not None and mis),
                        stable_recent_error=int(a==b==c==truth["recent"] and mis),
                        recent_substitution=int(c==truth["recent"] and mis))
            for k,r in right.items():
                cell.update({k:r,k+"_repairs":int(mis and r),k+"_losses":int(not mis and not r)})
            for k,p in [("order",b),("restriction",s)]:
                flag=int(None in (a,p) or a!=p)
                pairs[k].append((mis,flag))
                cell.update({k+"_flag":flag,k+"_caught":flag*mis})
        out[task]=dict(cell)
        for k,x in pairs.items():
            out[task][k+"_auc"]=discrimination(x)
        out[task]["last_minus_first"]=interval([int(by[i,task]["last"]==cases[i].truth()[task])-
                 int(by[i,task]["first"]==cases[i].truth()[task]) for i in indices])
    return out


def score(role):
    cases,seq=plan(16 if role=="luna" else 64)
    inputs=[p for i,t,k,p in seq]
    if role=="luna":
        from luna import suite
        from luna_score import answers
        assert inputs==suite("exchange")
        rows=answers("exchange")
    else:
        identity("g","exchange")
        assert get("g/exchange.job")==dict(seed=17,inputs=inputs)
        rows=result("g","exchange")
    by=defaultdict(dict)
    for (i,task,k,p),r in zip(seq,rows,strict=True):
        by[i,task][k]=name(cases[i],r)
    return dict(status=Counter(r["status"] for r in rows),all=table(cases,by,range(len(cases))),
         matched=table(cases,by,range(16)),short=table(cases,by,range(0,len(cases),2)),
         long=table(cases,by,range(1,len(cases),2)))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","luna"])
    print(json.dumps(score(p.parse_args().role),indent=2))

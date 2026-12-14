"""Matched inventory interventions. No new decision is obtained for an alternative selector."""
from collections import Counter,defaultdict
from statistics import mean
import argparse
import json
import re
from discovery import plan,grounded,domains
from board import identity
from jobs import get,result
from mechanism_score import interval
from execute import integer


def parse(row,universe):
    if row["status"]!="ok":
        return None,0
    labels={place.lower():place for d,place in universe}
    output=[]
    for line in row["text"].strip().splitlines():
        m=re.fullmatch(r"(\d+)\s+([A-Za-z]+)",line.strip())
        if not m:
            return None,0
        k=int(m[1]),labels.get(m[2].lower())
        if k not in universe:
            return None,0
        output.append(k)
    return (set(output),len(output)-len(set(output))) if output else (None,0)


def decide(c,rows):
    days,places=domains(c.messages)
    universe={(d,p) for d in days for p in places}
    reg=set(c.registry)
    assert reg==c.weight.keys() and reg<=universe
    pred,duplicate=parse(rows["inventory"],universe)
    table={k:integer(rows[k]) for k in universe}
    gold=sum(c.weight.values())
    def total(keys):
        return sum(table[k] for k in keys) if keys is not None and all(table[k] is not None for k in keys) else None
    day_votes=[integer(rows[d]) for d in days]
    source=grounded(c.messages)
    values=dict(direct=integer(rows["direct"]),complete=total(reg),model=total(pred),
                grounded=total(source),daily=None if None in day_votes else sum(day_votes))
    info=Counter(n=1,exact_inventory=int(pred==reg),parser_failure=int(pred is None),
                 exact_grounded=int(source==reg),repeated_output_rows=duplicate,
                 eligible=sum(w>0 for w in c.weight.values()),opportunities=len(reg),
                 correct_decisions=sum(table[k]==c.weight[k] for k in reg),
                 all_decisions_right=int(all(table[k]==c.weight[k] for k in reg)),
                 invalid_any=sum(v is None for v in table.values()),
                 absent_false_positive=sum(table[k] not in (0,None) for k in universe-reg))
    if pred is not None:
        # Join role labels only after all five predictions have been computed.
        from resolve_events import labels
        for key,(kind,_) in labels(c).items():
            info["opportunities_"+kind]+=1
            info["omitted_"+kind]+=int(key not in pred)
        missing=reg-pred
        lost=sum(c.weight[k] for k in missing)
        info.update(valid_inventory=1,missing=len(missing),extra=len(pred-reg),
                    missing_positive=sum(c.weight[k]>0 for k in missing),
                    lost_units=lost,any_lost=int(lost>0),
                    failure_with_all_present=int(not lost and values["model"]!=gold),
                    full_to_miss=int(values["complete"]==gold and values["model"]!=gold),
                    miss_to_full=int(values["complete"]!=gold and values["model"]==gold),
                    wrong_inventory_right_total=int(pred!=reg and values["model"]==gold))
        if values["model"] is not None:
            error=sum(table[k]-c.weight.get(k,0) for k in pred)
            assert values["model"]-gold==error-lost
            info.update(both_terms_nonzero=int(bool(error and lost)),cancellation=int(error==lost and lost>0),
                        exact_after_selection=int(error==0),net_under=int(values["model"]<gold),
                        net_over=int(values["model"]>gold),absolute_decision_error=abs(error))
    scores={k:int(v==gold) for k,v in values.items()}
    return scores,info,values


def summary(data):
    diagnostic=defaultdict(Counter)
    cells=defaultdict(Counter)
    effects=defaultdict(lambda:defaultdict(list))
    regimes=defaultdict(dict)
    for c,(s,info,v) in data:
        for tag in ("all",c.mode,"multiple" if c.multiple else "single",
                    "compressed" if c.mode.startswith("elliptical") else "standalone",
                    "echo" if "repeat" in c.mode else "once"):
            diagnostic[tag].update(info)
            for k,h in s.items():
                cells[tag+"/"+k].update(n=1,correct=h,invalid=int(v[k] is None),
                    fixes=int(h>s["direct"]),losses=int(h<s["direct"]))
        for m in ("direct","complete","model","grounded","daily"):
            for k in ("direct","model"):
                if k!=m:
                    effects[m+" vs "+k][c.block].append(s[m]-s[k])
        regimes[c.block][c.mode]=s,info
    for block,variants in regimes.items():
        for a,b in (("explicit","elliptical"),("explicit_repeat","elliptical_repeat")):
            x,dx=variants[a]
            y,dy=variants[b]
            effects["inventory_loss_ellipsis"][block].append(dx["exact_inventory"]-dy["exact_inventory"])
            effects["extra_gap_ellipsis"][block].append((y["complete"]-y["model"])-(x["complete"]-x["model"]))
        for m in ("explicit","elliptical"):
            x,dx=variants[m]
            y,dy=variants[m+"_repeat"]
            effects["inventory_gain_repeat"][block].append(dy["exact_inventory"]-dx["exact_inventory"])
            effects["direct_gain_repeat"][block].append(y["direct"]-x["direct"])
    return dict(cells=cells,diagnostic=diagnostic,effects={
        k:dict(interval([mean(x) for _,x in sorted(b.items())]),positive=sum(x.count(1) for x in b.values()),
               negative=sum(x.count(-1) for x in b.values())) for k,b in effects.items()})


def run(role):
    cases,seq=plan(8 if role=="luna" else 32)
    prompts=[v for i,m,v in seq]
    if role=="luna":
        from luna import suite
        from luna_score import answers
        assert prompts==suite("discovery")
        rows=answers("discovery")
    else:
        identity("g","discovery")
        assert get("g/discovery.job")=={"seed":17,"inputs":prompts}
        rows=result("g","discovery")
    by=defaultdict(dict)
    for (i,m,p),r in zip(seq,rows,strict=True):
        by[i][m]=r
    data=[(c,decide(c,by[i])) for i,c in enumerate(cases)]
    out=dict(n=len(rows),status=Counter(r["status"] for r in rows),all=summary(data),
             matched=summary(data[:32]))
    if role=="g":
        out["additional"]=summary(data[32:])
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","luna"])
    print(json.dumps(run(p.parse_args().role),indent=2))

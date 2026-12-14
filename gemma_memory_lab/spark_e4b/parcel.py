"""Independent transfer of the 2 by 2 comparison, plus a retain-history control."""
from collections import Counter,defaultdict
from dataclasses import dataclass
import argparse
import json
import random
import re
from execute import answer
from jobs import get,submit,result
from board import identity
from mechanism_score import interval

SEED=803679
SYSTEM=("Each parcel has its own sequence of notices. A newer notice fully replaces the older "
        "notice for that parcel. Use the largest notice number for each parcel, even if messages "
        "arrived out of order. A promised pickup is not a completed pickup. Use only the file.")


def versions(lines):
    newest={}
    keys=[]
    for x in lines:
        seq,ref=map(int,re.match(r"Notice (\d+) about parcel (\d+)",x).groups())
        if (ref,seq) in keys:
            raise ValueError("ambiguous record")
        keys.append((ref,seq))
        newest[ref]=max(seq,newest.get(ref,-1))
    flags=[newest[ref]==seq for ref,seq in keys]
    return dict(history=lines,
                marked=[("Current. " if flag else "Prior. ")+x for x,flag in zip(lines,flags,strict=True)],
                current=[x for x,flag in zip(lines,flags,strict=True) if flag])


@dataclass(frozen=True)
class Block:
    gold:frozenset
    inventory:tuple
    queries:dict


def make(n=48,seed=SEED):
    rng=random.Random(seed)
    out=[]
    for i in range(n):
        p,u=rng.sample("Enzo Sara Mariam Chloe Martin Ravi Ines Ash Rosa Ida Lina Blaire Emilio".split(),2)
        site,away=rng.sample("Orchard Canal Valley Pine Port Elm Tower Garden Beach".split(),2)
        date,other=rng.sample(range(10,29),2)
        yes=(p,"picked it up",site,date)
        no=(u,"promised to pick it up",away,other)
        parcels=tuple(rng.sample(range(200,900),6))
        members=frozenset(rng.sample(parcels,1+i%5))
        lines=[]
        for ref in parcels:
            # The latest state is based on the sampled world, independent of the text processor.
            final=ref in members
            old=rng.randrange(2)
            for seq,active in zip(sorted(rng.sample(range(1,50),3)),(old,1-old,final),strict=True):
                axis=rng.randrange(4)
                who,verb,where,when=yes if active else tuple(v if j==axis else z for j,(z,v) in
                                                              enumerate(zip(yes,no,strict=True)))
                lines.append(f"Notice {seq} about parcel {ref}. {who} {verb} at {where} on April {when}.")
        rng.shuffle(lines)
        prompt={}
        for layout,content in versions(lines).items():
            context="\n".join(content)+"\n"
            query=f"Which parcels did {p} actually pick up at {site} on April {date}?"
            prompt[layout,"set"]=[SYSTEM+" Return only parcel numbers, separated by commas, or NONE.",context+query]
            for ref in sorted(parcels):
                q=f"Did {p} actually pick up parcel {ref} at {site} on April {date}?"
                prompt[layout,ref]=[SYSTEM+" Reply YES or NO only.",context+q]
        out.append(Block(members,parcels,prompt))
    return out


def plan(n=48):
    blocks=make(n)
    seq=[(i,k,v) for i,c in enumerate(blocks) for k,v in c.queries.items()]
    random.Random(SEED+1).shuffle(seq)
    assert len({tuple(v) for i,k,v in seq})==len(seq)==n*21
    return blocks,seq


def decode(row,ids):
    text=answer(row)
    if text=="NONE":
        return frozenset()
    if not re.fullmatch(r"\d+(?:\s*,\s*\d+)*",text):
        return None
    values=[int(p) for p in text.split(",")]
    if len(set(values))!=len(values) or not set(values)<=set(ids):
        return None
    return frozenset(values)


def score(role):
    blocks,seq=plan(8 if role=="luna" else 48)
    prompts=[v for i,k,v in seq]
    if role=="luna":
        from luna_score import answers
        from luna import suite
        assert prompts==suite("parcel")
        rows=answers("parcel")
    else:
        identity("g","parcel")
        assert get("g/parcel.job")=={"seed":17,"inputs":prompts}
        rows=result("g","parcel")
    grouped=defaultdict(dict)
    for (i,k,v),r in zip(seq,rows,strict=True):
        grouped[i][k]=r
    def analyze(indices):
        cells=defaultdict(Counter)
        effects=defaultdict(list)
        for i in indices:
            history=blocks[i]
            hits={}
            d=grouped[i]
            for view in ("history","marked","current"):
                ids=history.inventory
                # Inventory is obtained from the public notices, never inferred from labels.
                observed=set(map(int,re.findall(r"about parcel (\d+)",history.queries[view,"set"][1])))
                assert observed==set(ids)
                x=decode(d[view,"set"],observed)
                votes={ref:answer(d[view,ref]) for ref in observed}
                valid=set(votes.values())<={"YES","NO"}
                y=frozenset(k for k,z in votes.items() if z=="YES") if valid else None
                for m,val in (("list",x),("binary",y)):
                    key=view+"/"+m
                    h=int(val==history.gold)
                    hits[key]=h
                    cells[key].update(n=1,correct=h,invalid=int(val is None),
                        missing=len(history.gold-(val or set())),extra=len((val or set())-history.gold))
                effects[view+"/binary-list"].append(hits[view+"/binary"]-hits[view+"/list"])
            for a,b in (("current","history"),("current","marked"),("marked","history")):
                for m in ("list","binary"):
                    effects[a+"-"+b+"/"+m].append(hits[a+"/"+m]-hits[b+"/"+m])
            effects["interaction"].append(effects["current/binary-list"][-1]-effects["history/binary-list"][-1])
        return dict(cells=cells,effects={k:interval(v) if k=="interaction" else
                    dict(interval(v),fixes=v.count(1),losses=v.count(-1)) for k,v in effects.items()})
    return dict(n=len(rows),status=Counter(r["status"] for r in rows),all=analyze(range(len(blocks))),
                matched=analyze(range(8)))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",choices=["g","luna"])
    args=p.parse_args()
    if args.score:
        print(json.dumps(score(args.score),indent=2))
    else:
        submit("g","parcel",[v for i,k,v in plan()[1]])

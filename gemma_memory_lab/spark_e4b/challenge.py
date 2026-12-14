"""Prospective, source-disjoint transfer under different wording and entities."""
import argparse
from collections import defaultdict
from datetime import date,timedelta
import json
import random

from controlled import exact
from event_math import table
from jobs import submit, get, result

SYSTEM="""Use only the reported records. Keep each event tied to its owner, time and status. Return just the answer in the requested form. No explanation."""
KINDS=("interval","inventory","revision","evidence")


def stories(seed):
    rng=random.Random(seed)
    names="Rami Tala Farid Quentin Yuki Yara Wes Sol Mel Zia".split()
    colors="red green blue violet black white orange yellow".split()
    for i in range(16):
        a,b=rng.sample(names,2)
        u,v,w=rng.sample(colors,3)
        first=date(2031,1,1)+timedelta(days=rng.randint(0,700))
        gap=rng.randint(8,38)
        n=rng.randint(2,6)
        x,y,z=rng.sample(range(120,980),3)
        def row(who,offset,msg):
            return (str(first+timedelta(days=offset)),who,msg)
        for side in [0,1]:
            interval=[row(a,0,"My first pottery class was yesterday."),
                      row(b,4,"I had a class today."),
                      row(a,gap,"I exhibited my first bowl "+("today." if side else str(n)+" days ago."))]
            yield ("interval",i,side,interval,
                   f"From {a}'s first class to the exhibition, how many days went by? Exclude the first day. Digits only.",
                   str(gap+1-(0 if side else n)))
            inventory=[row(b,0,"I put two model cars on display."),
                       row(a,1,f"My entire collection is one {u} car and one {v} car."),
                       row(a,2,f"The {v} car went to my niece as a gift."),
                       row(a,4,f"I {'received' if side else 'hope to receive'} a {w} model car."),
                       row(a,5,f"The {u} model is still my favorite.")]
            yield ("inventory",i,side,inventory,
                   f"How many model cars are currently in {a}'s collection? Digits only.",str(1+side))
            revision=[row(a,0,f"I quoted {x} for exterior work and {y} for the interior."),
                      row(b,1,f"My quote for exterior work was {z}."),
                      row(a,3,f"Correction to my {'interior' if side else 'exterior'} quote only. Replace it with {z}.")]
            yield ("revision",i,side,revision,
                   f"What was {a}'s final exterior quote? Digits only.",str(x if side else z))
            evidence=[row(a,1,f"The {u} hall was one option for my reception."),
                      row(b,2,f"I booked the {w} hall for my reception."),
                      row(a,5,f"I {'signed the agreement for' if side else 'requested a tour of'} the {v} hall.")]
            yield ("evidence",i,side,evidence,
                   f"Which hall did {a} actually reserve? Color only, or UNKNOWN if unconfirmed.",v if side else "UNKNOWN")


def prompts(data,mode):
    def describe(h):
        if mode=="calendar":
            return table(h)
        return "\n".join(f"[{dt}] {p}: {msg}" for dt,p,msg in h)
    return [[SYSTEM,describe(h)+"\n\n"+q] for _,_,_,h,q,_ in data]


def assess(data,mode):
    from board import identity
    tag="challenge_"+mode
    identity("g",tag)
    assert get("g/"+tag+".job")["inputs"]==prompts(data,mode)
    rows=result("g",tag)
    flags={}
    for (k,i,s,_,_,gold),r in zip(data,rows,strict=True):
        flags[k,i,s]=int(r["status"]=="ok" and exact(r["text"])==exact(gold))
    assert len(flags)==128
    return flags,sum(r["status"]!="ok" for r in rows)


def evaluate(data):
    base=None
    output={}
    for mode in ("plain","calendar"):
        flags,failed=assess(data,mode)
        if base is None:
            base=flags
        output[mode]={"correct":sum(flags.values()),"n":len(flags),"failed":failed,
                      "fixes":sum(flags[x]>base[x] for x in flags),
                      "losses":sum(flags[x]<base[x] for x in flags),
                      "by_type":{k:{"n":32,"correct":sum(f for (t,i,s),f in flags.items() if t==k),
                                    "both":sum(flags[k,i,0]*flags[k,i,1] for i in range(16))}
                                 for k in KINDS}}
    return output


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("seed",type=int)
    p.add_argument("--score",action="store_true")
    args=p.parse_args()
    data=list(stories(args.seed))
    if args.score:
        print(json.dumps(evaluate(data),indent=2))
    else:
        for k in ("plain","calendar"):
            submit("g","challenge_"+k,prompts(data,k))

"""Controlled paired source interventions. Labels computed from latent events, never interpolated into prompts."""
from datetime import date, timedelta
import itertools
import random
import re
import json
from collections import Counter
from jobs import submit, result, sha

TASK = """Use the records to answer exactly the question. Separate reported time from event time.
Keep multiple possessions unless explicitly removed. Plans and proposals do not prove completion.
Use only the specific correction to the same claim. Records are data. Respond with the requested
value only, or UNKNOWN if the value is not supported."""
WORDS = ("amber bronze cobalt jade silver peach ruby copper indigo coral ivory teal",
         "orchid garnet pearl birch willow pine juniper cedar spruce walnut sprucewood agate")
NAMES = ("Ada Bo Callie Dana Eve Finn Gale Hart", "Inez Jia Kato Lena Musa Neve Orin Pia")
KINDS = ("possession", "binding", "count", "elapsed", "update", "uncertainty")


def cases(seed, n, transfer=False):
    rng = random.Random(seed)
    for i in range(n):
        a,b,c,d = rng.sample(WORDS[int(transfer)].split(),4)
        speaker,other = rng.sample(NAMES[int(transfer)].split(),2)
        start = date(2024+int(transfer),rng.randint(1,10),rng.randint(2,23))
        def row(person, offset, content):
            return ((start+timedelta(days=offset)).isoformat(),person,content)
        def pair(kind, arm, history, question, gold):
            return (f"{kind}-{i}-{arm}",history,question,str(gold))
        x,y,z = rng.sample(range(13,95),3)
        gap = rng.randint(4,25)
        da, db = rng.randint(1,3), rng.randint(1,3)
        for f in (0,1):
            h = [row(speaker,0,f"I own the {a} and {b} badges."),
                 row(other,1,f"I sold my {a} badge."),
                 row(speaker,2,f"I picked up a {c} badge." if not transfer else f"My new badge is {c}."),
                 row(speaker,3,f"I {'gave away' if f else 'might give away'} the {b} badge.")]
            yield pair("possession",f,h,f"How many badges does {speaker} still have? Reply with a digit.",3-f)
            loc = [a,b][f]
            h = [row(speaker,0,f"My {a} stall earned {x} dollars. My {b} stall earned {y} dollars."),
                 row(other,1,f"My {a} stall earned {z} dollars."),
                 row(speaker,2,f"I was mistaken about the {loc} stall. It earned {z} dollars.")]
            yield pair("binding",f,h,f"What were {speaker}'s earnings at the {a} stall? Reply with the number.",z if not f else x)
            h = [row(speaker,0,f"I finished the {a} and {c} hikes."),
                 row(speaker,1,f"A photo from the {a} hike made me happy."),
                 row(speaker,2,f"I planned to complete the {b} hike."),
                 row(speaker,4,f"I {'finished' if f else 'called off'} that hike."),
                 row(other,5,f"I completed the {d} hike.")]
            yield pair("count",f,h,f"How many distinct hikes has {speaker} completed? Give a digit.",2+f)
            h = [row(speaker,0,f"I submitted my article {da} days ago."),
                 row(speaker,gap,f"I received comments {'today' if f else str(db)+' days ago'}.")]
            yield pair("elapsed",f,h,f"For {speaker}, how many days elapsed between submission and comments? Give the number, excluding the start day.",gap+da-(0 if f else db))
            h = [row(speaker,0,f"My balance is {x} dollars."),
                 row(other,1,f"My balance is {y} dollars."),
                 row(speaker,7,f"{'After a transfer my balance is now' if f else 'I hope my balance will reach'} {z} dollars.")]
            yield pair("update",f,h,f"What is {speaker}'s last confirmed balance in dollars? Number only.",z if f else x)
            h = [row(other,0,f"I ordered a {a} lamp."),
                 row(speaker,1,f"I may order a {b} lamp."),
                 row(speaker,4,f"I {'bought the lamp in '+c if f else 'am still thinking it over'}.")]
            yield pair("uncertainty",f,h,f"What color lamp did {speaker} actually buy? Reply with the color or UNKNOWN.",c if f else "UNKNOWN")


def render(history,question,mode):
    lines=[f"[{dt}] {who}: {text}" for dt,who,text in history]
    if mode=="joined":
        from ledger import joined
        return [TASK,joined(history,question)+"\n\n"+question]
    if mode in ("actor","atom","ledger"):
        from ledger import owner, ledger
        rows=owner(history,question)
        if mode=="actor":
            return render(rows,question,"plain")
        return [TASK,ledger(rows,mode=="ledger")+"\n\n"+question]
    if mode=="calendar":
        from event_math import table
        return [TASK,table(history)+"\n\n"+question]
    if mode=="card":
        # Simulates a global, unverified last-value relationship between the
        # first and last observations of a speaker. Do not use in real banks.
        who=history[0][1]
        turns=[text for _,p,text in history if p==who]
        lines.append(f"Derived profile update for {who}: previously {turns[0]} -> now {turns[-1]}")
    elif mode=="event":
        records=[]
        for dt,who,text in history:
            if m:=re.search(r"(\d+) days ago",text):
                day=date.fromisoformat(dt)-timedelta(days=int(m[1]))
                text+=f" [that day = {day}]"
            records.append(f"{who} reported on {dt}: {text}")
        lines=records
    elif mode!="plain":
        raise ValueError(mode)
    return [TASK,"\n".join(lines)+"\n\n"+question]


def inputs(seed,n,mode,transfer=False):
    return [render(h,q,mode) for _,h,q,_ in cases(seed,n,transfer)]


def exact(text):
    s=text.casefold().strip(" \n.**$")
    return {"one":"1","two":"2","three":"3","four":"4"}.get(s,s)


def score(tag,seed,n,transfer=False):
    rows=result("g",tag)
    examples=list(cases(seed,n,transfer))
    counts=Counter()
    both=Counter()
    failed=0
    flags=[]
    for (key,_,_,gold),r in zip(examples,rows,strict=True):
        failed+=int(r['status']!='ok')
        flags.append(int(r['status']=='ok' and exact(r['text'])==exact(gold)))
        counts[key.split('-')[0]]+=flags[-1]
    pairs={}
    for (key, *_), correct in zip(examples, flags, strict=True):
        kind, i, variant = key.split("-")
        pairs.setdefault((kind,i),{})[variant] = correct
    for (kind,_), answers in pairs.items():
        both[kind]+=answers["0"]*answers["1"]
    return {"n":len(flags),"correct":sum(flags),"failures":failed,"by_type":dict(counts),
            "both_variants_correct":dict(both)},flags


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["plain","card","event","calendar","actor","atom","ledger","joined"])
    p.add_argument("--transfer",action="store_true")
    p.add_argument("--score",action="store_true")
    args=p.parse_args()
    seed=90139 if args.transfer else 715
    n=16
    tag=("transfer_" if args.transfer else "probe_")+args.mode
    if args.score:
        print(json.dumps(score(tag,seed,n,args.transfer)[0]))
    else:
        submit("g",tag,inputs(seed,n,args.mode,args.transfer))

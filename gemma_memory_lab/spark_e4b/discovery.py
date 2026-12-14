"""Standalone conversational manipulation of discovery, repetition and multiplicity."""
from dataclasses import dataclass
from itertools import product
import random
import re
from jobs import submit

SEED=292687
SYS=("Use only this chat. Each depot and calendar day together identify one distinct delivery opportunity. "
     "A later mention of the same stop describes the same event. A plan alone does not establish delivery. "
     "There were no other stops.")
INT=" Give only the integer."
FIND=(" List all distinct day and depot pairs mentioned, regardless of person, completion or amount. "
      "Use one line per pair. Each line has just the day number and the single-word depot name. No bullets.")
SITES="Birch Cove Lotus Vale Grove Reed Frost Oasis Peach Crest Oak Jade Elm Ash Fern".split()


@dataclass(frozen=True)
class Conversation:
    block:int
    mode:str
    multiple:bool
    registry:tuple
    weight:dict
    messages:list
    question:str


def domains(lines):
    # Source-only lexical domains. No registry, correct identities, labels or values.
    text="\n".join(lines)
    days=sorted(set(map(int,re.findall(r"July (\d+)",text))))
    sites=sorted(set(re.findall(r"\b([A-Z][a-z]+) depot",text)))
    return days,sites


def grounded(lines):
    # Keep the public scope of each daily discussion across elliptical follow-up turns.
    found=set()
    day=None
    for msg in lines:
        d=re.search(r"July (\d+)",msg)
        if d:
            day=int(d[1])
        if day is not None:
            found.update((day,s) for s in re.findall(r"\b([A-Z][a-z]+) depot",msg))
    return found


def stories(n=32,seed=SEED):
    rng=random.Random(seed)
    out=[]
    for i in range(n):
        a,b=rng.sample("Ari Liam Sam Nina Jules Noah Mara Finn Seth Kara Ed Max Clare Dee Tess".split(),2)
        sites=rng.sample(SITES,3)
        days=sorted(rng.sample(range(2,30),3))
        missing=rng.sample(sites,3)
        registry=[]
        for d,missing_site in zip(days,missing,strict=True):
            for place in rng.sample([z for z in sites if z!=missing_site],2):
                registry.append((d,place))
        # Draw the roster independently of any qualifying condition.
        chosen=set(rng.sample(range(6),2+i%4))
        rest=[k for k in range(6) if k not in chosen]
        rng.shuffle(rest)
        modes={k:("other","planned","other")[(j+i//4)%3] for j,k in enumerate(rest)}
        multiple=bool((i//4)%2)
        amounts=rng.sample(range(2,10),6) if multiple else [1]*6
        weight={key:(amt if k in chosen else 0) for k,(key,amt) in enumerate(zip(registry,amounts,strict=True))}
        repeat=rng.choice(sorted(chosen))
        for compact,echo in product((False,True),repeat=2):
            lines=[]
            for k,((day,site),count) in enumerate(zip(registry,amounts,strict=True)):
                actor=b if modes.get(k)=="other" else a
                listener=b if actor==a else a
                units="one box" if count==1 else f"{count} boxes"
                act="hoped to drop off" if modes.get(k)=="planned" else "dropped off"
                if compact and k%2:
                    lines.append(f"{listener}: And the {site} depot later that same day?")
                    lines.append(f"{actor}: I {act} {units} there.")
                else:
                    lines.append(f"{actor}: On July {day}, I {act} {units} at the {site} depot.")
            if echo:
                d,s=registry[repeat]
                units="one box" if amounts[repeat]==1 else f"{amounts[repeat]} boxes"
                lines.extend([f"{b}: Was the {s} depot stop on July {d} difficult?",
                              f"{a}: The {units} I dropped off there fit in the car."])
            name=("elliptical" if compact else "explicit")+("_repeat" if echo else "")
            q=f"How many boxes did {a} actually deliver in July?"
            out.append(Conversation(i,name,multiple,tuple(registry),weight,lines,q))
    return out


def prompts(lines,question):
    history="\n".join(lines)+"\n"
    days,sites=domains(lines)
    ps={"direct":[SYS+INT,history+question],"inventory":[SYS+FIND,history+"List the stops."]}
    for day,place in product(days,sites):
        q=question+f" Consider only the {place} depot on July {day}. If none apply, give zero."
        ps[day,place]=[SYS+INT,history+q]
    for day in days:
        ps[day]=[SYS+INT,history+question+f" Consider only July {day}. If none apply, give zero."]
    return ps


def plan(n=32):
    worlds=stories(n)
    seq=[]
    for i,c in enumerate(worlds):
        ps=prompts(c.messages,c.question)
        assert len(ps)==14
        seq.extend((i,k,v) for k,v in ps.items())
    random.Random(SEED+1).shuffle(seq)
    assert len({tuple(x) for i,k,x in seq})==len(seq)
    return worlds,seq


if __name__=="__main__":
    submit("g","discovery",[v for i,k,v in plan()[1]])

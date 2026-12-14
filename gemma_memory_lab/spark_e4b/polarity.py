"""Prospective change of target polarity at fixed history. No fitted values in prompts."""
from dataclasses import dataclass
from itertools import product
import random
from operation import RULE
from jobs import submit

SEED=129861


@dataclass(frozen=True)
class Case:
    block:int
    name:str
    initial:int
    toggle:int
    prompts:dict


def plan(n=64):
    rng=random.Random(SEED)
    cases=[]
    names="Ada Neil Maja Diego Fiona Ian Alice Yosef Li Ivo Kiara Jacob Jamie Hugo Keira Nora Dean Finn".split()
    ids=rng.sample(range(102,990),n)
    for i in range(n):
        p,u=rng.sample(names,2)
        thing,one,zero=("valve","open","closed") if i%2==0 else ("switch","on","off")
        key=f"{p}'s {thing} in room {ids[i]}"
        opp=f"{u}'s {thing} in room {ids[i]}"
        slot=rng.randrange(2)
        for start,t in product((0,1),repeat=2):
            references=[(key,start,t)]
            if (i//2)%2:
                references.append((opp,1-start,t) if (i//4)%2 else (opp,start,1-t))
            if slot:
                references.reverse()
            facts=[]
            for x,b,z in references:
                value=one if b else zero
                verb="toggled" if z else "left alone"
                if (i//8)%2:
                    facts.append(f"{x} | starting state {value} | {verb}")
                else:
                    facts.append(f"At the start, {x} was {value}. Then it was {verb}.")
            story="\n".join(facts)+"\n"
            qs={"action":f"Was {key} toggled?"}
            for sign,label in [("+",one),("-",zero)]:
                qs["initial"+sign]=f"Was {key} {label} at the start?"
                qs["state"+sign]=f"Was {key} {label} at the end?"
            cases.append(Case(i,thing,start,t,{k:[RULE,story+s] for k,s in qs.items()}))
    seq=[(i,m,v) for i,c in enumerate(cases) for m,v in c.prompts.items()]
    random.Random(SEED+1).shuffle(seq)
    assert len({tuple(v) for i,m,v in seq})==len(seq)==20*n
    return cases,seq


if __name__=="__main__":
    for r in ("g","j"):
        submit(r,"polarity",[v for i,m,v in plan()[1]])

"""Non-numeric transfer. Same-size complementary answer sets in the main contrast."""
from dataclasses import dataclass
from itertools import product
import random
from jobs import submit,sha
from mechanism import AXES

SEED=208731
N=20
TASKS=("action","state","scope","first","second")
SYSTEM="Answer only from the reports. Pay attention to who did what, where and when. A possible future action has no effect until it happens."


@dataclass(frozen=True)
class World:
    block:int
    axis:str
    domain:str
    overlap:str
    representation:str
    names:tuple
    moved:frozenset
    prompts:dict


def generate(seed=SEED,n=N):
    rng=random.Random(seed)
    worlds=[]
    for i in range(n*4):
        axis=AXES[i%4]
        domain=("gear","lessons")[(i//4)%2]
        person,other=rng.sample("Nora Seth Zoe David Inez Osman Mayra Leo Han Priya Fiona Nadia Simon Bea Finn".split(),2)
        venue,away=rng.sample("Ridge Bay Peak Hill Marsh Cliff Brook Shore Lake".split(),2)
        day,then=rng.sample("Tuesday Thursday Saturday Sunday Friday".split(),2)
        if domain=="gear":
            labels=rng.sample("compass torch whistle rope map lantern camera helmet flask tent".split(),2)
            move="returned"
            future="might return"
            rule="At every site, each visitor borrows their own fresh pair of items each morning"
        else:
            labels=rng.sample("poetry dance violin coding ceramics drawing weaving chess drama history".split(),2)
            move="finished"
            future="may finish"
            rule="At every site, each pupil starts with both lessons unfinished every morning"
        if rng.randrange(2):
            labels.reverse()
        slot=rng.randrange(2)
        # Mention the possible answers in an order independent of event order.
        choices=tuple(rng.sample(labels,2))
        rule+=" ("+" and ".join(choices)+"). Nothing else happened."
        key=(person,venue,day,move)
        different=(other,away,then,future)
        cond=f"for {person} at {venue} on {day}"
        for overlap in ("near","far","both","neither"):
            foil=tuple(v if col==axis or overlap=="far" else u
                       for col,u,v in zip(AXES,key,different,strict=True))
            attrs=[key,foil]
            if overlap=="both":
                attrs=[key,key]
            if overlap=="neither":
                attrs=[(*key[:3],future)]*2
            events=list(zip(attrs,labels,strict=True))
            if slot:
                events.reverse()
            expected=frozenset(z for k,z in events if k==key)
            for representation in ("narrative","fields"):
                lines=[]
                for (p,place,when,verb),name in events:
                    if representation=="narrative":
                        lines.append(f'{p}: “At {place} on {when}, I {verb} the {name}.”')
                    else:
                        lines.append(f"{p} | {place} | {when} | {verb} | {name}")
                source=rule+"\n"+"\n".join(lines)
                if domain=="gear":
                    q1=f"Which items did {person} actually return at {venue} on {day}?"
                    q2=f"Which items were still on loan to {person} at {venue} at the end of {day}?"
                    def test(label):
                        return f"Did {person} actually return the {label} at {venue} on {day}?"
                else:
                    q1=f"Which lessons did {person} actually finish at {venue} on {day}?"
                    q2=f"Which lessons were still unfinished {cond} at the end of that day?"
                    def test(label):
                        return f"Did {person} actually finish the {label} at {venue} on {day}?"
                questions={"action":q1,"state":q2,"scope":q2+" Only count actions that actually happened "+cond+".",
                           "first":test(choices[0]),"second":test(choices[1])}
                prompts={}
                for method,q in questions.items():
                    form=("Reply YES or NO only." if method in ("first","second") else
                          "Reply only with names from the pair, separated by commas. If there are none reply NONE.")
                    prompts[method]=[SYSTEM+" "+form,source+"\n"+q]
                worlds.append(World(i,axis,domain,overlap,representation,choices,expected,prompts))
    return worlds


def plan(data):
    idx=list(product(range(len(data)),TASKS))
    random.Random(SEED+2).shuffle(idx)
    return idx


def inputs(data):
    return [data[i].prompts[m] for i,m in plan(data)]


if __name__=="__main__":
    x=inputs(generate())
    assert len({sha(repr(t)) for t in x})==len(x)
    for role in ("g","r"):
        submit(role,"setscope",x)

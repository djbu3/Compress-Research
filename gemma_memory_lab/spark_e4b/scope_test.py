"""Fresh domains and wording. Auxiliary inference receives the same public records."""
from dataclasses import dataclass
import random
from itertools import product
from jobs import submit,sha
from mechanism import AXES

SEED=775203
N=16
MODES=("balance","arithmetic","scope","sum","ids","first","second")


@dataclass(frozen=True)
class Trial:
    block:int
    domain:str
    layout:str
    axis:str
    overlap:str
    twin:int
    initial:int
    ids:tuple
    amounts:tuple
    applies:tuple
    prompts:dict


def make(seed=SEED,n=N):
    rng=random.Random(seed)
    trials=[]
    for i in range(len(AXES)*n):
        axis=AXES[i%4]
        who,other=rng.sample("Ruth Karim Ines Paolo Vera Nina Ivo Kai Jade Mila Mei Asa Jules Leon".split(),2)
        trip,alt=rng.sample("Lima Tunis Cairo Bern Delhi Cork Kyoto Seoul Bergen Accra".split(),2)
        day,then=rng.sample("March April May June July August October November".split(),2)
        a,b=rng.sample("B D F J L U Y Z".split(),2)
        t,f1,f2=rng.sample(range(2,10),3)
        start=rng.randint(26,65)
        slot=rng.randrange(2)
        domain=("travel","volunteer")[(i//4)%2]
        if domain=="travel":
            unit,action,account,ok,bad="credits","expense","travel allowance","paid","pending"
        else:
            unit,action,account,ok,bad="hours","shift","service requirement","worked","proposed"
        rule=(f"Each person starts each month with a separate {account} of {start} {unit} for each city. "
              f"Only a {ok} {action} reduces it. A {bad} {action} leaves it unchanged. "
              "These are the only records. Each code denotes a distinct event.")
        key=(who,trip,day,ok)
        opp=(other,alt,then,bad)
        name=f"{who}'s {account} for {trip} in {day}"
        for overlap in ("near","far","both","neither"):
            foil=tuple(y if col==axis or overlap=="far" else x
                       for col,x,y in zip(AXES,key,opp,strict=True))
            scopes=[key,foil]
            if overlap=="both":
                scopes=[key,key]
            if overlap=="neither":
                scopes=[(*key[:3],bad)]*2
            for twin in range(2 if overlap in ("near","far") else 1):
                events=list(zip([a,b],scopes,[t,(f1,f2)[twin]],strict=True))
                if slot:
                    events.reverse()
                ids=tuple(k for k,_,_ in events)
                amounts=tuple(v for _,_,v in events)
                # Evaluation only. No answer or eligibility label enters the text.
                applies=tuple(attrs==key for _,attrs,_ in events)
                for layout in ("table","dialogue"):
                    lines=[]
                    for ref,(p,c,m,s),v in events:
                        if layout=="table":
                            lines.append(f"{ref} | {p} | {c} | {m} | {s} | {v} {unit}")
                        else:
                            lines.append(f"{ref}. {p} said, “My {action} in {c} for {m} was {v} {unit}. Its status was {s}.”")
                    source=rule+"\n"+"\n".join(lines)
                    base=f"How many {unit} remain in {name}?"
                    qs={"balance":base,
                        "scope":base+f" Apply only {ok} records for that person, city and month.",
                        "arithmetic":base+" Start at the opening amount, subtract carefully and check the arithmetic.",
                        "sum":f"By how many {unit} was {name} reduced in total?",
                        "ids":f"Which record codes reduce {name}?",
                        "first":f"Does record {ids[0]} reduce {name}?",
                        "second":f"Does record {ids[1]} reduce {name}?"}
                    prompts={}
                    for method,q in qs.items():
                        form="Reply with just the integer."
                        if method=="ids":
                            form="Reply with only the applicable codes separated by spaces, or NONE."
                        elif method in ("first","second"):
                            form="Reply with YES or NO only."
                        prompts[method]=["Use only the supplied records. "+form,source+"\n"+q]
                    trials.append(Trial(i,domain,layout,axis,overlap,twin,start,ids,amounts,applies,prompts))
    return trials


def plan(trials):
    items=list(product(range(len(trials)),MODES))
    random.Random(SEED+1).shuffle(items)
    return items


def inputs(trials):
    return [trials[i].prompts[m] for i,m in plan(trials)]


if __name__=="__main__":
    trials=make()
    x=inputs(trials)
    assert len({sha(repr(t)) for t in x})==len(x)
    for role in ("g","r"):
        submit(role,"scope",x)

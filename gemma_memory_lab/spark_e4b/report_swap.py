"""Intervene on who filed a report or when, preserving both underlying events."""
from collections import Counter
from dataclasses import dataclass
import random
from jobs import submit

SEED=925613
SYSTEM=("Use only the supplied records. Each player starts every day with a fresh allowance. "
        "A fee reduces only that player's allowance on the day of play. Reports describe games. "
        "There are no other fees. Reply with just the integer.")


@dataclass(frozen=True)
class Trial:
    block:int
    axis:str
    aligned:bool
    layout:str
    task:str
    total:int
    amount:int
    other:int
    prompt:list

    def gold(self):
        if self.task=="report":
            return self.amount if self.aligned else self.other
        return self.amount if self.task=="fee" else self.total-self.amount


def view(records,layout):
    # Retain both events. Never infer the answer or which game the question means.
    out=[]
    for report,play in records:
        if layout=="log":
            out.append(report+" "+play)
        elif layout=="event_first":
            out.append(play+" "+report)
        elif layout=="project":
            out.append(play)
        else:
            raise ValueError(layout)
    return "\n".join(out)


def generate(seed=SEED,n=64):
    rng=random.Random(seed)
    trials=[]
    for i in range(n):
        a,b=rng.sample("Ella Liam Joan Adam Ruth Abel Fern Ada Pia Xin Leo Noel Adaeze Samira Max".split(),2)
        month=rng.choice("January February March April May June July August September October".split())
        early,on,later=[month+" "+str(t) for t in sorted(rng.sample(range(1,29),3))]
        start=rng.randint(30,75)
        x,y=rng.sample(range(2,10),2)
        reverse=rng.randrange(2)
        for axis in ("owner","date"):
            players=[a,b] if axis=="owner" else [a,a]
            dates=[on,on] if axis=="owner" else [on,early]
            filers=[a,b] if axis=="owner" else [b,b]
            filed=[later,later] if axis=="owner" else [on,later]
            plays=[f"Game played by {p} on {d}, fee {v} points."
                   for p,d,v in zip(players,dates,(x,y),strict=True)]
            reports=[f"Report filed by {p} on {d}." for p,d in zip(filers,filed,strict=True)]
            qmeta=f"by {a}" if axis=="owner" else f"on {on}"
            questions={"fee":f"How many points did {a} pay for playing on {on}?",
                       "balance":f"How many points remained in {a}'s allowance for {on} after play?",
                       "report":f"What fee in points was mentioned in the report filed {qmeta}?"}
            for aligned in (True,False):
                records=list(zip(reports if aligned else reports[::-1],plays,strict=True))
                if reverse:
                    records.reverse()
                for layout in ("log","event_first","project"):
                    if layout=="project" and not aligned:
                        continue
                    story=f"Daily allowance per player is {start} points.\n"+view(records,layout)
                    for task,q in questions.items():
                        if task=="report" and layout=="project":
                            continue
                        prompt=[SYSTEM,story+"\n"+q]
                        trials.append(Trial(i,axis,aligned,layout,task,start,x,y,prompt))
    rng.shuffle(trials)
    assert max(Counter(c.prompt[1] for c in trials).values())==1
    return trials


if __name__=="__main__":
    ps=[c.prompt for c in generate()]
    for role in ("g","r"):
        submit(role,"swap",ps)

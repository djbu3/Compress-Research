"""Hold the answer, monetary values and their order fixed while changing membership."""
from dataclasses import dataclass
from itertools import product
import random
import re
from jobs import submit

SEEDS={"partition_screen":(409121,8),"partition":(819202,80)}
AXES=("owner","place","time","status")
RULE=("Use only the supplied records. Each worker starts each week with a separate supply of "
      "{start} stamps for each office. Each posted letter consumes the stamps shown. "
      "Drafts consume none. No other activity occurred. ")


@dataclass(frozen=True)
class Trial:
    block:int
    axis:str
    size:int
    task:str
    initial:int
    charges:tuple
    applies:tuple
    prompt:list


def make(name):
    seed,n=SEEDS[name]
    rng=random.Random(seed)
    cases=[]
    for i in range(n):
        axis=AXES[i%4]
        a,b=rng.sample("Robin Nico Yara Lane Luca Oona Mari Gian Neve Dora Gail Finn Abby".split(),2)
        loc,alt=rng.sample("East West South North Central Lakeside Riverside".split(),2)
        day,then=rng.sample(range(10,50),2)
        k=rng.randint(43,89)
        p,q=rng.sample(range(2,10),2)
        numbers=[p,q,p+q]
        rng.shuffle(numbers)
        good=(a,loc,day,"posted")
        other=(b,alt,then,"draft")
        wrong=tuple(y if col==axis else x for col,x,y in zip(AXES,good,other,strict=True))
        refs=rng.sample("ABDFHJKMPQ",3)
        scope=f"{a}'s supply for the {loc} office in week {day}"
        for size in (0,1,2,3):
            hits=tuple((False,x==p+q,x!=p+q,True)[size] for x in numbers)
            entries=[]
            for code,fee,hit in zip(refs,numbers,hits,strict=True):
                who,site,week,status=good if hit else wrong
                entries.append(f"Letter {code} | {who} | {site} office | week {week} | {status} | {fee} stamps")
            questions={"balance":f"How many stamps remain in {scope}?",
                       "used":f"How many stamps were consumed from {scope}?"}
            if size in (1,2):
                questions["clean"]=questions["balance"]
            for slot,ref in enumerate(refs):
                questions[str(slot)]=f"Did letter {ref} consume any stamps from {scope}?"
            for task,question in questions.items():
                texts=entries
                if task=="clean":
                    # A stand-alone world of one or two posted letters, without a competing entry.
                    texts=[f"Letter {code} | {a} | {loc} office | week {day} | posted | {v} stamps"
                           for code,v in zip(refs,numbers,strict=True) if (v==p+q)==(size==1)]
                fmt="Reply YES or NO only." if task.isdecimal() else "Reply with just the integer."
                prompt=[RULE.format(start=k)+fmt,"\n".join([*texts,question])]
                cases.append(Trial(i,axis,size,task,k,tuple(numbers),hits,prompt))
    rng.shuffle(cases)
    assert len({tuple(c.prompt) for c in cases})==len(cases)
    return cases


def public(prompt):
    initial=int(re.search(r"supply of (\d+) stamps",prompt[0])[1])
    amounts=tuple(map(int,re.findall(r"\| (\d+) stamps",prompt[1])))
    assert len(amounts)==3
    return initial,amounts


if __name__=="__main__":
    submit("g","partition",[c.prompt for c in make("partition")])

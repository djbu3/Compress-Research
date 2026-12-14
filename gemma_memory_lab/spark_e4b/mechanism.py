"""Crossed behavioral interventions. Every quantified fact is available to the reader."""
from dataclasses import dataclass
from itertools import product
from collections import Counter
import random
import re
from jobs import submit,sha

SYSTEM="""Use the records, matching the same reference code across lines. A planned use does not change a balance. Each person has a separate starting allowance for each project on each day. No other activity occurred. Answer with the requested integer only, without explanation."""
AXES=("owner","project","day","status")
SEED=517709
N=24


@dataclass(frozen=True)
class Case:
    block:int
    axis:str
    overlap:str
    layout:str
    position:int
    task:str
    twin:int
    initial:int
    target:int
    foil:int
    messages:tuple

    def answer(self,value):
        return value if self.task=="lookup" else self.initial-value


def generate(seed=SEED,n=N):
    rng=random.Random(seed)
    frames=[]
    for i in range(4*n):
        axis=AXES[i%4]
        who,other=rng.sample("Bea Omar Clara Luca Jo Ravi Sara Eli Miro Tess Ian Nia Hugo Zoe Amir".split(),2)
        topic,alt=rng.sample("maple birch pine walnut oak spruce willow ash elm cedar".split(),2)
        day,then=rng.sample("Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(),2)
        code,other_code=rng.sample("K M N R T G W X P H".split(),2)
        initial=rng.randint(24,49)
        target,one,two=rng.sample(range(2,10),3)
        spec=(who,topic,day,"completed")
        opp=(other,alt,then,"planned")

        def key(k,values):
            return f"{k} | person {values[0]} | project {values[1]} | day {values[2]} | status {values[3]}"
        def units(k,num):
            return f"{k} | units used {num}"
        def prompt(lines,task):
            field=f"by {who} on the {topic} project on {day}"
            q=("How many units were actually used "+field+"?" if task=="lookup" else
               f"How many units remained in {who}'s allowance for the {topic} project at the end of {day}?")
            return (SYSTEM,f"Each allowance starts with {initial} units.\n"+"\n".join(lines)+"\n"+q)
        for task in ("lookup","balance"):
            records=[key(code,spec),units(code,target)]
            frames.append(Case(i,axis,"clean","alone",0,task,0,initial,target,-1,prompt(records,task)))
        for overlap,position,task,twin in product(("near","far"),(0,1),("lookup","balance"),(0,1)):
            distract=tuple(v if a==axis or overlap=="far" else u
                           for a,u,v in zip(AXES,spec,opp,strict=True))
            foil=(one,two)[twin]
            keys=[key(code,spec),key(other_code,distract)]
            values=[units(code,target),units(other_code,foil)]
            if position:
                keys.reverse()
                values.reverse()
            layouts={"local":[keys[0],values[0],keys[1],values[1]],"split":keys+values}
            assert Counter(layouts["local"])==Counter(layouts["split"])
            for layout,lines in layouts.items():
                frames.append(Case(i,axis,overlap,layout,position,task,twin,initial,target,foil,prompt(lines,task)))
    # Interleave blocks to avoid a systematic mapping from condition to batch.
    rng.shuffle(frames)
    return frames


def number(row):
    if row["status"]!="ok":
        return None
    match=re.fullmatch(r"[ *]*([0-9]+)[ .*!]*",row["text"].strip())
    return int(match[1]) if match else None


def enqueue(tag,frames):
    inputs=[list(c.messages) for c in frames]
    assert len({sha(repr(t)) for t in inputs})==len(inputs)
    for role in ("g","r"):
        submit(role,tag,inputs)


if __name__=="__main__":
    enqueue("mechanism",generate())

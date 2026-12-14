"""Supervise complementary queries on generated facts only, with a separate transfer family."""
import json
from pathlib import Path
import random
from jobs import sha
from state_test import queries
from setscope import generate


def same(seed,n):
    worlds=generate(seed,n)
    for c in worlds:
        prompts=queries(c)
        for i,name in enumerate(c.names):
            yield [prompts["event_"+str(i)],prompts["state_"+str(i)]],int(name in c.moved)


def different(seed,n):
    rng=random.Random(seed)
    sys=("Use only the reports. No unmentioned changes occurred. A possible later action "
         "has no effect yet. Reply YES or NO only.")
    for i in range(n):
        actor,other=rng.sample("Elio Kira Ari Lan Tara Ilya Hugo Lois Aya Izzy Amos Cleo".split(),2)
        city,away=rng.sample("Paris Denver Quito Minsk Riga Tulsa Leeds Cardiff".split(),2)
        date,then=rng.sample(range(10,30),2)
        labels=rng.sample("amber silver blue pink green violet yellow brown white".split(),2)
        filing=i%2==0
        if filing:
            rule="At each branch, every clerk receives two pending forms every morning."
            noun,action,done,plan,remain="form","file","filed","might file","pending"
        else:
            rule="In each town, every keeper starts with two lit lamps every evening."
            noun,action,done,plan,remain="lamp","switch off","switched off","plans to switch off","lit"
        rule+=f" The colors are {labels[0]} and {labels[1]}."
        focus=(actor,city,date,done)
        contrast=(other,away,then,plan)
        for k in range(4):
            facts=[]
            for j,label in enumerate(labels):
                match=(k>>j)&1
                axis=rng.randrange(4)
                a,b,c,d=focus if match else tuple(v if m==axis else u
                        for m,(u,v) in enumerate(zip(focus,contrast,strict=True)))
                facts.append(f"In {b} on May {c}, {a} {d} the {label} {noun}.")
            rng.shuffle(facts)
            context=" ".join([rule,*facts])
            for j,label in enumerate(labels):
                item=f"the {label} {noun}"
                q=f"Did {actor} {action} {item} in {city} on May {date}?"
                s=f"At the close of May {date}, was {actor}'s {label} {noun} in {city} still {remain}?"
                yield [[sys,context+"\n"+question] for question in (q,s)],(k>>j)&1


def build():
    seen=set()
    root=Path("pair")
    root.mkdir(exist_ok=True)
    for split,cases in [("train",same(720385,4)),("fresh",same(546190,6)),("transfer",different(74662,48))]:
        inputs=[]
        labels=[]
        for prompts,occurred in cases:
            inputs.extend(prompts)
            labels.extend([occurred,1-occurred])
        hashes={sha(json.dumps(x)) for x in inputs}
        assert not seen & hashes
        seen.update(hashes)
        for suffix,data in (("inputs",inputs),("labels",labels)):
            f=root/(split+"."+suffix)
            content=json.dumps(data,ensure_ascii=False)
            if f.exists():
                assert f.read_text()==content
            else:
                f.write_text(content)
            print(f,len(data),sha(content))


if __name__=="__main__":
    build()

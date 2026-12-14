"""Hold the decision fixed and vary only the visible reports, including all repeated mentions."""
from collections import defaultdict,Counter
from statistics import mean
import random
import re
import json
import argparse
from discovery import stories,grounded,prompts
from execute import integer
from jobs import get,submit,result
from board import identity
from witnesses_count import material,SHARE
from mechanism_score import interval

SEED=308061


def index(lines):
    result=defaultdict(list)
    d=None
    key=None
    for line in lines:
        day=re.search(r"July (\d+)",line)
        if day:
            d=int(day[1])
        place=re.search(r"\b([A-Z][a-z]+) depot",line)
        if place:
            key=d,place[1]
        result[key].append(line)
    return dict(result)


def plan():
    seq=[]
    cases=stories(24,SEED)
    for i,c in enumerate(cases):
        groups=index(c.messages)
        assert set(groups)==grounded(c.messages)
        ps=prompts(c.messages,c.question)
        seq.append((i,"direct",None,ps["direct"]))
        for key,part in groups.items():
            day,site=key
            for mode in ("full","day","local"):
                original=ps[key]
                if mode=="full":
                    pair=original
                else:
                    lines=part if mode=="local" else [s for k,g in groups.items() if k[0]==day for s in g]
                    text=f"July {day}\n"+"\n".join(lines)
                    pair=[original[0],text+"\n"+original[1].splitlines()[-1]]
                seq.append((i,mode,key,pair))
    random.Random(SEED+1).shuffle(seq)
    return cases,seq


def natural():
    # No other report body is shown. Preserve the actual timestamp and final question.
    tasks=[]
    for text,records,_ in material():
        header=text.split("[1] ",1)[0]
        last=header
        question=text.rsplit("\n\nQuestion: ",1)[1]
        for i,s in enumerate(records,1):
            utterance,sep,new=s.partition("\nConversation reported ")
            single=last+f"[{i}] "+utterance+"\n\nQuestion: "+question
            tasks.append([SHARE,single+f"\n\nReturn just the contribution from record [{i}]."])
            if sep:
                last="\nConversation reported "+new
    assert len(tasks)==654
    return tasks


def score():
    cases,seq=plan()
    identity("g","localize")
    assert get("g/localize.job")=={"seed":17,"inputs":[v for i,m,k,v in seq]}
    rows=result("g","localize")
    observed=defaultdict(lambda:defaultdict(dict))
    for (i,mode,key,prompt),r in zip(seq,rows,strict=True):
        observed[i][mode][key]=integer(r)
    stats=defaultdict(Counter)
    effects=defaultdict(lambda:defaultdict(list))
    for i,c in enumerate(cases):
        scores={}
        for m,answers in observed[i].items():
            if m!="direct":
                assert set(answers)==set(c.registry)
            invalid=None in answers.values()
            hit=int(not invalid and sum(answers.values())==sum(c.weight.values()))
            scores[m]=hit
            for bucket in ("all",c.mode,"one" if not c.multiple else "many"):
                counts=stats[bucket+"/"+m]
                counts.update(n=1,correct=hit,invalid=int(invalid))
                if m!="direct":
                    counts.update(opportunities=len(answers),right=sum(x==c.weight[k] for k,x in answers.items()),
                        spurious=sum(c.weight[k]==0 and x not in (None,0) for k,x in answers.items()),
                        missed=sum(c.weight[k]>0 and x in (None,0) for k,x in answers.items()),
                        exact_vector=int(answers==c.weight))
        for k in ("full","day","local"):
            for b in ("direct","full","day"):
                if b!=k:
                    effects[k+"-"+b][c.block].append(scores[k]-scores[b])
    return dict(n=len(rows),worker=Counter(r["status"] for r in rows),cells=stats,
           effects={k:dict(interval([mean(x) for i,x in sorted(v.items())]),fixes=sum(x.count(1) for x in v.values()),
                      losses=sum(x.count(-1) for x in v.values())) for k,v in effects.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",action="store_true")
    if p.parse_args().score:
        print(json.dumps(score(),indent=2))
    else:
        submit("g","localize",[v for i,m,k,v in plan()[1]])
        submit("g","local_turn",natural())
